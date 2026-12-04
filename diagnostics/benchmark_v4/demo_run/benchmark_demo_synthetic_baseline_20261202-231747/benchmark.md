# Benchmark: demo_synthetic_baseline

**Depends on SYNTHETIC inputs: niel_proton_GaAs_SYNTHETIC.csv, degradation_SYNTHETIC.csv.**

ILLUSTRATIVE requirement: 84.0 W (BOL 100 W). Convergence data: `diagnostics\benchmark_v4\demo_run\benchmark_demo_synthetic_baseline_20261202-231747\convergence.csv`.

- Built-in: **selected**, 150 um. 150 um passes and every thinner candidate fails. Robust to low-energy scenarios: True.
- MULASSIS: **not evaluated**. no --mulassis-dir given: no matched MULASSIS export
- **Agreement: cannot be established.** MULASSIS: not available (no --mulassis-dir given: no matched MULASSIS export)

 thickness_um  csda_power_W  csda_dd_MeV_g  csda_u_numeric_W csda_numeric_reason  csda_scenario_min_W  csda_scenario_max_W  csda_power_tail_counted_W  csda_margin_W csda_status csda_reason csda_status_by_scenario
         50.0     72.568114   1.608631e+10          1.101522                                65.011703            73.892020                  65.620107     -11.431886        fail                                fail
        100.0     83.143741   7.026970e+09          0.420181                                78.872206            83.409267                  79.364395      -0.856259        fail                                fail
        150.0     87.764869   4.425397e+09          0.348522                                84.800321            88.165502                  85.199548       3.764869        pass                                pass
        200.0     90.362358   3.282913e+09          0.251653                                86.525522            91.359845                  87.263327       6.362358        pass                                pass
