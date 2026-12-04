# MULASSIS simulation guide: T010_PLANAR repeat (attempt 2)

Written 2026-12-04 (after Stage B). Part of `diagnostics/benchmark_v9_predictive`. This is a **repeat of one run only**. It does not replace any file already supplied, and it does not change the frozen models, predictions or acceptance criteria. **Do not run T010_DOSE, T075_PLANAR or T075_DOSE again.**

## 1. Why this run is repeated
The first T010_PLANAR run (stamp Fri Dec 4 08:16:39 2026) scored **all eight boundaries** (`/analysis/fluence/add 1 ... 8`). The locked rule 8.6 requires exactly six data blocks (Boundaries 1 and 4 only), so that run was classified *not eligible for the primary benchmark* (Deviation A in `reports/PROTOCOL_DEVIATIONS.md`). Everything else in that macro matched the expected macro. The locked protocol allows a run excluded for a technical defect to be repeated, with every attempt logged. This repeat corrects that one defect.

## 2. Rules for how the repeat will be used (stated before it exists)
- The repeat is evaluated against the **same frozen predictions and the same locked criteria**; nothing is recalibrated.
- Be aware that the exploratory results of the first run have already been seen (all criteria passed). The repeat is therefore not blind, and it is run only to remove a configuration defect, not to obtain a different number.
- Whatever the repeat gives is reported. If its numbers differ from the first attempt by more than the Monte Carlo statistics, both are reported and the difference is flagged; the first attempt is never silently dropped. If the repeat fails a criterion, the failure is reported.
- If it passes the checks of section 5, it becomes the T010 planar run of the primary analysis, and the formal outcome is re-evaluated by the unchanged decision table. If it fails any check, it is excluded and the outcome stays inconclusive.

## 3. What to do in SPENVIS
Open the SPENVIS project of the first T010_PLANAR run (or of any compliant planar run), save under a **new run name** (for example `T010_PLANAR_REPEAT`), and change **only** the fluence-analysis boundary selection:
- scored boundaries: **1 and 4 only**. Remove or untick 2, 3, 5, 6, 7 and 8. If the page does not let you choose individual boundaries, stop and tell me what it offers; do not improvise.
- keep every other setting as in the first T010_PLANAR run: Layer-1 SiO2 **10 um** in **8 sublayers**; the other six layers as in `T010_PLANAR_GUIDE.md` section 3; proton, parallel normal beam, **1 000 000 histories**, QBBC, cuts exactly as before (do not repair the effective-cut block), **proton, cm2, PLANAR, log energy, 100 bins, 10 keV to 1 GeV, default angles**; no dose scoring.
- Reuse the source definition stored in the project. Do not retype the spectrum.

Then check the generated macro before running. Its analysis block must read exactly:
```
/analysis/fluence/particle/add proton
/analysis/fluence/unit cm2
/analysis/fluence/type PLANAR
/analysis/fluence/add  1
/analysis/fluence/add  4
/analysis/fluence/energy/mode log
/analysis/fluence/energy/nbin 100
/analysis/fluence/energy/min    1.000E+01 keV
/analysis/fluence/energy/max    1.000E+00 GeV
/analysis/fluence/angle/default
```
The whole macro must equal `mulassis_guides/expected_macros/t010_planar_macro_EXPECTED.txt` (except possibly `/run/cputime`).

## 4. Files to save (native, unedited) and notes
Save immediately after the run into a **new folder** `diagnostics/benchmark_v9_predictive/native_exports/t010_repeat/` (it already exists and is empty). Do not overwrite anything in `native_exports/t010/`. Use these names and avoid the doubled `.txt.txt`:

| file | content |
|---|---|
| `t010_planar_r2_mlr.txt` | the MULASSIS report |
| `t010_planar_r2_mlo.txt` | the MULASSIS output |
| `t010_planar_r2_macro.txt` | the generated macro |
| `spenvis_gps.g4mac` (if you can find it) | the GPS source macro the macro executes; this would also close Deviation B |
| the source spectrum table file (if you can find it) | as used in the project |

Screenshots (PNG): `t010_planar_r2_geometry.png`, `_source.png`, `_cuts.png`, `_analysis.png` (the scored boundaries must be visible) and `_results.png` (showing the 'File Created' time). Also note: the exact local time of the run, the SPENVIS server/time zone if shown anywhere, the run name, and any deviation from this guide.

## 5. Checks I will make when you send them (before any comparison)
1. MLO and MLR 'File Created' stamps agree and differ from every earlier run (earlier stamps: Dec 3 runs; Dec 4 08:16:39, 08:26:57, 11:30:03 and the T075 dose run); 2. seven layers, thicknesses, positions, materials and densities; 3. 1.00e+06 histories and incident fluence 8.5289e+09; 4. QBBC and versions; 5. the printed effective-cut block; 6. incident position (0.0000, 0.0000, -0.0057) mm and `/gps/direction 0 0 1`; 7. **exactly six complete blocks x 100 bins (Boundaries 1 and 4, three angle ranges each)**; 8. macro equal to the expected macro; 9. Boundary-1 forward fluence = 8.5289e9 within 1e-3.

## 6. What will not be done
No other thickness is rerun, no new boundary is scored, no criterion or prediction is changed, no additional simulation is requested, and nothing is compared with the predictions until the checks of section 5 are complete.
