"""Transport-only DDD comparison (src/ddd_compare.py): MULASSIS text parsing, bin handling, damage arithmetic, source/scoring audit, and a
regression pin on the saved 100 um evidence. The synthetic inputs test plumbing and rejection rules only; they are NOT MULASSIS results."""
import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from src import damage, ddd_compare as dc, spectrum

ROOT = Path(__file__).resolve().parent.parent
INPUTS = ROOT / "diagnostics" / "ddd_comparison_t100" / "inputs"
NIEL_DIR = ROOT / "diagnostics" / "srniel"


def _blk(title, bdy, amn, amx, rows, end=True):
    body = "\n".join(" " + ", ".join(f"{x:.4e}" for x in r) for r in rows)
    return (f"'*',    14,     4,     4,     0,     5,     5,   100,     5\n{title}\n'File Created: Thu Dec  3 11:11:24 2026'\n'FLU_BDY',  1, {bdy}, ' '\n"
            f"'FLU_PAR', -1, 'proton', ' '\n'FLU_AMN',  1, {amn}, 'deg'\n'FLU_AMX',  1, {amx}, 'deg'\n'Value','particles/cm2/bin',  1,'Fluence/flux'\n{body}\n"
            + ("'End of Block'\n" if end else ""))


def test_parse_mlo_keeps_last_block_without_end_marker_and_tags_kind():
    rows = [(10.0, 11.22, 10.6, 5.0e3, 1.0e3), (11.22, 12.589, 0.0, 0.0, 0.0)]
    text = _blk("'OMNIDIRECTIONAL FLUENCE ANALYSIS'", 4, 0.0, 180.0, rows) + _blk("'x'", 4, 0.0, 90.0, rows, end=False) + "'*',   1\n'DOSE ANALYSIS'\n"
    b = dc.parse_mlo(text)
    assert len(b) == 4 and set(b.kind) == {"omni"} and set(b.bdy) == {4} and set(b.particle) == {"proton"}
    assert sorted(set(zip(b.amn, b.amx))) == [(0.0, 90.0), (0.0, 180.0)]
    assert b.value.tolist() == [5.0e3, 0.0, 5.0e3, 0.0] and b.error.iloc[0] == 1.0e3 and "11:11:24" in b.time.iloc[0]


def test_parse_mlo_refuses_a_block_without_a_title():
    with pytest.raises(ValueError, match="title"):
        dc.parse_mlo(_blk("'x'", 1, 0.0, 90.0, [(10.0, 11.22, 10.6, 1.0, 1.0)]))


_MLR = """MULASSIS version                  : tag ml-v01-26
File creation date & time         : Thu Dec  3 11:11:24 2026
 Material: Silicon_dioxide    density:  2.200 g/cm3   RadL:  12.294 cm
 Material:     Gold    density: 19300.000 kg/m3   RadL:   3.348 mm
PhyVol#  PhyVol Name     Start      Thickness  Material
      2  Layer-1         -50.7175 u 100 um     Silicon_dioxide
      3  Layer-2         49.2825 um 80 nm      Gold
Simulation scenario : QBBC
Applied default cuts: 10 nm
The incident particle type:       proton
The incident position is:         (0.0000,0.0000,-0.0508) mm
The number of particles fired is: 1.00e+06
The incident particle fluence:    8.5289e+09 particles/cm2
"""


def test_parse_mlr_converts_units():
    r = dc.parse_mlr("header\n" + _MLR)[0]
    assert [(L["name"], L["material"], L["thickness_um"]) for L in r["layers"]] == [("Layer-1", "Silicon_dioxide", 100.0), ("Layer-2", "Gold", 0.08)]
    assert r["materials"]["Gold"] == pytest.approx(19.3) and r["materials"]["Silicon_dioxide"] == pytest.approx(2.2)
    assert r["position_mm"][2] == pytest.approx(-0.0508) and r["histories"] == 1e6 and r["fluence_cm2"] == 8.5289e9 and r["cuts"] == "10 nm"


