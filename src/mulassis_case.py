"""Matched MULASSIS case package for ONE candidate thickness. Nothing here runs MULASSIS.

    python -m src.mulassis_case paper_stack.yaml --layer coverglass --thickness-um 100 --run-id MULASSIS-ISS-T100-001 \
        --out-dir diagnostics/benchmark_v5/mulassis_case_t100 [--verify-benchmark <benchmark_<study>_<timestamp> folder>]

Writes a NEW directory (an existing non-empty one is refused, so an earlier package is never silently reused or overwritten):
  CASE_SPEC.md                              ordered stack, irradiation direction, scoring surface, source, units, energy bounds, geometry, normalisation, hashes
  incident_proton_spectrum.csv              the MULASSIS source: planar mission-total differential fluence, taken from the built-in run itself
  builtin_shielded_spectrum_at_entrance.csv what the built-in model predicts at the scoring surface, on the pipeline's bins
  builtin_reference_values.csv              built-in numbers to compare against AFTER MULASSIS is run, with stopping-power sources
  header_shielded_proton.txt, header_dose_by_layer.txt   header blocks the importer requires
  MANIFEST.json                             SHA-256 of every input and package file, software versions, command, stopping sources, verification
  builtin_run/                              the full built-in pipeline run these values come from
The built-in reference run is produced by the same code and configuration as the benchmark. If any layer has no valid stopping power the build
FAILS and leaves no package (the earlier package that said 'UNAVAILABLE' was written by a generator that swallowed that error)."""
import argparse
import copy
import datetime
import hashlib
import json
import platform
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from . import config, materials, spectrum, transport
from .run_pipeline import _sha, run, set_path

REL_TOL = 1e-9          # the benchmark and the package run the same deterministic code: any larger difference means one of them is stale


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


ROOT = Path(__file__).resolve().parent.parent


def _rel(path):
    """Path relative to the project root when inside it (portable manifest), else as given."""
    p = Path(path).resolve()
    try:
        return str(p.relative_to(ROOT)).replace("\\", "/")
    except ValueError:
        return str(p).replace("\\", "/")


def _file_record(path):
    return {"path": _rel(path), "sha256": sha256(path), "bytes": Path(path).stat().st_size}


def _inputs(cfg, cfg_path):
    files = [("config", cfg_path)]
    files += [(f"spectrum_{s['particle']}", s["file"]) for s in cfg["mission"]["spectra"]]
    files += [(f"niel_{p}", f) for p, f in cfg["damage"]["niel_files"].items()]
    files.append(("degradation", cfg["damage"]["degradation_file"]))
    files += [(f"stopping_{L['name']}", Path(L["stopping_file"])) for L in cfg["cell"]["layers"] if L.get("stopping_file")]
    files += [(f"pstar_{L['material']}", materials._TABULATED[L["material"]]) for L in cfg["cell"]["layers"] if L["material"] in materials._TABULATED]
    seen, out = set(), {}
    for key, f in files:
        if str(f) not in seen:
            seen.add(str(f))
            out[key] = _file_record(f)
    return out


