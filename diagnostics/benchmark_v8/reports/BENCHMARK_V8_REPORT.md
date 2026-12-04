# Benchmark v8: alternative physics-based CSDA model and independent validation

Everything here is derived from `tables/` written by `scripts/v8_00 ... v8_08`; no MULASSIS simulation was run, the original CSDA implementation (`src/`), the repository `paper_stack.yaml` and all benchmark_v7 and phase-2 files are unchanged (`tables/preservation_manifest.sha256`, verified by `scripts/v8_07_manifest.py --verify` and by the test suite). The alternative model is **not physically exact** and is **not validated independently** (section 8).

## 1. Executive summary

1. **Model.** The experimental model is the unchanged `src/transport.csda` seven-layer transport with Bragg-additive NIST PSTAR stopping tables (Xe for I, mean of Si and Ar for S, no phase corrections) in the three layers that have no PSTAR table (perovskite, MoS2, FTO). Separate configurations: `configs/baseline_original.yaml` (identical physics to `paper_stack.yaml`) and `configs/alt_bragg_pstar.yaml`. No coefficient was fitted to MULASSIS.
2. **Perovskite dose.** MULASSIS-minus-model gap +45.5, +16.4, +11.5, +5.5 % (original) -> +3.9, +1.5, +0.2, +1.3 % (alternative) at 5/25/50/100 um; the 100 um value uses the conditionally compatible run. The MULASSIS dose lies inside the alternative model's stopping-power range (90.0-102.7, 35.2-39.4, 23.2-25.9, 12.0-13.3 Gy) at all four thicknesses; this is a consistency check, not a prediction test.
3. **No penalty for transmission or spectra.** The three layers that changed lie behind Boundary 4, so the boundary-4 fluence, spectrum, mean energy and DDD are bit-identical for both models (max per-bin difference 0 cm^-2). The existing transmission/spectral errors remain: fluence -1.9, -1.7, -2.1, -1.7 %, mean energy +2.4, +2.4, +2.9, +1.1 %, below 0.1 MeV -46, -43, -44, -42 % (MULASSIS vs CSDA).
4. **Layer-wise dose.** The gaps of MoS2 and FTO fall with the perovskite's; the substrate glass behind them does not improve uniformly (-2.0->+5.3, -1.7->+1.7, -2.1->+0.4, -0.7->+0.8 % original->alternative). Au (unchanged, PSTAR) remains +7.9, -0.4, -2.4, -3.3 %; elemental ICRU49 stopping for Au (the Geant4-10.1.3 route if the user-defined material does not match the PSTAR name) gives +9.3, +2.3, +0.3, -0.2 %: it removes most of the 25-100 um Au gap but not the 5 um one (section 5).
5. **DDD.** Forward planar NIEL-weighted DDD is unchanged by the model change. Separate estimates for 10-50 keV, 50 keV-1 GeV and the full spectrum are in section 6; an independent ZBL-potential NIEL reproduces the existing SR-NIEL table to 0.995-1.036 (ratio) from 10 keV to 1 MeV, so the table values below 50 keV are supported by a second calculation of the same physical model class; they are not validated experimentally or by a different treatment.
6. **Shielding decision (hypothetical limits).** Total width of the limit ranges over which the model selects a different tested thickness than MULASSIS (set {5, 25, 50} um): 39.19 Gy (original) -> 4.35 Gy (alternative); with the stopping-power range 14.22 Gy (low edge) and 5.48 Gy (high edge). The disagreement never vanishes. No tolerance criterion and no optimum thickness is claimed.
7. **100 um dose run.** Classified CONDITIONALLY COMPATIBLE in a separate sensitivity analysis only; the v7 classification INCOMPATIBLE and the PASTED_SESSION_TEXT provenance are preserved; no production-cut convergence is claimed (section 7).
8. **Validation status.** All four thicknesses were examined while the model was diagnosed, so agreement here is retrospective; section 8 lists the independent evidence needed.

## 2. Models and configurations

| model | what differs from the original CSDA | file |
|---|---|---|
| original CSDA (`baseline`) | none (Bethe fallback in perovskite, MoS2, FTO) | `configs/baseline_original.yaml` (= `paper_stack.yaml`, paths adjusted; output asserted identical) |
| alternative CSDA (`alt_bragg_pstar`) | PSTAR Bragg-additive tables in perovskite, MoS2, FTO | `configs/alt_bragg_pstar.yaml`, `model/tables/stopping_*_proxy.csv` |
| `alt_low`, `alt_high` | the same tables scaled by (1 -/+ r(E)), r = defensible stopping-power range (section 3) | `model/tables/stopping_*_proxy_low/high.csv` |
| `alt_icru49_IS`, `alt_icru49_all` | ICRU49 elemental fits (Geant4 10.1.3 coding) for I and S / for every element below 2 MeV | `model/tables/stopping_*_icru49_*.csv` |
| `hyp_g4_elemental_all` (exploratory) | elemental ICRU49 additivity in ALL seven layers (hypothesis about how Geant4 treats user-defined materials) | `model/tables/` |
| `au_icru49_only`, `sio2_icru49_only` | single-layer what-ifs for the Au investigation | `model/tables/` |

All variants run `transport.csda` through the whole stack (coverglass, Au, graphene, perovskite, MoS2, FTO, substrate glass, 51 200 sub-points per decade as in v7); the dose is never recomputed outside the transport.

## 3. Task 2: stopping-power validation and uncertainty

**Quantities (kept separate).** *Electronic* and *nuclear* stopping power are tabulated separately (PSTAR; ICRU49 fit = electronic only; ZBL = nuclear only). *Total* stopping power = electronic + nuclear. *Local absorbed energy* is what the CSDA dose assumes: every MeV the primary loses (total) is deposited in the layer where it is lost; delta-electron transport, bremsstrahlung and secondaries are not modelled. For the alternative model the nuclear part is 0.09-0.19 % of the perovskite dose; MULASSIS (QBBC, Geant4 10.1.3) has no nuclear stopping and, with the 88 keV electron threshold in force, deposits sub-threshold collision losses locally (phase-2 report).

