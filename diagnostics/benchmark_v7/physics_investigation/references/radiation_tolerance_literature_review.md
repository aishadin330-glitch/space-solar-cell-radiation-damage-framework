# Is there a justified fluence / dose / DDD to defect-density to PCE relationship for (ThMA)2(MA)2Pb3I10?

Scope: read-only literature check (local `literature/`, `POWER_MODEL_EVIDENCE.md`, `diagnostics/scaps_v1/REPORT.md`, plus web). Machine-readable rows: `tolerance_evidence_table.csv` (36 rows; every row labelled EXPERIMENT or SIMULATION, with a verification level). Date of search: 2026-12-04.

## 1. Verdict

**No scientifically justified, material-specific criterion exists.** Nothing found links proton fluence, absorbed dose (TID) or displacement damage dose (DDD/NIEL) to defect density and to PCE/Pmax retention for the 2D Ruddlesden-Popper cell (ThMA)2(MA)2Pb3I10, and no transferable relationship exists for the related halide perovskites either. A threshold (for example "Pmax >= 0.84 at DDD = X") would have to be declared, not derived. Silicon/GaAs damage coefficients must not be transferred (see end of section 5).

| Question | Answer |
|---|---|
| (a) Any measured relationship for (ThMA)2(MA)2Pb3I10? | **No.** The only study of this stack (Kareem & Thaban, L23) is a SCAPS/SRIM/MULASSIS/SR-NIEL simulation. No irradiation measurement of this absorber was found anywhere (web or local). |
| (b) Related perovskites: where was no degradation measured? | Experimental survivability statements only, all for 3D cells, single-energy beams (section 3). They are not tolerance limits for this cell. |
| (c) Numerical-only relations? | Linear defect-introduction models, N_T = N0 + k*fluence (free k), or N_T = fluence x vacancies/ion / thickness (L23 Eq. 6), fed into SCAPS (section 4). No measured k, no measured recovery fraction. |

## 2. What the local material says (experiment vs numerical)

Dose metrics: of the 11 full-text papers in `literature/`, none reports a PCE-vs-DDD curve for a perovskite and none reports PCE vs absorbed dose (Gy/krad) for protons. Experiments are reported as fluence at fixed energy; Kirmani 2024 uses SRIM NIEL only to design equal-NIEL doses (the term "displacement damage dose" does not occur in its text; checked on the PMC page). Kareem & Thaban is the only source that reports NIEL/DDD for the thesis cell, from SR-NIEL curves (figure only) and MULASSIS, in a simulation.

