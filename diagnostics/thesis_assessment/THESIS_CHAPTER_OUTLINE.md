# Thesis chapter outline

For each chapter: content, supporting datasets, equations (ids refer to `EQUATION_AND_UNIT_AUDIT.md`), tables, figures (`FIGURE_AND_TABLE_INDEX.md`), verified references (`VERIFIED_REFERENCES.md`, section letters), audited claims (`SCIENTIFIC_CLAIM_AUDIT.csv`), and what must not be written. All paths were checked for existence when this file was generated.

## Chapter 1: Introduction and research objectives

**Content**
- Space photovoltaics and the interest in perovskite cells; the low-Earth-orbit (ISS) proton environment; why coverglass thickness is a design variable; the stack of Kareem and Thaban (2D-RP (ThMA)2(MA)2Pb3I10, MoS2, graphene, Au).
- Research question, as it stands after the evidence: *can a physics-based modification of a simplified CSDA proton-transport framework improve absorbed-dose predictions and reduce disagreement in hypothetical shielding decisions, relative to a Monte Carlo reference (MULASSIS)?* Say explicitly that the original question (which minimum thickness meets an end-of-life requirement) could not be answered because no scientifically justified tolerance criterion exists.
- Objectives: (1) validate the simplified model against MULASSIS; (2) find the physical causes of the discrepancies; (3) build and test an alternative stopping-power treatment; (4) quantify the effect on a conditional thickness decision; (5) state what independent validation is still needed.

**Supporting datasets / files:** `data/paper/kareem_thaban_2025_inputs.md`; `data/spenvis/README.md`

**Equations:** none (motivation chapter)

**Tables:** none

**Figures:** `fig01_incident_AP9_spectrum`

**Verified references (sections of `VERIFIED_REFERENCES.md`):** A (SPENVIS), C: L21, L02, L01, L23

**Audited claims (`SCIENTIFIC_CLAIM_AUDIT.csv`):** A01 (input fluence), F05, F06, F07

**Do not write:** Do not state a design optimum, a tolerance limit, or that the thesis validates the cell design. Do not claim novelty without a literature survey of prior CSDA-vs-Monte-Carlo studies (none was done).

## Chapter 2: Literature review and theoretical background

**Content**
- Radiation effects in halide perovskite cells: measured proton results (3D cells, single-energy beams) versus numerical studies; equal-NIEL does not give equal degradation; healing; no measured relation for (ThMA)2(MA)2Pb3I10 (use only rows of the evidence table whose verification level is a read full text).
- Displacement damage dose methodology (Summers, Walters, Campesato), NIEL and the SR-NIEL displacement stopping power; threshold displacement energies (SRIM 25/28/10 eV set versus AIMD values, up to 3x lower for Pb and I).
- Proton stopping power: Bethe formula and its corrections, PSTAR/ICRU49, Bragg additivity and its limits, nuclear stopping; the CSDA approximation and its use for coverglass transport (Messenger); Monte Carlo transport (MULASSIS/Geant4, QBBC, EM options).
- AP9/AE9 trapped-particle models and the AP-8 comparison.

**Supporting datasets / files:** `literature/REVIEW.md`; `literature/papers.csv`; `diagnostics/benchmark_v7/physics_investigation/references/radiation_tolerance_literature_review.md`; `diagnostics/benchmark_v7/physics_investigation/references/geant4_mulassis_em_physics_notes.md`

**Equations:** E4, E5, E6, E9, E10, E11, E12 (state definitions and validity ranges only)

**Tables:** `diagnostics/benchmark_v7/physics_investigation/tables/bethe_fallback_vs_pstar_tabulated_materials.csv`; `diagnostics/benchmark_v8/tables/stopping_bragg_additivity_tests.csv`

**Figures:** `p01_stopping_tabulated_materials`, `v8_fig01_stopping_validation`

**Verified references (sections of `VERIFIED_REFERENCES.md`):** A (PSTAR, PDG, SR-NIEL, Geant4 source), B (local PDFs: L09-L13, L16, L21, L25, L27), C (L01-L04, L23, L24, L29-L33, L43), D (ICRU 49, ZBL, Lindhard via secondary sources)

**Audited claims (`SCIENTIFIC_CLAIM_AUDIT.csv`):** E04, E05, E06, F05

**Do not write:** Do not cite the UNVERIFIED rows of the tolerance evidence table (Byun, Angmo, Liao, gamma/TID studies). Do not transfer silicon or GaAs tolerance limits. Do not cite ICRU 49, ZBL or Messenger as if read.

## Chapter 3: Radiation environment and simulation methodology

