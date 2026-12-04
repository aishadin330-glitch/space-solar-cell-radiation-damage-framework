"""Standard plot set. Every title carries the study name; axes carry units."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

LABEL = "Differential fluence (cm$^{-2}$ MeV$^{-1}$)"


def _save(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def spectrum(path, title, p, E_raw, phi_raw, spec):
    fig, ax = plt.subplots()
    ax.loglog(E_raw, phi_raw, "o", ms=3, label="raw (SPENVIS)")
    ax.stairs(spec.phi, spec.edges_MeV, label="re-binned")
    ax.set(xlabel="Energy (MeV)", ylabel=LABEL, title=f"{title}: {p} spectrum, raw vs re-binned")
    ax.legend()
    _save(fig, path)


def shielded(path, title, p, spec_in, phi_sh, cut):
    fig, ax = plt.subplots()
    ax.stairs(spec_in.phi, spec_in.edges_MeV, label="incident (planar-scaled)")
    ax.stairs(phi_sh, spec_in.edges_MeV, label="at active layer")
    ax.axvline(cut, ls=":", c="k", label=f"cut-off {cut:.2f} MeV")
    ax.set(xscale="log", yscale="log", xlabel="Energy (MeV)", ylabel=LABEL, title=f"{title}: {p} shielded spectrum")
    ax.legend()
    _save(fig, path)


def tid(path, title, dose):
    fig, ax = plt.subplots()
    t = dose.groupby("layer", sort=False).dose_Gy.sum()
    ax.bar(t.index, t.values)
    ax.set(yscale="log", ylabel="Total deposited dose (Gy)", title=f"{title}: dose by layer (local deposition)")
    _save(fig, path)


def niel(path, title, tables):
    fig, ax = plt.subplots()
    for p, (E, n) in tables.items():
        ax.loglog(E, n, label=p)
    ax.set(xlabel="Energy (MeV)", ylabel="NIEL (MeV cm$^2$/g)", title=f"{title}: NIEL")
    ax.legend()
    _save(fig, path)


def dd_contribution(path, title, edges, contribs):
    fig, ax = plt.subplots()
    for p, c in contribs.items():
        ax.stairs(c, edges, label=p)
    ax.set(xscale="log", xlabel="Energy at active layer (MeV)", ylabel="Dd per bin (MeV/g)",
           title=f"{title}: where the damage comes from")
    ax.legend()
    _save(fig, path)


def remaining_vs_time(path, title, df):
    fig, ax = plt.subplots()
    for f in ("Isc", "Voc", "Pmax"):
        ax.plot(df.years, df[f], label=f)
    ax.set(xlabel="Mission time (years)", ylabel="Remaining factor", title=f"{title}: degradation vs time")
    ax.legend()
    _save(fig, path)


def sweep(path, key, df):
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.5))
    for ax, (col, lab) in zip(axs, [("tid_active_Gy", "TID active layer (Gy)"), ("dd_MeV_g", "Dd (MeV/g)"),
                                    ("eol_power_W", "EOL power (W)")]):
        ax.plot(df.value, df[col], "o-")
        ax.set(xlabel=key, ylabel=lab)
    _save(fig, path)


def ddd_comparison(out_dir, per_bin, niel_c, scenario, scenario_label, verified):
    """Two diagnostic figures of the built-in vs MULASSIS comparison at the active-layer entrance (per_bin: the comparison's per_bin table).
    Titles say DIAGNOSTIC while the source/scoring match is not fully verified. Writes entrance_spectra.png and cumulative_ddd.png."""
    tag = "" if verified else "DIAGNOSTIC: source/scoring match not fully verified\n"
    e = np.append(per_bin.elo_MeV.to_numpy(), per_bin.eup_MeV.iloc[-1])
    dE, c = np.diff(e), per_bin.centre_MeV.to_numpy()
    f_mod, f_pl, f_om, err = (per_bin[k].to_numpy() for k in ("model_b4_cm2", "mulassis_b4_planar_fwd_cm2", "mulassis_b4_omni_all_cm2", "mulassis_b4_planar_fwd_err_cm2"))
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 7), sharex=True, gridspec_kw={"height_ratios": [3, 1.3]})
    a1.stairs(np.where(f_mod > 0, f_mod / dE, np.nan), e, color="C0", label="built-in CSDA model (AP9 source)")
    m = f_pl > 0
    a1.errorbar(c[m], f_pl[m] / dE[m], yerr=err[m] / dE[m], fmt="s", ms=3, color="C1", label="MULASSIS planar forward, boundary 4 (like-for-like)")
    a1.stairs(np.where(f_om > 0, f_om / dE, np.nan), e, color="C2", lw=0.8, ls="--", label="MULASSIS omnidirectional 0-180 deg, Run 6 (not like-for-like)")
    a1.set(xscale="log", yscale="log", ylim=(1e3, None), ylabel="Differential fluence (cm$^{-2}$ MeV$^{-1}$)",
           title=f"{tag}proton spectra at the entrance of the perovskite, 100 um coverglass")
    a1.title.set_fontsize(10)
    a1.legend(fontsize=8)
    with np.errstate(divide="ignore", invalid="ignore"):
        r, rs = f_mod / f_pl, err / f_pl
    ok = f_pl > 0
    a2.errorbar(c[ok], r[ok], yerr=(r * rs)[ok], fmt="o", ms=3, color="C0")
    a2.axhline(1, c="k", lw=0.6)
    a2.set(xscale="log", yscale="log", ylim=(0.3, 8), xlabel="Energy at the absorber entrance (MeV)", ylabel="model / MULASSIS planar")
    _save(fig, Path(out_dir) / "entrance_spectra.png")
    n = niel_c[scenario]
    cum = lambda f: np.cumsum(f * n)  # noqa: E731
    cm, cp, co = cum(f_mod), cum(f_pl), cum(f_om)
    sig = np.sqrt(np.cumsum((err * n) ** 2))
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 7), sharex=True, gridspec_kw={"height_ratios": [3, 1.3]})
    a1.step(e[1:], cm, where="post", color="C0", label="built-in CSDA model")
    a1.step(e[1:], cp, where="post", color="C1", label="MULASSIS planar forward (like-for-like), MC 1-sigma band")
    a1.fill_between(e[1:], cp - sig, cp + sig, step="post", color="C1", alpha=0.25)
    a1.step(e[1:], co, where="post", color="C2", ls="--", lw=0.9, label="MULASSIS omnidirectional 0-180 deg (Run 6)")
    a1.set(xscale="log", ylabel="Cumulative DDD up to energy (MeV/g)", title=f"{tag}cumulative DDD at the perovskite entrance; {scenario_label}")
    a1.title.set_fontsize(10)
    a1.legend(fontsize=8, loc="upper left")
    tot = {k: float((f_pl * niel_c[k]).sum()) for k in niel_c}
    a1.text(0.98, 0.04, "Other NIEL scenarios (MULASSIS planar total, relative to this one):\n" + "\n".join(f"  {k}: x{tot[k] / tot[scenario]:.3f}" for k in niel_c if k != scenario) +
            "\nAIMD-based = thresholds partly transferred from MAPbI3, S assumed;\nhadronic term covers C, N, S only",
            transform=a1.transAxes, ha="right", va="bottom", fontsize=7, bbox={"boxstyle": "round", "fc": "white", "ec": "0.7"})
    a2.step(e[1:], cm - cp, where="post", color="C0")
    a2.fill_between(e[1:], -sig, sig, step="post", color="C1", alpha=0.25)
    a2.axhline(0, c="k", lw=0.6)
    a2.set(xscale="log", xlabel="Energy at the absorber entrance, upper bin edge (MeV)", ylabel="model - MULASSIS planar\n(cumulative, MeV/g)")
    _save(fig, Path(out_dir) / "cumulative_ddd.png")
