# ESP32 零基础到精通：Arduino 与 MicroPython 双栈创客实战（32 课 + 3 附录）

>
> **电子电气与网络安全四条绝对红线（学前必读）**：
> 1. **3.3V 逻辑电平铁律**：所有 ESP32 系列芯片的 GPIO 耐压上限均约为 3.6V，常规工作电平为 **3.3V**。严禁将 5V 电源或 5V 单片机/传感器（如传统 Arduino Uno TX、未分压的 HC-SR04 Echo）的信号线直接灌入 ESP32 GPIO，否则轻则单脚击穿，重则整板烧毁。必须使用**电阻分压电路**或**双向电平转换模块**。
> 2. **220V 交流强电隔离红线**：本课程**严禁**新手在面包板、洞洞板或裸露桌面上直接接触、焊接或测试 220V 市电！控制风扇、台灯等交流家电时，初学者优先选用通过 3C 认证的成品智能插座（通过 Wi-Fi/MQTT 联动）；确需弱电控强电时，必须使用**带光耦隔离的合规成品模块 + 保险丝 + 完全封闭的绝缘外壳**，且确认完全断电后方可操作接线，必要时由具备电工资质的专业人员指导验收。
> 3. **锂电池充放电安全红线**：使用锂离子（18650）或锂聚合物（LiPo）软包电芯时，必须选用**带过充/过放/短路保护板（PCM/BMS）的正规电芯**，搭配匹配充电电流的专用管理芯片（如 TP4056 / IP5306 等，常规建议充电电流不超过 0.5C）。严禁正负极反接、短路、针刺、挤压，禁止使用鼓包或破皮电池，严禁在无人看管状态下将电池放在易燃物旁长时间充电。
> 4. **无线凭证与密钥安全红线**：Wi-Fi 密码、MQTT Broker 账号密码、天气 API Key 与服务器地址**严禁硬编码后提交到 GitHub/Gitee 等公开仓库**。必须拆分为独立的本地密钥文件（Arduino 使用 `secrets.h`、MicroPython 使用 `secrets.py`），并写入 `.gitignore`。课程中的所有联网代码仅用于连接你自有或经明确授权的局域网设备与测试服务器。

## 阶段一：零基础入门、选型防烧与双栈环境搭建（第 1–6 课）

### 第 1 课 `【零基础必修】` 课程全景、双栈学习路线与离线创客实验室

常见入门故障（找不到串口、反复重启、接 5V 传感器发热损坏）通常源于跳过接线安全、芯片型号差异和开发栈选型。

这门 32 课的系统实战教程，专门解决三个核心问题：
- **不烧板**：把 3.3V 电平规则、限流电阻、Strapping 启动脚、ADC2 冲突、强电隔离与锂电池保护做成每次动手前都能查、能算、能勾选的硬习惯。
- **不站队，双栈并行**：用同一份硬件电路，同时提供 **Arduino C++（含 PlatformIO）** 与 **MicroPython（Thonny）** 对照代码。学会双栈对照后，你既能像写 Python 一样 5 分钟验证想法，也能用 C++ 压榨实时性能、轻松衔接 FreeRTOS 与 ESP-IDF。
- **能落地，能迁移**：不讲“玩具流水灯”就草草收尾，而是完整跑通 **Wi-Fi 配网 → MQTT 接入 Home Assistant → 局域网网页控制 → Deep Sleep 续航调优 → 桌面天气台 → 迁移 ESP-IDF → 成本估算与求职 10 问**。

**双栈学习定位对照表：**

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

在正式翻开第 2 课之前，请先体验下面这个 **100% 离线运行的 ESP32 创客实验室**。它包含三个标签页：① 四大系列引脚安全查询器；② LED 限流电阻、5V→3.3V 分压与锂电池续航粗算器；③ 接线防烧与强电/锂电 12 项自查清单。每次动手接线前，都可以回到这里查一眼、算一下、打个勾。

<!-- WIDGET:esp32_maker_lab -->

**本课自检目标**：明确课程四大安全红线；在离线实验室里分别切换到“ESP32 经典款”和“ESP32-S3”，找出至少 2 个推荐安全脚和 2 个禁碰脚。

### 第 2 课 `【零基础必修】` ESP32 家族全景：经典款、S2、S3、C3 与 C6 怎么选

选购 ESP32 开发板（如 WROOM-32、S2 Mini、S3-N16R8、C3 SuperMini、C6-DevKitC）时，按项目需求选型号，不要只看价格。

