"""Pass/fail rule for an end-of-life power requirement, with explicit missing uncertainty, and the minimum-thickness choice.

Three different things are kept apart, and none of them is ever silently turned into zero:
  * numerical variation (grid, sampling)      u_numeric_W   deterministic; None = no matching convergence data
  * Monte Carlo statistics of the transport   u_stat_W      None = unknown; 0.0 only for a deterministic method
  * model sensitivity (low-energy tail, stopping power) is NOT an uncertainty here: it is reported as scenarios elsewhere.
Statistics must be given on displacement damage (or power), because an uncertainty on the total shielded fluence does not
carry over to Dd (low-energy bins weigh more through NIEL); `power_u_from_dd` propagates a Dd uncertainty through the
degradation curve.

A candidate PASSES if power - u >= requirement, FAILS if power + u < requirement, otherwise (or if any needed uncertainty is
missing) it is UNRESOLVED, with a reason. The minimum is the thinnest candidate that passes, but only if every thinner
candidate fails; a thinner UNRESOLVED candidate makes the selection unresolved, because it could be the true minimum. An
unresolved candidate THICKER than an established minimum cannot change it and is only reported. None passing is allowed."""
import math
from dataclasses import dataclass

from . import degrade


@dataclass
class Candidate:
    thickness_um: float
    power_W: float | None                # None = no result for this thickness (missing or rejected export): always unresolved
    u_numeric_W: float | None = None     # None = missing (no matching convergence data)
    u_stat_W: float | None = 0.0         # None = unknown Monte Carlo uncertainty; 0.0 = deterministic method
    numeric_reason: str = ""            # why u_numeric_W is None (no rows, stale data, different case, ...)
    missing_reason: str = ""             # why power_W is None


def classify(power_W, requirement_W, u_W):
    """pass / fail / unresolved for a known total uncertainty; None (unknown) is always unresolved."""
    if u_W is None:
        return "unresolved"
    if power_W - u_W >= requirement_W:
        return "pass"
    if power_W + u_W < requirement_W:
        return "fail"
    return "unresolved"


def assess(c, requirement_W):
    """(status, reason) for one candidate; reason is empty for a definite pass/fail."""
    if c.power_W is None:
        return "unresolved", "no result for this thickness: " + (c.missing_reason or "missing")
    if c.u_numeric_W is None:
        return "unresolved", "numerical variation missing: " + (c.numeric_reason or "no matching convergence data for this thickness")
    if c.u_stat_W is None:
        return "unresolved", "Monte Carlo uncertainty on displacement damage unknown"
    u = combine_u(c.u_numeric_W, c.u_stat_W)
    status = classify(c.power_W, requirement_W, u)
    if status == "unresolved":
        return status, f"margin {c.power_W - requirement_W:+.3g} W is within the uncertainty u = {u:.3g} W"
    return status, ""


def select_detailed(candidates, requirement_W):
    """Returns {'statuses': {thickness: (status, reason)}, 'selected': thickness|None, 'outcome': 'selected'|'unresolved'|
    'none passes', 'reason': str, 'ignored_unresolved_thicker': [thickness, ...]}."""
    order = sorted(candidates, key=lambda c: c.thickness_um)
    statuses = {c.thickness_um: assess(c, requirement_W) for c in order}
    for i, c in enumerate(order):
        st, why = statuses[c.thickness_um]
        if st == "pass":
            thicker = [x.thickness_um for x in order[i + 1:] if statuses[x.thickness_um][0] == "unresolved"]
            return {"statuses": statuses, "selected": c.thickness_um, "outcome": "selected",
                    "reason": f"{c.thickness_um:g} um passes and every thinner candidate fails",
                    "ignored_unresolved_thicker": thicker}
        if st == "unresolved":
            return {"statuses": statuses, "selected": None, "outcome": "unresolved",
                    "reason": f"{c.thickness_um:g} um is unresolved ({why}); it could be the minimum, so no thinner/thicker choice is definitive",
                    "ignored_unresolved_thicker": []}
    return {"statuses": statuses, "selected": None, "outcome": "none passes",
            "reason": "every tested candidate fails", "ignored_unresolved_thicker": []}


def select(thicknesses, powers_W, u_W, requirement_W):
    """Backward-compatible wrapper: (statuses, selected_thickness_or_None, outcome). u_W: scalar or per-candidate list (None = missing)."""
    us = list(u_W) if hasattr(u_W, "__len__") else [u_W] * len(thicknesses)
    r = select_detailed([Candidate(t, p, u, 0.0) for t, p, u in zip(thicknesses, powers_W, us)], requirement_W)
    return {t: s for t, (s, _) in r["statuses"].items()}, r["selected"], r["outcome"]


def combine_u(*components_W):
    """Independent uncertainty components added in quadrature (watts)."""
    return math.sqrt(sum(c * c for c in components_W))


def power_u_from_dd(table, dd, rel_unc, bol_W):
    """Watts equivalent of a relative 1-sigma uncertainty on Dd, through the degradation curve (None stays None)."""
    if rel_unc is None:
        return None
    hi = degrade.remaining(table, dd * (1 + rel_unc))["Pmax"]
    lo = degrade.remaining(table, dd * (1 - rel_unc))["Pmax"]
    return abs(hi - lo) / 2 * bol_W


def agreement_verdict(csda, mulassis):
    """Overall verdict for 'do the two methods select the same minimum thickness?'.
    Each argument: {'available': bool, 'outcome': 'selected'|'unresolved'|'none passes', 'selected': thickness|None,
    'reason': str, 'scenario_robust': bool|None}. Returns (verdict, reason)."""
    for name, m in (("built-in", csda), ("MULASSIS", mulassis)):
        if not m.get("available", False):
            return "cannot be established", f"{name}: not available ({m.get('reason', 'no result')})"
    if csda["outcome"] != "selected" or mulassis["outcome"] != "selected":
        why = "; ".join(f"{n}: {m['outcome']} ({m['reason']})" for n, m in (("built-in", csda), ("MULASSIS", mulassis)) if m["outcome"] != "selected")
        if csda["outcome"] == mulassis["outcome"] == "none passes":
            return "agree", "both find that no tested candidate passes"
        return "cannot be established", why
    if csda["selected"] != mulassis["selected"]:
        return "disagree", f"built-in selects {csda['selected']:g} um, MULASSIS selects {mulassis['selected']:g} um"
    if csda.get("scenario_robust") is False:
        return "agree at nominal settings only", (f"both select {csda['selected']:g} um, but the built-in selection changes under the "
                                                   "low-energy scenarios")
    return "agree", f"both select {csda['selected']:g} um"
