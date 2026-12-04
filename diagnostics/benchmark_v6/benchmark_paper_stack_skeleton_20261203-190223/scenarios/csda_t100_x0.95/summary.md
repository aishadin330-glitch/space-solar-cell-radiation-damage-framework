# paper_stack_skeleton

Transport mode: csda  
Duration: 1 years, BOL power 313.3 W  

- Displacement damage dose: 3.482e+09 MeV/g
- Total deposited dose in 'perovskite' (all kinetic energy lost by primary protons, deposited locally): 1.272e+01 Gy; electronic share 1.272e+01 Gy
- Remaining Pmax: 0.8985
- EOL power: 281.50 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 3.481613e+09          1.788481e+09    3.076961                   3.122854e+06                4.972924e+08
```

## Warnings

- proton: 0.17% of the fluence and 12.5% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
