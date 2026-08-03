import re
lines = open(r"recon\maps.txt","r",encoding="utf-8",errors="replace").read().splitlines()
print("total lines:", len(lines))
print("first 3 raw:", repr(lines[0]), repr(lines[1]), repr(lines[2]))
pat = re.compile(r"^([0-9a-f]+)-([0-9a-f]+)\s+(\S{4})\s+\S+\s+\S+\s+(\d+)\s*(.*)$")
readable=0; anon=0; matched=0
from collections import Counter
names=Counter()
for ln in lines:
    m=pat.match(ln.strip())
    if not m: continue
    matched+=1
    perm=m.group(3); inode=m.group(4); path=m.group(5).strip()
    if perm[0]=='r':
        readable+=1
        if inode=='0':
            anon+=1
            key = path[:40] if path else "<empty-anon>"
            names[key]+=1
print("matched=%d readable=%d readable_anon=%d"%(matched,readable,anon))
print("top anon region names:")
for k,v in names.most_common(30):
    print("  %3d  %s"%(v,k))
