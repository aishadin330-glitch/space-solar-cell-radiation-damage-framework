# DDD at the perovskite entrance, 100 µm coverglass: built-in CSDA model vs MULASSIS

Reproduce (about 12 s; writes only into this folder, historical runs untouched):

```
python -m src.ddd_compare paper_stack.yaml --inputs-dir diagnostics/ddd_comparison_t100/inputs --niel-dir diagnostics/srniel --out-dir diagnostics/ddd_comparison_t100
```

No degradation curve, BOL power or requirement is read. The saved 263.17 W selection (synthetic GaAs inputs) was not rerun and is unchanged. Everything here is transport + DDD
(units: fluence cm⁻² per bin, NIEL MeV cm²/g, DDD MeV/g). Plots are labelled DIAGNOSTIC because one critical check (boundary identity) is not verified.

**Assumptions carried by every number.** Thresholds: *SRIM-based* = stack-paper set (C 28, H 10, N 28, S 25, Pb 25, I 25 eV); *AIMD-based* = **partly transferred** from MAPbI₃ (C, H, N 11; Pb 8; I 9 eV),
**sulfur 25 eV assumed**. Hadronic term: from SR-NIEL "Hadron + Coulomb", **covers C, N, S only (12.1 % of the mass)**; H, I, Pb are outside its Z range. NIEL is a perovskite-specific SR-NIEL table, proton only, entrance-spectrum estimate.

## 1. Starting evidence (`starting_evidence.csv`)
The four saved per-bin DDD files were summed and also recomputed from `run6_omni.csv` × the four NIEL tables (log-log at the exact bin centres):

| scenario | saved sum | recomputed | stated | hadronic / threshold effect |
|---|---|---|---|---|
| Coulomb, SRIM | 3.18399e7 | 3.18399e7 | 3.1840e7 | |
| Coulomb + hadronic, SRIM | 3.19978e7 | 3.19978e7 | 3.1998e7 | +0.496 % |
| Coulomb, AIMD | 3.60517e7 | 3.60517e7 | 3.6052e7 | |
| Coulomb + hadronic, AIMD | 3.62097e7 | 3.62097e7 | 3.6210e7 | +0.438 % |

AIMD vs SRIM: +13.2 % (Coulomb), +13.2 % (total). All four files have 100 bins and identical centres, fluence and errors (the same spectrum). Scope kept: hadronic +0.44–0.50 %, thresholds ≈ 13 %.

## 2. Is Run 6 a valid match? (`source_scoring_audit.csv`)
The native `.mlr/.mlo` files were never saved; the inputs were parsed (not retyped) from the text pasted into the session (`inputs/`). Run 6 is linked to its report only by the identical timestamp (11:11:24) and tag ml-v01-26.

| item | status | evidence |
|---|---|---|
| particle, physics, histories | verified | proton, QBBC, Geant4 10.01.p03, 10 nm cuts, 1e6 histories |
| ordered stack, thicknesses, materials, densities | verified | all 7 layers equal `paper_stack.yaml` in order (2.2/19.3/2.25/**1.85**/4.78/3.38/2.2 g/cm³); `FTO_Approx` is SnO₂, not real FTO |
| coverglass 100 µm, beam starts in front of it | verified | Layer-1 100 µm; incident z = −50.8 µm, glass front face −50.7175 µm |
| mission fluence | verified | report 8.5289e9; AP9 total 8.528879e9; boundary-1 forward 8.528853e9 (ratio 0.999997) |
| energy range / bins | verified | 10 keV–1 GeV, 100 bins, edges equal the pipeline grid (max 2.7e-5); no counts below 0.1 MeV where AP9 is zero |
| model source is the case-defined file | verified | sha256[:16] fe999c37ffc621b3 |
| direction | verified from data | boundary-1 forward fluence is identical bin by bin in planar and omnidirectional scoring ⇒ cos θ = 1 for every incident particle: a mono-directional normal beam (isotropic would give ×2). Boundary-4 fluence is 20.0 % of boundary 1, as for a 100 µm glass |
| Run 6 and the planar run are one simulation | verified from data | identical boundary-1 spectra; omnidirectional ≥ planar in all 100 bins at boundary 4 (1/\|cos θ\| ≥ 1) |
| AP9 spectrum shape, bin by bin | **partial** | total agrees; per-bin χ²/ndf 7.9, ratios 0.92–1.09 (bins with ≥400 counts); worst bins sit next to AP9 table energies (0.2, 0.4, 2 MeV): MULASSIS interpolates the table differently. Its source file was not exported |
| boundary index 4 = perovskite entrance | **NOT VERIFIED** | the export carries only FLU_BDY = 4; "boundary k+1 is behind layer k" is the case-package convention. Built-in DDD at the other interfaces: b2 −0.36 %, b3 +0.07 %, b5 +0.82 % |
| rebinning | verified | none (identical edges). The importer's interpolating rebin would change this block's total by −0.17 % |

