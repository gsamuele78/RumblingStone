# I segreti dell'orda — solo per il DM

> **Per chi**: il DM. I giocatori leggono il libretto (`ARC08-18`), non questo
> file: quello che sta qui lo scoprono sul campo, quando succede.
> **Cosa c'è**: le capacità dei reparti dell'orda, l'avanguardia della
> Sessione 1 (mazzo, sergente, statblocchi della ricognizione, tracciatore),
> le scelte fatte fra i numeri dell'arco che non si accordavano, il mazzo e le
> carte dell'assedio (§4), le schede di battaglia dei comandanti e del drago
> (§5).
> **Stato**: proposta (ADR-0096). Le capacità sono nelle simulazioni di
> `plans/esperimenti/battaglia-campale-2026-10-21/assedio_v3.py`; le carte
> dell'avanguardia in `avanguardia.py`.

---

## 1. Le capacità dei reparti dell'orda

Vengono dalle schede delle unità di `ARC08-02` §1 e §4, lette con i numeri del
libretto. Il DM non le spiega, ma dice sempre il numero del bersaglio
(«stavolta contro 32»). La prima volta racconta quello che si vede, senza
spiegare la regola.

| Reparto | Capacità | Effetto nel libretto | Fonte |
|---|---|---|---|
| **Orchi** | **Carica selvaggia** | nel round in cui arrivano sul fronte: **+1** AU e **−2** DU. Se Dara ha avuto il presagio nella Sessione 1, al round 1 del Giorno 1 non vale (`ARC08-DEF-2`, Scena 1, le leve) `[INFERRED — Il presagio di Dara toglie agli orchi sia il +1 AU sia il −2 DU?; base: «gli orchi arrivano senza slancio», ARC08-DEF-2 Scena 1, che rinvia a questa tabella]` | `ARC08-02`, unità orchi (AU +7 e DU 12 al primo round) |
| **Orchi** | **Furia** | a 4 PFU o meno: **+1** AU | `ARC08-02`, unità orchi (AU +7 a ≤4 PFU) |
| **Hobgoblin** | **Formazione tattica** | se sul fronte ci sono due o più reparti di hobgoblin (i guerrieri non contano: non marciano al tamburo), ognuno ha **+1** DU | `ARC08-02` e `ARC08-01`, unità hobgoblin |
| **Lupi e goblin** | **Sbilanciare** | il reparto nanico che hanno davanti ha **−2** al bianco, una volta sola anche con due reparti di lupi davanti | `ARC08-02`, unità worg (−2 DU al bersaglio) |
| **Giganti** | **Bombardamento** | due macigni per settore; ignora le merlature delle Mura | `ARC08-02`, giganti |

Come si raccontano, la prima volta:

- la Carica selvaggia è il muro di scudi che arretra di un passo sotto l'urto,
  e gli orchi che restano scoperti dopo;
- la Formazione tattica è il suono: gli hobgoblin avanzano al passo, al
  tamburo, e gli scudi si chiudono fra un reparto e l'altro;
- lo Sbilanciare sono i lupi che tirano le caviglie e i goblin che tagliano i
  tendini a chi cade.

## 2. L'avanguardia (Sessione 1, libretto §13)

### Il mazzo, round per round

È la versione più dura, la stessa di `avanguardia.py`. La ferocia è quella
dell'assedio: feroce, se il DM non dice altro. I reparti hanno i numeri del
libretto §11 (all'orda feroce: lupi e goblin AU 9, DU 19, PFU 10; hobgoblin
AU 12, DU 22, PFU 10).

| Round | Carta | Cosa arriva |
|---|---|---|
| 1-2 | **I lupi cavalcati** | un reparto di lupi e goblin per squadra, che sbilancia (§1). Se cade, ne arriva un altro |
| 3 | **La pattuglia avanzata** | arrivano gli hobgoblin: il fronte di ogni squadra sale a due, e il **sergente** dà **+1** ad AU e DU di tutta l'avanguardia. Da qui ogni reparto distrutto è sostituito da un reparto di hobgoblin, senza limite: l'avanguardia è lunga quanto la pazienza del gruppo |
| 4 | nessuna | |
| 5 | **Il corno di Grimjaw** | un altro **+1** ad AU e DU di tutta l'avanguardia, +2 col sergente. Si legge il box sotto |

