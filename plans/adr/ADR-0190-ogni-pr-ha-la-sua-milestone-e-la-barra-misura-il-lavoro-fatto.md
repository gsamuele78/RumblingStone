# ADR-0190 — Ogni PR ha la sua milestone, e la barra di GitHub misura il lavoro fatto

**Stato**: accettata (2026-12-20, richiesta di Jfs nel thread «Mettere la milestone su tutte le PR»)
**Data**: 2026-12-20
**Decisione-fonte**: Jfs, 20/12 13:45 («Voglio le milestone anche alle PR unite, tutte, anche quelle aperte, così si ha davvero la misura dello sviluppo del progetto») e 13:47 («anche quelle future ovviamente, e poi la percentuale di completamento che doveva essere già entrata»). Regola proposta dal thread dell'audit settimanale.
**Rapporti**: supera il punto 5 di [ADR-0177](ADR-0177-ogni-nodo-del-piano-dichiara-la-sua-milestone.md) («le PR non si assegnano alle milestone») solo per le PR; il resto di ADR-0177 resta (il nodo dichiara `Milestone:`, la prontezza si calcola dal piano). Nodo R-184 di [ADR-0161](ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md); applica [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md) (script e workflow in `testing`).

## Contesto

Misura del 20/12 alle 13:50 UTC, prima del lavoro: 914 PR unite, 724 senza milestone (295 con un nodo nel corpo, 429 precedenti al piano, il resto senza nodo); 23 PR aperte, 10 senza milestone. ADR-0177 aveva scartato l'assegnazione manuale perché la barra di GitHub dava 100% su milestone non pronte e perché a mano si era fermata il 25/11. Entrambe le ragioni restano vere, e nessuna dice che la milestone sulla PR sia inutile: dice che non può essere l'unico indicatore, e che non si fa a mano.

Lo standard della comunità, dalle fonti già lette per ADR-0177 il 9/12 (non riaperte oggi: `docs.github.com` non è raggiungibile da questo ambiente): GitHub raggruppa issue e PR in una milestone e ne mostra aperte e chiuse ([About milestones](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/about-milestones)); Kubernetes assegna ogni lavoro alla milestone del rilascio in cui entra. La barra dice quanto lavoro è stato fatto, non se il rilascio è pronto: è la distinzione che ADR-0177 ha già scritto, e qui la si tiene.

## Decisione

1. **Una PR unita va nella milestone della versione in cui è entrata.** Unita prima del 23/10/2026 (tag `v1.0.0`): `v1.0.0`, una milestone nuova **già chiusa**, perché non cresce più. Unita dal 23/10 al 5/12 compreso (tag `v1.1.0`): `v1.1.0`.
2. **Una PR unita dopo il 5/12, o ancora aperta, prende la milestone del suo nodo**, cioè il campo `Milestone:` del nodo nel piano. Il nodo si legge da `Nodo: R-nnn` nel corpo, e in mancanza dal prefisso `R-nnn:` del titolo. Una PR senza nodo, con un nodo `continuo` o `da-collocare`, con un nodo che il piano non ha o con nodi su versioni diverse **non prende niente** e finisce in un elenco per Jfs. La milestone non si inventa.
3. **Una PR che ha già una milestone non si tocca**, né dallo script né dal workflow.
4. **Un workflow mette la milestone da solo** (`.github/workflows/milestone-pr.yml`): all'apertura, alla modifica del corpo e all'unione. Gira su `pull_request_target` con codice di main e legge titolo e corpo con `gh api`, mai interpolati nella shell. Le PR nuove sono coperte da qui.
5. **Due misure, due strumenti.** La barra di GitHub misura il lavoro fatto. La prontezza al rilascio resta `python3 scripts/piano_ripresa.py --milestone --stati FILE` (nodi fatti, criteri veri). Per non lasciare la seconda lontana dalla prima, `scripts/milestone_pr.py --descrizioni` scrive in fondo alla descrizione di ogni milestone un blocco con i nodi fatti su nodi della milestone, in percentuale, e i criteri veri; lo fa `milestone.yml` a ogni push su main e ogni lunedì.

## Conseguenze

- **Eseguito il 20/12**: prova a secco in `/mnt/project-files/milestone-pr-2026-12-20/prova-a-secco.tsv` (numero, stato, milestone, regola) e `elenco-per-jfs.tsv`; poi scritture con PATCH a lotti. Le 141 PR dell'elenco sono 10 aperte (6 con un nodo non ancora nel piano, 3 `continuo`, 1 senza nodo) e 131 unite dopo il 5/12 (45 senza nodo, 85 su nodi `continuo`, 1 su altro): per quelle serve una scelta di Jfs, non una regola.
- **Non misura la prontezza.** v1.2.0 ha tutti i nodi fatti e non è pronta, e la barra delle PR può segnare 100% lo stesso. Chi guarda il rilascio guarda `--milestone`, e la descrizione lo ripete.
- **`continuo` resta fuori.** Il lavoro che non blocca un rilascio (automatismi, contesto, campagna) non ha barra: per Jfs sono 85 PR unite dopo il 5/12 (e 3 aperte), ed è la parte della misura che questa regola non copre.
- **Il tetto è la qualità dei corpi delle PR.** Una PR senza `Nodo:` non si colloca. La regola sul corpo c'era già (hook e CI del piano), e qui si limita a leggerla.
- **Una milestone rilasciata non riceve PR nuove da questo workflow**, ma `v1.0.0` e `v1.1.0` sì per le PR storiche: l'eccezione è dichiarata e riguarda solo la data di unione.
- **Costo**: un job a PR, una scrittura per PR; gli errori di scrittura non fermano la CI (il workflow non è un controllo bloccante).

**Da rivedere se**: dopo un mese le PR senza milestone sono più del 10% delle unite (allora si chiede il nodo come controllo bloccante), o Jfs vuole una milestone per il lavoro `continuo`.