### 3.1 Independent data

- NIST PSTAR element and compound tables (fetched, `references/pstar_compounds`, phase-2 `pstar_elements`). PSTAR has **no iodine and no sulfur** table.
- ICRU49 proton electronic-stopping elemental fits as coded in Geant4 10.1.3 (`references/icru49_proton_fit_coefficients.csv`, 92 elements): they reproduce PSTAR elemental electronic stopping within 8 % (carbon below 40 keV/amu and Au near 2 MeV are the worst cases; `stopping_icru49_zbl_vs_pstar_elements.csv`), which validates the transcription.
- ZBL universal nuclear stopping, checked against PSTAR's nuclear column (agreement within 2.5-14 % by element, `stopping_icru49_zbl_vs_pstar_elements.csv`).

### 3.2 Iodine and sulfur proxies

| energy_lo_MeV | energy_hi_MeV | I: Xe proxy vs ICRU49 I (max abs) | I mean | S: Si/Ar mean vs ICRU49 S (max abs) | S mean | Z-interpolation test: Si from Al/Ar |
|---|---|---|---|---|---|---|
| 0.030 | 0.100 | 0.051 | -0.002 | 0.418 | 0.290 | 0.133 |
| 0.100 | 0.300 | 0.095 | -0.083 | 0.107 | -0.012 | 0.100 |
| 0.300 | 1.000 | 0.073 | -0.035 | 0.067 | -0.047 | 0.041 |
| 1.000 | 2.000 | 0.025 | -0.024 | 0.053 | -0.047 | 0.038 |
| 2.000 | 10.000 | nan | nan | nan | nan | nan |
| 10.000 | 1000.000 | nan | nan | nan | nan | nan |

Direct tests of the iodine treatment with the PSTAR compounds CsI and NaI (additive sum with ICRU49 Cs/Na and either ICRU49 I or the Xe proxy; max |additive/PSTAR - 1| per band):

| compound | iodine_treatment | 0.03 | 0.1 | 0.3 | 1.0 |
|---|---|---|---|---|---|
| CsI | I = ICRU49 fit | 0.000 | 0.004 | 0.015 | 0.081 |
| CsI | I = Xe PSTAR proxy | 0.026 | 0.048 | 0.036 | 0.068 |
| NaI | I = ICRU49 fit | 0.000 | 0.004 | 0.008 | 0.060 |
| NaI | I = Xe PSTAR proxy | 0.038 | 0.068 | 0.053 | 0.041 |

The Xe proxy for iodine is within 2.5-9.5 % of the ICRU49 iodine fit and within ~7 % in the CsI/NaI tests; the ICRU49 fit is better below 1 MeV (<= 1.5 %) and worse at 1-2 MeV (6-8 %), the edge of its validity. The sulfur proxy is poor below 0.1 MeV (up to ~40 %), 7-11 % at 0.1-1 MeV, but sulfur is only 2.9 % of the perovskite mass (and 40 % of MoS2). No independent iodine or sulfur data exist above 2 MeV in the material available here; the last tested band is extended (assumption).

### 3.3 Additivity (the Bragg rule itself) tested on PSTAR compounds (max |additive/PSTAR - 1|)

| compound | group | 0.03 | 0.1 | 0.3 | 1.0 |
|---|---|---|---|---|---|
| Al2O3 | oxide/fluoride | 0.224 | 0.146 | 0.077 | 0.052 |
| CaF2 | oxide/fluoride | 0.000 | 0.003 | 0.010 | 0.025 |
| Kapton | organic | 0.056 | 0.056 | 0.031 | 0.017 |
| LiF | oxide/fluoride | 0.000 | 0.004 | 0.014 | 0.011 |
| Nylon | organic | 0.041 | 0.041 | 0.021 | 0.008 |
| PET | organic | 0.049 | 0.049 | 0.034 | 0.020 |
| PMMA | organic | 0.041 | 0.041 | 0.050 | 0.032 |
| Polyethylene | organic | 0.119 | 0.110 | 0.043 | 0.016 |
| Polystyrene | organic | 0.081 | 0.121 | 0.093 | 0.025 |
| SiO2 | oxide/fluoride | 0.150 | 0.084 | 0.043 | 0.038 |
| Water | water (H phase) | 0.221 | 0.180 | 0.083 | 0.027 |

Organic compounds deviate by up to 12 % (hydrogen phase effect) below 0.3 MeV, oxides and fluorides up to 15-22 % below 0.1 MeV, SiO2 (a direct analogue of the FTO and glass oxides) by 4-8 % at 0.1-1 MeV. Above 2 MeV the additive/PSTAR differences stay small (`stopping_bragg_additivity_tests_above_2MeV.csv`). These are the deviations that the alternative model, which is an additive model, cannot represent.

### 3.4 Defensible range and sensitivity

Range r(E) of the perovskite stopping power = mass-fraction-weighted sum (linear, i.e. conservative) of: iodine proxy, sulfur proxy, organic and oxide additivity deviations, floored at 2 % (assumption). It is an envelope of observed deviations, not a statistical 1-sigma.

| energy_MeV | u_iodine | u_sulfur | u_organic_additivity | u_oxide_additivity | range_linear_sum | range_quadrature |
|---|---|---|---|---|---|---|
| 0.051 | 0.023 | 0.022 | 0.048 | 0.000 | 0.093 | 0.058 |
| 0.098 | 0.033 | 0.013 | 0.047 | 0.000 | 0.092 | 0.058 |
| 0.303 | 0.038 | 0.004 | 0.037 | 0.000 | 0.079 | 0.053 |
| 0.992 | 0.034 | 0.003 | 0.016 | 0.000 | 0.053 | 0.038 |
| 3.078 | 0.035 | 0.002 | 0.008 | 0.000 | 0.045 | 0.036 |
| 10.077 | 0.036 | 0.002 | 0.006 | 0.000 | 0.044 | 0.037 |

