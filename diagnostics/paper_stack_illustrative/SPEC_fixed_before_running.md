# Illustrative benchmark specification (written before any outcome was examined)

**ILLUSTRATIVE. Not a project requirement. Placeholder NIEL and degradation; built-in transport only (no MULASSIS); the built-in stopping power is known to be too low below ~1 MeV (see the strict xfail test in tests/test_damage.py), so thin-glass results are unreliable.**

- Config: `paper_stack.yaml` (stack and densities from Kareem & Thaban 2025; AP9 ISS 365-day proton spectrum from the user's SPENVIS run).
- Requirement: the user's illustrative 84 W was defined against the demo's 100 W beginning-of-life power, i.e. 84% of BOL. Applied here as 84% of 313.3 W/m² = **263.17 W per m²** at end of the 1-year mission.
- Candidate coverglass thicknesses (um): **5, 25, 50, 100, 200** (includes the paper's 5 um and 100 um cases).
- Definition: minimum = thinnest candidate that passes; a thinner unresolved candidate makes the choice unresolved; "none passes" is allowed.
- Numerical uncertainty u: measured on THIS stack (bpd 20/40/80 x points-per-decade 6400/12800) as the half-span of EOL power, in `residual_paper_stack.csv`; the demo's 0.4 W is not reused.
- MULASSIS: no matched exports exist; the comparison between methods cannot be made.
