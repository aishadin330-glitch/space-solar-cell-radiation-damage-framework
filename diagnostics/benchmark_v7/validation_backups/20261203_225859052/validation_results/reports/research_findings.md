# Research findings: is the CSDA model reliable enough to select a coverglass thickness?

**Short answer: not on the present evidence, and not for dose-based selection at thin shielding.** The validation could not be completed as requested because the planar fluence for 5 and 25 um does not exist, and for 50 and 100 um it exists only as pasted (non-native) text; what exists supports the findings below.

## Supported by files

1. **Integrated forward fluence: agreement within about 2 % where it can be tested.** CSDA exceeds MULASSIS by 2.06 % at 50 um and 1.72 % at 100 um (MULASSIS planar forward at boundary 4, provisional pasted text; statistical errors 0.18 % / 0.22 %, so the gap is systematic). Two thicknesses, non-native data: not a validation of 5 or 25 um. (`csda_mulassis_comparison.csv`)
2. **A 2 % integrated agreement hides larger regional errors.** 50 um: above 5 MeV the spectra agree within 1.1 % (|z| <= 1.6); between 0.1 and 5 MeV MULASSIS is lower by 1.2-5.0 % (up to 10 sigma, statistically significant); below 0.1 MeV it is lower by 44 % (31 sigma), a region that carries only 0.99 % of the CSDA fluence; the 100 um spectrum shows the same pattern (100 um: above 5 MeV the spectra agree within 0.8 % (|z| <= 0.9); between 0.1 and 5 MeV MULASSIS is lower by 2.1-4.2 % (up to 7 sigma, statistically significant); below 0.1 MeV it is lower by 42 % (17 sigma), a region that carries only 0.45 % of the CSDA fluence). (`spectral_comparison_metrics.csv`)
3. **Damage weighting amplifies it.** The DDD differs by -12.8 % at 50 um and -8.8 % at 100 um (MULASSIS lower) against -2.1 % / -1.7 % in fluence. (`ddd_summary.csv`)
4. **Perovskite-layer dose: CSDA under-predicts, increasingly so for thin glass** (delta = MULASSIS vs CSDA): +45.5 % at 5 um (provisional file), +16.4 % at 25 um (provisional), **+11.5 % at 50 um (validated)**, +5.5 % at 100 um (cut-flagged). All have statistical errors below 0.5 %, so the differences are systematic. CSDA needs only 18 % / 76 % / 85 % of the tested thickness to reproduce the MULASSIS perovskite dose at 5 / 25 / 50 um. (`perovskite_dose_vs_thickness.csv`)
5. **Layers with PSTAR stopping power agree better than the Bethe-fallback layers** (perovskite, MoS2, FTO) at 5 um (<= 8 % vs 27-46 %). Consistent with the known Bethe weakness; not proven as the cause. (`csda_mulassis_comparison.csv`)
6. **The MULASSIS dose decreases monotonically with thickness** (perovskite 100.08 -> 37.86 -> 24.59 -> 12.83 Gy at 5/25/50/100 um); each step is far beyond the statistical error, but the 100 um value comes from a run with a different cut setup.
7. **Production-cut set-up differs between the 100 um dose/omni runs and the 5/25/50 um runs** (region_01 10 nm vs 1 um). Planar fluence is bit-identical with and without `region_01`; dose sensitivity to the 1 um vs 10 nm setting is untested. (`configuration_validation.csv`)
8. **Your three 'preliminary MULASSIS' dose values are exact copies of the native files; your 50 um 'preliminary MULASSIS' forward fluence equals the pasted 50 um planar text (non-native); the 5 and 25 um fluences have no source file.** (`user_supplied_values_check.csv`)

## Not supported / unresolved

- CSDA-vs-MULASSIS planar fluence at 5 and 25 um: **no data** (planar `.mlo/.mlr` absent); at 50 and 100 um only provisional (pasted text, native 50 um files are empty).
- Whether boundary 4 is the perovskite entrance: convention, not recorded in any file.
- The minimum thickness: **unresolved**, no justified criterion; only hypothetical-limit sensitivity is given, and only dose (not DDD, not PCE retention) can be compared at more than one thickness.
- Whether the Bethe fallback, secondary radiation or the local-deposition assumption causes the dose deficit; the effective cuts in the layers; the source spectrum shape for the dose runs.
- Native 100 um files; a 100 um dose run with the same cuts as the others.

## Is CSDA reliable enough for thickness selection?

- **Fluence-based screening (how much of the proton fluence passes):** agrees to about 2 % at 50 and 100 um (provisional data); not tested at 5 and 25 um, where the cut-off energy is lower and the low-energy deficits found above carry more weight.
- **Dose-based selection in the perovskite layer:** not reliable for thin glass. At 50 um the CSDA dose is 10 % low (validated), at 5 um 31 % low relative to MULASSIS (45 % in MULASSIS/CSDA terms). A dose limit placed between the two methods' values selects different tested thicknesses (windows in section 8). The CSDA would pick a thinner glass than MULASSIS for the same limit.
- **Damage (DDD)-based selection:** MULASSIS DDD is 12.8 % / 8.8 % below CSDA at 50 / 100 um (CSDA 15 % / 10 % above MULASSIS); 5 and 25 um cannot be checked.
- Before CSDA is used to pick a thickness, the needed evidence is: native planar fluence files at 50 um (the saved ones are empty) and new planar runs at 5 and 25 um (non-empty `.mlo/.mlr`), a 100 um dose run with identical cuts, a boundary-5 run, and an acceptance criterion with justification. The CSDA model should not be tuned to MULASSIS to hide the difference.
