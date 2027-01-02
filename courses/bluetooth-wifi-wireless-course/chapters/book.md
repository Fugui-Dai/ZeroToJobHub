# 蓝牙 Classic、BLE 与 LE Audio 开发实战（含 Android）（19 课）

> **课程定位**：19 课聚焦经典蓝牙与 BLE，覆盖 GATT/CCCD、MTU/PHY、配对隐私、Android 权限/扫描/串行队列/外设/BluetoothSocket、协议栈、LE Audio/Mesh、抓包防御、量产认证和毕业架构。

> **与 Wi-Fi 专课分工**：dBm/SNR、2.4GHz 信道、超时重连、802.11ax/be、WPA2/WPA3、STA/SoftAP/P2P、Android Wi-Fi API 与 wpa_supplicant 已拆为 [《Wi-Fi 6/7 协议、安全配网与 Android 无线栈实战（13 课）》](../wifi-android-wireless-course/wifi_android_wireless_course.html)。

> **安全边界**：漏洞章节只讲公开成因与防御加固；抓包、扫描和调试必须在自有设备或明确授权的实验环境中进行，不提供破解、窃听或绕过权限的代码。

## 第一部分：无线选型、经典蓝牙与 BLE 核心

### 第 1 课 互动实验室与为什么不能“啥都用 Wi-Fi”或“啥都用蓝牙”？

零基础导读：蓝牙经典与 BLE 面向不同场景；GATT、连接参数、MTU、PHY、配对、隐私和 LE Audio 决定设备怎样发现、连接与传值。它像一条无线街区，有人一对一递纸条，有人定时广播招呼，也有人组成新小组传音；连接间隔和包大小决定一天能送多少，不是喊得响就快。

做传感器配网时先声明服务和特征，再管通知订阅、MTU 分包与串行队列；Android 权限和扫描限制按版本处理，断线重连保持幂等。BLE 名字里有 Low Energy 不代表可忽略功耗，MTU 大也不等于吞吐高；并发扫描、连接参数太激进和缺少配对会带来耗电、丢包与隐私风险。

#### 1. 啥都用 Wi-Fi：概念来路与适用边界

##### 1.1 啥都用 Wi-Fi：版本与演进

为了砍掉桌面和耳朵周围缠成一团的线缆，蓝牙（专注近距低功耗）与 Wi-Fi（专注高速局域网）在 1990 年代末几乎同步诞生并改变世界。

**关键节点**：

- **1994–99**：爱立信提出蓝牙技术，Wi-Fi 联盟正式成立
- **2003–09**：Wi-Fi 4（802.11n）大幅提速家用无线网
- **2010**：低功耗蓝牙 BLE 问世，引爆手环与智能家居
- **2020s**：Wi-Fi 6/7 与 LE Audio 持续压低延迟与功耗

#### 2. 动手核验：互动实验室与为什么不能“啥都用 Wi-Fi”或“啥都用蓝牙”？

天线与射频是另一个约束。

金属外壳、电池摆放、手握姿势都会改变实际 TxPower 与接收灵敏度；实验室用接近 0 dBm 测得的距离不能直接当成量产指标。

天线与射频是另一个约束。金属外壳、电池摆放、手握姿势都会改变实际 TxPower 与接收灵敏度；实验室用接近 0 dBm 测得的距离不能直接当成量产指标。 产品

经理应把“最低可用信号、最坏电池状态、拥挤 2.4GHz 环境”写进验收条件，再由硬件、Android 与固件共同验证。

#### 3. 底层结构：互动实验室与为什么不能“啥都用 Wi-Fi”或“啥都用蓝牙”？

<!-- WIDGET:wireless_chooser_lab -->

- 实验室的第一页按场景给出推荐组合。
- 一般低功耗传感器优先考虑 BLE；连续音频或传统串口设备可能使用 Classic 的 A2DP、HFP 或 SPP；大带宽数据在能接入路由器时通常依赖 Wi-Fi；无路由器直连需要 BLE/Classic 握手配合 Wi-Fi Direct 或设备 SoftAP；室内测距则要区分 RSSI 粗估、Wi-Fi RTT 与更精细的 Channel Sounding。

第二页根据 Android 版本和能力生成权限矩阵。

Android 12 起，附近蓝牙设备有独立的运行时权限；目标版本、扫描是否用于推断位置、是否广播、是否连接 GATT，都会改变 Manifest 与运行时申请。

不要把旧系统结论复制到新系统，也不要用改系统设置、绕过权限弹窗等做法规避用户拒绝。

第三页把 MTU、PHY、Connection Interval 与隐私安全联系起来：

更大 MTU 或更短间隔可能提高吞吐，却增加空口占用与功耗； Coded PHY 换来更远距离，但速率下降。工具只做教学估算，具体参数由芯片、协议栈、Android 版本和对端设备共同协商，必须用真机测量验证。

Coded PHY 换来更远距离，但速率下降。

工具只做教学估算，具体参数由芯片、协议栈、Android 版本和对端设备共同协商，必须用真机测量验证。

> **主流开发工具 / IDE**：推荐使用 **Android Studio / IntelliJ IDEA**（官方推荐 Kotlin 开发环境），**勿用系统记事本编写代码**。

<hr class="ztjh-merge-sep" />

**衔接：为什么不能“啥都用 Wi-Fi”或“啥都用蓝牙”？**

- 无线方案不是“带宽越大越好”。 BLE 的优势是低功耗、短报文、发现与连接控制灵活，适合传感器、穿戴、门锁和配网；Wi-Fi 的优势是 IP 生态成熟、吞吐高、可直接访问局域网与互联网，适合视频、文件和大规模数据；Bluetooth Classic 则在传统音频、免提通话与串口透传设备中仍有大量存量。
- 功耗、吞吐、距离、拓扑四维权衡决定最终选择。

| 维度 | BLE | Classic / BR/EDR | Wi-Fi；Wi-Fi Direct / SoftAP |
| :--- | :--- | :--- | :--- |
| **典型功耗** | 很低，适合纽扣电池与事件上报 | 较高，常用于持续音频或旧式外设 | 高，适合市电或大容量电池；高，常用于临时直连与大带宽 |
| **有效吞吐** | 通常几十 kbps 到 Mbps 级，取决于 PHY/MTU | 可承载音频与串口业务 | 高吞吐，受标准、频宽与空口影响；高，适合无路由器局域通信 |
| **距离与穿墙** | 常见室内心跳，受天线与遮挡显著影响 | 车载/耳机常见十米内 | 覆盖更广，仍受墙体与干扰影响；近距离为主，环境依赖明显 |
| **拓扑** | Central/Peripheral、广播、Mesh | 点对点及音频 Profile 为主 | STA/AP/企业网与 IP 网络；直连、Group Owner、临时热点 |
| **典型场景** | 穿戴、传感器、BLE配网 | 耳机、通话、旧串口设备 | 上云、视频、文件；投屏、相机快传、无路由临连 |

最后要区分“近距离发现”和“身份可信”。

能收到广播只说明附近有设备，不代表广告者可信；连接成功也不代表加密。

最后要区分“近距离发现”和“身份可信”。能收到广播只说明附近有设备，不代表广告者可信；连接成功也不代表加密。 选型阶段就应确定是否必须 LESC 配对、是否允许 Just Works、是否要防重放与近距离中继、用户如何确认设备身份。安全成本越早进入架构，后续越不容易推倒重来。

安全成本越早进入架构，后续越不容易推倒重来。

#### 4. 停手条件：互动实验室与为什么不能“啥都用 Wi-Fi”或“啥都用蓝牙”？

- 初学无线常见的错误，是拿一个熟悉的协议解释所有场景。 手环传心率、耳机传音频、摄像头传视频、手机给路由器配网、车机无线投屏，它们对可靠性、时延、耗电和拓扑的要求完全不同。 选型前先写清四件事：设备由电池还是市电供电、持续吞吐多大、两端是否已有共同网络、断线后谁负责重连。 只有把业务约束说清楚，协议名称才不是口号。

- **实际产品常采用混合方案**：设备先用 BLE 广播被发现，手机通过 BLE 发送 Wi-Fi 凭据，设备再以 STA 连接路由器，业务数据走 Wi-Fi 或云端。 这样兼顾低功耗配网与高带宽传输，但也带来两个状态机：配网阶段和联网阶段。 用户退出页面、手机切网或设备配网失败时，必须保留可解释的状态与重试入口。

