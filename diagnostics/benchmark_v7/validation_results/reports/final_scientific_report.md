# CSDA versus MULASSIS: final scientific validation report (benchmark v7)

Scope: one perovskite cell stack, one ISS AP9 one-year proton spectrum, coverglass 5, 25, 50, 100 um. No new simulations, no 200 um, no boundary 5, no GEO / electrons / solar protons / heavy ions. CSDA model unmodified. Every number is read from `tables/`, `processed_data/` or `logs/` by `scripts/write_reports.py`; sources are in the table columns.

## 1. Executive research verdict

**CSDA is reliable enough for preliminary fluence-attenuation screening, and not reliable enough for dose-, damage- or final coverglass-thickness selection.** Using the recovered MULASSIS outputs, the forward proton fluence at the perovskite entrance differs by -2.06 to -1.68 % (CSDA higher) at all four thicknesses, but the transmitted spectrum differs by -46 to -42 % below 0.1 MeV and by -5.0 to +0.9 % at 0.1-5 MeV, the perovskite dose is under-predicted by CSDA (+11.5 % at 50 um, +16.4 % at 25 um, +45.5 % at 5 um; MULASSIS vs CSDA; not a spectrum effect), and the displacement damage dose (-8.8 to -20.1 % MULASSIS vs CSDA over the four thicknesses, -12.8 % at 50 um). Under hypothetical dose limits the two methods select the same tested thickness for some limit ranges and a different one in three windows (e.g. 75 Gy: CSDA 5 um, MULASSIS 25 um), always with CSDA equal or thinner. No justified radiation acceptance criterion exists, so **no coverglass thickness is claimed optimal**.

## 2. Updated evidence inventory

Full list with SHA-256: `tables/simulation_inventory.csv`. **Provenance labels** (separate from the configuration status): `RECOVERED_ORIGINAL_OUTPUT_TEXT` = original MULASSIS output text recovered by the user from the Markdown attachments of an earlier ChatGPT conversation (8 files: planar `.mlo/.mlr` at 5, 25, 50 um and dose `.mlr` at 5, 25 um); it is **not** an independently authenticated native export. `NATIVE_EXPORT_USER_SAVED` = files saved by the user from SPENVIS (dose `.mlo`, macros, 50 um dose `.mlr`, screenshots); nothing in this study is independently authenticated. `PASTED_SESSION_TEXT` = text pasted into the session (all 100 um data).

| thickness_um | simulation | file_kind | expected_name | size_bytes | provenance | sha256 |
|---|---|---|---|---|---|---|
| 5 | planar | mlo | t005_planar_mlo.txt | 40079 | RECOVERED_ORIGINAL_OUTPUT_TEXT | d59e0010837d366c |
| 5 | planar | mlr | t005_planar_mlr.txt | 13403 | RECOVERED_ORIGINAL_OUTPUT_TEXT | 339564f77bd1e7ae |
| 5 | dose | mlo | t005_dose_mlo.txt | 802 | NATIVE_EXPORT_USER_SAVED | e6bd8498753b8342 |
| 5 | dose | mlr | t005_dose_mlr.txt | 13864 | RECOVERED_ORIGINAL_OUTPUT_TEXT | 6bce091bc3a9c810 |
| 5 | dose | macro | t005_dose_macro.txt | 2439 | NATIVE_EXPORT_USER_SAVED | 30940ae3a0c43a55 |
| 25 | planar | mlo | t025_planar_mlo.txt | 40079 | RECOVERED_ORIGINAL_OUTPUT_TEXT | 834592805ffebd43 |
| 25 | planar | mlr | t025_planar_mlr.txt | 13403 | RECOVERED_ORIGINAL_OUTPUT_TEXT | 9d25300166e36376 |
| 25 | planar | macro | t025_planar_macro.txt | 2591 | NATIVE_EXPORT_USER_SAVED | 3a95a154ac0a05dd |
| 25 | dose | mlo | t025_dose_mlo.txt | 802 | NATIVE_EXPORT_USER_SAVED | a272abbf6c48e90e |
| 25 | dose | mlr | t025_dose_mlr.txt | 13864 | RECOVERED_ORIGINAL_OUTPUT_TEXT | ef066523739a1f34 |
| 25 | dose | macro | t025_dose_macro.txt | 2439 | NATIVE_EXPORT_USER_SAVED | 432df62d42bb56ce |
| 50 | planar | mlo | t050_planar_mlo.txt | 40079 | RECOVERED_ORIGINAL_OUTPUT_TEXT | 41579db8fabe4504 |
| 50 | planar | mlr | t050_planar_mlr.txt | 13403 | RECOVERED_ORIGINAL_OUTPUT_TEXT | 30f68885512d2348 |
| 50 | dose | mlo | t050_dose_mlo.txt | 802 | NATIVE_EXPORT_USER_SAVED | 2f2448239cc46179 |
| 50 | dose | mlr | t050_dose_mlr.txt | 13581 | NATIVE_EXPORT_USER_SAVED | 70289e29037888aa |
| 50 | dose | macro | t050_dose_macro.txt | 2439 | NATIVE_EXPORT_USER_SAVED | 4125fbbb26b0870b |
| 50 | planar | source | t050_planar_source.png | 143733 | NATIVE_EXPORT_USER_SAVED | 95e322607f1d7292 |
| 50 | planar | geometry | t050_planar_geometry.png | 109274 | NATIVE_EXPORT_USER_SAVED | 1094c467ebc07f73 |
| 50 | planar | analysis | t050_planar_analysis.png | 93828 | NATIVE_EXPORT_USER_SAVED | 061c1b3cf8cab306 |
| 50 | planar | cuts | t050_planar_cuts.png | 77350 | NATIVE_EXPORT_USER_SAVED | 6a3e40e4ab3264c6 |
| 50 | dose | analysis | t050_dose_analysis.png | 64501 | NATIVE_EXPORT_USER_SAVED | ea6e0083c1e35083 |

Restored from `processed_data/extracted_zips/` into `native_exports/t05` and `t025` (copied, SHA-256 identical to the extracted copies, which are preserved): `t005_dose_mlo.txt`, `t005_dose_macro.txt`, `t025_dose_mlo.txt`, `t025_dose_macro.txt`, `t025_planar_macro.txt`. The two original zip containers are no longer in `native_exports/` (only their members survive).

