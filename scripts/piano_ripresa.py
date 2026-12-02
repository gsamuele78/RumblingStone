#!/usr/bin/env python3
"""piano_ripresa.py — legge e misura il registro `plans/PIANO-RIPRESA-ORCHESTRATA.md`.

Il registro tiene il lavoro rimasto come punti con casella (ADR-0161):

    - [ ] **R-004** Titolo
      - Resp: chi · Dip: R-001, R-002 · Dal: 2026-11-30 · Fonte: dove
      - Chiusura: quando è fatto
      - Misura: `comando` oppure «non verificabile: motivo»

Caselle: ` ` aperto, `~` in corso, `!` fermo su una scelta o una prova esterna,
`x` fatto. Questo script misura e controlla; non scrive niente.

Il registro è **rotto** (`--check` esce 1) se: un id è doppio; una dipendenza
non esiste, o si chiude su se stessa in un ciclo; manca un campo
(Resp, Dip, Dal, Chiusura, Misura); `Dal` non è una data; `Misura` non ha un
comando fra apici inversi né la formula «non verificabile»; ci sono più
punti `~` del limite (WIP, 1); un punto `x` ha una dipendenza non `x`.

    python3 scripts/piano_ripresa.py                 # tabella delle metriche
    python3 scripts/piano_ripresa.py --json          # tutto, per il workflow
    python3 scripts/piano_ripresa.py --check         # solo il cancello
    python3 scripts/piano_ripresa.py --github        # PR aperte non citate nel piano
    python3 scripts/piano_ripresa.py --oggi 2026-12-02

Senza `--github` la deriva si legge da `plans/lavoro-in-corso.json` (PR dei
filoni). Con `gh` assente o in errore dice «non misurato» e non cambia l'uscita.

Il registro è un **DAG a due livelli** (ADR-0161, regola 8). Ogni punto ha
`Padre:` (una ondata A-H o un altro punto): è l'albero che dice dove sta.
`Dip:` sono gli archi fra punti: possono attraversare i rami, mai chiudersi in
un ciclo. Un punto `x` vale solo con `Visto: #PR o SHA · data · chi` (la prova).
Lo stato di una ondata si calcola dai figli; non si scrive. Un thread entra nel
piano col campo `Thread:` di un punto: `--thread FILE.json` (elenco dei titoli
dei thread) rifiuta i thread non agganciati.

    python3 scripts/piano_ripresa.py --mermaid      # il grafo, da incollare nella documentazione
    python3 scripts/piano_ripresa.py --thread titoli.json --check
    python3 scripts/piano_ripresa.py --rientro [--thread titoli.json]   # dove il lavoro ha deviato e come riportarlo
    python3 scripts/piano_ripresa.py --ordine       # i punti pronti, le card che attendono Jfs, i bloccati (per il coordinatore)

Un punto `!` che attende Jfs porta `Card: cmsg_…`; senza, `--rientro` lo segnala (regola 9).

`--check` vale anche con `--mermaid` e `--rientro`; un `--thread` illeggibile
o che non sia una lista di stringhe esce 2.

Exit: 0 registro integro (anche con punti aperti: è una misura) · 1 registro
rotto sotto `--check` · 2 errore d'uso (file mancante). Solo stdlib.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
PIANO = Path("plans") / "PIANO-RIPRESA-ORCHESTRATA.md"
LAVORO = Path("plans") / "lavoro-in-corso.json"
WIP = 1
SOGLIA_FERMO = 14
SOGLIA_ETA = 30
CAMPI = ("Resp", "Dip", "Dal", "Chiusura", "Misura")
STATI = {" ": "aperto", "~": "in corso", "!": "fermo", "x": "fatto"}

RE_PUNTO = re.compile(r"^- \[(.)\] \*\*(R-\d+)\*\* (.+)$")
RE_RIGA = re.compile(r"^  - (.+)$")
RE_CAMPO = re.compile(r"(?:^|\s·\s)(Resp|Dip|Dal|Fonte|Padre|Visto|Thread|Card): ")
RE_ONDATA = re.compile(r"^## .*Ondata ([A-Z])\b")
RE_PROVA = re.compile(r"(?:#\d+|\b[0-9a-f]{7,40}\b)")
RE_CHIUSURA = re.compile(r"^(Chiusura|Misura): (.*)$")
RE_ID = re.compile(r"R-\d+")


def leggi(testo: str) -> list[dict]:
    punti: list[dict] = []
    corrente: dict | None = None
    for riga in testo.splitlines():
        m = RE_PUNTO.match(riga)
        if m:
            corrente = {"stato": m.group(1), "id": m.group(2), "titolo": m.group(3), "campi": {}}
            punti.append(corrente)
            continue
        if corrente is None:
            continue
        m = RE_RIGA.match(riga)
        if not m:
            if riga.strip() and not riga.startswith("  "):
                corrente = None
            continue
        corpo = m.group(1)
        mc = RE_CHIUSURA.match(corpo)
        if mc:
            corrente["campi"][mc.group(1)] = mc.group(2).strip()
            continue
        parti = RE_CAMPO.split(corpo)
        # parti: ['', chiave, valore, chiave, valore, ...]
        for i in range(1, len(parti) - 1, 2):
            corrente["campi"][parti[i]] = parti[i + 1].strip()
    return punti


def dipendenze(p: dict) -> list[str]:
    return RE_ID.findall(p["campi"].get("Dip", ""))


def controlla(punti: list[dict], ondate: set[str] | None = None) -> list[str]:
    errori: list[str] = []
    ids = [p["id"] for p in punti]
    for i in sorted({i for i in ids if ids.count(i) > 1}):
        errori.append(f"{i}: id doppio")
    per_id = {p["id"]: p for p in punti}
    for p in punti:
        i = p["id"]
        if p["stato"] not in STATI:
            errori.append(f"{i}: casella «{p['stato']}» sconosciuta")
        for c in CAMPI:
            if not p["campi"].get(c):
                errori.append(f"{i}: manca il campo {c}")
        try:
            dt.date.fromisoformat(p["campi"].get("Dal", ""))
        except ValueError:
            if p["campi"].get("Dal"):
                errori.append(f"{i}: Dal «{p['campi']['Dal']}» non è una data AAAA-MM-GG")
        mis = p["campi"].get("Misura", "")
        if mis and "`" not in mis and "non verificabile" not in mis:
            errori.append(f"{i}: Misura senza comando fra apici né «non verificabile»")
        padre = p["campi"].get("Padre", "").strip()
        if ondate is not None:
            if not padre:
                errori.append(f"{i}: orfano, manca Padre")
            elif padre not in ondate and padre not in per_id:
                errori.append(f"{i}: Padre «{padre}» non è un'ondata né un punto")
            elif padre == i:
                errori.append(f"{i}: è padre di se stesso")
        if p["stato"] == "x" and ondate is not None and not RE_PROVA.search(p["campi"].get("Visto", "")):
            errori.append(f"{i}: è fatto ma il Visto non ha una prova (#PR o SHA)")
        for d in dipendenze(p):
            if d not in per_id:
                errori.append(f"{i}: dipendenza {d} inesistente")
            elif d == i:
                errori.append(f"{i}: dipende da se stesso")
            elif p["stato"] == "x" and per_id[d]["stato"] != "x":
                errori.append(f"{i}: è fatto ma {d} non lo è")
    # cicli
    visitati: dict[str, int] = {}

    def visita(i: str, via: list[str]) -> None:
        if visitati.get(i) == 2:
            return
        if visitati.get(i) == 1:
            errori.append("ciclo: " + " → ".join(via[via.index(i):] + [i]))
            return
        visitati[i] = 1
        for d in dipendenze(per_id[i]):
            if d in per_id and d != i:
                visita(d, via + [i])
        visitati[i] = 2

    for i in per_id:
        visita(i, [])
    # cicli nei Padre
    for p in punti:
        visto, c = set(), p["id"]
        while c in per_id and per_id[c]["campi"].get("Padre") in per_id:
            if c in visto:
                errori.append(f"ciclo nei Padre: {p['id']}")
                break
            visto.add(c)
            c = per_id[c]["campi"]["Padre"]
    in_corso = [p["id"] for p in punti if p["stato"] == "~"]
    if len(in_corso) > WIP:
        errori.append(f"WIP {len(in_corso)} > {WIP}: {', '.join(in_corso)}")
    return errori


def ondate_del_testo(testo: str) -> set[str]:
    return {m.group(1) for r in testo.splitlines() if (m := RE_ONDATA.match(r))}


def radice_ondata(p: dict, per_id: dict, ondate: set[str]) -> str:
    c, visti = p, set()
    while c["id"] not in visti:
        visti.add(c["id"])
        pa = c["campi"].get("Padre", "")
        if pa in ondate:
            return pa
        if pa not in per_id:
            break
        c = per_id[pa]
    return "?"


def stato_ondate(punti: list[dict], ondate: set[str]) -> dict:
    """Lo stato di un'ondata si calcola dai figli (fatti, totale), mai a mano."""
    per_id = {p["id"]: p for p in punti}
    r = {o: {"fatti": 0, "totale": 0} for o in sorted(ondate)}
    for p in punti:
        o = radice_ondata(p, per_id, ondate)
        if o in r:
            r[o]["totale"] += 1
            r[o]["fatti"] += p["stato"] == "x"
    for v in r.values():
        v["stato"] = ("fatta" if v["totale"] and v["fatti"] == v["totale"]
                      else "iniziata" if v["fatti"] else "aperta")
    return r


