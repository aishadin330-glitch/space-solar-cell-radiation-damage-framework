# Acceptance criteria for the predictive benchmark (locked 2026-12-03T23:12:49Z UTC)

These criteria were written **before** any prediction was generated and before any MULASSIS result exists for the 10 um and 75 um configurations. They are fixed. They may not be changed after the new MULASSIS results are seen; any later change is a documented deviation that disqualifies the affected criterion from counting as pre-registered.
All targets are **engineering model-performance tolerances** chosen for this benchmark. They are not universal scientific standards, not material radiation-tolerance limits, and **passing a tolerance is not statistical consistency**: statistical consistency is assessed separately with the MULASSIS statistical error (section 6).

## 1. Definitions (fixed)

| item | definition |
|---|---|
| model | original CSDA (`baseline`) and alternative CSDA (`alt_bragg_pstar`), frozen in `preregistration/MODEL_FREEZE_MANIFEST.sha256` |
| reference | the new MULASSIS runs T010 and T075 (planar run and dose run each), Geant4 10.1.3 / tag ml-v01-26 / QBBC / 1e6 histories |
| percentage discrepancy | delta(q) = (q_MULASSIS - q_model) / q_model x 100 %. **The denominator is always the model value** (the convention of benchmark_v7 and benchmark_v8, so results are comparable); |delta| is judged. delta relative to the MULASSIS value is reported as information only. |
| MULASSIS quantity compared with the boundary-4 fluence | planar fluence at Boundary 4, forward hemisphere 0-90 deg, particles/cm^2 per bin (already integrated over the bin; never multiplied by the bin width) |
| incident reference | MULASSIS: Boundary-1 planar forward fluence; model: incident fluence on the 0.01-1000 MeV grid (8.528879e9 cm^-2) |
| transmission | T = Phi4,fwd / Phi1,fwd (MULASSIS, measured), T = Phi4,fwd / Phi_in (model); fluence reduction R = 1 - T; the T comparison is the difference Delta T = T_MULASSIS - T_model in percentage points |
| mean transmitted energy | sum_i f_i E_c,i / sum_i f_i over the 100 bins at Boundary 4, E_c = geometric bin centre, identical for both sides (not the MLO 'Emean' column) |
| regional spectral error | (sum over region of MULASSIS - sum over region of model) / sum over region of model, regions <0.1 MeV, 0.1-5 MeV, >5 MeV (bin centres) |
| spectral metrics | per-bin differences on the native 100-bin grid: MAE = mean|f_MC - f_model| (cm^-2 per bin); RMSE = sqrt(mean (f_MC - f_model)^2); normalised L1 = sum|f_MC - f_model| / sum f_model; normalised RMSE = RMSE / mean f_model |
| zero-valued bins | bins where both values are zero are excluded from per-bin relative statistics; bins where the model is zero and MULASSIS is not (and the reverse) enter MAE, RMSE and L1 and are counted and listed separately; integrated and regional metrics are sums and need no exclusion |
| dose | layer dose in Gy; the model value is the **total local deposition (electronic + nuclear)** as in benchmark_v8; the electronic-only comparison is reported as information (MULASSIS/QBBC has no nuclear stopping; the difference is <= 0.3 %) |
| DDD | forward-planar NIEL-weighted DDD, `total_srim` NIEL (baseline), MeV/g; ranges 10-50 keV, 50 keV-1 GeV (the primary DDD criterion) and the full spectrum; the other three NIEL scenarios are reported |
| MULASSIS statistical uncertainty | 1-sigma values as printed by MULASSIS; integrated quantities by quadrature sum over bins (bins treated as independent, as in benchmark_v7/v8) |
| stopping-power envelope | the alternative model with S x (1 - r(E)) and S x (1 + r(E)) (`alt_low`, `alt_high`): a sensitivity band built from observed deviations, **not a statistical confidence interval** |

## 2. Basis of the targets: maximum errors observed in benchmark_v7/v8 (all four retrospective thicknesses)

