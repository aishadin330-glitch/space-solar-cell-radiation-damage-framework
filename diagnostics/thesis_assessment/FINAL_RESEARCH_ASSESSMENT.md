# Final research assessment

Status as of 2026-12-04. Every number below is read from `CONSOLIDATED_RESULTS.csv` (518+ full-precision records, each with its source file and field), which was re-derived from the raw MULASSIS files and from fresh runs of the unchanged models (74 cross-checks, all passed, maximum relative difference 0.0e+00). No model, configuration, script or earlier result was modified; no simulation was launched.

**Evidence levels used throughout.** *Software verification*: the code does what its equations say (independent re-implementation, unit and composition checks). *Retrospective benchmark evaluation*: comparison with MULASSIS results that were all examined while the alternative model was being developed. *Independent predictive validation*: predictions registered before the reference results exist; **none has been done**. The 100 um dose result (conditionally compatible) is reported in separate rows and is never part of the primary matched comparison.

## 1. Computational workflow (Task 1)

ISS environment -> SPENVIS/AP9 spectrum -> MULASSIS transport -> original CSDA transport -> physical discrepancy investigation -> alternative CSDA model -> absorbed dose and DDD comparison -> conditional shielding-thickness selection.

| stage | physical purpose | formulation / inputs | outputs | limitations |
|---|---|---|---|---|
| 1 ISS radiation environment | Define the one-year trapped-proton fluence the cell would see. | Orbit: TLE perigee 418.5 km, apogee 444.2 km, inclination 51.65 deg, 365 days from 28 Nov 2026; AP9/AE9 'mean' (SPENVIS 4.6.14.3590). | Integral fluence F(>E) (cm^-2) above 0.1 MeV: 8.5289e9; table in `data/spenvis/protons_integral.dat` (transcribed from the SPENVIS report PDF). | Trapped protons only; mean (not worst-case) AP9; no solar protons, ions or electrons; no angular distribution; the integral and differential SPENVIS tables disagree by 6-13 % (project record), the integral one is used. |
| 2 Spectrum preparation | Convert F(>E) into a per-bin fluence on a common grid. | Phi_i = F(>E_i) - F(>E_{i+1}) on 100 log bins (20 per decade) from 0.01 to 1000 MeV; flat differential fluence inside a bin. | `incident_fluence_per_bin_cm2`; 8.528879e9 cm^-2 on the grid. | Extrapolation below 0.1 MeV; the planar normal-incidence factor is 1.0 (full omnidirectional fluence applied as a normal beam). |
| 3 MULASSIS transport | Reference Monte Carlo of proton transport through the seven-layer stack. | Geant4 10.1.3 (tag ml-v01-26), QBBC, 1e6 histories, planar fluence at Boundaries 1 and 4 in 100 log bins, dose per layer (rad -> Gy x 0.01). | Per-bin fluence (particles/cm^2/bin, already integrated over the bin), layer doses with MC 1-sigma errors. | User-defined materials; 100 um default-region cuts in force (88 keV e- in the perovskite); QBBC has no nuclear stopping; native 100 um files absent; 5 um planar macro absent; recovered files not independently authenticated. |
| 4 Original CSDA | Fast deterministic stand-in for the transport. | R(E) = int_0^E dE'/S(E'); slab: R(E_out) = R(E_in) - rho t; stopped if R(E_in) <= rho t; D = (1/rho t) sum Phi_i (E_in - E_out)_i x 1.602e-13 J/MeV / 1e-3 kg/g. | Boundary-4 spectrum, layer doses, DDD from the boundary-4 spectrum. | Normal incidence, no straggling, scattering, delta electrons or secondaries; local deposition; stopping power from PSTAR (SiO2, Au, graphite) or an uncorrected Bethe formula with a sqrt(E) tail below 0.3 MeV (perovskite, MoS2, FTO). |
| 5 Physical discrepancy investigation | Identify why CSDA and MULASSIS disagree. | Fallback-vs-PSTAR tests; independent re-implementation; dose decomposition; energy-region analysis of DDD; effective-cut audit; what-if path-length factors. | Tables in `benchmark_v7/physics_investigation/`. | Cause attribution rests on what-if calculations on copies of the configuration; unresolved items remain (Au at 5 um, 10-50 keV deficit). |
| 6 Alternative CSDA | Replace the invalid stopping power of the three untabulated layers. | S = sum_i w_i S_i(E) (Bragg additivity) with NIST PSTAR elements; Xe for I, mean(Si, Ar) for S; electronic, nuclear and total kept separate. | Same transport code, new stopping tables, `configs/alt_bragg_pstar.yaml`. | Not physically exact (additivity deviations 4-22 % in PSTAR compound tests below 1 MeV; proxy errors up to 9.5 % for I and 42 % for S below 0.1 MeV); no parameter fitted to MULASSIS; not independently validated. |
| 7 Dose and DDD comparison | Quantify agreement per layer, for the perovskite and for displacement damage. | Gap = (MC - CSDA)/CSDA; DDD = sum_i Phi_i NIEL(E_i) [MeV/g] (forward planar 0-90 deg); NIEL from the SR-NIEL tables (SRIM Ed set, `total_srim` baseline). | `benchmark_v8/tables/v8_*`. | DDD is a forward-planar spectrum weighting, not an angle-dependent damage calculation; NIEL below 50 keV is a model-consistency check only; Ed is uncertain (SRIM vs AIMD up to 3x for Pb, I). |
| 8 Conditional shielding selection | Show how model errors change a hypothetical thickness decision. | Thickness t passes limit L iff D(t) <= L; selected = thinnest passing tested thickness; endpoints exact; total width of the limit ranges with different selections. | Windows and widths (`v8_threshold_*`). | Limits are hypothetical; no radiation-tolerance criterion exists; three (four) tested thicknesses; discrete choice, not an optimisation. |

