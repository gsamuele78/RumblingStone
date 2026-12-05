"""La catena degli agenti per una richiesta mista (ADR-0175, lotto A di R-007).

Due passi, entrambi dati e non codice. ``segnali(prompt, percorsi)`` dice che cosa
tocca il lavoro (D1): le parole del messaggio e i percorsi del diff. ``componi(segnali)``
mette gli agenti a strati (D2): chi produce, chi verifica, ``autore-documenti`` per
ultimo. Un messaggio senza lavoro dà la catena vuota. Il suggerimento resta un
suggerimento (D5): la scelta del primo agente resta a ``instradamento_agenti.scegli``.
"""
from __future__ import annotations

import re
from pathlib import Path

PRODUTTORI = ("autore-master", "autore-prosa-gioco", "integratore-dm",
              "sincronizzatore-giocato", "piattaforma", "cartografo", "impaginatore",
              "art-director", "regolista", "sviluppatore", "custode-memoria")
VERIFICATORI = ("custode-canone", "lettore-a-freddo")
ULTIMO = "autore-documenti"

# Segnale -> (parole del prompt, prefissi dei percorsi del diff).
SEGNALI: "dict[str, tuple[str, tuple[str, ...]]]" = {
    "codice": (r"\b(script|ci rossa|test|hook|pytest|workflow|validator|bug)\b",
               ("scripts/", ".github/", "converters/", ".claude/hooks")),
    "motore": (r"\b(dm\.py|dmcore|sottocomando|server mcp)\b", ("scripts/dmcore/",)),
    "piattaforma": (r"\b(promuovi|stable|testing|unstable|rilascio|release|libreria)\b",
                    ("plans/piattaforma", "requirements")),
    "numeri": (r"\b(statblock|scheda|schede|potenzia\w*|gs|cr|boost)\b", ("Bestiario/",)),
    "master": (r"\b(master|stanze|incontri|arc\d+-def|bottega)\b", ("ARC",)),
    "prosa_gioco": (r"\b(read-aloud|handout|recap|dialoghi?|echi|teaser)\b",
                    ("campaign/recaps/", "campaign/lore/")),
    "immagine": (r"\b(immagini?|ritratt\w*|copertina|prompt immagine)\b",
                 ("campaign/ai-media-prompts/", "Bestiario/tokens/")),
    "mappa": (r"\b(mappa|mappe|battle map|uvtt)\b", ("maps/",)),
    "impaginazione": (r"\b(impagin\w*|booklet|pdf|stampa)\b", ("booklets/",)),
    "giocato": (r"\b(giocato|serata|ramo di gruppo|patch ferme)\b", ("campaign/sessions/",)),
    "memoria": (r"\b(memoria storica|memory\.md|archivia\w*)\b", ("MEMORIA.md",)),
    "documento": (r"\b(adr|guida|piano|readme|documento)\b", ("docs/", "plans/")),
}
# Segnale -> agenti produttori che chiama (le regole come dati).
PRODUCE = {
    "codice": ("sviluppatore",), "motore": ("integratore-dm",),
    "piattaforma": ("piattaforma",), "numeri": ("regolista",),
    "master": ("autore-master",), "prosa_gioco": ("autore-prosa-gioco",),
    "immagine": ("art-director",), "mappa": ("cartografo",),
    "impaginazione": ("impaginatore",), "giocato": ("sincronizzatore-giocato",),
    "memoria": ("custode-memoria",),
}
# Segnale -> verificatori che chiama.
VERIFICA = {
    "master": ("custode-canone", "lettore-a-freddo"),
    "prosa_gioco": ("custode-canone", "lettore-a-freddo"),
    "numeri": ("custode-canone",), "mappa": ("custode-canone",),
    "giocato": ("custode-canone",),
}
# I segnali di sola documentazione non aprono lavoro da soli.
SOLO_DOCUMENTI = {"documento"}


def segnali(prompt: str, percorsi: "list[str] | tuple[str, ...]" = ()) -> "list[str]":
    """I segnali del lavoro, nell'ordine di ``SEGNALI``: parole del prompt o percorsi del diff."""
    out = []
    for nome, (rx, prefissi) in SEGNALI.items():
        if re.search(rx, prompt or "", re.I) or any(
                str(Path(p).as_posix()).startswith(prefissi) for p in percorsi):
            out.append(nome)
    return out


def componi(sig: "list[str]") -> "list[str]":
    """La catena a strati: produttori (il master prima della prosa, D3), verificatori,
    ``autore-documenti`` per ultimo. Vuota se nessun segnale chiede lavoro."""
    if not sig:
        return []
    produttori = {a for s in sig for a in PRODUCE.get(s, ())}
    verificatori = {a for s in sig for a in VERIFICA.get(s, ())}
    scritti = [a for a in PRODUTTORI if a in produttori]
    if not scritti and not (set(sig) & SOLO_DOCUMENTI):
        return []
    out = scritti + [a for a in VERIFICATORI if a in verificatori]
    # Ogni catena con lavoro chiude con la documentazione, una volta.
    return out + [ULTIMO]


def main(argv: "list[str] | None" = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="La catena composta per una richiesta (ADR-0175).")
    ap.add_argument("--prova", required=True, help="il testo della richiesta")
    ap.add_argument("--percorso", action="append", default=[], help="un percorso del diff")
    a = ap.parse_args(argv)
    catena = componi(segnali(a.prova, a.percorso))
    print(" → ".join(catena) if catena else "nessuna catena: il messaggio non chiede lavoro")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
