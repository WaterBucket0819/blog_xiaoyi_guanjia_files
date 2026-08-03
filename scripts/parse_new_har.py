import json, base64, sys
from Crypto.Cipher import AES
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
KEY = base64.b64decode("9h0PZugMiB7VUp5i59lbFQ==")
def dec(s):
    try:
        if all(c in "0123456789abcdefABCDEF" for c in s) and len(s)%2==0:
            ct=bytes.fromhex(s)
        else:
            ct=base64.b64decode(s)
        p=AES.new(KEY,AES.MODE_ECB).decrypt(ct); n=p[-1]
        if 1<=n<=16: p=p[:-n]
        return p.decode("utf-8","replace")
    except Exception as e:
        return "<dec err %s>"%e

har=json.load(open(r"recon\rest.189smarthome.com_2026_07_30_20_14_18.har","r",encoding="utf-8",errors="replace"))
ents=har["log"]["entries"]
print("entries:",len(ents))
for e in ents:
    url=e["request"]["url"]
    if "189smarthome" not in url: continue
    pd=(e["request"].get("postData") or {}).get("text","")
    if not pd: continue
    try: j=json.loads(pd)
    except: continue
    ep=j.get("encryptParam")
    path=url.split("openapi",1)[-1] if "openapi" in url else url.split("189smarthome.com",1)[-1]
    if ep:
        pt=dec(ep)
        # only show interesting (ctrl/set) or non-currentPower
        print("="*80)
        print("URL:", url.split("?")[0])
        print("REQ :", pt)
        # response
        rt=(e["response"].get("content") or {}).get("text","")
        try:
            rj=json.loads(rt); rep=rj.get("encryptParam")
            if rep: print("RESP:", dec(rep)[:300])
            elif rt: print("RESP(raw):", rt[:200])
        except: 
            if rt: print("RESP(raw):", rt[:200])
