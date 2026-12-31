# DeepSeek 第七轮主控总任务单：ESP32 九步学习闭环补齐（含 Arduino IDE、嵌入式 C/C++、Spring Boot + MySQL、Home Assistant）

> **状态**：`READY_FOR_DEEPSEEK`（**`R7-T1 ~ R7-T8` 全部完成并过三次独立自检前，禁止中途停下找用户或 PM 确认**）  
> **执行窗口**：独立自治轮询 **1–2 小时**（逐项查证官方文档、实写可运行代码、自检 ≥3 次、自动修复）。  
> **并发警示**：禁止与 Round 6 两个窗口同时写入 `data/courses.manifest.json`（先跑完一轮再跑另一轮）。  
> **核心规范**：`E:\ZeroToJobHub\docs\COURSE_AUTHORING_STANDARD.md`（零口水话、大白话先导、最小可运行代码、错 vs 对踩坑表、安全红线、自查验收）。

---

## 0. 现状审计矩阵（PM 实测 · 9 项需求逐条对照）

| 正确学习序 | 用户原序号 | 主题 | 现况 | 缺口 | 本轮归属 |
|---|---|---|---|---|---|
| 1 | 1 | 电子元件（电阻/LED/传感器/电源） | 已完整 | `esp32-arduino-micropython-zero-to-master-course` 缺少「9步总导航表」与电子元件→ESP32 实物清单对照 | `R7-T1` |
| 2 | 2 | ESP32 芯片、开发板、GPIO 引脚 | 已完整 | 需在 `L2`/`L7` 明确经典 ESP32 vs S3 vs C3 的 3.3V / Strapping / 安全 GPIO 速查表与路线衔接 | `R7-T1` |
| 3 | 3 | Arduino IDE | **部分** | `L5` 把 Arduino IDE + PlatformIO + Thonny 混讲；缺 Arduino IDE 2.x 界面分区、开发板管理器 URL、库管理器、串口监视器/绘图仪、常见上传报错表 | `R7-T2` |
| 4 | 4 | 嵌入式 C/C++ 基础 | **偏薄** | `L13` 仅做 Arduino C++ vs MicroPython 对照表（1261 字）；缺数据类型/位运算/数组与字符缓冲/`const` 指针/`struct`/`setup()+loop()`/头文件与类封装的最小可运行课；未挂接 `c-zero-to-job`/`cpp-zero-to-job` | `R7-T3` |
| 5 | 5 | GPIO 控制（点亮 LED、控制按钮） | 已完整 | 补强 `L6`/`L8`：单按钮消抖状态机（短按/长按）+ 非阻塞 `millis()` 完整接线与实测输出 | `R7-T4` |
| 6 | 6 | Wi-Fi 与蓝牙（Classic/BLE）通信 | 已完整 | 复核 `L16`/`L19`：明确 S3/C3/C6 **不支持 Classic BT（无 `BluetoothSerial`）**、仅支持 BLE，补齐手机调试 App（nRF Connect / LightBlue）验证步骤 | `R7-T4` |
| 7 | 7 | HTTP、MQTT 网络通信 | 已完整 | 补强 `L17` 双向示例（GET 天气 + POST 上报 JSON）与 `L18` TLS/账号密码/Retained/LWT 排查表 | `R7-T5` |
| 8 | 8 | **连接 Spring Boot 和 MySQL** | **完全缺失（`cat-iot` 15 门课 `Spring Boot = 0`）** | **新增完整实战闭环**：MySQL 8.x 建表与索引 + Spring Boot 3.x REST/MQTT 双入口入库（`POST /api/telemetry` + Spring Integration/Paho MQTT 订阅）+ ESP32 `HTTPClient` / `PubSubClient` 完整联调代码 + 安全鉴权/防重放/联调排障 | `R7-T6` |
| 9 | 9 | Home Assistant | 课已独立（26 课） | 未纳入专精路线 `esp32-ai-voice-maker-pro`；需在路线与 `L18` 中补齐「HA MQTT Auto-Discovery JSON 报文 + 实测实体出现校验 + 链接至 `smarthome-ha-esphome-nodered-course`」 | `R7-T7` |

---

## 1. 仓库基线与绝对红线（Gate 0）

