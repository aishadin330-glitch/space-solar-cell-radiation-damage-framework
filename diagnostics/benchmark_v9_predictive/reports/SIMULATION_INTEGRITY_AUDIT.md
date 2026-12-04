# Simulation integrity audit (Stage B)

Written 2026-12-04T11:10:57Z UTC.

## 1. Preservation and ordering checks before the analysis

| check | evidence | result |
|---|---|---|
| model freeze (218 files), prediction manifest (16 files), ledger, reproduction of the frozen predictions | s03_verify_freeze.py --reproduce | PASS |
| acceptance criteria unchanged since locking | ledger 2026-12-03T23:12:49Z | PASS |
| erratum 1 unchanged | ledger | PASS |
| ordering in the ledger: freeze <= criteria < predictions | 2026-12-03T23:11:25Z <= 2026-12-03T23:12:49Z < 2026-12-03T23:13:44Z | PASS |
| twelve native files present | 12 found; two carry a doubled .txt.txt extension (kept unrenamed); extra files []; zip files 0 | PASS |
| run stamps equal in MLO, MLR and the user's list; runtimes equal | stamps equal: True; runtimes equal: True | PASS |
| time zone of the SPENVIS stamps | local machine UTC+6; if the stamps were UTC the files would have been saved BEFORE the runs were created (lag -57 to -51 min); with server = UTC+1 (CET, Brussels in December) the save lags are 2.8 to 8.7 min | INFERRED UTC+1 |
| predictions and criteria precede every new simulation | predictions 2026-12-03T23:13:44Z UTC; earliest run stamp Fri Dec  4 08:16:39 2026 (server time) = 9.0 h after the predictions if read as UTC, 8.0 h if UTC+1; the ordering would fail only for a server offset above +9.0 h | PASS (given the inferred offset) |
| standalone GPS source macro (spenvis_gps.g4mac) available | not found in the repository, Downloads, Desktop, Documents or D:/Study | NOT AVAILABLE |

## 2. Files, hashes, provenance

| expected_name | found_as | bytes | sha256 | mtime_local |
|---|---|---|---|---|
| t010/t010_planar_macro.txt | t010/t010_planar_macro.txt | 2741 | 008c5872d894e17fd00d63cf062d38bfc45f4618ffaca9e8581f4e0336bf24f0 | 2026-12-04 13:22:50 |
| t010/t010_planar_mlo.txt | t010/t010_planar_mlo.txt.txt | 160325 | 7626f87fcbc81d87459f9df394d8e05d189a3608783fd406e2deea965877f63f | 2026-12-04 13:25:22 |
| t010/t010_planar_mlr.txt | t010/t010_planar_mlr.txt.txt | 13401 | 9a4a595ac12089f106c22240257e225b66566e32894b3ec52c01708108d678b2 | 2026-12-04 13:24:55 |
| t010/t010_dose_macro.txt | t010/t010_dose_macro.txt | 2524 | a4c6b2b64a980236ad25d10ef208dd669720daa1588df1286c8ab250f91b0622 | 2026-12-04 13:29:11 |
| t010/t010_dose_mlo.txt | t010/t010_dose_mlo.txt | 821 | b8cb272503c8e89b83c5f6f6fe6270b899959f03b3ba3cd0fc9885225070655c | 2026-12-04 13:29:31 |
| t010/t010_dose_mlr.txt | t010/t010_dose_mlr.txt | 13866 | 96018cffd497e71bd7d4b9048a391001f93cadd3046364a0f98abed65b00c9a3 | 2026-12-04 13:29:45 |
| t075/t075_planar_macro.txt | t075/t075_planar_macro.txt | 2678 | ae7259b64f45e636e6f21e58607a591663c8a2d8ba628b007e15517739adee6c | 2026-12-04 16:33:00 |
| t075/t075_planar_mlo.txt | t075/t075_planar_mlo.txt | 40081 | ec3886162a7fe51276dfe9054bcb52b3eb18276613f478d7aaa157b28ae87370 | 2026-12-04 16:33:15 |
| t075/t075_planar_mlr.txt | t075/t075_planar_mlr.txt | 13405 | bc5552ce97492bc507b1f03cfa6e31501ff30bf006d543b4c9f27ee1da2ee8e4 | 2026-12-04 16:33:29 |
| t075/t075_dose_macro.txt | t075/t075_dose_macro.txt | 2524 | 820586f943a62c6608fe08d1342cf1dfc84b01e6bb8065823b6336112c2e4d9c | 2026-12-04 16:34:35 |
| t075/t075_dose_mlo.txt | t075/t075_dose_mlo.txt | 821 | 3967a29d981fa55cbaf78ca5ffae02aad68f6f55ca11ed3cd463f49c4eaf5253 | 2026-12-04 16:34:49 |
| t075/t075_dose_mlr.txt | t075/t075_dose_mlr.txt | 13866 | cdd36e248dc3aaf9cc34f3827f509a58a7c72d6a0cdedcc0410ca35b8cecf018 | 2026-12-04 16:35:05 |

