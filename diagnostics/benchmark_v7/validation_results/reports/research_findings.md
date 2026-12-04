# Research findings: is CSDA reliable enough to select a coverglass thickness?

## 1. Executive research verdict

**CSDA is reliable enough for preliminary fluence-attenuation screening, and not reliable enough for dose-, damage- or final coverglass-thickness selection.** Using the recovered MULASSIS outputs, the forward proton fluence at the perovskite entrance differs by -2.06 to -1.68 % (CSDA higher) at all four thicknesses, but the transmitted spectrum differs by -46 to -42 % below 0.1 MeV and by -5.0 to +0.9 % at 0.1-5 MeV, the perovskite dose is under-predicted by CSDA (+11.5 % at 50 um, +16.4 % at 25 um, +45.5 % at 5 um; MULASSIS vs CSDA; not a spectrum effect), and the displacement damage dose (-8.8 to -20.1 % MULASSIS vs CSDA over the four thicknesses, -12.8 % at 50 um). Under hypothetical dose limits the two methods select the same tested thickness for some limit ranges and a different one in three windows (e.g. 75 Gy: CSDA 5 um, MULASSIS 25 um), always with CSDA equal or thinner. No justified radiation acceptance criterion exists, so **no coverglass thickness is claimed optimal**.

## 7. Supported scientific conclusions

| use | verdict | evidence |
|---|---|---|
| Preliminary shielding analysis (how much the proton fluence falls with thickness) | ADEQUATE with caveats | forward fluence -2.06 to -1.68 %, T within 1.35 percentage points at 4 thicknesses; CSDA is optimistic (higher transmission) |
| Integrated forward proton fluence at the perovskite entrance | RELIABLE to about 2 % | -2.06 to -1.68 %; statistical error 0.22 % at most; one-sided systematic; 5 um configuration only provisional |
| Transmitted energy spectrum | NOT RELIABLE below 5 MeV | 5 um: <0.1 MeV -46 %, 0.1-5 MeV -0.7 to +0.9 %; 25 um: <0.1 MeV -43 %, 0.1-5 MeV -2.1 to -0.4 %; 50 um: <0.1 MeV -44 %, 0.1-5 MeV -5.0 to -1.2 %; 100 um: <0.1 MeV -42 %, 0.1-5 MeV -4.2 to -2.1 %; above 5 MeV within 1.6 % |
| Absorbed dose in the perovskite layer | NOT RELIABLE | MULASSIS higher by +11.5 % (50 um), +16.4 % (25 um), +45.5 % (5 um); not a spectrum effect |
| Displacement damage dose (forward planar spectrum x SR-NIEL) | NOT RELIABLE (-8.8 to -20.1 %) | 5 um -20.1 %, 25 um -13.8 %, 50 um -12.8 %, 100 um -8.8 % (MULASSIS vs CSDA) |
| Final coverglass thickness selection | NOT SUPPORTED | no justified criterion; the methods select different tested thicknesses inside the hypothetical-limit windows above, CSDA always equal or thinner |

1. CSDA reproduces the integrated forward proton fluence at the perovskite entrance to about 2 % (CSDA higher) at 5, 25, 50 and 100 um; the difference is systematic, not statistical.
2. It cannot be validated by integrated fluence alone: the energy spectrum differs by -46 to -42 % below 0.1 MeV and by -5.0 to +0.9 % between 0.1 and 5 MeV (|z| up to 112 sigma), while it agrees within 1.6 % above 5 MeV.
3. Perovskite-layer dose and damage are under-predicted by CSDA relative to MULASSIS (+5.5 to +45.5 % in dose, -8.8 to -20.1 % in DDD, MULASSIS vs CSDA), growing with decreasing coverglass thickness; the dose gap comes from the layer physics, not from the transmitted spectrum.
4. Therefore CSDA is a valid first-pass tool for fluence attenuation and a poor basis for dose- or damage-based selection of a thin coverglass, and it must not be tuned to MULASSIS to hide this.
5. The two methods do not select the same tested thickness for all hypothetical dose limits: they agree for some ranges and disagree in three windows, always with CSDA optimistic. Whether either choice is acceptable cannot be said without a justified criterion.
6. The preliminary numbers are reproduced from the files (`tables/user_supplied_values_check.csv`): MULASSIS forward fluences 5.821309e9, 3.332913e9, 2.500941e9 cm-2 and perovskite doses 100.0819, 37.85787, 24.59494 Gy; the 100 um forward fluence 1.7058e9 cm-2 is retrieved from the pasted 10:47:33 text, its dose 12.825 Gy is incompatible.

