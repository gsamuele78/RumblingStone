# ADR-0170 — Ogni script e ogni test ha una prova di esecuzione in CI

**Stato**: accettata (2026-12-05)
**Data**: 2026-12-05
**Decisione-fonte**: Jfs, 5/12: portare in CI tutti gli script e i test, e farli girare davvero.
**Rapporti**: nodo R-161 di [ADR-0161](ADR-0161-il-lavoro-rimasto-ha-un-registro-con-caselle-e-una-misura.md); canale testing secondo [ADR-0099](ADR-0099-la-piattaforma-ha-tre-canali-come-debian.md); il job vive in `.github/workflows/ci.yml`.

## Contesto

Un file nominato in un workflow non è un file eseguito. Il 2026-12-05, su main (0fa6acf7), `pytest` con coverage anche nei sottoprocessi dava 4032 test passati e 18 saltati in 920 secondi, e dietro quel numero stavano tre buchi:

- 8 script non avevano un passo di workflow che li lanciasse e i test ne eseguivano meno della metà: `compress_skills` 18% delle righe, `migliora_prosa` 21%, `misura_resa_appresa` 22%, `varianti_stampa` 24%, `incorpora_immagini_artefatti` 28%, `misura_sintassi` 33%, `prove-4050/drappo_flux` 39%, `build_font_mappe` 45%;
- 44 file `.sh` su 45 non avevano nemmeno un controllo di sintassi;
- 5 file di test stavano fuori da `scripts/tests` e nessun passo li raccoglieva.

In tutto 66 file fuori da CI. Il controllo che già esisteva, «ogni script è nel manifest», dice che lo script è descritto e non che gira. Scrivere i passi a mano non basta: il prossimo script nuovo ricreerebbe il buco.

Nel provare i sei script con argomenti veri è comparso un difetto che nessun test vedeva: `varianti_stampa.py` moriva con `ValueError: cannot save with zero pages` quando un booklet non aveva coppie da mettere alla cieca.

## Decisione

1. **Quattro livelli, uno per file.** `scripts/copertura_ci.py` classifica ogni `.py` di `scripts/`, ogni `.sh` tracciato e ogni test fuori da `scripts/tests` in:
   - **A**: una riga di workflow con il suo percorso, diversa da `--help`, lo lancia. Vale anche per i «delegati»: `scripts/piante/*.py` li lancia `genera_pianta_citta.py`, che il workflow esegue;
   - **B**: i test lo coprono per almeno il 40% delle righe, dato letto da `plans/copertura-ci-misura.json` (si aggiorna con `--misura-da`);
   - **E**: esente, con la ragione scritta in `plans/copertura-ci-esenzioni.json`;
   - **X**: nessuna prova. `--check` esce 1 se ne trova uno.
2. **Per gli `.sh` la sintassi è la prova minima.** `--sintassi-sh` lancia `bash -n` su ogni file tracciato. Un `.sh` esente ha quindi comunque il controllo di sintassi, ma non un'esecuzione, e il rapporto lo dice.
3. **Il job `copertura-script`**, canale testing, `continue-on-error`: `bash -n` su tutti gli `.sh`, `shellcheck -S error` non bloccante, sei script lanciati con argomenti veri, il test degli scontri epici, che sta fuori da `scripts/tests`, e `copertura_ci.py --check` nel riepilogo del job. In `stampa-misurata` entra il passo `varianti_stampa`, in `convertitori` il pytest dei tre test del motore PDF.
4. **Le esenzioni hanno una ragione che si verifica leggendo il file.** Sono quattro gruppi: codice che gira dentro Blender, GPU e distrobox del DM, installatori che scrivono nella cartella dell'utente, un server che non esce (LanguageTool). Una ragione come «lento» non vale. `misura_resa_appresa` è esente perché vuole torch e piq e circa 700 MB di pesi dalla rete, come dice la sua docstring.
5. **Promozione**: testing dal 2026-12-05; bloccante, cioè senza `continue-on-error`, dal 2026-12-19 se il job è verde su main per 14 giorni (il piano è nel campo «promozione» del file delle esenzioni, e vale anche per `--check`, che nello stesso giorno diventa bloccante).
6. Il bug di `varianti_stampa.py` si corregge nella stessa PR: la prova ha mostrato che serviva.

Misura prima e dopo, sullo stesso inventario: py A=82 B=104 X=17 e dopo A=93 B=106 E=4 X=0; sh A=1 X=44 e dopo A=2 E=43; test X=5 e dopo A=4 E=1.

## Alternative considerate

- **La coverage come cancello** (`--cov-fail-under` per file). Misura le righe eseguite dai test, non se lo script gira nel suo uso vero, e si può alzare riempiendo il file di test che chiamano `main()` con argomenti vuoti. Resta come dato per il livello B, con la soglia del 40% che sul repo separa gli otto script scoperti dagli altri, ma non decide da sola.
- **Esentare in blocco** i 44 `.sh` e i test fuori posto con una sola riga di ragione. Chiude il buco sulla carta: il file nuovo che finisce in quella cartella sarebbe esente senza che nessuno lo guardi. Qui l'esenzione è per file o per glob stretto, con la ragione accanto.
- **Lanciare ogni script con `--help`.** Prova l'import e l'argparse, non il lavoro. Il livello A esclude `--help` apposta.
- **Eseguire anche gli `.sh` esenti dentro un contenitore.** Servirebbero distrobox, GPU e pesi sul runner: costo alto per una prova che non dà più di quanto dà `bash -n` sulla parte che sbaglia davvero (la sintassi).
- **Subito bloccante.** Il job è nuovo e non ha ancora una corsa su main: il canale testing (ADR-0099) esiste per questo.

## Le conseguenze

Quello che si guadagna: un file nuovo senza prova di esecuzione si vede nel riepilogo del job, con il suo percorso, invece che fra sei mesi; il bug di `varianti_stampa` è uscito alla prima prova vera; le esenzioni sono un elenco leggibile con la ragione, non un buco implicito.

Quello che si paga, e i limiti:

- I tre test del motore PDF passano a vuoto se in `data/input` non c'è un PDF: provano l'import e le dipendenze, non l'estrazione.
- Gli `.sh` esenti hanno solo `bash -n`: la sintassi è provata, l'esecuzione no.
- Il livello B si fida di un file di misura che va rigenerato (`--misura-da`) quando i test cambiano molto; la soglia del 40% è un taglio scelto sui dati del 5/12, non una norma.
- Il job e `--check` sono in testing e non bloccano nessuna PR fino al 2026-12-19.
- Tempo di CI in più: un job separato, che non allunga gli altri.

Cosa si guarda ora: quante corse su main restano verdi fino al 19/12, e se l'elenco delle esenzioni cresce più dei file nuovi in A (sarebbe il segno che si esenta per comodità).
