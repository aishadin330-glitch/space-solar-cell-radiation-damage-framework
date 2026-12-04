# demo_synthetic_baseline

Transport mode: csda  
Duration: 5 years, BOL power 100 W  

- Displacement damage dose: 1.774e+09 MeV/g
- TID in 'active_junctions': 7.951e+00 Gy
- Remaining Pmax: 0.9423
- EOL power: 94.23 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 1.773877e+09          1.423638e+09    6.392952                   2.689817e+06                4.283342e+08
```

## Warnings

- proton: 0.19% of the fluence and 19.5% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
