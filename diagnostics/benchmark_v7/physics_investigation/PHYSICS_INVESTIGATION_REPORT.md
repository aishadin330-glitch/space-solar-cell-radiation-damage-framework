# Physical investigation of the CSDA vs MULASSIS discrepancies (phase 2)

All numbers below are read from the tables in `tables/` written by `scripts/p01 ... p07`; no MULASSIS simulation was run, the baseline CSDA model (`src/`) and all v7 results are unchanged, and nothing was calibrated to force agreement. A *what-if* below always means a calculation on a COPY of the configuration with an independent reference input (PSTAR-based stopping power); it measures sensitivity, it does not replace the baseline.

Evidence classes used: **CONFIRMED** (directly established from files, code or exact arithmetic), **QUANTITATIVELY SUPPORTED** (a calculation reproduces the effect in magnitude, but alternatives are not excluded or the reference is not the simulator's own), **PLAUSIBLE** (consistent, magnitude only bounded), **UNRESOLVED**.

## 1. Executive findings

1. **The built-in stopping power of three layers is the dominant reason for the perovskite dose gap.** The perovskite, MoS2 and FTO layers use a Bethe formula without shell/Barkas/Bloch corrections and a sqrt(E) tail below 0.3 MeV; the code's own docstring says it is untrustworthy below ~1 MeV. Against a Bragg-additive NIST PSTAR reference the built-in perovskite stopping power is 0.19 (0.1 MeV), 0.49 (0.3 MeV), 0.80 (0.5 MeV), 1.00 (1 MeV) and 1.07 (3 MeV) of the reference. Swapping only that input in a copy of the model changes the CSDA perovskite dose by +40.1 / +14.7 / +11.3 % (5/25/50 um) and the MULASSIS-minus-CSDA gap falls from +45.5 / +16.4 / +11.5 % to +3.9 / +1.5 / +0.2 %. The same swap in MoS2 and FTO cuts their gaps from +27.2/+27.4 % to +5.0/+3.5 % at 5 um. *Classification: quantitatively supported* (not confirmed: the reference is PSTAR additivity with surrogates, not Geant4's own parameterisation, and Geant4 cannot be rerun here).
2. **Why the gap shrinks with thickness (45.5 -> 16.4 -> 11.5 %):** thicker glass removes the sub-MeV protons where the fallback is worst. The share of the first-order perovskite dose delivered by protons below 1 MeV at the perovskite entrance is 52 % (5 um), 30 % (25 um), 27 % (50 um), 18 % (100 um); the dose-weighted reference/built-in stopping ratio in that range is 1.82, 1.62, 1.55, 1.49. *Quantitatively supported.*
3. **The CSDA dose arithmetic is correct.** An independent re-implementation of the whole stack (own range integral and inversion) reproduces every layer dose to 1.8e-07; a direct RK4 integration of the perovskite energy loss agrees to 6.3e-06; sub-bin sampling changes the dose by <= 2.1e-03 %; units were checked exactly. *Confirmed.*
4. **Effects the CSDA model omits cannot explain the gap.** Nuclear stopping is 0.1-0.3 % of the total; no delta electrons are produced below ~40 MeV because the electron threshold actually in force in the perovskite is 88 keV; hadronic interactions are <= 2e-04 per proton. After the stopping swap a residual of +8.0 / +5.5 / +5.0 % remains when both sides use the MULASSIS entrance spectrum; an oblique-path-length excess (upper bound 4.6-5.3 %, measured indicator +1.8 % at 100 um) can account for part of it. *The residual is unresolved.*
5. **The DDD gap (-20.1, -13.8, -12.8, -8.8 % at 5/25/50/100 um) is almost entirely the 0.01-0.05 MeV region:** it supplies 97, 79, 68, 68 % of the net difference although it holds only 2.6, 0.8, 0.5, 0.2 % of the fluence, and it lies below the 50 keV lower validity limit of the Coulomb NIEL model. Above 0.05 MeV the DDD difference is only -0.9, -3.5, -4.6, -3.1 %. *The numerical attribution is confirmed; the physical cause of the MULASSIS deficit at 0.01-0.05 MeV is unresolved* (a longer path in Au/graphene does not reproduce it).
6. **Configuration:** the printed cuts of EVERY report (including the cut-flagged 100 um dose run) show the same effective electron thresholds in the layer materials (perovskite 88.14 keV): the `region_01` 1 um / 10 nm regions contain no material. The stated reason for the INCOMPATIBLE flag of the 100 um dose run (different `region_01` cuts) therefore did not change what was simulated. The flag is retained here, pending your decision (section 5.3).
7. **Hypothetical-limit analysis (three configuration-matched dose cases):** the three disagreement windows are exact (section 6); with the PSTAR-based what-if they shrink to [96.34380404, 100.0819) Gy (5 um); [37.2986968, 37.85787) Gy (25 um); [24.54324944, 24.59494) Gy (50 um).
8. **Tolerance criterion:** a literature and local-file search found no scientifically justified, material-specific relation between proton fluence, absorbed dose, DDD, defect density and PCE for (ThMA)2(MA)2Pb3I10 or for any transferable related perovskite. The conditional shielding-decision analysis is retained; no threshold is invented (section 7).

## 2. Task 1: stopping power

### 2.1 What the built-in model uses (`tables/stopping_model_inventory.csv`)

| layer | material | areal_mg_cm2 | stopping_source | model |
|---|---|---|---|---|
| coverglass | SiO2 | 22 | NIST PSTAR table | PSTAR total (electronic+nuclear) table, log-log interpolation, sqrt(E) tail below 1 keV |
| Au | Au | 0.1544 | NIST PSTAR table | PSTAR total (electronic+nuclear) table, log-log interpolation, sqrt(E) tail below 1 keV |
| graphene | graphene | 0.005625 | NIST PSTAR table | PSTAR total (electronic+nuclear) table, log-log interpolation, sqrt(E) tail below 1 keV; graphene uses the PSTAR GRAPHITE (1.7 g/cm3) table |
| perovskite | ThMA2MA2Pb3I10 | 0.111 | Bethe formula (built-in) | Bethe (no shell, Barkas, Bloch or density-effect corrections) + Bragg additivity, element I from a fixed table; below 0.3 MeV: S(0.3 MeV)*sqrt(E/0.3 MeV); electronic only (nuclear = 0) |
| MoS2 | MoS2 | 0.01434 | Bethe formula (built-in) | Bethe (no shell, Barkas, Bloch or density-effect corrections) + Bragg additivity, element I from a fixed table; below 0.3 MeV: S(0.3 MeV)*sqrt(E/0.3 MeV); electronic only (nuclear = 0) |
| FTO | FTO | 0.1352 | Bethe formula (built-in) | Bethe (no shell, Barkas, Bloch or density-effect corrections) + Bragg additivity, element I from a fixed table; below 0.3 MeV: S(0.3 MeV)*sqrt(E/0.3 MeV); electronic only (nuclear = 0) |
| substrate_glass | SiO2 | 0.066 | NIST PSTAR table | PSTAR total (electronic+nuclear) table, log-log interpolation, sqrt(E) tail below 1 keV |

