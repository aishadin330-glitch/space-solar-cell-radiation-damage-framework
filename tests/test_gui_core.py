"""GUI logic without a browser: saved-result reading, unit handling, upload checks with actionable messages, run directories, agreement with the
command line, partial MULASSIS coverage and the transport-only path. MULASSIS files here are plumbing built from the built-in model, NOT MULASSIS results."""
import hashlib
import json
from pathlib import Path

import pandas as pd
import pytest
import yaml

from src import benchmark, config, gui_core as g, transport
from src.run_pipeline import _sha, run, set_path

ROOT = Path(__file__).resolve().parent.parent
V4 = ROOT / "diagnostics/benchmark_v4/paper_stack_run/benchmark_paper_stack_skeleton_20261202-232619"
SMALL = dict(conv_bpd="10,20", conv_ppd="3200,6400", stopping_scales="1.0")
TS = [50.0, 100.0, 200.0]


@pytest.fixture(autouse=True)
def runs_root(tmp_path, monkeypatch):
    monkeypatch.setenv("RADIATION_GUI_RUNS", str(tmp_path / "gui_runs"))
    return tmp_path / "gui_runs"


# ---- A: a saved run opens from its artifacts ------------------------------------------------------------------------------
@pytest.mark.skipif(not V4.exists(), reason="saved v4 benchmark not present")
def test_saved_v4_paper_stack_benchmark_shows_its_saved_numbers():
    """Regression for THIS saved run only (illustrative 263.17 W requirement, synthetic NIEL/degradation, no MULASSIS)."""
    v = g.load_view(V4)
    h = g.headline(v)
    t = g.candidate_table(v).set_index("thickness (µm)")
    assert v.kind == "saved benchmark" and v.name == V4.name
    assert t.loc[50.0, "built-in power"] == pytest.approx(260.82, abs=0.005) and t.loc[100.0, "built-in power"] == pytest.approx(283.93, abs=0.005)
    assert h["requirement"] == 263.17 and h["illustrative"] and h["csda"]["selected"] == 100.0
    assert {"niel_proton_GaAs_SYNTHETIC.csv", "degradation_SYNTHETIC.csv"} <= set(h["synthetic"])
    assert not h["mulassis"]["available"] and h["verdict"] == "cannot be established"
    assert "No agreement verdict is possible" in g.mulassis_explanation(v)
    assert (t["MULASSIS status"] == "no result").all() and t["MULASSIS power"].isna().all()       # missing stays visible, never filled


def test_saved_list_excludes_invalid_folders_and_is_newest_first():
    s = g.list_saved()
    assert s and all("benchmark_v3" not in x["label"] for x in s)
    assert [x["stamp"] for x in s] == sorted([x["stamp"] for x in s], reverse=True)


# ---- power units -----------------------------------------------------------------------------------------------------------
def test_power_units_need_an_explicit_area_to_convert():
    assert g.power_setup(100, "W", 84, "W", None)[:3] == (100.0, 84.0, "W") and not g.power_setup(100, "W", 84, "W", None)[3]
    bol, req, basis, err = g.power_setup(313.3, "W/m2", 263.17, "W", None)
    assert "requirement" in err and "area" in err["requirement"] and req is None
    bol, req, basis, err = g.power_setup(313.3, "W/m2", 526.34, "W", 2.0)
    assert not err and req == pytest.approx(263.17) and basis == "W/m2"
    assert "exceeds" in g.power_setup(100, "W", 120, "W", None)[3]["requirement"]
    assert "positive" in g.power_setup(0, "W", 84, "W", None)[3]["bol_power"]


def test_candidate_thicknesses_are_validated():
    assert g.parse_thicknesses("100, 5 25;50 5") == [5.0, 25.0, 50.0, 100.0]
    for bad in ("", "a, 5", "-5, 10", "0"):
        with pytest.raises(ValueError):
            g.parse_thicknesses(bad)


