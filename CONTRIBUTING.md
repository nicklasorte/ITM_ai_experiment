# Contributing

## For people

You need a GitHub account and Claude. You don't need MATLAB, Python, or
anything installed.

1. **Once:** ask Nick to add you. He gives your GitHub account write access
   and adds a line for you to [CONTRIBUTORS.tsv](CONTRIBUTORS.tsv).
1. **Each time:** open Claude Code (on the web at claude.ai/code, or on
   your computer), give it this repository, and say:

   > Do the next step.

That's it. Claude picks the next open step from
[experiments/NEXT_STEPS.md](experiments/NEXT_STEPS.md), does it, checks it,
and pushes it. A few minutes later it's on `main`. If something fails,
Claude tells you what and why.

## For Claude

Follow this when someone asks you to "do the next step" or to contribute.
[CLAUDE.md](CLAUDE.md) still applies.

### 1. Find out who you're working for

Get the person's GitHub handle (from `gh api user --jq .login`, or ask).
Find their row in `CONTRIBUTORS.tsv`. If there's no row, stop and tell
them to ask Nick to add them; nothing they push will land without it.

### 2. Claim the step

1. `git fetch origin main && git checkout -B work origin/main`.
1. In `experiments/NEXT_STEPS.md`, take the first step whose status is
   **Open**. A step claimed more than 7 days ago with no commits since is
   open again.
1. Change only its status line to
   `**Status:** Claimed by <handle>, <YYYY-MM-DD>`, commit, and push the
   claim right away (see "Push" below), so nobody else starts the same
   step. If the merge fails because someone else claimed it first, rebase
   and take the next open step.
1. Tell the person which step you took, in one sentence.

### 3. Do the step

- Work in Python under `py/`. The evaluator is in `py/itmexp/`, the model
  in `py/variant/`; see [py/README.md](py/README.md). Install with
  `pip install -r py/requirements.txt`.
- You can edit files in `py/variant/`, edit `experiments/NEXT_STEPS.md`
  and `experiments/LOG.md`, and append rows to
  `results/python_screens_rev1.tsv`. In `py/itmexp/`, `py/tests/`, and
  `experiments/` you can add files but not change existing ones: they hold
  the parity checks and the stored MATLAB results they compare against.
  New files there are flat and version-suffixed: `py/itmexp/name_rev1.py`,
  `py/tests/test_name_rev1.py`, data as `name_rev1.json` or `.csv`; new
  experiment files go in `experiments/<ID>-<name>/` with an ID from your
  block. Don't add `conftest.py`, `pyproject.toml`, `pytest.toml`, or other
  files that change how Python or pytest starts. Never edit anything else.
- In `experiments/NEXT_STEPS.md` change only Status lines, and add notes
  under your step; `experiments/LOG.md` is append-only.
- Run `python -m pytest -q -c /dev/null --noconftest py/tests` before you
  commit. Every
  test must pass, including the ones you didn't write. If a parity test
  fails, the fix is in your change, never in the stored results: the
  evaluator refuses to overwrite a run folder, and the guard rejects edits
  to stored runs.
- If you run an experiment, use a new experiment ID from the person's
  block in `CONTRIBUTORS.tsv`, write the run to `experiments/<id>-<name>/`
  with `py/itmexp/run_eval_rev1.py --tag <id>-<name>`, and append one row
  to `results/python_screens_rev1.tsv`. A Python run is a
  screen, not a keep: never merge into `best`. Nick decides on keeps.
- If skills from [nicklasorte/skills](https://github.com/nicklasorte/skills)
  are available to you, use them where they fit: `red-team-review` for a
  fresh check of your result, `google-developer-writing-style` for
  anything you write. Where a skill and this repository disagree, this
  repository wins.
- If the step's "Done when" test can't be met, or you'd need to change
  something you can't edit, stop. Write what you found under the step in
  `experiments/NEXT_STEPS.md`, set its status to
  `**Status:** Blocked, <handle>, <date>: <one line>`, and push that.

### 4. Commit

End every commit message with both trailers:

```text
Agent-Role: worker
Contributor: <handle>
```

Don't make merge commits; keep your branch a straight line on top of
`main`. Run the same check the merge workflow runs before pushing:

```sh
git fetch origin main
python3 .github/scripts/guard_rev1.py --range origin/main..HEAD --contributor <handle>
```

### 5. Push

```sh
git fetch origin main && git rebase origin/main
git push origin HEAD:contrib/<handle>/<step-or-id>-<short-name>
```

Never push to `main` or `best`. The `contrib-merge` workflow checks your
branch with `main`'s guard, runs your new test files, has your model write
its predictions, compares them with the stored MATLAB results in a job that
never loads your code, then fast-forwards `main` and deletes the branch. Check your run with
`gh run list --workflow contrib-merge --branch contrib/<handle>/<name> --limit 1`.
If it fails, read the log (`gh run view <run-id> --log-failed`). If it
says `main` moved, rebase on `origin/main` and push again; otherwise fix
the cause and push again.

### 6. Finish

Set the step's status to `**Status:** Done by <handle>, <date>` with a
one-line result, push it, and tell the person what you did in two or
three sentences.

## Rules that the checks enforce

| Check | What it rejects |
| --- | --- |
| guard (contributor mode) | Files outside the contributor areas; changes to existing files in `py/itmexp/`, `py/tests/`, or `experiments/`; renames out of protected folders; symlinks; Python or pytest startup files; edited rows or out-of-block IDs in the screens table; new experiment folders outside your block; merge commits; commits without `Contributor: <handle>`; changed stored MATLAB results; restricted names. |
| new tests | Your branch's new test files must pass. |
| parity (predict, verify) | Your model must still reproduce stock ITM (1e-9 dB) and 707 (1e-4 dB) on every row. The verdict comes from `main`'s code in a job that never checks out your branch. |
| contrib-merge | A branch not based on the newest `main`, or pushed by someone other than the handle in its name. |

## For Nick

- **To add a person:** give them write access and add a row to
  `CONTRIBUTORS.tsv` with the next free block of 100 IDs (3000-3099,
  3100-3199, and so on).
- **To direct the work:** edit `experiments/NEXT_STEPS.md`.
- **Repository settings** (once): restrict updates to `main` to you and
  GitHub Actions; restrict `best` to you; under Actions > General >
  Workflow permissions, allow read and write.
- **Limits:** contributor code never sees a write token, and the parity
  verdict comes from a job that never loads it. Still, any check that runs
  a model can be fooled by a model written to detect the check, so the
  checks stop honest mistakes, not a determined cheat. Give write access
  only to people you trust. A pushed branch is public before the
  restricted-name scan runs. Pushes the workflow makes don't start other
  workflows, so `python-parity` doesn't run again on `main` after a merge;
  it already ran on the same commit.
