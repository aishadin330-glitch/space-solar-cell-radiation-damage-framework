"""Diagnostic for the 0.01-0.05 MeV region (67-97 % of the net DDD difference): is a straight-ahead model with a longer effective path in the thin Au/graphene layers
(oblique paths after multiple scattering) enough, in magnitude, to produce the MULASSIS deficit there?   python -I physics_investigation/scripts/p04_low_energy_tail_diagnostic.py
What-if only: the layer thickness is multiplied by a path-length factor in a COPY of the config and the factor needed is reported next to the Highland estimate; nothing is tuned,
the baseline model is untouched, and a match in magnitude would show plausibility, not mechanism."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from common import *  # noqa: E402,F401,F403

cfg = load_cfg()
spec = load_spectra()
cen = spec[5].energy_centre_MeV.to_numpy()
REG = [(0.01, 0.05), (0.05, 0.1), (0.1, 0.3)]
FACT = [1.0, 1.1, 1.2, 1.35, 1.5, 2.0, 3.0]
au0 = next(L["thickness_um"] for L in cfg["cell"]["layers"] if L["name"] == "Au")
rows = []
for t in CONFIG_MATCHED:
    mc = spec[t].mc_fwd_cm2_per_bin.to_numpy()
    for target in ("Au", "stack_behind_glass (Au+graphene)", "coverglass"):
        for f in FACT:
            if target == "Au":
                ov = {"Au": {"thickness_um": au0 * f}}
            elif target.startswith("stack"):
                ov = {"Au": {"thickness_um": au0 * f}, "graphene": {"thickness_um": next(L["thickness_um"] for L in cfg["cell"]["layers"] if L["name"] == "graphene") * f}}
            else:
                ov = {"coverglass": {"thickness_um": t * f}}
            if target == "coverglass":
                r = csda_run(cfg, t * f)
            else:
                r = csda_run(cfg, t, ov)
            cs = r["fluence_bin"]
            for lo, hi in REG:
                m = (cen >= lo) & (cen < hi)
                rows.append(dict(thickness_um=t, path_factor_applied_to=target, factor=f, energy_lo_MeV=lo, energy_hi_MeV=hi, csda_fluence=cs[m].sum(), mulassis_fluence=mc[m].sum(), mc_over_csda_minus_1_pct=(mc[m].sum() / cs[m].sum() - 1) * 100 if cs[m].sum() > 0 else np.nan,
                                 total_forward_fluence_delta_pct=(mc.sum() / cs.sum() - 1) * 100))
d = pd.DataFrame(rows)
d.to_csv(TAB / "low_energy_tail_path_factor_whatif.csv", index=False)
print(d[(d.energy_lo_MeV == 0.01)].pivot_table(index=["path_factor_applied_to", "factor"], columns="thickness_um", values="mc_over_csda_minus_1_pct").round(1).to_string())
print(d[(d.energy_lo_MeV == 0.01) & (d.path_factor_applied_to == "Au")].pivot_table(index="factor", columns="thickness_um", values="total_forward_fluence_delta_pct").round(2).to_string())

# Highland scattering strength in the Au layer alone at the energy of a proton entering it (illustrative: Au X0 = 6.46 g/cm2, PDG)
au_ar = 19.3 * au0 * 1e-4
Eg = np.array([0.05, 0.1, 0.2, 0.3, 0.5, 1.0])
bcp = (Eg**2 + 2 * Eg * materials.MP_C2) / (Eg + materials.MP_C2)
b2 = 1 - 1 / (1 + Eg / materials.MP_C2) ** 2
x = au_ar / 6.46
th = 13.6 / bcp * np.sqrt(x) * (1 + 0.038 * np.log(x / b2))
pd.DataFrame(dict(energy_into_Au_MeV=Eg, highland_theta0_rad=th, excess_path_1_plus_theta0_sq=1 + th**2, note="Highland is not validated at these energies/thicknesses: order of magnitude only")).to_csv(TAB / "au_layer_highland_estimate.csv", index=False)
print(pd.read_csv(TAB / "au_layer_highland_estimate.csv").round(3).to_string())

fig, ax = plt.subplots(1, 3, figsize=(13, 4), sharey=True)
for a, tgt in zip(ax, ("Au", "stack_behind_glass (Au+graphene)", "coverglass")):
    for t in CONFIG_MATCHED:
        s = d[(d.thickness_um == t) & (d.path_factor_applied_to == tgt) & (d.energy_lo_MeV == 0.01)]
        a.plot(s.factor, s.mc_over_csda_minus_1_pct, "o-", label=f"{t} um glass")
    a.axhline(0, color="k", lw=0.5)
    a.set(title=f"path factor applied to: {tgt}", xlabel="path-length factor in the what-if copy")
    a.title.set_fontsize(8)
ax[0].set(ylabel="0.01-0.05 MeV fluence: (MULASSIS - CSDA)/CSDA (%)")
ax[0].legend(fontsize=7)
fig.suptitle("Diagnostic only: how large a longer effective path would have to be to remove the 0.01-0.05 MeV deficit of the CSDA-vs-MULASSIS comparison (CSDA what-if copy)", fontsize=9)
savefig(fig, "p04_low_energy_tail_path_factor_whatif")
