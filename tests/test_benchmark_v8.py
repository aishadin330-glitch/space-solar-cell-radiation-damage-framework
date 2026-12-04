"""Checks on the benchmark_v8 outputs (scripts diagnostics/benchmark_v8/scripts/v8_00 ... v8_08)."""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
V8 = ROOT / "diagnostics" / "benchmark_v8"
TAB = V8 / "tables"
pytestmark = pytest.mark.skipif(not (TAB / "v8_threshold_intervals_exact.csv").exists(), reason="benchmark_v8 tables not generated")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(V8 / "model"))


def T(n):
    return pd.read_csv(TAB / n)


def test_alt_config_validates_and_changes_only_three_layers():
    from src import config
    p = V8 / "configs" / "alt_bragg_pstar.yaml"
    cfg = config.validate(yaml.safe_load(p.read_text(encoding="utf-8")), p.parent, require_damage=False)
    assert [bool(L.get("stopping_file")) for L in cfg["cell"]["layers"]] == [False, False, False, True, True, True, False]
    b = V8 / "configs" / "baseline_original.yaml"
    cb = config.validate(yaml.safe_load(b.read_text(encoding="utf-8")), b.parent, require_damage=False)
    assert not any(L.get("stopping_file") for L in cb["cell"]["layers"])


def test_baseline_unchanged_and_matches_v7():
    v7 = pd.read_csv(ROOT / "diagnostics" / "benchmark_v7" / "validation_results" / "tables" / "perovskite_dose_vs_thickness.csv").set_index("thickness_um").csda_dose_Gy
    v8 = T("v8_perovskite_dose_comparison.csv").set_index("thickness_um").baseline_Gy
    assert np.allclose(v7.loc[[5, 25, 50, 100]], v8.loc[[5, 25, 50, 100]], rtol=1e-9)


def test_preservation_manifest_verifies():
    r = subprocess.run([sys.executable, "-I", str(V8 / "scripts" / "v8_07_manifest.py"), "--verify"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_alternative_model_leaves_boundary4_spectrum_identical():
    t = T("v8_transmission_effect_of_model_change.csv")
    a = t[t.model.isin(["alt_bragg_pstar", "alt_low", "alt_high", "alt_icru49_IS", "alt_icru49_all"])]
    assert a.identical_boundary4_spectrum.all() and (a.max_abs_per_bin_difference_cm2 == 0).all()


def test_alternative_dose_gap_small_and_inside_envelope():
    d = T("v8_perovskite_dose_comparison.csv").set_index("thickness_um")
    assert (d.loc[[5, 25, 50], "gap_alt_bragg_pstar_pct"].abs() < 5).all()
    assert d.mulassis_inside_alt_envelope.all()
    assert (d.gap_baseline_pct.loc[[5, 25, 50]] > 10).all()


def test_icru49_and_zbl_inputs_validated_against_pstar():
    v = T("stopping_icru49_zbl_vs_pstar_elements.csv")
    assert v[v.element != "C"].icru49_electronic_vs_pstar_max_abs.max() < 0.10
    assert v.zbl_nuclear_vs_pstar_nuclear_max_abs.max() < 0.16
    assert T("v8_niel_numeric_nuclear_stopping_check.csv").numeric_over_formula_minus1.abs().max() < 0.07


def test_zbl_niel_reproduces_sr_niel_table_including_below_50_keV():
    s = T("v8_niel_zbl_vs_table_band_summary.csv")
    assert s.ratio_min.min() > 0.97 and s.ratio_max.max() < 1.05
    assert (s.table_over_Sn_max < 1).all()                       # NIEL below the total nuclear stopping power


def test_ddd_ranges_add_up():
    d = T("v8_ddd_low_energy_niel_options.csv")
    d = d[d.low_energy_niel.str.startswith("original")]
    assert np.allclose(d.ddd_10_50keV_csda + d.ddd_50keV_1GeV_csda, d.ddd_full_csda, rtol=1e-12)
    assert np.allclose(d.ddd_10_50keV_mulassis + d.ddd_50keV_1GeV_mulassis, d.ddd_full_mulassis, rtol=1e-12)


def test_threshold_exact_and_widths_shrink():
    assert T("v8_threshold_brute_force_check.csv").consistent.all()
    s = T("v8_threshold_disagreement_summary.csv")
    p = s[s.candidate_set.str.startswith("primary") & (s.model_B == "MULASSIS")].set_index("model_A")
    assert p.loc["alternative CSDA (Bragg PSTAR)", "total_width_Gy"] < 0.2 * p.loc["original CSDA", "total_width_Gy"]
    assert (p.n_disagreement_windows == 3).all()
    iv = T("v8_threshold_intervals_exact.csv")
    m = iv[iv.candidate_set.str.startswith("primary") & (iv.model == "MULASSIS")]
    assert m.limit_from_Gy_inclusive.tolist()[1:] == pytest.approx([24.59494, 37.85787, 100.0819])


def test_100um_is_only_in_the_labelled_sensitivity_set():
    iv = T("v8_threshold_intervals_exact.csv")
    prim = iv[iv.candidate_set.str.startswith("primary")]
    assert set(prim.selected_thickness_um.dropna()) <= {5.0, 25.0, 50.0}
    assert (iv[iv.candidate_set.str.startswith("sens")].selected_thickness_um == 100).any()
