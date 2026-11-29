"""transcribe_session (ADR-0135): la bozza della trascrizione non e' canone.

La CI non ha whisper.cpp: qui si prova tutto cio' che sta attorno, su un JSON
nel formato di `whisper-cli -oj`. Consenso, niente scritture nel repo, uscita
pulita senza binario, sezioni pubbliche vuote, segno di bozza rispettato da
`state_apply` e `session_recap`, misure.
"""

import contextlib
import io
import json
import os
import signal
import stat
import subprocess
import sys
import tempfile
import threading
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

# pw-record che muore da solo a meta' serata (PipeWire riavviato, microfono staccato)
FINTO_PW_MUORE = """#!/usr/bin/env python3
import sys, time
f = open(sys.argv[-1], "wb")
f.write(b"x" * 5000); f.flush(); time.sleep(0.2)
print("pw-record: stream errored", file=sys.stderr)
sys.exit(1)
"""

# pw-record col bersaglio sbagliato: resta vivo, scrive la sola intestazione
FINTO_PW_SOLO_INTESTAZIONE = """#!/usr/bin/env python3
import signal, sys, time
f = open(sys.argv[-1], "wb")
f.write(b"fLaC" + b"\\0" * 80); f.flush()
def fine(*_):
    f.close(); sys.exit(0)
signal.signal(signal.SIGINT, fine)
while True:
    time.sleep(0.05)
"""

