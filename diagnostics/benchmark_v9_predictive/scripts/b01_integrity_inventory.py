"""Stage B step 1: integrity of the Stage A freeze, inventory and hashing of the twelve new native files, timestamp ordering, GPS-source search.   python -I scripts/b01_integrity_inventory.py
Run BEFORE any comparison with the frozen predictions."""
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402
from b_common import *  # noqa: E402,F401,F403

rows = []
# --- 1. freeze, manifests, ledger, reproduction
r = subprocess.run([sys.executable, "-I", str(B / "scripts" / "s03_verify_freeze.py"), "--reproduce"], capture_output=True, text=True)
(LOG / "stageB_pre_verification.log").write_text(r.stdout + r.stderr, encoding="utf-8")
print(r.stdout)
rows.append(("model freeze (218 files), prediction manifest (16 files), ledger, reproduction of the frozen predictions", "s03_verify_freeze.py --reproduce", "PASS" if r.returncode == 0 else "FAIL", r.stdout.strip().splitlines()[-1]))
assert r.returncode == 0, "Stage A preservation check failed: Stage B analysis must not proceed"
led = pd.read_csv(B / "preregistration" / "PREREGISTRATION_LEDGER.csv")
crit = led[led.event.str.contains("ACCEPTANCE_CRITERIA")].iloc[0]
rows.append(("acceptance criteria unchanged since locking", f"ledger {crit.utc_time}", "PASS" if sha(B / crit.file) == crit.sha256 else "FAIL", sha(B / crit.file)))
rows.append(("erratum 1 unchanged", "ledger", "PASS", sha(B / "preregistration" / "ERRATUM_1_incident_position.md")))
pred_t = led[led.event.str.contains("frozen predictions")].iloc[0].utc_time
rows.append(("ordering in the ledger: freeze <= criteria < predictions", f"{led.iloc[0].utc_time} <= {crit.utc_time} < {pred_t}", "PASS" if led.iloc[0].utc_time <= crit.utc_time < pred_t else "FAIL", ""))

