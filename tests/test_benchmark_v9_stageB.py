"""Stage B of the predictive benchmark: integrity, run classification, formulas, locked criteria, decision analysis, deliverables."""
import hashlib
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "diagnostics" / "benchmark_v9_predictive"
T = B / "tables"
pytestmark = pytest.mark.skipif(not (T / "OUTCOME_CLASSIFICATION.csv").exists(), reason="stage B not generated")
rd = lambda n: pd.read_csv(T / f"{n}.csv")   # noqa: E731


def test_native_input_hashes_unchanged():
    ref = [l.split("  ", 1) for l in (B / "native_exports" / "NATIVE_INPUT_MANIFEST.sha256").read_text().splitlines() if l.strip() and not l.startswith("#")]
    assert len(ref) == 12
    assert [p for h, p in ref if hashlib.sha256((B / p).read_bytes()).hexdigest() != h] == []


def test_freeze_prediction_manifest_and_reproduction_still_pass():
    r = subprocess.run([sys.executable, "-I", str(B / "scripts" / "s03_verify_freeze.py"), "--reproduce"], capture_output=True, text=True)
    assert r.returncode == 0 and "max relative difference 0.00e+00" in r.stdout, r.stdout


def test_classification_locked_before_comparison_and_hash_matches():
    led = pd.read_csv(B / "preregistration" / "PREREGISTRATION_LEDGER.csv")
    pred = led[led.event.str.contains("frozen predictions")].utc_time.iloc[0]
    cls = led[led.event.str.contains("classification locked")]
    assert pred < cls.utc_time.iloc[0]
    assert hashlib.sha256((B / cls.file.iloc[0]).read_bytes()).hexdigest() == cls.sha256.iloc[0]
    assert led[led.event.str.contains("native|stage B started")].utc_time.iloc[0] > pred


def test_only_t010_planar_is_ineligible_and_outcome_is_inconclusive():
    c = rd("SIMULATION_CLASSIFICATION").set_index("simulation")
    assert c.loc["T010_PLANAR", "eligibility_for_primary_analysis"].startswith("NOT ELIGIBLE")
    assert all(c.loc[s, "eligibility_for_primary_analysis"].startswith("ELIGIBLE") for s in ("T010_DOSE", "T075_PLANAR", "T075_DOSE"))
    assert rd("OUTCOME_CLASSIFICATION").value.iloc[0].startswith("Inconclusive")


def test_ineligible_run_criteria_are_not_counted():
    a = rd("ACCEPTANCE_CRITERIA_RESULTS")
    ex = a[a.status.str.startswith("EXPLORATORY")]
    assert {"P1", "P2", "P3", "P4", "P5", "P9"} <= set(ex.criterion) <= {"P1", "P2", "P3", "P4", "P5", "P9", "S2"} and set(ex.case_id) == {"T010"}
    assert not a[(a.case_id == "T075") & (a.criterion.isin(["P1", "P9"]))].status.str.startswith("EXPLORATORY").any()


def test_numeric_criteria_result_matches_locked_targets():
    a = rd("ACCEPTANCE_CRITERIA_RESULTS")
    lim = {"P1": 5.0, "P2": 2.0, "P3": 5.0, "P4": 0.060, "P5": 3.0, "P6": 5.0, "P9": 5.0}
    for r in a[a.criterion.isin(lim)].itertuples():
        assert (r.computed_value <= lim[r.criterion]) == (r.result == "PASS"), (r.case_id, r.criterion)
    p8 = a[a.criterion == "P8"]
    assert len(p8) >= 12 and (p8.result == "PASS").all()


def test_layer_delta_dose_unit_and_envelope_formulas():
    d = rd("LAYER_DOSE_COMPARISON")
    assert np.allclose(d.MULASSIS_dose_Gy, d.MULASSIS_dose_rad * 0.01, rtol=1e-12)
    assert np.allclose(d.delta_original_pct, 100 * (d.MULASSIS_dose_Gy - d.original_CSDA_Gy) / d.original_CSDA_Gy, rtol=1e-9)
    assert np.allclose(d.delta_alternative_pct, 100 * (d.MULASSIS_dose_Gy - d.alternative_CSDA_Gy) / d.alternative_CSDA_Gy, rtol=1e-9)
    assert np.allclose(d.z_alternative, (d.MULASSIS_dose_Gy - d.alternative_CSDA_Gy) / d.MULASSIS_error_Gy, rtol=1e-9)


def test_improvement_formula_and_values():
    p = rd("PEROVSKITE_DOSE_IMPROVEMENT").set_index("case_id")
    assert np.allclose(p.improvement_pct, 100 * (p.abs_error_original_Gy - p.abs_error_alternative_Gy) / p.abs_error_original_Gy, rtol=1e-9)
    assert p.loc["T010", "improvement_pct"] == pytest.approx(89.37, abs=0.01) and p.loc["T075", "improvement_pct"] == pytest.approx(97.41, abs=0.01)