def _reference_rows(r, dmg, dose, sources, grid):
    rows = [
        ("shielded proton fluence at the entrance of the active layer", dmg.shielded_fluence_cm2[0], "cm-2", "mission total, inside the energy grid"),
        ("lowest incident energy reaching the active layer (cut-off)", dmg.cutoff_MeV[0], "MeV", "normal incidence through the upstream layers, exact range inversion with the stopping sources listed below"),
        ("fluence arriving at the active layer below the grid minimum, not counted", dmg.lost_outside_grid_fluence_cm2[0], "cm-2",
         f"energy_min_MeV = {grid[0]:g}; MULASSIS counts below this must be excluded the same way before comparing totals"),
        ("Dd in the active layer (PLACEHOLDER synthetic NIEL)", r["dd_MeV_g"], "MeV/g", "not a physical result for this cell"),
        ("EOL power (PLACEHOLDER synthetic NIEL and degradation)", r["eol_power_W"], "W per m2 of cell", "illustrative only"),
    ]
    for x in dose.itertuples():
        rows.append((f"total deposited dose, layer {x.layer} (local deposition, primaries only)", x.dose_Gy, "Gy",
                     "all kinetic energy lost by primary protons, assumed deposited where lost"))
        if "dose_electronic_Gy" in dose:
            by_construction = "; equals the total by construction: this layer uses the Bethe fallback, which has no nuclear term" if sources[x.layer].startswith("Bethe") else ""
            rows.append((f"electronic-stopping share of that dose, layer {x.layer}", x.dose_electronic_Gy, "Gy",
                         "integral of (S_el/S_tot) dE; MULASSIS dose is not directly this" + by_construction))
    rows += [(f"stopping power source, layer {k}", v, "", "") for k, v in sources.items()]
    return pd.DataFrame(rows, columns=["quantity", "value", "unit", "basis"])


