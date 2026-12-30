#!/usr/bin/env python3
"""GODMODE 2.0 installer for Windows, macOS and Linux. Python 3.10+, nothing else, no network.

  python install.py --dry-run          name every file and change, change nothing
  python install.py                    rules, skills, agent, templates, guards
  python install.py --check            what works on this computer and what can still be connected
  python install.py --only skills      a part: rules, skills, agents, templates, guards (several with commas)
  python install.py --skills motion,ui-details     only these skills
  python install.py --replace          your own files with the same names go to the backup and ours take their place
  python install.py --uninstall        take out what was installed and put back what was replaced; files you changed afterwards stay

Your CLAUDE.md gets one line, your settings.json gets the guards; both are copied to the backup first.
A file of yours with the same name is left alone and named, unless you say --replace."""
import argparse, hashlib, json, os, pathlib, re, shutil, subprocess, sys, tempfile, time

HERE = pathlib.Path(__file__).resolve().parent
HOME = pathlib.Path(os.environ.get("CLAUDE_CONFIG_DIR") or pathlib.Path.home() / ".claude").expanduser().resolve()
BASE = HOME / "godmode"
RECORD, STAMP = BASE / "installed.json", time.strftime("%Y-%m-%d_%H%M%S")
BACKUP = next(p for n in range(1000) if not (p := BASE / "backup" / (STAMP + (f"_{n}" if n else ""))).exists())
LINE = "@godmode/GODMODE.md"
NOTICE = "godmode/THIRD_PARTY_NOTICES.md"
PARTS = {"rules": ("rules", "godmode"), "templates": ("templates", "godmode/templates"), "agents": ("agents", "agents"), "guards": ("hooks", "godmode/hooks"), "skills": ("skills", "skills")}
GUARDS = [("PreToolUse", "Bash|PowerShell", "block_dangerous.py"), ("UserPromptSubmit", None, "secret_prompt_guard.py"), ("PreSkillShellCommand", "Bash|PowerShell", "skill-shell-guard.py")]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
unit = lambda t: "/".join(t.split("/")[:2]) if t.startswith("skills/") else t      # a skill is taken whole or not at all


def link(p):
    """the real place when a path leaves its folder through a link, else nothing"""
    r = p.resolve(); return "" if os.path.normcase(r) == os.path.normcase(p) else str(r)


def write(p, data):
    """whole or not at all: an interrupted write must not leave half a file"""
    p.parent.mkdir(parents=True, exist_ok=True); fd, tmp = tempfile.mkstemp(dir=p.parent, prefix=".godmode-")
    try:
        with os.fdopen(fd, "wb") as f: f.write(data)
        if p.exists(): shutil.copymode(p, tmp)
        else: os.chmod(tmp, 0o644)
        os.replace(tmp, p)
    except BaseException: pathlib.Path(tmp).unlink(missing_ok=True); raise


def save(p):
    """a copy of a file of the user before it is touched; returns where it lies"""
    if not p.exists(): return ""
    to = BACKUP / p.relative_to(HOME); to.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, to); return to.relative_to(BASE).as_posix()


def files(parts, only):
    """(source, target relative to the Claude folder)"""
    yield HERE / "THIRD_PARTY_NOTICES.md", NOTICE      # the licences of others go with their files
    for part, (folder, to) in PARTS.items():
        if part in parts:
            for f in sorted((HERE / folder).rglob("*")):
                rel = f.relative_to(HERE / folder)
                if f.is_file() and "__pycache__" not in f.parts and f.suffix not in (".pyc", ".log") and not (part == "skills" and only and rel.parts[0] not in only): yield f, f"{to}/{rel.as_posix()}"


def read_record():
    """what we installed: files, hook commands, the line. Checked as a whole before anything is touched"""
    for p in (BASE, BASE / "backup", BASE / "hooks", RECORD):
        if link(p): sys.exit(f"{p} is a link to {link(p)}. The copies of your files must not land elsewhere: nothing was changed")
    if not RECORD.exists(): return {"files": {}, "hooks": [], "line": False}
    try:
        r = json.loads(RECORD.read_text(encoding="utf-8"))
        for t, f in r["files"].items():
            P = pathlib.PurePosixPath(t)
            if P.is_absolute() or ".." in P.parts or "\\" in t or ":" in t or P.parts[0] not in ("godmode", "skills", "agents") or len(P.parts) < 2: raise ValueError(f"a path that is not ours: {t}")
            b = f["was"]
            if not isinstance(f["sha"], str) or not isinstance(b, str) or (b and (not re.match(r"backup/[^/]+/", b) or ".." in pathlib.PurePosixPath(b).parts)): raise ValueError(f"a wrong entry for {t}")
        if not all(isinstance(h, str) for h in r["hooks"]): raise ValueError("wrong hooks")
        return {"files": r["files"], "hooks": r["hooks"], "line": bool(r["line"])}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e: sys.exit(f"{RECORD} cannot be trusted ({e}). Nothing was changed. Move this file away and install again")


