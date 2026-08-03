import sys, time, frida, json
dev = frida.get_usb_device()
pkg = "com.yueme.itv"
results = []
def on_message(m, d):
    if m.get("type") == "send":
        p = m["payload"]
        print("PAYLOAD", json.dumps(p, ensure_ascii=False), flush=True)
        results.append(p)
    elif m.get("type") == "error":
        print("ERR", m.get("description"), flush=True)

pid = dev.spawn([pkg])
print("[*] spawned", pid, flush=True)
session = dev.attach(pid)
src = open(r"recon\race.js", "r", encoding="utf-8").read()
sc = session.create_script(src)
sc.on("message", on_message)
sc.load()
print("[*] loaded, resuming", flush=True)
dev.resume(pid)
t0 = time.time()
while time.time() - t0 < 6:
    time.sleep(0.1)
    if any(r.get("tag") == "KEYS" for r in results):
        print("[*] GOT KEYS", flush=True)
        break
print("[*] end")