### 第 2 课 物联网无线生态：BLE、Classic、Wi-Fi 与替代技术

**一句话：物联网无线生态：BLE、Classic、Wi-Fi 与替代技术。**

- BLE、Classic 和 Wi-Fi 解决的是不同层面的问题，物联网还常用 Zigbee、Thread、Matter、NFC 与 UWB。
- Matter 更偏应用层互操作规范，可运行在 Thread 或 Wi-Fi 之上；Thread 是低功耗 IPv6 Mesh 网络；Zigbee 在家庭自动化中有成熟生态；NFC 适合极近场交互；UWB 擅长高精度测距。 课程主线仍是 BLE/Classic/Wi-Fi，但工程师必须先识别需求属于哪个层次。

| 技术 | 典型定位 | 功耗/吞吐取舍 | 与手机的关系 |
| :--- | :--- | :--- | :--- |
| **BLE** | 发现、控制、低功耗传感、配网通道 | 低功耗、小包、事件驱动 | 手机直接支持 GAP/GATT |
| **Classic** | 连续音频、通话、旧串口设备 | 较高功耗与稳定持续链路 | 手机通常支持耳机/车载 Profile 与 SPP 取决于平台 |
| **Wi-Fi** | 高吞吐与 IP 上云 | 高功耗、成熟网络生态 | Android 直接使用 Connectivity API |
| Zigbee / Thread | 家庭 Mesh 与低功耗子设备 | 需要边界路由器/桥接 | 手机通常通过边界设备或云控制 |
| **Matter** | 跨生态设备互操作应用层 | 依赖下层 Wi-Fi/Thread | 手机生态支持程度取决于版本与认证 |
| **NFC / UWB** | 极近场配对提示 / 高精度测距 | 距离短或硬件要求高 | 需机型与地区支持 |

- **做方案选择时先问**：手机是否必须直接与设备通信；设备是否已能接入 IP 网络；是否依赖云端；用户是否接受网关；电池寿命目标是多少；固件升级体积多大。 一个温湿度计若只需每天上报，BLE 可能足够；若用户希望远程在外查看，则需要 Wi-Fi/Thread 网关或蓝牙网关。
- 若只追求“参数看起来高级”，往往得到高功耗、高成本而体验没有提升。

- **还要把生命周期成本算进去**：设备固件能否 OTA、认证与射频测试费用、手机系统升级后的兼容回归、断网时是否可用、隐私数据保存在本地还是云端、售后如何获取脱敏日志。 一个没有屏幕的电池设备若采用高占空比 Wi-Fi，往往需要频繁换电池；一个只支持 BLE 的门锁若要求用户远程控制，则必须增加网关。
- 把场景、边界和运维责任写入选型记录，比只比较峰值速率更能决定项目成败。

### 第 3 课 Classic BR/EDR 骨架

Classic Bluetooth 的基本无线承载常写作 `BR/EDR`，即 Basic Rate / Enhanced Data Rate。 它强调较稳定的持续连接与传统互操作。入门时不要

把每个缩写当独立协议孤立记忆，而应按“物理链路 → 逻辑信道 → 业务协议 → Profile”理解。

它强调较稳定的持续连接与传统互操作。

入门时不要把每个缩写当独立协议孤立记忆，而应按“物理链路 → 逻辑信道 → 业务协议 → Profile”理解。

| 层/组件 | 作用 | 常见关联 |
| :--- | :--- | :--- |
| `L2CAP` | 逻辑链路复用、分段与信道概念 | RFCOMM、SDP、部分 Profile 的上层承载 |
| `SDP` | 查询对端服务、UUID、协议版本与属性 | 发现串口、耳机、输入设备等服务 |
| `RFCOMM` | 模拟串口的可靠字节流 | SPP 串口透传 |
| `OBEX` | 对象交换模型 | PBAP、MAP 等文件/对象型 Profile |
| `SCO` / `eSCO` | 实时语音承载，eSCO 支持重传与更好链路管理 | HFP/HSP 双向语音 |

Classic 的“连接”常涉及寻呼、链路建立、鉴权/加密、SDP 查询和应用 Profile 初始化。

HFP/HSP 的通话数据走同步语音信道，而控制信令走另一逻辑信道；A2DP 音乐则是面向连续媒体流，对时延与缓冲敏感。

应用层看到的是音频路由和设备控制，底层却有语音与数据多条逻辑路径。

- Android 对 Classic 的支持有明显边界：音频类 Profile 更多由系统管理，普通第三方 App 不能任意模拟系统 HFP 或接管手机通话；不少机型仍允许通过 RFCOMM 建立 SPP/串口连接，但必须拥有对应目标设备的协议与权限，且系统版本、厂商定制可能影响行为。
- 开发前先确认目标机型是否暴露相应 API，不要把桌面 Python 的经典蓝牙能力直接假设成 Android 等价能力。

安全上，Classic 也应使用现代配对与加密，及时更新系统修补已知协议漏洞。

旧设备若只支持过时安全模式，应评估替换硬件或限制暴露面，而不是让应用绕过系统配对提示。

调试仅对自有设备抓取授权日志。

<hr class="ztjh-merge-sep" />

**衔接：Classic Profile 全家桶：A2DP、HFP、SPP、PBAP、MAP、HID**

Profile 是“为某类业务定义的角色、服务与交互规则”。

同样是蓝牙，耳机和手环使用的 Profile 完全不同。

Profile 是“为某类业务定义的角色、服务与交互规则”。同样是蓝牙，耳机和手环使用的 Profile 完全不同。 系统对 Profile 的支持、权限控制和 Android API 可得性也不一样，先分清“系统负责”还是“应用可通过公开 API 操作”。

| Profile | 典型用途 | 关键协议/编码 | 开发边界 |
| :--- | :--- | :--- | :--- |
| **A2DP** | 高质量单向音乐播放 | SBC、`AAC`、`aptX`、`LDAC` 等编解码与媒体控制 | 手机端应用通常不能自定义系统 HFP；需使用公开音频路由 API |
| **AVRCP** | 播放/暂停/切歌/音量等控制 | 元数据与传输控制 | 依赖系统音乐会话与设备互操作 |
| HFP / `HSP` | 双向通话、麦克风和基础耳机控制 | SCO/eSCO 语音路径 | 通话权限、焦点与音频路由由系统管控 |
| **SPP** | 传统串口字节流 | RFCOMM | 取决于设备协议与 Android 机型；需严格事务协议 |
| **PBAP** | 读取通讯录等电话簿对象 | OBEX | 涉及敏感联系人，通常受系统权限与用户授权限制 |
| **MAP** | 短信/消息访问 | OBEX | 只能按系统授权能力使用，不绕过权限 |
| `HID` | 输入设备如键盘、鼠标 | HID over Bluetooth | Android 多作为输入主机/受系统能力限制，不伪造输入攻击 |

- 音频编码中，SBC 是 A2DP 广泛兼容基线；`AAC`、aptX、LDAC 的可用性取决于手机、耳机、系统许可与编解码协商，不是代码里声明名称就一定启用。 设计低延迟产品时应测试实际 codec、缓冲与链路质量，而不是只看“支持无损”营销标签。
- `AAC` 在文件中是编码名称，在无线链路中仍有压缩与缓冲，不等同于简单透明的有线连接。

电话簿 `PBAP`、消息 `MAP` 与 `HID` 都属于敏感或系统级能力。

正规 App 只能在平台公开 API 和用户授权范围内使用，不能借此读取未授权联系人、注入按键或越权操作。

电话簿 `PBAP`、消息 `MAP` 与 `HID` 都属于敏感或系统级能力。 正规 App 只能在平台公开 API 和用户授权范围内使

用，不能借此读取未授权联系人、注入按键或越权操作。 `SPP` 相对开放，但串口没有天然事务边界，开发者要自己设计长度头、校验、超时和幂等，避免把任意字节流误当完整消息。

### 第 4 课 BLE 角色、广播与 RSSI与GATT 层级

**一句话：ADV_IND、EXT_ADV、ScanRecord。**