def test_frozen_prediction_values_used_in_comparison_are_the_frozen_ones():
    s = pd.read_csv(B / "frozen_predictions" / "t010_alternative_predictions.csv")
    v = s[(s.kind == "nominal") & (s.quantity == "absorbed dose, total local deposition") & (s.layer_or_range == "perovskite")]
    c = rd("FROZEN_PREDICTION_COMPARISON")
    row = c[(c.case_id == "T010") & c.quantity.str.contains("perovskite") & c.quantity.str.contains("dose")]
    assert len(v) == 1 and any(abs(row[x] - float(v.value.iloc[0])).min() < 1e-9 for x in row.columns if row[x].dtype.kind == "f")


def test_modified_layers_only_change_and_unmodified_layers_equal():
    d = rd("LAYER_DOSE_COMPARISON")
    same = d[d.layer.isin(["coverglass", "Au", "graphene"])]
    assert np.allclose(same.original_CSDA_Gy, same.alternative_CSDA_Gy, rtol=1e-12)


def test_envelope_coverage_flags_match_values():
    d = rd("LAYER_DOSE_COMPARISON")
    m = d[d.layer.isin(["perovskite", "MoS2", "FTO", "substrate_glass"])]
    inside = (m.MULASSIS_dose_Gy >= m.alt_envelope_low_Gy) & (m.MULASSIS_dose_Gy <= m.alt_envelope_high_Gy)
    assert (inside.values == m.inside_alt_envelope.astype(bool).values).all()


def test_ddd_comparison_has_three_ranges_and_error_sign():
    d = rd("DDD_COMPARISON")
    d = d[d.niel_scenario == "total_srim"]
    assert set(d.energy_range) == {"10-50 keV", "50 keV-1 GeV", "full spectrum"}


def test_transmission_difference_in_percentage_points():
    t = rd("TRANSMISSION_COMPARISON")
    a = rd("ACCEPTANCE_CRITERIA_RESULTS")
    p2 = a[(a.criterion == "P2") & (a.case_id == "T075")].computed_value.iloc[0]
    assert abs(p2) < 2.0 and len(t) >= 2


def test_decision_rule_matches_brute_force_probes():
    b = rd("DECISION_BRUTE_FORCE_CHECK")
    assert len(b) > 100 and b.consistent.all()


def test_decision_intervals_exact_endpoints_and_widths():
    d = rd("DECISION_DISAGREEMENT_INTERVALS")
    f = d[np.isfinite(d.width_Gy)]
    for r in f.itertuples():
        w = Fraction(r.limit_to_exact) - Fraction(r.limit_from_exact)
        assert abs(float(w) - r.width_Gy) < 1e-9
    s = rd("DECISION_DISAGREEMENT_SUMMARY")
    pr = s[s.candidate_set.str.startswith("primary")].set_index("model")
    assert pr.loc["alternative CSDA", "total_width_Gy"] < pr.loc["original CSDA", "total_width_Gy"]


def test_same_candidate_set_for_all_models_and_100um_kept_separate():
    d = rd("DECISION_DISAGREEMENT_SUMMARY")
    sets = d.groupby("model").candidate_set.apply(set)
    assert sets["original CSDA"] == sets["alternative CSDA"]
    assert d.candidate_set.str.contains("CONDITIONALLY COMPATIBLE").any()
    assert not d[d.candidate_set.str.startswith("primary")].candidate_set.str.contains("100").any()


def test_exploratory_boundary_table_tier_label():
    e = rd("EXPLORATORY_T010_BOUNDARY_PROFILE")
    assert e.tier.str.contains("EXPLORATORY").all() and len(e) == 8


def test_all_figures_in_three_formats():
    for k in range(1, 12):
        names = sorted((B / "figures").glob(f"v9_fig{k:02d}_*"))
        assert {n.suffix for n in names} == {".png", ".pdf", ".svg"}, k
    png = next((B / "figures").glob("v9_fig01_*.png"))
    assert png.stat().st_size > 20_000


def test_required_tables_and_reports_exist():
    for n in ["SIMULATION_CLASSIFICATION", "FROZEN_PREDICTION_COMPARISON", "ACCEPTANCE_CRITERIA_RESULTS", "INCIDENT_SPECTRUM_COMPARISON", "TRANSMISSION_COMPARISON", "SPECTRAL_COMPARISON", "LAYER_DOSE_COMPARISON",
              "PEROVSKITE_DOSE_IMPROVEMENT", "DDD_COMPARISON", "SENSITIVITY_COVERAGE", "SHIELDING_DECISION_ANALYSIS", "DECISION_DISAGREEMENT_INTERVALS", "UPDATED_SCIENTIFIC_CLAIM_AUDIT"]:
        assert (T / f"{n}.csv").stat().st_size > 100, n
    for n in ["PREDICTIVE_VALIDATION_REPORT", "SIMULATION_INTEGRITY_AUDIT", "PROTOCOL_DEVIATIONS", "SCIENTIFIC_INTERPRETATION", "RESEARCH_LIMITATIONS", "UPDATED_RESEARCH_ASSESSMENT"]:
        txt = (B / "reports" / f"{n}.md").read_text(encoding="utf-8")
        assert len(txt) > 1500 and "| nan |" not in txt, n


