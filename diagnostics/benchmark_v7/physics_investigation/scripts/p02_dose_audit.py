"""Task 2: audit of the CSDA absorbed-dose calculation.  python -I physics_investigation/scripts/p02_dose_audit.py   (after p01)
1 unit/normalisation checks; 2 independent re-implementation of the whole stack transport and dose (own range integral, own inversion) vs transport.csda;
3 layer-wise dose, MULASSIS vs CSDA with the built-in and with the PSTAR-based reference stopping power of the three untabulated layers;
4 numerical convergence, stopped-proton share, electronic vs nuclear share; 5 order-of-magnitude bounds for delta-electron escape, oblique path length
(Highland, upper bound) and nuclear interactions.  Estimates are labelled as such; nothing is calibrated to MULASSIS."""
import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from common import *  # noqa: E402,F401,F403

cfg = load_cfg()
L_p, areal_p = perovskite_layer(cfg)
spec = load_spectra()
REFS = {n: str(TAB / f"reference_stopping_bragg_{m}.csv") for n, m in (("perovskite", "ThMA2MA2Pb3I10"), ("MoS2", "MoS2"), ("FTO", "FTO"))}
SWAP = {n: {"stopping_file": p} for n, p in REFS.items()}
out_lines = []

# -------------------------------------------------------------------------------------------------------------------- 1 units and normalisation
checks = []
checks.append(("1 MeV/cm2 absorbed in 1 g/cm2 -> Gy", damage.tid_gy(1.0, 1.0, 1.0), 1.602176634e-10, "J/MeV x 1e3 g/kg: 1 MeV/g = 1.602e-10 Gy"))
checks.append(("perovskite areal density (g/cm2)", areal_p, 1.85 * 0.6e-4, "rho x t, 0.6 um = 6e-5 cm"))
checks.append(("1 rad = 0.01 Gy (MULASSIS dose in rad)", 0.01, 0.01, "dose_Gy = dose_rad x 0.01 (mulassis_native.RAD_TO_GY)"))
# one proton/cm2 at 10 MeV deposits ~ S(10 MeV)*areal in a thin layer -> dose = S*1.602e-10 Gy per (proton/cm2) (S in MeV cm2/g)
S10 = float(materials.stopping_power(np.array([10.0]), PEROV)[0])
E_out = float(materials.slab_exit(np.array([10.0]), PEROV, areal_p)[0])
checks.append(("thin-layer limit: dose per (p/cm2) at 10 MeV = S x 1.602e-10 Gy", damage.tid_gy(1.0, 10.0 - E_out, areal_p), S10 * 1.602176634e-10, "layer 0.6 um: energy loss ~0.2 % of E, so exit-energy and S agree to ~0.1 %"))
pd.DataFrame([dict(check=a, computed=b, expected=c, note=d, rel_diff=b / c - 1) for a, b, c, d in checks]).to_csv(TAB / "dose_unit_checks.csv", index=False)
for a, b, c, d in checks:
    assert abs(b / c - 1) < 2e-3, (a, b, c)

# -------------------------------------------------------------------------------------------------------------------- 2 independent re-implementation