Perovskite dose with the alternative model, its range and the independent variants (Gy; `v8_perovskite_dose_comparison.csv`):

| thickness_um | mc_status | mulassis_Gy | baseline_Gy | alt_bragg_pstar_Gy | alt_low_Gy | alt_high_Gy | alt_icru49_IS_Gy | alt_icru49_all_Gy | mulassis_inside_alt_envelope | mulassis_inside_alt_envelope_with_mc_2sigma |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 | VALIDATED | 100.08 | 68.775 | 96.341 | 89.989 | 102.67 | 98.038 | 97.7 | True | True |
| 25 | VALIDATED | 37.858 | 32.514 | 37.298 | 35.157 | 39.435 | 37.851 | 37.845 | True | True |
| 50 | VALIDATED | 24.595 | 22.06 | 24.543 | 23.169 | 25.915 | 24.892 | 24.899 | True | True |
| 100 | INCOMPATIBLE | 12.825 | 12.152 | 12.664 | 12.004 | 13.324 | 12.818 | 12.834 | True | True |

The proxy-swap variants change the dose by 1.8 % at most; the envelope is wider (6.6 % at most) and brackets MULASSIS. Figures: `figures/v8_fig01_stopping_validation`, `v8_fig02_stopping_uncertainty_envelope`, `v8_fig04_perovskite_dose_models`.

## 4. Task 3: end-to-end comparison with MULASSIS

### 4.1 Fluence, spectra, mean energy

| model | thickness_um | csda_fluence_cm2 | mulassis_fluence_cm2 | fluence_delta_pct | mean_energy_csda_MeV | mean_energy_mulassis_MeV | mean_energy_delta_pct | normalised_L1_native | region_lt0p1_delta_pct | region_0p1_5_delta_pct | region_gt5_delta_pct |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 5 | 5.9361e+09 | 5.8213e+09 | -1.9341 | 8.5308 | 8.7397 | 2.4482 | 0.040596 | -45.746 | 0.083574 | 0.70652 |
| baseline | 25 | 3.39e+09 | 3.3329e+09 | -1.6845 | 14.113 | 14.457 | 2.4353 | 0.030827 | -42.972 | -1.6673 | 0.25781 |
| baseline | 50 | 2.5537e+09 | 2.5009e+09 | -2.0644 | 18.037 | 18.566 | 2.9336 | 0.033856 | -43.519 | -2.9204 | 0.33978 |
| baseline | 100 | 1.7357e+09 | 1.7058e+09 | -1.7199 | 25.345 | 25.625 | 1.1067 | 0.032527 | -41.753 | -2.8947 | -0.27436 |
| alt_bragg_pstar | 5 | 5.9361e+09 | 5.8213e+09 | -1.9341 | 8.5308 | 8.7397 | 2.4482 | 0.040596 | -45.746 | 0.083574 | 0.70652 |
| alt_bragg_pstar | 25 | 3.39e+09 | 3.3329e+09 | -1.6845 | 14.113 | 14.457 | 2.4353 | 0.030827 | -42.972 | -1.6673 | 0.25781 |
| alt_bragg_pstar | 50 | 2.5537e+09 | 2.5009e+09 | -2.0644 | 18.037 | 18.566 | 2.9336 | 0.033856 | -43.519 | -2.9204 | 0.33978 |
| alt_bragg_pstar | 100 | 1.7357e+09 | 1.7058e+09 | -1.7199 | 25.345 | 25.625 | 1.1067 | 0.032527 | -41.753 | -2.8947 | -0.27436 |

The two models give identical rows because every layer in front of Boundary 4 is unchanged (`v8_transmission_effect_of_model_change.csv`: identical spectra for all alternative variants; the exploratory elemental model changes the fluence by -0.020 to -0.009). **Improving the dose therefore does not adversely affect transmission or spectral predictions; it also does not improve them.** The spectral deficit below 0.1 MeV, the 0.1-5 MeV differences and the mean-energy offset stay as in benchmark_v7. Figure: `v8_fig03_spectra_comparison`.

### 4.2 Layer-wise absorbed dose (MULASSIS vs CSDA total local deposition)

| thickness_um | layer | alt_bragg_pstar | baseline |
|---|---|---|---|
| 5 | Au | 7.91 | 7.91 |
| 5 | FTO | 3.54 | 27.39 |
| 5 | MoS2 | 4.97 | 27.24 |
| 5 | coverglass | 1.33 | 1.33 |
| 5 | graphene | -0.16 | -0.16 |
| 5 | perovskite | 3.88 | 45.52 |
| 5 | substrate_glass | 5.31 | -2.01 |
| 25 | Au | -0.42 | -0.42 |
| 25 | FTO | 0.18 | 8.00 |
| 25 | MoS2 | 2.46 | 8.58 |
| 25 | coverglass | 1.48 | 1.48 |
| 25 | graphene | -1.06 | -1.06 |
| 25 | perovskite | 1.50 | 16.43 |
| 25 | substrate_glass | 1.67 | -1.74 |
| 50 | Au | -2.39 | -2.39 |
| 50 | FTO | -1.11 | 4.69 |
| 50 | MoS2 | 1.35 | 5.20 |
| 50 | coverglass | 1.41 | 1.41 |
| 50 | graphene | -2.22 | -2.22 |
| 50 | perovskite | 0.21 | 11.49 |
| 50 | substrate_glass | 0.39 | -2.08 |
| 100 | Au | -3.34 | -3.34 |
| 100 | FTO | -0.46 | 0.79 |
| 100 | MoS2 | 1.65 | 1.01 |
| 100 | coverglass | 0.89 | 0.89 |
| 100 | graphene | -1.39 | -1.39 |
| 100 | perovskite | 1.27 | 5.54 |
| 100 | substrate_glass | 0.79 | -0.74 |

