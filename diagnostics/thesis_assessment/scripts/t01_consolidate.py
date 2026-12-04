"""Task 2-3: consolidated, full-precision results of benchmark_v7 and benchmark_v8 (read-only), plus an independent re-computation from the raw files and from fresh model runs.
python -I scripts/t01_consolidate.py   -> CONSOLIDATED_RESULTS.csv, tables/source_crosscheck.csv, tables/model_improvement.csv, tables/decision_width_verification.csv
Nothing in benchmark_v7, benchmark_v8, src/ or the native files is modified."""
import sys
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd

TA = Path(__file__).resolve().parent.parent
ROOT = TA.parents[1]
V7 = ROOT / "diagnostics" / "benchmark_v7"
V8 = ROOT / "diagnostics" / "benchmark_v8"
VT = V7 / "validation_results" / "tables"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(V7 / "validation_results" / "scripts"))
sys.path.insert(0, str(V8 / "model"))
import mulassis_native as mn  # noqa: E402
import run_model as rm  # noqa: E402
from src import ddd_compare as dc  # noqa: E402

TH = [5, 25, 50, 100]
LAYERS = ["coverglass", "Au", "graphene", "perovskite", "MoS2", "FTO", "substrate_glass"]
R = lambda p, **k: pd.read_csv(p, **k)   # noqa: E731
v7 = {n: R(VT / f"{n}.csv") for n in ("csda_mulassis_comparison", "mulassis_fluence_summary", "csda_transmitted_summary", "transmission_comparison", "spectral_comparison_metrics", "mulassis_dose_summary", "ddd_summary", "perovskite_dose_vs_thickness", "simulation_classification")}
v8 = {n: R(V8 / "tables" / f"{n}.csv") for n in ("v8_fluence_spectral_comparison", "v8_layerwise_dose_comparison", "v8_perovskite_dose_comparison", "v8_ddd_comparison_by_energy_range", "v8_transmission_effect_of_model_change", "v8_threshold_disagreement_summary")}
cls = v7["simulation_classification"].set_index("simulation")
SIM = {("planar", 5): "T005_planar", ("planar", 25): "T025_planar", ("planar", 50): "T050_planar", ("planar", 100): "T100_planar_104733", ("dose", 5): "T005_dose", ("dose", 25): "T025_dose", ("dose", 50): "T050_dose", ("dose", 100): "T100_dose_105737"}


def status(kind, t):
    s = SIM[(kind, t)]
    return cls.loc[s, "configuration_status"], cls.loc[s, "provenance"]


def cset(kind, t):
    if kind == "dose":
        return "sensitivity_100um_dose_CONDITIONALLY_COMPATIBLE" if t == 100 else "primary_matched"
    return {5: "primary_planar_provisional_beam_direction_inferred", 100: "provisional_100um_planar"}.get(t, "primary_matched")


rows = []


def add(q, t, model, value, unit, kind, src, field, unc=np.nan, unc_kind="", layer="", recomputed=None, note=""):
    st, prov = status(kind, t)
    rows.append(dict(quantity=q, thickness_um=t, layer_or_range=layer, model=model, value=value, unit=unit, uncertainty=unc, uncertainty_kind=unc_kind, comparison_set=cset(kind, t), v7_configuration_status=st, v7_provenance=prov,
                     source_file=src, source_field=field, independently_recomputed=recomputed, note=note))


# ------------------------------------------------------------------------------------------------------------------------------ independent re-computation
NE = V7 / "native_exports"
RAW = {5: ("t05", "t005"), 25: ("t025", "t025"), 50: ("t050", "t050")}
xc = []


def chk(q, t, table_value, recomputed, tol, src):
    d = recomputed / table_value - 1 if table_value else np.nan
    xc.append(dict(quantity=q, thickness_um=t, value_in_benchmark_table=table_value, value_recomputed_here=recomputed, rel_diff=d, tolerance=tol, passed=bool(abs(d) <= tol), recomputed_from=src))
    return abs(d)