Equations and settings (`src/materials.py`): tabulated layers use the NIST PSTAR **total** (electronic + nuclear) mass stopping power, log-log interpolation between the 132 PSTAR energies (0.001-10 000 MeV), sqrt(E) extrapolation below 1 keV; graphene uses PSTAR graphite (1.7 g/cm3). Untabulated layers: Bethe, S = K (Z/A) / beta^2 [ln(2 m_e c^2 beta^2 gamma^2 / I) - beta^2], K = 0.307075 MeV cm2/mol, Bragg additivity over elements with fixed element I-values (perovskite: Z/A = 0.4287, I = 407 eV), no shell, Barkas, Bloch, Mott or density correction, no nuclear term; below E_FLOOR = 0.3 MeV S = S(0.3 MeV) sqrt(E/0.3 MeV). Range tables are integrals of 1/S on a 60 000-point log grid; slab transport inverts the range (exact for CSDA, no straggling). Interpolation of the PSTAR tables is accurate to <= 0.91 % even when half of the nodes are removed (`pstar_table_interpolation_error.csv`), so table interpolation is not a source of the gaps.

### 2.2 Test of the Bethe fallback against PSTAR where PSTAR exists (SiO2, Au, graphite)

| material | energy_MeV | pstar_total | bethe_fallback | fallback_over_pstar_total | nuclear_share_pct |
|---|---|---|---|---|---|
| SiO2 | 0.1 | 533.9 | 228.3 | 0.4276 | 0.1873 |
| SiO2 | 0.3 | 391.9 | 394.4 | 1.006 | 0.1035 |
| SiO2 | 0.5 | 288.8 | 310.4 | 1.075 | 0.103 |
| SiO2 | 1 | 189.8 | 205.4 | 1.082 | 0.05269 |
| SiO2 | 3 | 90.18 | 95.43 | 1.058 | 0.05604 |
| SiO2 | 10 | 36.38 | 37.56 | 1.032 | 0.05498 |
| Au | 0.1 | 109.2 | -21.15 | -0.1937 | 0.2747 |
| Au | 0.3 | 101.2 | -36.54 | -0.361 | 0.1042 |
| Au | 0.5 | 84.07 | 37.24 | 0.443 | 0.119 |
| Au | 1 | 62.97 | 58.61 | 0.9308 | 0.09528 |
| Au | 3 | 37.04 | 40.9 | 1.104 | 0.05545 |
| Au | 10 | 17.99 | 19.38 | 1.077 | 0.05559 |
| graphene | 0.1 | 781.9 | 289.2 | 0.3699 | 0.1535 |
| graphene | 0.3 | 499.7 | 499.8 | 1 | 0.1001 |
| graphene | 0.5 | 364.8 | 373.7 | 1.024 | 0.08223 |
| graphene | 1 | 229.7 | 237.2 | 1.032 | 0.08707 |
| graphene | 3 | 104.9 | 106.1 | 1.012 | 0.09536 |
| graphene | 10 | 40.84 | 40.79 | 0.9988 | 0.04897 |

The fallback overestimates by 2-10 % between 1 and 10 MeV (no shell correction), is correct only by accident near 0.3 MeV for light materials, and fails badly below: at 0.1 MeV it gives 37-43 % of PSTAR for SiO2 and graphite, and for Au it becomes **negative** below 0.4 MeV (the log argument drops below 1). Au, SiO2 and graphene are tabulated in the model, so this is a test of the fallback, not an error of the baseline results for those layers. *Confirmed.*

### 2.3 Reference stopping power for the untabulated layers

Reference = Bragg additivity of NIST PSTAR element tables fetched with `scripts/fetch_pstar_elements.py` (public NIST results pages; H, C-graphite, N, O, Mo, Sn, Pb, Si, Ar, Xe, Au). **PSTAR has no tables for iodine or sulfur**: I (58 % of the perovskite mass) is represented by Xe (Z = 54 vs 53, gas-phase table) and S (2.9 %) by the mean of Si and Ar. H is the PSTAR hydrogen (molecular gas) table and no chemical-bond (phase) corrections are applied. Compound PSTAR tables themselves use Bragg additivity plus corrections; the reference is therefore an approximation of an approximation, and the surrogate uncertainty is of order a few percent above ~0.5 MeV and larger near the stopping maximum. Nuclear stopping is included (0.03-0.3 %).

| energy_MeV | bragg_total | bragg_electronic | bragg_nuclear | builtin_fallback | builtin_over_bragg_total |
|---|---|---|---|---|---|
| 0.05 | 287.7 | 286.8 | 0.8209 | 39.84 | 0.1385 |
| 0.1 | 300 | 299.5 | 0.5108 | 56.27 | 0.1876 |
| 0.2 | 244.4 | 244 | 0.3077 | 79.48 | 0.3253 |
| 0.3 | 200.2 | 200 | 0.2258 | 97.22 | 0.4856 |
| 0.5 | 152.2 | 152 | 0.1497 | 121.6 | 0.7992 |
| 1 | 103.3 | 103.2 | 0.08495 | 103.7 | 1.004 |
| 2 | 68.96 | 68.91 | 0.04746 | 73.45 | 1.065 |
| 3 | 53.51 | 53.48 | 0.0336 | 57.51 | 1.075 |
| 5 | 38.09 | 38.06 | 0.02143 | 40.76 | 1.07 |
| 10 | 23.6 | 23.58 | 0.01166 | 24.88 | 1.054 |
| 30 | 10.59 | 10.58 | 0.004377 | 10.9 | 1.03 |
| 100 | 4.337 | 4.336 | 0.001453 | 4.417 | 1.018 |

MoS2 and FTO behave the same way (built-in/reference 0.28/0.27 at 0.1 MeV, 0.73/0.65 at 0.3 MeV, 1.05/1.03 at 1 MeV, 1.09/1.07 at 2 MeV; `builtin_fallback_vs_bragg_pstar_reference.csv`). Figures: `figures/p01_stopping_tabulated_materials`, `p01_stopping_untabulated_materials`, `p01_stopping_ratio_and_dose_energy` (png/pdf/svg).

### 2.4 Comparison with the Geant4 treatment (details and sources: `references/geant4_mulassis_em_physics_notes.md`)

Read from the Geant4 source at tag v10.1.3 (assumed identical to geant4-10-01-patch-03; the tag was not byte-compared with the MULASSIS build; the 10.1 Physics Reference Manual could not be retrieved, so manual statements are current-release wording cross-checked against the code):
- QBBC registers the default `G4EmStandardPhysics`. Protons: `G4hIonisation` with `G4BraggModel` below 2 MeV and `G4BetheBlochModel` above (density, shell, Barkas, Bloch and Mott terms), smoothed to the Bragg value at 2 MeV with a 1/T-decaying offset.
- In 10.1.3 `G4BraggModel` takes NIST PSTAR tables when the material is a NIST material (by name) or has a listed chemical formula; otherwise elemental ICRU49 fits with Bragg additivity. MULASSIS materials here are user-defined, so the elemental-ICRU49 additivity route is likely, **not confirmed**. That route is the Geant4 analogue of the Bragg-additive reference used above, but its coefficients were not evaluated here.
- No `G4NuclearStopping` in QBBC (only options 3/4/Livermore). Energy-loss fluctuations: `G4IonFluctuations` below 2 MeV, `G4UniversalFluctuation` above; multiple scattering `G4WentzelVIModel` + `G4CoulombScattering`.
- Printed mean ionisation potentials: SiO2 125.7 eV, perovskite 407 eV (the built-in value is 407 eV; this only affects the Bethe regime above 2 MeV, where the built-in model is within ~5-8 % of PSTAR-type values anyway).
**Conclusion for Task 1:** the stopping-power difference is large enough to explain the dose discrepancy: not as a difference between two good models, but because one of them (the built-in fallback) is outside its range of validity over most of the proton energies that matter for a thin layer behind thin glass.

