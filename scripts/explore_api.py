import base64, hashlib, json, time, uuid, urllib.request, ssl
from Crypto.Cipher import AES
AES_KEY   = base64.b64decode("9h0PZugMiB7VUp5i59lbFQ==")
PARTNERID = "507542b44f1511ea8f0a00ff52effd0b"
SECRET    = "7e3e825f4f1511ea8f0a00ff52effd0b"
ACCESS_TOKEN = "3b600bb740e6438cb0ea35e16d198c2f"
IOT_ACCOUNT  = "52307cba5e754a879e4238fce0a42d0e"
CLIENT_INFO = {"apn":"WIFI","appId":"as34W6j0","channel":"01A0012",
    "deviceId":"c1e6e67299b142479f9a9091a43c9e9d","osType":"Android 15",
    "protocolVer":"1.0.0","userAgent":"OnePlus-PGKM10","version":"6.11.4"}
def ci_json(): return json.dumps(CLIENT_INFO, separators=(",",":"), sort_keys=True, ensure_ascii=False)
def pad(b): n=16-(len(b)%16); return b+bytes([n])*n
def enc(pt): return base64.b64encode(AES.new(AES_KEY,AES.MODE_ECB).encrypt(pad(pt.encode()))).decode()
def dec(b64):
    p=AES.new(AES_KEY,AES.MODE_ECB).decrypt(base64.b64decode(b64)); n=p[-1]; return p[:-n] if 1<=n<=16 else p
_s=[1]
def seq(): x=time.strftime("%Y%m%d%H%M%S")+"%04d"%_s[0]; _s[0]+=1; return x
def build(inner):
    ep=enc(json.dumps(inner,separators=(",",":"),ensure_ascii=False)); s=seq(); tr=uuid.uuid4().hex
    sig=hashlib.md5((ACCESS_TOKEN+s+tr+ci_json()+ep+SECRET).encode()).hexdigest()
    return json.dumps({"access_token":ACCESS_TOKEN,"encryptParam":ep,"partnerId":PARTNERID,
        "sequenceNo":s,"signature":sig,"traceId":tr,"clientInfo":CLIENT_INFO},separators=(",",":"),ensure_ascii=False)
def post(url,body):
    req=urllib.request.Request(url,data=body.encode(),headers={"Content-Type":"application/json; charset=utf-8","User-Agent":"okhttp/4.9.1"})
    ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
    return urllib.request.urlopen(req,timeout=20,context=ctx).read().decode("utf-8","replace")

import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
DEV="00B0190002030210807182847897219369"
for path,inner in [
  ("3.0/device/info", {"deviceId":DEV,"iot_account":IOT_ACCOUNT}),
  ("1.0/device/getDelayTaskList", {"deviceId":DEV,"iot_account":IOT_ACCOUNT}),
]:
  url="https://rest.189smarthome.com:9030/rest/openapi/"+path
  try:
    r=post(url,build(inner)); j=json.loads(r)
    print("==",path,"error_code",j.get("error_code"),j.get("error_msg","")[:0])
    if j.get("encryptParam"): print("  ->",dec(j["encryptParam"]).decode("utf-8","replace")[:600])
    else: print("  raw:",r[:300])
  except Exception as e: print("==",path,"ERR",e)
