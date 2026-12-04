# demo_synthetic_baseline

Transport mode: csda  
Duration: 5 years, BOL power 100 W  

- Displacement damage dose: 2.788e+09 MeV/g
- TID in 'active_junctions': 1.160e+01 Gy
- Remaining Pmax: 0.9146
- EOL power: 91.46 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 2.787657e+09          1.807983e+09    5.121856                   5.145647e+06                8.194078e+08
```

## Warnings

- proton: 0.28% of the fluence and 22.7% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
