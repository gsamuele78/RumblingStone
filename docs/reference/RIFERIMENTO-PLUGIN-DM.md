# Riferimento dei plugin di `dm.py`

> Forma: **riferimento** (Diátaxis). Descrive il contratto di `plugin.toml`
> come è oggi in codice (R-312). Il perché è in
> [ADR-0193](../../plans/adr/ADR-0193-dm-py-e-un-nucleo-piccolo-con-plugin-accesi-da-un-file.md).
> Non confonderlo con i plugin di sistema di gioco
> ([riferimento](RIFERIMENTO-PLUGIN-DI-SISTEMA.md)), che sono dati.

## Che cosa è un plugin

Una cartella del repo con un file `plugin.toml`, un modulo Python con gli hook
e, più avanti, un verificatore. Oggi esiste il contratto e il suo validatore;
il caricatore, `integrazioni.toml` e `dm.py doctor` per plugin arrivano con
R-236 e R-313. Un plugin non è ancora caricato da nessuno: `plugin-esempio/`
mostra la forma e basta.

## Il file `plugin.toml`

| Chiave | Tipo | Obbligatoria | Regola |
|---|---|---|---|
| `nome` | stringa | sì | comincia con una lettera minuscola, poi minuscole, cifre e `_`, da 2 a 32 caratteri; è la tabella `[plugin.<nome>]` di `integrazioni.toml` |
| `versione` | stringa | sì | `MAJOR.MINOR.PATCH` |
| `descrizione` | stringa | sì | almeno 8 caratteri |
| `canale` | stringa | sì | `unstable`, `testing` o `stable` (ADR-0099) |
| `modulo` | stringa | sì | un file `.py` che sta nella cartella del plugin |
| `capacita` | elenco di stringhe | no | nomi come `esempio.saluto` |
| `dipendenze_esterne` | elenco di tabelle | no | `nome` e `tipo` (`pacchetto`, `binario`, `servizio`) obbligatori; `obbligatoria` (booleano) e `nota` facoltativi |
| `comandi` | tabella di tabelle | sì | almeno un `[comandi.<nome>]` |

Ogni comando ha `riassunto`, `scrive` (booleano), `ingresso` e `uscita`.
`ingresso` è uno schema con `type = "object"`; `uscita` è uno schema con `type`
fra `object`, `array` e `string`. `scrive = true` vuol dire che il comando
scrive file: `dm.py --sola-lettura` lo rifiuta (sezione «I permessi di scrittura»). Una chiave che lo
schema non conosce è un errore.

## Come si prova, in locale

```
python3 scripts/dm.py plugin --schema                    # lo schema JSON
python3 scripts/dm.py plugin --check plugin-esempio      # valida una cartella
python3 scripts/dm.py plugin --check CARTELLA --json     # un oggetto JSON
```

Ogni difetto esce come `file:riga: messaggio` e il comando esce 1. Per partire
si copia `plugin-esempio/` e si cambiano i valori: ogni chiave ha sopra il
commento che la spiega.

## Che cosa il validatore non vede

- Non importa il modulo: non sa se `dm_registra` esiste né se funziona.
- Non guarda se `ingresso` e `uscita` sono schemi JSON validi dentro: controlla
  solo che siano oggetti con `type`.
- Non sa se un comando che dichiara `scrive = false` scrive davvero: lo
  misurano i test di contratto (R-316).
- Non controlla le dipendenze esterne: dire se un servizio risponde è il
  verificatore del plugin (R-313).
- La riga di un difetto è quella della chiave o della tabella; in una tabella
  in linea indica la riga della chiave che la contiene. Il localizzatore è
  euristico: salta le stringhe su più righe e gli elenchi aperti, e dove non
  capisce il TOML ricade sulla riga dell'antenato più vicino.
- Non segue il percorso fuori dalla cartella: rifiuta `modulo` con un
  collegamento simbolico, ma il controllo di percorso vero è del caricatore
  (R-236).

## Il validatore

`scripts/dmcore/plugin_manifest.py` applica `scripts/schemas/plugin.schema.json`
(JSON Schema 2020-12, sottoinsieme: `type`, `required`, `properties`,
`additionalProperties`, `enum`, `pattern`, `items`, `minLength`,
`minProperties`, `propertyNames`). Lo scrive il repo, e non `jsonschema`,
perché serve la riga del difetto in un file TOML; un test confronta l'esito
con `jsonschema` quando è installato.

## I permessi di scrittura (R-314)

Ogni comando dichiara se scrive. Per i sottocomandi di `dm.py` la dichiarazione
è la tabella `SCRIVE_COMANDI` in `scripts/dmcore/permessi.py`: `True` vuol dire
che almeno un modo del comando scrive file, `False` che nessun modo scrive.
Nel dubbio è `True`, perché un falso `True` costa un comando rifiutato in sola
lettura e un falso `False` costa canone scritto di nascosto. Oggi dichiarano di
non scrivere `doctor`, `plugin`, `regola`, `registro` e `sistemi`.

- **Si applica**: `python3 scripts/dm.py --sola-lettura <sottocomando>` esce 2 e
  dice perché se il sottocomando scrive o non dichiara se scrive. Il flag vale
  anche messo dopo il sottocomando e abbreviato (`--sola`).
- **Si prova**: `test_permessi_plugin.py` fotografa i file prima e dopo, lancia
  i comandi che dichiarano di non scrivere e fa fallire il test se uno tocca un
  file. Un comando di un plugin che dichiara `scrive = false` entra nella stessa
  prova quando R-316 la estenderà ai plugin.
- **Non si vede**: una scrittura fuori dal repo, un file che git ignora, un modo del comando che il test
  non lancia, e una scrittura che lascia il file uguale. Per questo la prova gira
  solo sui comandi dichiarati `False` e con gli argomenti che il test sceglie.

## Le interfacce generate dal registro (R-315)

Il server MCP, il contratto dell'API REST e la riga di comando nascono dal
registro dei comandi, e nessuno li scrive a mano.

| Interfaccia | Da dove nasce | Dove sta |
|---|---|---|
| MCP | `interfacce.catalogo_mcp(registro)`: un descrittore per voce esponibile | `mcp_server.py`, `tools/list` |
| REST | `interfacce.openapi(registro)`: una rotta `POST /v1/tool/<nome>` per voce esponibile, OpenAPI 3.1 | `docs/tools/openapi.json` |
| Riga di comando | il parser di `dm.py` (`costruisci_parser()`), letto dal registro | `dm.py <sottocomando>` |

`python3 scripts/dm.py registro --check-interfacce` esce 1 se le tre cose non
coincidono più con il registro; `--emit-openapi` riscrive `openapi.json` e va
rilanciato quando cambia il manifest o il registro (`tools_manifest.py --emit-all`
non lo rigenera), e non parte con `--sola-lettura`. Il server REST non c'è
ancora: R-237 lo scriverà leggendo `openapi.json`, e il contratto è verificato
ma non servito. Il controllo confronta il catalogo MCP col solo nucleo del
manifest; i sottocomandi li confronta col parser da cui il registro nasce.

Aggiungere un comando è aggiungere una voce al registro: compare nel catalogo
MCP e in `openapi.json` senza altro codice (prova: `test_interfacce.py -k voce_nuova`).
La voce di un tool porta `nome_mcp`, `descrizione` e `annotazioni`: MCP e REST le leggono da lì.
Le voci che arrivano dai plugin compariranno quando R-236 caricherà i plugin.
