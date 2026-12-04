"""SCAPS link (definition builder, IV reader, runner) and the spectrum -> trap-density chain. The defect chain is an ESTIMATE (NRT from SR-NIEL), not SRIM: these tests
pin its arithmetic and units, not its physics."""
import re
import sys
import textwrap
from pathlib import Path

import numpy as np
import pytest

from src import defects, niel, scaps_link as sl

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "diagnostics" / "scaps_v1"))
import cell_inputs as ci  # noqa: E402


# ------------------------------------------------------------------------------------------------------------- definition builder
def _def(**kw):
    layers, ifs = ci.stack(**kw)
    back, front = ci.contacts()
    return sl.build_def(layers, ifs, back, front).replace("\r", "")


def test_build_def_writes_the_paper_stack_in_si_units_back_to_front():
    t = _def(perovskite_nm=450, perovskite_nt=5e16)
    assert [m.group(1) for m in re.finditer(r"^name : (\S+)", t, re.M)] == ["graphene", "2DRP", "MoS2"]
    assert t.count("\nlayer\n") == 3 and t.count("interface properties") == 2
    assert re.findall(r"^d : (\S+) \[m\]", t, re.M) == ["2.500000e-08", "4.500000e-07", "3.000000e-08"]          # nm -> m
    nt = re.findall(r"^Nt\(uniform\) :\s+(\S+)", t, re.M)
    assert float(nt[1]) == pytest.approx(5e16 * 1e6) and float(nt[2]) == pytest.approx(9e18 * 1e6)            # cm^-3 -> m^-3
    assert re.findall(r"^sigma_n : (\S+)", t, re.M)[1] == "1.000e-21"                                           # 1e-17 cm2 -> 1e-21 m2
    assert re.findall(r"^N : (\S+)", t, re.M) == ["1.000e+14", "1.000e+14"]                                      # 1e10 cm-2 -> 1e14 m-2
    assert re.findall(r"^Fi_m :\s+(\S+)", t, re.M) == ["5.200000", "4.400000"]                                   # Au back, FTO front
    mu = re.findall(r"^mu_n :\s+(\S+)", t, re.M)
    assert float(mu[1]) == pytest.approx(1.76e-3 * 1e-4) and float(mu[2]) == pytest.approx(40 * 1e-4)          # cm2/Vs -> m2/Vs


def test_build_def_trap_level_cross_section_and_absorption_are_settable_and_counts_must_match():
    t = _def(trap_sigma=1e-15, trap_et=0.795, alpha0=2e5, perovskite_nm=600)
    assert re.findall(r"^sigma_n : (\S+)", t, re.M)[1] == "1.000e-19" and re.findall(r"^Et :\s+(\d\.\d{3})\s", t, re.M)[1] == "0.795"
    assert re.findall(r"^absorption model A, value of parameter 1 :\s+(\S+)", t, re.M)[1] == "2.000000e+05"
    layers, ifs = ci.stack()
    with pytest.raises(ValueError, match="one interface"):
        sl.build_def(layers, ifs[:1], *ci.contacts()[:2])


def test_iv_script_sets_everything_the_paper_states_and_one_save_per_density():
    s = sl.iv_script("x.def", "x", [("a", 1e14), ("b", 2e14)], rs=4.0, rsh=1e3, temperature=300)
    assert "set external.Rs 4" in s and "set external.Rsh 1000" in s and "action workingpoint.temperature 300" in s and "action spectrumfile AM0.spe" in s
    assert s.count("calculate singleshot") == 2 and "save results.iv x_a.iv" in s and "set layer2.defect1.Ntotal 1.000000e+14" in s


def test_iv_script_sets_the_temperature_after_clear_actions_which_would_reset_it():
    s = sl.iv_script("x.def", "x", temperature=290).splitlines()
    assert s.index("action workingpoint.temperature 290") > s.index("clear actions")


