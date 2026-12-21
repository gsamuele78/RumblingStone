"""R-298: i sistemi minimi della prova della guida (5e e PF2e) restano coerenti."""
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CAT = set(tomllib.loads((ROOT / "sistemi" / "catalogo.toml").read_text(encoding="utf-8"))["capacita"])


class TestProvaNuoviSistemi(unittest.TestCase):
    def prova(self, sid, minimo):
        s = tomllib.loads((ROOT / "sistemi" / sid / "sistema.toml").read_text(encoding="utf-8"))
        self.assertEqual(set(s["capacita"]), CAT)
        con_dati = [c for c, v in s["capacita"].items() if "dati" in v]
        self.assertEqual(con_dati, ["regole.condizioni"])
        d = tomllib.loads((ROOT / "sistemi" / sid / "dati" / "condizioni.toml").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(d["condizioni"]), minimo)
        self.assertEqual(len(d["condizioni"]), len(set(d["condizioni"])))

    def test_dnd5e(self):
        self.prova("dnd5e", 15)

    def test_pf2e(self):
        self.prova("pf2e", 40)


if __name__ == "__main__":
    unittest.main()