The twelve files were supplied as text recovered from SPENVIS outputs delivered through ChatGPT; two files (`t010_planar_mlo.txt.txt`, `t010_planar_mlr.txt.txt`) carry a doubled extension and were kept under their supplied names. Hashes are in `native_exports/NATIVE_INPUT_MANIFEST.sha256`. The scientific content can be checked (and was, below); byte-for-byte authentication against the original server exports is not possible. The note in the locked check text 'file names of two files carry a doubled .txt.txt' applies to the two T010 planar files only.

## 3. Time stamps and time zone

| simulation | stamp_in_MLR | stamp_in_MLO | stamps_equal | runtime_in_MLR_s | runtime_expected_s | latest_file_mtime_local | lag_between_run_and_file_save_min_if_server_is_UTC+1 | lag_if_server_is_UTC+0_min |
|---|---|---|---|---|---|---|---|---|
| T010_PLANAR | Fri Dec  4 08:16:39 2026 | Fri Dec  4 08:16:39 2026 | True | 70.53 | 70.53 | 2026-12-04 13:25:22 | 8.7167 | -51.283 |
| T010_DOSE | Fri Dec  4 08:26:57 2026 | Fri Dec  4 08:26:57 2026 | True | 46.77 | 46.77 | 2026-12-04 13:29:45 | 2.8 | -57.2 |
| T075_PLANAR | Fri Dec  4 11:30:03 2026 | Fri Dec  4 11:30:03 2026 | True | 25.73 | 25.73 | 2026-12-04 16:33:29 | 3.4333 | -56.567 |
| T075_DOSE | Fri Dec  4 11:31:46 2026 | Fri Dec  4 11:31:46 2026 | True | 22.94 | 22.94 | 2026-12-04 16:35:05 | 3.3167 | -56.683 |

The SPENVIS stamps carry no time zone. The local machine is UTC+6. If the stamps were UTC, every file would have been saved 51-57 minutes before its run was created, which is impossible; with the server at UTC+1 (Brussels in December) the files were saved 2.8-8.7 minutes after the run, as expected. The predictions were frozen at 2026-12-03T23:13:44Z; the earliest run stamp (2026-12-04 08:16:39 server time) is 8.0 h later (UTC+1) or 9.0 h later (UTC). The ordering would fail only for a server offset above +9 h. This is an inference, not a recorded fact.

## 4. Per-run configuration checks against the locked rules and Erratum 1

### T010_PLANAR: 24 of 27 checks passed (including the provenance check, which fails by construction)

