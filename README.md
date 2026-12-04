# Radiation damage assessment for space solar cells (perovskite cell, ISS proton environment)

**An independent, self-directed research project** (not a thesis submission): a Python framework that takes a space proton spectrum through a thin-film solar-cell stack, estimates absorbed dose and displacement damage, and checks the simplified transport model against MULASSIS (Geant4) with a preregistered, prospective benchmark. Folder names such as `thesis_assessment` are historical working names of an internal audit.

## Headline result (prospective benchmark, `diagnostics/benchmark_v9_predictive/`)
- Predictions for 10 um and 75 um SiO2 coverglass were **frozen and hashed before** the MULASSIS runs; acceptance criteria were locked first (ledger with SHA-256 and UTC times). Nothing was recalibrated afterwards.
- Perovskite absorbed dose, alternative (Bragg-additive PSTAR) model vs MULASSIS: error 2.59 % (10 um) and 0.19 % (75 um), against 31.2 % and 7.7 % for the original model, i.e. 89 % and 97 % smaller error. All pre-registered criteria P1-P9 pass at both thicknesses; the narrowest margin is the displacement-damage criterion at 75 um (4.83 % against 5 %).
- Outcome under the locked decision table: **predictive success** with the repeated T010 planar run. The first run had scored extra boundaries and was formally inconclusive; both attempts are kept and reported (the repeat is bit-identical on the scored boundaries, so it is not an independent replicate).
- **Limits:** the reference is MULASSIS itself (same Monte Carlo code), not an experiment; two interpolation thicknesses, one stack, one environment; the MULASSIS files are recovered SPENVIS text, not byte-authenticated; a persistent low-energy spectral deficit and Au-layer differences are unexplained. This is a consistency benchmark, not experimental validation.
- **Live app (no install):** https://coverglass-shielding-benchmark.streamlit.app/?view=v9 (Streamlit Community Cloud; a free app goes to sleep when idle, so the first load can take about a minute).
- GUI: `streamlit run app.py` and choose **Prospective benchmark (v9)** in the sidebar for the criteria, dose tables, figures and reports.

![Prospective benchmark page, Dose tab: outcome and perovskite dose errors for original and alternative models](docs/screenshots/gui_v9_overview.png)

![Prospective benchmark page, Criteria tab: the locked acceptance criteria and their results](docs/screenshots/gui_v9_criteria.png)

![Saved-benchmark view of the app: minimum coverglass thickness, candidate power and verdict](docs/screenshots/gui_saved_benchmark.png)

The GUI code is `app.py` plus `src/gui_core.py` (logic) and `src/gui_v9.py` (read-only v9 page); you can also run it locally (`pip install -r requirements.txt`, then `streamlit run app.py --server.address localhost`).
- Licence: MIT (see `LICENSE`) for the code and the original analysis. Third-party data keep their own terms: NIST PSTAR stopping-power tables, SPENVIS outputs, and values digitised from published papers (credited in `data/`); the fonts in `static/fonts/` are under the SIL Open Font License.
- Published papers are not redistributed (`literature/` keeps only the list, notes and extracted data); the SPENVIS/MULASSIS inputs come from the author's own runs.

Tests: `python -m pytest -q` (full suite: 267 passed, 1 skipped, 1 expected failure before the GUI results page was added; its 2 tests and the GUI tests pass separately).

---

# Radiation damage pipeline for space solar cells

One YAML config in, one run folder out: SPENVIS spectrum -> re-binning -> transport through the
cell stack -> TID, displacement damage dose (NRL Dd), equivalent fluence -> remaining Isc/Voc/Pmax
and EOL power. See `project-guideline-and-pipeline.md` for the plan this implements.

```powershell
pip install -r requirements.txt
python -m pytest -q
python -m src.run_pipeline mission.yaml
python -m src.run_pipeline mission.yaml --sweep cell.layers.coverglass.thickness_um=50,100,200
python -m src.run_pipeline mission.yaml --sweep spectrum.bins_per_decade=10,20,40
```

Each run folder (`results/<study>_<timestamp>/`) holds the resolved config, the raw spectrum
files unchanged, converted spectra, `results.h5`, CSV tables, `plots/` and `summary.md`.

## Status: what is real and what is a placeholder

