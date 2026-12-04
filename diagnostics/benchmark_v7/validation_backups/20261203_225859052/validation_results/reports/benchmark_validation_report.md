# Benchmark validation report: built-in CSDA model vs MULASSIS (ISS AP9, one year, 7-layer perovskite stack)

Everything below was produced by `scripts/run_validation.py` from existing files; **no MULASSIS simulation was run**, no input file was modified, no MULASSIS number was estimated from another thickness, and the CSDA model was not calibrated to MULASSIS. Statistical errors are MULASSIS 1-sigma errors (assumed; the export does not define them) and are kept apart from systematic differences. Source of every number: the CSV named in each section (all in `tables/`).

## 1. Inventory: what exists

Of the files the request lists for 5, 25, 50 and 100 um, **29 are missing** (full list `tables/simulation_inventory.csv`). Present:

| expected_name | status | found_path | size_bytes |
|---|---|---|---|
| t005_dose_mlo.txt | PRESENT_INSIDE_ZIP | diagnostics/benchmark_v7/native_exports/t05/t005_native_exports.zip::diagnostics/benchmark_v7/native_exports/t005/t005_dose_mlo.txt | 802 |
| t005_dose_macro.txt | PRESENT_INSIDE_ZIP | diagnostics/benchmark_v7/native_exports/t05/t005_native_exports.zip::diagnostics/benchmark_v7/native_exports/t005/t005_dose_macro.txt | 2439 |
| t025_planar_macro.txt | PRESENT_INSIDE_ZIP | diagnostics/benchmark_v7/native_exports/t025/t025_native_exports.zip::t025/t025_planar_macro.txt | 2591 |
| t025_dose_mlo.txt | PRESENT_INSIDE_ZIP | diagnostics/benchmark_v7/native_exports/t025/t025_native_exports.zip::t025/t025_dose_mlo.txt | 802 |
| t025_dose_macro.txt | PRESENT_INSIDE_ZIP | diagnostics/benchmark_v7/native_exports/t025/t025_native_exports.zip::t025/t025_dose_macro.txt | 2439 |
| t050_dose_mlo.txt | PRESENT | diagnostics/benchmark_v7/native_exports/t050/t050_dose_mlo.txt | 802 |
| t050_dose_mlr.txt | PRESENT | diagnostics/benchmark_v7/native_exports/t050/t050_dose_mlr.txt | 1.358e+04 |
| t050_dose_macro.txt | PRESENT | diagnostics/benchmark_v7/native_exports/t050/t050_dose_macro.txt | 2439 |
| t050_planar_source.png | PRESENT | diagnostics/benchmark_v7/native_exports/t050/t050_planar_source.png.png | 1.437e+05 |
| t050_planar_geometry.png | PRESENT | diagnostics/benchmark_v7/native_exports/t050/t050_planar_geometry.png.png | 1.093e+05 |
| t050_planar_analysis.png | PRESENT | diagnostics/benchmark_v7/native_exports/t050/t050_planar_analysis.png.png | 9.383e+04 |
| t050_planar_cuts.png | PRESENT | diagnostics/benchmark_v7/native_exports/t050/t050_planar_cuts.png.png | 7.735e+04 |
| t050_dose_analysis.png | PRESENT | diagnostics/benchmark_v7/native_exports/t050/t050_dose_analysis.png.png | 6.45e+04 |

Planar fluence outputs (the quantity the validation needs most):

| expected_name | status | found_path | size_bytes |
|---|---|---|---|
| t005_planar_mlo.txt | MISSING |  |  |
| t005_planar_mlr.txt | MISSING |  |  |
| t025_planar_mlo.txt | MISSING |  |  |
| t025_planar_mlr.txt | MISSING |  |  |
| t050_planar_mlo.txt | PRESENT_EMPTY_0_BYTES | diagnostics/benchmark_v7/native_exports/t050/t050_planar_mlo.txt.txt | 0 |
| t050_planar_mlr.txt | PRESENT_EMPTY_0_BYTES | diagnostics/benchmark_v7/native_exports/t050/t050_planar_mlr.txt.txt | 0 |

