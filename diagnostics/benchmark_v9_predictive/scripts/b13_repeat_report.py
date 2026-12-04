"""Attempt-2 (T010_PLANAR repeat) addendum.   python -I scripts/b13_repeat_report.py   (run after b12 and the B_REPEAT=1 pipeline b03-b07)
Writes reports/STAGE_B_ADDENDUM_REPEAT.md and prepends an idempotent pointer banner to the four attempt-1 reports (their text is otherwise unchanged)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from b_common import *  # noqa: E402,F401,F403

RT = B / "repeat_analysis" / "tables"
a1, a2 = pd.read_csv(TAB / "ACCEPTANCE_CRITERIA_RESULTS.csv"), pd.read_csv(RT / "ACCEPTANCE_CRITERIA_RESULTS.csv")
oc2 = pd.read_csv(RT / "OUTCOME_CLASSIFICATION.csv")
chk = pd.read_csv(TAB / "REPEAT_SIMULATION_CHECKS.csv")
cl2 = pd.read_csv(TAB / "REPEAT_SIMULATION_CLASSIFICATION.csv").iloc[0]
n1, _ = parse_mlo_planar(read(NE / "t010" / "t010_planar_mlo.txt.txt"))
n2, _ = parse_mlo_planar(read(NE / "t010_repeat" / "t010_planar_r2_mlo.txt.txt"))
ident = {}
for k in [(1, 0.0, 180.0), (1, 0.0, 90.0), (1, 90.0, 180.0), (4, 0.0, 180.0), (4, 0.0, 90.0), (4, 90.0, 180.0)]:
    x, y = block(n1, *k), block(n2, *k)
    ident[k] = bool(np.array_equal(np.asarray(x["value"]), np.asarray(y["value"])) and np.array_equal(np.asarray(x["error"]), np.asarray(y["error"])))
assert all(ident.values()) and len(n2) == 6, "attempt 2 is expected to be bit-identical on the six blocks; the report text assumes it"
rows = a2[(a2.case_id == "T010") & a2.criterion.isin(["P1", "P2", "P3", "P4", "P5", "P9"])].merge(a1[(a1.case_id == "T010") & a1.criterion.isin(["P1", "P2", "P3", "P4", "P5", "P9"])][["criterion", "computed_value"]], on="criterion", suffixes=("", "_attempt1"))
now = utc_now()
tb = ["| criterion | locked target | attempt 2 (counted) | attempt 1 (was exploratory) | result |", "|---|---|---|---|---|"]
tb += [f"| {r.criterion} | {r.locked_target} | {r.computed_value:.4g} | {r.computed_value_attempt1:.4g} | {r.result} |" for r in rows.itertuples()]
T = f"""# Stage B addendum: the repeat of T010_PLANAR (attempt 2)

Written {now} UTC by `scripts/b13_repeat_report.py`. The Stage B reports in this folder describe **attempt 1**; this addendum supersedes their *formal outcome*. Their tables (`tables/`) and figures are kept unchanged as the record of attempt 1. The attempt-2 analysis is in `repeat_analysis/` (tables, figures, logs), produced by the same scripts with `B_REPEAT=1`; the only code changes were the repeat switch in `b_common.py`, its use in `b04/b05/b07`, and a repeat-aware wording of two claim-audit rows (G02, G05); outputs of attempt 1 were re-generated afterwards and verified byte-identical (SHA-256 of all tables).

## What was done
Guide `mulassis_guides/T010_PLANAR_REPEAT_GUIDE.md` was written and logged before the run (ledger). The user supplied three files in `native_exports/t010_repeat/` (macro, MLO, MLR; names with a doubled `.txt.txt`; no screenshots, no GPS macro, no source table, no stamp reported). They were hashed (`native_exports/NATIVE_REPEAT_MANIFEST.sha256`) and the run was verified with `scripts/b12_verify_repeat.py` (the b02 checks unchanged, results in `tables/REPEAT_SIMULATION_CHECKS.csv` and `REPEAT_SIMULATION_CLASSIFICATION.csv`, locked in the ledger before any comparison).