# ---- uploads: errors name the file and the problem ---------------------------------------------------------------------------
def test_malformed_uploads_identify_the_file_and_the_error(tmp_path):
    cfg = g.load_preset("demo")
    bad_spec = g.store_upload(tmp_path, "spectrum", "my_spectrum.dat", b"this is not a table\nno numbers here\n")
    c = g.check_spectrum_file(bad_spec, "my_spectrum.dat", "integral", 0, 1, cfg)
    assert not c.ok and c.message.startswith("my_spectrum.dat") and "fewer than 2 numeric rows" in c.message
    incr = g.store_upload(tmp_path, "spectrum", "rising.dat", b"0.1 1e5\n1 2e5\n10 3e5\n")
    c = g.check_spectrum_file(incr, "rising.dat", "integral", 0, 1, cfg)
    assert not c.ok and "rising.dat" in c.message and "must not increase" in c.message and "integral/differential" in c.message
    badn = g.store_upload(tmp_path, "niel", "niel_wrong.csv", b"E,n\n1,2\n2,3\n")
    c = g.check_niel_file(badn, "niel_wrong.csv", cfg)
    assert not c.ok and c.message.startswith("niel_wrong.csv") and "energy_MeV, niel_MeV_cm2_g" in c.message
    badd = g.store_upload(tmp_path, "degradation", "deg_wrong.csv", b"Dd,P\n1,0.9\n2,0.8\n")
    c = g.check_degradation_file(badd, "deg_wrong.csv")
    assert not c.ok and c.message.startswith("deg_wrong.csv") and "Dd_MeV_g, Isc, Voc, Pmax" in c.message
    good = g.check_spectrum_file(ROOT / "data/demo/protons_SYNTHETIC.dat", "protons_SYNTHETIC.dat", "differential", 0, 1, cfg)
    assert good.ok and good.preview is not None and len(good.preview) > 0


def test_uploads_are_stored_unchanged_and_never_overwritten(tmp_path):
    p1 = g.store_upload(tmp_path, "niel", "a b.csv", b"abc")
    p2 = g.store_upload(tmp_path, "niel", "a b.csv", b"xyz")
    assert p1 != p2 and p1.read_bytes() == b"abc" and p2.read_bytes() == b"xyz" and p1.parent.name == "niel"


def test_each_run_gets_its_own_directory(runs_root):
    a, b = g.new_run_dir(), g.new_run_dir()
    assert a != b and a.parent == runs_root and a.is_dir() and b.is_dir()


# ---- plumbing exports ------------------------------------------------------------------------------------------------------
def _plumbing(cfg0, t, folder, tmp, run_id="R"):
    """MULASSIS-format files for thickness t from the built-in model (plumbing only). Returns (shielded path, dose path)."""
    cfg = json.loads(json.dumps(cfg0))
    set_path(cfg, "cell.layers.coverglass.thickness_um", float(t))
    r = tmp / f"plumb_{t:g}"
    if not r.exists():
        run(benchmark.as_csda(config.validate(cfg, ".")), r)
    s = pd.read_csv(r / "spectra_proton.csv")
    head = transport.import_header(cfg, "proton", f"{run_id}{t:g}", _sha(cfg["mission"]["spectra"][0]["file"]), "1e6", "plumbing-test") + "# relative_stat_uncertainty_dd: 0.01\n"
    folder.mkdir(parents=True, exist_ok=True)
    sh, do = folder / f"shielded_{t:g}.csv", folder / f"dose_{t:g}.csv"
    sh.write_text(head + "energy_MeV,diff_fluence_cm2_MeV\n" + "".join(f"{e:.8e},{v:.8e}\n" for e, v in zip(s.energy_MeV, s.phi_shielded_active)))
    do.write_text("".join(ln + "\n" for ln in head.splitlines() if ln[2:].split(":")[0] in ("run_id", "stack", "incident_spectrum_sha256_16")) + pd.read_csv(r / "dose_by_layer.csv").to_csv(index=False))
    return sh, do


def test_export_rows_report_accepted_missing_rejected_and_the_wrong_thickness(tmp_path):
    cfg = g.load_preset("demo")
    sh50, do50 = _plumbing(cfg, 50, tmp_path / "ex", tmp_path)
    assert g.check_export(cfg, "coverglass", 50, None, None)["status"] == "missing"
    assert g.check_export(cfg, "coverglass", 50, sh50, None)["status"] == "incomplete"
    ok = g.check_export(cfg, "coverglass", 50, sh50, do50, "shielded_50.csv", "dose_50.csv")
    assert ok["status"] == "accepted"
    wrong = g.check_export(cfg, "coverglass", 100, sh50, do50, "shielded_50.csv", "dose_50.csv")
    assert wrong["status"] == "rejected" and wrong["message"] == "The uploaded export shielded_50.csv is for 50 µm, but this row is for 100 µm."
    broken = tmp_path / "ex" / "broken.csv"
    broken.write_text("".join(ln for ln in sh50.read_text().splitlines(True) if not ln.startswith("# scoring_surface")))
    r = g.check_export(cfg, "coverglass", 50, broken, do50, "broken.csv", "dose_50.csv")
    assert r["status"] == "rejected" and "broken.csv" in r["message"] and "scoring_surface" in r["message"]


