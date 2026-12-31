# MQTT 协议与 IoT 云平台 / EMQX / 安全 OTA 全链路（26 课 + 附录）


> **课程衔接**：物联网端到端实战见 [物联网 IoT 全链路](../iot-internet-of-things-course/物联网IoT_全链路零基础到工程教程.html) 与 [智能硬件·UV·开关·Android 控制](../iot-smart-control-camera-uv-android-course/物联网智能硬件与Android手机控制实战_摄像头_紫外线_安全联锁与开关教程.html)；百万连接集群与差分 OTA 见 [IoT 云平台·EMQX·安全 OTA](../mqtt-protocol-zero-to-master-course/MQTT协议零基础到精通_QoS_MQTT5_TLS与四端实战教程.html)。
> **安全与版本说明**：实验阶段仅绑定本机回环 `127.0.0.1` 或隔离局域网，禁止将匿名 `1883` 端口直接暴露公网；生产环境一律启用 TLS/WSS、独立账号与最小权限 ACL。Mosquitto、EMQX、`paho-mqtt`、`MQTT.js` 的配置项与 API 随版本演进，以官方最新文档为准。
> **主流开发工具 / IDE**：VS Code（Python / Node.js / PlatformIO 扩展）+ MQTTX 桌面客户端 + Wireshark 抓包器（勿用系统记事本编写代码或配置）。

## 零基础总览：核心术语、工具选型与端到端架构

| 术语 | 大白话含义 | 生活类比 |
| --- | --- | --- |
| **Broker（代理）** | 集中接收并按订阅关系转发消息的服务端（如 Mosquitto、EMQX） | 报社总编辑部 / 邮局分拣中心 |
| **Publisher（发布者）** | 向指定 Topic 发送数据的客户端（如 ESP32 传感器） | 只管向栏目投稿的记者 |
| **Subscriber（订阅者）** | 声明关注某些 Topic 并被动收消息的客户端（如手机、后端） | 订阅固定栏目的读者 |
| **Topic（主题）** | 用 `/` 分层的路由地址字符串，区分大小写 | 报刊栏目名（如 `tech/iot/sensor`） |
| **QoS（服务质量）** | 消息投递可靠性等级（0 最多一次 / 1 至少一次 / 2 恰好一次） | 平邮 / 挂号信（可能补寄） / 签收专递 |
| **Retained（保留消息）** | Broker 为每个 Topic 保留的最后一条消息，供新订阅者立即读取 | 钉在公告栏上的最新值班表 |
| **LWT（遗嘱消息）** | 客户端建连时预先寄存、仅在异常掉线时由 Broker 代发的通知 | 失联前留在邮局的紧急通知信 |
| **Keep Alive（保活）** | 客户端与 Broker 约定无业务报文时的心跳间隔秒数 | 定时报平安暗号 |
| **ACL（访问控制表）** | 规定哪个账号可以 `read`/`write` 哪些 Topic 的白名单 | 仅允许本楼层刷卡的门禁规则 |

```text
[ESP32 传感器] --- TLS 8883 / mTLS ---> +-----------------------+
[PLC / 网关] --- TLS 8883 ----------> | Broker (EMQX/Mosq.) | ---> [
  Wireshark 排障 / $SYS 监控]
[Android App]  --- TLS 8883 ----------> |  认证 + ACL + 会话存储 |
[Web 看板]     --- WSS 8084 ----------> +-----------+-----------+
                                                    |
                                  $share/writers/iot/+/telemetry
                                                    v
+-----------------+-----------------+
| Python Worker 1 | Worker 2 | ... | ---> [时序库 / Kafka / 告警]
+-----------------------------------+
```

| 工具 / 组件 | 定位 | 典型用途 |
| --- | --- | --- |
| **Eclipse Mosquitto** | 轻量开源 Broker | 本机调试、树莓派与边缘网关 |
| **EMQX / HiveMQ** | 分布式高并发 Broker | 万级至百万级设备接入、规则引擎 |
| **MQTTX** | 跨平台桌面调试客户端 | 模拟多设备发布/订阅、查看 Retained 与 MQTT 5.0 属性 |
| **Wireshark** | 网络抓包分析器 | 明文调试阶段过滤 `mqtt` 检查握手与 Reason Code |
| **paho-mqtt / MQTT.js / PubSubClient** | 多语言客户端 SDK | Python 后端、浏览器/Node.js、ESP32 固件 |

---

## 第一篇：MQTT 协议核心（QoS/5.0/TLS）（第 1–26 课）

### 第 1 课 MQTT 是什么？用「报社邮局」听懂发布/订阅等 2 个连续主题

#### 1. MQTT 是什么？用「报社邮局」听懂发布/订阅

HTTP 采用“客户端主动问、服务端被动答”的拉取模型，传感器与控制端直接耦合；**MQTT（Message Queuing Telemetry Transport）** 采用基于代理服务器的**发布/订阅（Pub/Sub）**解耦模型：
- **空间解耦**：ESP32 发布到 `lab/01/telemetry` 时，无需知道订阅者 IP，甚至此时可以没有订阅者。
- **时间解耦**：配合持久会话或保留消息，订阅者稍后上线仍能获得关键状态。
- **同步解耦**：发布与消费异步进行，传感器不会因后端短时抖动而阻塞采集循环。

以下离线交互实验台支持测试通配符匹配、QoS 握手过程与固定报头字节计算：

<!-- WIDGET:mqtt_protocol_lab -->

**实操验证**：在实验台第 1 个 Tab 选中「`$SYS 系统主题坑`」，对照观察为什么订阅 `#` 不会匹配 `$SYS/broker/clients/connected`。

#### 2. MQTT vs HTTP vs WebSocket：各干什么活？

| 维度 | HTTP/1.1 | WebSocket | MQTT 3.1.1 / 5.0 |
| --- | :---: | :---: | :---: |
| **最小帧/报头** | 数百字节文本头 | 2–14 字节 | **2 字节（固定报头）** |
| **传输方向** | 请求-响应为主 | 全双工长连接 | 全双工长连接 + 代理路由 |
| **原生一对多广播** | 否 | 否（需自建房间表） | **原生 Topic 树 + 通配符** |
| **离线检测与遗嘱** | 否 | 否（需自写心跳） | **原生 Keep Alive + LWT** |
| **可靠性分级** | 依赖重传/幂等 | 依赖业务 ACK | **原生 QoS 0 / 1 / 2** |
| **浏览器直连** | 原生支持 | 原生支持 | 须封装在 WebSocket（`ws/wss`）内 |
| **典型场景** | REST（按资源路径操作的常见接口风格） 接口、固件下载、图片上传 | 网页聊天、实时协作看板 | 传感器上报、远程开关、弱网长连接 |

- **流量粗算对比**（每分钟上报 1 次 `{"t":25.1}`，共 10 字节 JSON）：HTTP/1.1 文本请求头通常 150–400 字节，单次上行占 160–410 字节；MQTT 长连接复用同一 TCP 会话，一次 QoS 0 `PUBLISH`（Topic 14 字节 + Payload 10 字节 + 报头 4 字节）仅约 **28 字节**，在 4G/NB-IoT 计费与电池功耗上优势明显。

### 第 2 课 `【零基础必修】` Topic 主题命名规范与 `+` / `#` 通配符铁律

Topic 以 `/` 分隔层级，**严格区分大小写**（`home/temp` ≠ `home/Temp`），UTF-8 编码，不含空字符 `\0`。通配符规则如下：
1. **`+`（单层通配符）**：精确匹配**一个层级**，可出现在任意位置（如 `factory/+/meter/+/voltage`）。
2. **`#`（多层通配符）**：匹配**零个或多个连续层级**，必须作为最后一个层级单独出现（`home/living/#` 合法；`home/#/temp`、`home/living#` 非法）。
3. **发布端禁止使用 `+` 或 `#`**：通配符仅限 `SUBSCRIBE` / `UNSUBSCRIBE`。
4. **避免前导斜杠 `/home/temp`**：前导 `/` 会在最前面生成隐式空层级 `""`，导致 `home/+/temp` 无法匹配。
5. **以 `$` 开头的主题（如 `$SYS/...`）**：不会被顶层 `+` 或 `#` 匹配，需显式订阅 `$SYS/#`。

| 订阅过滤器 | 目标 Topic | 是否匹配 | 原因 |
| --- | --- | :---: | --- |
| `factory/+/meter/voltage` | `factory/line1/meter/voltage` | 是 | `+` 匹配 `line1` |
| `factory/+/meter/voltage` | `factory/a/b/meter/voltage` | 否 | `+` 不能跨两层 |
| `factory/line1/#` | `factory/line1` | 是 | `#` 包含父层本身（0 层子级） |
| `factory/line1/#` | `factory/line1/m1/v` | 是 | `#` 匹配多层 |
| `factory/#/voltage` | `factory/line1/voltage` | 否 | `#` 不在末尾，Broker 直接拒绝 |
| `+/temp` | `/home/temp` | 否 | 前导 `/` 构成 3 层（`""`/`home`/`temp`） |
| `#` | `$SYS/broker/uptime` | 否 | 规范豁免 `$` 开头系统主题 |

- 推荐命名模板：`{tenant}/{site}/{device_type}/{device_id}/{direction}`，例如 `acme/sh01/uvbox/uv-001/telemetry`（设备上报）、`acme/sh01/uvbox/uv-001/state`（设备状态）、`acme/sh01/uvbox/uv-001/cmd/lamp`（平台下发）。

### 第 3 课 Client ID 与 Keep Alive 心跳机制等 2 个连续主题

#### 1. Client ID 与 Keep Alive 心跳机制

- **`client_id` 全局唯一**：同一个 Broker 内不允许两个活跃连接共用同一 `client_id`。若两台设备均写死 `"esp32"`，新连接上线会直接踢掉旧连接，旧连接触发重连又踢回新连接，形成每秒断连的“乒乓互踢”风暴（MQTT 5.0 断开原因码常为 `0x8E Session taken over`）。推荐格式：`{role}-{site}-{chip_mac_or_uuid}`，如 `dev-uvbox-a4cf1298be01`。
- **Keep Alive 判定公式**：Broker 在超过 **`1.5 × Keep Alive`** 秒仍未收到该客户端的任何控制包（业务包或 `PINGREQ`）时，判定对端异常失联，关闭 TCP 并触发 LWT。例：`keepalive = 60` 秒时，Broker 最迟在 `90` 秒断开失联连接。
- **`keepalive = 0`**：关闭 Broker 超时检测（仅限可靠内网或特殊调试，移动弱网和生产设备禁止设 `0`，否则僵死半开连接会永久占用内存与文件描述符）。

```text
Client                    Broker
  |--- PINGREQ (C0 00) --->|   (距离上次发包已达 Keep Alive 间隔)
  |<-- PINGRESP (D0 00) ---|   (服务端正常响应，重置 1.5x 计时器)
  ... 拔网线断电，无任何报文 ...
  |        [1.5 * KA 到期] |--> 关闭连接 + 向 LWT 主题发布 offline
```

| 场景 | 建议 Keep Alive | 说明 |
| --- | :---: | --- |
| 恒电网关 / 室内 Wi-Fi 设备 | `30–60 s` | 兼顾断线感知速度与心跳开销 |
| 4G / NB-IoT 电池低功耗节点 | `120–300 s` | 配合 NAT（内网多设备共用公网 IP 转换） 超时实测值，避免运营商静默断开会话 |
| 后端消费 Worker | `30 s` | 内网带宽充足，尽快发现进程假死 |

#### 2. 用 Docker 跑通 Mosquitto + MQTTX 第一条消息

##### 核心内容

**一句话：用 Docker 跑通 Mosquitto + MQTTX 第一条消息。**

本地最小实验目录结构：

```text
mqtt-lab/
├── compose.yaml
└── config/
    ├── mosquitto.conf
    ├── passwd          # 由 mosquitto_passwd 生成
    └── acl.conf
```

`config/mosquitto.conf`（严禁生产无密启动）：

```ini
listener 1883 0.0.0.0
allow_anonymous false
password_file /mosquitto/config/passwd
acl_file /mosquitto/config/acl.conf
persistence true
persistence_location /mosquitto/data/
log_dest stdout
log_type error
log_type warning
log_type notice
```

`compose.yaml`（宿主机端口严格绑定 `127.0.0.1`）：

```yaml
services:
  mosquitto:
    image: eclipse-mosquitto:2
    container_name: mqtt-lab
    restart: unless-stopped
    ports:
      - "127.0.0.1:1883:1883"
    volumes:
      - ./config:/mosquitto/config
      - ./data:/mosquitto/data
```