- **目标可写文件（白名单）**：
  - `E:\ZeroToJobHub\courses\esp32-arduino-micropython-zero-to-master-course\chapters\book.md`
  - `E:\ZeroToJobHub\courses\esp32-arduino-micropython-zero-to-master-course\course.json`
  - `E:\ZeroToJobHub\courses\esp32-arduino-micropython-zero-to-master-course\ESP32零基础到精通_Arduino与MicroPython双栈创客实战教程.html`（经 `hobby_book_builder.py` 重建）
  - `E:\ZeroToJobHub\courses\iot-internet-of-things-course\chapters\book.md`
  - `E:\ZeroToJobHub\courses\iot-internet-of-things-course\course.json`
  - `E:\ZeroToJobHub\courses\iot-internet-of-things-course\物联网IoT_全链路零基础到工程教程.html`（重建时必回注 **3 张 `ztjh-inline-illus`** + `prereq-card`！）
  - `E:\ZeroToJobHub\courses\smarthome-ha-esphome-nodered-course\chapters\book.md`（仅补齐与 ESP32 课双向互链说明，如需要）
  - `E:\ZeroToJobHub\data\courses.manifest.json`（仅更新涉及课程的 `title`/`short_title`/`lesson_count`（若新增正课）与 `esp32-ai-voice-maker-pro` 路线步骤；严禁动 `tracks`/`order`/`prereq_level`）
  - `E:\ZeroToJobHub\docs\deepseek_round7_state.json`
  - `E:\ZeroToJobHub\docs\DEEPSEEK_ROUND7_FINAL_REPORT_2026-12-31.md`
- **绝对禁止修改（只允许链接引用！）**：
  - `courses/springboot-zero-to-job`（镜像课）
  - `courses/mysql-zero-to-job`（镜像课）
  - `courses/c-zero-to-job`（镜像课）
  - `courses/cpp-zero-to-job`（镜像课）
  - 其余全部 18 门镜像/数据驱动课及 `C:\Users\11154\.gemini\antigravity\scratch`
- **资产与风格红线**：
  1. **零口水话**：禁写“欢迎来到本节”“相信你已经掌握”“众所周知”等填充句；每节直给 **目的 → 接线/配置 → 最小可运行代码 → 预期输出 → 错/对坑点表 → 验收项**。
  2. **保活资产**：`iot-internet-of-things-course` 的 **`3` 张 `<figure class="ztjh-inline-illus">`** 与 4 门课的 **`.prereq-card`** 重建后 100% 精准回注；`unified-theme.css?v=20`、`reader-chrome.js?v=13`、`course.css?v=11`、`course.js?v=10` 零降级；`origin_cards=353/353`。
  3. **版本与事实准确**：联网核实 Arduino-ESP32 `3.x`（ESP-IDF v5 底座）、`Spring Boot 3.x`（注明 Spring Boot 3.x/4.x 以 `spring.io` 为准）、`MySQL 8.x` LTS（8.4 LTS）、`Mosquitto 2.x`、ESP32 `S3/C3/C6` 不支持经典蓝牙（Classic BT）。**禁止凭记忆捏造具体小补丁号或死链 URL**。
  4. **安全红线**：Spring Boot 示例**严禁**拼接 SQL（必须用 `JdbcTemplate` 参数化 / `MyBatis` `#{}` / `JPA`）、**严禁**硬编码真实密码（统一用环境变量 `${DB_PASSWORD}` / `secrets.h` + `.gitignore`）、**严禁**教学生关掉防火墙或公网裸露 MySQL `3306` / MQTT `1883`；设备接口必须演示 `X-Device-Token` 或 HMAC / mTLS 最小鉴权与字段校验。
  5. **硬禁令**：禁止 `git add`/`commit`/`push`/`reset --hard`、禁止打开浏览器、禁止保留测试文件、禁止 `&lt;!--` HTML 注释泄漏、总仓体积增长 **≤ `0.8 MB`**。

---

## 2. 8 大具名任务清单（对应 `docs/deepseek_round7_state.json`）

### 【R7-T1｜建立 ESP32 九步零基础总导航（1→9）与元件/引脚速查补强】
- **文件**：`courses/esp32-arduino-micropython-zero-to-master-course/chapters/book.md`（`lesson-1`、`lesson-2`）
- **要求**：
  1. 在 `lesson-1` 新增紧凑的 **「九步零基础通关表（1→9）」**，精确标明每步目标、对应本课节号、跨课链接（`electronics-circuits-foundation`、`c-zero-to-job`、`cpp-zero-to-job`、`springboot-zero-to-job`、`mysql-zero-to-job`、`smarthome-ha-esphome-nodered-course`）与通过判据。
  2. 新增 **「新手 50 元入门物料最小清单」** 表（开发板、面包板、公对公/公对母杜邦线、220Ω/10kΩ 电阻、LED、轻触按钮、DHT22/BME280、5V/2A 电源、数据线区分纯充电线）。
  3. 在 `lesson-2` 补强 **经典 ESP32 / ESP32-S3 / ESP32-C3 / ESP32-C6 选型与蓝牙差异表**（重点标出哪些型号**无 Classic BT**、哪些引脚为 Strapping 禁作高风险输入、哪些 ADC 与 Wi-Fi 冲突）。

