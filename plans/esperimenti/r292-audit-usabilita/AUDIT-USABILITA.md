# Audit di completezza e usabilità dei plugin di sistema (R-292, lotto 12)

GENERATO da `plans/esperimenti/r292-audit-usabilita/audit_usabilita.py`. Non si corregge a mano: si cambia la fonte (catalogo, plugin o manifest) e si rigenera.

## Sintesi

- Capacità nel catalogo: 40. Con dati, codice o eredità in almeno un sistema: 40.
- Con almeno uno strumento del manifest o un modulo del codice che la legge: 28. Senza nessuno: 12 (`creature.png_livelli`, `regole.condizioni`, `regole.trappole`, `regole.veleni_malattie`, `regole.ambienti`, `regole.archetipi`, `regole.tratti`, `regole.domini`, `regole.epico`, `regole.mitico`, `regole.tabelle_gioco`, `regole.abilita_usi`).
- Dichiarate «non supportato» in un sistema e con dati nell'altro: 8 (`creature.png_livelli`, `creature.invocazioni`, `creature.psionici`, `regole.archetipi`, `regole.tratti`, `regole.domini`, `regole.epico`, `regole.mitico`).

## Per chi serve

| Pubblico | Capacità | Senza lettore |
|---|---|---|
| PG | 3 | 3 |
| DM | 14 | 4 |
| entrambi | 15 | 5 |
| motore | 8 | 0 |

Lettura: un dato senza lettore è completo sulla carta ma al tavolo non si raggiunge se non aprendo il file. Le 12 capacità senza lettore sono di più famiglie: nessuno strumento del manifest le chiede e nessun modulo le nomina. Mancano tre cose per usarle al tavolo: un comando di consultazione per il DM e per il giocatore, i riferimenti dalle schede e dai moduli, e la misura che ogni capacità con dati abbia un lettore.

## Quadro per capacità