| Piece | State |
| --- | --- |
| Config validation, spectrum parser, fluence-conserving re-binning, Dd/TID/equivalent fluence, degradation interpolation, plots, HDF5/CSV, sweeps | Implemented and tested (`tests/`) |
| Transport `csda` | Built-in stand-in: protons only, Bethe stopping, normal incidence, no secondaries/nuclear losses. Not MULASSIS. |
| Transport `import` | Reads MULASSIS results you export to two CSVs with a mandatory header (see *MULASSIS import format* below); anything that does not match the config is rejected. No parser for raw MULASSIS output files, no macro generator. |
| SRIM/TRIM | Not implemented. The proton range/cut-off check uses the built-in Bethe model. |
| SPENVIS parser | Tolerant numeric-column reader. Exercised on tables transcribed from a real AP9/AE9 report, not on a native `spenvis_tri.txt` (several blocks per file are refused). Check `energy_col`, `value_col` and units (MeV, cm^-2 MeV^-1). |
| `data/demo/*_SYNTHETIC.*` | Made-up numbers so the pipeline runs. Replace with real SPENVIS, SR-NIEL and degradation data. |
| Streamlit app (`app.py`, `src/gui_core.py`) | Local, single-user GUI for the minimum-coverglass-thickness question (see *Graphical interface*). Thin: it calls the backend and reads run artifacts. |

## Graphical interface (Streamlit, local)

Under **Run a new analysis → Lead-free paper architectures**, select one of the 13 absorber designs. The displayed PDF filename and note identify the chosen configuration. Layer thicknesses are in µm. The front SiO₂ coverglass and ISS spectrum are editable mission assumptions. Enter missing thicknesses and film mass densities in the layer editor. A paper substrate labeled Glass is separate from shielding coverglass.

For a material without a registered proton stopping model, upload its CSV under **Proton stopping tables for this stack**. Supply increasing positive `energy_MeV`, mass stopping powers `total` and `electronic` in MeV cm²/g, and `csda_g_cm2` in g/cm². Use tables covering the transport energy range. The configuration records each table in its layer's `stopping_file`. Transport-only analysis needs no degradation data. Power predictions additionally require absorber-specific NIEL, a cell-specific response curve, beginning-of-life power, and the power requirement.

```powershell
pip install -r requirements.txt
streamlit run app.py --server.address localhost
```

Streamlit opens `http://localhost:8501`. Workflow: choose a case (sidebar) -> review or upload inputs -> choose the analysis -> validate -> **Run analysis** -> read the decision -> download.

- **Explore saved benchmark** (default) opens an existing `benchmark.json` from `diagnostics/` or `gui_runs/` immediately and labels it a saved result; nothing is recomputed.
- **Run a new analysis**: presets *Synthetic demo* (`mission.yaml`) and *ISS perovskite case* (`paper_stack.yaml`), or *Custom configuration* (the layer table starts from the ISS stack as a template; you must upload your own spectrum;
  without both a NIEL table and a degradation curve only the transport comparison runs and no power decision is made; nothing is substituted).
  Enter your own data in step 2: spectrum (SPENVIS table, type integral/differential, column numbers), NIEL CSV (`energy_MeV, niel_MeV_cm2_g`), degradation CSV (`Dd_MeV_g, Isc, Voc, Pmax`), the ordered layer table
  (irradiated face first), BOL power, EOL requirement (W or W/m²; converting between them needs an explicit area) and the candidate thicknesses. Each input can be labelled measured / simulated / synthetic / unspecified;
  files whose names contain `SYNTHETIC` are always synthetic. Use the *illustrative requirement* checkbox for a requirement that is not documented.
- **Compare with MULASSIS** takes, per thickness, the exported shielded-spectrum CSV and dose-by-layer CSV (header and format as in *MULASSIS import format*; `python -m src.mulassis_case` writes the case and headers). The app **imports**
  MULASSIS results; it does not run MULASSIS. Rows are reported as accepted / missing / rejected with the importer's own message; a partial set (for example only 100 µm) shows the comparison for that thickness and states
  whether the overall minimum can be determined. Missing or rejected data never yield an agreement verdict.
- **Advanced**: convergence settings (backend defaults) and reuse of a matching convergence CSV. The default sweep is the slowest step (minutes for the ISS case); smaller lists run faster but change the numerical-variation estimate.
- Each run gets its own folder `gui_runs/<timestamp>_<id>/` (uploads unchanged, the configuration that was run, `gui_run.json` with labels and hashes, `results/`, `report.md`); earlier runs and the original data are never touched.
  Editing a widget or downloading a file never starts a run. Downloads (candidate comparison CSV, spectrum comparison CSV, benchmark JSON, resolved configuration, report with provenance and warnings) are read from the displayed run's files.
