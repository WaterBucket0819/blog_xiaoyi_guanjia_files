import hashlib, itertools, json
# api-xygj currentStatus HAR sample (no access_token/traceId, encryptParam is HEX)
ci = '{"apn":"WIFI","appId":"as34W6j0","channel":"01A0012","deviceId":"c1e6e67299b142479f9a9091a43c9e9d","osType":"Android 15","protocolVer":"1.0.0","userAgent":"OnePlus-PGKM10","version":"6.11.4"}'
ep = "8D9631B86EF26684FFB7D5B1B7684C4EA6787A98CD9675971C7E1DFAED870B94A696B782ADD3F0704257572B2026C37B"
partnerId="507542b44f1511ea8f0a00ff52effd0b"
seq="20260730182434301"
SECRET="7e3e825f4f1511ea8f0a00ff52effd0b"
expected="1b7efd99f5d6b1fc004a9b3f01984f65"

parts = {"seq":seq, "ci":ci, "ep":ep, "pid":partnerId, "sec":SECRET}
keys = list(parts.keys())
found=False
for r in range(2,6):
    for combo in itertools.permutations(keys, r):
        s = "".join(parts[k] for k in combo)
        if hashlib.md5(s.encode()).hexdigest()==expected:
            print("MATCH order:", combo); found=True
# also try with lowercase ep
epl=ep.lower()
parts2=dict(parts); parts2["ep"]=epl
for r in range(2,6):
    for combo in itertools.permutations(keys, r):
        s="".join(parts2[k] for k in combo)
        if hashlib.md5(s.encode()).hexdigest()==expected:
            print("MATCH (ep lower) order:", combo); found=True
if not found: print("no match")
