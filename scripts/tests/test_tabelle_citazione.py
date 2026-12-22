"""Due difetti di tabella nei booklet (R-345): barre nel riquadro, testata sola."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from export_booklet_typst import md_to_typ  # noqa: E402

TEMA = Path(__file__).resolve().parents[1] / "typst" / "tema-rumblingstone.typ"


class TestTabellaNellaCitazione(unittest.TestCase):
    def test_diventa_una_tabella_dentro_il_riquadro(self):
        out = md_to_typ("> | A | B |\n> |---|---|\n> | uno | due |\n")
        self.assertIn("#nota[", out)
        self.assertIn("#tabella(2, larga: false", out)
        self.assertNotIn("| A |", out)

    def test_il_testo_attorno_resta_nel_riquadro(self):
        out = md_to_typ("> Prima.\n>\n> | A |\n> |---|\n> | uno |\n>\n> Dopo.\n")
        self.assertLess(out.index("Prima"), out.index("#tabella("))
        self.assertLess(out.index("#tabella("), out.index("Dopo"))

    def test_una_citazione_senza_tabella_non_cambia(self):
        self.assertEqual(md_to_typ("> Una riga\n> e un'altra."),
                         "#nota[Una riga e un'altra.]")


class TestTestataDellaTabella(unittest.TestCase):
    def test_la_prima_riga_e_una_testata_ripetuta(self):
        self.assertIn("table.header(repeat: true, ..celle.pos().slice(0, n))",
                      TEMA.read_text(encoding="utf-8"))



class TestTitoloConLaTabella(unittest.TestCase):
    """Il titolo attaccato a una tabella viaggia con lei (R-345)."""

    TABELLA = "| a | b |\n|---|---|\n| 1 | 2 |\n"

    def test_il_titolo_entra_nella_tabella(self):
        typ = str(md_to_typ("### Chi sta dalla vostra\n\n" + self.TABELLA))
        dentro = typ.index("titolo: [")
        self.assertLess(typ.index("#tabella("), dentro)
        self.assertLess(dentro, typ.index("Chi sta dalla vostra\n"))
        self.assertEqual(typ.count("=== Chi sta dalla vostra"), 1)

    def test_un_titolo_con_del_testo_in_mezzo_resta_dov_e(self):
        typ = str(md_to_typ("### Cast\n\nDue righe.\n\n" + self.TABELLA))
        self.assertNotIn("titolo: [", typ)


if __name__ == "__main__":
    unittest.main()