启动与创建测试账号（在 `mqtt-lab/` 目录执行）：

```bash
# 先创建空的 acl.conf 与口令文件，交互输入密码
touch config/acl.conf config/passwd
docker run --rm -it -v "$(pwd)/config:/mosquitto/config" eclipse-mosquitto:2 \
  mosquitto_passwd -b /mosquitto/config/passwd lab_pub 'ChangeMe_Strong_01!'
docker run --rm -it -v "$(pwd)/config:/mosquitto/config" eclipse-mosquitto:2 \
  mosquitto_passwd -b /mosquitto/config/passwd lab_sub 'ChangeMe_Strong_02!'
docker compose up -d
```

**错误做法 vs 正确做法**：

| 项 | 错误做法 | 正确做法 |
| --- | --- | --- |
| 端口映射 | `"1883:1883"` 监听宿主机全网卡 | `"127.0.0.1:1883:1883"` 仅限本机回环 |
| 认证开关 | `allow_anonymous true` | `allow_anonymous false` + `password_file` + `acl_file` |
##### 核查与边界

| 凭据保存 | 明文口令写进 `README.md` 或 Git | 仅保留示例占位符，真实口令由环境变量/秘钥管理注入 |

打开 **MQTTX**，新建连接指向 `mqtt://127.0.0.1:1883`，用 `lab_sub` 订阅 `lab/+/hello`；再另建连接用 `lab_pub` 向 `lab/01/hello` 发布 `{"msg":"hi"}`，验证消息毫秒级送达。

---

### 第 4 课 `【核心必学】` QoS 0 / 1 / 2 三级服务质量与幂等去重

| 级别 | 投递语义 | 控制报文流程 | 适用场景 |
| :---: | :--- | :--- | :--- |
| **QoS 0** | 最多一次（发完即忘） | `PUBLISH`（1 次） | 高频温湿度、电流曲线等允许偶发丢点的遥测 |
| **QoS 1** | 至少一次（可能重复） | `PUBLISH → PUBACK`（2 次） | 告警通知、开关控制、订单事件（配合业务幂等） |
| **QoS 2** | 恰好一次（无重复无丢失） | `PUBLISH → PUBREC → PUBREL → PUBCOMP`（4 次） | 极少数严禁重复且无业务幂等键的敏感状态同步 |

**有效 QoS 计算公式**：最终送达等级 = **`min(发布者 QoS, 订阅者 QoS)`**。发布端发 QoS 2、订阅端只订 QoS 0 时，Broker 向该订阅者只按 QoS 0 投递。

```text
QoS 1 (发生一次 PUBACK 丢包):
Publisher                       Broker
  |--- PUBLISH (id=7, DUP=0) ---->|   (Broker 已收下并转发给订阅者)
  |       X <-- PUBACK (id=7) ----|   (回包丢失，发送端超时)
  |--- PUBLISH (id=7, DUP=1) ---->|   (重发置位 DUP=1，可能产生重复投递!)
  |<-- PUBACK (id=7) -------------|
```

**QoS 1 消费端幂等去重参考**（Python）：

```python
from collections import OrderedDict
import json

class IdempotencyCache:
    def __init__(self, max_size: int = 10000):
        self._seen = OrderedDict()
        self._max_size = max_size

    def is_duplicate(self, msg_id: str) -> bool:
        if msg_id in self._seen:
            return True
        self._seen[msg_id] = True
        if len(self._seen) > self._max_size:
            self._seen.popitem(last=False)
        return False

cache = IdempotencyCache()

def handle_cmd(raw_payload: bytes) -> None:
    data = json.loads(raw_payload.decode("utf-8"))
    cmd_id = data.get("cmd_id")
    if not cmd_id or cache.is_duplicate(cmd_id):
        return  # 已处理过或缺失幂等键，直接忽略
    execute_relay(data["action"])
```

### 第 5 课 Retained 保留消息：状态快照与控制指令红线等 2 个连续主题

#### 1. Retained 保留消息：状态快照与控制指令红线

Broker 对每个完整 Topic **最多只存储 1 条 Retained 消息**。新订阅者一旦订阅匹配该 Topic，会立刻收到这条带有 `RETAIN=1` 标志的快照消息。

- **清除 Retained 消息**：向完全相同的 Topic 发布一条 **0 字节空载荷（`b""`）且 `retain=True`** 的消息。Broker 会删除存储槽位，后续新订阅者不再收到旧消息。
- **常见错误 vs 正确做法**：

| Topic 类型 | 错误做法 | 正确做法 | 后果对比 |
| --- | --- | --- | --- |
| `iot/dev01/state`（当前状态） | `retain=False` | `retain=True` | 新打开 App 无需干等设备下次上报，秒见当前开关态 |
| `iot/dev01/online`（在线态） | `retain=False` | `retain=True`（与 LWT 配合） | 监控页随时能看到最后已知在线/离线状态 |
| `iot/dev01/cmd/lamp`（控制指令） | `retain=True` | **`retain=False` + TTL** | 若误开 Retain，设备半夜断电重启后会再次执行旧“开灯”指令 |

#### 2. LWT 遗嘱消息：设备异常掉线秒级感知

LWT（Last Will and Testament）在客户端发送 `CONNECT` 报文时连同 Topic、Payload、QoS、Retain 一并登记在 Broker。

- **触发条件**：TCP 非正常中断、心跳超时（`1.5 × Keep Alive`）、协议错误导致服务端强断开、或在 MQTT 5.0 中客户端显式发 `DISCONNECT` 并携带 Reason Code `0x04`（Disconnect with Will Message）。
- **不触发条件**：客户端主动调用 `disconnect()` 发送正常 `DISCONNECT`（Reason Code `0x00`）。因此设备计划重启前，应主动向状态主题发一条 `{"online":false,"reason":"reboot"}` 再断开。

**推荐组合模式**（Python `paho-mqtt`）：

```python
import json

STATUS_TOPIC = "iot/dev01/online"
client.will_set(
    STATUS_TOPIC,
    payload=json.dumps({"online": False, "reason": "unexpected"}),
    qos=1,
    retain=True,
)
# 在 on_connect 回调成功连接后立刻发布上线态：
client.publish(STATUS_TOPIC, json.dumps({"online": True}), qos=1, retain=True)
```

### 第 6 课 Clean Start / Clean Session 与持久化会话等 2 个连续主题

#### 1. Clean Start / Clean Session 与持久化会话

MQTT 3.1.1 使用 `Clean Session` 布尔位；MQTT 5.0 将其拆分为两个独立控制量：**`Clean Start`（布尔）** 与 **`Session Expiry Interval`（秒）**，颗粒度更清晰。

| 配置 | 连接行为 | 断线后会话 | 典型角色 |
| --- | --- | --- | --- |
| `Clean Start=true`, `Expiry=0` | 丢弃旧会话，全新开始 | 断开即销毁 | 临时调试工具、只发遥测不接收指令的纯上报节点 |
| `Clean Start=false`, `Expiry=3600` | 恢复旧订阅与未确认队列 | 保留 1 小时，缓存离线 QoS 1/2 | 需要补收告警的移动端、偶发弱网的控制执行器 |
| `Clean Start=false`, `Expiry=0xFFFFFFFF` | 永不过期（慎用） | 永久占内存/磁盘 | 极少数严控规模的核心后端节点 |

**风险提示**：给成千上万台随机生成 `client_id` 的网页或手机设置超长 Session Expiry，会导致 Broker 离线队列堆积耗尽内存。Broker 侧应配置 `max_queued_messages` 与会话过期上限保护内存。

#### 2. MQTT 协议报文逐字节解剖（14 种控制包与 VBI 编码）

MQTT 控制包由三部分构成：**Fixed Header（固定报头，≥2 字节）→ Variable Header（可变报头，按类型）→ Payload（载荷，按类型）**。

```text
Fixed Header 第 1 字节 (PUBLISH 示例: QoS=1, DUP=0, RETAIN=1):
  bit:   7   6   5   4 |  3  |  2   1  |    0
       +---------------+-----+---------+--------+
       | Packet Type=3 | DUP |  QoS=1  | RETAIN |
       |  0   0   1  1 |  0  |  0   1  |    1   |  ==> 0x33
       +---------------+-----+---------+--------+
```

- 第 2 字节起为 **Remaining Length（剩余长度 = 可变报头 + 载荷字节数）**，采用 **Variable Byte Integer（VBI）变长编码**：每字节低 7 位存数值（小端序），最高位 bit7 为续接标志（`1` 表示后一字节仍属长度，`0` 表示结束）。
- 最多 4 字节，理论单包上限 `268,435,455` 字节（约 256 MB）；生产 Broker 通常限制为 `1 MB`–`4 MB` 防大包内存攻击。

```python
# MQTT Variable Byte Integer 编解码验证（标准库）
def encode_vbi(length: int) -> bytes:
    if not (0 <= length <= 268_435_455):
        raise ValueError("Remaining length out of MQTT range")
    out = bytearray()
    while True:
        byte = length % 128
        length //= 128
        if length > 0:
            byte |= 0x80
        out.append(byte)
        if length == 0:
            break
    return bytes(out)

def decode_vbi(buf: bytes) -> tuple[int, int]:
    multiplier, value = 1, 0
    for idx, b in enumerate(buf):
        value += (b & 0x7F) * multiplier
        if (b & 0x80) == 0:
            return value, idx + 1
        multiplier *= 128
        if idx >= 3:
            raise ValueError("Malformed VBI: exceeds 4 bytes")
    raise ValueError("Incomplete VBI")

assert encode_vbi(64) == b"\x40"
assert encode_vbi(321) == b"\xc1\x02"
assert decode_vbi(b"\xc1\x02") == (321, 2)
```

### 第 7 课 载荷设计规范：JSON vs Protobuf vs CBOR等 2 个连续主题

#### 1. 载荷设计规范：JSON vs Protobuf vs CBOR

| 格式 | 同一样本估算体积 | 人类可读 | 跨语言/调试成本 | 适用场景 |
| --- | :---: | :---: | :---: | --- |
| **JSON（完整键名）** | ~52 B | 是 | 最低 | Wi-Fi 家庭设备、中低频上报、快速排障 |
| **JSON（短键名）** | ~29 B | 较弱 | 低 | 需保留文本调试但关注带宽的场景 |
| **CBOR** | ~18 B | 需工具解码 | 中 | 嵌入式受限节点、动态 schema 二进制传输 |
| **Protobuf** | ~14 B | 需 `.proto` | 中（需编译生成） | 4G/NB-IoT 海量节点、强类型契约与演进 |

样本 `{"schema":1,"temp":25.3,"uv":1.2,"ts":1735490000}`（51 字节）改用紧凑短键或二进制后可压缩 40%–70%。无论哪种格式，建议始终保留**协议版本号字段**（如 `v` 或 `schema_ver`）及**设备采集时间戳 `ts`**（区分离线补传与实时数据）。

Protobuf `.proto` 契约示例：

```protobuf
syntax = "proto3";
package iot.telemetry.v1;

message SensorReport {
  uint32 schema_ver = 1;
  float  temp_c     = 2;
  float  uv_index   = 3;
  int64  ts_unix_ms = 4;
}
```

---

#### 2. 新项目优先 MQTT 5.0 的 5 个关键理由

MQTT 5.0 已获 EMQX、Mosquitto 2、HiveMQ、`paho-mqtt` 2.x、`MQTT.js` 5.x 广泛支持（具体版本特性以官方最新文档为准）。对比 3.1.1，核心工程增强如下：

| 特性 | MQTT 3.1.1 痛点 | MQTT 5.0 方案 |
| --- | --- | --- |
| **Reason Code** | 失败仅返回笼统码或直接断连 | `CONNACK`/`SUBACK`/`PUBACK`/`DISCONNECT` 均返回细分原因码 |
| **Message Expiry** | 离线积压的旧开灯指令照发不误 | 按秒设置消息过期时间，超期由 Broker 丢弃 |
| **Topic Alias** | 每帧重复传输几十字节长 Topic | 首帧绑定整数别名，后续帧省去完整 Topic 字符串 |
| **User Properties** | 追踪信息必须侵入业务载荷 | 报头级自定义 `key/value`（如 `trace_id`、`fw_ver`） |
| **Shared Subscriptions** | 仅部分 Broker 私有扩展 | 标准协议语法 `$share/{group}/{filter}` |

### 第 8 课 共享订阅 `$share/{group}/{topic}` 水平扩容等 2 个连续主题

