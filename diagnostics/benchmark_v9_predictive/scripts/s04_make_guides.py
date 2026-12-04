"""Stage A, step 4: MULASSIS simulation guides, expected macros and expected report values for T010 and T075 (planar and dose runs).   python -I scripts/s04_make_guides.py
The reference settings are read from the reference runs of benchmark_v7 (t025 macros and reports, which carry the complete macro and report layout) so that nothing is re-invented."""
import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

B = Path(__file__).resolve().parent.parent
ROOT = B.parents[1]
NE = ROOT / "diagnostics" / "benchmark_v7" / "native_exports"
G = B / "mulassis_guides"
(G / "expected_macros").mkdir(parents=True, exist_ok=True)
REF_PLANAR = (NE / "t025" / "t025_planar_macro.txt").read_bytes().decode("utf-8")
REF_DOSE = (NE / "t025" / "t025_dose_macro.txt").read_bytes().decode("utf-8")
REF_MLR = (NE / "t025" / "t025_planar_mlr.txt.txt").read_text(encoding="utf-8")
THIN = {"T010": 10.0, "T075": 75.0}
OTHER = [("Gold", 0.08), ("Graphene", 0.025), ("ThMA2MA2Pb3I10", 0.6), ("MoS2", 0.03), ("FTO_Approx", 0.4), ("Silicon_dioxide", 0.3)]
now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def macro_for(ref, t):
    new = ref.replace("/geometry/layer/add  0 Silicon_dioxide   8    2.500E+01 um", f"/geometry/layer/add  0 Silicon_dioxide   8    {t:.3E} um".replace("E+00", "E+00"))
    total_mm = (t + 1.435) / 1000                         # the six other layers sum to 1.435 um (reference: 25 + 1.435 = 26.435 um -> 0.026 mm)
    new = new.replace("# Total thickness =      0.026 mm", f"# Total thickness =      {total_mm:.3f} mm")
    assert new != ref and new.count(f"{t:.3E} um") == 1
    # every other line identical to the reference macro
    diff = [(a, b) for a, b in zip(ref.split(chr(10)), new.split(chr(10))) if a != b]
    assert len(diff) == 2, diff
    return new


def fmt_um(x):
    return f"{x:.4f} um"


def layer_table(t):
    th = [t, 0.08, 0.025, 0.6, 0.03, 0.4, 0.3]
    names = ["Layer-1", "Layer-2", "Layer-3", "Layer-4", "Layer-5", "Layer-6", "Layer-7"]
    mats = ["Silicon_dioxide", "Gold", "Graphene", "ThMA2MA2Pb3I10", "MoS2", "FTO_Approx", "Silicon_dioxide"]
    total = sum(th)
    start = -total / 2
    rows = []
    for n, m, d in zip(names, mats, th):
        rows.append((n, m, start, d))
        start += d
    return total, rows


MAT = "| name (as in the macro) | composition string | density (g/cm3) |\n|---|---|---|\n| Silicon_dioxide | Si-O2 | 2.200 |\n| Gold | Au | 19.300 |\n| Graphene | C | 2.250 |\n| MoS2 | Mo-S2 | 4.780 |\n| ThMA2MA2Pb3I10 | C12-H28-N4-S2-Pb3-I10 | 1.850 |\n| FTO_Approx | Sn-O2 | 3.380 |\n"
CUTS = """```
/phys/scenario QBBC
/phys/showscen
/phys/cuts/global/default    1.000E-02 um
/phys/cuts/global/gamma    1.000E-02 um
/phys/cuts/global/electron    1.000E-02 um
/phys/cuts/global/positron    1.000E-02 um
/phys/region/add region_01
/phys/region/add layer region_01 1      (and the same line for layers 2, 3, 4, 5, 6, 7)
/phys/cuts/region/setcut region_01    1.000E-02 um
/phys/cuts/region/cutperparticle region_01 gamma    1.000E+00 um
/phys/cuts/region/cutperparticle region_01 e-    1.000E+00 um
/phys/cuts/region/cutperparticle region_01 e+    1.000E+00 um
```"""
EFFECTIVE = """Expected printed block in the MLR ('Production Cuts By Region'): `Applied default cuts: 10 nm`; Region `DefaultRegionForTheWorld` with Gamma/Electron/Positron cut length **100 um** and, under 'Cuts in Energy',
`Silicon_dioxide e- 120.07 keV`, `Gold e- 349.521 keV`, `Graphene e- 127.556 keV`, `ThMA2MA2Pb3I10 e- 88.1421 keV`, `MoS2 e- 170.292 keV`, `FTO_Approx e- 131.031 keV`; Region `region_01` 1 um and regions `layer region_01 1` ... `7` at 10 nm, **all with an empty 'Cuts in Energy' list**.
This is what the reference runs printed. It is a known property of the reference setup (the requested region cuts do not reach the layers). **Do not try to repair it.**"""


