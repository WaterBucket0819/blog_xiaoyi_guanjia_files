import urllib.request, ssl, os, time

def dl(url, out):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for a in range(5):
        try:
            with urllib.request.urlopen(req, timeout=120, context=ssl.create_default_context()) as r:
                data = r.read()
            open(out, "wb").write(data)
            print("OK", out, len(data))
            return True
        except Exception as e:
            print("try%d fail %s" % (a + 1, e)); time.sleep(3)
    return False

os.makedirs(r"recon\tools", exist_ok=True)
# Temurin JRE 17 Windows x64 (zip)
dl("https://github.com/adoptium/temurin17-binaries/releases/download/jdk-17.0.12%2B7/OpenJDK17U-jre_x64_windows_hotspot_17.0.12_7.zip",
   r"recon\tools\jre.zip")
# jadx 1.5.0
dl("https://github.com/skylot/jadx/releases/download/v1.5.0/jadx-1.5.0.zip",
   r"recon\tools\jadx.zip")
