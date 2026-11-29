"""transcribe_session (ADR-0135): la bozza della trascrizione non e' canone.

La CI non ha whisper.cpp: qui si prova tutto cio' che sta attorno, su un JSON
nel formato di `whisper-cli -oj`. Consenso, niente scritture nel repo, uscita
pulita senza binario, sezioni pubbliche vuote, segno di bozza rispettato da
`state_apply` e `session_recap`, misure.
"""

import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import session_recap  # noqa: E402
import state_apply  # noqa: E402
import transcribe_session as ts  # noqa: E402
from dmcore.bozza_trascrizione import MARCATORE, e_bozza  # noqa: E402

NOMI = ["Thorik", "Tordek", "Hella", "Artemis", "Ghaurush", "Cenerevento",
        "Zin'thara Vel'Ryn", "Hammerfist"]

SEGMENTI = [
    ("00:00:00,000", "Bene, riprendiamo davanti a Hammerist."),
    ("00:00:41,000", "Lo stregone Gaurush ride e sparisce verso il fiume."),
    ("00:01:10,000", "Trovate 300 monete d'oro e due pozioni."),
    ("00:01:30,000", "Ognuno guadagna 1200 punti esperienza."),
    ("00:01:45,000", "Il March Clock passa dal giorno 19 al giorno 20."),
    ("00:02:00,000", "Va bene, ci fermiamo qui."),
]


def json_whisper(cartella: Path) -> Path:
    dati = {"transcription": [{"timestamps": {"from": t, "to": t}, "text": " " + s}
                              for t, s in SEGMENTI]}
    p = cartella / "trascrizione.json"
    p.write_text(json.dumps(dati), encoding="utf-8")
    return p


FINTO_PW_RECORD = """#!/usr/bin/env python3
import signal, sys, time
f = open(sys.argv[-1], "wb")
def fine(*_):
    f.close(); sys.exit(0)
signal.signal(signal.SIGINT, fine)
while True:
    f.write(b"x" * 1000); f.flush(); time.sleep(0.05)
"""

FINTO_FFMPEG = """#!/usr/bin/env python3
import sys
open(sys.argv[-1], "wb").write(b"\\0" * 32000 * 60)   # un minuto a 16 kHz, 16 bit
"""

FINTO_WHISPER = """#!/usr/bin/env python3
import json, sys
a = sys.argv
base = a[a.index("-of") + 1]
assert a[a.index("-l") + 1] == "it" and "-mc" in a
json.dump({"transcription": [{"timestamps": {"from": "00:00:10,000"},
           "text": " Trovate 300 monete d'oro."}]}, open(base + ".json", "w"))
open(base + ".txt", "w").write("Trovate 300 monete d'oro.\\n")
"""


def _eseguibile(p: Path, testo: str) -> Path:
    # il PATH dei test contiene solo i finti: l'interprete va scritto per intero
    p.write_text(testo.replace("#!/usr/bin/env python3", "#!" + sys.executable),
                 encoding="utf-8")
    p.chmod(p.stat().st_mode | stat.S_IXUSR)
    return p


