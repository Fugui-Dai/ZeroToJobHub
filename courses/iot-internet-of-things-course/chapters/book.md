# 物联网 IoT 全链路零基础到工程实战教程


> **与项目内已有课程的衔接**：MCU 外设、GPIO/中断/ADC/RTOS 底层开发 → 请精读项目内 **[嵌入式全套课程（100 课）](../embedded-course/embedded_course.html)** 与 **[C 语言（113 课）](../c-zero-to-job/index.html)**；后端存储/看板 → 衔接 **[PostgreSQL](../postgresql-course/postgresql_complete_course.html)** / **[Docker](../docker-devops-course/零基础到云原生运维与Docker全能实战教程.html)**。  
> **课程目标**：完成硬件接入、安全通信、规模化管理、断网自治与防入侵防护的全链路工程闭环。版本与参数细节以各平台及组件官方最新文档为准。

> **安全与强电红线**：无应急管理部特种作业操作证人员严禁带电操作 `220V / 380V` 强电或商用接线；作业必须遵循“停电 → 验电（先验好笔→测无电→复测笔）→ 接地 → 挂牌上锁（LOTO）→ 防护”。学习实验使用 `3.3V / 5V / 12V` 低压直流电源与通过 **3C 认证** 的成品智能插座/模块。

## 阶段一：IoT 架构与硬件通信选型（第 1–4 课）

### 第 1 课 ：物联网四层经典架构（一图看清端-管-边-云）`【零基础必修】`

物联网（IoT，Internet of Things）本质上是把物理世界的状态（温度、开关、电流、位置）转化为数字信号，通过网络可靠传输到计算平台，再根据规则把控制决策安全送回物理执行器。

**生活类比**：以“智能温室大棚”为例：
1. **感知控制层（端）**：温湿度/土壤湿度传感器负责采集（眼睛耳朵），水泵/排风扇继电器负责动作（手脚），ESP32/STM32 负责读取与本地控制（小脑）。
2. **网络传输层（管）**：Wi-Fi、BLE、Zigbee、LoRa、4G Cat.1、NB-IoT 负责把报文运出去（公路与信道）。
3. **边缘网关层（边）**：现场小盒子先做协议翻译（如 Modbus 转 MQTT）、死区去重与断网缓存，避免无休止把重复 `25.0℃` 原样上传云端。
4. **平台应用层（云）**：MQTT Broker 接入 → 时序数据库存储 → 规则引擎告警 → 手机/Web 监控看板与远程控制。

#### 端-管-边-云参考架构图

```text
[感知控制层 · 端] [网络传输层 · 管] [边缘网关层 · 边] [平台应用层 ·
  云]
SHT30/土壤传感器 ──I2C/ADC─► ESP32 / STM32 ──Wi-Fi/BLE─► 本地网关 (
  协议转换/死区/缓存) ──MQTTS 8883──► EMQX Broker
水泵/灯光继电器 ◄─驱动板──┘ (RTOS/DeepSleep) (LoRa/Zigbee/RS-485 汇
  聚) ├── 时序库 (TDengine/Timescale)
├── 规则引擎与告警防抖
└── 手机 App / Web 看板
```

#### 核心术语速查表

| 术语 | 大白话定义 | 典型例子 |
| :--- | :--- | :--- |
| **MCU（微控制器）** | 集成 CPU、内存与外设的小型控制芯片 | ESP32-S3、STM32F103/F407 |
| **传感器 / 执行器** | 前者把物理量变电信号，后者把电信号变物理动作 | SHT30 温湿度计 / 继电器水泵 |
| **南向 / 北向协议** | 南向连现场设备，北向连云端平台 | 南向：I2C/Modbus/Zigbee；北向：MQTT/HTTPS |
| **Broker（消息代理）** | MQTT 发布/订阅的中枢路由服务器 | Eclipse Mosquitto / EMQX |
| **OTA（空中升级）** | 不插数据线，通过网络给远端设备更新固件 | A/B 双分区安全回滚升级 |

#### 物联网工程最小环境与主流工具

| 工具 / 硬件 | 用途 | 使用建议 |
| :--- | :--- | :--- |
| **VS Code + PlatformIO / ESP-IDF** | 编写、编译、烧录与串口调试 C/C++ 固件 | 主力 IDE（也可选 Arduino IDE / Thonny 跑 MicroPython；勿用系统记事本） |
| **Mosquitto + Docker** | 本地秒起 MQTT Broker 联调环境 | 无硬件阶段先用 Python 模拟器跑通上报与控制 |
| **MQTTX** | 桌面端跨平台 MQTT 调试客户端 | 订阅通配符主题、发 JSON 测指令、验证 ACL |
| **逻辑分析仪 / 万用表** | 排查供电电压、通断、I2C/SPI/UART 波形 | 定位硬件接线与电平错误的基础工具 |

**实操**：在纸上为“家庭智能盆栽自动浇水”填出 4 层各自对应的具体器件、通信方式与软件组件。

### 第 2 课 入门开发板选型（ESP32 vs STM32 vs 树莓派）等 2 个连续主题

#### 1. 入门开发板选型（ESP32 vs STM32 vs 树莓派）

不存在“万能通吃”的开发板，选型取决于 **算力、功耗、外设接口、无线能力与操作系统需求**。

| 平台 | 主频与内存量级 | 无线能力 | 典型运行功耗 | 系统形态 | 最适合场景 |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **ESP32 / ESP32-S3** | 双核 240MHz / 百 KB 级 SRAM | 原生 Wi-Fi + BLE | 运行数十 mA / 深睡 µA 级 | 裸机 / FreeRTOS | 联网传感器、智能开关、BLE 配网原型首选 |
| **STM32 系列** | 数十至数百 MHz | 需外接模组 | 极低（可选 L 系列） | 裸机 / FreeRTOS | 工业控制、电机驱动、高抗干扰与多定时器外设（配套 **[嵌入式 100 课](../embedded-course/embedded_course.html)**） |
| **树莓派 / 香橙派** | 多核 GHz / GB 级 RAM | Wi-Fi / 以太网 / 蓝牙 | 数 W（常需 5V 供电） | 完整 Linux | 边缘网关、Home Assistant 中枢、本地视频识别 |

##### 典型错误 vs 正确做法

| 常见错误 | 正确做法 |
| :--- | :--- |
| 用 5V 常电高功耗的树莓派做两节干电池供电的户外温湿度计 | 选用 ESP32-C3/S3 或 STM32L + 低功耗无线，配合 Deep Sleep 休眠 |
| 需要同时做高精度电机 PWM（脉宽调制调速/调压） + CAN 总线 + 多路 RS-485 时硬塞入门单芯片 | 根据外设与工业温宽选 STM32/GD32 工业级型号 |

