"""esecutore.py — la porta del motore: dal nome di un tool a una busta JSON.

Era dentro `mcp_server.py` (ADR-0012). Dal 20/12/2026 sta qui (R-235, ADR-0181
§1): il server MCP, l'API locale di R-237 e ogni interfaccia futura passano
dallo stesso punto, e le sei difese valgono per tutti e non per uno.

    S-1  solo allowlist   — gli unici eseguibili sono quelli del manifest
    S-2  niente shell     — argv come lista, shell=False, mai interpolazione
    S-3  schema           — tipo, enum, nessuna chiave sconosciuta; prima di partire
    S-4  percorsi         — ogni `path` risolto e confinato sotto la radice del repo
    S-5  read-only        — chi scrive canone o committa non parte senza il permesso
    S-6  tempo e taglia   — timeout 120 s, output al massimo 256 KiB

`esegui()` restituisce la **busta**: un dizionario JSON con `versione`. Chi la
legge controlla `versione` prima di fidarsi dei campi: un campo nuovo non cambia
la versione, un campo tolto o cambiato di senso la alza (ADR-0181 §8).

Solo stdlib.
"""
from __future__ import annotations

import os
import subprocess
import sys
import time
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent
MANIFEST = ROOT / "scripts" / "tools.manifest.json"

if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))
from tools_manifest import mcp_eseguibile, mcp_key, mcp_nome  # noqa: E402  (le regole, condivise)

VERSIONE_BUSTA = 1
TIMEOUT = 120          # S-6
TETTO_OUTPUT = 256 * 1024


# --------------------------------------------------------------------------
# Il catalogo
# --------------------------------------------------------------------------
def carica(manifest: Path = MANIFEST) -> dict[str, dict]:
    """I tool esponibili, indicizzati per nome MCP. **S-1: questa e' l'allowlist.**"""
    dati = json.loads(manifest.read_text(encoding="utf-8"))
    fuori = {}
    spenti: set[str] = set()
    if manifest == MANIFEST:                     # R-317: il tool di un plugin spento non è nel catalogo
        from . import integrazioni
        spenti = integrazioni.tool_spenti()
    for t in dati["tools"]:
        if not mcp_eseguibile(t) or t["id"] in spenti:
            continue
        fuori[mcp_nome(t["id"])] = t
    return fuori


def _scrive(t: dict) -> bool:
    se = t.get("side_effects", {})
    return bool(se.get("writes_canon") or se.get("git_commit"))


def descrittore(nome: str, t: dict) -> dict:
    """La voce `tools/list`: schema + **annotazioni**.

    Le annotazioni sono il pezzo che `docs/tools/mcp-tools.json` non aveva, ed e'
    quello che un client legge per sapere cosa sta per succedere: senza,
    `validate_prosa` e `state_apply` si assomigliano.
    """
    _T = {"int": "integer", "float": "number", "bool": "boolean",
          "path": "string", "str": "string", "choice": "string",
          "subcommand": "string"}
    props, obblig = {}, []
    for a in t.get("args", []):
        s: dict[str, Any] = {"type": _T.get(a["type"], "string"), "description": a["desc"]}
        if a.get("choices"):
            s["enum"] = a["choices"]
        if a.get("repeatable"):
            s = {"oneOf": [s, {"type": "array", "items": s}],
                 "description": a["desc"]}
        props[mcp_key(a["name"])] = s
        if a.get("required"):
            obblig.append(mcp_key(a["name"]))
    se = t.get("side_effects", {})
    descr = t["summary"]
    if _scrive(t):
        descr += ("  ⚠️ Scrive contenuto del repo" +
                  (" e fa commit git" if se.get("git_commit") else "") +
                  ": parte solo se il server è stato avviato con --allow-write.")
    return {
        "name": nome,
        "description": descr,
        "inputSchema": {"type": "object", "properties": props,
                        "required": obblig, "additionalProperties": False},
        "annotations": {
            "title": t["id"],
            "readOnlyHint": not _scrive(t),
            "destructiveHint": bool(se.get("git_commit")),
            "idempotentHint": bool(t.get("idempotent")),
            "openWorldHint": bool(se.get("network")),
        },
    }


