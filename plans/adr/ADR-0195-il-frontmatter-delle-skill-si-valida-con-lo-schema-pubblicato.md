# ADR-0195 · Il frontmatter delle skill si valida con lo schema pubblicato

**Stato**: proposta (2026-12-22), in attesa della lettura di Jfs
**Data**: 2026-12-22
**Decisione-fonte**: richiesta di Jfs di usare lo standard della community al posto di regole nostre scritte a mano.
**Rapporti**: applica [ADR-0192](ADR-0192-dove-esiste-uno-standard-maturo-si-adotta-e-il-nostro-resta-solo-se-la-misura-lo-boccia.md); tocca il canale di `jsonschema` ([ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md)). Nodo: R-307.

## Contesto

Il controllo a mano del frontmatter in `scripts/validate_skills.py` accettava 15 sonde non valide per la specifica Agent Skills. Nel primo giro del secondo lotto i vincoli erano stati scritti a mano nel nostro script; Jfs ha chiesto di usare lo standard della community.

## La misura

31 sonde del frontmatter; le 3 su cui la specifica non dice niente non contano. Versioni e comando in [`LEGGIMI.md`](../esperimenti/standard-vs-custom-2026-12-21/LEGGIMI.md).

| Controllo | Non validi accettati | Validi rifiutati |
|---|---|---|
| il nostro, prima | 15 | 0 |
| regole scritte a mano | 0 | 0 |
| `skills-ref` 0.1.1 | 5 | 1 |
| `skill-validator` v1.8.0, sola categoria Frontmatter | 3 | 0 |
| schema della PR #169, con la sola lettura YAML | 1 | 0 |
| `skills-ref` e schema | 0 | 1 |
| `skill-validator` e schema | 0 | 0 |
| schema e controllo `name` = cartella (la scelta) | 0 | 0 |

Sulle 18 skill `skill-validator` dà 46 errori, tutti di categoria Structure (link che escono dalla cartella della skill, che da noi è una convenzione), e nessuno di Frontmatter.

## La decisione

Il frontmatter si valida con lo schema pubblicato, applicato da `jsonschema`, che il repo usa già: nessuna dipendenza nuova. Lo schema sta in `scripts/schemas/skill_frontmatter.schema.json`, copiato byte per byte e non modificato a mano.

Il binario Go di `skill-validator` è scartato: [ADR-0116](ADR-0116-typst-si-installa-da-pypi.md) ha tolto il gestore dei binari scaricati, e qui sarebbe servito a coprire un controllo di una riga.

Restano nostri, perché lo schema non li copre:

- il frontmatter c'è e si legge;
- `name` uguale alla cartella;
- la chiave ripetuta, errore: la specifica tace, YAML la vieta e PyYAML non la segnala. `yamllint` la troverebbe, ma è GPL-3.0 e sarebbe una dipendenza in più;
- la descrizione di soli spazi, che `minLength` lascia passare.

Un campo che la specifica non elenca è un avviso: scelta del coordinatore, non di Jfs.

Una revisione separata, con casi fuori dalle sonde, ne ha trovati due che
sbagliavano l'esito, ora corretti con un test ciascuno: i delimitatori `---`
erano cercati anche dentro i valori (difetto precedente a questo lotto), e le
chiavi non testuali in `metadata` passavano (lo schema controlla solo i valori,
quindi il controllo delle chiavi è nostro).

## Le conseguenze

- Rispetto al primo giro di regole a mano, un nome con lettere accentate e un numero, un vero/falso o una data in `metadata` ora sono errori.

Quello che si paga:

- Lo schema viene da una PR [aperta e non unita](https://github.com/agentskills/agentskills/pull/169) (sha256 `8f3d7da6389111dd35c161f285f237be0477a9b77479e86c1424f4421bbe28d0`). Se cambia, si ricopia a mano e si aggiorna l'impronta nel test.
- `jsonschema` è in testing dal 2026-12-21 (ADR-0099) e ora regge un gate bloccante in più, `validate_skills.py`, oltre a `tools_manifest.py --check`. **Da confermare dal coordinatore.**

## La copia dello schema

`scripts/schemas/skill_frontmatter.fonte.json` fissa la fonte: PR #169 di
`agentskills/agentskills`, commit `ab149fa9` del 2026-03-18, licenza Apache-2.0,
copiata il 2026-12-22. La CI non scarica niente. `python3 scripts/validate_skills.py
--controlla-fonte` confronta la copia con la PR, con un eventuale schema su `main`
e con il testo della specifica, e avvisa se qualcosa è cambiato; va lanciato a
mano o nel giro del lunedì. **Limite:** finché nessuno lo lancia, un cambio a
monte non si vede, e lo schema di una PR non unita può non diventare mai quello
ufficiale.

## Il canale di jsonschema

ADR-0099 chiede 14 giorni e 10 run della CI su `main` per salire a stable.
`jsonschema` è entrato in testing il 2026-12-21 (#1020): il criterio dei giorni
non è soddisfatto prima del 2027-01-04, quindi **non si promuove ora**. Un altro
cancello bloccante ne dipende già, `tools_manifest.py --check`. Questa PR ne
aggiunge un secondo, contro la regola «testing non blocca»: lo decide chi ordina
il merge.