def guide(case, kind):
    t = THIN[case]
    c = case.lower()
    total, rows = layer_table(t)
    z_mm = -total / 2 / 1000
    run = f"{case}_{kind.upper()}"
    planar = kind == "planar"
    L = [f"# MULASSIS simulation guide: {run}\n",
         f"Written {now} UTC (Stage A of the predictive benchmark). Part of `diagnostics/benchmark_v9_predictive`. Run **{'1' if (case, kind) == ('T010', 'planar') else {('T010', 'dose'): '2', ('T075', 'planar'): '3', ('T075', 'dose'): '4'}[(case, kind)]} of 4**; order: T010_PLANAR -> T010_DOSE -> T075_PLANAR -> T075_DOSE. "
         "**Do not start the next run before the files of this one have been sent and checked. Do not compare with the CSDA predictions yet.**\n",
         "## 1. Purpose\n" + (f"Planar proton fluence at Boundaries 1 and 4 for a {t:g} um SiO2 coverglass (seven-layer stack, ISS AP9 one-year protons, normal incidence), identical to the reference planar runs of 5, 25 and 50 um except for the Layer-1 thickness." if planar
                              else f"Absorbed dose (rad) in each of the seven layers for a {t:g} um SiO2 coverglass, identical to the reference dose runs of 5, 25 and 50 um except for the Layer-1 thickness.") + "\n",
         "## 2. Start from the earlier SPENVIS project (important)\n"
         f"Open the SPENVIS MULASSIS project of the earlier {'planar' if planar else 'dose'} run (for example the 25 um run), save it under a new run/project name for {run}, and change **only the Layer-1 SiO2 thickness**. "
         "Do not retype the source spectrum: the exact table used for the 5, 25 and 50 um runs is not stored in the repository, so the safest way to keep the source identical is to reuse the source definition stored in the project. "
         "If you have to re-enter the source, use the same table file you used before, say so in your message, and it will be logged as a deviation (the check on the Boundary-1 fluence below detects only gross differences).\n",
         "## 3. Parameters (must match exactly)\n",
         "### Materials\n" + MAT,
         f"### Geometry (planar slab, 1-D; protons enter the front face of Layer 1 at normal incidence)\n\n| layer | material | sublayers | thickness |\n|---|---|---|---|\n| 1 (index 0) | Silicon_dioxide | **8** | **{t:g} um** |\n| 2 | Gold | 1 | 0.08 um |\n| 3 | Graphene | 1 | 0.025 um |\n| 4 | ThMA2MA2Pb3I10 | 1 | 0.6 um |\n| 5 | MoS2 | 1 | 0.03 um |\n| 6 | FTO_Approx | 1 | 0.4 um |\n| 7 | Silicon_dioxide | 1 | 0.3 um |\n",
         f"Total thickness {total:.3f} um ({(total / 1000):.3f} mm in the macro comment). The lateral size is the SPENVIS default of the reference runs (it is not printed in the reports; do not change it). The stack is centred on z = 0, so the front surface of Layer 1 is at z = {-total / 2:.4f} um.\n",
         "### Source\n- particle: proton only; ISS AP9 trapped protons, one year (SPENVIS project ISS_AP9AE9), user-defined/tabulated differential fluence spectrum (as in the reference source screenshot), linear interpolation, **mono-directional parallel beam, incident angle 0.0 deg (normal), full spectrum, not an isotropic source**;\n"
         f"- **1 000 000 primary histories**; incident position (0, 0, front surface): the report must print **(0.0000, 0.0000, {z_mm:.4f}) mm** (tolerance +-0.0001 mm: see `preregistration/ERRATUM_1_incident_position.md`; the Layer-1 start in the geometry table must be {-total / 2:.4f} um); incident particle fluence printed **8.5289e+09 particles/cm2**.\n",
         "### Physics and production cuts (reproduce the reference setting exactly)\n- scenario QBBC; macro lines:\n" + CUTS + "\n\n" + EFFECTIVE + "\n",
         "### Analysis\n" + ("- fluence analysis, particle proton, unit cm2, **type PLANAR**, boundaries **1 and 4**, energy mode log, **100 bins, 10 keV to 1 GeV**, default angular ranges (the MLO then holds six blocks: Boundary 1 and 4 x 0-180, 0-90 and 90-180 deg).\n- Do not add Boundary 5 or any other boundary; do not request dose in this run.\n" if planar
                                else "- dose analysis for **layers 1, 2, 3, 4, 5, 6, 7**, unit **rad**; no fluence analysis in this run. (The Gy values are obtained later with rad x 0.01.)\n")]
    L += ["## 4. Expected macro\n", f"The SPENVIS-generated macro must equal `mulassis_guides/expected_macros/{c}_{kind}_macro_EXPECTED.txt` line by line. That file is the reference macro of the 25 um {kind} run with only the Layer-1 thickness (`{t:.3E} um`) and the total-thickness comment changed; it differs from the 25 um macro in exactly two lines (checked by the script). The `/run/cputime` value may differ without scientific meaning.\n",
          "## 5. Expected values in the report (MLR)\n",
          "| item | expected |\n|---|---|\n| MULASSIS version | tag ml-v01-26; geant4-10-01-patch-03 (MLO header) |\n| materials | seven materials as in section 3 (Imean: SiO2 125.663 eV, Au 790 eV, Graphene 81 eV, perovskite 406.980 eV, MoS2 292.726 eV, FTO_Approx 328.193 eV) |\n| physical volumes | 8 including the world |\n"]
    for n, m, s0, d in rows:
        L.append(f"| {n} start / thickness / material | {s0:.4f} um / {d:g} um / {m} |\n")
    L += [f"| simulation scenario | QBBC; applied default cuts 10 nm; effective block as in section 3 |\n| particles fired / incident fluence | 1.00e+06 / 8.5289e+09 particles/cm2 |\n| incident position | (0.0000, 0.0000, {z_mm:.4f}) mm |\n| simulation time | of order 20-35 s (reference runs: 24-33 s); informational |\n"]
    L += ["\n## 6. Files to save (native, unedited) and screenshots\n",
          f"Save the files **immediately** after the run (SPENVIS may overwrite them), with these names, into `diagnostics/benchmark_v9_predictive/native_exports/{c}/`. Beware the Windows habit of appending a second `.txt`; if it happens, send the files as they are and tell me.\n\n"
          f"| file | content |\n|---|---|\n| `{c}_{kind}_mlr.txt` | SPENVIS MULASSIS report (`spenvis_mlr.txt`) |\n| `{c}_{kind}_mlo.txt` | SPENVIS MULASSIS output (`spenvis_mlo.txt`) |\n| `{c}_{kind}_macro.txt` | the generated macro of the run |\n",
          f"Screenshots (PNG), named `{c}_{kind}_<page>.png`: **geometry** (layer list), **source** (spectrum table with the first rows, interpolation, angular distribution, number of histories), **cuts** (global and region cuts), **analysis** (scored boundaries/layers, energy range, bins, units), and the **results** page showing the run's 'File Created' time. "
          "Also note the exact time of the run, the SPENVIS project/run name, and anything that deviated from this guide (for example a different default in a SPENVIS page).\n",
          "## 7. What I will check when you send them (nothing is compared with the predictions at this stage)\n",
          "1. MLO and MLR 'File Created' stamps agree and differ from every earlier run; 2. seven layers, thicknesses, start positions and materials; 3. densities; 4. 1.00e+06 histories and 8.5289e+09 fluence; 5. QBBC, versions; 6. the printed effective-cut block; 7. incident position and the macro's `/gps/direction 0 0 1`; "
          + ("8. six complete blocks x 100 bins, boundaries 1 and 4, angle ranges, energy range; 9. Boundary-1 forward fluence = 8.5289e9 within 1e-3 (a gross source check, not a result comparison).\n" if planar else "8. seven dose values in rad with errors; the layer areal densities; 9. that the dose MLO and the dose MLR agree.\n"),
          "If a check fails the run is excluded (not repaired) and, if the reason is a technical defect, repeated; every attempt is logged.\n",
          "## 8. After this run\n" + f"Send me the files and screenshots of {run}. I will verify them and only then give you the guide for the next run.\n"]
    text = "\n".join(L)
    for key in ("Layer-", "simulation scenario"):                # remove the blank lines that split the expected-values table
        text = re.sub(r"\|\n\n(?=\| " + key + ")", "|\n", text)
    return text


