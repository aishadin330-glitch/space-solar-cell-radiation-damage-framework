"""Task 3 (last item): the remaining Au dose discrepancy.   python -I scripts/v8_03_au_investigation.py
The Au layer (0.08 um, 0.1544 mg/cm2) has a PSTAR table in the baseline, so its gap against MULASSIS is not a fallback error. Candidates examined, all from existing data and published formulae:
 (a) entrance-energy decomposition of the CSDA Au dose, (b) the Geant4-10.1.3-like elemental ICRU49 stopping power for Au (user-defined material 'Gold' need not match the PSTAR name G4_Au) incl. the Geant4 smoothing above 2 MeV,
 (c) oblique path length behind the coverglass (Highland upper bound), (d) delta-electron exchange (88-350 keV thresholds), (e) statistical error of the MULASSIS Au dose."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "model"))
import run_model as rm  # noqa: E402
import stopping_lib as sl  # noqa: E402
from run_model import THICK, V8, materials  # noqa: E402

TAB, FIG = V8 / "tables", V8 / "figures"
cfg = rm.load_cfg()
lw = pd.read_csv(TAB / "v8_layerwise_dose_comparison.csv")
Au = next(L for L in cfg["cell"]["layers"] if L["name"] == "Au")
areal = Au["density_g_cm3"] * Au["thickness_um"] * 1e-4
E = np.geomspace(0.05, 100, 300)
S_p = sl.pstar_el("Au", E)[0]
S_i = sl.element_source("icru49_all", "Au")(E)[0]
EDGES = [(0.05, 0.3), (0.3, 1), (1, 2), (2, 5), (5, 20), (20, 1000)]
X0_SIO2 = 27.05            # g/cm2 (PDG, fused quartz; quoted from memory, +-2 % irrelevant here)
rows, regs = [], []
for t in THICK:
    r = rm.run("baseline", t, cfg, active="Au")                 # fluence at the Au entrance, from the unchanged seven-layer transport
    cen, f = r["centres"], r["fluence_bin"]
    sp_ = np.exp(np.interp(np.log(cen), np.log(E), np.log(S_p)))
    si_ = np.exp(np.interp(np.log(cen), np.log(E), np.log(S_i)))
    dd = f * sp_
    mc = lw[(lw.model == "baseline") & (lw.thickness_um == t) & (lw.layer == "Au")].iloc[0]
    d_p = lw[(lw.model == "baseline") & (lw.thickness_um == t) & (lw.layer == "Au")].csda_total_Gy.iloc[0]
    d_i = lw[(lw.model == "au_icru49_only") & (lw.thickness_um == t) & (lw.layer == "Au")].csda_total_Gy.iloc[0]
    x_over_X0 = 2.2 * t * 1e-4 / X0_SIO2
    bcp = (cen**2 + 2 * cen * materials.MP_C2) / (cen + materials.MP_C2)
    b2 = 1 - 1 / (1 + cen / materials.MP_C2) ** 2
    th0 = np.clip(13.6 / bcp * np.sqrt(x_over_X0) * (1 + 0.038 * np.log(x_over_X0 / b2)), 0, 0.5)
    excess = float((dd * th0**2).sum() / dd.sum())
    rows.append(dict(thickness_um=t, mc_status=mc.mc_status, mulassis_Gy=mc.mc_dose_Gy, mc_stat_err_pct=mc.mc_rel_stat_err_pct, csda_pstar_Gy=d_p, csda_icru49_Au_Gy=d_i, gap_pstar_pct=(mc.mc_dose_Gy / d_p - 1) * 100, gap_icru49_Au_pct=(mc.mc_dose_Gy / d_i - 1) * 100,
                     dose_weighted_S_icru49_over_pstar=float((dd * si_ / sp_).sum() / dd.sum()), highland_path_excess_upper_bound_pct=100 * excess, residual_after_icru49_and_path_bound_pct=((mc.mc_dose_Gy / (d_i * (1 + excess))) - 1) * 100,
                     dose_weighted_median_entrance_energy_MeV=float(np.interp(0.5, np.cumsum(dd) / dd.sum(), r["edges"][1:])), fluence_at_Au_entrance_cm2=f.sum()))
    for lo, hi in EDGES:
        m = (cen >= lo) & (cen < hi)
        regs.append(dict(thickness_um=t, energy_lo_MeV=lo, energy_hi_MeV=hi, share_of_au_dose_pct=100 * dd[m].sum() / dd.sum(), S_icru49_over_pstar_in_region=float((dd[m] * si_[m] / sp_[m]).sum() / dd[m].sum()) if dd[m].sum() > 0 else np.nan))
pd.DataFrame(rows).to_csv(TAB / "v8_au_dose_investigation.csv", index=False)
pd.DataFrame(regs).to_csv(TAB / "v8_au_dose_by_entrance_energy.csv", index=False)
pd.set_option("display.width", 250)
print(pd.DataFrame(rows).round(3).T.to_string())
print(pd.DataFrame(regs).round(2).to_string())

fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
ax[0].semilogx(E, S_i / S_p, "C3", label="Au: Geant4-like ICRU49 elemental (+ smoothing above 2 MeV) / PSTAR")
ax[0].axhline(1, color="k", lw=0.5)
ax[0].axvline(2, color="grey", lw=0.5)
ax[0].set(xlabel="proton energy (MeV)", ylabel="stopping-power ratio", title="Au stopping power: two independent parameterisations", ylim=(0.85, 1.1))
ax[0].title.set_fontsize(9)
ax[0].legend(fontsize=7)
d = pd.DataFrame(rows)
x = np.arange(len(d))
ax[1].bar(x - 0.2, d.gap_pstar_pct, 0.4, label="CSDA with PSTAR Au (baseline)", color="C0")
ax[1].bar(x + 0.2, d.gap_icru49_Au_pct, 0.4, label="CSDA with elemental ICRU49 Au", color="C3")
ax[1].plot(x, d.highland_path_excess_upper_bound_pct, "k_", ms=22, label="Highland path-excess upper bound (not applied)")
ax[1].set_xticks(x, [f"{t} um" + ("*" if t == 100 else "") for t in d.thickness_um])
ax[1].axhline(0, color="k", lw=0.5)
ax[1].set(ylabel="(MULASSIS - CSDA)/CSDA Au dose (%)", title="Au-layer dose gap (* 100 um dose run: conditionally compatible, see report)")
ax[1].title.set_fontsize(9)
ax[1].legend(fontsize=7)
fig.tight_layout()
for ext, kw in (("png", dict(dpi=300)), ("pdf", {}), ("svg", {})):
    fig.savefig(FIG / f"v8_fig06_au_dose_investigation.{ext}", bbox_inches="tight", **kw)
