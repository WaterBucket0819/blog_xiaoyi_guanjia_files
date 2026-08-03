import urllib.request, ssl, time, os
url="https://github.com/lico-n/ZygiskFrida/releases/download/v1.9.0/ZygiskFrida-v1.9.0-release.zip"
out=r"recon\ZygiskFrida.zip"
req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
for a in range(6):
    try:
        with urllib.request.urlopen(req,timeout=120,context=ssl.create_default_context()) as r:
            d=r.read()
        open(out,"wb").write(d)
        print("OK",len(d),out)
        break
    except Exception as e:
        print("try%d fail %s"%(a+1,e)); time.sleep(3)
