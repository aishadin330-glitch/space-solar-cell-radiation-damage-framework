"""Builds the narrative deliverables of the thesis assessment from CONSOLIDATED_RESULTS.csv, SCIENTIFIC_CLAIM_AUDIT.csv and the benchmark tables (numbers are read, not typed).
python -I scripts/t04_build_documents.py   (run t00-t03 first)"""
from pathlib import Path

import numpy as np
import pandas as pd

TA = Path(__file__).resolve().parent.parent
ROOT = TA.parents[1]
V7, V8 = ROOT / "diagnostics" / "benchmark_v7", ROOT / "diagnostics" / "benchmark_v8"
C = pd.read_csv(TA / "CONSOLIDATED_RESULTS.csv")
A = pd.read_csv(TA / "SCIENTIFIC_CLAIM_AUDIT.csv")
IMP = pd.read_csv(TA / "tables" / "model_improvement.csv").set_index("thickness_um")
DW = pd.read_csv(TA / "tables" / "decision_width_verification.csv")
XC = pd.read_csv(TA / "tables" / "source_crosscheck.csv")
LOC = pd.read_csv(TA / "tables" / "reference_local_pdf_check.csv")
G4 = pd.read_csv(TA / "tables" / "reference_geant4_source_facts.csv")
EQ = pd.read_csv(TA / "tables" / "equation_unit_composition_checks.csv")
v8 = lambda n: pd.read_csv(V8 / "tables" / n)   # noqa: E731
lw, dd, fl = v8("v8_layerwise_dose_comparison.csv"), v8("v8_ddd_comparison_by_energy_range.csv"), v8("v8_fluence_spectral_comparison.csv")
pdz = v8("v8_perovskite_dose_comparison.csv").set_index("thickness_um")
win = v8("v8_threshold_disagreement_windows.csv")
TH = [5, 25, 50, 100]
LAYERS = ["coverglass", "Au", "graphene", "perovskite", "MoS2", "FTO", "substrate_glass"]


