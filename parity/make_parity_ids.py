"""Choose the 30-task parity subset of the TavernBench eval set and write parity_ids.txt.

    python3 parity/make_parity_ids.py datasets/tavernbench   # generated eval tasks

The Harbor team asked for parity on about 30 tasks. The subset is stratified by category:
each of the 8 categories gets a share of the 30 tasks proportional to its share of the
368 eval tasks (largest remainder). It contains the 10 pilot tasks, which already cover
every category and every scoring rule. The other tasks of a category come from its
scenarios that the pilot does not use, one task per scenario while there are unused
scenarios; the task within a scenario is drawn with a fixed seed. The script prints the
resulting composition.
"""

from __future__ import annotations

import random
import sys
import tomllib
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOTAL = 30
SEED = 2026


def main() -> None:
    tasks = Path(sys.argv[1])
    info = {}
    for task_dir in sorted(p for p in tasks.iterdir() if (p / "task.toml").is_file()):
        metadata = tomllib.loads((task_dir / "task.toml").read_text(encoding="utf-8"))["metadata"]
        info[task_dir.name.upper()] = (
            metadata["tavernbench_category"],
            metadata["scenario"],
            metadata["scoring"],
        )
    pilot = [line.strip() for line in (HERE / "pilot_ids.txt").read_text().splitlines() if line.strip()]

    sizes = Counter(category for category, _, _ in info.values())
    quotas = {c: TOTAL * n / len(info) for c, n in sizes.items()}
    alloc = {c: int(q) for c, q in quotas.items()}
    for c in sorted(quotas, key=lambda c: (-(quotas[c] - alloc[c]), c))[: TOTAL - sum(alloc.values())]:
        alloc[c] += 1

    by_scenario = defaultdict(list)
    for task_id, (_, scenario, _) in info.items():
        by_scenario[scenario].append(task_id)
    rng = random.Random(SEED)
    chosen = set(pilot)
    for category in sorted(alloc):
        scenarios = sorted({s for c, s, _ in info.values() if c == category})
        used = {info[t][1] for t in pilot if info[t][0] == category}
        fresh = [s for s in scenarios if s not in used]
        rng.shuffle(fresh)
        order = fresh + sorted(used)
        need = alloc[category] - sum(1 for t in pilot if info[t][0] == category)
        step = 0
        while need > 0:
            scenario = order[step % len(order)]
            step += 1
            candidates = sorted(t for t in by_scenario[scenario] if t not in chosen)
            if candidates:
                chosen.add(rng.choice(candidates))
                need -= 1

    ids = sorted(chosen)
    (HERE / "parity_ids.txt").write_text("".join(f"{i}\n" for i in ids), encoding="utf-8")
    print(f"{len(ids)} tasks written to parity/parity_ids.txt")
    print("by category:", dict(sorted(Counter(info[i][0] for i in ids).items())))
    print("by scoring rule:", dict(sorted(Counter(info[i][2] for i in ids).items())))
    print("scenarios:", len({info[i][1] for i in ids}))


if __name__ == "__main__":
    main()
