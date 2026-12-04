# CSDA vs MULASSIS validation (benchmark v7)

Question: does the simplified built-in CSDA proton model agree with MULASSIS (Geant4) well enough to choose a minimum SiO2 coverglass thickness for the (ThMA)2(MA)2Pb3I10 + MoS2/graphene cell under the ISS AP9 one-year proton spectrum?
Status: **partly answerable.** Planar fluence exists only for 50 um (pasted text; the native files are 0 bytes) and 100 um (pasted text); none exists for 5 and 25 um (see `tables/simulation_inventory.csv`). The dose runs for 5/25/50 um exist as native files. Start with `reports/research_findings.md`, then `reports/benchmark_validation_report.md` and `reports/limitations.md`.

## Re-run everything
```
python -I diagnostics/benchmark_v7/validation_results/scripts/run_validation.py   # tables/, processed_data/, logs/   (~1 min)
python -I diagnostics/benchmark_v7/validation_results/scripts/make_figures.py     # figures/ (PNG 300 dpi, PDF, SVG)
python -I diagnostics/benchmark_v7/validation_results/scripts/write_reports.py    # reports/ (numbers read from tables/)
python -m pytest tests/test_validation_native.py                                  # parsers and spectral helpers
```
Inputs are only existing files: `diagnostics/benchmark_v7/native_exports/` (read-only; zip members are copied to `processed_data/extracted_zips/`), the pasted 100 um text (`processed_data/provenance/pasted_100um_mulassis_text.txt`, a verbatim copy of the session paste; parsed blocks in `diagnostics/ddd_comparison_t100/inputs/`) and the pasted 50 um planar `.mlo`+`.mlr` (`processed_data/provenance/pasted_50um_planar_text.txt`, recovered verbatim from the session transcript), `paper_stack.yaml`, `diagnostics/srniel/`. No MULASSIS simulation is run, nothing is calibrated, no input is modified.

## Contents
| path | what |
|---|---|
| `scripts/mulassis_native.py` | parsers: macro, report (.mlr), dose .mlo |
| `scripts/run_validation.py` | inventory, configuration checks C01-C21, classification, fluence/dose tables, CSDA re-run, spectral metrics, DDD, threshold sensitivity |
| `scripts/make_figures.py`, `scripts/write_reports.py` | figures, reports |
| `tables/simulation_inventory.csv` | every expected file: present / empty / missing / inside zip |
| `tables/configuration_validation.csv`, `simulation_classification.csv` | per-check results; VALIDATED / PROVISIONAL / INCOMPATIBLE / NO_RESULTS per simulation |
| `tables/mulassis_fluence_summary.csv` | totals, errors, forward+backward check, T, R (50 and 100 um, pasted text; 5/25 rows are marked MISSING) |
| `tables/mulassis_dose_summary.csv` | per-layer dose (rad, Gy), errors, areal density |
| `tables/csda_mulassis_comparison.csv` | delta = (MC - CSDA)/CSDA and r = MC/CSDA per layer and for the 100 um fluence |
| `tables/spectral_comparison_metrics.csv` | MAE, RMSE, normalised errors, mean energy, energy regions (50 and 100 um) |
| `tables/ddd_summary.csv`, `csda_transmitted_summary.csv`, `perovskite_dose_vs_thickness.csv` | DDD (4 NIEL scenarios), CSDA T/R/areal density, dose trend and CSDA-equivalent thickness |
| `tables/minimum_thickness_threshold_sensitivity.csv`, `decision_disagreement_windows.csv` | minimum thickness under HYPOTHETICAL dose limits (no justified criterion exists) |
| `tables/user_supplied_values_check.csv`, `source_spectrum_screenshot_check.csv` | the preliminary numbers in the request vs traceable files; screenshot vs pipeline spectrum |
| `processed_data/` | CSDA boundary-4 spectra, 50 and 100 um per-bin comparisons, MULASSIS boundary-4 spectra (all runs), fine CSDA thickness scan, `results.json` |
| `figures/fig01 ... fig12` | the 12 requested figures (all three formats) |

## Conventions
Per-bin MULASSIS fluence = particles/cm2 per bin (summed, never multiplied by a width); differential = per-bin / width, labelled. Dose: 1 rad = 0.01 Gy. delta = (MC - CSDA)/CSDA, r = MC/CSDA, T = forward fluence at boundary 4 / forward fluence at boundary 1, R = (1 - T) x 100 %. Boundary 4 = perovskite entrance is the project convention, not recorded in any file.
