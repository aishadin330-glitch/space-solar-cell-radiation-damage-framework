# Matched MULASSIS case: coverglass 100 um (run_id MULASSIS-ISS-T100-001)

ILLUSTRATIVE benchmark. The built-in numbers in `builtin_reference_values.csv` use PLACEHOLDER NIEL/degradation.

## Layers, radiation-facing layer first (planar slab, 1-D)
| # | name | material | thickness (um) | density (g/cm3) | areal density (mg/cm2) |
|---|---|---|---|---|---|
| 1 | coverglass | SiO2 | 100 | 2.2 | 22 |
| 2 | Au | Au | 0.08 | 19.3 | 0.1544 |
| 3 | graphene | graphene | 0.025 | 2.25 | 0.005625 |
| 4 | perovskite | ThMA2MA2Pb3I10 | 0.6 | 1.85 | 0.111 |
| 5 | MoS2 | MoS2 | 0.03 | 4.78 | 0.01434 |
| 6 | FTO | FTO | 0.4 | 3.38 | 0.1352 |
| 7 | substrate_glass | SiO2 | 0.3 | 2.2 | 0.066 |

## Source
- Particle: proton only. Spectrum: `incident_proton_spectrum.csv` (mission-total differential fluence, cm-2 MeV-1, one-year ISS AP9
  trapped protons; already multiplied by omni_to_planar_factor = 1); total 8.52888e+09 cm-2.
  Hash of the SPENVIS file this derives from: `fe999c37ffc621b3` (goes into both headers).
- Geometry: `normal_planar`: normal incidence onto the first layer. State in the MULASSIS run exactly how the source was set
  (e.g. mono-directional beam at 0 deg versus isotropic), and re-derive `omni_to_planar_factor` if it differs; the import will refuse a mismatch.

## Export (two CSVs; headers in `header_*.txt`, same `run_id` in both)
1. `shielded_proton.csv`: proton fluence spectrum scored at the ENTRANCE of layer `perovskite`, columns `energy_MeV, diff_fluence_cm2_MeV`,
   normalised to the mission-total fluence above (not per incident particle). Record histories and the relative statistical uncertainty.
2. `dose_by_layer.csv`: columns `layer, particle, dose_Gy` for every layer above, from the same MULASSIS run.
Then place them in `<mulassis-dir>/t100/` and run `python -m src.benchmark ... --mulassis-dir <mulassis-dir>`.

## Compare in this order
shielded spectrum (cut-off energy and shape) -> Dd with the SAME NIEL file -> EOL power with the SAME degradation file and BOL.
