# Limitations and open points

## 8. Remaining research limitations

1. **Provenance:** the 8 recovered files are original MULASSIS output text recovered from Markdown attachments (user-reported); they pass every configuration check but are **not independently authenticated native exports**. All 100 um data are pasted session text. The original zip containers of the 5 and 25 um dose exports are gone (members restored).
2. **Missing documentation:** planar macros for 5 and 50 um; screenshots for 5, 25, 100 um; the SPENVIS source file `spenvis_gps.g4mac` (per-bin source spectrum not recorded; only the total fluence and, for 50 um, 10 table rows are checked); the 5 um beam direction is inferred.
3. **100 um:** no native files; the only dose run has incompatible cuts (10 nm); it is excluded from the primary analysis.
4. **Cuts:** the effective production cut inside the layers is unknown for every run; dose sensitivity to 1 um vs 10 nm is untested.
5. **Boundary numbering** (boundary 4 = perovskite entrance) is the project convention, not recorded in any file; no boundary-5 analysis was done (out of scope).
6. **Statistics:** MULASSIS 'Error' assumed 1-sigma standard error; bins and runs assumed independent (seeds not recorded); systematic physics uncertainties (physics list, cross sections, material definitions e.g. FTO_Approx = SnO2) are not quantified.
7. **CSDA limits:** straight-ahead primaries, no secondaries or nuclear reactions, local deposition, normal incidence; Bethe fallback in perovskite, MoS2, FTO. Not modified here.
8. **DDD approximations** (section 4.4): forward planar spectrum, normal-incidence traversal, partial SR-NIEL, assumed thresholds; the angle-dependent magnitude is known only at 100 um (omnidirectional run, incompatible cuts).
9. **Planar fluence counts crossings**, not unique protons; planar and omnidirectional fluences were never mixed; absorbed dose and DDD are different quantities.
10. **Thickness selection:** no justified acceptance criterion; dose limits are hypothetical; only four discrete thicknesses; no MULASSIS continuous optimum; no mass constraint.
11. **Clock offset** between the file system and SPENVIS stamps (about 5 h) was inferred from the dose runs, not recorded.
12. **Concurrent edits:** another workspace edited the validation scripts between 23:02 and 23:08 on 3 Dec; the changes were audited and kept (section 10), except its `write_reports.py`, which was truncated and contained garbled characters and was replaced.

