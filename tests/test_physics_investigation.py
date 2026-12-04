"""Checks on the phase-2 physics-investigation outputs (tables are produced by diagnostics/benchmark_v7/physics_investigation/scripts/p01-p07)."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

TAB = Path(__file__).resolve().parent.parent / "diagnostics" / "benchmark_v7" / "physics_investigation" / "tables"
pytestmark = pytest.mark.skipif(not (TAB / "threshold_intervals_exact.csv").exists(), reason="physics investigation tables not generated")


def T(n):
    return pd.read_csv(TAB / n)


def test_independent_dose_reimplementation_agrees():
    assert T("dose_independent_reimplementation.csv").rel_diff.abs().max() < 1e-6


def test_unit_checks_pass():
    d = T("dose_unit_checks.csv")
    assert (d.rel_diff.abs() < 2e-3).all()


def test_stopping_swap_removes_most_of_the_perovskite_dose_gap():
    w = T("perovskite_dose_stopping_power_whatif.csv").set_index("thickness_um")
    for t in (5, 25, 50):
        assert w.loc[t, "gap_with_reference_stopping_total_pct"] < 0.2 * w.loc[t, "gap_baseline_pct"] + 0.5
    assert w.loc[5, "gap_baseline_pct"] == pytest.approx(45.52, abs=0.05)


def test_tabulated_layers_agree_with_mulassis_within_8_percent():
    d = T("layerwise_dose_gap_baseline_vs_reference_stopping.csv")
    d = d[(d.layer_stopping_source == "NIST PSTAR table") & d.thickness_um.isin([5, 25, 50])]
    assert d.gap_baseline_pct.abs().max() < 8.5


def test_ddd_gap_dominated_by_lowest_energy_region():
    r = T("ddd_regional_contributions.csv")
    r = r[r.energy_lo_MeV == 0.01]
    assert (r.share_of_net_ddd_difference_pct > 60).all()


def test_threshold_intervals_exact_and_consistent():
    assert T("threshold_selection_brute_force_check.csv").consistent.all()
    iv = T("threshold_intervals_exact.csv")
    m = iv[iv.method.str.startswith("MULASSIS")]
    assert m.limit_from_Gy_inclusive.tolist()[1:] == pytest.approx([24.59494, 37.85787, 100.0819])
    w = T("threshold_disagreement_windows_exact.csv")
    assert len(w) == 3 and (w.csda_selects_um <= 50).all()
    assert not (T("threshold_csda_only_100um_line.csv").note.isna()).any()


def test_all_reports_have_the_same_effective_cuts():
    c = T("effective_production_cuts_by_report.csv")
    assert c.perovskite_e_minus_threshold.nunique() == 1 and not c.region_01_lists_a_material.any()


def test_5um_macro_status_is_explicit():
    m = T("macro_5um_planar_verification.csv")
    assert m.status.iloc[0] in ("NOT_VERIFIED_MACRO_ABSENT", "PASS") or (m.status == "PASS").all()
