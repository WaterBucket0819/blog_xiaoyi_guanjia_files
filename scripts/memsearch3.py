import subprocess, sys, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PID = sys.argv[1]
pats = [b"appId=as34W6j0", b"appId=as34", b"AES/", b"appSecret=", b"&partnerId=",
        b"partnerId=507542", b"kES_AESKEY", b"PKCS", b"HmacSHA", b"&sequenceNo=",
        b"signature=", b"&appId="]

maps = subprocess.run(["adb","exec-out","su","-c","cat /proc/%s/maps"%PID],
                      capture_output=True).stdout.decode("utf-8","replace")
regions=[]
for line in maps.splitlines():
    m=re.match(r"^([0-9a-f]+)-([0-9a-f]+)\s+(\S{4})\s+\S+\s+\S+\s+\d+\s*(.*)$",line)
    if not m: continue
    s=int(m.group(1),16); e=int(m.group(2),16); perm=m.group(3); path=m.group(4).strip()
    if perm[0]!='r': continue
    low=path.lower()
    if 'libc_malloc' in low or path=='[heap]' or 'scudo' in low or path=='' or path.startswith('[anon:'):
        if (e-s)<=128*1024*1024:
            regions.append((s,e-s,path))

def read_mem(start,size):
    out=bytearray(); off=0; CH=16*1024*1024
    while off<size:
        n=min(CH,size-off)
        p=subprocess.run(["adb","exec-out","su","-c",
            "dd if=/proc/%s/mem bs=4096 skip=%d count=%d 2>/dev/null"%(PID,(start+off)//4096,n//4096)],
            capture_output=True)
        if not p.stdout: break
        out+=p.stdout; off+=len(p.stdout)
        if len(p.stdout)<n: break
    return bytes(out)

seen=set()
cnt=0
for (s,sz,path) in regions:
    data=read_mem(s,sz)
    if not data: continue
    for a in pats:
        idx=0
        while True:
            j=data.find(a,idx)
            if j<0: break
            ctx=data[max(0,j-64):j+len(a)+160]
            pr="".join(chr(c) if 32<=c<127 else "." for c in ctx)
            key=(a,pr[:60])
            if key not in seen:
                seen.add(key)
                print("<%s> %s"%(a.decode('latin1'),pr))
                cnt+=1
            idx=j+1
            if cnt>120: sys.exit(0)
print("done",cnt)
