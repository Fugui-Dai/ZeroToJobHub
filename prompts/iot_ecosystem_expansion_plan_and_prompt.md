# ZeroToJobHub「物联网与智能控制」深度挖掘计划文档与优化提示词

> 生成日期：`2026-12-29`
> 所属分类：`cat-iot`（左侧菜单栏「物联网智能控制」）
> 执行状态：**P0（4 门新课 + 4 个离线互动工具 + 1 条全闭环路线）立即执行**；P1 列入后续可选迭代。

---

## 一、帮你优化后的提示词（可直接复用）

> **优化版提示词**：
>
> 请你以 `E:\ZeroToJobHub\AGENTS.md` 定义的「教授级全能导师 × 20 年一线老师傅」身份，对 `E:\ZeroToJobHub` 现有的物联网（`cat-iot`）及周边课程（嵌入式、无线协议、音视频、时序库、工业 PLC、Android）做一次**零遗漏的全链路缺口盘点**：
> 1. 先检查哪些关键词和实战场景完全空白或一笔带过（避免重复建课）；
> 2. 按「**零基础 DIY → 全屋智能 → 端侧与手机控制 → 工业物联网网关 → 安防视频接入 → 云平台/海量连接/安全 OTA → 量产认证与合规**」七层能力模型输出计划文档，明确 P0（必补）与 P1（后续拓展）；
> 3. 立即落地 **P0 全部核心缺口课程**，每门课必须满足：
>    - 适合零基础起步，名词配大白话 + 生活类比，拒绝空话；
>    - 包含真实可复制的参数、配置片段、代码或协议帧示例，以及常见踩坑排障、5 分钟练习、`<details>` 自测、附录速查表与「老师傅压箱底」；
>    - 每门课配 **1 个 100% 离线、支持深浅色主题切换的互动实验小工具**（零外部 CDN）；
>    - 严守安全与合规红线（220V 强电持证隔离、UV-C 硬件联锁、摄像头隐私与授权、MQTT/API 零硬编码与禁匿名公网裸奔）；
> 4. 全部新课挂载至左侧菜单栏 **`物联网智能控制`（`cat-iot`）**，新建一条从零基础到物联网架构师的全闭环路线图（零先修倒挂）；
> 5. 运行 `hobby_book_builder.py` 与 `build_catalog.py` 完成静态构建，并同步更新 `index.html`、`README.md`、`DESIGN.md` 统计数据。

---

## 二、全站 365 门课程物联网缺口盘点矩阵

| 物联网能力层 | 站内已有基础 | 关键词实扫盲区 | 结论与规划 |
| --- | --- | --- | --- |
| **1. 基础电路与 MCU** | `electronics-circuits-foundation`、`stm32-hal-rtos-baremetal-course`、`esp32-arduino-micropython-zero-to-master-course`、`esp32-idf-lvgl-iot-firmware-course` | — | ✅ 已齐备 |
| **2. 端侧综合控制与手机 App** | `iot-smart-control-camera-uv-android-course`（UV/开关/联锁/ESP32-CAM/Android）、`esp32-cam-ai-voice-xiaozhi-course` | — | ✅ 已齐备 |
| **3. 无线协议层** | `bluetooth-wifi-wireless-course`、`wireless-lpwan-nfc-uwb-rf-course`（NFC/UWB/Zigbee/Thread/Matter/LoRa/NB-IoT） | — | ✅ 已齐备 |
| **4. 全屋智能与低代码自动化** | 仅在 ESP32 课零星提及 `ESPHome`（2 次） | **`Node-RED`: 0 门**；无系统 `Home Assistant` / `Zigbee2MQTT` / `Matter` 本地优先实操课 | 🔴 **P0-1 必补**：`smarthome-ha-esphome-nodered-course` |
| **5. 云平台、规则引擎与安全 OTA** | `iot-internet-of-things-course`（入门概览）、`timeseries-db-prometheus-timescale` | **`ThingsBoard`: 0 门**、**`OTA差分`: 0 门**；缺少 `MQTT 5.0` / `EMQX` ACL 集群 / 影子模型 / 差分与 A-B OTA 灰度回滚实战 | 🔴 **P0-2 必补**：`iot-cloud-emqx-ota-platform-course` |
| **6. 工业物联网（IIoT）与边缘网关** | `industrial-plc-newenergy`（偏电气/PLC） | 缺少面向软件/IoT 工程师的 **`RS-485` + `Modbus RTU/TCP` CRC 帧解析 + `OPC UA` + `Sparkplug B` + 边缘断网续传**专修课 | 🔴 **P0-3 必补**：`iiot-modbus-rs485-opcua-gateway-course` |
| **7. 安防摄像机、NVR 与视频接入** | `av-ffmpeg-webrtc-course`（偏音视频开发）、`esp32-cam`（创客小板） | **`ONVIF`: 0 门**；缺少真实 IPC 接入（`RTSP` / `ONVIF` / `GB28181` / `MediaMTX` / `Frigate` 本地 AI 与隐私合规） | 🔴 **P0-4 必补**：`iot-nvr-rtsp-onvif-frigate-course` |
| **8. 量产认证与硬件合规** | `pcb-kicad-emc-hardware-design-course`（偏 EMC）、`SRRC` 仅零星提及 | **`3C认证` / `CCC认证`: 0 门**；缺少 `SRRC / 3C / CE / FCC / BQB / IP 防护` 选型、测试流程与报价避坑课 | 🟡 **P1 后续建议**：`iot-hardware-cert-mass-production-course` |
| **9. 野外蜂窝与低功耗电池专修** | `wireless-lpwan-nfc-uwb-rf-course` 已有原理 | 可后续增补 `4G Cat.1` / `NB-IoT` / 太阳能 MPPT / 锂亚硫酰氯电池 / 天线净空实测专题课 | 🟡 **P1 后续建议** |
| **10. 商业生态对接（微信小程序/涂鸦/米家）** | 已有微信小程序与 Android 控端基础 | 可后续增补「微信小程序 BLE/MQTT 控设备 + 商业云接入与海外合规」专题 | 🟡 **P2 可选拓展** |

