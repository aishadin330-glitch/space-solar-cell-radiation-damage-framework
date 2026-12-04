# Final preservation verification (Stage B)

Run 2026-12-04T12:09:06Z UTC by `scripts/b10_final_verification.py`. Overall: **ALL VERIFIED**.

| check | result | detail |
|---|---|---|
| model freeze (218 files), prediction manifest (16 files), ledger hashes, bit-for-bit reproduction of frozen predictions | PASS | model freeze: 218 of 218 files unchanged; 0 changed/missing [] | prediction manifest: 16 of 16 locked files unchanged; changed/missing: [] | ledger: 13 locked artefacts, mismatches: [] | reproduction of the frozen predictions: max relative difference 0.00e+00 | ALL VERIFIED |
| benchmark_v8 preservation manifest (src, configs, benchmark_v7 results, native exports, phase-2 tables, SR-NIEL tables) | PASS | 124 of 124 files unchanged; 0 changed/missing [] |
| Stage B native input manifest (12 supplied MULASSIS files) | PASS | 12 of 12 unchanged [] |
| T010_PLANAR repeat native input manifest (3 files) | PASS | 3 of 3 unchanged [] |
| run classification locked after the frozen predictions and unchanged since | PASS | classification locked 2026-12-04T10:46:23Z, predictions 2026-12-03T23:13:44Z |
| no file of earlier phases, src, data, configs or earlier tests modified since Stage B started (modification time) | PASS | 0 modified: [] |

One intentional test edit: `tests/test_benchmark_v9_stageA.py::test_no_mulassis_results_exist_for_the_new_cases_yet` (a Stage A-time guard that required empty native_exports) is now skipped once `NATIVE_INPUT_MANIFEST.sha256` exists; no model, table, criterion or prediction was touched.

The original thesis_assessment documents were not edited; the updated claim audit is a separate table (`tables/UPDATED_SCIENTIFIC_CLAIM_AUDIT.csv`).
