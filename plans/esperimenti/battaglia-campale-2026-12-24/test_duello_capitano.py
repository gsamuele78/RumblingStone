"""Test del duello col capitano (duello_capitano.py): i numeri vengono dalle schede, l'obiettivo e' misurato."""
import random
import re
from pathlib import Path

import duello_capitano as D

RADICE = Path(__file__).resolve().parents[3]
SCHEDA = (RADICE / "Bestiario/mostri/teschio-nero-commander-cr10.md").read_text(encoding="utf-8")


def test_il_capitano_e_la_scheda_del_bestiario_in_ira():
    c = D.CAPITANO
    assert c["ca"] == int(re.search(r"^ca: (\d+)", SCHEDA, re.M)[1]) - 2
    assert c["pf"] == int(re.search(r"^pf: (\d+)", SCHEDA, re.M)[1]) + 20  # +4 Cos su 10 DV
    a, b, fisso = map(int, re.search(r"greatsword \+(\d+)/\+(\d+) \(2d6\+(\d+)", SCHEDA).groups())
    assert c["attacchi"] == (a + 2, b + 2)  # +4 For
    assert c["danni"] == 7 + fisso + 3  # +4 For a due mani, da +5 a +7: +7 diventa +10
    rifl, vol = map(int, re.search(r"Rifl \+(\d+), Vol \+(\d+)", SCHEDA).groups())
    assert (c["rifl"], c["vol"]) == (rifl, vol + 2)


def test_almeno_tre_eroi_su_quattro_fra_40_e_80():
    v = {n: D.misura((n,), 6000)["vinti"] for n in D.EROI}
    assert sum(40 <= x <= 80 for x in v.values()) >= 3, v


def test_in_due_si_vince_piu_che_da_soli():
    for a, b in (("Yrsa", "Nala"), ("Harbek", "Dara")):
        assert D.misura((a, b), 3000)["vinti"] > max(D.misura((x,), 3000)["vinti"] for x in (a, b))


def test_movimento_e_attacchi():
    att = (19, 14)
    assert D.Duello.avanza(1, 4, att) == (0, att)
    assert D.Duello.avanza(2, 4, att) == (1, att)
    assert D.Duello.avanza(5, 4, att) == (4, (19,))
    assert D.Duello.avanza(9, 4, att) == (8, (21,))
    assert D.Duello.avanza(10, 4, att) == (8, ())


def test_il_carro_copre_finche_il_capitano_non_si_muove():
    d = D.Duello(("Dara",), random.Random(1))
    d.d20 = lambda: 6  # 6 + 18 = 24: colpisce 21, non 25
    d.turno_eroe("Dara")
    assert d.vita == D.CAPITANO["pf"]
    d.mosso = True
    d.turno_eroe("Dara")
    assert d.vita == D.CAPITANO["pf"] - 20


def test_barriera_schivata_non_fa_danno_e_colpo_infuocato_dimezza():
    d = D.Duello(("Harbek",), random.Random(1))
    d.d20 = lambda: 20
    d.turno_eroe("Harbek")
    assert d.vita == D.CAPITANO["pf"] - 21
    d.turno_eroe("Harbek")
    assert d.vita == D.CAPITANO["pf"] - 21
    assert d.inc == 0


def test_la_suggestione_vuole_nove_quadretti():
    d = D.Duello(("Nala",), random.Random(1))
    d.d20 = lambda: 8  # 8 + 7 = 15, contro 16
    d.turno_eroe("Nala")
    assert d.sug == 2 and not d.via  # da 14 quadretti ne fa 4: e' ancora a 10
    d.turno_eroe("Nala")
    assert d.via and d.sug == 1
