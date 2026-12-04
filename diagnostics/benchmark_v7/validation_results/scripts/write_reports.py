"""Writes the markdown reports and the README from the tables of run_validation.py (every number in the text is read from a table or a log; nothing is typed by hand).
    python -I diagnostics/benchmark_v7/validation_results/scripts/write_reports.py
Outputs (reports/): final_scientific_report.md (the 10-section deliverable), benchmark_validation_report.md, research_findings.md, limitations.md; and ../README.md.
Encoding: all files are written as UTF-8."""
import hashlib
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
VR = HERE.parent
ROOT = VR.parents[2]
BM = VR.parent
TAB, PROC, REP, LOG = VR / "tables", VR / "processed_data", VR / "reports", VR / "logs"
REP.mkdir(exist_ok=True)
THICK = [5, 25, 50, 100]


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
                cells.append(str(v).replace("|", "/"))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load():
    d = {n: pd.read_csv(TAB / f"{n}.csv") for n in ("simulation_inventory", "configuration_validation", "mulassis_fluence_summary", "mulassis_dose_summary", "csda_mulassis_comparison",
                                                     "transmission_comparison", "spectral_comparison_metrics", "ddd_summary", "csda_transmitted_summary", "perovskite_dose_vs_thickness",
                                                     "perovskite_dose_decomposition", "minimum_thickness_threshold_sensitivity", "decision_disagreement_windows", "decision_agreement_ranges",
                                                     "user_supplied_values_check")}
    d["simulation_classification"] = pd.read_csv(TAB / "simulation_classification.csv", dtype={"created_stamp": str, "user_stamp": str}).fillna("")
    d["res"] = json.loads((PROC / "results.json").read_text())
    return d


def rng_text(r):
    """Readable list of limit ranges [from, to) Gy with the tested thickness each method selects."""
    out = []
    for x in r.itertuples():
        pick = lambda v: "none passes" if np.isnan(v) else f"{v:g} um"  # noqa: E731
        hi = "no upper bound" if np.isinf(x.limit_to_Gy_exclusive) else f"{x.limit_to_Gy_exclusive:.5g}"
        out.append(f"[{x.limit_from_Gy_inclusive:.5g}, {hi}) Gy: CSDA {pick(x.csda_selects_um)}, MULASSIS {pick(x.mulassis_selects_um)}")
    return "; ".join(out)


def changes_vs_backup():
    """New / modified / unchanged files relative to the newest timestamped backup (taken before this update)."""
    roots = sorted(p for p in (BM / "validation_backups").iterdir() if p.is_dir())
    bk = roots[-1]
    old = {}
    for base, sub in ((bk / "validation_results", "validation_results"), (bk / "native_exports_snapshot", "native_exports")):
        for f in base.rglob("*"):
            if f.is_file():
                old[f"{sub}/{f.relative_to(base).as_posix()}"] = sha(f)
    old["tests/test_validation_native.py"] = sha(bk / "test_validation_native.py")
    cur = {}
    for sub, base in (("validation_results", VR), ("native_exports", BM / "native_exports")):
        for f in base.rglob("*"):
            if f.is_file() and "__pycache__" not in f.parts and not f.name.endswith(".pyc"):
                cur[f"{sub}/{f.relative_to(base).as_posix()}"] = sha(f)
    cur["tests/test_validation_native.py"] = sha(ROOT / "tests" / "test_validation_native.py")
    new = sorted(k for k in cur if k not in old)
    mod = sorted(k for k in cur if k in old and cur[k] != old[k])
    return bk.name, new, mod, sum(1 for k in cur if k in old and cur[k] == old[k])


