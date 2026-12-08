"""Non-UI logic of the Streamlit app (app.py). Everything here is testable without a browser and contains no physics: it builds and
validates inputs with the existing backend (config, spectrum, niel, degrade, transport), starts `benchmark.run_benchmark`, and reads the
artifacts a run left on disk (benchmark.json/csv, per-thickness run folders) for display. Nothing is hard-coded about expected results.

Run directories: <runs root>/<timestamp>_<id>/ holds inputs/ (uploads, unchanged), mulassis/t<thickness>/ (the exports used), config.yaml
(the validated configuration that was run), gui_run.json (what the user entered, labels, hashes), results/ (backend output) and report.md."""
import copy
import datetime
import hashlib
import json
import os
import re
import secrets
import shutil
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib
import matplotlib.ticker
import numpy as np
import pandas as pd
import yaml

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from . import benchmark, config, degrade, niel, spectrum, transport  # noqa: E402
from .decision import combine_u  # noqa: E402
from .model import Spectrum  # noqa: E402
from .run_pipeline import _sha, prepare_spectrum, set_path  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LABELS = ("measured", "simulated", "synthetic", "unspecified")
UNITS = {"W": "W", "W/m2": "W/m²"}
INPUT_KEYS = ("spectrum", "niel", "degradation", "cell_stack", "bol_power", "requirement")
INPUT_TITLES = {"spectrum": "Mission spectrum", "niel": "NIEL table", "degradation": "Cell degradation curve", "cell_stack": "Cell stack and geometry",
                "bol_power": "Beginning-of-life power", "requirement": "End-of-life requirement"}
FORMATS = {
    "spectrum": "Two numeric columns picked by index (default: energy in column 0, MeV; value in column 1). Value = integral fluence (cm⁻², non-increasing with energy) or "
                "differential fluence (cm⁻² MeV⁻¹), mission-integrated. Non-numeric header lines are skipped; one table per file; energies strictly increasing.",
    "niel": "CSV; `#` comment lines allowed; first two columns `energy_MeV, niel_MeV_cm2_g`; energies increasing and positive, NIEL positive.",
    "degradation": "CSV; `#` comment lines allowed; columns exactly `Dd_MeV_g, Isc, Voc, Pmax`; remaining fractions in (0, 1]; at least 2 rows with increasing positive Dd.",
    "mulassis_shielded": "`# key: value` header lines (run_id, particle, scoring_layer, scoring_surface, stack, geometry, omni_to_planar_factor, incident_spectrum_sha256_16, "
                         "fluence_basis, histories, software), then columns `energy_MeV, diff_fluence_cm2_MeV`. The case package (`python -m src.mulassis_case`) writes the header block.",
    "mulassis_dose": "Same `run_id`, `stack`, `incident_spectrum_sha256_16` header lines as the shielded file, then columns `layer, particle, dose_Gy` for every layer.",
}

PRESETS = {
    "demo": dict(title="Synthetic demo (mission.yaml)", config="mission.yaml", layer="coverglass", thicknesses=[50.0, 100.0, 200.0], unit="W", requirement=84.0,
                 labels=dict(spectrum="synthetic", cell_stack="synthetic", bol_power="synthetic"),
                 note="Everything in this case is a made-up placeholder so the pipeline runs. BOL 100 W with an illustrative 84 W requirement."),
    "iss": dict(title="ISS perovskite stack (paper_stack.yaml)", config="paper_stack.yaml", layer="coverglass", thicknesses=[5.0, 25.0, 50.0, 100.0, 200.0],
                unit="W/m2", requirement=263.17,
                labels=dict(spectrum="simulated", cell_stack="simulated", bol_power="simulated"),
                note="2D Ruddlesden-Popper (ThMA)2(MA)2Pb3I10 stack from Kareem & Thaban 2025 with the SPENVIS AP9 ISS proton spectrum. NIEL and degradation are SYNTHETIC "
                     "placeholders; BOL 313.3 W/m² is the paper's AM0 simulation per m² of cell; 263.17 W/m² (84 % of BOL) is an illustrative requirement."),
}


# ------------------------------------------------------------------------------------------------ power units
def convert_power(value, unit, to_unit, area_m2):
    """Power value between 'W' (total) and 'W/m2' (density). Converting needs an explicit area; same units pass through."""
    if unit not in UNITS or to_unit not in UNITS:
        raise ValueError(f"power unit must be one of {list(UNITS)}")
    if unit == to_unit:
        return float(value)
    if not area_m2 or area_m2 <= 0:
        raise ValueError("converting between total power (W) and power density (W/m²) needs an explicit cell or array area in m²")
    return float(value) / area_m2 if (unit == "W" and to_unit == "W/m2") else float(value) * area_m2


def power_setup(bol, bol_unit, req, req_unit, area_m2):
    """(bol, requirement, basis unit, {field: error}): the backend works in one basis (that of the BOL value); the requirement is converted into it
    only with an explicit area. Both stay in their own units otherwise."""
    errors = {}
    if not (bol and bol > 0):
        errors["bol_power"] = "Enter a positive beginning-of-life power."
    if not (req and req > 0):
        errors["requirement"] = "Enter a positive end-of-life power requirement."
    if errors:
        return None, None, bol_unit, errors
    try:
        req_b = convert_power(req, req_unit, bol_unit, area_m2)
    except ValueError as e:
        errors["requirement"] = (f"The requirement is in {UNITS[req_unit]} but the beginning-of-life power is in {UNITS[bol_unit]}: {e}. "
                                 "Enter the area, or use the same unit for both.")
        return float(bol), None, bol_unit, errors
    if req_b > bol:
        errors["requirement"] = f"The requirement ({req_b:g} {UNITS[bol_unit]}) exceeds the beginning-of-life power ({bol:g} {UNITS[bol_unit]})."
    return float(bol), req_b, bol_unit, errors


