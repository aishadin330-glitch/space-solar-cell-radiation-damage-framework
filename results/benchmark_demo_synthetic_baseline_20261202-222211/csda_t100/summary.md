# demo_synthetic_baseline

Transport mode: csda  
Duration: 5 years, BOL power 100 W  

- Displacement damage dose: 6.627e+09 MeV/g
- TID in 'active_junctions': 2.165e+01 Gy
- Remaining Pmax: 0.8381
- EOL power: 83.81 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 6.627041e+09          2.697065e+09     3.52279                   1.695893e+07                2.700589e+09
```

## Warnings

- proton: 0.62% of the fluence and 29.0% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