### 2.5 Dose what-if (`tables/perovskite_dose_stopping_power_whatif.csv`)

| thickness_um | mulassis_dose_Gy | mulassis_dose_status | csda_baseline_Gy | csda_reference_stopping_total_Gy | gap_baseline_pct | gap_with_reference_stopping_total_pct | gap_reference_stopping_on_mc_spectrum_total_pct |
|---|---|---|---|---|---|---|---|
| 5 | 100.1 | VALIDATED | 68.78 | 96.34 | 45.52 | 3.88 | 7.994 |
| 25 | 37.86 | VALIDATED | 32.51 | 37.3 | 16.43 | 1.499 | 5.462 |
| 50 | 24.59 | VALIDATED | 22.06 | 24.54 | 11.49 | 0.2106 | 4.993 |
| 100 | 12.83 | INCOMPATIBLE | 12.15 | 12.66 | 5.536 | 1.269 | 4.694 |

`gap_with_reference_stopping_total_pct` = MULASSIS vs CSDA with the reference stopping power in the perovskite (CSDA entrance spectrum); `gap_reference_stopping_on_mc_spectrum_total_pct` = the same layer model applied to the MULASSIS boundary-4 spectrum (isolates the layer physics from the transmitted spectrum). The 100 um row uses the cut-flagged MULASSIS dose and is diagnostic only. Dose by entrance-energy region (`perovskite_dose_by_entrance_energy_region.csv`):

| thickness_um | entrance_energy_lo_MeV | entrance_energy_hi_MeV | fluence_share_pct | share_of_dose_pct_first_order | dose_weighted_Sref_over_Sbuiltin |
|---|---|---|---|---|---|
| 5 | 0.01 | 0.1 | 4.66 | 2.43 | 7.02 |
| 5 | 0.1 | 0.3 | 8.85 | 9.86 | 3.01 |
| 5 | 0.3 | 1 | 24.9 | 39.6 | 1.21 |
| 5 | 1 | 3 | 33 | 36 | 0.952 |
| 5 | 3 | 10 | 18.3 | 10.5 | 0.934 |
| 5 | 10 | 1e+03 | 10.3 | 1.62 | 0.963 |
| 100 | 0.01 | 0.1 | 0.478 | 0.423 | 6.89 |
| 100 | 0.1 | 0.3 | 1.05 | 1.97 | 2.94 |
| 100 | 0.3 | 1 | 6 | 15.7 | 1.16 |
| 100 | 1 | 3 | 24.9 | 42.3 | 0.946 |
| 100 | 3 | 10 | 34 | 31.1 | 0.935 |
| 100 | 10 | 1e+03 | 33.6 | 8.55 | 0.963 |

## 3. Task 2: audit of the absorbed-dose calculation

| Item | Finding | Evidence | Class |
|---|---|---|---|
| Energy loss in the finite layer | exit energy from exact range inversion R(E_out) = R(E_in) - rho x t; RK4 integration of dE/dx over the 0.6 um layer agrees with the library to 6.3e-06 (relative, loss) from 0.1 to 10 MeV | `perovskite_exit_energy_rk4_check.csv` | confirmed |
| Dose conversion and units | dose [Gy] = sum(fluence x E_dep [MeV]) x 1.602177e-13 J/MeV / (areal density [g/cm2] x 1e-3 kg/g); 1 MeV/cm2 in 1 g/cm2 = 1.602e-10 Gy exactly; thin-layer limit dose = S x 1.602e-10 Gy per proton/cm2 | `dose_unit_checks.csv` | confirmed |
| Layer mass / areal density | perovskite 1.85 g/cm3 x 0.6 um = 1.11e-4 g/cm2 (0.111 mg/cm2), identical to the MULASSIS report areal density | `dose_unit_checks.csv`, `mulassis_dose_summary.csv` | confirmed |
| Spectrum integration / sampling | 6400 sub-points per decade with flat fluence in a bin; changing to 800 or 51 200 per decade changes the perovskite dose by <= 2.1e-03 % | `dose_numerical_convergence.csv` | confirmed |
| Independent implementation | own range integral (400 001-point grid) and inversion, whole 7-layer stack, all four thicknesses: max relative difference 1.8e-07 in every layer | `dose_independent_reimplementation.csv` | confirmed |
| Stopped protons | E_out = 0 deposits the full energy locally. Fraction of the entrance fluence that stops in the perovskite: 0.00, 0.00, 0.00, 0.00 % (built-in) vs 0.09, 0.04, 0.00, 0.02 % (reference); their share of the layer dose 0.0, 0.0, 0.0, 0.0 % vs 0.1, 0.1, 0.0, 0.0 % (5/25/50/100 um); highest stopping energy 0.000 vs 0.011 MeV. Stopping inside the layer is negligible in both models (<= 0.1 % of the dose, only protons below ~11 keV), so the layer dose is the energy lost by transmitted protons, dE ~ S x areal density, and its error is the error of S | `dose_stopped_protons_and_nuclear_share.csv` | confirmed (arithmetic) |
| Electronic vs nuclear | built-in: nuclear = 0 by construction for the perovskite; PSTAR-based reference: electronic-only changes the layer dose by 0.19 % at most (nuclear stopping 0.03-0.3 %). QBBC has no nuclear stopping, so MULASSIS also has none | `perovskite_dose_stopping_power_whatif.csv`; Geant4 notes | confirmed |
| Secondary delta electrons | the e- threshold in force in the perovskite is 88.14 keV (section 5.3): delta rays need a proton above ~40 MeV, so below that every collision loss is deposited locally in MULASSIS as in the CSDA model. Dose-weighted fraction of the loss carried by deltas above that threshold: <= 0.08 %. (Had the intended 1 um cuts been in force, an upper bound for escape would be 0.4-2.5 %, and would lower, not raise, the MULASSIS dose.) | `omitted_effects_order_of_magnitude_bounds.csv`, effective-cut table | confirmed (cuts) / bound (fraction) |
| Hadronic secondaries | interaction probability <= 2.2e-04 per proton (glass areal density / lambda_I >= 100 g/cm2; Geant4 report lambda: SiO2 43.6 cm) | same table | quantitatively supported (negligible) |
| Angular scattering / path length | CSDA assumes straight-ahead normal incidence. Highland multiple scattering (energy at the perovskite entrance, i.e. an upper bound, clipped at 0.5 rad; not validated at these energies) gives a dose-weighted path excess of 4.6-5.3 %. Measured indicator: 100 um omnidirectional vs planar MULASSIS spectra change the forward fluence by +0.48 % and the reference-stopping perovskite dose by +1.8 % (different 100 um runs, cut family flagged, indicator only) | `omni_vs_planar_100um_indicator.csv` | plausible, small |

