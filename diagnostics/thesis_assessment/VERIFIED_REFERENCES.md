# Verified references

Only sources that were retrieved or read in this project and checked here are listed as verified. Search-engine summaries and items marked UNVERIFIED in the project's evidence tables are **not cited**. Date of the checks: 2026-12-04. 'Verified' states what was checked, not that the source's content was audited in full.

## A. Primary data sources and software documentation (retrieved directly)

| source | what is cited from it | how verified |
|---|---|---|
| NIST PSTAR, Standard Reference Database 124, https://physics.nist.gov/PhysRefData/Star/Text/PSTAR.html | proton electronic, nuclear and total stopping power and CSDA range of SiO2, Au, graphite and the elements H, C, N, O, Al, Si, Ar, Mo, Sn, Xe, Pb and the compounds listed in `benchmark_v8/references/pstar_compounds` | tables fetched from the results pages (2026-12-02 and 2026-12-04); stored verbatim in `data/reference` and `benchmark_v8/references`, `benchmark_v7/physics_investigation/references/pstar_elements`; PSTAR has no iodine or sulfur table |
| Particle Data Group, Atomic and Nuclear Properties of Materials (2023), https://pdg.lbl.gov/2023/AtomicNuclearProperties/ | fused quartz: density 2.200, I = 139.2 eV, X0 = 27.05 g/cm^2, nuclear interaction length 97.8 g/cm^2; gold: 19.32, 790 eV, 6.46, 196.3; graphite: 2.210, 78 eV, 42.70, 85.8 | page text extracted and stored in `references/pdg_atomic_nuclear_properties_extract.txt`, values in `references/pdg_values.json` |
| SR-NIEL, 'NIEL and displacement stopping power', https://www.sr-niel.org/index.php/sr-niel-long-write-up/niel-and-displacement-stopping-power | definition of NIEL through the displacement stopping power with the Lindhard partition; screened-Coulomb treatment above 50 keV/nucleon and a 4-term ZBL cross-section approximation (Messenger et al. 2004) below 50-200 keV/nucleon | page read 2026-12-04 (the cited secondary works are not read) |
| Geant4 10.1.3 source (https://github.com/Geant4/geant4, tag v10.1.3): QBBC.cc, G4EmStandardPhysics.cc, G4EmStandardPhysics_option4.cc, G4hIonisation.cc, G4BraggModel.cc | QBBC registers the default EM constructor; no G4NuclearStopping in it; G4BraggModel below 2 MeV and G4BetheBlochModel above; ICRU49 elemental fit coefficients | four facts re-read by the assessment (`tables/reference_geant4_source_facts.csv`: 4/4 confirmed); coefficients parsed and compared with PSTAR (claim E06). Assumption: 'geant4-10-01-patch-03' equals tag v10.1.3 |
| MULASSIS output of this project (MLO/MLR files, macros) | all MULASSIS numbers | `benchmark_v7` inventory with SHA-256 and provenance classes; recovered files are original output text, not independently authenticated |
| SPENVIS AP9/AE9 run ISS_AP9AE9 (user's project, SPENVIS 4.6.14.3590) | input spectrum | `data/spenvis/README.md` and the transcribed table; the report PDF is in the repository |

## B. Papers with a local PDF checked against `literature/papers.csv` (title words and DOI in the text layer)

| id | authors (first) | year | title | venue | local PDF check |
|---|---|---|---|---|---|
| L09 | Lang | 2020 | Proton Radiation Hardness of Perovskite Tandem Photovoltaics | Joule 4:1054 | title words 6/6 found; DOI in PDF text: True; verified: True |
| L10 | Lang | 2021 | Proton-Radiation Tolerant All-Perovskite Multijunction Solar Cells | Advanced Energy Materials, article 2102246 | title words 5/5 found; DOI in PDF text: nan; verified: True |
| L11 | Lang | 2016 | Radiation Hardness and Self-Healing of Perovskite Solar Cells | Advanced Materials 28(39):8726-8731 | title words 4/4 found; DOI in PDF text: False; verified: True |
| L12 | Miyazawa | 2018 | Tolerance of Perovskite Solar Cell to High-Energy Particle Irradiations in Space Environment | iScience 2:148-155 | title words 6/6 found; DOI in PDF text: False; verified: True |
| L13 | Li | 2022 | Tolerance of Perovskite Solar Cells under Proton and Electron Irradiation | Materials 15(4):1393 | title words 5/5 found; DOI in PDF text: True; verified: True |
| L16 | Xue | 2023 | Damage effects of proton-irradiated CH3NH3PbI3-based perovskite solar cells (Chinese title: zhi zi fu zhao CH3 | Acta Physica Sinica 72:20222100 | title words 5/6 found; DOI in PDF text: True; verified: True |
| L21 | Romano | 2022 | Advances in Perovskites for Photovoltaic Applications in Space | ACS Energy Letters 7:2490-2514 | title words 4/4 found; DOI in PDF text: True; verified: True |
| L25 | Rasmetyeva | 2024 | Proton Irradiation on Halide Perovskites: Numerical Calculations | Nanomaterials 14(1):1 | title words 6/6 found; DOI in PDF text: True; verified: True |
| L27 | Martinez Duque | 2025 | Threshold Displacement Energies in Lead Halide Perovskites from Ab Initio Molecular Dynamics Simulations | PRX Energy 4:013006 | title words 6/6 found; DOI in PDF text: True; verified: True |
| L37 | Tada | 1982 | Solar Cell Radiation Handbook | JPL Publication 82-69 | title words 2/2 found; DOI in PDF text: nan; verified: True |

L12's correction notice (`L12_correction.pdf`) exists and concerns Miyazawa 2018 'Cell 2' values. For L11 and L12 the DOI string is not found in the first pages' text layer although the title matches; use the DOI from the publisher record before citing.

## C. Read in full text in earlier project sessions (papers.csv access = full_text) but without a local PDF; citeable after you re-open them

| id | authors (first) | year | title | DOI / identifier |
|---|---|---|---|---|
| L01 | Kirmani | 2024 | Unraveling radiation damage and healing mechanisms in halide perovskites using energy-tuned dual irradiation dosing | 10.1038/s41467-024-44876-1 | as recorded in papers.csv (not re-checked here) |
| L02 | Kirmani | 2022 | Countdown to perovskite space launch: Guidelines to performing relevant radiation-hardness experiments | 10.1016/j.joule.2022.03.004 (from search record) | check the publisher page before citing (DOI recorded from a search/repository record, or not verified) |
| L03 | Kum | 2024 | Critical Role of Low-Energy Protons in Radiation Testing of Perovskite Space Solar Cells | 10.1021/acsphotonics.4c01818 | as recorded in papers.csv (not re-checked here) |
| L04 | Afshari | 2023 | Radiation tolerance and self-healing in triple halide perovskite solar cells | 10.1063/5.0158216 (from repository record) | check the publisher page before citing (DOI recorded from a search/repository record, or not verified) |
| L23 | Kareem | 2025 | Radiation hardness analysis of 2D layered perovskite photovoltaics in space environments | 10.1039/d5ta07026k | as recorded in papers.csv (not re-checked here) |
| L24 | Surendra |   | Analysis of Performance Decay in Harsh Space Environment of Perovskite Solar Cell | none | check the publisher page before citing (DOI recorded from a search/repository record, or not verified) |
| L29 | Walters | 2007 | SPENVIS Implementation of End-of-Life Solar Cell Calculations Using the Displacement Damage Dose Methodology | NTRS 20090022289 | as recorded in papers.csv (not re-checked here) |
| L30 | Messenger | 2007 | Quantifying Low Energy Proton Damage in Multijunction Solar Cells | NTRS 20090022303 | as recorded in papers.csv (not re-checked here) |
| L31 | Summers | 1994 | The use of displacement damage dose to correlate degradation in solar cells exposed to different radiations | NTRS 19950014107 | as recorded in papers.csv (not re-checked here) |
| L32 | Campesato | 2019 | NIEL Dose Analysis on triple and single junction InGaP/GaAs/Ge solar cells irradiated with electrons, protons and neutro | arXiv:1911.08900 | as recorded in papers.csv (not re-checked here) |
| L33 | Boschini | 2014 | Nuclear and Non-Ionizing Energy-Loss for Coulomb Scattered Particles from Low Energy up to Relativistic Regime in Space  | arXiv:1011.4822 | as recorded in papers.csv (not re-checked here) |
| L43 | Ozden | 2020 | Impact of 150keV and 590keV proton irradiation on monolayer MoS2 | arXiv:2008.04895 | as recorded in papers.csv (not re-checked here) |

L23 (Kareem & Thaban 2025, J. Mater. Chem. A, DOI 10.1039/d5ta07026k) is the source of the stack, densities and displacement energies; its values were recorded in `data/paper/kareem_thaban_2025_inputs.md` from the PDF the user supplied. The PDF is not in the repository and the SI was not available: re-verify the layer thicknesses, densities and Ed values against the PDF before submission. L24 is a Research Square preprint without a DOI (cite as a preprint).

## D. Referenced only through a verified secondary source (not read directly; cite with care or read first)

| work | verified secondary source | note |
|---|---|---|
| ICRU Report 49 (1993), stopping powers and ranges for protons and alpha particles | comment in the Geant4 G4BraggModel source; PSTAR | the report itself was not read; only its parameterisation as coded in Geant4 was used |
| Messenger et al. (2004), 4-term analytical ZBL cross section | SR-NIEL page | not read; the numerical ZBL scattering integral used here is a different implementation |
| Norgett-Robinson-Torrens displacement model; Leroy & Rancoita books | SR-NIEL page | not read |
| Ziegler, Biersack, Littmark (1985) universal screening and nuclear stopping | formulae used from memory and validated numerically against PSTAR nuclear stopping and the SR-NIEL table | original text not retrieved: state this in the thesis or obtain the book |
| Lindhard-Robinson partition | used from memory; validated indirectly (NIEL agreement) | original papers not retrieved |
| Lei et al. (2002) MULASSIS paper (L41) | papers.csv citation_only | not read |
| Geant4 collaboration papers | not retrieved | not cited |

## E. Deliberately not cited

Rows of `benchmark_v7/physics_investigation/references/tolerance_evidence_table.csv` with verification level other than a read full text (for example Byun 2026, Angmo 2024, Liao 2024, the gamma/TID studies, the Nano Letters CsPbI3 study); the ESA MULASSIS manual pages (not reachable from this environment: the boundary convention is documented from the project's own data and flagged as unverified against the manual); any statement attributed to a web search summary.
