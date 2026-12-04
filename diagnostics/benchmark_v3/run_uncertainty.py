"""Convergence and sensitivity sweep for the illustrative coverglass benchmark. See SPEC.md (fixed before running; v3).
ILLUSTRATIVE: placeholder NIEL and degradation, built-in transport, no MULASSIS. Writes only into diagnostics/benchmark_v3/."""
import copy
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, ".")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import config, decision, degrade  # noqa: E402
from src.run_pipeline import run  # noqa: E402

OUT = Path("diagnostics/benchmark_v3")
TMP = Path(tempfile.mkdtemp())
cfg0 = config.load("paper_stack.yaml")
deg = degrade.load_degradation(cfg0["damage"]["degradation_file"])
P0 = cfg0["array"]["bol_power_W"]
REQ = 0.84 * P0
TS, BPD, PPD, SCALES = [5, 25, 50, 100, 200], [20, 30, 40, 80], [6400, 9000, 12800], [0.93, 1.0, 1.28, 1.5]
NOM = (20, 6400)


def one(t, bpd, ppd, scale=1.0):
    c = copy.deepcopy(cfg0)
    layer = c["cell"]["layers"][0]
    assert layer["name"] == "coverglass"
    layer["thickness_um"] = t
    layer["density_g_cm3"] *= scale          # areal density x scale == stopping power x scale for the glass
    c["spectrum"]["bins_per_decade"], c["transport"]["points_per_decade"] = bpd, ppd
    tag = f"t{t}_b{bpd}_p{ppd}_s{scale}"
    r = run(c, TMP / tag)
    d = pd.read_csv(TMP / tag / "damage.csv")
    if (bpd, ppd, scale) == (*NOM, 1.0):     # keep the nominal runs as the audit trail
        shutil.copytree(TMP / tag, OUT / "nominal_runs" / f"coverglass_{t}um", dirs_exist_ok=True)
    return dict(thickness_um=t, bpd=bpd, ppd=ppd, glass_stopping_scale=scale, dd_MeV_g=r["dd_MeV_g"], power_W=r["eol_power_W"],
                tid_active_Gy=r["tid_active_Gy"], shielded_fluence_cm2=d.shielded_fluence_cm2[0],
                lost_fluence_cm2=d.lost_outside_grid_fluence_cm2[0], lost_dd_MeV_g=d.lost_outside_grid_dd_MeV_g[0])


rows = []
for t in TS:
    for bpd in BPD:
        for ppd in PPD:
            rows.append(one(t, bpd, ppd))
            print(rows[-1], flush=True)
    for s in SCALES:
        if s != 1.0:
            rows.append(one(t, *NOM, s))
            print(rows[-1], flush=True)
conv = pd.DataFrame(rows)
conv.to_csv(OUT / "convergence.csv", index=False)

# ---- per candidate: numerical variation, damage-specific spread, scenarios
cand, scen = [], []
for t in TS:
    g = conv[(conv.thickness_um == t) & (conv.glass_stopping_scale == 1.0)]
    nom = g[(g.bpd == NOM[0]) & (g.ppd == NOM[1])].iloc[0]
    u_num = float(np.abs(g.power_W - nom.power_W).max())
    rel_dd = max((x.dd_MeV_g.max() - x.dd_MeV_g.min()) / 2 / x.dd_MeV_g.mean() for _, x in g.groupby("bpd"))   # spread over ppd
    cand.append(dict(thickness_um=t, nominal_power_W=nom.power_W, u_numeric_W=u_num, numeric_min_W=g.power_W.min(), numeric_max_W=g.power_W.max(),
                     dd_rel_halfspread_over_sampling=rel_dd,
                     power_u_from_dd_spread_W=decision.power_u_from_dd(deg, nom.dd_MeV_g, rel_dd, P0),
                     dd_nominal=nom.dd_MeV_g, lost_dd_fraction_of_total=nom.lost_dd_MeV_g / (nom.dd_MeV_g + nom.lost_dd_MeV_g)))
    for s in SCALES:
        r = conv[(conv.thickness_um == t) & (conv.glass_stopping_scale == s) & (conv.bpd == NOM[0]) & (conv.ppd == NOM[1])].iloc[0]
        for tail in ("excluded", "counted_clamped_NIEL"):
            dd = r.dd_MeV_g + (r.lost_dd_MeV_g if tail != "excluded" else 0.0)
            scen.append(dict(thickness_um=t, glass_stopping_scale=s, tail=tail, power_W=P0 * degrade.remaining(deg, dd)["Pmax"], u_numeric_W=u_num))
