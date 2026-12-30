"""Do the tests notice a mistake? Breaks the code on purpose, one small fault at a time, and runs the tests on each.

  python mutate.py <project> --cmd "<test command>" --files src/price.ts app/rules.py [--max 60] [--parallel 6]
  python mutate.py <project> --cmd "<test command>" --diff master        only the lines changed since master

Works in copies of the tracked files, the project itself is never touched. Any language, any test runner: the command
runs in the copy, exit 0 = the tests noticed nothing. node_modules is linked, not copied: tests that write into it write
into yours. A Python .venv is used by its full path.
Prints the faults nobody noticed. Each is one of three: a missing test, dead code, or a change without effect.
"""
import argparse, os, pathlib, random, re, shutil, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("project", type=pathlib.Path); ap.add_argument("--cmd", required=True); ap.add_argument("--files", nargs="*", default=[]); ap.add_argument("--diff")
ap.add_argument("--max", type=int, default=60); ap.add_argument("--parallel", type=int, default=6); ap.add_argument("--timeout", type=int, default=0); ap.add_argument("--seed", type=int, default=1)
a = ap.parse_args()
root = a.project.resolve()
sys.stdout.reconfigure(encoding="utf-8")
SWAPS = [(r" <= ", " < "), (r" >= ", " > "), (r" < ", " <= "), (r" > ", " >= "), (r" === ", " !== "), (r" !== ", " === "), (r" == ", " != "), (r" != ", " == "),
         (r" and ", " or "), (r" or ", " and "), (r" && ", " || "), (r" \|\| ", " && "), (r" \+ ", " - "), (r" - ", " + "), (r" \* ", " + "), (r" // ", " + "), (r" / ", " * "), (r" % ", " + "),
         (r"\bTrue\b", "False"), (r"\bFalse\b", "True"), (r"\btrue\b", "false"), (r"\bfalse\b", "true"), (r"\bnot (?!in\b)", ""), (r"\bnot in\b", "in"), (r"(?<=[(\s])!(?=[\w(])", ""),
         (r"\bmin\(", "max("), (r"\bmax\(", "min("), (r"\+=", "-="), (r"-=", "+="), (r"(?<![\w.\"'#-])(\d{1,6})(?![\w.\"'%])", lambda m: str(int(m[1]) + 1))]
COMMENT = re.compile(r"^\s*(#|//|/?\*|--|\"\"\"|''')")
IMPORT = re.compile(r"^\s*(import|from|export \*|package|using|@|type |interface )")