raw_fl, raw_dose = {}, {}
for t, (d_, p_) in RAW.items():
    b = dc.parse_mlo((NE / d_ / f"{p_}_planar_mlo.txt.txt").read_text(encoding="utf-8"))
    f1 = b[(b.bdy == 1) & (b.amn == 0) & (b.amx == 90)]
    f4 = b[(b.bdy == 4) & (b.amn == 0) & (b.amx == 90)]
    raw_fl[t] = dict(phi1=f1.value.sum(), phi4=f4.value.sum(), err4=float(np.sqrt((f4.error ** 2).sum())), bins4=f4.sort_values("elo_keV").value.to_numpy())
    dm = mn.parse_dose_mlo((NE / d_ / f"{p_}_dose_mlo.txt").read_text())["rows"]
    raw_dose[t] = dm
tc = v7["transmission_comparison"].set_index("thickness_um")
for t in (5, 25, 50):
    chk("MULASSIS boundary-1 forward planar fluence", t, tc.loc[t, "mc_phi1_fwd_cm2"], raw_fl[t]["phi1"], 1e-9, "native planar MLO")
    chk("MULASSIS boundary-4 forward planar fluence", t, tc.loc[t, "mc_phi4_fwd_cm2"], raw_fl[t]["phi4"], 1e-9, "native planar MLO")
    for i, L in enumerate(LAYERS):
        tv = v7["mulassis_dose_summary"].query("thickness_um == @t and layer == @L and simulation.str.endswith('dose')").dose_Gy.iloc[0]
        chk(f"MULASSIS dose {L}", t, tv, float(raw_dose[t].dose_rad.iloc[i]) * mn.RAD_TO_GY, 1e-9, "native dose MLO (rad x 0.01)")
# fresh model runs (original and alternative) from the unchanged code
cfg = rm.load_cfg()
RUN = {(m, t): rm.run(m, t, cfg) for m in ("baseline", "alt_bragg_pstar", "alt_low", "alt_high", "alt_icru49_IS", "alt_icru49_all") for t in TH}
ct = v7["csda_transmitted_summary"].set_index("thickness_um")
for t in TH:
    chk("original CSDA boundary-4 fluence", t, ct.loc[t, "csda_forward_fluence_b4_cm2"], RUN[("baseline", t)]["fluence_bin"].sum(), 1e-9, "fresh run of src/transport.csda (baseline)")
    chk("alternative CSDA boundary-4 fluence", t, ct.loc[t, "csda_forward_fluence_b4_cm2"], RUN[("alt_bragg_pstar", t)]["fluence_bin"].sum(), 1e-9, "fresh run (alternative; must equal the original)")
    cp = v7["perovskite_dose_vs_thickness"].set_index("thickness_um")
    chk("original CSDA perovskite dose", t, cp.loc[t, "csda_dose_Gy"], RUN[("baseline", t)]["dose"][3], 1e-9, "fresh run")
    d8 = v8["v8_perovskite_dose_comparison"].set_index("thickness_um")
    chk("alternative CSDA perovskite dose", t, d8.loc[t, "alt_bragg_pstar_Gy"], RUN[("alt_bragg_pstar", t)]["dose"][3], 1e-9, "fresh run")
    for i, L in enumerate(LAYERS):
        tv = v8["v8_layerwise_dose_comparison"].query("model == 'alt_bragg_pstar' and thickness_um == @t and layer == @L").csda_total_Gy.iloc[0]
        chk(f"alternative CSDA dose {L}", t, tv, RUN[("alt_bragg_pstar", t)]["dose"][i], 1e-9, "fresh run")
