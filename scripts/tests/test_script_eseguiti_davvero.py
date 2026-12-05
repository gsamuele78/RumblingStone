"""R-161: script che i test non facevano girare davvero (coverage < 40% il 2026-12-05).

Ognuno parte come sottoprocesso con i suoi argomenti veri, su dati sintetici o
del repo, e scrive solo in una cartella temporanea. Misura prima: plans/copertura-ci-misura.json.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1]
RADICE = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))
MANIFEST = (RADICE / "07_il Portale Della Forgia Eterna" / "homebrew" / "sessione-notte-e-alba"
            / "ARC07-NOTTE-E-ALBA-GIOCATORI.manifest.json")


def lancia(script, *args):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)],
                          cwd=RADICE, capture_output=True, text=True, timeout=120)


class TestImportWatabou(unittest.TestCase):
    def test_un_dungeon_diventa_una_griglia(self):
        with tempfile.TemporaryDirectory() as d:
            src, out = Path(d) / "d.json", Path(d) / "mappa.md"
            src.write_text(json.dumps({"title": "Prova", "rects": [
                {"x": 0, "y": 0, "w": 4, "h": 3}, {"x": 4, "y": 1, "w": 3, "h": 1}],
                "doors": [{"x": 4, "y": 1}], "notes": [{"ref": "1", "text": "Sala", "pos": {"x": 1, "y": 1}}]}))
            r = lancia("import_watabou.py", src, "-o", out)
            self.assertEqual(r.returncode, 0, r.stderr)
            testo = out.read_text(encoding="utf-8")
            self.assertIn("⬜", testo)
            self.assertIn("Sala", testo)

    def test_senza_rects_e_un_errore(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "d.json"
            src.write_text("{}")
            self.assertNotEqual(lancia("import_watabou.py", src, "-o", Path(d) / "m.md").returncode, 0)


class TestExportBookletPdf(unittest.TestCase):
    def test_elenca_le_schede_senza_browser(self):
        r = lancia("export_booklet_pdf.py", "--list", MANIFEST)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("c1", r.stdout)


class TestVariantiStampa(unittest.TestCase):
    def test_fascicolo_senza_coppie_non_cade(self):
        import varianti_stampa as V
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "CIECO.pdf"
            self.assertEqual(V.fascicolo_cieco([], out, 1), {})
            self.assertFalse(out.exists())  # niente PDF a zero pagine


@pytest.mark.scrive_nel_repo
class TestHypeHomebrew(unittest.TestCase):
    """hype_homebrew rigenera sempre 00-CRONOLOGIA.hb.md nel repo: lo si ripristina."""

    def test_recap_in_veste_homebrewery(self):
        crono = RADICE / "campaign" / "recaps" / "homebrew" / "00-CRONOLOGIA.hb.md"
        copia = crono.read_bytes() if crono.exists() else None
        try:
            with tempfile.TemporaryDirectory() as d:
                out = Path(d) / "r.hb.md"
                r = lancia("hype_homebrew.py", "--recap", "campaign/recaps/recap-2026-05-05.md", "--out", out)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertGreater(len(out.read_text(encoding="utf-8")), 200)
        finally:
            if copia is not None:
                crono.write_bytes(copia)


if __name__ == "__main__":
    unittest.main()
