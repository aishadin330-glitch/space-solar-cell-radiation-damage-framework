# Specification fixed BEFORE the v3 sweep was run (supersedes diagnostics/benchmark_v2/SPEC.md)

**ILLUSTRATIVE.** Placeholder (synthetic GaAs) NIEL and degradation; built-in transport only; no matched MULASSIS export. Nothing here is a finding about a real cell.

## What changed since v2, and why (not outcome-driven)
- NIST PSTAR for SiO2 was obtained (user approved submitting NIST's public form). It showed the built-in Bethe/sqrt(E) stopping is badly wrong at low energy (range 3.4x PSTAR at 0.1 MeV, +84% at 0.4 MeV, +18% at 1 MeV).
- SiO2 (coverglass and substrate glass) now uses the PSTAR total stopping power; other materials still use the Bethe fallback. Slab transport is now exact range inversion instead of a 400-step integration.
- The v2 stopping-scale scenarios (x0.93, 1.28, 1.50) were derived from a digitized curve in the paper that turned out to sit ~29% above PSTAR at every energy; they are retired. v2 results stay as a record of the earlier, defective model.

## Unchanged
Config `paper_stack.yaml`; requirement ILLUSTRATIVE = 84% of BOL (313.3 W/m2) = 263.172 W/m2 after the 1-year mission; candidates 5, 25, 50, 100, 200 um; grid bins/decade {20, 30, 40, 80} x incident points/decade {6400, 9000, 12800}, nominal (20, 6400); u_numeric = largest |P - P_nominal| per candidate; decision rule (PASS if P-u >= requirement, FAIL if P+u < requirement, else UNRESOLVED; minimum = thinnest PASS with every thinner candidate FAIL; any thinner UNRESOLVED makes the selection unresolved; "none passes" allowed); MULASSIS statistical uncertainty UNKNOWN.

## Scenarios (v3)
- Low-energy tail: EXCLUDED (default, user decision) versus COUNTED with NIEL held at the table-edge value (`niel_at` clamp).
- Glass stopping power: areal density x {0.95, 1.00, 1.05}. These are generic +-5% bounds ON AN ASSUMPTION (not a published PSTAR uncertainty); they stand in for stopping-power and glass-density uncertainty.
