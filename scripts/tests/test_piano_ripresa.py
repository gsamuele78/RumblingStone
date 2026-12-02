"""piano_ripresa.py: il registro dei punti con caselle (ADR-0161).

Ogni prova costruisce un piano finto in una cartella temporanea e chiama lo
script per processo. L'ultima classe controlla che il piano vero sia integro.
Solo `unittest` (parità dei due corridori).
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "piano_ripresa.py"


def punto(i, casella=" ", dip="—", dal="2026-12-01", misura="`true`", resp="Jfs", chiusura="fatto"):
    campi = [f"Resp: {resp}", f"Dip: {dip}"]
    if dal:
        campi.append(f"Dal: {dal}")
    righe = [f"- [{casella}] **{i}** Titolo {i}", "  - " + " · ".join(campi) + " · Fonte: prova"]
    if chiusura:
        righe.append(f"  - Chiusura: {chiusura}.")
    if misura:
        righe.append(f"  - Misura: {misura}")
    return "\n".join(righe) + "\n"


def esegui(testo, *args):
    with tempfile.TemporaryDirectory() as d:
        radice = Path(d)
        (radice / "plans").mkdir()
        (radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").write_text(testo, encoding="utf-8")
        return subprocess.run([sys.executable, str(SCRIPT), "--radice", d, "--oggi", "2026-12-02", *args],
                              capture_output=True, text=True, timeout=60)


class Forma(unittest.TestCase):
    def test_piano_integro(self):
        r = esegui("# P\n\n" + punto("R-001", "x") + "\n" + punto("R-002", " ", "R-001"), "--check")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_id_doppio(self):
        r = esegui(punto("R-001") + punto("R-001"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("id doppio", r.stdout)

    def test_dipendenza_inesistente(self):
        r = esegui(punto("R-001", dip="R-099"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("inesistente", r.stdout)

    def test_ciclo(self):
        r = esegui(punto("R-001", dip="R-002") + punto("R-002", dip="R-001"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("ciclo", r.stdout)

    def test_campo_mancante(self):
        r = esegui(punto("R-001", chiusura=""), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("manca il campo Chiusura", r.stdout)

    def test_data_non_valida(self):
        r = esegui(punto("R-001", dal="ieri"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("non è una data", r.stdout)

    def test_misura_senza_comando(self):
        r = esegui(punto("R-001", misura="si vede a occhio"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("Misura senza comando", r.stdout)

    def test_non_verificabile_basta(self):
        r = esegui(punto("R-001", misura="non verificabile: manca l'esportazione"), "--check")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_wip_superato(self):
        r = esegui(punto("R-001", "~") + punto("R-002", "~"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("WIP 2", r.stdout)

    def test_fatto_con_dipendenza_aperta(self):
        r = esegui(punto("R-001") + punto("R-002", "x", "R-001"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("non lo è", r.stdout)

    def test_nessun_punto(self):
        r = esegui("# vuoto\n", "--check")
        self.assertEqual(r.returncode, 1)


class Metriche(unittest.TestCase):
    def test_json(self):
        testo = (punto("R-001", "x") + punto("R-002", "!", dal="2026-10-01", misura="non verificabile: x")
                 + punto("R-003", " ", "R-001"))
        r = esegui(testo, "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        m = json.loads(r.stdout)["metriche"]
        self.assertEqual(m["punti"], 3)
        self.assertEqual(m["chiusi_percento"], 33.3)
        self.assertEqual(m["fermi_id"], ["R-002"])
        self.assertEqual(m["non_verificabili"], 1)
        self.assertEqual(m["oltre_30_giorni"], 1)
        self.assertEqual(m["pronti_a_partire_id"], ["R-003"])

    def test_misura_senza_check_esce_0_anche_se_rotto(self):
        r = esegui(punto("R-001", dip="R-099"))
        self.assertEqual(r.returncode, 0)
        self.assertIn("Registro rotto", r.stdout)

    def test_file_mancante_esce_2(self):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, str(SCRIPT), "--radice", d], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)


class PianoVero(unittest.TestCase):
    def test_il_piano_del_repo_e_integro(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "--check"], capture_output=True, text=True,
                           cwd=REPO, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout)



PIANO_DAG = """## 3. Ondata A · prova

- [x] **R-001** Fatto
  - Padre: A · Visto: {visto}
  - Resp: Jfs · Dip: — · Dal: 2026-11-01 · Fonte: prova
  - Chiusura: fatto.
  - Misura: `true`
- [ ] **R-002** Aperto{extra}
  - Padre: {padre}
  - Resp: Jfs · Dip: R-001 · Dal: 2026-11-01 · Fonte: prova
  - Chiusura: fatto.
  - Misura: `true`
"""


def dag(visto="#12 · abcdef1", padre="A", extra=""):
    return PIANO_DAG.format(visto=visto, padre=padre, extra=extra)


class Grafo(unittest.TestCase):
    def test_integro(self):
        self.assertEqual(esegui(dag(), "--check").returncode, 0)

    def test_visto_senza_prova(self):
        r = esegui(dag(visto="a voce"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("Visto", r.stdout)

    def test_orfano(self):
        self.assertEqual(esegui(dag(padre="Z"), "--check").returncode, 1)

    def test_ondate_calcolate(self):
        r = esegui(dag(), "--json")
        self.assertEqual(json.loads(r.stdout)["ondate"]["A"]["fatti"], 1)

    def test_mermaid(self):
        r = esegui(dag(), "--mermaid")
        self.assertIn("R001 --> R002", r.stdout)

    def test_thread_non_agganciato_e_rientro(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(["Un thread che non c'è"], f)
        r = esegui(dag(), "--check", "--thread", f.name)
        self.assertEqual(r.returncode, 1)
        r = esegui(dag(), "--rientro", "--thread", f.name)
        self.assertIn("Thread: Un thread che non c'è", r.stdout)

    def test_thread_non_elenco_di_stringhe_esce_2(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump([{"titolo": "a"}], f)
        r = esegui(dag(), "--check", "--thread", f.name)
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)

    def test_check_con_mermaid_o_rientro_esce_1_se_rotto(self):
        for flag in ("--mermaid", "--rientro"):
            self.assertEqual(esegui(dag(padre="Z"), "--check", flag).returncode, 1, flag)
            self.assertEqual(esegui(dag(), "--check", flag).returncode, 0, flag)

    def test_ordine_elenca_pronti_e_bloccati(self):
        r = esegui(dag(extra="\n" + punto("R-003", dip="R-009")), "--ordine")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Pronti a partire", r.stdout)
        self.assertIn("Bloccati da una dipendenza", r.stdout)

    def test_ordine_check_esce_1_se_rotto(self):
        self.assertEqual(esegui(dag(padre="Z"), "--ordine", "--check").returncode, 1)

    def test_rientro_card_mancante(self):
        r = esegui(dag(extra="\n" + punto("R-004", casella="!", resp="Jfs").replace("Resp: Jfs", "Padre: A · Resp: Jfs")), "--rientro")
        self.assertIn("R-004 attende Jfs e non ha una card", r.stdout)
        r = esegui(dag(extra="\n" + punto("R-004", casella="!", resp="Jfs").replace("Resp: Jfs", "Padre: A · Resp: Jfs").replace("Fonte: prova", "Card: cmsg_x · Fonte: prova")), "--rientro")
        self.assertNotIn("non ha una card", r.stdout)


if __name__ == "__main__":
    unittest.main()
