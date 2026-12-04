<!-- stage-b-repeat-banner -->
> **Update (2026-12-04T11:56:40Z UTC):** this report describes attempt 1 (T010_PLANAR ineligible, formal outcome *inconclusive*). The repeat run (attempt 2) was verified and the unchanged decision table now gives **Predictive success (this benchmark)**; see `STAGE_B_ADDENDUM_REPEAT.md` and `repeat_analysis/`.

# Predictive validation report: prospective held-out benchmark at 10 and 75 um (benchmark v9, Stage B)

Written 2026-12-04T11:10:57Z UTC. Every number is read from `tables/`; the frozen models, predictions, configurations and acceptance criteria were not changed (verified before and after the analysis). No MULASSIS simulation was run by me; the four runs were performed by you and supplied as text files (provenance: recovered text of SPENVIS outputs supplied through ChatGPT, not independently authenticated).

## 1. Verdict

- **Formal outcome under the locked decision table: Inconclusive (a required run is excluded under section 8: T010_PLANAR).** The 10 um planar run (`T010_PLANAR`) scored all eight boundaries (24 blocks) instead of Boundaries 1 and 4 (six blocks); locked acceptance rule 8.6 requires six blocks, so the run is not eligible for the primary benchmark. This is a **data-eligibility** result, not a model failure.
- **Everything that could be evaluated passes.** On the eligible data, all nine criteria pass at 75 um and the dose criteria P6, P7, P8 pass at 10 um. If the (not preregistered) Boundary-1/4 blocks of the ineligible T010 planar run are admitted, P1-P5 and P9 also pass at 10 um and the same decision table would give: *Predictive success (this benchmark)*. That exploratory classification is **not** a preregistered result.
- **Headline:** the alternative CSDA model predicted the perovskite dose to within 2.59 % (10 um) and 0.19 % (75 um) of MULASSIS without calibration, against 31.2 % and 7.7 % for the original model: the absolute dose error fell by 89.4 % and 97.4 %.
- **Not shown by this benchmark:** the residual at 10 um is 16.2 MULASSIS standard deviations (systematic, unresolved); at 75 um it is 0.63. The transmission, spectrum and DDD predictions are identical for both models and unchanged by the stopping-power improvement; the low-energy deficit persists. The 75 um DDD criterion passed with a margin of only 0.17 percentage points. This is prospective predictive benchmarking against the same Monte Carlo code at two interpolation thicknesses: it is not experimental validation and does not establish universality or physical exactness.

## 2. Research integrity before the analysis

| check | result | note |
|---|---|---|
| model freeze (218 files), prediction manifest (16 files), ledger, reproduction of the frozen predictions | PASS | ALL VERIFIED |
| acceptance criteria unchanged since locking | PASS | abb9065c3cce1b09d59af4a1a966e19a93b51d2aacb612a5548adfa8badcb8a8 |
| erratum 1 unchanged | PASS | 943fb1ce91e7a681ec40786421fc1bd7fab2f710881606ad43a3b55d7d508997 |
| ordering in the ledger: freeze <= criteria < predictions | PASS |  |
| twelve native files present | PASS | NATIVE_INPUT_MANIFEST.sha256 |
| run stamps equal in MLO, MLR and the user's list; runtimes equal | PASS |  |
| time zone of the SPENVIS stamps | INFERRED UTC+1 | server offset not recorded in any file; inference from the file save times |
| predictions and criteria precede every new simulation | PASS (given the inferred offset) | the simulations were run after the Stage A hand-over by construction of the workflow |
| standalone GPS source macro (spenvis_gps.g4mac) available | NOT AVAILABLE | see Deviation B |

The classification of the four runs (`tables/SIMULATION_CLASSIFICATION.csv`) was written and hashed into the preregistration ledger **before** the comparison script was run; the comparison script refuses to run if that file differs from its ledger hash. The eligibility decision follows the text of the locked rules (6 blocks required); I had seen the totals of the planar blocks while parsing them for the block-count check, but the decision was made from the rule text alone.

## 3. Eligibility of the four simulations

