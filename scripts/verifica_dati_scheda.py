#!/usr/bin/env python3
"""
verifica_dati_scheda.py — una scheda eroe rifatta ha ancora tutti i dati.

La lista di un eroe (TOML in docs/reference/dati-obbligatori/) nomina ogni dato
e ogni regola che la sua scheda deve dare al giocatore, con il contesto
(comune, hammerfist, prove), la fonte e la regex che lo cerca, ancorata alla sua
etichetta. Le regole uguali per tutti stanno in un file incluso. Un dato
assente boccia la scheda, a meno che la lista non lo dichiari [[tolto]] con il
perché e il messaggio (cmsg_) che lo approva. Non giudica la leggibilità,
l'impaginazione né se le regole sono giuste.

    python3 scripts/verifica_dati_scheda.py LISTA.toml SCHEDA.pdf \
        --contesto hammerfist|prove [--base BASE.pdf] [--mutazioni]

SCHEDA e BASE sono PDF (letti con pdftotext -layout) o .txt. Con --base si
controlla che la lista sia quella giusta (sha256, e i dati che citano la base
come fonte ci sono) e si stampano come AVVISO i numeri della base che nella
scheda non si trovano. Con --mutazioni si toglie dalla sezione dell'eroe una
riga alla volta e un numero alla volta, e si conta quante mancanze il controllo
vede: è la misura di quanto la lista copre quella scheda.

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
CONTESTI = ("comune", "hammerfist", "prove")
_NUMERO = re.compile(r"\+?\d+")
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


def toml(percorso: Path) -> dict:
    try:
        return tomllib.loads(percorso.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as e:
        raise ErroreUso(f"{percorso}: {e}") from e


def carica(percorso: Path, contesto: str) -> dict:
    """La lista dell'eroe più i file inclusi, coi soli dati del contesto."""
    lista = toml(percorso)
    scheda = lista.get("scheda", {})
    mancano = [c for c in CAMPI if not scheda.get(c)]
    if mancano:
        raise ErroreUso(f"{percorso}: in [scheda] manca {', '.join(mancano)}")
    for chiave in ("approvazione", f"approvazione_{contesto}"):
        v = scheda.get(chiave, "manca")
        if v != "manca" and not _CMSG.search(v):
            raise ErroreUso(f'{percorso}: {chiave} è un id cmsg_ oppure "manca"')
    dati = list(lista.get("dato", []))
    for nome in scheda.get("include", []):
        dati += toml(percorso.parent / nome).get("dato", [])
    richiesti = ("id", "nome", "cerca", "contesto", "fonte")
    if not dati or any(not all(d.get(c) for c in richiesti) for d in dati):
        raise ErroreUso(f"{percorso}: servono [[dato]] con {', '.join(richiesti)}")
    if any(d["contesto"] not in CONTESTI for d in dati):
        raise ErroreUso(f"{percorso}: contesto è uno di {', '.join(CONTESTI)}")
    tutti = {d["id"] for d in dati}
    dati = [d for d in dati if d["contesto"] in ("comune", contesto)]
    if not dati or len({d["id"] for d in dati}) != len(dati):
        raise ErroreUso(f"{percorso}: dati assenti o con lo stesso id nel contesto {contesto}")
    for d in dati:
        d["_re"] = regex(d["cerca"], f"dato {d['id']}", re.IGNORECASE)
    lista["dato"], lista["tutti"] = dati, tutti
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
    """La parte dell'eroe (con le righe), preceduta dalla testata della sua pagina."""
    m = regex(scheda["inizio"], "inizio").search(grezzo)
    if not m:
        raise ErroreUso(f"{percorso}: inizio della sezione non trovato ({scheda['inizio']})")
    fine = None
    if scheda.get("fine"):
        fine = regex(scheda["fine"], "fine").search(grezzo, m.end())
    parte = grezzo[m.start():fine.start() if fine else len(grezzo)]
    if scheda.get("testata"):
        prima = list(regex(scheda["testata"], "testata").finditer(grezzo, 0, m.start()))
        if prima:
            parte = prima[-1].group(0) + "\n" + parte
    return parte


def piatto(parte: str) -> str:
    """Segni uniformati e spazi collassati: è il testo in cui si cerca."""
    parte = parte.replace("\u2212", "-").replace("\u2019", "'").replace("\u00ad", "")
    return " ".join(parte.split())


def assenti_in(dati: list[dict], parte: str) -> set[str]:
    p = piatto(parte)
    return {d["id"] for d in dati if not d["_re"].search(p)}