| metric | maximum observed | source |
|---|---|---|
| integrated forward fluence |delta| | 2.06 % | v8_fluence_spectral_comparison.csv |
| transmission |Delta T| | 1.35 percentage points | v7 transmission_comparison.csv |
| mean transmitted energy |delta| | 2.93 % | v8_fluence_spectral_comparison.csv |
| normalised L1 (native bins) | 0.0406 | v8_fluence_spectral_comparison.csv |
| region >5 MeV |delta| | 0.71 % | v8_fluence_spectral_comparison.csv |
| region <0.1 MeV delta | -45.7 to -41.8 % | same |
| perovskite dose |delta|, alternative (original) | 3.88 % (45.52 %); matched thicknesses only 3.88 % | v8_perovskite_dose_comparison.csv |
| layer dose |delta|, alternative, excluding Au | 5.31 % (matched thicknesses only 5.31 %) | v8_layerwise_dose_comparison.csv |
| Au dose |delta| (matched thicknesses) | 7.91 % | same |
| DDD 50 keV-1 GeV |delta| | 4.61 % | v8_ddd_comparison_by_energy_range.csv |
| full-spectrum DDD delta | -8.8 to -20.1 % | same |
| MULASSIS dose statistical error (max, 1 sigma) | 0.45 % | v8_layerwise_dose_comparison.csv |

## 3. Primary criteria (pass/fail, evaluated for each thickness separately)

| id | quantity | applies to | target | ratio target / maximum observed | justification and critique |
|---|---|---|---|---|---|
| P1 | integrated forward fluence at Boundary 4 | original = alternative | abs(delta) <= 5 % | 2.42 | At least twice the worst earlier error (2.06 %), far above the MULASSIS statistical error (<= 0.3 %). It cannot discriminate between the two models (identical boundary-4 spectra) and tests the coverglass/Au/graphene transport only. |
| P2 | transmission | original = alternative | abs(Delta T) <= 2.0 percentage points | 1.49 | Same logic; T spans 0.2-0.7, so 2 points is 3-10 % of T. |
| P3 | mean transmitted energy | original = alternative | abs(delta) <= 5 % | 1.70 | 1.7x the worst earlier error. |
| P4 | spectral shape | original = alternative | normalised L1 <= 0.060 | 1.48 | 1.5x the worst earlier value; L1 is dominated by bin-to-bin scatter and the low-energy tail. |
| P5 | region >5 MeV fluence | original = alternative | abs(delta) <= 3 % | 4.25 | This region has the smallest earlier error (0.71 %); a tighter target is justified. |
| P6 | perovskite absorbed dose | **alternative** | abs(delta) <= 5 % | 1.29 | The headline criterion. 1.3x the worst earlier alternative error (3.88 % at 5 um); the earlier alternative errors decrease with thickness, so the largest expected error is at 10 um. |
| P7 | improvement | alternative vs original | abs(delta_alt) < abs(delta_orig) for the perovskite dose | - | Required at both thicknesses. The original model under-predicts by 45.52 % at the worst earlier thickness, so this is a weak test in itself; it is combined with P6. |
| P8 | layer-wise dose (all seven layers) | alternative | abs(delta) <= 8 % for every layer except Au | 1.51 | 1.5x the worst earlier non-Au error (5.31 %, substrate glass at 5 um). Au is excluded from pass/fail because its earlier gap (7.91 % at 5 um) is an unresolved MULASSIS-vs-model difference unrelated to the stopping-power change; Au is reported and compared with the pre-registered expectation (section 5). |
| P9 | DDD, 50 keV - 1 GeV | original = alternative | abs(delta) <= 5 % | 1.09 | **Thin margin**: the earlier worst error is 4.61 % (50 um). This criterion is the one most likely to fail narrowly; the target is kept at 5 % as proposed. |

No pass/fail criterion is set for the full-spectrum DDD (earlier delta -8.8 to -20.1 %; it is dominated by the 10-50 keV region where the MULASSIS spectrum is far below the model and where the NIEL treatment is only a consistency check). It is reported with the 10-50 keV and 50 keV-1 GeV components.

## 4. Secondary indicators (reported; not part of the pass/fail verdict)

| id | indicator | rule |
|---|---|---|
| S1 | stopping-power envelope coverage | MULASSIS perovskite dose inside [alt_low, alt_high]; also the MoS2, FTO and substrate-glass doses. A band is a sensitivity bound, not a probability statement. |
| S2 | low-energy spectral deficit persists | MULASSIS fluence below 0.1 MeV lower than the model by at least 25 % (earlier range -45.7 to -41.8 %). A falsifiable directional prediction. |
| S3 | statistical consistency | z = abs(MULASSIS - model) / sigma_MC for every primary quantity; |z| <= 2 reported as 'statistically consistent'. The earlier alternative-model residuals were 0.9-28 sigma, so failing S3 is expected and is not a failure of the benchmark. |
| S4 | informative reference | MULASSIS relative statistical error of every compared quantity <= 1 %; otherwise the comparison for that quantity is marked inconclusive. |
| S5 | decision analysis | on the expanded candidate set {5, 10, 25, 50, 75} um, the total width of the dose-limit ranges in which the alternative model selects a different thickness than MULASSIS is not larger than that of the original model (section 7). |
| S6 | electronic-only dose | the comparison against the model's electronic-only dose, reported alongside the total-deposition dose. |

