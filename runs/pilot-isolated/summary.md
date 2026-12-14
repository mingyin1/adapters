# TavernBench parity: `pilot-isolated`

Model `anthropic/deepseek-v4.1-flash` · Claude Code `2.1.330` · reasoning effort `default` · Harbor `0.27.0` (`docker`) · tasks: `pilot` · agent network: model API only

| Side | Complete runs | Accuracy per run (%) | Mean ± SEM (%) | Claude Code's cost estimate (USD) |
|---|---|---|---|---|
| Original (AutoTavern `run_agent.py` + upstream scorer) | 1 | run 1: 60.0 | 60.0 | 7.67 |
| Harbor (adapter + `claude-code` agent) | 1 | run 1: 70.0 | 70.0 | 12.09 |

The cost column is Claude Code's own estimate at its built-in Claude prices; with a non-Claude model it is not what the API bills.

Run-score ranges overlap: **no** (the match criterion, meant for three runs per side).

## Network checks

Before its agents started, each job checked from inside a task container that only the model API answered: passed in 2 of 2 jobs.

## Errors

- original, run 1 (10 tasks, shards 1/1, job success): agent timed out: 3, exception: AgentTimeoutError: 3, no answer file: 3
- harbor, run 1 (10 tasks, shards 1/1, job success): none

## Per task

10 tasks have complete runs on both sides; the share of runs answered correctly differs on 3.

| Task | Scenario | Category | Original (correct/runs) | Harbor (correct/runs) |
|---|---|---|---|---|
| B3-000 ≠ | B3 | combat | 0/1 | 1/1 |
| B4-000 | B4 | combat | 1/1 | 1/1 |
| B5-000 | B5 | combat | 0/1 | 0/1 |
| D1-000 | D1 | selection | 0/1 | 0/1 |
| E3-000 | E3 | economy | 1/1 | 1/1 |
| N1-000 ≠ | N1 | strategy | 1/1 | 0/1 |
| O2-000 | O2 | ordering | 1/1 | 1/1 |
| P1-000 ≠ | P1 | positioning | 0/1 | 1/1 |
| R1-000 | R1 | rules | 1/1 | 1/1 |
| T2-000 | T2 | targets | 1/1 | 1/1 |

## By scenario (all complete runs pooled)

| Scenario | Original n | Original acc. (%) | Harbor n | Harbor acc. (%) |
|---|---|---|---|---|
| B3 | 1 | 0.0 | 1 | 100.0 |
| B4 | 1 | 100.0 | 1 | 100.0 |
| B5 | 1 | 0.0 | 1 | 0.0 |
| D1 | 1 | 0.0 | 1 | 0.0 |
| E3 | 1 | 100.0 | 1 | 100.0 |
| N1 | 1 | 100.0 | 1 | 0.0 |
| O2 | 1 | 100.0 | 1 | 100.0 |
| P1 | 1 | 0.0 | 1 | 100.0 |
| R1 | 1 | 100.0 | 1 | 100.0 |
| T2 | 1 | 100.0 | 1 | 100.0 |

Workflow runs: [49199850009](https://github.com/mingyin1/adapters/actions/runs/49199850009)

