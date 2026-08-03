import urllib.request, gzip, os, time, ssl

url = "https://github.com/Ylarod/Florida/releases/download/16.7.19/florida-server-16.7.19-android-arm64.gz"
out_gz = r"recon\florida.gz"
out = r"recon\florida-server"

ctx = ssl.create_default_context()
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})

last = None
for attempt in range(5):
    try:
        with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
            data = r.read()
        open(out_gz, "wb").write(data)
        print("downloaded gz", len(data))
        raw = gzip.decompress(data)
        open(out, "wb").write(raw)
        print("decompressed", len(raw))
        break
    except Exception as e:
        last = e
        print("attempt %d failed: %s" % (attempt + 1, e))
        time.sleep(3)
else:
    print("ALL FAILED:", last)