#### 1. 共享订阅 `$share/{group}/{topic}` 水平扩容

普通订阅在多实例部署下会导致消息被**每个实例全量重复消费**；共享订阅让同组内的多个 Worker 共同分摊流量。

```text
发布端: iot/dev-01/telemetry, iot/dev-02/telemetry, iot/dev-03/telemetry
                             |
                     [Broker 路由分摊]
                             |
   +-------------------------+-------------------------+
   | 组名: writers           |                         | 组名: alerters
   v                         v                         v
Worker-A (收 dev-01)      Worker-B (收 dev-02)      Alert-Svc (收全量 01/02/03)
Worker-C (收 dev-03)
```

- 订阅过滤器写法：`$share/writers/iot/+/telemetry`（组名不能含 `/`、`+`、`#`）。
- 不同组（`writers` 与 `alerters`）之间相互独立，各自都能拿到全量消息。
- 常用分发策略：轮询（round-robin）或按 `client_id` 哈希粘性（视 Broker 支持而定，EMQX 支持配置负载均衡策略）。

#### 2. 消息过期、Topic Alias 与 User Properties 代码实操

使用 `paho-mqtt` 2.x 的 `Properties` 对象设置 MQTT 5.0 报文元数据：

```python
from paho.mqtt.packettypes import PacketTypes
from paho.mqtt.properties import Properties
import json

props = Properties(PacketTypes.PUBLISH)
props.MessageExpiryInterval = 15  # 15 秒内未投递给设备则自动作废
props.ContentType = "application/json"
props.UserProperty = [
    ("trace_id", "tr-9f3a21c8"),
    ("src", "rule-engine-02"),
]

client.publish(
    "iot/dev01/cmd/lamp",
    payload=json.dumps({"cmd_id": "c-20261229-01", "action": "ON"}),
    qos=1,
    retain=False,
    properties=props,
)
```

- **Topic Alias 使用注意**：Alias 映射仅在**单次 TCP 会话内有效**，断线重连后必须重新绑定；同时注意 Broker 在 `CONNACK` 返回的 `TopicAliasMaximum` 上限（若为 `0`，表示服务端不支持或禁用别名）。

### 第 9 课 请求/响应模式（Request-Response）等 2 个连续主题

#### 1. 请求/响应模式（Request-Response）

MQTT 5.0 在 `PUBLISH` 属性中原生提供了 `ResponseTopic` 与 `CorrelationData`（二进制关联 ID），实现异步 RPC：

```python
import json, uuid
from paho.mqtt.packettypes import PacketTypes
from paho.mqtt.properties import Properties

corr_id = uuid.uuid4().hex.encode("ascii")
reply_topic = "reply/app-user42"

props = Properties(PacketTypes.PUBLISH)
props.ResponseTopic = reply_topic
props.CorrelationData = corr_id

client.subscribe(reply_topic, qos=1)
client.publish("iot/dev01/req/config", json.dumps({"op": "get"}), qos=1, properties=props)
```

- 设备端处理完毕后，直接向 `msg.properties.ResponseTopic` 发布响应，并原样回传 `msg.properties.CorrelationData`，调用方据此把响应准确匹配回等待中的 Future/Promise。
- **安全约束**：ACL 必须锁死每个客户端只能订阅自己的 `reply/{client_id}` 前缀，防止越权偷听其他用户的响应包，设备端还应校验 `ResponseTopic` 是否合法。

#### 2. $SYS` 系统主题监控 Broker 实时健康

常用 `$SYS` 观测指标（以 Mosquitto 常见命名为例，EMQX 前缀/字段差异以官方最新文档为准）：

| 系统主题示例 | 含义 | 告警关注点 |
| --- | --- | --- |
| `$SYS/broker/clients/connected` | 当前在线客户端数 | 突发暴跌（网络故障）或暴涨（重连风暴） |
| `$SYS/broker/clients/maximum` | 启动以来峰值连接数 | 逼近 `ulimit -n` 或许可证上限 |
| `$SYS/broker/load/messages/received/1min` | 近 1 分钟每秒入站消息数 | 判断流量尖峰 |
| `$SYS/broker/messages/dropped` | 因队列满或限流丢弃的消息 | 持续增长说明消费端积压 |
| `$SYS/broker/retained messages/count` | 当前保留消息总数 | 异常暴增排查设备是否乱发 Retain |

生产 ACL 中必须明确拒绝普通设备与前端用户读取 `$SYS/#`，仅向内部 Prometheus Exporter 或运维账号开放。

---

### 第 10 课 `【核心必学】` Python 端实战（`paho-mqtt` 2.x 生产级骨架）

#### 核心内容

**一句话：Python 端实战（paho-mqtt 2.x 生产级骨架）。**

```python
# 依赖：pip install "paho-mqtt>=2.0"
import json, os, signal, ssl, sys, time
import paho.mqtt.client as mqtt

BROKER_HOST = os.environ.get("MQTT_HOST", "127.0.0.1")
BROKER_PORT = int(os.environ.get("MQTT_PORT", "1883"))
CLIENT_ID = os.environ.get("MQTT_CLIENT_ID", "py-worker-01")
SUB_FILTER = "$share/writers/lab/+/telemetry"
STATUS_TOPIC = f"lab/workers/{CLIENT_ID}/online"

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        print(f"Connect failed: {reason_code}", file=sys.stderr)
        return
    client.subscribe(SUB_FILTER, qos=1)  # 置于 on_connect 确保重连自动恢复
    client.publish(STATUS_TOPIC, json.dumps({"online": True}), qos=1, retain=True)

def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"Bad payload on {msg.topic}: {exc}", file=sys.stderr)
        return
    print(f"[{msg.topic}] qos={msg.qos} retain={msg.retain} data={data}")

client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2, client_id=CLIENT_ID, protocol=mqtt.MQTTv5)
if os.environ.get("MQTT_USER") and os.environ.get("MQTT_PASS"):
    client.username_pw_set(os.environ["MQTT_USER"], os.environ["MQTT_PASS"])
if os.environ.get("MQTT_TLS") == "1":
    client.tls_set(ca_certs=os.environ.get("MQTT_CA_CERT") or None, cert_reqs=ssl.CERT_REQUIRED)

client.will_set(STATUS_TOPIC, json.dumps({"online": False}), qos=1, retain=True)
client.reconnect_delay_set(min_delay=1, max_delay=60)
client.on_connect, client.on_message = on_connect, on_message
client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)
client.loop_start()

stop = False
signal.signal(signal.SIGINT, lambda *_: globals().update(stop=True))
signal.signal(signal.SIGTERM, lambda *_: globals().update(stop=True))
try:
    while not stop: time.sleep(0.5)
finally:
    client.publish(STATUS_TOPIC, json.dumps({"online": False, "reason": "shutdown"}), qos=1, retain=True)
    client.disconnect()
    client.loop_stop()
```

#### 核查与边界

### 第 11 课 `【核心必学】` Node.js / 浏览器 WebSocket MQTT 实战（`MQTT.js`）

浏览器沙箱禁止直接发起裸 TCP `1883`/`8883` 连接，必须通过 **MQTT over WebSocket**（调试 `ws://127.0.0.1:8083/mqtt`，生产 `wss://broker.example.com:8084/mqtt`，具体路径按 Broker 配置为准）。

```javascript
// 依赖：npm install mqtt
import mqtt from "mqtt";

const brokerUrl = process.env.MQTT_WSS_URL || "wss://broker.example.com:8084/mqtt";
// 浏览器端仅允许使用后端签发的受限短期 Token（限定单个用户 Topic 前缀）
const client = mqtt.connect(brokerUrl, {
  clientId: `web-${crypto.randomUUID().slice(0, 8)}`,
  username: process.env.MQTT_USER || "<SHORT_LIVED_USER>",
  password: process.env.MQTT_TOKEN || "<SHORT_LIVED_TOKEN>",
  protocolVersion: 5,
  clean: true,
  keepalive: 45,
  reconnectPeriod: 3000,
  connectTimeout: 10000,
  will: {
    topic: "web/presence/session-01",
    payload: Buffer.from(JSON.stringify({ online: false })),
    qos: 1,
    retain: false,
  },
});

client.on("connect", (connack) => {
  console.log("MQTT connected, sessionPresent:", connack.sessionPresent);
  client.subscribe("lab/01/state", { qos: 1 }, (err, granted) => {
    if (err) console.error("Subscribe error:", err);
    else console.log("Granted:", granted);
  });
});

client.on("message", (topic, payloadBuf, packet) => {
  console.log(topic, payloadBuf.toString("utf8"), { qos: packet.qos, retain: packet.retain });
});

client.on("error", (err) => console.error("MQTT error:", err.message));
```

**错误做法 vs 正确做法**：浏览器前端代码中硬编码全局管理员账户密码（可从 DevTools/打包产物 1 秒提取）属于严重越权风险；正确做法是用户登录业务后端后，由后端签发**短期过期、绑定 `user_id` ACL 前缀**的临时凭据或 JWT（自带签名的电子通行证令牌）。

### 第 12 课 `【核心必学】` ESP32 端实战（Arduino `PubSubClient` 非阻塞重连与三大深坑）

#### 核心内容

**一句话：ESP32 端实战（Arduino PubSubClient。**

#### 核查与边界

- ESP32 常用库常见三个隐蔽故障：① `PubSubClient` 默认单包缓冲 **`MQTT_MAX_PACKET_SIZE = 256`**，JSON 稍长就静默丢弃；② 回调内调用 `delay()` 会阻塞 `mqtt.loop()` 导致心跳超时断线；③ 开启 TLS 前未执行 NTP 校时，系统停留在 1970 年导致证书验证必然失败。

```cpp
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <PubSubClient.h>
#include <time.h>

extern const char* ROOT_CA_PEM; // 真实 PEM 根证书（严禁调用 setInsecure()）
WiFiClientSecure tlsClient;
PubSubClient mqtt(tlsClient);

unsigned long lastRetryMs = 0;
unsigned long backoffMs = 1000;
volatile bool pendingLampOn = false;

void onMessage(char* topic, byte* payload, unsigned int length) {
  // 回调内仅做轻量解析与置标志位，严禁 delay() 或阻塞 I/O
  if (length > 0 && payload[0] == '1') pendingLampOn = true;
}

void ensureMqttConnected(const char* clientId, const char* user, const char* pass) {
  if (mqtt.connected()) return;
  unsigned long now = millis();
  if (now - lastRetryMs < backoffMs) return;
  lastRetryMs = now;

  if (mqtt.connect(clientId, user, pass, "iot/dev01/online", 1, true, "{\"online\":false}")) {
    backoffMs = 1000;
    mqtt.subscribe("iot/dev01/cmd/lamp", 1);
    mqtt.publish("iot/dev01/online", "{\"online\":true}", true);
  } else {
    backoffMs = min(backoffMs * 2, 60000UL); // 指数退避封顶 60 秒
  }
}

void setupMqtt() {
  configTime(8 * 3600, 0, "pool.ntp.org", "time.nist.gov"); // TLS 前必须授时
  tlsClient.setCACert(ROOT_CA_PEM);
  mqtt.setServer("broker.example.com", 8883);
  mqtt.setBufferSize(1024);   // 默认 256 字节过小，按最大报文显式扩容
  mqtt.setKeepAlive(60);
  mqtt.setCallback(onMessage);
}

void loopMqtt(const char* clientId, const char* user, const char* pass) {
  if (WiFi.status() == WL_CONNECTED) {
    ensureMqttConnected(clientId, user, pass);
    mqtt.loop();
  }
  if (pendingLampOn) {
    pendingLampOn = false;
    // 在主循环执行继电器或状态机动作
  }
}
```

### 第 13 课 Android 端实战（Kotlin + Coroutines + 生命周期感知）等 2 个连续主题

#### 1. Android 端实战（Kotlin + Coroutines + 生命周期感知）

Android 端严禁在主线程（`Main`）调用阻塞式 `connect()` 或 `publish()`（会触发 `NetworkOnMainThreadException` 或 ANR）。推荐分层架构：

```text
Jetpack Compose UI
       ^  (collectAsStateWithLifecycle)
ViewModel
       ^  (StateFlow<ConnState> / SharedFlow<Telemetry>)
MqttRepository (Singleton / ForegroundService)
       ^  (Dispatchers.IO)
MQTT Client (HiveMQ / Paho) + ConnectivityManager NetworkCallback
```

