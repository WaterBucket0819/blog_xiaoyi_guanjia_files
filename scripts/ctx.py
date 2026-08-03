import re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
data = open(r"recon\dexdata\region_0_781790a000.bin", "rb").read()
print("region size", len(data))

def ctx(tok, span=80, maxhits=30):
    print("\n===== context around %r =====" % tok)
    idx = 0; hits = 0
    while hits < maxhits:
        j = data.find(tok, idx)
        if j < 0:
            break
        s = data[max(0, j - span):j + len(tok) + span]
        # printable rendering
        printable = "".join(chr(c) if 32 <= c < 127 else "." for c in s)
        print("[0x%x] %s" % (j, printable))
        idx = j + len(tok); hits += 1
    print("hits:", hits)

for t in (b"as34W6j0", b"appSecret", b"appsecret"):
    ctx(t)
