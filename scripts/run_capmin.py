import sys, time, json, subprocess, frida
def w(*a): print(*a, flush=True)
subprocess.run(["adb","forward","tcp:27042","tcp:27042"], capture_output=True)
results=[]
def on_msg(m,d):
    if m.get("type")=="send":
        p=m["payload"]; w("PAYLOAD", json.dumps(p,ensure_ascii=False)); results.append(p)
    elif m.get("type")=="error": w("ERR", m.get("description"))
mgr=frida.get_device_manager(); dev=mgr.add_remote_device("127.0.0.1:27042")
deadline=time.time()+30; session=None; cand=None
while time.time()<deadline and session is None:
    try:
        c=[p for p in dev.enumerate_processes() if p.name=="Gadget" or "yueme" in p.name]
        if c: cand=c[0]; session=dev.attach(cand.pid); w("[*] attached", cand.pid)
    except Exception: pass
    if session is None: time.sleep(0.15)
if session is None: w("no gadget"); sys.exit(1)
sc=session.create_script(open(r"recon\capmin.js","r",encoding="utf-8").read())
sc.on("message", on_msg)
try:
    sc.load(); w("[*] loaded")
except Exception as e:
    w("load failed:", e); sys.exit(1)
try: dev.resume(cand.pid)
except Exception: pass
dur=int(sys.argv[1]) if len(sys.argv)>1 else 8
t0=time.time()
while time.time()-t0<dur: time.sleep(0.1)
w("[*] end msgs", len(results))