> 🖼️ **配图占位（P-635）**：`assets/illustrations/esp32-arduino-micropython-zero-to-master-course/01-esp32-family-pinout-safety.webp`（16:9）—— ESP32 经典款/S3/C3/C6 四大系列对比与 3.3V GPIO 引脚安全分区示意图。

**ESP32 五大常见创客系列核心对比表：**

| 芯片系列 | CPU 架构与核数 | 无线能力 | USB 接口特点 | 典型优势 | 常见注意事项 |
| --- | --- | --- | --- | --- | --- |
| ESP32 经典款 | Xtensa LX6 双核 240 MHz | Wi-Fi 4 + 经典蓝牙 + BLE 4.2 | 外挂 CH340/CP2102 串口芯片 | 资料最多、便宜皮实、唯一支持经典蓝牙 | GPIO34-39 仅输入无上拉；GPIO12 拉高会导致启动失败 |
| ESP32-S2 | Xtensa LX7 单核 240 MHz | 仅 Wi-Fi 4（**无蓝牙**） | 原生 USB | 适合纯 Wi-Fi 小玩具、USB 键鼠模拟 | 买回来发现根本不支持 BLE 蓝牙配网 |
| ESP32-S3 | Xtensa LX7 双核 240 MHz + AI 向量 | Wi-Fi 4 + BLE 5.0 | 原生 USB（部分板双 C 口） | 算力强、内存大、适合彩屏/语音/桌面台 | 带 R8（8MB Octal PSRAM）时 GPIO35-37 被内部占用 |
| ESP32-C3 | RISC-V 单核 160 MHz | Wi-Fi 4 + BLE 5.0 | 原生 USB | 极致小巧省钱、适合温湿度节点与插座 | GPIO 数量少；SuperMini 板天线距离近，散热和供电较紧凑 |
| ESP32-C6 | RISC-V HP+LP 双核 | Wi-Fi 6 + BLE 5.3 + Thread/Zigbee | 原生 USB | **全系无 ADC2 冲突**，面向 Matter 未来生态 | 第三方冷门 Arduino 老库兼容性略滞后于经典款/S3 |

初学者还常常看不懂模组后面的后缀，比如 `ESP32-S3-WROOM-1-N16R8`。含义如下：
- **WROOM / MINI**：`WROOM` 体积稍大、引脚全、散热好，面包板实验首选；`MINI` 更小巧适合塞进成品外壳。
- **N4 / N8 / N16**：代表板载 **Flash（闪存，存代码和网页文件）** 容量分别是 4 MB、8 MB、16 MB。做双栈创客和网页看板，建议 **N8 起步**，N16 更是绰绰有余。
- **R2 / R8**：代表板载 **PSRAM（扩展内存）** 容量为 2 MB 或 8 MB。MicroPython 跑复杂网页或图片、Arduino 驱动彩色大屏时，带 PSRAM 运行更流畅。
- **U / H 后缀**：`ESP32-WROOM-32U` 通常没有板载 PCB 天线，必须外接 IPEX 天线贴片；新手不要误买不带天线的版本，否则 Wi-Fi 信号只有 1 米远。

**选板建议：**
- 如果你是**纯零基础第一块板**：选 **ESP32-S3 开发板（N8R8 或 N16R8，带双 USB-C 或标明 UART 串口）**，或者皮实便宜的 **ESP32 经典款 DevKit V1（30 针或 38 针版本）**。
- 如果你要做**塞进墙壁/小盒子的多节点传感器**：批买几块 **ESP32-C3** 或 **ESP32-C6**，便宜又省电。
- 如果你的需求里写了“**要连老式蓝牙音箱播音乐**”：只能选 **ESP32 经典款**，S2/S3/C3/C6 全都砍掉了经典蓝牙。

<details><summary>新手常问：买 ESP32-S3 开发板看到有两个 Type-C 口，到底该插哪一个？</summary>

很多 S3 开发板标配两个 USB-C 口：一个丝印写着 **`COM` 或 `UART`**（背后连接 CH340/CP2102 串口转换芯片），另一个丝印写着 **`USB` 或 `OTG`**（直连芯片的原生 GPIO19/20）。
- **初学烧录和看串口日志**：优先插 **`UART / COM` 口**，稳定、不容易因为程序崩溃导致电脑失去串口，也不用手动按 BOOT 键。
- **玩 USB 键盘鼠标模拟、或确认使用原生 USB CDC**：再插 **`USB / OTG` 口**。如果插原生口导致无法上传代码，按住板载 `BOOT` 键不放，短按一下 `RST/EN` 键，再松开 `BOOT`，板子就会强制进入下载模式。

