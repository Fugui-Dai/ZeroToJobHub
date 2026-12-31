# ESP32 零基础到精通：Arduino 与 MicroPython 双栈创客实战（33 课 + 3 附录）


> **电子电气与网络安全四条绝对红线（学前必读）**
>
> 1. **3.3V 逻辑电平铁律**：所有 ESP32 系列芯片的 GPIO 耐压上限约为 3.6V，常规工作电平为 **3.3V**。严禁将 5V 信号（如传统 Arduino Uno TX、未分压的 HC-SR04 Echo）直接连入 GPIO，必须用**电阻分压电路**或**双向电平转换模块**。
> 2. **220V 交流强电隔离红线**：**严禁**新手在面包板、洞洞板或裸露桌面接触或测试 220V 市电！控制交流家电优先选 3C 认证成品智能插座；确需弱电控强电时，必须使用**光耦隔离成品模块 + 保险丝 + 全封闭绝缘外壳**，并在断电后操作。
> 3. **锂电池充放电安全红线**：18650 或 LiPo 电芯必须带**过充/过放/短路保护板（PCM/BMS）**，搭配专用充电管理芯片（如 TP4056 / IP5306，常规充电电流 ≤ 0.5C）。严禁反接、短路、针刺或使用鼓包电池，勿在无人看管时于易燃物旁充电。
> 4. **无线凭证与密钥安全红线**：Wi-Fi 密码、MQTT 账号密码与 API Key **严禁硬编码提交至公开仓库**。务必拆入本地 `secrets.h` / `secrets.py` 并写入 `.gitignore`。课程代码仅用于自有或已授权的局域网设备。

## 阶段一：零基础入门、选型防烧与双栈环境搭建（第 1–6 课）

### 第 1 课 `【零基础必修】` 课程全景、双栈学习路线与离线创客实验室

很多人买回第一块 ESP32，刚通电不是电脑死活找不到串口，就是不小心把 5V 传感器怼上去，板子当场发烫冒烟。这门 33 课就是为了让你**先学会不烧板、再学会双栈通吃（Arduino C++ + MicroPython）**，最后亲手做出能放上书桌的桌面天气台与智能家居节点。

#### 九步零基础通关表（1→9）

按顺序补齐“元件 → 芯片 → 工具 → 语言 → GPIO → 无线 → 网络 → 后端入库 → Home Assistant”。不要先学 Spring Boot 再回头补 3.3V 接线，也不要把 Home Assistant 当成数据库后端。

| 正确顺序 | 目标 | 本课位置 | 跨课补充 | 通过判据 |
| --- | --- | --- | --- | --- |
| 1 | 电阻、LED、传感器、电源与安全接线 | 第 1、3、4 课 | [电子电路与电工基础](../electronics-circuits-foundation/电子电路与电工基础_芯片单片机物联网无人机必修.html) | 能独立算出 LED 限流电阻，通电前会测 3V3 与 GND 不短路 |
| 2 | 芯片、开发板与 GPIO 选型 | 第 2、7 课 | 本课附录 A | 能避开 Strapping、Flash/PSRAM 与 ADC2/Wi-Fi 冲突 |
| 3 | Arduino IDE 2.x 安装、库与串口排错 | 第 5 课 | 本课第 5、23 课 | 能选对开发板与串口，稳定编译上传并看到 115200 日志 |
| 4 | 嵌入式 C/C++ 最小语法 | 第 13 课 | [C 语言系统课](../c-zero-to-job/index.html)、[C++ 系统课](../cpp-zero-to-job/cpp_full_course.html) | 能解释 uint32_t、位掩码、char[]、指针、struct 与 volatile |
| 5 | GPIO 输入输出与非阻塞状态机 | 第 6、8 课 | 第 14 课 | 短按只翻转一次 LED，长按 1.5 秒只触发一次日志 |
| 6 | Wi-Fi 与 BLE 通信 | 第 16、19 课 | 第 20 课 | 2.4 GHz Wi-Fi 可自动重连；手机能通过 GATT 写入 0/1 控灯 |
| 7 | HTTP 与 MQTT 网络通信 | 第 17、18 课 | 第 27 课 | 能携带 Token POST JSON，并用 MQTT LWT 显示在线/离线 |
| 8 | ESP32 → Spring Boot → MySQL 入库 | 第 33 课 | [Spring Boot](../springboot-zero-to-job/SpringBoot从零到求职完整教程.html)、[MySQL](../mysql-zero-to-job/MySQL零基础到精通完整教程.html) | 串口收到 201，数据库中能查到同一 deviceId 与 sampleId |
| 9 | Home Assistant 本地自动化 | 第 18 课 | [Home Assistant 全屋智能](../smarthome-ha-esphome-nodered-course/全屋智能与低代码IoT中枢_HomeAssistant_ESPHome_NodeRED与Matter实战教程.html) | HA 自动发现并控制灯开关实体，断外网仍能在局域网内控制 |

#### 新手 50 元入门物料最小清单

价格按下单时普通电商散件估算。家里已有 USB 充电头与数据线时，优先把预算留给开发板和传感器；不要购买来路不明的“兼容 5V 电源”，也不要省掉万用表。

| 物料 | 最低可用规格 | 预算 | 用途与验收 |
| --- | --- | ---: | --- |
| 开发板 | ESP32-C3 SuperMini 或经典 ESP32 DevKit，已焊排针 | 10–15 元 | 能稳定枚举串口并烧录点灯程序 |
| 面包板 | 400 孔或 830 孔 | 2–4 元 | 电源轨连续，插拔后不松脱 |
| 杜邦线 | 公对公 40 根 + 公对母 40 根 | 3–5 元 | 蜂鸣档抽测 3 根均导通 |
| 基础元件 | 5 mm LED、220Ω、10kΩ、轻触按键 | 3–5 元 | LED 串联电阻后亮度正常，按键可回读 LOW |
| 温湿度传感器 | DHT22 3.3V 模块或 BME280 模块 | 10–15 元 | 连续读到合理温度与湿度，无 NaN |
| USB-C 数据线 | 标明支持数据传输，短粗线 | 0–5 元 | 插上后设备管理器出现新 COM 口 |
| 5V/2A USB 电源 | 已有合规充电头可计 0 元 | 0–8 元 | 单独给电机/灯带供电时电压稳定 |
| 合计 | 约 30–57 元，按已有线材与当地价格控制在 50 元上下；另配合格万用表更稳妥 | 约 30–57 元 | 先跑通点灯、按键和 DHT22 三件事再扩充 |

#### 最小可动手步骤（1-2-3）

1. 花 30 秒通读页面顶部的**四条绝对安全红线**（重点记住：ESP32 是 **3.3V**，不能直插 5V 信号）。
2. 滑动到下方 **100% 离线运行的 ESP32 创客实验室**，在第一个标签页分别切换 **ESP32 经典款** 和 **ESP32-S3**。
3. 找出至少 2 个绿色**推荐安全脚**和 2 个红色**禁碰脚**；再点开第二个标签页，试算一次 LED 限流电阻与 5V→3.3V 分压。

<!-- WIDGET:esp32_maker_lab -->

**预期现象**：实验室界面实时高亮安全引脚与禁碰引脚，并自动匹配标准 E24 限流电阻阻值（如红光 LED 在 3.3V 下推荐 `220Ω–330Ω`）。

#### 新手最常踩的 2 个坑

- **坑 1：拿手机“纯充电线”当数据线**。插上电脑灯亮着，但设备管理器永远不弹串口——90% 是线里只有两根电源芯，没有数据芯。
- **坑 2：只看便宜买错板**。新手优先买**已焊好排针**的板子，省去焊锡门槛；别一上来就买裸模组或无天线 `U` 后缀版。

<details class="ztjh-deepdive" open><summary>想深入了解原理 / 进阶规范（选读）：双栈对比与百元物料清单</summary>

这门课用同一套硬件电路同时提供 **Arduino C++（含 PlatformIO）** 与 **MicroPython（Thonny）** 对照代码，完整覆盖 Wi-Fi 配网 → MQTT 接入 Home Assistant → 网页控制 → Deep Sleep 续航 → 桌面天气台 → 迁移 ESP-IDF → 成本估算与求职 10 问。

| 对比维度 | Arduino C++（IDE / PlatformIO） | MicroPython（Thonny / VS Code） |
| --- | --- | --- |
| 上手速度 | 中等（需理解分号、类型与编译上传） | 极快（插上即跑交互式 REPL） |
| 运行性能与实时性 | 高（原生编译为机器码，中断响应快） | 中等（解释执行，存在垃圾回收 GC 停顿） |
| 第三方传感器库丰富度 | 极高（几乎所有淘宝模块都有现成库） | 中高（主流库齐全，冷门屏幕常需自写驱动） |
| 调试体验 | 串口打印 + PlatformIO 日志过滤 | REPL 逐行实时试错，测传感器极度爽快 |
| 最适合阶段 | 稳定成品、高频舵机/屏显、低功耗固件 | 教学入门、快速原型验证、逻辑脚本调试 |
| 后续进阶路径 | 平滑升级 PlatformIO 或官方 ESP-IDF | 转战 C/C++ 获取更精细内存与安全控制 |

**最小可用实验台物料清单（新手百元内就能配齐）：**

| 物料名称 | 推荐规格 | 预估费用区间 | 作用与注意事项 |
| --- | --- | --- | --- |
| ESP32 主控板 | ESP32-S3 DevKitC 或 ESP32 经典款 | 约 18–38 元 | 建议买已焊好排针的板子，省去新手焊锡门槛 |
| 面包板与杜邦线 | 830 孔面包板 + 公对公/公对母各 40 根 | 约 12–20 元 | 选纯铜或质量好的线，劣质铝线易接触不良 |
| 基础元器件包 | 5mm LED、220Ω/1kΩ/10kΩ/20kΩ 电阻、轻触按键、电位器 | 约 15–25 元 | 务必确认有 10kΩ 与 20kΩ 电阻做分压实验 |
| 常用传感器与屏 | DHT22 或 BME280 + 0.96 寸 I2C OLED (SSD1306) | 约 25–45 元 | 全部优先买 **3.3V 兼容** 版本 |
| 测量与连接线 | 入门数字万用表 + 短粗带数据脚的 USB-C 线 | 约 35–60 元 | 很多“识别不到板子”其实只是纯充电线惹的祸 |

</details>

**本课自检目标**：明确课程四大安全红线；在离线实验室里分别找出“经典款”和“S3”各 2 个安全脚与 2 个禁碰脚。

### 第 2 课 `【零基础必修】` ESP32 家族全景：经典款、S2、S3、C3 与 C6 怎么选

搜 ESP32 开发板时满屏都是 `WROOM-32`、`S3-N16R8`、`C3 SuperMini`、`C6`——买错型号不仅白花钱，还会遇上“想做蓝牙配网却没蓝牙”“两个 C 口插错传不进代码”的尴尬。

> 🖼️ **配图占位（P-635）**：`assets/illustrations/esp32-arduino-micropython-zero-to-master-course/01-esp32-family-pinout-safety.webp`（16:9）—— ESP32 经典款/S3/C3/C6 四大系列对比与 3.3V GPIO 引脚安全分区示意图。

#### 最小可动手步骤（1-2-3）

1. 看一眼你手里开发板金属屏蔽盖上的丝印，记下 **系列名**（如 `S3`、`C3`、`WROOM-32`）与 **后缀**（如 `N16R8`）。
2. `N` 后面是 **Flash 闪存大小**（存代码和网页，建议 **N8 起步**），`R` 后面是 **PSRAM 扩展内存**（跑彩屏/复杂网页更流畅）。
3. 如果你的 S3 板子有 **两个 USB-C 口**，初学烧录和看日志请优先插丝印写着 **`COM` 或 `UART`** 的那一个。

**预期现象**：10 秒内你就能准确报出自己板子的系列、存储容量，并插对不会掉线的烧录口。

#### 新手最常踩的 2 个坑

- **坑 1：买 ESP32-S2 去做 BLE 蓝牙配网**。**S2 完全没有蓝牙**！要连老式蓝牙音箱只能选**经典款**。
- **坑 2：误买带 `U` 后缀模组（如 `WROOM-32U`）**。它没有板载 PCB 天线，不外接贴片天线 Wi-Fi 信号只有 1 米远。

<details class="ztjh-deepdive" open><summary>想深入了解原理 / 进阶规范（选读）：五大系列对比、选板与双 C 口原理</summary>

| 芯片系列 | CPU 架构与核数 | 无线能力 | USB 接口特点 | 典型优势 | 常见注意事项 |
| --- | --- | --- | --- | --- | --- |
| ESP32 经典款 | Xtensa LX6 双核 240 MHz | Wi-Fi 4 + 经典蓝牙 + BLE 4.2 | 外挂 CH340/CP2102 串口芯片 | 资料最多、便宜皮实、唯一支持经典蓝牙 | GPIO34-39 仅输入无上拉；GPIO12 拉高会导致启动失败 |
| ESP32-S2 | Xtensa LX7 单核 240 MHz | 仅 Wi-Fi 4（**无蓝牙**） | 原生 USB | 适合纯 Wi-Fi 小玩具、USB 键鼠模拟 | 不支持 BLE 蓝牙配网 |
| ESP32-S3 | Xtensa LX7 双核 240 MHz + AI 向量 | Wi-Fi 4 + BLE 5.0 | 原生 USB（部分板双 C 口） | 算力强、内存大、适合彩屏/语音/桌面台 | 带 R8（8MB Octal PSRAM）时 GPIO35-37 被内部占用 |
| ESP32-C3 | RISC-V 单核 160 MHz | Wi-Fi 4 + BLE 5.0 | 原生 USB | 极致小巧省钱、适合温湿度节点与插座 | GPIO 数量少；SuperMini 天线紧凑 |
| ESP32-C6 | RISC-V 高性能核 + 低功耗核 | Wi-Fi 6 + BLE 5.3 + Thread/Zigbee | 原生 USB | **全系无 ADC2 冲突**，面向 Matter 未来生态 | 部分冷门老 Arduino 库兼容略滞后 |

| 型号 | Classic BT | BLE | Wi-Fi | 上电高危 Strapping | ADC2/Wi-Fi 冲突 | 选型结论 |
| --- | --- | --- | --- | --- | --- | --- |
| ESP32 经典款 | **支持**（`BluetoothSerial`） | BLE 4.2 | Wi-Fi 4，2.4 GHz | `GPIO0/2/5/12/15`，其中 `GPIO12` 上电拉高风险最高 | ADC2 与 Wi-Fi 共享资源 | 唯一可做 Classic BT；资料多，适合教学与老音箱项目 |
| ESP32-S3 | **不支持** | BLE 5.0 | Wi-Fi 4，2.4 GHz | `GPIO0/3/45/46` | ADC2 与 Wi-Fi 冲突 | 屏幕、语音与 AI 原型首选；不能用 `BluetoothSerial` |
| ESP32-C3 | **不支持** | BLE 5.0 | Wi-Fi 4，2.4 GHz | `GPIO2/8/9` | `GPIO5` 属 ADC2，开 Wi-Fi 时避开 | 体积小、成本低，适合温湿度节点与单路继电器 |
| ESP32-C6 | **不支持** | BLE 5.3，另有 Thread/Zigbee | Wi-Fi 6，2.4 GHz 802.11ax | `GPIO8/9/15` | **无 ADC2**，模拟采样统一走 ADC1 | 面向 Matter/Thread；新项目先核对库与开发板支持 |

- **一句话排除法**：S2 无蓝牙；S3/C3/C6 只有 BLE。需要经典蓝牙串口（例如连接仅支持 SPP 的老设备）时，只能选经典 ESP32。
- **引脚边界**：上表用于设计前初筛，落板前仍须对照具体模组 datasheet 与开发板原理图；R8 Octal PSRAM、Flash 与原生 USB 占用脚不可挪作普通 GPIO。

- **选板速配**：零基础第一块板选 **ESP32-S3（N8R8/N16R8）** 或经典款 DevKit V1；多节点温湿度小盒子选 **C3 / C6**；要连老式蓝牙音箱只能选 **经典款**。
- **双 Type-C 口原理**：`COM / UART` 口连接独立 CH340/CP2102 芯片，程序崩溃也不易丢串口；`USB / OTG` 口直连原生 GPIO19/20，适合玩 USB 键鼠模拟。若原生口传不进代码，按住 `BOOT` 不放 → 短按 `RST/EN` → 松开 `BOOT` 即可强进下载模式。

</details>

**本课自检目标**：说清 ESP32 经典款、S3、C3、C6 各自最适合的场景，并看懂手中开发板丝印上的 `N`、`R` 含义。

### 第 3 课 `【零基础必修】` 面包板、杜邦线与万用表入门：通电前 5 秒救板术

线插好兴冲冲插上 USB，结果板子灯一闪就灭、电脑弹出“USB 端口电涌”——十有八九是正负极插进同一排孔直接短路了。养成**通电前拿万用表“滴”5 秒**的习惯，能救回十块开发板。

#### 最小可动手步骤（1-2-3）

1. **断电测短路**：把万用表旋到**通断蜂鸣档**（像小喇叭/Wi-Fi 波纹图标），在**不插 USB** 的状态下，用红黑表笔分别碰 `3V3` 与 `GND`。
2. **插电测电压**：确认没短路后再插上 USB，把万用表旋到**直流电压档（`V⎓`，选 20V）**，黑表笔按住 `GND`，红表笔分别测 `3V3` 与 `5V/VIN`。
3. **不认识色环就测电阻**：把万用表旋到**电阻档（`Ω`）**，表笔搭在色环电阻两脚，直接读出真实阻值（220Ω / 1kΩ / 10kΩ / 20kΩ）。

**预期输出 / 现象**：

- 断电蜂鸣档测 `3V3` 与 `GND`：**最多“滴”半秒后静音**（电容充电正常现象），**绝不能持续长鸣**。
- 通电直流电压档测 `3V3` 脚：显示 **3.25–3.35V**；测 `5V/VIN` 脚：显示 **4.7–5.2V**。

#### 新手最常踩的 2 个坑

- **坑 1：830 孔面包板电源轨中段断开**。很多大面包板边缘的红蓝细线在第 30 行附近**物理断开**，另一半根本没电——用两根短线跨接即可。
- **坑 2：廉价杜邦线内部断芯 / 红黑线混用**。外观完好但内部不通时，用蜂鸣档测两头直接揪出并剪掉；坚持 **红=正极、黑=GND** 一眼防反接烧 OLED。

<details class="ztjh-deepdive" open><summary>想深入了解原理 / 进阶规范（选读）：面包板连通规则与杜邦线表</summary>

- **面包板内部连通**：左右/上下长排电源轨（红 `+`、蓝 `-`）纵向连通；中间核心区（`A–E` 与 `F–J`）每行横向 5 孔连通，中间**凹槽**完全隔开两侧。经典 38 针 ESP32 太宽时，可用窄体 30 针板、两块小板拼接或母对公杜邦线引出。

| 接头类型 | 常见用途 | 注意事项 |
| --- | --- | --- |
| 公对公（针-针） | 面包板内部跳线、连面包板电源轨 | 插孔过松易接触不良，I2C 偶发掉线先晃线 |
| 公对母（针-孔） | ESP32 排针或传感器连面包板 | 最常用的主力线，备足 10 cm 短线减干扰 |
| 母对母（孔-孔） | 带排针模块直接对插（如屏幕直连主板） | 核对 VCC/GND 丝印顺序，插反 1 秒可能烧 OLED |

- **排针虚焊排查**：若传感器时通时断，先查电源轨断开 → 再测杜邦线通断 → 最后看排针是否圆球状虚焊或连锡（新手优先买“已焊好排针”版本）。

</details>

**本课自检目标**：用万用表电阻档准确测出你手里 3 个不同阻值的色环电阻，并在断电状态下完成一次 `3V3` 与 `GND` 的短路蜂鸣自检。

### 第 4 课 `【核心必学】` 3.3V 防烧板铁律与电源基础：分压、共地与供电余量

ESP32 是 **3.3V 芯片**，但创客圈里流传着大量为经典 5V Arduino Uno 设计的老模块（如 HC-SR04 超声波、MQ 气体传感器、部分舵机和老款继电器）。掌握电平、限流、分压与共地规则，可避免绝大多数烧板故障。

#### 1. 三条物理铁律，贴在工作台墙上

- **铁律 A（电平不越界）**：ESP32 的 GPIO 输入高电平门槛约为 `0.75 × 3.3V ≈ 2.48V`，绝对耐压上限是 **3.6V**（请以对应芯片最新版 Datasheet 为准）。**严禁把 5V 信号直接连入 GPIO**。
- **铁律 B（限流保护 IO）**：单个 ESP32 GPIO 推荐持续输出电流控制在 **≤ 12 mA**（低于早期误传的 40 mA；常规指示灯 3–8 mA 即可）。点 LED 必须串限流电阻，公式为 `R = (3.3 - Vf) / I`。你可以直接用第 1 课离线实验室的第 2 个标签页秒算并自动匹配 E24 标准电阻。
- **铁律 C（功率与逻辑分离 + 共地）**：ESP32 的 `3V3` 引脚经过板载 LDO 稳压芯片供电，一般最大只能提供 **500 mA 左右**，且 Wi-Fi 发射即刻自己就要吃掉 250–450 mA。所以**舵机、直流电机、大功率 WS2812 灯带绝不能从 ESP32 的 `3V3` 脚取电**，必须使用独立外部 5V 电源供电，并**将外部电源的 GND 与 ESP32 的 GND 连在一起（共地）**。

#### 2. 5V → 3.3V 电阻分压实操（以 HC-SR04 超声波 Echo 为例）

当你手头只有一只 5V 版 HC-SR04（`VCC` 接 5V，发射脚 `Trig` 可被 3.3V 触发，但回波脚 `Echo` 会吐出 5V 脉冲），只要两颗电阻就能安全降压：

```text
5V 传感器 Echo 输出 ──[ R1 = 10 kΩ ]──┬──→ ESP32 GPIO（安全输入 ≈ 3.33V）
                                      │
                                [ R2 = 20 kΩ ]
                                      │
                                     GND（与 ESP32 共地）
```

计算验证：`Vout = 5.0 × 20 / (10 + 20) = 3.33V`。

如果手头没有 20 kΩ，用两颗 10 kΩ 串联当 20 kΩ，或者选 **`R1 = 4.7 kΩ / R2 = 10 kΩ`**（输出 `3.40V`，略偏高但仍在 3.6V 下），或者更稳妥的 **`R1 = 10 kΩ / R2 = 15 kΩ`**（输出 `3.00V`，余量充足且高于 2.48V 高电平门槛）。

**常用供电与电平转换方案速查表：**

| 场景需求 | 错误接法（高危） | 推荐安全做法 | 关键提醒 |
| --- | --- | --- | --- |
| 5V 单向数字输出进 ESP32 | 5V Echo/TX 直连 GPIO | 电阻分压（10kΩ + 15kΩ/20kΩ） | 适合低速信号（< 100 kHz） |
| 5V 与 3.3V 双向通信（如 I2C） | 直接对接或单向分压 | 双向逻辑电平转换模块（BSS138 类） | HV 接 5V，LV 接 3.3V，共地 |
| 驱动 SG90 微型舵机 | 舵机红线插 ESP32 `3V3` | 独立 5V/2A 电源供舵机，仅信号线连 GPIO，且共地 | 舵机堵转电流可达 700 mA+ |
| 驱动长条 WS2812 RGB 灯带 | 60 颗灯珠全靠 USB 口带 | 独立 5V 电源供电，数据脚串 330Ω 电阻防反射 | 满白 60 颗灯峰值可达 3.6A |
| 识别外部 5V 供电引脚 | 用万用表盲猜 `VIN`/`5V` | 看清丝印：`5V`/`VBUS` 通常直通 USB 5V | 部分板子接电池时 `5V` 脚无输出 |

<details><summary>为什么一定要“共地”？不共地会出现什么诡异现象？</summary>

电压永远是“两点之间的电位差”，而不是某个节点的绝对数值。如果外部 5V 电源给舵机供电，而它的 GND 没有连到 ESP32 的 GND，那么 ESP32 发出的“3.3V 高电平”在舵机看来就是一个漂浮不定的幽灵信号——表现往往是舵机**疯狂乱抖、发热、完全不听指令**，或者传感器读出一堆乱码。记住口诀：**电源可以分开，地线必须牵手**。

