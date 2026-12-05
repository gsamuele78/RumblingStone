"""Gli .sh che il repo non può lanciare davvero in CI (distrobox, GPU, installazioni)
partono qui con dei finti al posto dei comandi di sistema.

L'elenco è ``plans/copertura-ci-sh-provati.json``: lo stesso che legge
``scripts/copertura_ci.py`` per dare a questi file il livello T. Ogni script
gira in una copia del repo, con HOME in una cartella vuota e ``distrobox``,
``podman``, ``docker``, ``nvidia-smi``, ``sudo``, ``apt``, ``curl`` e simili
sostituiti da finti che falliscono. Non prova ciò che lo script fa con una GPU o
un contenitore veri: prova che parte, che i suoi ``source`` e i suoi percorsi
si risolvono, e che arriva al suo messaggio d'errore invece di morire per
una variabile non definita o per un comando che non esiste.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
ELENCO = RADICE / "plans" / "copertura-ci-sh-provati.json"
DATI = json.loads(ELENCO.read_text(encoding="utf-8"))
FINTI = ("distrobox", "podman", "docker", "docker-compose", "nvidia-smi", "sudo", "apt-get", "apt",
         "curl", "wget", "ollama", "pip", "pip3", "brew", "npm")
COPIA = ("scripts", "converters", ".claude/hooks", ".claude/settings.json", ".mcp.json",
         "skills/rumblingstone-debugging/references")
ESCLUDI = shutil.ignore_patterns("__pycache__", "*.png", "*.webp", "*.pdf", "*.jpg", "*.pyc", "tests", "Old")


@unittest.skipIf(shutil.which("bash") is None, "serve bash")
class TestShConFinti(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls._tmp.cleanup)
        base = Path(cls._tmp.name)
        repo, finti, casa = base / "repo", base / "bin", base / "home"
        repo.mkdir(), finti.mkdir(), casa.mkdir()
        for voce in COPIA:
            src, dst = RADICE / voce, repo / voce
            if not src.exists():
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(src, dst, ignore=ESCLUDI) if src.is_dir() else shutil.copy2(src, dst)
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        registro = base / "finti.log"
        for nome in FINTI:
            f = finti / nome
            f.write_text(f'#!/bin/sh\necho "{nome} $*" >> "$STUB_LOG"\nexit "${{STUB_RC:-1}}"\n')
            f.chmod(0o755)
        env = {**os.environ, "HOME": str(casa), "PATH": f"{finti}:{os.environ['PATH']}",
               "STUB_LOG": str(registro), "CI": "true"}
        for k in ("COMFYUI_DIR", "PROVE_DIR", "LLM_ATTESA"):
            env.pop(k, None)
        cls.repo, cls.env = repo, env

    def test_ogni_script_elencato_esiste_ed_e_tracciato(self):
        tracciati = set(subprocess.run(["git", "ls-files"], cwd=RADICE, capture_output=True,
                                       text=True, check=True).stdout.split("\n"))
        self.assertLessEqual(set(DATI["script"]), tracciati,
                             sorted(set(DATI["script"]) - tracciati))

    def test_lo_script_parte_e_arriva_al_suo_errore(self):
        for script in sorted(DATI["script"]):
            with self.subTest(script=script):
                cfg = DATI["script"][script]
                qui = self.repo / script
                self.assertTrue(qui.exists(),
                                f"{script} non è nella copia: aggiungi la sua cartella a COPIA")
                try:
                    r = subprocess.run(["bash", qui.name, *cfg.get("args", [])], cwd=qui.parent,
                                       env=self.env, stdin=subprocess.DEVNULL, capture_output=True,
                                       text=True, timeout=DATI["timeout_s"])
                except subprocess.TimeoutExpired:
                    self.fail(f"{script} non esce in {DATI['timeout_s']} s anche con i comandi finti")
                testo = r.stdout + r.stderr
                trovati = [v for v in DATI["vietati"] if v in testo]
                self.assertFalse(trovati, f"{script} (rc {r.returncode}): {trovati}\n{testo[-800:]}")
                self.assertNotIn(r.returncode, (126, 127),
                                 f"{script}: rc {r.returncode}\n{testo[-800:]}")


if __name__ == "__main__":
    unittest.main()
