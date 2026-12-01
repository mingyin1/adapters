"""Check the TB_API_KEY secret against the parity API, without printing it.

    TB_API_KEY=... python3 parity/probe_api.py

Run by .github/workflows/parity-probe.yml when a parity run fails to authenticate. It
reports the shape of the secret value (length, prefix, whitespace, quotes; never the
value) and the HTTP status and error message of four small requests to BASE_URL from
config.env: the model list, an Anthropic-format message with the key in x-api-key (what
Claude Code sends with ANTHROPIC_API_KEY), the same with the key as a bearer token (what
it sends with ANTHROPIC_AUTH_TOKEN), and an OpenAI-format chat completion. Each message
request asks MODEL for at most 16 tokens.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan  # noqa: E402


def describe(key: str) -> None:
    stripped = key.strip()
    print("secret shape:")
    print(f"  length {len(key)} (after removing outer whitespace: {len(stripped)})")
    print(f"  starts with 'sk-': {stripped.startswith('sk-')}; times 'sk-' appears: {key.count('sk-')}")
    print(f"  outer whitespace: {key != stripped}; inner whitespace: {any(c.isspace() for c in stripped)}")
    quotes = any(c in key for c in "\"'`")
    print(f"  quotes: {quotes}; non-ASCII: {any(ord(c) > 127 for c in key)}")
    print(f"  only letters, digits and '-' after 'sk-': {stripped[3:].replace('-', '').isalnum()}")


def request(name: str, url: str, headers: dict, body: dict | None, secret: str) -> None:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            status, text = resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        status, text = exc.code, exc.read().decode("utf-8", "replace")
    except Exception as exc:  # network errors
        status, text = None, f"{type(exc).__name__}: {exc}"
    if secret:
        text = text.replace(secret, "[REDACTED]")
    if name == "model list" and status == 200:
        try:
            ids = sorted(m.get("id", "") for m in json.loads(text).get("data", []))
            text = f"{len(ids)} models; deepseek: {[i for i in ids if 'deepseek' in i]}"
        except (ValueError, AttributeError):
            pass
    print(f"{name}: HTTP {status}: {' '.join(text.split())[:400]}")


def main() -> None:
    cfg = plan.read_config()
    raw = os.environ.get("TB_API_KEY", "")
    if not raw:
        print("TB_API_KEY is empty")
        return
    describe(raw)
    key = raw.strip()
    base, model = cfg["BASE_URL"].rstrip("/"), cfg["MODEL"]
    print(f"endpoint {base}, model {model}")
    message = {"model": model, "max_tokens": 16, "messages": [{"role": "user", "content": "Reply with OK."}]}
    anthropic = {"content-type": "application/json", "anthropic-version": "2023-06-01"}
    request("model list", f"{base}/v1/models", {"Authorization": f"Bearer {key}"}, None, key)
    request("anthropic, x-api-key", f"{base}/v1/messages", {**anthropic, "x-api-key": key}, message, key)
    request("anthropic, bearer", f"{base}/v1/messages", {**anthropic, "Authorization": f"Bearer {key}"}, message, key)
    request("openai, bearer", f"{base}/v1/chat/completions",
            {"content-type": "application/json", "Authorization": f"Bearer {key}"}, message, key)


if __name__ == "__main__":
    main()
