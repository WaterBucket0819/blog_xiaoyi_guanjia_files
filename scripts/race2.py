import sys, time, frida, json
dev = frida.get_usb_device()
pkg = "com.yueme.itv"
results = []
def on_message(m, d):
    if m.get("type") == "send":
        p = m["payload"]
        if p.get("tag") in ("KEYS", "SKS", "IV", "READY"):
            print("PAYLOAD", json.dumps(p, ensure_ascii=False), flush=True)
        results.append(p)
    elif m.get("type") == "error":
        print("ERR", m.get("description"), flush=True)

pid = dev.spawn([pkg])
print("[*] spawned", pid, flush=True)
session = dev.attach(pid)
sc = session.create_script(open(r"recon\bypass2.js", "r", encoding="utf-8").read())
sc.on("message", on_message)
sc.load()
print("[*] loaded, resuming", flush=True)
dev.resume(pid)
dur = int(sys.argv[1]) if len(sys.argv) > 1 else 15
t0 = time.time()
while time.time() - t0 < dur:
    time.sleep(0.1)
    if any(r.get("tag") == "KEYS" for r in results):
        print("[*] GOT KEYS at t=%.2f" % (time.time() - t0), flush=True)
        break
try:
    alive = pid in [p.pid for p in dev.enumerate_processes()]
    print("[*] alive:", alive, flush=True)
except Exception:
    pass
print("[*] end")
