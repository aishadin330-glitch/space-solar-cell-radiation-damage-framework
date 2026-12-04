"""Proton stopping and CSDA transport through slabs.

Stopping power: NIST PSTAR tables where one is registered in _TABULATED (SiO2, Au, graphite-for-graphene, in data/reference/),
otherwise the Bethe formula with Bragg additivity (valid roughly above 1 MeV) and a sqrt(E) tail below 0.3 MeV.
That tail is physically wrong near the Bragg peak (real stopping peaks at ~0.05-0.1 MeV), so materials without a
table are not trustworthy below ~1 MeV (shortcut: no shell/Barkas corrections; register a table to upgrade).
Slab transport is exact range inversion (E_out = R^-1(R(E) - areal density)), not a stepped integration."""
from pathlib import Path

import numpy as np

ME_C2, MP_C2, K = 0.510999, 938.272, 0.307075  # MeV, MeV, MeV cm^2/mol
E_FLOOR = 0.3  # MeV

# element: (Z, A, mean excitation energy eV)
ELEMENTS = {"H": (1, 1.008, 19.2), "C": (6, 12.011, 81.0), "O": (8, 15.999, 95.0),
            "Al": (13, 26.982, 166.0), "Si": (14, 28.086, 173.0), "P": (15, 30.974, 173.0),
            "Ga": (31, 69.723, 334.0), "Ge": (32, 72.63, 350.0), "As": (33, 74.922, 347.0),
            "In": (49, 114.82, 488.0),
            "N": (7, 14.007, 82.0), "S": (16, 32.06, 180.0), "Mo": (42, 95.95, 424.0), "Sn": (50, 118.71, 488.0),
            "I": (53, 126.904, 491.0), "Au": (79, 196.967, 790.0), "Pb": (82, 207.2, 823.0)}
FORMULAS = {"SiO2": {"Si": 1, "O": 2}, "GaAs": {"Ga": 1, "As": 1}, "Ge": {"Ge": 1}, "Si": {"Si": 1},
            "Al": {"Al": 1}, "GaInP": {"Ga": .5, "In": .5, "P": 1}, "H2O": {"H": 2, "O": 1},
            "silicone": {"C": 2, "H": 6, "O": 1, "Si": 1},
            "FTO": {"Sn": 1, "O": 2},                  # F doping ignored
            "MoS2": {"Mo": 1, "S": 2}, "graphene": {"C": 1}, "Au": {"Au": 1},
            # (ThMA)2(MA)2Pb3I10: ThMA = thiophenemethylammonium C5H8NS, MA = methylammonium CH6N
            "ThMA2MA2Pb3I10": {"C": 12, "H": 28, "N": 4, "S": 2, "Pb": 3, "I": 10}}


class StoppingModelError(ValueError):
    """No physically valid stopping-power model for this material."""


def _params(material):
    m = {el: n * ELEMENTS[el][1] for el, n in FORMULAS[material].items()}
    tot = sum(m.values())
    w = {el: v / tot for el, v in m.items()}
    z_a = sum(w[el] * ELEMENTS[el][0] / ELEMENTS[el][1] for el in w)
    lnI = sum(w[el] * ELEMENTS[el][0] / ELEMENTS[el][1] * np.log(ELEMENTS[el][2]) for el in w) / z_a
    return z_a, np.exp(lnI) * 1e-6  # Z/A, I in MeV


_REF = Path(__file__).resolve().parent.parent / "data" / "reference"
_TABULATED = {"SiO2": _REF / "pstar_SiO2.csv", "Au": _REF / "pstar_Au.csv",
              "graphene": _REF / "pstar_graphite.csv"}   # NIST PSTAR total (electronic + nuclear) stopping power, MeV cm2/g; graphene -> PSTAR graphite
_cache = {}


def stopping_source(material):
    if isinstance(material, Path):
        return f"Supplied proton stopping table: {material.name}"
    return "NIST PSTAR table" if material in _TABULATED else "Bethe formula (built-in)"


def layer_model(layer):
    return Path(layer["stopping_file"]) if layer.get("stopping_file") else layer["material"]


def check_stopping_table(path, emin, emax):
    energies = _table(path)[0]
    if energies[0] > np.log(emin) + 1e-10 or energies[-1] < np.log(emax) - 1e-10:
        raise ValueError(f"{path.name}: stopping table must cover the configured {emin:g}–{emax:g} MeV interval")


def _table(material):
    path = material if isinstance(material, Path) else _TABULATED.get(material)
    if path is None:
        return None
    if material not in _cache:
        import pandas as pd
        d = pd.read_csv(path, comment="#")
        if isinstance(material, Path):
            cols = ["energy_MeV", "total", "electronic", "csda_g_cm2"]
            if not set(cols).issubset(d.columns):
                raise ValueError(f"{path.name}: required columns: {', '.join(cols)}")
            d = d[cols].apply(pd.to_numeric, errors="raise")
            if (len(d) < 2 or not np.isfinite(d).all().all() or (d.energy_MeV <= 0).any()
                    or (d.energy_MeV.diff().dropna() <= 0).any() or (d.total <= 0).any()
                    or (d.csda_g_cm2 <= 0).any() or (d.csda_g_cm2.diff().dropna() <= 0).any()
                    or (d.electronic < 0).any() or (d.electronic > d.total).any()):
                raise ValueError(f"{path.name}: invalid energy, stopping power, or CSDA range")
        _cache[material] = (np.log(d.energy_MeV.to_numpy()), np.log(d.total.to_numpy()), float(d.energy_MeV.iloc[0]),
                           float(d.total.iloc[0]), float(d.csda_g_cm2.iloc[0]), (d.electronic / d.total).to_numpy())
    return _cache[material]


