# 100 µm MULASSIS scoring surface: what the evidence shows

**Status: boundary 4 = perovskite entrance is NOT VERIFIED.** The comparison therefore stays labelled DIAGNOSTIC (`../ddd_comparison_t100/`). No native `spenvis_mlr.txt` / `spenvis_mlo.txt` exists on this computer (searched the project, Downloads, Desktop, Documents, `D:\Study\Thesis`, `E:\`); everything below comes from the text pasted into the session and parsed into `../ddd_comparison_t100/inputs/`.

| item | evidence | status |
|---|---|---|
| layer order | report geometry list, Layer-1 … Layer-7 = coverglass SiO₂ 100 µm, Au 80 nm, graphene 25 nm, ThMA₂MA₂Pb₃I₁₀ 600 nm, MoS₂ 30 nm, FTO_Approx 400 nm, SiO₂ 300 nm; materials and densities equal `paper_stack.yaml` | verified |
| beam direction | the report prints only the incident position (z = −50.8 µm, in front of Layer-1); boundary-1 forward fluence is identical in planar and omnidirectional scoring, so every incident particle has cos θ = 1; boundary-4 fluence is 20.0 % of boundary 1 (a 100 µm glass cut-off) | verified from data, not recorded |
| scoring direction | angle ranges 0–90°, 90–180°, 0–180° are scored; 0–90° carries the incident fluence at boundary 1, so it is the forward (into the cell) hemisphere; backward-going fluence at boundary 4 is 1.1e5 cm⁻² (planar) | verified from data, not recorded |
| boundary number | the `.mlo` blocks carry only `FLU_BDY = 4`; the physical interface is the case-package convention (boundary k+1 lies behind layer k, so 4 = graphene/perovskite) | **NOT VERIFIED** |
| is the recorded forward spectrum the one at the absorber entrance | depends on the previous row | **unresolved** |

**How much it matters.** If boundary 4 were one interface off, the built-in model's DDD at the perovskite changes by −0.36 % (boundary 2), +0.07 % (3) or +0.82 % (5) (`../ddd_comparison_t100/boundary_sensitivity.csv`); the added trap density changes by the same order. It cannot change a decision that depends on a ±10 % or larger gap, but it must be closed before the transport comparison is called verified.

**Why the data cannot settle it.** The graphene and gold layers are 25 and 80 nm: the spectra at boundaries 2–5 differ by tens of keV and the energy balance of boundary 1 to boundary 4 (coverglass dose 62 Gy ≈ 8.5e9 MeV/cm²) is blind to 1e-3 of that.

**What settles it (exact MULASSIS settings and exports).** Rerun the 100 µm case (same stack, source, QBBC, 10 nm cuts and regions, 1e6 histories, 100 bins 10 keV–1 GeV) and score proton **planar and omnidirectional fluence at boundaries 4 and 5** (angle ranges 0–180°, 0–90°, 90–180°). The perovskite (0.111 mg/cm²) lowers the energy of the protons that cross it: boundary 5 must be below boundary 4 by that energy loss (tens of keV at ≤1 MeV) and must lose the sub-≈60 keV protons that stop inside it; if the shift appears between 4 and 5 and not between 3 and 4, boundary 4 is the entrance. Save the native `.mlr` and `.mlo` of that run under distinct names, plus a screenshot of the SPENVIS geometry page that lists how boundaries are numbered. Full list: `../../benchmark_v6/MULASSIS_RUN_LIST.md`.
