"""Stage A, step 2: write the acceptance criteria and the protocol BEFORE any prediction is generated or any new MULASSIS result exists.
python -I scripts/s01_write_preregistration.py
The targets are derived from the maximum errors observed in benchmark_v7/v8 (read here from the tables) and justified in the text; they are model-performance tolerances, not material tolerances."""
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

B = Path(__file__).resolve().parent.parent
ROOT = B.parents[1]
D = ROOT / "diagnostics"
V8T, V7T = D / "benchmark_v8" / "tables", D / "benchmark_v7" / "validation_results" / "tables"
fl = pd.read_csv(V8T / "v8_fluence_spectral_comparison.csv")
fl0 = fl[fl.model == "baseline"]
pdz = pd.read_csv(V8T / "v8_perovskite_dose_comparison.csv").set_index("thickness_um")
lw = pd.read_csv(V8T / "v8_layerwise_dose_comparison.csv")
dd = pd.read_csv(V8T / "v8_ddd_comparison_by_energy_range.csv")
tc = pd.read_csv(V7T / "transmission_comparison.csv")
sdz = pd.read_csv(V8T / "v8_threshold_disagreement_summary.csv")
TH = [5, 25, 50, 100]
prior = {
    "fluence": fl0.fluence_delta_pct.abs().max(),
    "dT_pp": tc.delta_T_percentage_points.abs().max(),
    "meanE": fl0.mean_energy_delta_pct.abs().max(),
    "L1": fl0.normalised_L1_native.max(),
    "gt5": fl0.region_gt5_delta_pct.abs().max(),
    "lt01_min": fl0.region_lt0p1_delta_pct.max(), "lt01_max": fl0.region_lt0p1_delta_pct.min(),
    "dose_alt": pdz.loc[TH, "gap_alt_bragg_pstar_pct"].abs().max(),
    "dose_alt_matched": pdz.loc[[5, 25, 50], "gap_alt_bragg_pstar_pct"].abs().max(),
    "dose_orig": pdz.loc[TH, "gap_baseline_pct"].abs().max(),
    "layer_alt": lw[(lw.model == "alt_bragg_pstar") & (lw.layer != "Au")].gap_vs_total_pct.abs().max(),
    "layer_alt_matched": lw[(lw.model == "alt_bragg_pstar") & (lw.layer != "Au") & lw.thickness_um.isin([5, 25, 50])].gap_vs_total_pct.abs().max(),
    "au_alt": lw[(lw.model == "alt_bragg_pstar") & (lw.layer == "Au") & lw.thickness_um.isin([5, 25, 50])].gap_vs_total_pct.abs().max(),
    "ddd_hi": dd[(dd.model == "baseline") & (dd.scenario == "total_srim") & (dd.energy_range == "50 keV-1 GeV")].delta_pct.abs().max(),
    "ddd_full_lo": dd[(dd.model == "baseline") & (dd.scenario == "total_srim") & (dd.energy_range == "full spectrum")].delta_pct.max(),
    "ddd_full_hi": dd[(dd.model == "baseline") & (dd.scenario == "total_srim") & (dd.energy_range == "full spectrum")].delta_pct.min(),
    "mcstat_dose": lw[lw.model == "baseline"].mc_rel_stat_err_pct.max(),
}
for k, v in prior.items():
    assert np.isfinite(v)
now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
P = lambda x, n=2: f"{x:.{n}f}"   # noqa: E731