**实操**：判断“室内 USB 插电视频识别门铃”与“电池供电走廊温湿度计”各自更适合哪个硬件平台，并写出两条选型依据。

#### 2. 传感器与执行器选型要点（模拟/数字/电平匹配）

接通任何新传感器模块前，先查规格书上的 **3 个关键电气参数**：**供电电压（VCC）、逻辑电平（3.3V / 5V）与最大工作/驱动电流**。

| 接口类型 | 信号线数量 | 典型速率与特点 | 常见器件 |
| :--- | :---: | :--- | :--- |
| **I2C** | 2 线（SDA/SCL） | 总线挂载多设备，需确认从机地址不冲突与上拉电阻 | SHT30、BME280、OLED 屏、LTR-390 |
| **SPI** | 4 线（MOSI/MISO/SCLK/CS） | 全双工高速通信 | TFT 彩屏、SD 卡、LoRa 射频芯片 |
| **UART** | 2 线（TX/RX 交叉接） | 异步点对点串口（注意双方波特率一致） | GPS 模组、4G 模组、毫米波雷达 |
| **ADC** | 1 线（模拟电压输入） | 将连续电压转为数字量（注意 ESP32 ADC 非线性） | 土壤湿度探头、电池分压采样 |

**硬件烧毁防护底线**：
- **3.3V 单片机 GPIO 引脚不能直接输入 5V 信号**，混压通信须经过双向电平转换芯片或电阻分压。
- **电机、水泵、电磁阀、机械继电器线圈属于感性负载**，MCU GPIO 只能输出毫安级控制信号（绝不可直驱），必须经 N-MOSFET / 三极管 / 光耦驱动板隔离，且在感性负载两端 **反向并联续流二极管（如 `1N4007` / `SS34`）**，防止关断瞬间产生反向高压击穿主控。

**实操**：核查手头一个传感器模块，列出它的 VCC 范围、I/O 逻辑电平、接口协议与典型电流。

### 第 3 课 无线通信 6 种主流协议选型表（按场景匹配）等 2 个连续主题

#### 1. 无线通信 6 种主流协议选型表（按场景匹配）

无线通信存在经典的 **“距离—功耗—带宽”三角权衡**，无法同时兼顾远距离、高带宽与微瓦级超长续航。

| 协议 | 典型通信距离 | 功耗量级 | 带宽/速率 | 典型成本与组网 | 代表场景 |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **Wi-Fi** | 室内数十米（穿墙衰减） | 高（mA–百 mA 级） | 高（Mbps 级） | 复用家用路由器 | 插电智能家电、摄像头、语音节点 |
| **BLE 低功耗蓝牙** | 10–30 m | 极低 | 中低 | 手机直连，无需网关 | 手环、门锁、近场 BLE 辅助配网 |
| **Zigbee / Thread** | 单跳数十米（Mesh 接力） | 极低 | 低（250 kbps 级） | 需协调器/边界路由器 | 全屋几十个开关、门磁与照明 |
| **LoRa** | 郊外数公里 | 极低 | 极低（kbps 级） | 自建私有网关、免流量费 | 农田大棚、林区监测、园区气象站 |
| **NB-IoT** | 运营商蜂窝广覆盖/强穿墙 | 极低（休眠 µA 级） | 极低 | 按年流量卡，免建网关 | 智能水表、燃气表、井盖、地下室 |
| **4G Cat.1** | 运营商蜂窝广覆盖 | 中 | 中（Mbps 级） | 流量卡成本适中，支持语音 | 共享单车、POS 机、冷链车、户外监测 |

**典型错误 vs 正确做法**：在 100 亩没有供电与 Wi-Fi 的室外农田里强行堆叠多级家用 Wi-Fi 中继器；正确做法是部署 **电池 + 太阳能板 + LoRa 节点** 回传至棚口一台 **LoRa + 4G 网关** 上云。

**实操**：为“地下车库充电桩监控”“城市井盖位移监测”“客厅高清摄像头”分别匹配最合适的通信协议，并说明选型理由。

#### 2. 低功耗续航设计（Deep Sleep 深度休眠）

电池供电设备的理论续航公式（工程上通常再乘以 `0.7–0.8` 折减系数，考虑电池自放电与低温衰减）：

```text
续航时间(小时) ≈ 电池有效容量(mAh) × 0.75 ÷ 平均电流(mA)
```

##### 工作占空比计算示例（以 `2000 mAh` 电池、每 `60 s` 上报 1 次为例）

- **方案 A（常开 Wi-Fi 空转）**：平均电流约 `80 mA` → `2000 × 0.75 ÷ 80 ≈ 18.7 小时`（不到 1 天）。
- **方案 B（Deep Sleep + 醒来发包即睡）**：深度休眠 `59 s` 电流 `0.02 mA` + 醒来连接发送 `1 s` 平均 `90 mA`：
  - `I_avg = (59 × 0.02 + 1 × 90) ÷ 60 ≈ 1.52 mA` → 续航约 `986 小时`（约 **41 天**）。
- **方案 C（ESP-NOW / BLE 广播或改用静态 IP + 关闭重复扫描）**：把唤醒发包时间从 `1 s` 压到 `0.15 s` → 平均电流降至 `0.24 mA` → 续航可达 **数月以上**。

**常见漏电元凶**：开发板自带常亮电源 LED、低效线性稳压器（如 `AMS1117` 静态电流数 mA，应换低静态电流 LDO 如 `HT7333` / `MCP1700` 或同步 Buck）、传感器电源未通过 MOS 管断电控制、浮空未配置上下拉的 GPIO。

**实操**：用上述公式估算一块 `3000 mAh` 电池在“每 5 分钟唤醒 2 秒（80 mA）、其余休眠（0.05 mA）”条件下的理论续航天数。

### 第 4 课 硬件供电、防干扰与现场接线安全等 2 个连续主题

#### 1. 硬件供电、防干扰与现场接线安全

供电纹波与干扰是导致“桌面测试稳定、装进外壳或靠着电机就随机重启”的核心原因。

**供电与防护四要点**：
1. **留足峰值电流余量**：Wi-Fi/4G 模组射频发射瞬间会产生 `300–500 mA`（4G 可达 `1–2 A`）尖峰电流，供电引脚旁必须紧贴 **大容量电解/钽电容（100–470 µF）+ 0.1 µF 陶瓷去耦电容**，防瞬间掉压触发欠压复位（Brownout）。
2. **强弱电物理隔离**：PCB 与配电箱内强电（220V/380V）与弱电（3.3V/5V/通信线）严格分区并留足爬电距离；禁止将弱电信号线与动力线并行扎在一起。
3. **市电安全边界**：零基础或无特种作业证人员严禁带电操作 `220V` 端子，涉及市电控制一律使用 **3C 认证成品智能插座/导轨模块**，或由持证电工按 LOTO 规范施工。
4. **外露接口防护**：户外或工业外壳接口预留 TVS 二极管防静电/浪涌、自恢复保险丝防短路。

