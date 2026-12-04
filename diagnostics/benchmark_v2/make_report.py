"""Builds REPORT.md from the saved CSVs (so every number in the report is traceable to a file)."""
from pathlib import Path

import pandas as pd

D = Path("diagnostics/benchmark_v2")
c, s, sel = (pd.read_csv(D / f) for f in ("candidates.csv", "scenarios.csv", "selection_by_scenario.csv"))
conv, rng = pd.read_csv(D / "convergence.csv"), pd.read_csv(D / "range_vs_reference.csv")
REQ = 0.84 * 313.3


def md(df):
    cols = list(df.columns)
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(f"{v:.4g}" if isinstance(v, float) else str(v) for v in r) + " |")
    return "\n".join(out)


main = pd.DataFrame({
    "glass (um)": c.thickness_um,
    "built-in power, nominal (W/m2)": c.nominal_power_W.round(1),
    "numerical variation u (W)": c.u_numeric_W.round(2),
    "sensitivity range, tail x stopping scale (W)": [f"{a:.1f} to {b:.1f}" for a, b in zip(c.scenario_min_W, c.scenario_max_W)],
    "nominal margin (W)": c.margin_nominal_W.round(1),
    "status, nominal": c.status_nominal,
    "status, all scenarios": [x if "," not in x else "scenario-dependent: " + x for x in c.statuses],
    "MULASSIS power": "not available (no matched export)",
    "MULASSIS stat. uncertainty": "UNKNOWN",
    "MULASSIS status": "not evaluated",
})
tail = s[s.glass_stopping_scale == 1.0].pivot(index="thickness_um", columns="tail", values="power_W").reset_index()
tail["margin excluded (W)"] = tail.excluded - REQ
tail["margin counted (W)"] = tail.counted_clamped_NIEL - REQ
tail = tail.rename(columns={"thickness_um": "glass (um)", "excluded": "power, tail excluded (W)", "counted_clamped_NIEL": "power, tail counted (W)"})
tail["Dd share of the tail"] = c.lost_dd_fraction_of_total.map(lambda x: f"{100 * x:.0f}%")
tail["status excluded"] = c.status_nominal
tail["status counted"] = s[(s.glass_stopping_scale == 1.0) & (s["tail"] == "counted_clamped_NIEL")].status.to_numpy()
conv_t = conv[conv.glass_stopping_scale == 1.0].groupby("thickness_um").agg(
    runs=("power_W", "size"), power_min=("power_W", "min"), power_max=("power_W", "max"), dd_min=("dd_MeV_g", "min"), dd_max=("dd_MeV_g", "max")).reset_index()
conv_t["largest |P - P_nominal| (W)"] = c.u_numeric_W.to_numpy()
conv_t["Dd half-spread over sampling"] = c.dd_rel_halfspread_over_sampling.map(lambda x: f"{100 * x:.2f}%").to_numpy()
conv_t["power equivalent of that spread (W)"] = c.power_u_from_dd_spread_W.round(3).to_numpy()
sc = s.pivot_table(index="thickness_um", columns=["tail", "glass_stopping_scale"], values="power_W").round(1)
sc.columns = [f"{a}, x{b}" for a, b in sc.columns]

