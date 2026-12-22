"""`@nome`: un simbolo universale può avere un nome suo nella legenda di una mappa."""
from xml.dom import minidom

import pytest

import compile_map_json as cmj
import import_ultraclear as iu
import render_map_svg as rms

MASTER = """```
   A B C D E
01 🔳 🔳 🔳 🔳 🔳
02 ⬜ ⬜ ⬜ ⬜ ⬜
03 ⬜ ⬜ ⬜ ⬜ ⬜
LEGENDA · 🔳 ballatoio
@nome 🔳 ; Camminamento sulle mura, +10,5 m
```
"""


def _svg(testo):
    return rms.render_svg(rms.extract_maps(testo)[0], "x.md")


def test_il_nome_della_mappa_batte_quello_universale():
    svg = _svg(MASTER)
    assert "Camminamento sulle mura, +10,5 m" in svg
    assert "Dais / pedana" not in svg


def test_senza_direttiva_resta_il_nome_universale():
    assert "Dais / pedana" in _svg(MASTER.replace("@nome", "@altro"))


def test_il_contratto_emette_la_direttiva():
    righe = cmj._annotation_lines({"nomi_in_legenda": {"🔳": "Camminamento"}})
    assert "@nome 🔳 ; Camminamento" in righe


BASE = "🔳"


@pytest.mark.parametrize("tema", rms.TEMI)
@pytest.mark.parametrize("stampa", [False, True])
def test_il_nome_vale_in_ogni_tema(tema, stampa):
    mappa = rms.extract_maps(MASTER)[0]
    argomenti = {"tema": tema}
    if stampa:
        argomenti.update(stampa=True, parte="legenda")
    svg = rms.render_svg(mappa, "x.md", **argomenti)
    assert "Camminamento" in svg
    assert "Dais / pedana" not in svg


@pytest.mark.parametrize("tema", rms.TEMI)
def test_un_nome_con_e_commerciale_lascia_l_svg_leggibile(tema):
    testo = MASTER.replace("Camminamento sulle mura, +10,5 m", "Torre & quota <3 m")
    minidom.parseString(rms.render_svg(rms.extract_maps(testo)[0], "x.md", tema=tema))


def test_il_selettore_di_variante_non_fa_perdere_il_nome():
    testo = MASTER.replace("🔳", "⛰").replace("@nome ⛰", "@nome ⛰\ufe0f")
    assert "Camminamento sulle mura" in _svg(testo)


@pytest.mark.parametrize("nome", ["a;b", "a·b", "riga\ndue", " "])
def test_il_contratto_rifiuta_i_nomi_che_spezzano_la_direttiva(nome):
    with pytest.raises(cmj.SpecError, match="nomi_in_legenda"):
        cmj.validate({"nomi_in_legenda": {BASE: nome}})


def test_il_round_trip_tiene_il_nome():
    bozza, _ = iu._emit_from_grid(iu.parse_maps(MASTER)[0])
    assert bozza["nomi_in_legenda"] == {BASE: "Camminamento sulle mura, +10,5 m"}
