"""Stage B repeat (attempt 2 of T010_PLANAR): same checks as b02_verify_runs.py (copied unchanged except for the run list, the output names and the stamp check), written to REPEAT_* tables; the locked Stage B tables are not touched.
(original docstring) verify the four MULASSIS runs against section 8 of the LOCKED acceptance criteria and Erratum 1, classify them, and lock the classification BEFORE any comparison with the frozen predictions.
python -I scripts/b02_verify_runs.py
Configuration validation (what was simulated) is kept separate from file provenance (how the files reached the repository). No prediction value is read here."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402
from b_common import *  # noqa: E402,F401,F403
import stopping_lib as sl  # noqa: E402

REF_MLR = read(D / "benchmark_v7" / "native_exports" / "t025" / "t025_planar_mlr.txt.txt")
ref_cut = mn.parse_mlr(REF_MLR)["world_energy_cuts"]
EXPECT_MAT = {"Silicon_dioxide": 2.2, "Gold": 19.3, "Graphene": 2.25, "ThMA2MA2Pb3I10": 1.85, "MoS2": 4.78, "FTO_Approx": 3.38}
FORMULA = {"Silicon_dioxide": "SiO2", "Graphene": "graphene", "ThMA2MA2Pb3I10": "ThMA2MA2Pb3I10", "MoS2": "MoS2", "FTO_Approx": "FTO", "Gold": "Au"}
LAYER_MAT = ["Silicon_dioxide", "Gold", "Graphene", "ThMA2MA2Pb3I10", "MoS2", "FTO_Approx", "Silicon_dioxide"]
OTHER_UM = [0.08, 0.025, 0.6, 0.03, 0.4, 0.3]
chk_rows, cls_rows = [], []
BLK_REQ = [(1, 0.0, 180.0), (1, 0.0, 90.0), (1, 90.0, 180.0), (4, 0.0, 180.0), (4, 0.0, 90.0), (4, 90.0, 180.0)]
NR = B / "native_exports" / "t010_repeat"
_mlr = read(NR / "t010_planar_r2_mlr.txt.txt")
_stamp = re.search(r"File creation date & time\s*:\s*(.+)", _mlr).group(1).strip()
REPEAT = {"T010_PLANAR_R2": dict(case="T010", t=10.0, kind="planar", mlo=NR / "t010_planar_r2_mlo.txt.txt", mlr=NR / "t010_planar_r2_mlr.txt.txt", macro=NR / "t010_planar_r2_macro.txt.txt", stamp=_stamp)}
EARLIER = ["Fri Dec 4 08:16:39 2026", "Fri Dec 4 08:26:57 2026", "Fri Dec 4 11:30:03 2026", "Fri Dec 4 11:31:46 2026"]
for name, rr in REPEAT.items():
    t, kind = rr["t"], rr["kind"]
    mlr_t, mlo_t, mac_t = read(rr["mlr"]), read(rr["mlo"]), read(rr["macro"])
    R = mn.parse_mlr(mlr_t)
    geom, mats, frac = mlr_extra(mlr_t)
    M = mn.parse_macro(mac_t)
    out = []

    def chk(rule, item, expected, found, ok, note=""):
        out.append(dict(simulation=name, locked_rule=rule, check=item, expected=str(expected), found=str(found), passed=bool(ok), note=note))

    # rule 1: stamps
    s_mlr = re.search(r"File creation date & time\s*:\s*(.+)", mlr_t).group(1).strip().replace("  ", " ")
    s_mlo = re.search(r"'File Created:\s*([^']+)'", mlo_t).group(1).strip().replace("  ", " ")
    chk("8.1", "MLO and MLR 'File Created' stamps equal and equal to the stamp reported by the user", rr["stamp"].replace("  ", " "), f"{s_mlr} | {s_mlo}", s_mlr == s_mlo == rr["stamp"].replace("  ", " "))
    chk("8.1", "stamp differs from every earlier run (Dec 3 runs and the four Dec 4 stamps)", "not in earlier stamps", s_mlr, "Dec 4" in s_mlr and s_mlr.replace("  ", " ") not in EARLIER, "the user did not report a stamp for the repeat; MLO == MLR is the only stamp check")
    # rule 2: geometry, materials, densities
    th = [float(g[3]) / (1000.0 if g[4] == "nm" else 1.0) for g in geom]
    exp_th = [t] + OTHER_UM
    chk("8.2", "seven layers with the expected thicknesses (um)", exp_th, th, len(th) == 7 and all(abs(a - b) < 1e-9 for a, b in zip(th, exp_th)))
    chk("8.2", "layer materials in order", LAYER_MAT, [g[5] for g in geom], [g[5] for g in geom] == LAYER_MAT)
    total = sum(exp_th)
    starts_exp = [-total / 2 + sum(exp_th[:i]) for i in range(7)]
    starts = [float(g[1]) for g in geom]
    chk("8.2", "layer start positions (um)", [round(x, 4) for x in starts_exp], starts, all(abs(a - b) < 1e-4 for a, b in zip(starts, starts_exp)), "Layer-1 start must equal -total/2")
    chk("8.2", "macro layer lines (material, sublayers, thickness)", [(m, 8 if i == 0 else 1, th_) for i, (m, th_) in enumerate(zip(LAYER_MAT, exp_th))], [(L["material"], L["n_sublayers"], L["thickness_um"]) for L in M["layers"]],
        [(L["material"], L["n_sublayers"], round(L["thickness_um"], 9)) for L in M["layers"]] == [(m, 8 if i == 0 else 1, round(th_, 9)) for i, (m, th_) in enumerate(zip(LAYER_MAT, exp_th))])
    chk("8.2", "material densities (g/cm3) in the MLR", EXPECT_MAT, {k: v[0] for k, v in mats.items() if k in EXPECT_MAT}, all(abs(mats[k][0] - v) < 1e-9 for k, v in EXPECT_MAT.items()))
    chk("8.2", "macro material definitions (name, composition, density)", "Si-O2 2.2; Au 19.3; C 2.25; Mo-S2 4.78; C12-H28-N4-S2-Pb3-I10 1.85; Sn-O2 3.38", str(M["materials"]), M["materials"] == EXPECT_MAT)
    worst = 0.0
    for mname, f in FORMULA.items():
        w = sl.mass_fractions(f)
        for el, pct in frac[mname].items():
            worst = max(worst, abs(pct - 100 * w[el]))
    chk("8.2", "element mass fractions in the MLR vs the frozen formulas (max |diff| in % points, printed to 0.01 %)", "<= 0.02", f"{worst:.4f}", worst <= 0.02)
    # rule 3: histories, fluence, position
    chk("8.3", "completed histories", 1_000_000, R["histories"], R["histories"] == 1_000_000)
    chk("8.3", "incident fluence (particles/cm2)", 8.5289e9, R["fluence_cm2"], abs(R["fluence_cm2"] / 8.5289e9 - 1) < 1e-4)
    z_rule = round(-total / 2 / 1000, 4)
    chk("8.3", "incident position z (mm), Erratum 1: rule value +-0.0001", z_rule, R["position_mm"][2], abs(R["position_mm"][2] - z_rule) <= 1.0001e-4 and R["position_mm"][:2] == (0.0, 0.0), "T075 prints -0.0383 for the rule value -0.0382 (inside the tolerance; the 100 um reference printed -0.0508 for -0.0507)")
    # rule 4: versions
    gv = re.search(r"'(geant4-[^ ']+)", mlo_t)
    chk("8.4", "MULASSIS tag ml-v01-26 and Geant4 10.1 patch 03 (MLO header), scenario QBBC", "ml-v01-26; geant4-10-01-patch-03; QBBC", f"{R['version']}; {gv.group(1) if gv else None}; {R['scenario']}", R["version"] == "tag ml-v01-26" and gv and gv.group(1) == "geant4-10-01-patch-03" and R["scenario"] == "QBBC")
    # rule 5: cuts
    cuts_ok = all(abs(R["world_energy_cuts"][m][k] / ref_cut[m][k] - 1) < 1e-9 for m in ref_cut for k in ref_cut[m])
    chk("8.5", "applied default cuts 10 nm; DefaultRegionForTheWorld 100 um; effective energy thresholds equal to the reference runs", "perovskite e- 88.1421 keV; SiO2 120.07; Au 349.521", f"{R['world_energy_cuts']['ThMA2MA2Pb3I10']['e-_keV']}; {R['world_energy_cuts']['Silicon_dioxide']['e-_keV']}; {R['world_energy_cuts']['Gold']['e-_keV']}",
        R["default_cut"] == "10 nm" and "ElectronCutLength    : 100 um" in mlr_t and cuts_ok)
    reg_empty = all(re.search(r"Region: " + re.escape(rg) + r"\s+GammaCutLength.*\n.*\n.*\n\s+Cuts in Energy\s*:\s*\n\s*(Region|-----|\n)", mlr_t) is not None for rg in ["region_01"] + [f"layer region_01 {i}" for i in range(1, 8)])
    chk("8.5", "region_01 and 'layer region_01 N' regions list no material (empty 'Cuts in Energy')", True, reg_empty, reg_empty)
    exp_macro = read(B / "mulassis_guides" / "expected_macros" / f"{rr['case'].lower()}_{kind}_macro_EXPECTED.txt").split("\n")
    got = mac_t.split("\n")
    a_, b_ = [l.rstrip() for l in got if l.strip()], [l.rstrip() for l in exp_macro if l.strip()]
    diff = [l for l in a_ if l not in b_] + [f"(missing) {l}" for l in b_ if l not in a_]
    chk("8.5", "macro equals the expected macro line by line (blank lines ignored)", "no differing line", f"{len(diff)} differing line(s): {diff}", not diff)
    # rule 6: scoring
    if kind == "planar":
        blocks, probs = parse_mlo_planar(mlo_t)
        allb = [(b["bdy"], b["amn"], b["amx"]) for b in blocks]
        have_req = all(block(blocks, *k) is not None for k in BLK_REQ)
        chk("8.6", "required blocks present: Boundaries 1 and 4 x (0-180, 0-90, 90-180 deg)", "6 blocks", f"{len(set(allb))} distinct blocks; required present: {have_req}", have_req)
        chk("8.6", "exactly six complete data blocks (locked wording) / only Boundaries 1 and 4 scored", "6 blocks; boundaries {1, 4}", f"{len(blocks)} blocks; boundaries {sorted({b['bdy'] for b in blocks})}; macro boundaries {M['fluence_boundaries']}", len(blocks) == 6 and sorted({b['bdy'] for b in blocks}) == [1, 4] and M["fluence_boundaries"] == [1, 4],
            "Deviation A for T010_PLANAR: all eight boundaries were scored (24 blocks)" if len(blocks) != 6 else "")
        full = all(b["n"] == 100 for b in blocks) and not probs and len(set(allb)) == len(allb)
        chk("8.6", "100 rows per block, no duplicate block, no malformed row, 'End of File' present", "100 rows x blocks", f"rows per block {sorted({b['n'] for b in blocks})}; duplicates {len(allb) - len(set(allb))}; problems {probs}", full)
        grid_ok = all(np.allclose(b["elo"], EDGES_KEV[:-1], rtol=7e-4) and np.allclose(b["eup"], EDGES_KEV[1:], rtol=7e-4) and np.allclose(b["eup"][:-1], b["elo"][1:], rtol=1e-12) for b in blocks)
        chk("8.6", "energy grid: 100 log bins, 10 keV - 1 GeV, contiguous (printed to 5 digits)", "geomspace(10 keV, 1e6 keV, 101)", f"{blocks[0]['elo'][0]} .. {blocks[0]['eup'][-1]} keV", grid_ok)
        emean_ok = all(np.all((b["emean"] == 0) | ((b["emean"] >= b["elo"] * (1 - 1e-3)) & (b["emean"] <= b["eup"] * (1 + 1e-3)))) for b in blocks)
        chk("8.6", "reported mean energy inside its bin (or 0 for empty bins)", True, emean_ok, emean_ok)
        stamps_ok = all(b["created"].replace("  ", " ") == s_mlo for b in blocks)
        chk("8.6", "every block carries the run stamp; particle = proton", True, stamps_ok and all(b["par"] == "proton" for b in blocks), stamps_ok and all(b["par"] == "proton" for b in blocks))
        sums_ok = True
        for bd in sorted({b["bdy"] for b in blocks}):
            tot, f_, bk = block(blocks, bd, 0.0, 180.0), block(blocks, bd, 0.0, 90.0), block(blocks, bd, 90.0, 180.0)
            sums_ok &= bool(np.allclose(tot["value"], f_["value"] + bk["value"], rtol=2e-4, atol=1e-3 * 8529))
        chk("8.6", "block consistency: total (0-180) = forward (0-90) + backward (90-180) bin by bin, to printed precision", True, sums_ok, sums_ok)
        b1f = block(blocks, 1, *FWD)["value"].sum()
        chk("8.7", "Boundary-1 forward fluence equals the incident fluence within 1e-3", 8.5289e9, f"{b1f:.6e}", abs(b1f / 8.5289e9 - 1) < 1e-3)
    else:
        rows_ = mn.parse_dose_mlo(mlo_t)["rows"]
        chk("8.6", "dose MLO: seven layers, thickness and density columns", "7 rows; thickness " + str([x * 1e-4 for x in exp_th]) + " cm", f"{len(rows_)} rows", len(rows_) == 7 and all(abs(rows_.thickness_cm.iloc[i] * 1e4 - exp_th[i]) < 1e-9 for i in range(7)) and bool(np.allclose(rows_.density_g_cm3, [2.2, 19.3, 2.25, 1.85, 4.78, 3.38, 2.2])))
        chk("8.6", "macro dose layers 1-7 in rad; no fluence analysis", "dose layers [1..7], rad", f"{M['dose_layers']}, {M.get('dose_unit')}", M["dose_layers"] == list(range(1, 8)) and M.get("dose_unit") == "rad" and not M["fluence_boundaries"])
        mr = R["dose_rows"]
        agree = bool(np.allclose(mr.dose_rad.to_numpy(), rows_.dose_rad.to_numpy(), rtol=1e-4) and np.allclose(mr.error_rad.to_numpy(), rows_.error_rad.to_numpy(), rtol=1e-3))
        chk("8.6", "dose MLO equals the (rounded) dose table of the MLR", True, agree, agree, "full-precision MLO values are used for the benchmark; the MLR is used for consistency only")
    # rule 7: beam direction
    chk("8.7", "macro beam direction /gps/direction 0 0 1 (normal incidence)", (0.0, 0.0, 1.0), M.get("gps_direction"), M.get("gps_direction") == (0.0, 0.0, 1.0), "source-page screenshot not supplied (documentation limitation; the rule's lead-in names the MLR/MLO/macro as the evidence)")
    chk("8.7", "source spectrum macro executed", "/control/execute spenvis_gps.g4mac", M.get("gps_macro_referenced"), M.get("gps_macro_referenced") == "spenvis_gps.g4mac", "the content of spenvis_gps.g4mac is not available (Deviation B)")
    # rule 8: provenance
    chk("8.8", "native files, unedited, no pasted or recovered text", "native export with SHA-256", "recovered text of SPENVIS outputs supplied through ChatGPT; SHA-256 recorded; file names of two files carry a doubled .txt.txt", False, "NOT satisfied as written (Deviation D); contents checkable, byte-for-byte authentication impossible")
    chk_rows += out
    allc = pd.DataFrame(out)
    hard = allc[~allc.locked_rule.isin(["8.8"])]
    fails = hard[~hard.passed]
    r6 = allc[(allc.locked_rule == "8.6") & ~allc.passed]
    cls_rows.append(dict(simulation=name, thickness_um=t, run_kind=kind, created_server_time=s_mlr, runtime_s=R["sim_time_s"], configuration_checks_passed=f"{int(hard.passed.sum())}/{len(hard)}", failed_configuration_checks="; ".join(fails.check.str.slice(0, 80)) or "none",
                         configuration_status="VALIDATED" if fails.empty else "CONFIGURATION DEVIATION (rule 8.6: extra scoring)",
                         provenance="RECOVERED_TEXT_VIA_CHATGPT_NOT_AUTHENTICATED", independently_authenticated=False,
                         eligibility_literal_locked_rule="NOT ELIGIBLE (rule 8.8 provenance" + ("; rule 8.6 six blocks" if len(r6) else "") + ")",
                         eligibility_for_primary_analysis=("ELIGIBLE with documented deviation D (provenance accepted by the user's Stage B authorisation)" if fails.empty else "NOT ELIGIBLE for the primary benchmark (locked rule 8.6); data retained for exploratory use"),
                         notes="Boundary-1 and Boundary-4 blocks parse completely; exploratory use only, not preregistered" if not fails.empty else ""))
chk_df = pd.DataFrame(chk_rows)
chk_df.to_csv(TAB / "REPEAT_SIMULATION_CHECKS.csv", index=False)
cls = pd.DataFrame(cls_rows)
cls.to_csv(TAB / "REPEAT_SIMULATION_CLASSIFICATION.csv", index=False)
with open(B / "preregistration" / "PREREGISTRATION_LEDGER.csv", "a") as f:
    f.write(f"{utc_now()},stage B repeat run T010_PLANAR_R2 classification locked BEFORE any comparison,tables/REPEAT_SIMULATION_CLASSIFICATION.csv,{sha(TAB / 'REPEAT_SIMULATION_CLASSIFICATION.csv')}\n")
    f.write(f"{utc_now()},stage B repeat run check table locked,tables/REPEAT_SIMULATION_CHECKS.csv,{sha(TAB / 'REPEAT_SIMULATION_CHECKS.csv')}\n")
pd.set_option("display.width", 300)
pd.set_option("display.max_colwidth", 140)
print(cls.T.to_string())
print(chk_df[~chk_df.passed][["simulation", "locked_rule", "check", "found"]].to_string())
