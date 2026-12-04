# demo_synthetic_baseline

Transport mode: csda  
Duration: 5 years, BOL power 100 W  

- Displacement damage dose: 4.194e+09 MeV/g
- TID in 'active_junctions': 1.537e+01 Gy
- Remaining Pmax: 0.8823
- EOL power: 88.23 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 4.193542e+09          2.151107e+09    4.384403                   8.562584e+06                1.363531e+09
```

## Warnings

- proton: 0.40% of the fluence and 24.5% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
