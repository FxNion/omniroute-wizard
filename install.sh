#!/bin/sh
set -eu
DIR="$(CDPATH= cd -- "$(dirname "$0")" && pwd)"
cd "$DIR"

PYTHON="${PYTHON:-python3}"

"$PYTHON" - <<'PY'
import sys

if sys.version_info < (3, 10):
    raise SystemExit(
        f"Python >= 3.10 requis, trouvé {sys.version.split()[0]}. "
        "Relance avec PYTHON=/chemin/python3.10 ./install.sh"
    )
PY

if [ -x .venv/bin/python ]; then
    if ! .venv/bin/python - <<'PY'
import sys
raise SystemExit(0 if sys.version_info >= (3, 10) else 1)
PY
    then
        echo "Venv existant incompatible; recréation avec $PYTHON."
        rm -rf .venv
    fi
fi

"$PYTHON" -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e .
echo
echo "Installation terminée."
echo "  ./omniroute_wizzard --help"
echo "  ./omniroute_wizzard show"
echo "  ./omniroute_wizzard doctor"
