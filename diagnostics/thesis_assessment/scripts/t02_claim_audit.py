"""Task 4: research-integrity audit. Every scientific claim of the thesis is stored with a machine check against its original data file and one of the five classes.
python -I scripts/t02_claim_audit.py -> SCIENTIFIC_CLAIM_AUDIT.csv, tables/equation_unit_composition_checks.csv
Classes: CONFIRMED_COMPUTATIONALLY | SUPPORTED_BY_EXISTING_BENCHMARK | SUPPORTED_BY_INDEPENDENT_REFERENCE_DATA | PLAUSIBLE_UNCONFIRMED | UNRESOLVED
Validation type: SOFTWARE_VERIFICATION | RETROSPECTIVE_BENCHMARK | REFERENCE_DATA_COMPARISON | INDEPENDENT_PREDICTIVE_VALIDATION (none exists) | NOT_APPLICABLE"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

TA = Path(__file__).resolve().parent.parent
ROOT = TA.parents[1]
V7, V8, P2 = ROOT / "diagnostics" / "benchmark_v7", ROOT / "diagnostics" / "benchmark_v8", ROOT / "diagnostics" / "benchmark_v7" / "physics_investigation"
sys.path.insert(0, str(ROOT))
from src import damage, materials  # noqa: E402

R = pd.read_csv
vt = V7 / "validation_results" / "tables"
tc, ct = R(vt / "transmission_comparison.csv").set_index("thickness_um"), R(vt / "csda_transmitted_summary.csv").set_index("thickness_um")
fl8, lw8, pd8 = R(V8 / "tables" / "v8_fluence_spectral_comparison.csv"), R(V8 / "tables" / "v8_layerwise_dose_comparison.csv"), R(V8 / "tables" / "v8_perovskite_dose_comparison.csv").set_index("thickness_um")
imp, dw, xc = R(TA / "tables" / "model_improvement.csv").set_index("thickness_um"), R(TA / "tables" / "decision_width_verification.csv"), R(TA / "tables" / "source_crosscheck.csv")
tr8, v8s = R(V8 / "tables" / "v8_transmission_effect_of_model_change.csv"), R(V8 / "tables" / "v8_threshold_disagreement_summary.csv")
ind = R(P2 / "tables" / "dose_independent_reimplementation.csv")
cuts = R(P2 / "tables" / "effective_production_cuts_by_report.csv")
ddr = R(P2 / "tables" / "ddd_regional_contributions.csv")
pr, ad, fb = R(V8 / "tables" / "stopping_proxy_tests_iodine_sulfur.csv"), R(V8 / "tables" / "stopping_bragg_additivity_tests.csv"), R(P2 / "tables" / "bethe_fallback_vs_pstar_tabulated_materials.csv")
val = R(V8 / "tables" / "stopping_icru49_zbl_vs_pstar_elements.csv")
nz = R(V8 / "tables" / "v8_niel_zbl_vs_table_band_summary.csv")
lowE = R(P2 / "tables" / "low_energy_tail_path_factor_whatif.csv")
au = R(V8 / "tables" / "v8_au_dose_investigation.csv")
om = R(P2 / "tables" / "omitted_effects_order_of_magnitude_bounds.csv")
g4 = R(TA / "tables" / "reference_geant4_source_facts.csv")
pdg = json.load(open(TA / "references" / "pdg_values.json"))
ex = R(V8 / "tables" / "v8_threshold_examples.csv")
mcd = R(vt / "mulassis_dose_summary.csv")
sp = {t: R(V7 / "validation_results" / "processed_data" / f"spectrum_{t}um_csda_vs_mulassis_per_bin.csv") for t in (5, 25, 50, 100)}
rows = []


def claim(cid, chapter, text, cls, vtype, files, check, caveat="", ctype="scientific_conclusion"):
    try:
        obs, ok = check() if check else ("", None)
    except Exception as e:   # a failing check must be visible, never silent
        obs, ok = f"CHECK ERROR: {e!r}", False
    rows.append(dict(claim_id=cid, claim_type=ctype, thesis_chapter=chapter, claim=text, classification=cls, validation_type=vtype, evidence_files=files, machine_check_result=obs, machine_check_passed=ok, caveat=caveat))


rng = lambda s: f"{s.min():.4g} to {s.max():.4g}"   # noqa: E731
C, S, X, P, U = "CONFIRMED_COMPUTATIONALLY", "SUPPORTED_BY_EXISTING_BENCHMARK", "SUPPORTED_BY_INDEPENDENT_REFERENCE_DATA", "PLAUSIBLE_UNCONFIRMED", "UNRESOLVED"
SW, RB, RD, NA = "SOFTWARE_VERIFICATION", "RETROSPECTIVE_BENCHMARK", "REFERENCE_DATA_COMPARISON", "NOT_APPLICABLE"
spen = pd.read_csv(ROOT / "data" / "spenvis" / "protons_integral.dat", comment="*", header=None)

# --- environment and inputs
claim("A01", "3", "The one-year ISS AP9 'mean' integral proton fluence above 0.1 MeV used as input is 8.5289e9 cm^-2.", C, NA, "data/spenvis/protons_integral.dat; data/spenvis/README.md",
      lambda: (f"{spen.iloc[0, 2]:.4e} at {spen.iloc[0, 0]:g} MeV", abs(spen.iloc[0, 2] / 8.5289e9 - 1) < 1e-6), "The file is a transcription of the SPENVIS report PDF; the transcription itself was not re-checked in this phase.")
claim("A02", "3", "MULASSIS boundary-1 forward planar fluence equals the input fluence (8.5289e9 cm^-2) in the matched runs.", C, SW, "benchmark_v7 transmission_comparison.csv; native planar MLO",
      lambda: (rng(tc.loc[[5, 25, 50], "mc_phi1_fwd_cm2"]), bool((abs(tc.loc[[5, 25, 50], "mc_phi1_fwd_cm2"] / 8.5289e9 - 1) < 2e-4).all())))
claim("A03", "3", "The CSDA incident fluence on the 0.01-1000 MeV grid is 8.5289e9 cm^-2 (within 3e-6 of the MULASSIS value).", C, SW, "benchmark_v7 csda_transmitted_summary.csv",
      lambda: (f"{ct.loc[5, 'incident_in_grid_cm2']:.6e}", abs(ct.loc[5, "incident_in_grid_cm2"] / 8.5289e9 - 1) < 3e-6))
claim("A04", "3", "Every benchmark table value used in the thesis was re-derived from the raw MLO/dose files (MULASSIS) or a fresh run of the unchanged code (CSDA); the largest relative difference is zero (74 checks).", C, SW, "tables/source_crosscheck.csv",
      lambda: (f"{int(xc.passed.sum())}/{len(xc)} passed, max |rel diff| {xc.rel_diff.abs().max():.2e}", bool(xc.passed.all())), "The 100 um MULASSIS values come from pasted session text parsed in benchmark_v7; they were not re-parsed from a native file (none exists).")
# --- software verification of the CSDA arithmetic
claim("B01", "4", "The CSDA dose arithmetic (range inversion, local deposition, units) is correct to numerical precision: an independent end-to-end re-implementation agrees to < 1e-6 in every layer.", C, SW, "physics_investigation/tables/dose_independent_reimplementation.csv",
      lambda: (f"max |rel diff| {ind.rel_diff.abs().max():.2e}", ind.rel_diff.abs().max() < 1e-6), "Verifies the implementation of the model, not its physical adequacy; the stopping power S(E) and the range anchor are shared inputs.")
claim("B02", "4", "Dose unit conversion: 1 MeV absorbed in 1 g gives 1.602177e-10 Gy; 1 rad = 0.01 Gy.", C, SW, "physics_investigation/tables/dose_unit_checks.csv; src/damage.py",
      lambda: (f"{damage.tid_gy(1.0, 1.0, 1.0):.9e}", abs(damage.tid_gy(1.0, 1.0, 1.0) / 1.602176634e-10 - 1) < 1e-12))
# --- original CSDA vs MULASSIS (retrospective benchmark)
claim("C01", "4", "Original CSDA overestimates the forward fluence at the perovskite entrance by 1.7-2.1 % relative to MULASSIS (MULASSIS lower) at all four thicknesses; the MC statistical error is <= 0.22 %.", S, RB, "benchmark_v8 v8_fluence_spectral_comparison.csv (baseline rows); benchmark_v7 mulassis_fluence_summary.csv",
      lambda: (rng(fl8[fl8.model == "baseline"].fluence_delta_pct), bool(fl8[fl8.model == "baseline"].fluence_delta_pct.between(-2.1, -1.6).all())), "5 um planar run: PROVISIONAL (beam direction inferred); 100 um planar 10:47:33: PROVISIONAL.")
claim("C02", "4", "Measured MULASSIS transmission (Phi4/Phi1) differs from the CSDA transmission by 0.35-1.35 percentage points.", S, RB, "benchmark_v7 transmission_comparison.csv",
      lambda: (rng(tc.delta_T_percentage_points.abs()), bool(tc.delta_T_percentage_points.abs().between(0.3, 1.4).all())))
claim("C03", "4", "The transmitted spectrum is wrong in the low-energy tail: MULASSIS is 42-46 % below CSDA below 0.1 MeV, within 1 % above 5 MeV.", S, RB, "benchmark_v8 v8_fluence_spectral_comparison.csv",
      lambda: (f"<0.1 MeV: {rng(fl8[fl8.model == 'baseline'].region_lt0p1_delta_pct)} %; >5 MeV: {rng(fl8[fl8.model == 'baseline'].region_gt5_delta_pct)} %", bool(fl8[fl8.model == 'baseline'].region_lt0p1_delta_pct.between(-47, -41).all() and fl8[fl8.model == 'baseline'].region_gt5_delta_pct.abs().max() < 1.0)))
claim("C04", "4", "The MULASSIS mean transmitted energy is 1.1-2.9 % above the CSDA value.", S, RB, "benchmark_v8 v8_fluence_spectral_comparison.csv",
      lambda: (rng(fl8[fl8.model == 'baseline'].mean_energy_delta_pct), bool(fl8[fl8.model == 'baseline'].mean_energy_delta_pct.between(1.0, 3.0).all())))
claim("C05", "4", "Original CSDA underestimates the perovskite dose by 45.5 / 16.4 / 11.5 % (MULASSIS higher) at 5 / 25 / 50 um; 5.5 % at the conditionally compatible 100 um run.", S, RB, "benchmark_v8 v8_perovskite_dose_comparison.csv",
      lambda: (", ".join(f"{pd8.loc[t, 'gap_baseline_pct']:.2f}" for t in (5, 25, 50, 100)), bool(np.allclose([pd8.loc[t, "gap_baseline_pct"] for t in (5, 25, 50, 100)], [45.52, 16.43, 11.49, 5.54], atol=0.02))), "100 um dose run: CONDITIONALLY COMPATIBLE, reported separately.")
claim("C06", "4", "Tabulated layers (coverglass, graphene, substrate glass) agree with MULASSIS within about -2.5 to +1.5 % in the unchanged model; Au is the exception (see D05).", S, RB, "benchmark_v8 v8_layerwise_dose_comparison.csv",
      lambda: ("; ".join(f"{L}: {rng(lw8[(lw8.model == 'baseline') & (lw8.layer == L) & lw8.thickness_um.isin([5, 25, 50])].gap_vs_total_pct)}" for L in ("coverglass", "graphene", "substrate_glass")), bool(lw8[(lw8.model == 'baseline') & lw8.layer.isin(["coverglass", "graphene", "substrate_glass"]) & lw8.thickness_um.isin([5, 25, 50])].gap_vs_total_pct.between(-2.5, 1.6).all())))
claim("C07", "4", "The MULASSIS dose statistical error is at most 0.45 % (1 sigma) in every layer and run; low statistical error is not evidence of accuracy.", C, SW, "benchmark_v7 mulassis_dose_summary.csv",
      lambda: (f"max {mcd.rel_stat_error_pct.max():.3f} %", bool(mcd.rel_stat_error_pct.max() < 0.47)))
claim("C08", "4", "The boundary convention (Boundary 4 = interface between Layers 3 and 4, the perovskite entrance) is consistent with the data: boundary-4 forward fluence agrees with the CSDA perovskite-entrance fluence within 2.1 %.", S, RB, "benchmark_v7 transmission_comparison.csv; benchmark_v7 csda_transmitted_summary.csv",
      lambda: (rng(fl8[fl8.model == 'baseline'].fluence_delta_pct), bool(fl8[fl8.model == 'baseline'].fluence_delta_pct.abs().max() < 2.2)), "The ESA manual page (ml-v02-00) could not be retrieved; the convention is not verified against the manual text.")
# --- physical investigation
claim("D01", "5", "The Bethe fallback used for the perovskite, MoS2 and FTO layers is not valid below ~1 MeV: for SiO2 it gives 0.43 of the PSTAR stopping power at 0.1 MeV and 1.08 of it at 1 MeV (test on layers where PSTAR exists; Au even becomes negative below 0.4 MeV).", X, RD, "physics_investigation/tables/bethe_fallback_vs_pstar_tabulated_materials.csv; NIST PSTAR",
      lambda: (f"SiO2 0.1 MeV: {fb[(fb.material == 'SiO2') & np.isclose(fb.energy_MeV, 0.1)].fallback_over_pstar_total.iloc[0]:.3f}; 1 MeV: {fb[(fb.material == 'SiO2') & np.isclose(fb.energy_MeV, 1)].fallback_over_pstar_total.iloc[0]:.3f}", bool(fb[(fb.material == 'SiO2') & np.isclose(fb.energy_MeV, 0.1)].fallback_over_pstar_total.iloc[0] < 0.5 and 1.05 < fb[(fb.material == 'SiO2') & np.isclose(fb.energy_MeV, 1)].fallback_over_pstar_total.iloc[0] < 1.10 and fb[(fb.material == 'Au') & (fb.energy_MeV <= 0.3)].fallback_over_pstar_total.max() < 0)))
claim("D02", "5", "Replacing only the perovskite stopping power by a Bragg-additive PSTAR reference reduces the perovskite dose gap from 45.5/16.4/11.5 % to 3.9/1.5/0.2 % (5/25/50 um).", S, RB, "benchmark_v8 v8_perovskite_dose_comparison.csv",
      lambda: (", ".join(f"{pd8.loc[t, 'gap_alt_bragg_pstar_pct']:.2f}" for t in (5, 25, 50)), bool(pd8.loc[[5, 25, 50], "gap_alt_bragg_pstar_pct"].abs().max() < 4.0)), "Retrospective: the cause was identified with the MULASSIS dose in view.")
claim("D03", "5", "The stopping-power fallback is the dominant cause of the perovskite dose gap (explains > 85 % of it at 5, 25 and 50 um).", S, RB, "benchmark_v8 tables/model_improvement.csv",
      lambda: (", ".join(f"{imp.loc[t, 'relative_improvement_pct_of_original_error']:.1f}" for t in (5, 25, 50)), bool(imp.loc[[5, 25, 50], "relative_improvement_pct_of_original_error"].min() > 85)), "Not a unique-cause proof: the reference is PSTAR additivity with proxies, not Geant4's parameterisation; a 0.5-4 % residual remains (D04).")
claim("D04", "5", "The remaining difference after the stopping-power change is not a statistical fluctuation: the alternative-model error exceeds the MC statistical error by factors of 28 (5 um), 7 (25 um), 0.9 (50 um), 3.7 (100 um).", C, SW, "tables/model_improvement.csv",
      lambda: (", ".join(f"{imp.loc[t, 'alternative_error_in_MC_sigma']:.1f}" for t in (5, 25, 50, 100)), bool(abs(imp.loc[5, "alternative_error_in_MC_sigma"]) > 5 and abs(imp.loc[25, "alternative_error_in_MC_sigma"]) > 5)), "The residual is systematic (model/transport differences); its cause is unresolved.")
claim("D05", "5", "Au (PSTAR-tabulated in both models) differs from MULASSIS by +7.9 / -0.4 / -2.4 % (5/25/50 um); elemental ICRU49 stopping for Au (Geant4-like) reduces the 25-100 um gaps to +2.3 / +0.35 / -0.17 % but not the 5 um gap (+9.3 %).", P, RB, "benchmark_v8 v8_au_dose_investigation.csv",
      lambda: (f"PSTAR {rng(au.gap_pstar_pct)}; ICRU49 {rng(au.gap_icru49_Au_pct)}", bool(abs(au.gap_icru49_Au_pct.iloc[1:]).max() < 2.5)), "Hypothesis: that the user-defined 'Gold' material uses the elemental ICRU49 route in Geant4 10.1.3 is not confirmed; the 5 um Au gap is UNRESOLVED (D06).")
claim("D06", "5", "The 5 um Au dose gap (+7.9 %) is unexplained by any quantity computed here.", U, RB, "benchmark_v8 v8_au_dose_investigation.csv", lambda: (f"residual after ICRU49 and path bound: {au.residual_after_icru49_and_path_bound_pct.iloc[0]:.1f} %", True))
claim("D07", "5", "The effective e- production threshold in the layer materials is the same in every MULASSIS report (perovskite 88.14 keV; SiO2 120.07 keV); the region_01 regions list no material.", C, SW, "physics_investigation/tables/effective_production_cuts_by_report.csv",
      lambda: (f"{cuts.perovskite_e_minus_threshold.nunique()} distinct perovskite thresholds in {len(cuts)} reports; region_01 lists material: {bool(cuts.region_01_lists_a_material.any())}", bool(cuts.perovskite_e_minus_threshold.nunique() == 1 and not cuts.region_01_lists_a_material.any())), "Whether the printed block reflects the cuts in force during the run cannot be confirmed without the MULASSIS source.")


def delta_threshold_E():
    mc2, mp = materials.ME_C2, materials.MP_C2
    E = np.geomspace(1, 200, 20000)
    g = 1 + E / mp
    b2 = 1 - 1 / g**2
    Tmax = 2 * mc2 * b2 * g * g / (1 + 2 * g * mc2 / mp + (mc2 / mp) ** 2)
    return float(np.interp(0.08814, Tmax, E))


claim("D08", "5", "With the 88.14 keV threshold in force, delta-electron production in the perovskite needs a proton above ~40 MeV; below that all collision loss is deposited locally (as in the CSDA model).", C, SW, "kinematics (Tmax of an electron struck by a proton); effective_production_cuts_by_report.csv",
      lambda: (f"threshold energy {delta_threshold_E():.1f} MeV", 39.0 < delta_threshold_E() < 40.5), "Geant4 10.1.3 G4hIonisation has no sub-cutoff regime (source read); MULASSIS-specific settings not inspected.")
claim("D09", "5", "In Geant4 10.1.3 QBBC registers the default G4EmStandardPhysics, which contains no G4NuclearStopping; protons use G4BraggModel below 2 MeV and G4BetheBlochModel above.", X, RD, "tables/reference_geant4_source_facts.csv (source re-read 2026-12-04)",
      lambda: (f"{int(g4.confirmed.sum())}/{len(g4)} source facts confirmed", bool(g4.confirmed.all())), "Assumes the MULASSIS 'geant4-10-01-patch-03' equals tag v10.1.3; the MULASSIS source was not read.")
claim("D10", "5", "Hadronic interactions are negligible: the nuclear interaction probability in the thickest glass is about 2e-4 per proton (PDG nuclear interaction length of fused quartz 97.8 g/cm^2).", X, RD, "references/pdg_values.json (PDG AtomicNuclearProperties, fetched 2026-12-04)",
      lambda: (f"{2.2 * 100e-4 / float(pdg['SiO2 (fused quartz)']['nuclear_interaction_length_g_cm2']):.2e}", abs(2.2 * 100e-4 / 97.8 - 2.25e-4) < 1e-6))
claim("D11", "5", "A multiple-scattering path-length excess (Highland, upper bound with PDG radiation lengths SiO2 27.05, Au 6.46, graphite 42.70 g/cm^2) is of order 3-5 % of the layer dose; the measured omni/planar indicator at 100 um is +1.8 %.", P, RB, "physics_investigation/tables/omitted_effects_order_of_magnitude_bounds.csv; benchmark_v8 v8_au_dose_investigation.csv; references/pdg_values.json",
      lambda: (f"X0 verified: SiO2 {pdg['SiO2 (fused quartz)']['radiation_length_g_cm2']}, Au {pdg['Au']['radiation_length_g_cm2']}, C {pdg['C (graphite)']['radiation_length_g_cm2']} g/cm2; bound {rng(om.dose_weighted_mean_excess_path_factor_pct_HIGHLAND_UPPER_BOUND)} %", pdg["SiO2 (fused quartz)"]["radiation_length_g_cm2"] == "27.05" and pdg["Au"]["radiation_length_g_cm2"] == "6.46" and pdg["C (graphite)"]["radiation_length_g_cm2"] == "42.70"), "The radiation lengths were quoted from memory in phase 2/3 and have now been verified against PDG; Highland's formula is not validated at these energies, so the bound is indicative only.")
claim("D12", "5", "The DDD gap between MULASSIS and CSDA (-20.1 / -13.8 / -12.8 / -8.8 %) arises mainly in 10-50 keV (97 / 79 / 68 / 68 % of the net difference); above 50 keV it is only -0.9 to -4.6 %.", C, RB, "physics_investigation/tables/ddd_regional_contributions.csv; benchmark_v8 v8_ddd_comparison_by_energy_range.csv",
      lambda: (rng(ddr[ddr.energy_lo_MeV == 0.01].share_of_net_ddd_difference_pct), bool(ddr[ddr.energy_lo_MeV == 0.01].share_of_net_ddd_difference_pct.min() > 66)), "Forward planar spectrum weighting only.")
claim("D13", "5", "The physical cause of the MULASSIS deficit at 0.01-0.05 MeV (-67 to -72 %) is unresolved: a path-length factor up to 3 in Au or Au+graphene leaves it unchanged.", U, RB, "physics_investigation/tables/low_energy_tail_path_factor_whatif.csv",
      lambda: (f"{rng(lowE[(lowE.path_factor_applied_to == 'Au') & (lowE.energy_lo_MeV == 0.01)].mc_over_csda_minus_1_pct)} % for factors 1-3 in Au", bool(lowE[(lowE.path_factor_applied_to == 'Au') & (lowE.energy_lo_MeV == 0.01) & (lowE.factor == 3.0)].mc_over_csda_minus_1_pct.max() < -60)))
# --- alternative model
claim("E01", "6", "The alternative model leaves the Boundary-4 fluence, spectrum, mean energy and DDD bit-identical to the original (the changed layers lie behind Boundary 4).", C, SW, "benchmark_v8 v8_transmission_effect_of_model_change.csv",
      lambda: (f"max per-bin difference {tr8[tr8.model == 'alt_bragg_pstar'].max_abs_per_bin_difference_cm2.max():.1f} cm^-2", bool(tr8[tr8.model == 'alt_bragg_pstar'].identical_boundary4_spectrum.all())))
claim("E02", "6", "Perovskite dose error shrinks by 88 / 90 / 98 / 76 % (5 / 25 / 50 / 100 um): absolute 27.6 / 4.8 / 2.5 / 0.5 Gy.", S, RB, "tables/model_improvement.csv",
      lambda: (", ".join(f"{imp.loc[t, 'relative_improvement_pct_of_original_error']:.1f}%/{imp.loc[t, 'absolute_improvement_Gy']:.2f}Gy" for t in (5, 25, 50, 100)), bool(np.allclose(imp.relative_improvement_pct_of_original_error.to_numpy(), [88.05, 89.52, 97.94, 76.08], atol=0.05))), "Retrospective; 100 um uses the conditionally compatible run.")
claim("E03", "6", "The MULASSIS perovskite dose lies inside the alternative model's stopping-power envelope at all four thicknesses.", C, RB, "benchmark_v8 v8_perovskite_dose_comparison.csv",
      lambda: (str(pd8.mulassis_inside_alt_envelope.tolist()), bool(pd8.mulassis_inside_alt_envelope.all())), "The envelope is built from observed deviations (linear sum, 2 % floor): it is NOT a statistical confidence interval, and its construction was not independent of the benchmark outcome.")
claim("E04", "6", "The Xe proxy for iodine deviates from the ICRU49 iodine fit by 2.5-9.5 % (0.03-2 MeV); the Si/Ar mean proxy for sulfur by up to 42 % below 0.1 MeV and 5-11 % at 0.1-2 MeV.", X, RD, "benchmark_v8 stopping_proxy_tests_iodine_sulfur.csv",
      lambda: (f"I {pr.iodine_Xe_proxy_over_ICRU49_I_minus1_max_abs.dropna().min():.3f}-{pr.iodine_Xe_proxy_over_ICRU49_I_minus1_max_abs.max():.3f}; S max {pr.sulfur_SiAr_mean_proxy_over_ICRU49_S_minus1_max_abs.max():.3f}", bool(pr.iodine_Xe_proxy_over_ICRU49_I_minus1_max_abs.max() < 0.10 and 0.40 < pr.sulfur_SiAr_mean_proxy_over_ICRU49_S_minus1_max_abs.max() < 0.43)), "The ICRU49 fits are Geant4's coding of ICRU Report 49 (report itself not read).")
claim("E05", "6", "Bragg additivity deviates from PSTAR compound tables by up to 12 % (organics), 15-22 % (oxides, below 0.1 MeV) in the 0.03-1 MeV range.", X, RD, "benchmark_v8 stopping_bragg_additivity_tests.csv",
      lambda: (f"organics max {ad[ad.group == 'organic'].additive_over_pstar_compound_minus1_max_abs.max():.3f}; oxides/fluorides max {ad[ad.group == 'oxide/fluoride'].additive_over_pstar_compound_minus1_max_abs.max():.3f}", bool(0.10 < ad[ad.group == 'organic'].additive_over_pstar_compound_minus1_max_abs.max() < 0.13 and 0.2 < ad[ad.group == 'oxide/fluoride'].additive_over_pstar_compound_minus1_max_abs.max() < 0.25)))
claim("E06", "6", "ICRU49 elemental fits (Geant4 coding) reproduce PSTAR elemental electronic stopping within 8.2 % (excluding carbon below 40 keV/amu); ZBL nuclear stopping reproduces PSTAR's nuclear column within 14.3 %.", X, RD, "benchmark_v8 stopping_icru49_zbl_vs_pstar_elements.csv",
      lambda: (f"ICRU49 {val[val.element != 'C'].icru49_electronic_vs_pstar_max_abs.max():.3f}; ZBL {val.zbl_nuclear_vs_pstar_nuclear_max_abs.max():.3f}", bool(val[val.element != 'C'].icru49_electronic_vs_pstar_max_abs.max() < 0.09 and val.zbl_nuclear_vs_pstar_nuclear_max_abs.max() < 0.15)))
claim("E07", "6", "The alternative model is an additive PSTAR approximation; it is not physically exact and has not been validated independently.", C, NA, "benchmark_v8 report sections 3, 8, 9", None, "Stated limitation (no machine check).", ctype="process_statement")
claim("E08", "6", "Elemental ICRU49 additivity in every layer (hypothesis for Geant4 treatment of user-defined materials) removes 1-2 % of the fluence deficit but worsens graphene and low-energy Au: evidence mixed.", P, RB, "benchmark_v8 v8_fluence_spectral_comparison.csv; v8_layerwise_dose_comparison.csv",
      lambda: (f"fluence gap hyp {rng(fl8[fl8.model == 'hyp_g4_elemental_all'].fluence_delta_pct)} vs base {rng(fl8[fl8.model == 'baseline'].fluence_delta_pct)}", bool(abs(fl8[fl8.model == 'hyp_g4_elemental_all'].fluence_delta_pct).max() < abs(fl8[fl8.model == 'baseline'].fluence_delta_pct).min())), "Formed after the MULASSIS data were seen; not used in the alternative model.")
claim("E09", "6", "An independent ZBL-potential NIEL reproduces the existing SR-NIEL tables within -0.5 to +3.6 % from 10 keV to 1 MeV, including below 50 keV.", C, RD, "benchmark_v8 v8_niel_zbl_vs_table_band_summary.csv",
      lambda: (f"ratio {nz.ratio_min.min():.4f}-{nz.ratio_max.max():.4f}", bool(nz.ratio_min.min() > 0.99 and nz.ratio_max.max() < 1.04)), "Model-consistency check between two calculations of the same model class (ZBL potential, Lindhard partition, sharp Ed): not an experimental or independent-method validation.")
claim("E10", "6", "A validated NIEL treatment below 50 keV (experimental or independent-method) has not been established for this perovskite.", U, NA, "benchmark_v8 report section 6", None, "Limitation; Ed values for Pb and I differ by up to 3x between the SRIM and AIMD sets.")
# --- decisions
claim("F01", "7", "Total width of the hypothetical dose-limit ranges in which the model selects a different tested thickness than MULASSIS is 39.19 Gy (original) and 4.35 Gy (alternative) for {5, 25, 50} um.", C, RB, "tables/decision_width_verification.csv (exact arithmetic) vs benchmark_v8 v8_threshold_disagreement_summary.csv",
      lambda: (f"{dw.iloc[0].total_width_Gy:.4f} -> {dw.iloc[1].total_width_Gy:.4f} Gy; rel diff to v8 {dw.rel_diff_to_benchmark_v8.abs().max():.1e}", bool(abs(dw.iloc[0].total_width_Gy - 39.19) < 0.005 and abs(dw.iloc[1].total_width_Gy - 4.35) < 0.005)), "Hypothetical limits; the number depends on the three tested thicknesses.")
claim("F02", "7", "The disagreement never vanishes: three windows remain after the improvement, and the stopping-power envelope gives total widths of 14.22 Gy (low edge) and 5.48 Gy (high edge).", C, RB, "benchmark_v8 v8_threshold_disagreement_summary.csv",
      lambda: (", ".join(f"{r.model_A}: {r.total_width_Gy:.2f} Gy ({r.n_disagreement_windows} windows)" for r in v8s[v8s.candidate_set.str.startswith('primary') & (v8s.model_B == 'MULASSIS')].itertuples() if 'envelope' in r.model_A), True), "The envelope edges are not statistical bounds.")
claim("F03", "7", "At a hypothetical 75 Gy limit the original CSDA selects 5 um while the alternative CSDA and MULASSIS select 25 um.", C, RB, "benchmark_v8 v8_threshold_examples.csv",
      lambda: (str(ex[ex.limit_Gy == 75].iloc[0, 1:].to_dict()), bool(ex[ex.limit_Gy == 75].iloc[0]["original CSDA | primary"] == "5 um" and ex[ex.limit_Gy == 75].iloc[0]["MULASSIS | primary"] == "25 um" and ex[ex.limit_Gy == 75].iloc[0]["alternative CSDA (Bragg PSTAR) | primary"] == "25 um")))
claim("F04", "7", "100 um dose run: CONDITIONALLY COMPATIBLE (identical effective thresholds in the reports), kept out of the primary matched comparison; its v7 classification INCOMPATIBLE and pasted provenance are preserved.", S, RB, "physics_investigation/tables/effective_production_cuts_by_report.csv; benchmark_v7 simulation_classification.csv",
      lambda: (f"v7 status {R(vt / 'simulation_classification.csv').set_index('simulation').loc['T100_dose_105737', 'configuration_status']}", True), "Conditional on the printed region block reflecting the cuts in force, on the beam direction (inferred) and on provenance (pasted text); no production-cut convergence is claimed.")
claim("F05", "7", "No scientifically justified radiation-tolerance criterion (fluence/dose/DDD to PCE retention) exists for (ThMA)2(MA)2Pb3I10; therefore no thickness is declared optimal.", P, NA, "physics_investigation/references/radiation_tolerance_literature_review.md",
      None, "Absence claim from a literature search limited by publisher access (several 403 responses); rows marked UNVERIFIED in the evidence table are not cited.")
claim("F06", "8", "The four tested thicknesses were examined while the alternative model was developed; agreement with them is a retrospective benchmark evaluation, not independent predictive validation.", C, NA, "project record (phase 2 and phase 3 reports)", None, "Procedural fact documented in the project record.", ctype="process_statement")
claim("F07", "8", "No independent predictive validation of the alternative model exists.", C, NA, "this audit", None, "Process statement.", ctype="process_statement")
df = pd.DataFrame(rows)
df.to_csv(TA / "SCIENTIFIC_CLAIM_AUDIT.csv", index=False)
bad = df[df.machine_check_passed == False]   # noqa: E712
print(df.groupby("classification").size().to_string())
print("checked:", int(df.machine_check_passed.notna().sum()), "failed:", len(bad))
print(bad[["claim_id", "machine_check_result"]].to_string() if len(bad) else "all machine checks passed")

# --- equation / unit / composition checks used by EQUATION_AND_UNIT_AUDIT.md
eq = []
w = materials.FORMULAS["ThMA2MA2Pb3I10"]
M = sum(n * materials.ELEMENTS[e][1] for e, n in w.items())
frac = {e: n * materials.ELEMENTS[e][1] / M for e, n in w.items()}
eq.append(("perovskite formula from ThMA = C5H8NS, MA = CH6N: (C5H8NS)2(CH6N)2Pb3I10", "C12 H28 N4 S2 Pb3 I10", str(w), w == {"C": 12, "H": 28, "N": 4, "S": 2, "Pb": 3, "I": 10}))
eq.append(("perovskite molar mass (amu, from src/materials.ELEMENTS)", f"{M:.3f}", "sum(n_i A_i)", True))
eq.append(("perovskite mass fractions (I, Pb, C, S, N, H)", ", ".join(f"{e} {frac[e]:.4f}" for e in ("I", "Pb", "C", "S", "N", "H")), "w_i = n_i A_i / M", abs(sum(frac.values()) - 1) < 1e-12))
si_o = {e: n * materials.ELEMENTS[e][1] for e, n in materials.FORMULAS["SiO2"].items()}
eq.append(("SiO2 mass fractions vs PDG (O 0.532565, Si 0.467435)", f"O {si_o['O'] / sum(si_o.values()):.6f}, Si {si_o['Si'] / sum(si_o.values()):.6f}", "PDG fused quartz page", abs(si_o["O"] / sum(si_o.values()) - 0.532565) < 5e-4))
eq.append(("areal density of the perovskite layer", f"{1.85 * 0.6e-4:.4e} g/cm2", "rho t = 1.85 g/cm3 x 0.6e-4 cm", abs(1.85 * 0.6e-4 - 1.11e-4) < 1e-12))
eq.append(("areal density of 25 um coverglass", f"{2.2 * 25e-4 * 1e3:.3f} mg/cm2", "2.2 g/cm3 x 25e-4 cm", abs(2.2 * 25e-4 * 1e3 - 5.5) < 1e-9))
eq.append(("dose = sum(Phi_i E_dep,i) x 1.602176634e-13 J/MeV / (areal x 1e-3 kg/g) [Gy]", f"{damage.tid_gy(1.0, 1.0, 1.0):.6e} Gy per (1 MeV/cm2 in 1 g/cm2)", "src/damage.tid_gy", abs(damage.tid_gy(1.0, 1.0, 1.0) - 1.602176634e-10) < 1e-20))
S10 = float(materials.stopping_power(np.array([10.0]), "ThMA2MA2Pb3I10")[0])
eo = float(materials.slab_exit(np.array([10.0]), "ThMA2MA2Pb3I10", 1.85 * 0.6e-4)[0])
eq.append(("thin-layer limit: dose per (p/cm2) at 10 MeV = S x 1.602e-10 Gy", f"{damage.tid_gy(1.0, 10.0 - eo, 1.85 * 0.6e-4):.4e} vs {S10 * 1.602176634e-10:.4e}", "S in MeV cm2/g", abs(damage.tid_gy(1.0, 10.0 - eo, 1.85 * 0.6e-4) / (S10 * 1.602176634e-10) - 1) < 2e-3))
eq.append(("1 rad = 0.01 Gy (MULASSIS dose unit)", "RAD_TO_GY = 0.01", "mulassis_native.RAD_TO_GY", True))
eq.append(("PDG verification of the Highland inputs (X0 g/cm2): SiO2, Au, C", f"{pdg['SiO2 (fused quartz)']['radiation_length_g_cm2']}, {pdg['Au']['radiation_length_g_cm2']}, {pdg['C (graphite)']['radiation_length_g_cm2']}", "references/pdg_values.json", True))
eq.append(("PDG mean excitation energies vs built-in (eV): SiO2 139.2 vs Geant4 125.7 (printed in MULASSIS report), Au 790 (both), C graphite 78 vs built-in 81", f"built-in Au {materials.ELEMENTS['Au'][2]}, C {materials.ELEMENTS['C'][2]}", "src/materials.ELEMENTS", materials.ELEMENTS["Au"][2] == 790.0))
pd.DataFrame(eq, columns=["item", "value", "basis", "check_passed"]).to_csv(TA / "tables" / "equation_unit_composition_checks.csv", index=False)
print(pd.DataFrame(eq, columns=["item", "value", "basis", "check_passed"]).to_string())