**Which quantity is compatible.** The built-in model slows a normal beam straight ahead (no scattering): its fluence is a *planar forward* fluence (planar = omnidirectional). The like-for-like MULASSIS quantity is therefore **planar forward (0–90°) at boundary 4**,
from the planar run with the same settings (10:47:33; identical to the 10:41:57 run). Run 6 (omnidirectional) weights each crossing by 1/|cos θ|, the physically right weight for damage in a thin layer, but the model has no angular spread to compare it with.
Total fluence at boundary 4: model 1.7357e9; MULASSIS planar forward 1.7058e9; omnidirectional forward 1.7141e9; omnidirectional all angles 1.7165e9.

**Verdict on the match: not fully verified** (boundary identity by convention only; AP9 shape only in total; native files missing). Exact exports needed: the native `spenvis_mlr.txt` / `spenvis_mlo.txt` of both runs, the SPENVIS MULASSIS source-definition page (spectrum file, angular distribution), and a boundary-5 run (the perovskite energy loss then identifies boundary 4 directly).

## 3. DDD, both transports, four NIEL scenarios (`ddd_comparison.csv`)
Same bins 0.01–1000 MeV, same NIEL at bin centres, per-bin fluence (no width applied twice), below-grid fluence not counted in either (the model has 2.49e6 cm⁻² below 10 keV; MULASSIS does not score below 10 keV).
**A = like-for-like (model − MULASSIS planar forward):**

| NIEL scenario | model | MULASSIS | abs. diff | % vs MULASSIS | MC 1σ (of MULASSIS) |
|---|---|---|---|---|---|
| Coulomb, SRIM | 3.0452e7 | 2.7755e7 | +2.698e6 | **+9.72 %** | 0.47 % |
| Coulomb + hadronic, SRIM | 3.0611e7 | 2.7912e7 | +2.699e6 | +9.67 % | 0.47 % |
| Coulomb, AIMD | 3.4439e7 | 3.1350e7 | +3.089e6 | +9.85 % | 0.47 % |
| Coulomb + hadronic, AIMD | 3.4597e7 | 3.1508e7 | +3.089e6 | +9.81 % | 0.47 % |

Other pairings (Coulomb, SRIM): **B** model vs omnidirectional forward 2.9745e7: **+2.38 %** (MC 0.99 %); **C** model vs Run 6 omnidirectional all angles 3.1840e7: **−4.36 %** (MC **6.3 %**, one single-count bin at 12.6–14.1 keV carries 6.5 % of this DDD, so −4.4 % is within 1σ);
**D** model driven by MULASSIS's own boundary-1 spectrum vs planar forward: +9.67 %. The sign of the "disagreement" depends on the scored quantity; only A is like-for-like.

Kept separate: **statistical** = MULASSIS `Error` × NIEL in quadrature, bins independent (crossings of one history in several bins are correlated, so this is approximate); **numerical** = built-in incident-energy sampling: the configured 6400 points/decade gives a model DDD 0.78–0.81 % above the converged value (only 94 of 100 bins populated; 204 800 is used as nominal; `model_numerics.csv`);
**threshold/hadronic** = the four rows: the percent difference moves by only 0.18 points across scenarios while the absolute DDD moves 13 %.

## 4. Where and why they differ (`ddd_difference_by_interval.csv`, `diagnostic_cutoff_straggling.csv`, plots)
Pairing A, Coulomb SRIM, total +2.70e6 MeV/g: **10–50 keV +1.83e6 (67.8 %)**, 50–100 keV +2.2e5 (8.1 %), 0.1–0.2 MeV −8e4, 0.2–1 MeV +2.6e5 (9.8 %), 1–3 MeV +3.8e5 (14.2 %), 3–10 MeV +8e4 (3.0 %), above 10 MeV +5e3 (0.2 %).
**Protons below 100 keV give 76 % of the difference in every scenario.** In the 10–50 keV tail the model has 3.9e6 cm⁻² against 1.3e6 for MULASSIS (about 150 MULASSIS counts, Poisson ±8 %): a factor three, not noise.
Tests (all in `diagnostic_cutoff_straggling.csv`, sampling 51 200/decade):

