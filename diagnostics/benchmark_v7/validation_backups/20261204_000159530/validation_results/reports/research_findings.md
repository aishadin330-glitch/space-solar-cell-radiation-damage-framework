# Can CSDA select the coverglass thickness?

The minimum tested thickness is unresolved. There is no justified dose, displacement-damage or power-retention criterion for this cell. A continuous optimum cannot be inferred from four Monte Carlo thickness cases.

At 50 µm, MULASSIS differs from CSDA by -2.06% in integrated forward fluence, -43.5% below 0.1 MeV, and -12.8% in displacement damage dose (provisional).

At 100 µm, MULASSIS differs from CSDA by -1.72% in integrated forward fluence, -41.8% below 0.1 MeV, and -8.8% in displacement damage dose (provisional).

Under the illustrative 75 Gy limit, the minimum among the 5, 25 and 50 µm cases is 5 µm for CSDA and 25 µm for MULASSIS. This limit has no qualification basis for the cell.

## Forward proton fluence at boundary 4

The repository contains native absorber dose scores at 5, 25 and 50 µm. The table below lists each scored planar comparison. Values with pasted provenance remain provisional.

| thickness_um | mc_value | mc_stat_error | csda_value | delta_pct | mc_classification |
|---|---|---|---|---|---|
| 50 | 2.501e+09 | 4.618e+06 | 2.554e+09 | -2.064 | PROVISIONAL |
| 100 | 1.706e+09 | 3.814e+06 | 1.736e+09 | -1.72 | PROVISIONAL |

Fluence is in particles/cmÂ² for the mission year. All percentage differences use CSDA as the denominator. The regional differences below show why integrated agreement alone is insufficient for a shielding decision.

| thickness_um | region_lo_MeV | region_hi_MeV | delta_total_pct | share_of_csda_total_pct |
|---|---|---|---|---|
| 50 | 0.01 | 0.1 | -43.52 | 0.9852 |
| 50 | 0.1 | 1 | -4.951 | 13.2 |
| 50 | 1 | 3 | -2.921 | 31.28 |
| 50 | 3 | 5 | -1.246 | 16.01 |
| 50 | 5 | 10 | 0.02125 | 15.16 |
| 50 | 10 | 30 | -0.03397 | 11.14 |
| 50 | 30 | 100 | 1.107 | 7.366 |
| 50 | 100 | 1000 | 1.027 | 4.866 |
| 100 | 0.01 | 0.1 | -41.75 | 0.448 |
| 100 | 0.1 | 1 | -4.235 | 7.063 |
| 100 | 1 | 3 | -3.002 | 24.9 |
| 100 | 3 | 5 | -2.141 | 16.11 |
| 100 | 5 | 10 | -0.3455 | 17.86 |
| 100 | 10 | 30 | -0.179 | 15.67 |
| 100 | 30 | 100 | 0.02963 | 10.79 |
| 100 | 100 | 1000 | -0.7642 | 7.153 |

## Perovskite absorbed dose

| thickness_um | mc_value | mc_stat_error | csda_value | delta_pct | mc_classification |
|---|---|---|---|---|---|
| 5 | 100.1 | 0.1321 | 68.78 | 45.52 | PROVISIONAL |
| 25 | 37.86 | 0.07809 | 32.51 | 16.43 | PROVISIONAL |
| 50 | 24.59 | 0.06127 | 22.06 | 11.49 | VALIDATED |
| 100 | 12.82 | 0.04295 | 12.15 | 5.536 | INCOMPATIBLE |

Dose and its Monte Carlo statistical error are in Gy. The model differences can change which tested thickness passes a hypothetical dose limit. Each disagreement interval includes the lower endpoint and excludes the upper endpoint, before rounding.

| thickness_um | disagreement_window_Gy |
|---|---|
| 5 | 68.78 - 100.08 |
| 25 | 32.51 - 37.86 |
| 50 | 22.06 - 24.59 |
| 100 | 12.15 - 12.83 |

## Displacement damage dose

| thickness_um | value | stat_error | delta_pct | classification |
|---|---|---|---|---|
| 50 | 5.978e+07 | 2.21e+05 | -12.8 | PROVISIONAL |
| 100 | 2.791e+07 | 1.308e+05 | -8.824 | PROVISIONAL |

DDD is in MeV/g, calculated from the forward planar spectrum with the existing perovskite SR-NIEL total_srim scenario. The other three scenarios are in tables/ddd_summary.csv.

CSDA can describe the broad attenuation trend. The dose and damage comparisons do not establish that it selects the same acceptable coverglass as MULASSIS.
