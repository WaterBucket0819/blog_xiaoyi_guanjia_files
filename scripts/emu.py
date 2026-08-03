import sys, struct
from elftools.elf.elffile import ELFFile
from unicorn import *
from unicorn.arm64_const import *

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PATH = r"recon\libs\libmsclib.so"

TARGETS = {
    "sa54f3(AESKEY)":  0xf5290,
    "safd01(IV)":      0xf547c,
    "sa61ed(PARTNERID)": 0xf68fc,
    "saf336(PARTNERSECRET)": 0xf65c8,
    "sa71be(APPID)":   0xf8e24,
    "sa8eee(appid21CN)": 0xf70ac,
    "sae292(appSecret21CN_1)": 0xf6b8c,
    "sa94ad(appSecret21CN_2)": 0xf6a44,
}

elf = ELFFile(open(PATH, "rb"))
raw = open(PATH, "rb").read()

# ---- memory layout ----
PAGE = 0x1000
def align_down(x): return x & ~(PAGE - 1)
def align_up(x): return (x + PAGE - 1) & ~(PAGE - 1)

uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)

# map LOAD segments
load_segs = []
max_va = 0
for seg in elf.iter_segments():
    if seg['p_type'] == 'PT_LOAD':
        va = seg['p_vaddr']; msz = seg['p_memsz']; fsz = seg['p_filesz']; off = seg['p_offset']
        load_segs.append((va, msz, fsz, off))
        max_va = max(max_va, va + msz)

base = 0
img_start = align_down(min(s[0] for s in load_segs))
img_end = align_up(max_va)
uc.mem_map(img_start, img_end - img_start)
for va, msz, fsz, off in load_segs:
    uc.mem_write(va, raw[off:off + fsz])

# ---- relocations ----
symtab = None
for s in elf.iter_sections():
    if s.name == '.dynsym':
        symtab = s
def sym_name(i):
    try: return symtab.get_symbol(i).name
    except Exception: return ""
def sym_value(i):
    try: return symtab.get_symbol(i)['st_value']
    except Exception: return 0

# stub area for imported functions
STUB_BASE = 0x90000000
uc.mem_map(STUB_BASE, 0x10000)
import_stubs = {}   # addr -> name
next_stub = [STUB_BASE]
def stub_for(name):
    a = next_stub[0]; next_stub[0] += 8
    import_stubs[a] = name
    return a

R_AARCH64_ABS64 = 257
R_AARCH64_GLOB_DAT = 1025
R_AARCH64_JUMP_SLOT = 1026
R_AARCH64_RELATIVE = 1027

for s in elf.iter_sections():
    if s.header['sh_type'] not in ('SHT_RELA',):
        continue
    for r in s.iter_relocations():
        off = r['r_offset']; typ = r['r_info_type']; add = r.entry.get('r_addend', 0)
        symi = r['r_info_sym']
        if typ == R_AARCH64_RELATIVE:
            uc.mem_write(off, struct.pack("<Q", base + add))
        elif typ in (R_AARCH64_GLOB_DAT, R_AARCH64_JUMP_SLOT, R_AARCH64_ABS64):
            nm = sym_name(symi); val = sym_value(symi)
            if val != 0:
                uc.mem_write(off, struct.pack("<Q", base + val + add))
            else:
                uc.mem_write(off, struct.pack("<Q", stub_for(nm)))

# ---- stack, heap, scratch ----
STACK = 0xb0000000; STACK_SZ = 0x200000
uc.mem_map(STACK, STACK_SZ)
uc.reg_write(UC_ARM64_REG_SP, STACK + STACK_SZ - 0x1000)

HEAP = 0xc0000000; HEAP_SZ = 0x400000
uc.mem_map(HEAP, HEAP_SZ)
heap_ptr = [HEAP]
def halloc(n):
    n = (n + 15) & ~15
    p = heap_ptr[0]; heap_ptr[0] += n
    return p

SCRATCH = 0xd0000000
uc.mem_map(SCRATCH, 0x10000)
uc.reg_write(UC_ARM64_REG_TPIDR_EL0, SCRATCH)   # canary base; [x+0x28] readable

# ---- fake JNIEnv ----
JNI_TABLE = 0xe0000000
uc.mem_map(JNI_TABLE, 0x10000)
env_ptr = JNI_TABLE            # JNIEnv* (points to table)
table = JNI_TABLE + 0x1000
uc.mem_write(env_ptr, struct.pack("<Q", table))
# fill 300 slots each -> unique jni stub
JNI_STUB = 0xe0002000
for i in range(300):
    uc.mem_write(table + i * 8, struct.pack("<Q", JNI_STUB + i * 8))

captured = {"buf": None, "len": None}

def do_ret(uc):
    lr = uc.reg_read(UC_ARM64_REG_LR)
    uc.reg_write(UC_ARM64_REG_PC, lr)

