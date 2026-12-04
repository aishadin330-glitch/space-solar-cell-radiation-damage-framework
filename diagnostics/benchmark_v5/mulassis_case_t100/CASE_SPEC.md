# Matched MULASSIS case: coverglass = 100 um (run_id MULASSIS-ISS-T100-001)

ILLUSTRATIVE benchmark case. Built-in Dd and EOL power below use SYNTHETIC GaAs-derived NIEL and degradation placeholders (not perovskite data); the
requirement used elsewhere (263.17 W/m2 = 84 % of BOL 313.3 W/m2) is illustrative, not a project requirement.
Nothing in this folder is a MULASSIS result. The built-in reference run needs a valid stopping power for every layer (the build aborts otherwise); the sources are in the table below.

## 1. Ordered stack (planar slab, 1-D), radiation-facing layer first
| # | name | material | thickness (um) | density (g/cm3) | areal density (mg/cm2) | built-in stopping power |
|---|---|---|---|---|---|---|
| 1 | coverglass | SiO2 | 100 | 2.2 | 22 | NIST PSTAR table |
| 2 | Au | Au | 0.08 | 19.3 | 0.1544 | NIST PSTAR table |
| 3 | graphene | graphene | 0.025 | 2.25 | 0.005625 | NIST PSTAR table |
| 4 | perovskite | ThMA2MA2Pb3I10 | 0.6 | 1.85 | 0.111 | Bethe formula (built-in) |
| 5 | MoS2 | MoS2 | 0.03 | 4.78 | 0.01434 | Bethe formula (built-in) |
| 6 | FTO | FTO | 0.4 | 3.38 | 0.1352 | Bethe formula (built-in) |
| 7 | substrate_glass | SiO2 | 0.3 | 2.2 | 0.066 | NIST PSTAR table |

Layers using the Bethe fallback: perovskite, MoS2, FTO. All of them lie at or behind the active layer: they affect only the built-in dose values for those layers, not the shielded spectrum at the scoring surface.

Irradiation direction: protons enter the **front face of layer 1 (coverglass)** at normal incidence and travel through the layers in the order listed
(towards substrate_glass). Layers behind the active layer do not affect protons already scored at its entrance but are part of the stack identity and of the dose-by-layer export.

## 2. Scoring surface
Planar proton fluence **at boundary 4: the entrance of `perovskite`**, i.e. the surface between `graphene` and `perovskite` (boundary 1 is the front face of layer 1; boundary k+1 lies behind layer k).
Forward hemisphere only (0-180 deg, planar fluence); back-scattered particles are not scored. Dose per layer (Gy) is also needed for every layer in the table.

## 3. Source spectrum, units and normalisation
- Particle: proton only. File: `incident_proton_spectrum.csv`, taken from the built-in run's own incident spectrum (`builtin_run/spectra_proton.csv`), differential **mission-total** fluence in cm-2 MeV-1.
- Origin: SPENVIS project ISS_AP9AE9, AP9 mean trapped protons, 365 d, from `E:\An Integrated Radiation Damage Assessment Framework for Space Solar Cells\data\spenvis\protons_integral.dat`. SHA-256 fe999c37ffc621b38507423a4690d1ad5013910d16ade8f6e7049f1acd9b4085 (first 16 hex digits, fe999c37ffc621b3, go into both headers).
- Normalisation: the file is already multiplied by omni_to_planar_factor = 1, which means **the spectrum is used as normal-incidence planar fluence at full value (no angular reduction)**. Total incident fluence 8.528879e+09 cm-2 per mission (one year).
- Energy bounds: pipeline grid 0.01-1000 MeV, 20 bins per decade (100 bins). The incident spectrum is non-zero only from 0.1 to 1000 MeV (the SPENVIS table starts at that energy).
  Score MULASSIS from at most 0.01 MeV to at least 1000 MeV with bins at least as fine as the pipeline's; the importer treats `energy_MeV` as the sample point of each bin and rebins by interpolation, and anything outside the exported energy range is not counted.
  The built-in model reports 2.0660e+06 cm-2 reaching the active layer below 0.01 MeV (not counted); compare totals only after excluding that range from the MULASSIS result as well.
