"""Transport through the layer stack (front layer first).

'csda': built-in straight-ahead proton model (Bethe stopping, normal incidence, local energy
deposition, no secondaries or nuclear losses). A stand-in so the pipeline runs without Geant4;
use 'import' with MULASSIS results for reported numbers.
'import': read shielded spectra and dose by layer exported from MULASSIS into simple CSVs
(shielded: energy_MeV, diff_fluence_cm2_MeV; dose: layer, particle, dose_Gy).
"""
import math

import numpy as np
import pandas as pd

from . import damage, materials
from .spectrum import rebin


def csda(spec_in, layers, active, points_per_decade=6400):
    """Returns (shielded phi on spec_in's grid at the active-layer entrance, dose rows, lost).

    Incident energies are sampled at `points_per_decade` (log-spaced, flat phi inside each bin),
    independent of the output grid: the near-cut-off tail is hypersensitive to incident energy and
    the result must not depend on how coarse the output bins are. `lost` lists particles that
    reach the active layer with an energy outside the grid (np.histogram would drop them silently):
    {'energy_MeV': ..., 'fluence_cm2': ...}."""
    edges = spec_in.edges_MeV
    nb = len(edges) - 1
    sub = max(1, math.ceil(points_per_decade * np.log10(edges[-1] / edges[0]) / nb))
    fe = np.concatenate([np.geomspace(a, b, sub, endpoint=False) for a, b in zip(edges[:-1], edges[1:])] + [edges[-1:]])
    N = np.repeat(spec_in.phi, sub) * np.diff(fe)  # fluence per sub-bin, cm^-2
    E, Ein, rows = np.sqrt(fe[:-1] * fe[1:]), None, []
    for L in layers:
        if L["name"] == active:
            Ein = E.copy()
        areal = L["density_g_cm3"] * L["thickness_um"] * 1e-4  # g/cm^2
        Eout = materials.slab_exit(E, materials.layer_model(L), areal)
        # dose_Gy = TOTAL deposited dose: every MeV the primary loses (electronic + nuclear stopping) is assumed deposited in the layer where
        # it is lost (local deposition; no secondaries, no escaping energy). dose_electronic_Gy keeps only the electronic share.
        rows.append({"layer": L["name"], "particle": spec_in.particle, "dose_Gy": damage.tid_gy(N, E - Eout, areal),
                     "dose_electronic_Gy": damage.tid_gy(N, materials.electronic_loss(E, Eout, materials.layer_model(L)), areal)})
        E = Eout
    inside = (Ein >= edges[0]) & (Ein <= edges[-1])
    lost_mask = (Ein > 0) & ~inside
    phi = np.histogram(Ein[inside], bins=edges, weights=N[inside])[0] / np.diff(edges)
    return phi, rows, {"energy_MeV": Ein[lost_mask], "fluence_cm2": N[lost_mask]}


class ImportMismatch(ValueError):
    """An imported transport file does not belong to the configured case."""


SHIELDED_REQUIRED = ("run_id", "particle", "scoring_layer", "scoring_surface", "stack", "geometry", "omni_to_planar_factor",
                     "incident_spectrum_sha256_16", "fluence_basis", "histories", "software")
DOSE_REQUIRED = ("run_id", "stack", "incident_spectrum_sha256_16")


def _meta(path):
    """Header lines '# key: value' of an import CSV."""
    meta = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.startswith("#"):
                break
            if ":" in line:
                k, v = line[1:].split(":", 1)
                meta[k.strip()] = v.strip()
    return meta


def stack_string(layers):
    """Ordered stack, front (radiation-facing) layer first: 'name|material|thickness_um|density_g_cm3; ...'."""
    return "; ".join(f"{L['name']}|{L['material']}|{L['thickness_um']:.10g}|{L['density_g_cm3']:.10g}" for L in layers)


def _parse_stack(text):
    try:
        out = []
        for item in text.split(";"):
            name, material, t, rho = (x.strip() for x in item.split("|"))
            out.append((name, material, float(t), float(rho)))
        return out
    except ValueError as e:
        raise ImportMismatch(f"stack header must read 'name|material|thickness_um|density_g_cm3; ...': {text!r}") from e


SHIELDED_COLUMNS = ("energy_MeV", "diff_fluence_cm2_MeV")
DOSE_COLUMNS = ("layer", "particle", "dose_Gy")


