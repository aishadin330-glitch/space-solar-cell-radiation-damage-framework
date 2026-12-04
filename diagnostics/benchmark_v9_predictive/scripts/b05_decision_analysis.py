"""Stage B step 5: conditional shielding-decision analysis with the expanded candidate set {5, 10, 25, 50, 75} um (100 um in a separate sensitivity analysis).   python -I scripts/b05_decision_analysis.py
Rule (locked): thickness t passes a hypothetical perovskite dose limit L iff dose(t) <= L; t_min = min{t : D(t) <= L}; intervals [from, to) with exact rational endpoints; all models are compared with MULASSIS on the SAME candidate set and threshold domain.
HYPOTHETICAL limits only: no tolerance criterion and no optimum thickness is claimed."""
import math
import sys
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402
from b_common import *  # noqa: E402,F401,F403

v8 = pd.read_csv(D / "benchmark_v8" / "tables" / "v8_perovskite_dose_comparison.csv").set_index("thickness_um")
F = lambda x: Fraction(Decimal(repr(float(x))))   # noqa: E731
cmp_ = pd.read_csv(TAB / "FROZEN_PREDICTION_COMPARISON.csv")
cls = load_cls()
assert cls.loc["T010_DOSE", "eligibility_for_primary_analysis"].startswith("ELIGIBLE") and cls.loc["T075_DOSE", "eligibility_for_primary_analysis"].startswith("ELIGIBLE")


def new(case, col):
    r = cmp_[(cmp_.case_id == case) & (cmp_.quantity == "perovskite absorbed dose")].iloc[0]
    return float(r[col])


SC = {}                                                         # scenario -> {thickness: dose}
for sc, col_v8, kind in (("original CSDA", "baseline_Gy", "orig"), ("alternative CSDA", "alt_bragg_pstar_Gy", "alt"), ("alt envelope low", "alt_low_Gy", "envelope_low"), ("alt envelope high", "alt_high_Gy", "envelope_high"),
                         ("alt ICRU49 I,S variant", "alt_icru49_IS_Gy", "variant_icru49_IS"), ("alt ICRU49 elemental variant", "alt_icru49_all_Gy", "variant_icru49_all"), ("MULASSIS", "mulassis_Gy", "mc")):
    d = {int(t): float(v8.loc[t, col_v8]) for t in (5, 25, 50, 100)}
    for case, t in (("T010", 10), ("T075", 75)):
        if kind in ("orig", "alt", "mc"):
            d[t] = new(case, {"orig": "original_CSDA", "alt": "alternative_CSDA", "mc": "MULASSIS"}[kind])
        else:
            d[t] = frozen_value(load_frozen(case, "alternative"), "perovskite absorbed dose", "perovskite", kind)
    SC[sc] = d
SETS = {"primary {5, 10, 25, 50, 75} um": [5, 10, 25, 50, 75], "sensitivity {5, 10, 25, 50, 75, 100} um (100 um MULASSIS dose CONDITIONALLY COMPATIBLE)": [5, 10, 25, 50, 75, 100],
        "benchmark_v8 set {5, 25, 50} um": [5, 25, 50], "{5, 10, 25, 50} um": [5, 10, 25, 50], "{5, 25, 50, 75} um": [5, 25, 50, 75]}
for sc, d in SC.items():
    ts = sorted(d)
    assert all(d[a] > d[b] for a, b in zip(ts, ts[1:])), f"dose not monotone in thickness for {sc}"


def select(dv, ts, L):
    ok = [t for t in ts if dv[t] <= L]
    return min(ok) if ok else None


def intervals(dA, dB, ts):
    pts = sorted({F(dv[t]) for dv in (dA, dB) for t in ts})
    edges = [F(0)] + pts
    out = []
    for i, lo in enumerate(edges):
        hi = edges[i + 1] if i + 1 < len(edges) else None
        x = float(lo)
        out.append((lo, hi, select(dA, ts, x) if lo > 0 else None, select(dB, ts, x) if lo > 0 else None))
    return out


def category(a, mc):
    if a == mc:
        return "AGREE"
    if a is None:                                  # model finds no feasible candidate while MULASSIS does
        return "CSDA_OVER_SHIELDS (no feasible candidate where MULASSIS has one)"
    if mc is None:                                 # model selects a candidate while MULASSIS finds none
        return "CSDA_UNDER_SHIELDS (selects a candidate where MULASSIS has none)"
    return "CSDA_UNDER_SHIELDS (thinner than MULASSIS)" if a < mc else "CSDA_OVER_SHIELDS (thicker than MULASSIS)"


