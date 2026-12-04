"""Writes SYNTHETIC placeholder inputs so the pipeline runs end to end.
NONE of these numbers are physical or measured. Replace them with a real SPENVIS download,
SR-NIEL tables and published degradation data before using any result."""
from pathlib import Path

import numpy as np

d = Path(__file__).parent
E = np.geomspace(0.01, 1000, 80)
phi = 1e10 * E**-2.0 * np.exp(-E / 300)  # cm^-2 MeV^-1, 5-year integrated
with open(d / "protons_SYNTHETIC.dat", "w") as f:
    f.write("* SYNTHETIC placeholder, not a SPENVIS output\n'Energy (MeV)', 'Differential fluence (cm-2 MeV-1)'\n")
    f.writelines(f"{e:.6E}, {p:.6E}\n" for e, p in zip(E, phi))

En = np.geomspace(0.01, 1000, 40)
with open(d / "niel_proton_GaAs_SYNTHETIC.csv", "w") as f:
    f.write("# SYNTHETIC placeholder, not SR-NIEL output\nenergy_MeV,niel_MeV_cm2_g\n")
    f.writelines(f"{e:.6E},{4.0 * e**-0.8:.6E}\n" for e in En)

Dd = np.geomspace(1e7, 1e13, 25)
with open(d / "degradation_SYNTHETIC.csv", "w") as f:
    f.write("# SYNTHETIC placeholder, not measured cell data. 1 - C*ln(1+Dd/Dx)\nDd_MeV_g,Isc,Voc,Pmax\n")
    for x in Dd:
        r = [max(1e-3, 1 - c * np.log1p(x / 5e9)) for c in (0.08, 0.05, 0.19)]
        f.write(f"{x:.6E},{r[0]:.5f},{r[1]:.5f},{r[2]:.5f}\n")
