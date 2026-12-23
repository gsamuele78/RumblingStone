"""Un titolo dentro una citazione non si stampa coi cancelletti (R-355)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from export_booklet_typst import md_to_typ  # noqa: E402


def test_titolo_citato_resta_nel_riquadro_senza_cancelletti():
    fuori = md_to_typ("> ### ✅ CANONE GIOCATO\n> Il party è entrato.\n")
    assert "\\#" not in fuori and "###" not in fuori
    assert "CANONE GIOCATO" in fuori and "Il party è entrato." in fuori
    assert fuori.lstrip().startswith("#nota[")
    assert "\n= " not in fuori and "\n=== " not in fuori


def test_il_neretto_dentro_il_titolo_non_si_annida():
    fuori = md_to_typ("> ##### Il banco di **Gunnvor**\n> Vende.\n")
    assert "**" not in fuori and "Gunnvor" in fuori


def test_una_citazione_senza_titoli_non_cambia():
    assert md_to_typ("> una riga\n> e la sua coda\n").count("#nota[") == 1


def test_un_titolo_di_quinto_e_sesto_livello_e_un_titolo():
    fuori = md_to_typ("##### Il banco\n\n###### Testimoni\n")
    assert "\\#" not in fuori and "===== Il banco" in fuori and "====== Testimoni" in fuori
