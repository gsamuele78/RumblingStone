"""R-274: lo schema dello stato di una scena e il suo verificatore."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import compile_map_json as cmj  # noqa: E402
import export_uvtt  # noqa: E402
import render_map_svg  # noqa: E402
import stato_scena  # noqa: E402

REPO = SCRIPTS.parent
ESEMPIO = SCRIPTS / "schemas" / "esempi" / "stato_scena.json"
HAMMERFIST = sorted((REPO / "08_La Battaglia Di Hammerfist/Mappe/fortezza-json").glob("*.json"))

# 7×5: un muro verticale in colonna 3 con un varco in basso (riga 4) e una stanza
# chiusa nell'angolo in alto a destra.
SPEC = {
    "title": "Prova", "map_size": [7, 5], "base_terrain": "🟩",
    "structures": [
        {"type": "🏰", "line": [[3, 0], [3, 3]]},
        {"type": "🏰", "line": [[5, 0], [5, 1], [6, 1]]},
    ],
}


def token(ident, cella, **altro):
    return {"id": ident, "nome": ident, "fazione": "PG", "cella": cella, **altro}


def stato(*tokens, **altro):
    return {"mappa": "m.json", "fase": "prova", "ingressi": [[0, 0]], "token": list(tokens), **altro}


def verifica(s, spec=SPEC):
    return stato_scena.verifica(s, stato_scena.Mappa(spec))


def test_esempio_del_repo_passa_con_check(capsys):
    assert stato_scena.main(["--check"]) == 0
    assert "✓" in capsys.readouterr().out


def test_stato_sano_senza_rilievi():
    assert verifica(stato(token("a", [1, 1]), token("b", [4, 4]))) == ([], [])


@pytest.mark.parametrize("cella, parola", [
    ([7, 0], "fuori dalla mappa"),
    ([0, 5], "fuori dalla mappa"),
    ([3, 1], "dentro un ostacolo"),
])
def test_rifiuti_di_una_cella(cella, parola):
    errori, _ = verifica(stato(token("a", cella)))
    assert len(errori) == 1 and parola in errori[0]


def test_rifiuti_sovrapposizione_e_id_ripetuto():
    errori, _ = verifica(stato(token("a", [1, 1]), token("b", [1, 1])))
    assert len(errori) == 1 and "sovrapposto a «a»" in errori[0]
    errori, _ = verifica(stato(token("a", [1, 1]), token("a", [2, 2])))
    assert len(errori) == 1 and "id ripetuto" in errori[0]


@pytest.mark.parametrize("rotto", [
    {"cella": [-1, 0]}, {"cella": [1.5, 0]}, {"cella": [1.0, 0]}, {"cella": [1]}, {"pf": 3},
    {"quota_m": 10**400},
    {"iniziativa": {"risultato": 10}},
])
def test_rifiuti_ostili_dallo_schema(rotto):
    s = stato(token("a", [1, 1]))
    s["token"][0].update(rotto)
    assert stato_scena.errori_schema(s)


@pytest.mark.parametrize("campo", ["mappa", "fase", "ingressi", "token"])
def test_rifiuti_campo_mancante(campo):
    s = stato(token("a", [1, 1]))
    del s[campo]
    assert stato_scena.errori_schema(s)


def test_rifiuti_mappa_fuori_dalla_radice(tmp_path):
    """Il contratto fuori radice è valido: lo ferma solo il confinamento."""
    radice = tmp_path / "radice"
    radice.mkdir()
    fuori = tmp_path / "fuori.json"
    fuori.write_text(json.dumps(SPEC), encoding="utf-8")
    for riferimento in ("../fuori.json", str(fuori)):
        with pytest.raises(stato_scena.Illeggibile, match="esce dalla radice"):
            stato_scena.carica_mappa(riferimento, radice)
    (radice / "dentro.json").write_text(json.dumps(SPEC), encoding="utf-8")
    assert stato_scena.carica_mappa("dentro.json", radice).colonne == 7


@pytest.mark.parametrize("riferimento", ["non-esiste.json", "a\x00b"])
def test_rifiuti_mappa_assente_o_illeggibile(tmp_path, riferimento):
    with pytest.raises(stato_scena.Illeggibile):
        stato_scena.carica_mappa(riferimento, tmp_path)


@pytest.mark.parametrize("rotto", [
    {"structures": [1]}, {"regions": "x"}, {"lights": [1]}, {"hazards": [None]},
    {"units": [1]}, {"deroghe": 1}, {"units_in": "meters", "structures": [1]},
])
def test_rifiuti_contratto_ostile(rotto):
    with pytest.raises(stato_scena.Illeggibile):
        stato_scena.Mappa({**SPEC, **rotto})


@pytest.mark.parametrize("testo", ["[" * 100000, '{"round": NaN}', '{"round": Infinity}'])
def test_rifiuti_json_ostile(tmp_path, testo):
    file = tmp_path / "s.json"
    file.write_text(testo, encoding="utf-8")
    assert stato_scena.main([str(file)]) == 2


def test_rifiuti_un_file_rotto_non_ferma_gli_altri(tmp_path, capsys):
    rotto = tmp_path / "rotto.json"
    rotto.write_text("{", encoding="utf-8")
    assert stato_scena.main([str(rotto), str(ESEMPIO)]) == 2
    assert f"✓ {ESEMPIO}" in capsys.readouterr().out


def test_rifiuti_check_senza_esempi(tmp_path, monkeypatch):
    monkeypatch.setattr(stato_scena, "ESEMPI", tmp_path)
    assert stato_scena.main(["--check"]) == 1


def test_rifiuti_stato_illeggibile_esce_2(tmp_path, capsys):
    rotto = tmp_path / "rotto.json"
    rotto.write_text("{", encoding="utf-8")
    assert stato_scena.main([str(rotto)]) == 2


def test_raggiungibilita_stanza_chiusa():
    errori, _ = verifica(stato(token("chiuso", [6, 0])))
    assert errori == ["token «chiuso»: nessun ingresso raggiunge la cella [6, 0]"]


def test_raggiungibilita_dal_varco_e_da_un_secondo_ingresso():
    assert verifica(stato(token("a", [6, 4])))[0] == []
    assert verifica(stato(token("chiuso", [6, 0]), ingressi=[[0, 0], [6, 0]]))[0] == []


@pytest.mark.parametrize("ingresso, parola", [([9, 9], "fuori dalla mappa"), ([3, 0], "ostacolo")])
def test_raggiungibilita_ingresso_rifiutato(ingresso, parola):
    errori, _ = verifica(stato(token("a", [1, 1]), ingressi=[[0, 0], ingresso]))
    assert len(errori) == 1 and errori[0].startswith("ingresso") and parola in errori[0]


def test_raggiungibilita_vale_ogni_ingresso_non_solo_l_ultimo():
    s = stato(token("a", [1, 1]), token("chiuso", [6, 0]), ingressi=[[6, 0], [0, 0]])
    s["token"][1]["cella"] = [6, 0]
    assert verifica(s)[0] == []
    s["ingressi"].reverse()
    assert verifica(s)[0] == []


def test_raggiungibilita_dalla_grata_si_vede():
    spec = {**SPEC, "structures": [{"type": "🥅", "line": [[2, 0], [2, 4]]}]}
    assert stato_scena.Mappa(spec).vista([0, 2], [4, 2])


def test_raggiungibilita_ingresso_nel_muro():
    errori, _ = verifica(stato(token("a", [1, 1]), ingressi=[[3, 0]]))
    assert errori == ["ingresso [3, 0]: dentro un ostacolo (🏰)"]


def test_raggiungibilita_porta_aperta_per_il_passo_chiusa_per_la_vista():
    spec = copy.deepcopy(SPEC)
    spec["structures"] = [{"type": "🏰", "line": [[3, 0], [3, 4]]}, {"type": "🚪", "at": [3, 2]}]
    mappa = stato_scena.Mappa(spec)
    assert stato_scena.verifica(stato(token("a", [6, 2])), mappa)[0] == []
    assert not mappa.vista([1, 2], [5, 2])


def test_raggiungibilita_vista_bloccata_e_libera():
    mappa = stato_scena.Mappa(SPEC)
    assert not mappa.vista([1, 1], [4, 1])
    assert mappa.vista([1, 4], [6, 4])
    assert mappa.vista([0, 0], [2, 3])


def test_raggiungibilita_vista_nello_spigolo():
    """Sullo spigolo la vista passa fra un muro e un vuoto, non fra due muri."""
    base = {"title": "Spigolo", "map_size": [3, 3], "base_terrain": "🟩"}
    uno = stato_scena.Mappa({**base, "structures": [{"type": "🏰", "at": [1, 0]}]})
    due = stato_scena.Mappa({**base, "structures": [{"type": "🏰", "at": [1, 0]},
                                                    {"type": "🏰", "at": [0, 1]}]})
    assert uno.vista([0, 0], [1, 1])
    assert not due.vista([0, 0], [1, 1])


def test_raggiungibilita_vista_e_simmetrica():
    mappa = stato_scena.Mappa(SPEC)
    celle = [(x, y) for x in range(7) for y in range(5)]
    assert all(mappa.vista(a, b) == mappa.vista(b, a) for a in celle for b in celle if a != b)


def test_raggiungibilita_vista_da_riga_di_comando(capsys):
    assert stato_scena.main([str(ESEMPIO), "--vista", "thorik", "tordek"]) == 0
    assert "vista thorik → tordek: libera" in capsys.readouterr().out
    assert stato_scena.main([str(ESEMPIO), "--vista", "thorik", "nessuno"]) == 2


@pytest.mark.parametrize("dimensioni, errore", [
    ((700, 500), False), ((714, 500), False), ((716, 500), True), ((700, 800), True),
])
def test_quadratura(dimensioni, errore):
    assert bool(stato_scena.errore_cella(*dimensioni, stato_scena.Mappa(SPEC))) is errore


def test_quadratura_da_immagine(tmp_path, capsys):
    from PIL import Image

    s = json.loads(ESEMPIO.read_text(encoding="utf-8"))
    file = tmp_path / "s.json"
    file.write_text(json.dumps(s), encoding="utf-8")
    buona, storta = tmp_path / "q.png", tmp_path / "r.png"
    Image.new("L", (330, 330)).save(buona)
    Image.new("L", (330, 400)).save(storta)
    assert stato_scena.main([str(file), "--immagine", str(buona)]) == 0
    assert stato_scena.main([str(file), "--immagine", str(storta)]) == 1
    assert "non quadrata" in capsys.readouterr().out
    assert stato_scena.main([str(file), "--immagine", str(file)]) == 2
    altro = tmp_path / "g.gif"
    Image.new("L", (330, 330)).save(altro)
    assert stato_scena.main([str(file), "--immagine", str(altro)]) == 2


def test_quadratura_immagine_enorme(tmp_path, monkeypatch):
    from PIL import Image

    file = tmp_path / "g.png"
    Image.new("1", (100, 100)).save(file)
    monkeypatch.setattr(Image, "MAX_IMAGE_PIXELS", 100)
    assert stato_scena.main([str(ESEMPIO), "--immagine", str(file)]) == 2


@pytest.mark.parametrize("testo, atteso", [
    ("12 m ; s.l.m.", 12.0), ("12,5 metri", 12.5), ("−3 m", -3.0), ("+4 m ; sul canale", 4.0),
    ("40 piedi", None), ("40 ft", None), ("in alto", None), (None, None),
])
def test_quota_lettura(testo, atteso):
    assert stato_scena.quota_in_metri(testo) == atteso


def test_quota_fuori_tolleranza_e_errore():
    spec = {**SPEC, "quota": "12 m ; s.l.m."}
    assert verifica(stato(token("a", [1, 1], quota_m=12.5)), spec) == ([], [])
    assert verifica(stato(token("a", [1, 1], quota_m=11.5)), spec) == ([], [])
    assert verifica(stato(token("a", [1, 1], quota_m=11.4)), spec)[0]
    errori, _ = verifica(stato(token("a", [1, 1], quota_m=12.6)), spec)
    assert len(errori) == 1 and "quota 12.6 m" in errori[0]


@pytest.mark.parametrize("quota", [None, "40 piedi ; s.l.m."])
def test_quota_illeggibile_e_avviso(quota):
    spec = {**SPEC, **({"quota": quota} if quota else {})}
    errori, avvisi = verifica(stato(token("a", [1, 1], quota_m=3)), spec)
    assert errori == [] and len(avvisi) == 1 and "non confrontata per a" in avvisi[0]


def test_uvtt_coordinate_coincidono_con_export():
    """La cella di un token e quella di una luce del contratto danno lo stesso punto UVTT."""
    spec = {**SPEC, "lights": [{"at": [2, 3]}]}
    griglia = cmj.paint(spec, 7, 5)
    master = cmj.emit_master(spec, griglia)
    mappa_md = render_map_svg.extract_maps(master)[0]
    uvtt = export_uvtt.build_uvtt(mappa_md, 100, explicit_lights=spec["lights"])
    assert uvtt["lights"][0]["position"] == stato_scena.centro_uvtt([2, 3])
    assert uvtt["resolution"]["map_size"] == {"x": 7, "y": 5}


@pytest.mark.parametrize("contratto", HAMMERFIST, ids=lambda p: p.stem)
def test_uvtt_coordinate_e_muri_del_master_compilato(contratto):
    """La griglia del verificatore ha i muri che l'export UVTT vede nel master."""
    spec = cmj.normalize_units(json.loads(contratto.read_text(encoding="utf-8")))
    colonne, righe = cmj.validate(spec)
    master = cmj.emit_master({**spec, "units": []}, cmj.paint({**spec, "units": []}, colonne, righe))
    matrice = export_uvtt._grid_matrix(render_map_svg.extract_maps(master)[0])
    attesi = {(x, y) for y, riga in enumerate(matrice) for x, c in enumerate(riga)
              if c.replace("️", "") in {s.replace("️", "") for s in
                                             (export_uvtt.WALL_SYMS | export_uvtt.DOOR_SYMS) - {"🥅"}}}
    assert stato_scena.Mappa(json.loads(contratto.read_text(encoding="utf-8"))).opache == attesi


def test_contratti_hammerfist_si_caricano():
    assert len(HAMMERFIST) == 12
    for contratto in HAMMERFIST:
        mappa = stato_scena.carica_mappa(str(contratto.relative_to(REPO)))
        assert mappa.colonne > 0 and mappa.componenti()
