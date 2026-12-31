# 微信小程序控制智能硬件实战：BLE 配网、GATT 协议、分包传输与商业绑定交付（24 课 + 3 附录）


> *隐私与安全红线：小程序须按微信官方要求披露隐私保护指引并获用户同意后才调用蓝牙/定位权限；配网结束后设备须关闭无鉴权配网广播，严禁明文泄露用户 Wi-Fi 密码或管理员凭证。*

> **课程衔接**：蓝牙底层理论见 [蓝牙（Classic / BLE）与 Wi-Fi 无线互联](../bluetooth-wifi-wireless-course/蓝牙BLE与WiFi无线互联开发实战_含Android专题教程.html)；Android 原生控端见 [智能硬件·UV·开关·Android 控制](../iot-smart-control-camera-uv-android-course/物联网智能硬件与Android手机控制实战_摄像头_紫外线_安全联锁与开关教程.html)。

## 阶段一：扫码即控的商业入口与 BLE 基础（第 1–5 课）

### 第 1 课 `【零基础必修】` 为什么国内 80% 智能硬件首选“微信小程序控设备”？

**大白话定义**：**BLE 配网** 是指手机通过低功耗蓝牙（Bluetooth Low Energy）建立短距无线通道，把家里路由器的 Wi-Fi 名称（`SSID`）、密码以及云端绑定令牌安全传递给新拆封的智能硬件，让硬件自己连上路由器并上线云端。

**生活类比**：新买的智能灯像刚搬进小区的邻居，没有网线也不知道家里 Wi-Fi 密码。小程序先通过蓝牙（像在门外近距离递纸条）把 Wi-Fi 账号密码和门牌钥匙交给灯，灯联网报到后，之后你人在外地也能通过云端远程控制它。相比让用户下载上百 MB 的独立 App、注册账号收验证码，微信扫码直接打开小程序大幅缩短了首控路径。

#### 小程序 BLE 配网端到端架构

```text
[手机微信扫码机身二维码]
        |
        v
[微信小程序] --(1.申请一次性 bind_token)--> [业务云后端 (HTTPS)]
        |
        +--(2.扫描/连接 GATT/分包写入 SSID+PWD+bind_token)--> [BLE 通道]
                                                                 |
                                                                 v
                                                         [智能硬件模组 (ESP32 等)]
                                                                 |
[小程序云控页] <---(4.WSS MQTT 状态回执)--- [MQTT/业务云] <---(3.连Wi-Fi+一机一密认领绑定)
```

| 链路对比维度 | 独立原生 App | 微信小程序 |
| :--- | :--- | :--- |
| 首次使用门槛 | 需去应用商店下载、安装、注册 | 扫码即开，无需下载安装 |
| 开发维护成本 | iOS / Android 两套栈或跨端打包 | 一套代码覆盖双端（须处理蓝牙系统差异） |
| 后台驻留与系统权限 | 支持更深入的后台常驻与系统能力 | 切后台受限，主打即开即控与订阅消息提醒 |
| 审核与域名要求 | 各应用商店审核 | 微信审核 + 强制合法备案 `HTTPS / WSS` 域名 |

> **主流开发工具 / IDE**：推荐使用 **微信开发者工具 / HBuilderX** 配合 **VS Code / WebStorm**，调试底层蓝牙协议配合手机端 **nRF Connect** 与抓包/串口工具；**勿用系统记事本编写代码**，**BLE 联调必须使用真机**（模拟器不支持真实蓝牙射频）。

<!-- WIDGET:ble_packet_frame_builder -->

**典型误区 vs 正确做法**：
- 错误做法：在微信开发者工具模拟器里点蓝牙按钮报错，就误判代码写错；或者把全部 Wi-Fi 账号密码塞进 1 个 `write` 调用指望兼容所有手机。
- 正确做法：先在 `ble_packet_frame_builder` 中对比不同 `MTU` 下的切包数量，再在真实 Android / iOS 手机上验证分包发送。

**检查项**：在计算器中将 `MTU` 从 `23` 切换至 `185`，记录同一段 Wi-Fi 配置载荷的分包数量变化。

### 第 2 课 `【零基础必修】` BLE GATT 四层结构：用「大楼 → 房间 → 抽屉」记住。

**GATT（Generic Attribute Profile，通用属性配置文件）** 定义了 BLE 设备连接成功后如何组织与读写数据。可用 **「整栋楼 → 楼层房间 → 抽屉 → 抽屉标签开关」** 建立直观模型：

```text
Peripheral 外设 (智能硬件整机，如“客厅香薰机”)
  └── Service 服务 (UUID 房间，如配网服务 0xFFF0)
        ├── Characteristic 特征值 (UUID 抽屉1，0xFFF1，属性: Write / WriteWithoutResponse)
        │     └── 小程序 -> 硬件 (下发指令/分包)
        └── Characteristic 特征值 (UUID 抽屉2，0xFFF2，属性: Notify)
              └── Descriptor 描述符 (CCCD 0x2902，写 0x0001 开启订阅推送开关)
                    └── 硬件 -> 小程序 (回传 ACK / 错误码 / 实时状态)
```

| 术语 | 作用 | 微信小程序对应 API |
| :--- | :--- | :--- |
| **Peripheral** | 对外发广播、等待被连接的硬件设备 | `onBluetoothDeviceFound` 发现目标 |
| **Service（服务）** | 按业务聚合一组特征值的逻辑容器 | `wx.getBLEDeviceServices` |
| **Characteristic（特征值）** | 实际读写字节流的通道，带 `Read`/`Write`/`Notify` 属性 | `wx.getBLEDeviceCharacteristics` / `writeBLE...` |
| **Descriptor（描述符）** | 附加配置（最常见是 `CCCD`，控制是否推送通知） | `wx.notifyBLECharacteristicValueChange` 底层自动写 |

**典型误区 vs 正确做法**：
- 错误做法：拿一个只有 `Read` 属性的特征值硬调用 `writeBLECharacteristicValue`，或忽略大小写比较导致部分手机找不到 UUID。
- 正确做法：UUID 对比统一转大写（如 `.toUpperCase()`），操作前先读取 `characteristic.properties` 校验对应权限位（`write` / `writeNoResponse` / `notify` / `indicate`）。

**检查项**：列出自家配网服务所需的最小 UUID 清单（1 个 `Service` + 1 个 `Write` 特征值 + 1 个 `Notify` 特征值）。

### 第 3 课 `【核心必学】` 广播包设计：别超过 31 字节。

BLE 传统广播包（Legacy Advertising Data）上限严格为 **`31` 字节**（如需更多信息，可配合同样 `31` 字节的 **扫描响应包 Scan Response**）。

| AD 结构体 | 占用估算 | 建议放置内容 |
| :--- | :---: | :--- |
| Flags（广播模式） | `3 B` | 常见 `0x02 0x01 0x06`（通用可发现 + 禁用 BR/EDR） |
| Service UUID（16-bit） | `4 B` | 自家配网服务标识（如 `0xFFF0`），用于系统级精准过滤 |
| Manufacturer Data（厂商数据） | `6–12 B` | `2B` 公司/厂商 ID + `2B` 产品类型 `PID` + `1B` 状态位（未绑定/配网中）+ `6B` MAC 摘要 |
| Complete Local Name（简称） | `8–12 B` | 简短型号名（如 `DEV-A1`），放不下就移入 Scan Response |

