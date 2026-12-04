# demo_synthetic_baseline

Transport mode: csda  
Duration: 5 years, BOL power 100 W  

- Displacement damage dose: 7.027e+09 MeV/g
- TID in 'active_junctions': 2.282e+01 Gy
- Remaining Pmax: 0.8314
- EOL power: 83.14 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 7.026970e+09          2.787616e+09    3.412976                   1.736877e+07                2.765853e+09
```

## Warnings

- layer adhesive (silicone) is upstream of the active layer and uses the Bethe fallback stopping power; its accuracy below ~1 MeV is not established (register a PSTAR table)
- proton: 0.62% of the fluence and 28.2% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
