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
        self.prova("pf2e", 42)

    def test_pf2e_nomi_veri(self):
        """Lotto 1: la prima prova prendeva 57 stringhe, 15 in minuscolo o con valore («clumsy 1»): rimandi, non condizioni."""
        d = tomllib.loads((ROOT / "sistemi" / "pf2e" / "dati" / "condizioni.toml").read_text(encoding="utf-8"))
        self.assertEqual(len(d["condizioni"]), 42)
        for n in d["condizioni"]:
            self.assertTrue(n[0].isupper() and not any(c.isdigit() for c in n), n)
        self.assertEqual(d["legacy"], ["Flat-Footed"])
        # Product Identity: i nomi d'avventura non entrano in un repo pubblico, solo il conto per fonte
        self.assertEqual(d["avventura_per_fonte"], {"Kingmaker Adventure Path": 14})
        self.assertNotIn("avventura", d)
        self.assertFalse(set(d["condizioni"]) & set(d["legacy"]))


if __name__ == "__main__":
    unittest.main()
