# MQTT 协议零基础到精通：Topic 通配符、QoS 0/1/2、MQTT 5.0、TLS 与四端实战（26 课 + 3 附录）

> **课程衔接**：物联网端到端实战见 [物联网 IoT 全链路](../iot-internet-of-things-course/物联网IoT_全链路零基础到工程教程.html) 与 [智能硬件·UV·开关·Android 控制](../iot-smart-control-camera-uv-android-course/物联网智能硬件与Android手机控制实战_摄像头_紫外线_安全联锁与开关教程.html)；百万连接集群与差分 OTA 见 [IoT 云平台·EMQX·安全 OTA](../iot-cloud-emqx-ota-platform-course/IoT云平台_EMQX集群_ThingsBoard与安全差分OTA工程实战教程.html)。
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
[PLC / 网关]   --- TLS 8883 ----------> |  Broker (EMQX/Mosq.)  | ---> [Wireshark 排障 / $SYS 监控]
[Android App]  --- TLS 8883 ----------> |  认证 + ACL + 会话存储 |
[Web 看板]     --- WSS 8084 ----------> +-----------+-----------+
                                                    |
                                  $share/writers/iot/+/telemetry
                                                    v
                                  +-----------------+-----------------+
                                  | Python Worker 1 | Worker 2 | ...  | ---> [时序库 / Kafka / 告警]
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

## 阶段一：零基础直觉与核心模型（第 1–5 课）

### 第 1 课 `【零基础必修】` MQTT 是什么？用「报社邮局」听懂发布/订阅

HTTP 采用“客户端主动问、服务端被动答”的拉取模型，传感器与控制端直接耦合；**MQTT（Message Queuing Telemetry Transport）** 采用基于代理服务器的**发布/订阅（Pub/Sub）**解耦模型：
- **空间解耦**：ESP32 发布到 `lab/01/telemetry` 时，无需知道订阅者 IP，甚至此时可以没有订阅者。
- **时间解耦**：配合持久会话或保留消息，订阅者稍后上线仍能获得关键状态。
- **同步解耦**：发布与消费异步进行，传感器不会因后端短时抖动而阻塞采集循环。

以下离线交互实验台支持测试通配符匹配、QoS 握手过程与固定报头字节计算：

<!-- WIDGET:mqtt_protocol_lab -->

**实操验证**：在实验台第 1 个 Tab 选中「`$SYS 系统主题坑`」，对照观察为什么订阅 `#` 不会匹配 `$SYS/broker/clients/connected`。

### 第 2 课 `【零基础必修】` MQTT vs HTTP vs WebSocket：各干什么活？

| 维度 | HTTP/1.1 | WebSocket | MQTT 3.1.1 / 5.0 |
| --- | :---: | :---: | :---: |
| **最小帧/报头** | 数百字节文本头 | 2–14 字节 | **2 字节（固定报头）** |
| **传输方向** | 请求-响应为主 | 全双工长连接 | 全双工长连接 + 代理路由 |
| **原生一对多广播** | 否 | 否（需自建房间表） | **原生 Topic 树 + 通配符** |
| **离线检测与遗嘱** | 否 | 否（需自写心跳） | **原生 Keep Alive + LWT** |
| **可靠性分级** | 依赖重传/幂等 | 依赖业务 ACK | **原生 QoS 0 / 1 / 2** |
| **浏览器直连** | 原生支持 | 原生支持 | 须封装在 WebSocket（`ws/wss`）内 |
| **典型场景** | REST 接口、固件下载、图片上传 | 网页聊天、实时协作看板 | 传感器上报、远程开关、弱网长连接 |

**流量粗算对比**（每分钟上报 1 次 `{"t":25.1}`，共 10 字节 JSON）：HTTP/1.1 文本请求头通常 150–400 字节，单次上行占 160–410 字节；MQTT 长连接复用同一 TCP 会话，一次 QoS 0 `PUBLISH`（Topic 14 字节 + Payload 10 字节 + 报头 4 字节）仅约 **28 字节**，在 4G/NB-IoT 计费与电池功耗上优势明显。

