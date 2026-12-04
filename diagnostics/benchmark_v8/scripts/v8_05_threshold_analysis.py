"""Tasks 5-6: exact hypothetical dose-limit decision intervals for three models (original CSDA, alternative CSDA, MULASSIS) and the 100 um sensitivity case.
python -I scripts/v8_05_threshold_analysis.py
Rule (unchanged from phase 2): thickness t PASSES a hypothetical limit L (Gy per year, perovskite-layer dose) iff dose(t) <= L; selected thickness = thinnest passing candidate.
Intervals are [from, to): inclusive lower, exclusive upper, exact rationals of the decimal values; every breakpoint is probed one float step below / at / above.
HYPOTHETICAL limits only; no tolerance criterion and no optimum thickness is claimed. Candidate sets: primary {5, 25, 50} um (all three MULASSIS doses configuration-matched, VALIDATED) and a
sensitivity set that adds 100 um with the MULASSIS dose of the CONDITIONALLY COMPATIBLE run (provenance PASTED_SESSION_TEXT, unchanged)."""
import math
import sys
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

V8 = Path(__file__).resolve().parent.parent
TAB, FIG = V8 / "tables", V8 / "figures"
d = pd.read_csv(TAB / "v8_perovskite_dose_comparison.csv").set_index("thickness_um")
MODELS = {"original CSDA": "baseline_Gy", "alternative CSDA (Bragg PSTAR)": "alt_bragg_pstar_Gy", "MULASSIS": "mulassis_Gy",
          "alt envelope low (S x (1 - r))": "alt_low_Gy", "alt envelope high (S x (1 + r))": "alt_high_Gy", "alt ICRU49 I,S variant": "alt_icru49_IS_Gy", "alt ICRU49 elemental variant": "alt_icru49_all_Gy"}
SETS = {"primary {5, 25, 50} um": [5, 25, 50], "sensitivity {5, 25, 50, 100} um (100 um MULASSIS dose: CONDITIONALLY COMPATIBLE)": [5, 25, 50, 100]}


def F(x):
    return Fraction(Decimal(repr(float(x))))


def doses(model, ts):
    return {t: float(d.loc[t, MODELS[model]]) for t in ts}


def select(dv, L):
    ok = [t for t, v in dv.items() if v <= L]
    return min(ok) if ok else None


def intervals(dv):
    pts = sorted({F(v) for v in dv.values()})
    edges = [F(0)] + pts
    out = []
    for i, lo in enumerate(edges):
        hi = edges[i + 1] if i + 1 < len(edges) else None
        out.append((lo, hi, select(dv, float(lo) if lo > 0 else 0.0) if lo > 0 else None))
    return out


iv_rows, chk_rows = [], []
for sname, ts in SETS.items():
    for m in MODELS:
        dv = doses(m, ts)
        for lo, hi, sel in intervals(dv):
            iv_rows.append(dict(candidate_set=sname, model=m, limit_from_Gy_inclusive=float(lo), limit_from_exact=str(lo), limit_to_Gy_exclusive=float(hi) if hi is not None else math.inf, limit_to_exact=str(hi) if hi is not None else "inf",
                                selected_thickness_um=sel if sel is not None else np.nan, outcome="no candidate in this set passes" if sel is None else f"{sel} um"))
        for t, v in dv.items():
            for tag, x in (("just below", math.nextafter(v, 0)), ("at (inclusive)", v), ("just above", math.nextafter(v, math.inf))):
                row = [r for r in iv_rows if r["candidate_set"] == sname and r["model"] == m and r["limit_from_Gy_inclusive"] <= x < r["limit_to_Gy_exclusive"]][0]
                got = select(dv, x)
                chk_rows.append(dict(candidate_set=sname, model=m, endpoint_dose_Gy=v, probe=tag, probe_limit_Gy=x, selected_by_rule=got, selected_by_table=None if np.isnan(row["selected_thickness_um"]) else int(row["selected_thickness_um"]),
                                     consistent=(got == (None if np.isnan(row["selected_thickness_um"]) else int(row["selected_thickness_um"])))))
iv = pd.DataFrame(iv_rows)
iv.to_csv(TAB / "v8_threshold_intervals_exact.csv", index=False)
chk = pd.DataFrame(chk_rows)
chk.to_csv(TAB / "v8_threshold_brute_force_check.csv", index=False)
assert chk.consistent.all()


def windows(dA, dB):
    """limit ranges over which the selections of A and B differ: breakpoints = union of both dose sets"""
    pts = sorted({F(v) for v in list(dA.values()) + list(dB.values())})
    edges = [F(0)] + pts
    out = []
    for i, lo in enumerate(edges):
        hi = edges[i + 1] if i + 1 < len(edges) else None
        x = float(lo)
        a, b = select(dA, x), select(dB, x)
        out.append((lo, hi, a, b))
    return out


PAIRS = [("original CSDA", "MULASSIS"), ("alternative CSDA (Bragg PSTAR)", "MULASSIS"), ("original CSDA", "alternative CSDA (Bragg PSTAR)"),
         ("alt envelope low (S x (1 - r))", "MULASSIS"), ("alt envelope high (S x (1 + r))", "MULASSIS"), ("alt ICRU49 I,S variant", "MULASSIS"), ("alt ICRU49 elemental variant", "MULASSIS")]
