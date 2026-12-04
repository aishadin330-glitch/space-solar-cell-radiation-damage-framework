# CSDA and MULASSIS benchmark validation

## Input inventory

| expected_name | status | found_path | size_bytes |
|---|---|---|---|
| t005_planar_mlo.txt | MISSING |  |  |
| t005_planar_mlr.txt | MISSING |  |  |
| t005_planar_macro.txt | MISSING |  |  |
| t005_dose_mlo.txt | PRESENT_INSIDE_ZIP | diagnostics/benchmark_v7/native_exports/t05/t005_native_exports.zip::diagnostics/benchmark_v7/native_exports/t005/t005_dose_mlo.txt | 802 |
| t005_dose_mlr.txt | MISSING |  |  |
| t005_dose_macro.txt | PRESENT_INSIDE_ZIP | diagnostics/benchmark_v7/native_exports/t05/t005_native_exports.zip::diagnostics/benchmark_v7/native_exports/t005/t005_dose_macro.txt | 2439 |
| t005_planar_source.png | MISSING |  |  |
| t005_planar_geometry.png | MISSING |  |  |
| t005_planar_analysis.png | MISSING |  |  |
| t005_planar_cuts.png | MISSING |  |  |
| t005_dose_analysis.png | MISSING |  |  |
| t025_planar_mlo.txt | MISSING |  |  |
| t025_planar_mlr.txt | MISSING |  |  |
| t025_planar_macro.txt | PRESENT_INSIDE_ZIP | diagnostics/benchmark_v7/native_exports/t025/t025_native_exports.zip::t025/t025_planar_macro.txt | 2591 |
| t025_dose_mlo.txt | PRESENT_INSIDE_ZIP | diagnostics/benchmark_v7/native_exports/t025/t025_native_exports.zip::t025/t025_dose_mlo.txt | 802 |
| t025_dose_mlr.txt | MISSING |  |  |
| t025_dose_macro.txt | PRESENT_INSIDE_ZIP | diagnostics/benchmark_v7/native_exports/t025/t025_native_exports.zip::t025/t025_dose_macro.txt | 2439 |
| t025_planar_source.png | MISSING |  |  |
| t025_planar_geometry.png | MISSING |  |  |
| t025_planar_analysis.png | MISSING |  |  |
| t025_planar_cuts.png | MISSING |  |  |
| t025_dose_analysis.png | MISSING |  |  |
| t050_planar_mlo.txt | PRESENT_EMPTY_0_BYTES | diagnostics/benchmark_v7/native_exports/t050/t050_planar_mlo.txt.txt | 0 |
| t050_planar_mlr.txt | PRESENT_EMPTY_0_BYTES | diagnostics/benchmark_v7/native_exports/t050/t050_planar_mlr.txt.txt | 0 |
| t050_planar_macro.txt | MISSING |  |  |
| t050_dose_mlo.txt | PRESENT | diagnostics/benchmark_v7/native_exports/t050/t050_dose_mlo.txt | 802 |
| t050_dose_mlr.txt | PRESENT | diagnostics/benchmark_v7/native_exports/t050/t050_dose_mlr.txt | 1.358e+04 |
| t050_dose_macro.txt | PRESENT | diagnostics/benchmark_v7/native_exports/t050/t050_dose_macro.txt | 2439 |
| t050_planar_source.png | PRESENT | diagnostics/benchmark_v7/native_exports/t050/t050_planar_source.png.png | 1.437e+05 |
| t050_planar_geometry.png | PRESENT | diagnostics/benchmark_v7/native_exports/t050/t050_planar_geometry.png.png | 1.093e+05 |
| t050_planar_analysis.png | PRESENT | diagnostics/benchmark_v7/native_exports/t050/t050_planar_analysis.png.png | 9.383e+04 |
| t050_planar_cuts.png | PRESENT | diagnostics/benchmark_v7/native_exports/t050/t050_planar_cuts.png.png | 7.735e+04 |
| t050_dose_analysis.png | PRESENT | diagnostics/benchmark_v7/native_exports/t050/t050_dose_analysis.png.png | 6.45e+04 |
| t100_planar_mlo.txt | MISSING |  |  |
| t100_planar_mlr.txt | MISSING |  |  |
| t100_planar_macro.txt | MISSING |  |  |
| t100_dose_mlo.txt | MISSING |  |  |
| t100_dose_mlr.txt | MISSING |  |  |
| t100_dose_macro.txt | MISSING |  |  |
| t100_planar_source.png | MISSING |  |  |
| t100_planar_geometry.png | MISSING |  |  |
| t100_planar_analysis.png | MISSING |  |  |
| t100_planar_cuts.png | MISSING |  |  |
| t100_dose_analysis.png | MISSING |  |  |
| (not a native file) | NON_NATIVE_PASTED_TEXT | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt | 1.982e+05 |
| (derived) | DERIVED | diagnostics/ddd_comparison_t100/inputs/mulassis_blocks.csv | 2.369e+05 |
| (not a native file) | NON_NATIVE_PASTED_TEXT | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_50um_planar_text.txt | 5.252e+04 |