Consequences: **no native MULASSIS planar fluence file with content exists for 5, 25 or 50 um**. The 50 um planar `.mlo/.mlr` are 0-byte files, but their content was later supplied as pasted text (`processed_data/provenance/pasted_50um_planar_text.txt`, verbatim, recovered from the session) and is used here as provisional data; for 25 um only the planar *macro* exists; for 5 um nothing. Dose `.mlo` files exist for 5, 25, 50 um (25 and 5 inside zips; the 5 um zip sits in folder `t05`, not `t005`); a dose `.mlr` exists for 50 um only. For 100 um there is **no native file at all**: the only MULASSIS 100 um data are the text pasted into the session (kept verbatim in `processed_data/provenance/pasted_100um_mulassis_text.txt`). The PNG screenshots exist for 50 um only (source, geometry, analysis, cuts for the planar run; dose analysis for the dose run).

## 2. Configuration validation and classification

Checks C01-C21 per simulation: `tables/configuration_validation.csv`. Rule: NO_RESULTS = no result data; INCOMPATIBLE = a checked setting differs from the reference set; PROVISIONAL = nothing differs but something cannot be verified (no `.mlr`, pasted text, unrecorded beam); VALIDATED = every checkable item passes and a native `.mlr` exists. LIMIT items (below) apply to every run and are not used for classification.

| simulation | created_stamp | user_stamp | classification | reason |
|---|---|---|---|---|
| T005_planar |  | 15:44:51 | NO_RESULTS | no result data |
| T005_dose | 15:48:49 | 15:48:49 | PROVISIONAL | C12; C18; C20 |
| T025_planar |  | 15:31:40 | NO_RESULTS | no result data |
| T025_dose | 15:34:44 | 15:34:44 | PROVISIONAL | C12; C18; C20 |
| T050_planar | 15:09:48 | 15:09:48 | PROVISIONAL | C20 |
| T050_dose | 15:23:31 | 15:23:31 | VALIDATED | all checks pass (LIMIT items remain, see configuration_validation.csv) |
| T100_planar_104157 | 10:41:57 |  | INCOMPATIBLE | C09 failed |
| T100_planar_104733 | 10:47:33 | 10:47:33 | PROVISIONAL | C13; C20 |
| T100_dose_105737 | 10:57:37 |  | INCOMPATIBLE | C09 failed |
| T100_dose_110218 | 11:02:18 |  | INCOMPATIBLE | C08 failed; C09 failed |
| T100_omni_111124 | 11:11:24 |  | INCOMPATIBLE | C09 failed |

Verified: stamps equal the stamps you stated for every run whose file has content (50/25/5 um dose; 50 um planar 15:09:48; 100 um planar 10:47:33); MULASSIS `tag ml-v01-26` and `geant4-10-01-patch-03` in every dose `.mlo`; seven layers, thicknesses and densities equal `paper_stack.yaml` (coverglass 5/25/50 from the macro/`.mlo`, 50 and 100 from the reports); expected total stack 6.435 / 26.435 / 51.435 / 101.435 um reproduced (macros, 50 um report 51.435, 100 um report 101.435); QBBC; 1,000,000 primaries; incident fluence 8.5289e9 cm-2 (50 and 100 um reports); fluence analysis PLANAR, proton, boundaries 1 and 4, log, 100 bins, 10 keV-1 GeV, default angles (macro/screenshot); dose in rad, layers 1-7. The pasted 50 um planar report (stamp 15:09:48 = your stated stamp) passes every checkable item (geometry, materials, QBBC, cuts, 1e6 primaries, fluence 8.5289e9, position); it is PROVISIONAL only because it is pasted text, not a native file. The mtimes of the empty native 50 um planar files (20:10, 20:12) equal 15:09:48 plus the 5 h clock offset seen in the dose runs.

