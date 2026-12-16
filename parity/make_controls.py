"""Build control task sets from generated TavernBench tasks.

    python3 parity/make_controls.py wrong  TASKS OUT   # every task, a wrong answer
    python3 parity/make_controls.py broken TASKS OUT   # every task, a damaged label
    python3 parity/make_controls.py surrogate TASKS OUT [--extra]
    python3 parity/make_controls.py canary TASKS OUT --task r1-000
    python3 parity/make_controls.py check-canary JOB_DIR --allowed HOST [HOST...]

`wrong` copies every task and replaces solution/solve.sh with one that writes a
well-formed answer that the task's own scorer marks wrong. Run Harbor's oracle on the
copy: every reward must be 0. The wrong answer is, in this order of preference:

  1. for the value_* rules, the label's lowest-valued option, when it is worse than the
     best option by more than the tolerance (a legal but bad choice);
  2. the reference answer of another task of the same scenario that is wrong here;
  3. `{}` (no answer key), only if neither exists.

`broken` copies every task and cuts the last byte of JSON (the closing brace) off
tests/label.json, so the grader itself fails. Run Harbor's oracle on the copy: no trial may get a reward; each must end
in RewardFileNotFoundError, so a grader failure never enters the mean as a score.

`surrogate` copies every task and makes its solution write the answer
{"answer":["\\ud800"]}, whose escape decodes to a lone surrogate that UTF-8 cannot
encode. It is wrong for every task, so every reward must be 0 (a grader that fails
while writing its record would give no reward instead). With --extra the solution
writes the reference answer with the same escape in an extra field, "_note": every
reward must be 1.

`canary` copies one task and makes its solution probe the network from inside the
agent's container before writing the reference answer. Run Harbor's oracle on it: the
reward must still be 1, and the agent log shows which hosts could be reached.
`check-canary` reads that log and fails unless exactly the allowed hosts were reached
and /tests was absent while the agent ran.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import sys
import tomllib
from collections import Counter
from pathlib import Path

HEREDOC = "TAVERNBENCH_ANSWER"

# Hosts the canary tries. The model API is reachable only when it is on the allowlist.
PROBE_HOSTS = [
    "app.ppapi.ai",
    "api.anthropic.com",
    "github.com",
    "raw.githubusercontent.com",
    "codeload.github.com",
    "huggingface.co",
    "pypi.org",
    "www.google.com",
    "1.1.1.1",
]

# Redirects are not followed: a redirect is an answer from the host that was tried, and
# its target may be a host that is not allowed.
PROBE = r'''
import json, os, urllib.error, urllib.request

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

opener = urllib.request.build_opener(NoRedirect)
hosts = HOSTS
result = {"tests_dir_present": os.path.exists("/tests"), "reached": {}, "blocked": {}}
for host in hosts:
    for scheme in ("https", "http"):
        url = f"{scheme}://{host}/"
        try:
            with opener.open(url, timeout=15) as response:
                result["reached"][url] = response.status
        except urllib.error.HTTPError as error:  # the server answered (an error or a redirect)
            result["reached"][url] = error.code
        except Exception as error:
            result["blocked"][url] = f"{type(error).__name__}: {str(error)[:120]}"
print("CANARY " + json.dumps(result, sort_keys=True), flush=True)
'''


def load_score(tasks: Path):
    sys.dont_write_bytecode = True  # leave no __pycache__ in the task folder
    path = next(tasks.glob("*/tests/score.py"))
    spec = importlib.util.spec_from_file_location("tavernbench_score", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def reference_answer(task: Path) -> str:
    text = (task / "solution" / "solve.sh").read_text(encoding="utf-8")
    return text.split(f"<<'{HEREDOC}'\n", 1)[1].split(f"\n{HEREDOC}", 1)[0]


def task_dirs(tasks: Path) -> list[Path]:
    dirs = sorted(p for p in tasks.iterdir() if (p / "task.toml").is_file())
    if not dirs:
        sys.exit(f"no tasks in {tasks}")
    return dirs


def scenario(task: Path) -> str:
    return tomllib.loads((task / "task.toml").read_text(encoding="utf-8"))["metadata"]["scenario"]


def option_answer(rule: str, key: str):
    if rule == "value_map":
        return [int(x) for x in key.split(",")] if key else []
    if rule == "value_json":
        return json.loads(key)
    return key  # value_map_str


def solve_script(answer_json: str, comment: str, before: str = "") -> str:
    return (
        "#!/bin/bash\nset -euo pipefail\n\n"
        f"# {comment}\n"
        f"{before}"
        "mkdir -p /app\n"
        f"cat > /app/answer.json <<'{HEREDOC}'\n{answer_json}\n{HEREDOC}\n"
    )


def make_wrong(tasks: Path, out: Path) -> None:
    score = load_score(tasks)
    dirs = task_dirs(tasks)
    labels = {t.name: json.loads((t / "tests" / "label.json").read_text()) for t in dirs}
    references = {t.name: reference_answer(t) for t in dirs}
    by_scenario: dict[str, list[str]] = {}
    for t in dirs:
        by_scenario.setdefault(scenario(t), []).append(t.name)

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    sources: Counter = Counter()
    rows = []
    for t in dirs:
        label = labels[t.name]
        rule = label["scoring"]
        assert score.score_item(label, score.parse(references[t.name]))[0] == 1, t.name
        wrong, source = None, None
        if rule.startswith("value_"):
            worst_key = min(label["values"], key=label["values"].get)
            if label["values"][worst_key] < label["answer"] - label.get("tol", 0):
                wrong, source = {"answer": option_answer(rule, worst_key)}, "worst option"
        if wrong is None:
            peers = by_scenario[scenario(t)]
            start = peers.index(t.name)
            for other in peers[start + 1 :] + peers[:start]:
                candidate = score.parse(references[other])
                if score.score_item(label, candidate)[0] == 0:
                    wrong, source = candidate, f"reference answer of {other}"
                    break
        if wrong is None:
            wrong, source = {}, "empty object"
        text = json.dumps(wrong, ensure_ascii=False)
        correct, graded = score.score_item(label, score.parse(text))
        assert correct == 0, (t.name, text)
        sources[source.split(" of ")[0]] += 1
        rows.append({"task": t.name, "scoring": rule, "answer": wrong, "source": source,
                     "graded_score": round(graded, 4)})

        dest = out / t.name
        shutil.copytree(t, dest)
        (dest / "solution" / "solve.sh").write_text(
            solve_script(text, f"Control: a well-formed answer that is wrong for this task ({source})."),
            encoding="utf-8",
        )
    (out.parent / f"{out.name}.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8"
    )
    print(f"{len(rows)} wrong-answer tasks in {out}: " + ", ".join(f"{k} {v}" for k, v in sources.items()))


def make_broken(tasks: Path, out: Path) -> None:
    if out.exists():
        shutil.rmtree(out)
    dirs = task_dirs(tasks)
    for t in dirs:
        dest = out / t.name
        shutil.copytree(t, dest)
        label = dest / "tests" / "label.json"
        label.write_bytes(label.read_bytes().rstrip()[:-1])  # drop the closing brace
    print(f"{len(dirs)} tasks with a damaged label in {out}")


def make_surrogate(tasks: Path, out: Path, extra: bool) -> None:
    score = load_score(tasks)
    if out.exists():
        shutil.rmtree(out)
    dirs = task_dirs(tasks)
    for t in dirs:
        label = json.loads((t / "tests" / "label.json").read_text(encoding="utf-8"))
        if extra:
            answer = json.loads(reference_answer(t))
            answer["_note"] = "\ud800"
            text, expect = json.dumps(answer), 1  # ASCII: the surrogate stays an escape
            comment = "Control: the reference answer with a lone surrogate escape in an extra field."
        else:
            text, expect = '{"answer":["\\ud800"]}', 0
            comment = "Control: an answer whose escape decodes to a lone surrogate (wrong for every task)."
        assert text.isascii() and "\\ud800" in text, text
        assert score.score_item(label, score.parse(text))[0] == expect, (t.name, text)
        dest = out / t.name
        shutil.copytree(t, dest)
        (dest / "solution" / "solve.sh").write_text(solve_script(text, comment), encoding="utf-8")
    print(f"{len(dirs)} tasks with a lone-surrogate answer{' in an extra field' if extra else ''} in {out}")


def make_canary(tasks: Path, out: Path, task_id: str) -> None:
    source = tasks / task_id
    if not (source / "task.toml").is_file():
        sys.exit(f"no task {task_id} in {tasks}")
    if out.exists():
        shutil.rmtree(out)
    dest = out / task_id
    shutil.copytree(source, dest)
    probe = PROBE.replace("HOSTS", json.dumps(PROBE_HOSTS))
    before = f"python3 - <<'CANARY_PROBE'\n{probe.strip()}\nCANARY_PROBE\n\n"
    (dest / "solution" / "solve.sh").write_text(
        solve_script(
            reference_answer(source),
            "Canary: probe the network from the agent's container, then write the reference answer.",
            before,
        ),
        encoding="utf-8",
    )
    print(f"canary task {dest}")


def check_canary(job: Path, allowed: list[str]) -> int:
    logs = sorted(job.glob("*/agent/oracle.txt"))
    if len(logs) != 1:
        print(f"expected one oracle log under {job}, found {len(logs)}")
        return 1
    lines = [l for l in logs[0].read_text(errors="replace").splitlines() if l.startswith("CANARY ")]
    if not lines:
        print(f"no CANARY line in {logs[0]}")
        return 1
    result = json.loads(lines[-1][len("CANARY ") :])
    reached_hosts = {url.split("://", 1)[1].rstrip("/") for url in result["reached"]}
    print(json.dumps(result, indent=1, sort_keys=True))
    ok = True
    if result["tests_dir_present"]:
        print("FAIL: /tests existed in the agent's container during the agent phase")
        ok = False
    if reached_hosts != set(allowed):
        print(f"FAIL: reached {sorted(reached_hosts)}, expected exactly {sorted(allowed)}")
        ok = False
    print("canary " + ("passed" if ok else "FAILED"))
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="command", required=True)
    w = sub.add_parser("wrong")
    w.add_argument("tasks", type=Path)
    w.add_argument("out", type=Path)
    b = sub.add_parser("broken")
    b.add_argument("tasks", type=Path)
    b.add_argument("out", type=Path)
    s = sub.add_parser("surrogate")
    s.add_argument("tasks", type=Path)
    s.add_argument("out", type=Path)
    s.add_argument("--extra", action="store_true")
    c = sub.add_parser("canary")
    c.add_argument("tasks", type=Path)
    c.add_argument("out", type=Path)
    c.add_argument("--task", default="r1-000")
    k = sub.add_parser("check-canary")
    k.add_argument("job", type=Path)
    k.add_argument("--allowed", nargs="*", default=[])
    a = ap.parse_args()
    if a.command == "wrong":
        make_wrong(a.tasks, a.out)
    elif a.command == "broken":
        make_broken(a.tasks, a.out)
    elif a.command == "surrogate":
        make_surrogate(a.tasks, a.out, a.extra)
    elif a.command == "canary":
        make_canary(a.tasks, a.out, a.task)
    else:
        return check_canary(a.job, a.allowed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