## Configuration checks

| simulation | created_stamp | classification | reason |
|---|---|---|---|
| T005_planar |  | NO_RESULTS | no result data |
| T005_dose | 15:48:49 | PROVISIONAL | C12; C18; C20 |
| T025_planar |  | NO_RESULTS | no result data |
| T025_dose | 15:34:44 | PROVISIONAL | C12; C18; C20 |
| T050_planar | 15:09:48 | PROVISIONAL | C20 |
| T050_dose | 15:23:31 | VALIDATED | all checks pass (LIMIT items remain, see configuration_validation.csv) |
| T100_planar_104157 | 10:41:57 | INCOMPATIBLE | C09 failed |
| T100_planar_104733 | 10:47:33 | PROVISIONAL | C13; C20 |
| T100_dose_105737 | 10:57:37 | INCOMPATIBLE | C09 failed |
| T100_dose_110218 | 11:02:18 | INCOMPATIBLE | C08 failed; C09 failed |
| T100_omni_111124 | 11:11:24 | INCOMPATIBLE | C09 failed |

| simulation | check | expected | found | status |
|---|---|---|---|---|
| T005_planar | C01 result file non-empty | fluence .mlo/.mlr with data | no planar .mlo/.mlr content | FAIL |
| T005_planar | C02 'File Created' stamp equals the stamp stated by the user | 15:44:51 | no file content | NOT_VERIFIABLE |
| T005_planar | C03 MULASSIS tag | tag ml-v01-26 |  | NOT_VERIFIABLE |
| T005_planar | C03 Geant4 version | geant4-10-01-patch-03 |  | NOT_VERIFIABLE |
| T005_planar | C04 seven layers: materials and thicknesses | see paper_stack.yaml | none | NOT_VERIFIABLE |
| T005_planar | C06 material densities (g/cm3) | see paper_stack.yaml | none | NOT_VERIFIABLE |
| T005_planar | C07 physics list | QBBC |  | NOT_VERIFIABLE |
| T005_planar | C08/C09 cuts | reference set | none | NOT_VERIFIABLE |
| T005_planar | C11 number of primaries | 1000000 |  | NOT_VERIFIABLE |
| T005_planar | C12 incident particle/fluence/position | proton, 8.5289e9, front face | no report | NOT_VERIFIABLE |
| T005_planar | C13 beam direction | normal incidence | none | NOT_VERIFIABLE |
| T005_planar | C15 fluence analysis settings | as stated | none | NOT_VERIFIABLE |
| T005_planar | C18 histories completed | 1000000 | no report | NOT_VERIFIABLE |
| T005_planar | C20 files are native MULASSIS exports (not pasted text) | native .mlo and .mlr | report (.mlr) missing | NOT_VERIFIABLE |
| T005_dose | C12 incident particle/fluence/position | proton, 8.5289e9, front face | no report | NOT_VERIFIABLE |
| T005_dose | C18 histories completed | 1000000 | no report | NOT_VERIFIABLE |
| T005_dose | C20 files are native MULASSIS exports (not pasted text) | native .mlo and .mlr | report (.mlr) missing | NOT_VERIFIABLE |
| T025_planar | C01 result file non-empty | fluence .mlo/.mlr with data | no planar .mlo/.mlr content | FAIL |
| T025_planar | C02 'File Created' stamp equals the stamp stated by the user | 15:31:40 | no file content | NOT_VERIFIABLE |
| T025_planar | C03 MULASSIS tag | tag ml-v01-26 |  | NOT_VERIFIABLE |
| T025_planar | C03 Geant4 version | geant4-10-01-patch-03 |  | NOT_VERIFIABLE |
| T025_planar | C12 incident particle/fluence/position | proton, 8.5289e9, front face | no report | NOT_VERIFIABLE |
| T025_planar | C18 histories completed | 1000000 | no report | NOT_VERIFIABLE |
| T025_planar | C20 files are native MULASSIS exports (not pasted text) | native .mlo and .mlr | report (.mlr) missing | NOT_VERIFIABLE |
| T025_dose | C12 incident particle/fluence/position | proton, 8.5289e9, front face | no report | NOT_VERIFIABLE |
| T025_dose | C18 histories completed | 1000000 | no report | NOT_VERIFIABLE |
| T025_dose | C20 files are native MULASSIS exports (not pasted text) | native .mlo and .mlr | report (.mlr) missing | NOT_VERIFIABLE |
| T050_planar | C20 files are native MULASSIS exports (not pasted text) | native .mlo and .mlr | pasted text | NOT_VERIFIABLE |
| T100_planar_104157 | C09 region_01 cuts: gamma/e-/e+ = 1 um (reference set of the 5/25/50 um runs) | 1 um | no region_01 printed | FAIL |
| T100_planar_104157 | C13 beam direction | normal incidence | inferred only | NOT_VERIFIABLE |
| T100_planar_104157 | C20 files are native MULASSIS exports (not pasted text) | native .mlo and .mlr | pasted text | NOT_VERIFIABLE |
| T100_planar_104733 | C13 beam direction | normal incidence | inferred only | NOT_VERIFIABLE |
| T100_planar_104733 | C20 files are native MULASSIS exports (not pasted text) | native .mlo and .mlr | pasted text | NOT_VERIFIABLE |
| T100_dose_105737 | C09 region_01 cuts: gamma/e-/e+ = 1 um (reference set of the 5/25/50 um runs) | 1 um | {'gamma': '10 nm', 'electron': '10 nm', 'positron': '10 nm'} | FAIL |
| T100_dose_105737 | C13 beam direction | normal incidence | inferred only | NOT_VERIFIABLE |
| T100_dose_105737 | C20 files are native MULASSIS exports (not pasted text) | native .mlo and .mlr | pasted text | NOT_VERIFIABLE |
| T100_dose_110218 | C03 Geant4 version | geant4-10-01-patch-03 |  | NOT_VERIFIABLE |
| T100_dose_110218 | C08 applied default cut printed by the report | 10 nm | 10 Ang | FAIL |
| T100_dose_110218 | C09 region_01 cuts: gamma/e-/e+ = 1 um (reference set of the 5/25/50 um runs) | 1 um | {'gamma': '10 Ang', 'electron': '10 Ang', 'positron': '10 Ang'} | FAIL |
| T100_dose_110218 | C13 beam direction | normal incidence | inferred only | NOT_VERIFIABLE |
| T100_dose_110218 | C20 files are native MULASSIS exports (not pasted text) | native .mlo and .mlr | pasted text | NOT_VERIFIABLE |
| T100_omni_111124 | C09 region_01 cuts: gamma/e-/e+ = 1 um (reference set of the 5/25/50 um runs) | 1 um | {'gamma': '10 nm', 'electron': '10 nm', 'positron': '10 nm'} | FAIL |
| T100_omni_111124 | C13 beam direction | normal incidence | inferred only | NOT_VERIFIABLE |
| T100_omni_111124 | C20 files are native MULASSIS exports (not pasted text) | native .mlo and .mlr | pasted text | NOT_VERIFIABLE |

