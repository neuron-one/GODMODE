"""UserPromptSubmit hook - stop a prompt that carries a password, token or key.

Why: whatever is typed into the prompt is sent to the model and stays in the session .jsonl in plain text.
The PreToolUse hook looks at commands only, never at prompts. This hook blocks the prompt before it is
processed, so the secret does not reach the model. Claude Code may still keep the typed text in its own history on
this computer: a real secret that was typed has to be changed. Not every secret can be recognised.

Behaviour:
  secret found -> {"decision": "block", "reason": ...} on stdout, exit 0. The reason names the KIND of secret,
                  never any part of the value, and the typed text is not shown again.
  nothing found, or the prompt starts with the override marker -> exit 0, no output.
  internal error -> exit 0 (a broken guard must not lock the user out of the session).

Override for a false alarm: start the prompt with [secret-ok].
Log (kinds only, no values): secret_prompt_guard.log next to this file
Tests: python secret_prompt_guard.py --selftest
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime
from pathlib import Path

LOG = Path(__file__).with_name("secret_prompt_guard.log")
OVERRIDE = "[secret-ok]"

# High-precision formats: a vendor prefix followed by the key body.
FORMATS: list[tuple[str, str]] = [
    ("Anthropic API key", r"sk-ant-[A-Za-z0-9_\-]{20,}"),
    ("OpenAI API key", r"sk-(?:proj|svcacct|admin)-[A-Za-z0-9_\-]{20,}"),
    ("API key (sk-...)", r"\bsk-[A-Za-z0-9]{32,}\b"),
    ("Stripe key", r"\b[sr]k_(?:live|test)_[A-Za-z0-9]{16,}\b"),
    ("Stripe webhook secret", r"\bwhsec_[A-Za-z0-9]{24,}\b"),
    ("GitHub token", r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b"),
    ("GitHub fine-grained token", r"\bgithub_pat_[A-Za-z0-9_]{40,}\b"),
    ("GitLab token", r"\bglpat-[A-Za-z0-9_\-]{20,}\b"),
    ("AWS access key id", r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    ("Google API key", r"\bAIza[A-Za-z0-9_\-]{35}\b"),
    ("Google OAuth secret", r"\bGOCSPX-[A-Za-z0-9_\-]{20,}\b"),
    ("Slack token", r"\bxox[abprs]-[A-Za-z0-9\-]{20,}\b"),
    ("Hugging Face token", r"\bhf_[A-Za-z0-9]{30,}\b"),
    ("xAI key", r"\bxai-[A-Za-z0-9]{40,}\b"),
    ("Firecrawl key", r"\bfc-[a-f0-9]{32}\b"),
    ("Brave / generic BSA key", r"\bBSA[A-Za-z0-9_\-]{27,}\b"),
    ("Telegram bot token", r"\b\d{8,10}:AA[A-Za-z0-9_\-]{32,}\b"),
    ("SendGrid key", r"\bSG\.[A-Za-z0-9_\-]{20,}\.[A-Za-z0-9_\-]{20,}\b"),
    ("npm token", r"\bnpm_[A-Za-z0-9]{36}\b"),
    ("Supabase key", r"\bsb(?:p|_secret)_[A-Za-z0-9_\-]{30,}\b"),
    ("JSON Web Token", r"\beyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b"),
    ("private key block", r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----"),
    ("connection string with a password", r"\b[a-z][a-z0-9+.\-]{2,}://[^\s:/@]+:[^\s:/@]{6,}@[^\s/]+"),
    ("Authorization header", r"(?i)\bauthorization\s*:\s*(?:bearer|basic)\s+[A-Za-z0-9_\-.=+/]{20,}"),
]

# Named assignments: "<word that means a secret> = / : <value>". The value must look like a secret, not like a word.
SECRET_WORD = (r"(?:api[_\-\s]?key|secret(?:[_\-\s]?key)?|access[_\-\s]?token|auth[_\-\s]?token|token|client[_\-\s]?secret"
               r"|private[_\-\s]?key)")
PASS_WORD = r"(?:password|passwd|pwd|passphrase)"
START = r"(?:\b|(?<=_))"          # DB_PASSWORD=... too
ASSIGN = r"\s*(?:=|:|is)\s*[\"'`]?"
NAMED: list[tuple[str, str, int]] = [
    ("token or key in the text", rf"(?i){START}{SECRET_WORD}\b[A-Za-z_]*[\"']?{ASSIGN}([^\s\"'`,;]+)", 20),
    ("password in the text", rf"(?i){START}{PASS_WORD}\b[\"']?{ASSIGN}([^\s\"'`,;]+)", 8),
]
PLACEHOLDER = re.compile(r"(?i)^(?:<.*>|\$\{?\w+\}?|%\w+%|x{4,}|\*{3,}|\.{3,}|your[_\-]?\w*|example\w*|changeme|none|null|true|false)$")


def looks_secret(value: str, min_len: int) -> bool:
    value = value.rstrip(".)]}>")
    if len(value) < min_len or PLACEHOLDER.match(value):
        return False
    if "/" in value and ("\\" in value or value.count("/") > 1 or value.startswith(("~", "."))):
        return False  # a path, e.g. ~/.config/x/api.env
    if value.startswith(("os.environ", "process.env", "env.", "settings.", "config.")):
        return False  # code that reads a key, not the key
    classes = sum(bool(re.search(p, value)) for p in (r"[a-z]", r"[A-Z]", r"\d", r"[^\w\s]"))
    return classes >= 2 and bool(re.search(r"\d|[^\w\s]", value))


def find(prompt: str) -> list[str]:
    """the kind of every secret-looking fragment; no part of a value leaves this function."""
    hits: list[str] = []
    covered: list[tuple[int, int]] = []
    for kind, pattern in FORMATS:
        for m in re.finditer(pattern, prompt):
            hits.append(kind)
            covered.append(m.span())
    for kind, pattern, min_len in NAMED:
        for m in re.finditer(pattern, prompt):
            if any(a <= m.start(1) < b for a, b in covered):
                continue  # already reported by its exact format
            if looks_secret(m.group(1), min_len):
                hits.append(kind)
    return hits


def log(line: str) -> None:
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a", encoding="utf-8") as f:
            f.write(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {line}\n")
    except OSError:
        pass


def main() -> int:
    raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    payload = json.loads(raw) if raw.strip() else {}
    prompt = payload.get("prompt") or ""
    if not prompt or prompt.lstrip().lower().startswith(OVERRIDE):
        return 0
    hits = find(prompt)
    if not hits:
        return 0
    kinds = "; ".join(dict.fromkeys(hits))
    log(f"blocked: {kinds}")
    reason = (
        "PROMPT STOPPED: this looks like a secret - " + kinds + ". "
        "It was not sent to the model. If it is real, change it: the typed text can stay in the history of Claude Code on this computer. "
        "Put the value into a key file outside the project and give only the name of the variable. "
        "A false alarm: start the prompt with [secret-ok]."
    )
    # ensure_ascii keeps the JSON pure ASCII, so the Windows console code page cannot mangle it
    sys.stdout.write(json.dumps({"decision": "block", "reason": reason, "suppressOriginalPrompt": True}, ensure_ascii=True))
    return 0


def selftest() -> int:
    fake = {  # synthetic values in the real formats, never real keys
        "anthropic": "here is the key sk-ant-" + "a1B2" * 10,
        "openai": "sk-proj-" + "Zx9_" * 12,
        "github": "ghp_" + "A1b2C3d4" * 5,
        "aws": "AKIA" + "ABCDEFGH12345678",
        "google": "AIza" + "S" + "yA1b2C3d4" * 3 + "E5f6G7h",
        "jwt": "eyJhbGciOiJIUzI1NiJ9" + ".eyJzdWIiOiIxMjM0NTY3ODkwIn0" + ".abcDEF123456ghiJKL",
        "pem": "-----BEGIN RSA " + "PRIVATE KEY-----",
        "dsn": "postgres://admin:S3cr3tPass" + "@db.example.com:5432/app",
        "password_en": "password = Hunter2#Zebra",
        "env_password": "DB_PASS" + "WORD=Hunter2Zebra9",
        "json_password": '{"password": "' + "Hunter2#" + 'Zebra"}',
        "token": "token: " + "9f8e7d6c5b4a3928" + "1706f5e4d3c2b1a0",
        "bearer": "Authorization: Bearer abcdefghijklmnopqrstuvwxyz012345",
    }
    clean = [
        "change the password on the server, I will type it myself",
        "the key is in ~/.config/service/api.env, its name is SERVICE_API_KEY",
        "revert commit 3b731cd1a996a3ad60ba2b8f4df8160ade254136",
        "token = os.environ['GITHUB_TOKEN']",
        "password: <your password>",
        "password: must be changed",
        "a password is required.",
        "do 10 and 14 as you said, then 9 and 58",
        "look at https://github.com/bitwarden/agent-access and the model gpt-5-codex",
        "api key: ${OPENAI_API_KEY}",
    ]
    failed = 0
    for name, text in fake.items():
        if not find(text):
            failed += 1
            print(f"MISSED  {name}")
    for text in clean:
        hits = find(text)
        if hits:
            failed += 1
            print(f"FALSE ALARM  {text!r} -> {hits}".encode("ascii", "backslashreplace").decode())
    print(f"selftest: {len(fake)} secrets, {len(clean)} clean prompts, {failed} failures")
    return 1 if failed else 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    try:
        sys.exit(main())
    except Exception as e:  # never lock the session because the guard itself broke
        log(f"guard error: {type(e).__name__}")
        sys.exit(0)
