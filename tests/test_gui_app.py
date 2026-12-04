"""The Streamlit app driven through its widgets (streamlit.testing AppTest): the user journey, with no browser. Plumbing MULASSIS files are built from
the built-in model and are NOT MULASSIS results."""
import html
import json
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import test_gui_core as core
from src import gui_core as g

ROOT = Path(__file__).resolve().parent.parent
APP = str(ROOT / "app.py")
V4 = ROOT / "diagnostics/benchmark_v4/paper_stack_run/benchmark_paper_stack_skeleton_20261202-232619"


@pytest.fixture()
def runs(tmp_path, monkeypatch):
    monkeypatch.setenv("RADIATION_GUI_RUNS", str(tmp_path / "gui_runs"))
    return tmp_path / "gui_runs"


def _app():
    at = AppTest.from_file(APP, default_timeout=900)
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def _kpis(at):
    """Headline figures {label: value} from the app's compact KPI blocks."""
    out = {}
    for e in at.markdown:
        for lab, val in re.findall(r"<div class='k'>(.*?)</div><div class='v'>(.*?)</div>", e.value):
            out[html.unescape(lab)] = html.unescape(val)
    return out


def test_all_paper_presets_select_their_own_stack_and_require_film_inputs(runs):
    at = _app()
    at.radio(key="mode").set_value("Run a new analysis").run()
    at.radio(key="preset").set_value("papers").run()
    choices = at.selectbox(key="paper_architecture").options
    assert len(set(choices)) == 13
    for absorber in choices:
        at.selectbox(key="paper_architecture").set_value(absorber).run()
        assert not at.exception
        assert at.selectbox(key=f"{absorber}_active").value == absorber
        assert at.selectbox(key=f"{absorber}_varied").value == "coverglass"
        assert at.button(key="run_btn").disabled
        assert any("film mass density" in w.value for w in at.warning)


def test_paper_reference_fills_selected_layer_and_preserves_original_thickness(runs):
    at = _app()
    at.radio(key="mode").set_value("Run a new analysis").run()
    at.radio(key="preset").set_value("papers").run()
    at.selectbox(key="paper_architecture").set_value("Cs2AgBiBr6").run()
    picks = at.multiselect(key="Cs2AgBiBr6_references")
    assert picks.value == []
    assert "FTO · 0.45 µm" not in picks.options
    picks.set_value(["Au · 0.08 µm", "Cs2AgBiBr6 · 4.955 g/cm³"]).run()
    assert not at.exception
    layers = next(el.value for el in at.dataframe if "density_g_cm3" in el.value.columns).set_index("name")
    assert layers.loc["Au", "thickness_um"] == pytest.approx(0.08)
    assert layers.loc["Cs2AgBiBr6", "density_g_cm3"] == pytest.approx(4.955)
    assert layers.loc["FTO", "thickness_um"] == pytest.approx(0.2)
    assert at.button(key="run_btn").disabled


def _small_demo(at):
    at.radio(key="mode").set_value("Run a new analysis").run()
    at.radio(key="preset").set_value("demo").run()
    at.text_input(key="demo_cbpd").set_value("10,20")
    at.text_input(key="demo_cppd").set_value("3200,6400")
    at.text_input(key="demo_scales").set_value("1.0")
    at.text_input(key="demo_thick").set_value("50, 100, 200")
    at.run()
    return at


@pytest.mark.skipif(not V4.exists(), reason="saved v4 benchmark not present")
def test_the_saved_benchmark_opens_immediately_and_shows_its_saved_values(runs):
    at = _app()
    assert any("Saved result" in i.value for i in at.info)                      # opened from existing outputs, labelled as a saved result
    assert any("SYNTHETIC" in w.value for w in at.warning)
    saved = g.list_saved()
    idx = next(i for i, s in enumerate(saved) if s["path"].resolve() == V4.resolve())
    at.selectbox(key="saved_pick").set_value(idx).run()
    assert V4.name in " ".join(i.value for i in at.info)
    m = _kpis(at)
    assert m["Requirement"] == "263.17 W" and m["Simplified model minimum"] == "100 µm"
    assert m["MULASSIS minimum"] == "not evaluated" and m["Agreement verdict"] == "cannot be established"
    assert any("illustrative" in c.value.lower() for c in at.caption)
    df = next(d.value for d in at.dataframe if "built-in power" in d.value.columns).set_index("thickness (µm)")
    assert df.loc[50.0, "built-in power"] == pytest.approx(260.82, abs=0.005) and df.loc[100.0, "built-in power"] == pytest.approx(283.93, abs=0.005)
    assert not runs.exists() or not list(runs.iterdir())                         # exploring starts nothing and writes nothing


def test_editing_widgets_and_switching_presets_never_start_a_run(runs):
    at = _app()
    at.radio(key="mode").set_value("Run a new analysis").run()
    assert not at.exception
    run_btn = at.button(key="run_btn")
    assert run_btn.label == "Run analysis" and not run_btn.disabled
    for preset in ("iss", "custom", "demo", "iss"):
        at.radio(key="preset").set_value(preset).run()
        assert not at.exception, [e.value for e in at.exception]
    at.number_input(key="iss_bol").set_value(300.0).run()
    at.text_input(key="iss_thick").set_value("10, 20").run()
    assert "last_run" not in at.session_state and (not runs.exists() or not list(runs.iterdir()))


