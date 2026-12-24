"""Le schede dei sette pregen di ARC-08 hanno gli stessi numeri in ogni copia."""
import shutil
import tempfile
import unittest
from pathlib import Path

import verifica_copie_pregen as v

REPO = Path(__file__).resolve().parents[2]


def _copia(radice):
    for f in v.file_controllati(REPO):
        dest = radice / f.relative_to(REPO)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(f, dest)
    return radice


def _cambia(radice, nome_file, vecchio, nuovo):
    (f,) = [f for f in v.file_controllati(radice) if f.name.startswith(nome_file)]
    testo = f.read_text(encoding="utf-8")
    assert vecchio in testo, vecchio
    f.write_text(testo.replace(vecchio, nuovo, 1), encoding="utf-8")
    return f, testo[:testo.index(vecchio)].count("\n") + 1


DIVERGENZE = [
    ("ARC08-01", "**CA:** 26 (+1 Des", "**CA:** 25 (+1 Des", "Borin: CA 25"),
    ("ARC08-01", "contatto 15, colto alla sprovvista 15", "contatto 12, colto alla sprovvista 15", "Nala: contatto 12"),
    ("ARC08-15", "| 2 volte al giorno (dal 3°", "| 3 volte al giorno (dal 3°", "Borin: Postura Difensiva 3"),
    ("ARC08-15", "danni di scacciare 2d6+11", "danni di scacciare 2d6+14", "Harbek: scacciare 2d6+14"),
    ("ARC08-15", "- **TS**: Tempra +14, Riflessi +5, Volontà +17",
     "- **TS**: Tempra +14, Riflessi +5, Volontà +16", "Harbek: Volontà 16"),
    ("ARC08-01", "*Martello da Guerra Sacro +2* +13/+8 in mischia (1d8+5)",
     "*Martello da Guerra Sacro +2* +13 in mischia (1d8+4)", "Harbek: danni (mischia) 1d8+4"),
    ("ARC08-15", "*Stocco Affilato +1* (1d6+3, 15-20", "*Stocco Affilato +1* (1d6+4, 15-20", "Nala: danni (mischia) 1d6+4"),
    ("ARC08-01", "**PF:** 114 (12d10+48)", "**PF:** 104 (12d10+48)", "Yrsa: pf 104"),
    ("ARC08-01", "**Velocità:** 6m\n**Attacco Base:** +9", "**Velocità:** 9m\n**Attacco Base:** +9", "Nala: velocità 9"),
    ("ARC08-01", "+19/+14/+9 (1d10+18", "+15/+10/+5 (1d10+18", "Yrsa: Attacco Poderoso +15/+10/+5"),
]


class TestCopiePregen(unittest.TestCase):
    def copia(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return _copia(Path(tmp.name))

    def test_le_copie_di_oggi_coincidono(self):
        self.assertEqual(v.confronta(REPO), [])

    def test_una_copia_divergente_e_rossa_con_file_e_riga(self):
        for file, vecchio, nuovo, atteso in DIVERGENZE:
            with self.subTest(atteso):
                radice = self.copia()
                f, riga = _cambia(radice, file, vecchio, nuovo)
                difetti = v.confronta(radice)
                self.assertTrue(any(atteso in d and f"{f.name}:{riga}:" in d for d in difetti), difetti)
                self.assertEqual(v.main(["--radice", str(radice)]), 1)

    def test_la_storia_non_conta(self):
        radice = self.copia()
        _cambia(radice, "ARC08-01", "**Lingue:** Comune, Nanico.",
                "**Lingue:** Comune, Nanico.\n<!-- storico -->**CA:** 20<!-- /storico -->\nBoost log: **CA:** 19.")
        self.assertEqual(v.confronta(radice), [])
        self.assertEqual(v.main(["--radice", str(radice)]), 0)

    def test_una_scheda_che_sparisce_e_un_difetto(self):
        radice = self.copia()
        _cambia(radice, "ARC08-15", "### HANDOUT 3 — HARBEK RUNAFORTE", "### HANDOUT 3 — UN NANO")
        self.assertTrue(any("Harbek" in d and "scheda non trovata" in d for d in v.confronta(radice)))
