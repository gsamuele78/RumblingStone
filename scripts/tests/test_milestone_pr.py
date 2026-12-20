"""milestone_pr.py: la regola che dà una milestone a una PR (ADR-0189).

Prova solo `decidi` e `nodi_della_pr`, che sono funzioni pure: niente rete, niente `gh`.
Solo `unittest`, perché la parità dei due corridori lo chiede (test_i_test_girano_in_ci).
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import milestone_pr as m  # noqa: E402

NODI = {"R-001": "v1.2.0", "R-002": "v1.5.0", "R-003": "continuo", "R-004": "da-collocare"}


def pr(**k) -> dict:
    base = {"number": 1, "state": "closed", "merged_at": "2026-12-10T10:00:00Z", "milestone": "", "title": "x", "body": ""}
    base.update(k)
    return base


class Regola(unittest.TestCase):
    def test_gia_assegnata_non_si_tocca(self):
        self.assertEqual(m.decidi(pr(milestone="v1.2.0 · x"), NODI), (None, "già assegnata"))

    def test_unita_prima_del_23_ottobre(self):
        self.assertEqual(m.decidi(pr(merged_at="2026-10-22T23:59:00Z"), NODI)[0], "v1.0.0")

    def test_unita_il_giorno_del_tag_v110(self):
        self.assertEqual(m.decidi(pr(merged_at="2026-10-23T00:00:00Z"), NODI)[0], "v1.1.0")
        self.assertEqual(m.decidi(pr(merged_at="2026-12-05T20:00:00Z"), NODI)[0], "v1.1.0")

    def test_dopo_il_5_dicembre_vale_il_nodo(self):
        v, r = m.decidi(pr(body="Nodo: R-001\n"), NODI)
        self.assertEqual(v, "v1.2.0")

    def test_il_titolo_vale_se_il_corpo_non_ha_il_nodo(self):
        self.assertEqual(m.decidi(pr(title="R-002: qualcosa"), NODI)[0], "v1.5.0")

    def test_aperta_prende_il_nodo(self):
        self.assertEqual(m.decidi(pr(state="open", merged_at=None, body="Nodo: R-002"), NODI)[0], "v1.5.0")

    def test_continuo_e_da_collocare_vanno_nell_elenco(self):
        for n in ("R-003", "R-004"):
            v, r = m.decidi(pr(body=f"Nodo: {n}"), NODI)
            self.assertIsNone(v)
            self.assertTrue(r.startswith("elenco"), r)

    def test_senza_nodo_o_nodo_ignoto_vanno_nell_elenco(self):
        self.assertTrue(m.decidi(pr(), NODI)[1].startswith("elenco"))
        self.assertIn("non nel piano", m.decidi(pr(body="Nodo: R-999"), NODI)[1])

    def test_nodi_su_versioni_diverse_non_si_indovinano(self):
        v, r = m.decidi(pr(body="Nodo: R-001\nNodo: R-002\n"), NODI)
        self.assertIsNone(v)
        self.assertIn("versioni diverse", r)

    def test_chiusa_senza_unire_si_salta(self):
        self.assertEqual(m.decidi(pr(merged_at=None), NODI), (None, "chiusa senza unire"))

    def test_il_nodo_si_legge_solo_da_una_riga_sola(self):
        self.assertEqual(m.nodi_della_pr("t", "Vedi Nodo: R-001 nel testo"), [])
        self.assertEqual(m.nodi_della_pr("t", "a\nNodo: R-001\nb"), ["R-001"])


if __name__ == "__main__":
    unittest.main()