## 2. Consolidated quantitative findings (Task 2)

Column key: *orig* = original CSDA, *alt* = alternative CSDA (Bragg PSTAR), *MC* = MULASSIS (+-: 1-sigma statistical error as printed by MULASSIS, quadrature sum over bins). Status of the MULASSIS runs (benchmark_v7): 25 and 50 um planar VALIDATED; 5 um planar PROVISIONAL (beam direction inferred); 100 um planar 10:47:33 PROVISIONAL; all dose runs of 5/25/50 um VALIDATED; the 100 um dose run was INCOMPATIBLE in v7 and is CONDITIONALLY COMPATIBLE in the benchmark_v8 sensitivity analysis only (rows marked *).

### 2.1 Incident and transmitted fluence, transmission, attenuation

| coverglass (um) | incident CSDA (cm^-2) | incident MC b1 (cm^-2) | b4 fluence orig = alt (cm^-2) | b4 fluence MC (cm^-2) | +- MC (cm^-2) | T orig = alt | T MC | +- T | R orig (%) | R MC (%) |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 8.5288792e+09 | 8.5288941e+09 | 5.9361205e+09 | 5.8213094e+09 | 7046223.8 | 0.69600241 | 0.68253976 | 0.0010716333 | 30.399759 | 31.746024 |
| 25 | 8.5288792e+09 | 8.5288893e+09 | 3.3900178e+09 | 3.3329131e+09 | 5331637.1 | 0.39747518 | 0.39077926 | 0.00073721847 | 60.252482 | 60.922074 |
| 50 | 8.5288792e+09 | 8.5288445e+09 | 2.5536576e+09 | 2.5009412e+09 | 4618468 | 0.29941304 | 0.29323329 | 0.00061580981 | 70.058696 | 70.676671 |
| 100* | 8.5288792e+09 | 8.5288528e+09 | 1.7356668e+09 | 1.7058145e+09 | 3814274.7 | 0.20350467 | 0.20000516 | 0.00048990628 | 79.649533 | 79.999484 |

