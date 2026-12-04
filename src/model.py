"""Common data model. Units are fixed by convention and stated in every field name."""
from dataclasses import dataclass, field

import numpy as np


@dataclass
class Spectrum:
    particle: str
    edges_MeV: np.ndarray            # bin edges, MeV
    phi: np.ndarray                  # differential fluence, cm^-2 MeV^-1, mission-integrated
    provenance: dict = field(default_factory=dict)

    @property
    def energy_MeV(self):            # geometric bin centres
        return np.sqrt(self.edges_MeV[:-1] * self.edges_MeV[1:])

    @property
    def fluence_per_bin(self):       # cm^-2
        return self.phi * np.diff(self.edges_MeV)

    @property
    def total_fluence(self):         # cm^-2
        return float(self.fluence_per_bin.sum())
