"""Self-test of proof_verdict.py on throwaway git repos. Needs pytest in the running interpreter.

    python selftest_proof.py      # prints one line per case, exit 1 on any mismatch
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
PRICE = "def vat(x):\n    return round(x * 1.2, 2)\n\n\ndef unused(x):\n    return x\n"
TESTS = ("import pytest\nfrom src.price import vat\n\n\ndef test_vat():\n    assert vat(10) == 12.0\n\n\n"
         "@pytest.mark.skip\ndef test_skipped():\n    assert True\n")
INTENT = "# Intent: t\n\n## Constraints\n- C1: VAT is 20%\n- C2: budget under 10\n"


def plan(constraints, canary="Canary: `src/price.py:2` -> `return 0`"):
    return ("# Plan: t\n\n## Proof\n"
            f"Test command: `\"{sys.executable}\" -m pytest -q -p no:cacheprovider --junitxml=.proof/junit.xml`\n"
            f"Test results: `.proof/junit.xml`\n{canary}\n{constraints}\n")


CASES = [
    ("all good", plan("- C1: `tests/test_price.py::test_vat`\n- C2: manual - owner checks the invoice"), "PROVEN"),
    ("canary on a line no test covers", plan("- C1: `tests/test_price.py::test_vat`\n- C2: manual - x",
                                             "Canary: `src/price.py:6` -> `return 0`"), "NOT PROVEN"),
    ("constraint named, not run (skipped)", plan("- C1: `tests/test_price.py::test_skipped`\n- C2: manual - x"),
     "PARTLY PROVEN"),
    ("constraint unmapped", plan("- C1: `tests/test_price.py::test_vat`"), "PARTLY PROVEN"),
    ("no canary", plan("- C1: `tests/test_price.py::test_vat`\n- C2: manual - x", ""), "PARTLY PROVEN"),
    ("canary that only stops the run", plan("- C1: `tests/test_price.py::test_vat`\n- C2: manual - x", "Canary: `src/price.py:2` -> `import os; os._exit(3)`"), "NOT PROVEN"),
    ("results outside the repo", plan("- C1: `tests/test_price.py::test_vat`").replace("`.proof/junit.xml`", "`../junit.xml`"), "refused"),
    ("results over a tracked file", plan("- C1: `tests/test_price.py::test_vat`").replace("`.proof/junit.xml`", "`src/price.py`"), "refused"),
    ("failing code", plan("- C1: `tests/test_price.py::test_vat`\n- C2: manual - x"), "NOT PROVEN"),
]


def make_repo(root, plan_text, broken):
    (root / "src").mkdir()
    (root / "tests").mkdir()
    (root / "src" / "__init__.py").write_text("")
    (root / "src" / "price.py").write_text(PRICE.replace("1.2", "1.3") if broken else PRICE)
    (root / "tests" / "__init__.py").write_text("")
    (root / "tests" / "test_price.py").write_text(TESTS)
    folder = root / "intent" / "2026-10-14-t"
    folder.mkdir(parents=True)
    (folder / "intent.md").write_text(INTENT)
    (folder / "plan.md").write_text(plan_text)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    return folder / "plan.md"


def main():
    bad = 0
    for name, plan_text, want in CASES:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            p = make_repo(root, plan_text, broken=name == "failing code")
            before = (root / "src" / "price.py").read_bytes()
            r = subprocess.run([sys.executable, str(HERE / "proof_verdict.py"), str(p)], capture_output=True, text=True)
            got = json.loads(r.stdout).get("verdict") or "refused"
            restored = (root / "src" / "price.py").read_bytes() == before
            ok = got == want and restored
            bad += not ok
            print(f"{'OK  ' if ok else 'FAIL'} {name}: {got} (want {want}), source restored: {restored}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
