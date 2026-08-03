import struct, sys, os, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

os.makedirs(r"recon\carved", exist_ok=True)
magics = [b"dex\n035\x00", b"dex\n036\x00", b"dex\n037\x00", b"dex\n038\x00", b"dex\n039\x00", b"cdex001\x00"]

for binf in glob.glob(r"recon\dexdata\region_*.bin"):
    data = open(binf, "rb").read()
    print("== %s size=%d ==" % (binf, len(data)))
    for magic in magics:
        idx = 0
        while True:
            j = data.find(magic, idx)
            if j < 0:
                break
            if j + 112 <= len(data):
                fsz = struct.unpack_from("<I", data, j + 32)[0]
                if 0x70 <= fsz <= 60 * 1024 * 1024 and j + fsz <= len(data):
                    blob = data[j:j + fsz]
                    hastok = (b"encryptParam" in blob) or (b"currentPower" in blob) or (b"189smarthome" in blob)
                    tag = magic[:7].decode().replace("\n", "_")
                    fn = r"recon\carved\dex_%x_%s%s.dex" % (j, tag, "_HIT" if hastok else "")
                    open(fn, "wb").write(blob)
                    if hastok:
                        print("  *** HIT carve @0x%x size=%d -> %s" % (j, fsz, os.path.basename(fn)))
            idx = j + 8
print("done")
for f in glob.glob(r"recon\carved\*_HIT.dex"):
    print("HIT FILE:", f, os.path.getsize(f))
