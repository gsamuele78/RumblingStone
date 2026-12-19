# Aiuti della prova bats sugli .sh con i comandi di sistema finti (R-183, ADR-0171).
# Nessuna dipendenza oltre a bats-core, jq, git e tar: niente bats-support né bats-assert.

RADICE="$(cd "$BATS_TEST_DIRNAME/../../.." && pwd)"
ELENCO="$RADICE/plans/copertura-ci-sh-provati.json"

#: i comandi di sistema che non devono partire davvero in una prova
FINTI=(distrobox podman docker docker-compose nvidia-smi sudo apt-get apt
       curl wget ollama pip pip3 brew npm)
#: ciò che si copia nella copia del repo (le cartelle dei file provati)
COPIA=(scripts converters .claude/hooks .claude/settings.json .mcp.json
       skills/rumblingstone-debugging/references)

# Una prova che fallisce dice perché su stderr, dove bats la mostra.
fallisci() { printf '%s\n' "$*" >&2; return 1; }

# Uno script per riga, dall'unica fonte (l'elenco JSON che legge anche copertura_ci.py).
elenco_script() { jq -r '.script | keys[]' "$ELENCO"; }

# La copia del repo, la cartella dei finti e una HOME vuota, in $1.
prepara_ambiente() {
    local base=$1 repo="$1/repo" bin="$1/bin" voce
    mkdir -p "$repo" "$bin" "$base/home"
    for voce in "${COPIA[@]}"; do
        [ -e "$RADICE/$voce" ] || continue
        mkdir -p "$repo/$(dirname "$voce")"
        tar -C "$RADICE" -cf - --exclude=__pycache__ --exclude='*.png' --exclude='*.webp' \
            --exclude='*.pdf' --exclude='*.jpg' --exclude='*.pyc' --exclude=tests \
            --exclude=Old --exclude=homebrewery "$voce" | tar -C "$repo" -xf -
    done
    git init -q "$repo"
    # git resta quello vero (la prova lo usa), ma `clone` non esce in rete: uno script
    # che clona un repo remoto (homebrew-local/setup-docker.sh) sforava il limite
    # quando la rete era lenta (CI del 2026-12-19, R-161). Il clone fallisce e si registra.
    # Limite dichiarato: intercetta solo `git clone ...` con clone come primo argomento, non `git -C dir clone`.
    # Oggi nessuno script lo usa; chi lo introduce deve estendere questo finto.
    local git_vero
    git_vero="$(command -v git)"
    printf '#!/bin/sh\nif [ "$1" = clone ]; then echo "git $*" >> "$STUB_LOG"; exit 1; fi\nexec %s "$@"\n' \
        "$git_vero" > "$bin/git"
    chmod 755 "$bin/git"
    local nome
    for nome in "${FINTI[@]}"; do
        printf '#!/bin/sh\necho "%s $*" >> "$STUB_LOG"\nexit "${STUB_RC:-1}"\n' "$nome" > "$bin/$nome"
        chmod 755 "$bin/$nome"
    done
}
