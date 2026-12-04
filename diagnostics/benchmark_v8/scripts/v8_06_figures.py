"""Figures 03-05 and 09 of benchmark_v8 (the others are written by the analysis scripts).  python -I scripts/v8_06_figures.py"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

V8 = Path(__file__).resolve().parent.parent
TAB, FIG = V8 / "tables", V8 / "figures"
plt.rcParams.update({"font.size": 9})


def save(fig, name):
    for ext, kw in (("png", dict(dpi=300)), ("pdf", {}), ("svg", {})):
        fig.savefig(FIG / f"{name}.{ext}", bbox_inches="tight", **kw)
    plt.close(fig)


sp = pd.read_csv(TAB / "v8_per_bin_spectra.csv")
# fig03: spectra. MC/CSDA ratio for the original model (the alternative model has the IDENTICAL boundary-4 spectrum) and for the exploratory elemental-Geant4 hypothesis
fig, ax = plt.subplots(2, 4, figsize=(15, 6.2), sharex=True)
for j, t in enumerate((5, 25, 50, 100)):
    b = sp[(sp.model == "baseline") & (sp.thickness_um == t)]
    h = sp[(sp.model == "hyp_g4_elemental_all") & (sp.thickness_um == t)]
    x = b.energy_centre_MeV
    ax[0, j].loglog(x, b.csda_fluence_per_bin, "C0", label="original = alternative CSDA (identical)")
    ax[0, j].loglog(x, h.csda_fluence_per_bin, "C2", lw=0.9, label="exploratory: elemental ICRU49 in all layers")
    ax[0, j].errorbar(x, b.mulassis_fwd_per_bin, b.mulassis_error_per_bin, fmt="k.", ms=2.5, lw=0.5, label="MULASSIS forward planar")
    ax[0, j].set(title=f"{t} um coverglass" + (" (100 um: planar 10:47:33, PROVISIONAL)" if t == 100 else ""), ylim=(1e5, 3e9))
    ax[0, j].title.set_fontsize(8)
    r_b, r_h = b.mulassis_fwd_per_bin / b.csda_fluence_per_bin, h.mulassis_fwd_per_bin / h.csda_fluence_per_bin
    ax[1, j].semilogx(x, (r_b - 1) * 100, "C0")
    ax[1, j].semilogx(x, (r_h - 1) * 100, "C2", lw=0.9)
    ax[1, j].axhline(0, color="k", lw=0.5)
    ax[1, j].set(xlabel="energy at the perovskite entrance (MeV)", ylim=(-100, 60))
ax[0, 0].set_ylabel("fluence per bin (cm$^{-2}$)")
ax[1, 0].set_ylabel("(MULASSIS - CSDA)/CSDA (%)")
ax[0, 0].legend(fontsize=6)
fig.suptitle("Transmitted proton spectra at Boundary 4: the stopping-power change of the perovskite stack leaves them unchanged (blue = both models)", fontsize=10)
save(fig, "v8_fig03_spectra_comparison")

# fig04: perovskite dose vs thickness
pdz = pd.read_csv(TAB / "v8_perovskite_dose_comparison.csv")
fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.4))
t = pdz.thickness_um
ax[0].fill_between(t, pdz.alt_low_Gy, pdz.alt_high_Gy, color="C0", alpha=0.2, label="alternative CSDA, stopping-power range (S x (1 +- r))")
ax[0].plot(t, pdz.baseline_Gy, "C3o-", label="original CSDA")
ax[0].plot(t, pdz.alt_bragg_pstar_Gy, "C0s-", label="alternative CSDA (Bragg PSTAR)")
ax[0].plot(t, pdz.alt_icru49_all_Gy, "C1^--", ms=4, lw=0.9, label="alt. variant: elemental ICRU49 (Geant4-like)")
ax[0].errorbar(t[:3], pdz.mulassis_Gy[:3], pdz.mulassis_stat_err_Gy[:3], fmt="ko", label="MULASSIS (validated)")
ax[0].errorbar(t[3:], pdz.mulassis_Gy[3:], pdz.mulassis_stat_err_Gy[3:], fmt="k^", mfc="none", label="MULASSIS 100 um (conditionally compatible)")
ax[0].set(xscale="log", yscale="log", xlabel="coverglass thickness (um)", ylabel="perovskite-layer dose, ISS 1 year (Gy)", title="Perovskite dose")
ax[0].legend(fontsize=7)
gap = lambda c: pdz[c]   # noqa: E731
x = np.arange(4)
for k, (c, lab, col) in enumerate((("gap_baseline_pct", "original CSDA", "C3"), ("gap_alt_bragg_pstar_pct", "alternative CSDA", "C0"), ("gap_alt_icru49_all_pct", "ICRU49 elemental variant", "C1"))):
    ax[1].bar(x + (k - 1) * 0.27, pdz[c], 0.25, label=lab, color=col)
ax[1].set_xticks(x, ["5 um", "25 um", "50 um", "100 um\n(cond. compat.)"])
ax[1].axhline(0, color="k", lw=0.5)
ax[1].set(ylabel="(MULASSIS - model)/model (%)", title="Perovskite dose gap")
ax[1].legend(fontsize=7)
save(fig, "v8_fig04_perovskite_dose_models")

# fig05: layer-wise dose gap
lw = pd.read_csv(TAB / "v8_layerwise_dose_comparison.csv")
layers = ["coverglass", "Au", "graphene", "perovskite", "MoS2", "FTO", "substrate_glass"]
fig, ax = plt.subplots(1, 2, figsize=(13, 4.2), sharey=True)
for a, m, ttl in zip(ax, ("baseline", "alt_bragg_pstar"), ("original CSDA", "alternative CSDA (Bragg PSTAR)")):
    for k, tt in enumerate((5, 25, 50, 100)):
        d = lw[(lw.model == m) & (lw.thickness_um == tt)].set_index("layer").loc[layers]
        a.bar(np.arange(7) + (k - 1.5) * 0.2, d.gap_vs_total_pct, 0.2, label=f"{tt} um" + (" (cond. compat.)" if tt == 100 else ""), color=f"C{k}", alpha=0.55 if tt == 100 else 1)
    a.set_xticks(np.arange(7), layers, rotation=30, ha="right")
    a.axhline(0, color="k", lw=0.5)
    a.set(title=ttl, ylim=(-8, 48))
ax[0].set_ylabel("(MULASSIS - CSDA)/CSDA layer dose (%)")
ax[0].legend(fontsize=7)
fig.suptitle("Layer-wise absorbed-dose gap (CSDA total local deposition); Au is tabulated in both models", fontsize=10)
save(fig, "v8_fig05_layerwise_dose_gap")

# fig09: DDD by energy range
dd = pd.read_csv(TAB / "v8_ddd_comparison_by_energy_range.csv")
dd = dd[(dd.model == "alt_bragg_pstar") & (dd.scenario == "total_srim")]
fig, ax = plt.subplots(figsize=(7.2, 4.2))
for k, lab in enumerate(("10-50 keV", "50 keV-1 GeV", "full spectrum")):
    d = dd[dd.energy_range == lab].sort_values("thickness_um")
    ax.bar(np.arange(4) + (k - 1) * 0.27, d.delta_pct, 0.25, label=lab)
ax.set_xticks(np.arange(4), ["5 um", "25 um", "50 um", "100 um"])
ax.axhline(0, color="k", lw=0.5)
ax.set(ylabel="(DDD_MULASSIS - DDD_CSDA)/DDD_CSDA (%)", title="Forward planar NIEL-weighted DDD (total_srim) by energy range; identical for both CSDA models")
ax.title.set_fontsize(9)
ax.legend(fontsize=8)
save(fig, "v8_fig09_ddd_by_energy_range")