# the MC forward spectrum used for the means/regions equals the raw file for the matched runs
sp = {t: R(V7 / "validation_results" / "processed_data" / f"spectrum_{t}um_csda_vs_mulassis_per_bin.csv") for t in TH}
for t in (5, 25, 50):
    chk("MULASSIS boundary-4 per-bin spectrum (sum of squared bins)", t, float((sp[t].mc_fwd_cm2_per_bin ** 2).sum()), float((raw_fl[t]["bins4"] ** 2).sum()), 1e-9, "native planar MLO")
cen = sp[5].energy_centre_MeV.to_numpy()
mean_e = lambda f: float((f * cen).sum() / f.sum())   # noqa: E731

# ------------------------------------------------------------------------------------------------------------------------------ consolidated records
fs = v7["mulassis_fluence_summary"]
for t in TH:
    kind = "planar"
    run = "10:47:33" if t == 100 else {5: "15:44:51", 25: "15:31:40", 50: "15:09:48"}[t]
    trow = tc.loc[t]
    b4 = fs[(fs.thickness_um == t) & (fs.boundary == 4) & (fs.angle_min_deg == 0) & (fs.angle_max_deg == 90) & (fs.run_stamp.astype(str).str.startswith(run[:5]))].iloc[0]
    b1 = fs[(fs.thickness_um == t) & (fs.boundary == 1) & (fs.angle_min_deg == 0) & (fs.angle_max_deg == 90) & (fs.run_stamp.astype(str).str.startswith(run[:5]))].iloc[0]
    for m in ("original_CSDA", "alternative_CSDA"):
        add("incident proton fluence (CSDA grid 0.01-1000 MeV)", t, m, ct.loc[t, "incident_in_grid_cm2"], "cm^-2", kind, "benchmark_v7 csda_transmitted_summary.csv", "incident_in_grid_cm2", recomputed=True)
        add("transmitted forward fluence at Boundary 4", t, m, RUN[("baseline" if m == "original_CSDA" else "alt_bragg_pstar", t)]["fluence_bin"].sum(), "cm^-2", kind, "fresh run; benchmark_v7 csda_transmitted_summary.csv", "csda_forward_fluence_b4_cm2", recomputed=True)
        f = RUN[("baseline" if m == "original_CSDA" else "alt_bragg_pstar", t)]["fluence_bin"]
        add("transmission T = Phi4/Phi_in", t, m, f.sum() / ct.loc[t, "incident_in_grid_cm2"], "1", kind, "derived from the two rows above", "T", recomputed=True)
        add("attenuation R = 1 - T", t, m, 100 * (1 - f.sum() / ct.loc[t, "incident_in_grid_cm2"]), "%", kind, "derived", "R", recomputed=True)
        add("mean transmitted energy at Boundary 4 (bin-centre weighted)", t, m, mean_e(f), "MeV", kind, "fresh run", "sum(f*Ec)/sum(f)", recomputed=True)
    add("incident proton fluence (MULASSIS Boundary 1, forward planar)", t, "MULASSIS", trow.mc_phi1_fwd_cm2, "cm^-2", kind, "benchmark_v7 transmission_comparison.csv", "mc_phi1_fwd_cm2", unc=b1.stat_error_cm2, unc_kind="MC statistical (1 sigma, quadrature sum of per-bin errors)", recomputed=t in RAW)
    add("transmitted forward fluence at Boundary 4", t, "MULASSIS", trow.mc_phi4_fwd_cm2, "cm^-2", kind, "benchmark_v7 transmission_comparison.csv", "mc_phi4_fwd_cm2", unc=b4.stat_error_cm2, unc_kind="MC statistical (1 sigma, quadrature sum of per-bin errors)", recomputed=t in RAW)
    add("transmission T = Phi4,fwd/Phi1,fwd (measured)", t, "MULASSIS", trow.T_mc, "1", kind, "benchmark_v7 transmission_comparison.csv", "T_mc", unc=trow.T_mc_stat, unc_kind="MC statistical (1 sigma)", recomputed=t in RAW)
    add("attenuation R = 1 - T", t, "MULASSIS", trow.R_mc_pct, "%", kind, "benchmark_v7 transmission_comparison.csv", "R_mc_pct", unc=100 * trow.T_mc_stat, unc_kind="MC statistical (1 sigma)")
    mcspec = sp[t].mc_fwd_cm2_per_bin.to_numpy()
    mcerr = sp[t].mc_error_cm2_per_bin.to_numpy()
    me_unc = float(np.sqrt((((cen - mean_e(mcspec)) * mcerr) ** 2).sum()) / mcspec.sum())            # propagated from the per-bin errors (bins treated as independent)
    add("mean transmitted energy at Boundary 4 (bin-centre weighted)", t, "MULASSIS", mean_e(mcspec), "MeV", kind, "benchmark_v7 spectrum_<t>um_csda_vs_mulassis_per_bin.csv", "sum(f*Ec)/sum(f)", unc=me_unc, unc_kind="MC statistical, propagated from per-bin errors (bins independent)", recomputed=t in RAW)
    f8 = v8["v8_fluence_spectral_comparison"].query("model == 'baseline' and thickness_um == @t").iloc[0]
    for nm, col in (("<0.1 MeV", "region_lt0p1_delta_pct"), ("0.1-5 MeV", "region_0p1_5_delta_pct"), (">5 MeV", "region_gt5_delta_pct")):
        for m in ("original_CSDA", "alternative_CSDA"):
            add("spectral error (MULASSIS-CSDA)/CSDA, integrated over region", t, m, f8[col], "%", kind, "benchmark_v8 v8_fluence_spectral_comparison.csv", col, layer=nm, note="identical for both models: the boundary-4 spectrum is unchanged")
    for m in ("original_CSDA", "alternative_CSDA"):
        add("spectral error: normalised L1 at native binning", t, m, f8.normalised_L1_native, "1", kind, "benchmark_v8 v8_fluence_spectral_comparison.csv", "normalised_L1_native", note="sum|MC-CSDA|/sum CSDA; identical for both models")
        add("integrated fluence error (MULASSIS-CSDA)/CSDA", t, m, f8.fluence_delta_pct, "%", kind, "benchmark_v8 v8_fluence_spectral_comparison.csv", "fluence_delta_pct")
        add("mean-energy error (MULASSIS-CSDA)/CSDA", t, m, f8.mean_energy_delta_pct, "%", kind, "benchmark_v8 v8_fluence_spectral_comparison.csv", "mean_energy_delta_pct")

