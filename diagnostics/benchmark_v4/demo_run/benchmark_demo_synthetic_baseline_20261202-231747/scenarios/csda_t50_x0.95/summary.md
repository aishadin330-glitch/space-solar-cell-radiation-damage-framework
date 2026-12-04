# demo_synthetic_baseline

Transport mode: csda  
Duration: 5 years, BOL power 100 W  

- Displacement damage dose: 1.678e+10 MeV/g
- TID in 'active_junctions': 3.908e+01 Gy
- Remaining Pmax: 0.7198
- EOL power: 71.98 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 1.678241e+10          4.102238e+09    2.333953                   6.021801e+07                9.589290e+09
```

## Warnings

- layer adhesive (silicone) is upstream of the active layer and uses the Bethe fallback stopping power; its accuracy below ~1 MeV is not established (register a PSTAR table)
- proton: 1.45% of the fluence and 36.4% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
