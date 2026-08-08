from __future__ import annotations
import os
import re

SECRET_MARKERS = (
    "apikey", "api_key", "token", "secret", "password", "cookie",
    "authorization", "session", "psid",
)

ENV_PATTERN = re.compile(r"\$\{([A-Z0-9_]+)(?::-(.*?))?\}")


def is_sensitive_key(key: str) -> bool:
    compact = key.lower().replace("-", "").replace("_", "")
    return any(m.replace("_", "") in compact for m in SECRET_MARKERS)


def mask_secret(value):
    if value is None:
        return None
    if not isinstance(value, str):
        return "****"
    if len(value) <= 8:
        return "****"
    if len(value) <= 16:
        return value[:2] + "****" + value[-2:]
    return value[:6] + "****" + value[-4:]


def redact_sensitive(value):
    if isinstance(value, dict):
        return {
            k: mask_secret(v) if is_sensitive_key(str(k)) else redact_sensitive(v)
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [redact_sensitive(v) for v in value]
    return value


def expand_env(value):
    if isinstance(value, str):
        def repl(match):
            name = match.group(1)
            default = match.group(2)
            current = os.getenv(name)
            if current is not None:
                return current
            if default is not None:
                return default
            return match.group(0)
        return ENV_PATTERN.sub(repl, value)
    if isinstance(value, dict):
        return {k: expand_env(v) for k, v in value.items()}
    if isinstance(value, list):
        return [expand_env(v) for v in value]
    return value
