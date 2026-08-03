import sys, time, frida
dev = frida.get_usb_device()
pkg = "com.yueme.itv"
mode = sys.argv[1] if len(sys.argv) > 1 else "hook"  # noattach | attachonly | hook
pid = dev.spawn([pkg])
print("[*] spawned", pid, "mode", mode, flush=True)
session = None
if mode in ("attachonly", "hook"):
    session = dev.attach(pid)
    print("[*] attached", flush=True)
if mode == "hook":
    src = open(r"recon\hook.js", "r", encoding="utf-8").read()
    sc = session.create_script(src)
    sc.on("message", lambda m, d: print("MSG", m.get("payload") or m, flush=True))
    try: sc.set_log_handler(lambda l, t: print(t, flush=True))
    except Exception: pass
    sc.load()
    print("[*] loaded", flush=True)
dev.resume(pid)
print("[*] resumed", flush=True)
t0 = time.time()
while time.time() - t0 < 30:
    time.sleep(1)
    alive = pid in [p.pid for p in dev.enumerate_processes()]
    if not alive:
        print("[*] DIED at t=%.1fs" % (time.time() - t0), flush=True)
        break
else:
    print("[*] survived 30s", flush=True)
