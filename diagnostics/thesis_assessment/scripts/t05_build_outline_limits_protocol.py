"""Builds THESIS_CHAPTER_OUTLINE.md, RESEARCH_LIMITATIONS.md and INDEPENDENT_VALIDATION_PROTOCOL.md. Every file or figure named in the outline is checked for existence when the document is built.
python -I scripts/t05_build_outline_limits_protocol.py"""
from pathlib import Path

import pandas as pd

TA = Path(__file__).resolve().parent.parent
ROOT = TA.parents[1]
D = ROOT / "diagnostics"
A = pd.read_csv(TA / "SCIENTIFIC_CLAIM_AUDIT.csv")
DW = pd.read_csv(TA / "tables" / "decision_width_verification.csv")
IMP = pd.read_csv(TA / "tables" / "model_improvement.csv").set_index("thickness_um")
FIGS = {"": D / "benchmark_v7" / "validation_results" / "figures", "p": D / "benchmark_v7" / "physics_investigation" / "figures", "v": D / "benchmark_v8" / "figures"}
missing = []


def P(path):
    """repo-relative path in backticks; recorded as missing if it does not exist (checked at the end)"""
    if not (ROOT / path).exists():
        missing.append(path)
    return f"`{path}`"


def F(stem):
    for fd in FIGS.values():
        if (fd / f"{stem}.pdf").exists():
            return f"`{stem}`"
    missing.append("figure " + stem)
    return f"`{stem}`"


T7, T2, T8 = "diagnostics/benchmark_v7/validation_results/tables/", "diagnostics/benchmark_v7/physics_investigation/tables/", "diagnostics/benchmark_v8/tables/"
ids = lambda prefix: ", ".join(A[A.claim_id.str.startswith(prefix)].claim_id)   # noqa: E731

# ============================================================================================================================ outline
O = ["# Thesis chapter outline\n",
     "For each chapter: content, supporting datasets, equations (ids refer to `EQUATION_AND_UNIT_AUDIT.md`), tables, figures (`FIGURE_AND_TABLE_INDEX.md`), verified references (`VERIFIED_REFERENCES.md`, section letters), audited claims (`SCIENTIFIC_CLAIM_AUDIT.csv`), "
     "and what must not be written. All paths were checked for existence when this file was generated.\n"]