| locked_rule | check | found | passed |
|---|---|---|---|
| 8.1 | MLO and MLR 'File Created' stamps equal and equal to the stamp reported by the user | Fri Dec 4 08:16:39 2026 | Fri Dec 4 08:16:39 2026 | True |
| 8.1 | stamp differs from every earlier run (earlier runs: 2026-12-03) | Fri Dec 4 08:16:39 2026 | True |
| 8.2 | seven layers with the expected thicknesses (um) | [10.0, 0.08, 0.025, 0.6, 0.03, 0.4, 0.3] | True |
| 8.2 | layer materials in order | ['Silicon_dioxide', 'Gold', 'Graphene', 'ThMA2MA2Pb3I10', 'MoS2', 'FTO_Approx', 'Silicon_dioxide'] | True |
| 8.2 | layer start positions (um) | [-5.7175, 4.2825, 4.3625, 4.3875, 4.9875, 5.0175, 5.4175] | True |
| 8.2 | macro layer lines (material, sublayers, thickness) | [('Silicon_dioxide', 8, 10.0), ('Gold', 1, 0.08), ('Graphene', 1, 0.025), ('ThMA2MA2Pb3I10', 1, 0.6), ('MoS2', 1, 0.03), | True |
| 8.2 | material densities (g/cm3) in the MLR | {'Silicon_dioxide': 2.2, 'Gold': 19.3, 'Graphene': 2.25, 'ThMA2MA2Pb3I10': 1.85, 'MoS2': 4.78, 'FTO_Approx': 3.38} | True |
| 8.2 | macro material definitions (name, composition, density) | {'Silicon_dioxide': 2.2, 'Gold': 19.3, 'Graphene': 2.25, 'MoS2': 4.78, 'ThMA2MA2Pb3I10': 1.85, 'FTO_Approx': 3.38} | True |
| 8.2 | element mass fractions in the MLR vs the frozen formulas (max |diff| in % points, printed to 0. | 0.0046 | True |
| 8.3 | completed histories | 1000000.0 | True |
| 8.3 | incident fluence (particles/cm2) | 8528900000.0 | True |
| 8.3 | incident position z (mm), Erratum 1: rule value +-0.0001 | -0.0057 | True |
| 8.4 | MULASSIS tag ml-v01-26 and Geant4 10.1 patch 03 (MLO header), scenario QBBC | tag ml-v01-26; geant4-10-01-patch-03; QBBC | True |
| 8.5 | applied default cuts 10 nm; DefaultRegionForTheWorld 100 um; effective energy thresholds equal  | 88.1421; 120.07; 349.521 | True |
| 8.5 | region_01 and 'layer region_01 N' regions list no material (empty 'Cuts in Energy') | True | True |
| 8.5 | macro equals the expected macro line by line (blank lines ignored) | 6 differing line(s): ['/analysis/fluence/add  2', '/analysis/fluence/add  3', '/analysis/fluence/add  5', '/analysis/flu | False |
| 8.6 | required blocks present: Boundaries 1 and 4 x (0-180, 0-90, 90-180 deg) | 24 distinct blocks; required present: True | True |
| 8.6 | exactly six complete data blocks (locked wording) / only Boundaries 1 and 4 scored | 24 blocks; boundaries [1, 2, 3, 4, 5, 6, 7, 8]; macro boundaries [1, 2, 3, 4, 5, 6, 7, 8] | False |
| 8.6 | 100 rows per block, no duplicate block, no malformed row, 'End of File' present | rows per block [100]; duplicates 0; problems [] | True |
| 8.6 | energy grid: 100 log bins, 10 keV - 1 GeV, contiguous (printed to 5 digits) | 10.0 .. 1000000.0 keV | True |
| 8.6 | reported mean energy inside its bin (or 0 for empty bins) | True | True |
| 8.6 | every block carries the run stamp; particle = proton | True | True |
| 8.6 | block consistency: total (0-180) = forward (0-90) + backward (90-180) bin by bin, to printed pr | True | True |
| 8.7 | Boundary-1 forward fluence equals the incident fluence within 1e-3 | 8.528881e+09 | True |
| 8.7 | macro beam direction /gps/direction 0 0 1 (normal incidence) | (0.0, 0.0, 1.0) | True |
| 8.7 | source spectrum macro executed | spenvis_gps.g4mac | True |
| 8.8 | native files, unedited, no pasted or recovered text | recovered text of SPENVIS outputs supplied through ChatGPT; SHA-256 recorded; file names of two files carry a doubled .t | False |

### T010_DOSE: 21 of 22 checks passed (including the provenance check, which fails by construction)

| locked_rule | check | found | passed |
|---|---|---|---|
| 8.1 | MLO and MLR 'File Created' stamps equal and equal to the stamp reported by the user | Fri Dec 4 08:26:57 2026 | Fri Dec 4 08:26:57 2026 | True |
| 8.1 | stamp differs from every earlier run (earlier runs: 2026-12-03) | Fri Dec 4 08:26:57 2026 | True |
| 8.2 | seven layers with the expected thicknesses (um) | [10.0, 0.08, 0.025, 0.6, 0.03, 0.4, 0.3] | True |
| 8.2 | layer materials in order | ['Silicon_dioxide', 'Gold', 'Graphene', 'ThMA2MA2Pb3I10', 'MoS2', 'FTO_Approx', 'Silicon_dioxide'] | True |
| 8.2 | layer start positions (um) | [-5.7175, 4.2825, 4.3625, 4.3875, 4.9875, 5.0175, 5.4175] | True |
| 8.2 | macro layer lines (material, sublayers, thickness) | [('Silicon_dioxide', 8, 10.0), ('Gold', 1, 0.08), ('Graphene', 1, 0.025), ('ThMA2MA2Pb3I10', 1, 0.6), ('MoS2', 1, 0.03), | True |
| 8.2 | material densities (g/cm3) in the MLR | {'Silicon_dioxide': 2.2, 'Gold': 19.3, 'Graphene': 2.25, 'ThMA2MA2Pb3I10': 1.85, 'MoS2': 4.78, 'FTO_Approx': 3.38} | True |
| 8.2 | macro material definitions (name, composition, density) | {'Silicon_dioxide': 2.2, 'Gold': 19.3, 'Graphene': 2.25, 'MoS2': 4.78, 'ThMA2MA2Pb3I10': 1.85, 'FTO_Approx': 3.38} | True |
| 8.2 | element mass fractions in the MLR vs the frozen formulas (max |diff| in % points, printed to 0. | 0.0046 | True |
| 8.3 | completed histories | 1000000.0 | True |
| 8.3 | incident fluence (particles/cm2) | 8528900000.0 | True |
| 8.3 | incident position z (mm), Erratum 1: rule value +-0.0001 | -0.0057 | True |
| 8.4 | MULASSIS tag ml-v01-26 and Geant4 10.1 patch 03 (MLO header), scenario QBBC | tag ml-v01-26; geant4-10-01-patch-03; QBBC | True |
| 8.5 | applied default cuts 10 nm; DefaultRegionForTheWorld 100 um; effective energy thresholds equal  | 88.1421; 120.07; 349.521 | True |
| 8.5 | region_01 and 'layer region_01 N' regions list no material (empty 'Cuts in Energy') | True | True |
| 8.5 | macro equals the expected macro line by line (blank lines ignored) | 0 differing line(s): [] | True |
| 8.6 | dose MLO: seven layers, thickness and density columns | 7 rows | True |
| 8.6 | macro dose layers 1-7 in rad; no fluence analysis | [1, 2, 3, 4, 5, 6, 7], rad | True |
| 8.6 | dose MLO equals the (rounded) dose table of the MLR | True | True |
| 8.7 | macro beam direction /gps/direction 0 0 1 (normal incidence) | (0.0, 0.0, 1.0) | True |
| 8.7 | source spectrum macro executed | spenvis_gps.g4mac | True |
| 8.8 | native files, unedited, no pasted or recovered text | recovered text of SPENVIS outputs supplied through ChatGPT; SHA-256 recorded; file names of two files carry a doubled .t | False |

### T075_PLANAR: 26 of 27 checks passed (including the provenance check, which fails by construction)

| locked_rule | check | found | passed |
|---|---|---|---|
| 8.1 | MLO and MLR 'File Created' stamps equal and equal to the stamp reported by the user | Fri Dec 4 11:30:03 2026 | Fri Dec 4 11:30:03 2026 | True |
| 8.1 | stamp differs from every earlier run (earlier runs: 2026-12-03) | Fri Dec 4 11:30:03 2026 | True |
| 8.2 | seven layers with the expected thicknesses (um) | [75.0, 0.08, 0.025, 0.6, 0.03, 0.4, 0.3] | True |
| 8.2 | layer materials in order | ['Silicon_dioxide', 'Gold', 'Graphene', 'ThMA2MA2Pb3I10', 'MoS2', 'FTO_Approx', 'Silicon_dioxide'] | True |
| 8.2 | layer start positions (um) | [-38.2175, 36.7825, 36.8625, 36.8875, 37.4875, 37.5175, 37.9175] | True |
| 8.2 | macro layer lines (material, sublayers, thickness) | [('Silicon_dioxide', 8, 75.0), ('Gold', 1, 0.08), ('Graphene', 1, 0.025), ('ThMA2MA2Pb3I10', 1, 0.6), ('MoS2', 1, 0.03), | True |
| 8.2 | material densities (g/cm3) in the MLR | {'Silicon_dioxide': 2.2, 'Gold': 19.3, 'Graphene': 2.25, 'ThMA2MA2Pb3I10': 1.85, 'MoS2': 4.78, 'FTO_Approx': 3.38} | True |
| 8.2 | macro material definitions (name, composition, density) | {'Silicon_dioxide': 2.2, 'Gold': 19.3, 'Graphene': 2.25, 'MoS2': 4.78, 'ThMA2MA2Pb3I10': 1.85, 'FTO_Approx': 3.38} | True |
| 8.2 | element mass fractions in the MLR vs the frozen formulas (max |diff| in % points, printed to 0. | 0.0046 | True |
| 8.3 | completed histories | 1000000.0 | True |
| 8.3 | incident fluence (particles/cm2) | 8528900000.0 | True |
| 8.3 | incident position z (mm), Erratum 1: rule value +-0.0001 | -0.0383 | True |
| 8.4 | MULASSIS tag ml-v01-26 and Geant4 10.1 patch 03 (MLO header), scenario QBBC | tag ml-v01-26; geant4-10-01-patch-03; QBBC | True |
| 8.5 | applied default cuts 10 nm; DefaultRegionForTheWorld 100 um; effective energy thresholds equal  | 88.1421; 120.07; 349.521 | True |
| 8.5 | region_01 and 'layer region_01 N' regions list no material (empty 'Cuts in Energy') | True | True |
| 8.5 | macro equals the expected macro line by line (blank lines ignored) | 0 differing line(s): [] | True |
| 8.6 | required blocks present: Boundaries 1 and 4 x (0-180, 0-90, 90-180 deg) | 6 distinct blocks; required present: True | True |
| 8.6 | exactly six complete data blocks (locked wording) / only Boundaries 1 and 4 scored | 6 blocks; boundaries [1, 4]; macro boundaries [1, 4] | True |
| 8.6 | 100 rows per block, no duplicate block, no malformed row, 'End of File' present | rows per block [100]; duplicates 0; problems [] | True |
| 8.6 | energy grid: 100 log bins, 10 keV - 1 GeV, contiguous (printed to 5 digits) | 10.0 .. 1000000.0 keV | True |
| 8.6 | reported mean energy inside its bin (or 0 for empty bins) | True | True |
| 8.6 | every block carries the run stamp; particle = proton | True | True |
| 8.6 | block consistency: total (0-180) = forward (0-90) + backward (90-180) bin by bin, to printed pr | True | True |
| 8.7 | Boundary-1 forward fluence equals the incident fluence within 1e-3 | 8.528881e+09 | True |
| 8.7 | macro beam direction /gps/direction 0 0 1 (normal incidence) | (0.0, 0.0, 1.0) | True |
| 8.7 | source spectrum macro executed | spenvis_gps.g4mac | True |
| 8.8 | native files, unedited, no pasted or recovered text | recovered text of SPENVIS outputs supplied through ChatGPT; SHA-256 recorded; file names of two files carry a doubled .t | False |

### T075_DOSE: 21 of 22 checks passed (including the provenance check, which fails by construction)

| locked_rule | check | found | passed |
|---|---|---|---|
| 8.1 | MLO and MLR 'File Created' stamps equal and equal to the stamp reported by the user | Fri Dec 4 11:31:46 2026 | Fri Dec 4 11:31:46 2026 | True |
| 8.1 | stamp differs from every earlier run (earlier runs: 2026-12-03) | Fri Dec 4 11:31:46 2026 | True |
| 8.2 | seven layers with the expected thicknesses (um) | [75.0, 0.08, 0.025, 0.6, 0.03, 0.4, 0.3] | True |
| 8.2 | layer materials in order | ['Silicon_dioxide', 'Gold', 'Graphene', 'ThMA2MA2Pb3I10', 'MoS2', 'FTO_Approx', 'Silicon_dioxide'] | True |
| 8.2 | layer start positions (um) | [-38.2175, 36.7825, 36.8625, 36.8875, 37.4875, 37.5175, 37.9175] | True |
| 8.2 | macro layer lines (material, sublayers, thickness) | [('Silicon_dioxide', 8, 75.0), ('Gold', 1, 0.08), ('Graphene', 1, 0.025), ('ThMA2MA2Pb3I10', 1, 0.6), ('MoS2', 1, 0.03), | True |
| 8.2 | material densities (g/cm3) in the MLR | {'Silicon_dioxide': 2.2, 'Gold': 19.3, 'Graphene': 2.25, 'ThMA2MA2Pb3I10': 1.85, 'MoS2': 4.78, 'FTO_Approx': 3.38} | True |
| 8.2 | macro material definitions (name, composition, density) | {'Silicon_dioxide': 2.2, 'Gold': 19.3, 'Graphene': 2.25, 'MoS2': 4.78, 'ThMA2MA2Pb3I10': 1.85, 'FTO_Approx': 3.38} | True |
| 8.2 | element mass fractions in the MLR vs the frozen formulas (max |diff| in % points, printed to 0. | 0.0046 | True |
| 8.3 | completed histories | 1000000.0 | True |
| 8.3 | incident fluence (particles/cm2) | 8528900000.0 | True |
| 8.3 | incident position z (mm), Erratum 1: rule value +-0.0001 | -0.0383 | True |
| 8.4 | MULASSIS tag ml-v01-26 and Geant4 10.1 patch 03 (MLO header), scenario QBBC | tag ml-v01-26; geant4-10-01-patch-03; QBBC | True |
| 8.5 | applied default cuts 10 nm; DefaultRegionForTheWorld 100 um; effective energy thresholds equal  | 88.1421; 120.07; 349.521 | True |
| 8.5 | region_01 and 'layer region_01 N' regions list no material (empty 'Cuts in Energy') | True | True |
| 8.5 | macro equals the expected macro line by line (blank lines ignored) | 0 differing line(s): [] | True |
| 8.6 | dose MLO: seven layers, thickness and density columns | 7 rows | True |
| 8.6 | macro dose layers 1-7 in rad; no fluence analysis | [1, 2, 3, 4, 5, 6, 7], rad | True |
| 8.6 | dose MLO equals the (rounded) dose table of the MLR | True | True |
| 8.7 | macro beam direction /gps/direction 0 0 1 (normal incidence) | (0.0, 0.0, 1.0) | True |
| 8.7 | source spectrum macro executed | spenvis_gps.g4mac | True |
| 8.8 | native files, unedited, no pasted or recovered text | recovered text of SPENVIS outputs supplied through ChatGPT; SHA-256 recorded; file names of two files carry a doubled .t | False |

## 5. Geometry, materials, source, physics

All four reports show the seven expected layers with the expected thicknesses, start positions (T010: Layer-1 starts at -5.7175 um; T075: -38.2175 um), materials, densities and element mass fractions (maximum difference to the frozen formulas below 0.02 % points), completed histories 1.00e+06 and incident fluence 8.5289e+09 cm^-2. The printed incident positions are -0.0057 mm (T010) and -0.0383 mm (T075); the rule value for T075 is -0.0382 mm and Erratum 1 allows +-0.0001 mm, so both pass. Rounded positions are not exact coordinates. Version tag ml-v01-26, Geant4 10.1 patch 03 (MLO header), scenario QBBC. The effective production-cut block is identical to the reference runs: DefaultRegionForTheWorld 100 um; e- thresholds 88.1421 keV (perovskite), 120.07 keV (SiO2), 349.521 keV (Au); `region_01` and `layer region_01 N` list no material. The requested 10 nm / 1 um cuts did not reach the layers: this is a benchmark limitation shared with all earlier runs, and no claim of effective 10 nm cuts is made.

## 6. Planar blocks

T075_PLANAR: six complete blocks (Boundaries 1 and 4 x 0-180, 0-90, 90-180 deg), 100 rows each, contiguous logarithmic grid 10 keV-1 GeV, particle proton, run stamp in every block, total = forward + backward bin by bin to printed precision. T010_PLANAR: 24 blocks (Boundaries 1-8 x three angle ranges), 2400 rows, all structurally valid; the six required blocks are present; Boundary 8 is empty (all zero) in all angle ranges. Dose runs: seven layers, dose MLO equal to the dose table of the MLR to printed precision (checked), and the dose values equal the numbers you supplied (6.856641e3 rad and 1.684219e3 rad in the perovskite).

## 7. Dose quantity

The MULASSIS dose is energy deposited per layer mass in rad (x 0.01 = Gy) normalised to the incident planar fluence. The CSDA values compared are the total local deposition of the primary proton (electronic + nuclear); MULASSIS/QBBC has no nuclear stopping, and the electronic-only comparison is reported (information, `LAYER_DOSE_COMPARISON.csv` column `delta_alternative_vs_electronic_only_pct`; the nuclear part is below 0.3 %). This dose is neither displacement damage dose nor a separately defined ionising dose.

## 8. Preservation

See `FINAL_VERIFICATION_REPORT.md` (freeze, prediction manifest, ledger, reproduction, benchmark_v7/v8/phase-2/thesis manifests) after the analysis.
