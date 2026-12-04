"""Stage B helpers: strict MULASSIS MLO/MLR/macro parsing, hashing, the run registry and the frozen conventions of the locked protocol.
Nothing here touches the frozen models, predictions or criteria."""
import hashlib
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

B = Path(__file__).resolve().parent.parent
ROOT = B.parents[1]
D = ROOT / "diagnostics"
NE = B / "native_exports"
REPEAT_MODE = os.environ.get("B_REPEAT") == "1"   # attempt-2 analysis of T010_PLANAR: same code, outputs in repeat_analysis/, nothing of the attempt-1 outputs is overwritten
_O = B / "repeat_analysis" if REPEAT_MODE else B
TAB, FIG, REP, LOG = _O / "tables", _O / "figures", _O / "reports", _O / "logs"
for _d in (TAB, FIG, REP, LOG):
    _d.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(D / "benchmark_v7" / "validation_results" / "scripts"))
sys.path.insert(0, str(D / "benchmark_v8" / "model"))
import mulassis_native as mn  # noqa: E402

RAD_TO_GY = 0.01
LAYERS = ["coverglass", "Au", "graphene", "perovskite", "MoS2", "FTO", "substrate_glass"]
RUNS = {
    "T010_PLANAR": dict(case="T010", t=10.0, kind="planar", mlo=NE / "t010" / "t010_planar_mlo.txt.txt", mlr=NE / "t010" / "t010_planar_mlr.txt.txt", macro=NE / "t010" / "t010_planar_macro.txt", stamp="Fri Dec  4 08:16:39 2026", runtime=70.530),
    "T010_DOSE": dict(case="T010", t=10.0, kind="dose", mlo=NE / "t010" / "t010_dose_mlo.txt", mlr=NE / "t010" / "t010_dose_mlr.txt", macro=NE / "t010" / "t010_dose_macro.txt", stamp="Fri Dec  4 08:26:57 2026", runtime=46.770),
    "T075_PLANAR": dict(case="T075", t=75.0, kind="planar", mlo=NE / "t075" / "t075_planar_mlo.txt", mlr=NE / "t075" / "t075_planar_mlr.txt", macro=NE / "t075" / "t075_planar_macro.txt", stamp="Fri Dec  4 11:30:03 2026", runtime=25.730),
    "T075_DOSE": dict(case="T075", t=75.0, kind="dose", mlo=NE / "t075" / "t075_dose_mlo.txt", mlr=NE / "t075" / "t075_dose_mlr.txt", macro=NE / "t075" / "t075_dose_macro.txt", stamp="Fri Dec  4 11:31:46 2026", runtime=22.940),
}
if REPEAT_MODE:
    RUNS["T010_PLANAR"].update(mlo=NE / "t010_repeat" / "t010_planar_r2_mlo.txt.txt", mlr=NE / "t010_repeat" / "t010_planar_r2_mlr.txt.txt", macro=NE / "t010_repeat" / "t010_planar_r2_macro.txt.txt")


def load_cls():
    """run classification with the lock guard; in repeat mode the T010_PLANAR row is replaced by the locked T010_PLANAR_R2 row"""
    led = pd.read_csv(B / "preregistration" / "PREREGISTRATION_LEDGER.csv")
    base = pd.read_csv(B / "tables" / "SIMULATION_CLASSIFICATION.csv")
    assert hashlib.sha256((B / "tables" / "SIMULATION_CLASSIFICATION.csv").read_bytes()).hexdigest() == led[led.event.str.contains("stage B run classification locked")].iloc[0].sha256, "the run classification changed after it was locked"
    if REPEAT_MODE:
        rp = B / "tables" / "REPEAT_SIMULATION_CLASSIFICATION.csv"
        assert hashlib.sha256(rp.read_bytes()).hexdigest() == led[led.event.str.contains("repeat run T010_PLANAR_R2 classification locked")].iloc[0].sha256, "the repeat classification changed after it was locked"
        r2 = pd.read_csv(rp).iloc[0].to_dict()
        r2["simulation"] = "T010_PLANAR"
        base = pd.concat([pd.DataFrame([r2]), base[base.simulation != "T010_PLANAR"]], ignore_index=True)
    return base.set_index("simulation")