### 3.1 Layer-wise test (configuration-matched runs)

| thickness_um | layer | layer_stopping_source | mc_dose_Gy | csda_baseline_Gy | gap_baseline_pct | gap_reference_stopping_pct |
|---|---|---|---|---|---|---|
| 5 | coverglass | NIST PSTAR table | 254.1 | 250.8 | 1.331 | 1.331 |
| 5 | Au | NIST PSTAR table | 57.42 | 53.21 | 7.912 | 7.912 |
| 5 | graphene | NIST PSTAR table | 228.1 | 228.4 | -0.1614 | -0.1614 |
| 5 | perovskite | Bethe formula (built-in) | 100.1 | 68.78 | 45.52 | 3.88 |
| 5 | MoS2 | Bethe formula (built-in) | 120.4 | 94.62 | 27.24 | 4.976 |
| 5 | FTO | Bethe formula (built-in) | 105.2 | 82.62 | 27.39 | 3.539 |
| 5 | substrate_glass | NIST PSTAR table | 173 | 176.5 | -2.005 | 5.314 |
| 25 | coverglass | NIST PSTAR table | 134.9 | 132.9 | 1.475 | 1.475 |
| 25 | Au | NIST PSTAR table | 22.51 | 22.6 | -0.4175 | -0.4175 |
| 25 | graphene | NIST PSTAR table | 81.25 | 82.12 | -1.056 | -1.056 |
| 25 | perovskite | Bethe formula (built-in) | 37.86 | 32.51 | 16.43 | 1.499 |
| 25 | MoS2 | Bethe formula (built-in) | 45.82 | 42.2 | 8.578 | 2.46 |
| 25 | FTO | Bethe formula (built-in) | 40.64 | 37.63 | 8.001 | 0.1819 |
| 25 | substrate_glass | NIST PSTAR table | 65.81 | 66.98 | -1.74 | 1.674 |
| 50 | coverglass | NIST PSTAR table | 93.9 | 92.6 | 1.406 | 1.406 |
| 50 | Au | NIST PSTAR table | 14.84 | 15.2 | -2.392 | -2.392 |
| 50 | graphene | NIST PSTAR table | 51.84 | 53.02 | -2.219 | -2.219 |
| 50 | perovskite | Bethe formula (built-in) | 24.59 | 22.06 | 11.49 | 0.2106 |
| 50 | MoS2 | Bethe formula (built-in) | 29.83 | 28.36 | 5.203 | 1.35 |
| 50 | FTO | Bethe formula (built-in) | 26.56 | 25.37 | 4.694 | -1.115 |
| 50 | substrate_glass | NIST PSTAR table | 42.87 | 43.78 | -2.079 | 0.3929 |

Tabulated layers (coverglass, graphene, substrate glass) agree with MULASSIS to within -3 ... +1.5 % with the unchanged model; the three untabulated layers carry the large gaps and lose them when only their stopping power is replaced. Au is tabulated yet differs by +7.9 % at 5 um (and -0.4 / -2.4 % at 25/50 um): that is not explained by anything computed here (delta-electron exchange is excluded by the 88-350 keV thresholds; a Geant4-vs-PSTAR difference for Au near the stopping maximum or interface effects remain possible) and is left *unresolved*. Figure: `figures/p02_layerwise_dose_gap_baseline_vs_reference`, `p02_perovskite_dose_gap_vs_stopping_model`.

### 3.2 Why 45.5 -> 16.4 -> 11.5 %

Because the dose of a 0.111 mg/cm2 layer is, to first order, the fluence-weighted stopping power at the entrance (dose ~ sum phi x S(E_in)), the gap at each thickness is the dose-weighted error of the built-in S over the entrance spectrum. At 5 um glass the cut-off is ~0.45 MeV and 52 % of the dose comes from protons below 1 MeV, where the built-in S is 20-85 % too low; at 100 um only 18 % does. The reference-stopping calculation reproduces the whole trend with a residual of +3.9 / +1.5 / +0.2 %. This is evidence for the stopping-power mechanism, but it does not prove uniqueness: other energy-dependent effects (straggling and scattering near the cut-off, path length) also grow with decreasing glass thickness and are included in the 4-8 % residual.

## 4. Task 3: displacement damage dose

**Definition and scope.** DDD here = sum over energy bins of (forward-planar fluence per bin, 0-90 deg at the perovskite entrance) x SR-NIEL(bin centre), with the existing perovskite SR-NIEL tables (baseline `total_srim`). It is a *forward planar NIEL-weighted spectrum estimate*. It is not a complete angle-dependent displacement-damage calculation: damage accrues along the track, so oblique crossings contribute 1/cos(theta) times more; backward crossings (0.003-0.01 % of the fluence) and the energy dependence of NIEL along the path inside the 0.6 um layer are not included; the NIEL tables are Coulomb(+hadronic C, N, S) tables with the stated Ed sets, valid above 50 keV only; no degradation relation is applied.

| thickness_um | ddd_csda_MeV_g | ddd_mulassis_MeV_g | delta_pct | fluence_delta_pct | ddd_share_below_0p05MeV_csda_pct | energy_below_which_half_of_csda_ddd_MeV | energy_below_which_half_of_csda_fluence_MeV |
|---|---|---|---|---|---|---|---|
| 5 | 3.857e+08 | 3.082e+08 | -20.1 | -1.934 | 25.84 | 0.2166 | 1.516 |
| 25 | 1.12e+08 | 9.655e+07 | -13.76 | -1.684 | 14.78 | 0.6063 | 2.772 |
| 50 | 6.855e+07 | 5.978e+07 | -12.8 | -2.064 | 12.1 | 0.7679 | 3.592 |
| 100 | 3.061e+07 | 2.791e+07 | -8.824 | -1.72 | 8.342 | 1.312 | 5.27 |

The half-DDD energy is a factor 4-7 below the half-fluence energy: DDD is concentrated at low energy, not where most protons are. The per-bin numbers reproduce `ddd_summary.csv` of the v7 validation exactly (asserted in the script).

### 4.1 Contribution by energy region (baseline NIEL)