The 100 um row uses the provisional planar run. T is the measured boundary-4/boundary-1 forward-fluence ratio for MULASSIS and Phi4/Phi_in for CSDA; both models give identical rows because the changed layers are behind Boundary 4 (section 3).

### 2.2 Mean transmitted energy and energy-dependent spectral errors (identical for orig and alt)

| coverglass (um) | mean E orig = alt (MeV) | mean E MC (MeV) | +- MC (MeV) | mean-E error (%) | fluence error (%) | <0.1 MeV (%) | 0.1-5 MeV (%) | >5 MeV (%) | normalised L1 |
|---|---|---|---|---|---|---|---|---|---|
| 5 | 8.531 | 8.74 | 0.03992 | 2.448 | -1.934 | -45.75 | 0.08357 | 0.7065 | 0.0406 |
| 25 | 14.11 | 14.46 | 0.06885 | 2.435 | -1.684 | -42.97 | -1.667 | 0.2578 | 0.03083 |
| 50 | 18.04 | 18.57 | 0.09025 | 2.934 | -2.064 | -43.52 | -2.92 | 0.3398 | 0.03386 |
| 100* | 25.34 | 25.63 | 0.127 | 1.107 | -1.72 | -41.75 | -2.895 | -0.2744 | 0.03253 |

Region errors are (MC - CSDA)/CSDA of the fluence integrated over the energy range; the per-bin errors and their z-scores are in `benchmark_v7/validation_results/tables/spectral_comparison_metrics.csv` and `processed_data/spectrum_<t>um_csda_vs_mulassis_per_bin.csv`. Normalised L1 = sum|MC-CSDA|/sum CSDA at native binning.

### 2.3 Perovskite absorbed dose (Gy), MC statistical uncertainty, stopping-power sensitivity

| coverglass (um) | MC (Gy) | +- MC stat (Gy) | orig (Gy) | alt nominal (Gy) | alt envelope low (Gy) | alt envelope high (Gy) | alt ICRU49 I,S variant (Gy) | alt ICRU49 elemental (Gy) | alt electronic-only (Gy) |
|---|---|---|---|---|---|---|---|---|---|
| 5 | 100.082 | 0.132052 | 68.775 | 96.3406 | 89.9886 | 102.667 | 98.0383 | 97.7002 | 96.1596 |
| 25 | 37.8579 | 0.0780932 | 32.5144 | 37.2977 | 35.157 | 39.4348 | 37.8506 | 37.845 | 37.2519 |
| 50 | 24.5949 | 0.0612659 | 22.06 | 24.5426 | 23.1692 | 25.9146 | 24.892 | 24.8992 | 24.5156 |
| 100* | 12.825 | 0.042954 | 12.1522 | 12.6641 | 12.004 | 13.3238 | 12.8175 | 12.8344 | 12.6527 |

'Envelope low/high' multiply the alternative stopping power by (1 -/+ r(E)) with r(E) a conservative sum of observed proxy and additivity deviations (about 4-10 % for the perovskite, 2 % floor). **They are sensitivity bounds, not statistical confidence intervals**: r(E) is built from a handful of test compounds, was constructed after the benchmark outcome was known, and carries no probability statement. Nuclear stopping contributes only 0.03-0.3 % (`alt_electronic_only`).

### 2.4 Layer-wise absorbed dose, matched runs (5, 25, 50 um): gap (MC - CSDA)/CSDA in %

