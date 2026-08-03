"""天翼智能生活 计量插座 云 API 客户端。

纯 Python + aiohttp 实现，复刻 App 的加密/签名，实现设备状态读取与开关控制，
无需运行 App、无需 root。
"""
from __future__ import annotations

import base64
import hashlib
import json
import logging
import time
import uuid
from dataclasses import dataclass, field
from typing import Any

import aiohttp
from Crypto.Cipher import AES

from .const import (
    API_BASE,
    DEFAULT_CLIENT_INFO,
    EP_CTRL,
    EP_DEVICE_INFO,
    JIAJU_AESKEY_B64,
    JIAJU_PARTNERID,
    JIAJU_PARTNERSECRET,
)

_LOGGER = logging.getLogger(__name__)


class TianyiAuthError(Exception):
    """access_token 失效或鉴权失败。"""


class TianyiApiError(Exception):
    """接口返回非 0 错误码。"""


@dataclass
class PlugState:
    """一个插座的解析后状态。"""

    device_id: str
    online: bool = False
    power_on: bool | None = None       # POWER: 1/0
    voltage: float | None = None       # V
    amperage: float | None = None      # A
    power_rate: float | None = None    # W
    consump_total: float | None = None # kWh
    consump_day: float | None = None   # kWh
    consump_month: float | None = None # kWh
    max_power: float | None = None     # W
    safe_lock: bool | None = None
    device_poweroff: str | None = None # 断电记忆: 0=关 1=开 2=记忆
    error_status: str | None = None
    raw: dict[str, Any] = field(default_factory=dict)


def _pkcs5_pad(data: bytes) -> bytes:
    pad = 16 - (len(data) % 16)
    return data + bytes([pad]) * pad


