"""Builds benchmark_v3/REPORT.md from the saved CSVs. ILLUSTRATIVE (placeholder NIEL/degradation, no MULASSIS)."""
import sys
from pathlib import Path

sys.path.insert(0, ".")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import materials  # noqa: E402

D, D2 = Path("diagnostics/benchmark_v3"), Path("diagnostics/benchmark_v2")
c, s, sel, conv = (pd.read_csv(D / f) for f in ("candidates.csv", "scenarios.csv", "selection_by_scenario.csv", "convergence.csv"))
c2 = pd.read_csv(D2 / "candidates.csv")
REQ = 0.84 * 313.3


def md(df):
    cols = list(df.columns)
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(f"{v:.4g}" if isinstance(v, float) else str(v) for v in r) + " |")
    return "\n".join(out)


# Bethe fallback vs PSTAR (documents what the other materials still use)
pst = pd.read_csv("data/reference/pstar_SiO2.csv", comment="#")
E = np.array([0.1, 0.2, 0.4, 0.7, 1.0, 2.0, 5.0, 10.0])
tab, cache = dict(materials._TABULATED), dict(materials._cache)
materials._TABULATED.clear(); materials._cache.clear()
rb = materials.range_g_cm2(E, "SiO2"); sb = materials.stopping_power(E, "SiO2")
materials._TABULATED.update(tab); materials._cache.clear(); materials._cache.update(cache)
ref_r = np.interp(np.log(E), np.log(pst.energy_MeV), pst.csda_g_cm2); ref_s = np.exp(np.interp(np.log(E), np.log(pst.energy_MeV), np.log(pst.total)))
bethe = pd.DataFrame({"E (MeV)": E, "PSTAR CSDA range (um at 2.2 g/cm3)": ref_r / 2.2 * 1e4, "Bethe fallback / PSTAR, range": rb / ref_r, "Bethe fallback / PSTAR, stopping": sb / ref_s})

main = pd.DataFrame({
    "glass (um)": c.thickness_um, "built-in power, nominal (W/m2)": c.nominal_power_W.round(1),
    "numerical variation u (W)": c.u_numeric_W.round(2),
    "sensitivity range, tail x stopping +-5% (W)": [f"{a:.1f} to {b:.1f}" for a, b in zip(c.scenario_min_W, c.scenario_max_W)],
    "nominal margin (W)": c.margin_nominal_W.round(1), "status, nominal": c.status_nominal,
    "status, all scenarios": [x if "," not in x else "scenario-dependent: " + x for x in c.statuses],
    "MULASSIS power": "not available (no matched export)", "MULASSIS stat. uncertainty": "UNKNOWN", "MULASSIS status": "not evaluated"})
tail = s[s.glass_stopping_scale == 1.0].pivot(index="thickness_um", columns="tail", values="power_W").reset_index()
tail["margin excluded (W)"] = tail.excluded - REQ
tail["margin counted (W)"] = tail.counted_clamped_NIEL - REQ
tail = tail.rename(columns={"thickness_um": "glass (um)", "excluded": "power, tail excluded (W)", "counted_clamped_NIEL": "power, tail counted (W)"})
tail["tail share of Dd"] = c.lost_dd_fraction_of_total.map(lambda x: f"{100 * x:.0f}%")
tail["status excluded"] = c.status_nominal.to_numpy()
tail["status counted"] = s[(s.glass_stopping_scale == 1.0) & (s["tail"] == "counted_clamped_NIEL")].status.to_numpy()
sc = s.pivot_table(index="thickness_um", columns=["tail", "glass_stopping_scale"], values="power_W").round(1)
sc.columns = [f"{a}, x{b}" for a, b in sc.columns]
before_after = pd.DataFrame({"glass (um)": c.thickness_um, "v2 nominal power (W), Bethe stopping": c2.nominal_power_W.round(1),
                             "v3 nominal power (W), PSTAR SiO2": c.nominal_power_W.round(1),
                             "v2 Dd": c2.dd_nominal.map("{:.3g}".format), "v3 Dd": c.dd_nominal.map("{:.3g}".format)})