```kotlin
// 架构示意：Coroutines + StateFlow（依赖坐标以官方最新文档为准）
class MqttRepository(private val scope: CoroutineScope) {
    private val _state = MutableStateFlow(ConnectionState.DISCONNECTED)
    val state: StateFlow<ConnectionState> = _state.asStateFlow()

    fun onNetworkAvailable() = scope.launch(Dispatchers.IO) {
        if (_state.value != ConnectionState.CONNECTED) connectWithBackoff()
    }
    // 普通控制 App 切后台按需断开省电，告警交由系统推送/FCM
}
```

更多摄像头、UV 安全联锁与权限处理见 [智能硬件·UV·开关·Android 控制](../iot-smart-control-camera-uv-android-course/物联网智能硬件与Android手机控制实战_摄像头_紫外线_安全联锁与开关教程.html)。

---

#### 2. TLS 加密（`8883`）与双向认证（mTLS）

| 模式 | 谁校验谁 | 优点 | 典型场景 |
| --- | :--- | :--- | :--- |
| **明文 TCP `1883`** | 无 | 抓包排障直观 | **仅限本机/隔离内网实验** |
| **单向 TLS `8883`** | 客户端校验 Broker CA 证书 | 防窃听与中间人，部署简单 | 搭配一机一密 Token/密码 |
| **双向 mTLS `8883`** | 双向互验 CA 证书链 | 免传密码、抗撞库与凭证泄露 | 工业网关、高安全量产设备 |

**本地实验生成自签 CA 与服务端证书（OpenSSL，严禁私钥入库）**：

```bash
# 1. 生成实验 CA 密钥与根证书（仅限测试台架）
openssl req -x509 -newkey rsa:2048 -nodes -days 365 \
  -keyout ca.key -out ca.crt -subj "/CN=MQTT-Lab-CA"
# 2. 生成服务端私钥与 CSR，签发含 SAN 的服务端证书
openssl genrsa -out server.key 2048
openssl req -new -key server.key -out server.csr -subj "/CN=broker.local"
printf "subjectAltName=DNS:broker.local,IP:127.0.0.1\n" > san.ext
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial \
  -out server.crt -days 365 -extfile san.ext
```

- **错误做法 vs 正确做法**：在 ESP32 或 Python 中开启 TLS 后图省事写 `setInsecure()` / `ssl.CERT_NONE`，虽然加密了通道，但攻击者用任意自签假证书即可实施中间人劫持并窃取账号密码。
- 正确做法是预置受信根 CA，并确保证书 SAN（Subject Alternative Name）与连接域名/IP 严格匹配。

### 第 14 课 Wireshark 抓包排障 MQTT（常用过滤表达式速查）等 2 个连续主题

#### 1. Wireshark 抓包排障 MQTT（常用过滤表达式速查）

在本机或测试镜像端口调试明文 `1883` 时，Wireshark 过滤栏可直接输入：

| 过滤表达式 | 排查目的 |
| --- | --- |
| `mqtt` | 查看全部 MQTT 控制报文 |
| `tcp.port == 1883` | 同时排查 TCP 三次握手失败、RST 重置与重传 |
| `mqtt.msgtype == 1` | 仅看 `CONNECT`（检查 Client ID、Keep Alive、Clean Start、LWT） |
| `mqtt.msgtype == 2 && mqtt.conack.val != 0` | 仅看异常 `CONNACK`（密码错/无权/不支持版本） |
| `mqtt.msgtype == 3 && mqtt.qos == 1` | 跟踪 QoS 1 `PUBLISH` 与对应 `PUBACK` 是否成对 |
| `mqtt.dupflag == 1` | 定位丢包或超时引发的重复投递 |
| `mqtt.topic contains "cmd"` | 筛选特定业务指令流 |

注：生产 TLS `8883` 流量为密文，Wireshark 无法直接解析载荷；若需在授权实验环境排查 TLS 握手失败，先过滤 `tls.alert_message` 看 `bad certificate`、`unknown ca` 或 `certificate expired`。

#### 2. Mosquitto 密码文件与 ACL 最小权限配置实战

`config/acl.conf`（遵循默认拒绝原则，按账号模板 `%u` 或客户端 ID `%c` 动态隔离）：

```text
# 运维只读监控账号（仅允许订阅 $SYS）
user ops_monitor
topic read $SYS/#

# 后端消费组（仅读遥测与状态，仅写控制指令）
user backend_svc
topic read iot/+/telemetry
topic read iot/+/state
topic read iot/+/online
topic write iot/+/cmd/#

# 一机一密通用动态模式（设备 dev01 只能操作 iot/dev01/*）
pattern write iot/%u/telemetry
pattern write iot/%u/state
pattern write iot/%u/online
pattern read  iot/%u/cmd/#
```

验证上述 ACL：`dev01` 尝试向 `iot/dev02/cmd/lamp` 发布消息，或在 MQTT 3.1.1/5.0 下越权订阅 `iot/#`，均会被 Broker 拦截（MQTT 5.0 返回 `0x87 Not authorized`）。

### 第 15 课 10 大经典故障与排障对照表等 2 个连续主题

#### 1. 10 大经典故障与排障对照表

| 症状 | 常见 Reason Code / 特征 | 根因 | 排查动作 | 修复方案 |
| --- | --- | --- | --- | --- |
| 无限秒断重连 | `0x8E` | `client_id` 撞车互踢 | 抓包看 `CONNECT` 的 Client ID | 按 MAC/UUID 保证全局唯一 |
| 长 JSON 静默发不出 | 无报错但 Broker 未收 | `PubSubClient` 默认 256B 缓冲 | 计算载荷+Topic 总长度 | `mqtt.setBufferSize(1024)` |
| 重启后设备误动作 | 刚连上即收旧指令 | `cmd/*` 误设 `retain=true` | MQTTX 查 Retain 标志 | 发 0 字节 `retain=true` 清空并改代码 |
| TLS 握手一直失败 | `certificate expired/not yet valid` | 设备未 NTP 校时（1970 年） | 打印系统时间与证书有效期 | 启动 TLS 前先完成 NTP 授时 |
| 订阅 `#` 收不到监控 | 无 `$SYS` 消息 | 协议规定 `#` 忽略 `$` 开头 | 核对订阅过滤器 | 显式订阅 `$SYS/#`（限运维） |
| 后端重复写库 N 次 | N 个实例收全量 | 未启用共享订阅 | 查 `SUB` 主题前缀 | 改 `$share/{group}/{filter}` |
| 电池节点续航骤降 | 射频唤醒过于频繁 | Keep Alive 过短或 QoS 2 | 统计心跳与握手频次 | 拉长 Keep Alive，遥测用 QoS 0 |
| 浏览器连不上 1883 | TCP 连接拒绝/超时 | 浏览器禁止原生 TCP | 查 DevTools Network | 改连 `wss://` WebSocket 端口 |
| 连接被拒提示未授权 | `0x86` / `0x87` | 密码错或 ACL 不匹配 | 查 Broker 日志与 `acl.conf` | 核对用户名、口令与 Topic 层级 |
| 断网恢复后收不到消息 | 在线但零入站 | `subscribe()` 未放进 `on_connect` | 查代码回调位置 | 每次重连成功回调内重订阅 |

#### 2. 高可靠重连策略与重连风暴防护

Broker 重启或机房网络闪断后，若 10 万台设备同时固定每 1 秒重试，瞬间并发 `CONNECT` 与 TLS 握手会把 Broker CPU 打满导致雪崩。

标准防风暴公式：**`delay = min(cap, base * 2^attempt) * uniform(0.7, 1.0)`**（指数退避 + 0–30% 随机抖动）。

```python
import random

def next_reconnect_delay(attempt: int, base: float = 1.0, cap: float = 60.0) -> float:
    exp = min(cap, base * (2 ** min(attempt, 10)))
    jitter = random.uniform(0.7, 1.0)
    return round(exp * jitter, 2)

# 示例输出序列（秒）：~0.85, ~1.72, ~3.40, ~7.10, ..., 封顶 42.0~60.0
```

Broker 端同步开启连接速率限制（EMQX Listener `max_conn_rate` / Mosquitto `max_connections`），并在连接成功后重置 `attempt = 0`。

### 第 16 课 毕业交付：1 页 MQTT 协议说明书模板等 2 个连续主题

#### 1. 毕业交付：1 页 MQTT 协议说明书模板

上线前把项目 MQTT 契约固化为单一文档，作为固件、后端与前端三端联合验收依据：

```markdown
# <项目名> MQTT 协议规范 v1.0
- 协议与传输：MQTT 5.0 over TLS 1.3 (8883) / WSS (8084)；禁明文公网暴露
- 认证与隔离：一机一密（客户端证书 / 独立凭据）；ACL 默认拒绝；禁普通端订阅 `#` 与 `$SYS/#`
- Client ID 规则：`{role}-{site}-{id}`（全局唯一）
- Keep Alive / LWT：60s；LWT 发布至 `iot/{id}/online` (QoS 1, Retain=true)

| Topic | 方向 | QoS | Retain | Expiry TTL | 格式 / 示例 |
| --- | :---: | :---: | :---: | :---: | --- |
| `iot/{id}/telemetry` | Dev→Srv | 0 | false | 60s | `{"v":1,"t":25.3,"ts":...}` |
| `iot/{id}/state` | Dev→Srv | 1 | true | — | `{"v":1,"lamp":"OFF","ts":...}` |
| `iot/{id}/online` | Dev/LWT→Srv | 1 | true | — | `{"online":true}` |
| `iot/{id}/cmd/lamp` | Srv→Dev | 1 | false | 15s | `{"cmd_id":"...","action":"ON"}` |
| `iot/{id}/cmd/ack` | Dev→Srv | 1 | false | 30s | `{"cmd_id":"...","ok":true}` |
```

---

##### 第二篇：IoT 云平台、EMQX 集群与安全差分 OTA（第 27–54 课）

#### 2. 做自己的 IoT 云平台到底难在哪？先算清容量与安全账

为家里 5 台设备跑通单机 MQTT 只需几分钟；但要稳定托管 **10 万台以上跨地域、弱网频繁掉线、需防冒充与防错误升级** 的设备，核心难点集中在 **长连接维护、消息削峰、权限隔离、时序成本、反向控制可靠性与 OTA 回滚安全** 六个维度。

**生活类比**：5 台设备像“家庭小邮局”，站长记在纸上就够；10 万台设备像“全国分拣中心”，必须配自动化分拣线（共享订阅 + 规则引擎）、身份证防伪核验（mTLS/一机一密）、立体冷热仓库（时序库分层）和错投拦截网（灰度熔断）。

##### 企业级 IoT 云平台参考架构

```text
[海量设备层] [接入与安全层] [消息与流处理层] [存储与业务应用层]
ESP32/4G 网关 ──MQTTS 8883─► LB / TLS 终结 ──► EMQX 集群 ──► 规则引
  擎 SQL / Kafka ──批量──► TDengine / TimescaleDB
(一机一密/mTLS) (PROXY Protocol) (认证/ACL/限流) ├── 异常告警防抖 ├
  ── ThingsBoard / Web 看板