**实操**：检查自己的实验桌面：确认供电电源标称输出电流 ≥ 1A（避免老旧电脑弱 USB 口）、杜邦线无裸露金属铜丝短路风险。

#### 2. 设备配网与身份出厂预置

商业设备无法要求终端用户打开代码编辑器填写 Wi-Fi 密码与 MQTT 凭证。

##### 主流配网方式对比

| 配网方式 | 交互流程 | 优点 | 缺点 |
| :--- | :--- | :--- | :--- |
| **BLE 蓝牙辅助配网** | 手机 App 经 BLE 扫描附近设备，加密写入 SSID/密码 | 成功率高、兼容双频路由器与 iOS/Android | 硬件需支持蓝牙 |
| **SoftAP 热点配网** | 设备自建临时热点，手机连入后通过网页填密 | 无需蓝牙、跨平台通用 | 手机切换 Wi-Fi 体验略繁琐 |
| **SmartConfig 一键配网** | 利用广播包长度编码传递凭证 | 无需切热点 | 受 5GHz/路由器 AP 隔离影响，新机型成功率下降 |

**设备出厂身份（一机一密）**：
- 每台设备烧录 **全局唯一 `device_id` + 独立随机密钥或独立 X.509 客户端证书**。
- **典型错误 vs 正确做法**：全批次 1 万台设备写死同一个 MQTT 账号密码；只要 1 台设备被拆解提取固件密钥，攻击者就能冒充或接管全部 1 万台设备。正确做法是在产线烧录独立密钥（保存在 NVS/安全区），云端支持单台秒级吊销。

**实操**：说明为什么配网完成并成功连入家用路由器后，设备应立刻关闭 SoftAP 热点或 BLE 配网服务广播。

## 阶段二：MQTT 协议与云边通信（第 5–8 课）

### 第 5 课 MQTT 协议彻底通关（发布/订阅与主题设计）等 2 个连续主题

#### 1. MQTT 协议彻底通关（发布/订阅与主题设计）

HTTP 采用“请求-响应”模式且每次携带较长文本头，不适合弱网与受限硬件做双向实时推送。**MQTT** 基于 TCP/TLS 长连接，最小固定报头仅 **2 字节**，采用 **发布/订阅（Pub/Sub）** 解耦设备与后端服务。

```text
[传感器 ESP32-01] ──Publish: farm/zone1/temp {"t":24.6}──► [MQTT Broker (EMQX/Mosquitto)]
                                                                   │ 路由分发
[监控后台 App]     ◄──Subscribe: farm/+/temp──────────────────────┤
[告警分析服务]     ◄──Subscribe: farm/#────────────────────────────┘
```

##### 通配符规则表

| 通配符 | 含义 | 示例订阅 | 能匹配 | 不能匹配 |
| :---: | :--- | :--- | :--- | :--- |
| **`+`** | 单层通配符 | `farm/+/temp` | `farm/zone1/temp` | `farm/zone1/a/temp`、`farm/temp` |
| **`#`** | 多层通配符（**仅限末尾**） | `farm/#` | `farm/zone1/temp`、`farm/a/b/c` | `other/zone1/temp` |

**主题命名规范**：① 区分大小写、避免空格和中文；② 不以 `/` 开头（避免多出空层级）；③ 业务上把 `tenant / device_id / direction (up/down)` 放进清晰层级，便于 ACL 精细控制。

**实操**：判断订阅主题 `iot/+/telemetry/#` 是否合法，并写出 2 个能匹配它的发布主题与 1 个不能匹配的发布主题。

#### 2. MQTT 三大核心机制：QoS、Retained 与遗嘱（LWT）

| 机制 | 核心作用 | 工程注意事项 |
| :--- | :--- | :--- |
| **QoS 0（最多一次）** | 发完即止，无确认重传 | 开销最低；适合每秒高频可容忍偶丢的温湿度遥测 |
| **QoS 1（至少一次）** | 对端回 `PUBACK`，丢包会重传 | **必然可能出现重复投递，消费端必须做幂等去重！** |
| **QoS 2（恰好一次）** | 四步握手保证不丢不重 | 延迟与内存开销最高；一般仅在极少数不可重复关键事件使用 |
| **Retained（保留消息）** | Broker 持久保存该主题最新 1 条消息 | 适合状态主题（`state`/`online`）；**控制指令 `cmd/*` 严禁设为 true！** |
| **LWT（遗嘱消息）** | 设备异常断线未发 `DISCONNECT` 时，由 Broker 代发 | 常配置主题 `devices/{id}/status`，载荷 `offline` + `Retained=true` |

##### Python `paho-mqtt` 带 LWT 与自动重连最小示例

```python
# mqtt_device_sim.py — 依赖 paho-mqtt（2.x 版本 CallbackAPIVersion 以官方文档为准）
import json, time
import paho.mqtt.client as mqtt

DEV_ID = "dev_001"
STATUS_TOPIC = f"devices/{DEV_ID}/status"
DATA_TOPIC = f"devices/{DEV_ID}/telemetry"

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=DEV_ID)
client.username_pw_set(DEV_ID, "REPLACE_WITH_UNIQUE_SECRET")
# 设置遗嘱：异常掉线时 Broker 自动发布 offline
client.will_set(STATUS_TOPIC, payload="offline", qos=1, retain=True)

client.connect("127.0.0.1", 1883, keepalive=60)
client.loop_start()
client.publish(STATUS_TOPIC, "online", qos=1, retain=True)

try:
    for i in range(5):
        payload = json.dumps({"ts": int(time.time()), "temp": 24.5 + i * 0.1, "hum": 56})
        client.publish(DATA_TOPIC, payload, qos=0, retain=False)
        time.sleep(2)
finally:
    client.publish(STATUS_TOPIC, "offline", qos=1, retain=True)
    client.loop_stop()
    client.disconnect()
```

**实操**：解释“为什么 `cmd/switch` 开灯指令如果误设了 `Retained=true`，设备半夜断电重启后会发生什么异常行为？”

### 第 6 课 数据格式选型（JSON vs Protobuf / CBOR）等 2 个连续主题

#### 1. 数据格式选型（JSON vs Protobuf / CBOR）

