from __future__ import annotations

from .base import Adapter


def omniroute_block(endpoint: dict, client_cfg: dict) -> dict:
    """Build only the OmniRoute provider block for VS Code Custom Endpoint."""
    base_url = endpoint.get("url", "http://localhost:20128").rstrip("/")
    api_key = endpoint.get("api_key", "sk_omniroute")

    coding = client_cfg.get("model", "auto/coding")
    reasoning = client_cfg.get("reasoning_model", "auto")
    fast = client_cfg.get("fast_model", "auto/fast")

    return {
        "name": "OmniRoute",
        "vendor": "customendpoint",
        "apiKey": api_key,
        "apiType": "chat-completions",
        "models": [
            {
                "id": coding,
                "name": "OmniRoute Coding",
                "url": f"{base_url}/v1/chat/completions",
                "toolCalling": True,
                "vision": True,
                "contextWindow": 256000,
                "maxOutputTokens": 32768,
            },
            {
                "id": reasoning,
                "name": "OmniRoute Reasoning",
                "url": f"{base_url}/v1/chat/completions",
                "toolCalling": True,
                "vision": True,
                "contextWindow": 256000,
                "maxOutputTokens": 32768,
            },
            {
                "id": fast,
                "name": "OmniRoute Fast",
                "url": f"{base_url}/v1/chat/completions",
                "toolCalling": True,
                "vision": True,
                "contextWindow": 128000,
                "maxOutputTokens": 16384,
            },
        ],
    }


class VSCodeAdapter(Adapter):
    name = "vscode"

    def render(self, client_cfg: dict, endpoint: dict) -> dict[str, str]:
        # The actual merge into chatLanguageModels.json is intentionally done
        # by `configure vscode`, so Gemini/Copilot blocks are preserved.
        # render() is still implemented so this adapter is valid in the v3 registry.
        import json

        target = client_cfg.get(
            "target",
            "Library/Application Support/Code/User/chatLanguageModels.json",
        )
        return {
            target: json.dumps(
                [omniroute_block(endpoint, client_cfg)],
                indent=2,
                ensure_ascii=False,
            ) + "\n"
        }

    def doctor(self, client_cfg: dict, endpoint: dict) -> list[str]:
        errors = []

        if not endpoint.get("url"):
            errors.append("endpoint.url manquant")

        expected = {
            "model": "auto/coding",
            "reasoning_model": "auto",
            "fast_model": "auto/fast",
        }

        for key, recommended in expected.items():
            value = client_cfg.get(key)
            if not value:
                errors.append(f"{key} manquant (recommandé: {recommended})")

        return errors