def parse_thicknesses(text):
    """'5, 25, 50' -> sorted unique positive floats, or raises ValueError with an actionable message."""
    try:
        v = [float(x) for x in re.split(r"[,\s;]+", str(text).strip()) if x]
    except ValueError as e:
        raise ValueError(f"Candidate thicknesses must be numbers in µm separated by commas: {e}") from e
    if not v or any(x <= 0 for x in v):
        raise ValueError("Enter at least one candidate thickness; every value must be positive (µm).")
    return sorted(set(v))


# ------------------------------------------------------------------------------------------------ presets and configuration
def load_preset(key):
    return config.load(ROOT / PRESETS[key]["config"])


def build_config(base, *, study_name=None, technology=None, duration_years=None, omni_factor=None, layers=None, active=None, spectrum_entry=None,
                 niel_file=None, degradation_file=None, bol=None, bins_per_decade=None, transport_only=False):
    """Edit a copy of a validated config and validate it again (ConfigError on any problem). transport_only: no NIEL/degradation/BOL needed."""
    c = copy.deepcopy(base)
    if study_name:
        c["study"]["name"] = study_name
    if technology is not None:
        c["cell"]["technology"] = technology
    if duration_years is not None:
        c["mission"]["duration_years"] = duration_years
    if omni_factor is not None:
        c["transport"]["omni_to_planar_factor"] = omni_factor
    if layers is not None:
        c["cell"]["layers"] = [
            dict(name=str(L["name"]).strip(), material=L["material"], thickness_um=float(L["thickness_um"]),
                 density_g_cm3=float(L["density_g_cm3"]), **({"stopping_file": str(L["stopping_file"])} if L.get("stopping_file") else {}))
            for L in layers]
    if active is not None:
        c["cell"]["active_layer"] = active
    if spectrum_entry:
        c["mission"]["spectra"] = [{**c["mission"]["spectra"][0], **spectrum_entry}]
    if bins_per_decade:
        c["spectrum"]["bins_per_decade"] = int(bins_per_decade)
    if not transport_only:
        if niel_file:
            c["damage"]["niel_files"] = {"proton": str(niel_file)}
        if degradation_file:
            c["damage"]["degradation_file"] = str(degradation_file)
        if bol is not None:
            c["array"]["bol_power_W"] = float(bol)
    c["transport"]["mode"] = "csda"
    c["transport"].pop("import", None)
    if transport_only:                      # nothing from a preset is carried over for data that were not provided
        c.pop("damage", None)
        c.pop("array", None)
    return config.validate(c, ".", require_damage=not transport_only)


def synthetic_files(cfg):
    names = [s["file"] for s in cfg["mission"]["spectra"]]
    if "damage" in cfg:
        names += list(cfg["damage"]["niel_files"].values()) + [cfg["damage"]["degradation_file"]]
    return [Path(f).name for f in names if "SYNTHETIC" in Path(f).name.upper()]


def effective_labels(chosen, names):
    """User-chosen provenance labels; an input whose file name carries SYNTHETIC is always labelled synthetic (the backend's own rule)."""
    out = {k: chosen.get(k, "unspecified") for k in INPUT_KEYS}
    for k in ("spectrum", "niel", "degradation"):
        if names.get(k) and "SYNTHETIC" in Path(names[k]).name.upper():
            out[k] = "synthetic"
    return out


# ------------------------------------------------------------------------------------------------ uploads and checks
@dataclass
class Check:
    ok: bool
    message: str = ""
    preview: pd.DataFrame | None = None
    notes: list = field(default_factory=list)


def new_run_dir():
    root = runs_root()
    root.mkdir(parents=True, exist_ok=True)
    d = root / f"{datetime.datetime.now():%Y%m%d-%H%M%S}_{secrets.token_hex(3)}"
    d.mkdir()
    return d


def runs_root():
    return Path(os.environ.get("RADIATION_GUI_RUNS") or ROOT / "gui_runs")


def store_upload(run_dir, kind, name, data):
    """Keep the uploaded bytes unchanged under <run>/inputs/<kind>/<sha8>_<name>; returns the path."""
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", Path(name).name) or "upload"
    d = Path(run_dir) / "inputs" / kind
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{hashlib.sha256(data).hexdigest()[:8]}_{safe}"
    if not p.exists():
        p.write_bytes(data)
    return p


def _msg(name, path, e):
    """'<file>: <backend message>' without repeating the file name when the backend already starts with it."""
    m = _clean(e, path, name)
    return m if m.startswith(name) else f"{name}: {m}"


def _clean(msg, path, name):
    return str(msg).replace(str(path), name).replace(str(Path(path).as_posix()), name)


