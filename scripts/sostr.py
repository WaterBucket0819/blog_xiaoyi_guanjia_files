import re, sys, os, glob

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

def strings(path, minlen=5):
    out = []
    with open(path, "rb") as f:
        data = f.read()
    cur = bytearray()
    for b in data:
        if 32 <= b < 127:
            cur.append(b)
        else:
            if len(cur) >= minlen:
                out.append(cur.decode("ascii", "replace"))
            cur = bytearray()
    if len(cur) >= minlen:
        out.append(cur.decode("ascii", "replace"))
    return out

target = sys.argv[1]
kws = ["as34W6j0", "encryptParam", "partnerId", "signature", "sequenceNo",
       "appSecret", "appsecret", "secret", "access_token", "accessToken",
       "AES", "aes/", "AES/", "ECB", "CBC", "PKCS", "MD5", "md5",
       "189smarthome", "clife", "CLife", "openapi", "/rest/openapi",
       "partner", "AppSecret", "SecretKey", "secretKey", "IvParameter",
       "device/ctrl", "currentPower"]

allstr = strings(target)
print("total strings:", len(allstr), "in", target)
seen = set()
for s in allstr:
    for k in kws:
        if k in s:
            if s not in seen:
                seen.add(s)
                print("  [%-14s] %s" % (k, s[:180]))
            break
