"""Task 4: low-energy (10-50 keV) NIEL investigation.   python -I scripts/v8_04_low_energy_niel.py
Independent ZBL-universal-potential NIEL (model/zbl_niel.py, same elements/Ed sets as the existing SR-NIEL tables) compared with the existing SR-NIEL Coulomb tables in the overlap region 50 keV-1 MeV and below 50 keV,
plus separate DDD estimates for 10-50 keV, 50 keV-1 GeV and the full spectrum. The original NIEL tables and benchmark_v7 results are only read."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "model"))
import stopping_lib as sl  # noqa: E402
import zbl_niel as zn  # noqa: E402
from stopping_lib import ROOT, V8  # noqa: E402
from src import niel as niel_mod  # noqa: E402

TAB, FIG = V8 / "tables", V8 / "figures"
VR = ROOT / "diagnostics" / "benchmark_v7" / "validation_results"
NIEL_DIR = ROOT / "diagnostics" / "srniel"
ED = {"srim": {"C": 28, "H": 10, "N": 28, "S": 25, "Pb": 25, "I": 25}, "aimd": {"C": 11, "H": 11, "N": 11, "S": 25, "Pb": 8, "I": 9}}    # eV, from the header of the SR-NIEL tables / L27
w = sl.mass_fractions("ThMA2MA2Pb3I10")
spec = {t: pd.read_csv(VR / "processed_data" / f"spectrum_{t}um_csda_vs_mulassis_per_bin.csv") for t in (5, 25, 50, 100)}
cen = spec[5].energy_centre_MeV.to_numpy()
n_low = int((cen < 1.0).sum())                                    # bins below 1 MeV
Ec = cen[:n_low]
tg = {el: zn.Target(sl.Z_OF[el], sl.A_OF[el]) for el in w}
# validation of the numerical scattering integral: total nuclear stopping (no threshold, no partition) vs the ZBL universal formula and PSTAR's nuclear column
vr = []
for sym in ("H", "C", "N", "O", "Si", "Mo", "Sn", "Pb", "Au"):
    t_ = zn.Target(sl.Z_OF[sym], sl.A_OF[sym])
    for E_ in (0.01, 0.05, 0.2, 1.0):
        num = t_.niel(E_, 0, False, False)
        zf, ps = float(sl.zbl_nuclear_el(sym, E_)), float(sl.pstar_el(sym, E_)[2])
        vr.append(dict(element=sym, energy_MeV=E_, numeric_Sn=num, zbl_universal_formula=zf, pstar_nuclear=ps, numeric_over_formula_minus1=num / zf - 1, numeric_over_pstar_minus1=num / ps - 1))
vr = pd.DataFrame(vr)
vr.to_csv(TAB / "v8_niel_numeric_nuclear_stopping_check.csv", index=False)
print(vr.round(3).to_string())
rows, tabs = [], {}
for ed in ("srim", "aimd"):
    zbl = np.array([sum(w[el] * tg[el].niel(E, ED[ed][el]) for el in w) for E in Ec])
    sn = np.array([sum(w[el] * tg[el].niel(E, 0, False, False) for el in w) for E in Ec])        # total nuclear stopping (no threshold, no partition): upper bound on NIEL
    sn_pstar_bragg = np.array(sl.bragg_compound("ThMA2MA2Pb3I10", Ec, "proxy")["nuclear"])
    t_ = niel_mod.load_niel(NIEL_DIR / f"srniel_coulomb_{ed}Ed.csv")
    tab = niel_mod.niel_at(Ec, t_)[0]
    tabs[ed] = dict(zbl=zbl, sn=sn, table=tab, sn_pstar=sn_pstar_bragg)
    for E, a, b, c, d in zip(Ec, zbl, tab, sn, sn_pstar_bragg):
        rows.append(dict(Ed_set=ed, energy_MeV=E, niel_zbl_numeric=a, niel_sr_niel_table_coulomb=b, ratio_zbl_over_table=a / b, nuclear_stopping_zbl_numeric=c, nuclear_stopping_pstar_bragg=d, table_over_nuclear_stopping_zbl=b / c, zbl_over_nuclear_stopping=a / c))
cmp_ = pd.DataFrame(rows)
cmp_.to_csv(TAB / "v8_niel_zbl_vs_sr_niel_table.csv", index=False)
bands = [(0.01, 0.0502, "10-50 keV (below the stated validity of the Coulomb model)"), (0.0502, 0.1, "50-100 keV"), (0.1, 0.3, "100-300 keV"), (0.3, 1.0, "300 keV-1 MeV")]
sm = []
for ed in ("srim", "aimd"):
    for lo, hi, lab in bands:
        m = (cmp_.Ed_set == ed) & (cmp_.energy_MeV >= lo) & (cmp_.energy_MeV < hi)
        r = cmp_[m].ratio_zbl_over_table
        sm.append(dict(Ed_set=ed, band=lab, n_bins=int(m.sum()), ratio_min=r.min(), ratio_mean=r.mean(), ratio_max=r.max(), table_over_Sn_min=cmp_[m].table_over_nuclear_stopping_zbl.min(), table_over_Sn_max=cmp_[m].table_over_nuclear_stopping_zbl.max(),
                       zbl_over_Sn_min=cmp_[m].zbl_over_nuclear_stopping.min(), zbl_over_Sn_max=cmp_[m].zbl_over_nuclear_stopping.max()))
sm = pd.DataFrame(sm)
sm.to_csv(TAB / "v8_niel_zbl_vs_table_band_summary.csv", index=False)
print(sm.round(3).to_string())

# DDD estimates by energy range and NIEL treatment (spectra: MULASSIS forward planar and the CSDA spectrum, identical for the original and the alternative model)
ddd = []
for ed in ("srim", "aimd"):
    tbl_all = niel_mod.niel_at(cen, niel_mod.load_niel(NIEL_DIR / f"srniel_total_{ed}Ed.csv"))[0]
    low = cen < 0.0502
    opts = {"original SR-NIEL table (total)": tbl_all[low], "ZBL-based NIEL (this work, not validated below 50 keV)": tabs[ed]["zbl"][low[:n_low]], "total nuclear stopping, ZBL numeric (upper bound: no threshold, no partition)": tabs[ed]["sn"][low[:n_low]]}
    for t, s in spec.items():
        mc, cs = s.mc_fwd_cm2_per_bin.to_numpy(), s.csda_cm2_per_bin.to_numpy()
        hi_c, hi_m = float((cs * tbl_all)[~low].sum()), float((mc * tbl_all)[~low].sum())
        for lab, N in opts.items():
            lc, lm = float((cs[low] * N).sum()), float((mc[low] * N).sum())
            ddd.append(dict(Ed_set=ed, thickness_um=t, low_energy_niel=lab, ddd_10_50keV_csda=lc, ddd_10_50keV_mulassis=lm, delta_10_50keV_pct=(lm / lc - 1) * 100, ddd_50keV_1GeV_csda=hi_c, ddd_50keV_1GeV_mulassis=hi_m, delta_50keV_1GeV_pct=(hi_m / hi_c - 1) * 100,
                            ddd_full_csda=lc + hi_c, ddd_full_mulassis=lm + hi_m, delta_full_pct=((lm + hi_m) / (lc + hi_c) - 1) * 100, share_of_csda_full_ddd_from_10_50keV_pct=100 * lc / (lc + hi_c)))
ddd = pd.DataFrame(ddd)
ddd.to_csv(TAB / "v8_ddd_low_energy_niel_options.csv", index=False)
pd.set_option("display.width", 250)
print(ddd[ddd.Ed_set == "srim"].round(2).to_string())

fig, ax = plt.subplots(1, 2, figsize=(12, 4.3))
for ed, c in (("srim", "C0"), ("aimd", "C1")):
    d = cmp_[cmp_.Ed_set == ed]
    ax[0].loglog(d.energy_MeV, d.niel_sr_niel_table_coulomb, c, label=f"SR-NIEL table (Coulomb), {ed} Ed")
    ax[0].loglog(d.energy_MeV, d.niel_zbl_numeric, c, ls="--", label=f"ZBL-based, {ed} Ed")
    ax[0].loglog(d.energy_MeV, d.nuclear_stopping_zbl_numeric, c, ls=":", label=f"total nuclear stopping (bound), {ed}")
    ax[1].semilogx(d.energy_MeV, d.ratio_zbl_over_table, c, label=f"ZBL-based / table, {ed} Ed")
ax[0].axvspan(0.01, 0.0502, color="0.9")
ax[1].axvspan(0.01, 0.0502, color="0.9")
ax[0].set(xlabel="proton energy (MeV)", ylabel="perovskite NIEL (MeV cm$^2$/g)", title="NIEL of the perovskite: existing table vs independent ZBL treatment")
ax[1].set(xlabel="proton energy (MeV)", ylabel="ratio", title="ZBL-based NIEL / SR-NIEL table (grey: below 50 keV)", ylim=(0.5, 1.5))
ax[1].axhline(1, color="k", lw=0.5)
for a in ax:
    a.title.set_fontsize(9)
    a.legend(fontsize=7)
fig.tight_layout()
for ext, kw in (("png", dict(dpi=300)), ("pdf", {}), ("svg", {})):
    fig.savefig(FIG / f"v8_fig07_low_energy_niel.{ext}", bbox_inches="tight", **kw)
