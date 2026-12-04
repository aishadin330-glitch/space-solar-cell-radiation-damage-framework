"""Task 1: stopping-power audit.  python -I physics_investigation/scripts/p01_stopping_power.py   (after fetch_pstar_elements.py)
(a) inventory of what the built-in model uses per layer; (b) test of the Bethe fallback against NIST PSTAR where a PSTAR table exists (SiO2, Au, graphite);
(c) Bragg-additive PSTAR reference for perovskite / MoS2 / FTO (surrogates stated) vs the built-in fallback; (d) table-interpolation error;
(e) what-if: perovskite-layer CSDA dose with the reference stopping power instead of the built-in fallback (sensitivity, NOT a calibration)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from common import *  # noqa: E402,F401,F403

PST = REF / "pstar_elements"
cfg = load_cfg()
ELS = {"H": "H", "C": "C_graphite", "N": "N", "O": "O", "Mo": "Mo", "Sn": "Sn", "Pb": "Pb"}
SURROGATE = {"I": ("Xe",), "S": ("Si", "Ar")}      # I (Z=53) -> Xe PSTAR (Z=54, gas phase); S (Z=16) -> mean of Si (14) and Ar (18)
E_GRID = np.geomspace(1e-3, 1e3, 721)


def pstar(name):
    d = pd.read_csv(PST / f"pstar_{name}.csv", comment="#")
    return d


def interp(d, col, E):
    return np.exp(np.interp(np.log(E), np.log(d.energy_MeV), np.log(d[col])))


def el_curve(el, col, E):
    names = SURROGATE.get(el, (ELS.get(el),))
    return np.mean([interp(pstar(n), col, E) for n in names], axis=0)


def mass_fractions(formula):
    m = {el: n * materials.ELEMENTS[el][1] for el, n in materials.FORMULAS[formula].items()}
    tot = sum(m.values())
    return {el: v / tot for el, v in m.items()}


def bragg(formula, E):
    w = mass_fractions(formula)
    return {col: sum(w[el] * el_curve(el, col, E) for el in w) for col in ("electronic", "nuclear", "total")}


def bethe_fallback(E, formula):
    """Line-by-line replica of materials.stopping_power's Bethe branch (asserted equal to the library below)."""
    z_a, I = materials._params(formula)
    g = 1 + E / materials.MP_C2
    b2 = 1 - 1 / g**2
    f = lambda e: materials.K * z_a / (1 - 1 / (1 + e / materials.MP_C2) ** 2) * (np.log(2 * materials.ME_C2 * (1 - 1 / (1 + e / materials.MP_C2) ** 2) * (1 + e / materials.MP_C2) ** 2 / I) - (1 - 1 / (1 + e / materials.MP_C2) ** 2))  # noqa: E731
    return np.where(E >= materials.E_FLOOR, f(np.maximum(E, materials.E_FLOOR)), f(materials.E_FLOOR) * np.sqrt(np.maximum(E, 0) / materials.E_FLOOR))


# replica fidelity: GaAs has no table, so the library itself runs the Bethe branch
assert np.allclose(bethe_fallback(E_GRID, "GaAs"), materials.stopping_power(E_GRID, "GaAs"), rtol=1e-12), "Bethe replica differs from materials.stopping_power"

# ------------------------------------------------------------------------------------------------------------------------------- (a) inventory
inv = []
for L in cfg["cell"]["layers"]:
    mat = L["material"]
    tab = mat in materials._TABULATED
    z_a, I = materials._params(mat) if mat in materials.FORMULAS else (np.nan, np.nan)
    inv.append(dict(layer=L["name"], material=mat, thickness_um=L["thickness_um"], density_g_cm3=L["density_g_cm3"], areal_mg_cm2=L["density_g_cm3"] * L["thickness_um"] * 1e-1,
                    stopping_source=materials.stopping_source(mat),
                    model=("PSTAR total (electronic+nuclear) table, log-log interpolation, sqrt(E) tail below 1 keV" + ("; graphene uses the PSTAR GRAPHITE (1.7 g/cm3) table" if mat == "graphene" else "")) if tab
                    else "Bethe (no shell, Barkas, Bloch or density-effect corrections) + Bragg additivity, element I from a fixed table; below 0.3 MeV: S(0.3 MeV)*sqrt(E/0.3 MeV); electronic only (nuclear = 0)",
                    Z_over_A=z_a if not tab else np.nan, mean_excitation_I_eV=I * 1e6 if not tab else np.nan,
                    energy_validity="PSTAR: 1 keV - 10 GeV (nodes: 132 energies, log-log interpolation); tail below 1 keV is an extrapolation" if tab else "formula meaningful only above ~1 MeV (Au/Pb/I-containing compounds: higher, shell corrections); below 0.3 MeV the sqrt tail has no physical basis"))
