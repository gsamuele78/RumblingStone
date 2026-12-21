"""R-292: i conti per manuale di PCGen (sola lettura) contro le voci del repo."""
import importlib.util
import os
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CART = ROOT / "plans" / "esperimenti" / "r292-pcgen-conti"
spec = importlib.util.spec_from_file_location("misura_pcgen", CART / "misura_pcgen_per_manuale.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def test_misura_toml_ha_solo_numeri():
    d = tomllib.loads((CART / "misura.toml").read_text(encoding="utf-8"))
    assert len(d) >= 60
    for man, r in d.items():
        assert set(r) == {"pcgen_talenti", "repo_talenti", "pcgen_classi", "repo_classi"}, man
        assert all(isinstance(v, int) and v >= 0 for v in r.values()), man


def test_repo_conta_per_libro():
    rp = mod.conta_repo()
    assert rp["complete mage"]["talenti"] > 50
    assert rp["complete mage"]["classi"] > 10


def test_senza_clone_esce_con_2(monkeypatch):
    monkeypatch.delenv("RS_PCGEN_CACHE", raising=False)
    monkeypatch.setattr("sys.argv", ["x"])
    assert mod.main() == 2


@pytest.mark.skipif(not os.environ.get("RS_PCGEN_CACHE"), reason="serve RS_PCGEN_CACHE (clone PCGen)")
def test_misura_coincide_con_il_clone(monkeypatch):
    monkeypatch.setattr("sys.argv", ["x", "--check"])
    assert mod.main() == 0