def indep_stack_dose(cfg, t, layer_models=None):
    """Own end-to-end CSDA: same incident sampling as transport.csda, but the range integral (400 001-point log grid, trapezoid in ln E) and the
    range->energy inversion are written here, not taken from materials._range_table / slab_exit. S(E) and the R0 anchor are shared inputs."""
    c = copy.deepcopy(cfg)
    c["cell"]["layers"][0]["thickness_um"] = float(t)
    inc, _, _ = dc.incident_spectrum(c)
    edges = inc.edges_MeV
    nb = len(edges) - 1
    sub = max(1, math.ceil(6400 * np.log10(edges[-1] / edges[0]) / nb))
    fe = np.concatenate([np.geomspace(a, b, sub, endpoint=False) for a, b in zip(edges[:-1], edges[1:])] + [edges[-1:]])
    N, E = np.repeat(inc.phi, sub) * np.diff(fe), np.sqrt(fe[:-1] * fe[1:])
    doses = {}
    for L in c["cell"]["layers"]:
        model = (layer_models or {}).get(L["name"], materials.layer_model(L))
        areal = L["density_g_cm3"] * L["thickness_um"] * 1e-4
        tab = materials._table(model)
        E0 = tab[2] if tab else 1e-5
        eg = np.geomspace(E0, 1e4, 400001)
        s = materials.stopping_power(eg, model)
        R0 = tab[4] if tab else 2 * E0 / s[0]
        lnE = np.log(eg)
        Rg = R0 + np.concatenate([[0], np.cumsum(0.5 * (eg[1:] / s[1:] + eg[:-1] / s[:-1]) * np.diff(lnE))])
        R_in = np.where(E < E0, Rg[0] * np.sqrt(np.maximum(E, 0) / E0), np.interp(E, eg, Rg))
        r_out = R_in - areal
        Eout = np.where(r_out < Rg[0], E0 * (np.maximum(r_out, 0) / Rg[0]) ** 2, np.interp(r_out, Rg, eg))
        Eout = np.where((E <= 0) | (r_out <= 0), 0.0, Eout)
        doses[L["name"]] = damage.tid_gy(N, E - Eout, areal)
        E = Eout
    return doses


rows = []
for t in THICK:
    lib = {r["layer"]: r["dose_Gy"] for r in csda_run(cfg, t)["rows"]}
    ind = indep_stack_dose(cfg, t)
    for n in lib:
        rows.append(dict(thickness_um=t, layer=n, library_Gy=lib[n], independent_Gy=ind[n], rel_diff=ind[n] / lib[n] - 1))
ind_df = pd.DataFrame(rows)
ind_df.to_csv(TAB / "dose_independent_reimplementation.csv", index=False)
print("independent vs library, max |rel diff|:", ind_df.rel_diff.abs().max())

# direct RK4 spot check of the perovskite exit energy (no range table at all)
rk = []
for E0 in (0.1, 0.3, 0.5, 1.0, 2.0, 5.0, 10.0):
    e = np.array([E0])
    n = 20000
    h = areal_p / n
    f = lambda x: -materials.stopping_power(np.maximum(x, 1e-9), PEROV)  # noqa: E731
    for _ in range(n):
        k1 = f(e); k2 = f(e + 0.5 * h * k1); k3 = f(e + 0.5 * h * k2); k4 = f(e + h * k3)   # noqa: E702
        e = np.maximum(e + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4), 0)
    lib_out = float(materials.slab_exit(np.array([E0]), PEROV, areal_p)[0])
    rk.append(dict(entrance_MeV=E0, exit_RK4_MeV=float(e[0]), exit_library_MeV=lib_out, loss_RK4_MeV=E0 - float(e[0]), loss_library_MeV=E0 - lib_out, rel_diff_of_loss=(E0 - lib_out) / (E0 - float(e[0])) - 1))
pd.DataFrame(rk).to_csv(TAB / "perovskite_exit_energy_rk4_check.csv", index=False)

# -------------------------------------------------------------------------------------------------------------------- 3 layer-wise comparison
mcl = pd.read_csv(VR / "tables" / "mulassis_dose_summary.csv")
mcl = mcl[mcl.simulation.isin(["T005_dose", "T025_dose", "T050_dose", "T100_dose_105737"])]
lw = []
for t in THICK:
    base = csda_run(cfg, t)
    sw = csda_run(cfg, t, SWAP)
    for i, r in enumerate(base["rows"]):
        m = mcl[(mcl.thickness_um == t) & (mcl.layer == r["layer"])].iloc[0]
        lw.append(dict(thickness_um=t, layer=r["layer"], layer_stopping_source=materials.stopping_source(next(x["material"] for x in cfg["cell"]["layers"] if x["name"] == r["layer"])),
                       mc_status=m.classification, mc_dose_Gy=m.dose_Gy, mc_rel_stat_error_pct=m.rel_stat_error_pct, csda_baseline_Gy=r["dose_Gy"], csda_reference_stopping_Gy=sw["rows"][i]["dose_Gy"],
                       gap_baseline_pct=(m.dose_Gy / r["dose_Gy"] - 1) * 100, gap_reference_stopping_pct=(m.dose_Gy / sw["rows"][i]["dose_Gy"] - 1) * 100))