## 6. Hypothetical shielding-decision sensitivity analysis

**No scientifically justified radiation acceptance criterion exists for this cell, so no coverglass thickness is claimed to be optimal.** The limits below are HYPOTHETICAL perovskite-layer dose limits used only to show how the two methods' decisions diverge; they are not material tolerances. 'Selected thickness' = the thinnest tested thickness whose dose is <= the limit. Primary tested set {5, 25, 50} um (the cut-incompatible 100 um dose is excluded); the set including the flagged 100 um dose is a labelled diagnostic (`tables/decision_agreement_ranges.csv`).

Exact limit ranges [from, to) in Gy (primary set):

| limit_from_Gy_inclusive | limit_to_Gy_exclusive | csda_selects_um | mulassis_selects_um | agree |
|---|---|---|---|---|
| 0 | 22.06 |  |  | True |
| 22.06 | 24.59 | 50 |  | False |
| 24.59 | 32.51 | 50 | 50 | True |
| 32.51 | 37.86 | 25 | 50 | False |
| 37.86 | 68.78 | 25 | 25 | True |
| 68.78 | 100.1 | 5 | 25 | False |
| 100.1 | inf | 5 | 5 | True |

- **Same thickness selected** for limits in: [0, 22.06) Gy: CSDA none passes, MULASSIS none passes; [24.595, 32.514) Gy: CSDA 50 um, MULASSIS 50 um; [37.858, 68.775) Gy: CSDA 25 um, MULASSIS 25 um; [100.08, no upper bound) Gy: CSDA 5 um, MULASSIS 5 um.
- **Different thickness selected** for limits in: [22.06, 24.595) Gy: CSDA 50 um, MULASSIS none passes; [32.514, 37.858) Gy: CSDA 25 um, MULASSIS 50 um; [68.775, 100.08) Gy: CSDA 5 um, MULASSIS 25 um.
- **75 Gy example (hypothetical):** CSDA selects 5 um and MULASSIS 25 um; 75 Gy lies inside the disagreement window [68.78, 100.1) Gy. Not a tolerance of the material.
- Including the flagged 100 um dose adds one more disagreement window, [12.15 - 12.83] Gy (CSDA 100 um, MULASSIS none), and shifts nothing else; its dose is cut-incompatible and is not used for any conclusion.
- **In every disagreement window CSDA selects an equal or thinner tested thickness than MULASSIS** (it is optimistic about the dose).

**Discrete vs continuous.** The selection is over four discrete tested thicknesses (5, 25, 50, 100 um), so apparent agreement over wide limit ranges is partly a property of the coarse grid. A continuous optimum was computed for CSDA only (`csda_fine_thickness_scan.csv`, log-log crossing); MULASSIS has four points and **no interpolation or continuous optimum was made for it**. The CSDA-side inversion (`perovskite_dose_vs_thickness.csv`: the CSDA thickness that reproduces the MULASSIS dose) is 0.905 um for 5 um, 19 um for 25 um, 42.7 um for 50 um, 94.2 um for 100 um (ratio 0.18, 0.76, 0.85, 0.94): the CSDA curve overstates the shielding of a given thickness in terms of perovskite dose, so a continuous CSDA optimum would be thinner than a MULASSIS-consistent one (an estimate of the CSDA bias, not a MULASSIS result).

Areal density of the coverglass rho t: 1.1 / 5.5 / 11 / 22 mg/cm2 (0.011 / 0.055 / 0.11 / 0.22 kg/m2) for 5 / 25 / 50 / 100 um; full-stack values in `tables/csda_transmitted_summary.csv`. No mass constraint exists, none applied.

