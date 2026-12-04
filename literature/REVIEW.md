# Literature review: radiation damage of perovskite solar cells in the ISS environment

Scope: 47 papers (cap was 50). Files: `papers.csv` (identity, access level, how it was read), `data_points.csv` (120 rows, each tagged with a verification level), `build_dataset.py` (rebuilds both).

## What was and was not read

| Access level | Papers | Meaning |
|---|---|---|
| full_text | 27 | the text of the PDF or page was extracted and the relevant sections read |
| partial_text | 3 | part of the text only (L05, L06; L37, the 1982 JPL handbook: only the method statements) |
| abstract_only | 11 | abstract or search-engine summary of the abstract; **no verbatim data** (L07, L08, L14, L15, L17, L20, L22, L26, L40, L45, L46) |
| citation_only | 6 | identified, not read (L18, L19, L28, L41, L42, L47) |

Ten papers moved up from abstract-only after you supplied their PDFs (`Requested-papers.zip`): Lang 2016, 2020, 2021 (L11, L09, L10), Miyazawa 2018 with its correction notice (L12), Li 2022 (L13), Xue 2023 (L16, Chinese), the Romano review (L21), Rasmetyeva 2024 (L25), the PRX Energy displacement-energy paper (L27), and the JPL handbook (L37, partly). The 2018 correction concerned the "Cell 2" column of Miyazawa's Table 1; the column order was checked against the rendered page. The other missing full texts were blocked, not absent: PubMed Central served bot checks, several publishers returned 403, and some PDFs came back as raw bytes; I did not try to get round those blocks. Every number in `data_points.csv` is tagged `verbatim_table`, `text`, `abstract_level`, `secondary` or `computed`; nothing is from memory. Still abstract-only and most worth supplying: Durant 2021 (L08), Sharma 2026 (L07), Nguyen 2023 (L26), the NIM B 2022 threshold paper (L15, the only source of the 100 keV threshold range), the Southampton electron paper (L14).

## 1. Measured proton degradation of perovskite cells (verbatim tables)

| Study | Cell | Proton energy | Fluence (cm⁻²) | PCE remaining factor | Source |
|---|---|---|---|---|---|
| Kirmani 2024 (L01) | NIP triple-cation | 0.06 MeV | 1e13 | 0.74 ± 0.15 | Table 1 |
| | NIP | 0.35 MeV | 1.1e14 | 0.67 ± 0.08 | Table 1 |
| | NIP | 1.0 MeV | 3.8e14 | 0.66 ± 0.02 | Table 1 |
| | PIN triple-cation | 0.06 MeV | 1e13 | 0.72 ± 0.05 | Table 2 |
| | PIN | 1.0 MeV | 3.8e14 | **0.27 ± 0.05** | Table 2 |
| Parkhomenko 2024 (L05) | evaporated MAPbI₃ | 0.14 MeV, pulsed | 6e12 | 0.53 (computed, PCE 13.43→7.14 %) | Table 1 |
| Afshari 2023 (L04) | triple-halide | 0.075 / 0.3 / 1.0 MeV | 1e13 / 1e14 / 4e14 | recovered after 2 months, except 1 MeV at 4e14: irreversibly damaged | text (RFs figure-only) |

Added from the full texts you supplied (all single-energy, normally incident beams; spreads as printed; none is a 2D Ruddlesden-Popper cell):