- BLE 的角色分为 Central 与 Peripheral，也常对应 GAP 的中央/外设角色。 Peripheral 通过广播让周围设备发现，Central 扫描并发起连接；连接后 Central 默认是 GATT Client，Peripheral 默认是 GATT Server。
- 角色并非绝对固定，部分芯片可切换或多角色并存，但应用需要清楚自己正在维护哪一条连接与状态机。

- `ADV_IND` 是传统可连接无定向广播的典型 PDU；`EXT_ADV` 是扩展广播体系，可承载更多数据和更灵活的 PHY/周期。 Android 的 `AdvertisingSet` 允许在同一应用里管理一个或多个广播集，现代 API 更利于扩展广播与多广告复用。
- 接收端得到的 `ScanRecord` 包含设备名、服务 UUID、厂商数据、服务数据和 TxPower 等 AD 结构，解析时要按长度/类型/值循环并处理截断。

```text
ADV payload = [length][AD type][AD data] ... [length][AD type][AD data]
常见 AD type: Flags / Complete Local Name / Service UUIDs / Manufacturer Data

```

- `RSSI` 只能表示收到广播时的信号强度，而且广播功率、天线方向、人体遮挡、扫描占空比都会变化。 广告里带 `TxPower` 可以辅助估算路径损耗，但未经校准不能直接换算精确距离；门锁“离开自动开门”或“靠近即解锁”若依赖单次 RSSI 阈值，很容易被反射和多径欺骗。
- 高安全动作应要求连接、用户确认、加密身份与多因素判断，而不是把 RSSI 当认证因子。

Android 扫描还要面对系统限流与权限模型：

高占空比扫描会耗电，系统会对前台/后台策略和扫描频次作限制，相关规则以官方最新文档为准。 广播端则应最小化暴露：

不在厂商数据中放 Wi-Fi 密码、令牌或个人身份；需要可变隐私地址时由协议栈正确生成 RPA，而不是伪造固定 MAC 规避追踪。

广播端则应最小化暴露：不在厂商数据中放 Wi-Fi 密码、令牌或个人身份；需要可变隐私地址时由协议栈正确生成 RPA，而不是伪造固定 MAC 规避追踪。

<hr class="ztjh-merge-sep" />

**衔接：GATT 层级：Service、Characteristic、Descriptor 与 UUID**

**一句话：BLE 连接后，交互通常基于 GATT。**

- 一个 Peripheral 可暴露多个 Service；每个 Service 包含 Characteristic；Characteristic 有 Value、属性与可选 Descriptor。 应用读写的是特征值的句柄/对象，订阅通知还要写 CCCD 等描述符。

- 这个层级就像“功能模块 → 数据项 → 数据格式与权限说明”，但每层都受服务定义与设备实现约束。

| 对象 | 回答的问题 | 常见例子 |
| :--- | :--- | :--- |
| **Service** | 这一组能力属于什么功能 | 心率、电池、自定义设备配置 |
| **Characteristic** | 可读/可写/可通知的单个数据项 | 心率值、开关、命令、固件状态 |
| **Descriptor** | 如何解释或配置该特征值 | CCCD 0x2902、用户描述、呈现格式 |
| **UUID** | 由谁定义、具体是哪项能力 | 标准 `16-bit UUID` 或厂商 `128-bit UUID` |

- 标准组织定义了大量短 UUID，例如 0x180D 心率服务、0x2A37 心率测量特征值；厂商自定义服务通常使用 `128-bit UUID`。 把标准 128 位基址与 16 位值组合时，应使用蓝牙 SIG 官方 Base UUID，客户端不要凭短字符串随意生成，否则服务发现会失败。
- 自定义 UUID 还应记录版本与兼容策略，不能悄悄改变其语义。

发现服务后要检查 characteristic 的 properties，而不是假定所有特征值都可写。

读操作适合小状态或一次性配置；写命令通常有长度和响应行为；通知适合连续小数据；需要确认的通知则用 Indicate。

Descriptor 也有句柄有效性，设备重连、服务变化或换固件后缓存可能失效。

接口设计要保持“命令—状态—事件”清楚：命令有请求 ID、长度和校验，设备返回受理状态，结果以特征值或通知异步上报。
不要把复杂二进制协议塞进一个无长度头的 Notify，也不要让应用在未完成服务发现时抢先操作句柄。
GATT 的可靠性建立在协议语义与队列管理上，不是“连上后所有字节都会神奇送达”。

### 第 5 课 读写通知：Read、Write、Write Without Response 与 CCCD

**一句话：读写通知：Read、Write、Write Without。**

- GATT 的交互方式决定时延、可靠性与功耗。
- Read 是客户端主动读取；Write With Response 要等写响应；`Write Without Response` 不在 ATT 层逐包确认，适合允许少量丢失的高频流或已有上层确认的场景；Notify 和 Indicate 是服务端主动通知，前者不等 ATT 确认，后者有确认机制。
- 每次选择都要结合数据重要性与空口成本。

| 方式 | 方向 | 可靠性 | 适合数据 |
| :--- | :--- | :--- | :--- |
| **Read** | Client → Server | 一次请求/响应 | 配置、版本、可轮询状态 |
| **Write** | Client → Server | 有写响应 | 命令、配置、关键控制 |
| `Write Without Response` | Client → Server | 无逐包 ATT 确认 | 高频遥测、允许重传的流 |
| **Notify** | Server → Client | 不逐包确认，发送更快 | 实时传感、高频状态 |
| **Indicate** | Server → Client | 需确认，可靠性更高 | 关键事件、低频率状态 |

- 要接收 Notify/Indicate，客户端通常先写特征的 CCCD（`0x2902`）开启对应位，并确保 Android 侧 `setCharacteristicNotification` 与描述符写都成功。 只调用前者而漏写 CCCD，现象就是代码“订阅成功”却永远收不到 `onCharacteristicChanged`。
- 写描述符也要走同一串行 GATT 队列，不能在服务发现回调中并发连发。

```kotlin
// 仅表示顺序约束，不是可复制的完整连接实现
enqueue { discoverServices() }
enqueue { enableNotification(characteristic, cccd) }
enqueue { writeCharacteristic(commandCharacteristic, commandBytes) }

```

- Write Without Response 要检查每包长度不超过当前 MTU 允许的有效载荷，并处理 Android 栈返回的发送队列/流控。 大文件或关键配置不应用它“求快”；可用分块、序号、校验与上层 ACK。
- Notify 与 Indicate 也要考虑连接间隔、系统队列与丢包，应用协议必须有版本、长度、CRC/哈希或幂等机制，不要只凭“发送函数没报错”判断对方收到。

### 第 6 课 MTU、DLE、2M PHY 与 Coded PHY 的有效吞吐

**一句话：MTU、DLE、2M PHY 与 Coded PHY 的有效吞吐。**

- BLE 默认 ATT MTU 常为 23 字节，其中 ATT 开销 3 字节，应用有效载荷只有 20 字节；协商到更大 MTU 后，单次特征值通知或写操作能携带更多数据。 可协商范围、最大包长与 Android 实现由协议栈和设备决定，常见请求值并不等于必然成功。
- 应用还必须按 `mtu - 3` 分片，不能直接假设 MTU 永远 247。

- `DLE`（Data Length Extension）允许链路层使用更长数据 PDU；`Data Length Extension`、MTU 与 PHY 是不同层参数。 即使 ATT MTU 很大，若链路层长度不足，底层也会拆分；协商 `2M PHY` 提升符号速率，实际吞吐还受连接间隔、每间隔包数、协议开销和射频环境影响。
- `Coded PHY` 使用前向纠错与编码，换得更远链路预算，代价是有效速率下降，适合远距低速遥测。

```text
单包有效载荷 ≈ MTU - 3
分包数 = ceil(application_bytes / 单包有效载荷)
理论吞吐上限 ≈ 单包有效载荷 × 每间隔包数 × 1000 / Connection_Interval_ms

```

- 上式忽略了连接事件边界、ACK、丢包、调度与系统限流，只能用作数量级估算。 例如 MTU 247、每间隔发送 4 包、间隔 15ms，理论应用层吞吐约为 65 KB/s，但真机可能因 Android GATT 队列、手机调度或外设能力显著降低。
- 评估时要记录协商后的 MTU、PHY、DLE 结果、每包长度与实测时间窗口，而不是只写请求参数。

吞吐与功耗不是单变量优化。