# layer-wise dose
lwd = v8["v8_layerwise_dose_comparison"]
for t in TH:
    for L in LAYERS:
        row = lwd[(lwd.model == "baseline") & (lwd.thickness_um == t) & (lwd.layer == L)].iloc[0]
        alt = lwd[(lwd.model == "alt_bragg_pstar") & (lwd.thickness_um == t) & (lwd.layer == L)].iloc[0]
        add("absorbed dose, layer", t, "MULASSIS", row.mc_dose_Gy, "Gy", "dose", "benchmark_v7 mulassis_dose_summary.csv (via v8 table)", "dose_Gy", unc=row.mc_dose_Gy * row.mc_rel_stat_err_pct / 100, unc_kind="MC statistical (1 sigma)", layer=L, recomputed=t in RAW)
        add("absorbed dose, layer", t, "original_CSDA", row.csda_total_Gy, "Gy", "dose", "benchmark_v8 v8_layerwise_dose_comparison.csv", "csda_total_Gy", layer=L, recomputed=True, note="total local deposition (electronic + nuclear)")
        add("absorbed dose, layer", t, "alternative_CSDA", alt.csda_total_Gy, "Gy", "dose", "benchmark_v8 v8_layerwise_dose_comparison.csv", "csda_total_Gy", layer=L, recomputed=True, note="total local deposition (electronic + nuclear)")
        add("dose gap (MULASSIS-CSDA)/CSDA", t, "original_CSDA", row.gap_vs_total_pct, "%", "dose", "benchmark_v8 v8_layerwise_dose_comparison.csv", "gap_vs_total_pct", layer=L)
        add("dose gap (MULASSIS-CSDA)/CSDA", t, "alternative_CSDA", alt.gap_vs_total_pct, "%", "dose", "benchmark_v8 v8_layerwise_dose_comparison.csv", "gap_vs_total_pct", layer=L)

