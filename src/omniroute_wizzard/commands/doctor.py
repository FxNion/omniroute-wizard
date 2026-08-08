from __future__ import annotations

from ..adapters.registry import get_adapter
from ..config import ConfigRepo


def run(args):
    repo = ConfigRepo(args.config_dir)
    endpoint = repo.endpoint()
    rc = 0

    clients = [args.client] if args.client else repo.list_clients()

    for name in clients:
        cfg = repo.client(name)

        if not cfg:
            rc = 1
            print(f"✗ {name}")
            print("  - configuration client introuvable")
            continue

        adapter_name = cfg.get("adapter", name)

        try:
            adapter = get_adapter(adapter_name)
        except KeyError as exc:
            rc = 1
            print(f"✗ {name}")
            print(f"  - {exc}")
            continue

        errors = adapter.doctor(cfg, endpoint)

        if errors:
            rc = 1
            print(f"✗ {name}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"✓ {name}")

    return rc
