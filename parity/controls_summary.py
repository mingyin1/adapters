"""Summarize the grading controls from their per-check result files.

    python3 parity/controls_summary.py DIR [DIR ...]

Each DIR is searched for the `tavernbench-<check>-<split>-shard<K>of<N>.json` files that
the TavernBench controls workflow writes, one per job. A check run more than once (for
example a job that was interrupted and run again) is counted once, from its last
complete result. Prints a Markdown table: per control and split, the tasks, trials,
exceptions, rewards and whether every shard passed.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path


def main() -> int:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    latest: dict[tuple, dict] = {}
    for root in map(Path, sys.argv[1:]):
        for path in sorted(root.rglob("tavernbench-*-shard*of*.json")):
            record = json.loads(path.read_text(encoding="utf-8"))
            key = (record["check"], record["split"], record["shard"], record["shards"])
            # A complete result wins over an interrupted one; later directories win ties.
            if key not in latest or record.get("trials", 0) >= latest[key].get("trials", 0):
                latest[key] = record

    groups: dict[tuple, dict] = defaultdict(lambda: {
        "tasks": 0, "trials": 0, "errors": 0, "rewards": defaultdict(int), "passed": True,
        "shards": set(), "of": None, "expected": None, "sha": set(), "harbor": set()})
    for (check, split, shard, shards), r in latest.items():
        g = groups[(check, split)]
        g["tasks"] += r["tasks"]
        g["trials"] += r.get("trials", 0)
        g["errors"] += r.get("errors", 0)
        g["passed"] &= bool(r.get("passed"))
        g["shards"].add(shard)
        g["of"] = shards
        g["expected"] = r["expected_reward"]
        g["sha"].add(r["adapter_sha"][:7])
        g["harbor"].add(r.get("harbor", "?"))
        for value, count in (r.get("rewards") or {}).items():
            g["rewards"][value] += count

    order = {"oracle": 0, "nop": 1, "wrong": 2, "broken": 3, "surrogate": 4, "surrogate-extra": 5}
    print("| Control | Split | Tasks | Trials | Exceptions | Rewards | Expected | Result |")
    print("|---|---|---|---|---|---|---|---|")
    all_passed = True
    for (check, split), g in sorted(groups.items(), key=lambda kv: (order.get(kv[0][0], 9), kv[0][1])):
        complete = len(g["shards"]) == g["of"]
        passed = g["passed"] and complete
        all_passed &= passed
        rewards = ", ".join(f"{float(k):g}: {v}" for k, v in sorted(g["rewards"].items()))
        verdict = "passed" if passed else "FAILED"
        if not complete:
            verdict += f" (shards {sorted(g['shards'])} of {g['of']})"
        expected = ("no reward on any task" if check == "broken"
                    else f"{g['expected']:g} on every task")
        print(f"| {check} | {split} | {g['tasks']} | {g['trials']} | {g['errors']} | {rewards or 'none'} | "
              f"{expected} | {verdict} |")
    shas = sorted({s for g in groups.values() for s in g["sha"]})
    harbors = sorted({h for g in groups.values() for h in g["harbor"]})
    print(f"\nAdapter commit {', '.join(shas)} · Harbor {', '.join(harbors)} · Docker on GitHub-hosted Ubuntu runners.")
    return 0 if all_passed and groups else 1


if __name__ == "__main__":
    sys.exit(main())
