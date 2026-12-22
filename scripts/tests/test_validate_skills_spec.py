"""R-307: il frontmatter delle skill rispetta la specifica Agent Skills.

I casi sono le sonde del confronto con `skills-ref`
(plans/esperimenti/standard-vs-custom-2026-12-21/), più quelli che le sonde non
hanno. Qui non serve `skills-ref`: serve `jsonschema`, che applica lo schema.
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
import tempfile
import unittest
from unittest import mock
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

    def test_la_descrizione_di_soli_spazi_e_un_errore(self):
        errori, _ = esito("prova", skill(descrizione="'   '"))
        self.assertEqual(len(errori), 1, errori)
        self.assertIn("`description`", errori[0])


class LoSchema(unittest.TestCase):
    def test_la_copia_e_byte_per_byte_quella_della_pr_169(self):
        dati = (RADICE / "scripts" / "schemas" / "skill_frontmatter.schema.json").read_bytes()
        self.assertEqual(hashlib.sha256(dati).hexdigest(),
                         "8f3d7da6389111dd35c161f285f237be0477a9b77479e86c1424f4421bbe28d0")

    def test_il_messaggio_e_in_italiano_e_nomina_il_campo(self):
        casi = (
            (skill("license: 1\n"), "campo `license`: deve essere un testo"),
            (skill("metadata: testo\n"), "campo `metadata`: deve essere una mappa"),
            (skill("metadata:\n  versione: 1.0\n"), "campo `metadata.versione`: deve essere un testo"),
            (skill("compatibility: ''\n"), "campo `compatibility`: vuoto"),
            (skill(f"compatibility: {'a' * 501}\n"), "campo `compatibility`: 501 caratteri, oltre i 500"),
            (skill(nome="Prova"), "campo `name`: 'Prova'"),
            ("---\nname: prova\n---\n", "campo `description`: manca"),
        )
        for testo, atteso in casi:
            with self.subTest(atteso):
                errori, _ = esito("prova", testo)
                self.assertIn(f"skills/prova/SKILL.md: {atteso}", "\n".join(errori))

    def test_due_campi_mancanti_due_errori_senza_doppioni(self):
        errori, _ = esito("prova", "---\nlicense: MIT\n---\n")
        self.assertEqual(sum("manca" in e for e in errori), 2, errori)

    def test_il_nome_accentato_lo_schema_non_lo_ammette(self):
        errori, _ = esito("nomè", skill(nome="nomè"))
        self.assertEqual(len(errori), 1, errori)

    def test_in_metadata_numeri_e_date_non_passano(self):
        for valore in ("1.0", "true", "2026-02-03"):
            with self.subTest(valore):
                errori, _ = esito("prova", skill(f"metadata:\n  v: {valore}\n"))
                self.assertEqual(len(errori), 1, errori)

    def test_un_campo_radice_non_stringa_e_un_avviso(self):
        errori, avvisi = esito("prova", skill("1: x\n"))
        self.assertEqual(errori, [])
        self.assertEqual(len(avvisi), 1, avvisi)

    def test_senza_jsonschema_esce_2_e_dice_come_installare(self):
        with mock.patch.dict(sys.modules, {"jsonschema": None}), \
                mock.patch("sys.stderr", new_callable=io.StringIO) as err:
            with self.assertRaises(SystemExit) as fine:
                esito("prova", skill())
        self.assertEqual(fine.exception.code, 2)
        self.assertIn("pip install -r requirements.txt", err.getvalue())


class CasiFuoriDalleSonde(unittest.TestCase):
    def test_campi_presenti_ma_vuoti(self):
        for riga in ("compatibility:\n", "metadata:\n", "allowed-tools:\n"):
            with self.subTest(riga):
                errori, _ = esito("prova", skill(riga))
                self.assertEqual(len(errori), 1, errori)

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


class FuoriDalleSonde(unittest.TestCase):
    """Casi trovati dal revisore fuori dalle sonde."""

    def test_non_validi(self):
        for testo in (
            "---\nname: prova\ndescription: ok --- " + "a" * 2000 + "\n---\n",
            "---\nname: prova\ndescription: x\n# ---\nallowed-tools: [Read]\n---\n",
            "---\nname: prova\ndescription: ok ---\ndescription: due\n---\n",
            "---\nname: prova\ndescription: abc --- def\n",
            "---\nname: prova\ndescription: x\n----\n",
            "--- {name: prova, description: x}\n---\n",
            "---\nname: prova\ndescription: x\nmetadata:\n  1: x\n---\n",
            "---\nname: prova\ndescription: x\nmetadata:\n  true: x\n---\n",
        ):
            with self.subTest(testo=testo[:60]):
                self.assertTrue(esito("prova", testo)[0])

    def test_validi(self):
        for testo in (
            "---\nname: prova\ndescription: \"usa --- qui\"\n---\n",
            "---\nname: prova\n# --- sezione ---\ndescription: x\n---\ncorpo\n",
        ):
            with self.subTest(testo=testo):
                self.assertEqual(esito("prova", testo)[0], [])


class FonteDelloSchema(unittest.TestCase):
    def test_la_copia_dichiara_la_fonte(self):
        fonte = json.loads(vs.FONTE_SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(fonte["sha256_schema"],
                         hashlib.sha256(vs.SCHEMA_FRONTMATTER.read_bytes()).hexdigest())
        self.assertTrue(fonte["commit"] and fonte["data_commit"] and fonte["licenza"])

    def test_avvisa_se_la_fonte_cambia(self):
        fonte = {"sha256_schema": hashlib.sha256(b"S").hexdigest(),
                 "sha256_specifica": hashlib.sha256(b"P").hexdigest(),
                 "url": {"pr": "pr", "main": "main", "spec": "spec"}}
        for pagine, attesi in (
            ({"pr": b"S", "main": None, "spec": b"P"}, 0),
            ({"pr": b"S2", "main": None, "spec": b"P"}, 1),
            ({"pr": b"S", "main": b"S2", "spec": b"P"}, 1),
            ({"pr": b"S", "main": None, "spec": b"P2"}, 1),
        ):
            with self.subTest(pagine=pagine):
                self.assertEqual(len(vs.avvisi_fonte(fonte, pagine.__getitem__)), attesi)

if __name__ == "__main__":
    unittest.main()