sel_set = sel.selected_thickness_um.fillna("none").astype(str).unique().tolist()
robust = len(sel_set) == 1
nominal_sel = sel[(sel.glass_stopping_scale == 1.0) & (sel["tail"] == "excluded")].iloc[0]

text = f"""# Illustrative coverglass benchmark v3: PSTAR stopping for SiO2

**ILLUSTRATIVE ONLY.** Placeholder (synthetic GaAs) NIEL and degradation, built-in transport only, **no MULASSIS result**, requirement = the user's illustrative "84 W" for a 100 W BOL example,
applied as 84% of BOL = **{REQ:.3f} W per m2** (BOL 313.3 W/m2, from the paper's SCAPS simulation), one-year ISS AP9 proton spectrum. Specification written before the run: `SPEC.md`.
This run supersedes `benchmark_v2/`, which used a stopping model that the NIST PSTAR table showed to be badly wrong at low energy.

## Final selection for each method

| Method | Selection | Basis |
|---|---|---|
| Built-in (CSDA), nominal setting | **{nominal_sel.selected_thickness_um if pd.notna(nominal_sel.selected_thickness_um) else 'none'} um** ({nominal_sel.outcome}) | thinnest passing candidate with every thinner candidate failing: `{nominal_sel.statuses}` |
| Built-in (CSDA), across the 6 scenarios | **{'the same in every scenario' if robust else 'NOT robust: ' + ', '.join(sel_set)}** | `selection_by_scenario.csv` |
| MULASSIS | **not evaluated** | no matched export exists |
| Do the methods agree? | **cannot be established** | the MULASSIS side is missing |

## One row per candidate

{md(main)}

u = the largest |power - nominal power| over 4 grid resolutions x 3 sampling densities (12 runs per candidate; `convergence.csv`). MULASSIS statistical uncertainty is kept as UNKNOWN, never zero.

Power per m2 (W) in every scenario (tail excluded = current default; tail counted = NIEL clamped at the table edge; xf = glass stopping power factor, an assumed +-5% bound):

{md(sc.reset_index().rename(columns={"thickness_um": "glass (um)"}))}

Selection in each scenario:

{md(sel)}

### Effect of each supported tail treatment (nominal stopping)

{md(tail)}

Power-law extrapolation of NIEL below the table is not supported by the code and was not used.

## Effect of replacing the stopping model (v2 to v3, nominal)

{md(before_after)}

## What PSTAR showed about the Bethe fallback (still used for every material except SiO2)

Reference: NIST PSTAR, Silicon Dioxide, https://physics.nist.gov/cgi-bin/Star/ap_table.pl (accessed 2026-12-02; table in `data/reference/pstar_SiO2.csv`).

{md(bethe)}

Observation: this is a physical approximation, not a numerical effect: refining the grid or the sampling does not change it. The Bethe fallback is 5 to 8% high in stopping from 0.3 to 5 MeV and far too low below 0.3 MeV (PSTAR's stopping peaks near 0.09 MeV at 534 MeV cm2/g; the sqrt(E) tail gives ~230 at 0.1 MeV).
The other layers (Au 0.08 um, graphene, perovskite, MoS2, FTO) are thin, so the consequence is small for the decision, but it is unquantified until they have tables.
Separate finding: the paper's own SRIM curve (Fig. 7a, digitized) sits ~29% above PSTAR's projected range at every energy (for 2.2 g/cm3), as if its glass were ~1.7 g/cm3. Unexplained; it casts doubt on the paper's "5 um stops 0.4 MeV" shielding statement, which PSTAR puts at ~4.4 um CSDA.

## What could not be done, and what is needed

- **Matched MULASSIS case:** not run (not installed; SPENVIS needs your login). Prepared for 100 um in `../benchmark_v2/mulassis_case_t100/` (its built-in reference values predate the PSTAR fix: regenerate with `make_mulassis_case.py` before comparing).
- **Missing inputs:** (1) the documented requirement (EOL power, area, duration); (2) a perovskite NIEL table; (3) a cell-specific Pmax-versus-damage relationship (the paper's is simulated); (4) matched MULASSIS exports; (5) PSTAR (or other documented) tables for the remaining layers, if they matter; (6) confirmation that the cell is irradiated Au side first.
"""
(D / "REPORT.md").write_text(text, encoding="utf-8")
print(text[:2500])