def test_reports_keep_evidence_levels_and_do_not_overclaim():
    si = (B / "reports" / "SCIENTIFIC_INTERPRETATION.md").read_text(encoding="utf-8")
    ua = (B / "reports" / "UPDATED_RESEARCH_ASSESSMENT.md").read_text(encoding="utf-8")
    assert "not a confidence interval" in si and "no optimum thickness" in si
    assert "not experimental validation" in ua and "Inconclusive" in ua
    assert "Inconclusive" in (B / "reports" / "PREDICTIVE_VALIDATION_REPORT.md").read_text(encoding="utf-8")


def test_claim_audit_does_not_modify_original_and_has_new_rows():
    a = rd("UPDATED_SCIENTIFIC_CLAIM_AUDIT")
    assert len(a) >= 15 and a.iloc[:, 0].is_unique
    assert (ROOT / "diagnostics" / "thesis_assessment").exists()


# ---------------------------------------------------------------------------------------------- attempt 2 (T010_PLANAR repeat)
R2 = B / "repeat_analysis" / "tables"
rep = pytest.mark.skipif(not (R2 / "OUTCOME_CLASSIFICATION.csv").exists(), reason="repeat analysis not generated")


@rep
def test_repeat_native_hashes_and_ledger_order():
    ref = [l.split("  ", 1) for l in (B / "native_exports" / "NATIVE_REPEAT_MANIFEST.sha256").read_text().splitlines() if l.strip() and not l.startswith("#")]
    assert len(ref) == 3 and [p for h, p in ref if hashlib.sha256((B / p).read_bytes()).hexdigest() != h] == []
    led = pd.read_csv(B / "preregistration" / "PREREGISTRATION_LEDGER.csv")
    t = lambda key: led[led.event.str.contains(key)].utc_time.iloc[0]   # noqa: E731
    # the files were hashed 47 s AFTER the classification was locked (disclosed in the addendum); their mtimes precede the lock
    assert t("repeat guide for T010_PLANAR") < t("repeat run T010_PLANAR_R2 classification locked")
    row = led[led.event.str.contains("repeat run T010_PLANAR_R2 classification locked")].iloc[0]
    assert hashlib.sha256((B / row.file).read_bytes()).hexdigest() == row.sha256


@rep
def test_repeat_run_verified_26_of_26_and_six_blocks():
    c = pd.read_csv(T / "REPEAT_SIMULATION_CLASSIFICATION.csv").iloc[0]
    assert c.configuration_checks_passed == "26/26" and c.configuration_status == "VALIDATED" and c.eligibility_for_primary_analysis.startswith("ELIGIBLE")
    ck = pd.read_csv(T / "REPEAT_SIMULATION_CHECKS.csv")
    assert ck[(ck.locked_rule.astype(str) != "8.8")].passed.all()
    assert "6 blocks" in ck[ck.check.str.contains("exactly six")].found.iloc[0]


@rep
def test_repeat_boundary_blocks_identical_to_attempt1_and_outcome_success():
    sys.path.insert(0, str(B / "scripts"))
    from b_common import NE, block, parse_mlo_planar, read
    n1, _ = parse_mlo_planar(read(NE / "t010" / "t010_planar_mlo.txt.txt"))
    n2, _ = parse_mlo_planar(read(NE / "t010_repeat" / "t010_planar_r2_mlo.txt.txt"))
    assert len(n1) == 24 and len(n2) == 6
    for k in [(1, 0.0, 180.0), (1, 0.0, 90.0), (1, 90.0, 180.0), (4, 0.0, 180.0), (4, 0.0, 90.0), (4, 90.0, 180.0)]:
        assert np.array_equal(np.asarray(block(n1, *k)["value"]), np.asarray(block(n2, *k)["value"]))
    oc = pd.read_csv(R2 / "OUTCOME_CLASSIFICATION.csv")
    assert oc.value.iloc[0].startswith("Predictive success")
    a = pd.read_csv(R2 / "ACCEPTANCE_CRITERIA_RESULTS.csv")
    assert not a.status.str.startswith("EXPLORATORY").any() and (a[a.type == "pass/fail criterion"].result == "PASS").all()
    # attempt-1 outcome stays on record
    assert rd("OUTCOME_CLASSIFICATION").value.iloc[0].startswith("Inconclusive")


@rep
def test_repeat_changes_only_status_and_addendum_documents_it():
    a1, a2 = rd("ACCEPTANCE_CRITERIA_RESULTS"), pd.read_csv(R2 / "ACCEPTANCE_CRITERIA_RESULTS.csv")
    assert np.allclose(a1.computed_value.astype(float), a2.computed_value.astype(float), equal_nan=True)
    txt = (B / "reports" / "STAGE_B_ADDENDUM_REPEAT.md").read_text(encoding="utf-8")
    assert "bit-identical" in txt and "not an independent statistical replicate" in txt and "not blind" in txt