pd.DataFrame(inv).to_csv(TAB / "stopping_model_inventory.csv", index=False)

# ------------------------------------------------------------------------------------------------------------------------------- (b) fallback vs PSTAR
rows, curves = [], {}
for mat, pname in (("SiO2", "SiO2"), ("Au", "Au"), ("graphene", "graphite")):
    d = pd.read_csv(materials._TABULATED[mat], comment="#")
    s_ref = np.exp(np.interp(np.log(E_GRID), np.log(d.energy_MeV), np.log(d.total)))
    s_el = np.exp(np.interp(np.log(E_GRID), np.log(d.energy_MeV), np.log(d.electronic)))
    s_b = bethe_fallback(E_GRID, mat)
    curves[mat] = (s_ref, s_el, np.exp(np.interp(np.log(E_GRID), np.log(d.energy_MeV), np.log(d.nuclear))), s_b)
    for E in (0.05, 0.1, 0.2, 0.3, 0.5, 1, 2, 3, 5, 10, 30, 100, 300):
        i = np.argmin(abs(E_GRID - E))
        rows.append(dict(material=mat, energy_MeV=E, pstar_total=s_ref[i], pstar_electronic=s_el[i], bethe_fallback=s_b[i], fallback_over_pstar_total=s_b[i] / s_ref[i], fallback_over_pstar_electronic=s_b[i] / s_el[i],
                         nuclear_share_pct=100 * (1 - s_el[i] / s_ref[i])))
pd.DataFrame(rows).to_csv(TAB / "bethe_fallback_vs_pstar_tabulated_materials.csv", index=False)

# interpolation error of the log-log node interpolation (leave every second node out, test on the removed nodes)
irow = []
for mat in materials._TABULATED:
    d = pd.read_csv(materials._TABULATED[mat], comment="#")
    keep, out = d.iloc[::2], d.iloc[1::2]
    out = out[(out.energy_MeV >= keep.energy_MeV.min()) & (out.energy_MeV <= keep.energy_MeV.max())]
    r = np.exp(np.interp(np.log(out.energy_MeV), np.log(keep.energy_MeV), np.log(keep.total))) / out.total.to_numpy() - 1
    for lo, hi in ((0.001, 0.1), (0.1, 1), (1, 10), (10, 1000)):
        m = (out.energy_MeV >= lo) & (out.energy_MeV < hi)
        irow.append(dict(material=mat, energy_lo_MeV=lo, energy_hi_MeV=hi, n_test_nodes=int(m.sum()), max_abs_interp_error_pct_at_half_node_density=100 * float(np.abs(r[m.to_numpy()]).max()) if m.any() else np.nan))
pd.DataFrame(irow).to_csv(TAB / "pstar_table_interpolation_error.csv", index=False)

# ------------------------------------------------------------------------------------------------------------------------------- (c) Bragg-additive reference
refrows, ref = [], {}
for mat in ("ThMA2MA2Pb3I10", "MoS2", "FTO"):
    br = bragg(mat, E_GRID)
    s_b = bethe_fallback(E_GRID, mat)
    ref[mat] = (br, s_b)
    for E in (0.05, 0.1, 0.2, 0.3, 0.5, 1, 2, 3, 5, 10, 30, 100):
        i = np.argmin(abs(E_GRID - E))
        refrows.append(dict(material=mat, energy_MeV=E, bragg_total=br["total"][i], bragg_electronic=br["electronic"][i], bragg_nuclear=br["nuclear"][i], builtin_fallback=s_b[i],
                            builtin_over_bragg_total=s_b[i] / br["total"][i], builtin_over_bragg_electronic=s_b[i] / br["electronic"][i], nuclear_share_pct=100 * br["nuclear"][i] / br["total"][i]))
    # table usable as `stopping_file` (what-if only); R(E0) from the harmonic additivity of the elements' sqrt-law ranges
    d0 = pd.read_csv(PST / "pstar_H.csv", comment="#")
    Et = d0.energy_MeV.to_numpy()
    b = bragg(mat, Et)
    w = mass_fractions(mat)
    inv_r0 = sum(w[el] / np.mean([pstar(n).csda_g_cm2.iloc[0] for n in SURROGATE.get(el, (ELS.get(el),))]) for el in w)
    out = pd.DataFrame({"energy_MeV": Et, "total": b["total"], "electronic": b["electronic"], "csda_g_cm2": np.nan, "nuclear": b["nuclear"]})
    ef = np.geomspace(Et[0], Et[-1], 20001)             # CSDA range column: R(E1) + integral dE/S on a fine log grid (the library only reads its first row, as the anchor R0, and recomputes the rest)
    sf = np.exp(np.interp(np.log(ef), np.log(Et), np.log(b["total"])))
    rf = 1 / inv_r0 + np.concatenate([[0], np.cumsum(0.5 * (1 / sf[1:] + 1 / sf[:-1]) * np.diff(ef))])
    out["csda_g_cm2"] = np.interp(np.log(Et), np.log(ef), rf)
    out.to_csv(TAB / f"reference_stopping_bragg_{mat}.csv", index=False)
