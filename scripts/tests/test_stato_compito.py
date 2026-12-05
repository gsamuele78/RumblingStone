"""stato_compito.py: la percentuale del nodo si calcola e il blocco Stato non si aggira (R-160).

Le prove di mutazione provano a eludere la regola: blocco vuoto, percentuale inventata,
nodo sbagliato, blocco mancante, turno che lavora senza dichiarare. Solo `unittest`.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "stato_compito.py"
sys.path.insert(0, str(REPO / "scripts"))
import stato_compito as sc  # noqa: E402

PIANO = """# Piano

- [~] **R-900** Nodo di prova
  - Resp: Jfs · Dip: — · Dal: 2026-12-05 · Fonte: prova
  - Criteri:
    - [x] il primo è spuntato · `true`
    - [x] il secondo è spuntato ma il comando fallisce · `false`
    - [ ] il terzo no
    - [x] il quarto senza comando
  - Chiusura: fatto.
  - Misura: `true`
- [ ] **R-901** Senza criteri
  - Resp: Jfs · Dip: — · Dal: 2026-12-05 · Fonte: prova
  - Chiusura: fatto.
  - Misura: `true`
"""

BUONO = dict(fatto="scritto il calcolo e i test", in_corso="l'hook Stop", resta="la CI e la documentazione",
             bloccato="niente")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        (self.d / "piano.md").write_text(PIANO, encoding="utf-8")
        self.reg = self.d / "reg.jsonl"
        self.env = {**os.environ, "STATO_COMPITO_REGISTRO": str(self.reg), "CLAUDE_CODE_SESSION_ID": "sess-prova"}

    def tearDown(self):
        self.tmp.cleanup()

    def run_(self, *args, stdin=""):
        return subprocess.run([sys.executable, str(SCRIPT), "--piano", str(self.d / "piano.md"), *args],
                              capture_output=True, text=True, env=self.env, input=stdin, cwd=self.d)

    def dichiara(self, nodo="R-900", **kw):
        c = {**BUONO, **kw}
        extra = ["--percento", str(c.pop("percento"))] if "percento" in c else []
        return self.run_("dichiara", nodo, "--fatto", c["fatto"], "--in-corso", c["in_corso"], "--resta", c["resta"],
                         "--bloccato", c["bloccato"], *extra)


class Calcolo(Base):
    def test_caselle_senza_esecuzione(self):
        x = sc.calcola(PIANO, "R-900")
        self.assertEqual((x["fatti"], x["totale"], x["percento"], x["dichiarati"]), (3, 4, 75, 1))

    def test_esecuzione_vince_sulla_casella(self):
        x = sc.calcola(PIANO, "R-900", esegui=True, cwd=self.d)
        self.assertEqual((x["fatti"], x["percento"]), (2, 50))
        self.assertEqual(len(x["falliti"]), 1)

    def test_nodo_senza_criteri_non_calcolabile(self):
        x = sc.calcola(PIANO, "R-901")
        self.assertTrue(x["esiste"])
        self.assertIsNone(x["percento"])

    def test_nodo_inesistente(self):
        self.assertFalse(sc.calcola(PIANO, "R-999")["esiste"])

    def test_i_criteri_non_rompono_il_lettore_del_piano(self):
        import piano_ripresa as pr
        punti = pr.leggi(PIANO)
        self.assertEqual([p["id"] for p in punti], ["R-900", "R-901"])
        self.assertEqual(punti[0]["campi"]["Misura"], "`true`")


class Dichiara(Base):
    def test_blocco_e_registro(self):
        r = self.dichiara()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Stato: R-900 · 75% (3/4 criteri)", r.stdout)
        voce = json.loads(self.reg.read_text().splitlines()[-1])
        self.assertEqual((voce["evento"], voce["percento"], voce["sessione"]), ("stato", 75, "sess-prova"))

    # mutazioni: ogni prova è un modo di aggirare la regola
    def test_campi_vuoti_rifiutati(self):
        for k in ("fatto", "in_corso", "resta"):
            self.assertEqual(self.dichiara(**{k: "…"}).returncode, 1, k)

    def test_percentuale_inventata_rifiutata(self):
        r = self.dichiara(percento=90)
        self.assertEqual(r.returncode, 1)
        self.assertIn("non si scrive a mano", r.stderr)
        self.assertEqual(json.loads(self.reg.read_text().splitlines()[-1])["evento"], "scarto")

    def test_percentuale_giusta_accettata(self):
        self.assertEqual(self.dichiara(percento=75).returncode, 0)

    def test_resta_niente_sotto_cento_rifiutato(self):
        self.assertEqual(self.dichiara(resta="niente").returncode, 1)

    def test_nodo_inesistente_rifiutato(self):
        self.assertEqual(self.dichiara(nodo="R-999").returncode, 1)

    def test_bloccato_vuoto_rifiutato(self):
        self.assertEqual(self.dichiara(bloccato=" ").returncode, 1)


class Verifica(Base):
    def corpo(self, stato, nodo="R-900"):
        return f"Riassunto.\n\nNodo: {nodo}\nChiude: no\n\n{stato}\n"

    def blocco(self, testa="Stato: R-900 · 75% (3/4 criteri)", **kw):
        c = {**BUONO, **kw}
        return (f"{testa}\n- Fatto: {c['fatto']}\n- In lavorazione: {c['in_corso']}\n- Resta: {c['resta']}\n"
                f"- Bloccato su: {c['bloccato']}")

    def test_valido(self):
        self.assertEqual(sc.verifica_testo(self.corpo(self.blocco()), PIANO), [])

    def test_blocco_mancante(self):
        self.assertTrue(sc.verifica_testo("Nodo: R-900\n", PIANO))

    def test_blocco_vuoto(self):
        e = sc.verifica_testo(self.corpo(self.blocco(fatto="", in_corso="tbd")), PIANO)
        self.assertGreaterEqual(len(e), 2)

    def test_percentuale_inventata(self):
        e = sc.verifica_testo(self.corpo(self.blocco("Stato: R-900 · 100% (4/4 criteri)")), PIANO)
        self.assertTrue(any("calcolata 75%" in x for x in e))

    def test_percentuale_calcolata_eseguendo(self):
        e = sc.verifica_testo(self.corpo(self.blocco()), PIANO, esegui=True, cwd=self.d)
        self.assertTrue(any("calcolata 50%" in x for x in e))

    def test_nodo_sbagliato(self):
        e = sc.verifica_testo(self.corpo(self.blocco(), nodo="R-901"), PIANO)
        self.assertTrue(any("dichiara «Nodo: R-901»" in x for x in e))

    def test_nodo_senza_criteri_esige_criteri(self):
        b = self.blocco("Stato: R-901 · non calcolabile")
        self.assertTrue(sc.verifica_testo(self.corpo(b, "R-901"), PIANO))
        self.assertEqual(sc.verifica_testo(self.corpo(b, "R-901"), PIANO, esigi_criteri=False), [])

    def test_cli(self):
        (self.d / "c.md").write_text(self.corpo(self.blocco()), encoding="utf-8")
        self.assertEqual(self.run_("verifica", str(self.d / "c.md")).returncode, 0)
        (self.d / "c.md").write_text("Nodo: R-900\n", encoding="utf-8")
        self.assertEqual(self.run_("verifica", str(self.d / "c.md")).returncode, 1)


def trascrizione(d: Path, usi: list, nome="t.jsonl", testo_finale="") -> Path:
    righe = [{"type": "user", "message": {"content": "fai il lavoro"}}]
    for i, (nome_s, inp, ok) in enumerate(usi):
        righe.append({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": f"u{i}", "name": nome_s,
                                                                     "input": inp}]}})
        righe.append({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": f"u{i}",
                                                               "is_error": not ok}]}})
    if testo_finale:
        righe.append({"type": "assistant", "message": {"content": [{"type": "text", "text": testo_finale}]}})
    p = d / nome
    p.write_text("\n".join(json.dumps(r) for r in righe), encoding="utf-8")
    return p


class HookStop(Base):
    def hook(self, t):
        return self.run_("hook-stop", stdin=json.dumps({"transcript_path": str(t), "session_id": "sess-prova"}))

    def test_turno_che_legge_passa(self):
        t = trascrizione(self.d, [("Read", {"file_path": "x"}, True), ("Bash", {"command": "git status"}, True)])
        self.assertEqual(self.hook(t).returncode, 0)

    def test_turno_che_lavora_senza_stato_blocca(self):
        t = trascrizione(self.d, [("Bash", {"command": "git commit -m x"}, True)])
        r = self.hook(t)
        self.assertEqual(r.returncode, 2)
        self.assertIn("dichiara", r.stderr)

    def test_messaggio_al_coordinatore_conta_come_lavoro(self):
        t = trascrizione(self.d, [("mcp__hearthbot__message_coordinator", {"text": "x"}, True)])
        self.assertEqual(self.hook(t).returncode, 2)

    def test_dichiara_riuscito_passa(self):
        t = trascrizione(self.d, [("Edit", {}, True),
                                  ("Bash", {"command": "python3 scripts/stato_compito.py dichiara R-900 --fatto a"}, True)])
        self.assertEqual(self.hook(t).returncode, 0)

    def test_dichiara_fallito_non_basta(self):
        t = trascrizione(self.d, [("Edit", {}, True),
                                  ("Bash", {"command": "python3 scripts/stato_compito.py dichiara R-900 --fatto a"}, False)])
        self.assertEqual(self.hook(t).returncode, 2)

    def test_dichiara_di_un_turno_vecchio_non_vale(self):
        t = trascrizione(self.d, [("Bash", {"command": "python3 scripts/stato_compito.py dichiara R-900"}, True)])
        righe = t.read_text().splitlines() + [json.dumps({"type": "user", "message": {"content": "altro"}}),
                                              json.dumps({"type": "assistant", "message": {"content": [
                                                  {"type": "tool_use", "id": "z", "name": "Write", "input": {}}]}})]
        t.write_text("\n".join(righe))
        self.assertEqual(self.hook(t).returncode, 2)

    def test_tetto_poi_eluso_registrato(self):
        t = trascrizione(self.d, [("Write", {}, True)])
        codici = [self.hook(t).returncode for _ in range(4)]
        self.assertEqual(codici, [2, 2, 2, 0])
        self.assertEqual(json.loads(self.reg.read_text().splitlines()[-1])["evento"], "eluso")
        per = sc.riassunto_registro(sc.leggi_registro(self.reg), sc.dt.datetime.now(sc.dt.timezone.utc), 2)
        self.assertEqual(per["sess-prova"]["elusi"], 1)
        self.assertFalse(per["sess-prova"]["recente"])

    def test_trascrizione_illeggibile_passa(self):
        self.assertEqual(self.hook(self.d / "manca.jsonl").returncode, 0)


def git(d: Path, *args) -> str:
    return subprocess.run(["git", *args], cwd=d, capture_output=True, text=True, check=True).stdout


def repo_di_prova(d: Path) -> Path:
    """Un repo che si fa riconoscere come questo progetto (ha scripts/stato_compito.py), con origin/main."""
    r = d / "repo"
    (r / "scripts").mkdir(parents=True)
    (r / "scripts" / "stato_compito.py").write_text("# segnaposto\n", encoding="utf-8")
    git(r, "init", "-q", "-b", "main")
    git(r, "-c", "user.name=p", "-c", "user.email=p@p", "add", ".")
    git(r, "-c", "user.name=p", "-c", "user.email=p@p", "commit", "-qm", "inizio")
    git(r, "update-ref", "refs/remotes/origin/main", "HEAD")
    return r


def commit(r: Path, msg: str) -> None:
    git(r, "-c", "user.name=p", "-c", "user.email=p@p", "add", "-A")
    git(r, "-c", "user.name=p", "-c", "user.email=p@p", "commit", "-qm", msg)


class Elusi(Base):
    """La valvola resta, ma l'eluso diventa un file nel ramo che la CI boccia finché non è sanato."""

    def setUp(self):
        super().setUp()
        self.r = repo_di_prova(self.d)

    def eluso(self, cwd):
        t = trascrizione(self.d, [("Write", {}, True)])
        ev = json.dumps({"transcript_path": str(t), "session_id": "sess-prova", "cwd": str(cwd)})
        return [self.run_("hook-stop", stdin=ev).returncode for _ in range(4)]

    def push(self, comando, sessione="sess-prova", cwd=None):
        ev = {"tool_name": "Bash", "tool_input": {"command": comando}, "session_id": sessione,
              "cwd": str(cwd or self.d)}
        return self.run_("hook-push", stdin=json.dumps(ev))

    def test_eluso_scrive_il_file_nel_repo_con_id_e_nodo(self):
        self.assertEqual(self.dichiara().returncode, 0)
        self.assertEqual(self.eluso(self.r), [2, 2, 2, 0])
        voce = json.loads(self.reg.read_text().splitlines()[-1])
        self.assertRegex(voce["id"], sc.RE_ID)
        self.assertEqual(voce["nodo"], "R-900")
        f = self.r / sc.ELUSI / f"{voce['id']}.json"
        self.assertEqual(json.loads(f.read_text())["nodo"], "R-900")

    def test_push_scrive_il_file_mancante_e_si_ferma_finche_non_e_committato(self):
        self.assertEqual(self.eluso(self.d), [2, 2, 2, 0])  # cwd fuori dal repo: nessun file
        self.assertFalse((self.r / sc.ELUSI).exists())
        r = self.push(f"cd {self.r} && git push -u origin ramo")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("committa", r.stderr)
        self.assertEqual(len(list((self.r / sc.ELUSI).glob("*.json"))), 1)
        commit(self.r, "R-160: eluso")
        self.assertEqual(self.push(f"git -C {self.r} push").returncode, 0)

    def test_file_cancellato_non_si_riscrive_ma_resta_nella_storia(self):
        self.eluso(self.r)
        commit(self.r, "eluso")
        for f in (self.r / sc.ELUSI).glob("*.json"):
            f.unlink()
        commit(self.r, "via il file")
        self.assertEqual(self.push(f"cd {self.r} && git push").returncode, 0)
        aperti, _ = sc.elusi_aperti(self.r, "origin/main")
        self.assertEqual(len(aperti), 1)

    def test_eluso_di_un_altra_sessione_non_ferma(self):
        self.eluso(self.d)
        self.assertEqual(self.push(f"cd {self.r} && git push", sessione="altra").returncode, 0)

    def test_comando_senza_push_passa(self):
        self.eluso(self.d)
        self.assertEqual(self.push(f"cd {self.r} && git status").returncode, 0)

    def test_repo_del_comando(self):
        self.assertEqual(sc.repo_del_comando("git -C /a/b push", "/x"), Path("/a/b"))
        self.assertEqual(sc.repo_del_comando("cd /a && make && cd /c && git push", "/x"), Path("/c"))
        self.assertEqual(sc.repo_del_comando("cd b && git push", "/x"), Path("/x/b"))
        self.assertEqual(sc.repo_del_comando("git push", "/x"), Path("/x"))

    def test_sanatoria(self):
        self.eluso(self.r)
        commit(self.r, "eluso")
        i = json.loads(self.reg.read_text().splitlines()[-1])["id"]
        self.assertEqual(sc.elusi_aperti(self.r, "origin/main")[0], [i])
        self.assertTrue(sc.sana(self.r, i, "boh"))
        self.assertTrue(sc.sana(self.r, "20261205T000000-nonce", "un motivo abbastanza lungo da valere"))
        self.assertEqual(sc.sana(self.r, i, "il thread era fermo su una card di Jfs senza uscita"), [])
        commit(self.r, "sanato")
        aperti, sanati = sc.elusi_aperti(self.r, "origin/main")
        self.assertEqual(aperti, [])
        self.assertEqual(sanati[0]["id"], i)

    def test_cli_elusi_su_un_intervallo_vuoto(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "elusi", "--base", "HEAD"], capture_output=True, text=True,
                           cwd=REPO)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class HookSubagente(Base):
    def hook(self, t):
        return subprocess.run([sys.executable, str(SCRIPT), "hook-subagent"], capture_output=True, text=True,
                              env=self.env, input=json.dumps({"agent_transcript_path": str(t)}))

    def test_subagente_che_legge_passa(self):
        t = trascrizione(self.d, [("Grep", {}, True)], testo_finale="trovato")
        self.assertEqual(self.hook(t).returncode, 0)

    def test_subagente_che_scrive_senza_stato_blocca(self):
        t = trascrizione(self.d, [("Edit", {}, True)], testo_finale="fatto tutto")
        self.assertEqual(self.hook(t).returncode, 2)

    def test_subagente_con_stato_fuori_piano_passa(self):
        s = ("Stato: nessuno (lavoro di prova) · non calcolabile\n- Fatto: ho corretto il file\n"
             "- In lavorazione: niente\n- Resta: la verifica del padre\n- Bloccato su: niente")
        t = trascrizione(self.d, [("Edit", {}, True)], testo_finale=s)
        r = self.hook(t)
        self.assertEqual(r.returncode, 0, r.stderr)


class PianoVero(unittest.TestCase):
    def test_r160_ha_i_criteri(self):
        x = sc.calcola((REPO / sc.PIANO).read_text(encoding="utf-8"), "R-160")
        self.assertTrue(x["esiste"])
        self.assertGreater(x["totale"], 0)


if __name__ == "__main__":
    unittest.main()
