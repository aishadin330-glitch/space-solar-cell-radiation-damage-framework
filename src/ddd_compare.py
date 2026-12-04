"""Transport-only comparison of the displacement damage dose (DDD) from the built-in CSDA model and from MULASSIS fluence scored at the entrance
of the active layer, folded with the SAME NIEL tables on the SAME energy bins. No degradation curve, BOL power or requirement is used.

    python -m src.ddd_compare --parse-mulassis-text PASTED_MLR_MLO.txt --inputs-dir DIR      # once: text of .mlr/.mlo files -> DIR/mulassis_blocks.csv + mulassis_reports.json
    python -m src.ddd_compare paper_stack.yaml --inputs-dir DIR --niel-dir diagnostics/srniel --out-dir OUT
    python -m src.ddd_compare paper_stack.yaml --inputs-dir DIR --write-import MULASSIS_DIR      # importer files for `python -m src.benchmark ... --mulassis-dir MULASSIS_DIR`

Units: fluence cm^-2 (PER BIN as MULASSIS 'Value'), energy MeV, NIEL MeV cm^2/g, DDD MeV/g. MULASSIS bins are used as delivered (identical edges to the
pipeline grid, checked): nothing is rebinned, so per-bin fluence is conserved exactly. Statistical uncertainty (MULASSIS 'Error', bins taken as
independent), numerical variation (built-in incident-energy sampling) and threshold/hadronic scenarios are reported separately, never combined."""
import argparse
import copy
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.special import ndtr

from . import config, materials, niel, plots, spectrum, transport
from .model import Spectrum
from .run_pipeline import _sha, prepare_spectrum

MAT_ALIASES = {"Silicon_dioxide": "SiO2", "Gold": "Au", "Graphene": "graphene", "FTO_Approx": "FTO"}  # MULASSIS material name -> config material
UNIT_UM = {"um": 1.0, "u": 1.0, "nm": 1e-3, "mm": 1e3, "cm": 1e4, "Ang": 1e-4, "m": 1e6}
DENSITY_G_CM3 = {"g/cm3": 1.0, "kg/m3": 1e-3, "mg/cm3": 1e-3}

THRESHOLDS = {"srim": "SRIM-based thresholds (C 28, H 10, N 28, S 25, Pb 25, I 25 eV)",
              "aimd": "AIMD-based thresholds, PARTLY TRANSFERRED from MAPbI3 (C, H, N 11; Pb 8; I 9 eV), sulfur 25 eV ASSUMED"}
HADRONIC = {"coulomb": "Coulomb only", "total": "Coulomb + available hadronic term (covers C, N, S only = 12.1 % of the mass)"}
SCENARIOS = {"coulomb_srim": ("srniel_coulomb_srimEd", "srim", "coulomb"), "total_srim": ("srniel_total_srimEd", "srim", "total"),
             "coulomb_aimd": ("srniel_coulomb_aimdEd", "aimd", "coulomb"), "total_aimd": ("srniel_total_aimdEd", "aimd", "total")}
STATED_DDD = {"coulomb_srim": 3.1840e7, "total_srim": 3.1998e7, "coulomb_aimd": 3.6052e7, "total_aimd": 3.6210e7}  # MeV/g, as given in the task
INTERVALS_MEV = (0.01, 0.05, 0.1, 0.2, 1.0, 3.0, 10.0, 100.0, 1000.0)


# ----------------------------------------------------------------------------------------------------------------- MULASSIS text parsers
_ROW = re.compile(r"^\s*([-+]?\d\.\d+e[+-]\d+),\s*([-+]?\d\.\d+e[+-]\d+),\s*([-+]?\d\.\d+e[+-]\d+),\s*([-+]?\d\.\d+e[+-]\d+),\s*([-+]?\d\.\d+e[+-]\d+)\s*$", re.I)


def parse_mlo(text):
    """Fluence blocks of MULASSIS .mlo text (several files may be concatenated) -> long table: time, kind ('planar'/'omni'), particle, bdy, amn, amx,
    elo_keV, eup_keV, emean_keV, value (particles/cm2/bin), error. Blocks without a boundary (dose blocks) are skipped."""
    rows, cur, kind = [], None, None

    def flush():  # a block ends at 'End of Block' or, when a file's last block lacks it, where the next block starts
        if cur is not None and cur["bdy"] is not None and cur["data"]:
            if kind not in ("planar", "omni"):
                raise ValueError("fluence block without a PLANAR/OMNIDIRECTIONAL title line")
            rows.extend((cur["time"], kind, cur["particle"], cur["bdy"], cur["amn"], cur["amx"], *r) for r in cur["data"])
            cur["data"] = []

    for ln in text.replace("\r", "").split("\n"):
        if ln.startswith("'*',"):
            flush()
            cur = {"time": None, "particle": None, "bdy": None, "amn": None, "amx": None, "data": []}
            continue
        if cur is None:
            continue
        if ln.startswith("'PLANAR FLUENCE"):
            kind = "planar"
        elif ln.startswith("'OMNIDIRECTIONAL FLUENCE"):
            kind = "omni"
        elif ln.startswith("'DOSE ANALYSIS"):
            kind = "dose"
        elif ln.startswith("'File Created:"):
            cur["time"] = ln.split(":", 1)[1].strip().strip("',").strip()
        elif ln.startswith("'FLU_BDY'"):
            cur["bdy"] = int(ln.split(",")[2])
        elif ln.startswith("'FLU_PAR'"):
            cur["particle"] = ln.split(",")[2].strip().strip("'")
        elif ln.startswith("'FLU_AMN'"):
            cur["amn"] = float(ln.split(",")[2])
        elif ln.startswith("'FLU_AMX'"):
            cur["amx"] = float(ln.split(",")[2])
        elif cur["bdy"] is not None and (m := _ROW.match(ln)):
            cur["data"].append(tuple(map(float, m.groups())))
        if ln.startswith("'End of Block'"):
            flush()
    flush()
    cols = ["time", "kind", "particle", "bdy", "amn", "amx", "elo_keV", "eup_keV", "emean_keV", "value", "error"]
    if not rows:
        raise ValueError("no fluence blocks found")
    return pd.DataFrame(rows, columns=cols)