├── 设备影子 / 控端 ACK ├── 关系库 (PG 台账/租户)
└── 监控 (Prometheus) └── 签名差分 OTA 服务 (HTTPS)
```

##### 核心术语速查表

| 术语 | 大白话定义 | 解决的核心问题 |
| :--- | :--- | :--- |
| **Broker 集群** | 多节点协同分担长连接与消息转发的 MQTT 代理层 | 突破单机内存/句柄瓶颈，实现高可用 |
| **共享订阅 (`$share`)** | 多个后端消费者组成消费组轮询分摊同一主题消息 | 避免每个消费者重复处理十万级上报 |
| **ACL（访问控制列表）** | 规定每个 `clientid` 允许发布/订阅哪些主题的白名单 | 杜绝越权窃听或伪造控制指令 |
| **设备影子（Shadow）** | 云端持久化保存设备的 `reported` 与 `desired` 状态 | 设备离线或休眠时仍可暂存期望配置 |
| **差分 OTA（Delta）** | 仅下发新旧固件之间的差异补丁包而非完整镜像 | 大幅节省蜂窝流量与升级耗时 |

##### 主流开发与压测工具

| 工具 | 用途 | 使用建议 |
| :--- | :--- | :--- |
| **VS Code（PlatformIO / YAML / SQL）** | 编写固件、Compose、规则 SQL 与后端代码 | 主力 IDE，不用系统记事本 |
| **Docker / Docker Compose** | 本地快速编排 EMQX、PG/Timescale、Kafka 与 Grafana | 便于隔离环境与复现集群配置 |
| **MQTTX** | 验证 MQTT 5.0 原因码、共享订阅与 ACL 拒绝行为 | 联调必备 |
| **emqtt-bench / k6** | 阶梯并发连接与重连风暴压测 | 仅在独立压测环境运行，禁止压打公网生产 |
| **MCUboot / ESP-IDF OTA** | 工业级非对称签名与 A/B 双分区自动回滚引导 | 避免自行造轮子 |

先用下面这个 **100% 离线容量与安全实验室**，试试拖动设备规模、测试越权 ACL，再演练一次 OTA 灰度熔断回滚：

<!-- WIDGET:iot_cloud_capacity_lab -->

**实操**：在估算器里将设备数从 `10000` 调至 `200000`，记录入站带宽、连接内存与 90 天压缩存储量的变化倍数。

### 第 17 课 MQTT 5.0 相比 3.1.1 的 5 项关键升级等 2 个连续主题

#### 1. MQTT 5.0 相比 3.1.1 的 5 项关键升级

新搭建的 IoT 平台应优先支持 **MQTT 5.0**，它修复了 3.1.1 在企业工程中的多个痛点：

| 特性 | MQTT 3.1.1 痛点 | MQTT 5.0 改进与收益 |
| :--- | :--- | :--- |
| **Reason Code（原因码）** | 失败仅返回笼统错误 | 精细区分密码错 (`0x86`)、ACL 拒 (`0x87`)、互踢 (`0x8E`)、限流 (`0x97`) |
| **Message Expiry Interval** | 过期控制指令仍长期滞留 | 服务端自动丢弃超过 TTL 的消息，防止重启后执行陈旧开关命令 |
| **Shared Subscriptions** | 多实例订阅同一主题会收到重复拷贝 | `$share/{group}/{topic}` 实现后端水平扩容负载均衡 |
| **User Properties** | 元数据必须拆解 JSON 才能读取 | 类似 HTTP Header 附加 `trace_id`、`fw_ver`、`tenant_id`，不拆载荷即可路由 |
| **Topic Alias** | 每条消息重复携带几十字节长主题 | 把长主题映射为 2 字节数字别名，替 4G/NB-IoT 流量卡省流量 |

**实操**：用一句话说明 `$share/ingest_grp/iot/+/telemetry` 在部署了 4 个 Go/Java 消费实例时，每条设备上行消息会被几个实例处理。

#### 2. 会话保持、Clean Start 与 QoS 端到端语义陷阱

新手常误以为“用了 QoS 1 数据就刚好存一份”。实际情况是：**QoS 1（至少一次）只保证不丢，且在网络抖动时必然产生重复投递**。

- **业务幂等**：消费端必须根据 `device_id + ts` 或 `cmd_id` 做去重（如时序库唯一主键或 Redis/DB 幂等键）。
- **QoS 选型**：高频环境遥测（如 5s 温湿度）用 `QoS 0`；关键告警与控制指令用 `QoS 1`；极少场景需要 `QoS 2`（四次握手吞吐骤降）。
- **会话过期（Session Expiry Interval）**：若设置 `Clean Start = false` 且 `Session Expiry = 0xFFFFFFFF`（永不过期），大量已报废或更换的离线设备会在 Broker 内存/磁盘中堆积“幽灵会话”和离线消息队列。生产环境应设定合理上限（如 `3600–86400 s`）并限制单会话最大离线队列长度。

**典型错误 vs 正确做法**：对临时测试脚本使用随机 `clientid` 并设置永不过期的持久会话，运行数天后耗尽 Broker 内存；正确做法是测试端用 `Clean Start = true` + `Session Expiry = 0`，生产设备用固定 `device_id` 并设有限会话有效期。

**实操**：为“每秒电流采样”“漏水紧急告警”“远程解锁指令”三类业务分别选择 `QoS` 与 `Session Expiry` 建议值。

### 第 18 课 物联网三大协议横评：MQTT vs CoAP vs LwM2M等 3 个连续主题

#### 1. 物联网三大协议横评：MQTT vs CoAP vs LwM2M

| 维度 | MQTT (5.0) | CoAP | LwM2M |
| :--- | :--- | :--- | :--- |
| 底层传输 | TCP / TLS（或 QUIC） | UDP / DTLS | 基于 CoAP + DTLS |
| 通信模型 | 发布/订阅（长连接双向推送） | 类 HTTP 请求/响应 | 标准设备管理对象模型 |
| 典型功耗与开销 | 中低（需维持 TCP 心跳） | 极低（适合极小包短唤醒） | 低（专攻蜂窝低功耗终端） |
| 标准化管理 | 依赖自定义物模型/Sparkplug B | 无内置设备管理规范 | 原生含固件升级、重启、电量标准对象 |
| 主流场景 | Wi-Fi、以太网、4G Cat.1 智能硬件 | 受限 NB-IoT 传感器 | 公用事业智能水表、燃气表、电表 |

**实操**：为“插电商业空气净化器（需毫秒级 App 控制）”和“十年电池寿命的 NB-IoT 燃气表”各自选择协议并说明两条理由。

#### 2. 一机一密与 mTLS 双向认证

规模化安全体系必须杜绝“全厂共用同一个硬编码密码”。

- **一机一密（推荐基线）**：产线为每台设备烧录全局唯一 `device_id + random_secret` 或 **唯一 X.509 客户端证书**。一旦单台设备失窃或被拆解提取固件，后台可按 `device_id` 或证书序列号单独吊销，其余设备不受任何影响。
- **一型一密（动态注册）**：同一产品线刷入完全相同的固件；首次上电凭产品级凭证 + 芯片唯一硬件 ID（如 MAC/UID）向注册服务换取专属设备密钥，并在平台侧将“已注册设备”锁定（防止二次冒领）。
- **mTLS 双向认证**：不仅设备校验服务端证书防钓鱼，EMQX 也校验设备客户端证书防伪造身份（注意提前规划好证书到期告警与远程轮换通道）。

**典型错误 vs 正确做法**：为省去产线烧录步骤，在所有固件里写死同一组 `username/password`；一旦一个逆向人员从二手市场拆出凭证即可伪造全网所有设备上报。

**实操**：在顶部实验室切到第 2 个 Tab，模拟一台设备尝试订阅 `#` 或向其他设备发布控制指令，验证 ACL 拦截效果。

#### 3. 物模型（TSL）与「设备影子（Device Shadow）」

**物模型（Thing Specification Language）** 用统一元数据定义一类设备的三要素：**属性（Properties，如当前温度）**、**服务（Services，如自检/校准命令）** 与 **事件（Events，如超温告警）**。

当设备处于休眠或短暂失联状态时，用户在手机端把目标温度改为 `24℃`，直接发即时消息可能丢失。**设备影子** 通过三段 JSON 状态解耦“期望”与“实际”：

```json
{
  "device_id": "ac_living_01",
  "version": 18,
  "state": {
    "reported": { "power": "on", "target_temp": 26, "ts": 1735200010 },
    "desired":  { "power": "on", "target_temp": 24, "ts": 1735200090 },
    "delta":    { "target_temp": 24 }
  }
}
```

工作流：① 用户修改期望值 → 云端递增 `version` 并写入 `desired`、计算出 `delta`；② 若设备在线立即下发 `delta`；若离线，等设备下次唤醒连接后主动拉取影子并执行；③ 设备执行完毕回传 `reported.target_temp = 24` → 云端清空 `delta`。

**实操**：写出当设备离线时连续被两位家人先后改为 `24℃` 与 `22℃` 后的最终 `desired`、`delta` 与 `version` 变化（体现只保留最新期望状态）。

### 第 19 课 Docker 搭建 EMQX 5.x 与最小安全初始化等 2 个连续主题

#### 1. Docker 搭建 EMQX 5.x 与最小安全初始化

```yaml
services:
  emqx:
    image: emqx/emqx:5.8 # 生产部署请核对官方最新维护小版本标签
    container_name: emqx-node1
    restart: unless-stopped
    environment:
      - EMQX_NODE__NAME=emqx@127.0.0.1
      - EMQX_DASHBOARD__DEFAULT_PASSWORD=${EMQX_ADMIN_PASS:?must_set_strong_pass}
    ports:
      - "127.0.0.1:1883:1883"   # 仅本机/内网调试，生产走 TLS 8883
      - "8883:8883"             # 外部设备加密接入端口
      - "127.0.0.1:18083:18083" # Dashboard 仅限管理内网 / SSH 隧道 / VPN
    volumes:
      - ./emqx/data:/opt/emqx/data
      - ./emqx/certs:/opt/emqx/etc/certs:ro
```

**初始化必做 4 步**：
1. 修改或通过环境变量覆盖默认后台账号密码（绝不保留 `admin/public`）。
2. 创建认证后端（Built-in DB、PostgreSQL 或 HTTP Auth 服务），禁用匿名连接。
3. 开启授权（ACL）并将默认兜底规则改为 **`deny`**（白名单模式）。
4. 确认 `18083` 管理台与 `1883` 明文口未暴露至公网安全组。

**实操**：核查上例中 `${EMQX_ADMIN_PASS:?must_set_strong_pass}` 语法的作用（缺失强密码环境变量时直接阻止容器启动）。

#### 2. EMQX 认证与精细 ACL 规则实战（pub/sub 分离）

EMQX 内置 ACL 文件规则支持 `${clientid}`、`${username}` 等占位符，实现用少量模板隔离十万级设备：

```erlang
%% emqx/acl.conf — 白名单原则：自上而下匹配，最后 deny all
{allow, {user, "backend_ingest"}, subscribe, ["$share/ingest/iot/+/telemetry", "iot/+/state"]}.
{allow, {user, "backend_cmd"},    publish,   ["iot/+/cmd/#"]}.

%% 每台设备只允许往自己的上行主题发布，禁止发布给其他设备
{allow, all, publish,   ["iot/${clientid}/telemetry", "iot/${clientid}/state", "iot/${clientid}/ack/+"]}.
%% 每台设备只允许订阅自己的下行指令主题
{allow, all, subscribe, ["iot/${clientid}/cmd/#"]}.

%% 默认拒绝一切未显式放行的操作（包括通配符 # 窃听）
{deny, all}.
```

**常见错误 vs 正确做法**：
- 错误：在 ACL 结尾保留 `{allow, all}`，导致某条拼错的限制规则失效后全网开放。
- 正确：结尾固定 `{deny, all}`，并用 MQTTX 分别拿 `dev_a`、`dev_b` 账号互相订阅对方主题进行负向验证。

**实操**：解释为什么必须把“发布（`publish`）”和“订阅（`subscribe`）”分开授权，而不能图省事写 `all`（`pubsub`）。

### 第 20 课 EMQX 规则引擎 SQL：零代码分流与过滤脏数据等 2 个连续主题

#### 1. EMQX 规则引擎 SQL：零代码分流与过滤脏数据

EMQX 内置规则引擎允许直接用类 SQL 语句过滤异常上报、提取上下线事件（`$events/client_disconnected`），并投递至 Kafka、PostgreSQL/TimescaleDB、TDengine 或 Webhook。

```sql
SELECT
  clientid AS device_id,
  payload.temp AS temp_c,
  payload.uv_index AS uv_index,
  payload.fw_ver AS fw_ver,
  timestamp AS ts_ms
FROM
  "iot/+/telemetry"
WHERE
  is_not_null(payload.temp)
  AND payload.temp > -40
  AND payload.temp < 120
  AND (is_null(payload.uv_index) OR (payload.uv_index >= 0 AND payload.uv_index <= 25))
```

**性能与排错注意**：
- 高吞吐环境下尽量把重计算（正则、复杂循环）后移到消费服务，规则 SQL 只做轻量字段裁剪与脏值丢弃。
- 若规则投递的目标库临时慢查询，必须在 Action 上配置 **批量模式（Batch）与缓冲队列上限**，防反向拖垮 Broker 内存。

**实操**：再写一条针对 `$events/client_disconnected` 事件的简单 SQL，提取 `clientid`、`reason` 与 `disconnected_at` 用于离线监控。

#### 2. EMQX 集群、TLS 卸载与断线重连风暴防护

当在线连接超过单节点舒适区（或需容忍单机宕机升级）时，部署 **无状态 LB（HAProxy / Nginx / 云 NLB）+ 至少 3 节点 EMQX 集群**（避免偶数节点脑裂）。

```text
海量设备 ──MQTTS 8883──► [LB / HAProxy (TLS 卸载 + PROXY Protocol v2 保留真实 IP)]
                             ├──► EMQX Node 1 (port 1883/internal)
                             ├──► EMQX Node 2 (port 1883/internal)
                             └──► EMQX Node 3 (port 1883/internal)
```

