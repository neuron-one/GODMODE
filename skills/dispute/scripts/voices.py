"""voices.py: one way to ask each model family. Every voice answers from the text it is given: no web, no files, no tools.
  python voices.py            who can take part on this computer (one short call each)
Claude, GPT and Gemini go through their command line programs and your own subscriptions: claude (Claude Code), codex (Codex CLI), agy (Antigravity CLI).
DeepSeek goes through its API: DEEPSEEK_API_KEY in the environment or in ~/.config/godmode/keys.env. Models can be named: DISPUTE_CLAUDE_MODEL, DISPUTE_GPT_MODEL, DISPUTE_GEMINI_MODEL, DISPUTE_DEEPSEEK_MODEL."""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile, urllib.error, urllib.request, uuid
SCRATCH = pathlib.Path(tempfile.gettempdir()) / "godmode_dispute"; TIMEOUT = 1500
PAID = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "OPENAI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY")      # taken out of the environment: the voices run on subscriptions, never silently on a paid key
PART = 150_000      # bytes; the Antigravity CLI cuts one longer message without a word (measured at about 191 KB)

class VoiceFailed(Exception):
    def __init__(self, kind, detail=""): super().__init__(f"{kind}: {detail}"[:400]); self.kind = kind

def kind(text): return "quota" if any(w in text.lower() for w in ("usage limit", "rate limit", "limit reached", "hit your limit", "429", "quota", "resource_exhausted", "too many requests")) else "down"
SECRET = re.compile(r"KEY|TOKEN|SECRET|PASSWORD|PASSWD|CREDENTIAL", re.I)      # the voices need none of them
def program(name):
    p = shutil.which(name)
    if not p: raise VoiceFailed("missing", f"the program {name} is not installed")
    return p
def run(args, text, **env):
    e = {k: v for k, v in os.environ.items() if k not in PAID and not SECRET.search(k)}; e.update(env)
    with tempfile.TemporaryDirectory(prefix="godmode-", ignore_cleanup_errors=True) as empty:      # nothing lies there to be read
        return subprocess.run(args, input=text, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=TIMEOUT, cwd=empty, env=e)

def claude(system, prompt):
    SCRATCH.mkdir(exist_ok=True); f = SCRATCH / f"system_{uuid.uuid4().hex}.md"; f.write_text(system, encoding="utf-8")      # through a file: Windows cuts a multi-line argument
    try: r = run([program("claude"), "-p", "--setting-sources", "", "--model", os.environ.get("DISPUTE_CLAUDE_MODEL", "opus"), "--system-prompt-file", str(f), "--tools", "", "--disable-slash-commands", "--strict-mcp-config", "--output-format", "json"], prompt, CLAUDE_CODE_DISABLE_AUTO_MEMORY="1")
    finally: f.unlink(missing_ok=True)
    try: d = json.loads(r.stdout)
    except ValueError: raise VoiceFailed(kind(r.stdout + r.stderr), (r.stderr or r.stdout)[-300:])
    out = d.get("result") or ""
    if d.get("is_error") or not out.strip(): raise VoiceFailed(kind(out + r.stderr), out[-300:] or "empty answer")
    return out

def gpt(system, prompt):
    SCRATCH.mkdir(exist_ok=True); last = SCRATCH / f"gpt_{uuid.uuid4().hex}.txt"; m = os.environ.get("DISPUTE_GPT_MODEL")
    r = run([program("codex"), "exec", "--skip-git-repo-check", "-s", "read-only", "--color", "never", "-c", 'web_search="disabled"', "-c", "mcp_servers={}", *[x for f in ("shell_tool", "apps", "browser_use") for x in ("--disable", f)], *(["-m", m] if m else []), "-o", str(last), "-"], system + "\n\n" + prompt)
    out = last.read_text(encoding="utf-8").strip() if last.exists() else ""; last.unlink(missing_ok=True)
    if not out: raise VoiceFailed(kind(r.stdout + r.stderr), (r.stderr or r.stdout)[-300:])
    return out

def parts(text, size=PART):
    """one long task as several messages of one conversation; the instruction stands at the end, so it comes in the last one"""
    raw, out = text.encode(), []
    while len(raw) > size:
        cut = raw[:size].rfind(b"\n") + 1
        if not cut:
            cut = size
            while raw[cut] & 0xC0 == 0x80: cut -= 1        # not inside a letter
        out.append(raw[:cut].decode()); raw = raw[cut:]
    out.append(raw.decode()); n = len(out)
    return out if n == 1 else [f"PART {i} of {n} of one task. Do not work on it yet, reply only with the word OK.\n\n{x}" for i, x in enumerate(out[:-1], 1)] + [f"PART {n} of {n}, the last one. Join all parts into one task and do it now.\n\n{out[-1]}"]

