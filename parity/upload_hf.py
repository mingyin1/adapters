"""Upload the parity bundle to Hugging Face and print the links to record.

    HF_TOKEN=... python parity/upload_hf.py --bundle bundle/adapters/tavernbench --mode auto [--pr N]

official  open (or reuse) a dataset PR on harborframework/parity-experiments and commit
          the bundle to it under adapters/tavernbench/.
own       upload the bundle to <your user>/tavernbench-parity-experiments instead.
card      give <your user>/tavernbench-parity-experiments a dataset card that turns the
          dataset viewer off (the folder holds logs and job results, not one table).
auto      official; if Hugging Face refuses the commit (the shared dataset has been over
          its file limit), upload to your own dataset and leave a comment on the official
          PR that links to it, as other adapters did while the shared dataset was full.

A PR opened earlier by the same user with the same title is reused, so the workflow can
be run again. The token is read from HF_TOKEN and never printed.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

from huggingface_hub import HfApi
from huggingface_hub.utils import HfHubHTTPError

SHARED = "harborframework/parity-experiments"
PATH_IN_REPO = "adapters/tavernbench"
TITLE = "Add parity experiments for tavernbench"
DESCRIPTION = (
    "Parity and oracle results for the TavernBench adapter "
    "([harbor-index/adapters#34](https://github.com/harbor-index/adapters/pull/34)): "
    "claude-code@2.1.330 + deepseek-v4.1-flash on the 30-task parity subset, three runs per side. "
    "See adapters/tavernbench/README.md."
)


CARD = """---
viewer: false
pretty_name: TavernBench parity experiments
tags:
- harbor
- parity
---

# TavernBench parity experiments

Parity and oracle results for the Harbor adapter of TavernBench
([harbor-index/adapters#34](https://github.com/harbor-index/adapters/pull/34)). The files are in
`adapters/tavernbench/`, in the layout of the shared
[harborframework/parity-experiments](https://huggingface.co/datasets/harborframework/parity-experiments) dataset,
which is over Hugging Face's file limit
([PR #355](https://huggingface.co/datasets/harborframework/parity-experiments/discussions/355) links here).
See [`adapters/tavernbench/README.md`](adapters/tavernbench/README.md) for what each folder holds.

The dataset viewer is off: the folder holds agent logs and job results of many kinds, not one table.
"""


def official_pr(api: HfApi, user: str, number: str | None) -> int:
    if number:
        return int(number)
    for discussion in api.get_repo_discussions(
        SHARED, repo_type="dataset", author=user, discussion_type="pull_request", discussion_status="open"
    ):
        if discussion.title == TITLE:
            return discussion.num
    return api.create_pull_request(SHARED, title=TITLE, description=DESCRIPTION, repo_type="dataset").num


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--bundle", default="")
    parser.add_argument("--mode", choices=("auto", "official", "own", "card"), default="auto")
    parser.add_argument("--pr", default="")
    args = parser.parse_args()

    api = HfApi(token=os.environ["HF_TOKEN"])
    user = api.whoami()["name"]
    result: dict = {"hf_user": user}

    if args.mode == "card":
        own = f"{user}/tavernbench-parity-experiments"
        api.upload_file(
            path_or_fileobj=CARD.encode(), path_in_repo="README.md", repo_id=own, repo_type="dataset",
            commit_message="Add a dataset card and turn the dataset viewer off",
        )
        result["card"] = f"https://huggingface.co/datasets/{own}"
        print(json.dumps(result, indent=1))
        return
    if not args.bundle:
        parser.error("--bundle is required for this mode")

    if args.mode in ("auto", "official"):
        number = official_pr(api, user, args.pr)
        result["parity_pr"] = f"https://huggingface.co/datasets/{SHARED}/discussions/{number}"
        try:
            api.upload_folder(
                repo_id=SHARED, repo_type="dataset", folder_path=args.bundle, path_in_repo=PATH_IN_REPO,
                revision=f"refs/pr/{number}", commit_message="Add parity experiment artifacts for tavernbench",
            )
            result["uploaded_to"] = result["parity_pr"]
        except HfHubHTTPError as exc:
            reason = getattr(exc, "server_message", "") or ""
            result["official_upload_error"] = (str(exc).splitlines()[0] + (f" ({reason.strip()})" if reason else ""))[:600]
            if args.mode == "official":
                print(json.dumps(result, indent=1))
                sys.exit(1)

    if args.mode == "own" or "official_upload_error" in result:
        own = f"{user}/tavernbench-parity-experiments"
        api.create_repo(own, repo_type="dataset", exist_ok=True)
        # Files of an earlier upload that the new bundle does not have are deleted in the same
        # commit, so the folder holds only this bundle.
        api.upload_folder(
            repo_id=own, repo_type="dataset", folder_path=args.bundle, path_in_repo=PATH_IN_REPO,
            delete_patterns="*", commit_message="Add parity experiment artifacts for tavernbench",
        )
        result["uploaded_to"] = f"https://huggingface.co/datasets/{own}"
        if "parity_pr" in result:
            api.comment_discussion(
                SHARED, int(result["parity_pr"].rsplit("/", 1)[1]), repo_type="dataset",
                comment=(
                    f"{SHARED} refused the upload ({result['official_upload_error']}). The files are at "
                    f"{result['uploaded_to']} in the layout of step 7 (adapters/tavernbench/) and can be "
                    "copied here as they are once there is room."
                ),
            )
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
