import sys, time, frida

logf = open(r"recon\cap.log", "w", encoding="utf-8")
def w(*a):
    line = " ".join(str(x) for x in a)
    print(line, flush=True); logf.write(line + "\n"); logf.flush()

dev = frida.get_usb_device()
pkg = "com.yueme.itv"
dur = int(sys.argv[1]) if len(sys.argv) > 1 else 60

pid = dev.spawn([pkg])
w("[*] spawned", pid)
session = dev.attach(pid)
w("[*] attached (suspended)")
src = open(r"recon\bypass.js", "r", encoding="utf-8").read()
sc = session.create_script(src)
sc.on("message", lambda m, d: w("MSG", m.get("payload") if m.get("type") == "send" else m))
try: sc.set_log_handler(lambda l, t: w(t))
except Exception: pass
sc.load()
w("[*] bypass script loaded; resuming")
dev.resume(pid)
w("[*] resumed")

t0 = time.time()
while time.time() - t0 < dur:
    time.sleep(1)
    try:
        alive = pid in [p.pid for p in dev.enumerate_processes()]
    except Exception:
        alive = True
    if not alive:
        w("[*] DIED at t=%.1fs" % (time.time() - t0)); break
else:
    w("[*] survived %ds" % dur)
