"""Task 3: where does the forward-planar NIEL-weighted DDD difference (MULASSIS vs CSDA) come from?   python -I physics_investigation/scripts/p03_ddd_contributions.py
DDD = sum over bins of (particles/cm2 per bin) x SR-NIEL(bin centre) (existing SR-NIEL tables, baseline scenario total_srim; the other three scenarios as sensitivity).
This is a forward planar (0-90 deg) spectrum weighting. It is NOT a complete angle-dependent displacement-damage calculation (see the notes written to the tables)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from common import *  # noqa: E402,F401,F403

spec = load_spectra()
cen = spec[5].energy_centre_MeV.to_numpy()
edges = np.append(spec[5].energy_lo_MeV.to_numpy(), spec[5].energy_hi_MeV.iloc[-1])
dlnE = np.diff(np.log(edges))
scen = dc.load_scenarios(NIEL_DIR, cen)
BASE = "total_srim"
saved = pd.read_csv(VR / "tables" / "ddd_summary.csv")
REGIONS = [(0.01, 0.05), (0.05, 0.1), (0.1, 0.3), (0.3, 1), (1, 3), (3, 10), (10, 1000)]

tot_rows, reg_rows, sens_rows, bins = [], [], [], []
for t in THICK:
    s = spec[t]
    cs, mc, er = s.csda_cm2_per_bin.to_numpy(), s.mc_fwd_cm2_per_bin.to_numpy(), s.mc_error_cm2_per_bin.to_numpy()
    for k in scen:
        dcs, dmc = float((cs * scen[k]).sum()), float((mc * scen[k]).sum())
        ref_c = saved[(saved.thickness_um == t) & (saved.method == "CSDA") & (saved.scenario == k)].value.iloc[0]
        ref_m = saved[(saved.thickness_um == t) & (saved.method == "MULASSIS") & (saved.scenario == k)].value.iloc[0]
        assert abs(dcs / ref_c - 1) < 1e-9 and abs(dmc / ref_m - 1) < 1e-9, (t, k, dcs / ref_c, dmc / ref_m)       # reproduces the v7 table exactly
        sens_rows.append(dict(thickness_um=t, scenario=k, ddd_csda_MeV_g=dcs, ddd_mulassis_MeV_g=dmc, delta_pct=(dmc / dcs - 1) * 100, mc_stat_error_pct=100 * float(np.sqrt(((er * scen[k]) ** 2).sum())) / dmc))
    N = scen[BASE]
    dcs, dmc = (cs * N).sum(), (mc * N).sum()
    for lo, hi in REGIONS:
        m = (cen >= lo) & (cen < hi)
        e_reg = float(np.sqrt(((er[m] * N[m]) ** 2).sum()))
        reg_rows.append(dict(thickness_um=t, energy_lo_MeV=lo, energy_hi_MeV=hi, NIEL_range_MeV_cm2_g=f"{N[m].min():.3g}-{N[m].max():.3g}", fluence_share_csda_pct=100 * cs[m].sum() / cs.sum(), fluence_share_mulassis_pct=100 * mc[m].sum() / mc.sum(),
                             ddd_share_csda_pct=100 * (cs[m] * N[m]).sum() / dcs, ddd_share_mulassis_pct=100 * (mc[m] * N[m]).sum() / dmc,
                             fluence_delta_pct=(mc[m].sum() / cs[m].sum() - 1) * 100 if cs[m].sum() > 0 else np.nan, ddd_region_delta_pct=((mc[m] * N[m]).sum() / (cs[m] * N[m]).sum() - 1) * 100 if cs[m].sum() > 0 else np.nan,
                             contribution_to_total_ddd_difference_pct_of_csda_ddd=100 * ((mc[m] - cs[m]) * N[m]).sum() / dcs, share_of_net_ddd_difference_pct=100 * ((mc[m] - cs[m]) * N[m]).sum() / (dmc - dcs),
                             mc_stat_error_of_region_ddd_pct_of_csda_ddd=100 * e_reg / dcs))
    tot_rows.append(dict(thickness_um=t, ddd_csda_MeV_g=dcs, ddd_mulassis_MeV_g=dmc, delta_pct=(dmc / dcs - 1) * 100, fluence_delta_pct=(mc.sum() / cs.sum() - 1) * 100,
                         ddd_per_unit_fluence_csda_MeV_cm2_g=dcs / cs.sum(), ddd_per_unit_fluence_mulassis_MeV_cm2_g=dmc / mc.sum(),
                         ddd_share_below_0p05MeV_csda_pct=100 * (cs * N)[cen < 0.05].sum() / dcs,
                         energy_below_which_half_of_csda_ddd_MeV=float(np.interp(0.5, np.cumsum(cs * N) / dcs, edges[1:])),
                         energy_below_which_half_of_csda_fluence_MeV=float(np.interp(0.5, np.cumsum(cs) / cs.sum(), edges[1:]))))
    bins.append(pd.DataFrame(dict(thickness_um=t, energy_centre_MeV=cen, niel_MeV_cm2_g=N, csda_fluence_per_bin=cs, mc_fwd_fluence_per_bin=mc, mc_error_per_bin=er, csda_ddd_per_bin=cs * N, mc_ddd_per_bin=mc * N,
                                  ddd_difference_per_bin=(mc - cs) * N, cumulative_difference_pct_of_csda_ddd=100 * np.cumsum((mc - cs) * N) / dcs)))
tot, reg, sens = pd.DataFrame(tot_rows), pd.DataFrame(reg_rows), pd.DataFrame(sens_rows)
tot.to_csv(TAB / "ddd_totals_and_energy_scales.csv", index=False)
reg.to_csv(TAB / "ddd_regional_contributions.csv", index=False)
sens.to_csv(TAB / "ddd_niel_scenario_sensitivity.csv", index=False)
pd.concat(bins).to_csv(TAB / "ddd_per_bin_contributions.csv", index=False)
print(tot.round(3).T.to_string())
print(reg[["thickness_um", "energy_lo_MeV", "energy_hi_MeV", "fluence_share_csda_pct", "ddd_share_csda_pct", "fluence_delta_pct", "ddd_region_delta_pct", "contribution_to_total_ddd_difference_pct_of_csda_ddd", "share_of_net_ddd_difference_pct", "mc_stat_error_of_region_ddd_pct_of_csda_ddd"]].round(2).to_string())
print(sens.round(3).to_string())

# NIEL tilt test: DDD delta if NIEL had a different energy dependence (pure what-if, no physical claim): NIEL ~ E^-a normalised at 1 MeV
tilt = []
for t in THICK:
    s = spec[t]
    cs, mc = s.csda_cm2_per_bin.to_numpy(), s.mc_fwd_cm2_per_bin.to_numpy()
    for a in (0.0, 0.5, 1.0, 1.5, 2.0):
        w = cen ** (-a)
        tilt.append(dict(thickness_um=t, tilt_exponent_a=a, ddd_delta_pct=((mc * w).sum() / (cs * w).sum() - 1) * 100))
pd.DataFrame(tilt).to_csv(TAB / "ddd_niel_tilt_what_if.csv", index=False)

# ------------------------------------------------------------------------------------------------------------------------------- figures
fig, axs = plt.subplots(2, 2, figsize=(13, 8.5), sharex=True)
fig.subplots_adjust(wspace=0.55, hspace=0.12)
for a, t in zip(axs.ravel(), THICK):
    b = pd.concat(bins)
    b = b[b.thickness_um == t]
    tot_c = b.csda_ddd_per_bin.sum()
    a.step(cen, b.csda_ddd_per_bin / tot_c / dlnE, where="mid", color="C0", label="CSDA DDD density (per unit ln E, / total CSDA DDD)")
    a.step(cen, b.mc_ddd_per_bin / tot_c / dlnE, where="mid", color="C3", label="MULASSIS DDD density")
    a.step(cen, b.csda_fluence_per_bin / b.csda_fluence_per_bin.sum() / dlnE, where="mid", color="0.6", ls=":", label="CSDA fluence density (/ total fluence)")
    a.set_xscale("log")
    a.set(title=f"{t} um coverglass" + (" (100 um: planar 10:47:33, PROVISIONAL)" if t == 100 else ""), ylabel="density per unit ln E")
    a.title.set_fontsize(9)
    a2 = a.twinx()
    a2.plot(cen, b.cumulative_difference_pct_of_csda_ddd, "k-", lw=1.3, label="cumulative (MULASSIS - CSDA) DDD, % of CSDA DDD")
    a2.axhline(0, color="k", lw=0.4)
    a2.set_ylabel("cumulative DDD difference (%)")
    if t == 5:
        a.legend(fontsize=6, loc="upper left", bbox_to_anchor=(0.0, 1.25))
        a2.legend(fontsize=6, loc="upper right", bbox_to_anchor=(1.0, 1.25))
for a in axs[1]:
    a.set_xlabel("proton energy at the perovskite entrance (MeV)")
fig.suptitle("Energy-resolved displacement damage dose (forward planar spectrum x SR-NIEL total_srim) and where the MULASSIS - CSDA difference arises", fontsize=10)
savefig(fig, "p03_ddd_energy_contributions")
fig, ax = plt.subplots(1, 2, figsize=(12, 4.3))
labels = [f"{lo:g}-{hi:g}" for lo, hi in REGIONS]
for k, t in enumerate(THICK):
    r = reg[reg.thickness_um == t]
    ax[0].bar(np.arange(len(REGIONS)) + (k - 1.5) * 0.2, r.contribution_to_total_ddd_difference_pct_of_csda_ddd, 0.2, label=f"{t} um", color=f"C{k}")
    ax[1].bar(np.arange(len(REGIONS)) + (k - 1.5) * 0.2, r.ddd_share_csda_pct - r.fluence_share_csda_pct, 0.2, label=f"{t} um", color=f"C{k}")
for a in ax:
    a.set_xticks(np.arange(len(REGIONS)), labels, fontsize=8)
    a.axhline(0, color="k", lw=0.6)
    a.set_xlabel("energy at the perovskite entrance (MeV)")
ax[0].set(ylabel="contribution to (DDD_MC - DDD_CSDA) / DDD_CSDA (%)", title="Regional contributions to the net DDD difference")
ax[1].set(ylabel="DDD share - fluence share, CSDA (percentage points)", title="Where DDD is concentrated relative to where the protons are")
ax[0].legend(fontsize=8)
for a in ax:
    a.title.set_fontsize(9)
savefig(fig, "p03_ddd_regional_contributions")
fig, ax = plt.subplots(figsize=(6.4, 4.2))
for k, c in zip(scen, ("C0", "C1", "C2", "C3")):
    ax.loglog(cen, scen[k], c, label=k)
ax.axvline(0.05, color="grey", lw=0.6)
ax.text(0.052, ax.get_ylim()[0] * 1.3, " 0.05 MeV: lower limit of the Coulomb model", fontsize=7, rotation=90, va="bottom")
ax.set(xlabel="proton energy (MeV)", ylabel="perovskite NIEL (MeV cm$^2$/g)", title="SR-NIEL tables used (existing; none created here)")
ax.title.set_fontsize(9)
ax.legend(fontsize=7)
savefig(fig, "p03_niel_curves")
