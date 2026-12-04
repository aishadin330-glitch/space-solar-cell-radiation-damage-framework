import copy
from pathlib import Path

import pytest
import yaml

from src import config

ROOT = Path(__file__).resolve().parent.parent


def _cfg():
    return yaml.safe_load((ROOT / "mission.yaml").read_text())


def test_demo_config_is_valid():
    assert config.load(ROOT / "mission.yaml")["study"]["name"]


def test_layer_specific_stopping_table_drives_transport(tmp_path):
    from src import gui_core, materials

    # A renamed reference material checks table plumbing without asserting a perovskite prediction.
    cfg = _cfg()
    layer = cfg["cell"]["layers"][0]
    layer.update(material="test film", stopping_file=str(ROOT / "data/reference/pstar_SiO2.csv"))
    cfg = config.validate(cfg, ROOT, require_damage=False)
    model = materials.layer_model(layer)
    assert materials.slab_exit([10.0], model, 0.01) == pytest.approx(materials.slab_exit([10.0], "SiO2", 0.01))
    result = gui_core.run_transport_only(cfg, layer["name"], [100], None, tmp_path)
    assert (result / "csda_t100/spectra_proton.csv").is_file()

    truncated = tmp_path / "truncated.csv"
    truncated.write_text("energy_MeV,total,electronic,csda_g_cm2\n1,2,1,0.1\n2,2,1,0.5\n")
    layer["stopping_file"] = str(truncated)
    with pytest.raises(ValueError, match="must cover"):
        config.validate(cfg, ROOT, require_damage=False)


def test_negative_thickness_rejected():
    c = _cfg()
    c["cell"]["layers"][0]["thickness_um"] = -5
    with pytest.raises(config.ConfigError, match="thickness_um"):
        config.validate(c, ROOT)


def test_missing_file_rejected():
    c = _cfg()
    c["mission"]["spectra"][0]["file"] = "data/nope.dat"
    with pytest.raises(config.ConfigError, match="file not found"):
        config.validate(c, ROOT)


def test_ambiguous_spectrum_type_rejected():
    c = _cfg()
    del c["mission"]["spectra"][0]["type"]
    with pytest.raises(config.ConfigError, match="type"):
        config.validate(c, ROOT)


def test_unknown_material_and_bad_active_layer_rejected():
    c = _cfg()
    c["cell"]["layers"][0]["material"] = "unobtainium"
    with pytest.raises(config.ConfigError, match="material"):
        config.validate(copy.deepcopy(c), ROOT)
    c = _cfg()
    c["cell"]["active_layer"] = "nope"
    with pytest.raises(config.ConfigError, match="active_layer"):
        config.validate(c, ROOT)
