"""I pilastri di materiale diverso si distinguono col pattern, non solo col
colore (nodo R-147, PR #601). Il mithral e l'adamantio hanno lo stesso
ingombro e la stessa funzione di muro; si leggono l'uno dall'altro anche
stampati in bianco e nero, dove il colore non c'e'.

Decisione DM 3/12 sulla Sala della Forgia Eterna: la colonna nord e' di
mithral (🟪), le altre tre cardinali e i quattro diagonali sono di
adamantio (🔶)."""

import re
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
from dmcore import legenda  # noqa: E402
import render_map_pianta as P  # noqa: E402
import render_map_svg as R  # noqa: E402


def _luminanza(hex_colore: str) -> float:
    """Luminanza relativa (WCAG) di un colore esadecimale #rrggbb."""
    v = [int(hex_colore[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in v]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


class TestAdamantioHaUnSimboloEUnPattern(unittest.TestCase):

    def test_il_pilastro_di_adamantio_e_il_diamante_arancio(self):
        voce = legenda.simboli()["🔶"]
        self.assertEqual(voce["pat"], "t_pillar_adam")
        self.assertIn("t_pillar_adam", legenda.pattern_pesanti(),
                      "un pilastro fa ombra e ha il contorno marcato")
        self.assertIn("adamantio", legenda._dati()["symbols"]["🔶"]["label"].lower())

    def test_il_mithral_resta_com_era(self):
        self.assertEqual(legenda.simboli()["🟪"]["pat"], "t_pillar")

    def test_il_pattern_di_adamantio_esiste_ed_e_dipinto(self):
        self.assertIn("t_pillar_adam", R.PATTERNS)
        self.assertIn("t_pillar_adam", R.Z_ORDER)
        self.assertIn("t_pillar_adam", R.HEAVY_PATS)

    def test_i_due_pattern_sono_strutture_diverse_non_solo_colori_diversi(self):
        """Il mithral e' a righe verticali; l'adamantio ha un tratteggio
        incrociato a diagonali. Una stampa in bianco e nero lo vede."""
        mithral = R.PATTERNS["t_pillar"]
        adam = R.PATTERNS["t_pillar_adam"]
        self.assertNotEqual(mithral, adam)
        self.assertGreaterEqual(len(re.findall(r"stroke=", adam)), 2)
        self.assertGreaterEqual(len(re.findall(r"M[\d.]+ [\d.]+L[\d.]+ [\d.]+", adam)), 2,
                                "l'adamantio ha almeno due tratti diagonali")

    def test_in_bianco_e_nero_i_due_pilastri_restano_distinguibili(self):
        """Il colore di base dei due pilastri deve staccarsi in luminanza:
        se il mithral e l'adamantio finiscono nello stesso grigio, la mappa
        stampata non li distingue piu'. Soglia di contrasto: ΔL ≥ 0,15."""
        lum_m = _luminanza(legenda.simboli()["🟪"]["fill"])
        lum_a = _luminanza(legenda.simboli()["🔶"]["fill"])
        self.assertGreaterEqual(abs(lum_m - lum_a), 0.15)

    def test_la_pianta_tratta_l_adamantio_come_il_mithral(self):
        self.assertIn("t_pillar_adam", P.BLOCCHI)
        self.assertIn("t_pillar_adam", P.COLORE)
        self.assertNotEqual(P.COLORE["t_pillar_adam"], P.COLORE["t_pillar"])
        self.assertNotEqual(P.COLORE["t_pillar_adam"], P.COLORE["t_wall"])


if __name__ == "__main__":
    unittest.main()