def mutazioni(dati: list[dict], parte: str) -> dict:
    """Toglie una riga alla volta, poi un numero alla volta: quante si vedono.

    Si vede quando sparisce almeno un dato in più di quelli che già mancavano.
    """
    base = assenti_in(dati, parte)
    righe = parte.split("\n")
    casi = {
        "righe": [(r.strip(), "\n".join(righe[:i] + righe[i + 1:]))
                  for i, r in enumerate(righe) if r.strip()],
        "numeri": [(" ".join(parte[max(0, m.start() - 30):m.end() + 15].split()) + f"  [{m.group()}]",
                    parte[:m.start()] + parte[m.end():])
                   for m in _NUMERO.finditer(parte)],
    }
    esito = {}
    for tipo, lista in casi.items():
        inosservati = [cosa for cosa, mutato in lista if not assenti_in(dati, mutato) - base]
        esito[tipo] = (len(lista) - len(inosservati), len(lista), inosservati)
    return esito


def numeri(parte: str) -> set[str]:
    coppie = {f"{e.lower()} {n}" for e, n in _ETICHETTA.findall(parte)}
    return set(_CON_SEGNO.findall(parte)) | coppie


def verifica(lista: dict, nuova: Path, base: Path | None, contesto: str) -> int:
    scheda, dati = lista["scheda"], lista["dato"]
    problemi: list[str] = []
    tolti: dict[str, dict] = {}
    for t in lista.get("tolto", []):
        nome = t.get("dato", "?")
        if nome not in lista["tutti"]:
            problemi.append(f"tolto «{nome}»: non è un dato della lista")
        elif not t.get("perche"):
            problemi.append(f"tolto «{nome}»: manca il perche")
        elif not _CMSG.search(t.get("approvato", "")):
            problemi.append(f"tolto «{nome}»: approvato non cita un messaggio cmsg_")
        else:
            tolti[nome] = t

    parte = piatto(sezione(testo(nuova), scheda, nuova))
    parte_base = None
    if base:
        parte_base = piatto(sezione(testo(base), scheda, base))
        impronta = hashlib.sha256(base.read_bytes()).hexdigest()
        if impronta != scheda["sha256"]:
            problemi.append(f"sha256 della base diverso: {impronta}, la lista dice {scheda['sha256']}")
        problemi += [f"lista sbagliata: «{d['id']}» non c'è nella base"
                     for d in dati
                     if Path(scheda["base"]).name in d["fonte"] and not d["_re"].search(parte_base)]

    assenti = [d for d in dati if not d["_re"].search(parte)]
    for d in assenti:
        if d["id"] in tolti:
            t = tolti[d["id"]]
            print(f"tolto (approvato {t['approvato']}): {d['id']}: {t['perche']}")
        else:
            problemi.append(f"MANCA {d['id']}: {d['nome']} ({d['fonte']})")

    approvazione = scheda.get(f"approvazione_{contesto}", scheda["approvazione"])
    if approvazione == "manca":
        print(f"*** APPROVAZIONE MANCA: nessun messaggio approva i dati del contesto {contesto} ***")
    for p in problemi:
        print(p)
    if parte_base is not None:
        spariti = sorted(numeri(parte_base) - numeri(parte))
        if spariti:
            print("AVVISO, numeri della base non trovati (non boccia): " + ", ".join(spariti))
    presenti = len(dati) - len(assenti)
    print(f"{scheda['id']} [{scheda['codice']}] {contesto}, {nuova.name}: {presenti}/{len(dati)} dati presenti, "
          + ("BOCCIATA" if problemi else "ACCETTATA"))
    return 1 if problemi else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    ap.add_argument("lista", type=Path, help="lista TOML dei dati obbligatori")
    ap.add_argument("nuova", type=Path, help="scheda da controllare (.pdf o .txt)")
    ap.add_argument("--contesto", required=True, choices=CONTESTI[1:], help="dove si usa la scheda")
    ap.add_argument("--base", type=Path, help="foglio di partenza della lista (.pdf o .txt)")
    ap.add_argument("--mutazioni", action="store_true",
                    help="misura quante righe e numeri tolti il controllo vede")
    args = ap.parse_args(argv)
    try:
        lista = carica(args.lista, args.contesto)
        if not args.mutazioni:
            return verifica(lista, args.nuova, args.base, args.contesto)
        parte = sezione(testo(args.nuova), lista["scheda"], args.nuova)
        for tipo, (viste, tot, inosservati) in mutazioni(lista["dato"], parte).items():
            print(f"{tipo}: {viste}/{tot} viste ({100 * viste // max(tot, 1)}%)")
            for cosa in inosservati[:5]:
                print(f"  passa inosservato: {cosa[:110]}")
        return 0
    except ErroreUso as e:
        print(f"errore: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
