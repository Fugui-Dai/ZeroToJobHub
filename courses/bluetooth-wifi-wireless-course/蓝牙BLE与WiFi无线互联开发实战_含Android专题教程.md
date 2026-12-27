# 蓝牙（Classic / BLE）与 Wi-Fi 无线互联开发实战（含 Android 专题）（24 课 + 2 附录）

> **官方规范与权威文档直链**：[Bluetooth SIG 技术规范](https://www.bluetooth.com/specifications/specs/) · [Android 蓝牙开发文档](https://developer.android.com/develop/connectivity/bluetooth) · [Android BLE 指南](https://developer.android.com/develop/connectivity/bluetooth/ble/ble-overview) · [Android Wi-Fi 开发文档](https://developer.android.com/develop/connectivity/wifi) · [Android Wi-Fi Direct (P2P)](https://developer.android.com/develop/connectivity/wifi/wifip2p) · [ESP-IDF 无线文档](https://docs.espressif.com/)
> **最高无线电与安全合规红线**：本课程**仅用于合法设备互联、物联网配网与 Android/嵌入式通信开发**！严禁涉及任何 Wi-Fi 密码破解、未授权抓包嗅探、伪造钓鱼热点（Evil Twin）、蓝牙跟踪骚扰或无线电信号干扰（Jamming）！发射射频产品商用须符合当地无线电型号核准（如 SRRC/FCC/CE）。

> **前置知识与本课定位**：概念与选型零基础可懂；Android 代码实战建议配合 [《Android 基础与 Framework》](../android-framework-course/android_framework_course.html)、[《Kotlin 零基础》](../kotlin-zero-to-job/Kotlin_零基础到精通与跨平台实战教程.html) 或 [《物联网 IoT》](../iot-internet-of-things-course/物联网IoT_全链路零基础到工程教程.html)。同时完美衔接 [《车载互联投屏开发》](../car-projection-dev-course/车载互联投屏开发_AndroidAuto_CarPlay_CarLife_HiCar教程.html)！

## 阶段一：无线通信全景与选型（第 1–4 课）
### 第 1 课 `【零基础必修】` 协议选型器 & Android 权限速查
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `wireless_chooser_lab`。
### 第 2 课 `【核心必学】` 为什么不能“啥都用 Wi-Fi”或“啥都用蓝牙”？
记住黄金三角：**功耗 × 吞吐带宽 × 传输距离**！手环/传感器要省电选 **BLE**；听歌通话选 **Classic BT**；传高清画面/OTA 固件选 **Wi-Fi**；无路由器直连高速投屏选 **BT 握手 + Wi-Fi P2P/5GHz AP**！
### 第 3 课 `【核心必学】` `2.4 GHz` 拥堵真相与抗干扰直觉
Wi-Fi（2.4G）、蓝牙、Zigbee、微波炉全挤在 `2.4 GHz` 这一条狭长马路上！蓝牙靠 **跳频技术（FHSS）** 躲干扰；高带宽实时投屏/视频强烈优先切 **`5 GHz`** 频段！
### 第 4 课 `【核心必学】` 无线连接稳定性第一法则：**必须设计超时与断线重连状态机**
有线插紧了几乎不掉；无线穿墙/经过微波炉/离开车门必定会掉包断线！业务层协议必须自带 **序号、CRC/校验、ACK 重传、幂等与指数退避重连**。

## 阶段二：蓝牙 Classic 与 BLE 核心原理通关（第 5–10 课）
### 第 5 课 `【核心必学】` 经典蓝牙 Profile：`A2DP`、`HFP`、`AVRCP`、`SPP`
- `A2DP`：高品质单向音乐流；`HFP`：双向车载免提通话；`AVRCP`：切歌/音量控制；`SPP`：虚拟串口透传（老打印机/OBD 常见）。
### 第 6 课 `【核心必学】` BLE 角色：`Central`（中心/手机） vs `Peripheral`（外设/手环）
外设发 **广播包（Advertising，传统 31 字节极短！）**；手机扫到后发起连接变成主从关系。
### 第 7 课 `【核心必学】` **`GATT` 层级模型（背下这 4 层就通了！）**
```text
Profile（应用规范，如心率）
  └── Service（服务，UUID 如 0x180D）
        └── Characteristic（特征值：Read / Write / Notify / Indicate）
              └── Descriptor（描述符，如开关通知的 CCCD = 0x2902！）
```
### 第 8 课 `【核心必学】` `Notify` vs `Indicate` 与 **`MTU` 分包**
- `Notify`：外设主动推数据，不需确认（快，心率/运动高频用）；`Indicate`：需对方 ACK（稳，关键配置用）；
- 默认 `ATT MTU = 23`（单包有效数据仅 **20 字节！**），连接后务必请求协商更大 MTU（如 247/512）并自己做好 **协议分包与粘包重组**！
### 第 9 课 `【核心必学】` 配对（Pairing）、绑定（Bonding）与安全加密
警惕无密码保护的明文特征值（任何人靠近都能连上乱写指令！）——涉及门锁、车控、健康敏感数据必须启用加密配对与双向鉴权！
### 第 10 课 `【核心必学】` 经典组合拳：**BLE 给智能设备“配网”连 Wi-Fi**
手机 BLE 连上新买台灯/摄像头 → 加密写入家里路由器的 SSID + 密码 → 设备切入 Wi-Fi STA 模式连网汇报成功（记得配网完关闭配网模式防劫持！）。

<details>
<summary>自测：为什么刚连上 BLE 设备直接往一个 Characteristic 写入 100 字节 JSON 字符串常常失败或被截断？</summary>
传统 BLE 默认 ATT MTU 为 23 字节，单次有效载荷仅 20 字节！必须先协商更大 MTU（注意硬件双方上限），并设计应用层分片/重组与校验机制。
</details>

## 阶段三：Wi-Fi（802.11）核心原理通关（第 11–14 课）
### 第 11 课 `【核心必学】` `2.4 GHz` / `5 GHz` / `6 GHz` 与信道规划
2.4GHz 只有 **`1 / 6 / 11`** 三个互不重叠信道（穿墙好但慢且拥堵）；5GHz 带宽大、干扰少（车载无线投屏首选！）；6GHz（Wi-Fi 6E/7）延迟极低但穿墙更弱。
### 第 12 课 `【核心必学】` 三大工作模式：`STA`、`SoftAP`、`Wi-Fi Direct (P2P)`
- `STA`（客户端）：连家里路由器；
- `SoftAP`（热点）：设备自己开 Wi-Fi 给手机连（无网配网/行车记录仪！）；
- **`Wi-Fi Direct (P2P)`**：两台设备不经过路由器直接点对点高速互联（投屏/隔空快传主力！）。
### 第 13 课 `【核心必学】` 局域网自动发现：`mDNS` / `NSD`
告别逼用户输入 `192.168.4.123`！设备广播 `_myservice._tcp.local`，手机零配置秒发现！
### 第 14 课 `【核心必学】` Wi-Fi 安全底线：`WPA2` vs `WPA3` 与拒绝 `WEP/开放无密`
商用产品严禁使用早已秒破的 `WEP` 或默认通用弱密码（如所有设备热点密码都是 `12345678`！）。

## 阶段四：**Android 蓝牙与 Wi-Fi 开发重磅专题**（第 15–21 课）

### 第 15 课 `【核心必学】` **Android 12+（API 31）蓝牙权限适配生死线**
**历史巨坑**：Android 11 及以下扫蓝牙必须申请 `ACCESS_FINE_LOCATION` 且系统定位开关得打开！**Android 12+** 拆分出 3 个全新运行时权限：

```xml
<uses-permission android:name="android.permission.BLUETOOTH_SCAN"
    android:usesPermissionFlags="neverForLocation" />
<uses-permission android:name="android.permission.BLUETOOTH_CONNECT" />
<uses-permission android:name="android.permission.BLUETOOTH_ADVERTISE" />
```

切记：**如果只是连设备不需要推断地理位置，加上 `neverForLocation` 用户体验更好且审核更易过！**


### 第 16 课 `【核心必学】` Android BLE 扫描最佳实践（防被系统限流封杀！）
- **按 `ScanFilter`（Service UUID）精准过滤**，别无脑空扫所有附近设备！
- 扫描极耗电，**找到目标立刻 `stopScan()`**，并设 10–15 秒扫描超时；
- **Android 隐形限制**：30 秒内启停扫描超过 5 次会被系统静默限流导致扫不到任何设备！


### 第 17 课 `【核心必学】` Android **`BluetoothGatt` 四大血泪深坑**
1. **单线程串行操作坑（第 1 杀手！）**：`readCharacteristic`、`writeCharacteristic`、`writeDescriptor` **必须等上一次回调（`onCharacteristicWrite` 等）返回后才能发下一条！** 连续连发 3 条写操作，后 2 条会被系统 **静默丢弃返回 false！** 务必自己写一个 **指令串行队列**！
2. **开 Notify 必须做两步**：先 `gatt.setCharacteristicNotification(ch, true)`，**还要向 `0x2902` (CCCD) Descriptor 写入 `ENABLE_NOTIFICATION_VALUE`！**
3. **Android 13 (API 33+) 新签名**：写特征值/描述符改用带 `ByteArray` 与 `writeType` 参数的新重载方法，别只用已弃用老 API！
4. **防泄漏**：断开后务必调用 **`gatt.close()`**（Android 系统全局 GATT 客户端连接数极其有限，漏关几次后全 App 再也连不上蓝牙！）。


### 第 18 课 `【核心必学】` Android 经典蓝牙（`BluetoothSocket`）与后台重连
SPP 连接 `socket.connect()` 是**阻塞调用**，必须放 IO 线程，且连接前先 `cancelDiscovery()`（扫描期间连经典蓝牙速度暴跌且易失败！）；监听 `ACTION_ACL_DISCONNECTED` 与 `ACTION_STATE_CHANGED`。


### 第 19 课 `【核心必学】` **Android Wi-Fi 新旧 API 分水岭（Android 10+！）**
从 Android 10 (API 29) 起，**系统禁止普通 App 随意开关系统 Wi-Fi 或用老 `addNetwork()` 强切网络！**

- **临时点对点连设备热点（如行车记录仪/打印机）**：使用 **`WifiNetworkSpecifier` + `ConnectivityManager.requestNetwork()`**；
- **推荐系统保存并自动连商业 Wi-Fi**：使用 **`WifiNetworkSuggestion`**；
- **重要坑点**：连上了一个 **不能上外网的设备热点** 后，Android 会觉得“它没网”而偷偷把你的 HTTP/Socket 流量仍切回 4G/5G 蜂窝网！**务必调用 `connectivityManager.bindProcessToNetwork(network)`（或用 `network.socketFactory`）** 才能真正通设备！


### 第 20 课 `【核心必学】` Android `WifiP2pManager`（Wi-Fi Direct）与 `NsdManager`
通过 `discoverPeers()` → `connect()` → `requestConnectionInfo()` 拿到 `groupOwnerAddress` 建立高速 TCP/UDP 通道；配合 `NsdManager` 做零配置局域网服务发现。


### 第 21 课 `【进阶精通】` **串联车载投屏：无线 Android Auto / CarPlay / HiCar 怎么连的？**
全行业通用双通道套路：
1. 上车瞬间 **手机通过蓝牙 Classic / BLE 自动重连车机**；
2. 在加密蓝牙通道里完成 **身份认证 + 交换车机 5GHz Wi-Fi AP/P2P 凭据**；
3. 手机静默连上车机 5GHz Wi-Fi 通道，起低延迟视频/音频流（**蓝牙仅保活控制或通话，画面全部走 Wi-Fi！**）。

<details>
<summary>自测：在 Android 开发里连上了一个没有互联网的设备热点（如相机或车载盒子），但发起 Socket/HTTP 请求却总是超时失败，最常见原因是什么？</summary>
Android 系统检测到该 Wi-Fi 无外网连通性，默认仍会把应用请求路由到 4G/5G 蜂窝网络！必须通过 ConnectivityManager 拿到对应 Network 对象，用 bindProcessToNetwork(network) 或 network.socketFactory 指定走该局域网连接。
</details>

## 阶段五：安全、抓包调试与通关实战（第 22–24 课）
### 第 22 课 `【核心必学】` 无线调试合法工具：Android `btsnoop_hci.log` 与 `nRF Connect`
开发自研设备时，用 Nordic 官方免费 App `nRF Connect` 直接核对 Service/Characteristic/UUID/Notify 是否符合预期；Android 开发者选项可导出自己的 `HCI` 蓝牙日志配合 Wireshark 排查握手与断连原因码（如著名的 **`status=133`** 常见于连接竞态/距离过远/未 `close()`！）。
### 第 23 课 `【核心必学】` 无线安全加固底线
禁用无加密敏感控制特征值、拒绝出厂固定通用 Wi-Fi 热点密码、配网凭据加密传输且不写进明文 Logcat 日志！
### 第 24 课 `【通关实战】` Android BLE 串行队列 & Wi-Fi 局域网绑定设计清单
完成一页架构设计：含 `Android 12+ 权限检查流程 → ScanFilter 扫描超时 → GATT 串行命令队列 → MTU 协商 → CCCD Notify → 断线释放 gatt.close()` 完整状态机！

<details>
<summary>自测：为什么 Android BLE 开发里连着调 3 次 gatt.writeCharacteristic() 后 2 次经常完全没反应？</summary>
Android 底层蓝牙栈同一时刻只允许 1 个未完成的 GATT 异步操作。必须把读写指令放进队列，等到上一次 onCharacteristicWrite / Read 回调触发后再出队发送下一条！
</details>

## 附录
### 附录 A 无线互联核心参数速查表
| 协议 | 频段 | 典型吞吐 | 典型功耗 | 典型场景 |
| --- | --- | --- | --- | --- |
| **BLE** | 2.4 GHz | kbps–~1Mbps | 极低 | 穿戴、传感器、配网、握手 |
| **Classic BT** | 2.4 GHz | 1–3 Mbps | 中 | 耳机音频、通话、SPP 串口 |
| **Wi-Fi 2.4G** | 2.4 GHz | 数十–数百 Mbps | 较高 | 智能家居、远距离穿墙 |
| **Wi-Fi 5G / P2P** | 5 GHz | 数百 Mbps–Gbps | 高 | 投屏、高清图传、快传 |

### 附录 B 6 大 Android 无线开发高频坑点排错
1. **`status=133` 连接失败**：避免并发连接、确认断开调过 `gatt.close()`、主线程发 `connectGatt` 较稳且可重试 1–2 次。
2. **开 Notify 收不到数据**：漏写 `0x2902` (CCCD) Descriptor！
3. **连续发写指令丢包**：缺少 GATT 串行操作队列！
4. **Android 12+ 崩溃 `SecurityException`**：漏申请 `BLUETOOTH_SCAN` / `BLUETOOTH_CONNECT`。
5. **Android 10+ 切设备热点失败或请求超时**：改用 `WifiNetworkSpecifier` + `bindProcessToNetwork(network)`。
6. **BLE 扫描什么都扫不到**：查定位权限/开关（旧系统）、`neverForLocation`、或 30 秒内反复启停超 5 次被限流。

### 附录 C：可运行阶梯实验与验收指南（含失败路径）

#### C1 诚实证据边界声明

- 本附录的 **BLE 广播 AD 解析 + MTU 分包/吞吐 Python 标准库脚本**是本机 Python 3 实跑输出；**本机没有 Android 真机，也没有 BLE 外设/蓝牙芯片**，所有 Android API 写法与数值只是按官方文档的教学示例——**未在真机无线芯片上执行/未测实吞吐**，API 细节以 Android 官方最新文档为准。
- 本课 `prereq_level=需先修`。吞吐数字带「假设」字样，不能当你的设备的实测值。

#### C2 阶梯实验（4 个递进：广播解码 → MTU 分包 → 权限矩阵 → 断连排查）

**实验 1（Python 直跑）：解析一段 BLE 广播 AD Structure（[len][type][data]）**

```python
# ble_mtu_lab.py — 只用标准库 math
import math

def parse_adv(buf: bytes):                    # BLE 广播 = 串起来的 AD Structure
    out = []; i = 0
    while i < len(buf):
        ln = buf[i]                           # 本 AD 结构长度（含 type 1 字节）
        typ = buf[i+1]; data = buf[i+2:i+1+ln]
        out.append({"len": ln, "type": hex(typ), "data": data.hex()})
        i += ln + 1
    return out

raw = bytes.fromhex("02010608094d7950686f6e6503030d18")  # Flags + 名字 MyPhone + 0x180D
for i, ad in enumerate(parse_adv(raw)):
    print("AD%d: len=%d type=%s data=%s" % (i, ad["len"], ad["type"], ad["data"]))
```

**预期输出（本机实跑）**：`AD0: len=2 type=0x1 data=06`、`AD1: len=8 type=0x9 data=4d7950686f6e65`、`AD2: len=3 type=0x3 data=0d18`。
**含义**：0x01=Flags，0x09=Complete Local Name（hex 读出 `MyPhone`），0x03=16 位 Service UUID 列表（`0d18` 小端 = 0x180D 心率服务）。**失败路径**：把长度字节当数据跳过/大小端读反 → UUID 认错；广播超 31 字节必须截短（Legacy Adv ≤31B），塞不下改 Scan Response 或扩展广播。

**实验 2（Python 直跑）：ATT MTU 分包 / 吞吐估算**

```python
def split_mtu(total: int, mtu: int):          # ATT 头占 3 字节 → 有效 payload = mtu-3
    payload = mtu - 3
    return payload, math.ceil(total / payload)

for mtu in (23, 247, 512):
    p, n = split_mtu(100, mtu)
    print("payload=100B MTU=%d: payload/包=%d 包数=%d" % (mtu, p, n))
print("超长不分包失败: 50B 塞进 MTU23 的 1 包? 50 > 20 → 必须分成 3 包")
print("吞吐粗算: MTU247 payload244B ×6包/连接间隔÷7.5ms = %.1f KB/s" % (244*6*1000/7.5/1024))
print("同式 MTU23 payload20B ×1/15ms = %.1f KB/s" % (20*1*1000/15/1024))
```

**预期输出**：`MTU23 → payload 20 包数 5`、`MTU247 → 244 包数1`、`MTU512 →509 包数1`；`吞吐粗算 ... 190.6 KB/s`；`MTU23 ... 1.3 KB/s`。
**失败路径**：把 50 字节一次性写 `writeCharacteristic` 到 MTU23 连接 → 超过 20B payload，**必须自己按 `MTU-3` 分包**（Android `requestMtu(247)` 先协商）；不分包会写失败/被截断。吞吐是「假设每连接间隔 6 包/7.5ms」的估算，**不是实测**。

**实验 3：Android 运行时权限矩阵（API 31+ vs 旧版）**

| 场景 | Android 12+ (API 31+) | Android 11 及以下 |
|---|---|---|
| 扫描 BLE | **`BLUETOOTH_SCAN`**（运行时）+ 只需连设备不需定位则声明 **`neverForLocation`** | `ACCESS_FINE_LOCATION` 运行时 + 系统定位开关打开 |
| 连接/读 GATT | **`BLUETOOTH_CONNECT`**（运行时） | 通常只需 `BLUETOOTH`/`BLUETOOTH_ADMIN`（普通权限） |
| 广播外设 | `BLUETOOTH_ADVERTISE`（运行时） | 同上旧普通权限 |
| 不申请 | 漏申请 → SecurityException 或扫描空；API31+ 可 `neverForLocation` | 没开定位开关 → 扫描空 |

**失败路径**：只把权限写进 Manifest 没做运行时 `requestPermissions`→直接异常/扫空；API31+ 还用 `ACCESS_FINE_LOCATION`（不申请新权限）→ 被拒；`neverForLocation` 声明后断言无法推地理（Google 审核要求，不能说“靠它猜位置”）。

**实验 4：常见断连/配对/扫描为空排查**：`GATT 133`（Android GATT_ERROR）→ 常见是 1) 扫描期间连（先 `stopScan`）2) 未串行化 GATT 操作 3) 连接超时/信号弱；重试前 `gatt.close()`。**权限**→查上表 + 系统定位开关/蓝牙开；**省电**→厂商后台杀进程→白名单/前台服务；**2.4GHz 干扰**→Wi-Fi 2.4G、微波炉、多设备，用 5GHz Wi-Fi/缩短距离；**扫描为空**→加 `ScanFilter(Service UUID)` 不对/超过 30 秒 5 次扫描被限流→ `stopScan` 冷却。**排查命令**：`adb logcat | grep -iE 'Bluetooth|GATT'`、`adb shell dumpsys bluetooth_manager`、nRF Connect。

