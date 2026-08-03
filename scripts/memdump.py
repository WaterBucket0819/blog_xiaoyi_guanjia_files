import subprocess, sys, re, struct, os

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PID = sys.argv[1]
os.makedirs(r"recon\dex", exist_ok=True)

# parse maps
regions = []
with open(r"recon\maps.txt", "r", encoding="utf-8", errors="replace") as f:
    for line in f:
        m = re.match(r"^([0-9a-f]+)-([0-9a-f]+)\s+(\S{4})\s+\S+\s+\S+\s+\d+\s*(.*)$", line.strip())
        if not m:
            continue
        start = int(m.group(1), 16); end = int(m.group(2), 16)
        perm = m.group(3); path = m.group(4).strip()
        if perm[0] != 'r':
            continue
        size = end - start
        # exclude giant heap/framework/file-backed regions
        low = path.lower()
        if any(x in low for x in ["dalvik-main space", "large object space",
                                  "zygote space", "/dev/", ".art", ".oat", ".so",
                                  ".ttf", ".otf", ".apk", "boot", "linker",
                                  "[stack", "[vdso", "kgsl", "mali", "dmabuf",
                                  "grallocbuffer", "/system/", "/apex/", "/vendor/",
                                  "framework"]):
            continue
        if size > 64 * 1024 * 1024:
            continue
        regions.append((start, size, perm, path))

print("candidate regions:", len(regions), "total MB:",
      sum(r[1] for r in regions) / 1048576.0)

def read_mem(start, size):
    # read via dd bs=4096 (regions are page aligned)
    blocks = size // 4096
    if blocks == 0:
        return b""
    cmd = ["adb", "exec-out", "su", "-c",
           "dd if=/proc/%s/mem bs=4096 skip=%d count=%d 2>/dev/null" %
           (PID, start // 4096, blocks)]
    try:
        p = subprocess.run(cmd, capture_output=True, timeout=120)
        return p.stdout
    except Exception as e:
        return b""

DEXMAGIC = b"dex\n035\x00"
found = 0
big = bytearray()
region_bytes = []
for i, (start, size, perm, path) in enumerate(regions):
    data = read_mem(start, size)
    if not data:
        continue
    region_bytes.append((start, data))
    # scan for dex magic
    idx = 0
    while True:
        j = data.find(DEXMAGIC, idx)
        if j < 0:
            break
        # dex header: file_size at offset 32 (u32 LE)
        if j + 112 <= len(data):
            file_size = struct.unpack_from("<I", data, j + 32)[0]
            if 0x70 <= file_size <= 40 * 1024 * 1024:
                blob = data[j:j + file_size]
                if len(blob) == file_size:
                    fn = r"recon\dex\carved_%d_%x.dex" % (found, start + j)
                    open(fn, "wb").write(blob)
                    # check for our tokens
                    tok = b"encryptParam" in blob or b"chinatelecom" in blob or b"189smarthome" in blob
                    print("  DEX @region 0x%x +0x%x size=%d tokens=%s -> %s" %
                          (start, j, file_size, tok, fn))
                    found += 1
        idx = j + 8

print("carved dex count:", found)
