"""Displacement damage dose (DDD) = sum over MULASSIS energy bins of  bin fluence x NIEL(bin centre), for the perovskite layer.
Inputs: run6_omni.csv (MULASSIS omnidirectional fluence, boundary 4 = perovskite entrance) and an SR-NIEL table (energy_MeV, niel_MeV_cm2_g).
Usage: python diagnostics/srniel/fold_run6.py diagnostics/srniel/srniel_coulomb_srimEd.csv
Limits (entrance-spectrum estimate): thin-layer approximation (protons that slow down or stop inside the 600 nm layer are not tracked),
proton-only (no secondaries), NIEL source model must cover the energies used (Coulomb-only tables omit the hadronic term)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).parent
MEV_G_TO_GY = 1.602176634e-10          # 1 MeV/g = 1.602177e-13 J / 1e-3 kg
niel_csv = Path(sys.argv[1])
t = pd.read_csv(niel_csv, comment="#")
r = pd.read_csv(HERE / "run6_omni.csv", comment="#")
tot, fw, bw = (r[(r.bdy == 4) & (r.amn == a) & (r.amx == b)].reset_index(drop=True) for a, b in ((0, 180), (0, 90), (90, 180)))

# SR-NIEL's 20-per-decade energies are the geometric centres of the MULASSIS bins; every bin must find its own table point (no interpolation needed)
cent = np.sqrt(tot.elo_keV * tot.eup_keV).to_numpy() / 1e3
j = np.abs(np.log(t.energy_MeV.to_numpy()[None, :] / cent[:, None])).argmin(1)
assert np.abs(np.log(t.energy_MeV.to_numpy()[j] / cent)).max() < 5e-4, "SR-NIEL table does not contain every MULASSIS bin centre"
niel = t.niel_MeV_cm2_g.to_numpy()[j]
assert np.allclose(fw.fluence_cm2 + bw.fluence_cm2, tot.fluence_cm2, rtol=1e-4), "forward + backward != total"


def ddd(b, keep=None):
    k = np.ones(len(b), bool) if keep is None else keep
    d = b.fluence_cm2.to_numpy() * niel * k
    return d, np.sqrt(((b.err_cm2.to_numpy() * niel * k) ** 2).sum())   # bins treated as independent: approximation


def line(name, b, keep=None):
    d, e = ddd(b, keep)
    print(f"{name:46s} {d.sum():.4e} MeV/g = {d.sum() * MEV_G_TO_GY:.4e} Gy   MC stat +-{e / d.sum() * 100:5.2f} %")
    return d


print(f"NIEL table: {niel_csv.name}; omni boundary-4 fluence {tot.fluence_cm2.sum():.6e} cm-2")
dA = line("A  omni 0-180 deg, all 100 bins", tot)
line("B  omni, bin centre >= 50 keV", tot, cent >= 0.05)
line("B2 omni, bin centre >= 100 keV", tot, cent >= 0.1)
line("C  forward 0-90 deg only", fw)
line("D  backward 90-180 deg only", bw)
print("\nregime (bin centre)   fluence [cm-2]   DDD [MeV/g]    share")
edges = [0.01, 0.05, 0.2, 1, 3, 10, 30, 100, 1000.001]
rows = []
for lo, hi in zip(edges[:-1], edges[1:]):
    m = (cent >= lo) & (cent < hi)
    rows.append({"lo_MeV": lo, "hi_MeV": hi, "fluence_cm2": tot.fluence_cm2[m].sum(), "ddd_MeV_g": dA[m].sum(), "share_pct": dA[m].sum() / dA.sum() * 100})
    print(f"{lo:>7g}-{min(hi, 1000):<7g} MeV  {rows[-1]['fluence_cm2']:.4e}  {rows[-1]['ddd_MeV_g']:.4e}  {rows[-1]['share_pct']:6.2f} %")
top = np.argsort(dA)[::-1][:3]
print("largest bins:", "; ".join(f"{cent[i] * 1e3:.2f} keV {dA[i] / dA.sum() * 100:.1f} % (err/val {tot.err_cm2[i] / tot.fluence_cm2[i]:.2f})" for i in top))
pd.DataFrame({"centre_MeV": cent, "niel_MeV_cm2_g": niel, "fluence_cm2": tot.fluence_cm2, "err_cm2": tot.err_cm2, "ddd_MeV_g": dA}).to_csv(
    HERE / f"ddd_perbin_{niel_csv.stem}.csv", index=False, lineterminator="\n", float_format="%.5e")
