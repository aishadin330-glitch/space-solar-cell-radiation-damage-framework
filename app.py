"""Local Streamlit app: do the simplified (built-in CSDA) model and MULASSIS imports select the same minimum coverglass thickness?

    pip install -r requirements.txt
    streamlit run app.py --server.address localhost     (bound to this machine only)

Thin by design: all logic is in src/gui_core.py, which calls the existing backend (config, spectrum, niel, degrade, transport, benchmark, decision).
A run only starts when "Run analysis" is clicked; editing a widget or downloading a file never starts one. Results are read from the run's artifacts."""
import html
import json
import re
from pathlib import Path

import pandas as pd
import streamlit as st
import yaml

from src import benchmark, gui_core as g, gui_v9 as gv
from src.materials import FORMULAS

st.set_page_config(page_title="Coverglass shielding benchmark", page_icon=":material/satellite_alt:", layout="wide", initial_sidebar_state="expanded")
SS = st.session_state
STATUS = {"pass": "Pass", "fail": "Fail", "unresolved": "Unresolved", "no result": "No result"}
import matplotlib as mpl

mpl.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#E3E8EE", "grid.linewidth": 0.7, "axes.edgecolor": "#4A5866", "axes.labelcolor": "#14202E",
                     "text.color": "#14202E", "xtick.color": "#4A5866", "ytick.color": "#4A5866", "legend.frameon": False, "font.size": 10.5, "figure.facecolor": "white"})
st.markdown("""<style>
.block-container{padding-top:2.4rem;max-width:1180px}
footer{visibility:hidden}
::selection{background:#D5E3F7}
:focus-visible{outline:2px solid #1A4FA0;outline-offset:2px}
h1{letter-spacing:-0.01em}
[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] *{color:#4A5866 !important;opacity:1 !important}
.kpi{border-top:1px solid #CBD3DC;padding:.45rem 0 .2rem;margin-bottom:1.1rem}
.kpi.secondary .k,.kpi.secondary .v{color:#4A5866}
.kpi.secondary .v{font-size:1.05rem;font-weight:500}
.kpi .k{font-size:.82rem;color:#4A5866}
.kpi .v{font-size:1.3rem;font-weight:600;line-height:1.25;word-break:break-word;font-variant-numeric:tabular-nums}
[data-testid="stSidebar"] h2{font-size:1.05rem}
</style>""", unsafe_allow_html=True)


# ------------------------------------------------------------------------------------------------ small helpers
def draft_dir():
    """One unique run directory per analysis, created at the first upload or run and handed to that run."""
    if not SS.get("draft_dir"):
        SS["draft_dir"] = str(g.new_run_dir())
    return Path(SS["draft_dir"])


def upload(kind, label, key, types, help_text=None, collapsed=False):
    up = st.file_uploader(label, type=types, key=key, help=help_text, label_visibility="collapsed" if collapsed else "visible")
    if up is None:
        return None, None
    return g.store_upload(draft_dir(), kind, up.name, up.getvalue()), up.name


def show_check(c):
    if c is None:
        return
    if not c.ok:
        st.error(c.message)
        return
    for n in c.notes:
        (st.warning if n.startswith("Warning") else st.caption)(n)
    if c.preview is not None:
        with st.expander("Preview (first rows)"):
            st.dataframe(c.preview, hide_index=True, use_container_width=True)


def label_select(key, default, forced=False):
    d = default if default in g.LABELS else "unspecified"
    return st.selectbox("Data origin", g.LABELS, index=g.LABELS.index("synthetic" if forced else d), key=key, disabled=forced,
                        help="measured, simulated, synthetic or unspecified. A file whose name contains SYNTHETIC is always treated as synthetic.")


def rel_path(p):
    """Project-relative path for display (no local drive or user name in the page)."""
    try:
        return Path(p).resolve().relative_to(g.ROOT.resolve()).as_posix()
    except ValueError:
        return Path(p).name


def tidy_fig(fig):
    """Narrower figure and larger legend text so charts stay legible on phones (src/gui_core.py is frozen, so this is done here)."""
    fig.set_size_inches(6.4, fig.get_size_inches()[1])
    for ax in fig.axes:
        if ax.get_legend():
            for t in ax.get_legend().get_texts():
                t.set_fontsize(8.5)
    return fig


def kpi(col, label, value, help_text="", secondary=False):
    """Compact headline figure (st.metric truncates long verdicts such as 'cannot be established')."""
    col.markdown(f"<div class='kpi{" secondary" if secondary else ""}' title=\"{html.escape(help_text)}\"><div class='k'>{html.escape(label)}</div><div class='v'>{html.escape(value)}</div></div>", unsafe_allow_html=True)


def fmt(x, unit=""):
    return "n/a" if x is None or pd.isna(x) else f"{x:.2f}{unit}"


