# Come si rifà la misura di `--colloca`

> Forma: **guida pratica** ([Diátaxis](../../plans/adr/ADR-0123-la-documentazione-segue-diataxis.md)). Per chi deve controllare quanto ci azzecca `piano_ripresa.py --colloca`, ricalcolare le sue costanti o riprovare una tecnica scartata. Il perché delle scelte è in [COLLOCAZIONE-DELLE-RICHIESTE-PERCHE](../explanation/COLLOCAZIONE-DELLE-RICHIESTE-PERCHE.md), la decisione in [ADR-0180](../../plans/adr/ADR-0180-la-collocazione-delle-richieste-e-una-media-di-due-voti-con-una-probabilita-dichiarata.md). Nodo R-139, scritta il 2026-12-10.

Si parte dalla radice del repo. Serve solo Python 3 (sola libreria standard) per la misura del repo; il banco con le altre tecniche chiede librerie in più (ultima sezione).

## La misura del repo

```bash
python3 scripts/piano_ripresa.py --colloca-misura           # una riga
python3 scripts/piano_ripresa.py --colloca-misura --json    # tutti i numeri
python3 scripts/piano_ripresa.py --colloca-misura --solo-dal 2026-12-02
```

Il corpus è `plans/PIANO-RIPRESA-ORCHESTRATA.md`: 170 nodi al 10/12. Cambia ogni volta che il piano cambia, quindi i numeri di oggi non sono quelli di fra un mese. L'uscita è deterministica: due esecuzioni sullo stesso piano stampano la stessa cosa (lo prova il test).

Che cosa fa, nell'ordine:

1. **La richiesta di prova.** Per ogni nodo, il suo titolo fa da richiesta. Il campo `Fonte` non c'entra: porta l'ora in cui la richiesta è arrivata e darebbe alla misura un indizio che la richiesta vera non ha. Una seconda serie di richieste, le prime quindici parole della `Chiusura`, sta solo nel banco.
2. **Leave-one-out.** Ogni nodo si colloca togliendolo dal corpus (`escludi`). Senza questo, il nodo troverebbe se stesso e il risultato sarebbe il 100%.
3. **Confronto.** L'ondata consigliata si confronta con l'ondata del nodo (`radice_ondata`, che risale i padri fino a una lettera). Ne vengono le righe «fiducia, giusta o no» su cui lavora tutto il resto.
4. **La base.** La percentuale di chi risponde sempre con l'ondata più grande (la I, 36% sul piano intero). Una collocazione che non batte la base non serve.
5. **La soglia, per validazione incrociata.** Si rimescolano i 170 nodi con un seme, si fanno dieci pieghe; in ognuna la soglia è la più bassa che sulle nove pieghe di training (almeno dieci casi sopra soglia) dà una precisione di 0,80, e si prova sulla piega lasciata fuori. Si ripete per venti semi (`random.Random(seme)`, quindi deterministico) e si prende la **mediana** delle soglie scelte, insieme a copertura e precisione fuori campione. Il bersaglio 0,80 è una scelta del nodo, non si ricava da niente: un punto aggiunto da solo su cinque finisce nell'ondata sbagliata.
6. **I coefficienti di Platt.** Regressione logistica a una variabile (Newton-Raphson, penalità minima) sulle 170 coppie (fiducia, giusta o no): dà `a` e `b`. L'errore di calibrazione atteso e il punteggio di Brier si misurano fuori campione, con dieci pieghe per cinque semi, imparando i coefficienti sul training di ogni piega.
7. **Il quantile conforme.** Per ogni nodo la non conformità è 1 meno il punteggio dell'ondata vera; il quantile è il `ceil((m + 1) · 0,8)`-esimo più piccolo su `m` nodi (con `m` = 170, il 137º). L'insieme delle ondate possibili è l'insieme di quelle con punteggio almeno 1 − q. La copertura si misura fuori campione come i coefficienti di Platt.

## Come si leggono i numeri

Il 10/12, sul piano intero, la riga dice: 170 nodi provati, ondata giusta 100 (59%) contro la base del 36%; sopra 0,44 gli automatici sono 71 (42%) e 58 giusti (82%); validazione incrociata: soglia mediana 0,44, copertura fuori campione 43%, precisione 78%; errore di calibrazione 0,150 → 0,039 con Platt (a 6,7, b −2,5); insieme conformale al 80%: q 0,94, copertura fuori campione 81%, 2,11 ondate in media, 29% con una sola; dubbie 58%.

