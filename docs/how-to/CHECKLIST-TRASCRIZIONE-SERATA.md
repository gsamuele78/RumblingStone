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
- [ ] Nelle righe di whisper compare la RTX 4050 e non solo la CPU.
- [ ] Segna quanto ci ha messo (ultima riga: «× il tempo reale»). Se è sotto 2,
      quattro ore di serata chiedono più di due ore di calcolo: lascialo
      lavorare di notte.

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

4. Dopo cinque secondi guarda la riga dei MB. Se dice **IL FILE NON CRESCE**:
   Ctrl-C, `wpctl status`, rilancia con `--sorgente N`.
5. Durante la serata non toccare quel terminale. Una pausa non richiede
   niente: lascialo registrare.
6. **A fine serata: Ctrl-C, una volta sola.** Parte la trascrizione. Lascia il
   portatile acceso e in carica.

## Il giorno dopo

- [ ] In `~/RumblingStone-serate/DATA/` ci sono `bozza-session.md`,
      `trascrizione.txt` e `misura.json`.
- [ ] Scrivi il log come sempre, con `python3 scripts/dm.py session end`,
      cronometrandoti. Spunta `[x]` nella bozza i momenti che hai usato.
- [ ] Le tre misure della guida §4 (M1, M2, M3) e i numeri di `misura.json`:
      caricali nel thread. Solo numeri: niente audio, niente frasi, niente
      nomi dei giocatori.

## Le cinque regole

Consenso prima di registrare. La bozza non è mai canone. La trascrizione
serve al DM e non sostituisce gli appunti dei giocatori. «Cosa hanno capito
male» si scrive a mano. Audio e nomi dei giocatori non entrano mai nel repo.
