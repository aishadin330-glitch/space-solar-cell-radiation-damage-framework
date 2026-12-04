# Protocol deviations (Stage B)

Written 2026-12-04T11:10:57Z UTC, before the comparison results were interpreted. No criterion, definition or outcome rule of the locked protocol was changed. Erratum 1 (incident position) pre-dates the simulations.

## Deviation A: T010_PLANAR scored all eight boundaries

**Fact.** The macro has `/analysis/fluence/add 1 ... 8`; the MLO holds 24 blocks (2400 records). The Stage A guide forbade other boundaries, and locked rule 8.6 requires 'six complete data blocks' with Boundaries 1 and 4. T075_PLANAR has exactly six blocks.

**Analysis.** Additional fluence scoring is normally observational (scoring does not change the physics list, geometry or source). I could not verify that for this MULASSIS tag: the ESA manual page was not retrievable and no MULASSIS source is available, so the absence of an effect cannot be established from documentation or implementation. Data-based checks that do not depend on the predictions: the Boundary-1 forward spectrum of T010 is statistically indistinguishable from the other runs (chi2 per bin versus T075 0.93; versus the earlier runs 1.06-1.30) and its chi2 per bin against the frozen AP9 grid (8.35) equals that of the other runs; the fluence decreases monotonically from Boundary 1 to 7 (`EXPLORATORY_T010_BOUNDARY_PROFILE.csv`); the run time (70.5 s) is longer than the dose run of the same geometry (46.8 s), consistent with scoring overhead but not proof. None of these shows that Boundary 4 is unaffected.

**Decision (rule-driven, taken before the comparison).** The locked rule requires six blocks, so T010_PLANAR is **not eligible for the primary benchmark**. The data are preserved in full (all 24 blocks). The primary T010 transport, spectral and DDD criteria (P1-P5, P9) are therefore not counted; they are computed from the Boundary-1/4 blocks as an **exploratory** analysis, clearly labelled, and the formal outcome is 'inconclusive'. This is a data-eligibility failure, not a predictive failure of either model. The T010 dose run is a separate simulation with a compliant macro and is eligible.

**Exploratory use of the other boundaries.** The Boundary 2-7 forward fluences were compared with the CSDA fluence at the entrance of each layer (frozen original model, unchanged). They are consistent with the project convention (Boundary k = entrance of layer k; Boundary 1 = incident fluence, delta 0.0000 %; Boundary 8, behind the last layer, is empty). They also show where the integrated Boundary-4 fluence difference arises: delta = -0.47 % at Boundary 2 (after the glass), -1.78 % at Boundary 3 (after the 80 nm Au layer) and -1.70 % at Boundary 4: most of the 1.7 % fluence deficit appears across the Au layer. This is exploratory, single-thickness and unexplained; it is not used in any claim.

## Deviation B: the GPS source macro and source table are not available

**Fact.** All macros execute `/control/execute spenvis_gps.g4mac`; the file was not found in the repository, Downloads, Desktop, Documents or D:/Study. The new runs reused the SPENVIS project's source settings.

**Analysis (`INCIDENT_SPECTRUM_COMPARISON.csv`).** (1) Boundary-1 forward totals are 8.528881e9 cm^-2 in both new runs (frozen AP9 grid: 8.528879e9). (2) chi2 per bin of the new runs against the frozen AP9 incident spectrum: 8.35, 9.40, versus 7.9-9.3 for the earlier runs: the same level, i.e. the same small systematic difference between the typed source and the AP9 grid (about 0.1-0.2 % per decade of energy, ratios 0.998-1.002 at 0.1-10 MeV). (3) Pairwise chi2 per bin between independent samples (new versus earlier): 0.89-1.30, consistent with statistically identical sources (ideal 1.0; the two highest values, about 1.3 with 80 bins, are mildly high). (4) The new runs use different random sequences (T010 and T075 Boundary-1 spectra differ in 80 of 100 bins).

**Classification.** The statistical consistency of the sampled source is established; the authenticity of the original source table is not. The runs are classified by the locked rules (the source is covered by the macro line and the Boundary-1 check) and the source-provenance limitation is retained. The GPS macro was not reconstructed.

## Deviation C: production cuts

The MLR reports the layer materials in DefaultRegionForTheWorld with 100 um cuts (88.1421 keV e- in the perovskite) although 10 nm global and 1 um regional cuts were requested. This matches the earlier benchmark and is kept as a benchmark limitation; no 10 nm effective-cut claim is made and no convergence study was done.

## Deviation D: provenance of the files (rule 8.8)

The files are recovered text of SPENVIS outputs supplied through ChatGPT. Locked rule 8.8 asks for native, unedited files with no pasted or recovered text; it is not satisfied as written by any run. Because you supplied them knowingly and authorised Stage B, the clause is treated as a user-approved, documented deviation: all runs are labelled `RECOVERED_TEXT_VIA_CHATGPT_NOT_AUTHENTICATED`, and every conclusion inherits that limitation. Had the clause been applied literally, all four runs would be ineligible and the outcome would be inconclusive for every criterion.

## Deviation E: no screenshots

No screenshots were supplied. Rule 8's lead-in names the MLR, MLO and macro as the evidence, and rule 8.7 is satisfied through the macro (`/gps/direction 0 0 1`) and the Boundary-1 check; the screenshot clause is a documentation limitation, as in benchmark_v7.

## Observation F: incident position of T075

T075 prints -0.0383 mm; the rule value is -0.0382 mm. Erratum 1 allows +-0.0001 mm (the 100 um reference printed -0.0508 for -0.0507). Within tolerance; the cause of the one-digit difference is not known.

## Observation G: macros

The three compliant macros equal the expected macros line by line (blank lines and the final newline ignored). The T010 planar macro differs only by the six extra `/analysis/fluence/add` lines (2, 3, 5, 6, 7, 8).
