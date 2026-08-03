import zipfile, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
z = zipfile.ZipFile(r"recon\sec.jar")
data = z.read("classes.dex")
print("dex size", len(data), "magic", data[:8])
toks = [b"encryptParam", b"sequenceNo", b"189smarthome", b"partnerId",
        b"as34W6j0", b"currentPower", b"device/ctrl", b"chinatelecom",
        b"ijiami", b"jiagu", b"secneo", b"SecShell", b"smarthome",
        b"AES", b"appSecret", b"HmacSHA1", b"MD5", b"Cipher"]
for t in toks:
    print("  %-16s %d" % (t.decode(), data.count(t)))
