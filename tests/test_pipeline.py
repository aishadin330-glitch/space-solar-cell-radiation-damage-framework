from pathlib import Path

import pandas as pd
import pytest

from src import config
from src.run_pipeline import run, set_path

ROOT = Path(__file__).resolve().parent.parent


def test_end_to_end_is_reproducible_and_sane(tmp_path):
    cfg = config.load(ROOT / "mission.yaml")
    a = run(cfg, tmp_path / "a")
    b = run(config.load(ROOT / "mission.yaml"), tmp_path / "b")
    assert a["dd_MeV_g"] == b["dd_MeV_g"] and a["eol_power_W"] == b["eol_power_W"]
    # expected warnings only: the Bethe fallback for the upstream adhesive, and the out-of-grid Dd tail
    kinds = sorted("grid" if "outside the energy grid" in w else "bethe" if "Bethe fallback" in w else "other" for w in a["warnings"])
    assert kinds == ["bethe", "grid"]      # silicone adhesive is upstream and has no PSTAR table; the low-energy Dd tail
    assert 0 < a["pmax_factor"] < 1 and a["eol_power_W"] < a["bol_power_W"]
    rem = pd.read_csv(tmp_path / "a" / "remaining_vs_time.csv")
    assert rem.Pmax.iloc[0] == 1.0 and rem.power_W.iloc[0] == a["bol_power_W"]   # zero damage -> BOL
    for name in ("results.h5", "dose_by_layer.csv", "damage.csv", "summary.md", "resolved_config.yaml"):
        assert (tmp_path / "a" / name).exists()


def test_thicker_coverglass_reduces_damage_and_dose(tmp_path):
    res = []
    for t in (50, 100, 200):
        cfg = config.load(ROOT / "mission.yaml")
        set_path(cfg, "cell.layers.coverglass.thickness_um", t)
        res.append(run(cfg, tmp_path / str(t)))
    dd = [r["dd_MeV_g"] for r in res]
    assert dd[0] > dd[1] > dd[2]
    assert res[0]["eol_power_W"] < res[1]["eol_power_W"] < res[2]["eol_power_W"]


def _run(tmp, name, bpd=None, ppd=None):
    cfg = config.load(ROOT / "mission.yaml")
    if bpd:
        cfg["spectrum"]["bins_per_decade"] = bpd
    if ppd:
        cfg["transport"]["points_per_decade"] = ppd
    r = run(cfg, tmp / name)
    return r["dd_MeV_g"], r["eol_power_W"]


def test_transport_sampling_converged(tmp_path):
    # thresholds fitted to the synthetic demo (diagnostics/grid_sensitivity/REPORT.md); re-derive on the real baseline
    dd1, eol1 = _run(tmp_path, "a", ppd=3200)
    dd2, eol2 = _run(tmp_path, "b", ppd=6400)
    assert dd1 == pytest.approx(dd2, rel=0.02) and abs(eol1 - eol2) <= 0.2


def test_grid_convergence_at_fixed_sampling(tmp_path):
    ref_dd, ref_eol = _run(tmp_path, "ref", bpd=80)
    for bpd in (10, 20, 40):
        dd, eol = _run(tmp_path, str(bpd), bpd=bpd)
        assert dd == pytest.approx(ref_dd, rel=0.05), bpd
        assert abs(eol - ref_eol) <= 0.5, bpd


def test_out_of_grid_particles_are_reported_not_dropped(tmp_path):
    run(config.load(ROOT / "mission.yaml"), tmp_path / "r")
    d = pd.read_csv(tmp_path / "r" / "damage.csv")
    assert 0 < d.lost_outside_grid_fluence_cm2[0] < 0.01 * d.shielded_fluence_cm2[0]
    assert d.lost_outside_grid_dd_MeV_g[0] > 0.01 * d.dd_MeV_g[0]   # the Dd-weighted loss is what the warning is for


def test_pinned_post_fix_regression_20_vs_40_bpd(tmp_path):
    """Synthetic demo, 6400 incident points/decade. History of this pin: before the sampling fix the 20 and 40 bpd grids gave
    85.68 W and 82.95 W (2.73 W apart); after it, 84.350 W and 84.206 W (0.14 W). Re-pinned when SiO2 stopping became the NIST
    PSTAR table and slab transport became exact range inversion (diagnostics/after_fix holds the earlier numbers)."""
    p20 = _run(tmp_path, "g20", bpd=20, ppd=6400)[1]
    p40 = _run(tmp_path, "g40", bpd=40, ppd=6400)[1]
    assert p20 == pytest.approx(82.746, abs=0.02) and p40 == pytest.approx(83.012, abs=0.02)
    assert abs(p20 - p40) < 0.3
