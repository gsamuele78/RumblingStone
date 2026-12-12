"""R-262: il colpo senz'armi e la raffica di colpi del monaco si giudicano dal livello da monaco (SRD, «Monk»)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MONACO = ROOT / "Bestiario" / "mostri" / "monaco-pugno-del-destino-cr7.md"
MAEWEN = ROOT / "Bestiario" / "png" / "Maewen" / "Maewen.md"


def verifica(p: Path) -> dict:
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "verifica_scheda.py"), str(p), "--json"],
                       capture_output=True, text=True, check=False)
    return json.loads(r.stdout)


def con(p: Path, vecchio: str, nuovo: str) -> dict:
    testo = p.read_text(encoding="utf-8")
    assert vecchio in testo, vecchio
    with tempfile.TemporaryDirectory() as t:
        q = Path(t) / p.name
        q.write_text(testo.replace(vecchio, nuovo, 1), encoding="utf-8")
        return verifica(q)


def danno(d: dict, chiave: str) -> list:
    return [v for v in d[chiave] if v["regola"].startswith("numero.danno")]


class ColpoDelMonaco(unittest.TestCase):
    def test_le_due_schede_del_monaco_si_giudicano(self):
        for p in (MONACO, MAEWEN):
            d = verifica(p)
            self.assertEqual(danno(d, "violazioni"), [], p.name)
            self.assertEqual(danno(d, "non_verificabili"), [], p.name)

    def test_un_dado_sbagliato_per_il_livello_diventa_violazione(self):
        """Prova a contrario: un monaco di 7° livello fa 1d8, non 1d10 (SRD, tabella del monaco)."""
        d = con(MONACO, "(1d8+3, ki = magico)", "(1d10+3, ki = magico)")
        self.assertEqual([v["regola"] for v in d["violazioni"]], ["numero.danno.dado"])

    def test_una_forza_sbagliata_diventa_violazione(self):
        """Prova a contrario: For 16 dà +3 al danno del colpo senz'armi, non +4."""
        d = con(MONACO, "(1d8+3, ki = magico)", "(1d8+4, ki = magico)")
        self.assertEqual([v["regola"] for v in d["violazioni"]], ["numero.danno.bonus"])

    def test_il_potenziamento_dei_pugni_si_somma_solo_se_scritto(self):
        """Maewen (monaco 9°, For 11) ha l'amuleto dei pugni potenti +1: +1 torna, +2 no."""
        d = con(MAEWEN, "colpo senz'armi +8/+3 (1d10+1) o raffica", "colpo senz'armi +8/+3 (1d10+2) o raffica")
        self.assertEqual([v["regola"] for v in d["violazioni"]], ["numero.danno.bonus"])


if __name__ == "__main__":
    unittest.main()