The complete checks, including source, versions, geometry, histories, fluence and limits, are in tables/configuration_validation.csv.

## Forward transmission

The forward range is 0â€“90Â°. T is the measured forward boundary-4 fluence divided by the measured forward boundary-1 fluence. R is 100 Ã— (1 âˆ’ T). Angular closure and its residual are tabulated for each boundary.

| thickness_um | run_stamp | kind | boundary | total_fluence_cm2 | stat_error_cm2 | T_forward_b4_over_b1 | R_percent | total_minus_fb_rel | source |
|---|---|---|---|---|---|---|---|---|---|
| 50 | 15:09:48 | planar | 1 | 8.529e+09 | 8.529e+06 |  |  | 2.015e-06 | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_50um_planar_text.txt |
| 50 | 15:09:48 | planar | 4 | 2.501e+09 | 4.618e+06 | 0.2932 | 70.68 | -4.042e-06 | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_50um_planar_text.txt |
| 100 | 10:41:57 | planar | 1 | 8.529e+09 | 8.529e+06 |  |  | 1.25e-06 | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt |
| 100 | 10:41:57 | planar | 4 | 1.706e+09 | 3.814e+06 | 0.2 | 80 | 2.678e-07 | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt |
| 100 | 10:47:33 | planar | 1 | 8.529e+09 | 8.529e+06 |  |  | 1.25e-06 | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt |
| 100 | 10:47:33 | planar | 4 | 1.706e+09 | 3.814e+06 | 0.2 | 80 | 2.678e-07 | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt |
| 100 | 11:11:24 | omni | 1 | 8.529e+09 | 8.529e+06 |  |  | 2.442e-06 | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt |
| 100 | 11:11:24 | omni | 4 | 1.714e+09 | 3.876e+06 | 0.201 | 79.9 | -1.523e-07 | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt |

