# ZeroToJobHub 第七轮终审报告：ESP32 九步学习闭环补齐

> 执行人：DeepSeek  
> 日期：2026-12-31  
> 结果：`R7-T1 ~ R7-T8` 全部完成；`release_check.py --check-only` 与 `verify_hub.py` 均为 `PASS`。

## 1. 九项需求前后对照

| 正确学习序 | 主题 | 施工前（主单 Gate 0 审计） | 本轮完成后 | 结论 |
| ---: | --- | --- | --- | --- |
| 1 | 电子元件、供电与安全接线 | 无九步总导航与最小物料清单 | `book.md:17-46` 新增 1→9 导航表和 50 元物料最小清单，含电阻、LED、DHT22/BME280、电源与数据线判据 | 完成 |
| 2 | ESP32 芯片、开发板、GPIO | 选型表未完整标出 Classic BT、Strapping 与 ADC2 差异 | `book.md:111-127` 增补经典款、S2、S3、C3、C6 选型及蓝牙/启动脚/ADC2 边界表 | 完成 |
| 3 | Arduino IDE 2.x | 与 PlatformIO、Thonny 混讲，缺官方索引、界面操作和报错表 | `book.md:261-286` 新增七步安装、官方开发板索引、Boards/Library Manager、串口监视器/绘图仪及 6 大报错表；原 PlatformIO/Thonny 内容保留 | 完成 |
| 4 | 嵌入式 C/C++ | 第 13 课偏薄，缺最小语法单元和系统课互链 | `book.md:970-1109` 新增 8 个语法单元，每个单元代码不超过 12 行，并链到只读 `c-zero-to-job` / `cpp-zero-to-job` | 完成 |
| 5 | GPIO 与按钮 | 缺非阻塞短按/长按完整状态机 | `book.md:300-317` 补接线与最小读键验证，`book.md:523-586` 补非阻塞消抖状态机和串口输出 | 完成 |
| 6 | Wi-Fi 与蓝牙 | 未明确 S3/C3/C6 不支持 Classic BT，缺手机实测闭环 | 第 16 课补 STA 重连与凭证隔离；第 19 课明确 Classic BT 仅经典 ESP32 支持，补 NimBLE 2.x GATT 与 nRF Connect 步骤，修复 `0x00` 被 `c_str()` 截断的问题 | 完成 |
| 7 | HTTP 与 MQTT | 缺 HTTPS GET 与安全 POST 完整示例，MQTT/HA 验收不闭合 | 第 17 课补 HTTPS GET（根证书校验）与 Token POST、超时、退避；第 18 课补 Topic、rc/TLS/LWT/Retained 和 HA 自动发现 | 完成 |
| 8 | ESP32 → Spring Boot → MySQL | 课程完全缺失该链路 | 新增第 33 课，覆盖 7 大模块；原附录顺延为 `lesson-34`；同步 `course.json` 与 manifest 为 33 课；IoT 课加精简分支表和回链 | 完成 |
| 9 | Home Assistant 路线与分支 | `smarthome-ha-esphome-nodered-course` 未进入专精路线 | manifest 路线新增 HA 节点且保留 `electronics-circuits-foundation` 为起点；HA 第 1 课加三行分支表，第 7 课加回链 | 完成 |

## 2. 改动文件清单

