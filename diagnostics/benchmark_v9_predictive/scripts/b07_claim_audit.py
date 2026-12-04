"""Stage B step 7: updated scientific claim audit. The original diagnostics/thesis_assessment/SCIENTIFIC_CLAIM_AUDIT.csv is read and NOT modified; the updated audit is written to tables/UPDATED_SCIENTIFIC_CLAIM_AUDIT.csv.
python -I scripts/b07_claim_audit.py
Evidence levels used here: CONFIRMED_COMPUTATIONALLY | SUPPORTED_BY_PROSPECTIVE_HELD_OUT_BENCHMARK (new: the reference is the same Monte Carlo code, two interpolation cases) | SUPPORTED_BY_EXISTING_BENCHMARK (retrospective)
| SUPPORTED_BY_INDEPENDENT_REFERENCE_DATA | PLAUSIBLE_UNCONFIRMED | UNRESOLVED. No level is 'experimentally validated'."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402
from b_common import *  # noqa: E402,F401,F403

AUDIT0 = D / "thesis_assessment" / "SCIENTIFIC_CLAIM_AUDIT.csv"
H0 = sha(AUDIT0)
orig = pd.read_csv(AUDIT0).set_index("claim_id")
sel75 = pd.read_csv(TAB / "SHIELDING_DECISION_ANALYSIS.csv")
sel75 = sel75[(sel75.hypothetical_limit_Gy == 75.0) & sel75.candidate_set.str.startswith("primary")].iloc[0]
cmp_ = pd.read_csv(TAB / "FROZEN_PREDICTION_COMPARISON.csv")
acc = pd.read_csv(TAB / "ACCEPTANCE_CRITERIA_RESULTS.csv")
lay = pd.read_csv(TAB / "LAYER_DOSE_COMPARISON.csv")
tr = pd.read_csv(TAB / "TRANSMISSION_COMPARISON.csv").set_index("case_id")
spec = pd.read_csv(TAB / "SPECTRAL_COMPARISON.csv")
sm = spec[spec.row_type == "summary"].set_index("case_id")
dd = pd.read_csv(TAB / "DDD_COMPARISON.csv")
cov = pd.read_csv(TAB / "SENSITIVITY_COVERAGE.csv")
imp = pd.read_csv(TAB / "PEROVSKITE_DOSE_IMPROVEMENT.csv").set_index("case_id")
dsum = pd.read_csv(TAB / "DECISION_DISAGREEMENT_SUMMARY.csv")
cls = load_cls()
inc = pd.read_csv(TAB / "INCIDENT_SPECTRUM_COMPARISON.csv")
PEND = "SUPPORTED_BY_PROSPECTIVE_HELD_OUT_BENCHMARK"
F = {"files": "diagnostics/benchmark_v9_predictive/tables/"}


def cv(case, q, lay_="", col="delta_pct_vs_original"):
    r = cmp_[(cmp_.case_id == case) & (cmp_.quantity == q) & (cmp_.layer_or_range.fillna("") == lay_)].iloc[0]
    return float(r[col])


def w(model, setname):
    return float(dsum[(dsum.model == model) & dsum.candidate_set.str.startswith(setname)].total_width_Gy.iloc[0])


ddlo = lambda case: dd[(dd.case_id == case) & (dd.niel_scenario == "total_srim")].set_index("energy_range")   # noqa: E731
share = {c: 100 * (ddlo(c).loc["10-50 keV", "DDD_MULASSIS"] - ddlo(c).loc["10-50 keV", "DDD_model_original_equals_alternative"]) / (ddlo(c).loc["full spectrum", "DDD_MULASSIS"] - ddlo(c).loc["full spectrum", "DDD_model_original_equals_alternative"]) for c in ("T010", "T075")}
rows = []


def upd(cid, new_ev, level, vtype, nums, files, limits, wording, changed=True):
    o = orig.loc[cid]
    rows.append(dict(claim_id=cid, original_claim=o.claim, previous_evidence_level=o.classification, previous_validation_type=o.validation_type, change="STRENGTHENED" if changed == "up" else ("NUANCED" if changed == "nuance" else ("UNCHANGED" if not changed else "UPDATED")), new_evidence=new_ev, updated_evidence_level=level, updated_validation_type=vtype,
                     supporting_numerical_results=nums, supporting_files=files, remaining_limitations=limits, recommended_thesis_wording=wording))


T = TAB.relative_to(ROOT).as_posix() + "/"
upd("C01", "T075 (eligible) forward fluence at Boundary 4 is 1.94 % below the original/alternative CSDA prediction (z = -9.6 sigma); T010 (planar run ineligible, exploratory) -1.70 %. Same sign and size as the four retrospective cases.", PEND + " (T075); T010 exploratory", "PROSPECTIVE_HELD_OUT_BENCHMARK + exploratory",
    f"T075 delta {cv('T075', 'transmitted forward fluence at Boundary 4'):+.3f} %; T010 (exploratory) {cv('T010', 'transmitted forward fluence at Boundary 4'):+.3f} %; locked target <= 5 %: PASS", T + "FROZEN_PREDICTION_COMPARISON.csv", "One eligible planar run; interpolation; same reference code; 5 um and 100 um planar earlier runs remain provisional.",
    "The built-in CSDA overestimated the forward fluence at the perovskite entrance by about 2 % relative to MULASSIS in all examined configurations, including one held-out thickness (75 um; 10 um exploratory).", "up")
upd("C02", "Measured MULASSIS transmission differs from the prediction by -0.46 pp (T075) and -0.95 pp (T010, exploratory).", PEND + " (T075)", "PROSPECTIVE_HELD_OUT_BENCHMARK",
    f"Delta T: T075 {tr.loc['T075', 'delta_T_percentage_points']:+.3f} pp; T010 (exploratory) {tr.loc['T010', 'delta_T_percentage_points']:+.3f} pp; target <= 2 pp: PASS", T + "TRANSMISSION_COMPARISON.csv", "As C01.", "Transmission differences stay below one percentage point in the held-out cases.", "up")
upd("C03", "The low-energy deficit persists: fluence below 0.1 MeV is 42.1 % (T075) and 44.6 % (T010, exploratory) below the model; 0.1-5 MeV -2.9 % / -0.6 %; above 5 MeV within 0.34 %.", PEND + " (T075)", "PROSPECTIVE_HELD_OUT_BENCHMARK",
    f"<0.1 MeV: T075 {sm.loc['T075', 'region_lt0p1_delta_pct']:+.2f} %, T010 {sm.loc['T010', 'region_lt0p1_delta_pct']:+.2f} %; >5 MeV: {sm.loc['T075', 'region_gt5_delta_pct']:+.2f} %, {sm.loc['T010', 'region_gt5_delta_pct']:+.2f} %; normalised L1 {sm.loc['T075', 'normalised_L1']:.4f} / {sm.loc['T010', 'normalised_L1']:.4f}", T + "SPECTRAL_COMPARISON.csv",
    "The cause of the deficit remains unresolved (D13).", "The MULASSIS spectrum is far below the CSDA spectrum below 0.1 MeV in every examined configuration; this is a persistent feature, not a statistical effect.", "up")
upd("C04", "Mean transmitted energy of MULASSIS is 3.20 % (T075) and 1.61 % (T010, exploratory) above the model. The T075 value is slightly above the earlier maximum of 2.93 % but inside the locked 5 % target.", PEND + " (T075)", "PROSPECTIVE_HELD_OUT_BENCHMARK",
    f"T075 {cv('T075', 'mean transmitted energy (bin-centre weighted)'):+.3f} % (z {cv('T075', 'mean transmitted energy (bin-centre weighted)', col='z_vs_original'):.1f}); T010 {cv('T010', 'mean transmitted energy (bin-centre weighted)'):+.3f} %", T + "FROZEN_PREDICTION_COMPARISON.csv", "As C01.", "The CSDA mean transmitted energy is low by 1-3 % in all configurations; the range of the observed offset is wider than first reported (3.2 % at 75 um).", "nuance")
upd("C05", "Original CSDA under-predicts the perovskite dose by 31.2 % (10 um) and 7.7 % (75 um), continuing the trend 45.5 / 16.4 / 11.5 / 5.5 %.", PEND, "PROSPECTIVE_HELD_OUT_BENCHMARK",
    f"original delta T010 {imp.loc['T010', 'delta_original_pct']:+.2f} %, T075 {imp.loc['T075', 'delta_original_pct']:+.2f} %", T + "PEROVSKITE_DOSE_IMPROVEMENT.csv", "Interpolation cases.", "The original model's dose deficit decreases monotonically with coverglass thickness: +31 % at 10 um and +8 % at 75 um (MULASSIS relative to the model).", "up")
upd("C06", "Unchanged-layer doses agree within -2.5 to +1.6 % (coverglass +1.64 / +1.14 %, graphene -0.44 / -2.45 %); Au +4.17 % (10 um) and -3.45 % (75 um).", PEND, "PROSPECTIVE_HELD_OUT_BENCHMARK",
    "coverglass " + ", ".join(f"{cv(c, 'absorbed dose, total local deposition', 'coverglass'):+.2f}" for c in ("T010", "T075")) + " %; graphene " + ", ".join(f"{cv(c, 'absorbed dose, total local deposition', 'graphene'):+.2f}" for c in ("T010", "T075")) + " %", T + "LAYER_DOSE_COMPARISON.csv", "The T010 coverglass value is marginally outside the earlier +1.5 % range.", "Layers with PSTAR tables agree with MULASSIS to within about 2.5 %.", "nuance")
upd("C08", "Boundary-4 forward fluence again agrees with the CSDA entrance fluence to 1.9 % (T075).", "SUPPORTED_BY_EXISTING_BENCHMARK (strengthened by the T075 held-out case)", "PROSPECTIVE_HELD_OUT_BENCHMARK", f"T075 delta {cv('T075', 'transmitted forward fluence at Boundary 4'):+.2f} %", T + "FROZEN_PREDICTION_COMPARISON.csv",
    "The ESA manual page was never retrieved; the T010 planar run scored all eight boundaries (not used for the convention).", "The data are consistent with Boundary 4 being the perovskite entrance; the manual text itself has not been verified.", "nuance")
upd("D02", "Alternative perovskite stopping power reduces the dose gap to +2.59 % (10 um) and +0.19 % (75 um) in a held-out test with frozen predictions.", PEND, "PROSPECTIVE_HELD_OUT_BENCHMARK",
    f"alternative delta T010 {imp.loc['T010', 'delta_alternative_pct']:+.3f} %, T075 {imp.loc['T075', 'delta_alternative_pct']:+.3f} %; locked target <= 5 %: PASS at both", T + "PEROVSKITE_DOSE_IMPROVEMENT.csv; " + T + "ACCEPTANCE_CRITERIA_RESULTS.csv", "Two interpolation cases; same reference code; no experimental validation; P6 tolerance is an engineering target.",
    "In a prospective held-out benchmark against MULASSIS at 10 and 75 um coverglass, the alternative stopping-power model predicted the perovskite dose to within 2.6 % and 0.2 % without any calibration.", "up")
upd("D03", "The stopping-power fallback explains most of the dose gap at both new thicknesses (improvement 89.4 % at 10 um, 97.4 % at 75 um).", PEND, "PROSPECTIVE_HELD_OUT_BENCHMARK",
    f"improvement T010 {imp.loc['T010', 'improvement_pct']:.2f} %, T075 {imp.loc['T075', 'improvement_pct']:.2f} %", T + "PEROVSKITE_DOSE_IMPROVEMENT.csv", "Not a unique-cause proof; the reference is a simulation.", "The invalid low-energy stopping power of the Bethe fallback accounts for roughly 90-97 % of the original model's dose error in the held-out cases.", "up")
upd("D04", "At 75 um the alternative-model dose is statistically consistent with MULASSIS (z = 0.63); at 10 um it is not (z = 16.2): the residual 1.73 Gy (2.6 %) is systematic.", "CONFIRMED_COMPUTATIONALLY", "PROSPECTIVE_HELD_OUT_BENCHMARK",
    f"z alt: T010 {imp.loc['T010', 'z_alternative']:.2f}, T075 {imp.loc['T075', 'z_alternative']:.2f}; z orig: {imp.loc['T010', 'z_original']:.1f}, {imp.loc['T075', 'z_original']:.1f}", T + "PEROVSKITE_DOSE_IMPROVEMENT.csv", "Statistical consistency at 75 um does not mean the model is exact.", "The residual error is larger than the MULASSIS statistical uncertainty at 10 um but not at 75 um.", "nuance")
upd("D05", "Au gap: +4.17 % (10 um, inside the pre-registered range -0.4..+7.9 %) and -3.45 % (75 um, slightly outside the pre-registered -3.3..-2.4 %). Unresolved remains.", "UNRESOLVED / PLAUSIBLE_UNCONFIRMED (unchanged)", "PROSPECTIVE_HELD_OUT_BENCHMARK",
    f"Au delta T010 {cv('T010', 'absorbed dose, total local deposition', 'Au'):+.2f} %, T075 {cv('T075', 'absorbed dose, total local deposition', 'Au'):+.2f} %", T + "LAYER_DOSE_COMPARISON.csv", "Mechanism not identified.", "The Au-layer dose differs from MULASSIS by a few percent of either sign; no mechanism has been established.", False)
upd("D07", "All four new reports print identical effective production cuts (perovskite e- 88.1421 keV; region_01 lists no material).", "CONFIRMED_COMPUTATIONALLY", "SOFTWARE_VERIFICATION", "SIMULATION_CHECKS.csv: rule 8.5 passed for all four runs", T + "SIMULATION_CHECKS.csv", "The printed block may not reflect the cuts in force.", "The cut setting of the benchmark is the same in all runs; it should be stated as a benchmark limitation.", False)
upd("D12", f"DDD gap: 10-50 keV supplies {share['T010']:.0f} % (T010, exploratory) and {share['T075']:.0f} % (T075) of the net full-spectrum difference; above 50 keV the difference is -2.74 % (T010, exploratory) and -4.83 % (T075).", PEND + " (T075)", "PROSPECTIVE_HELD_OUT_BENCHMARK",
    f"share of net difference from 10-50 keV: T010 {share['T010']:.1f} %, T075 {share['T075']:.1f} %; delta 50 keV-1 GeV: T010 {ddlo('T010').loc['50 keV-1 GeV', 'delta_pct']:+.2f} %, T075 {ddlo('T075').loc['50 keV-1 GeV', 'delta_pct']:+.2f} %", T + "DDD_COMPARISON.csv", "At 75 um the above-50-keV error (4.83 %) is within 0.17 pp of the 5 % target; the 10-50 keV region has few counts (6 % relative error at 75 um).",
    "The 10-50 keV region dominates the DDD discrepancy at the thin held-out thickness; at 75 um the above-50-keV difference is close to the 5 % target.", "nuance")
upd("D13", "The 10-50 keV spectral deficit persists (-72.5 % and -70.1 % of the DDD in that range; fluence below 0.1 MeV -44.6 % / -42.1 %); its cause is still unresolved.", "UNRESOLVED (unchanged)", "PROSPECTIVE_HELD_OUT_BENCHMARK", "see C03, D12", T + "SPECTRAL_COMPARISON.csv; " + T + "DDD_COMPARISON.csv", "No mechanism identified.", "The low-energy deficit is reproducible but unexplained.", False)
upd("E01", "Boundary-4 spectra are identical for both models by construction; the new comparison therefore gives identical transport, spectral and DDD results for the two models.", "CONFIRMED_COMPUTATIONALLY (unchanged)", "SOFTWARE_VERIFICATION", "frozen predictions: identical per-bin spectra", "diagnostics/benchmark_v9_predictive/frozen_predictions/", "-", "The alternative model does not change transmission, spectra or DDD.", False)
upd("E02", "Dose error reduced by 89.4 % (10 um) and 97.4 % (75 um) in the held-out cases: 14.58 Gy and 1.17 Gy.", PEND, "PROSPECTIVE_HELD_OUT_BENCHMARK", f"improvement T010 {imp.loc['T010', 'improvement_pct']:.2f} %, T075 {imp.loc['T075', 'improvement_pct']:.2f} %", T + "PEROVSKITE_DOSE_IMPROVEMENT.csv", "Interpolation; same code.", "The alternative model reduced the perovskite dose error by 89 % and 97 % at the two held-out thicknesses.", "up")
c10 = cov[(cov.case_id == "T010") & (cov.layer == "substrate_glass")].iloc[0]
upd("E03", "The MULASSIS perovskite dose is inside the stopping-power envelope at both held-out thicknesses (also MoS2 and FTO). The substrate-glass dose at 10 um is outside it (+2.8 % beyond the upper edge).", PEND + " (partial)", "PROSPECTIVE_HELD_OUT_BENCHMARK",
    "inside: perovskite, MoS2, FTO at 10 and 75 um; substrate glass inside at 75 um, outside at 10 um by " + f"{c10.distance_outside_envelope_pct:.2f} %", T + "SENSITIVITY_COVERAGE.csv", "The envelope is not a confidence interval; it was constructed from earlier benchmark knowledge.", "The sensitivity bounds contained the MULASSIS perovskite dose in both held-out cases, but not the substrate-glass dose at 10 um; the bounds are not statistical intervals.", "nuance")
upd("E07", "Unchanged: the alternative model is an additive approximation, not physically exact; 10 um residual 2.6 %.", "CONFIRMED_COMPUTATIONALLY (unchanged)", "NOT_APPLICABLE", "-", "-", "-", "The model is not physically exact.", False)
for cid in ("F01", "F02"):
    upd(cid, f"Expanded set {{5, 10, 25, 50, 75}} um: total disagreement width {w('original CSDA', 'primary'):.2f} Gy (original) vs {w('alternative CSDA', 'primary'):.2f} Gy (alternative); on the benchmark_v8 set {w('original CSDA', 'benchmark_v8'):.2f} -> {w('alternative CSDA', 'benchmark_v8'):.2f} Gy is reproduced.", PEND + " (dose inputs); decision numbers hypothetical", "PROSPECTIVE_HELD_OUT_BENCHMARK",
        f"expanded {w('original CSDA', 'primary'):.4f} -> {w('alternative CSDA', 'primary'):.4f} Gy ({100 * (1 - w('alternative CSDA', 'primary') / w('original CSDA', 'primary')):.1f} % narrower); old set {w('original CSDA', 'benchmark_v8'):.4f} -> {w('alternative CSDA', 'benchmark_v8'):.4f} Gy ({100 * (1 - w('alternative CSDA', 'benchmark_v8') / w('original CSDA', 'benchmark_v8')):.1f} %)", T + "DECISION_DISAGREEMENT_SUMMARY.csv", "Hypothetical limits; widths depend on the candidate set; the increase of both widths is mostly the extra candidates.", "On the same expanded candidate set the alternative model reduces the disagreement with MULASSIS by about 89 %.", "nuance")
upd("F03", f"At a hypothetical 75 Gy limit (expanded candidate set) the original CSDA selects {sel75['original CSDA']}, the alternative CSDA {sel75['alternative CSDA']} and MULASSIS {sel75['MULASSIS']} (the benchmark_v8 statement for the old set was 5 / 25 / 25 um).", PEND + " (dose inputs)", "PROSPECTIVE_HELD_OUT_BENCHMARK", "SHIELDING_DECISION_ANALYSIS.csv", T + "SHIELDING_DECISION_ANALYSIS.csv", "Hypothetical.", "At a hypothetical 75 Gy limit the original CSDA would select a thinner coverglass than MULASSIS, whereas the alternative CSDA selects the same candidate as MULASSIS; the limit is hypothetical.", "nuance")
upd("F04", "Unchanged: the 100 um dose result stays conditionally compatible and separate (sensitivity set widths 57.37 / 6.28 Gy).", "SUPPORTED_BY_EXISTING_BENCHMARK (unchanged)", "RETROSPECTIVE_BENCHMARK", f"sensitivity set widths {w('original CSDA', 'sensitivity'):.2f} / {w('alternative CSDA', 'sensitivity'):.2f} Gy", T + "DECISION_DISAGREEMENT_SUMMARY.csv", "Conditions unchanged.", "Keep the 100 um result separate.", False)
upd("F06", "A prospective held-out benchmark against the same Monte Carlo code now exists for two interpolation thicknesses; the four earlier thicknesses remain retrospective.", "CONFIRMED (process statement)", "NOT_APPLICABLE", "-", "diagnostics/benchmark_v9_predictive/preregistration/", "The two cases are interpolation; the T010 planar run is ineligible; the files are recovered text.", "Predictions were frozen before the new simulations and compared without modification; this is prospective predictive benchmarking against Monte Carlo, not experimental validation.", "nuance")
upd("F07", "Independent experimental validation still does not exist; prospective predictive benchmarking (outcome formally INCONCLUSIVE because the T010 planar run is ineligible; all locked criteria pass on every evaluable and exploratory comparison) exists for two thicknesses.", "CONFIRMED (process statement, updated)", "NOT_APPLICABLE", "-", T + "OUTCOME_CLASSIFICATION.csv", "No measurement; no second transport code; one stack, one environment.", "Do not describe the model as validated; describe it as having passed a pre-registered held-out benchmark against MULASSIS at two interpolation thicknesses.", "nuance")
# new claims
new = [
    ("G01", "At the two held-out thicknesses the alternative CSDA model predicts the perovskite dose within the locked 5 % target (2.59 % and 0.19 %) and with a smaller error than the original model.", PEND, "PROSPECTIVE_HELD_OUT_BENCHMARK", f"P6/P7 PASS: delta_alt {imp.loc['T010', 'delta_alternative_pct']:+.3f} %, {imp.loc['T075', 'delta_alternative_pct']:+.3f} %", T + "ACCEPTANCE_CRITERIA_RESULTS.csv", "Interpolation; same code; MC-reference only.", "Headline prospective result."),
    ("G02", ("The repeat run T010_PLANAR_R2 (boundaries 1 and 4 only, six blocks) satisfies all configuration checks and replaces the ineligible first attempt in the primary analysis; its Boundary-1 and Boundary-4 data are bit-identical to those of the first attempt (same SPENVIS seed), so it is not an independent statistical replicate." if REPEAT_MODE else "T010_PLANAR is ineligible for the primary benchmark under locked rule 8.6 (24 blocks, boundaries 1-8 scored instead of 1 and 4); this is a data-eligibility failure, not a predictive failure."), "CONFIRMED_COMPUTATIONALLY", "SOFTWARE_VERIFICATION", f"{cls.loc['T010_PLANAR', 'configuration_checks_passed']} configuration checks passed; failed: {cls.loc['T010_PLANAR', 'failed_configuration_checks']}", T + "SIMULATION_CLASSIFICATION.csv; " + T + "SIMULATION_CHECKS.csv", "Whether the extra scoring could affect the transport cannot be established without MULASSIS documentation.", "State the deviation and the exploratory status of the T010 transport results."),
    ("G03", "The new MULASSIS sources are statistically consistent with the sources of the earlier runs (pairwise chi2 per bin 0.89-1.30) and show the same chi2 per bin (8.3-9.4) against the frozen AP9 grid as the earlier runs (7.9-9.3); this does not authenticate the unavailable GPS source table.", "CONFIRMED_COMPUTATIONALLY", "SOFTWARE_VERIFICATION", f"chi2/bin vs AP9: {', '.join(f'{x:.2f}' for x in inc[inc.comparison.str.contains('(new) vs frozen')].chi2_per_bin)}", T + "INCIDENT_SPECTRUM_COMPARISON.csv", "The source table itself remains unverified; per-bin differences of about 0.2-0.4 % to the AP9 grid are known.", "Source provenance limitation retained."),
    ("G04", "All four new runs follow the Stage A freeze: the SPENVIS time stamps (inferred UTC+1) are 8-9 h after the predictions.", "CONFIRMED_COMPUTATIONALLY (given the inferred server offset)", "SOFTWARE_VERIFICATION", "SIMULATION_TIMESTAMPS.csv: save lags 2.8-8.7 min if UTC+1; negative if UTC", T + "SIMULATION_TIMESTAMPS.csv", "The server offset is inferred, not recorded.", "State that the ordering was verified from file save times."),
    ("G05", ("Formal benchmark outcome under the locked decision table, with the repeat T010 planar run as the eligible T010 planar data: PREDICTIVE SUCCESS (all 9 criteria pass at both thicknesses on eligible data; deviations D and the non-independent repeat disclosed)." if REPEAT_MODE else "Formal benchmark outcome under the locked decision table: INCONCLUSIVE (a required run is excluded). All 9 criteria pass on the eligible data and on the exploratory T010 planar values; with T010_PLANAR admitted (not preregistered) the same table would give predictive success."), "CONFIRMED_COMPUTATIONALLY", "PROSPECTIVE_HELD_OUT_BENCHMARK", "OUTCOME_CLASSIFICATION.csv", T + "OUTCOME_CLASSIFICATION.csv", "The exploratory classification is not a preregistered result.", "Report both outcomes with their status."),
    ("G06", "P9 (DDD above 50 keV) passed at 75 um with only 0.17 percentage points of margin (4.83 % vs 5 %).", "CONFIRMED_COMPUTATIONALLY", "PROSPECTIVE_HELD_OUT_BENCHMARK", f"{ddlo('T075').loc['50 keV-1 GeV', 'abs_delta_pct']:.3f} %", T + "DDD_COMPARISON.csv", "The target was flagged as thin before the run.", "A narrow pass should not be presented as a comfortable one."),
]
for cid, claim, lvl, vt, nums, files, lim, wording in new:
    rows.append(dict(claim_id=cid, original_claim="(new claim of Stage B) " + claim, previous_evidence_level="(none)", previous_validation_type="(none)", change="NEW", new_evidence=claim, updated_evidence_level=lvl, updated_validation_type=vt, supporting_numerical_results=nums, supporting_files=files, remaining_limitations=lim, recommended_thesis_wording=wording))
touched = {r["claim_id"] for r in rows}
for cid, o in orig.iterrows():
    if cid not in touched:
        rows.append(dict(claim_id=cid, original_claim=o.claim, previous_evidence_level=o.classification, previous_validation_type=o.validation_type, change="UNCHANGED", new_evidence="no new evidence in Stage B", updated_evidence_level=o.classification, updated_validation_type=o.validation_type,
                         supporting_numerical_results="", supporting_files=o.evidence_files, remaining_limitations=o.caveat, recommended_thesis_wording="unchanged"))
df = pd.DataFrame(rows).sort_values("claim_id")
df.to_csv(TAB / "UPDATED_SCIENTIFIC_CLAIM_AUDIT.csv", index=False)
assert sha(AUDIT0) == H0, "the original claim audit was modified"
print(df.change.value_counts().to_string())
print(df[df.change != "UNCHANGED"][["claim_id", "change", "previous_evidence_level", "updated_evidence_level"]].to_string())
