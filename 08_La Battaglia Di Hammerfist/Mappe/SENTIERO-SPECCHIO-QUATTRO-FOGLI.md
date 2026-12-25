# SALITA: I QUATTRO FOGLI (VERSIONE SPECCHIATA)

> **Stato**: bozza approvata dal DM, versione specchiata: parete a est, vuoto a ovest.
> Scala 1,5 m a quadretto, griglia 20 × 25. Ogni foglio è generato dal suo contratto JSON in
> `sentiero-specchio/` (`compile_map_json.py`). Le curve sono a scaletta: il renderer
> non disegna curve: le pendenze sono a gradini di quadretto.

---

## SALITA FOGLIO 1 DI 4 (specchiata)

# SALITA FOGLIO 1 DI 4: parete a est, vuoto a ovest

**Dimensioni**: 30 m × 37,5 m (20 colonne × 25 righe, scala 1,5 m/quadretto)  
**Origine**: generata da `scripts/compile_map_json.py` (contratto JSON → griglia; non modificare la griglia a mano, rigenerala dal JSON)  
**SVG**: rigenerare con `python3 scripts/render_map_svg.py <questo-file>.md`  
**VTT**: esportare con `python3 scripts/export_uvtt.py <questo-file>.md`

## Griglia

```
SALITA FOGLIO 1 DI 4: parete a est, vuoto a ovest
COLONNE:  A B C D E F G H I J K L M N O P Q R S T
01 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
02 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
03 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
04 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
05 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
06 🌫 🌫 🌫 🌫 🌫 🔼 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
07 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
08 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
09 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⬇ ⬇ ⬇ ⬇ ⬇ ⛰ ⛰ ⛰ ⛰ ⛰
10 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⬇ ⬇ ⬇ ⬇ ⬇ ⛰ ⛰ ⛰ ⛰ ⛰
11 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
12 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰
13 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰
14 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
15 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
16 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🕳 🕳 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
17 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
18 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
19 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
20 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟤 🟤 🟤 🟤 🪨 🪨 🟤 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
21 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟤 🟤 🟤 🟤 🪨 🪨 🟤 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
22 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
23 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
24 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
25 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰

@north N
```

### 🌍 AMBIENTE (cosa impone il terreno — regole, non prosa)

| Elemento | Dove (coord.) | Effetto meccanico 3.5 |
|---|---|---|
| Luce | … | [luce/oscurità, scurovisione a X m] |
| Terreno | … | [difficile ×2, copertura +4 CA, occultamento 20%…] |

### ⚔️ TATTICHE (come si comportano i nemici — round per round)

- **Disposizione iniziale**: [chi è dove e perché — vedi tabella Forze]
- **Round 1-2**: [reazione al contatto]
- **Round 3+**: [piano B, focus-fire, uso del terreno]
- **Morale**: [soglia di ripiegamento/resa]

### 🔄 EVOLUZIONE (come cambia la mappa — stati, non copione)

| Stato | Trigger | Cosa cambia sulla griglia | Effetto meccanico |
|---|---|---|---|
| A (iniziale) | — | com'è disegnata | — |
| B | [trigger] | Foglio 1 di 4 della salita, versione specchiata: parete a est, vuoto a ovest. Celle ricavate dalla geometria del generatore (cengia 2 quadretti = 3 m, cengia = sentiero 🟫). Simboli: 🟫 cengia, ⛰ parete, 🌫 vuoto, 🕳 nicchia, ⬇ fenditura, 🟤 spiazzo, 🪨 masso, 🔼 appiglio sul ciglio, 🌉 ponte. | [effetto] |

> Gli stati sono **esiti aperti** (D13): il trigger è dei dadi e delle scelte dei PG, mai del copione.

---

## SALITA FOGLIO 2 DI 4 (specchiata)

# SALITA FOGLIO 2 DI 4: parete a est, vuoto a ovest

**Dimensioni**: 30 m × 37,5 m (20 colonne × 25 righe, scala 1,5 m/quadretto)  
**Origine**: generata da `scripts/compile_map_json.py` (contratto JSON → griglia; non modificare la griglia a mano, rigenerala dal JSON)  
**SVG**: rigenerare con `python3 scripts/render_map_svg.py <questo-file>.md`  
**VTT**: esportare con `python3 scripts/export_uvtt.py <questo-file>.md`

## Griglia

