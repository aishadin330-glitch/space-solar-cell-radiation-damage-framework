"""Benchmark command: convergence data, uncertainty handling and verdicts. Synthetic demo inputs; MULASSIS-style files are built
from the built-in model to test plumbing only (they are NOT MULASSIS results)."""
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from src import benchmark, config, convergence, decision, degrade, transport
from src.run_pipeline import _sha, run, set_path

ROOT = Path(__file__).resolve().parent.parent
TS = [50, 100, 200]
COMMON = ["--layer", "coverglass", "--thicknesses", "50,100,200", "--illustrative", "--stopping-scales", "1.0"]


def _cfg(t=None):
    c = config.load(ROOT / "mission.yaml")
    if t is not None:
        set_path(c, "cell.layers.coverglass.thickness_um", float(t))
    return c


def _bench(args, out):
    return benchmark.main([str(ROOT / "mission.yaml"), *COMMON, "--out-dir", str(out), *args])


@pytest.fixture(scope="module")
def bench(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("bench")
    p = {t: run(benchmark.as_csda(_cfg(t)), tmp / f"pre{t}")["eol_power_W"] for t in (50, 200)}
    req = round((p[50] + p[200]) / 2, 3)          # between the thinnest and thickest candidate
    res = _bench(["--requirement-W", str(req), "--make-convergence", "--conv-bpd", "10,20", "--conv-ppd", "3200,6400"], tmp / "out")
    folder = next((tmp / "out").glob("benchmark_*"))
    return {"tmp": tmp, "req": req, "res": res, "folder": folder, "conv": folder / "convergence.csv"}


def _again(bench, name, conv_df, extra=()):
    d = bench["tmp"] / name
    d.mkdir(exist_ok=True)
    f = d / "convergence.csv"
    conv_df.to_csv(f, index=False)
    return _bench(["--requirement-W", str(bench["req"]), "--convergence-csv", str(f), *extra], d / "out")


def test_outputs_exist_and_machine_readable_result_is_complete(bench):
    f = bench["folder"]
    for name in ("benchmark.json", "benchmark.csv", "benchmark.md", "convergence.csv"):
        assert (f / name).exists()
    j = json.loads((f / "benchmark.json").read_text())
    assert j["requirement_is_illustrative"] is True and j["requirement_W"] == bench["req"]
    assert j["synthetic_inputs"]                                   # the demo NIEL/degradation files say SYNTHETIC
    assert j["methods"]["csda"]["available"] and not j["methods"]["mulassis"]["available"]
    assert j["agreement"]["verdict"] == "cannot be established" and "MULASSIS" in j["agreement"]["reason"]
    assert "SYNTHETIC" in (f / "benchmark.md").read_text()
    assert "Agreement: cannot be established" in (f / "benchmark.md").read_text()


def test_numerical_variation_is_read_from_the_saved_sweep(bench):
    conv = pd.read_csv(bench["conv"])
    df = pd.read_csv(bench["folder"] / "benchmark.csv")
    for _, row in df.iterrows():
        g = conv[conv.thickness_um == row.thickness_um]
        nom = g[(g.bins_per_decade == 10) & (g.points_per_decade == 6400)].power_W.iloc[0]
        assert row.csda_u_numeric_W == pytest.approx(np.abs(g.power_W - nom).max())
        assert row.csda_power_W == pytest.approx(nom, abs=1e-6)       # nominal row reproduces the fresh run


def _statuses(res):
    return {float(k): v for k, v in res["methods"]["csda"]["statuses"].items()}


def test_missing_rows_for_a_thickness_make_it_unresolved_and_visible(bench):
    conv = pd.read_csv(bench["conv"])
    res = _again(bench, "missing", conv[conv.thickness_um != 100])
    st = _statuses(res)
    assert st[100]["status"] == "unresolved" and "no convergence rows" in st[100]["reason"]
    full = _statuses(bench["res"])
    if full[50]["status"] == "fail":                               # a thinner fail + an unresolved middle candidate: no definitive minimum
        assert res["methods"]["csda"]["outcome"] == "unresolved" and res["methods"]["csda"]["selected"] is None
        assert "100 um is unresolved" in res["methods"]["csda"]["reason"]


def test_rows_computed_for_a_different_case_are_rejected(bench):
    conv = pd.read_csv(bench["conv"])
    conv["case_fingerprint"] = "0123456789abcdef"
    st = _statuses(_again(bench, "otherfp", conv))
    assert all(v["status"] == "unresolved" and "different case" in v["reason"] for v in st.values())


def test_stale_convergence_data_is_rejected(bench):
    conv = pd.read_csv(bench["conv"])
    nominal = (conv.bins_per_decade == 10) & (conv.points_per_decade == 6400)
    conv.loc[nominal, "power_W"] += 0.01                           # the saved nominal no longer reproduces the fresh run
    st = _statuses(_again(bench, "stale", conv))
    assert all(v["status"] == "unresolved" and "STALE" in v["reason"] for v in st.values())


def test_sweep_must_vary_both_axes(bench):
    conv = pd.read_csv(bench["conv"])
    st = _statuses(_again(bench, "oneaxis", conv[conv.bins_per_decade == 10]))
    assert all("does not vary both" in v["reason"] for v in st.values())


def test_thickness_rows_must_match_the_candidates(bench):
    conv = pd.read_csv(bench["conv"])
    conv.loc[conv.thickness_um == 100, "thickness_um"] = 101.0     # rows for another thickness
    assert "no convergence rows" in _statuses(_again(bench, "shifted", conv))[100]["reason"]


def test_convergence_module_refuses_a_changed_configuration(bench):
    conv = pd.read_csv(bench["conv"])
    cfg = _cfg()
    u, why = convergence.numeric_variation(conv, cfg, "coverglass", 100.0, float(conv[(conv.thickness_um == 100) & (conv.bins_per_decade == 10) & (conv.points_per_decade == 6400)].power_W.iloc[0]))
    assert u is not None and why == ""
    cfg["cell"]["layers"][2]["density_g_cm3"] = 5.0                # a non-varied layer changed
    assert convergence.numeric_variation(conv, cfg, "coverglass", 100.0, 0.0)[0] is None
    cfg = _cfg()
    cfg["array"]["bol_power_W"] = 200.0                            # BOL is part of the case too (power = BOL x factor)
    assert "different case" in convergence.numeric_variation(conv, cfg, "coverglass", 100.0, 0.0)[1]


def test_a_convergence_file_is_required(bench):
    with pytest.raises(SystemExit):
        _bench(["--requirement-W", "84"], bench["tmp"] / "noconv")


# ---- MULASSIS branch (plumbing files) ---------------------------------------------------------------------------------
def _export(tmp, extra_header=""):
    """MULASSIS-format exports built from the built-in model for each candidate; returns the directory."""
    root = tmp / ("ml" + str(abs(hash(extra_header))))
    for t in TS:
        cfg = _cfg(t)
        folder = tmp / f"exp_csda_{t}"
        if not folder.exists():
            run(benchmark.as_csda(cfg), folder)
        s = pd.read_csv(folder / "spectra_proton.csv")
        sha = _sha(cfg["mission"]["spectra"][0]["file"])
        head = transport.import_header(cfg, "proton", f"R{t}", sha, "1e6", "plumbing-test")
        d = root / f"t{t}"
        d.mkdir(parents=True, exist_ok=True)
        (d / "shielded_proton.csv").write_text(head + extra_header + "energy_MeV,diff_fluence_cm2_MeV\n"
                                               + "".join(f"{e:.8e},{v:.8e}\n" for e, v in zip(s.energy_MeV, s.phi_shielded_active)))
        dose_head = "".join(line + "\n" for line in head.splitlines() if line[2:].split(":")[0] in ("run_id", "stack", "incident_spectrum_sha256_16"))
        (d / "dose_by_layer.csv").write_text(dose_head + pd.read_csv(folder / "dose_by_layer.csv").to_csv(index=False))
    return root


def test_unknown_damage_uncertainty_is_unresolved_never_zero(bench):
    ml_dir = _export(bench["tmp"], "# relative_stat_uncertainty_fluence: 0.01\n")      # fluence uncertainty only
    res = _bench(["--requirement-W", str(bench["req"]), "--convergence-csv", str(bench["conv"]), "--mulassis-dir", str(ml_dir),
                  "--conv-bpd", "10,20"], bench["tmp"] / "ml_unknown")
    m = res["methods"]["mulassis"]
    assert m["available"] and all(v["status"] == "unresolved" and "unknown" in v["reason"] for v in m["statuses"].values())
    assert m["outcome"] == "unresolved" and m["selected"] is None
    assert res["agreement"]["verdict"] == "cannot be established"
    df = pd.read_csv(next((bench["tmp"] / "ml_unknown").glob("benchmark_*")) / "benchmark.csv")
    assert df.mulassis_u_stat_dd_W.isna().all()                    # unknown, not 0.0
    assert (df.mulassis_rel_unc_fluence == 0.01).all()             # recorded, but NOT used as a damage uncertainty


def test_damage_uncertainty_is_propagated_through_the_degradation_curve(bench):
    ml_dir = _export(bench["tmp"], "# relative_stat_uncertainty_dd: 0.05\n")
    res = _bench(["--requirement-W", str(bench["req"]), "--convergence-csv", str(bench["conv"]), "--mulassis-dir", str(ml_dir),
                  "--conv-bpd", "10,20"], bench["tmp"] / "ml_known")
    df = pd.read_csv(next((bench["tmp"] / "ml_known").glob("benchmark_*")) / "benchmark.csv")
    deg = degrade.load_degradation(_cfg()["damage"]["degradation_file"])
    for _, r in df.iterrows():
        assert r.mulassis_u_stat_dd_W == pytest.approx(decision.power_u_from_dd(deg, r.mulassis_dd_MeV_g, 0.05, 100.0))
        assert r.mulassis_u_stat_dd_W > 0
    assert all("unknown" not in v["reason"] for v in res["methods"]["mulassis"]["statuses"].values())
    assert res["agreement"]["verdict"] in ("agree", "agree at nominal settings only", "disagree", "cannot be established")


def _powers(bench):
    df = pd.read_csv(bench["folder"] / "benchmark.csv").set_index("thickness_um")
    return df.csda_power_W


def _partial(bench, name, keep, req=None, make_bad=None):
    """MULASSIS-format plumbing exports for the thicknesses in `keep` only."""
    ml = _export(bench["tmp"], f"# relative_stat_uncertainty_dd: 0.01\n# note: {name}\n")
    for t in TS:
        if t not in keep:
            shutil.rmtree(ml / f"t{t}")
    if make_bad:
        make_bad(ml)
    res = _bench(["--requirement-W", str(req if req is not None else bench["req"]), "--convergence-csv", str(bench["conv"]),
                  "--mulassis-dir", str(ml), "--conv-bpd", "10,20"], bench["tmp"] / name)
    return res, next((bench["tmp"] / name).glob("benchmark_*"))


def test_a_single_genuine_looking_export_is_processed_and_a_missing_thinner_candidate_leaves_the_minimum_unresolved(bench):
    res, folder = _partial(bench, "only100", keep=[100])
    m = res["methods"]["mulassis"]
    assert m["available"] and m["coverage"]["valid"] == [100] and sorted(m["coverage"]["missing"]) == [50, 200]
    assert m["statuses"]["50"]["status"] == "unresolved" and "no result for this thickness" in m["statuses"]["50"]["reason"]
    assert m["statuses"]["100"]["status"] in ("pass", "fail")              # the supplied thickness is judged on its own numbers
    assert m["outcome"] == "unresolved" and m["selected"] is None          # 50 um could still be the minimum
    assert "50 um is unresolved" in m["reason"]
    assert res["agreement"]["verdict"] == "cannot be established"
    # saved in all three reports, with the per-thickness spectrum comparison
    df = pd.read_csv(folder / "benchmark.csv").set_index("thickness_um")
    assert df.loc[100, "mulassis_power_W"] > 0 and pd.isna(df.loc[50, "mulassis_power_W"])
    assert df.loc[100, "spec_total_ratio"] == pytest.approx(1.0, rel=0.05)    # plumbing export derived from the built-in model
    assert (folder / "spectrum_comparison_t100.csv").exists() and not (folder / "spectrum_comparison_t50.csv").exists()
    md = (folder / "benchmark.md").read_text()
    assert "valid [100.0]" in md and "proton spectrum entering the active layer" in md
    assert json.loads((folder / "benchmark.json").read_text())["methods"]["mulassis"]["spectrum_comparison"]["100"]["total_ratio"] > 0


def test_a_missing_thicker_candidate_cannot_invalidate_an_established_minimum(bench):
    p = _powers(bench)
    req = round((p[50] + p[100]) / 2, 3)                                   # 50 fails, 100 passes, by far more than the uncertainties
    res, _ = _partial(bench, "no200", keep=[50, 100], req=req)
    m = res["methods"]["mulassis"]
    assert m["statuses"]["50"]["status"] == "fail" and m["statuses"]["100"]["status"] == "pass"
    assert m["statuses"]["200"]["status"] == "unresolved" and m["outcome"] == "selected" and m["selected"] == 100
    assert m["ignored_unresolved_thicker"] == [200]


def test_a_malformed_export_is_rejected_for_that_thickness_visibly_and_does_not_crash_the_study(bench):
    def corrupt(ml):
        f = ml / "t100" / "shielded_proton.csv"
        f.write_text("".join(ln for ln in f.read_text().splitlines(True) if not ln.startswith("# stack:")))   # required header field removed
    res, folder = _partial(bench, "bad100", keep=TS, make_bad=corrupt)
    m = res["methods"]["mulassis"]
    assert "100" in m["coverage"]["rejected"] and "missing header fields" in m["coverage"]["rejected"]["100"]
    assert m["statuses"]["100"]["status"] == "unresolved" and "export rejected" in m["statuses"]["100"]["reason"]
    assert m["coverage"]["valid"] == [50, 200] and m["outcome"] == "unresolved"       # 100 sits between: the minimum cannot be fixed
    assert "rejected export at 100" in (folder / "benchmark.md").read_text()


def test_no_valid_export_at_all_makes_mulassis_unavailable_with_the_reasons(bench):
    ml = bench["tmp"] / "empty_ml"
    (ml / "t100").mkdir(parents=True)                                       # a directory with nothing in it
    res = _bench(["--requirement-W", str(bench["req"]), "--convergence-csv", str(bench["conv"]), "--mulassis-dir", str(ml), "--conv-bpd", "10,20"],
                 bench["tmp"] / "none_valid")
    m = res["methods"]["mulassis"]
    assert not m["available"] and "100" in m["coverage"]["rejected"] and "no valid export" in m["reason"]


def test_import_mode_starting_config_cannot_mislabel_the_csda_branch(bench):
    """A config that starts in import mode must still produce genuine CSDA numbers in the 'csda' columns."""
    ml_dir = _export(bench["tmp"], "# relative_stat_uncertainty_dd: 0.05\n")
    d = yaml.safe_load((ROOT / "mission.yaml").read_text())
    for sp in d["mission"]["spectra"]:
        sp["file"] = str(ROOT / sp["file"])
    d["damage"]["niel_files"]["proton"] = str(ROOT / d["damage"]["niel_files"]["proton"])
    d["damage"]["degradation_file"] = str(ROOT / d["damage"]["degradation_file"])
    d["run"]["output_dir"] = str(bench["tmp"] / "imp_start_out")
    d["transport"]["mode"] = "import"
    d["transport"]["import"] = {"shielded_spectra": {"proton": str(ml_dir / "t100" / "shielded_proton.csv")},
                                "dose_by_layer": str(ml_dir / "t100" / "dose_by_layer.csv")}
    yml = bench["tmp"] / "start_import.yaml"
    yml.write_text(yaml.safe_dump(d))
    assert config.load(yml)["transport"]["mode"] == "import"
    res = benchmark.main([str(yml), *COMMON, "--requirement-W", str(bench["req"]), "--convergence-csv", str(bench["conv"])])
    bdir = next((bench["tmp"] / "imp_start_out").glob("benchmark_*"))
    df = pd.read_csv(bdir / "benchmark.csv")
    ref = run(benchmark.as_csda(_cfg(100)), bench["tmp"] / "ref100")
    assert df[df.thickness_um == 100].csda_power_W.iloc[0] == pytest.approx(ref["eol_power_W"], rel=1e-12)
    for t in ("50", "100", "200"):
        resolved = yaml.safe_load((bdir / f"csda_t{t}" / "resolved_config.yaml").read_text())
        assert resolved["transport"]["mode"] == "csda" and "import" not in resolved["transport"]


# ---- agreement verdict -------------------------------------------------------------------------------------------------
def _m(outcome, sel=None, robust=True, available=True, reason="r"):
    return {"available": available, "outcome": outcome, "selected": sel, "reason": reason, "scenario_robust": robust}


def test_agreement_verdicts():
    v = decision.agreement_verdict
    assert v(_m("selected", 100), _m("selected", 100))[0] == "agree"
    assert v(_m("selected", 100, robust=False), _m("selected", 100))[0] == "agree at nominal settings only"
    assert v(_m("selected", 100), _m("selected", 200))[0] == "disagree"
    assert v(_m("selected", 100), _m("unresolved"))[0] == "cannot be established"
    assert v(_m("selected", 100), {"available": False, "reason": "no export"})[0] == "cannot be established"
    assert v(_m("none passes"), _m("none passes"))[0] == "agree"
    assert v(_m("none passes"), _m("selected", 50))[0] == "cannot be established"