def test_check_edges_accepts_printed_rounding_and_refuses_a_different_grid():
    edges = spectrum.make_grid(0.01, 1000, 20)
    blk = pd.DataFrame({"elo_keV": [float(f"{x:.5g}") for x in edges[:-1] * 1e3], "eup_keV": [float(f"{x:.5g}") for x in edges[1:] * 1e3]})
    assert dc.check_edges(edges, blk) < 1e-4
    shifted = blk * 1.01
    with pytest.raises(ValueError, match="rebinning would be needed"):
        dc.check_edges(edges, shifted)
    with pytest.raises(ValueError, match="bins"):
        dc.check_edges(edges, blk.iloc[:-1])


def test_ddd_takes_per_bin_fluence_without_applying_a_bin_width():
    edges = spectrum.make_grid(0.1, 10, 4)
    f = np.linspace(1e6, 2e6, len(edges) - 1)
    n = np.linspace(0.5, 0.01, len(edges) - 1)
    assert dc.ddd(f, n)[0] == pytest.approx(damage.dd_contributions(f / np.diff(edges), edges, n).sum())  # same arithmetic as the pipeline (phi * dE * NIEL)
    assert dc.ddd(f, n)[0] != pytest.approx(damage.dd_contributions(f, edges, n).sum())                    # feeding per-bin fluence as differential would be wrong


def test_ddd_stat_error_adds_in_quadrature_and_mask_applies():
    f, n, e = np.array([1.0, 2.0, 3.0]), np.array([1.0, 0.5, 0.1]), np.array([0.3, 0.4, 0.5])
    v, s = dc.ddd(f, n, e)
    assert v == pytest.approx(1 + 1 + 0.3) and s == pytest.approx(np.sqrt(0.09 + 0.04 + 0.0025))
    v2, s2 = dc.ddd(f, n, e, keep=[True, False, True])
    assert v2 == pytest.approx(1.3) and s2 == pytest.approx(np.sqrt(0.09 + 0.0025))
    assert np.isnan(dc.ddd(f, n)[1])


# ------------------------------------------------------------------------------------------------------------- audit with synthetic inputs
def _cfg():
    return {"cell": {"active_layer": "perovskite", "layers": [
        {"name": "coverglass", "material": "SiO2", "thickness_um": 100.0, "density_g_cm3": 2.2},
        {"name": "Au", "material": "Au", "thickness_um": 0.08, "density_g_cm3": 19.3},
        {"name": "graphene", "material": "graphene", "thickness_um": 0.025, "density_g_cm3": 2.25},
        {"name": "perovskite", "material": "ThMA2MA2Pb3I10", "thickness_um": 0.6, "density_g_cm3": 1.85}]}}


def _report(**over):
    r = {"tag": "tag ml-v01-26", "time": "Thu Dec  3 11:11:24 2026", "scenario": "QBBC", "cuts": "10 nm", "particle": "proton", "position_mm": [0, 0, -0.0508], "histories": 1e6,
         "fluence_cm2": 1.0e9, "geant4": "geant4-10-01-patch-03", "regions": 10,
         "layers": [{"index": 2, "name": "Layer-1", "thickness_um": 100.0, "material": "Silicon_dioxide"}, {"index": 3, "name": "Layer-2", "thickness_um": 0.08, "material": "Gold"},
                    {"index": 4, "name": "Layer-3", "thickness_um": 0.025, "material": "Graphene"}, {"index": 5, "name": "Layer-4", "thickness_um": 0.6, "material": "ThMA2MA2Pb3I10"}],
         "materials": {"Silicon_dioxide": 2.2, "Gold": 19.3, "Graphene": 2.25, "ThMA2MA2Pb3I10": 1.85}}
    r.update(over)
    return r


def _blocks(edges, inc_bin, omni_b1_equals_planar=True, omni_below_planar=False):
    """Planar run at 10:47:33 and omnidirectional run at 11:11:24 on the pipeline bins: boundary 1 = the incident spectrum, boundary 4 = 20 % of it."""
    ek = np.column_stack([edges[:-1] * 1e3, edges[1:] * 1e3, np.sqrt(edges[:-1] * edges[1:]) * 1e3])
    rows = []
    for t, kind in (("10:47:33", "planar"), ("11:11:24", "omni")):
        for bdy, scale in ((1, 1.0), (4, 0.2)):
            for amn, amx in ((0.0, 90.0), (0.0, 180.0)):
                v = inc_bin * scale
                if kind == "omni" and bdy == 1 and not omni_b1_equals_planar:
                    v = v * 1.5
                if kind == "omni" and bdy == 4:
                    v = v * (0.9 if omni_below_planar else 1.01)
                rows += [(f"Thu Dec  3 {t} 2026", kind, "proton", bdy, amn, amx, *ek[i], v[i], 0.01 * v[i]) for i in range(len(v))]
    return pd.DataFrame(rows, columns=["time", "kind", "particle", "bdy", "amn", "amx", "elo_keV", "eup_keV", "emean_keV", "value", "error"])


