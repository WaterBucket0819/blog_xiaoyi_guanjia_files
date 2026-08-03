import subprocess, sys, re, struct
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PID = sys.argv[1]
anchors = [b"as34W6j0", b"507542b44f1511ea8f0a00ff52effd0b"]

maps = subprocess.run(["adb","exec-out","su","-c","cat /proc/%s/maps"%PID],
                      capture_output=True).stdout.decode("utf-8","replace")
regions=[]
libbase=None
for line in maps.splitlines():
    m=re.match(r"^([0-9a-f]+)-([0-9a-f]+)\s+(\S{4})\s+(\S+)\s+\S+\s+\d+\s*(.*)$",line)
    if not m: continue
    s=int(m.group(1),16); e=int(m.group(2),16); perm=m.group(3); path=m.group(5).strip()
    if 'libmsclib.so' in path and perm[0]=='r' and libbase is None:
        libbase=s - int(m.group(4),16)  # base = start - file_offset
    if perm[0]!='r': continue
    low=path.lower()
    if 'libc_malloc' in low or path=='[heap]' or 'anon:scudo' in low or path=='' or path.startswith('[anon:'):
        if (e-s) <= 128*1024*1024:
            regions.append((s,e-s,path))
print("libmsclib base ~0x%x  candidate regions=%d"%(libbase or 0,len(regions)))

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

hits=0
for (s,sz,path) in regions:
    data=read_mem(s,sz)
    if not data: continue
    for a in anchors:
        idx=0
        while True:
            j=data.find(a,idx)
            if j<0: break
            ctx=data[max(0,j-112):j+len(a)+160]
            pr="".join(chr(c) if 32<=c<127 else "." for c in ctx)
            print("[%s 0x%x+0x%x] %s"%(path,s,j,pr))
            hits+=1; idx=j+1
            if hits>150: sys.exit(0)
print("total hits",hits)
