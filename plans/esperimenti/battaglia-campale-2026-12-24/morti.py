#!/usr/bin/env python3
"""Quanti pregen muoiono nei duelli coi due generali (Gorthak, Grimjaw).

Riusa il duello di scontri-epici-pregen-2026-11-25 (punti ferita veri, colpi
d'opportunita', critici) e legge i punti ferita a fine duello. Regola SRD 3.5,
«Injury and Death»: a -10 o meno si e' morti; fra -1 e -9 morenti.

    python3 morti.py [PROVE]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scontri-epici-pregen-2026-11-25"))
import simula_scontri_epici as s  # noqa: E402

_eroe, _creati = s.eroe, []


def _ricordato(nome):
    e = _eroe(nome)
    _creati.append(e)
    return e


s.eroe = _ricordato

SQUADRE = (["Yrsa", "Harbek"], ["Yrsa", "Nala"], ["Borin", "Yrsa"], ["Yrsa", "Dara"],
           ["Harbek", "Nala"], ["Borin", "Harbek"])


def duello(fn, nomi):
    """(morti sul colpo, morenti, esito del comandante)"""
    _creati.clear()
    r = s.duello(fn, list(nomi))
    return (sum(e["pfcur"] <= -10 for e in _creati),
            sum(-10 < e["pfcur"] < 0 for e in _creati), r["esito"])


def misura(fn, nomi, prove, seme=1372):
    s.R.seed(seme)
    m = [duello(fn, nomi) for _ in range(prove)]
    pct = lambda cond: round(100 * sum(map(cond, m)) / prove, 1)
    return {"un morto sul colpo": pct(lambda x: x[0] >= 1), "due o piu'": pct(lambda x: x[0] >= 2),
            "almeno un morente": pct(lambda x: x[1] >= 1),
            "morto o morente": pct(lambda x: x[0] + x[1] >= 1),
            "generale battuto o in fuga": pct(lambda x: x[2] is not None)}


PIANI = {"Borin e Yrsa due volte": (["Borin", "Yrsa"], ["Borin", "Yrsa"]),
         "Yrsa e Dara due volte": (["Yrsa", "Dara"], ["Yrsa", "Dara"]),
         "Yrsa e Dara, poi Yrsa e Harbek": (["Yrsa", "Dara"], ["Yrsa", "Harbek"]),
         "Yrsa e Harbek, poi Yrsa e Nala": (["Yrsa", "Harbek"], ["Yrsa", "Nala"])}


def assedio(prima, seconda, prove, seme=1372):
    """Percentuale di assedi con N morti definitivi (morti sul colpo; i morenti li
    trascina via un compagno), secondo quanti diamanti ci sono per tutto l'assedio.
    Semplificazione: chi muore contro Gorthak e' di nuovo in piedi contro Grimjaw."""
    s.R.seed(seme)
    g, gr = s.gorthak(), s.grimjaw()
    morti = [duello(g, prima)[0] + duello(gr, seconda)[0] for _ in range(prove)]
    out = {}
    for diamanti in (0, 1, 2):
        d = [max(0, m - diamanti) for m in morti]
        out[diamanti] = (round(100 * sum(x >= 1 for x in d) / prove, 1),
                         round(100 * sum(x >= 2 for x in d) / prove, 1),
                         round(sum(d) / prove, 2))
    return out


if __name__ == "__main__":
    prove = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    for titolo, fn in (("Gorthak", s.gorthak()), ("Grimjaw", s.grimjaw())):
        for nomi in SQUADRE:
            print(titolo, "+".join(nomi), misura(fn, nomi, prove))
    print("assedio: diamanti -> (almeno un morto %, almeno due %, morti in media)")
    for nome, (prima, seconda) in PIANI.items():
        print(nome, assedio(prima, seconda, prove))