```text
示例 31 字节广播布局（共 21 字节，留有余量）:
[02 01 06]                         -> Flags (3B)
[03 03 F0 FF]                      -> 16-bit Service UUID 0xFFF0 (4B)
[07 FF FF FF 01 02 01 00]          -> 厂商字段: 厂商ID(2B) + PID(0x0102) + 绑定态(01=待配网) + 保留(1B) (8B)
[07 09 55 56 42 2D 41 31]          -> Local Name "UVB-A1" (8B) -- 合计 23B <= 31B
```

**为什么把绑定状态位放进广播包**：用户扫描周边时，小程序直接过滤掉“邻居已绑定”的同类机器，仅置顶显示“闪烁待配网的新设备”，显著减少误连他人设备的投诉。

**典型误区 vs 正确做法**：
- 错误做法：把长中文产品名与 `128-bit` UUID 全塞进同一个传统广播包导致截断或芯片报参数溢出。
- 正确做法：主广播包放 `Flags + 16-bit UUID + 精简厂商字段`，完整设备名或额外版本字段移入 `Scan Response`。

**检查项**：用纸笔或脚本核算自己广播包的字节总长度，确认不超过 `31` 字节且包含绑定态标志位。

### 第 4 课 `【核心必学】` Android vs iOS 小程序蓝牙 3 大天生差异

同一套微信小程序代码，在 Android 与 iOS 上的蓝牙底层行为存在关键结构性差异。不提前隔离这些差异，上线后一半用户会出现无法绑定或设备认错。

| 差异点 | Android 微信 | iOS 微信 | 工程应对策略 |
| :--- | :--- | :--- | :--- |
| **`deviceId` 含义** | 硬件真实蓝牙 `MAC` 地址 | 系统随机生成的 **`UUID`**（每台手机均不同） | **严禁拿 `deviceId` 当后端硬件主键**；统一从 `Manufacturer Data` 或连接后读 `SN` 特征值获取真实唯一 ID |
| **定位权限与开关** | 部分老版本安卓系统扫描 BLE 依赖定位权限及 GPS 开关 | 不依赖定位开关 | 扫不到设备时按平台分支引导检查系统蓝牙与安卓定位开关 |
| **MTU 协商 API** | 支持调用 `wx.setBLEMTU({ deviceId, mtu })` 调大 | 由系统自动协商，手动调 `setBLEMTU` 会报错或被忽略 | 统一按平台兼容处理，协议层动态取实际有效载荷上限 `effPayload = mtu - 3 - headerLen` |
| **MAC 大小写与连接并发** | 同时扫描和连接易触发 `133` 错误 | 对短时间频繁重连敏感 | 找到即停扫、单线程串行操作 |

**典型误区 vs 正确做法**：
- 错误做法：小程序把 `res.deviceId` 直接 POST 给后端注册为设备 ID，结果丈夫用 iPhone 绑定后，妻子用 Android 扫描发现设备变成完全不同的 ID。
- 正确做法：数据库主键永远使用硬件出厂固化的 **`SN`（或芯片蓝牙真实 MAC / 设备证书 CN）**，`deviceId` 仅作小程序当次会话内的临时连接句柄。

**检查项**：切到顶部工具第 2 个 Tab，逐项核对并勾选 4 条双端差异检查项。

### 第 5 课 `【核心必学】` 小程序隐私弹窗与授权引导体验

微信平台要求涉及蓝牙、定位、剪贴板/Wi-Fi 信息读取的小程序在公众平台后台完整配置《用户隐私保护指引》，且须在用户明确同意后才能调用对应接口（以微信官方最新审核规则为准）。

```javascript
// 检查隐私授权前置态 -> 用户拒绝蓝牙时友好引导打开设置页
function ensureBleAuthorized() {
  return new Promise((resolve, reject) => {
    wx.getSetting({
      success(res) {
        if (res.authSetting['scope.bluetooth'] === false) {
          wx.showModal({
            title: '需要开启蓝牙权限',
            content: '连接附近智能硬件并完成配网需要使用手机蓝牙，请前往设置开启。',
            confirmText: '去设置',
            success: (m) => m.confirm ? wx.openSetting({ success: resolve, fail: reject }) : reject(new Error('USER_DENY'))
          });
        } else {
          resolve();
        }
      },
      fail: reject
    });
  });
}
```

**典型误区 vs 正确做法**：
- 错误做法：用户点了拒绝后页面只弹一句 `openBluetoothAdapter:fail auth deny`，用户完全不知道怎么恢复。
- 正确做法：拒绝时展示明确用途说明并给出“去开启权限”按钮直达 `wx.openSetting`；涉及微信隐私接口弹窗时配合官方 `onNeedPrivacyAuthorization` 完成合规同意。

**检查项**：写出 2 句不带任何英文错误码的权限拒绝引导文案（分别对应“手机总蓝牙未开”和“微信未授权蓝牙”）。

## 阶段二：稳定连接状态机与分包协议（第 6–12 课）

### 第 6 课 `【核心必学】` 完整小程序 BLE 连接 8 步标准流程

把每一步写成可取消、带超时的 `Promise` 链，而不是多层回调嵌套地狱。

```text
1. openBluetoothAdapter        -> 初始化手机蓝牙适配器
2. startBluetoothDevicesDiscovery(services:[UUID], allowDuplicatesKey:false)
3. onBluetoothDeviceFound      -> 匹配自家 UUID / 厂商 PID / SN
4. stopBluetoothDevicesDiscovery -> [关键!] 找到目标立刻停扫，再发起连接!
5. createBLEConnection(timeout:10000) -> 建立 GATT 链路
6. setBLEMTU(仅Android可选) + getBLEDeviceServices + getBLEDeviceCharacteristics
7. notifyBLECharacteristicValueChange(state:true) -> 订阅回执, 留 100~200ms 给设备写完 CCCD
8. onBLECharacteristicValueChange -> 开始串行发送分包数据
```

```javascript
async function connectAndSubscribe(deviceId, serviceId, notifyUuid) {
  await wx.stopBluetoothDevicesDiscovery().catch(() => {}); // 关键：避免边扫边连触发133
  await wx.createBLEConnection({ deviceId, timeout: 10000 });
  if (wx.getSystemInfoSync().platform === 'android') {
    await wx.setBLEMTU({ deviceId, mtu: 185 }).catch(() => {});
  }
  await wx.getBLEDeviceServices({ deviceId });
  await wx.getBLEDeviceCharacteristics({ deviceId, serviceId });
  await wx.notifyBLECharacteristicValueChange({
    deviceId, serviceId, characteristicId: notifyUuid, state: true,
  });
  await new Promise((r) => setTimeout(r, 150)); // 等待固件完成 CCCD 写入
}
```

**典型误区 vs 正确做法**：
- 错误做法：开启扫描后找到设备不调用 `stopBluetoothDevicesDiscovery` 就直接发起连接，且开完 `Notify` 同一毫秒立刻发首包。
- 正确做法：严格执行“找到即停扫 → 连接 → 订阅 Notify → 短缓冲（如 `150ms`）→ 发首包”的顺序；如果安卓偶发 `10003` 连接超时，延迟 `300ms` 重试 1–2 次。

**检查项**：对照上面 8 步流程，标出自家现有配网代码中缺失或顺序颠倒的步骤。

### 第 7 课 `【核心必学】` 自定义二进制/分包协议设计（帧头 + 序号 + 校验）