order = [("T010", "planar"), ("T010", "dose"), ("T075", "planar"), ("T075", "dose")]
for case, kind in order:
    (G / f"{case}_{kind.upper()}_GUIDE.md").write_text(guide(case, kind), encoding="utf-8")
    ref = REF_PLANAR if kind == "planar" else REF_DOSE
    (G / "expected_macros" / f"{case.lower()}_{kind}_macro_EXPECTED.txt").write_bytes(macro_for(ref, THIN[case]).encode("utf-8"))
# expected values table
rows = []
for case, t in THIN.items():
    total, lr = layer_table(t)
    for n, m, s0, d in lr:
        rows.append(dict(case=case, layer=n, material=m, start_um=s0, thickness_um=d, incident_position_mm=-total / 2 / 1000, total_thickness_um=total))
pd.DataFrame(rows).to_csv(G / "EXPECTED_GEOMETRY.csv", index=False)
# reference check: the t025 layer starts reproduce the printed report, so the formula is the one SPENVIS uses
tot25, lr25 = layer_table(25.0)
printed = re.findall(r"Layer-(\d)\s+(-?[\d.]+) u?m?\s", REF_MLR)
assert abs(lr25[0][2] - (-13.2175)) < 1e-9 and abs(lr25[1][2] - 11.7825) < 1e-9 and abs(lr25[6][2] - 12.9175) < 1e-9
README = f"""# MULASSIS simulation order and checklist (benchmark v9 predictive)

Written {now} UTC. You run the four simulations through SPENVIS; I verify each set of outputs before you start the next. Nothing is estimated and no MULASSIS result is generated by me.

| order | run | guide | expected macro |
|---|---|---|---|
| 1 | T010_PLANAR | `T010_PLANAR_GUIDE.md` | `expected_macros/t010_planar_macro_EXPECTED.txt` |
| 2 | T010_DOSE | `T010_DOSE_GUIDE.md` | `expected_macros/t010_dose_macro_EXPECTED.txt` |
| 3 | T075_PLANAR | `T075_PLANAR_GUIDE.md` | `expected_macros/t075_planar_macro_EXPECTED.txt` |
| 4 | T075_DOSE | `T075_DOSE_GUIDE.md` | `expected_macros/t075_dose_macro_EXPECTED.txt` |

Common to all: stack of seven layers (Layer-1 SiO2 10 or 75 um; Au 0.08 um; Graphene 0.025 um; ThMA2MA2Pb3I10 0.6 um; MoS2 0.03 um; FTO_Approx 0.4 um; SiO2 0.3 um), ISS AP9 one-year protons, parallel beam at normal incidence on the coverglass side, QBBC, 1 000 000 histories,
reference production-cut commands (do not alter), planar fluence at Boundaries 1 and 4 (angle ranges 0-180, 0-90, 90-180 deg; 100 log bins, 10 keV-1 GeV) or dose in rad in all seven layers.
Reference configuration: the 5, 25 and 50 um runs in `diagnostics/benchmark_v7/native_exports/` (`t025_planar_macro.txt` and `t025_dose_macro.txt` are the macro templates). Expected geometry for both cases: `EXPECTED_GEOMETRY.csv`.

## Rules
1. One run at a time; send the files and screenshots; wait for my check.
2. Use the same SPENVIS source definition as the earlier runs (open the earlier project, change only the Layer-1 thickness).
3. Save native files unedited with the names in the guide; do not rename SPENVIS output after saving; do not re-run to 'get better numbers'.
4. Tell me every deviation, however small. A run that fails a check is excluded, not repaired.
5. Do not compare the results with the CSDA predictions yourself before all four runs are verified (the acceptance criteria are already locked).
"""
(G / "README_SIMULATION_ORDER.md").write_text(README, encoding="utf-8")
print("guides written:", sorted(p.name for p in G.glob("*.md")))
