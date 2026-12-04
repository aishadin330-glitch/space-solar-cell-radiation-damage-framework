"""Twelve validation figures from the tables written by run_validation.py (PNG 300 dpi + PDF + SVG each).  python -I .../make_figures.py
A figure shows MULASSIS only where a file supports it; points carry their classification (validated / provisional / incompatible = cut-flagged).
Per-bin values are plotted as DIFFERENTIAL fluence (per-bin value / bin width, cm-2 MeV-1) and labelled so."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
VR = HERE.parent
TAB, PROC, FIG = VR / "tables", VR / "processed_data", VR / "figures"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.25, "figure.dpi": 100, "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "svg.fonttype": "none"})
C_CSDA, C_MC, C_GREY = "#0072B2", "#D55E00", "#6e6e6e"
TH_COL = {5: "#009E73", 25: "#0072B2", 50: "#CC79A7", 100: "#E69F00"}
MARK = {"VALIDATED": ("o", True), "PROVISIONAL": ("s", True), "INCOMPATIBLE": ("o", False)}
NOTE_PROV = "100 um MULASSIS data: pasted text (non-native), provisional"


def save(fig, name):
    for ext in ("png", "pdf", "svg"):
        fig.savefig(FIG / f"{name}.{ext}", dpi=300 if ext == "png" else None, bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


def mc_point(ax, x, y, yerr, cls, label=None, **kw):
    m, filled = MARK[cls]
    ax.errorbar(x, y, yerr=yerr, fmt=m, color=C_MC, mfc=C_MC if filled else "white", mec=C_MC, ms=6, capsize=2, label=label, **kw)


def main():
    spec = pd.read_csv(PROC / "csda_boundary4_spectra.csv")
    summ = pd.read_csv(TAB / "csda_transmitted_summary.csv")
    cmpt = pd.read_csv(TAB / "csda_mulassis_comparison.csv")
    dose = pd.read_csv(TAB / "mulassis_dose_summary.csv")
    trend = pd.read_csv(TAB / "perovskite_dose_vs_thickness.csv")
    fine = pd.read_csv(PROC / "csda_fine_thickness_scan.csv")
    ddd = pd.read_csv(TAB / "ddd_summary.csv")
    thr = pd.read_csv(TAB / "minimum_thickness_threshold_sensitivity.csv")
    sm = pd.read_csv(TAB / "spectral_comparison_metrics.csv")
    fl = pd.read_csv(TAB / "mulassis_fluence_summary.csv")
    cen, w = spec.energy_centre_MeV.to_numpy(), (spec.energy_hi_MeV - spec.energy_lo_MeV).to_numpy()
    inc_total = float(summ.incident_in_grid_cm2.iloc[0])
    mc_rows = {int(r.thickness_um): r for r in cmpt[cmpt.quantity.str.startswith("forward_fluence") & cmpt.mc_value.notna()].itertuples()}
    pbs = {t: pd.read_csv(PROC / f"spectrum_{t}um_csda_vs_mulassis_per_bin.csv") for t in mc_rows}
    pb = pbs[100]
    mc_T = {}
    for t, r in mc_rows.items():
        stamp = r.quantity.split("run ")[-1].strip(")")
        row = fl[(fl.thickness_um == t) & (fl.kind == "planar") & (fl.run_stamp == stamp) & fl.T_forward_b4_over_b1.notna()]
        mc_T[t] = row.T_forward_b4_over_b1.item()
    coverage = ", ".join(f"{t} µm {r.mc_classification.lower()}" for t, r in mc_rows.items())
    csda_fine_T = fine.csda_b4_fluence_cm2 / inc_total

    # 01 incident spectrum
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.2))
    d = spec.incident_fluence_per_bin_cm2 / w
    ax[0].loglog(cen[d > 0], d[d > 0], color="k", lw=1.5)
    ax[0].set(xlabel="proton energy (MeV)", ylabel="differential fluence (cm$^{-2}$ MeV$^{-1}$)", title="(a) differential, one year", xlim=(0.05, 1500))
    cum = spec.incident_fluence_per_bin_cm2[::-1].cumsum()[::-1]
    ax[1].loglog(spec.energy_lo_MeV[cum > 0], cum[cum > 0], color="k", lw=1.5)
    ax[1].set(xlabel="energy threshold E (MeV)", ylabel="fluence above E (cm$^{-2}$)", title="(b) integral, one year", xlim=(0.05, 1500))
    fig.suptitle("Incident ISS AP9 (mean) trapped-proton spectrum, 365 d, normal-incidence planar fluence (pipeline grid, total %.4e cm$^{-2}$)" % inc_total, fontsize=8)
    save(fig, "fig01_incident_AP9_spectrum")

    # 02 transmitted spectra per thickness
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    d = spec.incident_fluence_per_bin_cm2 / w
    ax.loglog(cen[d > 0], d[d > 0], color=C_GREY, lw=1, ls=":", label="incident")
    for t in (5, 25, 50, 100):
        y = spec[f"csda_b4_fluence_per_bin_cm2_t{t}um"] / w
        ax.loglog(cen[y > 0], y[y > 0], color=TH_COL[t], lw=1.6, label=f"CSDA, {t} um")
    for t in sorted(pbs):
        y = pbs[t].mc_fwd_differential_cm2_MeV
        ax.loglog(cen[y > 0], y[y > 0], color="k", lw=1.0, ls="--" if t == 100 else "-.", label=f"MULASSIS {t} um (planar fwd, {mc_rows[t].mc_classification.lower()})")
    ax.set(xlabel="proton energy (MeV)", ylabel="differential fluence at boundary 4 (cm$^{-2}$ MeV$^{-1}$)", xlim=(0.05, 1500), ylim=(1e3, 3e10),
           title="Transmitted proton spectra at the perovskite entrance, by coverglass thickness")
    ax.legend(fontsize=8)
    ax.text(0.01, 0.01, coverage, transform=ax.transAxes, fontsize=7, color=C_GREY)
    save(fig, "fig02_transmitted_spectra_by_thickness")

    # 03 CSDA vs MULASSIS spectra (50 and 100 um)
    fig, ax = plt.subplots(2, len(pbs), figsize=(5 * len(pbs), 5.6), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})
    for j, t in enumerate(sorted(pbs)):
        q = pbs[t]
        ok = q.csda_cm2_per_bin > 0
        okm = q.mc_fwd_differential_cm2_MeV > 0
        ax[0, j].loglog(cen[ok], q.csda_differential_cm2_MeV[ok], color=C_CSDA, lw=1.6, label="CSDA (built-in)")
        ax[0, j].errorbar(cen[okm], q.mc_fwd_differential_cm2_MeV[okm], yerr=(q.mc_error_cm2_per_bin / w)[okm], fmt="s", ms=2.5, color=C_MC, lw=0.6, capsize=0, label="MULASSIS planar forward 0-90 deg, 1$\\sigma$ stat.")
        ax[0, j].set(ylim=(1e2, 3e9), title=f"{t} um coverglass, boundary 4 ({mc_rows[t].mc_classification.lower()})")
        ax[0, j].title.set_fontsize(8)
        s_ = q.mc_error_cm2_per_bin / q.csda_cm2_per_bin.where(ok)
        ax[1, j].fill_between(cen, 1 - s_, 1 + s_, color=C_MC, alpha=0.2, lw=0, label="MULASSIS $\\pm1\\sigma$ (stat.)")
        ax[1, j].semilogx(cen, q.mc_fwd_cm2_per_bin / q.csda_cm2_per_bin.where(ok), "s", ms=2.5, color=C_MC)
        ax[1, j].axhline(1, color="k", lw=0.8)
        ax[1, j].set(xlabel="proton energy (MeV)", ylim=(0.0, 2.0), xlim=(0.05, 1500))
    ax[0, 0].set_ylabel("differential fluence (cm$^{-2}$ MeV$^{-1}$)")
    ax[1, 0].set_ylabel("r = MULASSIS / CSDA")
    ax[0, 0].legend(fontsize=8)
    ax[1, 0].legend(fontsize=8, loc="lower right")
    fig.tight_layout()
    save(fig, "fig03_csda_vs_mulassis_spectra")

    # 04-06 fluence, transmission, reduction vs thickness
    sub = summ.set_index("thickness_um")
    for name, ylab, f_csda, f_pt, ttl in (
            ("fig04_thickness_vs_integrated_fluence", "forward fluence at boundary 4 (cm$^{-2}$ per year)", fine.csda_b4_fluence_cm2, {t: r.mc_value for t, r in mc_rows.items()}, "Integrated forward fluence vs coverglass thickness"),
            ("fig05_thickness_vs_transmission", "transmission T = $\\Phi_4$/$\\Phi_1$ (%)", csda_fine_T * 100, {t: v * 100 for t, v in mc_T.items()}, "Proton transmission vs coverglass thickness"),
            ("fig06_thickness_vs_fluence_reduction", "fluence reduction R = (1 - T) x 100 (%)", (1 - csda_fine_T) * 100, {t: (1 - v) * 100 for t, v in mc_T.items()}, "Fluence reduction vs coverglass thickness")):
        fig, ax = plt.subplots(figsize=(6.0, 4.0))
        ax.semilogx(fine.thickness_um, f_csda, color=C_CSDA, lw=1.6, label="CSDA (built-in), continuous")
        pts = {"fig04_thickness_vs_integrated_fluence": sub.csda_forward_fluence_b4_cm2, "fig05_thickness_vs_transmission": sub.transmission_T * 100, "fig06_thickness_vs_fluence_reduction": sub.reduction_R_pct}[name]
        ax.plot(pts.index, pts.values, "o", color=C_CSDA, label="CSDA at the four tested thicknesses")
        ax.plot(list(f_pt), list(f_pt.values()), "s", color=C_MC, ms=7, label="MULASSIS planar forward")
        ax.set(xlabel="coverglass thickness (um)", ylabel=ylab, title=ttl, xlim=(0.5, 115))
        ax.text(0.02, 0.02, coverage, transform=ax.transAxes, fontsize=7, color=C_GREY, va="bottom")
        ax.legend(fontsize=8)
        save(fig, name)

    # 07 perovskite dose vs thickness
    fig, ax = plt.subplots(figsize=(6.0, 4.2))
    ax.loglog(fine.thickness_um, fine.csda_perovskite_dose_Gy, color=C_CSDA, lw=1.6, label="CSDA (built-in; Bethe fallback in perovskite)")
    ax.plot(trend.thickness_um, trend.csda_dose_Gy, "o", color=C_CSDA)
    for cls in MARK:
        lab = f"MULASSIS {cls.lower()}"
        q = trend[trend.classification == cls]
        if len(q):
            mc_point(ax, q.thickness_um, q.dose_Gy, q.error_Gy, cls, label=lab, ls="none")
    ax.set(xlabel="coverglass thickness (um)", ylabel="dose in the perovskite layer (Gy per year)", title="Perovskite-layer dose vs coverglass thickness (error bars: MULASSIS 1$\\sigma$ stat., smaller than the markers)", xlim=(0.5, 115))
    ax.title.set_fontsize(8)
    ax.legend(fontsize=8)
    save(fig, "fig07_thickness_vs_perovskite_dose")

    # 08 layer-wise dose
    fig, axs = plt.subplots(2, 2, figsize=(7.4, 5.6), sharex=True)
    for ax, t, sid in zip(axs.ravel(), (5, 25, 50, 100), trend.sort_values("thickness_um").simulation):
        q = dose[dose.simulation == sid].reset_index(drop=True)
        c = cmpt[(cmpt.thickness_um == t) & (cmpt.quantity == "dose_Gy")].reset_index(drop=True)
        x = np.arange(len(q))
        ax.bar(x - 0.2, q.dose_Gy, 0.4, color=C_MC, alpha=0.9, label="MULASSIS")
        ax.bar(x + 0.2, c.csda_value, 0.4, color=C_CSDA, alpha=0.9, label="CSDA")
        ax.set_xticks(x, [n.replace("substrate_glass", "substrate") for n in q.layer], rotation=45, ha="right")
        ax.set_title(f"{t} um coverglass ({q.classification.iloc[0].lower()})", fontsize=8)
        ax.set_ylabel("dose (Gy per year)")
    axs[0, 0].legend(fontsize=8)
    fig.suptitle("Dose per layer, MULASSIS vs CSDA (error bars would be <0.5 % and are not drawn)", fontsize=9)
    fig.tight_layout()
    save(fig, "fig08_layerwise_dose")

    # 09 DDD vs thickness
    fig, ax = plt.subplots(figsize=(6.0, 4.0))
    key = "total_srim"
    c = ddd[(ddd.method == "CSDA") & (ddd.scenario == key)].sort_values("thickness_um")
    ax.loglog(c.thickness_um, c.value, "o-", color=C_CSDA, label="CSDA")
    m = ddd[(ddd.method == "MULASSIS") & (ddd.scenario == key)]
    lab_done = set()
    for r in m.itertuples():
        omni = "OMNI" in r.quantity
        lab = "MULASSIS omnidirectional (different quantity, cut-flagged)" if omni else f"MULASSIS planar forward ({r.classification.lower()})"
        mk, filled = MARK[r.classification]
        ax.errorbar([r.thickness_um * (1.05 if omni else 1)], [r.value], yerr=[r.stat_error], fmt=("^" if omni else mk), color=C_MC, mfc=C_MC if filled else "white", capsize=2, ms=7, label=None if lab in lab_done else lab)
        lab_done.add(lab)
    ax.set(xlabel="coverglass thickness (um)", ylabel="DDD in the perovskite entrance spectrum (MeV g$^{-1}$)", title="DDD = $\\Sigma\\Phi_i\\cdot$NIEL($E_i$), Coulomb + available hadronic term, SRIM thresholds")
    ax.title.set_fontsize(8)
    ax.text(0.35, 0.55, "NIEL from the perovskite SR-NIEL tables.\nDDD is a spectrum folded with NIEL, not the dose of fig. 07.", transform=ax.transAxes, fontsize=7, color=C_GREY)
    ax.legend(fontsize=8)
    save(fig, "fig09_thickness_vs_DDD")

    # 10 relative deviation
    fig, ax = plt.subplots(1, 2, figsize=(9.0, 3.8), gridspec_kw={"width_ratios": [1.1, 1.3]})
    layers = list(dose[dose.simulation == "T050_dose"].layer)
    xs = np.arange(len(layers))
    for k, t in enumerate((5, 25, 50, 100)):
        c = cmpt[(cmpt.thickness_um == t) & (cmpt.quantity == "dose_Gy")].reset_index(drop=True)
        mk = "o" if t == 50 else ("s" if t < 100 else "o")
        ax[0].errorbar(xs + (k - 1.5) * 0.12, c.delta_pct, yerr=c.delta_stat_pct, fmt=mk, ms=5, color=TH_COL[t], mfc=TH_COL[t] if t < 100 else "white", capsize=1.5, label=f"{t} um" + f" ({c.mc_classification.iloc[0].lower()})")
    ax[0].axhline(0, color="k", lw=0.8)
    ax[0].set_xticks(xs, [n.replace("substrate_glass", "substrate") for n in layers], rotation=45, ha="right")
    ax[0].set(ylabel="$\\delta$ = (MULASSIS - CSDA)/CSDA  (%)", title="(a) layer dose (bars: MULASSIS stat.)")
    ax[0].legend(fontsize=7, ncol=2)
    for t in sorted(pbs):
        q = pbs[t]
        lo = q.csda_cm2_per_bin > 1e-4 * q.csda_cm2_per_bin.max()
        ax[1].semilogx(cen, q.delta_pct.where(lo), "s" if t == 50 else "o", ms=2.5, color=TH_COL[t], alpha=0.8, label=f"{t} um, per bin (CSDA > 1e-4 of peak)")
        rg = sm[(sm.analysis == "region") & (sm.thickness_um == t)]
        for k_, r in enumerate(rg.itertuples()):
            ax[1].hlines(r.delta_total_pct, r.region_lo_MeV, r.region_hi_MeV, color=TH_COL[t], lw=2.5, label=f"{t} um, region totals" if k_ == 0 else None)
        ax[1].axhline(float(sm[(sm.analysis == "rebinned") & (sm.rebin_factor == 1) & (sm.thickness_um == t)].delta_total_pct.iloc[0]), color=TH_COL[t], ls="--", lw=1)
    q = pbs[100]
    sig = (q.mc_error_cm2_per_bin / q.csda_cm2_per_bin.where(q.csda_cm2_per_bin > 1e-4 * q.csda_cm2_per_bin.max()) * 100)
    ax[1].fill_between(cen, -sig, sig, color=TH_COL[100], alpha=0.12, lw=0, label="$\\pm1\\sigma$ MULASSIS stat. (100 um)")
    ax[1].axhline(0, color="k", lw=0.8)
    ax[1].set(xlabel="proton energy (MeV)", ylabel="$\\delta$ (%)", ylim=(-70, 40), xlim=(0.01, 1500), title="(b) boundary 4 (dashed: all-energy total)")
    ax[1].legend(fontsize=7, loc="lower right")
    fig.tight_layout()
    save(fig, "fig10_csda_vs_mulassis_relative_deviation")

    # 11 shielding performance vs areal density
    fig, ax = plt.subplots(1, 2, figsize=(9.0, 3.8))
    ad = lambda t: 2.2 * np.asarray(t) * 0.1  # noqa: E731
    ax[0].loglog(fine.areal_density_coverglass_mg_cm2, fine.csda_perovskite_dose_Gy, color=C_CSDA, lw=1.6, label="CSDA")
    for cls in ("VALIDATED", "PROVISIONAL", "INCOMPATIBLE"):
        q = trend[trend.classification == cls]
        if len(q):
            mc_point(ax[0], q.areal_density_coverglass_mg_cm2, q.dose_Gy, q.error_Gy, cls, label=f"MULASSIS {cls.lower()}", ls="none")
    ax[0].set(xlabel="coverglass areal density $\\rho t$ (mg cm$^{-2}$)", ylabel="perovskite dose (Gy per year)", title="(a) dose")
    ax[0].legend(fontsize=7)
    ax[1].semilogx(fine.areal_density_coverglass_mg_cm2, csda_fine_T * 100, color=C_CSDA, lw=1.6, label="CSDA")
    ax[1].plot([2.2 * t * 0.1 for t in mc_T], [v * 100 for v in mc_T.values()], "s", color=C_MC, ms=7, label="MULASSIS planar forward")
    ax[1].set(xlabel="coverglass areal density $\\rho t$ (mg cm$^{-2}$)", ylabel="forward proton transmission (%)", title="(b) transmission (forward planar crossings)")
    ax[1].title.set_fontsize(8)
    ax[1].legend(fontsize=7)
    for a in ax:
        sec = a.secondary_xaxis("top", functions=(lambda x: x / 2.2 * 10, lambda x: x * 2.2 / 10))   # mg/cm2 -> um of SiO2
        sec.set_xlabel("equivalent SiO$_2$ thickness (um)", fontsize=8)
    fig.tight_layout()
    save(fig, "fig11_shielding_vs_areal_density")

    # 12 minimum-thickness comparison (HYPOTHETICAL limits). Primary: tested set {5, 25, 50} um. The cut-incompatible 100 um dose is shown only as a labelled diagnostic.
    rng = pd.read_csv(TAB / "decision_agreement_ranges.csv")
    fig, ax = plt.subplots(figsize=(7.4, 4.6))
    NONE, XLO, XHI = 250.0, 8.0, 200.0
    prim = rng[rng.tested_set.str.contains(r"\{5, 25, 50\} um")]
    flag = rng[rng.tested_set.str.contains("100 um dose is cut-flagged")]

    def steps(df, col, **kw):
        first = True
        for r in df.itertuples():
            lo, hi = max(r.limit_from_Gy_inclusive, XLO), min(r.limit_to_Gy_exclusive, XHI)
            y = getattr(r, col)
            if hi > lo:
                ax.hlines(NONE if np.isnan(y) else y, lo, hi, label=kw.pop("label", None) if first else None, **kw)
                first = False

    for r in prim[~prim.agree].itertuples():
        ax.axvspan(max(r.limit_from_Gy_inclusive, XLO), min(r.limit_to_Gy_exclusive, XHI), color="#999999", alpha=0.22, lw=0)
    steps(flag, "csda_selects_um", color=C_CSDA, lw=1.0, ls=":", label="CSDA incl. 100 um (diagnostic)")
    steps(flag, "mulassis_selects_um", color=C_MC, lw=1.0, ls=":", label="MULASSIS incl. cut-flagged 100 um (diagnostic)")
    steps(prim, "csda_selects_um", color=C_CSDA, lw=2.2, label="CSDA, tested set {5, 25, 50} um")
    steps(prim, "mulassis_selects_um", color=C_MC, lw=2.2, ls="--", label="MULASSIS, tested set {5, 25, 50} um")
    ax.plot(thr.dose_limit_Gy_HYPOTHETICAL, thr.csda_continuous_crossing_um, "x", color=C_CSDA, ms=6, label="CSDA continuous crossing (no MULASSIS counterpart)")
    ax.axvline(75, color="k", lw=0.8, ls="-.")
    ax.text(75, 3.3, " 75 Gy example", fontsize=7, rotation=90, va="bottom")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_yticks([5, 25, 50, 100, NONE], ["5", "25", "50", "100", "none passes"])
    ax.set(xlabel="HYPOTHETICAL perovskite dose limit (Gy per year)", ylabel="minimum tested thickness that meets the limit (um)", ylim=(3, 330), xlim=(XLO, XHI),
           title="Minimum tested coverglass thickness vs an assumed dose limit (no justified criterion exists)")
    ax.title.set_fontsize(8)
    fig.text(0.5, -0.02, "Grey bands: limits for which CSDA and MULASSIS select a different tested thickness (tested set 5/25/50 um). Hypothetical limits, not material tolerances.", fontsize=7, ha="center", color="#444444")
    ax.legend(fontsize=7, loc="upper right")
    save(fig, "fig12_minimum_thickness_comparison")


if __name__ == "__main__":
    sys.exit(main())
