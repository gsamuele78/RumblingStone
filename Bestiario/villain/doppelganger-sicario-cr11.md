# Il sicario doppelganger (senza nome nel canone)
**Faction**: drow-sonjak (ingaggio, non membro) | **Role**: sicario, colpo su un PG solo | **Environment**: urbano (Dauth, Cannath Vale) | **CR**: 11 | **Source**: Monster Manual 3.5 SRD, doppelganger (`dnd-35-srd`, d20srd.org/srd/monsters/doppelganger.htm) + Ladro 10 (SRD, classi) · Avanzamento: SRD Miglioramento dei mostri (DMG 3.5, `npc-villain-boosting/references/boost-methods-35.md`) · Equipaggiamento: tabella PF NPC Gear, riga di livello 11, 16.350 mo (benchmark PF, non SRD; la riga DMG 4-23 non è nel repo) | **Status**: proposed

> ⚠️ **Il nome e la storia non ci sono.** Il sicario non ha un nome nel canone: la traccia lo chiama «il doppelganger» e «il ladro». Classe, equipaggiamento, veleno e tattiche sono scelte di questa scheda, e sono **INFERRED** dove lo dicono (domande in fondo). Nessun fatto di canone nuovo.

```statblocco
gs: 11
tipo: Medium monstrous humanoid (shapechanger), Rogue 10 (ladro, classe nonassociata) [INFERRED — domanda: ladro 10 o altra classe?; base: la traccia dice «ladro», la build è una scelta di questa scheda]
taglia: Media
spazio: 1,5 m
portata: 1,5 m
ca: 22
ca-dettaglio: contatto 14, colto alla sprovvista 22 (armatura naturale +4, cuoio borchiato +1 +4, Des +3, anello di protezione +1 deviazione +1; Schivare prodigioso tiene la Des)
pf: 81
pf-dado: 4d8+8 (26) + 10d6+20 (55) = 81, medie, non tirate
ts: Temp +9, Rifl +15, Vol +9
attributi: For 8 Des 16 Cos 14 Int 10 Sag 12 Car 14
velocita: 9 m
iniziativa: +7
attacchi:
  - Mischia pugnale +1 +15/+10/+5 (1d4, 19-20/x2; Arma Accurata usa la Des) + attacco furtivo 5d6 (forma umanoide)
  - Presa +10 (BAB +11, For -1)
  - Mischia schiaffo +10 (1d6-1), solo in forma naturale (SRD)
  - Veleno: Ferita, Tempra CD 18 (dose del mandante, non SRD: vedi Note)
voci:
  - Talenti (5, 1 + DV/3 = 1 + 14/3 = 5): Schivare, Grande Tempra (SRD); Arma Accurata (per il colpo: Des al posto della For con il pugnale); Iniziativa Migliorata (per il colpo e la fuga); Mobilità (per la fuga: +4 CA contro gli attacchi di opportunità mentre si muove nella folla). Prerequisiti verificati: Schivare richiede Des 13; Mobilità richiede Schivare; Arma Accurata richiede BAB +1.
  - Capacità di ladro (10): Attacco furtivo 5d6 (1d6 ogni due livelli), Trovare trappole, Eludere (2), Senso delle trappole +3 (9), Schivare prodigioso (4), Schivare prodigioso migliorato (8), Maestria delle abilità (10: Raggirare, Camuffare, Muoversi Silenziosamente) [INFERRED — domanda: è la scelta giusta?; base: la capacità è del Ladro 10 SRD, la scelta dei tre no].
  - Abilità (gradi totali 17, massimo per abilità di classe; gradi di ladro 104 = (8 + Int 0) × 4 al primo livello + (8) × 9 livelli): Raggirare 23* (+4 se legge la mente, 27), Camuffare 23 (35 recitando e con cambio di forma, 39 con la mente), Percepire Intenzioni 18, Ascoltare 18, Osservare 18, Nascondersi 29, Muoversi Silenziosamente 29, Raccogliere informazioni 8, Diplomazia +3, Intimidire +3 (SRD)
```

