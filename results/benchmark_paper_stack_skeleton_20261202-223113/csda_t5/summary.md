# paper_stack_skeleton

Transport mode: csda  
Duration: 1 years, BOL power 313.3 W  

- Displacement damage dose: 1.155e+11 MeV/g
- TID in 'perovskite': 7.876e+01 Gy
- Remaining Pmax: 0.3951
- EOL power: 123.79 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 1.155376e+11          7.269926e+09    0.157688                   6.933354e+08                1.104087e+11
```

## Warnings

- proton: 8.71% of the fluence and 48.9% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
