from __future__ import annotations

from datetime import datetime
from pathlib import Path
import json
import shutil

from ..adapters.vscode import omniroute_block
from ..config import ConfigRepo


def _backup(path: Path) -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = path.with_name(path.name + f".bak-{stamp}")
    shutil.copy2(path, backup)
    return backup


def _find_vscode_file() -> Path | None:
    home = Path.home()
    candidates = [
        home / "Library" / "Application Support" / "Code" / "User" / "chatLanguageModels.json",
        home / "Library" / "Application Support" / "Code - Insiders" / "User" / "chatLanguageModels.json",
        home / ".config" / "Code" / "User" / "chatLanguageModels.json",
        home / ".config" / "Code - Insiders" / "User" / "chatLanguageModels.json",
    ]
    return next((p for p in candidates if p.exists()), None)


def _configure_vscode(args) -> int:
    repo = ConfigRepo(args.config_dir)
    endpoint = repo.endpoint()
    cfg = repo.client("vscode")

    path = Path(args.file).expanduser() if args.file else _find_vscode_file()
    if not path:
        print("Fichier chatLanguageModels.json introuvable.")
        print("Utilise --file /chemin/vers/chatLanguageModels.json")
        return 2

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"JSON invalide dans {path}: {exc}")
        return 2

    if not isinstance(data, list):
        print(f"{path}: une liste JSON est attendue à la racine.")
        return 2

    block = omniroute_block(endpoint, cfg)
    merged = [
        item for item in data
        if not (isinstance(item, dict) and item.get("name") == "OmniRoute")
    ]
    merged.append(block)

    print(f"VS Code : {path}")
    print("OmniRoute models:")
    for model in block["models"]:
        print(f"  - {model['id']:<14} → {model['name']}")

    if args.dry_run:
        print("DRY-RUN : aucun fichier modifié.")
        return 0

    backup = _backup(path)
    path.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"✓ backup : {backup}")
    print("✓ bloc OmniRoute remplacé ; Gemini/Copilot et les autres providers sont conservés.")
    print("Dans VS Code : Developer: Reload Window")
    return 0


def run(args) -> int:
    if args.client == "vscode":
        return _configure_vscode(args)
    print(f"Client configure non supporté dans cette version: {args.client}")
    return 2
