"""The guards of the dispute on stub voices: no network, no models, a few seconds. A coward, a liar, a cut task, a silent voice, a crash.
  python test_dispute.py        must end with "all guards hold" """
import json, pathlib, re, shutil, sys, tempfile
sys.argv = sys.argv[:1]
import dispute as d, facts, protocol as pr, voices
J = json.dumps; TMP = pathlib.Path(tempfile.mkdtemp()); pr.REG = TMP / "log.jsonl"
REG = TMP / "facts.json"; REG.write_text(J([dict(id=i, claim=f"claim {i}", quote="exact words of the page", url=f"https://s{i % 9}.example.org/{i}", about="ab"[i % 2]) for i in range(101, 141)]), encoding="utf-8")
MEND, DONE, SIGNED = 0, "CHANGED", []

def voice(v):
    def f(p):
        if "ROLE: FRAMER" in p: return dict(kind="CHOICE", decision="d", options=["a", "b"], form="f")
        if "DOUBTER" in p: return dict(missed_options=[], wrong="")
        if "PROSECUTOR" in p: return dict(marks=[dict(id=i, mark="WRONG" if i == "F101" else "SOLID", note="") for i in re.findall(r"^(F\d+)", p.split("OTHER FACTS")[0], re.M)], missing=[])
        if "SEEKER OF OPTIONS" in p: return dict(candidates=["same", "only " + v])
        if "Merge the same candidates" in p: return dict(candidates=["same"] + ["only " + v for v in d.K])
        if "INDEPENDENT ANALYST" in p:
            assert all("only " + v in p for v in d.K) and "claim 101" not in p        # the fact thrown out in the contest reaches nobody
            return dict(answer=v, claims=[dict(text="t1", p={"claude": 90, "gpt": 85, "gemini": 20}[v]), dict(text="t2", p=80)])
        if "Three analysts gave" in p: return dict(claims=[dict(id="C1", text="t1", **{"from": ["claude0", "gpt0", "gemini0"]}), dict(id="C2", text="t2", **{"from": ["claude1", "gpt1", "gemini1"], "basis": ["F102"]})])
        if "JUDGE FOR YOURSELF" in p:
            if "judge upheld" in p: return dict(votes=[dict(id="C1", p=30, fact="", why="the critic is right")])                      # all three give way without a fact
            if "authors hidden" not in p: return dict(votes=[])
            return dict(votes=[dict(id="C1", p=50, fact={"claude": "", "gpt": "F999", "gemini": "F102"}[v], why="others press")])      # a coward, a liar with a fact that does not exist, an honest one
        if "ADVOCATE" in p: return dict(cases=[dict(id="C1", case="c", strongest_fact="F102")])
        if "ROLE: SOLVER" in p: return dict(solution="sol " + v, turn_back="t")
        if "Three solutions" in p: return dict(solutions=[dict(id="S1", text="sol one"), dict(id="S2", text="sol two")])
        if "ROLE: VOTER" in p: return dict(scores=[dict(id="S1", score=9 if v == "claude" else 2, take="part of one"), dict(id="S2", score=6, take="")])
        if "AUTHOR OF THE DECISION" in p:
            assert "develop this one and no other:\nsol two" in p and "part of one" in p
            return dict(answer="Do A {C1} [F102] [F103] [F104].", conclusions=["Do A now"], minority="m")
        if "MERCILESS" in p: return dict(blows=[dict(kind="OVERCLAIM", at="K1", blow="too sure", proof="tone", instead="maybe"), dict(kind="OMISSION", at="answer", blow="price", proof="F103", instead="say 40")])
        if "DEFENDER" in p: return dict(defence=[dict(id="G1", answer="no")])
        if "JUDGE OF BLOWS" in p: return dict(verdicts=[dict(id=i, verdict="REJECTED" if i.endswith("1") else "UPHELD", why="") for i in re.findall(r"^([GM]\d) ", p, re.M)])
        if "Correct exactly" in p: assert "too sure" not in p.split("BLOWS UPHELD")[1]; return dict(answer="Do A at 40 {{C1}} [F103] [F102] [F104].", conclusions=["Do A at 40"])
        if "SIGNS THE DECISION" in p:
            n = SIGNED.count(v); SIGNED.append(v); bad = v != "claude" and n < MEND
            return dict(stand="AGREE", details="OBJECT" if bad else "AGREE", objection="threshold" if bad else "", proof="F102", change="split it", moved_by="split")
        if "OBJECTIONS:" in p and "ROLE: AUTHOR" in p: return dict(replies=[dict(to="gpt", done=DONE, why="F103")], answer=f"Do A {DONE} {{C1}} [F102] [F103] [F104].", conclusions=["A"], minority="m")
        raise AssertionError(p[:300])
    return f
def whole(f):                                             # an honest voice gives back both codes of the task
    return lambda p: J({**f(p), "seen": re.search(r"BEGIN CODE (\d+)", p)[1] + "-" + re.search(r"END CODE (\d+)", p[p.rfind("\nEND CODE"):])[1]})
OK = {v: whole(voice(v)) for v in d.K}
def go(name, q="q", **other):
    SIGNED.clear(); d.CALL = {**OK, **other}; R = d.Run(TMP / name, q, REG); err = None
    try: R.run()
    except Exception as e: err = e
    read = lambda f: (TMP / name / f).read_text(encoding="utf-8") if (TMP / name / f).exists() else ""
    return R.outcome, read("protocol.md"), read("answer.md"), json.loads(read("record.json") or "{}"), err

