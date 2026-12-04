"""Verify the model freeze and the prediction manifest (run before and after every later step; Stage B must run it before and after the comparison).
python -I scripts/s03_verify_freeze.py [--reproduce]   --reproduce additionally re-runs the frozen models for T010/T075 in memory and compares with the frozen prediction values (no file is written)."""
import hashlib
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

B = Path(__file__).resolve().parent.parent
ROOT = B.parents[1]
ok = True
r = subprocess.run([sys.executable, "-I", str(B / "scripts" / "s00_freeze_models.py"), "--verify"], capture_output=True, text=True)
print(r.stdout.strip())
ok &= r.returncode == 0
mf = B / "frozen_predictions" / "PREDICTION_MANIFEST.sha256"
ref = [l.split("  ", 1) for l in mf.read_text().splitlines() if l.strip() and not l.startswith("#")]
bad = [p for h, p in ref if hashlib.sha256((B / p).read_bytes()).hexdigest() != h]
print(f"prediction manifest: {len(ref) - len(bad)} of {len(ref)} locked files unchanged; changed/missing: {bad}")
ok &= not bad
ledger = pd.read_csv(B / "preregistration" / "PREREGISTRATION_LEDGER.csv")
lbad = [r_.file for r_ in ledger.itertuples() if hashlib.sha256((B / r_.file).read_bytes()).hexdigest() != r_.sha256 and r_.file not in ("preregistration/PREREGISTRATION_LEDGER.csv",)]
# a file may legitimately appear twice in the ledger only if it was re-locked; every ledger hash must match the current file unless a later entry supersedes it
latest = ledger.drop_duplicates("file", keep="last")
lbad = [r_.file for r_ in latest.itertuples() if hashlib.sha256((B / r_.file).read_bytes()).hexdigest() != r_.sha256]
print(f"ledger: {len(latest)} locked artefacts, mismatches: {lbad}")
ok &= not lbad
if "--reproduce" in sys.argv:
    sys.path.insert(0, str(ROOT / "diagnostics" / "benchmark_v8" / "model"))
    sys.path.insert(0, str(ROOT))
    import run_model as rm
    cfg = rm.load_cfg()
    worst = 0.0
    for case, t in (("T010", 10.0), ("T075", 75.0)):
        for tag, mname in (("baseline", "baseline"), ("alternative", "alt_bragg_pstar")):
            fr = pd.read_csv(B / "frozen_predictions" / f"{case.lower()}_{tag}_predictions.csv")
            run = rm.run(mname, t, cfg)
            fv = float(fr[(fr.kind == "nominal") & (fr.quantity == "perovskite absorbed dose")].value.iloc[0])
            fb = fr[(fr.kind == "nominal") & (fr.quantity == "per-bin fluence at Boundary 4")].sort_values("bin_index").value.to_numpy()
            d = max(abs(run["dose"][3] / fv - 1), float(np.max(np.abs(run["fluence_bin"] - fb) / np.maximum(fb, 1e-300))) if (fb > 0).all() else float(np.max(np.abs(run["fluence_bin"] - fb))))
            worst = max(worst, d)
    print(f"reproduction of the frozen predictions: max relative difference {worst:.2e}")
    ok &= worst < 1e-12
print("ALL VERIFIED" if ok else "VERIFICATION FAILED")
sys.exit(0 if ok else 1)
