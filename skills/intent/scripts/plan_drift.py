"""File-level drift between a plan.md and what actually changed in git.

    python plan_drift.py <path/to/plan.md> [--base SHA]

Reads `Base commit:` and the backticked paths under `## Files that change` from plan.md.
Changed = `git diff --name-only <base>` (commits since base plus uncommitted edits) + untracked files.
The plan's own intent/ folder is never counted as drift.
Exit 0 no drift, 1 drift, 2 plan or git problem.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

SHA = re.compile(r"^Base commit:\s*`?([0-9a-fA-F]{7,40})`?", re.M)
PATH = re.compile(r"`([^`\s]+)`")


def fail(msg, **extra):
    print(json.dumps({"error": msg, **extra}))
    sys.exit(2)


def git(repo, *args):
    r = subprocess.run(["git", "-c", "core.quotepath=off", "-C", str(repo), *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        fail(f"git {' '.join(args)} failed", stderr=r.stderr.strip())
    return r.stdout


def planned_paths(text):
    m = re.search(r"^## Files that change\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        fail("plan.md has no '## Files that change' section")
    out = []
    for line in m.group(1).splitlines():
        if line.lstrip().startswith(("-", "*")):
            out += [p[2:] if p.startswith("./") else p for p in PATH.findall(line)]
    return sorted(set(p.replace("\\", "/") for p in out))


def covered(path, planned):
    return any(path == p or (p.endswith("/") and path.startswith(p)) for p in planned)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--base")
    a = ap.parse_args()
    plan = Path(a.plan).resolve()
    text = plan.read_text(encoding="utf-8")
    repo = Path(git(plan.parent, "rev-parse", "--show-toplevel").strip())
    base = a.base
    if not base:
        m = SHA.search(text)
        if not m:
            fail("no 'Base commit: <sha>' line in plan.md and no --base")
        base = m.group(1)
    planned = planned_paths(text)
    if not planned:
        fail("no backticked paths under '## Files that change'")
    own = plan.parent.relative_to(repo).as_posix() + "/"
    changed = set(git(repo, "diff", "--name-only", base).splitlines())
    changed |= set(git(repo, "ls-files", "--others", "--exclude-standard").splitlines())
    changed = sorted(p for p in changed if not p.startswith(own))
    unplanned = [p for p in changed if not covered(p, planned)]
    untouched = [p for p in planned
                 if not any(c == p or (p.endswith("/") and c.startswith(p)) for c in changed)]
    print(json.dumps({"base": base, "planned": planned, "changed": changed,
                      "unplanned": unplanned, "planned_untouched": untouched,
                      "drift": bool(unplanned or untouched)}, indent=1))
    sys.exit(1 if unplanned or untouched else 0)


if __name__ == "__main__":
    main()
