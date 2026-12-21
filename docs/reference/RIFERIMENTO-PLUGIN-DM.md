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
scrive file: l'esecutore lo rifiuterà in sola lettura quando R-314 applicherà
la dichiarazione. Una chiave che lo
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
