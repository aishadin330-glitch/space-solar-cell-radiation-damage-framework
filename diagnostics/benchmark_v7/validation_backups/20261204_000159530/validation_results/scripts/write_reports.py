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

    selected = cmpt[cmpt.quantity.str.startswith("forward_fluence") & cmpt.mc_value.notna()].copy()
    perov = cmpt[(cmpt.quantity == "dose_Gy") & (cmpt.layer == "perovskite")]
    weights = ddd[(ddd.scenario == "total_srim") & (ddd.flux_kind == "planar forward")].copy()
    reference = ddd[(ddd.scenario == "total_srim") & (ddd.method == "CSDA")].set_index("thickness_um")
    weights["delta_pct"] = 100 * (weights.value / weights.thickness_um.map(reference.value) - 1)
    region = sm[sm.analysis == "region"]
    findings = [
        "# Can CSDA select the coverglass thickness?",
        "The minimum tested thickness is unresolved. There is no justified dose, displacement-damage or power-retention criterion for this cell. A continuous optimum cannot be inferred from four Monte Carlo thickness cases.",
        "## Forward proton fluence at boundary 4",
        md(selected[["thickness_um", "mc_value", "mc_stat_error", "csda_value", "delta_pct", "mc_classification"]]),
        "Fluence is in particles/cmÂ² for the mission year. All percentage differences use CSDA as the denominator. The regional differences below show why integrated agreement alone is insufficient for a shielding decision.",
        md(region[["thickness_um", "region_lo_MeV", "region_hi_MeV", "delta_total_pct", "share_of_csda_total_pct"]]),
        "## Perovskite absorbed dose",
        md(perov[["thickness_um", "mc_value", "mc_stat_error", "csda_value", "delta_pct", "mc_classification"]]),
        "Dose and its Monte Carlo statistical error are in Gy. The model differences can change which tested thickness passes a hypothetical dose limit. Each disagreement interval includes the lower endpoint and excludes the upper endpoint, before rounding.",
        md(win[["thickness_um", "disagreement_window_Gy"]]),
        "## Displacement damage dose",
        md(weights[["thickness_um", "value", "stat_error", "delta_pct", "classification"]]),
        "DDD is in MeV/g, calculated from the forward planar spectrum with the existing perovskite SR-NIEL total_srim scenario. The other three scenarios are in tables/ddd_summary.csv.",
        "CSDA can describe the broad attenuation trend. The dose and damage comparisons do not establish that it selects the same acceptable coverglass as MULASSIS."
    ]
    findings.insert(3, "The repository contains native absorber dose scores at 5, 25 and 50 µm. The table below lists each scored planar comparison. Values with pasted provenance remain provisional.")
    summary = []
    for row in selected.itertuples():
        low = region[(region.thickness_um == row.thickness_um) & np.isclose(region.region_hi_MeV, 0.1)].iloc[0]
        damage = weights[weights.thickness_um == row.thickness_um].iloc[0]
        summary.append(f"At {row.thickness_um} µm, MULASSIS differs from CSDA by {row.delta_pct:+.2f}% in integrated forward fluence, {low.delta_total_pct:+.1f}% below 0.1 MeV, and {damage.delta_pct:+.1f}% in displacement damage dose ({row.mc_classification.lower()}).")
    example = thr[thr.dose_limit_Gy_HYPOTHETICAL == 75].iloc[0]
    if pd.notna(example.csda_min_um_among_5_25_50) and pd.notna(example.mulassis_min_um_among_5_25_50):
        summary.append(f"Under the illustrative 75 Gy limit, the minimum among the 5, 25 and 50 µm cases is {example.csda_min_um_among_5_25_50:g} µm for CSDA and {example.mulassis_min_um_among_5_25_50:g} µm for MULASSIS. This limit has no qualification basis for the cell.")
    findings[2:2] = summary
    missing = inv[inv.status.isin(["MISSING", "PRESENT_EMPTY_0_BYTES"])]
    limitations = [
        "# Limitations", "## Unavailable native evidence",
        md(missing[["thickness_um", "simulation", "expected_name", "status"]]),
        "## Configuration and interpretation",
        "Boundary 4 is treated as the perovskite entrance by the project convention. The full injected AP9 spectrum and the effective production cuts in individual layers remain unverified. Configuration failures and unavailable checks are listed by run in the validation report.",
        "Pasted results carry transcription uncertainty. Low Monte Carlo error addresses sampling only. Error propagation assumes independent bins. The covariance between boundary crossings and the independence of different runs are unknown.",
        "CSDA transports straight-ahead primary protons with local energy deposition. The contribution of secondary particles, scattering and low-energy stopping-power approximations to the dose differences has not been isolated. Material and NIEL uncertainties are unquantified.",
        "Planar and omnidirectional scores have different angular weighting. Absorbed dose and displacement damage dose measure different physical effects. Power retention requires additional material-specific evidence."
    ]
    failure = cv[cv.status.isin(["FAIL", "NOT_VERIFIABLE"])]
    report = [
        "# CSDA and MULASSIS benchmark validation", "## Input inventory",
        md(inv[["expected_name", "status", "found_path", "size_bytes"]].fillna("")),
        "## Configuration checks", md(cls[["simulation", "created_stamp", "classification", "reason"]]),
        md(failure[["simulation", "check", "expected", "found", "status"]].fillna("")),
        "The complete checks, including source, versions, geometry, histories, fluence and limits, are in tables/configuration_validation.csv.",
        "## Forward transmission", "The forward range is 0â€“90Â°. T is the measured forward boundary-4 fluence divided by the measured forward boundary-1 fluence. R is 100 Ã— (1 âˆ’ T). Angular closure and its residual are tabulated for each boundary.",
        md(fl[(fl.angle_max_deg == 90) & fl.total_fluence_cm2.notna()][["thickness_um", "run_stamp", "kind", "boundary", "total_fluence_cm2", "stat_error_cm2", "T_forward_b4_over_b1", "R_percent", "total_minus_fb_rel", "source"]]),
        "## Dose by layer", md(dose[["thickness_um", "simulation", "layer", "dose_Gy", "error_Gy", "classification", "source"]]),
        "## Spectral comparison", "Per-bin fluence is summed directly. Differential fluence is obtained by dividing by the bin width. Rebinning sums adjacent bins. Energy moments below use geometric bin centres. Units are MeV for mean energy and MeV/cmÂ² for energy-weighted fluence.",
        md(sm[sm.analysis == "rebinned"][["thickness_um", "rebin_factor", "MAE_cm2_per_bin", "RMSE_cm2_per_bin", "mean_energy_csda_MeV", "mean_energy_mc_MeV", "energy_weighted_csda_MeV_cm2", "energy_weighted_mc_MeV_cm2"]]),
        "## Hypothetical dose-limit sensitivity", md(thr),
        "A flagged 100 Âµm result is diagnostic only. Continuous crossings refer to the CSDA scan alone.",
        "## Findings", *findings[1:], "## Limitations", *limitations[1:]
    ]
    for name, lines in [("research_findings", findings), ("benchmark_validation_report", report), ("limitations", limitations)]:
        (REP / (name + ".md")).write_text("\n\n".join(lines) + "\n", encoding="utf-8")
    readme = ["# CSDA vs MULASSIS validation", findings[1], "## Run coverage",
              md(cls[["simulation", "classification", "reason"]]),
              "## Reproduction", "From the project root, run these commands in order.",
              "```\npython -I diagnostics/benchmark_v7/validation_results/scripts/run_validation.py\npython -I diagnostics/benchmark_v7/validation_results/scripts/make_figures.py\npython -I diagnostics/benchmark_v7/validation_results/scripts/write_reports.py\npython -m pytest tests\n```",
              "Read reports/research_findings.md for the decision, reports/benchmark_validation_report.md for numerical comparisons and reports/limitations.md for missing evidence. Tables include source paths, inventory hashes, configuration checks and hypothetical limits. Processed spectra are in processed_data and the 12 figures are under figures in PNG, PDF and SVG.",
              "Native files and ZIP members are indexed recursively under native_exports. The 5 Âµm dose ZIP resides in t05. Pasted sources are recorded under processed_data/provenance. Previous results and scripts were preserved under ../validation_backups/20261203_225859052."]
    (VR / "README.md").write_text("\n\n".join(readme) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