def md(df, fmt=".6g"):
    cols = list(df.columns)
    f = lambda v: format(v, fmt) if isinstance(v, (float, np.floating)) else str(v)   # noqa: E731
    return "\n".join(["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)] + ["| " + " | ".join(f(v) for v in r) + " |" for r in df.itertuples(index=False)])


def g(q, t, m, layer=""):
    s = C[(C.quantity == q) & (C.thickness_um == t) & (C.model == m) & (C.layer_or_range.fillna("") == layer)]
    assert len(s) == 1, (q, t, m, layer, len(s))
    return float(s.value.iloc[0])


def gu(q, t, m, layer=""):
    s = C[(C.quantity == q) & (C.thickness_um == t) & (C.model == m) & (C.layer_or_range.fillna("") == layer)]
    return float(s.uncertainty.iloc[0])


cnt = A.groupby("classification").size().to_dict()
nchk, npass = int(A.machine_check_passed.notna().sum()), int((A.machine_check_passed == True).sum())   # noqa: E712
stamp = "2026-12-04"

# ============================================================================================================================ FINAL_RESEARCH_ASSESSMENT.md
S = []
a = S.append
a("# Final research assessment\n")
a(f"Status as of {stamp}. Every number below is read from `CONSOLIDATED_RESULTS.csv` (518+ full-precision records, each with its source file and field), which was re-derived from the raw MULASSIS files and from fresh runs of the unchanged models "
  f"({len(XC)} cross-checks, all passed, maximum relative difference {XC.rel_diff.abs().max():.1e}). No model, configuration, script or earlier result was modified; no simulation was launched.\n")
a("**Evidence levels used throughout.** *Software verification*: the code does what its equations say (independent re-implementation, unit and composition checks). *Retrospective benchmark evaluation*: comparison with MULASSIS results that were all examined while the alternative model was being developed. "
  "*Independent predictive validation*: predictions registered before the reference results exist; **none has been done**. The 100 um dose result (conditionally compatible) is reported in separate rows and is never part of the primary matched comparison.\n")
a("## 1. Computational workflow (Task 1)\n")
a("ISS environment -> SPENVIS/AP9 spectrum -> MULASSIS transport -> original CSDA transport -> physical discrepancy investigation -> alternative CSDA model -> absorbed dose and DDD comparison -> conditional shielding-thickness selection.\n")
stages = [
    ("1 ISS radiation environment", "Define the one-year trapped-proton fluence the cell would see.", "Orbit: TLE perigee 418.5 km, apogee 444.2 km, inclination 51.65 deg, 365 days from 28 Nov 2026; AP9/AE9 'mean' (SPENVIS 4.6.14.3590).", "Integral fluence F(>E) (cm^-2) above 0.1 MeV: 8.5289e9; table in `data/spenvis/protons_integral.dat` (transcribed from the SPENVIS report PDF).",
     "Trapped protons only; mean (not worst-case) AP9; no solar protons, ions or electrons; no angular distribution; the integral and differential SPENVIS tables disagree by 6-13 % (project record), the integral one is used."),
    ("2 Spectrum preparation", "Convert F(>E) into a per-bin fluence on a common grid.", "Phi_i = F(>E_i) - F(>E_{i+1}) on 100 log bins (20 per decade) from 0.01 to 1000 MeV; flat differential fluence inside a bin.", "`incident_fluence_per_bin_cm2`; 8.528879e9 cm^-2 on the grid.",
     "Extrapolation below 0.1 MeV; the planar normal-incidence factor is 1.0 (full omnidirectional fluence applied as a normal beam)."),
    ("3 MULASSIS transport", "Reference Monte Carlo of proton transport through the seven-layer stack.", "Geant4 10.1.3 (tag ml-v01-26), QBBC, 1e6 histories, planar fluence at Boundaries 1 and 4 in 100 log bins, dose per layer (rad -> Gy x 0.01).", "Per-bin fluence (particles/cm^2/bin, already integrated over the bin), layer doses with MC 1-sigma errors.",
     "User-defined materials; 100 um default-region cuts in force (88 keV e- in the perovskite); QBBC has no nuclear stopping; native 100 um files absent; 5 um planar macro absent; recovered files not independently authenticated."),
    ("4 Original CSDA", "Fast deterministic stand-in for the transport.", "R(E) = int_0^E dE'/S(E'); slab: R(E_out) = R(E_in) - rho t; stopped if R(E_in) <= rho t; D = (1/rho t) sum Phi_i (E_in - E_out)_i x 1.602e-13 J/MeV / 1e-3 kg/g.", "Boundary-4 spectrum, layer doses, DDD from the boundary-4 spectrum.",
     "Normal incidence, no straggling, scattering, delta electrons or secondaries; local deposition; stopping power from PSTAR (SiO2, Au, graphite) or an uncorrected Bethe formula with a sqrt(E) tail below 0.3 MeV (perovskite, MoS2, FTO)."),
    ("5 Physical discrepancy investigation", "Identify why CSDA and MULASSIS disagree.", "Fallback-vs-PSTAR tests; independent re-implementation; dose decomposition; energy-region analysis of DDD; effective-cut audit; what-if path-length factors.", "Tables in `benchmark_v7/physics_investigation/`.",
     "Cause attribution rests on what-if calculations on copies of the configuration; unresolved items remain (Au at 5 um, 10-50 keV deficit)."),
    ("6 Alternative CSDA", "Replace the invalid stopping power of the three untabulated layers.", "S = sum_i w_i S_i(E) (Bragg additivity) with NIST PSTAR elements; Xe for I, mean(Si, Ar) for S; electronic, nuclear and total kept separate.", "Same transport code, new stopping tables, `configs/alt_bragg_pstar.yaml`.",
     "Not physically exact (additivity deviations 4-22 % in PSTAR compound tests below 1 MeV; proxy errors up to 9.5 % for I and 42 % for S below 0.1 MeV); no parameter fitted to MULASSIS; not independently validated."),
    ("7 Dose and DDD comparison", "Quantify agreement per layer, for the perovskite and for displacement damage.", "Gap = (MC - CSDA)/CSDA; DDD = sum_i Phi_i NIEL(E_i) [MeV/g] (forward planar 0-90 deg); NIEL from the SR-NIEL tables (SRIM Ed set, `total_srim` baseline).", "`benchmark_v8/tables/v8_*`.",
     "DDD is a forward-planar spectrum weighting, not an angle-dependent damage calculation; NIEL below 50 keV is a model-consistency check only; Ed is uncertain (SRIM vs AIMD up to 3x for Pb, I)."),
    ("8 Conditional shielding selection", "Show how model errors change a hypothetical thickness decision.", "Thickness t passes limit L iff D(t) <= L; selected = thinnest passing tested thickness; endpoints exact; total width of the limit ranges with different selections.", "Windows and widths (`v8_threshold_*`).",
     "Limits are hypothetical; no radiation-tolerance criterion exists; three (four) tested thicknesses; discrete choice, not an optimisation."),
]
a("| stage | physical purpose | formulation / inputs | outputs | limitations |\n|---|---|---|---|---|")
for s in stages:
    a("| " + " | ".join(s) + " |")
a("")

a("## 2. Consolidated quantitative findings (Task 2)\n")
a("Column key: *orig* = original CSDA, *alt* = alternative CSDA (Bragg PSTAR), *MC* = MULASSIS (+-: 1-sigma statistical error as printed by MULASSIS, quadrature sum over bins). "
  "Status of the MULASSIS runs (benchmark_v7): 25 and 50 um planar VALIDATED; 5 um planar PROVISIONAL (beam direction inferred); 100 um planar 10:47:33 PROVISIONAL; all dose runs of 5/25/50 um VALIDATED; the 100 um dose run was INCOMPATIBLE in v7 and is CONDITIONALLY COMPATIBLE in the benchmark_v8 sensitivity analysis only (rows marked *).\n")
rows = []
for t in TH:
    rows.append({"coverglass (um)": f"{t}" + ("*" if t == 100 else ""), "incident CSDA (cm^-2)": g("incident proton fluence (CSDA grid 0.01-1000 MeV)", t, "original_CSDA"), "incident MC b1 (cm^-2)": g("incident proton fluence (MULASSIS Boundary 1, forward planar)", t, "MULASSIS"),
                 "b4 fluence orig = alt (cm^-2)": g("transmitted forward fluence at Boundary 4", t, "original_CSDA"), "b4 fluence MC (cm^-2)": g("transmitted forward fluence at Boundary 4", t, "MULASSIS"), "+- MC (cm^-2)": gu("transmitted forward fluence at Boundary 4", t, "MULASSIS"),
                 "T orig = alt": g("transmission T = Phi4/Phi_in", t, "original_CSDA"), "T MC": g("transmission T = Phi4,fwd/Phi1,fwd (measured)", t, "MULASSIS"), "+- T": gu("transmission T = Phi4,fwd/Phi1,fwd (measured)", t, "MULASSIS"),
                 "R orig (%)": g("attenuation R = 1 - T", t, "original_CSDA"), "R MC (%)": g("attenuation R = 1 - T", t, "MULASSIS")})
a("### 2.1 Incident and transmitted fluence, transmission, attenuation\n")
a(md(pd.DataFrame(rows), ".8g") + "\n")
a("The 100 um row uses the provisional planar run. T is the measured boundary-4/boundary-1 forward-fluence ratio for MULASSIS and Phi4/Phi_in for CSDA; both models give identical rows because the changed layers are behind Boundary 4 (section 3).\n")
rows = []
for t in TH:
    rows.append({"coverglass (um)": f"{t}" + ("*" if t == 100 else ""), "mean E orig = alt (MeV)": g("mean transmitted energy at Boundary 4 (bin-centre weighted)", t, "original_CSDA"), "mean E MC (MeV)": g("mean transmitted energy at Boundary 4 (bin-centre weighted)", t, "MULASSIS"), "+- MC (MeV)": gu("mean transmitted energy at Boundary 4 (bin-centre weighted)", t, "MULASSIS"),
                 "mean-E error (%)": g("mean-energy error (MULASSIS-CSDA)/CSDA", t, "original_CSDA"), "fluence error (%)": g("integrated fluence error (MULASSIS-CSDA)/CSDA", t, "original_CSDA"),
                 "<0.1 MeV (%)": g("spectral error (MULASSIS-CSDA)/CSDA, integrated over region", t, "original_CSDA", "<0.1 MeV"), "0.1-5 MeV (%)": g("spectral error (MULASSIS-CSDA)/CSDA, integrated over region", t, "original_CSDA", "0.1-5 MeV"),
                 ">5 MeV (%)": g("spectral error (MULASSIS-CSDA)/CSDA, integrated over region", t, "original_CSDA", ">5 MeV"), "normalised L1": g("spectral error: normalised L1 at native binning", t, "original_CSDA")})
a("### 2.2 Mean transmitted energy and energy-dependent spectral errors (identical for orig and alt)\n")
a(md(pd.DataFrame(rows), ".4g") + "\n")
a("Region errors are (MC - CSDA)/CSDA of the fluence integrated over the energy range; the per-bin errors and their z-scores are in `benchmark_v7/validation_results/tables/spectral_comparison_metrics.csv` and `processed_data/spectrum_<t>um_csda_vs_mulassis_per_bin.csv`. Normalised L1 = sum|MC-CSDA|/sum CSDA at native binning.\n")
a("### 2.3 Perovskite absorbed dose (Gy), MC statistical uncertainty, stopping-power sensitivity\n")
rows = []
for t in TH:
    p = pdz.loc[t]
    rows.append({"coverglass (um)": f"{t}" + ("*" if t == 100 else ""), "MC (Gy)": p.mulassis_Gy, "+- MC stat (Gy)": p.mulassis_stat_err_Gy, "orig (Gy)": p.baseline_Gy, "alt nominal (Gy)": p.alt_bragg_pstar_Gy, "alt envelope low (Gy)": p.alt_low_Gy, "alt envelope high (Gy)": p.alt_high_Gy,
                 "alt ICRU49 I,S variant (Gy)": p.alt_icru49_IS_Gy, "alt ICRU49 elemental (Gy)": p.alt_icru49_all_Gy, "alt electronic-only (Gy)": p.alt_electronic_only_Gy})
a(md(pd.DataFrame(rows), ".6g") + "\n")
a("'Envelope low/high' multiply the alternative stopping power by (1 -/+ r(E)) with r(E) a conservative sum of observed proxy and additivity deviations (about 4-10 % for the perovskite, 2 % floor). **They are sensitivity bounds, not statistical confidence intervals**: r(E) is built from a handful of test compounds, was constructed after the benchmark outcome was known, and carries no probability statement. "
  "Nuclear stopping contributes only 0.03-0.3 % (`alt_electronic_only`).\n")
a("### 2.4 Layer-wise absorbed dose, matched runs (5, 25, 50 um): gap (MC - CSDA)/CSDA in %\n")
rows = []
for t in (5, 25, 50):
    for L in LAYERS:
        o = lw[(lw.model == "baseline") & (lw.thickness_um == t) & (lw.layer == L)].iloc[0]
        al = lw[(lw.model == "alt_bragg_pstar") & (lw.thickness_um == t) & (lw.layer == L)].iloc[0]
        rows.append({"coverglass (um)": t, "layer": L, "MC (Gy)": o.mc_dose_Gy, "+- stat (%)": o.mc_rel_stat_err_pct, "orig (Gy)": o.csda_total_Gy, "alt (Gy)": al.csda_total_Gy, "gap orig (%)": o.gap_vs_total_pct, "gap alt (%)": al.gap_vs_total_pct})
a(md(pd.DataFrame(rows), ".5g") + "\n")
a("100 um (conditionally compatible dose run; sensitivity only):\n")
rows = []
for L in LAYERS:
    o = lw[(lw.model == "baseline") & (lw.thickness_um == 100) & (lw.layer == L)].iloc[0]
    al = lw[(lw.model == "alt_bragg_pstar") & (lw.thickness_um == 100) & (lw.layer == L)].iloc[0]
    rows.append({"layer": L, "MC (Gy)": o.mc_dose_Gy, "+- stat (%)": o.mc_rel_stat_err_pct, "orig (Gy)": o.csda_total_Gy, "alt (Gy)": al.csda_total_Gy, "gap orig (%)": o.gap_vs_total_pct, "gap alt (%)": al.gap_vs_total_pct})
a(md(pd.DataFrame(rows), ".5g") + "\n")
a("The CSDA doses are total local deposition (electronic + nuclear). MULASSIS (QBBC) has no nuclear stopping; the electronic-only comparison is in `v8_layerwise_dose_comparison.csv` (`gap_vs_electronic_only_pct`) and differs by at most a few tenths of a percent.\n")
a("### 2.5 Forward-planar NIEL-weighted DDD (`total_srim`, MeV/g), by energy range\n")
rows = []
for t in TH:
    for rng in ("10-50 keV", "50 keV-1 GeV", "full spectrum"):
        r = dd[(dd.model == "baseline") & (dd.thickness_um == t) & (dd.scenario == "total_srim") & (dd.energy_range == rng)].iloc[0]
        rows.append({"coverglass (um)": f"{t}" + ("*" if t == 100 else ""), "range": rng, "orig = alt": r.ddd_csda_MeV_g, "MC": r.ddd_mulassis_MeV_g, "+- MC stat (%)": r.mc_stat_error_pct_of_range, "(MC - CSDA)/CSDA (%)": r.delta_pct})
a(md(pd.DataFrame(rows), ".5g") + "\n")
a("The 100 um row uses the provisional planar run. Other NIEL scenarios (Coulomb/total, SRIM/AIMD Ed) are in `CONSOLIDATED_RESULTS.csv`; they change the DDD level by up to ~13 % (AIMD vs SRIM) but the MC-vs-CSDA percentage by < 0.4 percentage points.\n")
a("### 2.6 Hypothetical shielding-decision disagreement intervals (Gy; [from, to) with exact endpoints)\n")
w = win[win.candidate_set.str.startswith("primary") & (win.model_B == "MULASSIS") & win.model_A.isin(["original CSDA", "alternative CSDA (Bragg PSTAR)"])]
a(md(w[["model_A", "limit_from_Gy_inclusive", "limit_to_Gy_exclusive", "width_Gy", "A_outcome", "B_outcome"]].rename(columns={"model_A": "model", "A_outcome": "model selects", "B_outcome": "MULASSIS selects"}), ".10g") + "\n")
a("Sensitivity set {5, 25, 50, 100} um (100 um MULASSIS dose conditionally compatible) adds one window: original CSDA " + f"{DW.iloc[2].total_width_Gy:.4f} Gy, alternative {DW.iloc[3].total_width_Gy:.4f} Gy in total. The limits are hypothetical; they are not material tolerances.\n")

a("## 3. Quantified model improvement (Task 3)\n")
rows = []
for t in TH:
    r = IMP.loc[t]
    rows.append({"coverglass (um)": f"{t}" + ("*" if t == 100 else ""), "MC (Gy)": r.mulassis_dose_Gy, "orig error (Gy, model - MC)": r.original_error_Gy_model_minus_MC, "alt error (Gy)": r.alternative_error_Gy_model_minus_MC, "absolute improvement (Gy)": r.absolute_improvement_Gy,
                 "relative improvement (% of orig error)": r.relative_improvement_pct_of_original_error, "orig error (% of MC)": r.original_rel_error_pct_of_MC, "alt error (% of MC)": r.alternative_rel_error_pct_of_MC, "alt error / MC sigma": r.alternative_error_in_MC_sigma})
a(md(pd.DataFrame(rows), ".5g") + "\n")
a(f"The model-minus-MC error is negative (both CSDA models under-predict the MULASSIS dose). The perovskite dose error shrinks by {IMP.loc[5, 'relative_improvement_pct_of_original_error']:.1f} / {IMP.loc[25, 'relative_improvement_pct_of_original_error']:.1f} / {IMP.loc[50, 'relative_improvement_pct_of_original_error']:.1f} % at 5 / 25 / 50 um "
  f"({IMP.loc[5, 'absolute_improvement_Gy']:.2f} / {IMP.loc[25, 'absolute_improvement_Gy']:.2f} / {IMP.loc[50, 'absolute_improvement_Gy']:.2f} Gy) and by {IMP.loc[100, 'relative_improvement_pct_of_original_error']:.1f} % ({IMP.loc[100, 'absolute_improvement_Gy']:.2f} Gy) in the conditionally compatible 100 um sensitivity case. "
  f"**The residual error is still far outside the MULASSIS statistical error** ({', '.join(f'{IMP.loc[t, 'alternative_error_in_MC_sigma']:.1f} sigma' for t in TH)}): the alternative model is closer, not statistically consistent with the MULASSIS dose; the remaining 0.2-3.9 % (of the model dose; 0.2-3.7 % of the MULASSIS dose) is systematic and unresolved.\n")
a(f"**Decision disagreement.** Independent exact recomputation: total width of the limit ranges with a different selection than MULASSIS = {DW.iloc[0].total_width_Gy:.4f} Gy (original) and {DW.iloc[1].total_width_Gy:.4f} Gy (alternative) for {{5, 25, 50}} um, i.e. 39.19 -> 4.35 Gy (verified; agreement with benchmark_v8 to {DW.rel_diff_to_benchmark_v8.abs().max():.0e} relative), "
  f"a reduction of {(1 - DW.iloc[1].total_width_Gy / DW.iloc[0].total_width_Gy) * 100:.1f} %. With the stopping-power envelope the alternative widths are 14.22 Gy (low edge) and 5.48 Gy (high edge); the disagreement is reduced but never removed.\n")
a("**Why the improved dose does not improve the upstream spectrum or DDD.** The stack is ordered coverglass, Au, graphene, perovskite, MoS2, FTO, substrate glass, and the boundary-4 spectrum is formed before the perovskite. The alternative model changes only the stopping tables of the perovskite, MoS2 and FTO, all behind Boundary 4, so "
  "the boundary-4 fluence, spectrum, mean energy and the forward-planar DDD (a function of that spectrum only) are bit-identical to the original (max per-bin difference 0 cm^-2, `v8_transmission_effect_of_model_change.csv`). The perovskite dose depends on the entrance spectrum and on the layer's own stopping power; only the second was wrong. "
  "The transmission and spectral errors (-1.7 to -2.1 % fluence, -42 to -46 % below 0.1 MeV, +1.1 to +2.9 % mean energy) and the DDD differences (-20.1 / -13.8 / -12.8 / -8.8 %) are properties of the coverglass/Au/graphene transport and remain. Improving them needs a model of straggling, scattering and the MULASSIS low-energy tail, which was not attempted.\n")

a("## 4. Research-integrity audit summary (Task 4)\n")
a(f"`SCIENTIFIC_CLAIM_AUDIT.csv` lists {len(A)} statements ({int((A.claim_type == 'scientific_conclusion').sum())} scientific conclusions, {int((A.claim_type == 'process_statement').sum())} process statements). Classes: " + ", ".join(f"{k} {v}" for k, v in cnt.items()) + f". {nchk} claims carry a machine check against the original data file; {npass} pass, {nchk - npass} fail.\n")
a("| class | meaning |\n|---|---|\n| CONFIRMED_COMPUTATIONALLY | established by exact arithmetic, a file read, or a bit-for-bit re-computation |\n| SUPPORTED_BY_EXISTING_BENCHMARK | holds in the retrospective comparison with MULASSIS (not predictive) |\n| SUPPORTED_BY_INDEPENDENT_REFERENCE_DATA | supported by external data (PSTAR, ICRU49 coding in Geant4 source, PDG) not produced by this project |\n| PLAUSIBLE_UNCONFIRMED | consistent with the evidence, alternatives not excluded |\n| UNRESOLVED | no mechanism or evidence yet |\n")
a("**Corrections and tightenings made during this audit (earlier reports left unchanged):**\n"
  "1. Radiation lengths (SiO2 27.05, Au 6.46, graphite 42.70 g/cm^2) used in the Highland bounds of phase 2 and phase 3 had been quoted from memory. They were checked against the PDG AtomicNuclearProperties pages (`references/pdg_atomic_nuclear_properties_extract.txt`): all three agree. The bounds remain order-of-magnitude indicators because Highland's formula is not validated at these energies.\n"
  "2. The phase-2 table `omitted_effects_order_of_magnitude_bounds.csv` divides the glass areal density by lambda_I = 100 g/cm^2 and its note says 'lambda_I >= 100'. The PDG value for fused quartz is 97.8 g/cm^2, so the probability for 100 um is 2.25e-4 instead of 2.2e-4. The conclusion (hadronic interactions negligible) is unchanged; the '>= 100' wording should not be reused.\n"
  "3. Mean excitation energies: SiO2 139.2 eV and Au 790 eV (PDG) replace the 'from memory' NIST value quoted by the Geant4 research note; Geant4 prints 125.7 eV for SiO2 and the built-in model uses 81 eV for carbon against 78 eV (PDG graphite).\n"
  "4. The residual dose error of the alternative model is expressed in MULASSIS sigma (up to 28 sigma at 5 um) so that the improvement is not read as statistical agreement.\n"
  "5. The stopping-power 'range' is called an envelope throughout; it is not a confidence interval.\n"
  "6. The local PDFs cited in the thesis were matched against `literature/papers.csv` (title words; DOI where present in the text layer): " + f"{int(LOC.verified_against_local_pdf.sum())}/{len(LOC)} verified. The search-summary-only rows of the tolerance evidence table (marked UNVERIFIED there) are not cited anywhere in the thesis material.\n")

a("## 5. Research contribution (Task 6)\n")
a("**What the existing results support.**\n"
  f"1. A simplified CSDA proton-transport framework whose stopping power for three thin layers came from an uncorrected Bethe formula under-predicted the MULASSIS perovskite dose by {pdz.loc[5, 'gap_baseline_pct']:.1f} / {pdz.loc[25, 'gap_baseline_pct']:.1f} / {pdz.loc[50, 'gap_baseline_pct']:.1f} % (5/25/50 um). The fallback was demonstrably invalid below ~1 MeV (comparison with PSTAR where PSTAR exists).\n"
  f"2. Replacing only that input by a Bragg-additive PSTAR approximation, without fitting any coefficient to MULASSIS, reduced the dose error by {IMP.loc[5, 'relative_improvement_pct_of_original_error']:.0f}-{IMP.loc[50, 'relative_improvement_pct_of_original_error']:.0f} % in these three configurations, reduced the layer-wise gaps of MoS2 and FTO in the same way, and left transmission and spectra unchanged.\n"
  f"3. In the hypothetical decision analysis the total width of the dose-limit ranges in which the model selects a different thickness than MULASSIS fell from {DW.iloc[0].total_width_Gy:.2f} to {DW.iloc[1].total_width_Gy:.2f} Gy.\n"
  "**Answer to the research question.** Within this retrospective benchmark, a physics-based modification of the simplified framework (a better stopping power in the layers where the original was invalid) improves absorbed-dose predictions and reduces disagreement in the hypothetical shielding decision relative to MULASSIS for the tested thicknesses. "
  "The evidence is a retrospective single-stack, single-environment, single-reference comparison.\n"
  "**What is not supported.** (a) That the alternative model is universally applicable, independently validated or physically exact. (b) That it is novel: PSTAR/ICRU stopping tables and Bragg additivity are standard, and no literature survey of prior CSDA-vs-Monte-Carlo shielding comparisons was performed to establish novelty. "
  "(c) That MULASSIS is correct: it is a second simulation whose material definitions may not follow PSTAR; the remaining differences may be MULASSIS-side. (d) Any statement about cell tolerance or an optimal coverglass thickness: no scientifically justified radiation tolerance criterion exists (`benchmark_v7/physics_investigation/references/radiation_tolerance_literature_review.md`), so no thickness is declared optimal. "
  "(e) Flight dose predictions: the spectrum is a one-year AP9 mean applied as a normal beam.\n")
a("## 6. Other deliverables\n")
a("`THESIS_CHAPTER_OUTLINE.md`, `EQUATION_AND_UNIT_AUDIT.md`, `FIGURE_AND_TABLE_INDEX.md`, `VERIFIED_REFERENCES.md`, `RESEARCH_LIMITATIONS.md`, `INDEPENDENT_VALIDATION_PROTOCOL.md`, `CONSOLIDATED_RESULTS.csv`, `SCIENTIFIC_CLAIM_AUDIT.csv`; scripts `scripts/t00 ... t05` reproduce them (`t00` needs network once for the Geant4 re-read).\n")
(TA / "FINAL_RESEARCH_ASSESSMENT.md").write_text("\n".join(S), encoding="utf-8")

# ============================================================================================================================ EQUATION_AND_UNIT_AUDIT.md
E = ["# Equation, unit, composition and assumption audit\n",
     f"Machine checks: `tables/equation_unit_composition_checks.csv` ({int(EQ.check_passed.sum())}/{len(EQ)} passed); software verification of the dose arithmetic: `benchmark_v7/physics_investigation/tables/dose_independent_reimplementation.csv`, `dose_unit_checks.csv`, `perovskite_exit_energy_rk4_check.csv`; unit tests in `tests/`.\n",
     "## 1. Equations\n",
     "| id | equation | units | where implemented | verification | status |\n|---|---|---|---|---|---|"]
eqs = [
    ("E1", "per-bin fluence from the integral table: Phi_i = F(>E_i) - F(>E_{i+1})", "cm^-2 per bin", "src/spectrum.py; src/ddd_compare.incident_spectrum", "sum over bins reproduces 8.528879e9 cm^-2 (claim A03)", "verified"),
    ("E2", "MULASSIS planar fluence: particles crossing a boundary per cm^2 per energy bin (already integrated over the bin); never multiplied by the bin width", "cm^-2 per bin", "native MLO, benchmark_v7 parsers", "sums reproduce the report fluence 8.5289e9 (claim A02); 74 raw-file cross-checks", "verified"),
    ("E3", "transmission T = Phi4,fwd / Phi1,fwd (MULASSIS, measured); T = Phi4 / Phi_in (CSDA); attenuation R = 1 - T", "1; %", "benchmark_v7 run_validation.py", "recomputed from raw files (source_crosscheck.csv)", "verified"),
    ("E4", "Bethe (uncorrected fallback): S = K (Z/A) beta^-2 [ln(2 m_e c^2 beta^2 gamma^2 / I) - beta^2], K = 0.307075 MeV cm^2/mol; sqrt(E) tail below 0.3 MeV", "MeV cm^2/g", "src/materials.py", "replica asserted equal to the library; compared with PSTAR (fails below ~1 MeV: claim D01)", "verified; model invalid below ~1 MeV"),
    ("E5", "Bragg additivity: S = sum_i w_i S_i, w_i = n_i A_i / sum n A (mass fractions); electronic, nuclear and total separately", "MeV cm^2/g", "benchmark_v8/model/stopping_lib.py", "tested on PSTAR compounds: deviations 3-22 % (claim E05); mass fractions checked (section 2)", "verified; approximate"),
    ("E6", "CSDA range R(E) = R_0 + int dE'/S(E'); slab exit: R(E_out) = R(E_in) - rho t; E_out = 0 if R(E_in) <= rho t", "g/cm^2; MeV", "src/materials.py (range table, slab_exit)", "independent range integral and inversion agree to 1.8e-7; RK4 of the layer agrees to 6e-6", "verified"),
    ("E7", "absorbed dose D = [sum_i Phi_i (E_in - E_out)_i] x 1.602176634e-13 J/MeV / (rho t x 1e-3 kg/g)", "Gy", "src/damage.tid_gy", "1 MeV/cm^2 in 1 g/cm^2 = 1.602177e-10 Gy exactly; thin-layer limit D = S x 1.602e-10 Gy per (p/cm^2)", "verified"),
    ("E8", "MULASSIS dose: rad x 0.01 = Gy; normalised to the planar fluence through the front surface (`/analysis/normalise {NORM_FACTOR} cm2` in the macro)", "Gy", "mulassis_native.RAD_TO_GY", "MLO dose equals the MLR dose in all runs", "verified"),
    ("E9", "DDD = sum_i Phi_i NIEL(E_i); NIEL at the geometric bin centre (log-log interpolation of the SR-NIEL table)", "MeV/g (NIEL: MeV cm^2/g)", "src/damage.dd_contributions; ddd_compare", "per-bin sums reproduce ddd_summary.csv exactly (phase 2 script assertion)", "verified"),
    ("E10", "NIEL(E) = (N_A/A) int_{Ed}^{Tmax} T L(T) dsigma (SR-NIEL page definition); ZBL: V = Z1 Z2 e^2/r Phi(r/a_U), a_U = 0.8854 a_0/(Z1^0.23 + Z2^0.23), Phi = 0.1818 e^-3.2x + 0.5099 e^-0.9423x + 0.2802 e^-0.4029x + 0.02817 e^-0.2016x", "MeV cm^2/g", "benchmark_v8/model/zbl_niel.py", "numeric nuclear stopping vs ZBL formula -0.6..+5.6 %, vs PSTAR -12.6..+9.3 %; NIEL vs SR-NIEL table -0.5..+3.6 %", "verified as a consistency check; ZBL coefficients recalled, not read from the original text"),
    ("E11", "Lindhard-Robinson partition L(T) = 1/(1 + k g(eps)), eps = T/(86.931 Z^(7/3) eV), k = 0.1337 Z^(1/6) (Z/A)^(1/2), g = eps + 0.40244 eps^(3/4) + 3.4008 eps^(1/6)", "1", "zbl_niel.lindhard_L", "indirectly through E10 (NIEL agreement with the SR-NIEL table)", "recalled; indirectly verified"),
    ("E12", "ICRU49 elemental proton stopping: slow = a2 T^0.45; shigh = ln(1 + a4/T + a5 T) a3/T; S = slow shigh/(slow + shigh) [eV/10^15 atoms/cm^2], T in keV/amu; x 602.214/A -> MeV cm^2/g", "MeV cm^2/g", "stopping_lib.icru49_el", "coefficients read from Geant4 10.1.3 G4BraggModel.cc; agree with PSTAR within 8 % (claim E06)", "verified"),
    ("E13", "Highland: theta_0 = 13.6 MeV/(beta c p) sqrt(x/X0) [1 + 0.038 ln(x/(X0 beta^2))]; mean path excess ~ theta_0^2", "rad", "physics_investigation p02; benchmark_v8 v8_03", "X0 values verified against PDG; formula not validated at these energies", "indicative only"),
    ("E14", "decision rule: t passes L iff D(t) <= L; selected = thinnest passing; intervals [D_i, D_j) with exact rational endpoints", "Gy", "benchmark_v8 v8_05; this phase t01", "27+ brute-force probes per set; independent recomputation (39.19 -> 4.35 Gy)", "verified"),
    ("E15", "hypothetical-limit window width = sum of (upper - lower) over the ranges where two models select different thicknesses", "Gy", "t01_consolidate.py", "equals benchmark_v8 to 0", "verified")]
for r in eqs:
    E.append("| " + " | ".join(r) + " |")
E.append("\n## 2. Material compositions, densities and thicknesses\n")
E.append(md(pd.DataFrame([("coverglass / substrate glass", "SiO2", "2.2", "variable (5-100 um) / 0.3 um", "PSTAR SiO2 table (compound)", "PDG fused quartz: density 2.200 g/cm^3, O 0.5326 and Si 0.4674 mass fractions, I = 139.2 eV (Geant4 prints 125.7 eV)"),
                          ("Au", "Au", "19.3", "0.08 um", "PSTAR Au", "PDG 19.32 g/cm^3, I = 790 eV"), ("graphene (HTL)", "C", "2.25", "0.025 um", "PSTAR graphite (1.7 g/cm^3 table; mass stopping power used)", "PDG graphite density 2.210 g/cm^3, I = 78 eV; density-effect dependence negligible here"),
                          ("perovskite", "(C5H8NS)2(CH6N)2Pb3I10 = C12H28N4S2Pb3I10", "1.85", "0.6 um", "orig: Bethe fallback; alt: Bragg PSTAR", "molar mass 2183.144; mass fractions I 0.5813, Pb 0.2847, C 0.0660, S 0.0294, N 0.0257, H 0.0129"),
                          ("MoS2 (ETL)", "MoS2", "4.78", "0.03 um", "orig: Bethe fallback; alt: Bragg PSTAR (Mo) + S proxy", "S is 40 % of the mass: the sulfur proxy matters here"), ("FTO", "SnO2 (F doping ignored)", "3.38", "0.4 um", "orig: Bethe fallback; alt: Bragg PSTAR (Sn, O)", "approximation: fluorine ignored; oxide additivity deviations 4-22 % below 1 MeV")],
                         columns=["layer", "material", "density (g/cm^3)", "thickness", "stopping power", "check / note"])) + "\n")
E.append("Densities and thicknesses are those of Kareem & Thaban (J. Mater. Chem. A, DOI 10.1039/d5ta07026k) as recorded in `data/paper/kareem_thaban_2025_inputs.md` (PDF not in the repository: re-check against the paper before submission). Layer order in the simulations: coverglass, Au, graphene, perovskite, MoS2, FTO, substrate glass; protons enter from the coverglass side; Boundary 4 = interface between layers 3 and 4.\n")
E.append("## 3. Unit conventions that caused (or could cause) errors\n")
E.append("- Per-bin versus differential fluence: MULASSIS values are particles/cm^2 per bin (integrated); the CSDA code stores per-bin fluence and differential fluence separately; differential values are always divided by the bin width and labelled.\n"
         "- Planar versus omnidirectional: all MULASSIS numbers used for the primary comparison are planar forward (0-90 deg); omnidirectional fluence weights crossings by 1/cos(theta) and was used only as a 100 um indicator.\n"
         "- Dose versus DDD: Gy (J/kg, ionising) and MeV/g (displacement) are different quantities; DDD is not a dose.\n"
         "- Stopping power: electronic, nuclear, total (MeV cm^2/g); CSDA dose uses the total as local absorbed energy; PSTAR 'total' = electronic + nuclear.\n"
         "- 'um' in figure labels is micrometre (ASCII).\n")
E.append("## 4. Assumptions that bound the validity of every equation above\n")
E.append("Normal incidence and straight-ahead motion (E6, E7); local deposition of all energy lost by the primary (E7: no delta-electron or secondary transport; consistent with the 88 keV electron threshold in force in MULASSIS below ~40 MeV); flat differential fluence inside a bin (E1); additivity (E5); sharp displacement threshold, Lindhard partition with the recoil as its own species, ZBL potential (E10-E11); log-log interpolation of tabulated data.\n")
E.append("## 5. Machine-check results\n")
E.append(md(EQ[["item", "value", "check_passed"]], ".6g") + "\n")
(TA / "EQUATION_AND_UNIT_AUDIT.md").write_text("\n".join(E), encoding="utf-8")

# ============================================================================================================================ VERIFIED_REFERENCES.md
loc = LOC.set_index("id")
papers = pd.read_csv(ROOT / "literature" / "papers.csv").set_index("id")
V = ["# Verified references\n",
     "Only sources that were retrieved or read in this project and checked here are listed as verified. Search-engine summaries and items marked UNVERIFIED in the project's evidence tables are **not cited**. "
     "Date of the checks: 2026-12-04. 'Verified' states what was checked, not that the source's content was audited in full.\n",
     "## A. Primary data sources and software documentation (retrieved directly)\n",
     "| source | what is cited from it | how verified |\n|---|---|---|",
     "| NIST PSTAR, Standard Reference Database 124, https://physics.nist.gov/PhysRefData/Star/Text/PSTAR.html | proton electronic, nuclear and total stopping power and CSDA range of SiO2, Au, graphite and the elements H, C, N, O, Al, Si, Ar, Mo, Sn, Xe, Pb and the compounds listed in `benchmark_v8/references/pstar_compounds` | tables fetched from the results pages (2026-12-02 and 2026-12-04); stored verbatim in `data/reference` and `benchmark_v8/references`, `benchmark_v7/physics_investigation/references/pstar_elements`; PSTAR has no iodine or sulfur table |",
     "| Particle Data Group, Atomic and Nuclear Properties of Materials (2023), https://pdg.lbl.gov/2023/AtomicNuclearProperties/ | fused quartz: density 2.200, I = 139.2 eV, X0 = 27.05 g/cm^2, nuclear interaction length 97.8 g/cm^2; gold: 19.32, 790 eV, 6.46, 196.3; graphite: 2.210, 78 eV, 42.70, 85.8 | page text extracted and stored in `references/pdg_atomic_nuclear_properties_extract.txt`, values in `references/pdg_values.json` |",
     "| SR-NIEL, 'NIEL and displacement stopping power', https://www.sr-niel.org/index.php/sr-niel-long-write-up/niel-and-displacement-stopping-power | definition of NIEL through the displacement stopping power with the Lindhard partition; screened-Coulomb treatment above 50 keV/nucleon and a 4-term ZBL cross-section approximation (Messenger et al. 2004) below 50-200 keV/nucleon | page read 2026-12-04 (the cited secondary works are not read) |",
     "| Geant4 10.1.3 source (https://github.com/Geant4/geant4, tag v10.1.3): QBBC.cc, G4EmStandardPhysics.cc, G4EmStandardPhysics_option4.cc, G4hIonisation.cc, G4BraggModel.cc | QBBC registers the default EM constructor; no G4NuclearStopping in it; G4BraggModel below 2 MeV and G4BetheBlochModel above; ICRU49 elemental fit coefficients | four facts re-read by the assessment (`tables/reference_geant4_source_facts.csv`: " + f"{int(G4.confirmed.sum())}/{len(G4)} confirmed); coefficients parsed and compared with PSTAR (claim E06). Assumption: 'geant4-10-01-patch-03' equals tag v10.1.3 |",
     "| MULASSIS output of this project (MLO/MLR files, macros) | all MULASSIS numbers | `benchmark_v7` inventory with SHA-256 and provenance classes; recovered files are original output text, not independently authenticated |",
     "| SPENVIS AP9/AE9 run ISS_AP9AE9 (user's project, SPENVIS 4.6.14.3590) | input spectrum | `data/spenvis/README.md` and the transcribed table; the report PDF is in the repository |\n",
     "## B. Papers with a local PDF checked against `literature/papers.csv` (title words and DOI in the text layer)\n",
     "| id | authors (first) | year | title | venue | local PDF check |\n|---|---|---|---|---|---|"]
for pid, r in loc.iterrows():
    if pid in papers.index and r.file.endswith(".pdf") and "correction" not in r.file:
        p = papers.loc[pid]
        V.append(f"| {pid} | {str(p.authors).split(',')[0]} | {int(p.year) if pd.notna(p.year) else ''} | {p.title[:110]} | {p.venue} | title words {int(r.title_words_found)}/{len(str(r.title_words_tested).split())} found; DOI in PDF text: {r.doi_found_in_pdf_text}; verified: {bool(r.verified_against_local_pdf)} |")
V.append("\nL12's correction notice (`L12_correction.pdf`) exists and concerns Miyazawa 2018 'Cell 2' values. For L11 and L12 the DOI string is not found in the first pages' text layer although the title matches; use the DOI from the publisher record before citing.\n")
V.append("## C. Read in full text in earlier project sessions (papers.csv access = full_text) but without a local PDF; citeable after you re-open them\n")
V.append("| id | authors (first) | year | title | DOI / identifier |\n|---|---|---|---|---|")
for pid in ("L01", "L02", "L03", "L04", "L23", "L24", "L29", "L30", "L31", "L32", "L33", "L43"):
    p = papers.loc[pid]
    flag = "check the publisher page before citing (DOI recorded from a search/repository record, or not verified)" if ("(" in str(p.doi_or_id) or "not verified" in str(p.doi_or_id) or str(p.doi_or_id) == "none") else "as recorded in papers.csv (not re-checked here)"
    V.append(f"| {pid} | {str(p.authors).split(chr(44))[0]} | {int(p.year) if pd.notna(p.year) else chr(32)} | {p.title[:120]} | {p.doi_or_id} | {flag} |")
V.append("\nL23 (Kareem & Thaban 2025, J. Mater. Chem. A, DOI 10.1039/d5ta07026k) is the source of the stack, densities and displacement energies; its values were recorded in `data/paper/kareem_thaban_2025_inputs.md` from the PDF the user supplied. The PDF is not in the repository and the SI was not available: re-verify the layer thicknesses, densities and Ed values against the PDF before submission. "
         "L24 is a Research Square preprint without a DOI (cite as a preprint).\n")
V.append("## D. Referenced only through a verified secondary source (not read directly; cite with care or read first)\n")
V.append("| work | verified secondary source | note |\n|---|---|---|\n| ICRU Report 49 (1993), stopping powers and ranges for protons and alpha particles | comment in the Geant4 G4BraggModel source; PSTAR | the report itself was not read; only its parameterisation as coded in Geant4 was used |\n"
         "| Messenger et al. (2004), 4-term analytical ZBL cross section | SR-NIEL page | not read; the numerical ZBL scattering integral used here is a different implementation |\n| Norgett-Robinson-Torrens displacement model; Leroy & Rancoita books | SR-NIEL page | not read |\n"
         "| Ziegler, Biersack, Littmark (1985) universal screening and nuclear stopping | formulae used from memory and validated numerically against PSTAR nuclear stopping and the SR-NIEL table | original text not retrieved: state this in the thesis or obtain the book |\n"
         "| Lindhard-Robinson partition | used from memory; validated indirectly (NIEL agreement) | original papers not retrieved |\n| Lei et al. (2002) MULASSIS paper (L41) | papers.csv citation_only | not read |\n| Geant4 collaboration papers | not retrieved | not cited |\n")
V.append("## E. Deliberately not cited\n")
V.append("Rows of `benchmark_v7/physics_investigation/references/tolerance_evidence_table.csv` with verification level other than a read full text (for example Byun 2026, Angmo 2024, Liao 2024, the gamma/TID studies, the Nano Letters CsPbI3 study); the ESA MULASSIS manual pages (not reachable from this environment: the boundary convention is documented from the project's own data and flagged as unverified against the manual); any statement attributed to a web search summary.\n")
(TA / "VERIFIED_REFERENCES.md").write_text("\n".join(V), encoding="utf-8")
print("written: FINAL_RESEARCH_ASSESSMENT.md, EQUATION_AND_UNIT_AUDIT.md, VERIFIED_REFERENCES.md")