def git(*args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8", check=True).stdout


def quoted(line):
    """Positions inside string literals: words there are not logic."""
    spots, q = set(), None
    for i, ch in enumerate(line):
        if q:
            spots.add(i)
            if ch == q and line[i - 1] != "\\":
                q = None
        elif ch in "\"'`":
            q = ch
    return spots


def faults(file, only):
    text = (root / file).read_text(encoding="utf-8"); lines = text.split("\n"); py = file.endswith(".py"); doc = False
    for n, line in enumerate(lines):
        if py and line.count('"""') % 2:
            doc = not doc
            continue
        if doc or (only is not None and n + 1 not in only) or not line.strip() or COMMENT.match(line) or IMPORT.match(line):
            continue
        inside, news = quoted(line), []
        for pat, rep in SWAPS:
            for m in re.finditer(pat, line):
                if m.start() not in inside and not (pat == r" // " and not py):
                    news.append(line[:m.start()] + (rep(m) if callable(rep) else rep) + line[m.end():])
        body, pad = line.strip(), line[:len(line) - len(line.lstrip())]
        whole = all(body.count(x) == body.count(y) for x, y in ("()", "[]", "{}"))
        if whole and re.match(r"return\b.+", body) and body.rstrip(";") not in ("return None", "return null", "return undefined"):
            news.append(pad + ("return None" if py else "return null;"))
        elif whole and re.match(r"(raise|throw)\b|(await )?[\w.\[\]]+(\(.*\);?$| [-+*/|]?= .+[^,({\[]$)", body) and not re.match(r"(const|let|var|val|def|class|if|for|while)\b", body):
            news.append(pad + ("pass" if py else ";"))
        for new in news:
            changed = "\n".join(lines[:n] + [new] + lines[n + 1:])
            if py:
                try:
                    compile(changed, file, "exec")
                except SyntaxError:
                    continue
            yield file, n + 1, line.strip(), new.strip() or "(line removed)", changed


def inside(f):
    """a path inside the project, or the end: only copies are ever broken"""
    p = (root / f).resolve()
    if root not in p.parents or not p.is_file():
        sys.exit(f"not a file of this project: {f}")
    return p.relative_to(root).as_posix()


only = {inside(f): None for f in a.files}
if a.diff:
    name = None
    for l in git("diff", "-U0", "--no-color", "--relative", a.diff, "--", *a.files).splitlines():
        if l.startswith("+++ "):
            name = l[6:] if l.startswith("+++ b/") else None
        elif name and (m := re.match(r"@@ .* \+(\d+)(?:,(\d+))? @@", l)) and not re.search(r"(^|/)(tests?|__tests__|e2e)/|test_|_test\.|\.(test|spec)\.|\.(md|json|ya?ml|lock|css|html|sql|toml)$", name):
            only[name] = (only.get(name) or set()) | set(range(int(m[1]), int(m[1]) + int(m[2] or 1)))
if not only:
    sys.exit("no code to break: give --files or --diff")
every = [f for name, rows in only.items() for f in faults(name, rows)]
random.Random(a.seed).shuffle(every)
first, rest, seen = [], [], set()
for f in every:  # one fault for each line before a second one for any
    (rest if f[:2] in seen else first).append(f); seen.add(f[:2])
picked = (first + rest)[:a.max]
print(f"{len(every)} possible faults in {len(only)} files, trying {len(picked)}", flush=True)

tmp = pathlib.Path(tempfile.mkdtemp(prefix="mutate-")); local = threading.local(); names = iter(range(10_000)); lock = threading.Lock(); links = []


def copy():
    with lock:
        d = tmp / str(next(names))
    for f in git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0"):
        if f and (root / f).is_file():
            (d / f).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(root / f, d / f)
    for nm in [root / "node_modules", *root.glob("*/node_modules")]:
        if nm.is_dir():
            link = d / nm.relative_to(root)
            if os.name == "nt":
                subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(nm)], capture_output=True, check=True)
            else:
                link.symlink_to(nm)
            links.append(link)
    return d


def run(d, limit):
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": os.pathsep.join([str(d), os.environ.get("PYTHONPATH", "")]), "CI": "1"}
    p = subprocess.Popen(a.cmd, shell=True, cwd=d, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    try:
        return p.communicate(timeout=limit)[0], p.returncode
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True) if os.name == "nt" else p.kill()
        return "", 124


def attempt(f):
    if not hasattr(local, "d"):
        local.d = copy()
    path = (local.d / f[0]).resolve(); assert tmp.resolve() in path.parents, "outside the copy"; before = path.read_text(encoding="utf-8")
    try:
        path.write_text(f[4], encoding="utf-8")
        return f, run(local.d, limit)[1]
    finally:
        path.write_text(before, encoding="utf-8")


try:
    d = copy(); t = time.time(); text, code = run(d, 900); took = time.time() - t; limit = a.timeout or int(took * 4 + 20)
    if code:
        sys.exit(f"the tests fail before any fault, nothing to measure:\n{text[-1500:]}")
    for name in only:  # an installed or cached copy of the code would make every fault look unnoticed
        p = d / name; good = p.read_text(encoding="utf-8"); p.write_text("%% not code %%\n", encoding="utf-8")
        if run(d, limit)[1] == 0:
            print(f"!! {name}: destroyed completely and the tests still pass. They never load it, or load another copy of it.")
        p.write_text(good, encoding="utf-8")
    print(f"tests take {took:.0f} s, about {took * len(picked) / a.parallel / 60:.1f} min for all", flush=True)
    with ThreadPoolExecutor(a.parallel) as ex:
        done = list(ex.map(attempt, picked))
    alive = sorted((f for f, c in done if c == 0), key=lambda f: f[:2])
    late = sorted((f for f, c in done if c == 124), key=lambda f: f[:2])
    print(f"\nnoticed {len(done) - len(alive) - len(late)} of {len(done) - len(late)}." + (f" {len(late)} more ran out of time ({limit} s) and are not counted: {', '.join(f'{f[0]}:{f[1]}' for f in late[:10])}" if late else "") + " Not noticed:")
    for f in alive:
        print(f"  {f[0]}:{f[1]}\n      {f[2][:150]}\n   -> {f[3][:150]}")
finally:
    for l in links:
        os.rmdir(l) if os.name == "nt" else l.unlink()
    shutil.rmtree(tmp, ignore_errors=True)
