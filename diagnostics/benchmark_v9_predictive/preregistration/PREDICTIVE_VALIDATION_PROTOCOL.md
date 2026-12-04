# Predictive validation protocol, benchmark v9 (locked 2026-12-03T23:12:49Z UTC)

## 1. Purpose and scope
Test, prospectively, whether the alternative CSDA model (Bragg-additive PSTAR stopping power in the perovskite, MoS2 and FTO layers) predicts proton transmission, absorbed dose and a hypothetical shielding decision for SiO2 coverglass thicknesses **not used in any earlier model examination**, without modification or calibration, and whether the improvement seen in benchmark_v8 generalises to these cases.
This is a **prospective predictive benchmark against Monte Carlo (MULASSIS) simulations**. It is not experimental physical validation: MULASSIS is a simulation, its materials are user-defined, and no measurement is involved. Scope: ISS AP9 mean trapped protons, one year, normal incidence, the seven-layer stack, protons only.

## 2. Held-out configurations
| case | SiO2 coverglass | role |
|---|---|---|
| T010 | 10 um | interpolation between the examined 5 and 25 um (thin-shielding region of the largest original-model error) |
| T075 | 75 um | interpolation between the examined 50 and 100 um |

**Unseen check (performed 2026-12-03T23:12:49Z UTC).** The repository was searched for MULASSIS evidence at 10 and 75 um: no native, recovered or pasted MULASSIS file, no run record, no case package (`benchmark_v2`, `benchmark_v5`, `benchmark_v6` contain 5, 25, 50, 100 and 200 um only), no mention of 'T010', 'T075', '10 um' or '75 um' in any script, report, YAML or markdown file. The only earlier model output near these thicknesses is the CSDA-only continuous thickness scan of the original model (`benchmark_v7/validation_results/processed_data/csda_fine_thickness_scan.csv`, 90 log-spaced points between 0.5 and 100 um, nearest points 9.81 and 74.26 um); it is a model output that was never compared with MULASSIS and did not influence model development. Both thicknesses are therefore previously unseen with respect to MULASSIS. They are interpolation cases inside the examined range 5-100 um.

## 3. Frozen elements
`preregistration/MODEL_FREEZE_MANIFEST.sha256` (SHA-256 of the original CSDA code and algorithms, material definitions, the alternative-model code and tables, both configurations, PSTAR/ICRU49 data, the AP9 spectrum, the NIEL tables and the previous benchmark results) and `preregistration/ENVIRONMENT_VERSIONS.txt` (Python and package versions) are written before the predictions. They are verified before and after the predictions and again before and after the comparison with MULASSIS (`scripts/s03_verify_freeze.py`). Neither model is altered or calibrated at any stage.

## 4. Stage A (this stage): predictions and guides
1. `s00_freeze_models.py` freezes the models; 2. `s01_write_preregistration.py` writes the acceptance criteria and this protocol; 3. `s02_make_predictions.py` runs both frozen models for T010 and T075 with the full AP9 spectrum and writes the frozen prediction records and their SHA-256 manifest; 4. `s04_make_guides.py` writes the four MULASSIS simulation guides and the expected macros; 5. `s03_verify_freeze.py` verifies all hashes.
The criteria (`ACCEPTANCE_CRITERIA.md`) are hashed in the prediction manifest, so they cannot be changed without breaking it. The ledger `preregistration/PREREGISTRATION_LEDGER.csv` records the UTC time and SHA-256 of every locked artefact; for an independent timestamp, send the ledger and the prediction manifest to the supervisor by e-mail (or deposit them) before running MULASSIS.
Read-only file attributes are set on the frozen prediction files as a workflow convention; immutability is enforced by the hashes, not by the file system.

## 5. Stage B (not started): comparison
1. The user performs the four MULASSIS simulations (guides) one at a time; each run's native files and screenshots are verified against section 8 of the acceptance criteria **before** the next run starts and before any comparison with the predictions.
2. After all four pass the checks, the freeze and prediction hashes are verified, then the comparison metrics of `ACCEPTANCE_CRITERIA.md` are computed with the frozen predictions, the outcome is classified by the decision table, and the shielding-decision analysis is extended (expanded candidate set, 100 um in a separate sensitivity analysis).
3. Reports state failures in full; the claim audit is updated; no model change, no re-definition of criteria, no re-selection of runs.

## 6. Deviations
Any deviation (a changed setting, a rerun, a replaced file) is logged in `logs/DEVIATION_LOG.md` with date, reason and effect, before the affected result is interpreted.

## 7. Known limitations of the design
- The SPENVIS source-spectrum table typed into MULASSIS for the 5/25/50 um runs is not stored in the repository (only the first rows in a screenshot; per-bin differences of about 0.2-0.4 % with respect to the pipeline spectrum were documented in benchmark_v7). The new runs must use the same SPENVIS source definition as the earlier ones (guides); the Boundary-1 check detects gross differences only.
- Two thicknesses, one environment, one stack, one reference code: no universality can be claimed.
- Production cuts: the intended region cuts do not apply to the layers (effective 100 um cuts, 88 keV e- threshold in the perovskite). The matched benchmark reproduces this setting deliberately; a production-cut convergence study is a separate future investigation.
- MULASSIS-side differences in material treatment (user-defined materials) and the unexplained low-energy deficit remain open and may affect the comparison.
