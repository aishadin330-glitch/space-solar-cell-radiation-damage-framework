"""SCAPS power response of the benchmark cell to ADDED bulk traps in the absorber: Pmax(N_T0 + N_add) / Pmax(N_T0), for two baselines and three trap assumptions.
Baselines: 'documented' = inputs from Table 1 / the text (600 nm, N_T0 1e14, NA 1e16, interface 1e10 cm-2, alpha0 1e5, Rsh 1e3); 'calibrated' = the point of
calibration_grid.csv whose efficiency is closest to the paper's published 600 nm value 18.63 % (a surrogate, NOT a reproduction of the 23.03 % optimised cell). Trap assumptions (all neutral, single level, in the 2DRP bulk; the radiation traps share the
level and cross-section of the existing bulk traps because SCAPS holds one level per defect here): 'paper' sigma 1e-17 cm2 at 0.6 eV above Ev (Kareem & Thaban); 'sigma1e-15' at 0.6 eV;
'midgap_sigma1e-15' at 0.795 eV (mid-gap of 1.59 eV). Writes response_<baseline>_<trap>.csv. Run:  python diagnostics/scaps_v1/response_curve.py [scaps working copy] [only baseline name]   (~10 minutes)"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent))
sys.path.insert(0, str(HERE))
import cell_inputs as ci  # noqa: E402
from src import scaps_link as sl  # noqa: E402

WORK = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "_scaps_work_resp"
N_ADD = [0.0] + [float(x) for x in np.logspace(11, 17, 13)]
TRAPS = {"paper": dict(sigma=1e-17, et=0.6), "sigma1e-15": dict(sigma=1e-15, et=0.6), "midgap_sigma1e-15": dict(sigma=1e-15, et=0.795)}


def baselines():
    out = {"documented": dict(nt0=1e14, iface=1e10, a0=1e5, rsh=1e3)}
    f = HERE / "calibration_grid.csv"
    if f.exists():
        g = pd.read_csv(f)
        b = g.iloc[(g.eta_pct - 18.63).abs().argsort()].iloc[0]          # the paper's published 600 nm / NA 1e16 efficiency (18.63 %); the 23.03 % optimum needs the missing SI Table S2
        out["calibrated"] = dict(nt0=float(b.nt_bulk_cm3), iface=float(b.interface_N_cm2), a0=float(b.alpha0_cm), rsh=float(b.rsh_ohm_cm2))
    return out


def main():
    exe = sl.prepare_scaps_copy(WORK)
    for bname, b in baselines().items():
        if len(sys.argv) > 2 and bname != sys.argv[2]:
            continue
        for tname, tr in TRAPS.items():
            prefix = f"{bname}_{tname}"
            layers, ifs = ci.stack(600, b["nt0"], 1e16, b["iface"], b["a0"], trap_sigma=tr["sigma"], trap_et=tr["et"])
            back, front = ci.contacts()
            (WORK / "def" / f"{prefix}.def").write_text(sl.build_def(layers, ifs, back, front), encoding="latin-1", newline="")
            dens = [(f"n{k}", b["nt0"] + n) for k, n in enumerate(N_ADD)]
            rows = []
            for (tag, nt), n in zip(dens, N_ADD):          # ONE SCAPS session per density: later `set` commands in a session are silently ignored
                (WORK / "script" / f"{prefix}_{tag}.script").write_text(
                    sl.iv_script(f"{prefix}.def", prefix, [(tag, nt)], rs=ci.PAPER["Rs_ohm_cm2"], rsh=b["rsh"], temperature=ci.PAPER["T_K"]), encoding="latin-1")
                sl.run_scaps(exe, WORK / "script" / f"{prefix}_{tag}.script", WORK, [f"results/{prefix}_{tag}.iv"], timeout=300)
                r = sl.read_iv(WORK / "results" / f"{prefix}_{tag}.iv")
                rows.append({"baseline": bname, "trap": tname, "n_add_cm3": n, "nt_total_cm3": nt, **r})
            df = pd.DataFrame(rows)
            df["pmax_ratio"] = df.Pmax_mW_cm2 / df.Pmax_mW_cm2.iloc[0]
            df.to_csv(HERE / f"response_{prefix}.csv", index=False)
            print(prefix, "eta0 %.2f %%; ratio at N_add 1e13 / 1e15 / 1e17: %.4f / %.4f / %.4f" % (df.eta_pct.iloc[0], *(float(np.interp(np.log10(x), np.log10(df.n_add_cm3[1:]), df.pmax_ratio[1:])) for x in (1e13, 1e15, 1e17))), flush=True)


if __name__ == "__main__":
    main()