## Verification of the repeat
- Configuration checks: **{cl2.configuration_checks_passed}** passed, status {cl2.configuration_status}. The macro equals the expected macro line by line; exactly **six** blocks (Boundaries 1 and 4 x three angle ranges); stamps MLO = MLR = {cl2.created_server_time} (differs from every earlier stamp; server time as printed, inferred UTC+1); 34.83 s; 1.00e+06 histories; fluence 8.5289e+09; incident position and effective cuts as before.
- Order of events (ledger): the guide was logged first; the repeat classification and check table were locked next; the three native files were hashed afterwards (about 47 s later). The files' modification times precede the lock and no file was edited, so the late hashing does not affect the verification, but it is not the order used for the first four runs.
- Provenance: rule 8.8 is still not met as written (no native-export evidence; no screenshots). The user did not say how these copies were produced, so the provenance label of attempt 1 (recovered SPENVIS text, not byte-authenticated) is carried over and not confirmed. It is handled as documented deviation D, as for the other three runs.
- **The six blocks of attempt 2 are bit-identical** (values and errors, all 600 records) to the corresponding blocks of attempt 1. SPENVIS therefore reused the same random seed. Consequences: (1) scoring boundaries 2, 3, 5, 6, 7 and 8 did not change the Boundary-1 and Boundary-4 results, which removes the open question of Deviation A empirically (for this seed and tag); (2) attempt 2 is **not an independent statistical replicate**, so it adds no statistical information and its numbers cannot differ from attempt 1.

## Result with attempt 2 as the T010 planar run
{chr(10).join(tb)}

All other criteria are unchanged (identical tables except the status column). All of P1-P9 pass at both thicknesses on eligible data. Formal outcome under the unchanged locked decision table: **{oc2.value.iloc[0]}**. The shielding-decision analysis is unchanged (it uses the dose runs only: 56.70 Gy original versus 6.12 Gy alternative on the primary candidate set).

## How to read this outcome
- It is a *configuration repair*, not new evidence: the exploratory T010 numbers were already known and all passed; the repeat only moves them from 'exploratory' to 'counted'. The protocol does allow a technically defective run to be repeated, and the repeat was specified before it was run, but it was not blind and cannot be.
- The formal change from inconclusive to success rests on deviation D (unauthenticated recovered files, GPS macro and source table unavailable, no screenshots for the repeat) and on the narrow P9 margin at 75 um (4.83 % against 5 %).
- The retrospective, prospective and experimental levels stay separate: the result is a prospective interpolation benchmark against the same Monte Carlo code; there is no experimental validation, no extrapolation test and no explanation of the low-energy deficit or the Au-layer differences.
- If a reviewer will not accept the repeat, both outcomes should be shown: *inconclusive* (attempt 1 only) and *predictive success* (attempt 2).
"""
(REP / "STAGE_B_ADDENDUM_REPEAT.md").write_text(T, encoding="utf-8")
MARK = "<!-- stage-b-repeat-banner -->"
BAN = f"{MARK}\n> **Update ({now} UTC):** this report describes attempt 1 (T010_PLANAR ineligible, formal outcome *inconclusive*). The repeat run (attempt 2) was verified and the unchanged decision table now gives **{oc2.value.iloc[0]}**; see `STAGE_B_ADDENDUM_REPEAT.md` and `repeat_analysis/`.\n\n"
for n in ("PREDICTIVE_VALIDATION_REPORT", "SCIENTIFIC_INTERPRETATION", "UPDATED_RESEARCH_ASSESSMENT", "RESEARCH_LIMITATIONS"):
    p = REP / f"{n}.md"
    t = p.read_text(encoding="utf-8")
    if MARK not in t:
        p.write_text(BAN + t, encoding="utf-8")
print(oc2.value.iloc[0])
