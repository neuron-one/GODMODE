#!/usr/bin/env python3
"""GODMODE 2.0 installer for Windows, macOS and Linux. Python 3.10+, nothing else, no network.

  python install.py --dry-run          show what would be done, change nothing
  python install.py                    rules, skills, agent, templates, guards
  python install.py --only skills      a part: rules, skills, agents, templates, guards (several with commas)
  python install.py --skills motion,ui-details     only these skills
  python install.py --replace          your own files with the same names go to the backup and ours take their place
  python install.py --uninstall        take out what was installed; files you changed afterwards stay

Your CLAUDE.md gets one line, your settings.json gets the guards; both are copied to the backup first.
A file of yours with the same name is never overwritten silently: it is named and left alone."""
import argparse, hashlib, json, os, pathlib, shutil, sys, time

HERE = pathlib.Path(__file__).resolve().parent
HOME = pathlib.Path(os.environ.get("CLAUDE_CONFIG_DIR") or pathlib.Path.home() / ".claude")
BASE = HOME / "godmode"
RECORD, BACKUP = BASE / "installed.json", BASE / "backup" / time.strftime("%Y-%m-%d_%H%M%S")
LINE = "@godmode/GODMODE.md"
PARTS = ("rules", "skills", "agents", "templates", "guards")
GUARDS = [("PreToolUse", "Bash|PowerShell", "block_dangerous.py"), ("UserPromptSubmit", None, "secret_prompt_guard.py"), ("PreSkillShellCommand", "Bash|PowerShell", "skill-shell-guard.py")]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def files(parts, only):
    """(source, target relative to the Claude folder)"""
    for part, folder, to in (("rules", "rules", "godmode"), ("templates", "templates", "godmode/templates"), ("agents", "agents", "agents"), ("guards", "hooks", "godmode/hooks"), ("skills", "skills", "skills")):
        if part in parts:
            for f in sorted((HERE / folder).rglob("*")):
                rel = f.relative_to(HERE / folder)
                if f.is_file() and "__pycache__" not in f.parts and f.suffix not in (".pyc", ".log") and not (part == "skills" and only and rel.parts[0] not in only):
                    yield f, f"{to}/{rel.as_posix()}"


def save(path, dry):
    """a copy of a file of the user before it is touched"""
    if path.exists() and not dry:
        to = BACKUP / path.relative_to(HOME); to.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(path, to)


