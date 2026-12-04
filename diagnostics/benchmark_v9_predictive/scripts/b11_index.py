"""Stage B: figure/table/report index for benchmark_v9_predictive (does not touch thesis_assessment/FIGURE_AND_TABLE_INDEX.md).   python -I scripts/b11_index.py"""
from pathlib import Path

B = Path(__file__).resolve().parent.parent
FIG = {1: "Perovskite dose versus coverglass thickness: original, alternative, envelope, MULASSIS (retrospective 5/25/50/100 and prospective 10/75 um)",
       2: "Held-out perovskite-dose prediction error, original versus alternative, with 5 % target",
       3: "Layer-wise dose comparison at 10 um (T010_DOSE)", 4: "Layer-wise dose comparison at 75 um (T075_DOSE)",
       5: "Forward spectra at Boundary 4: MULASSIS versus frozen CSDA", 6: "Relative spectral discrepancy per energy bin",
       7: "DDD contributions by energy range", 8: "Stopping-power sensitivity envelopes against MULASSIS dose",
       9: "Acceptance-criteria summary (counted and exploratory)", 10: "Minimum selected thickness versus hypothetical dose limit, three models",
       11: "Total decision-disagreement width per model and candidate set"}
L = ["# Figure, table and report index - benchmark_v9_predictive (Stage B)\n", "Supplements `diagnostics/thesis_assessment/FIGURE_AND_TABLE_INDEX.md`, which is unchanged. Figures are in `figures/` as PNG (300 dpi), PDF and SVG.\n", "## Figures", "| no. | content | file stem |", "|---|---|---|"]
for k, c in FIG.items():
    s = sorted(p.stem for p in (B / "figures").glob(f"v9_fig{k:02d}_*.png"))
    L.append(f"| {k} | {c} | {s[0] if s else 'MISSING'} |")
L += ["\n## Tables (`tables/*.csv`)", "| table | rows |", "|---|---|"]
for p in sorted((B / "tables").glob("*.csv")):
    L.append(f"| {p.name} | {sum(1 for _ in p.open(encoding='utf-8')) - 1} |")
L += ["\n## Attempt 2 (T010_PLANAR repeat)", "`repeat_analysis/` (tables, figures, logs: same scripts with `B_REPEAT=1`); verification tables `tables/REPEAT_SIMULATION_CHECKS.csv` and `REPEAT_SIMULATION_CLASSIFICATION.csv`; report `reports/STAGE_B_ADDENDUM_REPEAT.md`; scripts b12 (verification), b13 (addendum)."]
L += ["\n## Reports (`reports/*.md`)"] +[f"- {p.name}" for p in sorted((B / "reports").glob("*.md"))]
L += ["\n## Scripts (`scripts/`, run with `python -I`)", "s00-s05 Stage A (frozen); b01 inventory, b02 per-run checks, b03 incident spectrum, b04 comparison, b05 decision analysis, b06 figures, b07 claim audit, b08/b08b reports, b09 exploratory boundaries, b10 final verification, b11 this index."]
(B / "FIGURE_AND_TABLE_INDEX.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print(len(L), "lines")
