"""Per-thickness numerical-variation sweep (output grid x incident sampling), and its use by the benchmark.

    python -m src.convergence paper_stack.yaml --layer coverglass --thicknesses 5,25,50,100,200 \\
        --bpd 20,30,40,80 --ppd 6400,9000,12800 --out convergence.csv

Every row carries `case_fingerprint`: a hash of everything that defines the physical case EXCEPT the varied layer's thickness and the
numerical settings (layers and their materials/densities, spectrum, NIEL and degradation file CONTENTS, BOL power, geometry, PSTAR tables).
`numeric_variation` refuses rows whose fingerprint differs from the configuration being evaluated, and refuses a saved sweep whose nominal
row no longer reproduces the freshly computed nominal power (stale code or data). It returns None, with a reason, rather than a number
whenever it cannot vouch for the data: the decision then treats that candidate as unresolved.
This is NUMERICAL variation only; Monte Carlo statistics and low-energy model sensitivity are separate things (see decision.py)."""
import argparse
import copy
import hashlib
import json
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from . import config, materials


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def fingerprint(cfg, layer):
    c = copy.deepcopy(cfg)
    for L in c["cell"]["layers"]:
        if L["name"] == layer:
            L["thickness_um"] = None
    c["spectrum"].pop("bins_per_decade", None)
    c["transport"].pop("points_per_decade", None)
    c["transport"].pop("import", None)
    c["transport"]["mode"] = "csda"
    c["run"] = None
    files = {"spectra": [_sha(s["file"]) for s in c["mission"]["spectra"]],
             "niel": {k: _sha(v) for k, v in c["damage"]["niel_files"].items()},
             "degradation": _sha(c["damage"]["degradation_file"]),
             "stopping_tables": {m: _sha(materials._TABULATED[m]) for m in sorted({L["material"] for L in c["cell"]["layers"]}) if m in materials._TABULATED}}
    for s in c["mission"]["spectra"]:
        s["file"] = None
    for item in c["cell"]["layers"]:
        if item.get("stopping_file"):
            item["stopping_file"] = _sha(item["stopping_file"])
    c["damage"]["niel_files"] = None
    c["damage"]["degradation_file"] = None
    return hashlib.sha256(json.dumps({"cfg": c, "files": files}, sort_keys=True, default=str).encode()).hexdigest()[:16]


def run_sweep(cfg, layer, thicknesses, bpds, ppds, out_csv=None):
    from .run_pipeline import run, set_path
    fp, rows = fingerprint(cfg, layer), []
    with tempfile.TemporaryDirectory() as tmp:
        for t in thicknesses:
            for bpd in bpds:
                for ppd in ppds:
                    c = copy.deepcopy(cfg)
                    set_path(c, f"cell.layers.{layer}.thickness_um", float(t))
                    c["spectrum"]["bins_per_decade"], c["transport"]["points_per_decade"] = int(bpd), int(ppd)
                    r = run(c, Path(tmp) / f"t{t}_b{bpd}_p{ppd}")
                    rows.append({"study": cfg["study"]["name"], "layer": layer, "thickness_um": float(t), "bins_per_decade": int(bpd),
                                 "points_per_decade": int(ppd), "dd_MeV_g": r["dd_MeV_g"], "power_W": r["eol_power_W"],
                                 "tid_active_Gy": r["tid_active_Gy"], "case_fingerprint": fp})
    df = pd.DataFrame(rows)
    if out_csv:
        Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out_csv, index=False)
    return df


def numeric_variation(df, cfg, layer, thickness, fresh_nominal_power_W, tol_W=1e-6):
    """(u_numeric_W, reason). u is the largest |power - nominal power| over the saved grid x sampling sweep for this thickness;
    None (with the reason) if the rows cannot be vouched for."""
    need = {"thickness_um", "bins_per_decade", "points_per_decade", "power_W", "case_fingerprint", "layer"}
    if not need <= set(df.columns):
        return None, f"convergence file lacks columns {sorted(need - set(df.columns))}"
    fp = fingerprint(cfg, layer)
    rows = df[(df.layer == layer) & np.isclose(df.thickness_um, float(thickness), rtol=0, atol=1e-9)]
    if rows.empty:
        return None, f"no convergence rows for layer {layer!r} at {thickness:g} um"
    if (rows.case_fingerprint != fp).any():
        return None, f"convergence rows were computed for a different case (fingerprint {sorted(set(rows.case_fingerprint))} != {fp}): config, data files or stopping tables changed"
    if rows.bins_per_decade.nunique() < 2 or rows.points_per_decade.nunique() < 2:
        return None, "convergence sweep does not vary both bins_per_decade and points_per_decade"
    nom = rows[(rows.bins_per_decade == cfg["spectrum"]["bins_per_decade"]) & (rows.points_per_decade == cfg["transport"]["points_per_decade"])]
    if nom.empty:
        return None, "convergence sweep has no row at the configured nominal (bins_per_decade, points_per_decade)"
    saved = float(nom.power_W.iloc[0])
    if abs(saved - fresh_nominal_power_W) > tol_W:
        return None, f"STALE convergence data: saved nominal power {saved:.6f} W differs from the freshly computed {fresh_nominal_power_W:.6f} W"
    return float(np.abs(rows.power_W - saved).max()), ""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("--layer", required=True)
    ap.add_argument("--thicknesses", required=True)
    ap.add_argument("--bpd", default="20,30,40,80")
    ap.add_argument("--ppd", default="6400,9000,12800")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    cfg = config.load(a.config)
    ints = lambda s: [int(x) for x in s.split(",")]  # noqa: E731
    df = run_sweep(cfg, a.layer, [float(x) for x in a.thicknesses.split(",")], ints(a.bpd), ints(a.ppd), a.out)
    print(f"{len(df)} runs -> {a.out}")


if __name__ == "__main__":
    main()