def check_spectrum_file(path, name, stype, energy_col, value_col, cfg):
    sp = {"file": str(path), "type": stype, "energy_col": int(energy_col), "value_col": int(value_col)}
    try:
        E, v = spectrum.parse_spenvis(path, sp["energy_col"], sp["value_col"])
        if len(E) < 2:
            return Check(False, f"{name}: fewer than 2 numeric rows in columns {energy_col} (energy) and {value_col} (value). Check the column numbers and that the file holds one numeric table.")
        edges = spectrum.make_grid(**{k: cfg["spectrum"][k] for k in ("energy_min_MeV", "energy_max_MeV", "bins_per_decade")})
        _, _, phi, total, _ = prepare_spectrum(sp, edges, cfg["spectrum"]["rebin_tolerance"])
    except (ValueError, OSError, IndexError) as e:
        hint = " Is the spectrum type (integral/differential) right?" if "must not increase" in str(e) else ""
        return Check(False, _msg(name, path, e) + hint)
    prev = pd.DataFrame({"energy (MeV)": E[:6], "integral fluence (cm⁻²)" if stype == "integral" else "differential fluence (cm⁻² MeV⁻¹)": v[:6]})
    notes = [f"{len(E)} rows, energy {E[0]:g} to {E[-1]:g} MeV."]
    kept = float((phi * np.diff(edges)).sum()) / total if total else float("nan")
    if not kept >= 0.999:
        notes.append(f"Warning: only {kept:.2%} of the fluence lies inside the configured energy grid ({edges[0]:g}-{edges[-1]:g} MeV); the rest is dropped.")
    return Check(True, "", prev, notes)


def check_niel_file(path, name, cfg):
    try:
        E, n = niel.load_niel(path)
    except (ValueError, OSError, KeyError, pd.errors.ParserError) as e:
        return Check(False, _msg(name, path, e))
    lo, hi = cfg["spectrum"]["energy_min_MeV"], cfg["spectrum"]["energy_max_MeV"]
    notes = [f"{len(E)} rows, energy {E[0]:g} to {E[-1]:g} MeV."]
    if E[0] > lo or E[-1] < hi:
        notes.append(f"Warning: the table does not cover the whole energy grid ({lo:g}-{hi:g} MeV); values are clamped at its ends.")
    return Check(True, "", pd.DataFrame({"energy_MeV": E[:6], "niel_MeV_cm2_g": n[:6]}), notes)


def check_degradation_file(path, name):
    try:
        t = degrade.load_degradation(path)
    except (ValueError, OSError, KeyError, pd.errors.ParserError) as e:
        return Check(False, _msg(name, path, e))
    return Check(True, "", t.head(6), [f"{len(t)} rows, Dd {t.Dd_MeV_g.iloc[0]:.3g} to {t.Dd_MeV_g.iloc[-1]:.3g} MeV/g."])


def check_config(cfg):
    """Validate an edited config; returns (config or None, error message)."""
    try:
        return config.validate(copy.deepcopy(cfg), "."), ""
    except (config.ConfigError, ValueError, KeyError, TypeError, StopIteration) as e:
        return None, str(e)


def _incident(cfg):
    sp = next(s for s in cfg["mission"]["spectra"] if s["particle"] == "proton")
    edges = spectrum.make_grid(**{k: cfg["spectrum"][k] for k in ("energy_min_MeV", "energy_max_MeV", "bins_per_decade")})
    _, _, phi, _, _ = prepare_spectrum(sp, edges, cfg["spectrum"]["rebin_tolerance"])
    return Spectrum("proton", edges, phi * cfg["transport"]["omni_to_planar_factor"]), _sha(sp["file"])


def _stack_thickness(meta, layer):
    try:
        for name, _, t, _ in transport._parse_stack(meta["stack"]):
            if name == layer:
                return t
    except (KeyError, ValueError):
        pass
    return None


def check_export(cfg, layer, thickness, shielded, dose, shielded_name=None, dose_name=None):
    """One MULASSIS row: {'status': missing|incomplete|accepted|rejected, 'message': ...}. Uses the importer's own checks (read_import); the only addition is a
    friendly message when the export's stack carries another thickness of the varied layer than this row."""
    if not shielded and not dose:
        return {"status": "missing", "message": "No export supplied for this thickness."}
    if not (shielded and dose):
        return {"status": "incomplete", "message": f"Supply both files: the {'dose-by-layer' if shielded else 'shielded-spectrum'} file is missing."}
    sn, dn = shielded_name or Path(shielded).name, dose_name or Path(dose).name
    try:
        for path, name in ((shielded, sn), (dose, dn)):
            t_file = _stack_thickness(transport._meta(path), layer)
            if t_file is not None and abs(t_file - thickness) > 1e-6 * thickness:
                return {"status": "rejected", "message": f"The uploaded export {name} is for {t_file:g} µm, but this row is for {thickness:g} µm."}
        c = copy.deepcopy(cfg)
        set_path(c, f"cell.layers.{layer}.thickness_um", float(thickness))
        spec_in, sha = _incident(c)
        transport.read_import(spec_in, shielded, dose, c["cell"]["layers"], c["cell"]["active_layer"], sha, c["transport"]["geometry"],
                              c["transport"]["omni_to_planar_factor"])
    except (ValueError, OSError, KeyError, pd.errors.ParserError) as e:
        msg = _clean(_clean(e, shielded, sn), dose, dn)
        return {"status": "rejected", "message": msg}
    return {"status": "accepted", "message": "Header, stack, scoring surface, spectrum hash and tables match this case."}