pd.DataFrame(refrows).to_csv(TAB / "builtin_fallback_vs_bragg_pstar_reference.csv", index=False)

# ------------------------------------------------------------------------------------------------------------------------------- (e) what-if dose with the reference stopping power
L_p, areal_p = perovskite_layer(cfg)
mc = load_mc_dose()
spec = load_spectra()
wf = []
region_rows = []
edges_reg = [0.01, 0.1, 0.3, 1, 3, 10, 1000]
for t in THICK:
    base = csda_run(cfg, t)
    refrun = csda_run(cfg, t, {"perovskite": {"stopping_file": str(TAB / "reference_stopping_bragg_ThMA2MA2Pb3I10.csv")}})
    iP = [r["layer"] for r in base["rows"]].index("perovskite")
    cen, ed = base["centres"], base["edges"]
    mc_bin = spec[t].mc_fwd_cm2_per_bin.to_numpy()
    ref_model = Path(TAB / "reference_stopping_bragg_ThMA2MA2Pb3I10.csv")
    d = {"baseline_csda_entrance": (base["rows"][iP]["dose_Gy"], base["rows"][iP]["dose_electronic_Gy"]),
         "reference_csda_entrance": (refrun["rows"][iP]["dose_Gy"], refrun["rows"][iP]["dose_electronic_Gy"]),
         "baseline_mc_entrance": layer_dose_from_bins(mc_bin, ed, PEROV, areal_p),
         "reference_mc_entrance": layer_dose_from_bins(mc_bin, ed, ref_model, areal_p)}
    mcd = float(mc.loc[t, "dose_Gy"])
    wf.append(dict(thickness_um=t, mulassis_dose_Gy=mcd, mulassis_dose_status=mc.loc[t, "classification"],
                   csda_baseline_Gy=d["baseline_csda_entrance"][0], csda_reference_stopping_total_Gy=d["reference_csda_entrance"][0], csda_reference_stopping_electronic_only_Gy=d["reference_csda_entrance"][1],
                   baseline_model_on_mc_spectrum_Gy=d["baseline_mc_entrance"][0], reference_stopping_on_mc_spectrum_total_Gy=d["reference_mc_entrance"][0], reference_stopping_on_mc_spectrum_electronic_Gy=d["reference_mc_entrance"][1],
                   gap_baseline_pct=(mcd / d["baseline_csda_entrance"][0] - 1) * 100, gap_with_reference_stopping_total_pct=(mcd / d["reference_csda_entrance"][0] - 1) * 100,
                   gap_with_reference_stopping_electronic_only_pct=(mcd / d["reference_csda_entrance"][1] - 1) * 100,
                   gap_reference_stopping_on_mc_spectrum_total_pct=(mcd / d["reference_mc_entrance"][0] - 1) * 100,
                   dose_change_from_stopping_swap_csda_spectrum_pct=(d["reference_csda_entrance"][0] / d["baseline_csda_entrance"][0] - 1) * 100,
                   dose_change_from_stopping_swap_mc_spectrum_pct=(d["reference_mc_entrance"][0] / d["baseline_mc_entrance"][0] - 1) * 100))
    # per-energy-region share of the baseline perovskite dose (entrance energy) and the dose-weighted stopping-power ratio reference/baseline
    Es = cen
    Sb, Sr = materials.stopping_power(Es, PEROV), None
    br = bragg(PEROV, Es)
    dose_density = base["fluence_bin"] * Sb                   # thin-layer first order: fluence x stopping power at entrance
    for lo, hi in zip(edges_reg[:-1], edges_reg[1:]):
        m = (Es >= lo) & (Es < hi)
        if m.any():
            region_rows.append(dict(thickness_um=t, entrance_energy_lo_MeV=lo, entrance_energy_hi_MeV=hi, fluence_share_pct=100 * base["fluence_bin"][m].sum() / base["fluence_bin"].sum(),
                                    share_of_dose_pct_first_order=100 * dose_density[m].sum() / dose_density.sum(),
                                    dose_weighted_Sref_over_Sbuiltin=float((dose_density[m] * br["total"][m] / Sb[m]).sum() / dose_density[m].sum()) if dose_density[m].sum() > 0 else np.nan))