def parse_mlr(text):
    """Reports (.mlr text, several may be concatenated) -> list of dicts: tag, time, scenario, cuts, particle, position_mm, histories, fluence_cm2,
    layers [{index, name, thickness_um, material}], materials {name: density_g_cm3}, regions (count), geant4 (if printed),
    dose {units, rows [{layer, thickness_um, density_g_cm3, dose, error}]} (None if the report has no dose table)."""
    parts = re.split(r"(?m)^(?=MULASSIS version\s*:)", text.replace("\r", ""))[1:]
    out = []
    for seg in parts:
        g = lambda pat, cast=str: (cast(m.group(1).strip()) if (m := re.search(pat, seg)) else None)  # noqa: E731
        pos = re.search(r"incident position is:\s*\(([^)]*)\)\s*(\w+)", seg)
        layers = []
        for m in re.finditer(r"(?m)^\s*(\d+)\s+(Layer-\d+)\s+([-+\d.eE]+)\s+\w+\s+([\d.eE+-]+)\s+(\w+)\s+(\S+)\s*$", seg):
            layers.append({"index": int(m.group(1)), "name": m.group(2), "thickness_um": float(m.group(4)) * UNIT_UM[m.group(5)], "material": m.group(6)})
        mats = {m.group(1): float(m.group(2)) * DENSITY_G_CM3[m.group(3)]
                for m in re.finditer(r"(?m)^\s*Material:\s+(\S+)\s+density:\s+([\d.eE+-]+)\s+(g/cm3|kg/m3|mg/cm3)", seg)}
        dose_rows = [{"layer": int(m.group(1)), "thickness_um": float(m.group(2)) * UNIT_UM[m.group(3)], "density_g_cm3": float(m.group(4)) * DENSITY_G_CM3[m.group(5)],
                      "dose": float(m.group(6)), "error": float(m.group(7))}
                     for m in re.finditer(r"(?m)^\s*(\d+)\s+([\d.eE+-]+)\s+(um|nm|mm|cm|Ang)\s+([\d.eE+-]+)\s+(g/cm3|kg/m3|mg/cm3)\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s*$", seg)]
        units = g(r"Dose units\s*=\s*(\w+)")
        out.append({"tag": g(r"MULASSIS version\s*:\s*(.+)"), "time": g(r"File creation date & time\s*:\s*(.+)"), "scenario": g(r"Simulation scenario\s*:\s*(\S+)"),
                    "cuts": g(r"Applied default cuts:\s*(.+)"), "particle": g(r"incident particle type:\s*(\S+)"),
                    "position_mm": [float(x) for x in pos.group(1).split(",")] if pos and pos.group(2) == "mm" else None,
                    "histories": g(r"number of particles fired is:\s*([\d.eE+]+)", float), "fluence_cm2": g(r"incident particle fluence:\s*([\d.eE+]+)", float),
                    "layers": layers, "materials": mats, "regions": len(re.findall(r"(?m)^\s*Region:", seg)), "geant4": g(r"(geant4-[\w-]+)"),
                    "dose": {"units": units, "rows": dose_rows} if dose_rows and units else None})
    return out


def parse_text_to_inputs(text_path, inputs_dir):
    """One-off conversion of pasted/native MULASSIS .mlr/.mlo text into the two input files of the comparison."""
    text = Path(text_path).read_text(encoding="utf-8")
    blocks, reports = parse_mlo(text), parse_mlr(text)
    d = Path(inputs_dir)
    d.mkdir(parents=True, exist_ok=True)
    hdr = (f"# MULASSIS fluence blocks parsed programmatically (not retyped) from {Path(text_path).name} (text of .mlr/.mlo files; native files were not saved to disk).\n"
           "# time = 'File Created' stamp of the .mlo; kind: planar or omni (omnidirectional weights each crossing by 1/|cos theta|); bdy = FLU_BDY index; amn/amx = angle range (deg).\n"
           "# value = particles/cm2 PER BIN; error = MULASSIS statistical error per bin; Elo/Eup/Emean in keV.\n")
    with open(d / "mulassis_blocks.csv", "w", encoding="utf-8", newline="") as f:
        f.write(hdr)
        blocks.to_csv(f, index=False, lineterminator="\n", float_format="%.6e")
    (d / "mulassis_reports.json").write_text(json.dumps(reports, indent=1), encoding="utf-8")
    return blocks, reports


def pick(blocks, time, kind, bdy, amn, amx):
    """The 100-row frame of one scored block, sorted by energy."""
    m = (blocks.time.str.contains(time, regex=False)) & (blocks.kind == kind) & (blocks.bdy == bdy) & (np.isclose(blocks.amn, amn)) & (np.isclose(blocks.amx, amx))
    b = blocks[m].sort_values("elo_keV").reset_index(drop=True)
    if b.empty:
        raise ValueError(f"no block time~{time!r} kind={kind} boundary={bdy} angles {amn}-{amx}")
    return b


def check_edges(edges_MeV, block, tol=1e-4):
    """MULASSIS bins must coincide with the pipeline bins (printed to 5 digits); returns the worst relative edge difference."""
    e = np.append(block.elo_keV.to_numpy(), block.eup_keV.iloc[-1]) / 1e3
    if len(e) != len(edges_MeV):
        raise ValueError(f"MULASSIS has {len(e) - 1} bins, the pipeline grid {len(edges_MeV) - 1}")
    worst = float(np.abs(e / edges_MeV - 1).max())
    if worst > tol:
        raise ValueError(f"MULASSIS bin edges differ from the pipeline grid by {worst:.2e} (> {tol:g}): rebinning would be needed")
    return worst


# ----------------------------------------------------------------------------------------------------------------- damage calculation
def ddd(fluence_per_bin, niel_c, err=None, keep=None):
    """DDD = sum(per-bin fluence x NIEL at the bin centre), MeV/g; stat = sqrt(sum((error x NIEL)^2)) (bins independent; NaN without errors).
    fluence_per_bin is cm^-2 PER BIN (never differential: no bin width is applied here)."""
    k = np.ones(len(fluence_per_bin), bool) if keep is None else np.asarray(keep, bool)
    f, n = np.asarray(fluence_per_bin, float), np.asarray(niel_c, float)
    return float((f * n)[k].sum()), (float(np.sqrt(((np.asarray(err, float) * n)[k] ** 2).sum())) if err is not None else float("nan"))


def load_scenarios(niel_dir, centres):
    """{key: NIEL at the bin centres (log-log interpolation of the table, as the pipeline does)}; refuses a table that does not cover the grid."""
    out = {}
    for key, (stem, _, _) in SCENARIOS.items():
        tab = niel.load_niel(Path(niel_dir) / f"{stem}.csv")
        v, covered = niel.niel_at(centres, tab)
        if not covered:
            raise ValueError(f"{stem}: NIEL table does not cover the whole energy grid")
        out[key] = v
    return out


def starting_evidence(niel_dir, scen_niel, fl_b4_omni):
    """Independent re-sum of the four saved per-bin DDD files and of the NIEL x fluence recomputed here, against the values stated in the task."""
    saved = {k: pd.read_csv(Path(niel_dir) / f"ddd_perbin_{SCENARIOS[k][0]}.csv") for k in SCENARIOS}
    ref = saved["coulomb_srim"]
    rows = []
    for k, d in saved.items():
        rec = ddd(fl_b4_omni, scen_niel[k])[0]
        same = bool(np.array_equal(d.centre_MeV, ref.centre_MeV) and np.array_equal(d.fluence_cm2, ref.fluence_cm2) and len(d) == 100)
        rows.append({"scenario": k, "n_bins": len(d), "saved_sum_MeV_g": float(d.ddd_MeV_g.sum()), "recomputed_sum_MeV_g": rec, "stated_MeV_g": STATED_DDD[k],
                     "recomputed_vs_saved_rel": rec / float(d.ddd_MeV_g.sum()) - 1, "saved_vs_stated_rel": float(d.ddd_MeV_g.sum()) / STATED_DDD[k] - 1,
                     "same_bins_and_spectrum_as_coulomb_srim": same})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------------------------------------------- built-in model