</details>

**本课自检目标**：说清 ESP32 经典款、S3、C3、C6 各自最适合的场景，并看懂手中开发板丝印上的 `N`、`R` 含义。

### 第 3 课 `【零基础必修】` 面包板、杜邦线与万用表入门：通电前 5 秒救板术

裸板压在金属杂物上或正负极插在同一列面包板孔里会导致短路，触发电脑 USB 过流保护。本课介绍三件基础工具：**面包板、杜邦线、万用表**。

#### 1. 看懂面包板的“隐形连线”

标准 830 孔面包板看起来密密麻麻，内部其实只有两种连通规则：
- **左右/上下长排电源轨（红 `+`、蓝 `-`）**：同一条长线上的小孔**纵向全部连通**（注意：很多 830 孔大面包板正中间有一处**物理断开**，红蓝条纹也会中断，遇到一半没电时要用短线把左右两半桥接起来）。
- **中间核心插孔区（A–E 与 F–J）**：每一行横向的 5 个孔（如 `A12-B12-C12-D12-E12`）彼此连通；中间有一条**凹槽（鸿沟）**将左右两侧（A–E 与 F–J）完全隔开。
- **为什么 ESP32 开发板插上去经常没地方插线？** 经典 38 针 ESP32 板比较宽，横跨中间凹槽后可能只露出一排孔，甚至完全挡住一侧。常用解决方法有两个：① 买 **窄体 30 针版或两块小面包板拼接**；② 用**母对公杜邦线**把板子引脚先引到面包板空旷区。

#### 2. 杜邦线的三种接头与颜色习惯

| 接头类型 | 常见用途 | 注意事项 |
| --- | --- | --- |
| 公对公（针-针） | 面包板内部跳线、连面包板电源轨 | 插孔过松易接触不良，I2C 偶尔读不到数据先晃晃线 |
| 公对母（针-孔） | ESP32 排针直连面包板、传感器直连面包板 | 最常用的主力线，建议备足 10 cm 短线减少干扰 |
| 母对母（孔-孔） | 两块带排针的模块直接对插（如屏幕直连主板） | 核对 VCC/GND 丝印顺序，插反 1 秒就可能烧 OLED |

颜色习惯没有强制标准，但坚持统一颜色能极大降低接错概率：**红线 = 电源正（3.3V/5V）**、**黑/棕线 = GND 地线**、**黄/白 = I2C SDA 或数据**、**绿/蓝 = I2C SCL 或时钟**。特别提醒：**红线和黑线避免混用**，一眼分清正负比什么都强。

#### 3. 万用表入门：通电前 5 秒必做“三测”

初学者买一台 40–80 元带自动量程和蜂鸣档的入门数字万用表就完全够用。记住这三个旋钮档位：
1. **通断蜂鸣档（像 Wi-Fi 扇形波纹或喇叭图标）**：断电状态下测短路。红黑表笔轻触彼此会“滴——”一声长鸣。把线接好、**先不要插 USB**，用表笔分别碰开发板的 `3V3` 和 `GND`——如果**持续长鸣**，说明你接短路了！（电容充电偶尔会“滴”半秒后静音，属于正常现象）
2. **直流电压档（`V⎓` 或 `DCV`，量程选 20V）**：通电后黑表笔稳稳按住 `GND`，红表笔测 `3V3` 脚应为 **3.25–3.35V**，测 `5V/VIN` 脚应为 **4.7–5.2V**。如果 3.3V 脚掉到了 2.5V 以下，说明某处过载或 USB 线太差。
3. **电阻档（`Ω`）**：新手分不清色环电阻的 220Ω、1kΩ、10kΩ、20kΩ，不要硬猜！断电拿起电阻用表笔一搭，屏幕直接告诉你真实阻值，零误差。

<details><summary>故障排查：面包板接线正确，但传感器时通时断怎么处理？</summary>