def thread_non_agganciati(titoli: list[str], punti: list[dict]) -> list[str]:
    agganciati = " ".join(p["campi"].get("Thread", "") + " " + p["titolo"] for p in punti).lower()
    return [t for t in titoli if t.lower() not in agganciati]


def rientri(punti: list[dict], oggi: dt.date, d: dict, titoli: list[str] | None) -> list[str]:
    """Per ogni deviazione, il messaggio che dice come riportare il lavoro nel piano."""
    out: list[str] = []
    for n in (d.get("non_citate") or []) if d.get("misurata") else []:
        out.append(f"PR #{n} non ha un nodo. Aggiungi sotto un'ondata: «- [~] **R-nnn** Titolo» con "
                   f"«Padre: X · Resp: … · Dip: …», «Chiusura:», «Misura:» e cita #{n} nel titolo; "
                   "oppure scrivi nella PR «Nodo: R-nnn» se il punto c'è già.")
    for t in thread_non_agganciati(titoli or [], punti):
        out.append(f"Thread «{t}» non ha un nodo. Aggiungi «Thread: {t}» al punto che porta, oppure un punto nuovo "
                   "sotto il suo padre; nelle istruzioni del thread vale la riga «Nodo: R-nnn».")
    for p in punti:
        i, c = p["id"], p["campi"]
        if p["stato"] == "x" and not RE_PROVA.search(c.get("Visto", "")):
            out.append(f"{i} è [x] senza prova. Aggiungi «Visto: #PR o SHA · data · chi», oppure riportalo a [ ].")
        try:
            eta = (oggi - dt.date.fromisoformat(c.get("Dal", ""))).days
        except ValueError:
            continue
        if p["stato"] == "!" and "Jfs" in (c.get("Resp", "") + c.get("Chiusura", "")) and not c.get("Card"):
            out.append(f"{i} attende Jfs e non ha una card. Apri la card con la soluzione consigliata (scheda, file e riga), "
                       "scrivi «Card: cmsg_…» nel punto e segnala al coordinatore con una riga: le card le porta lui.")
        if p["stato"] == " " and eta > SOGLIA_FERMO:
            out.append(f"{i} è aperto da {eta} giorni. Scegli: prendilo (thread e [~]), mettilo [!] con chi lo sblocca, "
                       "o chiudilo come superato con la riga Chiusura che dice da cosa.")
        if p["stato"] == "~" and titoli is not None and not any(
                t.lower() in (c.get("Thread", "") + " " + p["titolo"]).lower() for t in titoli):
            out.append(f"{i} è [~] ma nessun thread aperto lo porta. Rimetti [ ] o [!], oppure scrivi «Thread: titolo».")
    return out