Still absent (documentation limitations, not reasons to discard results):

| thickness_um | simulation | file_kind | expected_name | status |
|---|---|---|---|---|
| 5 | planar | macro | t005_planar_macro.txt | MISSING |
| 5 | planar | source | t005_planar_source.png | MISSING |
| 5 | planar | geometry | t005_planar_geometry.png | MISSING |
| 5 | planar | analysis | t005_planar_analysis.png | MISSING |
| 5 | planar | cuts | t005_planar_cuts.png | MISSING |
| 5 | dose | analysis | t005_dose_analysis.png | MISSING |
| 25 | planar | source | t025_planar_source.png | MISSING |
| 25 | planar | geometry | t025_planar_geometry.png | MISSING |
| 25 | planar | analysis | t025_planar_analysis.png | MISSING |
| 25 | planar | cuts | t025_planar_cuts.png | MISSING |
| 25 | dose | analysis | t025_dose_analysis.png | MISSING |
| 50 | planar | macro | t050_planar_macro.txt | MISSING |

The 5 um planar run stamped **18:37:02** (boundaries 1, 2, 3, truncated `.mlo`) is **excluded**; the 5 um planar run used is **15:44:51**. 100 um: 11 expected native files are absent; the 100 um evidence is pasted session text.

## 3. Configuration validation

Configuration status (checks C01-C22, `tables/configuration_validation.csv`) and data provenance are **separate fields**. VALIDATED = every checkable item passes; PROVISIONAL = nothing fails but an item cannot be verified directly; INCOMPATIBLE = a checked setting differs from the reference set. LIMIT items apply to all runs.

| simulation | created_stamp | user_stamp | configuration_status | reason | provenance | n_pass | n_fail | n_not_verifiable |
|---|---|---|---|---|---|---|---|---|
| T005_planar | 15:44:51 | 15:44:51 | PROVISIONAL | C13 | RECOVERED_ORIGINAL_OUTPUT_TEXT | 17 | 0 | 1 |
| T005_dose | 15:48:49 | 15:48:49 | VALIDATED | all checks pass (LIMIT items remain, see configuration_validation.csv) | RECOVERED_ORIGINAL_OUTPUT_TEXT | 22 | 0 | 0 |
| T025_planar | 15:31:40 | 15:31:40 | VALIDATED | all checks pass (LIMIT items remain, see configuration_validation.csv) | RECOVERED_ORIGINAL_OUTPUT_TEXT | 20 | 0 | 0 |
| T025_dose | 15:34:44 | 15:34:44 | VALIDATED | all checks pass (LIMIT items remain, see configuration_validation.csv) | RECOVERED_ORIGINAL_OUTPUT_TEXT | 22 | 0 | 0 |
| T050_planar | 15:09:48 | 15:09:48 | VALIDATED | all checks pass (LIMIT items remain, see configuration_validation.csv) | RECOVERED_ORIGINAL_OUTPUT_TEXT | 18 | 0 | 0 |
| T050_dose | 15:23:31 | 15:23:31 | VALIDATED | all checks pass (LIMIT items remain, see configuration_validation.csv) | NATIVE_EXPORT_USER_SAVED | 22 | 0 | 0 |
| T100_planar_104157 | 10:41:57 |  | INCOMPATIBLE | C09 failed | PASTED_SESSION_TEXT | 14 | 1 | 1 |
| T100_planar_104733 | 10:47:33 | 10:47:33 | PROVISIONAL | C13 | PASTED_SESSION_TEXT | 16 | 0 | 1 |
| T100_dose_105737 | 10:57:37 |  | INCOMPATIBLE | C09 failed | PASTED_SESSION_TEXT | 15 | 1 | 1 |
| T100_dose_110218 | 11:02:18 |  | INCOMPATIBLE | C08 failed; C09 failed | PASTED_SESSION_TEXT | 13 | 2 | 2 |
| T100_omni_111124 | 11:11:24 |  | INCOMPATIBLE | C09 failed | PASTED_SESSION_TEXT | 14 | 1 | 1 |

Verified for every run with content: stamps equal the stamps you stated (5 planar 15:44:51, 5 dose 15:48:49, 25 planar 15:31:40, 25 dose 15:34:44, 50 planar 15:09:47/48, 50 dose 15:23:31, 100 planar 10:47:33); the MLO block stamps equal the MLR stamp (50 um blocks straddle a second); `tag ml-v01-26`, `geant4-10-01-patch-03`; QBBC; 1,000,000 primaries; incident fluence 8.5289e9 cm-2; seven layers, thicknesses and densities as `paper_stack.yaml` with total 6.435 / 26.435 / 51.435 / 101.435 um; incident position at the front face; global cuts 0.01 um and `region_01` gamma/e-/e+ = 1 um; planar fluence, boundaries 1 and 4, proton, 100 log bins 10 keV-1 GeV, three angle ranges (six blocks x 100 bins per planar `.mlo`, bin edges equal to the pipeline grid within 2.7e-5); dose in rad, seven layers, dose `.mlr` = dose `.mlo` at the printed precision (5 and 25 um).

The planar macro is absent for 5 and 50 um (C22, documentation limitation); the configuration of those runs was assessed from the report, the MLO blocks and (50 um) the screenshots. The beam direction of the 5 um planar run is not recorded anywhere (C13): the boundary-1 forward fluence equals the incident fluence and the backward share is 0.003 %, consistent with a mono-directional normal beam, so the run stays PROVISIONAL.

**Cuts.** The 100 um dose run (10:57:37; also 11:02:18) and the omnidirectional run (11:11:24) print `region_01` = 10 nm / 10 Angstrom, the planar run 10:41:57 has no `region_01`: INCOMPATIBLE with the 1 um set of the other runs. The effective cut inside the layers is unknown for every run (C10, C21 limits). Planar fluence is bit-identical with and without `region_01` (True); dose sensitivity to 1 um vs 10 nm is untested. **The 100 um dose is shown but never used in the primary selection analysis.**

## 4. Complete CSDA versus MULASSIS comparison