| test | result for the DDD gap (Coulomb, SRIM; starts at +9.7 %) |
|---|---|
| use MULASSIS's boundary-1 spectrum as the model source | +9.67 %: the source definition is not the cause |
| thicken the coverglass by 3.5 % (factor 1.0351 makes the total fluence equal MULASSIS's) | +7.0 %: the cut-off offset explains the fluence (+1.75 %) and ≈ 2.7 points of the DDD gap |
| plus Gaussian energy smear, Bohr width 41.6 keV / 60 keV | +5.2 % / +4.2 %: straggling helps, does not close it |
| gold film ×2 / ×3 areal density (longer scattered path) | +7.5 % / +8.1 %: worse, not the cause |

The 3.5 % thickness offset is the size of two candidates (a by-hand estimate, **not** part of the command): MULASSIS lists Imean(SiO₂) = 125.7 eV; with the ICRU-49 value 139.2 eV (my recollection, **not printed in this repo**) the range changes by ≈ 2.8 %, and the PSTAR table's projected/CSDA detour factor of 0.9933 at 3 MeV adds ≈ 0.7 %.
Cause of the remaining +4–5 % (the low-energy tail) is **unresolved**; untested candidates are Geant4's low-energy proton stopping/straggling for SiO₂ and its tracking limits. Evidence that would decide it: the boundary-2 (coverglass exit) spectrum and a mono-energetic ≈ 3.3 MeV run.

## 5. Power claim and coverglass recommendation
This result answers a question about 100 µm only. A minimum thickness needs a cell-specific power response (the current curve is synthetic GaAs), a documented requirement (263.17 W/m² is illustrative), and MULASSIS evidence for thinner candidates (only 100 µm exists).

## Executed
`python -m src.ddd_compare --parse-mulassis-text … --inputs-dir …/inputs` (once); the reproduction command above; `python -m pytest tests/test_ddd_compare.py` (13 passed); `python -m pytest` full suite: **164 passed, 1 xfailed** in 370 s.
New code: `src/ddd_compare.py`, `ddd_comparison()` in `src/plots.py`, `tests/test_ddd_compare.py`, README section.

## Direct answers
1. **Was the source and scoring match verified?** Partly. Verified: stack, coverglass, fluence normalisation, energy bins, normal-incidence direction, same simulation as the planar run. Not verified: the boundary-4 identity (convention only), the AP9 per-bin shape (total only) and the native files.
2. **What DDD difference was established at 100 µm?** Built-in minus MULASSIS planar forward, like-for-like: **+2.7e6 to +3.1e6 MeV/g, +9.7 % (9.67–9.85 % over the four NIEL scenarios)**, MC ±0.47 %, numerical ±0.8 %; 76 % of it from protons below 100 keV. Against Run 6 omnidirectional: −4.4 % ± 6.3 % (not significant). Conditional on the unverified boundary identity (±0.8 % if off by one interface).
3. **Evidence still needed for a physical recommendation?** Native MULASSIS files and the source definition; a boundary-5 run; MULASSIS at more thicknesses (5, 25, 50, 200 µm); a cell-specific power response and a documented requirement (and a perovskite displacement-damage-to-power relation: the literature shows equal DDD does not give equal loss); the AIMD sulfur threshold and a resolved low-energy tail.

## Addendum (later on 2026-12-03)
- **AP9 per-bin shape** (`source_interpolation_tests.csv`): four rules for turning the AP9 table into per-bin fluence were compared with the MULASSIS boundary-1 forward bins. The pipeline's log-log rule is best (χ² per bin 7.9, 7 of 80 bins beyond 4σ, all next to table energies); piecewise-constant/linear, semi-log and F-linear-in-ln E are far worse (χ² per bin 662, 244, 97). The MULASSIS source file itself is still missing, so the item stays *partial*.
- **Run record** of all six runs (settings, identifiers, stack): `RUN_RECORD_t100.md`. Boundary 4 remains **NOT VERIFIED**: a boundary-5 run is needed (see `../benchmark_v6/MULASSIS_RUN_LIST.md`).
- **Per-thickness table** (built-in with perovskite NIEL for all five thicknesses, MULASSIS only where a genuine export exists): `../benchmark_v7/thickness_decision_table.csv`.
- Full suite after these additions: 174 passed, 1 xfailed (`tests/test_ddd_compare.py`: 21 tests).
