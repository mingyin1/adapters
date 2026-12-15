Workflow run: https://github.com/mingyin1/adapters/actions/runs/49429124969

### TavernBench grading controls

| Control | Split | Tasks | Trials | Exceptions | Rewards | Expected | Result |
|---|---|---|---|---|---|---|---|
| oracle | eval | 368 | 368 | 0 | 1: 368 | 1 on every task | passed |
| oracle | full | 960 | 960 | 0 | 1: 960 | 1 on every task | passed |
| nop | eval | 368 | 296 | 0 | 0: 296 | 0 on every task | FAILED |
| wrong | eval | 368 | 368 | 0 | 0: 368 | 0 on every task | passed |
| wrong | full | 960 | 960 | 0 | 0: 960 | 0 on every task | passed |
| broken | eval | 368 | 0 | 368 | none | no reward on any task | FAILED |

Adapter commit d815238 · Harbor 0.27.0 · Docker on GitHub-hosted Ubuntu runners.
