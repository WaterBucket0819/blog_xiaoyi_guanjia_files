# 天翼智能生活 计量插座 —— Home Assistant 集成

将「小翼管家」App 里的**美好家 DL-SSMP01 WiFi 计量插座**接入 Home Assistant，
纯本地 Python 直连中国电信 CLife（天翼智能生活）云接口，**无需运行 App、无需 root、无需常驻抓包**。

## 功能

每个插座提供：

- **开关**（Switch，OUTLET 类型）：读取/控制通断
- **功率**（W）、**电压**（V）、**电流**（A）传感器
- **今日用电 / 累计用电 / 本月用电**（kWh，可用于 HA 能源面板）

默认 30 秒轮询一次，一次请求即取回开关状态与全部电量数据（`3.0/device/info`）。

## 安装

1. 把 `tianyi_smartplug` 整个目录放到 HA 的 `config/custom_components/` 下：
   ```
   config/custom_components/tianyi_smartplug/
   ```
2. 重启 Home Assistant。
3. 设置 → 设备与服务 → 添加集成 → 搜索「天翼智能生活 计量插座」。
4. 填写两个参数（见下）。

依赖 `pycryptodome`，HA 会按 `manifest.json` 自动安装。

## 获取 access_token 与 iot_account

这两个值来自小翼管家 App 的数据目录（需 root 或已 dump）：

- 文件：`/data/data/com.yueme.itv/shared_prefs/config.xml`
- `access_token` ← 该文件里的 **`iot_token`**（与 `XYGJ_TOKEN` 相同）
- `iot_account` ← 该文件里的 **`iot_account`**

> 也可在 App 登录状态下用调试手段读取；本仓库的分析脚本已能直接取出。

## 关于令牌有效期

`iot_token` 会过期（App 内约两周刷新一次）。过期后集成会触发 **重新验证**（reauth），
在 HA 通知里点击后重新填入新的 `iot_token` 即可。若需要全自动续期，需要额外逆向电信账号
登录/刷新流程（当前版本未包含）。

## 设备清单

默认内置该家庭（256593548）下的两个插座；如需增删，编辑 `const.py` 的 `KNOWN_DEVICES`，
`id` 为设备的 `iotDeviceId`（形如 `00B019...`）。

## 技术说明（供维护）

- 加密：`encryptParam = base64( AES-128-ECB/PKCS5( 明文JSON, key ) )`，
  key = `base64decode(JIAJU_AESKEY)`。
- 签名：`signature = md5( access_token + sequenceNo + traceId + clientInfoJson + encryptParam + JIAJU_PARTNERSECRET )`（小写十六进制）。
  `clientInfoJson` 为 `clientInfo` 字段按键名排序后的紧凑 JSON。
- 开关下发：`{"actionCmdSerial":[{"cmdName":"SET_POWER","cmdParam":"1|0",...}],"serialId":"0","deviceId":..,"iot_account":..}`。
- 状态读取：`3.0/device/info` 返回 `deviceStatus` 列表，其中
  `POWER`(开关)、`VOLTAGE`、`AMPERAGE`、`POWER_RATE`(W)、
  `POWER_CONSUMP_DAY/MONTH/TOTAL`(kWh)、`MAX_POWER`、`SAFE_LOCK`、`deviceOnLine`。

> 仅用于将本人自有设备接入 Home Assistant。
