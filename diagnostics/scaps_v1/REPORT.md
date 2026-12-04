# SCAPS-1D power response and the coverglass decision (benchmark cell, one-year ISS AP9 protons)

Everything here is a **new simulation or an assumption**; nothing is a measurement. The requirement (remaining Pmax ≥ 0.84 = 263.17/313.3) is **illustrative**: it is a fraction, so it applies to a cell power density (W/m²) and to an array power (W) alike; no area is assumed.
Source tags: T1 = paper Table 1, TX = paper text (Kareem & Thaban, J. Mater. Chem. A 2025), AS = assumption of this project, SCAPS = SCAPS default. Per-input table: `scaps_inputs_table.csv`.

## 1. 100 µm scoring surface
Boundary 4 = absorber entrance is **not verified** (the export records only `FLU_BDY = 4`; no native files exist). Layer order, beam direction and the forward hemisphere are verified from the pasted reports and data. A boundary-5 run would settle it; the effect of being one interface off is ≤ 0.8 % in damage. Details and the exact MULASSIS settings: `SCORING_SURFACE_CHECK.md`. The comparison stays DIAGNOSTIC.

## 2. Undamaged cell in SCAPS 3.3.12 (`baseline.py`, `baseline_comparison.csv`)
AM0 (SCAPS file: 136.04 mW/cm², equal to the paper's 1360.4 W/m²), 300 K, Rs 4, Rsh 1e3 Ω·cm², FTO 4.4 eV and Au 5.2 eV contacts, Table 1 layers.

| case (all NT in the 2DRP bulk) | published PCE / Voc / Jsc / FF | SCAPS PCE / Voc / Jsc / FF |
|---|---|---|
| Table 1 as given, 450 nm, NT 5e16 | 5.17 % / 1.24 V / – / – | 4.60 % / 1.140 / 15.2 / 36.0 % |
| NT 1e14, 450 nm | 17.37 % / 1.32 / 27.61 / 64.4 % | 12.72 % / 1.151 / 26.7 / 56.2 % |
| NT 1e14, 300 nm | 14.72 % / – / 24.8 / 61 % | 11.55 % / 1.146 / 23.7 / 58.0 % |
| NT 1e14, 600 nm | 18.63 % / – / – / – | 12.48 % / 1.156 / 28.3 / 51.9 % |
| NT 1e14, 700 nm | – / – / 29.79 / 65 % | 11.93 % / 1.158 / 28.9 / 48.5 % |
| 600 nm, NA 1e15 | – / 1.325 / 29.22 / – | 10.21 % / 1.100 / 28.0 / 45.1 % |
| 600 nm, NA 1e19 | – / 1.435 / 21.68 / – | 15.46 % / 1.274 / 21.4 / 77.3 % |
| optimised cell | **23.03 % / 1.392 / 29.35 / 76.64 %** | **not reproduced** (needs SI Table S2) |

**Jsc is reproduced to 1–5 %; Voc and FF are not.** Missing inputs and what depends on them (`missing_parameter_sensitivity.csv`, 450 nm, NT 1e14): interface defect density (Table S1) moves η from 14.6 % (1e8 cm⁻²) to 10.1 % (1e12) and Voc from 1.244 to 1.075 V;
the absorption constant (the paper uses measured curves) moves Jsc from 21.2 to 28.9 mA/cm² (α₀ 5e4 → 2e5 cm⁻¹); Rs 2 and Rsh 1e5 raise FF by 3 and 1 points; contact velocity and temperature (290 vs 300 K) change nothing visible. The tuned values in the paper's Table S2 are the most likely gap.
**Calibrated surrogate** (`calibrate_optimised.py`, a 36-point grid of undisclosed inputs): the best point matching the paper's published 600 nm efficiency has η 18.40 % (Voc 1.268 V, Jsc 29.7, FF 66.5 %; bulk NT 1e12, interface 1e6 cm⁻², α₀ 2e5, Rsh 1e5). No grid point reaches 23.03 %. It is a surrogate, not a reproduction.

## 3. Spectrum → electrically active defects (`src/defects.py`, `defect_density.csv`)
Paper's Eq. 6 structure: **N_T = Σ fluence_i × vacancies_i ÷ t**, fluence_i in cm⁻² **per bin** (checked: no bin width applied again), t = 0.6 µm = 6e-5 cm, the absorber thickness (the paper's "t" reads "solar-cell thickness", which is ambiguous; the project owner confirmed absorber). Fluence at the absorber entrance, from `src/ddd_compare.py` (built-in) and the genuine 100 µm export (MULASSIS).
**Vacancies per proton are an ESTIMATE, not SRIM** (SRIM is not installed; the paper publishes no yields): NRT, V = κ · 0.8 · D / (2 Ed_eff), with D the damage energy left in the 600 nm layer, taken from the perovskite SR-NIEL table integrated along the proton track (a PSTAR-based stopping proxy; the repo's Bethe fallback is 1.6–5.5× too low below 0.3 MeV), Ed_eff = 25.1 eV (SRIM set) or 9.4 eV (AIMD set, partly transferred, S assumed).
Unknown factors are one multiplier **m = κ (SRIM full cascade / NRT) × surviving fraction after annealing/self-healing**, scanned 1–1e4. Displacement damage dose in MeV/g is never entered into SCAPS.
At m = 1 the added trap density is 1.2e13 (5 µm), 3.5e12 (25), 2.1e12 (50), **9.3e11 (100, built-in; MULASSIS planar 8.4e11, omnidirectional 9.0e11)** and 4.5e11 cm⁻³ (200); AIMD thresholds give 3×. For scale: the paper's SRIM yields (≈ 5.4 per ion behind 5 µm glass) would be about 40× these.

## 4. Power response and the coverglass decision (`response_curve.py`, `decision.py`)
SCAPS: Pmax(N_T0 + N_add)/Pmax(N_T0), added traps neutral, single level, same level and cross-section as the existing bulk traps. **Found and fixed:** SCAPS applies a trap density set in a script only to the first calculation of a session, so every point is its own session (`tests/test_scaps_defects.py`).
Trap assumptions: *paper* σ = 1e-17 cm² at 0.6 eV (TX); *σ 1e-15* at 0.6 eV and at 0.795 eV (identical: both deep). Baselines: *documented* (600 nm, NT0 1e14) and *calibrated*.
Added density at which the remaining power falls to 0.84: documented/paper 1.2e15, calibrated/paper 3.9e14, documented/σ1e-15 8.9e13, calibrated/σ1e-15 4.5e12 cm⁻³.

**Break-even multiplier m\*** (the yield multiplier above which a thickness fails; SRIM thresholds, track model; `break_even.csv`):

| scenario | 5 µm | 25 µm | 50 µm | 100 µm built-in | 100 µm MULASSIS | 200 µm |
|---|---|---|---|---|---|---|
| documented, paper σ | 96 | 338 | 557 | 1260 | 1390 | 2620 |
| calibrated, paper σ | 32 | 114 | 188 | 426 | 471 | 884 |
| documented, σ 1e-15 | 7.3 | 26 | 43 | 96 | 107 | 200 |
| calibrated, σ 1e-15 | 0.37 | 1.3 | 2.1 | 4.8 | 5.3 | 10 |

**Minimum tested thickness (built-in model)** vs m (SRIM thresholds, track model; "none" = no tested thickness passes; `minimum_thickness.csv`):

| scenario | m = 1 | 10 | 100 | 1000 | 10 000 |
|---|---|---|---|---|---|
| documented, paper σ | 5 µm | 5 | 25 | 100 | none |
| calibrated, paper σ | 5 | 5 | 25 | none | none |
| documented, σ 1e-15 | 5 | 25 | 200 | none | none |
| calibrated, σ 1e-15 | 25 | none | none | none | none |

**MULASSIS selects no minimum in any of the 120 scenario combinations: only 100 µm has a genuine export, so every thinner candidate is unresolved.** At 100 µm the two transport methods give the same pass/fail in every case except a window of ±10.5 % in m around m\* (the 9.7 % damage gap):
for example documented, σ 1e-15, m = 100: built-in 0.837 (fail), MULASSIS 0.846 (pass). At 50 µm, built-in: passes below m\* (188–557 with the paper's σ) and fails above; MULASSIS has no 50 µm result. Full table (thickness, method, defect scenario, remaining fraction, u, requirement, status): `results_table.csv`.
Other sensitivities: for the documented/paper-σ case the thin-layer instead of the track damage model changes the minimum only at m = 100 (5 vs 25 µm; other cases not tabulated here, see `minimum_thickness.csv`); AIMD thresholds (about 3× more traps) move the calibrated/σ 1e-15 minimum from 25 µm to 100 µm at m = 1 and to "none" above.

## 5. Conclusion
- **Same thickness for both methods?** Not established: MULASSIS is unresolved at 5, 25 and 50 µm. Where both exist (100 µm) they agree except in a ±10 % window of the unknown defect-introduction multiplier.
- **Does the built-in choice survive the defect assumptions?** No. The built-in minimum ranges from 5 µm to "none passes" as m goes 1 → 1e4 and as the trap cross-section goes 1e-17 → 1e-15 cm². The transport model is not what limits the answer.
- **Measurement that would reduce the uncertainty most:** the defect-introduction rate of this cell (a matched proton irradiation, or SRIM vacancy yields plus a measured recovery fraction), then MULASSIS at 50, 25 and 5 µm with native files.