# ------------------------------------------------------------------------------------------------ transport-only comparison
def run_transport_only(cfg, layer, thicknesses, mulassis_dir, out_dir, progress=None):
    """Built-in shielded spectrum at the active-layer entrance for each thickness, plus the imported MULASSIS spectrum where a valid export exists.
    No NIEL, degradation or power is used and no thickness decision is made. Same file layout as a benchmark run (csda_t*/ and mulassis_t*/ with spectra_proton.csv)."""
    p = progress or (lambda f, m: None)
    root = Path(out_dir) / f"transport_only_{cfg['study']['name']}_{datetime.datetime.now():%Y%m%d-%H%M%S}"
    root.mkdir(parents=True, exist_ok=True)
    layers_active = cfg["cell"]["active_layer"]
    coverage = {"valid": [], "missing": [], "rejected": {}}
    for k, t in enumerate(thicknesses):
        p(k / len(thicknesses), f"transport, {t:g} µm")
        c = copy.deepcopy(cfg)
        set_path(c, f"cell.layers.{layer}.thickness_um", float(t))
        spec_in, sha = _incident(c)
        phi, _, lost = transport.csda(spec_in, c["cell"]["layers"], layers_active, c["transport"]["points_per_decade"])
        d = root / f"csda_t{t:g}"
        d.mkdir()
        pd.DataFrame({"energy_MeV": spec_in.energy_MeV, "phi_incident_planar": spec_in.phi, "phi_shielded_active": phi}).to_csv(d / "spectra_proton.csv", index=False)
        ex = Path(mulassis_dir) / f"t{t:g}" if mulassis_dir else None
        if ex is None or not ex.is_dir():
            coverage["missing"].append(t)
            continue
        try:
            phi_ml, _, _ = transport.read_import(spec_in, ex / "shielded_proton.csv", ex / "dose_by_layer.csv", c["cell"]["layers"], layers_active, sha,
                                                 c["transport"]["geometry"], c["transport"]["omni_to_planar_factor"])
        except (ValueError, OSError) as e:
            coverage["rejected"][f"{t:g}"] = str(e)
            continue
        m = root / f"mulassis_t{t:g}"
        m.mkdir()
        pd.DataFrame({"energy_MeV": spec_in.energy_MeV, "phi_incident_planar": spec_in.phi, "phi_shielded_active": phi_ml}).to_csv(m / "spectra_proton.csv", index=False)
        coverage["valid"].append(t)
    result = {"mode": "transport_only", "config": cfg["study"]["name"], "layer_varied": layer, "candidates_um": [float(t) for t in thicknesses],
              "coverage": coverage, "synthetic_inputs": synthetic_files(cfg), "warnings": {},
              "reason": "No NIEL table or cell degradation curve was provided: spectra are compared, but no power, margin or thickness decision is computed."}
    (root / "transport_only.json").write_text(json.dumps(result, indent=2, default=float), encoding="utf-8")
    p(1.0, "done")
    return root


# ------------------------------------------------------------------------------------------------ running
def fingerprint(spec):
    """Hash of everything that defines a run (what the user entered and which files), to tell whether the screen still matches a displayed run."""
    cfg = copy.deepcopy(spec["cfg"])
    cfg["run"] = None
    files = {}
    for k, ex in sorted((spec.get("exports") or {}).items()):
        files[str(k)] = [_sha(ex["shielded"]) if ex.get("shielded") else None, _sha(ex["dose"]) if ex.get("dose") else None]
    payload = {"cfg": cfg, "layer": spec["layer"], "ts": spec["thicknesses"], "req": spec["requirement"], "unit": spec["unit"], "area": spec.get("area_m2"),
               "illustrative": spec["illustrative"], "mode": spec["mode"], "exports": files, "conv": {k: v for k, v in (spec.get("conv") or {}).items() if k != "csv_name"},
               "transport_only": spec.get("transport_only", False),
               "files": {"spectrum": _sha(cfg["mission"]["spectra"][0]["file"]),
                         "niel": _sha(list(cfg["damage"]["niel_files"].values())[0]) if "damage" in cfg else None,
                         "degradation": _sha(cfg["damage"]["degradation_file"]) if "damage" in cfg else None}}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()[:16]


