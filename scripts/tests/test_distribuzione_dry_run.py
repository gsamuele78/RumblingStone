"""Le due verifiche pure della prova a secco (R-138)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import distribuzione_dry_run as d


def test_impostazioni_ok_e_mancanti():
    assert d.impostazioni({"allow_auto_merge": True, "allow_squash_merge": True}) == []
    assert d.impostazioni({"allow_auto_merge": False, "allow_squash_merge": True}) == ["auto-merge spento"]
    assert len(d.impostazioni({})) == 2


def test_regole_main():
    assert d.regole_main([{"type": "pull_request"}, {"type": "non_fast_forward"}]) == []
    assert d.regole_main([{"type": "pull_request"}]) == ["force push non bloccato su main"]
    assert len(d.regole_main([])) == 2


def test_token_da_ambiente_e_non_su_argv(monkeypatch, capsys):
    """Il token si legge da DISTRIB_TOKEN: su argv finirebbe nella lista dei processi."""
    visti = []

    def finto(cmd, **kw):
        visti.append((cmd, kw.get("env", {}).get("GH_TOKEN")))
        import subprocess
        out = '{"allow_auto_merge": true, "allow_squash_merge": true}' if cmd[2].endswith("Rumblingstone") else '[{"type":"pull_request"},{"type":"non_fast_forward"}]'
        return subprocess.CompletedProcess(cmd, 0, out, "")
    monkeypatch.setattr(d.subprocess, "run", finto)
    monkeypatch.setattr(d, "divergenza", lambda *a, **k: {"commit_nostri": 0})
    monkeypatch.setenv("DISTRIB_TOKEN", "sekret")
    assert d.main([]) == 0
    assert all("sekret" not in " ".join(c) for c, _ in visti)
    assert all(t == "sekret" for _, t in visti)
    assert "sekret" not in capsys.readouterr().out


def test_senza_token_esce_2(monkeypatch):
    monkeypatch.delenv("DISTRIB_TOKEN", raising=False)
    assert d.main([]) == 2


def test_errore_di_gh_non_fa_trapelare_il_token(monkeypatch, capsys):
    import subprocess

    def finto(cmd, **kw):
        return subprocess.CompletedProcess(cmd, 1, "", "HTTP 403 con sekret nel messaggio")
    monkeypatch.setattr(d.subprocess, "run", finto)
    monkeypatch.setenv("DISTRIB_TOKEN", "sekret")
    assert d.main([]) == 1
    out = capsys.readouterr().out
    assert "sekret" not in out and "HTTP 403" in out


def test_regole_main_chiamate_una_volta(monkeypatch):
    chiamate = []

    def finto(cmd, **kw):
        import subprocess
        chiamate.append(cmd[2])
        out = '{"allow_auto_merge": true, "allow_squash_merge": true}' if not cmd[2].endswith("main") else '[]'
        return subprocess.CompletedProcess(cmd, 0, out, "")
    monkeypatch.setattr(d.subprocess, "run", finto)
    monkeypatch.setattr(d, "divergenza", lambda *a, **k: {})
    monkeypatch.setenv("DISTRIB_TOKEN", "t")
    assert d.main([]) == 1
    assert sum(c.endswith("rules/branches/main") for c in chiamate) == 1
