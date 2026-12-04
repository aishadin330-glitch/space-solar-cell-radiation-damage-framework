"""Read-only analysis of the saved bins-per-decade sweep. Writes only into diagnostics/grid_sensitivity/."""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

root = Path("results/demo_synthetic_baseline_20261202-195953"); out = Path("diagnostics/grid_sensitivity")
cmp_ = pd.read_csv(root / "compare.csv").set_index("value")
runs = {}
print("== 1. reproduction")
for b in (10, 20, 40):
    d = root / f"spectrum.bins_per_decade={b}"
    s = pd.read_csv(d / "spectra_proton.csv"); dm = pd.read_csv(d / "damage.csv")
    tot = s.dd_MeV_g.sum()
    e = np.geomspace(0.01, 1000, len(s) + 1)
    chk = np.allclose(np.sqrt(e[:-1] * e[1:]), s.energy_MeV)            # centres consistent with the configured grid
    # recompute per-bin Dd from the saved columns: phi_shielded * dE * NIEL
    rec = (s.phi_shielded_active * np.diff(e) * s.niel_MeV_cm2_g).sum()
    print(f"bpd={b}: nbins={len(s)} sum(per-bin)={tot:.6e} damage.csv={dm.dd_MeV_g[0]:.6e} compare.csv={cmp_.dd_MeV_g[b]:.6e} "
          f"recomputed={rec:.6e} centres_ok={chk} rel_diff_sum_vs_compare={abs(tot-cmp_.dd_MeV_g[b])/tot:.2e}")
    runs[b] = (e, s)
print("ratios: 20/10 = %.3f, 40/20 = %.3f" % (cmp_.dd_MeV_g[20] / cmp_.dd_MeV_g[10], cmp_.dd_MeV_g[40] / cmp_.dd_MeV_g[20]))
print(cmp_.assign(pmax_pct=lambda d: 100 * d.pmax_factor).to_string())

print("\n== 2. cumulative Dd at common boundaries (10-bpd edges are edges of all three grids)")
common = np.geomspace(0.01, 1000, 51)   # 10 bpd edges, 5 decades
cum = {}
for b, (e, s) in runs.items():
    c = np.concatenate([[0], np.cumsum(s.dd_MeV_g.to_numpy())]); cum[b] = np.interp(common, e, c)  # exact at shared edges
    assert np.allclose(np.interp(common, e, e) , common)
tab = pd.DataFrame({"E_lo": common[:-1], "E_hi": common[1:]})
for b in cum: tab[f"dd_{b}"] = np.diff(cum[b])
tab["d_40_20"] = tab.dd_40 - tab.dd_20; tab["d_20_10"] = tab.dd_20 - tab.dd_10
tab.to_csv(out / "interval_dd_by_10bpd_interval.csv", index=False)
D = tab.d_40_20.sum(); print("total 40-20 difference = %.4e MeV/g" % D)
nz = tab[(tab.d_40_20.abs() > 0.01 * abs(D)) | (tab.d_20_10.abs() > 0.01 * abs(D))]
print(nz.to_string(float_format=lambda x: f"{x:.4g}"))
fig, ax = plt.subplots(figsize=(7.5, 5))
for b, st in ((10, ":"), (20, "--"), (40, "-")):
    ax.step(common, np.concatenate([cum[b]]), where="post" if False else "pre", ls=st, label=f"{b} bins/decade")
    ax.plot(common, cum[b], ls=st, lw=0, marker=".", ms=0)
ax.set(xscale="log", xlabel="Proton energy at active-layer entrance (MeV)", ylabel="Cumulative Dd (MeV/g, absolute)",
       title="SYNTHETIC demo (placeholder NIEL, spectrum, degradation) - cumulative Dd vs entrance energy")
ax.title.set_fontsize(9); ax.legend(); ax.grid(alpha=.3, which="both")
fig.tight_layout(); fig.savefig(out / "cumulative_dd.png", dpi=150)

print("\n== attribution of the 20 -> 40 difference by energy interval (10-bpd intervals)")
for lo, hi in ((0.01, 0.1), (0.1, 0.4), (0.4, 3.5), (3.5, 1000)):
    m = (tab.E_lo >= lo * 0.999) & (tab.E_hi <= hi * 1.001)
    print(f"{lo:>6}-{hi:<6} MeV: Dd10={tab.dd_10[m].sum():.3e} Dd20={tab.dd_20[m].sum():.3e} Dd40={tab.dd_40[m].sum():.3e}  "
          f"40-20={tab.d_40_20[m].sum():+.3e} ({100*tab.d_40_20[m].sum()/D:+.0f}% of total difference)")
print("\n== sparsity of the shielded spectrum below 0.4 MeV (non-empty bins / bins)")
for b, (e, s) in runs.items():
    m = s.energy_MeV < 0.4
    print(f"bpd={b}: {int((s.phi_shielded_active[m] > 0).sum())}/{int(m.sum())} non-empty; Dd share below 0.4 MeV = {100*s.dd_MeV_g[m].sum()/s.dd_MeV_g.sum():.0f}%, below 0.1 MeV = {100*s.dd_MeV_g[s.energy_MeV<0.1].sum()/s.dd_MeV_g.sum():.0f}%")