| 类型 | 文件 | 规模 / 说明 |
| --- | --- | --- |
| ESP32 正文 | `courses/esp32-arduino-micropython-zero-to-master-course/chapters/book.md` | 2933 行，168,807 bytes |
| ESP32 元数据 | `courses/esp32-arduino-micropython-zero-to-master-course/course.json` | 标题、副标题和 33 课口径 |
| ESP32 HTML | `courses/esp32-arduino-micropython-zero-to-master-course/ESP32零基础到精通_Arduino与MicroPython双栈创客实战教程.html` | 3111 行，303,581 bytes；`esp32_maker_lab` 已保留 |
| IoT 正文 | `courses/iot-internet-of-things-course/chapters/book.md` | 561 行；第 12 课末新增两条入库分支 |
| IoT HTML | `courses/iot-internet-of-things-course/物联网IoT_全链路零基础到工程教程.html` | 373 行；3 张 `ztjh-inline-illus` 全部保留 |
| HA 正文 | `courses/smarthome-ha-esphome-nodered-course/chapters/book.md` | 853 行；第 1 课三行分支表、第 7 课回链 |
| HA HTML | `courses/smarthome-ha-esphome-nodered-course/全屋智能与低代码IoT中枢_HomeAssistant_ESPHome_NodeRED与Matter实战教程.html` | 793 行；`ha_automation_builder` 已保留 |
| 课程清单 | `data/courses.manifest.json` | ESP32 33 课；路线新增 `smarthome-ha-esphome-nodered-course` |
| 目录生成物 | `data/catalog.js`、`data/catalog.json`、`data/course-details.js`、`data/search-index.js` | `build_catalog.py` 生成；353 门、11,424 节 |
| 首页同步 | `index.html` | 仅同步 `statTotalLessons=11,424` 与 `catalog.js?v=d17a211e` |
| 检查点 | `docs/deepseek_round7_state.json` | 8 项任务置为 DONE，记录三重自检数据 |
| 本报告 | `docs/DEEPSEEK_ROUND7_FINAL_REPORT_2026-12-31.md` | 本轮终审报告 |

说明：`index.html` 仅按 `COURSE_AUTHORING_STANDARD.md:124` 的构建收尾要求同步目录哈希与静态总课数；没有改首页布局、脚本或业务入口。首次 `verify_hub.py` 正因该静态数字仍为 11,423 而报 `statTotalLessons` 不一致，同步后重跑 PASS。

## 3. 官方资料与地址核验

| 资料 | HTTP 结果 | 采用结论 |
| --- | ---: | --- |
| `https://www.arduino.cc/en/software` | 200 | Arduino IDE 2.x 官方下载入口 |
| `https://espressif.github.io/arduino-esp32/package_esp32_index.json` | 200 | Arduino IDE 开发板管理器索引 |
| `https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html` | 200 | Arduino-ESP32 官方安装步骤 |
| `https://repo1.maven.org/maven2/org/springframework/boot/spring-boot-starter-parent/maven-metadata.xml` | 200 | 核验 3.5 系列最新元数据为 `3.5.16` |
| `https://spring.io/projects/spring-boot` | 200 | Spring Boot 官方版本与迁移入口 |
| `https://docs.spring.io/spring-boot/3.5/system-requirements.html` | 200 | Spring Boot 3.5 的 JDK 要求 |
| `https://dev.mysql.com/doc/refman/8.4/en/` | 403 | Oracle 对自动抓取返回 403，非 404；正文以 MySQL 8.4 LTS 官方手册为准 |
| `https://www.home-assistant.io/integrations/mqtt/#mqtt-discovery` | 200 | HA MQTT Discovery 字段与发现主题 |
| `https://api.open-meteo.com/v1/forecast?...current=temperature_2m,relative_humidity_2m` | 200 | 第 17 课免 Key 示例，实际返回 `current` JSON |

未写任何未经查证的补丁号；Spring Boot 示例只固定到已核验存在的 `3.5.16`，并注明后续以官方版本说明和迁移指南为准。

## 4. Triple-Pass 自检

### Pass 1：施工与重建

- ESP32 课程重建为 `33 课 + 1 个合并附录`，HTML 为 `cards=toc=total=34`。
- IoT 课程为 `cards=toc=total=27`，原有 3 张内联 WebP 图解按原 lesson 精准回注。
- HA 课程为 `cards=toc=total=27`，原有离线挂件与 `.prereq-card` 保留。
- 三门课均未引入外部脚本或外部图片；`inject_origins.py` 在重建过程中累计补齐 3 门本源卡，最终一轮更新 1 门。

### Pass 2：技术正确性与安全复查

