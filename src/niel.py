"""NIEL table loading (e.g. exported from SR-NIEL). CSV columns: energy_MeV, niel_MeV_cm2_g."""
import numpy as np
import pandas as pd


def load_niel(path):
    df = pd.read_csv(path, comment="#")
    if list(df.columns[:2]) != ["energy_MeV", "niel_MeV_cm2_g"]:
        raise ValueError(f"{path}: columns must be energy_MeV, niel_MeV_cm2_g")
    E, n = df.iloc[:, 0].to_numpy(float), df.iloc[:, 1].to_numpy(float)
    if len(E) < 2 or np.any(np.diff(E) <= 0) or np.any(n <= 0) or E[0] <= 0:
        raise ValueError(f"{path}: need >=2 rows, increasing positive energy, positive NIEL")
    return E, n


def niel_at(E, table):
    """Log-log interpolation; clamped (not extrapolated) outside the table. Returns (niel, covered)."""
    Et, nt = table
    E = np.asarray(E, float)
    val = np.exp(np.interp(np.log(E), np.log(Et), np.log(nt)))
    return val, bool(E.min() >= Et[0] and E.max() <= Et[-1])
