import subprocess, sys, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PID = sys.argv[1]
anchors = [b"as34W6j0", b"507542b44f1511ea8f0a00ff52effd0b"]

# read maps
maps = subprocess.run(["adb","exec-out","su","-c","cat /proc/%s/maps" % PID],
                      capture_output=True).stdout.decode("utf-8","replace")
regions=[]
for line in maps.splitlines():
    m=re.match(r"^([0-9a-f]+)-([0-9a-f]+)\s+(\S{4})",line)
    if not m: continue
    if m.group(3)[0]!='r': continue
    s=int(m.group(1),16); e=int(m.group(2),16)
    sz=e-s
    if sz> 200*1024*1024: continue
    regions.append((s,sz))

def read_mem(start,size):
    out=bytearray(); off=0; CH=8*1024*1024
    while off<size:
        n=min(CH,size-off)
        p=subprocess.run(["adb","exec-out","su","-c",
            "dd if=/proc/%s/mem bs=4096 skip=%d count=%d 2>/dev/null"%(PID,(start+off)//4096,n//4096)],
            capture_output=True)
        if not p.stdout: break
        out+=p.stdout; off+=len(p.stdout)
        if len(p.stdout)<n: break
    return bytes(out)

hits=0
for (s,sz) in regions:
    data=read_mem(s,sz)
    if not data: continue
    for a in anchors:
        idx=0
        while True:
            j=data.find(a,idx)
            if j<0: break
            ctx=data[max(0,j-96):j+len(a)+128]
            pr="".join(chr(c) if 32<=c<127 else "." for c in ctx)
            print("[0x%x +0x%x] %s"%(s,j,pr))
            hits+=1; idx=j+1
            if hits>200: sys.exit(0)
print("total hits",hits)
