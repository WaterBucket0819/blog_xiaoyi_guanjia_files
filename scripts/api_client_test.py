import base64, hashlib, json, time, uuid, urllib.request, ssl
from Crypto.Cipher import AES

AES_KEY   = base64.b64decode("9h0PZugMiB7VUp5i59lbFQ==")   # 16 bytes, AES-128-ECB/PKCS5
PARTNERID = "507542b44f1511ea8f0a00ff52effd0b"
SECRET    = "7e3e825f4f1511ea8f0a00ff52effd0b"
ACCESS_TOKEN = "c9795e6fad05423aaba68cfd6f080c87"   # iot_token from config.xml (may be expired)
IOT_ACCOUNT  = "52307cba5e754a879e4238fce0a42d0e"

# app clientInfo (must match what app sends; used in signature)
CLIENT_INFO = {
    "apn":"WIFI","appId":"as34W6j0","channel":"01A0012",
    "deviceId":"c1e6e67299b142479f9a9091a43c9e9d",
    "osType":"Android 15","protocolVer":"1.0.0",
    "userAgent":"OnePlus-PGKM10","version":"6.11.4",
}
def client_info_json():
    # TreeMap sorted keys, Gson-compact (no spaces), disableHtmlEscaping
    return json.dumps(CLIENT_INFO, separators=(",",":"), sort_keys=True, ensure_ascii=False)

def pkcs5_pad(b):
    n = 16 - (len(b) % 16); return b + bytes([n])*n
def aes_ecb_b64(plaintext):
    ct = AES.new(AES_KEY, AES.MODE_ECB).encrypt(pkcs5_pad(plaintext.encode("utf-8")))
    return base64.b64encode(ct).decode()
def aes_ecb_dec_b64(b64):
    pt = AES.new(AES_KEY, AES.MODE_ECB).decrypt(base64.b64decode(b64))
    n = pt[-1];  return pt[:-n] if 1<=n<=16 else pt

_seq = [1]
def gen_seq():
    s = time.strftime("%Y%m%d%H%M%S") + "%04d"%_seq[0]; _seq[0]+=1; return s
def gen_trace():
    return uuid.uuid4().hex

def build_request(inner_params_dict):
    encrypt_param = aes_ecb_b64(json.dumps(inner_params_dict, separators=(",",":"), ensure_ascii=False))
    seq = gen_seq(); trace = gen_trace()
    ci = client_info_json()
    sign_str = ACCESS_TOKEN + seq + trace + ci + encrypt_param + SECRET
    signature = hashlib.md5(sign_str.encode("utf-8")).hexdigest()
    body = {
        "access_token": ACCESS_TOKEN,
        "encryptParam": encrypt_param,
        "partnerId": PARTNERID,
        "sequenceNo": seq,
        "signature": signature,
        "traceId": trace,
        "clientInfo": CLIENT_INFO,
    }
    return json.dumps(body, separators=(",",":"), ensure_ascii=False)

def post(url, body):
    req = urllib.request.Request(url, data=body.encode("utf-8"),
        headers={"Content-Type":"application/json; charset=utf-8",
                 "User-Agent":"okhttp/4.9.1"})
    ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
    with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
        return r.read().decode("utf-8","replace")

# --- test currentPower for 卧室 plug ---
DEV_BEDROOM = "00B0190002030210807182847897219369"
inner = {"deviceId": DEV_BEDROOM, "iot_account": IOT_ACCOUNT}
url = "https://rest.189smarthome.com:9030/rest/openapi/1.0/device/currentPower"
body = build_request(inner)
print("REQUEST BODY:\n", body, "\n")
try:
    resp = post(url, body)
    print("RAW RESPONSE:\n", resp, "\n")
    j = json.loads(resp)
    if j.get("encryptParam"):
        print("DECRYPTED RESPONSE:\n", aes_ecb_dec_b64(j["encryptParam"]).decode("utf-8","replace"))
except Exception as e:
    print("POST error:", e)
