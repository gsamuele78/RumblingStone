#!/usr/bin/env python3
"""Allineamento di EarlRagnar78/Rumblingstone a una release stable (R-138, ADR-0162).

Un solo senso: dal tag di gsamuele78 al repo di distribuzione. Costruisce un commit
con l'albero del tag sopra il `main` di destinazione (fast-forward, niente conflitti:
vince gsamuele78), lo spinge su `allineamento/<tag>`, apre la PR con l'elenco dei file
che sovrascrive e accende l'auto-merge in squash.

Senza `--applica` non scrive nulla e stampa il piano. Prima della prima PR crea il ramo
`archivio/pre-allineamento` dal `main` di destinazione, se manca; se non riesce, si ferma.
Si rifiuta di partire se il tag non è una stable (vX.Y.Z), se destinazione o regole non
sono a posto, o se l'albero del tag contiene indirizzi e-mail non anonimi.
Solo stdlib, `git` e `gh` del runner. Il token si legge da DISTRIB_TOKEN, mai da argv.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import distribuzione_dry_run as dry  # noqa: E402

DEST = dry.DEST
SORGENTE = "gsamuele78/RumblingStone"  # lì si fa lo sviluppo: questo script non vi scrive mai (Jfs, 5/12)
ARCHIVIO = "archivio/pre-allineamento"
STABLE = re.compile(r"^v\d+\.\d+\.\d+$")
# indirizzi che non identificano una persona: noreply di GitHub e domini di esempio
EMAIL = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
EMAIL_OK = re.compile(r"(@users\.noreply\.github\.com|@noreply\.|@example\.|@anthropic\.com|^noreply@|^git@)", re.I)
MAX_FILE_IN_PR = 40
# pagine di terzi salvate come fonte (indirizzi di altri, già pubblici nel repo): non sono dati di Jfs
ESCLUSI = [":(exclude)Bestiario/pregen-pcgen", ":(exclude)00_Red Hand Of Doom", ":(icase,exclude)*license*"]


def tag_stable(tag: str) -> list[str]:
    """Una release stable è vX.Y.Z; i candidati (-rc, -beta) non si distribuiscono."""
    return [] if STABLE.fullmatch(tag or "") else [f"«{tag}» non è una release stable (vX.Y.Z)"]


def email_personali(testo: str) -> list[str]:
    """Indirizzi e-mail trovati in `testo` che non sono anonimi (limite: non vede altri dati personali)."""
    return sorted({m for m in re.findall(EMAIL, testo) if not EMAIL_OK.search(m)})


AMMESSE = "plans/distribuzione-email-ammesse.txt"


def ammesse(cartella: str = ".") -> set[str]:
    """Indirizzi di terzi già rivisti (crediti, librerie, esempi), uno per riga, dal `main` che lancia il job."""
    f = Path(cartella) / AMMESSE
    righe = f.read_text(encoding="utf-8").splitlines() if f.exists() else []
    return {x.strip().lower() for x in righe if x.strip() and not x.startswith("#")}


def controllo_dati_personali(tag: str, cartella: str = ".") -> list[str]:
    r = subprocess.run(  # nosemgrep: python.lang.security.audit.dangerous-subprocess-use-audit
        ["git", "grep", "-I", "-h", "-o", "-E", EMAIL, f"refs/tags/{tag}", "--", ".", *ESCLUSI],
        cwd=cartella, capture_output=True, text=True, timeout=300)
    if r.returncode not in (0, 1):
        return [f"controllo dati personali non riuscito: {r.stderr.strip()[:150]}"]
    trovati = [m for m in email_personali(r.stdout) if m.lower() not in ammesse(cartella)]
    if not trovati:
        return []
    # i valori non si stampano: finirebbero nel log pubblico del job
    return [f"{len(trovati)} indirizzi e-mail non anonimi nell'albero del tag: ripulire e rifare il tag, o rivederli in {AMMESSE}"]


def corpo_pr(tag: str, nostri: int, loro: int, file_diversi: list[str], totale: int) -> str:
    elenco = "\n".join(f"- `{n}`" for n in file_diversi[:MAX_FILE_IN_PR])
    altri = f"\n- … e altri {totale - MAX_FILE_IN_PR}" if totale > MAX_FILE_IN_PR else ""
    return (
        f"Allineamento automatico alla release stable **{tag}** di gsamuele78/RumblingStone "
        f"([ADR-0162](https://github.com/gsamuele78/RumblingStone/blob/main/plans/adr/"
        f"ADR-0162-la-distribuzione-su-earlragnar78-e-un-allineamento-automatico-a-ogni-stable.md)).\n\n"
        f"L'albero di questa PR è quello del tag: in caso di differenza vince gsamuele78. "
        f"Lo stato precedente di `main` resta nel ramo `{ARCHIVIO}`.\n\n"
        f"Prima dell'allineamento: {nostri} commit solo di gsamuele78, {loro} solo qui. "
        f"File che cambiano o spariscono: **{totale}**.\n\n{elenco}{altri}\n\n"
        f"Auto-merge in squash acceso: si unisce da sola quando i controlli passano.\n"
    )


def _gh(args: list[str], token: str, corpo: dict | None = None):
    r = subprocess.run(  # nosemgrep: python.lang.security.audit.dangerous-subprocess-use-audit
        ["gh", "api", *args, *(["--input", "-"] if corpo is not None else [])], capture_output=True, text=True, timeout=90,
        input=json.dumps(corpo) if corpo is not None else None,
        env={**os.environ, "GH_TOKEN": token})
    if r.returncode:
        raise RuntimeError(f"gh api {args[0] if args[0][0] != '-' else args[1]}: {r.stderr.strip()[:200]}")
    return json.loads(r.stdout) if r.stdout.strip() else {}


def vincolo_sola_destinazione(dest: str) -> None:
    """Le scritture vanno solo su EarlRagnar78/Rumblingstone: né rami, né tag, né file su gsamuele78."""
    if dest != DEST or dest.lower() == SORGENTE.lower():
        raise RuntimeError(f"scrittura rifiutata: solo {DEST} si può scrivere, non «{dest}»")


def _scrivi(args: list[str], token: str, dest: str, corpo: dict | None = None):
    """Unica porta delle scritture via API: il percorso deve stare sotto il repo di destinazione."""
    vincolo_sola_destinazione(dest)
    percorso = next(x for x in args if x.startswith("repos/") or x == "graphql")
    if percorso != "graphql" and not percorso.startswith(f"repos/{dest}/"):
        raise RuntimeError(f"scrittura rifiutata fuori da {dest}: {percorso}")
    return _gh(args, token, corpo)


def _git(args: list[str], cartella: str, env: dict | None = None) -> str:
    return dry._run(["git", *args], cartella, env)


def _esiste(path: str, token: str) -> bool:
    try:
        _gh([path], token)
        return True
    except RuntimeError as e:
        if "404" in str(e) or "Not Found" in str(e):
            return False
        raise


def albero_allineato(tag: str, base: str, cartella: str = ".") -> str:
    """Albero del tag, ma con `.github/` quello di destinazione: i workflow di sviluppo e i segreti DISTRIB_*
    non vanno su EarlRagnar78 (e il push non chiederebbe il permesso `workflows` all'App)."""
    with tempfile.TemporaryDirectory() as d:
        env = {**os.environ, "GIT_INDEX_FILE": str(Path(d) / "indice")}
        _git(["read-tree", f"refs/tags/{tag}"], cartella, env)
        _git(["rm", "-r", "--cached", "--quiet", "--ignore-unmatch", ".github"], cartella, env)
        if _git(["ls-tree", base, ".github"], cartella).strip():
            _git(["read-tree", "--prefix=.github/", f"{base}:.github"], cartella, env)
        return _git(["write-tree"], cartella, env).strip()


def piano(tag: str, dest: str, token: str, cartella: str = ".") -> dict:
    """Misure e condizioni, senza scrivere. `problemi` vuoto vuol dire che si può applicare."""
    problemi = tag_stable(tag)
    out: dict = {"destinazione": dest, "tag": tag}
    if problemi:
        return {**out, "problemi": problemi}
    problemi += controllo_dati_personali(tag, cartella)
    repo = _gh([f"repos/{dest}"], token)
    problemi += dry.impostazioni(repo)
    regole = _gh([f"repos/{dest}/rules/branches/main"], token)
    problemi += dry.regole_main(regole)
    for r in regole:
        n = (r.get("parameters") or {}).get("required_approving_review_count", 0)
        if r.get("type") == "pull_request" and n:
            problemi.append(f"la regola chiede {n} approvazioni: l'auto-merge non partirebbe")
    url = f"https://github.com/{dest}.git"
    env = dry._env_git(token)
    _git(["fetch", "--quiet", "--no-tags", url, "main"], cartella, env)
    base = _git(["rev-parse", "FETCH_HEAD"], cartella).strip()
    nomi = [n for n in _git(["diff", "--name-only", "FETCH_HEAD", f"refs/tags/{tag}"], cartella).split("\n") if n]
    nostri = int(_git(["rev-list", "--count", f"FETCH_HEAD..refs/tags/{tag}"], cartella))
    loro = int(_git(["rev-list", "--count", f"refs/tags/{tag}..FETCH_HEAD"], cartella))
    out.update({"base_destinazione": base, "commit_nostri": nostri, "commit_loro": loro,
                "file_diversi": len(nomi), "primi_file": nomi[:20], "gia_allineato": not nomi,
                "ramo_pr": f"allineamento/{tag}", "ramo_archivio": ARCHIVIO})
    out["_nomi"] = nomi
    out["problemi"] = problemi
    return out


def applica(p: dict, tag: str, dest: str, token: str, cartella: str = ".") -> dict:
    """Le scritture, nell'ordine: archivio, ramo, PR, auto-merge. Ognuna si può ripetere."""
    vincolo_sola_destinazione(dest)
    esito: dict = {}
    if p["gia_allineato"]:
        return {"scritto": False, "motivo": "l'albero di destinazione è già quello del tag"}
    env = dry._env_git(token)
    url = f"https://github.com/{dest}.git"
    if not _esiste(f"repos/{dest}/git/ref/heads/{ARCHIVIO}", token):
        try:
            _scrivi(["-X", "POST", f"repos/{dest}/git/refs"], token, dest,
                    {"ref": f"refs/heads/{ARCHIVIO}", "sha": p["base_destinazione"]})
            esito["archivio"] = "creato"
        except RuntimeError:
            if not _esiste(f"repos/{dest}/git/ref/heads/{ARCHIVIO}", token):
                raise  # non è la corsa con un altro run: mi fermo
            esito["archivio"] = "già presente (creato da un altro run)"
        if not _esiste(f"repos/{dest}/git/ref/heads/{ARCHIVIO}", token):
            raise RuntimeError("il ramo d'archivio non risulta creato: mi fermo")
    else:
        esito["archivio"] = "già presente"
    ramo = p["ramo_pr"]
    ident = {**env, "GIT_AUTHOR_NAME": "rumblingstone-distribuzione", "GIT_COMMITTER_NAME": "rumblingstone-distribuzione",
             "GIT_AUTHOR_EMAIL": "distribuzione@users.noreply.github.com",
             "GIT_COMMITTER_EMAIL": "distribuzione@users.noreply.github.com"}
    albero = albero_allineato(tag, p["base_destinazione"], cartella)
    data = _git(["log", "-1", "--format=%cI", f"refs/tags/{tag}"], cartella).strip()
    ident = {**ident, "GIT_AUTHOR_DATE": data, "GIT_COMMITTER_DATE": data}  # stesso tag, stesso commit: il rilancio non rifà i controlli
    sha = _git(["commit-tree", albero, "-p", p["base_destinazione"],
                "-m", f"Allineamento a {tag} (R-138, ADR-0162)"], cartella, ident).strip()
    _git(["push", "--quiet", url, f"{sha}:refs/heads/{ramo}", "--force"], cartella, env)
    esito["commit"] = sha
    aperte = _gh([f"repos/{dest}/pulls?state=open&head={dest.split('/')[0]}:{ramo}"], token)
    if aperte:
        pr = aperte[0]
        esito["pr"] = "già aperta, aggiornata"
    else:
        pr = _scrivi(["-X", "POST", f"repos/{dest}/pulls"], token, dest, {
            "title": f"Allineamento alla release {tag}", "head": ramo, "base": "main",
            "body": corpo_pr(tag, p["commit_nostri"], p["commit_loro"], p["_nomi"], p["file_diversi"])})
        esito["pr"] = "aperta"
    esito["numero"] = pr["number"]
    if (pr.get("base") or {}).get("repo", {}).get("full_name", dest).lower() != dest.lower():
        raise RuntimeError("la PR non sta su la destinazione: mi fermo")
    try:
        _scrivi(["graphql", "-f", "query=mutation($id:ID!){enablePullRequestAutoMerge(input:{pullRequestId:$id,mergeMethod:SQUASH}){pullRequest{autoMergeRequest{enabledAt}}}}",
                 "-f", f"id={pr['node_id']}"], token, dest)
        esito["auto_merge"] = True
    except RuntimeError as e:
        # senza controlli obbligatori la PR è già «clean» e l'auto-merge non si accende: si unisce in squash, sempre lassù
        if "clean" not in str(e).lower():
            raise
        _scrivi(["-X", "PUT", f"repos/{dest}/pulls/{pr['number']}/merge"], token, dest, {"merge_method": "squash"})
        esito["auto_merge"] = "unita subito: nessun controllo obbligatorio"
    esito["scritto"] = True
    return esito


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tag", required=True, help="release stable da distribuire, per esempio v1.1.0")
    ap.add_argument("--dest", default=DEST)
    ap.add_argument("--applica", action="store_true", help="senza questo non scrive nulla")
    a = ap.parse_args(argv)
    token = os.environ.get("DISTRIB_TOKEN", "")
    if not token:
        print("manca il token: variabile DISTRIB_TOKEN", file=sys.stderr)
        return 2
    try:
        p = piano(a.tag, a.dest, token)
        if not p["problemi"] and a.applica:
            p["esito"] = applica(p, a.tag, a.dest, token)
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as e:
        p = {"destinazione": a.dest, "tag": a.tag, "problemi": [f"fallito: {str(e)[:250].replace(token, '***')}"]}
    p.pop("_nomi", None)
    p["scrive"] = bool(a.applica and not p["problemi"])
    print(json.dumps(p, ensure_ascii=False, indent=2))
    return 1 if p["problemi"] else 0


if __name__ == "__main__":
    sys.exit(main())
