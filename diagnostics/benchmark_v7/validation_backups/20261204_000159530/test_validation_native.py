"""Tests of the benchmark-v7 validation workflow: parsers of the native MULASSIS files (real files in diagnostics/benchmark_v7/native_exports) and the spectral helpers."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "diagnostics" / "benchmark_v7" / "validation_results" / "scripts"
NE = ROOT / "diagnostics" / "benchmark_v7" / "native_exports" / "t050"
sys.path.insert(0, str(SCRIPTS))
import mulassis_native as mn  # noqa: E402

need_native = pytest.mark.skipif(not (NE / "t050_dose_mlr.txt").exists(), reason="native 50 um export not present")


@need_native
def test_dose_mlo_values_and_unit_conversion():
    d = mn.parse_dose_mlo((NE / "t050_dose_mlo.txt").read_text())
    assert d["ended"] and len(d["rows"]) == 7 and mn.hhmmss(d["created"]) == "15:23:31"
    assert d["geant4"].startswith("geant4-10-01-patch-03") and d["tag"] == "tag ml-v01-26"
    p = d["rows"].iloc[3]
    assert p.dose_rad == pytest.approx(2459.494) and p.error_rad == pytest.approx(6.126591)
    assert p.dose_rad * mn.RAD_TO_GY == pytest.approx(24.59494)          # the user-quoted Gy value


@need_native
def test_report_geometry_cuts_and_dose_table():
    r = mn.parse_mlr((NE / "t050_dose_mlr.txt").read_text(encoding="latin-1"))
    assert [g["thickness_um"] for g in r["geometry"]][:2] == [50.0, 0.08] and sum(g["thickness_um"] for g in r["geometry"]) == pytest.approx(51.435)
    assert r["histories"] == 1e6 and r["fluence_cm2"] == pytest.approx(8.5289e9) and r["scenario"] == "QBBC"
    assert r["regions"]["region_01"]["electron"][2] == pytest.approx(1.0)          # um
    assert r["regions"]["layer region_01 4"]["electron"][2] == pytest.approx(0.01)  # the 10 nm sub-regions
    assert r["world_energy_cuts"]["Silicon_dioxide"]["e-_keV"] == pytest.approx(120.07)
    assert len(r["dose_rows"]) == 7 and r["dose_rows"].dose_rad.iloc[3] == pytest.approx(2459.5, rel=1e-4)


@need_native
def test_macro_settings():
    m = mn.parse_macro((NE / "t050_dose_macro.txt").read_text())
    assert m["total_thickness_um"] == pytest.approx(51.435) and m["histories"] == 1_000_000 and m["scenario"] == "QBBC"
    assert m["region_cuts_um"]["region_01"] == {"default": 0.01, "gamma": 1.0, "e-": 1.0, "e+": 1.0}
    assert m["dose_unit"] == "rad" and m["dose_layers"] == list(range(1, 8))


def test_unit_helpers_and_empty_input():
    assert mn.to_um(80, "nm") == pytest.approx(0.08) and mn.to_um(10, "Ang") == pytest.approx(1e-3)
    assert len(mn.parse_dose_mlo("")["rows"]) == 0 and "histories" not in mn.parse_macro("")
    assert mn.parse_mlr("")["histories"] is None


def test_rebin_conserves_total_and_metrics_zero_handling():
    import run_validation as rv
    f = np.arange(1.0, 101.0)
    assert rv.rebin(f, 5).sum() == f.sum() and len(rv.rebin(f, 5)) == 20
    edges = np.geomspace(0.01, 1000, 101)
    c = f.copy()
    c[3] = 0.0                                   # CSDA zero bin, MULASSIS non-zero: must be counted, not divided
    m = f.copy()
    m[7] = 0.0                                   # MULASSIS zero bin, CSDA non-zero: -100 %
    sm = rv.spectral_metrics(c, m, np.sqrt(m) , np.sqrt(edges[:-1] * edges[1:]), edges)
    r1 = sm[(sm.analysis == "rebinned") & (sm.rebin_factor == 1)].iloc[0]
    assert r1.bins_csda_zero_mc_nonzero == 1 and r1.bins_mc_zero_csda_nonzero == 1 and r1.bins_used_for_relative == 99
    assert r1.max_abs_rel_err == pytest.approx(1.0) and r1.total_mc_cm2 == pytest.approx(m.sum())


def test_pasted_50um_planar_text_matches_user_value_and_config():
    f = SCRIPTS.parent / "processed_data" / "provenance" / "pasted_50um_planar_text.txt"
    if not f.exists():
        pytest.skip("pasted 50 um text not present")
    sys.path.insert(0, str(ROOT))
    from src import ddd_compare as dc
    t = f.read_text(encoding="utf-8")
    b = dc.parse_mlo(t)
    fwd = b[(b.bdy == 4) & (b.amn == 0) & (b.amx == 90)]
    assert len(fwd) == 100 and fwd.value.sum() == pytest.approx(2.500941151e9)          # equals the user's 'preliminary' 2.500941e9
    r = mn.parse_mlr(t)
    assert r["histories"] == 1e6 and r["regions"]["region_01"]["gamma"][2] == pytest.approx(1.0) and sum(g["thickness_um"] for g in r["geometry"]) == pytest.approx(51.435)

def test_native_selection_skips_empty_and_rejects_conflicts(monkeypatch):
    import run_validation as rv
    def record(path, data):
        return dict(path=path, size=len(data), zip=None, data=data)
    empty, a, b = record("empty", b""), record("a", b"abc"), record("b", b"xyz")
    monkeypatch.setattr(rv, "read_record", lambda r, binary: r["data"])
    assert list(rv.native_part([empty, a])) == [a]
    with pytest.raises(ValueError, match="Conflicting native"):
        rv.native_part([a, b])
    assert rv.norm("t05_planar.mlo") == "t005_planar_mlo.txt"


def test_native_planar_precedence_and_run_pairing(tmp_path, monkeypatch):
    import run_validation as rv
    text = rv.PASTE50.read_text(encoding="utf-8")
    report_text = mn.split_reports(text)[0]
    native = tmp_path / "t050_planar.mlo"
    native.write_text(text.split(report_text)[0], encoding="utf-8")
    monkeypatch.setattr(rv, "NE", tmp_path)
    selected = rv.build_sims(rv.native_index())["T050_planar"]
    assert selected["sources"]["mlo"] == str(native)
    assert selected["sources"]["mlr"] == rv.rel(rv.PASTE50)
    assert not selected["native"]
    (tmp_path / "t050_planar.mlr").write_text(report_text, encoding="utf-8")
    selected = rv.build_sims(rv.native_index())["T050_planar"]
    assert selected["native"]
    assert len(selected["blocks"]) == 600
    with pytest.raises(ValueError, match="timestamps disagree"):
        rv.planar_blocks(text, {"created": "Thu Dec  3 17:09:48 2026"})

