# ADR-0161 — Il lavoro rimasto ha un registro con caselle e una misura

**Stato**: proposta (2026-12-02), in attesa del sì di Jfs
**Data**: 2026-12-02
**Decisione-fonte**: la richiesta di Jfs del 2/12 nel thread «Scrivere il piano di ripresa unificato»: un piano in `plans/`, da completare punto per punto, che tenga insieme thread, casi aperti, milestone e piattaforma, «migliorabile e misurabile come gli altri standard».
**Rapporti**: estende `plans/STATO-E-ORDINE-DEI-PIANI.md` §0 e `plans/INDEX.md` senza sostituirli; segue il modello di [ADR-0152](ADR-0152-la-milestone-pronta-si-misura-su-main.md) (registro più script che misura, exit 0/2, solo stdlib); la regola «una norma senza misura non esiste» è [ADR-0056](ADR-0056-una-norma-senza-misura-non-esiste.md). Il numero 0160 è già usato dalla #548 nel suo ramo; questo ADR prende 0161 e lo prenota in `plans/adr-prenotati.json`.

## Contesto

Il 2/12 il lavoro rimasto stava in sette posti: la tabella di STATO-E-ORDINE §0, il §3-ter della #557, l'audit DIMENTICATI del 30/11, `lavoro-in-corso.json`, le card a Jfs, la memoria del progetto e le checklist dei singoli piani. Nessuno dice, da solo, che cosa tocca adesso e in che ordine. Misurato quel giorno: cinque milestone GitHub tutte «non pronte», sei PR in bozza, sette thread `failed` o `blocked`, undici punti nuovi nell'audit, due piani ancora 🟡 senza che nessun thread li guardi.

