"""R-255: sei schede del Bestiario scrivono le voci della CA e la verifica le controlla davvero (ADR-0126)."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SCHEDE = ("Salvatore.md", "Sonjak.md", "Xal_thor.md", "Conte_Valerius.md", "Azarr_Kul.md",
          "underdark-dovil-runecaster-cr7.md")


def verifica(nome: str) -> dict:
    p = next((ROOT / "Bestiario").rglob(nome))
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "verifica_scheda.py"), str(p), "--json"],
                       capture_output=True, text=True, check=False)
    return json.loads(r.stdout)


class TestVociDellaCA(unittest.TestCase):
    def test_la_ca_si_giudica_e_non_ha_scarti(self):
        for nome in SCHEDE:
            with self.subTest(scheda=nome):
                d = verifica(nome)
                self.assertEqual([v["regola"] for v in d["violazioni"] if v["regola"].startswith("numero.CA")], [])
                self.assertEqual([x["regola"] for x in d["non_verificabili"] if x["regola"] == "numero.CA"], [])

    def test_un_numero_sbagliato_dopo_le_voci_diventa_una_violazione(self):
        """Prova a contrario: con le voci scritte, un +1 in più nella CA non passa."""
        import tempfile
        p = next((ROOT / "Bestiario").rglob("Salvatore.md"))
        testo = p.read_text(encoding="utf-8").replace("\nca: 22\n", "\nca: 23\n", 1)
        with tempfile.TemporaryDirectory() as t:
            q = Path(t) / "Salvatore.md"
            q.write_text(testo, encoding="utf-8")
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "verifica_scheda.py"), str(q), "--json"],
                               capture_output=True, text=True, check=False)
        self.assertTrue([v for v in json.loads(r.stdout)["violazioni"] if v["regola"] == "numero.CA"])


if __name__ == "__main__":
    unittest.main()