**Discrepancy that matters: production cuts.** The 5/25/50 um macros and the 50 um report use global cuts 0.01 um and `region_01` = 1 um for gamma/e-/e+. The 50 um planar run (15:09:48) and the 100 um planar run 10:47:33 print the same (`region_01` 1 um). The 100 um **dose** run 10:57:37 (the dose used in the earlier 100 um import) prints `region_01` = 10 nm, the 11:02:18 dose run 10 Angstrom, and the omnidirectional run 11:11:24 10 nm; the planar run 10:41:57 has no `region_01`. These runs are therefore classified INCOMPATIBLE for like-for-like use with the 5/25/50 um set. Evidence on whether it matters: (i) the two planar runs with *different* region setups (10:41:57 and 10:47:33) have **bit-identical** boundary-4 spectra (all 100 bins and errors identical: True), so the proton fluence does not depend on that setting; (ii) the two dose runs with 10 nm and 10 Angstrom give identical doses (True). Neither test covers 1 um vs 10 nm for **dose**, which is what is needed. A bit-identical result also hints that the region cuts may not reach the layers at all (see C10), which cannot be settled from the exports. The 100 um dose is therefore shown but flagged everywhere.

**LIMIT items (all runs):** C10 effective cut in the layers unknown (the report prints energy cuts only for the world default region; the macro line `/phys/region/add layer region_01 N` creates regions literally named `layer region_01 N` at 10 nm); C14 the per-bin source spectrum is not in any export (for 50 um planar the first 10 table rows are in a screenshot, agreeing with the pipeline spectrum to about 0.2 % at 8 of 9 comparable rows, `tables/source_spectrum_screenshot_check.csv`); C21 boundary numbering (boundary 4 = perovskite entrance) is the project's convention, not recorded in any file. The printed incident position is at/just ahead of the front face (50 um: -25.7 um vs front face -25.7175 um; 100 um: -50.8 um vs -50.7175 um; printed to 0.1 um).

## 3. MULASSIS planar fluence (50 and 100 um; both pasted text, provisional)

`tables/mulassis_fluence_summary.csv`. Per-bin values are particles/cm2 per bin and were **summed, not multiplied by bin widths**; differential values (divided by width) are used only in plots and labelled.

Coverglass 50 um (run 15:09:48):

| boundary | angle_min_deg | angle_max_deg | total_fluence_cm2 | stat_error_cm2 | forward_plus_backward_cm2 | total_minus_fb_rel | T_forward_b4_over_b1 | R_percent |
|---|---|---|---|---|---|---|---|---|
| 1 | 0 | 90 | 8.529e+09 | 8.529e+06 | 8.529e+09 | 2.015e-06 |  |  |
| 1 | 0 | 180 | 8.529e+09 | 8.529e+06 | 8.529e+09 | 2.015e-06 |  |  |
| 1 | 90 | 180 | 3.582e+05 | 5.527e+04 | 8.529e+09 | 2.015e-06 |  |  |
| 4 | 0 | 90 | 2.501e+09 | 4.618e+06 | 2.501e+09 | -4.042e-06 | 0.2932 | 70.68 |
| 4 | 0 | 180 | 2.501e+09 | 4.619e+06 | 2.501e+09 | -4.042e-06 |  |  |
| 4 | 90 | 180 | 1.962e+05 | 4.09e+04 | 2.501e+09 | -4.042e-06 |  |  |

Coverglass 100 um (run 10:47:33):

| boundary | angle_min_deg | angle_max_deg | total_fluence_cm2 | stat_error_cm2 | forward_plus_backward_cm2 | total_minus_fb_rel | T_forward_b4_over_b1 | R_percent |
|---|---|---|---|---|---|---|---|---|
| 1 | 0 | 90 | 8.529e+09 | 8.529e+06 | 8.529e+09 | 1.25e-06 |  |  |
| 1 | 0 | 180 | 8.529e+09 | 8.529e+06 | 8.529e+09 | 1.25e-06 |  |  |
| 1 | 90 | 180 | 3.497e+05 | 5.461e+04 | 8.529e+09 | 1.25e-06 |  |  |
| 4 | 0 | 90 | 1.706e+09 | 3.814e+06 | 1.706e+09 | 2.678e-07 | 0.2 | 80 |
| 4 | 0 | 180 | 1.706e+09 | 3.814e+06 | 1.706e+09 | 2.678e-07 |  |  |
| 4 | 90 | 180 | 1.109e+05 | 3.075e+04 | 1.706e+09 | 2.678e-07 |  |  |

