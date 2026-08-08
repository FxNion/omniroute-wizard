from __future__ import annotations
import json
from .base import Adapter


class OpenClawAdapter(Adapter):
    name = "openclaw"

    def render(self, client_cfg, endpoint):
        main = client_cfg.get("model", "dev")
        reasoning = client_cfg.get("reasoning_model", "reasoning")
        fast = client_cfg.get("fast_model", "dev-fast")

        payload = {
            "models": {
                "mode": "merge",
                "providers": {
                    "omniroute": {
                        "baseUrl": endpoint["url"].rstrip("/") + "/v1",
                        "apiKey": endpoint.get("api_key", "${OMNIROUTE_API_KEY}"),
                        "api": "openai-completions",
                        "models": [
                            {"id": main, "name": f"OmniRoute {main}"},
                            {"id": reasoning, "name": f"OmniRoute {reasoning}"},
                            {"id": fast, "name": f"OmniRoute {fast}"},
                        ],
                    }
                },
            },
            "agents": {
                "defaults": {
                    "model": {"primary": f"omniroute/{main}"},
                    "models": {
                        f"omniroute/{main}": {},
                        f"omniroute/{reasoning}": {},
                        f"omniroute/{fast}": {},
                    },
                }
            },
        }

        return {client_cfg.get("target", ".openclaw/openclaw.json"):
                json.dumps(payload, indent=2, ensure_ascii=False) + "\n"}
