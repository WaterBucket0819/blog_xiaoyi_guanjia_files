package com.yueme.itvhome.bean;

import com.chinatelecom.smarthome.business.account.AccountManager;
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonParser;
import com.google.gson.annotations.SerializedName;
import com.muticontrolclient.common.org.apache.commons.codec.digest.DigestUtils;
import com.muticontrolclient.common.org.jstel.utils.EncryptUtil;
import com.yueme.itvhome.bean.base.RequestCloudIOTBaseParameter;
import com.yueme.itvhome.bean.base.RequestParameter;
import com.yueme.itvhome.logic.Logic;
import com.yueme.itvhome.utils.Utils;
import com.yueme.itvhome.utils.huaping.HpConst;
import com.yueme.itvhome.utils.log.DebugUtil;
import com.yueme.itvhome.utils.log.TimeUtil;
import com.zte.ai.speaker.utils.Constants;
import java.text.SimpleDateFormat;
import java.util.Locale;

/* loaded from: C:\Users\yuzhuohuang\Desktop\ha\recon\carved\dex_4a1000_dex_035_HIT.dex */
public class RequestBean extends RequestBaseBean<RequestParameter> {
    public static String AccessToken = "";
    private static int number = 1;

    @SerializedName(Constants.Pref.ACCESS_TOKEN)
    private String accessToken;
    private String encryptParam;
    private String partnerId;
    private String sequenceNo;
    private String signature;
    private String traceId;