#### C3 常见翻车排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
|---|---|---|---|
| 扫描一直空 | 权限缺/扫描超限/过滤错 | 看 `adb logcat`；查 `BLUETOOTH_SCAN` 是否授 | requestPermissions + 30秒≤5次扫描+ScanFilter |
| GATT 返回 133 | 扫描没停就 connect / GATT 操作并发 | logcat 搜 133、看调用时序 | stopScan 后再连；GATT 操作串行队列；失败 gatt.close() |
| API31 一调就 SecurityException | 漏运行时 `BLUETOOTH_CONNECT/SCAN` | 看 logcat SecurityException | 运行时 requestPermissions；加 neverForLocation（不是定位用途） |
| 写特征值失败/漏包 | payload 超 MTU-3 未分包 | 打 log 看 mtu/长度 | requestMtu(247) 并按 MTU-3 分包重发 |
| 息屏几分钟就断 | 省电/后台限制 | `adb shell dumpsys deviceidle whitelist` | 前台服务 + 关省电优化/白名单 |
| 安卓10+ 热点连接仍走4G | 未绑定网络 | 看 `ConnectivityManager` 网络绑定 | `bindProcessToNetwork`/`network.socketFactory` |

#### C4 验收自测题（4 题，先答再看）

<details>
<summary>1. 100 字节 payload，MTU 23 要分几包？MTU 247 呢？</summary>
MTU23：每包 ATT 有效 payload=MTU−3=20B → `ceil(100/20)=5` 包；MTU247：244B → 1 包。忘减 3 个字节头 / 直接一次 write 50B 到 MTU23 → 写到超长失败。依据：实验2。
</details>