```
SALITA FOGLIO 2 DI 4: parete a est, vuoto a ovest
COLONNE:  A B C D E F G H I J K L M N O P Q R S T
01 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
02 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
03 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
04 🌫 🌫 🌫 🌫 🌫 🔼 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
05 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
06 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟤 🟤 🟤 🟤 🪨 🪨 🟤 ⛰ ⛰ ⛰
07 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟤 🟤 🟤 🟤 🪨 🪨 🟤 ⛰ ⛰ ⛰
08 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
09 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰
10 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰
11 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
12 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⬇ ⬇ ⬇ ⬇ ⬇ ⬇ ⛰ ⛰ ⛰ ⛰
13 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⬇ ⬇ ⬇ ⬇ ⬇ ⬇ ⛰ ⛰ ⛰ ⛰
14 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🪨 🪨 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
15 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🪨 🪨 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
16 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🪨 🪨 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
17 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🪨 🪨 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
18 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🕳 🕳 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
19 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🕳 🕳 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
20 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
21 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
22 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰
23 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
24 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
25 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰

@north N
```

### 🌍 AMBIENTE (cosa impone il terreno — regole, non prosa)

| Elemento | Dove (coord.) | Effetto meccanico 3.5 |
|---|---|---|
| Luce | … | [luce/oscurità, scurovisione a X m] |
| Terreno | … | [difficile ×2, copertura +4 CA, occultamento 20%…] |

### ⚔️ TATTICHE (come si comportano i nemici — round per round)

- **Disposizione iniziale**: [chi è dove e perché — vedi tabella Forze]
- **Round 1-2**: [reazione al contatto]
- **Round 3+**: [piano B, focus-fire, uso del terreno]
- **Morale**: [soglia di ripiegamento/resa]

### 🔄 EVOLUZIONE (come cambia la mappa — stati, non copione)

| Stato | Trigger | Cosa cambia sulla griglia | Effetto meccanico |
|---|---|---|---|
| A (iniziale) | — | com'è disegnata | — |
| B | [trigger] | Foglio 2 di 4 della salita, versione specchiata: parete a est, vuoto a ovest. Celle ricavate dalla geometria del generatore (cengia 2 quadretti = 3 m, cengia = sentiero 🟫). Simboli: 🟫 cengia, ⛰ parete, 🌫 vuoto, 🕳 nicchia, ⬇ fenditura, 🟤 spiazzo, 🪨 masso, 🔼 appiglio sul ciglio, 🌉 ponte. | [effetto] |

> Gli stati sono **esiti aperti** (D13): il trigger è dei dadi e delle scelte dei PG, mai del copione.

---

## SALITA FOGLIO 3 DI 4 (specchiata)

# SALITA FOGLIO 3 DI 4: parete a est, vuoto a ovest

**Dimensioni**: 30 m × 37,5 m (20 colonne × 25 righe, scala 1,5 m/quadretto)  
**Origine**: generata da `scripts/compile_map_json.py` (contratto JSON → griglia; non modificare la griglia a mano, rigenerala dal JSON)  
**SVG**: rigenerare con `python3 scripts/render_map_svg.py <questo-file>.md`  
**VTT**: esportare con `python3 scripts/export_uvtt.py <questo-file>.md`

## Griglia

```
SALITA FOGLIO 3 DI 4: parete a est, vuoto a ovest
COLONNE:  A B C D E F G H I J K L M N O P Q R S T
01 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
02 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
03 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟤 🟤 🟤 🟤 🪨 🪨 🟤 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
04 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟤 🟤 🟤 🟤 🪨 🪨 🟤 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
05 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
06 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
07 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
08 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 ⬇ ⬇ ⬇ ⬇ ⬇ ⬇ ⛰ ⛰ ⛰ ⛰ ⛰
09 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
10 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
11 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
12 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌉 🌉 🌫 🌫 🌫 🌫 🌫 🌫 🌫
13 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌉 🌉 🌫 🌫 🌫 🌫 🌫 🌫 🌫
14 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌉 🌉 🌫 🌫 🌫 🌫 🌫 🌫 🌫
15 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌉 🌉 🌫 🌫 🌫 🌫 🌫 🌫 🌫
16 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
17 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
18 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🕳 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
19 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🕳 🕳 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
20 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ 🕳 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
21 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
22 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
23 🌫 🌫 🌫 🌫 🌫 🌫 🔼 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
24 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
25 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰

@north N
```

### 🌍 AMBIENTE (cosa impone il terreno — regole, non prosa)