| Source (file) | Experiment or simulation | Energy / fluence | Defect density | PCE retention |
|---|---|---|---|---|
| Kareem & Thaban 2025/26 (L23; PDF not in repo, via `data_points.csv` and `data/paper/kareem_thaban_2025_inputs.md`) | **SIMULATION** (SCAPS-1D; SRIM; SPENVIS AP-8/SAPPHIRE; MULASSIS 100 um glass for NIEL/DDD) | ISS annual fluence; 5 um glass stops <0.4 MeV | N_T = fluence x vacancies/ion / t (Eq. 6); ~5.4 vacancies/ion behind 5 um glass (SRIM, Ed = 25 eV Pb/I/Cs, 28 C/N/O, 10 H) | Bare cell about -25 % per ISS year; 5 um glass 23.03 % to 23.7 % (rise credited to "self-healing", a model outcome). SI Table S5 not available. |
| Kirmani 2024 (L01) | **EXPERIMENT**, 3D triple-cation NIP/PIN | 0.06, 0.35, 1.0 MeV; 1e13 to 3.8e14 cm-2 | Thermal admittance spectroscopy: band II roughly doubled after 0.06 MeV, recovered after dual dose (printed exponents inconsistent) | NIP 0.74/0.67/0.66; PIN 0.72 and 0.27 (1.0 MeV, 3.8e14); equal NIEL gives different results |
| Xue 2023 (L16) | **EXPERIMENT**, MAPbI3 n-i-p | 0.1 MeV 1e14 vs 2 MeV 2.2e15 (equal SRIM displacement damage) | none | ~0.15 vs ~0 |
| Li 2022 (L13), Miyazawa 2018 (L12), Lang 2016/20/21 (L11, L09, L10), Parkhomenko 2024 (L05), Afshari 2023 (L04) | **EXPERIMENT**, 3D / tandems | 0.05 to 68 MeV; 1e11 to 4e14 cm-2 | none measured | see CSV rows 10-18 |
| Rasmetyeva 2024 (L25) | **SIMULATION** (SRIM + SCAPS) | 0.15, 3, 18 MeV | SCAPS shows device effect only at very high defect density (about 1e15 cm-3 mid-gap quoted) | "no noticeable drop" at several orbit-years of dose (authors' statement) |
| Surendra et al. (L24) | **SIMULATION** | assumed 1 MeV | N = N_i + k*fluence, k free (1e-3, 10, 1e3 cm-1) | authors state no experimental k exists for perovskites |
| Martinez Duque 2025 (L27) | **SIMULATION** (AIMD) | n/a | Ed for I/Pb/N/C/Cs lower than the SRIM default 25-28 eV (I 9-17, Pb 7-10) | n/a |
| Project SCAPS study (`scaps_v1/REPORT.md`) | **SIMULATION** (project-generated) | AP9 ISS 1 yr | added N_T 1.2e13 (5 um) to 4.5e11 cm-3 (200 um) at yield multiplier m = 1 | Pmax falls to 0.84 at added N_T between 4.5e12 and 1.2e15 cm-3 depending on trap cross-section/baseline; break-even multiplier m* from 0.37 to 2620 |

`POWER_MODEL_EVIDENCE.md` already records the same conclusion: no power-response curve for this cell exists; the synthetic GaAs-scale curve is a placeholder; 263.17 W (84 %) is an illustrative requirement with no documented source.

## 3. Experimental survivability statements for related perovskites (NOT limits for this cell)

Every row: single-energy, normally incident beam, 3D (or tandem) absorber, ex situ unless stated; cell-to-cell scatter often as large as the effect.

- **No clear change at low fluence:** 0.1 MeV, up to 1e13 cm-2, MAPbI3 (Xue 2023, text, error bars in figure); 3 MeV, 1e11 to 1e13, FA/Cs cell, 0.94 / 0.90 / 1.06 of initial PCE, one cell per point (Li 2022, Table 1); 7 MeV, 1e11, all cells >90 % (Tang 2023, full text); 68 MeV up to 1e12, negligible (Lang 2016); 0.05 MeV up to 1e14, "high stability" (Miyazawa 2018, figures).
- **Clear loss at 1e13 to 1e14 for sub-MeV protons:** 0.06 MeV 1e13 gives 0.72 to 0.74 (Kirmani); 0.14 MeV pulsed 6e12 gives 0.53, partly transport-confounded (Parkhomenko); 0.1 MeV 1e14 gives ~0.15 (Xue); 7 MeV 1e13 gives about 0.6 for the best HTM, worse for LiTFSI/spiro cells (Tang).
- **Severe/irreversible:** 1.0 MeV 3.8e14 to 4e14 (0.27 PIN, irreversible in Afshari); 2 MeV 2.2e15 (film decomposes to PbI2, Xue). A 100 keV threshold between 1e13 and 1e14 and a 2 MeV threshold 1e14 to 2.2e15 are abstract-level only (L15).
- **Search-summary only (UNVERIFIED):** Byun 2026 (Adv. Energy Mater. e71207): retention 0.89 / 0.19 / 0.11 at 1e14 for 20 / 50 / 190 keV and a "critical" ~1e15; full text not obtainable (Wiley 403). Abstract (verified via OpenAlex): non-ionising energy loss dominates non-recoverable degradation and Pb0 decreases with proton dose.
- **Healing/annealing (experiment):** room-temperature recovery after beam off (Lang 2016); 2-month recovery at 0.075 and 0.3 MeV, none at 1.0 MeV 4e14 (Afshari); ionisation-driven healing at modest 1.0 MeV dose (Kirmani PIN 0.72 to 0.85); 5 h at 60 C raised a single-dose device to ~0.85, 90 C degraded it (Kirmani, text, via page summary); thermal-vacuum anneal recovers TPFB-doped cells but not LiTFSI/spiro cells, with fluorine diffusion from LiTFSI (Tang 2023); in situ 350 keV healing (Sharma 2026, abstract). Healing depends on architecture, so a fixed "surviving fraction" is not available.
- **Electrons vs protons:** FA/Cs cell 1 MeV electrons 1e14 / 1e15 / 1e16 gives 0.51 / 0.47 / 0.21 (Li), while P3HT/MAPbI3 retained Pmax 0.92 at 1e16 (Miyazawa): outcomes differ by architecture.
- **Measured defect density vs fluence:** the only measurements found are Kirmani (TAS, factor ~2 in band II after 0.06 MeV, with an internal exponent inconsistency) and Tang 2023 (TAS/DLTS; the garbled SI Table S5 suggests PTAA(TPFB) defect density at EV+0.31 eV rising from ~1e13 to ~1e15 cm-3 over 1e11 to 1e13 p/cm2, column assignment UNVERIFIED). Both are architecture-specific 3D cells; neither gives a fluence-to-trap coefficient transferable to another stack.
- **Total ionising dose (gamma/X-ray; search-summary level, UNVERIFIED unless stated):** Yang 2019, 96.8 % kept after 2.3 Mrad with light over 1535 h; Solar RRL 2026 (ultrathin), 0.91 at 89 krad(Si) and 0.99 at 890 krad(Si); a Pb-Sn cell lost 31 % at 0.75 kGy and 67 % at 10 kGy (secondary). Wide spread, mostly 3D, mixed dose units. For a 2D RP material, the only dose-based measurement found is PEA2PbBr4 single crystals (Ciavatti, arXiv:2309.13355, full text read): 200 Gy X-ray left trap levels T1 (0.32 eV) and T2 (0.40 eV) stable, relative trap concentration reduced; it is a photoconductor, a bromide, and has no PCE.

## 4. Closest 2D / quasi-2D experiments

| Study | Material | Result obtained | Level |
|---|---|---|---|
| Angmo 2024, ACS Appl. Energy Mater. 7:1777 | RP precursor BA2MA3Pb4I13 (n=4) and mixed-cation flexible cells | tolerance "comparable or superior" to glass cells under 14 MeV protons and >1 MeV electrons; no numbers obtained | abstract only |
| Liao 2024, ACS Energy Lett. 9:5310 | quasi-2D (GA)(MA)5Pb5I16 (n=5), single junction and Si tandem | "first proton test ... excellent tolerance"; energy, fluence and retention not obtained | abstract only |
| Nano Lett. (CsPbI3 + OAI/PEAI surface layers) | quasi-2D surface layer on CsPbI3 | 0.05 MeV 2e14: OAI ~19 % loss (search summary) | UNVERIFIED |

None uses a thiophene spacer, the n=3 ThMA/MA phase, or MoS2/graphene contacts. They can only be mined for numbers after the full texts are obtained; they cannot supply a relation by themselves because they are single-point tests.

## 5. Why a relation cannot be assembled from the 3D literature

1. **Equal damage metric, unequal result.** Kirmani: equal NIEL gives 0.66 to 0.74 (NIP) and, in dual-dose PIN cells, results that rise and then fall with IEL; Xue: equal SRIM displacement damage gives PCE ~0.15 vs ~0; Afshari: equal SRIM vacancy counts give recovery vs irreversible damage. A single PCE(DDD) curve of the Summers/Walters type is therefore contradicted by the available perovskite data, not merely unvalidated.
2. **Architecture-dependent loss channel.** Losses often come from transport layers (spiro/LiTFSI, FF and shunt/series resistance in Tang; spiro in Xue; Rasmetyeva's argument) or from substrate colour centres, not from absorber defect density. The target cell has MoS2 and graphene contacts, for which no proton-to-PV data exist (only PL quenching in monolayer MoS2, L43).
3. **Recovery is not constant.** Self-healing by anneal, ionisation or time changes the effective defect yield by up to an order of magnitude between conditions, so the "surviving fraction" in the project's yield multiplier m cannot be fixed from the literature.
4. **Displacement energies uncertain.** AIMD Ed for 3D lead iodides are about 2 to 3 times lower than the SRIM 25 eV set used by L01 and L23; no calculation exists for the layered ThMA phase.
5. **Geometry.** Many experiments irradiate from the Au side, unshielded, normal incidence; flight geometry has coverglass, omnidirectional flux, and different low-energy proton content. The 68 MeV "years in orbit" statements are authors' equivalences for their shielded stacks.

### Why silicon / GaAs limits cannot be borrowed

The GaAs-type form RF = (1 - A) - C log10(1 + DDD/DDDx) used in `src/degrade.py` (Campesato et al., L32, fitted per cell) has no perovskite parameters. The project's own placeholder, applied to the perovskite DDD, would pass every glass thickness by at least 45 W; that outcome reflects the placeholder, not the cell. Perovskite lead-halide damage is a mixture of displacement (I, Pb, H vacancies), ionisation-driven chemistry (PbI2, H release), healing and transport-layer failure; none of these map onto the Si/GaAs recombination-centre picture.

## 6. What would make a criterion defensible

1. A proton irradiation of the actual stack (FTO/MoS2/ThMA n=3/graphene/Au), through representative coverglass or at 0.05 to 0.15 MeV, at 3 or more fluences with a dual-energy design as in Kirmani, with measured J-V, EQE and TAS/DLTS defect density, and a recovery measurement (dark storage, anneal).
2. Authors' SI Table S5, S1, S2 of Kareem & Thaban (not obtained; `rsc.org/suppdata/.../d5ta07026k1.pdf` returned 404) and their SR-NIEL data, to see what the simulation actually assumed for trap cross-section and energy.
3. Full texts of Liao 2024, Angmo 2024, Byun 2026, Durant 2021, Sharma 2026 for numeric retention at known energy and fluence.
4. Until then the requirement must be declared and labelled illustrative, and results expressed as "passes if the unmeasured yield multiplier is below m*", as in the SCAPS report.

## 7. Five most relevant sources

1. **Kareem & Thaban 2025/26 (J. Mater. Chem. A, 10.1039/d5ta07026k):** the only study of this exact cell; simulation only, -25 % per bare-cell ISS year, defect input unvalidated.
2. **Kirmani et al. 2024 (Nat. Commun. 15:696):** best measured set (two architectures, spreads, TAS); equal NIEL does not give equal PCE, and ionisation heals.
3. **Xue et al. 2023 (Acta Phys. Sin. 72:20222100):** equal SRIM displacement damage at 0.1 and 2 MeV gave PCE ~0.15 vs ~0.
4. **Tang et al. 2023 (Adv. Energy Mater. 13:2300506):** measured defect-density increase with 7 MeV fluence, strongly HTM/dopant dependent, partly recoverable by thermal-vacuum anneal.
5. **Rasmetyeva et al. 2024 (Nanomaterials 14:1) with Surendra et al. (L24):** SCAPS shows efficiency effect only above very high defect densities; both state no measured defect-introduction rate.

## 8. Limits of this search

Many publisher pages returned 403 (ACS, Wiley, Springer, RSC, ResearchGate), so the Byun, Angmo, Liao, Durant, Sharma, Nguyen and gamma-study numbers are abstract-level or search-summary level and are flagged. The Kareem & Thaban PDF is not in the repository and the RSC page was not retrievable, so its content is taken from the project's earlier verified record. WebFetch answers for Kirmani 2024 are model-summarised page text; the Table 1/2 numbers used here are from the project's verbatim table. No thresholds were derived or invented.
