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


# ------------------------------------------------------------------------------------------------------ recovered files (5, 25, 50 um) and provenance
import hashlib  # noqa: E402

BM = ROOT / "diagnostics" / "benchmark_v7"
NE_ALL = BM / "native_exports"
EXTRACTED = BM / "validation_results" / "processed_data" / "extracted_zips"
TABLES = BM / "validation_results" / "tables"
FOLDER = {5: "t05", 25: "t025", 50: "t050"}
RECOVERED = {5: ("15:44:51", 6.435, 5.821309e9), 25: ("15:31:40", 26.435, 3.332913e9), 50: ("15:09:48", 51.435, 2.500941e9)}
need_recovered = pytest.mark.skipif(not (NE_ALL / "t05" / "t005_planar_mlo.txt.txt").exists(), reason="recovered planar files not present")


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def test_restored_dose_files_identical_to_extracted_copies():
    pairs = [("t05/t005_dose_mlo.txt", "t005/t005_dose_mlo.txt"), ("t05/t005_dose_macro.txt", "t005/t005_dose_macro.txt"), ("t025/t025_dose_mlo.txt", "t025/t025_dose_mlo.txt"),
             ("t025/t025_dose_macro.txt", "t025/t025_dose_macro.txt"), ("t025/t025_planar_macro.txt", "t025/t025_planar_macro.txt")]
    if not all((NE_ALL / a).exists() for a, _ in pairs):
        pytest.skip("restored files not present")
    for a, b in pairs:
        assert _sha(NE_ALL / a) == _sha(EXTRACTED / b), a


@need_recovered
@pytest.mark.parametrize("t", [5, 25, 50])
def test_recovered_planar_mlo_has_six_complete_blocks_matching_mlr(t):
    import re
    sys.path.insert(0, str(ROOT))
    from src import ddd_compare as dc
    d = NE_ALL / FOLDER[t]
    mlo = (d / f"t{t:03d}_planar_mlo.txt.txt").read_text(encoding="utf-8")
    mlr = mn.parse_mlr((d / f"t{t:03d}_planar_mlr.txt.txt").read_text(encoding="utf-8"))
    b = dc.parse_mlo(mlo)
    groups = b.groupby(["bdy", "amn", "amx"])
    assert set(groups.groups) == {(bd, a0, a1) for bd in (1, 4) for a0, a1 in ((0.0, 90.0), (90.0, 180.0), (0.0, 180.0))}
    assert all(len(g) == 100 for _, g in groups) and set(b.kind) == {"planar"} and set(b.particle) == {"proton"}
    assert len(re.findall(r"(?m)^'\*',", mlo)) == 6 and mlo.count("'End of File'") == 1
    stamp, total_um, fluence = RECOVERED[t]
    assert mn.hhmmss(mlr["created"]) == stamp
    for tm in set(b.time):                                    # the 50 um blocks straddle a second boundary (15:09:47/48)
        h, m_, s_ = (int(x) for x in mn.hhmmss(tm).split(":"))
        h0, m0, s0 = (int(x) for x in stamp.split(":"))
        assert abs((h * 3600 + m_ * 60 + s_) - (h0 * 3600 + m0 * 60 + s0)) <= 1
    assert set(re.findall(r"^'(geant4-[^ ']+)", mlo, re.M)) == {"geant4-10-01-patch-03"} and set(re.findall(r"^'MULASSIS (tag [^']+)'", mlo, re.M)) == {"tag ml-v01-26"}
    fwd = b[(b.bdy == 4) & (b.amn == 0) & (b.amx == 90)].value.sum()
    assert fwd == pytest.approx(fluence, rel=1e-6)            # the user's preliminary value, recomputed from the file


@need_recovered
@pytest.mark.parametrize("t", [5, 25, 50])
def test_recovered_planar_report_configuration(t):
    r = mn.parse_mlr((NE_ALL / FOLDER[t] / f"t{t:03d}_planar_mlr.txt.txt").read_text(encoding="utf-8"))
    assert sum(g["thickness_um"] for g in r["geometry"]) == pytest.approx(RECOVERED[t][1]) and r["geometry"][0]["thickness_um"] == t
    assert r["scenario"] == "QBBC" and r["histories"] == 1e6 and r["fluence_cm2"] == pytest.approx(8.5289e9) and r["particle"] == "proton"
    assert {k: v[2] for k, v in r["regions"]["region_01"].items()} == {"gamma": 1.0, "electron": 1.0, "positron": 1.0} and r["default_cut"] == "10 nm"


