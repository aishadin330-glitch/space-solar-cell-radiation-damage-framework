"""EXPLORATORY (not preregistered): the additional boundaries scored by the T010_PLANAR run, used only as a supplementary consistency check of the boundary convention and of the fluence budget through the stack.
python -I scripts/b09_exploratory_boundaries.py
Not used in any acceptance criterion, outcome or claim of the primary benchmark. The frozen models are run unchanged (benchmark_v8 runner) to obtain the CSDA fluence at the entrance of each layer."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402
from b_common import *  # noqa: E402,F401,F403
import run_model as rm  # noqa: E402

bl, _ = parse_mlo_planar(read(RUNS["T010_PLANAR"]["mlo"]))
cfg = rm.load_cfg()
rows = []
for k in range(1, 9):
    f = block(bl, k, *FWD)
    tot, err = float(f["value"].sum()), float(np.sqrt((f["error"] ** 2).sum()))
    bk = float(block(bl, k, 90.0, 180.0)["value"].sum())
    if k <= 7:
        r = rm.run("baseline", 10.0, cfg, active=LAYERS[k - 1])
        entr = float(r["fluence_bin"].sum())
        after = None
    else:
        entr = float("nan")
    rows.append(dict(boundary=k, interpretation_under_the_project_convention=f"entrance surface of layer {k} ({LAYERS[k - 1]})" if k <= 7 else "rear surface (last layer + 1)", MULASSIS_forward_fluence_cm2=tot, MULASSIS_stat=err, MULASSIS_backward_fluence_cm2=bk,
                     CSDA_fluence_at_layer_entrance_cm2=entr, delta_pct_MULASSIS_vs_CSDA=100 * (tot - entr) / entr if entr == entr else np.nan, tier="EXPLORATORY (T010_PLANAR ineligible; not preregistered)"))
df = pd.DataFrame(rows)
df.to_csv(TAB / "EXPLORATORY_T010_BOUNDARY_PROFILE.csv", index=False, float_format="%.12g")
pd.set_option("display.width", 250)
print(df.round(4).to_string())
