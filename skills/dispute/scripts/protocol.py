"""protocol.py: what went wrong in a dispute, told at once. Runs by itself at the end of dispute.py, also after a crash.
  python protocol.py <folder>      writes protocol.md, prints it; exit 3 = the result may not be used before the fault is looked at
Three outcomes: CLEAN | MENDED (faults happened, the result does not hang on them) | BROKEN. Every run leaves one line in ~/.claude/state/dispute_log.jsonl: time, folder, outcome, faults; delete it when you like."""
import json, pathlib, re, sys, time
REG = pathlib.Path.home() / ".claude/state/dispute_log.jsonl"

def faults(d):
    d = pathlib.Path(d); bad, warn, info = [], [], []; J = []
    if (d / "journal.jsonl").exists(): J = [json.loads(x) for x in (d / "journal.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    S = {}
    for p in (d / "steps").glob("*.json"):
        try: S[p.stem] = json.loads(p.read_text(encoding="utf-8"))
        except ValueError: bad.append(f"the step {p.stem} is damaged: delete the file and run again")
    ev = lambda *k: [e for e in J if e["event"] in k]; at = lambda e: e["time"][11:16]
    # the course of the run
    if not J: warn.append("no journal: waits, repeats and cut tasks cannot be seen")
    for i, e in enumerate(J):
        if e["event"] == "start" and i and not any(x["event"] in ("crash", "end") for x in J[max(k for k in range(i) if J[k]["event"] == "start"):i]): warn.append(f"{at(e)} the run was stopped from outside and went on later")
    for e in ev("crash"): warn.append(f"{at(e)} the program stopped: {e['why'][:200]}")
    if len({e["engine"] for e in ev("start")}) > 1: warn.append("the engine was changed in the middle of the run: steps of different versions")
    w = ev("wait")
    if w: info.append(f"waits for limits and repeated calls: {len(w)}, together {sum(e['seconds'] for e in w)//60} min")
    for e in w:
        if not e["limit"]: warn.append(f"{at(e)} a call failed and was repeated: {e['why'][:140]}")
    for e in ev("refused"): warn.append(f"{at(e)} {e['step']}: the answer was refused and asked for again, {e['why'][:140]}")
    for e in ev("cut"): warn.append(f"{at(e)} {e['step']}: the task arrived cut ({e['bytes']//1000} KB), asked again")
    last = max((i for i, e in enumerate(J) if e["event"] == "start"), default=0)
    for e in [e for e in J[last:] if e["event"] == "other_input"]: bad.append(f"{e['step']}: a finished step of an earlier start was used, but its task has changed since")
    if J and (not ev("end") or J[-1]["event"] == "crash"): bad.append("the dispute did not reach its end")
    if not (d / "record.json").exists(): return ["there is no final record"] + bad, warn, info
    # the result
    r = json.loads((d / "record.json").read_text(encoding="utf-8")); K = r["voices"]; C = r["claims"]; blows = r.get("blows") or []
    need = [(n, v) for n in ("2wide", "3alone", "3vote", "7sign1") for v in K if n != "2wide" or r.get("candidates")] + ([(n, v) for n in ("4clash", "4vote") for v in K] if r.get("split") else []) + [("5attack", v) for v in K[1:]]
    if r.get("solutions"): need += [("5solve", v) for v in K] + ([("5ballot", v) for v in K] if len(r["solutions"]) > 1 else [])
    if any(b["verdict"] == "UPHELD" for b in blows): need += [("5vote", v) for v in K]
    for n, v in need:
        if f"{n}-{v}" not in S: bad.append(f"{v} took no part in step {n}")
    for v in K:
        no = [c["id"] for c in C if c["after"].get(v) is None]
        if no: (bad if len(no) * 10 > len(C) else warn).append(f"{v} gave no probability: {', '.join(no)}; the mean is counted without it")
    n = (r.get("marks") or {}).get("UNJUDGED", 0); tot = sum((r.get("marks") or {}).values())
    if n: (bad if n * 20 > tot else warn).append(f"facts never judged for trust: {n} of {tot}")
    n = [b["id"] for b in blows if b["verdict"] not in ("UPHELD", "REJECTED")]
    if n: bad.append(f"blows of the critics never judged: {', '.join(n)}")
    A = {v: json.dumps(S.get(f"3alone-{v}", v), ensure_ascii=False, sort_keys=True) for v in K}
    if len(set(A.values())) < len(K): bad.append("two voices sent the same blind answer")
    if "3claims-claude" in S:
        used = {x for c in S["3claims-claude"]["claims"] for x in c.get("from", [])}; lost = [f"{v}{i}" for v in K for i in range(len(S.get(f"3alone-{v}", {}).get("claims", []))) if f"{v}{i}" not in used]
        if lost: warn.append(f"claims lost in the merge: {', '.join(lost)}")
    ids = {f["id"] for f in json.loads((d / "judged-facts.json").read_text(encoding="utf-8"))} if (d / "judged-facts.json").exists() else set()
    ans = (d / "answer.md").read_text(encoding="utf-8") if (d / "answer.md").exists() else ""; body = ans.split("## Strongest view not taken")[0]
    if not body.strip(): bad.append("the answer is empty")
    x = sorted(set(re.findall(r"\bF\d+", body)) - ids)
    if x and ids: bad.append(f"the answer cites facts that are not in the register: {', '.join(x)}")
    if not re.search(r"\bF\d+", body): bad.append("the answer cites no fact at all")
    x = sorted(set(re.findall(r"\bC\d+\b", body)))
    if x: warn.append(f"marks left in the text: {', '.join(x)}")
    # how it was argued: no fault, but worth a look
    info.append(f"moves without a fact put back: {len(r.get('moved_without_fact') or [])}; blows upheld {sum(b['verdict'] == 'UPHELD' for b in blows)} of {len(blows)}")
    if r.get("solutions") and len(r["solutions"]) == 1: info.append("all solutions merged into one, there was no ballot")
    if blows and all(b["verdict"] == "UPHELD" for b in blows): info.append("the judges upheld every blow: look whether that was too easy")
    if not r.get("split"): info.append("no split, the clash was skipped")
    if r.get("missing"): info.append(f"missing in the register: {len(r['missing'])}, listed in the answer")
    return bad, warn, info

def protocol(d, reg=None):
    d = pathlib.Path(d); reg = reg or REG; bad, warn, info = faults(d); word = "BROKEN" if bad else "MENDED" if warn else "CLEAN"
    head = {"BROKEN": "BROKEN: do not use the result before this is looked at", "MENDED": "MENDED: there were faults, it reached the end; look whether they touched the answer", "CLEAN": "CLEAN: no faults"}[word]
    t = f"# Protocol of the dispute\n\n**{head}.**\n" + "".join(f"\n## {n}\n" + "\n".join(f"- {x}" for x in L) + "\n" for n, L in (("Breaks the result", bad), ("Faults on the way", warn), ("How it went", info)) if L)
    (d / "protocol.md").write_text(t, encoding="utf-8")
    a = d / "answer.md"
    if a.exists(): s = re.sub(r"\A> BROKEN[^\n]*\n\n", "", re.sub(r"\n\n## Protocol\n.*\Z", "\n", a.read_text(encoding="utf-8"), flags=re.S)); a.write_text(("> BROKEN: do not use this answer, see protocol.md\n\n" if bad else "") + s.rstrip("\n") + f"\n\n## Protocol\n{head}. Faults: {len(bad) + len(warn)}, see protocol.md\n", encoding="utf-8")
    reg.parent.mkdir(parents=True, exist_ok=True)
    with reg.open("a", encoding="utf-8") as f: f.write(json.dumps({"time": time.strftime("%Y-%m-%d %H:%M"), "folder": str(d.resolve()), "outcome": word, "bad": bad, "warn": warn}, ensure_ascii=False) + "\n")
    return word, t

if __name__ == "__main__":
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    w, t = protocol(sys.argv[1]); print(t); sys.exit(3 if w == "BROKEN" else 0)
