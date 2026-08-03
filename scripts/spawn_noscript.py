import sys, time, frida
dev = frida.get_usb_device()
pkg = "com.yueme.itv"
pid = dev.spawn([pkg])
print("[*] spawned", pid)
dev.resume(pid)
for i in range(15):
    time.sleep(2)
    alive = pid in [p.pid for p in dev.enumerate_processes()]
    print("t=%ds alive=%s" % ((i+1)*2, alive))
    if not alive:
        break
