# 全屋智能与低代码 IoT 中枢：Home Assistant、ESPHome、Zigbee2MQTT、Node-RED 与 Matter 实战（26 课 + 3 附录）


> **课程衔接**：硬件接线与 MQTT 原理见 [物联网 IoT 全链路](../iot-internet-of-things-course/物联网IoT_全链路零基础到工程教程.html) 与 [智能硬件·UV·开关·Android 控制](../iot-smart-control-camera-uv-android-course/物联网智能硬件与Android手机控制实战_摄像头_紫外线_安全联锁与开关教程.html)；无线协议底层对比见 [短距与广域无线协议全景](../wireless-lpwan-nfc-uwb-rf-course/短距与广域无线协议全景_NFC_UWB_Thread_Matter_LoRa教程.html)。

> **强电与安全红线**：`220V / 380V` 强电接线须由持应急管理部特种作业操作证人员执行，施工严格遵守“停电 → 验电（先验好笔→测无电→复测笔）→ 接地 → 挂牌上锁（LOTO）→ 防护”。无证学习者仅操作 `3.3V / 5V / 12V` 低压直流开发板与通过 **3C 认证** 的成品智能插座/开关。软件版本、容器标签及集成字段以各项目官方最新文档为准。

## 阶段一：全屋智能架构与本地部署（第 1–6 课）

### 第 1 课 `【零基础必修】` 什么是「本地优先」？为何优先选择 Home Assistant

云端智能家居把指令绕道互联网发往厂商服务器。一旦宽带中断、DNS 异常或厂商停服，整屋设备同时失联。**本地优先（Local-First）** 把中枢 Home Assistant（HA）部署在家庭主机或 NAS 上，状态采集与自动化全部在内网毫秒级完成，断外网照常运行。

**类比**：云端方案像“开卧室灯要打电话请示异地物业”；本地优先像“前台就在自家客厅，直接拉电闸”。

#### 全屋智能本地优先参考架构

```text
[传感器/开关层]            [无线协调/接入层]            [本地中枢层 · Docker/OS]              [交互与远程层]
Zigbee 门磁/插座 ──────► USB 协调器 (Zigbee2MQTT) ─┐
Wi-Fi/ESPHome 节点 ────► 局域网 Native API (6053) ─┼──► Home Assistant (8123) ◄──► Lovelace 手机/平板看板
Matter/Thread 设备 ────► OTBR / mDNS (5353) ───────┼──► Mosquitto MQTT (1883/8883)
BLE 温湿度/门锁 ───────► ESP32 Bluetooth Proxy ────┘    Node-RED (1880) · 复杂流编排
                                                               │
                                                   WireGuard / Tailscale VPN (禁裸露端口)
```

#### 核心术语速查表

| 术语 | 大白话定义 | 例子 |
| :--- | :--- | :--- |
| **HA** | 开源本地智能家居中枢 | `http://192.168.1.50:8123` |
| **Broker** | MQTT 消息代理（邮局中转） | Mosquitto / EMQX |
| **协调器** | USB Zigbee/Thread 无线收发器 | CC2652P / EFR32MG21 |
| **ESPHome** | YAML 声明自动编译 ESP32 固件 | 温湿度 + 雷达节点 |
| **Node-RED** | 浏览器拖拽流程图自动化引擎 | 多条件延时 + 冷却告警 |
| **Matter / Thread** | 跨厂商应用语言 / 低功耗 Mesh | 跨 Apple / HA 共享 |

#### 两条技术路线：本地自动化与自研入库

| 分支 | 数据路径 | 最适合 | 要补的工程能力 |
| :--- | :--- | :--- | :--- |
| Home Assistant 本地自动化 | ESP32 → MQTT → HA | 现场联动、断外网仍控制、接入多品牌设备 | 复杂业务台账、多租户 API 与定制报表 |
| Spring Boot + MySQL 自研入库 | ESP32 → HTTP/MQTT → Spring Boot → MySQL | 设备鉴权、业务接口、SQL 查询与后台管理 | 现场实时联动、设备生态与断网自治 |
| 混合方案 | HA 负责现场控制；Spring Boot 负责台账、报表与业务集成 | 既要本地可靠，又要业务系统留档 | 明确两边身份、数据主权、时钟与故障降级 |