def run_analysis(spec, run_dir, progress=None):
    """Run the analysis for a spec (see app.py for how it is assembled) inside run_dir. Returns the folder with the backend's artifacts.
    Never reuses an existing results folder; the original uploads, the config that was run and the user's entries stay in run_dir."""
    run_dir = Path(run_dir)
    (run_dir / "results").mkdir(parents=True, exist_ok=True)
    cfg = spec["cfg"]
    (run_dir / "config.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    meta = {"gui_version": 1, "created": datetime.datetime.now().isoformat(timespec="seconds"), "status": "running", "preset": spec.get("preset"),
            "layer_varied": spec["layer"], "candidates_um": spec["thicknesses"], "requirement": spec["requirement"], "power_unit": spec["unit"],
            "area_m2": spec.get("area_m2"), "requirement_is_illustrative": spec["illustrative"], "analysis": spec["mode"], "transport_only": spec.get("transport_only", False),
            "labels": spec["labels"], "file_names": spec.get("names", {}), "spec_fingerprint": fingerprint(spec),
            "input_hashes": {"spectrum": _sha(cfg["mission"]["spectra"][0]["file"]), **({"niel": _sha(list(cfg["damage"]["niel_files"].values())[0]),
                                                                                     "degradation": _sha(cfg["damage"]["degradation_file"])} if "damage" in cfg else {})},
            "mulassis_rows": spec.get("mulassis_rows", []), "convergence": {k: v for k, v in (spec.get("conv") or {}).items()}}
    (run_dir / "gui_run.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")
    mdir = None
    if spec["mode"] == "mulassis":
        mdir = run_dir / "mulassis"
        for t, ex in (spec.get("exports") or {}).items():
            if ex.get("shielded") and ex.get("dose"):
                (mdir / f"t{float(t):g}").mkdir(parents=True, exist_ok=True)
                shutil.copy2(ex["shielded"], mdir / f"t{float(t):g}" / "shielded_proton.csv")
                shutil.copy2(ex["dose"], mdir / f"t{float(t):g}" / "dose_by_layer.csv")
    try:
        if spec.get("transport_only"):
            folder = run_transport_only(cfg, spec["layer"], spec["thicknesses"], mdir, run_dir / "results", progress)
        else:
            conv = spec.get("conv") or {}
            _, folder = benchmark.run_benchmark(
                cfg, spec["layer"], spec["thicknesses"], spec["requirement"], spec["illustrative"], convergence_csv=conv.get("csv"),
                make_convergence=not conv.get("csv"), conv_bpd=conv.get("bpd", benchmark.DEFAULT_CONV_BPD), conv_ppd=conv.get("ppd", benchmark.DEFAULT_CONV_PPD),
                stopping_scales=conv.get("scales", benchmark.DEFAULT_STOPPING_SCALES), mulassis_dir=mdir, out_dir=run_dir / "results", progress=progress)
    except Exception as e:      # keep the failure with the run, then let the app show it
        meta.update(status="failed", error=f"{type(e).__name__}: {e}")
        (run_dir / "gui_run.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")
        raise
    meta.update(status="finished", result_folder=str(folder.relative_to(run_dir)).replace("\\", "/"))
    (run_dir / "gui_run.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")
    (run_dir / "report.md").write_text(build_report(load_view(run_dir)), encoding="utf-8")
    return folder


# ------------------------------------------------------------------------------------------------ reading a run
@dataclass
class RunView:
    folder: Path
    run_dir: Path | None
    kind: str                    # 'saved benchmark' | 'GUI run'
    name: str
    result: dict
    table: pd.DataFrame | None
    gui: dict | None
    transport_only: bool

    @property
    def unit_label(self):
        u = (self.gui or {}).get("power_unit")
        return UNITS.get(u, "W") if u else "W"

    @property
    def unit_note(self):
        u = (self.gui or {}).get("power_unit")
        if u == "W/m2":
            return "power density, W per m² of cell"
        if u == "W":
            return "total power, W"
        return "as reported by the backend; whether this is total power or per-m² density is not recorded in this saved run"


def _timestamp_of(name):
    m = re.search(r"(\d{8}-\d{6})$", name)
    return m.group(1) if m else ""


def list_saved(roots=None):
    """Existing benchmark outputs: [{path, label, kind}], saved benchmarks newest first, then earlier GUI runs. Folders under a directory holding an INVALID* marker are left out."""
    roots = roots or [ROOT / "diagnostics", runs_root()]
    out, skipped = [], 0
    for r in roots:
        if not Path(r).is_dir():
            continue
        for js in [*Path(r).rglob("benchmark.json"), *Path(r).rglob("transport_only.json")]:
            f = js.parent
            if any(list(a.glob("INVALID*")) for a in f.parents if a == Path(r) or Path(r) in a.parents):
                skipped += 1
                continue
            gui = f.parents[1] if (f.parents[1] / "gui_run.json").exists() else None
            rel = f.relative_to(ROOT).as_posix() if ROOT in f.parents else str(f)
            out.append({"path": f, "kind": "GUI run" if gui else "saved benchmark", "label": f"{f.name}  ({rel})", "stamp": _timestamp_of(f.name)})
    out.sort(key=lambda d: d["stamp"], reverse=True)
    out.sort(key=lambda d: d["kind"] != "saved benchmark")      # existing benchmark outputs first, earlier GUI runs after them (stable)
    return out


def load_view(path):
    """path: a benchmark folder (benchmark.json), a transport-only folder, or a GUI run directory (gui_run.json)."""
    path = Path(path)
    run_dir, gui = None, None
    if (path / "gui_run.json").exists():
        run_dir, gui = path, json.loads((path / "gui_run.json").read_text(encoding="utf-8"))
        if gui.get("status") != "finished":
            raise ValueError(f"{path.name}: this GUI run did not finish ({gui.get('error', gui.get('status'))})")
        path = path / gui["result_folder"]
    elif path.parent.name == "results" and (path.parents[1] / "gui_run.json").exists():
        run_dir = path.parents[1]
        gui = json.loads((run_dir / "gui_run.json").read_text(encoding="utf-8"))
    if (path / "benchmark.json").exists():
        result = json.loads((path / "benchmark.json").read_text(encoding="utf-8"))
        table = pd.read_csv(path / "benchmark.csv")
        return RunView(path, run_dir, "GUI run" if run_dir else "saved benchmark", path.name, result, table, gui, False)
    if (path / "transport_only.json").exists():
        result = json.loads((path / "transport_only.json").read_text(encoding="utf-8"))
        return RunView(path, run_dir, "GUI run", path.name, result, None, gui, True)
    raise ValueError(f"{path}: no benchmark.json or transport_only.json: not a run folder")