CH = [
    ("Chapter 1: Introduction and research objectives",
     ["Space photovoltaics and the interest in perovskite cells; the low-Earth-orbit (ISS) proton environment; why coverglass thickness is a design variable; the stack of Kareem and Thaban (2D-RP (ThMA)2(MA)2Pb3I10, MoS2, graphene, Au).",
      "Research question, as it stands after the evidence: *can a physics-based modification of a simplified CSDA proton-transport framework improve absorbed-dose predictions and reduce disagreement in hypothetical shielding decisions, relative to a Monte Carlo reference (MULASSIS)?* Say explicitly that the original question (which minimum thickness meets an end-of-life requirement) could not be answered because no scientifically justified tolerance criterion exists.",
      "Objectives: (1) validate the simplified model against MULASSIS; (2) find the physical causes of the discrepancies; (3) build and test an alternative stopping-power treatment; (4) quantify the effect on a conditional thickness decision; (5) state what independent validation is still needed."],
     [P("data/paper/kareem_thaban_2025_inputs.md"), P("data/spenvis/README.md")], "none (motivation chapter)", "none", [F("fig01_incident_AP9_spectrum")], "A (SPENVIS), C: L21, L02, L01, L23", "A01 (input fluence), F05, F06, F07",
     "Do not state a design optimum, a tolerance limit, or that the thesis validates the cell design. Do not claim novelty without a literature survey of prior CSDA-vs-Monte-Carlo studies (none was done)."),
    ("Chapter 2: Literature review and theoretical background",
     ["Radiation effects in halide perovskite cells: measured proton results (3D cells, single-energy beams) versus numerical studies; equal-NIEL does not give equal degradation; healing; no measured relation for (ThMA)2(MA)2Pb3I10 (use only rows of the evidence table whose verification level is a read full text).",
      "Displacement damage dose methodology (Summers, Walters, Campesato), NIEL and the SR-NIEL displacement stopping power; threshold displacement energies (SRIM 25/28/10 eV set versus AIMD values, up to 3x lower for Pb and I).",
      "Proton stopping power: Bethe formula and its corrections, PSTAR/ICRU49, Bragg additivity and its limits, nuclear stopping; the CSDA approximation and its use for coverglass transport (Messenger); Monte Carlo transport (MULASSIS/Geant4, QBBC, EM options).",
      "AP9/AE9 trapped-particle models and the AP-8 comparison."],
     [P("literature/REVIEW.md"), P("literature/papers.csv"), P("diagnostics/benchmark_v7/physics_investigation/references/radiation_tolerance_literature_review.md"), P("diagnostics/benchmark_v7/physics_investigation/references/geant4_mulassis_em_physics_notes.md")],
     "E4, E5, E6, E9, E10, E11, E12 (state definitions and validity ranges only)", [P(T2 + "bethe_fallback_vs_pstar_tabulated_materials.csv"), P(T8 + "stopping_bragg_additivity_tests.csv")],
     [F("p01_stopping_tabulated_materials"), F("v8_fig01_stopping_validation")], "A (PSTAR, PDG, SR-NIEL, Geant4 source), B (local PDFs: L09-L13, L16, L21, L25, L27), C (L01-L04, L23, L24, L29-L33, L43), D (ICRU 49, ZBL, Lindhard via secondary sources)", "E04, E05, E06, F05",
     "Do not cite the UNVERIFIED rows of the tolerance evidence table (Byun, Angmo, Liao, gamma/TID studies). Do not transfer silicon or GaAs tolerance limits. Do not cite ICRU 49, ZBL or Messenger as if read."),
    ("Chapter 3: Radiation environment and simulation methodology",
     ["ISS orbit and AP9 'mean' one-year trapped-proton fluence (8.5289e9 cm^-2 above 0.1 MeV); preparation of the per-bin spectrum; treatment of the omnidirectional fluence as a normal beam (conservative simplification).",
      "MULASSIS set-up: seven-layer stack with thicknesses and densities, Geant4 10.1.3/QBBC, 1e6 histories, planar fluence at Boundaries 1 and 4 in 100 bins, dose per layer; the boundary convention and its status; production cuts actually in force; provenance classes and the VALIDATED / PROVISIONAL / INCOMPATIBLE / CONDITIONALLY COMPATIBLE classification and the 18:37:02 exclusion.",
      "Original CSDA model: equations, grid, sampling, numerical convergence; software verification of the dose arithmetic.",
      "Reproducibility: scripts, manifests, tests."],
     [P("data/spenvis/protons_integral.dat"), P("paper_stack.yaml"), P("diagnostics/benchmark_v7/native_exports/t025/t025_planar_macro.txt"), P(T7 + "simulation_inventory.csv"), P(T7 + "configuration_validation.csv"), P(T7 + "simulation_classification.csv"), P(T2 + "effective_production_cuts_by_report.csv"), P(T2 + "dose_independent_reimplementation.csv")],
     "E1, E2, E3, E6, E7, E8", [P(T7 + "simulation_inventory.csv"), P(T7 + "simulation_classification.csv")], [F("fig01_incident_AP9_spectrum")] + ["(workflow diagram: to be drawn; content = section 1 stage table of FINAL_RESEARCH_ASSESSMENT.md)"], "A (SPENVIS, MULASSIS files, Geant4 source), B/C (L23 for the stack; L29/L38 for SPENVIS background)", ids("A") + ", " + ids("B") + ", D07, D08, D09, F04",
     "Do not describe the recovered files as authenticated native exports; do not state the ESA manual convention as verified (the manual page was not retrievable); do not present the AP9 fluence as a flight prediction."),
    ("Chapter 4: Original CSDA model validation against MULASSIS",
     ["Integrated forward fluence, transmission and attenuation (measured boundary-1 denominator), mean transmitted energy, spectra and energy-dependent errors, regional errors, spectral error metrics.",
      "Layer-wise and perovskite absorbed dose with MC statistical errors; forward-planar DDD.",
      "Results: fluence -1.7 to -2.1 %, transmission differences 0.35-1.35 percentage points, spectrum -42 to -46 % below 0.1 MeV, perovskite dose -45.5 / -16.4 / -11.5 % (CSDA below MULASSIS). State which runs are PROVISIONAL (5 um planar, 100 um planar) and keep the 100 um dose result in a separate table."],
     [P(T7 + "transmission_comparison.csv"), P(T7 + "spectral_comparison_metrics.csv"), P(T7 + "csda_mulassis_comparison.csv"), P(T7 + "mulassis_dose_summary.csv"), P(T7 + "ddd_summary.csv"), P("diagnostics/benchmark_v7/validation_results/processed_data/spectrum_5um_csda_vs_mulassis_per_bin.csv"), P("CONSOLIDATED_RESULTS.csv".replace("CONSOLIDATED", "diagnostics/thesis_assessment/CONSOLIDATED"))],
     "E2, E3, E7, E9", [P(T7 + "transmission_comparison.csv"), P(T7 + "spectral_comparison_metrics.csv"), P(T7 + "csda_mulassis_comparison.csv")], [F("fig02_transmitted_spectra_by_thickness"), F("fig03_csda_vs_mulassis_spectra"), F("fig04_thickness_vs_integrated_fluence"), F("fig05_thickness_vs_transmission"), F("fig07_thickness_vs_perovskite_dose"), F("fig08_layerwise_dose"), F("fig09_thickness_vs_DDD"), F("fig10_csda_vs_mulassis_relative_deviation"), F("v8_fig03_spectra_comparison")],
     "A", ids("C"), "Do not say 'validated' for the model: this is a comparison, with a retrospective reading of its outcome. Do not claim that low MC statistical error implies accuracy."),
    ("Chapter 5: Physical investigation of model discrepancies",
     ["Stopping-power audit: inventory of what the model uses per layer; Bethe fallback versus PSTAR where PSTAR exists; Bragg reference for the untabulated layers; comparison with the Geant4 10.1.3 treatment.",
      "Dose audit: units, independent re-implementation, convergence, stopped protons, electronic versus nuclear, delta electrons (88 keV threshold), hadronic secondaries (PDG interaction length), oblique path length (Highland upper bound with PDG X0), layer-wise test.",
      "DDD: energy-resolved contributions, the 10-50 keV region, NIEL scenario sensitivity; the path-factor what-if for the 10-50 keV deficit (unresolved).",
      "Evidence classes for each mechanism (confirmed, supported, plausible, unresolved)."],
     [P(T2 + "perovskite_dose_stopping_power_whatif.csv"), P(T2 + "layerwise_dose_gap_baseline_vs_reference_stopping.csv"), P(T2 + "dose_independent_reimplementation.csv"), P(T2 + "ddd_regional_contributions.csv"), P(T2 + "low_energy_tail_path_factor_whatif.csv"), P(T2 + "omitted_effects_order_of_magnitude_bounds.csv"), P("diagnostics/benchmark_v7/physics_investigation/PHYSICS_INVESTIGATION_REPORT.md")],
     "E4, E5, E6, E7, E9, E13", [P(T2 + "perovskite_dose_stopping_power_whatif.csv"), P(T2 + "ddd_regional_contributions.csv")], [F("p01_stopping_tabulated_materials"), F("p01_stopping_untabulated_materials"), F("p01_stopping_ratio_and_dose_energy"), F("p02_layerwise_dose_gap_baseline_vs_reference"), F("p02_perovskite_dose_gap_vs_stopping_model"), F("p03_ddd_energy_contributions"), F("p03_ddd_regional_contributions"), F("p04_low_energy_tail_path_factor_whatif")],
     "A (PSTAR, PDG, Geant4 source)", ids("D"), "Do not write that a single cause is proven (the reference uses proxies and is not Geant4's parameterisation); do not claim the 10-50 keV deficit or the 5 um Au gap is explained; Highland numbers are indicative only."),
    ("Chapter 6: Alternative stopping-power model development and evaluation",
     ["Construction (Bragg-additive PSTAR with Xe and Si/Ar proxies), separate configurations, no fitting to MULASSIS.",
      "Validation of the approximation with independent data: ICRU49 fits against PSTAR, iodine tests with CsI and NaI, sulfur proxy, additivity tests on 11 PSTAR compounds; uncertainty envelope (not a confidence interval); variants.",
      "End-to-end comparison for 5/25/50/100 um: fluence, spectra, mean energy (unchanged), layer-wise dose, perovskite dose (improvement 88/90/98 % and 76 % for the 100 um sensitivity case), DDD (unchanged), residual in MC sigma.",
      "Au investigation; exploratory elemental-ICRU49 hypothesis; low-energy NIEL (ZBL consistency check, DDD in 10-50 keV / 50 keV-1 GeV / full)."],
     [P(T8 + "v8_perovskite_dose_comparison.csv"), P(T8 + "v8_layerwise_dose_comparison.csv"), P(T8 + "v8_fluence_spectral_comparison.csv"), P(T8 + "v8_ddd_comparison_by_energy_range.csv"), P(T8 + "v8_transmission_effect_of_model_change.csv"), P(T8 + "stopping_proxy_tests_iodine_sulfur.csv"), P(T8 + "stopping_iodide_compound_tests.csv"), P(T8 + "v8_niel_zbl_vs_table_band_summary.csv"), P(T8 + "v8_au_dose_investigation.csv"), P("diagnostics/thesis_assessment/tables/model_improvement.csv"), P("diagnostics/benchmark_v8/configs/alt_bragg_pstar.yaml")],
     "E5, E10, E11, E12", [P("diagnostics/thesis_assessment/tables/model_improvement.csv"), P(T8 + "v8_perovskite_dose_comparison.csv")], [F("v8_fig01_stopping_validation"), F("v8_fig02_stopping_uncertainty_envelope"), F("v8_fig04_perovskite_dose_models"), F("v8_fig05_layerwise_dose_gap"), F("v8_fig06_au_dose_investigation"), F("v8_fig07_low_energy_niel"), F("v8_fig09_ddd_by_energy_range")],
     "A (PSTAR, Geant4 source, SR-NIEL page, PDG)", ids("E"), "Do not call the model physically exact, validated, universal or novel. Describe all four-thickness agreement as retrospective. Do not describe the envelope as a confidence interval."),
    ("Chapter 7: Conditional shielding thickness selection and uncertainty analysis",
     ["Decision rule and why it is conditional: no tolerance criterion exists; hypothetical dose limits only; discrete choice among tested thicknesses.",
      "Exact intervals for original CSDA, alternative CSDA and MULASSIS; disagreement windows and total widths (39.19 -> 4.35 Gy; envelope 14.22 / 5.48 Gy); the 75 Gy example; the 100 um sensitivity set (CONDITIONALLY COMPATIBLE).",
      "Uncertainty: MC statistical errors, stopping-power envelope, unresolved systematic residual; literature on tolerance (no justified relation)."],
     [P(T8 + "v8_threshold_intervals_exact.csv"), P(T8 + "v8_threshold_disagreement_windows.csv"), P(T8 + "v8_threshold_disagreement_summary.csv"), P("diagnostics/thesis_assessment/tables/decision_width_verification.csv"), P(T8 + "v8_threshold_brute_force_check.csv")],
     "E14, E15", [P(T8 + "v8_threshold_disagreement_summary.csv"), P("diagnostics/thesis_assessment/tables/decision_width_verification.csv")], [F("v8_fig08_threshold_selection"), F("fig12_minimum_thickness_comparison")], "C (tolerance literature, verified rows only)", ids("F"),
     "Never write 'optimal thickness' or 'required thickness'; limits are hypothetical. Do not present the widths as probabilities."),
    ("Chapter 8: Research limitations, conclusions and future work",
     ["Limitations (`RESEARCH_LIMITATIONS.md`), conclusions limited to the audit's SUPPORTED/CONFIRMED classes, unresolved items, and the independent validation protocol (`INDEPENDENT_VALIDATION_PROTOCOL.md`).",
      "Conclusion text (suggested): in a retrospective comparison on one stack and one environment, correcting the stopping power of the layers where the simplified model was invalid reduced the perovskite dose error by 76-98 % and the disagreement in a hypothetical thickness decision from 39.19 to 4.35 Gy, without changing transmission; the residual is systematic and unresolved; independent validation is required before any wider claim."],
     [P("diagnostics/thesis_assessment/SCIENTIFIC_CLAIM_AUDIT.csv"), P("diagnostics/thesis_assessment/RESEARCH_LIMITATIONS.md"), P("diagnostics/thesis_assessment/INDEPENDENT_VALIDATION_PROTOCOL.md")], "none", [P("diagnostics/thesis_assessment/tables/source_crosscheck.csv")], ["(summary figure: optional; reuse v8_fig04 and v8_fig08)"], "all sections", "all UNRESOLVED and PLAUSIBLE_UNCONFIRMED claims, F06, F07",
     "Do not claim universality, independent validation, novelty or a tolerance criterion."),
]
for title, content, datasets, eqs, tabs, figs, refs, claims, nots in CH:
    O.append(f"## {title}\n")
    O.append("**Content**\n" + "\n".join(f"- {c}" for c in content) + "\n")
    O.append("**Supporting datasets / files:** " + "; ".join(datasets) + "\n")
    O.append(f"**Equations:** {eqs}\n")
    O.append("**Tables:** " + (tabs if isinstance(tabs, str) else "; ".join(tabs)) + "\n")
    O.append("**Figures:** " + ", ".join(figs) + "\n")
    O.append(f"**Verified references (sections of `VERIFIED_REFERENCES.md`):** {refs}\n")
    O.append(f"**Audited claims (`SCIENTIFIC_CLAIM_AUDIT.csv`):** {claims}\n")
    O.append(f"**Do not write:** {nots}\n")
