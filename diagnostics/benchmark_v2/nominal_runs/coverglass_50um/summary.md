# paper_stack_skeleton

Transport mode: csda  
Duration: 1 years, BOL power 313.3 W  

- Displacement damage dose: 1.055e+10 MeV/g
- TID in 'perovskite': 2.148e+01 Gy
- Remaining Pmax: 0.7838
- EOL power: 245.57 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 1.055432e+10          2.544448e+09    2.068135                   3.742174e+07                5.959146e+09
```

## Warnings

- proton: 1.45% of the fluence and 36.1% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