| simulation | created_server_time | runtime_s | configuration_checks_passed | configuration_status | provenance | eligibility_literal_locked_rule | eligibility_for_primary_analysis |
|---|---|---|---|---|---|---|---|
| T010_PLANAR | Fri Dec 4 08:16:39 2026 | 70.53 | 24/26 | CONFIGURATION DEVIATION (rule 8.6: extra scoring) | RECOVERED_TEXT_VIA_CHATGPT_NOT_AUTHENTICATED | NOT ELIGIBLE (rule 8.8 provenance; rule 8.6 six blocks) | NOT ELIGIBLE for the primary benchmark (locked rule 8.6); data retained for exploratory use |
| T010_DOSE | Fri Dec 4 08:26:57 2026 | 46.77 | 21/21 | VALIDATED | RECOVERED_TEXT_VIA_CHATGPT_NOT_AUTHENTICATED | NOT ELIGIBLE (rule 8.8 provenance) | ELIGIBLE with documented deviation D (provenance accepted by the user's Stage B authorisation) |
| T075_PLANAR | Fri Dec 4 11:30:03 2026 | 25.73 | 26/26 | VALIDATED | RECOVERED_TEXT_VIA_CHATGPT_NOT_AUTHENTICATED | NOT ELIGIBLE (rule 8.8 provenance) | ELIGIBLE with documented deviation D (provenance accepted by the user's Stage B authorisation) |
| T075_DOSE | Fri Dec 4 11:31:46 2026 | 22.94 | 21/21 | VALIDATED | RECOVERED_TEXT_VIA_CHATGPT_NOT_AUTHENTICATED | NOT ELIGIBLE (rule 8.8 provenance) | ELIGIBLE with documented deviation D (provenance accepted by the user's Stage B authorisation) |

Configuration validation (what was simulated) and file provenance (how the files arrived) are kept separate. Read literally, locked rule 8.8 ('native files, unedited, no pasted or recovered text') is not met by any run because the files are recovered text; you supplied them knowingly and authorised Stage B, so the provenance clause is treated as a documented, user-approved deviation (Deviation D) and the limitation is retained everywhere. The T010 planar extra scoring (rule 8.6) is handled strictly: the run is not counted. Details: `PROTOCOL_DEVIATIONS.md`, `SIMULATION_INTEGRITY_AUDIT.md`.

## 4. Frozen predictions versus MULASSIS

| case | quantity | unit | original CSDA (frozen) | alternative CSDA (frozen) | MULASSIS | MULASSIS 1-sigma | delta % (MC-model)/model | z | tier |
|---|---|---|---|---|---|---|---|---|---|
| T010 | forward fluence at Boundary 4 | cm^-2 | 4.78179e+09 | 4.78179e+09 | 4.70035e+09 | 6.33e+06 | -1.703 | -12.9 | exploratory |
| T010 | transmission T | 1 | 0.56066 | 0.56066 | 0.55111 | 0.000925 | -1.703 | -10.3 | exploratory |
| T010 | mean transmitted energy | MeV | 10.3830 | 10.3830 | 10.5504 | 0.0493 | +1.613 | +3.4 | exploratory |
| T010 | energy-weighted fluence | MeV cm^-2 | 4.9649e+10 | 4.9649e+10 | 4.9591e+10 | 2.41e+08 | -0.118 | -0.2 | exploratory |
| T010 | perovskite dose (total local deposition) | Gy | 52.2543 | 66.8325 | 68.5664 | 0.107 | orig +31.22 / alt +2.59 | orig +152.4 / alt +16.2 | counted |
| T010 | DDD 10-50 keV (total_srim) | MeV/g | 4.8239e+07 | identical | 1.3269e+07 | 2.63e+05 | -72.49 | -132.7 | exploratory |
| T010 | DDD 50 keV-1 GeV (total_srim) | MeV/g | 1.8847e+08 | identical | 1.8331e+08 | 4.07e+05 | -2.74 | -12.7 | exploratory |
| T010 | DDD full spectrum (total_srim) | MeV/g | 2.3671e+08 | identical | 1.9658e+08 | 4.85e+05 | -16.95 | -82.8 | exploratory |
| T075 | forward fluence at Boundary 4 | cm^-2 | 2.03875e+09 | 2.03875e+09 | 1.99914e+09 | 4.13e+06 | -1.943 | -9.6 | counted |
| T075 | transmission T | 1 | 0.23904 | 0.23904 | 0.23440 | 0.000538 | -1.943 | -8.6 | counted |
| T075 | mean transmitted energy | MeV | 22.0008 | 22.0008 | 22.7042 | 0.113 | +3.197 | +6.2 | counted |
| T075 | energy-weighted fluence | MeV cm^-2 | 4.4854e+10 | 4.4854e+10 | 4.5389e+10 | 2.44e+08 | +1.193 | +2.2 | counted |
| T075 | perovskite dose (total local deposition) | Gy | 15.6410 | 16.8110 | 16.8422 | 0.0492 | orig +7.68 / alt +0.19 | orig +24.4 / alt +0.6 | counted |
| T075 | DDD 10-50 keV (total_srim) | MeV/g | 4.4722e+06 | identical | 1.3369e+06 | 8.35e+04 | -70.11 | -37.5 | counted |
| T075 | DDD 50 keV-1 GeV (total_srim) | MeV/g | 3.9113e+07 | identical | 3.7223e+07 | 1.45e+05 | -4.83 | -13.0 | counted |
| T075 | DDD full spectrum (total_srim) | MeV/g | 4.3585e+07 | identical | 3.8560e+07 | 1.67e+05 | -11.53 | -30.1 | counted |

delta = 100 (MULASSIS - model)/model (the locked convention; the model is the denominator). 'exploratory' rows come from the ineligible T010 planar run. Full precision and all quantities: `tables/FROZEN_PREDICTION_COMPARISON.csv`. Original and alternative models give identical transport, spectral and DDD values because the changed layers are behind Boundary 4.

### 4.1 Transmission

| case_id | MULASSIS_phi1_forward | MULASSIS_phi4_forward | T_MULASSIS | T_MULASSIS_stat | T_model | delta_T_percentage_points | R_MULASSIS_pct | R_model_pct | backward_share_of_phi4_pct |
|---|---|---|---|---|---|---|---|---|---|
| T010 | 8528880563 | 4700349273 | 0.55111 | 0.000924568 | 0.560659 | -0.954919 | 44.889 | 43.9341 | 0.0194117 |
| T075 | 8528880610 | 1999143967 | 0.234397 | 0.000537902 | 0.239041 | -0.464363 | 76.5603 | 76.0959 | 0.00554587 |

### 4.2 Perovskite dose: error of both models and improvement

| case_id | thickness_um | MULASSIS_Gy | MULASSIS_stat_Gy | original_CSDA_Gy | alternative_CSDA_Gy | abs_error_original_Gy | abs_error_alternative_Gy | delta_original_pct | delta_alternative_pct | improvement_pct | improvement_Gy | z_original | z_alternative |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T010 | 10 | 68.5664 | 0.107029 | 52.2543 | 66.8325 | 16.3121 | 1.73393 | 31.2167 | 2.59445 | 89.3702 | 14.5782 | 152.407 | 16.2005 |
| T075 | 75 | 16.8422 | 0.0491659 | 15.641 | 16.811 | 1.20118 | 0.0311422 | 7.67969 | 0.185248 | 97.4074 | 1.17004 | 24.4312 | 0.633411 |

improvement % = 100 (|error_original| - |error_alternative|)/|error_original| with error = MULASSIS - model in Gy (not the signed percentage discrepancy). The retrospective development cases are in `PEROVSKITE_DOSE_IMPROVEMENT.csv` for comparison (improvement 88.0, 89.5, 97.9 and 76.1 % at 5, 25, 50, 100 um).

### 4.3 Layer-wise dose (alternative model; original in the CSV)

| case_id | layer | MULASSIS_dose_Gy | MULASSIS_rel_stat_pct | original_CSDA_Gy | alternative_CSDA_Gy | delta_original_pct | delta_alternative_pct | z_alternative | inside_alt_envelope |
|---|---|---|---|---|---|---|---|---|---|
| T010 | coverglass | 202.37 | 0.058776 | 199.11 | 199.11 | 1.6377 | 1.6377 | 27.415 | False |
| T010 | Au | 39.905 | 0.15278 | 38.307 | 38.307 | 4.174 | 4.174 | 26.226 | False |
| T010 | graphene | 153.11 | 0.2833 | 153.78 | 153.78 | -0.43686 | -0.43686 | -1.5488 | False |
| T010 | perovskite | 68.566 | 0.1561 | 52.254 | 66.832 | 31.217 | 2.5944 | 16.201 | True |
| T010 | MoS2 | 82.775 | 0.21958 | 70.136 | 79.983 | 18.02 | 3.4901 | 15.359 | True |
| T010 | FTO | 72.984 | 0.14995 | 61.805 | 71.675 | 18.088 | 1.8267 | 11.963 | True |
| T010 | substrate_glass | 119.96 | 0.15666 | 121.91 | 115.57 | -1.6018 | 3.8 | 23.368 | False |
| T075 | coverglass | 74.336 | 0.076546 | 73.497 | 73.497 | 1.1411 | 1.1411 | 14.739 | False |
| T075 | Au | 10.327 | 0.27678 | 10.696 | 10.696 | -3.4476 | -3.4476 | -12.901 | False |
| T075 | graphene | 34.621 | 0.40738 | 35.489 | 35.489 | -2.4478 | -2.4478 | -6.1593 | False |
| T075 | perovskite | 16.842 | 0.29192 | 15.641 | 16.811 | 7.6797 | 0.18525 | 0.63341 | True |
| T075 | MoS2 | 20.339 | 0.36139 | 19.825 | 20.117 | 2.5895 | 1.1017 | 3.0152 | True |
| T075 | FTO | 18.17 | 0.28331 | 17.816 | 18.428 | 1.9845 | -1.3984 | -5.0058 | True |
| T075 | substrate_glass | 28.912 | 0.2965 | 29.589 | 29.001 | -2.2886 | -0.30861 | -1.0441 | True |

## 5. Locked acceptance criteria

| case | criterion | quantity | computed | locked target | result | margin | status | meaning |
|---|---|---|---|---|---|---|---|---|
| T010 | P1 | integrated forward fluence at Boundary 4: abs(delta) % | 1.703 | <= 5 % | PASS | 3.297 | exploratory, not counted | Transport through coverglass, Au and graphene; identical for both models |
| T010 | P2 | transmission: abs(Delta T) percentage points | 0.9549 | <= 2.0 pp | PASS | 1.045 | exploratory, not counted | Same, expressed as the fraction of incident fluence reaching Boundary 4 |
| T010 | P3 | mean transmitted energy: abs(delta) % | 1.613 | <= 5 % | PASS | 3.387 | exploratory, not counted | Spectral hardness of the transmitted protons |
| T010 | P4 | spectral normalised L1 | 0.03271 | <= 0.060 | PASS | 0.02729 | exploratory, not counted | Bin-by-bin spectral shape agreement (dominated by the low-energy tail) |
| T010 | P5 | fluence above 5 MeV: abs(delta) % | 0.3329 | <= 3 % | PASS | 2.667 | exploratory, not counted | High-energy part of the transmitted spectrum |
| T010 | P6 | perovskite absorbed dose: abs(delta) % | 2.594 | <= 5 % | PASS | 2.406 | counted | Headline criterion |
| T010 | P7 | perovskite dose: abs error alternative < abs error original (Gy) | 1.734 | < 16.3121 Gy (original abs error) | PASS | 14.58 | counted | Improvement over the original model |
| T010 | P8 | layer-wise dose, max abs(delta) over six layers (Au excluded) | 3.800 (worst: substrate_glass) | <= 8 % (all layers except Au) | PASS | 4.2 | counted | Layer-wise dose agreement |
| T010 | P9 | DDD 50 keV-1 GeV (total_srim): abs(delta) % | 2.738 | <= 5 % | PASS | 2.262 | exploratory, not counted | Displacement-damage spectrum weighting above the NIEL-model validity limit |
| T075 | P1 | integrated forward fluence at Boundary 4: abs(delta) % | 1.943 | <= 5 % | PASS | 3.057 | counted | Transport through coverglass, Au and graphene; identical for both models |
| T075 | P2 | transmission: abs(Delta T) percentage points | 0.4644 | <= 2.0 pp | PASS | 1.536 | counted | Same, expressed as the fraction of incident fluence reaching Boundary 4 |
| T075 | P3 | mean transmitted energy: abs(delta) % | 3.197 | <= 5 % | PASS | 1.803 | counted | Spectral hardness of the transmitted protons |
| T075 | P4 | spectral normalised L1 | 0.03551 | <= 0.060 | PASS | 0.02449 | counted | Bin-by-bin spectral shape agreement (dominated by the low-energy tail) |
| T075 | P5 | fluence above 5 MeV: abs(delta) % | 0.2341 | <= 3 % | PASS | 2.766 | counted | High-energy part of the transmitted spectrum |
| T075 | P6 | perovskite absorbed dose: abs(delta) % | 0.1852 | <= 5 % | PASS | 4.815 | counted | Headline criterion |
| T075 | P7 | perovskite dose: abs error alternative < abs error original (Gy) | 0.03114 | < 1.20118 Gy (original abs error) | PASS | 1.17 | counted | Improvement over the original model |
| T075 | P8 | layer-wise dose, max abs(delta) over six layers (Au excluded) | 2.448 (worst: graphene) | <= 8 % (all layers except Au) | PASS | 5.552 | counted | Layer-wise dose agreement |
| T075 | P9 | DDD 50 keV-1 GeV (total_srim): abs(delta) % | 4.833 | <= 5 % | PASS | 0.1675 | counted | Displacement-damage spectrum weighting above the NIEL-model validity limit |

Margin = target minus computed value (percentage points, pp, Gy or L1 units as in the target); for P7 it is the difference of the two absolute errors in Gy. Rows marked 'exploratory' use the ineligible T010 planar run and are not counted. All pass/fail criteria pass. Secondary indicators (not pass/fail):

| case_id | criterion | quantity | computed_value | locked_target | result | status |
|---|---|---|---|---|---|---|
| T010 | reported | Au layer dose: delta alternative % (pre-registered expectation: between -0.4 and +7.9 at 10 um, betw | 4.174 | no pass/fail | YES | COUNTED (eligible data) |
| T010 | S1 | MULASSIS perovskite dose inside the alternative stopping-power envelope | 0.70831 | inside [low, high] | YES | COUNTED (eligible data) |
| T010 | S1 | MULASSIS MoS2 dose inside the alternative stopping-power envelope | 0.83498 | inside [low, high] | YES | COUNTED (eligible data) |
| T010 | S1 | MULASSIS FTO dose inside the alternative stopping-power envelope | 0.61611 | inside [low, high] | YES | COUNTED (eligible data) |
| T010 | S1 | MULASSIS substrate_glass dose inside the alternative stopping-power envelope | 2.5495 | inside [low, high] | NO | COUNTED (eligible data) |
| T010 | S2 | low-energy deficit persists: fluence below 0.1 MeV, delta % | -44.603 | delta <= -25 % | YES | EXPLORATORY, NOT COUNTED (ineligible run) |
| T010 | S3 | perovskite dose |z| (alternative) <= 2 (statistical consistency) | 16.201 | |z| <= 2 | NO | COUNTED (eligible data) |
| T010 | S4 | MULASSIS relative statistical error of the compared quantities <= 1 % | 0.1561 | <= 1 % | YES | COUNTED (eligible data) |
| T010 | S6 | alternative electronic-only perovskite dose: delta % | 2.7547 | information | YES | COUNTED (eligible data) |
| T075 | reported | Au layer dose: delta alternative % (pre-registered expectation: between -0.4 and +7.9 at 10 um, betw | -3.4476 | no pass/fail | YES | COUNTED (eligible data) |
| T075 | S1 | MULASSIS perovskite dose inside the alternative stopping-power envelope | 0.5174 | inside [low, high] | YES | COUNTED (eligible data) |
| T075 | S1 | MULASSIS MoS2 dose inside the alternative stopping-power envelope | 0.64563 | inside [low, high] | YES | COUNTED (eligible data) |
| T075 | S1 | MULASSIS FTO dose inside the alternative stopping-power envelope | 0.39804 | inside [low, high] | YES | COUNTED (eligible data) |
| T075 | S1 | MULASSIS substrate_glass dose inside the alternative stopping-power envelope | 0.018472 | inside [low, high] | YES | COUNTED (eligible data) |
| T075 | S2 | low-energy deficit persists: fluence below 0.1 MeV, delta % | -42.133 | delta <= -25 % | YES | COUNTED (eligible data) |
| T075 | S3 | perovskite dose |z| (alternative) <= 2 (statistical consistency) | 0.63341 | |z| <= 2 | YES | COUNTED (eligible data) |
| T075 | S4 | MULASSIS relative statistical error of the compared quantities <= 1 % | 0.29192 | <= 1 % | YES | COUNTED (eligible data) |
| T075 | S6 | alternative electronic-only perovskite dose: delta % | 0.28516 | information | YES | COUNTED (eligible data) |

Reading of the secondary indicators: S1 (envelope): perovskite, MoS2 and FTO doses are inside the envelope at both thicknesses; the substrate-glass dose is outside at 10 um. S2: the low-energy deficit persists at both thicknesses. S3: the perovskite dose is statistically consistent only at 75 um (|z| = 0.63). S4: all relative MULASSIS statistical errors are at or below 1 %. The engineering criteria were passed; this is not statistical consistency.

## 6. Spectral and DDD findings

| case_id | MAE_cm2_per_bin | RMSE_cm2_per_bin | normalised_L1 | normalised_RMSE | region_lt0p1_delta_pct | region_0p1_5_delta_pct | region_gt5_delta_pct | bins_model_zero_MC_nonzero | bins_MC_zero_model_nonzero | mean_abs_rel_err_over_used_bins | analysis_tier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T010 | 1.564e+06 | 2.3283e+06 | 0.032707 | 0.048692 | -44.603 | -0.59118 | 0.33292 | 0 | 0 | 0.14699 | exploratory |
| T075 | 7.2397e+05 | 1.2435e+06 | 0.035511 | 0.060995 | -42.133 | -2.9111 | -0.23413 | 0 | 0 | 0.155 | counted |

- **The low-energy deficit persists:** MULASSIS fluence below 0.1 MeV is -42.1 % (75 um) and -44.6 % (10 um, exploratory) below the model, as in all four earlier thicknesses (-41.8 to -45.7 %). Above 5 MeV the agreement is within 0.4 %.
- **DDD:** above 50 keV the difference is -4.83 % (75 um; target 5 %) and -2.74 % (10 um, exploratory). The 10-50 keV range, where the NIEL treatment is only a model-consistency check, is -70.1 % / -72.5 %, and holds 10.3 % / 20.4 % of the model's full-spectrum DDD; the full-spectrum difference is -11.5 % / -17.0 % (reported only). The deficit produces a large full-spectrum DDD difference, mostly from the 10-50 keV range. The alternative stopping power does not change any of these numbers (identical Boundary-4 spectra).
- DDD here is the forward-planar NIEL-weighted spectrum estimate, not a volumetric displacement-damage calculation; the NIEL tables and the treatment below 50 keV are unchanged.

## 7. Stopping-power sensitivity envelope

| case_id | layer | MULASSIS_Gy | alternative_nominal_Gy | envelope_low_Gy | envelope_high_Gy | inside_envelope | distance_outside_envelope_pct | delta_ICRU49_IS_pct | delta_ICRU49_all_pct |
|---|---|---|---|---|---|---|---|---|---|
| T010 | perovskite | 68.566 | 66.832 | 62.651 | 71.002 | True | 0 | 0.92477 | 1.131 |
| T010 | MoS2 | 82.775 | 79.983 | 75.748 | 84.164 | True | 0 | 2.7645 | 1.9574 |
| T010 | FTO | 72.984 | 71.675 | 65.689 | 77.53 | True | 0 | 1.6398 | 1.0765 |
| T010 | substrate_glass | 119.96 | 115.57 | 114.54 | 116.66 | False | 2.826 | 3.693 | 3.6516 |
| T075 | perovskite | 16.842 | 16.811 | 15.904 | 17.717 | True | 0 | -1.1135 | -1.1943 |
| T075 | MoS2 | 20.339 | 20.117 | 19.348 | 20.882 | True | 0 | -0.26857 | -1.3042 |
| T075 | FTO | 18.17 | 18.428 | 17.185 | 19.66 | True | 0 | -1.4719 | -2.2527 |
| T075 | substrate_glass | 28.912 | 29.001 | 28.908 | 29.097 | True | 0 | -0.3547 | -0.3724 |

The envelope (alternative stopping power x (1 +- r(E))) is a sensitivity band built from observed deviations; it is not a statistical confidence interval, and its construction was not independent of the earlier benchmark. It contained the MULASSIS dose in the perovskite, MoS2 and FTO layers at both thicknesses; the substrate-glass dose at 10 um lies 2.8 % above its upper edge.

## 8. Conditional shielding-decision analysis (hypothetical dose limits)

Candidate set {5, 10, 25, 50, 75} um for all three models (MULASSIS doses: validated 5, 25, 50 um and the new 10, 75 um); the 100 um conditionally compatible result is in a separate sensitivity set. t_min = min{t : D(t) <= limit}; intervals [from, to) with exact endpoints; both models use the same set and domain.

| candidate_set | model | n_disagreement_windows | total_width_Gy | under_shielding_width_Gy | over_shielding_width_Gy | total_width_pct_of_domain |
|---|---|---|---|---|---|---|
| primary {5, 10, 25, 50, 75} um | original CSDA | 5 | 56.699 | 56.699 | 0 | 56.652 |
| primary {5, 10, 25, 50, 75} um | alternative CSDA | 5 | 6.1188 | 6.1188 | 0 | 6.1138 |
| primary {5, 10, 25, 50, 75} um | alt envelope low | 5 | 21.073 | 21.073 | 0 | 21.056 |
| primary {5, 10, 25, 50, 75} um | alt envelope high | 5 | 8.7927 | 0 | 8.7927 | 8.5643 |
| sensitivity {5, 10, 25, 50, 75, 100} um (100 um MULASSIS dos | original CSDA | 6 | 57.371 | 57.371 | 0 | 57.324 |
| sensitivity {5, 10, 25, 50, 75, 100} um (100 um MULASSIS dos | alternative CSDA | 6 | 6.2797 | 6.2797 | 0 | 6.2746 |
| sensitivity {5, 10, 25, 50, 75, 100} um (100 um MULASSIS dos | alt envelope low | 6 | 21.894 | 21.894 | 0 | 21.876 |
| sensitivity {5, 10, 25, 50, 75, 100} um (100 um MULASSIS dos | alt envelope high | 6 | 9.2915 | 0 | 9.2915 | 9.0501 |
| benchmark_v8 set {5, 25, 50} um | original CSDA | 3 | 39.185 | 39.185 | 0 | 39.153 |
| benchmark_v8 set {5, 25, 50} um | alternative CSDA | 3 | 4.3537 | 4.3537 | 0 | 4.3502 |
| benchmark_v8 set {5, 25, 50} um | alt envelope low | 3 | 14.22 | 14.22 | 0 | 14.208 |
| benchmark_v8 set {5, 25, 50} um | alt envelope high | 3 | 5.482 | 0 | 5.482 | 5.3396 |
| {5, 10, 25, 50} um | original CSDA | 4 | 55.497 | 55.497 | 0 | 55.452 |
| {5, 10, 25, 50} um | alternative CSDA | 4 | 6.0877 | 6.0877 | 0 | 6.0827 |
| {5, 10, 25, 50} um | alt envelope low | 4 | 20.135 | 20.135 | 0 | 20.119 |
| {5, 10, 25, 50} um | alt envelope high | 4 | 7.9181 | 0 | 7.9181 | 7.7123 |
| {5, 25, 50, 75} um | original CSDA | 4 | 40.387 | 40.387 | 0 | 40.354 |
| {5, 25, 50, 75} um | alternative CSDA | 4 | 4.3849 | 4.3849 | 0 | 4.3813 |
| {5, 25, 50, 75} um | alt envelope low | 4 | 15.158 | 15.158 | 0 | 15.145 |
| {5, 25, 50, 75} um | alt envelope high | 4 | 6.3566 | 0 | 6.3566 | 6.1915 |

On the primary expanded set the total width of the limit ranges in which the model selects a different candidate than MULASSIS is 56.70 Gy (original) and 6.12 Gy (alternative), 89.2 % narrower. On the benchmark_v8 set {5, 25, 50} the same code gives 39.19 and 4.35 Gy (88.9 %), reproducing benchmark_v8. **Both widths grow when candidates are added** ({5,25,50} -> {5,10,25,50}: the new 10 um window alone adds 16.3 Gy for the original model); that growth is a property of the candidate set, not of the models, and must not be read as a change in model physics. The meaningful comparison is the ratio at equal candidate sets: about 11 % at {5,25,50} and 11 % at {5,10,25,50,75}. Both CSDA models always select an equal or thinner candidate than MULASSIS (under-shielding in the sense of the hypothetical limit); only the envelope's upper edge reverses this. At a hypothetical 75 Gy limit the original CSDA selects 5 um, the alternative CSDA and MULASSIS 10 um. No tolerance limit is justified and no optimum thickness is implied.

## 9. Outcome under the locked protocol

| item | value |
|---|---|
| formal outcome under the locked decision table | Inconclusive (a required run is excluded under section 8: T010_PLANAR) |
| exploratory outcome if T010_PLANAR were admitted (not preregistered) | Predictive success (this benchmark) |
| criteria evaluated on eligible data only (counted) | {'T010': {'P1': None, 'P2': None, 'P3': None, 'P4': None, 'P5': None, 'P6': True, 'P7': True, 'P8': True, 'P9': None}, 'T075': {'P1': True, 'P2': True, 'P3': True, 'P4': True, 'P5': True, 'P6': True, 'P7': True, 'P8': True, 'P9': True}} |
| criteria including the exploratory T010 planar values | {'T010': {'P1': True, 'P2': True, 'P3': True, 'P4': True, 'P5': True, 'P6': True, 'P7': True, 'P8': True, 'P9': True}, 'T075': {'P1': True, 'P2': True, 'P3': True, 'P4': True, 'P5': True, 'P6': True, 'P7': True, 'P8': True, 'P9': True}} |
| failed pass/fail criteria (all tiers) | none |

Decision table (locked): success = P1-P9 pass at both thicknesses; partial = P6 and P7 pass at both and another criterion fails; mixed; failure to generalise; inconclusive = a required run is excluded under section 8 (T010_PLANAR). The formal outcome is therefore **inconclusive**; the evaluable criteria and the exploratory values all pass.

## 10. What this does and does not establish

Established (prospective, interpolation, same Monte Carlo code): the alternative stopping-power treatment predicted the perovskite dose at 75 um within 0.19 % (statistically consistent) and at 10 um within 2.6 % (systematic residual), and removed 89-97 % of the original model's dose error, with predictions frozen beforehand. Not established: experimental validation; generalisation beyond two interpolation thicknesses, this stack and this environment; physical exactness; the origin of the low-energy deficit or of the Au-layer differences; the authenticity of the recovered files and of the source spectrum table. Details: `SCIENTIFIC_INTERPRETATION.md`, `RESEARCH_LIMITATIONS.md`.

## 11. Files

Tables `tables/` (13 requested CSV files plus supporting tables), figures `figures/v9_fig01 ... v9_fig11` (PNG 300 dpi, PDF, SVG), scripts `scripts/b01 ... b10`, native inputs `native_exports/` with `NATIVE_INPUT_MANIFEST.sha256`, ledger `preregistration/PREREGISTRATION_LEDGER.csv`, verification `reports/FINAL_VERIFICATION_REPORT.md`.
