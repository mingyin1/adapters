# TavernBench parity: `parity-isolated`

Model `anthropic/deepseek-v4.1-flash` · Claude Code `2.1.330` · reasoning effort `default` · Harbor `0.27.0` (`docker`) · tasks: `parity` · agent network: model API only

| Side | Complete runs | Accuracy per run (%) | Mean ± SEM (%) | Claude Code's cost estimate (USD) |
|---|---|---|---|---|
| Original (AutoTavern `run_agent.py` + upstream scorer) | 3 | run 1: 60.0, run 2: 76.7, run 3: 70.0 | 68.9 ± 4.8 | 83.40 |
| Harbor (adapter + `claude-code` agent) | 3 | run 1: 66.7, run 2: 63.3, run 3: 63.3 | 64.4 ± 1.1 | 58.64 |

The cost column is Claude Code's own estimate at its built-in Claude prices; with a non-Claude model it is not what the API bills.

Run-score ranges overlap: **yes** (the match criterion, meant for three runs per side).

## Network checks

Before its agents started, each job checked from inside a task container that only the model API answered: passed in 12 of 12 jobs.

## Errors

- original, run 1 (30 tasks, shards 2/2, job success): agent timed out: 6, exception: AgentTimeoutError: 6, no answer file: 6
- original, run 2 (30 tasks, shards 2/2, job success): agent timed out: 4, exception: AgentTimeoutError: 4, no answer file: 2
- original, run 3 (30 tasks, shards 2/2, job success): agent timed out: 2, exception: AgentTimeoutError: 2, no answer file: 3
- harbor, run 1 (30 tasks, shards 2/2, job success): agent timed out: 7, exception: AgentTimeoutError: 7, no answer file: 7
- harbor, run 2 (30 tasks, shards 2/2, job success): agent timed out: 6, exception: AgentTimeoutError: 6, no answer file: 6
- harbor, run 3 (30 tasks, shards 2/2, job success): agent timed out: 5, exception: AgentTimeoutError: 5, no answer file: 5

## Per task

30 tasks have complete runs on both sides; the share of runs answered correctly differs on 12.

| Task | Scenario | Category | Original (correct/runs) | Harbor (correct/runs) |
|---|---|---|---|---|
| B3-000 ≠ | B3 | combat | 2/3 | 1/3 |
| B4-000 ≠ | B4 | combat | 2/3 | 3/3 |
| B5-000 | B5 | combat | 1/3 | 1/3 |
| B6-001 ≠ | B6 | combat | 0/3 | 1/3 |
| D1-000 | D1 | selection | 0/3 | 0/3 |
| D2-002 | D2 | selection | 1/3 | 1/3 |
| D3-000 | D3 | selection | 3/3 | 3/3 |
| D5-004 | D5 | selection | 3/3 | 3/3 |
| E1-007 ≠ | E1 | economy | 2/3 | 3/3 |
| E3-000 ≠ | E3 | economy | 3/3 | 0/3 |
| E5-007 | E5 | economy | 3/3 | 3/3 |
| N1-000 ≠ | N1 | strategy | 2/3 | 1/3 |
| N1-012 ≠ | N1 | strategy | 3/3 | 2/3 |
| N1-016 | N1 | strategy | 2/3 | 2/3 |
| N2-011 | N2 | strategy | 1/3 | 1/3 |
| N2-022 | N2 | strategy | 0/3 | 0/3 |
| O2-000 | O2 | ordering | 3/3 | 3/3 |
| O4-004 ≠ | O4 | ordering | 2/3 | 0/3 |
| O5-001 ≠ | O5 | ordering | 3/3 | 2/3 |
| P1-000 ≠ | P1 | positioning | 2/3 | 1/3 |
| P4-007 ≠ | P4 | positioning | 2/3 | 3/3 |
| P5-005 | P5 | positioning | 3/3 | 3/3 |
| R1-000 | R1 | rules | 3/3 | 3/3 |
| R2-006 | R2 | rules | 3/3 | 3/3 |
| R4-001 ≠ | R4 | rules | 0/3 | 2/3 |
| R6-001 | R6 | rules | 3/3 | 3/3 |
| R7-005 | R7 | rules | 3/3 | 3/3 |
| T2-000 | T2 | targets | 3/3 | 3/3 |
| T3-001 | T3 | targets | 3/3 | 3/3 |
| T4-007 | T4 | targets | 1/3 | 1/3 |

## By scenario (all complete runs pooled)

| Scenario | Original n | Original acc. (%) | Harbor n | Harbor acc. (%) |
|---|---|---|---|---|
| B3 | 3 | 66.7 | 3 | 33.3 |
| B4 | 3 | 66.7 | 3 | 100.0 |
| B5 | 3 | 33.3 | 3 | 33.3 |
| B6 | 3 | 0.0 | 3 | 33.3 |
| D1 | 3 | 0.0 | 3 | 0.0 |
| D2 | 3 | 33.3 | 3 | 33.3 |
| D3 | 3 | 100.0 | 3 | 100.0 |
| D5 | 3 | 100.0 | 3 | 100.0 |
| E1 | 3 | 66.7 | 3 | 100.0 |
| E3 | 3 | 100.0 | 3 | 0.0 |
| E5 | 3 | 100.0 | 3 | 100.0 |
| N1 | 9 | 77.8 | 9 | 55.6 |
| N2 | 6 | 16.7 | 6 | 16.7 |
| O2 | 3 | 100.0 | 3 | 100.0 |
| O4 | 3 | 66.7 | 3 | 0.0 |
| O5 | 3 | 100.0 | 3 | 66.7 |
| P1 | 3 | 66.7 | 3 | 33.3 |
| P4 | 3 | 66.7 | 3 | 100.0 |
| P5 | 3 | 100.0 | 3 | 100.0 |
| R1 | 3 | 100.0 | 3 | 100.0 |
| R2 | 3 | 100.0 | 3 | 100.0 |
| R4 | 3 | 0.0 | 3 | 66.7 |
| R6 | 3 | 100.0 | 3 | 100.0 |
| R7 | 3 | 100.0 | 3 | 100.0 |
| T2 | 3 | 100.0 | 3 | 100.0 |
| T3 | 3 | 100.0 | 3 | 100.0 |
| T4 | 3 | 33.3 | 3 | 33.3 |

Workflow runs: [49202452598](https://github.com/mingyin1/adapters/actions/runs/49202452598), [49206460821](https://github.com/mingyin1/adapters/actions/runs/49206460821)