def ordine(punti: list[dict]) -> list[str]:
    """Ordine di ripresa: i punti non chiusi i cui Dip sono tutti [x], per ondata e numero; poi i fermi con la loro card."""
    righe = []
    for p in sorted(punti, key=lambda p: (p["campi"].get("Padre", "~"), p["id"])):
        if p["stato"] in (" ", "~") and all(d_ok(punti, d) for d in dipendenze(p)):
            righe.append(f"{p['id']} [{p['campi'].get('Padre', '?')}] {p['titolo'][:70]} · Resp: {p['campi'].get('Resp', '')[:40]}")
    attesa = [f"{p['id']} attende: {p['campi'].get('Card') or 'card da aprire'}" for p in punti if p["stato"] == "!"
              and "Jfs" in (p["campi"].get("Resp", "") + p["campi"].get("Chiusura", ""))]
    bloccati = [p["id"] for p in punti if p["stato"] in (" ", "~") and not all(d_ok(punti, d) for d in dipendenze(p))]
    return ["Pronti a partire (uno alla volta, WIP 1):"] + [f"  {r}" for r in righe] + \
           ["Attendono Jfs:"] + [f"  {r}" for r in attesa] + [f"Bloccati da una dipendenza: {len(bloccati)}"]


def mermaid(punti: list[dict], ondate: set[str]) -> str:
    per_id = {p["id"]: p for p in punti}
    cls = {"x": "fatto", "~": "incorso", "!": "fermo", " ": "aperto"}
    out = ["graph LR"]
    for o in sorted(ondate):
        out.append(f'  subgraph {o}["Ondata {o}"]')
        for p in punti:
            if radice_ondata(p, per_id, ondate) == o:
                out.append(f'    {p["id"].replace("-", "")}["{p["id"]}"]:::{cls.get(p["stato"], "aperto")}')
        out.append("  end")
    for p in punti:
        for d in dipendenze(p):
            if d in per_id:
                out.append(f'  {d.replace("-", "")} --> {p["id"].replace("-", "")}')
    out += ["  classDef fatto fill:#2e7d32,color:#fff", "  classDef incorso fill:#f9a825",
            "  classDef fermo fill:#c62828,color:#fff", "  classDef aperto fill:#eceff1"]
    return "\n".join(out)


