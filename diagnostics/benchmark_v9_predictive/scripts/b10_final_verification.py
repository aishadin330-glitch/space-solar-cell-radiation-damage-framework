"""Stage B final preservation verification.   python -I scripts/b10_final_verification.py
Re-checks every manifest and reports files outside benchmark_v9_predictive that changed since Stage B started. Writes reports/FINAL_VERIFICATION_REPORT.md and exits 1 on any failure."""
import hashlib
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

B = Path(__file__).resolve().parent.parent
ROOT = B.parents[1]
py = lambda *a: subprocess.run([sys.executable, "-I", *map(str, a)], capture_output=True, text=True)   # noqa: E731
res = []   # (check, ok, detail)

r = py(B / "scripts" / "s03_verify_freeze.py", "--reproduce")
res.append(("model freeze (218 files), prediction manifest (16 files), ledger hashes, bit-for-bit reproduction of frozen predictions", r.returncode == 0 and "max relative difference 0.00e+00" in r.stdout, r.stdout.strip().replace("\n", " | ")))
r = py(ROOT / "diagnostics" / "benchmark_v8" / "scripts" / "v8_07_manifest.py", "--verify")
res.append(("benchmark_v8 preservation manifest (src, configs, benchmark_v7 results, native exports, phase-2 tables, SR-NIEL tables)", r.returncode == 0, r.stdout.strip()))
ref = [l.split("  ", 1) for l in (B / "native_exports" / "NATIVE_INPUT_MANIFEST.sha256").read_text().splitlines() if l.strip() and not l.startswith("#")]
bad = [p for h, p in ref if hashlib.sha256((B / p).read_bytes()).hexdigest() != h]
res.append(("Stage B native input manifest (12 supplied MULASSIS files)", not bad, f"{len(ref) - len(bad)} of {len(ref)} unchanged {bad}"))
rr_ = B / "native_exports" / "NATIVE_REPEAT_MANIFEST.sha256"
if rr_.exists():
    refr = [l.split("  ", 1) for l in rr_.read_text().splitlines() if l.strip() and not l.startswith("#")]
    badr = [p for h, p in refr if hashlib.sha256((B / p).read_bytes()).hexdigest() != h]
    res.append(("T010_PLANAR repeat native input manifest (3 files)", not badr, f"{len(refr) - len(badr)} of {len(refr)} unchanged {badr}"))
led = pd.read_csv(B / "preregistration" / "PREREGISTRATION_LEDGER.csv")
pred = led[led.event.str.contains("frozen predictions")].utc_time.iloc[0]
cls = led[led.event.str.contains("classification locked")]
okc = hashlib.sha256((B / cls.file.iloc[0]).read_bytes()).hexdigest() == cls.sha256.iloc[0] and cls.utc_time.iloc[0] > pred
res.append(("run classification locked after the frozen predictions and unchanged since", okc, f"classification locked {cls.utc_time.iloc[0]}, predictions {pred}"))

start = datetime.fromisoformat(led[led.event.str.contains("stage B started")].utc_time.iloc[0].replace("Z", "+00:00")).timestamp()
chg = []
for top in ["src", "diagnostics", "data", "configs", "tests"]:
    d = ROOT / top
    if not d.exists():
        continue
    for p in d.rglob("*"):
        if p.is_file() and "__pycache__" not in p.parts and ".pytest_cache" not in p.parts and p.suffix != ".pyc":
            rel = p.relative_to(ROOT).as_posix()
            # the Stage A "no native files yet" guard was deliberately skipped once the runs existed (disclosed in the report below)
            # intentional later additions: read-only GUI page for the v9 results and the publication files (README, .gitignore)
            if rel in ("src/gui_v9.py", "tests/test_gui_v9.py", "app.py", ".gitignore", "README.md", "pytest.ini"):
                continue
            if rel.startswith("diagnostics/benchmark_v9_predictive/") or rel in ("tests/test_benchmark_v9_stageB.py", "tests/test_benchmark_v9_stageA.py"):
                continue
            if p.stat().st_mtime > start:
                chg.append(rel)
for f in ROOT.glob("*"):
    if f.is_file() and f.stat().st_mtime > start and f.name not in ("app.py", ".gitignore", "README.md"):
        chg.append(f.name)
res.append(("no file of earlier phases, src, data, configs or earlier tests modified since Stage B started (modification time)", not chg, f"{len(chg)} modified: {chg[:10]}"))

ok = all(r_[1] for r_ in res)
t = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
md = [f"# Final preservation verification (Stage B)\n", f"Run {t} UTC by `scripts/b10_final_verification.py`. Overall: **{'ALL VERIFIED' if ok else 'FAILURES PRESENT'}**.\n", "| check | result | detail |", "|---|---|---|"]
md += [f"| {c} | {'PASS' if o else 'FAIL'} | {d} |" for c, o, d in res]
md.append("\nOne intentional test edit: `tests/test_benchmark_v9_stageA.py::test_no_mulassis_results_exist_for_the_new_cases_yet` (a Stage A-time guard that required empty native_exports) is now skipped once `NATIVE_INPUT_MANIFEST.sha256` exists; no model, table, criterion or prediction was touched.")
md.append("\nThe original thesis_assessment documents were not edited; the updated claim audit is a separate table (`tables/UPDATED_SCIENTIFIC_CLAIM_AUDIT.csv`).")
(B / "reports" / "FINAL_VERIFICATION_REPORT.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("\n".join(md))
sys.exit(0 if ok else 1)