def incident_spectrum(cfg):
    sp = next(s for s in cfg["mission"]["spectra"] if s["particle"] == "proton")
    edges = spectrum.make_grid(**{k: cfg["spectrum"][k] for k in ("energy_min_MeV", "energy_max_MeV", "bins_per_decade")})
    _, _, phi, total_raw, _ = prepare_spectrum(sp, edges, cfg["spectrum"]["rebin_tolerance"])
    return Spectrum("proton", edges, phi * cfg["transport"]["omni_to_planar_factor"]), _sha(sp["file"]), total_raw


def _scaled_layers(cfg, coverglass_scale, layer_scales):
    layers = [dict(L) for L in cfg["cell"]["layers"]]
    layers[0]["density_g_cm3"] *= coverglass_scale
    for L in layers:
        L["density_g_cm3"] *= (layer_scales or {}).get(L["name"], 1.0)
    return layers


def model_entrance(cfg, inc, ppd, active=None, coverglass_scale=1.0, layer_scales=None):
    """Built-in CSDA fluence per bin (cm^-2) at the entrance of `active` (default: the configured active layer) and the fluence arriving below the grid.
    coverglass_scale / layer_scales {name: factor} multiply areal densities (sensitivity tests only)."""
    layers = _scaled_layers(cfg, coverglass_scale, layer_scales)
    phi, _, lost = transport.csda(inc, layers, active or cfg["cell"]["active_layer"], ppd)
    return phi * np.diff(inc.edges_MeV), float(lost["fluence_cm2"].sum())


def stopping_scale_matching(cfg, inc, target_total, ppd, lo=0.97, hi=1.06, iters=14):
    """Coverglass areal-density factor at which the built-in shielded fluence equals `target_total` (bisection; fluence falls as the glass thickens).
    A proxy for ANY cut-off shift (stopping power, I-value, geometry): it does not identify the cause."""
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if model_entrance(cfg, inc, ppd, coverglass_scale=mid)[0].sum() > target_total:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def entrance_samples(cfg, inc, ppd, coverglass_scale=1.0, layer_scales=None):
    """The built-in model's incident-energy samples (the sampling of transport.csda) as (energy at the active-layer entrance, fluence), stopped protons removed."""
    layers = _scaled_layers(cfg, coverglass_scale, layer_scales)
    edges = inc.edges_MeV
    sub = max(1, math.ceil(ppd * np.log10(edges[-1] / edges[0]) / (len(edges) - 1)))
    fe = np.concatenate([np.geomspace(a, b, sub, endpoint=False) for a, b in zip(edges[:-1], edges[1:])] + [edges[-1:]])
    N, E = np.repeat(inc.phi, sub) * np.diff(fe), np.sqrt(fe[:-1] * fe[1:])
    for L in layers:
        if L["name"] == cfg["cell"]["active_layer"]:
            break
        E = materials.slab_exit(E, materials.layer_model(L), L["density_g_cm3"] * L["thickness_um"] * 1e-4)
    return E[E > 0], N[E > 0]


def smeared_entrance(E, N, edges, sigma_MeV):
    """Per-bin fluence after a Gaussian energy smear of width sigma at the active-layer entrance (a diagnostic of energy-loss straggling; 0 = none)."""
    if sigma_MeV == 0:
        return np.histogram(E, bins=edges, weights=N)[0]
    out = np.zeros(len(edges) - 1)
    for i in range(0, len(E), 20000):  # chunked: samples x edges would not fit in memory at fine sampling
        out += (np.diff(ndtr((edges[None, :] - E[i:i + 20000, None]) / sigma_MeV), axis=1) * N[i:i + 20000, None]).sum(0)
    return out


def bohr_sigma_MeV(cfg):
    """Bohr straggling width of the layers in front of the active layer: sigma^2 = 0.1569 MeV^2 cm^2/g x sum(Z/A x areal density)."""
    tot = 0.0
    for L in cfg["cell"]["layers"]:
        if L["name"] == cfg["cell"]["active_layer"]:
            break
        tot += materials._params(L["material"])[0] * L["density_g_cm3"] * L["thickness_um"] * 1e-4
    return float(np.sqrt(0.1569 * tot))


def cutoff_straggling_table(cfg, inc, f_ml, scen, eff_scale, ppd=51200):
    """Diagnostic grid: coverglass areal-density factor x Gaussian smear width -> fluence and DDD relative to the MULASSIS planar forward values.
    Tests whether a cut-off shift and/or energy-loss straggling (both absent from the CSDA model) could explain the difference. Not a transport solution."""
    edges, sub100 = inc.edges_MeV, inc.energy_MeV < 0.1
    base = model_entrance(cfg, inc, ppd)[0]
    E0, N0 = entrance_samples(cfg, inc, ppd)
    if not np.allclose(smeared_entrance(E0, N0, edges, 0.0), base, rtol=1e-9, atol=0):
        raise AssertionError("entrance_samples no longer reproduces transport.csda: update it")
    rows = []
    cases = [(sc, {}, label, sg) for sc in (1.0, eff_scale) for label, sg in (("none", 0.0), ("20 keV", 0.02), ("Bohr", bohr_sigma_MeV(cfg)), ("60 keV", 0.06))]
    cases += [(eff_scale, {"Au": g}, "none", 0.0) for g in (2.0, 3.0)]    # a longer effective path through the thin gold film (multiple scattering)?
    for sc, scales, label, sg in cases:
        E, N = entrance_samples(cfg, inc, ppd, sc, scales)
        f = smeared_entrance(E, N, edges, sg)
        rows.append({"coverglass_areal_density_factor": sc, "other_layer_factors": json.dumps(scales), "gaussian_smear": label, "sigma_keV": sg * 1e3,
                     "shielded_fluence_cm2": f.sum(), "fluence_vs_mulassis_planar_pct": (f.sum() / f_ml.sum() - 1) * 100,
                     "fluence_below_100keV_model_cm2": f[sub100].sum(), "fluence_below_100keV_mulassis_cm2": f_ml[sub100].sum(),
                     **{f"pct_diff_ddd_{k}": (ddd(f, scen[k])[0] / ddd(f_ml, scen[k])[0] - 1) * 100 for k in SCENARIOS}})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------------------------------------------- source / scoring audit
