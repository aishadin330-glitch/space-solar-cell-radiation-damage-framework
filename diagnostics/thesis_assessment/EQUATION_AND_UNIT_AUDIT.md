# Equation, unit, composition and assumption audit

Machine checks: `tables/equation_unit_composition_checks.csv` (11/11 passed); software verification of the dose arithmetic: `benchmark_v7/physics_investigation/tables/dose_independent_reimplementation.csv`, `dose_unit_checks.csv`, `perovskite_exit_energy_rk4_check.csv`; unit tests in `tests/`.

## 1. Equations

| id | equation | units | where implemented | verification | status |
|---|---|---|---|---|---|
| E1 | per-bin fluence from the integral table: Phi_i = F(>E_i) - F(>E_{i+1}) | cm^-2 per bin | src/spectrum.py; src/ddd_compare.incident_spectrum | sum over bins reproduces 8.528879e9 cm^-2 (claim A03) | verified |
| E2 | MULASSIS planar fluence: particles crossing a boundary per cm^2 per energy bin (already integrated over the bin); never multiplied by the bin width | cm^-2 per bin | native MLO, benchmark_v7 parsers | sums reproduce the report fluence 8.5289e9 (claim A02); 74 raw-file cross-checks | verified |
| E3 | transmission T = Phi4,fwd / Phi1,fwd (MULASSIS, measured); T = Phi4 / Phi_in (CSDA); attenuation R = 1 - T | 1; % | benchmark_v7 run_validation.py | recomputed from raw files (source_crosscheck.csv) | verified |
| E4 | Bethe (uncorrected fallback): S = K (Z/A) beta^-2 [ln(2 m_e c^2 beta^2 gamma^2 / I) - beta^2], K = 0.307075 MeV cm^2/mol; sqrt(E) tail below 0.3 MeV | MeV cm^2/g | src/materials.py | replica asserted equal to the library; compared with PSTAR (fails below ~1 MeV: claim D01) | verified; model invalid below ~1 MeV |
| E5 | Bragg additivity: S = sum_i w_i S_i, w_i = n_i A_i / sum n A (mass fractions); electronic, nuclear and total separately | MeV cm^2/g | benchmark_v8/model/stopping_lib.py | tested on PSTAR compounds: deviations 3-22 % (claim E05); mass fractions checked (section 2) | verified; approximate |
| E6 | CSDA range R(E) = R_0 + int dE'/S(E'); slab exit: R(E_out) = R(E_in) - rho t; E_out = 0 if R(E_in) <= rho t | g/cm^2; MeV | src/materials.py (range table, slab_exit) | independent range integral and inversion agree to 1.8e-7; RK4 of the layer agrees to 6e-6 | verified |
| E7 | absorbed dose D = [sum_i Phi_i (E_in - E_out)_i] x 1.602176634e-13 J/MeV / (rho t x 1e-3 kg/g) | Gy | src/damage.tid_gy | 1 MeV/cm^2 in 1 g/cm^2 = 1.602177e-10 Gy exactly; thin-layer limit D = S x 1.602e-10 Gy per (p/cm^2) | verified |
| E8 | MULASSIS dose: rad x 0.01 = Gy; normalised to the planar fluence through the front surface (`/analysis/normalise {NORM_FACTOR} cm2` in the macro) | Gy | mulassis_native.RAD_TO_GY | MLO dose equals the MLR dose in all runs | verified |
| E9 | DDD = sum_i Phi_i NIEL(E_i); NIEL at the geometric bin centre (log-log interpolation of the SR-NIEL table) | MeV/g (NIEL: MeV cm^2/g) | src/damage.dd_contributions; ddd_compare | per-bin sums reproduce ddd_summary.csv exactly (phase 2 script assertion) | verified |
| E10 | NIEL(E) = (N_A/A) int_{Ed}^{Tmax} T L(T) dsigma (SR-NIEL page definition); ZBL: V = Z1 Z2 e^2/r Phi(r/a_U), a_U = 0.8854 a_0/(Z1^0.23 + Z2^0.23), Phi = 0.1818 e^-3.2x + 0.5099 e^-0.9423x + 0.2802 e^-0.4029x + 0.02817 e^-0.2016x | MeV cm^2/g | benchmark_v8/model/zbl_niel.py | numeric nuclear stopping vs ZBL formula -0.6..+5.6 %, vs PSTAR -12.6..+9.3 %; NIEL vs SR-NIEL table -0.5..+3.6 % | verified as a consistency check; ZBL coefficients recalled, not read from the original text |
| E11 | Lindhard-Robinson partition L(T) = 1/(1 + k g(eps)), eps = T/(86.931 Z^(7/3) eV), k = 0.1337 Z^(1/6) (Z/A)^(1/2), g = eps + 0.40244 eps^(3/4) + 3.4008 eps^(1/6) | 1 | zbl_niel.lindhard_L | indirectly through E10 (NIEL agreement with the SR-NIEL table) | recalled; indirectly verified |
| E12 | ICRU49 elemental proton stopping: slow = a2 T^0.45; shigh = ln(1 + a4/T + a5 T) a3/T; S = slow shigh/(slow + shigh) [eV/10^15 atoms/cm^2], T in keV/amu; x 602.214/A -> MeV cm^2/g | MeV cm^2/g | stopping_lib.icru49_el | coefficients read from Geant4 10.1.3 G4BraggModel.cc; agree with PSTAR within 8 % (claim E06) | verified |
| E13 | Highland: theta_0 = 13.6 MeV/(beta c p) sqrt(x/X0) [1 + 0.038 ln(x/(X0 beta^2))]; mean path excess ~ theta_0^2 | rad | physics_investigation p02; benchmark_v8 v8_03 | X0 values verified against PDG; formula not validated at these energies | indicative only |
| E14 | decision rule: t passes L iff D(t) <= L; selected = thinnest passing; intervals [D_i, D_j) with exact rational endpoints | Gy | benchmark_v8 v8_05; this phase t01 | 27+ brute-force probes per set; independent recomputation (39.19 -> 4.35 Gy) | verified |
| E15 | hypothetical-limit window width = sum of (upper - lower) over the ranges where two models select different thicknesses | Gy | t01_consolidate.py | equals benchmark_v8 to 0 | verified |