@pytest.fixture(scope="module")
def spec():
    edges = spectrum.make_grid(0.01, 1000, 20)
    inc_bin = np.where(edges[:-1] >= 0.1, 1.0e7, 0.0)
    return edges, inc_bin, dc.Spectrum("proton", edges, inc_bin / np.diff(edges))


def _audit(spec, report=None, **kw):
    edges, inc_bin, inc = spec
    rep = report or _report(fluence_cm2=float(inc_bin.sum()))
    return dc.audit_match(_cfg(), rep, _blocks(edges, inc_bin, **kw), inc, "abc", "11:11:24", "10:47:33", edges, case_sha="abc").set_index("item")


def test_audit_consistent_inputs_verify_everything_except_the_boundary_identity(spec):
    a = _audit(spec)
    assert a.loc["Ordered stack, materials, thicknesses, densities (front layer first)", "status"] == "verified"
    assert a.loc["Irradiation direction and angular distribution of the source", "status"] == "verified"
    assert a.loc["Run 6 (omnidirectional) and the planar run are the same simulation", "status"] == "verified"
    assert a.loc["Mission-integrated fluence of the source", "status"] == "verified"
    assert a.loc["Boundary index 4 = entrance of the perovskite", "status"] == "NOT VERIFIED"   # the export cannot state it: must never be 'verified' from the data


def test_audit_flags_a_wrong_coverglass_thickness_density_and_fluence(spec):
    edges, inc_bin, _ = spec
    bad = _report(fluence_cm2=float(inc_bin.sum()))
    bad["layers"][0]["thickness_um"] = 50.0
    a = _audit(spec, bad)
    assert a.loc["Ordered stack, materials, thicknesses, densities (front layer first)", "status"] == "MISMATCH"
    assert a.loc["Coverglass thickness", "status"] == "MISMATCH"
    bad2 = _report(fluence_cm2=float(inc_bin.sum()))
    bad2["materials"]["ThMA2MA2Pb3I10"] = 2.5
    assert _audit(spec, bad2).loc["Ordered stack, materials, thicknesses, densities (front layer first)", "status"] == "MISMATCH"
    assert _audit(spec, _report(fluence_cm2=0.8 * float(inc_bin.sum()))).loc["Mission-integrated fluence of the source", "status"] == "MISMATCH"


def test_audit_does_not_call_the_beam_normal_when_planar_and_omni_boundary_1_differ(spec):
    a = _audit(spec, omni_b1_equals_planar=False)
    assert a.loc["Irradiation direction and angular distribution of the source", "status"] == "NOT VERIFIED"
    assert a.loc["Run 6 (omnidirectional) and the planar run are the same simulation", "status"] == "NOT VERIFIED"


def test_audit_not_the_same_simulation_when_omni_is_below_planar_in_a_bin(spec):
    a = _audit(spec, omni_below_planar=True)
    assert a.loc["Run 6 (omnidirectional) and the planar run are the same simulation", "status"] == "NOT VERIFIED"


# ------------------------------------------------------------------------------------------------------------- diagnostics
def test_smeared_entrance_conserves_fluence_and_zero_width_is_a_histogram(spec):
    edges, _, _ = spec
    E = np.geomspace(1.0, 100.0, 500)
    N = np.full(500, 1e5)
    assert dc.smeared_entrance(E, N, edges, 0.0).sum() == pytest.approx(N.sum())
    assert dc.smeared_entrance(E, N, edges, 0.02).sum() == pytest.approx(N.sum(), rel=1e-6)   # no mass near the grid edges
    wide = dc.smeared_entrance(E, N, edges, 0.5)
    assert np.count_nonzero(wide) >= np.count_nonzero(dc.smeared_entrance(E, N, edges, 0.0))


