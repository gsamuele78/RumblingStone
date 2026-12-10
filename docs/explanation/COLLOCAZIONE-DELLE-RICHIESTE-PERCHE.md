# Perché `--colloca` mette una richiesta nel piano così

> Forma: **spiegazione** ([Diátaxis](../../plans/adr/ADR-0123-la-documentazione-segue-diataxis.md)). Racconta di che cosa è fatto `piano_ripresa.py --colloca`, perché ogni pezzo c'è e quanto ci si può fidare. La decisione è in [ADR-0180](../../plans/adr/ADR-0180-la-collocazione-delle-richieste-e-una-media-di-due-voti-con-una-probabilita-dichiarata.md); i comandi, le soglie e le righe del modo stanno in [RIFERIMENTO-PIANO-DI-RIPRESA](../reference/RIFERIMENTO-PIANO-DI-RIPRESA.md); come si rifà la misura è in [GUIDA-MISURA-COLLOCA](../how-to/GUIDA-MISURA-COLLOCA.md). Nodo R-139, scritta il 2026-12-10.

Il nodo R-139 non è chiuso: restano l'hook all'avvio del thread, la card sotto soglia e il registro degli esiti. Quello che segue riguarda la parte già nel codice, il giudizio su dove va una richiesta.

## Il problema

Il piano di ripresa (`plans/PIANO-RIPRESA-ORCHESTRATA.md`) è un albero: nove ondate, dalla A alla I, e sotto ognuna i nodi `R-nnn`. Ogni richiesta nuova di Jfs deve diventare un nodo, e prima bisogna decidere sotto quale ondata. Fatto a mano, lo fa chi ha letto il piano per intero, cioè quasi nessuno: il piano ha 170 nodi e cresce ogni giorno.

`--colloca "<testo>"` propone la posizione. Non scrive nel piano. Se la proposta è abbastanza sicura (sopra la soglia) il punto si può aggiungere da solo; altrimenti serve una card a Jfs con le prime tre posizioni. Una richiesta messa nell'ondata sbagliata non fa danni subito e se ne accorgono in pochi, quindi il comando deve dire anche quanto è sicuro, e la sicurezza dichiarata deve corrispondere ai fatti.

## Di che cosa è fatto

Il comando legge titolo e `Chiusura` di ogni nodo, toglie le parole vuote («di», «che», «sotto») e riduce ogni parola ai primi sei caratteri, così «collocare», «collocazione» e «colloca» si incontrano. Poi due metodi indipendenti, entrambi in sola libreria standard, votano l'ondata.

**BM25.** È il punteggio che i motori di ricerca usano da trent'anni per dire quanto un testo somiglia a una domanda: conta quante parole rare hanno in comune, senza premiare i testi lunghi (costanti k1 1,5 e b 0,75, i valori consueti). I tre nodi più vicini alla richiesta votano ciascuno l'ondata a cui appartengono, pesati dal proprio punteggio. Il risultato è una quota per ondata. Sa dire «questa richiesta somiglia a quei tre nodi» e non sa niente delle ondate in generale: se i vicini sono pochi e sparsi, vota male.

