# Copertura dei dati delle regole contro srd.dndtools.org (9/12/2026)

Richiesta di Jfs (9/12): controllare se abbiamo già tutto, con i numeri. Misura fatta leggendo i nomi
dalle pagine di srd.dndtools.org (solo nomi, nessun testo copiato) e confrontandoli, normalizzati
(minuscole, senza segni), con i nomi nei dati di `sistemi/dnd35/dati/`. Un nome presente nei dati
non dice che le sue **cifre** ci siano o siano giuste: dice che la voce esiste. Gli script di
misura sono in `/tmp` e non nel repo: vanno riscritti da un nodo se la misura deve ripetersi.

## Numeri per categoria

| Categoria | Nel sito | Nei nostri dati | Buchi | Note |
|---|---|---|---|---|
| Classi base | 68 | 67 | 1: Ninja (Complete Adventurer) | `classi_manuali.toml`, 658 voci totali |
| Classi di prestigio 3.5 | 282 | 281 | 1: Lord of Tides (Sandstorm) | più `prestigio.toml`, 493 voci |
| Incantesimi (nomi unici, 23 pagine raggiungibili) | 1.591 | 1.415 | 176 | vedi sotto per libro |
| Talenti | non misurato | 2.193 + 363 | ? | la pagina `featsAll` è un indice di 110 categorie, non l'elenco: servono le pagine per manuale |
| Invocazioni (nomi e gradi) | 8 pagine | 0 | tutte | solo i numeri di classe (questo lotto); nessun nome (es. Eldritch Spear assente) |
| Manovre e stanze (Tome of Battle) | 2 pagine | 0 | tutte | solo le tabelle di classe, a una fonte |
| Poteri psionici (nomi, livello, punti) | 20 pagine | parziale | da misurare | i nomi stanno nelle liste dei manuali, senza costo in punti |
| Truename, patto, ombra | 6 pagine | 0 | tutte | nessuna scheda del Bestiario li usa |
| Mostri | 8 pagine + indice | `mostri/` del repo | non misurato | fuori dalle regole dei plugin |
| Oggetti magici | ~14 pagine | `oggetti.toml` (9 tabelle di prezzo) | non misurato | |

Incantesimi mancanti per pagina del sito (nome del file: mancanti su presenti): spellsAllCore 10/668,
spellsboed 32/128, spellsstorm 37/44, spellshob 22/23, spellstom 21/21, spellsrotw 9/9, spellsdrac 7/58,
spellsmh 5/67, spellsphb2 4/123, spellsph 10/75, spellshoh 8/30, spellsfrost 3/101, spellssand 2/67,
spellsdragonmagic 3/42, spellscity 2/8, spellsmoi 1/37; zero mancanti in dotu, lm, lom, rod, ros, rotd, wol.
Nove pagine di manuali (`spellsca`, `cadv`, `cc`, `cdiv`, `cmage`, `cscou`, `cwar`, `fc1`, `fc2`) rispondono 404 con il
nome che il menu dà: i loro incantesimi **non sono misurati** da questa fonte. Il libro di ogni sigla va riscontrato dal nodo.

## Che cosa tocca le schede del Bestiario (viene prima)

1. **Artemis, Warlock 13** (nei master di ARC07, fuori da `Bestiario/`): 7d6 di eldritch blast contro 6d6 della tabella
   e 7 invocazioni conosciute contro 8, su 5 righe di 4 file e un booklet generato. Scelta di Jfs (card).
2. Incantesimi 3.5 senza lista: i 176 nomi mancanti si incrociano con le schede (nodo di misura: quante schede li scrivono).
3. Nomi delle invocazioni, delle manovre e dei poteri psionici scritti nelle schede: oggi non si giudicano.
4. Talenti: misura per manuale prima di dire che manca qualcosa (G2).

## Lotti proposti (nell'ordine; il numero del nodo lo dà il coordinatore, R-179…R-185 sono già presi)

- **Lotto A** Incantesimi mancanti: i 176 nomi con scuola e livello per classe da due fonti (dndtools e PCGen), prima quelli che una scheda usa.
- **Lotto B** Invocazioni, manovre, poteri psionici per nome: livello/grado e requisito, giudicati sulle schede (dipende da R-176).
- **Lotto C** Talenti: elenco per manuale dalle pagine di dndtools e confronto con `talenti_manuali.toml`.
- **Lotto D** Ninja e Lord of Tides, più truename, patto e magia dell'ombra se una scheda li usa.
- Mostri e oggetti magici restano fuori dai plugin: non si propongono lotti senza una misura che dica che servono.

Limiti dichiarati: misura per nome, non per cifra; una sola fonte (il sito); le pagine dei manuali che dànno 404 non sono contate.
