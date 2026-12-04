"""Parsers for the native SPENVIS/MULASSIS text files used by the validation workflow (macro, report .mlr, dose .mlo) plus unit helpers.
Pure functions, no file writing. Planar/omnidirectional FLUENCE .mlo blocks are parsed by `src.ddd_compare.parse_mlo` (already tested); only the
dose-analysis .mlo, the macro and the report are parsed here.

Units kept exactly as printed: dose in rad (1 rad = 0.01 Gy), thickness converted to um, density in g/cm3, cuts as printed strings plus um."""
import re

import pandas as pd

UNIT_UM = {"um": 1.0, "u": 1.0, "nm": 1e-3, "mm": 1e3, "cm": 1e4, "Ang": 1e-4, "m": 1e6}
NUM = r"[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?"
RAD_TO_GY = 0.01


def to_um(value, unit):
    return float(value) * UNIT_UM[unit]


# ------------------------------------------------------------------------------------------------------------------------------ dose .mlo
def parse_dose_mlo(text):
    """Dose-analysis .mlo text -> dict(created, tag, geant4, title, rows=DataFrame[layer, thickness_cm, density_g_cm3, dose_rad, error_rad], ended)."""
    t = text.replace("\r", "")
    out = {"title": None, "tag": None, "geant4": None, "created": None, "ended": "'End of File'" in t}
    m = re.search(r"^'(DOSE ANALYSIS)'", t, re.M)
    out["title"] = m.group(1) if m else None
    for key, pat in (("tag", r"^'MULASSIS (tag [^']+)'"), ("geant4", r"^'(geant4-[^']+)'"), ("created", r"^'File Created:\s*([^']+)'")):
        m = re.search(pat, t, re.M)
        out[key] = m.group(1).strip() if m else None
    rows = []
    for ln in t.split("\n"):
        p = [s.strip() for s in ln.split(",")]
        if len(p) == 5 and re.fullmatch(r"\d+", p[0]) and all(re.fullmatch(NUM, s) for s in p[1:]):
            rows.append([int(p[0])] + [float(s) for s in p[1:]])
    out["rows"] = pd.DataFrame(rows, columns=["layer", "thickness_cm", "density_g_cm3", "dose_rad", "error_rad"])
    return out


# ------------------------------------------------------------------------------------------------------------------------------ macro
def parse_macro(text):
    """SPENVIS-generated MULASSIS macro -> dict of everything the validation checks (layers, materials, analysis, physics, cuts, histories)."""
    t = text.replace("\r", "")
    out = {"materials": {}, "layers": [], "fluence_boundaries": [], "fluence_particles": [], "dose_layers": [], "global_cuts_um": {}, "region_cuts_um": {}}
    for ln in t.split("\n"):
        s = ln.split()
        if not s or s[0].startswith("#"):
            continue
        c = s[0]
        if c == "/geometry/material/add":
            out["materials"][s[1]] = float(s[3])
        elif c == "/geometry/layer/add":
            out["layers"].append({"index": int(s[1]), "material": s[2], "n_sublayers": int(s[3]), "thickness_um": to_um(s[4], s[5])})
        elif c == "/geometry/layer/shape":
            out["shape"] = s[1]
        elif c == "/analysis/fluence/type":
            out["fluence_type"] = s[1]
        elif c == "/analysis/fluence/add":
            out["fluence_boundaries"].append(int(s[1]))
        elif c == "/analysis/fluence/particle/add":
            out["fluence_particles"].append(s[1])
        elif c == "/analysis/fluence/unit":
            out["fluence_unit"] = s[1]
        elif c == "/analysis/fluence/energy/mode":
            out["energy_mode"] = s[1]
        elif c == "/analysis/fluence/energy/nbin":
            out["energy_nbin"] = int(s[1])
        elif c in ("/analysis/fluence/energy/min", "/analysis/fluence/energy/max"):
            out["energy_" + c.rsplit("/", 1)[1] + "_keV"] = float(s[1]) * {"keV": 1.0, "MeV": 1e3, "GeV": 1e6, "eV": 1e-3}[s[2]]
        elif c == "/analysis/fluence/angle/default":
            out["angle"] = "default"
        elif c == "/analysis/dose/add":
            out["dose_layers"].append(int(s[1]))
        elif c == "/analysis/dose/unit":
            out["dose_unit"] = s[1]
        elif c == "/phys/scenario":
            out["scenario"] = s[1]
        elif c.startswith("/phys/cuts/global/"):
            out["global_cuts_um"][c.rsplit("/", 1)[1]] = to_um(s[1], s[2])
        elif c == "/phys/cuts/region/setcut":
            out["region_cuts_um"].setdefault(s[1], {})["default"] = to_um(s[2], s[3])
        elif c == "/phys/cuts/region/cutperparticle":
            out["region_cuts_um"].setdefault(s[1], {})[s[2]] = to_um(s[3], s[4])
        elif c == "/run/beamOn":
            out["histories"] = int(float(s[1]))
        elif c == "/run/cputime":
            out["cputime_limit_s"] = float(s[1])
        elif c == "/gps/direction":
            out["gps_direction"] = tuple(float(x) for x in s[1:4])
        elif c == "/control/execute":
            out["gps_macro_referenced"] = s[1]
    out["total_thickness_um"] = sum(L["thickness_um"] for L in out["layers"])
    return out


