"""One config in, one run folder out.

    python -m src.run_pipeline mission.yaml
    python -m src.run_pipeline mission.yaml --sweep cell.layers.coverglass.thickness_um=50,100,200
    python -m src.run_pipeline mission.yaml --sweep spectrum.bins_per_decade=10,20
"""
import argparse
import copy
import datetime
import hashlib
import shutil
import sys
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
import yaml

from . import config, damage, degrade, materials, niel, plots, spectrum, transport
from .model import Spectrum


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def prepare_spectrum(sp, edges, rebin_tolerance):
    """One mission spectrum entry -> (E_raw, phi_raw, phi on `edges`, raw total fluence, rebin error). Shared by run() and the GUI's transport-only comparison."""
    E_raw, v = spectrum.parse_spenvis(sp["file"], sp.get("energy_col", 0), sp.get("value_col", 1),
                                        sp.get("energy_scale", 1.0), sp.get("value_scale", 1.0))
    if sp["type"] == "differential":
        phi_raw, total_raw = v, spectrum.cumint(E_raw, v, [E_raw[-1]])[0]
        phi = spectrum.rebin(E_raw, phi_raw, edges)
        err = spectrum.check_conservation(E_raw, phi_raw, edges, phi, rebin_tolerance)
    else:  # integral: bin fluence is the difference of F at the bin edges, exact by construction
        m = v > 0
        phi_raw, total_raw, err = spectrum.integral_to_differential(E_raw[m], v[m]), v[0] - v[-1], None
        E_raw, phi = (E_raw[m], spectrum.rebin_integral(E_raw, v, edges))
    return E_raw, phi_raw, phi, total_raw, err


