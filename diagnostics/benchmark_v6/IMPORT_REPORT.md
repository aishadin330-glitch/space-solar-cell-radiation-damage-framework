# 100 µm MULASSIS import into the benchmark

ILLUSTRATIVE and SYNTHETIC: the benchmark below still uses the synthetic GaAs NIEL and degradation files and the illustrative 263.17 W requirement. Nothing here is a cell-specific power result.

## What was imported (`mulassis/t100/`)
| file | content | source |
|---|---|---|
| `shielded_proton.csv` | planar proton fluence, **forward 0–90°**, boundary 4 (perovskite entrance), 100 bins, total **1.705815e9 cm⁻²** | planar run created 10:47:33 |
| `dose_by_layer.csv` | dose per layer in Gy (rad ÷ 100) for all 7 layers | **separate** dose run created 10:57:37 |

Both come from text pasted into the session (the native `.mlr/.mlo` were never saved). The planar run and the dose run are different MULASSIS runs; the writer refuses unless their reports agree on layers, materials, physics, source, histories and fluence, and records this in the headers.
The headers carry 1 000 000 histories, `MULASSIS tag ml-v01-26, geant4-10-01-patch-03, QBBC, 10 nm cuts` and a damage-weighted statistical uncertainty of **0.47 %** (per-bin errors folded with the benchmark's synthetic NIEL, bins independent) and 0.22 % on the fluence. `energy_MeV` is the exact bin centre and `diff_fluence_cm2_MeV` = Value ÷ bin width, so the 100 bins enter as delivered.

Commands (the second took 35 s):
```
python -m src.ddd_compare paper_stack.yaml --inputs-dir diagnostics/ddd_comparison_t100/inputs --write-import diagnostics/benchmark_v6/mulassis
python -m src.benchmark paper_stack.yaml --layer coverglass --thicknesses 5,25,50,100,200 --requirement-W 263.17 --illustrative \
    --convergence-csv diagnostics/benchmark_v5/paper_stack_run/benchmark_paper_stack_skeleton_20261203-000947/convergence.csv --out-dir diagnostics/benchmark_v6 --mulassis-dir diagnostics/benchmark_v6/mulassis
```
Checks: the importer accepted the files; the GUI validator (`gui_core.check_export`) accepts them at 100 µm and refuses them for a 50 µm row; the imported per-bin spectrum equals the MULASSIS block (max difference 2.6e-6).

## Importer change (`src/transport.py::read_import`)
The importer interpolated every file, which does not conserve per-bin fluence: this block's total would have fallen by 0.16 % (1.7032e9 instead of 1.7058e9). When `energy_MeV` equals the pipeline's geometric bin centres (relative 1e-9) the values are now taken as bin averages; any other grid is interpolated as before (the benchmark's re-binning variation still uses that path). Two new tests fail on the old importer and pass on the new one.

## Result at 100 µm (`benchmark_paper_stack_skeleton_20261203-190223/`)
| | built-in | MULASSIS |
|---|---|---|
| shielded fluence | 1.7359e9 cm⁻² | 1.7058e9 (ratio 0.983) |
| Dd, synthetic GaAs NIEL | 3.1853e9 MeV/g | 2.8290e9 MeV/g (built-in +12.6 %) |
| EOL power, synthetic | 283.93 W | 286.27 W (± 0.05 W re-binning, ± 0.09 W statistics) |
| margin over 263.17 W (illustrative) | +20.8 W | +23.1 W |

Dose by layer, MULASSIS ÷ built-in: coverglass 1.009, Au 0.967, graphene 0.986, **perovskite 1.055** (12.83 vs 12.15 Gy), MoS₂ 1.010, FTO 1.008, substrate glass 0.993.
The Dd gap here (+12.6 %) is larger than the +9.7 % with perovskite NIEL, probably because the synthetic NIEL weights the sub-100 keV tail more (not tested); see `diagnostics/ddd_comparison_t100/report.md`.

**Verdict: MULASSIS unresolved; agreement cannot be established.** Only 100 µm has a MULASSIS result; 5, 25, 50 and 200 µm are missing, so any of the thinner candidates could be the MULASSIS minimum. The built-in model selects 100 µm; MULASSIS passes at 100 µm but cannot say whether 50 µm would too.