按概率从高到低检查三处：
1. **面包板电源轨中段断开**：观察板子边沿红蓝细线在第 30 行附近是否断开了，若断开需用两根短线分别跨接正轨和负轨。
2. **杜邦线内部铜丝断裂**：便宜的杜邦线压接处常有虚接，外观完好但内部不通。用万用表蜂鸣档两头一测就能揪出“坏线”，揪出来直接剪断扔掉，绝不留着祸害下次实验。
3. **排针虚焊**：部分低价传感器附赠的排针需要自己焊，初学者容易焊出圆球状“虚焊”或“连锡”。实在不想焊，可先买“已焊好排针”的版本。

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

计算验证：`Vout = 5.0 × 20 / (10 + 20) = 3.33V`。如果手头没有 20 kΩ，用两颗 10 kΩ 串联当 20 kΩ，或者选 **`R1 = 4.7 kΩ / R2 = 10 kΩ`**（输出 `3.40V`，略偏高但仍在 3.6V 下），或者更稳妥的 **`R1 = 10 kΩ / R2 = 15 kΩ`**（输出 `3.00V`，余量充足且高于 2.48V 高电平门槛）。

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

芯片每次上电或复位的一即刻，硬件电路会自动读取几个特定引脚的高低电平，用来决定：“我现在是正常跑用户程序，还是进串口下载模式？内部 Flash 供电选 3.3V 还是 1.8V？要不要打印启动日志？”这些脚就是 **Strapping 脚**。如果外部传感器在上电那一毫秒强行把它们拉高或拉低，板子就会直接“罢工”。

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

排查发现用户把 DHT22 的 `DATA` 脚接到了 **`GPIO12`**。成品 DHT22 小板子上自带一颗 **10kΩ 上拉电阻**，上电即刻把 `GPIO12` 拉成高电平，ESP32 经典款误以为“我的 Flash 是 1.8V 芯片”，结果用 1.8V 去读一颗 3.3V 的 Flash，直接读出一堆乱码导致启动失败。把数据线挪到 **`GPIO4` 或 `GPIO18`** 后，故障立刻消失。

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

这是典型的 **瞬时欠压（Brownout）**：SG90 舵机启动或堵转那一毫秒可以即刻抽走 500–800 mA 电流，如果你把它插在 ESP32 的 `5V` 或 `3V3` 脚上，电脑 USB 细线压降立刻让板子供电跌破阈值重启。解决办法：给舵机单独接 **5V/2A 电源适配器**，**只把黄色/橙色信号线连到 ESP32 GPIO，并把两边 GND 连在一起**。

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

做物联网设备，如果每接一个传感器都要占用三五根引脚，板子很快就不够插。**I2C 总线**只用 **`SDA`（数据线）** 和 **`SCL`（时钟线）** 两根线，就能同时挂载最多几十个不同“门牌号（7 位地址）”的外设——比如把 **BME280 温湿度气压计（地址 `0x76` 或 `0x77`）** 和 **0.96 寸 OLED 屏（地址 `0x3C`）** 并联在完全相同的两根线上。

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

市面上 0.96 寸 SSD1306 模块存在 **`GND-VCC-SCL-SDA`** 和 **`VCC-GND-SCL-SDA`** 两种常见排针顺序！**避免盲抄别人的接线图或彩色线序**，插电前必须用眼睛盯住屏幕 PCB 背面丝印一个一个核对。另外，接 I2C 线长尽量短于 15 cm，导线过长会产生信号反射导致偶尔花屏或 `OSError: [Errno 19] ENODEV`。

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

ESP32 经典款和 ESP32-S3 都是**双核处理器（Core 0 与 Core 1）**。在 Arduino-ESP32 里，系统底层其实已经跑着 **FreeRTOS 实时操作系统**：Wi-Fi/BLE 协议栈默认运行在 **Core 0**，而你的 `loop()` 默认运行在 **Core 1**。遇到“发一次 HTTPS 请求卡住 1.5 秒，导致 OLED 动画定格”的场景时，用 `xTaskCreatePinnedToCore()` 把联网和 UI 拆成两个独立任务即可避免卡顿。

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

#### 2. 为什么家里的设备有时断电后连不上 Wi-Fi？

常见坑点有两个：① **ESP32 只支持 2.4 GHz Wi-Fi（不支持 5 GHz！）**，路由器开了“双频合一”有时会导致握手失败；② 路由器重启比 ESP32 慢，ESP32 上电 3 秒连不上就放弃不再重试。正确的做法是：**带超时 + 指数退避的自动重连循环**（例如 1s → 2s → 4s → 8s → 最大 30s 重试一次，既不疯狂轰炸路由器，也能在路由器恢复后自己上线）。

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

