"""Le direttive di un congegno sul terreno: balista puntata, impronta d'arrivo,
partenza vuota e voce di legenda taciuta."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import render_map_svg as R  # noqa: E402


def _griglia(note, celle=()):
    righe = [["⬜"] * 12 for _ in range(8)]
    for c, r, e in celle:
        righe[r][c] = e
    return {"rows": {i + 1: r for i, r in enumerate(righe)}, "filled": set(), "title": "prova",
            "annotations": ["@stile simboli", *note], "local_legend": {}}


class CongegnoTest(unittest.TestCase):
    def test_punta_gira_la_balista_verso_il_bersaglio(self):
        svg = R.render_svg(_griglia(["@punta B4 ; H4 ; B1"]), "p.md")
        self.assertIn('class="balista"', svg)
        self.assertIn("rotate(-90)", svg)      # il disegno nasce a sud: a est è un quarto indietro
        self.assertIn(">B1</text>", svg)

    def test_punta_senza_bersaglio_valido_non_disegna(self):
        svg = R.render_svg(_griglia(["@punta B4 ; B4 ; B1"]), "p.md")
        self.assertNotIn(">B1</text>", svg)

    def test_impronta_scrive_dove_cade(self):
        svg = R.render_svg(_griglia(["@impronta D3-F5 ; Il drago cade qui"]), "p.md")
        self.assertIn('class="impronta-arrivo"', svg)
        self.assertIn("cade qui</text>", svg)

    def test_partenza_e_un_cerchio_tratteggiato(self):
        svg = R.render_svg(_griglia(["@partenza E6"]), "p.md")
        self.assertIn('class="partenza"', svg)

    def test_nome_trattino_toglie_la_voce_di_legenda(self):
        celle = [(1, 1, "🔵")]
        con = R.render_svg(_griglia(["@nome 🔵 ; Guardie di prova"], celle), "p.md")
        senza = R.render_svg(_griglia(["@nome 🔵 ; -"], celle), "p.md")
        self.assertIn("Guardie di prova", con)
        self.assertNotIn(">-</text>", senza)
        self.assertNotIn("PG / alleati", senza)


if __name__ == "__main__":
    unittest.main()
