<!-- stage-b-repeat-banner -->
> **Update (2026-12-04T11:56:40Z UTC):** this report describes attempt 1 (T010_PLANAR ineligible, formal outcome *inconclusive*). The repeat run (attempt 2) was verified and the unchanged decision table now gives **Predictive success (this benchmark)**; see `STAGE_B_ADDENDUM_REPEAT.md` and `repeat_analysis/`.

# Updated research assessment after the prospective benchmark

Written 2026-12-04T11:10:58Z UTC. This supplements `diagnostics/thesis_assessment/FINAL_RESEARCH_ASSESSMENT.md`, which is unchanged.

## What is now supported
1. **Prospective held-out evidence for the alternative stopping-power model.** Predictions frozen at 2026-12-03T23:13:44Z (before the runs of 2026-12-04) gave the perovskite dose within 2.59 % (10 um) and 0.19 % (75 um) of MULASSIS, a reduction of the original model's error by 89.4 % and 97.4 %, with no calibration against these results.
2. **The retrospective improvement generalised to two interpolation thicknesses** (retrospective, 5/25/50/100 um: 88.1, 89.5, 97.9, 76.1 %; prospective, 10/75 um: 89.4, 97.4 %).
3. **Transmission and spectra** of the original transport agree with MULASSIS to about 2 % in fluence (75 um eligible; 10 um exploratory) and are unchanged by the alternative model; the low-energy deficit persists.
4. **Decision disagreement:** on the same expanded candidate set the alternative model's total disagreement width is 6.12 Gy against 56.70 Gy (89.2 % narrower; hypothetical limits).

## What remains unchanged or weaker
- Formal outcome: **Inconclusive (a required run is excluded under section 8: T010_PLANAR)** (T010_PLANAR ineligible); the exploratory classification would be *Predictive success (this benchmark)*, not preregistered.
- No experimental validation, no second transport code, one stack, one environment, two interpolation cases; the recovered files are not authenticated; the source table and the GPS macro are unavailable; the effective production cuts are 100 um.
- Unexplained: the low-energy deficit, the Au-layer differences, the 2.6 % residual at 10 um (16 sigma).
- No tolerance criterion exists; no thickness is declared optimal; no novelty claim is made.

## Recommended thesis wording
- "In a prospective held-out benchmark against MULASSIS (Geant4 10.1.3, QBBC) at 10 and 75 um coverglass thickness, with predictions frozen before the simulations, the alternative PSTAR-based stopping-power model predicted the perovskite absorbed dose to within 2.6 % and 0.2 %, compared with 31 % and 8 % for the original model."
- "The improvement concerns the absorbed dose in the layers whose stopping power was changed; the transmitted proton spectrum, the fluence at the perovskite entrance and the forward-planar displacement damage dose are unchanged by construction."
- "The 10 um planar run scored additional boundaries and was therefore not counted in the preregistered outcome; the formal outcome is inconclusive, while all evaluable criteria and all exploratory comparisons satisfied their targets."
- "The agreement is with a Monte Carlo reference and is not experimental validation."

## Recommended next research phase (not started)
1. Repeat T010_PLANAR with Boundaries 1 and 4 only (and keep the native files with hashes and screenshots) to make the preregistered outcome evaluable; recover the GPS macro.
2. Pre-register one or two **extrapolation** cases (for example a thinner and a thicker coverglass) before any further run.
3. Investigate the Au-layer fluence/dose differences and the low-energy deficit (scoring at Boundaries 2-3 in a planned, compliant study).
4. Independent code or data (SRIM/TRIM) and, longer term, measurements; SCAPS-1D integration only after these.