---

## 三、本次 P0 执行清单（4 门新课 = 104 课 + 12 附录 + 4 个互动工具）

1. **`smarthome-ha-esphome-nodered-course`**（26 课 + 3 附录）
   - 标题：`全屋智能与低代码 IoT 中枢：Home Assistant、ESPHome、Zigbee2MQTT、Node-RED 与 Matter 实战（26 课 + 3 附录）`
   - 互动小工具：`ha_automation_builder.html`（HA YAML 自动化生成器 + ESPHome 配置模板器 + 协议选型器）
2. **`iot-cloud-emqx-ota-platform-course`**（28 课 + 3 附录）
   - 标题：`IoT 云平台、EMQX 集群、ThingsBoard 与安全差分 OTA 工程实战（28 课 + 3 附录）`
   - 互动小工具：`iot_cloud_capacity_lab.html`（连接/带宽/存储估算器 + MQTT ACL 权限模拟检验器 + OTA 灰度回滚演练）
3. **`iiot-modbus-rs485-opcua-gateway-course`**（26 课 + 3 附录）
   - 标题：`工业物联网 IIoT 与边缘网关实战：RS-485、Modbus RTU/TCP、OPC UA 与断网续传（26 课 + 3 附录）`
   - 互动小工具：`modbus_frame_calculator.html`（Modbus RTU HEX 帧组装 + 实时 CRC-16/MODBUS 计算 + RS-485 排障清单）
4. **`iot-nvr-rtsp-onvif-frigate-course`**（24 课 + 3 附录）
   - 标题：`物联网安防监控与视频接入实战：RTSP、ONVIF、GB28181、MediaMTX 与 Frigate 本地 AI（24 课 + 3 附录）`
   - 互动小工具：`nvr_storage_stream_calc.html`（录像码率/硬盘天数计算器 + RTSP 地址脱敏与拼装器 + 隐私合规自检清单）

完成后，`cat-iot`（左侧菜单栏「物联网智能控制」）将从 **5 门** 升级为 **9 门** 完整闭环体系，并配套新建全站学习路线图 **`iot-zero-to-architect-fullpath`（物联网从零到架构师全闭环路线）**。

---

## 四、质量与安全红线验收标准

- [ ] 全部 4 门新课与 4 个小工具均为 **100% 离线单文件**（`ext_scripts=0`，无外部 CDN）。
- [ ] 小工具全部支持深色/浅色主题自动适配，零 `alert()`、零硬编码危险默认密码。
- [ ] 严守法律与安全边界：强电接线持证隔离、安防监控严禁未授权偷拍与公网裸奔、工业 PLC/Modbus 写入严禁未授权操作真实产线。
- [ ] 全量执行 `hobby_book_builder.py` 与 `build_catalog.py`，并同步更新 `index.html`、`README.md`、`DESIGN.md`（不自动运行 `verify_hub.py` 测试或 `git commit`/`push`）。
