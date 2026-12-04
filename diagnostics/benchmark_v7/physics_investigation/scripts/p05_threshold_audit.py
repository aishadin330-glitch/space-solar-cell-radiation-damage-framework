"""Task 5: exact audit of the hypothetical dose-limit selection analysis.   python -I physics_investigation/scripts/p05_threshold_audit.py
Candidate set = the THREE configuration-matched dose cases (5, 25, 50 um). The 100 um MULASSIS dose run is INCOMPATIBLE (10 nm production cuts) and is not a candidate on the MULASSIS side;
a CSDA-only line for 100 um is reported separately and labelled. Rule: thickness t PASSES a hypothetical limit L (Gy per year, perovskite dose) iff dose(t) <= L (inclusive);
the selected thickness is the thinnest passing one. Exact rational arithmetic (Fraction of the decimal text) with a brute-force check at every endpoint (nextafter below / at / above)."""
import math
from decimal import Decimal
from fractions import Fraction

from common import *  # noqa: E402,F401,F403

cfg = load_cfg()
SET_CHECK = [5, 25, 50]
mc = load_mc_dose()
cs_dose = pd.read_csv(VR / "tables" / "perovskite_dose_vs_thickness.csv").set_index("thickness_um").csda_dose_Gy.to_dict()      # the v7 baseline values (51 200 points/decade)
assert all(abs(csda_run(cfg, t)["rows"][3]["dose_Gy"] / cs_dose[t] - 1) < 1e-6 for t in SET_CHECK), "baseline CSDA dose differs from the v7 table"

ref_dose = pd.read_csv(TAB / "perovskite_dose_stopping_power_whatif.csv").set_index("thickness_um").csda_reference_stopping_total_Gy.to_dict()
SET = [5, 25, 50]
F = lambda x: Fraction(Decimal(repr(float(x))))   # noqa: E731  exact value of the shortest decimal repr of the float


def selector(doses):
    def sel(L):
        ok = [t for t in SET if doses[t] <= L]
        return min(ok) if ok else None
    return sel


methods = {"CSDA (built-in)": {t: cs_dose[t] for t in SET}, "MULASSIS (configuration-matched)": {t: float(mc.loc[t, "dose_Gy"]) for t in SET},
           "CSDA with PSTAR-based reference stopping in the perovskite (what-if)": {t: ref_dose[t] for t in SET}}
sels = {k: selector(v) for k, v in methods.items()}


def intervals(doses):
    """[lo inclusive, hi exclusive) -> selected thickness (None = no candidate passes)."""
    d = sorted((doses[t], t) for t in SET)                      # ascending dose = descending thickness
    out = [(F(0), F(d[0][0]), None)]
    for i, (dv, t) in enumerate(d):
        hi = F(d[i + 1][0]) if i + 1 < len(d) else None
        out.append((F(dv), hi, t))
    # merge: with monotone dose(t) the thinnest passing thickness is the one with the largest dose <= L
    return [(lo, hi, t) for lo, hi, t in out]


rows = []
for name, doses in methods.items():
    iv = intervals(doses)
    for lo, hi, t in iv:
        rows.append(dict(method=name, limit_from_Gy_inclusive=float(lo), limit_from_exact=str(lo), limit_to_Gy_exclusive=float(hi) if hi is not None else math.inf, limit_to_exact=str(hi) if hi is not None else "inf",
                         selected_thickness_um=t if t is not None else np.nan, outcome="no configuration-matched candidate passes" if t is None else f"{t} um is the thinnest passing candidate", monotone_dose_thickness=all(doses[a] > doses[b] for a, b in zip(SET, SET[1:]))))
iv_df = pd.DataFrame(rows)
iv_df.to_csv(TAB / "threshold_intervals_exact.csv", index=False)

# brute-force verification at every endpoint
chk = []
for name, doses in methods.items():
    for t in SET:
        L = float(doses[t])
        for tag, x in (("just below", math.nextafter(L, 0)), ("at (inclusive)", L), ("just above", math.nextafter(L, math.inf))):
            got = sels[name](x)
            exp_from_table = iv_df[(iv_df.method == name) & (iv_df.limit_from_Gy_inclusive <= x) & (x < iv_df.limit_to_Gy_exclusive)].selected_thickness_um.iloc[0]
            chk.append(dict(method=name, endpoint_dose_Gy=L, endpoint_of_thickness_um=t, probe=tag, limit_probe_Gy=x, selected_by_rule=sels[name](x), selected_by_interval_table=None if np.isnan(exp_from_table) else int(exp_from_table),
                            consistent=(sels[name](x) == (None if np.isnan(exp_from_table) else int(exp_from_table)))))
