'use strict';

// ---------- native anti-anti-debug ----------
function hookLibcNoop(name) {
    try {
        var p = Module.findExportByName('libc.so', name);
        if (p) {
            Interceptor.replace(p, new NativeCallback(function () {
                console.log('[BLOCK] libc ' + name + ' suppressed');
                return 0;
            }, 'int', []));
            console.log('[AAD] replaced libc ' + name);
        }
    } catch (e) { console.log('AAD ' + name + ' err ' + e); }
}

try {
    // ptrace -> 0
    var pt = Module.findExportByName('libc.so', 'ptrace');
    if (pt) {
        Interceptor.replace(pt, new NativeCallback(function () { return 0; }, 'long', ['int', 'int', 'pointer', 'pointer']));
        console.log('[AAD] ptrace neutralized');
    }
} catch (e) { console.log('ptrace err ' + e); }

['exit', '_exit', 'abort'].forEach(hookLibcNoop);

// block exit via libc syscall() wrapper: __NR_exit=93, __NR_exit_group=94 (arm64)
try {
    var scp = Module.findExportByName('libc.so', 'syscall');
    if (scp) {
        var scf = new NativeFunction(scp, 'long', ['long', 'long', 'long', 'long', 'long', 'long', 'long']);
        Interceptor.replace(scp, new NativeCallback(function (n, a, b, c, d, e, f) {
            var nn = n.toInt32();
            if (nn === 93 || nn === 94) { console.log('[BLOCK] syscall exit(_group) n=' + nn); return 0; }
            if (nn === 129 || nn === 130) {
                var si = (nn === 129) ? c.toInt32() : b.toInt32();
                if (si === 9 || si === 6 || si === 15) { console.log('[BLOCK] syscall tgkill sig=' + si); return 0; }
            }
            return scf(n, a, b, c, d, e, f);
        }, 'long', ['long', 'long', 'long', 'long', 'long', 'long', 'long']));
        console.log('[AAD] syscall exit blocker installed');
    }
} catch (e) { console.log('syscall hook err ' + e); }

// spoof TracerPid at read()/pread level (parsers using read)
['read', 'pread', 'pread64'].forEach(function (fn) {
    try {
        var p = Module.findExportByName('libc.so', fn);
        if (!p) return;
        Interceptor.attach(p, {
            onEnter: function (args) { this.buf = args[1]; this.cnt = args[2].toInt32(); },
            onLeave: function (ret) {
                try {
                    var n = ret.toInt32();
                    if (n <= 0 || !this.buf) return;
                    var s = this.buf.readUtf8String(n);
                    if (s && s.indexOf('TracerPid:') >= 0) {
                        var ns = s.replace(/TracerPid:\s*\d+/, 'TracerPid:\t0');
                        this.buf.writeUtf8String(ns);
                    }
                } catch (e) {}
            }
        });
    } catch (e) {}
});

// kill/raise/pthread_kill: only block self-directed lethal signals
try {
    var killp = Module.findExportByName('libc.so', 'kill');
    if (killp) {
        var killf = new NativeFunction(killp, 'int', ['int', 'int']);
        Interceptor.replace(killp, new NativeCallback(function (pid, sig) {
            if (sig === 9 || sig === 6 || sig === 15) {
                console.log('[BLOCK] kill(' + pid + ',' + sig + ') suppressed');
                return 0;
            }
            return killf(pid, sig);
        }, 'int', ['int', 'int']));
    }
} catch (e) {}

// spoof TracerPid when reading /proc/self/status
function hookStatusReader() {
    ['fgets'].forEach(function (fn) {
        var p = Module.findExportByName('libc.so', fn);
        if (!p) return;
        Interceptor.attach(p, {
            onLeave: function (retval) {
                try {
                    if (retval.isNull()) return;
                    var s = retval.readUtf8String();
                    if (s && s.indexOf('TracerPid:') >= 0) {
                        retval.writeUtf8String('TracerPid:\t0\n');
                    }
                } catch (e) {}
            }
        });
    });
}
try { hookStatusReader(); } catch (e) {}

// ---------- Java layer ----------
function b64(b) { var B = Java.use('android.util.Base64'); return B.encodeToString(b, 2); }
function hex(b) { var s = ''; for (var i = 0; i < b.length; i++) { s += ('0' + (b[i] & 0xff).toString(16)).slice(-2); } return s; }
function toStr(b) { try { return Java.use('java.lang.String').$new(b, 'UTF-8'); } catch (e) { return '<bin>'; } }

Java.perform(function () {
    console.log('[*] java hooks installing');

    // block java-level suicide
    try {
        var Sys = Java.use('java.lang.System');
        Sys.exit.implementation = function (c) { console.log('[BLOCK] System.exit(' + c + ')'); };
    } catch (e) {}
    try {
        var Rt = Java.use('java.lang.Runtime');
        Rt.exit.implementation = function (c) { console.log('[BLOCK] Runtime.exit(' + c + ')'); };
        Rt.halt.implementation = function (c) { console.log('[BLOCK] Runtime.halt(' + c + ')'); };
    } catch (e) {}
    try {
        var Proc = Java.use('android.os.Process');
        Proc.killProcess.implementation = function (p) { console.log('[BLOCK] Process.killProcess(' + p + ')'); };
    } catch (e) {}

    // crypto capture
    try {
        var SKS = Java.use('javax.crypto.spec.SecretKeySpec');
        SKS.$init.overload('[B', 'java.lang.String').implementation = function (k, a) {
            try { console.log('[KEY] alg=' + a + ' len=' + k.length + ' hex=' + hex(k) + ' str=' + toStr(k)); } catch (e) {}
            return this.$init(k, a);
        };
    } catch (e) { console.log('SKS ' + e); }
    try {
        var IPS = Java.use('javax.crypto.spec.IvParameterSpec');
        IPS.$init.overload('[B').implementation = function (iv) {
            try { console.log('[IV] len=' + iv.length + ' hex=' + hex(iv) + ' str=' + toStr(iv)); } catch (e) {}
            return this.$init(iv);
        };
    } catch (e) {}
    try {
        var Cipher = Java.use('javax.crypto.Cipher');
        var df = Cipher.doFinal.overload('[B');
        df.implementation = function (inp) {
            var out = df.call(this, inp);
            try {
                var alg = this.getAlgorithm();
                if (alg && alg.toUpperCase().indexOf('AES') >= 0) {
                    console.log('[CIPHER ' + alg + '] in=' + toStr(inp) + ' | inB64=' + b64(inp) + ' | outB64=' + b64(out));
                }
            } catch (e) {}
            return out;
        };
    } catch (e) { console.log('Cipher ' + e); }
    try {
        var MD = Java.use('java.security.MessageDigest');
        MD.digest.overload('[B').implementation = function (d) {
            var r = this.digest(d);
            try {
                if (this.getAlgorithm().toUpperCase().indexOf('MD5') >= 0) {
                    var s = toStr(d);
                    if (s && (s.indexOf('partnerId') >= 0 || s.indexOf('sequenceNo') >= 0 || s.length > 40))
                        console.log('[MD5-IN] ' + s + '  => ' + hex(r));
                }
            } catch (e) {}
            return r;
        };
    } catch (e) { console.log('MD ' + e); }

    console.log('[*] java hooks installed');
});