# ------------------------------------------------------------------------------------------------ results
def render_results(view, current_fp=None, fresh=False):
    h = g.headline(view)
    saved = view.kind == "saved benchmark"
    created = (view.gui or {}).get("created", "")
    if saved:
        st.info(f"**Saved result** — `{view.name}`. Opened from existing outputs in `{rel_path(view.folder)}`; nothing was recomputed.")
    elif not fresh:
        st.info(f"**Saved GUI run** — `{view.run_dir.name}` ({created}); preset: {(view.gui or {}).get('preset')}. Opened from `gui_runs/`; nothing was recomputed.")
    else:
        st.success(f"**Fresh run** — `{view.run_dir.name}` ({created}); preset: {(view.gui or {}).get('preset')}. Files and downloads below belong to this run.")
    if current_fp and view.gui and view.gui.get("spec_fingerprint") != current_fp:
        st.warning("The inputs currently on screen differ from the inputs of this displayed run. The result below still belongs to the run named above; click “Run analysis” to compute the new inputs.")
    st.caption(f"Power unit: {view.unit_label} — {view.unit_note}.")
    if h["synthetic"]:
        st.warning("**Depends on SYNTHETIC inputs:** " + ", ".join(h["synthetic"]) + ". The numbers are not physical results for this cell.")

    if h["transport_only"]:
        st.warning(h["reason"])
        cov = h["coverage"]
        st.write(f"MULASSIS exports — accepted: {cov['valid']} µm; missing: {cov['missing']} µm; rejected: {list(cov['rejected'])} µm.")
        for t, why in cov["rejected"].items():
            st.error(f"{t} µm: {why}")
    else:
        csda, ml = h["csda"], h["mulassis"]
        c1, c2, c3, c4 = st.columns([1, 1.2, 1.2, 1.9])
        kpi(c1, "Requirement", f"{h['requirement']:g} {view.unit_label}", f"BOL {h['bol']:g} {view.unit_label}")
        if h["illustrative"]:
            c1.caption("Illustrative requirement")
        kpi(c2, "Simplified model minimum", f"{csda['selected']:g} µm" if csda.get("selected") else csda["outcome"], "Minimum tested coverglass thickness that passes while every thinner candidate fails.")
        kpi(c3, "MULASSIS minimum", ("not evaluated" if not ml["available"] else f"{ml['selected']:g} µm" if ml.get("selected") else ml["outcome"]), "Shown only when established from accepted exports.")
        kpi(c4, "Agreement verdict", h["verdict"])
        (st.success if h["verdict"] == "agree" else st.error if h["verdict"] == "disagree" else st.warning)(f"**{h['verdict']}** — {h['reason']}")
        st.markdown("- **Simplified model:** " + f"{csda['outcome']} — {csda['reason']}. Robust to low-energy scenarios: {csda.get('scenario_robust')}.\n"
                    + "- **MULASSIS:** " + g.mulassis_explanation(view))
        st.pyplot(tidy_fig(g.power_figure(view)), clear_figure=True)
        tab = g.candidate_table(view)
        st.subheader("Candidates")
        st.caption(f"Power and margin in {view.unit_label}; u = numerical variation (built-in) or numerical ⊕ statistical (MULASSIS); blank = missing or unknown, never zero.")
        shown = tab.copy()
        for c in ("built-in status", "MULASSIS status"):
            shown[c] = [STATUS.get(s, s) for s in shown[c]]
        st.dataframe(shown, hide_index=True, use_container_width=True,
                     column_config={c: st.column_config.NumberColumn(format="%.3f") for c in shown.columns if c.endswith(("power", "margin", " u"))})

    # ---- spectrum view
    st.subheader("Proton spectrum at the active-layer entrance")
    ts = g.spectrum_thicknesses(view)
    sel_t = None
    if not ts:
        st.info("No transport spectra were saved in this run.")
    else:
        pick = (h.get("csda") or {}).get("selected") if not h["transport_only"] else None
        idx = ts.index(pick) if pick in ts else 0
        sel_t = st.selectbox("Coverglass thickness (µm)", ts, index=idx, format_func=lambda x: f"{x:g}", key=f"spec_t_{view.name}")
        stab = g.spectrum_table(view, sel_t)
        st.pyplot(tidy_fig(g.spectrum_figure(stab, sel_t)), clear_figure=True)
        a, b = stab.builtin_fluence_cm2.sum(), stab.mulassis_fluence_cm2.sum()
        m1, m2, m3 = st.columns(3)
        kpi(m1, "Built-in total at entrance", f"{a:.3e} cm⁻²")
        kpi(m2, "MULASSIS total at entrance", f"{b:.3e} cm⁻²" if stab.mulassis_fluence_cm2.notna().any() else "no valid export")
        kpi(m3, "MULASSIS / built-in", f"{b / a:.3f}" if stab.mulassis_fluence_cm2.notna().any() and a else "n/a")
        st.caption("Common bins = the pipeline's logarithmic energy grid; both spectra are mission-total fluence per MeV. This view needs only valid transport data, not a degradation curve.")

    # ---- downloads (read from the displayed run's files; downloading never starts a run)
    st.subheader("Downloads")
    cols = st.columns(5)
    n = view.name
    if view.table is not None:
        cols[0].download_button("Candidate comparison (CSV)", (view.folder / "benchmark.csv").read_bytes(), f"{n}_benchmark.csv", "text/csv", on_click="ignore", key=f"dl_csv_{n}")
        cols[1].download_button("Benchmark (JSON)", (view.folder / "benchmark.json").read_bytes(), f"{n}_benchmark.json", "application/json", on_click="ignore", key=f"dl_json_{n}")
    else:
        cols[1].download_button("Transport result (JSON)", (view.folder / "transport_only.json").read_bytes(), f"{n}_transport_only.json", "application/json", on_click="ignore", key=f"dl_json_{n}")
    if sel_t is not None:
        cols[2].download_button(f"Spectrum comparison {sel_t:g} µm (CSV)", g.spectrum_table(view, sel_t).to_csv(index=False).encode(), f"{n}_spectrum_t{sel_t:g}.csv", "text/csv",
                                on_click="ignore", key=f"dl_spec_{n}_{sel_t}")
    cfgp = g.resolved_config_path(view)
    if cfgp:
        cols[3].download_button("Resolved configuration (YAML)", cfgp.read_bytes(), f"{n}_config.yaml", "text/yaml", on_click="ignore", key=f"dl_cfg_{n}")
    cols[4].download_button("Report (Markdown)", g.build_report(view, sel_t).encode("utf-8"), f"{n}_report.md", "text/markdown", on_click="ignore", key=f"dl_rep_{n}")

    with st.expander("Input provenance"):
        st.dataframe(g.provenance(view), hide_index=True, use_container_width=True)
    w = g.collect_warnings(view)
    with st.expander(f"Warnings from the runs ({len(w)})"):
        for x in w or ["none recorded"]:
            st.write("• " + x)


