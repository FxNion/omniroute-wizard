from __future__ import annotations
import json
from .base import Adapter


class BuzzAdapter(Adapter):
    name = "buzz"

    def render(self, client_cfg, endpoint):
        main = client_cfg.get("model", "dev")
        lines = [
            "export BUZZ_AGENT_PROVIDER=openai",
            f"export OPENAI_COMPAT_API_KEY={json.dumps(endpoint.get('api_key', '${OMNIROUTE_API_KEY}'))}",
            f"export OPENAI_COMPAT_MODEL={json.dumps(main)}",
            f"export OPENAI_COMPAT_BASE_URL={json.dumps(endpoint['url'].rstrip('/') + '/v1')}",
            "export OPENAI_COMPAT_API=chat",
            "",
        ]
        return {client_cfg.get("target", ".config/buzz/omniroute.env"): "\n".join(lines)}
