"""R-235: la porta del motore. Banco prima/dopo, difese S-1..S-6, busta, --json di dm.py."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "tests"))

from dmcore import esecutore as e  # noqa: E402
import cattura_uscite_tool as cattura  # noqa: E402

CATALOGO = e.carica()


# -- il banco prima/dopo ------------------------------------------------------
def test_invarianza_descrittori_e_righe_di_comando():
    """I 174 descrittori MCP e le righe di comando sono quelli della foto di prima."""
    assert cattura.main([]) == 0


CAMPIONE = ["build_legend", "claudeignore_deny", "componenti", "indice_prompt",
            "regole_claude", "validate_norme_editoriali"]


def test_invarianza_l_esecutore_riproduce_il_lancio_nudo():
    """La busta ha l'uscita e il codice che si avrebbero lanciando la riga di comando a mano.

    La foto di prima (`uscite-tool-prima.json`) e' la prova una tantum che il refactoring
    non ha cambiato le uscite; qui si tiene viva la proprieta' che conta, senza
    congelare testi che cambiano quando cambia il contenuto del repo.
    """
    for nome in CAMPIONE:
        t = CATALOGO[nome]
        argv = e.costruisci(t, {})
        nudo = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True,
                              env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
        b = e.esegui(t, argv)
        assert b["codice"] == nudo.returncode, nome
        assert b["stdout"] == nudo.stdout, nome
        assert b["stderr"] == nudo.stderr, nome


def test_invarianza_il_server_non_ha_una_copia():
    testo = (ROOT / "scripts" / "mcp_server.py").read_text(encoding="utf-8")
    assert "\ndef esegui" not in testo and "\ndef costruisci" not in testo
    assert "dmcore.esecutore" in testo


# -- la busta -----------------------------------------------------------------
def test_busta_ha_versione_e_campi():
    b = e.chiama(CATALOGO, "sistemi", {})
    assert b["versione"] == e.VERSIONE_BUSTA == 1
    assert {"tool", "ok", "codice", "stdout", "stderr", "durata_s", "troncato",
            "senso_codice", "errore", "messaggio"} <= set(b)
    assert b["ok"] is True and b["codice"] == 0 and b["errore"] is None
    json.dumps(b)  # e' JSON puro


def test_busta_un_codice_diverso_da_zero_e_un_risultato():
    t = {"id": "falso", "exit_codes": {"3": "nessuna proposta"}}
    b = e.esegui(t, [sys.executable, "-c", "import sys; print('x'); sys.exit(3)"])
    assert b["ok"] is False and b["codice"] == 3 and b["senso_codice"] == "nessuna proposta"
    assert e.a_mcp(b)["content"][0]["text"].startswith("[falso: uscita 3 — nessuna proposta]")


# -- le sei difese ------------------------------------------------------------
def test_s1_tool_sconosciuto_e_rifiutato_in_busta():
    b = e.chiama(CATALOGO, "rm_rf", {})
    assert b["errore"] == "rifiuto" and "sconosciuto" in b["messaggio"] and b["codice"] is None


def test_s2_niente_shell():
    b = e.esegui({"id": "t"}, [sys.executable, "-c", "import sys; print(sys.argv[1:])", "a; echo $HOME"])
    assert "a; echo $HOME" in b["stdout"] and "/root" not in b["stdout"]


def test_s3_chiave_sconosciuta_e_rifiutata():
    b = e.chiama(CATALOGO, "sistemi", {"inventata": 1})
    assert b["errore"] == "rifiuto" and "non previsti" in b["messaggio"]


def test_s4_percorso_fuori_dal_repo_e_rifiutato():
    con_path = next(n for n, t in CATALOGO.items() if any(a["type"] == "path" for a in t.get("args", []))
                    and not e._scrive(t))
    t = CATALOGO[con_path]
    chiave = next(e.mcp_key(a["name"]) for a in t["args"] if a["type"] == "path")
    with pytest.raises(e.Rifiuto):
        e.costruisci(t, {**{e.mcp_key(a["name"]): "x" for a in t["args"] if a.get("required")},
                         chiave: "/etc/passwd"})


def test_s5_chi_scrive_non_parte_in_sola_lettura():
    scrivente = next(n for n, t in sorted(CATALOGO.items()) if e._scrive(t))
    b = e.chiama(CATALOGO, scrivente, {}, scrittura=False)
    assert b["errore"] == "rifiuto" and "sola lettura" in b["messaggio"]


def test_s6_timeout_e_taglia():
    b = e.esegui({"id": "lento"}, [sys.executable, "-c", "import time; time.sleep(5)"], timeout=1)
    assert b["errore"] == "timeout" and b["codice"] is None
    b = e.esegui({"id": "lungo"}, [sys.executable, "-c", "print('x' * 5000)"], tetto=100)
    assert b["troncato"] is True and len(b["stdout"]) < 400


# -- dm.py --json -------------------------------------------------------------
@pytest.mark.parametrize("comando", [["sistemi", "--json"], ["doctor", "--json", "--ci"],
                                     ["bestiario", "--json"]])
def test_json_dm_stdout_di_soli_dati(comando):
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "dm.py"), *comando],
                       capture_output=True, text=True, cwd=ROOT, timeout=120)
    dati = json.loads(r.stdout)            # se c'e' una riga di troppo, qui cade
    assert isinstance(dati, dict) and r.returncode in (0, 1)
    if comando[0] == "doctor":
        assert dati["versione"] == 1 and isinstance(dati["controlli"], list) and dati["controlli"]
    if comando[0] == "bestiario":
        assert "estrai" in dati["azioni"]


# -- le annotazioni di sola lettura dicono il vero ---------------------------
SCRIVONO_FILE = ["build_emoji_noto", "dm_dossier", "hype_homebrew", "next_session",
                 "session_recap", "update_xp"]


@pytest.mark.parametrize("nome", SCRIVONO_FILE)
def test_scrittura_di_file_misurata_e_dichiarata(nome):
    """Sei tool che lanciati senza argomenti scrivevano file erano marcati di sola lettura."""
    assert e._scrive(CATALOGO[nome]), nome
    assert e.chiama(CATALOGO, nome, {})["errore"] == "rifiuto"
    assert e.descrittore(nome, CATALOGO[nome])["annotations"]["readOnlyHint"] is False