## Dose by layer

| thickness_um | simulation | layer | dose_Gy | error_Gy | classification | source |
|---|---|---|---|---|---|---|
| 5 | T005_dose | coverglass | 254.1 | 0.1509 | PROVISIONAL | diagnostics/benchmark_v7/native_exports/t05/t005_native_exports.zip::diagnostics/benchmark_v7/native_exports/t005/t005_dose_mlo.txt |
| 5 | T005_dose | Au | 57.42 | 0.07102 | PROVISIONAL | diagnostics/benchmark_v7/native_exports/t05/t005_native_exports.zip::diagnostics/benchmark_v7/native_exports/t005/t005_dose_mlo.txt |
| 5 | T005_dose | graphene | 228.1 | 0.4905 | PROVISIONAL | diagnostics/benchmark_v7/native_exports/t05/t005_native_exports.zip::diagnostics/benchmark_v7/native_exports/t005/t005_dose_mlo.txt |
| 5 | T005_dose | perovskite | 100.1 | 0.1321 | PROVISIONAL | diagnostics/benchmark_v7/native_exports/t05/t005_native_exports.zip::diagnostics/benchmark_v7/native_exports/t005/t005_dose_mlo.txt |
| 5 | T005_dose | MoS2 | 120.4 | 0.2011 | PROVISIONAL | diagnostics/benchmark_v7/native_exports/t05/t005_native_exports.zip::diagnostics/benchmark_v7/native_exports/t005/t005_dose_mlo.txt |
| 5 | T005_dose | FTO | 105.2 | 0.1321 | PROVISIONAL | diagnostics/benchmark_v7/native_exports/t05/t005_native_exports.zip::diagnostics/benchmark_v7/native_exports/t005/t005_dose_mlo.txt |
| 5 | T005_dose | substrate_glass | 173 | 0.2273 | PROVISIONAL | diagnostics/benchmark_v7/native_exports/t05/t005_native_exports.zip::diagnostics/benchmark_v7/native_exports/t005/t005_dose_mlo.txt |
| 25 | T025_dose | coverglass | 134.9 | 0.08508 | PROVISIONAL | diagnostics/benchmark_v7/native_exports/t025/t025_native_exports.zip::t025/t025_dose_mlo.txt |
| 25 | T025_dose | Au | 22.51 | 0.04359 | PROVISIONAL | diagnostics/benchmark_v7/native_exports/t025/t025_native_exports.zip::t025/t025_dose_mlo.txt |
| 25 | T025_dose | graphene | 81.25 | 0.2416 | PROVISIONAL | diagnostics/benchmark_v7/native_exports/t025/t025_native_exports.zip::t025/t025_dose_mlo.txt |
| 25 | T025_dose | perovskite | 37.86 | 0.07809 | PROVISIONAL | diagnostics/benchmark_v7/native_exports/t025/t025_native_exports.zip::t025/t025_dose_mlo.txt |
| 25 | T025_dose | MoS2 | 45.82 | 0.1264 | PROVISIONAL | diagnostics/benchmark_v7/native_exports/t025/t025_native_exports.zip::t025/t025_dose_mlo.txt |
| 25 | T025_dose | FTO | 40.64 | 0.07957 | PROVISIONAL | diagnostics/benchmark_v7/native_exports/t025/t025_native_exports.zip::t025/t025_dose_mlo.txt |
| 25 | T025_dose | substrate_glass | 65.81 | 0.1334 | PROVISIONAL | diagnostics/benchmark_v7/native_exports/t025/t025_native_exports.zip::t025/t025_dose_mlo.txt |
| 50 | T050_dose | coverglass | 93.9 | 0.06634 | VALIDATED | diagnostics/benchmark_v7/native_exports/t050/t050_dose_mlo.txt |
| 50 | T050_dose | Au | 14.84 | 0.0352 | VALIDATED | diagnostics/benchmark_v7/native_exports/t050/t050_dose_mlo.txt |
| 50 | T050_dose | graphene | 51.84 | 0.1991 | VALIDATED | diagnostics/benchmark_v7/native_exports/t050/t050_dose_mlo.txt |
| 50 | T050_dose | perovskite | 24.59 | 0.06127 | VALIDATED | diagnostics/benchmark_v7/native_exports/t050/t050_dose_mlo.txt |
| 50 | T050_dose | MoS2 | 29.83 | 0.09511 | VALIDATED | diagnostics/benchmark_v7/native_exports/t050/t050_dose_mlo.txt |
| 50 | T050_dose | FTO | 26.56 | 0.06401 | VALIDATED | diagnostics/benchmark_v7/native_exports/t050/t050_dose_mlo.txt |
| 50 | T050_dose | substrate_glass | 42.87 | 0.1092 | VALIDATED | diagnostics/benchmark_v7/native_exports/t050/t050_dose_mlo.txt |
| 100 | T100_dose_105737 | coverglass | 61.99 | 0.04995 | INCOMPATIBLE | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt report Thu Dec  3 10:57:37 2026 |
| 100 | T100_dose_105737 | Au | 7.968 | 0.02424 | INCOMPATIBLE | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt report Thu Dec  3 10:57:37 2026 |
| 100 | T100_dose_105737 | graphene | 25.83 | 0.1152 | INCOMPATIBLE | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt report Thu Dec  3 10:57:37 2026 |
| 100 | T100_dose_105737 | perovskite | 12.82 | 0.04295 | INCOMPATIBLE | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt report Thu Dec  3 10:57:37 2026 |
| 100 | T100_dose_105737 | MoS2 | 15.38 | 0.06177 | INCOMPATIBLE | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt report Thu Dec  3 10:57:37 2026 |
| 100 | T100_dose_105737 | FTO | 13.85 | 0.04404 | INCOMPATIBLE | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt report Thu Dec  3 10:57:37 2026 |
| 100 | T100_dose_105737 | substrate_glass | 21.88 | 0.07509 | INCOMPATIBLE | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt report Thu Dec  3 10:57:37 2026 |
| 100 | T100_dose_110218 | coverglass | 61.99 | 0.04995 | INCOMPATIBLE | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt report Thu Dec  3 11:02:18 2026 |
| 100 | T100_dose_110218 | Au | 7.968 | 0.02424 | INCOMPATIBLE | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt report Thu Dec  3 11:02:18 2026 |
| 100 | T100_dose_110218 | graphene | 25.83 | 0.1152 | INCOMPATIBLE | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt report Thu Dec  3 11:02:18 2026 |
| 100 | T100_dose_110218 | perovskite | 12.82 | 0.04295 | INCOMPATIBLE | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt report Thu Dec  3 11:02:18 2026 |
| 100 | T100_dose_110218 | MoS2 | 15.38 | 0.06177 | INCOMPATIBLE | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt report Thu Dec  3 11:02:18 2026 |
| 100 | T100_dose_110218 | FTO | 13.85 | 0.04404 | INCOMPATIBLE | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt report Thu Dec  3 11:02:18 2026 |
| 100 | T100_dose_110218 | substrate_glass | 21.88 | 0.07509 | INCOMPATIBLE | diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt report Thu Dec  3 11:02:18 2026 |

