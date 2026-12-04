# Benchmark: paper_stack_skeleton

**Depends on SYNTHETIC inputs: niel_proton_GaAs_SYNTHETIC.csv, degradation_SYNTHETIC.csv.**

ILLUSTRATIVE requirement: 263.17 W (BOL 313.3 W). Convergence data: `diagnostics\benchmark_v5\paper_stack_run\benchmark_paper_stack_skeleton_20261203-000947\convergence.csv`.

- Built-in: **selected**, 100 um. 100 um passes and every thinner candidate fails. Robust to low-energy scenarios: True.
- MULASSIS: **not evaluated**. no --mulassis-dir given: no matched MULASSIS export
- **Agreement: cannot be established.** MULASSIS: not available (no --mulassis-dir given: no matched MULASSIS export)

 thickness_um  csda_power_W  csda_dd_MeV_g  csda_u_numeric_W csda_numeric_reason  csda_scenario_min_W  csda_scenario_max_W  csda_power_tail_counted_W  csda_margin_W csda_status csda_reason csda_status_by_scenario
          5.0    182.330210   3.996003e+10          0.412314                               161.548798           184.449750                 164.615204     -80.839790        fail                                fail
         25.0    242.035555   1.145373e+10          1.111895                               231.847508           244.257100                 233.430626     -21.134445        fail                                fail
         50.0    260.821605   6.961829e+09          0.399251                               253.286114           262.590959                 254.719254      -2.348395        fail                                fail
        100.0    283.927833   3.185300e+09          0.610225                               277.865565           284.646497                 281.249307      20.757833        pass                                pass
        200.0    297.161371   1.520698e+09          0.201571                               295.345836           297.599458                 295.525848      33.991371        pass                                pass
