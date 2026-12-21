"""Plugin di esempio (R-312): gli hook pluggy che il contratto prevede.

Non si carica da nessuna parte finché R-236 non costruisce il caricatore: serve
a mostrare la forma. Un hook che il plugin non implementa non è un errore.
"""
from __future__ import annotations


def dm_registra(registro):
    """Aggiunge i comandi del plugin al registro (R-311)."""


def dm_verifica():
    """Il controllo di salute: un elenco di {controllo, stato, motivo, luogo}."""
    return [{"controllo": "esempio.sempre_ok", "stato": "ok", "motivo": "nessuna dipendenza", "luogo": ""}]


def dm_su_sessione_chiusa(esito):
    """Chiamato a fine sessione; l'esempio non fa niente."""