def audit_match(cfg, report, blocks, inc, sha, run_time, planar_time, edges, case_sha=None, model_b_sens=None):
    """Rows (item, status, evidence). status: verified | inferred | partial | NOT VERIFIED | MISMATCH. Nothing is assumed from file names."""
    rows = []
    add = lambda item, status, ev: rows.append({"item": item, "status": status, "evidence": ev})  # noqa: E731
    om_all, om_fw = pick(blocks, run_time, "omni", 4, 0, 180), pick(blocks, run_time, "omni", 4, 0, 90)
    pl_fw = pick(blocks, planar_time, "planar", 4, 0, 90)
    b1_om, b1_pl = pick(blocks, run_time, "omni", 1, 0, 90), pick(blocks, planar_time, "planar", 1, 0, 90)
    dE = np.diff(edges)
    inc_bin = inc.phi * dE
    # 1 report <-> output
    same_time = report["time"] is not None and report["time"] == om_all.time.iloc[0]
    add("Run 6 report (.mlr) belongs to the Run 6 output (.mlo)", "inferred" if same_time else "NOT VERIFIED",
        f"report 'File creation date & time' {report['time']!r} {'equals' if same_time else 'differs from'} the .mlo 'File Created' stamp {om_all.time.iloc[0]!r}; tag {report['tag']!r}. "
        "Native file names are not available: the link is the timestamp only")
    add("Particle, physics, histories", "verified" if (report["particle"] == "proton" and report["histories"]) else "MISMATCH",
        f"incident {report['particle']}, scenario {report['scenario']}, default cuts {report['cuts']}, {report['histories']:.3g} histories, {report['geant4']}; scored particle {om_all.particle.iloc[0]}")
    # 2 stack
    want = cfg["cell"]["layers"]
    got = report["layers"]
    bad, notes = [], []
    if len(got) != len(want):
        bad.append(f"{len(got)} layers in the report, {len(want)} configured")
    for g, w in zip(got, want):
        mat = MAT_ALIASES.get(g["material"], g["material"])
        rho = report["materials"].get(g["material"])
        if mat != w["material"] or abs(g["thickness_um"] - w["thickness_um"]) > 1e-6 * w["thickness_um"] or rho is None or abs(rho - w["density_g_cm3"]) > 1e-6 * w["density_g_cm3"]:
            bad.append(f"{g['name']}: {g['material']} {g['thickness_um']:.6g} um rho={rho} vs config {w['name']} {w['material']} {w['thickness_um']} um rho={w['density_g_cm3']}")
        if g["material"] in MAT_ALIASES and g["material"] != w["material"] and f"{g['material']}->{w['material']}" not in notes:
            notes.append(f"{g['material']}->{w['material']}")
    add("Ordered stack, materials, thicknesses, densities (front layer first)", "MISMATCH" if bad else "verified",
        "; ".join(bad) if bad else f"all {len(want)} layers equal the configured stack in order; name map used: {', '.join(notes)} (FTO_Approx is a SnO2 composition, not real FTO)")
    cg = got[0]["thickness_um"] if got else float("nan")
    add("Coverglass thickness", "verified" if abs(cg - want[0]["thickness_um"]) < 1e-9 else "MISMATCH", f"Layer-1 {cg:g} um {got[0]['material'] if got else ''} vs configured {want[0]['thickness_um']:g} um")
    z = report["position_mm"][2] * 1e3 if report["position_mm"] else None
    add("Beam launched in front of the coverglass", "verified" if z is not None and got else "NOT VERIFIED",
        f"incident z = {z:.4f} um, Layer-1 starts at its front face; direction itself is not printed in the report (see next rows)" if z is not None else "no incident position in the report")
    # 3 source normalisation, energy range, shape
    tot_ml, tot_inc = float(b1_om.value.sum()), float(inc_bin.sum())
    rf = abs(report["fluence_cm2"] / tot_inc - 1)
    add("Mission-integrated fluence of the source", "verified" if (rf < 1e-4 and abs(tot_ml / tot_inc - 1) < 1e-4) else "MISMATCH",
        f"report {report['fluence_cm2']:.5e} vs incident spectrum {tot_inc:.6e} (rel {rf:.1e}); boundary-1 forward fluence {tot_ml:.6e} (ratio {tot_ml / tot_inc:.6f})")
    worst = check_edges(edges, b1_om)
    nz = inc_bin > 0
    wrong = int(((b1_om.value.to_numpy() > 0) & ~nz).sum())
    add("Energy range and bins", "verified" if wrong == 0 else "MISMATCH",
        f"MULASSIS 10 keV-1 GeV, 100 bins, edges equal the pipeline grid (max rel diff {worst:.1e}); AP9 table starts at {edges[:-1][nz][0]:.3g} MeV and MULASSIS has counts in {wrong} bins where AP9 is zero")
    z_b = (b1_om.value.to_numpy() - inc_bin) / np.where(b1_om.error.to_numpy() > 0, b1_om.error.to_numpy(), np.nan)
    chi = float(np.nansum(z_b[nz] ** 2) / nz.sum())
    good = nz & (b1_om.error.to_numpy() < 0.05 * np.maximum(b1_om.value.to_numpy(), 1e-300))  # bins with >= ~400 counts
    ratio = b1_om.value.to_numpy()[good] / inc_bin[good]
    worst_bins = np.argsort(-np.abs(np.nan_to_num(z_b)))[:4]
    add("AP9 source spectrum shape, bin by bin", "partial",
        f"total agrees; per-bin chi2/ndf {chi:.1f} (Poisson errors), per-bin ratio {ratio.min():.3f}-{ratio.max():.3f} (bins with >=400 counts); largest deviations at bins starting {', '.join(f'{edges[i]:.3g}' for i in sorted(worst_bins))} MeV "
        "(next to AP9 table energies): the MULASSIS source interpolates the table differently from the pipeline. The source file MULASSIS read was not exported; four interpolation rules were tried, see source_interpolation_tests.csv")
    if case_sha is not None:
        add("Model source is the case-defined file", "verified" if case_sha == sha else "MISMATCH", f"sha256[:16] {sha} vs case package {case_sha}")
    # 4 direction and run identity
    same_b1 = bool(np.array_equal(b1_pl.value, b1_om.value))
    add("Irradiation direction and angular distribution of the source", "verified" if same_b1 else "NOT VERIFIED",
        f"boundary-1 forward fluence is identical bin by bin in the planar and the omnidirectional scoring: {same_b1}. Omnidirectional = planar only if every crossing has cos(theta)=1, so the source is a "
        "mono-directional normal-incidence beam (an isotropic source would give omnidirectional/planar = 2). Forward = into the coverglass: boundary-4 fluence is "
        f"{pl_fw.value.sum() / b1_pl.value.sum():.1%} of boundary-1, as for a 100 um glass cut-off")
    viol = int((om_fw.value.to_numpy() < pl_fw.value.to_numpy() * (1 - 1e-4)).sum())
    add("Run 6 (omnidirectional) and the planar run are the same simulation", "verified" if (same_b1 and viol == 0) else "NOT VERIFIED",
        f"same histories: identical boundary-1 spectra, and at boundary 4 the omnidirectional forward fluence is >= the planar one in every bin ({viol} violations), as 1/|cos theta| >= 1 requires")
    # 5 scoring boundary
    sens = "" if model_b_sens is None else f" Built-in model DDD relative to boundary 4 (SRIM, Coulomb): {model_b_sens}."
    add("Boundary index 4 = entrance of the perovskite", "NOT VERIFIED",
        "the export carries only FLU_BDY=4. That boundary k+1 lies behind layer k (so 4 = graphene/perovskite interface) is the convention of the case package, not something the .mlo states." + sens +
        " A boundary-5 run would show the perovskite energy loss directly")
    # 6 scored quantity, rebinning, below-grid
    add("Scored quantity compatible with the built-in model", "explained",
        "built-in = straight-ahead normal-incidence slowing down, no scattering: its fluence is a planar forward fluence (planar = omnidirectional). Like-for-like: MULASSIS PLANAR forward (0-90 deg). "
        "MULASSIS OMNIDIRECTIONAL adds 1/|cos theta| path weighting and is the physically right DDD weight in a thin layer, but the model has no angular spread to compare it with")
    add("Rebinning and fluence conservation", "verified", f"no rebinning (identical edges, per-bin fluence used as delivered); sum of used bins equals the sum of the exported bins ({pl_fw.value.sum():.6e} cm-2 forward planar)")
    return pd.DataFrame(rows)


