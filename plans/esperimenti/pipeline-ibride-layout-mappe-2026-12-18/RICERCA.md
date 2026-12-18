# Pipeline ibride per l'impaginazione e le mappe: cosa esiste, cosa abbiamo, cosa vale una prova

**Data**: 2026-12-18 · **Richiesta**: Jfs, 18/12 («la community usa pipeline ibride per il layout delle pagine e per le mappe tattiche che non applichiamo e che potrebbero ridurre la distanza dagli AP Paizo e Wizards: ha senso provarle?»)
**Stato**: ricerca e valutazione. Nessun codice, nessun booklet toccato. Il carattere e il fregio sono del thread «Misurare il carattere e aggiungere il fregio dei booklet».

## Informazioni che mancano e ipotesi

- Non ho letto `RIFERIMENTI-AP.md` (i criteri C1-C15 stanno fuori dal repo). Le dimensioni di una pagina AP che dico «non misurate» sono quelle che non compaiono in `misura_stampa.py` e `misura_distanza_pagine.py`.
- Il sito di Typst Universe e la pagina di O'Donovan non erano raggiungibili dal container. Le licenze dei pacchetti Typst della community non le ho lette alla fonte, e il metodo di O'Donovan lo conosco solo dal riassunto di una ricerca web. Sono segnati sotto.
- Ipotesi: «distanza dagli AP» vuol dire le misure già in uso (S1-S5 di ADR-0122, `misura_stampa`), più il voto cieco di Jfs. Non c'è altro metro accettato.

## 1. Cosa abbiamo già provato e misurato

| Tema | Esito | Dove |
|---|---|---|
| Giudice VLM d'impaginazione (R-169) | Bocciato. 8B: 13/20 diretto, 8/20 affiancate, 11/20 a punti; 27B: 9-11/20. Bias di posizione. Soglia 16/20 | `giudice-impaginazione` in memoria, ablazione 14/12 |
| Misure fisse a pixel | Margini e interlinea separano 5/5. Fiumi non scattano, riquadri e titoli parziali. Rilevatori scritti conoscendo i peggioramenti | ablazione 14/12 |
| Varianti di impaginazione misurate | `varianti_stampa.py`: tre varianti (base, interlinea stretta, leggi a colori), solo parametri globali del tema; nessuna cambia struttura o figure | `scripts/varianti_stampa.py` righe 34-43 |
| Standard del volume | S1-S5 misurati su *Burnt Offerings* e *Red Hand of Doom*; 36 misure sotto soglia sui dieci booklet di partenza | ADR-0122, `docs/audit/volume-booklet.json` |
| Linee e vedove | typst 0.15.2 ottimizza di default (`linebreaks: "optimized"` dà lo stesso PDF del default); vedove e orfane 0/0 sull'arco 07 | prova di questo thread su testo di `campaign/lore`, non su un capitolo col tema |
| Stesso schema per le immagini (R-050) | Best-of-N scelto con metrica, colore, regioni, guida i2i: nessuno stadio batte la base oltre lo spread (0,01-0,02) su entrambe le tavole | `flux-r050-pipeline-ibrida` in memoria |
| Mappe: generatore + riparatore + misura | Funziona sui luoghi nuovi, peggiora la coerenza sulle mappe di canone. WFC e OR-Tools scartati | `plans/esperimenti/mappe-strumenti-2026-10-22` |
| Mappe: giocabilità e coerenza | `qualita_mappe`, `collaudo_mappe`, `confronta_mappe`, `misura_resa`, `sovrapposizione_372_1372` | `scripts/` |
| Mappe in stampa | Pianta in stampa: scritte sotto 7 pt da 5820 a 0 | `plans/esperimenti/stampa-mappe-2026-10-30` |
| Hero map con ControlNet | **Mai provata né misurata.** Descritta in `hero-map-comfyui.md` e predisposta da `render_map_blender.py --profondita`, senza esperimenti né un controllo di fedeltà | verifica del cartografo, 18/12 |

La lezione che pesa su tutto: ogni volta che abbiamo messo un giudice automatico sull'aspetto, ha fallito la prova a verità nota; ogni volta che abbiamo misurato una grandezza fisica (margini, interlinea, corpo, schede spezzate, distanza in pagine) la misura ha retto.

## 2. Cosa fa la community

Fonti lette, con quello che dicono e quello che non dicono.

