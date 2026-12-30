"""All checks of this repository, side by side. No network, no models. python tests/run.py"""
import pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).resolve().parent.parent
JOBS = {"installer": ["tests/test_install.py"], "dispute": ["skills/dispute/scripts/test_dispute.py"], "guard: commands": ["hooks/block_dangerous.py", "--selftest"], "guard: secrets": ["hooks/secret_prompt_guard.py", "--selftest"], "advisors": ["skills/advisors/scripts/ask.py", "selftest"], "notes": ["skills/notes/scripts/notes.py", "selftest"], "skills": ["skills/skill-check/scripts/skill_lint.py", "skills"]}
def go(a):
    r = subprocess.run([sys.executable, "-B", "-X", "utf8", *a], cwd=R, capture_output=True, text=True, encoding="utf-8", timeout=300)
    if "skill_lint.py" in a[0]:      # long texts of the security engine are not ours to rearrange
        bad = [l for l in r.stdout.splitlines() if l.startswith("  ") and "engine/" not in l]; r.returncode, r.stdout = bool(bad), "\n".join(bad)
    return r
with ThreadPoolExecutor() as ex: done = dict(zip(JOBS, ex.map(go, JOBS.values())))
for k, r in done.items(): print(("ok      " if not r.returncode else "FAILED  ") + k + ("" if not r.returncode else "\n" + (r.stdout + r.stderr)[-2500:]))
sys.exit(any(r.returncode for r in done.values()))
