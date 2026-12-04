# Figure, table and report index - benchmark_v9_predictive (Stage B)

Supplements `diagnostics/thesis_assessment/FIGURE_AND_TABLE_INDEX.md`, which is unchanged. Figures are in `figures/` as PNG (300 dpi), PDF and SVG.

## Figures
| no. | content | file stem |
|---|---|---|
| 1 | Perovskite dose versus coverglass thickness: original, alternative, envelope, MULASSIS (retrospective 5/25/50/100 and prospective 10/75 um) | v9_fig01_perovskite_dose_vs_thickness |
| 2 | Held-out perovskite-dose prediction error, original versus alternative, with 5 % target | v9_fig02_heldout_prediction_error |
| 3 | Layer-wise dose comparison at 10 um (T010_DOSE) | v9_fig03_layerwise_dose_10um |
| 4 | Layer-wise dose comparison at 75 um (T075_DOSE) | v9_fig04_layerwise_dose_75um |
| 5 | Forward spectra at Boundary 4: MULASSIS versus frozen CSDA | v9_fig05_forward_spectra |
| 6 | Relative spectral discrepancy per energy bin | v9_fig06_relative_spectral_discrepancy |
| 7 | DDD contributions by energy range | v9_fig07_ddd_contributions |
| 8 | Stopping-power sensitivity envelopes against MULASSIS dose | v9_fig08_sensitivity_envelopes |
| 9 | Acceptance-criteria summary (counted and exploratory) | v9_fig09_acceptance_criteria |
| 10 | Minimum selected thickness versus hypothetical dose limit, three models | v9_fig10_minimum_thickness_vs_limit |
| 11 | Total decision-disagreement width per model and candidate set | v9_fig11_decision_disagreement_widths |

## Tables (`tables/*.csv`)
| table | rows |
|---|---|
| ACCEPTANCE_CRITERIA_RESULTS.csv | 46 |
| DDD_COMPARISON.csv | 24 |
| DECISION_BRUTE_FORCE_CHECK.csv | 380 |
| DECISION_DISAGREEMENT_INTERVALS.csv | 294 |
| DECISION_DISAGREEMENT_SUMMARY.csv | 30 |
| DECISION_INPUT_DOSES.csv | 42 |
| EXPLORATORY_T010_BOUNDARY_PROFILE.csv | 8 |
| FROZEN_PREDICTION_COMPARISON.csv | 72 |
| INCIDENT_SPECTRUM_COMPARISON.csv | 15 |
| LAYER_DOSE_COMPARISON.csv | 14 |
| NATIVE_FILE_INVENTORY.csv | 12 |
| OUTCOME_CLASSIFICATION.csv | 5 |
| PEROVSKITE_DOSE_IMPROVEMENT.csv | 6 |
| REPEAT_SIMULATION_CHECKS.csv | 27 |
| REPEAT_SIMULATION_CLASSIFICATION.csv | 1 |
| SENSITIVITY_COVERAGE.csv | 14 |
| SHIELDING_DECISION_ANALYSIS.csv | 118 |
| SIMULATION_CHECKS.csv | 98 |
| SIMULATION_CLASSIFICATION.csv | 4 |
| SIMULATION_TIMESTAMPS.csv | 4 |
| SPECTRAL_COMPARISON.csv | 202 |
| STAGE_B_PRE_INTEGRITY.csv | 9 |
| TRANSMISSION_COMPARISON.csv | 2 |
| UPDATED_SCIENTIFIC_CLAIM_AUDIT.csv | 50 |

## Attempt 2 (T010_PLANAR repeat)
`repeat_analysis/` (tables, figures, logs: same scripts with `B_REPEAT=1`); verification tables `tables/REPEAT_SIMULATION_CHECKS.csv` and `REPEAT_SIMULATION_CLASSIFICATION.csv`; report `reports/STAGE_B_ADDENDUM_REPEAT.md`; scripts b12 (verification), b13 (addendum).

## Reports (`reports/*.md`)
- FINAL_VERIFICATION_REPORT.md
- PREDICTIVE_VALIDATION_REPORT.md
- PROTOCOL_DEVIATIONS.md
- RESEARCH_LIMITATIONS.md
- SCIENTIFIC_INTERPRETATION.md
- SIMULATION_INTEGRITY_AUDIT.md
- STAGE_B_ADDENDUM_REPEAT.md
- UPDATED_RESEARCH_ASSESSMENT.md

## Scripts (`scripts/`, run with `python -I`)
s00-s05 Stage A (frozen); b01 inventory, b02 per-run checks, b03 incident spectrum, b04 comparison, b05 decision analysis, b06 figures, b07 claim audit, b08/b08b reports, b09 exploratory boundaries, b10 final verification, b11 this index.
