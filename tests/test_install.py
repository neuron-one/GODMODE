"""The installer on throwaway folders: empty, with files of the user, twice, away again. python tests/test_install.py"""
import json, os, pathlib, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parent.parent

def run(home, *a):
    r = subprocess.run([sys.executable, str(R / "install.py"), *a], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "CLAUDE_CONFIG_DIR": str(home), "PYTHONUTF8": "1"})
    assert "Traceback" not in r.stderr, r.stderr
    return r.stdout + r.stderr
def tree(h): return {p.relative_to(h).as_posix(): p.read_bytes() for p in h.rglob("*") if p.is_file()}

with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    # empty folder: dry run changes nothing; everything arrives; twice is the same; nothing is left behind
    h = d / "with space"; run(h, "--dry-run"); assert not h.exists()
    run(h); a = tree(h); assert len([x for x in a if x.endswith("SKILL.md") and x.count("/") == 2]) == len(list((R / "skills").iterdir())) and "godmode/GODMODE.md" in a and (h / "CLAUDE.md").read_text() == "@godmode/GODMODE.md\n"
    s = json.loads((h / "settings.json").read_text()); assert set(s["hooks"]) == {"PreToolUse", "UserPromptSubmit", "PreSkillShellCommand"}
    run(h); assert tree(h) == a
    # the guards work through the very command that stands in settings.json
    cmd = s["hooks"]["PreToolUse"][0]["hooks"][0]["command"]; ask = lambda c: subprocess.run(cmd, shell=True, input=json.dumps({"tool_input": {"command": c}}), capture_output=True, text=True).returncode
    assert ask("git reset --hard") == 2 and ask("git status") == 0
    run(h, "--uninstall"); assert not [x for x in tree(h) if x not in ("settings.json",) and not x.startswith("godmode/backup")], list(tree(h)); assert json.loads((h / "settings.json").read_text()) == {}
    # a folder in use: nothing of the user is lost
    h = d / "used"; (h / "skills/motion").mkdir(parents=True); (h / "skills/motion/SKILL.md").write_text("mine"); (h / "CLAUDE.md").write_bytes(b"# my rules\r\nno newline at the end"); mine = {"model": "opus", "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo é"}]}], "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "mine"}]}]}}
    (h / "settings.json").write_text(json.dumps(mine), encoding="utf-8"); before = tree(h)
    out = run(h); assert "you already have skills/motion" in out and (h / "skills/motion/SKILL.md").read_text() == "mine" and not (h / "skills/motion/references").exists()
    s = json.loads((h / "settings.json").read_text(encoding="utf-8")); assert s["model"] == "opus" and s["hooks"]["Stop"] == mine["hooks"]["Stop"] and s["hooks"]["PreToolUse"][0] == mine["hooks"]["PreToolUse"][0]
    out = run(h, "--replace"); assert (h / "skills/motion/SKILL.md").read_text(encoding="utf-8") != "mine" and any(p.read_text() == "mine" for p in (h / "godmode/backup").rglob("motion/SKILL.md"))
    (h / "skills/testing/SKILL.md").write_text("changed by me"); out = run(h, "--uninstall"); after = tree(h)
    assert after["CLAUDE.md"].rstrip() == before["CLAUDE.md"] and json.loads(after["settings.json"]) == mine and after["skills/testing/SKILL.md"] == b"changed by me" and "you changed it" in out
    # broken settings are not touched; parts; unknown names
    h = d / "broken"; h.mkdir(); (h / "settings.json").write_text("{oops"); assert "not readable" in run(h) and (h / "settings.json").read_text() == "{oops"
    h = d / "part"; run(h, "--skills", "motion"); assert {x.split("/")[1] for x in tree(h) if x.startswith("skills/")} == {"motion"} and not (h / "CLAUDE.md").exists() and not (h / "settings.json").exists()
    assert "unknown skill" in run(h, "--skills", "nothing") and "unknown part" in run(h, "--only", "nothing")
print("installer holds")