def _num(x):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else float(x)


def headline(view):
    """What the top of the page says, from the artifacts only."""
    r = view.result
    if view.transport_only:
        return {"transport_only": True, "reason": r["reason"], "coverage": r["coverage"], "synthetic": r.get("synthetic_inputs", [])}
    m = r["methods"]
    synthetic = sorted(set(r.get("synthetic_inputs", [])) | {INPUT_TITLES[k] + " (labelled synthetic)" for k, v in ((view.gui or {}).get("labels") or {}).items() if v == "synthetic"
                                                           and k in ("cell_stack", "bol_power", "spectrum")} )
    return {"transport_only": False, "requirement": r["requirement_W"], "illustrative": r["requirement_is_illustrative"], "bol": r["bol_power_W"],
            "synthetic": synthetic, "csda": m["csda"], "mulassis": m["mulassis"], "verdict": r["agreement"]["verdict"], "reason": r["agreement"]["reason"]}


def candidate_table(view):
    """One row per candidate thickness with both methods side by side (values straight from benchmark.csv; missing stays missing)."""
    df = view.table.copy()
    req = view.result["requirement_W"]
    out = pd.DataFrame({"thickness (µm)": df.thickness_um})
    out["built-in power"] = df.csda_power_W
    out["built-in margin"] = df.csda_power_W - req
    out["built-in u"] = df.csda_u_numeric_W
    out["built-in status"] = df.csda_status
    out["built-in note"] = df.csda_reason.astype("object").fillna("")
    ml = "mulassis_power_W" in df
    out["MULASSIS power"] = df.mulassis_power_W if ml else np.nan
    out["MULASSIS margin"] = out["MULASSIS power"] - req
    if ml:
        u = [None if (pd.isna(a) or pd.isna(b)) else combine_u(a, b) for a, b in zip(df.mulassis_u_numeric_rebinning_W, df.mulassis_u_stat_dd_W)]
    else:
        u = [None] * len(df)
    out["MULASSIS u"] = pd.Series(u, dtype="float64")
    cov = (view.result["methods"]["mulassis"].get("coverage") or {})
    out["MULASSIS status"] = df.get("mulassis_status", pd.Series([None] * len(df))).astype("object").fillna("")
    notes = []
    for t, s, why in zip(df.thickness_um, out["MULASSIS status"], df.get("mulassis_reason", pd.Series([""] * len(df))).astype("object").fillna("")):
        key = f"{t:g}"
        if key in cov.get("rejected", {}):
            notes.append(f"rejected: {cov['rejected'][key]}")
        elif s == "":
            notes.append("no MULASSIS result" + ("" if view.result["methods"]["mulassis"]["available"] else f": {view.result['methods']['mulassis']['reason']}"))
        else:
            notes.append(why)
    out["MULASSIS note"] = notes
    out.loc[out["MULASSIS status"] == "", "MULASSIS status"] = "no result"
    return out


def mulassis_explanation(view):
    """Plain statement of what the MULASSIS coverage allows, built from the backend's own outcome (not recomputed)."""
    ml = view.result["methods"]["mulassis"]
    cov = ml.get("coverage") or {}
    if not ml["available"]:
        return f"MULASSIS was not evaluated: {ml['reason']}. No agreement verdict is possible."
    parts = [f"Accepted exports: {cov.get('valid', [])} µm. Missing: {cov.get('missing', [])} µm. Rejected: {list(cov.get('rejected', {}))} µm."]
    if ml["outcome"] == "selected":
        parts.append(f"The MULASSIS minimum is established at {ml['selected']:g} µm: {ml['reason']}.")
        if ml.get("ignored_unresolved_thicker"):
            parts.append(f"Thicker candidates without a result ({ml['ignored_unresolved_thicker']} µm) cannot change an established minimum.")
    else:
        parts.append(f"The overall minimum cannot be established from this coverage: {ml['reason']}.")
    return " ".join(parts)


def collect_warnings(view):
    out = []
    w = view.result.get("warnings")
    if w:
        for k, lines in w.items():
            out += [f"{k}: {x}" for x in lines]
    else:                              # saved runs made before warnings were stored in benchmark.json: read each run's summary.md
        for s in sorted(view.folder.glob("*_t*/summary.md")):
            txt = s.read_text(encoding="utf-8").split("## Warnings", 1)
            if len(txt) == 2:
                out += [f"{s.parent.name}: {ln[2:]}" for ln in txt[1].splitlines() if ln.startswith("- ")]
    return list(dict.fromkeys(out))


def resolved_config_path(view):
    if view.run_dir and (view.run_dir / "config.yaml").exists():
        return view.run_dir / "config.yaml"
    cands = sorted(view.folder.glob("csda_t*/resolved_config.yaml")) or sorted(view.folder.glob("*_t*/resolved_config.yaml"))
    return cands[0] if cands else None


