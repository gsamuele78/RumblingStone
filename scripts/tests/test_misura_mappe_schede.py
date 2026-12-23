"""`misura_mappe_schede --check` è stable dal 2026-12-23: un peggioramento deve farlo uscire 1."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import misura_mappe_schede as M  # noqa: E402


class TestCheck(unittest.TestCase):
    def _check(self, **variazione) -> int:
        oggi = {k: sum(M.misura(m, M.indice_schede())[k] for m in M.mappe()) for k in M.MISURE}
        prima = {k: oggi[k] + variazione.get(k, 0) for k in oggi}
        with tempfile.TemporaryDirectory() as d:
            registro = Path(d) / "mappe-schede.json"
            registro.write_text(json.dumps({"totale": prima}), encoding="utf-8")
            with mock.patch.object(M, "REGISTRO", registro), \
                    redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                return M.main(["--check"])

    def test_senza_peggioramenti_esce_0(self):
        self.assertEqual(self._check(), 0)

    def test_un_collegamento_perso_esce_1(self):
        self.assertEqual(self._check(collegate=1), 1)

    def test_un_collegamento_rotto_in_piu_esce_1(self):
        self.assertEqual(self._check(rotte=-1), 1)
