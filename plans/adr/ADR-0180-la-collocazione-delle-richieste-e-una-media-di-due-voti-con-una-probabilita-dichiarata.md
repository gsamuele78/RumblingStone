# ADR-0180 — La collocazione delle richieste è la media di due voti in stdlib, con una probabilità dichiarata

**Stato**: proposta (2026-12-10)
**Data**: 2026-12-10
**Decisione-fonte**: Jfs, 10/12, nel thread del nodo R-139: ridurre gli errori di collocazione con le tecniche della comunità applicabili in modo deterministico (16:00); cercare altre tecniche, misurare anche le scartate come strati, e scegliere la combinazione migliore; infine documentare da che cosa è composta, in che modo e come si rifà la misura (16:06).
**Rapporti**: nodo R-139 di [ADR-0161](ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md); la regola dello standard di fatto del 2026-11-08 e [ADR-0179](ADR-0179-le-decisioni-su-uno-standard-citano-la-fonte-letta.md) per le fonti; [ADR-0056](ADR-0056-una-norma-senza-misura-non-esiste.md) per la misura. Spiegazione in `docs/explanation/COLLOCAZIONE-DELLE-RICHIESTE-PERCHE.md`, misura in `docs/how-to/GUIDA-MISURA-COLLOCA.md`.

## Contesto

Ogni richiesta nuova deve entrare nel piano sotto un'ondata. Il piano ha 170 nodi al 10/12 e l'ondata I da sola ne ha il 36%: chi risponde sempre «I» ha ragione una volta su tre. La prima versione di `--colloca` usava il solo BM25 e una soglia di 0,80 scelta a occhio: 99 ondate giuste su 170 (58%), 59 collocazioni automatiche, 49 giuste (83%).

Mancavano due cose. La prima è un metodo che sbagli meno: l'errore di collocazione costa una card in più a Jfs se il comando è troppo prudente, un nodo nell'ondata sbagliata se è troppo audace. La seconda è un modo di dire quanto è sicuro: «fiducia 0,44» non vuol dire che una proposta su due è giusta.

Le tecniche sono state cercate e provate in un banco fuori dal repo, `/mnt/project-files/colloca-banco-2026-12-10/` (`LEGGIMI.md`; `run1.py` a `run9.py`, `voti.py`, `anal.py`, `anal2.py`, risultati in `RISULTATI-selezione-annidata.txt` e `RISULTATI-strati-ablazione-calibrazione.txt`). Le tecniche citate, con quello che se ne è ricavato: SetFit (embedding di frasi con una testa addestrata su pochi esempi), stacking e calibrazione di scikit-learn (`StackingClassifier`, `CalibratedClassifierCV` con Platt o isotonica), predizione conforme di MAPIE (split conformal con LAC o APS, copertura marginale garantita sotto scambiabilità). I nomi vengono dalla ricerca in rete del thread del nodo il 10/12; gli indirizzi delle pagine non sono stati riletti scrivendo questo ADR, quindi la regola di ADR-0179 (indirizzo e data di lettura) qui è rispettata solo per il banco, non per le fonti in rete.

## Decisione

1. **La collocazione è la media di due voti**, entrambi in sola libreria standard e deterministici:
   - BM25 (k1 1,5, b 0,75) su titolo e `Chiusura` di ogni nodo, con le parole ridotte ai primi 6 caratteri e senza parole vuote; i tre nodi più vicini votano l'ondata, pesati dal punteggio;
   - Complement Naive Bayes (alpha 1, TF-IDF con frequenza sublineare), uguale a `ComplementNB` di scikit-learn fino a 1e-15, addestrato sulle ondate dei nodi.
2. **L'ondata è il massimo della media** dei due punteggi, e la **fiducia è quel valore massimo**.
3. **La soglia è 0,44** (`SOGLIA_COLLOCA`): la mediana delle soglie scelte da una validazione incrociata di 10 pieghe per 20 semi, con bersaglio di precisione 0,80, scelta sul training e applicata al test. Sopra, l'azione è `aggiungi`; sotto, la collocazione è **dubbia** e l'azione è `card`.
4. **La probabilità stimata** che l'ondata sia giusta è la fiducia calibrata con Platt (regressione logistica a una variabile): a 6,7, b −2,5 (`PLATT_A`, `PLATT_B`).
5. **Le ondate possibili** sono l'insieme conformale con punteggio LAC, alpha 0,2, quantile q 0,94 (`CONFORMALE_ALPHA`, `CONFORMALE_Q`): tutte le ondate il cui punteggio è almeno 1 − q.
6. **Le costanti si ricalcolano da `--colloca-misura`**, e il test fallisce se si allontanano (soglia di 0,10, `a` di 1,5, `b` di 0,6, `q` di 0,06). La procedura è nella guida di misura.
7. `--colloca` e `--colloca-misura` stampano anche la probabilità stimata, le ondate possibili e l'incertezza; il resto dell'esito non cambia.

