#!/usr/bin/env python3
"""Che cosa serve sul dado, ordine per ordine, contro i nemici del primo round (ARC08-05 e 08).

I numeri vengono dai fogli di coppia e di settore, non da qui: difesa 20 e assalto 30
sono quelli di Tagliaborse e Fanti. Nessun bonus e' contato (morale, canto, Comandare).

    python3 serve_sul_dado.py            stampa le righe
    python3 serve_sul_dado.py --scrivi   le riscrive nei fogli
"""
import re
import sys
from pathlib import Path

ARCO = Path(__file__).resolve().parents[3] / "08_La Battaglia Di Hammerfist"
DIFESA, ASSALTO = 20, 30
FOGLI = {("05", "dei Veterani"): None, ("05", "dei Balestrieri"): None,
         ("08", "del Mulino"): ("Guardia", "Veterani"), ("08", "del Granaio"): ("Veterani", "Balestrieri")}
ORDINE = r"(?m)^(Colpire|Caricare|Tenere) +(rosso \+ \d+|non si tira) +(bianco \+ \d+)(?: +(rosso \+ \d+|non si tira) +(bianco \+ \d+))?$"


def minimo(n):
    """Il numero piu' basso che va bene sul dado; sotto il 2 va bene sempre."""
    return "sempre" if n <= 1 else str(n)


def rosso(testo):
    """Quanto serve per far cadere 1, 2, 3 nemici."""
    b = re.search(r"\d+", testo)
    return ["-"] * 3 if not b else [minimo(DIFESA + s - int(b.group())) for s in (0, 5, 10)]


def bianco(testo):
    """Quanto serve per perdere 0 soldati, al massimo 1, al massimo 2."""
    b = int(re.search(r"\d+", testo).group())
    return [minimo(ASSALTO - s - b) for s in (0, 5, 10)]


def righe(blocco, reparti=None):
    """(nome, rosso, [3 soglie], bianco, [3 soglie]) per ogni ordine di ogni reparto."""
    ordini = re.findall(ORDINE, blocco)
    if not reparti:
        return [(o, r, rosso(r), b, bianco(b)) for o, r, b, _, _ in ordini]
    return [(f"{rep}, {o[0]}", o[1 + 2 * i], rosso(o[1 + 2 * i]), o[2 + 2 * i], bianco(o[2 + 2 * i]))
            for i, rep in enumerate(reparti) for o in ordini]


def nota(blocco, reparti=None):
    """La riga sotto la tabellina; dei numeri oltre il 20 parla solo dove ce n'e' uno."""
    oltre = any(x.isdigit() and int(x) > 20 for v in righe(blocco, reparti) for x in v[2] + v[4])
    return ("Ogni bonus abbassa quel numero: con un +2, un 9 diventa 7."
            + (" Oltre il 20 ci arrivate solo con un bonus." if oltre else ""))


def in_testo(blocco, reparti=None):
    nemico, caduti = ("Fanti", "mercenari") if reparti else ("Tagliaborse", "briganti")
    out = [f"SUL DADO, contro i {nemico}, senza bonus: il numero minimo che deve uscire",
           f"                        {caduti} caduti: 1 / 2 / 3     soldati persi: 0 / al massimo 1 / al massimo 2"]
    for nome, _, r, _, b in righe(blocco, reparti):
        out.append(f"{nome:<24}{'non si tira' if r[0] == '-' else ' / '.join(r):<27}{' / '.join(b)}")
    return "\n".join(out + [nota(blocco, reparti)])


def blocco_di(testo, foglio):
    i = testo.index(f"## Il foglio {foglio}")
    a = testo.index("```\n", i) + 4
    return a, testo.index("\n```", a)


def main(scrivi=False):
    for (n, foglio), reparti in FOGLI.items():
        f = next(ARCO.glob(f"ARC08-{n}-*.md"))
        t = f.read_text(encoding="utf-8")
        a, z = blocco_di(t, foglio)
        b = t[a:z]
        nuovo = in_testo(b, reparti)
        print(f"{n} {foglio}\n{nuovo}\n")
        if scrivi:
            b = re.sub(r"SUL DADO.*?diventa 7\.[^\n]*\n\n", "", b, flags=re.S)
            b = b.replace("GESTO ", nuovo + "\n\nGESTO ", 1)
            f.write_text(t[:a] + b + t[z:], encoding="utf-8")


if __name__ == "__main__":
    main("--scrivi" in sys.argv)