def run(cfg, out):
    out = Path(out)
    (out / "raw").mkdir(parents=True, exist_ok=True)
    (out / "plots").mkdir(exist_ok=True)
    (out / "resolved_config.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    title = cfg["study"]["name"]
    layers, active = cfg["cell"]["layers"], cfg["cell"]["active_layer"]
    edges = spectrum.make_grid(**{k: cfg["spectrum"][k] for k in ("energy_min_MeV", "energy_max_MeV", "bins_per_decade")})
    factor = cfg["transport"]["omni_to_planar_factor"]
    warnings, dose_rows, dmg_rows, contribs, niels = [], [], [], {}, {}
    if cfg["transport"]["mode"] == "csda":  # upstream layers decide which protons reach the active layer
        for L in layers[:[x["name"] for x in layers].index(active)]:
            if materials.stopping_source(materials.layer_model(L)).startswith("Bethe"):
                warnings.append(f"layer {L['name']} ({L['material']}) is upstream of the active layer and uses the Bethe fallback stopping "
                                "power; its accuracy below ~1 MeV is not established (register a PSTAR table)")

    with h5py.File(out / "results.h5", "w") as h5:
        h5.attrs["study"] = title
        h5.attrs["stopping_power_sources"] = "; ".join(f"{L['name']}:{materials.stopping_source(materials.layer_model(L))}" for L in layers)
        for sp in cfg["mission"]["spectra"]:
            p = sp["particle"]
            shutil.copy2(sp["file"], out / "raw")  # Stage 1: raw file kept unchanged
            E_raw, phi_raw, phi, total_raw, err = prepare_spectrum(sp, edges, cfg["spectrum"]["rebin_tolerance"])
            dropped = 1 - float((phi * np.diff(edges)).sum()) / total_raw
            if dropped > 1e-3:
                warnings.append(f"{p}: {dropped:.2%} of the raw fluence lies outside the energy grid and is dropped")
            prov = {"source_file": Path(sp["file"]).name, "sha256_16": _sha(sp["file"]), "type": sp["type"],
                    "rebin_error": err, "omni_to_planar_factor": factor}
            spec_in = Spectrum(p, edges, phi * factor, prov)
            (out / f"import_header_template_{p}.txt").write_text(
                transport.import_header(cfg, p, "<run_id>", prov["sha256_16"]), encoding="utf-8")
            plots.spectrum(out / "plots" / f"spectrum_{p}.png", title, p, E_raw, phi_raw, Spectrum(p, edges, phi))

            tab = niel.load_niel(cfg["damage"]["niel_files"][p])
            cut = transport.cutoff_MeV(spec_in, layers, active) if p == "proton" else float("nan")
            lost = None
            if cfg["transport"]["mode"] == "csda":
                phi_sh, rows, lost = transport.csda(spec_in, layers, active, cfg["transport"]["points_per_decade"])
            else:
                imp = cfg["transport"]["import"]
                phi_sh, rows, meta = transport.read_import(spec_in, imp["shielded_spectra"][p], imp["dose_by_layer"], layers,
                                                           active, prov["sha256_16"], cfg["transport"]["geometry"], factor)
                prov.update({f"import_{k}": v for k, v in meta.items()})
            dose_rows += rows
            sh = Spectrum(p, edges, phi_sh)
            if p == "proton":  # shielded fluence should equal incident fluence above the cut-off
                expect = float(spec_in.fluence_per_bin[spec_in.energy_MeV >= cut].sum())
                dev = abs(sh.total_fluence - expect) / expect if expect > 0 else float("nan")
                if not dev <= 0.15:
                    warnings.append(f"proton shielded fluence differs {dev:.0%} from incident fluence above Bethe cut-off")
                plots.shielded(out / "plots" / f"shielded_{p}.png", title, p, spec_in, phi_sh, cut)

            n_at, covered = niel.niel_at(spec_in.energy_MeV, tab)
            if not covered:
                warnings.append(f"{p}: NIEL table does not cover the whole energy grid (clamped at the ends)")
            c = damage.dd_contributions(phi_sh, edges, n_at)
            contribs[p], niels[p] = c, tab
            lost_f = lost_dd = float("nan")
            if lost is not None:
                pd.DataFrame({"energy_MeV": lost["energy_MeV"], "fluence_cm2": lost["fluence_cm2"]}).to_csv(
                    out / f"lost_outside_grid_{p}.csv", index=False)  # particles reaching the active layer outside the grid: report, never drop silently
                lost_f = float(lost["fluence_cm2"].sum())
                lost_dd = float((lost["fluence_cm2"] * niel.niel_at(lost["energy_MeV"], tab)[0]).sum()) if lost_f > 0 else 0.0
                f_frac, d_frac = lost_f / (sh.total_fluence + lost_f), lost_dd / (c.sum() + lost_dd)
                if f_frac > 1e-3 or d_frac > 1e-2:
                    warnings.append(f"{p}: {f_frac:.2%} of the fluence and {d_frac:.1%} of the Dd (NIEL clamped at the table edge) "
                                    f"reach the active layer outside the energy grid and are not counted; "
                                    "lower spectrum.energy_min_MeV or decide how to treat the low-energy tail")
            dmg_rows.append({"particle": p, "dd_MeV_g": float(c.sum()), "shielded_fluence_cm2": sh.total_fluence,
                             "cutoff_MeV": cut, "lost_outside_grid_fluence_cm2": lost_f,
                             "lost_outside_grid_dd_MeV_g": lost_dd})
            pd.DataFrame({"energy_MeV": spec_in.energy_MeV, "phi_incident_planar": spec_in.phi,
                          "phi_shielded_active": phi_sh, "niel_MeV_cm2_g": n_at, "dd_MeV_g": c}
                         ).to_csv(out / f"spectra_{p}.csv", index=False)
            g = h5.create_group(p)
            for name, arr, unit in [("energy_MeV", spec_in.energy_MeV, "MeV"), ("edges_MeV", edges, "MeV"),
                                    ("phi_incident_planar", spec_in.phi, "cm^-2 MeV^-1"),
                                    ("phi_shielded_active", phi_sh, "cm^-2 MeV^-1"),
                                    ("dd_per_bin", c, "MeV/g")]:
                g.create_dataset(name, data=arr).attrs["units"] = unit
            g.attrs.update({k: str(v) for k, v in prov.items()})

    dose = pd.DataFrame(dose_rows)
    dose.to_csv(out / "dose_by_layer.csv", index=False)
    dmg = pd.DataFrame(dmg_rows)
    dd_total = float(dmg.dd_MeV_g.sum())
    ref = cfg["damage"].get("ref_electron_niel_MeV_cm2_g")
    if ref:
        dmg["equiv_1MeV_e_fluence_cm2"] = [damage.equivalent_fluence(d, ref) for d in dmg.dd_MeV_g]
    dmg.to_csv(out / "damage.csv", index=False)

    table = degrade.load_degradation(cfg["damage"]["degradation_file"])
    T, P0 = cfg["mission"]["duration_years"], cfg["array"]["bol_power_W"]
    rows = []
    for frac in np.linspace(0, 1, 11):  # trapped-particle dose is taken as linear in time
        r = degrade.remaining(table, dd_total * frac)
        rows.append({"years": frac * T, "dd_MeV_g": dd_total * frac, **{f: r[f] for f in degrade.FACTORS},
                     "power_W": P0 * r["Pmax"]})
    rem = pd.DataFrame(rows)
    rem.to_csv(out / "remaining_vs_time.csv", index=False)
    if degrade.remaining(table, dd_total)["extrapolated"]:
        warnings.append("Dd exceeds the degradation data; remaining factors held at the last data point")

    tid_active = float(dose[dose.layer == active].dose_Gy.sum())
    el_active = float(dose[dose.layer == active].dose_electronic_Gy.sum()) if "dose_electronic_Gy" in dose else float("nan")  # nan: imported dose has no split
    plots.tid(out / "plots" / "tid_by_layer.png", title, dose)
    plots.niel(out / "plots" / "niel.png", title, niels)
    plots.dd_contribution(out / "plots" / "dd_contribution.png", title, edges, contribs)
    plots.remaining_vs_time(out / "plots" / "remaining_vs_time.png", title, rem)

    result = {"study": title, "dd_MeV_g": dd_total, "tid_active_Gy": tid_active, "dose_electronic_active_Gy": el_active,
              "pmax_factor": float(rem.Pmax.iloc[-1]), "bol_power_W": P0,
              "eol_power_W": float(rem.power_W.iloc[-1]), "warnings": warnings}
    (out / "summary.md").write_text(
        f"# {title}\n\nTransport mode: {cfg['transport']['mode']}  \n"
        f"Duration: {T} years, BOL power {P0} W  \n\n"
        f"- Displacement damage dose: {dd_total:.3e} MeV/g\n- Total deposited dose in '{active}' (all kinetic energy lost by primary protons, deposited locally): {tid_active:.3e} Gy; electronic share {el_active:.3e} Gy\n"
        f"- Remaining Pmax: {result['pmax_factor']:.4f}\n- EOL power: {result['eol_power_W']:.2f} W\n\n"
        "## Damage by particle\n\n```\n" + dmg.to_string(index=False) + "\n```\n\n## Warnings\n\n"
        + ("\n".join(f"- {w}" for w in warnings) or "none") + "\n", encoding="utf-8")
    return result


def set_path(cfg, path, value):
    cur = cfg
    for key in path.split(".")[:-1]:
        cur = next(x for x in cur if x["name"] == key) if isinstance(cur, list) else cur[key]
    cur[path.split(".")[-1]] = value


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("--sweep", help="dotted.path=v1,v2,... (layers addressed by name)")
    a = ap.parse_args(argv)
    cfg = config.load(a.config)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    root = Path(cfg["run"]["output_dir"]) / f"{cfg['study']['name']}_{stamp}"
    if not a.sweep:
        res = run(cfg, root)
        print(f"{root}\nDd={res['dd_MeV_g']:.3e} MeV/g  TID_active={res['tid_active_Gy']:.3e} Gy  "
              f"EOL={res['eol_power_W']:.2f} W")
        for w in res["warnings"]:
            print("WARNING:", w)
        return
    key, vals = a.sweep.split("=", 1)
    rows = []
    for v in yaml.safe_load(f"[{vals}]"):
        c = copy.deepcopy(cfg)
        set_path(c, key, v)
        config.validate(c, ".")
        res = run(c, root / f"{key}={v}")
        rows.append({"value": v, **{k: res[k] for k in ("tid_active_Gy", "dd_MeV_g", "pmax_factor", "eol_power_W")}})
        print(rows[-1])
    df = pd.DataFrame(rows)
    df.to_csv(root / "compare.csv", index=False)
    plots.sweep(root / "compare.png", key, df)
    print(root)


if __name__ == "__main__":
    sys.exit(main())
