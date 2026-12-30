"""PreToolUse hook for Bash and PowerShell: stops a short list of commands that destroy work.

  block = the command never runs, the reason goes back to the model (exit 2)
  ask   = the person is asked first
  python block_dangerous.py --selftest

It reads the text of a command, so it is a seat belt against a slip, not a wall against somebody who wants to get round it.
The wall is the permission rules of Claude Code and a sandbox. Broken input lets the command through: a broken guard must not stop all work."""
import json
import re
import sys

MAIN = r"(?:main|master|production|release)"
GONE = "recursive forced deletion. Name single files, or move the folder to a backup or the recycle bin."
GIT = r"\bgit(?:\s+-[cC]\s+\S+|\s+--?[a-zA-Z][\w-]*(?:=\S+)?)*\s+"          # git -C folder push is a push too
WORDS = re.compile(r"""(\s(?:-m|--message|-am)[\s=]|\b(?:grep|rg)\s(?:-\w+\s)*)\s*(?:"[^"`$]*"|'[^']*')""")          # the text of a commit message or of a search is not a command
RULES = [
    ("block", r"\brm\s+(?=(?:[^\s;|&]+\s+)*?(?:-[a-zA-Z]*[rR]|--recursive))(?=(?:[^\s;|&]+\s+)*?(?:-[a-zA-Z]*f|--force))", GONE),
    ("block", r"(?i)\b(?:remove-item|ri|rd|rmdir|del|erase|rm)\b(?=[^\n;|]*\s-r)(?=[^\n;|]*\s-fo)", GONE),
    ("block", r"(?i)\b(?:rd|rmdir|del|erase)\b(?=[^\n;|&]*\s/s\b)", GONE),
    ("ask", r"\bfind\s[^\n;|&]*\s(?:-delete\b|-exec(?:dir)?\s+rm\b)", "find deletes everything it matches. Run it without the deletion first and look at the list."),
    ("block", GIT + r"push\b(?=[^\n;|&]*(?:\s-[a-zA-Z]*f\b|\s--force(?!-with-lease)|\s\+\S))(?=[^\n;|&]*[\s:+/]" + MAIN + r"(?:\s|$))", "forced push to a main branch rewrites the history of everybody."),
    ("ask", GIT + r"push\b[^\n;|&]*(?:\s-[a-zA-Z]*f\b|\s--force|\s\+\S)", "Forced push: commits on the server can be lost."),
    ("block", GIT + r"reset\s+(?:[^\s;|&]+\s+)*?--hard\b", "git reset --hard throws away work that was not committed. Look at git status, then stash or commit."),
    ("ask", GIT + r"clean\b[^\n;|&]*\s-[a-zA-Z]*f", "git clean deletes files git does not know: they cannot be brought back."),
    ("block", r"(?:^|[\s;|&(])sudo\s", "sudo. System changes are made by the person."),
    ("block", r"\bmkfs(?:\.\w+)?\s|\bdd\s+[^\n]*\bof=/dev/|(?i:\bformat-volume\b|\bclear-disk\b)", "this erases a disk."),
    ("ask", r"(?i)\b(?:drop\s+(?:table|database|schema)|truncate\s+table)\b", "This deletes data from a database. Is there a backup that was really restored once?"),
    ("ask", r"\bdocker[\s-]+compose\b[^\n;|&]*\bdown\b[^\n;|&]*(?:\s-v\b|\s--volumes)", "This deletes the volumes, the database among them."),
]


def judge(command):
    command = WORDS.sub(r"\1 TEXT", command)
    hits = [(what, why) for what, pattern, why in RULES if re.search(pattern, command)]
    return next((h for h in hits if h[0] == "block"), hits[0] if hits else (None, ""))          # the stricter one wins


def main():
    try:
        command = json.load(sys.stdin).get("tool_input", {}).get("command", "")
    except (ValueError, AttributeError):
        return 0
    what, why = judge(command if isinstance(command, str) else "")
    if what == "block":
        print("BLOCKED: " + why, file=sys.stderr)
        return 2
    if what == "ask":
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask", "permissionDecisionReason": why}}))
    return 0


CASES = {
    "block": ["rm -rf build", "rm -fr build", "rm -r -f build", "rm --recursive --force x", "cd a && rm -Rf b", "Remove-Item -Recurse -Force C:\\x", "Remove-Item C:\\x -Recurse -Force",
              "git push -f origin main", "git push origin master --force", "git push --force origin HEAD:main", "git reset --hard HEAD~1", "sudo apt install x", "mkfs.ext4 /dev/sda1", "dd if=a.iso of=/dev/sdb",
              "rm -Recurse -Force C:\\x", "git push origin +main", "git -C sub push -f origin main", "git -c a.b=c reset --hard", "git clean -fd; git reset --hard", "bash -c 'rm -rf x'", "rd /s /q build", "del /q /s *.log"],
    "ask": ["git push --force-with-lease origin main", "git push -f origin my-feature", "git clean -fd", "psql -c 'DROP TABLE users'", "docker compose down -v", "docker-compose down --volumes", "git push origin +feature", "find build -delete", "find . -name x -exec rm {} +"],
    None: ["rm file.txt", "rm -f one.log", "rm -r folder", "rm a.txt; ls -rf", "git push origin main", "git reset --soft HEAD~1", "docker compose down", "git log --format=%h",
           "echo performance", "npm run format", "git push origin fix-form", "Remove-Item a.txt", "git commit -m 'form' && git push origin main", "git commit -m 'why rm -rf is blocked'", "grep -rn 'git reset --hard' docs", "find . -name x", "del one.txt"],
}

if __name__ == "__main__":
    if "--selftest" in sys.argv:
        bad = [(c, judge(c)[0], want) for want, cs in CASES.items() for c in cs if judge(c)[0] != want]
        print("\n".join(map(str, bad)) or f"selftest: {sum(map(len, CASES.values()))} commands, all as expected")
        sys.exit(bool(bad))
    sys.exit(main())
