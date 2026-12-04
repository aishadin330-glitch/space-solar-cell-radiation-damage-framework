"""Damage engine: pure calculation, no file handling.
Units: fluence cm^-2, energy MeV, NIEL MeV cm^2/g, Dd MeV/g, TID Gy (1 Gy = 100 rad)."""
import numpy as np

MEV_TO_J = 1.602176634e-13


def tid_gy(fluence_per_bin, edep_MeV, areal_g_cm2):
    """Absorbed dose from primaries: sum(fluence * energy deposited) / areal mass density. What counts as 'deposited' is the caller's choice:
    transport.csda passes the full kinetic-energy loss (total deposited dose, local deposition) and, separately, its electronic share."""
    return float(np.sum(fluence_per_bin * edep_MeV)) * MEV_TO_J / (areal_g_cm2 * 1e-3)


def dd_contributions(phi, edges, niel):
    """Per-bin displacement damage dose, MeV/g: phi (cm^-2 MeV^-1) * dE * NIEL(E)."""
    return phi * np.diff(edges) * niel


def equivalent_fluence(dd, niel_ref):
    """Reference-particle fluence (cm^-2) giving the same Dd, e.g. 1 MeV electrons."""
    return dd / niel_ref
