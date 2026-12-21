#!/usr/bin/env python3
"""estrai_condizioni_minime.py: i nomi delle condizioni di D&D 5e e PF2e (prova della guida R-298).

5e: SRD 5.1 via dnd5eapi.co (CC-BY-4.0). PF2e: Archives of Nethys, Conditions.aspx.
Solo nomi (ADR-0126): nessuna descrizione. `--scrivi` scrive i due file, `--check` confronta.
Con RS_PROVA_CACHE=cartella le pagine si leggono da lì (conditions-5e.json, conditions-pf2e.html);
senza, dalla rete.
"""
from __future__ import annotations
import json, os, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
UA = {"User-Agent": "Mozilla/5.0"}


def leggi(nome: str, url: str) -> str:
    d = os.environ.get("RS_PROVA_CACHE")
    if d and (Path(d) / nome).exists():
        return (Path(d) / nome).read_text(encoding="utf-8")
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode()


def nomi_5e() -> list[str]:
    d = json.loads(leggi("conditions-5e.json", "https://www.dnd5eapi.co/api/2014/conditions"))
    return sorted(r["name"] for r in d["results"])


def nomi_pf2e() -> list[str]:
    t = leggi("conditions-pf2e.html", "https://2e.aonprd.com/Conditions.aspx")
    nomi = set(re.findall(r'Conditions\.aspx\?ID=\d+"[^>]*>(?:<[^>]+>)*([^<]+)<', t))
    return sorted(n.strip() for n in nomi if n.strip())


def testo(sistema: str, fonte: str, nomi: list[str]) -> str:
    righe = [f"# sistemi/{sistema}/dati/condizioni.toml: i nomi delle condizioni (prova R-298, solo nomi)",
             f"# Fonte: {fonte}. Generato da plans/esperimenti/r298-prova-guida/estrai_condizioni_minime.py.", "",
             "condizioni = [" ]
    righe += [f'  "{n}",' for n in nomi] + ["]", ""]
    return "\n".join(righe)


def main() -> int:
    lavori = [("dnd5e", "SRD 5.1 (dnd5eapi.co, CC-BY-4.0)", nomi_5e()),
              ("pf2e", "Archives of Nethys, Conditions", nomi_pf2e())]
    rc = 0
    for s, f, n in lavori:
        p = ROOT / "sistemi" / s / "dati" / "condizioni.toml"
        t = testo(s, f, n)
        if "--scrivi" in sys.argv:
            p.write_text(t, encoding="utf-8"); print(f"{s}: {len(n)} condizioni")
        elif "--check" in sys.argv:
            if not p.exists() or p.read_text(encoding="utf-8") != t:
                print(f"{s}: non coincide", file=sys.stderr); rc = 1
        else:
            print(s, len(n), n)
    return rc


if __name__ == "__main__":
    sys.exit(main())
