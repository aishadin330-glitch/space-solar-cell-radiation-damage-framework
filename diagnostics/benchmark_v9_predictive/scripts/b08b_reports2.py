"""Stage B step 8b: SCIENTIFIC_INTERPRETATION.md, RESEARCH_LIMITATIONS.md, UPDATED_RESEARCH_ASSESSMENT.md.   python -I scripts/b08b_reports2.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402
from b_common import *  # noqa: E402,F401,F403

R = lambda n: pd.read_csv(TAB / n)   # noqa: E731
imp, acc, cov, lay = R("PEROVSKITE_DOSE_IMPROVEMENT.csv").set_index("case_id"), R("ACCEPTANCE_CRITERIA_RESULTS.csv"), R("SENSITIVITY_COVERAGE.csv"), R("LAYER_DOSE_COMPARISON.csv")
spec, ddd, dsum, outc, tr = R("SPECTRAL_COMPARISON.csv"), R("DDD_COMPARISON.csv"), R("DECISION_DISAGREEMENT_SUMMARY.csv"), R("OUTCOME_CLASSIFICATION.csv"), R("TRANSMISSION_COMPARISON.csv").set_index("case_id")
cmp_ = R("FROZEN_PREDICTION_COMPARISON.csv")
sm = spec[spec.row_type == "summary"].set_index("case_id")
ddc = lambda case: ddd[(ddd.case_id == case) & (ddd.niel_scenario == "total_srim")].set_index("energy_range")   # noqa: E731
W = lambda m, s: float(dsum[(dsum.model == m) & dsum.candidate_set.str.startswith(s)].total_width_Gy.iloc[0])   # noqa: E731
now = utc_now()
cm = lambda case, q: cmp_[(cmp_.case_id == case) & (cmp_.quantity == q)].iloc[0]   # noqa: E731
n_lay_out = lay[(lay.case_id == "T075") & lay.layer.isin(["perovskite", "MoS2", "FTO", "substrate_glass"])]
SI = (f"""# Scientific interpretation of the prospective benchmark (Stage B)

Written {now} UTC. Numbers from `tables/`. Formal outcome under the locked decision table: **{outc.iloc[0].value}**; exploratory outcome if the ineligible T010 planar run were admitted: *{outc.iloc[1].value}* (not preregistered).

## Levels of evidence (kept apart)
| level | what exists | this benchmark |
|---|---|---|
| software verification | independent re-implementation, unit/composition checks, bit-for-bit reproduction of the frozen predictions | yes (phase 2-4, re-verified here) |
| retrospective benchmark evaluation | comparison with MULASSIS cases that were examined during model development (5, 25, 50, 100 um) | yes (benchmark v7/v8) |
| prospective held-out predictive benchmarking | predictions frozen before the new runs, compared without change (10 and 75 um, same Monte Carlo code, interpolation) | **this stage** |
| independent experimental physical validation | measurements or an independent transport code | **none** |
The two new configurations lie inside the examined thickness range (5-100 um); a benchmark against the same code strengthens predictive evidence but does not establish experimental validation, universal applicability or physical exactness.

## 1. Does the alternative model outperform the original model at both unseen thicknesses?
Yes, for the perovskite dose: the absolute error fell from {imp.loc['T010', 'abs_error_original_Gy']:.2f} to {imp.loc['T010', 'abs_error_alternative_Gy']:.2f} Gy at 10 um (improvement {imp.loc['T010', 'improvement_pct']:.1f} %) and from {imp.loc['T075', 'abs_error_original_Gy']:.3f} to {imp.loc['T075', 'abs_error_alternative_Gy']:.3f} Gy at 75 um ({imp.loc['T075', 'improvement_pct']:.1f} %). For transmission, spectra and DDD the two models are identical, so neither outperforms the other there. The alternative model was also closer in MoS2 and FTO at both thicknesses (see `LAYER_DOSE_COMPARISON.csv`); it was not closer in the substrate glass at 10 um ({lay[(lay.case_id == 'T010') & (lay.layer == 'substrate_glass')].delta_original_pct.iloc[0]:+.1f} % original versus {lay[(lay.case_id == 'T010') & (lay.layer == 'substrate_glass')].delta_alternative_pct.iloc[0]:+.1f} % alternative).

