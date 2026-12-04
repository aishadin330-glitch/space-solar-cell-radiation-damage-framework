from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src import damage, degrade, materials


def test_dd_hand_calculation():
    edges = np.array([1.0, 2.0, 4.0])            # dE = 1, 2 MeV
    phi = np.array([1e9, 5e8])                   # fluence 1e9, 1e9 cm^-2
    niel = np.array([2.0, 1.0])                  # MeV cm^2/g
    assert damage.dd_contributions(phi, edges, niel).sum() == pytest.approx(3e9)


def test_tid_hand_calculation():
    # 1e9 cm^-2 depositing 1 MeV each in 1 g/cm^2 -> 1e9*1.602e-13 J / 1e-3 kg
    assert damage.tid_gy(np.array([1e9]), np.array([1.0]), 1.0) == pytest.approx(0.1602176634)


def test_equivalent_fluence():
    assert damage.equivalent_fluence(6e9, 2.0) == pytest.approx(3e9)


def test_proton_range_in_water_matches_pstar():
    # NIST PSTAR CSDA range of a 10 MeV proton in water: 0.1230 g/cm^2
    assert materials.range_g_cm2(10.0, "H2O") == pytest.approx(0.1230, rel=0.04)


def test_slab_exit_consistent_with_range():
    R = materials.range_g_cm2(np.array([10.0]), "Si")[0]
    Eout = materials.slab_exit(np.array([10.0]), "Si", R / 2)[0]
    assert materials.range_g_cm2(Eout, "Si") == pytest.approx(R / 2, rel=0.02)
    assert materials.slab_exit(np.array([10.0]), "Si", 1.05 * R)[0] == 0.0


def test_degradation_limits(tmp_path):
    f = tmp_path / "d.csv"
    f.write_text("Dd_MeV_g,Isc,Voc,Pmax\n1e9,0.98,0.99,0.95\n1e11,0.9,0.95,0.7\n")
    t = degrade.load_degradation(f)
    assert degrade.remaining(t, 0)["Pmax"] == 1.0
    assert degrade.remaining(t, 1e9)["Pmax"] == pytest.approx(0.95)
    big = degrade.remaining(t, 1e15)
    assert big["Pmax"] == pytest.approx(0.7) and big["extrapolated"]
    assert all(degrade.remaining(t, d)[k] <= 1 for d in (1e5, 1e10) for k in degrade.FACTORS)


NO_VALID_MODEL = set()      # gold needed a PSTAR table (its Bethe fallback is negative below ~0.36 MeV); see test_bethe_fallback_refuses...


def test_every_material_has_a_valid_stopping_model_or_refuses():
    E = np.array([0.1, 0.3, 0.5, 1.0, 10.0, 100.0])
    for m in materials.FORMULAS:
        if m in NO_VALID_MODEL:
            with pytest.raises(materials.StoppingModelError):
                materials.stopping_power(E, m)
            continue
        S = materials.stopping_power(E, m)               # every energy, including the sqrt tail below 0.3 MeV
        assert np.all(np.isfinite(S)) and np.all(S > 0), m
        assert S[5] < S[4] < S[3]                        # falls with energy above 1 MeV


def test_range_is_monotone_below_0p3_MeV():
    E = np.array([0.02, 0.05, 0.1, 0.25, 0.3, 0.4, 1.0])
    R = materials.range_g_cm2(E, "SiO2")
    assert np.all(np.diff(R) > 0)                       # used to return the 0.3 MeV range for every E < 0.3 MeV


REFDIR = Path(__file__).resolve().parent.parent / "data" / "reference"
PSTAR = REFDIR / "pstar_SiO2.csv"
SRIM_DIGITIZED = REFDIR / "kareem_thaban_2025_fig7a_srim_projected_range_SiO2_DIGITIZED.csv"


TABLES = {"SiO2": "pstar_SiO2.csv", "Au": "pstar_Au.csv", "graphene": "pstar_graphite.csv"}


