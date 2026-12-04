"""MULASSIS import validation. The import files here are built from this project's own built-in
transport to test plumbing and rejection rules only: they are NOT MULASSIS results."""
from pathlib import Path

import pandas as pd
import pytest
import yaml

from src import benchmark, config, transport
from src.run_pipeline import _sha, run

ROOT = Path(__file__).resolve().parent.parent


def _hdr(cfg, sha, rid, **over):
    lines = transport.import_header(cfg, "proton", rid, sha, "1e6", "plumbing-test").splitlines()
    d = dict(line[2:].split(": ", 1) for line in lines)
    d.update(over)
    return "".join(f"# {k}: {v}\n" for k, v in d.items() if v is not None)


def _make(tmp, shielded_over=None, dose_over=None, dose_run_id="R1"):
    """Build an import-mode config whose files were exported from the built-in model (plumbing only)."""
    cfg = config.load(ROOT / "mission.yaml")
    run(cfg, tmp / "csda")
    s = pd.read_csv(tmp / "csda" / "spectra_proton.csv")
    sha = _sha(cfg["mission"]["spectra"][0]["file"])
    sh = tmp / "shielded_proton.csv"
    sh.write_text(_hdr(cfg, sha, "R1", **{"relative_stat_uncertainty_fluence": "0.01", **(shielded_over or {})})
                  + "energy_MeV,diff_fluence_cm2_MeV\n"
                  + "".join(f"{e:.8e},{v:.8e}\n" for e, v in zip(s.energy_MeV, s.phi_shielded_active)))
    dose = tmp / "dose_by_layer.csv"
    keep = {"run_id": dose_run_id, "stack": None, "incident_spectrum_sha256_16": None}
    d = {k: v for k, v in dict(line[2:].split(": ", 1) for line in _hdr(cfg, sha, dose_run_id).splitlines()).items()
         if k in keep}
    d.update(dose_over or {})
    dose.write_text("".join(f"# {k}: {v}\n" for k, v in d.items() if v is not None)
                    + pd.read_csv(tmp / "csda" / "dose_by_layer.csv").to_csv(index=False))
    cfg["transport"]["mode"] = "import"
    cfg["transport"]["import"] = {"shielded_spectra": {"proton": str(sh)}, "dose_by_layer": str(dose)}
    return config.validate(cfg, "."), cfg


def _stack(cfg):
    return transport.stack_string(cfg["cell"]["layers"])


def test_valid_import_runs_and_records_provenance(tmp_path):
    cfg, _ = _make(tmp_path)
    run(cfg, tmp_path / "imp")
    d_ref, d = pd.read_csv(tmp_path / "csda" / "damage.csv"), pd.read_csv(tmp_path / "imp" / "damage.csv")
    assert d.shielded_fluence_cm2[0] == pytest.approx(d_ref.shielded_fluence_cm2[0], rel=0.02)   # plumbing only
    import h5py
    with h5py.File(tmp_path / "imp" / "results.h5") as h:
        assert h["proton"].attrs["import_software"] == "plumbing-test"
        assert h["proton"].attrs["import_run_id"] == "R1"


def _bad(tmp_path, match, **kw):
    cfg, _ = _make(tmp_path, **kw)
    with pytest.raises(transport.ImportMismatch, match=match):
        run(cfg, tmp_path / "bad")


@pytest.mark.parametrize("over,match", [
    ({"particle": "electron"}, "particle"),
    ({"scoring_layer": "substrate"}, "scored in"),
    ({"scoring_surface": "exit"}, "scored in"),
    ({"fluence_basis": "per_incident"}, "fluence_basis"),
    ({"geometry": "isotropic"}, "geometry"),
    ({"omni_to_planar_factor": "0.25"}, "geometry"),
    ({"incident_spectrum_sha256_16": "0123456789abcdef"}, "incident spectrum hash"),
    ({"histories": None}, "missing header"),
    ({"run_id": None}, "missing header"),
])
def test_wrong_shielded_header_is_rejected(tmp_path, over, match):
    _bad(tmp_path, match, shielded_over=over)


def test_reversed_stack_is_rejected(tmp_path):
    (tmp_path / "x").mkdir()
    _, c = _make(tmp_path / "x")
    layers = c["cell"]["layers"]
    reversed_stack = transport.stack_string(layers[::-1])
    _bad(tmp_path, "ordered stack", shielded_over={"stack": reversed_stack}, dose_over={"stack": reversed_stack})