# ------------------------------------------------------------------------------------------------------------- IV reader and runner
_IV = textwrap.dedent("""\
    SCAPS output
    Incident power on solar cell structure\t  136.0401\tmW/cm2

    solar cell parameters deduced from calculated IV-curve:
    Voc =\t    1.140072\tVolt
    Jsc =\t   15.22206229\tmA/cm2
    FF =\t   36.0387\t%
    eta =\t    4.5974\t%
    """)


def test_read_iv_takes_scapss_own_summary_and_refuses_a_failed_run(tmp_path):
    f = tmp_path / "a.iv"
    f.write_text(_IV, encoding="latin-1")
    r = sl.read_iv(f)
    assert r["Voc_V"] == pytest.approx(1.140072) and r["Jsc_mA_cm2"] == pytest.approx(15.22206229) and r["FF"] == pytest.approx(0.360387)
    assert r["Pmax_mW_cm2"] == pytest.approx(0.045974 * 136.0401)                                              # eta x incident power
    g = tmp_path / "b.iv"
    g.write_text(_IV.replace("Voc =", "Vx ="), encoding="latin-1")
    with pytest.raises(ValueError, match="did not reach Voc"):
        sl.read_iv(g)


def test_run_scaps_waits_for_the_result_files_then_closes_the_program_and_times_out(tmp_path):
    script = tmp_path / "fake.py"
    script.write_text("import sys, time, pathlib\npathlib.Path('out.txt').write_text('x')\ntime.sleep(60)\n")        # writes the result, then stays open like SCAPS
    dt = sl.run_scaps(sys.executable, script, tmp_path, ["out.txt"], timeout=30, settle=0.2)
    assert dt < 20 and (tmp_path / "out.txt").exists()
    never = tmp_path / "never.py"
    never.write_text("import time\ntime.sleep(60)\n")
    with pytest.raises(TimeoutError):
        sl.run_scaps(sys.executable, never, tmp_path, ["missing.txt"], timeout=2, settle=0.2)


@pytest.mark.skipif(not (sl.SCAPS_HOME / "scaps3312.exe").exists(), reason="SCAPS 3.3.12 is not installed")
def test_scaps_reproduces_the_saved_table1_baseline_cell(tmp_path):
    exe = sl.prepare_scaps_copy(tmp_path / "scaps")
    work = exe.parent
    (work / "def" / "t.def").write_text(sl.build_def(*ci.stack(450, 5e16), *ci.contacts()), encoding="latin-1", newline="")
    (work / "script" / "t.script").write_text(sl.iv_script("t.def", "t", rs=4.0, rsh=1e3, temperature=300), encoding="latin-1")
    sl.run_scaps(exe, work / "script" / "t.script", work, ["results/t_base.iv"], timeout=240)
    r = sl.read_iv(work / "results" / "t_base.iv")
    assert r["Pin_mW_cm2"] == pytest.approx(136.04, abs=0.05)                  # SCAPS's AM0 file equals the paper's 1360.4 W/m2
    assert r["Voc_V"] == pytest.approx(1.140, abs=0.02) and r["Jsc_mA_cm2"] == pytest.approx(15.22, abs=0.3)      # saved baseline (paper: 5.17 % / 1.24 V, not reproduced exactly)


# ------------------------------------------------------------------------------------------------------------- spectrum -> vacancies -> trap density
TAB = niel.load_niel(ROOT / "diagnostics" / "srniel" / "srniel_total_srimEd.csv")
MAT, RHO, T_CM = "ThMA2MA2Pb3I10", 1.85, 0.6e-4


def test_mass_weighted_threshold_energies_of_the_two_sets():
    assert defects.mass_weighted_ed(MAT, defects.ED_SETS["SRIM"]) == pytest.approx(25.08, abs=0.02)
    assert defects.mass_weighted_ed(MAT, list(defects.ED_SETS.values())[1]) == pytest.approx(9.39, abs=0.02)


