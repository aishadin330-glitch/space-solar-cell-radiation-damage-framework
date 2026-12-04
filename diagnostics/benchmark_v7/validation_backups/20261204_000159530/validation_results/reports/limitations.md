# Limitations

## Unavailable native evidence

| thickness_um | simulation | expected_name | status |
|---|---|---|---|
| 5 | planar | t005_planar_mlo.txt | MISSING |
| 5 | planar | t005_planar_mlr.txt | MISSING |
| 5 | planar | t005_planar_macro.txt | MISSING |
| 5 | dose | t005_dose_mlr.txt | MISSING |
| 5 | planar | t005_planar_source.png | MISSING |
| 5 | planar | t005_planar_geometry.png | MISSING |
| 5 | planar | t005_planar_analysis.png | MISSING |
| 5 | planar | t005_planar_cuts.png | MISSING |
| 5 | dose | t005_dose_analysis.png | MISSING |
| 25 | planar | t025_planar_mlo.txt | MISSING |
| 25 | planar | t025_planar_mlr.txt | MISSING |
| 25 | dose | t025_dose_mlr.txt | MISSING |
| 25 | planar | t025_planar_source.png | MISSING |
| 25 | planar | t025_planar_geometry.png | MISSING |
| 25 | planar | t025_planar_analysis.png | MISSING |
| 25 | planar | t025_planar_cuts.png | MISSING |
| 25 | dose | t025_dose_analysis.png | MISSING |
| 50 | planar | t050_planar_mlo.txt | PRESENT_EMPTY_0_BYTES |
| 50 | planar | t050_planar_mlr.txt | PRESENT_EMPTY_0_BYTES |
| 50 | planar | t050_planar_macro.txt | MISSING |
| 100 | planar | t100_planar_mlo.txt | MISSING |
| 100 | planar | t100_planar_mlr.txt | MISSING |
| 100 | planar | t100_planar_macro.txt | MISSING |
| 100 | dose | t100_dose_mlo.txt | MISSING |
| 100 | dose | t100_dose_mlr.txt | MISSING |
| 100 | dose | t100_dose_macro.txt | MISSING |
| 100 | planar | t100_planar_source.png | MISSING |
| 100 | planar | t100_planar_geometry.png | MISSING |
| 100 | planar | t100_planar_analysis.png | MISSING |
| 100 | planar | t100_planar_cuts.png | MISSING |
| 100 | dose | t100_dose_analysis.png | MISSING |

## Configuration and interpretation

Boundary 4 is treated as the perovskite entrance by the project convention. The full injected AP9 spectrum and the effective production cuts in individual layers remain unverified. Configuration failures and unavailable checks are listed by run in the validation report.

Pasted results carry transcription uncertainty. Low Monte Carlo error addresses sampling only. Error propagation assumes independent bins. The covariance between boundary crossings and the independence of different runs are unknown.

CSDA transports straight-ahead primary protons with local energy deposition. The contribution of secondary particles, scattering and low-energy stopping-power approximations to the dose differences has not been isolated. Material and NIEL uncertainties are unquantified.

Planar and omnidirectional scores have different angular weighting. Absorbed dose and displacement damage dose measure different physical effects. Power retention requires additional material-specific evidence.
