"""The installer on throwaway folders: empty, with files of the user, twice, away again, with traps. python tests/test_install.py"""
import json, os, pathlib, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parent.parent

def run(home, *a, ok=True):
    r = subprocess.run([sys.executable, str(R / "install.py"), *a], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "CLAUDE_CONFIG_DIR": str(home), "PYTHONUTF8": "1"})
    assert "Traceback" not in r.stderr, r.stderr
    assert (r.returncode == 0) == ok, (a, r.returncode, r.stdout + r.stderr)
    return r.stdout + r.stderr
def tree(h): return {p.relative_to(h).as_posix(): p.read_bytes() for p in h.rglob("*") if p.is_file()}
def join(link, to): subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(to)], capture_output=True, check=True) if os.name == "nt" else link.symlink_to(to, target_is_directory=True)

with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d).resolve()
    # empty folder: dry run changes nothing and names the files; everything arrives; twice is the same; nothing is left behind
    h = d / "with space"; assert "new: skills/motion/SKILL.md" in run(h, "--dry-run") and not h.exists()
    run(h); a = tree(h); assert len([x for x in a if x.endswith("SKILL.md") and x.count("/") == 2]) == len(list((R / "skills").iterdir())) and "godmode/GODMODE.md" in a and (h / "CLAUDE.md").read_text() == "@godmode/GODMODE.md\n"
    s = json.loads((h / "settings.json").read_text()); assert set(s["hooks"]) == {"PreToolUse", "UserPromptSubmit", "PreSkillShellCommand"}
    run(h); assert tree(h) == a
    out = run(h, "--check"); assert "yes  the guards are switched on" in out and "yes  block_dangerous.py passes" in out
    # the guards work through the very command that stands in settings.json
    cmd = s["hooks"]["PreToolUse"][0]["hooks"][0]["command"]; ask = lambda c: subprocess.run(cmd, shell=True, input=json.dumps({"tool_input": {"command": c}}), capture_output=True, text=True).returncode
    assert ask("git reset --hard") == 2 and ask("git status") == 0
    run(h, "--uninstall"); assert set(x for x in tree(h) if not x.startswith("godmode/backup")) == {"settings.json"}, list(tree(h)); assert json.loads((h / "settings.json").read_text()) == {}
    # a folder in use: nothing of the user is lost, and what was replaced comes back
    h = d / "used"; (h / "skills/motion").mkdir(parents=True); (h / "skills/motion/SKILL.md").write_text("mine"); (h / "CLAUDE.md").write_bytes(b"# my rules\r\nno newline at the end")
    mine = {"model": "opus", "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo é"}]}], "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "python /my/godmode/hooks/own.py"}]}]}}
    (h / "settings.json").write_text(json.dumps(mine), encoding="utf-8"); before = tree(h)
    out = run(h); assert "you already have skills/motion" in out and (h / "skills/motion/SKILL.md").read_text() == "mine" and not (h / "skills/motion/references").exists()
    s = json.loads((h / "settings.json").read_text(encoding="utf-8")); assert s["model"] == "opus" and s["hooks"]["Stop"] == mine["hooks"]["Stop"] and s["hooks"]["PreToolUse"][0] == mine["hooks"]["PreToolUse"][0]
    run(h, "--replace"); assert (h / "skills/motion/SKILL.md").read_text(encoding="utf-8") != "mine" and any(p.read_text(encoding="utf-8") == "mine" for p in (h / "godmode/backup").rglob("motion/SKILL.md")); run(h, "--replace")
    (h / "skills/motion/SKILL.md").write_text("in between"); run(h, "--replace"); (h / "skills/testing/SKILL.md").write_text("changed by me"); out = run(h, "--uninstall"); after = tree(h)
    assert after["CLAUDE.md"].rstrip() == before["CLAUDE.md"] and json.loads(after["settings.json"]) == mine and after["skills/testing/SKILL.md"] == b"changed by me" and "you changed it" in out and after["skills/motion/SKILL.md"] == b"mine"
    # only a skill: its uninstall leaves a line and hooks of the user alone
    h = d / "part"; h.mkdir(); (h / "CLAUDE.md").write_text("@godmode/GODMODE.md\n"); (h / "settings.json").write_text(json.dumps(mine), encoding="utf-8"); before = tree(h)
    run(h, "--skills", "motion"); assert {x.split("/")[1] for x in tree(h) if x.startswith("skills/")} == {"motion"}; run(h, "--uninstall"); assert tree(h) == before
    # settings that cannot be read: nothing is changed and it does not call itself a success
    for n, bad in enumerate(("{oops", '{"hooks": {"PreToolUse": ["x"]}}', "[]")):
        h = d / f"broken{n}"; h.mkdir(); (h / "settings.json").write_text(bad); assert "not readable" in run(h, ok=False) and tree(h) == {"settings.json": bad.encode()}
    # a record that points outside deletes nothing
    h = d / "trap"; run(h, "--skills", "motion"); (d / "precious.txt").write_text("x"); rec = h / "godmode/installed.json"; r = json.loads(rec.read_text()); f = next(iter(r["files"].values()))
    for t in ("../precious.txt", str(d / "precious.txt"), "skills/../../precious.txt"):
        rec.write_text(json.dumps({**r, "files": {t: f}})); assert "cannot be trusted" in run(h, "--uninstall", ok=False)
    rec.write_text("{half"); assert "cannot be trusted" in run(h, ok=False) and (d / "precious.txt").exists()
    # the copy of the user's file is gone: ours is not deleted, and it is said
    h = d / "nocopy"; (h / "skills/motion").mkdir(parents=True); (h / "skills/motion/SKILL.md").write_text("mine"); run(h, "--replace", "--skills", "motion"); next((h / "godmode/backup").rglob("motion/SKILL.md")).unlink()
    assert "the copy of yours is gone" in run(h, "--uninstall", ok=False) and (h / "skills/motion/SKILL.md").exists() and list(json.loads((h / "godmode/installed.json").read_text())["files"]) == ["skills/motion/SKILL.md"]
    # guards taken out of settings.json are noticed; a backup folder that is a link is refused
    h = d / "gone"; run(h); (h / "settings.json").unlink(); assert "NO   the guards are switched on" in run(h, "--check", ok=False)
    h = d / "far"; (h / "godmode").mkdir(parents=True); (d / "away").mkdir(); join(h / "godmode/backup", d / "away"); assert "is a link" in run(h, ok=False) and not tree(d / "away"); os.rmdir(h / "godmode/backup") if os.name == "nt" else (h / "godmode/backup").unlink()
    # a skill folder that is a link is not written through, even with --replace
    h = d / "linked"; (h / "skills").mkdir(parents=True); (d / "elsewhere").mkdir(); (d / "elsewhere/SKILL.md").write_text("far"); join(h / "skills/motion", d / "elsewhere")
    assert "through a link" in run(h, "--replace") and tree(d / "elsewhere") == {"SKILL.md": b"far"}; run(h, "--uninstall"); assert tree(d / "elsewhere") == {"SKILL.md": b"far"}
    os.rmdir(h / "skills/motion") if os.name == "nt" else (h / "skills/motion").unlink()
    h = d / "names"; assert "unknown skill" in run(h, "--skills", "nothing", ok=False) and "unknown part" in run(h, "--only", "nothing", ok=False)
print("installer holds")
