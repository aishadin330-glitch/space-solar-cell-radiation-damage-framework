# Plan for one independently checked real baseline case

Review only: no source, config or data file was changed. Nothing below claims that MULASSIS, SR-NIEL or SRIM was run; the only things I ran were this project's own code (listed where used). **Synthetic outputs (`data/demo/*_SYNTHETIC.*`, `mission.yaml` results) are never used as references.**

## 0. What the repository actually contains (verified in files)

| Item | Implemented | Evidence |
|---|---|---|
| Config validation, SPENVIS text parser (numeric columns), fluence-conserving re-binning, TID/Dd/equivalent fluence, degradation interpolation, HDF5/CSV, plots, sweeps | Yes | `src/*.py`, 23 tests |
| Proton transport | Built-in CSDA stand-in only: Bethe stopping, normal incidence, no straggling/secondaries/nuclear losses; protons only (`csda` rejects electrons) | `transport.py`, `config.py` |
| MULASSIS | **Import only**, from two CSVs whose format *this project defined* (`energy_MeV, diff_fluence_cm2_MeV`; `layer, particle, dose_Gy`). No macro generator, no parser for native MULASSIS output, no run mode | `transport.read_import`, README |
| SR-NIEL | **No code.** A NIEL CSV (`energy_MeV, niel_MeV_cm2_g`) is loaded; the demo one is synthetic | `niel.py`, `data/demo` |
| SRIM/TRIM | **Not implemented**; only the built-in Bethe range exists (`materials.range_g_cm2`) | README |
| Streamlit demo | Not built | README |
| Demo cell | `mission.yaml`: `technology: triple_junction` but one 5 µm GaAs layer is the active region. The label overstates the model | `mission.yaml` lines 18, 23 |
| ISS baseline | `iss.yaml`: real AP9 spectra (transcribed from your SPENVIS report PDF), perovskite stack with assumptions, **placeholder NIEL and degradation files** | `iss.yaml` |
| `duration_years` | Used only to label the time axis (`run_pipeline.py:106`); never compared with the SPENVIS mission length | grep |
| Run-folder contents | Raw spectrum is copied. The NIEL, degradation and any MULASSIS-import files are **not** copied; `resolved_config.yaml` stores absolute `E:\…` paths; no package versions or code hash are recorded | `results/iss_baseline_20261202-220139/` |
| README | Says the SPENVIS parser is untested on a real download (partly outdated: it was run on transcribed AP9 tables, not on the native `spenvis_tri.txt`), and attributes grid sensitivity to stopping protons (not supported by the diagnostics in `diagnostics/grid_sensitivity/REPORT.md`) | README |

## 1. Baseline specification

**One mission (already fixed by your SPENVIS project `ISS_AP9AE9`):** ISS TLE orbit, perigee 418.5 km, apogee 444.2 km, inclination 51.65°, 365 days from 28 Nov 2026, AP9/AE9 "mean" mode, IGRF(2012) + Olson-Pfitzer quiet field (all from the report file you gave me). Open points: (a) "mean" is not a design-margin percentile; state that choice; (b) trapped particles only, no solar protons or cosmic rays; at 51.6° inclination solar protons are not negligible for a thin-shielded cell, so state this as a scope limit or add a run; (c) duration = 1 year, so `duration_years: 1`; a multi-year mission needs a new SPENVIS run or an explicitly justified scaling.

**One identified cell: not yet defined.** The stack in `iss.yaml` (glass / FTO / MoS₂ / (ThMA)₂(MA)₂Pb₃I₁₀ / graphene / Au) comes from a device-simulation table, with thicknesses/densities partly assumed. For a *checked* baseline you need a cell with measured proton-irradiation data. Two options:

- **A (recommended for validation):** adopt as the baseline a cell whose irradiation measurements you can obtain, and use its real stack. The perovskite proton-tolerance literature (e.g. Miyazawa et al., iScience 2018) is a place to look, but I have not verified that its data are usable at the needed granularity.
- **B:** keep the simulated stack and call the result a *simulation-based prediction*; then the power prediction cannot be independently tested, only cross-checked against the device simulation.