class TestSerata(unittest.TestCase):
    """Il comando unico: registra, e alla fine trascrive e scrive la bozza.
    pw-record, ffmpeg e whisper-cli sono finti: la CI non ha microfono."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.bin = self.dir / "bin"
        self.bin.mkdir()
        self.pw = _eseguibile(self.bin / "pw-record", FINTO_PW_RECORD)
        self.whisper = _eseguibile(self.bin / "whisper-cli", FINTO_WHISPER)
        self.modello = self.dir / "modello.bin"
        self.modello.write_bytes(b"m")
        self.out = self.dir / "serata"

    def tearDown(self):
        self._tmp.cleanup()

    def _serata(self, *altri, ffmpeg=True):
        if ffmpeg:
            _eseguibile(self.bin / "ffmpeg", FINTO_FFMPEG)
        argomenti = ["serata", "--out", str(self.out), "--pw-record", str(self.pw),
                     "--whisper", str(self.whisper), "--modello", str(self.modello),
                     "--prova", "0.6", *altri]
        percorso = str(self.bin) if ffmpeg else str(self.dir / "vuota")
        with mock.patch.dict(os.environ, {"PATH": percorso}):
            return ts.main(argomenti)

    def test_senza_consenso_non_registra(self):
        self.assertEqual(self._serata(), 2)
        self.assertFalse(self.out.exists())

    def test_non_registra_dentro_il_repo(self):
        dentro = ts.REPO / "campaign" / "sessions" / "prova-serata"
        rc = ts.main(["serata", "--consenso", "--out", str(dentro), "--pw-record", str(self.pw)])
        self.assertEqual(rc, 2)
        self.assertFalse(dentro.exists())

    def test_senza_pw_record_esce_pulito(self):
        rc = ts.main(["serata", "--consenso", "--out", str(self.out),
                      "--pw-record", str(self.dir / "non-c-e")])
        self.assertEqual(rc, ts.ESCE_SENZA_STRUMENTI)
        self.assertFalse(self.out.exists())

    def test_un_comando_dalla_registrazione_alla_bozza(self):
        self.assertEqual(self._serata("--consenso", "--data", "2026-11-30"), 0)
        prova = self.out / "prova"
        self.assertGreater((prova / "parte-01.flac").stat().st_size, 0)
        bozza = (prova / "bozza-session.md").read_text(encoding="utf-8")
        self.assertTrue(e_bozza(bozza))
        self.assertIn("300 monete", bozza)
        self.assertEqual(json.loads((prova / "misura.json").read_text())["data"], "2026-11-30")
        self.assertFalse((prova / "audio-16k.wav").exists())

    def test_senza_whisper_registra_lo_stesso(self):
        """L'audio della serata non si rifa': se manca whisper si registra, e
        l'uscita dice come trascrivere dopo."""
        self.whisper.unlink()
        with mock.patch.object(ts, "trova_whisper", return_value=None):
            rc = self._serata("--consenso")
        self.assertEqual(rc, ts.ESCE_SENZA_STRUMENTI)
        prova = self.out / "prova"
        self.assertGreater((prova / "parte-01.flac").stat().st_size, 0)
        self.assertFalse((prova / "bozza-session.md").exists())

    def test_le_parti_di_una_serata_si_uniscono(self):
        """Pausa e ripresa: due registrazioni, una trascrizione sola."""
        base = ["serata", "--consenso", "--out", str(self.out), "--pw-record", str(self.pw),
                "--whisper", str(self.whisper), "--modello", str(self.modello)]
        _eseguibile(self.bin / "ffmpeg", FINTO_FFMPEG)
        with mock.patch.dict(os.environ, {"PATH": str(self.bin)}), \
                mock.patch.object(ts, "registra",
                                  side_effect=lambda pw, f, *a, **k: f.write_bytes(b"x") or 1.0):
            self.assertEqual(ts.main(base + ["--solo-registra"]), 0)
            self.assertFalse((self.out / "bozza-session.md").exists())
            self.assertEqual(ts.main(base), 0)
        self.assertEqual([p.name for p in ts._parti(self.out)],
                         ["parte-01.flac", "parte-02.flac"])
        self.assertTrue((self.out / "serata.flac").is_file())
        self.assertTrue((self.out / "bozza-session.md").is_file())


