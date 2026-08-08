from __future__ import annotations
import yaml
from .base import Adapter


class HermesAdapter(Adapter):
    name = "hermes"

    def render(self, client_cfg, endpoint):
        model = client_cfg.get("model", "dev")
        payload = {
            "model": {
                "default": model,
                "provider": "custom",
                "base_url": endpoint["url"].rstrip("/") + "/v1",
                "api_key": endpoint.get("api_key", "${OMNIROUTE_API_KEY}"),
            }
        }
        return {client_cfg.get("target", ".hermes/config.yaml"):
                yaml.safe_dump(payload, sort_keys=False, allow_unicode=True)}

    def doctor(self, client_cfg, endpoint):
        errors = []
        if not endpoint.get("url"):
            errors.append("endpoint.url manquant")
        return errors
