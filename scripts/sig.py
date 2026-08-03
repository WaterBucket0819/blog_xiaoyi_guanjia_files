import json, sys, hashlib, base64, itertools

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

har = json.load(open(r"203.195.93.61_2026_07_30_18_25_37.har", "r", encoding="utf-8", errors="replace"))
entries = har["log"]["entries"]

samples = []
for e in entries:
    url = e["request"]["url"]
    host = url.split("/")[2]
    if not (host.startswith("rest.189smarthome.com") or host.startswith("api-xygj.189smarthome.com")):
        continue
    pd = (e["request"].get("postData") or {}).get("text", "")
    if not pd:
        continue
    try:
        j = json.loads(pd)
    except Exception:
        continue
    if "signature" not in j or "encryptParam" not in j:
        continue
    samples.append((url, j))

print("signed samples:", len(samples))

# encryptParam encoding / block-size analysis
print("\n== encryptParam decode lengths ==")
seen_enc = set()
for url, j in samples[:6]:
    ep = j["encryptParam"]
    tag = url.split("189smarthome.com")[-1]
    enc_hex = all(c in "0123456789ABCDEFabcdef" for c in ep)
    if enc_hex:
        raw = bytes.fromhex(ep)
        kind = "HEX"
    else:
        raw = base64.b64decode(ep)
        kind = "B64"
    print("  %-45s %s len=%d (%%16=%d)" % (tag, kind, len(raw), len(raw) % 16))

# signature brute force
s = samples[0]
url, j = s
at = j.get("access_token", "")
ep = j["encryptParam"]
pid = j["partnerId"]
seq = j["sequenceNo"]
sig = j["signature"].lower()
ci = j.get("clientInfo", {})
appId = ci.get("appId", "")
trace = j.get("traceId", "")

print("\n== target sample ==")
print("  url:", url)
print("  access_token:", at)
print("  partnerId:", pid)
print("  sequenceNo:", seq)
print("  appId:", appId)
print("  signature:", sig)

# candidate secrets to try (unknown appSecret). Start with none/empty and known tokens.
secrets = ["", pid, appId, at,
           "as34W6j0", "507542b44f1511ea8f0a00ff52effd0b",
           appId + pid, pid + appId]

def md5(x):
    return hashlib.md5(x.encode("utf-8")).hexdigest()

# building blocks
blocks = {
    "at": at, "ep": ep, "pid": pid, "seq": seq, "appId": appId, "trace": trace,
}

# Try permutations of a few core fields with optional secret appended/prepended
core_sets = [
    ["at", "ep", "pid", "seq"],
    ["ep", "pid", "seq"],
    ["at", "ep", "seq"],
    ["ep", "seq"],
    ["at", "ep", "pid", "seq", "trace"],
    ["at", "seq", "ep", "pid"],
    ["pid", "seq", "ep", "at"],
]

found = []
for cs in core_sets:
    for perm in itertools.permutations(cs):
        base = "".join(blocks[k] for k in perm)
        for sec in secrets:
            for cand in (base + sec, sec + base, base):
                if md5(cand) == sig:
                    found.append((perm, sec))
# also sorted-by-key style (key=value&...) common in CN openapi
kvpairs = {"access_token": at, "encryptParam": ep, "partnerId": pid, "sequenceNo": seq}
for keys in itertools.permutations(kvpairs.keys()):
    qs = "&".join("%s=%s" % (k, kvpairs[k]) for k in keys)
    for sec in secrets:
        for cand in (qs, qs + "&key=" + sec if sec else qs, sec + qs, qs + sec):
            if md5(cand) == sig:
                found.append(("KV:" + "&".join(keys), sec))
# sorted alphabetical values concatenation
for sec in secrets:
    vals = sorted([at, ep, pid, seq])
    cand = "".join(vals) + sec
    if md5(cand) == sig:
        found.append(("SORTED_VALS", sec))

print("\n== signature formula matches ==")
if found:
    for f in found:
        print("  MATCH:", f)
else:
    print("  no simple MD5 formula matched (secret likely non-trivial / needs Frida)")
