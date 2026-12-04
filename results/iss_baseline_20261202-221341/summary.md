# iss_baseline

Transport mode: csda  
Duration: 1 years, BOL power 100 W  

- Displacement damage dose: 4.037e+09 MeV/g
- TID in 'perovskite': 1.169e+01 Gy
- Remaining Pmax: 0.8856
- EOL power: 88.56 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 4.037427e+09          1.707035e+09      3.2313                   9.902501e+06                1.576903e+09
```

## Warnings

- proton: 0.58% of the fluence and 28.1% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