# ------------------------------------------------------------------------------------------------ page
st.title("Minimum coverglass thickness")
st.caption("Built-in transport model compared with MULASSIS for a solar cell in low Earth orbit. The app reads MULASSIS results you export; it does not run MULASSIS. "
           "It runs on your own computer for one user.")

with st.sidebar:
    st.header("1 · Choose a case")
    modes = ["Explore saved benchmark", "Run a new analysis"] + (["Prospective benchmark (v9)"] if gv.available() else [])
    # a link ending in ?view=v9 opens the benchmark results page first; without it the default is unchanged
    mode = st.radio("What do you want to do?", modes, index=modes.index("Prospective benchmark (v9)") if gv.available() and st.query_params.get("view") == "v9" else 0, key="mode")
    st.markdown("---")
    st.caption("Runs are stored under `gui_runs/<timestamp>_<id>/` with their uploads, configuration and results. Earlier results are never overwritten.")

if mode == "Prospective benchmark (v9)":
    st.header("Prospective benchmark: 10 µm and 75 µm coverglass")
    st.caption("The predictions were frozen and hashed before the MULASSIS runs and compared without any change. MULASSIS is a simulation, so agreement here is a consistency check, not experimental validation. "
               "Values are read from `diagnostics/benchmark_v9_predictive/`.")
    att = st.radio("Analysis", list(gv.ATTEMPTS), horizontal=True, key="v9_attempt")
    st.caption(gv.ATTEMPT_NOTE[att])
    oc = gv.outcome(att)
    k1, k2 = st.columns(2)
    kpi(k1, "Outcome under the locked decision table", oc["formal"].split(" (")[0], "From OUTCOME_CLASSIFICATION.csv")
    kpi(k2, "If the first T010 planar run were counted (not preregistered)", oc["exploratory"].split(" (")[0], "Exploratory only", secondary=True)
    t_dose, t_crit, t_layer, t_dec, t_fig, t_rep = st.tabs(["Dose", "Criteria", "Layers", "Decision", "Figures", "Reports"])
    with t_dose:
        st.caption("Perovskite absorbed dose. Error = 100 × (MULASSIS − model) / model; σ is the MULASSIS statistical error. The 10 µm and 75 µm rows were predicted before the runs; the others were examined during development.")
        st.dataframe(gv.dose_table(att), hide_index=True, use_container_width=True, column_config={c: st.column_config.NumberColumn(format="%.2f") for c in ("Original model error (%)", "Alternative model error (%)", "Error reduction (%)", "Alternative, in σ")})
    with t_crit:
        cr = gv.criteria_table(att)
        st.caption(f"{int((cr.Result == 'PASS').sum())} of {len(cr)} locked criteria pass. P9 at 75 µm passes with a margin of 0.17 percentage points.")
        st.dataframe(cr.style.map(lambda v: "color:#1E6B45;font-weight:600" if v == "PASS" else "color:#A32626;font-weight:600" if v == "FAIL" else "", subset=["Result"]),
                     hide_index=True, use_container_width=True, column_config={"Case": st.column_config.TextColumn(width=64), "Criterion": st.column_config.TextColumn(width=84), "Quantity": st.column_config.TextColumn(width=330), "Value": st.column_config.NumberColumn(format="%.4g", width=80), "Result": st.column_config.TextColumn(width=72), "Counted": st.column_config.TextColumn(width=96)})
    with t_layer:
        case = st.radio("Coverglass", ["T010", "T075"], horizontal=True, format_func=lambda c: {"T010": "10 µm", "T075": "75 µm"}[c], key="v9_case")
        st.caption("Absorbed dose per layer. The sensitivity range applies only to layers whose stopping power the alternative model changed.")
        st.dataframe(gv.layer_table(att, case), hide_index=True, use_container_width=True,
                     column_config={c: st.column_config.NumberColumn(format="%.2f") for c in ("MULASSIS (Gy)", "Original model (Gy)", "Alternative model (Gy)", "Original error (%)", "Alternative error (%)", "Alternative, in σ")})
    with t_dec:
        st.caption("Hypothetical dose limits only; no tolerance criterion or optimal thickness follows. Width is the total range of limits where a model picks a different thickness than MULASSIS. "
                   "Widths grow with the candidate set, so compare models within one set.")
        st.dataframe(gv.decision_table(att), hide_index=True, use_container_width=True, column_config={"Total width (Gy)": st.column_config.NumberColumn(format="%.2f")})
    with t_fig:
        figs = gv.figures(att)
        if figs:
            fig = st.selectbox("Figure", list(figs), format_func=gv.figure_label, key="v9_fig")
            st.image(str(figs[fig]), use_container_width=True)
    with t_rep:
        reps = gv.reports()
        rep = st.selectbox("Report", list(reps), format_func=lambda n: n.replace("_", " ").capitalize(), key="v9_report")
        st.markdown(re.sub(r"(?m)^(#{1,4}) ", lambda m: "#" * min(m.group(1).count("#") + 2, 6) + " ", reps[rep].read_text(encoding="utf-8")))
    st.stop()

