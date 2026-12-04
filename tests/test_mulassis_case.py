"""The MULASSIS case package: complete, hash-verified, fails loudly instead of writing an 'UNAVAILABLE' package, and matches a fresh model run."""
import json
from pathlib import Path

import pandas as pd
import pytest

from src import config, materials, mulassis_case, transport
from src.run_pipeline import _sha, run, set_path

ROOT = Path(__file__).resolve().parent.parent
CFG = ROOT / "paper_stack.yaml"


@pytest.fixture(scope="module")
def pkg(tmp_path_factory):
    out = tmp_path_factory.mktemp("case") / "t100"
    m = mulassis_case.build(CFG, "coverglass", 100, "MULASSIS-ISS-T100-TEST", out)
    return out, m


def test_package_has_every_file_and_the_spec_states_the_whole_case(pkg):
    out, m = pkg
    for f in ("CASE_SPEC.md", "MANIFEST.json", "incident_proton_spectrum.csv", "builtin_shielded_spectrum_at_entrance.csv", "builtin_reference_values.csv",
              "header_shielded_proton.txt", "header_dose_by_layer.txt"):
        assert (out / f).exists(), f
    spec = (out / "CASE_SPEC.md").read_text(encoding="utf-8")
    cfg = config.load(CFG)
    names = [L["name"] for L in cfg["cell"]["layers"]]
    assert [spec.index(f"| {n} |") for n in names] == sorted(spec.index(f"| {n} |") for n in names)             # stack listed in order
    for needle in ("front face of layer 1", "boundary 4", "entrance of `perovskite`", "mission-total", "cm-2 MeV-1", "omni_to_planar_factor", "normal_planar",
                   "0.01", "1000", "SYNTHETIC", "illustrative", "mono-directional normal-incidence", _sha(cfg["mission"]["spectra"][0]["file"])):
        assert needle in spec, needle
    assert "UNAVAILABLE" not in "".join(p.read_text(encoding="utf-8") for p in out.glob("*") if p.suffix in (".md", ".csv", ".txt"))


def test_headers_are_exactly_what_the_importer_expects(pkg):
    out, m = pkg
    cfg = config.load(CFG)
    set_path(cfg, "cell.layers.coverglass.thickness_um", 100.0)
    want = transport.import_header(cfg, "proton", "MULASSIS-ISS-T100-TEST", m["case"]["incident_spectrum_sha256_16"])
    assert (out / "header_shielded_proton.txt").read_text(encoding="utf-8") == want
    assert m["case"]["stack"] == transport.stack_string(cfg["cell"]["layers"]) and m["case"]["scoring_boundary"] == 4


def test_stopping_power_sources_and_active_layer_reference_values(pkg):
    out, m = pkg
    ref = pd.read_csv(out / "builtin_reference_values.csv")
    assert not ref.value.astype(str).str.contains("UNAVAILABLE").any()
    assert m["stopping_power_sources"]["Au"] == "NIST PSTAR table" and m["stopping_power_sources"]["coverglass"] == "NIST PSTAR table"
    b = m["builtin_reference"]
    assert b["shielded_fluence_cm2"] > 0 and b["eol_power_W"] > 0 and b["dd_MeV_g"] > 0
    assert m["stopping_power_sources"]["perovskite"].startswith("Bethe")
    assert b["total_dose_active_Gy"] > 0
    assert b["electronic_dose_active_Gy"] == pytest.approx(b["total_dose_active_Gy"], rel=1e-12)
    assert (ref.quantity.str.contains("electronic-stopping share")).any()


def test_incident_fluence_and_shielded_spectrum_are_consistent(pkg):
    out, m = pkg
    inc = pd.read_csv(out / "incident_proton_spectrum.csv")
    sh = pd.read_csv(out / "builtin_shielded_spectrum_at_entrance.csv")
    assert inc.fluence_cm2.sum() == pytest.approx(m["case"]["incident_total_fluence_cm2"], rel=1e-12)
    assert sh.fluence_cm2.sum() == pytest.approx(m["builtin_reference"]["shielded_fluence_cm2"], rel=1e-12)
    assert sh.fluence_cm2.sum() < inc.fluence_cm2.sum()