Il giocatore che ha scelto l'orda pesca le carte e decide su quale squadra
cadono i lupi; il DM gli dà questo paragrafo e il successivo, non il resto
del file.

> **Read-aloud (Tolkien lead) — il corno.** *Dalla cresta viene un suono
> lungo, basso, che non è di un animale. Le file degli hobgoblin si fermano
> tutte insieme, e poi ripartono più in fretta. Laggiù, in piedi sulla
> cresta, un orog con una benda nera guarda verso le mura e non si muove.
> Che fate?*

Grimjaw non si sfida e non si colpisce: la cresta è a 400 m, oltre la
portata dell'arco di Dara (330 m). Guarda, e ricorda chi ha visto.

### Il sergente

Si può **Sfidare** dal round 3 (libretto §13): l'eroe lascia la squadra per
un round e lo affronta sulla mappa del pendio. Ha **50 pf**; quando ne ha
perso la metà fugge, come un comandante, e il suo +1 esce dall'avanguardia; ma non è un comandante
dell'assedio, e la sua fuga non dà il +2 al morale (libretto §13). Se muore
nel duello vale lo stesso. La retroguardia è un'altra
cosa: copre la ritirata e non porta al duello.

È lo stesso sergente della postazione degli scout nella ricognizione. Se lì
è morto o è stato preso, la carta del round 3 arriva **senza il suo +1**.