def build(cfg_path, layer, thickness_um, run_id, out_dir, verify_benchmark=None, command=""):
    out = Path(out_dir)
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(f"{out} exists and is not empty: give a NEW output directory")
    cfg = config.load(cfg_path)
    set_path(cfg, f"cell.layers.{layer}.thickness_um", float(thickness_um))
    out.mkdir(parents=True, exist_ok=True)
    try:
        r = run(copy.deepcopy(cfg), out / "builtin_run")      # a StoppingModelError propagates: no package is left behind
    except Exception:
        shutil.rmtree(out, ignore_errors=True)
        raise
    layers, active = cfg["cell"]["layers"], cfg["cell"]["active_layer"]
    names = [L["name"] for L in layers]
    boundary = names.index(active) + 1                         # boundary 1 = front face of layer 1; boundary k+1 lies behind layer k
    sp = next(s for s in cfg["mission"]["spectra"] if s["particle"] == "proton")
    sha16, sha_full = _sha(sp["file"]), sha256(sp["file"])
    grid = spectrum.make_grid(**{k: cfg["spectrum"][k] for k in ("energy_min_MeV", "energy_max_MeV", "bins_per_decade")})
    sp_run = pd.read_csv(out / "builtin_run" / "spectra_proton.csv")
    dmg = pd.read_csv(out / "builtin_run" / "damage.csv")
    dose = pd.read_csv(out / "builtin_run" / "dose_by_layer.csv")
    lo, hi, width = grid[:-1], grid[1:], np.diff(grid)
    inc = sp_run.phi_incident_planar.to_numpy()
    sh = sp_run.phi_shielded_active.to_numpy()
    total_inc = float((inc * width).sum())
    nz = np.flatnonzero(inc > 0)
    pd.DataFrame({"energy_lo_MeV": lo, "energy_hi_MeV": hi, "diff_fluence_cm2_MeV": inc, "fluence_cm2": inc * width}).to_csv(out / "incident_proton_spectrum.csv", index=False)
    pd.DataFrame({"energy_lo_MeV": lo, "energy_hi_MeV": hi, "energy_centre_MeV": sp_run.energy_MeV, "diff_fluence_cm2_MeV": sh, "fluence_cm2": sh * width}
                 ).to_csv(out / "builtin_shielded_spectrum_at_entrance.csv", index=False)
    sources = {L["name"]: materials.stopping_source(materials.layer_model(L)) for L in layers}
    _reference_rows(r, dmg, dose, sources, grid).to_csv(out / "builtin_reference_values.csv", index=False)
    header = transport.import_header(cfg, "proton", run_id, sha16)
    (out / "header_shielded_proton.txt").write_text(header, encoding="utf-8")
    (out / "header_dose_by_layer.txt").write_text("".join(ln + "\n" for ln in header.splitlines() if ln[2:].split(":")[0] in ("run_id", "stack", "incident_spectrum_sha256_16")), encoding="utf-8")

    t, factor, geom = cfg["transport"], cfg["transport"]["omni_to_planar_factor"], cfg["transport"]["geometry"]
    stack_rows = "\n".join(f"| {i + 1} | {L['name']} | {L['material']} | {L['thickness_um']:g} | {L['density_g_cm3']:g} | {L['density_g_cm3'] * L['thickness_um'] * 0.1:.5g} | {sources[L['name']]} |"
                           for i, L in enumerate(layers))
    inputs = _inputs(cfg, cfg_path)
    bethe = [n for n in names if sources[n].startswith("Bethe")]
    ahead = [n for n in bethe if names.index(n) < names.index(active)]
    bethe_note = ("All layers have a tabulated stopping power." if not bethe else
                  f"Layers using the Bethe fallback: {', '.join(bethe)}. " +
                  (f"WARNING: {', '.join(ahead)} lie(s) in front of the active layer, so the built-in shielded spectrum is not trustworthy below ~1 MeV."
                   if ahead else "All of them lie at or behind the active layer: they affect only the built-in dose values for those layers, not the shielded spectrum at the scoring surface."))
    (out / "CASE_SPEC.md").write_text(f"""# Matched MULASSIS case: {layer} = {thickness_um:g} um (run_id {run_id})

ILLUSTRATIVE benchmark case. Built-in Dd and EOL power below use SYNTHETIC GaAs-derived NIEL and degradation placeholders (not perovskite data); the
requirement used elsewhere (263.17 W/m2 = 84 % of BOL {cfg['array']['bol_power_W']:g} W/m2) is illustrative, not a project requirement.
Nothing in this folder is a MULASSIS result. The built-in reference run needs a valid stopping power for every layer (the build aborts otherwise); the sources are in the table below.

## 1. Ordered stack (planar slab, 1-D), radiation-facing layer first
| # | name | material | thickness (um) | density (g/cm3) | areal density (mg/cm2) | built-in stopping power |
|---|---|---|---|---|---|---|
{stack_rows}

{bethe_note}

Irradiation direction: protons enter the **front face of layer 1 ({names[0]})** at normal incidence and travel through the layers in the order listed
(towards {names[-1]}). Layers behind the active layer do not affect protons already scored at its entrance but are part of the stack identity and of the dose-by-layer export.

## 2. Scoring surface
Planar proton fluence **at boundary {boundary}: the entrance of `{active}`**, i.e. the surface between `{names[boundary - 2]}` and `{active}` (boundary 1 is the front face of layer 1; boundary k+1 lies behind layer k).
Forward hemisphere only (0-180 deg, planar fluence); back-scattered particles are not scored. Dose per layer (Gy) is also needed for every layer in the table.

## 3. Source spectrum, units and normalisation
- Particle: proton only. File: `incident_proton_spectrum.csv`, taken from the built-in run's own incident spectrum (`builtin_run/spectra_proton.csv`), differential **mission-total** fluence in cm-2 MeV-1.
- Origin: SPENVIS project ISS_AP9AE9, AP9 mean trapped protons, 365 d, from `{sp['file']}`. SHA-256 {sha_full} (first 16 hex digits, {sha16}, go into both headers).
- Normalisation: the file is already multiplied by omni_to_planar_factor = {factor:g}, which means **{'the spectrum is used as normal-incidence planar fluence at full value (no angular reduction)' if factor == 1 else 'an angular reduction is applied'}**. Total incident fluence {total_inc:.6e} cm-2 per mission (one year).
- Energy bounds: pipeline grid {grid[0]:g}-{grid[-1]:g} MeV, {cfg['spectrum']['bins_per_decade']} bins per decade ({len(grid) - 1} bins). The incident spectrum is non-zero only from {lo[nz[0]]:.4g} to {hi[nz[-1]]:.4g} MeV (the SPENVIS table starts at that energy).
  Score MULASSIS from at most {grid[0]:g} MeV to at least {grid[-1]:g} MeV with bins at least as fine as the pipeline's; the importer treats `energy_MeV` as the sample point of each bin and rebins by interpolation, and anything outside the exported energy range is not counted.
  The built-in model reports {dmg.lost_outside_grid_fluence_cm2[0]:.4e} cm-2 reaching the active layer below {grid[0]:g} MeV (not counted); compare totals only after excluding that range from the MULASSIS result as well.
- Geometry in the headers: `{geom}`. **MULASSIS source definition must match this case**: a mono-directional normal-incidence beam carrying the spectrum above, so that the boundary-1 planar proton fluence reproduces the incident total {total_inc:.4e} cm-2.
  Check that FIRST. An isotropic-source run scored as planar fluence is a different case (factor 0.25 if the source is spherical-isotropic), would carry another omni_to_planar_factor and another incident spectrum, and the importer would refuse it.
  An existing thesis-folder run reproduced only about a quarter of the AP9 fluence at its boundary 1 (ratio 0.22-0.28 by energy): see `diagnostics/benchmark_v5/source_check.py` and its CSV; its cause is not settled.

## 4. What MULASSIS must export (native files, not PDF printouts)
1. The SPENVIS MULASSIS report (`spenvis_mlr.txt`: stack, source, histories, versions) and output (`spenvis_mlo.txt`) files.
2. Planar proton fluence at boundary {boundary}: `Value` and `Error` are particles/cm2 PER BIN with Elo/Eup in keV. Convert for the importer: `energy_MeV` = Emean/1000 (or the bin centre) and
   `diff_fluence_cm2_MeV` = Value / ((Eup - Elo)/1000). Keep the per-bin `Error` and the number of histories; if a damage-weighted uncertainty is derived (per-bin errors folded with the same NIEL file), put it in `relative_stat_uncertainty_dd`.
3. Dose per layer (Gy) for every layer in the table, same run.
4. Save as `<mulassis-dir>/t{thickness_um:g}/shielded_proton.csv` (header: `header_shielded_proton.txt`) and `dose_by_layer.csv` (header: `header_dose_by_layer.txt`), same run_id. Fill in `histories` and `software`.

## 5. Comparing, in this order
Shielded spectrum at the scoring surface on common bins (`builtin_shielded_spectrum_at_entrance.csv`; low-energy region first; the benchmark writes `spectrum_comparison_t{thickness_um:g}.csv`) -> Dd with the SAME NIEL file -> EOL power with the SAME degradation file and BOL.
Built-in reference values (`builtin_reference_values.csv`): shielded fluence {dmg.shielded_fluence_cm2[0]:.6e} cm-2, cut-off {dmg.cutoff_MeV[0]:.4f} MeV, Dd {r['dd_MeV_g']:.6e} MeV/g (placeholder NIEL), EOL power {r['eol_power_W']:.4f} W/m2 (placeholder).
Built-in transport limits: CSDA, primaries only, no secondaries, no nuclear-reaction losses, normal incidence; a difference to MULASSIS in the low-energy tail is the quantity under study.

## 6. Input hashes (SHA-256; full list and package-file hashes in MANIFEST.json)
""" + "\n".join(f"- {k}: `{v['path']}` `{v['sha256']}`" for k, v in inputs.items()) + "\n", encoding="utf-8")

    manifest = {"created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "command": command, "run_id": run_id,
                "case": {"layer_varied": layer, "thickness_um": float(thickness_um), "scoring_layer": active, "scoring_boundary": boundary, "scoring_surface": "entrance",
                         "geometry": geom, "omni_to_planar_factor": factor, "fluence_basis": "mission_total_cm2", "stack": transport.stack_string(layers),
                         "incident_total_fluence_cm2": total_inc, "energy_grid_MeV": [float(grid[0]), float(grid[-1])], "bins_per_decade": cfg["spectrum"]["bins_per_decade"],
                         "incident_nonzero_range_MeV": [float(lo[nz[0]]), float(hi[nz[-1]])], "incident_spectrum_sha256_16": sha16},
                "synthetic_inputs": [cfg["damage"]["niel_files"]["proton"], cfg["damage"]["degradation_file"]],
                "stopping_power_sources": sources, "software": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
                "inputs": inputs,
                "builtin_reference": {"shielded_fluence_cm2": float(dmg.shielded_fluence_cm2[0]), "dd_MeV_g": r["dd_MeV_g"], "eol_power_W": r["eol_power_W"],
                                      "total_dose_active_Gy": r["tid_active_Gy"], "electronic_dose_active_Gy": r["dose_electronic_active_Gy"], "warnings": r["warnings"]}}
    if verify_benchmark:
        manifest["verification"] = verify_against_benchmark(manifest["builtin_reference"], verify_benchmark, thickness_um, out)
    keep = [p for p in out.rglob("*") if p.is_file() and (p.parent == out or p.parent.name == "builtin_run" and p.suffix in (".csv", ".yaml"))]
    manifest["package_files"] = {str(p.relative_to(out)).replace("\\", "/"): sha256(p) for p in sorted(keep)}
    (out / "MANIFEST.json").write_text(json.dumps(manifest, indent=2, default=float), encoding="utf-8")
    return manifest