Misura, sul piano di 170 nodi (`python3 scripts/piano_ripresa.py --colloca-misura`):

| | Solo BM25, soglia 0,80 | Due voti, fiducia da Naive Bayes, soglia 0,44 | Questa decisione |
|---|---|---|---|
| Ondata giusta | 99 (58%) | 102 (60%) | 100 (59%) |
| Automatici | 59 | 72 | 71 (42%) |
| Automatici giusti | 49 (83%) | 58 (81%) | 58 (82%) |

Base «sempre l'ondata I»: 36%. Validazione incrociata: soglia mediana 0,44, copertura fuori campione 43%, precisione 78%.

Incertezza, fuori campione:

- calibrazione di Platt: errore di calibrazione atteso (cinque classi) da 0,150 a 0,039, Brier da 0,231 a 0,211 (dieci pieghe per cinque semi); la fiducia grezza è troppo bassa, con media 0,44 contro il 59% di ondate giuste;
- insieme conformale: copertura 81% contro l'80% attesa, 2,11 ondate in media, 29% di insiemi con una sola ondata;
- 58% di collocazioni dubbie sui 170 nodi (sotto soglia); fra quelle sopra soglia sbaglia ondata il 18%.

Sui 58 nodi del 2/12 (`--solo-dal 2026-12-02`): ondata giusta 66% contro la base del 67% (l'ondata I ne ha 39), 27 automatici (47%) e 23 giusti (85%), calibrazione da 0,222 a 0,158 su un campione piccolo, 53% di dubbie.

### Il metodo di scelta, e che cosa ha scartato

La richiesta di Jfs era di sommare le tecniche e scegliere la combinazione migliore, misurando anche quelle già scartate come strati. Si sono provati quindici voti (Naive Bayes con prefisso, con Snowball e con n-grammi; BM25 kNN; BM25F kNN; n-grammi kNN; RRF kNN; RM3 kNN; Rocchio; SVM lineare su parole e su n-grammi; regressione logistica su parole; regressione logistica su e5; kNN su e5-small e su MiniLM) su due serie di richieste, il titolo del nodo e le prime 15 parole della sua Chiusura, sempre in leave-one-out. La misura di merito è l'AURC (area sotto la curva precisione contro copertura), con l'IC95 della differenza ottenuto ricampionando i nodi a coppie.

La selezione in avanti e all'indietro è stata fatta dentro 10 pieghe per 5 semi: la combinazione e la soglia si scelgono solo sul training. Strati cumulativi sulla adottata (AURC pooled 0,774 titoli / 0,766 Chiusure):

| Strato | AURC titoli / Chiusure | Differenza dall'adottata, IC95 |
|---|---|---|
| più n-grammi kNN, Rocchio, BM25F (stdlib) | 0,798 / 0,753 | [+0,002; +0,046] / [−0,044; +0,016] |
| più dodici voti con scikit-learn | 0,805 / 0,764 | [+0,009; +0,053] / [−0,030; +0,025] |
| più embedding (tutti, torch CPU) | 0,825 / 0,775 | [+0,023; +0,080] / [−0,018; +0,035] |

Nessuno strato ha l'intervallo sopra zero su entrambe le serie: gli strati aiutano sui titoli e sulle Chiusure non cambiano niente di misurabile. I dettagli per voto, le tabelle della selezione e dello stacking sono in `docs/explanation/COLLOCAZIONE-DELLE-RICHIESTE-PERCHE.md` e nel banco.

## Alternative considerate

| Opzione | A favore | Contro, e che cosa costa |
|---|---|---|
| **Media di Naive Bayes e BM25, in stdlib, con Platt e conforme** (scelta) | nessuna dipendenza, deterministica, ogni pezzo si rifà con un comando, dichiara la sua incertezza | nessuna differenza a IC95 contro il BM25 da solo sulla precisione; le costanti vanno ricalcolate quando il piano cambia |
| Solo BM25 con soglia a mano (la prima versione) | un metodo solo, nessuna costante da tenere | copertura più bassa a parità di precisione, e una fiducia senza significato |
| Media di tutti i quindici voti | AURC 0,806 titoli, IC95 della differenza [+0,023; +0,080] | sulle Chiusure 0,760 e [−0,018; +0,035]; chiede scikit-learn, torch, circa 470 MB di modello, decine di secondi a ogni chiamata, e un risultato non identico fra versioni delle librerie |
| Selezione automatica dei voti (avanti e indietro, annidata) | combina da sola i migliori | instabile: ogni piega sceglie voti diversi; sulle Chiusure peggiora, differenza IC95 [−0,181; −0,043]; costa un ciclo di selezione a ogni ricalcolo |
| Stacking con regressione logistica | un secondo livello pesa i voti | tutti i voti 0,785 titoli e 0,748 Chiusure, IC95 [−0,014; +0,076] e [−0,038; +0,047]; sulla selezione 0,755 e 0,650; richiede scikit-learn, e addestra su 170 nodi un modello con tanti pesi |
| Strato stdlib (n-grammi kNN, Rocchio, BM25F) | resta in stdlib, +0,024 di AURC sui titoli, IC95 [+0,002; +0,046] | sulle Chiusure −0,013 e [−0,044; +0,016]: guadagno da un lato solo e al limite del rumore |
| Embedding (e5-small, MiniLM), da soli o in strato | il guadagno singolo più grande sui titoli (+0,033 e +0,039) | segno opposto sulle Chiusure per MiniLM (−0,021); torch, circa 470 MB, non deterministico fra versioni |
| SVM lineare su n-grammi | 61,8% di ondata giusta sui titoli | +0,010 e −0,003 aggiunto alla adottata; richiede scikit-learn e circa 22 s |
| Isotonica al posto di Platt | più libera nella forma | con 170 casi tende a sovradattare (rischio noto, non misurato qui); non provata, perché Platt porta già l'errore a 0,039 |
| Conformale con punteggio APS | insiemi adattivi | più complesso, e il LAC copre già l'81% contro l'80% attesa; non provata |
| Propagazione di etichette sul grafo delle dipendenze, caratteristiche dai file toccati o dal nodo padre | informazione in più | una richiesta nuova non ha ancora dipendenze, file né padre: non applicabili |

Le ultime tre righe dicono che cosa non è stato misurato, non che cosa è stato scartato dalla misura.

## Come si riconsidera una tecnica scartata

Una tecnica scartata entra se, su **richieste vere** e non sui titoli dei nodi, l'IC95 della differenza di AURC dalla adottata sta sopra zero su **entrambe** le serie (titolo e prime quindici parole della Chiusura), e il guadagno vale il costo. Il banco dice come rifare la misura: `docs/how-to/GUIDA-MISURA-COLLOCA.md`. Il passaggio che manca è il registro degli esiti, uno dei punti rimasti di R-139: da lì si ricavano le richieste vere e quante collocazioni sono state accettate senza correzioni.

## Le conseguenze

Quello che si paga:

- **Le costanti sono quattro** (`SOGLIA_COLLOCA`, `PLATT_A` e `PLATT_B`, `CONFORMALE_Q`) e dipendono dal piano. Quando il piano cresce molto, il test fallisce e vanno ricalcolate a mano: la procedura è scritta, non automatica.
- **Le scelte sono fatte sul corpus su cui si misura**: alpha, soglia, costanti e la scelta della combinazione. Non c'è un secondo piano di verifica. Nessun risultato è significativo a IC95 contro il BM25 da solo, salvo gli strati elencati e solo sui titoli.
- **Le richieste di prova non sono richieste vere**: sono titoli e Chiusure di nodi. L'ondata `Padre` è un'etichetta tematica rumorosa, e il massimo ottenibile è basso (59% di ondata giusta contro il 36% della base; sui nodi del 2/12 non batte la base).
- **I confini del tipo non sono misurati**: espansione da 0,30 sul punteggio normalizzato del primo vicino, ramo nuovo sotto 0,10.
- **Il 58% delle collocazioni è dubbio** e va in card: è il prezzo del bersaglio di precisione 0,80. Abbassarlo dà più automatici e più errori.
- **Il nodo R-139 resta aperto**: mancano l'hook all'avvio del thread che aggiunge il nodo sopra soglia, la card con le tre posizioni sotto soglia e il registro degli esiti. Una card di Jfs sulla questione è senza risposta (cmsg_019sykApdKEBBe8D8NJyiFEG7YYzJN7ekx8fcfW16EZ9gw).

Quello che si guadagna: sulla stessa precisione dei primi tentativi, sette punti di copertura in più rispetto al solo BM25 (42% contro 35% di automatici), una probabilità che si può citare perché è stata calibrata fuori campione, e un elenco di ondate possibili la cui copertura è dichiarata. Tutto si rifà con `python3 scripts/piano_ripresa.py --colloca-misura`.

**Da rivedere se**: una tecnica scartata supera la regola di ingresso; la copertura conforme fuori campione scende sotto il 75% su richieste vere; la precisione degli automatici nel registro degli esiti scende sotto il 72%, il livello che il test accetta fuori campione.
