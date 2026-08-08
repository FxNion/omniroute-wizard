#!/bin/sh
set -eu

REPO_URL="${1:-${OMNIROUTE_WIZZARD_REPO:-}}"
TARGET_DIR="${2:-omniroute_wizzard}"

if [ -z "$REPO_URL" ]; then
    echo "Usage: curl -fsSL <bootstrap.sh> | sh -s -- <repo-url> [target-dir]" >&2
    exit 2
fi

if [ -e "$TARGET_DIR" ]; then
    echo "Dossier déjà présent: $TARGET_DIR" >&2
    exit 2
fi

git clone "$REPO_URL" "$TARGET_DIR"
cd "$TARGET_DIR"
./install.sh
