"""misura_fregio e misura_carattere: la formula del contrasto, gli intervalli e una linguetta disegnata a mano."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

pymupdf = pytest.importorskip("pymupdf")

import misura_carattere  # noqa: E402
import misura_fregio  # noqa: E402


def test_contrasto_nero_su_bianco_e_21():
    assert round(misura_fregio.contrasto((0, 0, 0), (1, 1, 1)), 1) == 21.0


def test_contrasto_e_simmetrico():
    a, b = (0.5, 0.3, 0.1), (0.96, 0.94, 0.88)
    assert misura_fregio.contrasto(a, b) == misura_fregio.contrasto(b, a)


def test_intervalli():
    assert list(misura_fregio._intervallo("21-23")) == [21, 22, 23]
    assert misura_fregio._intervallo(None) is None
    assert misura_carattere._intervallo("21-22,30") == [21, 22, 30]


def _pdf(tmp_path: Path, nome: str, con_linguetta: bool, testo: str = "corpo uguale") -> Path:
    doc = pymupdf.open()
    for _ in range(2):
        p = doc.new_page(width=595, height=842)
        p.insert_text((60, 100), testo, fontsize=10)
        if con_linguetta:
            p.draw_rect(pymupdf.Rect(561, 0, 580, 300), color=None, fill=(0.49, 0.17, 0.12))
    out = tmp_path / nome
    doc.save(out)
    return out


def test_linguetta_a_destra_misurata(tmp_path):
    r = misura_fregio.misura(_pdf(tmp_path, "n.pdf", True), "nostro", None, None)
    assert r["pagine_destre_con_fregio"] == 2 and r["pagine_sinistre_con_fregio"] == 0
    assert r["distanza_bordo_mm"] == pytest.approx(15 / (72 / 25.4), abs=0.2)
    assert r["posizione_costante"] is True


def test_corpo_uguale_a_main_e_corpo_cambiato(tmp_path):
    base = _pdf(tmp_path, "b.pdf", False)
    r = misura_fregio.misura(_pdf(tmp_path, "n.pdf", True), "nostro", base, None)
    assert r["testo_orizzontale_uguale"] is True
    r = misura_fregio.misura(_pdf(tmp_path, "m.pdf", True, testo="un altro corpo"), "nostro", base, None)
    assert r["testo_orizzontale_uguale"] is False
    assert r["pagine_con_testo_orizzontale_diverso"] == 2


def test_check_esce_1_se_il_corpo_cambia(tmp_path):
    base = _pdf(tmp_path, "b.pdf", False)
    mod = _pdf(tmp_path, "m.pdf", True, testo="altro")
    assert misura_fregio.main([str(mod), "--base", str(base), "--check"]) == 1
    ok = _pdf(tmp_path, "ok.pdf", True)
    assert misura_fregio.main([str(ok), "--base", str(base), "--check"]) == 0


def _pdf_con_testo(tmp_path: Path) -> Path:
    """Due pagine di testo corrente in EB Garamond, a una colonna stretta, per misurare il carattere."""
    font = Path(__file__).resolve().parents[1] / "fonts" / "EBGaramond[wght].ttf"
    doc = pymupdf.open()
    riga = "il vecchio nano batteva il ferro nella forgia mentre la brace saliva piano nel buio"
    for _ in range(2):
        p = doc.new_page(width=595, height=842)
        p.insert_font(fontname="eb", fontfile=str(font))
        for k in range(30):
            p.insert_text((60, 80 + k * 13), riga, fontname="eb", fontsize=10)
    out = tmp_path / "t.pdf"
    doc.save(out)
    return out


def test_carattere_misura_corpo_interlinea_e_x(tmp_path):
    pytest.importorskip("numpy")
    r = misura_carattere.misura(_pdf_con_testo(tmp_path), [1, 2], campione=10)
    assert r["corpo_pt"] == 10.0
    assert r["interlinea"] == pytest.approx(1.3, abs=0.01)
    assert 0.3 < r["x_height_em"] < 0.5
    assert r["contrasto_wcag"] > 7
    assert r["angolo_gradi_a_40cm"] > 0
    assert misura_carattere.main([str(_pdf_con_testo(tmp_path)), "--pagine", "1-2", "--json"]) == 0