</details>

**本课自检目标**：在离线实验室计算红光 LED（5 mA）和 `10kΩ / 15kΩ` 5V 分压结果，确认你理解为何 3.0V 分压比贴边 3.4V 更安全。

### 第 5 课 `【核心必学】` Arduino IDE、PlatformIO 与 MicroPython（Thonny）三环境安装与驱动排坑

开发板插上电脑的第一道拦路虎，永远是“端口选单是灰的”或者“上传失败 Timed out waiting for packet header”。这节课我们一次性把创客最主流的三套工具装稳，并把驱动排坑表做成你的常备武器。

#### 1. USB 转串口驱动识别与安装

首先插上板子（**必须是能传数据的 USB 线**），在 Windows 下按 `Win + X` 打开**设备管理器 → 端口 (COM 和 LPT)**；macOS 在终端执行 `ls /dev/cu.*`；Linux 执行 `ls /dev/ttyUSB* /dev/ttyACM*`。

| 板载芯片丝印 | 对应驱动名称 | Windows 典型端口名 | 常见异常与解决 |
| --- | --- | --- | --- |
| CH340 / CH341 / CH343 | 沁恒 CH34x 驱动 | `USB-SERIAL CH340 (COMx)` | 感叹号或找不到 → 下载沁恒官网驱动重装并拔插 |
| CP2102 / CP2104 | Silicon Labs CP210x | `Silicon Labs CP210x (COMx)` | 某些精简系统无内置驱动 → 装 Universal Windows Driver |
| 原生 USB（S2/S3/C3/C6） | 系统免驱 CDC / JTAG | `USB 串行设备 (COMx)` | 若反复掉线 → 换短粗数据线，或按住 BOOT 点按 RST 进下载模式 |
| 什么设备也没新增 | — | — | **90% 是纯充电线**！换一根手机原装/标明传数据的线重试 |

#### 2. 三大开发环境如何安装与分工

1. **Arduino IDE 2.x（最推荐零基础先装）**
   - 安装官方 Arduino IDE 2.x。
   - 打开 **文件 → 首选项 → 附加开发板管理器网址**，填入乐鑫官方 ESP32 索引地址（请前往乐鑫 `arduino-esp32` 官方仓库复制最新稳定版 JSON 地址，注意国内网络慢时也可关注官方镜像指引）。
   - 打开左侧 **开发板管理器**，搜索 `esp32`，选择 `esp32 by Espressif Systems` 安装（新手推荐选 `3.x` 稳定版，注意部分极老的第三方库可能只兼容 `2.0.x`，遇到 API 报错时留意库说明）。
   - 工具菜单里选中对应板型（如 `ESP32S3 Dev Module` 或 `ESP32 Dev Module`），端口选对 COM 号即可。

2. **Thonny + MicroPython（适合优先使用 Python 的读者）**
   - 安装轻量免费编辑器 **Thonny**（自带 Python 环境）。
   - 前往 `micropython.org` 下载对应芯片（ESP32 / ESP32-S3 / ESP32-C3 / ESP32-C6）的最新 `.bin` 固件。
   - 在 Thonny 中点击 **运行 → 配置解释器 → MicroPython (ESP32)** → 点击右下角 **安装或更新 MicroPython**，选择串口与刚才下载的固件，一键擦除并烧录。
   - 烧录完成后，底部 `Shell` 窗口出现 `>>>` 提示符，输入 `print(1+1)` 回车看到 `2`，就说明你的 ESP32 已经能跑 Python 了。

3. **VS Code + PlatformIO（最推荐做中大型项目与工程化）**
   - 安装 VS Code → 扩展商店安装 `PlatformIO IDE`（首次安装会后台拉取工具链，耐心等待 5–15 分钟，不要强关）。
   - 新建工程选择 Board 与 Framework（`Arduino` 或 `ESP-IDF`），所有依赖库和串口波特率都能写在项目根目录的 `platformio.ini` 里，天然适合 Git 版本管理。

```ini
; platformio.ini 示例：固定板型、波特率与第三方库，换电脑也能一键复现
[env:esp32-s3-devkitc-1]
platform = espressif32
board = esp32-s3-devkitc-1
framework = arduino
monitor_speed = 115200
lib_deps =
    adafruit/Adafruit BME280 Library@^2.2.4
    adafruit/Adafruit SSD1306@^2.5.11
```

#### 3. Arduino IDE 2.x 零基础分步实操（新增专项）

