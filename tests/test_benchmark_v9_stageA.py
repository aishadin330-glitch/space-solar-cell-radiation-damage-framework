"""Stage A of the predictive benchmark (diagnostics/benchmark_v9_predictive): freeze, criteria, frozen predictions, guides."""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "diagnostics" / "benchmark_v9_predictive"
pytestmark = pytest.mark.skipif(not (B / "frozen_predictions" / "PREDICTION_SUMMARY.csv").exists(), reason="stage A not generated")
LAYERS = ["coverglass", "Au", "graphene", "perovskite", "MoS2", "FTO", "substrate_glass"]


def test_freeze_and_prediction_manifests_verify():
    r = subprocess.run([sys.executable, "-I", str(B / "scripts" / "s03_verify_freeze.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_frozen_predictions_reproduce_from_the_frozen_models():
    r = subprocess.run([sys.executable, "-I", str(B / "scripts" / "s03_verify_freeze.py"), "--reproduce"], capture_output=True, text=True)
    assert r.returncode == 0 and "max relative difference 0.00e+00" in r.stdout, r.stdout


def test_criteria_locked_before_predictions_in_the_ledger():
    led = pd.read_csv(B / "preregistration" / "PREREGISTRATION_LEDGER.csv")
    t = lambda key: led[led.event.str.contains(key)].utc_time.iloc[0]   # noqa: E731
    assert t("model freeze") <= t("ACCEPTANCE_CRITERIA") < t("frozen predictions")


def test_every_prediction_file_has_complete_content():
    for case in ("t010", "t075"):
        for tag in ("baseline", "alternative"):
            d = pd.read_csv(B / "frozen_predictions" / f"{case}_{tag}_predictions.csv")
            nom = d[d.kind == "nominal"]
            assert len(nom[nom.quantity == "per-bin fluence at Boundary 4"]) == 100
            assert set(nom[nom.quantity == "absorbed dose, total local deposition"].layer_or_range) == set(LAYERS)
            assert nom[nom.quantity == "forward-planar NIEL-weighted DDD"].layer_or_range.str.contains("10-50 keV").any()
            assert d.value.notna().all() and d.freeze_manifest_sha256.nunique() == 1
            assert (d.thickness_um == (10.0 if case == "t010" else 75.0)).all()
    s = pd.read_csv(B / "frozen_predictions" / "PREDICTION_SUMMARY.csv")
    for q in ("perovskite absorbed dose",):
        r = s[s.quantity == q].set_index("case_id")
        assert (r.alternative_envelope_low < r.alternative_CSDA).all() and (r.alternative_CSDA < r.alternative_envelope_high).all()
        assert (r.alternative_CSDA > r.original_CSDA).all()


def test_models_give_identical_boundary4_spectra():
    for case in ("t010", "t075"):
        a = pd.read_csv(B / "frozen_predictions" / f"{case}_baseline_predictions.csv")
        b = pd.read_csv(B / "frozen_predictions" / f"{case}_alternative_predictions.csv")
        f = lambda d: d[(d.kind == "nominal") & (d.quantity == "per-bin fluence at Boundary 4")].sort_values("bin_index").value.to_numpy()   # noqa: E731
        assert np.array_equal(f(a), f(b))


def test_expected_macros_differ_from_the_reference_in_exactly_two_lines():
    ne = ROOT / "diagnostics" / "benchmark_v7" / "native_exports" / "t025"
    for case, t in (("t010", "1.000E+01"), ("t075", "7.500E+01")):
        for kind in ("planar", "dose"):
            ref = (ne / f"t025_{kind}_macro.txt").read_bytes().decode().split("\n")
            new = (B / "mulassis_guides" / "expected_macros" / f"{case}_{kind}_macro_EXPECTED.txt").read_bytes().decode().split("\n")
            assert len(ref) == len(new) and sum(a != b for a, b in zip(ref, new)) == 2
            assert any(t + " um" in l for l in new)


def test_geometry_rule_total_thickness_and_incident_position():
    g = pd.read_csv(B / "mulassis_guides" / "EXPECTED_GEOMETRY.csv")
    for case, tot, z in (("T010", 11.435, -0.0057), ("T075", 76.435, -0.0382)):
        d = g[g.case == case]
        assert abs(d.total_thickness_um.iloc[0] - tot) < 1e-9 and abs(round(d.incident_position_mm.iloc[0], 4) - z) < 1e-9
        assert abs(d.start_um.iloc[0] + tot / 2) < 1e-9
    guide = (B / "mulassis_guides" / "T010_PLANAR_GUIDE.md").read_text(encoding="utf-8")
    assert "-0.0057" in guide and "1 000 000" in guide and "QBBC" in guide and "Boundaries 1 and 4" in guide.replace("boundaries **1 and 4**", "Boundaries 1 and 4")


@pytest.mark.skipif((B / "native_exports" / "NATIVE_INPUT_MANIFEST.sha256").exists(), reason="Stage A-time guard; superseded once Stage B hashed the supplied runs (checked in test_benchmark_v9_stageB.py)")
def test_no_mulassis_results_exist_for_the_new_cases_yet():
    for case in ("t010", "t075"):
        assert not list((B / "native_exports" / case).glob("*"))


def test_thicknesses_are_unseen_in_the_repository():
    hits = []
    for p in (ROOT / "diagnostics").rglob("*"):
        if p.is_file() and p.suffix in (".txt", ".csv", ".md", ".py", ".json", ".yaml") and "benchmark_v9_predictive" not in p.parts and "validation_backups" not in p.parts and "thesis_assessment" not in p.parts:
            if p.name.lower().startswith(("t010", "t075")):
                hits.append(p)
    assert not hits