**Content**
- ISS orbit and AP9 'mean' one-year trapped-proton fluence (8.5289e9 cm^-2 above 0.1 MeV); preparation of the per-bin spectrum; treatment of the omnidirectional fluence as a normal beam (conservative simplification).
- MULASSIS set-up: seven-layer stack with thicknesses and densities, Geant4 10.1.3/QBBC, 1e6 histories, planar fluence at Boundaries 1 and 4 in 100 bins, dose per layer; the boundary convention and its status; production cuts actually in force; provenance classes and the VALIDATED / PROVISIONAL / INCOMPATIBLE / CONDITIONALLY COMPATIBLE classification and the 18:37:02 exclusion.
- Original CSDA model: equations, grid, sampling, numerical convergence; software verification of the dose arithmetic.
- Reproducibility: scripts, manifests, tests.

**Supporting datasets / files:** `data/spenvis/protons_integral.dat`; `paper_stack.yaml`; `diagnostics/benchmark_v7/native_exports/t025/t025_planar_macro.txt`; `diagnostics/benchmark_v7/validation_results/tables/simulation_inventory.csv`; `diagnostics/benchmark_v7/validation_results/tables/configuration_validation.csv`; `diagnostics/benchmark_v7/validation_results/tables/simulation_classification.csv`; `diagnostics/benchmark_v7/physics_investigation/tables/effective_production_cuts_by_report.csv`; `diagnostics/benchmark_v7/physics_investigation/tables/dose_independent_reimplementation.csv`

**Equations:** E1, E2, E3, E6, E7, E8

**Tables:** `diagnostics/benchmark_v7/validation_results/tables/simulation_inventory.csv`; `diagnostics/benchmark_v7/validation_results/tables/simulation_classification.csv`

**Figures:** `fig01_incident_AP9_spectrum`, (workflow diagram: to be drawn; content = section 1 stage table of FINAL_RESEARCH_ASSESSMENT.md)

**Verified references (sections of `VERIFIED_REFERENCES.md`):** A (SPENVIS, MULASSIS files, Geant4 source), B/C (L23 for the stack; L29/L38 for SPENVIS background)

**Audited claims (`SCIENTIFIC_CLAIM_AUDIT.csv`):** A01, A02, A03, A04, B01, B02, D07, D08, D09, F04

**Do not write:** Do not describe the recovered files as authenticated native exports; do not state the ESA manual convention as verified (the manual page was not retrievable); do not present the AP9 fluence as a flight prediction.

## Chapter 4: Original CSDA model validation against MULASSIS

**Content**
- Integrated forward fluence, transmission and attenuation (measured boundary-1 denominator), mean transmitted energy, spectra and energy-dependent errors, regional errors, spectral error metrics.
- Layer-wise and perovskite absorbed dose with MC statistical errors; forward-planar DDD.
- Results: fluence -1.7 to -2.1 %, transmission differences 0.35-1.35 percentage points, spectrum -42 to -46 % below 0.1 MeV, perovskite dose -45.5 / -16.4 / -11.5 % (CSDA below MULASSIS). State which runs are PROVISIONAL (5 um planar, 100 um planar) and keep the 100 um dose result in a separate table.

**Supporting datasets / files:** `diagnostics/benchmark_v7/validation_results/tables/transmission_comparison.csv`; `diagnostics/benchmark_v7/validation_results/tables/spectral_comparison_metrics.csv`; `diagnostics/benchmark_v7/validation_results/tables/csda_mulassis_comparison.csv`; `diagnostics/benchmark_v7/validation_results/tables/mulassis_dose_summary.csv`; `diagnostics/benchmark_v7/validation_results/tables/ddd_summary.csv`; `diagnostics/benchmark_v7/validation_results/processed_data/spectrum_5um_csda_vs_mulassis_per_bin.csv`; `diagnostics/thesis_assessment/CONSOLIDATED_RESULTS.csv`

**Equations:** E2, E3, E7, E9

**Tables:** `diagnostics/benchmark_v7/validation_results/tables/transmission_comparison.csv`; `diagnostics/benchmark_v7/validation_results/tables/spectral_comparison_metrics.csv`; `diagnostics/benchmark_v7/validation_results/tables/csda_mulassis_comparison.csv`

**Figures:** `fig02_transmitted_spectra_by_thickness`, `fig03_csda_vs_mulassis_spectra`, `fig04_thickness_vs_integrated_fluence`, `fig05_thickness_vs_transmission`, `fig07_thickness_vs_perovskite_dose`, `fig08_layerwise_dose`, `fig09_thickness_vs_DDD`, `fig10_csda_vs_mulassis_relative_deviation`, `v8_fig03_spectra_comparison`

**Verified references (sections of `VERIFIED_REFERENCES.md`):** A

**Audited claims (`SCIENTIFIC_CLAIM_AUDIT.csv`):** C01, C02, C03, C04, C05, C06, C07, C08