1. 从 [Arduino IDE 官方下载页](https://www.arduino.cc/en/software) 下载当前 2.x 安装包。Windows 运行安装器并允许安装 USB 驱动；macOS 拖入 Applications；Linux 按官方 AppImage/压缩包说明启动。打开后看 `Help → About`，确认不是来路不明的“汉化绿色版”。
2. 打开 `File → Preferences`，在 `Additional boards manager URLs` 填入乐鑫官方索引：`https://espressif.github.io/arduino-esp32/package_esp32_index.json`。该地址来自 [espressif/arduino-esp32 官方安装文档](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html)，只填一次即可。
3. 点击左侧 `Boards Manager`，搜索 `esp32`，安装 `esp32 by Espressif Systems` 的 3.x 稳定版。3.x 基于 ESP-IDF 5.x；旧教程里的 `ledcSetup()`、`ledcAttachPin()` 等 API 可能已被 `ledcAttach()` 替代，老库若只兼容 2.x，先看库的版本说明再决定降级。
4. 点击左侧 `Library Manager`，分别安装 `DHT sensor library`（Adafruit）、`ArduinoJson`、`PubSubClient`。弹出依赖安装提示时一并确认；不要从网盘下载同名 ZIP 覆盖官方库。
5. 插上开发板，`Tools → Board` 选择与丝印一致的板型（如 `ESP32S3 Dev Module`、`ESP32C3 Dev Module` 或 `ESP32 Dev Module`），再选 COM/ttyUSB 端口。S3/C3/C6 使用原生 USB 口却无日志时，把 `USB CDC On Boot` 设为 `Enabled`。
6. 先点左上角“验证/编译”（对勾），看到 `Sketch uses ... bytes` 后再点“上传”（右箭头）。上传日志应出现 `Connecting...`、`Writing at 0x...` 和 `Hard resetting via RTS pin`；若卡在 `Connecting`，按住 `BOOT`，短按一次 `RST/EN`，再松开。
7. 打开右上角放大镜进入串口监视器，波特率选 `115200`，行结束符选 `Newline`。再到 `Tools → Serial Plotter` 也能选 `115200`，串口按 `temp:25.4` 格式打印时可看到实时曲线；同一端口只能被一个监视窗口占用。

**6 大高频上传报错速查表：**

| 现象 | 根因 | 一步先做 | 验证 |
| --- | --- | --- | --- |
| `No serial data received` | 端口选错、波特率不对，或原生 USB 未开 CDC 日志 | 改到 115200，并检查 `USB CDC On Boot: Enabled` | 按一次 RST，串口出现启动日志 |
| `Timed out waiting for packet header` | 板子未进入下载模式，`BOOT/GPIO0` 被外设拉偏 | 先拔掉 GPIO0/2/5/12/15 外设，再按住 BOOT 点按 RST | 上传日志继续进入 `Writing` |
| COM 端口灰显或完全找不到 | 纯充电线、驱动未装、USB 口供电异常 | 换一根确定能传数据的短粗线并重新插拔 | 设备管理器/`ls /dev/cu.*` 出现新端口 |
| `Compilation error: header not found` | 库没装、装错同名库，或 `#include` 大小写不符 | 在 Library Manager 安装题目要求的官方库并核对大小写 | 重新编译不再报找不到头文件 |
| `Brownout detector was triggered` | Wi-Fi 发射或外设瞬间拉低供电，触发欠压保护 | 换短粗线并使用 5V/2A 电源，拔掉直连 3V3 的大负载 | 连续启动 3 次不再重启 |
| `A fatal error occurred: Failed to connect` | 串口被占用、自动复位电路不配合或模块未进入下载模式 | 关闭 Thonny/PlatformIO Monitor，再按住 BOOT 点按 RST | Arduino IDE 显示写入进度并复位运行 |

**三套环境高频报错急救卡：**

- **报错 `A fatal error occurred: Failed to connect to ESP32: Wrong boot mode detected`**：说明板子没进下载模式。在终端开始打印 `Connecting........` 时，**按住 `BOOT` 键 2 秒**（必要时同时点按一下 `RST/EN` 键）再松开。
- **报错 `SerialException: could not open port 'COMx': PermissionError`**：串口被别的软件占用了！常见元凶是同时开着 Arduino 串口监视器、Thonny 和 PlatformIO Monitor——关掉另一个即可。
- **原生 USB 的 S3/C3/C6 `Serial.println` 没有输出**：在 Arduino IDE 的 **工具 → USB CDC On Boot** 选项中改为 **`Enabled`**，重新烧录。

**本课自检目标**：至少跑通 **Arduino IDE** 与 **Thonny（MicroPython）** 中两套或全部环境；能成功让板子在电脑上弹出正确串口并打开监视器/REPL。

### 第 6 课 `【零基础必修】` 双栈第一课：点灯 Hello World 与串口心跳输出

硬件世界的 “Hello World” 不是在黑框里打印一行字，而是让板子上一颗真实的 LED 按你的节拍闪烁，同时通过串口向电脑汇报自己的“心跳”。这一课我们用**同一块板子**，分别用 Arduino C++ 和 MicroPython 实现完全相同的效果。

> **先确认你的板载 LED 引脚（常见差异）**：
> - 大多数 **ESP32 经典款** 板载蓝灯在 **`GPIO2`**（高电平亮）。
> - 不少 **ESP32-C3 SuperMini** 板载蓝灯在 **`GPIO8`**（低电平亮！输出 `0` 才亮）。
> - 许多 **ESP32-S3 DevKitC** 板载的是 **WS2812 RGB 彩灯**（通常在 `GPIO48` 或 `GPIO38`），而不是普通单色灯。
> 如果你不确定，最稳妥的方法是直接在面包板上用一个安全脚（如经典款 `GPIO18` / S3 的 `GPIO4` / C3 的 `GPIO10`）**串联 330Ω 电阻 + 一颗 5mm LED 长脚（正极）接电阻、短脚（负极）接 GND**。

#### 短按/长按实验接线（第 8 课直接复用）

| 支路 | 接法 | 原因 |
| --- | --- | --- |
| LED | `GPIO18 → 220Ω → LED 长脚`，LED 短脚接 `GND` | 限流保护 GPIO，220Ω 适合普通 5 mm LED |
| 按键 | `GPIO19` 与 `GND` 之间接轻触按键 | 采用 `INPUT_PULLUP`，未按为 HIGH，按下为 LOW |
| 上电自检 | 先拔 USB，用蜂鸣档确认 `3V3–GND` 不短路 | 避免面包板错排烧板 |

先烧录下面最小读键程序确认接线：未按时串口只显示 `RELEASED`，按住时显示 `PRESSED`。确认无误后，第 8 课会复用这组接线接入完整的非阻塞短按/长按状态机。

```cpp
void setup() {
  Serial.begin(115200);
  pinMode(18, OUTPUT);
  pinMode(19, INPUT_PULLUP);
}
void loop() { Serial.println(digitalRead(19) ? "RELEASED" : "PRESSED"); delay(100); }
```

#### 方案 A：Arduino C++（`setup` 与 `loop` 模型）

```cpp
// Arduino C++ 示例：双栈点灯 + 串口心跳
// 如使用外接 LED，请串联 220Ω~1kΩ 限流电阻到 GND
const int LED_PIN = 18;  // 经典款安全脚；S3 可改 4，C3 可改 10
unsigned long beat = 0;

void setup() {
  Serial.begin(115200);          // 打开串口，波特率 115200
  delay(500);                    // 给原生 USB 串口留一点枚举时间
  pinMode(LED_PIN, OUTPUT);      // 设置为输出模式
  Serial.println("ESP32 Arduino 启动成功！");
}

void loop() {
  beat++;
  digitalWrite(LED_PIN, HIGH);   // 点亮
  Serial.printf("[心跳 #%lu] LED = ON\n", beat);
  delay(500);

  digitalWrite(LED_PIN, LOW);    // 熄灭
  Serial.printf("[心跳 #%lu] LED = OFF\n", beat);
  delay(500);
}
```

#### 方案 B：MicroPython（`machine.Pin` 与即时 REPL 模型）

```python
# MicroPython 示例：保存为 main.py 可实现上电自动运行
from machine import Pin
import time

LED_PIN = 18  # 经典款安全脚；S3 可改 4，C3 可改 10
led = Pin(LED_PIN, Pin.OUT)
beat = 0

print("ESP32 MicroPython 启动成功！")

while True:
    beat += 1
    led.value(1)  # 或 led.on()
    print(f"[心跳 #{beat}] LED = ON")
    time.sleep_ms(500)

    led.value(0)  # 或 led.off()
    print(f"[心跳 #{beat}] LED = OFF")
    time.sleep_ms(500)
```

**预期输出**（打开串口监视器 `115200` 波特率，或查看 Thonny 底部 Shell）：

```text
ESP32 Arduino 启动成功！（MicroPython 则显示：ESP32 MicroPython 启动成功！）
[心跳 #1] LED = ON
[心跳 #1] LED = OFF
[心跳 #2] LED = ON
```

同时外接 LED（或板载灯）每隔 0.5 秒亮/灭切换一次（完整周期 1 秒）。

**双栈初体验关键差异对比：**

| 概念 | Arduino C++ | MicroPython |
| --- | --- | --- |
| 引脚初始化 | `pinMode(18, OUTPUT);` | `led = Pin(18, Pin.OUT)` |
| 输出高/低电平 | `digitalWrite(18, HIGH / LOW);` | `led.value(1 / 0)` |
| 毫秒延时 | `delay(500);` | `time.sleep_ms(500)` |
| 串口输出 | `Serial.printf("...", beat);` | `print(f"...")` |
| 程序入口机制 | 上电运行一次 `setup()`，随后无限循环 `loop()` | 上电依次执行 `boot.py` → `main.py` |
| 改完代码生效 | 需要重新编译 + 上传整份固件（10–40 秒） | 保存到板子或点运行即可生效（< 1 秒） |

> **小提示（MicroPython 上电自启陷阱）**：如果你在 Thonny 里把带 `while True:` 死循环且没有留退路的代码保存成了 `main.py`，下次连接可能会觉得卡住。只需在 Thonny 里点击红色 **停止/重启（Ctrl+C）** 即可打断循环回到 `>>>` 交互提示符。

**本课自检目标**：亲眼看到外接 LED（或板载灯）按 1 秒周期闪烁，并在串口监视器/Shell 里读到 `[心跳 #1]` 连续递增；试着把周期改成 200 ms 闪烁并感受两种工具栈的刷新速度差异。

## 阶段二：核心外设、传感器总线与双栈语法对照（第 7–13 课）

### 第 7 课 `【核心必学】` Strapping 启动脚与 ADC2/Wi-Fi 冲突

单测模块正常但组合接线后无法烧录，或开启 Wi-Fi 后 ADC 读数报错，通常源于两类引脚冲突：**Strapping 启动配置脚** 与 **ADC2/Wi-Fi 射频冲突**。

#### 1. 什么是 Strapping（启动自举）引脚？

芯片每次上电或复位的一瞬间，硬件电路会自动读取几个特定引脚的高低电平，用来决定：“我现在是正常跑用户程序，还是进串口下载模式？内部 Flash 供电选 3.3V 还是 1.8V？要不要打印启动日志？”这些脚就是 **Strapping 脚**。如果外部传感器在上电那一毫秒强行把它们拉高或拉低，板子就会直接“罢工”。

#### 2. 四大系列受限引脚清单

| 系列 | 绝对禁碰脚（内部 Flash/PSRAM/USB） | 高危 Strapping 脚 | ADC2（开 Wi-Fi 后冲突） | 仅输入/无内部上下拉脚 |
| --- | --- | --- | --- | --- |
| ESP32 经典款 | `GPIO6–11`（Flash） | `0, 2, 5, 12, 15`（**12 拉高变 1.8V 开不了机！**） | `0, 2, 4, 12–15, 25–27` | `GPIO34, 35, 36, 39` |
| ESP32-S3 | `GPIO26–32`（Flash）；`35–37`（R8 PSRAM）；`19–20`（原生 USB） | `0, 3, 45, 46`（**45 拉高切 1.8V！**） | `GPIO11–20` | 无（均为双向 IO） |
| ESP32-C3 | `GPIO12–17`（Flash）；`18–19`（原生 USB） | `2, 8, 9` | `GPIO5` | 无 |
| ESP32-C6 | `GPIO24–30`（Flash）；`12–13`（原生 USB） | `8, 9, 15` | **无 ADC2（全系 ADC1）** | 无 |

#### 3. 黄金口诀：新手接线“三优先、三避开”

- **三优先**：① 普通 LED/按键/继电器优先挑**推荐安全脚**（如经典款 `16, 17, 18, 19, 21, 22, 23, 32, 33`）；② 读模拟电压（光敏、电位器、电池分压）**死守 ADC1**；③ I2C 总线优先用芯片常用推荐对（经典款 `21/22`，S3 `8/9`，C3 `6/7`，C6 `4/5`）。
- **三避开**：① 避开 Flash/PSRAM/原生 USB 占用脚；② 避开会改写电压域的 `GPIO12`（经典）和 `GPIO45`（S3）；③ 不要在经典款 `GPIO34–39` 上试图点灯或开 `INPUT_PULLUP`（硬件压根没有输出驱动电路和上拉电阻）。

<details><summary>真实案例：接了 DHT22 模块后，ESP32-WROOM 每次重启都报 Flash 校验错误？</summary>

排查发现用户把 DHT22 的 `DATA` 脚接到了 **`GPIO12`**。

成品 DHT22 小板子上自带一颗 **10kΩ 上拉电阻**，上电即刻把 `GPIO12` 拉成高电平，ESP32 经典款误以为“我的 Flash 是 1.8V 芯片”，结果用 1.8V 去读一颗 3.3V 的 Flash，直接读出一堆乱码导致启动失败。

把数据线挪到 **`GPIO4` 或 `GPIO18`** 后，故障立刻消失。

</details>

**本课自检目标**：打开第 1 课的离线实验室，为你手中的开发板挑出至少 1 组“绝对安全的 I2C 引脚 + 1 个开 Wi-Fi 也能稳定用的 ADC1 引脚 + 2 个普通输出脚”，记在笔记本里作为你的默认模板。

### 第 8 课 `【核心必学】` 数字 IO 与按键消抖：上拉、下拉与边沿中断

让 LED 闪起来只是第一步，真正的交互设备要能“听懂人的按键”。新手接轻触按键最常踩两个坑：① **引脚浮空**，手一靠近杜邦线数值就自己 0/1 乱跳（像闹鬼一样）；② **机械抖动**，你明明只按了一下，程序却以为你连按了 6 下。

#### 1. 为什么推荐“低电平有效 + 内部上拉（`INPUT_PULLUP`）”？

最省零件也最稳妥的按键接法是：**轻触按键一脚接安全 GPIO，另一脚直接接 `GND`**，然后在软件里开启芯片内部上拉电阻。

- 没按时：内部电阻轻轻把引脚拉在 3.3V，读到 **`1`（HIGH）**。
- 按下时：按键把引脚短路到地线，读到 **`0`（LOW）**。
优点是完全省掉外部电阻，且绝不会引入 5V 误接风险（注意经典款 `GPIO34–39` 无内部上拉，不能这样用）。

#### 2. 什么是机械抖动与两种消抖思路？

物理弹簧片在闭合/断开的 **5–20 毫秒** 内会像乒乓球一样弹跳数次，产生一串高频毛刺。

- **轮询 + 延时确认（入门简单）**：检测到状态变化后等待 20–30 ms 再读一次，依然是按下状态才算有效。
- **中断 + 时间戳防抖（进阶响应快）**：按键触发硬件外部中断（IRQ），在中断里只置标志位或记录时间戳，**绝不在中断里写 `delay()`、`Serial.println()` 或耗时联网逻辑**。

#### 3. 双栈实战：按键切换 LED 开关（含软件防抖）

**Arduino C++ 版：**

```cpp
const int BTN_PIN = 19;  // 安全脚，按键另一脚接 GND
const int LED_PIN = 18;
bool ledState = false;
bool lastStable = HIGH;
bool lastReading = HIGH;
unsigned long lastDebounceMs = 0;
const unsigned long DEBOUNCE_MS = 30;

void setup() {
  Serial.begin(115200);
  pinMode(BTN_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  bool reading = digitalRead(BTN_PIN);
  if (reading != lastReading) {
    lastDebounceMs = millis();  // 只要有抖动就重置计时
  }
  if ((millis() - lastDebounceMs) > DEBOUNCE_MS) {
    if (reading != lastStable) {
      lastStable = reading;
      if (lastStable == LOW) {  // 确认是稳定的“按下”边沿
        ledState = !ledState;
        digitalWrite(LED_PIN, ledState ? HIGH : LOW);
        Serial.printf("按键触发 -> LED: %s\n", ledState ? "ON" : "OFF");
      }
    }
  }
  lastReading = reading;
}
```

**MicroPython 版：**

```python
from machine import Pin
import time

BTN_PIN = 19
LED_PIN = 18
led = Pin(LED_PIN, Pin.OUT)
btn = Pin(BTN_PIN, Pin.IN, Pin.PULL_UP)

led_state = False
last_press_ms = 0
pressed_flag = False

def on_button_irq(pin):
    global pressed_flag, last_press_ms
    now = time.ticks_ms()
    # 使用 ticks_diff 避免毫秒计数器回绕出错
    if time.ticks_diff(now, last_press_ms) > 180:
        last_press_ms = now
        pressed_flag = True

btn.irq(trigger=Pin.IRQ_FALLING, handler=on_button_irq)

while True:
    if pressed_flag:
        pressed_flag = False
        led_state = not led_state
        led.value(1 if led_state else 0)
        print("按键触发 -> LED:", "ON" if led_state else "OFF")
    time.sleep_ms(10)
```

#### 4. 非阻塞短按 / 长按 1.5 秒状态机（完整 Arduino 版）

接线沿用第 6 课：`GPIO18 → 220Ω → LED 长脚`，短脚接 GND；按键一脚接 `GPIO19`、另一脚接 GND，软件开 `INPUT_PULLUP`。目标：短按松手时翻转 LED；按住满 1.5 秒只触发一次“配网/复位日志”，松手后不再误触发短按。

```cpp
const uint8_t BTN_PIN = 19;
const uint8_t LED_PIN = 18;
const uint32_t DEBOUNCE_MS = 30;
const uint32_t LONG_PRESS_MS = 1500;

bool ledOn = false;
bool stableReading = HIGH;
bool lastRaw = HIGH;
bool longFired = false;
uint32_t lastRawChangeMs = 0;
uint32_t pressedAtMs = 0;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BTN_PIN, INPUT_PULLUP);
  digitalWrite(LED_PIN, LOW);
  Serial.println("button_state_machine_ready");
}

void loop() {
  const bool raw = digitalRead(BTN_PIN);
  const uint32_t now = millis();

  if (raw != lastRaw) {
    lastRaw = raw;
    lastRawChangeMs = now;
  }
  if ((uint32_t)(now - lastRawChangeMs) >= DEBOUNCE_MS && raw != stableReading) {
    stableReading = raw;
    if (stableReading == LOW) {
      pressedAtMs = now;
      longFired = false;
      Serial.println("BTN_DOWN");
    } else if (!longFired) {
      ledOn = !ledOn;
      digitalWrite(LED_PIN, ledOn ? HIGH : LOW);
      Serial.printf("SHORT -> LED=%s\n", ledOn ? "ON" : "OFF");
    }
  }
  if (stableReading == LOW && !longFired &&
      (uint32_t)(now - pressedAtMs) >= LONG_PRESS_MS) {
    longFired = true;
    Serial.println("LONG_1500 -> 进入配网/复位日志（当前仅打印）");
  }
}
```

**预期串口输出：**

```text
button_state_machine_ready
BTN_DOWN
SHORT -> LED=ON
BTN_DOWN
LONG_1500 -> 进入配网/复位日志（当前仅打印）
```

短按只在“稳定松开且未触发长按”时翻转一次；长按在按住满 1.5 秒时立即触发一次，之后由 `longFired` 锁定到松手。全程没有 `delay()`，Wi-Fi、显示和 MQTT 任务仍能运行。

| 细节要点 | Arduino C++ 写法 | MicroPython 写法 | 为什么重要 |
| --- | --- | --- | --- |
| 内部上拉 | `INPUT_PULLUP` | `Pin.IN, Pin.PULL_UP` | 防止引脚悬空乱跳 |
| 安全时间差计算 | `millis() - lastMs`（无符号减法） | `time.ticks_diff(now, last)` | 防止运行几十天后计时溢出归零 |
| 中断里忌讳做什么 | 禁 `delay()`、禁复杂打印 | 禁分配大内存、禁联网 | 否则触发看门狗或直接 Panic 重启 |

**本课自检目标**：接好按键后快速连按 5 次，确认串口里不多不少刚好输出 5 次状态切换，没有一次误连击。

### 第 9 课 `【核心必学】` PWM 呼吸灯与舵机控制：占空比、频率与独立供电

GPIO 数字输出只有 `0V`（关）和 `3.3V`（开），怎么让 LED 像苹果笔记本指示灯一样温柔地“呼吸”，又怎么让舵机精准转到 45°、90°、135°？答案就是 **PWM（脉冲宽度调制）**——以极高频率不停开关，靠“高电平占一个周期的比例（占空比）”来模拟连续亮度或传递角度指令。

| 应用场景 | 典型 PWM 频率 | 占空比含义 | 特别注意 |
| --- | --- | --- | --- |
| LED 呼吸调光 | 1000–5000 Hz | 0%（全灭）~ 100%（全亮） | 人眼视觉暂留，频率 < 100 Hz 会感觉频闪 |
| SG90 / MG90S 舵机 | **50 Hz**（周期 20 ms） | 脉宽 0.5 ms ≈ 0°、1.5 ms ≈ 90°、2.5 ms ≈ 180° | 舵机电源接**独立 5V**，与 ESP32 共地。 |
| 无源蜂鸣器发声 | 200–4000 Hz（改频率即改音高） | 通常 50% | 有源蜂鸣器通电就响，不能靠 PWM 改音调 |
| 直流电机调速 | 1000–20000 Hz | 控制转速 | 必须经过驱动芯片（如 L298N/TB6612/MOS 管），**严禁 GPIO 直驱电机** |

#### 双栈实战：PWM 呼吸灯与 50 Hz 舵机平滑扫角

> **版本提醒**：`arduino-esp32` 从 **3.0 版本**起重构了 LEDC API，老教程里的 `ledcSetup()` + `ledcAttachPin()` 在 3.x 下会编译报错，已统一合并为 **`ledcAttach(pin, freq, resolution)`** 与 **`ledcWrite(pin, duty)`**。

**Arduino C++ 版（兼容 arduino-esp32 3.x）：**

```cpp
// LED 呼吸灯（5 kHz, 8 位分辨率 0~255）
const int LED_PIN = 18;
// 舵机信号脚（50 Hz, 14 位分辨率 0~16383，脉宽控制更细腻）
const int SERVO_PIN = 23;

void setServoAngle(int angle) {
  angle = constrain(angle, 0, 180);
  // 50 Hz 周期 = 20000 us；0.5ms -> 0°, 2.5ms -> 180°
  uint32_t pulseUs = 500 + (uint32_t)angle * 2000 / 180;
  uint32_t duty = (pulseUs * 16383UL) / 20000UL;
  ledcWrite(SERVO_PIN, duty);
}

void setup() {
  ledcAttach(LED_PIN, 5000, 8);
  ledcAttach(SERVO_PIN, 50, 14);
}

void loop() {
  for (int d = 0; d <= 255; d += 5) {
    ledcWrite(LED_PIN, d);
    delay(15);
  }
  for (int d = 255; d >= 0; d -= 5) {
    ledcWrite(LED_PIN, d);
    delay(15);
  }
  setServoAngle(0);   delay(500);
  setServoAngle(90);  delay(500);
  setServoAngle(180); delay(500);
}
```

**MicroPython 版：**

```python
from machine import Pin, PWM
import time

led_pwm = PWM(Pin(18), freq=5000, duty_u16=0)
servo_pwm = PWM(Pin(23), freq=50, duty_u16=0)

def set_servo_angle(angle):
    angle = max(0, min(180, angle))
    pulse_us = 500 + int(angle * 2000 / 180)
    # duty_u16 满量程 65535 对应 20000 us
    duty = int(pulse_us * 65535 / 20000)
    servo_pwm.duty_u16(duty)

while True:
    for d in range(0, 65536, 2048):
        led_pwm.duty_u16(d)
        time.sleep_ms(15)
    for d in range(65535, -1, -2048):
        led_pwm.duty_u16(d)
        time.sleep_ms(15)
    for ang in (0, 90, 180):
        set_servo_angle(ang)
        time.sleep_ms(500)
```

<details><summary>舵机一转 ESP32 就“咔哒”一声重启，是什么原因？</summary>

这是典型的 **瞬时欠压（Brownout）**：SG90 舵机启动或堵转那一毫秒可以即刻抽走 500–800 mA 电流，如果你把它插在 ESP32 的 `5V` 或 `3V3` 脚上，电脑 USB 细线压降立刻让板子供电跌破阈值重启。

解决办法：给舵机单独接 **5V/2A 电源适配器**，**只把黄色/橙色信号线连到 ESP32 GPIO，并把两边 GND 连在一起**。

</details>

**本课自检目标**：让 LED 完成顺滑呼吸效果，并确认若外接舵机已使用独立 5V 电源与共地连接；注意 0° 和 180° 若听到舵机“滋滋”顶死发烫，可将脉宽微调收缩至 `600–2400 us`。

### 第 10 课 `【核心必学】` ADC 读取光敏电阻与电位器：非线性校准与滤波

温度、光照强度、旋转电位器位置、锂电池电量，这些都是连续变化的**模拟量**，需要用芯片的 **ADC（模数转换器）** 把 0–3.3V 的电压翻译成数字（ESP32 默认 12 位分辨率，`0–4095`）。

#### 1. ESP32 ADC 的两个著名“脾气”

1. **开启 Wi-Fi 后必须用 ADC1**：前面强调过，经典款/S3/C3 的 ADC2 与 Wi-Fi 射频硬件共用，开着 Wi-Fi 读 ADC2 会失败或报错；**C6 全系都是 ADC1** 无此烦恼。养成死习惯：模拟传感器永远优先插 ADC1（经典款 `32–39`、S3 `1–10`、C3 `0–4`、C6 `0–6`）。
2. **默认量程只到约 1.1V，且两头非线性**：必须配置 **11 dB / 12 dB 衰减**（Arduino `analogSetAttenuation(ADC_11db)`，MicroPython `ADC.ATTN_11DB`），量程才能覆盖到约 3.1V–3.3V。并且芯片内部 ADC 在接近 0V 和 3.3V 边缘容易有曲线弯曲和噪声抖动，**读出原始值直接乘 `3.3 / 4095` 会有几十到一百多毫伏误差**；更准的做法是调用原厂校准后的毫伏函数（Arduino `analogReadMilliVolts()` / MicroPython `adc.read_uv()`）再配合**多次采样平均或中值滤波**。

#### 2. 电位器与光敏电阻标准接线

- **10kΩ 电位器**：两侧脚分别接 `3V3` 与 `GND`，中间滑动脚接 ADC1（如经典款 `GPIO32` / S3 `GPIO4` / C3 `GPIO0`）。
- **光敏电阻（LDR）模块**：如为裸光敏电阻，需与一颗 `10kΩ` 固定电阻串联分压：`3V3 — LDR — (接 ADC1 节点) — 10kΩ — GND`。光线越强，光敏阻值越小，节点电压越高。

#### 3. 双栈实战：16 次均值滤波读取电压（毫伏校准）

**Arduino C++ 版：**

```cpp
const int ADC_PIN = 32;  // 经典款 ADC1；S3 改 4，C3 改 0

int readAvgMilliVolts(int pin, int samples = 16) {
  long sum = 0;
  for (int i = 0; i < samples; i++) {
    sum += analogReadMilliVolts(pin);  // 使用芯片出厂校准值
    delay(2);
  }
  return sum / samples;
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  analogSetPinAttenuation(ADC_PIN, ADC_11db);
}

void loop() {
  int raw = analogRead(ADC_PIN);
  int mv = readAvgMilliVolts(ADC_PIN, 16);
  Serial.printf("RAW=%4d | 校准电压≈ %4d mV\n", raw, mv);
  delay(300);
}
```

**MicroPython 版：**

```python
from machine import Pin, ADC
import time

adc = ADC(Pin(32))          # 经典款 ADC1；S3 改 4，C3 改 0
adc.atten(ADC.ATTN_11DB)    # 量程扩展到约 0~3.1V/3.3V

def read_avg_mv(samples=16):
    total_uv = 0
    for _ in range(samples):
        total_uv += adc.read_uv()  # 内部校准微伏读数
        time.sleep_ms(2)
    return (total_uv // samples) / 1000.0

while True:
    raw = adc.read_u16() >> 4      # 转成 0~4095 方便与 Arduino 对照
    mv = read_avg_mv(16)
    print(f"RAW={raw:4d} | 校准电压≈ {mv:6.1f} mV")
    time.sleep_ms(300)
```

> **电池测压进阶提示**：充满电的锂电池电压为 **4.2V**，高于 ESP32 的 3.3V 上限！想测锂电池电量，必须先用两颗等值电阻（如 **`100kΩ + 100kΩ`** 或 `200kΩ + 200kΩ`）**分压一半**（2.1V 进入 ADC1），软件再把读到的毫伏值乘以 `2` 还原。使用大阻值分压能把静态漏电控制在约 20 µA 以内，保护电池续航。

**本课自检目标**：拧动电位器或遮挡光敏电阻，用万用表直流电压档测同一节点，与串口打印的校准毫伏值对比，误差应明显小于未校准的粗算公式。

### 第 11 课 `【核心必学】` I2C 总线实战：BME280、DHT22 与 OLED 屏接线显示

做物联网设备，如果每接一个传感器都要占用三五根引脚，板子很快就不够插。

**I2C 总线**只用 **`SDA`（数据线）** 和 **`SCL`（时钟线）** 两根线，就能同时挂载最多几十个不同“门牌号（7 位地址）”的外设——比如把 **BME280 温湿度气压计（地址 `0x76` 或 `0x77`）** 和 **0.96 寸 OLED 屏（地址 `0x3C`）** 并联在完全相同的两根线上。

> 🖼️ **配图占位（P-636）**：`assets/illustrations/esp32-arduino-micropython-zero-to-master-course/02-esp32-breadboard-sensor-wiring.webp`（16:9）—— 面包板连接 ESP32、限流电阻 LED、温湿度传感器与 OLED 屏标准 3.3V 接线示意图。

**三款常见创客环境传感器对比表：**

| 型号 | 通信接口 | 测量能力 | 典型精度/特点 | 选购与接线注意 |
| --- | --- | --- | --- | --- |
| DHT22 (AM2302) | 单总线（1 根数据线） | 温度、湿度 | 便宜易买，每 2 秒最多读 1 次 | 裸传感器需接 4.7k–10kΩ 上拉电阻；时序较脆，Wi-Fi 忙时偶发读失败 |
| SHT30 / SHT40 | I2C（地址 `0x44`/`0x45`） | 温度、湿度 | 精度高、体积小、工业常用 | 必须 3.3V 版本，响应快且稳定性完胜 DHT11/22 |
| BME280 | I2C（`0x76`/`0x77`）或 SPI | 温度、湿度、**气压** | 桌面天气台黄金搭档 | 淘宝常有“**BMP280**”冒充，BMP **没有湿度**！看清丝印与芯片形状（BME 为方形） |

#### 第一步：永远先跑“I2C 地址扫描仪”（常用排查工具）

接好 OLED 与 BME280 的 `VCC→3V3`、`GND→GND`、`SDA→GPIO21`、`SCL→GPIO22`（S3 常用 `8/9`）后，**先别急着写业务代码**，花 10 秒扫一遍总线地址——扫得到才能证明线没接反、没虚焊、没坏模块。

**MicroPython I2C 扫描一行流：**

```python
from machine import Pin, SoftI2C

i2c = SoftI2C(scl=Pin(22), sda=Pin(21), freq=400000)  # S3 改 scl=9, sda=8
devices = i2c.scan()
print("发现 I2C 设备:", [hex(d) for d in devices])
# 预期输出类似: ['0x3c', '0x76']
```

**Arduino C++ I2C 扫描精简版：**

```cpp
#include <Wire.h>
void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);  // SDA, SCL（S3 改 8, 9）
  Serial.println("开始扫描 I2C...");
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.printf("发现设备: 0x%02X\n", addr);
      found++;
    }
  }
  if (found == 0) Serial.println("未发现设备！检查 VCC/GND/SDA/SCL 是否接反或虚接");
}
void loop() {}
```

#### 第二步：把温湿度实时刷上 0.96 寸 OLED 屏

**Arduino C++（需安装 `Adafruit BME280 Library`、`Adafruit SSD1306`、`Adafruit GFX`）：**

```cpp
#include <Wire.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_BME280.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

Adafruit_SSD1306 oled(128, 64, &Wire, -1);
Adafruit_BME280 bme;

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  if (!oled.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("OLED 初始化失败");
    while (true) delay(100);
  }
  if (!bme.begin(0x76)) {  // 若扫描出来是 0x77 请改此处
    Serial.println("BME280 未找到，检查地址 0x76/0x77");
  }
}

void loop() {
  float t = bme.readTemperature();
  float h = bme.readHumidity();
  float p = bme.readPressure() / 100.0f;

  oled.clearDisplay();
  oled.setTextColor(SSD1306_WHITE);
  oled.setTextSize(1);
  oled.setCursor(0, 0);
  oled.println("ESP32 Weather Node");
  oled.setTextSize(2);
  oled.setCursor(0, 18);
  oled.printf("%.1f C", t);
  oled.setCursor(0, 42);
  oled.printf("%.0f%%  %.0f", h, p);
  oled.display();
  delay(2000);
}
```

**MicroPython（需上传 `ssd1306.py` 驱动文件到板子根目录）：**

```python
from machine import Pin, SoftI2C
import ssd1306, dht, time

i2c = SoftI2C(scl=Pin(22), sda=Pin(21), freq=400000)
oled = ssd1306.SSD1306_I2C(128, 64, i2c, addr=0x3C)
sensor = dht.DHT22(Pin(18))  # MicroPython 内置 DHT 模块，开箱即用

while True:
    try:
        sensor.measure()
        t, h = sensor.temperature(), sensor.humidity()
        oled.fill(0)
        oled.text("ESP32 MicroPython", 0, 0)
        oled.text(f"Temp: {t:.1f} C", 0, 22)
        oled.text(f"Humi: {h:.1f} %", 0, 40)
        oled.show()
    except OSError as e:
        print("DHT22 读取跳过:", e)
    time.sleep(2)
```

<details><summary>注意事项：为什么不同批次 OLED 屏幕正负极排列相反？</summary>

市面上 0.96 寸 SSD1306 模块存在 **`GND-VCC-SCL-SDA`** 和 **`VCC-GND-SCL-SDA`** 两种常见排针顺序！**避免盲抄别人的接线图或彩色线序**，插电前必须用眼睛盯住屏幕 PCB 背面丝印一个一个核对。

另外，接 I2C 线长尽量短于 15 cm，导线过长会产生信号反射导致偶尔花屏或 `OSError: [Errno 19] ENODEV`。

</details>

**本课自检目标**：成功运行 I2C 扫描仪并看到 `0x3c` 与传感器地址，再在 OLED 屏幕上看到真实环境温湿度每隔 2 秒刷新。

### 第 12 课 `【核心必学】` SPI 与 UART 串口调试：高速屏幕、模组通信与逻辑排查

除了双线的 I2C，嵌入式世界还有另外两大“黄金总线”：**SPI**（跑得飞快，适合彩屏、SD 卡、射频芯片）和 **UART**（简单皮实，适合 GPS、毫米波雷达、指纹模块、电脑调试）。

**三大常见板级总线一表分清：**

| 对比项 | I2C | SPI | UART |
| --- | --- | --- | --- |
| 信号线数量 | 2 线（SDA、SCL） | 4+ 线（MOSI、MISO、SCK、CS，屏常加 DC/RST） | 2 线（TX、RX，**必须交叉对接！**） |
| 典型速度 | 100 kHz / 400 kHz | 10 MHz – 80 MHz（推彩屏极爽） | 9600 – 921600 bps |
| 一拖多方式 | 靠 7 位地址区分 | 靠各自独立的 `CS` 片选线区分 | 通常点对点 1 对 1 |
| 接线最常见错误 | 地址填错、SDA/SCL 反接、缺上拉 | `MOSI/MISO` 弄反、`CS` 冲突、导线过长花屏 | **TX 接 TX、RX 接 RX**（忘了交叉）、波特率不匹配 |

#### UART2 实战：同时用 USB 看日志 + 用第二组串口接外设

ESP32 经典款、S3、C6 通常内置 **2–3 组硬件串口**。`UART0` 默认留给电脑 USB 烧录与日志监视器；外接 GPS（如 NEO-6M）或雷达模块时，**永远优先用 `UART1` 或 `UART2`**，并牢记口诀：**“我的 TX 接你的 RX，我的 RX 接你的 TX，两端共地，且确认对方不是 5V TX！”**

**Arduino C++（UART2 环回或外设透传测试）：**

```cpp
// 将 TX(17) 与 RX(16) 用一根杜邦线短接即可做“自发自收环回测试”
void setup() {
  Serial.begin(115200);
  Serial2.begin(9600, SERIAL_8N1, 16, 17);  // RX=16, TX=17
  Serial.println("UART2 自检准备就绪");
}

void loop() {
  Serial2.println("PING_FROM_ESP32");
  delay(50);
  while (Serial2.available()) {
    Serial.write(Serial2.read());
  }
  delay(1000);
}
```

**MicroPython（UART2 环回测试）：**

```python
from machine import UART
import time

uart2 = UART(2, baudrate=9600, tx=17, rx=16)  # S3 等可按安全脚调整

while True:
    uart2.write(b"PING_FROM_ESP32\r\n")
    time.sleep_ms(50)
    if uart2.any():
        data = uart2.read()
        print("收到环回:", data)
    time.sleep(1)
```

> **调试方法**：学会“环回测试（TX 直接连 RX）”能帮你 3 秒分清到底是“**我代码写错了**”还是“**外设模块坏了/波特率不对**”。发出去能原样收回来，说明你的串口配置 100% 健康，接下来只需专心排查外设。

**本课自检目标**：用一根杜邦线把 UART2 的 TX 和 RX 短接，跑通环回测试并在电脑串口里收到 `PING_FROM_ESP32`。

### 第 13 课 `【核心必学】` Arduino C++ vs MicroPython 核心语法一一对照手册

学到阶段二结尾，你已经用两套语言写过点灯、按键、PWM、ADC、I2C 和 UART。这一课我们停下来花 10 分钟做一次“知识打包”，把两种技术栈最常用的概念一张表彻底打通。以后无论你在网上看到哪种语言的开源项目，都能 5 分钟翻译成另一边！

| 功能场景 | Arduino C++ | MicroPython | 差异说明 |
| --- | --- | --- | --- |
| 变量与类型 | 强类型：`int x = 10; float t = 23.5;` | 动态类型：`x = 10; t = 23.5` | C++ 编译前查错；Python 运行到那行才报错 |
| 字符串拼接 | `String s = "T=" + String(t, 1);` | `s = f"T={t:.1f}"` | C++ 频繁拼 `String` 易产生堆碎片，成品多用 `snprintf` |
| 定时器/当前时间 | `millis()` / `micros()` | `time.ticks_ms()` / `time.ticks_us()` | MicroPython 必须用 `ticks_diff()` 算差值 |
| JSON 解析 | `ArduinoJson` 库（静态/动态文档） | 内置 `json.loads()` / `json.dumps()` | Python 写 JSON 爽 10 倍，但大文本吃内存需留意 `gc.collect()` |
| 字典/配置映射 | `struct` 或 `std::map` | 原生 `dict`（如 `{"temp": 25.1}`） | 结构体更省内存，字典开发速度极快 |
| 异常/容错 | 返回布尔/错误码或看门狗兜底 | `try: ... except Exception as e:` | 嵌入式里**严禁空 `except: pass` 吞掉所有报错** |
| 内存查看 | `ESP.getFreeHeap()` | `import gc; gc.mem_free()` | 长期运行项目定期打印剩余内存，一眼抓内存泄漏 |
| 固件分发/防抄板 | 编译为 `.bin` 二进制（较难反编译） | 默认明文 `.py` 文件（除非编译冻结进固件） | 商业闭源产品几乎都选 C/C++（ESP-IDF） |

**一张决策表帮你在真实项目里选栈：**

| 你的当前目标 | 推荐主栈 | 理由 |
| --- | --- | --- |
| 课堂教学、10 分钟验证一个传感器好坏 | MicroPython | REPL 交互秒出结果，无需等待编译 |
| 接一堆冷门淘宝模块、要跑 LVGL 彩屏 | Arduino C++（推荐 PlatformIO） | 现成库生态压倒性丰富，执行效率高 |
| 给家里做长期稳定的 MQTT 传感器 | Arduino C++ 或 ESP-IDF | 内存可控、断网重连与低功耗更稳 |
| 写自动化测试脚本、给创客比赛快速出 Demo | MicroPython | 迭代速度快，代码简短清晰 |

#### 零基础嵌入式 C/C++ 8 个必会最小语法单元

**1. 固定宽度整数与 `millis()` 溢出**

```cpp
uint32_t lastSampleMs = 0;
void maybeSample() {
  uint32_t now = millis();
  if ((uint32_t)(now - lastSampleMs) >= 2000u) {
    lastSampleMs = now;
    Serial.println("sample");
  }
}
```

`uint8_t` 是 0–255，`uint16_t` 是 0–65535，`uint32_t`/`int32_t` 是 32 位。`millis()` 约 49.7 天回绕一次，无符号“当前减上次”在回绕处仍能算出正确间隔；不要写 `now >= last + 2000`。

**2. 位运算操作标志与掩码**

```cpp
enum : uint8_t {
  FLAG_LED = 1u << 0,
  FLAG_WIFI = 1u << 1,
  FLAG_ALARM = 1u << 2
};
uint8_t flags = 0;
flags |= FLAG_LED;
flags &= (uint8_t)~FLAG_LED;
bool alarm = (flags & FLAG_ALARM) != 0;
```

`1 << n` 只打开第 n 位，`&` 检查某位，`|` 置位，`^` 翻转；清位用 `flags &= ~mask`。不要把位掩码当布尔变量，也不要漏写 `!= 0`。

**3. 固定数组与 `snprintf()`**

```cpp
char payload[64];
int n = snprintf(payload, sizeof(payload), "{\"temp\":%.1f}", 25.4f);
if (n > 0 && n < (int)sizeof(payload)) {
  Serial.println(payload);
} else {
  Serial.println("buffer too small");
}
```

`snprintf()` 会限制写入长度，并用返回值检查是否被截断；`String` 频繁拼接可能造成堆碎片，长期运行的固件优先使用固定 `char[]`。

**4. `const`、指针与引用**

```cpp
void readSensor(float* temp, float* hum) {
  if (temp == nullptr || hum == nullptr) return;
  *temp = 25.4f;
  *hum = 56.0f;
}
float t = 0;
float h = 0;
readSensor(&t, &h);
```

传入地址后用 `*temp` 写回；只读形参写成 `const float*`。C++ 引用写法是 `float& temp`，调用更短，但嵌入式库常要求显式指针。任何指针先判空再解引用。

**5. `struct` 打包一帧采样**

```cpp
struct SensorData {
  uint32_t atMs;
  float tempC;
  float humidity;
};
SensorData takeSample() {
  return {millis(), 25.4f, 56.0f};
}
```

一帧数据作为整体传递，字段名和单位固定；构造后立即打印 `atMs/tempC/humidity` 验证字段没有串位。

**6. `setup()` 与 `loop()` 生命周期**

```cpp
bool ready = false;
void setup() {
  Serial.begin(115200);
  ready = true;
}
void loop() {
  if (!ready) return;
  // 这里放非阻塞采样；不要写 while(1) 或长 delay()
}
```

`setup()` 只做一次初始化和自检，`loop()` 反复运行。初始化失败时保留错误日志并让 `loop()` 安全退出当前轮，别用死循环占住看门狗。

**7. 轻量头文件与 `class`**

`config.h`：

```cpp
#pragma once
constexpr uint8_t LED_PIN = 18;
```

`sensor_reader.h`：

```cpp
#pragma once
bool readDht(float* temp, float* hum);
```

`main.ino`：

```cpp
#include "config.h"
#include "sensor_reader.h"
class LedLamp { uint8_t pin; public:
  explicit LedLamp(uint8_t p):pin(p){pinMode(pin,OUTPUT);}
  void on(){digitalWrite(pin,HIGH);} void off(){digitalWrite(pin,LOW);} };
LedLamp lamp(LED_PIN);
```

三块合计 10 行：头文件只放常量与函数声明，函数体和轻量类放主文件或 `.cpp`；一个类只负责一件事，不要把 Wi-Fi、传感器和业务逻辑塞进一个类。

**8. `constexpr` 与 `volatile`**

```cpp
constexpr uint32_t SAMPLE_MS = 2000;
volatile bool buttonIrq = false;
void IRAM_ATTR onButton() {
  buttonIrq = true;
}
void loop() {
  if (buttonIrq) {
    buttonIrq = false;
    Serial.println("button");
  }
}
```

`constexpr` 在编译期确定常量；中断和主循环共享的标志要加 `volatile`，但它不保证多字节原子性，计数器应使用 `portMUX_TYPE` 或 `std::atomic` 保护。

**系统课延伸（只读互链）**：指针、数组、结构体和内存模型继续看 [C 语言零基础到求职](../c-zero-to-job/index.html)；类、引用、模板、RAII 与标准库继续看 [C++ 零基础到求职](../cpp-zero-to-job/cpp_full_course.html)。回到本课只需记住：能让类型、位宽与对象生命周期可见，再去谈协议与框架。

**本课自检目标**：试着把第 11 课的任意一小段 Arduino 代码口头“翻译”成 MicroPython，并能说出至少 3 个什么时候该切回 C++ 的硬理由。

## 阶段三：非阻塞架构、无线联网与智能家居闭环（第 14–20 课）

### 第 14 课 `【核心必学】` 告别 `delay()`：`millis()` 状态机与 `uasyncio` 异步协作

当你从“点灯”走向“一边每 500 ms 闪心跳灯、一边每 2 秒读传感器、一边实时响应按键和 Wi-Fi 指令”时，**`delay()` 就是头号杀手**。只要程序停在 `delay(2000)` 上傻等，这两秒内你按按键、发 MQTT 指令、刷新网页全部像死机一样没反应。

这一课我们学会创客迈向“专业嵌入式工程师”的分水岭思维：**非阻塞并发**。

#### 方案 A：Arduino C++ 的 `millis()` 多任务节拍器

核心思路只有一句话：**记住上次干活的时间，每轮 `loop()` 飞快看一眼表，到点才干活，没到点立刻让出 CPU 去看别的事。**

```cpp
const int LED_PIN = 18;
unsigned long lastBlinkMs = 0;
unsigned long lastSensorMs = 0;
bool ledOn = false;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  unsigned long now = millis();

  // 任务 1：每 500 ms 翻转一次指示灯（无符号减法防回绕溢出）
  if (now - lastBlinkMs >= 500) {
    lastBlinkMs = now;
    ledOn = !ledOn;
    digitalWrite(LED_PIN, ledOn ? HIGH : LOW);
  }

  // 任务 2：每 2000 ms 采集一次传感器
  if (now - lastSensorMs >= 2000) {
    lastSensorMs = now;
    Serial.printf("[%lu ms] 读取温湿度与上传...\n", now);
  }

  // 任务 3：按键/网络监听在这里随时保持毫秒级响应！
}
```

#### 方案 B：MicroPython 的 `uasyncio`（或新版 `asyncio`）异步协作

MicroPython 里写多个并发任务甚至更优雅：用 `async def` 定义协程，用 `await asyncio.sleep_ms()` 主动把执行权交给其他任务。

```python
import asyncio
from machine import Pin

led = Pin(18, Pin.OUT)

async def task_blink():
    while True:
        led.value(not led.value())
        await asyncio.sleep_ms(500)  # 主动让出 CPU，绝不阻塞

async def task_sensor():
    while True:
        print("读取温湿度并刷新屏幕...")
        await asyncio.sleep_ms(2000)

async def main():
    # 同时并行启动两个协程任务
    await asyncio.gather(task_blink(), task_sensor())

asyncio.run(main())
```


| 架构方案 | 优点 | 局限与禁忌 |
| --- | --- | --- |
| Arduino `millis()` 状态机 | 零额外 RAM 开销、逻辑直白、绝不竞态崩溃 | 内部不能塞长耗时 `delay()` 或死等 HTTP |
| MicroPython `asyncio` | 代码可读性极高、天然适配多路网络/按钮 | 某协程里如果写了 `time.sleep(5)` 会卡死所有协程。 |
| 双核 FreeRTOS（下一课） | 真正抢占式多任务，网络堵塞不影响另一核动画 | 共享变量需用队列/互斥锁保护，防止数据撕裂 |

**本课自检目标**：在同一个程序里同时跑“500 ms 闪灯 + 2 秒串口采样 + 即时按键切换”，验证按键在任意时刻按下都立即有反应。

### 第 15 课 `【进阶精通】` FreeRTOS 轻入门与双核分工：让界面与联网互不卡顿

ESP32 经典款和 ESP32-S3 都是**双核处理器（Core 0 与 Core 1）**。在 Arduino-ESP32 里，系统底层其实已经跑着 **FreeRTOS 实时操作系统**：Wi-Fi/BLE 协议栈默认运行在 **Core 0**，而你的 `loop()` 默认运行在 **Core 1**。

遇到“发一次 HTTPS 请求卡住 1.5 秒，导致 OLED 动画定格”的场景时，用 `xTaskCreatePinnedToCore()` 把联网和 UI 拆成两个独立任务即可避免卡顿。

```cpp
// Arduino C++ 示例：双任务 + FreeRTOS 队列安全传递传感器数据
QueueHandle_t tempQueue;

void TaskNetwork(void *pvParams) {
  float t = 0;
  for (;;) {
    // 阻塞等待队列收到最新温度（最多等 5 秒）
    if (xQueueReceive(tempQueue, &t, pdMS_TO_TICKS(5000)) == pdTRUE) {
      Serial.printf("[Core %d | 网络任务] 收到温度=%.1f，准备上报\n", xPortGetCoreID(), t);
    }
  }
}

void TaskSensor(void *pvParams) {
  float simTemp = 24.0;
  for (;;) {
    simTemp += 0.1f;
    xQueueOverwrite(tempQueue, &simTemp);  // 覆盖写入最新值，队列长度=1
    vTaskDelay(pdMS_TO_TICKS(2000));      // 必须用 vTaskDelay 让出调度器！
  }
}

void setup() {
  Serial.begin(115200);
  tempQueue = xQueueCreate(1, sizeof(float));
  xTaskCreatePinnedToCore(TaskNetwork, "Net", 4096, NULL, 1, NULL, 0);
  xTaskCreatePinnedToCore(TaskSensor,  "Sen", 2048, NULL, 2, NULL, 1);
}

void loop() {
  vTaskDelay(pdMS_TO_TICKS(1000));  // loop 也可让出 CPU
}
```


**三条 FreeRTOS 关键规则：**

1. **任务函数绝对不能 `return`**：里面必须是 `for(;;)` 死循环，并且包含 `vTaskDelay()` 或阻塞等队列，否则空转会把看门狗触发重启。
2. **栈空间（如 `4096` 字节）勿设过小**：做 Wi-Fi/TLS/JSON 解析的任务往往要 `4096–8192`，给小了会直接 `Stack canary watchpoint triggered` 崩溃。
3. **跨任务传数据优先用 `Queue`（队列），不要裸改同一个全局大数组**：裸改容易一半新一半旧（数据撕裂）。单核的 **ESP32-C3 / C6** 也支持 FreeRTOS，只需把核心参数填 `0` 或用 `xTaskCreate()`。

> **MicroPython 提示**：虽然 ESP32 MicroPython 有 `_thread` 模块，但官方长期提示其内存与异常安全性较弱，日常创客项目**强烈优先用 `asyncio`**，只有极端情况才碰多线程。

**本课自检目标**：理解 Core 0 与 Core 1 的常见分工，并跑通上面这段双任务队列 Demo，观察串口打印的核心编号。

### 第 16 课 `【核心必学】` Wi-Fi 配网与自动重连：AP 热点配网、密钥隔离与指数退避

“代码里写死 `const char* WIFI_PASS = "12345678";` 然后直接 push 到 GitHub”——硬编码密码既容易泄漏，也会导致更换路由器后无法联网。本课处理两件事：**密钥文件隔离** + **断网自动重连（指数退避）**。

#### 1. 永远把凭证拆到独立配置文件并加入 `.gitignore`

- **Arduino / PlatformIO**：新建 `secrets.h`（加入 `.gitignore`），只把 `secrets.example.h` 提交进仓库：

```cpp
// secrets.h（不要提交到公开 Git 仓库！）
#pragma once
#define WIFI_SSID     "你的WiFi名称"
#define WIFI_PASSWORD "你的WiFi密码"
#define MQTT_HOST     "192.168.1.100"
#define MQTT_USER     "esp32_node"
#define MQTT_PASS     "替换为强密码"
```


- **MicroPython**：新建 `secrets.py`（同样不要上传公开仓库）：

```python
# secrets.py
WIFI_SSID = "你的WiFi名称"
WIFI_PASSWORD = "你的WiFi密码"
MQTT_HOST = "192.168.1.100"
```

真正的 `secrets.h` / `secrets.py` 留在本机，仓库只提交不含真实值的 `secrets.example.h`，并在项目根目录的 `.gitignore` 至少写入：

```gitignore
secrets.h
secrets.py
.pio/
```


#### 2. 为什么家里的设备有时断电后连不上 Wi-Fi？

常见坑点有两个：① **经典 ESP32、S3、C3、C6 都只支持 2.4 GHz 频段（不支持 5 GHz）**，其中 C6 是 2.4 GHz Wi-Fi 6（802.11ax）；路由器开了“双频合一”有时会导致握手失败；② 路由器重启比 ESP32 慢，ESP32 上电 3 秒连不上就放弃不再重试。

正确的做法是：**带超时 + 指数退避的自动重连循环**（例如 1s → 2s → 4s → 8s → 最大 30s 重试一次，既不疯狂轰炸路由器，也能在路由器恢复后自己上线）。

**MicroPython 带超时自动连接：**

```python
import network, time
import secrets

def connect_wifi(timeout_s=20):
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if wlan.isconnected():
        return wlan.ifconfig()[0]
    wlan.connect(secrets.WIFI_SSID, secrets.WIFI_PASSWORD)
    t0 = time.time()
    while not wlan.isconnected():
        if time.time() - t0 > timeout_s:
            print("Wi-Fi 连接超时，稍后重试")
            return None
        time.sleep_ms(300)
    ip = wlan.ifconfig()[0]
    print("Wi-Fi 已连接，IP:", ip)
    return ip
```

Arduino 端同样把 `STA`（Station，客户端模式）重连做成非阻塞状态机，不要在 `loop()` 里用 `while (!WiFi.isConnected())` 卡死：

```cpp
#include <WiFi.h>
#include "secrets.h"

uint32_t nextWifiTryMs = 0;
uint32_t backoffMs = 1000;

void keepWifiOnline() {
  if (WiFi.status() == WL_CONNECTED) { backoffMs = 1000; return; }
  const uint32_t now = millis();
  if ((int32_t)(now - nextWifiTryMs) < 0) return;
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  nextWifiTryMs = now + backoffMs;
  backoffMs = min(backoffMs * 2, 30000UL);
  Serial.println("Wi-Fi 重连中...");
}
```


> **配网进阶（给别人用不想改代码？）**：Arduino 生态最省心的成品库是 **`WiFiManager`**——设备连不上已知 Wi-Fi 时自动开一个名为 `ESP32-Setup` 的热点，手机连上去弹出网页输一次家里 Wi-Fi 密码，它就自动存进 NVS 闪存里，下次换家也不用重烧固件。

**本课自检目标**：把 Wi-Fi 凭证抽离进 `secrets.h` / `secrets.py`，成功连上 2.4 GHz 热点并打印分配到的局域网 IP；然后故意关掉手机热点 10 秒再打开，验证板子能自动恢复重连。

### 第 17 课 `【核心必学】` HTTP、REST API 与 JSON 实战：打造联网天气时钟数据引擎

连上 Wi-Fi 后，ESP32 就正式接入了整个互联网数据世界！最经典的第一个联网应用是：**拉取 NTP 网络对时（精确到秒）+ 请求公开天气 REST API 解析 JSON**，为第 27 课的“桌面温湿度天气台”备好数据心脏。

#### 1. 重要安全提示：HTTP 与 HTTPS 的差别

- `http://` 是明文传输，仅建议用于局域网测试；请求外部公网 API 大多要求 **`https://`（TLS 加密）**。
- 在 **Arduino** 里做 HTTPS 请求，生产环境应配置根证书校验（`WiFiClientSecure::setCACert()`），不要养成在正式项目里永久写 `setInsecure()` 跳过证书验证的坏习惯。
- 无论调用哪家天气服务，**API Key 必须放在 `secrets.h` / `secrets.py` 中**，严禁硬编码上传仓库；且请求间隔建议 **≥ 10–30 分钟**，避免浪费额度或被限流。

#### 2. 双栈实战：NTP 网络对时 + JSON 解析

**MicroPython 版（内置 `ntptime` 与 `urequests`）：**

```python
import ntptime, time, json

# 假设 Wi-Fi 已连接
def sync_ntp_beijing():
    ntptime.host = "ntp.aliyun.com"
    try:
        ntptime.settime()  # 设为 UTC 时间
        utc = time.time()
        bj = time.localtime(utc + 8 * 3600)
        print("北京时间: {:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d}".format(*bj[:6]))
    except OSError as e:
        print("NTP 对时跳过:", e)

# 演示解析典型天气 API 返回的 JSON 字符串（无网络也可先本地验证解析逻辑）
sample_payload = '{"city":"Shenzhen","temp":26.4,"humi":68,"weather":"Partly Cloudy"}'
data = json.loads(sample_payload)
print(f"城市:{data['city']} 温度:{data['temp']}C 湿度:{data['humi']}% 天气:{data['weather']}")
```


**Arduino C++ 版（使用 `ArduinoJson` v7 解析 JSON）：**

```cpp
#include <ArduinoJson.h>
#include <time.h>

void setupTime() {
  // 东八区 GMT+8 = 8 * 3600 秒
  configTime(8 * 3600, 0, "ntp.aliyun.com", "pool.ntp.org");
  struct tm ti;
  if (getLocalTime(&ti, 5000)) {
    Serial.printf("北京时间: %04d-%02d-%02d %02d:%02d:%02d\n",
      ti.tm_year + 1900, ti.tm_mon + 1, ti.tm_mday,
      ti.tm_hour, ti.tm_min, ti.tm_sec);
  }
}

void parseWeatherJson(const char* payload) {
  JsonDocument doc;
  DeserializationError err = deserializeJson(doc, payload);
  if (err) {
    Serial.printf("JSON 解析失败: %s\n", err.c_str());
    return;
  }
  const char* city = doc["city"] | "Unknown";
  float temp = doc["temp"] | 0.0f;
  int humi = doc["humi"] | 0;
  Serial.printf("城市:%s 温度:%.1fC 湿度:%d%%\n", city, temp, humi);
}
```

#### 3. HTTPS GET 拉天气：校验证书并按需解析

下面的例子请求免 API Key 的 Open-Meteo 当前天气。把 `WEATHER_ROOT_CA` 从本机信任库导出为 `api.open-meteo.com` 的 PEM 根证书并放进本机 `secrets.h`；不要把生产代码写成 `setInsecure()`。

```cpp
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include "secrets.h"  // const char WEATHER_ROOT_CA[] = "-----BEGIN CERTIFICATE...";

void fetchWeather() {
  WiFiClientSecure tls;
  tls.setCACert(WEATHER_ROOT_CA);
  HTTPClient http;
  const char* url = "https://api.open-meteo.com/v1/forecast"
    "?latitude=22.54&longitude=114.06&current=temperature_2m,relative_humidity_2m";
  if (!http.begin(tls, url)) return;
  const int code = http.GET();
  JsonDocument filter;
  filter["current"]["temperature_2m"] = true;
  filter["current"]["relative_humidity_2m"] = true;
  JsonDocument doc;
  if (code == HTTP_CODE_OK &&
      deserializeJson(doc, http.getStream(), DeserializationOption::Filter(filter))
        == DeserializationError::Ok) {
    Serial.printf("temp=%.1fC humidity=%d%%\n",
      doc["current"]["temperature_2m"] | 0.0f,
      doc["current"]["relative_humidity_2m"] | 0);
  }
  http.end();
}
```

`HTTP_CODE_OK` 表示 HTTP 200；TLS 握手、证书校验或 JSON 解析失败时不会打印天气值。经纬度示例为深圳，换成你所在地即可。

#### 4. 从“拉天气”切换到“上报遥测”：HTTP POST JSON

传感器节点需要把自己的采样送到后端。下面这段以局域网 Spring Boot 为例：请求头必须带 `Content-Type: application/json` 与 `X-Device-Token`，`API_BASE_URL`、`DEVICE_ID`、`DEVICE_TOKEN` 都从 `secrets.h` 读取。ESP32 的 `API_BASE_URL` 必须填电脑的局域网地址（如 `http://192.168.1.50:8080`），绝不能填 `127.0.0.1` 或 `localhost`，因为那是 ESP32 自己。

```cpp
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <esp_system.h>
#include "secrets.h"

uint32_t nextPostMs = 0;
uint32_t retryDelayMs = 5000;

void postTelemetry() {
  if (WiFi.status() != WL_CONNECTED) return;
  if ((int32_t)(millis() - nextPostMs) < 0) return;
  char sampleId[40];
  snprintf(sampleId, sizeof(sampleId), "%08lx-%08lx",
           (unsigned long)millis(), (unsigned long)esp_random());
  JsonDocument doc;
  doc["deviceId"] = DEVICE_ID;
  doc["sampleId"] = sampleId;
  doc["tempC"] = 25.4;
  doc["humidity"] = 56.0;
  doc["rssi"] = WiFi.RSSI();
  String body;
  serializeJson(doc, body);

  HTTPClient http;
  http.setConnectTimeout(2500);
  http.setTimeout(3500);
  http.begin(String(API_BASE_URL) + "/api/v1/telemetry");
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-Device-Token", DEVICE_TOKEN);
  int code = http.POST(body);
  if (code == 200 || code == 201) {
    nextPostMs = millis() + 10000UL;
    retryDelayMs = 5000;
  } else {
    nextPostMs = millis() + retryDelayMs;
    retryDelayMs = min(retryDelayMs * 2, 300000UL);
  }
  Serial.printf("POST %d %s\n", code, http.getString().c_str());
  http.end();
}
```

成功时串口出现 `POST 201 {"ok":true,...}`；失败（超时、DNS、非 200/201）不立刻重试，而是按 5s→10s→20s…最大 300s 退避。`401` 先查 Token 与头名，`400` 先查字段名、类型与范围；不要把真实 Token 写进串口日志或截图。


> **防内存爆表提醒**：天气接口返回整坨 JSON 时可能高达几十 KB。在 Arduino 里可以用 **`ArduinoJson` 的 `Filter` 过滤功能**只挑出 `temp`、`weather` 等 3 个字段；在 MicroPython 里调用完 `urequests.get()` 务必 **`res.close()`** 并适时执行 `gc.collect()`，否则跑半小时就会报 `MemoryError`。

**本课自检目标**：成功打印出精准的北京时间（误差 < 1 秒），用本地示例 JSON 跑通解析，并在授权测试接口收到一次带 `X-Device-Token` 的 JSON POST；失败时确认退避时间在增长，且日志没有泄漏 Token。

### 第 18 课 `【核心必学】` MQTT 接入 Home Assistant 智能家居：双向控制与自动发现

如果说 HTTP 是“你问一句、服务器答一句”，那 **MQTT** 就是智能家居领域的“微信群”：你的 ESP32、手机、Home Assistant（HA）全部连进局域网里的一个轻量消息中转站（Broker，如 **Mosquitto**），谁有数据就往“主题（Topic）”里一发（Publish），关心这个主题的设备毫秒级收到推送（Subscribe）。

> 🖼️ **配图占位（P-637）**：`assets/illustrations/esp32-arduino-micropython-zero-to-master-course/03-esp32-mqtt-homeassistant-loop.webp`（16:9）—— ESP32 经 Wi-Fi/MQTT 接入本地 Home Assistant 与手机看板的双向控制架构图。

#### 1. 设计一份干净可扩展的 Topic 规范

| 方向 | 推荐 Topic 示例 | Payload 格式 | 作用说明 |
| --- | --- | --- | --- |
| ESP32 上报传感器 | `home/office/desk_node/state` | `{"temp_c":25.3,"humidity":54}` | 按 `home/<room>/<device>/state` 发布，房间与控制对象可定位 |
| HA 下发开关指令 | `home/office/desk_node/cmd` | `ON` / `OFF` | 设备只订阅自己的 `.../cmd`，执行后用 `state` 回报真实状态 |
| 在线状态（LWT 遗嘱） | `home/office/desk_node/status` | `online` / `offline` | 连接时注册 LWT；异常掉线由 Broker 发布 `offline` |
| HA MQTT 自动发现 | `homeassistant/switch/desk_node_led/config` | 含 `unique_id`、`state_topic`、`command_topic`、`device` 的 JSON | 发一次 Retained 消息，HA 自动生成灯开关实体与设备 |

主题统一采用 `home/<room>/<device>/state|cmd|status`；命令主题不要用 Retained，状态和发现报文可用 Retained。共享 Broker 时用 ACL 限制每台设备只能读写自己的主题。

#### 2. Arduino C++ 关键骨架（基于 `PubSubClient`）

```cpp
#include <WiFi.h>
#include <PubSubClient.h>
#include "secrets.h"

WiFiClient espClient;
PubSubClient mqtt(espClient);
const int LED_PIN = 18;
unsigned long lastPubMs = 0;

void onMqttMessage(char* topic, byte* payload, unsigned int len) {
  String msg;
  for (unsigned int i = 0; i < len; i++) msg += (char)payload[i];
  Serial.printf("收到指令 [%s] -> %s\n", topic, msg.c_str());

  if (String(topic) == "home/office/desk_node/cmd") {
    if (msg != "ON" && msg != "OFF") return;
    bool on = (msg == "ON");
    digitalWrite(LED_PIN, on ? HIGH : LOW);
    // 执行完立刻回报真实状态，避免手机开关显示与硬件不同步
    mqtt.publish("home/office/desk_node/state", on ? "ON" : "OFF", true);
  }
}

void ensureMqtt() {
  if (mqtt.connected()) return;
  String clientId = "esp32-desk-" + String((uint32_t)ESP.getEfuseMac(), HEX);
  // 最后一个参数配置 LWT 遗嘱消息
  if (mqtt.connect(clientId.c_str(), MQTT_USER, MQTT_PASS,
                   "home/office/desk_node/status", 0, true, "offline")) {
    mqtt.publish("home/office/desk_node/status", "online", true);
    mqtt.subscribe("home/office/desk_node/cmd");
    Serial.println("MQTT 已连接并订阅控制主题");
  }
}
```

**Broker 连接状态 `rc` 排查表（`mqtt.state()`）：**

| `rc` / state | 含义 | 先查什么 |
| ---: | --- | --- |
| `-2` | TCP 连接失败 | Broker 局域网 IP、端口、ESP32 是否与电脑同网段、路由器隔离/防火墙 |
| `-4` | 连接或读写超时 | Broker 是否卡死、Wi-Fi 信号、端口是否填成了 8883 却仍用明文 `WiFiClient` |
| `-3` | 连接已丢失 | Keepalive、路由器掉线、客户端 ID 冲突或 Broker 主动断开 |
| `2` | Client ID 被拒绝 | 两台设备用了同一个 `clientId` |
| `4` | 用户名或密码错误 | `MQTT_USER`/`MQTT_PASS` 与 Mosquitto 密码文件是否一致 |
| `5` | 未授权 | ACL 没允许该用户发布/订阅这个 `home/.../<device>/...` 主题 |

生产远程链路使用 TLS：把下面的明文客户端替换成 `WiFiClientSecure`，加载 Broker 根证书并连接 `8883`。CA 证书不是私钥，可以随固件发布；用户名、密码与设备 Token 仍放 `secrets.h`。`1883` 只用于隔离的局域网测试，禁止映射到公网。

```cpp
#include <WiFiClientSecure.h>
WiFiClientSecure tlsClient;
PubSubClient mqtt(tlsClient);
void setupMqttTls() {
  tlsClient.setCACert(BROKER_ROOT_CA);
  mqtt.setServer(MQTT_HOST, 8883);
}
```


#### 3. 接入 Home Assistant 的黄金技巧：MQTT 自动发现（Discovery）

只要往 `homeassistant/switch/desk_node_led/config` 发布一条带 `retain=true`（保留标志）的 JSON，无需手动改 HA 的 `configuration.yaml`，HA 会创建灯开关实体和对应设备。下面这份 JSON 可用 `json.loads()` 校验，状态、命令与可用性主题和上面的 C++ 示例逐字符一致：

```json
{
  "name": "书桌灯",
  "unique_id": "desk_node_led_001",
  "state_topic": "home/office/desk_node/state",
  "command_topic": "home/office/desk_node/cmd",
  "payload_on": "ON",
  "payload_off": "OFF",
  "state_on": "ON",
  "state_off": "OFF",
  "availability": [
    {
      "topic": "home/office/desk_node/status",
      "payload_available": "online",
      "payload_not_available": "offline"
    }
  ],
  "device": {
    "identifiers": ["desk-node-001"],
    "name": "书桌控制节点",
    "manufacturer": "DIY",
    "model": "ESP32"
  }
}
```

在 MQTTX 中把该 JSON 发布到发现主题并勾选 Retain；随后向 `home/office/desk_node/status` 发 `online`，向 `home/office/desk_node/state` 发 `ON`（也勾 Retain）。实测验收顺序：

1. HA 已在 `设置 → 设备与服务 → MQTT` 连上同一 Broker，且 MQTT 集成已加载。
2. 发布发现报文后，在 `设置 → 设备与服务 → MQTT → 设备` 找到“书桌控制节点”。
3. 打开实体页看到“书桌灯”，状态为“开”，可用性为在线；在 HA 点关灯，观察 ESP32 串口收到 `OFF` 并向 `state` 回报。
4. 手动向 `home/office/desk_node/status` 发 `offline`，实体应在短时间内显示不可用；再发 `online` 恢复。
5. 验收失败时依次核对：发现主题前缀是否 `homeassistant`、JSON 是否被截断、`state_topic/command_topic` 是否逐字符一致、Broker 是否允许该用户读写这些主题。


> **安全边界提示**：局域网 Broker 也要设置**用户名与强密码**，切勿直接把 `1883` 明文端口映射到公网！如需远程控制，应使用 WireGuard/Tailscale 组网或经反向代理/TLS（`8883`）保护。

**本课自检目标**：在本地 Mosquitto Broker（或 MQTTX 调试工具）中观察到 ESP32 发布温湿度 JSON，从电脑端向 `home/office/desk_node/cmd` 发 `ON` 点亮 LED，并完成一次 Retained 自动发现与 `offline/online` 可用性切换。

### 第 19 课 `【进阶精通】` BLE 蓝牙低功耗广播与控制：手机直连传感器与控灯

没有路由器、没有 Wi-Fi 的户外露营地，怎么让手机直接读取 ESP32 温湿度或发指令开关灯？答案就是 **BLE（蓝牙低功耗）**。记住：**ESP32 经典款、S3、C3、C6 都支持 BLE（S2 不支持蓝牙）**；

并且新一代芯片（S3/C3/C6）**没有经典蓝牙**；只有经典 ESP32 支持 `BluetoothSerial` / SPP。手机端控制 BLE 要使用 **`nRF Connect` / `LightBlue`** 这类 BLE 调试 App，而不是在系统设置“蓝牙配对列表”里硬连。

#### 1. 理解 BLE 的“四层俄罗斯套娃”

- **GAP（广播）**：ESP32 不停喊“我叫 `ESP32-Maker`，快来连我！”
- **GATT Service（服务）**：按功能分组，比如“环境监测服务”（用 UUID 标识）。
- **Characteristic（特征值）**：真正的数据格子——比如“温度（`READ | NOTIFY`）”、“灯开关（`WRITE`）”。
- **Descriptor（描述）**：客户端打开 Notify 订阅通知时自动操作的开关（如 `0x2902`）。

#### 2. Arduino C++ 轻量 BLE 服务骨架（推荐 `NimBLE-Arduino` 库，更省内存）

相比系统默认笨重的经典 Bluedroid BLE 库，**`NimBLE-Arduino`** 能省下约一半 RAM 与 Flash，连接速度也更稳：

```cpp
#include <NimBLEDevice.h>

#define SERVICE_UUID   "6e400001-b5a3-f393-e0a9-e50e24dcca9e"
#define CHAR_LED_UUID  "6e400002-b5a3-f393-e0a9-e50e24dcca9e"
const int LED_PIN = 18;

class LedCallbacks : public NimBLECharacteristicCallbacks {
  void onWrite(NimBLECharacteristic* pChar, NimBLEConnInfo& connInfo) override {
    auto raw = pChar->getValue();
    if (raw.size() == 0) return;
    const uint8_t v = raw[0];
    if (v != 0x00 && v != 0x01 && v != '0' && v != '1') return;
    const bool on = (v == 0x01 || v == '1');
    digitalWrite(LED_PIN, on ? HIGH : LOW);
    Serial.printf("BLE 收到控灯指令: %s\n", on ? "ON" : "OFF");
  }
};

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  NimBLEDevice::init("ESP32-Maker-BLE");
  NimBLEServer* server = NimBLEDevice::createServer();
  NimBLEService* svc = server->createService(SERVICE_UUID);
  NimBLECharacteristic* ledChar = svc->createCharacteristic(
    CHAR_LED_UUID, NIMBLE_PROPERTY::READ | NIMBLE_PROPERTY::WRITE);
  ledChar->setCallbacks(new LedCallbacks());
  ledChar->setValue("0");
  svc->start();
  NimBLEDevice::getAdvertising()->addServiceUUID(SERVICE_UUID);
  NimBLEDevice::getAdvertising()->start();
  Serial.println("BLE 广播已启动，请用 nRF Connect 搜索 ESP32-Maker-BLE");
}

void loop() { delay(100); }
```

#### 3. BLE GATT + nRF Connect 实测步骤（NimBLE-Arduino 2.x）

上面的回调签名按 `NimBLE-Arduino 2.x` 编写；若旧项目锁在 1.x，按该版本官方示例核对 `onWrite` 参数，不要只复制旧教程代码。上传前确认 `#include <NimBLEDevice.h>` 无红线，串口出现 `BLE 广播已启动`。

1. 在 Arduino IDE 的 Library Manager 安装 `NimBLE-Arduino`，确认版本为 2.x；把 `LED_PIN` 改为你实际接线且带 220Ω 的 GPIO。
2. 手机安装 Nordic Semiconductor 的 `nRF Connect`（或 LightBlue），打开蓝牙与定位权限；系统“设置→蓝牙”里不要先配对，回 App 点 `Scan`。
3. 在设备列表找到 `ESP32-Maker-BLE` 并连接，展开 Service `6e400001-b5a3-f393-e0a9-e50e24dcca9e`。
4. 点开 Characteristic `6e400002-...`，选择 `Write`；用 Byte Array 写 `01` 开灯、写 `00` 关灯（代码也兼容 UTF-8 字符 `1`/`0`）。若只显示 Read，确认工程已把 `READ | WRITE` 属性编译进去并重新上传。
5. 看串口是否打印 `BLE 收到控灯指令: ON` / `OFF`，同时外接 LED 状态翻转；若 LED 不亮，先量 GPIO 与 GND、再确认 LED 长脚经 220Ω 接 GPIO。
6. 验收：断开手机后重新扫描，仍能发现设备；连续写 3 次 `01/00/01`，串口恰好打印 3 次，LED 最终为 ON。S3/C3/C6 工程里不应出现 `BluetoothSerial`。


| 无线方案对比 | Wi-Fi | BLE | ESP-NOW（下一课） |
| --- | --- | --- | --- |
| 是否需要路由器 | 通常需要（也可开 AP） | 不需要，手机直连 | 不需要，板对板直连 |
| 单包延迟 | 20–150 ms | 15–100 ms | **2–10 ms 极致低延迟** |
| 典型发射功耗 | 较高（峰值 300–450 mA） | 较低 | 较低且唤醒握手极快 |
| 典型场景 | 上云、Home Assistant、网页 | 手机配网、近场遥控、手持传感器 | 无线遥控车、多节点传感汇聚 |

**本课自检目标**：用手机打开 `nRF Connect`，搜索并连接 `ESP32-Maker-BLE`，找到对应 Characteristic 写入字符 `1` 与 `0`，亲手点亮和熄灭 LED。

### 第 20 课 `【核心必学】` WebServer 局域网网页控灯：手机浏览器即开即用看板

不想装 Home Assistant，也不想装任何 App？让 ESP32 自己当一台**微型局域网网站服务器**！手机连上同一个 Wi-Fi，浏览器打开板子打印的 IP 地址（比如 `192.168.1.42`），一个干净漂亮的控制按钮看板随即显示。

#### Arduino C++ 极简 WebServer 示例（内联安全极简页面）

```cpp
#include <WiFi.h>
#include <WebServer.h>
#include "secrets.h"

WebServer server(80);
const int LED_PIN = 18;
bool ledOn = false;

const char PAGE_HTML[] PROGMEM = R"rawliteral(
<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ESP32 局域网看板</title>
<style>
  body{font-family:sans-serif;text-align:center;padding:32px;background:#f8fafc;color:#0f172a}
  .btn{display:inline-block;padding:14px 28px;border-radius:12px;background:#0284c7;color:#fff;
       text-decoration:none;font-size:18px;font-weight:bold;margin-top:16px}
</style></head>
<body>
  <h2>ESP32 局域网控制面板</h2>
  <p>当前状态：<strong id="st">加载中</strong></p>
  <a class="btn" href="/toggle">切换 LED 开关</a>
  <script>
    fetch('/status').then(r=>r.json()).then(d=>{
      document.getElementById('st').textContent = d.led ? '已开启 ON' : '已关闭 OFF';
    });
  </script>
</body></html>
)rawliteral";

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) delay(300);
  Serial.print("打开手机浏览器访问 IP: ");
  Serial.println(WiFi.localIP());

  server.on("/", []() {
    server.send_P(200, "text/html", PAGE_HTML);
  });
  server.on("/status", []() {
    server.send(200, "application/json", ledOn ? "{\"led\":true}" : "{\"led\":false}");
  });
  server.on("/toggle", []() {
    ledOn = !ledOn;
    digitalWrite(LED_PIN, ledOn ? HIGH : LOW);
    server.sendHeader("Location", "/");
    server.send(303);
  });
  server.begin();
}

void loop() {
  server.handleClient();
}
```


**进阶一步**：当网页越写越复杂（带图表、样式表），不要再硬塞进 C++ 字符串里——第 25 课我们会把它作为独立的 `index.html` 存进 **LittleFS 文件系统**，改网页再也不用重新编译固件。

<details><summary>安全提醒：能不能把局域网 WebServer 端口映射到公网，方便出门控灯？</summary>

**避免直接把无鉴权、无 HTTPS 的 ESP32 HTTP 端口裸露到公网！** 互联网上有大量自动化扫描脚本，几分钟就能发现并控制你的设备。确实需要外网访问时，请通过 **Home Assistant + 加密 VPN（如 Tailscale / WireGuard）** 或带证书认证的云端 MQTT/TLS 转发。

</details>

**本课自检目标**：用手机连接同一局域网 Wi-Fi，访问 ESP32 IP 地址，点击网页按钮成功开关硬件 LED，并看到状态文字实时刷新。

## 阶段四：无线直连、低功耗续航、强电隔离与运维排障（第 21–26 课）

### 第 21 课 `【进阶精通】` ESP-NOW 无路由器超低延迟对传：遥控器与多节点星型网

如果你想做一套“**手里拿一块电池供电的小遥控器，按一下 3 毫秒内亮起走廊另一头的灯**”，或者在没有 Wi-Fi 信号的大棚/仓库里放 5 个温湿度节点把数据汇给 1 个总机，**ESP-NOW** 就是乐鑫自家隐藏的宝藏协议！它工作在 2.4 GHz 射频层，**不需要路由器、不需要握手连热点、唤醒发射只需几十毫秒**，低功耗、低延迟。

#### 1. ESP-NOW 关键限制与组网思路

- **单包最大字节数**：传统 v1 限制为 **250 字节**（适合传传感器结构体和遥控指令）；新版 v2 扩展更大，但创客项目一般传几十字节最稳。
- **使用结构体对齐（`typedef struct`）**：发送端与接收端共用完全一致的数据结构定义。
- **通信双方必须在同一 Wi-Fi 信道**：如果接收端同时连着家里路由器（比如在信道 6），发送端也必须切到信道 6 才能对上暗号。
- **安全与配对**：支持按对方 MAC 地址单播，也支持广播地址 `FF:FF:FF:FF:FF:FF`（初学测通推荐先用广播，稳妥后再绑定 MAC 并可开启 LMK 加密）。

#### 2. Arduino C++ 发送端核心骨架（v3.x 兼容提醒：`onSend` 回调签名为 `const wifi_tx_info_t*`）

```cpp
#include <WiFi.h>
#include <esp_now.h>

typedef struct {
  uint32_t seq;
  float temp;
  float humi;
} SensorPacket;

uint8_t broadcastAddr[] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};
SensorPacket pkt = {0, 24.5f, 55.0f};

void setup() {
  Serial.begin(115200);
  WiFi.mode(WIFI_STA);
  if (esp_now_init() != ESP_OK) {
    Serial.println("ESP-NOW 初始化失败");
    return;
  }
  esp_now_peer_info_t peer = {};
  memcpy(peer.peer_addr, broadcastAddr, 6);
  peer.channel = 0;
  peer.encrypt = false;
  esp_now_add_peer(&peer);
}

void loop() {
  pkt.seq++;
  esp_err_t res = esp_now_send(broadcastAddr, (uint8_t*)&pkt, sizeof(pkt));
  Serial.printf("发送包 #%lu -> %s\n", pkt.seq, res == ESP_OK ? "OK" : "ERR");
  delay(2000);
}
```


#### 3. 经典玩法：电池节点 ESP-NOW + 室内网关 Wi-Fi/MQTT

这是创客做“**电池撑半年到一年**”的温湿度传感器最强套路：房间里的 5 个小节点用 ESP-NOW 唤醒 → **0.1 秒发完数据立刻睡死**（不用花 3–5 秒连 Wi-Fi 路由器，省电 20 倍！）；唯一插电的室内网关收到 ESP-NOW 数据后，再统一通过 MQTT 转交给 Home Assistant。

**本课自检目标**：理解 ESP-NOW 相比 Wi-Fi 的低延迟和省电优势；如手头有两块 ESP32，用 `WiFi.macAddress()` 查出接收端 MAC，跑通一次端到端数据包对传。

### 第 22 课 `【核心必学】` Deep Sleep 深度睡眠与锂电池续航调优：压低每一微安

一块普通的 1000 mAh 锂电池，如果让 ESP32 一直开着 Wi-Fi 死等，平均电流约 80–120 mA，**不到 10 小时就会彻底没电**！但如果你改成“每 10 分钟醒来 3 秒测温上报，其余 597 秒进入 **Deep Sleep（深度睡眠）**”，同样的电池可以轻松撑上 **数周甚至数月**。

你可以直接用第 1 课离线实验室的第 2 个标签页算一算差距！

#### 1. ESP32 常见四种功耗模式对比

| 模式 | 典型芯片电流 | Wi-Fi/BLE 状态 | 唤醒方式 | 适用场景 |
| --- | --- | --- | --- | --- |
| Active（全速运行） | 80–240 mA | 正常收发 | — | 插电面板、实时网页服务器 |
| Modem Sleep | 15–30 mA | 射频间歇休眠 | 自动调度 | 插电但想降温节能 |
| Light Sleep | 0.8–2 mA | 暂停，RAM 保留 | 定时器 / GPIO | 对唤醒速度要求高 |
| **Deep Sleep** | **约 10–150 µA（芯片级）** | 全部断电，主 RAM 清空 | 定时器 / RTC IO | **电池温湿度节点、门磁、户外监测** |

> **关键真相（为什么我睡了还是有 3 mA？）**：ESP32 芯片睡下后自己只吃十几微安，但你买的普通开发板上通常焊着 **电源红灯（常吃 1–3 mA）**、**AMS1117 线性稳压芯片（静态漏电高达 5–10 mA！）** 以及 **CH340/CP2102 串口芯片**。要做真正的超低功耗电池节点，选板子时优先选带 **HT7333 / ME6211 / XC6206 等低静态电流 LDO**、无常亮电源灯的低功耗开发板，或自己画极简底板。

#### 2. 双栈实战：定时 Deep Sleep（睡醒相当于重新启动）

记住一个核心概念：**从 Deep Sleep 醒来后，程序会从头执行（Arduino 重新走 `setup()`，MicroPython 重新跑 `main.py`）**，普通变量会清零！想跨睡眠保存计数或历史数据，Arduino 使用 **`RTC_DATA_ATTR`** 修饰变量。

**Arduino C++ 版：**

```cpp
RTC_DATA_ATTR int bootCount = 0;  // 存入 RTC 慢速内存，深度睡眠不丢失！

void setup() {
  Serial.begin(115200);
  delay(200);
  bootCount++;
  Serial.printf("第 %d 次唤醒！此处执行采集与上报...\n", bootCount);
  delay(500);

  Serial.println("进入 30 秒深度睡眠");
  Serial.flush();  // 等串口字发完再睡
  esp_sleep_enable_timer_wakeup(30ULL * 1000000ULL);  // 单位：微秒
  esp_deep_sleep_start();
}

void loop() {}  // 永远不会执行到这里
```


**MicroPython 版：**

```python
import machine, time

print("唤醒原因:", machine.reset_cause())
print("执行一次采集与上报...")
time.sleep_ms(500)

print("进入 30 秒深度睡眠")
machine.deepsleep(30000)  # 单位：毫秒
```


#### 3. 锂电池安全与续航三条黄金准则

1. **只买带保护板的电芯**：无论 18650 还是 LiPo 软包，务必带过充/过放/短路保护板；供电端经低压差 LDO 稳压至 3.3V（切勿将 4.2V 锂电直接接到 `3V3` 脚）。
2. **用大阻值分压测电量**：前面第 10 课提过，用 `100kΩ + 100kΩ` 或 `200kΩ + 200kΩ` 分压再接 ADC1，降低测压电阻本身的静态漏电。
3. **压短活跃时间比压睡眠电流往往更有效**：用实验室计算你会发现，把一次 Wi-Fi 上报从 8 秒优化到 2 秒（固定路由器信道 + 静态 IP），续航直接翻 3 倍。

**本课自检目标**：跑通 30 秒定时唤醒 Demo，观察 `bootCount` 每次醒来正确加 1；在离线实验室中模拟调整活跃时长与睡眠电流，找到续航 ≥ 90 天的参数组合。

### 第 23 课 `【核心必学】` 看门狗、Brownout 掉电重启与崩溃堆栈排查

你把设备摆在书架上跑了三天，一切正常；第四天回家发现屏幕卡死、MQTT 离线，或者串口里每隔 5 秒就循环刷出一长串英文乱码。这一课教你像老工程师一样，30 秒读懂 ESP32 的“黑匣子遗言”。

#### 1. 四大高频重启报错速诊表

| 串口关键报错字样 | 真凶 | 一招解决 |
| --- | --- | --- |
| `Brownout detector was triggered` | **供电不足瞬时欠压**（Wi-Fi 发射或舵机拉塌 3.3V） | 换短粗数据线、换 5V/2A 电源、给舵机独立供电、靠近电源脚加 470µF 电解电容 |
| `Task watchdog got triggered` | **某任务长时间霸占 CPU 没喂狗**（如死循环未 `delay`） | 在循环里补 `vTaskDelay()` / `delay(1)` / 排查卡死的外设调用 |
| `Guru Meditation Error: Core 1 panic'ed (LoadProhibited)` | **空指针/越界访问内存**（C++ 常见） | 检查数组下标、未初始化的指针、`String` 滥用导致内存耗尽 |
| `Stack canary watchpoint triggered` | **FreeRTOS 任务栈爆了** | 把 `xTaskCreate` 的栈大小从 `2048` 调大到 `4096` 或 `8192` |

#### 2. 主动启用硬件看门狗（WDT）：无人值守设备最后的救生圈

如果设备在野外部署，偶发遇到 I2C 总线锁死或网络库异常卡住，**任务看门狗（TWDT）** 可以在超时（如 15 秒）没收到“喂狗”信号时，自动触发整机复位救回设备！

```cpp
// Arduino C++（ESP-IDF v5 / arduino-esp32 3.x 新版 WDT 写法）
#include <esp_task_wdt.h>

void setup() {
  Serial.begin(115200);
  esp_task_wdt_config_t wdt_cfg = {
    .timeout_ms = 15000,
    .idle_core_mask = 0,
    .trigger_panic = true
  };
  esp_task_wdt_reconfigure(&wdt_cfg);
  esp_task_wdt_add(NULL);  // 将当前 loop 任务纳入监控
}

void loop() {
  // 正常业务...
  esp_task_wdt_reset();    // 按时喂狗！证明我还活着
  delay(1000);
}
```


#### 3. 记住“断电也要打印重启原因”

把 `esp_reset_reason()` 在开机时打印出来并上报 MQTT，远端设备哪天莫名离线又恢复，你一眼就能知道它是**正常上电（`ESP_RST_POWERON`）**、**欠压重启（`ESP_RST_BROWNOUT`）**，还是**代码崩溃（`ESP_RST_PANIC`）**。

> **避免靠“关掉 Brownout 检测器”掩盖供电故障！** 网上有些帖子教人用寄存器强行关闭欠压检测，这相当于拔掉汽车的发动机报警灯——电压不足会导致 Flash 写入损坏甚至系统跑飞，正确做法永远是**修好供电**。

**本课自检目标**：能准确背出 `Brownout`、`Task watchdog`、`Guru Meditation` 和 `Stack canary` 四个报警各自指向什么问题。

### 第 24 课 `【核心必学】` 继电器与强电隔离安全边界：220V 交流负载绝对红线

“我想用 ESP32 控制家里的落地灯、加湿器或者电风扇！”——这是创客最热门的愿望，也是**最容易出安全事故的环节**。这节课我们不教你在裸露面包板上接 220V 市电，而是清清楚楚划出安全边界：**什么你可以自己动手做，什么绝对不要碰**。

#### 1. 新手安全分级控制方案表

| 目标负载 | 电压与风险等级 | 强烈推荐的合规做法 | 是否建议新手DIY直连 |
| --- | --- | --- | --- |
| 3.3V / 5V / 12V LED 灯带、小水泵、风扇 | 低压直流（安全） | **MOS 管模块（如 LR7843）或 5V 继电器** | ✅ 适合实验练习 |
| 220V 台灯 / 落地扇 / 咖啡机 / 热水器 | **致命交流高压！** | **直接买通过 3C 认证的成品智能插座（Wi-Fi/Zigbee/Matter）接入 Home Assistant** | ❌ **严禁裸手裸板直连！** |
| 固定式墙面开关改装 | **致命交流高压 + 火灾风险** | 买成品认证零火/单火智能开关，**断电拉闸由持证电工安装** | ❌ 严禁私拉飞线 |

#### 2. 弱电控制低压负载（如 12V 直流风扇/小水泵）的标准安全接法

为什么不能用 ESP32 GPIO 直接驱动小水泵？因为水泵电流大且属于**感性负载**，断电即刻会产生几十伏的反向电动势尖峰，可能击穿芯片！标准接法必须满足：

1. 使用 **N 沟道逻辑电平 MOS 管模块（支持 3.3V 栅极导通，如 IRLZ44N / AO3400 / LR7843）** 或 **带光耦隔离的成品继电器模块**。
2. 感性负载（直流电机、继电器线圈）两端务必并联**续流二极管（如 1N4007 / SS14，阴极白环接正极）**吸收反向尖峰。
3. **注意部分淘宝“5V 继电器模块”的电平陷阱**：不少 5V 光耦继电器板是“低电平触发”，接 `3.3V` 时高电平关不断（因为 `5V - 3.3V = 1.7V` 压差仍可能让光耦微导通！）。购买时**务必确认标注“支持 3.3V 触发”或“高/低电平跳线可选的 3.3V/5V 兼容版”**。

#### 3. 如果未来在专业指导下接触强电模块，必须满足的四条底线

1. **物理隔离与光耦**：强弱电区域在 PCB 上留足安全爬电距离与开槽；使用合规光耦隔离驱动；
2. **过流保护**：火线（L）回路必须串联匹配负载电流的**保险丝/断路器**；
3. **阻燃全绝缘外壳**：成品必须装入密封阻燃外壳内，严禁裸露任何铜箔、排针或焊点；
4. **断电确认 + 验电笔**：接线前拉下空开，用验电笔确认无电后方可操作。

**本课自检目标**：牢记“控制 220V 家电首选 3C 认证智能插座，DIY 继电器/MOS 练习限定在 5V/12V 安全直流负载”的铁律。

### 第 25 课 `【进阶精通】` SPIFFS/LittleFS 本地配置持久化与基础 OTA 无线升级

设备装进 3D 打印外壳拧上螺丝、或者粘在客厅天花板角落以后，难道每次改一行阈值或更新网页都要拆外壳插 USB 线？本课介绍两项实用功能：**LittleFS（板载小硬盘）** 与 **OTA（隔空无线刷固件）**。

#### 1. 三种板载存储方式怎么选？

| 存储方案 | 适合存什么 | 优点 | 注意事项 |
| --- | --- | --- | --- |
| **NVS / `Preferences`（Arduino）** | 键值对配置（Wi-Fi、阈值、校准系数） | 磨损均衡、掉电不丢、写入超简单 | 仅适合几 KB 小参数 |
| **LittleFS**（替代老旧 SPIFFS） | `index.html` 网页、JSON 配置、离线小日志 | 支持目录、断电保护比 SPIFFS 强得多 | 尽量不要高频每秒狂写 Flash（寿命有限） |
| Micro SD 卡（SPI） | 大容量 CSV 历史记录、图片、音频 | 容量动辄 GB 级、可插拔导出 | 注意卡座需 3.3V 兼容与可靠接触 |

**Arduino C++ `Preferences` 存阈值 5 行示例：**

```cpp
#include <Preferences.h>
Preferences prefs;

void saveThreshold(float val) {
  prefs.begin("weather", false);      // 读写模式打开命名空间
  prefs.putFloat("temp_hi", val);
  prefs.end();
}

float loadThreshold() {
  prefs.begin("weather", true);       // 只读模式
  float v = prefs.getFloat("temp_hi", 30.0f);  // 默认 30.0
  prefs.end();
  return v;
}
```


#### 2. 局域网基础 OTA（无线更新固件）

使用 **`ArduinoOTA`**，只要板子和电脑在同一个局域网里，首次用 USB 烧录带有 OTA 功能的固件后，以后在 Arduino IDE 端口菜单或 PlatformIO 里就会直接多出一个**网络 IP 端口**，点上传即可隔空刷机。

```cpp
#include <WiFi.h>
#include <ArduinoOTA.h>
#include "secrets.h"

void setup() {
  Serial.begin(115200);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) delay(300);

  ArduinoOTA.setHostname("esp32-desk-weather");
  ArduinoOTA.setPassword(OTA_PASSWORD);  // 务必在 secrets.h 中设置强口令！
  ArduinoOTA.onStart([]() { Serial.println("开始 OTA 升级..."); });
  ArduinoOTA.onEnd([]()   { Serial.println("\nOTA 完成，重启中"); });
  ArduinoOTA.begin();
}

void loop() {
  ArduinoOTA.handle();  // 必须持续调用，切勿长 delay 阻塞！
}
```


> **OTA 双分区提醒**：想用 OTA，Flash 分区表里必须包含至少两个 `app` 槽位（如 `app0` 与 `app1`），**4 MB Flash 的 `Default 4MB with spiffs` 单个程序槽只有约 1.2 MB**；如果你既要 Wi-Fi 又要 BLE 再加网页，空间很容易不够，建议选 **8 MB Flash 以上**的模组并使用 `Minimal SPIFFS` 或自定义分区表。

**本课自检目标**：理解 `Preferences` 与 `LittleFS` 的分工；在同一个局域网下确认成功使用 `ArduinoOTA` 隔空更新一次串口打印的版本号（如 `v1.0 → v1.1`）。

### 第 26 课 `【进阶精通】` 串口抓包、示波器与逻辑分析仪排查思路

当“软件看起来没写错，硬件也插好了，但传感器就是不回话”时，新手往往陷入无限重启和盲猜改代码的死胡同。学会**按证据分层排查**，哪怕没有昂贵仪器，你也能定位 95% 的疑难杂症。

#### 1. 排障“四层望远镜”（从免费到专业）

| 层级 | 工具与成本 | 能看清什么问题 | 适用症状 |
| --- | --- | --- | --- |
| 第 1 层 | **串口结构化日志 + 万用表**（免费/几十元） | 供电是否跌落、函数走到哪一步、I2C 扫不扫得到、剩余内存变化 | 90% 的日常问题都能在此终结 |
| 第 2 层 | **USB 逻辑分析仪（24MHz 8 通道，约 30–50 元）+ PulseView 软件** | 直接把 `SDA/SCL`、`MOSI/SCK`、`TX/RX` 波形翻译成十六进制字节。 | I2C 没 ACK、UART 波特率偏了、舵机脉宽不对 |
| 第 3 层 | **入门便携示波器（数百元）** | 看供电纹波、毛刺尖峰、PWM 振铃、3.3V 边沿是否畸变 | 偶发重启、长线干扰、继电器吸合即刻掉电 |
| 第 4 层 | **JTAG 单步硬件调试（S3/C3/C6 原生 USB 内置支持）** | 下断点、逐行看变量与调用栈 | 复杂指针崩溃、FreeRTOS 死锁 |

#### 2. 35 元逻辑分析仪的“神仙体验”

如果你打算长期玩硬件，强烈推荐花一顿快餐钱买一只 **24 MHz 8 通道 USB 逻辑分析仪**，搭配免费开源软件 **PulseView（sigrok）**。把它夹在 `SDA`、`SCL` 和 `GND` 上抓 1 秒钟，软件直接用中文气泡标出：

- `Start → Address 0x76 (Write) → NAK!` → 可确认传感器未应答（地址错或没供电）。
- `Start → Address 0x76 (Write) → ACK → Data 0xD0` → 通信完全正常，安心回去查自己的软件解析逻辑。

#### 3. 创客专属“二分定位法”

永远不要一次接上 5 个模块、写 400 行代码再首次通电！正确流程是：

1. **单模块最小验证**：每个新模块单独跑官方 Example；
2. **每加一个模块记一笔 Git 提交**（或备份版本），一旦出事立刻退回上一版定位谁引入的冲突；
3. **养成打印结构化日志的习惯**：`[INFO][BME280] t=24.3 h=51.2 heap=198420`，一眼就能同时看清数据和内存趋势。

**本课自检目标**：面对一个“I2C OLED 黑屏不亮”的假设故障，口头列出从第 1 层（万用表电压 + 排针丝印 + 地址扫描）到第 2 层（逻辑分析仪看 ACK）的排查顺序。

## 阶段五：综合项目、迁移 ESP-IDF、工程化与求职进阶（第 27–32 课）

### 第 27 课 `【核心必学】` 综合实战：桌面温湿度天气台完整架构（Arduino / MicroPython 双栈对比）

学完前 26 课，你已经拥有了做成一件“拿得出手摆在书桌上”的完整作品的全部拼图！

这一课我们把所有模块串联成 **ESP32 桌面温湿度天气台**：它既能离线显示室内实时温度、湿度与气压，也能连上 2.4 GHz Wi-Fi 自动 NTP 对时、同步城市天气，还能经 **MQTT 接入 Home Assistant**，并且带一个按键切换页面（主时钟页 / 室内环境曲线 / 网络状态）。

#### 1. 硬件接线总表（以 ESP32-S3 或经典款为例，全部 3.3V 安全脚）

| 外设模块 | 信号脚 | ESP32 经典款 | ESP32-S3 (N8R8) | 电源与备注 |
| --- | --- | --- | --- | --- |
| 0.96" OLED (SSD1306) | `SDA` / `SCL` | `GPIO21` / `GPIO22` | `GPIO8` / `GPIO9` | 接 `3V3` 与 `GND`，先核对背面丝印。 |
| BME280 温湿度气压 | `SDA` / `SCL` | 与 OLED 共用 `21` / `22` | 与 OLED 共用 `8` / `9` | 地址 `0x76`/`0x77`，并联共享 I2C |
| 页面切换轻触按键 | `BTN` | `GPIO19` | `GPIO4` | 另一脚接 `GND`，启用内部上拉 |
| 状态心跳 LED | `LED` | `GPIO18` | `GPIO5` | 串 `330Ω` 限流电阻到 `GND` |
| 光敏自动亮度（可选） | `LDR` | `GPIO32`（ADC1） | `GPIO1`（ADC1） | 串联 `10kΩ` 分压，开 Wi-Fi 稳读 |

#### 2. 五模块软件架构（绝不写成一坨 500 行 `loop()`）

```text
desk_weather/
├── secrets.h / secrets.py      # Wi-Fi、MQTT 与天气 API Key（加入 .gitignore）
├── config.h  / config.py       # 引脚定义、刷新周期、I2C 地址
├── sensors                     # 封装 BME280 读取与异常容错（缓存上次合法值）
├── display_ui                  # 封装 OLED 多页面渲染（时钟/环境/状态）
└── net_sync                    # 封装 Wi-Fi 重连、NTP 对时、MQTT 上报与 LWT
```


#### 3. 双栈调度核心代码对比

**Arduino C++ 主控节拍骨架（非阻塞架构）：**

```cpp
unsigned long tUi = 0, tSensor = 0, tMqtt = 0, tNtp = 0;
float gTemp = 0, gHumi = 0, gPress = 0;
int gPage = 0;

void loop() {
  unsigned long now = millis();
  handleButtonNonBlocking();      // 随时响应翻页按键
  maintainWifiAndMqtt();          // 指数退避自动重连

  if (now - tSensor >= 2000) {    // 每 2 秒读传感器
    tSensor = now;
    readBmeSafe(gTemp, gHumi, gPress);
  }
  if (now - tUi >= 250) {         // 每 250 ms 刷新屏幕（4 FPS 省 CPU）
    tUi = now;
    renderPage(gPage, gTemp, gHumi, gPress);
  }
  if (now - tMqtt >= 30000) {     // 每 30 秒上报 MQTT（避免刷爆 HA 数据库）
    tMqtt = now;
    publishStateJson(gTemp, gHumi, gPress);
  }
  if (now - tNtp >= 3600000UL) {  // 每 1 小时校准一次网络时间
    tNtp = now;
    syncNtpTime();
  }
}
```


**MicroPython 主控协程骨架（`asyncio` 架构）：**

```python
import asyncio

state = {"temp": 0.0, "humi": 0.0, "press": 0.0, "page": 0}

async def task_sensor():
    while True:
        read_bme_into(state)
        await asyncio.sleep(2)

async def task_ui():
    while True:
        render_page(state)
        await asyncio.sleep_ms(250)

async def task_mqtt():
    while True:
        if ensure_wifi_and_mqtt():
            publish_json(state)
        await asyncio.sleep(30)

async def task_button():
    while True:
        if button_clicked():
            state["page"] = (state["page"] + 1) % 3
        await asyncio.sleep_ms(20)

async def main():
    await asyncio.gather(
        task_sensor(), task_ui(), task_mqtt(), task_button()
    )

asyncio.run(main())
```


**本课自检目标**：按上述模块化目录搭出桌面天气台，连续运行 **24 小时**不死机、不内存泄漏（定期串口记录 `freeHeap` / `gc.mem_free()` 确认保持平稳），拔掉路由器 3 分钟后重开能自动重连。

### 第 28 课 `【进阶精通】` 从 Arduino/MicroPython 平滑迁移至 ESP-IDF：什么时候该升档

个人原型和快速验证可继续使用 Arduino/MicroPython；涉及商业量产或求职嵌入式固件岗位时，应转向 **ESP-IDF**。

#### 1. 概念一一映射：你学的知识 80% 都能直接带过去

| 你的现有经验（Arduino / MicroPython） | ESP-IDF 原生对应概念 | 升档后多获得的“超能力” |
| --- | --- | --- |
| `setup()` + `loop()` / `main.py` | `app_main()`（本身就是 FreeRTOS 任务） | 精确掌控启动顺序与任务优先级 |
| `pinMode` / `digitalWrite` / `Pin()` | `driver/gpio.h`（`gpio_config` / `gpio_set_level`） | 原生中断服务、RTC IO 保持、驱动能力配置 |
| `Wire` / `SoftI2C` | `driver/i2c_master.h`（v5 新版驱动） | 异步 DMA 传输与更严谨的总线恢复机制 |
| `Serial.printf()` / `print()` | `ESP_LOGI(TAG, ...)` / `ESP_LOGE(...)` | 按模块分级开关日志（量产一键静音） |
| 固定预编译的板子设置 | `idf.py menuconfig`（`sdkconfig`） | 精细裁剪 Flash/RAM、调优 TLS 缓冲与功耗 |
| `ArduinoOTA` 基础更新 | `esp_https_ota` + 双区回滚 + **Secure Boot v2** | 签名防篡改、更新失败自动回滚不失败变砖 |
| `secrets.h` 明文文件 | **NVS Encryption + Flash Encryption** | 物理拆下 Flash 芯片也读不出密钥与固件。 |

#### 2. 三步迁移路径

1. **第 1 步（先换 PlatformIO）**：先用熟悉的代码迁移进 VS Code + PlatformIO，适应工程目录、`platformio.ini` 依赖锁和 `ESP_LOG` 日志风格。
2. **第 2 步（混合模式过渡）**：ESP-IDF 支持把 Arduino 作为一个“组件（component）”挂进来！先在 IDF 框架里写 `app_main()`，保留部分你暂时不想重写的第三方库，逐步把驱动替换为原生 IDF API。
3. **第 3 步（纯 ESP-IDF + 商业闭环）**：在 VS Code 安装官方 `ESP-IDF` 扩展（建议选 v5.x LTS 稳定版），直接衔接本平台另一门进阶课——**ESP32-S3/C6、ESP-IDF 与 LVGL 物联网产品固件实战**。

**本课自检目标**：能说清至少 3 个“商业量产必须迁移到 ESP-IDF”的硬理由（如安全启动/加密、精细 `sdkconfig` 裁剪、防回滚双区 OTA、官方组件版本锁）。

### 第 29 课 `【进阶精通】` 外壳 3D 打印尺寸留余与装配工艺：孔位公差与散热防松

3D 打印外壳最常见的返工原因是**公差过紧装不进去**或**Type-C 插头孔径过小**。

#### 1. 常用 FDM 3D 打印装配公差速查表（0.4 mm 喷嘴参考）

| 结构部位 | 推荐单边/整体留余 | 原因与注意事项 |
| --- | --- | --- |
| PCB 卡槽/内腔间隙 | 每边留 **0.3–0.5 mm** | FDM 打印内壁会轻微收缩且边缘有接缝 |
| M2 / M3 螺丝通孔 | 孔径加 **+0.2–0.3 mm**（如 M3 画 `3.3 mm`） | 防止螺丝硬拧撑裂层纹 |
| 热熔滚花铜螺母底孔 | 按螺母供应商规格表（常见 M3 约 `4.0–4.2 mm`） | 强烈推荐用热熔螺母，比塑料自攻丝耐用 10 倍 |
| Type-C 充电口开窗 | 至少 **11 mm × 6.5 mm**（而非仅仅接口铁壳尺寸） | **要留出数据线橡胶护套的宽度**，否则线插不到底 |
| 盖板卡扣/止口间隙 | 单边 **0.2–0.3 mm** | 太紧扣不上，太松哗啦响 |

#### 2. 温湿度设备外壳设计的“反常识陷阱”

**BME280 / DHT22 不要和 ESP32 芯片关在同一个密闭小盒子里！** ESP32 开着 Wi-Fi 工作时本身有 **0.4–0.8 W 发热**，如果把温湿度传感器紧挨着主控封死，测出来的温度会比真实室温**偏高 3–6°C**、湿度明显偏低。

- **标准解法**：在壳体内部加一块**隔热筋板**把主控仓与传感器仓隔开；在传感器旁边开 **上下对流百叶通风孔**，尽量放在靠近外壳底部或侧边进气口。
- **材质选择**：桌面室内摆件用 **PLA** 即可；放在阳台、车内或靠近发热电源的壳子，请改用耐温更高的 **PETG** 或 **ASA/ABS**（PLA 超过 55°C 会晒软变形）。

**本课自检目标**：学会使用便宜的**数显卡尺**（约 30–50 元）测量 OLED 有效显示区、安装孔距与 USB 插头护套尺寸，并在 CAD 草图中留足装配余量。

### 第 30 课 `【核心必学】` 创客教学、开源文档与仓库规范：让别人 10 分钟复刻你的作品

一个只存在你自己电脑桌面 `新建文件夹(3)/最终版_真的最终版` 里的好项目，价值只发挥了 20%；把它整理成一份别人顺着 `README.md` 就能 10 分钟复刻、零泄密的开源仓库，它既能帮你积攒技术影响力，也是**面试官最喜欢看的高含金量作品集**。

#### 1. 干净规范的开源硬件仓库结构

```text
esp32-desk-weather/
├── README.md                  # 项目成品图 + 功能亮点 + 接线表 + 3步烧录教程
├── .gitignore                 # 务必忽略 secrets.h / secrets.py / .pio / build
├── LICENSE                    # 明确开源协议（如 MIT）
├── docs/
│   ├── wiring.md              # 高清接线图、引脚对照表与安全提醒
│   └── bom.csv                # 物料清单、规格、参考单价与数量
├── enclosure/                 # 3D 打印 STL / STEP 源文件（注明打印参数）
└── firmware/
    ├── arduino/               #含 secrets.example.h 模板文件
    └── micropython/           #含 secrets.example.py 模板文件
```


#### 2. 发仓库前的“安全脱敏三查”

1. 查历史与当前文件：确认没有任何真实的 **Wi-Fi 密码、MQTT 密码、云服务器 IP/Token、天气 API Key**；
2. 如果曾经不小心把密码 commit 进 Git（哪怕后来删掉了），**Git 历史里依然查得到！** 必须立刻去路由器/云平台**重置该密码或吊销重建 API Key**；
3. 注明安全边界：如果项目涉及锂电池或电源改动，在 `README.md` 顶部醒目标出“3.3V 电平、保护板电池与强电隔离提醒”。

**本课自检目标**：为你的桌面天气台写出一份包含**“物料表 + 引脚表 + 3 步复刻指南 + 安全提示”**的简洁 `README.md` 初稿，并确认已加入 `.gitignore`。

### 第 31 课 `【进阶精通】` BOM 成本估算、小批量打样与物料替换清单

当你的作品被朋友、同事或社团看中，问你：“能不能帮我做 20 台？”——从“做 1 台原型”到“做 20 台小批量”，成本算法、采购风险和打样策略完全不同。这一课帮你算清硬件创客的**第一本商业账**。

#### 1. 桌面温湿度天气台 BOM 成本对比（1 台原型 vs 100 台估算）

| 物料类别 | 1 台创客零售价（约） | 100 台小批量参考价（约） | 降本与替换策略 |
| --- | --- | --- | --- |
| ESP32 开发板 → 裸模组（如 C3/S3-MINI） | 20–35 元 | 9–18 元 | 原型用开发板；批量画底板直接贴模组省去冗余串口芯片 |
| BME280 模块 → SHT40 / AHT20 | 18–28 元 | 3–8 元 | 若不需要气压，换 AHT20/SHT30/SHT40 成本骤降且精度好 |
| 0.96" OLED 模块（SSD1306） | 10–15 元 | 6–9 元 | 批量选裸屏 FPC 或批量排针模块 |
| 自绘 PCB 打样（2 层板，5–10 块） | 约 0–30 元（首单优惠） | 分摊约 1.5–3 元/片 | 优先按标准封装画，少用异形冷门器件 |
| 外壳（3D 打印 → 注塑/批量光固化） | 15–30 元 | 10–20 元 | < 200 台继续 3D 打印；> 1000 台再考虑开模具注塑 |
| 包装、USB 线、螺丝、人工测试 | 15–25 元 | 8–15 元 | 往往被新手漏算，**小批量人工焊接与烧录耗时很大！** |
| **合计参考单台成本** | **约 78–163 元** | **约 38–73 元** | 报价至少还要留出损耗率（3%–5%）与售后备件 |

#### 2. 小批量打样最容易踩的“三个隐形坑”

1. **只算元器件钱，没算测试夹具和烧录时间**：手动给 50 块板子逐一插线、按 BOOT 烧固件、测屏幕需要一整天；画板时提前留出 **标准排针/弹簧探针测试点（`TX/RX/IO0/EN/3V3/GND`）** 能把效率提升 5 倍。
2. **单一冷门传感器缺货**：画 BOM 时顺手记下“**可替代料（Second Source）**”，例如 `BME280 ↔ SHT30/AHT20`，封装或 I2C 库提前预留兼容位。
3. **忽视合规与认证**：只要打算对外销售无线电子产品，务必使用**已通过 SRRC（中国大陆）/ FCC / CE 等认证的标准屏蔽罩模组**，切勿自己瞎画射频电路无证售卖。

**本课自检目标**：为自己的一个项目列出一张含“主料 + 可替代料 + 零售估算 + 10% 损耗冗余”的简易 `bom.csv`。

### 第 32 课 `【求职考证】` 嵌入式创客与物联网岗位能力画像及面试 10 问

一路走完前面 31 课！无论你是想冲刺电子设计大赛、拿下高校物联网实验高分，还是求职**嵌入式软件实习生、IoT 硬件创客工程师、智能家居研发、STEM 机器人讲师**，下面这张能力图谱和 **10 道高频真实面试题** 都能帮你把所学转化为硬核表达力。

#### 1. 物联网与创客相关岗位能力对照表

| 目标岗位方向 | 核心看重能力 | 本课程最对口亮点 | 建议下一步补强 |
| --- | --- | --- | --- |
| 物联网/嵌入式实习与初级岗 | C 语言指针/结构体、I2C/SPI/UART、FreeRTOS、排查思维 | 双栈对照、非阻塞状态机、看门狗/Brownout、ESP-IDF 迁移 | 深入学习 ESP-IDF、LVGL、STM32 HAL 与示波器实操 |
| 智能家居/AIoT 创客研发 | MQTT、Home Assistant、BLE 配网、低功耗电池、结构外壳 | 天气台完整闭环、ESP-NOW 星型网、3D 公差、BOM 成本 | 补充 PCB 入门（立创 EDA）、Matter/Thread 与安全加密 |
| STEM/创客教育讲师 | 安全意识、双栈表达（Python + Arduino）、模块化拆解 | 3.3V/强电安全清单、离线查询工具、10 分钟复刻文档规范 | 准备 2–3 套 45 分钟可现场演示的趣味互动教案 |

#### 2. 嵌入式创客与物联网高频面试 10 问（先自己想，再点开参考答案）

<details><summary>第 1 问：为什么不能把 5V 传感器信号（如 HC-SR04 Echo）直接接到 ESP32 GPIO？有哪些安全解决办法？</summary>

ESP32 全系为 **3.3V 逻辑电平**，GPIO 绝对耐压上限约 3.6V；5V 直连会导致过压击穿保护二极管、发热甚至永久烧毁芯片。

常用两种安全方案：① **单向低速信号**用电阻分压（如 `10kΩ` 上臂 + `15kΩ/20kΩ` 下臂，将 5V 降到 `3.0V–3.33V`，同时高于约 2.48V 的高电平门槛）；② **双向总线（如 I2C）或高速信号**用双向逻辑电平转换模块（如 BSS138 类，HV 接 5V、LV 接 3.3V 并共地）。

</details>

<details><summary>第 2 问：ESP32 开启 Wi-Fi 后，为什么有些引脚的 ADC 模拟读数会报错或失真？怎么避开？</summary>

ESP32 经典款、S3、C3 的 **ADC2 外设与 Wi-Fi 射频硬件共享资源**，开启 Wi-Fi 时 ADC2 通道无法被用户稳定占用。

解决办法是模拟传感器**一律优先接在 ADC1 引脚上**（经典款 `GPIO32–39`、S3 `GPIO1–10`、C3 `GPIO0–4`），或者选用**全系仅 ADC1、无 ADC2 冲突的 ESP32-C6**。同时记得设置 11dB 衰减并使用原厂校准毫伏函数 + 滤波。

</details>

<details><summary>第 3 问：什么是 Strapping 启动脚？举两个最容易导致“插上传感器就开不了机”的典型例子。</summary>

Strapping 引脚是芯片上电/复位即刻被硬件采样以决定启动模式、Flash 供电电压或日志开关的特殊引脚。典型例子：① **ESP32 经典款 `GPIO12`（MTDI）**：外接带上拉电阻的模块会在上电时把它拉高，导致 Flash 电压误切至 1.8V，进而无法读取 3.3V Flash 启动失败；

② **ESP32-S3 `GPIO45`**：同样控制 `VDD_SPI` 电压，上电拉高会导致异常；此外 `GPIO0`（经典/S3）与 `GPIO9`（C3/C6）拉低会误进下载模式。

</details>

<details><summary>第 4 问：在单核或双核 MCU 上，为什么“多任务业务”要尽量避免使用 `delay()`？替代方案是什么？</summary>

`delay()` 是阻塞式空等，期间主循环无法扫描按键、维护 MQTT 心跳、响应网页请求或喂狗，严重时直接触发看门狗复位。替代方案：① Arduino 使用基于 **`millis()` 的非阻塞时间戳状态机**（配合无符号减法防溢出）；② MicroPython 使用 **`asyncio` 协程**；

③ 复杂业务在 ESP32 上结合 **FreeRTOS 多任务与队列**，用 `vTaskDelay()` 或阻塞等队列让出调度器。

</details>

<details><summary>第 5 问：板子一连接 Wi-Fi 或一转舵机就打印 `Brownout detector was triggered` 并重启，怎么定位与修复？</summary>

这是**硬件欠压检测触发复位**，根因是瞬时大电流（Wi-Fi 发射峰值 300–450 mA 或舵机启动/堵转 500–800 mA）经过细长 USB 线或小容量 LDO 产生过大压降，导致供电跌破安全阈值。

正确做法是**改善供电**（换短粗数据线、使用独立 5V/2A 电源供舵机且共地、在电源端就近并联大电容），**绝不能通过寄存器关闭 Brownout 报警器掩盖隐患**。

</details>

<details><summary>第 6 问：I2C、SPI、UART 三种总线的主要区别是什么？各自最常见的一个接线坑是什么？</summary>

- **I2C**：2 线（SDA/SCL），靠 7 位地址一拖多，速度 100–400 kHz；常见问题：**地址填错（如 0x76 vs 0x77）、电源反接或缺少上拉**。
- **SPI**：4 线起（MOSI/MISO/SCK/CS），靠片选一拖多，速度可达数十 MHz 推彩屏；常见问题： **`MOSI/MISO` 接反、线过长花屏、片选冲突**。
- **UART**：2 线（TX/RX），点对点异步通信；常见问题： **忘记 TX↔RX 交叉连接、两端未共地或波特率不一致**。

</details>

<details><summary>第 7 问：为什么同样是 1000 mAh 锂电池，按芯片手册算 Deep Sleep 只有 10 µA，实测开发板却能一星期就跑光？</summary>

因为**整板静态电流 ≠ 裸芯片电流**。普通创客开发板上常驻**电源指示 LED（1–3 mA）**、高静态漏电的 **AMS1117 线性稳压器（5–10 mA）**、以及 **USB 转串口芯片**。此外如果活跃时间过长（每次花 6 秒握手 Wi-Fi），平均功耗也会被活跃阶段拉高。

优化手段：换低静态电流 LDO（如 HT7333/ME6211）、拆/断开常亮 LED、用静态 IP 或 ESP-NOW 压缩活跃耗时、测电池电压改用 `100kΩ+100kΩ` 大阻值分压。

</details>

<details><summary>第 8 问：MQTT 中什么是 Retain（保留消息）和 LWT（遗嘱消息）？在 Home Assistant 里分别有什么用？</summary>

- **Retain（保留消息）**：Broker 会记住该主题最后一条消息，新设备或刚重启的 HA 一订阅就能立刻拿到最新状态/自动发现配置，不用干等下次上报。
- **LWT（Last Will and Testament 遗嘱消息）**：设备连接时预先向 Broker 注册一条“如果我意外断电掉线，请帮我发 `offline` 到 `availability` 主题”。这样 HA 能立刻显示设备“离线/不可用”，而不是一直显示断电前那个过期的温度。

</details>

<details><summary>第 9 问：用 ESP32 做物联网控制，如果涉及 220V 家电或敏感密码，你会如何做好安全边界？</summary>

- **强电安全**：绝不在裸露面包板直连市电；优先选用 3C 认证成品智能插座通过局域网协议联动；若为工业/合规项目，必须采用光耦隔离、保险丝、足够爬电距离与阻燃全绝缘外壳，断电操作。
- **信息安全**：Wi-Fi/MQTT/API Key 抽离至 `.gitignore` 排除的 `secrets` 文件；Broker 开启认证且不将明文 1883/80 端口裸露公网；量产升级到 ESP-IDF 后启用 TLS 证书校验、NVS/Flash 加密与 Secure Boot v2。

</details>

<details><summary>第 10 问：Arduino 和 MicroPython 很好用，为什么很多商业量产公司最终还是要求用 ESP-IDF？</summary>

四个核心工程原因：① **`sdkconfig` 精细可控**（按产品裁剪 Flash、内存、TLS 缓冲与功耗）；② **安全闭环完善**（Secure Boot v2、Flash 加密、防回滚双区 OTA 是原生一等公民）；③ **稳定与版本可复现**（组件锁 + 官方驱动 + 完整 Core Dump 调试）；

④ **实时性与代码保护**（无解释器/GC 停顿，原生二进制且双核 DMA/PSRAM 掌控力最强）。

创客阶段用 Arduino/MicroPython 验证思路，量产阶段平滑迁入 ESP-IDF 是性价比最高的双轨策略。

</details>

**本课自检目标**：合上参考答案，尝试用自己的话向朋友讲解上述任意 5 道面试题；每道题控制在 45–60 秒内，先讲结论，再补一个你亲手踩过的真实排查案例，表达力立刻高出同龄人一截。

## 阶段六：设备数据上云与业务系统闭环（第 33 课）

### 第 33 课 `【核心必学】` 核心实战：连接 Spring Boot 3.x 与 MySQL 8.x：ESP32 温湿度上报入库、查询与远程下发全链路

本课目标：把 ESP32 的温湿度、RSSI 和采样编号送到 Spring Boot，再由服务端写入 MySQL。最小闭环是 `ESP32 → HTTP POST JSON → Spring Boot 校验/鉴权 → MySQL`；需要多设备双向通信时，可把 MQTT 作为第二个入口，但两个入口必须复用同一套校验和入库逻辑。

#### 1. 架构选型：应用负责入库，ESP32 禁止直连 MySQL

| 路线 | 链路 | 适合场景 | 主要代价与边界 |
| --- | --- | --- | --- |
| HTTP POST 入门线 | ESP32 → `POST /api/v1/telemetry` → Spring Boot → MySQL | 低频分钟级采样、课堂联调、需要立即返回 201/400/401 | 设备要自己重试；服务端要限制频率和请求体大小 |
| MQTT 双入口线 | ESP32 → Mosquitto/EMQX（TLS）→ Spring Boot 订阅 → MySQL | 多设备、断网重连、远程命令与状态回报 | 要维护 Broker、设备身份/ACL、订阅幂等与积压 |
| 禁止的直连线 | ESP32 → MySQL `3306` | 仅存在于错误教程 | 数据库账号进固件、协议栈重、连接池被设备耗尽、3306 暴露即高危 |

请求链路：

```text
ESP32 温湿度节点
   │  HTTP POST JSON + X-Device-Token（局域网 8080）
   ▼
Spring Boot Controller ── SHA-256 常量时间比对 ──► JdbcTemplate 参数化 SQL
   │                                                   │
   └────────────── GET /latest?deviceId=desk-node-001 ─┘
                                                       ▼
                                             MySQL 8.x（只给应用侧访问）
```

**关键边界**：ESP32 与电脑不在同一台设备上，`API_BASE_URL` 必须写电脑的局域网 IP（如 `http://192.168.1.50:8080`）；`127.0.0.1`、`localhost` 只代表“当前这台设备自己”。MySQL 的 `3306` 只对本机或受信任应用私网开放，绝不映射公网。

#### 2. MySQL 8.x：建库、台账、遥测表与联合索引

以下 SQL 面向 MySQL 8.4 LTS（8.x 语法兼容，具体补丁以 [MySQL 8.4 官方手册](https://dev.mysql.com/doc/refman/8.4/en/) 为准）。先创建数据库和两个表；`token_hash` 只保存 Token 的 SHA-256 摘要，不保存明文 Token。

```sql
CREATE DATABASE IF NOT EXISTS iot_demo
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE iot_demo;

-- 设备台账：一台设备一行，token_hash 是 BINARY(32)
CREATE TABLE IF NOT EXISTS iot_device (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  device_id VARCHAR(64) NOT NULL,
  token_hash BINARY(32) NOT NULL,
  display_name VARCHAR(100) NOT NULL,
  enabled TINYINT(1) NOT NULL DEFAULT 1,
  created_at TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (id),
  UNIQUE KEY uk_device_id (device_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 遥测表：sample_id 让 HTTP 重试可幂等去重
CREATE TABLE IF NOT EXISTS iot_telemetry (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  device_id VARCHAR(64) NOT NULL,
  sample_id CHAR(36) NOT NULL,
  temp_c DECIMAL(6,2) NOT NULL,
  humidity DECIMAL(5,2) NOT NULL,
  rssi SMALLINT NOT NULL,
  reported_at TIMESTAMP(3) NOT NULL,
  received_at TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (id),
  UNIQUE KEY uk_device_sample (device_id, sample_id),
  KEY idx_device_time (device_id, reported_at),
  CONSTRAINT fk_telemetry_device FOREIGN KEY (device_id)
    REFERENCES iot_device (device_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
```

创建设备与最小权限账号（把两个占位符替换为你自己随机生成的值，命令不要提交到仓库）：

```sql
INSERT INTO iot_device (device_id, token_hash, display_name)
VALUES ('desk-node-001', UNHEX(SHA2('REPLACE_WITH_RANDOM_DEVICE_TOKEN', 256)), '书桌节点');

CREATE USER IF NOT EXISTS 'iot_app'@'127.0.0.1'
  IDENTIFIED BY 'REPLACE_WITH_STRONG_DB_PASSWORD';
GRANT SELECT, INSERT, UPDATE ON iot_demo.* TO 'iot_app'@'127.0.0.1';
```

`idx_device_time` 服务 `WHERE device_id=? ORDER BY reported_at DESC` 的最近记录查询；`uk_device_sample` 让设备重发同一 `sampleId` 时不重复插入。单表达到千万行或索引明显膨胀时，再评估按时间分区，或迁移到 TimescaleDB/TDengine；不要一开始就为几十条教学数据上时序集群。

#### 3. Spring Boot 3.x 骨架与外部化配置

以下骨架使用 JDK 21 LTS 与 Spring Boot 3.5.16（3.x 示例基线；若 [spring.io](https://spring.io/projects/spring-boot) 已发布更新的 3.x 补丁或 4.x 版本，以官方版本说明和迁移指南为准，不要凭旧博客改版本号）。如果只需 HTTP 单入口，不装 MQTT 依赖也能跑通。

```xml
<!-- pom.xml 的核心片段 -->
<parent>
  <groupId>org.springframework.boot</groupId>
  <artifactId>spring-boot-starter-parent</artifactId>
  <version>3.5.16</version>
</parent>
<properties><java.version>21</java.version></properties>
<dependencies>
  <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-web</artifactId></dependency>
  <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-validation</artifactId></dependency>
  <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-jdbc</artifactId></dependency>
  <dependency><groupId>com.mysql</groupId><artifactId>mysql-connector-j</artifactId><scope>runtime</scope></dependency>
  <!-- 可选：MQTT 双入口时再加 spring-boot-starter-integration 与 spring-integration-mqtt -->
</dependencies>
```

`src/main/resources/application.yml` 只引用环境变量，数据库密码和 Token 不进仓库：

```yaml
server:
  port: 8080
spring:
  datasource:
    url: ${DB_URL}
    username: ${DB_USER}
    password: ${DB_PASSWORD}
    hikari:
      maximum-pool-size: 10
      connection-timeout: 3000
  jackson:
    time-zone: UTC
```

`DB_URL` 示例（仅 Spring Boot 连本机 MySQL 时使用 `127.0.0.1:3306`；ESP32 不填这个地址）：

```text
jdbc:mysql://127.0.0.1:3306/iot_demo?useUnicode=true&characterEncoding=utf8&connectionTimeZone=UTC&forceConnectionTimeZoneToSession=true
```

#### 4. Spring Boot 完整核心类：校验、常量时间 Token、参数化入库

目录建议：`src/main/java/com/example/iot/` 下放 `IotApplication`、`TelemetryRequest`、`TelemetryRepository`、`TelemetryController`。入口类只需：

```java
@SpringBootApplication
public class IotApplication {
  public static void main(String[] args) {
    SpringApplication.run(IotApplication.class, args);
  }
}
```

`TelemetryRequest.java`：使用 `record` 和 Bean Validation，限制字段长度、范围和类型：

```java
package com.example.iot;

import jakarta.validation.constraints.*;
import java.math.BigDecimal;

public record TelemetryRequest(
  @NotBlank @Size(max = 64) String deviceId,
  @NotBlank @Size(max = 36) String sampleId,
  @NotNull @DecimalMin("-40.0") @DecimalMax("85.0") BigDecimal tempC,
  @NotNull @DecimalMin("0.0") @DecimalMax("100.0") BigDecimal humidity,
  @NotNull @Min(-127) @Max(20) Integer rssi
) {}
```

`TelemetryRepository.java`：所有值都用 `?` 绑定，禁止把 `deviceId` 或数字拼进 SQL；`sampleId` 唯一键让重试不重复入库：

```java
package com.example.iot;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;
import java.math.BigDecimal;
import java.sql.Timestamp;
import java.time.Instant;
import java.util.List;
import java.util.Optional;

@Repository
public class TelemetryRepository {
  private static final String INSERT_SQL = """
      INSERT INTO iot_telemetry
        (device_id, sample_id, temp_c, humidity, rssi, reported_at)
      VALUES (?, ?, ?, ?, ?, ?)
      ON DUPLICATE KEY UPDATE id = id
      """;
  private static final String LATEST_SQL = """
      SELECT id, device_id, sample_id, temp_c, humidity, rssi, reported_at
      FROM iot_telemetry WHERE device_id = ?
      ORDER BY reported_at DESC LIMIT ?
      """;
  private final JdbcTemplate jdbc;
  public TelemetryRepository(JdbcTemplate jdbc) { this.jdbc = jdbc; }

  public Optional<byte[]> findTokenHash(String deviceId) {
    return jdbc.query(
      "SELECT token_hash FROM iot_device WHERE device_id = ? AND enabled = 1",
      rs -> rs.next() ? Optional.ofNullable(rs.getBytes("token_hash")) : Optional.empty(),
      deviceId
    );
  }

  public void insert(String deviceId, TelemetryRequest r, Instant reportedAt) {
    jdbc.update(
      INSERT_SQL,
      deviceId, r.sampleId(), r.tempC(), r.humidity(), r.rssi(),
      Timestamp.from(reportedAt)
    );
  }

  public List<TelemetryRow> findLatest(String deviceId, int limit) {
    return jdbc.query(
      LATEST_SQL,
      (rs, rowNum) -> new TelemetryRow(
        rs.getLong("id"), rs.getString("device_id"), rs.getString("sample_id"),
        rs.getBigDecimal("temp_c"), rs.getBigDecimal("humidity"),
        rs.getInt("rssi"), rs.getTimestamp("reported_at").toInstant()
      ),
      deviceId, limit
    );
  }

  public record TelemetryRow(long id, String deviceId, String sampleId,
      BigDecimal tempC, BigDecimal humidity, int rssi, Instant reportedAt) {}
}
```

`TelemetryController.java`：`X-Device-Token` 先做 SHA-256，再用 `MessageDigest.isEqual()` 做常量时间比较；`@Valid` 负责 400，Token 不匹配统一 401。服务端用 `Instant.now()` 记录 `reported_at`，不信任设备本地时钟：

```java
package com.example.iot;

import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import org.springframework.http.HttpStatus;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Instant;
import java.util.List;
import java.util.Map;

@Validated
@RestController
@RequestMapping("/api/v1/telemetry")
public class TelemetryController {
  private final TelemetryRepository repository;
  public TelemetryController(TelemetryRepository repository) { this.repository = repository; }

  @PostMapping
  @ResponseStatus(HttpStatus.CREATED)
  public Map<String, Object> ingest(
      @RequestHeader("X-Device-Token") String token,
      @Valid @RequestBody TelemetryRequest request) {
    byte[] expected = repository.findTokenHash(request.deviceId())
      .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED));
    if (!MessageDigest.isEqual(expected, sha256(token))) {
      throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "bad device token");
    }
    Instant now = Instant.now();
    repository.insert(request.deviceId(), request, now);
    return Map.of("ok", true, "reportedAt", now.toString());
  }

  @GetMapping("/latest")
  public List<TelemetryRepository.TelemetryRow> latest(
      @RequestParam String deviceId,
      @RequestParam(defaultValue = "5") @Min(1) @Max(100) int limit) {
    return repository.findLatest(deviceId, limit);
  }

  private static byte[] sha256(String value) {
    try {
      return MessageDigest.getInstance("SHA-256")
        .digest(value.getBytes(StandardCharsets.UTF_8));
    } catch (NoSuchAlgorithmException e) {
      throw new IllegalStateException("SHA-256 unavailable", e);
    }
  }
}
```

`uk_device_sample` 只保证“同一个 `sampleId` 重试时不重复入库”，不等于抵御主动重放。生产环境还要给请求加时间窗、Nonce/HMAC 或 mTLS，并在网关按设备限流；`GET /latest` 也应对管理用户鉴权，不能直接暴露到公网。

**可选 MQTT 第二入口**：如果 Mosquitto 已用 TLS、用户名和每设备 ACL 限制 `iot/<deviceId>/telemetry`，可把消息交给下面的服务复用 `TelemetryRepository.insert()`；不要跳过字段校验，也不要把 HTTP 的 Token 混进 MQTT 回调。Topic 中的设备号必须与负载 `deviceId` 一致。

```java
@Service
public class MqttIngestService {
  private final TelemetryRepository repo;
  private final com.fasterxml.jackson.databind.ObjectMapper json;
  private final jakarta.validation.Validator validator;
  public MqttIngestService(TelemetryRepository repo,
      com.fasterxml.jackson.databind.ObjectMapper json, jakarta.validation.Validator validator) {
    this.repo = repo; this.json = json; this.validator = validator;
  }
  public void onMessage(String topic, String payload) throws Exception {
    String[] p = topic.split("/");
    TelemetryRequest request = json.readValue(payload, TelemetryRequest.class);
    if (p.length != 3 || !"iot".equals(p[0]) || !"telemetry".equals(p[2])
        || !p[1].equals(request.deviceId())) throw new IllegalArgumentException("topic mismatch");
    if (!validator.validate(request).isEmpty()) throw new IllegalArgumentException("invalid payload");
    repo.insert(request.deviceId(), request, java.time.Instant.now());
  }
}
```

#### Lv1｜零基础最小版（10 分钟跑通）

做什么：保留本课已给出的完整 Spring Boot 与 ESP32 示例，先把 Arduino 最小上报链路跑通：DHT22 采样、随机 `sampleId`、`X-Device-Token`、超时与指数退避，确认 `201` 入库后再扩展。

#### 5. ESP32 Arduino 客户端：采样、Token 与局域网 HTTP POST

把下面的 `secrets.h` 放在项目本机并加入 `.gitignore`；`API_BASE_URL` 是电脑的局域网 IP，不是 `127.0.0.1`。示例使用 DHT22 接 `GPIO4`，运行前按第 11 课确认引脚安全并接 10kΩ 上拉（模块自带则核对丝印）。

```cpp
// secrets.example.h：复制为 secrets.h 后填写；不要把 secrets.h 提交到 Git
#pragma once
#define WIFI_SSID "REPLACE_WIFI_SSID"
#define WIFI_PASSWORD "REPLACE_WIFI_PASSWORD"
#define API_BASE_URL "http://192.168.1.50:8080"
#define DEVICE_ID "desk-node-001"
#define DEVICE_TOKEN "REPLACE_WITH_RANDOM_DEVICE_TOKEN"
```

```cpp
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <DHT.h>
#include <esp_system.h>
#include "secrets.h"

constexpr uint8_t DHT_PIN = 4;
DHT dht(DHT_PIN, DHT22);
uint32_t nextSampleMs = 0;
uint32_t backoffMs = 10000;

void postTelemetry() {
  // 采样失败直接返回，避免把 NaN 写入数据库
  const float temp = dht.readTemperature();
  const float hum = dht.readHumidity();
  if (isnan(temp) || isnan(hum)) { Serial.println("DHT read failed"); return; }
  char sampleId[40];
  snprintf(sampleId, sizeof(sampleId), "%08lx-%08lx",
           (unsigned long)millis(), (unsigned long)esp_random());
  JsonDocument doc;
  doc["deviceId"] = DEVICE_ID;
  doc["sampleId"] = sampleId;
  doc["tempC"] = temp;
  doc["humidity"] = hum;
  doc["rssi"] = WiFi.RSSI();
  String body;
  serializeJson(doc, body);

  HTTPClient http;
  // 显式设置连接与读取超时，防止弱网把主循环卡死
  http.setConnectTimeout(2500);
  http.setTimeout(3500);
  http.begin(String(API_BASE_URL) + "/api/v1/telemetry");
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-Device-Token", DEVICE_TOKEN);
  const int code = http.POST(body);
  if (code == 201) {
    backoffMs = 10000;
    Serial.println("HTTP 201 saved");
  } else {
    backoffMs = min(backoffMs * 2, 60000UL);
    Serial.printf("HTTP %d retry in %lu ms\n", code, (unsigned long)backoffMs);
  }
  http.end();
}

void setup() {
  Serial.begin(115200);
  dht.begin();
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) return;
  if ((int32_t)(millis() - nextSampleMs) < 0) return;
  postTelemetry();
  nextSampleMs = millis() + backoffMs;
}
```

成功串口输出 `HTTP 201 saved`；失败时输出 `HTTP 400/401/-1` 并按 10s→20s→40s→60s 退避。`401` 先核对 `DEVICE_TOKEN` 与数据库摘要，`400` 核对字段名/类型/范围，`-1` 先查电脑局域网 IP、防火墙和 Spring Boot 是否启动。生产环境把 `HTTPClient` 改为 HTTPS 并校验根证书；本课 HTTP 只用于同一局域网调试。

预期输出：串口出现 `HTTP 201 saved`；服务端返回 `{"ok":true,"reportedAt":"..."}`；执行 `SELECT device_id, sample_id, temp_c FROM iot_telemetry ORDER BY id DESC LIMIT 1;` 能看到同一 `sampleId`。

故意改错：把 `X-Device-Token` 改成错误值，串口报 `HTTP 401 retry in 20000 ms`。原因是常量时间比较未通过；修法是从本机 `secrets.h` 重新生成并填入正确 Token，同时确认数据库里保存的是该 Token 的 SHA-256 摘要，而不是把 Token 写进表。

#### Lv2｜进阶升级（正规大厂分层结构）

```text
esp32-telemetry-stack/
├── firmware/       # 采样、Token、超时与退避重试
├── backend/        # controller / service / repository / dto
├── sql/            # 建表、唯一索引与只读账号脚本
├── deploy/         # 内网 compose 与环境变量模板
├── ops/            # 日志脱敏、健康检查与备份恢复
├── tests/          # curl 契约、重放与断网用例
└── docs/           # 接口契约、点表与回滚手册
```

分层职责：Controller 只做鉴权与状态码，Service 管重放和限流，Repository 独占参数化 SQL；ESP32 固件只负责采样和可靠投递，绝不携带数据库账号。

关键增量：在服务端给每个设备增加“时间窗 + 最近 sampleId”防重放守卫，避免唯一键之外的主动重放把库写脏。

```java
package com.example.iot;

import java.time.Duration;
import java.time.Instant;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashMap;
import java.util.Map;

public final class ReplayGuard {
  private record Seen(String id, Instant at) {}
  private final Duration window;
  private final Map<String, Deque<Seen>> seen = new HashMap<>();

  public ReplayGuard(Duration window) {
    this.window = window;
  }

  public boolean accept(String deviceId, String sampleId, Instant now) {
    Deque<Seen> queue = seen.computeIfAbsent(deviceId, key -> new ArrayDeque<>());
    Instant cutoff = now.minus(window);
    // 清理时间窗外的记录，防止内存随运行时间无限增长
    while (!queue.isEmpty() && queue.peekFirst().at().isBefore(cutoff)) {
      queue.removeFirst();
    }
    // 同一设备窗口内重复 sampleId 视为重放，拒绝再次入库
    for (Seen item : queue) {
      if (item.id().equals(sampleId)) return false;
    }
    queue.addLast(new Seen(sampleId, now));
    return true;
  }
}
```

预期输出：同一 `deviceId + sampleId` 在 5 分钟窗口内第二次调用返回 `false`，超过窗口后可重新接受；若把 `window` 设为负数，`cutoff` 会晚于当前时间并把所有记录清空，修法是在构造器校验 `window` 必须为正数。

#### 6. 端到端联调：先 curl，后上电 ESP32，最后查 SQL

1. 在 Windows 管理员 PowerShell 只对专用网络放行 8080（不要开放 3306）：`New-NetFirewallRule -DisplayName "ZeroToJobHub IoT 8080" -Direction Inbound -Protocol TCP -LocalPort 8080 -Profile Private -RemoteAddress LocalSubnet -Action Allow`。
2. 启动 Spring Boot（JDK 21，数据库密码用本地输入，不写入脚本）：

```powershell
$env:DB_URL = "jdbc:mysql://127.0.0.1:3306/iot_demo?useUnicode=true&characterEncoding=utf8&connectionTimeZone=UTC&forceConnectionTimeZoneToSession=true"
$env:DB_USER = "iot_app"
$env:DB_PASSWORD = Read-Host "DB_PASSWORD"
.\mvnw.cmd spring-boot:run
```

3. 另开 PowerShell，先用 `curl.exe` 本机验证接口（Token 从环境变量读，避免留在命令历史）：

```powershell
$env:IOT_DEVICE_TOKEN = Read-Host "X-Device-Token"
curl.exe -i -X POST http://127.0.0.1:8080/api/v1/telemetry `
  -H "Content-Type: application/json" `
  -H "X-Device-Token: $env:IOT_DEVICE_TOKEN" `
  -d '{"deviceId":"desk-node-001","sampleId":"curl-001","tempC":25.4,"humidity":56.0,"rssi":-58}'
```

预期首行 `HTTP/1.1 201`，正文含 `"ok":true`。再查一条：

```powershell
curl.exe "http://127.0.0.1:8080/api/v1/telemetry/latest?deviceId=desk-node-001"
mysql -u iot_app -p iot_demo -e "SELECT id, device_id, sample_id, temp_c, humidity, rssi, reported_at FROM iot_telemetry ORDER BY id DESC LIMIT 5;"
```

4. 把 `secrets.h` 的 `API_BASE_URL` 改成电脑局域网地址，烧录 ESP32 并串口观察 `HTTP 201 saved`，再执行第 3 步 SQL，确认 `device_id=desk-node-001` 的新行与串口采样时间连续。
5. 远程下发扩展：由 Spring Boot 查询设备台账后，通过 MQTT `home/office/desk_node/cmd` 下发命令，设备执行后回 `home/office/desk_node/status`；命令主题不 Retain，Broker 只开 TLS/认证/ACL，不把 1883 或 3306 暴露公网。

#### 7. 新手必踩的 7 个坑

| 现象 | 根因 | 正确做法 |
| --- | --- | --- |
| `Connection refused` | ESP32 填了 `localhost`；或 Spring Boot 没启动、Windows 防火墙拦了 8080 | ESP32 填电脑局域网 IP；确认服务监听 8080，仅专用网络放行 LocalSubnet |
| `401` | `X-Device-Token` 拼错、Token 与数据库摘要不一致、`deviceId` 不匹配 | 从本机 `secrets.h` 重取 Token；核对请求头名与台账行，日志只打状态码 |
| `400` | JSON 字段名、类型、小数范围不符合 `TelemetryRequest` | 对照 `tempC/humidity/rssi` 字段与 DTO 注解，先 curl 最小 JSON |
| 中文乱码 | 表/连接字符集不是 `utf8mb4`，或终端编码不一致 | 建表用 `utf8mb4`，连接串加 `characterEncoding=utf8`；接口响应不做终端硬转码 |
| 时间差 8 小时 | 设备本地时间、MySQL 会话时区与 Java `Instant` 混用 | 数据库与 Spring 统一 UTC；界面再按 Asia/Shanghai 显示，别把本地字符串写进时间列 |
| 高频上报撑爆 MySQL | 1 秒级写入、单行提交、索引随数据膨胀 | 先限频与批量，按分钟采样；需要多设备时走 MQTT 缓冲或时序库，定期归档 |
| 公网被扫库/被伪造上报 | 裸露 3306/1883、弱 Token、无限流、明文 HTTP 上公网 | 3306 只对应用私网；远程用反向代理 TLS、强随机 Token、HMAC/mTLS、限流与最小权限账号 |

**配套可运行工程骨架**：直接查看仓库内的 [`projects/esp32-springboot-mysql-starter/`](../../projects/esp32-springboot-mysql-starter/README.md)（含 MySQL `schema.sql`、Spring Boot 3.5.16 后端、`secrets.h.example` 与 Arduino-ESP32 上报客户端）。

**双向扩展与延伸**：HTTP 入口适合先跑通，MQTT 入口用于多设备和远程命令；远程命令必须有设备身份、防重放与审计。系统学习 Spring Boot 看 [Spring Boot 从零到求职](../springboot-zero-to-job/SpringBoot从零到求职完整教程.html)，SQL、索引与事务看 [MySQL 零基础到精通](../mysql-zero-to-job/MySQL零基础到精通完整教程.html)。

**本课自检目标**：完成一次 `curl` 201 入库、一次 `SELECT` 查到同一 `sampleId`、一次 ESP32 串口 `HTTP 201 saved`；故意填错 Token 应看到 401，故意填 `127.0.0.1` 应能从串口日志定位到网络不可达。

#### Lv3｜准上线加固（Production Readiness Gate）

- 配置与密钥：Wi-Fi、Token、数据库口令全部放未提交的 `secrets.h`、`.env` 或密钥管理；仓库只提交 `secrets.h.example`、`.env.example` 与 `.gitignore`。
- 网络边界：MySQL `3306` 只监听应用私网/容器网络，公网入口只暴露反向代理 HTTPS；ESP32 与服务器在同一受控局域网或经 VPN/TLS 网关接入，禁止裸露数据库与 MQTT 端口。
- 鉴权与防重放：服务端只存 Token 哈希并用常量时间比较，叠加时间窗、sampleId 去重与按设备限流；日志严禁打印 Token、Wi-Fi 密码或完整请求头。
- 可观测性：结构化日志带 `request_id`、`device_id`、状态码与延迟；提供 `/actuator/health` 或等价 `/healthz`，对 401/400/5xx 分维度告警并脱敏。
- 数据与权限：SQL 100% 使用 `?` 参数绑定，唯一键兜底幂等，应用账号只授予目标库最小权限；上线前演练建表迁移、备份和回滚，禁止用 root 连接生产。
- 硬件与发布：ESP32 启用看门狗、掉电检测和 3.3V 传感器限压；固件签名/OTA 可回滚，CI 跑 curl 契约与断网重试用例，灰度发布并在异常时回退上一版本。

可测验收：① 同一 `sampleId` 并发重试 10 次只入库 1 条，错误 Token 返回 401；② 断开 Spring Boot 后 ESP32 按退避重试，恢复后 60 秒内补传成功且无重复记录。
简历写法：打通 ESP32 → Spring Boot 3 → MySQL 8 遥测链路，实现 Token 哈希鉴权与重放门禁，5 分钟窗口内重放拦截率 100%、断网恢复补传率 100%。

## 附录 A：ESP32 四大系列常用安全引脚与外设速查表

> 注：不同厂商开发板丝印和板载 LED/PSRAM 型号略有差异，接线前请结合具体开发板原理图及第 1 课离线实验室核对。

| 功能用途 | ESP32 经典款 | ESP32-S3 (N8R8/N16R8) | ESP32-C3 | ESP32-C6 |
| --- | --- | --- | --- | --- |
| 首选通用安全脚 | `16, 17, 18, 19, 21, 22, 23, 32, 33` | `1–10, 21, 38–42, 47–48` | `0, 1, 3, 4, 6, 7, 10` | `0–7, 10, 11, 14, 18–23` |
| 推荐 I2C (`SDA`/`SCL`) | `21` / `22` | `8` / `9` | `6` / `7`（或 `4`/`5`） | `4` / `5`（或 `6`/`7`） |
| 推荐 SPI (`SCK/MISO/MOSI/CS`) | `18 / 19 / 23 / 5(慎)` 或 `16` | `12 / 13 / 11 / 10` | `4 / 5 / 6 / 7` | `19 / 20 / 18 / 14` |
| Wi-Fi 开启下安全 ADC1 | `32, 33, 34, 35, 36, 39` | `1–10` | `0–4` | **`0–6`（无 ADC2 冲突）** |
| 高危 Strapping 启动脚 | `0, 2, 5, 12(电压!), 15` | `0, 3, 45(电压!), 46` | `2, 8, 9` | `8, 9, 15` |
| 内部 Flash/PSRAM/USB 禁碰 | `6–11`（Flash） | `26–32`, `35–37`(R8), `19–20`(USB) | `12–17`, `18–19`(USB) | `24–30`, `12–13`(USB) |
| 仅输入无上拉脚 | `34, 35, 36, 39` | 无 | 无 | 无 |
| 原生蓝牙制式 | 经典蓝牙 + BLE 4.2 | 仅 BLE 5.0 | 仅 BLE 5.0 | BLE 5.3 + Thread/Zigbee |

### 附录：速查表与自查清单（合并）

#### 附录 B：高频故障症状 → 根因 → 排查动作急救表

| 故障症状 | 最可能根因 | 立即执行的排查动作 |
| --- | --- | --- |
| 插上电脑设备管理器完全没新串口 | 用了纯充电线，或未装 CH340/CP2102 驱动 | 换短粗数据线；查板载串口芯片丝印并装对应驱动 |
| 上传报错 `Wrong boot mode detected` | 未进入下载模式或 Strapping 脚被外设拉偏 | 按住 `BOOT` 点按 `RST` 再松开；先拔掉 `GPIO0/2/9/12` 外设 |
| 上传报错 `PermissionError / Port busy` | 串口被 Thonny / IDE / Monitor 占着 | 关掉另一个软件的串口监视窗口后再上传 |
| S3/C3/C6 烧完代码串口一个字都不打印 | 原生 USB 未打开启动 CDC 输出 | Arduino IDE 打开 `USB CDC On Boot: Enabled` 并重烧 |
| 上电就刷 `Brownout detector was triggered` | 供电跌压（细线、劣质口、舵机直插 `3V3`） | 换粗线与 5V/2A 电源；大电流负载独立供电且共地 |
| I2C 扫描输出为空 `[]` | 电源/地反接、SDA/SCL 接反、杜邦线断芯 | 断电测通断；核对模块背面丝印；用短线单独测一个模块 |
| OLED 点亮了但全黑无字 | 地址错（`0x3C` vs `0x3D`）或驱动芯片不同（SSD1306 vs SH1106） | 先跑 I2C 扫描确认地址；1.3 寸屏多为 SH1106 需换驱动 |
| DHT22 频繁读出 `NaN` 或 `ETIMEDOUT` | 读取间隔 < 2 秒、缺上拉电阻、误接了 Strapping 脚 | 间隔拉长到 ≥ 2 秒；确认带 4.7k–10kΩ 上拉；换安全脚 |
| 舵机疯狂抖动或一转就重启 | 未共地、或直接从 ESP32 取电 | 舵机接独立 5V 电源，**GND 与 ESP32 务必相连** |
| Wi-Fi 死活连不上路由器 | 连到了 5 GHz 频段，或路由器双频合一兼容差 | 确认热点是 **2.4 GHz**；检查 `secrets` 密码前后无多余空格 |
| 开 Wi-Fi 后光敏/电位器读数突变报错 | 接到了 ADC2 引脚 | 迁移到附录 A 中的 **ADC1 引脚** |
| BME280 读不到湿度（永远 0%） | 买成了外形极像的 **BMP280**（无湿度传感器） | 检查芯片封装丝印，重新选购正牌 BME280 或 SHT30/40 |
| 运行几小时后报 `MemoryError` 或卡死 | MicroPython 未关 HTTP 响应/Arduino 滥用 `String` 碎片 | 及时 `res.close()` + `gc.collect()`；C++ 改用定长 `char[]` + `snprintf` |

#### 附录 C：Arduino / PlatformIO / MicroPython 常用库、工具与进阶路线

| 分类 | 工具 / 推荐库名称 | 对应生态 | 用途与选型备注 |
| --- | --- | --- | --- |
| IDE 与编辑器 | Arduino IDE 2.x | Arduino | 新手第一站，界面直觉 |
| 工程化开发 | VS Code + PlatformIO | Arduino / ESP-IDF | 强烈推荐中大型项目，依赖锁 `platformio.ini` |
| Python 编辑器 | Thonny | MicroPython | 极简一键烧固件与管理板载文件 |
| 传感器库 | `Adafruit BME280` / `Sensirion SHT4x` | Arduino | 稳定好用的温湿度气压驱动 |
| 屏幕图形库 | `Adafruit SSD1306` / `U8g2` / `TFT_eSPI` / `LVGL` | Arduino | 单色 OLED 推 `U8g2`（自带中文字库），彩屏推 `LVGL` |
| JSON 与配置 | `ArduinoJson` v7 / 内置 `json` | 双栈 | 物联网数据解析标配 |
| 网络与智能家居 | `PubSubClient` / `WiFiManager` / `NimBLE-Arduino` | Arduino | MQTT、热点配网、轻量低内存 BLE |
| 调试与抓包工具 | `MQTTX`、`nRF Connect`、`PulseView (sigrok)` | 跨平台 | 电脑调 MQTT、手机调 BLE、逻辑分析仪解码波形 |
| 进阶与 PCB | `ESP-IDF v5.x` + 立创 EDA | 官方/国产 | 商业产品固件开发与免费打样画板闭环 |

**推荐三条 90 天进阶学习路线：**

- **路线 1（智能家居玩家）**：本课程 → Home Assistant 进阶自动化 → ESPHome 零代码速配多节点 → 立创 EDA 画一块自己家的 86 盒传感面板。
- **路线 2（嵌入式求职工程师）**：本课程 → **ESP32-S3/C6、ESP-IDF 与 LVGL 物联网产品固件实战** → FreeRTOS 原理与示波器抓波形 → 投递嵌入式软件/IoT 实习与初级岗。
- **路线 3（创客教育与开源博主）**：本课程 → 打磨 3 个带 3D 打印外壳的桌面作品 → 撰写带接线图与 BOM 的开源仓库 → 输出短视频与图文教学复盘。

---

#### R3 定向补强 · esp32-arduino-micropython-zero-to-master-course

##### 反适用边界：什么时候不要用
照明校验和裸机实时控制不必为了 Wi-Fi 上 MicroPython；有硬实时截止要求、严格唤醒微秒数或成熟大型 SDK 时改用 ESP-IDF/C++ 并做功耗验证。Arduino 的便利封装不会自动带来确定性，`delay` 与无界字符串会阻塞网络和堆。不要用 GPIO 直接给 5V/感性负载供电，也不要把 3.3V ADC 接到更高电压；复位后 GPIO 会有短暂状态，未完成要求时继电器可能抖一下。进入深睡后，外接传感器供电与上拉可能持续漏电；仅让固件 `sleep` 不等于整板低功耗。不要依赖 Wi-Fi 恰好连上才本地报警，按键与保护应在离线时可用。

## 工程要点与常用工具

### 核心工程要点

1. **先量后插，先扫后写**：新接一块板子先拿万用表蜂鸣档测 5 秒短路；新接一个 I2C 模块先核对背面 `VCC/GND` 丝印并跑 10 行扫描代码。这两步能省掉你玩硬件头一年里 90% 的崩溃和浪费。
2. **永远把“3.3V、共地、独立供电”当肌肉记忆**：5V 信号先分压，大电流负载（舵机、电机、长灯带）分开供电但地线一定牵手；绝对不要凭感觉把陌生传感器往 ESP32 上硬怼。
3. **220V 交给出厂认证产品，锂电池必须带保护板**：初学者玩智能家居控市电，买个 3C 认证智能插座又安全又省事；电池项目不省保护板那几块钱，严防反接与短路。
4. **能用非阻塞绝不用 `delay()`，能抽 `secrets` 绝不写死密码**：哪怕是个小玩具，养成“无阻塞节拍 + `.gitignore` 密钥隔离”的习惯，以后接大项目几乎零重构成本。
5. **一次只改一个变量**：接了三个传感器同时不工作，别急着怀疑人生——拔掉两个，一个一个上电验证，用二分法永远能在 5 分钟内抓到真凶。

### 随身工具箱

| 装备/文件 | 为什么每次开工都离不了它 | 建议放置位置 |
| --- | --- | --- |
| 数字万用表（带蜂鸣档） | 通电前查短路、通电后量 3.3V 稳不稳、分辨未知阻值色环电阻 | 桌面右手边第一格 |
| 短粗带数据脚的 USB-C 线 × 2 | 彻底告别“找不到端口”和“莫名 Brownout 重启” | 贴一张标签写“数据线” |
| 24MHz 8 通道 USB 逻辑分析仪 + PulseView | 几十块钱抓 I2C/SPI/UART 协议波形，排障速度提升 10 倍 | 创客工具盒常备 |
| 数显卡尺 | 画 3D 打印外壳量 OLED 开窗、孔距与插头护套尺寸 | 抽屉常备 |
| 个人“黄金引脚便签” | 记录常用开发板安全脚、默认 I2C 与 ADC1，再也不重复踩 Strapping 雷 | 贴在显示器边框 |
| 第 1 课离线实验室（`esp32_maker_lab`） | 查引脚、算限流/分压/续航、通电前 12 项自查打勾 | 浏览器收藏夹 / 课程首页 |

### 常见故障复盘

<details><summary>复盘 1：“我只是想接个 5V 超声波测距，怎么 ESP32 一分钟就烫得能煎鸡蛋了？”</summary>

**现场还原**：新手直接把 5V HC-SR04 的 `Echo` 引脚连到了 ESP32 的 `GPIO26`，通电几秒后主控发烫、串口断开且芯片永久损坏。

**根因剖析**：5V 脉冲直接倒灌进了只耐受 3.6V 的 GPIO 保护二极管，引发大电流过压击穿。

**防再发铁律**：每次拿到新模块，先问自己三个字：**“几伏逻辑？”** 凡是标注 5V 的传感器，输出脚进 ESP32 前必须经过 `10kΩ + 15kΩ/20kΩ` 电阻分压或电平转换板，并用万用表先测出分压点确实 ≤ 3.3V 再插进开发板。

</details>

<details><summary>复盘 2：“我的桌面天气台放在盒子里跑了一晚，为什么显示室温 31°C，旁边水银温度计明明才 25°C？”</summary>

**现场还原**：为了追求外观迷你，创客把 ESP32 开发板和 BME280 并排紧贴塞进了一只没有开孔的密封 PLA 小方盒里。

**根因剖析**：ESP32 Wi-Fi 持续工作产生约 0.5W 的热量，在密闭塑料盒内形成“微型烤箱”，传感器测到的是**芯片烤出来的局部空气温度**。

**防再发铁律**：结构设计时务必做**双仓隔热**（中间加隔热筋板），在传感器两侧开上下对流散热孔，把温湿度传感器贴近底部冷空气进风口；或者在软件里改成 Deep Sleep 间歇上报，彻底消除自发热。

</details>

<details><summary>复盘 3：“把代码开源到 GitHub 第二天，收到一封邮件说我的天气 API 额度被刷爆了！”</summary>

**现场还原**：图省事把 Wi-Fi 密码、MQTT 口令与天气 API Key 全部直接写在了 `main.ino` 顶部，直接 `git push` 到了公开仓库；即使后来删除了那几行再次提交，依然被人从旧的 commit 历史里扫走。

**根因剖析**：公开仓库几秒钟就会被自动化爬虫扫描密钥字符串，普通删除提交抹不掉 Git 历史记录。

**防再发铁律**：任何联网项目建立第一天就创建 `secrets.h` / `secrets.py` + `secrets.example.*` 模板，把真实凭证文件名写死进 `.gitignore`；一旦误泄，**第一步永远是立即去后台吊销并重置密钥**，而不是只删文件。

</details>


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`S3`** | ESP32-S3（微控制器型号） | 带 AI 向量指令与原生 USB 的 ESP32 系列；不是对象存储服务 |
| **`I2C`** | Inter-Integrated Circuit | 两根线（SDA/SCL）挂多颗传感器的短距总线 |
| **`GND`** | Ground（地线 / 0V） | 电路参考零电位，模块互联常需共地 |
| **`MQTT`** | Message Queuing Telemetry Transport | 物联网最常用的超轻量发布/订阅协议，省电省流量 |
| **`BLE`** | Bluetooth Low Energy | 低功耗蓝牙：手环、门锁、小程序配网常用 |
| **`GPIO`** | General-Purpose Input/Output | 单片机通用引脚，用来读按钮或控灯/继电器 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`UART`** | Universal Async. Receiver/Transmitter | 双线串口（TX 发 / RX 收），打日志接模块必用 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`SPI`** | Serial Peripheral Interface | 比 I2C 更快但多用线的同步总线，屏幕/Flash 常用 |
| **`OTA`** | Over-The-Air Update | 空中无线升级：远程给设备推送新固件 |
| **`ADC`** | Analog-to-Digital Converter | 模数转换器：把连续电压值转成数字 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |


### 精通级毕业验收项目与交付标准（ESP32 零基础到精通：Arduino 与 MicroPython 双栈创客实战（33 课 + 3 附录））

- **综合实战任务**：打通「采集 → 协议上报 → 云端/本地存储 → 下行控制 → 断网重连与 OTA」最小链路。核心检验术语：`S3`、`I2C`、`GND`、`MQTT`。
- **安全与边界红线**：留存本地安全模式，防远程指令误触发高危执行器。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 断网 5 分钟恢复后不丢关键状态、不无限重连打爆服务端 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 证书/密码写死固件源码且无唯一设备身份与回滚分区 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