def _read_table(path, required):
    """Read a CSV with '#' header lines, selecting the declared columns BY NAME (any order). Rejects missing or duplicated
    declared columns and any value that is not a finite number in a numeric column."""
    import io
    lines = [ln for ln in open(path, encoding="utf-8").read().splitlines(True) if ln.strip() and not ln.startswith("#")]
    if not lines:
        raise ImportMismatch(f"{path}: no data")
    header = [h.strip() for h in lines[0].split(",")]
    for name in required:
        n = header.count(name)
        if n == 0:
            raise ImportMismatch(f"{path}: required column {name!r} missing (found {header})")
        if n > 1:
            raise ImportMismatch(f"{path}: column {name!r} appears {n} times: ambiguous")
    df = pd.read_csv(io.StringIO("".join(lines)), skipinitialspace=True)
    df.columns = [c.strip() for c in df.columns]
    return df[list(required)]


def _numeric(df, col, path):
    try:
        v = pd.to_numeric(df[col], errors="raise").to_numpy(float)
    except (ValueError, TypeError) as e:
        raise ImportMismatch(f"{path}: column {col!r} contains non-numeric values") from e
    if not np.all(np.isfinite(v)):
        raise ImportMismatch(f"{path}: column {col!r} contains non-finite values (NaN/inf)")
    return v


def import_uncertainties(meta):
    """(relative 1-sigma on the TOTAL SHIELDED FLUENCE, relative 1-sigma on DISPLACEMENT DAMAGE); None = not provided.
    Only the damage-specific one can be propagated to power; a fluence uncertainty says nothing about Dd because the
    low-energy bins carry little fluence but much damage. The legacy key 'relative_stat_uncertainty' is ambiguous and refused."""
    if "relative_stat_uncertainty" in meta:
        raise ImportMismatch("header 'relative_stat_uncertainty' is ambiguous: use relative_stat_uncertainty_fluence (total shielded "
                             "fluence) and/or relative_stat_uncertainty_dd (displacement damage dose)")
    out = []
    for key in ("relative_stat_uncertainty_fluence", "relative_stat_uncertainty_dd"):
        if key not in meta:
            out.append(None)
            continue
        try:
            v = float(meta[key])
        except ValueError as e:
            raise ImportMismatch(f"header {key!r} is not a number: {meta[key]!r}") from e
        if not np.isfinite(v) or v < 0:
            raise ImportMismatch(f"header {key!r} must be a finite non-negative number, got {v}")
        out.append(v)
    return tuple(out)


def import_header(cfg, particle, run_id, incident_sha, histories="<fill in>", software="<fill in>"):
    """The header block a matched export must carry for this config (copy it into both files, then add your own
    histories/software and, if known, relative_stat_uncertainty_fluence / relative_stat_uncertainty_dd)."""
    t = cfg["transport"]
    d = {"run_id": run_id, "particle": particle, "scoring_layer": cfg["cell"]["active_layer"], "scoring_surface": "entrance",
         "stack": stack_string(cfg["cell"]["layers"]), "geometry": t["geometry"],
         "omni_to_planar_factor": f"{t['omni_to_planar_factor']:.10g}", "incident_spectrum_sha256_16": incident_sha,
         "fluence_basis": "mission_total_cm2", "histories": histories, "software": software}
    return "".join(f"# {k}: {v}\n" for k, v in d.items())


