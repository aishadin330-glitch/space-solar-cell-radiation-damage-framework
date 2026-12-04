# Cell baseline: `iss.yaml` vs `paper_stack.yaml`

The thesis cell is unchanged (2D Ruddlesden-Popper perovskite (ThMA)2(MA)2Pb3I10 with MoS2 and graphene transport layers). Facts below come from the two YAML files and from Kareem & Thaban, J. Mater. Chem. A 2025, DOI 10.1039/d5ta07026k (page/section in `data/paper/kareem_thaban_2025_inputs.md`).

| Item | `iss.yaml` | `paper_stack.yaml` | Paper | Better supported |
|---|---|---|---|---|
| Layer order (radiation-facing first) | glass, FTO, MoS2, perovskite, graphene, Au | coverglass, Au, graphene, perovskite, MoS2, FTO, substrate glass | protons enter from the Au side (SRIM, section 2.3); cover glass in front for the shielded case | `paper_stack` |
| Perovskite thickness | 0.45 um | 0.6 um | 450 nm is the initial SCAPS value; the 23.03% champion and the SRIM runs use 600 nm | `paper_stack` |
| Perovskite density | 3.8 g/cm3 (my assumption) | 1.85 | 1.85 | `paper_stack` |
| FTO / MoS2 / graphene density | 6.0 / 5.06 / 2.2 (assumed) | 3.38 / 4.78 / 2.25 | same as `paper_stack` | `paper_stack` |
| Au thickness | 0.1 um (assumed) | 0.08 | 80 nm | `paper_stack` |
| Substrate glass | none | 0.3 um | 300 nm | `paper_stack` |
| BOL power | 100 W (placeholder) | 313.3 W/m2 | 23.03% x 1360.4 W/m2, SCAPS AM0 simulation | `paper_stack` (but simulated) |
| Spectrum | AP9 ISS integral, 365 d | same | paper used AP8/SAPPHIRE | tie |
| Grid | 10 bins/decade | 20 | n/a | `paper_stack` (20 bpd is the converged-enough setting) |
| NIEL file | GaAs, SYNTHETIC | GaAs, SYNTHETIC | SR-NIEL for four perovskites, figure only (Fig. 9d) | neither |
| Degradation file | SYNTHETIC | SYNTHETIC | SCAPS simulation only | neither |

**Verdict:** `paper_stack.yaml` has the best-supported inputs; every geometry/material number traces to the paper. `iss.yaml` mixes the 450 nm absorber with assumed densities and a glass-first order, and it pairs no BOL with the stack. Two items in `paper_stack.yaml` remain assumptions to confirm: (1) that the physical device is irradiated Au-side first (the paper simulated that; it is not established for a flight orientation), (2) the coverglass thickness (the study variable).

## Measured versus simulated

| Needed | Available? | Nature |
|---|---|---|
| Proton NIEL for this perovskite | Not in the repo. The paper shows SR-NIEL curves (Fig. 9d) as a figure only. SR-NIEL can regenerate them (compounds via Bragg's rule; displacement energies 25 eV for Pb/I/S/Mo/Sn/Au, 28 eV C/N/O, 10 eV H per the paper) | calculated, not measured; the web calculator is a documented source, the paper's file is "on reasonable request" |
| Cell-specific Pmax-versus-Dd (or fluence) relationship | **No.** The paper gives SCAPS-simulated PCE after adding a defect density N_T = fluence x vacancies/ion / thickness: bare cell loses ~25% in one ISS year, the 5 um-glass cell goes UP to 23.7% (from 23.03%) | simulated; there is no measured irradiation of this cell in the paper |
| BOL power | 313.3 W/m2 | simulated (SCAPS, AM0) |
| Measured proton data for other perovskites | exist in the literature (the paper cites Lang et al., Liu et al., Xue et al.), but I have not obtained or checked any dataset, and they are different cells | measured, but a different cell |

**Two consequences for the benchmark**
1. **What the available data support:** a *method-versus-method transport consistency* test (shielded spectrum, Dd, and so power through one fixed placeholder or declared downstream chain) for this stack and spectrum. They do **not** support a claim about the end-of-life power of a real cell.
2. **The monotone-degradation assumption may not hold.** The paper's own simulation has a shielded cell *improving* under ISS protons (self-healing). `src/degrade.py` enforces remaining factors in (0, 1] and a decreasing-with-Dd table. A decision rule on "EOL power versus thickness" assumes more shielding never lowers power; for this absorber that is a hypothesis, not a fact.

## What is needed to turn it into a defensible benchmark

1. NIEL table (`energy_MeV, niel_MeV_cm2_g`) for ThMA2MA2Pb3I10, with its displacement energies recorded.
2. A Pmax (or PCE) versus displacement-damage-dose or fluence table for this cell: measured irradiation (energies, fluences, temperature, AM0 conditions, BOL, recovery time), or an explicitly declared SCAPS-based curve (then the benchmark is simulation-based and must say so).
3. The documented requirement (EOL power, area, mission duration).
4. Matched MULASSIS exports for the candidate thicknesses (see `mulassis_case_t*/CASE_SPEC.md`).