BLE 默认最小 `MTU` 为 `23` 字节，扣除 `ATT` 协议头 `3` 字节后，单包最多只能传 **`20` 字节**。即使协商到 `MTU = 185`，网络库仍需设计可拆包、可拼包、可校验的传输帧。

```text
极简可靠分包帧格式（固定 5 字节头 + N 字节载荷 + 1 字节校验）:
┌────────┬──────┬──────┬───────┬──────┬───────────────────┬──────────┐
│ 0xAA   │ cmd  │ seq  │ total │ len  │ payload (N bytes) │ xor/crc8 │
│ 1 byte │ 1 B  │ 1 B  │ 1 B   │ 1 B  │ 0 ~ (mtu-3-6) B   │ 1 byte   │
└────────┴──────┴──────┴───────┴──────┴───────────────────┴──────────┘
```

| 字段 | 含义 | 作用 |
| :--- | :--- | :--- |
| `0xAA`（SOF） | 帧头同步字节 | 便于接收端从粘包/错位流中定位帧起始 |
| `cmd` | 指令码（如 `0x01` 配网、`0x02` 绑定确认、`0x81` 错误回执） | 路由到不同业务处理器 |
| `seq / total` | 当前包序号（`0..total-1`）与总包数 | 接收端检测漏包/乱序并在收齐后重组 |
| `len` | 本包有效载荷字节数 | 避免末尾填充字节污染 JSON/二进制解析 |
| `xor / crc8` | 对 `cmd..payload` 的异或或 CRC8 校验 | 拦截位翻转或截断脏帧 |

**典型误区 vs 正确做法**：
- 错误做法：直接把 JSON 字符串切两半发出去，没有帧头、序号与校验，一旦中间丢 1 字节接收端就卡死或解析报错。
- 正确做法：固定协议头 + `seq/total` + 校验尾，接收端维护重组缓冲区和收包超时定时器（如 `3s` 未收齐自动丢弃并返回 `ERR_FRAME_TIMEOUT`）。

**检查项**：在顶部计算器修改载荷长度，观察每包的 `seq / total` 与末尾校验字节如何随之变化。

### 第 8 课 `【核心必学】` 串行发送队列（绝不 `for` 循环连调 `writeBLECharacteristicValue`）

在 JavaScript 中写 `for (const pkt of packets) { wx.writeBLECharacteristicValue(...) }` 会瞬间把多包并发塞给系统蓝牙协议栈——底层队列溢出直接返回写入失败或导致硬件漏包。

```javascript
async function sendFramesSequentially(packets, writeOnce, gapMs = 25) {
  for (let i = 0; i < packets.length; i++) {
    await writeOnce(packets[i]); // 必须等待上一包回调成功
    if (i < packets.length - 1 && gapMs > 0) {
      await new Promise((r) => setTimeout(r, gapMs)); // 给低算力 MCU 留出收包缓冲时间
    }
  }
}

// 用法示例：将分包 ArrayBuffer 依次下发
// await sendFramesSequentially(frames, (buf) => wx.writeBLECharacteristicValue({
//   deviceId, serviceId, characteristicId: writeUuid, value: buf
// }), 30);
```

| 传输方式 | 吞吐效率 | 可靠性 | 适用场景 |
| :--- | :---: | :---: | :--- |
| `Write`（带响应 `Write With Response`） | 慢但稳 | **高**（协议栈有 ACK） | **Wi-Fi 配网指令、绑定令牌、重要配置** |
| `WriteWithoutResponse` + 应用层 ACK | 快 | 中高（靠上层窗口/CRC 兜底） | 固件 BLE OTA 或连续大日志导出 |

**典型误区 vs 正确做法**：
- 错误做法：用 `forEach` 并发调写入接口，或者盲目把 `gapMs` 设成 `0` 且不等待回调。
- 正确做法：配网分包优先使用串行 `await` 队列 + `20–50ms` 节流间隔（具体视硬件接收 FIFO 能力实测微调），并增加整组发送超时与单包重发上限。

**检查项**：画出 `queue.shift()` → `writeOnce` → `onSuccess` → 间隔延时 → `sendNext()` 的串行发送流程图。

### 第 9 课 `【核心必学】` 监听断线与超时重试（`onBLEConnectionStateChange`）

蓝牙连接随时会因为用户走远、手机来电、硬件复位重启而中断。页面必须全局监听连接状态并做幂等清理，防止内存泄漏与残留监听重复触发。

```javascript
function bindBleCleanup(ctx) {
  const onConnChange = (res) => {
    if (res.deviceId === ctx.deviceId && !res.connected) {
      ctx.clearTimers();
      ctx.setState('DISCONNECTED', '蓝牙连接已断开，请靠近设备点击重连');
    }
  };
  wx.onBLEConnectionStateChange(onConnChange);

  // 页面 onUnload 时必须调用
  return function cleanup() {
    ctx.clearTimers();
    wx.stopBluetoothDevicesDiscovery().catch(() => {});
    wx.offBLEConnectionStateChange(onConnChange);
    wx.offBLECharacteristicValueChange();
    if (ctx.deviceId) {
      wx.closeBLEConnection({ deviceId: ctx.deviceId }).catch(() => {});
    }
  };
}
```

**典型误区 vs 正确做法**：
- 错误做法：页面反复进入退出 `5` 次后未移除监听，导致收到 `1` 条硬件 Notify 却触发 `5` 次弹窗回调；退出页面也不主动断连，占满 ESP32 等硬件有限的蓝牙连接槽位。
- 正确做法：在 `onUnload` 与配网成功切换云控页前执行完整 `cleanup()`（停扫、关监听、断连接、清定时器）。

**检查项**：检查自己配网页面的 `onUnload` / `onHide` 生命周期，确认 4 项资源释放齐全。

### 第 10 课 `【核心必学】` `ArrayBuffer` 与 UTF-8 中文 Wi-Fi 名编码处理

微信小程序 BLE 写入接口只接受二进制 **`ArrayBuffer`**。常见 Bug 是新手手写循环 `str.charCodeAt(i)` 强制填入 `Uint8Array`——对于纯英文 ASCII 没问题，但遇到中文 Wi-Fi 名（如 `幸福一家人` 或带 Emoji 的名称），高位字节直接被截断成乱码。

```javascript
// 兼容所有微信基础库的纯 JS UTF-8 编码（不依赖可能缺失的 TextEncoder）
function utf8Encode(str) {
  const bytes = [];
  for (let i = 0; i < str.length; i++) {
    let c = str.charCodeAt(i);
    if (c >= 0xd800 && c <= 0xdbff && i + 1 < str.length) {
      const next = str.charCodeAt(i + 1);
      if (next >= 0xdc00 && next <= 0xdfff) {
        c = 0x10000 + ((c - 0xd800) << 10) + (next - 0xdc00);
        i++;
      }
    }
    if (c < 0x80) bytes.push(c);
    else if (c < 0x800) bytes.push(0xc0 | (c >> 6), 0x80 | (c & 0x3f));
    else if (c < 0x10000) bytes.push(0xe0 | (c >> 12), 0x80 | ((c >> 6) & 0x3f), 0x80 | (c & 0x3f));
    else bytes.push(0xf0 | (c >> 18), 0x80 | ((c >> 12) & 0x3f), 0x80 | ((c >> 6) & 0x3f), 0x80 | (c & 0x3f));
  }
  return new Uint8Array(bytes);
}
```

