"""Stage A, step 1: freeze the models. Writes preregistration/MODEL_FREEZE_MANIFEST.sha256, ENVIRONMENT_VERSIONS.txt and the first ledger entries.
python -I scripts/s00_freeze_models.py [--verify]
Covers: original CSDA code, alternative-model code and configuration, stopping-power data, the AP9 spectrum, the NIEL tables, material definitions, numerical algorithms and previous benchmark results."""
import hashlib
import importlib.metadata as im
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

B = Path(__file__).resolve().parent.parent
ROOT = B.parents[1]
D = ROOT / "diagnostics"
GROUPS = {
    "original CSDA implementation, material definitions and numerical algorithms": [ROOT / "src"],
    "alternative-model code (stopping library, runner, ZBL NIEL)": [D / "benchmark_v8" / "model" / "stopping_lib.py", D / "benchmark_v8" / "model" / "run_model.py", D / "benchmark_v8" / "model" / "zbl_niel.py"],
    "baseline and alternative configurations (+ the repository stack file)": [ROOT / "paper_stack.yaml", D / "benchmark_v8" / "configs"],
    "alternative-model stopping tables (perovskite, MoS2, FTO, variants, envelopes)": [D / "benchmark_v8" / "model" / "tables"],
    "stopping-power reference data (PSTAR tables, ICRU49 coefficients)": [ROOT / "data" / "reference", D / "benchmark_v8" / "references", D / "benchmark_v7" / "physics_investigation" / "references" / "pstar_elements"],
    "incident AP9 proton spectrum": [ROOT / "data" / "spenvis"],
    "NIEL datasets": [D / "srniel"],
    "previous benchmark results (v7 tables and processed data, native MULASSIS files, phase-2 tables, v8 tables, thesis assessment)": [
        D / "benchmark_v7" / "validation_results" / "tables", D / "benchmark_v7" / "validation_results" / "processed_data", D / "benchmark_v7" / "native_exports", D / "benchmark_v7" / "physics_investigation" / "tables",
        D / "benchmark_v8" / "tables", D / "thesis_assessment" / "CONSOLIDATED_RESULTS.csv", D / "thesis_assessment" / "SCIENTIFIC_CLAIM_AUDIT.csv", D / "thesis_assessment" / "FINAL_RESEARCH_ASSESSMENT.md", D / "thesis_assessment" / "INDEPENDENT_VALIDATION_PROTOCOL.md", D / "thesis_assessment" / "tables"]}


def files():
    out = []
    for g, items in GROUPS.items():
        for it in items:
            out += [(g, it)] if it.is_file() else [(g, p) for p in sorted(it.rglob("*")) if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc" and p.name != "full_test_suite.log"]
    return out


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


cur = {str(p.relative_to(ROOT)).replace("\\", "/"): digest(p) for _, p in files()}
mf = B / "preregistration" / "MODEL_FREEZE_MANIFEST.sha256"
if "--verify" in sys.argv:
    ref = {l.split("  ", 1)[1]: l.split("  ", 1)[0] for l in mf.read_text().splitlines() if l.strip() and not l.startswith("#")}
    bad = [k for k in ref if cur.get(k) != ref[k]]
    print(f"model freeze: {len(ref) - len(bad)} of {len(ref)} files unchanged; {len(bad)} changed/missing {bad[:5]}")
    sys.exit(1 if bad else 0)
now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
mf.write_text(f"# MODEL FREEZE MANIFEST, written {now} UTC before any prediction was generated. Format: sha256  repo-relative path.\n" + "\n".join(f"{h}  {k}" for k, h in cur.items()) + "\n")
pk = ["numpy", "pandas", "scipy", "PyYAML", "matplotlib", "pytest", "pypdf"]
ver = [f"python {platform.python_version()} ({platform.python_implementation()}) on {platform.platform()}"] + [f"{p} {im.version(p)}" for p in pk if p in {d.metadata['Name'] for d in im.distributions()}]
(B / "preregistration" / "ENVIRONMENT_VERSIONS.txt").write_text(f"Recorded {now} UTC\n" + "\n".join(ver) + "\n")
led = B / "preregistration" / "PREREGISTRATION_LEDGER.csv"
if not led.exists():
    led.write_text("utc_time,event,file,sha256\n")
with open(led, "a") as f:
    f.write(f"{now},model freeze manifest written ({len(cur)} files),preregistration/MODEL_FREEZE_MANIFEST.sha256,{digest(mf)}\n")
    f.write(f"{now},environment versions recorded,preregistration/ENVIRONMENT_VERSIONS.txt,{digest(B / 'preregistration' / 'ENVIRONMENT_VERSIONS.txt')}\n")
print(len(cur), "files frozen;", now)
print("\n".join(ver))
