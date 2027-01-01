"""Test di verifica_dati_scheda.py: i dati di una scheda eroe non si perdono.

Solo testi finti (.txt al posto del PDF): nessun PDF nel repo.
"""
import hashlib
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import verifica_dati_scheda as vds  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "verifica_dati_scheda.py"
LISTE = REPO / "docs" / "reference" / "dati-obbligatori"

BASE = """Dadi da venti facce
    YRSA       scheda
    punti ferita: 114 · difesa: 32
    attacco +23 contro gli orchi +4
    HARBEK
    punti ferita: 126
"""


def voce(i, nome, cerca, contesto="comune", fonte="base.txt p1"):
    return (f'[[dato]]\nid = "{i}"\nnome = "{nome}"\ncontesto = "{contesto}"\n'
            f'fonte = "{fonte}"\ncerca = \'{cerca}\'\n')


def lancia(tmp_path, nuova, tolti="", base=None, approvazione="cmsg_abc",
           sha=None, dati=None, inizio=r"\bYRSA\b", extra=(), contesto="hammerfist"):
    base_txt = tmp_path / "base.txt"
    base_txt.write_text(BASE if base is None else base, encoding="utf-8")
    sha = sha or hashlib.sha256(base_txt.read_bytes()).hexdigest()
    dati = dati if dati is not None else (
        voce("pf", "Punti ferita", r"punti ferita:? 114\b")
        + voce("difesa", "Difesa", r"difesa:? 32\b"))
    lista = tmp_path / "lista.toml"
    lista.write_text(
        f'[scheda]\nid = "prova"\ncodice = "S0"\nbase = "base.txt"\nsha256 = "{sha}"\n'
        f'approvazione = "{approvazione}"\ninizio = \'{inizio}\'\nfine = \'\\bHARBEK\\b\'\nignora = \'Foglio \\d+, pagina \\d+\'\n'
        + dati + tolti, encoding="utf-8")
    nuova_txt = tmp_path / "nuova.txt"
    nuova_txt.write_text(nuova, encoding="utf-8")
    argv = [sys.executable, str(SCRIPT), str(lista), str(nuova_txt), "--contesto", contesto, *extra]
    return subprocess.run(argv, capture_output=True, text=True)


def con_base(tmp_path, nuova, **kw):
    return lancia(tmp_path, nuova, extra=("--base", str(tmp_path / "base.txt")), **kw)


def test_scheda_completa_passa(tmp_path):
    r = con_base(tmp_path, "YRSA\nPunti   ferita:\n114 · DIFESA 32")
    assert r.returncode == 0, r.stdout + r.stderr


def test_dato_mancante_boccia_e_si_nomina(tmp_path):
    r = lancia(tmp_path, "YRSA punti ferita 114")
    assert r.returncode == 1
    assert "difesa" in r.stdout


def test_un_numero_qualunque_non_basta(tmp_path):
    r = lancia(tmp_path, "YRSA punti ferita 114, tirate 32")
    assert r.returncode == 1


def test_dato_solo_nella_sezione_di_un_altro_eroe_non_conta(tmp_path):
    r = lancia(tmp_path, "YRSA punti ferita 114\nHARBEK difesa 32")
    assert r.returncode == 1


def test_inizio_non_trovato_e_errore(tmp_path):
    r = lancia(tmp_path, "NALA punti ferita 114 difesa 32")
    assert r.returncode == 2
    assert "inizio" in r.stderr


def test_tolto_approvato_passa(tmp_path):
    tolti = '[[tolto]]\ndato = "difesa"\nperche = "sta sul libretto"\napprovato = "Jfs cmsg_1"\n'
    r = lancia(tmp_path, "YRSA punti ferita 114", tolti=tolti)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "difesa" in r.stdout


@pytest.mark.parametrize("tolto", [
    'dato = "difesa"\napprovato = "cmsg_1"\n',
    'dato = "difesa"\nperche = "x"\n',
    'dato = "difesa"\nperche = "x"\napprovato = "lo ha detto Jfs"\n',
    'dato = "inventato"\nperche = "x"\napprovato = "cmsg_1"\n',
])
def test_tolto_non_valido_boccia_anche_se_il_dato_c_e(tmp_path, tolto):
    r = lancia(tmp_path, "YRSA punti ferita 114 difesa 32", tolti="[[tolto]]\n" + tolto)
    assert r.returncode == 1, r.stdout + r.stderr


def test_lista_sbagliata_rispetto_alla_base(tmp_path):
    r = con_base(tmp_path, "YRSA punti ferita 114 difesa 32", base="YRSA punti ferita 114")
    assert r.returncode == 1
    assert "base" in r.stdout


def test_sha256_della_base_diverso(tmp_path):
    r = con_base(tmp_path, "YRSA punti ferita 114 difesa 32", sha="0" * 64)
    assert r.returncode == 1
    assert "sha256" in r.stdout