Figure: `v8_fig05_layerwise_dose_gap`. 100 um rows belong to the conditionally compatible run. The perovskite, MoS2 and FTO gaps shrink to a few percent; the substrate-glass gap changes sign at 5 um (its entrance energy now depends on the three modified layers) and is not uniformly better; coverglass and graphene are unchanged.

### 4.3 Perovskite dose, DDD

See the table in section 3.4 for the dose. DDD (forward planar spectrum x SR-NIEL) is identical for both models, because it depends only on the boundary-4 spectrum: 5 um: -20.1 %, 25 um: -13.8 %, 50 um: -12.8 %, 100 um: -8.8 % (MULASSIS vs CSDA, `total_srim`). It is a forward-planar estimate, not an angle-dependent damage calculation.

## 5. Task 3 (continued): the remaining Au dose discrepancy

| thickness_um | mc_status | mulassis_Gy | mc_stat_err_pct | csda_pstar_Gy | csda_icru49_Au_Gy | gap_pstar_pct | gap_icru49_Au_pct | dose_weighted_S_icru49_over_pstar | highland_path_excess_upper_bound_pct | dose_weighted_median_entrance_energy_MeV |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 | VALIDATED | 57.42 | 0.1237 | 53.21 | 52.52 | 7.912 | 9.339 | 0.9871 | 3.021 | 0.7335 |
| 25 | VALIDATED | 22.51 | 0.1936 | 22.6 | 22 | -0.4175 | 2.304 | 0.9735 | 3.152 | 1.503 |
| 50 | VALIDATED | 14.84 | 0.2372 | 15.2 | 14.79 | -2.392 | 0.3497 | 0.9728 | 3.778 | 1.734 |
| 100 | INCOMPATIBLE | 7.968 | 0.3042 | 8.243 | 7.982 | -3.341 | -0.1744 | 0.9684 | 3.441 | 2.534 |

Findings: (i) the Au gap is not a fallback error (Au is tabulated); (ii) delta-electron exchange is excluded (350 keV Au threshold, 88-127 keV neighbours: no deltas for protons below ~40-150 MeV); (iii) replacing PSTAR Au by the elemental ICRU49 stopping power (Geant4-10.1.3 coding incl. the 1/T smoothing above 2 MeV; the Geant4 route only if the user-defined material 'Gold' does not match the PSTAR name, **not confirmed**) moves the gap from +7.9, -0.4, -2.4, -3.3 % to +9.3, +2.3, +0.3, -0.2 %, i.e. it removes most of the 25-100 um deficit (the dose-weighted ICRU49/PSTAR stopping ratio is 0.97 there because the Au dose is dominated by 1-5 MeV protons where ICRU49 is lower); (iv) at 5 um the dose is dominated by sub-2 MeV protons (median 0.73 MeV), the elemental route does not help (+9.3 %), and an oblique-path excess (Highland upper bound 3.0 %) leaves about +6 %. **Classification: 25-100 um Au gap plausible/quantitatively supported by the elemental ICRU49 hypothesis; 5 um Au gap unresolved.** Figure: `v8_fig06_au_dose_investigation`.

### 5.1 Exploratory hypothesis (not the alternative model): elemental ICRU49 additivity in every layer

Because MULASSIS materials are user-defined, Geant4 10.1.3 may not match the PSTAR name or formula and may use elemental ICRU49 + Bragg additivity everywhere. Applying that to every layer (the change is dominated by SiO2: SiO2 alone changes the fluence by about 1.5 %) changes the coverglass dose gap from +1.3, +1.5, +1.4, +0.9 % to -0.8, -0.2, -0.2, -0.2 %; the forward-fluence gap becomes -0.99, -0.27, -0.08, +0.02 % (was -1.93, -1.68, -2.06, -1.72 %). The same hypothesis worsens graphene (+5.7, +3.0, +1.9, +1.3 % vs -0.2, -1.1, -2.2, -1.4 %) and Au at 5 um. The evidence is therefore mixed: SiO2 supports it, carbon and low-energy Au do not. It remains a hypothesis; it was formed after the MULASSIS data were seen, and it was not used for the alternative model.

## 6. Task 4: low-energy NIEL (below 50 keV)