# ------------------------------------------------------------------------------------------------------------- the saved 100 um evidence
def test_starting_evidence_reproduces_the_four_saved_ddd_sums():
    inc_blocks = pd.read_csv(INPUTS / "mulassis_blocks.csv", comment="#")
    om = dc.pick(inc_blocks, "11:11:24", "omni", 4, 0, 180)
    edges = spectrum.make_grid(0.01, 1000, 20)
    dc.check_edges(edges, om)
    scen = dc.load_scenarios(NIEL_DIR, np.sqrt(edges[:-1] * edges[1:]))
    ev = dc.starting_evidence(NIEL_DIR, scen, om.value.to_numpy()).set_index("scenario")
    assert ev.same_bins_and_spectrum_as_coulomb_srim.all() and (ev.n_bins == 100).all()
    for k, stated in dc.STATED_DDD.items():
        assert ev.loc[k, "recomputed_sum_MeV_g"] == pytest.approx(stated, rel=2e-4)   # the task states 5 significant figures
        assert ev.loc[k, "recomputed_sum_MeV_g"] == pytest.approx(ev.loc[k, "saved_sum_MeV_g"], rel=1e-5)
    hadr = ev.loc["total_srim", "recomputed_sum_MeV_g"] / ev.loc["coulomb_srim", "recomputed_sum_MeV_g"] - 1
    thr = ev.loc["coulomb_aimd", "recomputed_sum_MeV_g"] / ev.loc["coulomb_srim", "recomputed_sum_MeV_g"] - 1
    assert 0.004 < hadr < 0.006 and 0.12 < thr < 0.14       # hadronic ~0.44-0.50 %, thresholds ~13 %


def test_transport_only_comparison_runs_without_damage_inputs_and_stays_labelled_diagnostic(tmp_path):
    cfg = yaml.safe_load((ROOT / "paper_stack.yaml").read_text(encoding="utf-8"))
    cfg = copy.deepcopy(cfg)
    cfg.pop("damage")
    cfg.pop("array")                                       # no NIEL file, degradation curve or BOL power in this config
    cfg["mission"]["spectra"][0]["file"] = str(ROOT / "data" / "spenvis" / "protons_integral.dat")
    cfg["run"]["output_dir"] = str(tmp_path)
    cpath = tmp_path / "transport_only.yaml"
    cpath.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    res = dc.run(cpath, INPUTS, NIEL_DIR, tmp_path / "out", ppds=(6400, 12800))
    t = res["table"]
    a = t[t.pairing.str.startswith("A") & (t.scenario == "coulomb_srim")].iloc[0]
    assert 9.3 < a.pct_diff_vs_mulassis < 10.3               # like-for-like: built-in above MULASSIS planar forward (regression pin of the saved case)
    b = t[t.pairing.str.startswith("B") & (t.scenario == "coulomb_srim")].iloc[0]
    assert 1.5 < b.pct_diff_vs_mulassis < 3.5 and a.ddd_mulassis_MeV_g < b.ddd_mulassis_MeV_g   # omnidirectional > planar: path weighting
    ratios = t[t.pairing.str.startswith("A")].set_index("scenario").ddd_mulassis_MeV_g
    assert 1.12 < ratios["coulomb_aimd"] / ratios["coulomb_srim"] < 1.14
    assert res["summary"]["match_verified"] is False         # the boundary identity is not in the export, so the plots stay DIAGNOSTIC
    assert "Boundary index 4 = entrance of the perovskite" in res["summary"]["unverified_items"]
    for f in ("ddd_comparison.csv", "source_scoring_audit.csv", "entrance_spectra.png", "cumulative_ddd.png", "ddd_difference_by_interval.csv", "model_numerics.csv"):
        assert (tmp_path / "out" / f).stat().st_size > 0
    iv = res["intervals"]
    iv = iv[iv.scenario == "coulomb_srim"]
    assert iv.loc[iv.diff_MeV_g.idxmax(), "hi_MeV"] <= 0.05  # the largest contribution to the difference is the 10-50 keV tail