### 【R7-T2｜Arduino IDE 2.x 零基础分步实操专项补强】
- **文件**：`courses/esp32-arduino-micropython-zero-to-master-course/chapters/book.md`（`lesson-5`）
- **要求**：
  1. 将 Arduino IDE 2.x 从「一笔带过」拆成清晰分步：下载安装 → 首选项添加官方 `espressif/arduino-esp32` 开发板索引 URL（联网核实当前官方 URL）→ Boards Manager 安装 `esp32` 核心包（注明 2.x 与 3.x API 差异提醒）→ Library Manager 安装 `DHT sensor library`、`ArduinoJson`、`PubSubClient` → 选中开发板与 COM/ttyUSB 端口 → 编译/上传 → 串口监视器（115200 波特率）与串口绘图仪查看波形。
  2. 新增 **「6 大高频上传报错速查表」**：`No serial data received`、`Timed out waiting for packet header`、`COM 端口灰显/找不到`、`Compilation error: header not found`、`Brownout detector triggered`、`A fatal error occurred: Failed to connect`（现象 → 根因 → 1 步解法）。
  3. 保留原有 PlatformIO 与 Thonny 对比，不删现有内容。

### 【R7-T3｜面向单片机的 C/C++ 最小核心基础补强（含错/对坑点）】
- **文件**：`courses/esp32-arduino-micropython-zero-to-master-course/chapters/book.md`（`lesson-13`）
- **要求**：
  1. 在原双栈对照表基础上，新增 **「零基础嵌入式 C/C++ 8 个必会最小语法单元」**，每个单元配 **≤12 行最小 Arduino 代码 + 一句话解释**：
     - 固定宽度整数 `uint8_t` / `uint16_t` / `uint32_t` / `int32_t` 与溢出坑（`millis()` 差值写法）
     - 位运算（`1 << n`、`&`、`|`、`^`）操作标志位与掩码
     - 固定长度数组与 C 字符串 `char buf[64]` + `snprintf`（对比 `String` 堆碎片风险）
     - `const` 与基础指针 / 引用（`void readSensor(float* temp, float* hum)`）
     - `struct` 打包传感器采样帧（`SensorData`）
     - 函数拆分与 `setup()` / `loop()` 生命周期
     - 简易头文件拆分（`config.h`、`sensor_reader.h`）与 C++ 轻量 `class`（封装按键消抖或 LED 控制）
     - `#define` vs `constexpr`、`volatile`（中断共享变量必加）
  2. 末尾挂接相对链接指向系统课程：`c-zero-to-job`、`cpp-zero-to-job`（只读链接，严禁改动镜像课）。

### 【R7-T4｜GPIO（LED+按钮短长按）与 Wi-Fi / 蓝牙（Classic vs BLE）实战复核】
- **文件**：`courses/esp32-arduino-micropython-zero-to-master-course/chapters/book.md`（`lesson-6`、`lesson-8`、`lesson-16`、`lesson-19`）
- **要求**：
  1. `lesson-6` / `lesson-8`：补齐完整接线表（`LED + 220Ω`、`INPUT_PULLUP` 按钮接 GND）+ **非阻塞按钮消抖状态机**（支持单机翻转 LED、长按 1.5s 触发配网/复位日志），附预期串口输出。
  2. `lesson-16`：核对 Wi-Fi `STA` 重连与凭据分离（`secrets.h` + `.gitignore`），明确仅支持 2.4GHz（C6 另标 2.4GHz 802.11ax）。
  3. `lesson-19`：明确标注 **Classic BT（`BluetoothSerial`）仅经典 ESP32 支持，S3/C3/C6 仅支持 BLE**；补齐 BLE GATT 读写控灯最小闭环 + 手机端 `nRF Connect` 实测步骤（扫描 → 连接 → 写 `0x01`/`0x00` → 观察 LED 与串口响应）。