Forward planar fluence at boundary 4: **50 um 2.5009e+09 +/- 4.62e+06 cm-2, T = 0.2932, R = 70.68 %**; **100 um 1.7058e+09 +/- 3.81e+06 cm-2, T = 0.2000, R = 80.00 %** (boundary-1 forward fluence 8.5288e9 and 8.5289e9 cm-2). Total (0-180) equals forward + backward to better than 1e-5 at both boundaries for both thicknesses. The backward component at boundary 4 is 0.0078 % (50 um) and 0.0065 % (100 um) of the total; planar fluence counts every crossing, so it cannot be turned into a count of unique protons (re-crossing backscattered protons are counted again). The omnidirectional 100 um run (11:11:24, incompatible cuts) gives a forward boundary-4 total 1.0048 times the planar value, as expected for 1/|cos| weighting. For 5 and 25 um the fluence rows are empty by construction: no data.

## 4. MULASSIS dose per layer

`tables/mulassis_dose_summary.csv` (rad as printed; Gy = rad x 0.01). Dose Gy per layer (columns = coverglass um; 100 um flagged INCOMPATIBLE because of its cut setup):

| layer | 5 | 25 | 50 | 100 |
|---|---|---|---|---|
| Au | 57.424 | 22.51 | 14.838 | 7.9677 |
| FTO | 105.24 | 40.639 | 26.558 | 13.846 |
| MoS2 | 120.39 | 45.822 | 29.834 | 15.381 |
| coverglass | 254.1 | 134.88 | 93.899 | 61.99 |
| graphene | 228.06 | 81.254 | 51.844 | 25.833 |
| perovskite | 100.08 | 37.858 | 24.595 | 12.825 |
| substrate_glass | 172.99 | 65.81 | 42.866 | 21.882 |

Relative statistical errors are small: worst layer 0.22 % (5 um), 0.30 % (25 um), 0.38 % (50 um), 0.45 % (100 um); perovskite 0.13 / 0.21 / 0.25 / 0.33 %. Low statistical error does not mean physical accuracy: it says nothing about the physics list, the cuts, the geometry or the source spectrum.

Perovskite dose vs thickness (`tables/perovskite_dose_vs_thickness.csv`):

| thickness_um | classification | dose_Gy | error_Gy | areal_density_coverglass_mg_cm2 | mc_reduction_vs_5um_pct | mc_ratio_to_previous | mc_ratio_to_previous_stat_error | csda_dose_Gy | csda_ratio_to_previous |
|---|---|---|---|---|---|---|---|---|---|
| 5 | PROVISIONAL | 100.1 | 0.1321 | 1.1 | 0 |  |  | 68.78 |  |
| 25 | PROVISIONAL | 37.86 | 0.07809 | 5.5 | 62.17 | 0.3783 | 0.0009263 | 32.51 | 0.4728 |
| 50 | VALIDATED | 24.59 | 0.06127 | 11 | 75.43 | 0.6497 | 0.002101 | 22.06 | 0.6785 |
| 100 | INCOMPATIBLE | 12.83 | 0.04295 | 22 | 87.19 | 0.5214 | 0.002177 | 12.15 | 0.5509 |

The user-supplied perovskite doses (100.08190, 37.85787, 24.59494 Gy; and the rad values with errors) **match the native dose files exactly** (`tables/user_supplied_values_check.csv`). The ratios use independent-run errors (assumed independent: the seeds are not recorded).

## 5. CSDA vs MULASSIS

The CSDA numbers were re-run here from the unmodified built-in model (`paper_stack.yaml`, 51200 points per decade; spread over 6400-204800 points <= 1.5e-04 in fluence and <= 6.0e-07 in dose, `tables/csda_transmitted_summary.csv`). delta = (MULASSIS - CSDA)/CSDA, r = MULASSIS/CSDA.

