"""R-235: la porta del motore. Banco prima/dopo, difese S-1..S-6, busta, --json di dm.py."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "tests"))

from dmcore import esecutore as e  # noqa: E402
import cattura_uscite_tool as cattura  # noqa: E402

CATALOGO = e.carica()
CAMPIONE = ["build_legend", "claudeignore_deny", "componenti", "indice_prompt",
            "regole_claude", "validate_norme_editoriali"]
COMANDI_JSON = [["sistemi", "--json"], ["doctor", "--json", "--ci"], ["bestiario", "--json"]]
SCRIVONO_FILE = ["build_emoji_noto", "dm_dossier", "hype_homebrew", "next_session",
                 "session_recap", "update_xp"]


class TestBancoPrimaDopo(unittest.TestCase):
    def test_invarianza_descrittori_e_righe_di_comando_come_nella_foto(self):
        """I descrittori MCP e le righe di comando sono quelli della foto di prima."""
        self.assertEqual(cattura.main([]), 0)

    def test_invarianza_l_esecutore_riproduce_il_lancio_nudo(self):
        """La busta ha l'uscita e il codice che si avrebbero lanciando la riga a mano.

        La foto di prima (`uscite-tool-prima.json`) e' la prova una tantum che il
        refactoring non ha cambiato le uscite; qui si tiene viva la proprieta' che
        conta, senza congelare testi che cambiano col contenuto del repo.
        """
        for nome in CAMPIONE:
            with self.subTest(nome):
                t = CATALOGO[nome]
                argv = e.costruisci(t, {})
                nudo = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True,
                                      env={**os.environ, "PYTHONIOENCODING": "utf-8"})
                b = e.esegui(t, argv)
                self.assertEqual(b["codice"], nudo.returncode)
                self.assertEqual(b["stdout"], nudo.stdout)
                self.assertEqual(b["stderr"], nudo.stderr)

    def test_invarianza_il_server_non_ha_una_copia(self):
        testo = (ROOT / "scripts" / "mcp_server.py").read_text(encoding="utf-8")
        self.assertNotIn("\ndef esegui", testo)
        self.assertNotIn("\ndef costruisci", testo)
        self.assertIn("dmcore.esecutore", testo)


class TestBusta(unittest.TestCase):
    def test_un_argv_che_il_sistema_non_lancia_e_una_busta_d_errore(self):
        for argomento in ("x" * 3_000_000, "a\x00b"):
            with self.subTest(lunghezza=len(argomento)):
                b = e.esegui({"id": "finto"}, [sys.executable, "-c", "pass", argomento])
                self.assertEqual((b["ok"], b["codice"], b["errore"]), (False, None, "rifiuto"))
                self.assertTrue(b["messaggio"])

    def test_versione_e_campi(self):
        b = e.chiama(CATALOGO, "sistemi", {})
        self.assertEqual(b["versione"], e.VERSIONE_BUSTA)
        self.assertEqual(e.VERSIONE_BUSTA, 1)
        self.assertLessEqual({"tool", "ok", "codice", "stdout", "stderr", "durata_s", "troncato",
                              "senso_codice", "errore", "messaggio"}, set(b))
        self.assertTrue(b["ok"])
        self.assertEqual(b["codice"], 0)
        self.assertIsNone(b["errore"])
        json.dumps(b)  # e' JSON puro

    def test_un_codice_diverso_da_zero_e_un_risultato(self):
        t = {"id": "falso", "exit_codes": {"3": "nessuna proposta"}}
        b = e.esegui(t, [sys.executable, "-c", "import sys; print('x'); sys.exit(3)"])
        self.assertFalse(b["ok"])
        self.assertEqual(b["codice"], 3)
        self.assertEqual(b["senso_codice"], "nessuna proposta")
        self.assertTrue(e.a_mcp(b)["content"][0]["text"].startswith("[falso: uscita 3 — nessuna proposta]"))


class TestDifese(unittest.TestCase):
    def test_s1_tool_sconosciuto_e_rifiutato_in_busta(self):
        b = e.chiama(CATALOGO, "rm_rf", {})
        self.assertEqual(b["errore"], "rifiuto")
        self.assertIn("sconosciuto", b["messaggio"])
        self.assertIsNone(b["codice"])

    def test_s2_niente_shell(self):
        b = e.esegui({"id": "t"}, [sys.executable, "-c", "import sys; print(sys.argv[1:])", "a; echo $HOME"])
        self.assertIn("a; echo $HOME", b["stdout"])
        self.assertNotIn("/root", b["stdout"])

    def test_s3_chiave_sconosciuta_e_rifiutata(self):
        b = e.chiama(CATALOGO, "sistemi", {"inventata": 1})
        self.assertEqual(b["errore"], "rifiuto")
        self.assertIn("non previsti", b["messaggio"])

    def test_s4_percorso_fuori_dal_repo_e_rifiutato(self):
        con_path = next(n for n, t in CATALOGO.items()
                        if any(a["type"] == "path" for a in t.get("args", [])) and not e._scrive(t))
        t = CATALOGO[con_path]
        chiave = next(e.mcp_key(a["name"]) for a in t["args"] if a["type"] == "path")
        with self.assertRaises(e.Rifiuto):
            e.costruisci(t, {**{e.mcp_key(a["name"]): "x" for a in t["args"] if a.get("required")},
                             chiave: "/etc/passwd"})

    def test_s5_chi_scrive_non_parte_in_sola_lettura(self):
        scrivente = next(n for n, t in sorted(CATALOGO.items()) if e._scrive(t))
        b = e.chiama(CATALOGO, scrivente, {}, scrittura=False)
        self.assertEqual(b["errore"], "rifiuto")
        self.assertIn("sola lettura", b["messaggio"])

    def test_s6_timeout_e_taglia(self):
        b = e.esegui({"id": "lento"}, [sys.executable, "-c", "import time; time.sleep(5)"], timeout=1)
        self.assertEqual(b["errore"], "timeout")
        self.assertIsNone(b["codice"])
        b = e.esegui({"id": "lungo"}, [sys.executable, "-c", "print('x' * 5000)"], tetto=100)
        self.assertTrue(b["troncato"])
        self.assertLess(len(b["stdout"]), 400)


class TestJsonDm(unittest.TestCase):
    def test_json_dm_stdout_di_soli_dati(self):
        for comando in COMANDI_JSON:
            with self.subTest(comando=comando):
                r = subprocess.run([sys.executable, str(ROOT / "scripts" / "dm.py"), *comando],
                                   capture_output=True, text=True, cwd=ROOT, timeout=120)
                dati = json.loads(r.stdout)  # se c'e' una riga di troppo, qui cade
                self.assertIsInstance(dati, dict)
                self.assertIn(r.returncode, (0, 1))
                if comando[0] == "doctor":
                    self.assertEqual(dati["versione"], 1)
                    self.assertTrue(dati["controlli"])
                if comando[0] == "bestiario":
                    self.assertIn("estrai", dati["azioni"])


class TestAnnotazioniDiScrittura(unittest.TestCase):
    def test_scrittura_di_file_misurata_e_dichiarata(self):
        """Sei tool che lanciati senza argomenti scrivevano file erano marcati di sola lettura."""
        for nome in SCRIVONO_FILE:
            with self.subTest(nome):
                self.assertTrue(e._scrive(CATALOGO[nome]))
                self.assertEqual(e.chiama(CATALOGO, nome, {})["errore"], "rifiuto")
                self.assertIs(e.descrittore(nome, CATALOGO[nome])["annotations"]["readOnlyHint"], False)


if __name__ == "__main__":
    unittest.main()
