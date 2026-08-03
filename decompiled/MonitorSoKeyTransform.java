package com.yueme.itvhome.utils.appproxy;

import com.cn21.msclib.Helper;
import com.tencent.tpns.baseapi.base.SettingsContentProvider;
import com.yueme.itvhome.monitor.R2;
import java.util.LinkedHashMap;
import java.util.Map;
import kotlin.Metadata;
import kotlin.jvm.internal.Intrinsics;
import kotlin.text.Charsets;

/* compiled from: MonitorSoKeyTransform.kt */
@Metadata(d1 = {"\u0000\u001c\n\u0002\u0018\u0002\n\u0002\u0010\u0000\n\u0002\b\u0002\n\u0002\u0010\u000e\n\u0002\b\u001e\n\u0002\u0010%\n\u0002\b\u0007\bÆ\u0002\u0018\u00002\u00020\u0001B\u0007\b\u0002¢\u0006\u0002\u0010\u0002J\u000e\u0010(\u001a\u00020\u00042\u0006\u0010)\u001a\u00020\u0004R\u000e\u0010\u0003\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u0005\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u0006\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u0007\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\b\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\t\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\n\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u000b\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\f\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\r\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u000e\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u000f\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u0010\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u0011\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u0012\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u0013\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u0014\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u0015\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u0016\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u0017\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u0018\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u0019\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u001a\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u001b\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u001c\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u001d\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u001e\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010\u001f\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010 \u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R\u000e\u0010!\u001a\u00020\u0004X\u0082T¢\u0006\u0002\n\u0000R&\u0010\"\u001a\u000e\u0012\u0004\u0012\u00020\u0004\u0012\u0004\u0012\u00020\u00040#X\u0086\u000e¢\u0006\u000e\n\u0000\u001a\u0004\b$\u0010%\"\u0004\b&\u0010'¨\u0006*"}, d2 = {"Lcom/yueme/itvhome/utils/appproxy/MonitorSoKeyTransform;", "", "()V", MonitorSoKeyTransform.KJ_AES_PHONENUM_PWD, "", MonitorSoKeyTransform.KJ_APPID, MonitorSoKeyTransform.KJ_APPKEY, MonitorSoKeyTransform.KJ_APP_ID, MonitorSoKeyTransform.KJ_LOG_UP_LOAD_PHONE_ENCRY, MonitorSoKeyTransform.KJ_LOG_UP_LOAD_SIGN_KEY, MonitorSoKeyTransform.KJ_LOG_UP_PRODUCT_ID, MonitorSoKeyTransform.KJ_SECRET_KEY, MonitorSoKeyTransform.KJ_TEST_APPID, MonitorSoKeyTransform.KJ_TEST_APPKEY, MonitorSoKeyTransform.KJ_UploadLogKeys, MonitorSoKeyTransform.KJ_appIdAI_1, MonitorSoKeyTransform.KJ_appIdAI_2, MonitorSoKeyTransform.KJ_appKeyAl_1, MonitorSoKeyTransform.KJ_appKeyAl_2, MonitorSoKeyTransform.KJ_appSecret21CN_1, MonitorSoKeyTransform.KJ_appSecret21CN_2, MonitorSoKeyTransform.KJ_appSecretKeyAI_1, MonitorSoKeyTransform.KJ_appSecretKeyAI_2, MonitorSoKeyTransform.KJ_appid21CN, MonitorSoKeyTransform.KJ_appkey_1, MonitorSoKeyTransform.KJ_appkey_2, MonitorSoKeyTransform.KJ_kES_AESKEY, MonitorSoKeyTransform.KJ_kES_APPID, MonitorSoKeyTransform.KJ_kES_PARTNER_ID, MonitorSoKeyTransform.KJ_kES_PARTNER_SECRET, MonitorSoKeyTransform.KJ_secret_key, MonitorSoKeyTransform.KJ_unifiedCameraAppSecret_1, MonitorSoKeyTransform.KJ_unifiedCameraAppSecret_2, MonitorSoKeyTransform.KJ_vector, "contentCache", "", "getContentCache", "()Ljava/util/Map;", "setContentCache", "(Ljava/util/Map;)V", "transformSoContent", SettingsContentProvider.KEY, "app_officerRelease"}, k = 1, mv = {1, 9, 0}, xi = R2.anim.image_selector_anim_bottom_in)
/* loaded from: C:\Users\yuzhuohuang\Desktop\ha\recon\carved\dex_4a1000_dex_035_HIT.dex */
public final class MonitorSoKeyTransform {
    private static final String KJ_AES_PHONENUM_PWD = "KJ_AES_PHONENUM_PWD";
    private static final String KJ_APPID = "KJ_APPID";
    private static final String KJ_APPKEY = "KJ_APPKEY";
    private static final String KJ_APP_ID = "KJ_APP_ID";
    private static final String KJ_LOG_UP_LOAD_PHONE_ENCRY = "KJ_LOG_UP_LOAD_PHONE_ENCRY";
    private static final String KJ_LOG_UP_LOAD_SIGN_KEY = "KJ_LOG_UP_LOAD_SIGN_KEY";
    private static final String KJ_LOG_UP_PRODUCT_ID = "KJ_LOG_UP_PRODUCT_ID";
    private static final String KJ_SECRET_KEY = "KJ_SECRET_KEY";
    private static final String KJ_TEST_APPID = "KJ_TEST_APPID";
    private static final String KJ_TEST_APPKEY = "KJ_TEST_APPKEY";
    private static final String KJ_UploadLogKeys = "KJ_UploadLogKeys";
    private static final String KJ_appIdAI_1 = "KJ_appIdAI_1";
    private static final String KJ_appIdAI_2 = "KJ_appIdAI_2";
    private static final String KJ_appKeyAl_1 = "KJ_appKeyAl_1";
    private static final String KJ_appKeyAl_2 = "KJ_appKeyAl_2";
    private static final String KJ_appSecret21CN_1 = "KJ_appSecret21CN_1";
    private static final String KJ_appSecret21CN_2 = "KJ_appSecret21CN_2";
    private static final String KJ_appSecretKeyAI_1 = "KJ_appSecretKeyAI_1";
    private static final String KJ_appSecretKeyAI_2 = "KJ_appSecretKeyAI_2";
    private static final String KJ_appid21CN = "KJ_appid21CN";
    private static final String KJ_appkey_1 = "KJ_appkey_1";
    private static final String KJ_appkey_2 = "KJ_appkey_2";
    private static final String KJ_kES_AESKEY = "KJ_kES_AESKEY";
    private static final String KJ_kES_APPID = "KJ_kES_APPID";
    private static final String KJ_kES_PARTNER_ID = "KJ_kES_PARTNER_ID";
    private static final String KJ_kES_PARTNER_SECRET = "KJ_kES_PARTNER_SECRET";
    private static final String KJ_secret_key = "KJ_secret_key";
    private static final String KJ_unifiedCameraAppSecret_1 = "KJ_unifiedCameraAppSecret_1";
    private static final String KJ_unifiedCameraAppSecret_2 = "KJ_unifiedCameraAppSecret_2";
    private static final String KJ_vector = "KJ_vector";
    public static final MonitorSoKeyTransform INSTANCE = new MonitorSoKeyTransform();
    private static Map<String, String> contentCache = new LinkedHashMap();

