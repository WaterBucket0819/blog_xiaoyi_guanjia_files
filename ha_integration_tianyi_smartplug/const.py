"""常量定义：天翼智能生活（小翼管家）美好家计量插座 本地云 API 集成。

密钥与算法均来自对官方 App(com.yueme.itv 6.11.4) 的分析，仅用于将用户自有设备接入 Home Assistant。
"""
from __future__ import annotations

DOMAIN = "tianyi_smartplug"

# ---- 云端接口常量（CLife / 天翼智能生活 openapi，家居 JIAJU 分区）----
API_BASE = "https://rest.189smarthome.com:9030/rest/openapi"
EP_DEVICE_INFO = "/3.0/device/info"      # 一次返回开关状态 + 全部计量数据
EP_CTRL = "/1.0/device/ctrl"             # 下发 SET_POWER 开关
EP_CURRENT_POWER = "/1.0/device/currentPower"

# AES-128-ECB / PKCS5，key 为 base64 解码后的 16 字节；输出 base64
JIAJU_AESKEY_B64 = "9h0PZugMiB7VUp5i59lbFQ=="
JIAJU_PARTNERID = "507542b44f1511ea8f0a00ff52effd0b"
JIAJU_PARTNERSECRET = "7e3e825f4f1511ea8f0a00ff52effd0b"

# clientInfo：参与签名（TreeMap 排序后的紧凑 JSON）。deviceId 为 App 端设备标识，可保持默认。
DEFAULT_CLIENT_INFO = {
    "apn": "WIFI",
    "appId": "as34W6j0",
    "channel": "01A0012",
    "deviceId": "c1e6e67299b142479f9a9091a43c9e9d",
    "osType": "Android 15",
    "protocolVer": "1.0.0",
    "userAgent": "OnePlus-PGKM10",
    "version": "6.11.4",
}

# 配置项
CONF_ACCESS_TOKEN = "access_token"   # App config.xml 里的 iot_token / XYGJ_TOKEN
CONF_IOT_ACCOUNT = "iot_account"     # App config.xml 里的 iot_account
CONF_DEVICES = "devices"             # [{"id": <iotDeviceId>, "name": "卧室插座"}, ...]

# 预置设备（用户家庭 256593548 下的两个美好家计量插座）
KNOWN_DEVICES = [
    {"id": "00B0190002030210807182847897219369", "name": "卧室插座"},
    {"id": "00B0190002030210800212811450138661", "name": "厨房插座"},
]

DEFAULT_SCAN_INTERVAL = 30  # 秒
MANUFACTURER = "鸿雁 / 天翼智能生活"
MODEL = "DL-SSMP01 计量插座"
