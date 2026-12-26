"""Shared Langfuse helpers: an authenticated JSON POST and the OpenTelemetry attribute encoder.

Keys come from LANGFUSE_BASE_URL, LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY, read at call time, so
importing this module needs no keys. Used by trigger_upload.py and tools/scenarios/upload.py.
"""

import base64
import json
import urllib.error
import urllib.request

from tools.config_resolver import require


class PostRefused(SystemExit):
    """Langfuse answered an error: a script exits with the text, a caller with its own exit code catches it."""


def _config() -> tuple[str, str]:
    try:
        url = require("LANGFUSE_BASE_URL").rstrip("/")
        pair = f"{require('LANGFUSE_PUBLIC_KEY')}:{require('LANGFUSE_SECRET_KEY')}"
    except KeyError as e:
        raise SystemExit(f"missing Langfuse setting {e.args[0]}") from e
    return url, "Basic " + base64.b64encode(pair.encode()).decode()


def post(path: str, body: object) -> tuple[int, str]:
    url, auth = _config()
    req = urllib.request.Request(
        url + path,
        json.dumps(body).encode(),
        method="POST",
        headers={"Authorization": auth, "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        raise PostRefused(f"{path} -> {e.code} {e.read().decode()[:500]}") from e


def attr(k: str, v: object) -> dict[str, object]:
    if isinstance(v, list):
        return {"key": k, "value": {"arrayValue": {"values": [{"stringValue": x} for x in v]}}}
    return {"key": k, "value": {"stringValue": v if isinstance(v, str) else json.dumps(v)}}