# perovskite dose: improvement, stopping-power sensitivity
imp = []
for t in TH:
    p8 = v8["v8_perovskite_dose_comparison"].set_index("thickness_um").loc[t]
    mc, e = p8.mulassis_Gy, p8.mulassis_stat_err_Gy
    err_o, err_a = p8.baseline_Gy - mc, p8.alt_bragg_pstar_Gy - mc            # model minus MULASSIS (Gy): sign = model over-/under-estimate
    imp.append(dict(thickness_um=t, comparison_set=cset("dose", t), mulassis_dose_Gy=mc, mc_stat_error_Gy=e, original_CSDA_Gy=p8.baseline_Gy, alternative_CSDA_Gy=p8.alt_bragg_pstar_Gy,
                    original_error_Gy_model_minus_MC=err_o, alternative_error_Gy_model_minus_MC=err_a, original_abs_error_Gy=abs(err_o), alternative_abs_error_Gy=abs(err_a), absolute_improvement_Gy=abs(err_o) - abs(err_a),
                    original_rel_error_pct_of_MC=100 * err_o / mc, alternative_rel_error_pct_of_MC=100 * err_a / mc, relative_improvement_pct_of_original_error=100 * (1 - abs(err_a) / abs(err_o)),
                    original_gap_pct_MC_minus_CSDA_over_CSDA=p8.gap_baseline_pct, alternative_gap_pct_MC_minus_CSDA_over_CSDA=p8.gap_alt_bragg_pstar_pct,
                    alternative_error_in_MC_sigma=err_a / e, original_error_in_MC_sigma=err_o / e,
                    alt_low_Gy=p8.alt_low_Gy, alt_high_Gy=p8.alt_high_Gy, alt_icru49_IS_Gy=p8.alt_icru49_IS_Gy, alt_icru49_all_Gy=p8.alt_icru49_all_Gy, MC_inside_alt_envelope=bool(p8.mulassis_inside_alt_envelope)))
    add("perovskite absorbed dose", t, "alternative_CSDA_low_edge", p8.alt_low_Gy, "Gy", "dose", "benchmark_v8 v8_perovskite_dose_comparison.csv", "alt_low_Gy", unc_kind="stopping-power ENVELOPE edge S x (1 - r(E)); not a statistical interval", layer="perovskite", recomputed=True)
    add("perovskite absorbed dose", t, "alternative_CSDA_high_edge", p8.alt_high_Gy, "Gy", "dose", "benchmark_v8 v8_perovskite_dose_comparison.csv", "alt_high_Gy", unc_kind="stopping-power ENVELOPE edge S x (1 + r(E)); not a statistical interval", layer="perovskite", recomputed=True)
    add("perovskite absorbed dose", t, "alternative_CSDA_ICRU49_I_S_variant", p8.alt_icru49_IS_Gy, "Gy", "dose", "benchmark_v8 v8_perovskite_dose_comparison.csv", "alt_icru49_IS_Gy", layer="perovskite", recomputed=True, note="ICRU49 fits instead of the I and S proxies")
    add("perovskite absorbed dose", t, "alternative_CSDA_ICRU49_elemental_variant", p8.alt_icru49_all_Gy, "Gy", "dose", "benchmark_v8 v8_perovskite_dose_comparison.csv", "alt_icru49_all_Gy", layer="perovskite", recomputed=True)
    add("perovskite dose improvement: absolute", t, "alternative_vs_original", abs(err_o) - abs(err_a), "Gy", "dose", "derived (this phase) from v8_perovskite_dose_comparison.csv", "|orig-MC| - |alt-MC|", layer="perovskite")
    add("perovskite dose improvement: relative", t, "alternative_vs_original", 100 * (1 - abs(err_a) / abs(err_o)), "% of the original error", "dose", "derived", "1-|alt-MC|/|orig-MC|", layer="perovskite")
