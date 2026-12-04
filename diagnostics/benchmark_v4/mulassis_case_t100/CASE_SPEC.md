# Matched MULASSIS case: coverglass 100 um (run_id MULASSIS-ISS-T100-001)

ILLUSTRATIVE benchmark. Anything computed from the built-in model uses PLACEHOLDER NIEL/degradation.
**Built-in reference values are unavailable:** Au: the Bethe fallback gives non-positive stopping power at 0.3 MeV (-36.6 MeV cm2/g, ln argument < 1). Register a tabulated stopping power in materials._TABULATED.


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
- Particle: proton only. Spectrum: `incident_proton_spectrum.csv` (mission-total differential fluence, cm-2 MeV-1; one-year ISS AP9 trapped protons from the
  SPENVIS project ISS_AP9AE9; already multiplied by omni_to_planar_factor = 1); total 8.52888e+09 cm-2.
  Hash of the SPENVIS file this derives from: `fe999c37ffc621b3` (goes into both headers).
- Geometry: `normal_planar`. State exactly how the MULASSIS source was defined (mono-directional at 0 deg, or isotropic) and make boundary 1
  reproduce the incident fluence above: **check boundary-1 total proton fluence >= 0.1 MeV equals 8.5289e+09 cm-2 before trusting anything else**.
  (An existing run in the thesis folder gives only 0.26x the AP9 fluence at its boundary 1, see `inspect_existing_mulassis.py`.)

## What MULASSIS must export
1. The SPENVIS MULASSIS **report file** (`spenvis_mlr.txt`) and **output file** (`spenvis_mlo.txt`) in native text, not PDF printouts: the report holds the stack and source.
2. Planar fluence analysis of **protons at boundary 4** (the entrance of `perovskite`: boundary 1 is the front face, boundary k+1 lies behind layer k), 0-180 deg.
   MULASSIS reports `Value` and `Error` as particles/cm2 PER BIN with Elo/Eup in keV. Convert for the importer: `energy_MeV` = Emean/1000 (or bin centre)
   and `diff_fluence_cm2_MeV` = Value / ((Eup - Elo)/1000). Keep the per-bin `Error` and the number of histories.
3. Dose per layer (Gy) for every layer above, from the same run.
4. Put them in `<mulassis-dir>/t100/shielded_proton.csv` and `dose_by_layer.csv` with the header blocks in `header_*.txt` (same `run_id` in both).
   Add `relative_stat_uncertainty_dd` ONLY if you have a damage-weighted statistical uncertainty (from the per-bin errors and the NIEL table); the total-fluence
   uncertainty goes in `relative_stat_uncertainty_fluence` and is NOT used as a damage uncertainty.

## Compare in this order
shielded spectrum at the active-layer entrance on common bin boundaries (low-energy region first) -> Dd with the SAME NIEL file -> EOL power with the SAME
degradation file and BOL. A comparison also needs a valid built-in stopping power for the upstream gold layer (PSTAR table for Au).
