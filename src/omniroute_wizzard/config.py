from __future__ import annotations
from pathlib import Path
import yaml

from .security import expand_env


class ConfigRepo:
    def __init__(self, root: str | Path = "config"):
        self.root = Path(root)

    def _load(self, path: Path):
        if not path.exists():
            return {}
        with path.open("r", encoding="utf-8") as fh:
            data = yaml.safe_load(fh) or {}
        if not isinstance(data, dict):
            raise ValueError(f"{path}: objet YAML attendu")
        return expand_env(data)

    def endpoint(self):
        return self._load(self.root / "endpoint.yaml")

    def combos(self):
        return self._load(self.root / "combos.yaml")

    def providers(self):
        return self._load(self.root / "providers.yaml")

    def client(self, name: str):
        return self._load(self.root / "clients" / f"{name}.yaml")

    def server(self, name: str):
        return self._load(self.root / "servers" / f"{name}.yaml")

    def list_clients(self):
        d = self.root / "clients"
        return sorted(p.stem for p in d.glob("*.yaml"))

    def list_servers(self):
        d = self.root / "servers"
        return sorted(p.stem for p in d.glob("*.yaml"))