def settings(add, dry):
    """put the guards into settings.json or take them out; everything else in the file stays as it was"""
    p = HOME / "settings.json"
    try:
        s = json.loads(p.read_text(encoding="utf-8-sig")) if p.exists() else {}
        if not isinstance(s, dict) or not isinstance(s.get("hooks", {}), dict): raise ValueError("not an object")
    except ValueError as e:
        print(f"  ! settings.json is not readable ({e}): guards were not {'added' if add else 'removed'}, the file was not touched"); return False
    before = json.dumps(s); hooks = s.get("hooks", {})
    for event in list(hooks):
        groups = []
        for g in hooks[event]:
            rest = [h for h in g.get("hooks", []) if "/godmode/hooks/" not in str(h.get("command", "")).replace("\\", "/")]
            if rest: groups.append({**g, "hooks": rest})
            elif not g.get("hooks"): groups.append(g)
        if groups: hooks[event] = groups
        else: del hooks[event]
    if add:
        for event, matcher, name in GUARDS:
            command = f'"{pathlib.Path(sys.executable).as_posix()}" "{(BASE / "hooks" / name).as_posix()}"'
            hooks.setdefault(event, []).append({**({"matcher": matcher} if matcher else {}), "hooks": [{"type": "command", "command": command, "timeout": 10}]})
    if hooks: s["hooks"] = hooks
    else: s.pop("hooks", None)
    if json.dumps(s) != before:
        print(f"  settings.json: guards {'added' if add else 'removed'}")
        if not dry: save(p, dry); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(s, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return True


def claude_md(add, dry):
    p = HOME / "CLAUDE.md"; t = p.read_bytes().decode("utf-8") if p.exists() else ""; nl = "\r\n" if "\r\n" in t else "\n"; has = LINE in t.splitlines()
    if add == has: return
    print(f"  CLAUDE.md: one line {'added' if add else 'removed'}: {LINE}")
    if dry: return
    save(p, dry); p.parent.mkdir(parents=True, exist_ok=True)
    if add: t = t + (nl if t and not t.endswith("\n") else "") + (nl if t else "") + LINE + nl
    else:
        L = t.splitlines(keepends=True); i = [x.strip() for x in L].index(LINE); del L[i]
        if i and i == len(L) and not L[i - 1].strip(): del L[i - 1]
        t = "".join(L)
    if t or add: p.write_bytes(t.encode("utf-8"))
    else: p.unlink()


def read_record():
    try: return json.loads(RECORD.read_text(encoding="utf-8"))
    except (OSError, ValueError): return {}


def install(a):
    parts = set(a.only.split(",")) if a.only else set(PARTS); only = set(a.skills.split(",")) if a.skills else set()
    if a.skills and not a.only: parts = {"skills"}
    if parts - set(PARTS): sys.exit(f"unknown part: {', '.join(parts - set(PARTS))}. Known: {', '.join(PARTS)}")
    have = {d.name for d in (HERE / "skills").iterdir() if d.is_dir()}
    if only - have: sys.exit(f"unknown skill: {', '.join(sorted(only - have))}. Known: {', '.join(sorted(have))}")
    old = read_record(); new = dict(old); done = 0; F = list(files(parts, only))
    # a skill is taken whole or not at all: half of ours and half of yours would be worse than either
    yours = {t for s, t in F if (HOME / t).exists() and sha(HOME / t) != sha(s) and old.get(t) != sha(HOME / t)}
    blocked = set() if a.replace else {"/".join(t.split("/")[:2]) if t.startswith("skills/") else t for t in yours}
    for s, t in F:
        p = HOME / t; unit = "/".join(t.split("/")[:2]) if t.startswith("skills/") else t
        if unit in blocked: continue
        if p.exists() and sha(p) == sha(s): new[t] = old.get(t, "same"); continue
        if t in yours: print(f"  yours goes to the backup: {t}")
        done += 1
        if not a.dry_run: save(p, a.dry_run); p.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(s, p); new[t] = sha(p)
    if not a.dry_run: BASE.mkdir(parents=True, exist_ok=True); RECORD.write_text(json.dumps(new, indent=1), encoding="utf-8")
    print(f"  files: {done} of {len(F)} {'would be ' if a.dry_run else ''}written, the rest is already there" if done < len(F) and not blocked else f"  files: {done} {'would be ' if a.dry_run else ''}written")
    for b in sorted(blocked): print(f"  ! you already have {b}, it is different and was left alone. --replace puts ours there and yours into the backup")
    if "rules" in parts and "godmode/GODMODE.md" not in blocked: claude_md(True, a.dry_run)
    if "guards" in parts and not any(b.startswith("godmode/hooks") for b in blocked): settings(True, a.dry_run)
    print("nothing was changed (--dry-run)" if a.dry_run else f"done in {HOME}" + (f"\nyour earlier files: {BACKUP}" if BACKUP.exists() else "") + "\nStart a new Claude Code session. Look: /skills, /hooks, /memory")


def uninstall(a):
    old = read_record(); gone = 0
    if not old: sys.exit(f"nothing installed in {HOME}")
    settings(False, a.dry_run); claude_md(False, a.dry_run); left = {}
    for t, h in old.items():
        p = HOME / t
        if not p.exists(): continue
        if h == "same": print(f"  stays, it was there before: {t}"); continue
        if sha(p) != h: print(f"  stays, you changed it: {t}"); left[t] = h; continue
        gone += 1
        if not a.dry_run:
            p.unlink(); d = p.parent
            while d != HOME and d != BASE and d.name not in ("skills", "agents") and not any(d.iterdir()): d.rmdir(); d = d.parent
    if not a.dry_run: RECORD.unlink()
    print(f"  files: {gone} {'would be ' if a.dry_run else ''}removed" + (f"\nyour earlier files stay in {BASE / 'backup'}" if (BASE / "backup").exists() else ""))


if __name__ == "__main__":
    if sys.version_info < (3, 10): sys.exit("Python 3.10 or newer is needed")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for f in ("--dry-run", "--replace", "--uninstall"): ap.add_argument(f, action="store_true")
    ap.add_argument("--only", default=""); ap.add_argument("--skills", default="")
    a = ap.parse_args(); print(f"GODMODE 2.0 -> {HOME}"); (uninstall if a.uninstall else install)(a)
