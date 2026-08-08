from __future__ import annotations
from datetime import datetime
from pathlib import Path
import tarfile


def run(args):
    src = Path(args.config_dir)
    if not src.exists():
        print(f"Répertoire absent: {src}")
        return 2

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    out = Path(args.output or f"backup-omniroute-wizzard-{stamp}.tar.gz")

    with tarfile.open(out, "w:gz") as tar:
        tar.add(src, arcname="config")

    print(f"✓ {out}")
    return 0