| coverglass (um) | layer | MC (Gy) | +- stat (%) | orig (Gy) | alt (Gy) | gap orig (%) | gap alt (%) |
|---|---|---|---|---|---|---|---|
| 5 | coverglass | 254.1 | 0.059392 | 250.76 | 250.76 | 1.3315 | 1.3315 |
| 5 | Au | 57.424 | 0.12367 | 53.214 | 53.214 | 7.9117 | 7.9117 |
| 5 | graphene | 228.06 | 0.21509 | 228.43 | 228.43 | -0.16142 | -0.16142 |
| 5 | perovskite | 100.08 | 0.13194 | 68.775 | 96.341 | 45.521 | 3.8834 |
| 5 | MoS2 | 120.39 | 0.16705 | 94.616 | 114.69 | 27.241 | 4.9711 |
| 5 | FTO | 105.24 | 0.12551 | 82.616 | 101.64 | 27.389 | 3.5416 |
| 5 | substrate_glass | 172.99 | 0.13137 | 176.53 | 164.26 | -2.0052 | 5.3137 |
| 25 | coverglass | 134.88 | 0.063081 | 132.92 | 132.92 | 1.4752 | 1.4752 |
| 25 | Au | 22.51 | 0.19363 | 22.604 | 22.604 | -0.41751 | -0.41751 |
| 25 | graphene | 81.254 | 0.29735 | 82.121 | 82.121 | -1.0561 | -1.0561 |
| 25 | perovskite | 37.858 | 0.20628 | 32.514 | 37.298 | 16.434 | 1.5019 |
| 25 | MoS2 | 45.822 | 0.27579 | 42.202 | 44.723 | 8.5785 | 2.4585 |
| 25 | FTO | 40.639 | 0.19581 | 37.628 | 40.564 | 8.0008 | 0.1839 |
| 25 | substrate_glass | 65.81 | 0.20265 | 66.975 | 64.726 | -1.7403 | 1.6739 |
| 50 | coverglass | 93.899 | 0.07065 | 92.597 | 92.597 | 1.406 | 1.406 |
| 50 | Au | 14.838 | 0.23722 | 15.201 | 15.201 | -2.3919 | -2.3919 |
| 50 | graphene | 51.844 | 0.38411 | 53.02 | 53.02 | -2.2197 | -2.2197 |
| 50 | perovskite | 24.595 | 0.2491 | 22.06 | 24.543 | 11.491 | 0.21312 |
| 50 | MoS2 | 29.834 | 0.31881 | 28.358 | 29.436 | 5.2033 | 1.349 |
| 50 | FTO | 26.558 | 0.24104 | 25.367 | 26.857 | 4.6938 | -1.1134 |
| 50 | substrate_glass | 42.866 | 0.25469 | 43.776 | 42.698 | -2.0793 | 0.39284 |

100 um (conditionally compatible dose run; sensitivity only):

| layer | MC (Gy) | +- stat (%) | orig (Gy) | alt (Gy) | gap orig (%) | gap alt (%) |
|---|---|---|---|---|---|---|
| coverglass | 61.99 | 0.080582 | 61.444 | 61.444 | 0.88884 | 0.88884 |
| Au | 7.9677 | 0.30423 | 8.2431 | 8.2431 | -3.341 | -3.341 |
| graphene | 25.833 | 0.44606 | 26.196 | 26.196 | -1.3861 | -1.3861 |
| perovskite | 12.825 | 0.33492 | 12.152 | 12.664 | 5.5363 | 1.2706 |
| MoS2 | 15.381 | 0.40159 | 15.227 | 15.132 | 1.0096 | 1.6487 |
| FTO | 13.846 | 0.31807 | 13.738 | 13.91 | 0.78597 | -0.45959 |
| substrate_glass | 21.882 | 0.34318 | 22.045 | 21.711 | -0.74012 | 0.78895 |

The CSDA doses are total local deposition (electronic + nuclear). MULASSIS (QBBC) has no nuclear stopping; the electronic-only comparison is in `v8_layerwise_dose_comparison.csv` (`gap_vs_electronic_only_pct`) and differs by at most a few tenths of a percent.

### 2.5 Forward-planar NIEL-weighted DDD (`total_srim`, MeV/g), by energy range