chk = pd.DataFrame(chk)
chk.to_csv(TAB / "threshold_selection_brute_force_check.csv", index=False)
assert chk.consistent.all()

# agreement / disagreement windows (CSDA built-in vs MULASSIS) with exact endpoints and MC statistical error on the MULASSIS endpoints
win = []
ca, ma = methods["CSDA (built-in)"], methods["MULASSIS (configuration-matched)"]
for t in SET:
    lo, hi = F(ca[t]), F(ma[t])
    if hi > lo:
        err = float(mc.loc[t, "error_Gy"])
        win.append(dict(window=f"[{float(lo):.10g}, {float(hi):.10g}) Gy", thickness_um=t, limit_from_Gy_inclusive=float(lo), limit_to_Gy_exclusive=float(hi), width_Gy=float(hi - lo), width_pct_of_csda_dose=float((hi - lo) / lo * 100),
                        csda_selects_um=t, mulassis_selects_um=(max([s for s in SET if s > t and ma[s] <= float(lo)] or [np.nan]) if False else np.nan),
                        mc_dose_stat_error_Gy=err, width_over_mc_stat_error=float(hi - lo) / err))
win = pd.DataFrame(win)
win["note"] = ""
# what MULASSIS selects inside each window: probe at the window midpoint
for i, r in win.iterrows():
    mid = (r.limit_from_Gy_inclusive + r.limit_to_Gy_exclusive) / 2
    win.loc[i, "mulassis_selects_um"] = np.nan if sels["MULASSIS (configuration-matched)"](mid) is None else sels["MULASSIS (configuration-matched)"](mid)
    win.loc[i, "csda_selects_um"] = np.nan if sels["CSDA (built-in)"](mid) is None else sels["CSDA (built-in)"](mid)
    win.loc[i, "note"] = "MULASSIS: no configuration-matched candidate passes" if np.isnan(win.loc[i, "mulassis_selects_um"]) else ""
win.to_csv(TAB / "threshold_disagreement_windows_exact.csv", index=False)
print(win.to_string())

# the same windows if the CSDA perovskite layer used the PSTAR-based reference stopping (what-if) and the 75 Gy example
ra = methods["CSDA with PSTAR-based reference stopping in the perovskite (what-if)"]
wref = [dict(thickness_um=t, window_Gy=f"[{ra[t]:.10g}, {ma[t]:.10g})", width_Gy=ma[t] - ra[t], width_pct=(ma[t] / ra[t] - 1) * 100) for t in SET]
pd.DataFrame(wref).to_csv(TAB / "threshold_windows_with_reference_stopping_whatif.csv", index=False)
print(pd.DataFrame(wref).round(4).to_string())
ex = [dict(limit_Gy=L, csda_selects=sels["CSDA (built-in)"](L), mulassis_selects=sels["MULASSIS (configuration-matched)"](L), csda_ref_stopping_selects=sels["CSDA with PSTAR-based reference stopping in the perovskite (what-if)"](L)) for L in (20, 22.06, 23, 30, 35, 50, 75, 90, 100, 150)]
pd.DataFrame(ex).to_csv(TAB / "threshold_examples.csv", index=False)
print(pd.DataFrame(ex).to_string())

# CSDA-only line for 100 um (informative, not a comparison): CSDA would select 100 um for limits in [csda_dose(100), csda_dose(50))
pd.DataFrame([dict(statement="CSDA-only", thickness_um=100, limit_from_Gy_inclusive=cs_dose[100], limit_to_Gy_exclusive=cs_dose[50], note="CSDA alone would select 100 um in this range; there is NO validated MULASSIS 100 um dose to compare with (cut-incompatible run), so no claim is made about what MULASSIS would select there")]).to_csv(TAB / "threshold_csda_only_100um_line.csv", index=False)