def settings(add, mine):
    """(new text of settings.json or nothing to change, the commands put in). Everything that is not ours stays as it was"""
    p = HOME / "settings.json"
    try:
        s = json.loads(p.read_text(encoding="utf-8-sig")) if p.exists() else {}
        if not isinstance(s, dict) or not isinstance(s.get("hooks", {}), dict) or not all(isinstance(G, list) and all(isinstance(g, dict) and isinstance(g.get("hooks", []), list) and all(isinstance(h, dict) for h in g.get("hooks", [])) for g in G) for G in s.get("hooks", {}).values()): raise ValueError("not the form Claude Code uses")
    except (OSError, ValueError) as e: sys.exit(f"settings.json is not readable ({e}). Nothing was changed. Repair it, or leave the guards out: --only rules,skills,agents,templates")
    new = [f'"{pathlib.Path(sys.executable).as_posix()}" "{(BASE / "hooks" / name).as_posix()}"' for _, _, name in GUARDS] if add else []
    if any(re.search(r'["$`!%\r\n]', c.replace('" "', "")[1:-1]) for c in new): sys.exit("The path of Python or of the Claude folder holds a character a shell would read as a command. The guards cannot be put in safely; nothing was changed")
    before = json.dumps(s); hooks = s.get("hooks", {}); mine = {*mine, *new}
    for event in list(hooks):
        groups = []
        for g in hooks[event]:
            rest = [h for h in g.get("hooks", []) if h.get("command") not in mine]
            if len(rest) == len(g.get("hooks", [])): groups.append(g)
            elif rest: groups.append({**g, "hooks": rest})
        if groups or not hooks[event]: hooks[event] = groups
        else: del hooks[event]
    for (event, matcher, _), command in zip(GUARDS, new): hooks.setdefault(event, []).append({**({"matcher": matcher} if matcher else {}), "hooks": [{"type": "command", "command": command, "timeout": 10}]})
    if hooks: s["hooks"] = hooks
    else: s.pop("hooks", None)
    return (json.dumps(s, indent=2, ensure_ascii=False) + "\n" if json.dumps(s) != before else None), new


def claude_md(add):
    """new bytes of CLAUDE.md, None = nothing to change"""
    p = HOME / "CLAUDE.md"
    try: t = p.read_bytes().decode("utf-8") if p.exists() else ""
    except UnicodeDecodeError: sys.exit("CLAUDE.md is not in UTF-8. Nothing was changed. Save it as UTF-8 and start again")
    nl = "\r\n" if "\r\n" in t else "\n"; L = t.splitlines(keepends=True); has = LINE in [x.strip() for x in L]
    if add == has: return None
    if add: return (t + (nl if t and not t.endswith("\n") else "") + (nl if t else "") + LINE + nl).encode("utf-8")
    i = [x.strip() for x in L].index(LINE); del L[i]
    if i and i == len(L) and not L[i - 1].strip(): del L[i - 1]
    return "".join(L).encode("utf-8")


def change(name, data, what, dry):
    """settings.json or CLAUDE.md; a link is followed to the real file and that is said"""
    p = HOME / name; far = link(p) if p.exists() else ""; print(f"  {name}: {what}" + (f" (it is a link, the file is {far})" if far else ""))
    if dry: return
    save(p); real = p.resolve()
    if data.strip() or real.exists() and far: write(real, data)
    else: real.unlink(missing_ok=True)


