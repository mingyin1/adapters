"""Assemble the parity and oracle results for harborframework/parity-experiments.

    python3 parity/make_hf_bundle.py --artifacts DIR --out DIR

DIR holds the downloaded workflow artifacts, one folder each:
parity-original-run<N>-shard<K> and parity-harbor-run<N>-shard<K> (collected results),
jobdir-harbor-run<N>-shard<K> (Harbor's job directories), tavernbench-oracle-eval
(the oracle job) and, if present, controls (the controls workflow's summary and results).
Writes <out>/adapters/tavernbench/ in the layout of the adapter docs' step 7:

    README.md, config.yaml
    original_parity/run<N>/shard<K>/   answers, graded answers, scorer output, agent logs
    harbor_parity/run<N>/shard<K>/     Harbor's job directory (Claude Code's session
                                       folders left out; claude-code.txt holds the
                                       whole stream)
    oracle/                            the oracle job on the 368 eval tasks
    controls/                          oracle, nop, wrong-answer and network-canary results
    results_collection/result_{original,harbor}_trial<N>.json
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
from pathlib import Path

ADAPTER = "tavernbench"
RUNS = (1, 2, 3)
ARTIFACT = re.compile(r"(parity-original|parity-harbor|jobdir-harbor)-run(\d+)-shard(\d+)")


def read_jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def mean_sem(values: list[float]) -> str:
    mean = sum(values) / len(values)
    sem = math.sqrt(sum((x - mean) ** 2 for x in values) / (len(values) * (len(values) - 1)))
    return f"{mean:.2f} ± {sem:.2f}"


def copy(src: Path, dest: Path, ignore=None) -> None:
    shutil.copytree(src, dest, ignore=ignore, dirs_exist_ok=True)


def run_results(artifacts: Path, side: str, run: int) -> tuple[dict, list[dict], list[dict]]:
    """Per-task outcome, metas and per-shard scorer/job results of one run of one side."""
    outcome, metas, shard_results = {}, [], []
    for shard_dir in sorted(artifacts.glob(f"parity-{side}-run{run}-shard*")):
        meta = json.loads((shard_dir / "meta.json").read_text())
        metas.append(meta)
        if side == "original":
            score = json.loads((shard_dir / "score.json").read_text())
            shard_results.append(score["summary"])
            outcome.update({item["id"]: item["correct"] for item in score["items"]})
        else:
            if (shard_dir / "job_result.json").is_file():
                shard_results.append(json.loads((shard_dir / "job_result.json").read_text()))
            for row in read_jsonl(shard_dir / "trials.jsonl"):
                outcome[row["id"]] = int(row["reward"] or 0) if row["reward_valid"] else 0
    ids = sorted({i for meta in metas for i in meta["ids"]})
    missing = [i for i in ids if i not in outcome]
    if missing:
        raise SystemExit(f"{side} run {run}: no result for {missing}")
    return {i: outcome[i] for i in ids}, metas, shard_results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--artifacts", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    root = args.out / "adapters" / ADAPTER
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    no_sessions = shutil.ignore_patterns("sessions", ".DS_Store", "__pycache__")

    for artifact in sorted(p for p in args.artifacts.iterdir() if p.is_dir()):
        match = ARTIFACT.fullmatch(artifact.name)
        if not match:
            continue
        kind, run, shard = match.group(1), int(match.group(2)), int(match.group(3))
        if run not in RUNS:
            continue
        if kind == "parity-original":
            copy(artifact, root / "original_parity" / f"run{run}" / f"shard{shard}", no_sessions)
        elif kind == "jobdir-harbor":
            copy(artifact, root / "harbor_parity" / f"run{run}" / f"shard{shard}", no_sessions)

    oracle = args.artifacts / "tavernbench-oracle-eval"
    if not oracle.is_dir():
        raise SystemExit("the oracle artifact tavernbench-oracle-eval is missing")
    copy(oracle, root / "oracle", no_sessions)
    controls = args.artifacts / "controls"
    if controls.is_dir():
        copy(controls, root / "controls")

    collection = root / "results_collection"
    collection.mkdir()
    summary = {}
    for side in ("original", "harbor"):
        accuracies = []
        for run in RUNS:
            outcome, metas, shard_results = run_results(args.artifacts, side, run)
            accuracy = round(100 * sum(outcome.values()) / len(outcome), 2)
            accuracies.append(accuracy)
            record = {
                "side": side,
                "trial": run,
                "metric": "accuracy (%)",
                "accuracy": accuracy,
                "n_tasks": len(outcome),
                "n_correct": sum(outcome.values()),
                "settings": metas[0]["fingerprint"],
                "workflow_runs": sorted({m["workflow_run"] for m in metas if m.get("workflow_run")}),
                "per_task": outcome,
                ("scorer_summary_per_shard" if side == "original" else "harbor_job_result_per_shard"): shard_results,
            }
            (collection / f"result_{side}_trial{run}.json").write_text(json.dumps(record, indent=1) + "\n")
        summary[side] = accuracies
    print(json.dumps(summary))

    (root / "config.yaml").write_text(
        """# Harbor side of the TavernBench parity runs (both sides used the same agent settings).