### 5.1 Forward fluence at boundary 4

| thickness_um | CSDA_fluence_cm2 | CSDA_T | CSDA_R_pct | MULASSIS_fluence_cm2 | delta_pct | r | status |
|---|---|---|---|---|---|---|---|
| 5 | 5.936e+09 | 0.696 | 30.4 |  |  |  | no MULASSIS file |
| 25 | 3.39e+09 | 0.3975 | 60.25 |  |  |  | no MULASSIS file |
| 50 | 2.554e+09 | 0.2994 | 70.06 | 2.501e+09 | -2.064 | 0.9794 | provisional (pasted text) |
| 100 | 1.736e+09 | 0.2035 | 79.65 | 1.706e+09 | -1.72 | 0.9828 | provisional (pasted text) |

**Two comparisons are possible, both provisional (pasted text): 50 um delta = -2.06 % (r = 0.9794) and 100 um delta = -1.72 % (r = 0.9828). MULASSIS statistical error 0.18 % / 0.22 % and CSDA numerical spread <= 1.5e-04, so the differences are systematic, not statistical.** Your 'preliminary MULASSIS' forward fluence for 50 um (2.500941e9) **equals the total of the pasted 50 um planar text** (2.500941151e9, b4, 0-90 deg); the values for 5 um (5.821309e9) and 25 um (3.332913e9) still have no source file and are not used. Taken at face value against your CSDA values they would give delta = -2.00 / -1.68 % at 5 / 25 um, the same sign and size as the two traceable values; that is context, not validation. My CSDA values (5.936e9, 3.390e9, 2.554e9) reproduce your 3-digit CSDA values within 0.15 %.

### 5.2 Dose per layer

delta (%) per layer (columns = coverglass um; 100 um flagged); statistical error of delta is below 0.5 % everywhere, so all differences are systematic:

| layer | 5 | 25 | 50 | 100 |
|---|---|---|---|---|
| Au | 7.91 | -0.42 | -2.39 | -3.34 |
| FTO | 27.39 | 8.00 | 4.69 | 0.79 |
| MoS2 | 27.24 | 8.58 | 5.20 | 1.01 |
| coverglass | 1.33 | 1.48 | 1.41 | 0.89 |
| graphene | -0.16 | -1.06 | -2.22 | -1.39 |
| perovskite | 45.52 | 16.43 | 11.49 | 5.54 |
| substrate_glass | -2.01 | -1.74 | -2.08 | -0.74 |

Layers whose CSDA stopping power is the built-in Bethe fallback (perovskite, MoS2, FTO) deviate most at thin shielding: +45.5 / +27.2 / +27.4 % at 5 um; the NIST-PSTAR layers (coverglass, Au, graphene, substrate glass) stay within about -2 ... +8 %. The pattern is consistent with the known weakness of the Bethe fallback below 0.3 MeV (1.6-5.5 times too low, earlier benchmark), but it is **not proven** to be the cause: MULASSIS also scores secondary electrons, gamma rays and nuclear products, which the primaries-only local-deposition CSDA ignores, and no run isolated these effects.

### 5.3 Equivalent thickness (CSDA side only)

| thickness_um | dose_Gy | csda_dose_Gy | csda_thickness_reproducing_mc_dose_um | equivalent_thickness_ratio_csda_over_tested |
|---|---|---|---|---|
| 5 | 100.1 | 68.78 | 0.9047 | 0.1809 |
| 25 | 37.86 | 32.51 | 19.03 | 0.7611 |
| 50 | 24.59 | 22.06 | 42.72 | 0.8545 |
| 100 | 12.83 | 12.15 | 94.13 | 0.9413 |

Reading: to reproduce the *MULASSIS* perovskite dose measured at 5 um the CSDA model would need only about 0.9 um of glass; at 25 um about 19 um; at 50 um about 43 um; at 100 um (flagged) about 94 um. The CSDA model therefore *over-states the shielding* of a thin coverglass in terms of perovskite dose. (This inverts the CSDA curve; it estimates no MULASSIS value.)

