"""Proton fluence at the absorber entrance -> vacancies produced in the absorber per proton -> average trap density (cm^-3), following the structure of the benchmark
paper's Eq. 6:  N_T = sum_i [ fluence_i * vacancies_per_proton(E_i) ] / t     (fluence_i in cm^-2 PER BIN, t = absorber thickness in cm).

The paper takes vacancies per ion from SRIM full-cascade runs; they are not published and SRIM is not installed here. This module therefore ESTIMATES them: the damage energy a proton
leaves in the absorber (from the perovskite-specific SR-NIEL table, so the threshold energies are those of that table) divided by the NRT cost of one vacancy,
    vacancies = kappa * 0.8 * D / (2 * Ed_eff),        D = damage energy per proton in the layer (MeV -> eV),
with Ed_eff the mass-weighted threshold energy and kappa a free factor standing for SRIM-full-cascade / NRT (unknown, scenario). Two damage-energy models:
  'thin'  : D = NIEL(E_entrance) * rho * t              (the proton keeps its energy across the layer: wrong for protons that stop inside it)
  'track' : D = integral of NIEL(E)/S(E) dE along the straight (CSDA) track in the layer, E from the entrance energy down to the exit energy or to rest.
S is a PSTAR-based Bragg proxy for the compound (see stopping_proxy; the built-in Bethe fallback is far too low below 0.3 MeV); scale it with `stopping_scale` as a sensitivity.
Not a measured or SRIM result. Units: energy MeV, NIEL MeV cm^2/g, S MeV cm^2/g, rho g/cm^3, t cm."""
import numpy as np

from . import materials, niel

ED_SETS = {"SRIM": {"C": 28.0, "H": 10.0, "N": 28.0, "S": 25.0, "Pb": 25.0, "I": 25.0},
           "AIMD (partly transferred; S assumed)": {"C": 11.0, "H": 11.0, "N": 11.0, "S": 25.0, "Pb": 8.0, "I": 9.0}}


def mass_weighted_ed(material, ed_by_element):
    """Threshold energy (eV) weighted by mass fraction, the weighting SR-NIEL uses for compounds."""
    m = {el: n * materials.ELEMENTS[el][1] for el, n in materials.FORMULAS[material].items()}
    tot = sum(m.values())
    return sum(m[el] / tot * ed_by_element[el] for el in m)


def stopping_proxy(E, material):
    """Bragg-additivity PROXY for the compound's mass stopping power (MeV cm^2/g) from the PSTAR tables the repo has: elements with Z >= 50 (Pb, I: 86.6 % of the mass of this
    perovskite) are taken as gold, the rest as graphite. The built-in Bethe fallback is 1.6-5.5x too low below 0.3 MeV for this compound; the proxy is within ~20 % of it above
    0.5 MeV and is itself uncertain by tens of percent (H and S are not treated as such): use `stopping_scale` as a sensitivity."""
    m = {el: n * materials.ELEMENTS[el][1] for el, n in materials.FORMULAS[material].items()}
    tot = sum(m.values())
    heavy = sum(v for el, v in m.items() if materials.ELEMENTS[el][0] >= 50) / tot
    return heavy * materials.stopping_power(E, "Au") + (1 - heavy) * materials.stopping_power(E, "graphene")


def damage_energy(E_in, table, material, rho, t_cm, mode="track", stopping="proxy", stopping_scale=1.0, n_grid=6000):
    """Damage energy per proton (MeV) left in the layer, for entrance energies E_in (MeV, array). `table` = (E, NIEL) from niel.load_niel (clamped outside its range).
    stopping: 'proxy' (stopping_proxy) or 'repo' (materials.stopping_power for the compound), multiplied by stopping_scale."""
    E_in = np.asarray(E_in, float)
    nl = niel.niel_at(E_in, table)[0]
    if mode == "thin":
        return nl * rho * t_cm
    if mode != "track":
        raise ValueError("mode must be 'thin' or 'track'")
    S = (lambda e: stopping_scale * (stopping_proxy(e, material) if stopping == "proxy" else materials.stopping_power(e, material)))  # noqa: E731
    Eg = np.geomspace(1e-5, max(float(E_in.max()) * 1.01, 1.0), n_grid)
    g = niel.niel_at(Eg, table)[0] / S(Eg)
    G = np.concatenate([[0.0], np.cumsum(0.5 * (g[1:] + g[:-1]) * np.diff(Eg))])          # integral of NIEL/S dE from Eg[0]
    # exit energy after the layer's areal density: range inversion on the same grid
    R = np.concatenate([[0.0], np.cumsum(0.5 * (1 / S(Eg[1:]) + 1 / S(Eg[:-1])) * np.diff(Eg))])
    r_out = np.interp(E_in, Eg, R) - rho * t_cm
    E_out = np.where(r_out <= 0, 0.0, np.interp(np.maximum(r_out, 0), R, Eg))
    return np.interp(E_in, Eg, G) - np.where(E_out > 0, np.interp(E_out, Eg, G), 0.0)


def vacancies_per_proton(D_MeV, ed_eff_eV, kappa=1.0):
    """NRT: kappa * 0.8 * D / (2 Ed); D in MeV is converted to eV."""
    return kappa * 0.8 * (np.asarray(D_MeV, float) * 1e6) / (2.0 * ed_eff_eV)


def trap_density(fluence_per_bin_cm2, vacancies_per_proton_, t_cm, survival=1.0):
    """Average electrically active trap density (cm^-3): survival * sum(fluence_i * V_i) / t. fluence_per_bin is already integrated over each bin (cm^-2), so no bin width is applied."""
    return float(survival * np.sum(np.asarray(fluence_per_bin_cm2, float) * np.asarray(vacancies_per_proton_, float)) / t_cm)
