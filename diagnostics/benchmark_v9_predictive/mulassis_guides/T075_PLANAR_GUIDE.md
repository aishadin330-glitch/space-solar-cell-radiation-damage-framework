# MULASSIS simulation guide: T075_PLANAR

Written 2026-12-03T23:18:59Z UTC (Stage A of the predictive benchmark). Part of `diagnostics/benchmark_v9_predictive`. Run **3 of 4**; order: T010_PLANAR -> T010_DOSE -> T075_PLANAR -> T075_DOSE. **Do not start the next run before the files of this one have been sent and checked. Do not compare with the CSDA predictions yet.**

## 1. Purpose
Planar proton fluence at Boundaries 1 and 4 for a 75 um SiO2 coverglass (seven-layer stack, ISS AP9 one-year protons, normal incidence), identical to the reference planar runs of 5, 25 and 50 um except for the Layer-1 thickness.

## 2. Start from the earlier SPENVIS project (important)
Open the SPENVIS MULASSIS project of the earlier planar run (for example the 25 um run), save it under a new run/project name for T075_PLANAR, and change **only the Layer-1 SiO2 thickness**. Do not retype the source spectrum: the exact table used for the 5, 25 and 50 um runs is not stored in the repository, so the safest way to keep the source identical is to reuse the source definition stored in the project. If you have to re-enter the source, use the same table file you used before, say so in your message, and it will be logged as a deviation (the check on the Boundary-1 fluence below detects only gross differences).

## 3. Parameters (must match exactly)

### Materials
| name (as in the macro) | composition string | density (g/cm3) |
|---|---|---|
| Silicon_dioxide | Si-O2 | 2.200 |
| Gold | Au | 19.300 |
| Graphene | C | 2.250 |
| MoS2 | Mo-S2 | 4.780 |
| ThMA2MA2Pb3I10 | C12-H28-N4-S2-Pb3-I10 | 1.850 |
| FTO_Approx | Sn-O2 | 3.380 |

### Geometry (planar slab, 1-D; protons enter the front face of Layer 1 at normal incidence)

| layer | material | sublayers | thickness |
|---|---|---|---|
| 1 (index 0) | Silicon_dioxide | **8** | **75 um** |
| 2 | Gold | 1 | 0.08 um |
| 3 | Graphene | 1 | 0.025 um |
| 4 | ThMA2MA2Pb3I10 | 1 | 0.6 um |
| 5 | MoS2 | 1 | 0.03 um |
| 6 | FTO_Approx | 1 | 0.4 um |
| 7 | Silicon_dioxide | 1 | 0.3 um |

Total thickness 76.435 um (0.076 mm in the macro comment). The lateral size is the SPENVIS default of the reference runs (it is not printed in the reports; do not change it). The stack is centred on z = 0, so the front surface of Layer 1 is at z = -38.2175 um.

### Source
- particle: proton only; ISS AP9 trapped protons, one year (SPENVIS project ISS_AP9AE9), user-defined/tabulated differential fluence spectrum (as in the reference source screenshot), linear interpolation, **mono-directional parallel beam, incident angle 0.0 deg (normal), full spectrum, not an isotropic source**;
- **1 000 000 primary histories**; incident position (0, 0, front surface): the report must print **(0.0000, 0.0000, -0.0382) mm** (tolerance +-0.0001 mm: see `preregistration/ERRATUM_1_incident_position.md`; the Layer-1 start in the geometry table must be -38.2175 um); incident particle fluence printed **8.5289e+09 particles/cm2**.

### Physics and production cuts (reproduce the reference setting exactly)
- scenario QBBC; macro lines:
```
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
```

Expected printed block in the MLR ('Production Cuts By Region'): `Applied default cuts: 10 nm`; Region `DefaultRegionForTheWorld` with Gamma/Electron/Positron cut length **100 um** and, under 'Cuts in Energy',
`Silicon_dioxide e- 120.07 keV`, `Gold e- 349.521 keV`, `Graphene e- 127.556 keV`, `ThMA2MA2Pb3I10 e- 88.1421 keV`, `MoS2 e- 170.292 keV`, `FTO_Approx e- 131.031 keV`; Region `region_01` 1 um and regions `layer region_01 1` ... `7` at 10 nm, **all with an empty 'Cuts in Energy' list**.
This is what the reference runs printed. It is a known property of the reference setup (the requested region cuts do not reach the layers). **Do not try to repair it.**

