"""SHA-256 manifest of everything benchmark_v8 must NOT change (baseline model code, baseline config, benchmark_v7 results, native exports, phase-2 tables, SR-NIEL tables).
python -I scripts/v8_07_manifest.py [--verify]   (without --verify it writes tables/preservation_manifest.sha256; with --verify it compares and exits 1 on any difference)"""
import hashlib
import sys
from pathlib import Path
V8 = Path(__file__).resolve().parent.parent
ROOT = V8.parents[1]
GROUPS = [ROOT / "src", ROOT / "paper_stack.yaml", ROOT / "paper_stack_perovskite_niel.yaml", ROOT / "diagnostics" / "benchmark_v7" / "validation_results" / "tables", ROOT / "diagnostics" / "benchmark_v7" / "validation_results" / "processed_data",
          ROOT / "diagnostics" / "benchmark_v7" / "native_exports", ROOT / "diagnostics" / "benchmark_v7" / "physics_investigation" / "tables", ROOT / "diagnostics" / "srniel", ROOT / "data" / "reference"]
def files():
    out = []
    for g in GROUPS:
        out += [g] if g.is_file() else sorted(p for p in g.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
    return out
cur = {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in files()}
mf = V8 / "tables" / "preservation_manifest.sha256"
if "--verify" in sys.argv:
    ref = dict(l.split("  ", 1)[::-1] for l in mf.read_text().splitlines() if l.strip())
    bad = [k for k in ref if cur.get(k) != ref[k]]
    print(f"{len(ref) - len(bad)} of {len(ref)} files unchanged; {len(bad)} changed/missing", bad[:10])
    sys.exit(1 if bad else 0)
mf.write_text("\n".join(f"{h}  {k}" for k, h in cur.items()) + "\n")
print("manifest written:", len(cur), "files")
