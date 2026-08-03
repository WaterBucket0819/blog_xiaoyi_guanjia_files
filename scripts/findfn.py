import sys
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PATH = r"recon\libs\libmsclib.so"
TARGETS = ["sa54f3", "safd01", "sa61ed", "saf336", "sa71be", "sa8eee", "sae292", "sa94ad"]

f = open(PATH, "rb")
elf = ELFFile(f)

# gather section data with addresses
sections = []
for s in elf.iter_sections():
    if s['sh_addr'] != 0 and s['sh_size'] > 0 and s.data_size > 0:
        try:
            sections.append((s['sh_addr'], s['sh_addr'] + s.data_size, s.data(), s.name))
        except Exception:
            pass

def read_va(va, n):
    for a, b, d, nm in sections:
        if a <= va < b:
            off = va - a
            return d[off:off + n]
    return None

whole = open(PATH, "rb").read()

# find target string virtual addresses (they are in a string section)
def find_str_va(name):
    needle = (name + "\x00").encode()
    res = []
    for a, b, d, nm in sections:
        idx = 0
        while True:
            j = d.find(needle, idx)
            if j < 0: break
            res.append(a + j)
            idx = j + 1
    return res

# The JNINativeMethod table entries: [name_ptr(8), sig_ptr(8), fn_ptr(8)]
# In a PIE .so, these pointers are set by RELATIVE relocations: the stored value
# in .data may be 0 with addend in reloc. Let's parse RELA relocations to build
# a map: location_va -> resolved_va (addend).
reloc_map = {}
for s in elf.iter_sections():
    if s.header['sh_type'] in ('SHT_RELA', 'SHT_REL'):
        try:
            for r in s.iter_relocations():
                off = r['r_offset']
                add = r.entry.get('r_addend', 0)
                reloc_map[off] = add
        except Exception:
            pass
print("relocations:", len(reloc_map))

# Build reverse: for each target, find its string va; then find a reloc whose addend == string va (that's the name_ptr slot); fn ptr = that slot + 16.
for name in TARGETS:
    vas = find_str_va(name)
    found_fn = None
    for sva in vas:
        # find reloc slot pointing to sva
        for loc, add in reloc_map.items():
            if add == sva:
                fn_loc = loc + 16
                fn_va = reloc_map.get(fn_loc)
                if fn_va:
                    found_fn = fn_va
                    print("%s: str@0x%x  name_slot@0x%x  fn_va=0x%x" % (name, sva, loc, fn_va))
                    break
        if found_fn: break
    if not found_fn:
        print("%s: str vas=%s  (fn not resolved via reloc)" % (name, [hex(x) for x in vas]))