- Geometry in the headers: `normal_planar`. **MULASSIS source definition must match this case**: a mono-directional normal-incidence beam carrying the spectrum above, so that the boundary-1 planar proton fluence reproduces the incident total 8.5289e+09 cm-2.
  Check that FIRST. An isotropic-source run scored as planar fluence is a different case (factor 0.25 if the source is spherical-isotropic), would carry another omni_to_planar_factor and another incident spectrum, and the importer would refuse it.
  An existing thesis-folder run reproduced only about a quarter of the AP9 fluence at its boundary 1 (ratio 0.22-0.28 by energy): see `diagnostics/benchmark_v5/source_check.py` and its CSV; its cause is not settled.

## 4. What MULASSIS must export (native files, not PDF printouts)
1. The SPENVIS MULASSIS report (`spenvis_mlr.txt`: stack, source, histories, versions) and output (`spenvis_mlo.txt`) files.
2. Planar proton fluence at boundary 4: `Value` and `Error` are particles/cm2 PER BIN with Elo/Eup in keV. Convert for the importer: `energy_MeV` = Emean/1000 (or the bin centre) and
   `diff_fluence_cm2_MeV` = Value / ((Eup - Elo)/1000). Keep the per-bin `Error` and the number of histories; if a damage-weighted uncertainty is derived (per-bin errors folded with the same NIEL file), put it in `relative_stat_uncertainty_dd`.
3. Dose per layer (Gy) for every layer in the table, same run.
4. Save as `<mulassis-dir>/t100/shielded_proton.csv` (header: `header_shielded_proton.txt`) and `dose_by_layer.csv` (header: `header_dose_by_layer.txt`), same run_id. Fill in `histories` and `software`.

## 5. Comparing, in this order
Shielded spectrum at the scoring surface on common bins (`builtin_shielded_spectrum_at_entrance.csv`; low-energy region first; the benchmark writes `spectrum_comparison_t100.csv`) -> Dd with the SAME NIEL file -> EOL power with the SAME degradation file and BOL.
Built-in reference values (`builtin_reference_values.csv`): shielded fluence 1.735925e+09 cm-2, cut-off 3.1760 MeV, Dd 3.185300e+09 MeV/g (placeholder NIEL), EOL power 283.9278 W/m2 (placeholder).
Built-in transport limits: CSDA, primaries only, no secondaries, no nuclear-reaction losses, normal incidence; a difference to MULASSIS in the low-energy tail is the quantity under study.

## 6. Input hashes (SHA-256; full list and package-file hashes in MANIFEST.json)
- config: `paper_stack.yaml` `70846befad4daee7dc756e866e8afbc24ab43652f93bf49f0ccdbf83f1522877`
- spectrum_proton: `data/spenvis/protons_integral.dat` `fe999c37ffc621b38507423a4690d1ad5013910d16ade8f6e7049f1acd9b4085`
- niel_proton: `data/demo/niel_proton_GaAs_SYNTHETIC.csv` `9a0f757959a404beb0af504c3ae257b6e7272ec07494695fd2e3df3267df6528`
- degradation: `data/demo/degradation_SYNTHETIC.csv` `c79f571a64ee9d98acbb25b8a809d551f305913a076d63d1c336024669d309e0`
- pstar_SiO2: `data/reference/pstar_SiO2.csv` `75608e0b023312b7c8500c480ed8aeb2aba8ca13161e0ee4c9ffe5ceea16dd81`
- pstar_Au: `data/reference/pstar_Au.csv` `cefd8931699b158e060a6d989c101587813ca647b15826aad7fe7ef8d5a8038a`
- pstar_graphene: `data/reference/pstar_graphite.csv` `5365b882b93d9548f0f5ce5fa60889998cff78bac0187bb9bc0aa7d30b93c4b6`