## 2. Does it satisfy the preregistered perovskite dose tolerance?
Yes: |delta| = {abs(imp.loc['T010', 'delta_alternative_pct']):.2f} % (10 um) and {abs(imp.loc['T075', 'delta_alternative_pct']):.2f} % (75 um) against the locked 5 % target. It also satisfies P7 (smaller error than the original) at both. These are engineering tolerances; they do not imply statistical consistency (question 4).

## 3. Which transport and spectral metrics pass or fail?
None fails. Eligible (75 um): P1 fluence {acc[(acc.case_id == 'T075') & (acc.criterion == 'P1')].computed_value.iloc[0]:.2f} % (target 5), P2 {acc[(acc.case_id == 'T075') & (acc.criterion == 'P2')].computed_value.iloc[0]:.2f} pp (2), P3 mean energy {acc[(acc.case_id == 'T075') & (acc.criterion == 'P3')].computed_value.iloc[0]:.2f} % (5), P4 L1 {acc[(acc.case_id == 'T075') & (acc.criterion == 'P4')].computed_value.iloc[0]:.4f} (0.060), P5 {acc[(acc.case_id == 'T075') & (acc.criterion == 'P5')].computed_value.iloc[0]:.2f} % (3), P9 DDD {acc[(acc.case_id == 'T075') & (acc.criterion == 'P9')].computed_value.iloc[0]:.2f} % (5). """
      "Exploratory (10 um, ineligible planar run): all five pass too (fluence 1.70 %, 0.95 pp, 1.61 %, L1 0.033, 0.33 %, DDD 2.74 %). Weak margins: the 75 um mean energy (3.20 % against 5 %) and the 75 um DDD above 50 keV (4.83 % against 5 %). "
      f"Reading: the transport through the coverglass, Au and graphene agrees with MULASSIS to about 2 % in fluence and 3 % in mean energy; the bin-by-bin spectrum differs much more (mean absolute per-bin relative error {sm.loc['T075', 'mean_abs_rel_err_over_used_bins'] * 100:.0f} % at 75 um) because of the low-energy tail and bin noise.\n\n"
      "## 4. Are the remaining dose discrepancies larger than the MULASSIS statistical uncertainty?\n"
      f"At 10 um yes: the alternative-model perovskite error is {imp.loc['T010', 'z_alternative']:.1f} sigma (systematic residual of {imp.loc['T010', 'abs_error_alternative_Gy']:.2f} Gy). At 75 um no: {imp.loc['T075', 'z_alternative']:.2f} sigma. In the other layers the alternative model's residuals exceed 2 sigma in several layers (`LAYER_DOSE_COMPARISON.csv`: coverglass and Au are unchanged by the alternative model and differ from MULASSIS by 1.1-4.2 % (13-27 sigma); graphene by -0.4 % (1.6 sigma, within noise) at 10 um and -2.5 % (6.2 sigma) at 75 um; MoS2 3.0 sigma and FTO 5.0 sigma at 75 um). Low MULASSIS statistical error (<= 0.41 % per layer) is not accuracy, and the original model's error is 24 (75 um) and 152 (10 um) sigma.\n\n"
      "## 5. Do the sensitivity bounds contain the MULASSIS dose?\n"
      f"For the perovskite, MoS2 and FTO: yes at both thicknesses. For the substrate glass: yes at 75 um, no at 10 um (the MULASSIS dose is {cov[(cov.case_id == 'T010') & (cov.layer == 'substrate_glass')].distance_outside_envelope_pct.iloc[0]:.1f} % above the upper edge). The envelope is a sensitivity band built from earlier benchmark knowledge, not a confidence interval; its coverage is therefore not a probability statement.\n\n"
      "## 6. Does the low-energy spectral discrepancy persist?\n"
      f"Yes: MULASSIS is {abs(sm.loc['T075', 'region_lt0p1_delta_pct']):.1f} % (75 um) and {abs(sm.loc['T010', 'region_lt0p1_delta_pct']):.1f} % (10 um, exploratory) below the model below 0.1 MeV; in the DDD, 10-50 keV is {ddc('T075').loc['10-50 keV', 'delta_pct']:+.1f} % and {ddc('T010').loc['10-50 keV', 'delta_pct']:+.1f} %. The cause is unresolved. An exploratory look at the extra boundaries of the T010 run suggests that most of the integrated fluence deficit appears across the 80 nm Au layer (Boundary 2 to 3); this is not preregistered, not replicated, and not explained.\n\n"
      "## 7. Does the higher-energy DDD comparison satisfy its criterion?\n"
      f"Yes at 75 um ({abs(ddc('T075').loc['50 keV-1 GeV', 'delta_pct']):.2f} %, margin {5 - abs(ddc('T075').loc['50 keV-1 GeV', 'delta_pct']):.2f} pp) and, exploratorily, at 10 um ({abs(ddc('T010').loc['50 keV-1 GeV', 'delta_pct']):.2f} %). The full-spectrum DDD differs by {ddc('T075').loc['full spectrum', 'delta_pct']:+.1f} % / {ddc('T010').loc['full spectrum', 'delta_pct']:+.1f} % and is reported only. NIEL below 50 keV remains a model-consistency check.\n\n"
      "## 8. Does the alternative model improve conditional shielding decisions?\n"
      f"On the same expanded candidate set the total width of the dose-limit ranges in which a model selects a different candidate than MULASSIS is {W('original CSDA', 'primary'):.2f} Gy for the original and {W('alternative CSDA', 'primary'):.2f} Gy for the alternative model ({100 * (1 - W('alternative CSDA', 'primary') / W('original CSDA', 'primary')):.1f} % narrower; {W('original CSDA', 'benchmark_v8'):.2f} -> {W('alternative CSDA', 'benchmark_v8'):.2f} Gy on the benchmark_v8 set). "
      "Adding the held-out candidates raised both widths; that is a candidate-set effect, not model physics. The alternative model's remaining disagreement is concentrated in five narrow windows (0.031 Gy at 16.81-16.84, 0.052 Gy at 24.54-24.60, 0.56 Gy at 37.30-37.86, 1.73 Gy at 66.83-68.57 and 3.74 Gy at 96.34-100.08 Gy); in every one the alternative model selects a thinner coverglass than MULASSIS (it under-shields), the same direction as the original model. All limits are hypothetical; no tolerance criterion and no optimum thickness follow.\n\n"
      "## 9. Which earlier retrospective findings are now supported by prospective evidence?\n"
      "- The Bethe fallback was the dominant cause of the original dose error, and a PSTAR-based stopping power for the three untabulated layers removes 76-98 % of the dose error over the six thicknesses (89 % and 97 % at the two held-out ones; D02, D03, E02).\n"
      "- The original CSDA under-predicts the perovskite dose and the deficit shrinks with thickness (C05: +31 % at 10 um, +8 % at 75 um).\n- The ~2 % fluence overestimate and sub-1-pp transmission difference of the original transport (C01, C02; 75 um eligible, 10 um exploratory).\n"
      "- The persistent low-energy deficit and the dominance of 10-50 keV in the DDD discrepancy (C03, D12, D13).\n- The size of the hypothetical decision-disagreement reduction on equal candidate sets (F01, about 89 %).\n- The identical effective production cuts (D07).\n"
      "**Not strengthened:** the Au-layer gap (+4.17 % and -3.45 %, mechanism unknown), the substrate-glass dose of the alternative model at 10 um (outside its envelope), and the narrow margins of the 75 um mean energy (3.2 % against 5 %) and DDD above 50 keV (4.83 % against 5 %).\n\n"
      "## 10. Unresolved limitations\n"
      "Experimental validation; generalisation beyond two interpolation thicknesses, one stack and one environment; the origin of the low-energy deficit and of the Au-layer differences; the systematic 2.6 % residual at 10 um; the authenticity of the recovered files and of the source table; the production cuts; the eligibility of T010_PLANAR (a repeat run with Boundaries 1 and 4 only would settle it); the absence of any justified radiation-tolerance criterion. See `RESEARCH_LIMITATIONS.md`.\n"
      )
(REP / "SCIENTIFIC_INTERPRETATION.md").write_text(SI, encoding="utf-8")

LM = ["# Research limitations after Stage B\n", f"Written {now} UTC. Ordered by effect on the conclusions; 'status' compares with the limitation list of the thesis assessment.\n", "| # | limitation | effect | status after Stage B | removed by |", "|---|---|---|---|---|"]
lims = [
    ("Retrospective-only validation (four thicknesses examined during development)", "agreement at 5-100 um is not predictive evidence", "PARTLY REMOVED: two prospective interpolation cases exist (10, 75 um)", "extrapolation cases; more thicknesses; other stacks (pre-registered)"),
    ("Only two held-out thicknesses, both interpolation; one stack; one environment (ISS AP9 mean, protons, normal beam)", "no universality or extrapolation claim", "unchanged", "pre-registered extrapolation (e.g. thinner than 5 um, thicker than 100 um) and other stack designs"),
    ("The reference is the same Monte Carlo code (Geant4 10.1.3 QBBC through MULASSIS); no measurement and no second transport code", "agreement shows consistency with MULASSIS, not physical correctness; MULASSIS-side differences (user-defined materials, no nuclear stopping, cut handling) may account for the residuals", "unchanged", "SRIM/TRIM or another code; measurements"),
    ("T010_PLANAR scored eight boundaries; ineligible under locked rule 8.6; primary T010 transport/spectral/DDD criteria not counted; formal outcome inconclusive", "the formal benchmark outcome is inconclusive although all evaluable and exploratory criteria pass", "NEW", "a repeat T010 planar run with Boundaries 1 and 4 only (to be done by the user)"),
    ("All twelve files are recovered text of SPENVIS outputs supplied through ChatGPT (not native, not authenticated); two file names doubled .txt.txt; no screenshots", "locked rule 8.8 not met as written; handled as a documented user-approved deviation", "NEW for these runs (same limitation as the v7 recovered files)", "native exports with hashes and screenshots"),
    ("The SPENVIS GPS macro and source table are unavailable; spectral consistency of the sampled source is shown, authenticity is not", "the typed source may differ slightly from the AP9 grid; the effect is common to all runs", "unchanged", "the original source file"),
    ("Production cuts: effective 100 um cuts in the layers (88 keV e- in the perovskite) although 10 nm/1 um were requested; no convergence study", "delta-electron production is suppressed relative to the requested fine cuts; fine-cut behaviour unknown", "unchanged", "a run with correctly assigned fine cuts and a convergence series"),
    ("Residual dose error of the alternative model: 2.6 % (16 sigma) at 10 um; 0.2 % (0.6 sigma) at 75 um; substrate-glass dose outside its envelope at 10 um", "the alternative model is closer, not exact; part of the residual is systematic and unexplained", "refined", "stopping-power data for iodine and sulfur compounds; transport with scattering and straggling"),
    ("Low-energy spectral deficit (-42 to -45 % below 0.1 MeV) and the 10-50 keV DDD difference (-70 to -72 %) persist; cause unknown; NIEL below 50 keV only a model-consistency check", "full-spectrum DDD differs by -11.5 % / -17.0 %", "unchanged (persistence confirmed)", "resolution of the MULASSIS low-energy behaviour; Boundary 2-3 scoring (exploratory hint: most of the fluence difference appears across the Au layer at 10 um)"),
    ("Au-layer dose differs by +4.17 % (10 um) and -3.45 % (75 um); mechanism unknown", "layer-wise agreement not complete", "unchanged", "investigation of the Au stopping/scattering treatment"),
    ("Engineering targets (5 %, 2 pp, 8 % ...) were set from earlier benchmark errors; the DDD target passed at 75 um with 0.17 pp margin; the envelope is not a confidence interval", "passing a target is not statistical consistency or a physical tolerance", "unchanged", "targets justified by an application requirement"),
    ("Server time zone of the SPENVIS stamps inferred (UTC+1), not recorded", "the ordering 'predictions before simulations' is inferred from file save times", "NEW", "a recorded time zone or server log"),
    ("CSDA physics: straight-ahead normal incidence, no straggling, scattering, delta-electron or secondary transport; local deposition", "oblique-path and straggling effects of a few percent are not modelled", "unchanged", "a transport model with these effects"),
    ("Decision analysis: hypothetical limits, five (six) candidates, discrete choice; widths depend on the candidate set", "no tolerance criterion, no optimum thickness; widths grow with the candidate set", "extended to the expanded set", "an application-justified requirement; more candidates"),
    ("ESA manual and MULASSIS source not available; the boundary convention rests on the project's data (Boundary 1 = incident surface, consistent through Boundary 7)", "convention verified by data only", "supported by the T010 extra boundaries (exploratory)", "reading the manual"),
]
for i, r in enumerate(lims, 1):
    LM.append(f"| {i} | " + " | ".join(r) + " |")
(REP / "RESEARCH_LIMITATIONS.md").write_text("\n".join(LM) + "\n", encoding="utf-8")

UP = f"""# Updated research assessment after the prospective benchmark

