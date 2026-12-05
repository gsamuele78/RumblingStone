# ADR-0171 — Il flusso fp16 di FLUX 3 si riscrive dalla matematica, non dal codice AGPL

**Stato**: proposta (2026-12-05), nella PR #649
**Data**: 2026-12-05
**Decisione-fonte**: Jfs, 5/12 10:52 (cmsg_019sykApdKEBBe8D8NJyiFEGJ5kF8VKH3McAKPZsJDrHy6) chiede se esiste il fix per le T4; ordine del coordinatore delle 10:53 UTC: riscrivere l'hook senza copiare righe, con la fonte citata.
**Rapporti**: [ADR-0019](ADR-0019-licenza-dei-pesi-non-del-software.md) (licenze), [ADR-0170](ADR-0170-i-motori-di-immagini-nuovi-entrano-in-prova-ogni-mese-e-diventano-stable-con-una-card.md) (motori e banco); nodo R-050.

## Contesto

Su una T4 (Turing, sm75, niente bf16 nativo) FLUX 3 Klein in fp16 puro dà un'immagine nera: il flusso residuo dei token di testo esce da 65504 (primo overflow: uscita di `context_embedder`, 114.919). Fonti primarie: diffusers#15398, black-forest-labs/flux-3-image-klein#12, e la ricetta `rescale_residual` (S = 1024) della PR 17385 di Unsloth, con la PR 17223 per l'attenzione fp16. Non esiste, a quanto trovato il 5/12, né un file di pesi fp16 «per T4» né un nodo ComfyUI equivalente.

Le patch di Unsloth stanno sotto `studio/backend/core/inference/`. Il README del repo dice: pacchetto base Apache 2.0, componenti opzionali come Unsloth Studio AGPL-3.0; `LICENSE` in radice è Apache 2.0 e `studio/LICENSE.AGPL-3.0` esiste. Le intestazioni dei singoli file non sono state lette: si assume AGPL.

## Decisione

1. **Non si copia codice da `studio/`.** Si riscrive dalla matematica, citando la fonte nel docstring: flusso conservato come x/S; ogni ramo restituisce il contributo diviso per S; eps delle norme RMS divisa per S². L'identità è esatta perché le proiezioni non hanno bias e le norme sono invarianti di scala.
2. **Modulo e test**: `plans/esperimenti/fp16-flux3-2026-12-05/rescale_residuo.py`, con `scripts/tests/test_rescale_residuo_fp16.py`: su un blocco piccolo, fp16 ingenuo va in overflow, fp16 riscalato resta finito e dista dal fp32 meno di 0,05, e a scala qualunque in fp32 l'uscita coincide.
3. **Prova su FLUX 3 vero in F3K5**, braccio «dtype»: int8 (0,665), bf16 diviso su due T4, fp16 riscalato con diffusers e il nostro hook. Si adotta solo se riduce tempo o distanza da Gemini oltre lo spread fra semi.
4. **Attenzione fp16** (PR 17223): non è ancora scritta. Il test copre solo il flusso residuo; l'attenzione si aggiunge in F3K5 con lo stesso criterio.

## Conseguenze

- Si paga: un hook nostro da mantenere, e un test su un blocco giocattolo che non prova il modello vero.
- Si evita: un obbligo AGPL sul repo; resta il rischio, non verificato, che una riscrittura dalla stessa formula somigli troppo all'originale: la formula non è proteggibile, il codice sì, e qui non c'è copia.
- Il guadagno atteso è di tempo (i 34-38 s per 1024² dichiarati da Unsloth non sono misurati da noi), non di qualità: la matematica è esatta.