class TianyiCloud:
    """天翼智能生活家居分区 openapi 客户端。"""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        access_token: str,
        iot_account: str,
        client_info: dict[str, str] | None = None,
    ) -> None:
        self._session = session
        self._access_token = access_token
        self._iot_account = iot_account
        self._client_info = dict(client_info or DEFAULT_CLIENT_INFO)
        self._key = base64.b64decode(JIAJU_AESKEY_B64)
        self._seq = 0

    def update_token(self, access_token: str) -> None:
        self._access_token = access_token

    # ---- 加密 / 签名 ----
    def _client_info_json(self) -> str:
        # TreeMap 排序 + 紧凑分隔符，与 App(Gson disableHtmlEscaping) 一致
        return json.dumps(
            self._client_info, separators=(",", ":"), sort_keys=True, ensure_ascii=False
        )

    def _encrypt(self, plaintext: str) -> str:
        cipher = AES.new(self._key, AES.MODE_ECB)
        ct = cipher.encrypt(_pkcs5_pad(plaintext.encode("utf-8")))
        return base64.b64encode(ct).decode()

    def _decrypt(self, b64: str) -> str:
        cipher = AES.new(self._key, AES.MODE_ECB)
        pt = cipher.decrypt(base64.b64decode(b64))
        if pt:
            pad = pt[-1]
            if 1 <= pad <= 16:
                pt = pt[:-pad]
        return pt.decode("utf-8", "replace")

    def _seq_no(self) -> str:
        self._seq = (self._seq % 9998) + 1
        return time.strftime("%Y%m%d%H%M%S") + "%04d" % self._seq

    def _build_body(self, inner: dict[str, Any]) -> str:
        encrypt_param = self._encrypt(
            json.dumps(inner, separators=(",", ":"), ensure_ascii=False)
        )
        seq = self._seq_no()
        trace = uuid.uuid4().hex
        ci = self._client_info_json()
        sign_src = (
            self._access_token + seq + trace + ci + encrypt_param + JIAJU_PARTNERSECRET
        )
        signature = hashlib.md5(sign_src.encode("utf-8")).hexdigest()
        body = {
            "access_token": self._access_token,
            "encryptParam": encrypt_param,
            "partnerId": JIAJU_PARTNERID,
            "sequenceNo": seq,
            "signature": signature,
            "traceId": trace,
            "clientInfo": self._client_info,
        }
        return json.dumps(body, separators=(",", ":"), ensure_ascii=False)

    async def _post(self, endpoint: str, inner: dict[str, Any]) -> dict[str, Any]:
        url = API_BASE + endpoint
        body = self._build_body(inner)
        headers = {
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": "okhttp/4.9.1",
        }
        async with self._session.post(
            url, data=body.encode("utf-8"), headers=headers, timeout=aiohttp.ClientTimeout(total=20)
        ) as resp:
            text = await resp.text()
        try:
            j = json.loads(text)
        except json.JSONDecodeError as err:
            raise TianyiApiError(f"非法响应: {text[:200]}") from err

        code = str(j.get("error_code", j.get("code", "")))
        if code not in ("0", ""):
            msg = j.get("error_msg") or j.get("message") or ""
            # 常见 token 失效码（200003=小翼管家平台 token 校验失败）
            if code in ("100002", "100003", "200003", "401", "100401") or "token" in str(msg).lower():
                raise TianyiAuthError(f"鉴权失败 code={code} msg={msg}")
            raise TianyiApiError(f"接口错误 code={code} msg={msg}")

        enc = j.get("encryptParam")
        if not enc:
            return {}
        return json.loads(self._decrypt(enc))

    # ---- 业务方法 ----
    async def async_get_device_state(self, device_id: str) -> PlugState:
        """一次拉取开关状态 + 全部计量数据。"""
        data = await self._post(
            EP_DEVICE_INFO, {"deviceId": device_id, "iot_account": self._iot_account}
        )
        device = data.get("device", {}) if isinstance(data, dict) else {}
        state = PlugState(device_id=device_id, raw=device)
        state.online = str(device.get("deviceOnLine", "0")) == "1"

        status: dict[str, Any] = {}
        for grp in device.get("deviceStatus", []) or []:
            for st in grp.get("deviceStatusSerial", []) or []:
                name = st.get("statusName")
                if name is not None:
                    status[name] = st.get("curStatusValue")

        def _f(key: str) -> float | None:
            v = status.get(key)
            try:
                return float(v) if v is not None and v != "" else None
            except (TypeError, ValueError):
                return None

        if "POWER" in status:
            state.power_on = str(status.get("POWER")).strip() in ("1", "1.0", "true")
        state.voltage = _f("VOLTAGE")
        state.amperage = _f("AMPERAGE")
        state.power_rate = _f("POWER_RATE")
        state.consump_total = _f("POWER_CONSUMP_TOTAL")
        state.consump_day = _f("POWER_CONSUMP_DAY")
        state.consump_month = _f("POWER_CONSUMP_MONTH")
        state.max_power = _f("MAX_POWER")
        if "SAFE_LOCK" in status:
            state.safe_lock = str(status.get("SAFE_LOCK")).strip() in ("1", "1.0")
        if "DEVICE_POWEROFF" in status:
            state.device_poweroff = str(status.get("DEVICE_POWEROFF")).strip().split(".")[0]
        if "ERROR_STATUS" in status:
            state.error_status = str(status.get("ERROR_STATUS"))
        return state

    async def async_send_command(
        self, device_id: str, cmd_name: str, cmd_param: str
    ) -> None:
        """下发单条控制指令（SET_POWER / SET_SAFE_LOCK / SET_MAX_POWER / SET_DEVICE_POWEROFF ...）。"""
        inner = {
            "actionCmdSerial": [
                {
                    "cmdName": cmd_name,
                    "cmdParam": str(cmd_param),
                    "isSelect": False,
                    "taskType": 0,
                }
            ],
            "serialId": "0",
            "deviceId": device_id,
            "iot_account": self._iot_account,
        }
        await self._post(EP_CTRL, inner)

    async def async_set_power(self, device_id: str, on: bool) -> None:
        """开关通断。"""
        await self.async_send_command(device_id, "SET_POWER", "1" if on else "0")

    async def async_set_safe_lock(self, device_id: str, on: bool) -> None:
        """童锁。"""
        await self.async_send_command(device_id, "SET_SAFE_LOCK", "1" if on else "0")

    async def async_set_max_power(self, device_id: str, watts: int) -> None:
        """最大功率（过载保护），0 表示不限制。"""
        await self.async_send_command(device_id, "SET_MAX_POWER", str(int(watts)))

    async def async_set_device_poweroff(self, device_id: str, mode: str) -> None:
        """断电记忆：0=关 1=开 2=记忆。"""
        await self.async_send_command(device_id, "SET_DEVICE_POWEROFF", str(mode))

    async def async_validate(self, device_id: str) -> bool:
        """校验 token/账号可用。"""
        await self.async_get_device_state(device_id)
        return True