| coverglass (um) | range | orig = alt | MC | +- MC stat (%) | (MC - CSDA)/CSDA (%) |
|---|---|---|---|---|---|
| 5 | 10-50 keV | 9.9678e+07 | 2.4769e+07 | 1.4476 | -75.151 |
| 5 | 50 keV-1 GeV | 2.8607e+08 | 2.8344e+08 | 0.19243 | -0.91905 |
| 5 | full spectrum | 3.8575e+08 | 3.0821e+08 | 0.21178 | -20.101 |
| 25 | 10-50 keV | 1.655e+07 | 4.4401e+06 | 3.3974 | -73.172 |
| 25 | 50 keV-1 GeV | 9.5404e+07 | 9.2108e+07 | 0.27909 | -3.4542 |
| 25 | full spectrum | 1.1195e+08 | 9.6548e+07 | 0.30871 | -13.761 |
| 50 | 10-50 keV | 8.2919e+06 | 2.2939e+06 | 4.7553 | -72.336 |
| 50 | 50 keV-1 GeV | 6.0257e+07 | 5.7481e+07 | 0.33431 | -4.6057 |
| 50 | full spectrum | 6.8549e+07 | 5.9775e+07 | 0.36966 | -12.799 |
| 100* | 10-50 keV | 2.5539e+06 | 7.2927e+05 | 8.2885 | -71.444 |
| 100* | 50 keV-1 GeV | 2.806e+07 | 2.7183e+07 | 0.42667 | -3.1251 |
| 100* | full spectrum | 3.0614e+07 | 2.7912e+07 | 0.46857 | -8.8244 |

The 100 um row uses the provisional planar run. Other NIEL scenarios (Coulomb/total, SRIM/AIMD Ed) are in `CONSOLIDATED_RESULTS.csv`; they change the DDD level by up to ~13 % (AIMD vs SRIM) but the MC-vs-CSDA percentage by < 0.4 percentage points.

### 2.6 Hypothetical shielding-decision disagreement intervals (Gy; [from, to) with exact endpoints)

| model | limit_from_Gy_inclusive | limit_to_Gy_exclusive | width_Gy | model selects | MULASSIS selects |
|---|---|---|---|---|---|
| original CSDA | 22.05996388 | 24.59494 | 2.534976121 | 50 um | none passes |
| original CSDA | 32.51436343 | 37.85787 | 5.343506575 | 25 um | 50 um |
| original CSDA | 68.77501123 | 100.0819 | 31.30688877 | 5 um | 25 um |
| alternative CSDA (Bragg PSTAR) | 24.54263519 | 24.59494 | 0.05230480641 | 50 um | none passes |
| alternative CSDA (Bragg PSTAR) | 37.29769831 | 37.85787 | 0.5601716876 | 25 um | 50 um |
| alternative CSDA (Bragg PSTAR) | 96.34063289 | 100.0819 | 3.741267108 | 5 um | 25 um |

Sensitivity set {5, 25, 50, 100} um (100 um MULASSIS dose conditionally compatible) adds one window: original CSDA 39.8582 Gy, alternative 4.5146 Gy in total. The limits are hypothetical; they are not material tolerances.

## 3. Quantified model improvement (Task 3)

| coverglass (um) | MC (Gy) | orig error (Gy, model - MC) | alt error (Gy) | absolute improvement (Gy) | relative improvement (% of orig error) | orig error (% of MC) | alt error (% of MC) | alt error / MC sigma |
|---|---|---|---|---|---|---|---|---|
| 5 | 100.08 | -31.307 | -3.7413 | 27.566 | 88.05 | -31.281 | -3.7382 | -28.332 |
| 25 | 37.858 | -5.3435 | -0.56017 | 4.7833 | 89.517 | -14.115 | -1.4797 | -7.1731 |
| 50 | 24.595 | -2.535 | -0.052305 | 2.4827 | 97.937 | -10.307 | -0.21266 | -0.85373 |
| 100* | 12.825 | -0.67278 | -0.16091 | 0.51188 | 76.084 | -5.2459 | -1.2546 | -3.746 |

