# paper_stack_skeleton

Transport mode: csda  
Duration: 1 years, BOL power 313.3 W  

- Displacement damage dose: 6.962e+09 MeV/g
- Total deposited dose in 'perovskite' (all kinetic energy lost by primary protons, deposited locally): 2.206e+01 Gy; electronic share 2.206e+01 Gy
- Remaining Pmax: 0.8325
- EOL power: 260.82 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 6.961829e+09          2.553453e+09    2.086075                   8.155585e+06                1.298719e+09
```

## Warnings

- proton: 0.32% of the fluence and 15.7% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
