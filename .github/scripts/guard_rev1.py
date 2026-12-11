#!/usr/bin/env python3
"""Repository guard for ITM_ai_experiment (rev 1).

Runs in GitHub Actions on every push and pull request, and locally with
    python3 .github/scripts/guard_rev1.py --range <base>..<head>

Checks (each failure is reported; any failure exits 1):
  1. Agent scope: a commit with an `Agent-Role:` trailer may change only
     itm_variant/, experiments/, results/, and py/ (program.md, CLAUDE.md);
     in py/itmexp/ and py/tests/ it may add files but not change or delete
     existing ones.
  2. Frozen data: data/splits/folds_rev1.csv and the long-term screen list
     match their .sha256 files, and
     every terrain profile CSV matches the SHA-256 in profiles_index_rev1.csv.
  3. Results table: every row of results/results.tsv has the header's field
     count, and experiment IDs are unique.
  4. Restricted names: no tracked text file contains a term from the
     RESTRICTED_TERMS environment variable (comma-separated, set from a
     repository secret so the terms never appear in the repo), matched
     case-insensitively at letter boundaries. Skipped with a
     warning when the variable is empty.
  5. Contributor changes (commits with a `Contributor: <github-handle>`
     trailer, or the whole range with --contributor): see contrib_problems().
     With --contributor HANDLE, also: the range is linear and starts at
     base, and every commit carries `Contributor: HANDLE`.
  7. Reference runs: every file listed in py/tests/reference_runs_rev1.sha256
     (the stored MATLAB results the Python parity tests compare against)
     matches its hash.
  6. File naming (warning only): new .m files outside private/ folders in
     itm_variant/, eval/, or data/ should carry a _revN or _exp suffix.
"""

import argparse
import csv
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

AGENT_ALLOWED = ("itm_variant/", "experiments/", "results/", "py/")
# Inside py/, the harness and its parity tests are add-only for agents and
# contributors: new files are fine, changes to existing ones are not.
PY_ADD_ONLY = ("py/itmexp/", "py/tests/")
CONTRIB_TABLES = ("results/results.tsv", "results/python_screens_rev1.tsv")

# Contributors (CONTRIBUTING.md) work only here. Existing files in the
# add-only areas can't change; experiments/ files can be added only in a
# numbered folder inside the handle's ID block, or as .md in proposals/.
CONTRIB_ALLOWED = ("py/variant/", "py/itmexp/", "py/tests/", "experiments/",
                   "results/python_screens_rev1.tsv")
CONTRIB_ADD_ONLY = ("py/itmexp/", "py/tests/", "experiments/")
CONTRIB_EDITABLE = ("experiments/NEXT_STEPS.md", "experiments/LOG.md")
CONTRIB_SCREENS = "results/python_screens_rev1.tsv"
# File names that change how Python or pytest starts up; never from a contributor
FORBIDDEN_NAMES = {"conftest.py", "pytest.ini", "pytest.toml", ".pytest.ini", ".pytest.toml",
                   "pyproject.toml", "setup.cfg", "tox.ini", "sitecustomize.py",
                   "usercustomize.py", "setup.py"}
# New files in the add-only harness folders: flat (no subfolders, so nothing
# can shadow an existing module), version-suffixed names, or plain data.
NEW_FILE_RULES = {
    "py/itmexp/": re.compile(r"[a-z0-9_]+_rev\d+\.py|[a-z0-9_]+_rev\d+\.(json|csv|sha256|md|txt)", re.ASCII),
    "py/tests/": re.compile(r"test_[a-z0-9_]+_rev\d+\.py|[a-z0-9_]+_rev\d+\.(json|csv|sha256|md|txt)", re.ASCII),
}
REFERENCE_LIST = "py/tests/reference_runs_rev1.sha256"
ZERO_SHA = "0" * 40
ROOT = Path(__file__).resolve().parents[2]
# ID blocks always come from the repository the guard script itself is in
# (main, in the merge workflow), never from the branch being checked.
TRUSTED_ROOT = Path(__file__).resolve().parents[2]

failures = []
warnings = []


def git(*args):
    out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {out.stderr.strip()}")
    return out.stdout


def commits_in_range(rng):
    base, head = rng.split("..")
    if not base or base == ZERO_SHA:
        return [head]
    return [c for c in git("rev-list", "--no-merges", f"{base}..{head}").split() if c]