def install(a):
    parts = set(a.only.split(",")) if a.only else {"skills"} if a.skills else set(PARTS); only = set(a.skills.split(",")) if a.skills else set()
    if parts - set(PARTS): sys.exit(f"unknown part: {', '.join(sorted(parts - set(PARTS)))}. Known: {', '.join(PARTS)}")
    have = {d.name for d in (HERE / "skills").iterdir() if d.is_dir()}
    if only - have: sys.exit(f"unknown skill: {', '.join(sorted(only - have))}. Known: {', '.join(sorted(have))}")
    rec = read_record(); old = rec["files"]; F = list(files(parts, only)); text, commands = settings(True, rec["hooks"]) if "guards" in parts else (None, []); md = claude_md(True) if "rules" in parts else None      # everything is read and checked before the first change
    far = {unit(t): link(HOME / t) for _, t in F if link(HOME / t)}
    yours = {t for s, t in F if t not in far and (HOME / t).exists() and (not (HOME / t).is_file() or sha(HOME / t) != sha(s) and old.get(t, {}).get("sha") != sha(HOME / t))}
    blocked = set(far) | {unit(t) for t in yours if not a.replace or not (HOME / t).is_file()}; done = 0
    keep = lambda: write(RECORD, json.dumps(rec, indent=1).encode("utf-8"))
    for s, t in F:
        p = HOME / t
        if unit(t) in blocked: continue
        if p.exists() and sha(p) == sha(s):
            if t not in old: print(f"  the same is already there: {t}")
            continue
        done += 1
        if a.dry_run: print(f"  {'instead of yours' if t in yours else 'new version' if p.exists() else 'new'}: {t}"); continue
        first = old.get(t, {}).get("was", ""); was = (save(p) or first) if t in yours and not first else first      # the first one is what comes back
        if t in yours and first: save(p)
        if t in yours: print(f"  yours went to the backup: {t}")
        old[t] = {"sha": sha(s), "was": was}; keep(); write(p, s.read_bytes())      # the record first: a stopped run knows what it may have written
    print(f"  files: {done} of {len(F)} {'would be ' if a.dry_run else ''}written")
    for b in sorted(blocked): print(f"  ! {b} leads through a link to {far[b]} and was left alone" if b in far else f"  ! you already have {b}, it is different and was left alone. --replace puts ours there and yours into the backup")
    ok = not any(b.startswith("godmode/hooks") for b in blocked)
    if "rules" in parts and "godmode/GODMODE.md" not in blocked:
        if md is not None: change("CLAUDE.md", md, f"one line added: {LINE}", a.dry_run); rec["line"] = True
    if commands and ok:
        if text is not None: rec["hooks"] = sorted({*rec["hooks"], *commands}); a.dry_run or keep(); change("settings.json", text.encode("utf-8"), "three guards added", a.dry_run)
        rec["hooks"] = commands
    if a.dry_run: print("nothing was changed (--dry-run)"); return
    if old or rec["hooks"] or rec["line"]: keep()
    print(f"done in {HOME}" + (f"\nyour earlier files: {BACKUP}" if BACKUP.exists() else "") + "\nStart a new Claude Code session. Look: /skills, /hooks, /memory\nWhat else can be connected: python install.py --check")


def uninstall(a):
    rec = read_record(); gone = back = 0; left = {}
    if not RECORD.exists(): sys.exit(f"nothing installed in {HOME}")
    text, _ = settings(False, rec["hooks"]) if rec["hooks"] else (None, []); md = claude_md(False) if rec["line"] else None
    if text is not None: change("settings.json", text.encode("utf-8"), "guards removed", a.dry_run)
    if md is not None: change("CLAUDE.md", md, f"one line removed: {LINE}", a.dry_run)
    for t, f in rec["files"].items():
        p = HOME / t; b = BASE / f["was"] if f["was"] else None
        if link(p): print(f"  stays, it leads through a link: {t}"); continue
        if p.exists() and (not p.is_file() or sha(p) != f["sha"]): print(f"  stays, you changed it: {t}" + (f" (your earlier one: {b})" if b else "")); continue
        if b and not b.is_file(): print(f"  ! stays, the copy of yours is gone, ours was not deleted: {t} ({b})"); left[t] = f; continue
        if b:
            back += 1; print(f"  yours is back: {t}")
            if not a.dry_run: write(p, b.read_bytes())
            continue
        if not p.exists(): continue
        gone += 1
        if a.dry_run: print(f"  goes: {t}"); continue
        p.unlink(); d = p.parent
        while HOME in d.parents and d not in (BASE, HOME / "skills", HOME / "agents") and not any(d.iterdir()): d.rmdir(); d = d.parent
    if not a.dry_run:
        (BASE / "hooks" / "secret_prompt_guard.log").unlink(missing_ok=True); write(RECORD, json.dumps({"files": left, "hooks": [], "line": False}, indent=1).encode("utf-8")) if left else RECORD.unlink()
        for d in (BASE / "hooks", BASE):
            if d.is_dir() and not any(d.iterdir()): d.rmdir()
    print(f"  files: {gone} {'would be ' if a.dry_run else ''}removed, {back} of yours put back" + (f"\nthe backup stays: {BASE / 'backup'}" if (BASE / "backup").exists() else ""))
    if left: sys.exit(1)