def metriche(punti: list[dict], oggi: dt.date) -> dict:
    n = len(punti)
    per_stato = {nome: 0 for nome in STATI.values()}
    for p in punti:
        per_stato[STATI.get(p["stato"], "?")] = per_stato.get(STATI.get(p["stato"], "?"), 0) + 1
    aperti = [p for p in punti if p["stato"] != "x"]
    eta: list[int] = []
    for p in aperti:
        try:
            eta.append((oggi - dt.date.fromisoformat(p["campi"].get("Dal", ""))).days)
        except ValueError:
            pass
    non_verif = [p["id"] for p in punti if "non verificabile" in p["campi"].get("Misura", "")]
    pronti = [p["id"] for p in aperti if p["stato"] in (" ", "~")
              and all(d_ok(punti, d) for d in dipendenze(p))]
    return {
        "punti": n,
        "per_stato": per_stato,
        "chiusi_percento": round(100 * per_stato["fatto"] / n, 1) if n else 0.0,
        "eta_mediana_giorni": int(statistics.median(eta)) if eta else 0,
        "eta_massima_giorni": max(eta) if eta else 0,
        f"oltre_{SOGLIA_ETA}_giorni": sum(1 for e in eta if e > SOGLIA_ETA),
        "non_verificabili": len(non_verif),
        "non_verificabili_id": non_verif,
        "fermi_id": [p["id"] for p in punti if p["stato"] == "!"],
        "in_corso_id": [p["id"] for p in punti if p["stato"] == "~"],
        "pronti_a_partire_id": pronti,
    }


def d_ok(punti: list[dict], i: str) -> bool:
    return any(p["id"] == i and p["stato"] == "x" for p in punti)


def pr_citate(testo: str) -> set[int]:
    return {int(x) for x in re.findall(r"#(\d+)", testo)}


def deriva(testo: str, github: bool) -> dict:
    citate = pr_citate(testo)
    if github:
        gh = shutil.which("gh")
        if not gh:
            return {"fonte": "gh", "misurata": False, "motivo": "gh assente"}
        try:
            r = subprocess.run(
                [gh, "api", "repos/{owner}/{repo}/pulls?state=open&per_page=100", "--jq", ".[].number"],
                capture_output=True, text=True, timeout=60, cwd=RADICE)
        except (OSError, subprocess.TimeoutExpired) as e:
            return {"fonte": "gh", "misurata": False, "motivo": str(e)}
        if r.returncode != 0:
            return {"fonte": "gh", "misurata": False, "motivo": r.stderr.strip()[:200]}
        aperte = {int(x) for x in r.stdout.split()}
        fonte = "gh"
    else:
        f = RADICE / LAVORO
        if not f.is_file():
            return {"fonte": "lavoro-in-corso.json", "misurata": False, "motivo": "file assente"}
        try:
            dati = json.loads(f.read_text(encoding="utf-8"))
        except ValueError as e:
            return {"fonte": "lavoro-in-corso.json", "misurata": False, "motivo": str(e)}
        aperte = {int(n) for fi in dati.get("filoni", []) for n in fi.get("pr", [])
                  if str(n).isdigit()}
        fonte = "lavoro-in-corso.json"
    return {"fonte": fonte, "misurata": True, "non_citate": sorted(aperte - citate)}