# ------------------------------------------------------------------------------------------------------------- importer: exact same-grid bins, and the import writer
def _transport_only_config(tmp_path):
    cfg = copy.deepcopy(yaml.safe_load((ROOT / "paper_stack.yaml").read_text(encoding="utf-8")))
    cfg["mission"]["spectra"][0]["file"] = str(ROOT / "data" / "spenvis" / "protons_integral.dat")
    cfg["damage"]["niel_files"]["proton"] = str(ROOT / "data" / "demo" / "niel_proton_GaAs_SYNTHETIC.csv")
    cfg["run"]["output_dir"] = str(tmp_path)
    cpath = tmp_path / "cfg.yaml"
    cpath.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    return cpath, cfg


def _write_plumbing_import(tmp_path, cfg, spec_in, sha, energies, per_bin):
    from src import transport
    hdr = transport.import_header(cfg, "proton", "R1", sha, "1e6", "plumbing-test")
    sh = tmp_path / "shielded_proton.csv"
    sh.write_text(hdr + "energy_MeV,diff_fluence_cm2_MeV\n" + "\n".join(f"{float(e)!r},{float(v)!r}" for e, v in zip(energies, per_bin / np.diff(spec_in.edges_MeV))) + "\n", encoding="utf-8")
    ds = tmp_path / "dose_by_layer.csv"
    ds.write_text("".join(f"# {k}: {v}\n" for k, v in (("run_id", "R1"), ("stack", transport.stack_string(cfg["cell"]["layers"])), ("incident_spectrum_sha256_16", sha)))
                  + "layer,particle,dose_Gy\n" + "\n".join(f"{L['name']},proton,1.0" for L in cfg["cell"]["layers"]) + "\n", encoding="utf-8")
    return sh, ds


def test_import_on_exact_bin_centres_conserves_per_bin_fluence_other_grids_interpolate(tmp_path):
    from src import transport
    cpath, raw = _transport_only_config(tmp_path)
    cfg = config_validate(raw, cpath)
    spec_in, sha, _ = dc.incident_spectrum(cfg)
    f = spec_in.fluence_per_bin * np.where(np.arange(len(spec_in.phi)) % 3 == 0, 0.0, 0.2)     # some empty bins, as in MULASSIS output
    layers, act, geo, om = cfg["cell"]["layers"], cfg["cell"]["active_layer"], cfg["transport"]["geometry"], cfg["transport"]["omni_to_planar_factor"]
    sh, ds = _write_plumbing_import(tmp_path, cfg, spec_in, sha, spec_in.energy_MeV, f)
    phi, _, _ = transport.read_import(spec_in, sh, ds, layers, act, sha, geo, om)
    assert np.allclose(phi * np.diff(spec_in.edges_MeV), f, rtol=1e-12, atol=0)               # bins as delivered
    off = tmp_path / "off"
    off.mkdir()
    sh2, ds2 = _write_plumbing_import(off, cfg, spec_in, sha, spec_in.energy_MeV * 1.001, f)  # same values at shifted sample points: the old interpolating path
    phi2, _, _ = transport.read_import(spec_in, sh2, ds2, layers, act, sha, geo, om)
    assert not np.allclose(phi2 * np.diff(spec_in.edges_MeV), f, rtol=1e-6)
    assert (phi2 * np.diff(spec_in.edges_MeV)).sum() == pytest.approx(f.sum(), rel=0.02)


def config_validate(raw, cpath):
    from src import config
    return config.validate(copy.deepcopy(raw), cpath.parent, require_damage=False)   # transport-only, as the module does


def test_parse_mlr_reads_the_dose_table_in_rad():
    text = "header\n" + _MLR + "Dose units = rad\n\n  Layer  Thickness     Density      Dose        Error\n      1  100 um        2.2 g/cm3     6.1990e+03  4.9953e+00\n      2  80 nm         19.3 g/cm3    7.9677e+02  2.4240e+00\n"
    d = dc.parse_mlr(text)[0]["dose"]
    assert d["units"] == "rad" and [r["layer"] for r in d["rows"]] == [1, 2]
    assert d["rows"][0]["dose"] == 6199.0 and d["rows"][1]["thickness_um"] == pytest.approx(0.08) and d["rows"][1]["density_g_cm3"] == 19.3
    assert dc.parse_mlr("header\n" + _MLR)[0]["dose"] is None