| Pratica | Fonte | Cosa regge |
|---|---|---|
| Impaginazione come ottimizzazione con vincoli (energia estetica, programmazione lineare o convessa) | [brevetto US 7788579](https://patents.justia.com/patent/7788579), [US 8458587](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8458587), [tesi HU Berlin 2010](https://edoc.hu-berlin.de/bitstreams/745c8c2f-cd63-439c-a085-d8e1368cc873/download), [O'Donovan et al., Learning Layouts for Single-Page Graphic Designs](https://www.dgp.toronto.edu/~donovan/layout/) | Funziona per pagine singole a elementi liberi (locandine, slide). Il metodo di O'Donovan, dal riassunto: 40 minuti per un layout, alla pari con designer novizi. Un booklet è testo che scorre, dove contano la rottura di pagina e la posizione delle figure, e lì il paradigma è quello di TeX: penalità e ricerca. Licenze di codice non verificate |
| Linee ottimizzate e controllo di vedove, orfane, sillabazione | Typst, licenza [Apache 2.0](https://github.com/typst/typst/blob/main/LICENSE); parametri `par.linebreaks`, `text.costs`, `text.overhang` esistono in 0.15.2 (compilati in questo thread) | Lo usiamo già per default. Non c'è ottimizzazione a livello di pagina in Typst: non l'ho trovata e non l'ho potuta verificare sulla documentazione, che non era raggiungibile |
| Modelli Typst per giochi di ruolo: [dragonling](https://typst.app/universe/package/dragonling), [pf2e-style](https://typst.app/universe/package/pf2e-style), [owlbear](https://typst.app/universe/package/owlbear), [mythographer-5e](https://sa1g.github.io/p/mythographer-5e/), [Lancer Field Guide](https://tetragramm.itch.io/lancer-typst) | Elenco dalla ricerca web; pagine non aperte | Imitano i manuali ufficiali (colonne, riquadri, blocchi statistiche). Licenze e font da leggere prima di prenderne una riga. Servono come confronto di soluzioni, non come dipendenza |
| Mappe: struttura procedurale, poi pittura | [One Page Dungeon di Watabou](https://watabou.itch.io/one-page-dungeon), [WFC di Gumin](https://github.com/mxgmn/WaveFunctionCollapse) (nel README: i tileset «facili» non producono disposizioni globali interessanti; i vincoli globali sono un limite aperto) | Già valutati. Non servono a mappe di canone scritte a mano |
| Mappe: schizzo o struttura come guida di un modello di diffusione | [ControlNet addestrato su battlemap con Stable Diffusion 1.5](https://huggingface.co/spaces/Learner/jax-diffuser-event-battlemaps/blob/633212d7d03e9bc8f45d982456f2c55fa62cf164/app.py) (licenza non dichiarata nella pagina), moduli Foundry come [AI Battle Map Maker](https://foundryvtt.com/packages/ai-battle-map-maker) e [SceneForge AI](https://foundryvtt.com/packages/sceneforge-ai) (servizi esterni, licenza non leggibile) | È la forma che la community usa davvero. Non ho trovato un flusso documentato che unisca una pianta procedurale con vincolo geometrico misurato: la misura di fedeltà è la parte che nessuno pubblica |

## 3. La tabella onesta

| # | Pratica | La abbiamo? | Cosa manca | Vale una prova? |
|---|---|---|---|---|
| L1 | Varianti di impaginazione per capitolo, scelta con una funzione di costo sulle misure fisse | A metà: `varianti_stampa.py` cambia solo parametri globali | Varianti di struttura (posto di figure e riquadri, colonne, interruzioni) e costo composto da misure già esistenti con vincoli duri | **Sì, piccola.** Un capitolo, solo CPU |
| L2 | Distanza visiva dalla pagina AP con embedding (DINOv2, CLIP) | No | Prova a verità nota: riconosce la pagina peggiorata? | **Sì, quasi gratis.** Le 20 coppie di R-169 esistono già |
| L3 | Confronto con i modelli Typst della community | No | Lettura di cosa fanno per blocchi statistiche, barre laterali, capolettera; licenze | **Sì, solo lettura**, senza adottare niente |
| L4 | Giudice VLM della pagina | Provato | — | **No.** Bocciato due volte, non si ripete |
| L5 | Ottimizzazione continua del layout (O'Donovan e simili) | No | — | **No.** Pagine a elementi liberi, 40 minuti a layout, il nostro difetto è la struttura |
| L6 | Micro-tipografia (`overhang`, `costs`, `linebreaks`) | Sì, i default | Nessuna differenza trovata su un testo di prova (costs a 100-150% e vedove a 1000%: nessun effetto; `simple` aggiunge 8 righe su 294) | **No.** Niente da guadagnare, e la misura lo dice |
| M1 | Pianta deterministica come guida, pittura con modello e vincolo (ControlNet), scarto per fedeltà geometrica, voto cieco | Pezzi: `render_map_blender --profondita`, hero map descritta | Mai provata. Manca l'estrattore di muri da immagine dipinta e la misura di fedeltà (nel repo non esiste: andrebbe scritto da zero, campionando la griglia dell'SVG) | **Sì, su una sola mappa.** È la pratica con più margine rispetto agli AP, perché oggi le mappe sono planimetrie e non illustrazioni |
| M2 | Rifinitura deterministica (ombre, occlusione, texture CC0) | Sì in parte: Blender, texture e oggetti CC0, `misura_resa` | Una misura della resa dell'insieme, non del simbolo | **Dopo M1**, non prima |
| M3 | WFC, generatori con riparatore | Valutati e scartati | — | **No.** Le mappe sono di canone con testo approvato |
| M4 | Distanza visiva da mappe AP | No | Come L2 ma per le mappe | **Solo se M1 produce una mappa dipinta**; senza immagini da confrontare non si misura niente |

Non diversi dalle scelte già prese: nessuna di queste sostituisce il voto cieco di Jfs, che resta il giudizio finale (ADR-0093).

## 4. Le prove proposte

Una card con la consigliata per ciascuna. Ogni prova usa lo standard di fatto come base, si misura contro main e contro gli AP, e si scarta se non supera lo spread.

### P1 · L2: l'embedding riconosce la pagina peggiorata?
**Fase 1, assessment.** Le 20 coppie a verità nota di R-169 con la chiave. **Fase 2, sviluppo.** Estrarre i vettori con un modello aperto (DINOv2, Apache 2.0, da verificare alla fonte) e confrontare la distanza dalla pagina buona. **Fase 3, validazione.** Passa se riconosce la pagina peggiorata in almeno 16 su 20, come la soglia di R-169, e se non sceglie per posizione. Costo: minuti di CPU. Se fallisce si scrive e si chiude.

### P2 · L1: ricerca di varianti di struttura su un capitolo
**Fase 1.** Scegliere un capitolo con difetti misurati (distanza in pagine di S3, schede spezzate). **Fase 2.** Una decina di varianti del posto di mappe e riquadri e delle interruzioni, costo = somma pesata di S1-S5 e `misura_stampa`, con vincoli duri (0 schede spezzate, 0 fuori margine). **Fase 3.** Si tiene solo se batte main oltre lo spread e passa il voto cieco; il rischio dichiarato è che il costo premi ciò che misura e non ciò che piace. Va dopo il fascicolo cieco di R-169 e senza toccare la struttura che R-225 sta cambiando: serve l'accordo dei due thread.

### P3 · L3: confronto con i modelli Typst della community
**Fase 1.** Aprire i pacchetti elencati e leggere le licenze. **Fase 2.** Tabella di cosa fanno per statblock, barre laterali, capolettera, riquadri. **Fase 3.** Si prende una soluzione solo se la nostra la perde alla misura; altrimenti resta una nota nell'ADR.

### P4 · M1: hero map da pianta con ControlNet e gate di fedeltà
**Fase 1.** Una mappa chiave (per esempio il campo dei Cristalli, 30 m × 12 m, o una delle tavole ARC-08). **Fase 2.** `render_map_blender --profondita`, poi pittura con SDXL o SD1.5 + ControlNet depth/lineart su Kaggle o ZeroGPU (niente servizi a carta di credito). N varianti per seme. Gate: la maschera dei muri e delle porte estratta dall'immagine dipinta contro quella del contratto JSON (IoU delle celle di muro; da scrivere). **Fase 3.** Passa se IoU alta e nessun oggetto in posizione assurda (regola di Jfs del 16/12 sulle mappe ARC-08), e se il voto cieco preferisce la dipinta alla pergamena e al riferimento Canva/Gemini. FLUX 3 Klein non ha ControlNet ufficiale al 14/12: la scelta del modello è della card.

## 5. Bozza di ADR

**Contesto.** Le pipeline ibride dei giochi di ruolo vengono da due famiglie: ottimizzazione con vincoli per il layout e generazione più selezione per le immagini. Da noi i giudici automatici sull'aspetto hanno fallito (R-169, R-050); le misure fisiche hanno retto.
**Decisione proposta.** Provare solo ciò che ha una misura deterministica o una prova a verità nota; ogni stadio resta solo se batte la base oltre lo spread; il voto cieco di Jfs decide la bellezza.
**Conseguenze.** Si paga il tempo di quattro prove piccole e un estrattore di fedeltà per le mappe. Si evita di rifare il giudice VLM e di adottare stadi che l'esperienza di R-050 dice neutri. Resta aperto se P2 migliori davvero la distanza dagli AP: la sola distanza misurata finora è S1-S5.

## 6. Documentazione da aggiornare

- `skills/rumblingstone-mapmaking/references/hero-map-comfyui.md`: dice «non ancora provata» ma non nomina l'esito; allineare allo stato di questo documento e a Debian.
- `scripts/comfyui-local/README.md`: riferimenti a Bazzite, superati dal piano (Debian).
