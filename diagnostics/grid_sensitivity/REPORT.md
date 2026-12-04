# Why Dd changes when the energy grid is refined

**Status: every number here comes from the SYNTHETIC demo case (`mission.yaml`: placeholder spectrum, placeholder NIEL ∝ E^-0.8, placeholder degradation curve). The diagnosis concerns the software, not the physics of any real mission.**
No project source file was edited. Scripts and outputs live only in `diagnostics/grid_sensitivity/`:
`analyze_saved.py`, `run_diagnostics.py`, `cumulative_dd.png`, `convergence.png`, `interval_dd_by_10bpd_interval.csv`, `diagnostic_runs.csv`.

## 1. Reproduction from saved files (observed)

| bins/decade | per-bin Dd summed (MeV/g) | `damage.csv` | `compare.csv` | EOL power (W) | TID active (Gy) |
|---|---|---|---|---|---|
| 10 | 5.926831e9 | same | same | 85.08 | 21.650 |
| 20 | 5.621598e9 | same | same | 85.68 | 21.159 |
| 40 | 7.150545e9 | same | same | 82.95 | 21.162 |

Per-bin sums equal each run's reported total to every printed digit, and recomputing `phi_shielded × dE × NIEL` from the saved columns gives the same values. Ratios: 20/10 = 0.948, 40/20 = 1.272. TID changes by 0.01% between 20 and 40; EOL power by 2.7 W (3.2%).

## 2. Where the 20 → 40 difference lives (observed)

Cumulative Dd versus proton energy **at the active-layer entrance**: `cumulative_dd.png`. The 10-bpd bin edges are bin edges of all three grids, so the comparison below is at common boundaries.

| Entrance energy (MeV) | Dd 10 bpd | Dd 20 bpd | Dd 40 bpd | 40 − 20 | share of total 40 − 20 |
|---|---|---|---|---|---|
| 0.01 – 0.1 | 1.551e9 | 1.408e9 | 2.879e9 | +1.470e9 | **96%** |
| 0.1 – 0.4 | 0.822e9 | 0.633e9 | 0.743e9 | +0.110e9 | 7% |
| 0.4 – 3.5 | 2.194e9 | 2.095e9 | 2.035e9 | −0.059e9 | −4% |
| 3.5 – 1000 | 1.081e9 | 1.075e9 | 1.076e9 | +0.001e9 | 0% |

