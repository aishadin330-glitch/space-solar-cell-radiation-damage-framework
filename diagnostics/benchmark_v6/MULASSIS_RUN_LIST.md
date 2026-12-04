# MULASSIS runs only you can do (SPENVIS needs your login: the browser pane returns HTTP 401, so none of these could be run from here)

Status 2026-12-03: **no native `.mlr/.mlo` exists for any thickness** (searched the project, Downloads, Desktop, Documents, `D:\Study\Thesis` and `E:\`); only PDF printouts of an old export from 24 Nov remain.
Prepared inputs (reference only, not results): `mulassis_case_t5`, `_t25`, `_t50`, `_t200` here and `benchmark_v5/mulassis_case_t100`.

The rule (`src/decision.py`): the minimum is the thinnest candidate that **passes**, and only if **every thinner candidate fails**. 5, 25 and 50 µm are required to support 100 µm; 200 µm is optional while 100 µm passes.
All power values still use the synthetic GaAs inputs and the illustrative 263.17 W until real ones exist (`diagnostics/benchmark_v7/POWER_MODEL_EVIDENCE.md`).

## Order and expected built-in values (to sanity-check your output; the 100 µm MULASSIS/built-in fluence ratio was 0.983)
| order | glass | run_id | built-in fluence at boundary 4 | cut-off | built-in margin vs 263.17 W |
|---|---|---|---|---|---|
| 1 | **50 µm** | MULASSIS-ISS-T050-001 | 2.5535e9 cm⁻² | 2.09 MeV | **−2.35 W** (u 0.40 W) |
| 2 | 25 µm | MULASSIS-ISS-T025-001 | 3.3902e9 | 1.35 MeV | −21.1 W |
| 3 | 5 µm | MULASSIS-ISS-T005-001 | 5.9361e9 | 0.45 MeV | −80.8 W |
| 4 | 100 µm (verification) | MULASSIS-ISS-T100-001 | 1.7359e9 (MULASSIS 1.7058e9) | 3.18 MeV | +20.8 W |
| opt. | 200 µm | MULASSIS-ISS-T200-001 | 1.1717e9 | 4.79 MeV | +34.0 W |

## What to produce for each thickness (copy the 100 µm project; change only Layer-1 thickness)
Keep identical to the 10:47:33 planar run: 7-layer stack, ISS AP9 source (incident fluence 8.5289e9 cm⁻², normal incidence), QBBC, default cuts 10 nm with the same 10 regions, **1 000 000 histories**, 100 energy bins 10 keV–1 GeV.
1. **Planar fluence run**: proton, boundaries **1 and 4**, angle ranges 0–180°, 0–90°, 90–180°.
2. **Dose run**: dose per layer (rad), all 7 layers.
3. Before starting the next run, **save the native `spenvis_mlr.txt` and `spenvis_mlo.txt` of that run under distinct names** (SPENVIS may overwrite them):
   `t050_planar_mlr.txt`, `t050_planar_mlo.txt`, `t050_dose_mlr.txt`, `t050_dose_mlo.txt` (same pattern `t025_…`, `t005_…`, `t200_…`). Put them in `diagnostics/benchmark_v7/native_exports/t050/` etc.
4. For each run save (screenshot or text) the **SPENVIS input pages**: source definition (spectrum file or table entered, interpolation option, angular distribution), geometry (layer list and how boundaries are numbered), physics list and cuts, number of histories, and the project/run identifier. Note the run's `File Created` stamp.
5. Check the report before moving on: Layer-1 thickness, incident fluence 8.5289e9, 1e6 histories, incident z just in front of the glass, boundary-1 forward total ≈ 8.5289e9, boundary-4 total near the table (a ratio far from ~0.98, say outside 0.9–1.1, is more likely a setup error; heuristic from one thickness).

## 100 µm only: close the verification gaps (do this together with step 4's pages)
Save native files, again under distinct names, for: the **planar run** and **dose run** above, an **omnidirectional run** (boundaries 1 and 4, same angle ranges), and a run that also scores **boundary 5** (planar and omnidirectional). With boundary 5 the perovskite energy loss between boundaries 4 and 5 identifies the interface; without it boundary 4 stays "by convention".
Also save the spectrum file or table that was typed into the MULASSIS source (energy and fluence columns) so the incident bins can be compared exactly.

## After you send the files
```
cat t050_planar_mlr.txt t050_planar_mlo.txt t050_dose_mlr.txt t050_dose_mlo.txt > t050_all.txt
python -m src.ddd_compare --parse-mulassis-text t050_all.txt --inputs-dir diagnostics/benchmark_v7/inputs_t50
python -m src.ddd_compare paper_stack.yaml --inputs-dir diagnostics/benchmark_v7/inputs_t50 --thickness-um 50 --planar-time <hh:mm:ss> --dose-time <hh:mm:ss> --write-import diagnostics/benchmark_v6/mulassis
python -m src.benchmark paper_stack.yaml --layer coverglass --thicknesses 5,25,50,100,200 --requirement-W 263.17 --illustrative --convergence-csv <saved sweep> --out-dir diagnostics/benchmark_v7 --mulassis-dir diagnostics/benchmark_v6/mulassis
python -m src.ddd_compare paper_stack.yaml --inputs-dir diagnostics/ddd_comparison_t100/inputs --thickness-table <new benchmark folder> --out-dir diagnostics/benchmark_v7
```
Use a separate `--inputs-dir` per thickness (the parser overwrites its inputs). The parser was written against the pasted text; native files are expected to have the same layout, untested.
Observation, not a prediction: at 100 µm MULASSIS exceeded the built-in power by +2.34 W and the built-in 50 µm shortfall is −2.35 W; do not assume the 100 µm offset carries over.