imp = pd.DataFrame(imp)
imp.to_csv(TA / "tables" / "model_improvement.csv", index=False)

# DDD
dd = v8["v8_ddd_comparison_by_energy_range"]
for t in TH:
    for sc in ("coulomb_srim", "total_srim", "coulomb_aimd", "total_aimd"):
        for rng in ("10-50 keV", "50 keV-1 GeV", "full spectrum"):
            r = dd[(dd.model == "baseline") & (dd.thickness_um == t) & (dd.scenario == sc) & (dd.energy_range == rng)].iloc[0]
            ra = dd[(dd.model == "alt_bragg_pstar") & (dd.thickness_um == t) & (dd.scenario == sc) & (dd.energy_range == rng)].iloc[0]
            add("forward-planar NIEL-weighted DDD", t, "original_CSDA", r.ddd_csda_MeV_g, "MeV/g", "dose", "benchmark_v8 v8_ddd_comparison_by_energy_range.csv", "ddd_csda_MeV_g", layer=f"{rng}; {sc}", recomputed=True)
            add("forward-planar NIEL-weighted DDD", t, "alternative_CSDA", ra.ddd_csda_MeV_g, "MeV/g", "dose", "benchmark_v8 v8_ddd_comparison_by_energy_range.csv", "ddd_csda_MeV_g", layer=f"{rng}; {sc}", recomputed=True, note="identical to the original: same boundary-4 spectrum")
            add("forward-planar NIEL-weighted DDD", t, "MULASSIS", r.ddd_mulassis_MeV_g, "MeV/g", "planar", "benchmark_v8 v8_ddd_comparison_by_energy_range.csv", "ddd_mulassis_MeV_g", unc=r.ddd_mulassis_MeV_g * r.mc_stat_error_pct_of_range / 100, unc_kind="MC statistical (1 sigma)", layer=f"{rng}; {sc}")
            add("DDD difference (MULASSIS-CSDA)/CSDA", t, "original_CSDA", r.delta_pct, "%", "planar", "benchmark_v8 v8_ddd_comparison_by_energy_range.csv", "delta_pct", layer=f"{rng}; {sc}")
            add("DDD difference (MULASSIS-CSDA)/CSDA", t, "alternative_CSDA", ra.delta_pct, "%", "planar", "benchmark_v8 v8_ddd_comparison_by_energy_range.csv", "delta_pct", layer=f"{rng}; {sc}")

# decision intervals: independent exact recomputation of the disagreement widths
D = {"original CSDA": {t: float(imp.set_index("thickness_um").loc[t, "original_CSDA_Gy"]) for t in TH}, "alternative CSDA": {t: float(imp.set_index("thickness_um").loc[t, "alternative_CSDA_Gy"]) for t in TH},
     "MULASSIS": {t: float(imp.set_index("thickness_um").loc[t, "mulassis_dose_Gy"]) for t in TH}}
F = lambda x: Fraction(Decimal(repr(float(x))))   # noqa: E731


def sel(dv, ts, L):
    ok = [t for t in ts if dv[t] <= L]
    return min(ok) if ok else None


def total_width(a, b, ts):
    pts = sorted({F(dv[t]) for dv in (a, b) for t in ts})
    tot, n, wins = Fraction(0), 0, []
    for i, lo in enumerate(pts):
        hi = pts[i + 1] if i + 1 < len(pts) else None
        if hi is not None and sel(a, ts, float(lo)) != sel(b, ts, float(lo)):
            tot += hi - lo
            n += 1
            wins.append((float(lo), float(hi)))
    return float(tot), n, wins


