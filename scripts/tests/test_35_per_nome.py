"""R-292 lotto 19: il 3.5 oltre l'SRD contato per nome (talenti, incantesimi, classi)."""
from __future__ import annotations

import importlib.util
import os
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CARTELLA = ROOT / "plans" / "esperimenti" / "r292-oltre-srd-nomi"


def _conta():
    spec = importlib.util.spec_from_file_location("conta_per_nome", CARTELLA / "conta_per_nome.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


RIGA = ('<tr><td><a href="x--1/y--2/index.html">{nome}</a></td><td>d</td>'
        '<td><a href="../rulebooks/{ed}/b--3/index.html">{libro}</a></td></tr>')


class ConPerNome(unittest.TestCase):
    def test_misura_commessa_e_coerente(self):
        with open(CARTELLA / "misura.toml", "rb") as f:
            d = tomllib.load(f)
        for lista in ("talenti", "incantesimi", "classi", "mostri"):
            totale = sum(v["voci"] for k, v in d.items() if k.startswith(lista + "."))
            dentro = sum(v["nel_repo"] for k, v in d.items() if k.startswith(lista + "."))
            self.assertGreater(totale, 40 if lista == "mostri" else 700, lista)
            self.assertLessEqual(dentro, totale, lista)
        self.assertGreater(sum(v["voci"] for k, v in d.items() if k.startswith("talenti.")), 2500)

    def test_pagine_sintetiche_edizioni_30_scartate(self):
        c = _conta()
        with tempfile.TemporaryDirectory() as t:
            for lista in c.LISTE:
                righe = (RIGA.format(nome="Power Attack", ed="core-35--1", libro="Player's Handbook")
                         + RIGA.format(nome="Libro Inesistente Talento", ed="supplementals-35--5", libro="Complete X")
                         + RIGA.format(nome="Voce Trenta", ed="core-30--10", libro="Vecchio"))
                (Path(t) / f"{lista}.1.html").write_text('<a href="index.html?page=2">2</a>' + righe, encoding="utf-8")
                (Path(t) / f"{lista}.2.html").write_text(RIGA.format(nome="Altro Nome", ed="core-35--1", libro="DMG"), encoding="utf-8")
            m = c.misura(Path(t))
        self.assertEqual(m["talenti"]["edizioni"]["core-35--1"], {"voci": 2, "nel_repo": 1})
        self.assertNotIn("core-30--10", m["talenti"]["edizioni"])

    def test_pagina_mancante_ferma_la_misura(self):
        c = _conta()
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "feats.1.html").write_text('<a href="index.html?page=2">2</a>' + RIGA.format(nome="A", ed="core-35--1", libro="L"), encoding="utf-8")
            with self.assertRaises(SystemExit):
                list(c.voci(Path(t), "feats"))

    def test_il_repo_ha_i_nomi_di_base(self):
        n = _conta().nomi_repo()
        self.assertIn("powerattack", n["talenti"])
        self.assertIn("fireball", n["incantesimi"])
        self.assertIn("fighter", n["classi"])

    def test_misura_toml_e_quello_che_la_misura_produce(self):
        cartella = os.environ.get("RS_ARK_LISTE")
        if not cartella:
            self.skipTest("cache delle liste non impostata (RS_ARK_LISTE)")
        self.assertEqual(_conta().main([cartella, "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
