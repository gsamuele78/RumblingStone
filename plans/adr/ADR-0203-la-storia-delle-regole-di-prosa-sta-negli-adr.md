# ADR-0203 · La storia delle regole di prosa sta qui, e nelle skill restano le regole

**Stato**: proposta (2026-12-28)
**Data**: 2026-12-28
**Decisione-fonte**: Jfs in chat, 2026-12-28: «cerca di liberare spazio utilizzando i metodi previsti nel repo».
**Rapporti**: applica il punto 1 di [ADR-0114](ADR-0114-ogni-prompt-ha-una-scheda-e-le-sue-prove.md) («la storia delle regole va negli ADR») a `rumblingstone-narrative-style`. Le regole vengono dai voti di [ADR-0093](ADR-0093-la-prosa-migliora-se-la-sceglie-il-dm-alla-cieca.md). Nodo: R-387.

## Contesto

Chi scrive prosa di gioco carica ogni volta `SKILL.md` e quattro `references/`. Con il caso di prova e 3.000 token per la risposta, il modello locale deve farli stare in 32.768 token (`test_i_casi_veri_stanno_in_32k`). Il 2026-12-28 restavano 7 token: due regole nuove avevano già fatto fallire la CI, e R-387 deve aggiungere le righe *Voice* e *Resa*.

Parte di quei file racconta quando una regola è nata, chi l'ha chiesta e quali voti l'hanno decisa. Chi scrive un box non ne ha bisogno; chi vuole cambiare la regola sì.

## Decisione

1. **La storia esce dai `references/` obbligatori e sta in questo ADR**, nella sezione «La storia spostata». Al suo posto resta la regola, con il rimando dove serve.
2. **Nessuna norma cambia.** Le sezioni conservano titolo e numero, perché script, registro e piani le citano con «§N».
3. **Una regola nuova entra senza la sua storia**: data, richiesta e misura vanno in un ADR o nell'esito della prova.
4. **Il limite del test non si alza.** È la finestra del modello locale.

## Alternative considerate

| Opzione | Esito |
|---|---|
| Alzare il limite del test o abbassare i 3.000 token di risposta | scartata: il test direbbe verde e il modello taglierebbe il testo |
| Rendere facoltativo uno dei quattro file | scartata: sono tutti obbligatori per la regola G1 |
| Un reference nuovo con la storia | scartata: la scheda delle skill la manda negli ADR, e un file in più nella skill si finisce per caricarlo |
| Accorciare `style-pillars.md` | rimandata: ha poca storia, e R-387 lo riscrive |

## Le conseguenze

- Il margine nel caso peggiore passa da 7 a 1.575 token. I tre file scendono da 48.581 a 43.407 caratteri.
- Chi vuole sapere perché una regola esiste apre un file in più.
- Le prove delle skill (`prove_skill.py`) non sono state rilanciate: costano esecuzioni di modello, e le regole sono le stesse. Se le prossime prove peggiorano, questo spostamento è fra i sospetti.

## La storia spostata

### `italiano-nativo.md`

- **Origine del file**: rilievo dei giocatori al tavolo del 2026-07-31, gli handout «sembrano traduzioni maldestre dall'inglese».
- **§1, possessivo**: i possessivi che dicono un legame («il suo re», «la loro città») restano liberi perché i voti ciechi del DM li premiano (decisione del DM, 2026-10-23).
- **§1-bis, i casi veri**: presi dai file di gioco il 2026-10-02 con `ciclo_prosa.py segnala`. I file ❌ non sono master DEF: vengono da generazioni vecchie, e si correggono con `ciclo_prosa.py revisione` (ADR-0077). Le riscritture rispettano anche P1. Nella tabella dei calchi di §1 gli esempi sono invece inventati. A quella data *assumere* non aveva casi.

| Regola | File del caso sbagliato | File del caso giusto |
|---|---|---|
| *eventualmente* | `moradin_divine_guidance_italian.md` | `Atlante-Hammerfist-Mappe-COMPLETE.md` |
| *realizzare* | `PortaleForgia-P1-REVISED-Corretta.md` | nessuno |
| progressivo | `PortaleForgia-P3-PianoFuoco-PARTE1.md` | `ARC07-DEF-3` |
| possessivo sul corpo | `Descrizioni.md`, ARC-06 | `ARC07-DEF-3` |
| nominalizzazione | `…FASE3-AZARRKUL-AVATAR-TESTO.md` | nessuno |