lw = pd.DataFrame(lw)
lw.to_csv(TAB / "layerwise_dose_gap_baseline_vs_reference_stopping.csv", index=False)
print(lw.round(2).to_string())

# -------------------------------------------------------------------------------------------------------------------- 4 numerical behaviour
num = []
for t in THICK:
    for ppd in (800, 6400, 51200):
        r = csda_run(cfg, t, ppd=ppd)
        iP = [x["layer"] for x in r["rows"]].index("perovskite")
        num.append(dict(thickness_um=t, points_per_decade=ppd, perovskite_dose_Gy=r["rows"][iP]["dose_Gy"], electronic_Gy=r["rows"][iP]["dose_electronic_Gy"]))
num = pd.DataFrame(num)
num["rel_to_6400"] = num.perovskite_dose_Gy / num.groupby("thickness_um").perovskite_dose_Gy.transform(lambda s: s.iloc[1]) - 1
num.to_csv(TAB / "dose_numerical_convergence.csv", index=False)

stop = []
for t in THICK:
    for label, ov in (("built-in", None), ("reference stopping", {"perovskite": {"stopping_file": REFS["perovskite"]}})):
        r = csda_run(cfg, t, ov)
        cen, f = r["centres"], r["fluence_bin"]
        model = materials.layer_model(next(L for L in copy.deepcopy(cfg["cell"]["layers"]) if L["name"] == "perovskite")) if ov is None else Path(REFS["perovskite"])
        # per-bin dose with the library function, so "stops in the layer" = exit energy 0
        edges = r["edges"]
        Es, Ns, Ei = [], [], []
        for lo, hi, ff in zip(edges[:-1], edges[1:], f):
            if ff > 0:
                e = np.geomspace(lo, hi, 65)
                Es.append(np.sqrt(e[:-1] * e[1:]))
                Ns.append(np.full(64, ff / 64))
        E, N = np.concatenate(Es), np.concatenate(Ns)
        Eo = materials.slab_exit(E, model, areal_p)
        tot = damage.tid_gy(N, E - Eo, areal_p)
        stp = Eo == 0
        stop.append(dict(thickness_um=t, perovskite_stopping=label, dose_Gy=tot, fraction_of_entrance_fluence_stopping_in_layer_pct=100 * N[stp].sum() / N.sum(), share_of_layer_dose_from_stopped_protons_pct=100 * damage.tid_gy(N[stp], E[stp], areal_p) / tot,
                         highest_energy_that_stops_in_layer_MeV=float(E[stp].max()) if stp.any() else 0.0, electronic_share_of_dose_pct=100 * damage.tid_gy(N, materials.electronic_loss(E, Eo, model), areal_p) / tot))
pd.DataFrame(stop).to_csv(TAB / "dose_stopped_protons_and_nuclear_share.csv", index=False)

# -------------------------------------------------------------------------------------------------------------------- 5 bounds on effects the CSDA model omits
Z_A, I_p = materials._params(PEROV)
mc2 = materials.ME_C2


def tcut_for_range(areal):                                    # delta-electron energy (MeV) whose Katz-Penfold CSDA range equals `areal` (g/cm2), 0.01 < T < 2.5 MeV
    T = np.geomspace(1e-3, 2.5, 20000)
    R = 0.412 * T ** (1.265 - 0.0954 * np.log(T))
    return float(np.interp(areal, R, T))