def gemini(system, prompt):
    m = os.environ.get("DISPUTE_GEMINI_MODEL"); P = parts(f"{system}\n\nUse no tools, no files and no web: answer directly from the text below.\n\n{prompt}")
    r = run([program("agy"), "--print=", "--input-format", "stream-json", "--output-format", "stream-json", "--print-timeout", f"{TIMEOUT}s", *(["--model", m] if m else []), "--sandbox", "--disable-slash-commands"],
            "".join(json.dumps({"event": "user", "message": {"role": "user", "content": x}}, ensure_ascii=False) + "\n" for x in P))
    res, done, steps = {}, 0, set()
    for line in r.stdout.splitlines():
        try: e = json.loads(line)
        except ValueError: continue
        if e.get("event") == "result": res = e.get("result") or {}; done += res.get("status") == "SUCCESS"
        elif isinstance(e.get("step_update"), dict): steps.add(str(e["step_update"].get("step_type")))
    out = (res.get("response") or "").strip()
    if done < len(P) or not out: err = str(res.get("error") or "") + r.stderr; raise VoiceFailed(kind(err), err[-300:] or f"took {done} of {len(P)} parts")
    if any(re.search(r"tool|command|search|file|brows|url|terminal|mcp", s, re.I) for s in steps): raise VoiceFailed("down", "it used tools: it no longer judges the same facts as the others")
    return out

def deepseek(system, prompt):
    key = os.environ.get("DEEPSEEK_API_KEY"); f = pathlib.Path.home() / ".config/godmode/keys.env"
    if not key and f.exists():      # the same file the skill advisors uses: NAME=value or NAME_FILE=path
        find = lambda n, t: (m := re.search(rf"^\s*(?:export\s+)?{n}\s*=\s*[\"']?([^\"'\r\n]+)", t, re.M)) and m[1].strip(); t = f.read_text(encoding="utf-8-sig"); key = find("DEEPSEEK_API_KEY", t)
        if not key and (p := find("DEEPSEEK_API_KEY_FILE", t)) and pathlib.Path(p).expanduser().exists(): key = find("DEEPSEEK_API_KEY", pathlib.Path(p).expanduser().read_text(encoding="utf-8-sig"))
    if not key: raise VoiceFailed("missing", f"DEEPSEEK_API_KEY is not set (environment or {f})")
    q = urllib.request.Request("https://api.deepseek.com/chat/completions", json.dumps({"model": os.environ.get("DISPUTE_DEEPSEEK_MODEL", "deepseek-v4-pro"), "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]}).encode(), {"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=TIMEOUT) as r: d = json.load(r)
    except urllib.error.HTTPError as e: raise VoiceFailed("quota" if e.code in (402, 429) else "down", f"HTTP {e.code}")
    except OSError as e: raise VoiceFailed("down", str(e))
    c = d["choices"][0]
    if c.get("finish_reason") == "length" or not c["message"].get("content"): raise VoiceFailed("down", "the answer was cut or empty")
    return c["message"]["content"]

ASK = {"claude": claude, "gpt": gpt, "gemini": gemini, "deepseek": deepseek}

def extract_json(text):
    """the first complete JSON object of a reply; code fences and words around it are left out"""
    text, dec = re.sub(r"```(?:json)?", "", text), json.JSONDecoder(); i = text.find("{")
    while i >= 0:
        try:
            x, _ = dec.raw_decode(text, i)
            if isinstance(x, dict): return x
        except ValueError: pass
        i = text.find("{", i + 1)
    raise ValueError("no JSON object in the reply")

if __name__ == "__main__":
    ok = 0
    for v, f in ASK.items():
        try: a = f("You are exact.", "Reply with one word: ready"); ok += 1; print(f"{v}: ready" if "ready" in a.lower() else f"{v}: answers, but not as asked: {a[:60]!r}")
        except (VoiceFailed, subprocess.TimeoutExpired) as e: print(f"{v}: no ({e})")
    print("Enough for a dispute of three families." if ok >= 3 else "A dispute needs three different families; Claude and GPT are always two of them."); sys.exit(0 if ok >= 3 else 1)