def tabella(m: dict, d: dict, errori: list[str]) -> str:
    s = m["per_stato"]
    righe = [
        f"Piano di ripresa: {m['punti']} punti, {m['chiusi_percento']}% chiusi",
        f"  fatti {s['fatto']} · in corso {s['in corso']} · fermi {s['fermo']} · aperti {s['aperto']}",
        f"  età dei punti non chiusi: mediana {m['eta_mediana_giorni']} g, "
        f"massima {m['eta_massima_giorni']} g, oltre {SOGLIA_ETA} g: {m[f'oltre_{SOGLIA_ETA}_giorni']}",
        f"  non verificabili: {m['non_verificabili']} · fermi su altri: {', '.join(m['fermi_id']) or '—'}",
        f"  pronti a partire: {', '.join(m['pronti_a_partire_id']) or '—'}",
        f"  in corso: {', '.join(m['in_corso_id']) or '—'} (limite {WIP})",
    ]
    if d.get("misurata"):
        nc = d["non_citate"]
        righe.append(f"  deriva ({d['fonte']}): PR aperte non citate nel piano: "
                     + (", ".join(f"#{n}" for n in nc) if nc else "nessuna"))
    else:
        righe.append(f"  deriva: non misurata ({d.get('motivo', '')})")
    if errori:
        righe.append("Registro rotto:")
        righe += [f"  - {e}" for e in errori]
    else:
        righe.append("Registro integro.")
    return "\n".join(righe)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--piano", default=str(PIANO))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--github", action="store_true")
    ap.add_argument("--mermaid", action="store_true", help="stampa il grafo in Mermaid")
    ap.add_argument("--ordine", action="store_true", help="l'ordine con cui riprendere i punti e le card che attendono Jfs")
    ap.add_argument("--rientro", action="store_true", help="elenca le deviazioni e come riportarle nel piano")
    ap.add_argument("--thread", default=None, help="JSON con i titoli dei thread aperti")
    ap.add_argument("--oggi", default=None, help="AAAA-MM-GG, per misure ripetibili")
    ap.add_argument("--radice", default=None, help="radice del repo (per i test)")
    a = ap.parse_args(argv)
    global RADICE
    if a.radice:
        RADICE = Path(a.radice).resolve()
    f = RADICE / a.piano
    if not f.is_file():
        print(f"piano_ripresa: {a.piano} non esiste", file=sys.stderr)
        return 2
    try:
        oggi = dt.date.fromisoformat(a.oggi) if a.oggi else dt.date.today()
    except ValueError:
        print("piano_ripresa: --oggi vuole AAAA-MM-GG", file=sys.stderr)
        return 2
    testo = f.read_text(encoding="utf-8")
    punti = leggi(testo)
    ondate = ondate_del_testo(testo)
    errori = controlla(punti, ondate or None)
    titoli = None
    if a.thread:
        try:
            titoli = json.loads(Path(a.thread).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            print(f"piano_ripresa: --thread illeggibile: {e}", file=sys.stderr)
            return 2
        if not isinstance(titoli, list) or not all(isinstance(t, str) for t in titoli):
            print("piano_ripresa: --thread vuole un elenco JSON di titoli (stringhe)", file=sys.stderr)
            return 2
        errori += [f"thread non agganciato: «{t}»" for t in thread_non_agganciati(titoli, punti)]
    if not punti:
        errori.append("nessun punto letto")
    if a.ordine:
        print("\n".join(ordine(punti)))
        return 1 if (a.check and errori) else 0
    if a.rientro:
        r = rientri(punti, oggi, deriva(testo, a.github), titoli)
        print("\n".join(f"- {x}" for x in r) if r else "Nessuna deviazione: ogni lavoro ha il suo nodo.")
        return 1 if a.check and errori else 0
    if a.mermaid:
        print(mermaid(punti, ondate))
        return 1 if a.check and errori else 0
    if a.check:
        for e in errori:
            print(f"ERRORE {e}")
        print("piano_ripresa: " + ("rotto" if errori else f"integro, {len(punti)} punti"))
        return 1 if errori else 0
    m = metriche(punti, oggi)
    d = deriva(testo, a.github)
    if a.json:
        print(json.dumps({"metriche": m, "ondate": stato_ondate(punti, ondate), "deriva": d, "errori": errori,
                          "punti": [{"id": p["id"], "stato": STATI.get(p["stato"], "?"),
                                     "titolo": p["titolo"], **p["campi"]} for p in punti]},
                         ensure_ascii=False, indent=2))
    else:
        print(tabella(m, d, errori))
    return 0


if __name__ == "__main__":
    sys.exit(main())
