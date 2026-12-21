"""R-298: i sistemi minimi della prova della guida (5e e PF2e) restano coerenti."""
import importlib.util
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ESTRATTORE = ROOT / "plans" / "esperimenti" / "r298-prova-guida" / "estrai_condizioni_minime.py"


def carica_estrattore():
    """Il modulo dell'esperimento si carica nel test che lo usa: se la cartella si archivia, gli altri test restano."""
    spec = importlib.util.spec_from_file_location("estrai_condizioni_minime", ESTRATTORE)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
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

    def test_estrattore_pf2e_rifiuta_un_indice_che_perde_un_gruppo_atteso(self):
        """Rilievo di Codex (P2) sulla #1010: senza Core Rulebook o senza la fonte d'avventura `--scrivi` non scrive liste monche."""
        if not ESTRATTORE.exists():
            self.skipTest("esperimento archiviato")
        EST = carica_estrattore()
        base = [{"name": "Blinded", "source": ["Player Core"]}, {"name": "Blinded", "source": ["Core Rulebook"]},
                {"name": "Off-Guard", "source": ["Player Core"]}, {"name": "Flat-Footed", "source": ["Core Rulebook"]},
                {"name": "Routed", "source": ["Kingmaker Adventure Path"]}]
        ok = EST.nomi_pf2e(base)
        self.assertEqual(ok["condizioni"], ["Blinded", "Off-Guard"])
        self.assertEqual(ok["legacy"], ["Flat-Footed"])
        self.assertEqual(ok["avventura_per_fonte"], {"Kingmaker Adventure Path": 1})
        for tolta in ("Core Rulebook", "Kingmaker Adventure Path", "Player Core"):
            voci = [v for v in base if tolta not in v["source"]]
            with self.assertRaises(SystemExit, msg=tolta) as e:
                EST.nomi_pf2e(voci)
            self.assertIn(tolta, str(e.exception))
        with self.assertRaises(SystemExit):  # una fonte mai vista non finisce fra le condizioni d'avventura
            EST.nomi_pf2e(base + [{"name": "X", "source": ["GM Core"]}])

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