Conventions: per-bin MULASSIS fluence is particles/cm2 per bin (summed, never multiplied by a width; differential = per-bin / width, labelled); dose 1 rad = 0.01 Gy; **T = measured boundary-4 forward fluence / measured boundary-1 forward fluence** (MULASSIS); the CSDA denominator is its own incident in-grid fluence; **delta = (MULASSIS - CSDA)/CSDA** (CSDA is the denominator of every percentage difference), r = MULASSIS/CSDA. CSDA numbers were recomputed from the unmodified built-in model (numerical spread over 6400-204800 points per decade <= 1.5e-04 in fluence, 6.0e-07 in perovskite dose). Statistical errors (MULASSIS 1-sigma, bins independent) are kept apart from systematic differences.

### 4.1 Integrated forward fluence, transmission and reduction (items 1 and 2)

| thickness_um | mc_run | mc_phi1_fwd_cm2 | mc_phi4_fwd_cm2 | T_mc | T_mc_stat | R_mc_pct | csda_phi4_fwd_cm2 | T_csda | R_csda_pct | delta_T_percentage_points | delta_phi4_pct_vs_csda | classification |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 15:44:51 | 8.529e+09 | 5.821e+09 | 0.6825 | 0.001072 | 31.75 | 5.936e+09 | 0.696 | 30.4 | -1.346 | -1.934 | PROVISIONAL |
| 25 | 15:31:40 | 8.529e+09 | 3.333e+09 | 0.3908 | 0.0007372 | 60.92 | 3.39e+09 | 0.3975 | 60.25 | -0.6696 | -1.684 | VALIDATED |
| 50 | 15:09:48 | 8.529e+09 | 2.501e+09 | 0.2932 | 0.0006158 | 70.68 | 2.554e+09 | 0.2994 | 70.06 | -0.618 | -2.064 | VALIDATED |
| 100 | 10:47:33 | 8.529e+09 | 1.706e+09 | 0.2 | 0.0004899 | 80 | 1.736e+09 | 0.2035 | 79.65 | -0.35 | -1.72 | PROVISIONAL |

Forward-fluence differences: 5 um -1.93 %, 25 um -1.68 %, 50 um -2.06 %, 100 um -1.72 % (MULASSIS statistical error 0.12-0.22 %, CSDA numerical spread <= 1.5e-04): a one-sided systematic difference of about -2 % with no monotonic trend in thickness. The transmission differs by 0.35-1.35 percentage points (CSDA higher), the reduction R by the same amount (MULASSIS higher). Total (0-180 deg) = forward + backward to better than 1e-5 at both boundaries; the backward share at boundary 4 is 5 um 0.0337 %, 25 um 0.0090 %, 50 um 0.0078 %, 100 um 0.0065 %. Planar fluence counts every crossing; it cannot be turned into a count of unique protons (re-crossings of backscattered protons are counted again).

### 4.2 Spectra, energy-dependent and regional differences, spectral error metrics (items 3-8)

Full spectra: `processed_data/spectrum_{5,25,50,100}um_csda_vs_mulassis_per_bin.csv`; figures 2, 3, 10. Rebinning = conservative sum of neighbouring bins. Zero bins: a bin with CSDA = 0 is excluded from relative errors and counted; MULASSIS = 0 with CSDA > 0 counts as -100 %.

| thickness_um | MAE_cm2_per_bin | RMSE_cm2_per_bin | normalised_L1_pct | normalised_RMSE_pct | L1_5bin_merge_pct | mean_E_csda_MeV | mean_E_mc_MeV | mean_E_diff_pct | Ewt_csda_MeV_cm2 | Ewt_mc_MeV_cm2 | Ewt_diff_pct |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 2.41e+06 | 3.723e+06 | 4.06 | 0.6272 | 3.114 | 8.531 | 8.74 | 2.448 | 5.064e+10 | 5.088e+10 | 0.4668 |
| 25 | 1.045e+06 | 1.86e+06 | 3.083 | 0.5487 | 1.995 | 14.11 | 14.46 | 2.435 | 4.784e+10 | 4.818e+10 | 0.7098 |
| 50 | 8.646e+05 | 1.547e+06 | 3.386 | 0.6057 | 2.435 | 18.04 | 18.57 | 2.934 | 4.606e+10 | 4.643e+10 | 0.8087 |
| 100 | 5.646e+05 | 1.009e+06 | 3.253 | 0.5816 | 1.856 | 25.34 | 25.63 | 1.107 | 4.399e+10 | 4.371e+10 | -0.6323 |

Energy regions, 5 um (bin-centre assignment; boundaries at 3, 5, 30 MeV are not grid edges); `contribution` = share of the total difference MULASSIS - CSDA carried by the region:

| region_lo_MeV | region_hi_MeV | total_csda_cm2 | total_mc_cm2 | delta_total_pct | z_sigma | share_of_csda_total_pct | contribution_to_total_difference_pct |
|---|---|---|---|---|---|---|---|
| 0.01 | 0.1 | 2.763e+08 | 1.499e+08 | -45.75 | -111.8 | 4.65 | 110.1 |
| 0.1 | 1 | 2.003e+09 | 2.021e+09 | 0.90 | 4.4 | 33.74 | -15.8 |
| 1 | 3 | 1.961e+09 | 1.948e+09 | -0.68 | -3.3 | 33.03 | 11.5 |
| 3 | 5 | 5.97e+08 | 5.96e+08 | -0.18 | -0.5 | 10.06 | 0.9 |
| 5 | 10 | 4.902e+08 | 4.932e+08 | 0.60 | 1.4 | 8.26 | -2.5 |
| 10 | 30 | 2.959e+08 | 2.993e+08 | 1.18 | 2.2 | 4.98 | -3.0 |
| 30 | 100 | 1.889e+08 | 1.899e+08 | 0.56 | 0.8 | 3.18 | -0.9 |
| 100 | 1000 | 1.243e+08 | 1.246e+08 | 0.23 | 0.3 | 2.09 | -0.3 |

Energy regions, 25 um (bin-centre assignment; boundaries at 3, 5, 30 MeV are not grid edges); `contribution` = share of the total difference MULASSIS - CSDA carried by the region:

