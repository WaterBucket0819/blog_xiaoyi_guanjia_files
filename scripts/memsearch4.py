import subprocess, sys, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PID = sys.argv[1]
# standalone occurrences: anchor not immediately preceded/followed by JSON quote/backslash
anchors = [b"507542b44f1511ea8f0a00ff52effd0b", b"as34W6j0"]

maps = subprocess.run(["adb","exec-out","su","-c","cat /proc/%s/maps"%PID],
                      capture_output=True).stdout.decode("utf-8","replace")
regions=[]
for line in maps.splitlines():
    m=re.match(r"^([0-9a-f]+)-([0-9a-f]+)\s+(\S{4})\s+\S+\s+\S+\s+\d+\s*(.*)$",line)
    if not m: continue
    s=int(m.group(1),16); e=int(m.group(2),16); perm=m.group(3); path=m.group(4).strip()
    if perm[0]!='r': continue
    low=path.lower()
    if 'libc_malloc' in low or path=='[heap]' or 'scudo' in low or path.startswith('[anon:'):
        if (e-s)<=128*1024*1024: regions.append((s,e-s,path))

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

def hexdump(b, base):
    lines=[]
    for i in range(0,len(b),16):
        chunk=b[i:i+16]
        hx=" ".join("%02x"%c for c in chunk)
        asc="".join(chr(c) if 32<=c<127 else "." for c in chunk)
        lines.append("  %04x  %-47s  %s"%(i,hx,asc))
    return "\n".join(lines)

shown=0
for (s,sz,path) in regions:
    data=read_mem(s,sz)
    if not data: continue
    for a in anchors:
        idx=0
        while True:
            j=data.find(a,idx)
            if j<0: break
            idx=j+1
            before = data[j-1] if j>0 else 0
            after = data[j+len(a)] if j+len(a)<len(data) else 0
            # standalone: not inside JSON (prev char not '"' or '\\' or ':'), followed by NUL
            if before in (0x22,0x5c,0x3a) or after not in (0x00,):
                continue
            ctx=data[max(0,j-160):j+len(a)+96]
            print("== STANDALONE %s @ %s 0x%x+0x%x =="%(a.decode(),path,s,j))
            print(hexdump(ctx, s+j-160))
            print()
            shown+=1
            if shown>40: sys.exit(0)
print("standalone shown:",shown)