### 【R7-T5｜HTTP 双向请求与 MQTT 安全通信补强】
- **文件**：`courses/esp32-arduino-micropython-zero-to-master-course/chapters/book.md`（`lesson-17`、`lesson-18`）
- **要求**：
  1. `lesson-17`：在原有 HTTP GET 拉天气基础上，补齐 **HTTP POST 上报 JSON 到后端 API** 最小代码（带 `Content-Type: application/json`、`X-Device-Token`、超时与非 200 重试退避、`ArduinoJson` 序列化）。
  2. `lesson-18`：补齐 MQTT 主题规范（`home/<room>/<device>/state`、`.../cmd`、`.../status`）、`LWT` 遗嘱离线、`Retained` 状态保持、Broker 连接失败排查表（`rc=-2` 网络/`rc=4` 账密/`rc=5` 授权），并附一段 **标准 Home Assistant MQTT Auto-Discovery JSON 报文**（温度实体或开关实体），写清实测后在 HA「设置 → 设备与服务 → MQTT」看到实体的验收步骤。

### 【R7-T6｜新增核心实战课：ESP32 连接 Spring Boot 3.x + MySQL 8.x 设备采集入库全链路】
- **文件**：
  - `courses/esp32-arduino-micropython-zero-to-master-course/chapters/book.md`（新增 **1 节正课**，置于 `lesson-32` 后、原附录前；建议标题：`第 33 课 【核心实战】 连接 Spring Boot 3.x 与 MySQL 8.x：ESP32 温湿度上报入库、查询与远程下发全链路`；原附录顺延为 `lesson-34`，并同步更新 `course.json` 与 `data/courses.manifest.json` 中 `32 课`→`33 课`）
  - **同时**在 `courses/iot-internet-of-things-course/chapters/book.md` 对应云端入库章节加入 **精简架构对照与互链**（不整段复制！避免跨课重复）
- **必备 7 个技术模块（缺一不可，全部零口水话）**：
  1. **架构选型表**：ESP32 → **HTTP POST → Spring Boot → MySQL**（入门最直观、适合低频分钟级采样）vs ESP32 → **MQTT Broker (Mosquitto/EMQX) → Spring Boot 订阅 → MySQL**（适合双向控制/断网重连/多设备）。明确指出 **ESP32 禁止直连 MySQL `3306`**（安全、协议栈重、连接池耗尽）！
  2. **MySQL 8.x 建表 SQL**（含注释、`ENGINE=InnoDB`、`utf8mb4`）：`iot_device`（设备台账与 token 哈希）、`iot_telemetry`（`BIGINT UNSIGNED` 主键、`device_id`、`temp_c`、`humidity`、`rssi`、`reported_at`、联合索引 `idx_device_time(device_id, reported_at)`）。附分区/时序库演进提示（超千万行迁 TDengine/TimescaleDB）。
  3. **Spring Boot 3.x 项目骨架与关键依赖**（`pom.xml`：`spring-boot-starter-web`、`spring-boot-starter-validation`、`spring-boot-starter-jdbc` 或 MyBatis、`mysql-connector-j`；MQTT 扩展可选 `spring-integration-mqtt` 或 `org.eclipse.paho.client.mqttv3`）。注明 JDK 21 LTS 与 `application.yml` 环境变量占位符（`${DB_URL}`/`${DB_USER}`/`${DB_PASSWORD}`）。
  4. **Spring Boot 完整可运行核心类**（紧凑清晰）：
     - `TelemetryRequest`（Java `record` + `@NotBlank` / `@DecimalMin` / `@DecimalMax` 校验）
     - `TelemetryController`（`POST /api/v1/telemetry` 校验 `X-Device-Token` 常量时间比对 + 入库；`GET /api/v1/telemetry/latest?deviceId=...` 返回最近 N 条）
     - `TelemetryRepository`（`JdbcTemplate` **100% 参数化 `?`**，严禁字符串拼接！）
     - 可选精简示例：`MqttIngestService`（订阅 `iot/+/telemetry`，解析 JSON 复用同一 `save()`，实现 HTTP/MQTT 双入口同表）
  5. **ESP32 Arduino C++ 联调客户端**：周期采样 → 组装 JSON → HTTP POST 上报局域网 Spring Boot（提醒：**必须填电脑局域网 IP 如 `192.168.1.50:8080`，绝不能填 `127.0.0.1` 或 `localhost`！**）→ 打印 HTTP 状态码与服务端响应。
  6. **端到端联调命令与预期输出**：Windows 防火墙放行 `8080`（仅专有局域网）、`curl` 先测通 Spring Boot → 再上电 ESP32 → `SELECT * FROM iot_telemetry ORDER BY id DESC LIMIT 5;` 看到真实记录。
  7. **7 条新手必踩坑表 + 双向扩展**：`Connection refused`（填了 localhost/防火墙拦截）、`401`（Token 错或头名拼写错）、`400`（JSON 字段名/类型错）、中文乱码（`utf8mb4`）、时区差 8 小时（统一 UTC 或 `serverTimezone=Asia/Shanghai`）、高频上报撑爆 MySQL（改批量/MQ/TSDB）、公网安全（禁裸露 3306，改 Nginx TLS + 独立账号）。附 `springboot-zero-to-job` 与 `mysql-zero-to-job` 延伸学习链接。

