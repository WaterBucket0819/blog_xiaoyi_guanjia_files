# 博客步骤 ↔ 脚本 对照表

对照 `blog_xiaoyi_guanjia.md` 每一步,列出用到的脚本(均在 `scripts/` 下)及其作用。
源文件在 `decompiled/`、抓包在 `captures/`、最终集成在 `ha_integration_tianyi_smartplug/`。

---

## 第一步 · 侦察(翻数据目录 / SQLite / shared_prefs)

| 脚本 | 作用 |
|---|---|
| `dump.py` | 只读打开 App 的 SQLite 库(`appdata/*.db`),导出 `DeviceInfo` 等表,拿 `iotDeviceId`/`iotMac`/`model` 等 |
| `readcfg.py` | 解析 `config.xml`(见 `captures/cfg_now.xml`),提取 `iot_token`/`XYGJ_TOKEN`/`accessToken`/`LOGIN_REFRESH_TOKEN`/过期时间 |
| `parseui.py` | 解析 `uiautomator` 的 UI dump,输出可点击文本的屏幕坐标,辅助 adb 驱动 App |

## 第二步 · 抓包(HAR 分析)

| 脚本 | 作用 |
|---|---|
| `har1.py` | 统计 HAR 里各主机出现次数,快速定位云端域名 |
| `har2.py` | 抽取目标主机(`rest./api-xygj.189smarthome.com` 等)的请求体/响应体 |

抓包原始文件:`captures/203.195.93.61_2026_07_30_18_25_37.har`、`captures/rest.189smarthome.com_2026_07_30_20_14_18.har`

## 第三步 · 离线爆破(失败)

| 脚本 | 作用 |
|---|---|
| `brute_xygj_sign.py` | 穷举 `signature` 的 MD5 拼接字段顺序,试图对上抓包里的签名 |
| `brutekey.py` | 用一堆候选 AES 密钥/IV 去解捕获到的密文,穷举弱密钥 |
| `testdec.py` | 用运行时捕获到的候选 key/iv 试解 HAR 密文(验证是否为该密钥) |

## 第四步 · 动态 hook,被反调试打穿

| 脚本 | 作用 |
|---|---|
| `dl_tools.py` | 下载 frida-server / JRE 等工具 |
| `dl_florida.py` | 下载 Florida(frida 反检测魔改版) |
| `run_frida.py` | attach 正在运行的 App 并注入脚本(触发自 ptrace 反调试,超时) |
| `run_frida_spawn.py` | spawn 模式挂起启动 + 注入(约 1.2s 被壳杀) |
| `spawn_noscript.py` | 只 spawn 不注入,观察进程是否自杀(定位反调试触发点) |
| `probe.py` | 三种模式(noattach/attachonly/hook)对比,判断是"注入"还是"attach"触发查杀 |
| `capture.py` | spawn + 注入 `bypass.js`,尝试在被杀前抓到密钥 |
| `race.py` | spawn 后竞速注入(抢在自杀前跑完) |
| `run_capture2.py` | 经远程 gadget 端口运行 `capture2.js` |
| `bypass.js` | native 反-反调试:hook libc 的 `ptrace`/`exit`/`kill`,伪造 `TracerPid` |
| `bypass2.js` | 反 frida 检测:hook `strstr`/`memmem`,让扫描 `maps`/线程名找不到 frida 特征 |
| `hook.js` | 运行时 hook 加解密(`SecretKeySpec`/`IvParameterSpec`/`Cipher`)截 key/iv |
| `capmin.js` | `hook.js` 的精简版,只截 AES key/iv |
| `capture2.js` | crypto hook 变体,截 `SecretKeySpec`/`IvParameterSpec` |

## 第五步 · 从内存捞解密后的 dex(关键突破)

| 脚本 | 作用 |
|---|---|
| `dbgmaps.py` | 解析 `/proc/pid/maps`,定位 `[anon:dalvik-DEX data]` 匿名内存段 |
| `memsearch.py` / `memsearch2.py` / `memsearch3.py` / `memsearch4.py` | 在内存/dump 里按锚点字符串(`as34W6j0`/`partnerId` 等)定位所在内存段 |
| `memdump.py` | 按 maps 的地址范围用 `dd` 把内存段抠成 `.bin` |
| `dumpdexdata.py` | 专门抠 `[anon:dalvik-DEX data]` 段(硬编码地址范围) |
| `carve_fix.py` | 按 dex 魔数 `dex\n035\0` + 头部 `file_size` 从内存 bin 里切出独立 `.dex` |
| `dexgrep.py` | 在 dex 里统计关键字(`encryptParam`/`189smarthome`/`appSecret`…),挑出有料的 dex |
| `ctx.py` | 在 dump 区域里打印锚点字符串的上下文 |
| `sostr.py` | 从 so/dex 里提取可打印字符串 |

## 第六步 · 读代码 + so 分析(Unicorn 模拟)

| 脚本 | 作用 |
|---|---|
| `findfn.py` | 在 `libmsclib.so` 里反汇编定位目标函数(`sa54f3` 等) |
| `disasm.py` | 反汇编 so 指定地址的函数,读机器码 |
| `emu.py` | 用 Unicorn 离线模拟执行 so 函数,试图算出 AESKEY/IV/PARTNERSECRET(卡在 C++ 单例懒初始化) |

关键反编译源码:`decompiled/RequestBean.java`(加密+签名算法)、`decompiled/MonitorSoKeyTransform.java`(SO 密钥变换)

## 第七步 · Zygisk 注入,从根上绕过反调试(拿到密钥)

| 脚本 | 作用 |
|---|---|
| `dl_zf.py` | 下载 ZygiskFrida 模块 |
| `run_gadget.py` | 经 `adb forward` 连上 App 内的 frida-gadget 并注入脚本 |
| `run_rpc.py` | 连 gadget 跑 `readlogic.js`,只做 RPC 读值不 hook |
| `readlogic.js` | 读 `com.yueme.itvhome.logic.Logic` 的静态字段:`JIAJU_AESKEY`/`JIAJU_PARTNERID`/`JIAJU_PARTNERSECRET` |
| `keydump.js` | 调 `MonitorSoKeyTransform.transformSoContent` 取 `KJ_*` 系列密钥 |
| `race.js` | 竞速版:抢在查杀前调用 `transformSoContent` 取密钥 |

## 第八步 · 复现验证(离线打通全链路)

| 脚本 | 作用 |
|---|---|
| `dec_jiaju.py` | 用最终 `JIAJU_AESKEY` 解开 HAR 里的密文(8.1) |
| `parse_new_har.py` | 用密钥批量解密新一轮 HAR 的请求/响应 |
| `verifysig.py` | 按逆出的规则(排序 clientInfo + PARTNERSECRET)重算 MD5,和抓包签名比对(8.2) |
| `sig.py` | 单样本签名验证(8.2 的最小复现) |
| `explore_api.py` | 构造加密+签名请求、发到云端,探索/枚举接口(8.3) |
| `api_client_test.py` | 完整 Python 客户端:加密→签名→发请求→解密响应,纯脚本直连云端(8.3) |

## 最终 · Home Assistant 自定义集成

| 脚本/目录 | 作用 |
|---|---|
| `test_integration_api.py` | 绕过 HA 依赖,直接加载集成的 `api.py` 做离线联调 |
| `ha_integration_tianyi_smartplug/` | HA 自定义集成本体(switch/sensor/select/number + config_flow + coordinator + api) |