    private RequestBean(RequestParameter parameter) {
        this.accessToken = AccessToken;
        this.sequenceNo = generateSquenceNo();
        this.traceId = Utils.generateTraceId();
        this.partnerId = Logic.JIAJU_PARTNERID;
        try {
            DebugUtil.d("RequestBean--params", parameter.getJsonString());
            this.encryptParam = EncryptUtil.AESEncode(parameter.getJsonString(), Logic.JIAJU_AESKEY);
            String str = this.accessToken + this.sequenceNo + this.traceId + this.clientInfo.getJsonString() + this.encryptParam + Logic.JIAJU_PARTNERSECRET;
            DebugUtil.d("RequestBean--signParams", str);
            this.signature = MD5Hex(str);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    private RequestBean(RequestParameter parameter, String token) {
        this.accessToken = token;
        this.sequenceNo = generateSquenceNo();
        this.traceId = Utils.generateTraceId();
        this.partnerId = Logic.JIAJU_PARTNERID;
        try {
            DebugUtil.d("RequestBean--params", parameter.getJsonString());
            this.encryptParam = EncryptUtil.AESEncode(parameter.getJsonString(), Logic.JIAJU_AESKEY);
            String str = this.accessToken + this.sequenceNo + this.traceId + this.clientInfo.getJsonString() + this.encryptParam + Logic.JIAJU_PARTNERSECRET;
            DebugUtil.d("RequestBean--signParams", str);
            this.signature = MD5Hex(str);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    private RequestBean(boolean isSpec, String parameter, String token) {
        this.accessToken = token;
        this.sequenceNo = generateSquenceNo();
        this.traceId = Utils.generateTraceId();
        this.partnerId = Logic.JIAJU_PARTNERID;
        try {
            DebugUtil.d("RequestBean--params", "spec parameter == " + parameter);
            this.encryptParam = EncryptUtil.AESEncode(new JsonParser().parse(parameter).getAsJsonObject().toString(), Logic.JIAJU_AESKEY);
            String str = this.accessToken + this.sequenceNo + this.traceId + this.clientInfo.getJsonString() + this.encryptParam + Logic.JIAJU_PARTNERSECRET;
            DebugUtil.d("RequestBean--signParams", str);
            this.signature = MD5Hex(str);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    private RequestBean(RequestParameter parameter, String token, String isBox) {
        this.accessToken = token;
        this.sequenceNo = generateSquenceNo();
        this.traceId = Utils.generateTraceId();
        this.partnerId = Logic.JIAJU_PARTNERID;
        try {
            DebugUtil.d("RequestBean--params", parameter.getJsonString());
            this.encryptParam = EncryptUtil.AESEncode(parameter.getJsonString(), Logic.JIAJU_AESKEY);
            String str = this.sequenceNo + this.encryptParam + Logic.JIAJU_PARTNERSECRET;
            DebugUtil.d("RequestBean--signParams", str);
            this.signature = MD5Hex(str);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public RequestBean(RequestParameter parameter, Object reqAesKey) {
        String iotToken = AccountManager.INSTANCE.getAccount().getIotToken();
        this.sequenceNo = generateSquenceNo();
        this.traceId = Utils.generateTraceId();
        this.partnerId = Logic.JIAJU_PARTNERID;
        try {
            DebugUtil.d("RequestBean--params", parameter.getJsonString());
            this.encryptParam = EncryptUtil.AESEncode(parameter.getJsonString(), reqAesKey.toString());
            String str = iotToken + this.sequenceNo + this.traceId + this.clientInfo.getJsonString() + this.encryptParam + Logic.JIAJU_PARTNERSECRET;
            DebugUtil.d("RequestBean--signParams", str);
            this.signature = MD5Hex(str);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public RequestBean(String parameter, String token, String secret) {
        this.accessToken = token;
        this.sequenceNo = generateSquenceNo();
        this.traceId = Utils.generateTraceId();
        this.partnerId = Logic.JIAJU_PARTNERID;
        try {
            DebugUtil.d("RequestBean--params", parameter);
            this.encryptParam = EncryptUtil.AESEncode(parameter, Logic.JIAJU_AESKEY);
            String str = this.accessToken + this.sequenceNo + this.traceId + this.clientInfo.getJsonString() + this.encryptParam + Logic.JIAJU_PARTNERSECRET;
            DebugUtil.d("RequestBean--signParams", str);
            this.signature = MD5Hex(str);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    private RequestBean(String parameter, String token) {
        this.accessToken = token;
        this.sequenceNo = generateSquenceNo();
        this.traceId = Utils.generateTraceId();
        this.partnerId = Logic.JIAJU_PARTNERID;
        try {
            DebugUtil.d("RequestBean--params", parameter);
            this.encryptParam = EncryptUtil.AESEncode(parameter, Logic.JIAJU_AESKEY);
            String str = this.accessToken + this.sequenceNo + this.traceId + this.clientInfo.getJsonString() + this.encryptParam + Logic.JIAJU_PARTNERSECRET;
            DebugUtil.d("RequestBean--signParams", str);
            this.signature = MD5Hex(str);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public RequestBean(RequestCloudIOTBaseParameter requestCloudIOTBaseParameter) {
        this.sequenceNo = generateSquenceNo();
        try {
            DebugUtil.d("thirdplatform---Request--params", requestCloudIOTBaseParameter.getJsonString() + "---sequenceNo" + this.sequenceNo);
            this.encryptParam = EncryptUtil.AESEncode(requestCloudIOTBaseParameter.getJsonString(), Logic.THIRDPLATFORM_AESKEY);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public RequestBean(RequestCloudIOTBaseParameter requestCloudIOTBaseParameter, String key) {
        this.sequenceNo = generateSquenceNo();
        try {
            DebugUtil.d("thirdplatform---Request--params", requestCloudIOTBaseParameter.getJsonString() + "---sequenceNo" + this.sequenceNo);
            this.encryptParam = EncryptUtil.AESEncode(requestCloudIOTBaseParameter.getJsonString(), key);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public RequestBean(String params, String key, boolean flag) {
        this.sequenceNo = generateSquenceNo();
        try {
            DebugUtil.d("thirdplatform---Request--params", params + "---sequenceNo" + this.sequenceNo);
            this.encryptParam = EncryptUtil.AESEncode(params, key);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public void setAccessToken(String accessToken) {
        this.accessToken = accessToken;
    }

    public void setSequenceNo(String sequenceNo) {
        this.sequenceNo = sequenceNo;
    }

    public String getAccessToken() {
        return this.accessToken;
    }

    public String getSequenceNo() {
        return this.sequenceNo;
    }

    public String getJsonString() {
        return new GsonBuilder().disableHtmlEscaping().create().toJson(this);
    }

    public String getJsonString(String tag) {
        String json = new Gson().toJson(this);
        DebugUtil.d("RequestBean " + tag, json);
        return json;
    }

    public static RequestBean build(RequestParameter parameter) {
        return new RequestBean(parameter, AccountManager.INSTANCE.getAccount().getIotToken());
    }

    public static RequestBean build(RequestParameter parameter, String isBox) {
        return new RequestBean(parameter, AccountManager.INSTANCE.getAccount().getIotToken(), isBox);
    }

    public static RequestBean buildSpec(String strJson, boolean isSpec) {
        return new RequestBean(isSpec, strJson, AccountManager.INSTANCE.getAccount().getIotToken());
    }

    public static String generateSquenceNo() {
        String currentTimeStr = TimeUtil.getCurrentTimeStr(new SimpleDateFormat("yyyyMMddHHmmss", Locale.getDefault()));
        int i = number;
        if (i < 10) {
            currentTimeStr = currentTimeStr + "000" + number;
        } else if (i >= 10 && i < 100) {
            currentTimeStr = currentTimeStr + HpConst.WULIAN_HUAPING_BRAND + number;
        } else if (i >= 100 && i < 1000) {
            currentTimeStr = currentTimeStr + "0" + number;
        } else if (i >= 1000) {
            currentTimeStr = currentTimeStr + number;
        }
        int i2 = number + 1;
        number = i2;
        if (i2 >= 9999) {
            number = 1;
        }
        return currentTimeStr;
    }

    private String MD5Hex(String originalStr) {
        return DigestUtils.md5Hex(originalStr);
    }
}
