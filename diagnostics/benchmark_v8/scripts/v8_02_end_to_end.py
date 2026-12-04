"""Task 3: end-to-end comparison of the original and the alternative CSDA models with the existing MULASSIS results (benchmark_v7 tables, read only).
python -I scripts/v8_02_end_to_end.py
Every model runs the complete seven-layer transport (no substitution in the final dose step). The MULASSIS numbers are read from benchmark_v7; nothing is calibrated to them."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "model"))
import run_model as rm  # noqa: E402
import stopping_lib as sl  # noqa: E402
from run_model import ROOT, THICK, V8, config, dc  # noqa: E402

TAB = V8 / "tables"
VR = ROOT / "diagnostics" / "benchmark_v7" / "validation_results"
NIEL = ROOT / "diagnostics" / "srniel"
for layer, form in (("SiO2", "SiO2"), ("Au", "Au"), ("graphene", "graphene")):
    sl.write_table(rm.MT / f"stopping_{layer}_icru49_all.csv", form, "icru49_all")
rm.write_configs()

# the two configuration files load through the standard validator; the baseline copy reproduces the repository baseline exactly
for n in ("baseline_original", "alt_bragg_pstar"):
    p = V8 / "configs" / f"{n}.yaml"
    config.validate(yaml.safe_load(p.read_text(encoding="utf-8")), p.parent, require_damage=False)
cfg_root = rm.load_cfg()
cfg_copy = rm.load_cfg(V8 / "configs" / "baseline_original.yaml")
a, b = rm.run("baseline", 25, cfg_root), rm.run("baseline", 25, cfg_copy)
assert np.array_equal(a["fluence_bin"], b["fluence_bin"]) and np.array_equal(a["dose"], b["dose"]), "baseline configuration copy differs from paper_stack.yaml"
cfg_alt = rm.load_cfg(V8 / "configs" / "alt_bragg_pstar.yaml")
x = np.array([L.get("stopping_file") is not None for L in cfg_alt["cell"]["layers"]])
assert x.tolist() == [False, False, False, True, True, True, False], "alt config must carry stopping tables for perovskite, MoS2, FTO only"

spec = {t: pd.read_csv(VR / "processed_data" / f"spectrum_{t}um_csda_vs_mulassis_per_bin.csv") for t in THICK}
cen = spec[5].energy_centre_MeV.to_numpy()
edges = np.append(spec[5].energy_lo_MeV.to_numpy(), spec[5].energy_hi_MeV.iloc[-1])
mcd = pd.read_csv(VR / "tables" / "mulassis_dose_summary.csv")
mcd = mcd[mcd.simulation.isin(["T005_dose", "T025_dose", "T050_dose", "T100_dose_105737"])]
scen = dc.load_scenarios(NIEL, cen)
LAYERS = ["coverglass", "Au", "graphene", "perovskite", "MoS2", "FTO", "substrate_glass"]
RUN = {(m, t): rm.run(m, t, cfg_root) for m in rm.MODELS for t in THICK}


def mean_e(f):
    return float((f * cen).sum() / f.sum())


fl, lw, ddd = [], [], []
for (m, t), r in RUN.items():
    mc, er = spec[t].mc_fwd_cm2_per_bin.to_numpy(), spec[t].mc_error_cm2_per_bin.to_numpy()
    f = r["fluence_bin"]
    row = dict(model=m, thickness_um=t, csda_fluence_cm2=f.sum(), mulassis_fluence_cm2=mc.sum(), fluence_delta_pct=(mc.sum() / f.sum() - 1) * 100, csda_cutoff_MeV=r["cutoff"],
               mean_energy_csda_MeV=mean_e(f), mean_energy_mulassis_MeV=mean_e(mc), mean_energy_delta_pct=(mean_e(mc) / mean_e(f) - 1) * 100,
               normalised_L1_native=np.abs(f - mc).sum() / f.sum(), normalised_RMSE_native=float(np.sqrt(np.mean(((f - mc) / f.mean()) ** 2))),
               chi2_per_bin=float(np.mean(((f - mc) / np.where(er > 0, er, np.nan)) ** 2, where=er > 0)))
    for lo, hi, nm in ((0.01, 0.1, "lt0p1"), (0.1, 5, "0p1_5"), (5, 1000, "gt5")):
        msk = (cen >= lo) & (cen < hi)
        row[f"region_{nm}_delta_pct"] = (mc[msk].sum() / f[msk].sum() - 1) * 100
    fl.append(row)
    for i, L in enumerate(LAYERS):
        mrow = mcd[(mcd.thickness_um == t) & (mcd.layer == L)].iloc[0]
        lw.append(dict(model=m, thickness_um=t, layer=L, mc_status=mrow.classification, mc_dose_Gy=mrow.dose_Gy, mc_rel_stat_err_pct=mrow.rel_stat_error_pct, csda_total_Gy=r["dose"][i], csda_electronic_Gy=r["dose_el"][i],
                       csda_nuclear_local_Gy=r["dose"][i] - r["dose_el"][i], gap_vs_total_pct=(mrow.dose_Gy / r["dose"][i] - 1) * 100, gap_vs_electronic_only_pct=(mrow.dose_Gy / r["dose_el"][i] - 1) * 100))
    low = cen < 0.0502
    for k, N in scen.items():
        for lab, msk in (("10-50 keV", low), ("50 keV-1 GeV", ~low), ("full spectrum", np.ones_like(low))):
            d_c, d_m = float((f * N)[msk].sum()), float((mc * N)[msk].sum())
            ddd.append(dict(model=m, thickness_um=t, scenario=k, energy_range=lab, ddd_csda_MeV_g=d_c, ddd_mulassis_MeV_g=d_m, delta_pct=(d_m / d_c - 1) * 100,
                            mc_stat_error_pct_of_range=100 * float(np.sqrt(((er * N)[msk] ** 2).sum())) / d_m))
fl, lw, ddd = pd.DataFrame(fl), pd.DataFrame(lw), pd.DataFrame(ddd)
fl.to_csv(TAB / "v8_fluence_spectral_comparison.csv", index=False)
lw.to_csv(TAB / "v8_layerwise_dose_comparison.csv", index=False)
ddd.to_csv(TAB / "v8_ddd_comparison_by_energy_range.csv", index=False)

# does the dose improvement change transmission or the spectra?
tr = []
for t in THICK:
    for m in ("alt_bragg_pstar", "alt_low", "alt_high", "alt_icru49_IS", "alt_icru49_all", "hyp_g4_elemental_all", "au_icru49_only", "sio2_icru49_only"):
        f0, f1 = RUN[("baseline", t)]["fluence_bin"], RUN[(m, t)]["fluence_bin"]
        tr.append(dict(thickness_um=t, model=m, max_abs_per_bin_difference_cm2=float(np.abs(f1 - f0).max()), integrated_fluence_ratio=float(f1.sum() / f0.sum()),
                       identical_boundary4_spectrum=bool(np.array_equal(f0, f1)), mean_energy_ratio=mean_e(f1) / mean_e(f0)))
tr = pd.DataFrame(tr)
tr.to_csv(TAB / "v8_transmission_effect_of_model_change.csv", index=False)
pd.concat([pd.DataFrame(dict(model=m, thickness_um=t, energy_lo_MeV=edges[:-1], energy_hi_MeV=edges[1:], energy_centre_MeV=cen, csda_fluence_per_bin=r["fluence_bin"], mulassis_fwd_per_bin=spec[t].mc_fwd_cm2_per_bin.to_numpy(),
                         mulassis_error_per_bin=spec[t].mc_error_cm2_per_bin.to_numpy())) for (m, t), r in RUN.items() if m in ("baseline", "hyp_g4_elemental_all")]).to_csv(TAB / "v8_per_bin_spectra.csv", index=False)

rows = []
for t in THICK:
    mrow = mcd[(mcd.thickness_um == t) & (mcd.layer == "perovskite")].iloc[0]
    d = {m: RUN[(m, t)]["dose"][3] for m in rm.MODELS}
    de = {m: RUN[(m, t)]["dose_el"][3] for m in rm.MODELS}
    rows.append(dict(thickness_um=t, mc_status=mrow.classification, mulassis_Gy=mrow.dose_Gy, mulassis_stat_err_Gy=mrow.error_Gy, **{f"{m}_Gy": d[m] for m in rm.MODELS},
                     **{f"gap_{m}_pct": (mrow.dose_Gy / d[m] - 1) * 100 for m in rm.MODELS}, alt_electronic_only_Gy=de["alt_bragg_pstar"], alt_nuclear_local_Gy=d["alt_bragg_pstar"] - de["alt_bragg_pstar"],
                     mulassis_inside_alt_envelope=bool(d["alt_low"] <= mrow.dose_Gy <= d["alt_high"]),
                     mulassis_inside_alt_envelope_with_mc_2sigma=bool(d["alt_low"] <= mrow.dose_Gy + 2 * mrow.error_Gy and mrow.dose_Gy - 2 * mrow.error_Gy <= d["alt_high"])))
pd.DataFrame(rows).to_csv(TAB / "v8_perovskite_dose_comparison.csv", index=False)
pd.set_option("display.width", 250)
print(pd.DataFrame(rows).round(3).T.to_string())
print(fl[fl.model.isin(["baseline", "alt_bragg_pstar", "hyp_g4_elemental_all"])].round(3).T.to_string())
print(lw[lw.model.isin(["baseline", "alt_bragg_pstar", "hyp_g4_elemental_all"]) & lw.thickness_um.isin([5, 25, 50])].pivot_table(index=["thickness_um", "layer"], columns="model", values="gap_vs_total_pct").round(2).to_string())
print(ddd[(ddd.scenario == "total_srim") & ddd.model.isin(["baseline", "alt_bragg_pstar", "hyp_g4_elemental_all"])].pivot_table(index=["thickness_um", "energy_range"], columns="model", values="delta_pct").round(2).to_string())
print(tr.round(8).to_string())
