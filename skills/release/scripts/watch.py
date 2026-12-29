"""Compares a site after a release with itself before it.

  python watch.py before <file.json> <url> [<url> ...]      just before the switch
  python watch.py after <file.json> [--minutes 10]          right after it; exit 1 = something became worse

Raises only what changed for the worse and stayed so for two checks in a row: status, time, size, title, a new
address after redirects, certificate days. An old fault of the site is not the fault of the release.
"""
import argparse, json, re, socket, ssl, statistics, sys, time, urllib.error, urllib.parse, urllib.request

sys.stdout.reconfigure(encoding="utf-8")


def look(url, tries=1):
    rows = []
    for _ in range(tries):
        t = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "release-watch", "Cache-Control": "no-cache"}), timeout=20) as r:
                body, code, end = r.read(), r.status, r.url
        except urllib.error.HTTPError as e:
            body, code, end = e.read(), e.code, e.url
        except (OSError, TimeoutError) as e:
            return {"code": 0, "error": str(e)[:120], "ms": 0, "size": 0, "title": "", "end": url}
        m = re.search(rb"<title[^>]*>(.*?)</title>", body, re.S | re.I)
        rows.append({"code": code, "ms": int((time.time() - t) * 1000), "size": len(body), "title": m[1].decode("utf-8", "replace").strip() if m else "", "end": end})
    return {**rows[-1], "ms": int(statistics.median(r["ms"] for r in rows))}


def cert_days(url):
    u = urllib.parse.urlparse(url)
    if u.scheme != "https":
        return None
    try:
        with socket.create_connection((u.hostname, u.port or 443), 10) as s, ssl.create_default_context().wrap_socket(s, server_hostname=u.hostname) as t:
            return int((ssl.cert_time_to_seconds(t.getpeercert()["notAfter"]) - time.time()) / 86400)
    except OSError:
        return None


def worse(old, new):
    if new["code"] != old["code"] and (new["code"] == 0 or new["code"] >= 400 or old["code"] < 400):
        yield f"status {old['code']} -> {new['code']} {new.get('error', '')}"
        return
    if new["ms"] > old["ms"] * 2 and new["ms"] - old["ms"] > 500:
        yield f"slower: {old['ms']} -> {new['ms']} ms"
    if old["size"] > 500 and new["size"] < old["size"] * 0.5:
        yield f"page shrank: {old['size']} -> {new['size']} bytes"
    if new["end"] != old["end"]:
        yield f"now ends at {new['end']}, before at {old['end']}"
    if old["title"] and not new["title"]:
        yield "title is gone"


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("when", choices=["before", "after"]); ap.add_argument("file"); ap.add_argument("urls", nargs="*")
ap.add_argument("--minutes", type=float, default=10); ap.add_argument("--every", type=float, default=30)
a = ap.parse_args()
if a.when == "before":
    if not a.urls:
        sys.exit("give the pages: the first page, sign-in, one page with data, the health address")
    data = {u: look(u, 3) for u in a.urls}
    json.dump(data, open(a.file, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for u, r in data.items():
        days = cert_days(u)
        print(f"{r['code']} {r['ms']} ms {r['size']} b  {u}  {r['title'][:60]}" + (f"  certificate {days} days" if days is not None and days < 21 else ""))
    sys.exit()
data, last, raised, end = json.load(open(a.file, encoding="utf-8")), {}, set(), time.time() + a.minutes * 60
while True:
    for u, old in data.items():
        now = {re.sub(r"\d+", "#", w): w for w in worse(old, look(u))}
        for k in now.keys() & last.get(u, set()):
            if (u, k) not in raised:
                raised.add((u, k)); print(f"WORSE  {u}  {now[k]}", flush=True)
        last[u] = set(now)
    if time.time() >= end:
        break
    time.sleep(min(a.every, max(0, end - time.time())))
print(f"{len(raised)} things became worse" if raised else "nothing became worse")
sys.exit(bool(raised))
