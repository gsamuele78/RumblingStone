"""Test del simulatore del torrione (regole di ARC08-DEF-1, Scena 4 Fase 2)."""
import random
import simula_torrione as s


class Fisso:
    """Rng che restituisce sempre lo stesso valore per randint."""
    def __init__(self, v):
        self.v = v

    def randint(self, a, b):
        return self.v


def test_attacco_1_naturale_manca_sempre():
    class R:
        def randint(self, a, b):
            return 1 if (a, b) == (1, 20) else 20
    assert s.attacco(R(), 99, 10, (1, 8), 0, 20, 2) == 0


def test_attacco_20_naturale_colpisce_e_raddoppia_critico():
    seq = iter([20, 20])
    class R:
        def randint(self, a, b):
            if (a, b) == (1, 20):
                return next(seq)
            return b
    assert s.attacco(R(), 0, 10, (1, 1), 0, 20, 2) == 2


def test_orco_danno_2d4_piu_6_e_corsa_24():
    assert s.ORC_MOD == 6
    assert s.ORC_PIANO == 24.0
    assert s.ORC_GHIAIA == 6.0


def test_equilibrio_dalle_schede():
    g = {p["nome"]: p for p in s.gruppo_base()}
    assert g["Nala"]["equil"] == 6
    assert g["Harbek"]["equil"] == -5
    assert g["Yrsa"]["equil"] == -5
    assert g["Dara"]["equil"] == 4
    assert {p["nome"]: p for p in s.gruppo_con_borin()}["Borin"]["equil"] == -5


def test_equilibrio_caduta_di_5_e_inciampo_di_1():
    assert s.equilibrio(Fisso(5), -5) == "caduta"   # 0 <= 5
    assert s.equilibrio(Fisso(11), -5) == "inciampo"  # 6 < 10
    assert s.equilibrio(Fisso(15), -5) == "ok"       # 10 >= 10


def test_dormienti_svegli_al_primo_colpo_e_tempi_del_corno():
    rng = random.Random(s.SEME)
    for _ in range(300):
        res = s.partita(rng, "bene", s.gruppo_base(), patrol_viva=True)
        if res["corno"] is not None and res["allarme"] is not None:
            assert res["allarme"] <= res["corno"] + 10
        if res["pattuglia_r"] is not None:
            assert res["pattuglia_r"] == res["corno"] + s.PAT_ARRIVA
        if res["orchi_r"] is not None:
            assert res["orchi_r"] == res["corno"] + s.ORC_ARRIVA


def test_partenza_secondo_la_tabella_senza_pattuglia():
    rng = random.Random(s.SEME)
    gruppo_rel = {p["nome"]: p["parte"] for p in s.gruppo_base()}
    for _ in range(300):
        res = s.partita(rng, "bene", s.gruppo_base(), patrol_viva=False)
        if res["corno"] is None:
            continue
        for nome, r in res["partenze"].items():
            assert r - res["corno"] <= gruppo_rel[nome]


def test_nessun_corno_nessuna_fuga():
    rng = random.Random(3)
    res = s.partita(rng, "bene", s.gruppo_base(), patrol_viva=False, silenzio=True)
    if res["corno"] is None:
        assert res["orchi_r"] is None and res["escaped"] == [] or res["esito"] != "fuga riuscita"


def test_seme_fisso_e_ripetibile():
    a = s.scenario(s.SEME, "bene", s.gruppo_base, n=200)
    b = s.scenario(s.SEME, "bene", s.gruppo_base, n=200)
    assert a == b
