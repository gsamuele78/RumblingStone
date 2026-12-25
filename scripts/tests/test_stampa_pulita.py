"""«@stampa-pulita»: stampa di una mappa affollata senza scritte accavallate.

L'opzione vale solo in stampa e solo per chi la chiede: le mappe che non la
dichiarano escono identiche.
"""
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import render_map_svg as R  # noqa: E402
from render_map_pianta import render_pianta  # noqa: E402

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


def _sovrapposti(a, b, tocco=6.0):
    dx = min(a.x1, b.x1) - max(a.x0, b.x0)
    dy = min(a.y1, b.y1) - max(a.y0, b.y0)
    return dx > 0 and dy > 0 and dx * dy > tocco


class StampaPulitaTest(unittest.TestCase):
    def test_indicazioni_su_due_colonne(self):
        prima = _svg(_griglia(), "legenda")
        dopo = _svg(_griglia("@stampa-pulita"), "legenda")
        alta = lambda s: float(re.search(r'height="([\d.]+)"', s)[1])
        assert alta(dopo) < alta(prima)

    def test_a_schermo_non_cambia_niente(self):
        assert _svg(_griglia(), "mappa", stampa=False) == _svg(_griglia("@stampa-pulita"), "mappa", stampa=False)

    def test_nessuna_scritta_sotto_il_corpo_minimo(self):
        svg = _svg(_griglia("@stampa-pulita"), "legenda")
        largo = float(re.search(r'width="([\d.]+)"', svg)[1])
        scala = float(re.search(r'<g transform="scale\(([\d.]+)\)">', svg)[1])
        corpi = [float(x) for x in re.findall(r'<text [^>]*font-size="([\d.]+)"', svg)]
        assert min(corpi) * scala * R.LARGHEZZA_STAMPA_PT / largo >= 7.0

    def test_fuori_scala_senza_misure_nel_tema_pianta(self):
        grid = _griglia("@stampa-pulita", "@fuori-scala")
        mappa = R.render_svg(grid, "prova.md", tema="pianta", stampa=True, parte="mappa")
        assert "fuori scala" in mappa and ">metri<" not in mappa
        assert "quadretto di" not in mappa
        assert "B2 —" not in R.render_svg(grid, "prova.md", tema="pianta", stampa=True, parte="legenda")

    def test_nessuna_voce_di_legenda_ne_copre_un_altra(self):
        svg = _svg(_griglia("@stampa-pulita"), "legenda")
        voci = re.findall(r'<text x="([\d.]+)" y="([\d.]+)" font-size="11"', svg)
        colonne = {}
        for x, y in voci:
            colonne.setdefault(x, []).append(float(y))
        assert len(colonne) >= 2
        for ys in colonne.values():
            assert all(b - a >= 11 for a, b in zip(sorted(ys), sorted(ys)[1:]))


    def test_sulla_mappa_nessun_numero_copre_un_segnalino_o_un_altro_numero(self):
        """I richiami stanno proprio sulle caselle delle pedine: devono spostarsi di lato."""
        for disegna in (R.render_svg, render_pianta):
            with self.subTest(disegna=disegna.__name__):
                marche = [f"@mark {n} ; {chr(65 + n)}04 ; pezzo {n}" for n in range(1, 9)]
                registro: dict = {}
                disegna(_griglia("@stampa-pulita", *marche), "prova.md", stampa=True, parte="mappa", registro=registro)
                pose = [p.box for p in registro["pose"]]
                ostacoli = [o.box for o in registro["ostacoli"]]
                assert len(pose) >= len(marche) and len(ostacoli) >= 16     # c'è qualcosa da coprire
                assert not [(p, o) for p in pose for o in ostacoli if _sovrapposti(p, o)]
                assert not [(a, b) for i, a in enumerate(pose) for b in pose[i + 1:] if _sovrapposti(a, b)]

    def test_la_legenda_in_stampa_mostra_la_sigla_che_sta_sul_segnalino(self):
        """Se la mappa porta la sigla al posto del numero, la legenda non può restare al numero."""
        grid = _griglia("@stampa-pulita", "@mark 1 ; B04 ; Re di prova ; RT")
        legenda = render_pianta(grid, "prova.md", stampa=True, parte="legenda")
        assert ">RT</text>" in legenda

    def test_freccia_del_soffio_e_tratteggiata_e_di_altro_colore(self):
        """La direzione del soffio è una freccia tratteggiata: non si confonde con una linea di volo."""
        svg = _svg(_griglia("@stampa-pulita", "@freccia dal soffio ; 3.5,2.5 9.5,2.5 ; #5b1f7a"), "mappa")
        assert "#5b1f7a" in svg and "stroke-dasharray" in svg
        assert 'class="freccia-soffio"' in svg

    def test_la_rotta_passa_sotto_i_segnalini_in_stampa_pulita(self):
        """Una linea di rotta non copre la sigla di un segnalino: sta sotto i pezzi."""
        svg = _svg(_griglia("@stampa-pulita", "@tratto 1 · 60 m ; 1.5,2.5 8.5,2.5 ; #7b2cbf ; 9.5,4.5 ; prova",
                            "@mark 1 ; C04 ; Re di prova ; RT"), "mappa")
        assert svg.index('class="rotta"') < svg.index('class="pedina-nominata"')

    def test_tende_e_targhe_sono_ostacoli_dei_richiami(self):
        for disegna in (R.render_svg, render_pianta):
            with self.subTest(disegna=disegna.__name__):
                marche = [f"@mark {n} ; {chr(65 + n)}04 ; pezzo {n}" for n in range(1, 9)]
                con, senza = {}, {}
                disegna(_griglia("@stampa-pulita", "@tenda A2-B3", *marche), "prova.md", stampa=True, parte="mappa", registro=con)
                disegna(_griglia("@stampa-pulita", *marche), "prova.md", stampa=True, parte="mappa", registro=senza)
                assert len(con["ostacoli"]) > len(senza["ostacoli"])

    def test_freccia_del_soffio_anche_nella_stampa_pianta(self):
        """La stampa dei volumi passa dal tema pianta: la freccia deve esserci anche lì."""
        svg = render_pianta(_griglia("@stampa-pulita", "@freccia dal soffio ; 3.5,2.5 9.5,2.5 ; #5b1f7a"),
                            "prova.md", stampa=True, parte="mappa")
        assert 'class="freccia-soffio"' in svg and "#5b1f7a" in svg

    def test_la_rotta_passa_sotto_i_segnalini_nella_stampa_pianta(self):
        svg = render_pianta(_griglia("@stampa-pulita", "@tratto 1 · 60 m ; 1.5,2.5 8.5,2.5 ; #7b2cbf ; 9.5,4.5 ; prova",
                                     "@mark 1 ; C04 ; Re di prova ; RT"), "prova.md", stampa=True, parte="mappa")
        assert svg.index('class="rotta"') < svg.index('class="pedina-nominata"')

    def test_un_nome_intero_non_finisce_dentro_il_pallino_della_legenda(self):
        grid = _griglia("@stampa-pulita", "@nomi-interi", "@mark 1 ; B04 ; Harbek e i veterani")
        legenda = render_pianta(grid, "prova.md", stampa=True, parte="legenda")
        assert ">Harbek</text>" not in legenda and ">HARBEK</text>" not in legenda and 'fill="#f2d06b"' in legenda
