# demo_synthetic_baseline

Transport mode: csda  
Duration: 5 years, BOL power 100 W  

- Displacement damage dose: 4.226e+09 MeV/g
- TID in 'active_junctions': 1.557e+01 Gy
- Remaining Pmax: 0.8817
- EOL power: 88.17 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 4.226186e+09          2.161999e+09    4.359231                   1.006496e+07                1.602773e+09
```

## Warnings

- layer adhesive (silicone) is upstream of the active layer and uses the Bethe fallback stopping power; its accuracy below ~1 MeV is not established (register a PSTAR table)
- proton: 0.46% of the fluence and 27.5% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