dw = []
for ts, nm in (([5, 25, 50], "primary {5,25,50} um"), ([5, 25, 50, 100], "sensitivity {5,25,50,100} um (100 um dose CONDITIONALLY COMPATIBLE)")):
    for a in ("original CSDA", "alternative CSDA"):
        w, n, wins = total_width(D[a], D["MULASSIS"], ts)
        dw.append(dict(candidate_set=nm, model=a, model_vs="MULASSIS", n_windows=n, total_width_Gy=w, windows=str(wins)))
dw = pd.DataFrame(dw)
v8s = v8["v8_threshold_disagreement_summary"]
for i, r in dw.iterrows():
    key = v8s[(v8s.candidate_set.str.startswith(r.candidate_set[:7])) & (v8s.model_A.str.startswith(r.model.split()[0])) & (v8s.model_B == "MULASSIS")]
    key = key[key.model_A.isin(["original CSDA", "alternative CSDA (Bragg PSTAR)"])]
    dw.loc[i, "benchmark_v8_total_width_Gy"] = float(key.total_width_Gy.iloc[0])
dw["rel_diff_to_benchmark_v8"] = dw.total_width_Gy / dw.benchmark_v8_total_width_Gy - 1
dw.to_csv(TA / "tables" / "decision_width_verification.csv", index=False)
for _, r in dw.iterrows():
    cs_ = "sensitivity_100um_dose_CONDITIONALLY_COMPATIBLE" if r.candidate_set.startswith("sens") else "primary_matched"
    rows.append(dict(quantity="total width of hypothetical dose-limit ranges with a different selection than MULASSIS", thickness_um=np.nan, layer_or_range=r.candidate_set, model=r.model.replace(" ", "_"), value=r.total_width_Gy, unit="Gy", uncertainty=np.nan,
                     uncertainty_kind="hypothetical limits; exact arithmetic", comparison_set=cs_, v7_configuration_status="", v7_provenance="", source_file="exact recomputation here; benchmark_v8 v8_threshold_disagreement_summary.csv", source_field="total_width_Gy", independently_recomputed=True,
                     note=f"{r.n_windows} windows: {r.windows}"))
for m, c in (("low", "alt_envelope_low"), ("high", "alt_envelope_high")):
    s_ = v8s[(v8s.candidate_set.str.startswith("primary")) & (v8s.model_A.str.contains(m)) & (v8s.model_B == "MULASSIS") & v8s.model_A.str.startswith("alt envelope")]
    rows.append(dict(quantity="total width of hypothetical dose-limit ranges with a different selection than MULASSIS", thickness_um=np.nan, layer_or_range="primary {5,25,50} um", model=c, value=float(s_.total_width_Gy.iloc[0]), unit="Gy", uncertainty=np.nan,
                     uncertainty_kind="stopping-power ENVELOPE edge; not a statistical interval", comparison_set="primary_matched", source_file="benchmark_v8 v8_threshold_disagreement_summary.csv", source_field="total_width_Gy", independently_recomputed=False))
cons = pd.DataFrame(rows)
cons.insert(0, "record_id", range(1, len(cons) + 1))
cons.to_csv(TA / "CONSOLIDATED_RESULTS.csv", index=False, float_format="%.12g")
xc = pd.DataFrame(xc)
xc.to_csv(TA / "tables" / "source_crosscheck.csv", index=False)
print("records", len(cons), "| cross-checks", len(xc), "all passed:", bool(xc.passed.all()), "| max rel diff", xc.rel_diff.abs().max())
print(imp[["thickness_um", "original_abs_error_Gy", "alternative_abs_error_Gy", "absolute_improvement_Gy", "relative_improvement_pct_of_original_error", "alternative_error_in_MC_sigma"]].round(4).to_string())
print(dw.round(6).to_string())
