import numpy as np
import pytest

from src import spectrum as sp


def test_rebin_conserves_power_law_fluence_exactly():
    E = np.geomspace(0.01, 1000, 20)           # coarse raw sampling
    phi = 1e9 * E**-2.0
    edges = sp.make_grid(0.01, 1000, 10)
    binned = sp.rebin(E, phi, edges)
    exact = 1e9 * (1 / 0.01 - 1 / 1000)         # integral of E^-2
    assert np.sum(binned * np.diff(edges)) == pytest.approx(exact, rel=1e-9)
    sp.check_conservation(E, phi, edges, binned, 0.01)


def test_rebin_flat_spectrum_hand_value():
    E = np.array([1.0, 2.0, 3.0, 4.0])
    phi = np.full(4, 5.0)                        # flat: integral over [1.5, 3.5] = 10
    binned = sp.rebin(E, phi, np.array([1.5, 2.5, 3.5]))
    assert binned == pytest.approx([5.0, 5.0])


def test_rebin_handles_zero_points():
    E = np.array([1.0, 2.0, 3.0])
    phi = np.array([0.0, 4.0, 4.0])
    binned = sp.rebin(E, phi, np.array([1.0, 3.0]))
    assert binned[0] * 2 == pytest.approx(2.0 + 4.0)   # triangle (area 2) + rectangle (area 4)


def test_conservation_check_rejects_a_scaled_result():
    E = np.geomspace(0.01, 1000, 50)
    phi = E**-2.0
    edges = sp.make_grid(0.01, 1000, 10)
    with pytest.raises(sp.SpectrumError):
        sp.check_conservation(E, phi, edges, 1.05 * sp.rebin(E, phi, edges), 0.01)


def test_integral_to_differential_recovers_power_law():
    E = np.geomspace(1, 100, 30)
    F = E**-1.5                                  # integral
    assert sp.integral_to_differential(E, F)[5:-5] == pytest.approx(1.5 * E[5:-5] ** -2.5, rel=1e-3)


def test_parser_skips_headers_and_refuses_multiple_sections(tmp_path):
    ok = tmp_path / "ok.dat"
    ok.write_text("* header\n'Energy', 'Flux'\n1.0, 5.0\n2.0, 3.0\n")
    assert sp.parse_spenvis(ok)[0].tolist() == [1.0, 2.0]
    bad = tmp_path / "bad.dat"
    bad.write_text("1.0, 5.0\n2.0, 3.0\ntext\n1.0, 9.0\n2.0, 8.0\n")
    with pytest.raises(sp.SpectrumError):
        sp.parse_spenvis(bad)


def test_parser_unit_scales(tmp_path):
    f = tmp_path / "flux.dat"
    f.write_text("1000, 2.0\n2000, 1.0\n")        # keV, flux per second
    E, v = sp.parse_spenvis(f, energy_scale=1e-3, value_scale=100.0)
    assert E.tolist() == [1.0, 2.0] and v.tolist() == [200.0, 100.0]


def test_rebin_integral_is_exact_for_power_law_and_handles_trailing_zero():
    E = np.array([0.1, 1, 10, 100.0])
    F = 1e8 / E                                       # exact power law, F(0.1)=1e9
    edges = sp.make_grid(0.1, 100, 10)
    assert np.sum(sp.rebin_integral(E, F, edges) * np.diff(edges)) == pytest.approx(1e9 - 1e6, rel=1e-9)
    E2, F2 = np.append(E, 2000.0), np.append(F, 0.0)  # SPENVIS tables end in a zero row
    edges2 = sp.make_grid(0.1, 1000, 10)
    F_1000 = 1e6 * (1 - (1000 - 100) / (2000 - 100))  # linear next to the zero point
    assert np.sum(sp.rebin_integral(E2, F2, edges2) * np.diff(edges2)) == pytest.approx(1e9 - F_1000, rel=1e-9)