**Reference.** The SR-NIEL page (https://www.sr-niel.org/index.php/sr-niel-long-write-up/niel-and-displacement-stopping-power) defines NIEL through the displacement stopping power, N integral over E_R from E_d to E_R,max of (dsigma/dE_R) E_R L(E_R) dE_R with the Lindhard partition L, uses a screened-Coulomb treatment above 50 keV/nucleon and, for 50-200 keV/nucleon and below, the 4-term analytical approximation of the ZBL cross section (Messenger et al. 2004). Implementation here (`model/zbl_niel.py`): the classical scattering integral with the same four-term ZBL screening function evaluated numerically (the Messenger approximation itself is not reproduced), Lindhard-Robinson partition with the recoil as its own species, sharp threshold E_d (SRIM and AIMD sets of the existing tables), mass-weighted over C, H, N, S, Pb, I.

Validation steps: (a) the numerical total nuclear stopping reproduces the ZBL universal formula within -0.6 to +5.6 % and PSTAR's nuclear column within -12.6 to +9.3 % for H, C, N, O, Si, Mo, Sn, Pb, Au at 0.01-1 MeV (`v8_niel_numeric_nuclear_stopping_check.csv`); (b) comparison with the existing SR-NIEL Coulomb tables:

| Ed_set | band | n_bins | ratio_min | ratio_mean | ratio_max | table_over_Sn_min | table_over_Sn_max |
|---|---|---|---|---|---|---|---|
| srim | 10-50 keV (below the stated validity of the Coulomb model) | 14 | 0.995 | 1.009 | 1.021 | 0.482 | 0.500 |
| srim | 50-100 keV | 6 | 1.022 | 1.024 | 1.025 | 0.498 | 0.500 |
| srim | 100-300 keV | 10 | 1.019 | 1.022 | 1.024 | 0.488 | 0.498 |
| srim | 300 keV-1 MeV | 10 | 1.002 | 1.011 | 1.018 | 0.477 | 0.487 |
| aimd | 10-50 keV (below the stated validity of the Coulomb model) | 14 | 1.011 | 1.023 | 1.034 | 0.563 | 0.570 |
| aimd | 50-100 keV | 6 | 1.035 | 1.036 | 1.036 | 0.564 | 0.568 |
| aimd | 100-300 keV | 10 | 1.030 | 1.033 | 1.035 | 0.550 | 0.563 |
| aimd | 300 keV-1 MeV | 10 | 1.003 | 1.019 | 1.029 | 0.540 | 0.548 |

The independent ZBL-based NIEL equals the existing table within -0.5 to +3.6 % from 10 keV to 1 MeV, including 10-50 keV, and both stay below the total nuclear stopping power (about 48-57 % of it; an energy-conservation bound). **Applicability:** the existing table values below 50 keV are consistent with a ZBL-based displacement-stopping-power treatment, which is the method the SR-NIEL documentation describes for low energies. **Limitation (reported, not removed):** the agreement is between two calculations of the same model class (ZBL potential, Lindhard partition, sharp E_d); there is no experimental or independent-method validation below 50 keV, E_d is poorly known for this perovskite (SRIM vs AIMD sets differ by up to 3x for Pb and I), the threshold model is crude when T_max is close to E_d, and no coefficient was invented. Below 50 keV the region is therefore *supported by a model-consistency check, not validated*.

### DDD by energy range (SRIM Ed set; original SR-NIEL table, the ZBL-based option, and the total-nuclear-stopping upper bound)

| thickness_um | low_energy_niel | ddd_10_50keV_csda | ddd_10_50keV_mulassis | delta_10_50keV_pct | ddd_50keV_1GeV_csda | ddd_50keV_1GeV_mulassis | delta_50keV_1GeV_pct | ddd_full_csda | ddd_full_mulassis | delta_full_pct | share_of_csda_full_ddd_from_10_50keV_pct |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | original SR-NIEL table (total) | 9.968e+07 | 2.477e+07 | -75.15 | 2.861e+08 | 2.834e+08 | -0.9191 | 3.857e+08 | 3.082e+08 | -20.1 | 25.84 |
| 5 | ZBL-based NIEL (this work, not validated below 50 keV) | 1.006e+08 | 2.509e+07 | -75.06 | 2.861e+08 | 2.834e+08 | -0.9191 | 3.867e+08 | 3.085e+08 | -20.21 | 26.02 |
| 5 | total nuclear stopping, ZBL numeric (upper bound: no threshold, no partition) | 2.016e+08 | 4.985e+07 | -75.27 | 2.861e+08 | 2.834e+08 | -0.9191 | 4.877e+08 | 3.333e+08 | -31.65 | 41.34 |
| 25 | original SR-NIEL table (total) | 1.655e+07 | 4.44e+06 | -73.17 | 9.54e+07 | 9.211e+07 | -3.454 | 1.12e+08 | 9.655e+07 | -13.76 | 14.78 |
| 25 | ZBL-based NIEL (this work, not validated below 50 keV) | 1.671e+07 | 4.5e+06 | -73.07 | 9.54e+07 | 9.211e+07 | -3.454 | 1.121e+08 | 9.661e+07 | -13.83 | 14.9 |
| 25 | total nuclear stopping, ZBL numeric (upper bound: no threshold, no partition) | 3.347e+07 | 8.933e+06 | -73.31 | 9.54e+07 | 9.211e+07 | -3.454 | 1.289e+08 | 1.01e+08 | -21.6 | 25.97 |
| 50 | original SR-NIEL table (total) | 8.292e+06 | 2.294e+06 | -72.34 | 6.026e+07 | 5.748e+07 | -4.606 | 6.855e+07 | 5.978e+07 | -12.8 | 12.1 |
| 50 | ZBL-based NIEL (this work, not validated below 50 keV) | 8.369e+06 | 2.324e+06 | -72.23 | 6.026e+07 | 5.748e+07 | -4.606 | 6.863e+07 | 5.981e+07 | -12.85 | 12.2 |
| 50 | total nuclear stopping, ZBL numeric (upper bound: no threshold, no partition) | 1.677e+07 | 4.616e+06 | -72.48 | 6.026e+07 | 5.748e+07 | -4.606 | 7.703e+07 | 6.21e+07 | -19.38 | 21.77 |
| 100 | original SR-NIEL table (total) | 2.554e+06 | 7.293e+05 | -71.44 | 2.806e+07 | 2.718e+07 | -3.125 | 3.061e+07 | 2.791e+07 | -8.824 | 8.342 |
| 100 | ZBL-based NIEL (this work, not validated below 50 keV) | 2.578e+06 | 7.395e+05 | -71.31 | 2.806e+07 | 2.718e+07 | -3.125 | 3.064e+07 | 2.792e+07 | -8.862 | 8.414 |
| 100 | total nuclear stopping, ZBL numeric (upper bound: no threshold, no partition) | 5.165e+06 | 1.466e+06 | -71.62 | 2.806e+07 | 2.718e+07 | -3.125 | 3.322e+07 | 2.865e+07 | -13.77 | 15.54 |

The MULASSIS-minus-CSDA DDD difference in 10-50 keV is -71 ... -75 % whichever NIEL is used (the NIEL cancels in the ratio); the 10-50 keV range holds 8-26 % of the CSDA DDD, so the *level* of the full-spectrum DDD depends on the low-energy NIEL by at most the 10-50 keV share (<= 26 %; upper bound: x2 for that range), while the MULASSIS-vs-CSDA percentage is set by the spectrum. Both CSDA models share these numbers. Figure: `v8_fig07_low_energy_niel`, `v8_fig09_ddd_by_energy_range`. AIMD-Ed results: `v8_ddd_low_energy_niel_options.csv`.

## 7. Task 5: reassessment of the 100 um dose evidence

Preserved: the v7 configuration discrepancy of `T100_dose_105737` (printed `region_01` cuts 10 nm instead of 1 um; check C09 FAIL), its provenance PASTED_SESSION_TEXT, and its classification INCOMPATIBLE in `benchmark_v7`. Evidence for the effective-cut equivalence: in every available report (all thicknesses, planar and dose, the pasted 100 um reports) the layer materials appear under `DefaultRegionForTheWorld` with 100 um range cuts (e- thresholds 88.14 keV perovskite, 120.07 keV SiO2, 349.5 keV Au) and `region_01` / `layer region_01 N` print empty energy-cut lists (phase-2 `effective_production_cuts_by_report.csv`). Version-specific implementation: in Geant4 10.1.3 `G4hIonisation` has no sub-cutoff regime and delta production requires an energy transfer above the energy threshold (read from the 10.1.3 source in phase 2), so identical energy thresholds imply identical physics settings.

**Classification in this sensitivity analysis: CONDITIONALLY COMPATIBLE**, conditional on: (1) the printed region block reflecting the cuts in force during the run (not verifiable without the MULASSIS source); (2) C13 beam direction still inferred (NOT_VERIFIABLE); (3) provenance remains pasted text, not authenticated; (4) no production-cut convergence study exists (the effective 100 um range cuts are coarse for 0.6 um layers; no convergence is claimed). The v7 primary results are unchanged; the 100 um MULASSIS dose is used only in the explicitly labelled sensitivity set below, and in the figures as an open marker.

Sensitivity effect: the 100 um perovskite dose gap is +5.5 % (original) and +1.3 % (alternative); in the decision analysis the extra candidate adds one disagreement window and changes the total width from 39.19 to 39.86 Gy (original) and from 4.35 to 4.51 Gy (alternative).

## 8. Task 6 and 7: decision analysis and scientific validation

### 8.1 Exact decision intervals (hypothetical dose limits; [from, to) in Gy)

Rule: thickness t passes limit L iff dose(t) <= L; selected = thinnest passing tested thickness; endpoints exact (rational arithmetic), 147/147 brute-force probes (one float step below / at / above every breakpoint) consistent. Primary set {5, 25, 50} um:

| model | limit_from_Gy_inclusive | limit_to_Gy_exclusive | outcome |
|---|---|---|---|
| original CSDA | 0 | 22.05996388 | no candidate in this set passes |
| original CSDA | 22.05996388 | 32.51436343 | 50 um |
| original CSDA | 32.51436343 | 68.77501123 | 25 um |
| original CSDA | 68.77501123 | inf | 5 um |
| alternative CSDA (Bragg PSTAR) | 0 | 24.54263519 | no candidate in this set passes |
| alternative CSDA (Bragg PSTAR) | 24.54263519 | 37.29769831 | 50 um |
| alternative CSDA (Bragg PSTAR) | 37.29769831 | 96.34063289 | 25 um |
| alternative CSDA (Bragg PSTAR) | 96.34063289 | inf | 5 um |
| MULASSIS | 0 | 24.59494 | no candidate in this set passes |
| MULASSIS | 24.59494 | 37.85787 | 50 um |
| MULASSIS | 37.85787 | 100.0819 | 25 um |
| MULASSIS | 100.0819 | inf | 5 um |

Disagreement windows against MULASSIS (primary set):

| model_A | limit_from_Gy_inclusive | limit_to_Gy_exclusive | width_Gy | A_outcome | B_outcome |
|---|---|---|---|---|---|
| original CSDA | 22.05996388 | 24.59494 | 2.534976121 | 50 um | none passes |
| original CSDA | 32.51436343 | 37.85787 | 5.343506575 | 25 um | 50 um |
| original CSDA | 68.77501123 | 100.0819 | 31.30688877 | 5 um | 25 um |
| alternative CSDA (Bragg PSTAR) | 24.54263519 | 24.59494 | 0.05230480641 | 50 um | none passes |
| alternative CSDA (Bragg PSTAR) | 37.29769831 | 37.85787 | 0.5601716876 | 25 um | 50 um |
| alternative CSDA (Bragg PSTAR) | 96.34063289 | 100.0819 | 3.741267108 | 5 um | 25 um |

Summary (total width of the limit ranges with a different selection):

| candidate_set | model_A | model_B | n_disagreement_windows | total_width_Gy | total_width_as_pct_of_largest_dose |
|---|---|---|---|---|---|
| primary {5, 25, 50} um | original CSDA | MULASSIS | 3 | 39.19 | 39.15 |
| primary {5, 25, 50} um | alternative CSDA (Bragg PSTAR) | MULASSIS | 3 | 4.354 | 4.35 |
| primary {5, 25, 50} um | original CSDA | alternative CSDA (Bragg PSTAR) | 3 | 34.83 | 36.15 |
| primary {5, 25, 50} um | alt envelope low (S x (1 - r)) | MULASSIS | 3 | 14.22 | 14.21 |
| primary {5, 25, 50} um | alt envelope high (S x (1 + r)) | MULASSIS | 3 | 5.482 | 5.34 |
| primary {5, 25, 50} um | alt ICRU49 I,S variant | MULASSIS | 3 | 2.348 | 2.346 |
| primary {5, 25, 50} um | alt ICRU49 elemental variant | MULASSIS | 3 | 2.699 | 2.697 |
| sensitivity {5, 25, 50, 100} um (100 um MULASSIS dose: CONDITIONALLY COMPATIBLE) | original CSDA | MULASSIS | 4 | 39.86 | 39.83 |
| sensitivity {5, 25, 50, 100} um (100 um MULASSIS dose: CONDITIONALLY COMPATIBLE) | alternative CSDA (Bragg PSTAR) | MULASSIS | 4 | 4.515 | 4.511 |
| sensitivity {5, 25, 50, 100} um (100 um MULASSIS dose: CONDITIONALLY COMPATIBLE) | original CSDA | alternative CSDA (Bragg PSTAR) | 4 | 35.34 | 36.69 |
| sensitivity {5, 25, 50, 100} um (100 um MULASSIS dose: CONDITIONALLY COMPATIBLE) | alt envelope low (S x (1 - r)) | MULASSIS | 4 | 15.04 | 15.03 |
| sensitivity {5, 25, 50, 100} um (100 um MULASSIS dose: CONDITIONALLY COMPATIBLE) | alt envelope high (S x (1 + r)) | MULASSIS | 4 | 5.981 | 5.825 |
| sensitivity {5, 25, 50, 100} um (100 um MULASSIS dose: CONDITIONALLY COMPATIBLE) | alt ICRU49 I,S variant | MULASSIS | 4 | 2.355 | 2.353 |
| sensitivity {5, 25, 50, 100} um (100 um MULASSIS dose: CONDITIONALLY COMPATIBLE) | alt ICRU49 elemental variant | MULASSIS | 4 | 2.708 | 2.706 |

Before the stopping-power improvement the three windows have a total width of 39.19 Gy; after it 4.35 Gy (89 % narrower), with the stopping-power range between 14.22 and 5.48 Gy. Where the models agree the selection is the same; where MULASSIS selects no tested thickness (limits below 24.595 Gy) the original CSDA selects 50 um for [22.06, 24.595) Gy and the alternative only for [24.543, 24.595) Gy. Examples (`v8_threshold_examples.csv`): at 75 Gy the original CSDA selects 5 um, the alternative and MULASSIS 25 um. These limits are hypothetical; no tolerance criterion is justified for this cell (phase 2), so no optimum thickness is claimed. The analysis is a discrete choice among tested thicknesses, not a continuous optimisation. Figure: `v8_fig08_threshold_selection`.

### 8.2 Retrospective agreement is not independent validation

- The alternative model has no parameter fitted to MULASSIS, but it was **conceived after** the benchmark_v7 and phase-2 results showed which layers and energies failed. The choice of what to replace (the three untabulated layers), of the reference (PSTAR additivity) and the inspection of the 5, 25, 50 and 100 um outcomes all happened with the MULASSIS numbers in view. The four thicknesses are therefore a **retrospective benchmark**, not an unseen validation set, and agreement with them (dose gap <= 4 %) must not be described as a predictive test.
- What the agreement does show: the Bethe fallback was the dominant error, and a PSTAR-based stopping power for those layers reproduces the dose to a few percent without changing transmission.
- What it does not show: that the model generalises to other thicknesses, stack designs, absorbers, spectra or particles; that the residual 0-4 % is not a cancellation of errors (spectrum, path length, Geant4's own stopping parameterisation, Au interface); that MULASSIS itself is correct (it is a second simulation, not a measurement; its material definitions may not use PSTAR); or that the recovered/pasted files are authentic.

**Independent evidence required to establish generalisability** (none was generated or claimed here):
1. Pre-registered predictions of the alternative model for configurations not yet simulated (other coverglass thicknesses, other perovskite thickness or stack order), compared with new MULASSIS runs (not run, per the restrictions).
2. MULASSIS/Geant4 runs that isolate the material definition: PSTAR-listed materials (NIST names or chemical formulas) against the same stack with user-defined materials, to test the elemental-ICRU49 hypothesis directly.
3. A second, independent transport code or database (SRIM/TRIM, FLUKA, PHITS, Geant4 with another EM constructor) and authenticated native MULASSIS exports with the missing macros and screenshots.
4. Measured proton energy-loss or transmission data through thin films of the stack materials, including iodine- and sulfur-bearing compounds (to replace the Xe and Si/Ar proxies).
5. A convergence study of production cuts and step limits for the 0.6 um layers, and a test of angular effects with omnidirectional input.
6. Any extension to other spectra or particles is outside this study.

## 9. Limitations

- The alternative model is an additive PSTAR/ICRU49 approximation; it is not physically exact (no chemical/phase effects: 4-22 % deviations seen in compound tests below 1 MeV; Xe and Si/Ar proxies; 2 % floor assumed).
- CSDA remains straight-ahead, without straggling, scattering or delta/secondary transport; spectra below 0.1 MeV, the mean-energy offset and the 5 um Au dose are unresolved.
- The ESA manual page and the MULASSIS source were not reachable; Geant4 statements rest on v10.1.3 source reading (phase 2). Highland/PDG numbers are from memory (small effect).
- NIEL below 50 keV: model-consistency check only. No degradation relation, tolerance limit or NIEL coefficient was invented.

## 10. Tests and files

Test results: 227 passed, 1 xfailed in 651.84s (0:10:51)

Files under `diagnostics/benchmark_v8/` (plus `tests/test_benchmark_v8.py`):

```
configs/alt_bragg_pstar.yaml
configs/baseline_original.yaml
figures/v8_fig01_stopping_validation.pdf
figures/v8_fig01_stopping_validation.png
figures/v8_fig01_stopping_validation.svg
figures/v8_fig02_stopping_uncertainty_envelope.pdf
figures/v8_fig02_stopping_uncertainty_envelope.png
figures/v8_fig02_stopping_uncertainty_envelope.svg
figures/v8_fig03_spectra_comparison.pdf
figures/v8_fig03_spectra_comparison.png
figures/v8_fig03_spectra_comparison.svg
figures/v8_fig04_perovskite_dose_models.pdf
figures/v8_fig04_perovskite_dose_models.png
figures/v8_fig04_perovskite_dose_models.svg
figures/v8_fig05_layerwise_dose_gap.pdf
figures/v8_fig05_layerwise_dose_gap.png
figures/v8_fig05_layerwise_dose_gap.svg
figures/v8_fig06_au_dose_investigation.pdf
figures/v8_fig06_au_dose_investigation.png
figures/v8_fig06_au_dose_investigation.svg
figures/v8_fig07_low_energy_niel.pdf
figures/v8_fig07_low_energy_niel.png
figures/v8_fig07_low_energy_niel.svg
figures/v8_fig08_threshold_selection.pdf
figures/v8_fig08_threshold_selection.png
figures/v8_fig08_threshold_selection.svg
figures/v8_fig09_ddd_by_energy_range.pdf
figures/v8_fig09_ddd_by_energy_range.png
figures/v8_fig09_ddd_by_energy_range.svg
logs/full_test_suite.exit
logs/full_test_suite.log
logs/v8_01.log
logs/v8_02.log
model/run_model.py
model/stopping_lib.py
model/tables/stopping_Au_icru49_all.csv
model/tables/stopping_FTO_icru49_all.csv
model/tables/stopping_FTO_icru49_IS.csv
model/tables/stopping_FTO_proxy.csv
model/tables/stopping_FTO_proxy_high.csv
model/tables/stopping_FTO_proxy_low.csv
model/tables/stopping_graphene_icru49_all.csv
model/tables/stopping_MoS2_icru49_all.csv
model/tables/stopping_MoS2_icru49_IS.csv
model/tables/stopping_MoS2_proxy.csv
model/tables/stopping_MoS2_proxy_high.csv
model/tables/stopping_MoS2_proxy_low.csv
model/tables/stopping_perovskite_icru49_all.csv
model/tables/stopping_perovskite_icru49_IS.csv
model/tables/stopping_perovskite_proxy.csv
model/tables/stopping_perovskite_proxy_high.csv
model/tables/stopping_perovskite_proxy_low.csv
model/tables/stopping_SiO2_icru49_all.csv
model/zbl_niel.py
README.md
references/icru49_proton_fit_coefficients.csv
references/icru49_proton_fit_coefficients.README.txt
references/pstar_compounds/pstar_Al.csv
references/pstar_compounds/pstar_Al2O3.csv
references/pstar_compounds/pstar_CaF2.csv
references/pstar_compounds/pstar_CsI.csv
references/pstar_compounds/pstar_Kapton.csv
references/pstar_compounds/pstar_LiF.csv
references/pstar_compounds/pstar_NaI.csv
references/pstar_compounds/pstar_Nylon.csv
references/pstar_compounds/pstar_PET.csv
references/pstar_compounds/pstar_PMMA.csv
references/pstar_compounds/pstar_Polyethylene.csv
references/pstar_compounds/pstar_Polystyrene.csv
references/pstar_compounds/pstar_SiO2.csv
references/pstar_compounds/pstar_Water.csv
scripts/v8_00_fetch_references.py
scripts/v8_01_stopping_validation.py
scripts/v8_02_end_to_end.py
scripts/v8_03_au_investigation.py
scripts/v8_04_low_energy_niel.py
scripts/v8_05_threshold_analysis.py
scripts/v8_06_figures.py
scripts/v8_07_manifest.py
scripts/v8_08_build_report.py
tables/preservation_manifest.sha256
tables/stopping_bragg_additivity_tests.csv
tables/stopping_bragg_additivity_tests_above_2MeV.csv
tables/stopping_icru49_zbl_vs_pstar_elements.csv
tables/stopping_iodide_compound_tests.csv
tables/stopping_proxy_tests_iodine_sulfur.csv
tables/stopping_uncertainty_envelope_FTO.csv
tables/stopping_uncertainty_envelope_MoS2.csv
tables/stopping_uncertainty_envelope_perovskite.csv
tables/stopping_variants_perovskite.csv
tables/v8_au_dose_by_entrance_energy.csv
tables/v8_au_dose_investigation.csv
tables/v8_ddd_comparison_by_energy_range.csv
tables/v8_ddd_low_energy_niel_options.csv
tables/v8_fluence_spectral_comparison.csv
tables/v8_layerwise_dose_comparison.csv
tables/v8_niel_numeric_nuclear_stopping_check.csv
tables/v8_niel_zbl_vs_sr_niel_table.csv
tables/v8_niel_zbl_vs_table_band_summary.csv
tables/v8_per_bin_spectra.csv
tables/v8_perovskite_dose_comparison.csv
tables/v8_threshold_brute_force_check.csv
tables/v8_threshold_disagreement_summary.csv
tables/v8_threshold_disagreement_windows.csv
tables/v8_threshold_examples.csv
tables/v8_threshold_intervals_exact.csv
tables/v8_transmission_effect_of_model_change.csv
```

Run order (all `python -I`): `v8_00_fetch_references.py` (network, once), `v8_01_stopping_validation.py`, `v8_02_end_to_end.py`, `v8_03_au_investigation.py`, `v8_04_low_energy_niel.py`, `v8_05_threshold_analysis.py`, `v8_06_figures.py`, `v8_07_manifest.py`, `v8_08_build_report.py`.