**字节数口径提醒**：`1` 个英文字符/数字在 UTF-8 中占 **`1` 字节**，常见 `1` 个汉字占 **`3` 字节**，Emoji 占 **`4` 字节**。计算分包数时必须按 **编码后的 `Uint8Array.byteLength`** 计算，而不是 `str.length`。

**典型误区 vs 正确做法**：
- 错误做法：用 `str.length` 切包且用 `charCodeAt` 写入 `Uint8Array`，导致中文 SSID 配网必失败。
- 正确做法：先 `utf8Encode` 得到完整字节流，再按有效载荷上限切片装帧。

**检查项**：测试 `"客厅WiFi_5"` 经 UTF-8 编码后的实际字节长度（`2×3 + 6 = 12` 字节，而非 `8` 字符）。

### 第 11 课 `【进阶精通】` 配网状态机与精确错误提示（别只弹“配网失败”！）

模糊的“配网失败，请重试”是客服电话爆仓的直接原因。固件在连接 Wi-Fi 过程中能明确知道失败发生在哪一阶段，只要把阶段码经 `BLE Notify` 推回小程序，就能给出可执行的修复建议。

| 硬件回传错误码 | 真实底层原因 | 小程序展示给用户的操作指引 |
| :--- | :--- | :--- |
| `0x01 / ERR_NO_AP` | 扫描不到目标 SSID | 请确认路由器名称未隐藏、距离设备 `<5` 米 |
| `0x02 / ERR_5G_ONLY` | 目标网络疑似 `5GHz` 频段 | 本设备仅支持 `2.4GHz` Wi-Fi，请切换至 `2.4G` 频段或关闭双频合一 |
| `0x03 / ERR_WRONG_PWD` | 四次握手/认证失败 | Wi-Fi 密码可能有误，请点击密码栏小眼睛核对后重试 |
| `0x04 / ERR_NO_DHCP` | 已连上 AP 但未拿到 IP | 路由器可能开启了黑白名单/MAC 过滤或地址池已满 |
| `0x05 / ERR_CLOUD_FAIL` | 已拿到 IP 但连不上云端 | 局域网正常但无法访问服务器，请检查路由器是否拦截外网 |
| `0x06 / ERR_BIND_TOKEN` | `bind_token` 过期或无效 | 配网页面停留过久，请重新进入配网获取绑定凭证 |

**典型误区 vs 正确做法**：
- 错误做法：固件连网失败直接返回布尔值 `0`，小程序统一弹框“失败”。
- 正确做法：把 `BLE 配网 -> 连 AP -> 拿 DHCP -> 连云校验 Token -> 绑定完成` 做成清晰 5 步进度条，哪一步失败就停在哪一步并展示对应人话提示与“一键重试”。

**检查项**：对照上表检查自己固件与小程序的错误码枚举是否一一对齐。

### 第 12 课 `【进阶精通】` 提醒用户避开 2.4GHz vs 5GHz “双频合一”问题

大量常见 Wi-Fi IoT 模组（如 ESP32 / ESP32-C3 / ESP32-S3）仅支持 **`2.4GHz`**。当用户家里路由器开启“双频合一”（2.4G 和 5G 共用同一个名字）时，手机连着 5GHz 导致配网界面误导用户以为设备坏了。

**提升一次配网成功率的 3 个标准交互细节**：
1. **自动回填当前 SSID**：经用户授权后调用 `wx.startWifi` + `wx.getConnectedWifi` 自动填入手机当前连接的 Wi-Fi 名，减少手打错别字（部分系统版本需引导手输兜底）。
2. **显式频段提示**：在输入框下方用小字标注 `仅支持 2.4GHz Wi-Fi（暂不支持企业级 802.1X 与公共网页认证 Wi-Fi）`。
3. **密码显隐切换 + 去首尾空格提醒**：输入框配小眼睛开关，并在提交前提示或修剪常见输入法误加的尾随空格（注意极少数合法密码含空格，应提醒确认而非静默强改）。

**典型误区 vs 正确做法**：
- 错误做法：密码输入框强制只允许填字母数字（导致含特殊符号的合法 Wi-Fi 密码无法输入）。
- 正确做法：兼容全部合法 UTF-8 字符，只在提交前提示校验 `2.4GHz` 与特殊符号。

**检查项**：核对自家配网页是否具备“自动回填 SSID / 2.4GHz 提醒 / 密码显隐开关”三项要素。

## 阶段三：安全配网、绑定鉴权与家庭分享（第 13–18 课）

### 第 13 课 `【核心必学】` 防邻居窃听劫持：BLE 配网加密与绑定挑战

**安全红线**：如果硬件长期开放无鉴权配网特征值且明文接收 Wi-Fi 密码，楼道里任何人都可用 `nRF Connect` 抓包窃取密码，或恶意将邻居设备重配到自己的路由器上。

**商用级三重防劫持设计**：
1. **物理动作触发配网窗口**：出厂未绑定或用户 **长按机身配网键 3–5 秒** 后，设备才进入快闪配网态并打开蓝牙配网广播；**超过 `5 分钟` 无绑定自动关闭配网服务**。
2. **应用层会话加密**：不依赖弱固定 PIN，采用 **`ECDH` 临时密钥协商 + `AES-128/256-GCM` 认证加密** 保护载荷（可参考 Espressif 官方 **Protocomm / BluFi 安全模式** 设计），防窃听与篡改。
3. **绑定后关闭配网入口**：设备连云确认绑定成功后，立即停止广播或移除无鉴权配网通道，禁止他人覆写。

**典型误区 vs 正确做法**：
- 错误做法：只用“简单 Base64 编码”或硬编码一个 `key = "1234567890123456"` 宣称加密。
- 正确做法：遵循成熟密码学协议（随机临时密钥交换 + 认证加密 AEAD + 一次性随机数防重放）。

**检查项**：列出你的配网广播“何时打开、维持多久、何时强制关闭”的完整状态切换条件。

### 第 14 课 `【核心必学】` 云端设备认领闭环（配网 Token 防抢绑）

若仅凭“扫码机身二维码里的 `SN`”就允许账号绑定设备，任何拍到外卖盒/包装条码的人都能抢绑他人设备。稳妥的商业认领链路必须证明 **“操作者此刻就在设备旁边且能通过 BLE 向设备发令”**：

```text
1. 已登录小程序 --(HTTPS POST /api/bind/token)--> 业务后端
   <-- 返回随机一次性 bind_token (有效期 5 分钟, 绑定当前 user_id)

2. 小程序 --(BLE 加密分包: SSID + PWD + bind_token)--> 硬件设备

3. 硬件连上 Wi-Fi --(TLS/MQTTS 携带 一机一密身份 + bind_token)--> 业务后端
   后端校验: ① 设备证书/签名合法 ② bind_token 未过期且未使用 ③ 立即核销 token
   -> 建立 (user_id <-> sn) Owner 归属关系 -> 返回 BIND_OK

4. 硬件收到 BIND_OK -> 持久化绑定态 + 关闭配网广播 -> 通知小程序进入控端页
```

**典型误区 vs 正确做法**：
- 错误做法：小程序把 `user_id` 明文通过 BLE 发给设备，后端不校验签名就直接相信“谁报来 `user_id` 设备就归谁”。
- 正确做法：必须由后端签发带短时效、一次性消费约束的随机 `bind_token`，并在设备通过 **一机一密 TLS 身份** 报到后完成原子绑定。