EDGES_KEV = np.geomspace(10.0, 1e6, 101)
CEN_MEV = np.sqrt(EDGES_KEV[:-1] * EDGES_KEV[1:]) / 1e3          # geometric bin centres in MeV, as in all earlier phases
FWD = (0.0, 90.0)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read(p):
    return Path(p).read_bytes().decode("utf-8", errors="replace").replace("\r", "")


def parse_mlo_planar(text):
    """Strict parser of a planar-fluence MLO. Returns (blocks, problems). A block = dict(bdy, par, amn, amx, created, elo, eup, emean, value, error, n)."""
    blocks, problems = [], []
    cur = None
    for ln in text.split("\n"):
        s = ln.strip()
        if s.startswith("'*',"):
            cur = dict(bdy=None, par=None, amn=None, amx=None, created=None, rows=[], header=s)
            blocks.append(cur)
        elif cur is None:
            continue
        elif s.startswith("'File Created:"):
            cur["created"] = s.split("File Created:")[1].strip(" '")
        elif s.startswith("'FLU_BDY'"):
            cur["bdy"] = int(s.split(",")[2])
        elif s.startswith("'FLU_PAR'"):
            cur["par"] = s.split(",")[2].strip(" '")
        elif s.startswith("'FLU_AMN'"):
            cur["amn"] = float(s.split(",")[2])
        elif s.startswith("'FLU_AMX'"):
            cur["amx"] = float(s.split(",")[2])
        elif s and not s.startswith("'") and re.match(r"^[-+0-9.eE, ]+$", s):
            v = [float(x) for x in s.split(",") if x.strip()]
            if len(v) == 5:
                cur["rows"].append(v)
            else:
                problems.append(f"malformed data row: {s[:60]}")
    for b in blocks:
        a = np.array(b["rows"], float)
        b.update(n=len(a), elo=a[:, 0], eup=a[:, 1], emean=a[:, 2], value=a[:, 3], error=a[:, 4]) if len(a) else b.update(n=0)
    if "'End of File'" not in text:
        problems.append("missing 'End of File'")
    return blocks, problems


def block(blocks, bdy, amn, amx):
    s = [b for b in blocks if b["bdy"] == bdy and b["amn"] == amn and b["amx"] == amx]
    return s[0] if len(s) == 1 else None


def mlr_extra(text):
    """geometry rows, material densities and element mass fractions, geant4 mention, position, from the MLR text"""
    geom = re.findall(r"^\s+\d+\s+Layer-(\d)\s+(-?[\d.]+)\s*(\w*)\s+([\d.]+)\s*(um|nm)\s+(\w+)", text, re.M)
    mats = {}
    for m in re.finditer(r"^ Material:\s+(\S+)\s+density:\s+([\d.]+)\s+(\S+)", text, re.M):
        mats[m.group(1)] = (float(m.group(2)), m.group(3))
    fr = {}
    for blk in re.split(r"(?m)^ Material:", text)[1:]:
        name = blk.split()[0]
        els = re.findall(r"--->  Element:\s*(\w+)\s*\([^)]*\)(.*?)ElmMassFraction:\s*([\d.]+) %", blk, re.S)
        fr[name] = {e: float(f) for e, _, f in els}
    return geom, mats, fr


def server_to_utc(stamp, offset_h):
    t = datetime.strptime(stamp.replace("  ", " "), "%a %b %d %H:%M:%S %Y")
    return (t - timedelta(hours=offset_h)).replace(tzinfo=timezone.utc)


def load_frozen(case, tag):
    return pd.read_csv(B / "frozen_predictions" / f"{case.lower()}_{tag}_predictions.csv")


def frozen_value(df, quantity, layer="", kind="nominal"):
    s = df[(df.kind == kind) & (df.quantity == quantity) & (df.layer_or_range.fillna("") == layer)]
    assert len(s) == 1, (quantity, layer, kind, len(s))
    return float(s.value.iloc[0])


def frozen_bins(df, kind="nominal"):
    s = df[(df.kind == kind) & (df.quantity == "per-bin fluence at Boundary 4")].sort_values("bin_index")
    assert len(s) == 100
    return s.value.to_numpy(float)
