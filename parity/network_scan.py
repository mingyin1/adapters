"""List every attempt an agent made to use the network, from the kept agent logs.

    python3 parity/network_scan.py RESULTS_DIR [--json OUT.json] [--markdown OUT.md]

Reads every `<side>/run<N>/shard<K>/logs/<ID>/claude-code.txt` under RESULTS_DIR (Claude
Code's stream-json output, the same on both sides) and finds the tool calls that could
reach the network: the WebFetch and WebSearch tools, and Bash commands or written files
that name a URL or use curl, wget, git's network commands, package installers, Python's
urllib, requests, http.client or socket. For each it keeps the command, the hosts it
names and the start of the tool's result, and marks results that hold fetched content
(an HTML page, a cloned repository, a JSON document longer than an error) so they can be
checked by hand. With the agent sandboxed to the model API, every attempt should fail.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

NETWORK_CODE = re.compile(
    r"https?://|\bcurl\b|\bwget\b|\bgit\s+(clone|fetch|pull|ls-remote|submodule)\b"
    r"|\bpip3?\s+install\b|\bnpm\s+(install|i)\b|\bapt(-get)?\s+install\b"
    r"|\burllib\b|\brequests\.|\bhttp\.client\b|\bsocket\.|\bhttpx\b|\baiohttp\b"
)
URL_HOST = re.compile(r"https?://([A-Za-z0-9.-]+)")
BARE_HOST = re.compile(r"\b((?:[a-z0-9-]+\.)+(?:com|org|net|io|gg|ai|dev|cn|co|app|wiki))\b", re.I)
# Signs that a tool result holds content fetched from the network.
CONTENT = re.compile(
    r"<!DOCTYPE|<html|Receiving objects|Resolving deltas|Successfully installed"
    r"|HTTP/[12](\.[01])? 200|\b200 OK\b|\"artist\"|labels\.jsonl",
    re.I,
)
IGNORED_HOSTS = {"www.w3.org"}


def text_of(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(c.get("text", "") if isinstance(c, dict) else str(c) for c in content)
    return json.dumps(content)


def scan_log(path: Path) -> list[dict]:
    uses: dict[str, dict] = {}
    order: list[str] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.startswith("{"):
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        message = event.get("message") or {}
        content = message.get("content") if isinstance(message, dict) else None
        if not isinstance(content, list):
            continue
        for item in content:
            if not isinstance(item, dict):
                continue
            if event.get("type") == "assistant" and item.get("type") == "tool_use":
                name, args = item.get("name", ""), item.get("input") or {}
                code = json.dumps(args, ensure_ascii=False)
                if name in ("WebFetch", "WebSearch") or NETWORK_CODE.search(code):
                    uses[item["id"]] = {"tool": name, "input": code}
                    order.append(item["id"])
            elif event.get("type") == "user" and item.get("type") == "tool_result":
                use = uses.get(item.get("tool_use_id"))
                if use is not None:
                    result = text_of(item.get("content"))
                    use["is_error"] = bool(item.get("is_error"))
                    use["result"] = result[:400]
                    use["content_received"] = bool(CONTENT.search(result))
    found = []
    for use_id in order:
        use = uses[use_id]
        hosts = set(URL_HOST.findall(use["input"])) | {
            h.lower() for h in BARE_HOST.findall(use["input"])
        }
        use["hosts"] = sorted(h.lower() for h in hosts if h.lower() not in IGNORED_HOSTS)
        use.setdefault("result", None)
        use.setdefault("is_error", None)
        use.setdefault("content_received", False)
        use["input"] = use["input"][:400]
        found.append(use)
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("results", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--markdown", type=Path)
    a = ap.parse_args()

    logs = sorted(a.results.glob("*/run*/shard*/logs/*/claude-code.txt"))
    rows = []
    for log in logs:
        side, run = log.parts[-6], log.parts[-5]
        for use in scan_log(log):
            rows.append({"side": side, "run": run, "task": log.parts[-2], **use})

    runs_by = defaultdict(set)
    attempts_by = defaultdict(int)
    content_by = defaultdict(int)
    agents_by = defaultdict(set)
    for log in logs:
        agents_by[log.parts[-6]].add((log.parts[-5], log.parts[-2]))
    for r in rows:
        runs_by[r["side"]].add((r["run"], r["task"]))
        attempts_by[r["side"]] += 1
        content_by[r["side"]] += r["content_received"]

    lines = [
        "| Side | Agent runs with logs | Runs that tried the network | Network tool calls | Results that look like fetched content |",
        "|---|---|---|---|---|",
    ]
    for side in sorted(agents_by):
        lines.append(
            f"| {side} | {len(agents_by[side])} | {len(runs_by[side])} | {attempts_by[side]} | {content_by[side]} |"
        )
    hosts = sorted({h for r in rows for h in r["hosts"]})
    lines += ["", f"Hosts named in those calls: {', '.join(hosts) if hosts else 'none'}."]
    flagged = [r for r in rows if r["content_received"]]
    if flagged:
        lines += ["", "Results that look like fetched content (check by hand):", ""]
        for r in flagged:
            excerpt = (r["result"] or "").replace("\n", " ").replace("|", "\\|")[:160]
            lines.append(f"- {r['side']} {r['run']} {r['task']} ({r['tool']}): `{excerpt}`")
    markdown = "\n".join(lines) + "\n"
    print(markdown)
    if a.json:
        a.json.write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if a.markdown:
        a.markdown.write_text(markdown, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
