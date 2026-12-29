"""facts.py: the closed register of facts that a dispute stands on. All voices get the same one.
  python facts.py check facts.json            is it enough for a dispute; exit 1 = no
  python facts.py quotes facts.json <folder>  are the quotes really on the pages; <folder> holds the saved pages as text, named in the field "page"
One fact: {"id": 1, "claim": "one precise sentence with its condition and date", "quote": "exact words of the source", "url": "https://...", "date": "2026-05-01", "who": "who says it and what they gain from it", "about": "which sub-question", "page": "p01.txt"}
A collection that found nothing must not look like a success: that is what `check` is for."""
import json, pathlib, re, sys
from urllib.parse import urlsplit
MIN_FACTS, MIN_SITES = 24, 6

def load(path):
    F = json.loads(pathlib.Path(path).read_text(encoding="utf-8")); out, seen = [], set()
    for n, f in enumerate(F.get("facts", F) if isinstance(F, dict) else F, 1):
        i = f.get("id", n)
        if not isinstance(i, int) or i in seen: raise SystemExit(f"fact {n}: the id must be a number and must not repeat")
        if not str(f.get("claim", "")).strip() or not str(f.get("url", "")).strip(): raise SystemExit(f"fact {i}: a claim and a url are needed")
        seen.add(i); out.append({"id": i, "claim": f["claim"], **{k: str(f.get(k) or "") for k in ("quote", "url", "date", "who", "about", "page")}})
    if len(out) < 8: raise RuntimeError(f"only {len(out)} facts: nothing to dispute on")
    return out

def check(path):
    try: F = load(path)
    except RuntimeError as e: print(e); return 1
    host = lambda u: urlsplit(u).netloc.lower().removeprefix("www.") or u; H = [host(f["url"]) for f in F]; S = set(H); about = {}; bad = []
    for f in F: about[f["about"] or "(no sub-question)"] = about.get(f["about"] or "(no sub-question)", 0) + 1
    top = max(S, key=H.count)
    if len(F) < MIN_FACTS: bad.append(f"fewer than {MIN_FACTS} facts")
    if len(S) < MIN_SITES: bad.append(f"fewer than {MIN_SITES} different sites")
    if H.count(top) * 2 > len(F): bad.append(f"more than half of the facts come from {top}")
    if (n := sum(not f["quote"] for f in F)) * 5 > len(F): bad.append(f"{n} facts have no quote")
    thin = [a for a, n in about.items() if n < 3]
    if thin and len(about) > 1: bad.append(f"fewer than 3 facts on: {', '.join(thin)}")
    print(f"{len(F)} facts, {len(S)} sites, by sub-question: {about}"); print("NOT ENOUGH FOR A DISPUTE: " + "; ".join(bad) if bad else "enough for a dispute"); return 1 if bad else 0

def quotes(path, folder):
    norm = lambda t: re.sub(r"\W+", " ", t.lower()).strip(); bad = []; F = load(path)
    for f in F:
        p = pathlib.Path(folder) / f["page"]
        if not f["page"] or not p.is_file(): bad.append(f"{f['id']}: no saved page")
        elif len(norm(f["quote"])) < 15 or norm(f["quote"]) not in norm(p.read_text(encoding="utf-8", errors="replace")): bad.append(f"{f['id']}: the quote is not on the page")
    print("\n".join(bad) or f"all {len(F)} quotes found"); return 1 if bad else 0

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["check"] and len(a) == 2: sys.exit(check(a[1]))
    if a[:1] == ["quotes"] and len(a) == 3: sys.exit(quotes(a[1], a[2]))
    print(__doc__)