RAD_TO_GY = 0.01   # MULASSIS dose in rad; 1 Gy = 100 rad
SAME_SETTINGS = ("tag", "scenario", "cuts", "particle", "position_mm", "histories", "fluence_cm2", "layers", "materials", "regions")


def write_import(cfg, blocks, reports, out_dir, planar_time, dose_time, run_id, niel_file):
    """Write DIR/t<coverglass um>/shielded_proton.csv and dose_by_layer.csv in the importer's format from the parsed MULASSIS runs:
    planar FORWARD (0-90 deg) fluence at boundary 4 from the run created at `planar_time`, dose per layer from the separate dose run at `dose_time`
    (rad -> Gy). Refuses unless both reports have identical settings (layers, materials, physics, source, histories). energy_MeV is the exact bin centre and
    diff_fluence = per-bin value / bin width, so the importer takes the bins as delivered. The damage-weighted uncertainty uses the per-bin errors folded with
    `niel_file` (the NIEL the benchmark will use), bins independent."""
    inc, sha, _ = incident_spectrum(cfg)
    edges = inc.edges_MeV
    dE, cen = np.diff(edges), inc.energy_MeV
    rp = next(r for r in reports if r["time"] and planar_time in r["time"] and r["layers"])
    rd = next(r for r in reports if r["time"] and dose_time in r["time"] and r.get("dose"))
    diff = [k for k in SAME_SETTINGS if rp[k] != rd[k]]
    if diff:
        raise ValueError(f"the planar run ({planar_time}) and the dose run ({dose_time}) differ in {diff}: they are not the same case")
    layers = cfg["cell"]["layers"]
    rows = rd["dose"]["rows"]
    if rd["dose"]["units"] != "rad" or len(rows) != len(layers) or [r["layer"] for r in rows] != list(range(1, len(layers) + 1)):
        raise ValueError(f"dose table: units {rd['dose']['units']!r}, layers {[r['layer'] for r in rows]} do not fit the {len(layers)}-layer stack")
    for r, L in zip(rows, layers):
        if abs(r["thickness_um"] - L["thickness_um"]) > 1e-6 * L["thickness_um"] or abs(r["density_g_cm3"] - L["density_g_cm3"]) > 1e-6 * L["density_g_cm3"]:
            raise ValueError(f"dose table layer {r['layer']} ({r['thickness_um']:g} um, {r['density_g_cm3']:g} g/cm3) is not the configured {L['name']}")
    pl = pick(blocks, planar_time, "planar", 4, 0, 90)
    check_edges(edges, pl)
    tab = niel.load_niel(niel_file)
    n_c, covered = niel.niel_at(cen, tab)
    d, d_err = ddd(pl.value.to_numpy(), n_c, pl.error.to_numpy())
    sw = f"MULASSIS {rp['tag']}, {rp['geant4']}, {rp['scenario']} physics, default cuts {rp['cuts']}"
    d_dir = Path(out_dir) / f"t{layers[0]['thickness_um']:g}"
    d_dir.mkdir(parents=True, exist_ok=True)
    hdr = transport.import_header(cfg, "proton", run_id, sha, f"{rp['histories']:.0f}", sw)
    prov = (f"# source_scored_quantity: planar fluence, forward 0-90 deg, boundary 4 (entrance of {cfg['cell']['active_layer']}), run file created {rp['time']}\n"
            f"# source_dose_run: {rd['time']} (separate MULASSIS run, identical settings), dose units rad converted to Gy\n"
            "# energy_sample_point: exact geometric bin centre; diff_fluence_cm2_MeV = Value / bin width (bin average). Bins are the pipeline's, nothing is rebinned\n"
            "# parsed_from: text of the MULASSIS .mlr/.mlo files pasted into the session (native files were not saved); see diagnostics/ddd_comparison_t100/inputs\n")
    unc = (f"# relative_stat_uncertainty_fluence: {float(np.sqrt((pl.error ** 2).sum()) / pl.value.sum()):.6g}\n"
           f"# relative_stat_uncertainty_dd: {d_err / d:.6g}\n"
           f"# uncertainty_note: 1 sigma from the MULASSIS per-bin Error, bins independent; the dd value folds them with {Path(niel_file).name}"
           + (" (a SYNTHETIC placeholder, not perovskite NIEL)" if "SYNTHETIC" in Path(niel_file).name.upper() else "") + "\n")
    body = pd.DataFrame({"energy_MeV": cen, "diff_fluence_cm2_MeV": pl.value.to_numpy() / dE, "mulassis_value_cm2_per_bin": pl.value.to_numpy(),
                         "mulassis_error_cm2_per_bin": pl.error.to_numpy()})
    with open(d_dir / "shielded_proton.csv", "w", encoding="utf-8", newline="") as f:
        f.write(hdr + prov + unc)
        body.to_csv(f, index=False, lineterminator="\n", float_format="%.17g")
    dose = pd.DataFrame({"layer": [L["name"] for L in layers], "particle": "proton", "dose_Gy": [r["dose"] * RAD_TO_GY for r in rows],
                         "dose_error_Gy": [r["error"] * RAD_TO_GY for r in rows]})
    dhdr = "".join(f"# {k}: {v}\n" for k, v in (("run_id", run_id), ("stack", transport.stack_string(layers)), ("incident_spectrum_sha256_16", sha)))
    with open(d_dir / "dose_by_layer.csv", "w", encoding="utf-8", newline="") as f:
        f.write(dhdr + f"# source_dose_run: {rd['time']}; dose in rad converted to Gy (x0.01); Error is the MULASSIS absolute error\n"
                f"# shielded_run_pairing: same case and settings as the planar run created {rp['time']} (checked: layers, materials, physics, source, histories); not the same simulation\n")
        dose.to_csv(f, index=False, lineterminator="\n", float_format="%.10g")
    return {"dir": str(d_dir), "shielded_total_cm2": float(pl.value.sum()), "rel_unc_fluence": float(np.sqrt((pl.error ** 2).sum()) / pl.value.sum()),
            "rel_unc_dd": d_err / d, "niel_covers_grid": covered, "dose_Gy": dict(zip(dose.layer, dose.dose_Gy))}