rows, summ, chk = [], [], []
for sname, ts in SETS.items():
    for m in ("original CSDA", "alternative CSDA", "alt envelope low", "alt envelope high", "alt ICRU49 I,S variant", "alt ICRU49 elemental variant"):
        tot, cat_w, n = Fraction(0), {}, 0
        for lo, hi, a, b in intervals(SC[m], SC["MULASSIS"], ts):
            cat = category(a, b) if lo > 0 else "AGREE"
            w = (hi - lo) if hi is not None else None
            if lo == 0:
                a, b = None, None
            rows.append(dict(candidate_set=sname, model=m, limit_from_Gy_inclusive=float(lo), limit_from_exact=str(lo), limit_to_Gy_exclusive=float(hi) if hi is not None else math.inf, limit_to_exact=str(hi) if hi is not None else "inf", width_Gy=float(w) if w is not None else math.inf,
                             model_selects_um=np.nan if a is None else a, MULASSIS_selects_um=np.nan if b is None else b, model_outcome="no candidate passes" if a is None else f"{a} um", MULASSIS_outcome="no candidate passes" if b is None else f"{b} um", category=cat))
            if hi is not None and cat != "AGREE":
                tot += w
                n += 1
                cat_w[cat] = cat_w.get(cat, Fraction(0)) + w
        under = sum(float(v) for k, v in cat_w.items() if "UNDER" in k)
        over = sum(float(v) for k, v in cat_w.items() if "OVER" in k)
        summ.append(dict(candidate_set=sname, model=m, n_disagreement_windows=n, total_width_Gy=float(tot), under_shielding_width_Gy=under, over_shielding_width_Gy=over, domain_upper_Gy=float(max(max(SC[m][t] for t in ts), max(SC["MULASSIS"][t] for t in ts))),
                         total_width_pct_of_domain=100 * float(tot) / float(max(max(SC[m][t] for t in ts), max(SC["MULASSIS"][t] for t in ts)))))
        # brute-force probe of every breakpoint (one float step below / at / above)
        for t in ts:
            for tag, x in (("below", math.nextafter(SC[m][t], 0)), ("at", SC[m][t]), ("above", math.nextafter(SC[m][t], math.inf))):
                for lo, hi, a, b in intervals(SC[m], SC["MULASSIS"], ts):
                    if lo > 0 and float(lo) <= x and (hi is None or x < float(hi)):
                        chk.append(dict(candidate_set=sname, model=m, probe=tag, limit=x, rule_model=select(SC[m], ts, x), table_model=a, rule_MULASSIS=select(SC["MULASSIS"], ts, x), table_MULASSIS=b, consistent=(select(SC[m], ts, x) == a and select(SC["MULASSIS"], ts, x) == b)))
                        break
iv, sm, ck = pd.DataFrame(rows), pd.DataFrame(summ), pd.DataFrame(chk)
assert ck.consistent.all(), "an interval endpoint is inconsistent with the rule"
iv.to_csv(TAB / "DECISION_DISAGREEMENT_INTERVALS.csv", index=False, float_format="%.17g")
sm.to_csv(TAB / "DECISION_DISAGREEMENT_SUMMARY.csv", index=False, float_format="%.12g")
ck.to_csv(TAB / "DECISION_BRUTE_FORCE_CHECK.csv", index=False)

# selection table on a grid of hypothetical limits (all scenarios)
grid = sorted({20.0, 22.06, 23.0, 24.0, 25.0, 30.0, 35.0, 37.5, 40.0, 50.0, 60.0, 70.0, 75.0, 90.0, 100.0, 120.0, 150.0} | {round(x, 6) for sc in SC.values() for x in sc.values()})
sel = []
for L in grid:
    for sname in list(SETS)[:2]:
        ts = SETS[sname]
        sel.append(dict(hypothetical_limit_Gy=L, candidate_set=sname, **{m: ("none passes" if select(SC[m], ts, L) is None else f"{select(SC[m], ts, L)} um") for m in SC}))
pd.DataFrame(sel).to_csv(TAB / "SHIELDING_DECISION_ANALYSIS.csv", index=False)
dose_tab = pd.DataFrame([dict(scenario=m, thickness_um=t, perovskite_dose_Gy=v) for m, d in SC.items() for t, v in sorted(d.items())])
dose_tab.to_csv(TAB / "DECISION_INPUT_DOSES.csv", index=False, float_format="%.17g")
pd.set_option("display.width", 250)
print(sm.round(4).to_string())
print(iv[(iv.candidate_set.str.startswith("primary")) & iv.model.isin(["original CSDA", "alternative CSDA"]) & (iv.category != "AGREE")][["model", "limit_from_Gy_inclusive", "limit_to_Gy_exclusive", "width_Gy", "model_outcome", "MULASSIS_outcome", "category"]].to_string())
