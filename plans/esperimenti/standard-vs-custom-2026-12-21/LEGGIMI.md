Cartella dei risultati dei nodi R-301…R-310 (misure prima e dopo). Vuota finché un nodo non parte: il censimento
sta in `docs/audit/standard-vs-custom-2026-12-21.md`.

R-307 (unstable): `confronto_skills_ref.py` fa girare `skills-ref` 0.1.1 accanto a
`validate_skills.py` e scrive [`skills-ref.md`](skills-ref.md). La libreria si installa a
mano (`pip install skills-ref==0.1.1`); senza, lo script esce 3.

Sonde prima e dopo la correzione di `check_skills` (22/12, 31 sonde): il nostro accettava 15
casi non validi per la specifica, ora 0; gli esiti diversi da `skills-ref` passano da 13 a 7.
Le 18 skill restano a 0 errori. Le sonde sono test fissi in
`scripts/tests/test_validate_skills_spec.py`.