def test_write_import_round_trips_through_the_importer_and_refuses_unmatched_runs(tmp_path):
    from src import transport
    cpath, raw = _transport_only_config(tmp_path)
    cfg = config_validate(raw, cpath)
    blocks = pd.read_csv(INPUTS / "mulassis_blocks.csv", comment="#")
    reports = json.loads((INPUTS / "mulassis_reports.json").read_text(encoding="utf-8"))
    niel_file = cfg["damage"]["niel_files"]["proton"]
    info = dc.write_import(cfg, blocks, reports, tmp_path / "ml", "10:47:33", "10:57:37", "RID-1", niel_file)
    d = Path(info["dir"])
    assert d.name == "t100" and info["shielded_total_cm2"] == pytest.approx(1.705815e9, rel=1e-6)
    spec_in, sha, _ = dc.incident_spectrum(cfg)
    phi, dose, meta = transport.read_import(spec_in, d / "shielded_proton.csv", d / "dose_by_layer.csv", cfg["cell"]["layers"], cfg["cell"]["active_layer"], sha,
                                            cfg["transport"]["geometry"], cfg["transport"]["omni_to_planar_factor"])
    assert (phi * np.diff(spec_in.edges_MeV)).sum() == pytest.approx(info["shielded_total_cm2"], rel=1e-12)   # no interpolation loss
    by = {r["layer"]: r["dose_Gy"] for r in dose}
    assert by["perovskite"] == pytest.approx(12.825) and by["coverglass"] == pytest.approx(61.99)           # rad / 100
    assert meta["histories"] == "1000000" and 0 < float(meta["relative_stat_uncertainty_dd"]) < 0.01
    bad = copy.deepcopy(reports)
    next(r for r in bad if r["time"] and "10:57:37" in r["time"])["cuts"] = "1 nm"
    with pytest.raises(ValueError, match="not the same case"):
        dc.write_import(cfg, blocks, bad, tmp_path / "ml2", "10:47:33", "10:57:37", "RID-1", niel_file)
    bad = copy.deepcopy(reports)
    next(r for r in bad if r["time"] and "10:57:37" in r["time"])["dose"]["rows"][0]["thickness_um"] = 50.0
    with pytest.raises(ValueError, match="not the configured coverglass"):
        dc.write_import(cfg, blocks, bad, tmp_path / "ml3", "10:47:33", "10:57:37", "RID-1", niel_file)


def test_write_import_cli_for_another_thickness_names_dir_stack_and_run_id_from_it(tmp_path, capsys):
    """Plumbing: the 100 um data relabelled as a 50 um case (reports edited) must produce t50/, a 50 um stack header and run id T050."""
    from src import transport
    reports = json.loads((INPUTS / "mulassis_reports.json").read_text(encoding="utf-8"))
    for r in reports:
        if r["layers"]:
            r["layers"][0]["thickness_um"] = 50.0
        if r.get("dose"):
            r["dose"]["rows"][0]["thickness_um"] = 50.0
    inp = tmp_path / "inputs_t50"
    inp.mkdir()
    (inp / "mulassis_reports.json").write_text(json.dumps(reports), encoding="utf-8")
    (inp / "mulassis_blocks.csv").write_text((INPUTS / "mulassis_blocks.csv").read_text(encoding="utf-8"), encoding="utf-8")
    cpath, raw = _transport_only_config(tmp_path)
    assert dc.main([str(cpath), "--inputs-dir", str(inp), "--write-import", str(tmp_path / "ml"), "--thickness-um", "50"]) == 0
    d = tmp_path / "ml" / "t50"
    meta = transport._meta(d / "shielded_proton.csv")
    assert meta["run_id"] == "MULASSIS-ISS-T050-001" and meta["stack"].startswith("coverglass|SiO2|50|2.2;")
    assert transport._meta(d / "dose_by_layer.csv")["stack"] == meta["stack"]
    with pytest.raises(ValueError, match="not the configured coverglass"):     # the unmodified 100 um reports do not fit a 50 um config
        dc.main([str(cpath), "--inputs-dir", str(INPUTS), "--write-import", str(tmp_path / "ml2"), "--thickness-um", "50"])


