<!-- stage-b-repeat-banner -->
> **Update (2026-12-04T11:56:40Z UTC):** this report describes attempt 1 (T010_PLANAR ineligible, formal outcome *inconclusive*). The repeat run (attempt 2) was verified and the unchanged decision table now gives **Predictive success (this benchmark)**; see `STAGE_B_ADDENDUM_REPEAT.md` and `repeat_analysis/`.

# Scientific interpretation of the prospective benchmark (Stage B)

Written 2026-12-04T11:10:58Z UTC. Numbers from `tables/`. Formal outcome under the locked decision table: **Inconclusive (a required run is excluded under section 8: T010_PLANAR)**; exploratory outcome if the ineligible T010 planar run were admitted: *Predictive success (this benchmark)* (not preregistered).

## Levels of evidence (kept apart)
| level | what exists | this benchmark |
|---|---|---|
| software verification | independent re-implementation, unit/composition checks, bit-for-bit reproduction of the frozen predictions | yes (phase 2-4, re-verified here) |
| retrospective benchmark evaluation | comparison with MULASSIS cases that were examined during model development (5, 25, 50, 100 um) | yes (benchmark v7/v8) |
| prospective held-out predictive benchmarking | predictions frozen before the new runs, compared without change (10 and 75 um, same Monte Carlo code, interpolation) | **this stage** |
| independent experimental physical validation | measurements or an independent transport code | **none** |
The two new configurations lie inside the examined thickness range (5-100 um); a benchmark against the same code strengthens predictive evidence but does not establish experimental validation, universal applicability or physical exactness.

## 1. Does the alternative model outperform the original model at both unseen thicknesses?
Yes, for the perovskite dose: the absolute error fell from 16.31 to 1.73 Gy at 10 um (improvement 89.4 %) and from 1.201 to 0.031 Gy at 75 um (97.4 %). For transmission, spectra and DDD the two models are identical, so neither outperforms the other there. The alternative model was also closer in MoS2 and FTO at both thicknesses (see `LAYER_DOSE_COMPARISON.csv`); it was not closer in the substrate glass at 10 um (-1.6 % original versus +3.8 % alternative).

## 2. Does it satisfy the preregistered perovskite dose tolerance?
Yes: |delta| = 2.59 % (10 um) and 0.19 % (75 um) against the locked 5 % target. It also satisfies P7 (smaller error than the original) at both. These are engineering tolerances; they do not imply statistical consistency (question 4).

## 3. Which transport and spectral metrics pass or fail?
None fails. Eligible (75 um): P1 fluence 1.94 % (target 5), P2 0.46 pp (2), P3 mean energy 3.20 % (5), P4 L1 0.0355 (0.060), P5 0.23 % (3), P9 DDD 4.83 % (5). Exploratory (10 um, ineligible planar run): all five pass too (fluence 1.70 %, 0.95 pp, 1.61 %, L1 0.033, 0.33 %, DDD 2.74 %). Weak margins: the 75 um mean energy (3.20 % against 5 %) and the 75 um DDD above 50 keV (4.83 % against 5 %). Reading: the transport through the coverglass, Au and graphene agrees with MULASSIS to about 2 % in fluence and 3 % in mean energy; the bin-by-bin spectrum differs much more (mean absolute per-bin relative error 15 % at 75 um) because of the low-energy tail and bin noise.

## 4. Are the remaining dose discrepancies larger than the MULASSIS statistical uncertainty?
At 10 um yes: the alternative-model perovskite error is 16.2 sigma (systematic residual of 1.73 Gy). At 75 um no: 0.63 sigma. In the other layers the alternative model's residuals exceed 2 sigma in several layers (`LAYER_DOSE_COMPARISON.csv`: coverglass and Au are unchanged by the alternative model and differ from MULASSIS by 1.1-4.2 % (13-27 sigma); graphene by -0.4 % (1.6 sigma, within noise) at 10 um and -2.5 % (6.2 sigma) at 75 um; MoS2 3.0 sigma and FTO 5.0 sigma at 75 um). Low MULASSIS statistical error (<= 0.41 % per layer) is not accuracy, and the original model's error is 24 (75 um) and 152 (10 um) sigma.