@pytest.mark.parametrize("field,idx,value", [("thickness_um", 0, 99.0), ("density_g_cm3", 0, 2.5), ("material", 1, "Al")])
def test_stack_material_density_thickness_must_match(tmp_path, field, idx, value):
    (tmp_path / "x").mkdir()
    _, c = _make(tmp_path / "x")
    layers = [dict(L) for L in c["cell"]["layers"]]
    layers[idx][field] = value
    s = transport.stack_string(layers)
    _bad(tmp_path, "ordered stack", shielded_over={"stack": s}, dose_over={"stack": s})


def test_files_from_different_runs_cannot_be_paired(tmp_path):
    _bad(tmp_path, "not the same transport run", dose_run_id="R2")


def test_dose_file_from_a_different_stack_is_rejected(tmp_path):
    (tmp_path / "x").mkdir()
    _, c = _make(tmp_path / "x")
    layers = [dict(L) for L in c["cell"]["layers"]]
    layers[0]["thickness_um"] = 50.0
    _bad(tmp_path, "not the same transport run", dose_over={"stack": transport.stack_string(layers)})


def test_shielded_fluence_above_incident_rejected(tmp_path):
    cfg, _ = _make(tmp_path)
    p = Path(cfg["transport"]["import"]["shielded_spectra"]["proton"])
    df = pd.read_csv(p, comment="#")
    df.iloc[:, 1] *= 1e6
    head = "".join(line for line in p.read_text().splitlines(True) if line.startswith("#"))
    p.write_text(head + df.to_csv(index=False))
    with pytest.raises(transport.ImportMismatch, match="exceeds the incident"):
        run(cfg, tmp_path / "bad")


def test_dose_file_with_wrong_layers_rejected(tmp_path):
    cfg, _ = _make(tmp_path)
    p = Path(cfg["transport"]["import"]["dose_by_layer"])
    p.write_text("".join(l if l.startswith("#") else l.replace("adhesive", "other") for l in p.read_text().splitlines(True)))
    with pytest.raises(transport.ImportMismatch, match="layers"):
        run(cfg, tmp_path / "bad")


# ---- importer hardening -------------------------------------------------------------------------------------------------
def _rewrite(path, fn):
    """Apply fn(DataFrame) -> DataFrame to the data of an import CSV, keeping its '#' header."""
    path = Path(path)
    head = "".join(line for line in path.read_text().splitlines(True) if line.startswith("#"))
    path.write_text(head + fn(pd.read_csv(path, comment="#")).to_csv(index=False))


def _run_import(tmp_path, mutate=None, dose_mutate=None):
    cfg, _ = _make(tmp_path)
    if mutate:
        _rewrite(cfg["transport"]["import"]["shielded_spectra"]["proton"], mutate)
    if dose_mutate:
        _rewrite(cfg["transport"]["import"]["dose_by_layer"], dose_mutate)
    return run(cfg, tmp_path / "imp")