The model-minus-MC error is negative (both CSDA models under-predict the MULASSIS dose). The perovskite dose error shrinks by 88.0 / 89.5 / 97.9 % at 5 / 25 / 50 um (27.57 / 4.78 / 2.48 Gy) and by 76.1 % (0.51 Gy) in the conditionally compatible 100 um sensitivity case. **The residual error is still far outside the MULASSIS statistical error** (-28.3 sigma, -7.2 sigma, -0.9 sigma, -3.7 sigma): the alternative model is closer, not statistically consistent with the MULASSIS dose; the remaining 0.2-3.9 % (of the model dose; 0.2-3.7 % of the MULASSIS dose) is systematic and unresolved.

**Decision disagreement.** Independent exact recomputation: total width of the limit ranges with a different selection than MULASSIS = 39.1854 Gy (original) and 4.3537 Gy (alternative) for {5, 25, 50} um, i.e. 39.19 -> 4.35 Gy (verified; agreement with benchmark_v8 to 0e+00 relative), a reduction of 88.9 %. With the stopping-power envelope the alternative widths are 14.22 Gy (low edge) and 5.48 Gy (high edge); the disagreement is reduced but never removed.

**Why the improved dose does not improve the upstream spectrum or DDD.** The stack is ordered coverglass, Au, graphene, perovskite, MoS2, FTO, substrate glass, and the boundary-4 spectrum is formed before the perovskite. The alternative model changes only the stopping tables of the perovskite, MoS2 and FTO, all behind Boundary 4, so the boundary-4 fluence, spectrum, mean energy and the forward-planar DDD (a function of that spectrum only) are bit-identical to the original (max per-bin difference 0 cm^-2, `v8_transmission_effect_of_model_change.csv`). The perovskite dose depends on the entrance spectrum and on the layer's own stopping power; only the second was wrong. The transmission and spectral errors (-1.7 to -2.1 % fluence, -42 to -46 % below 0.1 MeV, +1.1 to +2.9 % mean energy) and the DDD differences (-20.1 / -13.8 / -12.8 / -8.8 %) are properties of the coverglass/Au/graphene transport and remain. Improving them needs a model of straggling, scattering and the MULASSIS low-energy tail, which was not attempted.

## 4. Research-integrity audit summary (Task 4)

`SCIENTIFIC_CLAIM_AUDIT.csv` lists 44 statements (41 scientific conclusions, 3 process statements). Classes: CONFIRMED_COMPUTATIONALLY 20, PLAUSIBLE_UNCONFIRMED 4, SUPPORTED_BY_EXISTING_BENCHMARK 11, SUPPORTED_BY_INDEPENDENT_REFERENCE_DATA 6, UNRESOLVED 3. 39 claims carry a machine check against the original data file; 39 pass, 0 fail.

| class | meaning |
|---|---|
| CONFIRMED_COMPUTATIONALLY | established by exact arithmetic, a file read, or a bit-for-bit re-computation |
| SUPPORTED_BY_EXISTING_BENCHMARK | holds in the retrospective comparison with MULASSIS (not predictive) |
| SUPPORTED_BY_INDEPENDENT_REFERENCE_DATA | supported by external data (PSTAR, ICRU49 coding in Geant4 source, PDG) not produced by this project |
| PLAUSIBLE_UNCONFIRMED | consistent with the evidence, alternatives not excluded |
| UNRESOLVED | no mechanism or evidence yet |

