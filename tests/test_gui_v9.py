"""The read-only v9 results page of the Streamlit app (AppTest, no browser) and its data module."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src import gui_v9 as gv

ROOT = Path(__file__).resolve().parent.parent
pytestmark = pytest.mark.skipif(not gv.available(), reason="v9 benchmark not generated")


def test_outcomes_and_tables_come_from_the_csv_files():
    a2, a1 = list(gv.ATTEMPTS)
    assert gv.outcome(a2)["formal"].startswith("Predictive success") and gv.outcome(a1)["formal"].startswith("Inconclusive")
    cr = gv.criteria(a2)
    assert (cr.result == "PASS").all() and {"P1", "P9"} <= set(cr.criterion)
    d = gv.dose_improvement(a2).set_index("case_id")
    assert d.loc["T075", "improvement_pct"] == pytest.approx(97.41, abs=0.01)
    assert len(gv.layer_doses(a2, "T010")) == 7 and len(gv.figures(a2)) == 11 and "PREDICTIVE_VALIDATION_REPORT" in gv.reports()


def test_app_page_renders_for_both_attempts():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=300)
    at.run()
    assert not at.exception
    at.radio(key="mode").set_value("Prospective benchmark (v9)").run()
    assert not at.exception, [e.value for e in at.exception]
    assert any("Predictive success" in m.value for m in at.markdown)
    at.radio(key="v9_attempt").set_value(list(gv.ATTEMPTS)[1]).run()
    assert not at.exception and any("Inconclusive" in m.value for m in at.markdown)


def test_view_query_parameter_opens_the_benchmark_page_first():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=300)
    at.query_params["view"] = "v9"
    at.run()
    assert not at.exception and at.radio(key="mode").value == "Prospective benchmark (v9)"
    plain = AppTest.from_file(str(ROOT / "app.py"), default_timeout=300)
    plain.run()
    assert plain.radio(key="mode").value == "Explore saved benchmark"