> **Il conto.** Il doppelganger SRD è CR 3, 4 DV, Liv. adj. +4 (SRD). Ladro 10 è una classe **nonassociata**: CR +1 ogni due livelli finché i livelli di classe pareggiano i DV (4), poi +1 per livello. CR = 3 + 2 + 6 = **11**. Il GS non cambia con la build completa: l'array d'élite e gli incrementi di caratteristica non aggiungono CR quando il mostro avanza per livelli di classe (`boost-methods-35.md` §1, §4), e il talento e l'equipaggiamento non contano come CR per il conto del repo.

**Iniziativa** +7 (Des +3, Iniziativa Migliorata +4) · **Sensi** Ascoltare +18, Osservare +18 (gradi: conto sopra) · **Armatura** leggera (cuoio borchiato +1, penalità di armatura −1 su Nascondersi e Muoversi Silenziosamente, già nei conti)

**Difesa** **CA 22**, contatto 14, colto alla sprovvista 22 (Schivare prodigioso tiene la Des) · **pf 81** (4d8+8 = 26; 10d6+20 = 55; Cos +2 su tutti i DV) · TS Temp +9, Rifl +15, Vol +9 (vedi conto sotto)

**Conto della difesa.** CA: 10 + cuoio borchiato +1 (+4) + Des +3 + armatura naturale +4 + anello di protezione +1 (deviazione, +1) = 22. Contatto: 10 + Des +3 + deviazione +1 = 14. Sprovvista: 10 + armatura +4 + naturale +4 + deviazione +1 + Des +3 (Schivare prodigioso) = 22. Pf: 4 × (4,5 + 2) = 26; 10 × (3,5 + 2) = 55. Tiri salvezza (SRD totale già con le caratteristiche del mostro, più il ladro, più mantello): Tempra = 3 (base DV) + 3 (base ladro) + Cos +2 + mantello +1 = **+9**. Riflessi = 4 (base DV) + 7 (base ladro) + Des +3 + mantello +1 = **+15**. Volontà = 4 (base DV) + 3 (base ladro) + Sag +1 + mantello +1 = **+9**. Nota: il +1 da *mantello della resistenza +1* viene dall'equipaggiamento (vedi sotto). 

**Attacco** Vel 9 m · **Mischia** pugnale +1 +15/+10/+5 (1d4, 19-20/x2) con attacco furtivo **5d6**. Conto: BAB +11 (4 DV + 7 ladro) + Des +3 (Arma Accurata) + potenziamento +1 = +15. Danno: 1d4, For −1, potenziamento +1: 1d4+0 · **Attacchi speciali** attacco furtivo 5d6, veleno (Ferita); in forma naturale schiaffo +10 (1d6−1) · **Qualità speciali** Cambio di forma (SRD: umanoidi Piccoli e Medi), immune a sonno e incantesimi di charme (SRD), Individuazione dei pensieri (SRD), Senso delle trappole +3, Schivare prodigioso, Schivare prodigioso migliorato (non si può fiancheggiare, salvo ladri con 4 livelli in più), Eludere.

**Individuazione dei pensieri (Su, SRD).** Continua, sospendibile come azione gratuita; Volontà nega; livello dell'incantatore 18 (SRD). La SRD non prevede un tiro per scena. **CD: 14** (non 13: la CD SRD 13 è con Car 13; con Car 14 la CD cresce di 1). Formula INFERRED: CD = 12 + mod. Car, che dà 13 con Car 13 come nella SRD.

**Veleno (dose del mandante).** Ferita, Tempra CD 18. SRD *Veleno dei drow* (Tempra CD 13): iniziale e secondario **svenimento**, il secondo per 2d4 ore. Questa scheda tiene l'effetto SRD e alza la CD a 18: **non SRD**, dose fuori tabella. Il veleno entra solo con un colpo riuscito (Ferita).