### 第 3 课 `【零基础必修】` Topic 主题命名规范与 `+` / `#` 通配符铁律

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

推荐命名模板：`{tenant}/{site}/{device_type}/{device_id}/{direction}`，例如 `acme/sh01/uvbox/uv-001/telemetry`（设备上报）、`acme/sh01/uvbox/uv-001/state`（设备状态）、`acme/sh01/uvbox/uv-001/cmd/lamp`（平台下发）。

### 第 4 课 `【核心必学】` Client ID 与 Keep Alive 心跳机制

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
| 4G / NB-IoT 电池低功耗节点 | `120–300 s` | 配合 NAT 超时实测值，避免运营商静默断开会话 |
| 后端消费 Worker | `30 s` | 内网带宽充足，尽快发现进程假死 |

### 第 5 课 `【核心必学】` 用 Docker 跑通 Mosquitto + MQTTX 第一条消息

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
| 凭据保存 | 明文口令写进 `README.md` 或 Git | 仅保留示例占位符，真实口令由环境变量/秘钥管理注入 |

打开 **MQTTX**，新建连接指向 `mqtt://127.0.0.1:1883`，用 `lab_sub` 订阅 `lab/+/hello`；再另建连接用 `lab_pub` 向 `lab/01/hello` 发布 `{"msg":"hi"}`，验证消息毫秒级送达。

---

## 阶段二：核心特性深水区（第 6–11 课）

### 第 6 课 `【核心必学】` QoS 0 / 1 / 2 三级服务质量与幂等去重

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

### 第 7 课 `【核心必学】` Retained 保留消息：状态快照与控制指令红线

Broker 对每个完整 Topic **最多只存储 1 条 Retained 消息**。新订阅者一旦订阅匹配该 Topic，会立刻收到这条带有 `RETAIN=1` 标志的快照消息。

- **清除 Retained 消息**：向完全相同的 Topic 发布一条 **0 字节空载荷（`b""`）且 `retain=True`** 的消息。Broker 会删除存储槽位，后续新订阅者不再收到旧消息。
- **常见错误 vs 正确做法**：

| Topic 类型 | 错误做法 | 正确做法 | 后果对比 |
| --- | --- | --- | --- |
| `iot/dev01/state`（当前状态） | `retain=False` | `retain=True` | 新打开 App 无需干等设备下次上报，秒见当前开关态 |
| `iot/dev01/online`（在线态） | `retain=False` | `retain=True`（与 LWT 配合） | 监控页随时能看到最后已知在线/离线状态 |
| `iot/dev01/cmd/lamp`（控制指令） | `retain=True` | **`retain=False` + TTL** | 若误开 Retain，设备半夜断电重启后会再次执行旧“开灯”指令 |

### 第 8 课 `【核心必学】` LWT 遗嘱消息：设备异常掉线秒级感知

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

### 第 9 课 `【核心必学】` Clean Start / Clean Session 与持久化会话

MQTT 3.1.1 使用 `Clean Session` 布尔位；MQTT 5.0 将其拆分为两个独立控制量：**`Clean Start`（布尔）** 与 **`Session Expiry Interval`（秒）**，颗粒度更清晰。

| 配置 | 连接行为 | 断线后会话 | 典型角色 |
| --- | --- | --- | --- |
| `Clean Start=true`, `Expiry=0` | 丢弃旧会话，全新开始 | 断开即销毁 | 临时调试工具、只发遥测不接收指令的纯上报节点 |
| `Clean Start=false`, `Expiry=3600` | 恢复旧订阅与未确认队列 | 保留 1 小时，缓存离线 QoS 1/2 | 需要补收告警的移动端、偶发弱网的控制执行器 |
| `Clean Start=false`, `Expiry=0xFFFFFFFF` | 永不过期（慎用） | 永久占内存/磁盘 | 极少数严控规模的核心后端节点 |

**风险提示**：给成千上万台随机生成 `client_id` 的网页或手机设置超长 Session Expiry，会导致 Broker 离线队列堆积耗尽内存。Broker 侧应配置 `max_queued_messages` 与会话过期上限保护内存。

