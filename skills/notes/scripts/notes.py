"""notes.py: memory as plain Markdown files. No packages, no network.
  python notes.py where                      the folder of the notes for this project
  python notes.py find "<words>" [--n 8]     notes by words, best first; replaced ones last
  python notes.py before "<plan>"            only decisions and lessons
  python notes.py check                      what has to be tidied; exit 1 if anything
  python notes.py selftest
Add --dir <folder> to work with another folder. Reads only, writes nothing."""
import datetime as dt, json, math, os, pathlib, re, sys, tempfile
KEYS = re.compile(r"(sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[\w-]{30,}|xox[abprs]-[\w-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY|(?i:password|passwd|secret|token|api.?key)\s*[:=]\s*\S{8,})")
words = lambda t: re.findall(r"\w{2,}", t.lower())
same = lambda a, b: a == b or (min(len(a), len(b)) >= 4 and a[:max(4, min(len(a), len(b)) - 2)] == b[:max(4, min(len(a), len(b)) - 2)])      # other endings of one word


def folder():
    home = pathlib.Path(os.environ.get("CLAUDE_CONFIG_DIR") or pathlib.Path.home() / ".claude"); here = pathlib.Path.cwd()
    top = next((p for p in (here, *here.parents) if (p / ".git").exists()), here)
    for s in (top / ".claude" / "settings.local.json", home / "settings.json"):      # the owner may have moved it; a setting that came with a repository is not the owner
        try: own = json.loads(s.read_text(encoding="utf-8")).get("autoMemoryDirectory")
        except (OSError, ValueError, AttributeError): continue
        if own: return pathlib.Path(own).expanduser()
    for p in (here, top):
        d = home / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(p)) / "memory"
        if d.is_dir(): return d
    return home / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(top)) / "memory"      # never inside the project: notes would get into its git


def read(d):
    out = []
    for p in sorted(d.rglob("*.md")):
        if p.name == "MEMORY.md": continue
        t = p.read_text(encoding="utf-8-sig", errors="replace"); m = re.match(r"---\s*\n(.*?)\n---\s*\n?(.*)", t, re.S); head = dict(re.findall(r"^\s*(\w+):[ \t]*(.+?)\s*$", m[1], re.M)) if m else {}
        out.append({"file": p.relative_to(d).as_posix(), "name": head.get("name", p.stem), "about": head.get("description", ""), "type": head.get("type", ""), "date": head.get("date", "")[:10], "replaced": head.get("replaced", ""), "body": m[2] if m else t, "raw": t})
    return out


def find(N, q, n=8, types=None):
    N = [x for x in N if not types or x["type"] in types or (types and x["type"] == "feedback")]; Q = list(dict.fromkeys(words(q)))
    if not N or not Q: return []
    D = [words(x["name"] + " " + x["about"]) * 3 + words(x["body"]) for x in N]; mean = sum(map(len, D)) / len(D) or 1; score = [0.0] * len(N); hit = [0] * len(N)
    for w in Q:
        tf = [sum(same(w, v) for v in d) for d in D]; df = sum(t > 0 for t in tf)
        for i, t in enumerate(tf):
            if t: score[i] += math.log(1 + (len(N) - df + .5) / (df + .5)) * t * 2.2 / (t + 1.2 * (.25 + .75 * len(D[i]) / mean)); hit[i] += 1
    R = [(bool(x["replaced"]), -s * (.5 + h / len(Q)), x["file"], x) for x, s, h in zip(N, score, hit) if s > 0]
    return [r[3] for r in sorted(R, key=lambda r: r[:3])[:n]]


