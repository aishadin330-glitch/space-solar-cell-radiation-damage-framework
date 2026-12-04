"""After-fix residual numerical variation, in watts. SYNTHETIC demo inputs (mission.yaml). Writes only here."""
import sys, tempfile, pathlib
sys.path.insert(0, ".")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from src import config, degrade
from src.run_pipeline import run

out = pathlib.Path("diagnostics/after_fix"); tmp = pathlib.Path(tempfile.mkdtemp())
rows = []
for ppd in (3200, 6400, 12800):
    for bpd in (10, 20, 40, 80, 160):
        c = config.load("mission.yaml"); c["spectrum"]["bins_per_decade"] = bpd; c["transport"]["points_per_decade"] = ppd
        r = run(c, tmp / f"{bpd}_{ppd}"); rows.append(dict(bpd=bpd, ppd=ppd, dd=r["dd_MeV_g"], eol_W=r["eol_power_W"], tid=r["tid_active_Gy"]))
        print(rows[-1], flush=True)
d = pd.DataFrame(rows); d.to_csv(out / "residual_variation.csv", index=False)
print(d.pivot(index="bpd", columns="ppd", values="eol_W").round(3).to_string())
print("span over all 15 (W): %.3f ; over bpd>=20 and ppd>=6400: %.3f" % (np.ptp(d.eol_W), np.ptp(d[(d.bpd >= 20) & (d.ppd >= 6400)].eol_W)))
print("Dd span rel (all): %.1f%% ; (bpd>=20, ppd>=6400): %.1f%%" % (100*np.ptp(d.dd)/d.dd.mean(), 100*np.ptp(d[(d.bpd>=20)&(d.ppd>=6400)].dd)/d[(d.bpd>=20)&(d.ppd>=6400)].dd.mean()))

# how Dd turns into watts: local slope of the (synthetic) degradation table at the operating point
deg = degrade.load_degradation(config.load("mission.yaml")["damage"]["degradation_file"])
for dd in (5.621598e9, 7.150545e9, 6.4e9):
    h = 1e-3 * dd; s = (degrade.remaining(deg, dd + h)["Pmax"] - degrade.remaining(deg, dd - h)["Pmax"]) / (2 * h)
    print(f"Dd={dd:.3e}: dPmax/dDd = {s:.3e} per MeV/g -> 1% of Dd = {abs(s)*0.01*dd*100:.3f} W (BOL 100 W)")
print("old: ", [(5.621598e9, 85.6838), (7.150545e9, 82.9452)], " 2.7386 W for dDd = 1.5289e9")

# before/after cumulative Dd at the common 10-bpd boundaries
fig, ax = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
common = np.geomspace(0.01, 1000, 51)
old = pathlib.Path("results/demo_synthetic_baseline_20261202-195953")
for k, (title, src) in enumerate((("BEFORE fix (saved sweep, 20 sub-bins per bin)", lambda b: pd.read_csv(old / f"spectrum.bins_per_decade={b}" / "spectra_proton.csv")),
                                  ("AFTER fix (6400 incident points/decade)", None))):
    for b, ls in ((10, ":"), (20, "--"), (40, "-")):
        if src: s = src(b)
        else:
            c = config.load("mission.yaml"); c["spectrum"]["bins_per_decade"] = b; run(c, tmp / f"cum{b}"); s = pd.read_csv(tmp / f"cum{b}" / "spectra_proton.csv")
        e = np.geomspace(0.01, 1000, len(s) + 1); cum = np.concatenate([[0], np.cumsum(s.dd_MeV_g)])
        ax[k].plot(common, np.interp(common, e, cum), ls, label=f"{b} bins/decade")
    ax[k].set(xscale="log", xlabel="Proton energy at active-layer entrance (MeV)", title=title); ax[k].legend(); ax[k].grid(alpha=.3, which="both")
ax[0].set_ylabel("Cumulative Dd (MeV/g, absolute)")
fig.suptitle("SYNTHETIC demo: placeholder spectrum, NIEL and degradation", fontsize=9); fig.tight_layout(); fig.savefig(out / "cumulative_dd_before_after.png", dpi=140)
