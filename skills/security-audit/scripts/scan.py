"""Facts a model cannot know: published vulnerabilities, keys in git history, faults in workflows and shell scripts.

  python scan.py <repo> [--bundle dist] [--min 7]

Sends the names and versions of your packages to osv.dev, names of private packages too. Key values are never printed. Exit 1 = something to look at.
"""
import argparse, json, pathlib, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

def tool(name):
    """gitleaks, osv-scanner, zizmor, actionlint and shellcheck are installed by the user and found on PATH; a missing one is told, never skipped in silence"""
    return shutil.which(name) or name


LOCKS = {"package-lock.json", "npm-shrinkwrap.json", "pnpm-lock.yaml", "yarn.lock", "uv.lock", "poetry.lock", "requirements.txt", "go.mod", "Cargo.lock",
         "gradle.lockfile", "pom.xml", "composer.lock", "Gemfile.lock"}
KEYS = re.compile(rb"sk-ant-|sk-proj-|sk-[A-Za-z0-9]{32,}|sk_live_|rk_live_|whsec_|service_role|\bre_[A-Za-z0-9]{20,}|AIza[A-Za-z0-9_-]{35}|sb_secret_|-----BEGIN [A-Z ]*PRIVATE KEY")
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("repo", type=pathlib.Path); ap.add_argument("--bundle", type=pathlib.Path, action="append", default=[]); ap.add_argument("--min", type=float, default=7)
a = ap.parse_args()
repo = a.repo.resolve()
sys.stdout.reconfigure(encoding="utf-8")


def sh(*cmd):
    return subprocess.run([str(c) for c in cmd], cwd=repo, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)


tracked = [f for f in sh("git", "ls-files", "-z").stdout.split("\0") if f]
real = lambda *ext: [repo / f for f in tracked if f.endswith(ext) and (repo / f).is_file()]


def packages():
    locks = [repo / f for f in tracked if pathlib.PurePath(f).name in LOCKS or re.search(r"requirements[^/]*\.txt$", f)]
    if not locks:
        return ["  no lock files: versions are not fixed, nothing to check"]
    r = sh(tool("osv-scanner"), "scan", "source", "--no-ignore", *[x for l in locks for x in ("-L", l)], "--format", "json")
    try:
        data = json.loads(r.stdout)
    except ValueError:
        return ["! osv-scanner failed: " + r.stderr[-300:]]
    seen = {}
    for res in data.get("results") or []:
        where = pathlib.Path(res["source"]["path"])
        where = where.relative_to(repo).as_posix() if where.is_relative_to(repo) else where.name
        for p in res["packages"]:
            name, ver = p["package"]["name"], p["package"]["version"]
            top = max((float(g.get("max_severity") or 0) for g in p["groups"]), default=0)
            if top < a.min:
                continue
            bad = {i for g in p["groups"] if float(g.get("max_severity") or 0) >= a.min for i in g["ids"]}
            major = ver.split(".")[0]
            fixed = {e["fixed"] for v in p["vulnerabilities"] if v["id"] in bad for af in v["affected"] if af.get("package", {}).get("name", "").lower() == name.lower()
                     for rg in af.get("ranges", []) if rg["type"] != "GIT" for e in rg["events"] if "fixed" in e}
            num = lambda s: [int(x) for x in re.findall(r"\d+", s)]
            same = [f for f in fixed if f.split(".")[0] == major]
            need = max(same or fixed, key=num, default="no fix published")
            dev = " (development only)" if p.get("dependency_groups") == ["dev"] else ""
            if where.endswith(".txt") and not re.search(rf"(?im)^{re.escape(name)}(\[[^]]*\])?\s*==", (repo / where).read_text(encoding="utf-8")):
                dev = " (version guessed, not pinned here: compare with pip freeze on the server)"
            worst = max((v for v in p["vulnerabilities"] if v["id"] in bad and v.get("summary")), key=lambda v: max(float(g.get("max_severity") or 0) for g in p["groups"] if v["id"] in g["ids"]), default={})
            seen[(where, name, ver)] = (top, f"{'  ' if dev else '! '}{top:4} {name} {ver} -> {need}{dev}  {where}  {worst.get('id', '')} {worst.get('summary', '')[:90]}")
    return [f"  {len(locks)} lock files"] + [t for _, t in sorted(seen.values(), key=lambda x: -x[0])]


