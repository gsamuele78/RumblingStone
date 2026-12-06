"""rami_git.py: la CI di una PR si legge dall'ultimo run di ogni check."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rami_git  # noqa: E402


def run(id_, nome, conclusione, inizio, status="completed", app=15368):
    return {"id": id_, "name": nome, "status": status, "conclusion": conclusione,
            "started_at": inizio, "app": {"id": app}}


# I tre run di «Registro, README e nodo della PR» sulla testa 4a5d1be3 della #687
# (6/12): due rossi rimasti dai workflow run precedenti, l'ultimo verde.
RUN_687 = [
    run(145885709458, "Registro, README e nodo della PR", "failure", "2026-12-06T00:24:57Z"),
    run(145886616314, "Registro, README e nodo della PR", "success", "2026-12-06T00:26:36Z"),
    run(145885738047, "Registro, README e nodo della PR", "failure", "2026-12-06T00:25:29Z"),
    run(1, "pytest", "success", "2026-12-06T00:24:57Z"),
]


def finto_gh(runs):
    return lambda percorso: {"check_runs": runs}


def test_tiene_solo_l_ultimo_run_per_nome():
    ultimi = rami_git.ultimi_per_nome(RUN_687)
    assert len(ultimi) == 2
    registro = [x for x in ultimi if x["name"].startswith("Registro")][0]
    assert registro["conclusion"] == "success"


def test_ci_verde_se_l_ultimo_run_e_verde(monkeypatch):
    monkeypatch.setattr(rami_git, "gh", finto_gh(RUN_687))
    assert rami_git.ci("o/r", "4a5d1be3") == "SUCCESS"


def test_ci_rossa_se_l_ultimo_run_e_rosso(monkeypatch):
    runs = RUN_687 + [run(145886616399, "Registro, README e nodo della PR", "failure",
                          "2026-12-06T00:30:00Z")]
    monkeypatch.setattr(rami_git, "gh", finto_gh(runs))
    assert rami_git.ci("o/r", "4a5d1be3") == "FAILURE"


def test_ci_in_corso_se_l_ultimo_run_non_e_finito(monkeypatch):
    runs = RUN_687 + [run(145886616400, "pytest", None, "2026-12-06T00:31:00Z", status="queued")]
    monkeypatch.setattr(rami_git, "gh", finto_gh(runs))
    assert rami_git.ci("o/r", "4a5d1be3") == "PENDING"


def test_stesso_nome_di_app_diverse_restano_due_check():
    runs = [run(1, "build", "failure", "2026-12-06T00:00:00Z", app=1),
            run(2, "build", "success", "2026-12-06T00:01:00Z", app=2)]
    assert len(rami_git.ultimi_per_nome(runs)) == 2


def test_nessun_run_e_in_corso(monkeypatch):
    monkeypatch.setattr(rami_git, "gh", finto_gh([]))
    assert rami_git.ci("o/r", "abc") == "PENDING"


def test_solo_check_saltati_non_e_verde(monkeypatch):
    # Una PR dirty non fa partire la CI: restano solo check skipped, che non provano niente.
    runs = [run(1, "pytest", "skipped", "2026-12-06T00:00:00Z"),
            run(2, "lint", "neutral", "2026-12-06T00:00:00Z")]
    monkeypatch.setattr(rami_git, "gh", finto_gh(runs))
    assert rami_git.ci("o/r", "521624d6") == "SALTATI"


def test_saltati_accanto_a_verdi_resta_verde(monkeypatch):
    runs = [run(1, "pytest", "success", "2026-12-06T00:00:00Z"),
            run(2, "distribuzione", "skipped", "2026-12-06T00:00:00Z")]
    monkeypatch.setattr(rami_git, "gh", finto_gh(runs))
    assert rami_git.ci("o/r", "abc") == "SUCCESS"


def test_main_scrive_mergeable_state(monkeypatch, capsys):
    import json
    risposte = {
        "repos/o/r/pulls?state=open&per_page=100": [{"number": 559, "draft": True, "title": "ARC-08",
                                                     "html_url": "u", "head": {"sha": "s", "ref": "r"},
                                                     "base": {"ref": "main"}}],
        "repos/o/r/compare/main...s": {"status": "diverged", "ahead_by": 3, "behind_by": 40},
        "repos/o/r/commits/s": {"commit": {"committer": {"date": "2026-12-01T00:00:00Z"}}},
        "repos/o/r/pulls/559": {"mergeable_state": "dirty"},
        "repos/o/r/commits/s/check-runs?per_page=100": {"check_runs": [run(1, "pytest", "skipped", "x")]},
    }
    monkeypatch.setattr(rami_git, "gh", lambda percorso: risposte[percorso])
    monkeypatch.setattr(sys, "argv", ["rami_git.py", "--repo", "o/r"])
    rami_git.main()
    r = json.loads(capsys.readouterr().out)["rami"][0]
    assert r["mergeable_state"] == "dirty" and r["ci"] == "SALTATI"
