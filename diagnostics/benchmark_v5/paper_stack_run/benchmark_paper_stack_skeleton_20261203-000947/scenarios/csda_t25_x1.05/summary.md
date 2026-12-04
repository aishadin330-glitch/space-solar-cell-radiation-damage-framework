# paper_stack_skeleton

Transport mode: csda  
Duration: 1 years, BOL power 313.3 W  

- Displacement damage dose: 1.088e+10 MeV/g
- Total deposited dose in 'perovskite' (all kinetic energy lost by primary protons, deposited locally): 3.164e+01 Gy; electronic share 3.164e+01 Gy
- Remaining Pmax: 0.7796
- EOL power: 244.26 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 1.087987e+10          3.321587e+09    1.394075                   1.552343e+07                2.471996e+09
```

## Warnings

- proton: 0.47% of the fluence and 18.5% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
