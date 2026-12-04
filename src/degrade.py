"""Remaining factors vs displacement damage dose. CSV columns: Dd_MeV_g, Isc, Voc, Pmax
(remaining fractions of beginning-of-life). Keep a source note beside every data file."""
import numpy as np
import pandas as pd

FACTORS = ["Isc", "Voc", "Pmax"]


def load_degradation(path):
    df = pd.read_csv(path, comment="#")
    if list(df.columns) != ["Dd_MeV_g"] + FACTORS:
        raise ValueError(f"{path}: columns must be Dd_MeV_g, Isc, Voc, Pmax")
    df = df[df.Dd_MeV_g > 0]  # zero damage is defined as factor 1.0 below
    if len(df) < 2 or np.any(np.diff(df.Dd_MeV_g) <= 0):
        raise ValueError(f"{path}: need >=2 rows with increasing positive Dd_MeV_g")
    if (df[FACTORS] <= 0).any().any() or (df[FACTORS] > 1).any().any():
        raise ValueError(f"{path}: remaining factors must be in (0, 1]")
    return df.reset_index(drop=True)


def remaining(table, dd):
    """Remaining factors at damage dd. Exactly 1.0 at dd=0; linear from 1.0 to the first data
    point, log-x interpolation after; held at the last value beyond the data (flagged)."""
    x = table.Dd_MeV_g.to_numpy()
    out = {}
    for f in FACTORS:
        y = table[f].to_numpy()
        if dd <= 0:
            out[f] = 1.0
        elif dd <= x[0]:
            out[f] = 1.0 + (y[0] - 1.0) * dd / x[0]
        else:
            out[f] = float(np.interp(np.log10(dd), np.log10(x), y))
        out[f] = min(out[f], 1.0)
    out["extrapolated"] = bool(dd > x[-1])
    return out