| region_lo_MeV | region_hi_MeV | total_csda_cm2 | total_mc_cm2 | delta_total_pct | z_sigma | share_of_csda_total_pct | contribution_to_total_difference_pct |
|---|---|---|---|---|---|---|---|
| 0.01 | 0.1 | 5.016e+07 | 2.861e+07 | -42.97 | -43.6 | 1.48 | 37.7 |
| 0.1 | 1 | 5.414e+08 | 5.309e+08 | -1.94 | -4.9 | 15.97 | 18.4 |
| 1 | 3 | 1.258e+09 | 1.232e+09 | -2.06 | -8.0 | 37.10 | 45.4 |
| 3 | 5 | 4.949e+08 | 4.931e+08 | -0.36 | -0.9 | 14.60 | 3.1 |
| 5 | 10 | 4.424e+08 | 4.434e+08 | 0.24 | 0.5 | 13.05 | -1.8 |
| 10 | 30 | 2.907e+08 | 2.905e+08 | -0.08 | -0.2 | 8.58 | 0.4 |
| 30 | 100 | 1.885e+08 | 1.885e+08 | -0.03 | -0.0 | 5.56 | 0.1 |
| 100 | 1000 | 1.243e+08 | 1.262e+08 | 1.57 | 1.9 | 3.67 | -3.4 |

Energy regions, 50 um (bin-centre assignment; boundaries at 3, 5, 30 MeV are not grid edges); `contribution` = share of the total difference MULASSIS - CSDA carried by the region:

| region_lo_MeV | region_hi_MeV | total_csda_cm2 | total_mc_cm2 | delta_total_pct | z_sigma | share_of_csda_total_pct | contribution_to_total_difference_pct |
|---|---|---|---|---|---|---|---|
| 0.01 | 0.1 | 2.516e+07 | 1.421e+07 | -43.52 | -31.5 | 0.99 | 20.8 |
| 0.1 | 1 | 3.37e+08 | 3.203e+08 | -4.95 | -10.1 | 13.20 | 31.6 |
| 1 | 3 | 7.988e+08 | 7.754e+08 | -2.92 | -9.1 | 31.28 | 44.3 |
| 3 | 5 | 4.089e+08 | 4.038e+08 | -1.25 | -2.7 | 16.01 | 9.7 |
| 5 | 10 | 3.871e+08 | 3.872e+08 | 0.02 | 0.0 | 15.16 | -0.2 |
| 10 | 30 | 2.844e+08 | 2.843e+08 | -0.03 | -0.1 | 11.14 | 0.2 |
| 30 | 100 | 1.881e+08 | 1.902e+08 | 1.11 | 1.6 | 7.37 | -3.9 |
| 100 | 1000 | 1.243e+08 | 1.255e+08 | 1.03 | 1.2 | 4.87 | -2.4 |

Energy regions, 100 um (bin-centre assignment; boundaries at 3, 5, 30 MeV are not grid edges); `contribution` = share of the total difference MULASSIS - CSDA carried by the region:

| region_lo_MeV | region_hi_MeV | total_csda_cm2 | total_mc_cm2 | delta_total_pct | z_sigma | share_of_csda_total_pct | contribution_to_total_difference_pct |
|---|---|---|---|---|---|---|---|
| 0.01 | 0.1 | 7.775e+06 | 4.529e+06 | -41.75 | -16.5 | 0.45 | 10.9 |
| 0.1 | 1 | 1.226e+08 | 1.174e+08 | -4.24 | -5.2 | 7.06 | 17.4 |
| 1 | 3 | 4.322e+08 | 4.192e+08 | -3.00 | -6.9 | 24.90 | 43.5 |
| 3 | 5 | 2.797e+08 | 2.737e+08 | -2.14 | -3.9 | 16.11 | 20.1 |
| 5 | 10 | 3.1e+08 | 3.089e+08 | -0.35 | -0.7 | 17.86 | 3.6 |
| 10 | 30 | 2.72e+08 | 2.716e+08 | -0.18 | -0.3 | 15.67 | 1.6 |
| 30 | 100 | 1.872e+08 | 1.873e+08 | 0.03 | 0.0 | 10.79 | -0.2 |
| 100 | 1000 | 1.242e+08 | 1.232e+08 | -0.76 | -0.9 | 7.15 | 3.2 |

**The ~2 % integrated agreement hides larger regional errors:** 5 um: above 5 MeV within 1.2 % (|z| <= 2.2); 0.1-5 MeV between -0.7 and +0.9 % (largest |z| 4); below 0.1 MeV -46 % (112 sigma; 4.65 % of the CSDA fluence); 25 um: above 5 MeV within 1.6 % (|z| <= 1.9); 0.1-5 MeV between -2.1 and -0.4 % (largest |z| 8); below 0.1 MeV -43 % (44 sigma; 1.48 % of the CSDA fluence); 50 um: above 5 MeV within 1.1 % (|z| <= 1.6); 0.1-5 MeV between -5.0 and -1.2 % (largest |z| 10); below 0.1 MeV -44 % (31 sigma; 0.99 % of the CSDA fluence); 100 um: above 5 MeV within 0.8 % (|z| <= 0.9); 0.1-5 MeV between -4.2 and -2.1 % (largest |z| 7); below 0.1 MeV -42 % (17 sigma; 0.45 % of the CSDA fluence). Largest single contributor to the net difference MULASSIS - CSDA: 5 um 0.01-0.1 MeV (110 % of the net difference; contributions of opposite sign can exceed 100 %), 25 um 1-3 MeV (45 % of the net difference; contributions of opposite sign can exceed 100 %), 50 um 1-3 MeV (44 % of the net difference; contributions of opposite sign can exceed 100 %), 100 um 1-3 MeV (43 % of the net difference; contributions of opposite sign can exceed 100 %). The 0.01-0.1 MeV region carries only 0.45-4.65 % of the fluence but a -46 to -42 % error. The normalised L1 error (3.1-4.1 % at native binning) exceeds the net total difference (1.7-2.1 %): the per-bin scatter is real; it falls towards the net difference when five bins are merged (1.9-3.1 %).

### 4.3 Layer-wise absorbed dose and perovskite dose with MULASSIS statistical uncertainty (items 9 and 10)

Dose in Gy (rad x 0.01). Dose Gy per layer (columns = coverglass um; the 100 um column is the cut-incompatible run, diagnostic only):