## 6. Spectral comparison at boundary 4 (50 and 100 um, provisional)

`tables/spectral_comparison_metrics.csv`, `processed_data/spectrum_{50,100}um_csda_vs_mulassis_per_bin.csv`. Conservative rebinning = sum of neighbouring bins (total conserved). Zero bins: bins where CSDA = 0 are excluded from relative errors and counted (none here); bins where MULASSIS = 0 but CSDA > 0 count as -100 % (none at 50 um; one at 100 um, the lowest-energy tail).

**50 um, native binning:** MAE 8.646e+05 cm-2/bin, RMSE 1.547e+06; normalised L1 error 3.39 % of the CSDA total and normalised RMSE 0.61 %; mean absolute per-bin relative error 14.9 % (dominated by noisy low-count bins); mean energy CSDA 18.04 MeV vs MULASSIS 18.57 MeV (+2.9 %); energy-weighted fluence 4.606e+10 vs 4.643e+10 MeV cm-2 (+0.81 %). With 5-bin merging the normalised L1 error falls to 2.43 % (the net total difference is 2.06 %): the deviations are mostly of one sign.

Energy regions, 50 um (bin-centre assignment; boundaries 3, 5, 30 MeV are not grid edges):

| region_lo_MeV | region_hi_MeV | total_csda_cm2 | total_mc_cm2 | delta_total_pct | mc_stat_error_cm2 | z_sigma | share_of_csda_total_pct |
|---|---|---|---|---|---|---|---|
| 0.01 | 0.1 | 2.516e+07 | 1.421e+07 | -43.52 | 3.481e+05 | -31.5 | 0.99 |
| 0.1 | 1 | 3.37e+08 | 3.203e+08 | -4.95 | 1.653e+06 | -10.1 | 13.20 |
| 1 | 3 | 7.988e+08 | 7.754e+08 | -2.92 | 2.572e+06 | -9.1 | 31.28 |
| 3 | 5 | 4.089e+08 | 4.038e+08 | -1.25 | 1.856e+06 | -2.7 | 16.01 |
| 5 | 10 | 3.871e+08 | 3.872e+08 | 0.02 | 1.817e+06 | 0.0 | 15.16 |
| 10 | 30 | 2.844e+08 | 2.843e+08 | -0.03 | 1.557e+06 | -0.1 | 11.14 |
| 30 | 100 | 1.881e+08 | 1.902e+08 | 1.11 | 1.274e+06 | 1.6 | 7.37 |
| 100 | 1000 | 1.243e+08 | 1.255e+08 | 1.03 | 1.035e+06 | 1.2 | 4.87 |

**100 um, native binning:** MAE 5.646e+05 cm-2/bin, RMSE 1.009e+06; normalised L1 error 3.25 % of the CSDA total and normalised RMSE 0.58 %; mean absolute per-bin relative error 14.8 % (dominated by noisy low-count bins); mean energy CSDA 25.34 MeV vs MULASSIS 25.63 MeV (+1.1 %); energy-weighted fluence 4.399e+10 vs 4.371e+10 MeV cm-2 (-0.63 %). With 5-bin merging the normalised L1 error falls to 1.86 % (the net total difference is 1.72 %): the deviations are mostly of one sign.

Energy regions, 100 um (bin-centre assignment; boundaries 3, 5, 30 MeV are not grid edges):

