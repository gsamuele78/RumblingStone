"""`@nome`: un simbolo universale può avere un nome suo nella legenda di una mappa."""
import compile_map_json as cmj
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