def provenance(view):
    """Input provenance rows: label (as recorded in the GUI run; saved benchmarks only know the SYNTHETIC file-name rule), file, hash now."""
    labels = (view.gui or {}).get("labels") or {}
    names = (view.gui or {}).get("file_names") or {}
    cfgp = resolved_config_path(view)
    rows = []
    cfg = yaml.safe_load(cfgp.read_text(encoding="utf-8")) if cfgp else None
    files = {}
    if cfg:
        files["spectrum"] = cfg["mission"]["spectra"][0]["file"]
        if "damage" in cfg:
            files["niel"] = list(cfg["damage"]["niel_files"].values())[0]
            files["degradation"] = cfg["damage"]["degradation_file"]
    for k in INPUT_KEYS:
        f = files.get(k)
        label = labels.get(k) or ("synthetic" if f and "SYNTHETIC" in Path(f).name.upper() else "unspecified")
        rows.append({"input": INPUT_TITLES[k], "label": label, "file": names.get(k) or (Path(f).name if f else ""), "sha256 (16)": (_sha(f) if f and Path(f).exists() else ""),
                     "recorded hash": (view.gui or {}).get("input_hashes", {}).get(k, "")})
    return pd.DataFrame(rows)


def spectrum_thicknesses(view):
    return sorted(float(re.search(r"csda_t([\d.]+)$", d.name).group(1)) for d in view.folder.glob("csda_t*") if (d / "spectra_proton.csv").exists())


def spectrum_table(view, t):
    """Per-bin comparison at the active-layer entrance for thickness t, on the pipeline's common bins: columns energy_lo_MeV, energy_hi_MeV, energy_MeV,
    incident_/builtin_/mulassis_ diff_fluence_cm2_MeV and fluence_cm2 (NaN where a transport has no valid result)."""
    a = view.folder / f"csda_t{t:g}" / "spectra_proton.csv"
    if not a.exists():
        return None
    A = pd.read_csv(a)
    E = A.energy_MeV.to_numpy()
    r = E[1] / E[0]
    edges = E[0] / r ** 0.5 * r ** np.arange(len(E) + 1)
    w = np.diff(edges)
    out = pd.DataFrame({"energy_lo_MeV": edges[:-1], "energy_hi_MeV": edges[1:], "energy_MeV": E, "incident_diff_fluence_cm2_MeV": A.phi_incident_planar,
                        "builtin_diff_fluence_cm2_MeV": A.phi_shielded_active})
    b = view.folder / f"mulassis_t{t:g}" / "spectra_proton.csv"
    out["mulassis_diff_fluence_cm2_MeV"] = pd.read_csv(b).phi_shielded_active.to_numpy() if b.exists() else np.nan
    for k in ("incident", "builtin", "mulassis"):
        out[f"{k}_fluence_cm2"] = out[f"{k}_diff_fluence_cm2_MeV"] * w
    with np.errstate(divide="ignore", invalid="ignore"):
        out["mulassis_over_builtin"] = np.where(out.builtin_fluence_cm2 > 0, out.mulassis_fluence_cm2 / out.builtin_fluence_cm2, np.nan)
    return out


# ------------------------------------------------------------------------------------------------ figures
def power_figure(view):
    df, r = view.table, view.result
    unit = view.unit_label
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    t = df.thickness_um.to_numpy()
    ax.axhline(r["requirement_W"], color="crimson", ls="--", lw=1.4,
               label=f"requirement {r['requirement_W']:g} {unit}" + (" (illustrative)" if r["requirement_is_illustrative"] else ""))
    lo, hi = df.csda_scenario_min_W.to_numpy(), df.csda_scenario_max_W.to_numpy()
    ax.fill_between(t, lo, hi, color="tab:blue", alpha=0.12, label="built-in: low-energy scenarios (min-max)")
    u = df.csda_u_numeric_W.to_numpy()
    ax.errorbar(t, df.csda_power_W, yerr=np.where(np.isnan(u), 0, u), fmt="o-", color="tab:blue", capsize=3, label="built-in model (± numerical variation)")
    if "mulassis_power_W" in df:
        have = df.mulassis_power_W.notna().to_numpy()
        um = np.sqrt(df.mulassis_u_numeric_rebinning_W.fillna(0) ** 2 + df.mulassis_u_stat_dd_W.fillna(0) ** 2).to_numpy()
        unknown = df.mulassis_u_stat_dd_W.isna().to_numpy() & have
        ax.errorbar(t[have], df.mulassis_power_W[have], yerr=um[have], fmt="D", color="tab:green", capsize=3, label="MULASSIS import (± numerical ⊕ statistical)")
        if unknown.any():
            ax.plot(t[unknown], df.mulassis_power_W[unknown], "D", mfc="none", mec="black", ms=10, label="MULASSIS statistical uncertainty unknown")
    y0 = ax.get_ylim()[0]
    miss = ~df.get("mulassis_power_W", pd.Series([np.nan] * len(df))).notna().to_numpy()
    if miss.any():
        ax.plot(t[miss], [y0] * int(miss.sum()), "x", color="gray", ms=9, clip_on=False, label="no MULASSIS result for this thickness")
    ax.set_xscale("log")
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_xticks(t)
    ax.set_xticklabels([f"{x:g}" for x in t])
    ax.set_xlabel("Coverglass thickness (µm)")
    ax.set_ylabel(f"End-of-life power ({unit})")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7.5, loc="upper left")
    fig.tight_layout()
    return fig


