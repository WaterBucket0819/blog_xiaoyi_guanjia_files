import base64
from Crypto.Cipher import AES

# candidate keys/ivs captured
cands = [
    ("c726891696f85c40", "Zx8dG46ax3Mc8Mj2"),  # captured this session
]
# known ciphertexts from HAR
b64_cts = {
 "currentPower": "MmOJLsPUffOsTnehIPFnumoXicR/TNDCk0XOhbLZwvbuPiciBcckIGBzDdGtPSWeCSdS4j6kGjdVYk08Z0ycO6yJha6uW/d1IfbBpYXuOtYjzp6BxPuiAcX2RQaTgwyPQ4j5cm3Joz0g/1RXmEcHCQ==",
 "ctrl": "UmV9tPrP8OKNxHnCSI/6F9Eh0HSxtIMneZ41yez00NwQz63Hup/xqAGDomtGyn9EZ/I0neamzgQX1+1Rn88dx6xPtqs0xCZr3OWF2+/ebmVHwj3mds8VdCZy/7L2tYHvWGUNeTZxAHEzJYfVTLSJVkwZjyb3MyAA4Ms4hfl7qHq/nacLQZbWcQpkgTNN/NQQ3/rn9x9dA7kGOiVoyF1gkIcLnx7wjHNLNGtXVIcIzYcuqnsF4PrzW1dFpU2gvgeK7OmA4kkEcvppiRcbtq1kew==",
}
hex_cts = {
 "currentStatus(xygj)": "8D9631B86EF26684FFB7D5B1B7684C4EA6787A98CD9675971C7E1DFAED870B94A696B782ADD3F0704257572B2026C37B",
}

def unpad(b):
    if not b: return b
    n=b[-1]
    if 1<=n<=16 and b[-n:]==bytes([n])*n: return b[:-n]
    return b

def try_dec(ct, key, iv):
    outs=[]
    try:
        d=AES.new(key,AES.MODE_CBC,iv).decrypt(ct); outs.append(("CBC",unpad(d)))
    except Exception as e: pass
    try:
        d=AES.new(key,AES.MODE_ECB).decrypt(ct); outs.append(("ECB",unpad(d)))
    except Exception as e: pass
    return outs

for kstr,ivstr in cands:
    key=kstr.encode(); iv=ivstr.encode()
    print("=== key=%r iv=%r ==="%(kstr,ivstr))
    for name,b in b64_cts.items():
        ct=base64.b64decode(b)
        for mode,pt in try_dec(ct,key,iv):
            printable=all(9<=c<127 or c==10 for c in pt)
            print("  [%s %s] %s"%(name,mode, pt[:120] if printable else pt[:40].hex()+"...(binary)"))
    for name,b in hex_cts.items():
        ct=bytes.fromhex(b)
        for mode,pt in try_dec(ct,key,iv):
            printable=all(9<=c<127 or c==10 for c in pt)
            print("  [%s %s] %s"%(name,mode, pt[:120] if printable else pt[:40].hex()+"...(binary)"))
