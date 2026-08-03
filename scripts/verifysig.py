import hashlib, json
accessToken="3b600bb740e6438cb0ea35e16d198c2f"
sequenceNo="202607301824540008"
traceId="1a702c10ef9345e3a261317bfa34a4d2"
encryptParam="UmV9tPrP8OKNxHnCSI/6F9Eh0HSxtIMneZ41yez00NwQz63Hup/xqAGDomtGyn9EZ/I0neamzgQX1+1Rn88dx6xPtqs0xCZr3OWF2+/ebmVHwj3mds8VdCZy/7L2tYHvWGUNeTZxAHEzJYfVTLSJVkwZjyb3MyAA4Ms4hfl7qHq/nacLQZbWcQpkgTNN/NQQ3/rn9x9dA7kGOiVoyF1gkIcLnx7wjHNLNGtXVIcIzYcuqnsF4PrzW1dFpU2gvgeK7OmA4kkEcvppiRcbtq1kew=="
PARTNERSECRET="7e3e825f4f1511ea8f0a00ff52effd0b"
expected="0d3c7c8d0c67d9c74e94311b4ea01113"

# clientInfo TreeMap sorted; Gson disableHtmlEscaping
ci_sorted = '{"apn":"WIFI","appId":"as34W6j0","channel":"01A0012","deviceId":"c1e6e67299b142479f9a9091a43c9e9d","osType":"Android 15","protocolVer":"1.0.0","userAgent":"OnePlus-PGKM10","version":"6.11.4"}'

signStr = accessToken + sequenceNo + traceId + ci_sorted + encryptParam + PARTNERSECRET
sig = hashlib.md5(signStr.encode()).hexdigest()
print("computed:", sig)
print("expected:", expected)
print("MATCH!" if sig==expected else "no match")