def stopping_power(E, material):
    """Mass stopping power of protons, MeV cm^2/g."""
    E = np.asarray(E, float)
    tab = _table(material)
    if tab is not None:  # log-log interpolation; sqrt(E) tail below the first tabulated energy (0.001 MeV)
        lE, lS, E0, S0, _, _ = tab
        tabulated = np.exp(np.interp(np.log(np.maximum(E, E0)), lE, lS))
        return np.where(E >= E0, tabulated, S0 * np.sqrt(np.maximum(E, 0) / E0))
    z_a, I = _params(material)

    def bethe(e):
        g = 1 + e / MP_C2
        b2 = 1 - 1 / g**2
        return K * z_a / b2 * (np.log(2 * ME_C2 * b2 * g * g / I) - b2)

    anchor = float(bethe(np.array(E_FLOOR)))
    if anchor <= 0:  # the logarithm's argument fell below 1: the formula is invalid, and a sqrt tail on it would be nonsense
        raise StoppingModelError(f"{material}: the Bethe fallback gives non-positive stopping power at {E_FLOOR} MeV "
                                 f"({anchor:.1f} MeV cm2/g, ln argument < 1). Register a tabulated stopping power in materials._TABULATED.")
    return np.where(E >= E_FLOOR, bethe(np.maximum(E, E_FLOOR)),
                    bethe(E_FLOOR) * np.sqrt(np.maximum(E, 0) / E_FLOOR))


def electronic_fraction(E, material):
    """S_electronic / S_total at energy E. PSTAR tables carry both; the Bethe fallback is an electronic-stopping formula and the model
    has no nuclear term for those materials, so the fraction there is 1 by construction (not a measurement)."""
    tab = _table(material)
    E = np.asarray(E, float)
    if tab is None:
        return np.ones_like(E)
    lE, _, E0, _, _, f = tab
    return np.interp(np.log(np.maximum(E, E0)), lE, f)      # constant below the first table row (0.001 MeV)


def _range_table(material):
    """(energy grid, CSDA range grid, cumulative electronic energy loss grid).
    Tabulated materials start at the first table row and are anchored to its CSDA range; others start at 1e-5 MeV, where stopping is a pure
    sqrt(E) law (R = 2E/S). The third array is F_el(E) = integral of S_el/S_tot dE from 0, so a proton slowing from E1 to E2 deposits
    F_el(E1) - F_el(E2) as electronic energy loss and the rest, (E1 - E2) - that, as nuclear energy loss."""
    key = ("range", material)
    if key not in _cache:
        tab = _table(material)
        E = np.geomspace(tab[2] if tab else 1e-5, 1e4, 60000)
        inv = 1 / stopping_power(E, material)
        R0 = tab[4] if tab else 2 * E[0] * inv[0]
        f = electronic_fraction(E, material)
        Fel = f[0] * E[0] + np.concatenate([[0], np.cumsum(0.5 * (f[1:] + f[:-1]) * np.diff(E))])
        _cache[key] = (E, np.concatenate([[0], np.cumsum(0.5 * (inv[1:] + inv[:-1]) * np.diff(E))]) + R0, Fel)
    return _cache[key]


def range_g_cm2(E, material):
    """CSDA proton range, g/cm^2, from the same stopping model as slab_exit (R ~ sqrt(E) below the grid)."""
    E = np.atleast_1d(np.asarray(E, float))
    Eg, Rg, _ = _range_table(material)
    return np.where(E < Eg[0], Rg[0] * np.sqrt(np.maximum(E, 0) / Eg[0]), np.interp(E, Eg, Rg))


def slab_exit(E, material, areal_g_cm2):
    """Exit energy (MeV) of protons with energy E crossing areal_g_cm2 (CSDA, normal incidence); 0 means stopped."""
    E = np.asarray(E, float)
    Eg, Rg, _ = _range_table(material)
    r_out = range_g_cm2(E, material) - areal_g_cm2
    out = np.where(r_out < Rg[0], Eg[0] * (np.maximum(r_out, 0) / Rg[0]) ** 2, np.interp(r_out, Rg, Eg))  # R ~ sqrt(E) below the grid
    return np.where((E <= 0) | (r_out <= 0), 0.0, out)


def electronic_loss(E_in, E_out, material):
    """Electronic part (MeV) of the kinetic energy a proton loses slowing from E_in to E_out (E_out = 0 for a stopped proton)."""
    Eg, _, Fel = _range_table(material)
    F = lambda e: np.where(e < Eg[0], electronic_fraction(Eg[0], material) * e, np.interp(e, Eg, Fel))  # noqa: E731
    return F(np.asarray(E_in, float)) - F(np.asarray(E_out, float))