# ------------------------------------------------------------------------------------------------------------- source rules, thickness scan, decision table, separate config
def test_source_interpolation_tests_pick_out_the_rule_that_generated_the_bins():
    E, F = spectrum.parse_spenvis(ROOT / "data" / "spenvis" / "protons_integral.dat", 0, 2)
    edges = spectrum.make_grid(0.01, 1000, 20)
    rules = {"pipeline": spectrum.rebin_integral(E, F, edges) * np.diff(edges), "linear": -np.diff(np.interp(edges, E, F))}
    for name, truth in rules.items():
        err = np.sqrt(np.maximum(truth, 0) * 8528.9)               # Poisson errors of a 1e6-history run (8528.9 cm-2 per history)
        t = dc.source_interpolation_tests(E, F, edges, truth, err).set_index("rule")
        best = t.chi2_per_bin.idxmin()
        assert best.startswith("log-log") if name == "pipeline" else best.startswith("linear")
        assert t.loc[best, "chi2_per_bin"] < 1e-6 and t.chi2_per_bin.drop(best).min() > 1.0       # the other rules are visibly worse


def test_builtin_thickness_scan_thicker_glass_means_fewer_protons_higher_cutoff_less_damage():
    cpath, raw = _transport_only_config(Path(__import__("tempfile").mkdtemp()))
    cfg = config_validate(raw, cpath)
    edges = spectrum.make_grid(0.01, 1000, 20)
    scen = dc.load_scenarios(NIEL_DIR, np.sqrt(edges[:-1] * edges[1:]))
    s = dc.builtin_thickness_scan(cfg, [25, 50, 100], scen, ppd=6400)
    assert list(s.thickness_um) == [25.0, 50.0, 100.0]
    assert s.entrance_fluence_cm2.is_monotonic_decreasing and s.cutoff_MeV.is_monotonic_increasing and s.ddd_total_srim_MeV_g.is_monotonic_decreasing
    assert s.cutoff_MeV.iloc[2] == pytest.approx(3.176, abs=0.01)            # the saved 100 um reference value


def test_decision_table_matches_the_saved_benchmark_and_keeps_missing_mulassis_missing(tmp_path):
    bdirs = sorted((ROOT / "diagnostics" / "benchmark_v6").glob("benchmark_paper_stack_skeleton_*"))
    assert bdirs, "the saved v6 benchmark is part of the repository evidence"
    t = dc.decision_table(ROOT / "paper_stack.yaml", bdirs[-1], ROOT / "diagnostics" / "benchmark_v6" / "mulassis", NIEL_DIR, tmp_path / "t.csv", ppd=6400).set_index("thickness_um")
    assert list(t.index) == [5.0, 25.0, 50.0, 100.0, 200.0]
    assert list(t.builtin_status) == ["fail", "fail", "fail", "pass", "pass"]
    assert t.loc[50.0, "builtin_margin_W"] == pytest.approx(-2.348, abs=1e-3)
    assert t.mulassis_entrance_fluence_cm2.notna().tolist() == [False, False, False, True, False]      # only the genuine 100 um export counts
    assert t.loc[[5.0, 25.0, 50.0, 200.0], "mulassis_status"].eq("unresolved").all() and t.loc[100.0, "mulassis_status"] == "pass"
    assert 9.0 < t.loc[100.0, "ddd_builtin_minus_mulassis_pct"] < 11.0   # +9.68 % converged; this test samples at 6400/decade, which reads ~0.8 % high (numerical variation)
    assert t.attrs["verdict"]["verdict"] == "cannot be established"


def test_perovskite_config_cannot_run_a_power_benchmark_but_serves_transport_and_damage():
    from src import config, niel
    p = ROOT / "paper_stack_perovskite_niel.yaml"
    with pytest.raises(config.ConfigError):                                      # no degradation curve, no BOL power: on purpose
        config.load(p)
    cfg = config.validate(yaml.safe_load(p.read_text(encoding="utf-8")), p.parent, require_damage=False)
    edges = spectrum.make_grid(**{k: cfg["spectrum"][k] for k in ("energy_min_MeV", "energy_max_MeV", "bins_per_decade")})
    _, covered = niel.niel_at(np.sqrt(edges[:-1] * edges[1:]), niel.load_niel(ROOT / cfg["damage"]["niel_files"]["proton"]))
    assert covered and "degradation_file" not in cfg["damage"] and cfg["cell"]["layers"][0]["thickness_um"] == 100