def verify_against_benchmark(ref, bench_dir, thickness_um, out):
    """Compare the package's built-in numbers with the benchmark run of the same thickness (benchmark.csv and csda_t<t>/damage.csv)."""
    bench = Path(bench_dir)
    row = pd.read_csv(bench / "benchmark.csv").set_index("thickness_um").loc[float(thickness_um)]
    dmg = pd.read_csv(bench / f"csda_t{thickness_um:g}" / "damage.csv")
    checks = []
    for name, mine, theirs in (("shielded_fluence_cm2", ref["shielded_fluence_cm2"], float(dmg.shielded_fluence_cm2[0])),
                               ("dd_MeV_g", ref["dd_MeV_g"], float(row.csda_dd_MeV_g)), ("eol_power_W", ref["eol_power_W"], float(row.csda_power_W))):
        rel = abs(mine - theirs) / abs(theirs)
        checks.append({"quantity": name, "package": mine, "benchmark": theirs, "rel_diff": rel, "ok": bool(rel <= REL_TOL)})
    return {"against": str(bench).replace("\\", "/"), "tolerance_rel": REL_TOL, "checks": checks, "all_ok": all(c["ok"] for c in checks)}


def verify_manifest(package_dir):
    """Recompute the SHA-256 of every file the manifest lists; returns the list of paths that changed or vanished (empty = intact)."""
    d = Path(package_dir)
    m = json.loads((d / "MANIFEST.json").read_text(encoding="utf-8"))
    bad = [rel for rel, h in m["package_files"].items() if not (d / rel).exists() or sha256(d / rel) != h]
    full = lambda p: Path(p) if Path(p).is_absolute() else ROOT / p  # noqa: E731
    bad += [v["path"] for v in m["inputs"].values() if not full(v["path"]).exists() or sha256(full(v["path"])) != v["sha256"]]
    return bad


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("--layer", required=True)
    ap.add_argument("--thickness-um", type=float, required=True)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--verify-benchmark", help="benchmark_<study>_<timestamp> folder to compare the built-in reference values with")
    a = ap.parse_args(argv)
    m = build(a.config, a.layer, a.thickness_um, a.run_id, a.out_dir, a.verify_benchmark, command="python -m src.mulassis_case " + " ".join(argv if argv is not None else sys.argv[1:]))
    v = m.get("verification")
    print(f"package: {a.out_dir}; built-in EOL power {m['builtin_reference']['eol_power_W']:.4f} W/m2, Dd {m['builtin_reference']['dd_MeV_g']:.6e} MeV/g")
    if v:
        print("verification vs benchmark:", "ALL MATCH" if v["all_ok"] else "MISMATCH", {c["quantity"]: f"{c['rel_diff']:.2e}" for c in v["checks"]})
        if not v["all_ok"]:
            sys.exit(2)


if __name__ == "__main__":
    main()