| Elemento | Dove (coord.) | Effetto meccanico 3.5 |
|---|---|---|
| Luce | … | [luce/oscurità, scurovisione a X m] |
| Terreno | … | [difficile ×2, copertura +4 CA, occultamento 20%…] |

### ⚔️ TATTICHE (come si comportano i nemici — round per round)

- **Disposizione iniziale**: [chi è dove e perché — vedi tabella Forze]
- **Round 1-2**: [reazione al contatto]
- **Round 3+**: [piano B, focus-fire, uso del terreno]
- **Morale**: [soglia di ripiegamento/resa]

### 🔄 EVOLUZIONE (come cambia la mappa — stati, non copione)

| Stato | Trigger | Cosa cambia sulla griglia | Effetto meccanico |
|---|---|---|---|
| A (iniziale) | — | com'è disegnata | — |
| B | [trigger] | Foglio 3 di 4 della salita, versione specchiata: parete a est, vuoto a ovest. Celle ricavate dalla geometria del generatore (cengia 2 quadretti = 3 m, cengia = sentiero 🟫). Simboli: 🟫 cengia, ⛰ parete, 🌫 vuoto, 🕳 nicchia, ⬇ fenditura, 🟤 spiazzo, 🪨 masso, 🔼 appiglio sul ciglio, 🌉 ponte. | [effetto] |

> Gli stati sono **esiti aperti** (D13): il trigger è dei dadi e delle scelte dei PG, mai del copione.

---

## SALITA FOGLIO 4 DI 4 (specchiata)

# SALITA FOGLIO 4 DI 4: parete a est, vuoto a ovest

**Dimensioni**: 30 m × 37,5 m (20 colonne × 25 righe, scala 1,5 m/quadretto)  
**Origine**: generata da `scripts/compile_map_json.py` (contratto JSON → griglia; non modificare la griglia a mano, rigenerala dal JSON)  
**SVG**: rigenerare con `python3 scripts/render_map_svg.py <questo-file>.md`  
**VTT**: esportare con `python3 scripts/export_uvtt.py <questo-file>.md`

## Griglia

```
SALITA FOGLIO 4 DI 4: parete a est, vuoto a ovest
COLONNE:  A B C D E F G H I J K L M N O P Q R S T
01 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
02 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
03 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
04 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ 🟤 🟤 🟤 🟤 🪨 🪨 🟤
05 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟤 🟤 🟤 🟤 🪨 🪨 🟤
06 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰
07 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰
08 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰
09 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
10 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⬇ ⬇ ⬇ ⬇ ⬇ ⬇ ⛰ ⛰ ⛰ ⛰
11 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⬇ ⬇ ⬇ ⬇ ⬇ ⬇ ⛰ ⛰ ⛰ ⛰
12 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
13 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
14 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
15 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
16 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
17 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🕳 🕳 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
18 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
19 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
20 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰
21 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰
22 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰
23 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🔼 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
24 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
25 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰

@north N
```

### 🌍 AMBIENTE (cosa impone il terreno — regole, non prosa)

| Elemento | Dove (coord.) | Effetto meccanico 3.5 |
|---|---|---|
| Luce | … | [luce/oscurità, scurovisione a X m] |
| Terreno | … | [difficile ×2, copertura +4 CA, occultamento 20%…] |

### ⚔️ TATTICHE (come si comportano i nemici — round per round)

- **Disposizione iniziale**: [chi è dove e perché — vedi tabella Forze]
- **Round 1-2**: [reazione al contatto]
- **Round 3+**: [piano B, focus-fire, uso del terreno]
- **Morale**: [soglia di ripiegamento/resa]

### 🔄 EVOLUZIONE (come cambia la mappa — stati, non copione)

| Stato | Trigger | Cosa cambia sulla griglia | Effetto meccanico |
|---|---|---|---|
| A (iniziale) | — | com'è disegnata | — |
| B | [trigger] | Foglio 4 di 4 della salita, versione specchiata: parete a est, vuoto a ovest. Celle ricavate dalla geometria del generatore (cengia 2 quadretti = 3 m, cengia = sentiero 🟫). Simboli: 🟫 cengia, ⛰ parete, 🌫 vuoto, 🕳 nicchia, ⬇ fenditura, 🟤 spiazzo, 🪨 masso, 🔼 appiglio sul ciglio, 🌉 ponte. | [effetto] |

> Gli stati sono **esiti aperti** (D13): il trigger è dei dadi e delle scelte dei PG, mai del copione.