def test_manifest_hashes_are_complete_and_detect_a_change(pkg, tmp_path):
    out, m = pkg
    assert mulassis_case.verify_manifest(out) == []
    assert {"config", "spectrum_proton", "degradation", "pstar_Au", "pstar_SiO2", "pstar_graphene"} <= set(m["inputs"])
    assert all(len(v["sha256"]) == 64 for v in m["inputs"].values()) and "incident_proton_spectrum.csv" in m["package_files"]
    copy = tmp_path / "copy"
    copy.mkdir()
    for p in out.glob("*"):
        if p.is_file():
            (copy / p.name).write_bytes(p.read_bytes())
    (copy / "builtin_run").mkdir()
    for p in (out / "builtin_run").glob("*"):
        if p.is_file() and p.suffix in (".csv", ".yaml"):
            (copy / "builtin_run" / p.name).write_bytes(p.read_bytes())
    assert mulassis_case.verify_manifest(copy) == []
    (copy / "incident_proton_spectrum.csv").write_text("tampered\n")
    assert mulassis_case.verify_manifest(copy) == ["incident_proton_spectrum.csv"]


def test_reference_values_match_a_fresh_run_of_the_same_configuration(pkg, tmp_path):
    out, m = pkg
    cfg = config.load(CFG)
    set_path(cfg, "cell.layers.coverglass.thickness_um", 100.0)
    fresh = run(cfg, tmp_path / "fresh")
    assert fresh["eol_power_W"] == pytest.approx(m["builtin_reference"]["eol_power_W"], rel=1e-9)
    assert fresh["dd_MeV_g"] == pytest.approx(m["builtin_reference"]["dd_MeV_g"], rel=1e-9)
    assert fresh["tid_active_Gy"] == pytest.approx(m["builtin_reference"]["total_dose_active_Gy"], rel=1e-9)


def test_an_existing_non_empty_output_directory_is_refused(pkg):
    out, _ = pkg
    with pytest.raises(FileExistsError):
        mulassis_case.build(CFG, "coverglass", 100, "X", out)


def test_a_missing_stopping_power_fails_loudly_and_leaves_no_package(tmp_path, monkeypatch):
    monkeypatch.setattr(materials, "_TABULATED", {k: v for k, v in materials._TABULATED.items() if k != "Au"})
    monkeypatch.setattr(materials, "_cache", {})
    out = tmp_path / "bad"
    with pytest.raises(materials.StoppingModelError):
        mulassis_case.build(CFG, "coverglass", 100, "X", out)
    assert not out.exists()


def test_verification_against_a_benchmark_folder_flags_a_stale_value(pkg, tmp_path):
    out, m = pkg
    d = tmp_path / "bench"
    (d / "csda_t100").mkdir(parents=True)
    b = m["builtin_reference"]
    pd.DataFrame({"thickness_um": [100.0], "csda_power_W": [b["eol_power_W"]], "csda_dd_MeV_g": [b["dd_MeV_g"]]}).to_csv(d / "benchmark.csv", index=False)
    pd.DataFrame({"shielded_fluence_cm2": [b["shielded_fluence_cm2"]]}).to_csv(d / "csda_t100" / "damage.csv", index=False)
    assert mulassis_case.verify_against_benchmark(b, d, 100, out)["all_ok"]
    pd.DataFrame({"thickness_um": [100.0], "csda_power_W": [b["eol_power_W"] * 1.001], "csda_dd_MeV_g": [b["dd_MeV_g"]]}).to_csv(d / "benchmark.csv", index=False)
    v = mulassis_case.verify_against_benchmark(b, d, 100, out)
    assert not v["all_ok"] and [c["quantity"] for c in v["checks"] if not c["ok"]] == ["eol_power_W"]
