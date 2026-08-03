import sys, time, frida

logf = open(r"recon\frida_spawn.log", "w", encoding="utf-8")
def w(*a):
    line = " ".join(str(x) for x in a)
    print(line); logf.write(line + "\n"); logf.flush()

def on_message(msg, data):
    if msg.get("type") == "send":
        w(msg["payload"])
    elif msg.get("type") == "error":
        w("[FRIDA-ERR]", msg.get("stack") or msg.get("description"))

dev = frida.get_usb_device()
pkg = "com.yueme.itv"
try:
    pid = dev.spawn([pkg])
    w("[*] spawned pid", pid)
except Exception as e:
    w("[*] spawn failed:", e); sys.exit(1)

try:
    session = dev.attach(pid)
    w("[*] attached")
    src = open(r"recon\hook.js", "r", encoding="utf-8").read()
    script = session.create_script(src)
    script.on("message", on_message)
    try: script.set_log_handler(lambda l, t: w(t))
    except Exception: pass
    script.load()
    w("[*] script loaded, resuming")
    dev.resume(pid)
except Exception as e:
    w("[*] attach/load failed:", e)
    try: dev.resume(pid)
    except Exception: pass

# stay alive
t_end = time.time() + int(sys.argv[1] if len(sys.argv) > 1 else 60)
alive = True
while time.time() < t_end and alive:
    time.sleep(2)
    try:
        procs = [p.pid for p in dev.enumerate_processes()]
        alive = pid in procs
    except Exception:
        pass
w("[*] app alive at end:", alive)