scrive = _scrive


# --------------------------------------------------------------------------
# Dagli argomenti alla riga di comando
# --------------------------------------------------------------------------
class Rifiuto(ValueError):
    """La chiamata non parte. Il messaggio va all'utente: dice **cosa** e **perche'**."""


def _path_sicuro(valore: str, chiave: str) -> str:
    """**S-4**: un percorso resta dentro il repo. Risolto, non solo guardato."""
    radice = os.path.realpath(ROOT)
    completo = os.path.realpath(os.path.join(radice, valore))
    if completo != radice and not completo.startswith(radice + os.sep):
        raise Rifiuto(f"«{chiave}»: il percorso «{valore}» esce dalla radice del "
                      f"repo. I tool girano solo su file di questo repo.")
    return os.path.relpath(completo, radice)


def _valida(valore: Any, a: dict, chiave: str) -> list[str]:
    """**S-3**: tipo ed `enum`. Restituisce i pezzi gia' pronti come stringa."""
    tipo = a["type"]
    if tipo == "bool":
        if not isinstance(valore, bool):
            raise Rifiuto(f"«{chiave}» vuole vero/falso, non {type(valore).__name__}")
        return []
    valori = valore if isinstance(valore, list) else [valore]
    if len(valori) > 1 and not a.get("repeatable"):
        raise Rifiuto(f"«{chiave}» non è ripetibile")
    fuori = []
    for v in valori:
        if tipo == "int":
            if isinstance(v, bool) or not isinstance(v, int):
                raise Rifiuto(f"«{chiave}» vuole un intero")
        elif tipo == "float":
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                raise Rifiuto(f"«{chiave}» vuole un numero")
        elif not isinstance(v, (str, int, float)):
            raise Rifiuto(f"«{chiave}» vuole una stringa")
        s = str(v)
        if a.get("choices") and s not in a["choices"]:
            raise Rifiuto(f"«{chiave}»: «{s}» non è fra {', '.join(a['choices'])}")
        fuori.append(_path_sicuro(s, chiave) if tipo == "path" else s)
    return fuori


def costruisci(t: dict, argomenti: dict[str, Any]) -> list[str]:
    """La riga di comando, come **lista** (S-2: mai una stringa, mai una shell)."""
    per_chiave = {mcp_key(a["name"]): a for a in t.get("args", [])}
    sconosciute = set(argomenti) - set(per_chiave)
    if sconosciute:
        raise Rifiuto("argomenti non previsti: " + ", ".join(sorted(sconosciute)))
    for chiave, a in per_chiave.items():
        if a.get("required") and chiave not in argomenti:
            raise Rifiuto(f"manca l'argomento obbligatorio «{chiave}»")

    # ⚠️ **Non** da `invocation`: quella e' una riga d'esempio per gli umani, e
    # mescola il comando con segnaposto e flag di comodo — `MANIFEST.json`,
    # `<cartella>`, `--all`, `--check`. Nove tool su quarantasei ne hanno uno, e
    # passarla verbatim vorrebbe dire lanciare `--all` che nessuno ha chiesto.
    # Il fatto a macchina sono `path` e `language`.
    argv = ([sys.executable] if t["language"] == "python" else []) + [str(ROOT / t["path"])]
    # Con argparse le opzioni del parser principale vanno PRIMA del sottocomando
    # e quelle del sottocomando DOPO («coerenza_campagna fatti --state»): prima
    # del nome il parser principale le rifiuta. Il manifest lo dice con l'ordine
    # degli argomenti: un'opzione elencata prima del sottocomando e' del parser
    # principale (riscontro_srd --cache), una elencata dopo e' sua (ADR-0125).
    sotto_visto = not any(a["type"] == "subcommand" for a in per_chiave.values())
    prima: list[str] = []
    sotto: list[str] = []
    opzioni: list[str] = []
    posizionali: list[str] = []
    for chiave, a in per_chiave.items():          # l'ordine e' quello del manifest
        if a["type"] == "subcommand":
            sotto_visto = True
        if chiave not in argomenti:
            continue
        pezzi = _valida(argomenti[chiave], a, chiave)
        flag = a["name"].split("/")[0]
        if a["type"] == "subcommand":
            sotto.extend(pezzi)
            continue
        dove = opzioni if sotto_visto else prima
        if not flag.startswith("-"):
            posizionali.extend(pezzi)
            continue
        if a["type"] == "bool":
            if argomenti[chiave]:
                dove.append(flag)
            continue
        # `--flag=valore` e non `--flag valore`: un valore che comincia per «-»
        # verrebbe letto come un'altra opzione, ed e' il modo in cui un argomento
        # si trasforma in un comando.
        dove.extend(f"{flag}={p}" for p in pezzi)
    argv += prima + sotto + opzioni
    if posizionali:
        # `--` chiude le opzioni: da qui in poi sono valori, anche se cominciano
        # per «-». argparse lo capisce, ed e' la stessa difesa di sopra.
        argv.append("--")
        argv.extend(posizionali)
    return argv