**重连风暴（Thundering Herd）双端防护**：
1. **设备端**：失败重连必须采用 **指数退避 + 随机抖动（Jitter）**（例如 `min(max_backoff, base * 2^attempt) * uniform(0.7, 1.3)`），严禁固定间隔死循环秒连。
2. **Broker 端**：配置连接速率限制（如单节点 `max_conn_rate`）、单客户端消息发布速率上限与最大报文大小（如 `64 KB`），防止单个异常客户端或重连浪潮耗尽 CPU。

**实操**：粗算 5 万台设备如果同时断网并在恢复后无退避地“每 3 秒齐刷刷发起 TLS 握手”，每秒会涌入多少次高开销非对称握手请求。

### 第 21 课 多租户与主题隔离设计等 3 个连续主题

#### 1. 多租户与主题隔离设计

做 SaaS 物联网平台同时服务多个客户（A 工厂、B 物业、C 门店）时，需要在接入层、消息层、存储层与 API 层实现全链路租户隔离：

- **主题前缀含租户层**：`t/{tenant_id}/site/{site_id}/dev/{device_id}/telemetry`。
- **认证注入租户校验**：EMQX ACL 校验设备证书/凭证中绑定的 `tenant_id` 必须与主题前缀完全匹配，杜绝 A 客户设备往 B 客户主题灌数据。
- **后端与数据库**：API 查询强制带 `tenant_id` 条件（或启用 PostgreSQL RLS 行级安全）；导出报表和告警路由同样按租户严格隔离。

**实操**：对比 `iot/{dev_id}/...` 与 `t/{tenant_id}/d/{dev_id}/...` 在“按客户统计流量账单”与“单独封禁某欠费租户”两个运维场景下的效率差异。

#### 2. 用 Prometheus + Grafana 盯住平台健康度

仅监控服务器 CPU/内存远不足以发现 IoT 业务故障。EMQX 原生暴露 `/api/v5/prometheus/stats` 指标，核心盯住以下 **6 组黄金指标**：

| 指标类别 | 典型异常信号 | 优先排查方向 |
| :--- | :--- | :--- |
| **在线连接数曲线** | 短时断崖下跌 | LB 故障、DNS 解析异常、服务端 TLS 证书过期 |
| **连接/断线速率** | 高频等幅震荡 | `0x8E` 重复 `clientid` 互踢、弱网 Keepalive 设太短 |
| **ACL 拒绝计数** | 突然飙升 10 倍 | 攻击探测爆破，或新发布固件拼错了 Topic |
| **规则引擎丢弃/失败数** | 持续大于 0 | 下游 Kafka/时序库不可达、字段类型变更 |
| **消息投递延迟 P99** | 明显抬升 | 消费者处理过慢积压、集群跨节点带宽瓶颈 |
| **内存/Erlang 进程/文件句柄** | 阶梯式单向爬升 | 幽灵会话未过期、消息积压、`ulimit -n` 接近上限 |

**实操**：将“ACL 拒绝数 5 分钟内突增 10 倍”关联到 1 个安全攻击假设与 1 个正常发版误操作假设，并给出各自第一步核查方法。

#### 3. 自研后端 vs 开源 ThingsBoard 怎么选？

| 维度 | ThingsBoard CE（社区开源版） | 自研栈（EMQX + Go/Java + 时序库） |
| :--- | :--- | :--- |
| 交付速度 | 快（自带租户、资产树、规则链与拖拽大屏） | 中慢（需自建台账、权限、前端与规则引擎） |
| 业务定制深度 | 中（受限于既有框架；部分高级特性仅 PE 商业版提供） | 极高（可深度贴合特殊计费、ERP 流程） |
| 运维复杂度 | 中（Java + Kafka/PG/Cassandra 等组件，按规模选型） | 可按阶段渐进拆分 |
| 适用阶段 | 快速 PoC、中小交付项目、内部设备管理 | 大规模商业 SaaS、高并发定制核心业务 |

*注：ThingsBoard 社区版（CE）与专业版（PE）授权与功能边界请以官方最新说明为准。*

**实操**：为“3 周内要向园区展示 200 盏路灯与环境监测的 PoC 项目”和“预期两年内接入 50 万台家用储能的商业平台”分别给出选型建议。

### 第 22 课 ThingsBoard 规则链（Rule Chain）与告警防抖等 3 个连续主题

#### 1. ThingsBoard 规则链（Rule Chain）与告警防抖

ThingsBoard 的规则链是可视化有向无环图，将消息流拆解为独立可复用的处理节点：

```text
[Input 消息入站] ──► [Filter: 脚本校验字段合法性] ──► [Script: 连续
  3 次超 70℃ 状态判断]
├── True ──► [Create Alarm (CRITICAL)] ──► [Webhook/邮件通知]
└── Clear ──► [Clear Alarm (低于 65℃ 自动清除)]
```

**工程实践**：① 同一规则链避免嵌入阻塞型外部 HTTP 同步调用；② 始终配对设计 `Create Alarm` 与 `Clear Alarm`，防止告警列表堆积大量已自行恢复的历史红灯；③ 高级去重、聚合与持久化冷却窗口尽量放至独立告警服务或 Redis 中，避免多实例规则节点状态丢失。

**实操**：设计“机柜温度连续 3 次采样 `> 70℃` 产生严重告警，回落至 `<= 65℃` 自动清除”的状态转换流程。

#### 2. 时序数据库选型：TDengine vs TimescaleDB vs InfluxDB

| 数据库 | 存储与模型特点 | 查询语言 | 适合团队 |
| :--- | :--- | :--- | :--- |
| **TDengine** | “一设备一子表 + 超级表”模型，高压缩与高写入吞吐 | 类 SQL | 工业、电力、能源大规模高密度采集 |
| **TimescaleDB** | PostgreSQL 扩展，支持超表（Hypertable）与连续聚合 | 标准 SQL | 已熟悉 PG、希望业务表与时序表同库关联 |
| **InfluxDB** | 老牌生态，轻量易部署 | SQL/Flux（视版本而定） | 中小监控与快速验证 |

**高基数（High Cardinality）警告**：不要把每次都会变化的唯一值（如 `request_id`、`ts`、`浮点数`）塞进时序库的 `TAG / Label` 索引字段，否则索引膨胀会拖垮内存与查询；`TAG` 只放有限枚举维（如 `tenant_id`、`device_model`、`region`、`device_id`）。

**实操**：解释为什么把 `battery_voltage`（连续浮点）设为普通 `Field/Value` 而不是 `Tag`。

#### 3. 批量写入与削峰：凑批 Bulk Insert 替代单条 SQL

10,000 条/秒的上行遥测若逐条建立数据库事务执行 `INSERT`，仅网络往返与 WAL 刷盘就能耗尽数据库 IOPS。正确链路是 **消息队列缓冲 + 攒批写入**：

```text
EMQX ──► Kafka / 内存有界队列 ──► [Consumer: 攒满 500 条 或 达到 1
  秒刷盘] ──► Bulk Insert / COPY 进时序库
```

```python
# 伪示例：攒批刷新策略（需配合异常重试与优雅停机 flush）
batch = []
last_flush = time.monotonic()
for msg in consumer:
    batch.append(parse(msg))
    now = time.monotonic()
    if len(batch) >= 500 or (batch and now - last_flush >= 1.0):
        tsdb_bulk_insert(batch)
        consumer.commit() # 入库成功后再提交位移，保证至少一次不丢
        batch.clear()
        last_flush = now
```

**典型错误 vs 正确做法**：① 消费到一条就立刻 `commit` 位移再异步入库（进程崩溃则丢数据）；② 无界内存队列（时序库短暂抖动 2 分钟即 OOM 崩溃）。正确做法是 **有界队列 + 批量入库成功后再提交 Offset**。

**实操**：按单次 `INSERT` 往返 `1 ms` vs 每批 `500` 条批量写 `3 ms` 对比 `10,000 msg/s` 所需的数据库连接并发开销。

### 第 23 课 冷热分层与降采样（Retention & Downsampling）等 2 个连续主题

#### 1. 冷热分层与降采样（Retention & Downsampling）

查看 1 年前或 3 年前的趋势报表通常只需要小时或日级均值，保留 3 年的每秒原始记录会带来极高存储成本。

| 存储层级 | 数据粒度 | 建议保留周期 | 存储介质 |
| :--- | :---: | :---: | :--- |
| **热层（原始数据）** | 原始采样（如 5–10 秒） | 30 天 | 高速 SSD / 主时序库 |
| **温层（一级降采样）** | 5 分钟或 15 分钟 `AVG / MIN / MAX` | 1 年 | 压缩对象/普通盘 |
| **冷层（二级汇总）** | 1 小时 / 每日统计与极值 | 3–5 年 | 低成本对象存储归档 |

```sql
-- TimescaleDB 连续聚合示例（具体 API 与参数以官方最新文档为准）
CREATE MATERIALIZED VIEW telemetry_5m
WITH (timescaledb.continuous) AS
SELECT
  time_bucket('5 minutes', ts) AS bucket,
  device_id,
  AVG(temp_c) AS avg_temp,
  MAX(temp_c) AS max_temp
FROM telemetry_raw
GROUP BY bucket, device_id;
```

**实操**：为“每 10 秒上报一次的园区三相电表”设计三层保留策略，标注电量（单调递增）与功率（瞬时值）各应使用的聚合函数。

#### 2. 反向控制闭环：异步三段式 ACK 状态机

远程控制设备绝不能在后端一调用 `MQTT Publish` 就立刻向用户返回“开灯成功”（这只代表消息发给了 Broker，不代表物理设备收到并执行了）。

##### 异步三段式控制流程

```text
[App] ──POST /cmd──► [后端服务]
├── 1. 写指令表 cmd_id=c001, status=PENDING, expires_at=now+10s
├── 2. MQTT Publish iot/dev1/cmd/switch (Retained=false, ttl_s=10)
                        ▼
[设备 dev1] 校验未过期且未重复 → 执行物理动作 → Publish iot/dev1/ack
  /c001 {"status":"APPLIED"}
                        ▼
[后端更新] PENDING ──► APPLIED (或 REJECTED+reason)
└─ 若超过 10s 无回执 → 定时扫描置为 TIMEOUT（前端提示“状态未知，请核
  查设备”）
```

**实操**：画出 `PENDING → APPLIED / REJECTED / TIMEOUT` 的状态流转图，并注明为什么 `TIMEOUT` 不能自动提示用户“操作失败且未执行”（设备可能已执行但回执丢包！）。

### 第 24 课 无安全校验 OTA 的风险与三道校验防线等 3 个连续主题

#### 1. 无安全校验 OTA 的风险与三道校验防线

通过明文 HTTP 下载未签名 `.bin` 固件直接刷入 Flash，一次 DNS/Wi-Fi 劫持即可让攻击者把整网设备刷成恶意节点或变砖。

**OTA 安全三道底线**：
1. **传输安全**：强制 **HTTPS / TLS** 下载固件，端侧校验证书防中间人替换。
2. **完整性与来源认证**：仅校验 MD5/SHA-256 哈希无法防篡改（攻击者可同步替换固件和哈希值）；必须使用 **非对称数字签名（ECDSA P-256 / Ed25519 / RSA）**，设备用预置公钥验签。
3. **防降级保护（Anti-Rollback）**：固件头包含单调递增的安全版本号（`security_version`），拒绝刷入低于当前安全基线的旧漏洞固件。

**实操**：解释为什么“把 SHA-256 放在 MQTT 指令里一起下发”在没有数字签名的前提下仍不足以抵御平台或通道篡改。

#### 2. A/B 双分区（Ping-Pong OTA）与自动回滚机制

```text
Flash: [Bootloader] | [Slot A: v1.0 (active)] | [Slot B: v1.1 (下载校验)] | [Data/NVS]
  ① 写入 B 并验签 → ② 标记 B 为待试跑 (PENDING_VERIFY) → ③ 重启进入 v1.1
  ④ 自检 (连 Wi-Fi + TLS 连 Broker + 基础传感器读数正常)
       ├── 通过 → 调用 mark_app_valid()，Slot B 转正
       └── 失败 / 崩溃 / 看门狗超时 → Bootloader 自动切回 Slot A (v1.0)
```

**关键提醒**：① `mark_app_valid()` 必须在 **业务联网与心跳确认成功之后** 调用，绝不能写在 `main()` 第一行（否则新固件哪怕网络驱动彻底崩溃也会被错误转正）；② **务必保持旧固件与新固件对 NVS 配置/数据结构的前向或向后兼容**，避免回滚后老固件读不懂新配置。