def check():
    """what works here. No network, no question to any model, no value of a key"""
    rec = read_record(); F = rec["files"]; bad = 0; hold = False
    try:
        H = json.loads((HOME / "settings.json").read_text(encoding="utf-8-sig"))["hooks"]      # the right program at the right event, and its Python is still there
        hold = len(rec["hooks"]) == 3 and all(any(g.get("matcher") == m and h.get("command") in rec["hooks"] and h["command"].endswith(f'/{n}"') and pathlib.Path(h["command"].split('"')[1]).is_file() for g in H.get(e, []) for h in g.get("hooks", [])) for e, m, n in GUARDS)
    except (OSError, ValueError, KeyError, TypeError, AttributeError): pass
    def row(ok, name, note="", must=False): nonlocal bad; bad += must and not ok; print(f"  {'yes' if ok else 'NO ' if must else 'no '}  {name}" + (f": {note}" if note else ""))
    print("Installed"); lost = [t for t in F if not (HOME / t).is_file()]
    row(bool(F) and not lost, "files", f"{len(F) - len(lost)} of {len(F)}" if F else "nothing installed yet", True)
    row(rec["line"] and claude_md(True) is None, "the rules are read at the start of a session", "" if rec["line"] else "the line is not in CLAUDE.md (left out or already yours)")
    row(hold, "the guards are switched on", "" if hold else "their entries in settings.json are gone or changed, or Python has moved: install again" if rec["hooks"] else "left out", bool(rec["hooks"]))
    for g in ("block_dangerous.py", "secret_prompt_guard.py") if rec["hooks"] else (): row(subprocess.run([sys.executable, "-B", str(BASE / "hooks" / g), "--selftest"], capture_output=True).returncode == 0, f"{g} passes its own test", "", True)
    row(bool(shutil.which("claude")), "Claude Code", "" if shutil.which("claude") else "the program claude is not on the PATH")
    print("Advisors. Each is connected by you, none is required")
    env = HOME.parent / ".config/godmode/keys.env" if not os.environ.get("CLAUDE_CONFIG_DIR") else pathlib.Path.home() / ".config/godmode/keys.env"; keys = env.read_text(encoding="utf-8-sig", errors="replace") if env.exists() else ""
    for exe, name, how in (("codex", "GPT", "install Codex CLI, then: codex login"), ("agy", "Gemini", "install Antigravity CLI and sign in")): row(bool(shutil.which(exe)), name, "the program is here, with your subscription" if shutil.which(exe) else how)
    for k, name, where in (("DEEPSEEK_API_KEY", "DeepSeek", "platform.deepseek.com"), ("XAI_API_KEY", "Grok", "console.x.ai")): has = bool(os.environ.get(k) or re.search(rf"^\s*(export\s+)?{k}(_FILE)?\s*=\s*\S", keys, re.M)); row(has, name, "the key is set" if has else f"paid key from {where}, as {k} in the environment or in {env}")
    print("  Do they really answer: python " + (HOME / "skills/advisors/scripts/ask.py").as_posix() + " check")
    print("Programs that single skills use")
    for exe, what in (("git", "testing, intent, security-audit"), ("node", "security-audit, the full audit"), ("gitleaks", "keys in git history"), ("osv-scanner", "packages with known holes"), ("zizmor", "GitHub workflows"), ("actionlint", "GitHub workflows"), ("shellcheck", "shell scripts"), ("docker", "release")): row(bool(shutil.which(exe)), exe, what)
    row(pathlib.Path(os.environ.get("CUA_DRIVER") or HOME / "skills/desktop-apps/scripts/bin/cua-driver.exe").is_file(), "cua-driver", "desktop-apps, only Windows")
    sys.exit(bool(bad))


if __name__ == "__main__":
    if sys.version_info < (3, 10): sys.exit("Python 3.10 or newer is needed")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for f in ("--dry-run", "--replace", "--uninstall", "--check"): ap.add_argument(f, action="store_true")
    ap.add_argument("--only", default=""); ap.add_argument("--skills", default="")
    a = ap.parse_args(); print(f"GODMODE 2.0 -> {HOME}"); check() if a.check else uninstall(a) if a.uninstall else install(a)