def read_import(spec_in, shielded_csv, dose_csv, layers, active, incident_sha, geometry, omni_factor):
    """Read MULASSIS results exported to CSV and refuse anything that does not match the configured case.

    Both files carry '# key: value' header lines (see import_header). Checks: every required field present;
    particle; scoring layer = cell.active_layer and scoring_surface 'entrance'; the ordered stack equals the config
    (name, material, thickness, density, in that order); geometry and omni_to_planar_factor equal the config;
    incident_spectrum_sha256_16 equals the hash of the configured spectrum file; fluence_basis 'mission_total_cm2';
    the dose file has the same run_id, stack and incident hash as the shielded file (so files from different
    transport runs cannot be paired) and lists exactly the configured layers; shielded fluence <= incident.
    Optional headers: relative_stat_uncertainty_fluence (1 sigma, total shielded fluence) and relative_stat_uncertainty_dd (1 sigma,
    displacement damage dose); see import_uncertainties. Data columns are selected by name, in any order:
    shielded energy_MeV, diff_fluence_cm2_MeV; dose layer, particle, dose_Gy. If energy_MeV equals the pipeline's geometric bin centres (relative 1e-9) the
    values are taken as the bin-average differential fluence (exact, no interpolation); on any other grid the values are interpolated and re-binned."""
    m, md = _meta(shielded_csv), _meta(dose_csv)
    for name, meta, req in ((shielded_csv, m, SHIELDED_REQUIRED), (dose_csv, md, DOSE_REQUIRED)):
        miss = [k for k in req if k not in meta]
        if miss:
            raise ImportMismatch(f"{name}: missing header fields {miss}")
    if m["particle"] != spec_in.particle:
        raise ImportMismatch(f"{shielded_csv}: particle {m['particle']!r}, expected {spec_in.particle!r}")
    if m["scoring_layer"] != active or m["scoring_surface"] != "entrance":
        raise ImportMismatch(f"{shielded_csv}: scored in {m['scoring_layer']!r} at {m['scoring_surface']!r}, "
                             f"expected the entrance of the active layer {active!r}")
    if m["fluence_basis"] != "mission_total_cm2":
        raise ImportMismatch(f"{shielded_csv}: fluence_basis must be 'mission_total_cm2', got {m['fluence_basis']!r}")
    if m["geometry"] != geometry or abs(float(m["omni_to_planar_factor"]) - omni_factor) > 1e-9:
        raise ImportMismatch(f"{shielded_csv}: geometry {m['geometry']!r}/factor {m['omni_to_planar_factor']} "
                             f"differ from the config ({geometry!r}/{omni_factor})")
    if m["incident_spectrum_sha256_16"] != incident_sha:
        raise ImportMismatch(f"{shielded_csv}: incident spectrum hash {m['incident_spectrum_sha256_16']} is not that of "
                             f"the configured spectrum file ({incident_sha})")
    got = _parse_stack(m["stack"])
    want = [(L["name"], L["material"], float(L["thickness_um"]), float(L["density_g_cm3"])) for L in layers]
    ok = len(got) == len(want) and all(g[0] == w[0] and g[1] == w[1] and abs(g[2] - w[2]) <= 1e-6 * w[2]
                                       and abs(g[3] - w[3]) <= 1e-6 * w[3] for g, w in zip(got, want))
    if not ok:
        raise ImportMismatch(f"{shielded_csv}: ordered stack {got} does not match the configured stack {want}")
    for k in ("run_id", "incident_spectrum_sha256_16"):
        if md[k] != m[k]:
            raise ImportMismatch(f"{dose_csv}: {k} {md[k]!r} differs from the shielded file's {m[k]!r}: not the same transport run")
    if _parse_stack(md["stack"]) != got:
        raise ImportMismatch(f"{dose_csv}: stack differs from the shielded file's: not the same transport run")
    import_uncertainties(m)  # validates the optional uncertainty headers (and refuses the ambiguous legacy key)
    df = _read_table(shielded_csv, SHIELDED_COLUMNS)
    E, v = _numeric(df, "energy_MeV", shielded_csv), _numeric(df, "diff_fluence_cm2_MeV", shielded_csv)
    if len(E) < 2:
        raise ImportMismatch(f"{shielded_csv}: need at least 2 rows")
    if np.any(E <= 0):
        raise ImportMismatch(f"{shielded_csv}: energies must be positive")
    if np.any(np.diff(E) <= 0):
        raise ImportMismatch(f"{shielded_csv}: energies must be strictly increasing")
    if np.any(v < 0):
        raise ImportMismatch(f"{shielded_csv}: negative differential fluence")
    if len(E) == len(spec_in.edges_MeV) - 1 and np.allclose(E, spec_in.energy_MeV, rtol=1e-9, atol=0):
        phi = v  # sample points ARE the bin centres: the values are the bin averages, so nothing is interpolated and per-bin fluence is conserved exactly
    else:
        phi = rebin(E, v, spec_in.edges_MeV)
    if (phi * np.diff(spec_in.edges_MeV)).sum() > 1.01 * spec_in.total_fluence:
        raise ImportMismatch(f"{shielded_csv}: shielded fluence exceeds the incident fluence")
    dose = _read_table(dose_csv, DOSE_COLUMNS)
    dose["dose_Gy"] = _numeric(dose, "dose_Gy", dose_csv)
    if np.any(dose.dose_Gy < 0):
        raise ImportMismatch(f"{dose_csv}: negative dose")
    dose["layer"], dose["particle"] = dose["layer"].astype(str).str.strip(), dose["particle"].astype(str).str.strip()
    dose = dose[dose.particle == spec_in.particle]
    if set(dose.layer) != {w[0] for w in want}:
        raise ImportMismatch(f"{dose_csv}: layers {sorted(set(dose.layer))} do not match the configured {[w[0] for w in want]}")
    return phi, dose[["layer", "particle", "dose_Gy"]].to_dict("records"), m


def cutoff_MeV(spec_in, layers, active):
    """Smallest incident proton energy that reaches the active layer (Bethe model, normal incidence)."""
    E = np.geomspace(spec_in.edges_MeV[0], spec_in.edges_MeV[-1], 4000)
    Ein = E.copy()
    for L in layers:
        if L["name"] == active:
            break
        Ein = materials.slab_exit(Ein, materials.layer_model(L), L["density_g_cm3"] * L["thickness_um"] * 1e-4)
    return float(E[Ein > 0].min()) if np.any(Ein > 0) else float("inf")
