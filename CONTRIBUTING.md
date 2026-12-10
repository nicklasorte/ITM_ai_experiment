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
- You can edit `py/variant/`, `experiments/`, and `results/`. In
  `py/itmexp/` and `py/tests/` you can add files but not change existing
  ones: they hold the parity checks against MATLAB. Never edit `eval/`,
  `data/`, `FRAMEWORK.md`, `program.md`, `CLAUDE.md`, or this file.
- Run `python -m pytest -q py/tests` before you commit. Every test must
  pass, including the ones you didn't write.
- If you run an experiment, use an experiment ID from the person's block
  in `CONTRIBUTORS.tsv`, write the run to `experiments/<id>-<name>/`, and
  append one row to `results/python_screens_rev1.tsv`. A Python run is a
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

Run the guard before pushing:
`python3 .github/scripts/guard_rev1.py --range origin/main..HEAD`.

### 5. Push

```sh
git fetch origin main && git rebase origin/main
git push origin HEAD:contrib/<handle>/<step-or-id>-<short-name>
```

Never push to `main` or `best`. The `contrib-merge` workflow merges your
branch into `main` if the guard and the parity tests pass, then deletes
the branch. Check it with
`gh run list --workflow contrib-merge --limit 1`. If it fails, read the log
(`gh run view --log-failed`), fix the cause, and push the branch again.

### 6. Finish

Set the step's status to `**Status:** Done by <handle>, <date>` with a
one-line result, push it, and tell the person what you did in two or
three sentences.

## Rules that the checks enforce

| Check | What it rejects |
| --- | --- |
| guard | Files outside the editable folders; changes to existing harness or test files; edited or deleted rows in the results tables; experiment IDs outside your block; a missing `Contributor:` trailer; restricted names. |
| python-parity | Any change that stops the Python evaluator from reproducing the stored MATLAB results. |
| contrib-merge | A branch that doesn't merge cleanly into `main`, or that was pushed by someone other than the handle in its name. |

## For Nick

- **To add a person:** give them write access and add a row to
  `CONTRIBUTORS.tsv` with the next free block of 100 IDs (3000-3099,
  3100-3199, and so on).
- **To direct the work:** edit `experiments/NEXT_STEPS.md`.
- **Repository settings** (once): restrict updates to `main` to you and
  GitHub Actions; restrict `best` to you; under Actions > General >
  Workflow permissions, allow read and write.
- **Limits:** the checks stop agent mistakes, not a hostile collaborator,
  who could edit a workflow on their own branch. A pushed branch is public
  before the restricted-name scan runs.
