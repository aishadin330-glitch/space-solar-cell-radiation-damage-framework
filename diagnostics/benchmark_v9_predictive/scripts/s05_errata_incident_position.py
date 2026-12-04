"""Erratum to preregistration/ACCEPTANCE_CRITERIA.md, section 8 item 3 (expected incident position).  python -I scripts/s05_errata_incident_position.py
The locked criteria file (and its hash in PREDICTION_MANIFEST.sha256) is NOT edited. This erratum supersedes that single expectation and records the evidence."""
import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path

B = Path(__file__).resolve().parent.parent
ROOT = B.parents[1]
NE = ROOT / "diagnostics" / "benchmark_v7" / "native_exports"
paste = (ROOT / "diagnostics" / "benchmark_v7" / "validation_results" / "processed_data" / "provenance" / "pasted_100um_mulassis_text.txt").read_text(encoding="utf-8")
refs = {5: (NE / "t05" / "t005_planar_mlr.txt.txt").read_text(encoding="utf-8"), 25: (NE / "t025" / "t025_planar_mlr.txt.txt").read_text(encoding="utf-8"), 50: (NE / "t050" / "t050_planar_mlr.txt.txt").read_text(encoding="utf-8"), 100: paste}
rows = []
for t, txt in refs.items():
    start = float(re.search(r"Layer-1\s+(-?[\d.]+) u", txt).group(1))
    z = float(re.search(r"incident position is:\s+\(0\.0000,0\.0000,(-?[\d.]+)\) mm", txt).group(1))
    total = t + 1.435
    rows.append((t, total, start, -total / 2, z, round(-total / 2 / 1000, 4)))
    assert abs(start + total / 2) < 1e-4 and abs(z - round(-total / 2 / 1000, 4)) <= 1.01e-4, (t, start, z)
new = {c: (t, t + 1.435, -(t + 1.435) / 2, round(-(t + 1.435) / 2 / 1000, 4)) for c, t in (("T010", 10.0), ("T075", 75.0))}
now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
md = f"""# Erratum 1 ({now} UTC) to ACCEPTANCE_CRITERIA.md, section 8 item 3

**Error found by the author before any MULASSIS result of T010/T075 existed.** Section 8 item 3 of the locked acceptance criteria states the expected incident position as -0.0052 mm (T010) and -0.0377 mm (T075). These values were computed with a wrong sum of the six thin layers (0.435 um instead of 1.435 um).
The correct total thicknesses are 11.435 um (T010) and 76.435 um (T075).

**Rule (verified on the reference reports):** SPENVIS places the incident position at the front surface of Layer 1, z = -(total stack thickness)/2 (the printed Layer-1 start equals -total/2 in all four reference reports), and prints it in mm with four decimals. For 5, 25 and 50 um the printed position equals the rule rounded to four decimals; **for 100 um it is -0.0508 mm against a rule value of -0.0507 mm (one unit in the last printed digit, 0.1 um)**, which I cannot explain. The acceptance tolerance for the printed incident position is therefore +-0.0001 mm around the rule value, with the printed Layer-1 start (which must equal -total/2 within 0.0002 um) as the authoritative check.

| reference run (glass um) | total stack (um) | printed Layer-1 start (um) | -total/2 (um) | printed incident z (mm) | rule, rounded (mm) |
|---|---|---|---|---|---|
""" + "\n".join(f"| {t} | {tot:.3f} | {st} | {h:.4f} | {z} | {r} |" for t, tot, st, h, z, r in rows) + f"""

**Corrected expectations:** T010: total 11.435 um, Layer-1 start -5.7175 um, incident position **(0.0000, 0.0000, -0.0057) mm**; T075: total 76.435 um, Layer-1 start -38.2175 um, incident position **(0.0000, 0.0000, -0.0382) mm**.
The expected macros and the guides already use the corrected values (they are generated from the layer table; the macro comment 'Total thickness' reads 0.011 mm and 0.076 mm).

**Scope of the erratum.** It changes one configuration expectation of the acceptance check. It does not change any target, definition, outcome rule, model, configuration or prediction (the predictions used the thicknesses 10 and 75 um and the unchanged stack). The locked file `ACCEPTANCE_CRITERIA.md` is kept byte-for-byte; this erratum supersedes its item 3 value and is recorded in the ledger with its hash.
"""
(B / "preregistration" / "ERRATUM_1_incident_position.md").write_text(md, encoding="utf-8")
with open(B / "preregistration" / "PREREGISTRATION_LEDGER.csv", "a") as f:
    f.write(f"{now},erratum 1 (incident-position expectation) written,preregistration/ERRATUM_1_incident_position.md,{hashlib.sha256((B / 'preregistration' / 'ERRATUM_1_incident_position.md').read_bytes()).hexdigest()}\n")
print(md)