- Tests: `python -m pytest tests/test_gui_core.py tests/test_gui_app.py` (the latter drives the widgets with Streamlit's `AppTest`, no browser).

## Known limits

- Damage is evaluated with the spectrum entering the active layer, with NIEL taken at the bin centre.
- Built-in transport: protons that barely cross the cover glass arrive at the active layer with very
  little energy, and with no straggling the exit energy is a razor-sharp function of incident energy.
  Incident energies are therefore sampled at `transport.points_per_decade` (default 6400), independent of
  the output grid; fewer points made Dd swing by about 12% with the grid (diagnostics/grid_sensitivity).
- Particles reaching the active layer below `spectrum.energy_min_MeV` are not counted, but are reported
  (`lost_outside_grid_*` in `damage.csv`) and trigger a warning above 0.1% of fluence or 1% of Dd.
  With the synthetic NIEL this is about 29% of Dd; whether the tail matters needs real low-energy NIEL
  and a transport model with straggling (MULASSIS).
- Stopping power: SiO2 (cover glass, substrate glass), Au and graphene (PSTAR graphite) use NIST PSTAR tables (`data/reference/pstar_*.csv`, with provenance).
  Every other material (perovskite, MoS2, FTO, GaAs, ...) still uses the Bethe formula, which is 5-8% high from 0.3 to 5 MeV and far too low below 0.3 MeV (for SiO2: range 3.4x PSTAR
  at 0.1 MeV, +84% at 0.4 MeV, +18% at 1 MeV; strict expected-failure test in `tests/test_damage.py`), and is invalid for gold (it raises `StoppingModelError`).
  Layers in front of the active layer with only the Bethe fallback trigger a warning in the run. Register a PSTAR table in `materials._TABULATED` before trusting any other
  thick layer. Slab transport is exact CSDA range inversion; there is no straggling.
- Dose: `dose_Gy` in `dose_by_layer.csv` is the **total deposited dose under local deposition**: every MeV a primary proton loses (electronic plus nuclear stopping) is assumed
  deposited in the layer where it is lost; no secondaries, no escaping energy. `dose_electronic_Gy` keeps only the electronic-stopping share (integral of S_el/S_tot dE, from the
  PSTAR tables; for Bethe-fallback materials it equals the total by construction). Neither enters Dd or EOL power (tested).
- The paper's own SRIM curve (Kareem & Thaban 2025, Fig. 7a, digitized) sits about 29% above PSTAR at every energy for 2.2 g/cm3 glass; this is unexplained,
  and PSTAR is the reference used here.
- `omni_to_planar_factor` is a physics decision you must make and justify (see `mission.yaml`).
- One degradation curve against total Dd assumes protons and electrons collapse onto it.
- Dose over time is scaled linearly with mission fraction (not valid for solar particle events).

## MULASSIS import format (changed: the old header-less / `name=thickness` files are now rejected)

Every run writes `import_header_template_<particle>.txt` into its folder: the exact header block the config expects.
Copy it into **both** files, give both the same `run_id`, and fill in `histories` and `software`. Statistical uncertainty goes in
TWO distinct optional headers (1 sigma, relative): `relative_stat_uncertainty_fluence` (total shielded fluence; informational only) and
`relative_stat_uncertainty_dd` (displacement damage dose; the only one propagated to power). If `_dd` is absent the damage uncertainty is UNKNOWN,
never zero, and the candidate is unresolved. The old key `relative_stat_uncertainty` is ambiguous and is now refused.
The same block can be produced with `transport.import_header(cfg, "proton", "<run_id>", <sha of the spectrum file>)`.

`shielded_proton.csv`: header lines `# key: value` for `run_id, particle, scoring_layer` (= `cell.active_layer`),
`scoring_surface` (= `entrance`), `stack`, `geometry` (= `transport.geometry`, default `normal_planar`),
`omni_to_planar_factor`, `incident_spectrum_sha256_16` (hash of the configured spectrum file), `fluence_basis`
(= `mission_total_cm2`), `histories`, `software`; then columns `energy_MeV, diff_fluence_cm2_MeV`, read BY NAME in any order (extra columns are
ignored; a missing or duplicated declared column, non-finite values, energies that are not positive and strictly increasing, or negative
fluence are rejected before rebinning). SPENVIS MULASSIS reports fluence per bin: divide by the bin width in MeV.
`stack` is the ordered stack, radiation-facing layer first: `name|material|thickness_um|density_g_cm3; ...`.

`dose_by_layer.csv`: header lines `run_id`, `stack`, `incident_spectrum_sha256_16` (must equal the shielded file's, so
files from different transport runs cannot be paired); then columns `layer, particle, dose_Gy` for every configured layer.

Rejected with `transport.ImportMismatch`: missing fields, wrong particle, scoring layer or surface, geometry or
planar factor, different incident spectrum, a stack that differs in order, material, density or thickness, files from
different runs, shielded fluence above the incident fluence, dose rows for the wrong layers.

`python -m src.benchmark` sets the transport mode of each branch explicitly (CSDA for the simplified-model columns, import
for the MULASSIS columns), whatever mode the starting config has.

## Benchmark: do the built-in model and MULASSIS select the same minimum coverglass thickness?

One command (convergence sweep, both methods, verdict):

```powershell
python -m src.benchmark paper_stack.yaml --layer coverglass --thicknesses 5,25,50,100,200 --requirement-W 263.17 --illustrative `
    --make-convergence --out-dir diagnostics/benchmark_v5/paper_stack_run [--mulassis-dir DIR]
```

Saved run of this command: `diagnostics/benchmark_v5/paper_stack_run/` (synthetic NIEL and degradation, illustrative 263.17 W requirement, no MULASSIS export). Earlier
folders (`benchmark_v2`-`benchmark_v4`) are kept as history; `benchmark_v3` is INVALID (see its README).

`--mulassis-dir DIR` expects `DIR/t<thickness>/shielded_proton.csv` and `dose_by_layer.csv` for each thickness you have. Partial coverage is supported: a thickness without a
(valid) export is UNRESOLVED with the reason (missing, or rejected with the importer's message); a missing thinner candidate leaves the minimum unresolved; a missing thicker
candidate does not change a minimum already established by passing and all-thinner-failing candidates. For each valid thickness the benchmark writes
`spectrum_comparison_t<thickness>.csv` (spectrum at the active-layer entrance from both transports on the pipeline's bins, plus Dd per bin) and shows it in `benchmark.md/json/csv`.

The requirement is mandatory; pass `--illustrative` when it is not a documented project requirement. The output folder holds `benchmark.json`
(machine readable: per-method selection, reason, scenario selections, agreement verdict), `benchmark.csv`, `benchmark.md`, `convergence.csv`.
A saved sweep can be reused with `--convergence-csv FILE` (make one with `python -m src.convergence`); its rows must carry the fingerprint of this
exact case (config, spectrum/NIEL/degradation file contents, stopping tables), cover each thickness, vary both bins/decade and points/decade, and
reproduce the freshly computed nominal power, otherwise the candidate is UNRESOLVED with that reason.

Three things are kept apart and none is silently zero: numerical variation (the sweep), Monte Carlo statistics (MULASSIS `relative_stat_uncertainty_dd`,
UNKNOWN if absent), and low-energy model sensitivity (scenarios: tail excluded vs counted, glass stopping x 0.95/1/1.05). A minimum is selected only if
that thickness passes and every thinner candidate fails; a thinner unresolved candidate makes the choice unresolved; an unresolved candidate thicker than
an established minimum is reported but cannot change it. Verdicts: `agree`, `agree at nominal settings only`, `disagree`, `cannot be established`.
`paper_stack.yaml` runs now: the 80 nm gold layer uses the PSTAR gold table. A run still fails loudly (`StoppingModelError`) if a layer has no valid stopping power.

### Matched MULASSIS case package for one thickness

```powershell
python -m src.mulassis_case paper_stack.yaml --layer coverglass --thickness-um 100 --run-id MULASSIS-ISS-T100-001 `
    --out-dir diagnostics/benchmark_v5/mulassis_case_t100 --verify-benchmark diagnostics/benchmark_v5/paper_stack_run/<benchmark_folder>
```

Writes a NEW folder (an existing non-empty one is refused) with `CASE_SPEC.md` (ordered stack, irradiation direction, scoring surface, source spectrum, units, energy bounds, geometry,
normalisation, input hashes), the incident spectrum to use as the MULASSIS source, the built-in prediction at the scoring surface, built-in reference values, the two import header
blocks, and `MANIFEST.json` (SHA-256 of every input and package file). It fails, leaving nothing behind, if any layer has no valid stopping power; `--verify-benchmark` checks the
reference values against a benchmark run of the same thickness (exit code 2 on a mismatch). Nothing in it is a MULASSIS result. Run MULASSIS yourself, export the two CSVs, then use `--mulassis-dir`.
The source must be a mono-directional normal-incidence beam so that boundary-1 planar fluence equals the incident total; an existing thesis-folder run reproduced only about a quarter of
the AP9 fluence (`diagnostics/benchmark_v5/source_check.py`), so that run cannot be used as the matched export.

## Displacement damage dose: built-in model vs MULASSIS (transport only, no degradation curve)

```
python -m src.ddd_compare paper_stack.yaml --inputs-dir diagnostics/ddd_comparison_t100/inputs --niel-dir diagnostics/srniel --out-dir diagnostics/ddd_comparison_t100
```

Folds the built-in proton spectrum at the active-layer entrance and the MULASSIS fluence scored there with the same four perovskite NIEL tables (SRIM-based or AIMD-based
thresholds, with or without the available hadronic term) on the same 100 bins. Writes `ddd_comparison.csv`, `source_scoring_audit.csv`, `starting_evidence.csv`,
`ddd_difference_by_interval.csv`, `model_numerics.csv`, `diagnostic_cutoff_straggling.csv`, `boundary_sensitivity.csv`, `per_bin.csv`, `summary.json` and two plots; the findings are in
`diagnostics/ddd_comparison_t100/report.md`. The plots say DIAGNOSTIC while any critical source/scoring check is not verified (today the boundary index is only a convention).
MULASSIS text (`.mlr` + `.mlo`, native or pasted) is turned into the two input files once with
`python -m src.ddd_compare --parse-mulassis-text TEXT --inputs-dir DIR`. Per-bin fluence is used as delivered (no rebinning, edges checked against the pipeline grid).
The AIMD-based thresholds are partly transferred from another perovskite and the sulfur value is assumed; the hadronic term covers C, N and S only.

**Benchmark import of the 100 µm MULASSIS runs.** `python -m src.ddd_compare paper_stack.yaml --inputs-dir diagnostics/ddd_comparison_t100/inputs --write-import DIR` writes `DIR/t100/shielded_proton.csv`
(planar forward fluence at boundary 4) and `dose_by_layer.csv` (rad converted to Gy) in the importer format, then `python -m src.benchmark ... --mulassis-dir DIR` uses them; see `diagnostics/benchmark_v6/IMPORT_REPORT.md`.
The importer takes the values as bin averages, without interpolation, when `energy_MeV` equals the pipeline's geometric bin centres; on any other grid it interpolates and re-bins.

**Per-thickness decision table and the perovskite-only configuration.** `python -m src.ddd_compare paper_stack.yaml --inputs-dir diagnostics/ddd_comparison_t100/inputs --thickness-table <benchmark folder> --mulassis-dir diagnostics/benchmark_v6/mulassis --out-dir diagnostics/benchmark_v7`
writes `thickness_decision_table.csv`: built-in DDD with the perovskite NIEL for every candidate, merged with the saved benchmark's synthetic-curve power, uncertainty and status, and with MULASSIS values only where a genuine export exists.
`paper_stack_perovskite_niel.yaml` is a separate configuration for transport and damage only: it has no degradation file and no `array` section on purpose, so the power benchmark refuses it until a real power-response curve and a documented requirement exist (`diagnostics/benchmark_v7/POWER_MODEL_EVIDENCE.md`).

**SCAPS-1D power response (diagnostics/scaps_v1/).** SCAPS 3.3.12 is driven headless by `src/scaps_link.py` (definition builder from a SCAPS-saved template, script runner, I-V reader).
`baseline.py` rebuilds the benchmark paper's cell from Table 1 and its text and compares with every published number they allow (`baseline_comparison.csv`, `missing_parameter_sensitivity.csv`, `scaps_inputs_table.csv`: value, unit and source of every input);
the optimised 23.03 % cell needs the paper's SI Table S2 and is not reproduced. `calibrate_optimised.py` makes a labelled calibrated surrogate; `response_curve.py` gives Pmax(N_T0 + N_add)/Pmax(N_T0) for two baselines and three trap assumptions;
`decision.py` turns the entrance spectra (built-in for every thickness, MULASSIS where a genuine export exists) into added trap densities with `src/defects.py` (an NRT estimate from the perovskite SR-NIEL table, **not SRIM**; the unknown yield multiplier is scanned)
and applies the pass/fail rule with the illustrative 84 % requirement. Displacement damage dose is never entered into SCAPS directly. Tests: `tests/test_scaps_defects.py`.