把 MTU 拉大、缩短间隔并堆叠多包，可能让空口更忙、手机耗电增加；Coded PHY 延长距离却使固件升级需要更久。

固件升级（DFU/FOTA）应动态选择合适分片，并处理 MTU 变化、断线续传与校验失败；对高可靠控制命令则优先短小、明确响应，而不是追求一次性塞满。

- 测量时应分别记录协商前请求与协商后实际值，因为 `requestMtu(247)` 成功回调可能返回低于请求的 MTU，PHY 更新也可能被对端拒绝。 Android API 名称、返回时机与厂商行为随版本变化，代码要用回调参数计算分片并处理额外开销。
- 只要应用层一次写入超过当前有效载荷，就可能出现截断、失败或上层错误，不能把实验室常见值当永远保证。

<hr class="ztjh-merge-sep" />

**衔接：连接参数三角：Interval、Slave Latency 与 Timeout**

**一句话：连接参数三角：Interval、Slave Latency 与 Timeout。**

- `Connection Interval` 是两个连接事件之间的目标间隔；`Slave Latency` 允许 Peripheral 在没有应用数据时跳过若干连接事件；`Supervision Timeout` 是链路多久没收到有效包就判定断开。 三者共同影响时延、吞吐、功耗和断线敏感度，必须作为一个整体协商，而不是三个独立滑块。

| 参数 | 主要影响 | 调小/调大的代价 |
| :--- | :--- | :--- |
| `Connection Interval` | 唤醒频率、往返时延与吞吐 | 小：响应快但耗电；大：省电但交互慢 |
| `Slave Latency` | 空闲 Peripheral 可跳过事件数 | 大：省电但响应延迟增加；不能突破超时约束 |
| `Supervision Timeout` | 判定链路丢失时间 | 小：断线恢复快但易误判；大：恢复慢 |

- Android Central 发起连接参数请求时，最终结果取决于手机与外设支持范围，系统也可能为不同连接模式调整。 典型关系要求 Timeout 大于“Interval × (Latency + 1)”并留出容错余量，具体边界与单位必须按核心规范实现；不要在代码中把毫秒、1.25ms 单位或 10ms 超时单位混用。

- 低功耗传感器可增大间隔并使用 Slave Latency，仅在事件到来时唤醒；语音、游戏柄或实时控制则需要更小间隔和低抖动。 若为了省电随意把 Timeout 调到极短，人体遮挡会造成频繁重连；若为了防止断线把 Timeout 很长，设备远离后应用可能几十秒才发现失联。
- 工程上应做场景化 profile，并在固件与 Android 两端记录协商结果和失败原因。

- 对于需要快速发现的业务，还要区分“连接参数”和“广播发现参数”。 设备断开后若广播间隔很长，即使连接本身很快，用户仍要等待很久才能在列表里看到；反之，高占空比发现会耗电。 产品可提供前台快速扫描、后台低频、用户点击后短时提升的多种模式，并让用户看到当前状态。
- 任何模式切换都应有上限与恢复策略，不能因一次失败永久停留在最高功耗。

### 第 7 课 配对、绑定与隐私

**一句话：配对、绑定与隐私：LESC、Passkey、IRK 与 RPA。**

- 配对是建立短期安全关系的协商，绑定（bonding）是把密钥保存下来以便以后重连。 蓝牙安全管理协议提供 `LESC`（LE Secure Connections）等现代模式与多种认证组合。
- `Just Works` 使用方便，但没有防中间人能力；`Passkey Entry` 要求用户输入或确认六位数字；`Numeric Comparison` 在双方屏幕显示同一数字让用户比较，适合双方有显示与确认能力。

| 机制 | 用户参与 | 防 MITM 能力 | 适用与限制 |
| :--- | :--- | :--- | :--- |
| `Just Works` | 无或确认 | 较弱 | 便捷设备，但不应保护高价值控制 |
| `Passkey Entry` | 输入/展示六位码 | 有用户验证时更强 | 键盘或显示设备 |
| `Numeric Comparison` | 比较两端数字 | 更强 | 双方有屏幕与确认按钮 |
| `LESC` | 作为安全连接框架 | 取决于配对方式 | 现代 BLE 应优先完整支持 |

- `IRK` 是身份解析密钥，配合 `RPA`（Resolvable Private Address）生成可轮换地址；设备地址变化时，已绑定双方可解析地址，旁观者却不能仅凭地址长期追踪。 应用不应自己伪造 MAC 或把固定硬件序列号广播出去来“方便识别”，这会破坏 Resolvable Private Address 隐私收益。
- 需要可恢复身份时使用公开协议规定的绑定/IRK 与系统 API。

- 安全设计还要区分“连接”和“可信”：同型号门锁若都能使用 Just Works，攻击者可能用相近设备进行中间人。 产品应让用户在可信显示中确认设备、采用带认证的配对方式、限制未绑定状态可执行的管理命令，并在手机或固件端检查密钥与权限。 不要通过关闭配对校验、接受任意证书/地址或把密钥硬编码解决连接问题。

<hr class="ztjh-merge-sep" />

**衔接：GATT Caching、Service Changed 与 Nordic DFU/FOTA**

**一句话：应用不要把“把文件发完”当成功。**

- 为了加速重连，客户端和系统可能缓存服务、特征值与句柄，这就是 `GATT Caching`。 缓存能减少空口查询，但固件升级或配置变化若改变服务表，旧句柄可能指向错误特征值。 服务端应通过 `Service Changed` 指示并正确处理确认/重新发现流程；客户端收到服务变化后应清除缓存、重新发现，而不是继续拿旧句柄读写。

- `Nordic` 生态常使用自己的安全 DFU 服务与固件包流程，概念上属于 `DFU`，广义产品也可能叫 `FOTA`（firmware over the air）。 无论具体协议，可靠升级都需要固件包签名/哈希、版本与硬件兼容检查、分块传输、断点续传、设备端校验、回滚和防变砖。
- 升级期间要保持供电与连接，电池低于阈值应拒绝，重启后确认新镜像可启动，失败则保留旧镜像或进入恢复模式。

```text
DFU: check_battery -> verify_signature -> transfer_chunks
  -> verify_image -> activate -> reboot -> confirm_boot -> commit
  failure -> keep_old_image -> report_stage -> safe_retry

```

- 应用不要把“把文件发完”当成功。 服务端/固件应验证签名与完整性，应用要等待最终状态并处理连接中断；升级包绝不能从任意 URL 下载后不验签就刷入。 GATT Caching 与 DFU 一起设计时，应先约定固件版本发现、服务变化与兼容窗口，升级工具也要兼容旧固件缺失新特征值的情况。
- 发布前保留日志、版本回滚与故障恢复路径，量产设备还应禁止未经认证的调试固件进入用户链路。

## 第二部分：Android BLE、外设、Socket 与协议栈

### 第 8 课 Android 12–16 蓝牙权限生死线

**一句话：Android 12–16 蓝牙权限生死线。**

- Android 12（API 31）把附近蓝牙设备的访问拆成运行时权限：扫描周围设备通常需要 `BLUETOOTH_SCAN`，连接/读取 GATT 与 Classic 设备通常需要 `BLUETOOTH_CONNECT`，作为外设广播通常需要 `BLUETOOTH_ADVERTISE`。
- 这些权限应随用户当前动作申请，解释业务目的；用户拒绝后应显示可理解的能力受限状态，不能用隐藏入口、重复弹窗骚扰或修改系统设置绕过。

| 能力 | Android 12+ | 旧版本兼容要点 |
| :--- | :--- | :--- |
| **BLE 扫描** | `BLUETOOTH_SCAN` | 旧版常见需要 `ACCESS_FINE_LOCATION` 与定位开关 |
| **连接/GATT** | `BLUETOOTH_CONNECT` | 检查旧版 `BLUETOOTH`/`BLUETOOTH_ADMIN` 声明 |
| **广播外设** | `BLUETOOTH_ADVERTISE` | 旧版权限与芯片/系统支持不同 |
| **不用于定位的扫描** | 可声明 `neverForLocation` 时，仍需满足平台规则与用户授权 | 不能把旧系统定位权限逻辑直接删除 |

