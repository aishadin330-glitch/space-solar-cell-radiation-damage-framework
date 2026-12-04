"""CSDA-vs-MULASSIS validation workflow (benchmark v7).  Run from anywhere:   python -I diagnostics/benchmark_v7/validation_results/scripts/run_validation.py

Reads ONLY existing files (native exports, the pasted 100 um text kept as provenance, the built-in model, SR-NIEL tables); runs no MULASSIS simulation and
modifies no input.  Writes tables/, processed_data/, logs/ (figures are made by make_figures.py from these tables).
Rules enforced here:  a MULASSIS number exists only if a file contains it; nothing is estimated from another thickness; per-bin MULASSIS fluence is
particles/cm2 PER BIN (never multiplied by a bin width; differential = divided by the width and labelled so); delta = (MC - CSDA)/CSDA; r = MC/CSDA."""
import copy
import hashlib
import json
import re
import sys
import zipfile
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
import mulassis_native as mn  # noqa: E402
from src import config, damage, materials, transport  # noqa: E402
from src import ddd_compare as dc  # noqa: E402

VR, NE = HERE.parent, ROOT / "diagnostics" / "benchmark_v7" / "native_exports"
TAB, PROC, LOG = VR / "tables", VR / "processed_data", VR / "logs"
PASTE = PROC / "provenance" / "pasted_100um_mulassis_text.txt"
PASTE50 = PROC / "provenance" / "pasted_50um_planar_text.txt"   # 50 um planar .mlo + .mlr pasted into the session (the native files are 0 bytes)
BLOCKS = ROOT / "diagnostics" / "ddd_comparison_t100" / "inputs" / "mulassis_blocks.csv"
NIEL_DIR = ROOT / "diagnostics" / "srniel"
THICK = [5, 25, 50, 100]
EXPECTED_TOTAL_UM = {5: 6.435, 25: 26.435, 50: 51.435, 100: 101.435}
USER_STAMPS = {("planar", 50): "15:09:48", ("dose", 50): "15:23:31", ("planar", 25): "15:31:40", ("dose", 25): "15:34:44",
               ("planar", 5): "15:44:51", ("dose", 5): "15:48:49", ("planar", 100): "10:47:33"}
REF_TAG, REF_G4 = "tag ml-v01-26", "geant4-10-01-patch-03"
# The eight files recovered by the user from the Markdown attachments of an earlier ChatGPT conversation (original MULASSIS output text; NOT independently authenticated)
RECOVERED_FILES = {f"t{t}_{k}.txt.txt" for t in ("005", "025", "050") for k in ("planar_mlo", "planar_mlr")} | {"t005_dose_mlr.txt.txt", "t025_dose_mlr.txt.txt"}
RECOVERED_NOTE = ("recovered original MULASSIS output text (user-reported: recovered from Markdown attachments of an earlier ChatGPT conversation); "
                  "not an independently authenticated native export")
PROV_ORDER = ["PASTED_SESSION_TEXT", "RECOVERED_ORIGINAL_OUTPUT_TEXT", "NATIVE_EXPORT_USER_SAVED"]      # weakest first


def provenance_of(path):
    p = str(path).replace("\\", "/")
    name = p.rsplit("/", 1)[-1].lower()
    if "processed_data/provenance/" in p:
        return "PASTED_SESSION_TEXT"
    return "RECOVERED_ORIGINAL_OUTPUT_TEXT" if name in RECOVERED_FILES else "NATIVE_EXPORT_USER_SAVED"
REF_FLUENCE, REF_HIST = 8.5289e9, 1_000_000
MULASSIS_NAME = {"SiO2": "Silicon_dioxide", "Au": "Gold", "graphene": "Graphene", "FTO": "FTO_Approx"}
USER_PRELIM = {  # supplied in the request as unverified sanity numbers; no source file exists for the MULASSIS fluences
    "csda_forward_fluence_cm2": {5: 5.940e9, 25: 3.390e9, 50: 2.550e9},
    "preliminary_mc_forward_fluence_cm2": {5: 5.821309e9, 25: 3.332913e9, 50: 2.500941e9},
    "perovskite_dose_Gy": {5: 100.08190, 25: 37.85787, 50: 24.59494},
    "perovskite_dose_rad": {5: (10008.190, 13.20519), 25: (3785.787, 7.809316), 50: (2459.494, 6.126591)}}
# facts read by eye from the SPENVIS screenshots t050_planar_*.png / t050_dose_analysis.png (the only screenshots that exist)
SCREENSHOTS = {"T050_planar": {
    "source.png": "environment User defined/tabulated; primaries 1,000,000; incident particle proton; interpolation linear; angular distribution parallel beam, incident angle 0.0 deg; first spectrum rows 0.1 MeV 1.201213704e10 ... 0.2665134681 MeV 7.322792901e9 cm-2 MeV-1",
    "geometry.png": "planar slab, 7 layers: Silicon_dioxide 50 um, Gold 0.08, Graphene 0.025, ThMA2MA2Pb3I10 0.6, MoS2 0.03, FTO_Approx 0.4, Silicon_dioxide 0.3 um",
    "analysis.png": "Fluence, proton, /cm2, planar, boundaries 1 and 4, logarithmic, 100 bins, 10 keV to 1 GeV, angle binning default",
    "cuts.png": "global cut 0.01 um (default, gamma, electron, positron); 1 region containing layers 1-7: default 0.01 um, gamma/electron/positron 1 um"},
    "T050_dose": {"dose_analysis.png": "Total ionizing dose, output units rad, layers 1-7 selected"}}


# ------------------------------------------------------------------------------------------------------------------------------ helpers
def sha16(b):
    return hashlib.sha256(b).hexdigest()[:16]


def rel(p):
    try:
        return str(Path(p).resolve().relative_to(ROOT)).replace("\\", "/")
    except ValueError:
        return str(p)


def norm(name):
    n = name.lower()
    n = re.sub(r"\.(txt|png)\.\1$", r".\1", n)
    n = re.sub(r"^t0*(\d+)_", lambda m: f"t{int(m[1]):03d}_", n)
    return re.sub(r"\.(mlo|mlr)(?:\.txt)?$", r"_\1.txt", n)