- **§6**: fino al 2026-10-02 l'esempio era «Il peso lo senti nello sterno», che decide cosa prova il PG (P1, D14 di `PIANO-AGENT-SKILLS-ESTERNE`).
- **§7**: fino al 2026-10-02 il «dopo» diceva «a ogni passo che scendi» e «L'hai già visto fare a un cane», due cose che decidono il giocatore. È caduto anche il trattino lungo dopo «lui».
- **§9**: un controllo su `ARC07-DEF-1` aveva trovato 9 volte lo stesso costrutto antitetico nel file.
- **§9.2-bis, perché la macchina non trova quei tic**:
  - rotazione dei sinonimi: si trovano le descrizioni delle mappe, dove `stanza` e `camera` sono due posti diversi;
  - autocitazione: 2.149 candidati, e sono termini di dominio ripetuti (`illithid`, `oscurità`);
  - anafora: 291 finestre, e i campioni erano un file di tattiche in inglese e l'etichetta `**Costo**` in un elenco;
  - gerundio d'analisi: 135 gerundi, italiano normale; il tic vero compare una volta.
- **§9.2-ter**: 20 elusioni della copula e 3 inflazioni di significato nel repo, buona parte legittime. Per questo non c'è un controllo automatico.
- **§9.2-quater**: le liste inglesi (*delve*, *tapestry*, *testament*) non servono a un corpus italiano. Le formule della watchlist compaiono 22 volte in 292 file, e le più frequenti sono spaziali e corrette.

### `read-aloud-adulti.md`

- **§1, punto 6** (il box non decide per il giocatore): D14 di `PIANO-AGENT-SKILLS-ESTERNE`.
- **§1, punto 7** (niente «sembra»): viene da Shawn Merwin (*D&D Beyond*), D13 dello stesso piano; il rilevatore è `validate_prosa.sembra_esitanti`. Il confine sulla smentita è D17, 2026-10-03.
- **§2, le lunghezze variano**: nel corpus di riferimento (`plans/esperimenti/avventure-community/note-prosa-corpus.md` §2) il 46-52% dei box sta fra 30 e 70 parole. Il rifacimento di ARC-07 della #249 ne metteva il 90%, e il DM ha chiesto di riportarlo verso il corpus.
- **§2-bis**: fonte e misure in `RICERCA-STANDARD-PROSA-WOTC-PAIZO` §1.4.
- **§2-ter, regole 1 e 2**: primo confronto cieco del DM, 2026-10-18 (`plans/esperimenti/prosa-cieco/ESITO-ARC07-2026-10-18.md`), riscrittura di ARC-07 contro l'originale, 8 a 8. I numeri del repo erano migliorati tutti.
  - Dove la versione nuova aveva meno dettagli sensoriali, il DM ha scelto la vecchia 5 volte su 5. Dove la nuova toglieva maiuscole d'enfasi, date, nomi in più e spiegazioni, ha vinto.
  - Il monologo spezzato in battute ha perso 2 volte su 2.
  - Sui nomi cambiati in perifrasi il voto non fa regola: Moradin diventato «il dio dei nani» ha perso (coppia 5); Fauci di Palude diventato «un drago enorme dalle ali nere» e Hella diventata «la druida» hanno vinto (6 e 10).
  - Le due regole vengono da sedici coppie e da un lessico scritto dopo averle viste: se il DM smentisce più di un controllo su quattro, `cieco_versioni.py esito` lo dice e si torna al cieco intero.
- **§2-ter, regole 3, 4 e 5**: cieco del 2026-10-22, catena vecchia contro nuova su 16 box di ARC-07 e ARC-08 (`plans/esperimenti/qualita-misurabile-2026-10-22/riscrittura/ESITO-VOTO.md`), 8 a 5 per la vecchia.
  - Togliere la riga che «spiega» (etichetta LAMP) ha perso 4 volte su 4: lo spettacolo «terrificante e magnifico», la chiusa sull'eroe.
  - Spezzare una subordinata ha vinto una volta e perso una. Sulle 38 coppie già votate vince più spesso la versione con più subordinate, 11 su 12.
  - Tre riscritture fatte su un falso del parser hanno perso tutte, due per «ritmo». Il soggetto messo dopo il verbo, quando il calco era vero, ha vinto.
- **§2-quater**: il DM, 2026-11-20: «non è un libro di ragioneria, ci vuole estro e stile». La regola diverge dagli editori: Paizo non ha box nelle parti, *Red Hand of Doom* uno solo. Lo standard è ADR-0147, scelto dal DM alla cieca.
- **§3, reticenza**: fino al 2026-10-01 l'esempio era «Ti accorgi che hai smesso di camminare», che decideva il comportamento del PG (D14).

### `editorial-standards.md`

- **§2, la quarta colonna**: viene dall'Abbazia della Rotta Sicura, che ne ha 39 (ADR-0057).
- **§2, l'etichetta su ogni box**: L11, 2026-10-01; nelle prove era il difetto più frequente con la skill caricata.
- **§4-bis**: le due tecniche le ha scelte il DM sulle card del 2026-11-19 ([RICERCA-PROSA-PECULIARE](../RICERCA-PROSA-PECULIARE-2026-11.md)).
