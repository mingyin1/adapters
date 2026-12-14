# TavernBench parity runs on GitHub Actions

This branch (`parity-ci`) runs the parity experiment for the TavernBench adapter
([harbor-index/adapters#34](https://github.com/harbor-index/adapters/pull/34)) on GitHub-hosted
runners. It is not part of the adapter pull request.

Both sides run the same agent: Claude Code at a pinned version, with the same model, flags,
environment and instruction, in a container built from the task's image definition. On both
sides the agent may reach only the model API: the Harbor tasks' agent phase uses an allowlist
that Harbor fills with the agent's inference host, and the original side starts its containers
behind Harbor's own Docker egress-control sidecar with the same host (`AGENT_NETWORK=model-api`).
The first parity runs, under the labels `pilot` and `parity`, were made before this and are
kept for the record: some agents used the open network there, and one copied a label from the
upstream repository (see the adapter README).

- **Original:** [`run_agent.py`](https://github.com/mingyin1/AutoTavern/blob/harbor-parity/tavernbench/tavernbench/run_agent.py)
  on the AutoTavern fork, scored by the benchmark's unchanged `tavernbench.score`.
- **Harbor:** the adapter's tasks, run with `harbor run -a claude-code`.

## Setup (once)

In the repository settings, under **Secrets and variables → Actions → New repository secret**:

| Secret | Value |
|---|---|
| `TB_API_KEY` | the API key for the model |
| `TB_BASE_URL` | only for a custom endpoint that should not be public; otherwise set `BASE_URL` in `config.env` (it holds the parity API's public endpoint) |
| `DAYTONA_API_KEY` | only with `HARBOR_ENV=daytona` |

Secrets are passed to the agent steps only. Before anything is uploaded or committed, every file is
searched for the secret values and they are replaced with `[REDACTED]`.

## Running

Edit [`config.env`](config.env) on this branch and push it. The push starts the workflow
**TavernBench parity** (Actions tab). Settings, in the order the adapter docs require:

The Harbor team asked for parity on about 30 tasks with `deepseek-v4.1-flash`, so the runs after
the pilot use a fixed 30-task subset (`parity_ids.txt`, see below).

| Step | Settings |
|---|---|
| Dry run (optional; spends no API budget) | `ENABLED=true DRY_RUN=true`, with `MODEL` set to any id and `CLAUDE_CODE_VERSION` to a real version |
| 1. Pilot, both sides | `ENABLED=true DRY_RUN=false LABEL=pilot-isolated TASKS=pilot RUNS=1 SHARDS=1`, plus `MODEL`, `CLAUDE_CODE_VERSION`, `AUTH_VAR` and, if used, `REASONING_EFFORT` |
| 2. Parity run 1, both sides | `LABEL=parity-isolated TASKS=parity RUNS=1 SHARDS=2` |
| 3. Parity runs 2 and 3 | `LABEL=parity-isolated TASKS=parity RUNS=2,3` |
| (All 368 tasks, if ever needed) | `TASKS=all SHARDS=4` under a new label |

Keep `MODEL`, `CLAUDE_CODE_VERSION`, `REASONING_EFFORT` and `HARBOR_VERSION` the same for every
run under one label. The workflow refuses a run whose label already holds runs made with other
settings, or whose run number already exists there. Set `ENABLED=false` when you are done.

`SHARDS` splits the tasks of each run and side over several jobs, which run in parallel. Each job
has a six-hour limit and runs `N_CONCURRENT` agents at a time.

## What the workflow does

1. **Plan and pre-flight checks.** It reads `config.env` and checks that the secrets exist. Using
   Harbor's own code, it then checks that `run_agent.py` sends exactly the scripts, environment and
   CLI flags that Harbor's `claude-code` agent sends, for every credential setup
   (`check_harbor_agent.py`). It also checks that, for each of the 368 tasks, the instruction Harbor
   gives the agent is the text `run_agent.py` reads. A difference stops the workflow before any API
   use.
   The same check takes the agent phase's network policy from Harbor's own trial code for every
   task and credential setup: it must be an allowlist of exactly the host `run_agent.py` allows.
   Every task must also grade in a separate verifier environment that gets only `/app/answer.json`.
2. **Harbor side.** For each run and shard, it generates the tasks from the adapter branch. It
   first runs Harbor's oracle on a copy of one selected task whose solution probes the network
   during the agent phase, with the same allowlist (`make_controls.py canary`): only the model
   API may answer (`network_check.txt`). It then runs
   `harbor run -a claude-code -m <provider>/<model> --ak version=... --ak disable_web_search=true`
   and collects each trial's reward and errors with Harbor's own result model
   (`collect_harbor.py`).
3. **Original side.** For each run and shard, it builds the agent image and Harbor's egress-control
   sidecar image from Harbor's own build context. `run_agent.py --check-network` probes the network
   from a container started the way the agents' containers are (`network_check.txt`), and then
   `run_agent.py --egress-image ...` runs the same tasks. It applies Harbor's error policy
   (`error_policy.py`) and scores with the unchanged upstream scorer. A run that ended in a
   model-API error counts as 0 on both sides; a timeout or another failed exit is graded on the
   answer left, as Harbor does.
4. **Publish.** It commits the results to the `parity-results` branch under `runs/<LABEL>/` (or
   `dryrun/<LABEL>/`), with `summary.md`. The summary gives each run's accuracy, mean ± sample SEM
   per side, whether the two sides' run-score ranges overlap, per-task agreement, errors and cost.
   Agent logs are committed for the pilot and the 30-task runs. For every run they are in the workflow's artifacts,
   together with Harbor's full job directories. `network_scan.py` lists every tool call in the
   kept logs that could reach the network, with the start of its result (`network_use.md`,
   `network_use.json`).

## Grading controls

The workflow **TavernBench controls** (`.github/workflows/tavernbench-controls.yml`, started by hand) checks the
adapter's grading with Harbor and Docker: the oracle on the `eval` and `full` splits (every reward
1), Harbor's `nop` agent on `eval` (every reward 0), a well-formed wrong answer for every task of
`eval` and `full` (every reward 0; `make_controls.py wrong`). The workflow **TavernBench network
canary** (`.github/workflows/tavernbench-network.yml`) runs the network canary with and without the
model API host allowed; a push that changes it or `make_controls.py` starts it. The canary's probe
does not follow redirects: a redirect is an answer from the host tried (the parity API answers `/`
with one), and its target may be a host the sandbox blocks.

## Files

| File | Purpose |
|---|---|
| `config.env` | the settings of the next run |
| `pilot_ids.txt` | the 10 pilot tasks: 10 scenarios that cover all 8 categories and all 8 scoring rules |
| `parity_ids.txt`, `make_parity_ids.py` | the 30-task parity subset and how it was chosen: stratified by category in proportion to the eval set, the 10 pilot tasks plus tasks from scenarios the pilot does not use, drawn with a fixed seed |
| `plan.py` | reads and checks the settings, plans the jobs, selects each shard's tasks, writes `meta.json` |
| `check_harbor_agent.py` | the pre-flight equivalence check, network policy and grading setup included |
| `make_controls.py` | builds the wrong-answer and network-canary task sets and checks a canary run |
| `network_scan.py` | lists the network attempts in the kept agent logs |
| `agent_env.sh` | sets the same clean credential environment on both sides |
| `collect_harbor.py` | turns a Harbor job into `trials.jsonl` |
| `error_policy.py` | applies Harbor's error policy to the original side's answers |
| `redact.py` | removes secret values from files |
| `publish.py`, `summarize.py` | add results to the `parity-results` branch and write the summary |