def spectrum_figure(tab, t, unit_energy="MeV"):
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(7.5, 5.6), sharex=True, gridspec_kw={"height_ratios": [3, 1.2]})
    lo, hi = tab.energy_lo_MeV.to_numpy(), tab.energy_hi_MeV.to_numpy()
    edges = np.append(lo, hi[-1])
    for col, lab, c, ls in (("incident_diff_fluence_cm2_MeV", "incident (planar-scaled)", "gray", ":"), ("builtin_diff_fluence_cm2_MeV", "built-in model at active-layer entrance", "tab:blue", "-"),
                            ("mulassis_diff_fluence_cm2_MeV", "MULASSIS import at active-layer entrance", "tab:green", "-")):
        v = tab[col].to_numpy()
        if np.isfinite(v).any() and (v > 0).any():
            ax.stairs(np.where(v > 0, v, np.nan), edges, color=c, ls=ls, lw=1.5, label=lab)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_ylabel("Differential fluence (cm⁻² MeV⁻¹), mission total")
    ax.set_title(f"Proton spectrum entering the active layer, {t:g} µm coverglass (common bins)", fontsize=9)
    ax.legend(fontsize=7.5)
    ax.grid(alpha=0.3, which="both")
    r = tab.mulassis_over_builtin.to_numpy()
    if np.isfinite(r).any():
        ax2.step(np.sqrt(lo * hi), r, where="mid", color="tab:green")
        ax2.axhline(1, color="k", lw=0.7)
        ax2.set_ylabel("MULASSIS / built-in\n(fluence per bin)")
        ax2.set_yscale("log")
    else:
        ax2.text(0.5, 0.5, "no valid MULASSIS spectrum for this thickness", ha="center", va="center", transform=ax2.transAxes, fontsize=9, color="gray")
        ax2.set_yticks([])
    ax2.set_xlabel(f"Proton energy ({unit_energy})")
    ax2.grid(alpha=0.3, which="both")
    fig.tight_layout()
    return fig


# ------------------------------------------------------------------------------------------------ report
def build_report(view, spectrum_t=None):
    h = headline(view)
    L = [f"# Coverglass benchmark report: {view.name}", "", f"- Source: **{view.kind}** (`{view.folder}`)"]
    if view.gui:
        L += [f"- GUI run created {view.gui.get('created')}; analysis: {view.gui.get('analysis')}; preset: {view.gui.get('preset')}",
              f"- Power unit: {view.unit_label} ({view.unit_note})" + (f"; area {view.gui['area_m2']:g} m²" if view.gui.get("area_m2") else "")]
    else:
        L += [f"- Power unit: {view.unit_label} ({view.unit_note})"]
    if h["transport_only"]:
        L += ["", "## Result", "", f"**No coverglass decision.** {h['reason']}", "", f"MULASSIS coverage: {h['coverage']}"]
    else:
        L += ["", "## Answer", ""]
        if h["synthetic"]:
            L += [f"**Depends on SYNTHETIC inputs: {', '.join(h['synthetic'])}.** The numbers are not physical results for this cell.", ""]
        L += [f"- Requirement: {h['requirement']:g} {view.unit_label}" + (" — ILLUSTRATIVE, not a documented project requirement" if h["illustrative"] else "") + f"; BOL {h['bol']:g} {view.unit_label}",
              f"- Built-in model: {h['csda']['outcome']}" + (f", minimum tested thickness {h['csda']['selected']:g} µm" if h["csda"].get("selected") else "") + f" — {h['csda']['reason']}",
              f"- MULASSIS: " + (f"{h['mulassis']['outcome']}" + (f", minimum {h['mulassis']['selected']:g} µm" if h["mulassis"].get("selected") else "") + f" — {h['mulassis']['reason']}"
                              if h["mulassis"]["available"] else f"not evaluated — {h['mulassis']['reason']}"),
              f"- **Agreement verdict: {h['verdict']}** — {h['reason']}", "", mulassis_explanation(view), "", "## Candidates", "",
              _md(candidate_table(view))]
    L += ["", "## Input provenance", "", _md(provenance(view))]
    w = collect_warnings(view)
    L += ["", "## Warnings", ""] + ([f"- {x}" for x in w] or ["none recorded"])
    if spectrum_t is not None:
        tab = spectrum_table(view, spectrum_t)
        if tab is not None:
            L += ["", f"## Spectrum at the active-layer entrance, {spectrum_t:g} µm", "",
                  f"Built-in total {tab.builtin_fluence_cm2.sum():.4e} cm⁻²" + (f"; MULASSIS total {tab.mulassis_fluence_cm2.sum():.4e} cm⁻²" if tab.mulassis_fluence_cm2.notna().any() else "; no valid MULASSIS spectrum")]
    return "\n".join(L) + "\n"


def _md(df):
    """Small GitHub-style markdown table (no optional dependency)."""
    def cell(x):
        return "" if x is None or (isinstance(x, float) and np.isnan(x)) else (f"{x:.5g}" if isinstance(x, (float, np.floating)) else str(x).replace("|", "/"))
    rows = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    rows += ["| " + " | ".join(cell(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(rows)