def source_interpolation_tests(E, F, edges, ml, err):
    """The AP9 integral table turned into per-bin fluence by alternative interpolation rules, each compared with the MULASSIS boundary-1 forward bins
    (Poisson errors). E, F: table energies (MeV) and integral fluence above E. Says which rule reproduces the MULASSIS source; the MULASSIS source file itself is not exported."""
    E, F, ml, err = (np.asarray(a, float) for a in (E, F, ml, err))
    g = F > 0
    rules = {"log-log integral (the pipeline's rule)": spectrum.rebin_integral(E, F, edges) * np.diff(edges),
             "linear integral (= piecewise-constant differential flux)": -np.diff(np.interp(edges, E, F)),
             "semi-log integral (ln F linear in E)": -np.diff(np.exp(np.interp(edges, E[g], np.log(F[g])))),
             "integral linear in ln E": -np.diff(np.interp(np.log(edges), np.log(E), F))}
    rows = []
    for name, f in rules.items():
        m = (f > 0) & (err > 0)
        z = (ml - f)[m] / err[m]
        rows.append({"rule": name, "total_mulassis_over_rule": float(ml.sum() / f.sum()), "chi2_per_bin": float((z ** 2).mean()), "max_abs_z": float(np.abs(z).max()),
                     "bins_beyond_4_sigma": int((np.abs(z) > 4).sum()), "bins_compared": int(m.sum())})
    return pd.DataFrame(rows)


def builtin_thickness_scan(cfg, thicknesses, scen, ppd=51200):
    """Built-in absorber-entrance spectrum summary and DDD (the four NIEL scenarios) for each coverglass thickness (the first layer), same grid and NIEL for all."""
    rows = []
    for t in thicknesses:
        c = copy.deepcopy(cfg)
        c["cell"]["layers"][0]["thickness_um"] = float(t)
        inc, _, _ = incident_spectrum(c)
        f, lost = model_entrance(c, inc, ppd)
        rows.append({"thickness_um": float(t), "entrance_fluence_cm2": float(f.sum()), "cutoff_MeV": transport.cutoff_MeV(inc, c["cell"]["layers"], c["cell"]["active_layer"]),
                     "fluence_below_100keV_cm2": float(f[inc.energy_MeV < 0.1].sum()), "below_grid_fluence_not_counted_cm2": lost,
                     **{f"ddd_{k}_MeV_g": ddd(f, scen[k])[0] for k in SCENARIOS}})
    return pd.DataFrame(rows)


def decision_table(cfg_path, benchmark_dir, mulassis_dir, niel_dir, out_csv, ppd=51200):
    """One row per candidate thickness: evidence available, built-in and MULASSIS entrance fluence, DDD (SRIM-based thresholds, Coulomb + available hadronic term),
    power (SYNTHETIC curve in the saved benchmark), uncertainty, margin and status, from the saved benchmark folder plus the genuine MULASSIS exports found in mulassis_dir.
    Only genuine exports count as MULASSIS results; a missing one stays missing."""
    cp = Path(cfg_path)
    cfg = config.validate(yaml.safe_load(cp.read_text(encoding="utf-8")), cp.parent, require_damage=False)
    bdir = Path(benchmark_dir)
    res = json.loads((bdir / "benchmark.json").read_text(encoding="utf-8"))
    bm = pd.read_csv(bdir / "benchmark.csv").set_index("thickness_um")
    edges = spectrum.make_grid(**{k: cfg["spectrum"][k] for k in ("energy_min_MeV", "energy_max_MeV", "bins_per_decade")})
    scen = load_scenarios(niel_dir, np.sqrt(edges[:-1] * edges[1:]))
    scan = builtin_thickness_scan(cfg, list(bm.index), scen, ppd).set_index("thickness_um")
    valid = {float(t) for t in (res["methods"]["mulassis"].get("coverage") or {}).get("valid", [])}
    key = "ddd_total_srim_MeV_g"
    rows = []
    for t, r in bm.iterrows():
        row = {"thickness_um": t, "evidence": "built-in model" + (" + genuine MULASSIS export (planar forward boundary 4, dose per layer)" if t in valid else "; MULASSIS: none"),
               "builtin_entrance_fluence_cm2": scan.loc[t, "entrance_fluence_cm2"], "builtin_cutoff_MeV": scan.loc[t, "cutoff_MeV"],
               "builtin_ddd_perovskite_MeV_g": scan.loc[t, key], "builtin_power_W_synthetic": r.csda_power_W, "builtin_u_W": r.csda_u_numeric_W,
               "builtin_margin_W": r.csda_margin_W, "builtin_status": r.csda_status}
        if t in valid:
            d = Path(mulassis_dir) / f"t{t:g}"
            tab = pd.read_csv(d / "shielded_proton.csv", comment="#")
            f = tab.diff_fluence_cm2_MeV.to_numpy() * np.diff(edges)
            err = tab.mulassis_error_cm2_per_bin.to_numpy() if "mulassis_error_cm2_per_bin" in tab else None
            dm, sm = ddd(f, scen["total_srim"], err)
            u = float(np.sqrt(r.mulassis_u_numeric_rebinning_W ** 2 + r.mulassis_u_stat_dd_W ** 2))
            row.update(mulassis_entrance_fluence_cm2=float(f.sum()), mulassis_ddd_perovskite_MeV_g=dm, mulassis_ddd_stat_rel=sm / dm if err is not None else float("nan"),
                       mulassis_power_W_synthetic=r.mulassis_power_W, mulassis_u_W=u, mulassis_margin_W=r.mulassis_margin_W, mulassis_status=r.mulassis_status,
                       ddd_builtin_minus_mulassis_pct=(scan.loc[t, key] / dm - 1) * 100)
        else:
            row.update(mulassis_status="unresolved", mulassis_reason=str(r.get("mulassis_reason", "no genuine export")))
        rows.append(row)
    tab = pd.DataFrame(rows)
    tab["decision"] = [f"built-in {b}; MULASSIS {m}" for b, m in zip(tab.builtin_status, tab.mulassis_status)]
    tab.attrs["verdict"] = res["agreement"]
    tab.to_csv(out_csv, index=False)
    return tab


# ----------------------------------------------------------------------------------------------------------------- main comparison
def _row(pair, mlq, model_in, key, fm, nl, f_ml, e_ml, spread):
    d_m, d_l = ddd(fm, nl)[0], ddd(f_ml, nl, e_ml)
    _, thr, had = SCENARIOS[key]
    return {"pairing": pair, "mulassis_quantity": mlq, "model_input": model_in, "scenario": key, "thresholds": THRESHOLDS[thr], "hadronic": HADRONIC[had],
            "ddd_model_MeV_g": d_m, "model_numerical_spread_rel": spread, "ddd_mulassis_MeV_g": d_l[0], "mulassis_stat_1sigma_MeV_g": d_l[1],
            "abs_diff_MeV_g": d_m - d_l[0], "pct_diff_vs_mulassis": (d_m / d_l[0] - 1) * 100, "pct_stat_1sigma_of_mulassis": d_l[1] / d_l[0] * 100}


