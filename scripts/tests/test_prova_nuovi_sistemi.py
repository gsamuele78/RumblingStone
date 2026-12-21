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

    def test_pf2e_pericoli_e_afflizioni(self):
        """R-320 lotto 3: pericoli, malattie e maledizioni di PF2e in regola e legacy; d'avventura solo il conto per fonte."""
        t = tomllib.loads((ROOT / "sistemi" / "pf2e" / "dati" / "trappole.toml").read_text(encoding="utf-8"))
        a = tomllib.loads((ROOT / "sistemi" / "pf2e" / "dati" / "veleni_malattie.toml").read_text(encoding="utf-8"))
        conto = lambda v: len(v) if isinstance(v, list) else sum(v.values())  # noqa: E731
        self.assertEqual({k: conto(v) for k, v in t.items()},
                         {"pericoli": 111, "pericoli_legacy": 53, "pericoli_avventura_per_fonte": 627})
        self.assertEqual(sum(conto(v) for v in a.values()), 145)
        for base, tot in (("malattie", 45), ("maledizioni", 100)):
            self.assertEqual(conto(a[base]) + conto(a[base + "_legacy"]) + conto(a[base + "_avventura_per_fonte"]), tot)
        for d in (t, a):
            for lista, voci in d.items():
                if lista.endswith("_avventura_per_fonte"):  # Product Identity: nessun nome, solo conti
                    self.assertIsInstance(voci, dict, lista)
                    self.assertTrue(all(isinstance(n, int) for n in voci.values()), lista)
                    continue
                for x in voci:
                    self.assertFalse({"descrizione", "description", "testo", "text"} & set(x), x["nome"])
                    self.assertIn("fonte", x)
        for lista, fonte in (("pericoli", t), ("malattie", a), ("maledizioni", a)):
            nomi = [x["nome"] for x in fonte[lista]]
            self.assertEqual(len(nomi), len(set(nomi)), lista)

    def test_pf2e(self):
        self.prova("pf2e", 42, ("regole.condizioni", "regole.trappole", "regole.veleni_malattie"))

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
