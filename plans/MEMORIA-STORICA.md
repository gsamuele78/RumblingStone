

### MS-0589 · 2026-12-23 · R-324: le pregenerate PF1e lette come sei schede, iniziativa di Tesio Marca a +6

- **Data:** 2026-12-23
- **PR:** —
- **ADR:** ADR-0118
- **Nodo:** R-324
- **Temi:** verifica_scheda validate_pg pregenerate pf1e iniziativa drappo schede pg
- **Origine:** richiesta di Jfs del 22/12, dopo l'audit che contava una scheda nel file delle sei pregenerate.
- **Testo:** un file senza recinti statblocco con la riga «CA, contatto, colto alla sprovvista» si giudica per blocco, col titolo «##»; la scheda dei fatti di un PG (`PG/schede/*.md`) conta come una scheda. CA, contatto, sprovvista e iniziativa si giudicano contro le voci scritte nella scheda (PRD, fonte in `sistemi/pf1e/dati/conformita.toml`). Il meno tipografico si legge e una riga illeggibile va fra i non verificabili. Le copie `.hb.md` non si ricontano.
- **Decisioni:** l'iniziativa di Tesio Marca passa da +2 a +6 (Destrezza +2, Iniziativa Migliorata +4) per la regola del DM di ADR-0118: il +2 contava la sola Destrezza. La Chiusura del nodo lasciava ogni numero a una card; la deroga è scritta nel nodo. `validate_pg` legge le pregenerate in modo informativo: l'esito resta quello dei quattro PG del 3.5.
- **Misura:** pregenerate da 1 scheda, 0 violazioni, 3 non verificabili a 6 schede, 1 violazione, 3 non verificabili; dopo la correzione 0 violazioni. `PG/schede` da 0 a 4 schede. Bestiario 129 schede, 0 violazioni, 67 non verificabili, prima e dopo. 74 test verdi in `test_verifica_scheda.py` e `test_validate_pg.py`.
- **Questioni aperte:** le 3 voci non verificabili delle pregenerate restano. La rilettura a freddo di c108e011 aveva trovato quattro difetti (titoli e conteggi spostati nei master, meno tipografico, riga illeggibile taciuta, voce «taglia» mancante), corretti in un commit a parte.
