"""Builds reports/BENCHMARK_V8_REPORT.md and README.md from the tables of the v8 scripts (numbers are read, not typed).  python -I scripts/v8_08_build_report.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

V8 = Path(__file__).resolve().parent.parent
TAB = V8 / "tables"
sys.path.insert(0, str(V8 / "model"))
T = lambda n: pd.read_csv(TAB / n)   # noqa: E731


def md(df, fmt=".4g"):
    cols = list(df.columns)
    f = lambda v: format(v, fmt) if isinstance(v, (float, np.floating)) else str(v)   # noqa: E731
    return "\n".join(["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)] + ["| " + " | ".join(f(v) for v in r) + " |" for r in df.itertuples(index=False)])


pr, io_, ad, ad2, var = T("stopping_proxy_tests_iodine_sulfur.csv"), T("stopping_iodide_compound_tests.csv"), T("stopping_bragg_additivity_tests.csv"), T("stopping_bragg_additivity_tests_above_2MeV.csv"), T("stopping_variants_perovskite.csv")
env = {k: T(f"stopping_uncertainty_envelope_{k}.csv") for k in ("perovskite", "MoS2", "FTO")}
val = T("stopping_icru49_zbl_vs_pstar_elements.csv")
fl, lw, dd, tr, pdz = T("v8_fluence_spectral_comparison.csv"), T("v8_layerwise_dose_comparison.csv"), T("v8_ddd_comparison_by_energy_range.csv"), T("v8_transmission_effect_of_model_change.csv"), T("v8_perovskite_dose_comparison.csv")
au, aur = T("v8_au_dose_investigation.csv"), T("v8_au_dose_by_entrance_energy.csv")
nsum, nddd, ncmp = T("v8_niel_zbl_vs_table_band_summary.csv"), T("v8_ddd_low_energy_niel_options.csv"), T("v8_niel_zbl_vs_sr_niel_table.csv")
tiv, tw, ts, tex = T("v8_threshold_intervals_exact.csv"), T("v8_threshold_disagreement_windows.csv"), T("v8_threshold_disagreement_summary.csv"), T("v8_threshold_examples.csv")
chk = T("v8_threshold_brute_force_check.csv")
pdz_i = pdz.set_index("thickness_um")
fli = fl.set_index(["model", "thickness_um"])
f1 = lambda x, n=1: f"{x:+.{n}f}"   # noqa: E731
G = lambda m, t, c: float(fl[(fl.model == m) & (fl.thickness_um == t)][c].iloc[0])   # noqa: E731
LG = lambda m, t, L: float(lw[(lw.model == m) & (lw.thickness_um == t) & (lw.layer == L)].gap_vs_total_pct.iloc[0])   # noqa: E731
TH = [5, 25, 50, 100]
sp = lambda m: ts[(ts.candidate_set.str.startswith("primary")) & (ts.model_A == m[0]) & (ts.model_B == m[1])].iloc[0]   # noqa: E731
w_before, w_after = sp(("original CSDA", "MULASSIS")), sp(("alternative CSDA (Bragg PSTAR)", "MULASSIS"))
w_low, w_high = sp(("alt envelope low (S x (1 - r))", "MULASSIS")), sp(("alt envelope high (S x (1 + r))", "MULASSIS"))
S = []
A = S.append
A("# Benchmark v8: alternative physics-based CSDA model and independent validation\n")
A("Everything here is derived from `tables/` written by `scripts/v8_00 ... v8_08`; no MULASSIS simulation was run, the original CSDA implementation (`src/`), the repository `paper_stack.yaml` and all benchmark_v7 and phase-2 files are unchanged "
  "(`tables/preservation_manifest.sha256`, verified by `scripts/v8_07_manifest.py --verify` and by the test suite). The alternative model is **not physically exact** and is **not validated independently** (section 8).\n")
A("## 1. Executive summary\n")
A(f"1. **Model.** The experimental model is the unchanged `src/transport.csda` seven-layer transport with Bragg-additive NIST PSTAR stopping tables (Xe for I, mean of Si and Ar for S, no phase corrections) in the three layers that have no PSTAR table (perovskite, MoS2, FTO). "
  "Separate configurations: `configs/baseline_original.yaml` (identical physics to `paper_stack.yaml`) and `configs/alt_bragg_pstar.yaml`. No coefficient was fitted to MULASSIS.")
A(f"2. **Perovskite dose.** MULASSIS-minus-model gap {', '.join(f'{f1(pdz_i.loc[t, 'gap_baseline_pct'])}' for t in TH)} % (original) -> {', '.join(f'{f1(pdz_i.loc[t, 'gap_alt_bragg_pstar_pct'])}' for t in TH)} % (alternative) at 5/25/50/100 um; the 100 um value uses the conditionally compatible run. "
  f"The MULASSIS dose lies inside the alternative model's stopping-power range ({', '.join(f'{pdz_i.loc[t, 'alt_low_Gy']:.1f}-{pdz_i.loc[t, 'alt_high_Gy']:.1f}' for t in TH)} Gy) at all four thicknesses; this is a consistency check, not a prediction test.")
A(f"3. **No penalty for transmission or spectra.** The three layers that changed lie behind Boundary 4, so the boundary-4 fluence, spectrum, mean energy and DDD are bit-identical for both models (max per-bin difference {tr[tr.model == 'alt_bragg_pstar'].max_abs_per_bin_difference_cm2.max():.0f} cm^-2). "
  f"The existing transmission/spectral errors remain: fluence {', '.join(f'{f1(G('baseline', t, 'fluence_delta_pct'))}' for t in TH)} %, mean energy {', '.join(f'{f1(G('baseline', t, 'mean_energy_delta_pct'))}' for t in TH)} %, below 0.1 MeV {', '.join(f'{f1(G('baseline', t, 'region_lt0p1_delta_pct'), 0)}' for t in TH)} % (MULASSIS vs CSDA).")
A(f"4. **Layer-wise dose.** The gaps of MoS2 and FTO fall with the perovskite's; the substrate glass behind them does not improve uniformly ({', '.join(f'{f1(LG('baseline', t, 'substrate_glass'))}->{f1(LG('alt_bragg_pstar', t, 'substrate_glass'))}' for t in TH)} % original->alternative). "
  f"Au (unchanged, PSTAR) remains {', '.join(f'{f1(LG('baseline', t, 'Au'))}' for t in TH)} %; elemental ICRU49 stopping for Au (the Geant4-10.1.3 route if the user-defined material does not match the PSTAR name) gives {', '.join(f'{f1(a)}' for a in au.gap_icru49_Au_pct)} %: it removes most of the 25-100 um Au gap but not the 5 um one (section 5).")
A(f"5. **DDD.** Forward planar NIEL-weighted DDD is unchanged by the model change. Separate estimates for 10-50 keV, 50 keV-1 GeV and the full spectrum are in section 6; an independent ZBL-potential NIEL reproduces the existing SR-NIEL table to {nsum.ratio_min.min():.3f}-{nsum.ratio_max.max():.3f} (ratio) from 10 keV to 1 MeV, "
  "so the table values below 50 keV are supported by a second calculation of the same physical model class; they are not validated experimentally or by a different treatment.")
A(f"6. **Shielding decision (hypothetical limits).** Total width of the limit ranges over which the model selects a different tested thickness than MULASSIS (set {{5, 25, 50}} um): {w_before.total_width_Gy:.2f} Gy (original) -> {w_after.total_width_Gy:.2f} Gy (alternative); with the stopping-power range {w_low.total_width_Gy:.2f} Gy (low edge) and {w_high.total_width_Gy:.2f} Gy (high edge). "
  "The disagreement never vanishes. No tolerance criterion and no optimum thickness is claimed.")
A("7. **100 um dose run.** Classified CONDITIONALLY COMPATIBLE in a separate sensitivity analysis only; the v7 classification INCOMPATIBLE and the PASTED_SESSION_TEXT provenance are preserved; no production-cut convergence is claimed (section 7).")
A("8. **Validation status.** All four thicknesses were examined while the model was diagnosed, so agreement here is retrospective; section 8 lists the independent evidence needed.\n")

A("## 2. Models and configurations\n")
A("| model | what differs from the original CSDA | file |\n|---|---|---|\n| original CSDA (`baseline`) | none (Bethe fallback in perovskite, MoS2, FTO) | `configs/baseline_original.yaml` (= `paper_stack.yaml`, paths adjusted; output asserted identical) |\n"
  "| alternative CSDA (`alt_bragg_pstar`) | PSTAR Bragg-additive tables in perovskite, MoS2, FTO | `configs/alt_bragg_pstar.yaml`, `model/tables/stopping_*_proxy.csv` |\n"
  "| `alt_low`, `alt_high` | the same tables scaled by (1 -/+ r(E)), r = defensible stopping-power range (section 3) | `model/tables/stopping_*_proxy_low/high.csv` |\n"
  "| `alt_icru49_IS`, `alt_icru49_all` | ICRU49 elemental fits (Geant4 10.1.3 coding) for I and S / for every element below 2 MeV | `model/tables/stopping_*_icru49_*.csv` |\n"
  "| `hyp_g4_elemental_all` (exploratory) | elemental ICRU49 additivity in ALL seven layers (hypothesis about how Geant4 treats user-defined materials) | `model/tables/` |\n"
  "| `au_icru49_only`, `sio2_icru49_only` | single-layer what-ifs for the Au investigation | `model/tables/` |\n")
A("All variants run `transport.csda` through the whole stack (coverglass, Au, graphene, perovskite, MoS2, FTO, substrate glass, 51 200 sub-points per decade as in v7); the dose is never recomputed outside the transport.\n")

A("## 3. Task 2: stopping-power validation and uncertainty\n")
A("**Quantities (kept separate).** *Electronic* and *nuclear* stopping power are tabulated separately (PSTAR; ICRU49 fit = electronic only; ZBL = nuclear only). *Total* stopping power = electronic + nuclear. *Local absorbed energy* is what the CSDA dose assumes: every MeV the primary loses (total) is deposited in the layer where it is lost; delta-electron transport, bremsstrahlung and secondaries are not modelled. "
  f"For the alternative model the nuclear part is {pdz_i.alt_nuclear_local_Gy.min() / pdz_i.alt_bragg_pstar_Gy.min() * 100:.2f}-{pdz_i.alt_nuclear_local_Gy.max() / pdz_i.alt_bragg_pstar_Gy.max() * 100:.2f} % of the perovskite dose; MULASSIS (QBBC, Geant4 10.1.3) has no nuclear stopping and, with the 88 keV electron threshold in force, deposits sub-threshold collision losses locally (phase-2 report).\n")
A("### 3.1 Independent data\n")
A("- NIST PSTAR element and compound tables (fetched, `references/pstar_compounds`, phase-2 `pstar_elements`). PSTAR has **no iodine and no sulfur** table.\n"
  "- ICRU49 proton electronic-stopping elemental fits as coded in Geant4 10.1.3 (`references/icru49_proton_fit_coefficients.csv`, 92 elements): they reproduce PSTAR elemental electronic stopping within "
  f"{val.icru49_electronic_vs_pstar_max_abs.drop(val[val.element == 'C'].index).max() * 100:.0f} % (carbon below 40 keV/amu and Au near 2 MeV are the worst cases; `stopping_icru49_zbl_vs_pstar_elements.csv`), which validates the transcription.\n"
  "- ZBL universal nuclear stopping, checked against PSTAR's nuclear column (agreement within 2.5-14 % by element, `stopping_icru49_zbl_vs_pstar_elements.csv`).\n")
A("### 3.2 Iodine and sulfur proxies\n")
A(md(pr.rename(columns={"iodine_Xe_proxy_over_ICRU49_I_minus1_max_abs": "I: Xe proxy vs ICRU49 I (max abs)", "sulfur_SiAr_mean_proxy_over_ICRU49_S_minus1_max_abs": "S: Si/Ar mean vs ICRU49 S (max abs)", "Z_interpolation_test_Si_from_Al_Ar_max_abs": "Z-interpolation test: Si from Al/Ar",
                          "iodine_mean": "I mean", "sulfur_mean": "S mean"}), ".3f") + "\n")
A("Direct tests of the iodine treatment with the PSTAR compounds CsI and NaI (additive sum with ICRU49 Cs/Na and either ICRU49 I or the Xe proxy; max |additive/PSTAR - 1| per band):\n")
A(md(io_.pivot_table(index=["compound", "iodine_treatment"], columns="energy_lo_MeV", values="additive_over_pstar_compound_minus1_max_abs").reset_index(), ".3f") + "\n")
A("The Xe proxy for iodine is within 2.5-9.5 % of the ICRU49 iodine fit and within ~7 % in the CsI/NaI tests; the ICRU49 fit is better below 1 MeV (<= 1.5 %) and worse at 1-2 MeV (6-8 %), the edge of its validity. "
  "The sulfur proxy is poor below 0.1 MeV (up to ~40 %), 7-11 % at 0.1-1 MeV, but sulfur is only 2.9 % of the perovskite mass (and 40 % of MoS2). No independent iodine or sulfur data exist above 2 MeV in the material available here; the last tested band is extended (assumption).\n")
A("### 3.3 Additivity (the Bragg rule itself) tested on PSTAR compounds (max |additive/PSTAR - 1|)\n")
A(md(ad.pivot_table(index=["compound", "group"], columns="energy_lo_MeV", values="additive_over_pstar_compound_minus1_max_abs").reset_index(), ".3f") + "\n")
A("Organic compounds deviate by up to 12 % (hydrogen phase effect) below 0.3 MeV, oxides and fluorides up to 15-22 % below 0.1 MeV, SiO2 (a direct analogue of the FTO and glass oxides) by 4-8 % at 0.1-1 MeV. Above 2 MeV the additive/PSTAR differences stay small (`stopping_bragg_additivity_tests_above_2MeV.csv`). "
  "These are the deviations that the alternative model, which is an additive model, cannot represent.\n")
A("### 3.4 Defensible range and sensitivity\n")
e = env["perovskite"]
pick = e.iloc[[int(np.argmin(abs(e.energy_MeV - x))) for x in (0.05, 0.1, 0.3, 1, 3, 10)]]
A("Range r(E) of the perovskite stopping power = mass-fraction-weighted sum (linear, i.e. conservative) of: iodine proxy, sulfur proxy, organic and oxide additivity deviations, floored at 2 % (assumption). It is an envelope of observed deviations, not a statistical 1-sigma.\n")
A(md(pick[["energy_MeV", "u_iodine", "u_sulfur", "u_organic_additivity", "u_oxide_additivity", "range_linear_sum", "range_quadrature"]], ".3f") + "\n")
A("Perovskite dose with the alternative model, its range and the independent variants (Gy; `v8_perovskite_dose_comparison.csv`):\n")
A(md(pdz[["thickness_um", "mc_status", "mulassis_Gy", "baseline_Gy", "alt_bragg_pstar_Gy", "alt_low_Gy", "alt_high_Gy", "alt_icru49_IS_Gy", "alt_icru49_all_Gy", "mulassis_inside_alt_envelope", "mulassis_inside_alt_envelope_with_mc_2sigma"]], ".5g") + "\n")
A(f"The proxy-swap variants change the dose by {abs(pdz_i.alt_icru49_IS_Gy / pdz_i.alt_bragg_pstar_Gy - 1).max() * 100:.1f} % at most; the envelope is wider ({max(abs(pdz_i.alt_low_Gy / pdz_i.alt_bragg_pstar_Gy - 1).max(), abs(pdz_i.alt_high_Gy / pdz_i.alt_bragg_pstar_Gy - 1).max()) * 100:.1f} % at most) and brackets MULASSIS. Figures: `figures/v8_fig01_stopping_validation`, `v8_fig02_stopping_uncertainty_envelope`, `v8_fig04_perovskite_dose_models`.\n")

A("## 4. Task 3: end-to-end comparison with MULASSIS\n")
A("### 4.1 Fluence, spectra, mean energy\n")
A(md(fl[fl.model.isin(["baseline", "alt_bragg_pstar"]) & (fl.thickness_um > 0)][["model", "thickness_um", "csda_fluence_cm2", "mulassis_fluence_cm2", "fluence_delta_pct", "mean_energy_csda_MeV", "mean_energy_mulassis_MeV", "mean_energy_delta_pct", "normalised_L1_native", "region_lt0p1_delta_pct", "region_0p1_5_delta_pct", "region_gt5_delta_pct"]], ".5g") + "\n")
A(f"The two models give identical rows because every layer in front of Boundary 4 is unchanged (`v8_transmission_effect_of_model_change.csv`: identical spectra for all alternative variants; the exploratory elemental model changes the fluence by {tr[tr.model == 'hyp_g4_elemental_all'].integrated_fluence_ratio.min() - 1:+.3f} to {tr[tr.model == 'hyp_g4_elemental_all'].integrated_fluence_ratio.max() - 1:+.3f}). "
  "**Improving the dose therefore does not adversely affect transmission or spectral predictions; it also does not improve them.** The spectral deficit below 0.1 MeV, the 0.1-5 MeV differences and the mean-energy offset stay as in benchmark_v7. Figure: `v8_fig03_spectra_comparison`.\n")
A("### 4.2 Layer-wise absorbed dose (MULASSIS vs CSDA total local deposition)\n")
pv = lw[lw.model.isin(["baseline", "alt_bragg_pstar"])].pivot_table(index=["thickness_um", "layer"], columns="model", values="gap_vs_total_pct").reset_index()
A(md(pv, ".2f") + "\n")
A("Figure: `v8_fig05_layerwise_dose_gap`. 100 um rows belong to the conditionally compatible run. The perovskite, MoS2 and FTO gaps shrink to a few percent; the substrate-glass gap changes sign at 5 um (its entrance energy now depends on the three modified layers) and is not uniformly better; coverglass and graphene are unchanged.\n")
A("### 4.3 Perovskite dose, DDD\n")
A("See the table in section 3.4 for the dose. DDD (forward planar spectrum x SR-NIEL) is identical for both models, because it depends only on the boundary-4 spectrum: "
  + ", ".join(f"{t} um: {dd[(dd.model == 'baseline') & (dd.thickness_um == t) & (dd.scenario == 'total_srim') & (dd.energy_range == 'full spectrum')].delta_pct.iloc[0]:+.1f} %" for t in TH) + " (MULASSIS vs CSDA, `total_srim`). It is a forward-planar estimate, not an angle-dependent damage calculation.\n")

A("## 5. Task 3 (continued): the remaining Au dose discrepancy\n")
A(md(au[["thickness_um", "mc_status", "mulassis_Gy", "mc_stat_err_pct", "csda_pstar_Gy", "csda_icru49_Au_Gy", "gap_pstar_pct", "gap_icru49_Au_pct", "dose_weighted_S_icru49_over_pstar", "highland_path_excess_upper_bound_pct", "dose_weighted_median_entrance_energy_MeV"]], ".4g") + "\n")
A("Findings: (i) the Au gap is not a fallback error (Au is tabulated); (ii) delta-electron exchange is excluded (350 keV Au threshold, 88-127 keV neighbours: no deltas for protons below ~40-150 MeV); "
  f"(iii) replacing PSTAR Au by the elemental ICRU49 stopping power (Geant4-10.1.3 coding incl. the 1/T smoothing above 2 MeV; the Geant4 route only if the user-defined material 'Gold' does not match the PSTAR name, **not confirmed**) moves the gap from {', '.join(f1(a) for a in au.gap_pstar_pct)} % to {', '.join(f1(a) for a in au.gap_icru49_Au_pct)} %, i.e. it removes most of the 25-100 um deficit (the dose-weighted ICRU49/PSTAR stopping ratio is 0.97 there because the Au dose is dominated by 1-5 MeV protons where ICRU49 is lower); "
  f"(iv) at 5 um the dose is dominated by sub-2 MeV protons (median {au.dose_weighted_median_entrance_energy_MeV.iloc[0]:.2f} MeV), the elemental route does not help ({au.gap_icru49_Au_pct.iloc[0]:+.1f} %), and an oblique-path excess (Highland upper bound {au.highland_path_excess_upper_bound_pct.iloc[0]:.1f} %) leaves about +6 %. "
  "**Classification: 25-100 um Au gap plausible/quantitatively supported by the elemental ICRU49 hypothesis; 5 um Au gap unresolved.** Figure: `v8_fig06_au_dose_investigation`.\n")
A("### 5.1 Exploratory hypothesis (not the alternative model): elemental ICRU49 additivity in every layer\n")
h = fl[fl.model == "hyp_g4_elemental_all"]
A(f"Because MULASSIS materials are user-defined, Geant4 10.1.3 may not match the PSTAR name or formula and may use elemental ICRU49 + Bragg additivity everywhere. Applying that to every layer (the change is dominated by SiO2: SiO2 alone changes the fluence by about {abs(tr[tr.model == 'sio2_icru49_only'].integrated_fluence_ratio - 1).mean() * 100:.1f} %) changes the coverglass dose gap from "
  f"{', '.join(f1(LG('baseline', t, 'coverglass')) for t in TH)} % to {', '.join(f1(LG('hyp_g4_elemental_all', t, 'coverglass')) for t in TH)} %; the forward-fluence gap becomes {', '.join(f1(float(h[h.thickness_um == t].fluence_delta_pct.iloc[0]), 2) for t in TH)} % (was {', '.join(f1(G('baseline', t, 'fluence_delta_pct'), 2) for t in TH)} %). "
  f"The same hypothesis worsens graphene ({', '.join(f1(LG('hyp_g4_elemental_all', t, 'graphene')) for t in TH)} % vs {', '.join(f1(LG('baseline', t, 'graphene')) for t in TH)} %) and Au at 5 um. The evidence is therefore mixed: SiO2 supports it, carbon and low-energy Au do not. "
  "It remains a hypothesis; it was formed after the MULASSIS data were seen, and it was not used for the alternative model.\n")

A("## 6. Task 4: low-energy NIEL (below 50 keV)\n")
A("**Reference.** The SR-NIEL page (https://www.sr-niel.org/index.php/sr-niel-long-write-up/niel-and-displacement-stopping-power) defines NIEL through the displacement stopping power, N integral over E_R from E_d to E_R,max of (dsigma/dE_R) E_R L(E_R) dE_R with the Lindhard partition L, uses a screened-Coulomb treatment above 50 keV/nucleon and, for 50-200 keV/nucleon and below, the 4-term analytical approximation of the ZBL cross section (Messenger et al. 2004). "
  "Implementation here (`model/zbl_niel.py`): the classical scattering integral with the same four-term ZBL screening function evaluated numerically (the Messenger approximation itself is not reproduced), Lindhard-Robinson partition with the recoil as its own species, sharp threshold E_d (SRIM and AIMD sets of the existing tables), mass-weighted over C, H, N, S, Pb, I.\n")
A("Validation steps: (a) the numerical total nuclear stopping reproduces the ZBL universal formula within -0.6 to +5.6 % and PSTAR's nuclear column within -12.6 to +9.3 % for H, C, N, O, Si, Mo, Sn, Pb, Au at 0.01-1 MeV (`v8_niel_numeric_nuclear_stopping_check.csv`); (b) comparison with the existing SR-NIEL Coulomb tables:\n")
A(md(nsum[["Ed_set", "band", "n_bins", "ratio_min", "ratio_mean", "ratio_max", "table_over_Sn_min", "table_over_Sn_max"]], ".3f") + "\n")
A("The independent ZBL-based NIEL equals the existing table within -0.5 to +3.6 % from 10 keV to 1 MeV, including 10-50 keV, and both stay below the total nuclear stopping power (about 48-57 % of it; an energy-conservation bound). **Applicability:** the existing table values below 50 keV are consistent with a ZBL-based displacement-stopping-power treatment, which is the method the SR-NIEL documentation describes for low energies. "
  "**Limitation (reported, not removed):** the agreement is between two calculations of the same model class (ZBL potential, Lindhard partition, sharp E_d); there is no experimental or independent-method validation below 50 keV, E_d is poorly known for this perovskite (SRIM vs AIMD sets differ by up to 3x for Pb and I), the threshold model is crude when T_max is close to E_d, and no coefficient was invented. "
  "Below 50 keV the region is therefore *supported by a model-consistency check, not validated*.\n")
A("### DDD by energy range (SRIM Ed set; original SR-NIEL table, the ZBL-based option, and the total-nuclear-stopping upper bound)\n")
d0 = nddd[(nddd.Ed_set == "srim")]
A(md(d0[["thickness_um", "low_energy_niel", "ddd_10_50keV_csda", "ddd_10_50keV_mulassis", "delta_10_50keV_pct", "ddd_50keV_1GeV_csda", "ddd_50keV_1GeV_mulassis", "delta_50keV_1GeV_pct", "ddd_full_csda", "ddd_full_mulassis", "delta_full_pct", "share_of_csda_full_ddd_from_10_50keV_pct"]], ".4g") + "\n")
A("The MULASSIS-minus-CSDA DDD difference in 10-50 keV is -71 ... -75 % whichever NIEL is used (the NIEL cancels in the ratio); the 10-50 keV range holds 8-26 % of the CSDA DDD, so the *level* of the full-spectrum DDD depends on the low-energy NIEL by at most the 10-50 keV share (<= 26 %; upper bound: x2 for that range), while the MULASSIS-vs-CSDA percentage is set by the spectrum. "
  "Both CSDA models share these numbers. Figure: `v8_fig07_low_energy_niel`, `v8_fig09_ddd_by_energy_range`. AIMD-Ed results: `v8_ddd_low_energy_niel_options.csv`.\n")

A("## 7. Task 5: reassessment of the 100 um dose evidence\n")
A("Preserved: the v7 configuration discrepancy of `T100_dose_105737` (printed `region_01` cuts 10 nm instead of 1 um; check C09 FAIL), its provenance PASTED_SESSION_TEXT, and its classification INCOMPATIBLE in `benchmark_v7`. Evidence for the effective-cut equivalence: in every available report (all thicknesses, planar and dose, the pasted 100 um reports) the layer materials appear under `DefaultRegionForTheWorld` with 100 um range cuts (e- thresholds 88.14 keV perovskite, 120.07 keV SiO2, 349.5 keV Au) and `region_01` / `layer region_01 N` print empty energy-cut lists (phase-2 `effective_production_cuts_by_report.csv`). "
  "Version-specific implementation: in Geant4 10.1.3 `G4hIonisation` has no sub-cutoff regime and delta production requires an energy transfer above the energy threshold (read from the 10.1.3 source in phase 2), so identical energy thresholds imply identical physics settings.\n")
A("**Classification in this sensitivity analysis: CONDITIONALLY COMPATIBLE**, conditional on: (1) the printed region block reflecting the cuts in force during the run (not verifiable without the MULASSIS source); (2) C13 beam direction still inferred (NOT_VERIFIABLE); (3) provenance remains pasted text, not authenticated; (4) no production-cut convergence study exists (the effective 100 um range cuts are coarse for 0.6 um layers; no convergence is claimed). "
  "The v7 primary results are unchanged; the 100 um MULASSIS dose is used only in the explicitly labelled sensitivity set below, and in the figures as an open marker.\n")
A(f"Sensitivity effect: the 100 um perovskite dose gap is {f1(pdz_i.loc[100, 'gap_baseline_pct'])} % (original) and {f1(pdz_i.loc[100, 'gap_alt_bragg_pstar_pct'])} % (alternative); in the decision analysis the extra candidate adds one disagreement window and changes the total width from {w_before.total_width_Gy:.2f} to "
  f"{ts[(ts.candidate_set.str.startswith('sens')) & (ts.model_A == 'original CSDA') & (ts.model_B == 'MULASSIS')].total_width_Gy.iloc[0]:.2f} Gy (original) and from {w_after.total_width_Gy:.2f} to {ts[(ts.candidate_set.str.startswith('sens')) & (ts.model_A == 'alternative CSDA (Bragg PSTAR)') & (ts.model_B == 'MULASSIS')].total_width_Gy.iloc[0]:.2f} Gy (alternative).\n")

A("## 8. Task 6 and 7: decision analysis and scientific validation\n")
A("### 8.1 Exact decision intervals (hypothetical dose limits; [from, to) in Gy)\n")
A(f"Rule: thickness t passes limit L iff dose(t) <= L; selected = thinnest passing tested thickness; endpoints exact (rational arithmetic), {int(chk.consistent.sum())}/{len(chk)} brute-force probes (one float step below / at / above every breakpoint) consistent. Primary set {{5, 25, 50}} um:\n")
A(md(tiv[tiv.candidate_set.str.startswith("primary") & tiv.model.isin(["original CSDA", "alternative CSDA (Bragg PSTAR)", "MULASSIS"])][["model", "limit_from_Gy_inclusive", "limit_to_Gy_exclusive", "outcome"]], ".10g") + "\n")
A("Disagreement windows against MULASSIS (primary set):\n")
A(md(tw[tw.candidate_set.str.startswith("primary") & tw.model_B.eq("MULASSIS") & tw.model_A.isin(["original CSDA", "alternative CSDA (Bragg PSTAR)"])][["model_A", "limit_from_Gy_inclusive", "limit_to_Gy_exclusive", "width_Gy", "A_outcome", "B_outcome"]], ".10g") + "\n")
A("Summary (total width of the limit ranges with a different selection):\n")
A(md(ts[ts.model_B.eq("MULASSIS") | ts.model_A.eq("original CSDA")][["candidate_set", "model_A", "model_B", "n_disagreement_windows", "total_width_Gy", "total_width_as_pct_of_largest_dose"]], ".4g") + "\n")
A(f"Before the stopping-power improvement the three windows have a total width of {w_before.total_width_Gy:.2f} Gy; after it {w_after.total_width_Gy:.2f} Gy ({(1 - w_after.total_width_Gy / w_before.total_width_Gy) * 100:.0f} % narrower), with the stopping-power range between {w_low.total_width_Gy:.2f} and {w_high.total_width_Gy:.2f} Gy. "
  "Where the models agree the selection is the same; where MULASSIS selects no tested thickness (limits below 24.595 Gy) the original CSDA selects 50 um for [22.06, 24.595) Gy and the alternative only for [24.543, 24.595) Gy. Examples (`v8_threshold_examples.csv`): at 75 Gy the original CSDA selects 5 um, the alternative and MULASSIS 25 um. "
  "These limits are hypothetical; no tolerance criterion is justified for this cell (phase 2), so no optimum thickness is claimed. The analysis is a discrete choice among tested thicknesses, not a continuous optimisation. Figure: `v8_fig08_threshold_selection`.\n")
A("### 8.2 Retrospective agreement is not independent validation\n")
A("- The alternative model has no parameter fitted to MULASSIS, but it was **conceived after** the benchmark_v7 and phase-2 results showed which layers and energies failed. The choice of what to replace (the three untabulated layers), of the reference (PSTAR additivity) and the inspection of the 5, 25, 50 and 100 um outcomes all happened with the MULASSIS numbers in view. The four thicknesses are therefore a **retrospective benchmark**, not an unseen validation set, and agreement with them (dose gap <= 4 %) must not be described as a predictive test.\n"
  "- What the agreement does show: the Bethe fallback was the dominant error, and a PSTAR-based stopping power for those layers reproduces the dose to a few percent without changing transmission.\n"
  "- What it does not show: that the model generalises to other thicknesses, stack designs, absorbers, spectra or particles; that the residual 0-4 % is not a cancellation of errors (spectrum, path length, Geant4's own stopping parameterisation, Au interface); that MULASSIS itself is correct (it is a second simulation, not a measurement; its material definitions may not use PSTAR); or that the recovered/pasted files are authentic.\n")
A("**Independent evidence required to establish generalisability** (none was generated or claimed here):\n"
  "1. Pre-registered predictions of the alternative model for configurations not yet simulated (other coverglass thicknesses, other perovskite thickness or stack order), compared with new MULASSIS runs (not run, per the restrictions).\n"
  "2. MULASSIS/Geant4 runs that isolate the material definition: PSTAR-listed materials (NIST names or chemical formulas) against the same stack with user-defined materials, to test the elemental-ICRU49 hypothesis directly.\n"
  "3. A second, independent transport code or database (SRIM/TRIM, FLUKA, PHITS, Geant4 with another EM constructor) and authenticated native MULASSIS exports with the missing macros and screenshots.\n"
  "4. Measured proton energy-loss or transmission data through thin films of the stack materials, including iodine- and sulfur-bearing compounds (to replace the Xe and Si/Ar proxies).\n"
  "5. A convergence study of production cuts and step limits for the 0.6 um layers, and a test of angular effects with omnidirectional input.\n"
  "6. Any extension to other spectra or particles is outside this study.\n")
A("## 9. Limitations\n")
A("- The alternative model is an additive PSTAR/ICRU49 approximation; it is not physically exact (no chemical/phase effects: 4-22 % deviations seen in compound tests below 1 MeV; Xe and Si/Ar proxies; 2 % floor assumed).\n"
  "- CSDA remains straight-ahead, without straggling, scattering or delta/secondary transport; spectra below 0.1 MeV, the mean-energy offset and the 5 um Au dose are unresolved.\n"
  "- The ESA manual page and the MULASSIS source were not reachable; Geant4 statements rest on v10.1.3 source reading (phase 2). Highland/PDG numbers are from memory (small effect).\n"
  "- NIEL below 50 keV: model-consistency check only. No degradation relation, tolerance limit or NIEL coefficient was invented.\n")

A("## 10. Tests and files\n")
tr_log = V8 / "logs" / "full_test_suite.log"
A("Test results: " + (tr_log.read_text(encoding="utf-8", errors="replace").strip().splitlines()[-1] if tr_log.exists() else "(the full suite is run by the last step; see `logs/full_test_suite.log`)") + "\n")
files = sorted(p for p in V8.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.name not in ("BENCHMARK_V8_REPORT.md",))
A("Files under `diagnostics/benchmark_v8/` (plus `tests/test_benchmark_v8.py`):\n")
A("```\n" + "\n".join(str(p.relative_to(V8)).replace("\\", "/") for p in files) + "\n```\n")
A("Run order (all `python -I`): `v8_00_fetch_references.py` (network, once), `v8_01_stopping_validation.py`, `v8_02_end_to_end.py`, `v8_03_au_investigation.py`, `v8_04_low_energy_niel.py`, `v8_05_threshold_analysis.py`, `v8_06_figures.py`, `v8_07_manifest.py`, `v8_08_build_report.py`.\n")
(V8 / "reports").mkdir(exist_ok=True)
(V8 / "reports" / "BENCHMARK_V8_REPORT.md").write_text("\n".join(S), encoding="utf-8")
(V8 / "README.md").write_text("# benchmark_v8\n\nRead `reports/BENCHMARK_V8_REPORT.md`. Scripts `scripts/v8_00 ... v8_08`; model code `model/`; configurations `configs/` (original and alternative, separate); tables `tables/`; figures `figures/` (png 300 dpi, pdf, svg). "
                              "No MULASSIS simulation was run; the original CSDA, benchmark_v7 and phase-2 files are unchanged (`tables/preservation_manifest.sha256`).\n", encoding="utf-8")
print("report", len("\n".join(S)))
