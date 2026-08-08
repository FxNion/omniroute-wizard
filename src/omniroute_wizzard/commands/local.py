from __future__ import annotations

from pathlib import Path
import os
import shlex
import subprocess

from ..adapters.registry import get_adapter
from ..config import ConfigRepo


def _run(cmd, cwd=None, env=None, dry_run=False):
    print("$", " ".join(shlex.quote(str(x)) for x in cmd))
    if dry_run:
        return 0
    return subprocess.run(cmd, cwd=cwd, env=env, check=False).returncode


def run(args):
    repo = ConfigRepo(args.config_dir)
    client = repo.client(args.client)

    if not client:
        print(f"Client inconnu: {args.client}")
        return 2

    adapter = get_adapter(client.get("adapter", args.client))

    endpoint = dict(repo.endpoint())
    endpoint["url"] = args.omniroute_url or "http://host.docker.internal:20128"

    files = adapter.render(client, endpoint)

    project_root = Path(args.project_root).resolve()
    render_root = project_root / "runtime" / args.client

    for rel, content in files.items():
        target = render_root / rel.lstrip("/")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        print(f"✓ rendu : {target}")

    compose_dir = project_root / "docker" / "agents" / args.client
    compose_file = compose_dir / "docker-compose.yml"
    if not compose_file.exists():
        print(f"Compose absent: {compose_file}")
        return 2

    env = os.environ.copy()
    env.update({
        "HERMES_CONFIG_DIR": str((render_root / ".hermes").resolve()),
        "OPENCLAW_CONFIG_DIR": str((render_root / ".openclaw").resolve()),
        "BUZZ_CONFIG_DIR": str((render_root / ".config" / "buzz").resolve()),
    })

    cmd = ["docker", "compose", "-f", str(compose_file), "up", "-d"]
    if args.build:
        cmd.append("--build")

    rc = _run(cmd, cwd=compose_dir, env=env, dry_run=args.dry_run)
    if rc:
        return rc

    if not args.dry_run:
        print(f"✓ agent local démarré : {args.client}")

    return 0