**检查项**：在时序图中标注 `bind_token` 被创建、传输、核销以及超期失效的 4 个节点。

### 第 15 课 `【核心必学】` 小程序远控通信：HTTPS + WSS MQTT（绝不用明文）

微信上线环境强制要求网络请求使用已备案的合法域名并启用加密传输（`https://` 与 `wss://`），普通 `http://192.168.1.5` 或未加密 `ws://` 在正式版小程序中被平台拦截。

| 微信后台配置栏 | 允许协议 | 典型用途 |
| :--- | :--- | :--- |
| `request 合法域名` | `https://` | 登录、申请 `bind_token`、设备列表、历史曲线 |
| `socket 合法域名` | `wss://` | MQTT over WebSocket 实时控制与状态订阅 |
| `uploadFile / downloadFile` | `https://` | 诊断日志上传、配置资源下载 |

**远程控制防“假开关”原则**：
- 指令 Topic 务必设 **`Retained = false`**，避免设备重启上线时突然重复执行昨天遗留的旧开关命令。
- 小程序点击开关后先进入 **`pending` 过渡态（转圈）**，直到收到设备真正执行后的 `state` 状态回执再翻转为最终开启/关闭态；超时未收到则提示“设备离线或响应超时”。

**典型误区 vs 正确做法**：
- 错误做法：用户点一下按钮前端立刻乐观显示“已开启”，即使设备根本没通电也没报错。
- 正确做法：区分 **`desired`（期望状态）** 与 **`reported`（设备实测回报状态）**，两者不一致时诚实呈现同步中或离线警示。

**检查项**：核对微信公众平台「开发管理 → 开发设置 → 服务器域名」中是否已登记全部正式 `https://` / `wss://` 域名。

### 第 16 课 `【核心必学】` 家庭成员共享与解绑重置权

商业设备必须建立明确的 **角色权限边界**，防止“家人误删主控”或“二手转卖后原主人仍可偷控设备”。

| 操作权限 | `Owner`（设备主人） | `Member`（被分享家人） |
| :--- | :---: | :---: |
| 基础开关/档位控制、查看实时状态 | 允许 | 允许 |
| 邀请/移除其他家庭成员 | 允许 | 禁止 |
| 解绑设备、恢复出厂设置、固件安全设置 | 允许 | 禁止 |
| 修改安全联锁/高危设备定时策略 | 允许 | 按产品风险分级限制 |

**解绑与二手转卖安全闭环**：
- 当主人执行“解绑”或设备长按硬件物理复位键恢复出厂时，必须同步：**清空云端归属与旧成员分享关系 → 吊销相关设备控制 Token → 清空硬件本地 Wi-Fi 与绑定标志 → 发送提醒通知原主人**。

**典型误区 vs 正确做法**：
- 错误做法：设备转手给新买家后，只改了新账号的显示列表，旧主人手里保存的 MQTT 控制权限仍可继续开关新主人的灯。
- 正确做法：后端权限校验绑定 `epoch / bind_version` 版本号，每次解绑重绑立即递增版本号并断开旧订阅会话。

**检查项**：为你的智能硬件列出 2 项家人成员“可操作”与 2 项“禁止操作”的权限条目。

### 第 17 课 `【进阶精通】` 纯蓝牙离线设备控制（无 Wi-Fi 也能卖货）

并非所有智能硬件都需要联网上云。对于电动牙刷、体脂秤、随身补光灯、便携加热杯、手持测量仪等“人走到设备旁边才使用”的产品，纯 `BLE GATT` 直控省去了 Wi-Fi 模组差价、配网步骤、云服务器费和公网攻击面。

| 评估维度 | 纯 BLE 直控方案 | BLE 配网 + Wi-Fi 云控方案 |
| :--- | :--- | :--- |
| 模组/BOM 成本 | 极低（蓝牙芯片低功耗小体积） | 中等（须含 Wi-Fi 射频与较大电源余量） |
| 电池续航 | 数周至数月/年 | 通常需常插电或大电池 |
| 远程控制与告警 | 仅限手机近距（约 10m 内） | 支持异地远程查看、告警推送与联动 |
| 云服务器持续成本 | **零 / 仅极轻账号备份** | 需长期承担 MQTT/DB/流量运维 |

**离线历史同步模式**：无网设备可在片内 Flash 记录最近 `N` 条带时间戳的测量记录，用户打开小程序连上蓝牙后按游标增量拉取，同步成功后发送确认帧再清理已读槽位。

**典型误区 vs 正确做法**：
- 错误做法：做一把便携理发器或随身暖手宝却强行塞进 Wi-Fi 模块，既费电又逼用户在户外配网失败。
- 正确做法：先问“离开手机蓝牙范围后，这个产品真的需要远程控制吗？”——不需要就果断用纯 BLE。

**检查项**：用一句话论证你的硬件项目应该选“纯 BLE”还是“BLE 配网 + Wi-Fi 云控”。

### 第 18 课 `【进阶精通】` 小程序扫一扫直达与多机型 PID 配置化

多款硬件产品共用一个品牌小程序时，不应每出一款新机器就重新复制工程、重新审核发布。

**“扫普通链接二维码打开小程序”配置链路**：
```text
机身防水二维码内容:  https://iot.example.com/q?pid=uv01&sn=DEV26120001
(注意：只放公开型号标识 pid 与序列号 sn，绝不放静态密码或私有密钥)
        |
        v
微信公众平台规则匹配前缀 https://iot.example.com/q -> 自动唤起小程序对应落地页
        |
        v
小程序解析 pid -> 向后端拉取 JSON 配置 (按钮列表/量程/图标/UUID/配网文案) -> 动态渲染面板
```

**典型误区 vs 正确做法**：
- 错误做法：在二维码参数里明文带上设备永久密码或管理令牌，导致任何拍到外包装的人都能直接操控设备。
- 正确做法：机身二维码仅充当 **安全路由与产品识别入口**，所有绑定/控制权仍须走登录 + 物理触发配网 + `bind_token` 鉴权。

**检查项**：设计一份包含 `pid`、`name`、`ble_service_uuid`、`wifi_24g_only`、`features` 5 个字段的产品配置 JSON。

## 阶段四：兼容性、排障与商业交付（第 19–24 课）

### 第 19 课 `【核心必学】` 真机联调工具：`nRF Connect` 先验证硬件

前后端联调最耗时的内耗是互相甩锅：“是不是你小程序写错了？” vs “是不是你固件广播没发？” **标准定界法** 是引入第三方中性工具 **`nRF Connect for Mobile`**（Android/iOS 免费）：

```text
联调故障定界顺序:
1. 打开手机 nRF Connect -> 扫描目标广播 -> 核对 Service UUID / 厂商字段 / 信号 RSSI
   |-- 扫不到或连上秒断 -> 固件/天线/供电问题（立即转交硬件/固件排查）
2. 手动连接 -> 展开 Service -> 点 Notify 订阅按钮 (三向下箭头) -> 手动写入合法 HEX 测试帧
   |-- 硬件无回执或异常重启 -> 固件 GATT 解析问题
   +-- 硬件正常回传预期 HEX -> 100% 是小程序端逻辑/编码/时序问题。
```