def keys():
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / "r.json"
        sh(tool("gitleaks"), "git", repo, "--redact=100", "--no-banner", "-l", "error", "-f", "json", "-r", f)
        if not f.exists():
            return ["! gitleaks failed"]
        hits = json.loads(f.read_text(encoding="utf-8"))
    rows = {}
    for h in hits:
        rows[(h["File"], h["RuleID"])] = rows.get((h["File"], h["RuleID"]), 0) + 1
    quiet = re.compile(r"(^|/)(tests?|__tests__|specs?|fixtures?|examples?|e2e)/|(^|/)test_[^/]*$|[._-](test|spec|example|sample)s?\.[^/]*$|\.example$", re.I)
    out = [f"{'  ' if quiet.search(f) else '! '}{n} x {rule}  {f}" for (f, rule), n in sorted(rows.items())]
    loud = [x for x in out if x[0] == "!"]
    env = [f"! tracked by git: {f}" for f in tracked if re.search(r"(^|/)\.env(\.(?!example|sample|template)[^/]*)?$|\.(pem|p12|pfx|jks|keystore)$", f)]
    words = [f"! password written in a document: {f}:{i}" for f in tracked if f.endswith((".md", ".txt")) and not quiet.search(f) and (repo / f).is_file()
             for i, line in enumerate((repo / f).read_text(encoding="utf-8", errors="replace").splitlines(), 1)
             if re.search(r"(password|passwd)[*`_ ]{0,4}[:=][*`_ ]{0,4}[^\s<`*]*(?=[^\s]*\d)(?=[^\s]*[A-Za-z])[^\s<`*]{8,}", line, re.I)]
    code = [f"! password or key written in the code: {f}:{i}" for f in tracked if f.endswith((".py", ".ts", ".tsx", ".js", ".mjs", ".sh", ".yml", ".yaml", ".toml")) and not quiet.search(f) and (repo / f).is_file()
            for i, line in enumerate((repo / f).read_text(encoding="utf-8", errors="replace").splitlines(), 1)
            if len(line) < 400 and re.search(r"""\b\w*(password|passwd|secret_key|api_key|_token|secret)["']?\s*(:\s*str\s*=|=|:)\s*["'](?![^"']*(change|example|your|xxx|\*\*|\.\.\.|placeholder))[A-Za-z0-9!@#%^&*_+=./-]{8,}["']""", line, re.I)
            and not re.search(r"publishable|INDEXNOW", line, re.I)]
    return env + loud + words + code + ([f"  {len(out) - len(loud)} more in tests and examples"] if len(out) > len(loud) else [])


def workflows():
    out, group = [], {}
    if (repo / ".github/workflows").is_dir():
        r = sh(tool("zizmor"), "--offline", "-q", "--format", "json", ".github/workflows")
        try:
            for x in json.loads(r.stdout):
                loc = next((l for l in x["locations"] if l["symbolic"]["kind"] == "Primary"), x["locations"][0])
                path = pathlib.PurePath(next(iter(loc["symbolic"]["key"].values()))["verbatim_path"]).name
                group.setdefault((x["ident"], x["determinations"]["severity"], x["desc"]), []).append(f"{path}:{loc['concrete']['location']['start_point']['row'] + 1}")
        except (ValueError, KeyError) as e:
            out.append(f"! zizmor output not read: {e!r} {r.stderr[-200:]}")
        # Unpinned official actions and kept checkout credentials are habits, not holes: shown, not raised.
        out += [f"{'! ' if sev == 'High' and i not in ('unpinned-uses',) else '  '}{i} ({sev}, {len(w)}): {desc}  {', '.join(w[:4])}" for (i, sev, desc), w in group.items()]
        r = sh(tool("actionlint"), "-oneline", "-shellcheck=", "-pyflakes="); out += ["! " + l for l in r.stdout.splitlines()] + ([f"! NOT CHECKED: actionlint failed: {r.stderr[-200:]}"] if r.returncode not in (0, 1) else [])
    return sorted(set(out))


def shells():
    files = real(".sh")
    if not files:
        return []
    r = sh(tool("shellcheck"), "-f", "gcc", "-S", "warning", "-e", "SC1017", *files)
    if r.returncode not in (0, 1): return [f"! NOT CHECKED: shellcheck failed: {r.stderr[-200:]}"]
    return [("! " if ": error:" in l else "  ") + l.replace(str(repo), "").lstrip("\\/") for l in r.stdout.splitlines()]


def bundle():
    return [f"! key pattern in the public bundle: {f}" for d in a.bundle for f in d.rglob("*") if f.is_file() and KEYS.search(f.read_bytes())]


inner = sorted({g.parent.relative_to(repo).as_posix() for d in ("*/", "*/*/", "*/*/*/") for g in repo.glob(d + ".git") if "node_modules" not in g.parts})
if inner:
    print("! repositories inside this one, scan each by itself: " + ", ".join(inner))
jobs = {"Packages with published vulnerabilities": packages, "Keys and passwords in git": keys, "GitHub workflows": workflows, "Shell scripts": shells, "Browser bundle": bundle}
with ThreadPoolExecutor() as ex:
    done = {k: ex.submit(f) for k, f in jobs.items()}
bad = len(inner)
for k, f in done.items():
    try:
        rows = f.result()
    except FileNotFoundError as e:
        rows = [f"! NOT CHECKED: a program is not installed ({e.filename or e}), see SKILL.md, section 6"]
    bad += sum(r.startswith("!") for r in rows)
    print(f"== {k}\n" + ("\n".join(rows) or "  nothing"))
sys.exit(bool(bad))