| Study | Cell | Particle, energy | Fluence (cm⁻²) | PCE remaining factor | Source / label |
|---|---|---|---|---|---|
| Xue 2023 (L16) | FTO/SnO₂/MAPbI₃/spiro/Au, n-i-p, beam on the Au side | proton 0.1 MeV | ≤1e13 / 1e14 | ≈1 / ≈0.15 (Jsc, FF about −50 %, Voc about −10 %) | text, 3-6 cells per point, bars in figure only |
| | same | proton 2 MeV | 1e14 / 2.2e15 | ≈1 / ≈0 (film fully decomposed to PbI₂) | text |
| Li 2022 (L13) | ITO/SnO₂/FA₀.₉₅Cs₀.₀₅PbI₃/spiro/Au | proton 3 MeV | 1e11 / 1e12 / 1e13 | 0.94 / 0.90 / 1.06 (computed from the table's pre/post) | Table 1, one cell per row, no spread |
| | same | electron 1 MeV | 1e14 / 1e15 / 1e16 | 0.51 / 0.47 / 0.21 (computed) | Table 1 |
| Miyazawa 2018 (L12) | P3HT/MAPbI₃ | electron 1 MeV | 1e16 | Pmax 0.92 (cells 0.95/1.00/0.80) | Table 1 (corrected) |
| | MAPbI₃, FAMA Pb(I,Br)₃ | proton 0.05 MeV | 1e12-1e14 / 1e15 | "high stability" / some cells about half (numbers figure-only) | text |
| Lang 2016 (L11) | MAPbI₃ p-i-n | proton 68 MeV | ≤1e12 / 1e13 | negligible / Jsc −20 % after separating photo-degradation and substrate colour centres | abstract and text |
| Lang 2020 (L09) | perovskite/CIGS tandem; perovskite/SHJ tandem | proton 68 MeV | 2e12 | >0.85; ≈0.01 | abstract and text |
| Lang 2021 (L10) | all-perovskite 2J tandem | proton 68 MeV | 1e13 | >0.94 (AM0) | abstract |

Abstract-level only (full text not read): a 100 keV degradation threshold between 1e13 and 1e14 and a 2 MeV threshold between 1e14 and 2.2e15 (L15).

Xue 2023 and Miyazawa 2018 test sub-MeV protons incident on the Au (back-electrode) side, so the protons reach the perovskite without crossing the glass; a flight cell is irradiated through the coverglass, so that geometry differs. Lang 2016/2020/2021 use 68 MeV, which Miyazawa argues is too high to stop protons in the absorber. Their "50 years at the ISS" (L09: 2e12 at 68 MeV) and ">100 years near-Earth" (L10: 1e13) statements are the authors' own SRIM-based equivalences for their shielded tandem stacks, and the review L21 repeats the first as a secondary statement; none is a measurement at the ISS spectrum.

## 2. Findings that matter for this project

1. **A single NIEL-dose curve is not supported for perovskites.** Kirmani 2024 designed doses of equal NIEL at different energies (1.0 MeV needs 37.7× the fluence of 0.06 MeV, from SRIM). Equal-NIEL exposures (NIP cells, Table 1) gave PCE remaining factors from 0.66 to 0.83 depending on the ionising component. In the PIN cells (Table 2) a modest added 1 MeV dose healed the low-energy damage (0.72 → 0.85), but larger 1 MeV doses, which also add NIEL, drove it down to 0.27; 1 MeV at about 4e14 cm⁻² caused severe damage in two independent studies (L01 PIN 0.27; L04 irreversible). Xue 2023 (L16) adds a second line of evidence: SRIM gives similar displacement damage in the perovskite for 0.1 MeV at 1e14 and 2 MeV at 2.2e15, yet the first leaves PCE at about 0.15 (probably transport-layer damage, the authors suggest) and the second takes the cell to zero by ionisation-driven decomposition of the film, with about 6× the electronic energy deposition. The NRL assumption behind `src/degrade.py` (one Pmax curve against Dd for all particles and energies) is therefore a hypothesis here, not a fact. The NRL literature itself (L29) states the method was validated on conventional cells and that ground tests are monoenergetic and normally incident.
2. **Test energy.** The guidelines (L02) recommend 0.05–0.15 MeV protons for ~500 nm perovskite; protons above 10 MeV are ~1000× less damaging per particle. Kum & Kirmani (L03): only ~0.07 MeV protons reproduce the LEO vacancy mix (36 % I, 28 % H, 15 % Pb); 1 MeV gives 25 % more I, 33 % more Pb and 50 % fewer H vacancies. Their LEO case is 2000 km, which has ~3 orders of magnitude more protons than the ISS.
3. **Order-of-magnitude comparison of particle counts (my inference, not a threshold finding).**
   *What was compared.* (a) From the project's SPENVIS run: the AP9 mean-environment, 365-day, omnidirectional integral proton fluence at the ISS, unshielded and before any planar-geometry conversion, 8.5e9 cm⁻² above 0.1 MeV and 4.1e9 cm⁻² above 1 MeV (`data/spenvis/protons_integral.dat`). (b) From the measurements: the fluence of a single-energy, normally incident beam at which a cell's PCE had changed or not changed, for example 0.74 ± 0.15 of initial PCE after 1e13 cm⁻² of 0.06 MeV protons on a triple-cation NIP cell (L01, Table 1), no change up to 1e13 cm⁻² and PCE about 0.15 of initial at 1e14 cm⁻² for 0.1 MeV protons on a MAPbI₃ n-i-p cell (L16, text), and a degradation-onset range of 1e13-1e14 cm⁻² at 100 keV (L15, abstract-level only).
   *What the comparison shows.* 8.5e9 against 1e13-1e14 is a ratio of about 1e-3 to 1e-4 between a count of protons arriving from all directions over a broad spectrum and a count of protons of one energy in one direction. It says the ISS count is much smaller than the test counts. It does not say how large the ISS damage is relative to a damage threshold.
   *Why it is not threshold evidence for this cell.* The two quantities differ in energy (a spectrum, with most protons above 0.1 MeV, versus 0.06 or 0.1 MeV), angle (omnidirectional versus normal), shielding (none versus a beam on a bare cell; in flight the coverglass sets the spectrum at the absorber, which this project computes separately), and damage mechanism (L16: equal SRIM displacement damage at 0.1 and 2 MeV gave PCE 0.15 versus 0, so fluence at one energy does not transfer to another; L01: equal NIEL at different energies gave different remaining factors). No cell measured in any source read is the 2D Ruddlesden-Popper (ThMA)₂(MA)₂Pb₃I₁₀ cell with MoS₂ and graphene contacts, so none of these numbers calibrates it and none is used as one here. The Kareem & Thaban simulation (L23), which is the only study of this exact stack, predicts a 25 % loss for a bare cell in one ISS year; it is a simulation and its input is AP-8, not AP9. The tension between that prediction and the count comparison above is unresolved. Missing from the comparison: protons below 0.1 MeV (AP9 starts there; their NIEL is higher), solar protons and heavy ions (not in the SPENVIS run), and the energy-dependent equivalence that a real perovskite NIEL table (item 5) would provide.
4. **AP9 versus AP-8 at the ISS.** A NASA comparison (L36) reports AE9/AP9 proton fluences "orders of magnitude" above AP-8 at ISS altitude, that SPENVIS's AP-8 extrapolates a 10-day calculation to the full mission, and that electron fluences differ by far less. An ASCOT flight comparison (L40, abstract) found no single environment/cell-model pair fits all flight data. The thesis must justify AP9 over AP-8 and state the factor.
5. **Defect physics.** Displacement energies used in the perovskite SRIM studies (L01, L23): Pb, I, Br, Cs 25 eV; C, N, O 28 eV; H 10 eV. The PRX Energy 2025 AIMD paper (L27, Table I, verbatim in `data_points.csv`) gives lower average values for most species: I 10, 9 and 17 eV (FAPbI₃, MAPbI₃, CsPbI₃) against 28 eV; Pb 7, 8 and 10 eV against 25 eV; N and C 20 eV (FA) or 11 eV (MA) against 28 eV; H 20 and 11 eV, which are not lower than 10 eV; Cs 23 eV against 25 eV. The authors report that a Monte Carlo run with the AIMD values yields more vacancies than the default values. These are for 3D lead-iodide lattices, not for the layered ThMA/MA/Pb₃I₁₀ structure, so they indicate the direction and size of the uncertainty in any SR-NIEL table for this cell; they do not supply one.
6. **Simulation workflows lack a measured link.** L24 uses N_def = N_i + k·fluence with k as a free parameter and states that no experimental k exists for perovskites; L23 uses N_T = fluence × vacancies/ion ÷ thickness. Neither is validated against a measured Pmax-versus-damage curve.
7. **Coverglass transport.** Messenger et al. (L30) use the continuous slowing-down approximation for spectra through SiO₂ coverglass, the same simplification as this project's built-in model, which supports its use for protons well above the Bragg peak.
8. **Transport-layer materials.** MoS₂ photoluminescence is quenched 7.5× at 150 keV and 1.7× at 590 keV for 1e12 cm⁻² (L43), with no electrical data; no readable graphene proton study yielded numbers. Flight demonstrations (L17-L19) are qualitative.

## 3. What this means for the benchmark (inference)

- The best measured dataset for a defensible baseline is Kirmani 2024 (two architectures, uncertainties, several energies). It is not the 2D-RP ThMA/MoS₂/graphene cell, so a validated benchmark would have to adopt that cell or accept a simulation-only benchmark for the thesis cell.
- A hypothesis to test, not a finding: if the damage from one ISS year proves to be small compared with what degrades this cell, the end-of-life requirement would be set by the low-energy protons that thin glass stops (below ~0.5 MeV, a few µm of SiO₂ at PSTAR stopping) and by non-proton sources, not by thick glass. Section 2, item 3 shows that the literature read here cannot establish the premise for this cell. What it does support is that the transport-model comparison, and the low-energy stopping accuracy fixed in this project (PSTAR tables), matter most, and that the synthetic degradation curve in the pipeline cannot be trusted for perovskites in the range that matters.
- A usable degradation model needs at least the energy dependence and healing seen in L01 (for example remaining factor as a function of both NIEL dose and IEL/NIEL).

## 4. Gaps

No measured proton or electron irradiation of a 2D Ruddlesden-Popper cell (confirmed absent in every source read); no perovskite NIEL table; no measured defect-introduction rate; full text still missing for 17 papers (11 abstract-only, 6 citation-only, listed in section "What was and was not read"). Electron-irradiation data are now available from two full texts (L12, L13) but for 3D cells only.
