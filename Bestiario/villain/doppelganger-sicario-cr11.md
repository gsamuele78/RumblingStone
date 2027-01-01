# Il sicario doppelganger (senza nome nel canone)
**Faction**: drow-sonjak (ingaggio, non membro) | **Role**: sicario, colpo su un PG solo | **Environment**: urbano (Dauth, Cannath Vale) | **CR**: 11 | **Source**: Monster Manual 3.5 SRD, doppelganger (`dnd-35-srd`, d20srd.org/srd/monsters/doppelganger.htm) + Ladro 10 (SRD, classi) · Avanzamento per classi: DMG 3.5 (Miglioramento dei mostri), non SRD nei dettagli, verificato su `skills/npc-villain-boosting/references/boost-methods-35.md` | **Status**: proposed

> ⚠️ **Il nome e la storia non ci sono.** Il sicario non ha un nome nel canone: la traccia lo chiama «il doppelganger» e «il ladro». Classi, equipaggiamento, veleno e tattiche sono scelte di questa scheda e sono **INFERRED** dove lo dicono (domande in fondo). Nessun fatto di canone nuovo: non c'è un passato, non c'è un datore di lavoro che non sia già in `campaign/state.md`.

```statblocco
gs: 11
tipo: Medium monstrous humanoid (shapechanger), Rogue 10 (ladro, classe nonassociata) [INFERRED: la classe è una scelta di questa scheda]
taglia: Media
spazio: 1,5 m
portata: 1,5 m
ca: 19
ca-dettaglio: contatto 11, colto alla sprovvista 19 (armatura naturale +4, cuoio borchiato +1 +4, Des +1; Schivata prodigiosa tiene la Des)
pf: 67
pf-dado: 4d8+4 (22, SRD) + 10d6+10 (45, media) = 67
ts: Temp +7, Rifl +12, Vol +9
attributi: For 12 Des 13 Cos 12 Int 13 Sag 14 Car 13
velocita: 9 m
iniziativa: +1
attacchi:
  - Mischia pugnale +1 +13/+8/+3 (1d4+2, 19-20/x2) + attacco furtivo 5d6 (forma umanoide)
  - Mischia schiaffo +12 (1d6+1), solo in forma naturale (SRD)
  - Veleno: Ferita, Tempra CD 18 (dose del mandante, non SRD: vedi Note)
voci:
  - Talenti: Schivare, Grande Tempra (SRD); Maestria delle abilità (Raggirare, Camuffare, Muoversi Silenziosamente) come capacità di Ladro 10 [INFERRED: scelta di classe]
  - Abilità: Raggirare 22* (+26 quando legge la mente), Camuffare 22 (+2 recitando, +10 con il cambio di forma, +4 se legge la mente), Diplomazia +3, Intimidire +3, Ascoltare +6, Percepire Intenzioni +6, Osservare +6 (valori SRD; i ranghi aggiuntivi dei livelli di ladro sono allocati solo per Raggirare e Camuffare, le altre INFERRED)
```

> **Il conto.** Il doppelganger SRD è CR 3, 4 DV, Liv. adj. +4 (SRD). Il ladro è una classe **nonassociata** per un mostro umanoide mostruoso: CR +1 ogni due livelli finché i livelli di classe non pareggiano i DV (4), poi +1 per livello. Ladro 10: 3 + 2 (ladro 1-4) + 6 (ladro 5-10) = **CR 11**. Fonte del metodo: `npc-villain-boosting/references/boost-methods-35.md`, §3.

**Iniziativa** +1 · **Sensi** Ascoltare +6, Osservare +6 (SRD) · **Armatura** leggera (Ladro 10 non usa scudi).

**Difesa** **CA 19**, contatto 11, colto alla sprovvista 19 · **pf 67** (4d8+4 + 10d6+10, medie, non tirate) · TS Temp +7, Rifl +12, Vol +9 (Temp +4 SRD +3 ladro; Rifl +5 SRD +7 ladro; Vol +6 SRD +3 ladro; le caratteristiche sono già dentro il totale SRD)

