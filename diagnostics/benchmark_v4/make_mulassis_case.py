"""Prepare ONE matched MULASSIS case for a candidate coverglass thickness (nothing here runs MULASSIS).

    python diagnostics/benchmark_v4/make_mulassis_case.py <thickness_um> <run_id>

Writes diagnostics/benchmark_v4/mulassis_case_t<thickness>/ :
  CASE_SPEC.md                    layers (front first), incident spectrum, geometry, boundary to score, conversion, what to export
  incident_proton_spectrum.csv    planar-scaled mission-total spectrum to use as the MULASSIS source
  header_shielded_proton.txt      header block for shielded_proton.csv
  header_dose_by_layer.txt        header block for dose_by_layer.csv
  builtin_reference_values.csv    built-in model values to compare AFTER MULASSIS is run (or why they are unavailable)
"""
import sys
from pathlib import Path

sys.path.insert(0, ".")
import pandas as pd  # noqa: E402

from src import config, materials, spectrum, transport  # noqa: E402
from src.model import Spectrum  # noqa: E402
from src.run_pipeline import _sha, run  # noqa: E402

t, run_id = float(sys.argv[1]), sys.argv[2]
cfg = config.load("paper_stack.yaml")
cfg["cell"]["layers"][0]["thickness_um"] = t
out = Path(f"diagnostics/benchmark_v4/mulassis_case_t{t:g}")
out.mkdir(parents=True, exist_ok=True)
sp = cfg["mission"]["spectra"][0]
sha = _sha(sp["file"])
edges = spectrum.make_grid(**{k: cfg["spectrum"][k] for k in ("energy_min_MeV", "energy_max_MeV", "bins_per_decade")})
E, v = spectrum.parse_spenvis(sp["file"], sp["energy_col"], sp["value_col"])
phi = spectrum.rebin_integral(E, v, edges) * cfg["transport"]["omni_to_planar_factor"]
spec = Spectrum("proton", edges, phi)
pd.DataFrame({"energy_lo_MeV": edges[:-1], "energy_hi_MeV": edges[1:], "diff_fluence_cm2_MeV": phi}).to_csv(out / "incident_proton_spectrum.csv", index=False)
hd = transport.import_header(cfg, "proton", run_id, sha)
(out / "header_shielded_proton.txt").write_text(hd, encoding="utf-8")
(out / "header_dose_by_layer.txt").write_text("".join(ln + "\n" for ln in hd.splitlines() if ln[2:].split(":")[0] in ("run_id", "stack", "incident_spectrum_sha256_16")), encoding="utf-8")
try:
    r = run(cfg, out / "_builtin_run")
    d = pd.read_csv(out / "_builtin_run" / "damage.csv")
    dose = pd.read_csv(out / "_builtin_run" / "dose_by_layer.csv")
    ref = pd.DataFrame([{"quantity": "incident proton fluence (planar-scaled), cm-2", "builtin": spec.total_fluence},
                        {"quantity": "shielded fluence at active-layer entrance, cm-2", "builtin": d.shielded_fluence_cm2[0]},
                        {"quantity": "Dd, MeV/g (placeholder NIEL!)", "builtin": r["dd_MeV_g"]},
                        {"quantity": "EOL power, W per m2 (placeholder degradation!)", "builtin": r["eol_power_W"]}]
                       + [{"quantity": f"TID {x.layer}, Gy", "builtin": x.dose_Gy} for x in dose.itertuples()])
    ref_note = ""
except materials.StoppingModelError as e:
    ref = pd.DataFrame([{"quantity": "built-in reference values", "builtin": f"UNAVAILABLE: {e}"},
                        {"quantity": "incident proton fluence (planar-scaled), cm-2", "builtin": spec.total_fluence}])
    ref_note = f"\n**Built-in reference values are unavailable:** {e}\n"
ref.to_csv(out / "builtin_reference_values.csv", index=False)
names = [L["name"] for L in cfg["cell"]["layers"]]
boundary = names.index(cfg["cell"]["active_layer"]) + 1       # boundary 1 = front face; boundary k+1 = behind layer k
rows = "\n".join(f"| {i+1} | {L['name']} | {L['material']} | {L['thickness_um']:g} | {L['density_g_cm3']:g} | {L['density_g_cm3']*L['thickness_um']*1e-1:.5g} |"
                 for i, L in enumerate(cfg["cell"]["layers"]))
(out / "CASE_SPEC.md").write_text(f"""# Matched MULASSIS case: coverglass {t:g} um (run_id {run_id})

ILLUSTRATIVE benchmark. Anything computed from the built-in model uses PLACEHOLDER NIEL/degradation.{ref_note}

## Layers, radiation-facing layer first (planar slab, 1-D)
| # | name | material | thickness (um) | density (g/cm3) | areal density (mg/cm2) |
|---|---|---|---|---|---|
{rows}

## Source
- Particle: proton only. Spectrum: `incident_proton_spectrum.csv` (mission-total differential fluence, cm-2 MeV-1; one-year ISS AP9 trapped protons from the
  SPENVIS project ISS_AP9AE9; already multiplied by omni_to_planar_factor = {cfg['transport']['omni_to_planar_factor']:g}); total {spec.total_fluence:.5e} cm-2.
  Hash of the SPENVIS file this derives from: `{sha}` (goes into both headers).
- Geometry: `{cfg['transport']['geometry']}`. State exactly how the MULASSIS source was defined (mono-directional at 0 deg, or isotropic) and make boundary 1
  reproduce the incident fluence above: **check boundary-1 total proton fluence >= 0.1 MeV equals {spec.total_fluence:.4e} cm-2 before trusting anything else**.
  (An existing run in the thesis folder gives only 0.26x the AP9 fluence at its boundary 1, see `inspect_existing_mulassis.py`.)

## What MULASSIS must export
1. The SPENVIS MULASSIS **report file** (`spenvis_mlr.txt`) and **output file** (`spenvis_mlo.txt`) in native text, not PDF printouts: the report holds the stack and source.
2. Planar fluence analysis of **protons at boundary {boundary}** (the entrance of `{cfg['cell']['active_layer']}`: boundary 1 is the front face, boundary k+1 lies behind layer k), 0-180 deg.
   MULASSIS reports `Value` and `Error` as particles/cm2 PER BIN with Elo/Eup in keV. Convert for the importer: `energy_MeV` = Emean/1000 (or bin centre)
   and `diff_fluence_cm2_MeV` = Value / ((Eup - Elo)/1000). Keep the per-bin `Error` and the number of histories.
3. Dose per layer (Gy) for every layer above, from the same run.
4. Put them in `<mulassis-dir>/t{t:g}/shielded_proton.csv` and `dose_by_layer.csv` with the header blocks in `header_*.txt` (same `run_id` in both).
   Add `relative_stat_uncertainty_dd` ONLY if you have a damage-weighted statistical uncertainty (from the per-bin errors and the NIEL table); the total-fluence
   uncertainty goes in `relative_stat_uncertainty_fluence` and is NOT used as a damage uncertainty.

## Compare in this order
shielded spectrum at the active-layer entrance on common bin boundaries (low-energy region first) -> Dd with the SAME NIEL file -> EOL power with the SAME
degradation file and BOL. A comparison also needs a valid built-in stopping power for the upstream gold layer (PSTAR table for Au).
""", encoding="utf-8")
print(out)