def test_thin_damage_energy_is_niel_times_areal_mass_and_track_equals_it_when_the_proton_barely_slows():
    E = np.array([1.0, 3.0, 30.0])
    thin = defects.damage_energy(E, TAB, MAT, RHO, T_CM, "thin")
    assert thin == pytest.approx(niel.niel_at(E, TAB)[0] * RHO * T_CM)
    assert defects.damage_energy(E, TAB, MAT, RHO, T_CM, "track") == pytest.approx(thin, rel=0.02)
    low = np.array([0.02, 0.05])
    assert (defects.damage_energy(low, TAB, MAT, RHO, T_CM, "track") >= defects.damage_energy(low, TAB, MAT, RHO, T_CM, "thin") * 0.999).all()   # stopping protons leave more
    with pytest.raises(ValueError):
        defects.damage_energy(E, TAB, MAT, RHO, T_CM, "other")


def test_stopping_proxy_is_much_larger_than_the_bethe_fallback_below_half_an_mev_and_close_above():
    from src import materials
    E = np.array([0.05, 0.1, 1.0, 10.0])
    ratio = defects.stopping_proxy(E, MAT) / materials.stopping_power(E, MAT)
    assert ratio[0] > 3 and ratio[1] > 2 and 0.7 < ratio[2] < 1.0 and 0.7 < ratio[3] < 1.0


def test_vacancies_and_trap_density_units():
    # 25 eV mass-weighted Ed: 10 eV damage energy -> 0.8*10/(2*25) = 0.16 vacancies; x3 kappa
    assert defects.vacancies_per_proton(10e-6, 25.0) == pytest.approx(0.16) and defects.vacancies_per_proton(10e-6, 25.0, kappa=3) == pytest.approx(0.48)
    # 1e9 cm-2 protons x 2 vacancies / 6e-5 cm = 3.33e13 cm-3; survival 0.1 scales it; the bin width must NOT be applied again
    assert defects.trap_density([5e8, 5e8], [2.0, 2.0], 6e-5) == pytest.approx(1e9 * 2 / 6e-5)
    assert defects.trap_density([5e8, 5e8], [2.0, 2.0], 6e-5, survival=0.1) == pytest.approx(3.333e12, rel=1e-3)
    assert defects.trap_density([0.0], [5.0], 6e-5) == 0.0


@pytest.mark.skipif(not (sl.SCAPS_HOME / "scaps3312.exe").exists(), reason="SCAPS 3.3.12 is not installed")
def test_scaps_applies_a_trap_density_set_in_the_script_when_it_is_the_only_density_of_the_session(tmp_path):
    """Found 2026-12-03: a second density in the same SCAPS session silently returns the first result, so the response curve runs one session per density."""
    exe = sl.prepare_scaps_copy(tmp_path / "scaps")
    work = exe.parent
    (work / "def" / "n.def").write_text(sl.build_def(*ci.stack(600, 1e14), *ci.contacts()), encoding="latin-1", newline="")
    eta = {}
    for tag, nt in (("lo", 1e14), ("hi", 1e17)):
        (work / "script" / f"{tag}.script").write_text(sl.iv_script("n.def", tag, [("x", nt)], rs=4.0, rsh=1e3), encoding="latin-1")
        sl.run_scaps(exe, work / "script" / f"{tag}.script", work, [f"results/{tag}_x.iv"], timeout=240)
        eta[tag] = sl.read_iv(work / "results" / f"{tag}_x.iv")["eta_pct"]
    assert eta["hi"] < 0.5 * eta["lo"]                 # 1e17 cm-3 of 1e-17 cm2 traps costs more than half the efficiency; the saved values are 3.3 % vs 12.5 %


def test_response_curve_script_runs_one_scaps_session_per_density():
    src = (ROOT / "diagnostics" / "scaps_v1" / "response_curve.py").read_text(encoding="utf-8")
    assert "[(tag, nt)]" in src and "run_scaps(" in src and src.count("run_scaps(") == 1 and src.index("for (tag, nt), n in zip(dens, N_ADD)") < src.index("run_scaps(")