**Complement Naive Bayes.** È un classificatore che impara dai 170 nodi quali parole segnano quale ondata, guardando per ogni ondata le parole che compaiono fuori da essa (Rennie e altri, 2003, pensato per classi sbilanciate come le nostre: l'ondata I ha da sola il 36% dei nodi). Usa le parole pesate TF-IDF con frequenza sublineare, e un'alpha di 1. Il codice riproduce `ComplementNB` di scikit-learn: sullo stesso corpus le probabilità coincidono fino alla quindicesima cifra. Dà una probabilità per ogni ondata. Sa generalizzare («parole di documentazione» porta alla H anche senza un vicino identico) e sbaglia dove le parole sono ambigue.

I due metodi sbagliano in posti diversi, ed è questo che rende utile la media. Il punteggio di ogni ondata è metà della probabilità del Naive Bayes e metà della quota del BM25. L'ondata consigliata è quella col punteggio massimo, e **la fiducia è quel punteggio**. Una versione precedente teneva l'ondata del solo Naive Bayes e usava il BM25 come conferma, con fiducia zero se i due non concordavano. Sull'esattezza la differenza è piccola (102 ondate giuste su 170 contro 100 di oggi, 72 automatici contro 71, 58 giusti in entrambi); si è passati alla media perché dà un punteggio a ogni ondata e non solo alla prima, e senza un punteggio per ondata non si può calibrare né costruire l'insieme delle ondate possibili.

## Che cosa dicono i numeri che stampa

**Fiducia** è un numero da 0 a 1 che ordina le proposte dalla meno alla più sicura. Non è una probabilità: sui 170 nodi la fiducia media è 0,44 e l'ondata consigliata è giusta nel 59% dei casi, quindi il numero grezzo dichiara meno di quello che vale. Serve per confrontare una proposta con un'altra e per decidere dove mettere la soglia, e per niente altro.

**Soglia (0,44, `SOGLIA_COLLOCA`).** Da 0,44 in su la proposta è «sicura» e il punto si può aggiungere; sotto, la collocazione è **dubbia** e va in card. Il valore non è scelto a occhio: in una validazione incrociata si divide il piano in dieci parti, si sceglie la soglia sui nove decimi come la più bassa che dà l'80% di ondate giuste, e la si prova sul decimo lasciato fuori; si ripete con venti rimescolamenti diversi e si prende la mediana delle soglie scelte. Il 10/12 il risultato è 0,44 sui titoli e 0,43 sulle prime quindici parole della Chiusura. Sul piano intero, sopra 0,44 stanno 71 nodi su 170 (42%) e 58 hanno l'ondata giusta (82%).

**Probabilità stimata.** È la fiducia riportata a una probabilità vera con la calibrazione di Platt: una regressione logistica con una sola variabile, che impara dai 170 casi quanto vale davvero ogni livello di fiducia. I coefficienti sono a = 6,7 e b = −2,5 (`PLATT_A`, `PLATT_B`), e la formula è `1 / (1 + exp(−(6,7 · fiducia − 2,5)))`. Fiducia 0,44 corrisponde a circa il 61%. La calibrazione serve perché «sicura al 61%» deve voler dire che su cento proposte così se ne azzeccano circa 61. L'errore di calibrazione atteso (la distanza media fra probabilità dichiarata e frequenza osservata, su cinque gruppi di uguale numerosità) scende da 0,150 a 0,039, misurato fuori campione (dieci pieghe per cinque semi: i coefficienti sono sempre imparati su pezzi di piano diversi da quelli su cui si valutano). Il punteggio di Brier, che somma gli scarti quadratici, scende da 0,231 a 0,211.

**Ondate possibili.** Una sola ondata consigliata nasconde che a volte due o tre sono plausibili. L'insieme conformale è l'elenco di tutte le ondate il cui punteggio è almeno 0,06, cioè 1 meno `CONFORMALE_Q` (0,94). La regola viene dalla predizione conforme, in forma split con il punteggio LAC (se una proposta ha punteggio basso per l'ondata vera, è «poco conforme»): si prende, fra i 170 casi, quanto è poco conforme il caso al livello 80%, e si include ogni ondata che passerebbe quel livello. La garanzia, dimostrata sotto scambiabilità, è che in media l'ondata vera sta nell'insieme almeno l'80% delle volte. Fuori campione sta nell'81%. L'insieme ha in media 2,11 ondate e nel 29% dei casi una sola. Quando l'insieme ha una sola ondata il comando dice «poco dubbio»; con più ondate, «dubbia».

**Collocazione dubbia.** Sotto soglia, il 58% dei 170 nodi. Di quelle sopra soglia sbaglia ondata il 18%. Il comando non pretende di fare meglio: dove non sa, chiede.

## Perché non ci sono più strati

La richiesta di Jfs del 10/12 era di provare le tecniche della comunità, anche quelle scartate, come strati sommati, e di tenere la combinazione che migliora. Le tecniche cercate in rete e nelle buone pratiche sono sei famiglie: ranking BM25 e varianti (BM25F con pesi per campo, RM3 che amplia la domanda con i documenti trovati, fusione RRF di classifiche); classificatori su parole e su n-grammi di caratteri (Naive Bayes, SVM lineare, Rocchio, regressione logistica); embedding di frasi (e5-small e MiniLM, anche nella forma SetFit di embedding con una testa addestrata su pochi esempi); stacking (un secondo modello che pesa i voti del primo livello, `StackingClassifier` di scikit-learn); calibrazione (Platt, isotonica, `CalibratedClassifierCV`); predizione conforme (MAPIE, split conformal con LAC o APS). Le ultime due sono nel comando. Due idee sono state scartate in partenza perché non si applicano a una richiesta nuova: la propagazione di etichette sul grafo delle dipendenze e le caratteristiche dai file toccati o dal nodo padre; la richiesta, quando arriva, non ha ancora dipendenze, file né padre.

Il banco ha provato quindici voti sui 170 nodi, ognuno in leave-one-out (la richiesta è il titolo del nodo, che si colloca senza se stesso). I quindici: Naive Bayes (prefisso, Snowball, n-grammi), BM25 kNN, BM25F kNN, n-grammi kNN, RRF kNN, RM3 kNN, Rocchio, SVM lineare (parole e n-grammi), regressione logistica sulle parole, regressione logistica su e5, kNN su e5-small e su MiniLM. Due serie di richieste, per vedere se una tecnica funziona solo sui titoli: il titolo del nodo e le prime quindici parole della sua Chiusura.

Le misure sono AURC, l'area sotto la curva che mette in ascisse la quota di proposte accettate (dalle più sicure) e in ordinate quante sono giuste: più è alta, meglio le proposte sicure sono davvero giuste. Le differenze sono accompagnate dall'IC95, l'intervallo di confidenza al 95% ottenuto ricampionando i nodi; un intervallo che comprende lo zero dice che la differenza potrebbe essere rumore.

Selezione in avanti e all'indietro dei voti, dentro dieci pieghe per cinque semi (la scelta dei voti e della soglia solo sul training), contro la media adottata di Naive Bayes e BM25, AURC su titoli e su Chiusure:

| Combinazione | Titoli | Chiusure | Differenza dall'adottata, IC95 (titoli; Chiusure) |
|---|---|---|---|
| Naive Bayes e BM25, media (adottata) | 0,749 | 0,751 | — |
| Selezione avanti e indietro | 0,776 | 0,744 | [−0,095; +0,029]; [−0,181; −0,043] |
| Media di tutti i 15 voti | 0,806 | 0,760 | [+0,023; +0,080]; [−0,018; +0,035] |
| Stacking con regressione logistica, tutti i voti | 0,785 | 0,748 | [−0,014; +0,076]; [−0,038; +0,047] |
| Stacking sulla selezione | 0,755 | 0,650 | [−0,051; +0,058]; [−0,153; −0,025] |

La selezione è instabile: ogni piega sceglie voti diversi (sui titoli l'SVM a n-grammi in 44 pieghe su 50, MiniLM in 37, e5 in 27) e sulle Chiusure peggiora in modo significativo. Lo stacking non batte la media semplice.

Gli strati, aggiunti uno alla volta alla adottata (AURC pooled, cioè sulle serie insieme; adottata 0,774 titoli e 0,766 Chiusure):

| Strato | Titoli | Chiusure | Differenza, IC95 (titoli; Chiusure) |
|---|---|---|---|
| più n-grammi kNN, Rocchio, BM25F (stdlib) | 0,798 | 0,753 | [+0,002; +0,046]; [−0,044; +0,016] |
| più dodici voti con scikit-learn | 0,805 | 0,764 | [+0,009; +0,053]; [−0,030; +0,025] |
| più embedding (tutti, torch) | 0,825 | 0,775 | [+0,023; +0,080]; [−0,018; +0,035] |

Un solo voto in più alla adottata, ΔAURC sui titoli e sulle Chiusure: kNN su e5 +0,033 e +0,011; MiniLM +0,039 e −0,021; regressione logistica su e5 +0,031 e −0,004; BM25F +0,017 e −0,015; SVM a n-grammi +0,010 e −0,003. Il segno cambia da una serie all'altra.

Nessuno strato ha l'intervallo sopra zero su entrambe le serie. Sui titoli, la forma che le richieste reali hanno più spesso, gli strati aiutano; sulle Chiusure non cambiano niente di misurabile. Costano scikit-learn, torch, circa 470 MB di modello, decine di secondi a ogni chiamata e un risultato che non è identico fra versioni delle librerie. Per questo sono scartati. Si riconsiderano se, su richieste vere, l'IC95 della differenza di AURC sta sopra zero.

Il banco e i suoi risultati stanno in `/mnt/project-files/colloca-banco-2026-12-10/` e fuori dal repo: la guida di misura dice come rifarli.

## Che cosa non si sa

Una collocazione giusta qui è «la stessa ondata del nodo vero», e le ondate non sono classi pulite: `Padre` è un'etichetta tematica e un nodo di documentazione di un'ondata di piattaforma ha un'altra ondata, con ragione. Il massimo ottenibile è basso: l'ondata giusta è il 59% dei casi sul piano intero contro il 36% di chi risponde sempre «I».

Sul sottoinsieme dei 58 nodi del 2/12 (`--solo-dal 2026-12-02`) il comando non batte la base: ondata giusta 66% contro 67%, perché l'ondata I ne ha 39. Gli automatici sono 27 (47%) e 23 giusti (85%); la calibrazione scende da 0,222 a 0,158, con un campione piccolo.

Le scelte (alpha, la soglia, le costanti di Platt e del quantile) sono fatte sullo stesso piano su cui si misura, senza un secondo piano di verifica. Le richieste di prova sono titoli e Chiusure di nodi, non richieste vere. Nessun risultato è significativo a IC95 contro il BM25 da solo, salvo i casi nella tabella. I confini del tipo (espansione di un nodo da 0,30 sul punteggio normalizzato del primo vicino, ramo nuovo sotto 0,10) non sono misurati: il piano non dice se un nodo è nato come espansione.

La prima volta che il comando incontrerà richieste vere, la misura giusta è registrare ogni collocazione con l'esito (accettata o corretta) e rifare le tabelle su quei dati. Il registro non c'è ancora: è uno dei punti rimasti di R-139.
