"""Read-only access to the prospective predictive benchmark (diagnostics/benchmark_v9_predictive) for the Streamlit app.
Nothing is computed here: every value is read from the CSV tables and figures the benchmark scripts wrote."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
V9 = ROOT / "diagnostics" / "benchmark_v9_predictive"
ATTEMPTS = {"Attempt 2: repeat run (primary)": V9 / "repeat_analysis" / "tables",
            "Attempt 1: first run (record)": V9 / "tables"}
ATTEMPT_NOTE = {"Attempt 2: repeat run (primary)": "The T010 planar run repeated with Boundaries 1 and 4 only (six blocks). It satisfies every configuration check and is the analysis the decision table is applied to.",
                "Attempt 1: first run (record)": "The first T010 planar run scored all eight boundaries. The locked rules require six blocks, so it is excluded from the primary analysis and kept as the record of what happened."}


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


# ---- display tables: the same values, with readable column names (the raw functions above are what the tests check)
_TIER = {"PRIMARY": "Prospective", "retrospective (benchmark_v8)": "Retrospective"}


def _status(x: str) -> str:
    return "Exploratory" if str(x).startswith("EXPLORATORY") else "Counted"


def dose_table(attempt: str) -> pd.DataFrame:
    d = dose_improvement(attempt)
    return pd.DataFrame({"Case": d.case_id, "Coverglass (µm)": d.thickness_um, "Original model error (%)": d.delta_original_pct, "Alternative model error (%)": d.delta_alternative_pct,
                         "Error reduction (%)": d.improvement_pct, "Alternative, in σ": d.z_alternative, "Evidence": d.analysis_tier.map(lambda x: _TIER.get(x, x))})


def criteria_table(attempt: str) -> pd.DataFrame:
    c = criteria(attempt)
    return pd.DataFrame({"Case": c.case_id, "Criterion": c.criterion, "Quantity": c.quantity, "Value": c.computed_value, "Locked target": c.locked_target, "Result": c.result, "Counted": c.status.map(_status)})


def layer_table(attempt: str, case: str) -> pd.DataFrame:
    d = layer_doses(attempt, case)
    return pd.DataFrame({"Layer": d.layer.str.replace("_", " "), "MULASSIS (Gy)": d.MULASSIS_dose_Gy, "Original model (Gy)": d.original_CSDA_Gy, "Alternative model (Gy)": d.alternative_CSDA_Gy,
                         "Original error (%)": d.delta_original_pct, "Alternative error (%)": d.delta_alternative_pct, "Alternative, in σ": d.z_alternative,
                         "Inside sensitivity range": [("n/a" if abs(a - b) < 1e-9 * max(1.0, abs(a)) else "Yes" if str(v) == "True" else "No")
                                                      for a, b, v in zip(d.original_CSDA_Gy, d.alternative_CSDA_Gy, d.inside_alt_envelope)]})


def decision_table(attempt: str) -> pd.DataFrame:
    d = decision_widths(attempt)
    sets = d.candidate_set.str.extract(r"\{([^}]*)\}")[0] + " µm"
    role = d.candidate_set.map(lambda x: "Primary" if x.startswith("primary") else "Includes 100 µm (conditional)" if x.startswith("sensitivity") else "Earlier set" if x.startswith("benchmark_v8") else "Subset")
    return pd.DataFrame({"Candidate thicknesses": sets, "Role": role, "Model": d.model.str.replace(" CSDA", ""), "Disagreement windows": d.n_disagreement_windows, "Total width (Gy)": d.total_width_Gy})


def figure_label(stem: str) -> str:
    n, rest = stem[len("v9_fig"):].split("_", 1)
    return f"Figure {int(n)}. " + rest.replace("_", " ").capitalize()
