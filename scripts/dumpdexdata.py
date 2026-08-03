import subprocess, sys, struct, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PID = "26019"
os.makedirs(r"recon\dexdata", exist_ok=True)

# (start, end) hex ranges of [anon:dalvik-DEX data]
ranges = [
    (0x781790a000, 0x781c073000),
    (0x7826621000, 0x782b200000),
    (0x78cd47a000, 0x78cd535000),
]

def read_mem(start, size):
    out = bytearray()
    CH = 8 * 1024 * 1024
    off = 0
    while off < size:
        n = min(CH, size - off)
        cmd = ["adb", "exec-out", "su", "-c",
               "dd if=/proc/%s/mem bs=4096 skip=%d count=%d 2>/dev/null" %
               (PID, (start + off) // 4096, n // 4096)]
        p = subprocess.run(cmd, capture_output=True, timeout=300)
        if not p.stdout:
            break
        out += p.stdout
        off += len(p.stdout)
        if len(p.stdout) < n:
            break
    return bytes(out)

for k, (s, e) in enumerate(ranges):
    size = e - s
    print("dumping range %d 0x%x size=%.1fMB" % (k, s, size / 1048576.0), flush=True)
    data = read_mem(s, size)
    raw = r"recon\dexdata\region_%d_%x.bin" % (k, s)
    open(raw, "wb").write(data)
    print("  got %d bytes" % len(data))
    for tok in (b"encryptParam", b"chinatelecom", b"189smarthome", b"appSecret", b"as34W6j0"):
        c = data.count(tok)
        if c:
            print("  TOKEN %s x%d" % (tok.decode(), c))
    # carve standard dex + compact dex
    for magic in (b"dex\n035\x00", b"dex\n036\x00", b"dex\n037\x00",
                  b"dex\n038\x00", b"dex\n039\x00", b"cdex001\x00"):
        idx = 0
        while True:
            j = data.find(magic, idx)
            if j < 0:
                break
            if j + 112 <= len(data):
                fsz = struct.unpack_from("<I", data, j + 32)[0]
                if 0x70 <= fsz <= 60 * 1024 * 1024 and j + fsz <= len(data):
                    blob = data[j:j + fsz]
                    tok = b"encryptParam" in blob or b"chinatelecom" in blob
                    fn = r"recon\dexdata\carved_%d_%x_%s.dex" % (k, s + j, magic[:7].decode().strip())
                    open(fn, "wb").write(blob)
                    print("  CARVE %s @0x%x size=%d tok=%s -> %s" %
                          (magic[:7], s + j, fsz, tok, os.path.basename(fn)))
            idx = j + 8
