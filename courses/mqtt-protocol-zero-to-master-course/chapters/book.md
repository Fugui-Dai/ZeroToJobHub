# MQTT 协议零基础到精通：Topic 通配符、QoS 0/1/2、MQTT 5.0、TLS 与四端实战（26 课 + 3 附录）

> **官方下载与权威文档直链**（适配基线：`MQTT 3.1.1 / 5.0 · Mosquitto 2.x · EMQX 5.x · paho-mqtt · MQTT.js · ESP32 · Android Kotlin` · 核验 `2026-12`）：[OASIS MQTT 5.0 官方规范](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html) · [Eclipse Mosquitto](https://mosquitto.org/) · [EMQX 官方文档](https://docs.emqx.com/) · [MQTTX 客户端官网](https://mqttx.app/)
> *安全提示：一律通过官网或可信包源获取软件；生产环境严禁匿名明文 `1883` 暴露公网，密码与私钥绝不硬编码入库。*

> **课程衔接**：想看整个物联网端到端实战请衔接 [物联网 IoT 全链路](../iot-internet-of-things-course/物联网IoT_全链路零基础到工程教程.html) 与 [智能硬件·UV·开关·Android 控制](../iot-smart-control-camera-uv-android-course/物联网智能硬件与Android手机控制实战_摄像头_紫外线_安全联锁与开关教程.html)；想做百万连接集群与差分 OTA 请直奔 [IoT 云平台·EMQX·安全 OTA](../iot-cloud-emqx-ota-platform-course/IoT云平台_EMQX集群_ThingsBoard与安全差分OTA工程实战教程.html)。

## 阶段一：零基础直觉与核心模型（第 1–5 课）

### 第 1 课 `【零基础必修】` MQTT 是什么？用「报社邮局」彻底听懂发布/订阅
如果 HTTP 像“你每次想知道天气都要亲自打电话问气象台”，那 **MQTT（Message Queuing Telemetry Transport）** 就像**报社订阅系统**：
- **Broker（代理服务器 / 邮局）**：Mosquitto 或 EMQX，负责收信和按订阅投递。
- **Publisher（发布者 / 记者）**：ESP32 传感器，只管往“报刊栏目”（Topic）发消息，**压根不用知道谁在看**！
- **Subscriber（订阅者 / 读者）**：Android 手机、网页看板、Home Assistant，提前订阅感兴趣的栏目，新消息毫秒级自动送上门！

先玩一遍下面这个 **100% 离线 MQTT 协议交互实验室**，亲手测通配符匹配、QoS 握手和固定报头字节：

<!-- WIDGET:mqtt_protocol_lab -->

**5 分钟练习**：在实验室第 1 个 Tab 点一下「`$SYS 系统主题坑`」，记住为什么订阅 `#` 却收不到系统状态。
<details>
<summary>自测：为什么 MQTT 发布者（设备）不需要知道订阅者（手机/后端）的 IP 地址？</summary>
因为所有通信都经由 Broker 中转解耦，发布者与订阅者只通过逻辑 Topic（主题）关联，彼此在时间和空间上完全解耦。
</details>
### 第 2 课 `【零基础必修】` MQTT vs HTTP vs WebSocket：各干什么活？
| 协议 | 最小报头 | 天然一对多广播 | 弱网离线/遗嘱 | 最适合 |
| --- | :---: | :---: | :---: | :--- |
| **HTTP** | 较大（文本头） | 否 | 否 | 网页/REST 接口/抓拍图片下载 |
| **WebSocket** | 2–14 字节 | 需自己写房间管理 | 需自己实现心跳 | 聊天室/浏览器双向实时看板 |
| **MQTT** | **仅 2 字节！** | **原生支持！** | **原生 QoS + LWT！** | **物联网控灯、传感器上报、百万长连接** |

**5 分钟练习**：说出为什么“发一条 `{"t":25.1}` 温度上报”用 MQTT 比用 HTTP 省电省流量十倍。
<details>
<summary>自测：MQTT 固定报头最短只有多少字节？</summary>
仅 **2 字节**（1 字节控制类型与标志 + 1 字节剩余长度），极度适合弱网与电池供电设备。
</details>
### 第 3 课 `【零基础必修】` Topic 主题命名规范与 `+` / `#` 通配符铁律
Topic 像电脑文件路径，用 `/` 分层（区分大小写，如 `home/living/temp` ≠ `Home/living/temp`）。三条铁律：
1. **`+`（单层通配符）**：只匹配**恰好一层**，如 `home/+/temp` 匹配 `home/living/temp`，但**不匹配** `home/f1/living/temp`。
2. **`#`（多层通配符）**：匹配**任意多层（含 0 层）**，但**必须单独放末尾**（`home/#/temp` 非法！）。
3. **发布端绝不能带 `+` 或 `#`**；且开头别加多余斜杠（`/home/temp` 会多出一个空层级！）。
**5 分钟练习**：用实验室第 1 个 Tab 自测 `factory/+/meter/voltage` 能不能匹配 `factory/line1/meter/voltage`。
<details>
<summary>自测：订阅 `sensor/temp` 为什么收不到设备发往 `Sensor/temp` 或 `/sensor/temp` 的消息？</summary>
MQTT Topic 严格区分大小写，且开头的 `/` 会被解析为最前面多了一个空字符串层级。
</details>
### 第 4 课 `【核心必学】` Client ID 与 Keep Alive 心跳机制
每台连上 Broker 的客户端必须有**全网唯一 `client_id`**（如 `esp32-box-01`）。如果两台板子偷懒都写 `"esp32"`，它们会像抢椅子一样每秒把对方踢下线！
**Keep Alive（保活心跳）**：比如设 `60s`，如果 60 秒内没发任何业务包，客户端自动发一个 2 字节 `PINGREQ`，Broker 回 `PINGRESP`；超过 `1.5 × Keep Alive`（90 秒）还没声响，Broker 判定设备已失联并触发遗嘱消息！
**5 分钟练习**：记下 Broker 判断设备真正掉线的等待公式：**`1.5 × Keep Alive`**。
<details>
<summary>自测：Keep Alive 设成 60 秒，设备网线突然被拔掉后 Broker 大约多久才会认定它离线？</summary>
按照 MQTT 规范通常需等待 **1.5 倍 Keep Alive（约 90 秒）** 未收到任何报文才断开并触发遗嘱消息。
</details>
### 第 5 课 `【核心必学】` 3 分钟用 Docker 跑通 Mosquitto + MQTTX 第一条消息
```yaml
services:
  mosquitto:
    image: eclipse-mosquitto:2
    container_name: mqtt-lab
    ports:
      - "127.0.0.1:1883:1883" # 仅绑本机回环，绝不暴露局域网/公网无密端口！
```
打开免费桌面工具 **MQTTX**，连 `127.0.0.1:1883`，左边窗口订阅 `lab/+/hello`，右边往 `lab/01/hello` 发 `{"msg":"hi"}`——看到秒收那一刻，你就入门 MQTT 了！
**5 分钟练习**：对比把端口写成 `1883:1883` 与 `127.0.0.1:1883:1883` 在本机实验时的安全差距。
<details>
<summary>自测：本机 Docker 调试匿名 Mosquitto 时，为什么强烈建议绑定 `127.0.0.1:1883:1883`？</summary>
防止局域网里的其他主机随意连上你的无密码调试 Broker 发垃圾消息或探测环境。
</details>
## 阶段二：核心特性深水区（第 6–11 课）

### 第 6 课 `【核心必学】` QoS 0 / 1 / 2 三级服务质量（别无脑全用 QoS 2！）
| 级别 | 语义 | 握手包数 | 常见场景 |
| :---: | :--- | :---: | :--- |
| **QoS 0** | 最多一次（发完即忘） | 1 | 高频温湿度、实时功率微抖数据 |
| **QoS 1** | 至少一次（可能重复！） | 2 | **最常用！** 告警、开关控制（配合幂等） |
| **QoS 2** | 恰好一次（四次握手） | 4 | 极少用，仅限无法容忍重复的敏感同步 |

**记住黄金结论**：最终送达质量 = **`min(发布者 QoS, 订阅者 QoS)`**！发布端用 QoS 2、订阅端用 QoS 0，拿到手也只是 QoS 0！
**5 分钟练习**：切到顶部实验室第 2 个 Tab，勾选「模拟一次 ACK 丢包」，看 QoS 1 的 `DUP=1` 重发流程。
<details>
<summary>自测：发布者发 `QoS 2`，订阅者用 `QoS 1` 订阅，消息投递到订阅者时实际按哪一级处理？</summary>
按两者的最小值 **`QoS 1`** 投递。
</details>
### 第 7 课 `【核心必学】` Retained 保留消息：新人进门先看最新黑板报
给 `home/box1/state` 发一条 **`Retained=true`** 的 `{"lamp":"OFF"}`，Broker 会把这最后一条**钉在黑板上**；一小时后你的 Android App 刚打开连上来，不用傻等设备下次上报，立刻就能拿到最新状态！
- **清空黑板的方法**：往同一个 Topic 发一条**空载荷（0 字节 `""`）且 `Retained=true`**！
- **绝对红线**：`cmd/*` 开关控制指令**绝不能开 `Retained=true`**，否则设备重启会被旧“开灯”指令偷袭！
**5 分钟练习**：区分 `state`（适合 Retained）与 `cmd/*`（绝对禁 Retained）。
<details>
<summary>自测：如何删除 Broker 上某个 Topic 已经存在的 Retained 保留消息？</summary>
向该 Topic 发布一条 **Payload 为空（0 字节）且 `Retained=true`** 的消息即可清除。
</details>
### 第 8 课 `【核心必学】` LWT 遗嘱消息：设备掉电怎么秒知？
设备连接（`CONNECT`）时提前交给邮局一封遗嘱：“万一我哪天**非正常断线**（拔电源、死机、断网），请帮我把 `online` 改成 `offline`！”。如果是正常主动调用 `DISCONNECT` 下线，遗嘱**不会**触发（所以主动优雅重启前自己先发一句 `offline`）。
**5 分钟练习**：想清楚如果设备同时设 `online` 的 LWT 为 `offline` + **`Retained=true`**，有什么好处。
<details>
<summary>自测：客户端正常调用 `disconnect()` 断开连接时，Broker 会替它发布 LWT 遗嘱消息吗？</summary>
不会！规范规定仅在客户端异常断开、心跳超时或被强制踢出等非正常断开时才触发遗嘱。
</details>
### 第 9 课 `【核心必学】` Clean Session / Clean Start 与持久化会话
- **`Clean Start = true`**：每次连上都当全新开始，不收离线期间积压消息。
- **`Clean Start = false` + `Session Expiry > 0`（MQTT 5.0）**：掉线期间 Broker 帮你替补暂存未收的 QoS 1/2 消息，重连后补发！
**避坑**：手机端切后台一般用持久化短过期（如 1 小时），千万别设永久过期把服务器内存塞爆。
**5 分钟练习**：思考“传感器上报端”和“告警接收端”哪个更需要持久化会话。
<details>
<summary>自测：MQTT 5.0 把 `Clean Session` 拆成 `Clean Start` 和 `Session Expiry Interval` 解决了什么痛点？</summary>
能精准控制离线会话保留时长（例如 1 小时后自动清理），彻底杜绝死设备幽灵会话永久占用内存。
</details>
### 第 10 课 `【进阶精通】` MQTT 协议报文逐字节解剖（14 种控制包全景）
所有 MQTT 数据包只有 3 段：**Fixed Header（固定报头）→ Variable Header（可变报头）→ Payload（载荷）**。
- 固定报头第 1 字节：高 4 位是类型（`1=CONNECT`, `3=PUBLISH`, `12=PINGREQ`），低 4 位是标志（`PUBLISH` 里藏着 `DUP / QoS / RETAIN`！）。
- 剩余长度采用 **Variable Byte Integer（变长字节编码，每字节最高位为续接位）**，小包只占 1 字节，大包最多 4 字节（单包理论上限约 256 MB，实际生产常限制在 1 MB 内防攻击）。
**5 分钟练习**：在实验室第 3 个 Tab 选 `PUBLISH` + `QoS 1` + 勾选 `RETAIN`，核对字节是不是 `0x33`（`0011 0011`）！
<details>
<summary>自测：MQTT 中如果收到第 1 个字节为 `0xC0`（二进制 `1100 0000`），它是什么报文？</summary>
高 4 位 `1100 = 12`，代表客户端发出的 **`PINGREQ`（心跳请求）**。
</details>
### 第 11 课 `【进阶精通】` 载荷设计规范：JSON vs Protobuf vs CBOR
- **JSON**：调试最爽、Human Readable、Home Assistant 原生支持——**中低频设备首选！**
- **Protobuf / CBOR**：二进制体积缩小 50%–70%，解析飞快——**4G/NB-IoT 省流量与工业高频采数首选**（记得带 `schema_ver` 版本号方便兼容升级！）。
**5 分钟练习**：给一段 `{"temp":25.3,"uv":1.2}` 估算改用紧凑键名 `{"t":25.3,"u":1.2}` 省掉多少字节。
<details>
<summary>自测：为什么在百万台 4G/NB-IoT 设备项目里常改用 Protobuf/CBOR 而不是完整长键名 JSON？</summary>
大幅减小重复字段名占用的无线字节流量与模组发包耗电，同时提升编解码吞吐。
</details>
## 阶段三：MQTT 3.1.1 vs MQTT 5.0 进阶（第 12–16 课）

### 第 12 课 `【核心必学】` 新项目为什么优先上 MQTT 5.0？
MQTT 5.0 就像给 3.1.1 装上现代 HTTP 的实用装备：向后生态已经全面成熟（EMQX、Mosquitto 2、HiveMQ、paho-mqtt 2.x、MQTT.js 5.x 均支持），**核心 5 大必用武器**：Reason Code、Message Expiry、Topic Alias、User Properties、Shared Subscriptions。
**5 分钟练习**：检查你打算用的端侧/后端库是否明确支持 `protocol=MQTTv5`。
<details>
<summary>自测：旧版 `ESP32` 极小固件只支持 MQTT 3.1.1 时，能不能连同一个 EMQX 5.x 集群？</summary>
可以。主流现代 Broker（EMQX/Mosquitto 2）均同时兼容 MQTT 3.1.1 与 5.0 客户端接入。
</details>
### 第 13 课 `【核心必学】` 共享订阅 `$share/{group}/{topic}` 实现后端水平扩容
以前起 3 个 Python 后端实例同时订阅 `iot/+/telemetry`，每条温度都会被写进数据库 **3 次**！改订阅为 **`$share/writers/iot/+/telemetry`**，Broker 自动把消息轮询分摊给 3 个实例之一，吞吐直接翻 3 倍！
**5 分钟练习**：记住 `$share/` 后面紧跟的 `writers` 是消费组名；两组不同名字仍各自都能收到全量！
<details>
<summary>自测：后端 A 组订阅 `$share/db/iot/+/data`、B 组订阅 `$share/alert/iot/+/data`，一条消息会发给谁？</summary>
会同时发给 `db` 组内的**某 1 个**实例，以及 `alert` 组内的**某 1 个**实例，互不抢单。
</details>
### 第 14 课 `【进阶精通】` 消息过期、Topic Alias 与 User Properties
- **`Message Expiry Interval`**：给开灯指令设 `15s` 过期，网络恢复太晚自动丢弃。
- **`Topic Alias`**：首次发 `iot/factory-a/floor-2/line-3/meter-99/telemetry` 顺带绑定别名 `1`，后面几万次发包只填数字 `1`！
- **`User Properties`**：无侵入塞进 `trace_id`、`fw_ver`，做全链路追踪神器。
**5 分钟练习**：想想这 3 个特性在“弱网 4G 设备”上能省什么、解决什么。
<details>
<summary>自测：`Topic Alias` 是在哪个生命周期范围内有效的？</summary>
仅在**当前这一条 TCP/MQTT 连接**生命周期内有效，重连后需重新建立映射。
</details>
### 第 15 课 `【进阶精通】` 请求/响应模式（Request-Response）
MQTT 5.0 原生支持在发布包里带上 **`Response Topic`** 与 **`Correlation Data`**——让异步 MQTT 也能优雅实现类似 HTTP 的“查一下某台设备当前配置并等回包”，不用全靠业务猜！
**5 分钟练习**：写下 `Response Topic` 设为 `reply/android-u88` 时怎么防别人偷听你的回包（ACL 限制！）。
<details>
<summary>自测：`Correlation Data` 在 MQTT 5.0 请求/响应模式中起到什么作用？</summary>
相当于请求流水号，用来把异步到达的多条响应准确对应回最初发起的那个具体请求。
</details>
### 第 16 课 `【进阶精通】` `$SYS` 系统主题监控 Broker 实时健康
Mosquitto 与 EMQX 都会定时往 `$SYS/broker/...` 发布在线客户端数、收发字节数、丢弃消息数。**安全提醒**：生产 ACL 中**禁止普通设备订阅 `$SYS/#`**，只开放给内部运维账号！
**5 分钟练习**：记住 `$SYS` 不会被顶层 `#` 捕获，须显式写 `$SYS/#`。
<details>
<summary>自测：为什么生产环境必须禁止普通 IoT 设备订阅 `$SYS/#`？</summary>
会泄露平台总连接数、内存、吞吐、版本等内部运维信息，扩大攻击者侦察情报面。
</details>
## 阶段四：四端互通实战代码（第 17–20 课）

### 第 17 课 `【核心必学】` Python 端实战（`paho-mqtt` 2.x 订阅与发布）
```python
# 安装：pip install paho-mqtt （若为 paho-mqtt 2.x 需指定 CallbackAPIVersion.VERSION2）
import json, os, time
import paho.mqtt.client as mqtt

def on_connect(client, userdata, flags, reason_code, properties):
    print("Connected:", reason_code)
    client.subscribe("lab/+/telemetry", qos=1)

def on_message(client, userdata, msg):
    print(msg.topic, msg.payload.decode("utf-8", errors="replace"))

client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="py-demo-01",
    protocol=mqtt.MQTTv5,
)
client.username_pw_set(os.environ.get("MQTT_USER", ""), os.environ.get("MQTT_PASS", ""))
client.on_connect = on_connect
client.on_message = on_message
client.connect("127.0.0.1", 1883, keepalive=60)
client.loop_start()
client.publish("lab/01/telemetry", json.dumps({"temp": 25.4, "ts": int(time.time())}), qos=1)
time.sleep(2)
client.loop_stop()
```
**5 分钟练习**：注意密码是从环境变量 `os.environ` 读取，养成零硬编码习惯！
<details>
<summary>自测：为什么 `paho-mqtt` 里在后台线程调 `loop_start()` 比忘了写 loop 循环重要？</summary>
没有网络事件循环（`loop_start()` 或 `loop_forever()`），客户端根本不会处理心跳、接收消息与 QoS 确认重发。
</details>
### 第 18 课 `【核心必学】` Node.js / 前端 WebSocket MQTT 实战（`MQTT.js`）
浏览器不能直接开原生 TCP `1883`，必须走 **MQTT over WebSocket（`ws://` 调试，`wss://` 生产！）**。
```javascript
// Node.js 或前端构建：npm install mqtt
import mqtt from "mqtt";

const client = mqtt.connect("wss://broker.example.com:8084/mqtt", {
  clientId: `web-${Math.random().toString(16).slice(2, 8)}`,
  username: "<USER>",
  password: "<PASS>", // 浏览器端切勿放管理员高权密码，使用受限短期 Token！
  protocolVersion: 5,
  reconnectPeriod: 3000,
});
client.on("connect", () => client.subscribe("lab/+/state", { qos: 1 }));
client.on("message", (topic, buf) => console.log(topic, buf.toString()));
```
**5 分钟练习**：牢记浏览器里绝不能嵌拥有全局控制权的 MQTT 管理员密码！
<details>
<summary>自测：网页前端为什么不能像 Python/ESP32 一样直连 MQTT 的 `1883/8883` TCP 端口？</summary>
浏览器沙盒出于安全限制不允许任意原始 TCP Socket，只能通过 WebSocket（`ws/wss`）承载 MQTT 协议。
</details>
### 第 19 课 `【核心必学】` ESP32 端实战（Arduino `PubSubClient` / `AsyncMqtt` 避坑）
ESP32 写 MQTT 有三个经典坑：
1. 默认 `PubSubClient` 最大单包缓冲只有 **`256` 字节**！JSON 一长就静默发不出去 → 必须调 **`mqtt.setBufferSize(1024)`**！
2. 别在 `onMessage` 回调里直接写 `delay(5000)` 或长耗时操作，否则阻塞心跳被踢！
3. 断线重连用 **`millis()` 非阻塞 + 指数退避**，让本地安全按钮/传感器照常工作。
**5 分钟练习**：记住 “JSON 超过 256 字节发不出去先查 `setBufferSize`”。
<details>
<summary>自测：ESP32 用 `PubSubClient` 往 MQTT 发一段 320 字节的 JSON 总是返回 `false`，最可能的原因是什么？</summary>
超过了库默认的 `256` 字节单包缓冲区上限，需显式调用 `setBufferSize()` 扩大。
</details>
### 第 20 课 `【核心必学】` Android 端实战（Kotlin + Coroutines + 生命周期感知）
Android 端推荐把 MQTT 客户端封在 `MqttRepository` 单例/服务里，通过 **`StateFlow`** 暴露连接态与消息流给 Jetpack Compose UI；**严禁在主线程（Main）阻塞调用 `connect()`**，切入后台按需断连省电或借助系统通知推送告警。更多 UI 与权限详情可衔接 [智能硬件·UV·开关·Android 控制](../iot-smart-control-camera-uv-android-course/物联网智能硬件与Android手机控制实战_摄像头_紫外线_安全联锁与开关教程.html)。
**5 分钟练习**：想清楚 Android App 从 Wi-Fi 切到 5G 时，怎么优雅监听 `ConnectivityManager` 触发重连。
<details>
<summary>自测：Android App 在主线程直接执行同步 `mqttClient.connect()` 会发生什么？</summary>
会抛出 `NetworkOnMainThreadException` 闪退或引起界面 ANR 卡死，必须放在 IO 协程或后台线程执行。
</details>
## 阶段五：安全加密、抓包排障与生产清单（第 21–26 课）

### 第 21 课 `【核心必学】` TLS 加密（`8883`）与双向认证（mTLS）
- **单向 TLS**：设备校验服务器 CA 证书（防止连上伪造的假 Broker 偷密码！）。**绝不要在生产固件里写 `setInsecure()` 跳过证书校验！**
- **双向 mTLS**：服务器也同时校验设备端独一无二的客户端证书，连密码都不用传！
**5 分钟练习**：解释为什么 “开了 TLS 但调了 `setInsecure()` 关验证” 依然怕中间人攻击。
<details>
<summary>自测：ESP32 TLS 连接报错 `certificate verify failed`，最常见的原因有哪两个？</summary>
① 固件里内置的根 CA 证书不对或过期；② **ESP32 本机时钟还没通过 NTP 对时**，停在 1970 年导致以为服务器证书“尚未生效”。
</details>
### 第 22 课 `【核心必学】` Wireshark 抓包排障 MQTT（一眼看穿握手失败！）
本机调试 `1883` 时打开 **Wireshark**，过滤框输入 **`mqtt`**（或 `tcp.port == 1883`）：
- 一眼看到 `CONNECT` 里的 Client ID、Keep Alive、Clean Start、遗嘱；
- 一眼看到 `CONNACK` 的 Reason Code（`0x00` 成功 / `0x86` 密码错 / `0x87` 无权限）；
- 抓到一堆 `PUBLISH` 却没 `PUBACK`？网络单向堵死或接收端崩了！
**5 分钟练习**：记住 Wireshark 排查 MQTT 明文测试链路的过滤表达式 `mqtt`。
<details>
<summary>自测：设备连上 `8883` TLS 端口后用 Wireshark 抓包为什么看不到里面的 Topic 和 JSON？</summary>
TLS 对 TCP 载荷进行了全加密，只能看到加密记录头；排障需在安全内网用测试端口或服务端认证日志辅助分析。
</details>
### 第 23 课 `【核心必学】` Mosquitto 密码文件与 ACL 配置实战
```text
# acl.conf 最小权限示例
user device_01
topic write iot/device_01/telemetry
topic write iot/device_01/state
topic read  iot/device_01/cmd/#

user android_app
topic read  iot/device_01/state
topic read  iot/device_01/telemetry
topic write iot/device_01/cmd/#
```
**5 分钟练习**：核对一下上面 ACL，看 `device_01` 能不能伪造发消息给 `iot/device_02/cmd/on`。
<details>
<summary>自测：在 Mosquitto 中 `mosquitto_passwd` 创建账号后，如果忘了在 `mosquitto.conf` 里加 `allow_anonymous false` 会怎样？</summary>
未登录的匿名客户端依然可能直接连接成功，密码文件形同虚设。
</details>
### 第 24 课 `【进阶精通】` 10 大经典坑与秒杀表
1. 无限掉线重连 → `client_id` 撞车互踢（`0x8E`）。
2. ESP32 发长 JSON 失败 → `PubSubClient` 默认 256B 上限。
3. 重启后半夜自动开灯 → `cmd/*` 误开了 `Retained=true`。
4. TLS 永远握手失败 → 忘记 NTP 授时停在 1970 年！
5. 订阅 `#` 收不到系统信息 → `$SYS` 必须显式订阅。
6. 后端入库翻倍 → 多副本没开 `$share/` 共享订阅。
7. 电池节点很快没电 → Keep Alive 过短或 QoS 2 握手太重。
8. 忘记清旧保留消息 → 发 0 字节 `Retained=true` 清空。
9. 浏览器连不上 1883 → 浏览器必须走 `ws/wss`。
10. 公网被黑客控灯 → 匿名 `1883` 裸奔公网！

**5 分钟练习**：从这 10 条里挑出 3 条你最容易踩的，写到便签或 README 避坑栏里。
<details>
<summary>自测：ESP32 开启 TLS 校验连接云端 MQTT，为什么必须先跑成功 NTP 对时？</summary>
X.509 证书包含有效起止日期，刚上电时钟归零在 1970 年会被判定证书“不在有效期内”直接拒绝握手。
</details>
### 第 25 课 `【进阶精通】` 高可靠重连策略与限流保护
- 断线重连：**指数退避（1s → 2s → 4s → 8s…封顶 60s）+ 0~30% 随机抖动**！
- **重连成功回调 `on_connect` 里重新执行 `subscribe()`**！（如果 `Clean Start=true`，断线后 Broker 会丢掉你之前的订阅关系，不重订就再也收不到消息！）
**5 分钟练习**：排查你的示例脚本里 `client.subscribe()` 是写在 `on_connect` 回调里，还是傻傻写在外面只跑一次。
<details>
<summary>自测：为什么强烈建议把 `subscribe()` 订阅调用放进 `on_connect` 回调函数内？</summary>
一旦发生网络闪断重连（尤其 Clean Start=true），只有放在连接成功回调里才能确保订阅关系被自动恢复。
</details>
### 第 26 课 `【精通实战】` 毕业检验：设计一份完整的 MQTT 协议说明书
把你自己的项目（智能台灯 / UV 监控盒 / 工厂电表）整理成 1 页规范文档：`Broker 地址与 TLS` + `账号/ACL 白名单` + `Topic 清单（方向/QoS/Retained/TTL）` + `JSON/Protobuf 示例` + `重连与遗嘱策略` + `Wireshark 抓包验收截图`。
**5 分钟练习**：用 3 行话写清任意一个设备的 `telemetry`、`state`、`cmd/*` 三条核心 Topic 契约。
<details>
<summary>自测：一份能直接交给嵌入式、后端、Android 三方并行开发的 MQTT 协议文档，最少要写清每条 Topic 的哪 5 个属性？</summary>
主题名、发布/订阅方向、QoS 级别、`Retained` 开关、载荷字段类型与含义（控制类还须含过期 TTL 与 ACK 回执）。
</details>
## 附录

### 附录 A：14 种 MQTT 控制报文速查表
| 值 | 名称 | 方向 | 简述 |
| :---: | :--- | :---: | :--- |
| `1/2` | `CONNECT / CONNACK` | C↔S | 发起连接与确认（含 Reason Code） |
| `3` | `PUBLISH` | 双向 | 承载业务消息（唯一可调 DUP/QoS/RETAIN） |
| `4` | `PUBACK` | 双向 | QoS 1 确认 |
| `5/6/7` | `PUBREC/PUBREL/PUBCOMP` | 双向 | QoS 2 四次握手后三步 |
| `8/9` | `SUBSCRIBE / SUBACK` | C↔S | 订阅过滤与授权确认 |
| `10/11` | `UNSUBSCRIBE / UNSUBACK` | C↔S | 取消订阅 |
| `12/13` | `PINGREQ / PINGRESP` | C↔S | 心跳保活 |
| `14` | `DISCONNECT` | 双向 | 优雅断开（不触发 LWT） |

### 附录 B：MQTT 安全基线 6 条
- [ ] 关闭匿名访问，默认 ACL 为 `deny all`
- [ ] 生产一律走 TLS `8883` / WSS `8084`，禁禁用证书校验
- [ ] 一机一密（唯一 `client_id` + 独立凭证/证书）
- [ ] 所有 `cmd/*` 强设 `Retained=false` + 过期 TTL + 业务幂等
- [ ] 禁用普通设备订阅 `#`、`+` 与 `$SYS/#`
- [ ] 密钥与 CA 私钥零硬编码入库

### 附录 C：高频面试 3 问速答
- **Q1：QoS 1 重复怎么办？** → 携带唯一 `cmd_id` / `msg_id`，接收端短期缓存去重实现幂等。
- **Q2：怎么防 MQTT 重连风暴？** → 指数退避 + 随机抖动 + Broker 连接速率限流。
- **Q3：MQTT 和 Kafka 有啥区别？** → MQTT 擅长“海量弱网边缘长连接终端接入”；Kafka 擅长“数据中心内高吞吐持久化流削峰”，生产常**串联使用（EMQX → Kafka → 时序库）**！

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. **`subscribe()` 永远写进 `on_connect` 回调**，否则闪断重连后“看似在线其实聋了”能让你熬夜找三天！
2. **ESP32 上 TLS 必先 NTP 授时**，否则 1970 年系统时间直接把好证书判成过期。
3. **`cmd/*` 禁 `Retained=true` + 唯一 `client_id` + 调大 `PubSubClient` 缓冲**，能避开新手 70% 的坑。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：设备疯狂连上就断（撞 `client_id`）；发大 JSON 静默失败（256B 缓冲）；断电复电半夜误开灯（`Retained=true`）。救火顺序：① MQTTX 连上去看状态与保留消息；② 查 Broker 日志 Reason Code（`0x8E`/`0x87`/`0x86`）；③ Wireshark 过滤 `mqtt` 看明文握手；④ 核对系统时钟与 ACL。

### 三、随身工具箱与老手组合口诀
- **MQTTX**：可视化调试、查看 `Retained` 与快速模拟多设备
- **Wireshark**：抓包过滤 `mqtt` 秒断握手真凶
- **Mosquitto / EMQX**：本地轻量测试 + 生产高并发集群

> **组合用法口诀**：Topic 分层无前导杠 → 订阅放进 `on_connect` → `cmd` 禁留保活有度 → 一机一密走 TLS → 抓包 `mqtt` 一眼破案！