- **Ondata giusta contro base.** La prima deve stare sopra la seconda. Sul sottoinsieme del 2/12 non succede (66% contro 67%), perché in quei 58 nodi l'ondata I ne ha 39: lì l'etichetta è troppo sbilanciata per dire qualcosa.
- **Automatici e giusti.** Sono i nodi sopra soglia e quanti hanno l'ondata giusta. Il secondo numero va letto contro il bersaglio: 82% sul piano, 78% fuori campione, dove le costanti non hanno visto il nodo.
- **Soglia mediana.** Se si allontana da `SOGLIA_COLLOCA` di più di 0,10, il test fallisce.
- **Errore di calibrazione, prima e dopo.** Il dopo deve essere più basso.
- **Copertura conforme.** Attesa 80%, garantita solo in media e sotto l'ipotesi che le richieste somiglino ai nodi del corpus. Il test pretende almeno 75%. Se scende molto sotto l'80%, le richieste vere stanno finendo fuori dalla distribuzione dei nodi.
- **Ondate in media e insiemi con una sola.** Dicono quanto il comando sia deciso: 2,11 ondate e il 29% di insiemi singoli vuol dire che spesso resta incerto fra due.
- **Dubbie.** Quante proposte finiscono in card. Il 58% è tanto, ed è il prezzo del bersaglio 0,80.

## Quando si ricalcolano le costanti

Il test `test_colloca_misura_sul_piano_vero` in `scripts/tests/test_piano_ripresa.py` confronta la misura con le costanti nel codice e fallisce quando si allontanano: soglia di più di 0,10, `a` di più di 1,5, `b` di più di 0,6, `q` di più di 0,06. Succede quando il piano cresce molto o cambia la sua forma, e quando si cambia il modo di contare (le parole, l'alpha, i pesi). Si ricalcolano così, tutte insieme:

1. `python3 scripts/piano_ripresa.py --colloca-misura --json`.
2. Si copiano nel codice `cv.soglia_mediana` in `SOGLIA_COLLOCA`, `incertezza.platt.a` e `.b` in `PLATT_A` e `PLATT_B`, `incertezza.conformale.q` in `CONFORMALE_Q`.
3. Si rilancia `python3 -m pytest -q scripts/tests/test_piano_ripresa.py -k colloca`.
4. Se la misura è cambiata davvero, si scrive in `plans/MEMORIA-STORICA.md` con i numeri di prima e di dopo; non si ritocca una costante per far passare il test.

Cambiare la fiducia (per esempio i pesi della media) sposta tutte e tre le costanti: Platt e il quantile sono calcolati sulla fiducia, non sono indipendenti da essa.

## Provare un'altra tecnica con il banco

Il banco con le altre tecniche non è nel repo. Sta in `/mnt/project-files/colloca-banco-2026-12-10/`: `LEGGIMI.md` lo descrive, e i risultati sono `RISULTATI-selezione-annidata.txt` e `RISULTATI-strati-ablazione-calibrazione.txt`. Non si copia negli script del repo: ha bisogno di librerie che il repo non vuole.

Per rifarlo:

1. In un ambiente a parte, fuori dal repo (un venv in `/tmp`), si installano `snowballstemmer`, `scikit-learn`, `numpy` e, solo per gli embedding, `torch` per CPU e `sentence-transformers`. Si lancia con `HF_HUB_DISABLE_XET=1`. I modelli sono `intfloat/multilingual-e5-small` e `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, circa 470 MB scaricati la prima volta.
2. Gli script cercano i propri file in `/tmp/lab` e le librerie in `/tmp/lab/pk2`. Il modo più semplice di adattare i percorsi è un collegamento: `ln -s /mnt/project-files/colloca-banco-2026-12-10 /tmp/lab`, e le librerie installate con `pip install --target /tmp/lab/pk2` se non stanno già nell'ambiente. Altrimenti si cambiano i percorsi nelle prime righe di `voti.py` e dei file che la richiamano.
3. Si lancia dalla radice del repo, perché gli script leggono `plans/PIANO-RIPRESA-ORCHESTRATA.md` del giorno.
4. L'ordine: `voti.py` calcola i quindici voti (probabilità sulle nove ondate per ogni nodo, per le due serie di richieste) e li salva in `/tmp/lab/V.pkl`; poi `anal.py` fa la selezione in avanti e all'indietro dentro la validazione incrociata, il confronto con la media di tutti i voti e lo stacking; `anal2.py` fa gli strati cumulativi, l'ablazione (che cosa succede togliendo un voto) e la calibrazione. Gli script `run1.py`...`run9.py` sono le prove di una tecnica alla volta, da cui vengono le tabelle in MS-0394; `banco.py` contiene i pezzi in comune (tokenizzatori, BM25, BM25F, valutazione e soglia).
5. Il piano di oggi non è quello del 10/12: i numeri non torneranno al decimale. Si rifanno prima con il piano di oggi quelli della adottata (NB+BM25), e si confronta una tecnica nuova con quelli, non con le tabelle di questo documento.

## Quando si riconsidera una tecnica scartata

Una tecnica scartata entra se, misurata su richieste vere (non sui titoli dei nodi), l'IC95 della differenza di AURC dalla adottata sta sopra zero **su entrambe le serie**, e il guadagno vale il costo. Il costo di ogni strato è nella spiegazione. Il passaggio utile è il registro degli esiti, ancora da fare: ogni collocazione proposta con la sua correzione, da cui si rifanno le tabelle con richieste vere. Fino ad allora la differenza resta fra titoli, e i titoli sono la forma più favorevole.
