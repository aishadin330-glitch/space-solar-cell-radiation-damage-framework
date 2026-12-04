# Power-response curve and requirement: what exists, what does not

**Outcome: neither a power-response curve for this cell nor a documented end-of-life requirement exists in the project or its literature folder.** The perovskite-specific power analysis therefore could not be completed; the transport and damage comparisons stand on their own, and the 263.17 W power result stays **illustrative and synthetic**.
Separate configuration: `paper_stack_perovskite_niel.yaml` (perovskite SR-NIEL tables, no degradation file and no `array` section on purpose, so `python -m src.benchmark` refuses it).

## Why the synthetic curve cannot be reused with perovskite NIEL
`data/demo/degradation_SYNTHETIC.csv` is a GaAs-scale placeholder (1 − C·ln(1 + Dd/Dx), Dd 1e7–1e13 MeV/g). Fed with the built-in perovskite DDD (SRIM thresholds, Coulomb + available hadronic term) it returns:

| glass | built-in DDD, perovskite | synthetic Pmax factor | power at BOL 313.3 W |
|---|---|---|---|
| 5 µm | 3.86e8 MeV/g | 0.9854 | 308.7 W |
| 25 µm | 1.12e8 | 0.9957 | 311.9 W |
| 50 µm | 6.85e7 | 0.9973 | 312.5 W |
| 100 µm | 3.06e7 | 0.9988 | 312.9 W |
| 200 µm | 1.48e7 | 0.9994 | 313.1 W |

Every thickness would "pass" the 263.17 W requirement by 45 W or more. That says only that the placeholder is not a perovskite curve.

## Candidate curves found (literature folder, `REVIEW.md`, `data_points.csv`)
| source | cell architecture | irradiation | dose range | method | applicable to this cell? |
|---|---|---|---|---|---|
| Kareem & Thaban 2025 (L23, the cell's own paper) | FTO/MoS₂ 30 nm/(ThMA)₂(MA)₂Pb₃I₁₀ 600 nm/graphene 25 nm/Au 80 nm, AM0 | **simulated** ISS year, AP8/SAPPHIRE spectrum (not this project's AP9) | bare cell and 5 µm glass only; GEO cases | SCAPS-1D after adding defect density N_T = Φ × vacancies/ion ÷ t (their Eq. 6) | **No curve.** Three simulated outcomes: bare ≈ −25 % PCE per ISS year; 5 µm glass 23.7 % vs 23.03 % BOL (a rise attributed to self-healing); 100 µm glass appears only for the NIEL/DDD, no PCE; SI Table S5 not available. Different spectrum; nothing measured |
| Kirmani 2024 (L01) | NIP and PIN triple-cation 3D cells | **measured**, 0.06 / 0.35 / 1.0 MeV protons | 1e13–3.8e14 cm⁻² | PCE before/after, with uncertainties | Not this architecture. Its own result: equal NIEL at different energies gives remaining factors 0.66–0.74 (NIP) and 0.27–0.72 (PIN), so a single NIEL-dose curve is **not supported** |
| Xue 2023 (L16), Li 2022 (L13), Lang 2016/2020/2021 (L09–L11), Miyazawa 2018 (L12), Afshari 2023 (L04), Parkhomenko 2024 (L05) | 3D MAPbI₃, FA/Cs and tandem cells | measured, 0.05–3 MeV or 68 MeV protons; some electrons | 1e11–2.2e15 cm⁻² | measured PCE factors, single-energy beams | No: none is a 2D Ruddlesden–Popper cell; several irradiate from the Au side, not through a coverglass |
| Surendra et al. (L24), Rasmetyeva 2024 (L25) | generic halide perovskites | simulated | free parameters | defect-introduction rate k, no measured k | No |

`REVIEW.md` gap list: no measured proton or electron irradiation of a 2D Ruddlesden–Popper cell in any source read; no measured defect-introduction rate; 17 papers not read in full.

## Requirement
- **Source: none documented.** 263.17 W is 84 % of 313.3 W, entered by you as *illustrative*; the project's own README requires `--illustrative` for such a value.
- **Area basis:** BOL 313.3 is "W per 1 m² of cell" (the paper's SCAPS AM0 simulation, 23.03 % × 1360.4 W/m², 27 °C; not a measurement). The saved benchmark labels its unit "W" and the GUI states that whether this is total power or W/m² is not recorded.
- **Mission duration:** 1 year (SPENVIS ISS_AP9AE9, 365 d, AP9 mean). No end-of-life duration of an actual mission is documented.

## What would complete the power analysis
1. A Pmax-remaining-factor curve for **this** cell as `Dd_MeV_g, Isc, Voc, Pmax` (format of `src/degrade.py`) with a source note, stating whether it is measured, simulated (and with which spectrum) or declared. Given Kirmani 2024 it should say whether it holds across proton energies; if not, the benchmark needs an energy-dependent response, which the pipeline does not have.
2. A documented end-of-life requirement with unit (W or W/m²), area and duration, fixed before looking at results.
Then set `damage.degradation_file` and `array.bol_power_W` in a copy of `paper_stack_perovskite_niel.yaml` and rerun `python -m src.benchmark` with `--mulassis-dir` (without `--illustrative`).
