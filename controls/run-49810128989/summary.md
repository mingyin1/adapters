Workflow run: https://github.com/mingyin1/adapters/actions/runs/49810128989

### TavernBench grading controls

| Control | Split | Tasks | Trials | Exceptions | Rewards | Expected | Result |
|---|---|---|---|---|---|---|---|
| oracle | eval | 368 | 368 | 0 | 1: 368 | 1 on every task | passed |
| oracle | full | 960 | 960 | 0 | 1: 960 | 1 on every task | passed |
| nop | eval | 368 | 368 | 0 | 0: 368 | 0 on every task | passed |
| wrong | eval | 368 | 368 | 0 | 0: 368 | 0 on every task | passed |
| wrong | full | 960 | 960 | 0 | 0: 960 | 0 on every task | passed |
| broken | eval | 368 | 0 | 368 | none | no reward on any task | passed |
| surrogate | eval | 368 | 368 | 0 | 0: 368 | 0 on every task | passed |
| surrogate-extra | eval | 368 | 368 | 0 | 1: 368 | 1 on every task | passed |

Adapter commit 1d35be5 · Harbor 0.27.0 · Docker on GitHub-hosted Ubuntu runners.