**Mark as missing:** the cell's layer thicknesses/densities/composition from the source, the active-layer definition, BOL power/area, and any measured Isc/Voc/Pmax versus proton fluence for that cell.

**One layer stack:** list every layer front to back in µm and g/cm³ with a source for each number. **One duration:** 365 days.

### Evidence needed to justify one active region (GaAs demo, and the same logic for any cell)

1. *Layer-resolved check:* run Dd for the spectrum entering each junction (top/middle/bottom); if all agree within the Dd tolerance, one entrance spectrum is adequate. Without this, the single-region label is unsupported.
2. *Which junction limits power:* the degradation data are for the whole cell, so the NIEL must correspond to the junction that limits current. For a GaInP/GaAs/Ge triple junction that is a stated assumption needing a measured or published justification, not a default.
3. *Data match:* degradation measured on the same cell type and the same figure of merit (Pmax).
For the perovskite stack: the 450 nm absorber is a single layer, so a single active layer is natural; the MoS₂/graphene/FTO layers are shielding, not damage-weighted, unless you have evidence they control degradation.

### Required inputs

| Source | Needed | Units / normalisation | Provenance to record |
|---|---|---|---|
| SPENVIS (AP9/AE9) | Integral and differential trapped-proton (and electron) fluence for the mission | cm⁻² and cm⁻² MeV⁻¹, mission-total, omnidirectional (the file header carries `TRP_OMN 1`; confirm the meaning in the SPENVIS help); flux × mission seconds must equal fluence (verified for your tables to 0.2%) | project name, SPENVIS version (4.6.14.3590), run date, orbit, models, run mode, native `.txt`/report file kept unchanged |
| MULASSIS (via SPENVIS or standalone) | Dose per layer; shielded proton spectrum at the active-layer entrance | dose in the unit the file states (convert to Gy once, in one place); fluence per cm² of *what incident fluence* (state per-incident or per-mission); source type (isotropic vs planar slab); histories; physics list; Geant4 and MULASSIS version | report file (`spenvis_mlr.txt`), input geometry, seed, histories |
| SR-NIEL | NIEL(E) for protons in the *active material* (Coulomb plus hadronic; compounds via Bragg's rule); electrons if used | MeV cm² g⁻¹ (confirm in file header); displacement threshold energy per element: a thesis on III–V cells reports 21 eV as the NRL value for GaAs-based cells (check against Summers et al.); for Pb/I/C/N/S state yours and why | version/date of calculator, threshold energies, material composition and density |
| Cell irradiation data | Pmax (and Isc, Voc, FF) before/after proton irradiation at ≥2 energies and several fluences, normal incidence, AM0, stated temperature, cell area, stack, beam dosimetry uncertainty, post-irradiation recovery/annealing time (important for perovskites that may self-heal) | remaining factor = value/BOL; fluence in cm⁻²; energy in MeV | the paper/test report, table or figure used, digitisation method |

## 2. One-page validation table

Reference = a method that does **not** call the function under test. Blank = not available yet. "Pipeline value" is from the existing ISS run `results/iss_baseline_20261202-220139` (spectrum real; stack partly assumed; planar factor 1.0), not a validated number.

| Quantity | Independent reference method | Reference value | Pipeline value | % diff | Proposed tolerance | Rationale |
|---|---|---|---|---|---|---|
| Incident proton fluence ≥ 0.1 MeV (cm⁻²) | SPENVIS integral table (report file), read by eye/spreadsheet | 8.5289e9 | 8.5289e9 | ≈0 | ≤ 0.1% | integral type is conserved by construction; this checks parsing, units, grid coverage |
| ≥ 1 MeV | same table | 4.1114e9 | 4.1114e9 | ≈0 | ≤ 0.1% | catches column/unit mix-ups |
| ≥ 10 MeV | same table | 6.1057e8 | 6.1055e8 | −0.003% | ≤ 0.1% | catches re-binning loss at high energy |
| Proton fluence, differential vs integral table | integrate SPENVIS differential table (trapezoid, spreadsheet) | | | (≈ +6% vs the integral table above 0.1 MeV, from my earlier calculation) | report, do not "tolerate" | internal inconsistency of the SPENVIS tables; documents the conversion choice |
| TID in active layer (Gy) | (a) spreadsheet: NIST PSTAR collision stopping power × (ρt) at each shielded energy, folded with the spectrum; (b) MULASSIS dose, same stack and spectrum | (a) (b) blank | 11.69 | | (a) ≤ 10%; (b) ≤ 20% | (a) same simplifications, different stopping data; (b) adds secondaries, straggling and geometry, so a looser bound; check that geometry/normalisation match first |
| Shielded fluence into active layer (cm⁻²) | MULASSIS output; hand check = incident fluence above the cut-off energy | blank | 1.71e9 (`damage.csv`, same run) | | ≤ 10% | pipeline built-in model has no nuclear loss; MULASSIS includes it |
| Dd (MeV/g) | (a) spreadsheet fold of the MULASSIS shielded spectrum × SR-NIEL table; (b) same with NIEL at each energy (no re-binning) | blank | blank (NIEL is a placeholder) | | (a) ≤ 2%; (b) ≤ 5% | (a) isolates integration/binning; (b) isolates the grid; the transport gap to MULASSIS gets its own entry above |
| Remaining Pmax at the mission Dd | measured Pmax of the cell after the equivalent proton exposure | blank | blank (degradation curve is a placeholder) | | start at 2 × cell-to-cell standard deviation of the measurements | cannot set a number until the scatter is known; do not copy this one |

Calculating each reference without the pipeline: fluence from the report file with a spreadsheet; TID from PSTAR (stopping power table) with the spectrum in a spreadsheet, treating layers sequentially; Dd from the saved MULASSIS spectrum and the SR-NIEL file in a spreadsheet; Pmax from the measurement table.

## 3. Verification versus predictive accuracy

- **Verification** answers "does the code compute what I meant?": the fluence check, the hand-calculated Dd and TID tests, and for example reproducing a degradation point that was used to build the curve (it only proves the interpolation).
- **Prediction** answers "is the physics + data right?" and needs a measurement not used to build the curve. Options, strongest first: (1) irradiate a cell at a proton energy or through a coverglass thickness that was *not* used to set the Pmax-versus-Dd curve, then compare predicted and measured remaining Pmax, testing whether Dd collapses different energies onto one curve; (2) hold back one fluence/energy point from the fit; (3) flight data. Note that the NRL method as implemented in SPENVIS is derived from monoenergetic, normally incident ground tests (Walters et al., NTRS 20090022289), so a mixed-spectrum or shielded test is the real test of the transport and folding.

## 4. SRIM/TRIM and the title

- NIEL does not come from SRIM; the plan needs SRIM only if you want a range cross-check. A fair single comparison:
  - energy 5 MeV; target SiO₂ at **2.20 g/cm³** (the density in your config); report **both** µm and mg/cm²;
  - define the ranges: SRIM prints a *projected* range, NIST PSTAR prints a *CSDA* range, and the pipeline (`materials.range_g_cm2`) computes a CSDA range. Compare CSDA with CSDA (pipeline vs PSTAR), and state SRIM's projected range separately; they differ slightly at MeV energies.
  - pipeline value for the check: **0.04575 g/cm² = 207.97 µm** (my run of the project function at 5 MeV, SiO₂, 2.20 g/cm³). Reference values: blank (not fetched).
- What one comparison can establish: the stopping-power model, density and unit conversion agree at one energy. It cannot validate transport through the stack, spectrum folding, geometry, NIEL, or the degradation prediction.
- **Title if the SRIM check is done:** *A Reproducible Workflow for Radiation Damage Assessment of Space Solar Cells: Linking SPENVIS Environments, MULASSIS Transport and SR-NIEL Displacement Damage, with an SRIM Range Cross-Check.*
- **Title if the workflow uses SR-NIEL tables without SRIM/TRIM:** *A Reproducible Workflow for End-of-Life Power Prediction of Space Solar Cells from SPENVIS Environments, MULASSIS Transport and SR-NIEL Displacement Damage.*
- Both avoid "integrated"/"coupling" claims that the code does not yet support: MULASSIS is only imported, not run, and the built-in transport is a stand-in.

## 5. Three modifications that most improve confidence (priority order)

1. **Make Dd stable and accountable (transport sampling + out-of-grid accounting).** Evidence: `diagnostics/grid_sensitivity/REPORT.md`: ±12% Dd noise at the default sampling, and 0.7% of surviving protons (32% of unbinned Dd) silently dropped below the grid minimum. Decouple sampling from the grid, report dropped fluence and Dd, and make the acceptance test use both Dd and EOL power. This is the largest known error and the cheapest to fix.
2. **Import validation, including mission duration.** Require the import CSVs to declare units, normalisation basis, histories and software version in a header; reject mismatches; reject shielded fluence larger than incident; parse the mission length from the SPENVIS file (the native file has `MIS_DUR`) and fail if `duration_years` disagrees. Today a 5-year config on a 1-year spectrum would run silently and under-predict damage fivefold.
3. **Self-contained run archive.** Copy every input (spectra, NIEL, degradation, import CSVs) into the run folder, store relative paths and a SHA-256 for each, and record Python/package versions and a code hash (the project is not under version control). Without this, a run folder cannot be re-run on another machine, which is research question RQ4.
Interface work (Streamlit) comes after these three, if at all; it adds no confidence.

## 6. Primary sources

- NIST PSTAR (ESTAR/PSTAR/ASTAR, SRD 124): https://www.nist.gov/pml/stopping-power-range-tables-electrons-protons-and-helium-ions
- SR-NIEL (INFN) via SPENVIS help: https://spenvis.oma.be/help/models/infn_niel.html (calculator at sr-niel.org)
- MULASSIS in SPENVIS: https://spenvis.oma.be/help/models/mulassis.html ; ESA user manual v02-00: https://space-env.esa.int/Manuals/Mulassis/ml-v02-00 ; paper to cite (per ESA page): DOI 10.1109/TNS.2002.805351 (IEEE Trans. Nucl. Sci. 2002)
- AE9/AP9/IRENE user's guide and documents: https://www.vdl.afrl.af.mil/programs/ae9ap9/documents.php
- NRL displacement damage dose method: Summers et al., https://ntrs.nasa.gov/citations/19950014107 ; implementation in SPENVIS, Walters et al.: https://ntrs.nasa.gov/api/citations/20090022289/downloads/20090022289.pdf ; SRIM used for low-energy proton damage in 3J cells, Messenger et al.: https://ntrs.nasa.gov/api/citations/20090022303/downloads/20090022303.pdf
- JPL Solar Cell Radiation Handbook (JPL 82-69): https://ntrs.nasa.gov/citations/19830006416
- SRIM: https://www.srim.org/ ; Ziegler, Ziegler, Biersack, Nucl. Instrum. Methods B 268 (2010) 1818, DOI 10.1016/j.nimb.2010.02.091 (DOI taken from an aggregator record; confirm at doi.org)
- Perovskite proton irradiation example: Miyazawa et al., iScience 2 (2018) 148: https://www.pubmed.gov/30428371/ (the records disagree on the DOI, so cite from the journal page and note the Table 1 erratum)

## 7. First concrete action

Write one paragraph for your supervisor deciding the **cell identity** (option A or B in section 1): which cell, which published or measured irradiation data you will validate against, and whether you can obtain it. Every other input, tolerance and the choice of title follows from that decision. After that, run MULASSIS through SPENVIS on your stack with the same AP9 spectrum and keep the report file as the first independent reference.