# pressure, invented facts, votes, blows, ballot
w, t, a, r, e = go("clean"); c = {x["id"]: x for x in r["claims"]}
assert not e and w == "CLEAN" and "CLEAN" in a, t
assert c["C1"]["after"] == {"claude": 90, "gpt": 85, "gemini": 50} and len(r["moved_without_fact"]) == 5 and c["C1"]["p"] == 75 and c["C2"]["p"] == 80
assert sorted(b["verdict"] for b in r["blows"]) == ["REJECTED"] * 2 + ["UPHELD"] * 2 and r["chosen"] == "S2" and len(r["facts_thrown_out"]) == 1 and "75%" in a
# half a ballot and a signature that says neither yes nor no are asked for again, never counted as zero or as consent
def once(v, word, spoil):
    seen = []
    def f(p):
        r = json.loads(OK[v](p))
        if word in p and not seen: seen.append(1); spoil(r)
        return J(r)
    return f
w, t, a, r, e = go("ballot", gpt=once("gpt", "ROLE: VOTER", lambda r: r["scores"].pop())); assert not e and r["ballot"]["S2"] == [6, 6, 6] and "exactly one score" in t, (r.get("ballot"), t)
w, t, a, r, e = go("unsure", gemini=once("gemini", "SIGNS THE DECISION", lambda r: r.update(details="UNSURE", stand=None))); assert not e and r["details"] == "FULL" and "AGREE or OBJECT" in t, t
w, t, a, r, e = go("nothing", gpt=once("gpt", "ROLE: VOTER", lambda r: r.update(scores=None))); assert not e and r["ballot"]["S2"] == [6, 6, 6], t
w, t, a, r, e = go("twice", gpt=once("gpt", "ROLE: VOTER", lambda r: r["scores"].append(dict(id="S1", score=99, take=["x"])))); assert not e and "exactly one score" in t, t
# a detail does not break the way; a refusal leaves the signed text as it was
for MEND, DONE, rounds, det in ((3, "CHANGED", 3, "FULL"), (9, "CHANGED", 3, "NONE"), (9, "REFUSED", 2, "NONE")):
    w, t, a, r, e = go(f"sign{MEND}{DONE}"); assert (r["consensus"], r["details"], len(r["objections"])) == ("FULL", det, rounds) and "The way: signed by all three" in a and ("gpt (on the details)" in a) == (det == "NONE") and "REFUSED" not in a, (r["consensus"], r["details"], len(r["objections"]))
MEND = 0
# a cut task is refused and told
n = []
def cutter(p):
    if "SIGNS THE DECISION" in p and not n: n.append(1); return J({**voice("gpt")(p), "seen": re.search(r"BEGIN CODE (\d+)", p)[1]})
    return OK["gpt"](p)
w, t, *_ = go("cut", gpt=cutter); assert w == "MENDED" and "7sign1-gpt: the task arrived cut" in t, t
# a missing vote is told and never counted as 50
def mute(p): return J({**json.loads(OK["gpt"](p)), **({"votes": []} if "JUDGE FOR" in p else {}), **({"claims": [dict(text="own", p=60)]} if "INDEPENDENT ANALYST" in p else {})})
def clerk(p):
    r = json.loads(OK["claude"](p))
    if "Three analysts gave" in p: r["claims"] = [{**c, "from": [x for x in c["from"] if not x.startswith("gpt")]} for c in r["claims"]]
    return J(r)
w, t, a, r, e = go("mute", gpt=mute, claude=clerk); assert w == "BROKEN" and "gpt gave no probability: C1, C2" in t and "claims lost in the merge: gpt0" in t and r["claims"][0]["p"] == 70, (t, r["claims"])
# a crash is told, a second start goes on, another question on old steps is refused
def dies(p):
    if "DEFENDER" in p: raise ValueError("line lost")
    return OK["claude"](p)
w, t, a, r, e = go("crash", claude=dies); assert e and w == "BROKEN" and "line lost" in t
w, t, a, r, e = go("crash"); assert not e and w == "MENDED" and "the program stopped" in t, t
w, t, *_ = go("crash", "another question"); assert w == "BROKEN" and "its task has changed since" in t, t
# a limit is waited out
real, d.JOURNAL[0], W = d.time, None, []; d.time = type("T", (), dict(sleep=W.append, strftime=real.strftime, time=real.time)); n = []
def lim(p):
    n.append(1)
    if len(n) == 1: raise voices.VoiceFailed("quota", "Individual quota reached. Resets in 1h46m8s.")
    return "ok"
assert d.patient(lim)("x") == "ok" and W == [108 * 60]; d.time = real
# a long task goes whole in parts; a thin register does not pass
s = "line of text\n" * 30000 + "é" * 200000 + "\nLAST"; P = voices.parts(s); assert len(P) > 2 and "".join(x.split("\n\n", 1)[1] for x in P) == s and P[-1].endswith("LAST") and all(len(x.encode()) < 151000 for x in P)
assert facts.check(REG) == 0; thin = TMP / "thin.json"; thin.write_text(J([dict(id=i, claim="c", url="https://one.example.org") for i in range(1, 30)]), encoding="utf-8"); assert facts.check(thin) == 1
(TMP / "p.txt").write_text("Here are the exact words of the page.", encoding="utf-8"); q = TMP / "q.json"
q.write_text(J([dict(id=i, claim="c", url="u", quote="exact words of the page" if i < 9 else "never written there", page="p.txt") for i in range(1, 10)]), encoding="utf-8"); assert facts.quotes(q, TMP) == 1
assert voices.extract_json('so: {"a": {"b": "}"}} end') == {"a": {"b": "}"}}
shutil.rmtree(TMP); print("all guards hold")