**Do not write:** Do not say 'validated' for the model: this is a comparison, with a retrospective reading of its outcome. Do not claim that low MC statistical error implies accuracy.

## Chapter 5: Physical investigation of model discrepancies

**Content**
- Stopping-power audit: inventory of what the model uses per layer; Bethe fallback versus PSTAR where PSTAR exists; Bragg reference for the untabulated layers; comparison with the Geant4 10.1.3 treatment.
- Dose audit: units, independent re-implementation, convergence, stopped protons, electronic versus nuclear, delta electrons (88 keV threshold), hadronic secondaries (PDG interaction length), oblique path length (Highland upper bound with PDG X0), layer-wise test.
- DDD: energy-resolved contributions, the 10-50 keV region, NIEL scenario sensitivity; the path-factor what-if for the 10-50 keV deficit (unresolved).
- Evidence classes for each mechanism (confirmed, supported, plausible, unresolved).

**Supporting datasets / files:** `diagnostics/benchmark_v7/physics_investigation/tables/perovskite_dose_stopping_power_whatif.csv`; `diagnostics/benchmark_v7/physics_investigation/tables/layerwise_dose_gap_baseline_vs_reference_stopping.csv`; `diagnostics/benchmark_v7/physics_investigation/tables/dose_independent_reimplementation.csv`; `diagnostics/benchmark_v7/physics_investigation/tables/ddd_regional_contributions.csv`; `diagnostics/benchmark_v7/physics_investigation/tables/low_energy_tail_path_factor_whatif.csv`; `diagnostics/benchmark_v7/physics_investigation/tables/omitted_effects_order_of_magnitude_bounds.csv`; `diagnostics/benchmark_v7/physics_investigation/PHYSICS_INVESTIGATION_REPORT.md`

**Equations:** E4, E5, E6, E7, E9, E13

**Tables:** `diagnostics/benchmark_v7/physics_investigation/tables/perovskite_dose_stopping_power_whatif.csv`; `diagnostics/benchmark_v7/physics_investigation/tables/ddd_regional_contributions.csv`

**Figures:** `p01_stopping_tabulated_materials`, `p01_stopping_untabulated_materials`, `p01_stopping_ratio_and_dose_energy`, `p02_layerwise_dose_gap_baseline_vs_reference`, `p02_perovskite_dose_gap_vs_stopping_model`, `p03_ddd_energy_contributions`, `p03_ddd_regional_contributions`, `p04_low_energy_tail_path_factor_whatif`

**Verified references (sections of `VERIFIED_REFERENCES.md`):** A (PSTAR, PDG, Geant4 source)

**Audited claims (`SCIENTIFIC_CLAIM_AUDIT.csv`):** D01, D02, D03, D04, D05, D06, D07, D08, D09, D10, D11, D12, D13