Tc = tcut_for_range(areal_p)
est = []
for t in THICK:
    r = csda_run(cfg, t, {"perovskite": {"stopping_file": REFS["perovskite"]}})
    cen, f = r["centres"], r["fluence_bin"]
    S = np.exp(np.interp(np.log(cen), np.log(pd.read_csv(REFS["perovskite"]).energy_MeV), np.log(pd.read_csv(REFS["perovskite"]).total)))
    dd = f * S                                                   # first-order dose density (reference stopping)
    g = 1 + cen / materials.MP_C2
    b2 = 1 - 1 / g**2
    Tmax = 2 * mc2 * b2 * g * g / (1 + 2 * g * mc2 / materials.MP_C2 + (mc2 / materials.MP_C2) ** 2)
    denom = 0.5 * np.log(2 * mc2 * b2 * g * g * Tmax / I_p**2) - b2
    f_esc = np.where(Tmax > Tc, (0.5 * np.log(np.maximum(Tmax, Tc) / Tc) - 0.5 * b2 * (1 - Tc / np.maximum(Tmax, Tc))) / denom, 0.0)
    Tc2 = 0.08814                                               # the e- threshold actually in force in the perovskite (88.14 keV, printed in every MULASSIS report; see p07)
    f_esc2 = np.where(Tmax > Tc2, (0.5 * np.log(np.maximum(Tmax, Tc2) / Tc2) - 0.5 * b2 * (1 - Tc2 / np.maximum(Tmax, Tc2))) / denom, 0.0)
    # Highland (upper bound: scattering strength of the lowest energy in the path, i.e. the perovskite-entrance energy) through coverglass + Au + graphene
    X0 = {"coverglass": 27.05, "Au": 6.46, "graphene": 42.70}      # g/cm2, PDG (SiO2 fused quartz, Au, carbon) - quoted from memory of the PDG tables, +-2 % irrelevant here
    x_over_X0 = sum(L["density_g_cm3"] * (t if L["name"] == "coverglass" else L["thickness_um"]) * 1e-4 / X0[L["name"]] for L in cfg["cell"]["layers"][:3])
    bcp = (cen**2 + 2 * cen * materials.MP_C2) / (cen + materials.MP_C2)          # beta c p, MeV
    beta2 = b2
    th0 = 13.6 / bcp * np.sqrt(x_over_X0) * (1 + 0.038 * np.log(x_over_X0 / beta2))
    th0 = np.clip(th0, 0, 0.5)
    path_excess = th0**2                                         # <1/cos> - 1 for a Gaussian small-angle space distribution
    est.append(dict(thickness_um=t, delta_escape_Tcut_keV=Tc * 1e3, dose_weighted_fraction_of_electronic_loss_in_deltas_above_Tcut_pct_UPPER_BOUND=100 * (dd * f_esc).sum() / dd.sum(),
                    delta_threshold_in_force_keV=Tc2 * 1e3, dose_weighted_fraction_in_deltas_above_threshold_IN_FORCE_pct=100 * (dd * f_esc2).sum() / dd.sum(),
                    dose_weighted_mean_excess_path_factor_pct_HIGHLAND_UPPER_BOUND=100 * (dd * path_excess).sum() / dd.sum(),
                    dose_weighted_median_theta0_rad=float(np.interp(0.5, np.cumsum(dd) / dd.sum(), th0)),
                    share_of_dose_with_theta0_at_or_above_0p5rad_pct=100 * dd[np.clip(th0, 0, 0.5) >= 0.5 - 1e-12].sum() / dd.sum(),
                    nuclear_inelastic_interaction_probability_UPPER_BOUND=(2.2 * t * 1e-4) / 100.0, nuclear_note="areal density of the glass / lambda_I with lambda_I >= 100 g/cm2 (order of magnitude for Si/O, ~110 g/cm2 PDG)"))
est = pd.DataFrame(est)
est.to_csv(TAB / "omitted_effects_order_of_magnitude_bounds.csv", index=False)
print(est.round(5).to_string())