- `neverForLocation` 不是“让所有扫描免权限”，也不是允许暗中定位。 它是声明扫描结果不会用于推导物理位置，并在 Manifest 中配合权限标志；若产品实际用 BLE 做地理围栏、RTT 定位或附近营销，必须如实评估并申请适用权限。
- Android 13+ 还对附近 Wi-Fi 设备引入 `NEARBY_WIFI_DEVICES` 等权限，蓝牙与 Wi-Fi 权限要分别核对。

```xml
<!-- 仅权限声明片段；运行时请求与版本分支仍需在代码中实现 -->
<uses-permission
    android:name="android.permission.BLUETOOTH_SCAN"
    android:usesPermissionFlags="neverForLocation" />
<uses-permission android:name="android.permission.BLUETOOTH_CONNECT" />
<uses-permission android:name="android.permission.BLUETOOTH_ADVERTISE" />

```

- 真机测试要覆盖首次安装、拒绝扫描、只允许连接、系统升级、应用升级、撤销权限、蓝牙关闭、定位关闭与厂商省电模式。 Android 14–16 的行为、后台限制和权限说明可能继续变化，必须按目标 SDK 与官方文档逐个版本回归。
- 调试中遇到异常先看 logcat 与权限状态，绝不为绕过拒绝而诱导用户开开发者选项或授予无关权限。

### 第 9 课 Android BLE 扫描与广播：Scanner、ScanFilter 与 ScanSettings

**一句话：Scanner、ScanFilter 与 ScanSettings。**

- `BluetoothLeScanner` 负责发现 BLE 外设，`ScanSettings` 控制扫描模式、回调类型与匹配规则，`ScanFilter` 可按服务 UUID、设备名、地址或厂商数据过滤。 过滤能减少无关回调与 UI 抖动，但不能替代权限和功耗设计。
- `BluetoothLeAdvertiser` 是广播入口，现代系统上可结合 `AdvertisingSet` 管理广播数据、扫描响应与到期时间。

```kotlin
val filter = ScanFilter.Builder()
    .setServiceUuid(ParcelUuid(SERVICE_UUID))
    .build()
val settings = ScanSettings.Builder()
    .setScanMode(ScanSettings.SCAN_MODE_LOW_LATENCY)
    .setCallbackType(ScanSettings.CALLBACK_TYPE_ALL_MATCHES)
    .build()
scanner.startScan(listOf(filter), settings, scanCallback)

```

- 上面只是 API 结构示意，正式代码还要处理权限、蓝牙开关、扫描回调生命周期与超时。 扫描不是越久越好：后台高占空比会耗电并受系统限制；频繁启停也可能触发扫描节流，常见资料会提到 30 秒内 5 次扫描窗口，但系统版本与后台/前台策略会变化，应以目标 Android 官方文档实测为准。
- 发现目标或超时后及时 `stopScan`，再发起有界连接。

| 配置 | 适合场景 | 注意 |
| :--- | :--- | :--- |
| **低延迟扫描** | 用户在前台主动寻找设备 | 耗电高，必须有超时 |
| **平衡/低功耗扫描** | 周期性后台任务（若政策允许） | 延迟更高，系统策略可能过滤 |
| **服务 UUID 过滤** | 已知业务服务 | 对端广播必须包含该 UUID 或可按 Android 规则匹配 |
| **扩展广播** | 广播数据较多、多广播集 | 需系统与芯片支持，不要假设所有 Android 设备一致 |

广播端不要发送敏感配置或令牌。设备名、厂商数据与服务数据最小化；需要长期身份时考虑协议规定的绑定与隐私机制。
扫描回调里的 RSSI 仅用于过滤和趋势，不应直接驱动支付、解锁等高风险操作。

用户关闭 App 后是否允许后台扫描，要在权限说明与系统政策内明确回答。

### 第 10 课 BluetoothGatt 串行队列与 status 133 / GATT_ERROR 根治

**一句话：BluetoothGatt 串行队列与 status 133。**

- `BluetoothGattCallback` 接收连接状态、服务发现、读写、描述符、MTU 与通知回调。
- `onServicesDiscovered`、`onMtuChanged`、`onCharacteristicChanged` 等回调很可能在不同线程触发，而 Android `BluetoothGatt` 对同一事务内的并发操作并不保证可组合。
- 若在一个回调里同时发多个读/写/描述符请求，后发操作可能返回 `false` 或触发不可预测错误。

- 正确做法是建立单一 `BLE Queue` / `Operation Queue`：每个操作包含类型、目标、参数、超时与完成回调；同一时间只允许一个 GATT 操作在途，收到对应回调或超时后关闭/清理，再发下一个。
- 连接使用 `TRANSPORT_LE` 明确传输类型（公开 API 支持时），扫描结束再连接，失败释放旧 GATT，避免同时保留多个未关闭的 `BluetoothGatt`。

`status 133` 是常见泛化错误，可能与连接时序、并发、资源耗尽、信号或厂商实现相关，不能只靠“重试魔法”。

| 症状 | 优先检查 | 修复方向 |
| :--- | :--- | :--- |
| `status 133` / `GATT_ERROR` | 是否扫描未完就连接、是否并发操作、旧 gatt 是否 close | 串行队列、stopScan 后连接、失败释放并限次退避 |
| **回调线程混乱** | UI 更新是否直接写 View/State | 回调转主线程或受控状态流，队列逻辑保持线程安全 |
| **服务发现后读写失败** | 是否过早取句柄、缓存是否失效 | 等待发现完成，检查 `Service Changed`，重新发现 |
| **MTU 请求成功但发送失败** | 应用包是否超过 `mtu - 3` | 按协商后 MTU 分片并处理回调乱序 |

```text
queue.push(connect)
queue.push(discoverServices)
queue.push(requestMtu(247))
queue.push(writeDescriptor(cccd))
queue.push(writeCharacteristic(command))
onCallbackOrTimeout -> queue.finishCurrent() -> queue.next()

```

- 队列必须区分“连接生命周期”和“普通操作”：断开时清空未执行命令并通知调用方，不能继续向失效 GATT 写。 每个操作设置超时与唯一 ID，防止旧回调误完成新操作。 日志记录状态码、耗时、重试次数和 MTU，不记录密钥和完整隐私数据。
- `onCharacteristicChanged` 回调要复制数据并转入业务流，避免持有协议栈缓冲；高并发业务再由应用层限流、合并和背压。

### 第 11 课 Android 做外设：BluetoothGattServer 与 CompanionDeviceManager

**一句话：手机不只做 Central。**

- `BluetoothGattServer` 可以添加 Service、Characteristic 与 Descriptor，处理本地读/写请求并向订阅客户端发送 Notify/Indicate。

- 做外设时要确认 Android 机型支持广播、连接数和 GATT Server 后台行为；系统限制与厂商调度会让“实验室可用”变成长时间不可靠。 合理做法是让用户保持配网页面或受控前台流程，完成后关闭广播和服务器。

- `CompanionDeviceManager`（`CDM`）用于与附近设备建立用户可见的伴随关系，从而在符合政策时获得后台连接、过滤或伴随设备回调能力。 它不是绕过 Android 12 蓝牙权限的通道：仍需扫描/连接权限、用户确认与设备匹配。
- CDM 的绑定/关联 API 随 Android 版本演进，应使用官方推荐流程，不要用已废弃接口或伪造设备证明。

| 任务 | GATT Server 关注 | CDM 关注 |
| :--- | :--- | :--- |
| **发现与绑定** | 广播数据不能含秘密 | 用户确认发现的是同一物理设备 |
| **后台连接** | 是否允许、系统如何调度 | 成对关系、关联回调与撤销 |
| **多客户端** | 连接数、通知订阅与隔离 | 设备身份与权限边界 |
| **隐私** | 动态服务、最小数据 | 只申请产品必要的设备类型和过滤条件 |

- 外设模式常见于手机模拟手柄、蓝牙配网代理或测试工具。 不要将手机伪装成支付终端、认证器或可信硬件去欺骗他人设备。 配对时应评估 LESC、Numeric Comparison 或 Passkey 能力，敏感写操作要求已认证链路与用户授权；服务端 GATT 权限标志只是第一层，应用仍需校验操作来源与业务状态。

后台退场要有确定路径：停止广播、清理订阅、关闭连接、释放 GATT Server、撤销不需要的 CDM 关联。
若产品确实需要持续连接，应提供清晰通知与用户开关，并说明电池影响；Android 的后台政策持续收紧，“加一个前台服务就永久保活”不是工程设计。