**Equipaggiamento (valore 9.727 mo su 16.350 mo, riga PF livello 11; il residuo 6.623 mo non è speso: un sicario che scappa non porta carico).**
- Pugnale +1: 2.302 mo (Arma Accurata lo usa con la Des).
- Cuoio borchiato +1: 1.025 mo (armatura −1 di penalità).
- Mantello della resistenza +1: 1.000 mo (+1 a tutti i TS).
- Anello di protezione +1: 2.000 mo (+1 deviazione).
- Stivali degli elfi: 2.500 mo (+10 Nascondersi e Muoversi Silenziosamente).
- Pozioni di cura ferite moderate ×3: 900 mo.
- Oggetti di scena (corona di ferro, ascia muta): non magici, nessun prezzo. Sono già nella traccia.

**Tattiche**
- *Prima del colpo*: osserva e legge i pensieri (CD 14, Volontà di Artemis) dal margine della scena; cambia forma su Thorik come nella traccia.
- *Il colpo*: l'ago-pugnale sale alla spalla di Artemis, colta alla sprovvista: attacco furtivo 5d6 sul primo colpo (Des negata, CA sprovvista 21 di Artemis) + veleno. Tiro per colpire: **80%** contro CA sprovvista 21, **55%** contro CA piena 25.
- *Se resiste*: non combatte a viso aperto. Si allontana con lo zaino, passa la folla (Mobilità), scappa nella città sotto assedio.
- *Morale*: sotto i 20 pf cambia forma o prende una via di fuga; non si arrende.

**Boost log:** 2027-01-01 · metodo: classe nonassociata (Ladro 10), SRD Miglioramento dei mostri (incrementi di caratteristica a 8 e 12 DV: Des +1 a 8 DV, Cos +1 a 12 DV), array d'élite 15/14/13/12/10/8 applicato (Des 15, Car 14, Cos 13, Sag 12, Int 10, For 8; con i due incrementi: Des 16, Cos 14), talenti (1 + DV/3 = 5), equipaggiamento da PF NPC Gear livello 11 · GS 3 → 11.

**Benchmark** (PF Tabella 1-1, CR 11: CA 25, pf 145, attacco +19, CD 20): **CA 22, pf 81, attacco +15.** Divergenza voluta: è un sicario che vince un colpo solo e scappa, non un bruto da mischia. Il GS si regge sul colpo (5d6 + veleno), sulle abilità (Raggirare 23, Camuffare 23) e sulla fuga, non sui punti ferita.

**Note (divergenze dall'SRD, tutte dichiarate):**
1. Classe Ladro 10: scelta di questa scheda, non canone [INFERRED — domanda: ladro 10?; base: la traccia dice «ladro»].
2. CD del veleno 18 invece di 13: dose del mandante, non SRD.
3. Individuazione dei pensieri continua (SRD); il tiro per scena è del DM.
4. CD della Individuazione dei pensieri 14 con Car 14 [INFERRED — domanda: è la formula giusta?; base: SRD, CD 13 con Car 13 = 12 + mod. Car].
5. Armatura naturale (+4) sopravvive alla forma umanoide: la SRD toglie solo gli attacchi naturali; è una lettura, non un testo esplicito.
6. Schivare prodigioso (ladro 4) tiene la Des anche sprovvista: per questo la CA sprovvista è 22 e non 18.

**Domande aperte (INFERRED):**
- Classe: ladro 10 (questa scheda) o altra? Ladro 8 darebbe GS 9.
- Veleno: CD 18 e svenimento di 2d4 ore, confermati dal DM?
- Formula della CD di Individuazione dei pensieri con Car 14 [INFERRED — domanda: quale formula?; base: SRD CD 13 con Car 13].
- Artemis colta alla sprovvista: CA sprovvista 21 dalla carta, tiro per colpire 80%: si usa la regola o un tiro diverso?
- Equipaggiamento: il residuo di 6.623 mo non speso è una scelta. Va bene, o si aggiunge altro?
