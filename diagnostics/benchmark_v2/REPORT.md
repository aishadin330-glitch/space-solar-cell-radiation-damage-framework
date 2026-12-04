# Illustrative coverglass benchmark: built-in transport, uncertainty and sensitivity

**ILLUSTRATIVE ONLY.** Placeholder (synthetic GaAs) NIEL, placeholder degradation curve, built-in CSDA transport, **no MULASSIS result**,
requirement chosen by the user as an illustrative "84 W" for a 100 W BOL example and applied here as 84% of BOL = **263.172 W per m2** (BOL 313.3 W/m2 from the
paper's SCAPS simulation), one-year ISS AP9 proton spectrum. Specification: `SPEC.md` (written before the sweep). Nothing here is a finding about a real cell.

## Final selection for each method

| Method | Selection | Basis |
|---|---|---|
| Built-in (CSDA), nominal setting | **100 um** (50 um fails by 17.6 W; 100 um passes by 13.3 W against u = 0.80 W) | the rule: thinnest passing candidate with every thinner candidate failing |
| Built-in (CSDA), across the 8 low-energy scenarios | **not robust: 50, 100 or 200 um** (see below). Robust: 5 and 25 um fail; 200 um passes. 50 and 100 um are scenario-dependent. | `selection_by_scenario.csv` |
| MULASSIS | **not evaluated** | no matched export exists |
| Do the methods agree? | **cannot be established** | the MULASSIS side is missing; and even the built-in side does not give a stable minimum |

## One row per candidate

| glass (um) | built-in power, nominal (W/m2) | numerical variation u (W) | sensitivity range, tail x stopping scale (W) | nominal margin (W) | status, nominal | status, all scenarios | MULASSIS power | MULASSIS stat. uncertainty | MULASSIS status |
|---|---|---|---|---|---|---|---|---|---|
| 5 | 123.8 | 0.05 | 85.1 to 146.5 | -139.4 | fail | fail | not available (no matched export) | UNKNOWN | not evaluated |
| 25 | 219.4 | 0.34 | 187.5 to 239.1 | -43.8 | fail | fail | not available (no matched export) | UNKNOWN | not evaluated |
| 50 | 245.6 | 0.43 | 226.2 to 264.2 | -17.6 | fail | scenario-dependent: fail,pass | not available (no matched export) | UNKNOWN | not evaluated |
| 100 | 276.4 | 0.8 | 259.8 to 287.2 | 13.3 | pass | scenario-dependent: fail,pass | not available (no matched export) | UNKNOWN | not evaluated |
| 200 | 293.5 | 0.7 | 286.1 to 301.3 | 30.4 | pass | pass | not available (no matched export) | UNKNOWN | not evaluated |

u = the largest |power - nominal power| over 4 grid resolutions x 3 sampling densities (12 runs per candidate; `convergence.csv`).
MULASSIS statistical uncertainty is kept as UNKNOWN, never zero.

## Which part of the uncertainty decides the choice

1. **Numerical variation (grid, sampling): does not change any status.** u is 0.05 to 0.80 W (largest at 100 um) against nominal margin magnitudes of 13 to 140 W. The Dd half-spread over independent sampling is 0.0 to 0.5%, worth 0.02 to 0.17 W (`candidates.csv`).
2. **The excluded low-energy tail: matters.** It is 29 to 49% of the total Dd on the placeholder NIEL. Counting it (NIEL held at the table-edge value) moves 100 um from +13.3 W to +2.7 W margin (still a pass at nominal stopping, but a fail if the glass stops 7% less, scale 0.93: 259.8 W).
3. **Low-energy stopping power: matters.** Bounding scenarios (glass areal density x 0.93 / 1.28 / 1.50, motivated by the range comparison below) move the 100 um power between 259.8 and 287.2 W against the 263.2 W requirement, and the 50 um power up to 264.2 W (a pass).

Power per m2 (W) in every scenario (tail excluded = current default; tail counted = NIEL clamped at the table edge; xf = glass stopping scale):

| glass (um) | counted_clamped_NIEL, x0.93 | counted_clamped_NIEL, x1.0 | counted_clamped_NIEL, x1.28 | counted_clamped_NIEL, x1.5 | excluded, x0.93 | excluded, x1.0 | excluded, x1.28 | excluded, x1.5 |
|---|---|---|---|---|---|---|---|---|
| 5 | 85.1 | 85.1 | 95.2 | 105.7 | 119.5 | 123.8 | 138.5 | 146.5 |
| 25 | 187.5 | 195 | 209.4 | 219.3 | 215.1 | 219.4 | 232 | 239.1 |
| 50 | 226.2 | 226.2 | 240 | 249.8 | 242.8 | 245.6 | 256.6 | 264.2 |
| 100 | 259.8 | 265.9 | 274.3 | 279.4 | 272.4 | 276.4 | 283.7 | 287.2 |
| 200 | 286.1 | 287 | 296.1 | 297.6 | 292 | 293.5 | 299.5 | 301.3 |

Selection in each scenario (`selection_by_scenario.csv`):

| glass_stopping_scale | tail | selected_thickness_um | outcome | statuses |
|---|---|---|---|---|
| 0.93 | counted_clamped_NIEL | 200 | selected | 5:fail 25:fail 50:fail 100:fail 200:pass |
| 0.93 | excluded | 100 | selected | 5:fail 25:fail 50:fail 100:pass 200:pass |
| 1 | counted_clamped_NIEL | 100 | selected | 5:fail 25:fail 50:fail 100:pass 200:pass |
| 1 | excluded | 100 | selected | 5:fail 25:fail 50:fail 100:pass 200:pass |
| 1.28 | counted_clamped_NIEL | 100 | selected | 5:fail 25:fail 50:fail 100:pass 200:pass |
| 1.28 | excluded | 100 | selected | 5:fail 25:fail 50:fail 100:pass 200:pass |
| 1.5 | counted_clamped_NIEL | 100 | selected | 5:fail 25:fail 50:fail 100:pass 200:pass |
| 1.5 | excluded | 50 | selected | 5:fail 25:fail 50:pass 100:pass 200:pass |

### Effect of each supported tail treatment (nominal stopping)

| glass (um) | power, tail counted (W) | power, tail excluded (W) | margin excluded (W) | margin counted (W) | Dd share of the tail | status excluded | status counted |
|---|---|---|---|---|---|---|---|
| 5 | 85.1 | 123.8 | -139.4 | -178.1 | 49% | fail | fail |
| 25 | 195 | 219.4 | -43.78 | -68.17 | 39% | fail | fail |
| 50 | 226.2 | 245.6 | -17.6 | -36.95 | 36% | fail | fail |
| 100 | 265.9 | 276.4 | 13.28 | 2.767 | 31% | pass | pass |
| 200 | 287 | 293.5 | 30.35 | 23.78 | 29% | pass | pass |

Power-law extrapolation of NIEL below the table is not supported by the code and was not used.

## Why the low-energy stopping power matters: range check against a documented reference

Reference: SRIM projected range of protons in glass (2.2 g/cm3), Fig. 7a of Kareem & Thaban 2025, **digitized from a figure (about +-0.3 um)**; NIST PSTAR was not obtained (the form is POST-only and submitting it needs your explicit OK). The reference covers 0.4 to 1.0 MeV only, which is the cut-off region of 5 um glass; for the 25 to 200 um candidates (cut-offs of roughly 1 to 5 MeV) no reference was available.

| E (MeV) | SRIM ref range (um) | uncertainty_um | built-in CSDA (um) | ratio |
|---|---|---|---|---|
| 0.4 | 5.4 | 0.3 | 8.124 | 1.504 |
| 0.5 | 7.4 | 0.3 | 9.508 | 1.285 |
| 0.6 | 9.5 | 0.3 | 11.05 | 1.163 |
| 0.7 | 11.8 | 0.3 | 12.74 | 1.08 |
| 0.8 | 14.4 | 0.3 | 14.59 | 1.013 |
| 0.9 | 17.1 | 0.3 | 16.58 | 0.9698 |
| 1 | 20.1 | 0.3 | 18.73 | 0.9316 |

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