pd.DataFrame(wf).to_csv(TAB / "perovskite_dose_stopping_power_whatif.csv", index=False)
pd.DataFrame(region_rows).to_csv(TAB / "perovskite_dose_by_entrance_energy_region.csv", index=False)

# ------------------------------------------------------------------------------------------------------------------------------- figures
fig, ax = plt.subplots(1, 3, figsize=(13, 4))
for a, mat in zip(ax, ("SiO2", "Au", "graphene")):
    s_ref, s_el, s_nu, s_b = curves[mat]
    a.loglog(E_GRID, s_ref, "k-", lw=1.8, label="PSTAR total (= built-in)")
    a.loglog(E_GRID, s_el, "b--", lw=1.2, label="PSTAR electronic")
    a.loglog(E_GRID, s_nu, "r--", lw=1.2, label="PSTAR nuclear")
    a.loglog(E_GRID, s_b, "g:", lw=2, label="Bethe fallback (NOT used for this layer)")
    a.axvline(materials.E_FLOOR, color="grey", lw=0.6)
    a.set(title=mat + (" (PSTAR graphite)" if mat == "graphene" else ""), xlabel="proton energy (MeV)", ylabel="mass stopping power (MeV cm$^2$/g)", xlim=(1e-3, 1e3), ylim=(1e-1, 1e4))
    a.legend(fontsize=6.5)
fig.suptitle("Stopping power: tabulated layers (the built-in model uses the PSTAR total) and what the Bethe fallback would give", fontsize=9)
savefig(fig, "p01_stopping_tabulated_materials")
fig, ax = plt.subplots(1, 3, figsize=(13, 4))
for a, mat in zip(ax, ("ThMA2MA2Pb3I10", "MoS2", "FTO")):
    br, s_b = ref[mat]
    a.loglog(E_GRID, br["total"], "k-", lw=1.8, label="Bragg-additive PSTAR total (reference, surrogates)")
    a.loglog(E_GRID, br["electronic"], "b--", lw=1.2, label="Bragg PSTAR electronic")
    a.loglog(E_GRID, br["nuclear"], "r--", lw=1.2, label="Bragg PSTAR nuclear")
    a.loglog(E_GRID, s_b, "g-", lw=1.8, label="built-in (Bethe + sqrt tail)")
    a.axvline(materials.E_FLOOR, color="grey", lw=0.6)
    a.set(title=mat, xlabel="proton energy (MeV)", ylabel="mass stopping power (MeV cm$^2$/g)", xlim=(1e-3, 1e3), ylim=(1e-1, 1e4))
    a.legend(fontsize=6.5)
fig.suptitle("Layers without a PSTAR table: built-in fallback vs a Bragg-additive PSTAR reference (I -> Xe, S -> mean(Si, Ar) surrogates)", fontsize=9)
savefig(fig, "p01_stopping_untabulated_materials")
fig, ax = plt.subplots(figsize=(7.5, 4.6))
for mat, c in (("ThMA2MA2Pb3I10", "C0"), ("MoS2", "C1"), ("FTO", "C2")):
    br, s_b = ref[mat]
    ax.semilogx(E_GRID, s_b / br["total"], c, label=f"{mat}: built-in / Bragg PSTAR total")
for mat, c in (("SiO2", "0.4"), ("Au", "0.6"), ("graphene", "0.2")):
    s_ref, _, _, s_b = curves[mat]
    ax.semilogx(E_GRID, s_b / s_ref, c, ls=":", label=f"{mat}: Bethe fallback / PSTAR (test of the fallback)")
ax.axhline(1, color="k", lw=0.6)
ax.set(xlabel="proton energy (MeV)", ylabel="stopping-power ratio", ylim=(0.2, 1.6), xlim=(0.01, 1000), title="Ratio of the built-in fallback to PSTAR-based stopping power")
ax2 = ax.twinx()
for t, c in ((5, "C3"), (100, "C4")):
    r = csda_run(cfg, t)
    dd = r["fluence_bin"] * materials.stopping_power(r["centres"], PEROV)
    ax2.fill_between(r["centres"], 0, dd / dd.sum() / np.diff(np.log(r["edges"])), color=c, alpha=0.18, step="mid", label=f"CSDA perovskite-dose density at entrance, {t} um glass")
ax2.set(ylabel="dose share per unit ln E (first order)", ylim=(0, None))
ax.legend(fontsize=6, loc="lower right")
ax2.legend(fontsize=6, loc="upper right")
savefig(fig, "p01_stopping_ratio_and_dose_energy")
print(pd.DataFrame(wf).round(3).T.to_string())
print(pd.DataFrame(region_rows).round(2).to_string())
