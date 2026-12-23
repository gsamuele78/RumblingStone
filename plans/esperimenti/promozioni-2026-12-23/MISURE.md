# Componenti in testing: chi è pronto per stable (2026-12-23)

Finestra: corse `push` di `ci.yml` su `main` dal 2026-12-09 al 2026-12-23
(14 giorni, 322 corse, 3.564 job). Nessuna promozione fatta.

Come si rifà:

```bash
bash plans/esperimenti/promozioni-2026-12-23/scarica_log.sh /tmp/promo
python3 -I plans/esperimenti/promozioni-2026-12-23/conta_rossi.py /tmp/promo
```

Lo script di scarico parte dal 2026-12-09 fisso. «Rosso» è un passo uscito con
codice diverso da zero, anche quando `continue-on-error` lo mostra verde. Per
ogni passo rosso è stata letta una corsa, non tutte.

## Limiti della misura

- Zero rossi in un passo che non può uscire rosso non prova niente
  (`shellcheck scripts/*.sh || true`).
- I rossi prima del 9/12 non sono stati letti.
- Il +5% di tempo e il «nessun test in meno» di ADR-0099 §3 non sono misurati.
- I passi di `piano.yml` e `milestone.yml` non sono in questa finestra: quelli
  del corpo delle PR girano solo sulle PR.

## Pronti per la scheda (14 giorni, almeno 10 corse, zero rossi)

| Componente | In testing dal | Corse | Che cosa manca |
|---|---|---|---|
| Rimandi per sezione (ADR-0148) | 2026-11-20 | 321 | ok di Jfs, tempo |
| Component evals (ADR-0155) | 2026-11-27 | 321 | ok di Jfs, tempo |
| Indice dei prompt media (ADR-0172) | 2026-12-06 | 321 | ok di Jfs, tempo |
| Verificatori delle regole sulle schede (ADR-0124) | 2026-12-05 | 322 | ok di Jfs, tempo |
| Pedine delle mappe contro le schede | 2026-11-11 | 322 | ok di Jfs, tempo |
| Varianti di stampa compilate e misurate | 2026-12-05 | 322 | ok di Jfs, tempo |
| `shellcheck` su tutti gli `.sh` | 2026-12-05 | 322 | ok di Jfs, tempo |
| Convertitori su Python 3.14 | 2026-12-02 | 322 | ok di Jfs; legato a Python 3.14 |
| Misura dei plugin 3.5 e PF1e (`--check`) | 2026-12-05 | 321 | ok di Jfs, tempo |

La data è quella in cui il nome del passo compare in `ci.yml` (`git log -S`).

## Non pronti

| Componente | In testing dal | Rossi nella finestra | Perché non sale |
|---|---|---|---|
| Standard del volume (ADR-0122) | 2026-11-10 | 322 su 322 | 47 misure sotto soglia: difetti veri, non corretti |
| Sovrapposizione 372-1372 (R-266) | 2026-12-16 | 159 su 159 | scarti veri fra le mappe; 7 giorni |
| Ratchet `[INFERRED]` (ADR-0088) | 2026-10-24 | 77 su 321, fino al 16/12 | debito salito senza aggiornare la baseline: vanno classificati |
| `tools_manifest --ci` | 2026-12-05 | 29 su 321, 9-10/12 | verificatori fuori registro: rilievi veri, da classificare |
| `pip-audit` | 2026-09-24 | 11 su 321 | vulnerabilità vera di Pillow; bloccante vorrebbe dire che ogni CVE nuova ferma i merge |
| Script eseguiti davvero (R-161) | 2026-12-05 | 5 su 322 | 4 il 10/12 sono un falso allarme (`azzera_partita.py --check` rifiuta di girare su `main`), 1 il 19/12 in `bats` |
| Agenti toccati senza esito (ADR-0148) | 2026-11-20 | 0 corse su `main` | gira solo sulle PR: vanno contate le corse di PR, come per le marche di ADR-0109, e qui non sono state contate |
| Python 3.14 | 2026-11-09 | 0 su 322 | non è una promozione normale: ADR-0099 §6 lega il salto a Debian 14 (nodo R-121) |
| Fregio del margine (R-287) | 2026-12-18 | 0 | 5 giorni su 14 |
| `opencv-python-headless`, `jsonschema` | 2026-12-21 | — | 2 giorni su 14: non prima del 2027-01-04 |
| `mcp` e bundle SDK (R-305) | 2026-12-21 | 0 su 69 | non prima del 2027-01-05 |
| `misura_piattaforma`, stato di scena | 2026-12-22 | 0 | 1 giorno; stato di scena è unstable |
| `scikit-learn` | 2026-11-27 | non misurato | usato da `--eval` e dall'instradamento: serve una misura sua |
| `bpy`, `torch`, `piq` | senza data | fuori dalla CI | senza corse non possono salire |
| Tipografia, collaudo e qualità delle mappe, controllo del Bestiario | 7/10 - 10/10 | 0 | nati come rapporti, senza ingresso in testing dichiarato |
| Automatismi del piano (R-120) | unstable | — | PR di promozione #711 aperta in bozza dall'8/12, mai decisa; lo stesso la #712 (R-128) |

## Scheda pronta (una per componente)

Domanda: «Porto a stable il controllo <nome>?»

- Misura: in testing dal <data> (<giorni> giorni), <corse> corse su `main` fra il
  9 e il 23/12, 0 rosse. Tempo del job non misurato.
- Che cosa cambia: il passo perde `continue-on-error`; da allora un suo rosso
  ferma i merge.
- Sì: PR che lo rende bloccante, dalla coda di merge.
- No: resta in testing, col motivo scritto.
- Consigliata: sì per Rimandi, Component evals, Indice dei prompt, Verificatori
  delle regole e Pedine, che escono con errore quando trovano un difetto. Per
  Varianti di stampa, `shellcheck` e plugin, sì dopo aver misurato il tempo.