### 第 12 课 经典 BluetoothSocket、音频路由与后台保活

**一句话：经典 BluetoothSocket、音频路由与后台保活。**

- 经典蓝牙在 Android 上常通过 `BluetoothSocket` 进行 RFCOMM 字节流通信。
- 发起连接通常使用 `createRfcommSocketToServiceRecord`，服务端通过 `listenUsingRfcommWithServiceRecord` 监听；两端必须匹配 UUID、设备已配对或按流程配对，并且有 `BLUETOOTH_CONNECT` 等适用权限。

Socket 的流是字节流，应用要自己实现帧长、校验、超时与断线清理，不能把一次 `read()` 当完整业务包。

- 音频路由是另一套系统能力。 A2DP、HFP/HSP 的连接、焦点、麦克风与通话语义由系统通信栈和音频策略管理，普通 App 不能任意把通话或系统音乐绕过路由。 应用可通过公开 AudioManager/MediaSession 等 API 响应设备变化并声明使用场景，但需尊重其他应用与用户选择。
- 把“蓝牙耳机已连接”误当“当前媒体一定输出到耳机”，常在车载或来电时产生错误。

- 后台保活要区分用户明确需求与滥用。 `Doze` 会推迟网络、同步和普通任务，`App Standby` 会限制长期未使用 App 的资源；需要在设备连接期间持续工作的合规场景可使用 `Foreground Service`，并声明 `connectedDevice` 类型与相应权限/通知。
- 即使有前台服务，系统仍会管理电量、蓝牙可用性与厂商策略，不应关闭电池优化、滥用自启动或持续 GPS 来强行保活。

```xml
<service
    android:name=".LinkService"
    android:foregroundServiceType="connectedDevice"
    android:exported="false" />

```

- 产品的 `battery` 设计应把“连接时延—耗电”写清：间歇同步、通知订阅、BLE 连接参数、前台服务通知与用户暂停按钮共同作用。 息屏测试和 Android 14–16 后台类型审核应在多个厂商真机进行，记录被系统杀掉的日志与恢复路径。 用户离开设备、主动断开或长时间无任务后，应终止强连接并让设备回到低功耗广播状态。

### 第 13 课 Android 蓝牙协议栈：Fluoride、GD、HCI、HAL 与 btsnoop

**一句话：Fluoride、GD、HCI、HAL 与 btsnoop。**

- Android 蓝牙栈可粗略看作应用 Framework/API → 蓝牙服务与协议栈 → `HCI` → Controller 固件/射频。
- 历史上常见 `Fluoride`（Bluedroid）栈，Google 后来推进 `GD`（Gabeldorsche）架构重构，将状态机、协议模块和测试性拆分；具体版本由设备厂商与 Android 版本决定，不能仅凭系统版本断言某层一定是哪套实现。
- 应用开发者理解层次有助于把问题定位到权限、Java API、协议栈、Vendor HAL 还是射频。

| 层 | 作用 | 调试证据 |
| :--- | :--- | :--- |
| Android API/Framework | 扫描、GATT、Classic、权限与回调 | logcat、API 返回 false、SecurityException |
| **Bluetooth 服务** | 设备管理、配对、Profile、应用绑定 | `dumpsys bluetooth_manager`、状态快照 |
| `Fluoride` / GD | HCI 上的协议栈与状态机 | 系统日志、协议栈事件 |
| **HCI / HAL** | Host 与 Controller、Vendor 适配 | `HCI snoop` / btsnoop、HAL 日志 |
| **Controller 与射频** | 链路层、PHY、跳频与天线 | 抓包空口、射频认证与芯片日志 |

- `btsnoop` 是常见 HCI 日志格式，Android 开发者选项中的 Bluetooth HCI snoop log 常生成 `btsnoop_hci.log` 一类文件；Linux 上 `btmon` 可实时看 HCI。 抓取只应在自己的测试机/设备上、遵循隐私与公司政策，日志可能含设备地址和业务数据，不能公开上传。
- Wireshark 读取后先确认是否包含 Host/Controller 两侧与时间同步，否则会误读“丢包”。

- Vendor HAL、厂商固件和 `GD` 细节不是公开 App API，第三方开发者不能依赖隐藏反射或系统私有接口来改路由、提权或绕过扫描限制。
- 若问题只在某机型出现，应收集系统版本、厂商构建号、固件、权限、GATT 时序、HCI 日志与最小复现，再向芯片/系统合作方反馈；公开 App 要有权限拒绝、蓝牙关闭和协议栈异常的降级路径。

## 第三部分：LE Audio、抓包防御、认证与毕业架构

### 第 14 课 LE Audio、LC3、Isochronous、Auracast 与 Bluetooth Mesh

**一句话：传统 BLE 以短报文和事件为主，LE Audio 则面向同步音频。**

- 它使用 `LC3` 编解码器在较低码率下提供可调音质与功耗选择，并引入 `Isochronous` 同步通信：`CIS`（Connected Isochronous Stream）是面向已连接设备的同步流，`BIS`（Broadcast Isochronous Stream）是广播同步流。
- 具体角色、编解码能力与系统 API 由 Android、芯片和音频生态支持程度决定。

- `Auracast` 是建立在 BLE Audio 广播音频能力上的广播分享体验，适合场馆多接收端同时收听，但必须考虑听力辅助、隐私、音量控制、频道选择与恶意广播干扰。
- `Bluetooth Mesh` 则是另一条路线，以节点、元素、模型、发布/订阅和受控泛洪中继组成多跳网络，适合大量低功耗设备的状态传播；它不是为高吞吐音视频设计，也不能把中继无限放大。

| 技术 | 面向 | 优势 | 关键边界 |
| :--- | :--- | :--- | :--- |
| **LE Audio + LC3** | 双向/广播音频 | 低码率、可配置质量、生态演进 | 需手机/耳机/固件能力与地区支持 |
| **CIS** | 已连接同步音频 | 同一组内可协调多流 | 连接与调度复杂，需真机验证 |
| **BIS / Auracast** | 广播同步音频 | 一对多接收 | 频道发现、隐私与公共场景治理 |
| **Bluetooth Mesh** | 大规模控制网络 | 多跳、发布订阅、低功耗节点 | 网络密钥与中继管理，不是高带宽传输 |

- 工程评估不能只看“支持新标准”。 用户现有耳机是否兼容、Android 是否开放对应 API、音频焦点如何切换、助听设备有无延迟、电量是否足够，都影响产品可用性。 测试要包含双耳同步、手机来电/通知打断、断线重连和不同距离。 若系统不提供公开 API，App 不得伪装系统音频 Profile 或绕过生态许可。

Mesh 安全则要正确配置网络密钥、设备密钥、节点移除与 IV 更新，不能把调试后门密钥写进量产固件。

泛洪网络需要控制中继 TTL、缓存与消息频率，避免广播风暴耗电。

应用界面要能说明设备离线与中继路径，不要承诺即时控制和无限覆盖。

<hr class="ztjh-merge-sep" />

**衔接：厘米级定位：AoA、AoD 与 Channel Sounding**

**一句话：蓝牙测距与定位是多条技术路线。**

- `AoA`（Angle of Arrival）通过接收端多天线阵列估计信号来向，`AoD`（Angle of Departure）由发送端按天线切换发射，让接收端估计离开角；它们需要天线阵列、相位与时钟校准，应用不能只解析广播就得到角度。

- 蓝牙 6.0 引入的 `Channel Sounding` 属于标准化的精细测距能力方向，强调多路径与安全测距，但具体设备、芯片与 Android 支持必须以当前官方规范为准。

| 技术 | 得到的量 | 必要硬件/条件 | 典型限制 |
| :--- | :--- | :--- | :--- |
| **RSSI 粗估** | 信号强度趋势 | 普通 BLE 收发机 | 遮挡、方向与发射功率使误差大 |
| **AoA** | 相对到达角 | 接收端多天线与校准 | 多径、阵列方向与部署角度 |
| **AoD** | 相对离开角 | 发送端多天线切换 | 设备支持、同步与室内校准 |
| Channel Sounding | 距离/相位类测距信息 | 支持新规范的双端与协议栈 | 标准成熟度、机型与法规需核对 |