| region_lo_MeV | region_hi_MeV | total_csda_cm2 | total_mc_cm2 | delta_total_pct | mc_stat_error_cm2 | z_sigma | share_of_csda_total_pct |
|---|---|---|---|---|---|---|---|
| 0.01 | 0.1 | 7.775e+06 | 4.529e+06 | -41.75 | 1.965e+05 | -16.5 | 0.45 |
| 0.1 | 1 | 1.226e+08 | 1.174e+08 | -4.24 | 1.001e+06 | -5.2 | 7.06 |
| 1 | 3 | 4.322e+08 | 4.192e+08 | -3.00 | 1.891e+06 | -6.9 | 24.90 |
| 3 | 5 | 2.797e+08 | 2.737e+08 | -2.14 | 1.528e+06 | -3.9 | 16.11 |
| 5 | 10 | 3.1e+08 | 3.089e+08 | -0.35 | 1.623e+06 | -0.7 | 17.86 |
| 10 | 30 | 2.72e+08 | 2.716e+08 | -0.18 | 1.522e+06 | -0.3 | 15.67 |
| 30 | 100 | 1.872e+08 | 1.873e+08 | 0.03 | 1.264e+06 | 0.0 | 10.79 |
| 100 | 1000 | 1.242e+08 | 1.232e+08 | -0.76 | 1.025e+06 | -0.9 | 7.15 |

**The ~2 % total agreement hides a regional structure.** 50 um: above 5 MeV the spectra agree within 1.1 % (|z| <= 1.6); between 0.1 and 5 MeV MULASSIS is lower by 1.2-5.0 % (up to 10 sigma, statistically significant); below 0.1 MeV it is lower by 44 % (31 sigma), a region that carries only 0.99 % of the CSDA fluence. 100 um: above 5 MeV the spectra agree within 0.8 % (|z| <= 0.9); between 0.1 and 5 MeV MULASSIS is lower by 2.1-4.2 % (up to 7 sigma, statistically significant); below 0.1 MeV it is lower by 42 % (17 sigma), a region that carries only 0.45 % of the CSDA fluence. The deficit below 5 MeV is the region where thin-shield layer dose and damage are most sensitive. The CSDA spectrum is a primaries-only straight-ahead result, so differences at the low-energy end are expected (straggling, angular scatter, nuclear removal in MULASSIS); that this is the cause was not tested.

## 7. Displacement damage dose (50 and 100 um for MULASSIS)

DDD = sum of per-bin fluence x NIEL(bin centre), existing perovskite SR-NIEL tables (`diagnostics/srniel`, log-log interpolation as in the pipeline); no NIEL, threshold or degradation data were invented. `tables/ddd_summary.csv` has the four scenarios; main scenario: Coulomb + available hadronic term, SRIM thresholds.

| thickness_um | method | quantity | value | stat_error | classification |
|---|---|---|---|---|---|
| 5 | CSDA | DDD_MeV_g (perovskite entrance spectrum x SR-NIEL at bin centre) | 3.857e+08 |  | model |
| 25 | CSDA | DDD_MeV_g (perovskite entrance spectrum x SR-NIEL at bin centre) | 1.12e+08 |  | model |
| 50 | CSDA | DDD_MeV_g (perovskite entrance spectrum x SR-NIEL at bin centre) | 6.855e+07 |  | model |
| 100 | CSDA | DDD_MeV_g (perovskite entrance spectrum x SR-NIEL at bin centre) | 3.061e+07 |  | model |
| 50 | MULASSIS | DDD_MeV_g (planar forward 0-90, run 15:09:48) | 5.978e+07 | 2.21e+05 | PROVISIONAL |
| 100 | MULASSIS | DDD_MeV_g (planar forward 0-90, run 10:47:33) | 2.791e+07 | 1.308e+05 | PROVISIONAL |
| 100 | MULASSIS | DDD_MeV_g (OMNIDIRECTIONAL forward 0-90, run 11:11:24) | 2.99e+07 | 2.953e+05 | INCOMPATIBLE |

At 50 um: CSDA 6.8549e+07 MeV/g, MULASSIS planar 5.9775e+07 +/- 2.2e+05 MeV/g (stat.): **delta = -12.8 %** (CSDA 14.7 % above MULASSIS). At 100 um: CSDA 3.0614e+07, MULASSIS 2.7912e+07 +/- 1.3e+05: **delta = -8.8 %** (CSDA 9.7 % above), reproducing the earlier +9.7 % like-for-like result. The DDD gap is 5-6 times the fluence gap because damage weights the 1-5 MeV region where MULASSIS is lower, and it is larger at 50 um than at 100 um, as the lower-energy deficits weigh more when the spectrum is softer (consistent with, not proof of, that explanation). The omnidirectional 100 um value (2.9903e+07) is a different quantity (1/|cos| weighting, incompatible cuts) and must not be compared with the planar one or with CSDA. DDD is **not** the dose of section 4. For 5 and 25 um only CSDA DDD exists.