def test_approvazione_mancante_avvisa_senza_bocciare(tmp_path):
    r = lancia(tmp_path, "YRSA punti ferita 114 difesa 32", approvazione="manca")
    assert r.returncode == 0
    assert "APPROVAZIONE MANCA" in r.stdout


def test_i_numeri_della_base_spariti_sono_un_avviso(tmp_path):
    r = con_base(tmp_path, "YRSA punti ferita 114 difesa 32")
    assert r.returncode == 0
    assert "AVVISO" in r.stdout and "+23" in r.stdout
    assert "126" not in r.stdout


def test_errori_d_uso(tmp_path):
    r = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / "no.toml"),
                        str(tmp_path / "no.txt"), "--contesto", "prove"], capture_output=True, text=True)
    assert r.returncode == 2
    assert lancia(tmp_path, "YRSA", dati=voce("x", "x", "(")).returncode == 2
    senza_fonte = '[[dato]]\nid="x"\nnome="x"\ncerca="a"\ncontesto="comune"\n'
    assert lancia(tmp_path, "YRSA", dati=senza_fonte).returncode == 2
    assert lancia(tmp_path, "YRSA", dati="").returncode == 2
    assert lancia(tmp_path, "YRSA", approvazione="boh").returncode == 2


def test_il_contesto_sceglie_i_dati(tmp_path):
    dati = (voce("comune", "c", "d20") + voce("h", "h", "spezzare", "hammerfist")
            + voce("p", "p", "incitare", "prove"))
    assert lancia(tmp_path, "YRSA d20 spezzare", dati=dati).returncode == 0
    r = lancia(tmp_path, "YRSA d20 spezzare", dati=dati, contesto="prove")
    assert r.returncode == 1 and "MANCA p" in r.stdout


def test_un_dato_da_un_altra_fonte_non_si_cerca_nella_base(tmp_path):
    dati = voce("pf", "PF", "ferita") + voce("reg", "R", "libretto", fonte="ARC08-18 §5")
    r = con_base(tmp_path, "YRSA ferita libretto", dati=dati)
    assert r.returncode == 0, r.stdout


def test_il_file_incluso_porta_le_regole_comuni(tmp_path):
    (tmp_path / "regole.toml").write_text(voce("d20", "d20", r"\bd20\b"), encoding="utf-8")
    r = lancia(tmp_path, "YRSA punti ferita 114 difesa 32", tolti="",
               dati=voce("pf", "PF", "ferita"), inizio=r"\bYRSA\b")
    assert r.returncode == 0
    lista = tmp_path / "lista.toml"
    lista.write_text(lista.read_text().replace("[scheda]\n", '[scheda]\ninclude = ["regole.toml"]\n'))
    assert [d["id"] for d in vds.carica(lista, "hammerfist")["dato"]] == ["pf", "d20"]


def test_la_testata_di_pagina_entra_nella_sezione(tmp_path):
    testo = "Eroi di prova d20\nHARBEK altro\nYRSA pf"
    scheda = {"inizio": r"\bYRSA\b", "testata": "Eroi di prova[^\n]*"}
    parte = vds.sezione(testo, scheda, tmp_path)
    assert "d20" in parte and "altro" not in parte


def test_mutazione_su_un_testo_finto():
    """Togliere righe e numeri, non il match di una regex scelta apposta."""
    parte = "\n".join(["Punti ferita 114", "Difesa 32, bastione 7", "Ascia +23 e ascia +23",
                       "Una riga di colore."])
    dati = [{"id": i, "_re": __import__("re").compile(r)} for i, r in
            (("pf", "ferita 114"), ("dif", "Difesa 32"), ("asc", r"Ascia \+23"))]
    esito = vds.mutazioni(dati, parte)
    viste, totali, inosservati = esito["righe"]
    assert (viste, totali) == (3, 4) and inosservati == ["Una riga di colore."]
    viste, totali, inosservati = esito["numeri"]
    # passano il 7 fuori lista e il secondo +23, doppione del primo
    assert (viste, totali) == (3, 5)
    assert [x.rsplit("[", 1)[1] for x in inosservati] == ["7]", "+23]"]


EROI = ["yrsa", "harbek", "dara", "nala", "borin", "ragnhild"]


@pytest.mark.parametrize("eroe", EROI)
@pytest.mark.parametrize("contesto", ["hammerfist", "prove"])
def test_le_liste_vere_sono_ben_formate(eroe, contesto):
    lista = vds.carica(LISTE / f"eroe-{eroe}.toml", contesto)
    assert vds.assenti_in(lista["dato"], "niente") == {d["id"] for d in lista["dato"]}
    assert not any("18-eroi" in d["fonte"] for d in lista["dato"])


