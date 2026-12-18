# ADR-0185 — Una tabella che sta in una colonna non si spezza fra due colonne

**Stato**: accettata (2026-12-18)
**Data**: 2026-12-18
**Decisione-fonte**: Jfs, voto cieco del 2026-12-18 sul fascicolo del giudice dell'impaginazione (R-169), coppie 1 e 24: la tabella «Chi sgancia» e la tabella «Mossa / Risposta del modulo» stavano su due colonne invece che su una
**Rapporti**: tocca `scripts/typst/tema-rumblingstone.typ` (`tabella`); nodo R-289 sotto l'ondata B; segue la regola della soglia 1,8 della #169.

## Contesto

La funzione `tabella` del tema decide se una tabella scavalca le due colonne (un float a tutta pagina) o resta in colonna. Una tabella in colonna era un blocco spezzabile: se cominciava a metà colonna, finiva nella colonna accanto, e metà tabella stava da una parte e metà dall'altra. Nel fascicolo cieco la pagina 183 del volume dell'arco 07 (coppia 1) mostrava la tabella «Chi sgancia» così, e la pagina 261 (coppia 24) la tabella delle contingenze. Jfs ha votato la pagina per il resto e ha segnalato solo quella tabella.

## Decisione

1. Una tabella in colonna che a quella larghezza è alta al più `TABELLA-INTERA-IN-COLONNA` (12 cm) non si spezza: `block(breakable: false)`. Se non ci sta in fondo alla colonna passa in cima alla successiva.
2. Una tabella in colonna più alta di 12 cm non ci sta intera in una colonna A4: se a tutta pagina è un float che ci sta (non oltre `TABELLA-FLOAT-MAX`, 20 cm) scavalca le due colonne, come già fanno quelle che a larghezza di colonna sono alte più di 1,8 volte.
3. Le tabelle più alte di 20 cm a tutta pagina restano in colonna e scorrono come prima: non hanno altro modo. Per la coppia 24 di Jfs questo vale solo se la tabella è davvero così lunga; la sua versione scavalca.

Alternative scartate: abbassare solo la soglia 1,8 (non toccava le tabelle larghe come una colonna e ben composte, che erano il caso della coppia 1); rendere sempre `breakable: false` (una tabella da una pagina e mezza non compila in una colonna senza uscire).

## Conseguenze

- Nel volume dell'arco 07 le pagine rifatte sono 34 su 303, le pagine restano 303, i booklet restano sotto i tetti di `misura_stampa`, le parole ripetute si muovono di 28 su 18.795 (nessun testo cambia).
- Una tabella che salta alla colonna dopo lascia più bianco in fondo alla colonna: è il prezzo, misurato in pagine pari.
- Limite dichiarato: la tabella molto lunga (oltre 20 cm a tutta pagina) si spezza ancora fra colonne e pagine; qui non c'è soluzione senza tagliare la tabella, e i tagli sono di Jfs.
- Provato dal test `scripts/tests/test_tabella_colonna.py`: una tabella bassa messa a metà colonna sta tutta in una colonna (fallisce con il tema di prima).
