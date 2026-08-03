'use strict';
var KEYS = ["KJ_kES_AESKEY", "KJ_vector", "KJ_kES_PARTNER_ID", "KJ_kES_PARTNER_SECRET",
            "KJ_kES_APPID", "KJ_appid21CN", "KJ_appSecret21CN_1", "KJ_appSecret21CN_2",
            "KJ_secret_key", "KJ_APPID", "KJ_APPKEY", "KJ_APP_ID", "KJ_SECRET_KEY",
            "KJ_appkey_1", "KJ_appkey_2", "KJ_kES_PARTNER_SECRET"];
var done = false;
function fetch() {
    if (done) return true;
    try {
        var C = Java.use('com.yueme.itvhome.utils.appproxy.MonitorSoKeyTransform');
        var inst = C.INSTANCE.value;
        var got = {};
        for (var i = 0; i < KEYS.length; i++) {
            try { var v = inst.transformSoContent(KEYS[i]); got[KEYS[i]] = v ? v.toString() : null; }
            catch (e) { got[KEYS[i]] = "ERR:" + e; }
        }
        // also read Logic static fields (appid21CN / appSecret21CN)
        try {
            var L = Java.use('com.yueme.itvhome.logic.Logic');
            got["Logic.appid21CN"] = L.appid21CN.value ? L.appid21CN.value.toString() : null;
            got["Logic.appSecret21CN"] = L.appSecret21CN.value ? L.appSecret21CN.value.toString() : null;
        } catch (e) { got["Logic"] = "ERR:" + e; }
        send({ tag: "KEYS", data: got });
        done = true;
        return true;
    } catch (e) { return false; }
}
Java.perform(function () {
    send({ tag: "READY" });
    var n = 0;
    var t = setInterval(function () { n++; if (fetch() || n > 200) clearInterval(t); }, 20);
});