O.append("## Appendices\n- A: file inventory and SHA-256 manifest (`diagnostics/benchmark_v8/tables/preservation_manifest.sha256`, `diagnostics/benchmark_v7/validation_results/tables/simulation_inventory.csv`).\n- B: reproduction commands (script run orders in each report).\n- C: claim audit table; equation and unit audit; figure and table index.\n- D: independent validation protocol.\n")
(TA / "THESIS_CHAPTER_OUTLINE.md").write_text("\n".join(O), encoding="utf-8")

# ============================================================================================================================ limitations
Lm = ["# Research limitations\n", "Ordered by effect on the conclusions. 'Removed by' states the evidence that would lift the limitation.\n", "| # | limitation | effect on the conclusions | removed by |\n|---|---|---|---|"]
lims = [
    ("Validation is retrospective: the four coverglass thicknesses were examined while the alternative model was identified and tuned in design (not in coefficients).", "Agreement (dose gap <= 4 %) shows consistency with these cases only; it is not a predictive test.", "Pre-registered predictions for unseen configurations (protocol)."),
    ("Single reference code: MULASSIS (Geant4 10.1.3, QBBC) is a simulation, not a measurement; its user-defined materials may not follow PSTAR (elemental ICRU49 additivity is plausible, unconfirmed).", "Some of the residual may be MULASSIS-side; 'error' means 'difference from MULASSIS'.", "A second code, MULASSIS runs with PSTAR-listed materials, measurements."),
    ("Provenance: 5/25/50 um planar files and the 5/25 um dose reports are recovered original output text, not independently authenticated; 100 um data are pasted session text; the original zip containers are gone; the 5 um planar macro and the 5/25/100 um screenshots are missing.", "5 um and 100 um planar runs are PROVISIONAL; all conclusions inherit this.", "Native files with hashes; the missing macro (verifier script exists)."),
    ("The 100 um dose run was INCOMPATIBLE in benchmark_v7 (printed region_01 cuts) and is CONDITIONALLY COMPATIBLE only in a sensitivity analysis; the effective thresholds are identical in all reports but the report block may not reflect the final state; no production-cut convergence study exists (100 um range cuts in the 0.6 um layers).", "The 100 um dose rows are kept apart; four-thickness statements are labelled sensitivity.", "A run with correctly assigned fine cuts and a convergence series."),
    ("Alternative stopping power is additive and uses proxies: Xe for iodine (58 % of the perovskite mass), Si/Ar mean for sulfur, no phase/chemical effects; PSTAR compound tests show 3-22 % additivity deviations below 1 MeV; FTO approximated as SnO2.", "Dose error can be a few percent either way; the envelope bounds are not statistical.", "Compound-specific stopping data or measurements for iodine- and sulfur-bearing films."),
    ("The residual error after the change is systematic (0.2-3.7 % of the MULASSIS dose, i.e. 0.2-3.9 % of the model dose, up to 28 MC sigma) and unresolved; the Au dose at 5 um (+7.9 %) and the 10-50 keV spectral deficit (-67 to -75 %) are unexplained.", "The alternative model is closer, not exact; DDD and spectra are unchanged.", "Resolution of the MULASSIS low-energy behaviour (finer bins at Boundaries 2-3: new simulation, not run)."),
    ("CSDA physics: straight-ahead normal incidence, no straggling, scattering, delta electrons or secondaries; local deposition. Highland path-excess numbers are bounds with a formula not validated at these energies.", "Oblique path and straggling effects of order a few percent are not modelled.", "A transport model with scattering and straggling."),
    ("Environment: one-year AP9 'mean' trapped protons at the ISS, the omnidirectional fluence applied as a normal beam (factor 1.0); the integral and differential SPENVIS tables differ by 6-13 %; no solar protons, ions or electrons; AP9 versus AP-8 differences.", "Absolute doses and fluences are not flight predictions; only model-to-model comparisons are supported.", "Angular transport with an omnidirectional source; worst-case and solar-proton environments (outside this study)."),
    ("DDD: forward-planar spectrum weighting, not an angle-dependent damage calculation; displacement thresholds uncertain (SRIM versus AIMD up to 3x for Pb and I); NIEL below 50 keV is a ZBL model-consistency check, not validated; no degradation relation.", "DDD levels uncertain by ~13 % (Ed set) and up to the 10-50 keV share (8-26 %); MC-vs-CSDA DDD percentages are robust to NIEL choice.", "Experimental NIEL or defect-yield data for the 2D-RP material."),
    ("No scientifically justified radiation-tolerance criterion for (ThMA)2(MA)2Pb3I10; the literature search was limited by publisher access.", "No thickness can be declared optimal; the decision analysis uses hypothetical limits.", "Proton irradiation of the actual stack with measured J-V and defect spectroscopy."),
    ("Decision analysis: three (four) tested thicknesses only; windows depend on the dose values at those thicknesses; discrete choice.", "The 39.19 -> 4.35 Gy numbers do not generalise to other thickness sets.", "More thicknesses (new MULASSIS runs)."),
    ("Source verification gaps: the ESA MULASSIS manual page and the MULASSIS source were not reachable; the Kareem and Thaban PDF is not in the repository (values from the project record); ICRU 49, ZBL, Lindhard, Messenger were not read.", "Boundary convention and some inputs are verified indirectly only.", "Read the manual and the paper PDF; cite primary sources."),
    ("Novelty not assessed: PSTAR-based stopping tables and Bragg additivity are standard methods; no survey of prior comparisons of CSDA with Monte Carlo shielding was done.", "No novelty claim can be made.", "A literature survey."),
]
for i, (a_, b_, c_) in enumerate(lims, 1):
    Lm.append(f"| {i} | {a_} | {b_} | {c_} |")
