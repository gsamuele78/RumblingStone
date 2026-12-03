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