| layer | 5 | 25 | 50 | 100 |
|---|---|---|---|---|
| Au | 57.424 | 22.51 | 14.838 | 7.9677 |
| FTO | 105.24 | 40.639 | 26.558 | 13.846 |
| MoS2 | 120.39 | 45.822 | 29.834 | 15.381 |
| coverglass | 254.1 | 134.88 | 93.899 | 61.99 |
| graphene | 228.06 | 81.254 | 51.844 | 25.833 |
| perovskite | 100.08 | 37.858 | 24.595 | 12.825 |
| substrate_glass | 172.99 | 65.81 | 42.866 | 21.882 |

delta (%) = (MULASSIS - CSDA)/CSDA per layer (statistical error of delta < 0.5 % everywhere, so all differences are systematic):

| layer | 5 | 25 | 50 | 100 |
|---|---|---|---|---|
| Au | 7.91 | -0.42 | -2.39 | -3.34 |
| FTO | 27.39 | 8.00 | 4.69 | 0.79 |
| MoS2 | 27.24 | 8.58 | 5.20 | 1.01 |
| coverglass | 1.33 | 1.48 | 1.41 | 0.89 |
| graphene | -0.16 | -1.06 | -2.22 | -1.39 |
| perovskite | 45.52 | 16.43 | 11.49 | 5.54 |
| substrate_glass | -2.01 | -1.74 | -2.08 | -0.74 |

Perovskite dose (`tables/perovskite_dose_vs_thickness.csv`):

| thickness_um | classification | dose_Gy | error_Gy | rel_stat_error_pct | csda_dose_Gy | areal_density_coverglass_mg_cm2 | mc_reduction_vs_5um_pct | mc_ratio_to_previous | mc_ratio_to_previous_stat_error | csda_ratio_to_previous |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 | VALIDATED | 100.1 | 0.1321 | 0.1319 | 68.78 | 1.1 | 0 |  |  |  |
| 25 | VALIDATED | 37.86 | 0.07809 | 0.2063 | 32.51 | 5.5 | 62.17 | 0.3783 | 0.0009263 | 0.4728 |
| 50 | VALIDATED | 24.59 | 0.06127 | 0.2491 | 22.06 | 11 | 75.43 | 0.6497 | 0.002101 | 0.6785 |
| 100 | INCOMPATIBLE | 12.83 | 0.04295 | 0.3349 | 12.15 | 22 | 87.19 | 0.5214 | 0.002177 | 0.5509 |

Relative statistical error of the perovskite dose: 5 um 0.13 %, 25 um 0.21 %, 50 um 0.25 %, 100 um 0.33 %. Low statistical error is not physical accuracy.

**Decomposition of the perovskite-dose gap (`tables/perovskite_dose_decomposition.csv`).** The unmodified CSDA energy-loss model of the perovskite layer was applied to (a) its own entrance spectrum (self-check) and (b) the MULASSIS boundary-4 forward spectrum:

| thickness_um | mc_dose_classification | mc_dose_Gy | csda_dose_Gy | csda_layer_model_on_mc_entrance_spectrum_Gy | selfcheck_vs_csda_pct | total_gap_mc_vs_csda_pct | spectrum_effect_pct | remaining_layer_physics_gap_pct |
|---|---|---|---|---|---|---|---|---|
| 5 | VALIDATED | 100.1 | 68.78 | 68.04 | -0.2142 | 45.52 | -0.8508 | 47.08 |
| 25 | VALIDATED | 37.86 | 32.51 | 31.9 | -0.07225 | 16.43 | -1.813 | 18.67 |
| 50 | VALIDATED | 24.59 | 22.06 | 21.37 | -0.04642 | 11.49 | -3.067 | 15.07 |
| 100 | INCOMPATIBLE | 12.83 | 12.15 | 11.81 | -0.0167 | 5.536 | -2.832 | 8.631 |

The self-check reproduces the CSDA dose to 0.21 %. Using the MULASSIS spectrum changes the CSDA-layer dose by only -3.1 to -0.9 %: **the dose gap is not caused by the transmitted proton spectrum** but by what is deposited in the layer (remaining gap +47.1 / +18.7 / +15.1 / +8.6 % at 5 / 25 / 50 / 100 um): stopping model (built-in Bethe fallback in perovskite, MoS2, FTO), secondary electrons / gamma rays / nuclear products, oblique path lengths, and the local-deposition assumption. These contributions were not separated (that would need new runs).

### 4.4 Displacement damage dose (item 11)

DDD = sum over bins of (per-bin boundary-4 fluence x perovskite SR-NIEL at the bin centre, log-log interpolation), existing tables in `diagnostics/srniel`; main scenario Coulomb + available hadronic term (C, N, S only), SRIM thresholds; all four scenarios in `tables/ddd_summary.csv`. No NIEL, threshold or degradation data were invented.

| thickness_um | method | quantity | value | stat_error | classification |
|---|---|---|---|---|---|
| 5 | CSDA | DDD_MeV_g (perovskite entrance spectrum x SR-NIEL at bin centre) | 3.857e+08 |  | model |
| 25 | CSDA | DDD_MeV_g (perovskite entrance spectrum x SR-NIEL at bin centre) | 1.12e+08 |  | model |
| 50 | CSDA | DDD_MeV_g (perovskite entrance spectrum x SR-NIEL at bin centre) | 6.855e+07 |  | model |
| 100 | CSDA | DDD_MeV_g (perovskite entrance spectrum x SR-NIEL at bin centre) | 3.061e+07 |  | model |
| 5 | MULASSIS | DDD_MeV_g (planar forward 0-90, run 15:44:51) | 3.082e+08 | 6.527e+05 | PROVISIONAL |
| 25 | MULASSIS | DDD_MeV_g (planar forward 0-90, run 15:31:40) | 9.655e+07 | 2.981e+05 | VALIDATED |
| 50 | MULASSIS | DDD_MeV_g (planar forward 0-90, run 15:09:48) | 5.978e+07 | 2.21e+05 | VALIDATED |
| 100 | MULASSIS | DDD_MeV_g (planar forward 0-90, run 10:47:33) | 2.791e+07 | 1.308e+05 | PROVISIONAL |
| 100 | MULASSIS | DDD_MeV_g (OMNIDIRECTIONAL forward 0-90, run 11:11:24) | 2.99e+07 | 2.953e+05 | INCOMPATIBLE |

