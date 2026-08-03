import sys, time, frida, io

logf = open(r"recon\frida.log", "w", encoding="utf-8")
def w(*a):
    line = " ".join(str(x) for x in a)
    print(line)
    logf.write(line + "\n"); logf.flush()

def on_message(msg, data):
    if msg.get("type") == "send":
        w(msg["payload"])
    elif msg.get("type") == "error":
        w("[FRIDA-ERR]", msg.get("stack") or msg.get("description"))

def on_log(level, text):
    w(text)

dev = frida.get_usb_device()
pid = int(sys.argv[1]) if len(sys.argv) > 1 else None
name = "com.yueme.itv"
try:
    session = dev.attach(pid if pid else name)
    w("[*] attached to", pid or name)
except Exception as e:
    w("[*] attach failed:", e)
    sys.exit(1)

script_src = open(r"recon\hook.js", "r", encoding="utf-8").read()
script = session.create_script(script_src)
script.on("message", on_message)
try:
    script.set_log_handler(on_log)
except Exception:
    pass
script.load()
w("[*] script loaded; capturing... (do actions in the app now)")

t_end = time.time() + int(sys.argv[2] if len(sys.argv) > 2 else 180)
try:
    while time.time() < t_end:
        time.sleep(1)
except KeyboardInterrupt:
    pass
w("[*] done")