## Spectral comparison

Per-bin fluence is summed directly. Differential fluence is obtained by dividing by the bin width. Rebinning sums adjacent bins. Energy moments below use geometric bin centres. Units are MeV for mean energy and MeV/cmÂ² for energy-weighted fluence.

| thickness_um | rebin_factor | MAE_cm2_per_bin | RMSE_cm2_per_bin | mean_energy_csda_MeV | mean_energy_mc_MeV | energy_weighted_csda_MeV_cm2 | energy_weighted_mc_MeV_cm2 |
|---|---|---|---|---|---|---|---|
| 50 | 1 | 8.646e+05 | 1.547e+06 | 18.04 | 18.57 | 4.606e+10 | 4.643e+10 |
| 50 | 2 | 1.397e+06 | 2.505e+06 | 18.08 | 18.61 | 4.617e+10 | 4.654e+10 |
| 50 | 4 | 2.489e+06 | 4.037e+06 | 18.18 | 18.7 | 4.642e+10 | 4.676e+10 |
| 50 | 5 | 3.109e+06 | 4.64e+06 | 18.33 | 18.89 | 4.68e+10 | 4.724e+10 |
| 50 | 10 | 5.943e+06 | 9.113e+06 | 19.05 | 19.56 | 4.864e+10 | 4.893e+10 |
| 50 | 20 | 1.185e+07 | 1.554e+07 | 23.25 | 23.89 | 5.938e+10 | 5.976e+10 |
| 100 | 1 | 5.646e+05 | 1.009e+06 | 25.34 | 25.63 | 4.399e+10 | 4.371e+10 |
| 100 | 2 | 8.425e+05 | 1.579e+06 | 25.41 | 25.68 | 4.41e+10 | 4.38e+10 |
| 100 | 4 | 1.388e+06 | 2.31e+06 | 25.55 | 25.83 | 4.434e+10 | 4.406e+10 |
| 100 | 5 | 1.611e+06 | 2.696e+06 | 25.76 | 25.99 | 4.471e+10 | 4.434e+10 |
| 100 | 10 | 3.083e+06 | 5.062e+06 | 26.75 | 27.01 | 4.643e+10 | 4.608e+10 |
| 100 | 20 | 5.97e+06 | 9.38e+06 | 32.87 | 33.23 | 5.706e+10 | 5.668e+10 |