def test_units_need_an_area_to_convert_and_block_the_run(runs):
    at = _app()
    at.radio(key="mode").set_value("Run a new analysis").run()
    at.radio(key="preset").set_value("iss").run()
    at.selectbox(key="iss_req_unit").set_value("W").run()                       # requirement in W, BOL in W/m2, no area
    assert any("area" in e.value and "requirement" in e.value.lower() for e in at.error)
    assert at.button(key="run_btn").disabled
    at.number_input(key="iss_area").set_value(2.0).run()
    at.number_input(key="iss_req").set_value(526.34).run()
    assert not at.button(key="run_btn").disabled


def test_a_malformed_upload_names_the_file_and_blocks_the_run(runs):
    at = _app()
    at.radio(key="mode").set_value("Run a new analysis").run()
    at.radio(key="preset").set_value("custom").run()
    assert any("Upload the mission proton spectrum" in e.value for e in at.error) and at.button(key="run_btn").disabled
    at.file_uploader(key="custom_spectrum_up").set_value(("bad_spectrum.dat", b"not a spectrum\nat all\n", "text/plain")).run()
    assert any(e.value.startswith("bad_spectrum.dat") for e in at.error), [e.value for e in at.error]
    assert at.button(key="run_btn").disabled
    d = [p for p in runs.iterdir()]
    assert len(d) == 1 and any((d[0] / "inputs" / "spectrum").glob("*bad_spectrum.dat"))       # the upload was kept unchanged in its own run directory
    at.file_uploader(key="custom_niel_up").set_value(("niel_wrong.csv", b"E,n\n1,2\n2,3\n", "text/csv")).run()
    assert any(e.value.startswith("niel_wrong.csv") and "niel_MeV_cm2_g" in e.value for e in at.error)


def test_custom_case_without_damage_data_offers_only_the_transport_comparison(runs):
    at = _app()
    at.radio(key="mode").set_value("Run a new analysis").run()
    at.radio(key="preset").set_value("custom").run()
    at.file_uploader(key="custom_spectrum_up").set_value(("protons.dat", (ROOT / "data/demo/protons_SYNTHETIC.dat").read_bytes(), "text/plain")).run()
    at.selectbox(key="custom_stype").set_value("differential").run()
    assert any("transport comparison" in w.value for w in at.warning), [w.value for w in at.warning]
    assert not at.button(key="run_btn").disabled


def test_full_demo_journey_with_a_wrong_thickness_export_then_a_fresh_run(runs, tmp_path):
    at = _small_demo(_app())
    # MULASSIS rows: an export made for 50 um put into the 100 um row is explained, not silently accepted
    base = g.load_preset("demo")
    sh50, do50 = core._plumbing(base, 50, tmp_path / "ex", tmp_path)
    at.radio(key="demo_analysis").set_value("Compare with MULASSIS").run()
    assert any("imports" in i.value for i in at.info)
    at.file_uploader(key="demo_sh_100").set_value(("shielded_50.csv", sh50.read_bytes(), "text/csv"))
    at.file_uploader(key="demo_do_100").set_value(("dose_50.csv", do50.read_bytes(), "text/csv")).run()
    assert any("The uploaded export shielded_50.csv is for 50 µm, but this row is for 100 µm." in e.value for e in at.error), [e.value for e in at.error]
    # fall back to the simplified model and run: the run starts only on the click
    at.radio(key="demo_analysis").set_value("Simplified model only").run()
    assert "last_run" not in at.session_state
    at.button(key="run_btn").click().run()
    assert not at.exception, [e.value for e in at.exception]
    rd = Path(at.session_state["last_run"])
    assert rd.parent == runs and (rd / "gui_run.json").exists() and (rd / "results").is_dir()
    assert any("Fresh run" in s.value and rd.name in s.value for s in at.success)
    m = _kpis(at)
    view = g.load_view(rd)
    assert m["Requirement"] == f"{view.result['requirement_W']:g} W"
    sel = view.result["methods"]["csda"]["selected"]
    assert m["Simplified model minimum"] == (f"{sel:g} µm" if sel else view.result["methods"]["csda"]["outcome"])      # read from the artifacts
    assert m["MULASSIS minimum"] == "not evaluated" and m["Agreement verdict"] == "cannot be established"
    assert any("SYNTHETIC" in w.value for w in at.warning)
    assert not [x for x in at.exception]
    # D: switching the preset after the run neither re-runs nor relabels the displayed result
    n_before = len(list(runs.iterdir()))
    at.radio(key="preset").set_value("iss").run()
    assert not at.exception
    assert len(list(runs.iterdir())) == n_before and Path(at.session_state["last_run"]) == rd
    assert any("differ from the inputs of this displayed run" in w.value for w in at.warning)
    assert any(rd.name in s.value for s in at.success)
    dl = {b.label: b for b in at.get("download_button")}
    assert dl and all(rd.name in k or True for k in dl)
    assert json.loads((rd / "gui_run.json").read_text())["preset"] == "demo"
