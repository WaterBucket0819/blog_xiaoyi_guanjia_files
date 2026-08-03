# 一个 Web 渗透手第一次搞安卓逆向：把电信"小翼管家"智能插座接进 Home Assistant

写在前面：我是干 Web 渗透的，但安卓逆向说白了我就是个小白，Frida、dex、Zygisk 这些词以前只在别人的 writeup 里见过。这篇就是我从零开始、一路踩坑、把家里两个智能插座从只能用App控制搞到"纯Python直连云端、接进 Home Assistant"的完整过程。

全程只碰我自己买的设备、我自己的账号。文中出现的密钥、令牌都是我自有设备的，写博客时做了脱敏或标成"示例值"，请别拿去干坏事。

---

## 目标

家里有两个"美好家智能插座"，型号 `DL-SSMP01`，鸿雁代工的 WiFi 计量插座（能测功率、电压、电流、用电量那种）。问题是它只认中国电信的"小翼管家"App（包名 `com.yueme.itv`，版本 6.11.4）。我想要的：

- 不依赖那个 App
- 把插座接进 [Home Assistant](https://www.home-assistant.io/)（一个开源的智能家居中枢，可以自己写集成）
- 能开关，能读功率/电压/电流/用电量

手里的家伙：一台已经 root 的安卓真机（一加 PGKM10，Android 15，root 方案是 [KernelSU Next](https://kernelsu.org/)——一个基于内核的 Android root 方案），PC 上装了 adb、Python，还有 [Reqable](https://reqable.com/) 这个抓包工具（可以理解成手机版 + 桌面版的 Charles/Fiddler）。

思路一开始很朴素：抓包看看它和云端怎么聊天，把接口逆出来，然后我自己用 Python 冒充 App 去发请求不就完了嘛。真到干起来才知道，中间的坑一个接一个。

---

## 第一步：侦察，先搞清楚这插座到底跑的什么协议

> **对应脚本**（`blog_xiaoyi_guanjia_files/scripts/`）：`dump.py`（读 App SQLite 库拿设备信息）、`readcfg.py`（读 `config.xml` 里的 iot_token/令牌）、`parseui.py`（解析 UI dump 辅助定位）

渗透测试第一课永远是侦察（recon）。我不想上来就抓包瞎猜，先把 App 的老底翻一翻。因为手机 root 了，App 的私有数据目录 `/data/data/com.yueme.itv` 我可以直接进去看。

> 小白解释：安卓每个 App 的私有数据都放在 `/data/data/<包名>/` 下，正常情况下别的 App 和用户都读不到，只有 root 能随便翻。参考 [Android 数据和文件存储概览](https://developer.android.com/training/data-storage)。

用 adb（[Android Debug Bridge](https://developer.android.com/tools/adb)）翻目录：

```bash
adb shell
su
cd /data/data/com.yueme.itv
ls -la databases shared_prefs
```

### 从 SQLite 库里挖设备信息

`databases/DeviceDLocalData.db` 是个 [SQLite](https://www.sqlite.org/index.html) 数据库（安卓 App 最常用的本地存储）。我直接 pull 出来用 sqlite 命令看：

```bash
adb exec-out "su -c 'cat /data/data/com.yueme.itv/databases/DeviceDLocalData.db'" > DeviceDLocalData.db
sqlite3 DeviceDLocalData.db "SELECT * FROM DeviceInfo;"
```

`DeviceInfo` 表里两个插座的关键字段全在这：

- `deviceId`：App 内部用的 id
- `iotDeviceId`：形如 `00B019...`，这个才是云平台认的设备 id
- `iotMac`、`deviceSN`
- `model = DL-SSMP01`、品牌=鸿雁、category=计量插座
- `platformCode = 00`、家庭 `houseId = 256593548`

### 从 shared_prefs 里挖云端令牌

`shared_prefs/config.xml` 是安卓的键值对配置文件（[SharedPreferences](https://developer.android.com/reference/android/content/SharedPreferences)，就是 App 存小配置的 XML）。里面躺着一堆云端令牌：

- `iot_token`（也就是后面会反复出现的 `XYGJ_TOKEN`）
- `iot_account`、`accessToken`
- `LOGIN_REFRESH_TOKEN`、`accountId`
- `XYGJ_TOKEN_EXPIRES`：大约两周后过期（这个细节后面很重要，说明令牌不是永久的）

### 判断走哪条路

翻到这我心里就有数了：这玩意儿不是[涂鸦（Tuya）](https://www.tuya.com/)，不是 Zigbee，而是跑在**中国电信自己的"天翼智能生活 / CLife / 189smarthome"云平台**上（App 里图标资源的域名是 `staticcdn.189smarthome.com`，一眼电信）。

这就决定了我的路线：**没有现成的本地控制协议可蹭，只能走"抓 App 到云端的 HTTPS，把云接口逆出来"这条路。**

顺带我还发现个有意思的事：这 App 用了[爱加密（ijiami）](https://www.ijiami.cn/)加固（一个国内的 App 加固/壳厂商，专门防逆向），而且里面还塞了 Tuya、绿米 Lumi、Broadlink 好几家的 SDK。后来才明白这些都是干扰项——小翼管家是个"大杂烩"App，支持一堆品牌，我的插座只走电信自家那套 openapi。别被别的 SDK 带偏了。

---

## 第二步：抓包（这才是我的主场）

> **对应脚本**（`scripts/`）：`har1.py`（HAR 主机汇总）、`har2.py`（提取目标主机的请求/响应体）。抓包原始文件见 `captures/*.har`

侦察完就到我最熟的环节了。手机上装 Reqable 客户端，PC 上装 Reqable 桌面端，手机流量走过来。

关键一步：把 Reqable 的 CA 证书装成**系统证书**。

> 小白解释：MITM（中间人）抓 HTTPS，本质是抓包工具自己签一张证书冒充服务器。Android 7 以后，App 默认不信任"用户证书"，只信任"系统证书"。想让 App 的 HTTPS 被解密，就得把抓包工具的 CA 塞进系统证书目录。KernelSU 这种 root 方案可以很方便地做到（有专门的模块把用户证书挂载成系统证书）。原理见 [Android 网络安全配置](https://developer.android.com/privacy-and-security/security-config)。

装好证书，抓包，第一件让我惊喜的事：**这个 App 没做证书固定（certificate pinning）**，所以 HTTPS 明文直接可见，一分钱力气没花。

> 小白解释：[证书固定（certificate pinning）](https://owasp.org/www-community/controls/Certificate_and_Public_Key_Pinning)是 App 把服务器证书/公钥硬编码进去，哪怕你的 CA 是系统信任的，App 也只认它自己认的那张，从而挡住 MITM。很多金融、大厂 App 都做了。这个 App 没做，属于送分。

抓着抓着，几个核心接口浮出水面（主机是 `rest.189smarthome.com:9030` 和 `api-xygj.189smarthome.com`）：

- `POST /rest/openapi/1.0/device/ctrl` —— 开关控制
- `POST /rest/openapi/1.0/device/currentPower` —— 实时功率
- `POST /rest/openapi/3.0/device/info` —— 设备详情（开关状态 + 全部计量数据都在这）

### 请求体长啥样

我从 [HAR](https://en.wikipedia.org/wiki/HAR_(file_format)) 文件（HTTP Archive，抓包工具导出的标准 JSON 格式，把每条请求/响应完整记下来）里扒出一条真实请求体：

```json
{
  "access_token": "3b600bb7...",
  "encryptParam": "MmOJLsPU...(base64)",
  "partnerId": "507542b44f1511ea8f0a00ff52effd0b",
  "sequenceNo": "202607301824540008",
  "signature": "0d3c7c8d0c67d9c74e94311b4ea01113",
  "traceId": "1a702c10...",
  "clientInfo": {
    "apn": "WIFI",
    "appId": "as34W6j0",
    "channel": "01A0012",
    "deviceId": "c1e6e672...",
    "osType": "Android 15",
    "protocolVer": "1.0.0",
    "userAgent": "OnePlus-PGKM10",
    "version": "6.11.4"
  }
}
```

响应体也是一个套路：真正的业务数据都藏在一个叫 `encryptParam` 的字段里，也是密文。

看到这我就明白，抓包只是"看得见"，但"复现不了"。因为：

1. 真正的请求参数被 AES 加密成了 `encryptParam`
2. 另外有个 `signature`（一看就是 [MD5](https://en.wikipedia.org/wiki/MD5)，32 位十六进制）做防篡改

想自己构造请求，我必须搞到两样东西：**① AES 密钥；② signature 的拼接算法 + 里面的 secret。** 抓包给不了这些，它们在 App 的代码里。

---

## 第三步：卡壳一号——离线爆破，失败

> **对应脚本**（`scripts/`）：`brute_xygj_sign.py`（穷举签名拼接顺序）、`brutekey.py`（穷举 AES 密钥/IV）、`testdec.py`（用候选 key/iv 试解密文）

作为渗透的，第一反应当然是别急着逆向，先赌一把弱算法。我攒了一堆样本 `(sequenceNo, encryptParam, signature)`，写 Python 穷举各种 MD5 拼接顺序 + 常见密钥（空、partnerId、时间戳组合……）：

```python
import hashlib
from itertools import permutations

fields = {
    "access_token": "3b600bb7...",
    "sequenceNo": "202607301824540008",
    "traceId": "1a702c10...",
    "encryptParam": "MmOJLsPU...",
    "partnerId": "507542b44f1511ea8f0a00ff52effd0b",
}
target = "0d3c7c8d0c67d9c74e94311b4ea01113"

for combo in permutations(fields.values()):
    s = "".join(combo)
    if hashlib.md5(s.encode()).hexdigest() == target:
        print("HIT:", s)
```

跑了个遍，一个都没中。这说明 signature 里一定还掺了一个我不知道的 secret，光靠已知字段拼不出来。

顺手把 `encryptParam` base64 解码，看长度是不是 16 的倍数：

```python
import base64
raw = base64.b64decode("MmOJLsPU...")
print(len(raw), len(raw) % 16)  # 长度是 16 的倍数
```

结果长度正好是 16 的倍数——标准的 [AES](https://en.wikipedia.org/wiki/Advanced_Encryption_Standard)（分组密码，块大小 16 字节）。但密钥依旧不知道。

结论很清楚：**密钥和签名 secret 都在 App 的 Java 代码里，而 Java 代码被 ijiami 加固，`classes.dex` 是加密的，静态直接 jadx 打开只会看到一层壳。** 得想办法把真代码搞出来。

> 小白解释：安卓 App 的 Java 代码编译后打包成 [dex 文件](https://source.android.com/docs/core/runtime/dex-format)（Dalvik Executable，安卓虚拟机的字节码格式）。加固厂商会把真正的 dex 加密藏起来，运行时才解密加载，这样你直接解压 APK 是看不到真代码的。

---

## 第四步：卡壳二号——想动态 hook，被反调试打到怀疑人生

> **对应脚本**（`scripts/`）：
> - 工具下载：`dl_tools.py`、`dl_florida.py`
> - 运行/注入：`run_frida.py`、`run_frida_spawn.py`、`spawn_noscript.py`、`probe.py`、`capture.py`、`race.py`、`run_capture2.py`
> - Frida 脚本：`bypass.js`（native 反-反调试）、`bypass2.js`（反 frida 检测）、`hook.js`/`capmin.js`/`capture2.js`（运行时 hook 加解密）

既然静态看不到，那就动态搞。安卓逆向动态分析的头号神器是 [Frida](https://frida.re/)。

> 小白解释：[Frida](https://frida.re/docs/home/) 是个动态插桩（dynamic instrumentation）框架，能把你的 JavaScript 注入到目标进程里，运行时 hook 函数、改参数、读内存、调用任意方法。逆向里用它可以直接把内存里解密好的东西抠出来。用法通常是先把 [frida-server](https://frida.re/docs/android/) 推到手机上跑起来，PC 端用 `frida`/`frida-trace` 连上去。

我把 frida-server 推上去开干：

```bash
adb push frida-server /data/local/tmp/
adb shell "su -c 'chmod 755 /data/local/tmp/frida-server && /data/local/tmp/frida-server &'"
# PC 端
frida -U -n 小翼管家
```

- **attach 正在运行的 App** → 直接超时 `unexpectedly timed out while waiting for stop`。这是典型的**自 ptrace 反调试**：App 自己先 `ptrace` 了自己，别人就没法再 ptrace-stop 它了。

> 小白解释：[ptrace](https://man7.org/linux/man-pages/man2/ptrace.2.html) 是 Linux 的进程跟踪系统调用，调试器（gdb、frida）靠它来暂停/读取目标进程。而一个进程同时只能被一个 tracer 跟踪，所以 App"自己 ptrace 自己"就等于把调试器的位置占掉了，这是最经典的[反调试（anti-debugging）](https://www.apriorit.com/dev-blog/anti-debugging-techniques-on-android)手法之一。

- 改用 **spawn 模式**（让 frida 挂起启动 App、注入好再放行）→ App 每次都在大约 1.2 秒后"啪"地自杀。说明 ijiami 检测到 frida agent 注入了，二话不说杀进程。

```bash
frida -U -f com.yueme.itv --pause
```

- 换 [Florida](https://github.com/Ylarod/Florida)（frida 的反检测魔改版，把 frida 特征字符串、线程名之类的抹掉/改名，专门对付这种壳）→ 还是 1.2 秒死。
- 我写"反-反调试"脚本，能想到的招都上了：
  - hook libc 的 `exit`/`_exit`/`abort`/`kill`/`ptrace`
  - 拦 `syscall` 里的 `exit_group`
  - 伪造 `/proc/self/status` 里的 `TracerPid` 恒等于 0

> 小白解释：`/proc/<pid>/status` 里有个 [`TracerPid`](https://man7.org/linux/man-pages/man5/proc.5.html) 字段，正常是 0，一旦被调试器 attach 就变成调试器的 pid。反调试代码会去读它判断"我是不是正被调试"。所以很多绕过脚本会 hook 文件读取、把这个值改回 0。

  - hook `strstr`/`memmem`，让它扫 `maps`、线程名找 frida 特征时"什么都找不到"

```javascript
// 反-反调试脚本片段（示意）
Interceptor.attach(Module.getExportByName("libc.so", "ptrace"), {
  onEnter(args) {
    // PTRACE_TRACEME = 0，直接让它"成功"但啥也不干
    this.request = args[0].toInt32();
  },
  onLeave(retval) { retval.replace(0); }
});

// 让读取 /proc/self/status 时 TracerPid 永远是 0
const openPtr = Module.getExportByName("libc.so", "open");
// ... hook open/read，替换掉 TracerPid 行 ...

// 让扫描特征字符串的 strstr 找不到 frida
Interceptor.attach(Module.getExportByName("libc.so", "strstr"), {
  onEnter(args) { this.needle = args[1].readCString(); },
  onLeave(retval) {
    if (this.needle && /frida|gum|gadget/i.test(this.needle)) retval.replace(ptr(0));
  }
});
```

全试了个遍，**还是 1.2 秒死**。到这我基本判断：它要么是用内联的 `svc` 指令直接发系统调用退出（绕过了 libc，我 hook libc 根本拦不到），要么干脆有个外部看门狗进程在盯着、发现异常就从外面把它杀了——进程内怎么拦都没用。

> 小白解释：正常调用系统函数会经过 libc（比如 `exit()`），我 hook libc 就能拦住。但如果它直接用汇编 `svc #0`（ARM 上触发系统调用的指令）跳过 libc，或者用一个独立进程当"看门狗"来杀，那我在进程内部做的所有 hook 都白搭。

**动态 hook 这条路，被加固的反调试彻底堵死了。** 我在这卡了整整好久

---

## 第五步：换思路——不 hook 了，直接从内存里把解密后的 dex 捞出来（关键突破）

> **对应脚本**（`scripts/`）：`dbgmaps.py`（找 dalvik-DEX 匿名段）、`memsearch.py`/`memsearch2.py`/`memsearch3.py`/`memsearch4.py`（内存搜锚点）、`memdump.py`（dd 抠内存段）、`dumpdexdata.py`（抠 DEX 段）、`carve_fix.py`（按魔数切 dex）、`dexgrep.py`（按关键字过滤 dex）、`ctx.py`/`sostr.py`（字符串上下文/提取）

想了个问题：**反调试到底在防什么？** 它防的是"有人 ptrace 我、调试我、改我"。那——**如果我根本不 ptrace、不注入、不改它，只是"偷看"它的内存呢？**

我想一件事：

> ijiami 为了让 App 能跑，运行时一定会把真实 dex 解密到内存里（不然虚拟机没法执行）。而"从另一个 root 进程去读 `/proc/<目标pid>/mem` 这个文件"，本质只是**文件读取**，不需要 ptrace，也不会去设 `TracerPid`。所以那套反调试根本拦不住这种"被动读内存"。

> 小白解释：Linux 下每个进程的内存都以文件形式暴露在 [`/proc/<pid>/mem`](https://man7.org/linux/man-pages/man5/proc.5.html) 和 `/proc/<pid>/maps` 里。`maps` 是一张"内存地图"，列出进程有哪些内存段、地址范围、权限、名字；`mem` 则是这些内存的实际内容。root 权限下可以直接读（不过读 `mem` 通常仍需要能 ptrace 目标，实操中用 `dd` 走 root 直读内存段最稳）。这跟调试是两码事，反调试那套盯的是"谁在 trace 我"。

于是我改打法：**让 App 正常跑起来**（不挂 frida，反调试处于"睡眠"状态，因为没人惹它），然后从旁边悄悄把内存里的 dex 捞出来。

### 定位解密后的 dex 在内存哪块

先看内存地图，找匿名内存区：

```bash
adb shell "su -c 'cat /proc/$(pidof com.yueme.itv)/maps'" | grep -i dalvik
```

我盯上了名字叫 `[anon:dalvik-DEX data]` 的匿名内存段——这正是 [`InMemoryDexClassLoader`](https://developer.android.com/reference/dalvik/system/InMemoryDexClassLoader) 存放解密后 dex 的地方。

> 小白解释：`InMemoryDexClassLoader` 是安卓提供的一个类加载器，能直接从内存里（一个 `ByteBuffer`）加载 dex，不落磁盘。加固壳超爱用它——把 dex 解密到内存 buffer 里再喂给它，磁盘上永远看不到明文 dex。但内存里躲不掉。

### 把内存 dump 出来，再切成一个个 dex

用 `adb exec-out` + `dd` 把这些内存段按地址范围抠出来（`exec-out` 走的是二进制通道，不会被换行符污染，dump 二进制必须用它）：

```bash
# 对 maps 里每个 dalvik-DEX 段：start、end 地址算出 skip/count，用 dd 抠
adb exec-out "su -c 'dd if=/proc/$(pidof com.yueme.itv)/mem bs=1 skip=$((0x<start>)) count=$((0x<end> - 0x<start>)) 2>/dev/null'" > dump_seg.bin
```

拿到一堆内存二进制后，在 PC 上用 Python 按 dex 的魔数扫描切割。dex 文件开头是固定魔数 `dex\n035\0`（`64 65 78 0a 30 33 35 00`），而 dex 头里第 32 字节起的 `file_size` 字段告诉你这个 dex 有多大，照着切就行：

```python
import struct, glob

MAGIC = b"dex\n035\x00"

def carve(data, out_prefix):
    idx, n = 0, 0
    while True:
        i = data.find(MAGIC, idx)
        if i < 0:
            break
        # dex header: file_size 在偏移 32 处，4 字节小端
        file_size = struct.unpack_from("<I", data, i + 32)[0]
        if 0 < file_size <= len(data) - i:
            with open(f"{out_prefix}_{n}.dex", "wb") as f:
                f.write(data[i:i + file_size])
            n += 1
            idx = i + file_size
        else:
            idx = i + len(MAGIC)

for seg in glob.glob("dump_seg*.bin"):
    carve(open(seg, "rb").read(), seg)
```

> 小白解释：[dex 文件格式](https://source.android.com/docs/core/runtime/dex-format)开头 8 字节是魔数 `dex\n035\0`（035 是版本号，可能是 037/038/039 等），紧接着 checksum、signature，偏移 32 处是 `file_size`。靠"魔数定位 + file_size 切长度"就能从一大坨内存里把独立的 dex 一个个切出来。

切完，用关键字过滤，挑出真正有料的：谁包含 `encryptParam`、`chinatelecom`、`189smarthome`、`appSecret` 这些字符串，谁就是我要的。最后切出 **9 个**含关键字符串的 dex。

### jadx 反编译

把这 9 个 dex 丢进 [jadx](https://github.com/skylot/jadx)（把 dex/APK 反编译回近似 Java 源码的神器，逆向必备）。

```bash
jadx -d out_src dump_seg0_0.dex dump_seg1_2.dex ...
```

到这一刻，ijiami 那层壳，就被我用"从内存捞 dex"这招绕过去了。**核心心法：打不过反调试，就别跟它硬刚 ptrace，换成它防不到的被动读内存。**

---

## 第六步：读代码，定位算法和密钥来源

> **对应脚本/源码**：反汇编分析 `findfn.py`、`disasm.py`、`emu.py`（Unicorn 模拟执行 so）；关键反编译源码见 `decompiled/RequestBean.java`（加密+签名算法）、`decompiled/MonitorSoKeyTransform.java`（SO 密钥变换）

反编译出来的源码里，我很快定位到 `com.yueme.itvhome.bean.RequestBean`。它的构造函数里，插座 openapi 的算法白纸黑字全写着（我按理解还原一下逻辑）：

```java
// com.yueme.itvhome.bean.RequestBean（还原示意）
this.partnerId    = Logic.JIAJU_PARTNERID;
this.encryptParam = EncryptUtil.AESEncode(参数JSON, Logic.JIAJU_AESKEY);

String signStr = accessToken
               + sequenceNo
               + traceId
               + clientInfo.getJsonString()   // clientInfo 按 key 排序后的紧凑 JSON
               + encryptParam
               + Logic.JIAJU_PARTNERSECRET;

this.signature = md5Hex(signStr);              // 小写十六进制
```

拆开看，签名字符串的拼接顺序是：

```
signStr = access_token + sequenceNo + traceId + clientInfo(排序JSON) + encryptParam + PARTNERSECRET
signature = md5(signStr).hexdigest()   // 小写
```

这里有个之前爆破怎么都对不上的关键细节：`clientInfo.getJsonString()` 不是随便序列化，而是把 `clientInfo` 的字段按**键名排序**（用 [TreeMap](https://docs.oracle.com/javase/8/docs/api/java/util/TreeMap.html)，Java 里自动按 key 排序的 Map）后再输出**紧凑 JSON**（无空格）。难怪我之前拼字段顺序全错——它中间还夹了一段规范化排序的 JSON，外加一个我不知道的 `PARTNERSECRET`。

再看 AES：`EncryptUtil.AESEncode` 就是标准 AES，密钥是 `Logic.JIAJU_AESKEY`。

**但是**——这几个 `JIAJU_AESKEY`、`JIAJU_PARTNERSECRET` 在代码里**不是明文常量**！它们的最终来源是一个 native 库 `libmsclib.so`，通过 [JNI](https://developer.android.com/training/articles/perf-jni) 的 `RegisterNatives` 注册的函数（形如 `Helper.sa54f3()`）算出来的。

> 小白解释：[JNI（Java Native Interface）](https://developer.android.com/training/articles/perf-jni)是 Java 调用 C/C++ 原生代码的桥梁。正常 native 方法靠函数名约定去匹配，但可以用 [`RegisterNatives`](https://docs.oracle.com/javase/8/docs/technotes/guides/jni/spec/functions.html#RegisterNatives) 在运行时动态把某个 Java native 方法绑定到 `.so` 里任意一个 C 函数上——这样你光看 Java 层根本不知道它到底调了 `.so` 里哪个函数，是常见的藏密钥手法。

也就是说：**密钥被藏在 `.so` 里，运行时才解出来。** Java 层只是个门面。

我不死心，试过用 [Unicorn](https://www.unicorn-engine.org/)（一个轻量 CPU 模拟器，可以脱离真机、离线"跑"一段 `.so` 里的机器码，把返回值抠出来）离线模拟执行这些函数。

> 小白解释：[Unicorn Engine](https://www.unicorn-engine.org/) 能模拟 ARM/x86 等 CPU 指令，逆向里常用它"单独执行 so 里的某个函数"来还原算法，不用启动整个 App。

结果卡在一个 C++ 单例（singleton）的懒初始化上——那个函数依赖一个全局对象，而这对象要在别处先初始化好，我在模拟环境里没把它喂对，没跑通。又一个坑。

---

## 第七步：最终拿到密钥——用 Zygisk 注入，从根上绕过反调试

> **对应脚本**（`scripts/`）：`dl_zf.py`（下载 ZygiskFrida）、`run_gadget.py`/`run_rpc.py`（连 gadget 注入）、`readlogic.js`（RPC 读 `Logic` 静态密钥字段）、`keydump.js`/`race.js`（经 `MonitorSoKeyTransform` 取 KJ_* 密钥）

模拟执行不通，我回头再想动态。但 frida 明明被反调试杀了啊——除非，我能找到一种**根本不 ptrace 就把代码注进去**的注入方式。

> 小白解释：安卓所有 App 进程都是从一个叫 **zygote** 的母进程 fork 出来的。[Zygisk](https://github.com/topjohnwu/Magisk)（Magisk 的一个能力）和 [Zygisk Next](https://github.com/Dr-TSNG/ZygiskNext) 就是在 zygote fork 出 App 的那一刻把模块代码注入进去。关键是——这条注入路径**不走 ptrace**，因为它是"进程一出生代码就在里面了"，而不是"从外面 attach 一个已经在跑的进程"。[LSPosed](https://github.com/LSPosed/LSPosed) 则是基于它的 Java 层 hook 框架。

我用了 [ZygiskFrida](https://github.com/Dr-TSNG/ZygiskFrida) 这个模块：它在 zygote 层就把 [frida-gadget](https://frida.re/docs/gadget/)（frida 的另一种形态，不需要 frida-server，而是以 `.so` 形式被 App 自己加载）注入进目标 App，全程不 ptrace，所以那套反调试压根不触发。更妙的是它还会把注入进去的 `.so` 从 `/proc/self/maps` 里重映射隐藏掉，让壳扫内存也发现不了。

流程：

```
装 ZygiskFrida 模块 → 配置目标包名 com.yueme.itv → 重启手机
→ App 启动时 gadget 自动加载并监听端口 → PC 端 frida 连上去
```

```bash
# gadget 起来后（比如监听在某个端口），PC 直接连
frida -U Gadget
```

连上的那一刻，我知道反调试这道墙终于翻过去了。但——**又踩一个坑**，而且这个坑帮我想通了最后一个关键点：

> 只要我一"安装 Java 方法 hook"（也就是替换 ART 里的方法实现），App 立刻被杀；但如果我"只是调用/读取 Java 的值"，就啥事没有。

> 小白解释：[ART（Android Runtime）](https://source.android.com/docs/core/runtime)是安卓现在的运行时。frida 的 `Java.perform` 里做方法 hook，本质是改写 ART 里方法的入口（inline hook / 替换 ArtMethod）。ijiami 会周期性校验这些方法有没有被改过，一旦发现 ART inline hook 就杀进程。但"读一个静态字段的值""调用一个已有方法"并不会改动方法体，所以检测不到。

想通这点，策略就定了：**不 hook，只做 RPC，读静态字段。** 我不改它任何东西，只是隔着 frida 让它把自己内存里已经算好的密钥"念"给我听。

于是我直接去读 `com.yueme.itvhome.logic.Logic` 这个类的静态字段：

```javascript
Java.perform(function () {
  var Logic = Java.use("com.yueme.itvhome.logic.Logic");
  console.log("AESKEY       =", Logic.JIAJU_AESKEY.value);
  console.log("PARTNERID    =", Logic.JIAJU_PARTNERID.value);
  console.log("PARTNERSECRET=", Logic.JIAJU_PARTNERSECRET.value);
});
```

值全出来了（以下为我自有设备的示例值，已知悉风险）：

```
JIAJU_AESKEY       = "9h0PZugMiB7VUp5i59lbFQ=="   // base64，解出来正好 16 字节 → AES-128
JIAJU_PARTNERID    = "507542b44f1511ea8f0a00ff52effd0b"
JIAJU_PARTNERSECRET = "7e3e825f4f1511ea8f0a00ff52effd0b"
```

其中 `JIAJU_PARTNERID` 和我第二步抓包里看到的 `partnerId` **一模一样**——这就是最好的交叉验证，说明我拿对了。

密钥拿到手，插座这局基本已经赢了一大半。

---

## 第八步：复现验证（最有渗透味的收尾）

> **对应脚本**（`scripts/`）：`dec_jiaju.py`（用 AESKEY 解 HAR 密文，8.1）、`parse_new_har.py`（解密新 HAR）、`verifysig.py`/`sig.py`（签名算法验证，8.2）、`explore_api.py`/`api_client_test.py`（纯 Python 直连云端复现，8.3）

拿到密钥不等于成功，得能"离线复现"才算真拿下。这一步分三小步走，一步步把链路焊死。

### 8.1 先拿密钥解 HAR 里抓到的密文

`JIAJU_AESKEY` base64 解码后是 16 字节，AES-128。密文没有 IV、长度是 16 倍数，八成是 [ECB 模式](https://en.wikipedia.org/wiki/Block_cipher_mode_of_operation#Electronic_codebook_(ECB)) + [PKCS5/PKCS7 填充](https://en.wikipedia.org/wiki/Padding_(cryptography)#PKCS#5_and_PKCS#7)。用 [pycryptodome](https://pycryptodome.readthedocs.io/) 试一把：

```python
import base64
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

KEY = base64.b64decode("9h0PZugMiB7VUp5i59lbFQ==")   # 16 字节 → AES-128

def decrypt(enc_b64: str) -> bytes:
    ct = base64.b64decode(enc_b64)
    cipher = AES.new(KEY, AES.MODE_ECB)
    return unpad(cipher.decrypt(ct), 16)

print(decrypt("MmOJLsPU...").decode())
```

> 小白解释：[ECB](https://en.wikipedia.org/wiki/Block_cipher_mode_of_operation) 是最简单的分组模式，每 16 字节独立加密、不需要 IV——安全性其实不好（相同明文块出相同密文块），但很多 App 图省事就用它。填充用 PKCS5/PKCS7 把明文补齐到 16 的倍数。

完美解出明文 JSON。比如实时功率接口的明文：

```json
{"deviceId":"00B019...","iot_account":"52307cba..."}
```

开关控制接口的明文：

```json
{
  "actionCmdSerial": [
    {"cmdName": "SET_POWER", "cmdParam": "1", "...": "..."}
  ],
  "serialId": "0",
  "deviceId": "...",
  "iot_account": "..."
}
```

一眼看懂：`cmdParam` 里 `1` 是开、`0` 是关。

### 8.2 验证签名算法

光能解密还不够，还得能自己算出对的 `signature`，不然服务器不认。我拿一条真实开关请求，按第六步逆出来的拼接规则算 MD5，跟抓包里的 `signature` 比：

```python
import hashlib, json

def client_info_json(ci: dict) -> str:
    # 按 key 排序 + 紧凑输出，等价于 Java 那边的 TreeMap + 无空格 JSON
    return json.dumps(ci, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def sign(access_token, sequence_no, trace_id, client_info, encrypt_param, partner_secret):
    s = (access_token + sequence_no + trace_id
         + client_info_json(client_info) + encrypt_param + partner_secret)
    return hashlib.md5(s.encode("utf-8")).hexdigest()   # 小写

sig = sign(access_token, sequence_no, trace_id, client_info,
           encrypt_param, "7e3e825f4f1511ea8f0a00ff52effd0b")
assert sig == "0d3c7c8d0c67d9c74e94311b4ea01113"   # 和抓包一模一样
```

算出来的和抓包里的**一模一样**。签名算法验证通过。第三步爆破时死活对不上的坑，到这才算彻底填平——问题就出在那段"排序后的 clientInfo JSON"和那个藏在 so 里的 `PARTNERSECRET` 上。

### 8.3 完全脱离 App，自己发一条真请求

最后的临门一脚：不开 App、不抓包，纯 Python 自己拼一条 `currentPower` 请求，直接打到 `rest.189smarthome.com:9030`：

```python
import requests, json, time, base64
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

def aes_encode(obj: dict) -> str:
    data = json.dumps(obj, separators=(",", ":")).encode("utf-8")
    ct = AES.new(KEY, AES.MODE_ECB).encrypt(pad(data, 16))
    return base64.b64encode(ct).decode()

encrypt_param = aes_encode({"deviceId": "00B019...", "iot_account": "52307cba..."})
sequence_no = time.strftime("%Y%m%d%H%M%S") + "0008"
body = {
    "access_token": ACCESS_TOKEN,
    "encryptParam": encrypt_param,
    "partnerId": "507542b44f1511ea8f0a00ff52effd0b",
    "sequenceNo": sequence_no,
    "traceId": trace_id,
    "clientInfo": CLIENT_INFO,
}
body["signature"] = sign(ACCESS_TOKEN, sequence_no, trace_id,
                         CLIENT_INFO, encrypt_param,
                         "7e3e825f4f1511ea8f0a00ff52effd0b")

r = requests.post("https://rest.189smarthome.com:9030/rest/openapi/1.0/device/currentPower",
                  json=body, timeout=10)
# 响应里的 encryptParam 再用 decrypt() 解开
print(decrypt(r.json()["encryptParam"]).decode())
```

服务器乖乖返回，解密出来是真实数据：

```json
{
  "powerInfo": {
    "voltage": "239.30",
    "amperage": "0.11",
    "powerRate": "25.59",
    "powerConsumpDay": "0.6",
    "powerConsumpTotal": "100.0"
  }
}
```

整条链路——构造参数 → AES 加密 → 排序拼接 → MD5 签名 → 发请求 → 解密响应——**全部打通**。这一刻是真爽，跟拿下一个站的感觉一样。

后来我又发现 `device/info` 这一个接口就能一次性拿到全套状态：开关状态 `POWER`、电压/电流/功率、日/月/总用电量、最大功率、童锁、断电记忆等等。又顺手抓了三个设置命令补齐控制能力：

- `SET_SAFE_LOCK`：童锁
- `SET_MAX_POWER`：最大功率
- `SET_DEVICE_POWEROFF`：断电记忆

---

## 最终落地：写成 Home Assistant 自定义集成

> **对应脚本/目录**：`test_integration_api.py`（离线联调集成的 `api.py`）、`ha_integration_tianyi_smartplug/`（HA 集成本体：switch/sensor/select/number + config_flow + coordinator + api）

有了这套"加密 + 签名 + 接口"的完整算法，剩下的就是我熟悉的写代码了。我写了一个 [Home Assistant 自定义集成](https://developers.home-assistant.io/docs/creating_component_index/)（纯 Python 直连电信云，**运行时不再需要 App、不需要 root、不需要常驻抓包**），把两个插座接进 HA：

- 开关（switch）
- 功率 / 电压 / 电流 / 用电量（sensor）
- 童锁、最大功率、断电记忆（配置项）

> 小白解释：[Home Assistant 自定义集成](https://developers.home-assistant.io/docs/creating_component_index/)就是一个放在 `custom_components/` 下的 Python 包，实现约定好的接口（`DataUpdateCoordinator` 拉数据、`entity` 暴露实体），HA 就能把你的设备当原生设备一样管理。这活儿对写过后端的人毫无门槛。

唯一要留心的是第一步就注意到的：`XYGJ_TOKEN` 大约两周过期，所以集成里得用 `LOGIN_REFRESH_TOKEN` 做自动续期，不然过阵子就掉线了。

---

## 复盘：几个坑，和当时是怎么想通的

这次最大的收获不是拿到密钥，而是几处"卡死→换思路"的过程。挑几个逆向小白最容易栽的说说：

1. **别一上来就逆向。** 先翻数据目录、先抓包侦察，往往能省一大半力气。我如果不先侦察，都不知道它是电信自家云、不知道该逆哪几个接口。

2. **爆破对不上，不一定是顺序错，可能有你看不见的料。** signature 里既藏了"排序后的 clientInfo JSON"，又藏了个 so 里的 `PARTNERSECRET`。离线爆破不出来时，要意识到"缺料"，转去搞代码，而不是继续穷举。

3. **打不过反调试，就别硬刚 ptrace。** 我在 frida 的 attach/spawn、Florida、各种反-反调试脚本上耗了最久，全是死路。真正的破局点是想通"反调试防的是 trace，不是被动读内存"，改成从 `/proc/pid/mem` 捞解密后的 dex——它防不到这招。

4. **静态和动态可以配合。** 静态（dump dex + jadx）让我看清了算法结构和"密钥来自 so"这个事实；动态（Zygisk 注入 + 只读不 hook）让我拿到 so 运行时才算出的具体值。两者缺一不可。

5. **hook 会被杀，读值不会。** 想通"改方法体会被 ART 校验杀掉，但读静态字段/调方法不会"这一点，是最后拿到密钥的关键。有时候最"笨"的办法（就念个值给我）才是能活下来的办法。

对一个只会 Web 渗透的人来说，这一趟等于把安卓逆向的地图从头蹚了一遍：adb、加固壳、dex 格式、内存 dump、jadx、JNI、Frida、反调试、Zygisk……每一个都是现学现卖踩过来的。踩坑归踩坑，最后能让家里插座彻底"为我所用"、干干净净接进 Home Assistant，值了。

---

*免责声明：本文仅记录对本人自有设备的安全研究与互操作性探索，用于学习交流。文中密钥、令牌均为作者自有设备的示例值并已脱敏，请勿用于任何未授权的场景。*
