from .hermes import HermesAdapter
from .openclaw import OpenClawAdapter
from .buzz import BuzzAdapter
from .vscode import VSCodeAdapter

REGISTRY = {
    "hermes": HermesAdapter(),
    "openclaw": OpenClawAdapter(),
    "buzz": BuzzAdapter(),
    "vscode": VSCodeAdapter(),
}

def get_adapter(name: str):
    try:
        return REGISTRY[name]
    except KeyError:
        raise KeyError(f"Adapter inconnu: {name}. Disponibles: {', '.join(sorted(REGISTRY))}")
