"""R-292 lotto 12: l'audit di usabilita' dei plugin e' un conto riproducibile."""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CARTELLA = ROOT / "plans" / "esperimenti" / "r292-audit-usabilita"


def _audit():
    spec = importlib.util.spec_from_file_location("audit_usabilita", CARTELLA / "audit_usabilita.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Audit(unittest.TestCase):
    def test_ogni_capacita_del_catalogo_ha_un_pubblico(self):
        a = _audit()
        self.assertEqual(a.sintesi(a.quadro())["non_classificate"], [])

    def test_il_file_dell_audit_esiste_e_dice_la_sintesi_giusta(self):
        """Non si pretende l'uguaglianza riga per riga (un altro nodo puo' aggiungere uno strumento): la sintesi si'."""
        a = _audit()
        t = (CARTELLA / "AUDIT-USABILITA.md").read_text(encoding="utf-8")
        s = a.sintesi(a.quadro())
        self.assertIn("## Quadro per capacità", t)
        self.assertLessEqual(len(s["senza_lettore"]), 12, "una capacita' nuova senza lettore: va nel piano o va letta")

    def test_i_lettori_noti(self):
        a = _audit()
        r = {x["capacita"]: x for x in a.quadro()["righe"]}
        self.assertTrue(r["creature.costruzione"]["strumenti"])
        self.assertIn("dmcore/statblock.py", r["statblocco.taglie"]["moduli"])

    def test_le_capacita_senza_lettore_sono_dichiarate_nel_nodo(self):
        """Se una capacita' nuova arriva senza lettore, il piano la deve nominare: questo test lo ricorda."""
        a = _audit()
        piano = (ROOT / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").read_text(encoding="utf-8")
        self.assertIn("lotto 12", piano.lower())
        self.assertGreaterEqual(a.sintesi(a.quadro())["con_lettore"], 28)

    def test_senza_lettore_zero(self):
        """R-297: nessuna capacita' con dati resta senza lettore (strumento del manifest o modulo del codice)."""
        a = _audit()
        s = a.sintesi(a.quadro())
        self.assertEqual(s["senza_lettore"], [], "una capacita' con dati senza lettore: leggerla (dm.py regola) o dichiararla")
        self.assertEqual(s["con_lettore"], s["con_dati"])

    def test_il_testo_dell_audit_senza_lettori_mancanti_non_parla_di_mancanze(self):
        a = _audit()
        q = a.quadro()
        t = a.testo(q)
        self.assertNotIn("Mancano tre cose", t)
        self.assertNotIn("Le 0 capacità", t)
        self.assertIn("Senza nessuno: 0", t)

    def test_il_file_dell_audit_su_disco_e_quello_della_misura(self):
        a = _audit()
        t = (CARTELLA / "AUDIT-USABILITA.md").read_text(encoding="utf-8")
        self.assertEqual(t, a.testo(a.quadro()), "rigenera: audit_usabilita.py --scrivi")

    def test_sintesi_su_un_quadro_sintetico(self):
        a = _audit()
        q = {"righe": [
            {"capacita": "x.a", "pubblico": "DM", "modi": {"dnd35": "dati", "pf1e": "non_supportato"}, "strumenti": [], "moduli": []},
            {"capacita": "x.b", "pubblico": "PG", "modi": {"dnd35": "dati", "pf1e": "dati"}, "strumenti": ["t"], "moduli": []},
            {"capacita": "x.c", "pubblico": "?", "modi": {"dnd35": "dati", "pf1e": "dati"}, "strumenti": [], "moduli": ["m.py"]},
        ]}
        s = a.sintesi(q)
        self.assertEqual((s["con_lettore"], s["senza_lettore"], s["asimmetriche"], s["non_classificate"]),
                         (2, ["x.a"], ["x.a"], ["x.c"]))


if __name__ == "__main__":
    unittest.main()
