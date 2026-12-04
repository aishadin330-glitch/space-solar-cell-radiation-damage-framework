"""Experimental (benchmark_v8) proton stopping-power building blocks. The baseline model (src/) and benchmark_v7 are untouched; the alternative model is the SAME transport code
(src/transport.csda, a seven-layer end-to-end run) with different stopping tables written for the three layers that have no PSTAR table (perovskite, MoS2, FTO).

Sources (all independent of MULASSIS results; nothing here is calibrated to MULASSIS):
  * NIST PSTAR (SRD 124) element tables (H, C-graphite, N, O, Al, Si, Ar, Mo, Sn, Xe, Pb, Au) and compound tables (references/pstar_compounds, physics_investigation/references/pstar_elements)
  * ICRU Report 49 elemental proton electronic-stopping fits, as coded in Geant4 10.1.3 G4BraggModel.cc (references/icru49_proton_fit_coefficients.csv; valid up to ~2 MeV)
  * ZBL universal nuclear stopping (Ziegler-Biersack-Littmark 1985 reduced formula), validated against PSTAR's nuclear column below.
Energies in MeV, mass stopping powers in MeV cm2/g."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
V8 = HERE.parent
ROOT = V8.parents[1]
sys.path.insert(0, str(ROOT))
from src import materials  # noqa: E402

PST_EL = ROOT / "diagnostics" / "benchmark_v7" / "physics_investigation" / "references" / "pstar_elements"
PST_CP = V8 / "references" / "pstar_compounds"
_C49 = pd.read_csv(V8 / "references" / "icru49_proton_fit_coefficients.csv").set_index("Z")
MP_AMU = 1.007276
EL_FILE = {"H": "H", "C": "C_graphite", "N": "N", "O": "O", "Mo": "Mo", "Sn": "Sn", "Pb": "Pb", "Au": "Au", "Si": "Si", "Ar": "Ar", "Xe": "Xe"}
Z_OF = {"H": 1, "C": 6, "N": 7, "O": 8, "Al": 13, "Si": 14, "P": 15, "S": 16, "Ar": 18, "Mo": 42, "Sn": 50, "I": 53, "Xe": 54, "Pb": 82, "Au": 79, "Na": 11, "Cs": 55, "F": 9, "Ca": 20, "Li": 3}
A_OF = {k: v[1] for k, v in materials.ELEMENTS.items()}
A_OF.update({"Na": 22.990, "Cs": 132.905, "F": 18.998, "Ca": 40.078, "Li": 6.94, "Xe": 131.293, "Ar": 39.948})
_cache = {}


def pstar_table(kind, name):
    key = (kind, name)
    if key not in _cache:
        d = pd.read_csv((PST_EL if kind == "el" else PST_CP) / f"pstar_{name}.csv", comment="#")
        _cache[key] = d
    return _cache[key]


def _interp(d, col, E):
    return np.exp(np.interp(np.log(E), np.log(d.energy_MeV), np.log(np.maximum(d[col], 1e-30))))


def pstar_el(symbol, E):
    """(total, electronic, nuclear) PSTAR element table, log-log interpolation."""
    d = pstar_table("el", EL_FILE[symbol])
    return _interp(d, "total", E), _interp(d, "electronic", E), _interp(d, "nuclear", E)


def pstar_compound(name, E):
    d = pstar_table("cp", name)
    return _interp(d, "total", E), _interp(d, "electronic", E), _interp(d, "nuclear", E)


def icru49_el(symbol, E):
    """ICRU49 elemental proton electronic stopping (Geant4 10.1.3 G4BraggModel coding), MeV cm2/g. Meaningful up to ~2 MeV (Geant4 hands over to Bethe-Bloch there)."""
    Z, A = Z_OF[symbol], A_OF[symbol]
    r = _C49.loc[Z]
    T = np.asarray(E, float) * 1e3 / MP_AMU                       # keV/amu
    fac = np.ones_like(T)
    if Z == 6:
        fac = np.where(T < 40.0, np.sqrt(T / 40.0), 1.0)
        T = np.where(T < 40.0, 40.0, T)
    else:
        fac = np.where(T < 10.0, np.sqrt(T * 0.1), 1.0)
        T = np.where(T < 10.0, 10.0, T)
    slow = r.a2 * T**0.45
    shigh = np.log(1 + r.a4 / T + r.a5 * T) * r.a3 / T
    return slow * shigh * fac / (slow + shigh) * 602.214076 / A


def zbl_nuclear_el(symbol, E, Z1=1, M1=1.00728):
    """ZBL universal nuclear stopping power of element `symbol` for protons, MeV cm2/g (Ziegler, Biersack, Littmark 1985, reduced formulae)."""
    Z2, M2 = Z_OF[symbol], A_OF[symbol]
    Ek = np.asarray(E, float) * 1e3                                # keV
    eps = 32.53 * M2 * Ek / (Z1 * Z2 * (M1 + M2) * (Z1**0.23 + Z2**0.23))
    sn = np.where(eps <= 30, np.log1p(1.1383 * eps) / (2 * (eps + 0.01321 * eps**0.21226 + 0.19593 * eps**0.5)), np.log(np.maximum(eps, 1e-30)) / (2 * np.maximum(eps, 1e-30)))
    Sn = 8.462 * Z1 * Z2 * M1 * sn / ((M1 + M2) * (Z1**0.23 + Z2**0.23))      # eV / (1e15 atoms/cm2)
    return Sn * 602.214076 / M2                                       # -> MeV cm2/g (x1e-6 MeV/eV x1e-15 x N_A / A)


def mass_fractions(formula):
    m = {el: n * materials.ELEMENTS[el][1] for el, n in materials.FORMULAS[formula].items()}
    t = sum(m.values())
    return {k: v / t for k, v in m.items()}


# element sources for a variant: {symbol: callable(E) -> (total, electronic, nuclear)}
def _proxy_I(E):
    return pstar_el("Xe", E)


def _proxy_S(E):
    a, b = pstar_el("Si", E), pstar_el("Ar", E)
    return tuple(0.5 * (x + y) for x, y in zip(a, b))


def _icru49_with_pstar_tail(symbol, proxy, E, E0=2.0):
    """ICRU49 elemental electronic stopping up to E0 (the Geant4 Bragg-model limit), above E0 the proxy PSTAR shape scaled to continuity at E0; nuclear from ZBL."""
    E = np.asarray(E, float)
    tot_p, el_p, nu_p = proxy(E)
    el0 = icru49_el(symbol, np.array([E0]))[0]
    el_p0 = proxy(np.array([E0]))[1][0]
    # above E0: the proxy/PSTAR shape plus the Geant4 smoothing term, S = S_high (1 + del/E) with del = (S_low(E0)/S_high(E0) - 1) E0 (G4EmModelManager, 1/T decay)
    el = np.where(E <= E0, icru49_el(symbol, np.minimum(E, E0)), el_p * (1 + (el0 / el_p0 - 1) * E0 / np.maximum(E, E0)))
    nu = zbl_nuclear_el(symbol, E)
    return el + nu, el, nu


def element_source(variant, symbol):
    """variant: 'proxy' (phase-2 alternative: Xe for I, mean(Si,Ar) for S), 'icru49_IS' (ICRU49 fits for I and S), 'icru49_all' (ICRU49 for every element, Geant4-like below 2 MeV)."""
    if variant == "proxy":
        if symbol == "I":
            return _proxy_I
        if symbol == "S":
            return _proxy_S
        return lambda E: pstar_el(symbol, E)
    if variant == "icru49_IS":
        if symbol == "I":
            return lambda E: _icru49_with_pstar_tail("I", _proxy_I, E)
        if symbol == "S":
            return lambda E: _icru49_with_pstar_tail("S", _proxy_S, E)
        return lambda E: pstar_el(symbol, E)
    if variant == "icru49_all":
        proxies = {"I": _proxy_I, "S": _proxy_S}
        return lambda E: _icru49_with_pstar_tail(symbol, proxies.get(symbol, lambda e, s=symbol: pstar_el(s, e)), E)
    raise ValueError(variant)


def bragg_compound(formula, E, variant="proxy"):
    """Bragg additivity (mass-fraction weighted) -> dict total/electronic/nuclear, MeV cm2/g."""
    w = mass_fractions(formula)
    out = {"total": 0.0, "electronic": 0.0, "nuclear": 0.0}
    for el, f in w.items():
        t, e, n = element_source(variant, el)(E)
        out["total"] = out["total"] + f * t
        out["electronic"] = out["electronic"] + f * e
        out["nuclear"] = out["nuclear"] + f * n
    return out


def write_table(path, formula, variant="proxy", scale=None, E0=1e-3, E1=1e4, n=400):
    """Write a stopping table in the format materials._table expects (energy_MeV,total,electronic,csda_g_cm2[,nuclear]). `scale(E)` multiplies S (uncertainty envelopes).
    R(E0) uses the harmonic additivity of the elements' sqrt-law ranges, as in physics_investigation; later range rows are recomputed by materials from S."""
    E = np.geomspace(E0, E1, n)
    b = bragg_compound(formula, E, variant)
    s = 1.0 if scale is None else scale(E)
    tot, el = b["total"] * s, b["electronic"] * s
    ef = np.geomspace(E0, E1, 40001)
    sf = np.exp(np.interp(np.log(ef), np.log(E), np.log(tot)))
    w = mass_fractions(formula)
    r0 = 1 / sum(f / np.mean([pstar_table("el", EL_FILE.get(el, "Xe" if el == "I" else "Si")).csda_g_cm2.iloc[0]]) for el, f in w.items())
    r0 = r0 / (1.0 if scale is None else float(np.mean(scale(np.array([E0])))))
    rf = r0 + np.concatenate([[0], np.cumsum(0.5 * (1 / sf[1:] + 1 / sf[:-1]) * np.diff(ef))])
    df = pd.DataFrame({"energy_MeV": E, "total": tot, "electronic": el, "csda_g_cm2": np.interp(np.log(E), np.log(ef), rf), "nuclear": b["nuclear"] * s})
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return df