## 5. Pre-registered expectations that are not criteria

- Au dose: the earlier MULASSIS-minus-model gaps were +7.9 % (5 um) and -0.4 % (25 um); by interpolation the 10 um value is expected between about -0.4 % and +7.9 % (and for 75 um between -2.4 % and -3.3 %, the earlier 50 and 100 um values). Reported, not judged; interpolation of an unexplained discrepancy is not a physical prediction.
- The DDD in 10-50 keV: MULASSIS lower than the model by 65-80 % (earlier 71-75 %).

## 6. Treatment of the statistical uncertainty and of the sensitivity bounds

1. Pass/fail is decided on the central values with the targets above; the MULASSIS statistical error is **not** used to loosen a target.
2. Every primary quantity is reported with delta, its propagated MULASSIS 1-sigma and z. An engineering pass with |z| > 2 is reported as 'engineering pass, not statistically consistent'.
3. The model has no statistical uncertainty; the stopping-power envelope is reported as coverage (S1), never converted into a confidence statement.

## 7. Shielding-decision analysis (fixed rules)

- Hypothetical absorbed-dose limit L (Gy per year, perovskite layer); thickness t passes iff dose(t) <= L; the selected thickness is the thinnest passing candidate; intervals are [lower, upper) with exact endpoints.
- **Primary candidate set {5, 10, 25, 50, 75} um** with MULASSIS doses from the VALIDATED 5, 25, 50 um runs and the new 10 and 75 um runs (if they pass the configuration checks). The 100 um conditionally compatible dose result is used only in a separate sensitivity analysis.
- The original and alternative models are compared with MULASSIS on **the same expanded set**. Changes of the disagreement width caused only by adding candidates are not model improvement: the benchmark_v8 widths (39.19 -> 4.35 Gy, set {5, 25, 50}) are recomputed on the expanded set for both models, and, to separate the effect of the larger set, also reported for the old set evaluated with the same code.
- No tolerance criterion is invented and no thickness is declared optimal.

## 8. Rules for accepting or excluding a simulation (applied before any comparison with the predictions)

A run is **accepted** only if all of the following hold, using the printed MLR/MLO/macro files:
1. matching 'File Created' stamps of the MLO and MLR of the run, and a run stamp distinct from every earlier run;
2. seven layers with the expected thicknesses (Layer-1 = 10 or 75 um, others unchanged), materials and densities exactly as in `diagnostics/benchmark_v9_predictive/mulassis_guides/`;
3. completed histories 1.00e+06 and incident fluence 8.5289e+09 cm^-2; incident position at the front surface (-0.0052 mm for T010, -0.0377 mm for T075);
4. Geant4 10.1.3 and tag ml-v01-26, scenario QBBC;
5. production-cut settings identical to the reference runs, including the printed effective block (DefaultRegionForTheWorld 100 um, e- thresholds 88.1421 keV perovskite, 120.07 keV SiO2, 349.521 keV Au, and the empty region_01 lists); the requested macro lines reproduce the reference macro;
6. planar run: Boundaries 1 and 4, three angle ranges, 100 log bins 10 keV-1 GeV, six complete data blocks; dose run: dose in rad for all seven layers;
7. beam direction: normal incidence (macro `/gps/direction 0 0 1` and the screenshot of the source page); Boundary-1 forward fluence equals the incident fluence within 1e-3 relative;
8. native files, unedited, with SHA-256 recorded; no pasted or recovered text for these runs.
A run failing a check is **excluded, not repaired**; missing values are never estimated. A rerun is allowed only for a technical defect found by these checks; every attempt is logged and the choice between reruns is never based on agreement with the predictions.

## 9. Outcomes (decision table, fixed)

| outcome | rule |
|---|---|
| **Predictive success (this benchmark)** | P1-P9 all pass at both thicknesses |
| **Partial success** | P6 and P7 pass at both thicknesses, and at least one of P1-P5, P8, P9 fails at one or both thicknesses |
| **Mixed** | P6 and P7 pass at one thickness only |
| **Failure to generalise** | P6 or P7 fails at both thicknesses, or P7 fails at either thickness |
| **Inconclusive** | a required run is excluded by section 8 or S4 fails for P6 |

Any failure is reported in full and investigated separately without modifying the frozen models or the frozen predictions; a subsequent model change requires another genuinely unseen benchmark. Two interpolation cases cannot establish universality, and agreement with MULASSIS is not experimental validation.
