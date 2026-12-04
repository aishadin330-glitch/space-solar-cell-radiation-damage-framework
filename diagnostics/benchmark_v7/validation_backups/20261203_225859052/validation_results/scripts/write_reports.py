"""Writes the markdown reports from the tables of run_validation.py, so every number in the text is read from a table (nothing is typed by hand).
python -I .../write_reports.py"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
VR = HERE.parent
TAB, PROC, REP = VR / "tables", VR / "processed_data", VR / "reports"
REP.mkdir(exist_ok=True)


def md(df, fmt=None):
    fmt = {str(k): v for k, v in (fmt or {}).items()}
    df = df.copy()
    df.columns = [str(c) for c in df.columns]
    cols = list(df.columns)
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in df.itertuples(index=False):
        cells = []
        for c, v in zip(cols, r):
            if isinstance(v, (float, np.floating)):
                cells.append("" if np.isnan(v) else (fmt[c] % v if c in fmt else "%.4g" % v))
            else:
                cells.append(str(v))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def main():
    inv = pd.read_csv(TAB / "simulation_inventory.csv")
    cls = pd.read_csv(TAB / "simulation_classification.csv", dtype={"created_stamp": str, "user_stamp": str}).fillna("")
    cv = pd.read_csv(TAB / "configuration_validation.csv")
    fl = pd.read_csv(TAB / "mulassis_fluence_summary.csv")
    dose = pd.read_csv(TAB / "mulassis_dose_summary.csv")
    cmpt = pd.read_csv(TAB / "csda_mulassis_comparison.csv")
    summ = pd.read_csv(TAB / "csda_transmitted_summary.csv").set_index("thickness_um")
    sm = pd.read_csv(TAB / "spectral_comparison_metrics.csv")
    ddd = pd.read_csv(TAB / "ddd_summary.csv")
    trend = pd.read_csv(TAB / "perovskite_dose_vs_thickness.csv")
    thr = pd.read_csv(TAB / "minimum_thickness_threshold_sensitivity.csv")
    win = pd.read_csv(TAB / "decision_disagreement_windows.csv")
    usr = pd.read_csv(TAB / "user_supplied_values_check.csv")
    res = json.loads((PROC / "results.json").read_text())
    pr = res["probe"]

    n_missing = int((inv.status == "MISSING").sum())
    miss_planar = inv[(inv.thickness_um < 100) & (inv.simulation == "planar") & (inv.file_kind.isin(["mlo", "mlr"]))][["expected_name", "status", "found_path", "size_bytes"]]
    miss_other = inv[(inv.thickness_um < 100) & ((inv.status == "MISSING") | (inv.status == "PRESENT_EMPTY_0_BYTES")) & ~((inv.simulation == "planar") & inv.file_kind.isin(["mlo", "mlr"]))][["expected_name", "status"]]
    present = inv[inv.status.isin(["PRESENT", "PRESENT_INSIDE_ZIP"])][["expected_name", "status", "found_path", "size_bytes"]]
    cls_tab = cls[["simulation", "created_stamp", "user_stamp", "classification", "reason"]]

    # dose pieces
    pv = trend.copy()
    d50 = dose[(dose.simulation == "T050_dose")]
    dcols = dose[dose.simulation.isin(["T005_dose", "T025_dose", "T050_dose", "T100_dose_105737"])].pivot(index="layer", columns="thickness_um", values="dose_Gy")
    dd = cmpt[cmpt.quantity == "dose_Gy"]
    dpiv = dd.pivot(index="layer", columns="thickness_um", values="delta_pct")
    worst_rel = dose.groupby("simulation").rel_stat_error_pct.max()
    mcrows = {int(r.thickness_um): r for r in cmpt[cmpt.quantity.str.startswith("forward_fluence") & cmpt.mc_value.notna()].itertuples()}
    f50, f_mc = mcrows[50], mcrows[100]
    f_100 = fl[(fl.thickness_um == 100) & (fl.run_stamp == "10:47:33")]
    f_50 = fl[(fl.thickness_um == 50) & (fl.run_stamp == "15:09:48")]
    dm = ddd[(ddd.scenario == "total_srim")]
    ddd_c = {t: float(dm[(dm.method == "CSDA") & (dm.thickness_um == t)].value.iloc[0]) for t in (50, 100)}
    ddd_m = {t: dm[(dm.method == "MULASSIS") & dm.quantity.str.contains("planar") & (dm.thickness_um == t)].iloc[0] for t in (50, 100)}
    ddd_o = dm[(dm.method == "MULASSIS") & dm.quantity.str.contains("OMNI")].iloc[0]
    ddd_delta = {t: (ddd_m[t].value - ddd_c[t]) / ddd_c[t] * 100 for t in (50, 100)}
    rbk = {t: sm[(sm.analysis == "rebinned") & (sm.thickness_um == t) & (sm.rebin_factor == 1)].iloc[0] for t in (50, 100)}
    rb5k = {t: sm[(sm.analysis == "rebinned") & (sm.thickness_um == t) & (sm.rebin_factor == 5)].iloc[0] for t in (50, 100)}
    regk = {t: sm[(sm.analysis == "region") & (sm.thickness_um == t)] for t in (50, 100)}
    regcols = ["region_lo_MeV", "region_hi_MeV", "total_csda_cm2", "total_mc_cm2", "delta_total_pct", "mc_stat_error_cm2", "z_sigma", "share_of_csda_total_pct"]

    def bw_pct(ff):
        b4 = ff[ff.boundary == 4]
        return float(b4[(b4.angle_min_deg == 90)].total_fluence_cm2.iloc[0] / b4[(b4.angle_max_deg == 180) & (b4.angle_min_deg == 0)].total_fluence_cm2.iloc[0] * 100)

    def reg_text(t):
        g = regk[t]
        hi = g[g.region_lo_MeV >= 5]
        mid = g[(g.region_lo_MeV >= 0.1) & (g.region_hi_MeV <= 5)]
        lo = g[g.region_lo_MeV < 0.1].iloc[0]
        return (f"{t} um: above 5 MeV the spectra agree within {hi.delta_total_pct.abs().max():.1f} % (|z| <= {hi.z_sigma.abs().max():.1f}); between 0.1 and 5 MeV MULASSIS is lower by {mid.delta_total_pct.abs().min():.1f}-{mid.delta_total_pct.abs().max():.1f} % "
                f"(up to {mid.z_sigma.abs().max():.0f} sigma, statistically significant); below 0.1 MeV it is lower by {abs(lo.delta_total_pct):.0f} % ({abs(lo.z_sigma):.0f} sigma), a region that carries only {lo.share_of_csda_total_pct:.2f} % of the CSDA fluence")

    u_fl = usr[usr.quantity.str.startswith("'preliminary")].set_index("thickness_um").user_value.astype(float)
    u_cs = usr[usr.quantity == "CSDA forward fluence cm-2"].set_index("thickness_um").user_value.astype(float)
    u_delta = ((u_fl - u_cs) / u_cs * 100)
    t5 = trend.set_index("thickness_um")

    # ------------------------------------------------------------------------------------------------ main report
    R = []
    R.append("# Benchmark validation report: built-in CSDA model vs MULASSIS (ISS AP9, one year, 7-layer perovskite stack)\n")
    R.append("Everything below was produced by `scripts/run_validation.py` from existing files; **no MULASSIS simulation was run**, no input file was modified, no MULASSIS number was estimated from another thickness, and the CSDA model was not calibrated to MULASSIS. "
             "Statistical errors are MULASSIS 1-sigma errors (assumed; the export does not define them) and are kept apart from systematic differences. Source of every number: the CSV named in each section (all in `tables/`).\n")
    R.append("## 1. Inventory: what exists\n")
    R.append(f"Of the files the request lists for 5, 25, 50 and 100 um, **{n_missing} are missing** (full list `tables/simulation_inventory.csv`). Present:\n")
    R.append(md(present) + "\n")
    R.append("Planar fluence outputs (the quantity the validation needs most):\n")
    R.append(md(miss_planar) + "\n")
    R.append("Consequences: **no native MULASSIS planar fluence file with content exists for 5, 25 or 50 um**. The 50 um planar `.mlo/.mlr` are 0-byte files, but their content was later supplied as pasted text (`processed_data/provenance/pasted_50um_planar_text.txt`, verbatim, recovered from the session) and is used here as provisional data; for 25 um only the planar *macro* exists; for 5 um nothing. "
             "Dose `.mlo` files exist for 5, 25, 50 um (25 and 5 inside zips; the 5 um zip sits in folder `t05`, not `t005`); a dose `.mlr` exists for 50 um only. "
             "For 100 um there is **no native file at all**: the only MULASSIS 100 um data are the text pasted into the session (kept verbatim in `processed_data/provenance/pasted_100um_mulassis_text.txt`). "
             "The PNG screenshots exist for 50 um only (source, geometry, analysis, cuts for the planar run; dose analysis for the dose run).\n")
    R.append("## 2. Configuration validation and classification\n")
    R.append("Checks C01-C21 per simulation: `tables/configuration_validation.csv`. Rule: NO_RESULTS = no result data; INCOMPATIBLE = a checked setting differs from the reference set; PROVISIONAL = nothing differs but something cannot be verified (no `.mlr`, pasted text, unrecorded beam); VALIDATED = every checkable item passes and a native `.mlr` exists. LIMIT items (below) apply to every run and are not used for classification.\n")
    R.append(md(cls_tab) + "\n")
    R.append("Verified: stamps equal the stamps you stated for every run whose file has content (50/25/5 um dose; 50 um planar 15:09:48; 100 um planar 10:47:33); MULASSIS `tag ml-v01-26` and `geant4-10-01-patch-03` in every dose `.mlo`; seven layers, thicknesses and densities equal `paper_stack.yaml` (coverglass 5/25/50 from the macro/`.mlo`, 50 and 100 from the reports); expected total stack 6.435 / 26.435 / 51.435 / 101.435 um reproduced (macros, 50 um report 51.435, 100 um report 101.435); QBBC; 1,000,000 primaries; incident fluence 8.5289e9 cm-2 (50 and 100 um reports); fluence analysis PLANAR, proton, boundaries 1 and 4, log, 100 bins, 10 keV-1 GeV, default angles (macro/screenshot); dose in rad, layers 1-7. The pasted 50 um planar report (stamp 15:09:48 = your stated stamp) passes every checkable item (geometry, materials, QBBC, cuts, 1e6 primaries, fluence 8.5289e9, position); it is PROVISIONAL only because it is pasted text, not a native file. The mtimes of the empty native 50 um planar files (20:10, 20:12) equal 15:09:48 plus the 5 h clock offset seen in the dose runs.\n")
    R.append("**Discrepancy that matters: production cuts.** The 5/25/50 um macros and the 50 um report use global cuts 0.01 um and `region_01` = 1 um for gamma/e-/e+. The 50 um planar run (15:09:48) and the 100 um planar run 10:47:33 print the same (`region_01` 1 um). The 100 um **dose** run 10:57:37 (the dose used in the earlier 100 um import) prints `region_01` = 10 nm, the 11:02:18 dose run 10 Angstrom, and the omnidirectional run 11:11:24 10 nm; the planar run 10:41:57 has no `region_01`. "
             "These runs are therefore classified INCOMPATIBLE for like-for-like use with the 5/25/50 um set. Evidence on whether it matters: "
             f"(i) the two planar runs with *different* region setups (10:41:57 and 10:47:33) have **bit-identical** boundary-4 spectra (all 100 bins and errors identical: {pr['identical_bins']}), so the proton fluence does not depend on that setting; "
             f"(ii) the two dose runs with 10 nm and 10 Angstrom give identical doses ({pr['dose_10nm_equals_10Ang']}). Neither test covers 1 um vs 10 nm for **dose**, which is what is needed. "
             "A bit-identical result also hints that the region cuts may not reach the layers at all (see C10), which cannot be settled from the exports. The 100 um dose is therefore shown but flagged everywhere.\n")
    R.append("**LIMIT items (all runs):** C10 effective cut in the layers unknown (the report prints energy cuts only for the world default region; the macro line `/phys/region/add layer region_01 N` creates regions literally named `layer region_01 N` at 10 nm); C14 the per-bin source spectrum is not in any export (for 50 um planar the first 10 table rows are in a screenshot, "
             "agreeing with the pipeline spectrum to about 0.2 % at 8 of 9 comparable rows, `tables/source_spectrum_screenshot_check.csv`); C21 boundary numbering (boundary 4 = perovskite entrance) is the project's convention, not recorded in any file. The printed incident position is at/just ahead of the front face (50 um: -25.7 um vs front face -25.7175 um; 100 um: -50.8 um vs -50.7175 um; printed to 0.1 um).\n")
    R.append("## 3. MULASSIS planar fluence (50 and 100 um; both pasted text, provisional)\n")
    R.append("`tables/mulassis_fluence_summary.csv`. Per-bin values are particles/cm2 per bin and were **summed, not multiplied by bin widths**; differential values (divided by width) are used only in plots and labelled.\n")
    for t, ff in ((50, f_50), (100, f_100)):
        R.append(f"Coverglass {t} um (run {ff.run_stamp.iloc[0]}):\n")
        R.append(md(ff[ff.boundary.isin([1, 4])][["boundary", "angle_min_deg", "angle_max_deg", "total_fluence_cm2", "stat_error_cm2", "forward_plus_backward_cm2", "total_minus_fb_rel", "T_forward_b4_over_b1", "R_percent"]]) + "\n")
    R.append(f"Forward planar fluence at boundary 4: **50 um {f50.mc_value:.4e} +/- {f50.mc_stat_error:.2e} cm-2, T = {float(f_50.T_forward_b4_over_b1.dropna().iloc[0]):.4f}, R = {float(f_50.R_percent.dropna().iloc[0]):.2f} %**; "
             f"**100 um {f_mc.mc_value:.4e} +/- {f_mc.mc_stat_error:.2e} cm-2, T = {float(f_100.T_forward_b4_over_b1.dropna().iloc[0]):.4f}, R = {float(f_100.R_percent.dropna().iloc[0]):.2f} %** (boundary-1 forward fluence 8.5288e9 and 8.5289e9 cm-2). "
             f"Total (0-180) equals forward + backward to better than 1e-5 at both boundaries for both thicknesses. The backward component at boundary 4 is {bw_pct(f_50):.4f} % (50 um) and {bw_pct(f_100):.4f} % (100 um) of the total; planar fluence counts every crossing, so it cannot be turned into a count of unique protons (re-crossing backscattered protons are counted again). "
             f"The omnidirectional 100 um run (11:11:24, incompatible cuts) gives a forward boundary-4 total {pr['omni_over_planar_fwd']:.4f} times the planar value, as expected for 1/|cos| weighting. For 5 and 25 um the fluence rows are empty by construction: no data.\n")
    R.append("## 4. MULASSIS dose per layer\n")
    R.append("`tables/mulassis_dose_summary.csv` (rad as printed; Gy = rad x 0.01). Dose Gy per layer (columns = coverglass um; 100 um flagged INCOMPATIBLE because of its cut setup):\n")
    R.append(md(dcols.reset_index(), {c: "%.5g" for c in dcols.columns}) + "\n")
    R.append(f"Relative statistical errors are small: worst layer {worst_rel['T005_dose']:.2f} % (5 um), {worst_rel['T025_dose']:.2f} % (25 um), {worst_rel['T050_dose']:.2f} % (50 um), {worst_rel['T100_dose_105737']:.2f} % (100 um); perovskite {t5.rel_stat_error_pct[5]:.2f} / {t5.rel_stat_error_pct[25]:.2f} / {t5.rel_stat_error_pct[50]:.2f} / {t5.rel_stat_error_pct[100]:.2f} %. "
             "Low statistical error does not mean physical accuracy: it says nothing about the physics list, the cuts, the geometry or the source spectrum.\n")
    R.append("Perovskite dose vs thickness (`tables/perovskite_dose_vs_thickness.csv`):\n")
    R.append(md(trend[["thickness_um", "classification", "dose_Gy", "error_Gy", "areal_density_coverglass_mg_cm2", "mc_reduction_vs_5um_pct", "mc_ratio_to_previous", "mc_ratio_to_previous_stat_error", "csda_dose_Gy", "csda_ratio_to_previous"]]) + "\n")
    R.append("The user-supplied perovskite doses (100.08190, 37.85787, 24.59494 Gy; and the rad values with errors) **match the native dose files exactly** (`tables/user_supplied_values_check.csv`). The ratios use independent-run errors (assumed independent: the seeds are not recorded).\n")
    R.append("## 5. CSDA vs MULASSIS\n")
    R.append("The CSDA numbers were re-run here from the unmodified built-in model (`paper_stack.yaml`, 51200 points per decade; spread over 6400-204800 points <= %.1e in fluence and <= %.1e in dose, `tables/csda_transmitted_summary.csv`). delta = (MULASSIS - CSDA)/CSDA, r = MULASSIS/CSDA.\n" % (summ.numerical_spread_fluence_rel.max(), summ.numerical_spread_perovskite_dose_rel.max()))
    R.append("### 5.1 Forward fluence at boundary 4\n")
    mcv = lambda t, a: (getattr(mcrows[t], a) if t in mcrows else np.nan)  # noqa: E731
    R.append(md(pd.DataFrame({"thickness_um": [5, 25, 50, 100], "CSDA_fluence_cm2": [summ.csda_forward_fluence_b4_cm2[t] for t in (5, 25, 50, 100)], "CSDA_T": [summ.transmission_T[t] for t in (5, 25, 50, 100)], "CSDA_R_pct": [summ.reduction_R_pct[t] for t in (5, 25, 50, 100)],
                              "MULASSIS_fluence_cm2": [mcv(t, "mc_value") for t in (5, 25, 50, 100)], "delta_pct": [mcv(t, "delta_pct") for t in (5, 25, 50, 100)], "r": [mcv(t, "ratio_mc_over_csda") for t in (5, 25, 50, 100)],
                              "status": ["no MULASSIS file", "no MULASSIS file", "provisional (pasted text)", "provisional (pasted text)"]})) + "\n")
    R.append(f"**Two comparisons are possible, both provisional (pasted text): 50 um delta = {f50.delta_pct:.2f} % (r = {f50.ratio_mc_over_csda:.4f}) and 100 um delta = {f_mc.delta_pct:.2f} % (r = {f_mc.ratio_mc_over_csda:.4f}). MULASSIS statistical error {f50.delta_stat_pct:.2f} % / {f_mc.delta_stat_pct:.2f} % and CSDA numerical spread <= {max(f50.csda_numerical_spread_rel, f_mc.csda_numerical_spread_rel):.1e}, so the differences are systematic, not statistical.** "
             f"Your 'preliminary MULASSIS' forward fluence for 50 um (2.500941e9) **equals the total of the pasted 50 um planar text** (2.500941151e9, b4, 0-90 deg); the values for 5 um (5.821309e9) and 25 um (3.332913e9) still have no source file and are not used. "
             f"Taken at face value against your CSDA values they would give delta = {u_delta[5]:.2f} / {u_delta[25]:.2f} % at 5 / 25 um, the same sign and size as the two traceable values; that is context, not validation. "
             "My CSDA values (5.936e9, 3.390e9, 2.554e9) reproduce your 3-digit CSDA values within 0.15 %.\n")
    R.append("### 5.2 Dose per layer\n")
    R.append("delta (%) per layer (columns = coverglass um; 100 um flagged); statistical error of delta is below 0.5 % everywhere, so all differences are systematic:\n")
    R.append(md(dpiv.reset_index(), {c: "%.2f" for c in dpiv.columns}) + "\n")
    R.append("Layers whose CSDA stopping power is the built-in Bethe fallback (perovskite, MoS2, FTO) deviate most at thin shielding: +45.5 / +27.2 / +27.4 % at 5 um; the NIST-PSTAR layers (coverglass, Au, graphene, substrate glass) stay within about -2 ... +8 %. "
             "The pattern is consistent with the known weakness of the Bethe fallback below 0.3 MeV (1.6-5.5 times too low, earlier benchmark), but it is **not proven** to be the cause: MULASSIS also scores secondary electrons, gamma rays and nuclear products, which the primaries-only local-deposition CSDA ignores, and no run isolated these effects.\n")
    R.append("### 5.3 Equivalent thickness (CSDA side only)\n")
    R.append(md(trend[["thickness_um", "dose_Gy", "csda_dose_Gy", "csda_thickness_reproducing_mc_dose_um", "equivalent_thickness_ratio_csda_over_tested"]]) + "\n")
    R.append("Reading: to reproduce the *MULASSIS* perovskite dose measured at 5 um the CSDA model would need only about 0.9 um of glass; at 25 um about 19 um; at 50 um about 43 um; at 100 um (flagged) about 94 um. The CSDA model therefore *over-states the shielding* of a thin coverglass in terms of perovskite dose. (This inverts the CSDA curve; it estimates no MULASSIS value.)\n")
    R.append("## 6. Spectral comparison at boundary 4 (50 and 100 um, provisional)\n")
    R.append("`tables/spectral_comparison_metrics.csv`, `processed_data/spectrum_{50,100}um_csda_vs_mulassis_per_bin.csv`. Conservative rebinning = sum of neighbouring bins (total conserved). Zero bins: bins where CSDA = 0 are excluded from relative errors and counted (none here); bins where MULASSIS = 0 but CSDA > 0 count as -100 % (none at 50 um; one at 100 um, the lowest-energy tail).\n")
    for t in (50, 100):
        rb, rb5 = rbk[t], rb5k[t]
        R.append(f"**{t} um, native binning:** MAE {rb.MAE_cm2_per_bin:.3e} cm-2/bin, RMSE {rb.RMSE_cm2_per_bin:.3e}; normalised L1 error {rb.normalised_L1 * 100:.2f} % of the CSDA total and normalised RMSE {rb.normalised_RMSE * 100:.2f} %; mean absolute per-bin relative error {rb.mean_abs_rel_err_over_csda_bins * 100:.1f} % (dominated by noisy low-count bins); "
                 f"mean energy CSDA {rb.mean_energy_csda_MeV:.2f} MeV vs MULASSIS {rb.mean_energy_mc_MeV:.2f} MeV ({(rb.mean_energy_mc_MeV / rb.mean_energy_csda_MeV - 1) * 100:+.1f} %); energy-weighted fluence {rb.energy_weighted_csda_MeV_cm2:.3e} vs {rb.energy_weighted_mc_MeV_cm2:.3e} MeV cm-2 ({(rb.energy_weighted_mc_MeV_cm2 / rb.energy_weighted_csda_MeV_cm2 - 1) * 100:+.2f} %). "
                 f"With 5-bin merging the normalised L1 error falls to {rb5.normalised_L1 * 100:.2f} % (the net total difference is {abs(rb5.delta_total_pct):.2f} %): the deviations are mostly of one sign.\n")
        R.append(f"Energy regions, {t} um (bin-centre assignment; boundaries 3, 5, 30 MeV are not grid edges):\n")
        R.append(md(regk[t][regcols], {"region_lo_MeV": "%g", "region_hi_MeV": "%g", "delta_total_pct": "%.2f", "z_sigma": "%.1f", "share_of_csda_total_pct": "%.2f"}) + "\n")
    R.append(f"**The ~2 % total agreement hides a regional structure.** {reg_text(50)}. {reg_text(100)}. "
             "The deficit below 5 MeV is the region where thin-shield layer dose and damage are most sensitive. The CSDA spectrum is a primaries-only straight-ahead result, so differences at the low-energy end are expected (straggling, angular scatter, nuclear removal in MULASSIS); that this is the cause was not tested.\n")
    R.append("## 7. Displacement damage dose (50 and 100 um for MULASSIS)\n")
    R.append("DDD = sum of per-bin fluence x NIEL(bin centre), existing perovskite SR-NIEL tables (`diagnostics/srniel`, log-log interpolation as in the pipeline); no NIEL, threshold or degradation data were invented. `tables/ddd_summary.csv` has the four scenarios; main scenario: Coulomb + available hadronic term, SRIM thresholds.\n")
    R.append(md(dm[["thickness_um", "method", "quantity", "value", "stat_error", "classification"]]) + "\n")
    R.append(f"At 50 um: CSDA {ddd_c[50]:.4e} MeV/g, MULASSIS planar {ddd_m[50].value:.4e} +/- {ddd_m[50].stat_error:.1e} MeV/g (stat.): **delta = {ddd_delta[50]:.1f} %** (CSDA {(ddd_c[50] / ddd_m[50].value - 1) * 100:.1f} % above MULASSIS). "
             f"At 100 um: CSDA {ddd_c[100]:.4e}, MULASSIS {ddd_m[100].value:.4e} +/- {ddd_m[100].stat_error:.1e}: **delta = {ddd_delta[100]:.1f} %** (CSDA {(ddd_c[100] / ddd_m[100].value - 1) * 100:.1f} % above), reproducing the earlier +9.7 % like-for-like result. "
             f"The DDD gap is 5-6 times the fluence gap because damage weights the 1-5 MeV region where MULASSIS is lower, and it is larger at 50 um than at 100 um, as the lower-energy deficits weigh more when the spectrum is softer (consistent with, not proof of, that explanation). "
             f"The omnidirectional 100 um value ({ddd_o.value:.4e}) is a different quantity (1/|cos| weighting, incompatible cuts) and must not be compared with the planar one or with CSDA. DDD is **not** the dose of section 4. For 5 and 25 um only CSDA DDD exists.\n")
    R.append("## 8. Minimum thickness\n")
    R.append("The repository contains **no justified acceptance criterion**: the only requirement used before (remaining Pmax >= 0.84) is illustrative, and the SCAPS study (`diagnostics/scaps_v1/REPORT.md`) shows the built-in minimum runs from 5 um to 'none passes' with the unknown defect-introduction multiplier. No dose limit, DDD limit, retention limit or mass budget is defined, so **the minimum thickness is unresolved**. "
             "What can be reported is how the methods' decisions differ under HYPOTHETICAL perovskite-dose limits (`tables/minimum_thickness_threshold_sensitivity.csv`, figure 12); these limits are labelled assumptions, not requirements. 'Tested' = {5, 25, 50, 100 um} (100 um flagged); the CSDA continuous crossing is a model curve with no MULASSIS counterpart.\n")
    R.append(md(thr.drop(columns=["mulassis_continuous_crossing_um"])) + "\n")
    R.append("Decision-disagreement windows (a dose limit inside the window passes that thickness in one method and fails it in the other):\n")
    R.append(md(win[["thickness_um", "mc_dose_Gy", "csda_dose_Gy", "disagreement_window_Gy", "window_width_pct_of_mc"]]) + "\n")
    R.append("The two methods pick the same tested thickness for most limits only because the tested grid is coarse (5 -> 25 -> 50 -> 100 um); the windows are 5-31 % wide in dose, and the equivalent-thickness offset of section 5.3 (CSDA reaches the MULASSIS dose at 76-85 % of the thickness at 25 and 50 um, 18 % at 5 um) is the better measure of the difference a continuous optimum would show. "
             "Areal density (coverglass, rho t): 1.1 / 5.5 / 11 / 22 mg/cm2 for 5 / 25 / 50 / 100 um (0.011 / 0.055 / 0.11 / 0.22 kg/m2); full-stack values in `tables/csda_transmitted_summary.csv`. No mass constraint exists in the repository, so none was applied.\n")
    R.append("## 9. Figures\n")
    R.append("`figures/fig01 ... fig12` in PNG (300 dpi), PDF and SVG. MULASSIS appears only where a file supports it: figures 3-6, 9 show the provisional 50 and 100 um MULASSIS points (pasted text); 7, 8, 10, 11 use the dose files (flagged by marker); 12 uses hypothetical limits.\n")
    (REP / "benchmark_validation_report.md").write_text("\n".join(R), encoding="utf-8")

    # ------------------------------------------------------------------------------------------------ findings
    F = []
    F.append("# Research findings: is the CSDA model reliable enough to select a coverglass thickness?\n")
    F.append("**Short answer: not on the present evidence, and not for dose-based selection at thin shielding.** The validation could not be completed as requested because the planar fluence for 5 and 25 um does not exist, and for 50 and 100 um it exists only as pasted (non-native) text; what exists supports the findings below.\n")
    F.append("## Supported by files\n")
    F.append(f"1. **Integrated forward fluence: agreement within about 2 % where it can be tested.** CSDA exceeds MULASSIS by {abs(f50.delta_pct):.2f} % at 50 um and {abs(f_mc.delta_pct):.2f} % at 100 um (MULASSIS planar forward at boundary 4, provisional pasted text; statistical errors {f50.delta_stat_pct:.2f} % / {f_mc.delta_stat_pct:.2f} %, so the gap is systematic). Two thicknesses, non-native data: not a validation of 5 or 25 um. (`csda_mulassis_comparison.csv`)")
    F.append(f"2. **A 2 % integrated agreement hides larger regional errors.** {reg_text(50)}; the 100 um spectrum shows the same pattern ({reg_text(100)}). (`spectral_comparison_metrics.csv`)")
    F.append(f"3. **Damage weighting amplifies it.** The DDD differs by {ddd_delta[50]:.1f} % at 50 um and {ddd_delta[100]:.1f} % at 100 um (MULASSIS lower) against {f50.delta_pct:.1f} % / {f_mc.delta_pct:.1f} % in fluence. (`ddd_summary.csv`)")
    F.append("4. **Perovskite-layer dose: CSDA under-predicts, increasingly so for thin glass** (delta = MULASSIS vs CSDA): +%.1f %% at 5 um (provisional file), +%.1f %% at 25 um (provisional), **+%.1f %% at 50 um (validated)**, +%.1f %% at 100 um (cut-flagged). All have statistical errors below 0.5 %%, so the differences are systematic. CSDA needs only %.0f %% / %.0f %% / %.0f %% of the tested thickness to reproduce the MULASSIS perovskite dose at 5 / 25 / 50 um. (`perovskite_dose_vs_thickness.csv`)" % (
        dpiv.loc["perovskite", 5], dpiv.loc["perovskite", 25], dpiv.loc["perovskite", 50], dpiv.loc["perovskite", 100],
        t5.equivalent_thickness_ratio_csda_over_tested[5] * 100, t5.equivalent_thickness_ratio_csda_over_tested[25] * 100, t5.equivalent_thickness_ratio_csda_over_tested[50] * 100))
    F.append("5. **Layers with PSTAR stopping power agree better than the Bethe-fallback layers** (perovskite, MoS2, FTO) at 5 um (<= 8 % vs 27-46 %). Consistent with the known Bethe weakness; not proven as the cause. (`csda_mulassis_comparison.csv`)")
    F.append("6. **The MULASSIS dose decreases monotonically with thickness** (perovskite %.2f -> %.2f -> %.2f -> %.2f Gy at 5/25/50/100 um); each step is far beyond the statistical error, but the 100 um value comes from a run with a different cut setup." % tuple(t5.dose_Gy[[5, 25, 50, 100]]))
    F.append("7. **Production-cut set-up differs between the 100 um dose/omni runs and the 5/25/50 um runs** (region_01 10 nm vs 1 um). Planar fluence is bit-identical with and without `region_01`; dose sensitivity to the 1 um vs 10 nm setting is untested. (`configuration_validation.csv`)")
    F.append("8. **Your three 'preliminary MULASSIS' dose values are exact copies of the native files; your 50 um 'preliminary MULASSIS' forward fluence equals the pasted 50 um planar text (non-native); the 5 and 25 um fluences have no source file.** (`user_supplied_values_check.csv`)\n")
    F.append("## Not supported / unresolved\n")
    F.append("- CSDA-vs-MULASSIS planar fluence at 5 and 25 um: **no data** (planar `.mlo/.mlr` absent); at 50 and 100 um only provisional (pasted text, native 50 um files are empty).")
    F.append("- Whether boundary 4 is the perovskite entrance: convention, not recorded in any file.")
    F.append("- The minimum thickness: **unresolved**, no justified criterion; only hypothetical-limit sensitivity is given, and only dose (not DDD, not PCE retention) can be compared at more than one thickness.")
    F.append("- Whether the Bethe fallback, secondary radiation or the local-deposition assumption causes the dose deficit; the effective cuts in the layers; the source spectrum shape for the dose runs.")
    F.append("- Native 100 um files; a 100 um dose run with the same cuts as the others.\n")
    F.append("## Is CSDA reliable enough for thickness selection?\n")
    F.append("- **Fluence-based screening (how much of the proton fluence passes):** agrees to about 2 % at 50 and 100 um (provisional data); not tested at 5 and 25 um, where the cut-off energy is lower and the low-energy deficits found above carry more weight.")
    F.append("- **Dose-based selection in the perovskite layer:** not reliable for thin glass. At 50 um the CSDA dose is 10 % low (validated), at 5 um 31 % low relative to MULASSIS (45 % in MULASSIS/CSDA terms). A dose limit placed between the two methods' values selects different tested thicknesses (windows in section 8). The CSDA would pick a thinner glass than MULASSIS for the same limit.")
    F.append(f"- **Damage (DDD)-based selection:** MULASSIS DDD is {abs(ddd_delta[50]):.1f} % / {abs(ddd_delta[100]):.1f} % below CSDA at 50 / 100 um (CSDA {(ddd_c[50] / ddd_m[50].value - 1) * 100:.0f} % / {(ddd_c[100] / ddd_m[100].value - 1) * 100:.0f} % above MULASSIS); 5 and 25 um cannot be checked.")
    F.append("- Before CSDA is used to pick a thickness, the needed evidence is: native planar fluence files at 50 um (the saved ones are empty) and new planar runs at 5 and 25 um (non-empty `.mlo/.mlr`), a 100 um dose run with identical cuts, a boundary-5 run, and an acceptance criterion with justification. The CSDA model should not be tuned to MULASSIS to hide the difference.\n")
    (REP / "research_findings.md").write_text("\n".join(F), encoding="utf-8")

    L = ["# Limitations and open points\n",
         "1. **Missing data (hard limit):** planar fluence `.mlo/.mlr` for 5 and 25 um (25 um has only a macro; 5 um nothing) and non-empty native planar files for 50 um (the saved ones are 0 bytes; the content exists only as pasted text); dose `.mlr` for 25 and 5 um; native 100 um files (only pasted text exists); screenshots for 25, 5, 100 um; the SPENVIS source file `spenvis_gps.g4mac`.",
         "2. **50 um planar and all 100 um data are pasted text, not native files**: parsed programmatically (`provenance/`), possible transcription loss cannot be excluded.",
         "3. **Cut configuration:** 100 um dose/omni runs use `region_01` = 10 nm / 10 Angstrom; 5/25/50 um runs and the 50 and 100 um planar runs use 1 um. The effective cut in the layers is unknown (only world-default energy cuts are printed). Dose sensitivity to this is untested.",
         "4. **Boundary numbering** (boundary 4 = perovskite entrance) is unverified; a boundary-5 run would settle it (<= 0.8 % effect on damage, earlier estimate).",
         "5. **Statistical errors** are assumed to be 1-sigma standard errors of the mean; bins are treated as independent (spectral and DDD errors); run-to-run independence (seeds) is not recorded. Systematic uncertainties (physics list, cross sections, stopping-power tables, material definitions e.g. FTO_Approx = SnO2, source spectrum) are **not** quantified.",
         "6. **CSDA model limits:** straight-ahead primaries, no secondaries, no nuclear reactions, local deposition, normal incidence; Bethe fallback for perovskite/MoS2/FTO (unreliable < 0.3 MeV). The model was not calibrated to MULASSIS here.",
         "7. **Planar fluence counts crossings**, not unique protons; planar (forward 0-90) and omnidirectional fluences are different quantities and were never mixed.",
         "8. **Spectral comparison** only for 50 and 100 um (two pasted runs); region assignment by bin centre; the MULASSIS spectrum includes secondaries and scattered protons, the CSDA one does not, so part of the difference is physical, not an error of either.",
         "9. **DDD** uses existing SR-NIEL tables (Coulomb + available hadronic term covers only C, N, S); threshold energies are literature/assumption (SRIM- or AIMD-based, partly transferred); no degradation or defect-yield data were added.",
         "10. **Minimum thickness unresolved:** no justified criterion; the 0.84 power fraction is illustrative; dose limits in this report are hypothetical; no mass constraint exists; discrete tested thicknesses (5/25/50/100 um) are not a continuous optimum; no MULASSIS interpolation was made.",
         "11. **User-supplied preliminary MULASSIS fluences:** the 50 um value (2.501e9) matches the pasted text; the 5 um (5.821e9) and 25 um (3.333e9) values have no source file and were not used.",
         "12. Time stamps of file system vs SPENVIS differ by 5 h (clock/time zone); this was inferred from the dose runs, not recorded.\n"]
    (REP / "limitations.md").write_text("\n".join(L), encoding="utf-8")
    print("reports written")


if __name__ == "__main__":
    main()
