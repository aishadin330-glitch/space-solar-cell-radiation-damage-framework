# demo_synthetic_baseline

Transport mode: csda  
Duration: 5 years, BOL power 100 W  

- Displacement damage dose: 4.425e+09 MeV/g
- TID in 'active_junctions': 1.614e+01 Gy
- Remaining Pmax: 0.8776
- EOL power: 87.76 W

## Damage by particle

```
particle     dd_MeV_g  shielded_fluence_cm2  cutoff_MeV  lost_outside_grid_fluence_cm2  lost_outside_grid_dd_MeV_g
  proton 4.425397e+09          2.218668e+09     4.23552                   9.048266e+06                1.440872e+09
```

## Warnings

- layer adhesive (silicone) is upstream of the active layer and uses the Bethe fallback stopping power; its accuracy below ~1 MeV is not established (register a PSTAR table)
- proton: 0.41% of the fluence and 24.6% of the Dd (NIEL clamped at the table edge) reach the active layer outside the energy grid and are not counted; lower spectrum.energy_min_MeV or decide how to treat the low-energy tail
