## 附录十：入职按组查阅：芯片厂私有工具与细分模块速查手册

> 这一章平时**不用死背**，入职对应团队（基带/Modem、安全/生物识别、视频 DRM、车机以太网）时直接翻出来，10 分钟即可听懂老员工在聊什么。

### 1. 芯片厂私有抓包与调试工具

| 平台 | 工具名称 | 大白话用途 | 典型产物 / 排查场景 |
| --- | --- | --- | --- |
| **高通 (Qualcomm)** | **`QXDM`**（配 **`QCAT`** / **`QUTS`**） | 给基带 Modem、射频、GPS、音频 DSP 抓底层二进制协议日志的“透视镜” | `.isf` / `.qmdl` 日志；排查无信号、掉话、5G 切换异常、GPS 漂移、基带崩溃（`SSR` / `SubSystem Restart`） |
| **高通 (Qualcomm)** | **`QPST` / `QFIL`** | 救砖烧录工具（连 **9008 EDL** 紧急下载模式） | 手机连 `fastboot` 都进不去时，强刷分区镜像恢复 |
| **联发科 (MediaTek)** | **`MobileLog` / `MTKLogger`** | MTK 手机上自带的“一键全量抓包 App” | 同时录制 `AP Log`（Android/Kernel）、`MD Log`（Modem）、`BT/Wi-Fi Log`、`Network Log` |
| **联发科 (MediaTek)** | **`GAT`**（Generic Analysis Tool） | 电脑端 MTK 官方综合分析器 | 解析 `DB` 异常数据库文件（`AEE` 捕获的 ANR/Crash/NE/KE）、查看内核与调度信息 |
| **紫光展锐 (UNISOC)** | **`ylog` / `Logel`** | 展锐平台系统与基带日志采集分析工具 | 类似 MTK `MobileLog` + `GAT`，区分 AP 侧与 CP（通信处理器）侧日志 |

> **小提醒**：这些私有工具大多为 Windows 桌面软件且需原厂授权/内部账号获取；入职前只需知道“AP 侧归 Android Framework 查（`logcat`/`Perfetto`/`Tombstone`），Modem/射频侧要同步抓私有日志提原厂工单”即可。

---

### 2. 四大细分冷门模块主链路速查

#### 模块 A：`NFC`（刷公交卡 / 门禁 / 碰一碰）
```text
App (NfcAdapter / HostApduService)
  ↓ Binder
NfcService (packages/apps/Nfc) + libnfc-nci（NCI 协议栈，多为 C++/Rust 演进中）
  ↓ AIDL HAL (android.hardware.nfc)
NFC 控制器芯片驱动 (/dev/pn553 等) → 线圈射频感应！
```
- **3 个核心词**：**`NDEF`**（标准化小数据格式，如网址/名片）、**`HCE`**（Host-based Card Emulation，不靠实体 SIM 卡由 App 在软件里模拟门禁/公交卡）、**`eSE`**（独立安全芯片，银行卡/交通卡密钥放里面更安全）。
- **常见排查入口**：`adb shell dumpsys nfc`、抓 HCI/NCI 协议日志看轮询状态与卡片响应。

#### 模块 B：`Biometric` 生物识别（指纹 / 人脸解锁与支付）
```text
App (BiometricPrompt)
  ↓ Binder
BiometricService（统一仲裁：强/弱生物识别等级 Class 3/2/1 与防暴力尝试次数限制）
  ↓
FingerprintService / FaceService
  ↓ AIDL HAL (android.hardware.biometrics.fingerprint / face)
TEE（Trusted Execution Environment，可信执行环境 / TrustZone）
  └── 指纹/人脸特征提取、加密存储、比对全部在 TEE 内隔离完成！
```
- **核心铁律（高频安全考点！）**：原始指纹/人脸图像和特征模板**绝不允许离开 TEE 进入普通 Android 系统内存**！Android 侧只拿到一个“比对通过/失败”结果以及由硬件密钥签名背书的 **`HAT`（Hardware Authentication Token）**，交给 `Keystore / KeyMint` 解锁支付密钥。
- **常见排查入口**：`adb shell dumpsys biometric`、`adb shell dumpsys fingerprint`。

#### 模块 C：`Widevine DRM`（高清正版视频加密）
```text
视频 App (ExoPlayer / Media3 → MediaDrm + MediaCrypto)
  ↓
DrmHal / MediaCas / drmserver (Widevine CDM 插件)
  ↓
L1（全硬件安全解码路径 → 渲染直达受保护显存，支持 1080p/4K HDR）
vs
L3（纯软件解密路径 → 安全性较低，通常最高只允许 480p 标清播放！）
```
- **日常现象秒懂**：为什么有些手机解锁 Bootloader、刷机或 TEE 密钥丢失后，看 Netflix / Disney+ 突然变成模糊标清？因为 **Widevine 认证等级从 `L1` 降级成了 `L3`**（且受保护画面截屏/录屏会变黑屏，因为 `Surface` 标了 `FLAG_SECURE`！）。
- **常见排查入口**：`adb shell dumpsys media.drm`、检查 `SurfaceFlinger` 图层是否带 `SECURE` 标志。

#### 模块 D：车载以太网协议（`SOME/IP` 与 `DoIP`）
随着新能源车电子电气架构向“中央计算 + 区域控制器”演进，百兆/千兆车载以太网正逐步替代低带宽的传统 CAN 总线：

| 协议 | 全称与大白话 | 和 Android / CAN 的关系 |
| --- | --- | --- |
| **`SOME/IP`** | **S**calable service-**O**riented **M**iddlewar**E** over **IP**（跑在车内局域网上的“面向服务远程调用”） | **可以类比成“跨车机/域控芯片版的 Binder”！**（支持请求/响应、事件订阅 `Pub/Sub`、以及 **`SOME/IP-SD`** 动态服务发现——谁上线了自动广播）。常通过 `VHAL` 桥接进 AAOS `CarService`！ |
| **`DoIP`** | **D**iagnostics **o**ver **IP**（ISO 13400，跑在以太网 TCP/UDP 上的车辆诊断与刷写协议） | 过去靠低速 CAN（`UDS on CAN`）刷车机/ECU 固件要等很久；`DoIP` 跑在车载以太网上，**吞吐量暴涨**，支撑高速产线刷写、远程故障诊断（`DTC` 故障码）与整车 OTA！ |

---