delta = (MULASSIS - CSDA)/CSDA: 5 um -20.1 % (CSDA 25.2 % above MULASSIS), 25 um -13.8 % (CSDA 16.0 % above MULASSIS), 50 um -12.8 % (CSDA 14.7 % above MULASSIS), 100 um -8.8 % (CSDA 9.7 % above MULASSIS). The DDD gap is 5.1-10.4 times the fluence gap because damage weights the 1-5 MeV region where MULASSIS is lower; it is spectral by construction (the NIEL is common).

**What the DDD represents, and its approximations.** It is the *forward planar boundary-4 spectrum (0-90 deg crossings)* weighted by NIEL(E) of the perovskite. It is **not** a physically complete angle-dependent material calculation: (i) every crossing is treated as a normal-incidence traversal, but an oblique crossing has a path length 1/|cos(theta)| in the 600 nm layer; the omnidirectional (1/|cos|-weighted) fluence carries that weighting, and at 100 um its forward value is 1.0048 times the planar one and its DDD +7.1 % higher (that run has incompatible cuts, only exists at 100 um and is a different quantity, so the figure indicates the size of the approximation, it is not a correction and is not extrapolated to other thicknesses); (ii) backward crossings (0.0065-0.0337 % of the fluence at boundary 4) are not counted; (iii) the NIEL itself (Coulomb + partial hadronic term, SRIM or partly transferred AIMD thresholds, a damage-energy estimate for a 600 nm layer, not a cascade calculation) is the table's; (iv) NIEL is taken at the geometric bin centre (20 bins/decade); (v) no degradation or defect-yield relation is applied. The three available angle ranges (0-90, 90-180, 0-180) cannot give an angular distribution.

## 5. Physical interpretation of the observed discrepancies

- **Fluence (-1.7 to -2.1 %, one-sided).** CSDA transports straight-ahead primary protons only; MULASSIS also removes protons by nuclear interactions and large-angle scattering, so a small negative difference is expected. The same size at all four thicknesses (no trend) fits a thickness-independent loss mechanism, but this was not isolated.
- **Low-energy tail (0.1-5 MeV: -5.0 to +0.9 %; below 0.1 MeV: -46 to -42 %).** Protons that exit the coverglass close to the cut-off are sensitive to energy-loss straggling, to the stopping-power tables and to scattering, none of which CSDA contains: CSDA produces a sharp cut-off, MULASSIS a smeared one. The deficit below 0.1 MeV is consistent with this, not proven. At 5 um the 0.1-1 MeV region is slightly higher in MULASSIS (the cut-off lies at 0.45 MeV, inside that region), so the sign pattern differs from the thicker glasses.
- **Mean energy and energy-weighted fluence.** Mean energy of the transmitted spectrum, MULASSIS vs CSDA: 5 um +2.4 %, 25 um +2.4 %, 50 um +2.9 %, 100 um +1.1 %; energy-weighted fluence: +0.47 %, +0.71 %, +0.81 %, -0.63 %. Both follow from where the fluence difference sits in energy (above table).
- **Dose.** The perovskite-dose gap (+45.5 %, +16.4 %, +11.5 %, +5.5 % at 5/25/50/100 um) is *not* a spectrum effect (section 4.3). Layers with a PSTAR stopping power (coverglass, Au, graphene, substrate glass) agree within about -3 to +8 %, the Bethe-fallback layers (perovskite, MoS2, FTO) deviate most at thin glass (+45.5 / +27.2 / +27.4 % at 5 um). This pattern points at the stopping model and at deposition by non-primary radiation as the leading causes; neither was isolated, and the role of secondaries versus stopping power cannot be settled without new runs.
- **Damage.** The DDD is a spectrum folded with a common NIEL, so its -8.8 to -20.1 % difference is entirely the spectral difference; it is larger for thinner glass, consistent with the low-energy deficits weighing more in a softer spectrum (not isolated).

## 6. Hypothetical shielding-decision sensitivity analysis

**No scientifically justified radiation acceptance criterion exists for this cell, so no coverglass thickness is claimed to be optimal.** The limits below are HYPOTHETICAL perovskite-layer dose limits used only to show how the two methods' decisions diverge; they are not material tolerances. 'Selected thickness' = the thinnest tested thickness whose dose is <= the limit. Primary tested set {5, 25, 50} um (the cut-incompatible 100 um dose is excluded); the set including the flagged 100 um dose is a labelled diagnostic (`tables/decision_agreement_ranges.csv`).

Exact limit ranges [from, to) in Gy (primary set):

| limit_from_Gy_inclusive | limit_to_Gy_exclusive | csda_selects_um | mulassis_selects_um | agree |
|---|---|---|---|---|
| 0 | 22.06 |  |  | True |
| 22.06 | 24.59 | 50 |  | False |
| 24.59 | 32.51 | 50 | 50 | True |
| 32.51 | 37.86 | 25 | 50 | False |
| 37.86 | 68.78 | 25 | 25 | True |
| 68.78 | 100.1 | 5 | 25 | False |
| 100.1 | inf | 5 | 5 | True |

- **Same thickness selected** for limits in: [0, 22.06) Gy: CSDA none passes, MULASSIS none passes; [24.595, 32.514) Gy: CSDA 50 um, MULASSIS 50 um; [37.858, 68.775) Gy: CSDA 25 um, MULASSIS 25 um; [100.08, no upper bound) Gy: CSDA 5 um, MULASSIS 5 um.
- **Different thickness selected** for limits in: [22.06, 24.595) Gy: CSDA 50 um, MULASSIS none passes; [32.514, 37.858) Gy: CSDA 25 um, MULASSIS 50 um; [68.775, 100.08) Gy: CSDA 5 um, MULASSIS 25 um.
- **75 Gy example (hypothetical):** CSDA selects 5 um and MULASSIS 25 um; 75 Gy lies inside the disagreement window [68.78, 100.1) Gy. Not a tolerance of the material.
- Including the flagged 100 um dose adds one more disagreement window, [12.15 - 12.83] Gy (CSDA 100 um, MULASSIS none), and shifts nothing else; its dose is cut-incompatible and is not used for any conclusion.
- **In every disagreement window CSDA selects an equal or thinner tested thickness than MULASSIS** (it is optimistic about the dose).

