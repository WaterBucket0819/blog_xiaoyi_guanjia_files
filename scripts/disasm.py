import sys
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PATH = r"recon\libs\libmsclib.so"
fnva = int(sys.argv[1], 16)
count = int(sys.argv[2]) if len(sys.argv) > 2 else 80

elf = ELFFile(open(PATH, "rb"))
secs = []
for s in elf.iter_sections():
    if s['sh_addr'] and s.data_size:
        secs.append((s['sh_addr'], s['sh_addr'] + s.data_size, s.data()))
def read_va(va, n):
    for a, b, d in secs:
        if a <= va < b:
            return d[va - a: va - a + n]
    return None
code = read_va(fnva, count * 4)
md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
for ins in md.disasm(code, fnva):
    print("0x%x:\t%s\t%s" % (ins.address, ins.mnemonic, ins.op_str))
    if ins.mnemonic == 'ret':
        break