<details>
<summary>2. Android 12+ 扫 BLE 要哪些权限？`neverForLocation` 是什么？</summary>
`BLUETOOTH_SCAN`（运行时）+连设备要 `BLUETOOTH_CONNECT`（广播外设要 ADVERTISE）；若确实不用于推断位置，在权限上声明 `neverForLocation`。Android 11 及以下仍旧要 `ACCESS_FINE_LOCATION`+定位开关。
</details>

<details>
<summary>3. GATT 133 和扫描为空各先查什么？</summary>
133：先 `stopScan()` 再 connect、所有 GATT 操作串行队列、失败 `gatt.close()` 释放连接数；扫描空：先检查权限/定位开关/`ScanFilter`，再看是否 30 秒内启停>5 次被系统限流。logcat 搜 `BluetoothGatt`。
</details>

<details>
<summary>4. 为什么「只加了 neverForLocation 就以为能定位」不对？</summary>
neverForLocation 表示声明不用于推断地理位置，是为了隐私/过审；若要定位得用老定位权限且系统允许。另 BLE 广播中要真正解析 Service Data 的字节序/类型，不能把长度当数据。
</details>


## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. Android 12+（API 31+）BLE 扫描连接头号坑：**必须申请 `BLUETOOTH_SCAN` + `BLUETOOTH_CONNECT` 运行时权限**（若不推算位置可加 `neverForLocation`），否则静默扫不到任何设备！
2. Android `BluetoothGatt` **严禁并发连发多个 `read/write/writeDescriptor`！** 必须自己维护一条**串行命令队列**，等上一个 `onCharacteristicWrite` 回调来了再发下一条，否则第 2 条必返回 `false` 静默丢弃！
3. BLE 传输大文件先协商 **`requestMtu(247+)`** 降低分包；排查真机无线断连抓系统 **Bluetooth HCI Snoop Log** 丢进 Wireshark 看真实错误码（比猜日志准百倍！）。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：Android 12+ 漏申新蓝牙权限 `BLUETOOTH_SCAN/CONNECT` 静默扫不到设备、BLE 连续并发写特征值丢包无回调、Wi-Fi 切热点后 Socket 没绑对应 `Network` 走丢数据。救火顺序：① 先用 nRF Connect 脱离自己 App 验硬件本身可否连/收发；② BLE 所有读写改严格串行队列（等上一个回调完成再发下一个）；③ 核查 MTU 与 Android 系统定位/蓝牙权限组合。

### 三、随身工具箱与老手组合口诀
- nRF Connect（Android/iOS 无线调试界绝对神器，扫广播/测特征值/MTU！）
- Wireshark（直接解析 `.cfa/.log` Bluetooth HCI 抓包与 Wi-Fi 帧）
- LightBlue / Android Wi-Fi Analyzer（跨端验证 BLE 外设与信道干扰）

> **组合用法口诀**：硬件通不通先拿 nRF Connect 裁决 → App 层必做扫描超时、断连指数退避与串行 GATT 队列 → 联调必测手机熄屏/切后台/远距重连。

### 四、「一招验真」带徒弟自检
- **通关动作**：画出你的 BLE 通信队列为何不能在 `for` 循环里连续调两次 `writeCharacteristic`，并列出 Android 12+ 扫描附近蓝牙设备所需的精确动态权限。