**典型误区 vs 正确做法**：
- 错误做法：硬件刚焊好第一版连 `nRF Connect` 都没测过，就直接用小程序联调 2 天找 JS Bug。
- 正确做法：硬件提测准入条件写明——**固件交付时须附带在 `nRF Connect` 中通过一次 `Write -> Notify` 闭环的截图/抓包记录**。

**检查项**：把“先 `nRF Connect` 验通底层，再调小程序代码”写入团队硬件联调检查表。

### 第 20 课 `【核心必学】` 微信审核常见驳回点清单

小程序代码写完后，上线前的审核驳回多半集中在权限、登录门槛与隐私页面三类问题（具体条款以微信官方最新审核规范为准）：

| 常见驳回原因 | 规范改进方案 |
| :--- | :--- |
| 刚进小程序就强制授权手机号/登录 | 首屏先允许用户浏览产品说明或体验 **“演示虚拟设备”**，仅在真正扫码绑定实体硬件时引导登录 |
| 蓝牙/定位授权前无清晰用途说明 | 在调用系统弹窗前用简洁引导卡片说明原因（“用于搜索并配置附近设备”） |
| 缺失隐私保护指引或未关联接口 | 登录公众平台后台补全蓝牙、Wi-Fi、用户信息等实际使用接口的隐私声明并接入弹窗回调 |
| 审核员手里没有实体硬件无法验流程 | 保留无害的 **虚拟体验模式** 入口，并在提审备注中附上配网演示录屏/说明 |

**典型误区 vs 正确做法**：
- 错误做法：首屏一片空白只挂一个巨大的“微信一键登录”按钮，审核员点不了任何功能直接打回。
- 正确做法：做好 **零硬件体验态** 与清晰的客服/故障指引入口，既利好审核也方便未购买用户提前了解产品。

**检查项**：自查小程序在“未登录 + 身边无硬件”状态下能否正常浏览主要页面并看到体验入口。

### 第 21 课 `【进阶精通】` BLE + 微信订阅消息告警协同

用户把小程序关掉或切回微信聊天后，前端 JS 的 `WSS MQTT` 长连接会被系统挂起断开。涉及漏水、门磁开启、设备离线、烘干完成等事件通知，必须由 **云端后端协同微信订阅消息/服务号模板消息** 推送。

| 通知场景 | 推荐通道 | 工程注意 |
| :--- | :--- | :--- |
| 小程序正处于前台打开状态 | `WSS MQTT` 实时消息 | 毫秒至秒级刷新页面状态 |
| 小程序已关闭，需异步提醒 | 微信订阅消息 / 服务号消息（依类目资格） | 遵守用户订阅授权次数限制，严禁滥发营销 |
| 高危紧急告警（如燃气/漏水） | 多通道冗余（服务通知 + 短信/语音外呼，视产品级） | 设冷却窗口（如同一事件 5 分钟最多推 1 次）防轰炸 |

**典型误区 vs 正确做法**：
- 错误做法：指望小程序前端一直留在后台跑 `setInterval` 监听报警。
- 正确做法：前端只负责展示与订阅授权收集，**所有告警判定、冷却去重与消息投递统一在云端后端完成**。

**检查项**：区分产品中哪些提示属于“实时页内状态”，哪些属于“离线必须推送的订阅告警”。

### 第 22 课 `【进阶精通】` BLE 辅助诊断：把硬件日志导到小程序上报售后。

用户家里设备始终连不上 Wi-Fi 时，设备没有外网无法把报错日志传到服务器，售后往往只能盲猜或让用户整机寄回工厂。预留一个轻量的 **`DIAG` 诊断特征值**（仅在认证配网/售后模式下开放）可大幅降低返修成本：

- **可导出的脱敏诊断信息**：最近 `10` 次连网失败原因码、芯片复位原因、当前周边扫描到的 `2.4GHz` Wi-Fi 列表（仅含加密方式与 `RSSI`，脱敏邻居名称或按授权采集）、固件版本号、供电电压 `bat_mv`。
- **上报路径**：小程序蓝牙直连读取该日志包 → 用户确认同意上传 → 通过手机自身 `4G/5G` `HTTPS` POST 给技术支持后台生成诊断工单号。

**典型误区 vs 正确做法**：
- 错误做法：为了调试方便，在 `DIAG` 日志里直接明文吐出用户 Wi-Fi 密码与设备私钥。
- 正确做法：导出前在 **固件端源头脱敏**（绝不包含密码/Token/私钥字段），并需用户点击确认后才上传。

**检查项**：列出自家设备离线时售后最迫切想看到的 4 项 `DIAG` 诊断字段。

### 第 23 课 `【进阶精通】` 商业设备隐私合规与日志脱敏

物联网配网直接接触用户最敏感的家庭信息（Wi-Fi 密码、位置、登录凭证）。前端、后端与第三方监控 SDK 必须遵守 **最小采集与零明文落盘/打印** 纪律。

```javascript
// 错误示范：明文把密码和令牌打进控制台或上报 Sentry/后端日志
// console.log('send wifi:', { ssid, password: wifiPassword, token: bindToken });

// 正确示范：日志输出前强制脱敏
function maskSecret(str) {
  if (!str) return '';
  return `***(len=${str.length})`;
}
console.log('ble_provision_start', {
  pid,
  ssidLen: utf8Encode(ssid).byteLength,
  pwd: maskSecret(wifiPassword),
  token: maskSecret(bindToken),
});
```

- **本地缓存纪律**：`wx.setStorageSync` 仅存非高敏界面偏好或短期可吊销会话令牌，**严禁长期缓存用户的明文 Wi-Fi 密码**。
- **生产构建检查**：CI 或发版前全局搜索 `console.log` / `password` / `secret` / `token`，拦截敏感打印语句。

**典型误区 vs 正确做法**：
- 错误做法：开发联调时图省事把明文密码打印进控制台，上线忘记删除，开启真机调试或错误上报工具时全部泄露。
- 正确做法：封装统一的 `safeLog()` 日志函数，自动按字段名屏蔽敏感键值，并在正式版关闭冗余调试输出。

**检查项**：全局检索当前小程序工程中的 `console.log` 与 `setStorage`，确认零明文密码与私钥残留。

### 第 24 课 `【精通实战】` 毕业实战：一套完整 BLE 配网 + 云控小程序交付包

完成一个可商用的小程序配网与控端项目，交付物应同时覆盖 **协议文档、前端工程、安全合规与双端测试矩阵**：

```markdown
# BLE 配网 + 云控小程序交付清单

1. 协议与契约文档（前后端与固件共签）：
   - GATT UUID 表（Service / Write / Notify / DIAG 各自属性与大小写规范）
   - 广播包 31 字节分布图（含 PID 与绑定态位）
   - 分包帧结构（SOF / cmd / seq / total / len / payload / xor 或 crc8）
   - 精确错误码对照表（0x01 ~ 0x06 人话文案）

2. 核心前端工具库（可跨多机型复用）：
   - 纯 JS utf8Encode / utf8Decode（兼容中文 SSID 与 Emoji）
   - Promise 串行发送队列（含超时、重发与间隔控制）
   - 连接生命周期与资源释放封装（停扫 -> 连接 -> Notify -> 断连清理）
   - safeLog 脱敏日志工具

3. 微信后台与安全合规包：
   - 合法 HTTPS / WSS 域名列表与《用户隐私保护指引》
   - 一次性 bind_token 申请/核销时序与配网超时自动关广播说明
   - 虚拟设备演示模式入口（保障无硬件场景审核通过）

4. 双端真机兼容验收矩阵（Android >= 2 品牌 + iOS）：
   - [ ] 中文/特殊字符 Wi-Fi 名配网成功
   - [ ] 5GHz / 错密码返回精确提示而非通用失败
   - [ ] 拒开蓝牙/定位权限时可引导至系统设置恢复
   - [ ] 断开重连与中途退出页面无残留监听与连接泄漏
   - [ ] 二人不同手机（Android + iOS）扫码同一台机器主键完全一致
```

