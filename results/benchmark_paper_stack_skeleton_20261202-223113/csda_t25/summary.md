# paper_stack_skeleton

Transport mode: csda  
Duration: 1 years, BOL power 313.3 W  

- Displacement damage dose: 1.915e+10 MeV/g
- TID in 'perovskite': 3.273e+01 Gy
- Remaining Pmax: 0.7003
- EOL power: 219.39 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 1.914780e+10          3.472913e+09    1.264083                   7.739074e+07                1.232393e+10
```

## Warnings

- proton: 2.18% of the fluence and 39.2% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