| 格式 | 可读性 | 典型体积（相同 3 测点） | 解析复杂度 | 适用链路 |
| :--- | :---: | :---: | :---: | :--- |
| **JSON** | 极高 | ~60–120 字节 | 极低（调试直观） | Wi-Fi / 以太网 / 4G、开发联调期 |
| **CBOR** | 二进制（自描述） | ~20–40 字节 | 低 | 受限 MCU、LoRa / NB-IoT |
| **Protobuf** | 二进制（需 `.proto` 定义） | ~12–25 字节 | 中（跨语言强类型） | 大规模云边同步、Sparkplug B |

**载荷设计基线**：
```json
{
  "v": 1,
  "ts": 1735200000000,
  "seq": 1024,
  "data": { "temp_c": 24.6, "hum_pct": 58.2, "bat_mv": 3920 }
}
```
加入 `v`（协议版本号，方便后续平滑扩展）、`ts`（UTC 毫秒时间戳，区分补传历史数据与当前数据）与 `seq`（递增序号，辅助服务端做 QoS 1 幂等去重与丢包统计）。

**实操**：对比 `{"temperature_celsius":25.3,"humidity_percent":58.2}` 与缩写版/二进制载荷在“10,000 台 NB-IoT 设备每天上报 144 次”场景下的月流量差异。

#### 2. 搭建本地 MQTT Broker（Mosquitto / EMQX + Docker）

本地调试可用 Docker 快速启动带密码鉴权与 ACL 的 **Eclipse Mosquitto**（资源极小）或 **EMQX**（带可视化看板与 SQL 规则引擎）。

##### 最小 Mosquitto ACL 规则示例（`acl.conf`）

```text
# 后台采集服务：仅可读所有设备遥测与状态，并下发指令
user backend_svc
topic read devices/+/telemetry
topic read devices/+/status
topic write devices/+/cmd/#

# 设备隔离模板：使用 %c（clientid）限制每台设备只能读写自身主题
pattern write devices/%c/telemetry
pattern write devices/%c/status
pattern read devices/%c/cmd/#
```

```bash
# 快速用 Docker 启动本地 Mosquitto（生产须启用 TLS 8883，禁公网暴露 1883）
docker run -d --name mosquitto-local -p 127.0.0.1:1883:1883 \
  -v "$PWD/mosquitto/config:/mosquitto/config" eclipse-mosquitto:2
```

**常见错误 vs 正确做法**：在配置文件里图省事写 `allow_anonymous true`，且端口映射写成 `"1883:1883"` 暴露在公网云服务器；正确做法是绑定 `127.0.0.1` 或内网网卡、禁匿名、配独立账号与 ACL 最小权限，公网接入必须走 **TLS 8883**。

**实操**：编写一条 ACL 规则，确保设备 `dev_a` 尝试向 `devices/dev_b/cmd/relay` 发布消息时被 Broker 直接拒绝。

### 第 7 课 ：时序数据库选型（InfluxDB / TimescaleDB / TDengine）`【核心必学】`

计算写入量：1 万台设备每 `5 秒` 上报 1 条 → `10000 ÷ 5 × 86400 = 1.728 亿行/天`。传统关系型数据库（MySQL/PostgreSQL 普通单表）在高频追加写入与时间范围聚合查询下会出现 B+ 树索引膨胀、写入抖动与磁盘迅速耗尽。

**分工原则**：
- **关系数据库（PostgreSQL / MySQL）**：存低频变更的台账元数据（用户、租户、设备型号、报警联系人、阈值配置）。
- **时序数据库（TDengine / TimescaleDB / InfluxDB）**：存高频时间序列点（时间戳 + 设备标签 + 数值指标），自带列式压缩（常达 5–10×）、按时间自动分区过期（TTL）与降采样窗口聚合。

| 场景 | 推荐组合 |
| :--- | :--- |
| 已有 PostgreSQL 栈、希望统一 SQL JOIN 业务表 | **TimescaleDB**（PG 插件） |
| 海量工业传感器/能源/车联网高吞吐写入 | **TDengine**（超级表模型） |
| 轻量个人监控、快速验证原型 | **InfluxDB** 或 SQLite 临时测试 |

**实操**：为一个“冷链物流平台”划分哪些表存关系库（如冷库台账、司机账号）、哪些数据存时序库（如每 10 秒箱温、湿度、经纬度）。

#### ESP32 入库的两条分支

| 路线 | 数据路径 | 适用判断 | 主要边界 |
| :--- | :--- | :--- | :--- |
| 本地智能家居 | ESP32 → MQTT → Home Assistant | 家庭现场联动、断外网仍要控灯告警 | HA 不是业务数据库，复杂报表与多租户 API 要另做 |
| 自研业务入库 | ESP32 → HTTP/MQTT → Spring Boot → MySQL | 设备台账、鉴权、SQL 查询与业务接口 | 不把 MySQL `3306` 暴露给设备或公网，应用层参数化写入 |