# --------------------------------------------------------------------------
# L'esecuzione e la busta
# --------------------------------------------------------------------------
def _tronca(s: str, tetto: int) -> tuple[str, int]:
    if len(s) <= tetto:
        return s, 0
    return s[:tetto] + f"\n… [troncato: {len(s) - tetto} byte in più]", len(s) - tetto


def esegui(t: dict, argv: list[str], timeout: int = TIMEOUT,
           tetto: int = TETTO_OUTPUT) -> dict:
    """Lancia e restituisce la **busta**. Un'uscita ≠ 0 e' un risultato, non un guasto.

    Campi (versione 1): `versione`, `tool`, `ok`, `codice` (None se non e' partito
    o non ha finito), `stdout`, `stderr`, `durata_s`, `troncato`, `senso_codice`
    (cosa vuole dire quel codice secondo il manifest), `errore` (None, «timeout»,
    «eseguibile_mancante» o «rifiuto»), `messaggio`.
    """
    busta: dict[str, Any] = {
        "versione": VERSIONE_BUSTA, "tool": t["id"], "ok": False, "codice": None,
        "stdout": "", "stderr": "", "durata_s": 0.0, "troncato": False,
        "senso_codice": None, "errore": None, "messaggio": None,
    }
    inizio = time.monotonic()
    try:
        esito = subprocess.run(                       # S-2: shell=False (difetto)
            argv, cwd=ROOT, capture_output=True, text=True, timeout=timeout,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )
    except subprocess.TimeoutExpired:
        busta.update(errore="timeout", timeout_s=timeout, durata_s=round(time.monotonic() - inizio, 2),
                     messaggio=f"⏱ «{t['id']}» non ha finito entro {timeout} s ed è stato fermato.")
        return busta
    except FileNotFoundError:
        busta.update(errore="eseguibile_mancante",
                     messaggio=f"✗ eseguibile non trovato per «{t['id']}»: {argv[0]}")
        return busta
    except (OSError, ValueError) as exc:  # argv troppo lungo (E2BIG) o con un byte nullo
        busta.update(errore="rifiuto",
                     messaggio=f"✗ «{t['id']}» non si lancia: {getattr(exc, 'strerror', None) or exc}")
        return busta
    corpo, tagliato = _tronca(esito.stdout or "", tetto)
    errore, tagliato_e = _tronca(esito.stderr or "", tetto // 4)
    busta.update(
        ok=esito.returncode == 0, codice=esito.returncode, stdout=corpo, stderr=errore,
        durata_s=round(time.monotonic() - inizio, 2), troncato=bool(tagliato or tagliato_e),
        senso_codice=t.get("exit_codes", {}).get(str(esito.returncode)),
    )
    return busta


def a_mcp(busta: dict, id_tool: str | None = None) -> dict:
    """La busta nella forma che il protocollo MCP si aspetta (testo, `isError`)."""
    if busta["errore"]:
        return {"isError": True, "content": [{"type": "text", "text": busta["messaggio"]}]}
    testo = busta["stdout"]
    if busta["stderr"].strip():
        testo += ("\n" if testo else "") + "— stderr —\n" + busta["stderr"]
    if busta["codice"] != 0:
        # Il manifest sa gia' cosa vuol dire il codice 3 di suggest_encounter.
        # Tradurlo e' la differenza fra un agente che ritenta a caso e uno che
        # cambia parametri.
        senso = busta["senso_codice"]
        testa = f"uscita {busta['codice']}" + (f" — {senso}" if senso else "")
        testo = f"[{busta['tool']}: {testa}]\n" + testo
    return {
        "isError": busta["codice"] != 0,
        "content": [{"type": "text", "text": testo or f"[{busta['tool']}: nessun output]"}],
        "_durata": busta["durata_s"], "_codice": busta["codice"],
    }


# --------------------------------------------------------------------------
# Le difese S-1, S-5, S-7 e la chiamata per nome
# --------------------------------------------------------------------------
def controlla(catalogo: dict[str, dict], nome: str | None, argomenti: dict[str, Any] | None,
              scrittura: bool = False) -> dict:
    """S-1, S-5 e S-7 (ADR-0148): restituisce il tool, o solleva `Rifiuto` col perche'."""
    t = catalogo.get(nome)
    if t is None:                                           # S-1
        raise Rifiuto(f"tool sconosciuto: «{nome}». Sono esposti solo i tool "
                      f"dichiarati in scripts/tools.manifest.json.")
    if _scrive(t) and not scrittura:                        # S-5
        raise Rifiuto(
            f"«{nome}» scrive contenuto del repo"
            + (" e fa commit git" if t["side_effects"].get("git_commit") else "")
            + ". Il server è avviato in sola lettura: il canone si scrive su "
              "un branch di gruppo con l'occhio del DM sopra (ADR-0007). "
              "Per abilitarlo: riavviare con --allow-write.")
    vietati = set(t["side_effects"].get("mcp_vietati", []))     # S-7, ADR-0148
    if vietati:
        # il sottocomando è un argomento posizionale («comando») o di tipo subcommand
        sotto = {mcp_key(a["name"]) for a in t.get("args", [])
                 if a["type"] == "subcommand" or not a["name"].startswith("-")}
        chiesti = {v for k, v in (argomenti or {}).items()
                   if k in sotto and isinstance(v, str)}
        if chiesti & vietati:
            # il motivo è quello del manifest del tool: il server non lo indovina
            note = str(t["side_effects"].get("notes") or "").strip()
            raise Rifiuto(
                f"«{nome} {' '.join(sorted(chiesti & vietati))}» è fuori dalla sola lettura "
                "del server (mcp_vietati nel manifest)"
                + (f". Dal manifest: {note.rstrip('.')}." if note else
                   ": ha effetti che il server non lascia partire.")
                + " Dal server MCP non parte, nemmeno con --allow-write: si lancia a mano "
                  "dalla shell.")
    return t


def chiama(catalogo: dict[str, dict], nome: str, argomenti: dict[str, Any] | None = None,
           scrittura: bool = False, timeout: int = TIMEOUT) -> dict:
    """Dal nome alla busta, con tutte le difese. Un rifiuto e' una busta con `errore: rifiuto`."""
    try:
        t = controlla(catalogo, nome, argomenti, scrittura)
        argv = costruisci(t, argomenti or {})
    except Rifiuto as e:
        return {"versione": VERSIONE_BUSTA, "tool": nome, "ok": False, "codice": None,
                "stdout": "", "stderr": "", "durata_s": 0.0, "troncato": False,
                "senso_codice": None, "errore": "rifiuto", "messaggio": str(e)}
    return esegui(t, argv, timeout)