if mode == "Explore saved benchmark":
    saved = g.list_saved()
    if not saved:
        st.error("No saved benchmark outputs (benchmark.json) were found under diagnostics/ or gui_runs/.")
        st.stop()
    labels = [f"[{s['kind']}] {s['label']}" for s in saved]
    pick = st.selectbox("Saved benchmark", range(len(saved)), format_func=lambda i: labels[i], key="saved_pick")
    render_results(g.load_view(saved[pick]["path"]))
    st.stop()

# ================================================================================ new analysis
st.header("2 · Review or upload inputs")
preset = st.radio("Case", ["demo", "iss", "papers", "custom"], horizontal=True, key="preset",
                  format_func=lambda k: {"demo": "Synthetic demo", "iss": "ISS perovskite case", "papers": "Lead-free paper architectures", "custom": "Custom configuration"}[k])
paper = None
if preset == "papers":
    catalog = {entry["absorber"]: entry for entry in json.loads((g.ROOT / "data/paper/lead_free_architectures.json").read_text(encoding="utf-8"))}
    paper = catalog[st.selectbox("Published architecture", list(catalog), key="paper_architecture")]
    st.write(f"**Source PDF:** {paper['source']}")
    st.caption(paper["note"])
P = g.PRESETS["demo" if preset == "demo" else "iss"]
use_preset_damage = preset in ("demo", "iss")
if preset == "custom":
    st.info("Custom: the layer table starts from the ISS stack as a template — edit it. Nothing is filled in for you: upload your own spectrum (required); "
            "without a NIEL table and a degradation curve only the transport comparison runs (no power decision).")
    base_up = st.file_uploader("Optional: start from a configuration YAML (file paths inside it are relative to the project folder)", type=["yaml", "yml"], key="custom_yaml")
elif paper:
    st.info("Mission assumption: one-year ISS AP9 spectrum. The first SiO₂ coverglass row is an editable shielding scenario added for this study. "
            "Paper layers follow in front-illumination order. Enter missing physical dimensions and film mass densities.")
    base_up = None
else:
    st.caption(P["note"])
    base_up = None
problems = {}          # field -> blocking message, shown beside the field and summarised before the Run button
case_key = paper["absorber"] if paper else preset
K = lambda name: f"{case_key}_{name}"   # noqa: E731  isolate edits and uploads across architectures