AC = f"""# Acceptance criteria for the predictive benchmark (locked {now} UTC)

These criteria were written **before** any prediction was generated and before any MULASSIS result exists for the 10 um and 75 um configurations. They are fixed. They may not be changed after the new MULASSIS results are seen; any later change is a documented deviation that disqualifies the affected criterion from counting as pre-registered.
All targets are **engineering model-performance tolerances** chosen for this benchmark. They are not universal scientific standards, not material radiation-tolerance limits, and **passing a tolerance is not statistical consistency**: statistical consistency is assessed separately with the MULASSIS statistical error (section 6).

## 1. Definitions (fixed)

| item | definition |
|---|---|
| model | original CSDA (`baseline`) and alternative CSDA (`alt_bragg_pstar`), frozen in `preregistration/MODEL_FREEZE_MANIFEST.sha256` |
| reference | the new MULASSIS runs T010 and T075 (planar run and dose run each), Geant4 10.1.3 / tag ml-v01-26 / QBBC / 1e6 histories |
| percentage discrepancy | delta(q) = (q_MULASSIS - q_model) / q_model x 100 %. **The denominator is always the model value** (the convention of benchmark_v7 and benchmark_v8, so results are comparable); |delta| is judged. delta relative to the MULASSIS value is reported as information only. |
| MULASSIS quantity compared with the boundary-4 fluence | planar fluence at Boundary 4, forward hemisphere 0-90 deg, particles/cm^2 per bin (already integrated over the bin; never multiplied by the bin width) |
| incident reference | MULASSIS: Boundary-1 planar forward fluence; model: incident fluence on the 0.01-1000 MeV grid (8.528879e9 cm^-2) |
| transmission | T = Phi4,fwd / Phi1,fwd (MULASSIS, measured), T = Phi4,fwd / Phi_in (model); fluence reduction R = 1 - T; the T comparison is the difference Delta T = T_MULASSIS - T_model in percentage points |
| mean transmitted energy | sum_i f_i E_c,i / sum_i f_i over the 100 bins at Boundary 4, E_c = geometric bin centre, identical for both sides (not the MLO 'Emean' column) |
| regional spectral error | (sum over region of MULASSIS - sum over region of model) / sum over region of model, regions <0.1 MeV, 0.1-5 MeV, >5 MeV (bin centres) |
| spectral metrics | per-bin differences on the native 100-bin grid: MAE = mean|f_MC - f_model| (cm^-2 per bin); RMSE = sqrt(mean (f_MC - f_model)^2); normalised L1 = sum|f_MC - f_model| / sum f_model; normalised RMSE = RMSE / mean f_model |
| zero-valued bins | bins where both values are zero are excluded from per-bin relative statistics; bins where the model is zero and MULASSIS is not (and the reverse) enter MAE, RMSE and L1 and are counted and listed separately; integrated and regional metrics are sums and need no exclusion |
| dose | layer dose in Gy; the model value is the **total local deposition (electronic + nuclear)** as in benchmark_v8; the electronic-only comparison is reported as information (MULASSIS/QBBC has no nuclear stopping; the difference is <= 0.3 %) |
| DDD | forward-planar NIEL-weighted DDD, `total_srim` NIEL (baseline), MeV/g; ranges 10-50 keV, 50 keV-1 GeV (the primary DDD criterion) and the full spectrum; the other three NIEL scenarios are reported |
| MULASSIS statistical uncertainty | 1-sigma values as printed by MULASSIS; integrated quantities by quadrature sum over bins (bins treated as independent, as in benchmark_v7/v8) |
| stopping-power envelope | the alternative model with S x (1 - r(E)) and S x (1 + r(E)) (`alt_low`, `alt_high`): a sensitivity band built from observed deviations, **not a statistical confidence interval** |

## 2. Basis of the targets: maximum errors observed in benchmark_v7/v8 (all four retrospective thicknesses)

| metric | maximum observed | source |
|---|---|---|
| integrated forward fluence |delta| | {P(prior['fluence'])} % | v8_fluence_spectral_comparison.csv |
| transmission |Delta T| | {P(prior['dT_pp'])} percentage points | v7 transmission_comparison.csv |
| mean transmitted energy |delta| | {P(prior['meanE'])} % | v8_fluence_spectral_comparison.csv |
| normalised L1 (native bins) | {P(prior['L1'], 4)} | v8_fluence_spectral_comparison.csv |
| region >5 MeV |delta| | {P(prior['gt5'])} % | v8_fluence_spectral_comparison.csv |
| region <0.1 MeV delta | {P(prior['lt01_max'], 1)} to {P(prior['lt01_min'], 1)} % | same |
| perovskite dose |delta|, alternative (original) | {P(prior['dose_alt'])} % ({P(prior['dose_orig'])} %); matched thicknesses only {P(prior['dose_alt_matched'])} % | v8_perovskite_dose_comparison.csv |
| layer dose |delta|, alternative, excluding Au | {P(prior['layer_alt'])} % (matched thicknesses only {P(prior['layer_alt_matched'])} %) | v8_layerwise_dose_comparison.csv |
| Au dose |delta| (matched thicknesses) | {P(prior['au_alt'])} % | same |
| DDD 50 keV-1 GeV |delta| | {P(prior['ddd_hi'])} % | v8_ddd_comparison_by_energy_range.csv |
| full-spectrum DDD delta | {P(prior['ddd_full_lo'], 1)} to {P(prior['ddd_full_hi'], 1)} % | same |
| MULASSIS dose statistical error (max, 1 sigma) | {P(prior['mcstat_dose'], 2)} % | v8_layerwise_dose_comparison.csv |

## 3. Primary criteria (pass/fail, evaluated for each thickness separately)

| id | quantity | applies to | target | ratio target / maximum observed | justification and critique |
|---|---|---|---|---|---|
| P1 | integrated forward fluence at Boundary 4 | original = alternative | abs(delta) <= 5 % | {P(5 / prior['fluence'])} | At least twice the worst earlier error ({P(prior['fluence'])} %), far above the MULASSIS statistical error (<= 0.3 %). It cannot discriminate between the two models (identical boundary-4 spectra) and tests the coverglass/Au/graphene transport only. |
| P2 | transmission | original = alternative | abs(Delta T) <= 2.0 percentage points | {P(2.0 / prior['dT_pp'])} | Same logic; T spans 0.2-0.7, so 2 points is 3-10 % of T. |
| P3 | mean transmitted energy | original = alternative | abs(delta) <= 5 % | {P(5 / prior['meanE'])} | 1.7x the worst earlier error. |
| P4 | spectral shape | original = alternative | normalised L1 <= 0.060 | {P(0.060 / prior['L1'])} | 1.5x the worst earlier value; L1 is dominated by bin-to-bin scatter and the low-energy tail. |
| P5 | region >5 MeV fluence | original = alternative | abs(delta) <= 3 % | {P(3 / prior['gt5'])} | This region has the smallest earlier error ({P(prior['gt5'])} %); a tighter target is justified. |
| P6 | perovskite absorbed dose | **alternative** | abs(delta) <= 5 % | {P(5 / prior['dose_alt'])} | The headline criterion. 1.3x the worst earlier alternative error ({P(prior['dose_alt'])} % at 5 um); the earlier alternative errors decrease with thickness, so the largest expected error is at 10 um. |
| P7 | improvement | alternative vs original | abs(delta_alt) < abs(delta_orig) for the perovskite dose | - | Required at both thicknesses. The original model under-predicts by {P(prior['dose_orig'])} % at the worst earlier thickness, so this is a weak test in itself; it is combined with P6. |
| P8 | layer-wise dose (all seven layers) | alternative | abs(delta) <= 8 % for every layer except Au | {P(8 / prior['layer_alt'])} | 1.5x the worst earlier non-Au error ({P(prior['layer_alt'])} %, substrate glass at 5 um). Au is excluded from pass/fail because its earlier gap ({P(prior['au_alt'])} % at 5 um) is an unresolved MULASSIS-vs-model difference unrelated to the stopping-power change; Au is reported and compared with the pre-registered expectation (section 5). |
| P9 | DDD, 50 keV - 1 GeV | original = alternative | abs(delta) <= 5 % | {P(5 / prior['ddd_hi'])} | **Thin margin**: the earlier worst error is {P(prior['ddd_hi'])} % (50 um). This criterion is the one most likely to fail narrowly; the target is kept at 5 % as proposed. |

No pass/fail criterion is set for the full-spectrum DDD (earlier delta {P(prior['ddd_full_lo'], 1)} to {P(prior['ddd_full_hi'], 1)} %; it is dominated by the 10-50 keV region where the MULASSIS spectrum is far below the model and where the NIEL treatment is only a consistency check). It is reported with the 10-50 keV and 50 keV-1 GeV components.

## 4. Secondary indicators (reported; not part of the pass/fail verdict)

| id | indicator | rule |
|---|---|---|
| S1 | stopping-power envelope coverage | MULASSIS perovskite dose inside [alt_low, alt_high]; also the MoS2, FTO and substrate-glass doses. A band is a sensitivity bound, not a probability statement. |
| S2 | low-energy spectral deficit persists | MULASSIS fluence below 0.1 MeV lower than the model by at least 25 % (earlier range {P(prior['lt01_max'], 1)} to {P(prior['lt01_min'], 1)} %). A falsifiable directional prediction. |
| S3 | statistical consistency | z = abs(MULASSIS - model) / sigma_MC for every primary quantity; |z| <= 2 reported as 'statistically consistent'. The earlier alternative-model residuals were 0.9-28 sigma, so failing S3 is expected and is not a failure of the benchmark. |
| S4 | informative reference | MULASSIS relative statistical error of every compared quantity <= 1 %; otherwise the comparison for that quantity is marked inconclusive. |
| S5 | decision analysis | on the expanded candidate set {{5, 10, 25, 50, 75}} um, the total width of the dose-limit ranges in which the alternative model selects a different thickness than MULASSIS is not larger than that of the original model (section 7). |
| S6 | electronic-only dose | the comparison against the model's electronic-only dose, reported alongside the total-deposition dose. |

## 5. Pre-registered expectations that are not criteria

- Au dose: the earlier MULASSIS-minus-model gaps were +7.9 % (5 um) and -0.4 % (25 um); by interpolation the 10 um value is expected between about -0.4 % and +7.9 % (and for 75 um between -2.4 % and -3.3 %, the earlier 50 and 100 um values). Reported, not judged; interpolation of an unexplained discrepancy is not a physical prediction.
- The DDD in 10-50 keV: MULASSIS lower than the model by 65-80 % (earlier 71-75 %).

## 6. Treatment of the statistical uncertainty and of the sensitivity bounds

1. Pass/fail is decided on the central values with the targets above; the MULASSIS statistical error is **not** used to loosen a target.
2. Every primary quantity is reported with delta, its propagated MULASSIS 1-sigma and z. An engineering pass with |z| > 2 is reported as 'engineering pass, not statistically consistent'.
3. The model has no statistical uncertainty; the stopping-power envelope is reported as coverage (S1), never converted into a confidence statement.

## 7. Shielding-decision analysis (fixed rules)

- Hypothetical absorbed-dose limit L (Gy per year, perovskite layer); thickness t passes iff dose(t) <= L; the selected thickness is the thinnest passing candidate; intervals are [lower, upper) with exact endpoints.
- **Primary candidate set {{5, 10, 25, 50, 75}} um** with MULASSIS doses from the VALIDATED 5, 25, 50 um runs and the new 10 and 75 um runs (if they pass the configuration checks). The 100 um conditionally compatible dose result is used only in a separate sensitivity analysis.
- The original and alternative models are compared with MULASSIS on **the same expanded set**. Changes of the disagreement width caused only by adding candidates are not model improvement: the benchmark_v8 widths (39.19 -> 4.35 Gy, set {{5, 25, 50}}) are recomputed on the expanded set for both models, and, to separate the effect of the larger set, also reported for the old set evaluated with the same code.
- No tolerance criterion is invented and no thickness is declared optimal.

## 8. Rules for accepting or excluding a simulation (applied before any comparison with the predictions)

A run is **accepted** only if all of the following hold, using the printed MLR/MLO/macro files:
1. matching 'File Created' stamps of the MLO and MLR of the run, and a run stamp distinct from every earlier run;
2. seven layers with the expected thicknesses (Layer-1 = 10 or 75 um, others unchanged), materials and densities exactly as in `diagnostics/benchmark_v9_predictive/mulassis_guides/`;
3. completed histories 1.00e+06 and incident fluence 8.5289e+09 cm^-2; incident position at the front surface (-0.0052 mm for T010, -0.0377 mm for T075);
4. Geant4 10.1.3 and tag ml-v01-26, scenario QBBC;
5. production-cut settings identical to the reference runs, including the printed effective block (DefaultRegionForTheWorld 100 um, e- thresholds 88.1421 keV perovskite, 120.07 keV SiO2, 349.521 keV Au, and the empty region_01 lists); the requested macro lines reproduce the reference macro;
6. planar run: Boundaries 1 and 4, three angle ranges, 100 log bins 10 keV-1 GeV, six complete data blocks; dose run: dose in rad for all seven layers;
7. beam direction: normal incidence (macro `/gps/direction 0 0 1` and the screenshot of the source page); Boundary-1 forward fluence equals the incident fluence within 1e-3 relative;
8. native files, unedited, with SHA-256 recorded; no pasted or recovered text for these runs.
A run failing a check is **excluded, not repaired**; missing values are never estimated. A rerun is allowed only for a technical defect found by these checks; every attempt is logged and the choice between reruns is never based on agreement with the predictions.

## 9. Outcomes (decision table, fixed)

| outcome | rule |
|---|---|
| **Predictive success (this benchmark)** | P1-P9 all pass at both thicknesses |
| **Partial success** | P6 and P7 pass at both thicknesses, and at least one of P1-P5, P8, P9 fails at one or both thicknesses |
| **Mixed** | P6 and P7 pass at one thickness only |
| **Failure to generalise** | P6 or P7 fails at both thicknesses, or P7 fails at either thickness |
| **Inconclusive** | a required run is excluded by section 8 or S4 fails for P6 |

Any failure is reported in full and investigated separately without modifying the frozen models or the frozen predictions; a subsequent model change requires another genuinely unseen benchmark. Two interpolation cases cannot establish universality, and agreement with MULASSIS is not experimental validation.
"""