## 8. Minimum thickness

The repository contains **no justified acceptance criterion**: the only requirement used before (remaining Pmax >= 0.84) is illustrative, and the SCAPS study (`diagnostics/scaps_v1/REPORT.md`) shows the built-in minimum runs from 5 um to 'none passes' with the unknown defect-introduction multiplier. No dose limit, DDD limit, retention limit or mass budget is defined, so **the minimum thickness is unresolved**. What can be reported is how the methods' decisions differ under HYPOTHETICAL perovskite-dose limits (`tables/minimum_thickness_threshold_sensitivity.csv`, figure 12); these limits are labelled assumptions, not requirements. 'Tested' = {5, 25, 50, 100 um} (100 um flagged); the CSDA continuous crossing is a model curve with no MULASSIS counterpart.

| dose_limit_Gy_HYPOTHETICAL | csda_min_um_among_5_25_50 | mulassis_min_um_among_5_25_50 | agree_among_5_25_50 | csda_min_um_among_5_25_50_100 | mulassis_min_um_among_5_25_50_100_flagged | agree_among_5_25_50_100 | csda_continuous_crossing_um |
|---|---|---|---|---|---|---|---|
| 10 |  |  | True |  |  | True | 126 |
| 15 |  |  | True | 100 | 100 | True | 78.49 |
| 20 |  |  | True | 100 | 100 | True | 56 |
| 25 | 50 | 50 | True | 50 | 50 | True | 41.35 |
| 30 | 50 | 50 | True | 50 | 50 | True | 28.97 |
| 40 | 25 | 25 | True | 25 | 25 | True | 17.25 |
| 50 | 25 | 25 | True | 25 | 25 | True | 11.04 |
| 75 | 5 | 25 | False | 5 | 25 | False | 3.832 |
| 100 | 5 | 25 | False | 5 | 25 | False | 0.9117 |
| 125 | 5 | 5 | True | 5 | 5 | True |  |

Decision-disagreement windows (a dose limit inside the window passes that thickness in one method and fails it in the other):

| thickness_um | mc_dose_Gy | csda_dose_Gy | disagreement_window_Gy | window_width_pct_of_mc |
|---|---|---|---|---|
| 5 | 100.1 | 68.78 | 68.78 - 100.08 | 31.28 |
| 25 | 37.86 | 32.51 | 32.51 - 37.86 | 14.11 |
| 50 | 24.59 | 22.06 | 22.06 - 24.59 | 10.31 |
| 100 | 12.83 | 12.15 | 12.15 - 12.83 | 5.246 |

The two methods pick the same tested thickness for most limits only because the tested grid is coarse (5 -> 25 -> 50 -> 100 um); the windows are 5-31 % wide in dose, and the equivalent-thickness offset of section 5.3 (CSDA reaches the MULASSIS dose at 76-85 % of the thickness at 25 and 50 um, 18 % at 5 um) is the better measure of the difference a continuous optimum would show. Areal density (coverglass, rho t): 1.1 / 5.5 / 11 / 22 mg/cm2 for 5 / 25 / 50 / 100 um (0.011 / 0.055 / 0.11 / 0.22 kg/m2); full-stack values in `tables/csda_transmitted_summary.csv`. No mass constraint exists in the repository, so none was applied.

## 9. Figures

`figures/fig01 ... fig12` in PNG (300 dpi), PDF and SVG. MULASSIS appears only where a file supports it: figures 3-6, 9 show the provisional 50 and 100 um MULASSIS points (pasted text); 7, 8, 10, 11 use the dose files (flagged by marker); 12 uses hypothetical limits.