**Attacco** Vel 9 m · **Mischia** pugnale +1 +13/+8/+3 (1d4+2, 19-20/x2) con attacco furtivo **5d6** (conto: BAB +11 = +4 DV +7 ladro; For +1; potenziamento +1). Presa +12 (BAB +11, For +1) · **Attacchi speciali** attacco furtivo 5d6, veleno (Ferita); in forma naturale schiaffo +12 (1d6+1) · **Qualità speciali** Cambio di forma (SRD; umanoidi Piccoli e Medi), immune a sonno e incantesimi di charme (SRD), Individuazione dei pensieri (SRD), Senso delle trappole +3, Schivata prodigiosa, Schivata prodigiosa migliorata (non si può fiancheggiare, salvo ladri con 4 livelli in più).

**Individuazione dei pensieri (Su, SRD).** Continua, sospendibile come azione gratuita; Volontà CD 13 nega; livello dell'incantatore 18 (SRD). **La SRD non prevede un tiro per scena**: il tiro per scena della traccia è una scelta del DM, e la traccia lo dichiara.

**Veleno (dose del mandante).** Ferita, Tempra CD 18. SRD *Veleno dei drow* (Tempra CD 13): iniziale e secondario **svenimento**, il secondo per 2d4 ore. Questa scheda tiene l'effetto SRD e alza la CD a 18: **non SRD**, dose fuori tabella. Il veleno entra solo con un colpo riuscito (Ferita).

**Tattiche**
- *Prima del colpo*: osserva e legge i pensieri dal margine della scena; cambia forma su Thorik come nella traccia (*Individuazione dei pensieri*, Volontà CD 13, ripetuto per scena).
- *Il colpo*: l'ago-pugnale sale alla spalla di Artemis, colta alla sprovvista: attacco furtivo 5d6 sul primo colpo (Des negata, CA sprovvista 21 di Artemis) + veleno. Tiro per colpire vs CA 21: **65%**; vs CA 25: 45%.
- *Se resiste*: non combatte a viso aperto. Si allontana con lo zaino e scappa nella folla; la traccia dice come.
- *Morale*: sotto i 20 pf cambia forma o prende una via di fuga; non si arrende.

**Boost log:** 2027-01-01 · metodo: classe nonassociata (Ladro 10), SRD Miglioramento dei mostri · GS 3 → 11.

**Benchmark** (PF Tabella 1-1, CR 11: CA 25, pf 145, attacco +19, CD 20): **CA 19, pf 67, attacco +13.** Divergenza voluta: è un sicario che vince un colpo solo e scappa, non un bruto da mischia. Il GS si regge sul colpo (5d6 + veleno) e sulle abilità (Raggirare 22, Camuffare 22), non sui punti ferita.

**Note (divergenze dall'SRD, tutte dichiarate):**
1. Classe Ladro 10: scelta di questa scheda, non canone (INFERRED).
2. CD del veleno 18 invece di 13: dose del mandante, non SRD.
3. Individuazione dei pensieri continua (SRD); il tiro per scena è del DM.
4. Armatura naturale (+4) sopravvive alla forma umanoide: la SRD toglie solo gli attacchi naturali; è una lettura, non un testo esplicito.

**Domande aperte (INFERRED):**
- Classe: ladro 10 (questa scheda) o altra? Base: la traccia dice «ladro», e il colpo viene dal ladro; un assassino di prestigio (DMG, non SRD) darebbe un'altra forma.
- Il veleno e la sua dose: CD 18 e svenimento di 2d4 ore, confermati dal DM?
- Artemis colta alla sprovvista: CA sprovvista 21 dalla carta, il tiro per colpire 65%: si usa la regola o un tiro diverso?
- Alternativa se serve un GS più basso: Ladro 8 → GS 9 (3 + 2 + 4); stesso schema, attacco furtivo 4d6.
