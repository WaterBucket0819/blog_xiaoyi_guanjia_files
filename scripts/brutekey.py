import base64
from Crypto.Cipher import AES

# all captured key strings
keystrs = {
 "kES_AESKEY":"3f8295aea11f5e312137901690cc426f",
 "Logic.appSecret21CN":"aa689479bcc510ebb46037aa0cb34b53",
 "appSecret21CN_1":"10b4549e923bcf44b26db7199627b47b",
 "SECRET_KEY":"Utdx10PfHnM5bUXc8Fg0QzshdRDuVz7N",
 "secret_key":"4NU75J4X5WXBPQXB",
 "APPID":"951b18a0d00049548b79a953e5837177",
 "APP_ID":"6AA6A41646E04ACF92B821CFEEA6E291",
 "APPKEY":"f3d50948e45c4ee7afc17a13564ff55",
 "sess_c726":"c726891696f85c40",
}
ivstrs = {
 "KJ_vector":"mqori0p7uxe56rxp",
 "sess_iv":"Zx8dG46ax3Mc8Mj2",
 "zero":"\x00"*16,
}

b64_cts = {
 "currentPower":"MmOJLsPUffOsTnehIPFnumoXicR/TNDCk0XOhbLZwvbuPiciBcckIGBzDdGtPSWeCSdS4j6kGjdVYk08Z0ycO6yJha6uW/d1IfbBpYXuOtYjzp6BxPuiAcX2RQaTgwyPQ4j5cm3Joz0g/1RXmEcHCQ==",
 "ctrl":"UmV9tPrP8OKNxHnCSI/6F9Eh0HSxtIMneZ41yez00NwQz63Hup/xqAGDomtGyn9EZ/I0neamzgQX1+1Rn88dx6xPtqs0xCZr3OWF2+/ebmVHwj3mds8VdCZy/7L2tYHvWGUNeTZxAHEzJYfVTLSJVkwZjyb3MyAA4Ms4hfl7qHq/nacLQZbWcQpkgTNN/NQQ3/rn9x9dA7kGOiVoyF1gkIcLnx7wjHNLNGtXVIcIzYcuqnsF4PrzW1dFpU2gvgeK7OmA4kkEcvppiRcbtq1kew==",
}
hex_cts = {
 "currentStatus_xygj":"8D9631B86EF26684FFB7D5B1B7684C4EA6787A98CD9675971C7E1DFAED870B94A696B782ADD3F0704257572B2026C37B",
 "getBindableGw_xygj":"D98F3CF69B219AD833AFE956231EB092",
}

def unpad(b):
    if not b: return b
    n=b[-1]
    if 1<=n<=16 and b[-n:]==bytes([n])*n: return b[:-n]
    return b
def looks_json(b):
    try: s=b.decode('utf-8')
    except: return False
    return sum(1 for c in s if 32<=ord(c)<127)>len(s)*0.9 and ('{' in s or '"' in s or ':' in s)

def keybytes(ks):
    return ks.encode() if len(ks) in (16,24,32) else None

hits=0
for kn,ks in keystrs.items():
    kb=keybytes(ks)
    if not kb: continue
    for ctn,ctb in list(b64_cts.items()):
        ct=base64.b64decode(ctb); test=[("b64",ct)]
        for src,ct in test:
            # ECB
            try:
                pt=unpad(AES.new(kb,AES.MODE_ECB).decrypt(ct))
                if looks_json(pt): print("HIT ECB key=%s ct=%s -> %s"%(kn,ctn,pt[:160])); hits+=1
            except: pass
            for ivn,ivs in ivstrs.items():
                ivb=ivs.encode() if len(ivs.encode())==16 else None
                if not ivb: continue
                try:
                    pt=unpad(AES.new(kb,AES.MODE_CBC,ivb).decrypt(ct))
                    if looks_json(pt): print("HIT CBC key=%s iv=%s ct=%s -> %s"%(kn,ivn,ctn,pt[:160])); hits+=1
                except: pass
            # IV = key[16:32]
            if len(ks)==32:
                ivb=ks[16:32].encode()
                try:
                    pt=unpad(AES.new(kb,AES.MODE_CBC,ivb).decrypt(ct))
                    if looks_json(pt): print("HIT CBC key=%s iv=key[16:32] ct=%s -> %s"%(kn,ctn,pt[:160])); hits+=1
                except: pass
    for ctn,cth in list(hex_cts.items()):
        ct=bytes.fromhex(cth)
        try:
            pt=unpad(AES.new(kb,AES.MODE_ECB).decrypt(ct))
            if looks_json(pt): print("HIT ECB key=%s ct=%s -> %s"%(kn,ctn,pt[:160])); hits+=1
        except: pass
        for ivn,ivs in ivstrs.items():
            ivb=ivs.encode() if len(ivs.encode())==16 else None
            if not ivb: continue
            try:
                pt=unpad(AES.new(kb,AES.MODE_CBC,ivb).decrypt(ct))
                if looks_json(pt): print("HIT CBC key=%s iv=%s ct=%s -> %s"%(kn,ivn,ctn,pt[:160])); hits+=1
            except: pass
        if len(ks)==32:
            ivb=ks[16:32].encode()
            try:
                pt=unpad(AES.new(kb,AES.MODE_CBC,ivb).decrypt(ct))
                if looks_json(pt): print("HIT CBC key=%s iv=key[16:32] ct=%s -> %s"%(kn,ctn,pt[:160])); hits+=1
            except: pass
print("total hits",hits)
