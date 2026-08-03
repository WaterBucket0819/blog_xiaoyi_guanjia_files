import asyncio, sys, os, importlib.util
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import aiohttp

# 直接按文件加载 api.py，避免触发包 __init__ 的 homeassistant 依赖
_spec = importlib.util.spec_from_file_location(
    "tianyi_api", os.path.abspath(r"custom_components/tianyi_smartplug/api.py")
)
# api.py 内部使用相对导入 .const，需先注册一个轻量包
import types
pkg = types.ModuleType("tianyi_smartplug")
pkg.__path__ = [os.path.abspath("custom_components/tianyi_smartplug")]
sys.modules["tianyi_smartplug"] = pkg
const_spec = importlib.util.spec_from_file_location(
    "tianyi_smartplug.const", os.path.abspath(r"custom_components/tianyi_smartplug/const.py")
)
const_mod = importlib.util.module_from_spec(const_spec); const_spec.loader.exec_module(const_mod)
sys.modules["tianyi_smartplug.const"] = const_mod
api_spec = importlib.util.spec_from_file_location(
    "tianyi_smartplug.api", os.path.abspath(r"custom_components/tianyi_smartplug/api.py")
)
api_mod = importlib.util.module_from_spec(api_spec)
sys.modules["tianyi_smartplug.api"] = api_mod
api_spec.loader.exec_module(api_mod)
TianyiCloud = api_mod.TianyiCloud

ACCESS_TOKEN = "3b600bb740e6438cb0ea35e16d198c2f"
IOT_ACCOUNT = "52307cba5e754a879e4238fce0a42d0e"
DEVS = {
    "卧室": "00B0190002030210807182847897219369",
    "厨房": "00B0190002030210800212811450138661",
}

async def main():
    async with aiohttp.ClientSession() as s:
        c = TianyiCloud(s, ACCESS_TOKEN, IOT_ACCOUNT)
        for name, did in DEVS.items():
            try:
                st = await c.async_get_device_state(did)
                print(f"[{name}] online={st.online} power_on={st.power_on} "
                      f"W={st.power_rate} V={st.voltage} A={st.amperage} "
                      f"day={st.consump_day}kWh total={st.consump_total}kWh "
                      f"max={st.max_power}W lock={st.safe_lock} poweroff={st.device_poweroff}")
            except Exception as e:
                print(f"[{name}] ERROR {type(e).__name__}: {e}")

asyncio.run(main())
