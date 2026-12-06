#!/usr/bin/env python3
"""Scrive il --git della sveglia: i rami delle PR aperte, letti con `gh api` (solo REST).

Uso: python3 -I rami_git.py [--repo gsamuele78/RumblingStone] > git-HHMM.json
Per ogni PR aperta: head_ref, draft, ci (SUCCESS, PENDING, FAILURE, SALTATI), ultimo_commit,
avanti_di e indietro_di rispetto a main, mergeable_state (clean, blocked, behind, dirty, unknown),
title, url. Nessun dato personale. SALTATI: tutti i check finiti, nessuno verde (solo skipped o
neutral): non è una CI verde, è una CI che non è girata.
"""
import argparse, json, subprocess, sys


def gh(percorso):
    r = subprocess.run(["gh", "api", percorso], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"gh api {percorso}: {r.stderr.strip()}")
    return json.loads(r.stdout)


def ultimi_per_nome(runs):
    """Per ogni check tiene solo l'ultimo run della testa: un job rilanciato
    (evento edited, nuovo workflow run sullo stesso SHA) lascia i run vecchi."""
    ultimi = {}
    for x in runs:
        k = (x.get("app", {}).get("id"), x["name"])
        chiave = (x.get("started_at") or "", x["id"])
        if k not in ultimi or chiave > ultimi[k][0]:
            ultimi[k] = (chiave, x)
    return [v[1] for v in ultimi.values()]


def ci(repo, sha):
    runs = ultimi_per_nome(gh(f"repos/{repo}/commits/{sha}/check-runs?per_page=100").get("check_runs", []))
    if not runs:
        return "PENDING"
    if any(x["status"] != "completed" for x in runs):
        return "PENDING"
    if any(x["conclusion"] not in ("success", "skipped", "neutral") for x in runs):
        return "FAILURE"
    if not any(x["conclusion"] == "success" for x in runs):
        return "SALTATI"
    return "SUCCESS"


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--repo", default="gsamuele78/RumblingStone")
    repo = a.parse_args().repo
    rami = []
    for p in gh(f"repos/{repo}/pulls?state=open&per_page=100"):
        sha = p["head"]["sha"]
        cmp_ = gh(f"repos/{repo}/compare/{p['base']['ref']}...{sha}")
        commit = gh(f"repos/{repo}/commits/{sha}")
        dettaglio = gh(f"repos/{repo}/pulls/{p['number']}")  # mergeable_state c'è solo qui, non nell'elenco
        rami.append({"pr": p["number"], "head_ref": p["head"]["ref"], "draft": p["draft"],
                     "ci": ci(repo, sha), "ultimo_commit": commit["commit"]["committer"]["date"],
                     "stato": cmp_["status"], "avanti_di": cmp_["ahead_by"],
                     "indietro_di": cmp_["behind_by"],
                     "mergeable_state": dettaglio.get("mergeable_state") or "unknown", "title": p["title"], "url": p["html_url"]})
    json.dump({"rami": rami}, sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    main()
