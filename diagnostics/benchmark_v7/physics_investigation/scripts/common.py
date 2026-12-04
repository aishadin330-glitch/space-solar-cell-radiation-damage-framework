"""Shared helpers of the physics investigation (phase 2). READ-ONLY with respect to the benchmark: the baseline CSDA model (src/), the v7 tables and the native
files are only read; every output goes to diagnostics/benchmark_v7/physics_investigation/. No MULASSIS simulation is run, nothing is calibrated to force agreement."""
import copy
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
PI = HERE.parent
ROOT = PI.parents[2]
VR = ROOT / "diagnostics" / "benchmark_v7" / "validation_results"
sys.path.insert(0, str(ROOT))
from src import config, damage, materials, transport  # noqa: E402
from src import ddd_compare as dc  # noqa: E402
from src import niel as niel_mod  # noqa: E402

TAB, FIG, REF = PI / "tables", PI / "figures", PI / "references"
for _d in (TAB, FIG, REF):
    _d.mkdir(parents=True, exist_ok=True)
THICK = [5, 25, 50, 100]
CONFIG_MATCHED = [5, 25, 50]                      # dose runs with matching production cuts (100 um dose run: 10 nm cuts, INCOMPATIBLE)
NIEL_DIR = ROOT / "diagnostics" / "srniel"
MC_DOSE = {5: 100.0819, 25: 37.85787, 50: 24.59494, 100: 12.825}          # Gy, perovskite layer; read back from tables/perovskite_dose_vs_thickness.csv by load_mc_dose()
PEROV = "ThMA2MA2Pb3I10"


def load_cfg():
    p = ROOT / "paper_stack.yaml"
    return config.validate(yaml.safe_load(p.read_text(encoding="utf-8")), p.parent, require_damage=False)


def load_mc_dose():
    d = pd.read_csv(VR / "tables" / "perovskite_dose_vs_thickness.csv")
    return d.set_index("thickness_um")[["dose_Gy", "error_Gy", "classification"]]


def load_spectra():
    """{t: DataFrame of per-bin spectra: CSDA and MULASSIS forward planar (0-90 deg) at boundary 4, particles/cm2 per bin}"""
    return {t: pd.read_csv(VR / "processed_data" / f"spectrum_{t}um_csda_vs_mulassis_per_bin.csv") for t in THICK}


def perovskite_layer(cfg):
    L = next(x for x in cfg["cell"]["layers"] if x["name"] == cfg["cell"]["active_layer"])
    return L, L["density_g_cm3"] * L["thickness_um"] * 1e-4          # layer dict, areal density g/cm2


def csda_run(cfg, t, layer_overrides=None, ppd=6400):
    """Unmodified baseline transport.csda for coverglass thickness t (um); `layer_overrides` {layer name: dict} only for what-if tests on a COPY of the config."""
    c = copy.deepcopy(cfg)
    c["cell"]["layers"][0]["thickness_um"] = float(t)
    for L in c["cell"]["layers"]:
        L.update((layer_overrides or {}).get(L["name"], {}))
    inc, _, _ = dc.incident_spectrum(c)
    phi, rows, lost = transport.csda(inc, c["cell"]["layers"], c["cell"]["active_layer"], ppd)
    w = np.diff(inc.edges_MeV)
    return dict(edges=inc.edges_MeV, centres=np.sqrt(inc.edges_MeV[:-1] * inc.edges_MeV[1:]), fluence_bin=phi * w, rows=rows, incident_bin=inc.phi * w)


def layer_dose_from_bins(f_bin, edges, model, areal, nsub=64):
    """(total, electronic) layer dose in Gy of a per-bin entrance fluence under the CSDA layer model `model` (flat fluence inside a bin split into nsub log sub-bins at their geometric centres)."""
    Es, Ns = [], []
    for lo, hi, f in zip(edges[:-1], edges[1:], f_bin):
        if f > 0:
            e = np.geomspace(lo, hi, nsub + 1)
            Es.append(np.sqrt(e[:-1] * e[1:]))
            Ns.append(np.full(nsub, f / nsub))
    E, N = np.concatenate(Es), np.concatenate(Ns)
    out = materials.slab_exit(E, model, areal)
    return damage.tid_gy(N, E - out, areal), damage.tid_gy(N, materials.electronic_loss(E, out, model), areal)


def savefig(fig, name):
    for ext, kw in (("png", dict(dpi=300)), ("pdf", {}), ("svg", {})):
        fig.savefig(FIG / f"{name}.{ext}", bbox_inches="tight", **kw)


def md_table(df, floatfmt=".4g"):
    cols = list(df.columns)
    f = lambda v: format(v, floatfmt) if isinstance(v, (float, np.floating)) else str(v)   # noqa: E731
    return "\n".join(["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)] + ["| " + " | ".join(f(v) for v in r) + " |" for r in df.itertuples(index=False)])
