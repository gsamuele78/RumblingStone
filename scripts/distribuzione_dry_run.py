#!/usr/bin/env python3
"""Prova a secco della distribuzione su EarlRagnar78 (R-138, ADR-0162). Non scrive nulla.

Legge il repo di distribuzione con il token dell'App e riporta: se auto-merge e
squash sono attivi, se il ramo main ha le regole (PR obbligatoria, niente force
push), quanti commit e file separano i due alberi. Esce 1 se una condizione manca.
Solo stdlib e `git`/`gh` già presenti sul runner.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys

DEST = "EarlRagnar78/Rumblingstone"


def _run(cmd: list[str], cwd: str | None = None) -> str:
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{' '.join(cmd[:3])}…: {r.stderr.strip()[:300]}")
    return r.stdout


def impostazioni(repo: dict) -> list[str]:
    """Le condizioni di merge del repo di distribuzione; vuota se tutto è a posto."""
    mancano = []
    if not repo.get("allow_auto_merge"):
        mancano.append("auto-merge spento")
    if not repo.get("allow_squash_merge"):
        mancano.append("squash spento")
    return mancano


def regole_main(regole: list[dict]) -> list[str]:
    """`regole` è la risposta di rules/branches/main: servono PR obbligatoria e niente force push."""
    tipi = {r.get("type") for r in regole}
    mancano = []
    if "pull_request" not in tipi:
        mancano.append("PR obbligatoria assente su main")
    if "non_fast_forward" not in tipi:
        mancano.append("force push non bloccato su main")
    return mancano


def divergenza(dest_url: str, cartella: str = ".") -> dict:
    """Commit e file che separano il repo corrente dal main di destinazione (solo lettura)."""
    _run(["git", "fetch", "--quiet", "--no-tags", dest_url, "main"], cartella)
    da_noi = int(_run(["git", "rev-list", "--count", "FETCH_HEAD..HEAD"], cartella))
    da_loro = int(_run(["git", "rev-list", "--count", "HEAD..FETCH_HEAD"], cartella))
    stat = _run(["git", "diff", "--shortstat", "FETCH_HEAD", "HEAD"], cartella).strip()
    nomi = [n for n in _run(["git", "diff", "--name-only", "FETCH_HEAD", "HEAD"], cartella).split("\n") if n]
    return {"commit_nostri": da_noi, "commit_loro": da_loro, "file_diversi": len(nomi), "stat": stat, "primi_file": nomi[:20]}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dest", default=DEST)
    ap.add_argument("--token", required=True, help="token dell'App su EarlRagnar78")
    a = ap.parse_args(argv)
    out: dict = {"destinazione": a.dest, "scrive": False}
    problemi: list[str] = []
    env = {"GH_TOKEN": a.token}
    import os
    gh = lambda path: json.loads(subprocess.run(["gh", "api", path], capture_output=True, text=True, env={**os.environ, **env}, check=True).stdout)
    try:
        repo = gh(f"repos/{a.dest}")
        out["impostazioni"] = {k: repo.get(k) for k in ("allow_auto_merge", "allow_squash_merge", "default_branch", "private")}
        problemi += impostazioni(repo)
        out["regole_main"] = [r.get("type") for r in gh(f"repos/{a.dest}/rules/branches/main")]
        problemi += regole_main(gh(f"repos/{a.dest}/rules/branches/main"))
        out["divergenza"] = divergenza(f"https://x-access-token:{a.token}@github.com/{a.dest}.git")
    except (RuntimeError, subprocess.CalledProcessError) as e:
        problemi.append(f"lettura fallita: {str(e)[:200].replace(a.token, '***')}")
    out["problemi"] = problemi
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 1 if problemi else 0


if __name__ == "__main__":
    sys.exit(main())
