# Inputs taken from the paper (traceable record)

**Source:** M. Kareem and B. Thaban, "Radiation hardness analysis of 2D layered perovskite photovoltaics in space environments", *J. Mater. Chem. A* 2025, DOI 10.1039/d5ta07026k (file: `2025Radiation hardness analysis of 2D layered.pdf`, 15 pages; SI not available to me).
Values were read from the PDF text (and page 9 rendered as an image to confirm units). The text extraction loses the micro sign, so "5-mm", "100-mm" in the extracted text are **5 µm** and **100 µm** (the rendered Fig. 6/7 pages show "µm").

## What the paper is

A **device simulation** study: SCAPS-1D for the electrical response, SRIM/TRIM for vacancies per ion, SPENVIS for fluences, MULASSIS for shielded spectra through a 100 µm fused-silica cover, SR-NIEL for NIEL. It contains **no measured irradiation data** for this cell. The "degradation" is SCAPS output after adding a defect density N_T = Φ × (vacancies/ion) / t (its Eq. 6), not a measured Pmax-versus-Dd curve.

## Values usable as inputs (with where they come from)

| Item | Value | Where in the paper |
|---|---|---|
| Absorber | (ThMA)₂(MA)₂Pb₃I₁₀, n = 3 Ruddlesden–Popper; formula C₁₂H₂₈N₄S₂Pb₃I₁₀ (my expansion of ThMA = C₅H₈NS, MA = CH₆N) | §3, Table 1 |
| Layers (SRIM stack) | glass 300 nm / FTO 400 nm / MoS₂ 30 nm / perovskite 600 nm / graphene 25 nm / Au 80 nm | §2.3 |
| Irradiation side | **protons enter from the Au contact side** | §2.3 |
| Densities (g/cm³) | Au 19.3, graphene 2.25, MoS₂ 4.78, FTO 3.38, glass 2.2, 2D-RP 1.85 | §2.3 |
| Perovskite thickness | 450 nm initial (SCAPS, from SEM of ref. 19); **600 nm optimised** and used in the SRIM runs | §2.1, §3 |
| Beginning-of-life efficiency | optimised PCE **23.03%** (Voc 1.392 V, Jsc 29.35 mA/cm², FF 76.64%) under AM0, 1360.4 W/m², 27 °C → 313.3 W/m² | §2.1, §3 |
| ISS orbit | perigee 417 km, apogee 422 km, inclination 51.64°; AP8/AE8 trapped, SAPPHIRE solar protons; **annual** fluence | §2.2, Fig. 5 |
| Cover glass | 100 µm fused silica modelled in MULASSIS for the NIEL/DDD (Fig. 9h); 5 µm glass in the SRIM/SCAPS shielded case | §2.3, §3 |
| Displacement energies (eV) | Cs, Pb, I, S, Au, Mo, Sn 25; C, N, O 28; H 10; Si 15 | §2.3 |
| Paper's own results (not measurements) | bare cell loses ~25% PCE in one ISS year; with 5 µm glass PCE 23.7% (slight rise, attributed to self-healing); GEO 16.33% | §3, Fig. 7h–i |
| Paper's own range statement | ~5 µm glass stops protons below 0.4 MeV (SRIM projected range) | §3, Fig. 7a |
| NIEL | SR-NIEL curves for four perovskites (Fig. 9d), **figure only, no table** | §3 |

## Differences from the current `iss.yaml` assumptions

| Item | `iss.yaml` (my assumption) | Paper |
|---|---|---|
| Perovskite density | 3.8 g/cm³ | **1.85** |
| FTO density | 6.0 | **3.38** |
| MoS₂ density | 5.06 | **4.78** |
| Graphene density | 2.2 | 2.25 |
| Au thickness | 100 nm | **80 nm** |
| Perovskite thickness | 450 nm | 450 nm (SCAPS start) / **600 nm** (optimised, SRIM) |
| Irradiation direction | glass side first | **Au side first**, with a cover glass in front |
| Spectrum model | AP9/AE9 "mean" (your SPENVIS run) | AP8/AE8 + SAPPHIRE |

## What is still missing for a defensible benchmark (not in the paper)

1. **A measured proton Pmax-versus-fluence (or versus Dd) curve for this cell**, or a decision to benchmark a different, measured cell. The paper has none.
2. **A tabulated NIEL file** for the perovskite (columns `energy_MeV, niel_MeV_cm2_g`): regenerate from sr-niel.org with the displacement energies above, or obtain the paper's Fig. 9d data from the authors ("available on reasonable request").
3. **MULASSIS exports** for each candidate thickness with the header described in `src/transport.py::read_import` (particle, scoring_layer, stack, fluence_basis, histories, software, optional relative_stat_uncertainty) plus the dose-by-layer CSV.
4. **The requirement** (EOL power, and for what area/duration) and the candidate thicknesses, set before any result is examined.