def hook_code(uc, address, size, user):
    # import libc stubs
    if address in import_stubs:
        nm = import_stubs[address]
        trace["imports"].append(nm)
        x0 = uc.reg_read(UC_ARM64_REG_X0); x1 = uc.reg_read(UC_ARM64_REG_X1)
        x2 = uc.reg_read(UC_ARM64_REG_X2)
        if nm in ("malloc", "_Znwm", "_Znam", "calloc"):
            n = x0 if nm != "calloc" else x0 * x1
            uc.reg_write(UC_ARM64_REG_X0, halloc(max(n, 16)))
        elif nm in ("free", "_ZdlPv", "_ZdaPv", "__cxa_atexit", "__cxa_guard_acquire"):
            uc.reg_write(UC_ARM64_REG_X0, 1 if "acquire" in nm else 0)
        elif nm in ("__cxa_guard_release", "__cxa_guard_abort"):
            uc.reg_write(UC_ARM64_REG_X0, 0)
        elif nm == "memcpy" or nm == "memmove" or nm == "__memcpy_chk" or nm == "__memmove_chk":
            data = uc.mem_read(x1, x2); uc.mem_write(x0, bytes(data))
            uc.reg_write(UC_ARM64_REG_X0, x0)
        elif nm == "memset" or nm == "__memset_chk":
            uc.mem_write(x0, bytes([x1 & 0xff]) * x2); uc.reg_write(UC_ARM64_REG_X0, x0)
        elif nm == "strlen":
            n = 0
            while uc.mem_read(x0 + n, 1) != b"\x00": n += 1
            uc.reg_write(UC_ARM64_REG_X0, n)
        elif nm in ("strcpy", "__strcpy_chk"):
            n = 0
            while True:
                b = uc.mem_read(x1 + n, 1); uc.mem_write(x0 + n, bytes(b)); 
                if b == b"\x00": break
                n += 1
            uc.reg_write(UC_ARM64_REG_X0, x0)
        elif nm == "pthread_mutex_lock" or nm == "pthread_mutex_unlock" or nm == "pthread_once":
            uc.reg_write(UC_ARM64_REG_X0, 0)
        elif nm == "__stack_chk_fail":
            print("  [stack_chk_fail] halting"); uc.emu_stop()
        else:
            # generic: return 0, log
            uc.reg_write(UC_ARM64_REG_X0, 0)
        do_ret(uc)
        return
    # JNI stubs
    if 0xe0002000 <= address < 0xe0002000 + 300 * 8:
        idx = (address - 0xe0002000) // 8
        x0 = uc.reg_read(UC_ARM64_REG_X0); x1 = uc.reg_read(UC_ARM64_REG_X1)
        x2 = uc.reg_read(UC_ARM64_REG_X2); x3 = uc.reg_read(UC_ARM64_REG_X3)
        x4 = uc.reg_read(UC_ARM64_REG_X4)
        if idx == 176:  # NewByteArray(env,len)
            uc.reg_write(UC_ARM64_REG_X0, 0x11110000 | (x1 & 0xffff))
        elif idx == 208:  # SetByteArrayRegion(env,arr,start,len,buf)
            captured["len"] = x3; captured["buf"] = x4
            uc.emu_stop()
        else:
            uc.reg_write(UC_ARM64_REG_X0, 0)
        do_ret(uc)
        return

uc.hook_add(UC_HOOK_CODE, hook_code)

trace = {"imports": [], "unmapped": []}
def hook_unmapped(uc, access, address, size, value, user):
    pc = uc.reg_read(UC_ARM64_REG_PC)
    trace["unmapped"].append((pc, access, address))
    print("  [UNMAPPED] pc=0x%x access=%d addr=0x%x size=%d" % (pc, access, address, size))
    return False
uc.hook_add(UC_HOOK_MEM_READ_UNMAPPED | UC_HOOK_MEM_WRITE_UNMAPPED | UC_HOOK_MEM_FETCH_UNMAPPED, hook_unmapped)

_orig_import_log = import_stubs

def run(name, addr):
    captured["buf"] = None; captured["len"] = None
    heap_ptr[0] = HEAP
    uc.reg_write(UC_ARM64_REG_X0, env_ptr)   # JNIEnv*
    uc.reg_write(UC_ARM64_REG_X1, 0)         # jclass
    uc.reg_write(UC_ARM64_REG_SP, STACK + STACK_SZ - 0x1000)
    RETMAGIC = 0xdeadf000
    uc.reg_write(UC_ARM64_REG_LR, RETMAGIC)
    try:
        uc.emu_start(addr, RETMAGIC, timeout=0, count=2000000)
    except UcError as e:
        pc = uc.reg_read(UC_ARM64_REG_PC)
        print("  [UcError] %s at pc=0x%x" % (e, pc))
    if captured["buf"] is not None:
        data = bytes(uc.mem_read(captured["buf"], captured["len"]))
        printable = "".join(chr(c) if 32 <= c < 127 else "." for c in data)
        print("%-26s len=%-3d  hex=%s" % (name, captured["len"], data.hex()))
        print("%-26s               ascii=%s" % ("", printable))
    else:
        print("%-26s  <no capture>  imports=%s unmapped=%d" % (name, trace["imports"][:20], len(trace["unmapped"])))
    trace["imports"] = []; trace["unmapped"] = []

for name, addr in TARGETS.items():
    run(name, addr)
