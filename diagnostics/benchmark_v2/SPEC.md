# Specification fixed BEFORE the uncertainty sweep was run

**ILLUSTRATIVE. Placeholder NIEL (GaAs, synthetic) and placeholder degradation curve; built-in (CSDA) transport only; no matched MULASSIS export exists. Nothing here is a finding about a real cell.**

- Config: `paper_stack.yaml` (ordered stack front to back: coverglass, Au, graphene, perovskite 0.6 um, MoS2, FTO, substrate glass; densities per Kareem & Thaban 2025); AP9 ISS 365-day proton integral spectrum from the user's SPENVIS run.
- Requirement (ILLUSTRATIVE, chosen by the user as "84 W" for a 100 W BOL example): 84% of BOL. BOL = 313.3 W per m2 (23.03% x 1360.4 W/m2, paper's AM0 simulation) -> **263.172 W per m2 at the end of the 1-year mission**.
- Candidates (um): **5, 25, 50, 100, 200**. Minimum = thinnest candidate that PASSES with every thinner candidate FAILING; any thinner unresolved candidate makes the selection unresolved; "none passes" is allowed.
- Numerical variation: bins/decade in {20, 30, 40, 80} x incident points/decade in {6400, 9000, 12800}; nominal = (20, 6400) (the paper_stack.yaml setting). Per candidate, u_numeric = the largest |P - P_nominal| over those 12 runs. The 9000 value and bpd 30 are deliberately non-commensurate with the others so the incident sample sets differ (CSDA is deterministic; this is the closest analogue of independent transport runs).
- Damage-specific estimate: relative half-spread of Dd over the three points/decade at fixed bpd, converted to watts through the degradation curve (reported beside, not combined with, u_numeric).
- MULASSIS statistical uncertainty: UNKNOWN (no export). Reported as unknown, never as zero.
- Low-energy tail treatments supported by the code: (a) EXCLUDED (default, user decision) ; (b) COUNTED with NIEL held at the table-edge value (`niel_at` clamp). Power-law extrapolation below the table is not supported and is not used.
- Low-energy stopping-power sensitivity (bounding scenarios, NOT calibrated corrections): coverglass areal density scaled by f in {0.93, 1.00, 1.28, 1.50}, motivated by the built-in/reference range ratios measured at 1.0, nominal, 0.5 and 0.4 MeV (0.932, 1, 1.285, 1.504) in `range_vs_reference.csv`.
- Status rule for every scenario: PASS if P - u_numeric >= requirement; FAIL if P + u_numeric < requirement; otherwise UNRESOLVED. A candidate's overall status is robust only if all scenarios agree; otherwise it is reported as scenario-dependent.
