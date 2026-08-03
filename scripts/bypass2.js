'use strict';
// ===== defeat frida DETECTION (string scans of maps/thread names) =====
var BAD = ["frida", "Frida", "FRIDA", "gum-js", "gumjs", "gmain", "gdbus",
           "pool-frida", "pool-spawn", "linjector", "gadget", "GADGET",
           "frida-agent", "frida-server", "re.frida", "REjail", "27042",
           "flo", "hluda", "florida"];

function looksBad(s) {
    if (!s) return false;
    for (var i = 0; i < BAD.length; i++) if (s.indexOf(BAD[i]) >= 0) return true;
    return false;
}

function hookStr(name) {
    var p = Module.findExportByName('libc.so', name);
    if (!p) return;
    try {
        var orig = new NativeFunction(p, 'pointer', ['pointer', 'pointer']);
        Interceptor.replace(p, new NativeCallback(function (hay, needle) {
            try {
                var ns = needle.readUtf8String();
                if (looksBad(ns)) return ptr(0); // not found
            } catch (e) {}
            return orig(hay, needle);
        }, 'pointer', ['pointer', 'pointer']));
    } catch (e) {}
}
['strstr', 'strcasestr'].forEach(hookStr);

// memmem(haystack, hlen, needle, nlen)
try {
    var mm = Module.findExportByName('libc.so', 'memmem');
    if (mm) {
        var mmf = new NativeFunction(mm, 'pointer', ['pointer', 'size_t', 'pointer', 'size_t']);
        Interceptor.replace(mm, new NativeCallback(function (h, hl, n, nl) {
            try {
                var ns = n.readUtf8String(nl.toInt32());
                if (looksBad(ns)) return ptr(0);
            } catch (e) {}
            return mmf(h, hl, n, nl);
        }, 'pointer', ['pointer', 'size_t', 'pointer', 'size_t']));
    }
} catch (e) {}

// TracerPid spoof on read/pread
['read', 'pread', 'pread64'].forEach(function (fn) {
    try {
        var p = Module.findExportByName('libc.so', fn);
        if (!p) return;
        Interceptor.attach(p, {
            onEnter: function (a) { this.buf = a[1]; },
            onLeave: function (ret) {
                try {
                    var n = ret.toInt32();
                    if (n > 0 && this.buf) {
                        var s = this.buf.readUtf8String(n);
                        if (s && s.indexOf('TracerPid:') >= 0) {
                            var ns = s.replace(/TracerPid:\s*\d+/, 'TracerPid:\t0');
                            if (looksBad(ns)) ns = ns.replace(/.*(frida|gum|gadget|flo|hluda|florida).*\n/gi, '');
                            this.buf.writeUtf8String(ns);
                        }
                    }
                } catch (e) {}
            }
        });
    } catch (e) {}
});

// block obvious exits (best effort)
['exit', '_exit', 'abort'].forEach(function (n) {
    var p = Module.findExportByName('libc.so', n);
    if (p) { try { Interceptor.replace(p, new NativeCallback(function () { return 0; }, 'int', [])); } catch (e) {} }
});

// ===== key fetch race + passive crypto =====
var KEYS = ["KJ_kES_AESKEY", "KJ_vector", "KJ_kES_PARTNER_ID", "KJ_kES_PARTNER_SECRET",
            "KJ_kES_APPID", "KJ_appid21CN", "KJ_appSecret21CN_1", "KJ_appSecret21CN_2",
            "KJ_secret_key", "KJ_APPID", "KJ_APPKEY", "KJ_APP_ID", "KJ_SECRET_KEY",
            "KJ_appkey_1", "KJ_appkey_2"];
var doneKeys = false;
function tryFetch() {
    if (doneKeys) return true;
    try {
        var C = Java.use('com.yueme.itvhome.utils.appproxy.MonitorSoKeyTransform');
        var inst = C.INSTANCE.value;
        var got = {};
        for (var i = 0; i < KEYS.length; i++) {
            try { var v = inst.transformSoContent(KEYS[i]); got[KEYS[i]] = v ? v.toString() : null; }
            catch (e) { got[KEYS[i]] = "ERR:" + e; }
        }
        send({ tag: "KEYS", data: got });
        doneKeys = true;
        return true;
    } catch (e) { return false; }
}

Java.perform(function () {
    try {
        var SKS = Java.use('javax.crypto.spec.SecretKeySpec');
        SKS.$init.overload('[B', 'java.lang.String').implementation = function (k, a) {
            try { send({ tag: "SKS", alg: a, b64: Java.use('android.util.Base64').encodeToString(k, 2) }); } catch (e) {}
            return this.$init(k, a);
        };
    } catch (e) {}
    try {
        var IPS = Java.use('javax.crypto.spec.IvParameterSpec');
        IPS.$init.overload('[B').implementation = function (iv) {
            try { send({ tag: "IV", b64: Java.use('android.util.Base64').encodeToString(iv, 2) }); } catch (e) {}
            return this.$init(iv);
        };
    } catch (e) {}
    var tries = 0;
    var t = setInterval(function () { tries++; if (tryFetch() || tries > 400) clearInterval(t); }, 25);
    send({ tag: "READY" });
});
