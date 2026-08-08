from __future__ import annotations
import argparse

from . import __version__
from .config import ConfigRepo
from .commands import export as export_cmd
from .commands import deploy as deploy_cmd
from .commands import backup as backup_cmd
from .commands import doctor as doctor_cmd
from .commands import sync as sync_cmd
from .commands import local as local_cmd
from .commands import configure as configure_cmd


def build_parser():
    p = argparse.ArgumentParser(
        prog="omniroute_wizzard",
        description="Gestion déclarative OmniRoute et déploiement multi-hôtes.",
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    p.add_argument("--config-dir", default="config", help="Répertoire de configuration (défaut: config)")

    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("show", help="Lister clients et serveurs déclarés.")
    s.set_defaults(func=cmd_show)

    s = sub.add_parser("export", help="Rendre la config d'un client dans un dossier.")
    s.add_argument("client")
    s.add_argument("--output")
    s.add_argument("--clean", action="store_true")
    s.set_defaults(func=export_cmd.run)

    s = sub.add_parser("deploy", help="Déployer un ou plusieurs clients sur un VPS par SSH.")
    s.add_argument("server")
    s.add_argument("--client")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(func=deploy_cmd.run)

    s = sub.add_parser("sync", help="Synchroniser la config déclarative vers un serveur.")
    s.add_argument("server")
    s.add_argument("--client")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(func=sync_cmd.run)

    s = sub.add_parser("doctor", help="Valider la configuration déclarative.")
    s.add_argument("--client")
    s.set_defaults(func=doctor_cmd.run)

    s = sub.add_parser("backup", help="Archiver le dossier config.")
    s.add_argument("--output")
    s.set_defaults(func=backup_cmd.run)


    s = sub.add_parser("local", help="Rendre la config et lancer un agent Docker local.")
    s.add_argument("client", choices=["hermes", "openclaw", "buzz"])
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--build", action="store_true")
    s.add_argument("--project-root", default=".")
    s.add_argument(
        "--omniroute-url",
        default="http://host.docker.internal:20128",
        help="URL OmniRoute vue depuis le conteneur.",
    )
    s.set_defaults(func=local_cmd.run)


    s = sub.add_parser("configure", help="Configurer un client local existant sans écraser les autres providers.")
    s.add_argument("client", choices=["vscode"])
    s.add_argument("--file", help="Chemin explicite du fichier de configuration cible.")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(func=configure_cmd.run)

    return p


def cmd_show(args):
    repo = ConfigRepo(args.config_dir)
    print("Clients:")
    for name in repo.list_clients():
        print(f"  - {name}")
    print("Servers:")
    for name in repo.list_servers():
        print(f"  - {name}")
    return 0


def main():
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
