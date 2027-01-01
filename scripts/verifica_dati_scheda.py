#!/usr/bin/env python3
"""
verifica_dati_scheda.py — una scheda eroe rifatta ha ancora tutti i dati.

La lista (TOML in docs/reference/dati-obbligatori/) nomina ogni dato e ogni
regola che il foglio di partenza dava al giocatore, con la regex che lo cerca,
ancorata alla sua etichetta. Un dato sparito boccia la scheda nuova, a meno che
la lista non lo dichiari [[tolto]] con il perché e il messaggio (cmsg_) che lo
approva. Non giudica la leggibilità, l'impaginazione né se le regole sono giuste.

    python3 scripts/verifica_dati_scheda.py LISTA.toml NUOVA.pdf [--base BASE.pdf]

NUOVA e BASE sono PDF (letti con pdftotext -layout) o .txt. Con --base si
controlla anche che la lista sia quella giusta (sha256 e dati presenti) e si
stampano come AVVISO i numeri della base che nella nuova non si trovano.

Exit: 0 tutti i dati ci sono · 1 manca un dato, o un tolto o la base non
valgono · 2 errore d'uso (file, lista o sezione non trovati).
"""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
import tomllib
from pathlib import Path

CAMPI = ("id", "codice", "base", "sha256", "approvazione", "inizio")
_CMSG = re.compile(r"cmsg_\w+")
_CON_SEGNO = re.compile(r"(?<![\w+])\+\d+")
_ETICHETTA = re.compile(r"([^\W\d_]{4,})\s*:?\s+(\d+)\b")


class ErroreUso(Exception):
    pass


def regex(modello: str, dove: str, flags: int = 0) -> re.Pattern:
    try:
        return re.compile(modello, flags)
    except re.error as e:
        raise ErroreUso(f"{dove}: regex non valida ({e})") from e


def carica(percorso: Path) -> dict:
    try:
        lista = tomllib.loads(percorso.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as e:
        raise ErroreUso(f"{percorso}: {e}") from e
    scheda = lista.get("scheda", {})
    mancano = [c for c in CAMPI if not scheda.get(c)]
    if mancano:
        raise ErroreUso(f"{percorso}: in [scheda] manca {', '.join(mancano)}")
    approvazione = scheda["approvazione"]
    if approvazione != "manca" and not _CMSG.search(approvazione):
        raise ErroreUso(f'{percorso}: approvazione è un id cmsg_ oppure "manca"')
    dati = lista.get("dato", [])
    if not dati or any(not (d.get("id") and d.get("nome") and d.get("cerca")) for d in dati):
        raise ErroreUso(f"{percorso}: servono [[dato]] con id, nome e cerca")
    if len({d["id"] for d in dati}) != len(dati):
        raise ErroreUso(f"{percorso}: due [[dato]] con lo stesso id")
    for d in dati:
        d["_re"] = regex(d["cerca"], f"dato {d['id']}", re.IGNORECASE)
    return lista


def testo(percorso: Path) -> str:
    if not percorso.is_file():
        raise ErroreUso(f"{percorso}: file non trovato")
    if percorso.suffix.lower() == ".txt":
        return percorso.read_text(encoding="utf-8")
    try:
        r = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(percorso.resolve()), "-"],
                           capture_output=True, check=True)
    except FileNotFoundError as e:
        raise ErroreUso("pdftotext non c'è (pacchetto poppler-utils)") from e
    except subprocess.CalledProcessError as e:
        raise ErroreUso(f"{percorso}: pdftotext non lo legge") from e
    return r.stdout.decode("utf-8", errors="replace")


def sezione(grezzo: str, scheda: dict, percorso: Path) -> str:
    """La parte dell'eroe, con i segni uniformati e gli spazi collassati."""
    m = regex(scheda["inizio"], "inizio").search(grezzo)
    if not m:
        raise ErroreUso(f"{percorso}: inizio della sezione non trovato ({scheda['inizio']})")
    fine = None
    if scheda.get("fine"):
        fine = regex(scheda["fine"], "fine").search(grezzo, m.end())
    parte = grezzo[m.start():fine.start() if fine else len(grezzo)]
    parte = parte.replace("\u2212", "-").replace("\u2019", "'").replace("\u00ad", "")
    return " ".join(parte.split())


def numeri(parte: str) -> set[str]:
    coppie = {f"{e.lower()} {n}" for e, n in _ETICHETTA.findall(parte)}
    return set(_CON_SEGNO.findall(parte)) | coppie


def verifica(lista: dict, nuova: Path, base: Path | None) -> int:
    scheda, dati = lista["scheda"], lista["dato"]
    ids = {d["id"] for d in dati}
    problemi: list[str] = []
    tolti: dict[str, dict] = {}
    for t in lista.get("tolto", []):
        nome = t.get("dato", "?")
        if nome not in ids:
            problemi.append(f"tolto «{nome}»: non è un dato della lista")
        elif not t.get("perche"):
            problemi.append(f"tolto «{nome}»: manca il perche")
        elif not _CMSG.search(t.get("approvato", "")):
            problemi.append(f"tolto «{nome}»: approvato non cita un messaggio cmsg_")
        else:
            tolti[nome] = t

    parte = sezione(testo(nuova), scheda, nuova)
    parte_base = None
    if base:
        parte_base = sezione(testo(base), scheda, base)
        impronta = hashlib.sha256(base.read_bytes()).hexdigest()
        if impronta != scheda["sha256"]:
            problemi.append(f"sha256 della base diverso: {impronta}, la lista dice {scheda['sha256']}")
        problemi += [f"lista sbagliata: «{d['id']}» non c'è nella base"
                     for d in dati if not d["_re"].search(parte_base)]

    assenti = [d for d in dati if not d["_re"].search(parte)]
    for d in assenti:
        if d["id"] in tolti:
            t = tolti[d["id"]]
            print(f"tolto (approvato {t['approvato']}): {d['id']}: {t['perche']}")
        else:
            problemi.append(f"MANCA {d['id']}: {d['nome']}")

    if scheda["approvazione"] == "manca":
        print("*** APPROVAZIONE MANCA: nessun messaggio dice che la base di questa lista è quella approvata ***")
    for p in problemi:
        print(p)
    if parte_base is not None:
        spariti = sorted(numeri(parte_base) - numeri(parte))
        if spariti:
            print("AVVISO, numeri della base non trovati (non boccia): " + ", ".join(spariti))
    presenti = len(dati) - len(assenti)
    print(f"{scheda['id']} [{scheda['codice']}] {nuova.name}: {presenti}/{len(dati)} dati presenti, "
          + ("BOCCIATA" if problemi else "ACCETTATA"))
    return 1 if problemi else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    ap.add_argument("lista", type=Path, help="lista TOML dei dati obbligatori")
    ap.add_argument("nuova", type=Path, help="scheda da controllare (.pdf o .txt)")
    ap.add_argument("--base", type=Path, help="foglio di partenza della lista (.pdf o .txt)")
    args = ap.parse_args(argv)
    try:
        return verifica(carica(args.lista), args.nuova, args.base)
    except ErroreUso as e:
        print(f"errore: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
