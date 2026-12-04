"""Model registry and runner of benchmark_v8. Every model is the UNCHANGED src/transport.csda seven-layer transport with a different set of per-layer stopping tables (config key `stopping_file`);
the baseline is the repository's paper_stack.yaml, untouched. Nothing here reads MULASSIS results."""
import copy
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
V8 = HERE.parent
ROOT = V8.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
from src import config, damage, materials, transport  # noqa: E402
from src import ddd_compare as dc  # noqa: E402

MT = HERE / "tables"
CFG = V8 / "configs"
THICK = [5, 25, 50, 100]
PEROV = "ThMA2MA2Pb3I10"


def T(layer, var):
    return str(MT / f"stopping_{layer}_{var}.csv")


# model name -> {layer name: stopping table}
MODELS = {
    "baseline": {},                                                                                      # original CSDA: Bethe fallback in perovskite, MoS2, FTO
    "alt_bragg_pstar": {n: T(n, "proxy") for n in ("perovskite", "MoS2", "FTO")},                       # the experimental model (Xe for I, mean(Si, Ar) for S)
    "alt_low": {n: T(n, "proxy_low") for n in ("perovskite", "MoS2", "FTO")},                           # stopping power x (1 - r(E))
    "alt_high": {n: T(n, "proxy_high") for n in ("perovskite", "MoS2", "FTO")},                         # stopping power x (1 + r(E))
    "alt_icru49_IS": {n: T(n, "icru49_IS") for n in ("perovskite", "MoS2", "FTO")},                     # ICRU49 fits instead of the I and S proxies
    "alt_icru49_all": {n: T(n, "icru49_all") for n in ("perovskite", "MoS2", "FTO")},                   # elemental ICRU49 additivity below 2 MeV (Geant4-like) in the three layers
    # exploratory hypothesis (not the alternative model): MULASSIS materials are user-defined, so Geant4 10.1.3 may use elemental ICRU49 + Bragg additivity in EVERY layer
    "hyp_g4_elemental_all": {"coverglass": T("SiO2", "icru49_all"), "Au": T("Au", "icru49_all"), "graphene": T("graphene", "icru49_all"), "perovskite": T("perovskite", "icru49_all"),
                             "MoS2": T("MoS2", "icru49_all"), "FTO": T("FTO", "icru49_all"), "substrate_glass": T("SiO2", "icru49_all")},
    # single-layer what-ifs for the Au investigation (baseline everywhere else)
    "au_icru49_only": {"Au": T("Au", "icru49_all")},
    "sio2_icru49_only": {"coverglass": T("SiO2", "icru49_all"), "substrate_glass": T("SiO2", "icru49_all")},
}


def load_cfg(path=None):
    p = Path(path) if path else ROOT / "paper_stack.yaml"
    return config.validate(yaml.safe_load(p.read_text(encoding="utf-8")), p.parent, require_damage=False)


def run(model, t, cfg=None, ppd=51200, active=None):
    """End-to-end CSDA through all seven layers for coverglass thickness t. Returns dict with the per-bin entrance fluence of the active layer (default perovskite = boundary 4),
    per-layer total and electronic dose (Gy) and the cut-off energy."""
    c = copy.deepcopy(cfg if cfg is not None else load_cfg())
    c["cell"]["layers"][0]["thickness_um"] = float(t)
    for L in c["cell"]["layers"]:
        if L["name"] in MODELS[model]:
            L["stopping_file"] = MODELS[model][L["name"]]
    act = active or c["cell"]["active_layer"]
    inc, _, _ = dc.incident_spectrum(c)
    phi, rows, _ = transport.csda(inc, c["cell"]["layers"], act, ppd)
    w = np.diff(inc.edges_MeV)
    return dict(edges=inc.edges_MeV, centres=np.sqrt(inc.edges_MeV[:-1] * inc.edges_MeV[1:]), fluence_bin=phi * w, incident_bin=inc.phi * w,
                layers=[r["layer"] for r in rows], dose=np.array([r["dose_Gy"] for r in rows]), dose_el=np.array([r["dose_electronic_Gy"] for r in rows]),
                cutoff=transport.cutoff_MeV(inc, c["cell"]["layers"], act))


def write_configs():
    """Separate configuration files for the two models (paths adjusted to this folder; physics identical to paper_stack.yaml except the stopping_file keys)."""
    base = yaml.safe_load((ROOT / "paper_stack.yaml").read_text(encoding="utf-8"))
    fix = lambda p: str((Path("..") / ".." / ".." / p).as_posix())   # noqa: E731  diagnostics/benchmark_v8/configs -> repo root
    for s in base["mission"]["spectra"]:
        s["file"] = fix(s["file"])
    base["damage"]["niel_files"]["proton"] = fix(base["damage"]["niel_files"]["proton"])
    base["damage"]["degradation_file"] = fix(base["damage"]["degradation_file"])
    base["run"]["output_dir"] = "../runs"
    b0 = copy.deepcopy(base)
    b0["study"] = {"name": "benchmark_v8_baseline_original", "description": "functional copy of paper_stack.yaml with paths adjusted to this folder; identical physics (the original CSDA)"}
    alt = copy.deepcopy(base)
    alt["study"] = {"name": "benchmark_v8_alt_bragg_pstar", "description": "EXPERIMENTAL: Bragg-additive PSTAR-based stopping power (Xe for I, mean(Si,Ar) for S) in the perovskite, MoS2 and FTO layers; everything else as the baseline"}
    for L in alt["cell"]["layers"]:
        if L["name"] in MODELS["alt_bragg_pstar"]:
            L["stopping_file"] = "../model/tables/" + Path(MODELS["alt_bragg_pstar"][L["name"]]).name
    CFG.mkdir(exist_ok=True)
    hdr = "# benchmark_v8: generated by model/run_model.write_configs(); do not edit by hand. The repository's paper_stack.yaml is untouched.\n"
    (CFG / "baseline_original.yaml").write_text(hdr + yaml.safe_dump(b0, sort_keys=False), encoding="utf-8")
    (CFG / "alt_bragg_pstar.yaml").write_text(hdr + yaml.safe_dump(alt, sort_keys=False), encoding="utf-8")