wrows, summ = [], []
for sname, ts in SETS.items():
    for A, B in PAIRS:
        dA, dB = doses(A, ts), doses(B, ts)
        tot, n = Fraction(0), 0
        for lo, hi, a, b in windows(dA, dB):
            if a != b:
                n += 1
                width = (hi - lo) if hi is not None else None
                if hi is not None:
                    tot += width
                wrows.append(dict(candidate_set=sname, model_A=A, model_B=B, limit_from_Gy_inclusive=float(lo), limit_to_Gy_exclusive=float(hi) if hi is not None else math.inf, width_Gy=float(width) if width is not None else math.inf,
                                  A_selects_um=np.nan if a is None else a, B_selects_um=np.nan if b is None else b, A_outcome="none passes" if a is None else f"{a} um", B_outcome="none passes" if b is None else f"{b} um"))
        span = float(max(max(dA.values()), max(dB.values())))
        summ.append(dict(candidate_set=sname, model_A=A, model_B=B, n_disagreement_windows=n, total_width_Gy=float(tot), total_width_as_pct_of_largest_dose=100 * float(tot) / span, largest_dose_Gy=span))
w, s = pd.DataFrame(wrows), pd.DataFrame(summ)
w.to_csv(TAB / "v8_threshold_disagreement_windows.csv", index=False)
s.to_csv(TAB / "v8_threshold_disagreement_summary.csv", index=False)
# before / after the stopping-power improvement (vs MULASSIS), primary set
b_ = s[(s.candidate_set.str.startswith("primary")) & (s.model_A == "original CSDA") & (s.model_B == "MULASSIS")].iloc[0]
a_ = s[(s.candidate_set.str.startswith("primary")) & (s.model_A == "alternative CSDA (Bragg PSTAR)") & (s.model_B == "MULASSIS")].iloc[0]
print("primary: total disagreement width before", round(b_.total_width_Gy, 3), "after", round(a_.total_width_Gy, 3))
ex = []
for L in (20, 22.06, 24.0, 30, 35, 37.5, 50, 75, 90, 100, 150):
    row = dict(limit_Gy=L)
    for m in ("original CSDA", "alternative CSDA (Bragg PSTAR)", "MULASSIS"):
        for sname, ts in SETS.items():
            sel = select(doses(m, ts), L)
            row[f"{m} | {'primary' if sname.startswith('primary') else 'sens. +100um'}"] = "none passes" if sel is None else f"{sel} um"
    ex.append(row)
pd.DataFrame(ex).to_csv(TAB / "v8_threshold_examples.csv", index=False)
pd.set_option("display.width", 250)
print(w[w.candidate_set.str.startswith("primary")].round(6).to_string())
print(s.round(4).to_string())
print(pd.DataFrame(ex).to_string())

# figure: selected thickness vs hypothetical limit for the three models (primary set), disagreement shading
fig, ax = plt.subplots(figsize=(8.2, 4.6))
NONE, XLO, XHI = 250.0, 10.0, 150.0
ts = SETS["primary {5, 25, 50} um"]
sty = {"original CSDA": ("C3", "-", 1.8), "alternative CSDA (Bragg PSTAR)": ("C0", "-", 1.8), "MULASSIS": ("k", "--", 1.8)}
for lo, hi, a, b in windows(doses("original CSDA", ts), doses("MULASSIS", ts)):
    if a != b and hi is not None:
        ax.axvspan(max(float(lo), XLO), min(float(hi), XHI), color="C3", alpha=0.10, lw=0)
for lo, hi, a, b in windows(doses("alternative CSDA (Bragg PSTAR)", ts), doses("MULASSIS", ts)):
    if a != b and hi is not None:
        ax.axvspan(max(float(lo), XLO), min(float(hi), XHI), color="C0", alpha=0.25, lw=0)
for m, (c, ls, lw_) in sty.items():
    first = True
    for lo, hi, sel in intervals(doses(m, ts)):
        x0, x1 = max(float(lo), XLO), min(float(hi) if hi is not None else XHI, XHI)
        if x1 > x0:
            ax.hlines(NONE if sel is None else sel, x0, x1, color=c, ls=ls, lw=lw_, label=m if first else None)
            first = False
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_yticks([5, 25, 50, NONE], ["5", "25", "50", "none passes"])
ax.set(xlim=(XLO, XHI), ylim=(3.5, 330), xlabel="HYPOTHETICAL perovskite dose limit (Gy per year)", ylabel="thinnest tested thickness meeting the limit (um)",
       title="Selected coverglass thickness vs an assumed dose limit (no justified criterion exists)")
ax.title.set_fontsize(9)
fig.text(0.5, -0.03, "Shading: limits where the model selects a different tested thickness than MULASSIS (red: original CSDA, blue: alternative CSDA). Hypothetical limits, not tolerances; set {5, 25, 50} um.", fontsize=7, ha="center")
ax.legend(fontsize=8, loc="upper right")
for ext, kw in (("png", dict(dpi=300)), ("pdf", {}), ("svg", {})):
    fig.savefig(FIG / f"v8_fig08_threshold_selection.{ext}", bbox_inches="tight", **kw)