base = g.load_preset("iss" if preset != "demo" else "demo")
study = "custom_case" if preset == "custom" else base["study"]["name"]
if paper:
    study = f"iss_{paper['absorber']}"
    base["study"]["description"] = f"{paper['source']} | {paper['note']} | ISS spectrum and added coverglass are modeling assumptions."
    dimensions = dict(paper["layers"])
    references = json.loads((g.ROOT / "data/paper/lead_free_external_references.json").read_text(encoding="utf-8"))
    candidates = {}
    for ref in references:
        material, field = ref["material"], ref["field"]
        if material not in dimensions or ref.get("absorber", paper["absorber"]) != paper["absorber"]:
            continue
        if field == "thickness_um" and dimensions[material] is not None:
            continue
        unit = "µm" if field == "thickness_um" else "g/cm³"
        candidates[f"{material} · {ref['value']:g} {unit}"] = ref
    density = {}
    with st.expander("Published values for a sensitivity run"):
        st.caption("These values come from other specimens or simulations. Selected values fill blank geometry inputs and can be edited below.")
        for label, ref in candidates.items():
            st.markdown(f"**{label}** — {ref['basis']}. [Source]({ref['source']})")
        selected = st.multiselect("Use these literature assumptions", list(candidates), key=K("references"))
        st.caption("The literature search did not verify an absorber-specific proton NIEL table or a measured proton degradation curve for this device.")
        if paper["absorber"] == "MASnI3":
            st.markdown("A separate SRIM study used 4.50 g/cm³ and irradiated from the gold side over 10–250 keV. Its vacancy profiles describe that geometry. [Methods, section 2.2](https://www.mecs-press.org/ijwmt/ijwmt-v16-n3/IJWMT-V16-N3-20.pdf#page=4)")
        elif paper["absorber"] == "Sr3SbCl3":
            st.markdown("Table 1 reports 2.01 g/cm³ and a cell volume of 243.92 Å³. Even one Sr₃SbCl₃ formula unit in that volume implies 3.34 g/cm³. The absorber density needs independent confirmation. [Structural study](https://doi.org/10.1016/j.mtcomm.2026.115644)")
        elif paper["absorber"] == "Cs2ScCuCl6":
            st.markdown("The structural study describes a DFT lattice calculation. An absorber mass density suitable for this preset still needs verification. [Structural study](https://doi.org/10.1016/j.jpcs.2024.111942)")
    for label in selected:
        ref = candidates[label]
        target = dimensions if ref["field"] == "thickness_um" else density
        target[ref["material"]] = ref["value"]
        base["study"]["description"] += f" | Literature starting value: {label} ({ref['basis']}, {ref['source']})"
    base["cell"] = {"technology": paper["absorber"], "active_layer": paper["absorber"], "layers": [
        {"name": "coverglass", "material": "SiO2", "thickness_um": 100.0, "density_g_cm3": 2.2},
        *({"name": mat, "material": mat, "thickness_um": thickness, "density_g_cm3": density.get(mat)} for mat, thickness in dimensions.items())
    ]}
if base_up is not None:
    try:
        raw = yaml.safe_load(base_up.getvalue())
        base = g.config.validate(raw, ".")
    except Exception as e:  # noqa: BLE001
        st.error(f"{base_up.name}: {e}")
        problems["custom_yaml"] = str(e)

st.subheader("Mission")
c1, c2 = st.columns([3, 2])
sp0 = base["mission"]["spectra"][0]
with c1:
    if preset == "custom":
        sp_path, sp_name = upload("spectrum", "Mission proton spectrum (SPENVIS table)", K("spectrum_up"), None)
        if sp_path is None:
            problems["spectrum"] = "Upload the mission proton spectrum."
            st.error(problems["spectrum"])
            sp_path, sp_name = sp0["file"], None
    else:
        st.write(f"Spectrum file: `{Path(sp0['file']).relative_to(g.ROOT).as_posix()}`")
        sp_path, sp_name = upload("spectrum", "Replace with your own spectrum file", K("spectrum_up"), None)
        if sp_path is None:
            sp_path, sp_name = sp0["file"], Path(sp0["file"]).name
    st.caption("Expected: " + g.FORMATS["spectrum"])
with c2:
    stype = st.selectbox("Spectrum type", ["integral", "differential"], index=["integral", "differential"].index(sp0["type"] if preset != "custom" else "integral"), key=K("stype"),
                         help="integral = fluence above each energy (cm⁻²); differential = cm⁻² MeV⁻¹. Never guessed.")
    ecol = st.number_input("Energy column (index, MeV)", 0, 20, int(sp0.get("energy_col", 0)) if preset != "custom" else 0, key=K("ecol"))
    vcol = st.number_input("Value column (index)", 0, 20, int(sp0.get("value_col", 1)) if preset != "custom" else 1, key=K("vcol"))
m1, m2, m3 = st.columns(3)
duration = m1.number_input("Mission duration (years)", 0.01, 50.0, float(base["mission"]["duration_years"]), key=K("duration"))
omni = m2.number_input("Omnidirectional-to-planar factor", 0.01, 1.0, float(base["transport"]["omni_to_planar_factor"]), 0.01, key=K("omni"),
                       help="1.0 = treat the spectrum as normally incident at full fluence; 0.25 = fluence through one face of a flat plate. A physics decision you must justify.")
with m3:
    st.write(f"Orbit (informational): **{base['mission'].get('orbit_type', 'unspecified')}**")
    lab_spec = label_select(K("lab_spec"), P["labels"].get("spectrum", "unspecified"), forced="SYNTHETIC" in (sp_name or sp0["file"]).upper())

draft_cfg = base
if sp_path and not (preset == "custom" and sp_name is None):
    chk = g.check_spectrum_file(sp_path, sp_name, stype, ecol, vcol, draft_cfg)
    show_check(chk)
    if not chk.ok:
        problems["spectrum"] = chk.message
        st.caption(f"Problem is in: **{sp_name}** (spectrum)")

st.subheader("Cell and geometry")
cell_name = st.text_input("Cell name", base["cell"].get("technology", ""), key=K("cell_name"))
layers_df = pd.DataFrame([{"order": i + 1, "name": L["name"], "material": L["material"], "thickness_um": L["thickness_um"], "density_g_cm3": L["density_g_cm3"]}
                          for i, L in enumerate(base["cell"]["layers"])])
