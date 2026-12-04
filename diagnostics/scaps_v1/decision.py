"""Coverglass decision with a SCAPS power response: spectrum at the absorber entrance -> added trap density -> remaining Pmax fraction -> pass/fail/unresolved.
For each tested thickness and each transport method (built-in model: all thicknesses; MULASSIS: only genuine exports = 100 um) the added trap density is
    N_add = m * sum_i fluence_i * V_i / t_absorber        (m = kappa * survival: UNKNOWN, scanned; V_i = NRT vacancies per proton from the SR-NIEL table, see src/defects.py)
and the remaining power fraction is read from the SCAPS response curve (response_<baseline>_<trap>.csv). Requirement: remaining fraction >= 263.17/313.3 = 0.84, ILLUSTRATIVE
(a fraction applies to a cell power density in W/m2 and to an array power in W alike: no area is assumed). The minimum thickness follows src/decision.py.
Run:  python diagnostics/scaps_v1/decision.py        Writes defect_density.csv, break_even.csv, results_table.csv, minimum_thickness.csv in this folder."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
from src import config, ddd_compare as dc, decision, defects, niel  # noqa: E402
from src.transport import _meta  # noqa: E402

THICKNESSES = (5, 25, 50, 100, 200)
BOL_W_M2, REQ_FRACTION = 313.3, 263.17 / 313.3
MAT, RHO, T_ABS_CM = "ThMA2MA2Pb3I10", 1.85, 0.6e-4
MULTIPLIERS = (1, 10, 100, 1000, 10000)
YIELDS = [("SRIM thresholds", "SRIM", "srniel_total_srimEd.csv"), ("AIMD thresholds (partly transferred; S assumed)", "AIMD (partly transferred; S assumed)", "srniel_total_aimdEd.csv")]


def spectra(cfg):
    """{(thickness, method, quantity): per-bin fluence at the perovskite entrance (cm-2)} and the bin centres."""
    out = {}
    for t in THICKNESSES:
        c = {**cfg, "cell": {**cfg["cell"], "layers": [dict(L) for L in cfg["cell"]["layers"]]}}
        c["cell"]["layers"][0]["thickness_um"] = float(t)
        inc, _, _ = dc.incident_spectrum(c)
        out[(t, "built-in model", "normal-incidence planar (= omnidirectional)")] = dc.model_entrance(c, inc, 51200)[0]
    pb = pd.read_csv(ROOT / "diagnostics" / "ddd_comparison_t100" / "per_bin.csv")
    out[(100, "MULASSIS", "planar forward 0-90 deg (like-for-like)")] = pb.mulassis_b4_planar_fwd_cm2.to_numpy()
    out[(100, "MULASSIS", "omnidirectional forward 0-90 deg")] = pb.mulassis_b4_omni_fwd_cm2.to_numpy()
    return out, pb.centre_MeV.to_numpy()


def curve(path):
    d = pd.read_csv(path)
    n, r = d.n_add_cm3.to_numpy(), np.minimum.accumulate(d.pmax_ratio.to_numpy())      # enforce a non-increasing response
    return n, r


def ratio_at(n_grid, r_grid, n):
    """Remaining fraction at added trap density n: linear from (0, 1) to the first point, log-linear after, clamped beyond the last point."""
    if n <= 0:
        return 1.0
    if n < n_grid[1]:
        return 1.0 + (r_grid[1] - 1.0) * n / n_grid[1]
    return float(np.interp(np.log10(n), np.log10(n_grid[1:]), r_grid[1:]))


def fail_density(n_grid, r_grid, level=REQ_FRACTION):
    """Added trap density at which the remaining fraction falls to `level` (inf if it never does within the curve)."""
    if r_grid[-1] > level:
        return float("inf")
    k = int(np.argmax(r_grid <= level))
    if k == 0:
        return 0.0
    if k == 1:
        return float(n_grid[1] * (1 - level) / (1 - r_grid[1]))
    return float(10 ** np.interp(level, r_grid[k - 1:k + 1][::-1], np.log10(n_grid[k - 1:k + 1])[::-1]))


def main():
    cp = ROOT / "paper_stack_perovskite_niel.yaml"
    cfg = config.validate(yaml.safe_load(cp.read_text(encoding="utf-8")), cp.parent, require_damage=False)
    spec, cen = spectra(cfg)
    rows = []
    for ylab, edset, nfile in YIELDS:
        tab = niel.load_niel(ROOT / "diagnostics" / "srniel" / nfile)
        ed = defects.mass_weighted_ed(MAT, defects.ED_SETS[edset])
        for mode in ("thin", "track"):
            V = defects.vacancies_per_proton(defects.damage_energy(cen, tab, MAT, RHO, T_ABS_CM, mode), ed)
            for (t, method, q), f in spec.items():
                rows.append({"thickness_um": t, "method": method, "scored_quantity": q, "thresholds": ylab, "Ed_eff_eV": ed, "damage_model": mode, "entrance_fluence_cm2": f.sum(),
                             "mean_vacancies_per_proton": float((f * V).sum() / f.sum()), "n_add_m1_cm3": defects.trap_density(f, V, T_ABS_CM)})
    dens = pd.DataFrame(rows)
    dens.to_csv(HERE / "defect_density.csv", index=False)
    curves = {p.stem.replace("response_", ""): curve(p) for p in sorted(HERE.glob("response_*.csv"))}
    if not curves:
        print("no response_*.csv yet: run response_curve.py first")
        return
    be, res, mins = [], [], []
    mc_rel = float(_meta(ROOT / "diagnostics" / "benchmark_v6" / "mulassis" / "t100" / "shielded_proton.csv")["relative_stat_uncertainty_dd"])    # MULASSIS statistical 1-sigma on DDD
    num_rel = 0.001                                                                                                   # built-in numerical variation at 51200 points/decade (model_numerics.csv)
    for cname, (ng, rg) in curves.items():
        nf = fail_density(ng, rg)
        for _, r in dens.iterrows():
            be.append({"curve": cname, **{k: r[k] for k in ("thickness_um", "method", "scored_quantity", "thresholds", "damage_model")}, "n_add_m1_cm3": r.n_add_m1_cm3, "n_fail_cm3": nf,
                       "breakeven_multiplier": nf / r.n_add_m1_cm3})
            for m in MULTIPLIERS:
                n = m * r.n_add_m1_cm3
                rem = ratio_at(ng, rg, n)
                u = abs(ratio_at(ng, rg, n * (1 + (mc_rel if r.method == "MULASSIS" else num_rel))) - ratio_at(ng, rg, n * (1 - (mc_rel if r.method == "MULASSIS" else num_rel)))) / 2
                st = decision.classify(rem * BOL_W_M2, REQ_FRACTION * BOL_W_M2, u * BOL_W_M2)
                res.append({"curve": cname, **{k: r[k] for k in ("thickness_um", "method", "scored_quantity", "thresholds", "damage_model")}, "multiplier_kappa_x_survival": m, "n_add_cm3": n,
                            "remaining_pmax_fraction": rem, "u_fraction": u, "requirement_fraction_illustrative": REQ_FRACTION, "status": st})
    be, res = pd.DataFrame(be), pd.DataFrame(res)
    be.to_csv(HERE / "break_even.csv", index=False)
    res.to_csv(HERE / "results_table.csv", index=False)
    # minimum thickness per rule, per curve, thresholds, damage model, method and multiplier
    for keys, g in res[res.scored_quantity.isin(["normal-incidence planar (= omnidirectional)", "planar forward 0-90 deg (like-for-like)"])].groupby(["curve", "thresholds", "damage_model", "method", "multiplier_kappa_x_survival"]):
        cands = [decision.Candidate(float(t), None, None, None, missing_reason="no genuine MULASSIS export") for t in THICKNESSES]
        for c in cands:
            hit = g[g.thickness_um == c.thickness_um]
            if len(hit):
                h = hit.iloc[0]
                c.power_W, c.u_numeric_W, c.u_stat_W, c.missing_reason = h.remaining_pmax_fraction * BOL_W_M2, h.u_fraction * BOL_W_M2, 0.0, ""
        s = decision.select_detailed(cands, REQ_FRACTION * BOL_W_M2)
        mins.append({**dict(zip(("curve", "thresholds", "damage_model", "method", "multiplier_kappa_x_survival"), keys)), "outcome": s["outcome"], "minimum_um": s["selected"],
                     "statuses": ", ".join(f"{t:g}:{v[0]}" for t, v in s["statuses"].items())})
    pd.DataFrame(mins).to_csv(HERE / "minimum_thickness.csv", index=False)
    print(pd.DataFrame(mins).to_string(index=False)[:3000])


if __name__ == "__main__":
    main()
