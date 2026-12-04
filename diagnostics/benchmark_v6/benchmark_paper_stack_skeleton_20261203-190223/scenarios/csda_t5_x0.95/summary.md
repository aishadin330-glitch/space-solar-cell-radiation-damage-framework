# paper_stack_skeleton

Transport mode: csda  
Duration: 1 years, BOL power 313.3 W  

- Displacement damage dose: 4.125e+10 MeV/g
- Total deposited dose in 'perovskite' (all kinetic energy lost by primary protons, deposited locally): 6.998e+01 Gy; electronic share 6.998e+01 Gy
- Remaining Pmax: 0.5766
- EOL power: 180.64 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 4.125275e+10          6.021923e+09    0.435672                   1.110688e+08                1.768692e+10
```

## Warnings

- proton: 1.81% of the fluence and 30.0% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
