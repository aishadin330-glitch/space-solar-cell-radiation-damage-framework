# Run record, 100 µm case (all MULASSIS runs of 2026-12-03)

**Provenance caveat.** The native `spenvis_mlr.txt` / `spenvis_mlo.txt` were never saved; everything below was parsed from the text pasted into the session (`inputs/mulassis_reports.json`, `inputs/mulassis_blocks.csv`).
The run identifiers are the SPENVIS `File Created` stamps. The SPENVIS source-definition page (spectrum file, angular distribution) and the project's run-input page were not captured: those items are **inferred from the data, not recorded**.

| created (2026-12-03) | quantity | scored | default cuts | regions | histories | incident fluence cm⁻² | incident z |
|---|---|---|---|---|---|---|---|
| 10:41:57 | planar fluence, default cuts only (2 regions) | planar b1, planar b4 | 10 nm | 2 | 1000000 | 8.5289e+09 | -50.8 um |
| 10:47:33 | planar fluence, 10 regions; **source of the imported planar spectrum** | planar b1, planar b4 | 10 nm | 10 | 1000000 | 8.5289e+09 | -50.8 um |
| 10:57:37 | dose per layer in rad; **source of the imported dose** | - | 10 nm | 10 | 1000000 | 8.5289e+09 | -50.8 um |
| 11:02:18 | dose per layer in rad, cuts 10 Ang = 1 nm (identical doses to 10:57:37; listed twice in the paste) | - | 10 Ang | 10 | 1000000 | 8.5289e+09 | -50.8 um |
| 11:11:24 | omnidirectional fluence (Run 6), 10 regions | omni b1, omni b4 | 10 nm | 10 | 1000000 | 8.5289e+09 | -50.8 um |

Common to all runs: MULASSIS tag ml-v01-26, geant4-10-01-patch-03, physics scenario QBBC, incident particle proton, (x,y) = (0,0), the same incident fluence per history (8528.9 cm⁻²).
Planar angle ranges scored: 0–180°, 0–90° (forward), 90–180°. Energy bins: 100, 10 keV–1 GeV (identical to the pipeline grid, max edge difference 2.7e-5).

Stack (front layer first; thicknesses and densities equal `paper_stack.yaml`):

| layer | MULASSIS material | thickness | density |
|---|---|---|---|
| Layer-1 | Silicon_dioxide | 100 um | 2.2 g/cm3 |
| Layer-2 | Gold | 0.08 um | 19.3 g/cm3 |
| Layer-3 | Graphene | 0.025 um | 2.25 g/cm3 |
| Layer-4 | ThMA2MA2Pb3I10 | 0.6 um | 1.85 g/cm3 |
| Layer-5 | MoS2 | 0.03 um | 4.78 g/cm3 |
| Layer-6 | FTO_Approx | 0.4 um | 3.38 g/cm3 |
| Layer-7 | Silicon_dioxide | 0.3 um | 2.2 g/cm3 |

`FTO_Approx` is SnO₂ (Sn:O 1:2), not real FTO. Boundary k+1 lies behind layer k is the case-package convention (boundary 4 = perovskite entrance): **not stated in the export**.

## Inferred from the data (not recorded)
- Source: mono-directional, normal incidence (boundary-1 planar = omnidirectional fluence bin by bin); spectrum = the ISS_AP9AE9 AP9 integral table (total 8.528853e9 vs 8.528879e9); per-bin shape follows the pipeline's log-log rule better than every alternative rule tried (`source_interpolation_tests.csv`: χ²/bin 7.9 vs 91–662) but 7 of 80 bins deviate by >4σ next to table energies.
- The 10:47:33 planar run and the 11:11:24 omnidirectional run are the same simulation (identical boundary-1 spectra, omnidirectional ≥ planar in all bins at boundary 4).
- The dose run (10:57:37) is a different run with identical settings; it is not the same simulation as the planar run.