## Hypothetical dose-limit sensitivity

| dose_limit_Gy_HYPOTHETICAL | csda_min_um_among_5_25_50 | mulassis_min_um_among_5_25_50 | agree_among_5_25_50 | csda_min_um_among_5_25_50_100 | mulassis_min_um_among_5_25_50_100_flagged | agree_among_5_25_50_100 | csda_continuous_crossing_um | mulassis_continuous_crossing_um |
|---|---|---|---|---|---|---|---|---|
| 10 |  |  | True |  |  | True |  | not determined (no interpolation between MULASSIS points is made) |
| 15 |  |  | True | 100 | 100 | True | 78.44 | not determined (no interpolation between MULASSIS points is made) |
| 20 |  |  | True | 100 | 100 | True | 56.02 | not determined (no interpolation between MULASSIS points is made) |
| 25 | 50 | 50 | True | 50 | 50 | True | 41.36 | not determined (no interpolation between MULASSIS points is made) |
| 30 | 50 | 50 | True | 50 | 50 | True | 28.97 | not determined (no interpolation between MULASSIS points is made) |
| 40 | 25 | 25 | True | 25 | 25 | True | 17.25 | not determined (no interpolation between MULASSIS points is made) |
| 50 | 25 | 25 | True | 25 | 25 | True | 11.04 | not determined (no interpolation between MULASSIS points is made) |
| 75 | 5 | 25 | False | 5 | 25 | False | 3.833 | not determined (no interpolation between MULASSIS points is made) |
| 100 | 5 | 25 | False | 5 | 25 | False | 0.9117 | not determined (no interpolation between MULASSIS points is made) |
| 125 | 5 | 5 | True | 5 | 5 | True |  | not determined (no interpolation between MULASSIS points is made) |