**典型误区 vs 正确做法**：
- 错误做法：只在开发组自己的一台 iPhone 上连过一次成功，就打包直接发布上线。
- 正确做法：至少覆盖 **2 台不同品牌 Android + 1 台 iOS**，按上表完整走通正常与异常分支后再提交正式版审核。

**检查项**：对照附录 C 的 5 条核心红线完成发版前最后一轮逐项核对。

#### Lv1｜零基础最小版（10 分钟跑通）

做什么：先用 Node.js 18+ 跑通 BLE 配网分片帧的编码、CRC8 校验和解码，确保中文 SSID 与特殊字符在进入小程序 GATT 前不会被截断或错位。

1. 建文件并确认 Node 版本：
```powershell
mkdir ble-provision-lab
cd ble-provision-lab
node --version
```

2. 保存 `ble_frame.mjs`：
```javascript
const SOF = 0xa5;

function crc8(bytes) {
  let crc = 0;
  for (const value of bytes) {
    crc ^= value;
    for (let bit = 0; bit < 8; bit += 1) {
      crc = crc & 0x80 ? ((crc << 1) ^ 0x07) & 0xff : (crc << 1) & 0xff;
    }
  }
  return crc;
}

function encodeFrame(cmd, seq, total, payload) {
  const body = new Uint8Array(4 + payload.length);
  body.set([cmd, seq, total, payload.length], 0);
  body.set(payload, 4);
  // 帧头 + 正文 + CRC8，CRC 只覆盖正文便于固件逐片验算
  const frame = new Uint8Array(1 + body.length + 1);
  frame[0] = SOF;
  frame.set(body, 1);
  frame[frame.length - 1] = crc8(body);
  return frame;
}

function decodeFrame(frame) {
  if (frame[0] !== SOF) throw new Error("bad sof");
  const body = frame.subarray(1, frame.length - 1);
  if (crc8(body) !== frame[frame.length - 1]) throw new Error("bad crc8");
  const [cmd, seq, total, len] = body;
  // 校验长度字段与实际负载一致，拒绝越界或截断帧
  if (len !== body.length - 4 || len > 16) throw new Error("bad len");
  return { cmd, seq, total, payload: Array.from(body.subarray(4)) };
}

const payload = new TextEncoder().encode("书房WiFi");
const frame = encodeFrame(0x01, 7, 1, payload);
console.log(Buffer.from(frame).toString("hex"));
console.log(decodeFrame(frame));
```

3. 运行：
```powershell
node ble_frame.mjs
```

预期输出：第一行是一串以 `a5` 开头的十六进制帧；第二行包含 `{ cmd: 1, seq: 7, total: 1, payload: [ ... ] }`，负载字节与 `TextEncoder` 编码结果一致。

故意改错：把 `frame[frame.length - 1]` 手动加 1 后再解码，运行抛出 `Error: bad crc8`。原因是正文与校验字节不匹配；修法是在发送端重新计算 CRC8，并在小程序侧捕获错误后重发当前分片，禁止把坏帧继续交给固件写入。

#### Lv2｜进阶升级（正规大厂分层结构）

```text
ble-provision-miniapp/
├── pages/
│   ├── scan/       # 扫描、设备过滤与 RSSI 提示
│   ├── connect/    # 连接、Notify 与超时释放
│   └── provision/  # SSID 表单、分片发送与进度
├── services/
│   ├── ble/        # GATT 适配、串行队列与错误映射
│   └── cloud/      # bind_token、HTTPS/WSS 与幂等
├── utils/          # UTF-8、CRC、safeLog 与重试
├── types/          # 协议帧、错误码与设备模型
└── docs/           # 隐私指引、UUID 表与测试矩阵
```

职责边界：页面不直接操作 `wx` BLE API，统一经 `services/ble` 排队；云控只通过 `services/cloud` 拿一次性 `bind_token`，固件和前端都不得保存长期云端密钥。

关键增量：给分片写入加 Promise 串行队列、单次超时与有限重试，避免并发写导致 GATT 回调乱序和页面退出后残留定时器。

```javascript
export class BleQueue {
  constructor(writeChunk, timeoutMs = 1800, retries = 1, gapMs = 40) {
    this.writeChunk = writeChunk;
    this.timeoutMs = timeoutMs;
    this.retries = retries;
    this.gapMs = gapMs;
    this.chain = Promise.resolve();
  }

  send(frame) {
    // 串行链保证上一片写完再发下一片，避免 GATT 回调错序
    const task = this.chain.then(() => this._sendWithRetry(frame));
    this.chain = task.catch(() => undefined);
    return task;
  }

  async _sendWithRetry(frame) {
    for (let attempt = 0; attempt <= this.retries; attempt += 1) {
      try {
        await this._withTimeout(this.writeChunk(frame));
        await new Promise((resolve) => setTimeout(resolve, this.gapMs));
        return;
      } catch (error) {
        // 最后一次仍失败就向上抛出精确错误码，避免静默卡住进度
        if (attempt === this.retries) throw error;
      }
    }
  }

  _withTimeout(promise) {
    let timer;
    const timeout = new Promise((_, reject) => {
      timer = setTimeout(() => reject(new Error("ble-timeout")), this.timeoutMs);
    });
    return Promise.race([promise, timeout]).finally(() => clearTimeout(timer));
  }
}

const queue = new BleQueue(async (frame) => console.log("write", frame[0]));
Promise.all([1, 2, 3].map((n) => queue.send(new Uint8Array([n]))));
```

预期输出：按顺序打印 `write 1`、`write 2`、`write 3`；模拟某帧超时会自动重试 1 次，仍失败才抛出 `ble-timeout`。把 `this.chain = task.catch(...)` 删掉，一次失败会让后续帧全部被拒绝，修法是保留错误隔离链并在页面卸载时清理队列。

#### Lv3｜准上线加固（Production Readiness Gate）

- 权限与隐私：只声明 BLE 配网所需最小权限，首次使用前展示用途并引导用户开启系统蓝牙；用户拒绝定位/蓝牙时给出可执行说明，日志不记录 SSID 密码和原始广播数据。
- 身份与绑定：使用 `wx.login()` 获取登录态，禁止把 `wx.pluginLogin` 当普通登录；`bind_token` 必须一次性、短有效期、服务端核销，配网成功或超时后固件立即关闭广播。
- 云端边界：小程序请求域名使用合法 HTTPS/WSS 白名单，云端校验设备身份和绑定关系；MQTT 只通过受控后端代理，禁止把 Broker 账密或长期 Token 写进小程序包。
- 连接生命周期：停扫→连接→订阅 Notify→写入→释放严格有序，页面 `onUnload` 关闭连接、清理定时器和监听；Android 133/10003 等错误按退避重试并提示用户拉近距离。
- 兼容与测试：至少覆盖 2 台不同品牌 Android + 1 台 iOS，验证中文 SSID、5GHz 拒绝、错密码、断连重连、权限拒绝和双手机绑定一致性；保留无硬件虚拟演示入口用于审核。
- 发布与回滚：协议 UUID、错误码和分包格式前后端共签版本化；固件 OTA 签名校验且可回滚，云端绑定接口做幂等和限流，发版前完成隐私指引与域名备案核对。

