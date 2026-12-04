# CSDA vs MULASSIS validation

The minimum tested thickness is unresolved. There is no justified dose, displacement-damage or power-retention criterion for this cell. A continuous optimum cannot be inferred from four Monte Carlo thickness cases.

## Run coverage

| simulation | classification | reason |
|---|---|---|
| T005_planar | NO_RESULTS | no result data |
| T005_dose | PROVISIONAL | C12; C18; C20 |
| T025_planar | NO_RESULTS | no result data |
| T025_dose | PROVISIONAL | C12; C18; C20 |
| T050_planar | PROVISIONAL | C20 |
| T050_dose | VALIDATED | all checks pass (LIMIT items remain, see configuration_validation.csv) |
| T100_planar_104157 | INCOMPATIBLE | C09 failed |
| T100_planar_104733 | PROVISIONAL | C13; C20 |
| T100_dose_105737 | INCOMPATIBLE | C09 failed |
| T100_dose_110218 | INCOMPATIBLE | C08 failed; C09 failed |
| T100_omni_111124 | INCOMPATIBLE | C09 failed |

## Reproduction

From the project root, run these commands in order.

```
python -I diagnostics/benchmark_v7/validation_results/scripts/run_validation.py
python -I diagnostics/benchmark_v7/validation_results/scripts/make_figures.py
python -I diagnostics/benchmark_v7/validation_results/scripts/write_reports.py
python -m pytest tests
```

Read reports/research_findings.md for the decision, reports/benchmark_validation_report.md for numerical comparisons and reports/limitations.md for missing evidence. Tables include source paths, inventory hashes, configuration checks and hypothetical limits. Processed spectra are in processed_data and the 12 figures are under figures in PNG, PDF and SVG.

Native files and ZIP members are indexed recursively under native_exports. The 5 Âµm dose ZIP resides in t05. Pasted sources are recorded under processed_data/provenance. Previous results and scripts were preserved under ../validation_backups/20261203_225859052.
