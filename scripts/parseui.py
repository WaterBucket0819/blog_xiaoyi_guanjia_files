import re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
d = open(r"recon\ui.xml", "r", encoding="utf-8", errors="replace").read()
# find nodes with text and bounds
for m in re.finditer(r'text="([^"]*)"[^>]*?bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', d):
    t = m.group(1).strip()
    if not t:
        continue
    x1,y1,x2,y2 = map(int, m.groups()[1:])
    cx,cy=(x1+x2)//2,(y1+y2)//2
    print("(%4d,%4d)  %s"%(cx,cy,t[:30]))