Total 40 − 20 = +1.529e9 MeV/g. Below 0.4 MeV the shielded spectrum is sparse: 3 of 16 bins non-empty at 10 bpd, 5/32 at 20, 12/64 at 40, and *which* bins are filled changes from grid to grid (see the plot's staircase). Above 3.5 MeV all three grids agree to 0.1%.

## 3. Code trace (observations vs. explanations)

Observations from `src/transport.py`, `src/run_pipeline.py`, `src/niel.py`:

- `csda()` splits every input bin into `sub=20` log sub-bins, propagates each sub-bin centre through the layers with the CSDA slab model, then **histograms the entrance energies onto the same grid edges** (`np.histogram(Ein[alive], bins=edges, ...)`). The number of incident energy points is therefore `20 × bins` and grows with the grid; it is not an independent setting.
- There is no energy straggling: exit energy is a deterministic function of incident energy.
- `np.histogram` **silently discards** any particle whose entrance energy is below `edges[0] = 0.01 MeV` (or above the top edge). The pipeline's only fluence check (`dev <= 0.15`, compares total shielded fluence with incident fluence above the cut-off) cannot see a 0.7% loss.
- NIEL is evaluated once per bin at the **geometric bin centre** (`niel_at(spec_in.energy_MeV, tab)`), and Dd per bin is `N_bin × NIEL(centre)`.
- Incident protons stopped upstream never reach the active layer. Of 9.996e11 cm⁻² incident, 2.68e9 survive (0.27%); those survivors are the slowed-down tail of protons within a few percent of the 3.5 MeV cut-off.

Explanations that the diagnostics below support (not just assert):

1. Near the cut-off the exit energy changes very fast with incident energy, so a few incident sub-bins decide the whole low-energy part of the shielded spectrum. With 20 sub-bins per bin that part is under-sampled, and refining the grid changes which handful of sub-bins land in which bins.
2. The low-energy tail has little fluence but a lot of Dd because the placeholder NIEL rises as E^-0.8: below 0.1 MeV it holds ~1.2% of the surviving fluence and 25–40% of Dd.

## 4. Experiments (executed; saved in `diagnostic_runs.csv`, plot `convergence.png`)

The diagnostic script reuses the project modules read-only and replicates `csda()` with an adjustable sub-bin count. **Check:** with `sub=20` it reproduces `compare.csv` at 10, 20 and 40 bpd exactly.

| Experiment | bpd | sub-bins per bin | incident pts/decade | Dd binned (MeV/g) | EOL (W) | TID active (Gy) |
|---|---|---|---|---|---|---|
| A: grid fixed, vary sub | 20 | 5 | 100 | 5.097e9 | 86.54 | 21.163 |
| | 20 | 10 | 200 | 5.550e9 | 85.80 | 21.159 |
| | 20 | 20 (pipeline) | 400 | 5.622e9 | 85.68 | 21.159 |
| | 20 | 40 | 800 | 7.110e9 | 83.01 | 21.158 |
| | 20 | 80 | 1600 | 6.284e9 | 84.42 | 21.159 |
| | 20 | 160 | 3200 | 6.287e9 | 84.41 | 21.159 |
| | 20 | 320 | 6400 | 6.321e9 | 84.35 | 21.159 |
| B1: sub fixed at 20 (current behaviour) | 10 | 20 | 200 | 5.927e9 | 85.08 | 21.650 |
| | 20 | 20 | 400 | 5.622e9 | 85.68 | 21.159 |
| | 40 | 20 | 800 | 7.151e9 | 82.95 | 21.162 |
| | 80 | 20 | 1600 | 6.442e9 | 84.13 | 21.148 |
| | 160 | 20 | 3200 | 6.456e9 | 84.11 | 21.146 |
| B2: incident sampling fixed at 6400/decade | 10 | 640 | 6400 | 6.627e9 | 83.81 | 21.648 |
| | 20 | 320 | 6400 | 6.321e9 | 84.35 | 21.159 |
| | 40 | 160 | 6400 | 6.401e9 | 84.21 | 21.162 |
| | 80 | 80 | 6400 | 6.440e9 | 84.14 | 21.148 |

Findings:

- **Observed:** at a fixed grid, Dd is not monotone in `sub` (5.1 → 5.6 → 5.6 → 7.1 → 6.3 → 6.3 → 6.3 e9). The `sub=20` value is ~11% below, and `sub=40` ~13% above, the converged ~6.3e9.
- **Observed:** with incident sampling held fixed (B2), Dd differs by at most ±3% between 20 and 80 bpd and EOL varies by 0.2 W. So the sensitivity seen in the saved sweep is mainly transport sampling that happens to scale with the grid, not grid resolution as such. B1 shows the same thing: it settles from 80 bpd up (6.44 → 6.46e9).
- **Observed:** TID active-layer changes by < 0.1% in the sampling tests and in the 20–160 bpd grid tests (it is computed from every sub-bin without exit-energy binning); only the 10-bpd run moves it by 2% (21.65 vs 21.16).
- **Observed, separate problem:** at converged sampling the *unbinned* Dd (NIEL at each particle's own entrance energy) is ~9.3e9, i.e. the binned ~6.3e9 is ~32% below it (the unbinned value is 48% higher). Splitting it at the grid minimum: particles with entrance energy < 0.01 MeV are 0.7% of surviving fluence (1.9e7 of 2.68e9 cm⁻²) but contribute 3.03e9 MeV/g, **32%** of unbinned Dd, and the binned value (6.32e9) matches the part above 0.01 MeV (6.31e9). The pipeline discards that part with no warning. The lowest surviving entrance energy is 2.6e-5 MeV; there the NIEL lookup is clamped to the table's 0.01 MeV value (152 MeV cm²/g), so the 32% is itself a synthetic-table artefact.

**Not concluded.** The converged value is not "the right answer": it depends on (a) the sub-0.01 MeV tail, which the grid drops and the placeholder NIEL clamps; (b) the CSDA model having no straggling, which makes the near-cut-off tail unrealistically sharp (MULASSIS would smear it); (c) the NIEL being a placeholder. The finest grid was not treated as a reference.

## 5. What the existing test catches and misses

`tests/test_pipeline.py::test_grid_resolution_sensitivity` runs 10 and 20 bpd and asserts the Dd values agree within 10%. It passes (5.93 vs 5.62e9, 5.3% apart). It misses:

- the 20 → 40 jump (27%), because 40 bpd is not tested;
- the cause, because grid and sampling change together, so it cannot tell grid effects from sampling effects;
- Dd lost outside the grid (no assertion on dropped fluence or dropped Dd);
- end-of-life power (nothing is asserted on it);
- its 10% tolerance is not tied to anything: 10% Dd is about 1 W of EOL here, and the observed noise (~±12% in Dd, ~±1.5 W in EOL) sits at that edge.

## 6. Smallest justified change (recommendation only)

1. **Decouple transport sampling from the grid:** in `csda()`, set the sub-bin count from a fixed incident-points-per-decade value (e.g. `sub = ceil(6400 / bins_per_decade)`), exposed in the config.
2. **Stop dropping particles silently:** have `csda()` return the fluence and the (unbinned) Dd of particles that fall outside the grid and warn when fluence loss > 0.1% or Dd loss > 1%.
3. **Replace the test** with two checks:
   - *sampling convergence*: doubling incident points per decade changes Dd by ≤ 2% and EOL by ≤ 0.2 W;
   - *grid convergence at fixed sampling*: Dd at 10, 20, 40 bpd lies within 5% of the 80-bpd value and EOL within 0.5 W (0.5% of beginning-of-life power); plus fluence lost outside the grid < 0.1% and Dd lost < 1%.

Acceptance numbers are fitted to this synthetic case (B2: ±3% Dd, 0.5 W EOL spread). Re-derive them on the real baseline, tied to the cell-to-cell scatter of the measured degradation data. With the current NIEL clamp, criterion "Dd lost < 1%" fails (32%), which is the correct outcome until the low-energy NIEL/grid-minimum decision is made.

Also note: the earlier README sentence ("protons that stop inside [the active layer] … makes it grid-sensitive") is not what these runs show; the dominant mechanism is the transport sampling of the near-cut-off tail plus the dropped sub-grid tail. The README should be corrected (not edited here).

## 7. Plain-language summary for the supervisor

When the energy grid was refined from 20 to 40 bins per decade, the predicted displacement damage rose 27% and the end-of-life power fell by about 2.7 W (of 100 W). This is a synthetic test case, so the values mean nothing physically; the question was whether the software can be trusted to give stable answers.

It cannot yet. Almost all of the change comes from a tiny group of protons: those that just barely get through the cover glass and arrive with very little energy. They are about 1% of the protons that reach the cell but carry a quarter to a half of the damage in the test (because the placeholder damage factor is large at low energy). The code follows too few energy points through the glass to describe this group well, and the number of points depends on the grid, so changing the grid changes the answer in an erratic way. When the number of points is held fixed and large, the result is steady to about ±3% in damage and ±0.2 W in power across 20–80 bins per decade.

A second problem is hidden: protons arriving below the lowest grid energy (0.01 MeV) are silently discarded. In this test they would add about 48% to the damage in the stable calculation (3.0e9 on top of 6.3e9), though that depends on the placeholder damage table, which is clamped at its edge. Whether they matter in reality is open, and needs the real damage table and a transport model that includes energy spreading.

The ionizing dose is essentially unaffected (changes under 0.1% for 20 bins per decade and finer).
