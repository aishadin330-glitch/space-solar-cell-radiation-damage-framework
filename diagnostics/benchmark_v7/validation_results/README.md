# CSDA vs MULASSIS validation (benchmark v7)

Question: does the built-in CSDA proton model select the same coverglass thickness as MULASSIS for the perovskite cell under the ISS AP9 one-year proton spectrum? Status: planar fluence and dose now exist for 5, 25, 50 um (recovered original output text; 100 um planar and dose are pasted session text, the 100 um dose is cut-incompatible). Start with `reports/final_scientific_report.md`.

## Re-run everything
```
python -I diagnostics/benchmark_v7/validation_results/scripts/run_validation.py
python -I diagnostics/benchmark_v7/validation_results/scripts/make_figures.py
python -m pytest tests -q > diagnostics/benchmark_v7/validation_results/logs/full_test_suite.log
python -I diagnostics/benchmark_v7/validation_results/scripts/write_reports.py
```

Inputs are existing files only (`diagnostics/benchmark_v7/native_exports/`, the pasted 100 um text, `paper_stack.yaml`, `diagnostics/srniel/`); `processed_data/provenance/` holds pasted texts and script backups (the 18:37:02 5 um run is kept there and is **not used**). Folder `t05` is the 5 um folder. Configuration status and data provenance are separate columns in `tables/simulation_classification.csv`.

## Run coverage

| simulation | configuration_status | provenance | reason |
|---|---|---|---|
| T005_planar | PROVISIONAL | RECOVERED_ORIGINAL_OUTPUT_TEXT | C13 |
| T005_dose | VALIDATED | RECOVERED_ORIGINAL_OUTPUT_TEXT | all checks pass (LIMIT items remain, see configuration_validation.csv) |
| T025_planar | VALIDATED | RECOVERED_ORIGINAL_OUTPUT_TEXT | all checks pass (LIMIT items remain, see configuration_validation.csv) |
| T025_dose | VALIDATED | RECOVERED_ORIGINAL_OUTPUT_TEXT | all checks pass (LIMIT items remain, see configuration_validation.csv) |
| T050_planar | VALIDATED | RECOVERED_ORIGINAL_OUTPUT_TEXT | all checks pass (LIMIT items remain, see configuration_validation.csv) |
| T050_dose | VALIDATED | NATIVE_EXPORT_USER_SAVED | all checks pass (LIMIT items remain, see configuration_validation.csv) |
| T100_planar_104157 | INCOMPATIBLE | PASTED_SESSION_TEXT | C09 failed |
| T100_planar_104733 | PROVISIONAL | PASTED_SESSION_TEXT | C13 |
| T100_dose_105737 | INCOMPATIBLE | PASTED_SESSION_TEXT | C09 failed |
| T100_dose_110218 | INCOMPATIBLE | PASTED_SESSION_TEXT | C08 failed; C09 failed |
| T100_omni_111124 | INCOMPATIBLE | PASTED_SESSION_TEXT | C09 failed |

## Contents
- `scripts/`: `mulassis_native.py` (parsers), `run_validation.py` (inventory, checks, provenance, tables, CSDA re-run, decomposition, DDD, decision ranges), `make_figures.py`, `write_reports.py`.
- `tables/`: inventory (SHA-256, provenance), configuration checks, classification, fluence, dose, comparison, transmission, spectral metrics, DDD, decomposition, hypothetical-limit tables, user-value check.
- `processed_data/`: CSDA spectra, per-bin comparisons for 5/25/50/100 um, MULASSIS boundary-4 spectra, fine CSDA scan, `results.json`, `extracted_zips/` (preserved), `provenance/`.
- `figures/`: fig01-fig12 as PNG (300 dpi), PDF, SVG. `reports/`: final_scientific_report, benchmark_validation_report, research_findings, limitations. `logs/`.

## Conventions
Per-bin MULASSIS fluence = particles/cm2 per bin (summed, never multiplied by a width); differential = per-bin / width. Dose: 1 rad = 0.01 Gy. delta = (MC - CSDA)/CSDA; T = forward fluence at boundary 4 / forward fluence at boundary 1 (measured). Boundary 4 = perovskite entrance is the project convention.

