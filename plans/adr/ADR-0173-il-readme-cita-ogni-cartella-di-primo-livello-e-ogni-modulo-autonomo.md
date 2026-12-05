# ADR-0173 — Il README cita ogni cartella di primo livello e ogni modulo autonomo

**Stato**: accettata (2026-12-05)
**Data**: 2026-12-05
**Decisione-fonte**: Jfs, 5/12: il README è vecchio, non cita le tre stand-alone, e dal rilascio 1.1.0 si aspettava la documentazione aggiornata.
**Rapporti**: nodo R-173 di [ADR-0161](ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md); estende [ADR-0153](ADR-0153-la-documentazione-segue-la-struttura.md) senza uno script nuovo (una norma, un rilevatore).

## Contesto

Il tag `v1.1.0` c'è e `10-stand-alone/` ha quattro moduli, ma il README ne citava uno solo, il Drappo di Tarsilia, e parlava di «ventinove diagrammi» quando erano trenta. I controlli esistenti non potevano accorgersene: `documentazione_allineata.py` guardava agenti, script, workflow, hook e ADR, e `validate_docs.py` controlla che i percorsi citati esistano, non che una cartella esistente sia citata. Una parte di primo livello nuova poteva entrare in main senza che nessuno la scrivesse nel punto da cui si parte.

## Decisione

`documentazione_allineata.py` riconosce due tipi in più, la cartella di primo livello e il modulo di `10-stand-alone/`, e li cerca nel `README.md`.

- `--rispetto-a REF` ferma la PR che aggiunge una cartella o un modulo non citato; `--debito` conta quelle già scoperte, dentro il tetto di `plans/debito-documentazione.json` (cricchetto invariato).
- Una cartella è citata se compare con la barra finale. Un nome corto senza barra non conta («docs» in una frase non cita `docs/`), e `Calce` non vale per `Calce PF1e`. Lo spazio scritto `%20` in un link vale come lo spazio.
- Le cartelle che iniziano con un punto non si contano. Il blocco del README scritto dal bot (#666, #667) non si tocca, per scelta di Jfs.
- Il README ha la tabella delle cartelle con `10-stand-alone/`, `converters/` e `asset-esterni/`, la sezione «I moduli autonomi» e il rimando a `sistemi.toml`; `docs/INDEX.md` ha la sezione «Moduli autonomi»; `docs/how-to/RILASCIO.md` ha il passo che lancia il controllo prima del tag.

Alternative scartate: uno script nuovo (due rilevatori per la stessa norma); un controllo che legge solo i nomi senza barra (falsi positivi sui nomi comuni).

## Le conseguenze

Misura del 5/12: con l'estensione e il README fermo `--debito` dava 111, cioè 106 più cinque lacune (`asset-esterni/`, `converters/` e tre stand-alone); dopo l'aggiornamento torna a 106. Le regole sempre caricate stanno a 13877 caratteri contro il tetto 13940.

Quello che si paga: il README si allunga di una tabella e di una sezione, e ogni cartella nuova di primo livello chiede una riga lì nella stessa PR.

Il controllo non guarda i file di primo livello (MEMORIA.md, CENSIMENTO-*, PIANO-*.md, sistemi.toml): il README non li cita e non c'è ancora una regola su quali debbano esserlo. Citare una cartella non prova che la sua descrizione sia ancora vera: la revisione a ogni rilascio (R-080) resta un passo umano.