| thickness_um | energy_lo_MeV | energy_hi_MeV | fluence_share_csda_pct | ddd_share_csda_pct | fluence_delta_pct | ddd_region_delta_pct | share_of_net_ddd_difference_pct | mc_stat_error_of_region_ddd_pct_of_csda_ddd |
|---|---|---|---|---|---|---|---|---|
| 5 | 0.01 | 0.05 | 2.59 | 25.8 | -71.9 | -75.2 | 96.6 | 0.0929 |
| 5 | 0.05 | 0.1 | 2.06 | 10.4 | -12.8 | -13.9 | 7.21 | 0.081 |
| 5 | 0.1 | 0.3 | 8.85 | 21.8 | 4.88 | 4.55 | -4.94 | 0.0926 |
| 5 | 0.3 | 1 | 24.9 | 25.3 | -0.508 | -0.437 | 0.549 | 0.0629 |
| 5 | 1 | 3 | 33 | 13.3 | -0.676 | -0.896 | 0.594 | 0.0288 |
| 5 | 3 | 10 | 18.3 | 2.94 | 0.172 | 0.0449 | -0.00656 | 0.00849 |
| 5 | 10 | 1e+03 | 10.3 | 0.374 | 0.795 | 1.03 | -0.0192 | 0.00168 |
| 25 | 0.01 | 0.05 | 0.755 | 14.8 | -69.3 | -73.2 | 78.6 | 0.135 |
| 25 | 0.05 | 0.1 | 0.725 | 7.21 | -15.5 | -17 | 8.88 | 0.122 |
| 25 | 0.1 | 0.3 | 3.08 | 15 | -5.54 | -5.11 | 5.57 | 0.137 |
| 25 | 0.3 | 1 | 12.9 | 24.7 | -1.08 | -1.51 | 2.71 | 0.112 |
| 25 | 1 | 3 | 37.1 | 28.5 | -2.06 | -1.97 | 4.08 | 0.0762 |
| 25 | 3 | 10 | 27.6 | 8.62 | -0.0777 | -0.215 | 0.135 | 0.0268 |
| 25 | 10 | 1e+03 | 17.8 | 1.27 | 0.272 | -0.144 | 0.0133 | 0.00568 |
| 50 | 0.01 | 0.05 | 0.501 | 12.1 | -68.8 | -72.3 | 68.4 | 0.159 |
| 50 | 0.05 | 0.1 | 0.484 | 5.93 | -17.4 | -18.4 | 8.51 | 0.141 |
| 50 | 0.1 | 0.3 | 2.36 | 13.8 | -5.11 | -4.85 | 5.24 | 0.166 |
| 50 | 0.3 | 1 | 10.8 | 25.2 | -4.92 | -5.03 | 9.91 | 0.141 |
| 50 | 1 | 3 | 31.3 | 29.1 | -2.92 | -3.26 | 7.41 | 0.0971 |
| 50 | 3 | 10 | 31.2 | 11.8 | -0.63 | -0.616 | 0.569 | 0.0399 |
| 50 | 10 | 1e+03 | 23.4 | 2.03 | 0.546 | 0.0241 | -0.00383 | 0.00917 |
| 100 | 0.01 | 0.05 | 0.227 | 8.34 | -66.7 | -71.4 | 67.5 | 0.197 |
| 100 | 0.05 | 0.1 | 0.221 | 4.11 | -16 | -17.9 | 8.35 | 0.175 |
| 100 | 0.1 | 0.3 | 1.08 | 9.66 | 2.3 | 3.31 | -3.62 | 0.217 |
| 100 | 0.3 | 1 | 5.98 | 20.6 | -5.42 | -4.42 | 10.3 | 0.191 |
| 100 | 1 | 3 | 24.9 | 33.7 | -3 | -3.71 | 14.1 | 0.152 |
| 100 | 3 | 10 | 34 | 19.2 | -1.2 | -1.4 | 3.05 | 0.075 |
| 100 | 10 | 1e+03 | 33.6 | 4.38 | -0.237 | -0.382 | 0.189 | 0.02 |

- The 0.01-0.05 MeV region carries 26, 15, 12, 8 % of the CSDA DDD (5/25/50/100 um) but 2.6, 0.8, 0.5, 0.2 % of the fluence; there MULASSIS has -72, -69, -69, -67 % of the CSDA fluence (statistical error of the region <= 0.20 % of the DDD) and supplies 97, 79, 68, 68 % of the net DDD difference. *Confirmed.*
- Excluding the region below 0.05 MeV the DDD difference is -0.9, -3.5, -4.6, -3.1 % (vs -20.1, -13.8, -12.8, -8.8 % in total); the residual is spread over 0.05-3 MeV with MULASSIS deficits at 0.3-3 MeV for 25-100 um and a MULASSIS surplus at 0.1-0.3 MeV for 5 and 100 um.
- NIEL scenario sensitivity (`ddd_niel_scenario_sensitivity.csv`): the MULASSIS-vs-CSDA DDD difference changes by <= 0.29 percentage points between the four SR-NIEL scenarios (SRIM/AIMD x Coulomb/total); the DDD level changes by ~13 % (AIMD vs SRIM), the *relative* difference does not. A power-law tilt of NIEL (E^-a, a = 0...2, `ddd_niel_tilt_what_if.csv`) moves the 5 um difference between -1.9 and -73.3 %: the gap is a property of the spectrum difference at low energy, amplified by a steeply falling NIEL.
- **Why DDD and dose differ in sign.** DDD uses only the transmitted spectrum (CSDA has more low-energy protons: negative MULASSIS-minus-CSDA), whereas the layer dose also depends on the layer's own stopping model (built-in too low: positive). They are different mechanisms, and the dose gap would remain with identical spectra (section 2.5).
- **Why -20.1 -> -8.8 %.** Thicker glass moves the whole spectrum up in energy: the 0.01-0.05 MeV share of the DDD falls from 26 % to 8 % (CSDA), so the dominant region matters less.

### 4.2 Can the 0.01-0.05 MeV deficit be a longer effective path in the thin layers? (`p04_low_energy_tail_diagnostic.py`)

What-if on a copy of the config: multiplying the thickness of Au (or Au+graphene) by a path factor up to 3 leaves the CSDA fluence in 0.01-0.05 MeV unchanged (MULASSIS/CSDA - 1 stays at -67 to -72 %), because that part of the CSDA spectrum is the flat exit-energy density of protons just above the cut-off. Only a 2-3x longer path in the *coverglass* moves it, and not systematically (5 um: -6.6 % at x3, 50 um: -3.4 % at x2). The Highland estimate for 0.05-0.1 MeV protons crossing the Au layer is a path excess of 1.1-1.4 (`au_layer_highland_estimate.csv`). Straggling is a few keV. **No computed mechanism produces a -70 % deficit; the cause (MULASSIS-side low-energy treatment, tracking limits, or a sampling/binning feature of the boundary-4 score) is unresolved.** This region is also below the validity of the NIEL table, so it should not drive conclusions about displacement damage until resolved.

| path_factor_applied_to | factor | 5 | 25 | 50 |
|---|---|---|---|---|
| Au | 1.0 | -71.9 | -69.3 | -67.4 |
| Au | 1.1 | -71.8 | -69.3 | -69.5 |
| Au | 1.2 | -71.6 | -69.3 | -67.5 |
| Au | 1.4 | -71.7 | -70.3 | -69.5 |
| Au | 1.5 | -71.5 | -69.4 | -69.5 |
| Au | 2.0 | -71.2 | -70.3 | -69.5 |
| Au | 3.0 | -70.5 | -70.4 | -71.4 |
| coverglass | 1.0 | -71.9 | -69.3 | -67.4 |
| coverglass | 1.1 | -65.8 | -61.5 | -69.3 |
| coverglass | 1.2 | -64.5 | -59.3 | -58.3 |
| coverglass | 1.4 | -60.5 | -50.5 | -48.6 |
| coverglass | 1.5 | -57.3 | -47.0 | -41.0 |
| coverglass | 2.0 | -42.1 | -36.1 | -3.4 |
| coverglass | 3.0 | -6.6 | 15.9 | 70.8 |
| stack_behind_glass (Au+graphene) | 1.0 | -71.9 | -69.3 | -67.4 |
| stack_behind_glass (Au+graphene) | 1.1 | -71.8 | -69.3 | -69.5 |
| stack_behind_glass (Au+graphene) | 1.2 | -71.6 | -69.3 | -69.5 |
| stack_behind_glass (Au+graphene) | 1.4 | -71.4 | -69.3 | -67.5 |
| stack_behind_glass (Au+graphene) | 1.5 | -71.3 | -69.4 | -67.5 |
| stack_behind_glass (Au+graphene) | 2.0 | -70.6 | -69.4 | -69.5 |
| stack_behind_glass (Au+graphene) | 3.0 | -69.5 | -71.4 | -71.4 |