- `TelemetryRepository` 的 INSERT/SELECT 使用 JDK 21 文本块与占位符，所有值由 `?` 绑定；没有把 `deviceId`、`sampleId` 或数字拼进 SQL。
- Spring Boot 数据库地址、用户名、密码来自 `DB_URL/DB_USER/DB_PASSWORD` 环境变量；设备 Token 只保存 `BINARY(32)` SHA-256 摘要，使用 `MessageDigest.isEqual()` 常量时间比较。
- ESP32 示例使用电脑局域网 IP，`127.0.0.1` 只用于 Spring Boot 本机或 curl 调试；文中禁止裸露 MySQL `3306`、MQTT `1883`，并说明 `uk_device_sample` 只防重试重复入库，不能单独抵御主动重放。
- HTTPS GET 使用根证书校验；没有留下 `setInsecure()` 生产示例。MQTT 章节写明 TLS 8883 迁移，不把明文 Broker 映射到公网。
- Classic BT 说明只让经典 ESP32 使用 `BluetoothSerial`；S2 无蓝牙，S3/C3/C6 仅 BLE。NimBLE 回调按原始字节长度读取，`0x01/0x00` 与 ASCII `1/0` 均能控灯。
- HA Auto-Discovery 已改成与 C++ 示例同一套主题的 `switch` 发现报文，`state_topic`、`command_topic` 与 payload 全部一致；`json.loads()` 实测通过。
- 删除 PowerShell `Invoke-Expression` 联调写法；修正术语表中把 S3 写成对象存储的旧误。
- 代码中的密码、Token、数据库密码均为明确占位符或 `Read-Host` 输入；未写入真实账号、密钥或证书私钥。

### Pass 3：资产、版本、体积与只读镜像

| 检查项 | 最终值 |
| --- | ---: |
| 全站 `ztjh-inline-illus` | 329 |
| 全站起源卡 | 353 |
| 全站默认展开 `ztjh-deepdive` | 72 / 72 |
| `unified-theme.css?v=20` | 353 个课程页，0 降级 |
| `reader-chrome.js?v=13` | 353 个课程页，0 降级 |
| 本轮修改 3 门的可见注释泄漏 | 0 |
| 受保护 18 门镜像/数据驱动课哈希变化 | 0 |
| 课程目录体积增量 | 113,317 bytes（0.108 MB） |
| 全仓体积增量 | 114,334 bytes（0.109 MB） |
| 体积红线 | ≤ 0.8 MB，通过 |

`has_comment_leak` 的全局启发式另有 2 个命中，均在只读受保护课程 `springboot-zero-to-job` 与 `java-mybatis-handbook` 的转义代码示例中；它们不是本轮新增，且两门课哈希与基线一致，按“只读镜像严禁修改”保留原样。本轮修改的 3 门课为 0 命中。

## 5. 最终构建与校验原文

内容冻结后的收尾命令：

```powershell
python -B E:\ZeroToJobHub\scripts\inject_origins.py
python -B E:\ZeroToJobHub\scripts\build_catalog.py
python -B E:\ZeroToJobHub\scripts\release_check.py --check-only
python -B E:\ZeroToJobHub\scripts\verify_hub.py
```

```text
[OK] inject_origins: updated=1 / 353, missing=0
[OK] courses=353 (IT=216, hobby=137), lessons=11424, total_size=98.47MB, catalog.js=580.7KB, course-details.js=562.6KB, search-index.js=1592.4KB (17128 headings)
[OK] CSS brace balance verified (4 files)
[OK] JS syntax verified (5 files)
[OK] release_check --check-only passed
```

`verify_hub.py` 最终原样输出：

```text
Verified HTML files scanned: 665
Courses: 353 (IT=216, hobby=137), Lessons=11424, Size=98.47MB
Unique done keys: 353 / 353
External scripts: 0, gstatic remnants: 0
Scratch source path absent on this Windows user (skipped); mirrored courses intact in courses/: 17/17
PASS: ZeroToJobHub static portal passed all checks!
```

## 6. 边界与交接

- 未执行 `git add` / `git commit` / `git push` / `git reset --hard`，未打开浏览器，未新建测试文件。
- 未修改 `assets/app.js`、`styles.v4.css`、`course-runtime/*`、`scripts/*`、`springboot-zero-to-job`、`mysql-zero-to-job`、`c-zero-to-job`、`cpp-zero-to-job` 或 scratch 原目录。
- 本轮是静态构建与资料核验；真实 ESP32 烧录、MySQL 实例和 HA Broker 的现场联调仍需按第 33 课步骤在对应硬件/局域网环境验收。

R7-T1 ~ R7-T8 全部完成并完成三次自检，请 PM 终审
