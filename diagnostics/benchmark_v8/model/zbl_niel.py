"""Independent displacement-stopping-power (NIEL) calculation for protons with the ZBL universal screened potential (benchmark_v8, Task 4).

Method (as described on the SR-NIEL page for energies below 50-200 keV/nucleon, which uses a 4-term analytical approximation of the ZBL cross section, Messenger et al. 2004; here the classical
scattering integral is evaluated numerically with the same 4-term ZBL screening function, so the Messenger approximation itself is NOT reproduced):
   NIEL(E) = (N_A / A) * integral_{T >= Ed} T * L(T) dsigma ,   dsigma = 2 pi b db,   T = Tmax sin^2(theta/2),
   theta(b) = pi - 2 b integral_{rmin}^{inf} dr / (r^2 sqrt(1 - V(r)/E_cm - b^2/r^2)),   V = Z1 Z2 e^2/r * Phi(r/a_U)  (ZBL universal screening function),
   L(T) = Lindhard partition in the Robinson form with the recoil atom as its own species (L = 1/(1 + k g(eps))), threshold Ed as a sharp step (NRT-type).
Constants: ZBL (1985) screening function and a_U; Lindhard-Robinson partition. No coefficient was fitted to any MULASSIS or SR-NIEL result."""
import numpy as np

E2 = 14.3996e-8                 # e^2 in eV cm
A0 = 0.529177e-8                # Bohr radius, cm
NA = 6.02214076e23
M1 = 1.00728                    # proton, amu
_PHI = ((0.1818, 3.2), (0.5099, 0.9423), (0.2802, 0.4029), (0.02817, 0.2016))
_GL_X, _GL_W = np.polynomial.legendre.leggauss(64)


def phi(x):
    return sum(c * np.exp(-d * x) for c, d in _PHI)


def lindhard_L(T_eV, Z, A):
    """Lindhard partition (Robinson), recoil of species Z, mass A in its own lattice."""
    EL = 86.931 * Z ** (7 / 3)
    eps = np.asarray(T_eV, float) / EL
    k = 0.1337 * Z ** (1 / 6) * np.sqrt(Z / A)
    g = eps + 0.40244 * eps ** 0.75 + 3.4008 * eps ** (1 / 6)
    return 1.0 / (1.0 + k * g)


class Target:
    def __init__(self, Z2, M2):
        self.Z2, self.M2 = Z2, M2
        self.aU = 0.8854 * A0 / (1 + Z2 ** 0.23)

    def V(self, r):
        return self.Z2 * E2 / r * phi(r / self.aU)

    def theta(self, b, Ecm):
        """CM scattering angle for impact parameter(s) b (cm) at CM energy Ecm (eV)."""
        b = np.atleast_1d(np.asarray(b, float))
        lo = b.copy()
        hi = b * 2 + self.aU
        for _ in range(60):                                         # expand until g(hi) > 0
            bad = 1 - self.V(hi) / Ecm - (b / hi) ** 2 <= 0
            if not bad.any():
                break
            hi = np.where(bad, hi * 2, hi)
        for _ in range(70):                                         # bisection for the distance of closest approach
            mid = 0.5 * (lo + hi)
            neg = 1 - self.V(mid) / Ecm - (b / mid) ** 2 < 0
            lo, hi = np.where(neg, mid, lo), np.where(neg, hi, mid)
        rmin = 0.5 * (lo + hi)
        s = 0.5 * (_GL_X + 1)                                       # u = rmin/r = 1 - s^2, integrand 2 s ds / (rmin sqrt(g))
        w = 0.5 * _GL_W
        u = 1 - s[None, :] ** 2
        r = rmin[:, None] / u
        g = 1 - self.V(r) / Ecm - (b[:, None] * u / rmin[:, None]) ** 2
        g = np.maximum(g, 1e-300)
        integ = (w[None, :] * 2 * s[None, :] / (rmin[:, None] * np.sqrt(g))).sum(axis=1)
        return np.pi - 2 * b * integ

    def niel(self, E_MeV, Ed_eV, threshold=True, partition=True, n_b=360):
        """NIEL (threshold=True, partition=True) or total nuclear stopping (both False), MeV cm2/g for a proton of kinetic energy E_MeV."""
        E = E_MeV * 1e6
        Ecm = E * self.M2 / (M1 + self.M2)
        Tmax = 4 * M1 * self.M2 / (M1 + self.M2) ** 2 * E
        if threshold and Tmax <= Ed_eV:
            return 0.0
        b_hi = 25 * self.aU
        if threshold:
            th_d = 2 * np.arcsin(np.sqrt(Ed_eV / Tmax))
            lo, hi = 1e-6 * self.aU, b_hi
            if self.theta(np.array([hi]), Ecm)[0] > th_d:         # threshold recoil needs b beyond the grid: extend
                hi = 400 * self.aU
            for _ in range(60):
                mid = np.sqrt(lo * hi)
                if self.theta(np.array([mid]), Ecm)[0] > th_d:
                    lo = mid
                else:
                    hi = mid
            b_hi = np.sqrt(lo * hi)
        lb = np.linspace(np.log(1e-4 * self.aU), np.log(b_hi), n_b)
        b = np.exp(lb)
        T = Tmax * np.sin(self.theta(b, Ecm) / 2) ** 2
        Td = T * (lindhard_L(T, self.Z2, self.M2) if partition else 1.0)
        f = Td * 2 * np.pi * b * b                                  # integrand in d ln b
        val = getattr(np, "trapezoid", getattr(np, "trapz", None))(f, lb)                                       # eV cm2 per atom
        return val * 1e-6 * NA / self.M2                            # MeV cm2/g
