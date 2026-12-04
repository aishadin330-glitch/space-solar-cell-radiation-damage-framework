# paper_stack_skeleton

Transport mode: csda  
Duration: 1 years, BOL power 313.3 W  

- Displacement damage dose: 6.625e+09 MeV/g
- Total deposited dose in 'perovskite' (all kinetic energy lost by primary protons, deposited locally): 2.114e+01 Gy; electronic share 2.114e+01 Gy
- Remaining Pmax: 0.8381
- EOL power: 262.59 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 6.624979e+09          2.484618e+09    2.147005                   8.402797e+06                1.338086e+09
```

## Warnings

- proton: 0.34% of the fluence and 16.8% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
