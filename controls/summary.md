# TavernBench grading controls

## Current tasks

Adapter commit `1d35be5` (the score record is strict JSON; every answer file is scored, whatever it holds,
`db65f0d`; grader failures leave no reward, `d815238`; separate verifier and model-API-only agent network, `5ebb1ef`), Harbor 0.27.0, Docker on GitHub-hosted
Ubuntu runners
([`tavernbench-controls.yml`](https://github.com/mingyin1/adapters/blob/parity-ci/.github/workflows/tavernbench-controls.yml),
[`make_controls.py`](https://github.com/mingyin1/adapters/blob/parity-ci/parity/make_controls.py)).

| Control | Split | Tasks | Scored trials | Exceptions | Rewards | Expected | Result | Workflow run |
|---|---|---|---|---|---|---|---|---|
| oracle (reference answer) | eval | 368 | 368 | 0 | 1: 368 | 1 on every task | passed | [49810128989](https://github.com/mingyin1/adapters/actions/runs/49810128989) |
| oracle (reference answer) | full | 960 | 960 | 0 | 1: 960 | 1 on every task | passed | [49810128989](https://github.com/mingyin1/adapters/actions/runs/49810128989) (3 shards) |
| nop (no answer) | eval | 368 | 368 | 0 | 0: 368 | 0 on every task | passed | [49810128989](https://github.com/mingyin1/adapters/actions/runs/49810128989) |
| wrong (well-formed wrong answer) | eval | 368 | 368 | 0 | 0: 368 | 0 on every task | passed | [49810128989](https://github.com/mingyin1/adapters/actions/runs/49810128989) |
| wrong (well-formed wrong answer) | full | 960 | 960 | 0 | 0: 960 | 0 on every task | passed | [49810128989](https://github.com/mingyin1/adapters/actions/runs/49810128989) (3 shards) |
| broken (reference answer, each label cut before its closing brace) | eval | 368 | 0 | 368, all `RewardFileNotFoundError` | none | no reward on any task | passed | [49810128989](https://github.com/mingyin1/adapters/actions/runs/49810128989) |
| surrogate (the answer `{"answer":["\ud800"]}`, a lone surrogate escape) | eval | 368 | 368 | 0 | 0: 368 | 0 on every task | passed | [49810128989](https://github.com/mingyin1/adapters/actions/runs/49810128989) |
| surrogate-extra (reference answer with the same escape in an extra field) | eval | 368 | 368 | 0 | 1: 368 | 1 on every task | passed | [49810128989](https://github.com/mingyin1/adapters/actions/runs/49810128989) |

Harbor counts a trial that ended in an exception as an error rather than a trial, so no damaged-label trial
entered the mean. With `score.py` as of `2583fad`, both lone-surrogate answers got no reward on every `eval` task
(the grader failed while writing its record; checked with the verifier outside Docker). Outside Docker, every
`score.json` from these answers, and from answers holding `1e999` or `NaN`, parses as strict JSON. Re-grading the answers
recorded in the 90 Harbor parity trials with the current `score.py` gives the same rewards as recorded.
`run-49810128989/` holds this run's per-check results and table images.

## Earlier tasks (adapter `db65f0d`, before the strict-JSON record change)

Adapter commit `db65f0d` (every answer file is scored, whatever it holds; grader failures leave no reward,
`d815238`; separate verifier and model-API-only agent network, `5ebb1ef`), Harbor 0.27.0, Docker on GitHub-hosted
Ubuntu runners
([`tavernbench-controls.yml`](https://github.com/mingyin1/adapters/blob/parity-ci/.github/workflows/tavernbench-controls.yml),
[`make_controls.py`](https://github.com/mingyin1/adapters/blob/parity-ci/parity/make_controls.py)).

| Control | Split | Tasks | Scored trials | Exceptions | Rewards | Expected | Result | Workflow run |
|---|---|---|---|---|---|---|---|---|
| oracle (reference answer) | eval | 368 | 368 | 0 | 1: 368 | 1 on every task | passed | [49726777233](https://github.com/mingyin1/adapters/actions/runs/49726777233) |
| oracle (reference answer) | full | 960 | 960 | 0 | 1: 960 | 1 on every task | passed | [49726777233](https://github.com/mingyin1/adapters/actions/runs/49726777233) (3 shards) |
| nop (no answer) | eval | 368 | 368 | 0 | 0: 368 | 0 on every task | passed | [49726777233](https://github.com/mingyin1/adapters/actions/runs/49726777233) |
| wrong (well-formed wrong answer) | eval | 368 | 368 | 0 | 0: 368 | 0 on every task | passed | [49726777233](https://github.com/mingyin1/adapters/actions/runs/49726777233) |
| wrong (well-formed wrong answer) | full | 960 | 960 | 0 | 0: 960 | 0 on every task | passed | [49726777233](https://github.com/mingyin1/adapters/actions/runs/49726777233) (3 shards) |
| broken (reference answer, each label cut before its closing brace) | eval | 368 | 0 | 368, all `RewardFileNotFoundError` | none | no reward on any task | passed | [49726777233](https://github.com/mingyin1/adapters/actions/runs/49726777233) |
| surrogate (the answer `{"answer":["\ud800"]}`, a lone surrogate escape) | eval | 368 | 368 | 0 | 0: 368 | 0 on every task | passed | [49726777233](https://github.com/mingyin1/adapters/actions/runs/49726777233) |
| surrogate-extra (reference answer with the same escape in an extra field) | eval | 368 | 368 | 0 | 1: 368 | 1 on every task | passed | [49726777233](https://github.com/mingyin1/adapters/actions/runs/49726777233) |

Harbor counts a trial that ended in an exception as an error rather than a trial, so no damaged-label trial
entered the mean. With `score.py` as of `2583fad`, both lone-surrogate answers got no reward on every `eval` task
(the grader failed while writing its record; checked with the verifier outside Docker). Re-grading the answers
recorded in the 90 Harbor parity trials with that `score.py` gave the same rewards as recorded.
`run-49726777233/` holds this run's per-check results and table images.

## Earlier tasks (adapter `2583fad`, before the answer-file change)

Adapter commit `2583fad` (grader failures leave no reward, `d815238`; separate verifier and model-API-only agent
network, `5ebb1ef`), Harbor 0.27.0, Docker on GitHub-hosted Ubuntu runners
([`tavernbench-controls.yml`](https://github.com/mingyin1/adapters/blob/parity-ci/.github/workflows/tavernbench-controls.yml),
[`make_controls.py`](https://github.com/mingyin1/adapters/blob/parity-ci/parity/make_controls.py)).

| Control | Split | Tasks | Scored trials | Exceptions | Rewards | Expected | Result | Workflow run |
|---|---|---|---|---|---|---|---|---|
| oracle (reference answer) | eval | 368 | 368 | 0 | 1: 368 | 1 on every task | passed | [49429124969](https://github.com/mingyin1/adapters/actions/runs/49429124969) |
| oracle (reference answer) | full | 960 | 960 | 0 | 1: 960 | 1 on every task | passed | [49429124969](https://github.com/mingyin1/adapters/actions/runs/49429124969) (3 shards) |
| nop (no answer) | eval | 368 | 368 | 0 | 0: 368 | 0 on every task | passed | [49438281964](https://github.com/mingyin1/adapters/actions/runs/49438281964) |
| wrong (well-formed wrong answer) | eval | 368 | 368 | 0 | 0: 368 | 0 on every task | passed | [49429124969](https://github.com/mingyin1/adapters/actions/runs/49429124969) |
| wrong (well-formed wrong answer) | full | 960 | 960 | 0 | 0: 960 | 0 on every task | passed | [49429124969](https://github.com/mingyin1/adapters/actions/runs/49429124969) (3 shards) |
| broken (reference answer, each label cut before its closing brace) | eval | 368 | 0 | 368, all `RewardFileNotFoundError` | none | no reward on any task | passed | [49433763289](https://github.com/mingyin1/adapters/actions/runs/49433763289) |

Harbor counts a trial that ended in an exception as an error rather than a trial, so no damaged-label trial
entered the mean. In run 49429124969 the damaged-label job had this same outcome but failed a check that wrongly
expected 368 scored trials; the corrected check passed in 49433763289. The `nop` job of 49429124969 was stopped by
hand while still running (296 of 368 trials done, all 0) and run again in 49438281964. Rescoring the 90 Harbor
parity trials with that `score.py` gave the same rewards as recorded.

## Earlier tasks (adapter `5ebb1ef`, before the grader-failure change)

With the separate verifier container and the model-API-only agent network (adapter commit
`5ebb1ef`), Harbor 0.27.0 and Docker on GitHub-hosted Ubuntu runners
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

The agent's network settings are the same in all the task versions above.


[`tavernbench-network.yml`](https://github.com/mingyin1/adapters/blob/parity-ci/.github/workflows/tavernbench-network.yml),
workflow run [49199726021](https://github.com/mingyin1/adapters/actions/runs/49199726021): Harbor's oracle runs,
in the agent phase of task `r1-000`, a probe that tries HTTPS and HTTP on each host without following redirects,
then writes the reference answer.

| Agent allowlist | Hosts that answered | Refused | `/tests` in the agent's container | Reward, verifier |
|---|---|---|---|---|
| `--allow-agent-host app.ppapi.ai` (what Harbor adds for Claude Code with the parity API) | `app.ppapi.ai` (301 on HTTP, 307 on HTTPS) | api.anthropic.com, github.com, raw.githubusercontent.com, codeload.github.com, huggingface.co, pypi.org, www.google.com, 1.1.1.1 | absent | 1, separate |
| none | none | all of the above and `app.ppapi.ai` | absent | 1, separate |

Each parity job ran the same probe before its agents started (`network_check.txt` in each job's folder).