### 第 10 课 `【进阶精通】` MQTT 协议报文逐字节解剖（14 种控制包与 VBI 编码）

MQTT 控制包由三部分构成：**Fixed Header（固定报头，≥2 字节）→ Variable Header（可变报头，按类型）→ Payload（载荷，按类型）**。

```text
Fixed Header 第 1 字节 (PUBLISH 示例: QoS=1, DUP=0, RETAIN=1):
  bit:   7   6   5   4 |  3  |  2   1  |    0
       +---------------+-----+---------+--------+
       | Packet Type=3 | DUP |  QoS=1  | RETAIN |
       |  0   0   1  1 |  0  |  0   1  |    1   |  ==> 0x33
       +---------------+-----+---------+--------+
```

第 2 字节起为 **Remaining Length（剩余长度 = 可变报头 + 载荷字节数）**，采用 **Variable Byte Integer（VBI）变长编码**：每字节低 7 位存数值（小端序），最高位 bit7 为续接标志（`1` 表示后一字节仍属长度，`0` 表示结束）。最多 4 字节，理论单包上限 `268,435,455` 字节（约 256 MB）；生产 Broker 通常限制为 `1 MB`–`4 MB` 防大包内存攻击。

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

### 第 11 课 `【进阶精通】` 载荷设计规范：JSON vs Protobuf vs CBOR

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

## 阶段三：MQTT 3.1.1 vs MQTT 5.0 进阶（第 12–16 课）

### 第 12 课 `【核心必学】` 新项目优先 MQTT 5.0 的 5 个关键理由

MQTT 5.0 已获 EMQX、Mosquitto 2、HiveMQ、`paho-mqtt` 2.x、`MQTT.js` 5.x 广泛支持（具体版本特性以官方最新文档为准）。对比 3.1.1，核心工程增强如下：

| 特性 | MQTT 3.1.1 痛点 | MQTT 5.0 方案 |
| --- | --- | --- |
| **Reason Code** | 失败仅返回笼统码或直接断连 | `CONNACK`/`SUBACK`/`PUBACK`/`DISCONNECT` 均返回细分原因码 |
| **Message Expiry** | 离线积压的旧开灯指令照发不误 | 按秒设置消息过期时间，超期由 Broker 丢弃 |
| **Topic Alias** | 每帧重复传输几十字节长 Topic | 首帧绑定整数别名，后续帧省去完整 Topic 字符串 |
| **User Properties** | 追踪信息必须侵入业务载荷 | 报头级自定义 `key/value`（如 `trace_id`、`fw_ver`） |
| **Shared Subscriptions** | 仅部分 Broker 私有扩展 | 标准协议语法 `$share/{group}/{filter}` |

### 第 13 课 `【核心必学】` 共享订阅 `$share/{group}/{topic}` 水平扩容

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

### 第 14 课 `【进阶精通】` 消息过期、Topic Alias 与 User Properties 代码实操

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

### 第 15 课 `【进阶精通】` 请求/响应模式（Request-Response）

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

设备端处理完毕后，直接向 `msg.properties.ResponseTopic` 发布响应，并原样回传 `msg.properties.CorrelationData`，调用方据此把响应准确匹配回等待中的 Future/Promise。**安全约束**：ACL 必须锁死每个客户端只能订阅自己的 `reply/{client_id}` 前缀，防止越权偷听其他用户的响应包，设备端还应校验 `ResponseTopic` 是否合法。

### 第 16 课 `【进阶精通】` `$SYS` 系统主题监控 Broker 实时健康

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

## 阶段四：四端互通实战代码（第 17–20 课）

### 第 17 课 `【核心必学】` Python 端实战（`paho-mqtt` 2.x 生产级骨架）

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

### 第 18 课 `【核心必学】` Node.js / 浏览器 WebSocket MQTT 实战（`MQTT.js`）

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

**错误做法 vs 正确做法**：浏览器前端代码中硬编码全局管理员账户密码（可从 DevTools/打包产物 1 秒提取）属于严重越权风险；正确做法是用户登录业务后端后，由后端签发**短期过期、绑定 `user_id` ACL 前缀**的临时凭据或 JWT。

