# paper_stack_skeleton

Transport mode: csda  
Duration: 1 years, BOL power 313.3 W  

- Displacement damage dose: 3.185e+09 MeV/g
- Total deposited dose in 'perovskite' (all kinetic energy lost by primary protons, deposited locally): 1.215e+01 Gy; electronic share 1.215e+01 Gy
- Remaining Pmax: 0.9062
- EOL power: 283.93 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 3.185300e+09          1.735925e+09    3.175963                   2.065961e+06                3.289896e+08
```

## Warnings

- proton: 0.12% of the fluence and 9.4% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
