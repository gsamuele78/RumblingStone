"""R-352 · un blocco chiuso male non si porta via mezzo booklet.

Il caso vero: apertura `<!-- apparato -->` da sola sulla riga, chiusura con del
testo dopo. La regola dei blocchi la saltava e tagliava fino alla chiusura
isolata successiva: 55 pagine diventate 21, con tutti i controlli verdi.
"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dmcore import testo  # noqa: E402

MISTA = ("# Scena\n<!-- apparato -->\nnota del repo\n<!-- /apparato --> La tenda misura 13 m.\n\n"
         "## La soglia\n\nIl fuoco.\n\n<!-- apparato -->\naltra nota\n<!-- /apparato -->\n\nFine.\n")


@pytest.mark.parametrize("nome", ["apparato", "storico", "consegna"])
def test_il_taglio_si_ferma_alla_prima_chiusura(nome):
    out = testo.togli_storico(MISTA.replace("apparato", nome))
    assert "La tenda misura" in out and "## La soglia" in out and "Il fuoco." in out
    assert "nota del repo" not in out and "altra nota" not in out


@pytest.mark.parametrize("md, riga", [
    (MISTA, 4),
    ("a\n<!-- storico -->\nb\n", 2),                                      # mai chiuso
    ("a\n<!-- /apparato -->\n", 2),                                       # chiusura orfana
    ("<!-- apparato -->\n<!-- apparato -->\nx\n<!-- /apparato -->\n", 2),  # annidato
    ("a <!-- storico -->b\nc\n<!-- /storico -->\n", 3),                   # apre in riga, chiude sola
])
def test_difetti_con_la_riga(md, riga):
    assert riga in [n for n, _ in testo.difetti_blocchi(md)]


@pytest.mark.parametrize("md", [
    "a\n<!-- apparato -->\nx\n<!-- /apparato -->\nb\n",
    "a<!-- storico --> v1\nv2 <!-- /storico -->.\n",
    "> <!-- storico -->v1<!-- /storico -->\n",
    "La marca `<!-- apparato -->` si cita.\n",
    "<!-- storico -->\n<!-- apparato -->\nx\n<!-- /apparato -->\n<!-- /storico -->\n",
])
def test_forme_buone(md):
    assert testo.difetti_blocchi(md) == []


def test_titolo_che_non_arriva_in_stampa(monkeypatch):
    md = "# A\n<!-- apparato -->\n## Via\n<!-- /apparato -->\n## Resta [CANONE — DM 2026-07-31]\n"
    assert testo.difetti_blocchi(md) == []
    monkeypatch.setattr(testo, "togli_storico", lambda m: m if "\n" not in m else "# A\n")
    assert [n for n, d in testo.difetti_blocchi(md) if "non arriva" in d] == [5]


def test_la_lettura_per_la_stampa_si_ferma(tmp_path):
    f = tmp_path / "m.md"
    f.write_text(MISTA, encoding="utf-8")
    with pytest.raises(testo.BloccoNonChiuso, match=r"m\.md:4"):
        testo.leggi_per_la_stampa(f, {})


@pytest.mark.parametrize("chiave", ["chiusura", "apertura"])
def test_apertura_e_chiusura_si_fermano(chiave):
    f = testo.con_apertura if chiave == "apertura" else testo.con_chiusura
    with pytest.raises(testo.BloccoNonChiuso):
        f("# T\n\ncorpo\n", MISTA)


def test_validate_booklets_boccia_il_manifest(tmp_path):
    import validate_booklets as v
    (tmp_path / "m.md").write_text(MISTA, encoding="utf-8")
    mp = tmp_path / "x.manifest.json"
    mp.write_text(json.dumps({"title": "x", "chapters": [{"file": "m.md"}]}), encoding="utf-8")
    errori, _ = v.controlla_manifest(mp, v.carica_schema())
    assert any("m.md:4" in e for e in errori)