**Discrete vs continuous.** The selection is over four discrete tested thicknesses (5, 25, 50, 100 um), so apparent agreement over wide limit ranges is partly a property of the coarse grid. A continuous optimum was computed for CSDA only (`csda_fine_thickness_scan.csv`, log-log crossing); MULASSIS has four points and **no interpolation or continuous optimum was made for it**. The CSDA-side inversion (`perovskite_dose_vs_thickness.csv`: the CSDA thickness that reproduces the MULASSIS dose) is 0.905 um for 5 um, 19 um for 25 um, 42.7 um for 50 um, 94.2 um for 100 um (ratio 0.18, 0.76, 0.85, 0.94): the CSDA curve overstates the shielding of a given thickness in terms of perovskite dose, so a continuous CSDA optimum would be thinner than a MULASSIS-consistent one (an estimate of the CSDA bias, not a MULASSIS result).

Areal density of the coverglass rho t: 1.1 / 5.5 / 11 / 22 mg/cm2 (0.011 / 0.055 / 0.11 / 0.22 kg/m2) for 5 / 25 / 50 / 100 um; full-stack values in `tables/csda_transmitted_summary.csv`. No mass constraint exists, none applied.

## 7. Supported scientific conclusions

| use | verdict | evidence |
|---|---|---|
| Preliminary shielding analysis (how much the proton fluence falls with thickness) | ADEQUATE with caveats | forward fluence -2.06 to -1.68 %, T within 1.35 percentage points at 4 thicknesses; CSDA is optimistic (higher transmission) |
| Integrated forward proton fluence at the perovskite entrance | RELIABLE to about 2 % | -2.06 to -1.68 %; statistical error 0.22 % at most; one-sided systematic; 5 um configuration only provisional |
| Transmitted energy spectrum | NOT RELIABLE below 5 MeV | 5 um: <0.1 MeV -46 %, 0.1-5 MeV -0.7 to +0.9 %; 25 um: <0.1 MeV -43 %, 0.1-5 MeV -2.1 to -0.4 %; 50 um: <0.1 MeV -44 %, 0.1-5 MeV -5.0 to -1.2 %; 100 um: <0.1 MeV -42 %, 0.1-5 MeV -4.2 to -2.1 %; above 5 MeV within 1.6 % |
| Absorbed dose in the perovskite layer | NOT RELIABLE | MULASSIS higher by +11.5 % (50 um), +16.4 % (25 um), +45.5 % (5 um); not a spectrum effect |
| Displacement damage dose (forward planar spectrum x SR-NIEL) | NOT RELIABLE (-8.8 to -20.1 %) | 5 um -20.1 %, 25 um -13.8 %, 50 um -12.8 %, 100 um -8.8 % (MULASSIS vs CSDA) |
| Final coverglass thickness selection | NOT SUPPORTED | no justified criterion; the methods select different tested thicknesses inside the hypothetical-limit windows above, CSDA always equal or thinner |

1. CSDA reproduces the integrated forward proton fluence at the perovskite entrance to about 2 % (CSDA higher) at 5, 25, 50 and 100 um; the difference is systematic, not statistical.
2. It cannot be validated by integrated fluence alone: the energy spectrum differs by -46 to -42 % below 0.1 MeV and by -5.0 to +0.9 % between 0.1 and 5 MeV (|z| up to 112 sigma), while it agrees within 1.6 % above 5 MeV.
3. Perovskite-layer dose and damage are under-predicted by CSDA relative to MULASSIS (+5.5 to +45.5 % in dose, -8.8 to -20.1 % in DDD, MULASSIS vs CSDA), growing with decreasing coverglass thickness; the dose gap comes from the layer physics, not from the transmitted spectrum.
4. Therefore CSDA is a valid first-pass tool for fluence attenuation and a poor basis for dose- or damage-based selection of a thin coverglass, and it must not be tuned to MULASSIS to hide this.
5. The two methods do not select the same tested thickness for all hypothetical dose limits: they agree for some ranges and disagree in three windows, always with CSDA optimistic. Whether either choice is acceptable cannot be said without a justified criterion.
6. The preliminary numbers are reproduced from the files (`tables/user_supplied_values_check.csv`): MULASSIS forward fluences 5.821309e9, 3.332913e9, 2.500941e9 cm-2 and perovskite doses 100.0819, 37.85787, 24.59494 Gy; the 100 um forward fluence 1.7058e9 cm-2 is retrieved from the pasted 10:47:33 text, its dose 12.825 Gy is incompatible.

## 8. Remaining research limitations

1. **Provenance:** the 8 recovered files are original MULASSIS output text recovered from Markdown attachments (user-reported); they pass every configuration check but are **not independently authenticated native exports**. All 100 um data are pasted session text. The original zip containers of the 5 and 25 um dose exports are gone (members restored).
2. **Missing documentation:** planar macros for 5 and 50 um; screenshots for 5, 25, 100 um; the SPENVIS source file `spenvis_gps.g4mac` (per-bin source spectrum not recorded; only the total fluence and, for 50 um, 10 table rows are checked); the 5 um beam direction is inferred.
3. **100 um:** no native files; the only dose run has incompatible cuts (10 nm); it is excluded from the primary analysis.
4. **Cuts:** the effective production cut inside the layers is unknown for every run; dose sensitivity to 1 um vs 10 nm is untested.
5. **Boundary numbering** (boundary 4 = perovskite entrance) is the project convention, not recorded in any file; no boundary-5 analysis was done (out of scope).
6. **Statistics:** MULASSIS 'Error' assumed 1-sigma standard error; bins and runs assumed independent (seeds not recorded); systematic physics uncertainties (physics list, cross sections, material definitions e.g. FTO_Approx = SnO2) are not quantified.
7. **CSDA limits:** straight-ahead primaries, no secondaries or nuclear reactions, local deposition, normal incidence; Bethe fallback in perovskite, MoS2, FTO. Not modified here.
8. **DDD approximations** (section 4.4): forward planar spectrum, normal-incidence traversal, partial SR-NIEL, assumed thresholds; the angle-dependent magnitude is known only at 100 um (omnidirectional run, incompatible cuts).
9. **Planar fluence counts crossings**, not unique protons; planar and omnidirectional fluences were never mixed; absorbed dose and DDD are different quantities.
10. **Thickness selection:** no justified acceptance criterion; dose limits are hypothetical; only four discrete thicknesses; no MULASSIS continuous optimum; no mass constraint.
11. **Clock offset** between the file system and SPENVIS stamps (about 5 h) was inferred from the dose runs, not recorded.
12. **Concurrent edits:** another workspace edited the validation scripts between 23:02 and 23:08 on 3 Dec; the changes were audited and kept (section 10), except its `write_reports.py`, which was truncated and contained garbled characters and was replaced.

