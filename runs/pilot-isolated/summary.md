# TavernBench parity: `pilot-isolated`

Model `anthropic/deepseek-v4.1-flash` · Claude Code `2.1.330` · reasoning effort `default` · Harbor `0.27.0` (`docker`) · tasks: `pilot` · agent network: model API only

| Side | Complete runs | Accuracy per run (%) | Mean ± SEM (%) | Claude Code's cost estimate (USD) |
|---|---|---|---|---|
| Original (AutoTavern `run_agent.py` + upstream scorer) | 0 | run 1: 0.0 (incomplete) | – | – |
| Harbor (adapter + `claude-code` agent) | 0 | – | – | – |

The cost column is Claude Code's own estimate at its built-in Claude prices; with a non-Claude model it is not what the API bills.

**Warning:** some tasks were never graded and count as 0 (original run 1: 10). These are setup, configuration or infrastructure errors, not agent results; see Errors.

## Network checks

Before its agents started, each job checked from inside a task container that only the model API answered: passed in 0 of 1 jobs.
- original/run1/shard1: failed

## Errors

- original, run 1 (10 tasks, shards 1/1, job failure): no result (counted as 0): 10, not graded (setup, configuration or infrastructure error): 10

Workflow runs: [49197910242](https://github.com/mingyin1/adapters/actions/runs/49197910242)