@pytest.mark.parametrize("material", list(TABLES))
def test_pstar_tables_are_internally_consistent(material):
    d = pd.read_csv(REFDIR / TABLES[material], comment="#")
    assert np.all(np.diff(d.energy_MeV) > 0) and np.all(np.diff(d.csda_g_cm2) > 0)
    assert np.all(np.abs(d.total - (d.electronic + d.nuclear)) / d.total < 0.002)        # each of these catches a different transcription slip
    assert np.all(np.abs(d.detour - d.projected_g_cm2 / d.csda_g_cm2) < 0.001)
    Et, St = d.energy_MeV.to_numpy(), d.total.to_numpy()
    x = np.geomspace(Et[0], Et[-1], 100000)
    S = np.exp(np.interp(np.log(x), np.log(Et), np.log(St)))
    R = np.interp(Et, x, np.concatenate([[0], np.cumsum(0.5 * (1 / S[1:] + 1 / S[:-1]) * np.diff(x))])) + d.csda_g_cm2[0]
    assert np.all(np.abs(R / d.csda_g_cm2 - 1)[Et >= 0.01] < 0.01)                       # CSDA range = integral of dE/S


@pytest.mark.parametrize("material", list(TABLES))
def test_tabulated_range_reproduces_pstar(material):
    d = pd.read_csv(REFDIR / TABLES[material], comment="#")
    R = materials.range_g_cm2(d.energy_MeV.to_numpy(), material)
    assert np.all(np.abs(R / d.csda_g_cm2.to_numpy() - 1) < 0.005)
    assert materials.stopping_source(material) == "NIST PSTAR table"
    assert materials.stopping_source("MoS2").startswith("Bethe")


@pytest.fixture
def bethe_only(monkeypatch):
    monkeypatch.setattr(materials, "_TABULATED", {})
    monkeypatch.setattr(materials, "_cache", {})
    yield
    # monkeypatch restores both attributes


def _bethe_over_pstar(E):
    d = pd.read_csv(PSTAR, comment="#")
    return materials.range_g_cm2(np.asarray(E), "SiO2") / np.interp(np.log(E), np.log(d.energy_MeV), d.csda_g_cm2)


def test_bethe_fallback_agrees_with_pstar_above_3_MeV(bethe_only):
    assert np.all(np.abs(_bethe_over_pstar([3.0, 5.0, 10.0, 50.0, 100.0]) - 1) < 0.05)       # observed -4% .. -2%


@pytest.mark.xfail(strict=True, reason="Bethe fallback: range is 3.4x PSTAR at 0.1 MeV, +84% at 0.4 MeV, +18% at 1 MeV (sqrt(E) tail below "
                   "0.3 MeV, no shell corrections). Materials other than SiO2 still use it; register a table in materials._TABULATED to fix")
def test_bethe_fallback_agrees_with_pstar_below_2_MeV(bethe_only):
    assert np.all(np.abs(_bethe_over_pstar([0.1, 0.2, 0.4, 0.7, 1.0, 2.0]) - 1) < 0.15)


def test_paper_fig7a_srim_curve_sits_about_29_percent_above_pstar():
    """Recorded finding, not a model test: the digitized SRIM projected range of Kareem & Thaban 2025 (Fig. 7a, glass at 2.2 g/cm3)
    is energy-independently ~29% longer than PSTAR's projected range, i.e. like a glass of ~1.7 g/cm3. Unexplained; PSTAR is used."""
    ref = pd.read_csv(SRIM_DIGITIZED, comment="#")
    d = pd.read_csv(PSTAR, comment="#")
    pstar_um = np.interp(np.log(ref.energy_MeV), np.log(d.energy_MeV), d.projected_g_cm2) / 2.2 * 1e4
    ratio = ref.range_um.to_numpy() / pstar_um
    assert np.all((ratio > 1.2) & (ratio < 1.4))


def test_bethe_fallback_refuses_materials_where_it_is_invalid(bethe_only):
    """Gold without its PSTAR table: the logarithm's argument is < 1 at 0.3 MeV, so Bethe gives NEGATIVE stopping. It must raise, never
    return it (a negative value silently turned into 'all sub-MeV protons are stopped in 80 nm of gold' under exact range inversion)."""
    with pytest.raises(materials.StoppingModelError, match="Au"):
        materials.stopping_power(np.array([0.5, 1.0]), "Au")
    with pytest.raises(materials.StoppingModelError):
        materials.slab_exit(np.array([1.0]), "Au", 1.5e-4)


