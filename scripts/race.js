'use strict';
var KEYS = ["KJ_kES_AESKEY", "KJ_vector", "KJ_kES_PARTNER_ID", "KJ_kES_PARTNER_SECRET",
            "KJ_kES_APPID", "KJ_appid21CN", "KJ_appSecret21CN_1", "KJ_appSecret21CN_2",
            "KJ_secret_key", "KJ_APPID", "KJ_APPKEY", "KJ_APP_ID", "KJ_SECRET_KEY",
            "KJ_appkey_1", "KJ_appkey_2"];

function tryFetch() {
    try {
        var C = Java.use('com.yueme.itvhome.utils.appproxy.MonitorSoKeyTransform');
        var inst = C.INSTANCE.value;
        var got = {};
        for (var i = 0; i < KEYS.length; i++) {
            try {
                var v = inst.transformSoContent(KEYS[i]);
                got[KEYS[i]] = v ? v.toString() : null;
            } catch (e) { got[KEYS[i]] = "ERR:" + e; }
        }
        send({ tag: "KEYS", data: got });
        return true;
    } catch (e) {
        return false;
    }
}

Java.perform(function () {
    // passive crypto hooks as backup
    try {
        var SKS = Java.use('javax.crypto.spec.SecretKeySpec');
        SKS.$init.overload('[B', 'java.lang.String').implementation = function (k, a) {
            try {
                var B = Java.use('android.util.Base64');
                send({ tag: "SKS", alg: a, b64: B.encodeToString(k, 2) });
            } catch (e) {}
            return this.$init(k, a);
        };
    } catch (e) {}
    try {
        var IPS = Java.use('javax.crypto.spec.IvParameterSpec');
        IPS.$init.overload('[B').implementation = function (iv) {
            try {
                var B = Java.use('android.util.Base64');
                send({ tag: "IV", b64: B.encodeToString(iv, 2) });
            } catch (e) {}
            return this.$init(iv);
        };
    } catch (e) {}

    // race: keep trying to fetch keys until success
    var tries = 0;
    var timer = setInterval(function () {
        tries++;
        if (tryFetch() || tries > 60) {
            clearInterval(timer);
        }
    }, 20);
});