def has_parent(sha):
    return subprocess.run(["git", "rev-parse", "-q", "--verify", f"{sha}^"], cwd=ROOT,
                          capture_output=True).returncode == 0


def raw_changes(base, head):
    """(status, path, new_mode) for every path changed between two commits.
    Renames are split into a delete and an add, so both paths are checked."""
    out = []
    tok = git("diff", "--raw", "--no-renames", "-z", base, head).split("\0")
    i = 0
    while i < len(tok) - 1:
        meta = tok[i]
        if not meta.startswith(":"):
            i += 1
            continue
        f = meta[1:].split()
        out.append((f[4][0], tok[i + 1], f[1]))
        i += 2
    return out


def trailer(sha, key):
    return git("log", "-1", f"--format=%(trailers:key={key},valueonly)", sha).strip()


def trailered_merges(rng):
    base, head = rng.split("..")
    if not base or base == ZERO_SHA:
        return []
    return [c for c in git("rev-list", "--merges", f"{base}..{head}").split()
            if trailer(c, "Agent-Role") or trailer(c, "Contributor")]


def check_agent_scope(rng):
    for sha in trailered_merges(rng):
        bad = [path for status, path, mode in raw_changes(f"{sha}^1", sha) if not path.startswith(AGENT_ALLOWED)]
        if bad:
            failures.append(f"agent merge commit {sha[:8]} changes protected paths: " + ", ".join(bad[:10]))
    for sha in commits_in_range(rng):
        trailers = trailer(sha, "Agent-Role") or trailer(sha, "Contributor")
        if not trailers:
            continue
        bad = []
        for status, path, mode in raw_changes(f"{sha}^", sha) if has_parent(sha) else []:
            if not path.startswith(AGENT_ALLOWED):
                bad.append(path)
            elif path.startswith(PY_ADD_ONLY) and status != "A":
                bad.append(path)
            elif mode in ("120000", "160000"):
                bad.append(path + " (symlink or submodule)")
        if bad:
            failures.append(
                f"agent commit {sha[:8]} (Agent-Role: {trailers}) changes protected paths: "
                + ", ".join(bad[:10]) + (" ..." if len(bad) > 10 else "")
            )


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def check_frozen_data():
    folds = ROOT / "data/splits/folds_rev1.csv"
    expected = (ROOT / "data/splits/folds_rev1.sha256").read_text().split()[0]
    if sha256(folds) != expected:
        failures.append("data/splits/folds_rev1.csv does not match folds_rev1.sha256")

    screen = ROOT / "data/links/longterm_screen_rev1.csv"
    want = (ROOT / "data/links/longterm_screen_rev1.sha256").read_text().split()[0]
    if sha256(screen) != want:
        failures.append("data/links/longterm_screen_rev1.csv does not match its .sha256")

    index = ROOT / "data/profiles/profiles_index_rev1.csv"
    n = 0
    with open(index, newline="") as f:
        for row in csv.DictReader(f):
            p = ROOT / "data/profiles" / row["dataset"] / f"{row['path_id']}.csv"
            if not p.exists():
                failures.append(f"profile listed in index is missing: {p.relative_to(ROOT)}")
            elif sha256(p) != row["sha256"]:
                failures.append(f"profile hash mismatch: {p.relative_to(ROOT)}")
            n += 1
    on_disk = len(list((ROOT / "data/profiles").glob("*/*.csv")))
    if on_disk != n:
        failures.append(f"profiles on disk ({on_disk}) differ from index rows ({n})")
    return n


def check_results_table():
    for table in CONTRIB_TABLES:
        if (ROOT / table).exists():
            check_one_table(table)


def check_one_table(table):
    lines = (ROOT / table).read_text().splitlines()
    width = len(lines[0].split("\t"))
    ids = []
    for i, line in enumerate(lines[1:], start=2):
        if not line.strip():
            continue
        fields = line.split("\t")
        if len(fields) != width:
            failures.append(f"{table} line {i}: {len(fields)} fields, header has {width}")
        ids.append(fields[0])
    dupes = sorted({x for x in ids if ids.count(x) > 1})
    if dupes:
        failures.append(f"{table} duplicate IDs: " + ", ".join(dupes))


