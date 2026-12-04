"""Stage B step 6: the eleven figures (PNG 300 dpi, PDF, SVG).   python -I scripts/b06_figures.py
Colour code: red = original CSDA, blue = alternative CSDA, black = MULASSIS. Prospective held-out cases (10 and 75 um): star markers; retrospective development cases: circles; the 100 um conditionally compatible dose result: open diamond.
Failed criteria and the exploratory status of T010 planar quantities are shown, not hidden."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402
from b_common import *  # noqa: E402,F401,F403
from src import ddd_compare as dc  # noqa: E402

plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.25})
RC, AC, MCc = "#c0392b", "#1f77b4", "black"
imp = pd.read_csv(TAB / "PEROVSKITE_DOSE_IMPROVEMENT.csv")
lay = pd.read_csv(TAB / "LAYER_DOSE_COMPARISON.csv")
spec = pd.read_csv(TAB / "SPECTRAL_COMPARISON.csv")
acc = pd.read_csv(TAB / "ACCEPTANCE_CRITERIA_RESULTS.csv")
cov = pd.read_csv(TAB / "SENSITIVITY_COVERAGE.csv")
ddd = pd.read_csv(TAB / "DDD_COMPARISON.csv")
dsum = pd.read_csv(TAB / "DECISION_DISAGREEMENT_SUMMARY.csv")
dint = pd.read_csv(TAB / "DECISION_DISAGREEMENT_INTERVALS.csv")
dose_in = pd.read_csv(TAB / "DECISION_INPUT_DOSES.csv")
TEXP = "T010 planar run: ineligible under locked rule 8.6, exploratory (not counted)"


def save(fig, name):
    for ext, kw in (("png", dict(dpi=300)), ("pdf", {}), ("svg", {})):
        fig.savefig(FIG / f"{name}.{ext}", bbox_inches="tight", **kw)
    plt.close(fig)


def pro(d):
    return d[d.evidence_type.str.startswith("prospective")]


# fig 1: perovskite dose vs thickness
fig, ax = plt.subplots(figsize=(7.2, 4.8))
ret = imp[imp.evidence_type.str.startswith("retro")]
ret_m, ret_100 = ret[ret.thickness_um < 100], ret[ret.thickness_um == 100]
for lab, d, mk in (("retrospective (v8)", ret_m, "o"), ("prospective held-out", pro(imp), "*")):
    s = 90 if mk == "*" else 28
    ax.scatter(d.thickness_um, d.original_CSDA_Gy, marker=mk, s=s, color=RC, zorder=3, label=f"original CSDA, {lab}")
    ax.scatter(d.thickness_um, d.alternative_CSDA_Gy, marker=mk, s=s, color=AC, zorder=3, label=f"alternative CSDA, {lab}")
    ax.errorbar(d.thickness_um, d.MULASSIS_Gy, d.MULASSIS_stat_Gy, fmt=mk, ms=(11 if mk == "*" else 5), color=MCc, mfc="none", capsize=2, zorder=4, label=f"MULASSIS, {lab}")
ax.errorbar(ret_100.thickness_um, ret_100.MULASSIS_Gy, ret_100.MULASSIS_stat_Gy, fmt="D", ms=6, color=MCc, mfc="none", label="MULASSIS 100 um (conditionally compatible)")
ax.scatter(ret_100.thickness_um, ret_100.original_CSDA_Gy, marker="D", s=26, facecolors="none", edgecolors=RC)
ax.scatter(ret_100.thickness_um, ret_100.alternative_CSDA_Gy, marker="D", s=26, facecolors="none", edgecolors=AC)
allt = imp.sort_values("thickness_um")
ax.plot(allt.thickness_um, allt.original_CSDA_Gy, color=RC, lw=0.8, alpha=0.6)
ax.plot(allt.thickness_um, allt.alternative_CSDA_Gy, color=AC, lw=0.8, alpha=0.6)
ax.plot(allt.thickness_um, allt.MULASSIS_Gy, color=MCc, lw=0.8, alpha=0.6, ls="--")
ax.set(xscale="log", yscale="log", xlabel="SiO$_2$ coverglass thickness (um)", ylabel="perovskite-layer absorbed dose, one ISS year (Gy)", title="Perovskite absorbed dose versus coverglass thickness")
ax.legend(fontsize=6.5, ncol=1, loc="upper right")
save(fig, "v9_fig01_perovskite_dose_vs_thickness")

# fig 2: held-out prediction error
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.2))
p = pro(imp).reset_index(drop=True)
x = np.arange(len(p))
ax[0].bar(x - 0.2, p.delta_original_pct, 0.38, color=RC, label="original CSDA")
ax[0].bar(x + 0.2, p.delta_alternative_pct, 0.38, color=AC, label="alternative CSDA")
ax[0].axhline(5, color="k", ls=":", lw=1)
ax[0].axhline(-5, color="k", ls=":", lw=1)
ax[0].text(1.45, 5.7, "locked target +-5 %", ha="right", fontsize=7)
for i, r in p.iterrows():
    ax[0].errorbar([i + 0.2], [r.delta_alternative_pct], yerr=[100 * r.MULASSIS_stat_Gy / r.alternative_CSDA_Gy], color="k", capsize=3)
    ax[0].text(i - 0.2, r.delta_original_pct + 0.8, f"{r.delta_original_pct:.1f}", ha="center", fontsize=7)
    ax[0].text(i + 0.2, r.delta_alternative_pct + 0.8, f"{r.delta_alternative_pct:.2f}", ha="center", fontsize=7)
ax[0].set_xticks(x, [f"{int(t)} um" for t in p.thickness_um])
ax[0].set(ylabel="(MULASSIS - model)/model perovskite dose (%)", title="Held-out prediction error (error bars: MULASSIS 1-sigma)")
ax[0].legend(fontsize=8)
ax[1].bar(x - 0.2, p.abs_error_original_Gy, 0.38, color=RC)
ax[1].bar(x + 0.2, p.abs_error_alternative_Gy, 0.38, color=AC)
for i, r in p.iterrows():
    ax[1].text(i, max(r.abs_error_original_Gy, 0.2) * 1.15, f"improvement {r.improvement_pct:.1f} %", ha="center", fontsize=8)
ax[1].set_xticks(x, [f"{int(t)} um" for t in p.thickness_um])
ax[1].set(yscale="log", ylabel="absolute dose error |MULASSIS - model| (Gy)", title="Absolute error and relative improvement")
save(fig, "v9_fig02_heldout_prediction_error")

# fig 3, 4: layer-wise dose
for k, (case, fn) in enumerate((("T010", "v9_fig03_layerwise_dose_10um"), ("T075", "v9_fig04_layerwise_dose_75um"))):
    d = lay[lay.case_id == case]
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1.3, 1]})
    x = np.arange(7)
    ax[0].bar(x - 0.27, d.original_CSDA_Gy, 0.26, color=RC, label="original CSDA")
    ax[0].bar(x, d.alternative_CSDA_Gy, 0.26, color=AC, label="alternative CSDA")
    ax[0].bar(x + 0.27, d.MULASSIS_dose_Gy, 0.26, color="0.25", yerr=d.MULASSIS_error_Gy, capsize=2, label="MULASSIS (1-sigma)")
    ax[0].set_xticks(x, LAYERS, rotation=30, ha="right")
    ax[0].set(yscale="log", ylabel="absorbed dose (Gy)", title=f"{case[1:].lstrip('0')} um coverglass: layer-wise absorbed dose (total local deposition)")
    ax[0].legend(fontsize=7)
    ax[1].bar(x - 0.2, d.delta_original_pct, 0.38, color=RC)
    ax[1].bar(x + 0.2, d.delta_alternative_pct, 0.38, color=AC)
    ax[1].axhline(8, color="k", ls=":", lw=1)
    ax[1].axhline(-8, color="k", ls=":", lw=1)
    ax[1].set_xticks(x, LAYERS, rotation=30, ha="right")
    ax[1].set(ylabel="(MULASSIS - model)/model (%)", title="Discrepancy; dotted: +-8 % target (all layers except Au)")
    ax[1].text(1, ax[1].get_ylim()[1] * 0.85, "Au: reported, not pass/fail", fontsize=7, ha="center")
    save(fig, fn)

# fig 5, 6: forward spectra at the new thicknesses
fig, ax = plt.subplots(2, 2, figsize=(11, 6.4), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})
for j, case in enumerate(("T010", "T075")):
    d = spec[(spec.case_id == case) & (spec.row_type == "bin")]
    ax[0, j].loglog(d.energy_centre_MeV, d.model_fluence_cm2_per_bin.clip(lower=1), color=AC, lw=1.5, label="original = alternative CSDA (identical)")
    ax[0, j].errorbar(d.energy_centre_MeV, d.MULASSIS_fluence_cm2_per_bin.clip(lower=1), d.MULASSIS_stat_error, fmt="k.", ms=3, lw=0.5, label="MULASSIS forward planar 0-90 deg, 1-sigma")
    ax[0, j].set(ylim=(1e5, 5e8), title=f"{case[1:].lstrip('0')} um coverglass, Boundary 4" + (" (EXPLORATORY: run ineligible)" if case == "T010" else ""), ylabel="fluence per bin (cm$^{-2}$)")
    ax[0, j].title.set_fontsize(9)
    ax[1, j].semilogx(d.energy_centre_MeV, d.delta_pct_vs_model, color="k", lw=0.9)
    ax[1, j].axhline(0, color="grey", lw=0.6)
    ax[1, j].set(ylim=(-100, 100), xlabel="energy at the perovskite entrance (MeV)", ylabel="(MULASSIS - CSDA)/CSDA (%)")
    ax[1, j].axvspan(0.01, 0.1, color="#f4d6d6", alpha=0.5)
ax[0, 0].legend(fontsize=7)
fig.suptitle("Forward transmitted proton spectra and relative spectral discrepancy at the held-out thicknesses (shaded: <0.1 MeV)", fontsize=10)
save(fig, "v9_fig05_forward_spectra")
fig, ax = plt.subplots(figsize=(7.5, 4.3))
for case, c in (("T010", "C1"), ("T075", "C2")):
    d = spec[(spec.case_id == case) & (spec.row_type == "bin")]
    ax.semilogx(d.energy_centre_MeV, d.delta_pct_vs_model, color=c, lw=1, label=f"{case[1:].lstrip('0')} um" + (" (exploratory)" if case == "T010" else ""))
    ax.fill_between(d.energy_centre_MeV, d.delta_pct_vs_model - 100 * d.MULASSIS_stat_error / d.model_fluence_cm2_per_bin, d.delta_pct_vs_model + 100 * d.MULASSIS_stat_error / d.model_fluence_cm2_per_bin, color=c, alpha=0.15)
ax.axhline(0, color="k", lw=0.6)
ax.axvline(0.0502, color="grey", ls=":", lw=0.8)
ax.text(0.052, -95, "50 keV", fontsize=7)
ax.set(ylim=(-100, 100), xlabel="energy at the perovskite entrance (MeV)", ylabel="per-bin (MULASSIS - CSDA)/CSDA (%), band: MULASSIS 1-sigma", title="Per-bin relative spectral discrepancy: the low-energy deficit persists")
ax.legend(fontsize=8)
save(fig, "v9_fig06_relative_spectral_discrepancy")

# fig 7: DDD
scen = dc.load_scenarios(D / "srniel", CEN_MEV)["total_srim"]
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for case, c in (("T010", "C1"), ("T075", "C2")):
    d = spec[(spec.case_id == case) & (spec.row_type == "bin")].sort_values("bin_index")
    ax[0].loglog(d.energy_centre_MeV, (d.model_fluence_cm2_per_bin * scen).clip(lower=1), color=c, lw=1.3, label=f"CSDA {case[1:].lstrip('0')} um")
    ax[0].loglog(d.energy_centre_MeV, (d.MULASSIS_fluence_cm2_per_bin * scen).clip(lower=1), color=c, ls="--", lw=0.9, label=f"MULASSIS {case[1:].lstrip('0')} um")
ax[0].axvspan(0.01, 0.0502, color="#f4d6d6", alpha=0.5)
ax[0].set(xlabel="energy (MeV)", ylabel="per-bin DDD contribution (MeV/g)", title="Energy-resolved DDD contributions (total_srim); shaded: 10-50 keV", ylim=(1e3, 1e9))
ax[0].legend(fontsize=7)
dd = ddd[ddd.niel_scenario == "total_srim"]
x = np.arange(3)
for j, (case, c) in enumerate((("T010", "C1"), ("T075", "C2"))):
    d = dd[dd.case_id == case].set_index("energy_range").loc[["10-50 keV", "50 keV-1 GeV", "full spectrum"]]
    ax[1].bar(x + (j - 0.5) * 0.38, d.delta_pct, 0.36, color=c, hatch="//" if case == "T010" else None, label=f"{case[1:].lstrip('0')} um" + (" (exploratory)" if case == "T010" else ""))
    for i, v in enumerate(d.delta_pct):
        ax[1].text(i + (j - 0.5) * 0.38, v - 5, f"{v:.1f}", ha="center", fontsize=7)
ax[1].axhline(-5, color="k", ls=":", lw=1)
ax[1].axhline(5, color="k", ls=":", lw=1)
ax[1].set_xticks(x, ["10-50 keV", "50 keV-1 GeV\n(target +-5 %)", "full spectrum\n(reported only)"])
ax[1].set(ylabel="(DDD$_{MC}$ - DDD$_{CSDA}$)/DDD$_{CSDA}$ (%)", title="DDD discrepancy by energy range (identical for both models)", ylim=(-85, 10))
ax[1].legend(fontsize=8, loc="lower right")
save(fig, "v9_fig07_ddd_contributions")

# fig 8: envelopes
fig, ax = plt.subplots(2, 4, figsize=(12, 5.4))
for i, case in enumerate(("T010", "T075")):
    for j, L in enumerate(("perovskite", "MoS2", "FTO", "substrate_glass")):
        r = cov[(cov.case_id == case) & (cov.layer == L)].iloc[0]
        a = ax[i, j]
        a.axhspan(r.envelope_low_Gy, r.envelope_high_Gy, color=AC, alpha=0.2, label="alternative envelope (not a CI)")
        a.axhline(r.alternative_nominal_Gy, color=AC, lw=1.5, label="alternative nominal")
        a.errorbar([0], [r.MULASSIS_Gy], [r.MULASSIS_stat_Gy], fmt="ko", capsize=4, label="MULASSIS (1-sigma)")
        a.scatter([-0.3, -0.3], [r.variant_icru49_IS_Gy, r.variant_icru49_all_Gy], marker="^", color="C1", s=18, label="ICRU49 variants")
        orig = lay[(lay.case_id == case) & (lay.layer == L)].original_CSDA_Gy.iloc[0]
        a.axhline(orig, color=RC, lw=1, ls="--", label="original CSDA")
        a.set(xlim=(-0.6, 0.6), xticks=[], title=f"{case[1:].lstrip('0')} um {L}" + ("" if r.inside_envelope else "  (OUTSIDE)"), ylabel="dose (Gy)" if j == 0 else "")
        a.title.set_fontsize(8)
ax[0, 0].legend(fontsize=6)
fig.suptitle("Stopping-power sensitivity envelope of the alternative model and the MULASSIS layer dose (substrate glass at 10 um lies outside)", fontsize=10)
save(fig, "v9_fig08_sensitivity_envelopes")

# fig 9: acceptance criteria
ratio = []
for case in ("T010", "T075"):
    a_ = acc[(acc.case_id == case) & (acc.type == "pass/fail criterion")]
    tgt = {"P1": 5.0, "P2": 2.0, "P3": 5.0, "P4": 0.060, "P5": 3.0, "P6": 5.0, "P9": 5.0}
    for cid in ("P1", "P2", "P3", "P4", "P5", "P6", "P9"):
        r = a_[a_.criterion == cid].iloc[0]
        ratio.append((case, cid, r.computed_value / tgt[cid], r.result, r.status))
    p7 = a_[a_.criterion == "P7"].iloc[0]
    eo = float(str(p7.locked_target).split("< ")[1].split(" Gy")[0])
    ratio.append((case, "P7", p7.computed_value / eo, p7.result, p7.status))
    p8 = a_[a_.criterion == "P8"]
    ratio.append((case, "P8", p8.computed_value.max() / 8.0, "PASS" if (p8.result == "PASS").all() else "FAIL", p8.status.iloc[0]))
fig, ax = plt.subplots(figsize=(9.5, 4.4))
crit = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9"]
for j, (case, c) in enumerate((("T010", "C1"), ("T075", "C2"))):
    v = [next(r for r in ratio if r[0] == case and r[1] == k) for k in crit]
    bars = ax.bar(np.arange(9) + (j - 0.5) * 0.38, [x[2] for x in v], 0.36, color=c, label=f"{case[1:].lstrip('0')} um")
    for b_, x_ in zip(bars, v):
        if x_[4].startswith("EXPLORATORY"):
            b_.set_hatch("//")
            b_.set_alpha(0.6)
        ax.text(b_.get_x() + b_.get_width() / 2, x_[2] + 0.02, x_[3], ha="center", fontsize=6, rotation=90)
ax.axhline(1, color="k", lw=1.2)
ax.text(-0.45, 1.03, "locked target (ratio = 1)", ha="left", fontsize=7)
ax.set_xticks(np.arange(9), ["P1\nfluence", "P2\ntransm.", "P3\nmean E", "P4\nL1", "P5\n>5 MeV", "P6\nperov.\ndose", "P7\nerror\nratio", "P8\nlayers", "P9\nDDD>50keV"])
ax.set(ylabel="computed value / locked target (pass if < 1)", ylim=(0, 1.35), title="Acceptance criteria: margins to the locked targets (hatched: exploratory, T010 planar run ineligible)")
ax.title.set_fontsize(9)
ax.legend(fontsize=8, loc="upper left")
save(fig, "v9_fig09_acceptance_criteria")

# fig 10: min thickness vs hypothetical limit
fig, ax = plt.subplots(figsize=(8.4, 4.8))
ts = [5, 10, 25, 50, 75]
NONE, XLO, XHI = 200.0, 8.0, 160.0
for m, c, ls, lw in (("original CSDA", RC, "-", 1.8), ("alternative CSDA", AC, "-", 1.8), ("MULASSIS", "k", "--", 1.8)):
    d = dose_in[dose_in.scenario == m].set_index("thickness_um").perovskite_dose_Gy.to_dict()
    pts = sorted(d[t] for t in ts)
    edges = [0.0] + pts
    first = True
    for i, lo in enumerate(edges):
        hi = edges[i + 1] if i + 1 < len(edges) else XHI
        ok = [t for t in ts if d[t] <= lo] if lo > 0 else []
        y = min(ok) if ok else NONE
        x0, x1 = max(lo, XLO), min(hi, XHI)
        if x1 > x0:
            ax.hlines(y, x0, x1, color=c, ls=ls, lw=lw, label=m if first else None)
            first = False
sub = dint[(dint.candidate_set.str.startswith("primary")) & (dint.category != "AGREE") & dint.model.isin(["original CSDA", "alternative CSDA"]) & np.isfinite(dint.limit_to_Gy_exclusive)]
for r in sub.itertuples():
    ax.axvspan(max(r.limit_from_Gy_inclusive, XLO), min(r.limit_to_Gy_exclusive, XHI), color=(RC if r.model == "original CSDA" else AC), alpha=0.10 if r.model == "original CSDA" else 0.30, lw=0)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_yticks([5, 10, 25, 50, 75, NONE], ["5", "10", "25", "50", "75", "none passes"])
ax.set(xlim=(XLO, XHI), ylim=(3.8, 300), xlabel="HYPOTHETICAL perovskite dose limit (Gy per year)", ylabel="thinnest candidate meeting the limit (um)", title="Minimum candidate thickness versus an assumed dose limit (no justified criterion exists)")
ax.title.set_fontsize(9)
fig.text(0.5, -0.03, "Shading: limits where the model selects a different candidate than MULASSIS (light red: original, blue: alternative). Candidate set {5, 10, 25, 50, 75} um. Hypothetical limits, not tolerances.", fontsize=7, ha="center")
ax.legend(fontsize=8, loc="upper right")
save(fig, "v9_fig10_minimum_thickness_vs_limit")

# fig 11: widths
s = dsum[dsum.model.isin(["original CSDA", "alternative CSDA", "alt envelope low", "alt envelope high"])]
sets = list(dict.fromkeys(s.candidate_set))
fig, ax = plt.subplots(figsize=(10.5, 4.4))
w = 0.2
for k, (m, c) in enumerate((("original CSDA", RC), ("alternative CSDA", AC), ("alt envelope low", "#7fb3d5"), ("alt envelope high", "#a9cce3"))):
    v = [float(s[(s.candidate_set == st) & (s.model == m)].total_width_Gy.iloc[0]) for st in sets]
    b_ = ax.bar(np.arange(len(sets)) + (k - 1.5) * w, v, w, color=c, label=m)
    for bb, vv in zip(b_, v):
        ax.text(bb.get_x() + bb.get_width() / 2, vv + 0.6, f"{vv:.1f}", ha="center", fontsize=6.5)
ax.set_xticks(np.arange(len(sets)), [x.replace(" (100 um MULASSIS dose CONDITIONALLY COMPATIBLE)", "\n(100 um conditional)").replace("primary ", "primary\n").replace("benchmark_v8 set ", "benchmark_v8 set\n") for x in sets], fontsize=7)
ax.set(ylabel="total width of limit ranges with a different selection than MULASSIS (Gy)", title="Decision disagreement width: original versus alternative CSDA on the same candidate sets")
ax.title.set_fontsize(9)
ax.legend(fontsize=8)
save(fig, "v9_fig11_decision_disagreement_widths")
print("figures written:", sorted(p.name for p in FIG.glob("v9_fig*.png")))
