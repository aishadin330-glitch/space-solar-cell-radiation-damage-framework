"""Prepare ONE matched MULASSIS case for a candidate coverglass thickness (nothing here runs MULASSIS).

    python diagnostics/benchmark_v2/make_mulassis_case.py <thickness_um> <run_id>

Writes diagnostics/benchmark_v2/mulassis_case_t<thickness>/ :
  CASE_SPEC.md                    layers (front first), incident spectrum, geometry, scoring, what to export
  incident_proton_spectrum.csv    the planar-scaled mission-total spectrum to use as the MULASSIS source
  header_shielded_proton.txt      header block for shielded_proton.csv (paste above the data columns)
  header_dose_by_layer.txt        header block for dose_by_layer.csv
  builtin_reference_values.csv    what the built-in model gives for this case (to compare AFTER MULASSIS is run)
"""
import sys
from pathlib import Path

sys.path.insert(0, ".")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import config, spectrum, transport  # noqa: E402
from src.model import Spectrum  # noqa: E402
from src.run_pipeline import _sha, run  # noqa: E402

t, run_id = float(sys.argv[1]), sys.argv[2]
cfg = config.load("paper_stack.yaml")
cfg["cell"]["layers"][0]["thickness_um"] = t
out = Path(f"diagnostics/benchmark_v2/mulassis_case_t{t:g}")
out.mkdir(parents=True, exist_ok=True)
sp = cfg["mission"]["spectra"][0]
sha = _sha(sp["file"])
edges = spectrum.make_grid(**{k: cfg["spectrum"][k] for k in ("energy_min_MeV", "energy_max_MeV", "bins_per_decade")})
E, v = spectrum.parse_spenvis(sp["file"], sp["energy_col"], sp["value_col"])
phi = spectrum.rebin_integral(E, v, edges) * cfg["transport"]["omni_to_planar_factor"]
spec = Spectrum("proton", edges, phi)
pd.DataFrame({"energy_lo_MeV": edges[:-1], "energy_hi_MeV": edges[1:], "diff_fluence_cm2_MeV": phi}).to_csv(out / "incident_proton_spectrum.csv", index=False)
(out / "header_shielded_proton.txt").write_text(transport.import_header(cfg, "proton", run_id, sha), encoding="utf-8")
hd = transport.import_header(cfg, "proton", run_id, sha)
(out / "header_dose_by_layer.txt").write_text("".join(l + "\n" for l in hd.splitlines() if l.split(":")[0][2:] in ("run_id", "stack", "incident_spectrum_sha256_16")), encoding="utf-8")
r = run(cfg, out / "_builtin_run")
d = pd.read_csv(out / "_builtin_run" / "damage.csv")
dose = pd.read_csv(out / "_builtin_run" / "dose_by_layer.csv")
ref = pd.DataFrame([{"quantity": "incident proton fluence (planar-scaled), cm-2", "builtin": spec.total_fluence},
                    {"quantity": "shielded fluence at active-layer entrance, cm-2", "builtin": d.shielded_fluence_cm2[0]},
                    {"quantity": "Dd, MeV/g (placeholder NIEL!)", "builtin": r["dd_MeV_g"]},
                    {"quantity": "EOL power, W per m2 (placeholder degradation!)", "builtin": r["eol_power_W"]}]
                   + [{"quantity": f"TID {x.layer}, Gy", "builtin": x.dose_Gy} for x in dose.itertuples()])
ref.to_csv(out / "builtin_reference_values.csv", index=False)
rows = "\n".join(f"| {i+1} | {L['name']} | {L['material']} | {L['thickness_um']:g} | {L['density_g_cm3']:g} | {L['density_g_cm3']*L['thickness_um']*1e-1:.5g} |"
                 for i, L in enumerate(cfg["cell"]["layers"]))
(out / "CASE_SPEC.md").write_text(f"""# Matched MULASSIS case: coverglass {t:g} um (run_id {run_id})

ILLUSTRATIVE benchmark. The built-in numbers in `builtin_reference_values.csv` use PLACEHOLDER NIEL/degradation.

## Layers, radiation-facing layer first (planar slab, 1-D)
| # | name | material | thickness (um) | density (g/cm3) | areal density (mg/cm2) |
|---|---|---|---|---|---|
{rows}

## Source
- Particle: proton only. Spectrum: `incident_proton_spectrum.csv` (mission-total differential fluence, cm-2 MeV-1, one-year ISS AP9
  trapped protons; already multiplied by omni_to_planar_factor = {cfg['transport']['omni_to_planar_factor']:g}); total {spec.total_fluence:.5e} cm-2.
  Hash of the SPENVIS file this derives from: `{sha}` (goes into both headers).
- Geometry: `{cfg['transport']['geometry']}`: normal incidence onto the first layer. State in the MULASSIS run exactly how the source was set
  (e.g. mono-directional beam at 0 deg versus isotropic), and re-derive `omni_to_planar_factor` if it differs; the import will refuse a mismatch.

## Export (two CSVs; headers in `header_*.txt`, same `run_id` in both)
1. `shielded_proton.csv`: proton fluence spectrum scored at the ENTRANCE of layer `{cfg['cell']['active_layer']}`, columns `energy_MeV, diff_fluence_cm2_MeV`,
   normalised to the mission-total fluence above (not per incident particle). Record histories and the relative statistical uncertainty.
2. `dose_by_layer.csv`: columns `layer, particle, dose_Gy` for every layer above, from the same MULASSIS run.
Then place them in `<mulassis-dir>/t{t:g}/` and run `python -m src.benchmark ... --mulassis-dir <mulassis-dir>`.

## Compare in this order
shielded spectrum (cut-off energy and shape) -> Dd with the SAME NIEL file -> EOL power with the SAME degradation file and BOL.
""", encoding="utf-8")
print(out)
