# paper_stack_skeleton

Transport mode: csda  
Duration: 1 years, BOL power 313.3 W  

- Displacement damage dose: 1.939e+09 MeV/g
- TID in 'perovskite': 6.066e+00 Gy
- Remaining Pmax: 0.9369
- EOL power: 293.52 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 1.939211e+09          1.141800e+09    4.891278                   4.960113e+06                7.898628e+08
```

## Warnings

- proton: 0.43% of the fluence and 28.9% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