自研入库完整链路见 [ESP32 第 33 课](../esp32-arduino-micropython-zero-to-master-course/ESP32零基础到精通_Arduino与MicroPython双栈创客实战教程.html#lesson-33)。

#### 主流开发工具与调试环境

| 工具 | 用途 | 选型建议 |
| :--- | :--- | :--- |
| **VS Code** | 编辑 YAML、Compose 与 Node-RED JSON | 装 `YAML`、`Home Assistant Config Helper`、`PlatformIO` 插件；不用记事本 |
| **Docker Compose** | 编排 HA、Mosquitto、Z2M、Node-RED | 便于卷持久化、升级与回滚 |
| **MQTTX** | MQTT 发布/订阅与原始 JSON 调试 | 排查 Z2M 报文与 Retain/LWT |
| **Portainer / Dockge** | 可视化管理容器日志与启停 | 家庭服务器日常运维 |

先用下面这个 **100% 离线全屋智能配置实验室**体验生成 HA 自动化 YAML、ESPHome 节点配置和协议选型：

<!-- WIDGET:ha_automation_builder -->

**实操**：在实验室切到「协议选型器」，确认纽扣门磁（电池低功耗）和零火墙壁开关（常供电需中继）各自推荐的协议；在本机创建 `~/smarthome/{ha_config,mosquitto,zigbee2mqtt,nodered}` 目录骨架。

### 第 2 课 `【零基础必修】` 主机选型对比：树莓派 vs N100 小主机 vs 群晖/NAS

选择硬件看 **稳定性、存储寿命、USB 稳定性与功耗**。HA 持续写入内置数据库（Recorder），劣质存储易在数月内损坏。

| 方案 | 功耗 | 建议存储 | 适用场景 | 注意 |
| :--- | :---: | :---: | :--- | :--- |
| 闲置笔记本 / 旧主机 | 10–25W | 自带 SSD | 零成本试水 | 关休眠、设来电自启 |
| Intel N100 小主机 | 6–15W | SSD | 主力推荐：并行 HA + MQTT + Frigate + Node-RED | 选带 USB 2.0 口机型 |
| 树莓派 4 / 5 | 4–8W | USB-SATA SSD | 轻量入门 | 避免长期高频写劣质 TF 卡 |
| NAS Docker | 按整机 | SSD 池 | 已有 7×24 NAS | 核实 USB 透传稳定性 |

**典型错误 vs 正确做法**：长期跑在无牌 TF 卡且无备份 → 改 SSD + 异地备份；笔记本合盖休眠 → 关闭休眠并绑静态 DHCP（路由器自动发 IP 的机制）；协调器直插 USB 3.0 口 → 用 **1–1.5 m USB 2.0 延长线**拉离机身避 2.4GHz 干扰。

**实操**：确定部署主机、静态 IP（如 `192.168.1.50`）、USB 协调器数与备份盘。

### 第 3 课 `【核心必学】` Docker Compose 5 分钟部署 Home Assistant + Mosquitto

家庭智能中枢推荐用 **Docker Compose** 统一编排。所有服务状态持久化在宿主机挂载目录，升级镜像只需 `pull` 后重建容器，不会丢失任何配置与历史数据。镜像标签与字段变更请以各官方最新文档为准。

#### `compose.yaml` 基线模板

```yaml
services:
  homeassistant:
    image: ghcr.io/home-assistant/home-assistant:stable
    container_name: homeassistant
    network_mode: host # 支持 mDNS 自动发现 HomeKit/Matter
    restart: unless-stopped
    environment:
      - TZ=Asia/Shanghai
    volumes:
      - ./ha_config:/config
      - /etc/localtime:/etc/localtime:ro

  mosquitto:
    image: eclipse-mosquitto:2
    container_name: mosquitto
    restart: unless-stopped
    ports: ["1883:1883"]
    volumes:
      - ./mosquitto/config:/mosquitto/config
      - ./mosquitto/data:/mosquitto/data
      - ./mosquitto/log:/mosquitto/log

  zigbee2mqtt:
    image: koenkk/zigbee2mqtt:latest
    container_name: zigbee2mqtt
    restart: unless-stopped
    depends_on: [mosquitto]
    ports: ["8080:8080"]
    volumes:
      - ./zigbee2mqtt/data:/app/data
      - /run/udev:/run/udev:ro
    devices:
      - /dev/serial/by-id/usb-REPLACE_COORDINATOR:/dev/ttyACM0

  nodered:
    image: nodered/node-red:latest
    container_name: nodered
    restart: unless-stopped
    ports: ["1880:1880"]
    environment: [TZ=Asia/Shanghai]
    volumes: ["./nodered/data:/data"]
```

#### Mosquitto 最小认证配置（`mosquitto/config/mosquitto.conf`）

```text
persistence true
persistence_location /mosquitto/data/
log_dest file /mosquitto/log/mosquitto.log
listener 1883
allow_anonymous false
password_file /mosquitto/config/passwd
acl_file /mosquitto/config/acl
```

启动前生成账号（容器内执行，避免明文匿名访问）：

```bash
# 替换 <user> 为 ha / z2m / nodered，交互输入强密码
docker run --rm -v "$PWD/mosquitto/config:/mosquitto/config" eclipse-mosquitto:2 \
  mosquitto_passwd -c /mosquitto/config/passwd ha
docker compose up -d
docker compose ps
```

**排障（容器异常/搜不到设备）**：① `ls -l /dev/serial/by-id/` 确认协调器存在且未被 ModemManager 占用；② 检查 `network_mode: host` 与防火墙放行局域网 `8123/1883`；③ 查 `docker logs mosquitto` 与 `homeassistant`。

**实操**：解释桥接模式为何会影响 mDNS 发现；用 `mosquitto_passwd` 建立 `ha` 与 `z2m` 两个独立账号。

### 第 4 课 `【核心必学】` 核心概念四件套：Integration、Device、Entity、Service/Action

HA 数据模型分四层：

```text
Integration（集成驱动）──► Device（物理设备）──► Entity（单点位实体） / Action（执行动作）
```

| 概念 | 职责 | 示例 |
| :--- | :--- | :--- |
| **Integration** | 协议/品牌驱动对接 | `MQTT`、`ESPHome`、`Matter` |
| **Device** | 聚合同一硬件信息与房间 | `客厅智能插座-01` |
| **Entity** | 可读状态或可写点位（`state` + `attributes`） | `sensor.living_temp`（`24.5°C`） |
| **Action / Service** | 下发指令或调用能力 | `light.turn_on`、`notify.mobile_app_phone` |

常用域：`sensor.*` / `binary_sensor.*`（只读）、`switch.*` / `light.*` / `climate.*` / `cover.*` / `fan.*`（控制）、`input_boolean.*` / `input_number.*` / `timer.*`（辅助）。

**避坑**：自动化优先引用语义化 `entity_id`（如 `light.living_main`），少用易变的 `device_id`；更换硬件后将新实体改回原 ID 即可零改动接管。

**实操**：拆解一台“计量智能插座”，列出开关、功率、电压、累计电量 4 个实体 ID 及所属域。

### 第 5 课 `【核心必学】` `secrets.yaml` 与目录结构：把密钥与配置彻底分离

HA 配置目录 `/config` 应按职责拆分，便于 Git 版本管理（仅同步脱敏配置）与排查问题。

#### 推荐 `/config` 目录结构

```text
ha_config/
├── configuration.yaml       # 主入口（使用 !include 拆分模块）
├── automations.yaml         # UI/YAML 自动化
├── scripts.yaml             # 可复用动作脚本
├── scenes.yaml              # 场景快照
├── secrets.yaml             # 仅本地保存的真实密码/Token（写入 .gitignore）
├── secrets.example.yaml     # 脱敏模板（可入库）
├── packages/                # 按功能拆包（如 climate.yaml、energy.yaml）
└── .gitignore               # 忽略 secrets.yaml、*.db*、.storage/、backups/
```

#### `configuration.yaml` 精简与 Recorder 瘦身示例

```yaml
default_config:
homeassistant:
  name: Home
  unit_system: metric
  time_zone: Asia/Shanghai
  packages: !include_dir_named packages
recorder:
  purge_keep_days: 14
  commit_interval: 10
  exclude:
    domains: [updater, media_player]
    entity_globs: ["sensor.*_linkquality", "sensor.*_uptime"]
```

`secrets.example.yaml` 模板：

```yaml
mqtt_user: "REPLACE_MQTT_USER"
mqtt_password: "REPLACE_STRONG_PASSWORD"
wifi_ssid: "REPLACE_WIFI_SSID"
wifi_password: "REPLACE_WIFI_PASSWORD"
```

**避坑**：不要将含密码、RTSP 账号或 Long-Lived Token 的 YAML 提交至公开仓库。全部改用 `!secret` 引用并加入 `.gitignore`，误提交后立刻吊销轮换凭据。

**实操**：建立 `secrets.example.yaml` 与 `.gitignore`，并配置 `recorder.exclude` 过滤至少 2 类高频诊断实体。

### 第 6 课 `【核心必学】` 物理双控保底原则：断网或 HA 宕机时家人正常开关灯

**全屋智能可用性底线**：中枢服务器维护、升级或故障时，基本照明、门窗开关与采暖仍必须可由物理按键直接操作。

| 层级 | 离线表现 | 实现方式 |
| :--- | :--- | :--- |
| **第一层（物理硬保底）** | 主机断电、路由器故障时照明依然可用 | 零火线智能开关内部物理按键直接驱动继电器（**解耦模式慎用**） |
| **第二层（无线直绑 Direct Binding）** | HA 宕机但电源正常时双控仍联动 | 无线双控面板与主开关在 Zigbee/Matter 层直接 Bind，不绕行 HA |
| **第三层（中枢自动化）** | HA 正常运行时叠加精细体验 | 夜间低亮度、雷达延时关灯、离家全关 |

**常见误区对比**：
- 错误：用“普通无线贴墙开关 + 吸顶灯智能电源解耦”，把双控完全写在 HA 自动化里——服务器重启时全屋摸黑。
- 正确：灯具供电回路保留实体零火开关，无线贴片与主开关优先做 **Zigbee Direct Binding** 或 **ESPHome 本地 `on_press` 直控继电器**；仅把“观影模式/睡眠全关”等增强逻辑放在 HA。

**实操**：梳理家中客厅、主卧、卫生间、玄关四个区域，标注在“拔掉 HA 主机网线与电源”场景下是否仍可通过墙面物理开关完成开闭灯。

## 阶段二：ESPHome 免写 C++ 玩转 DIY 硬件（第 7–11 课）

### 第 7 课 `【零基础必修】` ESPHome 是什么？15 行 YAML 替代 300 行 Arduino 代码

手写 Arduino/ESP-IDF 固件通常需要自己维护 Wi-Fi 断线重连、MQTT 协议封装、OTA 刷写界面与传感器驱动库。**ESPHome** 采用声明式 YAML：描述芯片型号、引脚与传感器组件后，它自动生成 C++ 工程、编译固件、开启加密 Native API 并自动被 HA 发现。

#### 工具与对比

| 维度 | 传统手写 Arduino | ESPHome |
| :--- | :--- | :--- |
| 配网与重连 | 手写状态机、易遗漏异常分支 | 内置重连与回退热点机制 |
| HA 对接 | 手写 MQTT Topic 与 Discovery JSON | Native API 自动发现全部实体 |
| 无线升级 | 需自行搭建 HTTP/OTA 服务器 | CLI / Dashboard 一键无线 OTA |
| 适用边界 | 复杂实时外设/极低功耗定制 | 90% 的家庭传感器、继电器、风扇与屏幕节点 |

#### 最小 ESPHome 节点（SHT30）

```yaml
esphome:
  name: living-climate
esp32:
  board: esp32dev
i2c: { sda: GPIO21, scl: GPIO22, scan: true }
sensor:
  - platform: sht3xd
    temperature: { name: "客厅温度" }
    humidity: { name: "客厅湿度" }
    address: 0x44
    update_interval: 30s
```

**实操**：在 VS Code 中用 ESPHome 语法核对 `sda`、`scl` 与传感器 `address` 是否与实际硬件丝印一致（SHT30 常见地址为 `0x44` 或 `0x45`）。

> **需要自建业务后台？** 如果采样还要进入设备台账、业务 API 与 MySQL，继续看 [ESP32 第 33 课：Spring Boot 3.x + MySQL 8.x 入库闭环](../esp32-arduino-micropython-zero-to-master-course/ESP32零基础到精通_Arduino与MicroPython双栈创客实战教程.html#lesson-33)。

### 第 8 课 `【核心必学】` ESPHome 安全骨架：`encryption`、`ota`、`ap` 应急热点

生产节点不能裸奔，也不能因为路由器改密码就变成“必须拆盒插 USB 重刷”的砖头。

```yaml
logger:

api:
  encryption:
    key: !secret living_climate_api_key # 用 `esphome config` 或控制台生成 32 字节 base64

ota:
  - platform: esphome
    password: !secret ota_password

wifi:
  ssid: !secret wifi_ssid
  password: !secret wifi_password
  ap:
    ssid: "Living-Climate-Fallback"
    password: !secret fallback_ap_password

captive_portal:

switch:
  - platform: gpio
    pin: GPIO23
    id: aux_relay
    name: "辅助继电器"
    restore_mode: ALWAYS_OFF # 高风险或加热/加湿负载断电来电默认关闭
```

**`restore_mode` 选型速查**：
- `ALWAYS_OFF`：发热器、水泵、杀菌设备、电磁阀等高风险负载首选，防来电误启动。
- `RESTORE_DEFAULT_OFF`：普通插座/照明可选，恢复断电前状态；未知时默认关。
- `ALWAYS_ON`：仅用于网络交换机/监控供电等常通设备。

**典型错误 vs 正确做法**：给 `ota` 留空密码且不配 `api.encryption`——局域网内任何设备都可接管节点或刷入恶意固件。正确做法是每节点独立 API 加密密钥、启用 OTA 密码、密钥全部放 `secrets.yaml`。

**实操**：生成或占位填写一份包含 `api.encryption`、`ota.password`、`wifi.ap` 与 `restore_mode: ALWAYS_OFF` 的安全骨架，确认 `captive_portal:` 已启用。

### 第 9 课 `【核心必学】` 传感器滤波与降噪：`throttle`、`sliding_window_moving_average`

原始传感器（尤其是功率计、超声波水位、模拟量土壤湿度与光敏电阻）容易在阈值附近抖动，若按秒级原样上报，会迅速膨胀 HA 数据库并导致自动化误触发。

```yaml
sensor:
  - platform: sht3xd
    temperature:
      name: "书房温度"
      filters:
        - offset: -0.3 # 实测外壳自热校准偏移
        - sliding_window_moving_average:
            window_size: 5
            send_every: 5
        - or:
            - delta: 0.3     # 变化 ≥ 0.3℃ 立即上报
            - heartbeat: 300s # 否则每 5 分钟保活上报一次
    humidity:
      name: "书房湿度"
      filters:
        - filter_out: nan
        - clamp:
            min_value: 0
            max_value: 100
        - throttle: 60s
```

**常用滤波器作用对照**：

| 滤波器 | 解决的问题 | 注意事项 |
| :--- | :--- | :--- |
| `filter_out: nan` | 偶发 I2C（双线短距芯片通信总线） 读失败产生的空值 | 建议放最前，防脏值污染均值 |
| `median` | 去除单次毛刺飞点（如电压/距离尖峰） | 对周期性异常脉冲比均值更稳 |
| `sliding_window_moving_average` | 平滑小幅噪声 | `window_size` 过大导致响应迟钝 |
| `delta` + `heartbeat` | 兼顾快速响应与数据库瘦身 | 适合温度、湿度、照度与电量 |
| `throttle` | 强制限制最短上报间隔 | 适合毫秒级功率/电流计量芯片 |

**实操**：为“阳台光照传感器（0–100000 lux）”设计一条过滤链路，避免云影瞬间变化触发窗帘频繁开合。

### 第 10 课 `【进阶精通】` ESPHome `lambda` 逃生舱与本地断网自治

当 YAML 内置动作无法表达复杂状态机（如“物理按键短按切灯、长按 2 秒急停并蜂鸣”或“断网期间仍执行独立本地超温保护”）时，可使用 `lambda: |-` 嵌入简短 C++ 代码。

```yaml
binary_sensor:
  - platform: gpio
    pin:
      number: GPIO18
      mode:
        input: true
        pullup: true
      inverted: true
    id: local_btn
    name: "本地物理按键"
    filters:
      - delayed_on: 30ms   # 硬件按键消抖
      - delayed_off: 30ms
    on_press:
      then:
        - switch.toggle: aux_relay

sensor:
  - platform: sht3xd
    temperature:
      id: board_temp
      name: "控制盒温度"
      on_value:
        then:
          - lambda: |-
              // 断网本地高温保护：无需依赖 HA
              if (!isnan(x) && x > 60.0f && id(aux_relay).state) {
                id(aux_relay).turn_off();
                ESP_LOGW("safety", "Over-temperature %.1fC, relay cut off", x);
              }
```

**常见排查顺序（ESPHome 编译或运行异常）**：
1. YAML 缩进与 Schema：运行 `esphome config node.yaml` 先校验语法。
2. 引脚冲突：确认未误用 ESP32 启动敏感脚（如 `GPIO0/2/12/15`）或仅输入脚（`GPIO34–39` 不能输出/开内部上拉）。
3. 运行态异常：插 USB 执行 `esphome logs node.yaml` 查看启动栈、`api` 连接与 `I2C scan` 结果。

**实操**：在上面示例基础上思考：如何通过 `if (id(board_temp).state < 50.0f)` 加入恢复回差，避免 `60.0℃` 附近来回抖动？

### 第 11 课 `【进阶精通】` ESPHome 蓝牙代理（Bluetooth Proxy）扩展全屋覆盖

低功耗蓝牙（BLE）穿墙衰减明显，主机在弱电箱里往往收不到卫生间或阳台的蓝牙温湿度计与门锁广播。只需将几块廉价 ESP32 刷入 `bluetooth_proxy` 固件，即可通过 Wi-Fi 将周边 BLE 广播无损中继至 HA。

```yaml
esphome:
  name: bt-proxy-bedroom
esp32:
  board: esp32dev
  framework: { type: esp-idf } # 官方推荐，内存更稳
wifi:
  ssid: !secret wifi_ssid
  password: !secret wifi_password
api:
  encryption: { key: !secret bt_proxy_bedroom_key }
esp32_ble_tracker:
  scan_parameters: { active: true }
bluetooth_proxy:
  active: true # 支持主动连接代理（单节点通常上限 3 并发）
```

**部署要点**：
- 优先使用 `framework: esp-idf`（内存更充裕、崩溃率更低，具体版本支持以 ESPHome 官方文档为准）。
- 每个房间按需布置 1 台即可，不必过度密集（过密会增加 2.4GHz 背景 Wi-Fi 连接数）。
- 对仅需被动收广播的温湿度计，`active: false` 更省资源。

**实操**：画出家庭平面草图，标记主机位置与 BLE 信号死角，确定 2 个适合安放常电 ESP32 代理节点的插座位置。

## 阶段三：Zigbee2MQTT、Matter 与多生态互通（第 12–16 课）

### 第 12 课 `【核心必学】` Zigbee2MQTT 架构：告别品牌私有网关绑定

不同品牌的 Zigbee 传感器往往强制绑定自家网关与云端 App。**Zigbee2MQTT（Z2M）** 使用单个通用 USB 协调器（如基于 CC2652P 或 EFR32MG21 芯片，具体驱动适配器以 Z2M 官方支持列表为准），把数百种异构设备统一转译为标准 MQTT JSON 并通过 HA MQTT Discovery 自动建实体。

**Mesh/容器架构**：`电池终端 ─► 零火开关(Router) ─► USB协调器(by-id) ─► Z2M ─► Mosquitto ─► HA`。

**注意**：部分国际版老款节点仅支持 11/15/20 信道；新版本适配器参数（如 `zstack` vs `ember`）以 Z2M 官方文档为准。

#### Z2M 核心配置 `zigbee2mqtt/data/configuration.yaml`

```yaml
homeassistant: true
permit_join: false # 平时关闭配对
mqtt:
  base_topic: zigbee2mqtt
  server: mqtt://mosquitto:1883
  user: z2m
  password: !secret z2m_mqtt_password
serial:
  port: /dev/ttyACM0 # 宿主机侧写 /dev/serial/by-id/...
  adapter: zstack    # CC2652P 用 zstack；EFR32MG21 用 ember
advanced:
  channel: 25
  network_key: GENERATE
frontend:
  port: 8080
  auth_token: !secret z2m_web_token
```

**避坑**：仅看 `Zigbee2MQTT` 无法解决硬件规划问题——建网顺序先配 **零火开关/插座（Router 中继）** 再配 **电池门磁/温湿度（End Device，不中继）**。

**实操**：确认 `permit_join: false` 与 `auth_token` 已启用，清点拟购清单中 Router 与 End Device 比例。

### 第 13 课 `【核心必学】` 2.4GHz 频段规划：Wi-Fi 与 Zigbee 信道错开表

Wi-Fi（20MHz 带宽）、蓝牙与 Zigbee（2MHz 窄带）共用 2.4GHz ISM 频段。若路由器开“自动信道”跳到 11 信道，Zigbee 若也处在 20–25 信道附近，会出现大面积丢包、延迟与掉线。

| Wi-Fi 2.4GHz 信道（建议锁 20MHz） | 占据频段 | 重叠的 Zigbee 信道 | 推荐避让的 Zigbee 信道 |
| :---: | :---: | :---: | :---: |
| 信道 **1** | 2401–2423 MHz | 11–14 | **25**（或 20） |
| 信道 **6** | 2426–2448 MHz | 16–19 | **25**（或 11） |
| 信道 **11** | 2451–2473 MHz | 21–24 | **11 或 15** |

```text
频率: 2400 ─────── 2425 ─────── 2450 ─────── 2475 ─────── 2483.5 MHz
Wi-Fi:  [=== Ch 1 ===]  [=== Ch 6 ===]
Zigbee:                                            [Ch25]  (干净无重叠)
```

**三条物理抗干扰要点**：
1. 路由器 2.4GHz 关闭 `40MHz` 频宽与“自动信道”，手动固定在 `1` 或 `6`；把高带宽手机/电脑尽量切到 `5GHz`。
2. Z2M 固定 `channel: 25`（注意极少数老款国际版传感器可能仅支持 11/15/20，如遇不兼容改选 `15` 或 `20`）。
3. 协调器通过 **USB 2.0 屏蔽延长线**远离路由器天线、USB 3.0 移动硬盘与微波炉至少 1 米。

**实操**：登录家用路由器后台，记录当前 2.4GHz 信道与频宽；如果开了 `Auto` 或 `20/40MHz`，规划错峰组合。

### 第 14 课 `【核心必学】` Matter 与 Thread：一次配网多生态共享真相

**Matter** 是应用层“通用语言”（解决跨品牌互通），它本身不定义新无线电芯片，而是运行在 **以太网 / Wi-Fi / Thread** 三种传输层之上。**Thread** 是基于 IEEE 802.15.4 的 IPv6 低功耗 Mesh 网络（对应 Zigbee 的新一代兄弟）。

| 维度 | Zigbee (Z2M) | Matter over Wi-Fi | Matter over Thread |
| :--- | :--- | :--- | :--- |
| 传输介质 | 802.15.4 Mesh | 家用 Wi-Fi | 802.15.4 IPv6 Mesh |
| 电池续航 | 极长（1–2 年） | 较短 | 极长（1–2 年） |
| 生态跨平台 | 靠 Z2M 桥接进 HA/HomeKit | 原生 Multi-Admin 多端共享 | 原生 Multi-Admin 多端共享 |
| 边界设备依赖 | USB 协调器 | 普通路由器 | Thread 边界路由器（OTBR / Apple TV 等） |
| 高级特性暴露 | 社区转换器通常最全 | 受限于 Matter 版本规范 | 部分能耗/双击特性仍需原厂 App |

**选型避坑**：购买标注“支持 Matter”的设备前，核对官方规格是否暴露了你需要的特性（例如某些智能插座在 Matter 下只暴露开关，而功率计量、童锁与过载保护仅在原厂协议开放——具体功能随 Matter 规范迭代以官方最新文档为准）。

**实操**：用两句话向非技术家人解释“Wi-Fi / Thread（公路）”和“Matter（交通语言/普通话）”的区别。

### 第 15 课 `【进阶精通】` 接入米家 / 涂鸦等常见家电的本地化方案要点

存量家电（如空调伴侣、空气净化器、扫地机、风扇）通常已有 Wi-Fi 模组。接入 HA 时应遵循 **“局域网本地控制优先、官方开放接口优先、云端轮询兜底”** 的顺序：

- **局域网本地优先**：优先筛选支持局域网协议（MIoT/Local LAN、HomeKit、Matter、ESPHome 刷机/串口对接）的设备，并核验社区集成（如基于局域网通讯的维护仓库）是否持续更新。
- **涂鸦设备核验**：部分 Wi-Fi 涂鸦设备可走 `LocalTuya` 或局域网密钥方式，部分新固件仅开放云端 API；Zigbee 涂鸦传感器大多可直接走 Zigbee2MQTT 彻底摆脱原厂网关。
- **采购避坑**：购置前查询设备的局域网控制支持情况、是否依赖海外服务器以及是否会在停网后拒绝响应。

**典型错误 vs 正确做法**：贪便宜买只能走厂商国外云端且每 5 秒轮询的 Wi-Fi 插座；一旦云端限流或断网整组自动化瘫痪。正确做法是在下单前确认“本地 LAN / Zigbee / Matter / ESPHome”标签。

**实操**：检查手头已有的 3 件智能家电型号，逐一标注其属于“本地直控 / 需 Token 局域网 / 纯云端”。

### 第 16 课 `【进阶精通】` 语音助手安全桥接（白名单暴露原则）

通过 HA 暴露实体给 HomeKit、小爱/天猫（桥接）或本地 Whisper/Piper 语音助手时，务必采用 **显式白名单（`include_entities`）**，严禁默认把全部实体暴露出去。

```yaml
# 示例：HomeKit Bridge 仅暴露白名单照明与温湿度，排除门锁与高危负载
homekit:
  - name: HA-Safe-Bridge
    filter:
      include_entities:
        - light.living_main
        - light.bedroom_ceiling
        - sensor.living_temperature
        - climate.living_ac
```

**语音安全红线**：
- **禁止无二次确认/声纹校验的纯语音直开设备**：门锁、车库卷帘门、UV-C 杀菌灯、大功率电热器/电磁炉、燃气总阀。
- **可安全语音直控**：室内照明、窗帘（非安全门）、空调温度微调、加湿器、风扇、只读查询温湿度。
- **防室外喊话与误唤醒**：语音入口尽量只置于私密室内区域，敏感操作要求输入 PIN 码或仅限手机 App 确认执行。

**实操**：编写一份家庭语音桥接白名单（`include_entities`）与黑名单清单，核实没有任何安防/高功率发热实体进入直开名单。

## 阶段四：HA 自动化进阶与 Node-RED 可视化流编排（第 17–21 课）

### 第 17 课 `【核心必学】` HA 自动化四要素：Trigger / Condition / Action / Mode

编写可靠自动化的前提是严格区分 **瞬时事件（Trigger）** 与 **持续状态（Condition）**：
- **Trigger（触发器）**：状态跃迁的“那一刻”，例如“门磁从 `off` 变成 `on`”“时间到达 `23:00`”。
- **Condition（条件）**：触发那一刻必须满足的现状，例如“当前为日落后”且“室内无人模式为 `off`”。
- **Action（动作）**：真正执行的命令序列。
- **Mode（并发模式）**：当规则正在运行时再次触发如何处理。

| Mode | 行为 | 典型适用场景 |
| :--- | :--- | :--- |
| `single` | 忽略新触发，等待当前运行结束（并记录警告） | 短时一次性提醒、避免并发冲突 |
| `restart` | 立刻打断当前延时并从头开始计时 | **卫生间/走廊有人重新计时关灯** |
| `queued` | 排队依次执行（可配 `max:` 上限） | 播报语音队列、顺序控制多台窗帘 |
| `parallel` | 多实例并行执行（可配 `max:` 上限） | 多房间各自独立参数化通知 |

#### 完整 HA 自动化 YAML 示例（卫生间延时关灯）

```yaml
alias: 卫生间雷达延时关灯
mode: restart
triggers:
  - trigger: state
    entity_id: binary_sensor.bath_presence
    to: "off"
    for: { minutes: 3 }
conditions:
  - condition: state
    entity_id: light.bath_main
    state: "on"
actions:
  - action: light.turn_off
    target: { entity_id: light.bath_main }
```

*注：HA 2024.10+ 推荐使用 `triggers:` / `conditions:` / `actions:` 与 `action:` 新语法（兼容旧 `trigger:` / `service:`），具体以官方最新文档为准。*

**实操**：解释为什么把“晚上 23:00 后”写成 `triggers` 而把“门打开”写成 `conditions` 只会在 23:00 整点检查一次门状态，而不能在 23:05 开门时生效。

### 第 18 课 `【核心必学】` 防抖与防反复横跳：迟滞回差（Hysteresis）

当温湿度或光照值在单一阈值附近波动（如 `28.0 → 27.9 → 28.0`）时，单阈值规则会反复启停继电器与压缩机，缩短设备寿命并产生噪音。解决方案是设置 **上下限回差区间（死区）** 与 **最小持续时间（`for:`）**。

```text
开启线:  RH ≥ 68% (且持续 2 分钟) ──► 启动除湿机
死区:    58% < RH < 68%           ──► 保持当前状态不动
关闭线:  RH ≤ 58% (且持续 2 分钟) ──► 关闭除湿机
```

```yaml
alias: 阳台除湿机回差控制
mode: single
triggers:
  - { trigger: numeric_state, entity_id: sensor.balcony_humidity, above: 68, for: "00:02:00", id: dehum_on }
  - { trigger: numeric_state, entity_id: sensor.balcony_humidity, below: 58, for: "00:02:00", id: dehum_off }
conditions:
  - { condition: state, entity_id: input_boolean.dehum_auto_enabled, state: "on" }
actions:
  - choose:
      - conditions: [{ condition: trigger, id: dehum_on }]
        sequence: [{ action: switch.turn_on, target: { entity_id: switch.balcony_dehumidifier } }]
      - conditions: [{ condition: trigger, id: dehum_off }]
        sequence: [{ action: switch.turn_off, target: { entity_id: switch.balcony_dehumidifier } }]
```

**实操**：为“机柜散热风扇”设计带回差、持续时长与手动覆盖开关的规则（参考：≥38℃ 开启、≤32℃ 关闭）。

### 第 19 课 `【核心必学】` Node-RED 入门：像画流程图一样编排复杂 IoT 逻辑

当一条自动化涉及 4 个以上分支、动态延时、HTTP API 调用与 JSON 重组时，纯 YAML 会变得难以维护。**Node-RED** 用浏览器拖拽节点连线，消息对象 `msg` 沿连线流转，侧栏 `Debug` 节点随时可观察每一步的 `msg.payload`。

#### 常用核心节点速查

| 节点 | 职责 | 典型配置 |
| :--- | :--- | :--- |
| `Inject` | 手动或定时触发 | 模拟 JSON 输入 |
| `Switch` | 条件分流 | `payload.uv > 6` |
| `Function` | JS 清洗与重组 | 过滤异常、拼文案 |
| `Trigger/Delay` | 防抖与限流 | 15 分钟放行 1 次 |
| `Debug` | 右栏打印 `msg` | 排查字段拼写 |

```javascript
// Node-RED Function 节点示例：只允许有效 UV > 6 向下游放行并带原因说明
const raw = msg.payload?.uv_index;
const uv = Number(raw);
if (!Number.isFinite(uv) || uv < 0 || uv > 20) {
  node.warn(`Drop invalid UV reading: ${raw}`);
  return null;
}
if (uv > 6) {
  msg.payload = { action: "CLOSE", uv_index: uv, reason: `UV=${uv} > 6` };
  return msg;
}
return null;
```

**Node-RED 安全加固（`settings.js`）**：开启 `adminAuth` 登录密码并禁用未授权的外部访问；禁止在无认证状态下将 `1880` 端口暴露至局域网外。

**实操**：绘制“下雨传感器触发 → 查询阳台窗状态 → 若开启则关窗 + 推送通知 → 等待 5 分钟复查窗磁状态 → 若仍开启则发高优先级告警”的 6 节点流程图。

### 第 20 课 `【进阶精通】` Node-RED 接入 MQTT 与 HA 状态机实战

安装官方/社区维护的 `node-red-contrib-home-assistant-websocket` 插件（通过 HA 长期令牌连接内网 `ws://homeassistant:8123`），即可按场景建立独立 Flow 标签页：`离家布防`、`回家迎宾`、`深夜节能`、`漏水应急`。

```text
[MQTT in: zigbee2mqtt/water_leak_kitchen]
      │
      ▼
[Switch: msg.payload.water_leak == true]
      │
      ├──► [Call Service: valve.turn_off (厨房总水阀)]
      ├──► [Call Service: light.turn_on (红色告警灯闪提示)]
      ├──► [Rate Limit: 1 次 / 15 min] ──► [Notify: CRITICAL 强提醒]
      └──► [Change: 写入 local context 记录最近漏水时间戳]
```

**典型错误 vs 正确做法**：
- 错误：漏水告警先调外部云端 Weather/AI 接口判断后再关阀——外网抖动会导致水阀延迟关闭或失败。
- 正确：**先执行本地关阀与声光提醒（零外网依赖）**，再异步推送远程消息。

**实操**：为“燃气或漏水触发”列出动作执行优先级排序（第 1 步本地物理闭锁/报警 → 第 2 步本地日志留痕 → 第 3 步分级通知）。

### 第 21 课 `【进阶精通】` 通知与告警防轰炸：冷却窗口与分级推送

门磁微晃、温湿度在阈值附近抖动或传感器频繁离线重连时，高频推送会导致告警疲劳、淹没真正风险。所有告警流水线应配备 **分级（Severity）+ 冷却窗口（Rate Limit）+ 自动恢复通知（Clear）**。

| 级别 | 示例场景 | 推送策略 | 冷却窗口 |
| :--- | :--- | :--- | :---: |
| `INFO`（提示） | 洗衣机完成、设备电量 < 20% | 静默通知/日报汇总 | 24 小时 |
| `WARN`（注意） | 大门未关超 5 分钟、冰箱功率异常偏低 | 普通通知 + 可附“稍后提醒”按钮 | 15 分钟 |
| `CRITICAL`（紧急） | 漏水、烟雾、燃气、UV-C 联锁异常 | 强提醒（声音+震动）+ 立即执行本地安全动作 | 2 分钟（最多 3 次后转持续看板告警） |

```yaml
# 使用 HA template/timestamp 简单实现同一告警 15 分钟冷却判断
condition:
  - condition: template
    value_template: >
      {{ (as_timestamp(now()) - as_timestamp(state_attr(this.entity_id, 'last_triggered') or 0)) > 900 }}
```

**实操**：为自己的家庭梳理 `INFO / WARN / CRITICAL` 三级告警表，每级至少填入 2 个具体场景、提醒渠道与冷却时间。

## 阶段五：看板美学、远程安全与备份运维（第 22–26 课）

### 第 22 课 `【核心必学】` Lovelace 手机端简洁仪表盘设计原则

把几十条曲线与诊断实体全部堆在首页，会导致日常找开关变慢。可用看板应遵循 **“3 秒定位”原则**：
1. **第一屏（高频操作与总览）**：场景/模式条（回家/离家/睡眠）+ 常用灯与空调 + 安防总览（门磁/水浸状态异常才高亮）+ 关键告警卡。
2. **第二层（按房间/专题 Subview）**：能源统计、环境历史曲线、网络与主机监控（CPU/SSD/UPS）。
3. **条件显隐（Conditional Card）**：洗衣机仅在运行时显示倒计时卡片；电池电量仅在 `< 25%` 时弹出提醒卡。

**典型错误 vs 正确做法**：在首页铺满 20 张实时折线图，手机滑动卡顿且加载慢；正确做法是用 HA 原生 **Sections 布局 + Tile 卡片 + Conditional 显隐**，首页卡片控制在 6–10 张以内。

**实操**：精简出手机首页的 8 张核心卡片，并将至少 5 个低频诊断实体（如信号强度、固件版本、运行时间）移至“系统诊断”二级视图。

### 第 23 课 `【核心必学】` 安全远程访问：WireGuard / Tailscale vs 裸露端口

将 `8123`（HA）、`1880`（Node-RED）、`8080`（Z2M）或 `1883`（MQTT）直接做路由器端口映射暴露公网，会在数分钟内被全网扫描器发现并尝试爆破或漏洞利用。

| 方案 | 公网暴露面 | 安全性 | 适用场景 |
| :--- | :---: | :---: | :--- |
| **路由器端口映射直曝** | 极高（禁用） | 极差 | 生产与家庭均禁止 |
| **Tailscale / ZeroTier 组网** | 零入站开放端口 | 高（WireGuard 加密） | 个人与家庭多端免公网 IP 首选 |
| **自建 WireGuard VPN** | 仅 1 个 UDP 端口 | 高 | 有公网 IP / IPv6 且懂基础网络 |
| **Cloudflare Tunnel + Zero Trust** | 零入站端口 | 高（须强制 SSO/2FA） | 需浏览器免装客户端访问 |

**HA 账号安全基线**：
1. 在个人资料中强制开启 **TOTP 双因素认证（2FA）**。
2. 在 `configuration.yaml` 的 `http:` 中启用 `ip_ban_enabled: true` 与 `login_attempts_threshold: 5`（防暴力枚举）。
3. 若经反向代理访问，严格限定 `trusted_proxies` 为反代内网 IP，绝不填写 `0.0.0.0/0`。

**实操**：核查路由器是否误开启 UPnP 或端口映射规则；为 HA 管理员账号开启 2FA 并保存离线恢复码。

### 第 24 课 `【核心必学】` 3-2-1 自动备份与安全升级（先看 Breaking Changes）

**3-2-1 备份准则**：至少 **3** 份数据副本、保存在 **2** 种不同介质（如主机 SSD + NAS/外置盘）、至少 **1** 份加密异地存放（如加密同步至对象存储/网盘）。

**安全升级四步流程**：
1. 阅读目标版本的官方 **Release Notes → Breaking Changes（不兼容变更）**，搜索你使用的集成关键字。
2. 手动触发一次 **Full Backup** 并确认备份包已同步出本机。
3. 执行升级：
   ```bash
   docker compose pull homeassistant
   docker compose up -d homeassistant
   docker logs -f --tail=100 homeassistant
   ```
4. 验证关键链路（灯光、Z2M 通信、手机推送、远程 VPN）；若异常立即把镜像标签切回上一版本并从备份还原。

**实操**：记录一次演练流程——在测试目录解压一份 HA 备份包，验证 `secrets.yaml`、`automations.yaml` 与 `.storage/` 均可正常读取（验证可恢复才算有效备份）。

### 第 25 课 `【进阶精通】` 全屋能耗监测与电费异常告警

为常开大件（冰箱、热水器、服务器、洗衣机、空调）配置带 **3C 认证** 的计量插座或合规导轨电表（强电箱安装须持证电工操作），接入 HA **Energy 看板**即可跟踪日/月耗电分布。

#### 功率状态推断的实用自动化

| 设备 | 判断条件 | 触发动作 |
| :--- | :--- | :--- |
| 洗衣机 | 功率从 `> 50W` 降至 `< 3W` 且持续 `3 分钟` | 推送“洗衣完成，请及时晾晒” |
| 冰箱 | 功率连续 `2 小时` `< 5W` | 推送 `CRITICAL` 告警“疑似断电或跳闸，请核查” |
| 电热水器 | 深夜 `01:00–05:00` 按峰谷电价开启，达温保温后切断 | 降低峰期电费支出 |

```yaml
alias: 洗衣机完成提醒
mode: single
triggers:
  - { trigger: numeric_state, entity_id: sensor.washer_power, below: 3, for: { minutes: 3 } }
conditions:
  - { condition: state, entity_id: input_boolean.washer_running, state: "on" }
actions:
  - { action: input_boolean.turn_off, target: { entity_id: input_boolean.washer_running } }
  - action: notify.mobile_app_phone
    data: { title: "洗衣完成", message: "功率低于 3W 持续 3 分钟。" }
```

**实操**：列出家中 3 台适合做功率监测的设备，为每台设计“异常或完成”状态判定阈值（注意避免空载待机功耗误报）。

### 第 26 课 `【精通实战】` 毕业实战：一套不断网也能跑的全屋智能交付方案

整合全课能力输出一份可直接落地与展示的 **家庭/展厅智能中枢交付包**，包含 6 项交付物：

1. **网络与频段规划表**：主 VLAN 与 IoT VLAN 隔离规则、静态 DHCP 绑定表、Wi-Fi（1/6 信道）与 Zigbee（25 信道）规划。
2. **容器编排文件**：`compose.yaml`（HA + Mosquitto + Zigbee2MQTT + Node-RED）+ 脱敏 `secrets.example.yaml`。
3. **1 个安全 DIY 节点**：带 `api.encryption`、`ota.password`、`ap` 热点与 `delta/heartbeat` 滤波的 ESPHome 配置。
4. **3 条防抖自动化**：覆盖“卫生间延时（`mode: restart`）”“湿度回差控制（`Hysteresis`）”“漏水本地闭锁 + 冷却告警”。
5. **物理保底与安全核查表**：断网/停机开关灯验证记录、无公网直曝端口确认、2FA 与语音白名单。
6. **备份与排障手册**：3-2-1 备份计划、常用故障恢复步骤、核心设备 USB `by-id` 路径存档。

**验收标准**：拔掉路由器上行宽带网线后，① 墙面物理开关与本地雷达灯照常响应；② HA 局域网网页与本地自动化照常运行；③ 模拟漏水仍触发本地关阀与警示；④ 恢复宽带后补发外部通知且无风暴。

**实操**：新建一份 `smarthome-delivery.md` 文档，按上述 6 项交付物填入自己当前或模拟两居室的拓扑与验收记录。

#### Lv1｜零基础最小版（10 分钟跑通）

做什么：用 ESPHome（以官方当前稳定版为准）写一个断网也能本地控制的走廊继电器节点，先把 API 加密、OTA 密码、AP 兜底和按键消抖配齐，再谈全屋自动化。

1. 建目录并准备 ESPHome 命令行环境（Python 3.11+）：
```powershell
mkdir smarthome-esphome-lab
cd smarthome-esphome-lab
python -m pip install --upgrade esphome
esphome version
```

2. 保存 `hall-relay.yaml` 与本地 `secrets.yaml`（`secrets.yaml` 加入 `.gitignore`）：
```yaml
esphome:
  name: hall-relay
  friendly_name: Hall Relay

esp32:
  board: esp32dev
  framework:
    type: esp-idf

logger:
  level: INFO
  logs:
    wifi: WARN

# Wi-Fi 凭据只从本地 secrets.yaml 读取，不写进配置仓库
wifi:
  ssid: !secret wifi_ssid
  password: !secret wifi_password
  ap:
    ssid: Hall-Relay-Fallback
    password: !secret fallback_ap_password

api:
  encryption:
    key: !secret api_encryption_key
  reboot_timeout: 15min

ota:
  - platform: esphome
    password: !secret ota_password

# 物理墙壁开关直连本地逻辑，断网时仍能切换继电器
binary_sensor:
  - platform: gpio
    pin:
      number: GPIO27
      mode: INPUT_PULLUP
    name: "Hall Wall Switch"
    filters:
      - delayed_on: 40ms
      - delayed_off: 40ms
```

3. 在本地补全 `secrets.yaml` 后校验配置并编译：
```powershell
esphome config hall-relay.yaml
esphome compile hall-relay.yaml
```

预期输出：`esphome config` 返回 `Configuration is valid!`；编译完成生成固件。烧录后在断网状态下按墙壁开关，继电器仍立即动作，HA 恢复连接后能读回最新状态。

故意改错：把 `api.encryption.key` 写成短字符串或漏掉 `secrets.yaml` 中的键，`esphome config` 报 `Secret ... not defined` 或密钥长度错误。原因是配置引用不存在/加密密钥长度不合规；修法是把 32 字节随机密钥写入本地 `secrets.yaml`，不要把密钥写进仓库或聊天记录。

#### Lv2｜进阶升级（正规大厂分层结构）

```text
smarthome-local-hub/
├── compose/       # HA、Mosquitto、Zigbee2MQTT、Node-RED
├── esphome/       # 节点配置、secrets 模板与 OTA 规格
├── automations/   # 回差、延时、漏水闭锁与冷却告警
├── network/       # VLAN、DHCP 绑定、信道与防火墙规则
├── backup/        # 3-2-1 备份、恢复演练与版本清单
├── secrets/       # 仅本地密钥目录，不提交 Git
└── docs/          # 断网测试、物理保底与交付验收
```

职责边界：ESPHome 节点只做本地采样和继电器安全控制，自动化规则放 HA/Node-RED；云端只做通知，断网时核心照明、漏水关阀和物理开关必须照常工作。

关键增量：湿度控制用回差避免 60% 附近反复启停，并用 `mode: single` 防止重触发叠加；漏水场景先本地闭锁再等待冷却告警。

```yaml
alias: 卫生间除湿回差控制
# 单次执行模式，防止重复触发叠加导致风机抖动
mode: single
triggers:
  - trigger: numeric_state
    entity_id: sensor.bathroom_humidity
    above: 68
  - trigger: numeric_state
    entity_id: sensor.bathroom_humidity
    below: 55
conditions: []
actions:
  # 高于68开启，低于55才关闭，形成回差
  - choose:
      - conditions:
          - condition: numeric_state
            entity_id: sensor.bathroom_humidity
            above: 68
        sequence:
          - action: switch.turn_on
            target:
              entity_id: switch.exhaust_fan
      - conditions:
          - condition: numeric_state
            entity_id: sensor.bathroom_humidity
            below: 55
        sequence:
          - action: switch.turn_off
            target:
              entity_id: switch.exhaust_fan
```

预期输出：湿度从 60% 升到 69% 时风机开启，降到 60% 仍保持开启，降到 54% 才关闭；若把两个阈值都设成 60%，会出现频繁启停，修法是保留至少 8% 回差并用 HA Trace 查看触发记录。

#### Lv3｜准上线加固（Production Readiness Gate）

- 本地优先：核心照明、门锁、漏水关阀和物理开关不依赖云服务；宽带断开后 HA 容器、局域网网页、Zigbee/MQTT 和本地自动化继续运行，外部通知只在恢复后补发。
- 网络隔离：HA、Mosquitto、Node-RED 管理端口只开在管理 VLAN/VPN，禁止把 `8123`、`1883`、`1880` 裸露公网；Zigbee 与 Wi-Fi 做信道规划，阻断 IoT 设备横向扫描主网。
- 密钥与认证：`secrets.yaml`、HA 长期令牌、MQTT 密码和 OTA 密钥只存本地密钥库并纳入备份；开启 2FA、关闭匿名 MQTT、每设备独立 ACL，日志和仓库零真实密钥。
- 设备安全：ESPHome API 启用 Noise 加密，OTA 设强密码并保留物理恢复按键；Zigbee 协调器用延长线远离路由器/USB 3.0，网关固件升级前确认可回滚。
- 物理保底：断网、HA 宕机、Mosquitto 挂掉三种场景分别实测；220V 墙壁开关、插座与配电由持证电工按 LOTO 规范施工，漏电保护和外壳接地不得省略。
- 备份与运维：执行 3-2-1 备份并每季度做一次恢复演练，记录核心设备 `by-id` 与配置版本；看板监控离线、低电和漏水告警，升级失败可回滚到上一稳定快照。

可测验收：① 拔掉上行宽带 30 分钟，物理开关、本地照明自动化和模拟漏水关阀仍全部生效；② 从备份在干净主机恢复后 15 分钟内 HA 自动化与关键设备重新在线。
简历写法：交付 1 套断网可用的全屋智能中枢，完成 HA/ESPHome/Node-RED 本地闭环，断网 30 分钟核心控制可用率 100%、备份恢复演练 15 分钟内完成。

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：核心端口与安全策略速查表

| 服务 | 默认端口 | 建议访问范围 | 安全要求 |
| :--- | :---: | :---: | :--- |
| Home Assistant | `8123` | 局域网 / VPN | 强密码 + 2FA + 防爆破封 IP |
| Mosquitto MQTT | `1883` / `8883(TLS)` | 局域网 / IoT VLAN | 禁匿名、独立账号与 ACL |
| Zigbee2MQTT Web | `8080` | 仅管理内网 | 启用 `auth_token`，禁公网 |
| Node-RED | `1880` | 仅管理内网 / VPN | 开启 `adminAuth` 登录 |
| ESPHome Dashboard | `6052` | 仅管理内网 | `secrets.yaml` 隔离密钥 |
| ESPHome Native API | `6053` | 局域网 / IoT VLAN | 启用 32 字节 Noise `encryption` |

#### 附录 B：全屋智能选购与施工检查清单

- [ ] 开关底盒优先预留 **零火线**（单火开关低功率灯易闪烁，且不能作为 Zigbee Router）
- [ ] Wi-Fi 锁 1 或 6 信道（20MHz），Zigbee 锁 25 信道，协调器使用 USB 2.0 延长线远离路由器
- [ ] 所有涉及 220V 市电与大功率的插座/开关/导轨表均通过 **3C 认证**，接线由持证电工按 LOTO 规范施工
- [ ] 核心照明保留物理按键直控与无线直绑兜底
- [ ] 全部管理端口禁裸露公网，开启 2FA、强密码与 3-2-1 自动备份

#### 附录 C：高频故障排查 5 层顺序表

| 排查层级 | 常见故障现象 | 排查动作 |
| :--- | :--- | :--- |
| **1. 物理/供电层** | 协调器失联、节点频繁重启 | 查 USB `by-id` 路径漂移、换足额 5V 电源、加 USB 2.0 延长线 |
| **2. 无线/网络层** | Zigbee 批量掉线、ESP32 连不上 | 查 2.4GHz 信道重叠、静态 DHCP IP 是否变化、IoT VLAN 防火墙 |
| **3. 服务/Broker 层** | 实体全部显示 `unavailable` | `docker compose ps` + 查 `mosquitto` / `zigbee2mqtt` 日志与账号权限 |
| **4. 协议/消息层** | HA 收到但数值不变/解析错 | 用 **MQTTX** 订阅 `zigbee2mqtt/#` 检查原始 JSON 字段与 Retain |
| **5. 规则/应用层** | 自动化不触发或误触发 | 打开 HA **Trace（执行轨迹）** 逐节点核对 Trigger / Condition / Action |

#### R3 定向补强 · smarthome-ha-esphome-nodered-course

##### 反适用边界：什么时候不要用
自动化适合灯光、提醒与通风，不应当作燃气、一氧化碳、漏水防护或人身安全的唯一保护；这些应使用独立认证警报、机械/硬件保护和可靠断电动作，断网断电也要有效。不要在多个自动化里同时写同一开关，改用中央状态机和互斥条件，否则手动关灯会立刻被“无人则关”重新打开。云设备与本地设备按失联语义设计：远程服务恢复不应冒充当前真实传感器读数；更新 Home Assistant 前保留可回滚备份，实验自动化先在隔离实体上跑。

##### 闭卷自测
<details class="qa-box">
<summary>1. 自动化触发为“打开”能否替代条件判断？</summary>
<p>不能。重启恢复、事件重放和延迟动作都可能让旧事件再次执行，需当前状态、时间窗口与幂等目标。</p>
</details>
<details class="qa-box">
<summary>2. 为什么传感器离线不能把温度当 0 度？</summary>
<p>`unavailable` 是未知，不是数值。错误默认值可能让加热器持续运行，规则应先确认时间和状态有效。</p>
</details>
<details class="qa-box">
<summary>3. ESPHome 本地控制还需要加密密钥吗？</summary>
<p>需要按官方安全建议隔离网络和凭据。局域网不是天然可信，密钥不能提交到公开仓库，默认固件 API 不应暴露公网。</p>
</details>

## 工程要点与常用工具

### 一、3 条核心工程要点

1. **USB 串口永远绑定 `/dev/serial/by-id/...`**：避免写 `/dev/ttyUSB0` 或 `/dev/ttyACM0`，宿主机插拔设备或重启后序号飘移会导致整个 Zigbee 网络离线。
2. **装修阶段优先预留零火底盒**：零火开关在稳定性、无频闪与 Mesh 中继能力上全面优于单火方案。
3. **先做物理与断网保底，再叠加自动化**：保证系统在服务器维护或宽带故障时仍不干扰正常居家生活。

### 二、常见故障复盘与排查顺序

> 高频事故：将 Node-RED/HA 直接端口映射至公网引发未授权扫描与控制；长期把数据库写入劣质 TF 卡导致配置损坏；路由器开启自动信道覆盖 Zigbee 频段引发大面积掉线。排查顺序：① 立即撤销公网端口映射并轮换全部密码/Token；② 固定 2.4GHz 与 Zigbee 信道并部署 USB 2.0 延长线；③ 迁移至 SSD 并建立已验证可恢复的 3-2-1 备份。

### 三、常用工具组合

- **Home Assistant Trace**：自动化触发链路与条件值可视化排错。
- **MQTTX**：核验 Zigbee2MQTT 与自研节点的原始主题、Retain 与 JSON 载荷。
- **Portainer / Dockge**：集中管理家庭 Docker Compose 服务与日志。
- **VS Code + ESPHome/YAML 插件**：带语法校验与密钥分离的配置开发工作流。

> **落地顺序**：零火底盒与供电核查 → `by-id` 挂协调器 → 信道错开（1/6 vs 25）→ 本地按键保底 → `Trace` + `MQTTX` 闭环排障。


### 精通级毕业验收项目与交付标准（全屋智能与低代码 IoT 中枢：Home Assistant、ESPHome、Zigbee2MQTT、Node-RED 与 Matter 实战（26 课 + 3 附录））

- **综合实战任务**：交付一份面向真实场景的配网、自动化联动、告警与维护交付清单（含故障应急退回）。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：涉及摄像头/门锁严格保护家庭隐私与局域网隔离。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 非技术人员按图册可独立完成重启恢复与常见故障初步排查 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只依赖单一公网云端，断外网家里灯/门禁/监控全瘫痪 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
