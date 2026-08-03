'use strict';

function b64(bytes) {
    var B = Java.use('android.util.Base64');
    return B.encodeToString(bytes, 2); // NO_WRAP
}
function hex(bytes) {
    var s = '';
    for (var i = 0; i < bytes.length; i++) {
        var b = bytes[i] & 0xff;
        s += ('0' + b.toString(16)).slice(-2);
    }
    return s;
}
function toStr(bytes) {
    try {
        var JS = Java.use('java.lang.String');
        return JS.$new(bytes, 'UTF-8');
    } catch (e) { return '<non-utf8>'; }
}

Java.perform(function () {
    console.log('[*] hooks installing');

    // ---- AES key/IV via SecretKeySpec + IvParameterSpec ----
    try {
        var SKS = Java.use('javax.crypto.spec.SecretKeySpec');
        SKS.$init.overload('[B', 'java.lang.String').implementation = function (key, alg) {
            try {
                console.log('[KEY] alg=' + alg + ' len=' + key.length +
                    ' b64=' + b64(key) + ' hex=' + hex(key) + ' str=' + toStr(key));
            } catch (e) {}
            return this.$init(key, alg);
        };
    } catch (e) { console.log('SKS hook err ' + e); }

    try {
        var IPS = Java.use('javax.crypto.spec.IvParameterSpec');
        IPS.$init.overload('[B').implementation = function (iv) {
            try { console.log('[IV] len=' + iv.length + ' b64=' + b64(iv) + ' hex=' + hex(iv) + ' str=' + toStr(iv)); } catch (e) {}
            return this.$init(iv);
        };
    } catch (e) { console.log('IPS hook err ' + e); }

    // ---- Cipher doFinal: input + output ----
    try {
        var Cipher = Java.use('javax.crypto.Cipher');
        Cipher.getInstance.overload('java.lang.String').implementation = function (t) {
            var c = this.getInstance(t);
            return c;
        };
        var df = Cipher.doFinal.overload('[B');
        df.implementation = function (input) {
            var out = df.call(this, input);
            try {
                var alg = this.getAlgorithm();
                if (alg && alg.toUpperCase().indexOf('AES') >= 0) {
                    console.log('[CIPHER ' + alg + '] in(' + input.length + ')=' + toStr(input) +
                        ' | inB64=' + b64(input) + ' | outB64=' + b64(out));
                }
            } catch (e) {}
            return out;
        };
    } catch (e) { console.log('Cipher hook err ' + e); }

    // ---- MessageDigest MD5: capture signature base string ----
    try {
        var MD = Java.use('java.security.MessageDigest');
        MD.digest.overload('[B').implementation = function (data) {
            var res = this.digest(data);
            try {
                var algo = this.getAlgorithm();
                if (algo && algo.toUpperCase().indexOf('MD5') >= 0) {
                    var s = toStr(data);
                    if (s && (s.indexOf('partnerId') >= 0 || s.indexOf('sequenceNo') >= 0 ||
                              s.indexOf('encryptParam') >= 0 || s.indexOf('access_token') >= 0 ||
                              s.length > 40)) {
                        console.log('[MD5-IN] ' + s + '  => ' + hex(res));
                    }
                }
            } catch (e) {}
            return res;
        };
        MD.digest.overload().implementation = function () {
            return this.digest();
        };
        // update() accumulation path
        MD.update.overload('[B').implementation = function (data) {
            try {
                var algo = this.getAlgorithm();
                if (algo && algo.toUpperCase().indexOf('MD5') >= 0) {
                    var s = toStr(data);
                    if (s && s.length > 20) console.log('[MD5-UPD] ' + s);
                }
            } catch (e) {}
            return this.update(data);
        };
    } catch (e) { console.log('MD hook err ' + e); }

    console.log('[*] hooks installed');
});
