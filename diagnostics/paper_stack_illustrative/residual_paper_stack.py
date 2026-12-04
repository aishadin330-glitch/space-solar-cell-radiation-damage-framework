import sys, tempfile, pathlib; sys.path.insert(0, ".")
import numpy as np, pandas as pd
from src import config
from src.run_pipeline import run
tmp = pathlib.Path(tempfile.mkdtemp()); rows = []
for t in (5, 100):            # the paper's two cases bracket the range of thicknesses
    for ppd in (6400, 12800):
        for bpd in (20, 40, 80):
            c = config.load("paper_stack.yaml"); c["cell"]["layers"][0]["thickness_um"] = t
            c["spectrum"]["bins_per_decade"] = bpd; c["transport"]["points_per_decade"] = ppd
            r = run(c, tmp / f"{t}_{bpd}_{ppd}"); rows.append(dict(glass_um=t, bpd=bpd, ppd=ppd, dd=r["dd_MeV_g"], eol_W=r["eol_power_W"]))
d = pd.DataFrame(rows); d.to_csv("diagnostics/paper_stack_illustrative/residual_paper_stack.csv", index=False)
print(d.to_string())
for t, g in d.groupby("glass_um"): print(f"glass {t} um: EOL span {np.ptp(g.eol_W):.3f} W (half-span {np.ptp(g.eol_W)/2:.3f}), Dd span {100*np.ptp(g.dd)/g.dd.mean():.1f}%")