edited = st.data_editor(layers_df, num_rows="dynamic", hide_index=True, key=K("layers"), use_container_width=True, column_config={
    "order": st.column_config.NumberColumn("Order (1 = irradiated face)", min_value=1, step=1),
    "name": st.column_config.TextColumn("Layer name"),
    "material": st.column_config.SelectboxColumn("Material", options=sorted(set(FORMULAS) | set(layers_df["material"]))),
    "thickness_um": st.column_config.NumberColumn("Thickness (µm)", format="%.4g"),
    "density_g_cm3": st.column_config.NumberColumn("Density (g/cm³)", format="%.4g")})
rows = edited.dropna(subset=["name", "material"]).sort_values("order", kind="stable").to_dict("records")
names = [str(r["name"]).strip() for r in rows]
configured_tables = {layer["material"]: layer["stopping_file"] for layer in base["cell"]["layers"] if layer.get("stopping_file")}
for row in rows:
    if row["material"] in configured_tables:
        row["stopping_file"] = configured_tables[row["material"]]
if paper:
    import math
    for field, label in (("thickness_um", "thickness (µm)"), ("density_g_cm3", "film mass density (g/cm³)")):
        missing = [r["name"] for r in rows if pd.isna(r[field]) or not math.isfinite(float(r[field])) or r[field] <= 0]
        if missing:
            problems[field] = f"Enter {label} for {', '.join(missing)}."
            st.warning(problems[field])
    unregistered = sorted({r["material"] for r in rows} - set(FORMULAS))
    if unregistered:
        with st.expander("Proton stopping tables for this stack", expanded=True):
            st.caption("One CSV per unregistered material. Columns: energy_MeV, total, electronic, csda_g_cm2. "
                       "Stopping powers are in MeV cm²/g and CSDA range in g/cm². Use proton data for the actual film composition.")
            for mat in unregistered:
                path, _ = upload("stopping", f"{mat} stopping table", K(f"stopping_{mat}"), ["csv"])
                if path is None:
                    problems[f"stopping_{mat}"] = f"Upload a proton stopping table for {mat}."
                else:
                    for row in rows:
                        if row["material"] == mat:
                            row["stopping_file"] = str(path)
if not rows:
    problems["layers"] = "Add at least one layer."
a1, a2, a3 = st.columns(3)
active = a1.selectbox("Active (absorber) layer", names or [""], index=names.index(base["cell"]["active_layer"]) if base["cell"]["active_layer"] in names else 0, key=K("active"),
                      help="Damage is evaluated for the spectrum entering this layer.")
varied = a2.selectbox("Layer whose thickness is varied", names or [""], index=names.index("coverglass") if "coverglass" in names else 0, key=K("varied"))
with a3:
    lab_stack = label_select(K("lab_stack"), P["labels"].get("cell_stack", "unspecified"))
if rows:
    st.info(f"Irradiation direction: protons enter the front face of **{names[0]}** at normal incidence ({base['transport'].get('geometry', 'normal_planar')}) and travel through "
            f"{' → '.join(names)}. Energy is evaluated at the entrance of **{active}**.")

st.subheader("Damage data")
d1, d2 = st.columns(2)
niel_path = deg_path = niel_name = deg_name = None
with d1:
    st.markdown("**NIEL table** (MeV cm²/g)")
    if use_preset_damage:
        st.write(f"Using `{Path(base['damage']['niel_files']['proton']).relative_to(g.ROOT).as_posix()}`")
    niel_path, niel_name = upload("niel", "Upload NIEL table" if not use_preset_damage else "Replace with your own NIEL table", K("niel_up"), ["csv"])
    if niel_path is None and use_preset_damage:
        niel_path, niel_name = base["damage"]["niel_files"]["proton"], Path(base["damage"]["niel_files"]["proton"]).name
    st.caption("Expected: " + g.FORMATS["niel"])
    if niel_path:
        c = g.check_niel_file(niel_path, niel_name, draft_cfg)
        show_check(c)
        if not c.ok:
            problems["niel"] = c.message
    lab_niel = label_select(K("lab_niel"), "unspecified", forced="SYNTHETIC" in (niel_name or "").upper())
with d2:
    st.markdown("**Cell degradation curve** (remaining fractions vs Dd)")
    if use_preset_damage:
        st.write(f"Using `{Path(base['damage']['degradation_file']).relative_to(g.ROOT).as_posix()}`")
    deg_path, deg_name = upload("degradation", "Upload degradation curve" if not use_preset_damage else "Replace with your own degradation curve", K("deg_up"), ["csv"])
    if deg_path is None and use_preset_damage:
        deg_path, deg_name = base["damage"]["degradation_file"], Path(base["damage"]["degradation_file"]).name
    st.caption("Expected: " + g.FORMATS["degradation"])
    if deg_path:
        c = g.check_degradation_file(deg_path, deg_name)
        show_check(c)
        if not c.ok:
            problems["degradation"] = c.message
    lab_deg = label_select(K("lab_deg"), "unspecified", forced="SYNTHETIC" in (deg_name or "").upper())
transport_only = not (niel_path and deg_path)
if transport_only and not (problems.get("niel") or problems.get("degradation")):
    st.warning("No NIEL table and/or degradation curve: only the **transport comparison** will run (proton spectra at the active-layer entrance). No power, margin or thickness decision is computed, "
               "and nothing is substituted for the missing data.")