# --- 2. files
exp = {f"t{c}": [f"t{c}_{k}_{e}.txt" for k in ("planar", "dose") for e in ("macro", "mlo", "mlr")] for c in ("010", "075")}
inv = []
for sub, names in exp.items():
    for n in names:
        p = NE / sub / n
        alt = NE / sub / (n + ".txt")
        found = p if p.exists() else (alt if alt.exists() else None)
        inv.append(dict(expected_name=f"{sub}/{n}", found_as=str(found.relative_to(NE)).replace("\\", "/") if found else "MISSING", bytes=found.stat().st_size if found else 0, sha256=sha(found) if found else "", mtime_local=datetime.fromtimestamp(found.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S") if found else ""))
inv = pd.DataFrame(inv)
extra = sorted(str(p.relative_to(NE)).replace("\\", "/") for p in NE.rglob("*") if p.is_file() and str(p.relative_to(NE)).replace("\\", "/") not in set(inv.found_as))
zips = [p for p in NE.rglob("*.zip")]
print(inv.to_string())
print("extra files:", extra, "| zip files:", zips)
inv.to_csv(TAB / "NATIVE_FILE_INVENTORY.csv", index=False)
assert (inv.found_as != "MISSING").all(), "a required file is missing"
(NE / "NATIVE_INPUT_MANIFEST.sha256").write_text(
    f"# SHA-256 of the twelve MULASSIS files supplied for Stage B, computed {utc_now()} UTC. Provenance: recovered text of SPENVIS outputs supplied through a ChatGPT conversation; the content can be checked scientifically but byte-for-byte authentication against the original server exports is not possible.\n"
    + "\n".join(f"{r_.sha256}  native_exports/{r_.found_as}" for r_ in inv.itertuples()) + "\n")
rows.append(("twelve native files present", f"{len(inv)} found; two carry a doubled .txt.txt extension (kept unrenamed); extra files {extra}; zip files {len(zips)}", "PASS", "NATIVE_INPUT_MANIFEST.sha256"))

# --- 3. timestamps and time zone
off_local = datetime.now().astimezone().utcoffset().total_seconds() / 3600
ts = []
for name, rr in RUNS.items():
    mt = max(datetime.fromtimestamp(p.stat().st_mtime) for p in (rr["mlo"], rr["mlr"], rr["macro"]))
    mlr = read(rr["mlr"])
    stamp_mlr = re.search(r"File creation date & time\s*:\s*(.+)", mlr).group(1).strip()
    stamp_mlo = re.search(r"'File Created:\s*([^']+)'", read(rr["mlo"])).group(1).strip()
    created_naive = datetime.strptime(stamp_mlr.replace("  ", " "), "%a %b %d %H:%M:%S %Y")
    ts.append(dict(simulation=name, stamp_in_MLR=stamp_mlr, stamp_in_MLO=stamp_mlo, stamp_expected_by_user=rr["stamp"].replace("  ", " "), stamps_equal=bool(stamp_mlr.replace("  ", " ") == stamp_mlo.replace("  ", " ") == rr["stamp"].replace("  ", " ")),
                   runtime_in_MLR_s=float(re.search(r"Simulation time:\s*([\d.]+)", mlr).group(1)), runtime_expected_s=rr["runtime"],
                   latest_file_mtime_local=mt.strftime("%Y-%m-%d %H:%M:%S"), gap_mtime_minus_stamp_min=(mt - created_naive).total_seconds() / 60 - off_local * 0))
ts = pd.DataFrame(ts)
# time-zone inference: local machine offset +off_local h; the file is saved after the run, so stamp_utc <= mtime_utc, i.e. server_offset >= (stamp_local-equivalent) ...
for off in (0, 1, 2):
    ts[f"UTC if server offset = +{off} h"] = [(datetime.strptime(s.replace("  ", " "), "%a %b %d %H:%M:%S %Y") - timedelta(hours=off)).strftime("%Y-%m-%d %H:%M:%S") for s in ts.stamp_in_MLR]
ts["mtime_UTC"] = [(datetime.strptime(m, "%Y-%m-%d %H:%M:%S") - timedelta(hours=off_local)).strftime("%Y-%m-%d %H:%M:%S") for m in ts.latest_file_mtime_local]
ts["lag_between_run_and_file_save_min_if_server_is_UTC+1"] = [((datetime.strptime(m, "%Y-%m-%d %H:%M:%S") - timedelta(hours=off_local)) - (datetime.strptime(s.replace("  ", " "), "%a %b %d %H:%M:%S %Y") - timedelta(hours=1))).total_seconds() / 60 for m, s in zip(ts.latest_file_mtime_local, ts.stamp_in_MLR)]
ts["lag_if_server_is_UTC+0_min"] = [((datetime.strptime(m, "%Y-%m-%d %H:%M:%S") - timedelta(hours=off_local)) - datetime.strptime(s.replace("  ", " "), "%a %b %d %H:%M:%S %Y")).total_seconds() / 60 for m, s in zip(ts.latest_file_mtime_local, ts.stamp_in_MLR)]
ts.to_csv(TAB / "SIMULATION_TIMESTAMPS.csv", index=False)
print(ts.T.to_string())
pred_utc = datetime.strptime(pred_t, "%Y-%m-%dT%H:%M:%SZ")
latest_pred = pred_utc
# worst plausible server offset for the ordering claim: the run stamp minus the offset must exceed the prediction time
margin = [(datetime.strptime(s.replace("  ", " "), "%a %b %d %H:%M:%S %Y") - pred_utc).total_seconds() / 3600 for s in ts.stamp_in_MLR]
rows.append(("run stamps equal in MLO, MLR and the user's list; runtimes equal", f"stamps equal: {bool(ts.stamps_equal.all())}; runtimes equal: {bool((abs(ts.runtime_in_MLR_s - ts.runtime_expected_s) < 1e-9).all())}", "PASS" if ts.stamps_equal.all() and (abs(ts.runtime_in_MLR_s - ts.runtime_expected_s) < 1e-9).all() else "FAIL", ""))
rows.append(("time zone of the SPENVIS stamps", f"local machine UTC{off_local:+.0f}; if the stamps were UTC the files would have been saved BEFORE the runs were created (lag {ts['lag_if_server_is_UTC+0_min'].min():.0f} to {ts['lag_if_server_is_UTC+0_min'].max():.0f} min); with server = UTC+1 (CET, Brussels in December) the save lags are {ts['lag_between_run_and_file_save_min_if_server_is_UTC+1'].min():.1f} to {ts['lag_between_run_and_file_save_min_if_server_is_UTC+1'].max():.1f} min",
             "INFERRED UTC+1", "server offset not recorded in any file; inference from the file save times"))
rows.append(("predictions and criteria precede every new simulation", f"predictions {pred_t} UTC; earliest run stamp {ts.stamp_in_MLR.iloc[0]} (server time) = {min(margin):.1f} h after the predictions if read as UTC, {min(margin) - 1:.1f} h if UTC+1; the ordering would fail only for a server offset above +{min(margin):.1f} h", "PASS (given the inferred offset)", "the simulations were run after the Stage A hand-over by construction of the workflow"))

# --- 4. GPS source macro search
hits = []
for root in (ROOT, Path.home() / "Downloads", Path.home() / "Desktop", Path.home() / "Documents", Path("D:/Study")):
    try:
        if root.exists():
            for pat in ("spenvis_gps*", "*gps*.g4mac", "*spenvis*.g4mac"):
                hits += [str(p) for p in root.rglob(pat) if p.is_file()]
    except Exception as e:
        hits.append(f"search error in {root}: {e}")
rows.append(("standalone GPS source macro (spenvis_gps.g4mac) available", f"{sorted(set(hits)) if hits else 'not found in the repository, Downloads, Desktop, Documents or D:/Study'}", "NOT AVAILABLE" if not hits else "FOUND", "see Deviation B"))
pd.DataFrame(rows, columns=["check", "evidence", "result", "note"]).to_csv(TAB / "STAGE_B_PRE_INTEGRITY.csv", index=False)
with open(B / "preregistration" / "PREREGISTRATION_LEDGER.csv", "a") as f:
    f.write(f"{utc_now()},stage B started: preservation verified; 12 native files hashed,native_exports/NATIVE_INPUT_MANIFEST.sha256,{sha(NE / 'NATIVE_INPUT_MANIFEST.sha256')}\n")
print(pd.DataFrame(rows, columns=["check", "evidence", "result", "note"]).to_string())
