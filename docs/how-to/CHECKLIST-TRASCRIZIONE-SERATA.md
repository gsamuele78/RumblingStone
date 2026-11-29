# Checklist: la trascrizione al tavolo

> Forma: **guida pratica** ([Diátaxis](../../plans/adr/ADR-0123-la-documentazione-segue-diataxis.md)).

> **A chi serve.** Al DM, aperta sul portatile durante la serata di prova
> ([ADR-0135](../../plans/adr/ADR-0135-la-trascrizione-della-serata-e-una-bozza-locale.md)).
> I perché sono nella [guida](GUIDA-TRASCRIZIONE-SERATA.md).

## Il giorno prima (una volta, circa mezz'ora)

- [ ] whisper.cpp installato nella distrobox `whisper`, con `pipewire-utils` e
      `python3-pyyaml` (guida §2). Il modello pesa circa 870 MB.
- [ ] Il ramo con lo script, in una copia a parte che non tocca quella di gioco:

  ```bash
  cd ~/RumblingStone && git fetch origin
  git worktree add ~/rs-trascrizione origin/claude/project-thread-kcq3f8
  ```

- [ ] La prova di un minuto, parlando dalla sedia più lontana dal microfono:

  ```bash
  distrobox enter whisper
  cd ~/rs-trascrizione
  python3 scripts/transcribe_session.py serata --consenso --prova 60
  ```

- [ ] Leggi `~/RumblingStone-serate/DATA/prova/trascrizione.txt`: si capisce?
- [ ] Se usi `--sorgente N`, la prova è l'unico controllo: `pw-record` vuole il
      serial o il nome del microfono, e non è verificato che il numero di
      `wpctl status` vada bene. Se il file non cresce, prova col serial o col
      `node.name` di `wpctl inspect N`; senza `--sorgente` usa il microfono
      predefinito.
- [ ] Nelle righe di whisper compare la RTX 4050 e non solo la CPU.
- [ ] Segna quanto ci ha messo (ultima riga: «× il tempo reale»). Se è sotto 2,
      quattro ore di serata chiedono più di due ore di calcolo: lascialo
      lavorare di notte.

Il comando è girato solo con `pw-record`, ffmpeg e whisper finti, mai su
microfono vero, sulla scheda o su questo PC: la prova serve a questo.

Se la prova fallisce, la serata si gioca senza: il telefono al centro del
tavolo registra lo stesso, e si trascrive dopo con `trascrivi FILE`.

## Al tavolo

1. **Chiedi il consenso a tutti, a voce.** Un no basta: non si registra.
2. Portatile in carica, sospensione automatica spenta, coperchio aperto.
   Microfono al centro del tavolo. Telefono in registrazione come riserva.
3. Avvia:

   ```bash
   distrobox enter whisper
   cd ~/rs-trascrizione
   python3 scripts/transcribe_session.py serata --consenso
   ```

4. Se compare «Poco spazio libero» (meno di 3 GB), libera spazio prima di
   cominciare: la registrazione parte comunque.
5. Dopo cinque secondi guarda la riga dei MB. Se dice **IL FILE NON CRESCE**:
   Ctrl-C, `wpctl status`, rilancia con `--sorgente` e il nome o il serial
   che hai trovato nella prova (mai 0).
6. Durante la serata non toccare quel terminale e non chiuderlo. Una pausa non
   richiede niente. Guarda la riga ogni tanto: se compare
   **DISCO QUASI PIENO**, libera spazio subito (non c'è un suono, e
   `pw-record` non avvisa da solo).
7. Se compare **IL REGISTRATORE SI E' FERMATO DA SOLO**: nessuna trascrizione,
   l'audio fino a lì è salvo. Rilancia lo stesso comando del punto 3: la
   registrazione riprende in una parte nuova e a fine serata si uniscono.
   Se invece la serata finisce lì, copia l'ultima riga stampata (finisce con
   `--senza-registrare`): unisce e trascrive quello che c'è, a microfono chiuso.
8. **A fine serata: Ctrl-C, una volta sola.** Parte la trascrizione. Lascia il
   portatile acceso e in carica.
9. Se la trascrizione si ferma (Ctrl-C di troppo, errore di ffmpeg o di
   whisper), l'audio è salvo e l'ultima riga stampata è il comando per
   riprovare: copialo com'è.

## Il giorno dopo

- [ ] In `~/RumblingStone-serate/DATA/` ci sono `bozza-session.md`,
      `trascrizione.txt` e `misura.json`. Se correggi la bozza a mano, copiala
      prima: rilanciare `trascrivi` la sovrascrive.
- [ ] Scrivi il log come sempre, con `python3 scripts/dm.py session end`,
      cronometrandoti. Spunta `[x]` nella bozza i momenti che hai usato.
- [ ] Le tre misure della guida §4 (M1, M2, M3) e i numeri di `misura.json`:
      caricali nel thread. Solo numeri: niente audio, niente frasi, niente
      nomi dei giocatori.

## Le cinque regole

Consenso prima di registrare. La bozza non è mai canone. La trascrizione
serve al DM e non sostituisce gli appunti dei giocatori. «Cosa hanno capito
male» si scrive a mano. Audio e nomi dei giocatori non entrano mai nel repo.