st.subheader("Power and candidates")
p1, p2, p3 = st.columns(3)
with p1:
    bol = st.number_input("Beginning-of-life power", 0.0, 1e9, float(base["array"]["bol_power_W"]) if (not transport_only and use_preset_damage) else 0.0, key=K("bol"))
    bol_unit = st.selectbox("BOL unit", list(g.UNITS), index=list(g.UNITS).index(P["unit"]), format_func=g.UNITS.get, key=K("bol_unit"),
                            help="W = total power of the array; W/m² = power density per m² of cell.")
    lab_bol = label_select(K("lab_bol"), P["labels"].get("bol_power", "unspecified") if use_preset_damage else "unspecified")
with p2:
    req = st.number_input("End-of-life requirement", 0.0, 1e9, float(P["requirement"]) if use_preset_damage else 0.0, key=K("req"))
    req_unit = st.selectbox("Requirement unit", list(g.UNITS), index=list(g.UNITS).index(P["unit"]), format_func=g.UNITS.get, key=K("req_unit"))
    illustrative = st.checkbox("Illustrative requirement", value=(preset != "custom"), key=K("illus"), help="Tick if this is not a documented project requirement. The result is then labelled illustrative.")
with p3:
    area = st.number_input("Cell or array area (m²)", 0.0, 1e6, 0.0, key=K("area"), help="Needed only to convert between W and W/m².")
    thick_text = st.text_input("Candidate coverglass thicknesses (µm)", ", ".join(f"{t:g}" for t in P["thicknesses"]), key=K("thick"))
if transport_only and not (bol or req):          # no power decision is made: BOL and requirement are not needed
    bol_v = req_v = None
    basis, perr = bol_unit, {}
else:
    bol_v, req_v, basis, perr = g.power_setup(bol, bol_unit, req, req_unit, area or None)
for k_, msg in perr.items():
    st.error(msg)
    problems[k_] = msg
try:
    ts = g.parse_thicknesses(thick_text)
except ValueError as e:
    ts = []
    st.error(str(e))
    problems["thicknesses"] = str(e)
if varied and ts and any(t <= 0 for t in ts):
    problems["thicknesses"] = "Thicknesses must be positive."

st.header("3 · Select the analysis")
analysis = st.radio("Analysis", ["Simplified model only", "Compare with MULASSIS"], horizontal=True, key=K("analysis"))
compare = analysis == "Compare with MULASSIS"
exports, export_rows = {}, []
if compare:
    st.info("This version **imports** MULASSIS results; it does not run MULASSIS. Supply the two exported CSVs for each thickness you have. "
            "Missing thicknesses stay unresolved (the minimum is then unresolved unless every thinner candidate is covered). Generate the exact case and headers with "
            "`python -m src.mulassis_case` (see README).")
    st.caption("Shielded file: " + g.FORMATS["mulassis_shielded"])
    st.caption("Dose file: " + g.FORMATS["mulassis_dose"])
    cfg_for_rows, cfg_err = None, ""
    if rows and not any(k in problems for k in ("layers", "spectrum", "custom_yaml")):
        try:
            cfg_for_rows = g.build_config(base, study_name=study, technology=cell_name, duration_years=duration, omni_factor=omni, layers=rows, active=active,
                                          spectrum_entry={"file": str(sp_path), "type": stype, "energy_col": int(ecol), "value_col": int(vcol)},
                                          niel_file=niel_path, degradation_file=deg_path, bol=bol_v if bol_v else base["array"]["bol_power_W"], transport_only=transport_only)
        except Exception as e:  # noqa: BLE001
            cfg_err = str(e)
    hdr = st.columns([1, 3, 3, 3])
    for h_, t_ in zip(hdr, ["Thickness", "Shielded-spectrum file", "Dose-by-layer file", "Validation"]):
        h_.markdown(f"**{t_}**")
    for t in ts:
        r1, r2, r3, r4 = st.columns([1, 3, 3, 3])
        r1.write(f"{t:g} µm")
        with r2:
            sh, shn = upload("mulassis", f"shielded-spectrum file for {t:g} µm", K(f"sh_{t:g}"), ["csv", "txt"], collapsed=True)
        with r3:
            do, don = upload("mulassis", f"dose-by-layer file for {t:g} µm", K(f"do_{t:g}"), ["csv", "txt"], collapsed=True)
        if cfg_for_rows is not None:
            memo = SS.setdefault("export_memo", {})
            mk = (str(sh), str(do), t, varied, json.dumps(cfg_for_rows, sort_keys=True, default=str))
            if mk not in memo:
                memo[mk] = g.check_export(cfg_for_rows, varied, t, sh, do, shn, don)
            res = memo[mk]
        else:
            res = {"status": "missing" if not (sh or do) else "incomplete", "message": cfg_err or "Fix the inputs above first."}
        with r4:
            st.write({"accepted": "Accepted", "missing": "Missing", "incomplete": "Incomplete", "rejected": "Rejected"}[res["status"]])
            if res["status"] in ("rejected", "incomplete"):
                st.error(res["message"])
            elif res["status"] == "accepted":
                st.caption(res["message"])
        export_rows.append({"thickness_um": t, "shielded_file": shn, "dose_file": don, **res})
        if sh and do:
            exports[t] = {"shielded": str(sh), "dose": str(do)}
    acc = [r["thickness_um"] for r in export_rows if r["status"] == "accepted"]
    mis = [r["thickness_um"] for r in export_rows if r["status"] in ("missing", "incomplete")]
    rej = [r["thickness_um"] for r in export_rows if r["status"] == "rejected"]
    lst = lambda v: (", ".join(f"{x:g}" for x in v) + " µm") if v else "none"  # noqa: E731
    st.write(f"**Accepted:** {lst(acc)} · **Missing:** {lst(mis)} · **Rejected:** {lst(rej)}")
    if not acc:
        st.warning("No accepted export yet: the MULASSIS side will be “not evaluated” and no agreement verdict can be produced.")
    elif ts and acc != ts:
        st.caption("With partial coverage the comparison is shown for the accepted thicknesses; whether the overall minimum can be determined depends on the thinner candidates (the result states it).")

