#!/usr/bin/env python3
"""innesta_cortile_372.py — mette il cortile del 372 dentro quello del 1372 (R-267).

Il cortile interno del 372 (`ARC07-CORTILE-INTERNO.json`, 24 × 18 celle) è il
nucleo del cortile della MAPPA 2A: stesso disegno, traslato in modo che la
porta del nucleo e la statua stiano sull'asse della Porta Interna (scelta S1 di
Jfs, 16/12) e che nessun oggetto manchi (scelta S2). Il resto del cortile
allargato ospita i quattro edifici approvati da Jfs il 16/12.

Lo script è deterministico e idempotente: parte dal contratto della 2A, toglie
la vecchia statua, il vecchio portone dell'atrio e la loro uscita, aggiunge il
nucleo traslato e i quattro edifici, sposta sul libero vicino le unità che
cadono su una cella occupata e scrive l'elenco «da → a». Non tocca la griglia
del master: la griglia si ridipinge con `compile_map_json.py` dal contratto.

    python3 plans/esperimenti/r267-cortile-372/innesta_cortile_372.py            # stampa le modifiche
    python3 plans/esperimenti/r267-cortile-372/innesta_cortile_372.py --scrivi   # riscrive il contratto
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
C372 = ROOT / "07_il Portale Della Forgia Eterna/Mappe/contratti-json/ARC07-CORTILE-INTERNO.json"
C2A = ROOT / "08_La Battaglia Di Hammerfist/Mappe/fortezza-json/HF-2A-fortezza.json"
SC = 1.5
DCOL, DRIG = 48, 17  # traslazione del nucleo, in celle (colonne, righe)
# cortile interno della 2A, in celle (colonne 30-89, righe 20-39)
CORTILE = (30, 20, 90, 40)
NUOVA_STATUA = [59 * SC, 21 * SC, 2 * SC, 2 * SC]


def m(v):  # celle -> metri
    return round(v * SC, 1)


def rect_m(r):
    return [m(r[0] + DCOL), m(r[1] + DRIG), m(r[2]), m(r[3])]


def celle(rect):  # rettangolo in metri -> insieme di celle (col, riga)
    x, y, w, h = rect
    c0, r0 = round(x / SC), round(y / SC)
    return {(c, r) for c in range(c0, c0 + round(w / SC)) for r in range(r0, r0 + round(h / SC))}


def nucleo_372(spec372):
    """Regioni e strutture del 372 traslate, come (regioni, strutture)."""
    regioni, strutture = [], []
    for r in spec372["regions"]:
        if r["terrain"] in ("🏰", "⬛", "🟦"):  # il pavimento lavorato è già il ⬜ del cortile
            regioni.append({"terrain": r["terrain"], "rect": rect_m(r["rect"])})
    for s in spec372["structures"]:
        if s["type"] in ("☁", "⚔"):  # cielo aperto e arena del duello: non servono nel 1372
            continue
        if s["type"] == "🚪" and s.get("rect") == [14, 3, 2, 1]:  # l'atrio: lo rifà main(), a 6 m
            continue
        n = {"type": s["type"]}
        if "rect" in s:
            n["rect"] = rect_m(s["rect"])
        else:
            n["at"] = [m(s["at"][0] + DCOL), m(s["at"][1] + DRIG)]
        if s["type"] == "🗿":  # la 2A la dà alta 4 m su una base di 3 × 3 m: 2 × 2 celle, la riga del 372 e quella sotto
            n["rect"] = [m(11 + DCOL), m(4 + DRIG), m(2), m(2)]
            n["label"] = ("Statua del Re Antenato: la statua del 372, alta 4 m, base 3 × 3 m, appoggiata al muro "
                          "nord del nucleo e sull'asse della Porta Interna; dietro, il tunnel di fuga")
        strutture.append(n)
    return regioni, strutture


def edifici():
    """I quattro edifici del cortile allargato (Jfs 16/12, «Sì, nel cortile allargato»)."""
    def box(c, r, w, h):
        return {"terrain": "⬛", "rect": [m(c), m(r), m(w), m(h)]}

    def porta(c, r, w, h, nome):
        return {"type": "🚪", "rect": [m(c), m(r), m(w), m(h)], "label": nome}

    reg = [box(32, 21, 14, 4), box(74, 21, 14, 4), box(32, 28, 5, 10)]
    for c in (76, 80, 84):
        for r in (29, 34):
            reg.append({"terrain": "🎪", "rect": [m(c), m(r), m(4), m(3)]})
    st = [porta(39, 24, 2, 1, "Caserma ovest: quartieri e armeria (porta sul cortile)"),
          porta(80, 24, 2, 1, "Caserma est: magazzino e quartieri (porta sul cortile)"),
          porta(36, 32, 1, 2, "Sala lunga ovest: cappella (porta sul cortile)")]
    return reg, st


def libere_vicino(cella, occupate, centri):
    """Cella libera più vicina; a pari distanza, quella che cambia meno le distanze dai due centri."""
    c0, r0 = cella
    mig = None
    for dc in range(-12, 13):
        for dr in range(-12, 13):
            c, r = c0 + dc, r0 + dr
            if (c, r) in occupate or not (CORTILE[0] <= c < CORTILE[2] and CORTILE[1] <= r < CORTILE[3]):
                continue
            d = max(abs(dc), abs(dr))
            var = sum(abs(max(abs(c - x), abs(r - y)) - max(abs(c0 - x), abs(r0 - y))) for x, y in centri)
            chiave = (d, var)
            if mig is None or chiave < mig[0]:
                mig = (chiave, (c, r))
    return mig[1]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--scrivi", action="store_true", help="riscrive il contratto della 2A")
    a = ap.parse_args()
    s372 = json.loads(C372.read_text(encoding="utf-8"))
    spec = json.loads(C2A.read_text(encoding="utf-8"))
    if any(s.get("type") == "🗿" and s["rect"][0] == NUOVA_STATUA[0] for s in spec["structures"]):
        print("già innestato: niente da fare")
        return 0

    # 1. toglie vecchia statua, vecchio portone dell'atrio e il suo ❔
    vecchi = [s for s in spec["structures"]
              if s["type"] == "🗿" or s["type"] == "❔" or (s["type"] == "🚪" and s["rect"][1] == 28.5)]
    spec["structures"] = [s for s in spec["structures"] if s not in vecchi]

    # 2. il nucleo e gli edifici
    reg, st = nucleo_372(s372)
    ereg, est = edifici()
    spec["regions"] += reg + ereg
    # portone dell'atrio del 1372: 6 m, centrato sull'atrio del 372 (+3 colonne dalla statua)
    st.append({"type": "🚪", "rect": [m(61), m(20), m(4), m(1)],
               "label": "Porta dell'atrio della cittadella (6 m): cade il Giorno 3"})
    st.append({"type": "❔", "at": [m(59), m(20)]})
    spec["structures"] += st + est

    # 3. unità sulle celle occupate
    occ = set()
    for r in spec["regions"][-len(reg) - len(ereg):]:
        if r["terrain"] in ("🏰", "⬛", "🟦", "🎪"):
            occ |= celle(r["rect"])
    for s in st + est:
        if "rect" in s and s["type"] in ("🗿", "⚒", "🏮", "🏗", "🔔", "🗼", "🪨", "🚪"):
            occ |= celle(s["rect"])
        elif "at" in s and s["type"] in ("⚒", "🏗", "🔔", "🗼", "🪨", "❔"):
            occ.add((int(s["at"][0] // SC), int(s["at"][1] // SC)))
    centri = [(60, 40), (59, 21)]  # centro della Porta Interna e della statua
    spostate, bloccate = [], []
    for u in spec["units"]:
        if "at" in u:
            c = (int(u["at"][0] // SC), int(u["at"][1] // SC))
            if c in occ:
                n = libere_vicino(c, occ, centri)
                u["at"] = [m(n[0]), m(n[1])]
                spostate.append((u["name"], c, n))
        elif "area" in u:
            cs = celle(u["area"]["rect"])
            if cs & occ:
                bloccate.append((u["name"], sorted(cs & occ)[:6]))
    # 4. la ritirata finisce sulla statua e sull'uscita nascosta
    for mv in spec["movements"]:
        if mv["name"].startswith("Ritirata"):
            mv["path"] = [[88.5, 79.5], [57.75, 70.5], [57.75, 64.5], [88.5, 64.5], [88.5, 61.5],
                          [88.5, 45.0], [88.5, 36.0], [88.5, 31.5], [88.5, 30.75]]

    print(f"regioni +{len(reg) + len(ereg)}, strutture +{len(st) + len(est)} (tolte {len(vecchi)})")
    for nome, da, a_ in spostate:
        print(f"  sposta {nome}: {da} → {a_}")
    for nome, cs in bloccate:
        print(f"  ⚠ area su celle occupate: {nome} {cs}")
    if a.scrivi:
        C2A.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"scritto {C2A.relative_to(ROOT)}")
    return 1 if bloccate else 0


if __name__ == "__main__":
    sys.exit(main())
