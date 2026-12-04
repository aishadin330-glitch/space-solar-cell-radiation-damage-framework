"""A CALIBRATED SURROGATE of the paper's optimised cell (23.03 %, Voc 1.392 V, Jsc 29.35 mA/cm2, FF 76.64 %), NOT a reproduction.
The optimised inputs are in SI Table S2, which is not available. Documented inputs (Table 1, text) are kept; only inputs the paper does not state are varied on a small grid:
perovskite bulk trap density, interface defect density, absorption constant, shunt resistance. The grid point closest to the three published numbers is the surrogate.
Run:  python diagnostics/scaps_v1/calibrate_optimised.py [scaps working copy]       (about 6 minutes)"""
import itertools
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent))
sys.path.insert(0, str(HERE))
import cell_inputs as ci  # noqa: E402
from src import scaps_link as sl  # noqa: E402

TARGET = {"Voc_V": 1.392, "Jsc_mA_cm2": 29.35, "FF_pct": 76.64, "eta_pct": 23.03}
WORK = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "_scaps_work_cal"
exe = sl.prepare_scaps_copy(WORK)
rows = []
for k, (nt, nif, a0, rsh) in enumerate(itertools.product([1e12, 1e13, 1e14], [1e6, 1e8, 1e10], [1e5, 2e5], [1e3, 1e5])):
    tag = f"c{k}"
    layers, ifs = ci.stack(600, nt, 1e16, nif, a0)
    back, front = ci.contacts()
    (WORK / "def" / f"{tag}.def").write_text(sl.build_def(layers, ifs, back, front), encoding="latin-1", newline="")
    (WORK / "script" / f"{tag}.script").write_text(sl.iv_script(f"{tag}.def", tag, rs=ci.PAPER["Rs_ohm_cm2"], rsh=rsh, temperature=ci.PAPER["T_K"]), encoding="latin-1")
    try:
        sl.run_scaps(exe, WORK / "script" / f"{tag}.script", WORK, [f"results/{tag}_base.iv"], timeout=240)
        r = sl.read_iv(WORK / "results" / f"{tag}_base.iv")
    except (TimeoutError, RuntimeError, ValueError) as e:
        print(tag, "failed:", e)
        continue
    err = ((r["Voc_V"] - 1.392) / 1.392) ** 2 + ((r["Jsc_mA_cm2"] - 29.35) / 29.35) ** 2 + ((100 * r["FF"] - 76.64) / 76.64) ** 2
    rows.append({"nt_bulk_cm3": nt, "interface_N_cm2": nif, "alpha0_cm": a0, "rsh_ohm_cm2": rsh, "Voc_V": r["Voc_V"], "Jsc_mA_cm2": r["Jsc_mA_cm2"], "FF_pct": 100 * r["FF"],
                 "eta_pct": r["eta_pct"], "misfit": err})
    print(tag, {k2: v for k2, v in rows[-1].items() if k2 in ("nt_bulk_cm3", "interface_N_cm2", "alpha0_cm", "rsh_ohm_cm2", "eta_pct", "misfit")}, flush=True)
df = pd.DataFrame(rows).sort_values("misfit")
df.to_csv(HERE / "calibration_grid.csv", index=False)
print(df.head(5).to_string(index=False))
