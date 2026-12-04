"""Diagnostics only: imports project modules read-only, writes to diagnostics/grid_sensitivity/.
Replicates transport.csda but exposes sub-bin count and per-particle entrance energies.
SYNTHETIC demo inputs (mission.yaml): nothing here is a physical result."""
import sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, ".")
from src import config, spectrum, materials, damage, niel, degrade

cfg = config.load("mission.yaml")
layers, active = cfg["cell"]["layers"], cfg["cell"]["active_layer"]
E_raw, v = spectrum.parse_spenvis(cfg["mission"]["spectra"][0]["file"])
tab = niel.load_niel(cfg["damage"]["niel_files"]["proton"])
deg = degrade.load_degradation(cfg["damage"]["degradation_file"])
sp_ = cfg["spectrum"]

def one(bpd, sub):
    edges = spectrum.make_grid(sp_["energy_min_MeV"], sp_["energy_max_MeV"], bpd)
    phi = spectrum.rebin(E_raw, v, edges)
    fe = np.concatenate([np.geomspace(a, b, sub, endpoint=False) for a, b in zip(edges[:-1], edges[1:])] + [edges[-1:]])
    N = np.repeat(phi, sub) * np.diff(fe)
    E, Ein, dose_active = np.sqrt(fe[:-1] * fe[1:]), None, None
    for L in layers:
        if L["name"] == active:
            Ein = E.copy()
        areal = L["density_g_cm3"] * L["thickness_um"] * 1e-4
        Eout = materials.slab_exit(E, L["material"], areal)
        if L["name"] == active:
            dose_active = damage.tid_gy(N, E - Eout, areal)
        E = Eout
    alive = Ein > 0
    hist = np.histogram(Ein[alive], bins=edges, weights=N[alive])[0]
    cen = np.sqrt(edges[:-1] * edges[1:])
    dd_binned = float((hist * niel.niel_at(cen, tab)[0]).sum())        # what the pipeline reports
    dd_unbinned = float((N[alive] * niel.niel_at(Ein[alive], tab)[0]).sum())  # NIEL at each particle's own energy
    below = alive & (Ein < edges[0])
    low = cen < 0.4
    pm = degrade.remaining(deg, dd_binned)["Pmax"]
    hd = hist * niel.niel_at(cen, tab)[0]
    return dict(bpd=bpd, sub=sub, n_incident_pts=len(N), dd_binned=dd_binned, dd_unbinned=dd_unbinned,
                binned_over_unbinned=dd_binned / dd_unbinned, tid_active_Gy=dose_active, pmax=pm, eol_W=100 * pm,
                share_dd_lt_0p1=float(hd[cen < 0.1].sum() / hd.sum()), share_dd_lt_0p4=float(hd[low].sum() / hd.sum()),
                nonempty_lt_0p4=f"{int((hist[low] > 0).sum())}/{int(low.sum())}",
                dropped_below_grid_frac=float(N[below].sum() / N[alive].sum()),
                fluence_lt_0p1_frac=float(hist[cen < 0.1].sum() / hist.sum()))

out = Path("diagnostics/grid_sensitivity")
rows = []
def go(tag, bpd, sub):
    t = time.time(); r = one(bpd, sub); r["experiment"] = tag; rows.append(r)
    print(f"{tag:5} bpd={bpd:>3} sub={sub:>4} Dd_binned={r['dd_binned']:.4e} Dd_unbinned={r['dd_unbinned']:.4e} EOL={r['eol_W']:.2f} "
          f"TID={r['tid_active_Gy']:.3f} ({time.time()-t:.0f}s)", flush=True)

for b in (10, 20, 40): go("check", b, 20)                       # must reproduce compare.csv
for s in (5, 10, 20, 40, 80, 160, 320): go("A", 20, s)           # fixed grid, vary transport sub-bins
for b in (10, 20, 40, 80, 160): go("B1", b, 20)                  # current behaviour: sub fixed per bin
for b in (10, 20, 40, 80): go("B2", b, 6400 // b)                # fixed incident sampling (6400/decade), vary grid
pd.DataFrame(rows).to_csv(out / "diagnostic_runs.csv", index=False)
