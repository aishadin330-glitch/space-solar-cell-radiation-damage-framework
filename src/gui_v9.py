"""Read-only access to the prospective predictive benchmark (diagnostics/benchmark_v9_predictive) for the Streamlit app.
Nothing is computed here: every value is read from the CSV tables and figures the benchmark scripts wrote."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
V9 = ROOT / "diagnostics" / "benchmark_v9_predictive"
ATTEMPTS = {"Attempt 2: T010 planar repeat (six blocks), the primary analysis": V9 / "repeat_analysis" / "tables",
            "Attempt 1: first T010 planar run (eight boundaries, ineligible), kept as record": V9 / "tables"}


def available() -> bool:
    return (V9 / "tables" / "OUTCOME_CLASSIFICATION.csv").exists()


def _csv(attempt: str, name: str) -> pd.DataFrame:
    return pd.read_csv(ATTEMPTS[attempt] / f"{name}.csv")


def outcome(attempt: str) -> dict:
    d = _csv(attempt, "OUTCOME_CLASSIFICATION")
    return {"formal": d.value.iloc[0], "exploratory": d.value.iloc[1]}


def criteria(attempt: str) -> pd.DataFrame:
    a = _csv(attempt, "ACCEPTANCE_CRITERIA_RESULTS")
    a = a[a.type == "pass/fail criterion"]
    return a[["case_id", "criterion", "quantity", "computed_value", "locked_target", "result", "status"]].reset_index(drop=True)


def dose_improvement(attempt: str) -> pd.DataFrame:
    d = _csv(attempt, "PEROVSKITE_DOSE_IMPROVEMENT")
    return d[["case_id", "thickness_um", "delta_original_pct", "delta_alternative_pct", "improvement_pct", "z_alternative", "analysis_tier"]]


def layer_doses(attempt: str, case: str) -> pd.DataFrame:
    d = _csv(attempt, "LAYER_DOSE_COMPARISON")
    d = d[d.case_id == case]
    return d[["layer", "MULASSIS_dose_Gy", "original_CSDA_Gy", "alternative_CSDA_Gy", "delta_original_pct", "delta_alternative_pct", "z_alternative", "inside_alt_envelope"]]


def decision_widths(attempt: str) -> pd.DataFrame:
    d = _csv(attempt, "DECISION_DISAGREEMENT_SUMMARY")
    return d[d.model.isin(["original CSDA", "alternative CSDA"])][["candidate_set", "model", "n_disagreement_windows", "total_width_Gy"]]


def figures(attempt: str) -> dict:
    folder = ATTEMPTS[attempt].parent / "figures"
    return {p.stem: p for p in sorted(folder.glob("v9_fig*.png"))}


def reports() -> dict:
    return {p.stem: p for p in sorted((V9 / "reports").glob("*.md"))}
