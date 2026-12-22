"""R-238: l'interfaccia locale (interfacce/locale/), il ripiego senza Foundry.

Parla solo con l'API (`scripts/api_rotte.py`), senza importare il motore. Un tool nuovo del
catalogo compare senza codice d'interfaccia (`tool_finto`); l'interfaccia non esce da 127.0.0.1
(`senza_rete`).
"""
from __future__ import annotations

import ast
import contextlib
import hashlib
import http.client
import http.server
import io
import json
import os
import socket
import sys
import tempfile
import threading
import tomllib
import unittest
import urllib.parse
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))

import api_rotte  # noqa: E402
from interfacce.locale import client, moduli, pagine, server  # noqa: E402
from interfacce.locale.server import Interfaccia  # noqa: E402

LOCALE = ROOT / "interfacce" / "locale"
TOKEN = "token-di-prova-lungo"


def _finto(cartella: Path) -> dict:
    """Un tool che il manifest vero non ha: cinque tipi di parametro, stampa gli argomenti."""
    script = cartella / "tool_finto.py"
    script.write_text("import sys\nprint('ARGV', sys.argv[1:])\n", encoding="utf-8")
    def a(nome, tipo, **kw):
        return {"name": nome, "type": tipo, "required": False, "default": None, "choices": None,
                "repeatable": False, "desc": f"parametro {nome}", **kw}
    return {"id": "tool_finto", "path": str(script), "language": "python",
            "args": [a("--nome", "str", required=True), a("--livello", "int"), a("--forza", "float"),
                     a("--attivo", "bool"), a("--scelta", "choice", choices=["uno", "due"]),
                     a("--tag", "str", repeatable=True)],
            "summary": "Tool di prova <b>finto</b>.", "use_case": "prova", "category": "prova",
            "side_effects": {"writes_canon": False, "git_commit": False}, "exit_codes": {"0": "ok"}}


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cat = {"tool_finto": _finto(Path(cls._tmp.name))}
        cls.api = api_rotte.crea_server(cat, False, TOKEN, 0)
        threading.Thread(target=cls.api.serve_forever, daemon=True).start()
        cls.ui = Interfaccia(client.Client(f"http://127.0.0.1:{cls.api.server_address[1]}", TOKEN))
        threading.Thread(target=cls.ui.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        for s in (cls.ui, cls.api):
            s.shutdown()
            s.server_close()
        cls._tmp.cleanup()

    def chiedi(self, metodo, percorso, corpo=None, intest=None):
        c = http.client.HTTPConnection("127.0.0.1", self.ui.porta, timeout=20)
        h = {"Host": f"127.0.0.1:{self.ui.porta}", **(intest or {})}
        if corpo is not None:
            corpo = urllib.parse.urlencode(corpo)
            h["Content-Type"] = "application/x-www-form-urlencoded"
        c.request(metodo, percorso, body=corpo, headers=h)
        r = c.getresponse()
        out = (r.status, r.read().decode(), dict(r.getheaders()))
        c.close()
        return out


class TestToolFinto(Base):
    """Un tool nuovo del catalogo compare nell'interfaccia senza codice nuovo."""

    def test_tool_finto_compare_nell_elenco(self):
        st, corpo, _ = self.chiedi("GET", "/")
        self.assertEqual(st, 200)
        self.assertIn("tool_finto", corpo)
        self.assertIn("1 di 1 tool", corpo)

    def test_tool_finto_ha_un_controllo_per_ogni_tipo(self):
        st, corpo, _ = self.chiedi("GET", "/tool/tool_finto")
        self.assertEqual(st, 200)
        for atteso in ('name="nome"', 'type="number" step="1" name="livello"', 'step="any" name="forza"',
                       'type="checkbox" name="attivo"', "<select", '<option value="due">', 'name="tag"'):
            self.assertIn(atteso, corpo)
        self.assertIn("required", corpo.split('name="nome"')[1][:60])
        self.assertIn("Tool di prova &lt;b&gt;finto&lt;/b&gt;", corpo)  # il testo dell'API non è HTML

    def test_tool_finto_si_esegue_dal_modulo(self):
        st, corpo, _ = self.chiedi("POST", "/tool/tool_finto", {"nome": "Thorik", "livello": "13", "forza": "1.5",
                                                                  "attivo": "1", "scelta": "due", "tag": "a b"},
                                   {"Origin": f"http://127.0.0.1:{self.ui.porta}"})
        self.assertEqual(st, 200)
        self.assertIn("ok", corpo)
        self.assertIn("--nome", corpo)
        self.assertIn("Thorik", corpo)
        self.assertIn("13", corpo)

    def test_tool_finto_parametro_ripetibile_manda_piu_valori(self):
        _, corpo, _ = self.chiedi("GET", "/tool/tool_finto")
        self.assertIn('<textarea rows="3" name="tag"', corpo)
        st, corpo, _ = self.chiedi("POST", "/tool/tool_finto", {"nome": "x", "tag": "uno\r\ndue"},
                                   {"Origin": f"http://127.0.0.1:{self.ui.porta}"})
        self.assertEqual(st, 200)
        self.assertIn("--tag=uno", corpo)
        self.assertIn("--tag=due", corpo)

    def test_tool_finto_htmx_riceve_solo_il_frammento(self):
        _, corpo, _ = self.chiedi("POST", "/tool/tool_finto", {"nome": "x"},
                                  {"HX-Request": "true", "Origin": f"http://127.0.0.1:{self.ui.porta}"})
        self.assertNotIn("<html", corpo)
        self.assertIn("<pre>", corpo)

    def test_tool_finto_htmx_anche_gli_errori_sono_frammenti(self):
        intest = {"HX-Request": "true", "Origin": f"http://127.0.0.1:{self.ui.porta}"}
        for percorso, corpo_inviato, atteso in (("/tool/non_esiste", {}, 404),
                                                ("/tool/tool_finto", {"nome": "x" * 300_000}, 413)):
            with self.subTest(stato=atteso):
                st, corpo, _ = self.chiedi("POST", percorso, corpo_inviato, intest)
                self.assertEqual(st, atteso)
                self.assertNotIn("<html", corpo)

    def test_tool_finto_campo_numerico_sbagliato_e_400(self):
        st, corpo, _ = self.chiedi("POST", "/tool/tool_finto", {"nome": "x", "livello": "tredici"},
                                   {"Origin": f"http://127.0.0.1:{self.ui.porta}"})
        self.assertEqual(st, 400)
        self.assertIn("livello", corpo)

    def test_tool_finto_sconosciuto_e_404(self):
        self.assertEqual(self.chiedi("GET", "/tool/non_esiste")[0], 404)


class TestDifese(Base):
    def test_post_da_un_altro_sito_e_rifiutato(self):
        st, *_ = self.chiedi("POST", "/tool/tool_finto", {"nome": "x"}, {"Origin": "http://evil.example"})
        self.assertEqual(st, 403)

    def test_content_length_ostile_e_400_senza_traccia(self):
        for lunghezza in ("abc", "-5"):
            with self.subTest(lunghezza=lunghezza):
                c = http.client.HTTPConnection("127.0.0.1", self.ui.porta, timeout=10)
                c.request("POST", "/tool/tool_finto", body="", headers={
                    "Host": f"127.0.0.1:{self.ui.porta}", "Origin": f"http://127.0.0.1:{self.ui.porta}",
                    "Content-Length": lunghezza})
                self.assertEqual(c.getresponse().status, 400)

    def test_csp_vieta_base_e_oggetti(self):
        csp = self.chiedi("GET", "/")[2]["Content-Security-Policy"]
        self.assertIn("base-uri 'none'", csp)
        self.assertIn("object-src 'none'", csp)

    def test_host_estraneo_e_rifiutato(self):
        c = http.client.HTTPConnection("127.0.0.1", self.ui.porta, timeout=10)
        c.request("GET", "/", headers={"Host": "evil.example"})
        self.assertEqual(c.getresponse().status, 403)

    def test_intestazioni_di_sicurezza(self):
        _, _, h = self.chiedi("GET", "/")
        self.assertIn("default-src 'self'", h["Content-Security-Policy"])
        self.assertEqual(h["X-Content-Type-Options"], "nosniff")

    def test_il_token_non_arriva_al_browser(self):
        for percorso in ("/", "/tool/tool_finto"):
            self.assertNotIn(TOKEN, self.chiedi("GET", percorso)[1])

    def test_file_statico_sconosciuto_e_404(self):
        self.assertEqual(self.chiedi("GET", "/static/../server.py")[0], 404)
        self.assertEqual(self.chiedi("GET", "/static/htmx.min.js")[0], 200)


class TestSenzaRete(unittest.TestCase):
    """L'interfaccia non esce da 127.0.0.1: funziona con la rete spenta."""

    def test_senza_rete_l_api_deve_stare_su_loopback(self):
        for url in ("http://example.com:8765", "https://127.0.0.1:8765", "http://10.0.0.5:8765",
                    "http://127.0.0.1"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                client.base_sicura(url)
        self.assertEqual(client.base_sicura("http://localhost:8765"), "http://localhost:8765")

    def test_senza_rete_nessuna_risorsa_esterna_nelle_pagine(self):
        corpo = pagine.pagina("t", pagine.elenco([{"name": "x", "description": "d"}]))
        for esterno in ("http://", "https://", "//cdn"):
            self.assertNotIn(esterno, corpo.replace("http://127.0.0.1", ""))

    def test_senza_rete_un_redirect_dell_api_non_si_segue(self):
        class Rimanda(http.server.BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                self.send_response(302)
                self.send_header("Location", "http://127.0.0.1:9/dove-porta-il-token")
                self.end_headers()

            def log_message(self, *a):
                pass

        srv = http.server.HTTPServer(("127.0.0.1", 0), Rimanda)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            with self.assertRaises(client.ErroreApi) as cm:
                client.Client(f"http://127.0.0.1:{srv.server_address[1]}", TOKEN, timeout=3).salute()
            self.assertEqual(cm.exception.stato, 302)
        finally:
            srv.shutdown()
            srv.server_close()

    def test_senza_rete_una_porta_che_non_parla_http_da_un_errore_chiaro(self):
        ascolto = socket.create_server(("127.0.0.1", 0))

        def rispondi():
            c, _ = ascolto.accept()
            with c:
                c.recv(4096)
                c.sendall(b"SSH-2.0-altro\r\n")

        threading.Thread(target=rispondi, daemon=True).start()
        with ascolto, self.assertRaises(client.ErroreApi) as cm:
            client.Client(f"http://127.0.0.1:{ascolto.getsockname()[1]}", TOKEN, timeout=3).salute()
        self.assertEqual(cm.exception.stato, 0)

    def test_senza_rete_api_spenta_da_un_errore_chiaro(self):
        c = client.Client("http://127.0.0.1:1", TOKEN, timeout=2)
        with self.assertRaises(client.ErroreApi) as cm:
            c.salute()
        self.assertEqual(cm.exception.stato, 0)


class TestAvvio(Base):
    def test_porta_occupata_non_lascia_una_traccia(self):
        api = f"http://127.0.0.1:{self.api.server_address[1]}"
        with mock.patch.dict(os.environ, {"DM_API_TOKEN": TOKEN}), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(server.main(["--api", api, "--porta", str(self.ui.porta)]), 1)
        self.assertIn("non parto", err.getvalue())


class TestModuli(unittest.TestCase):
    def test_una_scelta_ripetibile_e_una_selezione_multipla(self):
        ramo = {"type": "string", "enum": ["a", "b", "c"]}
        schema = {"properties": {"solo": {"oneOf": [ramo, {"type": "array", "items": ramo}]}}}
        self.assertIn('<select name="solo" multiple', moduli.modulo(schema, "/tool/x"))
        self.assertEqual(moduli.argomenti(schema, {"solo": "a\nc"}), {"solo": ["a", "c"]})

    def test_htmx_mostra_anche_gli_errori_4xx_e_5xx(self):
        """htmx 2 per difetto non sostituisce il riquadro su 4xx/5xx: l'errore resterebbe muto."""
        conf = json.loads(pagine.CONFIG)
        regole = {r["code"]: r for r in conf["responseHandling"]}
        self.assertTrue(regole["[45].."]["swap"])

    def test_argomenti_converte_nel_tipo_dello_schema(self):
        schema = {"properties": {"n": {"type": "integer"}, "x": {"type": ["number", "null"]},
                                 "l": {"type": "array"}, "o": {"type": "object"}, "b": {"type": "boolean"},
                                 "s": {"type": "string"}}}
        out = moduli.argomenti(schema, {"n": "3", "x": "2.5", "l": "a\n\n b ", "o": '{"k": 1}', "b": "1", "s": " "})
        self.assertEqual(out, {"n": 3, "x": 2.5, "l": ["a", "b"], "o": {"k": 1}, "b": True})

    def test_un_oggetto_che_non_e_json_e_rifiutato(self):
        with self.assertRaises(moduli.ModuloNonValido):
            moduli.argomenti({"properties": {"o": {"type": "object"}}}, {"o": "[1]"})

    def test_il_nome_di_un_campo_ostile_non_rompe_l_html(self):
        h = moduli.modulo({"properties": {'"><script>': {"type": "string", "description": "<i>"}}}, "/tool/x")
        self.assertNotIn("<script>", h)
        self.assertNotIn("<i>", h)


class TestConfine(unittest.TestCase):
    def test_l_interfaccia_non_importa_il_motore(self):
        for f in LOCALE.rglob("*.py"):
            for n in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
                nomi = ([a.name for a in n.names] if isinstance(n, ast.Import)
                        else [n.module or ""] if isinstance(n, ast.ImportFrom) else [])
                for nome in nomi:
                    with self.subTest(file=f.name, importa=nome):
                        self.assertFalse(nome.split(".")[0] in ("dmcore", "scripts", "api_rotte"))

    def test_sha256_di_htmx_come_in_librerie_toml(self):
        lib = tomllib.loads((LOCALE / "LIBRERIE.toml").read_text(encoding="utf-8"))
        for nome, v in lib.items():
            self.assertTrue((LOCALE / v["file_licenza"]).is_file(), nome)
            for f, atteso in v["file"].items():
                self.assertEqual(hashlib.sha256((LOCALE / f).read_bytes()).hexdigest(), atteso, f)


if __name__ == "__main__":
    unittest.main()