厘米级是理想条件和校准后的目标，不是任意室内环境都能保证。

多径、人体、金属、天线方向、同步误差与恶意中继都会影响结果。

厘米级是理想条件和校准后的目标，不是任意室内环境都能保证。多径、人体、金属、天线方向、同步误差与恶意中继都会影响结果。 安全门禁若要把距离当授权条件，应采用挑战响应、距离边界检查、多锚点融合、用户确认与速率限制，不能把“看起来很近”当唯一认证。

隐私方面，持续跟踪匿名广播会形成移动轨迹。

应用只收集完成功能所需的最少数据，提供明确开关与保留期限；设备厂商应使用轮换地址和授权机制。

定位算法报告应包含锚点位置、坐标、置信区间、失败率与环境条件，而不是只展示一张“厘米级”宣传图。

没有硬件与校准数据时，只能标注为仿真或估算。

- 定位产品还要区分“设备相对位置”和“用户绝对位置”：在自家房间知道门锁在 1 米内，与向云上传用户实时轨迹，隐私风险不同。 企业场景应采用区域级权限、数据最小化、保留期限与审计；消费场景需让用户知道何时正在定位、如何关闭与删除。
- 部署 AoA/AoD 时需要天线阵列标定、参考点采集、人员和设备移动后的复测，Channel Sounding 也需要双端能力与规范支持。 没有现场标定，就不应把图上的点称为真实厘米级坐标。

### 第 15 课 专业抓包与系统排障：Wireshark、btmon、tcpdump 与 dumpsys

**一句话：Wireshark、btmon、tcpdump 与 dumpsys。**

- 无线问题要按层次取证。
- `nRF Connect` 适合快速看 BLE 广播、GATT 服务、RSSI、连接与读写；`Wireshark` 可解析 btsnoop/HCI、部分 Wi-Fi 帧与多协议；Android 的 `HCI snoop` 日志（常见文件 `btsnoop_hci.log`）用于看 Host/Controller 交互；Linux `btmon` 可实时查看 HCI；`tcpdump` 看 IP 层；`dumpsys bluetooth_manager` 和 `dumpsys wifi` 看系统状态。
- 抓包必须在自有设备和授权网络进行，日志应脱敏。

| 工具 | 观察层 | 适合回答 | 证据边界 |
| :--- | :--- | :--- | :--- |
| **nRF Connect** | BLE 应用/GATT | 广播是否存在、服务与通知是否正常 | 不代表自有 App 权限/队列正确 |
| Wireshark + btsnoop | HCI/更上层 | 连接、ATT 请求、状态码与重传 | 不是完整 Wi-Fi 空口抓包 |
| `btmon` | Linux HCI | 控制器事件与命令时序 | 依赖权限、设备和日志质量 |
| `tcpdump` | IP 层 | TCP/UDP、DNS、重传与握手 | 加密内容不可见，需合法授权 |
| **dumpsys** | Android 系统状态 | 权限、扫描、网络、连接与状态机 | 快照非全量时序，厂商字段不同 |

```bash
# 示例仅用于自有测试设备/授权环境
adb shell dumpsys bluetooth_manager
adb shell dumpsys wifi
adb bugreport
btmon
sudo tcpdump -i any -w authorized-lab.pcap

```

- `adb bugreport` 与抓包可能包含账号、位置、设备标识和业务流量，不能上传公共网盘；收集前做最小化与脱敏，测试结束删除敏感原始文件。 分析时先统一时钟、标注扫描/连接/写 CCCD/固件升级时间线，再对照 API 日志和 HCI 状态码。 不要一开始就修改底层参数；没有证据的调参只会制造更多变量。

- 常见误区是把 `tcpdump` 看不到加密内容当成“没通信”，或只看手机日志而忽略外设端。 BLE 问题至少对齐手机 App、Android 系统、HCI、外设日志四层；Wi-Fi 问题对齐 App NetworkCallback、系统网络、DHCP/DNS、抓包与 AP。
- 每次修复只改变一个因素并重新测量，才能把根因写进复盘。

### 第 16 课 经典无线漏洞成因与防御加固（纯防御）

**一句话：本章只解释公开漏洞类别与产品加固，不提供攻击步骤、利用代码或绕过系统权限的方法。**

- `MITM`（中间人）是攻击者位于双方通信路径中冒充身份；蓝牙配对若认证不足、密钥管理弱或用户确认被绕过，可能导致错误设备被信任。

- `KNOB` 的公开研究揭示旧式配对协商中熵降级风险，`Dragonblood` 揭示 WPA3 早期 SAE 实现/握手在特定条件下被离线猜测或 DoS 风险；这些都需要厂商修补并升级安全策略，应用不能靠自写“防攻击协议”解决。

- `KRACK` 是 WPA2 四次握手状态机实现相关的重装/密钥安装风险，`BlueBorne` 涉及蓝牙栈实现中的远程代码执行/信息泄露类漏洞。 它们提醒工程团队：加密算法名称不等于实现永远安全，协议栈、内核、SDK 与固件的版本同样属于攻击面。 防御重点是及时更新、最小暴露、正确配置与可监控的恢复，而不是教用户关闭加密。

| 风险类别 | 根因方向 | 产品防御 |
| :--- | :--- | :--- |
| **MITM** | 身份认证弱、用户确认被绕过、错误信任 | 优先 LESC/Numeric Comparison，明确设备身份 |
| **KNOB** | 旧配对协商能力降级 | 更新系统/固件，拒绝仅支持不安全模式的设备访问管理数据 |
| **KRACK** | WPA2 握手状态机实现缺陷 | 更新 AP 与客户端补丁，合理启用 PMF/WPA3 兼容策略 |
| **Dragonblood** | 早期 WPA3/SAE 实现与握手风险 | 升级规范与固件，避免多次泄露失败细节，按官方建议配置 |
| **BlueBorne** | 蓝牙栈实现漏洞 | 及时安全更新，关闭不需要的蓝牙可发现模式，网络隔离 |

安全评审要从“未绑定设备能做什么”开始：能否改固件、读位置、控制锁、写 Wi-Fi 凭据？

管理命令应要求绑定与授权，失败重试要限速，错误消息不能泄露密钥/内部状态。

配对数字必须由用户明确比较，不能自动点“同意”；设备缺少防 MITM 能力时，应降低权限并说明风险，而不是默默接受。

- 对 Wi-Fi，目标 AP/客户端使用 WPA2/WPA3 安全配置、关闭过时协议、正确部署 PMF 与企业证书；对 BLE，优先现代安全连接与隐私地址；对公网更新，固件包签名验证并防止降级。 漏洞修复后要做回归：协议互操作、旧用户升级、回滚、抓包确认安全模式未被降级。 所有验证仅在自有设备授权范围内进行。
#### 1. 纯防御：概念来路与适用边界

- 安全加固不应停在“已打补丁”四个字。 发布前至少验证：已绑定用户与未绑定用户权限不同；固件包签名错误时拒绝升级；配对/服务变化后旧密钥不可复用；日志不打印 Wi-Fi 口令、Token 或完整设备隐私标识；系统版本与固件版本可追溯；安全公告有负责人和用户升级路径。
- 若产品使用第三方 SDK，应获取其版本、漏洞响应与隐私说明，并在 SBOM/依赖清单中登记。

### 第 17 课 量产合规与全球认证：SIG、QDID、FCC、SRRC、CE

**一句话：无线设备从开发板到量产要经过射频、协议、安全、电磁兼容与法规认证。**

- 使用 Bluetooth SIG 规范与认证流程时，需要确认会员身份、产品列表与 `QDID`（Qualification Design ID）或后续官方体系中的设计证明；具体认证路径、费用和声明形式可能变化，应通过 Bluetooth SIG 官方渠道核对。
- QDID 不是“通用通行证”，不同地区还要求 FCC、SRRC、CE 等各自合规评估。

| 项目 | 主要关注 | 量产注意 |
| :--- | :--- | :--- |
| Bluetooth SIG / QDID | 蓝牙规范符合、能力声明与互操作 | 固件/模块变化是否影响已认证配置 |
| `FCC` | 美国射频/无线设备合规与标识 | 模块复用、天线增益、主机集成条件 |
| `SRRC` | 中国无线电发射设备型号核准相关要求 | 频段、功率、型号与销售范围 |
| `CE` | 欧洲相关指令/法规与符合性声明 | 无线、EMC、安全与 RED 等技术文件 |