def run(cfg_path, inputs_dir, niel_dir, out_dir, run_time="11:11:24", planar_time="10:47:33", ppds=(6400, 12800, 51200, 204800)):
    cfg_path, out = Path(cfg_path), Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    cfg = config.validate(yaml.safe_load(cfg_path.read_text(encoding="utf-8")), cfg_path.parent, require_damage=False)
    inc, sha, _ = incident_spectrum(cfg)
    edges = inc.edges_MeV
    dE, cen = np.diff(edges), inc.energy_MeV
    blocks = pd.read_csv(Path(inputs_dir) / "mulassis_blocks.csv", comment="#")
    reports = json.loads((Path(inputs_dir) / "mulassis_reports.json").read_text(encoding="utf-8"))
    rep = next(r for r in reports if r["time"] and run_time in r["time"] and r["layers"])
    om_all, om_fw, om_bw = (pick(blocks, run_time, "omni", 4, a, b) for a, b in ((0, 180), (0, 90), (90, 180)))
    pl_fw = pick(blocks, planar_time, "planar", 4, 0, 90)
    b1 = pick(blocks, run_time, "omni", 1, 0, 90)
    for b in (om_all, om_fw, om_bw, pl_fw, b1):
        check_edges(edges, b)
    scen = load_scenarios(niel_dir, cen)
    ev = starting_evidence(niel_dir, scen, om_all.value.to_numpy())
    ev.to_csv(out / "starting_evidence.csv", index=False)

    # built-in model: incident-energy sampling sweep (numerical variation); nominal = finest sampling (converged)
    fm, lost = {}, {}
    for p in ppds:
        fm[p], lost[p] = model_entrance(cfg, inc, p)
    nom = max(ppds)
    inc_b1 = Spectrum("proton", edges, b1.value.to_numpy() / dE)  # incident spectrum as MULASSIS delivered it at boundary 1 (source-definition diagnostic)
    fm_b1, lost_b1 = model_entrance(cfg, inc_b1, nom)
    nums = pd.DataFrame([{"points_per_decade": p, "shielded_fluence_cm2": fm[p].sum(), "below_grid_fluence_cm2_not_counted": lost[p], "bins_populated": int((fm[p] > 0).sum()),
                          **{f"ddd_{k}": ddd(fm[p], scen[k])[0] for k in SCENARIOS}} for p in ppds])
    nums.to_csv(out / "model_numerics.csv", index=False)
    spread = {k: (max(ddd(fm[p], scen[k])[0] for p in ppds) - min(ddd(fm[p], scen[k])[0] for p in ppds)) / ddd(fm[nom], scen[k])[0] for k in SCENARIOS}

    v = lambda b: b.value.to_numpy()  # noqa: E731
    e = lambda b: b.error.to_numpy()  # noqa: E731
    pairs = (("A like-for-like transport", "planar forward 0-90 deg, boundary 4", "AP9 spectrum (pipeline)", fm[nom], pl_fw),
             ("B", "omnidirectional forward 0-90 deg, boundary 4", "AP9 spectrum (pipeline)", fm[nom], om_fw),
             ("C", "omnidirectional all angles 0-180 deg, boundary 4 (Run 6; as in the SR-NIEL DDD)", "AP9 spectrum (pipeline)", fm[nom], om_all),
             ("D source-definition removed (diagnostic)", "planar forward 0-90 deg, boundary 4", "MULASSIS boundary-1 spectrum", fm_b1, pl_fw))
    rows = [_row(p[0], p[1], p[2], k, p[3], scen[k], v(p[4]), e(p[4]), spread[k]) for p in pairs for k in SCENARIOS]
    table = pd.DataFrame(rows)
    table.to_csv(out / "ddd_comparison.csv", index=False)

    # where the difference accrues (pairing A) and the like-for-like fluence
    iv = []
    for k in SCENARIOS:
        d_mod, d_ml, dev = fm[nom] * scen[k], v(pl_fw) * scen[k], (e(pl_fw) * scen[k])
        tot = d_mod.sum() - d_ml.sum()
        for lo, hi in zip(INTERVALS_MEV[:-1], INTERVALS_MEV[1:]):
            m = (cen >= lo) & (cen < hi)
            iv.append({"scenario": k, "lo_MeV": lo, "hi_MeV": hi, "fluence_model_cm2": fm[nom][m].sum(), "fluence_mulassis_planar_cm2": v(pl_fw)[m].sum(),
                       "ddd_model_MeV_g": d_mod[m].sum(), "ddd_mulassis_MeV_g": d_ml[m].sum(), "mulassis_stat_1sigma_MeV_g": float(np.sqrt((dev[m] ** 2).sum())),
                       "diff_MeV_g": d_mod[m].sum() - d_ml[m].sum(), "share_of_total_diff_pct": (d_mod[m].sum() - d_ml[m].sum()) / tot * 100})
    pd.DataFrame(iv).to_csv(out / "ddd_difference_by_interval.csv", index=False)

    # boundary-identity sensitivity: the built-in model at the entrance of the other layers (NIEL of the perovskite applied for scale only)
    names = [L["name"] for L in cfg["cell"]["layers"]]
    act = cfg["cell"]["active_layer"]
    bs = []
    ref_d = ddd(fm[nom], scen["coulomb_srim"])[0]
    for i in range(1, min(len(names), names.index(act) + 2)):
        f_i, _ = model_entrance(cfg, inc, nom, active=names[i])
        bs.append({"boundary_index": i + 1, "entrance_of": names[i], "model_shielded_fluence_cm2": f_i.sum(), "ddd_coulomb_srim_MeV_g": ddd(f_i, scen["coulomb_srim"])[0],
                   "rel_to_boundary_4": ddd(f_i, scen["coulomb_srim"])[0] / ref_d - 1})
    bs = pd.DataFrame(bs)
    bs.to_csv(out / "boundary_sensitivity.csv", index=False)
    sens = "; ".join(f"b{r.boundary_index} {r.rel_to_boundary_4:+.2%}" for r in bs.itertuples())

    # effective coverglass stopping scale that matches the like-for-like fluence (a proxy, not a cause)
    s = stopping_scale_matching(cfg, inc, float(v(pl_fw).sum()), 12800)
    f_s, _ = model_entrance(cfg, inc, nom, coverglass_scale=s)
    strag = cutoff_straggling_table(cfg, inc, v(pl_fw), scen, s)
    strag.to_csv(out / "diagnostic_cutoff_straggling.csv", index=False)
    eff = {"coverglass_areal_density_factor": s, "fluence_model_cm2": float(f_s.sum()), "fluence_mulassis_planar_cm2": float(v(pl_fw).sum()),
           **{f"pct_diff_ddd_{k}": (ddd(f_s, scen[k])[0] / ddd(v(pl_fw), scen[k])[0] - 1) * 100 for k in SCENARIOS}}

    audit = audit_match(cfg, rep, blocks, inc, sha, run_time, planar_time, edges, case_sha=_case_sha(cfg_path), model_b_sens=sens)
    audit.to_csv(out / "source_scoring_audit.csv", index=False)
    sp = next(s for s in cfg["mission"]["spectra"] if s["particle"] == "proton")
    E_tab, F_tab = spectrum.parse_spenvis(sp["file"], sp.get("energy_col", 0), sp.get("value_col", 1), sp.get("energy_scale", 1.0), sp.get("value_scale", 1.0))
    source_interpolation_tests(E_tab, F_tab, edges, v(b1), e(b1)).to_csv(out / "source_interpolation_tests.csv", index=False)
    per_bin = pd.DataFrame({"elo_MeV": edges[:-1], "eup_MeV": edges[1:], "centre_MeV": cen, "ap9_incident_cm2": inc.phi * dE, "mulassis_b1_forward_cm2": v(b1),
                            "model_b4_cm2": fm[nom], "model_driven_by_mulassis_b1_b4_cm2": fm_b1, "mulassis_b4_planar_fwd_cm2": v(pl_fw), "mulassis_b4_planar_fwd_err_cm2": e(pl_fw),
                            "mulassis_b4_omni_fwd_cm2": v(om_fw), "mulassis_b4_omni_all_cm2": v(om_all), "mulassis_b4_omni_all_err_cm2": e(om_all),
                            **{f"niel_{k}": scen[k] for k in SCENARIOS}})
    per_bin.to_csv(out / "per_bin.csv", index=False, float_format="%.6e")

    critical = audit[audit["item"].str.contains("stack|Coverglass thickness|Mission-integrated|Energy range|direction|same simulation|Boundary index")]
    resolved = bool((critical.status.isin(["verified", "inferred"])).all())
    plots.ddd_comparison(out, per_bin, scen, "coulomb_srim", "SRIM-based thresholds, Coulomb only", resolved)
    summary = {"match_verified": resolved, "unverified_items": audit[audit.status.isin(["NOT VERIFIED", "MISMATCH", "partial"])].item.tolist(),
               "nominal_points_per_decade": nom, "model_below_grid_fluence_cm2_not_counted": lost[nom], "effective_coverglass_scale": eff,
               "pairing_A_pct_diff": {r.scenario: r.pct_diff_vs_mulassis for r in table[table.pairing.str.startswith("A")].itertuples()}}
    (out / "summary.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")
    return {"table": table, "audit": audit, "evidence": ev, "numerics": nums, "intervals": pd.DataFrame(iv), "boundary": bs, "summary": summary}