# 100 um omnidirectional (11:11:24 run) vs planar (10:47:33): measured indicator of the oblique-path effect on the perovskite dose (cut-INCOMPATIBLE run family: indicator only)
b4 = pd.read_csv(VR / "processed_data" / "mulassis_boundary4_spectra_all_runs.csv")
b4 = b4[(b4.thickness_um == 100) & (b4.bdy == 4) & (b4.amn == 0) & (b4.amx == 90)]
edges = spec[100].energy_lo_MeV.to_numpy().tolist() + [spec[100].energy_hi_MeV.iloc[-1]]
om = b4[b4.kind == "omni"].sort_values("elo_keV").value.to_numpy()
pl = b4[(b4.kind == "planar") & b4.time.str.contains("10:47:33")].sort_values("elo_keV").value.to_numpy()
d_om = layer_dose_from_bins(om, np.array(edges), Path(REFS["perovskite"]), areal_p)[0]
d_pl = layer_dose_from_bins(pl, np.array(edges), Path(REFS["perovskite"]), areal_p)[0]
omni_row = dict(thickness_um=100, run_planar="10:47:33", run_omni="11:11:24", forward_fluence_omni_over_planar=om.sum() / pl.sum() - 1, perovskite_dose_omni_over_planar_reference_stopping=d_om / d_pl - 1,
                note="indicator only: the omnidirectional and planar blocks come from different 100 um runs whose production cuts were not verified compatible; the omnidirectional fluence weights each crossing by 1/cos(theta)")
pd.DataFrame([omni_row]).to_csv(TAB / "omni_vs_planar_100um_indicator.csv", index=False)
print(omni_row)

# -------------------------------------------------------------------------------------------------------------------- figures
fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
lw2 = lw[lw.thickness_um.isin(CONFIG_MATCHED)]
layers = list(dict.fromkeys(lw.layer))
w = 0.12
for k, t in enumerate(CONFIG_MATCHED):
    d = lw2[lw2.thickness_um == t].set_index("layer").loc[layers]
    ax[0].bar(np.arange(len(layers)) + (k - 1) * 0.27, d.gap_baseline_pct, 0.25, label=f"{t} um glass", color=f"C{k}")
    ax[1].bar(np.arange(len(layers)) + (k - 1) * 0.27, d.gap_reference_stopping_pct, 0.25, label=f"{t} um glass", color=f"C{k}")
for a, ttl in zip(ax, ("built-in CSDA (Bethe fallback in perovskite, MoS2, FTO)", "CSDA with PSTAR-based reference stopping in those three layers")):
    a.set_xticks(np.arange(len(layers)), layers, rotation=30, ha="right", fontsize=8)
    a.axhline(0, color="k", lw=0.6)
    a.set(ylabel="(MULASSIS - CSDA) / CSDA dose (%)", title=ttl, ylim=(-12, 62))
    a.title.set_fontsize(9)
ax[0].legend(fontsize=7)
fig.suptitle("Layer-wise dose gap, configuration-matched runs (5, 25, 50 um)", fontsize=10)
savefig(fig, "p02_layerwise_dose_gap_baseline_vs_reference")
fig, ax = plt.subplots(figsize=(6.5, 4.3))
wf = pd.read_csv(TAB / "perovskite_dose_stopping_power_whatif.csv")
x = np.arange(len(wf))
ax.bar(x - 0.27, wf.gap_baseline_pct, 0.25, label="built-in CSDA (CSDA entrance spectrum)", color="C3")
ax.bar(x, wf.gap_with_reference_stopping_total_pct, 0.25, label="reference stopping, CSDA entrance spectrum", color="C0")
ax.bar(x + 0.27, wf.gap_reference_stopping_on_mc_spectrum_total_pct, 0.25, label="reference stopping, MULASSIS entrance spectrum", color="C2")
ax.set_xticks(x, [f"{t} um" + ("\n(100 um: cuts incompatible)" if t == 100 else "") for t in wf.thickness_um], fontsize=8)
ax.axhline(0, color="k", lw=0.6)
ax.set(ylabel="(MULASSIS - model) / model perovskite dose (%)", title="Perovskite-layer dose gap vs the stopping-power model of the layer")
ax.title.set_fontsize(9)
ax.legend(fontsize=7)
savefig(fig, "p02_perovskite_dose_gap_vs_stopping_model")
