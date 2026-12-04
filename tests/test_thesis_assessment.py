"""Checks on the thesis-assessment deliverables (diagnostics/thesis_assessment)."""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
TA = ROOT / "diagnostics" / "thesis_assessment"
pytestmark = pytest.mark.skipif(not (TA / "CONSOLIDATED_RESULTS.csv").exists(), reason="thesis assessment not generated")
DELIVERABLES = ["FINAL_RESEARCH_ASSESSMENT.md", "THESIS_CHAPTER_OUTLINE.md", "CONSOLIDATED_RESULTS.csv", "SCIENTIFIC_CLAIM_AUDIT.csv", "EQUATION_AND_UNIT_AUDIT.md", "FIGURE_AND_TABLE_INDEX.md", "VERIFIED_REFERENCES.md", "RESEARCH_LIMITATIONS.md", "INDEPENDENT_VALIDATION_PROTOCOL.md"]


def test_all_deliverables_exist_and_are_nonempty():
    for f in DELIVERABLES:
        assert (TA / f).stat().st_size > 1000, f


def test_source_crosschecks_all_pass():
    x = pd.read_csv(TA / "tables" / "source_crosscheck.csv")
    assert len(x) >= 70 and x.passed.all() and x.rel_diff.abs().max() < 1e-9


def test_claim_audit_machine_checks_pass_and_classes_are_valid():
    a = pd.read_csv(TA / "SCIENTIFIC_CLAIM_AUDIT.csv")
    assert set(a.classification) <= {"CONFIRMED_COMPUTATIONALLY", "SUPPORTED_BY_EXISTING_BENCHMARK", "SUPPORTED_BY_INDEPENDENT_REFERENCE_DATA", "PLAUSIBLE_UNCONFIRMED", "UNRESOLVED"}
    assert (a.machine_check_passed.dropna().astype(bool)).all()
    assert a.machine_check_passed.notna().sum() >= 35


def test_consolidated_results_keep_the_100um_dose_separate():
    c = pd.read_csv(TA / "CONSOLIDATED_RESULTS.csv")
    d = c[(c.quantity == "absorbed dose, layer") & (c.thickness_um == 100)]
    assert (d.comparison_set == "sensitivity_100um_dose_CONDITIONALLY_COMPATIBLE").all()
    assert not (c[(c.thickness_um.isin([5, 25, 50]))].comparison_set == "sensitivity_100um_dose_CONDITIONALLY_COMPATIBLE").any()
    assert c.value.notna().all()


def test_headline_numbers():
    w = pd.read_csv(TA / "tables" / "decision_width_verification.csv")
    assert round(w.iloc[0].total_width_Gy, 2) == 39.19 and round(w.iloc[1].total_width_Gy, 2) == 4.35
    i = pd.read_csv(TA / "tables" / "model_improvement.csv").set_index("thickness_um")
    assert np.allclose(i.relative_improvement_pct_of_original_error.round(0).to_numpy(), [88, 90, 98, 76])


def test_radiation_lengths_verified_against_pdg():
    import json
    p = json.load(open(TA / "references" / "pdg_values.json"))
    assert (p["SiO2 (fused quartz)"]["radiation_length_g_cm2"], p["Au"]["radiation_length_g_cm2"], p["C (graphite)"]["radiation_length_g_cm2"]) == ("27.05", "6.46", "42.70")


def test_preservation_manifest_still_verifies():
    r = subprocess.run([sys.executable, "-I", str(ROOT / "diagnostics" / "benchmark_v8" / "scripts" / "v8_07_manifest.py"), "--verify"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