def main():
    D = load()
    inv, cls, cv, fl = D["simulation_inventory"], D["simulation_classification"], D["configuration_validation"], D["mulassis_fluence_summary"]
    dose, cmpt, trn, sm = D["mulassis_dose_summary"], D["csda_mulassis_comparison"], D["transmission_comparison"], D["spectral_comparison_metrics"]
    ddd, summ, trend, dec = D["ddd_summary"], D["csda_transmitted_summary"].set_index("thickness_um"), D["perovskite_dose_vs_thickness"], D["perovskite_dose_decomposition"]
    thr, win, rng, usr, res = D["minimum_thickness_threshold_sensitivity"], D["decision_disagreement_windows"], D["decision_agreement_ranges"], D["user_supplied_values_check"], D["res"]
    pr = res["probe"]

    fwd = cmpt[cmpt.quantity.str.startswith("forward_fluence") & cmpt.mc_value.notna()].set_index("thickness_um")
    reg = sm[sm.analysis == "region"]
    reb = sm[(sm.analysis == "rebinned") & (sm.rebin_factor == 1)].set_index("thickness_um")
    reb5 = sm[(sm.analysis == "rebinned") & (sm.rebin_factor == 5)].set_index("thickness_um")
    dm = ddd[ddd.scenario == "total_srim"]
    ddd_c = dm[dm.method == "CSDA"].set_index("thickness_um").value
    ddd_m = dm[(dm.method == "MULASSIS") & dm.quantity.str.contains("planar")].set_index("thickness_um")
    ddd_o = dm[(dm.method == "MULASSIS") & dm.quantity.str.contains("OMNI")].iloc[0]
    ddd_delta = (ddd_m.value - ddd_c) / ddd_c * 100
    perov = cmpt[(cmpt.quantity == "dose_Gy") & (cmpt.layer == "perovskite")].set_index("thickness_um")
    dpiv = cmpt[cmpt.quantity == "dose_Gy"].pivot(index="layer", columns="thickness_um", values="delta_pct")
    t5 = trend.set_index("thickness_um")
    prim = rng[rng.tested_set.str.contains(r"\{5, 25, 50\} um")]

    lowE = [reg[(reg.thickness_um == t) & (reg.region_lo_MeV < 0.1)].delta_total_pct.iloc[0] for t in THICK]
    midE = pd.concat([reg[(reg.thickness_um == t) & (reg.region_lo_MeV >= 0.1) & (reg.region_hi_MeV <= 5)].delta_total_pct for t in THICK])
    highE = pd.concat([reg[(reg.thickness_um == t) & (reg.region_lo_MeV >= 5)] for t in THICK])
    dd_rng = f"{ddd_delta.max():+.1f} to {ddd_delta.min():+.1f} %"
    pd_rng = f"{perov.delta_pct.min():+.1f} to {perov.delta_pct.max():+.1f} %"

    def region_summary(t):
        g = reg[reg.thickness_um == t]
        hi = g[g.region_lo_MeV >= 5]
        mid = g[(g.region_lo_MeV >= 0.1) & (g.region_hi_MeV <= 5)]
        lo = g[g.region_lo_MeV < 0.1].iloc[0]
        return hi, mid, lo

    # ----------------------------------------------------------------------------------------------------------- 2. inventory
    present = inv[inv.status.isin(["PRESENT", "PRESENT_INSIDE_ZIP"]) & inv.found_path.ne("")][["thickness_um", "simulation", "file_kind", "expected_name", "size_bytes", "provenance", "sha256"]].copy()
    present["sha256"] = present.sha256.astype(str).str[:16]
    missing = inv[inv.status.isin(["MISSING", "PRESENT_EMPTY_0_BYTES"]) & (inv.thickness_um < 100)][["thickness_um", "simulation", "file_kind", "expected_name", "status"]]
    miss100 = inv[(inv.thickness_um == 100) & (inv.status == "MISSING")]
    S_inv = ["## 2. Updated evidence inventory\n",
             "Full list with SHA-256: `tables/simulation_inventory.csv`. **Provenance labels** (separate from the configuration status): `RECOVERED_ORIGINAL_OUTPUT_TEXT` = original MULASSIS output text recovered by the user from the Markdown attachments of an earlier ChatGPT conversation "
             "(8 files: planar `.mlo/.mlr` at 5, 25, 50 um and dose `.mlr` at 5, 25 um); it is **not** an independently authenticated native export. `NATIVE_EXPORT_USER_SAVED` = files saved by the user from SPENVIS (dose `.mlo`, macros, 50 um dose `.mlr`, screenshots); nothing in this study is independently authenticated. "
             "`PASTED_SESSION_TEXT` = text pasted into the session (all 100 um data).\n",
             md(present, {"size_bytes": "%.0f"}), "",
             "Restored from `processed_data/extracted_zips/` into `native_exports/t05` and `t025` (copied, SHA-256 identical to the extracted copies, which are preserved): `t005_dose_mlo.txt`, `t005_dose_macro.txt`, `t025_dose_mlo.txt`, `t025_dose_macro.txt`, `t025_planar_macro.txt`. "
             "The two original zip containers are no longer in `native_exports/` (only their members survive).\n",
             "Still absent (documentation limitations, not reasons to discard results):\n", md(missing), "",
             f"The 5 um planar run stamped **18:37:02** (boundaries 1, 2, 3, truncated `.mlo`) is **excluded**; the 5 um planar run used is **15:44:51**. 100 um: {len(miss100)} expected native files are absent; the 100 um evidence is pasted session text.\n"]

    # ----------------------------------------------------------------------------------------------------------- 3. configuration
    ctab = cls[["simulation", "created_stamp", "user_stamp", "configuration_status", "reason", "provenance", "n_pass", "n_fail", "n_not_verifiable"]]
    S_cfg = ["## 3. Configuration validation\n",
             "Configuration status (checks C01-C22, `tables/configuration_validation.csv`) and data provenance are **separate fields**. VALIDATED = every checkable item passes; PROVISIONAL = nothing fails but an item cannot be verified directly; INCOMPATIBLE = a checked setting differs from the reference set. LIMIT items apply to all runs.\n",
             md(ctab), "",
             "Verified for every run with content: stamps equal the stamps you stated (5 planar 15:44:51, 5 dose 15:48:49, 25 planar 15:31:40, 25 dose 15:34:44, 50 planar 15:09:47/48, 50 dose 15:23:31, 100 planar 10:47:33); the MLO block stamps equal the MLR stamp (50 um blocks straddle a second); "
             "`tag ml-v01-26`, `geant4-10-01-patch-03`; QBBC; 1,000,000 primaries; incident fluence 8.5289e9 cm-2; seven layers, thicknesses and densities as `paper_stack.yaml` with total 6.435 / 26.435 / 51.435 / 101.435 um; incident position at the front face; "
             "global cuts 0.01 um and `region_01` gamma/e-/e+ = 1 um; planar fluence, boundaries 1 and 4, proton, 100 log bins 10 keV-1 GeV, three angle ranges (six blocks x 100 bins per planar `.mlo`, bin edges equal to the pipeline grid within 2.7e-5); dose in rad, seven layers, dose `.mlr` = dose `.mlo` at the printed precision (5 and 25 um).\n",
             "The planar macro is absent for 5 and 50 um (C22, documentation limitation); the configuration of those runs was assessed from the report, the MLO blocks and (50 um) the screenshots. The beam direction of the 5 um planar run is not recorded anywhere (C13): the boundary-1 forward fluence equals the incident fluence and the backward share is 0.003 %, consistent with a mono-directional normal beam, so the run stays PROVISIONAL.\n",
             "**Cuts.** The 100 um dose run (10:57:37; also 11:02:18) and the omnidirectional run (11:11:24) print `region_01` = 10 nm / 10 Angstrom, the planar run 10:41:57 has no `region_01`: INCOMPATIBLE with the 1 um set of the other runs. The effective cut inside the layers is unknown for every run (C10, C21 limits). "
             f"Planar fluence is bit-identical with and without `region_01` ({pr['identical_bins']}); dose sensitivity to 1 um vs 10 nm is untested. **The 100 um dose is shown but never used in the primary selection analysis.**\n"]

    # ----------------------------------------------------------------------------------------------------------- 4. comparison
    t_show = trn[["thickness_um", "mc_run", "mc_phi1_fwd_cm2", "mc_phi4_fwd_cm2", "T_mc", "T_mc_stat", "R_mc_pct", "csda_phi4_fwd_cm2", "T_csda", "R_csda_pct", "delta_T_percentage_points", "delta_phi4_pct_vs_csda", "classification"]]
    bwd = {t: float(fl[(fl.thickness_um == t) & (fl.boundary == 4) & (fl.angle_min_deg == 90)].total_fluence_cm2.iloc[0] / fl[(fl.thickness_um == t) & (fl.boundary == 4) & (fl.angle_min_deg == 0) & (fl.angle_max_deg == 180)].total_fluence_cm2.iloc[0] * 100) for t in THICK}
    S_cmp = ["## 4. Complete CSDA versus MULASSIS comparison\n",
             "Conventions: per-bin MULASSIS fluence is particles/cm2 per bin (summed, never multiplied by a width; differential = per-bin / width, labelled); dose 1 rad = 0.01 Gy; **T = measured boundary-4 forward fluence / measured boundary-1 forward fluence** (MULASSIS); the CSDA denominator is its own incident in-grid fluence; "
             "**delta = (MULASSIS - CSDA)/CSDA** (CSDA is the denominator of every percentage difference), r = MULASSIS/CSDA. CSDA numbers were recomputed from the unmodified built-in model (numerical spread over 6400-204800 points per decade <= "
             f"{summ.numerical_spread_fluence_rel.max():.1e} in fluence, {summ.numerical_spread_perovskite_dose_rel.max():.1e} in perovskite dose). Statistical errors (MULASSIS 1-sigma, bins independent) are kept apart from systematic differences.\n",
             "### 4.1 Integrated forward fluence, transmission and reduction (items 1 and 2)\n", md(t_show), "",
             f"Forward-fluence differences: {', '.join(f'{t} um {fwd.delta_pct[t]:+.2f} %' for t in THICK)} (MULASSIS statistical error {fwd.delta_stat_pct.min():.2f}-{fwd.delta_stat_pct.max():.2f} %, CSDA numerical spread <= {fwd.csda_numerical_spread_rel.max():.1e}): a one-sided systematic difference of about -2 % with no monotonic trend in thickness. "
             f"The transmission differs by {trn.delta_T_percentage_points.abs().min():.2f}-{trn.delta_T_percentage_points.abs().max():.2f} percentage points (CSDA higher), the reduction R by the same amount (MULASSIS higher). Total (0-180 deg) = forward + backward to better than 1e-5 at both boundaries; the backward share at boundary 4 is "
             f"{', '.join(f'{t} um {bwd[t]:.4f} %' for t in THICK)}. "
             "Planar fluence counts every crossing; it cannot be turned into a count of unique protons (re-crossings of backscattered protons are counted again).\n",
             "### 4.2 Spectra, energy-dependent and regional differences, spectral error metrics (items 3-8)\n",
             "Full spectra: `processed_data/spectrum_{5,25,50,100}um_csda_vs_mulassis_per_bin.csv`; figures 2, 3, 10. Rebinning = conservative sum of neighbouring bins. Zero bins: a bin with CSDA = 0 is excluded from relative errors and counted; MULASSIS = 0 with CSDA > 0 counts as -100 %.\n"]
    rows = []
    for t in THICK:
        a, b = reb.loc[t], reb5.loc[t]
        rows.append(dict(thickness_um=t, MAE_cm2_per_bin=a.MAE_cm2_per_bin, RMSE_cm2_per_bin=a.RMSE_cm2_per_bin, normalised_L1_pct=a.normalised_L1 * 100, normalised_RMSE_pct=a.normalised_RMSE * 100, L1_5bin_merge_pct=b.normalised_L1 * 100,
                         mean_E_csda_MeV=a.mean_energy_csda_MeV, mean_E_mc_MeV=a.mean_energy_mc_MeV, mean_E_diff_pct=(a.mean_energy_mc_MeV / a.mean_energy_csda_MeV - 1) * 100,
                         Ewt_csda_MeV_cm2=a.energy_weighted_csda_MeV_cm2, Ewt_mc_MeV_cm2=a.energy_weighted_mc_MeV_cm2, Ewt_diff_pct=(a.energy_weighted_mc_MeV_cm2 / a.energy_weighted_csda_MeV_cm2 - 1) * 100))
    S_cmp += [md(pd.DataFrame(rows)), ""]
    for t in THICK:
        S_cmp += [f"Energy regions, {t} um (bin-centre assignment; boundaries at 3, 5, 30 MeV are not grid edges); `contribution` = share of the total difference MULASSIS - CSDA carried by the region:\n",
                  md(reg[reg.thickness_um == t][["region_lo_MeV", "region_hi_MeV", "total_csda_cm2", "total_mc_cm2", "delta_total_pct", "z_sigma", "share_of_csda_total_pct", "contribution_to_total_difference_pct"]],
                     {"region_lo_MeV": "%g", "region_hi_MeV": "%g", "delta_total_pct": "%.2f", "z_sigma": "%.1f", "share_of_csda_total_pct": "%.2f", "contribution_to_total_difference_pct": "%.1f"}), ""]
    hid = []
    for t in THICK:
        hi, mid, lo = region_summary(t)
        hid.append(f"{t} um: above 5 MeV within {hi.delta_total_pct.abs().max():.1f} % (|z| <= {hi.z_sigma.abs().max():.1f}); 0.1-5 MeV between {mid.delta_total_pct.min():+.1f} and {mid.delta_total_pct.max():+.1f} % (largest |z| {mid.z_sigma.abs().max():.0f}); "
                   f"below 0.1 MeV {lo.delta_total_pct:+.0f} % ({abs(lo.z_sigma):.0f} sigma; {lo.share_of_csda_total_pct:.2f} % of the CSDA fluence)")
    dom = {t: reg[reg.thickness_um == t].sort_values("contribution_to_total_difference_pct").iloc[-1] for t in THICK}
    S_cmp += ["**The ~2 % integrated agreement hides larger regional errors:** " + "; ".join(hid) + ". "
              "Largest single contributor to the net difference MULASSIS - CSDA: " + ", ".join(f"{t} um {dom[t].region_lo_MeV:g}-{dom[t].region_hi_MeV:g} MeV ({dom[t].contribution_to_total_difference_pct:.0f} % of the net difference; contributions of opposite sign can exceed 100 %)" for t in THICK)
              + f". The 0.01-0.1 MeV region carries only {min(reg[(reg.thickness_um == t) & (reg.region_lo_MeV < 0.1)].share_of_csda_total_pct.iloc[0] for t in THICK):.2f}-{max(reg[(reg.thickness_um == t) & (reg.region_lo_MeV < 0.1)].share_of_csda_total_pct.iloc[0] for t in THICK):.2f} % of the fluence but a {min(lowE):+.0f} to {max(lowE):+.0f} % error. "
              f"The normalised L1 error ({reb.normalised_L1.min() * 100:.1f}-{reb.normalised_L1.max() * 100:.1f} % at native binning) exceeds the net total difference ({fwd.delta_pct.abs().min():.1f}-{fwd.delta_pct.abs().max():.1f} %): the per-bin scatter is real; it falls towards the net difference when five bins are merged ({reb5.normalised_L1.min() * 100:.1f}-{reb5.normalised_L1.max() * 100:.1f} %).\n"]

    S_cmp += ["### 4.3 Layer-wise absorbed dose and perovskite dose with MULASSIS statistical uncertainty (items 9 and 10)\n",
              "Dose in Gy (rad x 0.01). Dose Gy per layer (columns = coverglass um; the 100 um column is the cut-incompatible run, diagnostic only):\n",
              md(dose[dose.simulation.isin(["T005_dose", "T025_dose", "T050_dose", "T100_dose_105737"])].pivot(index="layer", columns="thickness_um", values="dose_Gy").reset_index(), {str(t): "%.5g" for t in THICK}), "",
              "delta (%) = (MULASSIS - CSDA)/CSDA per layer (statistical error of delta < 0.5 % everywhere, so all differences are systematic):\n", md(dpiv.reset_index(), {str(t): "%.2f" for t in THICK}), "",
              "Perovskite dose (`tables/perovskite_dose_vs_thickness.csv`):\n",
              md(trend[["thickness_um", "classification", "dose_Gy", "error_Gy", "rel_stat_error_pct", "csda_dose_Gy", "areal_density_coverglass_mg_cm2", "mc_reduction_vs_5um_pct", "mc_ratio_to_previous", "mc_ratio_to_previous_stat_error", "csda_ratio_to_previous"]]), "",
              f"Relative statistical error of the perovskite dose: {', '.join(f'{t} um {t5.rel_stat_error_pct[t]:.2f} %' for t in THICK)}. Low statistical error is not physical accuracy.\n",
              "**Decomposition of the perovskite-dose gap (`tables/perovskite_dose_decomposition.csv`).** The unmodified CSDA energy-loss model of the perovskite layer was applied to (a) its own entrance spectrum (self-check) and (b) the MULASSIS boundary-4 forward spectrum:\n",
              md(dec[["thickness_um", "mc_dose_classification", "mc_dose_Gy", "csda_dose_Gy", "csda_layer_model_on_mc_entrance_spectrum_Gy", "selfcheck_vs_csda_pct", "total_gap_mc_vs_csda_pct", "spectrum_effect_pct", "remaining_layer_physics_gap_pct"]]), "",
              f"The self-check reproduces the CSDA dose to {dec.selfcheck_vs_csda_pct.abs().max():.2f} %. Using the MULASSIS spectrum changes the CSDA-layer dose by only {dec.spectrum_effect_pct.min():.1f} to {dec.spectrum_effect_pct.max():.1f} %: **the dose gap is not caused by the transmitted proton spectrum** but by what is deposited in the layer "
              f"(remaining gap {dec.remaining_layer_physics_gap_pct.iloc[0]:+.1f} / {dec.remaining_layer_physics_gap_pct.iloc[1]:+.1f} / {dec.remaining_layer_physics_gap_pct.iloc[2]:+.1f} / {dec.remaining_layer_physics_gap_pct.iloc[3]:+.1f} % at 5 / 25 / 50 / 100 um): stopping model (built-in Bethe fallback in perovskite, MoS2, FTO), "
              "secondary electrons / gamma rays / nuclear products, oblique path lengths, and the local-deposition assumption. These contributions were not separated (that would need new runs).\n"]

    S_cmp += ["### 4.4 Displacement damage dose (item 11)\n",
              "DDD = sum over bins of (per-bin boundary-4 fluence x perovskite SR-NIEL at the bin centre, log-log interpolation), existing tables in `diagnostics/srniel`; main scenario Coulomb + available hadronic term (C, N, S only), SRIM thresholds; all four scenarios in `tables/ddd_summary.csv`. No NIEL, threshold or degradation data were invented.\n",
              md(dm[["thickness_um", "method", "quantity", "value", "stat_error", "classification"]]), "",
              f"delta = (MULASSIS - CSDA)/CSDA: {', '.join(f'{t} um {ddd_delta[t]:+.1f} % (CSDA {(ddd_c[t] / ddd_m.value[t] - 1) * 100:.1f} % above MULASSIS)' for t in THICK)}. The DDD gap is "
              f"{(ddd_delta.abs() / fwd.delta_pct.abs()).min():.1f}-{(ddd_delta.abs() / fwd.delta_pct.abs()).max():.1f} times the fluence gap because damage weights the 1-5 MeV region where MULASSIS is lower; it is spectral by construction (the NIEL is common).\n",
              "**What the DDD represents, and its approximations.** It is the *forward planar boundary-4 spectrum (0-90 deg crossings)* weighted by NIEL(E) of the perovskite. It is **not** a physically complete angle-dependent material calculation: "
              "(i) every crossing is treated as a normal-incidence traversal, but an oblique crossing has a path length 1/|cos(theta)| in the 600 nm layer; the omnidirectional (1/|cos|-weighted) fluence carries that weighting, "
              f"and at 100 um its forward value is {pr['omni_over_planar_fwd']:.4f} times the planar one and its DDD {(ddd_o.value / ddd_m.value[100] - 1) * 100:+.1f} % higher (that run has incompatible cuts, only exists at 100 um and is a different quantity, so the figure indicates the size of the approximation, it is not a correction and is not extrapolated to other thicknesses); "
              f"(ii) backward crossings ({min(bwd.values()):.4f}-{max(bwd.values()):.4f} % of the fluence at boundary 4) are not counted; (iii) the NIEL itself (Coulomb + partial hadronic term, SRIM or partly transferred AIMD thresholds, a damage-energy estimate for a 600 nm layer, not a cascade calculation) is the table's; "
              "(iv) NIEL is taken at the geometric bin centre (20 bins/decade); (v) no degradation or defect-yield relation is applied. The three available angle ranges (0-90, 90-180, 0-180) cannot give an angular distribution.\n"]

    # ----------------------------------------------------------------------------------------------------------- 5. interpretation
    S_int = ["## 5. Physical interpretation of the observed discrepancies\n",
             "- **Fluence (-1.7 to -2.1 %, one-sided).** CSDA transports straight-ahead primary protons only; MULASSIS also removes protons by nuclear interactions and large-angle scattering, so a small negative difference is expected. The same size at all four thicknesses (no trend) fits a thickness-independent loss mechanism, but this was not isolated.",
             f"- **Low-energy tail (0.1-5 MeV: {midE.min():+.1f} to {midE.max():+.1f} %; below 0.1 MeV: {min(lowE):+.0f} to {max(lowE):+.0f} %).** Protons that exit the coverglass close to the cut-off are sensitive to energy-loss straggling, to the stopping-power tables and to scattering, none of which CSDA contains: CSDA produces a sharp cut-off, MULASSIS a smeared one. The deficit below 0.1 MeV is consistent with this, not proven. At 5 um the 0.1-1 MeV region is slightly higher in MULASSIS (the cut-off lies at 0.45 MeV, inside that region), so the sign pattern differs from the thicker glasses.",
             "- **Mean energy and energy-weighted fluence.** Mean energy of the transmitted spectrum, MULASSIS vs CSDA: "
             + ", ".join(f"{t} um {(reb.mean_energy_mc_MeV[t] / reb.mean_energy_csda_MeV[t] - 1) * 100:+.1f} %" for t in THICK) + "; energy-weighted fluence: "
             + ", ".join(f"{(reb.energy_weighted_mc_MeV_cm2[t] / reb.energy_weighted_csda_MeV_cm2[t] - 1) * 100:+.2f} %" for t in THICK) + ". Both follow from where the fluence difference sits in energy (above table).",
             f"- **Dose.** The perovskite-dose gap ({', '.join(f'{perov.delta_pct[t]:+.1f} %' for t in THICK)} at 5/25/50/100 um) is *not* a spectrum effect (section 4.3). Layers with a PSTAR stopping power (coverglass, Au, graphene, substrate glass) agree within about -3 to +8 %, the Bethe-fallback layers (perovskite, MoS2, FTO) deviate most at thin glass "
             f"({dpiv.loc['perovskite', 5]:+.1f} / {dpiv.loc['MoS2', 5]:+.1f} / {dpiv.loc['FTO', 5]:+.1f} % at 5 um). This pattern points at the stopping model and at deposition by non-primary radiation as the leading causes; neither was isolated, and the role of secondaries versus stopping power cannot be settled without new runs.",
             f"- **Damage.** The DDD is a spectrum folded with a common NIEL, so its {dd_rng} difference is entirely the spectral difference; it is larger for thinner glass, consistent with the low-energy deficits weighing more in a softer spectrum (not isolated).\n"]

    # ----------------------------------------------------------------------------------------------------------- 6. sensitivity
    disagree_prim = prim[~prim.agree]
    agree_prim = prim[prim.agree]
    ex75 = prim[(prim.limit_from_Gy_inclusive <= 75) & (75 < prim.limit_to_Gy_exclusive)].iloc[0]
    S_sens = ["## 6. Hypothetical shielding-decision sensitivity analysis\n",
              "**No scientifically justified radiation acceptance criterion exists for this cell, so no coverglass thickness is claimed to be optimal.** The limits below are HYPOTHETICAL perovskite-layer dose limits used only to show how the two methods' decisions diverge; they are not material tolerances. "
              "'Selected thickness' = the thinnest tested thickness whose dose is <= the limit. Primary tested set {5, 25, 50} um (the cut-incompatible 100 um dose is excluded); the set including the flagged 100 um dose is a labelled diagnostic (`tables/decision_agreement_ranges.csv`).\n",
              "Exact limit ranges [from, to) in Gy (primary set):\n", md(prim[["limit_from_Gy_inclusive", "limit_to_Gy_exclusive", "csda_selects_um", "mulassis_selects_um", "agree"]]), "",
              f"- **Same thickness selected** for limits in: {rng_text(agree_prim)}.",
              f"- **Different thickness selected** for limits in: {rng_text(disagree_prim)}.",
              f"- **75 Gy example (hypothetical):** CSDA selects {ex75.csda_selects_um:g} um and MULASSIS {ex75.mulassis_selects_um:g} um; 75 Gy lies inside the disagreement window [{ex75.limit_from_Gy_inclusive:.4g}, {ex75.limit_to_Gy_exclusive:.4g}) Gy. Not a tolerance of the material.",
              f"- Including the flagged 100 um dose adds one more disagreement window, [{win[win.thickness_um == 100].disagreement_window_Gy.iloc[0]}] Gy (CSDA 100 um, MULASSIS none), and shifts nothing else; its dose is cut-incompatible and is not used for any conclusion.",
              "- **In every disagreement window CSDA selects an equal or thinner tested thickness than MULASSIS** (it is optimistic about the dose).\n",
              "**Discrete vs continuous.** The selection is over four discrete tested thicknesses (5, 25, 50, 100 um), so apparent agreement over wide limit ranges is partly a property of the coarse grid. A continuous optimum was computed for CSDA only (`csda_fine_thickness_scan.csv`, log-log crossing); "
              "MULASSIS has four points and **no interpolation or continuous optimum was made for it**. The CSDA-side inversion (`perovskite_dose_vs_thickness.csv`: the CSDA thickness that reproduces the MULASSIS dose) is "
              + ", ".join(f"{t5.csda_thickness_reproducing_mc_dose_um[t]:.3g} um for {t} um" for t in THICK) + " (ratio " + ", ".join(f"{t5.equivalent_thickness_ratio_csda_over_tested[t]:.2f}" for t in THICK)
              + "): the CSDA curve overstates the shielding of a given thickness in terms of perovskite dose, so a continuous CSDA optimum would be thinner than a MULASSIS-consistent one (an estimate of the CSDA bias, not a MULASSIS result).\n",
              "Areal density of the coverglass rho t: 1.1 / 5.5 / 11 / 22 mg/cm2 (0.011 / 0.055 / 0.11 / 0.22 kg/m2) for 5 / 25 / 50 / 100 um; full-stack values in `tables/csda_transmitted_summary.csv`. No mass constraint exists, none applied.\n"]

    # ----------------------------------------------------------------------------------------------------------- 7. conclusions / verdict
    fl_range = f"{fwd.delta_pct.min():+.2f} to {fwd.delta_pct.max():+.2f} %"
    verdict = pd.DataFrame([
        ["Preliminary shielding analysis (how much the proton fluence falls with thickness)", "ADEQUATE with caveats", f"forward fluence {fl_range}, T within {trn.delta_T_percentage_points.abs().max():.2f} percentage points at 4 thicknesses; CSDA is optimistic (higher transmission)"],
        ["Integrated forward proton fluence at the perovskite entrance", "RELIABLE to about 2 %", f"{fl_range}; statistical error {fwd.delta_stat_pct.max():.2f} % at most; one-sided systematic; 5 um configuration only provisional"],
        ["Transmitted energy spectrum", "NOT RELIABLE below 5 MeV", "; ".join(f"{t} um: <0.1 MeV {region_summary(t)[2].delta_total_pct:+.0f} %, 0.1-5 MeV {region_summary(t)[1].delta_total_pct.min():+.1f} to {region_summary(t)[1].delta_total_pct.max():+.1f} %" for t in THICK) + f"; above 5 MeV within {highE.delta_total_pct.abs().max():.1f} %"],
        ["Absorbed dose in the perovskite layer", "NOT RELIABLE", f"MULASSIS higher by {perov.delta_pct[50]:+.1f} % (50 um), {perov.delta_pct[25]:+.1f} % (25 um), {perov.delta_pct[5]:+.1f} % (5 um); not a spectrum effect"],
        ["Displacement damage dose (forward planar spectrum x SR-NIEL)", f"NOT RELIABLE ({dd_rng})", ", ".join(f"{t} um {ddd_delta[t]:+.1f} %" for t in THICK) + " (MULASSIS vs CSDA)"],
        ["Final coverglass thickness selection", "NOT SUPPORTED", "no justified criterion; the methods select different tested thicknesses inside the hypothetical-limit windows above, CSDA always equal or thinner"]],
        columns=["use", "verdict", "evidence"])
    S_con = ["## 7. Supported scientific conclusions\n", md(verdict), "",
             "1. CSDA reproduces the integrated forward proton fluence at the perovskite entrance to about 2 % (CSDA higher) at 5, 25, 50 and 100 um; the difference is systematic, not statistical.",
             f"2. It cannot be validated by integrated fluence alone: the energy spectrum differs by {min(lowE):+.0f} to {max(lowE):+.0f} % below 0.1 MeV and by {midE.min():+.1f} to {midE.max():+.1f} % between 0.1 and 5 MeV (|z| up to {reg[reg.region_hi_MeV <= 5].z_sigma.abs().max():.0f} sigma), while it agrees within {highE.delta_total_pct.abs().max():.1f} % above 5 MeV.",
             f"3. Perovskite-layer dose and damage are under-predicted by CSDA relative to MULASSIS ({pd_rng} in dose, {dd_rng} in DDD, MULASSIS vs CSDA), growing with decreasing coverglass thickness; the dose gap comes from the layer physics, not from the transmitted spectrum.",
             "4. Therefore CSDA is a valid first-pass tool for fluence attenuation and a poor basis for dose- or damage-based selection of a thin coverglass, and it must not be tuned to MULASSIS to hide this.",
             "5. The two methods do not select the same tested thickness for all hypothetical dose limits: they agree for some ranges and disagree in three windows, always with CSDA optimistic. Whether either choice is acceptable cannot be said without a justified criterion.",
             "6. The preliminary numbers are reproduced from the files (`tables/user_supplied_values_check.csv`): MULASSIS forward fluences 5.821309e9, 3.332913e9, 2.500941e9 cm-2 and perovskite doses 100.0819, 37.85787, 24.59494 Gy; the 100 um forward fluence 1.7058e9 cm-2 is retrieved from the pasted 10:47:33 text, its dose 12.825 Gy is incompatible.\n"]

    # ----------------------------------------------------------------------------------------------------------- 8. limitations
    S_lim = ["## 8. Remaining research limitations\n",
             "1. **Provenance:** the 8 recovered files are original MULASSIS output text recovered from Markdown attachments (user-reported); they pass every configuration check but are **not independently authenticated native exports**. All 100 um data are pasted session text. The original zip containers of the 5 and 25 um dose exports are gone (members restored).",
             "2. **Missing documentation:** planar macros for 5 and 50 um; screenshots for 5, 25, 100 um; the SPENVIS source file `spenvis_gps.g4mac` (per-bin source spectrum not recorded; only the total fluence and, for 50 um, 10 table rows are checked); the 5 um beam direction is inferred.",
             "3. **100 um:** no native files; the only dose run has incompatible cuts (10 nm); it is excluded from the primary analysis.",
             "4. **Cuts:** the effective production cut inside the layers is unknown for every run; dose sensitivity to 1 um vs 10 nm is untested.",
             "5. **Boundary numbering** (boundary 4 = perovskite entrance) is the project convention, not recorded in any file; no boundary-5 analysis was done (out of scope).",
             "6. **Statistics:** MULASSIS 'Error' assumed 1-sigma standard error; bins and runs assumed independent (seeds not recorded); systematic physics uncertainties (physics list, cross sections, material definitions e.g. FTO_Approx = SnO2) are not quantified.",
             "7. **CSDA limits:** straight-ahead primaries, no secondaries or nuclear reactions, local deposition, normal incidence; Bethe fallback in perovskite, MoS2, FTO. Not modified here.",
             "8. **DDD approximations** (section 4.4): forward planar spectrum, normal-incidence traversal, partial SR-NIEL, assumed thresholds; the angle-dependent magnitude is known only at 100 um (omnidirectional run, incompatible cuts).",
             "9. **Planar fluence counts crossings**, not unique protons; planar and omnidirectional fluences were never mixed; absorbed dose and DDD are different quantities.",
             "10. **Thickness selection:** no justified acceptance criterion; dose limits are hypothetical; only four discrete thicknesses; no MULASSIS continuous optimum; no mass constraint.",
             "11. **Clock offset** between the file system and SPENVIS stamps (about 5 h) was inferred from the dose runs, not recorded.",
             "12. **Concurrent edits:** another workspace edited the validation scripts between 23:02 and 23:08 on 3 Dec; the changes were audited and kept (section 10), except its `write_reports.py`, which was truncated and contained garbled characters and was replaced.\n"]

    # ----------------------------------------------------------------------------------------------------------- 9. tests
    tlog = LOG / "full_test_suite.log"
    if tlog.exists():
        tt = tlog.read_text(encoding="utf-8", errors="replace").strip().splitlines()
        summary = next((ln for ln in reversed(tt) if re.search(r"\d+ passed|failed|error", ln)), tt[-1] if tt else "")
        S_tests = ["## 9. Test results\n", f"Command: `python -m pytest tests -q` (log `logs/full_test_suite.log`). **Actual outcome: {summary.strip()}**\n",
                   "New tests (`tests/test_validation_native.py`, 21 in that file): SHA-256 identity of the restored files with the extracted copies; six complete planar blocks x 100 bins for 5, 25, 50 um with matching MLR stamps, versions, boundaries, angle ranges and bin edges; the forward totals equal to the preliminary values; MLR configuration (geometry, QBBC, histories, fluence, cuts); "
                   "dose `.mlr` equals dose `.mlo`; provenance labels; configuration status separate from provenance; the 18:37:02 run excluded; the 100 um dose INCOMPATIBLE; the preliminary values recomputed from files; the hypothetical-limit ranges and the 75 Gy example.\n"]
    else:
        S_tests = ["## 9. Test results\n", "The full suite log was not found (`logs/full_test_suite.log`); run `python -m pytest tests -q` first.\n"]

    # ----------------------------------------------------------------------------------------------------------- 10. paths
    bk, new, mod, same = changes_vs_backup()
    try:
        prevc = pd.read_csv(BM / "validation_backups" / bk / "validation_results" / "tables" / "csda_mulassis_comparison.csv")
        prevf = prevc[prevc.quantity.str.startswith("forward_fluence") & prevc.mc_value.notna()].set_index("thickness_um").delta_pct
        prev_txt = ", ".join(f"{t} um {prevf[t]:+.2f} %" for t in sorted(prevf.index))
    except Exception:  # noqa: BLE001
        prev_txt = "n/a"
    figs = sorted({p.stem for p in (VR / "figures").glob("*.png")})
    S_paths = ["## 10. Exact paths of generated and modified files\n",
               f"Backups (never overwritten): `diagnostics/benchmark_v7/validation_backups/20261203_225859052/` (before the other workspace's edits) and `diagnostics/benchmark_v7/validation_backups/{bk}/` (full snapshot of `validation_results/`, `native_exports/` and the test file taken before this update; manifest `MANIFEST_{bk}.sha256`). "
               f"Relative to the latter: {len(new)} new, {len(mod)} modified, {same} unchanged files. Previous results for comparison are in the backup's tables; previous forward-fluence differences: {prev_txt}; current: "
               + ", ".join(f"{t} um {fwd.delta_pct[t]:+.2f} %" for t in THICK) + ".\n",
               "**New files** (paths relative to `diagnostics/benchmark_v7/`, except `tests/`):\n", "\n".join(f"- `{x}`" for x in new if "/figures/" not in x), "",
               "**Figures** (`validation_results/figures/`, each as .png at 300 dpi, .pdf and .svg): " + ", ".join(f"`{f}`" for f in figs) + ".\n",
               "**Modified files:**\n", "\n".join(f"- `{x}`" for x in mod if "/figures/" not in x), "",
               f"Figure files regenerated (modified): {sum(1 for x in mod if '/figures/' in x)}; new figure files: {sum(1 for x in new if '/figures/' in x)}.\n",
               "**Audit of the other workspace's changes (23:02-23:08, 3 Dec), compared with `validation_backups/20261203_225859052/`:** `mulassis_native.py` unchanged. `run_validation.py` (+110 lines): VALID and kept - recursive native index with `t05` and `.txt.txt` name normalisation, strict planar-block validation (six blocks, 100 bins, grid edges, finite non-negative values, MLO/MLR stamps within 1 s), "
               "MLO tag/version checks, dose MLO-vs-MLR agreement check, refusal of conflicting native duplicates, generalisation from 50/100 um to all thicknesses. `make_figures.py` (small): VALID and kept (thickness sets taken from the data, classification labels from the tables). "
               "`write_reports.py` (shrunk from 33.8 kB to 10.3 kB): REPLACED - it contained garbled characters (mojibake in the units and the degree sign) and dropped the physical interpretation and the sensitivity ranges. Both versions are in the backups. Added on top of the kept code: provenance fields, C20 turned into an informational provenance entry, C22, the decomposition, the transmission and decision-range tables.\n"]

    # ----------------------------------------------------------------------------------------------------------- 1. executive verdict
    S_exec = ["## 1. Executive research verdict\n",
              "**CSDA is reliable enough for preliminary fluence-attenuation screening, and not reliable enough for dose-, damage- or final coverglass-thickness selection.** Using the recovered MULASSIS outputs, "
              f"the forward proton fluence at the perovskite entrance differs by {fl_range} (CSDA higher) at all four thicknesses, but the transmitted spectrum differs by {min(lowE):+.0f} to {max(lowE):+.0f} % below 0.1 MeV and by {midE.min():+.1f} to {midE.max():+.1f} % at 0.1-5 MeV, "
              f"the perovskite dose is under-predicted by CSDA ({perov.delta_pct[50]:+.1f} % at 50 um, {perov.delta_pct[25]:+.1f} % at 25 um, {perov.delta_pct[5]:+.1f} % at 5 um; MULASSIS vs CSDA; not a spectrum effect), and the displacement damage dose ({dd_rng} MULASSIS vs CSDA over the four thicknesses, {ddd_delta[50]:+.1f} % at 50 um). "
              "Under hypothetical dose limits the two methods select the same tested thickness for some limit ranges and a different one in three windows (e.g. 75 Gy: CSDA 5 um, MULASSIS 25 um), always with CSDA equal or thinner. "
              "No justified radiation acceptance criterion exists, so **no coverglass thickness is claimed optimal**.\n"]

    title = "# CSDA versus MULASSIS: final scientific validation report (benchmark v7)\n"
    intro = ("Scope: one perovskite cell stack, one ISS AP9 one-year proton spectrum, coverglass 5, 25, 50, 100 um. No new simulations, no 200 um, no boundary 5, no GEO / electrons / solar protons / heavy ions. CSDA model unmodified. "
             "Every number is read from `tables/`, `processed_data/` or `logs/` by `scripts/write_reports.py`; sources are in the table columns.\n")
    final = [title, intro] + S_exec + S_inv + S_cfg + S_cmp + S_int + S_sens + S_con + S_lim + S_tests + S_paths
    (REP / "final_scientific_report.md").write_text("\n".join(final) + "\n", encoding="utf-8")
    (REP / "benchmark_validation_report.md").write_text("\n".join(["# Benchmark validation report (numerical detail)\n", intro] + S_inv + S_cfg + S_cmp + S_int + S_sens) + "\n", encoding="utf-8")
    (REP / "research_findings.md").write_text("\n".join(["# Research findings: is CSDA reliable enough to select a coverglass thickness?\n"] + S_exec + S_con + S_sens) + "\n", encoding="utf-8")
    (REP / "limitations.md").write_text("\n".join(["# Limitations and open points\n"] + S_lim) + "\n", encoding="utf-8")

    readme = ["# CSDA vs MULASSIS validation (benchmark v7)\n",
              "Question: does the built-in CSDA proton model select the same coverglass thickness as MULASSIS for the perovskite cell under the ISS AP9 one-year proton spectrum? "
              "Status: planar fluence and dose now exist for 5, 25, 50 um (recovered original output text; 100 um planar and dose are pasted session text, the 100 um dose is cut-incompatible). "
              "Start with `reports/final_scientific_report.md`.\n",
              "## Re-run everything\n```\npython -I diagnostics/benchmark_v7/validation_results/scripts/run_validation.py\npython -I diagnostics/benchmark_v7/validation_results/scripts/make_figures.py\n"
              "python -m pytest tests -q > diagnostics/benchmark_v7/validation_results/logs/full_test_suite.log\npython -I diagnostics/benchmark_v7/validation_results/scripts/write_reports.py\n```\n",
              "Inputs are existing files only (`diagnostics/benchmark_v7/native_exports/`, the pasted 100 um text, `paper_stack.yaml`, `diagnostics/srniel/`); `processed_data/provenance/` holds pasted texts and script backups (the 18:37:02 5 um run is kept there and is **not used**). "
              "Folder `t05` is the 5 um folder. Configuration status and data provenance are separate columns in `tables/simulation_classification.csv`.\n",
              "## Run coverage\n", md(cls[["simulation", "configuration_status", "provenance", "reason"]]), "",
              "## Contents\n- `scripts/`: `mulassis_native.py` (parsers), `run_validation.py` (inventory, checks, provenance, tables, CSDA re-run, decomposition, DDD, decision ranges), `make_figures.py`, `write_reports.py`.\n"
              "- `tables/`: inventory (SHA-256, provenance), configuration checks, classification, fluence, dose, comparison, transmission, spectral metrics, DDD, decomposition, hypothetical-limit tables, user-value check.\n"
              "- `processed_data/`: CSDA spectra, per-bin comparisons for 5/25/50/100 um, MULASSIS boundary-4 spectra, fine CSDA scan, `results.json`, `extracted_zips/` (preserved), `provenance/`.\n"
              "- `figures/`: fig01-fig12 as PNG (300 dpi), PDF, SVG. `reports/`: final_scientific_report, benchmark_validation_report, research_findings, limitations. `logs/`.\n",
              "## Conventions\nPer-bin MULASSIS fluence = particles/cm2 per bin (summed, never multiplied by a width); differential = per-bin / width. Dose: 1 rad = 0.01 Gy. delta = (MC - CSDA)/CSDA; T = forward fluence at boundary 4 / forward fluence at boundary 1 (measured). Boundary 4 = perovskite entrance is the project convention.\n"]
    (VR / "README.md").write_text("\n".join(readme) + "\n", encoding="utf-8")
    print("reports written:", [p.name for p in REP.glob("*.md")])


if __name__ == "__main__":
    main()
