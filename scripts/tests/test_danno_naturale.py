"""R-219: il dado degli attacchi naturali dalla creatura base nominata dal titolo (ADR-0126, residuo 2)."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import verifica_scheda as V  # noqa: E402

SCHEDA = """# {titolo}
**Faction**: prova | **CR**: 5

```statblocco
gs: 5
tipo: {tipo}
ca: 17
ca-dettaglio: ({ca})
pf: 40
pf-dado: {dadi}
ts: Temp +6, Rifl +2, Vol +2
attributi: For 21 Des 10 Cos 15 Int 6 Sag 10 Car 7
attacchi:
  - {attacco}
```
"""


def danno(**campi) -> "tuple[list[dict], list[dict]]":
    dati = dict(titolo="Bebilith (guardiano) [TRANSCRIBED — SRD]", tipo="Huge outsider, CE",
                ca="-2 taglia, +1 Des, +13 naturale", dadi="12d8+60", attacco="Mischia morso +17 (2d6+8)")
    dati.update(campi)
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "prova.md"
        p.write_text(SCHEDA.format(**dati), encoding="utf-8")
        return V.danno(p)


class TestDannoNaturaleDalTitolo(unittest.TestCase):
    def test_il_nome_del_titolo(self):
        self.assertEqual(V._nome_del_titolo("# Bebilith (guardiano) [SRD]\n"), "bebilith")
        self.assertEqual(V._nome_del_titolo("# Ogre Skullcrusher [TRANSCRIBED — web]\n"), "ogre skullcrusher")
        self.assertEqual(V._nome_del_titolo("# Phantom Fungus [SRD]\n"), "phantom fungus")

    def test_il_titolo_con_il_nome_della_creatura_da_la_base(self):
        viol, nv = danno()
        self.assertEqual(([x["regola"] for x in viol], [x["testo"] for x in nv]), ([], []))

    def test_un_dado_sbagliato_diventa_uno_scarto(self):
        viol, _ = danno(attacco="Mischia morso +17 (1d4+8)")
        self.assertEqual([(x["regola"], x["ha"]) for x in viol], [("numero.danno.dado", "1d4")])

    def test_un_titolo_che_contiene_il_nome_non_basta(self):
        _, nv = danno(titolo="Bebilith Skullcrusher [TRANSCRIBED — web]")
        self.assertIn("il dado viene dalla creatura", nv[0]["testo"])

    def test_la_taglia_diversa_resta_dubbio(self):
        _, nv = danno(tipo="Large outsider, CE")
        self.assertTrue(nv)


class TestFormaSelvatica(unittest.TestCase):
    """La forma selvatica del druido dà il dado dell'animale (SRD 3.5, Druid, Wild Shape)."""
    FORMA = dict(titolo="Orso druidico", tipo="Large animal (forma selvatica: orso bruno), Druido 10",
                 ca="-1 taglia, +5 naturale", dadi="10d8+40")

    def test_il_dado_giusto_passa(self):
        viol, nv = danno(attacco="Mischia 2 artigli +14 (1d8+8) e morso +9 (2d6+4)", **self.FORMA)
        self.assertEqual(([x["regola"] for x in viol], nv), ([], []))

    def test_il_dado_sbagliato_e_uno_scarto(self):
        viol, _ = danno(attacco="Mischia morso +14 (1d6+8)", **self.FORMA)
        self.assertEqual([x["regola"] for x in viol], ["numero.danno.dado"])

    def test_una_forma_sconosciuta_resta_non_verificabile(self):
        _, nv = danno(attacco="Mischia morso +14 (2d6+8)", **dict(self.FORMA, tipo="Large animal (forma selvatica: grifone rosa), Druido 10"))
        self.assertIn("il dado viene dalla creatura", nv[0]["testo"])

    def test_una_taglia_diversa_resta_non_verificabile(self):
        _, nv = danno(attacco="Mischia morso +14 (2d6+8)", **dict(self.FORMA, tipo="Medium animal (forma selvatica: orso bruno), Druido 10"))
        self.assertTrue(nv)

    def test_sotto_il_livello_minimo_per_la_taglia_resta_non_verificabile(self):
        """Large dall'8° livello da druido (SRD 3.5): a Druido 7 la forma non è legale e non si legge."""
        att = "Mischia morso +14 (2d6+8)"
        _, nv = danno(attacco=att, **dict(self.FORMA, tipo="Large animal (forma selvatica: orso bruno), Druido 7"))
        self.assertTrue(nv)
        viol, nv = danno(attacco=att, **dict(self.FORMA, tipo="Large animal (forma selvatica: orso bruno), Druido 8"))
        self.assertEqual((viol, nv), ([], []))

    def test_i_dv_della_forma_non_superano_il_livello_da_druido(self):
        """Dire bear: Large, 12 DV. A Druido 8 la taglia c'è ma i dadi vita no (SRD 3.5, Wild Shape)."""
        att = "Mischia morso +14 (2d8+8)"
        _, nv = danno(attacco=att, **dict(self.FORMA, tipo="Large animal (forma selvatica: dire bear), Druido 8"))
        self.assertTrue(nv)
        viol, nv = danno(attacco=att, **dict(self.FORMA, tipo="Large animal (forma selvatica: dire bear), Druido 12"))
        self.assertEqual((viol, nv), ([], []))

    def test_senza_livello_da_druido_resta_non_verificabile(self):
        _, nv = danno(attacco="Mischia morso +14 (2d6+8)",
                      **dict(self.FORMA, tipo="Large animal (forma selvatica: orso bruno)"))
        self.assertTrue(nv)

    def test_la_forma_vince_sul_titolo_col_nome_della_creatura(self):
        viol, nv = danno(attacco="Mischia morso +14 (2d6+8)", **dict(self.FORMA, titolo="Brown Bear [SRD]"))
        self.assertEqual(([x["regola"] for x in viol], nv), ([], []))

    def test_la_forma_non_diventa_la_base_dei_dv_e_del_gs(self):
        """Il druido in forma d'orso non ha i 6 DV razziali dell'orso: solo i dadi degli attacchi si leggono."""
        import io, contextlib
        import conformita_statblocchi as C
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "prova.md"
            p.write_text(SCHEDA.format(**dict(titolo="Orso druidico", tipo=self.FORMA["tipo"], ca=self.FORMA["ca"],
                                              dadi="10d8+2d12", attacco="Mischia morso +14 (2d6+8)")), encoding="utf-8")
            testo = p.read_text(encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()):
                sb = list(C._recinti_del_master(testo))[0]["sb"]
            self.assertIsNone(V._base_del_blocco(testo, sb, True, "dnd35", dal_titolo=True))
            self.assertIsNotNone(V._forma_selvatica(sb, "dnd35"))


if __name__ == "__main__":
    unittest.main()
