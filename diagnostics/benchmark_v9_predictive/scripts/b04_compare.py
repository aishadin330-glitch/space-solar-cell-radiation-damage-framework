"""Stage B step 4: comparison of the actual MULASSIS results with the FROZEN predictions, locked acceptance criteria and outcome table.   python -I scripts/b04_compare.py
Conventions fixed in preregistration/ACCEPTANCE_CRITERIA.md: delta = 100 (MULASSIS - model)/model; transmission difference in percentage points; mean energy and DDD with geometric bin centres and the frozen 10-50 keV split
(bin centres below 0.0502 MeV); MULASSIS values are particles/cm2 PER BIN (never multiplied by a bin width); dose rad x 0.01 = Gy. Eligibility comes from tables/SIMULATION_CLASSIFICATION.csv (locked before this script was written to run).
The T010_PLANAR run is ineligible for the primary benchmark (rule 8.6); its values are computed for exploratory use and labelled as such."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402
from b_common import *  # noqa: E402,F401,F403
from src import ddd_compare as dc  # noqa: E402

# ------------------------------------------------------------------------------------------------ guard: preservation and classification lock
r = subprocess.run([sys.executable, "-I", str(B / "scripts" / "s03_verify_freeze.py")], capture_output=True, text=True)
assert r.returncode == 0, "freeze verification failed before the comparison:\n" + r.stdout
cls = load_cls()
PRIMARY_OK = {n: cls.loc[n, "eligibility_for_primary_analysis"].startswith("ELIGIBLE") for n in RUNS}
TIER = lambda sim: "PRIMARY" if PRIMARY_OK[sim] else "EXPLORATORY (run ineligible under locked rule 8.6; not preregistered; not counted)"   # noqa: E731
NIEL = D / "srniel"
SCEN = dc.load_scenarios(NIEL, CEN_MEV)
LOW = CEN_MEV < 0.0502
RANGES = (("10-50 keV", LOW), ("50 keV-1 GeV", ~LOW), ("full spectrum", np.ones_like(LOW)))
REG = (("<0.1 MeV", CEN_MEV < 0.1), ("0.1-5 MeV", (CEN_MEV >= 0.1) & (CEN_MEV < 5)), (">5 MeV", CEN_MEV >= 5))
CASES = {"T010": 10.0, "T075": 75.0}
FZ = {(c, m): load_frozen(c, tag) for c in CASES for m, tag in (("orig", "baseline"), ("alt", "alternative"))}
delta = lambda mc, md: 100.0 * (mc - md) / md if md != 0 else np.nan   # noqa: E731

cmp_rows, tr_rows, spec_rows, lay_rows, ddd_rows = [], [], [], [], []
acc = []


def crow(case, q, lay, unit, o, a, mc, sig, sim, note=""):
    """one row of FROZEN_PREDICTION_COMPARISON; o/a may be NaN when a quantity exists for one model only"""
    def pair(m):
        if np.isnan(m):
            return (np.nan,) * 4
        return (mc - m, delta(mc, m), abs(delta(mc, m)), (mc - m) / sig if sig and sig > 0 else np.nan)
    do, da = pair(o), pair(a)
    cmp_rows.append(dict(case_id=case, thickness_um=CASES[case], quantity=q, layer_or_range=lay, unit=unit, original_CSDA=o, alternative_CSDA=a, MULASSIS=mc, MULASSIS_stat_error=sig, abs_diff_vs_original=do[0], abs_diff_vs_alternative=da[0],
                         delta_pct_vs_original=do[1], delta_pct_vs_alternative=da[1], abs_delta_pct_vs_original=do[2], abs_delta_pct_vs_alternative=da[2], z_vs_original=do[3], z_vs_alternative=da[3], analysis_tier=TIER(sim), source_run=sim, note=note))


DATA = {}
for case, t in CASES.items():
    sp = f"{case}_PLANAR"
    bl, probs = parse_mlo_planar(read(RUNS[sp]["mlo"]))
    b1f, b1b, b4f, b4b = block(bl, 1, *FWD), block(bl, 1, 90.0, 180.0), block(bl, 4, *FWD), block(bl, 4, 90.0, 180.0)
    f_mc, e_mc = b4f["value"], b4f["error"]
    fo, fa = frozen_bins(FZ[(case, "orig")]), frozen_bins(FZ[(case, "alt")])
    assert np.array_equal(fo, fa)
    f_md = fo
    phi1, s1 = float(b1f["value"].sum()), float(np.sqrt((b1f["error"] ** 2).sum()))
    phi4, s4 = float(f_mc.sum()), float(np.sqrt((e_mc ** 2).sum()))
    bk1, bk4 = float(b1b["value"].sum()), float(b4b["value"].sum())
    T_mc = phi4 / phi1
    sT = T_mc * float(np.sqrt((s4 / phi4) ** 2 + (s1 / phi1) ** 2))
    mean_mc = float((f_mc * CEN_MEV).sum() / f_mc.sum())
    s_mean = float(np.sqrt((((CEN_MEV - mean_mc) * e_mc) ** 2).sum()) / f_mc.sum())
    ew_mc, s_ew = float((f_mc * CEN_MEV).sum()), float(np.sqrt(((CEN_MEV * e_mc) ** 2).sum()))
    g = lambda q, lay="", m="orig": frozen_value(FZ[(case, m)], q, lay)   # noqa: E731
    DATA[case] = dict(phi1=phi1, phi4=phi4, f_mc=f_mc, e_mc=e_mc, f_md=f_md, T=T_mc, sT=sT, mean=mean_mc)
    # --- fluence, transmission
    crow(case, "incident proton fluence (MULASSIS: Boundary-1 forward planar)", "", "cm^-2", g("incident proton fluence (CSDA grid 0.01-1000 MeV)"), g("incident proton fluence (CSDA grid 0.01-1000 MeV)", m="alt"), phi1, s1, sp, "model value = incident fluence on the 0.01-1000 MeV grid")
    crow(case, "transmitted forward fluence at Boundary 4", "", "cm^-2", g("transmitted forward fluence at Boundary 4"), g("transmitted forward fluence at Boundary 4", m="alt"), phi4, s4, sp)
    crow(case, "transmission T = Phi4/Phi1", "", "1", g("transmission T = Phi4/Phi_in"), g("transmission T = Phi4/Phi_in", m="alt"), T_mc, sT, sp)
    crow(case, "fluence reduction R = 1 - T", "", "%", g("fluence reduction R = 1 - T"), g("fluence reduction R = 1 - T", m="alt"), 100 * (1 - T_mc), 100 * sT, sp)
    crow(case, "mean transmitted energy (bin-centre weighted)", "", "MeV", g("mean transmitted energy (bin-centre weighted)"), g("mean transmitted energy (bin-centre weighted)", m="alt"), mean_mc, s_mean, sp)
    crow(case, "energy-weighted transmitted fluence sum(f*Ec)", "", "MeV cm^-2", g("energy-weighted transmitted fluence sum(f*Ec)"), g("energy-weighted transmitted fluence sum(f*Ec)", m="alt"), ew_mc, s_ew, sp)
    tr_rows.append(dict(case_id=case, thickness_um=t, MULASSIS_phi1_forward=phi1, MULASSIS_phi1_forward_stat=s1, MULASSIS_phi4_forward=phi4, MULASSIS_phi4_forward_stat=s4, MULASSIS_phi1_backward_0_180_minus_forward=bk1, MULASSIS_phi4_backward=bk4,
                        backward_share_of_phi4_pct=100 * bk4 / (phi4 + bk4), T_MULASSIS=T_mc, T_MULASSIS_stat=sT, R_MULASSIS_pct=100 * (1 - T_mc), T_model=g("transmission T = Phi4/Phi_in"), delta_T_percentage_points=100 * (T_mc - g("transmission T = Phi4/Phi_in")),
                        R_model_pct=g("fluence reduction R = 1 - T"), model_phi_in=g("incident proton fluence (CSDA grid 0.01-1000 MeV)"), phi1_over_model_phi_in_minus_1_pct=100 * (phi1 / g("incident proton fluence (CSDA grid 0.01-1000 MeV)") - 1), analysis_tier=TIER(sp)))
    # --- regional spectral fluence
    reg = {}
    for nm, m in REG:
        mc_r, md_r = float(f_mc[m].sum()), g("transmitted fluence in energy region", nm)
        s_r = float(np.sqrt((e_mc[m] ** 2).sum()))
        reg[nm] = delta(mc_r, md_r)
        crow(case, "transmitted fluence in energy region", nm, "cm^-2", md_r, md_r, mc_r, s_r, sp, "identical for both models")
    # --- spectral metrics (native 100 bins)
    d = f_mc - f_md
    mae, rmse = float(np.mean(np.abs(d))), float(np.sqrt(np.mean(d ** 2)))
    L1 = float(np.sum(np.abs(d)) / f_md.sum())
    both0, md0, mc0 = int(np.sum((f_mc == 0) & (f_md == 0))), int(np.sum((f_md == 0) & (f_mc > 0))), int(np.sum((f_mc == 0) & (f_md > 0)))
    use = (f_md > 0) & (f_mc > 0)
    rel = (f_mc[use] - f_md[use]) / f_md[use]
    z = np.where(e_mc > 0, d / np.where(e_mc > 0, e_mc, 1), np.nan)
    sm = dict(case_id=case, thickness_um=t, row_type="summary", MAE_cm2_per_bin=mae, RMSE_cm2_per_bin=rmse, normalised_L1=L1, normalised_RMSE=rmse / float(f_md.mean()), bins_both_zero_excluded_from_relative=both0, bins_model_zero_MC_nonzero=md0, bins_MC_zero_model_nonzero=mc0, bins_used_for_relative=int(use.sum()),
              mean_abs_rel_err_over_used_bins=float(np.mean(np.abs(rel))), median_rel_err_over_used_bins=float(np.median(rel)), max_abs_rel_err=float(np.max(np.abs(rel))), chi2_per_bin_vs_MC_error=float(np.nanmean(z[e_mc > 0] ** 2)),
              region_lt0p1_delta_pct=reg["<0.1 MeV"], region_0p1_5_delta_pct=reg["0.1-5 MeV"], region_gt5_delta_pct=reg[">5 MeV"], analysis_tier=TIER(sp), note="spectrum identical for original and alternative models")
    spec_rows.append(sm)
    for i in range(100):
        spec_rows.append(dict(case_id=case, thickness_um=t, row_type="bin", bin_index=i + 1, energy_lo_keV=float(EDGES_KEV[i]), energy_hi_keV=float(EDGES_KEV[i + 1]), energy_centre_MeV=float(CEN_MEV[i]), model_fluence_cm2_per_bin=float(f_md[i]), MULASSIS_fluence_cm2_per_bin=float(f_mc[i]), MULASSIS_stat_error=float(e_mc[i]),
                              delta_pct_vs_model=delta(f_mc[i], f_md[i]) if f_md[i] > 0 else np.nan, z=float(z[i]) if not np.isnan(z[i]) else np.nan, analysis_tier=TIER(sp)))
    # --- DDD
    for sc, N in SCEN.items():
        for rn, m in RANGES:
            md_v = frozen_value(FZ[(case, "orig")], "forward-planar NIEL-weighted DDD", f"{rn}; {sc}")
            mc_v = float((f_mc * N)[m].sum())
            s_v = float(np.sqrt(((e_mc * N)[m] ** 2).sum()))
            crow(case, "forward-planar NIEL-weighted DDD", f"{rn}; {sc}", "MeV/g", md_v, md_v, mc_v, s_v, sp, "identical for both models (same Boundary-4 spectrum)")
            ddd_rows.append(dict(case_id=case, thickness_um=t, energy_range=rn, niel_scenario=sc, DDD_model_original_equals_alternative=md_v, DDD_MULASSIS=mc_v, DDD_MULASSIS_stat=s_v, MULASSIS_rel_stat_pct=100 * s_v / mc_v if mc_v else np.nan, delta_pct=delta(mc_v, md_v), abs_delta_pct=abs(delta(mc_v, md_v)),
                                 z=(mc_v - md_v) / s_v if s_v else np.nan, share_of_model_full_DDD_pct=np.nan, analysis_tier=TIER(sp)))
    # --- dose
    dp = f"{case}_DOSE"
    dm = mn.parse_dose_mlo(read(RUNS[dp]["mlo"]))["rows"]
    for i, L in enumerate(LAYERS):
        mc_d, s_d = float(dm.dose_rad.iloc[i]) * RAD_TO_GY, float(dm.error_rad.iloc[i]) * RAD_TO_GY
        o_t, a_t = g("absorbed dose, total local deposition", L), g("absorbed dose, total local deposition", L, "alt")
        o_e, a_e = g("absorbed dose, electronic part", L), g("absorbed dose, electronic part", L, "alt")
        crow(case, "absorbed dose, total local deposition", L, "Gy", o_t, a_t, mc_d, s_d, dp)
        crow(case, "absorbed dose, electronic part (information)", L, "Gy", o_e, a_e, mc_d, s_d, dp)
        lo_ = frozen_value(FZ[(case, "alt")], "absorbed dose, total local deposition", L, "envelope_low")
        hi_ = frozen_value(FZ[(case, "alt")], "absorbed dose, total local deposition", L, "envelope_high")
        lay_rows.append(dict(case_id=case, thickness_um=t, layer=L, MULASSIS_dose_rad=float(dm.dose_rad.iloc[i]), MULASSIS_error_rad=float(dm.error_rad.iloc[i]), MULASSIS_dose_Gy=mc_d, MULASSIS_error_Gy=s_d, MULASSIS_rel_stat_pct=100 * s_d / mc_d,
                             original_CSDA_Gy=o_t, alternative_CSDA_Gy=a_t, alt_envelope_low_Gy=min(lo_, hi_), alt_envelope_high_Gy=max(lo_, hi_), delta_original_pct=delta(mc_d, o_t), delta_alternative_pct=delta(mc_d, a_t), abs_delta_alternative_pct=abs(delta(mc_d, a_t)),
                             z_original=(mc_d - o_t) / s_d, z_alternative=(mc_d - a_t) / s_d, delta_alternative_vs_electronic_only_pct=delta(mc_d, a_e), P8_applies=(L != "Au"), P8_pass=(abs(delta(mc_d, a_t)) <= 8.0) if L != "Au" else np.nan,
                             inside_alt_envelope=bool(min(lo_, hi_) <= mc_d <= max(lo_, hi_)), analysis_tier=TIER(dp)))
    pe = frozen_value(FZ[(case, "orig")], "perovskite absorbed dose", "perovskite")
    crow(case, "perovskite absorbed dose", "perovskite", "Gy", pe, frozen_value(FZ[(case, "alt")], "perovskite absorbed dose", "perovskite"), float(dm.dose_rad.iloc[3]) * RAD_TO_GY, float(dm.error_rad.iloc[3]) * RAD_TO_GY, dp)

cmp_df = pd.DataFrame(cmp_rows)
cmp_df.to_csv(TAB / "FROZEN_PREDICTION_COMPARISON.csv", index=False, float_format="%.12g")
pd.DataFrame(tr_rows).to_csv(TAB / "TRANSMISSION_COMPARISON.csv", index=False, float_format="%.12g")
pd.DataFrame(spec_rows).to_csv(TAB / "SPECTRAL_COMPARISON.csv", index=False, float_format="%.12g")
lay = pd.DataFrame(lay_rows)
lay.to_csv(TAB / "LAYER_DOSE_COMPARISON.csv", index=False, float_format="%.12g")
ddd_df = pd.DataFrame(ddd_rows)
full = ddd_df[ddd_df.energy_range == "full spectrum"].set_index(["case_id", "niel_scenario"]).DDD_model_original_equals_alternative
ddd_df["share_of_model_full_DDD_pct"] = [100 * r_.DDD_model_original_equals_alternative / full.loc[(r_.case_id, r_.niel_scenario)] for r_ in ddd_df.itertuples()]
ddd_df.to_csv(TAB / "DDD_COMPARISON.csv", index=False, float_format="%.12g")
spec_sum = pd.DataFrame(spec_rows)
spec_sum = spec_sum[spec_sum.row_type == "summary"].set_index("case_id")
trd = pd.DataFrame(tr_rows).set_index("case_id")

# ------------------------------------------------------------------------------------------------ perovskite dose improvement
imp = []
for case, t in CASES.items():
    row = cmp_df[(cmp_df.case_id == case) & (cmp_df.quantity == "perovskite absorbed dose")].iloc[0]
    eo, ea = abs(row.abs_diff_vs_original), abs(row.abs_diff_vs_alternative)
    imp.append(dict(case_id=case, thickness_um=t, evidence_type="prospective held-out (interpolation)", MULASSIS_Gy=row.MULASSIS, MULASSIS_stat_Gy=row.MULASSIS_stat_error, original_CSDA_Gy=row.original_CSDA, alternative_CSDA_Gy=row.alternative_CSDA,
                    error_original_Gy_MC_minus_model=row.abs_diff_vs_original, error_alternative_Gy_MC_minus_model=row.abs_diff_vs_alternative, abs_error_original_Gy=eo, abs_error_alternative_Gy=ea, delta_original_pct=row.delta_pct_vs_original, delta_alternative_pct=row.delta_pct_vs_alternative,
                    improvement_pct=(100 * (eo - ea) / eo) if eo > 0 else np.nan, improvement_Gy=eo - ea, z_original=row.z_vs_original, z_alternative=row.z_vs_alternative, analysis_tier=row.analysis_tier))
retro = pd.read_csv(D / "thesis_assessment" / "tables" / "model_improvement.csv")
for r_ in retro.itertuples():
    imp.append(dict(case_id=f"T{int(r_.thickness_um):03d}", thickness_um=r_.thickness_um, evidence_type="retrospective development case" + (" (100 um dose run conditionally compatible)" if r_.thickness_um == 100 else ""), MULASSIS_Gy=r_.mulassis_dose_Gy, MULASSIS_stat_Gy=r_.mc_stat_error_Gy,
                    original_CSDA_Gy=r_.original_CSDA_Gy, alternative_CSDA_Gy=r_.alternative_CSDA_Gy, error_original_Gy_MC_minus_model=-r_.original_error_Gy_model_minus_MC, error_alternative_Gy_MC_minus_model=-r_.alternative_error_Gy_model_minus_MC,
                    abs_error_original_Gy=r_.original_abs_error_Gy, abs_error_alternative_Gy=r_.alternative_abs_error_Gy, delta_original_pct=r_.original_gap_pct_MC_minus_CSDA_over_CSDA, delta_alternative_pct=r_.alternative_gap_pct_MC_minus_CSDA_over_CSDA,
                    improvement_pct=r_.relative_improvement_pct_of_original_error, improvement_Gy=r_.absolute_improvement_Gy, z_original=-r_.original_error_in_MC_sigma, z_alternative=-r_.alternative_error_in_MC_sigma, analysis_tier="retrospective (benchmark_v8)"))
imp = pd.DataFrame(imp)
imp.to_csv(TAB / "PEROVSKITE_DOSE_IMPROVEMENT.csv", index=False, float_format="%.12g")

# ------------------------------------------------------------------------------------------------ sensitivity coverage (S1)
cov = []
for case in CASES:
    for L in LAYERS:
        r_ = lay[(lay.case_id == case) & (lay.layer == L)].iloc[0]
        var = {k: frozen_value(FZ[(case, "alt")], "absorbed dose, total local deposition", L, k) for k in ("variant_icru49_IS", "variant_icru49_all")}
        edge = r_.alt_envelope_high_Gy if r_.MULASSIS_dose_Gy > r_.alternative_CSDA_Gy else r_.alt_envelope_low_Gy
        cov.append(dict(case_id=case, thickness_um=CASES[case], layer=L, MULASSIS_Gy=r_.MULASSIS_dose_Gy, MULASSIS_stat_Gy=r_.MULASSIS_error_Gy, alternative_nominal_Gy=r_.alternative_CSDA_Gy, envelope_low_Gy=r_.alt_envelope_low_Gy, envelope_high_Gy=r_.alt_envelope_high_Gy,
                        envelope_applicable=bool(r_.alt_envelope_high_Gy > r_.alt_envelope_low_Gy), inside_envelope=(r_.inside_alt_envelope if r_.alt_envelope_high_Gy > r_.alt_envelope_low_Gy else np.nan), envelope_half_width_pct_of_nominal=100 * (r_.alt_envelope_high_Gy - r_.alt_envelope_low_Gy) / 2 / r_.alternative_CSDA_Gy, position_in_envelope_0_to_1=((r_.MULASSIS_dose_Gy - r_.alt_envelope_low_Gy) / (r_.alt_envelope_high_Gy - r_.alt_envelope_low_Gy)) if r_.alt_envelope_high_Gy > r_.alt_envelope_low_Gy else np.nan,
                        distance_outside_envelope_pct=(np.nan if r_.alt_envelope_high_Gy <= r_.alt_envelope_low_Gy else (0.0 if r_.inside_alt_envelope else 100 * (r_.MULASSIS_dose_Gy - edge) / edge)), variant_icru49_IS_Gy=var["variant_icru49_IS"], variant_icru49_all_Gy=var["variant_icru49_all"],
                        delta_ICRU49_IS_pct=delta(r_.MULASSIS_dose_Gy, var["variant_icru49_IS"]), delta_ICRU49_all_pct=delta(r_.MULASSIS_dose_Gy, var["variant_icru49_all"]), layer_modified_by_alternative_model=L in ("perovskite", "MoS2", "FTO"), analysis_tier=r_.analysis_tier,
                        note="envelope = stopping-power sensitivity band, not a confidence interval"))
pd.DataFrame(cov).to_csv(TAB / "SENSITIVITY_COVERAGE.csv", index=False, float_format="%.12g")

# ------------------------------------------------------------------------------------------------ acceptance criteria (locked targets)
def add(case, cid, quantity, model, value, target_txt, passed, margin, interp, sim, kind="PRIMARY"):
    tier = "COUNTED (eligible data)" if PRIMARY_OK[sim] else "EXPLORATORY, NOT COUNTED (ineligible run)"
    acc.append(dict(case_id=case, thickness_um=CASES[case], criterion=cid, quantity=quantity, model=model, computed_value=value, locked_target=target_txt, result=("PASS" if passed else "FAIL") if kind == "PRIMARY" else ("YES" if passed else "NO"), margin_to_target=margin, status=tier, type=("pass/fail criterion" if kind == "PRIMARY" else "secondary indicator, not pass/fail"),
                    interpretation=interp, source_run=sim))


for case in CASES:
    sp, dp = f"{case}_PLANAR", f"{case}_DOSE"
    c = lambda q, lay="": cmp_df[(cmp_df.case_id == case) & (cmp_df.quantity == q) & (cmp_df.layer_or_range.fillna("") == lay)].iloc[0]   # noqa: E731
    r1, rT, rE = c("transmitted forward fluence at Boundary 4"), c("transmission T = Phi4/Phi1"), c("mean transmitted energy (bin-centre weighted)")
    v = r1.abs_delta_pct_vs_original
    add(case, "P1", "integrated forward fluence at Boundary 4: abs(delta) %", "original = alternative", v, "<= 5 %", v <= 5, 5 - v, "Transport through coverglass, Au and graphene; identical for both models", sp)
    dT = abs(trd.loc[case, "delta_T_percentage_points"])
    add(case, "P2", "transmission: abs(Delta T) percentage points", "original = alternative", dT, "<= 2.0 pp", dT <= 2.0, 2.0 - dT, "Same, expressed as the fraction of incident fluence reaching Boundary 4", sp)
    v = rE.abs_delta_pct_vs_original
    add(case, "P3", "mean transmitted energy: abs(delta) %", "original = alternative", v, "<= 5 %", v <= 5, 5 - v, "Spectral hardness of the transmitted protons", sp)
    L1 = spec_sum.loc[case, "normalised_L1"]
    add(case, "P4", "spectral normalised L1", "original = alternative", L1, "<= 0.060", L1 <= 0.060, 0.060 - L1, "Bin-by-bin spectral shape agreement (dominated by the low-energy tail)", sp)
    v = abs(spec_sum.loc[case, "region_gt5_delta_pct"])
    add(case, "P5", "fluence above 5 MeV: abs(delta) %", "original = alternative", v, "<= 3 %", v <= 3, 3 - v, "High-energy part of the transmitted spectrum", sp)
    pe = c("perovskite absorbed dose", "perovskite")
    va = pe.abs_delta_pct_vs_alternative
    add(case, "P6", "perovskite absorbed dose: abs(delta) %", "alternative", va, "<= 5 %", va <= 5, 5 - va, "Headline criterion", dp)
    eo, ea = abs(pe.abs_diff_vs_original), abs(pe.abs_diff_vs_alternative)
    add(case, "P7", "perovskite dose: abs error alternative < abs error original (Gy)", "alternative vs original", ea, f"< {eo:.6g} Gy (original abs error)", ea < eo, eo - ea, "Improvement over the original model", dp)
    for L in LAYERS:
        rr = lay[(lay.case_id == case) & (lay.layer == L)].iloc[0]
        if L == "Au":
            add(case, "reported", "Au layer dose: delta alternative % (pre-registered expectation: between -0.4 and +7.9 at 10 um, between -3.3 and -2.4 at 75 um)", "alternative", rr.delta_alternative_pct, "no pass/fail", True, np.nan, "Known unresolved MULASSIS-vs-model difference unrelated to the stopping-power change", dp, kind="INFO")
        else:
            add(case, "P8", f"layer dose {L}: abs(delta) % (alternative)", "alternative", rr.abs_delta_alternative_pct, "<= 8 % (all layers except Au)", rr.abs_delta_alternative_pct <= 8, 8 - rr.abs_delta_alternative_pct, "Layer-wise dose agreement", dp)
    dd_hi = ddd_df[(ddd_df.case_id == case) & (ddd_df.niel_scenario == "total_srim") & (ddd_df.energy_range == "50 keV-1 GeV")].iloc[0]
    add(case, "P9", "DDD 50 keV-1 GeV (total_srim): abs(delta) %", "original = alternative", dd_hi.abs_delta_pct, "<= 5 %", dd_hi.abs_delta_pct <= 5, 5 - dd_hi.abs_delta_pct, "Displacement-damage spectrum weighting above the NIEL-model validity limit", sp)
    # secondary indicators
    for L in ("perovskite", "MoS2", "FTO", "substrate_glass"):
        rr = [x for x in cov if x["case_id"] == case and x["layer"] == L][0]
        add(case, "S1", f"MULASSIS {L} dose inside the alternative stopping-power envelope", "alternative", rr["position_in_envelope_0_to_1"], "inside [low, high]", rr["inside_envelope"], np.nan, "Sensitivity band, not a statistical interval", dp, kind="INFO")
    dl = spec_sum.loc[case, "region_lt0p1_delta_pct"]
    add(case, "S2", "low-energy deficit persists: fluence below 0.1 MeV, delta %", "original = alternative", dl, "delta <= -25 %", dl <= -25, np.nan, "Falsifiable directional prediction", sp, kind="INFO")
    z = c("perovskite absorbed dose", "perovskite").z_vs_alternative
    add(case, "S3", "perovskite dose |z| (alternative) <= 2 (statistical consistency)", "alternative", abs(z), "|z| <= 2", abs(z) <= 2, np.nan, "Engineering pass is not statistical consistency", dp, kind="INFO")
    rel = max(100 * c("perovskite absorbed dose", "perovskite").MULASSIS_stat_error / c("perovskite absorbed dose", "perovskite").MULASSIS, 100 * r1.MULASSIS_stat_error / r1.MULASSIS)
    add(case, "S4", "MULASSIS relative statistical error of the compared quantities <= 1 %", "reference", rel, "<= 1 %", rel <= 1, np.nan, "Reference informative enough", dp, kind="INFO")
    ex = c("perovskite absorbed dose", "perovskite")
    add(case, "S6", "alternative electronic-only perovskite dose: delta %", "alternative", c("absorbed dose, electronic part (information)", "perovskite").delta_pct_vs_alternative, "information", True, np.nan, "MULASSIS/QBBC has no nuclear stopping", dp, kind="INFO")
acc = pd.DataFrame(acc)
acc.to_csv(TAB / "ACCEPTANCE_CRITERIA_RESULTS.csv", index=False, float_format="%.12g")

# ------------------------------------------------------------------------------------------------ outcome under the locked decision table
def outcome(df, counted_only):
    d = df[df.type == "pass/fail criterion"]
    if counted_only:
        d = d[d.status.str.startswith("COUNTED")]
    res = {}
    for case in CASES:
        x = d[d.case_id == case]
        res[case] = {c: bool((x[x.criterion == c].result == "PASS").all()) if len(x[x.criterion == c]) else None for c in ("P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9")}
    return res


def classify(res):
    cs = list(res)
    P67 = {c: res[c]["P6"] is True and res[c]["P7"] is True for c in cs}
    others = [res[c][k] for c in cs for k in ("P1", "P2", "P3", "P4", "P5", "P8", "P9")]
    if all(P67.values()) and all(v is True for v in [res[c][k] for c in cs for k in res[c]]):
        return "Predictive success (this benchmark)"
    if all(P67.values()):
        return "Partial success"
    if sum(P67.values()) == 1:
        return "Mixed"
    return "Failure to generalise"


res_counted, res_all = outcome(acc, True), outcome(acc, False)
required_excluded = [n for n in RUNS if not PRIMARY_OK[n]]
formal = "Inconclusive (a required run is excluded under section 8: " + ", ".join(required_excluded) + ")" if required_excluded else classify(res_all)
explor = classify(res_all)
fails_all = acc[(acc.type == "pass/fail criterion") & (acc.result == "FAIL")][["case_id", "criterion", "quantity", "computed_value", "locked_target", "status"]]
oc = pd.DataFrame([dict(item="formal outcome under the locked decision table", value=formal), dict(item="exploratory outcome if T010_PLANAR were admitted (not preregistered)", value=explor),
                   dict(item="criteria evaluated on eligible data only (counted)", value=str({c: res_counted[c] for c in res_counted})), dict(item="criteria including the exploratory T010 planar values", value=str({c: res_all[c] for c in res_all})),
                   dict(item="failed pass/fail criteria (all tiers)", value=fails_all.to_dict("records").__repr__() if len(fails_all) else "none")])
oc.to_csv(TAB / "OUTCOME_CLASSIFICATION.csv", index=False)
pd.set_option("display.width", 260)
pd.set_option("display.max_colwidth", 90)
print(acc[(acc.type == "pass/fail criterion")][["case_id", "criterion", "quantity", "computed_value", "locked_target", "result", "status"]].round(4).to_string())
print(oc.to_string())
print(imp.round(4).T.to_string())