### 【R7-T7｜Home Assistant 路线串联与双向互链】
- **文件**：
  - `E:\ZeroToJobHub\data\courses.manifest.json`（仅 `roadmaps` 中 `id == "esp32-ai-voice-maker-pro"`）
  - `courses/smarthome-ha-esphome-nodered-course/chapters/book.md`（`lesson-1`/`lesson-7` 末尾一行回链）
- **要求**：
  1. 在 `esp32-ai-voice-maker-pro` 路线中插入 `smarthome-ha-esphome-nodered-course`（建议放在 `led-matrix-marquee-rgb-course` 之后或 `iot-smart-control-camera-uv-android-course` 之后、`career-interview-ai-portfolio` 之前，保持起点 `electronics-circuits-foundation` 不变！），并在路线描述里注明与 `ESP32 → MQTT → Home Assistant` 的衔接。
  2. 在 `smarthome-ha-esphome-nodered-course` 中回链 `esp32-arduino-micropython-zero-to-master-course` 新增的 Spring Boot/MySQL 入库课，形成「本地智能控制（HA）」与「自研云端/数据库（Spring Boot + MySQL）」两条清晰分支对比表（3 行即可，不冗余）。

### 【R7-T8｜全站重建、资产保活、三次独立自检与交付报告】
1. 依次重建：
   - `esp32-arduino-micropython-zero-to-master-course`（保留 `.prereq-card`、`v20/v13`、`esp32_maker_lab.html` 挂件）
   - `iot-internet-of-things-course`（**精准回注 3 张 `<figure class="ztjh-inline-illus">`** + `.prereq-card` + `v20/v13`）
   - `smarthome-ha-esphome-nodered-course`（保留 `.prereq-card`、`ha_automation_builder.html` 挂件、`v20/v13`）
2. 跑通：`inject_origins.py` → `build_catalog.py` → `release_check.py --check-only` → `verify_hub.py`。
3. 核验全部 9 项需求命中表、`SQL 参数化`（零拼接）、`0 硬编码真实密钥`、`0 Classic BT 误导`、`0 &lt;!-- 泄漏`、`329` 图解、`353` 起源卡、`72` 默认展开 `ztjh-deepdive`、`18` 门镜像课零改动、总仓增量 ≤ `0.8 MB`。
4. 写入 `E:\ZeroToJobHub\docs\DEEPSEEK_ROUND7_FINAL_REPORT_2026-12-31.md`（附 9 项前后对照表、新增/改写文件清单、联网核验 URL 列表、`verify_hub.py` 原样输出）。

---

## 3. 强制「三次独立自检（Triple-Pass）」执行回路

```text
FOR task_id IN [R7-T1 .. R7-T8]:
  Pass 1（施工与联网核验）:
    - 备份目标课全部 <figure class="ztjh-inline-illus"> 与 .prereq-card
    - 核实 Arduino-ESP32 开发板索引 URL、Spring Boot/MySQL 当前 LTS 写法、S3/C3/C6 BLE 差异
    - 精确写入章节（零口水话；每段代码可编译/逻辑闭环）
    - 重建 HTML 并精准按 <article id="lesson-N"> 回注资产
  Pass 2（技术正确性与安全复查）:
    - 核对 SQL 零拼接、Spring Boot 无硬编码密码、无 127.0.0.1 误导、无公网裸露 3306/1883
    - 核对 ESP32 引脚安全（无 5V 直连、无 Strapping 误用、标明 S3/C3/C6 无 Classic BT）
    - 核对 HA Auto-Discovery JSON 语法合法（json.loads 通过）、Java/SQL/C++ 括号与字段名一致
  Pass 3（结构与红线保活复查）:
    - 校验 cards==toc==total、inline_illus=329、origin_cards=353、ztjh-deepdive open=72
    - 校验 v20/v13 未降级、0 &lt;!-- 泄漏、4 门只读镜像课（springboot/mysql/c/cpp）时间戳与哈希零变更
    - 校验 repo 增量 ≤ 0.8 MB、更新 docs/deepseek_round7_state.json -> 立即推进下一任务，禁止中途停下！

FINALIZE:
  输出 docs/DEEPSEEK_ROUND7_FINAL_REPORT_2026-12-31.md
  至此一次性通知用户：「R7-T1 ~ R7-T8 全部完成并完成三次自检，请 PM 终审」。
```
