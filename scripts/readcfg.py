import re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
d = open(r"recon\cfg_now.xml", encoding="utf-8", errors="replace").read()
for k in ["iot_token", "XYGJ_TOKEN", "iot_account", "XYGJ_TOKEN_EXPIRES", "accessToken", "LOGIN_REFRESH_TOKEN"]:
    m = re.search(r'name="' + re.escape(k) + r'"[^>]*>([^<]*)<', d)
    val = m.group(1) if m else "NOT FOUND"
    print(f"{k} = {val}")