def _case_sha(cfg_path):
    """Spectrum hash recorded by the case package (None if absent)."""
    f = Path(cfg_path).parent / "diagnostics/benchmark_v5/mulassis_case_t100/MANIFEST.json"
    return json.loads(f.read_text(encoding="utf-8"))["case"]["incident_spectrum_sha256_16"] if f.exists() else None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", nargs="?", help="study YAML (a transport-only config is enough: no NIEL/degradation is read from it)")
    ap.add_argument("--parse-mulassis-text", help="text of MULASSIS .mlr/.mlo files: write the comparison inputs into --inputs-dir and stop")
    ap.add_argument("--inputs-dir", required=True)
    ap.add_argument("--niel-dir", default="diagnostics/srniel")
    ap.add_argument("--out-dir", default="diagnostics/ddd_comparison_t100")
    ap.add_argument("--run-time", default="11:11:24", help="'File Created' time of the omnidirectional run (Run 6)")
    ap.add_argument("--planar-time", default="10:47:33", help="'File Created' time of the planar run with the same settings")
    ap.add_argument("--write-import", metavar="MULASSIS_DIR", help="write MULASSIS_DIR/t<um>/shielded_proton.csv + dose_by_layer.csv for the benchmark (--mulassis-dir) and stop")
    ap.add_argument("--dose-time", default="10:57:37", help="'File Created' time of the dose run (rad) used with --write-import")
    ap.add_argument("--run-id", help="default: MULASSIS-ISS-T<coverglass um, 3 digits>-001")
    ap.add_argument("--thickness-um", type=float, help="coverglass (first layer) thickness of the exports to write; default: the config's. Use a separate --inputs-dir per thickness")
    ap.add_argument("--thickness-table", metavar="BENCHMARK_DIR", help="write thickness_decision_table.csv (one row per candidate thickness) from a saved benchmark folder and --mulassis-dir, then stop")
    ap.add_argument("--mulassis-dir", default="diagnostics/benchmark_v6/mulassis", help="genuine exports t<um>/ used by --thickness-table")
    ap.add_argument("--import-niel", help="NIEL file for the damage-weighted uncertainty header (default: damage.niel_files.proton of the config)")
    a = ap.parse_args(argv)
    if a.parse_mulassis_text:
        b, r = parse_text_to_inputs(a.parse_mulassis_text, a.inputs_dir)
        print(f"{len(b)} block rows, {len(r)} reports -> {a.inputs_dir}")
        return 0
    if not a.config:
        ap.error("config is required unless --parse-mulassis-text is given")
    if a.thickness_table:
        tab = decision_table(a.config, a.thickness_table, a.mulassis_dir, a.niel_dir, Path(a.out_dir) / "thickness_decision_table.csv")
        pd.set_option("display.width", 250, "display.max_columns", 40, "display.float_format", lambda x: f"{x:.5g}")
        print(tab.T.to_string())
        print(tab.attrs["verdict"])
        return 0
    if a.write_import:
        cp = Path(a.config)
        cfg = config.validate(yaml.safe_load(cp.read_text(encoding="utf-8")), cp.parent, require_damage=False)
        if a.thickness_um:
            cfg["cell"]["layers"][0]["thickness_um"] = a.thickness_um
        t = cfg["cell"]["layers"][0]["thickness_um"]
        run_id = a.run_id or (f"MULASSIS-ISS-T{int(t):03d}-001" if float(t).is_integer() else f"MULASSIS-ISS-T{t:g}-001")
        nf = a.import_niel or (cfg.get("damage", {}).get("niel_files") or {}).get("proton")
        if not nf:
            ap.error("give --import-niel (the config has no damage.niel_files.proton)")
        blocks = pd.read_csv(Path(a.inputs_dir) / "mulassis_blocks.csv", comment="#")
        reports = json.loads((Path(a.inputs_dir) / "mulassis_reports.json").read_text(encoding="utf-8"))
        print(json.dumps(write_import(cfg, blocks, reports, a.write_import, a.planar_time, a.dose_time, run_id, nf), indent=1, default=float))
        return 0
    res = run(a.config, a.inputs_dir, a.niel_dir, a.out_dir, a.run_time, a.planar_time)
    pd.set_option("display.width", 250, "display.max_columns", 30, "display.float_format", lambda x: f"{x:.4e}")
    print(res["evidence"].to_string(index=False))
    print(res["table"][["pairing", "scenario", "ddd_model_MeV_g", "ddd_mulassis_MeV_g", "mulassis_stat_1sigma_MeV_g", "abs_diff_MeV_g", "pct_diff_vs_mulassis"]].to_string(index=False))
    print(json.dumps(res["summary"], indent=1, default=float))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
