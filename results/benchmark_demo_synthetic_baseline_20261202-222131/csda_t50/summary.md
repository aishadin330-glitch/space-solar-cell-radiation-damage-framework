# demo_synthetic_baseline

Transport mode: csda  
Duration: 5 years, BOL power 100 W  

- Displacement damage dose: 1.324e+10 MeV/g
- TID in 'active_junctions': 3.594e+01 Gy
- Remaining Pmax: 0.7526
- EOL power: 75.26 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 1.323579e+10          3.826744e+09    2.479411                   5.671912e+07                9.032117e+09
```

## Warnings

- proton: 1.46% of the fluence and 40.6% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