def check(d, N, today=None):
    today = today or dt.date.today(); bad = []; ix = d / "MEMORY.md"; t = ix.read_text(encoding="utf-8-sig", errors="replace") if ix.exists() else ""
    if not t and N: bad.append("no MEMORY.md: nothing of this is seen at the start of a session")
    linked = {x.split("#")[0] for x in re.findall(r"\]\(([^)]+\.md)[^)]*\)", t)}; names = {x["name"] for x in N} | {pathlib.Path(x["file"]).stem for x in N}
    bad += [f"not in the index: {x['file']}" for x in N if t and x["file"] not in linked] + [f"the index names a missing file: {f}" for f in sorted(linked) if "://" not in f and not (d / f).exists()]
    if len(t.splitlines()) > 200 or len(t.encode()) > 25000: bad.append(f"index too long ({len(t.splitlines())} lines, {len(t.encode()) // 1000} KB): the end may not be read at the start")
    for x in N:
        for l in set(re.findall(r"\[\[([^\]|#]+)", x["body"])) - names: bad.append(f"{x['file']}: link to nothing: {l}")
        if KEYS.search(x["raw"]): bad.append(f"{x['file']}: LOOKS LIKE A KEY OR PASSWORD, take it out and replace the key")
        if x["replaced"]:
            if x["replaced"] not in names: bad.append(f"{x['file']}: replaced by a note that does not exist: {x['replaced']}")
            continue
        try: age = (today - dt.date.fromisoformat(x["date"])).days
        except ValueError: bad.append(f"{x['file']}: no date (YYYY-MM-DD)"); continue
        if x["type"] in ("fact", "place") and age > 180: bad.append(f"{x['file']}: {x['type']} of {x['date']}, look again whether it still holds")
    S = [(x, set(words(x["name"].replace("-", " ") + " " + x["about"]))) for x in N if not x["replaced"]]
    bad += [f"almost the same: {a['file']} and {b['file']}" for i, (a, p) in enumerate(S) for b, q in S[i + 1:] if len(p) > 4 and len(p & q) / len(p | q) > .6]
    return bad


def selftest():
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t); note = lambda n, about, ty, date, body="", more="": (d / f"{n}.md").write_text(f"---\nname: {n}\ndescription: {about}\ntype: {ty}\ndate: {date}\n{more}---\n{body}\n", encoding="utf-8")
        note("payments", "Payments go through A because it refunds in parts", "decision", "2026-03-04", "See [[nowhere]]."); note("old-payments", "Payments go through B, refunds by hand", "decision", "2025-01-01", more="replaced: payments\n")
        note("limit", "The mail service takes 100 letters a day", "fact", "2025-01-01"); note("leak", "Access to the test server", "place", "2026-05-01", "password: hunter2hunter2"); note("επιλογή-βάσης", "Επιλέξαμε Postgres για τα δικαιώματα ανά γραμμή", "decision", "2026-04-01")
        (d / "MEMORY.md").write_text("- [Payments](payments.md) - A\n- [Gone](gone.md) - x\n", encoding="utf-8"); N = read(d); f = lambda q, **k: [x["name"] for x in find(N, q, **k)]
        B = "\n".join(check(d, N, dt.date(2026, 6, 1)))
        T = {"other ending of a word": f("payment refund")[:1] == ["payments"], "replaced comes last": f("payments")[-1] == "old-payments", "other alphabets": f("δικαίωμα γραμμή")[:1] == ["επιλογή-βάσης"], "nothing is nothing": f("submarine") == [],
             "before = decisions and lessons": f("mail letters", types=("decision", "lesson")) == [], "missing in the index": "not in the index: limit.md" in B, "dead line": "missing file: gone.md" in B, "dead link": "nowhere" in B, "old fact": "limit.md: fact" in B, "key": "leak.md: LOOKS LIKE" in B, "clean note is quiet": "payments.md: no date" not in B}
    for k, ok in T.items(): print("ok    " if ok else "WRONG ", k)
    return 0 if all(T.values()) else 1


if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda n, e: a.pop(a.index(n) + 1) if n in a and len(a) > a.index(n) + 1 else e
    d = pathlib.Path(opt("--dir", "") or folder()); n = int(opt("--n", "8")); a = [x for x in a if not x.startswith("--")]
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    if a[:1] == ["selftest"]: sys.exit(selftest())
    if a[:1] == ["where"]: print(d if d.is_dir() else f"{d} (does not exist yet)")
    elif a[:1] in (["find"], ["before"]) and len(a) > 1:
        R = find(read(d), " ".join(a[1:]), n, ("decision", "lesson") if a[0] == "before" else None)
        for x in R: print(f"{x['file']} [{x['type'] or 'note'}, {x['date'] or 'no date'}{', REPLACED BY ' + x['replaced'] if x['replaced'] else ''}] {x['about'] or x['body'].strip()[:160]}")
        if not R: print("nothing written down about this (that does not mean it never happened)")
    elif a[:1] == ["check"]:
        N = read(d); B = check(d, N); print("\n".join(B + [f"{len(N)} notes, {len(B)} to look at"])); sys.exit(bool(B))
    else: print(__doc__)
