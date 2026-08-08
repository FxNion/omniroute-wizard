from __future__ import annotations
from pathlib import Path
import shutil

from ..adapters.registry import get_adapter
from ..config import ConfigRepo


def run(args):
    repo = ConfigRepo(args.config_dir)
    endpoint = repo.endpoint()
    client = repo.client(args.client)

    if not client:
        print(f"Client inconnu: {args.client}")
        return 2

    adapter = get_adapter(client.get("adapter", args.client))
    files = adapter.render(client, endpoint)

    out = Path(args.output or f"export/{args.client}")
    if out.exists() and args.clean:
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)

    for rel, content in files.items():
        target = out / rel.lstrip("/")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        print(f"✓ {target}")

    return 0