Figures: `figures/p03_ddd_energy_contributions`, `p03_ddd_regional_contributions`, `p03_niel_curves`, `p04_low_energy_tail_path_factor_whatif`.

## 5. Task 4: configuration documentation

### 5.1 Boundary numbering

**Convention used in this project (documented, no change to any result):** fluence boundary k of the MULASSIS `/analysis/fluence/add k` command is the interface between layer k-1 and layer k (k = 1 the front surface of Layer 1, k = N+1 the rear surface of Layer N), counting layers from 1 in the order of the stack. With the macro layer order (1 coverglass, 2 Au, 3 graphene, 4 perovskite, 5 MoS2, 6 FTO, 7 substrate glass) **Boundary 4 is the interface between Layer 3 (graphene) and Layer 4 (perovskite), i.e. the perovskite entrance**, and boundary 1 is the incident surface. The coverglass is subdivided into 8 sublayers in the 25 um macro; boundaries count layers, not sublayers.

Source status: the ESA manual page you cited (https://space-env.esa.int/Manuals/Mulassis/ml-v02-00/Analysis.html) could not be fetched from this environment (connection refused); the statement above is consistent with search-engine summaries of the Analysis and Commands pages ("selecting layer one performs the fluence analysis at the incident surface"; last layer + 1 = rear surface), but one summary of the Commands page ("layer ... immediately after which") reads differently, so the exact manual wording must be read and quoted by you. **Version difference:** the manual cited is ml-v02-00; the simulations report `MULASSIS tag ml-v01-26` / `geant4-10-01-patch-03`. No statement on changes of the boundary convention between the two was found. **Data-based support that does not rely on the manual:** the boundary-4 forward fluence agrees with the CSDA fluence at the perovskite entrance to -1.7 ... -2.1 % at all four thicknesses and the cut-offs agree (v7 report, section 4); a boundary inside the glass or after the perovskite would give a very different fluence. *Classification: the convention is quantitatively supported by the data and consistent with second-hand manual summaries; the manual text itself is not verified here.*

### 5.2 Original 5 um planar macro

| check | expected | found | status | note |
|---|---|---|---|---|
| macro file present | t005_planar_macro.txt or t005_planar_macro.txt.txt | absent | NOT_VERIFIED_MACRO_ABSENT | beam direction (macro /gps/direction), planar fluence type and boundaries stay inferred (C13) until the macro is restored; the 15:44:51 report, MLO blocks and boundary-1 data are unaffected |

The macro has not been restored (`native_exports/t05/` holds the report, the MLO, the dose files and the dose macro, no planar macro). `scripts/p06_verify_5um_planar_macro.py` is ready: once you place the file as `t005_planar_macro.txt` (or `.txt.txt`) it verifies beam direction (`/gps/direction`), layers, PLANAR type, boundaries 1 and 4, grid, scenario, histories and cuts against the 15:44:51 report. Until then the beam direction of that run stays inferred (check C13 of the v7 validation, PROVISIONAL).

### 5.3 Effective production cuts (new finding, `effective_production_cuts_by_report.csv`)

| source | report_created | applied_default_cuts | default_region_electron_cut | perovskite_e_minus_threshold | SiO2_e_minus_threshold | region_01_electron_cut_printed | region_01_lists_a_material |
|---|---|---|---|---|---|---|---|
| diagnostics\benchmark_v7\native_exports\t025\t025_dose_mlr.txt.txt | 15:34:44 | 10 nm | 100 um | 88.1421 keV | 120.07 keV | 1 um | False |
| diagnostics\benchmark_v7\native_exports\t025\t025_planar_mlr.txt.txt | 15:31:40 | 10 nm | 100 um | 88.1421 keV | 120.07 keV | 1 um | False |
| diagnostics\benchmark_v7\native_exports\t05\t005_dose_mlr.txt.txt | 15:48:49 | 10 nm | 100 um | 88.1421 keV | 120.07 keV | 1 um | False |
| diagnostics\benchmark_v7\native_exports\t05\t005_planar_mlr.txt.txt | 15:44:51 | 10 nm | 100 um | 88.1421 keV | 120.07 keV | 1 um | False |
| diagnostics\benchmark_v7\native_exports\t050\t050_dose_mlr.txt | 15:23:31 | 10 nm | 100 um | 88.1421 keV | 120.07 keV | 1 um | False |
| diagnostics\benchmark_v7\native_exports\t050\t050_planar_mlr.txt.txt | 15:09:48 | 10 nm | 100 um | 88.1421 keV | 120.07 keV | 1 um | False |
| pasted_100um_mulassis_text.txt report #1 | 10:41:57 | 10 nm | 100 um | 88.1421 keV | 120.07 keV | nan | False |
| pasted_100um_mulassis_text.txt report #2 | 10:47:33 | 10 nm | 100 um | 88.1421 keV | 120.07 keV | 1 um | False |
| pasted_100um_mulassis_text.txt report #3 | 10:57:37 | 10 nm | 100 um | 88.1421 keV | 120.07 keV | 10 nm | False |
| pasted_100um_mulassis_text.txt report #4 | 11:02:18 | 10 Ang | 100 um | 88.1421 keV | 120.07 keV | 10 Ang | False |
| pasted_100um_mulassis_text.txt report #5 | 11:02:18 | 10 Ang | 100 um | 88.1421 keV | 120.07 keV | 10 Ang | False |
| pasted_100um_mulassis_text.txt report #6 | 11:11:24 | 10 nm | 100 um | 88.1421 keV | 120.07 keV | 10 nm | False |

In every available report (all thicknesses, planar and dose, and the pasted 100 um reports) the seven layer materials appear under `DefaultRegionForTheWorld` (100 um range cuts: e- thresholds 88.1 keV perovskite, 120 keV SiO2, 350 keV Au) and the `region_01` and `layer region_01 N` regions print an empty "Cuts in Energy" list: the macro lines `/phys/region/add layer region_01 N` created regions literally named "layer region_01 N" that hold no material, so the intended 1 um / 10 nm cuts never applied. Consequences: (i) all runs used identical effective thresholds, so the earlier INCOMPATIBLE flag for the 100 um dose run, which rested on its printed `region_01` value (10 nm vs 1 um), did not correspond to a difference in the physics applied to the layers; (ii) for the cut-flagged run the other configuration items (histories, geometry, QBBC, fluence) are as for the other runs according to the v7 checks; (iii) delta-electron production below ~40 MeV is suppressed in all runs, which is a modelling choice the thesis must state. *Classification: confirmed as a property of the printed reports (also found independently by the Geant4 research agent); whether the report block reflects the final state of the run is not confirmable without the MULASSIS source.* **I have not changed the INCOMPATIBLE classification** (your instruction); I recommend you decide whether the 100 um dose run should be re-labelled, because that would make the three-case analysis a four-case analysis. Not launching any simulation, as instructed.

## 6. Task 5: audit of the hypothetical selection analysis

Candidate set: the three configuration-matched dose cases (5, 25, 50 um). Rule: thickness t passes a hypothetical limit L (Gy per year, perovskite dose) iff dose(t) <= L (inclusive); the selected thickness is the thinnest passing one. Endpoints are exact (`limit_from_exact`/`limit_to_exact` are exact rationals of the dose values); every endpoint was probed one floating-point step below, at and above (`threshold_selection_brute_force_check.csv`: 27/27 consistent). Each interval is **[from, to)**: inclusive lower, exclusive upper.

| method | limit_from_Gy_inclusive | limit_to_Gy_exclusive | outcome |
|---|---|---|---|
| CSDA (built-in) | 0 | 22.05996388 | no configuration-matched candidate passes |
| CSDA (built-in) | 22.05996388 | 32.51436343 | 50 um is the thinnest passing candidate |
| CSDA (built-in) | 32.51436343 | 68.77501123 | 25 um is the thinnest passing candidate |
| CSDA (built-in) | 68.77501123 | inf | 5 um is the thinnest passing candidate |
| MULASSIS (configuration-matched) | 0 | 24.59494 | no configuration-matched candidate passes |
| MULASSIS (configuration-matched) | 24.59494 | 37.85787 | 50 um is the thinnest passing candidate |
| MULASSIS (configuration-matched) | 37.85787 | 100.0819 | 25 um is the thinnest passing candidate |
| MULASSIS (configuration-matched) | 100.0819 | inf | 5 um is the thinnest passing candidate |
| CSDA with PSTAR-based reference stopping in the perovskite (what-if) | 0 | 24.54324944 | no configuration-matched candidate passes |
| CSDA with PSTAR-based reference stopping in the perovskite (what-if) | 24.54324944 | 37.2986968 | 50 um is the thinnest passing candidate |
| CSDA with PSTAR-based reference stopping in the perovskite (what-if) | 37.2986968 | 96.34380404 | 25 um is the thinnest passing candidate |
| CSDA with PSTAR-based reference stopping in the perovskite (what-if) | 96.34380404 | inf | 5 um is the thinnest passing candidate |

Windows where CSDA (built-in) and MULASSIS select different thicknesses (always CSDA equal or thinner; MULASSIS statistical error of the endpoints in the last column is negligible against the window width):

| window | csda_selects_um | mulassis_selects_um | width_Gy | width_pct_of_csda_dose | mc_dose_stat_error_Gy | note |
|---|---|---|---|---|---|---|
| [68.77501123, 100.0819) Gy | 5 | 25 | 31.30688877 | 45.52073232 | 0.1320519 |  |
| [32.51436343, 37.85787) Gy | 25 | 50 | 5.343506575 | 16.43429553 | 0.07809316 |  |
| [22.05996388, 24.59494) Gy | 50 | none passes | 2.534976121 | 11.49129769 | 0.06126591 | MULASSIS: no configuration-matched candidate passes |

For limits below 24.59494 Gy **no validated (configuration-matched) MULASSIS candidate passes**; this says nothing about the 100 um case, whose MULASSIS dose is cut-flagged and is not used. CSDA alone would select 100 um for [12.152, 22.060) Gy (`threshold_csda_only_100um_line.csv`), with no MULASSIS counterpart. Sensitivity to the stopping-power finding (what-if, CSDA with the PSTAR-based perovskite stopping): the windows shrink to [96.34380404, 100.0819) Gy (5 um, 3.88 %); [37.2986968, 37.85787) Gy (25 um, 1.50 %); [24.54324944, 24.59494) Gy (50 um, 0.21 %). Examples (`threshold_examples.csv`): at 75 Gy CSDA selects 5 um and MULASSIS 25 um; at 100 Gy CSDA 5 um, MULASSIS 25 um, the reference what-if 5 um. These limits are hypothetical; none is a material tolerance. The analysis is a discrete selection among three tested thicknesses, not a continuous optimisation.

## 7. Task 6: radiation-tolerance criterion

Full review: `references/radiation_tolerance_literature_review.md`; evidence table with an EXPERIMENT/SIMULATION tag and a verification level per row: `references/tolerance_evidence_table.csv` (produced by a delegated literature search; its rows marked UNVERIFIED are search-summary level and must not be quoted; I re-read none of the paywalled sources).

- **No measured relation exists for (ThMA)2(MA)2Pb3I10.** The only study of this stack (Kareem & Thaban) is a SCAPS/SRIM/MULASSIS/SR-NIEL *simulation*; its defect input N_T = fluence x vacancies/ion / thickness has no measured yield or recovery fraction.
- **Related 3D perovskites (experiments):** single-energy, normal-incidence proton beams give survivability statements (no clear change up to ~1e13 cm-2 at 0.1-3 MeV and 1e11 at 7 MeV, clear losses at 1e13-1e14 for sub-MeV protons, severe damage at ~4e14 at 1 MeV). They differ by architecture, energy and healing, so they are not tolerance limits for this cell.
- **Equal damage metrics give unequal results** (equal NIEL: different PCE; equal SRIM displacement damage: PCE ~0.15 vs ~0), so a single PCE(DDD) curve cannot be assembled. No PCE-vs-dose (Gy) proton data exist for the cell; only a PEA2PbBr4 single-crystal photoconductor study under X-rays (no PCE).
- **Numerical relations** (linear N = N0 + k x fluence with free k; SRIM+SCAPS) are assumptions; the project's own SCAPS study shows break-even yield multipliers spanning 0.37-2620.
- **Silicon/GaAs limits are not transferred.** The GaAs-scale degradation placeholder is not used.
**Decision:** no material-specific tolerance criterion is justified; the conditional shielding-decision analysis (section 6, and the SCAPS "passes if the yield multiplier is below m*" form) is retained and no threshold is invented. A defensible criterion needs irradiation of the actual stack with measured J-V and defect spectroscopy, or the SI tables of the reference paper.

## 8. Evidence classification of each investigated mechanism

| mechanism / statement | classification | basis |
|---|---|---|
| Bethe fallback (perovskite, MoS2, FTO) is outside its validity below ~1 MeV | CONFIRMED | code inspection; fallback vs PSTAR for SiO2/Au/graphite; vs Bragg reference; code docstring |
| Stopping-power fallback is the dominant cause of the perovskite dose gap | QUANTITATIVELY SUPPORTED | reference swap: gap +45.5/+16.4/+11.5 -> +3.9/+1.5/+0.2 %; same in MoS2 and FTO; reference uses surrogates, not Geant4's own parameterisation |
| Thickness trend of the dose gap follows the sub-MeV share of the dose | QUANTITATIVELY SUPPORTED | entrance-energy decomposition; trend reproduced by the swap |
| CSDA numerical / unit / range-inversion errors | CONFIRMED NOT A CAUSE | independent re-implementation 1.8e-07; RK4; convergence; units |
| Nuclear stopping | CONFIRMED NEGLIGIBLE | PSTAR nuclear share 0.03-0.3 %; QBBC in 10.1.3 has none |
| Delta-electron production/escape | CONFIRMED ABSENT below ~40 MeV | 88 keV electron threshold in force (printed in every report); bound <= 0.08 % |
| Hadronic secondaries | QUANTITATIVELY SUPPORTED NEGLIGIBLE | <= 2e-04 per proton |
| Oblique path length / angular scattering | PLAUSIBLE (small) | Highland upper bound 4.6-5.3 %; omni/planar indicator +1.8 % (100 um only) |
| Residual dose gap after the stopping swap (4-8 % on the MULASSIS spectrum) | UNRESOLVED | candidates: path length, Geant4's own elemental ICRU49 additivity vs the surrogate-based reference, Au/interface effects |
| Au-layer dose gap at 5 um (tabulated layer) | UNRESOLVED | +7.9 % at 5 um, -0.4 / -2.4 % at 25/50 um |
| DDD gap is dominated by 0.01-0.05 MeV | CONFIRMED | 97, 79, 68, 68 % of the net difference; NIEL table invalid there |
| Physical cause of the MULASSIS deficit at 0.01-0.05 MeV | UNRESOLVED | Au/graphene path factors and straggling do not reproduce it (p04) |
| Boundary 4 = interface Layers 3/4 | QUANTITATIVELY SUPPORTED | data agree with CSDA perovskite-entrance fluence; manual text not retrievable here |
| Cuts in force identical in all runs (region_01 empty) | CONFIRMED (printed reports) | effective_production_cuts_by_report.csv |
| Threshold intervals and endpoints | CONFIRMED | exact rationals + brute-force probes |
| Material-specific tolerance criterion | NOT AVAILABLE | literature review |

## 9. Limitations and open items

- The PSTAR-based reference substitutes Xe for iodine and Si/Ar for sulfur and ignores phase/chemical effects; it is not Geant4's parameterisation. A MULASSIS run with a material whose stopping power is known (for example a PSTAR-listed compound or a thin pure-Au/graphite/Mo/Sn layer) would test the explanation directly, but no new simulation was run.
- The Geant4 facts are read from the v10.1.3 source and later-release manual text; the 10.1 manual and the MULASSIS source were not available; the ESA manual page was not reachable.
- Highland and delta-escape numbers are order-of-magnitude bounds. Radiation lengths (SiO2 27.05, Au 6.46, C 42.70 g/cm2) are quoted from the PDG tables from memory (a 2 % error is irrelevant here).
- The 5 um planar macro, native 100 um files and independent authentication of the recovered files remain outstanding (unchanged from the v7 report).
- No threshold, tolerance limit, NIEL coefficient or degradation relation was created.

## 10. Files

Everything is in `diagnostics/benchmark_v7/physics_investigation/`; the v7 validation results, native files, backups and `src/` were not modified.

```
figures/p01_stopping_ratio_and_dose_energy.pdf
figures/p01_stopping_ratio_and_dose_energy.png
figures/p01_stopping_ratio_and_dose_energy.svg
figures/p01_stopping_tabulated_materials.pdf
figures/p01_stopping_tabulated_materials.png
figures/p01_stopping_tabulated_materials.svg
figures/p01_stopping_untabulated_materials.pdf
figures/p01_stopping_untabulated_materials.png
figures/p01_stopping_untabulated_materials.svg
figures/p02_layerwise_dose_gap_baseline_vs_reference.pdf
figures/p02_layerwise_dose_gap_baseline_vs_reference.png
figures/p02_layerwise_dose_gap_baseline_vs_reference.svg
figures/p02_perovskite_dose_gap_vs_stopping_model.pdf
figures/p02_perovskite_dose_gap_vs_stopping_model.png
figures/p02_perovskite_dose_gap_vs_stopping_model.svg
figures/p03_ddd_energy_contributions.pdf
figures/p03_ddd_energy_contributions.png
figures/p03_ddd_energy_contributions.svg
figures/p03_ddd_regional_contributions.pdf
figures/p03_ddd_regional_contributions.png
figures/p03_ddd_regional_contributions.svg
figures/p03_niel_curves.pdf
figures/p03_niel_curves.png
figures/p03_niel_curves.svg
figures/p04_low_energy_tail_path_factor_whatif.pdf
figures/p04_low_energy_tail_path_factor_whatif.png
figures/p04_low_energy_tail_path_factor_whatif.svg
references/geant4_mulassis_em_physics_notes.md
references/pstar_elements/pstar_Ar.csv
references/pstar_elements/pstar_Au.csv
references/pstar_elements/pstar_C_graphite.csv
references/pstar_elements/pstar_H.csv
references/pstar_elements/pstar_Mo.csv
references/pstar_elements/pstar_N.csv
references/pstar_elements/pstar_O.csv
references/pstar_elements/pstar_Pb.csv
references/pstar_elements/pstar_Si.csv
references/pstar_elements/pstar_Sn.csv
references/pstar_elements/pstar_Xe.csv
references/radiation_tolerance_literature_review.md
references/tolerance_evidence_table.csv
scripts/common.py
scripts/fetch_pstar_elements.py
scripts/p01_stopping_power.py
scripts/p02_dose_audit.py
scripts/p03_ddd_contributions.py
scripts/p04_low_energy_tail_diagnostic.py
scripts/p05_threshold_audit.py
scripts/p06_verify_5um_planar_macro.py
scripts/p07_effective_cuts.py
scripts/p08_build_report.py
tables/au_layer_highland_estimate.csv
tables/bethe_fallback_vs_pstar_tabulated_materials.csv
tables/builtin_fallback_vs_bragg_pstar_reference.csv
tables/ddd_niel_scenario_sensitivity.csv
tables/ddd_niel_tilt_what_if.csv
tables/ddd_per_bin_contributions.csv
tables/ddd_regional_contributions.csv
tables/ddd_totals_and_energy_scales.csv
tables/dose_independent_reimplementation.csv
tables/dose_numerical_convergence.csv
tables/dose_stopped_protons_and_nuclear_share.csv
tables/dose_unit_checks.csv
tables/effective_production_cuts_by_report.csv
tables/layerwise_dose_gap_baseline_vs_reference_stopping.csv
tables/low_energy_tail_path_factor_whatif.csv
tables/macro_5um_planar_verification.csv
tables/omitted_effects_order_of_magnitude_bounds.csv
tables/omni_vs_planar_100um_indicator.csv
tables/perovskite_dose_by_entrance_energy_region.csv
tables/perovskite_dose_stopping_power_whatif.csv
tables/perovskite_exit_energy_rk4_check.csv
tables/pstar_table_interpolation_error.csv
tables/reference_stopping_bragg_FTO.csv
tables/reference_stopping_bragg_MoS2.csv
tables/reference_stopping_bragg_ThMA2MA2Pb3I10.csv
tables/stopping_model_inventory.csv
tables/threshold_csda_only_100um_line.csv
tables/threshold_disagreement_windows_exact.csv
tables/threshold_examples.csv
tables/threshold_intervals_exact.csv
tables/threshold_selection_brute_force_check.csv
tables/threshold_windows_with_reference_stopping_whatif.csv
```

Run order: `scripts/fetch_pstar_elements.py` (once, network), `p01` ... `p07`, `p08_build_report.py` (all `python -I`, from any directory; ~2 min).