BASE_LUNGA = """COMBATTERE
    +23 tirate il dado rosso. La difesa: 32 · movimento 6.

    SOLO LEI
    Non ha azioni speciali.
    Foglio 1, pagina 1
"""


def tutto(tmp_path, nuova, base=BASE_LUNGA, tolti="", extra=()):
    dati = voce("dado", "dado", "dado rosso")
    r = lancia(tmp_path, "YRSA\n" + nuova, base="YRSA\n" + base, dati=dati, tolti=tolti,
               extra=("--base", str(tmp_path / "base.txt"), "--tutto-base", *extra))
    return r


def test_tutto_base_la_base_contro_se_stessa_passa(tmp_path):
    r = tutto(tmp_path, BASE_LUNGA)
    assert r.returncode == 0, r.stdout + r.stderr


def test_tutto_base_non_boccia_per_l_impaginazione(tmp_path):
    nuova = ("COMBATTERE  +23   tirate il\n   dado rosso. La difesa: 32 · movi\u00ad\nmento 6.\n"
             "SOLO LEI Non ha azioni speciali.")
    r = tutto(tmp_path, nuova)
    assert r.returncode == 0, r.stdout + r.stderr


@pytest.mark.parametrize("prima, dopo", [
    ("difesa: 32", "difesa: 31"), ("SOLO LEI", ""), ("Non ha azioni speciali.", ""),
    ("movimento 6", "iniziativa 6"),
])
def test_tutto_base_boccia_numero_etichetta_titolo_e_riga(tmp_path, prima, dopo):
    r = tutto(tmp_path, BASE_LUNGA.replace(prima, dopo))
    assert r.returncode == 1 and "DALLA BASE" in r.stdout, r.stdout + r.stderr


def test_tutto_base_conta_i_doppioni(tmp_path):
    r = tutto(tmp_path, "+23 dado rosso.", base="+23 dado rosso.\n\n+23 dado rosso.")
    assert r.returncode == 1


def test_tutto_base_tolto_per_testo(tmp_path):
    tolti = '[[tolto]]\ntesto = "Non ha azioni speciali"\nperche = "x"\napprovato = "cmsg_1"\n'
    r = tutto(tmp_path, BASE_LUNGA.replace("Non ha azioni speciali.", ""), tolti=tolti)
    assert r.returncode == 0, r.stdout + r.stderr
    senza = '[[tolto]]\ntesto = "Non ha azioni speciali"\nperche = "x"\napprovato = "no"\n'
    assert tutto(tmp_path, BASE_LUNGA, tolti=senza).returncode == 1


def test_tutto_base_vuole_la_base(tmp_path):
    r = lancia(tmp_path, "YRSA punti ferita 114 difesa 32", extra=("--tutto-base",))
    assert r.returncode == 2


def test_tutto_base_entra_nella_misura_di_mutazione(tmp_path):
    r = tutto(tmp_path, BASE_LUNGA, extra=("--mutazioni",))
    assert "numeri: 3/5" in r.stdout, r.stdout  # passano i due del piè di pagina ignorato


def test_vale_per_un_reparto_con_un_altro_toml(tmp_path):
    lista = tmp_path / "reparto.toml"
    lista.write_text(
        '[scheda]\nid = "guardia"\ncodice = "R1"\nbase = "r.txt"\nsha256 = "x"\n'
        'approvazione = "manca"\ninizio = \'GUARDIA\'\nfine = \'VETERANI\'\n'
        + voce("au", "Attacco", r"attaccate \+11") + voce("du", "Difesa", r"difendete \+22"),
        encoding="utf-8")
    scheda = tmp_path / "s.txt"
    scheda.write_text("GUARDIA attaccate +11 vi difendete +21\nVETERANI difendete +22", encoding="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPT), str(lista), str(scheda), "--contesto", "prove"],
                       capture_output=True, text=True)
    assert r.returncode == 1 and "MANCA du" in r.stdout and "MANCA au" not in r.stdout


def test_sospeso_non_boccia_e_si_vede(tmp_path):
    sospeso = '[[sospeso]]\ndato = "difesa"\nperche = "regola da confermare"\n'
    r = lancia(tmp_path, "YRSA punti ferita 114", tolti=sospeso)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "IN SOSPESO" in r.stdout and "1 in sospeso" in r.stdout


def test_sospeso_senza_perche_e_errore(tmp_path):
    r = lancia(tmp_path, "YRSA punti ferita 114 difesa 32", tolti='[[sospeso]]\ndato = "difesa"\n')
    assert r.returncode == 2


def test_a_vista_si_stampa_e_non_boccia(tmp_path):
    voce = '[[a_vista]]\nnome = "Scudetto del PG"\n'
    r = lancia(tmp_path, "YRSA punti ferita 114 difesa 32", tolti=voce)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "DA GUARDARE A VISTA: Scudetto del PG" in r.stdout