不同国家/地区法规与频段、发射功率、DFS/TPC、SAR/暴露评估、电池安全和标签要求会变化；课程不提供法律豁免或“认证包过”捷径。

工程师应保留天线设计、射频测试、模块规格、固件版本、原理图、用户手册与整改记录。

使用预认证模块不等于整机自动合规，仍需确认模块集成条件与外壳/天线影响。

```text
certification_flow:
  requirement_review -> EVT_radio_debug -> DVT_module_integration
  -> compliance_prescan -> certification_lab_test -> fixes
  -> certificate_and_label -> MP_build_freeze -> production_audit

```

- 认证排期要与产品计划并行，不能等 App 上架前一周才开始。 硬件改天线、换屏蔽罩、升发射功率、修改射频前端或使用不同模块都可能影响测试。 量产阶段还要控制物料一致性、烧录固件、MAC/证书准备和测试夹具；测试命令仅用于工厂/授权环境，不对外发布后门。
- 产品页面宣传“Wi-Fi 7/Bluetooth 6”时必须与最终认证能力和固件实际支持一致。

### 第 18 课 毕业通关架构：BLE 配网 + 串行队列 + DFU + Wi-Fi 绑定

**一句话：目标是设计一套跨机型稳定互联 SDK。**

- **系统由三层组成**：设备发现/配网层、BLE 连接与操作队列层、Wi-Fi/云端传输层。

- 第一层先扫描并让用户确认物理设备，通过 `BLE配网` 安全发送 Wi-Fi 凭据；第二层用 `Operation Queue` 串行执行服务发现、MTU 协商、CCCD 与命令；第三层等待设备联网成功，再用 `WifiNetworkSpecifier` 或系统 NetworkCallback 绑定需要的网络。
- DFU 应独立状态机，从受控 BLE 通道升级失败可恢复。

| 状态 | 输入/输出 | 失败处理 |
| :--- | :--- | :--- |
| **DISCOVER** | 广播过滤、用户确认设备 | 超时停止 scan，显示重试 |
| **PROVISION** | 加密发送 SSID/凭据、设备连接路由器 | 区分密码错、2.4GHz 不兼容、路由失败 |
| CONNECT_GATT | 串行 connect/discover/MTU/CCCD | 133 限次退避、关闭旧 gatt |
| WIFI_BIND | NetworkRequest/NetworkCallback 或设备热点绑定 | 用户拒绝、无互联网、绑定失败可退出 |
| **READY** | 业务收发、质量监控、后台策略 | 断开清理队列，按业务选择重连 |
| **DFU** | 签名验证、分块、验签、重启确认 | 保留旧镜像，断点/回滚 |

```text
start_provision(scene)
  -> stopScanWhenFound()
  -> queue: connect -> discover -> requestMtu -> enableNotify
  -> sendEncryptedWifiCredential()
  -> waitDeviceStaConnected()
  -> bindSelectedNetwork()
  -> ready / safeRollback()

```

- 跨机型验收至少覆盖 Android 12 与 16、不同蓝牙芯片、Wi-Fi 仅 2.4GHz 路由器、双频合一、隐藏 SSID、弱网、来电打断、息屏、权限撤销、蓝牙/Wi-Fi 开关和电量低。
- 性能指标包括配网 P50/P95 成功时间、GATT 命令超时率、133 重试成功率、DFU 断点恢复率、后台 30 分钟存活与耗电。 所有失败都要能解释并回到安全状态，不能让用户看到永远旋转的对话框。

- 安全上，配网会话绑定设备身份与一次性随机数，凭据不写日志；DFU 包签名和版本防降级；Wi-Fi 只绑定用户授权网络；调试抓包仅在授权环境。 若系统 API 限制后台 Wi-Fi 绑定或厂商会杀掉服务，应遵守平台政策并通过通知、用户确认或轻量定时任务实现，而不是滥用自启动、关闭省电或绕过权限。
- 最终交付包括 API 文档、状态机图、错误码、测试矩阵与支持日志脱敏规则。

### 第 19 课 蓝牙 / Wi-Fi 无线互联工程师面试 10 连问

1. **BLE 读写通知如何保证不丢？** 用串行队列保证一次一个 GATT 操作；关键命令用 Write/Indicate 和业务 ACK，高频流才用 Write Without Response/Notify，并做分包、超时、重试与幂等。`onCharacteristicChanged` 要复制数据并处理背压。
2. **status 133 怎么查？** 先看是否扫描未停就连接、多个操作并发、旧 gatt 未关闭、信号弱或厂商问题；用 stopScan、串行队列、close、限次退避和日志证据排查，不能盲目重试。
3. **MTU、DLE 与 PHY 有何区别？** MTU 是 ATT 层载荷协商，DLE 是链路层数据长度扩展，PHY 决定 1M/2M/Coded 的速率与距离取舍。吞吐还取决于 Connection Interval、每事件包数和实际调度。
4. **连接参数怎么调？** Interval 决定唤醒频率，Slave Latency 允许空闲跳过事件，Supervision Timeout 判断断链；功耗、时延、误判断线三角平衡，需真机协商与验证。
5. **Just Works 和 Numeric Comparison 差什么？** 前者便捷但缺少防 MITM 的用户验证，后者让两端比较数字，能提升身份确认。高价值操作应优先带认证的配对并限制未绑定权限。
6. **RPA、IRK 如何兼顾隐私与重连？** IRK 用于解析轮换的 Resolvable Private Address，绑定双方能恢复身份，旁观者不能仅靠固定地址长期跟踪；应用不应广播固定隐私标识。
7. **Android 12+ 蓝牙权限如何设计？** 扫描、连接、广播分别对应 BLUETOOTH_SCAN、CONNECT、ADVERTISE；扫描若声明 neverForLocation 必须与实际用途一致，旧系统还要兼容定位权限与定位开关。
8. **WifiNetworkSpecifier 与 Suggestion 的区别？** Specifier 更像为当前业务请求并绑定某个网络，Suggestion 是向系统建议、由用户同意管理；两者都不能绕过用户选择，绑定后要释放 NetworkCallback/bindProcessToNetwork。
9. **WPA3、SAE、PMF 是什么关系？** WPA3 是安全套件，SAE 是其口令认证机制，PMF/802.11w 保护管理帧；安全要同时看客户端/AP 支持、证书、企业 EAP 与部署，不是打开一个名字就绝对安全。
10. **KRACK、KNOB、BlueBorne 如何回答防御？** 说清是协议/实现漏洞类别与影响，重点是系统/固件修补、现代安全模式、最小暴露、配对确认、抓包回归与漏洞管理；绝不展示利用步骤或攻击代码。

- 面试官会追问证据与边界。 准备一个自己完成的无线案例：画出状态机、解释一次超时或 133 的根因、给出抓包或日志证据、说明功耗/吞吐取舍和真机未验证项。 不要背诵“支持 Wi-Fi 7 就是 320MHz、4096-QAM”而忽略协议能力、认证、AP 与终端限制。
- 诚实区分知识、仿真与硬件实测，是高级工程师可信度的一部分。

#### 1. 无线安全通信验证与面试思路

用两块自有板或官方模拟器，建立只读传感器与带认证的控制通道，绑定设备身份、轮换密钥、处理断链重连和解绑。

故意输入重复/越界命令、错误密钥、过期会话和恶意长度，确认拒绝对端不崩；测距离/遮挡/并发 Wi-Fi 下的丢包和功耗，调整一个参数并保留其他对照。

用两块自有板或官方模拟器，建立只读传感器与带认证的控制通道，绑定设备身份、轮换密钥、处理断链重连和解绑。 故意输入重复/越界命令、错误密钥、过期会话和恶意长度，确认拒绝对端不崩；测距离/遮挡/并发 Wi-Fi 下的丢包和功耗，调整一个参数并保留其他对照。

核对材料包括协议、配对/加密模式、固件版本、MTU/重试、信道、天线位置、吞吐/延迟/耗电、越权与重放拒绝、用户关闭与数据删除；不得监听无关设备或采集他人 MAC。

不得监听无关设备或采集他人 MAC。
