from __future__ import annotations
from datetime import datetime
from pathlib import Path
import os
import shlex
import subprocess
import tempfile

from ..adapters.registry import get_adapter
from ..config import ConfigRepo


def _ssh_target(server):
    return f"{server.get('user', 'root')}@{server['host']}"


def _ssh_base(server):
    return ["ssh", "-p", str(server.get("port", 22)), _ssh_target(server)]


def _scp_base(server):
    return ["scp", "-P", str(server.get("port", 22))]


def _run(cmd, dry_run=False):
    print("$", " ".join(shlex.quote(str(x)) for x in cmd))
    if dry_run:
        return 0
    return subprocess.run(cmd, check=False).returncode


def run(args):
    repo = ConfigRepo(args.config_dir)
    endpoint = repo.endpoint()
    server = repo.server(args.server)

    if not server:
        print(f"Serveur inconnu: {args.server}")
        return 2

    client_names = server.get("clients", [])
    if args.client:
        client_names = [args.client]

    if not client_names:
        print("Aucun client à déployer.")
        return 0

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    target_dir = server.get("target_dir", "~/.config/omniroute-wizzard")
    remote_stage = f"{target_dir}/staging-{stamp}"

    if _run(_ssh_base(server) + [f"mkdir -p {shlex.quote(remote_stage)}"], args.dry_run):
        return 1

    with tempfile.TemporaryDirectory() as td:
        local_root = Path(td)

        for name in client_names:
            cfg = repo.client(name)
            if not cfg:
                print(f"Client inconnu: {name}")
                return 2

            adapter = get_adapter(cfg.get("adapter", name))
            files = adapter.render(cfg, endpoint)

            for rel, content in files.items():
                p = local_root / name / rel.lstrip("/")
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(content, encoding="utf-8")

        if _run(_scp_base(server) + ["-r", str(local_root) + "/.", f"{_ssh_target(server)}:{remote_stage}/"], args.dry_run):
            return 1

    # Atomic-ish install with remote backups.
    script = f"""
set -eu
STAMP={shlex.quote(stamp)}
STAGE={shlex.quote(remote_stage)}
for CLIENTDIR in "$STAGE"/*; do
  [ -d "$CLIENTDIR" ] || continue
  find "$CLIENTDIR" -type f | while read SRC; do
    REL="${{SRC#$CLIENTDIR/}}"
    DST="$HOME/$REL"
    mkdir -p "$(dirname "$DST")"
    if [ -f "$DST" ]; then
      cp -p "$DST" "$DST.bak-$STAMP"
    fi
    cp "$SRC" "$DST"
  done
done
rm -rf "$STAGE"
"""
    if _run(_ssh_base(server) + [script], args.dry_run):
        return 1

    for cmd in server.get("restart", []) or []:
        _run(_ssh_base(server) + [cmd], args.dry_run)

    for cmd in server.get("healthcheck", []) or []:
        rc = _run(_ssh_base(server) + [cmd], args.dry_run)
        if rc:
            print(f"✗ healthcheck: {cmd}")
            return rc

    print("✓ déploiement terminé")
    return 0