Lm.append(f"\nClaim audit counts: PLAUSIBLE_UNCONFIRMED {int((A.classification == 'PLAUSIBLE_UNCONFIRMED').sum())}, UNRESOLVED {int((A.classification == 'UNRESOLVED').sum())} (see `SCIENTIFIC_CLAIM_AUDIT.csv`).\n")
(TA / "RESEARCH_LIMITATIONS.md").write_text("\n".join(Lm), encoding="utf-8")

# ============================================================================================================================ protocol
Pr = ["# Independent validation protocol (proposal only)\n",
      "**Nothing in this protocol has been run.** No simulation was launched in this phase, and no prediction has been registered. The purpose is to turn the retrospective benchmark into an independent predictive test of the alternative model (and of the original model) and to establish how far the result generalises.\n",
      "## 1. Principles\n",
      "1. Predictions are produced by a frozen model and fixed before any reference result for the new cases exists; they are not adjusted afterwards.\n2. Acceptance metrics and criteria are written down in the registration file before the reference runs, and justified by the statistical error of the reference and by the stopping-power envelope, not by the observed agreement.\n3. All outcomes are reported, including failures; no case is dropped after the fact.\n"
      "4. Agreement of two simulations is not validation of the physics: the protocol includes a second code and measurements.\n",
      "## 2. Freeze\n",
      "- Record SHA-256 of `src/`, `diagnostics/benchmark_v8/model/`, both configuration files, the stopping tables, `data/spenvis/protons_integral.dat` and the NIEL tables (`diagnostics/benchmark_v8/tables/preservation_manifest.sha256` is the starting point; extend it to the v8 model tables).\n- Tag the freeze with a date and have it countersigned (supervisor e-mail or an OSF/Zenodo registration) so that the timestamp is independent of the author.\n",
      "## 3. Registered predictions (before the reference runs)\n",
      "- **Unseen coverglass thicknesses (suggested; none was simulated with MULASSIS):** 10, 15, 35, 75 and 150 um, spanning and extending the tested set {5, 25, 50, 100} um; at least two inside the tested range (interpolation) and one outside (extrapolation). Choose them before looking at any further result.\n"
      "- **Configuration variations not used in development:** perovskite thickness 0.45 um (the SCAPS starting value in the reference paper) and 0.8 um; the reversed irradiation direction of the reference paper (Au side first with a cover glass); a different cover material (for example a sapphire or silicone layer) to test the stopping-power treatment on a material outside the development set.\n"
      "- **Quantities:** transmitted forward fluence at the perovskite entrance, transmission T, mean transmitted energy, spectral errors by region (<0.1, 0.1-5, >5 MeV), dose in every layer, forward-planar DDD, and the hypothetical-limit decision intervals, each for the original and the alternative model and the stopping-power envelope.\n"
      "- **Registration file:** one CSV with columns `case_id, thickness_um, stack_variant, quantity, model, predicted_value, envelope_low, envelope_high, pre_specified_metric, pre_specified_criterion, code_hash, registration_timestamp, registered_by`, hashed (SHA-256) and deposited before step 4.\n"
      "- **Criteria (to be set in the registration, with this logic):** for each quantity, agreement is declared when |model - reference| <= max(k sigma_MC, envelope half-width), with k and the envelope fixed in advance; report also the signed errors and the standardised residuals; additionally pre-specify that the dose-limit disagreement width of the alternative model must not exceed that of the original model for the unseen set.\n",
      "## 4. Reference runs (new MULASSIS simulations: to be done by the user later)\n",
      "- Configuration identical to the registered case, produced from the same macro generator, with native files, reports and screenshots archived with SHA-256 immediately; no recovered or pasted text.\n- At least 1e7 histories (so that the dose statistical error of every layer is well below the envelope), three independent seeds to estimate the run-to-run scatter, and the same bin structure.\n"
      "- Scoring at every internal boundary (1 to 8) so that the low-energy deficit and the Au dose can be traced, and both planar and omnidirectional fluence.\n- **Production-cut convergence checks:** correct region assignment so that the intended thresholds apply to the layers (the reports must print the layer materials under the intended region), then a series of range cuts (for example 1 um, 100 nm, 10 nm) and step limits, until the layer doses change by less than their statistical error.\n"
      "- **Material-definition control:** the same stack with materials defined so that Geant4 uses NIST/PSTAR data (NIST names or chemical formulas) versus user-defined materials, to test the elemental-ICRU49 hypothesis for the 1-2 % fluence deficit and the Au gap.\n",
      "## 5. Independent stopping-power and transport evidence\n",
      "- A second transport or stopping-power source not derived from PSTAR/ICRU49 tables: SRIM/TRIM (ranges, transmission, energy loss), a Geant4 run with a different EM constructor (for example the option-4 or Livermore constructor, which include nuclear stopping), and, where available, FLUKA, PHITS or MCNP; the same registered quantities are extracted from each.\n"
      "- Compound-specific data: stopping power of iodine- and sulfur-containing compounds (to replace the Xe and Si/Ar proxies), for example from published measurements or from a calculation with an independent method, with its own uncertainty.\n",
      "## 6. Experimental validation requirements\n",
      "- Proton energy-loss and transmission measurements through thin films of the stack materials (SiO2 foils of known areal density, Au and carbon films, a perovskite film) at 0.3-3 MeV and 5-20 MeV with a silicon detector or magnetic spectrometer; compare the transmitted spectra and mean energy with the models.\n- Absorbed-dose measurements in thin layers (thin-film dosimeters) behind coverglass of two thicknesses, with calibrated beam fluence, to test the dose predictions.\n"
      "- Defect and device response of the actual stack versus proton fluence at 0.05-0.15 MeV (as recommended in the verified literature) with J-V and defect spectroscopy: this is the only route to a scientifically justified tolerance criterion and is independent of the transport comparison.\n",
      "## 7. Evaluation and reporting\n",
      "1. Compute the registered metrics for every case; no re-fitting, no model change after the reference results are known.\n2. Report for each quantity the signed error, the error in MC sigma, whether the reference lies inside the envelope, and the change in the decision-window width between the models.\n3. Classify the outcome per quantity as **independent predictive agreement**, **disagreement**, or **inconclusive** (reference statistics insufficient), and state which cases were interpolations and which extrapolations.\n"
      "4. A model change made after the results (for example to explain a failure) is a new model and needs a new registration cycle.\n",
      "## 8. Stop rules and interpretation\n",
      "- If the alternative model does not beat the original on the unseen set under the registered criteria, report that the benchmark improvement did not generalise.\n- Only if the registered criteria are met on the unseen thicknesses, the second code and the measurements, may the model be described as independently validated for the tested range; even then, it is limited to protons, normal incidence, the ISS-type spectrum and the stacks tested.\n"
      "- Extension to other environments or particle species requires its own protocol and is outside this one.\n",
      "## 9. Template of the prediction/outcome record (empty)\n",
      "| case_id | thickness (um) | quantity | model | predicted | envelope low | envelope high | criterion (pre-registered) | reference value | reference error | outcome |\n|---|---|---|---|---|---|---|---|---|---|---|\n| (to be filled before the reference runs) | | | | | | | | | | |\n",
      f"## 10. Why this is needed\nThe present results already show the limits of the retrospective evidence: the residual dose error of the alternative model is still {abs(IMP.loc[5, 'alternative_error_in_MC_sigma']):.0f} MULASSIS sigma at 5 um, and the total width of the hypothetical decision-disagreement ranges is {DW.iloc[0].total_width_Gy:.2f} -> {DW.iloc[1].total_width_Gy:.2f} Gy for the three cases already examined. Only an independent test can show whether the improvement is general.\n"]
(TA / "INDEPENDENT_VALIDATION_PROTOCOL.md").write_text("\n".join(Pr), encoding="utf-8")
print("missing references in the outline:", sorted(set(missing)) or "none")
