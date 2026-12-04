# paper_stack_skeleton

Transport mode: csda  
Duration: 1 years, BOL power 313.3 W  

- Displacement damage dose: 4.191e+09 MeV/g
- TID in 'perovskite': 1.175e+01 Gy
- Remaining Pmax: 0.8824
- EOL power: 276.45 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 4.191295e+09          1.706687e+09    3.222011                   1.155659e+07                1.840304e+09
```

## Warnings

- proton: 0.67% of the fluence and 30.5% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
