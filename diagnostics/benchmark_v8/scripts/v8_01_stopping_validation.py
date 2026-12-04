"""Task 2: validate the Bragg-additive PSTAR approximation and quantify the iodine/sulfur proxy uncertainty.  python -I scripts/v8_01_stopping_validation.py
Independent evidence used (no MULASSIS data): NIST PSTAR element and compound tables, ICRU49 elemental fits (Geant4 10.1.3 coding), ZBL universal nuclear stopping.
Outputs: tables/stopping_*.csv, model/tables/*.csv (stopping tables for the alternative model and its envelopes)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "model"))
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import stopping_lib as sl  # noqa: E402
from stopping_lib import V8, materials  # noqa: E402

TAB, MT, FIG = V8 / "tables", V8 / "model" / "tables", V8 / "figures"
for d in (TAB, MT, FIG):
    d.mkdir(parents=True, exist_ok=True)
E = np.geomspace(0.02, 1000, 400)
BANDS = [(0.03, 0.1), (0.1, 0.3), (0.3, 1.0), (1.0, 2.0), (2.0, 10.0), (10.0, 1000.0)]


def band_stats(E, r, bands=BANDS):
    out = []
    for lo, hi in bands:
        m = (E >= lo) & (E < hi)
        if m.any():
            out.append((lo, hi, float(np.max(np.abs(r[m]))), float(np.sqrt(np.mean(r[m] ** 2))), float(np.mean(r[m]))))
        else:
            out.append((lo, hi, np.nan, np.nan, np.nan))
    return out


def el_any(sym, E, comp="electronic"):
    """Element electronic stopping: PSTAR where a table exists, else the ICRU49 fit (only meaningful up to 2 MeV)."""
    if sym in sl.EL_FILE:
        return dict(zip(("total", "electronic", "nuclear"), sl.pstar_el(sym, E)))[comp]
    return sl.icru49_el(sym, E)


# ------------------------------------------------------------------------------------------------------------------ (1) ICRU49 fit and ZBL nuclear vs PSTAR (elements)
rows = []
for sym in ("H", "C", "N", "O", "Si", "Ar", "Mo", "Sn", "Xe", "Pb", "Au"):
    Ee = E[(E >= 0.03) & (E <= 2.0)]
    r_el = sl.icru49_el(sym, Ee) / sl.pstar_el(sym, Ee)[1] - 1
    Ez = E[(E >= 0.01) & (E <= 2.0)]
    r_nu = sl.zbl_nuclear_el(sym, Ez) / sl.pstar_el(sym, Ez)[2] - 1
    for (lo, hi, mx, rms, mean), (_, _, mxn, rmsn, meann) in zip(band_stats(Ee, r_el), band_stats(Ez, r_nu)):
        rows.append(dict(element=sym, energy_lo_MeV=lo, energy_hi_MeV=hi, icru49_electronic_vs_pstar_max_abs=mx, icru49_electronic_vs_pstar_mean=mean, zbl_nuclear_vs_pstar_nuclear_max_abs=mxn, zbl_nuclear_vs_pstar_nuclear_mean=meann))
val = pd.DataFrame(rows)
val.to_csv(TAB / "stopping_icru49_zbl_vs_pstar_elements.csv", index=False)

# ------------------------------------------------------------------------------------------------------------------ (2) iodine and sulfur proxies
Ei = E[(E >= 0.03) & (E <= 2.0)]
I_icru, I_xe = sl.icru49_el("I", Ei), sl.pstar_el("Xe", Ei)[1]
S_icru = sl.icru49_el("S", Ei)
S_proxy = 0.5 * (sl.pstar_el("Si", Ei)[1] + sl.pstar_el("Ar", Ei)[1])
# Z-interpolation test on a known element: predict PSTAR Si (Z=14) from Al(13)-Ar(18) interpolated in Z (the same trick as S from Si/Ar), and Ar (18) from Si(14)-Mo(42)? (too far) -> Si only
pAl = np.exp(np.interp(np.log(Ei), np.log(sl.pstar_table("cp", "Al").energy_MeV), np.log(sl.pstar_table("cp", "Al").electronic)))
si_pred = (5 / 6) * pAl + (1 / 6) * sl.pstar_el("Ar", Ei)[1]       # Z = 14 between Z=13 (weight 5/6) and Z=18 (1/6)
r_zint = si_pred / sl.pstar_el("Si", Ei)[1] - 1
prox = []
for (lo, hi, mx, rms, mean), (_, _, mx2, _, mean2), (_, _, mx3, _, mean3) in zip(band_stats(Ei, I_xe / I_icru - 1), band_stats(Ei, S_proxy / S_icru - 1), band_stats(Ei, r_zint)):
    prox.append(dict(energy_lo_MeV=lo, energy_hi_MeV=hi, iodine_Xe_proxy_over_ICRU49_I_minus1_max_abs=mx, iodine_mean=mean, sulfur_SiAr_mean_proxy_over_ICRU49_S_minus1_max_abs=mx2, sulfur_mean=mean2,
                     Z_interpolation_test_Si_from_Al_Ar_max_abs=mx3))
prox = pd.DataFrame(prox)
prox.to_csv(TAB / "stopping_proxy_tests_iodine_sulfur.csv", index=False)

# CsI and NaI (PSTAR compounds) as direct tests of the iodine treatment: additive sum with ICRU49 Cs / Na and (a) ICRU49 I, (b) Xe-proxy I
iod = []
for name, (cat, f_cat) in {"CsI": ("Cs", None), "NaI": ("Na", None)}.items():
    A_c, A_i = sl.A_OF[cat], sl.A_OF["I"]
    w_c, w_i = A_c / (A_c + A_i), A_i / (A_c + A_i)
    ref = sl.pstar_compound(name, Ei)[1]
    for lab, S_I in (("I = ICRU49 fit", I_icru), ("I = Xe PSTAR proxy", I_xe)):
        add = w_c * sl.icru49_el(cat, Ei) + w_i * S_I
        for (lo, hi, mx, rms, mean) in band_stats(Ei, add / ref - 1):
            iod.append(dict(compound=name, iodine_treatment=lab, energy_lo_MeV=lo, energy_hi_MeV=hi, additive_over_pstar_compound_minus1_max_abs=mx, mean=mean))
iod = pd.DataFrame(iod)
iod.to_csv(TAB / "stopping_iodide_compound_tests.csv", index=False)

# ------------------------------------------------------------------------------------------------------------------ (3) Bragg additivity tests on PSTAR compounds
COMP = {"Polyethylene": {"C": 1, "H": 2}, "Polystyrene": {"C": 1, "H": 1}, "PMMA": {"C": 5, "H": 8, "O": 2}, "PET": {"C": 10, "H": 8, "O": 4}, "Nylon": {"C": 6, "H": 11, "N": 1, "O": 1}, "Kapton": {"C": 22, "H": 10, "N": 2, "O": 5},
        "Water": {"H": 2, "O": 1}, "SiO2": {"Si": 1, "O": 2}, "Al2O3": {"Al": 2, "O": 3}, "CaF2": {"Ca": 1, "F": 2}, "LiF": {"Li": 1, "F": 1}}
ORG = ["Polyethylene", "Polystyrene", "PMMA", "PET", "Nylon", "Kapton"]
ad = []
Ea = E[(E >= 0.05) & (E <= 2.0)]
for name, form in COMP.items():
    mt = sum(n * sl.A_OF[e] for e, n in form.items())
    add = sum(n * sl.A_OF[e] / mt * (el_any(e, Ea) if e != "Al" else np.exp(np.interp(np.log(Ea), np.log(sl.pstar_table("cp", "Al").energy_MeV), np.log(sl.pstar_table("cp", "Al").electronic)))) for e, n in form.items())
    ref = sl.pstar_compound(name, Ea)[1]
    for lo, hi, mx, rms, mean in band_stats(Ea, add / ref - 1, [b for b in BANDS if b[1] <= 2.0]):
        ad.append(dict(compound=name, group="organic" if name in ORG else ("water (H phase)" if name == "Water" else "oxide/fluoride"), energy_lo_MeV=lo, energy_hi_MeV=hi, additive_over_pstar_compound_minus1_max_abs=mx, mean=mean))
ad = pd.DataFrame(ad)
ad.to_csv(TAB / "stopping_bragg_additivity_tests.csv", index=False)
# above 2 MeV only the elements with PSTAR tables can be added: SiO2 (Si, O) and the organics (C, H, N, O)
ad2 = []
Eh = E[(E > 2.0)]
for name in ("Polyethylene", "Polystyrene", "PMMA", "PET", "Nylon", "Kapton", "Water", "SiO2"):
    form = COMP[name]
    mt = sum(n * sl.A_OF[e] for e, n in form.items())
    add = sum(n * sl.A_OF[e] / mt * sl.pstar_el(e, Eh)[0] for e, n in form.items())
    ref = sl.pstar_compound(name, Eh)[0]
    for lo, hi, mx, rms, mean in band_stats(Eh, add / ref - 1, [b for b in BANDS if b[0] >= 2.0]):
        ad2.append(dict(compound=name, energy_lo_MeV=lo, energy_hi_MeV=hi, additive_over_pstar_total_minus1_max_abs=mx, mean=mean))
pd.DataFrame(ad2).to_csv(TAB / "stopping_bragg_additivity_tests_above_2MeV.csv", index=False)

# ------------------------------------------------------------------------------------------------------------------ (4) uncertainty envelope for each untabulated layer
grid = np.geomspace(0.001, 1e4, 300)


def band_fun(vals, bands):
    """piecewise-linear in ln E through band mid-points; constant outside"""
    mids = np.array([np.sqrt(lo * hi) for lo, hi, *_ in bands])
    return lambda e: np.interp(np.log(e), np.log(mids), vals)


def envelope(formula):
    w = sl.mass_fractions(formula)
    tot = sl.bragg_compound(formula, grid, "proxy")["electronic"]
    comp = {el: w[el] * np.asarray(sl.element_source("proxy", el)(grid)[1]) / tot for el in w}      # fractional contribution of each element to S_el
    org = sum(comp.get(e, 0) for e in ("C", "H", "N"))
    inorg_ox = sum(comp.get(e, 0) for e in ("O", "Sn"))
    heavy = sum(comp.get(e, 0) for e in ("Pb", "Mo"))
    # ranges per band (max |deviation|, from the tests above); the 2-10 and 10-1000 MeV bands use only PSTAR-element tests (iodine/sulfur proxies are not testable there: the last tested band is extended)
    iod_b = prox.iodine_Xe_proxy_over_ICRU49_I_minus1_max_abs.to_numpy()
    s_b = prox.sulfur_SiAr_mean_proxy_over_ICRU49_S_minus1_max_abs.to_numpy()
    iodide = iod[iod.iodine_treatment == "I = Xe PSTAR proxy"].groupby("energy_lo_MeV").additive_over_pstar_compound_minus1_max_abs.max().reindex([b[0] for b in BANDS]).to_numpy()
    org_b = ad[ad.group == "organic"].groupby("energy_lo_MeV").additive_over_pstar_compound_minus1_max_abs.max().reindex([b[0] for b in BANDS]).to_numpy()
    ox_b = ad[ad.group == "oxide/fluoride"].groupby("energy_lo_MeV").additive_over_pstar_compound_minus1_max_abs.max().reindex([b[0] for b in BANDS]).to_numpy()
    org_hi = pd.DataFrame(ad2).groupby("energy_lo_MeV").additive_over_pstar_total_minus1_max_abs.max()

    def ext(v, hi_v=None):                                     # fill bands above 2 MeV: PSTAR-element tests where available, else extend the last tested band (assumption, stated in the report)
        v = np.array(v, float)
        for k in (4, 5):
            if np.isnan(v[k]):
                v[k] = hi_v[k] if hi_v is not None and not np.isnan(hi_v[k]) else v[3]
        return v
    org_full = np.array(org_b, float)
    for k, (lo, hi) in enumerate(BANDS):
        if lo >= 2.0 and lo in org_hi.index:
            org_full[k] = org_hi[lo]
    org_full = ext(org_full)
    ox_full = ext(ox_b)
    iod_full = ext(np.where(np.isnan(iod_b), np.nan, np.maximum(iod_b, np.nan_to_num(iodide))))
    s_full = ext(s_b)
    f = lambda v: band_fun(v, BANDS)(grid)   # noqa: E731
    u_I = comp.get("I", 0) * f(iod_full)
    u_S = comp.get("S", 0) * f(s_full)
    u_org = org * f(org_full)
    u_ox = (inorg_ox) * f(ox_full)
    u_heavy = heavy * 0.0                                       # Pb, Mo, Au: PSTAR element tables themselves (no proxy); their own uncertainty is not quantified here (see report)
    r_lin = u_I + u_S + u_org + u_ox + u_heavy
    r_quad = np.sqrt(u_I**2 + u_S**2 + u_org**2 + u_ox**2)
    floor = 0.02                                                # lower bound of the envelope: stopping tables are never better than ~2 % at the stopping maximum (assumption, stated)
    return pd.DataFrame({"energy_MeV": grid, "u_iodine": u_I, "u_sulfur": u_S, "u_organic_additivity": u_org, "u_oxide_additivity": u_ox, "range_linear_sum": np.maximum(r_lin, floor), "range_quadrature": np.maximum(r_quad, floor)})


envs = {}
for form, layer in (("ThMA2MA2Pb3I10", "perovskite"), ("MoS2", "MoS2"), ("FTO", "FTO")):
    envs[layer] = envelope(form)
    envs[layer].to_csv(TAB / f"stopping_uncertainty_envelope_{layer}.csv", index=False)

# ------------------------------------------------------------------------------------------------------------------ (5) tables for the alternative model and variants
LAYERS = {"perovskite": "ThMA2MA2Pb3I10", "MoS2": "MoS2", "FTO": "FTO"}
for var in ("proxy", "icru49_IS", "icru49_all"):
    for layer, form in LAYERS.items():
        sl.write_table(MT / f"stopping_{layer}_{var}.csv", form, var)
for layer, form in LAYERS.items():
    env = envs[layer]
    for tag, sgn in (("low", -1), ("high", 1)):
        sl.write_table(MT / f"stopping_{layer}_proxy_{tag}.csv", form, "proxy", scale=lambda e, env=env, sgn=sgn: 1 + sgn * np.interp(np.log(e), np.log(env.energy_MeV), env.range_linear_sum))

# comparison table of the variants for the perovskite: components at selected energies
rows = []
for var in ("proxy", "icru49_IS", "icru49_all"):
    b = sl.bragg_compound("ThMA2MA2Pb3I10", np.array([0.05, 0.1, 0.2, 0.3, 0.5, 1, 2, 3, 5, 10]), var)
    for i, e in enumerate([0.05, 0.1, 0.2, 0.3, 0.5, 1, 2, 3, 5, 10]):
        rows.append(dict(variant=var, energy_MeV=e, total=b["total"][i], electronic=b["electronic"][i], nuclear=b["nuclear"][i]))
cmp_ = pd.DataFrame(rows)
base = sl.bragg_compound("ThMA2MA2Pb3I10", np.array([0.05, 0.1, 0.2, 0.3, 0.5, 1, 2, 3, 5, 10]), "proxy")["total"]
cmp_["total_over_proxy"] = cmp_.total / np.tile(base, 3)
cmp_["builtin_baseline_total"] = np.tile(materials.stopping_power(np.array([0.05, 0.1, 0.2, 0.3, 0.5, 1, 2, 3, 5, 10]), "ThMA2MA2Pb3I10"), 3)
cmp_.to_csv(TAB / "stopping_variants_perovskite.csv", index=False)
print(prox.round(3).to_string())
print(iod.round(3).to_string())
print(ad.pivot_table(index="compound", columns="energy_lo_MeV", values="additive_over_pstar_compound_minus1_max_abs").round(3).to_string())
print(val.groupby("element")[["icru49_electronic_vs_pstar_max_abs", "zbl_nuclear_vs_pstar_nuclear_max_abs"]].max().round(3).to_string())
print(envs["perovskite"].iloc[::25].round(4).to_string())
print(cmp_[cmp_.energy_MeV.isin([0.1, 0.3, 1, 3])].round(3).to_string())

# ------------------------------------------------------------------------------------------------------------------ figures
fig, ax = plt.subplots(1, 3, figsize=(14, 4.2))
Ep = np.geomspace(0.03, 2.0, 200)
for sym, c in zip(("H", "C", "O", "Si", "Pb", "Au", "Xe"), ("C0", "C1", "C2", "C3", "C4", "C5", "C6")):
    ax[0].semilogx(Ep, (sl.icru49_el(sym, Ep) / sl.pstar_el(sym, Ep)[1] - 1) * 100, c, label=sym)
ax[0].set(xlabel="proton energy (MeV)", ylabel="ICRU49 fit / PSTAR electronic - 1 (%)", title="ICRU49 elemental fit (Geant4 coding) vs PSTAR", ylim=(-12, 12))
ax[0].legend(fontsize=7, ncol=2)
Ez = np.geomspace(0.01, 2.0, 200)
for sym, c in zip(("H", "C", "O", "Si", "Pb", "Au"), ("C0", "C1", "C2", "C3", "C4", "C5")):
    ax[1].semilogx(Ez, (sl.zbl_nuclear_el(sym, Ez) / sl.pstar_el(sym, Ez)[2] - 1) * 100, c, label=sym)
ax[1].set(xlabel="proton energy (MeV)", ylabel="ZBL nuclear / PSTAR nuclear - 1 (%)", title="ZBL universal nuclear stopping vs PSTAR nuclear", ylim=(-30, 30))
ax[1].legend(fontsize=7, ncol=2)
ax[2].semilogx(Ei, (I_xe / I_icru - 1) * 100, "C0", label="I: Xe proxy / ICRU49 I")
ax[2].semilogx(Ei, (S_proxy / S_icru - 1) * 100, "C1", label="S: mean(Si, Ar) / ICRU49 S")
for name, cat, c in (("CsI", "Cs", "C2"), ("NaI", "Na", "C3")):
    A_c, A_i = sl.A_OF[cat], sl.A_OF["I"]
    ref = sl.pstar_compound(name, Ei)[1]
    ax[2].semilogx(Ei, ((A_c * sl.icru49_el(cat, Ei) + A_i * I_xe) / (A_c + A_i) / ref - 1) * 100, c, ls="--", label=f"{name}: additive (Xe proxy for I) / PSTAR {name}")
ax[2].axhline(0, color="k", lw=0.5)
ax[2].set(xlabel="proton energy (MeV)", ylabel="deviation (%)", title="Iodine and sulfur proxies: independent tests", ylim=(-25, 25))
ax[2].legend(fontsize=6.5)
fig.tight_layout()
for ext, kw in (("png", dict(dpi=300)), ("pdf", {}), ("svg", {})):
    fig.savefig(FIG / f"v8_fig01_stopping_validation.{ext}", bbox_inches="tight", **kw)
fig, ax = plt.subplots(figsize=(6.8, 4.4))
env = envs["perovskite"]
for c, lab in (("u_iodine", "iodine proxy"), ("u_sulfur", "sulfur proxy"), ("u_organic_additivity", "organic (C,H,N) additivity"), ("u_oxide_additivity", "oxide additivity (O, Sn)")):
    ax.semilogx(env.energy_MeV, env[c] * 100, label=lab)
ax.semilogx(env.energy_MeV, env.range_linear_sum * 100, "k-", lw=2, label="envelope used (linear sum, floor 2 %)")
ax.set(xlim=(0.03, 100), xlabel="proton energy (MeV)", ylabel="relative stopping-power range for the perovskite (%)", title="Defensible stopping-power uncertainty range, perovskite layer")
ax.title.set_fontsize(9)
ax.legend(fontsize=7)
for ext, kw in (("png", dict(dpi=300)), ("pdf", {}), ("svg", {})):
    fig.savefig(FIG / f"v8_fig02_stopping_uncertainty_envelope.{ext}", bbox_inches="tight", **kw)