## 9. Test results

Command: `python -m pytest tests -q` (log `logs/full_test_suite.log`). **Actual outcome: 209 passed, 1 xfailed in 565.89s (0:09:25)**

New tests (`tests/test_validation_native.py`, 21 in that file): SHA-256 identity of the restored files with the extracted copies; six complete planar blocks x 100 bins for 5, 25, 50 um with matching MLR stamps, versions, boundaries, angle ranges and bin edges; the forward totals equal to the preliminary values; MLR configuration (geometry, QBBC, histories, fluence, cuts); dose `.mlr` equals dose `.mlo`; provenance labels; configuration status separate from provenance; the 18:37:02 run excluded; the 100 um dose INCOMPATIBLE; the preliminary values recomputed from files; the hypothetical-limit ranges and the 75 Gy example.

## 10. Exact paths of generated and modified files

Backups (never overwritten): `diagnostics/benchmark_v7/validation_backups/20261203_225859052/` (before the other workspace's edits) and `diagnostics/benchmark_v7/validation_backups/20261204_000159530/` (full snapshot of `validation_results/`, `native_exports/` and the test file taken before this update; manifest `MANIFEST_20261204_000159530.sha256`). Relative to the latter: 13 new, 61 modified, 34 unchanged files. Previous results for comparison are in the backup's tables; previous forward-fluence differences: 50 um -2.06 %, 100 um -1.72 %; current: 5 um -1.93 %, 25 um -1.68 %, 50 um -2.06 %, 100 um -1.72 %.

**New files** (paths relative to `diagnostics/benchmark_v7/`, except `tests/`):

- `native_exports/t025/t025_dose_macro.txt`
- `native_exports/t025/t025_dose_mlo.txt`
- `native_exports/t025/t025_planar_macro.txt`
- `native_exports/t05/t005_dose_macro.txt`
- `native_exports/t05/t005_dose_mlo.txt`
- `validation_results/logs/full_test_suite.exit`
- `validation_results/logs/full_test_suite.log`
- `validation_results/processed_data/spectrum_25um_csda_vs_mulassis_per_bin.csv`
- `validation_results/processed_data/spectrum_5um_csda_vs_mulassis_per_bin.csv`
- `validation_results/reports/final_scientific_report.md`
- `validation_results/tables/decision_agreement_ranges.csv`
- `validation_results/tables/perovskite_dose_decomposition.csv`
- `validation_results/tables/transmission_comparison.csv`

**Figures** (`validation_results/figures/`, each as .png at 300 dpi, .pdf and .svg): `fig01_incident_AP9_spectrum`, `fig02_transmitted_spectra_by_thickness`, `fig03_csda_vs_mulassis_spectra`, `fig04_thickness_vs_integrated_fluence`, `fig05_thickness_vs_transmission`, `fig06_thickness_vs_fluence_reduction`, `fig07_thickness_vs_perovskite_dose`, `fig08_layerwise_dose`, `fig09_thickness_vs_DDD`, `fig10_csda_vs_mulassis_relative_deviation`, `fig11_shielding_vs_areal_density`, `fig12_minimum_thickness_comparison`.

**Modified files:**

- `tests/test_validation_native.py`
- `validation_results/README.md`
- `validation_results/logs/run_validation.log`
- `validation_results/processed_data/csda_fine_thickness_scan.csv`
- `validation_results/processed_data/mulassis_boundary4_spectra_all_runs.csv`
- `validation_results/processed_data/results.json`
- `validation_results/reports/benchmark_validation_report.md`
- `validation_results/reports/limitations.md`
- `validation_results/reports/research_findings.md`
- `validation_results/scripts/make_figures.py`
- `validation_results/scripts/run_validation.py`
- `validation_results/scripts/write_reports.py`
- `validation_results/tables/configuration_validation.csv`
- `validation_results/tables/csda_mulassis_comparison.csv`
- `validation_results/tables/csda_transmitted_summary.csv`
- `validation_results/tables/ddd_summary.csv`
- `validation_results/tables/decision_disagreement_windows.csv`
- `validation_results/tables/minimum_thickness_threshold_sensitivity.csv`
- `validation_results/tables/mulassis_dose_summary.csv`
- `validation_results/tables/mulassis_fluence_summary.csv`
- `validation_results/tables/perovskite_dose_vs_thickness.csv`
- `validation_results/tables/simulation_classification.csv`
- `validation_results/tables/simulation_inventory.csv`
- `validation_results/tables/spectral_comparison_metrics.csv`
- `validation_results/tables/user_supplied_values_check.csv`

Figure files regenerated (modified): 36; new figure files: 0.

**Audit of the other workspace's changes (23:02-23:08, 3 Dec), compared with `validation_backups/20261203_225859052/`:** `mulassis_native.py` unchanged. `run_validation.py` (+110 lines): VALID and kept - recursive native index with `t05` and `.txt.txt` name normalisation, strict planar-block validation (six blocks, 100 bins, grid edges, finite non-negative values, MLO/MLR stamps within 1 s), MLO tag/version checks, dose MLO-vs-MLR agreement check, refusal of conflicting native duplicates, generalisation from 50/100 um to all thicknesses. `make_figures.py` (small): VALID and kept (thickness sets taken from the data, classification labels from the tables). `write_reports.py` (shrunk from 33.8 kB to 10.3 kB): REPLACED - it contained garbled characters (mojibake in the units and the degree sign) and dropped the physical interpretation and the sensitivity ranges. Both versions are in the backups. Added on top of the kept code: provenance fields, C20 turned into an informational provenance entry, C22, the decomposition, the transmission and decision-range tables.

