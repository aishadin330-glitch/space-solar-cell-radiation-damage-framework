"""Minimum-coverglass-thickness benchmark: built-in (CSDA) transport vs matched MULASSIS imports.

One command reproduces everything (convergence sweep, both methods' decisions, agreement verdict):

    python -m src.benchmark paper_stack.yaml --layer coverglass --thicknesses 5,25,50,100,200 \\
        --requirement-W 263.17 --illustrative --make-convergence --out-dir diagnostics/benchmark_v4 [--mulassis-dir DIR]

Or reuse a saved sweep with --convergence-csv FILE (made by `python -m src.convergence`, or by --make-convergence); its rows must match
this configuration and these thicknesses, else the affected candidates are UNRESOLVED with the reason.

Kept distinct (see decision.py): numerical variation (convergence sweep), Monte Carlo statistics (MULASSIS header
relative_stat_uncertainty_dd, UNKNOWN if absent), and low-energy model sensitivity (scenarios: excluded vs counted tail, glass stopping x scales).
Each branch sets its transport mode explicitly: 'csda' columns always come from the built-in model, 'mulassis' columns always from imports
(DIR/t<thickness>/shielded_<particle>.csv and DIR/t<thickness>/dose_by_layer.csv, header: transport.import_header).
Outputs in <out-dir>/benchmark_<study>_<timestamp>/: benchmark.json (machine readable), benchmark.csv, benchmark.md, convergence.csv, run folders.
The requirement is mandatory; an illustrative one must be flagged with --illustrative."""
import argparse
import copy
import datetime
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import config, convergence, decision, degrade
from .decision import Candidate, select_detailed
from .run_pipeline import run, set_path
from .transport import _meta, import_uncertainties


def as_csda(cfg):
    c = copy.deepcopy(cfg)
    c["transport"]["mode"] = "csda"
    c["transport"].pop("import", None)
    return config.validate(c, ".")


def as_import(cfg, d, particles):
    c = copy.deepcopy(cfg)
    c["transport"]["mode"] = "import"
    c["transport"]["import"] = {"shielded_spectra": {p: str(d / f"shielded_{p}.csv") for p in particles},
                                "dose_by_layer": str(d / "dose_by_layer.csv")}
    return config.validate(c, ".")


def compare_spectra(csda_dir, ml_dir, out_csv):
    """Compare the proton spectrum entering the active layer from the two transports on the pipeline's common bins.
    Both run folders hold spectra_proton.csv on the same grid. Writes the per-bin table and returns summary metrics."""
    a, b = (pd.read_csv(d / "spectra_proton.csv") for d in (csda_dir, ml_dir))
    E = a.energy_MeV.to_numpy()
    r = E[1] / E[0]
    edges = E[0] / r ** 0.5 * r ** np.arange(len(E) + 1)
    dE = np.diff(edges)
    fa, fb = a.phi_shielded_active.to_numpy() * dE, b.phi_shielded_active.to_numpy() * dE
    da, db = a.dd_MeV_g.to_numpy(), b.dd_MeV_g.to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(fa > 0, fb / fa, np.nan)
    pd.DataFrame({"energy_lo_MeV": edges[:-1], "energy_hi_MeV": edges[1:], "csda_fluence_cm2": fa, "mulassis_fluence_cm2": fb,
                  "mulassis_over_csda": ratio, "csda_dd_MeV_g": da, "mulassis_dd_MeV_g": db}).to_csv(out_csv, index=False)

    def part(x, hi):
        return float(x[edges[1:] <= hi + 1e-12].sum())

    def cutoff(f):                 # lowest bin carrying more than 1% of the peak bin fluence
        return float(edges[:-1][np.argmax(f > 0.01 * f.max())]) if f.max() > 0 else float("nan")

    return {"total_csda_cm2": float(fa.sum()), "total_mulassis_cm2": float(fb.sum()),
            "total_ratio": float(fb.sum() / fa.sum()) if fa.sum() else float("nan"),
            "below_1MeV_csda_cm2": part(fa, 1.0), "below_1MeV_mulassis_cm2": part(fb, 1.0),
            "below_0p5MeV_csda_cm2": part(fa, 0.5), "below_0p5MeV_mulassis_cm2": part(fb, 0.5),
            "dd_total_csda": float(da.sum()), "dd_total_mulassis": float(db.sum()),
            "dd_below_1MeV_share_csda": part(da, 1.0) / da.sum() if da.sum() else float("nan"),
            "dd_below_1MeV_share_mulassis": part(db, 1.0) / db.sum() if db.sum() else float("nan"),
            "lowest_energy_bin_above_1pct_of_peak_csda_MeV": cutoff(fa), "lowest_energy_bin_above_1pct_of_peak_mulassis_MeV": cutoff(fb)}


