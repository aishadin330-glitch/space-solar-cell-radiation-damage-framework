"""SPENVIS spectrum parsing, unit handling and fluence-conserving re-binning.

Target units: energy in MeV, differential fluence in cm^-2 MeV^-1 (or integral fluence in cm^-2),
mission-integrated. Use energy_scale / value_scale in the config to convert (keV -> 1e-3; a flux
in cm^-2 s^-1 MeV^-1 -> multiply by mission seconds).
"""
import re

import numpy as np
from scipy.integrate import trapezoid


class SpectrumError(ValueError):
    pass


def parse_spenvis(path, energy_col=0, value_col=1, energy_scale=1.0, value_scale=1.0):
    """Read (energy, value) columns; non-numeric lines (headers, quoted labels) are skipped.

    Refuses files whose energy column is not strictly increasing: that means several
    tables/sections in one file, which would silently mix models.
    """
    rows = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            parts = [p for p in re.split(r"[,\s;]+", line.strip()) if p]
            try:
                rows.append((float(parts[energy_col]), float(parts[value_col])))
            except (ValueError, IndexError):
                continue
    if len(rows) < 2:
        raise SpectrumError(f"{path}: fewer than 2 numeric rows found")
    E, v = np.array(rows).T
    E, v = E * energy_scale, v * value_scale  # e.g. keV -> MeV: 1e-3; flux -> mission fluence: seconds
    if np.any(np.diff(E) <= 0) or E[0] <= 0:
        raise SpectrumError(f"{path}: energy column not strictly increasing and positive "
                            "(several sections in one file? split it, one spectrum per file)")
    if np.any(v < 0):
        raise SpectrumError(f"{path}: negative fluence values")
    return E, v


def integral_to_differential(E, F):
    """phi = -dF/dE using the log-log slope of the integral spectrum."""
    if np.any(F <= 0):
        raise SpectrumError("integral spectrum must be strictly positive")
    phi = -np.gradient(np.log(F), np.log(E)) * F / E
    if np.any(phi < 0):
        raise SpectrumError("integral fluence must not increase with energy")
    return phi


def make_grid(energy_min_MeV, energy_max_MeV, bins_per_decade):
    n = max(1, round(np.log10(energy_max_MeV / energy_min_MeV) * bins_per_decade))
    return np.geomspace(energy_min_MeV, energy_max_MeV, n + 1)


def cumint(E, phi, x):
    """Integral of phi from E[0] to x, treating phi as a power law between points
    (linear where a point is zero). Exact for pure power laws; clamps outside [E0, E-1]."""
    E, phi, x = (np.asarray(a, float) for a in (E, phi, x))
    with np.errstate(all="ignore"):
        ok = (phi[:-1] > 0) & (phi[1:] > 0)
        s = np.where(ok, np.log(phi[1:] / phi[:-1]) / np.log(E[1:] / E[:-1]), 0.0)

        def part(k, e):  # integral from E[k] to e inside segment k
            s1, p1, e1 = s[k] + 1, phi[k], E[k]
            flat = np.abs(s1) < 1e-9
            pw = np.where(flat, p1 * e1 * np.log(e / e1),
                          p1 * e1 / np.where(flat, 1, s1) * ((e / e1) ** s1 - 1))
            lin = p1 * (e - e1) + 0.5 * (phi[k + 1] - p1) / (E[k + 1] - e1) * (e - e1) ** 2
            return np.where(ok[k], pw, lin)

        F = np.concatenate([[0.0], np.cumsum(part(np.arange(len(E) - 1), E[1:]))])
        xc = np.clip(x, E[0], E[-1])
        k = np.clip(np.searchsorted(E, xc, side="right") - 1, 0, len(E) - 2)
        return F[k] + part(k, xc)


def rebin(E, phi, edges):
    """Differential spectrum on the new bin edges; bin fluence = exact integral over the bin."""
    return np.diff(cumint(E, phi, edges)) / np.diff(edges)


def rebin_integral(E, F, edges):
    """Differential spectrum on `edges` from an integral spectrum F(E) (fluence above E).
    Bin fluence = F(lower edge) - F(upper edge), so the model's integral fluence is conserved exactly.
    F is a power law between positive points (linear next to zeros); 0 above E[-1], F[0] below E[0]."""
    E, F = np.asarray(E, float), np.asarray(F, float)
    x = np.clip(edges, E[0], E[-1])
    k = np.clip(np.searchsorted(E, x, side="right") - 1, 0, len(E) - 2)
    with np.errstate(all="ignore"):
        logi = np.exp(np.interp(np.log(x), np.log(E), np.log(F)))
    Fe = np.where((F[k] > 0) & (F[k + 1] > 0), logi, np.interp(x, E, F))
    phi = (Fe[:-1] - Fe[1:]) / np.diff(edges)
    if np.any(phi < -1e-12 * np.abs(phi).max()):
        raise SpectrumError("integral fluence must not increase with energy")
    return np.maximum(phi, 0.0)


def check_conservation(E, phi, edges, phi_binned, tol):
    """Compare re-binned total fluence with a fine independent integration of the raw spectrum
    over the overlap of raw range and grid. Raises if they differ by more than tol."""
    lo, hi = max(E[0], edges[0]), min(E[-1], edges[-1])
    xs = np.geomspace(lo, hi, 20001)
    # power law between positive points, linear next to a zero point (same assumption as cumint)
    k = np.clip(np.searchsorted(E, xs, side="right") - 1, 0, len(E) - 2)
    with np.errstate(all="ignore"):
        logi = np.exp(np.interp(np.log(xs), np.log(E), np.log(phi)))
    fine = np.where((phi[k] > 0) & (phi[k + 1] > 0), logi, np.interp(xs, E, phi))
    ref = trapezoid(fine, xs)
    inside = (edges[1:] > lo) & (edges[:-1] < hi)
    got = float(np.sum((phi_binned * np.diff(edges))[inside]))
    rel = abs(got - ref) / ref if ref > 0 else 0.0
    if rel > tol:
        raise SpectrumError(f"re-binning changed total fluence by {rel:.2%} (tolerance {tol:.2%})")
    return rel