# ---- B: the GUI path equals the command line, partial MULASSIS, downloads belong to the run ----------------------------------
@pytest.fixture(scope="module")
def demo_pair(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("pair")
    cli = benchmark.main([str(ROOT / "mission.yaml"), "--layer", "coverglass", "--thicknesses", "50,100,200", "--requirement-W", "84", "--illustrative", "--make-convergence",
                          "--conv-bpd", SMALL["conv_bpd"], "--conv-ppd", SMALL["conv_ppd"], "--stopping-scales", "1.0", "--out-dir", str(tmp / "cli")])
    cli_folder = next((tmp / "cli").glob("benchmark_*"))
    base = g.load_preset("demo")
    cfg = g.build_config(base, layers=[{**L} for L in base["cell"]["layers"]])
    spec = dict(preset="demo", cfg=cfg, layer="coverglass", thicknesses=TS, requirement=84.0, unit="W", area_m2=None, illustrative=True,
                labels=g.effective_labels({"cell_stack": "synthetic"}, {"spectrum": "protons_SYNTHETIC.dat"}), names={"spectrum": "protons_SYNTHETIC.dat"},
                mode="simplified", exports={}, mulassis_rows=[], conv={"bpd": SMALL["conv_bpd"], "ppd": SMALL["conv_ppd"], "scales": "1.0", "csv": None}, transport_only=False)
    return tmp, cli, cli_folder, spec


def test_fresh_gui_run_agrees_with_the_command_line(demo_pair, runs_root):
    tmp, cli, cli_folder, spec = demo_pair
    rd = g.new_run_dir()
    folder = g.run_analysis(spec, rd)
    gui = json.loads((folder / "benchmark.json").read_text())
    for k in ("candidates_um", "requirement_W", "requirement_is_illustrative", "bol_power_W", "synthetic_inputs", "agreement"):
        assert gui[k] == cli[k], k
    for m in ("outcome", "selected", "reason", "scenario_robust"):
        assert gui["methods"]["csda"][m] == cli["methods"]["csda"][m], m
    a, b = pd.read_csv(folder / "benchmark.csv"), pd.read_csv(cli_folder / "benchmark.csv")
    pd.testing.assert_frame_equal(a, b, check_exact=False, rtol=1e-12)
    # the run directory holds everything and the view is built from it, not from the spec
    v = g.load_view(rd)
    assert v.kind == "GUI run" and v.run_dir == rd and (rd / "config.yaml").exists() and (rd / "report.md").exists()
    assert yaml.safe_load((rd / "config.yaml").read_text())["cell"]["layers"][0]["name"] == "coverglass"
    meta = json.loads((rd / "gui_run.json").read_text())
    assert meta["status"] == "finished" and meta["spec_fingerprint"] == g.fingerprint(spec) and meta["labels"]["spectrum"] == "synthetic"
    assert v.name in (rd / "report.md").read_text() and "SYNTHETIC" in (rd / "report.md").read_text() and "ILLUSTRATIVE" in (rd / "report.md").read_text()
    # D: a different input is a different fingerprint; the old run keeps its own identity
    other = {**spec, "requirement": 80.0}
    assert g.fingerprint(other) != g.fingerprint(spec)
    assert hashlib.sha256((rd / "config.yaml").read_bytes()).hexdigest() == hashlib.sha256(g.resolved_config_path(v).read_bytes()).hexdigest()


def test_one_accepted_export_gives_a_comparison_but_never_a_verdict_when_thinner_candidates_are_missing(demo_pair, runs_root):
    tmp, cli, cli_folder, spec = demo_pair
    base = g.load_preset("demo")
    sh, do = _plumbing(base, 100, tmp / "gui_ex", tmp)
    row = g.check_export(spec["cfg"], "coverglass", 100.0, sh, do)
    assert row["status"] == "accepted"
    s2 = {**spec, "mode": "mulassis", "exports": {100.0: {"shielded": str(sh), "dose": str(do)}}, "mulassis_rows": [{"thickness_um": 100.0, **row}],
          "conv": {**spec["conv"], "csv": str(cli_folder / "convergence.csv")}}
    rd = g.new_run_dir()
    g.run_analysis(s2, rd)
    v = g.load_view(rd)
    ml = v.result["methods"]["mulassis"]
    assert ml["available"] and ml["coverage"]["valid"] == [100.0] and sorted(ml["coverage"]["missing"]) == [50.0, 200.0]
    assert v.result["agreement"]["verdict"] == "cannot be established"
    assert "cannot be established from this coverage" in g.mulassis_explanation(v)
    t = g.candidate_table(v).set_index("thickness (µm)")
    assert t.loc[100.0, "MULASSIS power"] > 0 and pd.isna(t.loc[50.0, "MULASSIS power"]) and t.loc[50.0, "MULASSIS status"] == "unresolved"
    tab = g.spectrum_table(v, 100.0)
    assert tab.mulassis_fluence_cm2.notna().all() and tab.mulassis_fluence_cm2.sum() == pytest.approx(tab.builtin_fluence_cm2.sum(), rel=0.05)
    assert g.spectrum_table(v, 50.0).mulassis_fluence_cm2.isna().all()                 # no valid export: no MULASSIS curve, no invented one
    assert "MULASSIS total" in g.build_report(v, 100.0) and "rejected" not in ml["coverage"]["rejected"]
    fig = g.power_figure(v)
    assert fig is not None and len(fig.axes) == 1


def test_a_rejected_export_is_reported_and_never_produces_a_verdict(demo_pair, runs_root):
    tmp, cli, cli_folder, spec = demo_pair
    base = g.load_preset("demo")
    sh, do = _plumbing(base, 50, tmp / "gui_ex2", tmp)
    s2 = {**spec, "mode": "mulassis", "exports": {100.0: {"shielded": str(sh), "dose": str(do)}}, "mulassis_rows": [],
          "conv": {**spec["conv"], "csv": str(cli_folder / "convergence.csv")}}
    rd = g.new_run_dir()
    g.run_analysis(s2, rd)
    v = g.load_view(rd)
    ml = v.result["methods"]["mulassis"]
    assert not ml["available"] and "100" in ml["coverage"]["rejected"] and v.result["agreement"]["verdict"] == "cannot be established"
    assert "rejected" in g.candidate_table(v).set_index("thickness (µm)").loc[100.0, "MULASSIS note"]


# ---- transport-only: spectra without any degradation data --------------------------------------------------------------------
def test_transport_only_needs_no_damage_data_and_substitutes_nothing(demo_pair, runs_root):
    tmp, cli, cli_folder, spec = demo_pair
    base = g.load_preset("demo")
    cfg = g.build_config(base, transport_only=True)
    assert "damage" not in cfg and "array" not in cfg
    sh, do = _plumbing(base, 100, tmp / "gui_ex3", tmp)
    s2 = dict(spec, cfg=cfg, mode="mulassis", transport_only=True, exports={100.0: {"shielded": str(sh), "dose": str(do)}}, labels=g.effective_labels({}, {}), thicknesses=[50.0, 100.0])
    rd = g.new_run_dir()
    g.run_analysis(s2, rd)
    v = g.load_view(rd)
    assert v.transport_only and v.table is None and v.result["coverage"]["valid"] == [100.0] and v.result["coverage"]["missing"] == [50.0]
    assert g.headline(v)["transport_only"] and "No coverglass decision" in g.build_report(v)
    assert g.spectrum_thicknesses(v) == [50.0, 100.0]
    t100 = g.spectrum_table(v, 100.0)
    assert t100.builtin_fluence_cm2.sum() > 0 and t100.mulassis_fluence_cm2.notna().all() and g.spectrum_table(v, 50.0).mulassis_fluence_cm2.isna().all()
    assert "eol" not in json.dumps(v.result).lower() and "power" not in json.dumps(v.result["coverage"]).lower()
    assert any(p.name == "transport_only.json" for p in v.folder.iterdir())
    assert yaml.safe_load((rd / "config.yaml").read_text()).get("damage") is None


# ---- the ISS preset through the GUI path reproduces the saved command-line run -----------------------------------------------
V5 = ROOT / "diagnostics/benchmark_v5/paper_stack_run/benchmark_paper_stack_skeleton_20261203-000947"


@pytest.mark.skipif(not V5.exists(), reason="saved v5 benchmark not present")
def test_iss_preset_through_the_gui_path_reproduces_the_saved_run_when_its_convergence_file_is_reused(runs_root):
    base = g.load_preset("iss")
    cfg = g.build_config(base, layers=[{**L} for L in base["cell"]["layers"]], bol=313.3)
    spec = dict(preset="iss", cfg=cfg, layer="coverglass", thicknesses=[5.0, 25.0, 50.0, 100.0, 200.0], requirement=263.17, unit="W/m2", area_m2=None, illustrative=True,
                labels=g.effective_labels({"spectrum": "simulated", "cell_stack": "simulated", "bol_power": "simulated"}, {"niel": "niel_proton_GaAs_SYNTHETIC.csv"}),
                names={}, mode="simplified", exports={}, mulassis_rows=[], conv={"csv": str(V5 / "convergence.csv")}, transport_only=False)
    rd = g.new_run_dir()
    g.run_analysis(spec, rd)
    v, saved = g.load_view(rd), g.load_view(V5)
    pd.testing.assert_frame_equal(v.table, saved.table, check_exact=False, rtol=1e-9)
    assert v.result["agreement"] == saved.result["agreement"] and v.result["methods"]["csda"]["selected"] == saved.result["methods"]["csda"]["selected"]
    assert v.unit_label == "W/m²" and "per m² of cell" in v.unit_note and saved.unit_label == "W"          # the saved run did not record the basis, so it says so
    assert set(g.headline(v)["synthetic"]) >= {"niel_proton_GaAs_SYNTHETIC.csv", "degradation_SYNTHETIC.csv"}