A flagged 100 Âµm result is diagnostic only. Continuous crossings refer to the CSDA scan alone.

## Findings

The minimum tested thickness is unresolved. There is no justified dose, displacement-damage or power-retention criterion for this cell. A continuous optimum cannot be inferred from four Monte Carlo thickness cases.

At 50 µm, MULASSIS differs from CSDA by -2.06% in integrated forward fluence, -43.5% below 0.1 MeV, and -12.8% in displacement damage dose (provisional).

At 100 µm, MULASSIS differs from CSDA by -1.72% in integrated forward fluence, -41.8% below 0.1 MeV, and -8.8% in displacement damage dose (provisional).

Under the illustrative 75 Gy limit, the minimum among the 5, 25 and 50 µm cases is 5 µm for CSDA and 25 µm for MULASSIS. This limit has no qualification basis for the cell.

## Forward proton fluence at boundary 4

The repository contains native absorber dose scores at 5, 25 and 50 µm. The table below lists each scored planar comparison. Values with pasted provenance remain provisional.

| thickness_um | mc_value | mc_stat_error | csda_value | delta_pct | mc_classification |
|---|---|---|---|---|---|
| 50 | 2.501e+09 | 4.618e+06 | 2.554e+09 | -2.064 | PROVISIONAL |
| 100 | 1.706e+09 | 3.814e+06 | 1.736e+09 | -1.72 | PROVISIONAL |

Fluence is in particles/cmÂ² for the mission year. All percentage differences use CSDA as the denominator. The regional differences below show why integrated agreement alone is insufficient for a shielding decision.

| thickness_um | region_lo_MeV | region_hi_MeV | delta_total_pct | share_of_csda_total_pct |
|---|---|---|---|---|
| 50 | 0.01 | 0.1 | -43.52 | 0.9852 |
| 50 | 0.1 | 1 | -4.951 | 13.2 |
| 50 | 1 | 3 | -2.921 | 31.28 |
| 50 | 3 | 5 | -1.246 | 16.01 |
| 50 | 5 | 10 | 0.02125 | 15.16 |
| 50 | 10 | 30 | -0.03397 | 11.14 |
| 50 | 30 | 100 | 1.107 | 7.366 |
| 50 | 100 | 1000 | 1.027 | 4.866 |
| 100 | 0.01 | 0.1 | -41.75 | 0.448 |
| 100 | 0.1 | 1 | -4.235 | 7.063 |
| 100 | 1 | 3 | -3.002 | 24.9 |
| 100 | 3 | 5 | -2.141 | 16.11 |
| 100 | 5 | 10 | -0.3455 | 17.86 |
| 100 | 10 | 30 | -0.179 | 15.67 |
| 100 | 30 | 100 | 0.02963 | 10.79 |
| 100 | 100 | 1000 | -0.7642 | 7.153 |

## Perovskite absorbed dose

| thickness_um | mc_value | mc_stat_error | csda_value | delta_pct | mc_classification |
|---|---|---|---|---|---|
| 5 | 100.1 | 0.1321 | 68.78 | 45.52 | PROVISIONAL |
| 25 | 37.86 | 0.07809 | 32.51 | 16.43 | PROVISIONAL |
| 50 | 24.59 | 0.06127 | 22.06 | 11.49 | VALIDATED |
| 100 | 12.82 | 0.04295 | 12.15 | 5.536 | INCOMPATIBLE |

