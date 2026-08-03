import json, sys, urllib.parse

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

har = json.load(open(r"203.195.93.61_2026_07_30_18_25_37.har", "r", encoding="utf-8", errors="replace"))
entries = har["log"]["entries"]

TARGET_HOSTS = ("api-xygj.189smarthome.com", "rest.189smarthome.com",
                "seopapi.189smarthome.com", "message-xygj.189smarthome.com",
                "zjmz.189smarthome.com", "marketapi.189smarthome.com")

def body_of(msg):
    pd = msg.get("postData") or {}
    if "text" in pd:
        return pd["text"]
    return ""

def resp_text(e):
    c = e["response"].get("content") or {}
    return c.get("text", "")

idx = 0
for e in entries:
    url = e["request"]["url"]
    host = url.split("/")[2]
    if not any(host.startswith(h) for h in TARGET_HOSTS):
        continue
    idx += 1
    req = e["request"]
    print("=" * 90)
    print("[%d] %s %s" % (idx, req["method"], url))
    # headers of interest
    for hh in req.get("headers", []):
        if hh["name"].lower() in ("authorization", "token", "accesstoken", "iot-token",
                                  "sign", "signature", "timestamp", "nonce", "appid",
                                  "content-type", "x-xygj-token", "cookie", "deviceid",
                                  "appkey", "ts", "ext"):
            v = hh["value"]
            if len(v) > 200: v = v[:200] + "...(%d)" % len(v)
            print("   H %s: %s" % (hh["name"], v))
    # query params
    qs = req.get("queryString") or []
    if qs:
        print("   Q:", {q["name"]: (q["value"][:120]) for q in qs})
    b = body_of(req)
    if b:
        if len(b) > 1500: b = b[:1500] + "...(%d)" % len(b)
        print("   BODY:", b)
    rt = resp_text(e)
    if rt:
        if len(rt) > 1200: rt = rt[:1200] + "...(%d)" % len(rt)
        print("   RESP:", rt)

print("\n\nTOTAL matched:", idx)