text = f"""# Illustrative coverglass benchmark: built-in transport, uncertainty and sensitivity

**ILLUSTRATIVE ONLY.** Placeholder (synthetic GaAs) NIEL, placeholder degradation curve, built-in CSDA transport, **no MULASSIS result**,
requirement chosen by the user as an illustrative "84 W" for a 100 W BOL example and applied here as 84% of BOL = **{REQ:.3f} W per m2** (BOL 313.3 W/m2 from the
paper's SCAPS simulation), one-year ISS AP9 proton spectrum. Specification: `SPEC.md` (written before the sweep). Nothing here is a finding about a real cell.

## Final selection for each method

| Method | Selection | Basis |
|---|---|---|
| Built-in (CSDA), nominal setting | **100 um** (50 um fails by 17.6 W; 100 um passes by 13.3 W against u = 0.80 W) | the rule: thinnest passing candidate with every thinner candidate failing |
| Built-in (CSDA), across the 8 low-energy scenarios | **not robust: 50, 100 or 200 um** (see below). Robust: 5 and 25 um fail; 200 um passes. 50 and 100 um are scenario-dependent. | `selection_by_scenario.csv` |
| MULASSIS | **not evaluated** | no matched export exists |
| Do the methods agree? | **cannot be established** | the MULASSIS side is missing; and even the built-in side does not give a stable minimum |

## One row per candidate

{md(main)}

u = the largest |power - nominal power| over 4 grid resolutions x 3 sampling densities (12 runs per candidate; `convergence.csv`).
MULASSIS statistical uncertainty is kept as UNKNOWN, never zero.

## Which part of the uncertainty decides the choice

1. **Numerical variation (grid, sampling): does not change any status.** u is 0.05 to 0.80 W (largest at 100 um) against nominal margin magnitudes of 13 to 140 W. The Dd half-spread over independent sampling is 0.0 to 0.5%, worth 0.02 to 0.17 W (`candidates.csv`).
2. **The excluded low-energy tail: matters.** It is 29 to 49% of the total Dd on the placeholder NIEL. Counting it (NIEL held at the table-edge value) moves 100 um from +13.3 W to +2.7 W margin (still a pass at nominal stopping, but a fail if the glass stops 7% less, scale 0.93: 259.8 W).
3. **Low-energy stopping power: matters.** Bounding scenarios (glass areal density x 0.93 / 1.28 / 1.50, motivated by the range comparison below) move the 100 um power between 259.8 and 287.2 W against the 263.2 W requirement, and the 50 um power up to 264.2 W (a pass).

Power per m2 (W) in every scenario (tail excluded = current default; tail counted = NIEL clamped at the table edge; xf = glass stopping scale):

{md(sc.reset_index().rename(columns={"thickness_um": "glass (um)"}))}

Selection in each scenario (`selection_by_scenario.csv`):

{md(sel)}

### Effect of each supported tail treatment (nominal stopping)

{md(tail)}

Power-law extrapolation of NIEL below the table is not supported by the code and was not used.

## Why the low-energy stopping power matters: range check against a documented reference

Reference: SRIM projected range of protons in glass (2.2 g/cm3), Fig. 7a of Kareem & Thaban 2025, **digitized from a figure (about +-0.3 um)**; NIST PSTAR was not obtained (the form is POST-only and submitting it needs your explicit OK). The reference covers 0.4 to 1.0 MeV only, which is the cut-off region of 5 um glass; for the 25 to 200 um candidates (cut-offs of roughly 1 to 5 MeV) no reference was available.

{md(rng.rename(columns={"energy_MeV": "E (MeV)", "range_um": "SRIM ref range (um)", "builtin_csda_um": "built-in CSDA (um)", "builtin/ref": "ratio"}))}

Observation: the built-in range is 50% too long at 0.4 MeV, 29% at 0.5, 16% at 0.6 and within 8% from 0.7 to 1.0 MeV. About 85% of the built-in range at 0.4 MeV comes from the sqrt(E) tail assumed below 0.3 MeV; real proton stopping rises toward the Bragg peak (about 0.05 to 0.1 MeV). This is a physical approximation of the model, not a numerical effect: refining the grid or the sampling does not change it. Tests: `tests/test_damage.py` (pass for 0.7 to 1.0 MeV; strict expected-failure below 0.7 MeV).
Also fixed: `range_g_cm2` returned the 0.3 MeV range for every energy below 0.3 MeV (regression test added).

## Regression checks from the 2.73 W investigation (re-verified from saved files)

- 96.2% of the original Dd difference (20 vs 40 bpd, saved sweep) sits at 0.01 to 0.1 MeV; saved EOL power 85.684 W vs 82.945 W (2.739 W apart).
- Post-fix, 6400 points/decade: 84.350 W (20 bpd) vs 84.206 W (40 bpd), 0.144 W apart. Pinned in `tests/test_pipeline.py` (abs 0.02 W).
- The saved synthetic 100 um tail sensitivity is reproduced with the new runner: 83.811 W (tail excluded) to 79.919 W (tail counted); `demo_check/`.

## What could not be done, and what is needed

- **Matched MULASSIS case:** not run (MULASSIS is not installed here and SPENVIS needs your login). The case is prepared for 100 um in `mulassis_case_t100/` (`CASE_SPEC.md`, the planar-scaled incident spectrum, import headers, and the built-in values to compare against). 100 um is the most informative first case: it is the nominal selection and the one most exposed to the scenarios.
- **Missing inputs:** (1) the documented requirement (EOL power, area, duration), (2) perovskite NIEL table, (3) a cell-specific Pmax-versus-damage relationship (the paper's is simulated; measured data for this cell do not exist in the paper), (4) matched MULASSIS exports, (5) a documented stopping-power reference over 0.4 to ~5 MeV for SiO2 (NIST PSTAR table: needs your OK to submit NIST's form, or the table downloaded by you), (6) confirmation that the cell is irradiated Au side first.
- **Specific uncertainty that blocks the decision:** the low-energy tail and low-energy stopping assumptions, not numerical variation. Until the built-in stopping is replaced by tabulated PSTAR/SRIM values and the tail is resolved with real low-energy NIEL, the built-in minimum is only bracketed: between 50 and 200 um, with 5 and 25 um failing.
"""
(D / "REPORT.md").write_text(text, encoding="utf-8")
print(text[:1500])