自研链路的建表、Token 校验、参数化 `JdbcTemplate`、ESP32 上报和联调命令见 [ESP32 第 33 课](../esp32-arduino-micropython-zero-to-master-course/ESP32零基础到精通_Arduino与MicroPython双栈创客实战教程.html#lesson-33)；本地智能家居落地见 [Home Assistant 全屋智能](../smarthome-ha-esphome-nodered-course/全屋智能与低代码IoT中枢_HomeAssistant_ESPHome_NodeRED与Matter实战教程.html)。

### 第 8 课 规则引擎、告警防抖与联动自动化等 2 个连续主题

#### 1. 规则引擎、告警防抖与联动自动化

若阈值逻辑写成简单的 `if temp > 30.0: send_sms()`，当现场温度在 `29.9℃` 与 `30.1℃` 之间反复波动时，系统会在短时间内发出上百条重复报警短信，导致严重告警疲劳。

**工业级告警防抖三件套**：
1. **迟滞回差（Hysteresis）**：触发线与恢复线分开，例如 `>= 30.5℃` 触发告警、`<= 29.0℃` 才标记恢复（中间 `1.5℃` 死区维持现状）。
2. **持续时间窗口（Duration / Debounce）**：要求连续 `3 次` 采样或持续 `60 秒` 越限才报警，过滤单次传感器飞点噪声。
3. **冷却抑制与恢复闭环（Cooldown + Clear）**：同类告警在未恢复前每 `15 分钟` 最多重复提醒 1 次；恢复正常时发送 1 条“已恢复”闭环通知。

```python
class TempAlarm:
    def __init__(self, high=30.5, low=29.0, needed=3, cooldown_s=900):
        self.high, self.low, self.needed, self.cooldown_s = high, low, needed, cooldown_s
        self.streak = 0
        self.active = False
        self.last_notify = 0.0

    def feed(self, temp: float, now: float) -> str | None:
        if not self.active:
            self.streak = self.streak + 1 if temp >= self.high else 0
            if self.streak >= self.needed:
                self.active, self.last_notify = True, now
                return "ALARM_OPEN"
        else:
            if temp <= self.low:
                self.active, self.streak = False, 0
                return "ALARM_CLEAR"
            if now - self.last_notify >= self.cooldown_s:
                self.last_notify = now
                return "ALARM_REPEAT"
        return None
```

**实操**：针对“冷库门未关告警”，写出包含开/关条件、延时持续时长与冷却提醒间隔的 3 条清晰规则。

#### 2. Home Assistant 开源智能家居联动

在个人与家庭场景中，不想受限于单一品牌云端停服或跨品牌隔离时，可在树莓派/小主机/NAS 上通过 Docker 部署 **Home Assistant**，利用 **MQTT / Zigbee2MQTT / Matter / ESPHome** 在纯局域网内纳管多品牌开关、传感器与空调。

- 断外网宽带时本地自动化仍毫秒级执行。
- 深度部署与 Zigbee 信道规划、Node-RED 编排见配套专题课（`smarthome-ha-esphome-nodered-course`）。

**实操**：列出家庭中 3 件智能设备，检查它们是否支持不经过外网云端的局域网控制协议（LAN/MQTT/Zigbee/Matter）。

## 阶段三：OTA、安全防入侵与工程落地（第 9–11 课）

### 第 9 课 OTA 远程固件升级与双分区防故障回滚等 2 个连续主题

#### 1. OTA 远程固件升级与双分区防故障回滚

设备分散部署在小区、楼宇或农田后，无法人工逐台接 USB 线刷机。**OTA（Over-The-Air）** 升级若设计不当，一次 Bug 或半途断电就可能让大批设备永久失联（“变砖”）。

##### A/B 双分区（Ping-Pong）安全回滚流程

```text
Flash 分区布局: [Bootloader (不在线改写)] | [Slot A: v1.0 (当前运行)
  ] | [Slot B: 备用区] | [NVS/数据区]
   步骤 1: 设备通过 HTTPS 下载 v1.1 固件包 → 写入 Slot B
步骤 2: 校验 SHA-256 哈希 + 验证非对称数字签名 (ECDSA/RSA) + 防降级
  版本号校验
   步骤 3: 切换启动标记指向 Slot B → 重启试跑 v1.1
步骤 4: v1.1 启动 → 成功连网 + 通过健康自检 → 调用 mark_app_valid()
  转正
└─ 若崩溃 / 看门狗复位 / 连不上云 → Bootloader 自动回滚启动 Slot A (
  v1.0)
```

**实操**：画出 A/B 双分区升级时，如果在“步骤 1 下载到 60% 突然断电”与“步骤 4 新固件 Wi-Fi 初始化死机”两种场景下分别如何自愈。

#### 2. 物联网 5 大安全风险与防护底线

历史上著名的 Mirai 僵尸网络正是利用全网大量保留默认弱口令的联网摄像头与路由器组成攻击集群。生产 IoT 系统必须守住 **5 条安全底线**：

| 风险点 | 典型事故 | 强制防护措施 |
| :--- | :--- | :--- |
| **1. 默认/共用弱口令** | 单台设备拆解泄露即影响全网 | 出厂一机一密，禁用 `admin/admin` 等默认账号 |
| **2. 明文传输被窃听篡改** | 局域网/公网抓包获取账号与指令 | 全链路启用 **TLS/MQTTS（8883）** 与证书校验 |
| **3. 暴露多余端口与调试口** | 公网扫描直连 Telnet/SSH/1883 | 关闭量产机调试串口/Telnet，防火墙最小端口放行 |
| **4. 越权横向控制** | 设备 A 向设备 B 的 `cmd/*` 发指令 | MQTT ACL 按 `clientid` 严格隔离，默认 `deny all` |
| **5. 未签名恶意固件刷写** | 中间人劫持 HTTP OTA 刷入后门 | HTTPS 下载 + 非对称数字签名验证 + 防降级 |

**实操**：自查家里或实验室的路由器、NAS 与监控摄像头，确认已关闭不必要的公网端口映射并修改出厂默认密码。

### 第 10 课 断网续传、本地环形缓冲与时钟同步（NTP）等 3 个连续主题

#### 1. 断网续传、本地环形缓冲与时钟同步（NTP）

车库、冷链车、矿井与野外大棚经常出现短时网络中断。可靠设备需要在断网期间持续采集，在恢复后有序补传：
- **本地环形缓冲（Ring Buffer）**：在 Flash / SD 卡 / LittleFS 划出固定容量分区，网络中断时追加写入；写满时覆盖最旧历史（保留最新趋势，不写崩文件系统）。
- **重连退避与限速补传**：断网恢复瞬间若 1 万台设备同时齐刷刷重连并瞬间倾泻历史包，会冲垮 Broker。必须使用 **指数退避 + 随机抖动（Jitter）**（如 `2s, 4s, 8s...` 加 `0–30%` 随机偏移）并限制补传速率。
- **NTP 时钟同步**：既保证日志与补传数据拥有准确时间序，也确保 **TLS 证书有效期校验**（若设备时间停留在出厂 `1970` 年会导致 TLS 握手直接失败）。

**实操**：说明如果客户端重连代码写成 `while not connected: connect()`（零延时死循环重试），对服务器与设备电池分别有什么危害。

#### 2. 工业物联网常用协议鸟瞰（Modbus / OPC UA / CAN）

工业与车载存量设备通常不直接跑 MQTT，而是使用各自领域的现场总线协议：
- **Modbus RTU/TCP**：极简主从寄存器读写（电表、温控器、中小 PLC 主力），无语义无加密。
- **OPC UA**：带信息模型、单位语义与 TLS/X.509 认证的现代工业标准（默认端口 `4840`）。
- **CAN / CAN FD**：强抗干扰车载与机器人差分总线，支持多主仲裁。

工程上由 **边缘网关** 完成南向采集（Modbus/CAN/OPC UA）与北向转换（MQTTS/Sparkplug B 上云）。

**实操**：梳理“南向协议”与“北向协议”各自常见的 3 个代表协议及使用场景。

#### 3. 数字孪生与 Web 实时监控看板

配合 **[React + ECharts](../react-nextjs-echarts-course/React19_Nextjs与ECharts全栈教程.html)** 或 WebSocket/SSE 可构建实时设备看板。前端工程化三条要点：
1. **降频推送**：人类肉眼不需要毫秒级跳动的数字，大屏指标刷新合并降频到 `2–5 秒`，防止浏览器内存飙升与后端连接过载。
2. **明确离线与数据过期态**：若某设备超过 `3×心跳周期` 未更新，界面必须显式标灰为 `OFFLINE / STALE`，绝不把 2 小时前的 `25.0℃` 伪装成“当前正常”。
3. **曲线抽稀**：跨天/跨月查询时调用时序库降采样接口（如按 5 分钟或 1 小时均值），避免一次往前端塞 10 万个点。

**实操**：为一个智能温室监控页规划 4 张顶部核心 KPI 卡、2 张趋势折线图与 1 张告警事件表。

### 第 11 课 现场排障三板斧（二分隔离 / 串口日志 / 抓包）等 3 个连续主题

#### 1. 现场排障三板斧（二分隔离 / 串口日志 / 抓包）

设备连不上云端时，按 **从底层到应用层** 的二分隔离法逐段定位，避免盲目改代码：

| 步骤 | 排查层 | 验证动作与关键线索 |
| :---: | :--- | :--- |
| **1** | 物理与供电 | 万用表测 `3.3V/5V` 稳定度；看串口有无反复 `Brownout detector` 或看门狗复位 |
| **2** | 网络与 DNS/NTP | 串口看是否拿到 IP、能否解析域名、`time()` 是否已离开 `1970` 年 |
| **3** | 服务端二分隔离 | 用电脑 **MQTTX** 填同一组账号密码连同一 Broker，验证是“云端配置/ACL 错”还是“端侧代码错” |
| **4** | TLS 与 MQTT 鉴权 | 查证书 CA 是否匹配、MQTT 返回码（如 `0x86` 密码错 / `0x87` ACL 拒绝 / `0x8E` clientid 冲突互踢） |
| **5** | 数据解析与入库 | 核对 JSON 字段拼写、时间戳单位（秒 vs 毫秒）与规则引擎丢弃日志 |

**实操**：当发现某台 ESP32 每隔 3 秒反复断开重连并伴随 `0x8E (Session taken over)` 时，第一时间该核查哪项配置？

#### 2. IoT 职业方向与求职准备

物联网常见三大技术岗位及能力侧重：

| 岗位方向 | 核心技术栈 | 代表作品建议 |
| :--- | :--- | :--- |
| **嵌入式端侧开发** | C/C++、FreeRTOS、ESP32/STM32、I2C/SPI/UART/DMA、低功耗、OTA | 带 BLE 配网 + 深度休眠实测 + A/B OTA 的实物节点 |
| **IoT 云平台后端** | Go/Java/Python、EMQX 集群、MQTT ACL、Kafka、TDengine/TimescaleDB | 支撑模拟万级连接压测、设备影子与三段式 ACK 控端平台 |
| **工业物联网实施/网关** | RS-485、Modbus RTU/TCP、OPC UA、Linux 网关、IT/OT 网络隔离 | 多电表点表驱动采集 + SQLite 断网续传 + 能耗看板 |

**实操**：明确自己现阶段最倾向主攻哪个方向，并列出未来 30 天要补齐的 3 项最小技能项。

#### 3. 毕业实战：最小完整 IoT 温湿度告警闭环

无硬件阶段也能用 **Python 模拟器** 完整跑通生产级架构闭环：
1. **端侧模拟器**：并发模拟 10 台设备（独立 `client_id` 与独立密码），每 5 秒发带 `ts`/`seq` 的温湿度 JSON 至本地 Mosquitto，并配 `LWT` 遗嘱主题 `devices/{id}/status`。
2. **后端消费与入库**：订阅 `devices/+/telemetry` 与 `devices/+/status`，校验格式并批量写入 SQLite/TimescaleDB。
3. **规则告警模块**：接入第 8 课带回差、持续时长与冷却窗口的 `TempAlarm`。
4. **控制与可视化**：做简易 Web 页展示实时值、离线状态（杀掉某个模拟进程验证 LWT 变灰）与下发控制指令。
5. **硬件替换**：后续购入 ESP32 开发板，按完全相同的主题与 JSON 协议替换其中一个模拟节点。

**实操**：先写一份 10 行以内的协议规范草稿，涵盖上报主题、状态/遗嘱主题、指令主题（`Retained=false`）与 JSON 字段单位。

##### Lv1｜零基础最小版（10 分钟跑通）

做什么：不装 Broker 也能用 Python 3.12+ 标准库跑通“模拟设备上报 → 校验 → SQLite 幂等入库 → 回差告警”，先验证协议和状态机，再接真实 MQTT。

1. 建文件并确认版本：
```powershell
mkdir iot-temp-loop
cd iot-temp-loop
python --version
```

2. 保存 `temp_loop.py`：
```python
import json
import sqlite3


DB = sqlite3.connect(":memory:")
DB.execute("""
CREATE TABLE telemetry (
  device_id TEXT NOT NULL,
  seq INTEGER NOT NULL,
  ts INTEGER NOT NULL,
  temp_c REAL NOT NULL,
  humidity REAL NOT NULL,
  PRIMARY KEY (device_id, seq)
)
""")


def ingest(raw: str) -> str:
    # 先校验字段与单位，拒绝缺少 ts/seq 的脏报文
    payload = json.loads(raw)
    required = {"device_id", "seq", "ts", "temp_c", "humidity"}
    if set(payload) != required or not 0 <= payload["humidity"] <= 100:
        raise ValueError("invalid telemetry schema")
    # 以 device_id + seq 作为幂等键，重复投递不会写两条
    DB.execute(
        "INSERT OR IGNORE INTO telemetry VALUES (?, ?, ?, ?, ?)",
        (payload["device_id"], payload["seq"], payload["ts"],
         payload["temp_c"], payload["humidity"]),
    )
    return "alarm" if payload["temp_c"] >= 32.0 else "normal"


frames = [
    json.dumps({"device_id": "lab-01", "seq": 1, "ts": 1735689600,
                "temp_c": 33.4, "humidity": 61.0}),
    json.dumps({"device_id": "lab-01", "seq": 1, "ts": 1735689600,
                "temp_c": 33.4, "humidity": 61.0}),
    json.dumps({"device_id": "lab-01", "seq": 2, "ts": 1735689660,
                "temp_c": 24.8, "humidity": 55.0}),
]

results = [ingest(frame) for frame in frames]
count = DB.execute("SELECT COUNT(*) FROM telemetry").fetchone()[0]
print(f"results={results} rows={count}")
```

3. 运行并核对：
```powershell
python temp_loop.py
```

预期输出：`results=['alarm', 'alarm', 'normal'] rows=2`。第二次重复的 `seq=1` 被主键忽略，但函数仍返回告警级别，便于上游确认处理结果。

故意改错：把 `CREATE TABLE` 的 `PRIMARY KEY (device_id, seq)` 删掉，再运行会得到 `rows=3`，重复消息被当成新数据。修法是保留联合主键，并在入库前同时校验 `seq` 单调性。

##### Lv2｜进阶升级（正规大厂分层结构）

```text
iot-temp-guard/
├── firmware/       # 端侧采样、LWT 与断网环形缓存
├── gateway/        # MQTT 主题白名单与报文校验
├── services/       # 回差告警、冷却窗口与幂等入库
├── storage/        # SQLite/时序库迁移、索引与备份
├── api/            # 只读看板与受控命令接口
├── deploy/         # 本地 Broker ACL、TLS 与 compose
└── tests/          # 模拟设备、断网和重复投递用例
```

职责边界：`gateway` 不写业务规则，`services` 不直接碰 MQTT，`storage` 统一走参数化 SQL，换 Broker 或数据库时只改适配层。

关键增量：告警要同时满足“连续确认 + 回差恢复 + 冷却窗口”，避免温度在阈值附近抖动造成告警风暴。

```python
from dataclasses import dataclass


@dataclass
class TempAlarm:
    high_c: float = 32.0
    low_c: float = 28.0
    confirm: int = 3
    cooldown_s: int = 300

    def __post_init__(self) -> None:
        self.hot_run = 0
        self.active = False
        self.last_sent = -10**9

    def update(self, temp_c: float, now_s: int) -> str:
        # 只有连续 confirm 个高值样本才真正触发，过滤单点毛刺
        self.hot_run = self.hot_run + 1 if temp_c >= self.high_c else 0
        if not self.active and self.hot_run >= self.confirm:
            if now_s - self.last_sent >= self.cooldown_s:
                self.active = True
                self.last_sent = now_s
                return "TRIGGER"
        # 温度回到低阈值以下才恢复，形成回差
        if self.active and temp_c <= self.low_c:
            self.active = False
            return "CLEAR"
        return "HOLD" if self.active else "IDLE"


alarm = TempAlarm(confirm=2, cooldown_s=60)
print([alarm.update(t, now) for t, now in
       [(33, 0), (34, 10), (33, 70), (32, 71), (27, 80), (33, 90), (34, 100)]])
```

预期输出：`['IDLE', 'TRIGGER', 'HOLD', 'HOLD', 'CLEAR', 'IDLE', 'TRIGGER']`。把 `low_c` 改到 `31.0` 后会在 `32°C` 提前恢复，说明回差宽度必须按传感器误差和现场热惯性调参。

##### Lv3｜准上线加固（Production Readiness Gate）

- 身份与网络：每个设备独立 `client_id`、账号和 ACL；Broker 仅开 TLS `8883`，严禁匿名登录或把 `1883` 裸露到公网。
- 密钥与配置：设备口令、签名密钥和数据库连接串只走环境变量/密钥管理，仓库保留 `.env.example` 与 `.gitignore`。
- 可观测性：日志带 `device_id`、`seq`、`request_id` 与告警状态迁移；看板提供 `/healthz`，异常字段（位置、账号）写入前脱敏。
- 幂等与容错：入库使用参数化 SQL 和 `(device_id, seq)` 唯一键；断网缓存设容量上限与过期删除，恢复后限速补传，过期控制命令直接丢弃。
- 安全控制：下发开关命令带签名、短 `ttl_s`、二次确认与审计记录；权限默认只读，控制接口限流并保留撤销入口。
- 发布与回滚：迁移脚本先在备份库演练，配置和固件均可回滚到上一稳定版；压测覆盖重复投递、Broker 重启与磁盘写满。

可测验收：① 断网 10 分钟后恢复，补传数据不重复且时间戳连续；② 连续注入 20 次单点超温，告警触发次数符合确认门槛。
简历写法：完成 10 台模拟设备接入与 SQLite 幂等告警闭环，断网 10 分钟补传 600 条数据零丢失、重复写入 0 条。

## 阶段四：智能终端联动扩展（紫外线、开关、摄像头与 Android 控制，第 12–13 课）

> **深度专修衔接**：想从零构建带**离线状态机仿真器、ESP32 安全状态机代码与 Kotlin/Compose Android 控制 App** 的完整工程，请继续精读 **[物联网智能硬件与 Android 手机控制实战（28 课 + 3 附录）](../iot-smart-control-camera-uv-android-course/物联网智能硬件与Android手机控制实战_摄像头_紫外线_安全联锁与开关教程.html)**。

### 第 12 课 紫外线监测与 UV-C 杀菌灯安全联锁等 3 个连续主题

#### 1. 紫外线监测与 UV-C 杀菌灯安全联锁

不同波段紫外线的传感器选型与安全风险差异极大：
- **UVA（315–400 nm）**：导致晒黑与老化。
- **UVB（280–315 nm）**：导致晒伤。
- **UV-C（100–280 nm，常见 254 nm）**：用于杀菌，但直接照射会严重灼伤角膜与皮肤。

**选型与安全红线**：
1. 户外/阳台测 UV 指数可选 `LTR-390` 或 `VEML6075`（I2C 3.3V），**它们对 254 nm UV-C 不敏感且普通玻璃会衰减紫外线**，不能用于 UV-C 剂量核验。
2. **UV-C 杀菌灯禁止仅靠手机 App 按钮通断裸露灯管**：必须具备 **多层硬件失效安全联锁（Fail-Safe）**——常闭（NC）门磁硬件串联切断供电线圈（开门或断线即熄灭） + 24GHz 毫米波雷达/PIR 有人即断 + 启动前撤离倒计时蜂鸣 + 独立硬件看门狗/定时器硬超时关断。

**实操**：解释为什么在安全联锁电路里“常闭（NC）门磁断线即断开电源”比“常开（NO）门磁”更符合故障导向安全（Fail-Safe）原则。

#### 2. 开关执行器选型速查（MOS / 光耦继电器 / SSR / 智能插座）

| 器件 | 适合负载 | 关键工程注意 |
| :--- | :--- | :--- |
| **逻辑电平 N-MOSFET** | 5V/12V 直流 LED、风扇、小水泵 | 静音无触点可 PWM 调光；感性负载必反向并续流二极管 |
| **光耦隔离机械继电器** | 低频通断直流/交流负载 | 注意模块高/低电平有效；MCU 初始化应先写 `RELAY_OFF` 再 `pinMode(OUTPUT)` 防上电误吸合 |
| **过零 SSR 固态继电器** | 频繁通断的交流阻性负载 | 大电流须配散热片；击穿故障常表现为常通，不可单独承担高危负载关断 |
| **3C 成品智能插座** | 家用 220V 台灯与小家电 | 零基础最安全选择，外壳绝缘且无裸露强电接线 |

**实操**：画出用 ESP32（3.3V GPIO）通过 N-MOSFET 控制 12V 直流小风扇时，栅极串联电阻、下拉电阻（防上电浮空误转）与续流二极管的连接关系。

#### 3. 摄像头控制联动与协议分离原则

同时包含传感器控制与视频画面的系统，遵循 **“信令走 MQTT、画面走 HTTP/RTSP”** 的解耦原则：
- **控制与状态信道（MQTT）**：温湿度、UV 读数、开关状态、抓拍触发命令、告警事件。
- **媒体数据信道（HTTP / RTSP）**：单张抓拍图片（`/capture`）或按需打开的实时流（MJPEG / RTSP / WebRTC）；切至手机后台立即断流释放带宽与端侧内存。

**控制指令防重放结构示例**：
```json
{
  "cmd_id": "c-20261230-001",
  "action": "SWITCH_SET",
  "target": "grow_light",
  "value": true,
  "ts": 1735200000,
  "ttl_s": 10
}
```
全部 `cmd/*` 下行指令主题必须设置 **`Retained = false`**，端侧校验 `abs(now - ts) <= ttl_s` 且未重复处理过 `cmd_id`，防止停电重连后旧“开启”指令自动复播。

**实操**：检查自己的控制指令 JSON，确认是否包含 `cmd_id`、`ts`、`ttl_s` 以及端侧去重缓存逻辑。

### 第 13 课 ：Android 手机控制端接入（Kotlin + BLE 配网 + MQTT）`【进阶精通】`

现代 Android IoT 控制端推荐采用 **Kotlin + Jetpack Compose + `ViewModel/StateFlow`** 单向数据流架构：
1. **BLE 配网权限合规**：Android 12+ 动态申请 `BLUETOOTH_SCAN`（无定位需求时声明 `neverForLocation`）与 `BLUETOOTH_CONNECT`，连接后安全写入 Wi-Fi 凭证；完成后立即释放 GATT 并停止扫描。
2. **拒绝盲目乐观更新**：用户点击开关后，UI 进入 `Pending...` 状态等待设备回传真实 `state` JSON 才切换为开/关图标；高风险操作（如启动消毒设备）弹窗二次确认，**急停按钮一键直发、不设确认弹窗且视觉高亮**。
3. **通知与凭证安全**：Android 13+ 申请 `POST_NOTIFICATIONS` 权限接收告警；禁止把 MQTT 密码或私钥明文拼入 URL 或硬编码进 APK，敏感凭证走服务端临时签发或 Android Keystore。

**实操**：绘出手机控制界面草图，明确“设备离线时禁用启动按钮”“显示最后上报时间戳”“急停按钮独立置顶”三项交互规则。

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：MQTT 常用主题与通配符规则

| 写法 | 匹配范围 |
| :--- | :--- |
| `home/living/temp` | 精确匹配客厅温度 |
| `home/+/temp` | 匹配任意单个房间的温度（`+` 单层） |
| `home/#` | 匹配 `home/` 下任意多级子主题（`#` 仅可放末尾） |

#### 附录 B：IoT 工程安全检查清单

- [ ] 每台设备具备独立凭证或证书，无全批次共用默认密码
- [ ] 全链路开启 MQTTS/TLS 加密并正确校验服务端证书与设备时间
- [ ] MQTT ACL 按 `clientid` 最小权限隔离发布与订阅，兜底默认拒绝
- [ ] OTA 具备非对称数字签名、防降级校验与 A/B 分区自动回滚
- [ ] 强电（220V/380V）与高危负载（UV-C、电热、电机）具备硬件隔离、3C 认证或物理安全联锁

#### R3 定向补强 · iot-internet-of-things-course

##### 最小实践闭环：一件离线仍能工作的环境监测器
用教学传感器/模拟数据记录温度、湿度与门磁，先写设备时基、采样周期和异常定义。网络正常时批量上传，断网至少保留有限时长并标注时间来源；恢复后带设备/序列号去重，命令有唯一 ID 与超时，执行结果真实回报。OTA 使用签名、版本与回滚槽，掉电不砖，凭据每台独立并能在出售/退役时作废。完成证据包括电量或供电预算、传感器误差、缓存上限、时钟漂移、断网/重启/重复消息、弱网与升级失败恢复、隐私同意与最少采集；没有硬件时用可替换模拟后端，明确未测电气与射频，不能把网页图表当设备上线。

## 工程要点与常用工具

### 一、3 条核心工程要点

1. **无人值守设备必须具备自愈能力**：标配硬件看门狗（Watchdog）+ 指数退避带抖动重连 + 断网本地缓存补传 + A/B 双分区回滚 OTA。
2. **低功耗设备以仪器实测电流为准**：一个忘记关断的 LED、误选的高静态电流 LDO 或浮空引脚，都可能将理论数月续航压缩至数天。
3. **安全基线从第一天落地**：一机一密、TLS 8883、严格 ACL，禁止将明文 `1883` 或管理台直接暴露至公网。

### 二、常见故障复盘与排查顺序

> 高频事故：Broker 裸露公网且全部设备共用同一密码导致越权接管；电池设备遗漏外设断电控制导致数天耗尽；断网恢复后无退避随机抖动导致大量设备并发重连打垮接入层。排查顺序：① 立即关闭公网明文端口并切 TLS + 一机一密 ACL；② 端侧增加指数退避与随机抖动重连及低功耗电流排查；③ 为固件补充签名验真与双分区自动回滚。

### 三、常用工具组合

- **MQTTX**：跨平台 MQTT 调试、主题订阅与 ACL 验证。
- **EMQX / Mosquitto**：本地 Docker 快速搭建消息代理联调环境。
- **PPK2（功耗分析仪）**：精准捕捉微安级休眠电流与发射峰值毛刺。
- **VS Code + PlatformIO**：固件开发、编译烧录与串口监控主力环境。

> **落地顺序**：协议精简选 MQTT（QoS + LWT + 非 Retained 指令）→ 功耗实测抓漏电 → 上线前必验断网/掉电/重启自恢复与安全隔离。


### 精通级毕业验收项目与交付标准（物联网 IoT 全链路零基础到工程实战教程（26 课 + 2 附录））

- **综合实战任务**：打通「采集 → 协议上报 → 云端/本地存储 → 下行控制 → 断网重连与 OTA」最小链路。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：留存本地安全模式，防远程指令误触发高危执行器。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 断网 5 分钟恢复后不丢关键状态、不无限重连打爆服务端 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 证书/密码写死固件源码且无唯一设备身份与回滚分区 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
