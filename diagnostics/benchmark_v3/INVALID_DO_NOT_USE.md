# benchmark_v3 results are INVALID: do not quote them

1. **Au stopping bug.** The Bethe fallback returns negative stopping power for gold below ~0.36 MeV (ln argument < 1; S(0.25 MeV) = -33 MeV cm2/g). With exact range
   inversion this made every sub-MeV proton "stop" in the 80 nm gold layer directly upstream of the perovskite, deleting the damaging low-energy protons. The 5 um
   glass case (260 W, "close to passing") is the clearest artefact. `materials.stopping_power` now raises `StoppingModelError` for such materials.
2. **Specification not followed.** `SPEC.md` asked for glass stopping scales {0.95, 1.00, 1.05}; the `sed` edit that should have set them did not match, so the sweep
   used the retired {0.93, 1.00, 1.28, 1.50}.

The CSVs are kept only as a record of what was computed. `paper_stack.yaml` cannot be run again until a valid stopping power exists for gold (NIST PSTAR table).
benchmark_v2 used the earlier Bethe-only stopping model (SiO2 range up to 3.4x PSTAR at 0.1 MeV); its selections are likewise superseded for SiO2, though its Au error was small.