**实操**：操作顶部实验室的「OTA 灰度回滚演练」，触发“模拟异常”观察 5 阶段流转并记录自动回滚节点。

#### 3. 差分 OTA（Delta / bsdiff）：节省蜂窝流量成本

- 对于 `1.8 MB` 的物联网固件，修复几行逻辑后如果对 10 万台 4G 设备全量推送，将产生 `180 GB` 蜂窝流量与漫长下载等待。 **差分升级（如 `bsdiff` / `mender-delta`）** 只计算旧版本 `vX` 到目标版本 `vY` 的差异补丁（通常仅几十至百余 KB），端侧结合当前分区数据流式还原并验签后写入备分区。

**工程约束**：
- 云端必须严格维护 **`source_version -> target_version` 精确基线包矩阵**，且在升级请求里核验端侧上报的旧包哈希。
- 若遇到未预生成补丁的小众老版本，自动平滑 **降级为全量包升级**，避免卡死。

**实操**：粗算某 4G Cat.1 产品（5 万台、全量 `2 MB`、差分包平均 `120 KB`）每次版本迭代可节省的流量比例与 GB 数。

### 第 25 课 灰度发布纪律：0.1% → 1% → 10% → 50% → 100%等 4 个连续主题

#### 1. 灰度发布纪律：0.1% → 1% → 10% → 50% → 100%

禁止在周五晚间或无人值守时段直接向全量设备推送固件。标准灰度阶梯：

| 批次 | 比例 | 最短观察期 | 核心观测指标 |
| :---: | :---: | :---: | :--- |
| 第 1 批 | 内部样机 / `0.1%` | 6–24 小时 | 升级成功率、启动自检、日志异常 |
| 第 2 批 | `1%` | 24 小时 | 24h 重启率、内存水位、功耗曲线、离线率 |
| 第 3 批 | `10%` | 24–48 小时 | 跨运营商/弱网地域兼容性、业务指标 |
| 第 4 批 | `50%` → `100%` | 各 24 小时 | 全网稳定性与售后反馈 |

**自动熔断红线示例**：升级失败或回滚率 `> 2%`、目标批次异常重启率较基线翻 `2–3 倍`、离线率异常升高 `> 1%`，任务立刻自动暂停并告警值班工程师。

**实操**：补充一条“电池供电设备”在灰度观察期必须额外盯住的指标（如 24 小时平均电量掉速）。

#### 2. 断电恢复与低电量拦截

OTA 擦写 Flash 期间断电或低电量关机是导致返修的主要诱因。三项硬防线：
1. **电量与供电预检**：设备端收到升级任务先查供电状态——电池供电且电量 `< 30%`（或异常高温/正在执行高危作业如加热、杀菌）时，拒绝开刷并返回 `DEFERRED` 原因。
2. **断点续传**：利用 HTTP `Range` 请求头分片下载，弱网闪断无需从 0 字节反复重拉消耗流量。
3. **保护引导区**：正常业务 OTA 绝不在线擦写 `Bootloader` 分区。

**实操**：编写一段给手机 App 用户展示的友好固件升级前置提示文案（含保持通电、勿断网与预估时长）。

#### 3. 签名私钥托管与 HSM/KMS 隔离

固件签名私钥一旦泄露，攻击者就能签发任意受全网设备信任的恶意固件。

**密钥全生命周期纪律**：
- **零入库**：禁止将 `ota_private.pem`、CA 私钥、数据库密码、云 AK/SK 提交进 Git 仓库或明文放进开发机桌面/CI 公开变量。
- **隔离托管**：使用云 KMS、HSM（硬件安全模块）或断网离线签名机执行固件签名；CI 流水线只拥有“提交待签哈希并取回签名”的受限调用权。
- **密钥轮换预留**：生产固件预置“主公钥 + 备用公钥哈希”，为未来主密钥到期或应急吊销留出合法升级窗口。

**实操**：列出 4 类绝对禁止提交进版本控制仓库的 IoT 平台敏感文件。

#### 4. 全链路压测方法论

压测必须在 **与生产隔离的独立压测集群** 进行（严禁从个人笔记本压打公网或第三方线上环境）。

##### 压测步骤与 Linux 内核调优清单

1. **阶梯加压**：`1k → 10k → 50k → 100k` 逐步建立长连接并保持稳态心跳与上报。
2. **风暴注入**：模拟 `30%` 连接瞬时断开后在退避窗口内重连，观察 LB/EMQX CPU 尖峰与恢复时长。
3. **内核资源排查**：连接上万前核查并按官方压测指南调优 `ulimit -n`（文件描述符上限）、`fs.file-max`、`net.core.somaxconn` 与压测机本地临时端口范围 `net.ipv4.ip_local_port_range`（单 IP 出口端口约 6 万，高并发压测机常需多网卡/多 IP）。

```bash
# 查看当前进程文件描述符上限与系统句柄数
ulimit -n
sysctl fs.file-max net.core.somaxconn net.ipv4.ip_local_port_range
```

**实操**：解释为什么压测 10 万长连接时，单台只有 1 个内网 IP 的压测机即使内存够用也无法向同一 `IP:8883` 发起 10 万个并发 TCP 连接。

##### Lv1｜零基础最小版（10 分钟跑通）

做什么：压测前先做 Python 3.12+ 容量预检，算清客户端临时端口、连接速率和重连风暴预算，避免一上来就把压测机自己的端口打满。

1. 建文件并确认版本：
```powershell
mkdir mqtt-load-check
cd mqtt-load-check
python --version
```

2. 保存 `soak_budget.py`：
```python
from dataclasses import dataclass
import math


@dataclass
class LoadPlan:
    connections: int
    source_ips: int
    port_range: int = 28000
    ramp_seconds: int = 300
    reconnect_ratio: float = 0.30
    backoff_seconds: int = 8


def evaluate(plan: LoadPlan) -> dict:
    # 每个源 IP 可用临时端口有限，连接数必须分散到多网卡或多 IP
    ports_per_ip = math.ceil(plan.connections / plan.source_ips)
    connect_rate = math.ceil(plan.connections / plan.ramp_seconds)
    # 风暴期每秒重连量，避免把 Broker 的 accept 队列瞬间压垮
    storm_rate = math.ceil(
        plan.connections * plan.reconnect_ratio / plan.backoff_seconds
    )
    # 预留15%端口给健康检查和控制连接
    usable_ports = int(plan.port_range * 0.85)
    ok = ports_per_ip <= usable_ports and storm_rate <= plan.connections / 10
    return {
        "ports_per_ip": ports_per_ip,
        "connect_rate": connect_rate,
        "storm_rate": storm_rate,
        "verdict": "PASS" if ok else "FAIL",
    }


plan = LoadPlan(connections=50000, source_ips=3, ramp_seconds=300)
result = evaluate(plan)
print(
    f"ports_per_ip={result['ports_per_ip']} "
    f"connect_rate={result['connect_rate']}/s "
    f"storm_rate={result['storm_rate']}/s {result['verdict']}"
)
```

3. 运行：
```powershell
python soak_budget.py
```

预期输出：`ports_per_ip=16667 connect_rate=167/s storm_rate=1875/s PASS`。端口按 85% 可用率校验，3 个源 IP 各需约 1.67 万个端口，未超过单 IP 可用范围。

故意改错：把 `source_ips` 改成 `1`，结果变成 `ports_per_ip=50000` 并输出 `FAIL`。这不是内存不足，而是单个源 IP 的临时端口和四元组耗尽；修法是增加源 IP/网卡、扩大端口范围或降低并发，而不是把 `usable_ports` 改成无穷大。

##### Lv2｜进阶升级（正规大厂分层结构）

```text
mqtt-load-lab/
├── scenarios/     # 阶梯加压、断连风暴与稳态场景
├── generators/    # 多进程、多源 IP 的 MQTT 发生器
├── broker/        # 独立压测 Broker 与集群参数
├── metrics/       # 连接数、P95 延迟与资源采集
├── assertions/    # SLO 阈值与自动中止条件
├── reports/       # 基线、瓶颈定位与复测记录
└── deploy/        # 隔离网段、端口规划与清理脚本
```

分层职责：`generators` 只发压，`broker` 与生产完全隔离，`metrics` 单独采集；任何场景都必须先写中止阈值，再允许启动。

关键增量：瞬断后重连使用带随机抖动的指数退避，鉴权失败不进入重连风暴，避免一台设备配置错就把 Broker 打满。

```python
import random


def retry_allowed(connack_code: int) -> bool:
    # 鉴权或协议不允许时直接停，反复重连只会放大故障
    if connack_code in (4, 5):
        return False
    # 网络不可用、服务繁忙等瞬态错误允许退避重试
    return connack_code in (0, 3, 136)


def next_delay(attempt: int, base_s: float, cap_s: float) -> float:
    # 指数退避封顶后加入全抖动，打散同一批设备的重连时刻
    ceiling = min(cap_s, base_s * (2 ** max(0, attempt - 1)))
    return round(random.uniform(0.0, ceiling), 2)


print([retry_allowed(code) for code in (3, 4, 5, 136)])
print([next_delay(n, 0.5, 20.0) for n in (1, 3, 8)])
```

预期输出：`[True, False, False, True]`，以及 3 个均不超过 20.0 秒、随尝试次数增大上限的随机延迟。把 `retry_allowed` 对 4 和 5 返回 `True`，压测中就会看到连接数激增而在线数不涨。

##### Lv3｜准上线加固（Production Readiness Gate）

- 环境隔离：压测只打独立测试集群，使用单独域名、证书和账号；禁止从笔记本或测试脚本压打生产、第三方或公网 `8883`。
- 资源与网络：多源 IP/网卡解决临时端口瓶颈，核查 `ulimit -n`、`fs.file-max`、`somaxconn` 与端口范围；压测机、Broker、监控网段隔离并保留回滚快照。
- 身份与密钥：压测账号权限最小化，口令/证书放环境变量或临时密钥库，报告与日志不得输出真实凭据或设备证书私钥。
- 观测与中止：采集连接成功率、断连率、P95/P99 延迟、CPU、内存、文件句柄和磁盘；达到错误率或资源阈值自动止损，禁止继续加码。
- 场景覆盖：分别跑阶梯升压、稳态保活、30% 瞬断风暴和证书过期故障；记录恢复时间，不能只报“最大连接数”。
- 清理与复盘：压测结束回收连接、证书和容器，保留脱敏报告与 Broker 参数 diff；容量结论必须带硬件规格、版本和测试日期。

可测验收：① 5 万连接阶梯升压期间错误率低于 0.1% 且无端口耗尽；② 注入 30% 瞬断后 Broker 在预设恢复时间内回到稳态，无重连风暴。
简历写法：设计 5 万 MQTT 连接压测方案，覆盖 30% 瞬断风暴，定位端口与重连瓶颈后把恢复时间压到 45 秒内、错误率控制在 0.1% 以下。

### 第 26 课 跨网/弱网与离线缓存补传（Store-and-Forward）等 3 个连续主题

#### 1. 跨网/弱网与离线缓存补传（Store-and-Forward）

电梯、隧道、地下室与乡村偏远网关会频繁发生断网。端侧需采用 **持久化环形缓存 + 限速补传**，同时严格区分两类数据：
- **历史遥测（允许滞后）**：带原始采样时间戳 `ts` 写盘，连网后按 `FIFO`（或最新优先）**限速补传**，入库时按原采样时间落盘而不覆盖当前最新状态。
- **实时控制指令（时效敏感）**：超过 `ttl_s` 的过期开关指令必须丢弃作废，绝不在网络恢复后批量补执行。

**实操**：说明为什么后端看板收到一条 `ts` 为 3 小时前的补传温度数据时，应把它补进历史曲线而不是覆盖顶部“当前温度”卡片。

#### 2. 一次经典 IoT 线上故障复盘模板

复盘的目标是把单次故障转化为自动化防线，而非追责个人。标准 **复盘 5 问**：
1. **影响面**：多少设备离线、持续多久、有无数据丢失或误控制？
2. **根因链条**：直接触发点（如 TLS 证书过期、重连风暴、OTA 缺回调）与深层机制缺陷是什么？
3. **告警盲区**：为什么提前 30 天或故障前 2 分钟没有响起告警？
4. **止血步骤**：当时执行了什么最快恢复动作（回滚/熔断/切流/扩容）？
5. **固化防线**：把哪些检查写进自动化（如证书到期前 `60/30/7 天` 强告警、CI 增加 OTA 自检门禁）？