Written {now} UTC. This supplements `diagnostics/thesis_assessment/FINAL_RESEARCH_ASSESSMENT.md`, which is unchanged.

## What is now supported
1. **Prospective held-out evidence for the alternative stopping-power model.** Predictions frozen at 2026-12-03T23:13:44Z (before the runs of 2026-12-04) gave the perovskite dose within {abs(imp.loc['T010', 'delta_alternative_pct']):.2f} % (10 um) and {abs(imp.loc['T075', 'delta_alternative_pct']):.2f} % (75 um) of MULASSIS, a reduction of the original model's error by {imp.loc['T010', 'improvement_pct']:.1f} % and {imp.loc['T075', 'improvement_pct']:.1f} %, with no calibration against these results.
2. **The retrospective improvement generalised to two interpolation thicknesses** (retrospective, 5/25/50/100 um: 88.1, 89.5, 97.9, 76.1 %; prospective, 10/75 um: 89.4, 97.4 %).
3. **Transmission and spectra** of the original transport agree with MULASSIS to about 2 % in fluence (75 um eligible; 10 um exploratory) and are unchanged by the alternative model; the low-energy deficit persists.
4. **Decision disagreement:** on the same expanded candidate set the alternative model's total disagreement width is {W('alternative CSDA', 'primary'):.2f} Gy against {W('original CSDA', 'primary'):.2f} Gy ({100 * (1 - W('alternative CSDA', 'primary') / W('original CSDA', 'primary')):.1f} % narrower; hypothetical limits).

## What remains unchanged or weaker
- Formal outcome: **{outc.iloc[0].value}** (T010_PLANAR ineligible); the exploratory classification would be *{outc.iloc[1].value}*, not preregistered.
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
"""
(REP / "UPDATED_RESEARCH_ASSESSMENT.md").write_text(UP, encoding="utf-8")
print("reports 4-6 written")