**Do not write:** Do not write that a single cause is proven (the reference uses proxies and is not Geant4's parameterisation); do not claim the 10-50 keV deficit or the 5 um Au gap is explained; Highland numbers are indicative only.

## Chapter 6: Alternative stopping-power model development and evaluation

**Content**
- Construction (Bragg-additive PSTAR with Xe and Si/Ar proxies), separate configurations, no fitting to MULASSIS.
- Validation of the approximation with independent data: ICRU49 fits against PSTAR, iodine tests with CsI and NaI, sulfur proxy, additivity tests on 11 PSTAR compounds; uncertainty envelope (not a confidence interval); variants.
- End-to-end comparison for 5/25/50/100 um: fluence, spectra, mean energy (unchanged), layer-wise dose, perovskite dose (improvement 88/90/98 % and 76 % for the 100 um sensitivity case), DDD (unchanged), residual in MC sigma.
- Au investigation; exploratory elemental-ICRU49 hypothesis; low-energy NIEL (ZBL consistency check, DDD in 10-50 keV / 50 keV-1 GeV / full).

**Supporting datasets / files:** `diagnostics/benchmark_v8/tables/v8_perovskite_dose_comparison.csv`; `diagnostics/benchmark_v8/tables/v8_layerwise_dose_comparison.csv`; `diagnostics/benchmark_v8/tables/v8_fluence_spectral_comparison.csv`; `diagnostics/benchmark_v8/tables/v8_ddd_comparison_by_energy_range.csv`; `diagnostics/benchmark_v8/tables/v8_transmission_effect_of_model_change.csv`; `diagnostics/benchmark_v8/tables/stopping_proxy_tests_iodine_sulfur.csv`; `diagnostics/benchmark_v8/tables/stopping_iodide_compound_tests.csv`; `diagnostics/benchmark_v8/tables/v8_niel_zbl_vs_table_band_summary.csv`; `diagnostics/benchmark_v8/tables/v8_au_dose_investigation.csv`; `diagnostics/thesis_assessment/tables/model_improvement.csv`; `diagnostics/benchmark_v8/configs/alt_bragg_pstar.yaml`

**Equations:** E5, E10, E11, E12

**Tables:** `diagnostics/thesis_assessment/tables/model_improvement.csv`; `diagnostics/benchmark_v8/tables/v8_perovskite_dose_comparison.csv`

**Figures:** `v8_fig01_stopping_validation`, `v8_fig02_stopping_uncertainty_envelope`, `v8_fig04_perovskite_dose_models`, `v8_fig05_layerwise_dose_gap`, `v8_fig06_au_dose_investigation`, `v8_fig07_low_energy_niel`, `v8_fig09_ddd_by_energy_range`

**Verified references (sections of `VERIFIED_REFERENCES.md`):** A (PSTAR, Geant4 source, SR-NIEL page, PDG)

**Audited claims (`SCIENTIFIC_CLAIM_AUDIT.csv`):** E01, E02, E03, E04, E05, E06, E07, E08, E09, E10

**Do not write:** Do not call the model physically exact, validated, universal or novel. Describe all four-thickness agreement as retrospective. Do not describe the envelope as a confidence interval.

## Chapter 7: Conditional shielding thickness selection and uncertainty analysis

**Content**
- Decision rule and why it is conditional: no tolerance criterion exists; hypothetical dose limits only; discrete choice among tested thicknesses.
- Exact intervals for original CSDA, alternative CSDA and MULASSIS; disagreement windows and total widths (39.19 -> 4.35 Gy; envelope 14.22 / 5.48 Gy); the 75 Gy example; the 100 um sensitivity set (CONDITIONALLY COMPATIBLE).
- Uncertainty: MC statistical errors, stopping-power envelope, unresolved systematic residual; literature on tolerance (no justified relation).

**Supporting datasets / files:** `diagnostics/benchmark_v8/tables/v8_threshold_intervals_exact.csv`; `diagnostics/benchmark_v8/tables/v8_threshold_disagreement_windows.csv`; `diagnostics/benchmark_v8/tables/v8_threshold_disagreement_summary.csv`; `diagnostics/thesis_assessment/tables/decision_width_verification.csv`; `diagnostics/benchmark_v8/tables/v8_threshold_brute_force_check.csv`

**Equations:** E14, E15

**Tables:** `diagnostics/benchmark_v8/tables/v8_threshold_disagreement_summary.csv`; `diagnostics/thesis_assessment/tables/decision_width_verification.csv`

**Figures:** `v8_fig08_threshold_selection`, `fig12_minimum_thickness_comparison`

**Verified references (sections of `VERIFIED_REFERENCES.md`):** C (tolerance literature, verified rows only)

**Audited claims (`SCIENTIFIC_CLAIM_AUDIT.csv`):** F01, F02, F03, F04, F05, F06, F07

**Do not write:** Never write 'optimal thickness' or 'required thickness'; limits are hypothetical. Do not present the widths as probabilities.

## Chapter 8: Research limitations, conclusions and future work

**Content**
- Limitations (`RESEARCH_LIMITATIONS.md`), conclusions limited to the audit's SUPPORTED/CONFIRMED classes, unresolved items, and the independent validation protocol (`INDEPENDENT_VALIDATION_PROTOCOL.md`).
- Conclusion text (suggested): in a retrospective comparison on one stack and one environment, correcting the stopping power of the layers where the simplified model was invalid reduced the perovskite dose error by 76-98 % and the disagreement in a hypothetical thickness decision from 39.19 to 4.35 Gy, without changing transmission; the residual is systematic and unresolved; independent validation is required before any wider claim.

**Supporting datasets / files:** `diagnostics/thesis_assessment/SCIENTIFIC_CLAIM_AUDIT.csv`; `diagnostics/thesis_assessment/RESEARCH_LIMITATIONS.md`; `diagnostics/thesis_assessment/INDEPENDENT_VALIDATION_PROTOCOL.md`

**Equations:** none

**Tables:** `diagnostics/thesis_assessment/tables/source_crosscheck.csv`

**Figures:** (summary figure: optional; reuse v8_fig04 and v8_fig08)

**Verified references (sections of `VERIFIED_REFERENCES.md`):** all sections

**Audited claims (`SCIENTIFIC_CLAIM_AUDIT.csv`):** all UNRESOLVED and PLAUSIBLE_UNCONFIRMED claims, F06, F07

**Do not write:** Do not claim universality, independent validation, novelty or a tolerance criterion.

## Appendices
- A: file inventory and SHA-256 manifest (`diagnostics/benchmark_v8/tables/preservation_manifest.sha256`, `diagnostics/benchmark_v7/validation_results/tables/simulation_inventory.csv`).
- B: reproduction commands (script run orders in each report).
- C: claim audit table; equation and unit audit; figure and table index.
- D: independent validation protocol.