cand, scen = pd.DataFrame(cand), pd.DataFrame(scen)
scen["margin_W"] = scen.power_W - REQ
scen["status"] = [decision.classify(p, REQ, u) for p, u in zip(scen.power_W, scen.u_numeric_W)]
cand["margin_nominal_W"] = cand.nominal_power_W - REQ
cand["status_nominal"] = [decision.classify(p, REQ, u) for p, u in zip(cand.nominal_power_W, cand.u_numeric_W)]
agg = scen.groupby("thickness_um").agg(scenario_min_W=("power_W", "min"), scenario_max_W=("power_W", "max"),
                                         statuses=("status", lambda x: ",".join(sorted(set(x)))))
cand = cand.merge(agg, left_on="thickness_um", right_index=True)
cand["status_robust"] = [s if "," not in s else "scenario-dependent (unresolved)" for s in cand.statuses]
cand["mulassis_power_W"] = "NOT AVAILABLE (no matched export)"
cand["mulassis_stat_uncertainty"] = "UNKNOWN"

sel = []
for (s, tail), g in scen.groupby(["glass_stopping_scale", "tail"]):
    g = g.sort_values("thickness_um")
    st, chosen, how = decision.select(list(g.thickness_um), list(g.power_W), list(g.u_numeric_W), REQ)
    sel.append(dict(glass_stopping_scale=s, tail=tail, selected_thickness_um=chosen, outcome=how, statuses=" ".join(f"{k}:{v}" for k, v in st.items())))
sel = pd.DataFrame(sel)
robust = sel.selected_thickness_um.nunique(dropna=False) == 1 and sel.outcome.nunique() == 1
cand.to_csv(OUT / "candidates.csv", index=False)
scen.to_csv(OUT / "scenarios.csv", index=False)
sel.to_csv(OUT / "selection_by_scenario.csv", index=False)
pd.set_option("display.width", 250, "display.max_columns", 40)
print("\nREQUIREMENT (illustrative) = %.3f W; BOL = %.1f W" % (REQ, P0))
print(cand.drop(columns=["mulassis_power_W", "mulassis_stat_uncertainty"]).round(4).to_string(index=False))
print(sel.to_string(index=False))
print("selection identical in every scenario:", robust)

fig, ax = plt.subplots(figsize=(8, 5))
ax.fill_between(cand.thickness_um, cand.scenario_min_W, cand.scenario_max_W, alpha=.25, label="scenario range (tail x glass stopping scale)")
ax.errorbar(cand.thickness_um, cand.nominal_power_W, yerr=cand.u_numeric_W, fmt="o-", capsize=3, label="nominal +- max numerical deviation")
ax.axhline(REQ, color="r", ls="--", label=f"ILLUSTRATIVE requirement {REQ:.1f} W")
ax.set(xscale="log", xlabel="coverglass thickness (um)", ylabel="EOL power per m2 (W), 1 year ISS",
       title="SYNTHETIC NIEL/degradation, built-in transport, no MULASSIS: illustrative only")
ax.title.set_fontsize(8); ax.legend(fontsize=8); ax.grid(alpha=.3, which="both"); fig.tight_layout(); fig.savefig(OUT / "benchmark_power_vs_thickness.png", dpi=140)