    private MonitorSoKeyTransform() {
    }

    public final Map<String, String> getContentCache() {
        return contentCache;
    }

    public final void setContentCache(Map<String, String> map) {
        Intrinsics.checkNotNullParameter(map, "<set-?>");
        contentCache = map;
    }

    /* JADX WARN: Can't fix incorrect switch cases order, some code will duplicate */
    public final String transformSoContent(String key) {
        String str;
        Intrinsics.checkNotNullParameter(key, SettingsContentProvider.KEY);
        String str2 = contentCache.get(key);
        String str3 = str2;
        if (!(str3 == null || str3.length() == 0)) {
            return str2;
        }
        switch (key.hashCode()) {
            case -2015460432:
                if (key.equals(KJ_appkey_1)) {
                    byte[] sa4041 = Helper.sa4041();
                    Intrinsics.checkNotNullExpressionValue(sa4041, "sa4041(...)");
                    str = new String(sa4041, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case -2015460431:
                if (key.equals(KJ_appkey_2)) {
                    byte[] sa270c = Helper.sa270c();
                    Intrinsics.checkNotNullExpressionValue(sa270c, "sa270c(...)");
                    str = new String(sa270c, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case -1945414786:
                if (key.equals(KJ_APPKEY)) {
                    byte[] sadf96 = Helper.sadf96();
                    Intrinsics.checkNotNullExpressionValue(sadf96, "sadf96(...)");
                    str = new String(sadf96, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case -1945395463:
                if (key.equals(KJ_APP_ID)) {
                    byte[] sae7a3 = Helper.sae7a3();
                    Intrinsics.checkNotNullExpressionValue(sae7a3, "sae7a3(...)");
                    str = new String(sae7a3, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case -1379783763:
                if (key.equals(KJ_kES_PARTNER_SECRET)) {
                    byte[] saf336 = Helper.saf336();
                    Intrinsics.checkNotNullExpressionValue(saf336, "saf336(...)");
                    str = new String(saf336, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case -1243376352:
                if (key.equals(KJ_LOG_UP_LOAD_PHONE_ENCRY)) {
                    byte[] sa4a69 = Helper.sa4a69();
                    Intrinsics.checkNotNullExpressionValue(sa4a69, "sa4a69(...)");
                    str = new String(sa4a69, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case -1221674346:
                if (key.equals(KJ_kES_APPID)) {
                    byte[] sa71be = Helper.sa71be();
                    Intrinsics.checkNotNullExpressionValue(sa71be, "sa71be(...)");
                    str = new String(sa71be, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case -975046504:
                if (key.equals(KJ_kES_PARTNER_ID)) {
                    byte[] sa61ed = Helper.sa61ed();
                    Intrinsics.checkNotNullExpressionValue(sa61ed, "sa61ed(...)");
                    str = new String(sa61ed, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case -931504602:
                if (key.equals(KJ_AES_PHONENUM_PWD)) {
                    byte[] sa9cf3 = Helper.sa9cf3();
                    Intrinsics.checkNotNullExpressionValue(sa9cf3, "sa9cf3(...)");
                    str = new String(sa9cf3, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case -612866899:
                if (key.equals(KJ_appSecret21CN_1)) {
                    byte[] sae292 = Helper.sae292();
                    Intrinsics.checkNotNullExpressionValue(sae292, "sae292(...)");
                    str = new String(sae292, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case -612866898:
                if (key.equals(KJ_appSecret21CN_2)) {
                    byte[] sa94ad = Helper.sa94ad();
                    Intrinsics.checkNotNullExpressionValue(sa94ad, "sa94ad(...)");
                    str = new String(sa94ad, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case -408069085:
                if (key.equals(KJ_vector)) {
                    byte[] safd01 = Helper.safd01();
                    Intrinsics.checkNotNullExpressionValue(safd01, "safd01(...)");
                    str = new String(safd01, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case -392756725:
                if (key.equals(KJ_TEST_APPKEY)) {
                    byte[] sa7587 = Helper.sa7587();
                    Intrinsics.checkNotNullExpressionValue(sa7587, "sa7587(...)");
                    str = new String(sa7587, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case -323944972:
                if (key.equals(KJ_LOG_UP_PRODUCT_ID)) {
                    byte[] sa83fb = Helper.sa83fb();
                    Intrinsics.checkNotNullExpressionValue(sa83fb, "sa83fb(...)");
                    str = new String(sa83fb, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case -312990739:
                if (key.equals(KJ_LOG_UP_LOAD_SIGN_KEY)) {
                    byte[] sa204f = Helper.sa204f();
                    Intrinsics.checkNotNullExpressionValue(sa204f, "sa204f(...)");
                    str = new String(sa204f, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case 68964144:
                if (key.equals(KJ_secret_key)) {
                    byte[] sa1c40 = Helper.sa1c40();
                    Intrinsics.checkNotNullExpressionValue(sa1c40, "sa1c40(...)");
                    str = new String(sa1c40, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case 431929896:
                if (key.equals(KJ_appSecretKeyAI_1)) {
                    byte[] sa0969 = Helper.sa0969();
                    Intrinsics.checkNotNullExpressionValue(sa0969, "sa0969(...)");
                    str = new String(sa0969, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case 431929897:
                if (key.equals(KJ_appSecretKeyAI_2)) {
                    byte[] sa1e9b = Helper.sa1e9b();
                    Intrinsics.checkNotNullExpressionValue(sa1e9b, "sa1e9b(...)");
                    str = new String(sa1e9b, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case 555009808:
                if (key.equals(KJ_SECRET_KEY)) {
                    byte[] sa8896 = Helper.sa8896();
                    Intrinsics.checkNotNullExpressionValue(sa8896, "sa8896(...)");
                    str = new String(sa8896, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case 680067023:
                if (key.equals(KJ_TEST_APPID)) {
                    byte[] sabc39 = Helper.sabc39();
                    Intrinsics.checkNotNullExpressionValue(sabc39, "sabc39(...)");
                    str = new String(sabc39, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case 772733622:
                if (key.equals(KJ_kES_AESKEY)) {
                    byte[] sa54f3 = Helper.sa54f3();
                    Intrinsics.checkNotNullExpressionValue(sa54f3, "sa54f3(...)");
                    str = new String(sa54f3, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case 969233430:
                if (key.equals(KJ_appIdAI_1)) {
                    byte[] sa0aaa = Helper.sa0aaa();
                    Intrinsics.checkNotNullExpressionValue(sa0aaa, "sa0aaa(...)");
                    str = new String(sa0aaa, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case 969233431:
                if (key.equals(KJ_appIdAI_2)) {
                    byte[] sa5a22 = Helper.sa5a22();
                    Intrinsics.checkNotNullExpressionValue(sa5a22, "sa5a22(...)");
                    str = new String(sa5a22, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case 1599812604:
                if (key.equals(KJ_APPID)) {
                    byte[] sa2f00 = Helper.sa2f00();
                    Intrinsics.checkNotNullExpressionValue(sa2f00, "sa2f00(...)");
                    str = new String(sa2f00, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case 1702474519:
                if (key.equals(KJ_UploadLogKeys)) {
                    byte[] sa7f44 = Helper.sa7f44();
                    Intrinsics.checkNotNullExpressionValue(sa7f44, "sa7f44(...)");
                    str = new String(sa7f44, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case 1821744812:
                if (key.equals(KJ_unifiedCameraAppSecret_1)) {
                    byte[] sa6779 = Helper.sa6779();
                    Intrinsics.checkNotNullExpressionValue(sa6779, "sa6779(...)");
                    str = new String(sa6779, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case 1821744813:
                if (key.equals(KJ_unifiedCameraAppSecret_2)) {
                    byte[] sad601 = Helper.sad601();
                    Intrinsics.checkNotNullExpressionValue(sad601, "sad601(...)");
                    str = new String(sad601, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case 1836594587:
                if (key.equals(KJ_appKeyAl_1)) {
                    byte[] sab1e6 = Helper.sab1e6();
                    Intrinsics.checkNotNullExpressionValue(sab1e6, "sab1e6(...)");
                    str = new String(sab1e6, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case 1836594588:
                if (key.equals(KJ_appKeyAl_2)) {
                    byte[] sa570f = Helper.sa570f();
                    Intrinsics.checkNotNullExpressionValue(sa570f, "sa570f(...)");
                    str = new String(sa570f, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            case 1884895494:
                if (key.equals(KJ_appid21CN)) {
                    byte[] sa8eee = Helper.sa8eee();
                    Intrinsics.checkNotNullExpressionValue(sa8eee, "sa8eee(...)");
                    str = new String(sa8eee, Charsets.UTF_8);
                    break;
                }
                str = "";
                break;
            default:
                str = "";
                break;
        }
        contentCache.put(key, str);
        return str;
    }
}
