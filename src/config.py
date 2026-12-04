"""Load and validate the single study configuration. Fails early with a clear message."""
from pathlib import Path

import yaml

from .materials import FORMULAS, check_stopping_table


class ConfigError(ValueError):
    pass


def _need(cond, msg):
    if not cond:
        raise ConfigError(msg)


def _num(d, key, where, positive=True):
    v = d.get(key)
    _need(isinstance(v, (int, float)) and not isinstance(v, bool), f"{where}.{key} must be a number, got {v!r}")
    _need(v > 0 or not positive, f"{where}.{key} must be positive, got {v}")
    return v


def _file(p, base, where):
    path = (Path(base) / str(p)).resolve()
    _need(path.is_file(), f"{where}: file not found: {path}")
    return str(path)


def validate(cfg, base=".", require_damage=True):
    """Returns the config with defaults resolved and file paths made absolute. require_damage=False skips the damage and array sections: used only
    by the GUI's transport-only comparison, which has no NIEL table or degradation curve and then makes no power decision."""
    _need(isinstance(cfg, dict), "config must be a mapping")
    for sec in ("study", "mission", "cell", "spectrum", "transport", "run") + (("damage", "array") if require_damage else ()):
        _need(isinstance(cfg.get(sec), dict), f"missing section: {sec}")
    _need(cfg["study"].get("name"), "study.name is required")
    _num(cfg["mission"], "duration_years", "mission")

    spectra = cfg["mission"].get("spectra")
    _need(isinstance(spectra, list) and spectra, "mission.spectra must be a non-empty list")
    for i, s in enumerate(spectra):
        w = f"mission.spectra[{i}]"
        _need(s.get("particle") in ("proton", "electron"), f"{w}.particle must be proton or electron")
        _need(s.get("type") in ("differential", "integral"),
              f"{w}.type must be 'differential' or 'integral' (ambiguous spectra are refused)")
        s["file"] = _file(s.get("file"), base, w)

    layers = cfg["cell"].get("layers")
    _need(isinstance(layers, list) and layers, "cell.layers must be a non-empty list")
    names = [L.get("name") for L in layers]
    _need(all(names) and len(set(names)) == len(names), "layer names must be present and unique")
    for L in layers:
        w = f"layer '{L['name']}'"
        _num(L, "thickness_um", w)
        _num(L, "density_g_cm3", w)
        if L.get("stopping_file"):
            _need(isinstance(L.get("material"), str) and L["material"].strip(), f"{w}: material name required")
            L["stopping_file"] = _file(L["stopping_file"], base, w)
        else:
            _need(L.get("material") in FORMULAS, f"{w}: unknown material {L.get('material')!r}; supply a stopping table")
    _need(cfg["cell"].get("active_layer") in names, "cell.active_layer must name a layer")

    sp = cfg["spectrum"]
    _num(sp, "energy_min_MeV", "spectrum")
    _num(sp, "energy_max_MeV", "spectrum")
    _need(sp["energy_max_MeV"] > sp["energy_min_MeV"], "spectrum.energy_max_MeV must exceed energy_min_MeV")
    for layer in layers:
        if layer.get("stopping_file"):
            check_stopping_table(Path(layer["stopping_file"]), sp["energy_min_MeV"], sp["energy_max_MeV"])
    _need(isinstance(sp.get("bins_per_decade"), int) and sp["bins_per_decade"] > 0,
          "spectrum.bins_per_decade must be a positive integer")
    sp.setdefault("rebin_tolerance", 0.01)

    t = cfg["transport"]
    t.setdefault("mode", "csda")
    _need(t["mode"] in ("csda", "import"), "transport.mode must be 'csda' or 'import'")
    t.setdefault("geometry", "normal_planar")  # incidence convention of the transport (built-in model: normal incidence)
    t.setdefault("points_per_decade", 6400)  # incident-energy sampling in 'csda', independent of the output grid
    _need(isinstance(t["points_per_decade"], int) and t["points_per_decade"] > 0,
          "transport.points_per_decade must be a positive integer")
    f = _num(t, "omni_to_planar_factor", "transport")
    _need(f <= 1, "transport.omni_to_planar_factor must be in (0, 1]")
    particles = {s["particle"] for s in spectra}
    if t["mode"] == "csda":
        _need(particles == {"proton"}, "transport.mode 'csda' supports protons only; use 'import' for electrons")
    else:
        imp = t.get("import") or {}
        files = imp.get("shielded_spectra") or {}
        _need(set(files) >= particles, f"transport.import.shielded_spectra needs an entry per particle: {sorted(particles)}")
        for p in particles:
            files[p] = _file(files[p], base, f"transport.import.shielded_spectra.{p}")
        imp["dose_by_layer"] = _file(imp.get("dose_by_layer"), base, "transport.import.dose_by_layer")
        t["import"] = imp

    if require_damage:
        d = cfg["damage"]
        nf = d.get("niel_files") or {}
        _need(set(nf) >= particles, f"damage.niel_files needs an entry per particle: {sorted(particles)}")
        for p in particles:
            nf[p] = _file(nf[p], base, f"damage.niel_files.{p}")
        d["niel_files"] = nf
        d["degradation_file"] = _file(d.get("degradation_file"), base, "damage.degradation_file")
        if "ref_electron_niel_MeV_cm2_g" in d:
            _num(d, "ref_electron_niel_MeV_cm2_g", "damage")

        _num(cfg["array"], "bol_power_W", "array")
    cfg["run"]["output_dir"] = str((Path(base) / cfg["run"].get("output_dir", "results")).resolve())
    return cfg


def load(path):
    path = Path(path)
    with open(path, encoding="utf-8") as f:
        return validate(yaml.safe_load(f), path.parent)