Dose and its Monte Carlo statistical error are in Gy. The model differences can change which tested thickness passes a hypothetical dose limit. Each disagreement interval includes the lower endpoint and excludes the upper endpoint, before rounding.

| thickness_um | disagreement_window_Gy |
|---|---|
| 5 | 68.78 - 100.08 |
| 25 | 32.51 - 37.86 |
| 50 | 22.06 - 24.59 |
| 100 | 12.15 - 12.83 |

## Displacement damage dose

| thickness_um | value | stat_error | delta_pct | classification |
|---|---|---|---|---|
| 50 | 5.978e+07 | 2.21e+05 | -12.8 | PROVISIONAL |
| 100 | 2.791e+07 | 1.308e+05 | -8.824 | PROVISIONAL |

DDD is in MeV/g, calculated from the forward planar spectrum with the existing perovskite SR-NIEL total_srim scenario. The other three scenarios are in tables/ddd_summary.csv.

CSDA can describe the broad attenuation trend. The dose and damage comparisons do not establish that it selects the same acceptable coverglass as MULASSIS.

## Limitations

## Unavailable native evidence

| thickness_um | simulation | expected_name | status |
|---|---|---|---|
| 5 | planar | t005_planar_mlo.txt | MISSING |
| 5 | planar | t005_planar_mlr.txt | MISSING |
| 5 | planar | t005_planar_macro.txt | MISSING |
| 5 | dose | t005_dose_mlr.txt | MISSING |
| 5 | planar | t005_planar_source.png | MISSING |
| 5 | planar | t005_planar_geometry.png | MISSING |
| 5 | planar | t005_planar_analysis.png | MISSING |
| 5 | planar | t005_planar_cuts.png | MISSING |
| 5 | dose | t005_dose_analysis.png | MISSING |
| 25 | planar | t025_planar_mlo.txt | MISSING |
| 25 | planar | t025_planar_mlr.txt | MISSING |
| 25 | dose | t025_dose_mlr.txt | MISSING |
| 25 | planar | t025_planar_source.png | MISSING |
| 25 | planar | t025_planar_geometry.png | MISSING |
| 25 | planar | t025_planar_analysis.png | MISSING |
| 25 | planar | t025_planar_cuts.png | MISSING |
| 25 | dose | t025_dose_analysis.png | MISSING |
| 50 | planar | t050_planar_mlo.txt | PRESENT_EMPTY_0_BYTES |
| 50 | planar | t050_planar_mlr.txt | PRESENT_EMPTY_0_BYTES |
| 50 | planar | t050_planar_macro.txt | MISSING |
| 100 | planar | t100_planar_mlo.txt | MISSING |
| 100 | planar | t100_planar_mlr.txt | MISSING |
| 100 | planar | t100_planar_macro.txt | MISSING |
| 100 | dose | t100_dose_mlo.txt | MISSING |
| 100 | dose | t100_dose_mlr.txt | MISSING |
| 100 | dose | t100_dose_macro.txt | MISSING |
| 100 | planar | t100_planar_source.png | MISSING |
| 100 | planar | t100_planar_geometry.png | MISSING |
| 100 | planar | t100_planar_analysis.png | MISSING |
| 100 | planar | t100_planar_cuts.png | MISSING |
| 100 | dose | t100_dose_analysis.png | MISSING |

## Configuration and interpretation

Boundary 4 is treated as the perovskite entrance by the project convention. The full injected AP9 spectrum and the effective production cuts in individual layers remain unverified. Configuration failures and unavailable checks are listed by run in the validation report.

Pasted results carry transcription uncertainty. Low Monte Carlo error addresses sampling only. Error propagation assumes independent bins. The covariance between boundary crossings and the independence of different runs are unknown.

CSDA transports straight-ahead primary protons with local energy deposition. The contribution of secondary particles, scattering and low-energy stopping-power approximations to the dose differences has not been isolated. Material and NIEL uncertainties are unquantified.

Planar and omnidirectional scores have different angular weighting. Absorbed dose and displacement damage dose measure different physical effects. Power retention requires additional material-specific evidence.
