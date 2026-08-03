import sys, time, json, subprocess, frida

def w(*a): print(*a, flush=True)

# forward gadget port
subprocess.run(["adb","forward","tcp:27042","tcp:27042"], capture_output=True)

results=[]
def on_msg(m,d):
    if m.get("type")=="send":
        p=m["payload"]; w("PAYLOAD", json.dumps(p,ensure_ascii=False)); results.append(p)
    elif m.get("type")=="error":
        w("ERR", m.get("description"))

mgr=frida.get_device_manager()
dev=None
try:
    dev=mgr.add_remote_device("127.0.0.1:27042")
except Exception as e:
    w("add_remote_device:",e)

deadline=time.time()+ (int(sys.argv[1]) if len(sys.argv)>1 else 40)
session=None
while time.time()<deadline and session is None:
    try:
        procs=dev.enumerate_processes()
        names=[p.name for p in procs]
        cand=[p for p in procs if p.name=="Gadget" or "yueme" in p.name]
        if cand:
            w("[*] found gadget proc:", [(p.pid,p.name) for p in cand])
            session=dev.attach(cand[0].pid)
            w("[*] attached")
    except Exception as e:
        pass
    if session is None:
        time.sleep(0.2)

if session is None:
    w("[*] never found gadget"); sys.exit(1)

sc=session.create_script(open(r"recon\keydump.js","r",encoding="utf-8").read())
sc.on("message", on_msg)
sc.load()
w("[*] script loaded")
try:
    session.resume() if hasattr(session,'resume') else None
except Exception: pass
# gadget resume
try: dev.resume(cand[0].pid)
except Exception: pass

t0=time.time()
while time.time()-t0<15:
    time.sleep(0.1)
    if any(r.get("tag")=="KEYS" for r in results):
        w("[*] GOT KEYS"); break
w("[*] end")