def test_reversed_columns_give_the_same_imported_spectrum(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    _run_import(tmp_path / "a")
    _run_import(tmp_path / "b", mutate=lambda d: d[["diff_fluence_cm2_MeV", "energy_MeV"]])
    a = pd.read_csv(tmp_path / "a" / "imp" / "spectra_proton.csv")
    b = pd.read_csv(tmp_path / "b" / "imp" / "spectra_proton.csv")
    pd.testing.assert_frame_equal(a, b, check_exact=True)
    pd.testing.assert_frame_equal(pd.read_csv(tmp_path / "a" / "imp" / "damage.csv"), pd.read_csv(tmp_path / "b" / "imp" / "damage.csv"), check_exact=True)


def test_extra_columns_are_ignored_and_dose_columns_may_be_reordered(tmp_path):
    _run_import(tmp_path, mutate=lambda d: d.assign(note="x", extra=1.0),
                dose_mutate=lambda d: d[["dose_Gy", "particle", "layer"]])


@pytest.mark.parametrize("name,mutate,match", [
    ("missing energy", lambda d: d[["diff_fluence_cm2_MeV"]], "required column 'energy_MeV' missing"),
    ("missing fluence", lambda d: d[["energy_MeV"]], "required column 'diff_fluence_cm2_MeV' missing"),
    ("renamed energy", lambda d: d.rename(columns={"energy_MeV": "E_MeV"}), "required column 'energy_MeV' missing"),
    ("NaN fluence", lambda d: d.assign(diff_fluence_cm2_MeV=d.diff_fluence_cm2_MeV.where(d.index != 5)), "non-finite"),
    ("inf fluence", lambda d: d.assign(diff_fluence_cm2_MeV=d.diff_fluence_cm2_MeV.mask(d.index == 5, float("inf"))), "non-finite"),
    ("inf energy", lambda d: d.assign(energy_MeV=d.energy_MeV.mask(d.index == 5, float("inf"))), "non-finite"),
    ("zero energy", lambda d: d.assign(energy_MeV=d.energy_MeV.mask(d.index == 0, 0.0)), "energies must be positive"),
    ("negative energy", lambda d: d.assign(energy_MeV=d.energy_MeV.mask(d.index == 0, -1.0)), "energies must be positive"),
    ("non-increasing energy", lambda d: d.assign(energy_MeV=d.energy_MeV.mask(d.index == 7, d.energy_MeV[6])), "strictly increasing"),
    ("descending energy", lambda d: d.iloc[::-1], "strictly increasing"),
    ("negative fluence", lambda d: d.assign(diff_fluence_cm2_MeV=d.diff_fluence_cm2_MeV.mask(d.index == 30, -1.0)), "negative differential fluence"),
    ("single row", lambda d: d.iloc[:1], "at least 2 rows"),
])
def test_bad_shielded_data_is_rejected_before_rebinning(tmp_path, name, mutate, match):
    with pytest.raises(transport.ImportMismatch, match=match):
        _run_import(tmp_path, mutate=mutate)


def test_non_numeric_energy_is_rejected(tmp_path):
    with pytest.raises(transport.ImportMismatch, match="non-numeric"):
        _run_import(tmp_path, mutate=lambda d: d.astype({"energy_MeV": object}).assign(energy_MeV=lambda x: x.energy_MeV.mask(x.index == 3, "abc")))


def test_duplicate_declared_column_is_ambiguous(tmp_path):
    cfg, _ = _make(tmp_path)
    p = Path(cfg["transport"]["import"]["shielded_spectra"]["proton"])
    lines = p.read_text().splitlines(True)
    k = next(i for i, ln in enumerate(lines) if not ln.startswith("#"))
    lines[k] = "energy_MeV,diff_fluence_cm2_MeV,energy_MeV\n"
    lines[k + 1:] = [ln.rstrip("\n") + ",1.0\n" for ln in lines[k + 1:]]
    p.write_text("".join(lines))
    with pytest.raises(transport.ImportMismatch, match="appears 2 times"):
        run(cfg, tmp_path / "bad")


def test_bad_dose_data_is_rejected(tmp_path):
    with pytest.raises(transport.ImportMismatch, match="non-finite"):
        _run_import(tmp_path, dose_mutate=lambda d: d.assign(dose_Gy=d.dose_Gy.mask(d.index == 0)))
    with pytest.raises(transport.ImportMismatch, match="negative dose"):
        _run_import(tmp_path, dose_mutate=lambda d: d.assign(dose_Gy=d.dose_Gy.mask(d.index == 0, -1.0)))
    with pytest.raises(transport.ImportMismatch, match="required column 'dose_Gy' missing"):
        _run_import(tmp_path, dose_mutate=lambda d: d[["layer", "particle"]])


@pytest.mark.parametrize("over,match", [
    ({"relative_stat_uncertainty": "0.01"}, "ambiguous"),                      # the old key: fluence or damage?
    ({"relative_stat_uncertainty_dd": "-0.1"}, "non-negative"),
    ({"relative_stat_uncertainty_dd": "nan"}, "non-negative"),
    ({"relative_stat_uncertainty_fluence": "abc"}, "not a number"),
])
def test_uncertainty_headers_are_validated(tmp_path, over, match):
    _bad(tmp_path, match, shielded_over=over)


def test_fluence_and_damage_uncertainties_are_kept_apart():
    meta = {"relative_stat_uncertainty_fluence": "0.02"}
    assert transport.import_uncertainties(meta) == (0.02, None)            # damage uncertainty stays UNKNOWN, not 0.02, not 0
    assert transport.import_uncertainties({"relative_stat_uncertainty_dd": "0.05"}) == (None, 0.05)
    assert transport.import_uncertainties({}) == (None, None)
