# Strumenti della misura di R-169

Gli script con cui sono state prese le misure del §5 di [`../RICERCA.md`](../RICERCA.md). Sono una prova, non entrano in `scripts/` e nessuna CI li lancia. Servono PyMuPDF e il pacchetto Python `typst` fissato in `requirements.txt` (0.15.2); i font sono quelli del tema.

| Script | Che cosa fa |
|---|---|
| `vedove_orfane.py` | legge le righe di un PDF a due colonne e le ordina per colonna (`analyse`) |
| `wo_geo.py` | il rilevatore di vedove e orfane, solo geometria, sopra `analyse` |
| `sintetico.py` | compila 8 PDF sintetici con typst in `sint/`: 4 con i costi di default, 4 con `widow: 0%, orphan: 0%` |
| `verita_sint.py` | conta vedove e orfane vere nei PDF sintetici, dalle parole marcate `pNwK` |
| `prova_sint.py` | confronta il rilevatore con la verità dei sintetici |
| `riempimento.py` | quota della gabbia coperta da testo, immagini e campiture per pagina (varianti B, L e D) |

Per rifare la misura, da questa cartella:

```bash
mkdir -p sint && python3 sintetico.py
python3 verita_sint.py && python3 prova_sint.py
python3 wo_geo.py BOOKLET.pdf vedove.json
python3 riempimento.py BOOKLET.pdf riempimento.json
```

I PDF dei booklet misurati il 2026-12-05 sono in `/mnt/project-files/booklet-arc07-2026-12-03/`, fuori dal repo; le uscite JSON di quella corsa sono in `/mnt/project-files/giudice-impaginazione-2026-12-05/`.
