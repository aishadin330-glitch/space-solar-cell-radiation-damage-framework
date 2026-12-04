# paper_stack_skeleton

Transport mode: csda  
Duration: 1 years, BOL power 313.3 W  

- Displacement damage dose: 3.996e+10 MeV/g
- Total deposited dose in 'perovskite' (all kinetic energy lost by primary protons, deposited locally): 6.878e+01 Gy; electronic share 6.878e+01 Gy
- Remaining Pmax: 0.5820
- EOL power: 182.33 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 3.996003e+10          5.936121e+09    0.452287                   9.924623e+07                1.580426e+10
```

## Warnings

- proton: 1.64% of the fluence and 28.3% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