class TestTrascrivi(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.audio = self.dir / "serata.flac"
        self.audio.write_bytes(b"non e' audio")

    def tearDown(self):
        self._tmp.cleanup()

    def test_senza_consenso_non_parte(self):
        rc = ts.main(["trascrivi", str(self.audio), "--out", str(self.dir / "o")])
        self.assertEqual(rc, 2)
        self.assertFalse((self.dir / "o").exists())

    def test_non_scrive_dentro_il_repo(self):
        dentro = ts.REPO / "campaign" / "sessions" / "prova-trascrizione"
        rc = ts.main(["trascrivi", str(self.audio), "--consenso", "--out", str(dentro)])
        self.assertEqual(rc, 2)
        self.assertFalse(dentro.exists())
        rc = ts.main(["bozza", str(json_whisper(self.dir)), "--out", str(dentro)])
        self.assertEqual(rc, 2)
        self.assertFalse(dentro.exists())

    def test_senza_whisper_esce_pulito(self):
        out = self.dir / "o"
        with mock.patch.object(ts, "trova_whisper", return_value=None):
            rc = ts.main(["trascrivi", str(self.audio), "--consenso", "--out", str(out)])
        self.assertEqual(rc, ts.ESCE_SENZA_STRUMENTI)
        self.assertFalse(out.exists())  # niente file a meta'


class TestBozza(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.bozza = ts.scrivi_bozza(json_whisper(self.dir), self.dir, "2026-11-20",
                                     NOMI).read_text(encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def test_porta_il_segno(self):
        self.assertTrue(self.bozza.startswith(MARCATORE))
        self.assertTrue(e_bozza(self.bozza))

    def test_sezioni_pubbliche_vuote(self):
        pubblico = session_recap.strip_private(self.bozza)
        for frase in ("monete", "Gaurush", "punti esperienza", "ci fermiamo"):
            self.assertNotIn(frase, pubblico)
        self.assertIn("## Summary\n\n[da scrivere: DM]", pubblico)

    def test_campo_capito_male_vuoto_e_privato(self):
        privato = self.bozza.split("## DM notes", 1)[1]
        self.assertIn("### Cosa hanno capito male", privato)
        sezione = privato.split("### Cosa hanno capito male", 1)[1].split("###", 1)[0]
        self.assertIn("\n- \n", sezione)

    def test_momenti_e_nomi(self):
        self.assertIn("- [ ] `00:01:10` Trovate 300 monete d'oro", self.bozza)
        self.assertIn("- [ ] `00:01:30` Ognuno guadagna 1200 punti esperienza.", self.bozza)
        self.assertIn("- [ ] `00:02:00` Va bene, ci fermiamo qui.", self.bozza)
        self.assertIn("- **Ghaurush**: `00:00:41`", self.bozza)   # «Gaurush»
        self.assertIn("- **Hammerfist**: `00:00:00`", self.bozza)  # «Hammerist»

    def test_nessun_nome_di_giocatore(self):
        self.assertIn("mai quelli dei giocatori", self.bozza)
        self.assertNotRegex(self.bozza, r"\*\*Players present\*\*: [A-Z][a-z]+ \(")


class TestSegnoRispettato(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        sessions = self.root / "campaign" / "sessions"
        sessions.mkdir(parents=True)
        bozza = ts.componi_bozza([(t[:8], s) for t, s in SEGMENTI], "2026-11-20", NOMI)
        (sessions / "2026-11-20_session-9.md").write_text(bozza, encoding="utf-8")
        self.sessions = sessions

    def tearDown(self):
        self._tmp.cleanup()

    def test_state_apply_rifiuta_la_bozza(self):
        rc = state_apply.run(self.root, "2026-11-20_session-9.md", check=True,
                             assume_yes=True, do_commit=False, no_guard=True)
        self.assertEqual(rc, 2)

    def test_session_recap_salta_la_bozza(self):
        salvato = session_recap.SESSIONS_DIR
        session_recap.SESSIONS_DIR = self.sessions
        try:
            self.assertEqual(session_recap.find_session_files(3), [])
        finally:
            session_recap.SESSIONS_DIR = salvato


class TestMisura(unittest.TestCase):
    def test_testi_uguali(self):
        m = ts.misura_testi("Thorik carica.", "Thorik carica.", NOMI)
        self.assertEqual(m["wer"], 0.0)
        self.assertEqual((m["nomi_attesi"], m["nomi_giusti"]), (1, 1))

    def test_nome_sbagliato_e_nome_inventato(self):
        m = ts.misura_testi("Thorik chiede: e Thorik risponde",
                            "Tordek chiede: e Thorik risponde", NOMI)
        self.assertEqual(m["errori"], 1)
        self.assertAlmostEqual(m["wer"], 0.2)
        self.assertEqual(m["nomi_attesi"], 2)
        self.assertEqual(m["nomi_giusti"], 1)
        self.assertEqual(m["nomi_inventati"], 1)

    def test_accenti_e_apostrofi_non_contano(self):
        m = ts.misura_testi("la voce di Zin'thara Vel'Ryn", "La voce di Zinthara VelRyn.", NOMI)
        self.assertEqual(m["wer"], 0.0)

    def test_misura_bozza(self):
        testo = "- [x] `00:01` a\n- [ ] `00:02` b\n- [X] `00:03` c\n- [ ] `00:04` d\n"
        self.assertEqual(ts.misura_bozza(testo),
                         {"righe_candidate": 4, "spuntate": 2, "quota_utile": 0.5})


class TestNomi(unittest.TestCase):
    def test_nomi_da_state_yaml(self):
        nomi = ts.nomi_della_campagna()
        if not nomi:
            self.skipTest("pyyaml assente")
        for atteso in ("Thorik", "Ghaurush", "Cenerevento", "Re Thorek Hammerfist"):
            self.assertIn(atteso, nomi)

    def test_prompt_resta_corto(self):
        self.assertLessEqual(len(ts.prompt_dei_nomi(["Nome%d" % i for i in range(500)])), 600)


if __name__ == "__main__":
    unittest.main()