Gli standard di fatto per questo problema sono noti: epic e milestone con definizione di «fatto», dipendenze esplicite, limite di lavoro in corso (WIP), un responsabile per voce. Il repo ne ha già una parte (milestone.json, INDEX, regola d'oro dei piani) ma a livello di piano, non di punto.

## Decisione

1. **Un registro unico dei punti**, `plans/PIANO-RIPRESA-ORCHESTRATA.md`. Ogni punto ha un id `R-nnn` che non cambia né si riusa, una casella (`[ ]` aperto, `[~]` in corso, `[!]` fermo su Jfs o su una prova esterna, `[x]` fatto) e cinque campi obbligatori: Resp, Dip, Dal, Chiusura, Misura.
2. **Dove lo stato non si può verificare, la Misura dice «non verificabile:» e il motivo.** Non si inventa uno stato.
3. **WIP = 1**: al più un punto `[~]`, come da regola di Jfs del 30/11.
4. **Il registro non duplica**: il punto rimanda alla fonte (lotto del piano, card, audit). Si spunta qui quando la fonte è chiusa con la prova.
5. **Una misura**, `scripts/piano_ripresa.py`, solo stdlib: legge il registro, dà percentuale di chiusi, età (mediana, massima, oltre 30 giorni), punti non verificabili, punti fermi, punti pronti a partire e PR aperte non citate nel piano. `--check` esce 1 se il registro è rotto: id doppio, dipendenza inesistente o in ciclo, campo mancante, Misura senza comando né «non verificabile», WIP superato, punto fatto con dipendenza aperta.
6. **Il controllo entra nella routine del lunedì** (punto R-091 del registro), non in CI: l'esito dipende da `gh` e dalla rete, e un punto spuntato a mano non deve bloccare una PR di contenuto.
7. **A ogni rilascio di piattaforma si rivedono documentazione e README** (aggiunta di Jfs del 2/12). Il README è il punto di partenza della documentazione e non un elenco che si allunga con le decisioni nuove: dice che cosa è il progetto, come si parte, dove sta ogni cosa (mappa in forma Diátaxis, già quella di `docs/`), roadmap e milestone con stato misurato. La documentazione porta diagrammi Mermaid sul funzionamento (modello C4 per contesto e contenitori, flussi per sessione, catena degli agenti e canali). Il rilascio non si tagga senza la revisione e senza la misura prima e dopo. La misura è un solo comando che riusa i rilevatori esistenti (link: `validate_docs.py --sorgenti`; indici: `documentazione_allineata.py`; leggibilità: `misura_craft.py --stile`) e aggiunge solo diagrammi, età e rimandi del README. Link rotti e diagrammi che non compilano bloccano la CI; età, leggibilità e copertura sono misure del lunedì con tetto che non peggiora. I punti sono R-080 a R-085 del registro; il controllo nuovo lo scrive `sviluppatore`.
8. **Il piano è un DAG a due livelli e lo stato si calcola** (aggiunta di Jfs del 2/12). `Padre` dà l'albero (le ondate sono le radici), `Dip` gli archi fra rami, senza cicli né nell'uno né negli altri. Ogni punto ha un padre; `[x]` vale solo con `Visto: #PR o SHA · data · chi`; lo stato delle ondate si calcola dai punti. Ogni thread nuovo si aggancia a un punto (campo `Thread`, riga «Nodo: R-nnn» nelle istruzioni) o ne aggiunge uno. Un algoritmo di consenso non serve: l'ordine delle scritture lo dà git e il coordinatore decide un merge alla volta. Valgono due sue idee: stato come funzione deterministica del registro e visti che si aggiungono e non si tolgono. Le falle F1-F8 e le correzioni sono nel §9-ter del piano.
9. **Dove il lavoro può deviare, l'automatismo dice come rientrare** (aggiunta di Jfs del 2/12). Thread senza nodo, PR senza nodo, `[x]` senza prova, nodi aperti da oltre 14 giorni, `[~]` senza thread, card e decisioni in chat, deroghe, lavoro fuori dal repo: per ciascuno `piano_ripresa.py --rientro` stampa la riga o il comando esatti per riportarlo nel piano. Una deroga a una regola si scrive come punto con `Visto` e motivo nello stesso commit. Gli automatismi (hook «Nodo:», visto dalla PR, routine, riconciliazione, cruscotto nel README) sono i punti R-100..R-106; finché non esistono, il controllo è manuale e il piano lo dichiara.
10. **Le scelte di Jfs sono card, e il coordinatore serializza piano e merge** (aggiunta di Jfs del 2/12). Una scelta che implica un'opinione di Jfs si apre come card con la soluzione consigliata e si segnala al coordinatore; il punto è `[!]` con `Card: cmsg_…`. Una PR modifica del piano solo il proprio nodo, dichiarato con «Nodo: R-nnn»; le PR entrano una alla volta nell'ordine del coordinatore (`piano_ripresa.py --ordine`). Si evita così il conflitto di scrittura senza un algoritmo di consenso: lo scrittore è uno, e git ne conserva l'ordine. Limite: finché R-107 non esiste, «solo il proprio nodo» si controlla a mano nella revisione.
11. **Sei limiti all'automatismo** (approvati da Jfs il 2/12): budget di token per nodo, lettura del solo ramo, sottografo della campagna, potatura mensile, ricostruzione da git e misura mensile dei pezzi persi (R-109..R-114). Il rischio maggiore del sistema è la burocrazia: più regole significano più blocchi e più token. La misura mensile serve a decidere se ne vale la pena, e se i pezzi persi non scendono verso zero in tre mesi il sistema si rivede. Finora nessuno dei sei esiste come codice.

## Alternative considerate

- **Solo la §0 di STATO-E-ORDINE.** Scartata: ha una riga per piano e il lavoro rimasto è fatto di punti che attraversano i piani (P1 e P2 della piattaforma, una milestone, una PR).
- **GitHub Projects o issue.** Scartata: Jfs lavora con ADR e file nel repo, e le card dei thread non stanno su GitHub. Un registro nel repo si legge anche offline e dai thread.
- **Estendere `lavoro-in-corso.json`.** Scartata: descrive filoni vivi, non punti con dipendenze e criteri di chiusura. Resta la fonte della deriva.
- **Una nuova regex in CI al posto dello script.** Scartata: il formato ha dipendenze e cicli, che una regex non controlla.

## Le conseguenze

- Il punto di partenza del 2/12: 61 punti, 3 chiusi (4,9%), 22 fermi su altri, 14 non verificabili. Sono numeri di partenza, non obiettivi.
- Ogni rilascio costa una revisione della documentazione: è tempo di Jfs per i tagli di testo e di un thread per il resto. Le misure di partenza della documentazione (2/12): 3 file con diagrammi Mermaid, 31 file in `docs/`, README di 274 righe.
- Si paga la manutenzione: chi chiude un punto lo spunta nello stesso commit. Se non lo fa, `--check` non se ne accorge: la deriva (PR aperte non citate) è l'unico segnale automatico, ed è parziale.
- Il piano può invecchiare. Lo stato di #559, del lotto A e di diversi thread è «non verificabile» oggi e va riletto alla prima piega.
- `--check` controlla la forma, non la verità: una casella `[x]` con una Misura falsa passa. La prova resta nella PR.

**Da rivedere se**: dopo quattro settimane (punto R-092) la mediana dei punti `[!]` supera 14 giorni, o più di un terzo dei punti resta «non verificabile», o `--check` boccia per cose che non sono errori, o la misura della documentazione (regola 7) non si muove in tre rilasci di fila.