**实操**：演练场景“清晨 8:00 全网 3 万台设备在 2 分钟内集体离线”，写出前 5 分钟最先排查的 3 项指标/组件。

#### 3. IoT 后端/平台架构师 6 大高频答辩题

1. **高并发接入**：从零设计支撑 **10 万台在线设备** 的接入、消息路由与时序存储架构（含 LB、EMQX、共享订阅、批量写与降采样）。
2. **安全与吊销**：如何实现 **一机一密 / 一型一密** 并在单台硬件失窃泄露后秒级吊销而不影响其余设备？
3. **可靠控端**：手机远程控制开关如何保障 **不重复、不丢失、不因断电重启误开**（`Retained=false` + TTL + `cmd_id` 幂等 + 异步三段式 ACK）？
4. **安全升级**：如何设计 **弱网/断电可恢复且省流量** 的签名差分 OTA 与灰度熔断机制？
5. **故障排查**：海量设备出现 **周期性集体掉线** 应按什么顺序定位（`0x8E` 互踢、证书有效期、Keepalive、LB 空闲超时、GC/内存）？
6. **架构权衡**：自建 EMQX + 时序库 vs 购买公有云 IoT 套件的成本、合规与锁定取舍。

**实操**：选取第 1 题和第 4 题，用白板或 Markdown 独立画出完整数据流与 3 个核心容错边界。

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：14 种 MQTT 控制报文与常见 MQTT 5.0 Reason Code 速查

| 包类型值 | 名称 | 方向 | 作用 |
| :---: | :--- | :---: | :--- |
| `1 / 2` | `CONNECT / CONNACK` | C↔S | 建连协商与结果确认 |
| `3` | `PUBLISH` | 双向 | 投递应用消息（唯一携带 DUP/QoS/RETAIN） |
| `4` | `PUBACK` | 双向 | QoS 1 送达确认 |
| `5 / 6 / 7` | `PUBREC / PUBREL / PUBCOMP` | 双向 | QoS 2 四步握手后三阶段 |
| `8 / 9` | `SUBSCRIBE / SUBACK` | C↔S | 订阅过滤与授权 QoS 返回 |
| `10 / 11` | `UNSUBSCRIBE / UNSUBACK` | C↔S | 取消订阅确认 |
| `12 / 13` | `PINGREQ / PINGRESP` | C↔S | 心跳保活 |
| `14` | `DISCONNECT` | 双向 | 优雅断开（默认不触发 LWT） |

| Reason Code | 名称 | 常见场景 |
| :---: | :--- | :--- |
| `0x00` | Success | 连接/订阅/发布成功 |
| `0x86` | Bad User Name or Password | 账密不匹配 |
| `0x87` | Not authorized | ACL 拒绝读写该 Topic |
| `0x8E` | Session taken over | 相同 `client_id` 被另一端顶掉 |
| `0x95` | Packet too large | 超过 `Maximum Packet Size` |
| `0x97` | Quota exceeded | 触发消息/连接速率限流 |
| `0x99` | Payload format invalid | 不符合声明的 UTF-8 格式指标 |

#### 附录 B：生产安全上线基线检查表

- [ ] 关闭匿名访问（`allow_anonymous false`），ACL 默认全拒绝。
- [ ] 生产仅开放 TLS `8883` / WSS `8084`，严禁禁用证书校验。
- [ ] 一机一密（唯一 `client_id` + 独立口令/客户端证书），密钥零硬编码入库。
- [ ] 所有 `cmd/*` 强设 `retain=false` + `Message Expiry` TTL + `cmd_id` 幂等去重。
- [ ] 普通设备禁止订阅 `#`、`+` 与 `$SYS/#`。
- [ ] 后端多副本启用 `$share/{group}/...` 防止重复入库。
- [ ] 重连实现指数退避 + 随机抖动，订阅逻辑位于 `on_connect`。
- [ ] ESP32 等设备在 TLS 建连前已完成 NTP 时间同步。

#### 附录 C：高频工程问题 3 问速答
- **Q1：QoS 1 重复投递？** → 携带唯一 `cmd_id`，接收端有界缓存/唯一索引幂等去重。
- **Q2：防重连风暴？** → 客户端指数退避 + 随机抖动；Broker 配 `max_conn_rate`。
- **Q3：MQTT vs Kafka？** → MQTT 接海量弱网边缘长连接，Kafka 做数据中心高吞吐削峰，常串联（`EMQX → Kafka → 时序库`）。

#### R3 定向补强 · mqtt-protocol-zero-to-master-course

##### 反适用边界：什么时候不要用
- MQTT 是发布订阅，不是保证业务“只发生一次”的事务队列：QoS 2 只覆盖客户端与代理的交付步骤，业务失败或跨系统重连仍需幂等。 大文件与视频改用对象存储加短时链接；高频闭环控制不要经过公网代理。 不要用 `#` 让普通客户端接收全站敏感遥测，主题按设备与租户隔离，ACL 由代理强制。
- `retained` 适合最新状态，不适合设备密码、个人身份或带时效余额；清除 retained 也要发送空载荷。 遗嘱消息不验证设备真的故障，断电、网络抖动或客户端主动重连都可能混淆。

##### 学习方法：沿共享主题做故障实验
- 先列主题 namespace、QoS、retained 与客户端 ID，再在隔离 broker 建发布者、仪表盘和命令接收者。 假学习是只测一条消息成功到达；应让订阅者离线、重复发布同一消息、清掉会话后再连接，分别观察队列、QoS 包标识和业务幂等结果。 每次改动都说明代价：QoS 2 增加往返，会话持久化增加存储。

##### 最小实践闭环：温控遥测与确认
- 设备每十秒发布带设备号与序号的时间序列，服务端去重；命令 topic 带唯一请求 ID，设备执行后回结果，超时只查状态不盲目再按功率。 计划断网后设备本地继续安全控制，恢复时只保留合理数量的待发数据，避免积压挤爆内存。
- 完成证据包括离线十分钟后的缺口与补发策略、重复命令不执行两次、主题越权订阅被拒、服务重连后最新状态与时间戳清楚区分，以及 TLS 证书验证没有关闭。

## 工程要点与常用工具
1. **`subscribe()` 放入 `on_connect`**：避免重连后看似在线却收不到消息。
2. **TLS 前先 NTP 校时**：防嵌入式默认 1970 年时钟把有效证书判未生效。
3. **`cmd/*` 禁 Retain + 唯一 `client_id` + 扩容 `PubSubClient` 缓冲**。
4. **排查顺序**：MQTTX 看 Retain/Reason Code → Broker 日志（`0x86`/`0x87`/`0x8E`）与 `acl.conf` → Wireshark 过滤 `mqtt` → 核对时钟与证书 SAN。

> **实践口诀**：Topic 分层无前导杠 → 订阅放进 `on_connect` → `cmd` 禁留带 TTL → 一机一密走 TLS → 抓包 `mqtt` 查 Reason Code。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`MQTT`** | Message Queuing Telemetry Transport | 物联网最常用的超轻量发布/订阅协议，省电省流量 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`TCP`** | Transmission Control Protocol | 可靠传输协议：先握手、丢包重传，适合网页和文件 |
| **`WebSocket`** | WebSocket | 一次握手后双方随时互相发消息的双向长连接 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`TTL`** | Time To Live | 生存时间：网络包最多跳多少次，或缓存多久自动过期 |
| **`OTA`** | Over-The-Air Update | 空中无线升级：远程给设备推送新固件 |
| **`mTLS`** | Mutual TLS | 双向 TLS：客户端和服务器互相验证证书 |
| **`UTF-8`** | Unicode Transformation Format 8-bit | 全球通用文字编码，保存文本和代码默认选它防中文乱码 |
| **`UUID`** | Universally Unique Identifier | 随机生成的全局唯一编号，多机生成也不易撞车 |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`REST`** | Representational State Transfer | 最常见的 HTTP 接口设计风格（GET/POST/PUT/DELETE） |
| **`NAT`** | Network Address Translation | 网络地址转换：让多台设备共用一个公网 IP 上网 |

### 专项1·拓展附录
### 专项1·附录 A：核心组件与端口矩阵

| 组件 | 端口 | 职责与访问策略 |
| :--- | :---: | :--- |
| EMQX（TCP / TLS） | `1883 / 8883` | 接入层（生产禁用公网明文 `1883`，仅开 TLS `8883`） |
| EMQX WebSocket TLS | `8084` | Web / 小程序加密接入 |
| EMQX Dashboard | `18083` | 管理台（仅内网 / VPN，必改默认密码） |
| ThingsBoard HTTP / MQTT | `8080 / 1883` | 设备台账、规则链与看板（管理口禁公网直曝） |
| TDengine / TimescaleDB | `6030 / 5432` | 时序存储（仅内网微服务可达，禁公网） |

### 专项1·附录 B：生产上线前 8 条安全核查项

- [ ] 已禁用匿名登录，默认 ACL 兜底为 `deny all`
- [ ] 每台设备拥有独立凭证或证书，支持单台秒级吊销
- [ ] 所有下行 `cmd/*` 主题确认 `Retained = false` 且含过期时间（TTL）
- [ ] 服务端与设备 TLS 证书已配置 **60/30/7 天到期强告警**
- [ ] OTA 具备非对称数字签名、防降级校验、A/B 自动回滚与灰度熔断
- [ ] 固件签名私钥与数据库密码仅存于 KMS/Secrets，零入 Git 仓库
- [ ] 内部管理端口（`18083 / 5432 / 6030 / 8080`）均未暴露至公网
- [ ] 已演练断网重连风暴限流与数据库批量积压恢复

### 专项1·附录 C：MQTT 5.0 常见 Reason Code 速查

| 码值 | 含义 | 排查方向 |
| :---: | :--- | :--- |
| `0x86` | Bad user name or password | 凭证错误、签名过期或该设备已被吊销 |
| `0x87` | Not authorized | ACL 规则拒绝，检查 `${clientid}` 占位符与 Topic 拼写 |
| `0x8E` | Session taken over | 两台设备烧录了相同 `clientid` 互相踢下线 |
| `0x97` | Quota exceeded | 触发单客户端连接/消息限流或离线队列配额上限 |
| `0x99` | Payload format invalid | 开启载荷校验后上传了非约定格式报文 |

## 工程要点与常用工具（进阶补充）

### 一、3 条核心工程要点

1. **`0x8E` 互踢是常见伪装“网络差”的故障**：两台设备使用相同 `clientid` 会每秒把对方踢下线，查阅 Broker 日志原因码即可立即定位。
2. **证书到期监控要从项目第一天落地**：嵌入式设备不像浏览器可自动刷新根证书，服务端或 CA 证书过期可能导致全网失联。
3. **把灰度与 A/B 自动回滚作为发版底线**：即使仅改动少量配置或注释，也须先走小流量观察期。

### 二、常见故障复盘与排查顺序

> 高频事故：全量推送 OTA 遗漏联网回调导致批量设备回滚/返修；重复 `clientid` 触发无限互踢打满 Broker CPU；TLS 证书到期未告警导致全网断联。排查顺序：① 立即熔断暂停全部 OTA 任务；② 检查 `0x8E` 互踢与证书有效期；③ 核验 LB 限流、集群节点内存与下游时序库积压情况，再按批次恢复。

### 三、常用工具组合

- **EMQX + MQTTX**：接入层集群联调、规则引擎 SQL 与 ACL 负向测试。
- **emqtt-bench / k6**：独立集群并发连接与重连风暴压测。
- **MCUboot / ESP-IDF OTA**：非对称验签、防降级与 A/B 双分区回滚。
- **Prometheus + Grafana**：连接数、ACL 拒绝与 P99 投递延迟监控。

> **落地顺序**：一机一密 + 白名单 ACL → 共享订阅接队列 → 批量写时序分层存 → 签名灰度保回滚 → 证书到期提前响。

### 精通级毕业验收项目与交付标准（MQTT 协议零基础到精通：Topic 通配符、QoS 0/1/2、MQTT 5.0、TLS 与四端实战（26 课 + 3 附录））

- **综合实战任务**：打通「采集 → 协议上报 → 云端/本地存储 → 下行控制 → 断网重连与 OTA」最小链路。核心检验术语：`MQTT`、`TLS`、`TCP`、`WebSocket`。
- **安全与边界红线**：留存本地安全模式，防远程指令误触发高危执行器。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 断网 5 分钟恢复后不丢关键状态、不无限重连打爆服务端 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 证书/密码写死固件源码且无唯一设备身份与回滚分区 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