### 第 19 课 `【核心必学】` ESP32 端实战（Arduino `PubSubClient` 非阻塞重连与三大深坑）

ESP32 常用库常见三个隐蔽故障：① `PubSubClient` 默认单包缓冲 **`MQTT_MAX_PACKET_SIZE = 256`**，JSON 稍长就静默丢弃；② 回调内调用 `delay()` 会阻塞 `mqtt.loop()` 导致心跳超时断线；③ 开启 TLS 前未执行 NTP 校时，系统停留在 1970 年导致证书验证必然失败。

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

### 第 20 课 `【核心必学】` Android 端实战（Kotlin + Coroutines + 生命周期感知）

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

## 阶段五：安全加密、抓包排障与生产清单（第 21–26 课）

### 第 21 课 `【核心必学】` TLS 加密（`8883`）与双向认证（mTLS）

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

**错误做法 vs 正确做法**：在 ESP32 或 Python 中开启 TLS 后图省事写 `setInsecure()` / `ssl.CERT_NONE`，虽然加密了通道，但攻击者用任意自签假证书即可实施中间人劫持并窃取账号密码。正确做法是预置受信根 CA，并确保证书 SAN（Subject Alternative Name）与连接域名/IP 严格匹配。

### 第 22 课 `【核心必学】` Wireshark 抓包排障 MQTT（常用过滤表达式速查）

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

### 第 23 课 `【核心必学】` Mosquitto 密码文件与 ACL 最小权限配置实战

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

### 第 24 课 `【进阶精通】` 10 大经典故障与排障对照表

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

### 第 25 课 `【进阶精通】` 高可靠重连策略与重连风暴防护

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

### 第 26 课 `【精通实战】` 毕业交付：1 页 MQTT 协议说明书模板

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

## 附录

### 附录 A：14 种 MQTT 控制报文与常见 MQTT 5.0 Reason Code 速查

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

### 附录 B：生产安全上线基线检查表

- [ ] 关闭匿名访问（`allow_anonymous false`），ACL 默认全拒绝。
- [ ] 生产仅开放 TLS `8883` / WSS `8084`，严禁禁用证书校验。
- [ ] 一机一密（唯一 `client_id` + 独立口令/客户端证书），密钥零硬编码入库。
- [ ] 所有 `cmd/*` 强设 `retain=false` + `Message Expiry` TTL + `cmd_id` 幂等去重。
- [ ] 普通设备禁止订阅 `#`、`+` 与 `$SYS/#`。
- [ ] 后端多副本启用 `$share/{group}/...` 防止重复入库。
- [ ] 重连实现指数退避 + 随机抖动，订阅逻辑位于 `on_connect`。
- [ ] ESP32 等设备在 TLS 建连前已完成 NTP 时间同步。

### 附录 C：高频工程问题 3 问速答
- **Q1：QoS 1 重复投递？** → 携带唯一 `cmd_id`，接收端有界缓存/唯一索引幂等去重。
- **Q2：防重连风暴？** → 客户端指数退避 + 随机抖动；Broker 配 `max_conn_rate`。
- **Q3：MQTT vs Kafka？** → MQTT 接海量弱网边缘长连接，Kafka 做数据中心高吞吐削峰，常串联（`EMQX → Kafka → 时序库`）。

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


### 精通级毕业验收项目与交付标准（MQTT 协议零基础到精通：Topic 通配符、QoS 0/1/2、MQTT 5.0、TLS 与四端实战（26 课 + 3 附录））

- **综合实战任务**：打通「采集 → 协议上报 → 云端/本地存储 → 下行控制 → 断网重连与 OTA」最小链路。核心检验术语：`MQTT`、`TLS`、`TCP`、`WebSocket`。
- **安全与边界红线**：留存本地安全模式，防远程指令误触发高危执行器。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 断网 5 分钟恢复后不丢关键状态、不无限重连打爆服务端 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 证书/密码写死固件源码且无唯一设备身份与回滚分区 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