> **防内存爆表提醒**：天气接口返回整坨 JSON 时可能高达几十 KB。在 Arduino 里可以用 **`ArduinoJson` 的 `Filter` 过滤功能**只挑出 `temp`、`weather` 等 3 个字段；在 MicroPython 里调用完 `urequests.get()` 务必 **`res.close()`** 并适时执行 `gc.collect()`，否则跑半小时就会报 `MemoryError`。

**本课自检目标**：成功打印出精准的北京时间（误差 < 1 秒），并用本地示例 JSON 或授权测试接口跑通解析逻辑，确保不泄漏任何 API Key。

### 第 18 课 `【核心必学】` MQTT 接入 Home Assistant 智能家居：双向控制与自动发现

如果说 HTTP 是“你问一句、服务器答一句”，那 **MQTT** 就是智能家居领域的“微信群”：你的 ESP32、手机、Home Assistant（HA）全部连进局域网里的一个轻量消息中转站（Broker，如 **Mosquitto**），谁有数据就往“主题（Topic）”里一发（Publish），关心这个主题的设备毫秒级收到推送（Subscribe）。

> 🖼️ **配图占位（P-637）**：`assets/illustrations/esp32-arduino-micropython-zero-to-master-course/03-esp32-mqtt-homeassistant-loop.webp`（16:9）—— ESP32 经 Wi-Fi/MQTT 接入本地 Home Assistant 与手机看板的双向控制架构图。

#### 1. 设计一份干净可扩展的 Topic 规范

| 方向 | 推荐 Topic 示例 | Payload 格式 | 作用说明 |
| --- | --- | --- | --- |
| ESP32 上报传感器 | `home/desk_node/state` | `{"temp":25.3,"humi":54}` | 定时或变化超过阈值时发布 |
| HA 下发开关指令 | `home/desk_node/led/set` | `ON` / `OFF` | 手机点按钮，ESP32 立即响应并回传状态 |
| 在线状态（LWT 遗嘱） | `home/desk_node/availability` | `online` / `offline` | **断电掉线时 Broker 自动替它广播 offline！** |
| HA MQTT 自动发现 | `homeassistant/sensor/desk_temp/config` | 含 `unique_id`、`state_topic` 的 JSON | 发一次保留消息，HA 页面**自动多出温度卡片** |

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

  if (String(topic) == "home/desk_node/led/set") {
    bool on = (msg == "ON");
    digitalWrite(LED_PIN, on ? HIGH : LOW);
    // 执行完立刻回报真实状态，避免手机开关显示与硬件不同步
    mqtt.publish("home/desk_node/led/state", on ? "ON" : "OFF", true);
  }
}

