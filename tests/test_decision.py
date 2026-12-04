import pytest

from src import decision as d


def test_classify_three_ways():
    assert d.classify(85, 84, 0.5) == "pass"
    assert d.classify(83, 84, 0.5) == "fail"
    assert d.classify(84.2, 84, 0.5) == "unresolved"      # within u of the requirement
    assert d.classify(84.5, 84, 0.5) == "pass"            # boundary: power - u == requirement


def test_minimum_is_thinnest_passing_even_if_input_unsorted():
    ts, p = [200, 50, 100], [92, 80, 86]
    status, sel, how = d.select(ts, p, 0.3, 84)
    assert (sel, how) == (100, "selected") and status[50] == "fail" and status[200] == "pass"


def test_thinner_unresolved_makes_selection_unresolved():
    _, sel, how = d.select([50, 100, 200], [80, 84.1, 92], 0.5, 84)   # 100 um could pass or fail
    assert sel is None and how == "unresolved"


def test_none_passes_is_a_valid_outcome():
    _, sel, how = d.select([50, 100], [70, 75], 0.5, 84)
    assert sel is None and how == "none passes"


def test_uncertainty_helpers():
    assert d.combine_u(3, 4) == pytest.approx(5)


# ---- explicit missing uncertainty -------------------------------------------------------------------------------------
from src.decision import Candidate, assess, select_detailed, power_u_from_dd  # noqa: E402


def _c(t, p, un=0.3, us=0.0):
    return Candidate(t, p, un, us)


def test_thinner_unresolved_followed_by_thicker_passing_is_not_a_definitive_minimum():
    r = select_detailed([_c(50, 84.1, 0.5), _c(100, 90.0), _c(200, 95.0)], 84.0)     # 50 um is within 0.5 W of the requirement
    assert r["statuses"][50][0] == "unresolved" and r["statuses"][100][0] == "pass"
    assert r["selected"] is None and r["outcome"] == "unresolved"
    assert "50 um is unresolved" in r["reason"]


def test_missing_uncertainty_on_a_thicker_candidate_cannot_change_an_established_minimum():
    r = select_detailed([_c(50, 80.0), _c(100, 90.0), _c(200, 95.0, us=None)], 84.0)   # 200 um: Monte Carlo uncertainty unknown
    assert r["statuses"][200][0] == "unresolved" and "unknown" in r["statuses"][200][1]
    assert r["selected"] == 100 and r["outcome"] == "selected" and r["ignored_unresolved_thicker"] == [200]


def test_missing_uncertainty_on_a_thinner_candidate_blocks_the_choice():
    r = select_detailed([_c(50, 70.0, us=None), _c(100, 90.0), _c(200, 95.0)], 84.0)   # a clear nominal fail, but its statistics are unknown
    assert r["statuses"][50][0] == "unresolved"
    assert r["selected"] is None and r["outcome"] == "unresolved"


def test_unknown_uncertainty_on_the_nominally_passing_candidate_is_not_a_pass():
    r = select_detailed([_c(50, 70.0), _c(100, 90.0, us=None)], 84.0)
    assert r["statuses"][100][0] == "unresolved" and r["selected"] is None


def test_missing_numerical_variation_is_visible_and_unresolved():
    r = select_detailed([_c(50, 70.0), Candidate(100, 90.0, None, 0.0)], 84.0)
    status, why = r["statuses"][100]
    assert status == "unresolved" and "numerical variation missing" in why and r["outcome"] == "unresolved"


def test_unknown_is_never_zero():
    assert d.classify(85.0, 84.0, None) == "unresolved"
    assert assess(Candidate(1, 85.0, 0.1, None), 84.0)[0] == "unresolved"
    assert d.power_u_from_dd(None, 1e9, None, 100.0) is None


def test_dd_uncertainty_is_propagated_through_the_degradation_curve(tmp_path):
    from src import degrade
    f = tmp_path / "d.csv"
    f.write_text("Dd_MeV_g,Isc,Voc,Pmax\n1e9,0.98,0.99,0.95\n1e11,0.9,0.95,0.7\n")
    t = degrade.load_degradation(f)
    # a 20% Dd uncertainty on a sloping part of the curve is worth several watts; on a hypothetical fluence-only number it is not Dd
    u = power_u_from_dd(t, 1e10, 0.2, 100.0)
    assert u == pytest.approx(abs(degrade.remaining(t, 1.2e10)["Pmax"] - degrade.remaining(t, 0.8e10)["Pmax"]) / 2 * 100)
    assert u > 0.5


def test_the_specific_numeric_reason_reaches_the_decision():
    r = select_detailed([_c(50, 70.0), Candidate(100, 90.0, None, 0.0, "STALE convergence data: saved nominal power differs")], 84.0)
    assert "STALE convergence data" in r["statuses"][100][1] and "STALE" in r["reason"]


def test_a_candidate_without_a_result_is_unresolved_with_its_reason():
    c = Candidate(50, None, None, None, missing_reason="export rejected: stack mismatch")
    assert assess(c, 84.0) == ("unresolved", "no result for this thickness: export rejected: stack mismatch")


def test_missing_thinner_blocks_and_missing_thicker_does_not():
    blocked = select_detailed([Candidate(50, None, None, None, missing_reason="none"), _c(100, 90.0)], 84.0)
    assert blocked["outcome"] == "unresolved" and blocked["selected"] is None
    kept = select_detailed([_c(50, 70.0), _c(100, 90.0), Candidate(200, None, None, None, missing_reason="none")], 84.0)
    assert kept["selected"] == 100 and kept["ignored_unresolved_thicker"] == [200]
