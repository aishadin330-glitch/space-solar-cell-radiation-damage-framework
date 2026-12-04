"""Reproduce the paper's undamaged cell in SCAPS-1D and compare with every published number that Table 1 and the text allow, then show how the missing inputs move the result.
Run:  python diagnostics/scaps_v1/baseline.py      (about 3 minutes; SCAPS runs headless in a private working copy)
Writes baseline_comparison.csv, missing_parameter_sensitivity.csv, input_sources.csv, scaps_defs/*.def in this folder."""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent))
sys.path.insert(0, str(HERE))
import cell_inputs as ci  # noqa: E402
from src import scaps_link as sl  # noqa: E402

WORK = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "_scaps_work"
exe = sl.prepare_scaps_copy(WORK)
(HERE / "scaps_defs").mkdir(exist_ok=True)


def run(tag, nm=450, nt=5e16, na=1e16, interface_n=None, alpha0=None, s_cm_s=None, temperature=None, rs=None, rsh=None):
    layers, ifs = ci.stack(nm, nt, na, interface_n, alpha0)
    back, front = ci.contacts(s_cm_s)
    text = sl.build_def(layers, ifs, back, front)
    (WORK / "def" / f"{tag}.def").write_text(text, encoding="latin-1", newline="")
    (HERE / "scaps_defs" / f"{tag}.def").write_text(text, encoding="latin-1", newline="")
    scr = sl.iv_script(f"{tag}.def", tag, rs=ci.PAPER["Rs_ohm_cm2"] if rs is None else rs, rsh=ci.PAPER["Rsh_ohm_cm2"] if rsh is None else rsh,
                       temperature=ci.PAPER["T_K"] if temperature is None else temperature)
    (WORK / "script" / f"{tag}.script").write_text(scr, encoding="latin-1")
    sl.run_scaps(exe, WORK / "script" / f"{tag}.script", WORK, [f"results/{tag}_base.iv"], timeout=240)
    return sl.read_iv(WORK / "results" / f"{tag}_base.iv")


# published checkpoints (None = not stated in the text). source: TX sec. 3 of Kareem & Thaban 2025
CASES = [
    ("pre-optimised, Table 1 as given (450 nm, NT 5e16)", dict(nm=450, nt=5e16), dict(pce=5.17, voc=1.24, jsc=None, ff=None), "text: 'poor PV performance with 5.17 % PCE', Voc 1.24 V"),
    ("NT = 1e14 cm-3 (450 nm)", dict(nm=450, nt=1e14), dict(pce=17.37, voc=1.32, jsc=27.61, ff=64.4), "text: 'optimal defect density 1e14: PCE 17.37 %, Jsc 27.61, Voc 1.32, FF 64.4 %'"),
    ("thickness 300 nm (NT 1e14)", dict(nm=300, nt=1e14), dict(pce=14.72, voc=None, jsc=24.8, ff=61.0), "text: Jsc 24.8 and FF 61 % at 300 nm, PCE 14.72 %"),
    ("thickness 600 nm (NT 1e14)", dict(nm=600, nt=1e14), dict(pce=18.63, voc=None, jsc=None, ff=None), "text: PCE 18.63 % at 600 nm and NA 1e16"),
    ("thickness 700 nm (NT 1e14)", dict(nm=700, nt=1e14), dict(pce=None, voc=None, jsc=29.79, ff=65.0), "text: Jsc 29.79 and FF 65 % at 700 nm"),
    ("600 nm, NA 1e15", dict(nm=600, nt=1e14, na=1e15), dict(pce=None, voc=1.325, jsc=29.22, ff=None), "text: Jsc 29.22, Voc 1.325 at NA 1e15"),
    ("600 nm, NA 1e19", dict(nm=600, nt=1e14, na=1e19), dict(pce=None, voc=1.435, jsc=21.68, ff=None), "text: Jsc 21.68, Voc 1.435 at NA 1e19"),
]
rows = []
for i, (name, kw, pub, src) in enumerate(CASES):
    r = run(f"b{i}", **kw)
    rows.append({"case": name, "inputs": str(kw), "published_PCE_pct": pub["pce"], "scaps_PCE_pct": r["eta_pct"], "published_Voc_V": pub["voc"], "scaps_Voc_V": r["Voc_V"],
                 "published_Jsc_mA_cm2": pub["jsc"], "scaps_Jsc_mA_cm2": r["Jsc_mA_cm2"], "published_FF_pct": pub["ff"], "scaps_FF_pct": 100 * r["FF"], "published_source": src})
    print(name, {k: round(v, 3) for k, v in r.items()})
base = pd.DataFrame(rows)
base.to_csv(HERE / "baseline_comparison.csv", index=False)

# the paper's optimised cell (23.03 %, Voc 1.392, Jsc 29.35, FF 76.64 %) depends on SI Table S2 (not available): not reproduced, only bracketed
sens = []
ref = run("s0", nm=450, nt=1e14)
sens.append({"input_varied": "none (reference: 450 nm, NT 1e14)", "value": "-", **{k: ref[k] for k in ("eta_pct", "Voc_V", "Jsc_mA_cm2")}, "FF_pct": 100 * ref["FF"]})
for k, (label, kw, vals) in enumerate([("interface defect density cm-2 (Table S1 missing)", "interface_n", [1e8, 1e12]), ("absorption alpha0 cm-1 (measured curves missing)", "alpha0", [5e4, 2e5]),
                                       ("contact recombination velocity cm/s (not stated)", "s_cm_s", [1e5]), ("temperature K (27 C vs the 290 K of Fig. 4a)", "temperature", [290]),
                                       ("series resistance ohm cm2 (optimised value in Table S2)", "rs", [2.0]), ("shunt resistance ohm cm2 (optimised value in Table S2)", "rsh", [1e5])]):
    for v in vals:
        r = run(f"s{k}_{v:g}".replace("+", ""), nm=450, nt=1e14, **{kw: v})
        sens.append({"input_varied": label, "value": v, **{k2: r[k2] for k2 in ("eta_pct", "Voc_V", "Jsc_mA_cm2")}, "FF_pct": 100 * r["FF"]})
        print(label, v, round(r["eta_pct"], 3))
pd.DataFrame(sens).to_csv(HERE / "missing_parameter_sensitivity.csv", index=False)
pd.DataFrame(ci.SOURCES, columns=["input", "source", "note"]).to_csv(HERE / "input_sources.csv", index=False)
print("done")
