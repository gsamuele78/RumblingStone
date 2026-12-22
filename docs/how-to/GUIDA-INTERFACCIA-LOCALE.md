# Guida: l'interfaccia locale del DM, senza Foundry e senza rete

> Forma: **how-to** (Diátaxis). Il perché della scelta è nell'ADR-0181 §6; l'API su cui poggia è
> descritta in `docs/reference/RIFERIMENTO-API-LOCALE.md`. Questa guida copre il primo lotto di
> R-238: l'interfaccia generica, che offre ogni tool del catalogo. Le schermate curate per le
> funzioni essenziali arrivano nel lotto seguente.

L'interfaccia locale è un sito che gira sul tuo computer. Chiede all'API l'elenco dei tool, disegna
un modulo per ciascuno dallo schema dei suoi parametri e ti mostra l'uscita. Non conosce il motore:
un tool nuovo del manifest compare da solo, con il suo modulo.

## Come si avvia

Due terminali, dalla radice del repo.

```bash
export DM_API_TOKEN=$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')
python3 scripts/dm.py api                    # l'API su 127.0.0.1:8765, sola lettura
python3 -m interfacce.locale                 # l'interfaccia su http://127.0.0.1:8766/
```

Nel secondo terminale serve lo stesso `DM_API_TOKEN`. Apri `http://127.0.0.1:8766/` nel browser.
Con `--api http://127.0.0.1:PORTA` indichi un'API su un'altra porta, con `--porta N` scegli la porta
dell'interfaccia (0 la lascia al sistema). Un indirizzo che non sia 127.0.0.1 o localhost è rifiutato.

## Come si usa

1. L'elenco dei tool ha una casella di ricerca che filtra per nome e descrizione.
2. Un tool ha un modulo. I campi seguono lo schema: testo, numero (intero o decimale), casella da
   spuntare, menu per i valori ammessi, una riga per voce dove il parametro è una lista, JSON dove è
   un oggetto. Un asterisco segna i campi obbligatori.
3. «Esegui» manda il modulo e mostra stato, durata, codice di uscita e uscita del tool. Con htmx si
   sostituisce solo il riquadro sotto il modulo; senza JavaScript il modulo parte come un form normale
   e la pagina si ricarica con l'esito.

La barra in alto dice se l'API è in sola lettura. I tool che scrivono canone partono solo se l'API è
stata avviata con `--allow-write`, e il DM tiene l'occhio sopra (ADR-0007).

## Che cosa difende

- Il token dell'API resta nel processo dell'interfaccia: il browser non lo riceve mai.
- Solo loopback. L'intestazione `Host` deve essere `127.0.0.1:PORTA` o `localhost:PORTA`, altrimenti 403
  (DNS rebinding). Un POST con un `Origin` diverso dal proprio è rifiutato: un altro sito aperto nello
  stesso browser non può far eseguire un tool.
- Ogni testo che viene dall'API, descrizioni comprese, passa da `html.escape`. La politica
  `Content-Security-Policy: default-src 'self'` vieta script e stili esterni; htmx gira con
  `allowEval` spento.
- La sola libreria portata dentro è htmx 2.0.4 (0BSD), con sha256 in `interfacce/locale/LIBRERIE.toml`.

## Che cosa non si può provare qui

La prova automatica parla con un'API vera su una porta libera e con un tool finto, ma non apre un
browser: l'aspetto delle pagine e il comportamento di htmx nel browser li guardi tu. Il tracker di
combattimento e i dadi al tavolo restano fuori dal ripiego (ADR-0181 §6): senza Foundry il tavolo usa i
booklet.

## Come si prova

```bash
python3 -m pytest -q scripts/tests/test_interfaccia_locale.py
python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k tool_finto   # un tool nuovo compare da solo
python3 -m pytest -q scripts/tests/test_interfaccia_locale.py -k senza_rete   # non esce da 127.0.0.1
```
