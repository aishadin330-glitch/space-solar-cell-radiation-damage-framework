# paper_stack_skeleton

Transport mode: csda  
Duration: 1 years, BOL power 313.3 W  

- Displacement damage dose: 1.469e+09 MeV/g
- Total deposited dose in 'perovskite' (all kinetic energy lost by primary protons, deposited locally): 6.062e+00 Gy; electronic share 6.062e+00 Gy
- Remaining Pmax: 0.9499
- EOL power: 297.60 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 1.468776e+09          1.136366e+09    4.933706                  907207.784005                1.444664e+08
```

## Warnings

- proton: 0.08% of the fluence and 9.0% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
