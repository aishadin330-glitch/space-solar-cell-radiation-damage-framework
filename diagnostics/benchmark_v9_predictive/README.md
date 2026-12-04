# benchmark_v9_predictive

Prospective, held-out predictive benchmark of the original and the alternative CSDA model against NEW MULASSIS simulations (10 um and 75 um coverglass).

**Status: Stage A (freeze, criteria, predictions, guides) and Stage B (analysis of the four MULASSIS runs plus a repeat of the T010 planar run) are complete.** Attempt 1 (T010 planar run scored eight boundaries) is formally *inconclusive*; attempt 2 (repeat, six blocks) gives *predictive success* under the unchanged locked decision table. Read `reports/STAGE_B_ADDENDUM_REPEAT.md` first, then `reports/PREDICTIVE_VALIDATION_REPORT.md`, `reports/SCIENTIFIC_INTERPRETATION.md` and `reports/RESEARCH_LIMITATIONS.md`. Index of all tables and figures: `FIGURE_AND_TABLE_INDEX.md`. Attempt-2 outputs are in `repeat_analysis/` (same scripts with the environment variable `B_REPEAT=1`).

The simulation guides are in `mulassis_guides/`. Preregistration, ledger and erratum: `preregistration/`; frozen predictions: `frozen_predictions/`; verification: `python -I scripts/s03_verify_freeze.py --reproduce`.