void ensureMqtt() {
  if (mqtt.connected()) return;
  String clientId = "esp32-desk-" + String((uint32_t)ESP.getEfuseMac(), HEX);
  // 最后一个参数配置 LWT 遗嘱消息
  if (mqtt.connect(clientId.c_str(), MQTT_USER, MQTT_PASS,
                   "home/desk_node/availability", 0, true, "offline")) {
    mqtt.publish("home/desk_node/availability", "online", true);
    mqtt.subscribe("home/desk_node/led/set");
    Serial.println("MQTT 已连接并订阅控制主题");
  }
}
```

#### 3. 接入 Home Assistant 的黄金技巧：MQTT 自动发现（Discovery）

只要往 `homeassistant/sensor/desk_temp/config` 发布一条带 `retain=true`（保留标志）的 JSON，无需手动改 HA 的 `configuration.yaml`，打开 HA 仪表盘就能直接看到传感器实体：

```json
{
  "name": "桌面温度",
  "unique_id": "esp32_desk_temp_01",
  "state_topic": "home/desk_node/state",
  "availability_topic": "home/desk_node/availability",
  "unit_of_measurement": "°C",
  "device_class": "temperature",
  "value_template": "{{ value_json.temp }}"
}
```

> **安全边界提示**：局域网 Broker 也要设置**用户名与强密码**，切勿直接把 `1883` 明文端口映射到公网！如需远程控制，应使用 WireGuard/Tailscale 组网或经反向代理/TLS（`8883`）保护。

**本课自检目标**：在本地 Mosquitto Broker（或 MQTTX 调试工具）中观察到 ESP32 发布温湿度 JSON，并从电脑端向 `home/desk_node/led/set` 发一条 `ON` 消息成功点亮板载/外接 LED。

### 第 19 课 `【进阶精通】` BLE 蓝牙低功耗广播与控制：手机直连传感器与控灯

没有路由器、没有 Wi-Fi 的户外露营地，怎么让手机直接读取 ESP32 温湿度或发指令开关灯？答案就是 **BLE（蓝牙低功耗）**。记住：**ESP32 经典款、S3、C3、C6 都支持 BLE（S2 不支持蓝牙）**；并且新一代芯片（S3/C3/C6）**没有经典蓝牙**，手机端要使用 **`nRF Connect` / `LightBlue`** 这类 BLE 调试 App 连接，而不是在系统设置“蓝牙配对列表”里硬连。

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
  void onWrite(NimBLECharacteristic* pChar) {
    std::string val = pChar->getValue();
    if (!val.empty()) {
      bool on = (val[0] == '1' || val[0] == 1);
      digitalWrite(LED_PIN, on ? HIGH : LOW);
      Serial.printf("BLE 收到控灯指令: %s\n", on ? "ON" : "OFF");
    }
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

一块普通的 1000 mAh 锂电池，如果让 ESP32 一直开着 Wi-Fi 死等，平均电流约 80–120 mA，**不到 10 小时就会彻底没电**！但如果你改成“每 10 分钟醒来 3 秒测温上报，其余 597 秒进入 **Deep Sleep（深度睡眠）**”，同样的电池可以轻松撑上 **数周甚至数月**。你可以直接用第 1 课离线实验室的第 2 个标签页算一算差距！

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

学完前 26 课，你已经拥有了做成一件“拿得出手摆在书桌上”的完整作品的全部拼图！这一课我们把所有模块串联成 **ESP32 桌面温湿度天气台**：它既能离线显示室内实时温度、湿度与气压，也能连上 2.4 GHz Wi-Fi 自动 NTP 对时、同步城市天气，还能经 **MQTT 接入 Home Assistant**，并且带一个按键切换页面（主时钟页 / 室内环境曲线 / 网络状态）。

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

ESP32 全系为 **3.3V 逻辑电平**，GPIO 绝对耐压上限约 3.6V；5V 直连会导致过压击穿保护二极管、发热甚至永久烧毁芯片。常用两种安全方案：① **单向低速信号**用电阻分压（如 `10kΩ` 上臂 + `15kΩ/20kΩ` 下臂，将 5V 降到 `3.0V–3.33V`，同时高于约 2.48V 的高电平门槛）；② **双向总线（如 I2C）或高速信号**用双向逻辑电平转换模块（如 BSS138 类，HV 接 5V、LV 接 3.3V 并共地）。

</details>

<details><summary>第 2 问：ESP32 开启 Wi-Fi 后，为什么有些引脚的 ADC 模拟读数会报错或失真？怎么避开？</summary>

ESP32 经典款、S3、C3 的 **ADC2 外设与 Wi-Fi 射频硬件共享资源**，开启 Wi-Fi 时 ADC2 通道无法被用户稳定占用。解决办法是模拟传感器**一律优先接在 ADC1 引脚上**（经典款 `GPIO32–39`、S3 `GPIO1–10`、C3 `GPIO0–4`），或者选用**全系仅 ADC1、无 ADC2 冲突的 ESP32-C6**。同时记得设置 11dB 衰减并使用原厂校准毫伏函数 + 滤波。

</details>

<details><summary>第 3 问：什么是 Strapping 启动脚？举两个最容易导致“插上传感器就开不了机”的典型例子。</summary>

Strapping 引脚是芯片上电/复位即刻被硬件采样以决定启动模式、Flash 供电电压或日志开关的特殊引脚。典型例子：① **ESP32 经典款 `GPIO12`（MTDI）**：外接带上拉电阻的模块会在上电时把它拉高，导致 Flash 电压误切至 1.8V，进而无法读取 3.3V Flash 启动失败；② **ESP32-S3 `GPIO45`**：同样控制 `VDD_SPI` 电压，上电拉高会导致异常；此外 `GPIO0`（经典/S3）与 `GPIO9`（C3/C6）拉低会误进下载模式。

</details>

<details><summary>第 4 问：在单核或双核 MCU 上，为什么“多任务业务”要尽量避免使用 `delay()`？替代方案是什么？</summary>

`delay()` 是阻塞式空等，期间主循环无法扫描按键、维护 MQTT 心跳、响应网页请求或喂狗，严重时直接触发看门狗复位。替代方案：① Arduino 使用基于 **`millis()` 的非阻塞时间戳状态机**（配合无符号减法防溢出）；② MicroPython 使用 **`asyncio` 协程**；③ 复杂业务在 ESP32 上结合 **FreeRTOS 多任务与队列**，用 `vTaskDelay()` 或阻塞等队列让出调度器。

</details>

<details><summary>第 5 问：板子一连接 Wi-Fi 或一转舵机就打印 `Brownout detector was triggered` 并重启，怎么定位与修复？</summary>

这是**硬件欠压检测触发复位**，根因是瞬时大电流（Wi-Fi 发射峰值 300–450 mA 或舵机启动/堵转 500–800 mA）经过细长 USB 线或小容量 LDO 产生过大压降，导致供电跌破安全阈值。正确做法是**改善供电**（换短粗数据线、使用独立 5V/2A 电源供舵机且共地、在电源端就近并联大电容），**绝不能通过寄存器关闭 Brownout 报警器掩盖隐患**。

</details>

<details><summary>第 6 问：I2C、SPI、UART 三种总线的主要区别是什么？各自最常见的一个接线常见问题：什么？</summary>

- **I2C**：2 线（SDA/SCL），靠 7 位地址一拖多，速度 100–400 kHz；常见问题：**地址填错（如 0x76 vs 0x77）、电源反接或缺少上拉**。
- **SPI**：4 线起（MOSI/MISO/SCK/CS），靠片选一拖多，速度可达数十 MHz 推彩屏；常见问题： **`MOSI/MISO` 接反、线过长花屏、片选冲突**。
- **UART**：2 线（TX/RX），点对点异步通信；常见问题： **忘记 TX↔RX 交叉连接、两端未共地或波特率不一致**。

</details>

<details><summary>第 7 问：为什么同样是 1000 mAh 锂电池，按芯片手册算 Deep Sleep 只有 10 µA，实测开发板却能一星期就跑光？</summary>

因为**整板静态电流 ≠ 裸芯片电流**。普通创客开发板上常驻**电源指示 LED（1–3 mA）**、高静态漏电的 **AMS1117 线性稳压器（5–10 mA）**、以及 **USB 转串口芯片**。此外如果活跃时间过长（每次花 6 秒握手 Wi-Fi），平均功耗也会被活跃阶段拉高。优化手段：换低静态电流 LDO（如 HT7333/ME6211）、拆/断开常亮 LED、用静态 IP 或 ESP-NOW 压缩活跃耗时、测电池电压改用 `100kΩ+100kΩ` 大阻值分压。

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

四个核心工程原因：① **`sdkconfig` 精细可控**（按产品裁剪 Flash、内存、TLS 缓冲与功耗）；② **安全闭环完善**（Secure Boot v2、Flash 加密、防回滚双区 OTA 是原生一等公民）；③ **稳定与版本可复现**（组件锁 + 官方驱动 + 完整 Core Dump 调试）；④ **实时性与代码保护**（无解释器/GC 停顿，原生二进制且双核 DMA/PSRAM 掌控力最强）。创客阶段用 Arduino/MicroPython 验证思路，量产阶段平滑迁入 ESP-IDF 是性价比最高的双轨策略。

</details>

**本课自检目标**：合上参考答案，尝试用自己的话向朋友讲解上述任意 5 道面试题；每道题控制在 45–60 秒内，先讲结论，再补一个你亲手踩过的真实排查案例，表达力立刻高出同龄人一截。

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

## 附录 B：高频故障症状 → 根因 → 排查动作急救表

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

## 附录 C：Arduino / PlatformIO / MicroPython 常用库、工具与进阶路线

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
| **`S3`** | Simple Storage Service | 对象存储协议标准，用来存图片、视频和备份 |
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


### 精通级毕业验收项目与交付标准（ESP32 零基础到精通：Arduino 与 MicroPython 双栈创客实战（32 课 + 3 附录））

- **综合实战任务**：打通「采集 → 协议上报 → 云端/本地存储 → 下行控制 → 断网重连与 OTA」最小链路。核心检验术语：`S3`、`I2C`、`GND`、`MQTT`。
- **安全与边界红线**：留存本地安全模式，防远程指令误触发高危执行器。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 断网 5 分钟恢复后不丢关键状态、不无限重连打爆服务端 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 证书/密码写死固件源码且无唯一设备身份与回滚分区 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