**Il sergente** · *hobgoblin bladebearer* di *Red Hand of Doom* (D&D 3.5,
⚠️ **non SRD**), dal PCGen `hobgoblin bladebearer 6 liv longsword`, con
l'armatura completa al posto della corazza di piastre +1 · GS 6 · hobgoblin
guerriero 6°, Medio, LM · Iniz +4 · scurovisione 18 m · Ascoltare +1,
Osservare +1 · CA **21** (armatura completa +8, Des +1 fino al tetto
dell'armatura, anello di protezione +1, Difesa con Due Armi +1), contatto 12,
colto alla sprovvista 20 · pf **50** (6d10+12) · Temp +7, Rifl +6, Vol +5 ·
velocità 6 m · *spada lunga +1* +11/+6 (1d8+6, 19-20); con due spade +9/+4
(1d8+6, 19-20) e *spada lunga perfetta* +9/+4 (1d8+3, 19-20) · For 16, Des
18, Cos 15, Int 10, Sag 12, Car 8 · Combattere con Due Armi, Combattere con
Due Armi Migliorato, Difesa con Due Armi, Arma Focalizzata e Arma
Specializzata (spada lunga), Volontà di Ferro, *Oversized Two-Weapon
Fighting* (⚠️ non SRD, *Complete Warrior*: la seconda spada lunga conta come
arma leggera) · due pozioni di *cura ferite moderate*, il corno · lingue
Comune, Goblin.
*Nota di conto*: l'armatura completa toglie 6 a Scalare, Saltare, Muoversi
Silenziosamente e Acrobazia del PCGen (Scalare +3, Muoversi Silenziosamente
+3, Acrobazia +0) e porta la velocità da 9 a 6 m. La scheda del Bestiario
`hobgoblin-sergente-cr5` (guerriero 5°, 37 pf) è il sergente di un reparto
qualunque; questo è più forte, e vale solo per l'avanguardia.

### La ricognizione: pattuglia e scout

Gli statblocchi della Sessione 1, scena della ricognizione. Fonti nell'ordine
del DM: le schede di *Red Hand of Doom* sono D&D 3.5 ma ⚠️ **non SRD**
(PCGen in `Bestiario/pregen-pcgen/png_La_mano_rossa_del_destino/`, trascritte
in `Bestiario/mostri/`).

**Goblin cavalcatore di worg** (×3, la pattuglia) · *goblin worg raider*,
non SRD · GS 5 · goblin guerriero 5°, Piccolo, LM · Iniz +4 · scurovisione
18 m · Ascoltare +1, Osservare +3, Nascondersi +9, Muoversi Silenziosamente
+9, Cavalcare +17 · CA 19, contatto 15, colto alla sprovvista 15 · pf 42
(5d10+10) · Temp +6, Rifl +5, Vol +1 · *arco corto composito perfetto* +12
(1d4, ×3), entro 9 m +13 (1d4+1); *scimitarra perfetta* +7 (1d4, 18-20) ·
Tiro in Sella, Combattere in Sella, Tiro Ravvicinato, Tiro Preciso, Arma
Focalizzata (arco corto) · lingue Comune, Draconico, Goblin.

**Worg** (×3, le cavalcature) · scheda del Bestiario `worg-cavalcatura-cr2`,
avanzato a 6 DV (⚠️ potenziamento: l'SRD dà 4 DV e 30 pf) · GS 2 · bestia
magica Media, NM · Iniz +2 · scurovisione 18 m, visione crepuscolare,
**fiuto** (sente chi passa entro 9 m; 18 m se il vento gli porta l'odore, 4,5 m se chi passa è sottovento) · Ascoltare +7,
Osservare +7, Nascondersi +4, Muoversi Silenziosamente +7, Sopravvivenza +2
(+6 seguendo col fiuto) · CA 14 · pf 51 · Temp +7, Rifl +7, Vol +4 ·
velocità 15 m · morso +9 (1d8+4) e **sbilanciare** gratuito (+3) · Allerta,
Attacco Naturale Migliorato (morso), Robustezza Migliorata (⚠️ non SRD).

La pattuglia intera: EL 8 (tre GS 5; i worg non la alzano di un punto intero).

**Hobgoblin regolare** (×9, la postazione degli scout) · *hobgoblin
regular*, non SRD · GS 2 · hobgoblin combattente 3°, Medio, LM · Iniz +1 ·
scurovisione 18 m · Ascoltare +3, Osservare +2 · CA 19 (cotta di maglia
perfetta, scudo pesante +1), contatto 11, colto alla sprovvista 18 · pf 23
(3d8+6) · Temp +6, Rifl +3, Vol +1 · velocità 6 m · *spada lunga perfetta*
+6 (1d8+1, 19-20); arco lungo composito (+1) +4 (1d8+1, ×3) · Allerta, Arma
Focalizzata (spada lunga) · *mantello della resistenza +1*, una pozione di
*cura ferite moderate* · lingue Comune, Goblin.

Gli scout sono nove più **il sergente** qui sopra: EL 9 circa. Pattuglia e
scout insieme: EL 10 circa. Con tre pregen gli scout sono sei più il
sergente.

### Il tracciatore dell'avanguardia

Una riga per squadra, fino a due reparti nemici ciascuna. Si copia su un
foglio e si cancella a matita.

| Squadra | Nemico 1 · PFU | Nemico 2 · PFU | Tacche | Mezze trappole | Travolta |
|---|---|---|---|---|---|
| Borin (Guardia) | ______ □□□□□□□□□□ | ______ □□□□□□□□□□ | □□□ | □□□□□□ | □ |
| Dara (balestrieri) | ______ □□□□□□□□□□ | ______ □□□□□□□□□□ | □□□ | □□□□□□ | □ |
| Harbek (veterani) | ______ □□□□□□□□□□ | ______ □□□□□□□□□□ | □□□ | □□□□□□ | □ |
| Nala (veterani) | ______ □□□□□□□□□□ | ______ □□□□□□□□□□ | □□□ | □□□□□□ | □ |
| capitano (veterani) | ______ □□□□□□□□□□ | ______ □□□□□□□□□□ | □□□ | □□□□□□ | □ |

<!-- storico -->Fino al 2026-11-14 la terza squadra era di «Thorin»: il pregen chierico si chiama Harbek Runaforte per scelta del DM (card del 14/11).<!-- /storico -->

Sotto: round □□□□□□ · sergente in campo □ · sergente fuggito □ · corno □ ·
morale della rocca ____.

## 3. Le scelte fra numeri che non si accordavano

La ricerca nell'arco ha trovato fonti che si contraddicono. Il libretto ha
preso queste, e le altre restano dove sono senza correzioni in questo
giro.

| Cosa | Le versioni | Scelta del libretto |
|---|---|---|
| Massi dei giganti | AU +14 (`ARC08-02` fino al 2026-11-09: era l'attacco col randello), +8 (il masso dell'SRD: BAB +9, Des −1, taglia −1, +1 razziale; ADR-0118), 3d8 dal gomito della strada a ~100 m, incremento 36 m (`Mappe` L2), 2d8+12 (scontri) | **due macigni per settore a d20 + 9** (+8 e il morale +1 dei giganti). Fino al 2026-11-09 la carta era un macigno a d20 + 14; la simulazione `tre_giorni.py` dà la stessa battaglia con le due forme (orda feroce, nessuna breccia: 50% prima, 54% ora; posizioni tenute 74% e 73%), mentre un macigno solo a +9 la rende più facile (61%) |
| Riserva | 30 nani senza postazione nel cortile esterno, che il DM manda alla breccia (DM, 2026-10-22; `Mappe` L2, MAPPA 2) | nel libretto (§1) entra nel settore che cede come terzo reparto della schiera, e non torna indietro `[CANONE — DM 2026-11-04, P16, la ritirata e i tunnel]` |
| Baliste | 10 con AU +10 (`ARC08-01`, `ARC08-02`, `ARC08-03` e MAPPA 2, allineati il 2026-12-22 per scelta del DM; il +10 è il conto del mastro artigliere, ADR-0118), 12 (archivio) | **un tiro per torre a round**, d20 + 10, perché nel libretto le altre stanno sui settori senza giocatore. Sulla mappa ogni torre ne ha due: la seconda è di scorta `[INFERRED — Nel libretto la seconda balista di ogni torre è di scorta e non tira?; base: libretto §7-bis, «una balista»; MAPPA 2, 2 baliste per torre; le simulazioni contano un tiro per torre]`. Contro il drago, al sorvolo, tirano tutte e due (`ARC08-DEF-2`, Scena 2): è un tiro sulla mappa, non un round di libretto |
| Carica | +2 att/−1 CA, +2 att/+2 danni/+1 morale (due righe di `mass_combat_guide_Dm.md`) | l'ordine **Caricare**: +2 al rosso, −2 al bianco |
| Comandare | Car CD 15 (`ARC08-02`), Diplomazia CD 18 (`ARC08-01`) | il gesto **Comandare** senza prova |
| Trappole | 2d6, +2 danni, 4d6 ×3, −2 CA in quattro file | una trappola **annulla una tacca del Giorno 1 o del Giorno 2**, nel settore che i giocatori vogliono |
| Morale | scala ±5 (`ARC08-02`), ±4 (variante 2d6), −6 (`Mappe` L3) | scala ±5, sui dadi al massimo ±2 (libretto §6) |
| Morale all'alba del Giorno 1 | +1 (libretto fino al 2026-12-24), il numero lasciato dalla Sessione 1 (`ARC08-DEF-2` §0-bis) | quello lasciato dalla Sessione 1; **+1** se non è stata giocata `[INFERRED — All'assedio si parte dal morale lasciato dalla Sessione 1, e da +1 solo se non è stata giocata?; base: ARC08-DEF-2 §0, «se la scheda manca», e §0-bis, «Il morale della rocca»]` |
| Quando vale il morale perso | nessuna fonte lo dice | dal conto in poi: i dadi del round usano per tutti il morale dell'inizio (libretto §2) `[INFERRED — Il morale perso in un round vale dal conto in poi, per tutti i settori?; base: libretto §10, «si tira tutti insieme»]` |
| Olio bollente | non c'è in nessun file | non c'è nemmeno qui |

Le strutture (mura 1.800 pf in `ARC08-02` contro 240 in `Mappe` L2) restano
fuori dal libretto: la breccia si misura con le tacche, non con i pf delle
mura. Il **cancello ha 200 pf** `[CANONE — DM 2026-10-21]`: valgono nei
combattimenti sulla mappa coi PG, e nel libretto non si traducono in niente.

## 4. Il mazzo, la ferocia e le carte (era il §12 del libretto)

Stava nel libretto dei giocatori; dal 2026-10-21 sta qui, perché il libretto dice che quello che l'orda sa fare i giocatori lo scoprono sul campo `[CANONE — DM 2026-10-21]`.

**Il mazzo dell'orda.** Ogni giorno, per ogni settore, quattordici reparti
mescolati: sei di hobgoblin, quattro di guerrieri, tre d'orchi, uno di lupi.
Si pesca a caso. Quello che resta nel mazzo a fine giorno non torna.

**La ferocia.** Un numero solo, da dire prima della battaglia, che si somma
ad AU e DU di tutti i reparti dell'orda. Le percentuali sono dalle prove con
il terreno, le capacità, le baliste e da tre a sei trappole.

| Orda | AU e DU | Breccia contenuta, «pieno» | Posizioni tenute, «pieno» |
|---|---|---|---|
| **Normale** | −1 rispetto al libretto §11 | quasi sempre | quasi 9 volte su 10 |
| **Feroce** (default) | come in §11 | 8-9 volte su 10 | 6 volte su 10 |
| **Terrificante** | +1 rispetto al libretto §11 | 5-6 volte su 10 | 2 volte su 10 |

Con le trappole che valgono il primo e il secondo giorno, ognuna fino alla
sesta toglie all'orda feroce tre o quattro probabilità su cento di aprire una
breccia. Negli script la ferocia ha un numero: normale = 1, feroce = 2,
terrificante = 3.

**Le carte dell'orda.** Una per round al massimo, in un settore a scelta;
solo i giganti tirano in tutti i settori. Le simulazioni hanno provato i
giganti, la breccia del cancello e il soffio; Gorthak, Grimjaw, la palla di
fuoco, il gesto Sfidare e il Fuoco di copertura non sono ancora provati e si
tarano al primo tavolo. Le capacità dell'orda sono al §1.

| Giorno | Carta | Effetto |
|---|---|---|
| 1-2 | **I giganti** | round 2: **due macigni per settore** (otto giganti, quattro settori). Per ognuno il DM tira d20 + 9 contro la DU di un reparto del settore, anche lo stesso (con il +1 del primo giorno e il morale; le merlature delle Mura non contano), e usa la tabella del rosso |
| 1-2 | **Gorthak al cancello** | comandante: il Cancello può **Sfidare**. Finché c'è, il fronte del Cancello sale di uno |
| 1-2 | **La palla di fuoco** | 1d4+1 PFU a un reparto; il giocatore tira d20 + 5 contro 16, se riesce dimezza |
| 2 | **La breccia del cancello** | non occupa un round: dall'inizio del giorno il fronte del Cancello sale di uno. Con Gorthak sale di due |
| 2-3 | **Grimjaw e la guardia nera** | comandante: si può **Sfidare**. Finché c'è, i reparti dell'orda nel suo settore hanno **+1** ad AU e DU (§5) |
| 3 | **Il soffio** | round 2: ogni reparto sulle Mura perde 1d4 PFU (§5, il drago) |
| 3 | **La ritirata** | non occupa un round: il terzo giorno ha quattro round, poi tutti verso il Cuore della Montagna |

**Cosa si legge nella tabella dei bonus** (`ARC08-10-ESITI-E-CONTINGENZE.md`
§5) alla fine dell'assedio:

| Obiettivo | Pieno | Parziale | Fallito |
|---|---|---|---|
| **Breccia contenuta** (§5.2) | nessuna breccia nei giorni 1 e 2 | una | due o più |
| **Comandanti logorati** (§5.2) | Gorthak e Grimjaw fuggiti feriti o abbattuti (`ARC08-DEF-2`, §0-bis, «Il comandante a 0 pf o meno») | uno dei due (Grimjaw ricacciato dal Re non conta) | nessuno |
| **Cantitrici protette** (§5.2) | le Mura non cedono il giorno 2 | cedono al round 4 o 5 | cedono entro il round 3 |
| **Posizioni tenute** (§5.3) | alla ritirata restano tre quarti dei reparti o più | da un terzo a tre quarti | meno di un terzo |
| **Re Thorek** ed **evacuazione** (§5.3) | come nel master, nella resistenza al Cuore | | |

Le Cantitrici sono un obiettivo, non una carta: si annunciano all'alba del
secondo giorno. Nel modo A le righe di massa sono **parziali**, e contano solo
i combattimenti sulla mappa.

## 5. Le schede di battaglia dei comandanti e del drago

Quello che serve al DM quando la carta è in gioco. I numeri vengono da
`ARC08-DEF-2` (Scene 2, 4 e 6, Appendice A), dove stanno le regole intere;
Gorthak è al §4 e nella Scena 2. Quelli di Fauci e del cavaliere sono i più
recenti, scelti dal DM il 2026-12-23.

Nessuno di loro è un reparto: non ha AU, DU e PFU e non occupa un posto sul
fronte. Contro un comandante c'è il gesto **Sfidare**
`[INFERRED — Un comandante si può colpire anche coi rossi dei reparti e col gesto Combattere, e con che DU?; base: libretto §5, che dà solo Sfidare; ARC08-DEF-2 non dà a nessuno di loro AU, DU e PFU]`.

### Grimjaw

| | |
|---|---|
| **Entra** | Giorno 2, round 1, nel settore che ha preso più tacche ieri; a pari, dove ci sono meno reparti; a pari ancora, alla Torre Est. Giorno 3, round 1, se il DM gioca la carta: dove il Giorno 2 non è stato sfidato o da dove è fuggito, coi pf che la notte gli ha lasciato |
| **Nel round di battaglia** | i reparti dell'orda nel suo settore hanno **+1** ad AU e DU. Con l'orda feroce il bianco si tira contro **35** (hobgoblin), **31** (guerrieri), **32** (orchi, lupi); la Carica selvaggia e la Furia si aggiungono come sempre |
| **Un attacco suo ai reparti** | nessuno `[INFERRED — Nel round di battaglia Grimjaw toglie PFU di persona, oltre al +1 che dà ai suoi?; base: ARC08-DEF-2, Scena 4, che gli dà solo il +1]` |
| **Nel duello** | CA 27, 122 pf; *spada bastarda* +24/+19/+14 (1d10+10, 17-20). Dal round di combattimento 2, in Furia: +28 pf, +26/+21/+16 (1d10+12). Presenza: Volontà CD 19, o −2 a colpire entro 9 m |
| **Sotto 61 pf** | ripiega dietro la guardia: **+2** al morale della rocca, la carta esce per quel giorno |
| **Sotto 30 pf, o se cade Fauci** | si ritira del tutto; il Giorno 3 vedi la domanda aperta in `ARC08-DEF-2`, Scena 4 |
| **A 0 pf o meno** | abbattuto: **+2** al morale della rocca, al posto di quello della fuga. La carta esce dall'assedio. Il −3 dell'orda si segna sulla scheda della serata e non tocca i dadi del libretto |
| **Se nessuno lo sfida** | Giorno 2: alla fine del round 2 lo ricaccia il Re, a racconto. La carta esce per quel giorno, **senza** il +2, e il Re prende 4d10+20 danni. Giorno 3: al corno del drago, round 2, la guardia lo porta via, senza il +2 |

### La guardia nera

| | |
|---|---|
| **Entra** | con Grimjaw: quattro orog, sulla sua stessa carta |
| **Nel round di battaglia** | niente di suo: non riempie il fronte e non tira `[INFERRED — Nel round di battaglia la guardia nera toglie PFU o occupa un posto sul fronte?; base: ARC08-DEF-2, Scena 4, che alla carta dà solo il +1; quattro soldati non fanno un reparto da dieci (libretto §1)]` |
| **Nel duello** | CA 21, 45 pf l'uno; *ascia bipenne* +14/+9 (1d12+12), con Attacco Poderoso +11/+6 (1d12+18). Due davanti chiudono la cima e due stanno ai lati di Grimjaw: per arrivare a lui prima si abbatte uno dei due davanti |
| **Quando smette** | mai. Se Grimjaw ripiega, lo copre e resta indietro. Se cade, due lo riportano al campo e gli altri coprono la ritirata fino alla morte; se ne resta uno, lo trascina da solo; se non ne resta nessuno, Grimjaw resta dov'è caduto |

### Le dieci guardie del capitano

| | |
|---|---|
| **Entrano** | mai nei tre giorni di libretto. Sono dell'ondata finale della 3A, round 12, e solo se Grimjaw è stato abbattuto: vengono col capitano minore |
| **Nel round di battaglia** | niente `[INFERRED — Se il DM vuole le dieci guardie in un settore del libretto, quali AU, DU e PFU hanno?; base: nessuna: ARC08-DEF-2 le usa solo sulla griglia, e dieci soldati farebbero un reparto (libretto §1)]` |
| **Sulla griglia** | la scheda della guardia nera qui sopra; il capitano, `Bestiario/mostri/hobgoblin-captain-cr8.md` |
| **Quando smettono** | non sfidano nessuno: al turno del capitano, round 13, escono con lui dalla porta di mithral |

### Fauci di Palude e il cavaliere

| | |
|---|---|
| **Giorno 1, round 4 · il sorvolo** | sopra la Torre Ovest, dopo la palla di fuoco. I balestrieri della torre perdono **1d4 PFU**, senza tiro `[INFERRED — Al sorvolo il 1d4 PFU lo perde ogni reparto di balestrieri della torre, o è uno solo in tutto?; base: ARC08-DEF-2, Scena 2, «come la carta del soffio del Giorno 3», che lo toglie a ogni reparto]`. Gli eroi entro 90 m tirano Volontà CD 25: chi fallisce ha **−2** al gesto. Dara e chi è sulla torre prendono anche il soffio, 16d4 di acido, Riflessi CD 29 dimezza |
| **La risposta degli eroi** | un'azione contro il drago al posto del gesto. Se gli toglie almeno 1 pf, **+1** al morale della rocca |
| **Giorno 3, round 2 · il soffio** | ogni reparto sulle Mura perde **1d4 PFU**. Poi suona il corno del drago e la Scena 6 si gioca sulla mappa: quel round i reparti lo tirano da soli |
| **Se il Re cade sul cancello** | **−2** al morale della rocca, per i round 3 e 4 |
| **Con i rossi, i gesti e le baliste del libretto** | non si colpisce: non è un reparto. Le baliste contro di lui tirano sulla mappa, +8 (`ARC08-DEF-2`, Scena 2) |

**Sulla mappa · Fauci**, GS 16: CA 40 con *armatura magica*, 36 senza,
contatto 10; 337 pf; Tempra +24, Riflessi +19, Volontà **+20**; RD 10/magia, RI
22. Soffio, 16d4 di acido, Riflessi CD 29 dimezza: a ogni soffio sceglie la
linea di 30 m (poi aspetta 1d4 round) o, con *Shape Breath*
`[Private source — Draconomicon]`, il **cono di 15 m** (poi 1d4+1)
`[CANONE — DM 2026-12-23, Shape Breath al posto di Volontà di Ferro]`. *Dissolvi
magie*: d20 + 7. A terra: morso +34 (2d8+10), artigli, ali e coda +31. Sotto
~230 pf se ne va.

**Sulla mappa · il cavaliere**, hobgoblin Guerriero 7 / Guardia Nera 4, GS 11
`[CANONE — DM 2026-12-23, card «cavaliere di Fauci»]`: CA 23, 21 senza scudo; 104
pf; Tempra +15, Riflessi +6, Volontà +6. *Lancia da cavaliere +1* +17/+12/+7
(1d8+7, ×3). In carica, con due mani, *forza del toro* e Punire il Bene: +21,
3d8+66 (critico 5d8+110) con Attacco Poderoso a −3; +24, 3d8+48 senza. Aura di
Disperazione: −2 ai tiri salvezza entro 3 m.

⚠️ `ARC08-DEF-2` (§0-bis, Scena 6, A.5 e A.6) porta ancora i numeri di prima:
Volontà +22, cono di 18 m una volta al giorno, cavaliere GS 10 con 95 pf e lancia +16.
Finché non sono allineati, valgono quelli di qui.
