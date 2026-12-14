# TavernBench parity: `parity-isolated`

Model `anthropic/deepseek-v4.1-flash` · Claude Code `2.1.330` · reasoning effort `default` · Harbor `0.27.0` (`docker`) · tasks: `parity` · agent network: model API only

| Side | Complete runs | Accuracy per run (%) | Mean ± SEM (%) | Claude Code's cost estimate (USD) |
|---|---|---|---|---|
| Original (AutoTavern `run_agent.py` + upstream scorer) | 1 | run 1: 60.0 | 60.0 | 23.79 |
| Harbor (adapter + `claude-code` agent) | 1 | run 1: 66.7 | 66.7 | 17.56 |

The cost column is Claude Code's own estimate at its built-in Claude prices; with a non-Claude model it is not what the API bills.

Run-score ranges overlap: **no** (the match criterion, meant for three runs per side).

## Network checks

Before its agents started, each job checked from inside a task container that only the model API answered: passed in 4 of 4 jobs.

## Errors

- original, run 1 (30 tasks, shards 2/2, job success): agent timed out: 6, exception: AgentTimeoutError: 6, no answer file: 6
- harbor, run 1 (30 tasks, shards 2/2, job success): agent timed out: 7, exception: AgentTimeoutError: 7, no answer file: 7

## Per task

30 tasks have complete runs on both sides; the share of runs answered correctly differs on 8.

| Task | Scenario | Category | Original (correct/runs) | Harbor (correct/runs) |
|---|---|---|---|---|
| B3-000 | B3 | combat | 0/1 | 0/1 |
| B4-000 ≠ | B4 | combat | 0/1 | 1/1 |
| B5-000 ≠ | B5 | combat | 0/1 | 1/1 |
| B6-001 | B6 | combat | 0/1 | 0/1 |
| D1-000 | D1 | selection | 0/1 | 0/1 |
| D2-002 | D2 | selection | 0/1 | 0/1 |
| D3-000 | D3 | selection | 1/1 | 1/1 |
| D5-004 | D5 | selection | 1/1 | 1/1 |
| E1-007 | E1 | economy | 1/1 | 1/1 |
| E3-000 ≠ | E3 | economy | 1/1 | 0/1 |
| E5-007 | E5 | economy | 1/1 | 1/1 |
| N1-000 | N1 | strategy | 0/1 | 0/1 |
| N1-012 | N1 | strategy | 1/1 | 1/1 |
| N1-016 | N1 | strategy | 1/1 | 1/1 |
| N2-011 ≠ | N2 | strategy | 0/1 | 1/1 |
| N2-022 | N2 | strategy | 0/1 | 0/1 |
| O2-000 | O2 | ordering | 1/1 | 1/1 |
| O4-004 ≠ | O4 | ordering | 1/1 | 0/1 |
| O5-001 | O5 | ordering | 1/1 | 1/1 |
| P1-000 ≠ | P1 | positioning | 1/1 | 0/1 |
| P4-007 ≠ | P4 | positioning | 0/1 | 1/1 |
| P5-005 | P5 | positioning | 1/1 | 1/1 |
| R1-000 | R1 | rules | 1/1 | 1/1 |
| R2-006 | R2 | rules | 1/1 | 1/1 |
| R4-001 ≠ | R4 | rules | 0/1 | 1/1 |
| R6-001 | R6 | rules | 1/1 | 1/1 |
| R7-005 | R7 | rules | 1/1 | 1/1 |
| T2-000 | T2 | targets | 1/1 | 1/1 |
| T3-001 | T3 | targets | 1/1 | 1/1 |
| T4-007 | T4 | targets | 0/1 | 0/1 |

## By scenario (all complete runs pooled)

| Scenario | Original n | Original acc. (%) | Harbor n | Harbor acc. (%) |
|---|---|---|---|---|
| B3 | 1 | 0.0 | 1 | 0.0 |
| B4 | 1 | 0.0 | 1 | 100.0 |
| B5 | 1 | 0.0 | 1 | 100.0 |
| B6 | 1 | 0.0 | 1 | 0.0 |
| D1 | 1 | 0.0 | 1 | 0.0 |
| D2 | 1 | 0.0 | 1 | 0.0 |
| D3 | 1 | 100.0 | 1 | 100.0 |
| D5 | 1 | 100.0 | 1 | 100.0 |
| E1 | 1 | 100.0 | 1 | 100.0 |
| E3 | 1 | 100.0 | 1 | 0.0 |
| E5 | 1 | 100.0 | 1 | 100.0 |
| N1 | 3 | 66.7 | 3 | 66.7 |
| N2 | 2 | 0.0 | 2 | 50.0 |
| O2 | 1 | 100.0 | 1 | 100.0 |
| O4 | 1 | 100.0 | 1 | 0.0 |
| O5 | 1 | 100.0 | 1 | 100.0 |
| P1 | 1 | 100.0 | 1 | 0.0 |
| P4 | 1 | 0.0 | 1 | 100.0 |
| P5 | 1 | 100.0 | 1 | 100.0 |
| R1 | 1 | 100.0 | 1 | 100.0 |
| R2 | 1 | 100.0 | 1 | 100.0 |
| R4 | 1 | 0.0 | 1 | 100.0 |
| R6 | 1 | 100.0 | 1 | 100.0 |
| R7 | 1 | 100.0 | 1 | 100.0 |
| T2 | 1 | 100.0 | 1 | 100.0 |
| T3 | 1 | 100.0 | 1 | 100.0 |
| T4 | 1 | 0.0 | 1 | 0.0 |

Workflow runs: [49202452598](https://github.com/mingyin1/adapters/actions/runs/49202452598)

