"""La tabellina «sul dado» dei fogli combacia coi loro numeri e con le due tabelle del gioco."""
import battaglia_media as B
import serve_sul_dado as S


def test_i_fogli_hanno_la_tabellina_calcolata():
    for (n, foglio), reparti in S.FOGLI.items():
        t = next(S.ARCO.glob(f"ARC08-{n}-*.md")).read_text(encoding="utf-8")
        a, z = S.blocco_di(t, foglio)
        assert S.in_testo(t[a:z], reparti) in t[a:z], (n, foglio)


def test_le_soglie_sono_quelle_del_simulatore():
    for bonus in range(5, 30):
        for quanti, s in enumerate(S.rosso(f"rosso + {bonus}"), 1):
            assert [d for d in range(1, 21) if B.rosso(d + bonus - S.DIFESA) >= quanti] == list(range(1 if s == "sempre" else int(s), 21))
        for persi, s in enumerate(S.bianco(f"bianco + {bonus}")):
            assert [d for d in range(1, 21) if B.bianco(S.ASSALTO - d - bonus) <= persi] == list(range(1 if s == "sempre" else int(s), 21))