**Corrections and tightenings made during this audit (earlier reports left unchanged):**
1. Radiation lengths (SiO2 27.05, Au 6.46, graphite 42.70 g/cm^2) used in the Highland bounds of phase 2 and phase 3 had been quoted from memory. They were checked against the PDG AtomicNuclearProperties pages (`references/pdg_atomic_nuclear_properties_extract.txt`): all three agree. The bounds remain order-of-magnitude indicators because Highland's formula is not validated at these energies.
2. The phase-2 table `omitted_effects_order_of_magnitude_bounds.csv` divides the glass areal density by lambda_I = 100 g/cm^2 and its note says 'lambda_I >= 100'. The PDG value for fused quartz is 97.8 g/cm^2, so the probability for 100 um is 2.25e-4 instead of 2.2e-4. The conclusion (hadronic interactions negligible) is unchanged; the '>= 100' wording should not be reused.
3. Mean excitation energies: SiO2 139.2 eV and Au 790 eV (PDG) replace the 'from memory' NIST value quoted by the Geant4 research note; Geant4 prints 125.7 eV for SiO2 and the built-in model uses 81 eV for carbon against 78 eV (PDG graphite).
4. The residual dose error of the alternative model is expressed in MULASSIS sigma (up to 28 sigma at 5 um) so that the improvement is not read as statistical agreement.
5. The stopping-power 'range' is called an envelope throughout; it is not a confidence interval.
6. The local PDFs cited in the thesis were matched against `literature/papers.csv` (title words; DOI where present in the text layer): 11/11 verified. The search-summary-only rows of the tolerance evidence table (marked UNVERIFIED there) are not cited anywhere in the thesis material.

## 5. Research contribution (Task 6)

**What the existing results support.**
1. A simplified CSDA proton-transport framework whose stopping power for three thin layers came from an uncorrected Bethe formula under-predicted the MULASSIS perovskite dose by 45.5 / 16.4 / 11.5 % (5/25/50 um). The fallback was demonstrably invalid below ~1 MeV (comparison with PSTAR where PSTAR exists).
2. Replacing only that input by a Bragg-additive PSTAR approximation, without fitting any coefficient to MULASSIS, reduced the dose error by 88-98 % in these three configurations, reduced the layer-wise gaps of MoS2 and FTO in the same way, and left transmission and spectra unchanged.
3. In the hypothetical decision analysis the total width of the dose-limit ranges in which the model selects a different thickness than MULASSIS fell from 39.19 to 4.35 Gy.
**Answer to the research question.** Within this retrospective benchmark, a physics-based modification of the simplified framework (a better stopping power in the layers where the original was invalid) improves absorbed-dose predictions and reduces disagreement in the hypothetical shielding decision relative to MULASSIS for the tested thicknesses. The evidence is a retrospective single-stack, single-environment, single-reference comparison.
**What is not supported.** (a) That the alternative model is universally applicable, independently validated or physically exact. (b) That it is novel: PSTAR/ICRU stopping tables and Bragg additivity are standard, and no literature survey of prior CSDA-vs-Monte-Carlo shielding comparisons was performed to establish novelty. (c) That MULASSIS is correct: it is a second simulation whose material definitions may not follow PSTAR; the remaining differences may be MULASSIS-side. (d) Any statement about cell tolerance or an optimal coverglass thickness: no scientifically justified radiation tolerance criterion exists (`benchmark_v7/physics_investigation/references/radiation_tolerance_literature_review.md`), so no thickness is declared optimal. (e) Flight dose predictions: the spectrum is a one-year AP9 mean applied as a normal beam.

## 6. Other deliverables

`THESIS_CHAPTER_OUTLINE.md`, `EQUATION_AND_UNIT_AUDIT.md`, `FIGURE_AND_TABLE_INDEX.md`, `VERIFIED_REFERENCES.md`, `RESEARCH_LIMITATIONS.md`, `INDEPENDENT_VALIDATION_PROTOCOL.md`, `CONSOLIDATED_RESULTS.csv`, `SCIENTIFIC_CLAIM_AUDIT.csv`; scripts `scripts/t00 ... t05` reproduce them (`t00` needs network once for the Geant4 re-read).