FINTO_FFMPEG_ROTTO = """#!/usr/bin/env python3
import sys
open(sys.argv[-1], "wb").write(b"mezzo")
sys.exit(1)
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


def _registra_finta(pw, file, *a, **k):
    """Un registratore che ha scritto 4 KB e si e' fermato come si deve."""
    file.write_bytes(b"x" * 4096)
    return ts.Registrazione(1.0, 0, False)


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
                                  side_effect=_registra_finta):
            self.assertEqual(ts.main(base + ["--solo-registra"]), 0)
            self.assertFalse((self.out / "bozza-session.md").exists())
            self.assertEqual(ts.main(base), 0)
        self.assertEqual([p.name for p in ts._parti(self.out)],
                         ["parte-01.flac", "parte-02.flac"])
        self.assertTrue((self.out / "serata.flac").is_file())
        self.assertTrue((self.out / "bozza-session.md").is_file())

    # --- le parti non si sovrascrivono (ripresa dopo una pausa) ---------------

    def test_una_parte_cancellata_non_fa_sovrascrivere_la_successiva(self):
        """parte-01 e parte-03 ci sono, parte-02 no: la nuova e' la 04. Contare
        i file darebbe 03 e cancellerebbe la registrazione di un'ora."""
        self.out.mkdir()
        (self.out / "parte-01.flac").write_bytes(b"u" * 4096)
        (self.out / "parte-03.flac").write_bytes(b"t" * 4096)
        base = ["serata", "--consenso", "--out", str(self.out), "--pw-record", str(self.pw),
                "--solo-registra"]
        with mock.patch.object(ts, "registra", side_effect=_registra_finta):
            self.assertEqual(ts.main(base), 0)
        self.assertEqual((self.out / "parte-03.flac").read_bytes(), b"t" * 4096)
        self.assertTrue((self.out / "parte-04.flac").is_file())

    # --- il registratore non parte o muore: il DM deve vederlo ----------------

    def test_pw_record_che_muore_da_solo_non_e_un_ctrl_c(self):
        """Se il registratore esce prima del tempo non e' la fine serata: l'audio
        resta, non si trascrive, e l'uscita dice cosa e' successo e come riprendere."""
        _eseguibile(self.bin / "pw-record", FINTO_PW_MUORE)
        errori = io.StringIO()
        with contextlib.redirect_stderr(errori):
            rc = self._serata("--consenso", "--prova", "5")
        prova = self.out / "prova"
        self.assertEqual(rc, 1)
        self.assertEqual((prova / "parte-01.flac").stat().st_size, 5000)
        self.assertFalse((prova / "bozza-session.md").exists())
        self.assertFalse((prova / "trascrizione.json").exists())
        msg = errori.getvalue()
        self.assertIn("SI E' FERMATO DA SOLO", msg)
        self.assertIn("codice 1", msg)
        self.assertIn("--senza-registrare", msg)

    def test_bersaglio_sbagliato_scrive_solo_l_intestazione(self):
        """Un file che non e' mai cresciuto non e' una registrazione: errore, non
        una bozza vuota che sembra riuscita."""
        _eseguibile(self.bin / "pw-record", FINTO_PW_SOLO_INTESTAZIONE)
        errori = io.StringIO()
        with contextlib.redirect_stderr(errori):
            rc = self._serata("--consenso")
        prova = self.out / "prova"
        self.assertEqual(rc, 1)
        self.assertFalse((prova / "parte-01.flac").exists())
        self.assertFalse((prova / "bozza-session.md").exists())
        self.assertIn("non ha registrato niente", errori.getvalue())

    def test_sorgente_zero_e_rifiutata(self):
        """`pw-record --target 0` NON collega nulla (pw-cat.c): resta in ascolto
        di niente, e il file e' vuoto."""
        errori = io.StringIO()
        with contextlib.redirect_stderr(errori):
            rc = self._serata("--consenso", "--sorgente", "0")
        self.assertEqual(rc, 2)
        self.assertFalse(self.out.exists())
        self.assertIn("--sorgente 0", errori.getvalue())

    def test_registra_riporta_l_uscita_e_chi_l_ha_voluta(self):
        r = ts.registra(str(self.pw), self.dir / "a.flac", None, 0.5)
        self.assertFalse(r.da_sola)
        self.assertEqual(r.codice, 0)
        _eseguibile(self.bin / "pw-record", FINTO_PW_MUORE)
        r = ts.registra(str(self.pw), self.dir / "b.flac", None, 5)
        self.assertTrue(r.da_sola)
        self.assertEqual(r.codice, 1)

    def test_ctrl_c_chiude_il_file_e_torna(self):
        """Il vero SIGINT al processo Python, come dal terminale."""
        file = self.dir / "c.flac"
        timer = threading.Timer(0.6, os.kill, (os.getpid(), signal.SIGINT))
        timer.start()
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                r = ts.registra(str(self.pw), file, None, None, ogni=60)
        finally:
            timer.cancel()
        self.assertFalse(r.da_sola)
        self.assertEqual(r.codice, 0)       # il finto ha chiuso il file e uscito con 0
        self.assertGreater(file.stat().st_size, 0)

    # --- disco ---------------------------------------------------------------

    def test_avviso_se_il_disco_sta_finendo_mentre_registra(self):
        """pw-record non segnala gli errori di scrittura (pw-cat.c, on_process):
        l'unico testimone e' il controllo periodico."""
        uscita = io.StringIO()
        with mock.patch.object(ts, "spazio_libero", return_value=100 * 10**6), \
                contextlib.redirect_stdout(uscita):
            ts.registra(str(self.pw), self.dir / "d.flac", None, 0.8, ogni=0.2)
        self.assertIn("DISCO", uscita.getvalue())

    def test_avviso_prima_di_partire_se_il_disco_e_stretto(self):
        errori = io.StringIO()
        with mock.patch.object(ts, "spazio_libero", return_value=10**9), \
                contextlib.redirect_stderr(errori):
            self.assertEqual(self._serata("--consenso"), 0)
        self.assertIn("spazio", errori.getvalue())

    # --- dopo la registrazione: l'audio e' salvo e il DM lo sa ----------------

    def test_secondo_ctrl_c_durante_la_trascrizione_lascia_l_audio(self):
        errori = io.StringIO()
        with mock.patch.object(ts, "trascrivi", side_effect=KeyboardInterrupt), \
                contextlib.redirect_stderr(errori):
            rc = self._serata("--consenso")
        self.assertEqual(rc, 130)
        parte = self.out / "prova" / "parte-01.flac"
        self.assertGreater(parte.stat().st_size, 0)
        msg = errori.getvalue()
        self.assertIn("L'audio e' salvo", msg)
        self.assertIn(f"trascrivi {parte}", msg)

    def test_ffmpeg_che_fallisce_lascia_l_audio_e_non_il_traceback(self):
        _eseguibile(self.bin / "ffmpeg", FINTO_FFMPEG_ROTTO)
        errori = io.StringIO()
        with mock.patch.dict(os.environ, {"PATH": str(self.bin)}), \
                contextlib.redirect_stderr(errori):
            rc = ts.main(["serata", "--consenso", "--out", str(self.out), "--prova", "0.6",
                          "--pw-record", str(self.pw), "--whisper", str(self.whisper),
                          "--modello", str(self.modello)])
        self.assertEqual(rc, 1)
        self.assertIn("L'audio e' salvo", errori.getvalue())
        self.assertGreater((self.out / "prova" / "parte-01.flac").stat().st_size, 0)

    def test_unione_fallita_non_rovina_la_serata_di_prima(self):
        """ffmpeg che si ferma a meta' non deve lasciare un serata.flac troncato
        al posto di quello buono."""
        self.out.mkdir()
        for n in (1, 2):
            (self.out / f"parte-0{n}.flac").write_bytes(b"p" * 4096)
        (self.out / "serata.flac").write_bytes(b"BUONO")
        _eseguibile(self.bin / "ffmpeg", FINTO_FFMPEG_ROTTO)
        with mock.patch.dict(os.environ, {"PATH": str(self.bin)}), \
                self.assertRaises(subprocess.CalledProcessError):
            ts.unisci_parti(str(self.bin / "ffmpeg"), ts._parti(self.out), self.out / "serata.flac")
        self.assertEqual((self.out / "serata.flac").read_bytes(), b"BUONO")
        self.assertEqual(sorted(p.name for p in self.out.iterdir()),
                         ["parte-01.flac", "parte-02.flac", "serata.flac"])

    def test_senza_registrare_unisce_e_trascrive_le_parti_che_ci_sono(self):
        """Dopo un registratore fermato da solo: si trascrive a microfono chiuso."""
        self.out.mkdir()
        for n in (1, 2):
            (self.out / f"parte-0{n}.flac").write_bytes(b"p" * 4096)
        _eseguibile(self.bin / "ffmpeg", FINTO_FFMPEG)
        with mock.patch.dict(os.environ, {"PATH": str(self.bin)}):
            rc = ts.main(["serata", "--consenso", "--senza-registrare", "--out", str(self.out),
                          "--pw-record", str(self.dir / "non-esiste-ma-va-bene"),
                          "--whisper", str(self.whisper), "--modello", str(self.modello)])
        self.assertEqual(rc, 0)
        self.assertEqual([p.name for p in ts._parti(self.out)], ["parte-01.flac", "parte-02.flac"])
        self.assertTrue((self.out / "serata.flac").is_file())
        self.assertTrue((self.out / "bozza-session.md").is_file())

    def test_senza_registrare_e_senza_parti_lo_dice(self):
        errori = io.StringIO()
        with mock.patch.dict(os.environ, {"PATH": str(self.bin)}), \
                contextlib.redirect_stderr(errori):
            rc = ts.main(["serata", "--consenso", "--senza-registrare", "--out", str(self.out),
                          "--pw-record", str(self.pw)])
        self.assertEqual(rc, 1)
        self.assertIn("nessuna", errori.getvalue())

    def test_unione_fallita_da_il_comando_che_non_registra(self):
        self.out.mkdir()
        for n in (1, 2):
            (self.out / f"parte-0{n}.flac").write_bytes(b"p" * 4096)
        _eseguibile(self.bin / "ffmpeg", FINTO_FFMPEG_ROTTO)
        errori = io.StringIO()
        with mock.patch.dict(os.environ, {"PATH": str(self.bin)}), \
                contextlib.redirect_stderr(errori):
            rc = ts.main(["serata", "--consenso", "--senza-registrare", "--out", str(self.out),
                          "--pw-record", str(self.pw), "--whisper", str(self.whisper),
                          "--modello", str(self.modello)])
        self.assertEqual(rc, 1)
        self.assertIn("--senza-registrare", errori.getvalue())
        self.assertNotIn("--solo-registra", errori.getvalue())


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