@need_recovered
@pytest.mark.parametrize("t,stamp", [(5, "15:48:49"), (25, "15:34:44")])
def test_recovered_dose_report_agrees_with_dose_mlo(t, stamp):
    d = NE_ALL / FOLDER[t]
    r = mn.parse_mlr((d / f"t{t:03d}_dose_mlr.txt.txt").read_text(encoding="utf-8"))
    o = mn.parse_dose_mlo((d / f"t{t:03d}_dose_mlo.txt").read_text())
    assert mn.hhmmss(r["created"]) == mn.hhmmss(o["created"]) == stamp and len(r["dose_rows"]) == 7
    assert np.allclose(r["dose_rows"].dose_rad, o["rows"].dose_rad, rtol=1e-4) and np.allclose(r["dose_rows"].error_rad, o["rows"].error_rad, rtol=1e-3)


def test_provenance_labels():
    import run_validation as rv
    assert rv.provenance_of("diagnostics/benchmark_v7/native_exports/t05/t005_planar_mlo.txt.txt") == "RECOVERED_ORIGINAL_OUTPUT_TEXT"
    assert rv.provenance_of("diagnostics/benchmark_v7/native_exports/t025/t025_dose_mlr.txt.txt") == "RECOVERED_ORIGINAL_OUTPUT_TEXT"
    assert rv.provenance_of("diagnostics/benchmark_v7/native_exports/t05/t005_dose_mlo.txt") == "NATIVE_EXPORT_USER_SAVED"
    assert rv.provenance_of("diagnostics/benchmark_v7/native_exports/t050/t050_dose_mlr.txt") == "NATIVE_EXPORT_USER_SAVED"
    assert rv.provenance_of("diagnostics/benchmark_v7/validation_results/processed_data/provenance/pasted_100um_mulassis_text.txt") == "PASTED_SESSION_TEXT"
    assert len(rv.RECOVERED_FILES) == 8


@pytest.mark.skipif(not (TABLES / "simulation_classification.csv").exists(), reason="pipeline outputs not generated")
def test_configuration_status_is_separate_from_provenance_and_18_37_02_is_excluded():
    import pandas as pd
    c = pd.read_csv(TABLES / "simulation_classification.csv", dtype=str).fillna("").set_index("simulation")
    assert "configuration_status" in c and "provenance" in c and (c.independently_authenticated == "False").all()
    for sid in ("T005_planar", "T025_planar", "T050_planar"):
        assert c.loc[sid, "provenance"] == "RECOVERED_ORIGINAL_OUTPUT_TEXT" and c.loc[sid, "configuration_status"] in ("VALIDATED", "PROVISIONAL")
    assert c.loc["T005_planar", "created_stamp"] == "15:44:51" and "18:37:02" not in " ".join(c.created_stamp)      # the incomplete run is never used
    assert c.loc["T100_dose_105737", "configuration_status"] == "INCOMPATIBLE"                                    # 10 nm production cuts
    inv = pd.read_csv(TABLES / "simulation_inventory.csv", dtype=str).fillna("")
    assert (inv.status == "EXCLUDED_INCOMPLETE_RUN").sum() == 2
    planar = inv[inv.thickness_um.isin(["5", "25", "50"]) & inv.file_kind.isin(["mlo", "mlr"]) & (inv.simulation == "planar")]
    assert not (planar.status == "MISSING").any()


@pytest.mark.skipif(not (TABLES / "user_supplied_values_check.csv").exists(), reason="pipeline outputs not generated")
def test_preliminary_values_recomputed_from_files():
    import pandas as pd
    u = pd.read_csv(TABLES / "user_supplied_values_check.csv")
    m = u[u.quantity.str.startswith("'preliminary") | u.quantity.str.startswith("perovskite dose Gy")]
    m = m[m.thickness_um.isin([5, 25, 50]) & m.user_value.astype(str).str.match(r"^[0-9.eE+-]+$")]
    assert len(m) == 6 and m.status.str.startswith("MATCHES").all() and (m.rel_diff_traceable_vs_user.abs() < 1e-6).all()


@pytest.mark.skipif(not (TABLES / "decision_agreement_ranges.csv").exists(), reason="pipeline outputs not generated")
def test_hypothetical_limit_ranges_and_75_gy_example():
    import pandas as pd
    r = pd.read_csv(TABLES / "decision_agreement_ranges.csv")
    p = r[r.tested_set.str.contains(r"\{5, 25, 50\} um")]
    at = lambda L: p[(p.limit_from_Gy_inclusive <= L) & (L < p.limit_to_Gy_exclusive)].iloc[0]   # noqa: E731
    assert at(75).csda_selects_um == 5 and at(75).mulassis_selects_um == 25 and not at(75).agree
    assert at(30).agree and at(30).csda_selects_um == 50 and at(150).agree and at(150).csda_selects_um == 5
    dis = p[~p.agree]
    assert len(dis) == 3 and dis.limit_from_Gy_inclusive.is_monotonic_increasing
