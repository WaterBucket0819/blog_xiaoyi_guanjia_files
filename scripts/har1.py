import json, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

har = json.load(open(r"203.195.93.61_2026_07_30_18_25_37.har", "r", encoding="utf-8", errors="replace"))
entries = har["log"]["entries"]
print("total entries:", len(entries))

# host summary
from collections import Counter
hosts = Counter()
for e in entries:
    u = e["request"]["url"]
    try:
        h = u.split("/")[2]
    except Exception:
        h = "?"
    hosts[h] += 1
print("\n== hosts ==")
for h, n in hosts.most_common():
    print("  %4d  %s" % (n, h))
