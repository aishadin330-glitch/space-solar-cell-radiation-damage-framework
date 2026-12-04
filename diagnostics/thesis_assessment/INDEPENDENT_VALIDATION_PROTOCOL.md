# Independent validation protocol (proposal only)

**Nothing in this protocol has been run.** No simulation was launched in this phase, and no prediction has been registered. The purpose is to turn the retrospective benchmark into an independent predictive test of the alternative model (and of the original model) and to establish how far the result generalises.

## 1. Principles

1. Predictions are produced by a frozen model and fixed before any reference result for the new cases exists; they are not adjusted afterwards.
2. Acceptance metrics and criteria are written down in the registration file before the reference runs, and justified by the statistical error of the reference and by the stopping-power envelope, not by the observed agreement.
3. All outcomes are reported, including failures; no case is dropped after the fact.
4. Agreement of two simulations is not validation of the physics: the protocol includes a second code and measurements.

## 2. Freeze

- Record SHA-256 of `src/`, `diagnostics/benchmark_v8/model/`, both configuration files, the stopping tables, `data/spenvis/protons_integral.dat` and the NIEL tables (`diagnostics/benchmark_v8/tables/preservation_manifest.sha256` is the starting point; extend it to the v8 model tables).
- Tag the freeze with a date and have it countersigned (supervisor e-mail or an OSF/Zenodo registration) so that the timestamp is independent of the author.

## 3. Registered predictions (before the reference runs)

- **Unseen coverglass thicknesses (suggested; none was simulated with MULASSIS):** 10, 15, 35, 75 and 150 um, spanning and extending the tested set {5, 25, 50, 100} um; at least two inside the tested range (interpolation) and one outside (extrapolation). Choose them before looking at any further result.
- **Configuration variations not used in development:** perovskite thickness 0.45 um (the SCAPS starting value in the reference paper) and 0.8 um; the reversed irradiation direction of the reference paper (Au side first with a cover glass); a different cover material (for example a sapphire or silicone layer) to test the stopping-power treatment on a material outside the development set.
- **Quantities:** transmitted forward fluence at the perovskite entrance, transmission T, mean transmitted energy, spectral errors by region (<0.1, 0.1-5, >5 MeV), dose in every layer, forward-planar DDD, and the hypothetical-limit decision intervals, each for the original and the alternative model and the stopping-power envelope.
- **Registration file:** one CSV with columns `case_id, thickness_um, stack_variant, quantity, model, predicted_value, envelope_low, envelope_high, pre_specified_metric, pre_specified_criterion, code_hash, registration_timestamp, registered_by`, hashed (SHA-256) and deposited before step 4.
- **Criteria (to be set in the registration, with this logic):** for each quantity, agreement is declared when |model - reference| <= max(k sigma_MC, envelope half-width), with k and the envelope fixed in advance; report also the signed errors and the standardised residuals; additionally pre-specify that the dose-limit disagreement width of the alternative model must not exceed that of the original model for the unseen set.

## 4. Reference runs (new MULASSIS simulations: to be done by the user later)

- Configuration identical to the registered case, produced from the same macro generator, with native files, reports and screenshots archived with SHA-256 immediately; no recovered or pasted text.
- At least 1e7 histories (so that the dose statistical error of every layer is well below the envelope), three independent seeds to estimate the run-to-run scatter, and the same bin structure.
- Scoring at every internal boundary (1 to 8) so that the low-energy deficit and the Au dose can be traced, and both planar and omnidirectional fluence.
- **Production-cut convergence checks:** correct region assignment so that the intended thresholds apply to the layers (the reports must print the layer materials under the intended region), then a series of range cuts (for example 1 um, 100 nm, 10 nm) and step limits, until the layer doses change by less than their statistical error.
- **Material-definition control:** the same stack with materials defined so that Geant4 uses NIST/PSTAR data (NIST names or chemical formulas) versus user-defined materials, to test the elemental-ICRU49 hypothesis for the 1-2 % fluence deficit and the Au gap.

## 5. Independent stopping-power and transport evidence

- A second transport or stopping-power source not derived from PSTAR/ICRU49 tables: SRIM/TRIM (ranges, transmission, energy loss), a Geant4 run with a different EM constructor (for example the option-4 or Livermore constructor, which include nuclear stopping), and, where available, FLUKA, PHITS or MCNP; the same registered quantities are extracted from each.
- Compound-specific data: stopping power of iodine- and sulfur-containing compounds (to replace the Xe and Si/Ar proxies), for example from published measurements or from a calculation with an independent method, with its own uncertainty.

## 6. Experimental validation requirements

- Proton energy-loss and transmission measurements through thin films of the stack materials (SiO2 foils of known areal density, Au and carbon films, a perovskite film) at 0.3-3 MeV and 5-20 MeV with a silicon detector or magnetic spectrometer; compare the transmitted spectra and mean energy with the models.
- Absorbed-dose measurements in thin layers (thin-film dosimeters) behind coverglass of two thicknesses, with calibrated beam fluence, to test the dose predictions.
- Defect and device response of the actual stack versus proton fluence at 0.05-0.15 MeV (as recommended in the verified literature) with J-V and defect spectroscopy: this is the only route to a scientifically justified tolerance criterion and is independent of the transport comparison.

## 7. Evaluation and reporting

1. Compute the registered metrics for every case; no re-fitting, no model change after the reference results are known.
2. Report for each quantity the signed error, the error in MC sigma, whether the reference lies inside the envelope, and the change in the decision-window width between the models.
3. Classify the outcome per quantity as **independent predictive agreement**, **disagreement**, or **inconclusive** (reference statistics insufficient), and state which cases were interpolations and which extrapolations.
4. A model change made after the results (for example to explain a failure) is a new model and needs a new registration cycle.

## 8. Stop rules and interpretation

- If the alternative model does not beat the original on the unseen set under the registered criteria, report that the benchmark improvement did not generalise.
- Only if the registered criteria are met on the unseen thicknesses, the second code and the measurements, may the model be described as independently validated for the tested range; even then, it is limited to protons, normal incidence, the ISS-type spectrum and the stacks tested.
- Extension to other environments or particle species requires its own protocol and is outside this one.

## 9. Template of the prediction/outcome record (empty)

| case_id | thickness (um) | quantity | model | predicted | envelope low | envelope high | criterion (pre-registered) | reference value | reference error | outcome |
|---|---|---|---|---|---|---|---|---|---|---|
| (to be filled before the reference runs) | | | | | | | | | | |

## 10. Why this is needed
The present results already show the limits of the retrospective evidence: the residual dose error of the alternative model is still 28 MULASSIS sigma at 5 um, and the total width of the hypothetical decision-disagreement ranges is 39.19 -> 4.35 Gy for the three cases already examined. Only an independent test can show whether the improvement is general.