PROTO = f"""# Predictive validation protocol, benchmark v9 (locked {now} UTC)

## 1. Purpose and scope
Test, prospectively, whether the alternative CSDA model (Bragg-additive PSTAR stopping power in the perovskite, MoS2 and FTO layers) predicts proton transmission, absorbed dose and a hypothetical shielding decision for SiO2 coverglass thicknesses **not used in any earlier model examination**, without modification or calibration, and whether the improvement seen in benchmark_v8 generalises to these cases.
This is a **prospective predictive benchmark against Monte Carlo (MULASSIS) simulations**. It is not experimental physical validation: MULASSIS is a simulation, its materials are user-defined, and no measurement is involved. Scope: ISS AP9 mean trapped protons, one year, normal incidence, the seven-layer stack, protons only.

## 2. Held-out configurations
| case | SiO2 coverglass | role |
|---|---|---|
| T010 | 10 um | interpolation between the examined 5 and 25 um (thin-shielding region of the largest original-model error) |
| T075 | 75 um | interpolation between the examined 50 and 100 um |

**Unseen check (performed {now} UTC).** The repository was searched for MULASSIS evidence at 10 and 75 um: no native, recovered or pasted MULASSIS file, no run record, no case package (`benchmark_v2`, `benchmark_v5`, `benchmark_v6` contain 5, 25, 50, 100 and 200 um only), no mention of 'T010', 'T075', '10 um' or '75 um' in any script, report, YAML or markdown file. The only earlier model output near these thicknesses is the CSDA-only continuous thickness scan of the original model (`benchmark_v7/validation_results/processed_data/csda_fine_thickness_scan.csv`, 90 log-spaced points between 0.5 and 100 um, nearest points 9.81 and 74.26 um); it is a model output that was never compared with MULASSIS and did not influence model development. Both thicknesses are therefore previously unseen with respect to MULASSIS. They are interpolation cases inside the examined range 5-100 um.

## 3. Frozen elements
`preregistration/MODEL_FREEZE_MANIFEST.sha256` (SHA-256 of the original CSDA code and algorithms, material definitions, the alternative-model code and tables, both configurations, PSTAR/ICRU49 data, the AP9 spectrum, the NIEL tables and the previous benchmark results) and `preregistration/ENVIRONMENT_VERSIONS.txt` (Python and package versions) are written before the predictions. They are verified before and after the predictions and again before and after the comparison with MULASSIS (`scripts/s03_verify_freeze.py`). Neither model is altered or calibrated at any stage.

## 4. Stage A (this stage): predictions and guides
1. `s00_freeze_models.py` freezes the models; 2. `s01_write_preregistration.py` writes the acceptance criteria and this protocol; 3. `s02_make_predictions.py` runs both frozen models for T010 and T075 with the full AP9 spectrum and writes the frozen prediction records and their SHA-256 manifest; 4. `s04_make_guides.py` writes the four MULASSIS simulation guides and the expected macros; 5. `s03_verify_freeze.py` verifies all hashes.
The criteria (`ACCEPTANCE_CRITERIA.md`) are hashed in the prediction manifest, so they cannot be changed without breaking it. The ledger `preregistration/PREREGISTRATION_LEDGER.csv` records the UTC time and SHA-256 of every locked artefact; for an independent timestamp, send the ledger and the prediction manifest to the supervisor by e-mail (or deposit them) before running MULASSIS.
Read-only file attributes are set on the frozen prediction files as a workflow convention; immutability is enforced by the hashes, not by the file system.

## 5. Stage B (not started): comparison
1. The user performs the four MULASSIS simulations (guides) one at a time; each run's native files and screenshots are verified against section 8 of the acceptance criteria **before** the next run starts and before any comparison with the predictions.
2. After all four pass the checks, the freeze and prediction hashes are verified, then the comparison metrics of `ACCEPTANCE_CRITERIA.md` are computed with the frozen predictions, the outcome is classified by the decision table, and the shielding-decision analysis is extended (expanded candidate set, 100 um in a separate sensitivity analysis).
3. Reports state failures in full; the claim audit is updated; no model change, no re-definition of criteria, no re-selection of runs.

## 6. Deviations
Any deviation (a changed setting, a rerun, a replaced file) is logged in `logs/DEVIATION_LOG.md` with date, reason and effect, before the affected result is interpreted.

## 7. Known limitations of the design
- The SPENVIS source-spectrum table typed into MULASSIS for the 5/25/50 um runs is not stored in the repository (only the first rows in a screenshot; per-bin differences of about 0.2-0.4 % with respect to the pipeline spectrum were documented in benchmark_v7). The new runs must use the same SPENVIS source definition as the earlier ones (guides); the Boundary-1 check detects gross differences only.
- Two thicknesses, one environment, one stack, one reference code: no universality can be claimed.
- Production cuts: the intended region cuts do not apply to the layers (effective 100 um cuts, 88 keV e- threshold in the perovskite). The matched benchmark reproduces this setting deliberately; a production-cut convergence study is a separate future investigation.
- MULASSIS-side differences in material treatment (user-defined materials) and the unexplained low-energy deficit remain open and may affect the comparison.
"""
(B / "preregistration" / "ACCEPTANCE_CRITERIA.md").write_text(AC, encoding="utf-8")
(B / "preregistration" / "PREDICTIVE_VALIDATION_PROTOCOL.md").write_text(PROTO, encoding="utf-8")
led = B / "preregistration" / "PREREGISTRATION_LEDGER.csv"
with open(led, "a") as f:
    for n in ("ACCEPTANCE_CRITERIA.md", "PREDICTIVE_VALIDATION_PROTOCOL.md"):
        f.write(f"{now},{n} locked,preregistration/{n},{hashlib.sha256((B / 'preregistration' / n).read_bytes()).hexdigest()}\n")
print("written", now)
print({k: round(float(v), 4) for k, v in prior.items()})
