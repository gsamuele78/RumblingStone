# Il lavoro rimasto: il cruscotto del piano di ripresa

> Forma: **riferimento** ([Diátaxis](../../plans/adr/ADR-0123-la-documentazione-segue-diataxis.md)). Il blocco qui sotto è generato da `scripts/piano_ripresa.py --aggiorna-readme` e lo riscrive solo il job «Blocco del README» di `piano.yml` su `main`: non si modifica a mano. Fino al 2026-12-10 stava nel README; si è spostato qui per tenere la pagina d'ingresso corta (R-082, [audit](../audit/AUDIT-README-STANDARD.md)).

Come funziona il registro, i canali e gli automatismi, con i limiti: [riferimento](RIFERIMENTO-PIANO-DI-RIPRESA.md) e [spiegazione](../explanation/PIANO-DI-RIPRESA-PERCHE.md).

<!-- piano:inizio -->
Registro del lavoro rimasto: 158 punti, 10.1% chiusi ([piano](../../plans/PIANO-RIPRESA-ORCHESTRATA.md), generato da `scripts/piano_ripresa.py --cruscotto`).

```mermaid
graph LR
  A["A · Debito di infrastruttura<br/>5/9"]:::incorso
  B["B · Piattaforma<br/>0/9"]:::aperto
  C["C · Contesto<br/>0/8"]:::aperto
  D["D · Milestone e rilascio<br/>0/18"]:::aperto
  E["E · ARC-08 e gioco<br/>1/12"]:::incorso
  F["F · Casi in sospeso e…<br/>2/26"]:::incorso
  G["G · Questo piano e la sua…<br/>2/7"]:::incorso
  H["H · Documentazione e README a…<br/>1/9"]:::incorso
  I["I · Gli automatismi del grafo…<br/>5/60"]:::incorso
  classDef fatto fill:#2e7d32,color:#fff
  classDef incorso fill:#f9a825
  classDef aperto fill:#eceff1,color:#000
```

| Ondata | Fatti | Stato |
|---|---|---|
| A · Debito di infrastruttura | 5/9 | iniziata |
| B · Piattaforma | 0/9 | aperta |
| C · Contesto | 0/8 | aperta |
| D · Milestone e rilascio | 0/18 | aperta |
| E · ARC-08 e gioco | 1/12 | iniziata |
| F · Casi in sospeso e disciplina | 2/26 | iniziata |
| G · Questo piano e la sua misura | 2/7 | iniziata |
| H · Documentazione e README a ogni rilascio di piattaforma | 1/9 | iniziata |
| I · Gli automatismi del grafo e i messaggi di rientro | 5/60 | iniziata |
<!-- piano:fine -->