job_name: tavernbench-parity-claude-code-deepseek-v4.1-flash
jobs_dir: jobs
n_attempts: 1
timeout_multiplier: 1.0
orchestrator:
  type: local
  n_concurrent_trials: 4
environment:
  type: docker
agent:
  name: claude-code
  model_name: anthropic/deepseek-v4.1-flash
  kwargs:
    version: 2.1.330
    disable_web_search: true
  env:
    ANTHROPIC_API_KEY: ${ANTHROPIC_API_KEY}
    ANTHROPIC_BASE_URL: https://app.ppapi.ai
datasets:
  - path: datasets/tavernbench-parity   # uv run tavernbench --split parity
"""
    )
    o, h = summary["original"], summary["harbor"]
    (root / "README.md").write_text(
        f"""# TavernBench parity experiments

Adapter: [harbor-index/adapters#34](https://github.com/harbor-index/adapters/pull/34) (`src/tavernbench`).
Benchmark: [MCG-NJU/AutoTavern](https://github.com/MCG-NJU/AutoTavern), tag `v1.0.0`.

**Setup.** Claude Code 2.1.330 (`disable_web_search=true`) with `deepseek-v4.1-flash` (served as
`deepseek-v4-1-flash-261017`) through the parity API's Anthropic-compatible endpoint, on the adapter's 30-task
`parity` subset of the 368-task `eval` split, three runs per side. Original side: `tavernbench/run_agent.py` on the
[`harbor-parity`](https://github.com/mingyin1/AutoTavern/tree/harbor-parity) branch of a fork of AutoTavern, which runs
Claude Code as Harbor's `claude-code` agent does and scores `/app/answer.json` with the unchanged
`tavernbench.score`. Harbor side: Harbor 0.27.0 with Docker. Both sides ran on GitHub-hosted Ubuntu runners, at
the same time for each run ([workflow](https://github.com/mingyin1/adapters/tree/parity-ci/parity)).

**Isolation.** While the agent ran, it could reach only the model API, on both sides: on Harbor through the
tasks' `[agent] network_mode = "allowlist"` (Harbor adds the agent's inference host, here `app.ppapi.ai`), on the
original side through Harbor's own Docker egress-control sidecar with the same host. Each job checked this from
inside a task container before its agents started. Harbor graded in a separate verifier container that received
only `/app/answer.json`. An earlier set of runs, made before these limits, is not used: some agents used the open
internet there, and one copied its task's label from the upstream repository.

**Results** (accuracy, %, per run): original {o}, mean ± SEM {mean_sem(o)}; Harbor {h}, mean ± SEM {mean_sem(h)}.

| Folder | Content |
|---|---|
| `original_parity/run<N>/shard<K>/` | `answers.jsonl` from `run_agent.py`, `graded_answers.jsonl` (Harbor's error policy applied), `score.json` from `tavernbench.score`, `meta.json`, and each task's Claude Code output in `logs/<id>/claude-code.txt` |
| `harbor_parity/run<N>/shard<K>/` | Harbor's job directory; Claude Code's session folders are left out, as `agent/claude-code.txt` holds the whole stream |
| `oracle/` | the oracle job on all 368 `eval` tasks (reward 1.0 on all), with its summary image |
| `controls/` | the grading controls: oracle on `eval` and `full`, `nop` and well-formed wrong answers (reward 0 on every task), and the network canary |
| `results_collection/` | per run and side: accuracy, per-task outcome, settings and the workflow run |

Each run used two shards of 15 tasks per side. Secret values were removed from every file before upload.
The 10-task pilot (`runs/pilot-isolated`), the summaries and a list of every network attempt in the agent logs
(`runs/parity-isolated/network_use.md`) are on the
[`parity-results`](https://github.com/mingyin1/adapters/tree/parity-results) branch of the adapter author's fork.
"""
    )
    count = sum(1 for p in root.rglob("*") if p.is_file())
    size = sum(p.stat().st_size for p in root.rglob("*") if p.is_file())
    print(f"{count} files, {size / 1e6:.1f} MB in {root}")


if __name__ == "__main__":
    main()
