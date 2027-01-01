"""Test di verifica_dati_scheda.py: i dati di una scheda eroe non si perdono.

Solo testi finti (.txt al posto del PDF): nessun PDF nel repo.
"""
import contextlib
import hashlib
import io
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
import verifica_dati_scheda as V  # noqa: E402

LISTE = REPO / "docs" / "reference" / "dati-obbligatori"

BASE = """Dadi da venti facce
    YRSA       scheda
    punti ferita: 114 · difesa: 32
    attacco +23 contro gli orchi +4
    HARBEK
    punti ferita: 126
"""


def esegui(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            codice = V.main([str(a) for a in argv])
        except SystemExit as e:
            codice = e.code
    return subprocess.CompletedProcess(argv, codice, out.getvalue(), err.getvalue())


def lancia(tmp_path, nuova, tolti="", base=None, approvazione="cmsg_abc",
           sha=None, dati=None, inizio=r"\bYRSA\b", extra=()):
    base_txt = tmp_path / "base.txt"
    base_txt.write_text(BASE if base is None else base, encoding="utf-8")
    sha = sha or hashlib.sha256(base_txt.read_bytes()).hexdigest()
    dati = dati if dati is not None else (
        '[[dato]]\nid = "pf"\nnome = "Punti ferita"\ncerca = \'punti ferita:? 114\\b\'\n'
        '[[dato]]\nid = "difesa"\nnome = "Difesa"\ncerca = \'difesa:? 32\\b\'\n'
    )
    lista = tmp_path / "lista.toml"
    lista.write_text(
        f'[scheda]\nid = "prova"\ncodice = "S0"\nbase = "base.txt"\nsha256 = "{sha}"\n'
        f'approvazione = "{approvazione}"\ninizio = \'{inizio}\'\nfine = \'\\bHARBEK\\b\'\n'
        + dati + tolti, encoding="utf-8")
    nuova_txt = tmp_path / "nuova.txt"
    nuova_txt.write_text(nuova, encoding="utf-8")
    return esegui(lista, nuova_txt, *extra)


def con_base(tmp_path, nuova, **kw):
    return lancia(tmp_path, nuova, extra=("--base", str(tmp_path / "base.txt")), **kw)


class TestVerificaDatiScheda(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def test_scheda_completa_passa(self):
        tmp_path = self.tmp
        r = con_base(tmp_path, "YRSA\nPunti   ferita:\n114 · DIFESA 32")
        assert r.returncode == 0, r.stdout + r.stderr


    def test_dato_mancante_boccia_e_si_nomina(self):
        tmp_path = self.tmp
        r = lancia(tmp_path, "YRSA punti ferita 114")
        assert r.returncode == 1
        assert "difesa" in r.stdout


    def test_un_numero_qualunque_non_basta(self):
        tmp_path = self.tmp
        r = lancia(tmp_path, "YRSA punti ferita 114, tirate 32")
        assert r.returncode == 1


    def test_dato_solo_nella_sezione_di_un_altro_eroe_non_conta(self):
        tmp_path = self.tmp
        r = lancia(tmp_path, "YRSA punti ferita 114\nHARBEK difesa 32")
        assert r.returncode == 1


    def test_inizio_non_trovato_e_errore(self):
        tmp_path = self.tmp
        r = lancia(tmp_path, "NALA punti ferita 114 difesa 32")
        assert r.returncode == 2
        assert "inizio" in r.stderr


    def test_tolto_approvato_passa(self):
        tmp_path = self.tmp
        tolti = '[[tolto]]\ndato = "difesa"\nperche = "sta sul libretto"\napprovato = "Jfs cmsg_1"\n'
        r = lancia(tmp_path, "YRSA punti ferita 114", tolti=tolti)
        assert r.returncode == 0, r.stdout + r.stderr
        assert "difesa" in r.stdout


    def test_tolto_non_valido_boccia_anche_se_il_dato_c_e(self):
        tmp_path = self.tmp
        for tolto in [
        'dato = "difesa"\napprovato = "cmsg_1"\n',
        'dato = "difesa"\nperche = "x"\n',
        'dato = "difesa"\nperche = "x"\napprovato = "lo ha detto Jfs"\n',
        'dato = "inventato"\nperche = "x"\napprovato = "cmsg_1"\n',
    ]:
            r = lancia(tmp_path, "YRSA punti ferita 114 difesa 32", tolti="[[tolto]]\n" + tolto)
            assert r.returncode == 1, r.stdout + r.stderr


    def test_lista_sbagliata_rispetto_alla_base(self):
        tmp_path = self.tmp
        r = con_base(tmp_path, "YRSA punti ferita 114 difesa 32", base="YRSA punti ferita 114")
        assert r.returncode == 1
        assert "base" in r.stdout


    def test_sha256_della_base_diverso(self):
        tmp_path = self.tmp
        r = con_base(tmp_path, "YRSA punti ferita 114 difesa 32", sha="0" * 64)
        assert r.returncode == 1
        assert "sha256" in r.stdout


    def test_approvazione_mancante_avvisa_senza_bocciare(self):
        tmp_path = self.tmp
        r = lancia(tmp_path, "YRSA punti ferita 114 difesa 32", approvazione="manca")
        assert r.returncode == 0
        assert "APPROVAZIONE MANCA" in r.stdout


    def test_i_numeri_della_base_spariti_sono_un_avviso(self):
        tmp_path = self.tmp
        r = con_base(tmp_path, "YRSA punti ferita 114 difesa 32")
        assert r.returncode == 0
        assert "AVVISO" in r.stdout and "+23" in r.stdout
        assert "126" not in r.stdout


    def test_errori_d_uso(self):
        tmp_path = self.tmp
        r = esegui(tmp_path / "no.toml", tmp_path / "no.txt")
        assert r.returncode == 2
        assert lancia(tmp_path, "YRSA", dati='[[dato]]\nid="x"\nnome="x"\ncerca="("\n').returncode == 2
        assert lancia(tmp_path, "YRSA", dati="").returncode == 2
        assert lancia(tmp_path, "YRSA", approvazione="boh").returncode == 2


    def test_le_liste_vere_sono_ben_formate(self):
        tmp_path = self.tmp
        for nome in ("yrsa-campale-prove.toml", "yrsa-campale-hammerfist.toml"):
            dati = tomllib.loads((LISTE / nome).read_text(encoding="utf-8"))
            assert len({d["id"] for d in dati["dato"]}) == len(dati["dato"])
            vuota = tmp_path / "vuota.txt"
            vuota.write_text("Battaglia campale · Yrsa", encoding="utf-8")
            r = esegui(LISTE / nome, vuota)
            assert r.returncode in (1, 2), r.stdout + r.stderr


if __name__ == "__main__":
    unittest.main()
