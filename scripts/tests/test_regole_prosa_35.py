"""R-292 lotto 20: le regole di combattimento e di magia scritte in prosa, come nomi e numeri (3.5)."""
from __future__ import annotations

import importlib.util
import os
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CARTELLA = ROOT / "plans" / "esperimenti" / "r292-regole-prosa"


def _dati() -> dict:
    with open(ROOT / "sistemi" / "dnd35" / "dati" / "regole_prosa.toml", "rb") as f:
        return tomllib.load(f)


def _estrattore():
    spec = importlib.util.spec_from_file_location("estrai_regole_prosa_35", CARTELLA / "estrai_regole_prosa_35.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Regole(unittest.TestCase):
    def test_tredici_attacchi_speciali(self):
        nomi = [a["nome"] for a in _dati()["attacchi_speciali"]]
        self.assertEqual(len(nomi), 13)
        for atteso in ("Aid Another", "Bull Rush", "Charge", "Disarm", "Feint", "Grapple", "Overrun", "Sunder", "Trip"):
            self.assertIn(atteso, nomi)

    def test_valori_noti_verificati_sul_testo(self):
        per_nome = {a["nome"]: a for a in _dati()["attacchi_speciali"]}
        self.assertEqual(per_nome["Aid Another"]["azione"], "standard")
        self.assertEqual(per_nome["Aid Another"]["modificatori"], ["+2", "+2"])
        self.assertEqual(per_nome["Charge"]["azione"], "full-round")
        self.assertEqual(per_nome["Charge"]["modificatori"][:2], ["+2", "-2"])
        self.assertEqual(per_nome["Bull Rush"]["modificatori"][:3], ["+4", "-4", "+2"])
        self.assertEqual(per_nome["Feint"]["azione"], "standard")
        self.assertTrue(per_nome["Bull Rush"]["testo_cita_aoo"])

    def test_portate_standard(self):
        p = _dati()["portate"]
        self.assertEqual((p["close"]["base_piedi"], p["close"]["piedi_per_incremento"], p["close"]["livelli_per_incremento"]), (25, 5, 2))
        self.assertEqual((p["medium"]["base_piedi"], p["medium"]["piedi_per_incremento"]), (100, 10))
        self.assertEqual((p["long"]["base_piedi"], p["long"]["piedi_per_incremento"]), (400, 40))

    def test_durate_bersagli_e_tempi(self):
        m = _dati()["magia"]
        for d in ("Instantaneous", "Permanent", "Concentration"):
            self.assertIn(d, m["durate"])
        self.assertEqual(m["bersagli"], ["Target or Targets", "Effect", "Area", "Line of Effect"])
        self.assertIn("standard", m["tempi_di_lancio"])

    def test_la_capacita_dichiara_il_file(self):
        with open(ROOT / "sistemi" / "dnd35" / "sistema.toml", "rb") as f:
            cap = tomllib.load(f)["capacita"]["regole.tabelle_gioco"]
        self.assertIn("sistemi/dnd35/dati/regole_prosa.toml", cap["dati"])

    def test_estrattore_ferma_un_conto_sbagliato(self):
        e = _estrattore()
        d = {"attacchi": [{"nome": "x"}], "magia": {"portate": {"close": {}}, "durate": []}}
        self.assertEqual(len(e.riscontro(d)), 3)

    def test_riscontro_con_la_cache_srd(self):
        srd = os.environ.get("RS_SRD_CACHE")
        if not srd:
            self.skipTest("cache SRD non impostata (RS_SRD_CACHE)")
        self.assertEqual(_estrattore().main([srd, "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
