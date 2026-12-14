# Rilettura con un modello più forte e distanza dalle AP: booklet della serata del Duello

Nodo R-225, 14/12/2026. Richiesta di Jfs (14/12, 07:47 e 08:07): rileggere il booklet con un modello più forte, correggere solo ciò che la misura mostra migliore, scrivere il metodo in modo che si ripeta, misurare la distanza dalle AP di Paizo e Wizards e annotare come ridurla.

## Il metodo, passo per passo

1. Rigenerare il PDF dal manifest: `python3 scripts/export_booklet_typst.py "07_il Portale Della Forgia Eterna/homebrew/sessione-duello-e-rubino/ARC07-DUELLO-E-RUBINO-SERATA.manifest.json" --all`.
2. Estrarre il testo con `pdftotext -layout` (101 pagine, circa 58.200 parole). La lettura è sul PDF stampato, non sui sorgenti, perché i difetti di rimando e di ordine nascono nell'impaginazione.
3. Passare il testo all'agente `lettore-a-freddo` con `model: opus`, senza dirgli che cosa cercare oltre ai quattro tipi: incongruenze, salti logici, ripetizioni, punti in cui il DM non sa dove cercare. Il lettore non ha scritto il testo e non ha visto le correzioni precedenti.
4. Il lettore dichiara per ogni difetto la pagina, il tipo e se blocca il gioco. Un difetto è bloccante se al tavolo porta il DM a decidere male o a fermarsi.
5. Ogni correzione si controlla due volte: con la grep sul testo del PDF rigenerato e con i test del repo (`scripts/tests/test_misure_in_prova.py`, `misura_stampa.py --check`).
6. Il modello usato va scritto nel resoconto come «richiesto» e «registrato». Qui: richiesto opus, registrato opus.

## Che cosa ha trovato

43 difetti: 13 incongruenze, 3 salti logici, 11 ripetizioni, 16 punti in cui il DM non sa dove cercare. Tre bloccanti, 40 fastidi.

| Bloccante | Correzione | Verifica sul PDF rigenerato |
|---|---|---|
| Legenda della mappa M7-B: re in L17 contro «il re è in L13» | segnaposto 4: «parte in L17, al corno avanza in L13»; legenda SVG rigenerata | righe 2883 e 5473 del testo: la legenda dice L17 e L13 |
| «Il drago combatte a −2» senza oggetto, confondibile con «−2 alla prima iniziativa» | «−2 a tutto (tiri per colpire, CA, tiri salvezza e prove)» alla prima occorrenza, «−2 a tutto» dopo; soglia di fuga 112 pf anche nella regia | nessuna riga con «combatte a −2» |
| «Il re è sotto i 60 pf» contro «due colpi del drago lo mettono a terra» | «dopo il primo colpo» in quattro righe | nessuna riga con «60 pf» riferita al re |

## Limiti della lettura, da dire

- Attenzione piena su circa l'80% delle righe; pagine 1-61 lette prima che il contesto del lettore fosse compattato, con citazioni dalle note.
- Tabelle e schede a due colonne meno a fondo. Mappe lette solo come testo.
- Non verificati dal lettore: pf e CD dell'adulto maturo, la scena in cui le pergamene rialzano Re Thorek, le statistiche di Zog'tar, Balvar e del Vecchio contro l'SRD.
- Non c'è una seconda lettura dopo le correzioni. Il miglioramento misurato riguarda solo i tre bloccanti. I 40 fastidi sono tutti aperti e elencati qui sotto.

## I fastidi ancora aperti

Il livello 14° detto in modi diversi (pp. 12, 15, 16, 33, 51, 54, 58, 62, 64, 69); rimandi di pagina e di capitolo che puntano al master e non al booklet («p. 91 del master», «tabella B4 del master», «Appendice B del master», «§8 B», «p. 67-bis» al posto di X-bis); «Adulto» contro «adulto maturo»; l'indice dei read-aloud con 260 blocchi che il booklet non stampa; «Gli scontri senza griglia» richiamato e non stampato; gru, argani e baliste assenti dalla legenda M7-B; Thorgrim e Brynja assenti dal foglio della serata; schede duplicate (Vecchio, wyvern, re, Brynja, guardia reale) e circa 16 pagine su PNG morti o fuori scena. I tagli e le deduplicazioni grandi sono di Jfs.

## Distanza dalle AP

Misura: `python3 scripts/misura_distanza_pagine.py --volume --manifest <manifest>` contro `docs/audit/volume-booklet.json` (Burnt Offerings ed estratto di Red Hand of Doom, misurati il 10/11/2026). Prima e dopo le correzioni la misura è identica.

| Indicatore | Booklet Duello | Riferimento AP | Che cosa fare |
|---|---|---|---|
| S1, capitoli con introduzione di almeno 500 caratteri | 3 su 13 | 1,0 (tutti) | Un'introduzione per capitolo: prosa di gioco, con la skill di stile |
| S3, tabelle entro una pagina dal PNG che citano | 0% | 0,545 e 1,0 | Spostare le schede dei PNG accanto alla tabella che le nomina, dopo il taglio dei duplicati |
| S3, nome del PNG nella stessa pagina | 4% | riferimento nel file `docs/audit/volume-booklet.json` | Idem |
| S4, regole e PNG | 9 su 4 | valore di riferimento nello stesso file; la lettura 9/4 va riletta con `--dettaglio` prima del taglio | Meno schede fuori scena: è il taglio delle 16 pagine |
| S6, parole ripetute | 15,2% (7.816) | 0,011 e 0,004 | Una scheda per creatura, rimandi invece di copie, A.1-bis senza ripetizioni |
| Immagini | 7% | non confrontato | I 31 gettoni sotto i 300 dpi restano dichiarati (tetto 31) |

Il divario più grande è nelle ripetizioni: il booklet è un montaggio di capitoli che vengono da master e appendici diversi, e ogni creatura ricorre in più capitoli. Le AP stampate hanno una scheda sola e rimandi. Ridurre la distanza vuol dire togliere le copie, non scrivere di meno: la misura va rifatta dopo ogni taglio.
