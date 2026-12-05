"""L'allineamento di EarlRagnar78 (R-138): regole pure e vincolo «si scrive solo lassù»."""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import distribuzione_allinea as a

PIANO = {"base_destinazione": "b" * 40, "gia_allineato": False, "ramo_pr": "allineamento/v1.1.0",
         "commit_nostri": 3, "commit_loro": 1, "file_diversi": 2, "_nomi": ["a.md", "b.md"]}


class TestRegole(unittest.TestCase):
    def test_solo_stable(self):
        self.assertEqual(a.tag_stable("v1.1.0"), [])
        for t in ("v1.1.0-rc1", "1.1.0", "main", ""):
            self.assertTrue(a.tag_stable(t), t)

    def test_email_anonime_ammesse_altre_no(self):
        t = "git@github.com 1+x@users.noreply.github.com mario.rossi@gmail.com a@example.com"
        self.assertEqual(a.email_personali(t), ["mario.rossi@gmail.com"])

    def test_corpo_pr_elenca_i_file_e_il_totale(self):
        c = a.corpo_pr("v1.1.0", 3, 1, [f"f{i}" for i in range(50)], 50)
        self.assertIn("**50**", c)
        self.assertIn("altri 10", c)
        self.assertIn(a.ARCHIVIO, c)


class TestSoloDestinazione(unittest.TestCase):
    """Vincolo di Jfs (5/12): su gsamuele78 niente rami, tag o file."""

    def test_rifiuta_la_sorgente_e_ogni_altro_repo(self):
        for d in (a.SORGENTE, a.SORGENTE.lower(), "altro/repo"):
            with self.assertRaises(RuntimeError):
                a.vincolo_sola_destinazione(d)
        a.vincolo_sola_destinazione(a.DEST)

    def test_scrivi_rifiuta_percorsi_fuori_dalla_destinazione(self):
        with mock.patch.object(a, "_gh") as g:
            with self.assertRaises(RuntimeError):
                a._scrivi(["-X", "POST", f"repos/{a.SORGENTE}/git/refs"], "t", a.DEST)
            g.assert_not_called()

    def test_applica_rifiuta_di_partire_sulla_sorgente(self):
        with mock.patch.object(a.subprocess, "run") as r:
            with self.assertRaises(RuntimeError):
                a.applica(PIANO, "v1.1.0", a.SORGENTE, "t")
            r.assert_not_called()

    def test_ogni_scrittura_di_applica_va_solo_su_earlragnar78(self):
        visti = []

        seq = iter([False, True])  # archivio assente al primo controllo, presente dopo la creazione
        with mock.patch.object(a, "_esiste", lambda *x, **k: next(seq)), \
                mock.patch.object(a.dry, "_run", lambda cmd, cwd=None, env=None: ("c" * 40 + "\n") if "commit-tree" in cmd else ""), \
                mock.patch.object(a, "_gh", lambda args, token, corpo=None: visti.append(" ".join(args)) or {"number": 7, "node_id": "N"} if not args[0].startswith("repos/") or "pulls?state" not in args[0] else []):
            a.applica(PIANO, "v1.1.0", a.DEST, "t")
        scritture = [v for v in visti if "POST" in v or "graphql" in v]
        self.assertTrue(scritture)
        self.assertTrue(all(a.SORGENTE not in v for v in visti), visti)
        self.assertTrue(all(a.DEST in v or "graphql" in v for v in scritture), scritture)


class TestScrittura(unittest.TestCase):
    def test_il_corpo_json_passa_da_stdin(self):
        with mock.patch.object(a.subprocess, "run") as r:
            r.return_value = mock.Mock(returncode=0, stdout="{}")
            a._gh(["-X", "POST", f"repos/{a.DEST}/pulls"], "t", {"title": "x"})
        cmd = r.call_args.args[0]
        self.assertEqual(cmd[-2:], ["--input", "-"])
        self.assertEqual(r.call_args.kwargs["input"], '{"title": "x"}')

    def test_auto_merge_su_pr_gia_pulita_ripiega_sul_merge_squash_lassu(self):
        chiamate = []

        def gh(args, token, corpo=None):
            chiamate.append(" ".join(args))
            if args[0] == "graphql":
                raise RuntimeError("Pull request is in clean status")
            if "pulls?state" in args[0]:
                return []
            return {"number": 7, "node_id": "N", "base": {"repo": {"full_name": a.DEST}}}
        seq = iter([True])
        with mock.patch.object(a, "_esiste", lambda *x, **k: next(seq, True)), \
                mock.patch.object(a.dry, "_run", lambda cmd, cwd=None, env=None: ("c" * 40 + "\n") if "commit-tree" in cmd else ""), \
                mock.patch.object(a, "albero_allineato", lambda *x, **k: "d" * 40), \
                mock.patch.object(a, "_gh", gh):
            e = a.applica(PIANO, "v1.1.0", a.DEST, "t")
        self.assertTrue(any("pulls/7/merge" in c and a.DEST in c for c in chiamate), chiamate)
        self.assertIn("unita", str(e["auto_merge"]))

    def test_albero_allineato_tiene_il_github_della_destinazione(self):
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            def g(*c):
                return subprocess.run(["git", *c], cwd=d, check=True, capture_output=True, text=True,
                                      env={**a.os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
                                           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}).stdout.strip()
            g("init", "-q")
            Path(d, ".github").mkdir()
            Path(d, ".github", "ci.yml").write_text("dest\n")
            g("add", "."); g("commit", "-qm", "dest"); base = g("rev-parse", "HEAD")
            Path(d, ".github", "ci.yml").write_text("sviluppo\n")
            Path(d, ".github", "dev.yml").write_text("dev\n")
            Path(d, "doc.md").write_text("x\n")
            g("add", "."); g("commit", "-qm", "tag"); g("tag", "v1.1.0")
            albero = a.albero_allineato("v1.1.0", base, d)
            nomi = g("ls-tree", "-r", "--name-only", albero).split("\n")
            self.assertEqual(sorted(nomi), [".github/ci.yml", "doc.md"])
            self.assertEqual(g("show", f"{albero}:.github/ci.yml"), "dest")


class TestPiano(unittest.TestCase):
    def test_tag_non_stable_non_tocca_la_rete(self):
        with mock.patch.object(a, "_gh") as g:
            p = a.piano("v1.1.0-rc1", a.DEST, "t")
        self.assertTrue(p["problemi"])
        g.assert_not_called()

    def test_senza_token_esce_2(self):
        with mock.patch.dict(a.os.environ, {}, clear=True):
            self.assertEqual(a.main(["--tag", "v1.1.0"]), 2)

    def test_la_lista_ammessa_esiste_e_non_e_vuota(self):
        f = Path(__file__).resolve().parents[2] / a.AMMESSE
        self.assertTrue(a.ammesse(str(f.parents[1])))


if __name__ == "__main__":
    unittest.main()