| Capacità | Pubblico | 3.5 | PF1e | Strumenti che la leggono | Moduli che la nominano |
|---|---|---|---|---|---|
| `termini.vietati` | motore | eredita | eredita | `validate_modules`, `validate_standalone` | — |
| `lessico.abilita` | motore | dati | dati | `domande_developer`, `validate_prosa` | — |
| `lessico.entita` | motore | dati | dati | `coerenza_campagna` | `coerenza_campagna.py` |
| `lessico.italiano` | motore | dati | dati | `lessico_regole` | — |
| `fonti.regole` | motore | dati | dati | `lessico_regole`, `riscontro_srd`, `verifica_scheda` | `riscontro_srd.py` |
| `pe.soglie` | DM | dati | dati | `update_xp` | `update_xp.py` |
| `tesoro.per_livello` | DM | dati | dati | `suggest_loot` | `suggest_loot.py` |
| `incontri.livello` | DM | dati | dati | `suggest_encounter` | `suggest_encounter.py` |
| `creature.costruzione` | DM | dati | dati | `conformita_statblocchi`, `derive_statblocks`, `genera_attributi`, `genera_creatura`, `impronta_creature`, `suggest_encounter`, `verifica_scheda` | `conformita_statblocchi.py`, `dmcore/carico.py`, `dmcore/classe_armatura.py`, `dmcore/creature_base.py`, `dmcore/creature_pf1e.py`, `dmcore/modelli.py`, `dmcore/tabelle.py`, `genera_creatura.py`, `verifica_scheda.py` |
| `creature.statistiche_per_gs` | DM | eredita | dati | `derive_statblocks`, `genera_creatura`, `validate_bestiario` | — |
| `creature.incantesimi` | entrambi | dati | dati | `genera_creatura` | `dmcore/incantesimi.py`, `genera_creatura.py` |
| `creature.regole_di_tipo` | DM | dati | dati | `conformita_statblocchi`, `verifica_scheda` | `dmcore/lettura_creatura.py` |
| `creature.conformita` | motore | dati | dati | `conformita_statblocchi`, `verifica_scheda` | `conformita_statblocchi.py`, `dmcore/creature_pf1e.py`, `genera_creatura.py` |
| `creature.talenti` | entrambi | dati | dati | `genera_creatura`, `motore_scheda`, `verifica_scheda`, `verifica_talenti` | `dmcore/talenti.py` |
| `creature.gradi` | entrambi | dati | dati | `verifica_scheda` | `verifica_scheda.py` |
| `creature.liste_incantesimi` | entrambi | dati | dati | `genera_creatura`, `motore_scheda`, `verifica_scheda` | `genera_creatura.py`, `motore_scheda.py`, `verifica_scheda.py` |
| `statblocco.campi` | DM | eredita | eredita | `build_monster_catalog`, `conformita_statblocchi`, `extract_statblocks`, `genera_creatura`, `validate_bestiario`, `verifica_scheda` | `dmcore/statblock.py` |
| `statblocco.taglie` | DM | eredita | eredita | **nessuno** | `dmcore/statblock.py` |
| `formule.regole` | motore | eredita | eredita | `genera_creatura`, `verifica_scheda` | `dmcore/formule.py` |
| `creature.armi` | entrambi | dati | dati | `verifica_scheda` | `dmcore/danno.py`, `verifica_scheda.py` |
| `creature.incantatori` | entrambi | dati | dati | `verifica_scheda` | `dmcore/magia.py` |
| `creature.prestigio` | entrambi | dati | dati | `verifica_scheda` | `dmcore/prestigio.py` |
| `creature.base` | DM | dati | dati | `riscontro_libro`, `verifica_scheda` | `dmcore/creature_base.py`, `verifica_scheda.py` |
| `creature.png_livelli` | DM | non_supportato | dati | **nessuno** | — |
| `creature.invocazioni` | entrambi | dati | non_supportato | `verifica_scheda` | `verifica_scheda.py` |
| `creature.psionici` | entrambi | dati | non_supportato | `verifica_scheda` | `verifica_scheda.py` |
| `bonus.cumulo` | entrambi | eredita | eredita | `verifica_scheda` | `dmcore/bonus.py` |
| `stampa.etichette` | motore | eredita | eredita | `build_booklet_html`, `export_booklet_typst` | — |
| `regole.condizioni` | entrambi | dati | dati | **nessuno** | — |
| `regole.modelli` | DM | dati | dati | **nessuno** | `dmcore/modelli_35.py` |
| `regole.trappole` | DM | dati | dati | **nessuno** | — |
| `regole.veleni_malattie` | DM | dati | dati | **nessuno** | — |
| `regole.ambienti` | DM | dati | dati | **nessuno** | — |
| `regole.archetipi` | PG | non_supportato | dati | **nessuno** | — |
| `regole.tratti` | PG | non_supportato | dati | **nessuno** | — |
| `regole.domini` | PG | non_supportato | dati | **nessuno** | — |
| `regole.epico` | entrambi | dati | non_supportato | **nessuno** | — |
| `regole.mitico` | entrambi | non_supportato | dati | **nessuno** | — |
| `regole.tabelle_gioco` | entrambi | dati | dati | **nessuno** | — |
| `regole.abilita_usi` | entrambi | dati | dati | **nessuno** | — |

## Lacune di contenuto note (non misurabili con questo script)

- PNG con livelli di classe del PRD (653 voci) e circa 13 creature senza dadi vita (lotto 5): criterio aperto.
- I 22 domini dell'SRD 3.5 non hanno dati: `regole.domini` è solo PF1e.
- Regole in prosa di combattimento e di magia (manovre, azioni speciali, durata, portata e bersagli degli incantesimi): le tabelle ci sono (lotto 9), le regole scritte no.
- Il 3.5 oltre l'SRD si misura per manuale (62, 30 con dati) e non per nome: nessun indice completo è raggiungibile dal container.
- PF1e: abilità e CD dei soli libri base per `regole.abilita_usi`; archetipi, tratti e domini sì di tutti i libri.
- Epico 3.5: mancano classi di prestigio, mostri e oggetti epici; PF1e: manca il livello epico, mancano le creature mitiche.
- Varianti di classe del 3.5 (Unearthed Arcana) senza una capacità propria.