可测验收：① 中文与特殊字符 SSID 在 3 台真机配网成功，错密码返回明确错误码而不是通用失败；② 配网中途退出页面后 5 秒内连接与定时器全部释放，无一残留监听。
简历写法：交付 BLE 配网与云控小程序，覆盖 Android/iOS 3 台真机验收，中文 SSID 配网成功率 100%，中途退出后连接与定时器残留为 0。

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：微信小程序 BLE 高频错误码速查

| 错误码 | 含义 | 推荐处理动作 |
| :---: | :--- | :--- |
| `10001` | 当前蓝牙适配器不可用 | 提示打开手机系统蓝牙开关 |
| `10003` | 连接失败（含 Android 常见 `133`） | 确认已先停扫、硬件未满连接数、拉近距离并延迟重试 |
| `10004` | 没有找到指定服务 | 核对 UUID 大小写及硬件广播/GATT 服务定义 |
| `10006` | 当前连接已断开 | 清理定时器、重置状态机并引导重新扫描连接 |
| `10007` | 当前特征值不支持此操作 | 核对 `Write`/`Notify` 属性位与对应特征值 UUID |
| `10008` | 系统上报异常 | 退避重试，记录机型与系统版本便于排查 |

#### 附录 B：配网交互体验 5 条金律
1. 找到目标即停扫，连接后开 `Notify` 留短暂缓冲再发首包。
2. 自动回填当前 `SSID`，并显式提醒仅支持 `2.4GHz`。
3. 密码框提供显隐切换，兼容全部合法 UTF-8 字符。
4. 失败时回传精确错误码并翻译为可执行操作建议。
5. 绑定完成后硬件立即关闭无鉴权配网广播。

#### 附录 C：上线前 5 项安全红线
- [ ] 已配置微信隐私指引并在征得用户同意后调用蓝牙/定位接口
- [ ] 绑定使用一次性短时效 `bind_token`，防范拍码抢绑
- [ ] 远程通信全部走 `HTTPS / WSS`，控制指令 `Retained=false` 且零明文密码日志
- [ ] 后端主键不依赖 iOS 随机 `deviceId`
- [ ] 保留虚拟演示模式辅助审核与未购设备用户预览

#### R3 定向补强 · iot-wechat-miniprogram-ble-provisioning-course

##### 反适用边界：什么时候不要用
BLE 只适合近场配置，不适合传大文件或高频遥测；Wi-Fi SSID/密码是敏感凭据，不能明文写日志或广播。小程序蓝牙还要 Android 定位/附近设备与 iOS 授权的差异，需按微信官方最新文档与系统版本核对，不能假定扫码一定自动连接。配网通道要验证设备身份和会话，不信任广播名称；蓝牙未加密时应改用带认证的设备通道，不能把家庭 Wi-Fi 密码通过明文特征直接发送。用户拒绝权限、设备离家、路由器 5GHz、弱网和重复配网都要有退出路径；不能偷偷保留邻居设备地址。

##### 最小实践闭环：一设备一家庭的配网
用官方开发工具或自有 BLE 开发板，创建广播过滤、连接、会话挑战、设备确认和 Wi-Fi 下发；凭证只进设备内存/受保护存储，日志只见脱敏网络名。故意让设备假身份、错误挑战、断连、重复写、路由拒绝与用户取消，确认不会保存或误连。完成证据包括权限文案与拒绝、设备 UUID/版本、广播与 MTU、加密/认证过程、写入确认、配网成功前后设备状态、失败原因、解绑清凭据和微信隐私审核材料；没有真实设备时用官方模拟器/本地桩标未测 RF，不提交虚假蓝牙截图“已上线”。

## 工程要点与常用工具

### 一、3 条核心工程要点
1. **联调前先用 `nRF Connect` 验通硬件底层 GATT**，明确界定是固件问题还是小程序问题。
2. **UTF-8 中文 `SSID` 编码 + Promise 串行发送队列 + 找到即停扫**，消除绝大多数配网偶发失败。
3. **禁止将微信 `deviceId` 当作数据库硬件唯一主键**，统一读取硬件固化的 `SN` 或真实标识。

### 二、常见故障复盘与排查顺序
> ⚠️ 常见故障：`for` 循环并发猛发分包丢数据；中文 Wi-Fi 名按单字节截断变乱码；边扫描边连接导致 Android 频繁报 `10003`；退出页面未销毁监听触发重复回调。排查顺序：① `nRF Connect` 交叉验证 GATT 读写与 Notify；② 打开真机调试查看精确 `errCode`；③ 检查 `MTU`、UTF-8 编码与串行队列间隔；④ 核验隐私权限与 HTTPS/WSS 合法域名。

### 三、常用工具与排查顺序
- **nRF Connect for Mobile**：BLE 广播与 GATT 底层验证工具
- **微信开发者工具 + 真机调试**：BLE 业务仅以真机测试为准
- **ESP-IDF BluFi / Protocomm**：成熟加密配网协议参考实现
- **USB 转 TTL 串口助手**：同步观察硬件侧收包校验与 Wi-Fi 状态机日志

> **执行流程**：`nRF` 先验通 → 停扫再连接 → 串行切 UTF-8 → 令牌防抢绑 → 绑完关广播。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`BLE`** | Bluetooth Low Energy | 低功耗蓝牙：手环、门锁、小程序配网常用 |
| **`UUID`** | Universally Unique Identifier | 随机生成的全局唯一编号，多机生成也不易撞车 |
| **`UTF-8`** | Unicode Transformation Format 8-bit | 全球通用文字编码，保存文本和代码默认选它防中文乱码 |
| **`MTU`** | Maximum Transmission Unit | 单个网络包最大字节数，设错会导致打不开网页或断流 |
| **`MQTT`** | Message Queuing Telemetry Transport | 物联网最常用的超轻量发布/订阅协议，省电省流量 |
| **`HTTPS`** | HTTP Secure | 加了 TLS 锁的加密网页协议，防窃听防篡改 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`PID`** | Proportional-Integral-Derivative | 自动控制经典算法（仅控制课；OS 课指进程号） |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`WebSocket`** | WebSocket | 一次握手后双方随时互相发消息的双向长连接 |
| **`TTL`** | Time To Live | 生存时间：网络包最多跳多少次，或缓存多久自动过期 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`S3`** | Simple Storage Service | 对象存储协议标准，用来存图片、视频和备份 |


### 精通级毕业验收项目与交付标准（微信小程序控制智能硬件实战：BLE 配网、GATT 协议、分包传输与商业绑定交付（24 课 + 3 附录））

- **综合实战任务**：交付一份面向真实场景的配网、自动化联动、告警与维护交付清单（含故障应急退回）。核心检验术语：`BLE`、`UUID`、`UTF-8`、`MTU`。
- **安全与边界红线**：涉及摄像头/门锁严格保护家庭隐私与局域网隔离。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 非技术人员按图册可独立完成重启恢复与常见故障初步排查 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只依赖单一公网云端，断外网家里灯/门禁/监控全瘫痪 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
