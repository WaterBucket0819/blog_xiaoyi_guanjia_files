import base64
from Crypto.Cipher import AES
key = base64.b64decode("9h0PZugMiB7VUp5i59lbFQ==")
print("AES key len", len(key), "hex", key.hex())
cts = {
 "currentPower(b64)": ("b64","MmOJLsPUffOsTnehIPFnumoXicR/TNDCk0XOhbLZwvbuPiciBcckIGBzDdGtPSWeCSdS4j6kGjdVYk08Z0ycO6yJha6uW/d1IfbBpYXuOtYjzp6BxPuiAcX2RQaTgwyPQ4j5cm3Joz0g/1RXmEcHCQ=="),
 "ctrl(b64)": ("b64","UmV9tPrP8OKNxHnCSI/6F9Eh0HSxtIMneZ41yez00NwQz63Hup/xqAGDomtGyn9EZ/I0neamzgQX1+1Rn88dx6xPtqs0xCZr3OWF2+/ebmVHwj3mds8VdCZy/7L2tYHvWGUNeTZxAHEzJYfVTLSJVkwZjyb3MyAA4Ms4hfl7qHq/nacLQZbWcQpkgTNN/NQQ3/rn9x9dA7kGOiVoyF1gkIcLnx7wjHNLNGtXVIcIzYcuqnsF4PrzW1dFpU2gvgeK7OmA4kkEcvppiRcbtq1kew=="),
 "currentStatus_xygj(hex)": ("hex","8D9631B86EF26684FFB7D5B1B7684C4EA6787A98CD9675971C7E1DFAED870B94A696B782ADD3F0704257572B2026C37B"),
 "getBindableGw(hex)": ("hex","D98F3CF69B219AD833AFE956231EB092"),
}
def unpad(b):
    if not b: return b
    n=b[-1]
    if 1<=n<=16 and b[-n:]==bytes([n])*n: return b[:-n]
    return b
for name,(enc,s) in cts.items():
    ct = base64.b64decode(s) if enc=="b64" else bytes.fromhex(s)
    print("\n==", name, "len", len(ct))
    try:
        pt=unpad(AES.new(key,AES.MODE_ECB).decrypt(ct))
        print("  ECB:", pt[:200])
    except Exception as e: print("  ECB err",e)
    for ivname,iv in [("zero",b"\x00"*16),("key",key)]:
        try:
            pt=unpad(AES.new(key,AES.MODE_CBC,iv).decrypt(ct))
            print("  CBC/%s:"%ivname, pt[:200])
        except Exception as e: print("  CBC/%s err"%ivname,e)
