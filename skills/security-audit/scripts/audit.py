"""Full security audit of a repository, part by part, with a second independent check of every finding.

  python audit.py <repo> --out <dir> [--scope web/src --scope supabase] [--exclude web/src/components/home]
                  [--effort medium|high] [--parallel 6] [--cross] [--plan-only]

Works on a copy of the files git tracks (no .env, no files made for keys; run scan.py first, a key written in the code goes along), read only, with no network and no shell for the agents.
Run the same command again after a limit or a crash: finished parts are not repeated.
Result: <out>/report/report.md and findings.json. The method and the prompts: ../engine (Cloudflare, MIT).
"""
import argparse, hashlib, json, os, pathlib, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

ENGINE = pathlib.Path(__file__).resolve().parent.parent / "engine"
SECRET = re.compile(r"(^|/)(\.env[^/]*|[^/]*\.(env|pem|key|p12|pfx|jks|keystore)|id_(rsa|ed25519)[^/]*|[^/]*token[^/]*\.txt|\.npmrc|\.pypirc|\.netrc|\.git-credentials|\.htpasswd|[^/]*(credentials?|service[_-]?account)[^/]*\.(json|ya?ml|txt|ini)|[^/]*\.(kdbx|sqlite3?|db|tfstate|tfvars))$", re.I)

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("repo", type=pathlib.Path); ap.add_argument("--out", type=pathlib.Path, required=True)
ap.add_argument("--scope", action="append", default=[]); ap.add_argument("--exclude", action="append", default=[])
ap.add_argument("--effort", default="medium"); ap.add_argument("--model", default="opus"); ap.add_argument("--parallel", type=int, default=6)
ap.add_argument("--cross", action="store_true", help="one more pass over the questions the parts left open")
ap.add_argument("--plan-only", action="store_true")
a = ap.parse_args()
out, target = a.out.resolve(), a.out.resolve() / "target"


def node(script, *args, ok=(0,)):
    r = subprocess.run(["node", str(ENGINE / script), *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    print((r.stdout + r.stderr).strip()[-1500:], flush=True)
    if r.returncode not in ok:
        sys.exit(f"{script} ended with {r.returncode}")


def git(*args, cwd=target):
    return subprocess.run(["git", "-c", "core.autocrlf=false", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", check=True).stdout


def copy_target():
    state = hashlib.sha256((str(a.repo.resolve()) + git("rev-parse", "HEAD", cwd=a.repo) + git("diff", "HEAD", cwd=a.repo)).encode()).hexdigest(); mark = out / "source.txt"
    if target.exists():
        if not mark.exists() or mark.read_text() != state:
            sys.exit(f"{out} belongs to another repository or an earlier state of the code, or its copy was not finished. Take a new --out folder")
        return
    names = [n for n in git("ls-files", "-z", cwd=a.repo).split("\0") if n and not SECRET.search(n)]
    for n in names:
        src = a.repo / n
        if src.is_file() and not src.is_symlink():
            (target / n).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, target / n)
    git("init", "-q"); git("add", "-A", "-f")
    git("-c", "user.name=audit", "-c", "user.email=audit@localhost", "commit", "-qm", "copy for the audit"); mark.write_text(state)      # only a finished copy counts
    left = [n for n in git("ls-files", "-z", cwd=a.repo).split("\0") if n and SECRET.search(n)]
    print(f"copied {len(names)} tracked files" + (f"; left out, they may hold keys: {', '.join(left[:20])}" if left else ""), flush=True)


def ask(prompt, reply):
    """One read-only agent. The prompt goes through stdin: the command line on Windows is too short for it."""
    if reply.exists():
        return True
    cmd = [shutil.which("claude"), "-p", "--output-format", "json", "--setting-sources", "", "--strict-mcp-config", "--disable-slash-commands",
           "--model", a.model, "--effort", a.effort, "--tools", "Read,Grep,Glob", "--allowedTools", "Read,Grep,Glob"]
    note = ""
    for _ in range(2):
        t = time.time()
        try:
            with prompt.open(encoding="utf-8") as f:
                r = subprocess.run(cmd, stdin=f, capture_output=True, text=True, encoding="utf-8", cwd=target, timeout=1800)
            j = json.loads(r.stdout)
        except (ValueError, subprocess.TimeoutExpired) as e:
            note = str(e)[:150]
            continue
        if not j.get("is_error") and "{" in j.get("result", ""):
            reply.write_text(j["result"], encoding="utf-8")
            print(f"  {prompt.stem} {time.time() - t:.0f}s", flush=True)
            return True
        note = str(j.get("result"))[:150]
    print(f"  {prompt.stem} NO REPLY: {note}", flush=True)
    return False


def run_all(prompts, replies):
    replies.mkdir(parents=True, exist_ok=True)
    jobs = sorted(prompts.glob("*.md"))
    with ThreadPoolExecutor(a.parallel) as ex:
        done = list(ex.map(lambda p: ask(p, replies / f"{p.stem}.txt"), jobs))
    if not all(done):
        sys.exit(f"{done.count(False)} of {len(done)} prompts have no reply: run the same command again")


out.mkdir(parents=True, exist_ok=True)
copy_target()
plan = out / "plan"
if not (plan / "plan.json").exists():
    node("unit-review/plan-units.cjs", "--repo", target, "--out", plan, "--skip-symlinks",
         *[x for s in a.scope for x in ("--scope", s)], *[x for e in a.exclude for x in ("--exclude", e)])
n = len(list((plan / "packets").glob("*.md")))
print(f"{n} parts, then about {max(1, n // 4)} checks", flush=True)
if a.plan_only:
    sys.exit()
merge = ["--plan", plan / "plan.json", "--results", out / "replies", "--out", out / "report", "--repo", target,
         "--model", a.model, "--effort", a.effort, "--check-severity", "low"]
run_all(plan / "packets", out / "replies")
node("unit-review/merge-units.cjs", *merge, "--check-packets", out / "check")
run_all(out / "check", out / "verdicts")
node("unit-review/merge-units.cjs", *merge, "--verdicts", out / "verdicts")
if a.cross:
    if not (out / "cross" / "items.json").exists():
        node("unit-review/cross-unit.cjs", "--report", out / "report/findings.json", "--plan", plan / "plan.json", "--out", out / "cross", "--repo", target)
    run_all(out / "cross", out / "cross-replies")
    node("unit-review/cross-unit.cjs", "--report", out / "report/findings.json", "--packets", out / "cross", "--replies", out / "cross-replies", "--out", out / "report", "--repo", target)

rank = ["critical", "high", "medium", "low", "informational"]
rows = [(f, f.get("check") or {}) for f in json.loads((out / "report/findings.json").read_text(encoding="utf-8"))["findings"]]
rows = [(f, c) for f, c in rows if c.get("verdict") in ("confirmed", "unclear")]
rows.sort(key=lambda r: rank.index(r[1].get("severity") or r[0]["severity"]))
print("\nConfirmed or unclear, most serious first (several rows can share one cause):")
for f, c in rows:
    print(f"  {c.get('severity') or f['severity']:8} {c['verdict']:9} {f['file']}:{f['line']}  {f['title'][:140]}")
print(f"\nreport: {out / 'report/report.md'}")
