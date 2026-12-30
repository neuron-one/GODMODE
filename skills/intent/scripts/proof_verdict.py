"""Proof verdict for an intent folder, computed from files, never from a model's opinion.

    python proof_verdict.py <path/to/plan.md> [--timeout SEC]

Method after Anthropic's code-modernization plugin (proof_pack.py, 2026-10):
1. Clean run: the results file is deleted, the test command runs, counts come from the runner's own
   JUnit XML. No results file, or zero tests executed, is a failure.
2. Every Constraint of intent.md (`- C1: ...`) is named in plan.md. A named test that is absent from the
   results or skipped is "named, not run". `manual` items are listed as waiting for a person, never ticked.
3. Canary: one line of the new code is broken on purpose; the tests must go red. The file is backed up
   first and restored byte for byte (checked by hash) whatever happens.

plan.md, section `## Proof`:
    Test command: `python -m pytest -q --junitxml=.proof/junit.xml`
    Test results: `.proof/junit.xml`
    Canary: `src/price.py:42` -> `return 0`
    - C1: `tests/test_price.py::test_vat`
    - C2: manual - <how a person checks it>

Verdict: PROVEN, PARTLY PROVEN (what is missing) or NOT PROVEN. Recomputed on every run; written to
proof.json next to plan.md. Exit 0 PROVEN, 1 PARTLY PROVEN or NOT PROVEN, 2 plan, repo or restore problem.
Runs the command written in plan.md, like any test command of the project: read the plan of somebody else before.
The results file and the canary must lie inside the repository; a results file that git tracks is refused.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

TICK = r"`([^`]+)`"


def fail(msg, **extra):
    print(json.dumps({"error": msg, **extra}, ensure_ascii=False))
    sys.exit(2)


def section(text, title):
    m = re.search(rf"^## {title}\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def field(block, name):
    m = re.search(rf"^{name}:\s*{TICK}", block, re.M)
    return m.group(1) if m else None


def constraint_ids(intent_text):
    return re.findall(r"^\s*[-*]\s*(C\d+)\s*:", section(intent_text, "Constraints"), re.M)


def constraint_map(proof_block):
    out = {}
    for cid, rest in re.findall(r"^\s*[-*]\s*(C\d+)\s*:\s*(.+)$", proof_block, re.M):
        if rest.strip().lower().startswith("manual"):
            out[cid] = {"manual": rest.strip()[6:].strip(" -:")}
        else:
            out[cid] = {"tests": re.findall(TICK, rest)}
    return out


def read_junit(path):
    """[(classname, name, status)] from a JUnit XML file (pytest, jest-junit, vitest, gotestsum...)."""
    cases = []
    for tc in ET.parse(path).getroot().iter("testcase"):
        tags = {c.tag for c in tc}
        status = "failed" if tags & {"failure", "error"} else "skipped" if "skipped" in tags else "passed"
        cases.append((tc.get("classname") or "", tc.get("name") or "", status))
    return cases


def find_test(spec, cases):
    """`tests/test_x.py::TestA::test_b` or `test_b`: last part is the test name (parametrized ids
    `test_b[1]` match too), the rest must appear in the classname with / and :: read as dots."""
    parts = spec.split("::")
    name = parts[-1]
    prefix = ".".join([re.sub(r"\.py$", "", parts[0]).replace("/", ".").replace("\\", ".")] + parts[1:-1]) \
        if len(parts) > 1 else ""
    hits = [s for cls, n, s in cases
            if (n == name or n.startswith(name + "[")) and (not prefix or prefix in cls or cls in prefix)]
    if not hits:
        return "named, not run"
    if "failed" in hits:
        return "failed"
    return "passed" if "passed" in hits else "named, not run"


def inside(repo, name):
    p = (repo / name).resolve()
    if repo.resolve() not in p.parents or ".git" in p.relative_to(repo.resolve()).parts:
        fail("a path outside the repository", file=name)
    return p


def run_tests(repo, cmd, results, timeout):
    if results.exists():
        results.unlink()
    try:
        r = subprocess.run(cmd, shell=True, cwd=repo, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout)
        code, tail = r.returncode, (r.stdout + r.stderr)[-1500:]
    except subprocess.TimeoutExpired:
        code, tail = -1, f"timed out after {timeout}s"
    cases = read_junit(results) if results.exists() else None
    return code, cases, tail


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canary(repo, spec, cmd, results, timeout):
    m = re.match(r"^\s*`([^`]+):(\d+)`\s*->\s*`([^`]*)`", spec)
    if not m:
        fail("Canary line must read: Canary: `path:LINE` -> `replacement`", canary=spec)
    target, line_no, repl = inside(repo, m.group(1)), int(m.group(2)), m.group(3)
    if not target.is_file():
        fail("canary file not found", file=m.group(1))
    raw = target.read_bytes()
    lines = raw.decode("utf-8").splitlines(keepends=True)
    if not 1 <= line_no <= len(lines):
        fail("canary line out of range", file=m.group(1), line=line_no, lines=len(lines))
    before = sha(target)
    backup = Path(tempfile.mkdtemp(prefix="canary-")) / target.name
    shutil.copy2(target, backup)
    old = lines[line_no - 1]
    eol = old[len(old.rstrip("\r\n")):]
    lines[line_no - 1] = old[:len(old) - len(old.lstrip())] + repl + eol
    try:
        target.write_bytes("".join(lines).encode("utf-8"))
        code, cases, _ = run_tests(repo, cmd, results, timeout)
    finally:
        shutil.copy2(backup, target)
        if sha(target) != before:
            fail("canary restore FAILED: file differs from its backup", file=str(target), backup=str(backup))
    red = any(s == "failed" for _, _, s in cases or [])      # a timeout or a runner that did not start is no proof that a test notices
    return {"at": f"{m.group(1)}:{line_no}", "replacement": repl, "tests_went_red": red, "exit": code, "restored": True}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--timeout", type=int, default=1800)
    a = ap.parse_args()
    plan = Path(a.plan).resolve()
    intent = plan.parent / "intent.md"
    if not intent.exists():
        fail("no intent.md next to plan.md")
    r = subprocess.run(["git", "-C", str(plan.parent), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if r.returncode != 0:
        fail("plan.md is not inside a git repo", stderr=r.stderr.strip())
    repo = Path(r.stdout.strip())
    proof = section(plan.read_text(encoding="utf-8"), "Proof")
    cmd, res = field(proof, "Test command"), field(proof, "Test results")
    if not cmd or not res:
        fail("plan.md ## Proof needs 'Test command: `...`' and 'Test results: `<junit xml path>`'")
    results = inside(repo, res)
    if results.suffix != ".xml" or subprocess.run(["git", "-C", str(repo), "ls-files", "--error-unmatch", str(results)], capture_output=True).returncode == 0:
        fail("Test results must be an .xml file that the tests write and git does not track", file=res)
    results.parent.mkdir(parents=True, exist_ok=True)

    not_proven, partly = [], []
    code, cases, tail = run_tests(repo, cmd, results, a.timeout)
    ran = [c for c in cases or [] if c[2] != "skipped"]
    counts = {"exit": code, "executed": len(ran), "passed": sum(c[2] == "passed" for c in ran),
              "failed": sum(c[2] == "failed" for c in ran), "skipped": sum(c[2] == "skipped" for c in cases or [])}
    if cases is None:
        not_proven.append("test runner wrote no results file")
    elif not ran:
        not_proven.append("zero tests executed")
    if code != 0 or counts["failed"]:
        not_proven.append(f"test run failed (exit {code}, {counts['failed']} failed)")

    ids, mapped = constraint_ids(intent.read_text(encoding="utf-8")), constraint_map(proof)
    constraints, waiting = {}, []
    if not ids:
        partly.append("intent.md Constraints carry no ids (- C1: ...)")
    for cid in ids:
        m = mapped.get(cid)
        if m is None or (not m.get("tests") and "manual" not in m):
            constraints[cid] = "unmapped"
            partly.append(f"{cid} has no test and no manual check in plan.md")
        elif "manual" in m:
            constraints[cid] = "waiting for a person"
            waiting.append(f"{cid}: {m['manual']}")
        else:
            st = [find_test(t, cases or []) for t in m["tests"]]
            constraints[cid] = {t: s for t, s in zip(m["tests"], st)}
            if "failed" in st:
                not_proven.append(f"{cid} test failed")
            elif "named, not run" in st:
                partly.append(f"{cid}: named, not run")

    cm = re.search(r"^Canary:\s*(.+)$", proof, re.M)
    can = None
    if not cm:
        partly.append("no canary in plan.md: tests never shown able to fail")
    elif not not_proven:  # a canary on a red suite proves nothing
        can = canary(repo, cm.group(1), cmd, results, a.timeout)
        if not can["tests_went_red"]:
            not_proven.append(f"canary at {can['at']} made no test fail (exit {can['exit']})")
        code, cases, tail = run_tests(repo, cmd, results, a.timeout)  # leave the results file of the real code, not the canary
        if code != 0 or sorted(c for c in cases or [] if c[2] != "skipped") != sorted(ran):      # the order may differ
            not_proven.append(f"the tests did not come back green after the canary (exit {code})")

    verdict = "NOT PROVEN" if not_proven else "PARTLY PROVEN" if partly else "PROVEN"
    out = {"verdict": verdict, "not_proven": not_proven, "missing": partly, "waiting_for_person": waiting,
           "tests": counts, "constraints": constraints, "canary": can}
    if not_proven:
        out["test_output_tail"] = tail
    (plan.parent / "proof.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False))
    sys.exit(0 if verdict == "PROVEN" else 1)


if __name__ == "__main__":
    main()
