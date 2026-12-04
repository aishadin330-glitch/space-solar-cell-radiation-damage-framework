# demo_synthetic_baseline

Transport mode: csda  
Duration: 5 years, BOL power 100 W  

- Displacement damage dose: 3.600e+09 MeV/g
- TID in 'active_junctions': 1.289e+01 Gy
- Remaining Pmax: 0.8956
- EOL power: 89.56 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 3.600455e+09          1.929951e+09    4.821374                   9.436096e+06                1.502631e+09
```

## Warnings

- layer adhesive (silicone) is upstream of the active layer and uses the Bethe fallback stopping power; its accuracy below ~1 MeV is not established (register a PSTAR table)
- proton: 0.49% of the fluence and 29.4% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