with st.expander("Advanced: convergence settings (defaults are the backend's)"):
    cv1, cv2, cv3 = st.columns(3)
    conv_bpd = cv1.text_input("Bins per decade sweep", benchmark.DEFAULT_CONV_BPD, key=K("cbpd"))
    conv_ppd = cv2.text_input("Points per decade sweep", benchmark.DEFAULT_CONV_PPD, key=K("cppd"))
    scales = cv3.text_input("Glass stopping-power scales", benchmark.DEFAULT_STOPPING_SCALES, key=K("scales"), help="must include 1.0")
    conv_path, conv_name = upload("convergence", "Reuse a saved convergence file (CSV from src.convergence or an earlier run)", K("conv_up"), ["csv"],
                                  "Its rows must carry the fingerprint of this exact case; otherwise the affected candidates are UNRESOLVED with the reason.")
    st.caption("Without a file the sweep is run first; it is the slowest step (minutes for the ISS case). Smaller lists run faster but change the numerical-variation estimate.")
    try:
        scales_ok = 1.0 in [float(x) for x in scales.split(",")]
    except ValueError:
        scales_ok = False
    if not scales_ok:
        problems["scales"] = "Stopping-power scales must be numbers separated by commas and include 1.0."
        st.error(problems["scales"])

# ---- assemble the spec if the inputs allow it
cfg, spec = None, None
if not problems and rows and ts:
    try:
        cfg = g.build_config(base, study_name=study, technology=cell_name, duration_years=duration, omni_factor=omni, layers=rows, active=active,
                             spectrum_entry={"file": str(sp_path), "type": stype, "energy_col": int(ecol), "value_col": int(vcol)}, niel_file=niel_path,
                             degradation_file=deg_path, bol=bol_v if not transport_only else None, transport_only=transport_only)
        if varied not in names:
            raise g.config.ConfigError(f"the varied layer {varied!r} is not in the stack")
    except Exception as e:  # noqa: BLE001
        st.error(f"Configuration: {e}")
        problems["config"] = str(e)
if cfg is not None and not problems:
    ns = {"spectrum": sp_name, "niel": niel_name, "degradation": deg_name}
    labels = g.effective_labels({"spectrum": lab_spec, "niel": lab_niel, "degradation": lab_deg, "cell_stack": lab_stack, "bol_power": lab_bol,
                                 "requirement": "unspecified"}, ns)
    spec = dict(preset=preset, cfg=cfg, layer=varied, thicknesses=ts, requirement=req_v if req_v else 0.0, unit=basis, area_m2=area or None, illustrative=illustrative,
                labels=labels, names={k: v for k, v in ns.items() if v}, mode="mulassis" if compare else "simplified", exports=exports, mulassis_rows=export_rows,
                conv={"bpd": conv_bpd, "ppd": conv_ppd, "scales": scales, "csv": str(conv_path) if conv_path else None, "csv_name": conv_name}, transport_only=transport_only)

st.header("4 · Validate and run")
if problems:
    st.error(f"{len(problems)} problem(s) must be fixed before the analysis can run: " + "; ".join(f"{k}" for k in problems))
else:
    st.success("All inputs passed the backend checks." + (" Transport comparison only (no degradation data)." if transport_only else ""))
go = st.button("Run analysis", type="primary", disabled=bool(problems) or spec is None, key="run_btn")
if go:
    bar = st.progress(0.0, text="starting")
    rd = draft_dir()
    try:
        g.run_analysis(spec, rd, progress=lambda f, m: bar.progress(min(max(f, 0.0), 1.0), text=m))
        SS["last_run"] = str(rd)
        SS["draft_dir"] = None
    except Exception as e:  # noqa: BLE001
        st.error(f"The run failed: {type(e).__name__}: {e}. Its inputs are kept in `{rd}`.")
    bar.empty()

st.header("5 · Result")
if SS.get("last_run"):
    try:
        render_results(g.load_view(SS["last_run"]), current_fp=g.fingerprint(spec) if spec else None, fresh=True)
    except Exception as e:  # noqa: BLE001
        st.error(f"Could not display {SS['last_run']}: {e}")
else:
    st.caption("No run yet in this session. Click “Run analysis”, or open “Explore saved benchmark” in the sidebar.")