def native_index():
    """{normalised basename: [record]} of every file under native_exports, including members of .zip files."""
    idx = {}
    for p in sorted(NE.rglob("*")):
        if not p.is_file():
            continue
        st = p.stat()
        base = {"size": st.st_size, "mtime": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")}
        if p.suffix.lower() == ".zip":
            z = zipfile.ZipFile(p)
            for i in z.infolist():
                idx.setdefault(norm(Path(i.filename).name), []).append(dict(base, path=rel(p) + "::" + i.filename, size=i.file_size,
                                                                              mtime="%04d-%02d-%02d %02d:%02d:%02d" % i.date_time, zip=p, member=i.filename, name=Path(i.filename).name))
        else:
            idx.setdefault(norm(p.name), []).append(dict(base, path=rel(p), zip=None, member=None, name=p.name))
    return idx


def read_record(r, binary=False):
    b = zipfile.ZipFile(r["zip"]).read(r["member"]) if r["zip"] else (ROOT / r["path"]).read_bytes()
    return b if binary else b.decode("utf-8", errors="replace")


# ------------------------------------------------------------------------------------------------------------------------------ inventory
def inventory(idx):
    rows = []
    kinds = [("planar", "mlo", ".txt"), ("planar", "mlr", ".txt"), ("planar", "macro", ".txt"), ("dose", "mlo", ".txt"), ("dose", "mlr", ".txt"), ("dose", "macro", ".txt"),
             ("planar", "source", ".png"), ("planar", "geometry", ".png"), ("planar", "analysis", ".png"), ("planar", "cuts", ".png"), ("dose", "analysis", ".png")]
    for t in THICK:
        for sim, kind, ext in kinds:
            name = f"t{t:03d}_{sim}_{kind}{ext}"
            hits = idx.get(name, [])
            if not hits:
                note = {100: "absent from native_exports"}.get(t, "not found")
                rows.append(dict(thickness_um=t, simulation=sim, file_kind=kind, expected_name=name, status="MISSING", found_path="", size_bytes="", mtime_local="", sha256_16="", note=note))
            for h in hits:
                data = read_record(h, binary=True)
                st = "PRESENT_EMPTY_0_BYTES" if not data else ("PRESENT_INSIDE_ZIP" if h["zip"] else "PRESENT")
                note = []
                if h["name"].lower() != name:
                    note.append(f"stored as '{h['name']}' (duplicated extension)")
                if h["zip"]:
                    note.append(f"member of {rel(h['zip'])}; the zip sits in folder '{h['zip'].parent.name}' (the 5 um folder is 't05', not 't005')")
                if not data:
                    note.append("file has 0 bytes: the export was saved empty")
                rows.append(dict(thickness_um=t, simulation=sim, file_kind=kind, expected_name=name, status=st, found_path=h["path"], size_bytes=len(data),
                                 mtime_local=h["mtime"], sha256_16=sha16(data) if data else "", note="; ".join(note)))
    inv = pd.DataFrame(rows)
    extra = [dict(thickness_um=100, simulation="all", file_kind="pasted_text", expected_name="(not a native file)", status="NON_NATIVE_PASTED_TEXT", found_path=rel(PASTE),
                  size_bytes=PASTE.stat().st_size, mtime_local="", sha256_16=sha16(PASTE.read_bytes()),
                  note="verbatim copy of the text pasted into the session (5 reports + the .mlo blocks of 3 simulation days' runs, 10:41:57-11:11:24); copied from the session scratchpad, parsed into inputs/mulassis_blocks.csv"),
             dict(thickness_um=100, simulation="planar+omni", file_kind="parsed_blocks", expected_name="(derived)", status="DERIVED", found_path=rel(BLOCKS), size_bytes=BLOCKS.stat().st_size,
                  mtime_local="", sha256_16=sha16(BLOCKS.read_bytes()), note="parsed programmatically from the pasted text")]
    extra.append(dict(thickness_um=50, simulation="planar", file_kind="pasted_text", expected_name="(not a native file)", status="NON_NATIVE_PASTED_TEXT", found_path=rel(PASTE50),
                      size_bytes=PASTE50.stat().st_size, mtime_local="", sha256_16=sha16(PASTE50.read_bytes()),
                      note="verbatim planar .mlo blocks + .mlr report of run 15:09:47/48 pasted into the session (recovered from the session transcript)"))
    m = (inv.thickness_um == 50) & (inv.simulation == "planar") & inv.file_kind.isin(["mlo", "mlr"]) & inv.status.isin(["MISSING", "PRESENT_EMPTY_0_BYTES"])
    inv.loc[m, "note"] = inv.loc[m, "note"] + "; content exists only as pasted text: " + rel(PASTE50)
    for fn in ("pasted_5um_planar_183702_mlr.txt", "pasted_5um_planar_183702_mlo_partial.txt"):
        f = PASTE.parent / fn
        if f.exists():
            extra.append(dict(thickness_um=5, simulation="planar", file_kind="excluded_run_18:37:02", expected_name="(not used)", status="EXCLUDED_INCOMPLETE_RUN", found_path=rel(f), size_bytes=f.stat().st_size,
                              mtime_local="", sha256_16=sha16(f.read_bytes()),
                              note="5 um planar run stamped 18:37:02: scored boundaries 1, 2, 3 (no boundary 4) and the .mlo is truncated; NOT used. The 5 um planar run used is 15:44:51"))
    inv = pd.concat([inv, pd.DataFrame(extra)], ignore_index=True)
    inv["provenance"] = [provenance_of(p) if p else "" for p in inv.found_path]
    inv["sha256"] = [hashlib.sha256((ROOT / p).read_bytes()).hexdigest() if p and "::" not in p and (ROOT / p).is_file() and (ROOT / p).stat().st_size else "" for p in inv.found_path]
    miss_macro = (inv.simulation == "planar") & (inv.file_kind == "macro") & (inv.status == "MISSING") & inv.thickness_um.isin([5, 50])
    inv.loc[miss_macro, "note"] = "documentation limitation: planar macro not available; configuration assessed from the report, the MLO blocks and the screenshots (50 um) - not a reason to discard the recovered results"
    return inv


# ------------------------------------------------------------------------------------------------------------------------------ simulations and checks
def native_part(records):
    unique = {}
    for r in sorted(records, key=lambda r: bool(r["zip"])):
        if r["size"]:
            unique.setdefault(read_record(r, binary=True), r)
    if len(unique) > 1:
        raise ValueError("Conflicting native records: " + ", ".join(r["path"] for r in unique.values()))
    return unique.values()


def planar_blocks(text, report):
    blocks = dc.parse_mlo(text)
    grid = np.geomspace(10, 1e6, 101)
    groups = blocks.groupby(["bdy", "amn", "amx"])
    expected = {(b, lo, hi) for b in (1, 4) for lo, hi in ((0, 90), (90, 180), (0, 180))}
    if set(groups.groups) != expected or set(blocks.kind) != {"planar"} or set(blocks.particle) != {"proton"}:
        raise ValueError("Unexpected particle, fluence type, boundaries or angles")
    for _, group in groups:
        g = group.sort_values("elo_keV")
        if (len(g) != 100 or not np.allclose(g.elo_keV, grid[:-1], rtol=1e-4)
                or not np.allclose(g.eup_keV, grid[1:], rtol=1e-4)
                or not np.isfinite(g[["value", "error"]]).all().all() or (g[["value", "error"]] < 0).any().any()):
            raise ValueError("Invalid planar spectrum")
    stamp = (report or {}).get("created") or blocks.time.iloc[-1]
    fmt = "%a %b %d %H:%M:%S %Y"
    offset = pd.to_datetime(blocks.time, format=fmt) - pd.to_datetime(stamp, format=fmt)
    if blocks.time.isna().any():
        raise ValueError("Missing MLO creation date")
    if offset.abs().max() > pd.Timedelta(seconds=1):
        raise ValueError("MLO blocks and report timestamps disagree")
    blocks["time"] = stamp
    return blocks


def build_sims(idx):
    sims = {}
    for t in THICK:
        for kind in ("planar", "dose"):
            sid = f"T{t:03d}_{kind}"
            S = dict(id=sid, thickness_um=t, kind=kind, user_stamp=USER_STAMPS.get((kind, t)), macro=None, mlr=None, mlo=None, files=[], data_ok=False, native=True, shots=SCREENSHOTS.get(sid, {}), mtimes={}, sources={})
            for fk in ("macro", "mlr", "mlo"):
                for h in native_part(idx.get(f"t{t:03d}_{kind}_{fk}.txt", [])):
                    txt = read_record(h)
                    S["sources"][fk] = h["path"]
                    S["files"].append(h["path"])
                    S["mtimes"][fk] = h["mtime"]
                    if not txt.strip():
                        raise ValueError(f"Nonempty native export contains only whitespace: {h['path']}")
                    if fk == "macro":
                        S["macro"] = mn.parse_macro(txt)
                    elif fk == "mlr":
                        S["mlr"] = mn.parse_mlr(txt)
                    elif kind == "dose":
                        S["mlo"] = mn.parse_dose_mlo(txt)
                    else:
                        S["mlo_planar_text"] = txt
            S["data_ok"] = (S["mlo"] is not None and len(S["mlo"]["rows"]) == 7) if kind == "dose" else ("mlo_planar_text" in S)
            sims[sid] = S
    if PASTE50.exists():                                  # 50 um planar: content from the pasted text (the native files are empty)
        txt = PASTE50.read_text(encoding="utf-8")
        s50 = sims["T050_planar"]
        report = mn.parse_mlr(txt)
        if "mlo_planar_text" not in s50 and (not s50["mlr"] or s50["mlr"]["created"] == report["created"]):
            s50.update(mlo_planar_text=txt, data_ok=True, native=False)
            s50["sources"]["mlo"] = rel(PASTE50)
        if not s50["mlr"] and report["created"] in set(dc.parse_mlo(s50["mlo_planar_text"]).time):
            s50.update(mlr=report, native=False)
            s50["sources"]["mlr"] = rel(PASTE50)
        if not s50["native"]:
            s50["files"].append(rel(PASTE50))
    pasted_text = PASTE.read_text(encoding="utf-8")
    banners = {date.strip(): version for version, date in re.findall(
        r"^'(geant4-[^ ']+)[^\n]*\n'File Created: ([^']+)'", pasted_text, re.M)}
    reps = mn.split_reports(pasted_text)
    seen = set()
    for txt in reps:
        r = mn.parse_mlr(txt.split("'*',", 1)[0])
        r["geant4"] = r["geant4"] or banners.get(r["created"])
        hh = mn.hhmmss(r["created"])
        if hh in seen:
            continue                                   # the 11:02:18 report appears twice in the paste
        seen.add(hh)
        kind = "dose" if len(r["dose_rows"]) else ("omni" if hh == "11:11:24" else "planar")
        sid = f"T100_{kind}_{hh.replace(':', '')}"
        sims[sid] = dict(id=sid, thickness_um=100, kind=kind, user_stamp=USER_STAMPS.get(("planar", 100)) if hh == "10:47:33" else None, macro=None, mlr=r, mlo=None,
                         files=[rel(PASTE)], data_ok=True, native=False, shots={}, mtimes={})
    native_dose = sims["T100_dose"]
    if native_dose["mlo"] and not native_dose["mlr"]:
        for previous in sims.values():
            if previous["thickness_um"] != 100 or previous["kind"] != "dose" or previous["native"]:
                continue
            if previous["mlr"]["created"] == native_dose["mlo"]["created"]:
                native_dose.update(mlr=previous["mlr"], native=False)
                native_dose["sources"]["mlr"] = rel(PASTE)
                break
    standard = sims["T100_planar"]
    archive = sims["T100_planar_104733"]
    stamp = archive["mlr"]["created"]
    if standard["files"]:
        if "mlo_planar_text" in standard and not standard["mlr"]:
            if stamp in set(dc.parse_mlo(standard["mlo_planar_text"]).time):
                standard.update(mlr=archive["mlr"], native=False)
                standard["sources"]["mlr"] = rel(PASTE)
        elif standard["mlr"] and standard["mlr"]["created"] == stamp and "mlo_planar_text" not in standard:
            all_blocks = pd.read_csv(BLOCKS, comment="#")
            standard["blocks"] = all_blocks[(all_blocks.time == stamp) & (all_blocks.kind == "planar")].copy()
            standard["sources"]["mlo"] = rel(PASTE)
            standard.update(native=False, data_ok=not standard["blocks"].empty)
    for sid in ("T100_planar", "T100_dose"):
        if not sims[sid]["files"]:
            del sims[sid]
    for S in sims.values():
        if "mlo_planar_text" in S:
            S["blocks"] = planar_blocks(S["mlo_planar_text"], S["mlr"])
        if S["kind"] == "dose" and S["mlr"]:
            S["data_ok"] |= len(S["mlr"]["dose_rows"]) == 7
    return sims


def expected_layers(cfg, t):
    L = copy.deepcopy(cfg["cell"]["layers"])
    L[0]["thickness_um"] = float(t)
    return [(MULASSIS_NAME.get(x["material"], x["material"]), float(x["thickness_um"]), float(x["density_g_cm3"])) for x in L]


def close(a, b, rtol=1e-6):
    return bool(np.isclose(a, b, rtol=rtol, atol=0))


def checks(S, cfg):
    """List of (check, expected, found, status, source, note) for one simulation.  status: PASS, FAIL, NOT_VERIFIABLE (affects the class), LIMIT (informational)."""
    t, kind, R, M, O = S["thickness_um"], S["kind"], S["mlr"], S["macro"], S["mlo"]
    out = []

    def add(name, expected, found, ok, source, note="", info=False):
        out.append((name, str(expected), str(found), "INFO" if info else ("NOT_VERIFIABLE" if ok is None else ("PASS" if bool(ok) else "FAIL")), source, note))

    def limit(name, note):
        out.append((name, "", "", "LIMIT", "", note))

    exp = expected_layers(cfg, t)
    # C01 result file
    if kind == "dose":
        add("C01 result file non-empty", "7 dose rows", len(O["rows"]) if O else (len(R["dose_rows"]) if R is not None else 0), S["data_ok"], "dose .mlo" if O else "report dose table")
    else:
        add("C01 result file non-empty", "fluence .mlo/.mlr with data", "data" if S["data_ok"] else "no planar .mlo/.mlr content", S["data_ok"], "native_exports / blocks csv",
            "" if S["data_ok"] else "the planar .mlo/.mlr are absent or 0 bytes: no MULASSIS planar fluence exists for this thickness")
    # C02 timestamp
    created = (O or {}).get("created") or (R or {}).get("created")
    hh = mn.hhmmss(created) if created else None
    if not hh and "blocks" in S:
        hh = mn.hhmmss(S["blocks"].time.iloc[0])
    if S["user_stamp"]:
        if hh:
            add("C02 'File Created' stamp equals the stamp stated by the user", S["user_stamp"], hh, hh == S["user_stamp"], "dose .mlo / report header")
        else:
            m = S["mtimes"].get("mlr") or S["mtimes"].get("mlo") or S["mtimes"].get("macro")
            add("C02 'File Created' stamp equals the stamp stated by the user", S["user_stamp"], "no file content", None, "file mtime only",
                f"file mtime {m}; the dose runs show mtime = created + about 5 h (local clock vs SPENVIS clock), so {S['user_stamp']} + 5 h is consistent with the mtime but proves nothing about content" if m else "no file")
    else:
        add("C02 'File Created' stamp equals the stamp stated by the user", "no stamp stated", hh or "none", None, "", "informational: the user stated no stamp for this run", info=True)
    if kind == "dose" and O and R:
        add("C02 dose MLO and MLR creation times", O["created"], R["created"],
            O["created"] == R["created"], "dose MLO and report")
        if len(R["dose_rows"]) == 7:
            a, b = O["rows"], R["dose_rows"]
            add("C01a dose MLO and MLR agree", "same layer scores", "checked at printed precision",
                np.allclose(a.dose_rad, b.dose_rad, rtol=1e-4) and np.allclose(a.error_rad, b.error_rad, rtol=1e-4),
                "dose MLO and report")
    # C03 versions
    tag = (O or {}).get("tag") or (R or {}).get("version")
    g4 = (O or {}).get("geant4") or (R or {}).get("geant4")
    if "mlo_planar_text" in S:
        tags = set(re.findall(r"^'MULASSIS (tag [^']+)'", S["mlo_planar_text"], re.M))
        versions = set(re.findall(r"^'(geant4-[^ ']+)", S["mlo_planar_text"], re.M))
        add("C03 planar MLO versions", (REF_TAG, REF_G4), (sorted(tags), sorted(versions)),
            tags == {REF_TAG} and versions == {REF_G4}, S["sources"]["mlo"])
        g4 = g4 or next(iter(versions), None)
        tag = tag or next(iter(tags), None)
    add("C03 MULASSIS tag", REF_TAG, tag, (tag == REF_TAG) if tag else None, "dose .mlo / report")
    add("C03 Geant4 version", REF_G4, g4, g4.startswith(REF_G4) if g4 else None, "dose .mlo header" if O else "report/paste",
        "" if g4 else "no source with the version line (only a dose .mlo or the pasted reports print it)")
    # C04/C05 geometry
    found = None
    src = ""
    if R and R["geometry"]:
        found, src = [(g["material"], g["thickness_um"]) for g in R["geometry"]], "report geometry table"
    elif M and M["layers"]:
        found, src = [(L["material"], L["thickness_um"]) for L in M["layers"]], "macro /geometry/layer/add"
    elif O is not None:
        found, src = [(None, r.thickness_cm * 1e4) for r in O["rows"].itertuples()], "dose .mlo thickness column (materials not printed)"
    if found:
        ok = len(found) == 7 and all(close(f[1], e[1]) and (f[0] in (None, e[0])) for f, e in zip(found, exp))
        add("C04 seven layers: materials and thicknesses (um) as paper_stack.yaml with coverglass = %g um" % t, [(e[0], e[1]) for e in exp], found, ok, src)
        add("C05 total stack thickness (um)", EXPECTED_TOTAL_UM[t], round(sum(f[1] for f in found), 4), close(sum(f[1] for f in found), EXPECTED_TOTAL_UM[t]), src)
    else:
        add("C04 seven layers: materials and thicknesses", "see paper_stack.yaml", "none", None, "no file with geometry")
    # C06 densities
    dens = (R or {}).get("materials") or (M or {}).get("materials")
    if dens:
        ok = all(close(dens.get(e[0], -1), e[2]) for e in exp)
        add("C06 material densities (g/cm3)", {e[0]: e[2] for e in exp}, {k: v for k, v in dens.items() if k != "Vacuum"}, ok, "report materials" if R else "macro /geometry/material/add")
    elif O is not None:
        ok = all(close(r.density_g_cm3, e[2]) for r, e in zip(O["rows"].itertuples(), exp))
        add("C06 material densities (g/cm3)", [e[2] for e in exp], list(O["rows"].density_g_cm3), ok, "dose .mlo density column")
    else:
        add("C06 material densities (g/cm3)", "see paper_stack.yaml", "none", None, "")
    # C07 physics
    sc = (R or {}).get("scenario") or (M or {}).get("scenario")
    add("C07 physics list", "QBBC", sc, (sc == "QBBC") if sc else None, "report" if R else "macro /phys/scenario")
    # C08/C09 cuts
    ref_global = {"default": 0.01, "gamma": 0.01, "electron": 0.01, "positron": 0.01}
    if M:
        add("C08 global cuts-in-range (um)", ref_global, M["global_cuts_um"], M["global_cuts_um"] == ref_global, "macro /phys/cuts/global")
        rc = M["region_cuts_um"].get("region_01", {})
        ok = rc == {"default": 0.01, "gamma": 1.0, "e-": 1.0, "e+": 1.0}
        add("C09 region_01 cuts (um): gamma/e-/e+ = 1, default 0.01 (the reference set of the 5/25/50 um runs)", {"default": 0.01, "gamma": 1, "e-": 1, "e+": 1}, rc, ok, "macro /phys/cuts/region")
    if R:
        add("C08 applied default cut printed by the report", "10 nm", R["default_cut"], R["default_cut"] == "10 nm", "report 'Applied default cuts'")
        r1 = R["regions"].get("region_01")
        if r1 is None:
            add("C09 region_01 cuts: gamma/e-/e+ = 1 um (reference set of the 5/25/50 um runs)", "1 um", "no region_01 printed", False, "report 'Production Cuts By Region'")
        else:
            vals = {k: v[2] for k, v in r1.items()}
            add("C09 region_01 cuts: gamma/e-/e+ = 1 um (reference set of the 5/25/50 um runs)", "1 um", {k: "%g %s" % (v[0], v[1]) for k, v in r1.items()},
                set(vals) == {"gamma", "electron", "positron"} and all(close(v, 1.0) for v in vals.values()), "report 'Production Cuts By Region'")
    if not R and not M:
        add("C08/C09 cuts", "reference set", "none", None, "no macro or report")
    if M or R:
        limit("C10 effective cut in the layers", "the report prints energy cuts only for the world default region (e.g. e- 120.07 keV in SiO2); a macro line '/phys/region/add layer region_01 N' creates regions literally named "
              "'layer region_01 N' (10 nm), so it is NOT known whether the layers use region_01 (1 um), those 10 nm regions or the world default (100 um): the effective cut in the layers is unverified for every run")
    # C11 histories, C12 incident
    h = (R or {}).get("histories") or (M or {}).get("histories")
    add("C11 number of primaries", REF_HIST, int(h) if h else None, (int(h) == REF_HIST) if h else None, "report 'particles fired'" if R else "macro /run/beamOn",
        "" if R else "macro gives the number requested, not the number completed")
    if R:
        add("C12 incident particle", "proton", R["particle"], R["particle"] == "proton", "report")
        add("C12 incident fluence (cm-2)", REF_FLUENCE, R["fluence_cm2"], close(R["fluence_cm2"], REF_FLUENCE, 1e-4) if R["fluence_cm2"] is not None else None, "report 'incident particle fluence'", "AP9 one-year total of the pipeline spectrum is 8.528879e9 cm-2")
        z = R["position_mm"][2] * 1e3 if R["position_mm"] else None
        front = -EXPECTED_TOTAL_UM[t] / 2
        add("C12 incident position z (um) at/just ahead of the front face", f"{front:.4f}", z, (abs(z - front) < 0.1) if z is not None else None, "report 'incident position'",
            "printed to 0.1 um (4 decimals of mm); x = y = 0")
    else:
        add("C12 incident particle/fluence/position", "proton, 8.5289e9, front face", "no report", None, "report absent")
    if M and "gps_direction" in M:
        add("C13 beam direction (macro /gps/direction)", (0.0, 0.0, 1.0), M["gps_direction"], M["gps_direction"] == (0.0, 0.0, 1.0), "macro", "normal incidence; the spectrum itself is defined in spenvis_gps.g4mac, which is not part of any export")
    elif "source.png" in S["shots"]:
        add("C13 beam direction", "parallel beam, 0 deg", "parallel beam, incident angle 0.0 deg", True, "screenshot source.png")
    else:
        note = "no macro or screenshot: the beam direction is not recorded"
        if "blocks" in S and R and R.get("fluence_cm2"):
            B_ = S["blocks"]
            f1 = float(B_[(B_.bdy == 1) & (B_.amn == 0) & (B_.amx == 90)].value.sum())
            b1 = float(B_[(B_.bdy == 1) & (B_.amn == 90) & (B_.amx == 180)].value.sum())
            note += (f"; the boundary-1 forward fluence {f1:.4e} equals the incident fluence {R['fluence_cm2']:.4e} (ratio {f1 / R['fluence_cm2']:.6f}) and the backward share is {b1 / f1 * 100:.4f} %, "
                     "consistent with a mono-directional normal beam (a spherical-isotropic source would give about a quarter); inferred, not verified")
        elif S["id"].startswith("T100"):
            note = "for 100 um: boundary-1 planar = omnidirectional bin by bin => mono-directional normal beam (inferred, RUN_RECORD_t100.md)"
        add("C13 beam direction", "normal incidence", "inferred only", None, "report/MLO data", note)
    limit("C14 source spectrum shape (AP9 integral-derived table, SHA fe999c37ffc621b3)", "the per-bin source spectrum / spenvis_gps.g4mac is not in any export; only the total incident fluence (report, C12) and, for 50 um planar, the first 10 table rows "
          "(screenshot, see source_spectrum_screenshot_check.csv) can be compared; for 100 um the shape is inferred from the data (RUN_RECORD_t100.md)")
    # C15 fluence settings
    if kind in ("planar", "omni"):
        if M and M.get("fluence_type"):
            ok = (M["fluence_type"] == "PLANAR" and sorted(M["fluence_boundaries"]) == [1, 4] and M["fluence_particles"] == ["proton"] and M.get("energy_mode") == "log" and M.get("energy_nbin") == 100
                  and close(M["energy_min_keV"], 10) and close(M["energy_max_keV"], 1e6) and M.get("angle") == "default")
            add("C15 fluence analysis: PLANAR, proton, boundaries 1 and 4, log 100 bins 10 keV-1 GeV, default angles", "as stated", {k: M.get(k) for k in ("fluence_type", "fluence_boundaries", "energy_nbin", "energy_min_keV", "energy_max_keV", "angle")}, ok, "macro")
        elif "analysis.png" in S["shots"]:
            add("C15 fluence analysis: PLANAR, proton, boundaries 1 and 4, log 100 bins 10 keV-1 GeV, default angles", "as stated", S["shots"]["analysis.png"], True, "screenshot analysis.png")
        elif "blocks" in S or (not S["native"] and S["id"].startswith("T100")):
            add("C15 fluence analysis settings", "planar/omni, boundaries 1 and 4, 100 log bins, 3 angle ranges", "blocks present: 100 bins, boundaries 1 and 4, angles 0-180/0-90/90-180", True, "scored .mlo blocks",
                "bin edges equal the pipeline grid (checked by src.ddd_compare.check_edges)")
        else:
            add("C15 fluence analysis settings", "as stated", "none", None, "no macro/screenshot")
    else:
        if M and M.get("dose_unit"):
            add("C16 dose analysis: unit rad, layers 1-7", "rad, 1-7", f"{M['dose_unit']}, {M['dose_layers']}", M["dose_unit"] == "rad" and M["dose_layers"] == list(range(1, 8)), "macro")
        elif "dose_analysis.png" in S["shots"]:
            add("C16 dose analysis: unit rad, layers 1-7", "rad, 1-7", S["shots"]["dose_analysis.png"], True, "screenshot dose_analysis.png")
        elif R:
            add("C16 dose analysis: unit rad, layers 1-7", "rad, 7 rows", f"{R['dose_units']}, {len(R['dose_rows'])} rows", R["dose_units"] == "rad" and len(R["dose_rows"]) == 7, "report")
    # C17..C20
    if R:
        add("C17 simulation time (s, informational)", "-", R["sim_time_s"], None, "report", "reported, not checked", info=True)
    if R and R["histories"]:
        add("C18 histories completed", REF_HIST, int(R["histories"]), int(R["histories"]) == REF_HIST, "report", "the report prints the number fired; finite errors confirm that results exist, not that every history terminated normally")
    else:
        add("C18 histories completed", REF_HIST, "no report", None, "report absent")
    if kind == "dose" and (O or R):
        d = O["rows"] if O is not None else R["dose_rows"].rename(columns={})
        rel_err = (d.error_rad / d.dose_rad).max()
        add("C19 statistical error of every layer dose below 1 %", "< 1 %", "%.3f %% worst" % (rel_err * 100), rel_err < 0.01, "dose table", "MULASSIS 'Error' is assumed to be the 1-sigma statistical error of the mean (not defined in the export)")
    add("C20 data provenance (informational; not a configuration check)", "documented", S.get("provenance", ""), None, "inventory", S.get("provenance_note", ""), info=True)
    limit("C21 boundary numbering", "the export records only FLU_BDY = 4; that boundary 4 is the perovskite entrance (boundary k+1 behind layer k) is the project's convention and is NOT stated in any file; a boundary-5 run would settle it")
    if kind == "planar" and not M:
        limit("C22 planar macro absent", "documentation limitation: no macro for this run; the configuration was assessed from the report, the MLO blocks and the screenshots (if any), not from the macro")
    return out


def classify(rows):
    st = [r[3] for r in rows]
    if any(r[0].startswith("C01 ") and r[3] == "FAIL" for r in rows):
        return "NO_RESULTS", "no result data"
    if "FAIL" in st:
        return "INCOMPATIBLE", "; ".join(r[0].split(" ")[0] + " failed" for r in rows if r[3] == "FAIL")
    if "NOT_VERIFIABLE" in st:
        return "PROVISIONAL", "; ".join(r[0].split(" ")[0] for r in rows if r[3] == "NOT_VERIFIABLE")
    return "VALIDATED", "all checks pass (LIMIT items remain, see configuration_validation.csv)"


# ------------------------------------------------------------------------------------------------------------------------------ MULASSIS fluence
def fluence_summary(blocks):
    """One row per (thickness, run, boundary, angle range): total per-bin fluence (sum of 'Value'), stat error (bins independent), mean energy; derived T/R on the forward boundary-4 row."""
    rows = []
    for (th, tm, kind, bdy, amn, amx), g in blocks.groupby(["thickness_um", "time", "kind", "bdy", "amn", "amx"]):
        rows.append(dict(thickness_um=int(th), run_stamp=mn.hhmmss(tm), kind=kind, boundary=int(bdy), angle_min_deg=amn, angle_max_deg=amx, n_bins=len(g),
                         total_fluence_cm2=float(g.value.sum()), stat_error_cm2=float(np.sqrt((g.error ** 2).sum())), mean_energy_MeV=float((g.value * g.emean_keV / 1e3).sum() / g.value.sum()) if g.value.sum() > 0 else np.nan,
                         source=g.source.iloc[0]))
    df = pd.DataFrame(rows)
    for (th, st, kind), g in df.groupby(["thickness_um", "run_stamp", "kind"]):
        def tot(b, a0, a1):
            r = g[(g.boundary == b) & np.isclose(g.angle_min_deg, a0) & np.isclose(g.angle_max_deg, a1)].iloc[0]
            return r.total_fluence_cm2, r.stat_error_cm2
        for b in (1, 4):
            tt, tf, tb = tot(b, 0, 180), tot(b, 0, 90), tot(b, 90, 180)
            for idx_ in g[g.boundary == b].index:
                df.loc[idx_, "forward_plus_backward_cm2"] = tf[0] + tb[0]
                df.loc[idx_, "total_minus_fb_rel"] = tt[0] / (tf[0] + tb[0]) - 1
        f1, f4 = tot(1, 0, 90), tot(4, 0, 90)
        T = f4[0] / f1[0]
        for idx_ in g[(g.boundary == 4) & np.isclose(g.angle_min_deg, 0) & np.isclose(g.angle_max_deg, 90)].index:
            df.loc[idx_, "T_forward_b4_over_b1"] = T
            df.loc[idx_, "T_stat_error"] = T * np.hypot(f4[1] / f4[0], f1[1] / f1[0])
            df.loc[idx_, "R_percent"] = (1 - T) * 100
    miss = [dict(thickness_um=t, run_stamp="", kind="planar", boundary=b, angle_min_deg=a0, angle_max_deg=a1, source=f"MISSING: no t{t:03d} planar .mlo/.mlr content (not provided)")
            for t in THICK if t not in set(df.thickness_um) for b in (1, 4) for a0, a1 in ((0, 180), (0, 90), (90, 180))]
    return pd.concat([df, pd.DataFrame(miss)], ignore_index=True)


# ------------------------------------------------------------------------------------------------------------------------------ CSDA
class Csda:
    def __init__(self, cfg, ppd=51200):
        self.cfg, self.ppd = cfg, ppd
        self.inc, self.sha, self.total_raw = dc.incident_spectrum(cfg)
        self.edges = self.inc.edges_MeV
        self.widths = np.diff(self.edges)
        self.centres = np.sqrt(self.edges[:-1] * self.edges[1:])
        self.phi_in_bin = self.inc.phi * self.widths                    # incident cm-2 per bin
        self.layers = [L["name"] for L in cfg["cell"]["layers"]]

    def run(self, t, ppd=None):
        c = copy.deepcopy(self.cfg)
        c["cell"]["layers"][0]["thickness_um"] = float(t)
        phi, rows, lost = transport.csda(self.inc, c["cell"]["layers"], c["cell"]["active_layer"], ppd or self.ppd)
        return dict(fluence_bin=phi * self.widths, dose_Gy={r["layer"] + "#" + str(i): r["dose_Gy"] for i, r in enumerate(rows)}, lost=float(lost["fluence_cm2"].sum()),
                    cutoff=transport.cutoff_MeV(self.inc, c["cell"]["layers"], c["cell"]["active_layer"]), dose_list=[r["dose_Gy"] for r in rows])


def mean_energy(f, e):
    return float((f * e).sum() / f.sum()) if f.sum() > 0 else np.nan


# ------------------------------------------------------------------------------------------------------------------------------ spectral comparison
def rebin(a, k):
    return np.asarray(a).reshape(-1, k).sum(axis=1)


def spectral_metrics(f_csda, f_mc, e_mc, centres, edges):
    """Per rebinning factor (conservative sums of neighbouring bins) and per energy region: MAE, RMSE (cm-2 per bin), normalised errors, relative errors, means."""
    rows = []
    for k in (1, 2, 4, 5, 10, 20):
        c, m, e = rebin(f_csda, k), rebin(f_mc, k), np.sqrt(rebin(e_mc ** 2, k))
        cen = np.sqrt(edges[:-1][::k] * edges[1:][k - 1::k])
        d = m - c
        both = (c > 0) & (m > 0)
        pos = c > 0
        rel_ = np.where(pos, d / np.where(pos, c, 1), np.nan)
        rows.append(dict(analysis="rebinned", rebin_factor=k, n_bins=len(c), MAE_cm2_per_bin=float(np.abs(d).mean()), RMSE_cm2_per_bin=float(np.sqrt((d ** 2).mean())),
                         normalised_L1=float(np.abs(d).sum() / c.sum()), normalised_RMSE=float(np.sqrt((d ** 2).sum()) / c.sum()),
                         mean_abs_rel_err_over_csda_bins=float(np.nanmean(np.abs(rel_))), max_abs_rel_err=float(np.nanmax(np.abs(rel_))),
                         bins_csda_zero_mc_nonzero=int(((c == 0) & (m > 0)).sum()), mc_fluence_in_csda_zero_bins_cm2=float(m[(c == 0)].sum()),
                         bins_mc_zero_csda_nonzero=int(((m == 0) & (c > 0)).sum()), bins_both_zero_excluded=int(((c == 0) & (m == 0)).sum()),
                         bins_used_for_relative=int(pos.sum()), mean_energy_csda_MeV=mean_energy(c, cen), mean_energy_mc_MeV=mean_energy(m, cen),
                         energy_weighted_csda_MeV_cm2=float((c * cen).sum()), energy_weighted_mc_MeV_cm2=float((m * cen).sum()),
                         total_csda_cm2=float(c.sum()), total_mc_cm2=float(m.sum()), delta_total_pct=float((m.sum() - c.sum()) / c.sum() * 100)))
    bounds = [0.01, 0.1, 1.0, 3.0, 5.0, 10.0, 30.0, 100.0, 1000.0]
    for lo, hi in zip(bounds[:-1], bounds[1:]):
        s = (centres >= lo) & (centres < hi)
        c, m = float(f_csda[s].sum()), float(f_mc[s].sum())
        sig = float(np.sqrt((e_mc[s] ** 2).sum()))
        rows.append(dict(analysis="region", region_lo_MeV=lo, region_hi_MeV=hi, n_bins=int(s.sum()), total_csda_cm2=c, total_mc_cm2=m,
                         delta_total_pct=((m - c) / c * 100) if c > 0 else np.nan, mc_stat_error_cm2=sig, z_sigma=((m - c) / sig) if sig > 0 else np.nan,
                         share_of_csda_total_pct=c / f_csda.sum() * 100, contribution_to_total_difference_pct=(m - c) / (f_mc.sum() - f_csda.sum()) * 100,
                         mean_energy_csda_MeV=mean_energy(f_csda[s], centres[s]), mean_energy_mc_MeV=mean_energy(f_mc[s], centres[s])))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------------------------------------------------------ main
def main():
    for d in (TAB, PROC, LOG, VR / "figures"):
        d.mkdir(parents=True, exist_ok=True)
    log = []
    cp = ROOT / "paper_stack.yaml"
    cfg = config.validate(yaml.safe_load(cp.read_text(encoding="utf-8")), cp.parent, require_damage=False)
    idx = native_index()
    # extracted copies of the zip members (originals untouched)
    for h in [x for v in idx.values() for x in v if x["zip"]]:
        tdir = PROC / "extracted_zips" / h["name"][:4]
        tdir.mkdir(parents=True, exist_ok=True)
        (tdir / h["name"]).write_bytes(read_record(h, binary=True))
    inv = inventory(idx)
    inv.to_csv(TAB / "simulation_inventory.csv", index=False)

    sims = build_sims(idx)
    cv_rows, cls_rows = [], []
    for sid, S in sims.items():
        roles = {k: provenance_of(v) for k, v in (S.get("sources") or {}).items()}
        if not roles and S["files"]:
            roles = {"files": provenance_of(S["files"][-1])}
        result_roles = {k: v for k, v in roles.items() if k != "macro"} or roles
        S["provenance_roles"] = roles
        S["provenance"] = next((o for o in PROV_ORDER if o in result_roles.values()), "NONE")
        S["provenance_note"] = RECOVERED_NOTE if S["provenance"] == "RECOVERED_ORIGINAL_OUTPUT_TEXT" else ""
        rows = checks(S, cfg)
        for r in rows:
            cv_rows.append(dict(simulation=sid, thickness_um=S["thickness_um"], quantity=S["kind"], check=r[0], expected=r[1], found=r[2], status=r[3], source=r[4], note=r[5]))
        c, why = classify(rows)
        S["class"], S["why"] = c, why
        stamp = mn.hhmmss(((S["mlo"] or {}).get("created")) or ((S["mlr"] or {}).get("created")) or "") or ""
        cls_rows.append(dict(simulation=sid, thickness_um=S["thickness_um"], quantity=S["kind"], created_stamp=stamp, user_stamp=S["user_stamp"] or "", result_data=S["data_ok"],
                             configuration_status=c, classification=c, reason=why, provenance=S["provenance"], provenance_roles=json.dumps(S["provenance_roles"]),
                             independently_authenticated=False, selected_sources=json.dumps(S.get("sources") or S["files"]),
                             n_pass=sum(r[3] == "PASS" for r in rows), n_fail=sum(r[3] == "FAIL" for r in rows), n_not_verifiable=sum(r[3] == "NOT_VERIFIABLE" for r in rows)))
    pd.DataFrame(cv_rows).to_csv(TAB / "configuration_validation.csv", index=False)
    cls = pd.DataFrame(cls_rows)
    cls.to_csv(TAB / "simulation_classification.csv", index=False)
    cls_of = {(r.thickness_um, r.quantity, r.created_stamp): r.classification for r in cls.itertuples()}

    # ---------------------------------------------------------------- dose
    layer_names = [L["name"] for L in cfg["cell"]["layers"]]
    drows = []

    def add_dose(t, sid, dtab, source):
        for i, r in enumerate(dtab.itertuples()):
            drows.append(dict(thickness_um=t, simulation=sid, classification=sims[sid]["class"], layer_index=int(r.layer), layer=layer_names[i], thickness_layer_um=float(r.thickness_um if hasattr(r, "thickness_um") else r.thickness_cm * 1e4),
                              density_g_cm3=r.density_g_cm3, dose_rad=r.dose_rad, error_rad=r.error_rad, dose_Gy=r.dose_rad * mn.RAD_TO_GY, error_Gy=r.error_rad * mn.RAD_TO_GY,
                              rel_stat_error_pct=r.error_rad / r.dose_rad * 100, equivalent_histories=(r.dose_rad / r.error_rad) ** 2, source=source))
    for t in (5, 25, 50):
        S = sims[f"T{t:03d}_dose"]
        add_dose(t, S["id"], S["mlo"]["rows"], S["files"][-1] if S["files"] else "")
    if "T100_dose" in sims:
        S = sims["T100_dose"]
        rows = S["mlo"]["rows"] if S["mlo"] else (S["mlr"] or {}).get("dose_rows")
        if rows is not None and len(rows) == 7:
            add_dose(100, S["id"], rows, S["sources"].get("mlo") or S["sources"]["mlr"])
    for sid in ("T100_dose_105737", "T100_dose_110218"):
        add_dose(100, sid, sims[sid]["mlr"]["dose_rows"], rel(PASTE) + " report " + sims[sid]["mlr"]["created"])
    dose = pd.DataFrame(drows)
    selected_dose = ["T005_dose", "T025_dose", "T050_dose", "T100_dose" if "T100_dose" in set(dose.simulation) else "T100_dose_105737"]
    dose["areal_density_layer_mg_cm2"] = dose.density_g_cm3 * dose.thickness_layer_um * 1e-4 * 1e3
    dose.to_csv(TAB / "mulassis_dose_summary.csv", index=False)

    # ---------------------------------------------------------------- CSDA (all four thicknesses; fine thickness scan)
    cs = Csda(cfg)
    inc_total = float(cs.phi_in_bin.sum())
    csda_runs = {t: cs.run(t) for t in THICK}
    ppd_spread = {t: {p: cs.run(t, p) for p in (6400, 12800, 204800)} for t in THICK}
    scen = dc.load_scenarios(NIEL_DIR, cs.centres)
    crow = []
    for t in THICK:
        r = csda_runs[t]
        f = r["fluence_bin"]
        crow.append(dict(thickness_um=t, incident_in_grid_cm2=inc_total, csda_forward_fluence_b4_cm2=float(f.sum()), transmission_T=float(f.sum() / inc_total), reduction_R_pct=float((1 - f.sum() / inc_total) * 100),
                         csda_cutoff_MeV=r["cutoff"], csda_fluence_arriving_below_grid_cm2=r["lost"], mean_energy_MeV=mean_energy(f, cs.centres), energy_weighted_fluence_MeV_cm2=float((f * cs.centres).sum()),
                         numerical_spread_fluence_rel=float(max(abs(ppd_spread[t][p]["fluence_bin"].sum() / f.sum() - 1) for p in ppd_spread[t])),
                         numerical_spread_perovskite_dose_rel=float(max(abs(ppd_spread[t][p]["dose_list"][3] / r["dose_list"][3] - 1) for p in ppd_spread[t])),
                         areal_density_coverglass_mg_cm2=2.2 * t * 1e-4 * 1e3, areal_density_stack_mg_cm2=sum(L["density_g_cm3"] * (t if i == 0 else L["thickness_um"]) * 1e-4 * 1e3 for i, L in enumerate(cfg["cell"]["layers"])),
                         **{f"ddd_{k}_MeV_g": dc.ddd(f, scen[k])[0] for k in dc.SCENARIOS}))
    csda_tab = pd.DataFrame(crow)
    csda_tab.to_csv(TAB / "csda_transmitted_summary.csv", index=False)
    spec = pd.DataFrame({"energy_lo_MeV": cs.edges[:-1], "energy_hi_MeV": cs.edges[1:], "energy_centre_MeV": cs.centres, "incident_fluence_per_bin_cm2": cs.phi_in_bin,
                         **{f"csda_b4_fluence_per_bin_cm2_t{t}um": csda_runs[t]["fluence_bin"] for t in THICK}})
    spec.to_csv(PROC / "csda_boundary4_spectra.csv", index=False, float_format="%.9e")

    # ---------------------------------------------------------------- dose comparison (MC vs CSDA per layer)
    cmp_rows = []
    for r in dose[dose.simulation.isin(selected_dose)].itertuples():
        t = r.thickness_um
        c = csda_runs[t]["dose_list"][r.layer_index - 1]
        spread = max(abs(ppd_spread[t][p]["dose_list"][r.layer_index - 1] / c - 1) for p in ppd_spread[t])
        cmp_rows.append(dict(thickness_um=t, quantity="dose_Gy", layer=r.layer, mc_value=r.dose_Gy, mc_stat_error=r.error_Gy, csda_value=c, delta_pct=(r.dose_Gy - c) / c * 100, ratio_mc_over_csda=r.dose_Gy / c,
                             delta_stat_pct=r.error_Gy / c * 100, csda_numerical_spread_rel=spread, mc_classification=r.classification,
                             stopping_model="Bethe fallback (built-in; unreliable below ~0.3 MeV)" if r.layer in ("perovskite", "MoS2", "FTO") else "NIST PSTAR table", source=r.source))
    historical = pd.read_csv(BLOCKS, comment="#").assign(thickness_um=100, source=rel(PASTE))
    frames = []
    mc_planar, planar_source, planar_class = {}, {}, {}
    for t in THICK:
        S = sims.get(f"T{t:03d}_planar", {})
        if "blocks" in S:
            b = S["blocks"].assign(thickness_um=t, source=S["sources"]["mlo"])
            st = mn.hhmmss(b.time.iloc[0])
            if t == 100:
                historical = historical[~((historical.kind == "planar") & historical.time.str.contains(st))]
            frames.append(b)
            mc_planar[t], planar_source[t], planar_class[t] = st, S["sources"]["mlo"], S["class"]
        elif t == 100:
            mc_planar[t], planar_source[t], planar_class[t] = "10:47:33", rel(PASTE), sims["T100_planar_104733"]["class"]
    for t in sorted(set(THICK) - set(mc_planar)):
        cmp_rows.append(dict(thickness_um=t, quantity="forward_fluence_b4_cm2", layer="boundary 4", mc_value=np.nan, mc_stat_error=np.nan, csda_value=float(csda_runs[t]["fluence_bin"].sum()), delta_pct=np.nan,
                             ratio_mc_over_csda=np.nan, delta_stat_pct=np.nan, csda_numerical_spread_rel=csda_tab.set_index("thickness_um").numerical_spread_fluence_rel[t], mc_classification="NO_RESULTS",
                             stopping_model="", source="MISSING: no planar MULASSIS file"))
    blocks = pd.concat([historical, *frames], ignore_index=True)
    fl = fluence_summary(blocks)
    fl.to_csv(TAB / "mulassis_fluence_summary.csv", index=False)

    def sel(t, st, kind, bdy, amn, amx):
        return dc.pick(blocks[blocks.thickness_um == t], st, kind, bdy, amn, amx)

    sm_all, mcs, mc_tot = [], {}, {}
    for t, st in mc_planar.items():
        bb = sel(t, st, "planar", 4, 0, 90)
        dc.check_edges(cs.edges, bb)
        f_m, e_m = bb.value.to_numpy(), bb.error.to_numpy()
        f_c = csda_runs[t]["fluence_bin"]
        mcs[t] = (f_m, e_m)
        tot_, err_ = float(f_m.sum()), float(np.sqrt((e_m ** 2).sum()))
        mc_tot[t] = (tot_, err_)
        cmp_rows.append(dict(thickness_um=t, quantity=f"forward_fluence_b4_cm2 (planar 0-90 deg, run {st})", layer="boundary 4", mc_value=tot_, mc_stat_error=err_, csda_value=float(f_c.sum()),
                             delta_pct=(tot_ - f_c.sum()) / f_c.sum() * 100, ratio_mc_over_csda=tot_ / f_c.sum(), delta_stat_pct=err_ / f_c.sum() * 100,
                             csda_numerical_spread_rel=csda_tab.set_index("thickness_um").numerical_spread_fluence_rel[t], mc_classification=planar_class[t],
                             stopping_model="", source=planar_source[t]))
        sm_t = spectral_metrics(f_c, f_m, e_m, cs.centres, cs.edges)
        sm_t.insert(0, "thickness_um", t)
        sm_t.insert(1, "mc_run", f"{st} planar b4 0-90 deg ({planar_class[t]})")
        sm_t["source"] = planar_source[t]
        sm_all.append(sm_t)
        pd.DataFrame({"energy_lo_MeV": cs.edges[:-1], "energy_hi_MeV": cs.edges[1:], "energy_centre_MeV": cs.centres, "csda_cm2_per_bin": f_c, "mc_fwd_cm2_per_bin": f_m, "mc_error_cm2_per_bin": e_m,
                      "mc_fwd_differential_cm2_MeV": f_m / cs.widths, "csda_differential_cm2_MeV": f_c / cs.widths,
                      "delta_pct": np.where(f_c > 0, (f_m - f_c) / np.where(f_c > 0, f_c, 1) * 100, np.nan), "z_sigma": np.where(e_m > 0, (f_m - f_c) / np.where(e_m > 0, e_m, 1), np.nan)}).to_csv(
            PROC / f"spectrum_{t}um_csda_vs_mulassis_per_bin.csv", index=False, float_format="%.9e")
    cmp_tab = pd.DataFrame(cmp_rows)
    cmp_tab.to_csv(TAB / "csda_mulassis_comparison.csv", index=False)
    pd.concat(sm_all, ignore_index=True).to_csv(TAB / "spectral_comparison_metrics.csv", index=False)
    f_mc, e_mc = mcs[100]
    f_csda = csda_runs[100]["fluence_bin"]
    mc_total, mc_err = mc_tot[100]
    tot_diff = f_mc.sum() - f_csda.sum()
    blocks[blocks.bdy == 4].to_csv(PROC / "mulassis_boundary4_spectra_all_runs.csv", index=False)       # all runs, both thicknesses

    # cut-sensitivity probe (100 um): the two planar runs that differ only in region cuts
    archived = pd.read_csv(BLOCKS, comment="#")
    a, b = (dc.pick(archived, stamp, "planar", 4, 0, 90) for stamp in ("10:47:33", "10:41:57"))
    probe = dict(total_1047=float(a.value.sum()), total_1041=float(b.value.sum()), err_1047=float(np.sqrt((a.error ** 2).sum())), err_1041=float(np.sqrt((b.error ** 2).sum())))
    probe["delta_pct"] = (probe["total_1041"] - probe["total_1047"]) / probe["total_1047"] * 100
    probe["z"] = (probe["total_1041"] - probe["total_1047"]) / np.hypot(probe["err_1047"], probe["err_1041"])
    probe["identical_bins"] = bool(np.array_equal(a.value.to_numpy(), b.value.to_numpy()))
    o = sel(100, "11:11:24", "omni", 4, 0, 90)
    probe["omni_fwd_total"] = float(o.value.sum())
    probe["omni_over_planar_fwd"] = probe["omni_fwd_total"] / probe["total_1047"]
    probe["dose_10nm_equals_10Ang"] = bool(sims["T100_dose_105737"]["mlr"]["dose_rows"].dose_rad.equals(sims["T100_dose_110218"]["mlr"]["dose_rows"].dose_rad))

    # DDD per thickness; MULASSIS planar forward b4 at 50 and 100 um (omnidirectional 100 um for reference only)
    ddd_rows = []
    for t in THICK:
        for k in dc.SCENARIOS:
            d, _ = dc.ddd(csda_runs[t]["fluence_bin"], scen[k])
            ddd_rows.append(dict(thickness_um=t, method="CSDA", scenario=k, quantity="DDD_MeV_g (perovskite entrance spectrum x SR-NIEL at bin centre)", value=d, stat_error=np.nan, flux_kind="planar forward = omni (normal beam)",
                                 classification="model", note="NIEL = perovskite SR-NIEL tables of diagnostics/srniel; no degradation or Ed data invented"))
    for t, st in mc_planar.items():
        for k in dc.SCENARIOS:
            d, sg = dc.ddd(mcs[t][0], scen[k], mcs[t][1])
            ddd_rows.append(dict(thickness_um=t, method="MULASSIS", scenario=k, quantity=f"DDD_MeV_g (planar forward 0-90, run {st})", value=d, stat_error=sg, flux_kind="planar forward",
                                 classification=planar_class[t], note=planar_source[t]))
    for k in dc.SCENARIOS:
        d2, s2 = dc.ddd(o.value.to_numpy(), scen[k], o.error.to_numpy())
        ddd_rows.append(dict(thickness_um=100, method="MULASSIS", scenario=k, quantity="DDD_MeV_g (OMNIDIRECTIONAL forward 0-90, run 11:11:24)", value=d2, stat_error=s2, flux_kind="omnidirectional forward (1/|cos| weighted)",
                             classification=cls_of[(100, "omni", "11:11:24")], note="different quantity: do not compare with planar"))
    ddd_tab = pd.DataFrame(ddd_rows)
    ddd_tab.to_csv(TAB / "ddd_summary.csv", index=False)

    # ---------------------------------------------------------------- dose vs thickness trends (perovskite) and areal density
    pv = dose[(dose.layer == "perovskite") & dose.simulation.isin(selected_dose)].sort_values("thickness_um").reset_index(drop=True)
    trend = pv[["thickness_um", "simulation", "classification", "dose_Gy", "error_Gy", "rel_stat_error_pct"]].copy()
    trend["csda_dose_Gy"] = [csda_runs[t]["dose_list"][3] for t in trend.thickness_um]
    trend["areal_density_coverglass_mg_cm2"] = 2.2 * trend.thickness_um * 0.1
    trend["mass_per_area_coverglass_kg_m2"] = trend.areal_density_coverglass_mg_cm2 * 1e-3 * 10
    d5 = trend.dose_Gy.iloc[0]
    trend["mc_reduction_vs_5um_pct"] = (1 - trend.dose_Gy / d5) * 100
    trend["mc_ratio_to_previous"] = trend.dose_Gy / trend.dose_Gy.shift(1)
    prev_err = trend.error_Gy.shift(1)
    trend["mc_ratio_to_previous_stat_error"] = trend.mc_ratio_to_previous * np.hypot(trend.error_Gy / trend.dose_Gy, prev_err / trend.dose_Gy.shift(1))
    trend["csda_ratio_to_previous"] = trend.csda_dose_Gy / trend.csda_dose_Gy.shift(1)
    trend.to_csv(TAB / "perovskite_dose_vs_thickness.csv", index=False)

    # threshold-sensitivity of the minimum tested thickness (HYPOTHETICAL perovskite dose limits; no justified criterion exists)
    limits = [10, 15, 20, 25, 30, 40, 50, 75, 100, 125]
    fine_t = np.geomspace(0.5, max(THICK), 90)
    fine = pd.DataFrame({"thickness_um": fine_t, "csda_perovskite_dose_Gy": [cs.run(t, 12800)["dose_list"][3] for t in fine_t], "csda_b4_fluence_cm2": [cs.run(t, 12800)["fluence_bin"].sum() for t in fine_t]})
    fine["areal_density_coverglass_mg_cm2"] = 2.2 * fine.thickness_um * 0.1
    fine.to_csv(PROC / "csda_fine_thickness_scan.csv", index=False)
    t3 = trend[trend.thickness_um < 100]
    # CSDA-side inversion: the CSDA coverglass thickness that reproduces the MULASSIS perovskite dose measured at each tested thickness (no MULASSIS value is inferred)
    inv_ = fine.sort_values("csda_perovskite_dose_Gy")
    trend["csda_thickness_reproducing_mc_dose_um"] = [float(np.exp(np.interp(np.log(d), np.log(inv_.csda_perovskite_dose_Gy), np.log(inv_.thickness_um), left=np.nan, right=np.nan))) for d in trend.dose_Gy]
    trend["equivalent_thickness_ratio_csda_over_tested"] = trend.csda_thickness_reproducing_mc_dose_um / trend.thickness_um
    trend.to_csv(TAB / "perovskite_dose_vs_thickness.csv", index=False)

    def mint(col, rows, L):
        ok = rows[rows[col] <= L]
        return float(ok.thickness_um.min()) if len(ok) else np.nan

    def same(a, b):
        return (a == b) or (np.isnan(a) and np.isnan(b))

    ms = []
    for L in limits:
        cont = np.nan
        ok_f = fine[fine.csda_perovskite_dose_Gy <= L]
        if len(ok_f) and int(ok_f.index[0]) > 0:
            j = int(ok_f.index[0])
            x0, x1, y0, y1 = fine.thickness_um[j - 1], fine.thickness_um[j], fine.csda_perovskite_dose_Gy[j - 1], fine.csda_perovskite_dose_Gy[j]
            cont = float(np.exp(np.interp(np.log(L), [np.log(y1), np.log(y0)], [np.log(x1), np.log(x0)])))
        c3, m3, c4, m4 = mint("csda_dose_Gy", t3, L), mint("dose_Gy", t3, L), mint("csda_dose_Gy", trend, L), mint("dose_Gy", trend, L)
        ms.append(dict(dose_limit_Gy_HYPOTHETICAL=L, csda_min_um_among_5_25_50=c3, mulassis_min_um_among_5_25_50=m3, agree_among_5_25_50=same(c3, m3),
                       csda_min_um_among_5_25_50_100=c4, mulassis_min_um_among_5_25_50_100_flagged=m4, agree_among_5_25_50_100=same(c4, m4),
                       csda_continuous_crossing_um=cont, mulassis_continuous_crossing_um="not determined (no interpolation between MULASSIS points is made)"))
    thr = pd.DataFrame(ms)
    thr.to_csv(TAB / "minimum_thickness_threshold_sensitivity.csv", index=False)
    win = []
    for r in trend.itertuples():
        lo, hi = sorted([r.dose_Gy, r.csda_dose_Gy])
        win.append(dict(thickness_um=r.thickness_um, mc_dose_Gy=r.dose_Gy, csda_dose_Gy=r.csda_dose_Gy, disagreement_window_Gy=f"{lo:.2f} - {hi:.2f}", window_width_pct_of_mc=(hi - lo) / r.dose_Gy * 100,
                        note="a dose limit inside this window passes this thickness in one method and fails it in the other"))
    pd.DataFrame(win).to_csv(TAB / "decision_disagreement_windows.csv", index=False)

    # ---------------------------------------------------------------- where does the perovskite-dose gap come from? (no change to the CSDA model)
    # The unmodified CSDA energy-loss model of the perovskite layer is applied (a) to the CSDA entrance spectrum (self-check) and (b) to the MULASSIS boundary-4 forward spectrum.
    # (b) vs (a) = effect of the transmitted SPECTRUM alone; MULASSIS dose vs (b) = what the layer-physics difference (stopping model, secondaries, angle, local deposition) must explain.
    pl = next(L for L in cfg["cell"]["layers"] if L["name"] == cfg["cell"]["active_layer"])
    pl_model, pl_areal = materials.layer_model(pl), pl["density_g_cm3"] * pl["thickness_um"] * 1e-4

    def layer_dose_from_spectrum(f_bin, nsub=64):
        Es, Ns = [], []
        for lo, hi, f in zip(cs.edges[:-1], cs.edges[1:], f_bin):
            if f > 0:
                e = np.geomspace(lo, hi, nsub + 1)
                Es.append(np.sqrt(e[:-1] * e[1:]))
                Ns.append(np.full(nsub, f / nsub))
        E, N = np.concatenate(Es), np.concatenate(Ns)
        return damage.tid_gy(N, E - materials.slab_exit(E, pl_model, pl_areal), pl_areal)

    dec = []
    for t in sorted(mc_planar):
        d_cs = csda_runs[t]["dose_list"][3]
        d_self = layer_dose_from_spectrum(csda_runs[t]["fluence_bin"])
        d_mcs = layer_dose_from_spectrum(mcs[t][0])
        d_mc = dict(zip(trend.thickness_um, trend.dose_Gy))[t]
        dec.append(dict(thickness_um=t, mc_dose_classification=dict(zip(trend.thickness_um, trend.classification))[t], mc_dose_Gy=d_mc, csda_dose_Gy=d_cs, csda_layer_model_on_csda_entrance_spectrum_Gy=d_self, csda_layer_model_on_mc_entrance_spectrum_Gy=d_mcs,
                        selfcheck_vs_csda_pct=(d_self - d_cs) / d_cs * 100, total_gap_mc_vs_csda_pct=(d_mc - d_cs) / d_cs * 100,
                        spectrum_effect_pct=(d_mcs - d_self) / d_self * 100, remaining_layer_physics_gap_pct=(d_mc - d_mcs) / d_mcs * 100,
                        note="spectrum_effect: CSDA layer model, MULASSIS boundary-4 forward spectrum vs CSDA spectrum; remaining gap: MULASSIS dose vs CSDA layer model on the MULASSIS spectrum (stopping model, secondaries, oblique path lengths, local deposition)"))
    pd.DataFrame(dec).to_csv(TAB / "perovskite_dose_decomposition.csv", index=False)

    # ---------------------------------------------------------------- transmission: the MULASSIS denominator is the MEASURED boundary-1 forward fluence
    trows = []
    for t in sorted(mc_planar):
        sel_ = fl[(fl.thickness_um == t) & (fl.kind == "planar") & (fl.run_stamp == mc_planar[t]) & np.isclose(fl.angle_min_deg, 0) & np.isclose(fl.angle_max_deg, 90)]
        r1, r4 = sel_[sel_.boundary == 1].iloc[0], sel_[sel_.boundary == 4].iloc[0]
        T_mc = r4.total_fluence_cm2 / r1.total_fluence_cm2
        T_cs = float(csda_runs[t]["fluence_bin"].sum() / inc_total)
        trows.append(dict(thickness_um=t, mc_run=mc_planar[t], mc_phi1_fwd_cm2=r1.total_fluence_cm2, mc_phi4_fwd_cm2=r4.total_fluence_cm2, T_mc=T_mc,
                          T_mc_stat=T_mc * np.hypot(r4.stat_error_cm2 / r4.total_fluence_cm2, r1.stat_error_cm2 / r1.total_fluence_cm2), R_mc_pct=(1 - T_mc) * 100,
                          csda_phi_in_cm2=inc_total, csda_phi4_fwd_cm2=float(csda_runs[t]["fluence_bin"].sum()), T_csda=T_cs, R_csda_pct=(1 - T_cs) * 100,
                          delta_T_percentage_points=(T_mc - T_cs) * 100, delta_R_percentage_points=((1 - T_mc) - (1 - T_cs)) * 100,
                          delta_phi4_pct_vs_csda=(r4.total_fluence_cm2 - csda_runs[t]["fluence_bin"].sum()) / csda_runs[t]["fluence_bin"].sum() * 100, provenance=sims.get(f"T{t:03d}_planar", {}).get("provenance", "PASTED_SESSION_TEXT"),
                          classification=planar_class[t], note="T_mc_stat treats the two totals as independent (they are correlated: boundary 4 is a subset of the incident sample), so it is an upper bound"))
    pd.DataFrame(trows).to_csv(TAB / "transmission_comparison.csv", index=False)

    # ---------------------------------------------------------------- exact ranges of HYPOTHETICAL dose limits where the two methods pick the same / a different tested thickness
    D_mc, D_cs = dict(zip(trend.thickness_um, trend.dose_Gy)), dict(zip(trend.thickness_um, trend.csda_dose_Gy))
    rng_rows = []
    for name, ts in (("tested set {5, 25, 50} um (primary; the cut-incompatible 100 um dose is excluded)", [5, 25, 50]), ("tested set {5, 25, 50, 100} um (100 um dose is cut-flagged: diagnostic only)", [5, 25, 50, 100])):
        bps = sorted({D_mc[t] for t in ts} | {D_cs[t] for t in ts})
        edges_ = [0.0] + bps + [np.inf]
        for lo, hi in zip(edges_[:-1], edges_[1:]):
            pick = lambda D: next((t for t in ts if D[t] <= lo), np.nan)  # noqa: E731
            c_, m_ = pick(D_cs), pick(D_mc)
            rng_rows.append(dict(tested_set=name, limit_from_Gy_inclusive=lo, limit_to_Gy_exclusive=hi, csda_selects_um=c_, mulassis_selects_um=m_,
                                 agree=bool((c_ == m_) or (np.isnan(c_) and np.isnan(m_))), note="HYPOTHETICAL dose limit on the perovskite layer; not a material tolerance"))
    pd.DataFrame(rng_rows).to_csv(TAB / "decision_agreement_ranges.csv", index=False)

    # ---------------------------------------------------------------- user-supplied numbers vs traceable files
    uc = []
    for t in (5, 25, 50):
        S = sims[f"T{t:03d}_dose"]
        pr = S["mlo"]["rows"].iloc[3]
        uc.append(dict(quantity="perovskite dose Gy", thickness_um=t, user_value=USER_PRELIM["perovskite_dose_Gy"][t], traceable_value=pr.dose_rad * 0.01, source=S["files"][-1] if S["files"] else "", status="MATCHES native dose .mlo (rad x 0.01)"
                       if close(USER_PRELIM["perovskite_dose_Gy"][t], pr.dose_rad * 0.01, 1e-6) else "DIFFERS"))
        uc.append(dict(quantity="perovskite dose rad (value, error)", thickness_um=t, user_value=str(USER_PRELIM["perovskite_dose_rad"][t]), traceable_value=f"({pr.dose_rad:.7g}, {pr.error_rad:.7g})", source=S["files"][-1] if S["files"] else "",
                       status="MATCHES native dose .mlo" if close(USER_PRELIM["perovskite_dose_rad"][t][0], pr.dose_rad, 1e-6) and close(USER_PRELIM["perovskite_dose_rad"][t][1], pr.error_rad, 1e-6) else "DIFFERS"))
        uc.append(dict(quantity="CSDA forward fluence cm-2", thickness_um=t, user_value=USER_PRELIM["csda_forward_fluence_cm2"][t], traceable_value=csda_runs[t]["fluence_bin"].sum(), source="recomputed here (ppd 51200)",
                       status="agrees within 3-digit rounding" if abs(USER_PRELIM["csda_forward_fluence_cm2"][t] / csda_runs[t]["fluence_bin"].sum() - 1) < 2e-3 else "DIFFERS"))
        if t in mc_tot:
            uc.append(dict(quantity="'preliminary MULASSIS' forward fluence cm-2", thickness_um=t, user_value=USER_PRELIM["preliminary_mc_forward_fluence_cm2"][t], traceable_value=mc_tot[t][0], source=planar_source[t],
                           status="MATCHES selected planar MLO" if close(USER_PRELIM["preliminary_mc_forward_fluence_cm2"][t], mc_tot[t][0], 1e-6) else "DIFFERS"))
        else:
            uc.append(dict(quantity="'preliminary MULASSIS' forward fluence cm-2", thickness_um=t, user_value=USER_PRELIM["preliminary_mc_forward_fluence_cm2"][t], traceable_value=np.nan, source=f"none: t{t:03d}_planar_mlo/mlr missing",
                           status="UNVERIFIED, NOT USED in any table or figure"))
    uc.append(dict(quantity="MULASSIS forward fluence cm-2 (existing evidence, not user-supplied)", thickness_um=100, user_value="retrieve from existing evidence", traceable_value=mc_tot[100][0], source=planar_source[100],
                   status="RETRIEVED from pasted session text (run 10:47:33); provisional"))
    p100 = dose[(dose.layer == "perovskite") & (dose.thickness_um == 100) & (dose.simulation == selected_dose[-1])]
    uc.append(dict(quantity="perovskite dose Gy (existing evidence)", thickness_um=100, user_value="incompatible", traceable_value=float(p100.dose_Gy.iloc[0]), source=p100.source.iloc[0],
                   status="INCOMPATIBLE (region_01 10 nm vs 1 um): shown, never used in the primary selection"))
    ucd = pd.DataFrame(uc)
    ucd["rel_diff_traceable_vs_user"] = pd.to_numeric(ucd.traceable_value, errors="coerce") / pd.to_numeric(ucd.user_value, errors="coerce") - 1
    ucd.to_csv(TAB / "user_supplied_values_check.csv", index=False)

    # ---------------------------------------------------------------- source-spectrum screenshot check (informational)
    scr = [(0.1, 1.201213704e10), (0.1061009227, 1.201213704e10), (0.1190471933, 1.052115079e10), (0.1335731478, 9.215230689e9), (0.1498715369, 8.071405720e9), (0.1681586301, 7.069556095e9),
           (0.1886770863, 6.192059367e9), (0.2116991727, 9.730048701e9), (0.2375303785, 8.481210286e9), (0.2665134681, 7.322792901e9)]
    pd.DataFrame([dict(energy_MeV=e, screenshot_diff_fluence_cm2_MeV=v, pipeline_csda_inc_diff_fluence_cm2_MeV=float(np.interp(e, cs.centres, cs.inc.phi)),
                   ratio=(v / float(np.interp(e, cs.centres, cs.inc.phi))) if e > cs.centres[cs.inc.phi > 0][0] else np.nan,
                   note="" if e > cs.centres[cs.inc.phi > 0][0] else "at/below the first non-zero pipeline bin centre: not comparable (interpolation edge)") for e, v in scr]).to_csv(
        TAB / "source_spectrum_screenshot_check.csv", index=False)

    res = dict(probe=probe, incident_in_grid_cm2=inc_total, csda_sha=cs.sha, ppd=cs.ppd, mc_fwd_b4_total_100um=mc_total, mc_fwd_b4_err_100um=mc_err, mc_fwd_b4_total_50um=mc_tot[50][0], mc_fwd_b4_err_50um=mc_tot[50][1], tot_diff=float(tot_diff),
               classes={k: v for k, v in zip(cls.simulation, cls.classification)})
    (PROC / "results.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    log.append("run finished; tables in " + rel(TAB))
    (LOG / "run_validation.log").write_text("\n".join(log) + "\n" + cls.to_string() + "\n", encoding="utf-8")
    print(cls.to_string())
    print(json.dumps(probe, indent=1, default=float))


if __name__ == "__main__":
    main()