## 2. Material compositions, densities and thicknesses

| layer | material | density (g/cm^3) | thickness | stopping power | check / note |
|---|---|---|---|---|---|
| coverglass / substrate glass | SiO2 | 2.2 | variable (5-100 um) / 0.3 um | PSTAR SiO2 table (compound) | PDG fused quartz: density 2.200 g/cm^3, O 0.5326 and Si 0.4674 mass fractions, I = 139.2 eV (Geant4 prints 125.7 eV) |
| Au | Au | 19.3 | 0.08 um | PSTAR Au | PDG 19.32 g/cm^3, I = 790 eV |
| graphene (HTL) | C | 2.25 | 0.025 um | PSTAR graphite (1.7 g/cm^3 table; mass stopping power used) | PDG graphite density 2.210 g/cm^3, I = 78 eV; density-effect dependence negligible here |
| perovskite | (C5H8NS)2(CH6N)2Pb3I10 = C12H28N4S2Pb3I10 | 1.85 | 0.6 um | orig: Bethe fallback; alt: Bragg PSTAR | molar mass 2183.144; mass fractions I 0.5813, Pb 0.2847, C 0.0660, S 0.0294, N 0.0257, H 0.0129 |
| MoS2 (ETL) | MoS2 | 4.78 | 0.03 um | orig: Bethe fallback; alt: Bragg PSTAR (Mo) + S proxy | S is 40 % of the mass: the sulfur proxy matters here |
| FTO | SnO2 (F doping ignored) | 3.38 | 0.4 um | orig: Bethe fallback; alt: Bragg PSTAR (Sn, O) | approximation: fluorine ignored; oxide additivity deviations 4-22 % below 1 MeV |

Densities and thicknesses are those of Kareem & Thaban (J. Mater. Chem. A, DOI 10.1039/d5ta07026k) as recorded in `data/paper/kareem_thaban_2025_inputs.md` (PDF not in the repository: re-check against the paper before submission). Layer order in the simulations: coverglass, Au, graphene, perovskite, MoS2, FTO, substrate glass; protons enter from the coverglass side; Boundary 4 = interface between layers 3 and 4.

## 3. Unit conventions that caused (or could cause) errors

- Per-bin versus differential fluence: MULASSIS values are particles/cm^2 per bin (integrated); the CSDA code stores per-bin fluence and differential fluence separately; differential values are always divided by the bin width and labelled.
- Planar versus omnidirectional: all MULASSIS numbers used for the primary comparison are planar forward (0-90 deg); omnidirectional fluence weights crossings by 1/cos(theta) and was used only as a 100 um indicator.
- Dose versus DDD: Gy (J/kg, ionising) and MeV/g (displacement) are different quantities; DDD is not a dose.
- Stopping power: electronic, nuclear, total (MeV cm^2/g); CSDA dose uses the total as local absorbed energy; PSTAR 'total' = electronic + nuclear.
- 'um' in figure labels is micrometre (ASCII).

## 4. Assumptions that bound the validity of every equation above

Normal incidence and straight-ahead motion (E6, E7); local deposition of all energy lost by the primary (E7: no delta-electron or secondary transport; consistent with the 88 keV electron threshold in force in MULASSIS below ~40 MeV); flat differential fluence inside a bin (E1); additivity (E5); sharp displacement threshold, Lindhard partition with the recoil as its own species, ZBL potential (E10-E11); log-log interpolation of tabulated data.

## 5. Machine-check results

| item | value | check_passed |
|---|---|---|
| perovskite formula from ThMA = C5H8NS, MA = CH6N: (C5H8NS)2(CH6N)2Pb3I10 | C12 H28 N4 S2 Pb3 I10 | True |
| perovskite molar mass (amu, from src/materials.ELEMENTS) | 2183.144 | True |
| perovskite mass fractions (I, Pb, C, S, N, H) | I 0.5813, Pb 0.2847, C 0.0660, S 0.0294, N 0.0257, H 0.0129 | True |
| SiO2 mass fractions vs PDG (O 0.532565, Si 0.467435) | O 0.532554, Si 0.467446 | True |
| areal density of the perovskite layer | 1.1100e-04 g/cm2 | True |
| areal density of 25 um coverglass | 5.500 mg/cm2 | True |
| dose = sum(Phi_i E_dep,i) x 1.602176634e-13 J/MeV / (areal x 1e-3 kg/g) [Gy] | 1.602177e-10 Gy per (1 MeV/cm2 in 1 g/cm2) | True |
| thin-layer limit: dose per (p/cm2) at 10 MeV = S x 1.602e-10 Gy | 3.9864e-09 vs 3.9860e-09 | True |
| 1 rad = 0.01 Gy (MULASSIS dose unit) | RAD_TO_GY = 0.01 | True |
| PDG verification of the Highland inputs (X0 g/cm2): SiO2, Au, C | 27.05, 6.46, 42.70 | True |
| PDG mean excitation energies vs built-in (eV): SiO2 139.2 vs Geant4 125.7 (printed in MULASSIS report), Au 790 (both), C graphite 78 vs built-in 81 | built-in Au 790.0, C 81.0 | True |
