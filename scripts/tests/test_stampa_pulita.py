"""«@stampa-pulita»: stampa di una mappa affollata senza scritte accavallate.

L'opzione vale solo in stampa e solo per chi la chiede: le mappe che non la
dichiarano escono identiche.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import render_map_svg as R  # noqa: E402

RIGHE = ["🟩" * 20] * 3 + ["🟩" + "🔴" * 8 + "🟩" * 11] * 2 + ["🟩" * 20] * 3


def _griglia(*extra):
    testa = "COL →  " + " ".join(chr(65 + i) for i in range(20))
    corpo = "\n".join(f"{i + 1:02d}    {r}" for i, r in enumerate(RIGHE))
    note = ["@stile simboli", *extra]
    note += [f"@mark {n} ; B{n + 1} ; Voce lunga numero {n} della legenda di prova" for n in range(1, 7)]
    md = f"```\n MAPPA 1: prova\n{testa}\n{corpo}\n" + "\n".join(note) + "\n```\n"
    return R.extract_maps(md)[0]


def _svg(grid, parte, stampa=True):
    return R.render_svg(grid, "prova.md", stampa=stampa, parte=parte)


def test_indicazioni_su_due_colonne():
    prima = _svg(_griglia(), "legenda")
    dopo = _svg(_griglia("@stampa-pulita"), "legenda")
    alta = lambda s: float(re.search(r'height="([\d.]+)"', s)[1])
    assert alta(dopo) < alta(prima)


def test_a_schermo_non_cambia_niente():
    assert _svg(_griglia(), "mappa", stampa=False) == _svg(_griglia("@stampa-pulita"), "mappa", stampa=False)


def test_nessuna_scritta_sotto_il_corpo_minimo():
    svg = _svg(_griglia("@stampa-pulita"), "legenda")
    largo = float(re.search(r'width="([\d.]+)"', svg)[1])
    scala = float(re.search(r'<g transform="scale\(([\d.]+)\)">', svg)[1])
    corpi = [float(x) for x in re.findall(r'<text [^>]*font-size="([\d.]+)"', svg)]
    assert min(corpi) * scala * R.LARGHEZZA_STAMPA_PT / largo >= 7.0


def test_fuori_scala_senza_misure_nel_tema_pianta():
    grid = _griglia("@stampa-pulita", "@fuori-scala")
    mappa = R.render_svg(grid, "prova.md", tema="pianta", stampa=True, parte="mappa")
    assert "fuori scala" in mappa and ">metri<" not in mappa
    assert "quadretto di" not in mappa
    assert "B2 —" not in R.render_svg(grid, "prova.md", tema="pianta", stampa=True, parte="legenda")


def test_nessuna_voce_di_legenda_ne_copre_un_altra():
    svg = _svg(_griglia("@stampa-pulita"), "legenda")
    voci = re.findall(r'<text x="([\d.]+)" y="([\d.]+)" font-size="11"', svg)
    colonne = {}
    for x, y in voci:
        colonne.setdefault(x, []).append(float(y))
    assert len(colonne) >= 2
    for ys in colonne.values():
        assert all(b - a >= 11 for a, b in zip(sorted(ys), sorted(ys)[1:]))
