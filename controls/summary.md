# TavernBench grading controls

After the change to a separate verifier container and a model-API-only agent network (adapter commit
`5ebb1ef`), with Harbor 0.27.0 and Docker on GitHub-hosted Ubuntu runners
([`tavernbench-controls.yml`](https://github.com/mingyin1/adapters/blob/parity-ci/.github/workflows/tavernbench-controls.yml),
[`make_controls.py`](https://github.com/mingyin1/adapters/blob/parity-ci/parity/make_controls.py)).

| Control | Split | Tasks | Trials | Exceptions | Rewards | Expected | Result | Workflow run |
|---|---|---|---|---|---|---|---|---|
| oracle (reference answer) | eval | 368 | 368 | 0 | 1: 368 | 1 on every task | passed | [49205038749](https://github.com/mingyin1/adapters/actions/runs/49205038749) |
| oracle (reference answer) | full | 960 | 960 | 0 | 1: 960 | 1 on every task | passed | [49197969747](https://github.com/mingyin1/adapters/actions/runs/49197969747) (3 shards) |
| nop (no answer) | eval | 368 | 368 | 0 | 0: 368 | 0 on every task | passed | [49197969747](https://github.com/mingyin1/adapters/actions/runs/49197969747) |
| wrong (well-formed wrong answer) | eval | 368 | 368 | 0 | 0: 368 | 0 on every task | passed | [49197969747](https://github.com/mingyin1/adapters/actions/runs/49197969747) |
| wrong (well-formed wrong answer) | full | 960 | 960 | 0 | 0: 960 | 0 on every task | passed | [49197969747](https://github.com/mingyin1/adapters/actions/runs/49197969747) (shards 1, 2), [49205038749](https://github.com/mingyin1/adapters/actions/runs/49205038749) (shard 3) |

The wrong answer of a task is, for the `value_*` rules, the label's lowest-valued option (worse than the best
by more than the tolerance; 96 `eval` and 288 `full` tasks), and otherwise the reference answer of another task
of the same scenario that the task's scorer marks wrong (272 and 672 tasks); `wrong-answers-*.jsonl` lists them.
In run 49197969747 the jobs for the oracle on `eval` and for wrong answers on `full` shard 3 were stopped by
hand while still running (288 of 368 and 296 of 320 trials done, all as expected) and were run again in
49205038749. `run-49205038749/` holds that run's per-check results and table images.

## Network canary

[`tavernbench-network.yml`](https://github.com/mingyin1/adapters/blob/parity-ci/.github/workflows/tavernbench-network.yml),
workflow run [49199726021](https://github.com/mingyin1/adapters/actions/runs/49199726021): Harbor's oracle runs,
in the agent phase of task `r1-000`, a probe that tries HTTPS and HTTP on each host without following redirects,
then writes the reference answer.

| Agent allowlist | Hosts that answered | Refused | `/tests` in the agent's container | Reward, verifier |
|---|---|---|---|---|
| `--allow-agent-host app.ppapi.ai` (what Harbor adds for Claude Code with the parity API) | `app.ppapi.ai` (301 on HTTP, 307 on HTTPS) | api.anthropic.com, github.com, raw.githubusercontent.com, codeload.github.com, huggingface.co, pypi.org, www.google.com, 1.1.1.1 | absent | 1, separate |
| none | none | all of the above and `app.ppapi.ai` | absent | 1, separate |

Each parity job ran the same probe before its agents started (`network_check.txt` in each job's folder).
