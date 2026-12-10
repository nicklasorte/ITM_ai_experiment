# Contributing with Claude

This page is for people other than Nick who want to run experiments in this
repository with Claude (Fable or Opus) in Claude Code. You point Claude at
the repository, it does the work, and the work lands on `main` without a
pull request. Read [CLAUDE.md](CLAUDE.md) and [program.md](program.md) too;
their rules apply to you.

## Before you start

Ask Nick for two things:

1. **Write access** to `nicklasorte/ITM_ai_experiment`.
1. **An ID block.** Nick adds a row for you to
   [CONTRIBUTORS.tsv](CONTRIBUTORS.tsv) with your GitHub handle and a
   block of 100 experiment IDs, for example 3000 to 3099. Every experiment
   you run uses an ID from your block, so two contributors never write the
   same row to `results/results.tsv`.

## What you need

- **Claude Code on your own computer**, not a cloud session. The evaluator
  runs in MATLAB, and Claude's cloud sessions don't have MATLAB.
- **MATLAB R2025b** with Mapping Toolbox and Parallel Computing Toolbox
  (`batch` jobs need it), and the MATLAB MCP server connected to
  Claude Code.
- **The sibling repositories** next to this one:
  `matlab_itm` at the commit pinned in `eval/itm_exp_paths_rev1.m`. If you
  keep it somewhere else, set the `ITM_EXP_MATLAB_ITM` environment
  variable. You need `matlab_itu_p452` and `itu_p2001` only to rebuild
  data, which contributors don't do.

## Install the skills (recommended)

Nick's public skills repository,
[nicklasorte/skills](https://github.com/nicklasorte/skills), has skills
that match the jobs in this repo. Install these into `~/.claude/skills/`
so Claude Code can load them:

| Skill | Use it for |
| --- | --- |
| `matlab-builtin-first` | Every change to MATLAB code in `itm_variant/`: built-in functions first, then lint and run before committing. |
| `matlab-code-to-report` | Understanding what an entry point such as `eval/run_eval_rev1.m` actually computes, with file and line citations. |
| `red-team-review` | The reviewer role: an independent attempt to break a candidate or a batch result. Use a fresh session that didn't see the work. |
| `loop-graph-workflow` | Running a batch plan as a checked loop with one approval point at the end. |
| `google-developer-writing-style` | LOG entries, batch plans, and commit messages (this repo's writing standard). |

To install them:

```sh
git clone --depth 1 https://github.com/nicklasorte/skills /tmp/nick-skills
mkdir -p ~/.claude/skills
for s in matlab-builtin-first matlab-code-to-report red-team-review \
         loop-graph-workflow google-developer-writing-style; do
  cp -R "/tmp/nick-skills/skills/$s" ~/.claude/skills/
done
```

Or tell Claude: "Install those five skills from github.com/nicklasorte/skills
into ~/.claude/skills." Restart Claude Code afterward.

Where a skill and this repository disagree, this repository's rules win.
For example, `red-team-review` normally commits its report to a new branch;
here it goes under `experiments/` on your `contrib/` branch.

## Step 1: Prove your machine matches

Before any of your results count, run the parity check once and commit its
summary:

```matlab
addpath eval
run_eval_rev1(Tag="<first ID in your block>-parity", Parity=true);
```

It must report that the untouched variant reproduces the baseline exactly.
If it doesn't, stop and tell Nick; a different MATLAB version or a
different `matlab_itm` commit is the usual cause. Nick then records your
parity tag and date in `CONTRIBUTORS.tsv`.

## Step 2: Tell Claude what to do

Start Claude Code in your clone and say something like:

> Read CLAUDE.md, program.md, and CONTRIBUTING.md. My GitHub handle is
> `<handle>`. Run the experiment in `experiments/batches/<plan>.md` using
> IDs from my block, use the installed skills where they fit, and push
> when done.

Claude follows the contributor rules below.

## Contributor rules for Claude

- Use only IDs from the handle's block in `CONTRIBUTORS.tsv`, and only
  after its parity tag is filled in.
- Edit only `itm_variant/`, `experiments/`, and `results/`. Add new rows
  to `results/results.tsv`; never change or remove existing rows.
- Put new physics behind a switch in `itm_variant/params_exp.m` whose
  default leaves the stock model unchanged. Rerun the parity check before
  pushing any change under `itm_variant/`.
- End every commit message with the trailer `Contributor: <handle>`, plus
  the usual `Agent-Role:` trailer.
- Run the guard before pushing:
  `python3 .github/scripts/guard_rev1.py --range origin/main..HEAD`.
- Push to a branch named `contrib/<handle>/<id>-<short-name>`, never to
  `main` or `best`:

  ```sh
  git fetch origin main && git rebase origin/main
  git push origin HEAD:contrib/<handle>/<id>-<short-name>
  ```

- Never merge into `best`. A run that passes the acceptance rule is a
  *candidate*. Log it as one in `experiments/LOG.md`; Nick decides whether
  it becomes a keep (see "Keeps" below).

## What happens after you push

The `contrib-merge` workflow merges your branch into the newest `main`,
runs the guard on the result, and pushes `main` if the guard passes. Then
it deletes your branch. Jobs run one at a time.

If the job fails, open its log on the repository's **Actions** tab. The
usual causes:

| Error | Fix |
| --- | --- |
| Doesn't merge cleanly | `git fetch origin main && git rebase origin/main`, then push the branch again. |
| ID outside your block | Renumber the run with an ID from your block. |
| Protected path | Move the change into an editable folder, or ask Nick. |
| Missing `Contributor:` trailer | `git commit --amend` (or rebase) to add it, then push again. |
| Restricted name | Rename the part by its public source. The log doesn't print the term; ask Nick. |

## Keeps

The acceptance rule in FRAMEWORK.md compares each candidate with the current
best and corrects for how many candidates were scored against it. With
several people working at once, two candidates can each beat a best that
the other is about to replace. So only Nick merges into `best`: he rescores
a candidate against the current best, counts it in the correction, and
merges it if it still passes.

While the lockbox registration in
`experiments/lockbox/LOCKBOX_REGISTRATION_rev1.md` is open, `best` is
frozen and there are no keeps at all. Candidates are still worth logging.

## Data boundaries

Never read lockbox data or ask for lockbox scores. Use only public
sources, and name every model part by its physics and its public source.