def test_gold_with_its_pstar_table_stops_protons_sensibly():
    # 1 MeV protons through 80 nm of gold (1.544e-4 g/cm2): PSTAR S ~ 63 MeV cm2/g -> loses ~0.0097 MeV, nowhere near stopped
    out = materials.slab_exit(np.array([0.3, 1.0, 3.0]), "Au", 1.544e-4)[:3]
    assert np.all(out > 0) and out[1] == pytest.approx(1.0 - 62.97 * 1.544e-4, abs=2e-4) and out[2] > 2.99


# ---- dose accounting: total deposited vs electronic share ---------------------------------------------------------------
def _stepped(material, E0, areal, n=6000):
    """Independent integration (does not use range inversion or F_el): advance with dE = -S_tot dx (midpoint rule) and accumulate the
    electronic and nuclear parts of the loss from the PSTAR columns. Returns (E_out, electronic, nuclear)."""
    E, dx, el, nu = float(E0), areal / n, 0.0, 0.0
    for _ in range(n):
        S = float(materials.stopping_power(np.array([E]), material)[0])
        Em = E - 0.5 * S * dx
        if Em <= 0:                                  # stops within this step: the rest of the energy is deposited here
            f = float(materials.electronic_fraction(max(E, 1e-3), material))
            return 0.0, el + f * E, nu + (1 - f) * E
        Sm = float(materials.stopping_power(np.array([Em]), material)[0])
        f = float(materials.electronic_fraction(Em, material))
        dE = Sm * dx
        if dE >= E:
            return 0.0, el + f * E, nu + (1 - f) * E
        E, el, nu = E - dE, el + f * dE, nu + (1 - f) * dE
    return E, el, nu


@pytest.mark.parametrize("material,areal", [("SiO2", 2.2e-3), ("Au", 1.544e-4), ("graphene", 5.6e-5)])
@pytest.mark.parametrize("E", [0.05, 0.3, 1.0, 10.0])
def test_slab_energy_accounting_total_electronic_nuclear(material, areal, E):
    Eout = float(materials.slab_exit(np.array([E]), material, areal)[0])
    el = float(materials.electronic_loss(E, Eout, material))
    total = E - Eout
    E2, el2, nu2 = _stepped(material, E, areal)
    assert 0 <= el <= total + 1e-12                                  # electronic share never exceeds the total
    assert total == pytest.approx(el2 + nu2, rel=0.01, abs=2e-4)     # electronic + nuclear (stepped) = kinetic energy lost
    assert el == pytest.approx(el2, rel=0.01, abs=2e-4)              # the F_el shortcut agrees with the stepped electronic integral
    if Eout == 0:
        assert total == E                                            # a stopped proton deposits all of its energy


def test_bethe_materials_have_electronic_equal_total_by_construction():
    Eout = materials.slab_exit(np.array([1.0]), "MoS2", 1e-4)
    assert materials.electronic_loss(1.0, Eout, "MoS2") == pytest.approx(1.0 - Eout[0], rel=1e-12)
    assert materials.stopping_source("MoS2").startswith("Bethe")


def test_dose_by_layer_reports_total_and_electronic_and_they_do_not_move_damage(tmp_path):
    import pandas as pd
    from pathlib import Path
    from src import config
    from src.run_pipeline import run
    root = Path(__file__).resolve().parent.parent
    r = run(config.load(root / "mission.yaml"), tmp_path / "r")
    d = pd.read_csv(tmp_path / "r" / "dose_by_layer.csv")
    assert {"dose_Gy", "dose_electronic_Gy"} <= set(d.columns)
    assert (d.dose_electronic_Gy <= d.dose_Gy + 1e-12).all() and (d.dose_Gy > 0).all()
    assert "Total deposited dose" in (tmp_path / "r" / "summary.md").read_text()
    # Dd and power come from the shielded spectra, not from dose: unchanged by this reporting change (pinned from tests/test_pipeline.py)
    assert r["eol_power_W"] == pytest.approx(83.1437, abs=0.01)
