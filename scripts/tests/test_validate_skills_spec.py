"""R-307: il frontmatter delle skill rispetta la specifica Agent Skills.

I casi sono le sonde del confronto con `skills-ref`
(plans/esperimenti/standard-vs-custom-2026-12-21/), più quelli che le sonde non
hanno. Qui non serve la libreria.
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RADICE / "scripts"))
sys.path.insert(0, str(RADICE / "plans" / "esperimenti" / "standard-vs-custom-2026-12-21"))
import confronto_skills_ref as conf  # noqa: E402
import validate_skills as vs  # noqa: E402


def esito(cartella: str, testo: str) -> tuple[list[str], list[str]]:
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "skills" / cartella).mkdir(parents=True)
        (Path(d) / "skills" / cartella / "SKILL.md").write_text(testo, encoding="utf-8")
        return vs.check_skills(Path(d))


def skill(extra: str = "", nome: str = "prova", descrizione: str = "Prova.") -> str:
    return f"---\nname: {nome}\ndescription: {descrizione}\n{extra}---\ncorpo\n"


class Sonde(unittest.TestCase):
    def test_ogni_sonda_non_valida_e_bocciata_e_ogni_valida_passa(self):
        for s in conf.SONDE:
            if s.spec is None:
                continue
            with self.subTest(s.id):
                errori, _ = esito(s.cartella, s.testo)
                self.assertEqual(not errori, s.spec, errori)


class DoveLaSpecificaNonDice(unittest.TestCase):
    def test_la_chiave_doppia_e_un_errore_e_lo_dice(self):
        errori, _ = esito("prova", skill("description: Seconda.\n"))
        self.assertIn("chiave ripetuta", " ".join(errori))

    def test_la_chiave_doppia_annidata_e_un_errore(self):
        errori, _ = esito("prova", skill("metadata:\n  a: x\n  a: y\n"))
        self.assertIn("chiave ripetuta", " ".join(errori))

    def test_il_campo_sconosciuto_e_un_avviso_non_un_errore(self):
        errori, avvisi = esito("prova", skill("versione: 1\n"))
        self.assertEqual(errori, [])
        self.assertIn("versione", " ".join(avvisi))

    def test_la_lettera_accentata_resta_ammessa(self):
        errori, _ = esito("nomè", skill(nome="nomè"))
        self.assertEqual(errori, [])


class CasiFuoriDalleSonde(unittest.TestCase):
    def test_campi_presenti_ma_vuoti(self):
        for riga in ("compatibility:\n", "metadata:\n", "allowed-tools:\n"):
            with self.subTest(riga):
                errori, _ = esito("prova", skill(riga))
                self.assertEqual(len(errori), 1, errori)

    def test_un_numero_in_metadata_passa(self):
        errori, _ = esito("prova", skill("metadata:\n  versione: 1.0\n"))
        self.assertEqual(errori, [])

    def test_una_data_in_metadata_passa_e_una_chiave_non_stringa_no(self):
        errori, _ = esito("prova", skill("metadata:\n  aggiornata: 2026-02-03\n"))
        self.assertEqual(errori, [])
        errori, _ = esito("prova", skill("metadata:\n  1: x\n"))
        self.assertTrue(errori)

    def test_chiavi_di_tipo_diverso_non_sono_ripetute(self):
        errori, _ = esito("prova", skill("metadata:\n  1: x\n  '1': y\n"))
        self.assertNotIn("chiave ripetuta", " ".join(errori))

    def test_un_yaml_che_fa_saltare_il_parser_diventa_un_errore_col_file(self):
        for riga in ("license: 2026-13-45\n", "license: !!bool abc\n"):
            with self.subTest(riga):
                errori, _ = esito("prova", skill(riga))
                self.assertIn("skills/prova/SKILL.md", " ".join(errori))

    def test_nome_non_stringa_non_fa_saltare_il_validatore(self):
        errori, _ = esito("123", skill(nome="123"))
        self.assertTrue(errori)

    def test_una_chiave_composta_e_un_errore_non_un_crash(self):
        errori, _ = esito("prova", skill("? [a]\n: b\n"))
        self.assertTrue(errori)

    def test_le_skill_del_repo_passano_senza_errori(self):
        errori, _ = vs.check_skills(RADICE)
        self.assertEqual(errori, [])


if __name__ == "__main__":
    unittest.main()