## 5. Do the sensitivity bounds contain the MULASSIS dose?
For the perovskite, MoS2 and FTO: yes at both thicknesses. For the substrate glass: yes at 75 um, no at 10 um (the MULASSIS dose is 2.8 % above the upper edge). The envelope is a sensitivity band built from earlier benchmark knowledge, not a confidence interval; its coverage is therefore not a probability statement.

## 6. Does the low-energy spectral discrepancy persist?
Yes: MULASSIS is 42.1 % (75 um) and 44.6 % (10 um, exploratory) below the model below 0.1 MeV; in the DDD, 10-50 keV is -70.1 % and -72.5 %. The cause is unresolved. An exploratory look at the extra boundaries of the T010 run suggests that most of the integrated fluence deficit appears across the 80 nm Au layer (Boundary 2 to 3); this is not preregistered, not replicated, and not explained.

## 7. Does the higher-energy DDD comparison satisfy its criterion?
Yes at 75 um (4.83 %, margin 0.17 pp) and, exploratorily, at 10 um (2.74 %). The full-spectrum DDD differs by -11.5 % / -17.0 % and is reported only. NIEL below 50 keV remains a model-consistency check.

## 8. Does the alternative model improve conditional shielding decisions?
On the same expanded candidate set the total width of the dose-limit ranges in which a model selects a different candidate than MULASSIS is 56.70 Gy for the original and 6.12 Gy for the alternative model (89.2 % narrower; 39.19 -> 4.35 Gy on the benchmark_v8 set). Adding the held-out candidates raised both widths; that is a candidate-set effect, not model physics. The alternative model's remaining disagreement is concentrated in five narrow windows (0.031 Gy at 16.81-16.84, 0.052 Gy at 24.54-24.60, 0.56 Gy at 37.30-37.86, 1.73 Gy at 66.83-68.57 and 3.74 Gy at 96.34-100.08 Gy); in every one the alternative model selects a thinner coverglass than MULASSIS (it under-shields), the same direction as the original model. All limits are hypothetical; no tolerance criterion and no optimum thickness follow.

## 9. Which earlier retrospective findings are now supported by prospective evidence?
- The Bethe fallback was the dominant cause of the original dose error, and a PSTAR-based stopping power for the three untabulated layers removes 76-98 % of the dose error over the six thicknesses (89 % and 97 % at the two held-out ones; D02, D03, E02).
- The original CSDA under-predicts the perovskite dose and the deficit shrinks with thickness (C05: +31 % at 10 um, +8 % at 75 um).
- The ~2 % fluence overestimate and sub-1-pp transmission difference of the original transport (C01, C02; 75 um eligible, 10 um exploratory).
- The persistent low-energy deficit and the dominance of 10-50 keV in the DDD discrepancy (C03, D12, D13).
- The size of the hypothetical decision-disagreement reduction on equal candidate sets (F01, about 89 %).
- The identical effective production cuts (D07).
**Not strengthened:** the Au-layer gap (+4.17 % and -3.45 %, mechanism unknown), the substrate-glass dose of the alternative model at 10 um (outside its envelope), and the narrow margins of the 75 um mean energy (3.2 % against 5 %) and DDD above 50 keV (4.83 % against 5 %).

## 10. Unresolved limitations
Experimental validation; generalisation beyond two interpolation thicknesses, one stack and one environment; the origin of the low-energy deficit and of the Au-layer differences; the systematic 2.6 % residual at 10 um; the authenticity of the recovered files and of the source table; the production cuts; the eligibility of T010_PLANAR (a repeat run with Boundaries 1 and 4 only would settle it); the absence of any justified radiation-tolerance criterion. See `RESEARCH_LIMITATIONS.md`.