### Analysis
- fluence analysis, particle proton, unit cm2, **type PLANAR**, boundaries **1 and 4**, energy mode log, **100 bins, 10 keV to 1 GeV**, default angular ranges (the MLO then holds six blocks: Boundary 1 and 4 x 0-180, 0-90 and 90-180 deg).
- Do not add Boundary 5 or any other boundary; do not request dose in this run.

## 4. Expected macro

The SPENVIS-generated macro must equal `mulassis_guides/expected_macros/t075_planar_macro_EXPECTED.txt` line by line. That file is the reference macro of the 25 um planar run with only the Layer-1 thickness (`7.500E+01 um`) and the total-thickness comment changed; it differs from the 25 um macro in exactly two lines (checked by the script). The `/run/cputime` value may differ without scientific meaning.

## 5. Expected values in the report (MLR)

| item | expected |
|---|---|
| MULASSIS version | tag ml-v01-26; geant4-10-01-patch-03 (MLO header) |
| materials | seven materials as in section 3 (Imean: SiO2 125.663 eV, Au 790 eV, Graphene 81 eV, perovskite 406.980 eV, MoS2 292.726 eV, FTO_Approx 328.193 eV) |
| physical volumes | 8 including the world |
| Layer-1 start / thickness / material | -38.2175 um / 75 um / Silicon_dioxide |
| Layer-2 start / thickness / material | 36.7825 um / 0.08 um / Gold |
| Layer-3 start / thickness / material | 36.8625 um / 0.025 um / Graphene |
| Layer-4 start / thickness / material | 36.8875 um / 0.6 um / ThMA2MA2Pb3I10 |
| Layer-5 start / thickness / material | 37.4875 um / 0.03 um / MoS2 |
| Layer-6 start / thickness / material | 37.5175 um / 0.4 um / FTO_Approx |
| Layer-7 start / thickness / material | 37.9175 um / 0.3 um / Silicon_dioxide |
| simulation scenario | QBBC; applied default cuts 10 nm; effective block as in section 3 |
| particles fired / incident fluence | 1.00e+06 / 8.5289e+09 particles/cm2 |
| incident position | (0.0000, 0.0000, -0.0382) mm |
| simulation time | of order 20-35 s (reference runs: 24-33 s); informational |


## 6. Files to save (native, unedited) and screenshots

Save the files **immediately** after the run (SPENVIS may overwrite them), with these names, into `diagnostics/benchmark_v9_predictive/native_exports/t075/`. Beware the Windows habit of appending a second `.txt`; if it happens, send the files as they are and tell me.

| file | content |
|---|---|
| `t075_planar_mlr.txt` | SPENVIS MULASSIS report (`spenvis_mlr.txt`) |
| `t075_planar_mlo.txt` | SPENVIS MULASSIS output (`spenvis_mlo.txt`) |
| `t075_planar_macro.txt` | the generated macro of the run |

Screenshots (PNG), named `t075_planar_<page>.png`: **geometry** (layer list), **source** (spectrum table with the first rows, interpolation, angular distribution, number of histories), **cuts** (global and region cuts), **analysis** (scored boundaries/layers, energy range, bins, units), and the **results** page showing the run's 'File Created' time. Also note the exact time of the run, the SPENVIS project/run name, and anything that deviated from this guide (for example a different default in a SPENVIS page).

## 7. What I will check when you send them (nothing is compared with the predictions at this stage)

1. MLO and MLR 'File Created' stamps agree and differ from every earlier run; 2. seven layers, thicknesses, start positions and materials; 3. densities; 4. 1.00e+06 histories and 8.5289e+09 fluence; 5. QBBC, versions; 6. the printed effective-cut block; 7. incident position and the macro's `/gps/direction 0 0 1`; 8. six complete blocks x 100 bins, boundaries 1 and 4, angle ranges, energy range; 9. Boundary-1 forward fluence = 8.5289e9 within 1e-3 (a gross source check, not a result comparison).

If a check fails the run is excluded (not repaired) and, if the reason is a technical defect, repeated; every attempt is logged.

## 8. After this run
Send me the files and screenshots of T075_PLANAR. I will verify them and only then give you the guide for the next run.