def load_blocks():
    path = TRUSTED_ROOT / "CONTRIBUTORS.tsv"
    blocks = {}
    if not path.exists():
        return blocks
    with open(path, newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            blocks[row["github"].strip().lower()] = (int(row["id_first"]), int(row["id_last"]))
    return blocks


def tsv_lines(sha, table):
    try:
        text = git("show", f"{sha}:{table}")
    except RuntimeError:
        return []
    return [l for l in text.splitlines() if l.strip()]


def contrib_problems(base, head, handle, blocks):
    """Problems with the change base..head for a contributor."""
    probs = []
    if handle not in blocks:
        return [f"'{handle}' is not listed in CONTRIBUTORS.tsv"]
    first, last = blocks[handle]
    for status, path, mode in raw_changes(base, head):
        name = path.rsplit("/", 1)[-1]
        if any(ord(ch) < 32 or ord(ch) == 127 for ch in path):
            probs.append(f"{path!r}: control characters in file names aren't allowed")
        elif not path.startswith(CONTRIB_ALLOWED):
            probs.append(f"{path}: outside the contributor folders")
        elif name in FORBIDDEN_NAMES or name.endswith(".pth"):
            probs.append(f"{path}: this file name changes how Python or pytest starts")
        elif mode in ("120000", "160000"):
            probs.append(f"{path}: symlinks and submodules aren't allowed")
        elif path in CONTRIB_EDITABLE or path == CONTRIB_SCREENS:
            if status == "D":
                probs.append(f"{path}: can't be deleted")
            elif path == "experiments/NEXT_STEPS.md":
                probs += next_steps_problems(base, head, path)
            elif path == "experiments/LOG.md":
                old_t, new_t = file_at(base, path), file_at(head, path)
                if not new_t.startswith(old_t):
                    probs.append(f"{path}: append only; existing text can't change")
        elif path.startswith(CONTRIB_ADD_ONLY) and status != "A":
            probs.append(f"{path}: existing files here can't be changed or deleted")
        elif path.startswith(tuple(NEW_FILE_RULES)):
            folder = next(f for f in NEW_FILE_RULES if path.startswith(f))
            rest = path[len(folder):]
            if "/" in rest or not NEW_FILE_RULES[folder].fullmatch(rest):
                probs.append(f"{path}: new files here must be flat, named like "
                             f"{'test_name_rev1.py' if folder == 'py/tests/' else 'name_rev1.py'}, or data (name_rev1.json, .csv)")
        elif path.startswith("experiments/") and status == "A":
            parts = path.split("/")
            top = parts[1]
            m = re.fullmatch(r"([0-9]+)[-_][A-Za-z0-9._-]+", top, re.ASCII)
            if m and len(parts) >= 3:
                if not first <= int(m.group(1)) <= last:
                    probs.append(f"{path}: experiment ID outside {handle}'s block {first}-{last}")
            elif top == "proposals" and len(parts) == 3 and path.endswith(".md"):
                pass
            else:
                # batches/ holds plans Nick's worker agents run as written, so
                # contributors propose in proposals/ instead (program.md).
                probs.append(f"{path}: new experiments go in a folder named <ID>-<name> from your block; "
                             "plans go in proposals/ as .md files")
    old = tsv_lines(base, CONTRIB_SCREENS)
    new = tsv_lines(head, CONTRIB_SCREENS)
    if old and new[: len(old)] != old:
        probs.append(f"{CONTRIB_SCREENS}: existing rows edited or removed")
    elif new:
        for line in new[len(old) or 1:]:
            rid = line.split("\t")[0]
            m = re.match(r"(\d+)", rid)
            if not m or not first <= int(m.group(1)) <= last:
                probs.append(f"{CONTRIB_SCREENS}: ID {rid} outside {handle}'s block {first}-{last}")
    return probs


def file_at(sha, path):
    try:
        return git("show", f"{sha}:{path}")
    except RuntimeError:
        return ""


def next_steps_problems(base, head, path):
    """Contributors change Status lines and add notes; other lines stay."""
    import difflib
    old_l, new_l = file_at(base, path).splitlines(), file_at(head, path).splitlines()
    bad = [l for l in difflib.ndiff(old_l, new_l)
           if l.startswith("- ") and not l[2:].startswith("**Status:**")]
    return [f"{path}: only Status lines can change, and notes can be added ({len(bad)} other lines removed or changed)"] if bad else []


def check_contributors(rng):
    """Normal mode: each commit with a Contributor trailer, on its own."""
    blocks = load_blocks()
    for sha in commits_in_range(rng):
        handle = trailer(sha, "Contributor").lower()
        if not handle or not has_parent(sha):
            continue
        for p in contrib_problems(f"{sha}^", sha, handle, blocks):
            failures.append(f"contributor commit {sha[:8]}: {p}")


def check_contributor_range(rng, handle):
    """--contributor mode, used by the contrib-merge workflow: the whole branch."""
    base, head = rng.split("..")
    handle = handle.lower()
    if subprocess.run(["git", "merge-base", "--is-ancestor", base, head], cwd=ROOT).returncode != 0:
        failures.append("branch isn't based on the newest main; rebase on origin/main and push again")
        return
    if git("rev-list", "--merges", f"{base}..{head}").strip():
        failures.append("branch contains merge commits; rebase instead of merging")
    commits = git("rev-list", f"{base}..{head}").split()
    if not commits:
        failures.append("branch has no new commits")
    for sha in commits:
        t = trailer(sha, "Contributor").lower()
        if t != handle:
            failures.append(f"commit {sha[:8]} needs the trailer 'Contributor: {handle}'")
    for p in contrib_problems(base, head, handle, load_blocks()):
        failures.append(p)


def check_reference_runs():
    ref = ROOT / REFERENCE_LIST
    if not ref.exists():
        return
    for line in ref.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        want, rel = line.split(None, 1)
        p = ROOT / rel.strip()
        if not p.is_file() or p.is_symlink():
            failures.append(f"reference run file missing: {rel.strip()}")
        elif sha256(p) != want:
            failures.append(f"reference run file changed: {rel.strip()} (the stored MATLAB results are frozen)")


def check_restricted_names():
    terms = [t.strip().lower() for t in os.environ.get("RESTRICTED_TERMS", "").split(",") if t.strip()]
    if not terms:
        warnings.append("RESTRICTED_TERMS is not set; restricted-name scan skipped")
        return
    # Letter boundaries, not word boundaries: catches snake_case identifiers
    # that contain a term, without matching it inside a longer English word.
    pattern = re.compile(
        "|".join(rf"(?<![a-z]){re.escape(t)}(?![a-z])" for t in terms), re.IGNORECASE
    )
    for idx, rel in enumerate(git("ls-files").splitlines(), start=1):
        if pattern.search(rel):
            failures.append(f"restricted name in a tracked file path (entry {idx} of git ls-files)")
            continue
        p = ROOT / rel
        if p.suffix.lower() in {".zip", ".mat", ".png", ".pdf", ".docx"} or not p.is_file():
            continue
        try:
            text = p.read_text(errors="ignore")
        except OSError:
            continue
        for k, line in enumerate(text.splitlines(), start=1):
            if pattern.search(line):
                # Never print the matched term itself: the log is public.
                failures.append(f"restricted name found: {rel}:{k}")
                break


def check_new_file_names(rng):
    base, head = rng.split("..")
    if not base or base == ZERO_SHA:
        return
    added = git("diff", "--name-only", "--diff-filter=A", base, head).splitlines()
    for f in added:
        if not f.endswith(".m") or "/private/" in f:
            continue
        if not f.startswith(("itm_variant/", "eval/", "data/")):
            continue
        if not re.search(r"(_rev\d+|_exp)\.m$", f):
            warnings.append(f"new MATLAB file without a _revN or _exp suffix: {f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--range", default="", help="base..head commit range to inspect")
    ap.add_argument("--contributor", default="", help="check base..head as one contributor branch")
    ap.add_argument("--root", default="", help="repository to check (default: this script's repo)")
    args = ap.parse_args()
    global ROOT
    if args.root:
        ROOT = Path(args.root).resolve()

    if args.contributor:
        if not args.range:
            ap.error("--contributor needs --range base..head")
        check_contributor_range(args.range, args.contributor)
    elif args.range:
        check_agent_scope(args.range)
        check_contributors(args.range)
    if args.range:
        check_new_file_names(args.range)
    n_profiles = check_frozen_data()
    check_reference_runs()
    check_results_table()
    check_restricted_names()

    for w in warnings:
        print(f"::warning::{w}")
    for f in failures:
        print(f"::error::{f}")
    print(f"guard_rev1: {n_profiles} profiles hashed, {len(failures)} failures, {len(warnings)} warnings")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