# ------------------------------------------------------------------------------------------------------------------------------ report .mlr
_HDR = "MULTI-LAYER SHIELDING SIMULATION SOFTWARE (MULASSIS)"


def split_reports(text):
    """A pasted text that contains several reports -> one chunk per report (each starts at the program banner)."""
    parts = text.replace("\r", "").split(_HDR)
    return [_HDR + p for p in parts[1:]]


def parse_mlr(text):
    """MULASSIS report text -> dict: version, created, geant4, materials{name: g/cm3}, geometry rows, scenario, default cut string, region cuts (as printed,
    um), world-default-region energy cuts, incident particle/position/histories/fluence, dose table (rad) and simulation time. Fields that are absent are None."""
    t = text.replace("\r", "")

    def one(pat, cast=str, flags=re.M):
        m = re.search(pat, t, flags)
        return cast(m.group(1).strip()) if m else None

    out = {"version": one(r"^MULASSIS version\s*:\s*(.+)$"), "created": one(r"^File creation date & time\s*:?\s*(.+)$"), "geant4": one(r"(geant4-[\w-]+)"),
           "scenario": one(r"^Simulation scenario\s*:\s*(\S+)"), "default_cut": one(r"^Applied default cuts:\s*(.+)$"), "particle": one(r"^The incident particle type:\s*(\S+)"),
           "histories": one(r"^The number of particles fired is:\s*(" + NUM + ")", float), "fluence_cm2": one(r"^The incident particle fluence:\s*(" + NUM + ")", float),
           "sim_time_s": one(r"^Simulation time:\s*(" + NUM + ")", float)}
    m = re.search(r"^The incident position is:\s*\(([^)]*)\)\s*(\w+)", t, re.M)
    out["position_mm"] = tuple(float(x) for x in m.group(1).split(",")) if m and m.group(2) == "mm" else None
    out["materials"] = {m.group(1): float(m.group(2)) * (1e-3 if m.group(3) == "kg/m3" else 1.0)
                        for m in re.finditer(r"^ Material:\s+(\S+)\s+density:\s*(" + NUM + r")\s*(g/cm3|kg/m3)", t, re.M)}
    geo = []
    for m in re.finditer(r"^\s*(\d+)\s+(Layer-\d+)\s+(-?" + NUM + r")\s*u?m?\s+(" + NUM + r")\s*(um|nm|mm|cm|Ang)\s+(\S+)\s*$", t, re.M):
        geo.append({"phyvol": int(m.group(1)), "name": m.group(2), "thickness_um": to_um(m.group(4), m.group(5)), "material": m.group(6)})
    out["geometry"] = geo
    regs, cur = {}, None
    for ln in t.split("\n"):
        m = re.match(r"^ Region:\s*(.+?)\s*$", ln)
        if m:
            cur = m.group(1)
            regs[cur] = {}
            continue
        m = re.match(r"^\s+(Gamma|Electron|Positron)CutLength\s*:\s*(" + NUM + r")\s*(um|nm|mm|cm|Ang)\s*$", ln)
        if m and cur:
            regs[cur][m.group(1).lower()] = (float(m.group(2)), m.group(3), to_um(m.group(2), m.group(3)))
    out["regions"] = regs
    ecut, mat = {}, None
    world = t.split(" Region: DefaultRegionForTheWorld", 1)[-1].split(" Region: DefaultRegionForParallelWorld", 1)[0]
    for ln in world.split("\n"):
        m = re.match(r"^\s+in (\S+):\s*$", ln)
        if m:
            mat = m.group(1)
            continue
        m = re.match(r"^\s+gamma ([\d.]+) (\w?eV)\s+e- ([\d.]+) (\w?eV)\s+e\+ ([\d.]+) (\w?eV)", ln)
        if m and mat:
            f = {"eV": 1e-3, "keV": 1.0, "MeV": 1e3}
            ecut[mat] = {"gamma_keV": float(m.group(1)) * f[m.group(2)], "e-_keV": float(m.group(3)) * f[m.group(4)], "e+_keV": float(m.group(5)) * f[m.group(6)]}
    out["world_energy_cuts"] = ecut
    rows = []
    for m in re.finditer(r"^\s+(\d+)\s+(" + NUM + r")\s*(um|nm|mm|cm|Ang)\s+(" + NUM + r")\s*g/cm3\s+(" + NUM + r")\s+(" + NUM + r")\s*$", t, re.M):
        rows.append({"layer": int(m.group(1)), "thickness_um": to_um(m.group(2), m.group(3)), "density_g_cm3": float(m.group(4)), "dose_rad": float(m.group(5)), "error_rad": float(m.group(6))})
    out["dose_rows"] = pd.DataFrame(rows)
    m = re.search(r"^Dose units\s*=\s*(\w+)", t, re.M)
    out["dose_units"] = m.group(1) if m else None
    return out


def hhmmss(created):
    """'Thu Dec  3 15:23:31 2026' -> '15:23:31'."""
    m = re.search(r"(\d\d:\d\d:\d\d)", created or "")
    return m.group(1) if m else None