def _lost_dd(folder):
    return float(pd.read_csv(folder / "damage.csv").lost_outside_grid_dd_MeV_g.sum())


def _jsonable(statuses):
    return {f"{t:g}": {"status": s, "reason": why} for t, (s, why) in statuses.items()}


DEFAULT_CONV_BPD, DEFAULT_CONV_PPD, DEFAULT_STOPPING_SCALES = "20,30,40,80", "6400,9000,12800", "0.95,1.0,1.05"


def run_benchmark(cfg0, layer, ts, requirement_W, illustrative=False, *, convergence_csv=None, make_convergence=False,
                  conv_bpd=DEFAULT_CONV_BPD, conv_ppd=DEFAULT_CONV_PPD, stopping_scales=DEFAULT_STOPPING_SCALES,
                  mulassis_dir=None, out_dir=None, progress=None):
    """The whole benchmark as a function (the command line below is a thin wrapper). cfg0: a validated config (config.load / config.validate);
    ts: candidate thicknesses in um; progress: optional callable(fraction, message). Writes <out_dir or run.output_dir>/benchmark_<study>_<timestamp>/
    and returns (result dict as in benchmark.json, that folder)."""
    ts = [float(t) for t in ts]
    scales = [float(x) for x in str(stopping_scales).split(",")]
    if not (make_convergence or convergence_csv):
        raise ValueError("give a saved convergence file or make_convergence=True: the numerical variation must come from convergence data")
    if 1.0 not in scales:
        raise ValueError("stopping scales must include 1.0 (the nominal stopping power)")
    parent = Path(out_dir) if out_dir else Path(cfg0["run"]["output_dir"])
    root = parent / f"benchmark_{cfg0['study']['name']}_{datetime.datetime.now():%Y%m%d-%H%M%S}"
    root.mkdir(parents=True, exist_ok=True)
    ints = lambda s: [int(x) for x in str(s).split(",")]  # noqa: E731
    _p = progress or (lambda frac, msg: None)
    warns = {}
    if make_convergence:
        _p(0.02, "convergence sweep (this is the slowest step)")
        conv = convergence.run_sweep(cfg0, layer, ts, ints(conv_bpd), ints(conv_ppd), root / "convergence.csv")
        conv_src = str(root / "convergence.csv")
    else:
        conv, conv_src = pd.read_csv(convergence_csv), str(convergence_csv)
    deg = degrade.load_degradation(cfg0["damage"]["degradation_file"])
    P0, REQ = cfg0["array"]["bol_power_W"], requirement_W
    parts = [s["particle"] for s in cfg0["mission"]["spectra"]]
    synthetic = [Path(f).name for f in list(cfg0["damage"]["niel_files"].values()) + [cfg0["damage"]["degradation_file"]] if "SYNTHETIC" in Path(f).name.upper()]

    # ---- built-in transport: nominal + low-energy sensitivity scenarios -----------------------------------------------
    rows, cands, scen_power = [], [], {}
    for k_t, t in enumerate(ts):
        _p(0.35 + 0.35 * k_t / len(ts), f"built-in model, {t:g} um")
        base = copy.deepcopy(cfg0)
        set_path(base, f"cell.layers.{layer}.thickness_um", t)
        powers = {}
        for s in scales:
            c = copy.deepcopy(base)
            lay = next(L for L in c["cell"]["layers"] if L["name"] == layer)
            lay["density_g_cm3"] *= s
            folder = root / f"csda_t{t:g}" if s == 1.0 else root / "scenarios" / f"csda_t{t:g}_x{s:g}"
            r = run(as_csda(c), folder)
            powers[(s, "excluded")] = r["eol_power_W"]
            powers[(s, "counted")] = P0 * degrade.remaining(deg, r["dd_MeV_g"] + _lost_dd(folder))["Pmax"]
            if s == 1.0:
                nominal = r
                warns[f"csda_t{t:g}"] = list(r["warnings"])
        u_num, why = convergence.numeric_variation(conv, cfg0, layer, t, nominal["eol_power_W"])
        cands.append(Candidate(t, nominal["eol_power_W"], u_num, 0.0, why))
        scen_power[t] = powers
        rows.append({"thickness_um": t, "csda_power_W": nominal["eol_power_W"], "csda_dd_MeV_g": nominal["dd_MeV_g"],
                     "csda_u_numeric_W": u_num, "csda_numeric_reason": why,
                     "csda_scenario_min_W": min(powers.values()), "csda_scenario_max_W": max(powers.values()),
                     "csda_power_tail_counted_W": powers[(1.0, "counted")]})
    nominal_sel = select_detailed(cands, REQ)
    scen_sel = {}
    for key in [(s, tl) for s in scales for tl in ("excluded", "counted")]:
        scen_sel[key] = select_detailed([Candidate(c.thickness_um, scen_power[c.thickness_um][key], c.u_numeric_W, 0.0, c.numeric_reason) for c in cands], REQ)
    robust = all(r["selected"] == nominal_sel["selected"] and r["outcome"] == nominal_sel["outcome"] for r in scen_sel.values())
    csda = {"available": True, "outcome": nominal_sel["outcome"], "selected": nominal_sel["selected"], "reason": nominal_sel["reason"],
            "scenario_robust": robust}
    for row, c in zip(rows, cands):
        st, why = nominal_sel["statuses"][c.thickness_um]
        row.update(csda_margin_W=c.power_W - REQ, csda_status=st, csda_reason=why,
                   csda_status_by_scenario=",".join(sorted({scen_sel[k]["statuses"][c.thickness_um][0] for k in scen_sel})))

    # ---- MULASSIS imports: use whatever valid exports exist; record the rest with the reason ---------------------------
    ml_dir = Path(mulassis_dir) if mulassis_dir else None
    coverage = {"valid": [], "missing": [], "rejected": {}}
    spec_cmp, mc = {}, []
    for t, row in zip(ts, rows):
        d = ml_dir / f"t{t:g}" if ml_dir else None
        if d is None or not d.is_dir():
            mc.append(Candidate(t, None, None, None, missing_reason="no matched MULASSIS export directory"))
            coverage["missing"].append(t)
            continue
        base = copy.deepcopy(cfg0)
        set_path(base, f"cell.layers.{layer}.thickness_um", t)
        try:          # a supplied but malformed or mismatched export is rejected for THIS thickness, visibly, never skipped silently
            _p(0.75 + 0.2 * len(coverage["valid"]) / len(ts), f"MULASSIS export, {t:g} um")
            r = run(as_import(base, d, parts), root / f"mulassis_t{t:g}")
            warns[f"mulassis_t{t:g}"] = list(r["warnings"])
            fl_unc, dd_unc = import_uncertainties(_meta(d / f"shielded_{parts[0]}.csv"))
            pw = []          # numerical (re-binning) variation of the downstream chain on the SAME MULASSIS spectrum
            for bpd in ints(conv_bpd):
                c = copy.deepcopy(base)
                c["spectrum"]["bins_per_decade"] = bpd
                pw.append(run(as_import(c, d, parts), root / "scenarios" / f"mulassis_t{t:g}_b{bpd}")["eol_power_W"])
        except (ValueError, OSError) as e:      # ImportMismatch, ConfigError, parse errors and missing files all land here
            mc.append(Candidate(t, None, None, None, missing_reason=f"export rejected: {e}"))
            coverage["rejected"][t] = str(e)
            continue
        u_stat = decision.power_u_from_dd(deg, r["dd_MeV_g"], dd_unc, P0)      # None if the Dd uncertainty is unknown
        u_num = float(max(abs(p - r["eol_power_W"]) for p in pw))
        mc.append(Candidate(t, r["eol_power_W"], u_num, u_stat))
        coverage["valid"].append(t)
        spec_cmp[f"{t:g}"] = compare_spectra(root / f"csda_t{t:g}", root / f"mulassis_t{t:g}", root / f"spectrum_comparison_t{t:g}.csv")
        row.update(mulassis_power_W=r["eol_power_W"], mulassis_dd_MeV_g=r["dd_MeV_g"], mulassis_u_numeric_rebinning_W=u_num,
                   mulassis_u_stat_dd_W=u_stat, mulassis_rel_unc_fluence=fl_unc, mulassis_rel_unc_dd=dd_unc,
                   mulassis_margin_W=r["eol_power_W"] - REQ,
                   **{f"spec_{k}": v for k, v in spec_cmp[f"{t:g}"].items()})
    cov_json = {"valid": coverage["valid"], "missing": coverage["missing"], "rejected": {f"{t:g}": m for t, m in coverage["rejected"].items()}}
    if ml_dir is None:
        ml = {"available": False, "reason": "no --mulassis-dir given: no matched MULASSIS export"}
    elif not coverage["valid"]:
        ml = {"available": False, "coverage": cov_json,
              "reason": f"no valid export for any candidate (missing {[f'{t:g}' for t in coverage['missing']]}; rejected {list(cov_json['rejected'])})"}
    else:
        msel = select_detailed(mc, REQ)
        for row, c in zip(rows, mc):
            row["mulassis_status"], row["mulassis_reason"] = msel["statuses"][c.thickness_um]
        ml = {"available": True, "outcome": msel["outcome"], "selected": msel["selected"], "reason": msel["reason"],
              "scenario_robust": None, "ignored_unresolved_thicker": msel["ignored_unresolved_thicker"],
              "statuses": _jsonable(msel["statuses"]), "coverage": cov_json, "spectrum_comparison": spec_cmp}
    verdict, why = decision.agreement_verdict(csda, ml)

    df = pd.DataFrame(rows)
    df.to_csv(root / "benchmark.csv", index=False)
    result = {"config": cfg0["study"]["name"], "layer_varied": layer, "candidates_um": ts, "requirement_W": REQ,
              "requirement_is_illustrative": bool(illustrative), "bol_power_W": P0, "convergence_source": conv_src,
              "synthetic_inputs": synthetic, "warnings": warns,
              "methods": {"csda": {**csda, "statuses": _jsonable(nominal_sel["statuses"]),
                                   "ignored_unresolved_thicker": nominal_sel["ignored_unresolved_thicker"],
                                   "scenario_selections": {f"stopping x{k[0]:g}, tail {k[1]}": {"selected": v["selected"], "outcome": v["outcome"]} for k, v in scen_sel.items()}},
                          "mulassis": ml},
              "agreement": {"verdict": verdict, "reason": why}}
    (root / "benchmark.json").write_text(json.dumps(result, indent=2, default=float), encoding="utf-8")
    label = "ILLUSTRATIVE requirement" if illustrative else "requirement"
    banner = (f"**Depends on SYNTHETIC inputs: {', '.join(synthetic)}.**\n\n" if synthetic else "")
    (root / "benchmark.md").write_text(
        f"# Benchmark: {cfg0['study']['name']}\n\n{banner}{label}: {REQ} W (BOL {P0} W). Convergence data: `{conv_src}`.\n\n"
        f"- Built-in: **{csda['outcome']}**" + (f", {csda['selected']:g} um" if csda["selected"] else "") + f". {csda['reason']}. Robust to low-energy scenarios: {robust}.\n"
        f"- MULASSIS: " + (f"**{ml['outcome']}**" + (f", {ml['selected']:g} um" if ml.get("selected") else "") + f". {ml['reason']}" if ml["available"] else f"**not evaluated**. {ml['reason']}") + "\n"
        f"- **Agreement: {verdict}.** {why}\n\n" + _coverage_md(ml, spec_cmp) + df.to_string(index=False) + "\n", encoding="utf-8")
    _p(1.0, "done")
    return result, root


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("--layer", required=True, help="name of the layer whose thickness is varied")
    ap.add_argument("--thicknesses", required=True, help="comma-separated candidate thicknesses, um")
    ap.add_argument("--requirement-W", type=float, required=True)
    ap.add_argument("--illustrative", action="store_true", help="the requirement is illustrative, not a project requirement")
    ap.add_argument("--convergence-csv", help="saved sweep from src.convergence (rows must match this config and these thicknesses)")
    ap.add_argument("--make-convergence", action="store_true", help="run the convergence sweep first (writes convergence.csv in the output folder)")
    ap.add_argument("--conv-bpd", default=DEFAULT_CONV_BPD)
    ap.add_argument("--conv-ppd", default=DEFAULT_CONV_PPD)
    ap.add_argument("--stopping-scales", default=DEFAULT_STOPPING_SCALES, help="glass stopping-power factors for the low-energy sensitivity scenarios")
    ap.add_argument("--mulassis-dir")
    ap.add_argument("--out-dir", help="parent directory for the benchmark folder (default: the config's run.output_dir)")
    a = ap.parse_args(argv)
    if not (a.make_convergence or a.convergence_csv):
        ap.error("give --convergence-csv FILE or --make-convergence: the numerical variation must come from convergence data")
    if 1.0 not in [float(x) for x in a.stopping_scales.split(",")]:
        ap.error("--stopping-scales must include 1.0 (the nominal stopping power)")
    result, root = run_benchmark(config.load(a.config), a.layer, [float(x) for x in a.thicknesses.split(",")], a.requirement_W, a.illustrative,
                                 convergence_csv=a.convergence_csv, make_convergence=a.make_convergence, conv_bpd=a.conv_bpd, conv_ppd=a.conv_ppd,
                                 stopping_scales=a.stopping_scales, mulassis_dir=a.mulassis_dir, out_dir=a.out_dir)
    csda, ml = result["methods"]["csda"], result["methods"]["mulassis"]
    print(f"built-in: {csda['outcome']} {csda['selected']} | robust to low-energy scenarios: {csda['scenario_robust']}")
    print(f"MULASSIS: {ml['outcome'] if ml['available'] else 'not evaluated: ' + ml['reason']}")
    print(f"agreement: {result['agreement']['verdict']}: {result['agreement']['reason']}")
    print(root)
    return result


def _coverage_md(ml, spec_cmp):
    cov = ml.get("coverage")
    if not cov:
        return ""
    out = [f"MULASSIS coverage: valid {cov['valid']} um; missing {cov['missing']} um; rejected {list(cov['rejected'])} um.\n"]
    for t, why in cov["rejected"].items():
        out.append(f"- rejected export at {t} um: {why}\n")
    for t, m in spec_cmp.items():
        out.append(f"- {t} um, proton spectrum entering the active layer (MULASSIS/built-in): total {m['total_ratio']:.3f}; below 1 MeV "
                   f"{m['below_1MeV_mulassis_cm2']:.3e} vs {m['below_1MeV_csda_cm2']:.3e} cm-2; share of Dd below 1 MeV "
                   f"{m['dd_below_1MeV_share_mulassis']:.3f} vs {m['dd_below_1MeV_share_csda']:.3f} (placeholder NIEL); per-bin table: spectrum_comparison_t{t}.csv\n")
    return "\n".join(out) + "\n\n"


if __name__ == "__main__":
    main()
