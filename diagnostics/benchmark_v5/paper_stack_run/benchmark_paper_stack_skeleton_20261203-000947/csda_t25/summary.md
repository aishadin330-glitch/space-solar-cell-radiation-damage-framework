# paper_stack_skeleton

Transport mode: csda  
Duration: 1 years, BOL power 313.3 W  

- Displacement damage dose: 1.145e+10 MeV/g
- Total deposited dose in 'perovskite' (all kinetic energy lost by primary protons, deposited locally): 3.251e+01 Gy; electronic share 3.251e+01 Gy
- Remaining Pmax: 0.7725
- EOL power: 242.04 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 1.145373e+10          3.390217e+09    1.350618                   1.584546e+07                2.523276e+09
```

## Warnings

- proton: 0.47% of the fluence and 18.1% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
