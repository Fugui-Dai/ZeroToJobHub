# WebSocket 实时双向通信：从零基础、RFC 6455 协议帧到安全防御与高并发集群精通（26 课 + 3 附录）


> **安全与合规边界**：所有握手、分帧、抓包、压测和故障演练仅可针对自有或明确授权的环境；不得用于攻击、劫持、绕过鉴权或干扰他人服务。示例中的密钥、Cookie、Token 和用户载荷不得直接写入日志；生产环境使用 `wss://`、严格 Origin 白名单、服务端鉴权与最小权限。协议细节以 RFC 6455、RFC 7692、RFC 8441/9220 原文为准。

## 阶段一：零基础破冰——为什么需要 WebSocket？（第 1–5 课）

### 第 1 课 `【零基础必修】` 从“不断问快递到了没”看懂实时通信

- 假设你在家等一件重要快递。 第一种做法是每隔三分钟跑到门口看一眼，再打电话问驿站“到了没”；答案通常只有“到了”或“还没到”。 这就是**短轮询**：客户端按固定周期重复发 HTTP 请求。 它最简单，每个请求都像一次独立办事，代理和缓存也熟悉；代价是大量空请求、延迟受轮询间隔限制，问得太快又浪费服务器和电量。
- 适合通知频率不高、能容忍几分钟延迟、或必须兼容老旧基础设施的后台任务。

- 第二种做法是打电话后不马上挂，让驿站客服在“有件”或“暂时没有”时再回复。 这就是**长轮询**：客户端发一个请求，服务器先挂起；有新事件就返回，客户端收到后再发起下一次请求。
- 它比短轮询少了很多空转，普通 HTTP 也能承载；但每次消息后都要重新建请求，服务端要管理大量等待连接，顺序、连接中断与代理超时也更难处理，适合事件稀疏又要兼容 HTTP 的场景。

- 第三种像订阅一条单向广播：电站持续把“车辆已发出、正在派送、已签收”推给你，你不能顺着同一条广播向司机插话。 这就是**Server-Sent Events，SSE**。 它基于普通 HTTP 响应流，天然适合服务器向浏览器持续发送文本事件，浏览器还能自动重连；但它默认是单向的。
- 像 AI 逐字生成回答这种“用户问一次、服务端连续返回 token”的场景，SSE 往往比 WebSocket 更简单、更容易经过代理和排查。

- 第四种是双方同时通话：你报地址，司机确认路线，司机说“到楼下了”，你回复“马上下来”，任何一方都能主动发消息，而且一条连接保持很久。 这就是 **WebSocket 全双工**。
- 它先通过 HTTP/1.1 Upgrade 或 HTTP/2/3 Extended CONNECT 建立连接，之后在同一个持久连接里双向发送文本或二进制帧。

聊天、协同编辑光标、多人游戏状态、行情推送和在线设备控制都可能受益；但连接状态、心跳、重连、鉴权、消息重复和背压也全部变成你的工程责任。

- 四种模式没有“谁更高级”的排名，只有业务往返方向、实时性、兼容性与运维成本是否匹配。 若你只是每十秒读取一次排行榜，普通 HTTP 可能最稳；若只是服务器向网页流式输出文字，先考虑 SSE；只有双方都频繁主动发消息且传统请求开销明显时，WebSocket 才更合身。
- 协议选型的正确问题不是“能不能用新技术”，而是“消息是谁发起、需要多快、失败怎么办、团队能否维护”。

> **主流开发工具 / IDE**：推荐使用 **VS Code（Remote-SSH / YAML / Docker / Git 扩展）** 或 **JetBrains 系列 IDE**，**勿用系统记事本编写代码与配置**。
### 第 2 课 `【零基础必修】` 选型矩阵：什么时候别用 WebSocket？
**一句话：选择实时通信方式前，先把需求写成四句话：客户端是否持续主动发消息。**

- 服务端是否持续主动推送？ 消息必须严格有序还是可丢弃最新值？ 连接是否跨代理、负载均衡和移动网络？ 只要有一项要求不明确，就很容易因为“WebSocket 听起来实时”而过度设计。

- 例如 AI 聊天里最常见的模式是用户发送一次问题，服务端连续流回若干文本片段，浏览器不需要在生成途中不断上行。 此时 SSE 复用 HTTP、自动重连、文本事件清晰，通常比自建 WebSocket 信封更省维护。

- 部分需求不需要长连接。 保存订单、上传图片、修改资料是一次请求一次结果，REST（按资源路径操作的常见接口风格） 风格更清楚；服务器内部服务间需要强类型流式 RPC、双向流或跨语言契约时，gRPC（高性能内部服务远程调用协议） 更合适，浏览器环境则要评估 gRPC-Web 与代理支持。
- 音视频会议若需要低延迟媒体流、抖动缓冲、拥塞控制与数据通道，WebRTC 是专门方案，WebSocket 更适合传递信令而不是承载全部音视频。 不要把 WebSocket 当成通用传输胶水。

| 方案 | 典型通信方向 | 最适合 | 主要代价与“别用”信号 |
| :--- | :--- | :--- | :--- |
| REST / HTTP | 请求—响应 | 查询、提交、上传、低频刷新 | 高频双向消息会产生大量请求与延迟；别硬做实时聊天 |
| SSE | 服务端 → 客户端单向 | 通知、日志流、AI 逐字输出、状态看板 | 客户端频繁上行仍需另开请求；别把上行密钥或隐私塞进查询参数 |
| WebSocket | 双向、持久、文本或二进制 | 聊天、协同、状态同步、双向控制 | 要自己维护心跳、重连、鉴权、去重、背压；单次短请求别用 |
| WebRTC | 点对点音视频与数据通道 | 会议、语音、低延迟媒体、P2P DataChannel | 信令、NAT（内网多设备共用公网 IP 转换） 穿透、回退、监控复杂；普通文本通知别用 |
| gRPC / gRPC-Web | 强类型 RPC、流式服务调用 | 内部微服务、契约优先、多语言流式接口 | 浏览器需兼容层，公网代理和调试成本更高；简单 UI 推送未必划算 |

- 还要看组织能力。 WebSocket 把“请求失败重试一次”变成长期运行的状态机：网络会切换，移动设备会休眠，代理会按空闲时间断开，旧连接可能与新连接并存，部署新版本时需要优雅排空。
- 如果业务只有每天几百条通知，使用 SSE 或低频轮询更可靠；如果团队已有成熟网关、统一鉴权和可观测性，WebSocket 的额外成本才更容易被控制。

先学 REST 的幂等和缓存，再理解长连接，是更稳的成长路线。可继续阅读站内[现代API架构与跨语言通信_REST_gRPC_GraphQL_WebSocket教程](../api-grpc-graphql-course/现代API架构与跨语言通信_REST_gRPC_GraphQL_WebSocket教程.html)，比较不同 API 形态的契约与边界。

最终决策可按三步落地：第一，画消息时序，标出谁在何时说话；第二，写明可接受延迟、单条大小、是否可丢、是否需要顺序与离线补偿；第三，先用最简方案做小样，测真实请求量、流量和故障表现。能用 SSE 或 REST 达标的方案，不必为了“双向”二字承担整套长连接工程。
### 第 3 课 `【零基础必修】` ws:// vs wss:// 与 URL 结构
**一句话：ws:// vs wss:// 与 URL 结构。**

- WebSocket URL 看起来像 `ws://example.com:8080/chat/rooms/42?lang=zh`。
- `ws:` 是明文 WebSocket，传输路径上的路由器、代理和同网段攻击者理论上可能看到或篡改内容；`wss:` 是在 TLS 加密通道上运行 WebSocket，浏览器访问 HTTPS 页面时通常只允许连接 `wss://`，明文连接还会触发混合内容拦截。

生产环境的鉴权 Cookie、消息内容、短期票据与用户身份都必须穿过 TLS，因此默认答案应是 `wss://`，并优先使用受维护的 TLS 1.2/1.3 配置，新部署以 TLS 1.3 为目标。

- URL 要拆成协议、主机、端口、路径与查询五部分。 协议决定是否加密；主机与端口决定 DNS、证书和网关入口；路径 `/rooms/42` 常被反向代理、鉴权和路由规则使用；查询参数可能进入访问日志、监控与浏览器历史。
- 路径可以携带不敏感的资源定位，但**不要把长期 JWT（自带签名的电子通行证令牌）、Session Cookie、手机号或一次性密码拼成 `?token=...`**，因为它极容易落盘到 Nginx access log、APM、代理链路和报错截图。
- 短期票据也必须以 HTTPS 请求头或子协议等方式谨慎传输，并在服务端校验一次性、过期时间和绑定用户。

- TLS 解决的是传输机密性、完整性和服务器身份认证，不等于应用层已经安全。 建立加密连接后，服务端仍要校验 Origin、认证主体、房间权限、消息大小和速率；证书有效也不代表对方可以访问所有房间。
- 反向代理必须正确转发 Upgrade、Connection 和客户端真实信息，同时只信任自己配置的代理链，不能无条件相信任意 `X-Forwarded-For` 做限流或鉴权。

高并发连接会占用文件描述符、内存与内核缓冲区，TLS 握手还消耗 CPU，容量规划必须同时考虑连接数与消息吞吐，而不只是“同时在线人数”。

- 一个安全 URL 可以设计为 `wss://api.example.com/ws/v1?tenant=acme`，其中 `tenant` 只是公开路由提示，真正的用户和权限仍从服务端认证上下文得出。 连接建立后应立刻发送版本化欢迎消息或要求客户端完成会话初始化；超过规定秒数未完成认证就关闭。
- 证书轮换、域名与移动端网络切换可能造成整批断线，客户端要配合指数退避重连。

若想深入了解 TCP、TLS 与代理排障，可衔接[高并发网络编程与服务端IO深入_TCP_TLS_HTTP3_epoll_Netty教程](../high-concurrency-net-io-course/高并发网络编程与服务端IO深入_TCP_TLS_HTTP3_epoll_Netty教程.html)；本节只要求牢记：生产默认 `wss://`，敏感凭证绝不放 URL。
### 第 4 课 `【零基础必修】` 浏览器原生 4 大事件 10 行写通第一个聊天回声

浏览器内置 `WebSocket` API，不需要先安装库。它提供 `open`、`message`、`error`、`close` 四个主要事件：连接升级成功后触发 `open`；收到完整消息时触发 `message`；连接层面发生错误时可能触发 `error`；无论正常关闭还是异常断开都会触发 `close`。

注意 `error` 通常不会告诉你足够原因，也不能保证随后不触发 `close`，所以生产代码应把状态清理和重连统一放在 `close` 或明确的状态机中，避免错误事件里重复发起连接。

- 连接对象还有 `readyState`：`0` 是 `CONNECTING`，正在握手；`1` 是 `OPEN`，可以发送；`2` 是 `CLOSING`，正在关闭；`3` 是 `CLOSED`，已经关闭。 调用 `send()` 前必须检查状态，连接尚未打开或已经关闭时直接发送会抛异常。
- 一个连接一次只能处于一个状态，不能用“刚才好像连上了”的记忆代替 `readyState`。

浏览器也不允许你自定义握手请求体或任意伪造 Cookie、Origin；需要认证时通常依赖同站安全 Cookie、短期票据初始化消息或认证网关。

下面的例子连接本机 Echo 服务，打开后发送一条文本，收到后打印，并在关闭时清理事件引用。将它保存在本地学习目录，配合附录 C 的 Node 服务或你自己的实验服务运行：

```javascript
// 仅连接自己的本机实验服务，不要在生产代码硬编码真实令牌
const ws = new WebSocket("ws://localhost:8080/echo");

ws.addEventListener("open", () => {
  console.log("连接已打开");
  ws.send(JSON.stringify({ type: "hello", text: "你好 WebSocket" }));
});

ws.addEventListener("message", (event) => {
  console.log("收到消息", event.data); // 文本默认为 string，二进制取决于 binaryType
});

ws.addEventListener("error", () => {
  console.warn("连接发生错误，后续通常由 close 统一处理");
});

ws.addEventListener("close", (event) => {
  console.log("连接关闭", event.code, event.reason, "wasClean=", event.wasClean);
});
```


- 这段代码故意保持最小，只说明“事件驱动的长连接”是什么样。 真实业务还要处理：消息格式校验、发送队列、ACK、心跳、指数退避、页面离线、Token 更新、最大重连次数与用户主动关闭。
- 初学者最容易踩的坑是每秒递归 `new WebSocket()`，服务器重启时会把所有客户端同时打回来；另一个坑是把用户输入直接当 HTML 插入页面。

下一阶段会逐一补齐。若要补足异步、事件循环和 DOM（网页文档结构树） 安全基础，可阅读[现代JavaScript核心编程_ES6_异步_DOM_事件循环教程](../javascript-core-course/现代JavaScript核心编程_ES6_异步_DOM_事件循环教程.html)。

### 第 5 课 `【零基础必修】` 用 DevTools Network 的 WS 面板读懂连接与收发帧
**一句话：用 DevTools Network 的 WS 面板读懂连接与收发帧。**

- 打开浏览器开发者工具的 Network（网络）面板并筛选 `WS`，刷新页面或点击“重新连接”，应该能看到一条类型为 `websocket` 的连接。 点开后可看到请求 URL、状态码 `101 Switching Protocols`、请求头与响应头。
- `101` 不是普通接口返回的 JSON 成功码，它表示服务器接受了协议升级：原来那条 HTTP 连接从此不再按 HTTP 请求响应循环工作，而是切换为 WebSocket 消息传输。

若看到 `200`、`403`、`404`、`502` 或一直 Pending，说明握手尚未成功，不能到消息面板里找业务错误。

- 重点核对四个握手头：客户端有 `Upgrade: websocket`、`Connection: Upgrade`、`Sec-WebSocket-Version: 13` 和随机的 `Sec-WebSocket-Key`；服务端响应 `Upgrade: websocket`、`Connection: Upgrade`，以及根据 Key 与固定 GUID 计算出的 `Sec-WebSocket-Accept`。

如果响应头缺少 Upgrade、代理加了压缩或认证跳转，浏览器会拒绝升级。状态码 `401/403` 多与认证、Origin 或路由有关；`502/504` 要看网关和后端是否正确转发 Upgrade；经过 HTTPS 页面却连接 `ws://`，则可能是混合内容策略拦截。

- 切换到消息列表后，绿色上行箭头通常是客户端发给服务端，红色下行箭头是服务端发给客户端，时间顺序与方向比“日志里只有一行收到”更能还原故障。 点击一帧可以查看文本或二进制内容；当分片、压缩或 TLS 存在时，面板显示的是浏览器已还原的应用层消息，不等于线上完整 RFC 6455 原始字节。
- 排查协议实现时应结合服务端日志、抓包或附录小工具；排查看不见的消息时先确认连接仍在、房间订阅正确、服务端是否因鉴权失败静默丢弃。

- 常见“突然断开”有三种：代理按一段时间内没有数据关闭（常见默认 60 秒），需要心跳与代理超时匹配；浏览器页面进入后台后被系统休眠或网络切换，旧连接成为半开连接，需要超时探测和退避重连；服务端发布或重启没有优雅排空，客户端收到 `1001` 或异常关闭。
- 不要只看 `close.code===1006` 就认定浏览器有 Bug，`1006` 只是“没有收到合规关闭帧”的本地合成原因，真正根因可能在前置代理、网络或服务端进程。 记住检查顺序：先看握手，再看连接时间线与关闭码，最后才看业务消息。
## 阶段二：入门——前端工程化与常见坑（第 6–10 课）

### 第 6 课 `【核心必学】` 消息协议设计：别裸发随意字符串
**一句话：消息协议设计：别裸发随意字符串。**

- 只发 `"hello"`、`"{"ok":1}"` 或一长串没有类型约定的文本，短期能连上，长期一定会出现版本冲突、字段缺失和无法区分“聊天消息、心跳、ACK、错误”。 WebSocket 提供的是消息边界，不是业务协议。
- 建议所有文本消息统一使用 JSON 信封，至少包含 `version`、`type`、`id`、`ts` 与 `payload`：`type` 决定处理分支，`id` 用于 ACK 和去重，`ts` 用于观测但不作为唯一可信时间，`version` 用于灰度升级。 二进制大文件另行设计帧头，不与通用控制 JSON 混在一起。

- 服务器绝不能信任客户端字段类型。 `JSON.parse` 成功后仍可能是数组、`null`、超深嵌套、巨大字符串或攻击者构造的 `__proto__`。
- 应先用轻量 Schema 校验白名单类型、必选字段、字符串长度、枚举值和额外字段，再交给业务逻辑；实际项目可用 Zod、Ajv、Pydantic 或 Go 结构体与严格解码器，但小工具与附录示例用零依赖手写校验说明顺序。

未知 `type` 应返回结构化错误而不是崩溃；重复 `id` 要根据业务去重；客户端时间 `ts` 可能与服务器差几分钟，限流与审计以服务端时间为准。

```javascript
// 最小信封校验：先检查普通对象，再验证每个字段的类型和长度
function parseEnvelope(rawText) {
  const msg = JSON.parse(rawText);
  if (!msg || typeof msg !== "object" || Array.isArray(msg)) throw new Error("not-object");
  if (msg.version !== 1) throw new Error("unsupported-version");
  if (!["chat", "ack", "ping", "pong"].includes(msg.type)) throw new Error("bad-type");
  if (typeof msg.id !== "string" || msg.id.length < 1 || msg.id.length > 64) {
    throw new Error("bad-id");
  }
  if (!Number.isSafeInteger(msg.ts) || typeof msg.payload !== "object") {
    throw new Error("bad-envelope");
  }
  return msg;
}
```

- 协议还要写清兼容规则：新增可选字段可以向后兼容；改变字段含义、删除必选字段或把 `payload` 从对象改成数组，应提升版本或提供迁移期。 ACK 要回答“服务端已经接受并持久化了哪条 `id`”，而不是只回答“WebSocket 收到了字节”。
- 对可重放事件增加递增游标或房间序号；对图片、音视频和文件使用独立二进制信封，声明魔数、版本、消息 ID、总分片和校验摘要。 协议文档越早写清楚，后面的重连、去重、回放与集群就越少靠猜。
### 第 7 课 `【核心必学】` 心跳保活与死连接检测
#### 核心内容

**一句话：“Socket 对象仍在”不代表线路另一端还活着。**

- 移动网络切换、NAT 表过期、路由器掉线、服务端机器宕机时，TCP 发送缓冲区可能暂时接受写入，双方却谁也收不到新数据，这就是“连接状态看似打开，实际链路已断开”。

- 心跳的目的不是给业务“刷活跃”，而是用可预期的小消息验证双向路径仍然可用，并在超时后主动关闭旧连接、释放资源、触发重连。

心跳间隔要小于链路上最短空闲超时，常见设计是 20 到 30 秒，但必须结合 Nginx、云负载均衡、移动网络和功耗目标实测。

- RFC 6455 有专门的 Ping（Opcode `0x9`）与 Pong（`0xA`）控制帧。 服务端可以定期发送 Ping，合规客户端会自动回复带相同载荷的 Pong；协议栈通常不把这些控制帧暴露给浏览器 JavaScript，所以浏览器侧不能自己发送标准 Ping 帧。
- 若客户端也必须主动探测，可以用应用层 `{type:"ping", nonce}` 与 `{type:"pong", nonce}`，但要在信封里有独立类型、速率限制和超时，不要把应用心跳误认为协议控制帧。 任一层心跳都应携带小随机数，防止拿旧 Pong 冒充新响应。

```javascript
// 浏览器侧应用层心跳：3 次未收到任何服务端证据就关闭半开连接
function enableHeartbeat(ws, { intervalMs = 25000, timeoutMs = 70000 } = {}) {
  let lastSeen = Date.now();
  const markAlive = () => { lastSeen = Date.now(); };
  ws.addEventListener("message", markAlive);
  const timer = setInterval(() => {
    if (ws.readyState !== WebSocket.OPEN) return;
    if (Date.now() - lastSeen > timeoutMs) {
      ws.close(4001, "heartbeat-timeout"); // 4000–4999 为应用自定义范围
      return;
    }
    ws.send(JSON.stringify({ version: 1, type: "ping", id: crypto.randomUUID(), ts: Date.now(), payload: {} }));
  }, intervalMs);
  ws.addEventListener("close", () => clearInterval(timer), { once: true });
  return () => clearInterval(timer);
}
```

- 计时器必须在连接关闭、用户登出和页面销毁时清理，否则旧连接对象无法回收，重连多次后会留下多个定时器同时发包。 服务端同样要给每个连接设置读超时和清理逻辑：发送 Ping 后记录等待时间，收到 Pong 才续期；如果应用层活动不断但从未收到 Pong，仍应判定连接异常，因为单向拥塞可能只让下行恢复。
#### 核查与边界

- 若服务本身很小，也可以只测业务活动，但必须明确“空闲多久关闭”的协议，避免代理和客户端各猜一套。
### 第 8 课 `【核心必学】` 指数退避重连、Jitter 与防重连风暴
**一句话：断线后立刻重连是最常见的灾难写法。**

- 假设 10 万客户端因服务端发布同时断开，所有客户端在同一时刻回来，握手、TLS 和鉴权会在瞬间挤满入口；连接刚恢复又因过载断开，下一轮更猛，这就是重连风暴。 正确做法是指数退避：首次等待较小间隔，每次失败按倍率增长，直到达到上限。

- 若大家都使用完全相同的 `1s、2s、4s`，仍会同步；加入随机抖动后，等待时间被概率打散，入口压力更平滑。

- 推荐使用 Full Jitter：理论上限 `capDelay = min(maxDelay, baseDelay * multiplier^attempt)`，实际等待在 `0` 到 `capDelay` 之间随机取值。 它与直接给固定延迟加一点随机数的区别在于，能够更充分地分散前几次重试。
- 还应有最大重试次数或最长窗口，避免离线状态下无限消耗电量；用户主动调用 `close(1000)` 后不得自动重连；鉴权失效 `1008` 或业务拒绝 `4003` 应刷新凭证后再重连，而不是机械重试。

```javascript
function nextReconnectDelay(attempt, {
  baseMs = 800, multiplier = 2, maxMs = 30000, jitter = true
} = {}) {
  const exponential = Math.min(maxMs, baseMs * Math.pow(multiplier, attempt));
  return jitter ? Math.floor(Math.random() * exponential) : exponential;
}

// 浏览器网络状态只作为辅助提示：最终仍以 WebSocket 的 close/error 为准
window.addEventListener("online", () => scheduleReconnectIfNeeded());
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "visible") wakeHeartbeatCheck();
});
```

- 多标签页会放大重连压力。 一个普通站点若同时打开 10 个标签，每个标签独立连 WebSocket 可能建立 10 条会话；应尽量用 BroadcastChannel、SharedWorker 或“仅主标签维持连接、其他标签转发”的方案合并。 若业务必须每标签连接，也要在服务端按用户和 IP 双重限流并设置并发上限。

移动端切到后台时可能被系统冻结，不能用过去的 `setInterval` 准确判断；恢复前台后立即检查 `readyState` 与最后一次服务端消息时间，必要时主动重连。

- 重连成功后不要假装什么都没发生：客户端要重新鉴权/恢复订阅，发送尚未确认的队列，按服务端游标补拉缺失事件，并丢弃已经过期的临时状态。 状态机最好显式分为 `idle`、`connecting`、`open`、`backoff`、`stopped`，每次事件只允许合法转换。
- 把“连接已恢复”和“业务数据已同步”分开，才能避免页面看似在线却漏了十分钟消息。
### 第 9 课 `【核心必学】` 发送队列、ACK、消息去重与乱序补偿
#### 核心内容

**一句话：发送队列、ACK、消息去重与乱序补偿。**

- 浏览器 `ws.send()` 返回成功只说明数据被交给当前连接或发送缓冲，不代表服务端业务已经处理。 网络在发送后断开、服务端收到后客户端未收到 ACK、用户重试点击，都可能造成丢失或重复。 可靠消息要先定义保证级别：聊天与指令需要至少一次送达加去重，行情最新值可以覆盖旧值，协同光标可以丢弃过时位置。
- 不要对所有消息使用同一个“无限重试直到永久 ACK”，否则慢消费者和离线用户会让队列无限增长。

- 发送队列应是有界队列。 每条消息有全局唯一 `id`、类型、载荷、创建时间、重试次数和过期时间；连接未打开时入队，打开后按顺序发送，未收到 ACK 的消息进入 in-flight 表并启动超时。
- 服务端收到消息后，如果是幂等写入，应返回 `{type:"ack", payload:{id}}`；若同一 `id` 重复到达，根据业务去重缓存返回同一结果，而不是重复扣款或重复创建订单。 去重窗口要覆盖最大重连与重试时间，缓存键要有租户范围，不能只按短 ID 全局冲突。

- 顺序不能只依赖 TCP。 单条 WebSocket 连接上的帧按顺序到达，但断线重连后旧 in-flight、新发送和补拉事件可能交错；多节点广播也可能让不同来源的序列不同。 每个房间或会话应有单调递增的 `seq` 或事件游标，服务端在重连握手后先给出当前序号，客户端发现缺口就暂停应用后续依赖消息并调用补拉接口。
#### 核查与边界

- 补拉采用幂等区间查询，拿到后按游标排序，再继续实时流。 若系统只承诺最终一致，也要明确 UI 怎样显示“正在同步”。

```javascript
// 有界发送队列的骨架：生产中还应持久化到 IndexedDB 并限制单条/总字节数
class SendQueue {
  constructor(limit = 100) { this.limit = limit; this.items = new Map(); }
  add(envelope) {
    if (this.items.size >= this.limit) throw new Error("queue-full");
    this.items.set(envelope.id, { envelope, attempts: 0, sentAt: 0 });
  }
  markSent(id, now) {
    const item = this.items.get(id);
    if (item) { item.attempts += 1; item.sentAt = now; }
  }
  ack(id) { this.items.delete(id); }
  dueForRetry(now, timeoutMs) {
    return [...this.items.values()].filter((item) =>
      item.sentAt === 0 || now - item.sentAt >= timeoutMs
    );
  }
}
```

- 这套机制还要求服务端幂等。 客户端重试一个“创建订单”不能生成两笔订单，服务端应按业务幂等键查重；ACK 必须明确含义，是“已接收”“已校验”“已持久化”还是“对端已读”。
- 高价值操作应走 HTTPS 与数据库事务，不应只靠 WebSocket 文本；WebSocket 用于实时触发与状态通知，最终一致性由持久化事件和补偿校验保证。 队列满时应提示用户、合并可覆盖状态或停止发送，不能静默丢弃重要指令。
### 第 10 课 `【核心必学】` 二进制消息：ArrayBuffer、Blob 与帧头拆包
**一句话：WebSocket 不只传文本。**

- 图片、音频片段、压缩数据、Protobuf 或自定义传感器包可以用二进制帧发送；浏览器收到二进制时的类型由 `binaryType` 决定，默认可能是 `"blob"`，更便于直接切片和解析的通常是 `"arraybuffer"`。

- 设置应在连接建立前或收到第一条二进制消息前完成，收到 `ArrayBuffer` 后可用 `Uint8Array`、`DataView` 读取无符号整数、浮点数或显式字节序。 不要混淆 JavaScript 字符串长度与 UTF-8 字节长度，一个中文字通常占 3 个字节。

- 二进制载荷也要有应用协议。 建议开头放魔数、版本、类型、消息 ID、分片序号、总片数、载荷长度和校验摘要，再跟真实字节。
- 每个 WebSocket 消息本身已有 RFC 6455 帧边界，但浏览器 API 通常把完整分片重组后以一条 `message` 交给你；若单张图片很大，应主动切成固定大小块，方便限流、断点续传和取消，而不是构造一个几百 MB 的 ArrayBuffer。
- 应用层分片与 RFC 帧分片是两件事：前者控制业务传输和进度，后者由协议层优化流式发送。

```javascript
// 一个小型二进制信封：魔数 WS、版本 1、类型、序号，再跟业务字节
const ws = new WebSocket("wss://example.test/stream");
ws.binaryType = "arraybuffer";
ws.addEventListener("message", (event) => {
  if (typeof event.data === "string") return handleText(event.data);
  const bytes = new Uint8Array(event.data);
  const view = new DataView(event.data);
  if (view.getUint16(0, false) !== 0x5753) return reject("bad-magic");
  const version = view.getUint8(2);
  const kind = view.getUint8(3);
  const sequence = view.getUint32(4, false); // 明确写大端，避免跨语言误解
  const payload = bytes.subarray(8);
  dispatchBinary({ version, kind, sequence, payload });
});
```

- 发送二进制时同样先校验长度再 `ws.send(buffer)`；服务端设置 `maxPayload` 与业务总大小限制，避免几 MB 的帧经过压缩变成更大内存占用。 接收端不要只信任头里的 `payloadLength` 就切片，必须同时检查真实缓冲区长度、累计分片大小和超时；未知魔数或版本直接拒绝并计数。
- 传给第三方解析器前还要限制字段、深度和资源，尤其是 Protobuf、图片解码与音视频转码。 二进制协议更紧凑，但并不自动安全，明确的版本、长度上限和校验是跨语言稳定的前提。
## 阶段三：进阶——服务端多语言实战与安全红线（第 11–16 课）

### 第 11 课 `【核心必学】` Node.js 生产骨架：连接管理、心跳清理与优雅退出
#### 核心内容

**一句话：Node.js 生产骨架：连接管理、心跳清理与优雅退出。**

- Node.js 的 `ws` 库能挂在原生 `http`/`https` 服务器上处理 Upgrade，也适合与现有 Express/路由和认证中间件共用端口。 生产配置首先要设置 `maxPayload`、关闭或限制压缩、规定协议路径与 Origin 校验；收到连接后先做认证与初始化，再进入业务订阅。
- 连接对象必须登记到有界集合，每条连接只挂一组监听器；关闭时统一移除定时器、房间引用和用户映射，避免内存泄漏。

#### 核查与边界

- 心跳不要每个连接创建一个 `setInterval`，在高连接数下会浪费大量定时器。 可用一个全局扫描器，每隔固定时间给连接打标记并发送 Ping：上一轮标记仍在且没收到 Pong 或业务活动，就终止连接；收到 Pong 后更新存活时间。 发送前检查 `readyState === WebSocket.OPEN` 与背压阈值。

`message` 回调里的 `data` 可能是字符串或 Buffer，必须先用 `maxPayload` 与协议上限拦截，再严格转成 UTF-8、JSON 和 Schema。

```javascript
import http from "node:http";
import { WebSocketServer, WebSocket } from "ws";

const server = http.createServer((req, res) => {
  res.writeHead(426, { "Content-Type": "text/plain; charset=utf-8" });
  res.end("请通过 WebSocket 握手访问 /ws");
});
const wss = new WebSocketServer({
  server,
  path: "/ws",
  maxPayload: 64 * 1024,          // 防单条超大消息直接占满内存
  perMessageDeflate: false         // 初版关闭压缩，减少 CPU 与压缩炸弹面
});
const connections = new Set();

wss.on("connection", (ws, req) => {
  ws.isAlive = true;
  ws.user = authenticateFromUpgrade(req); // 必须校验 Cookie/票据/Origin，失败应拒绝握手
  connections.add(ws);
  ws.on("pong", () => { ws.isAlive = true; });
  ws.on("message", (data, isBinary) => {
    if (isBinary) return ws.close(1003, "binary-not-supported");
    const raw = Buffer.isBuffer(data) ? data : Buffer.from(data);
    if (raw.length > 64 * 1024) return ws.close(1009, "message-too-big");
    handleText(ws, raw); // 内部依次：限流、字节上限、strict UTF-8、JSON.parse、Schema 与授权
  });
  ws.on("close", () => {
    connections.delete(ws);
    unsubscribeAllRooms(ws);
  });
  ws.on("error", () => ws.terminate());
});

const livenessTimer = setInterval(() => {
  for (const ws of connections) {
    if (!ws.isAlive) { ws.terminate(); continue; }
    ws.isAlive = false;
    ws.ping();
  }
}, 30_000);

async function shutdown(signal) {
  console.log(`收到 ${signal}，开始排空连接`);
  clearInterval(livenessTimer);
  for (const ws of connections) ws.close(1001, "server-shutdown");
  server.close(() => process.exit(0));
  setTimeout(() => {
    for (const ws of connections) ws.terminate();
    process.exit(1);
  }, 10_000).unref();
}
process.on("SIGTERM", () => shutdown("SIGTERM"));
process.on("SIGINT", () => shutdown("SIGINT"));
```

- 真正的 `authenticateFromUpgrade` 与 `handleText` 必须补齐：不要把长期 Token 放 URL；Cookie 方案要校验 Origin 白名单；短期票据用后即失效；所有房间操作从服务端用户上下文查权限。
- 优雅退出先停止接收新连接，再给存量连接发送 `1001`，留出业务完成和 ACK 时间，超时才强制终止。

Node.js 单线程适合 I/O 密集型网关，但 JSON 解析、压缩和加密会在主线程消耗时间，要监控事件循环延迟。若回写缓冲持续增长，必须断开慢消费者或丢可覆盖状态，不能不断调用 `send` 把内存撑爆。
### 第 12 课 `【核心必学】` Python 异步实战：websockets / FastAPI 与连接池
#### 核心内容

**一句话：Python 异步实战：websockets / FastAPI 与连接池。**

- Python 的 `websockets` 库提供干净的 `async` 连接对象；FastAPI 的 `WebSocket` 接口也能接入依赖注入、认证与路由。 无论哪种框架，都要设置最大消息大小、读写超时、关闭码和异常回收。
- 每个连接需要独立状态（用户、房间、订阅、最后心跳），房间表可用 `dict[str, set[Connection]]`，但集合和字典只在同一个事件循环线程修改，跨线程工作必须交给队列；删除空房间，防止长期运行后留下大量空结构。

#### 核查与边界

- `async for message in websocket` 会把收到的完整消息交给业务，超时与取消必须用 `asyncio.timeout` 等机制处理；单条消息解析和广播不应阻塞事件循环。 向多个客户端发送不能串行等待一个慢连接，可并发 gather 并设发送超时；若某连接持续积压，限制其待发队列并关闭。

连接异常捕获后要在 `finally` 删除连接与订阅，不能只在正常路径清理。收到无效 UTF-8、超大载荷或协议错误时选择合适关闭码，并记录真实原因。

```python
import asyncio
import json
from websockets.asyncio.server import serve
from websockets.exceptions import ConnectionClosed

rooms: dict[str, set] = {}

async def handler(ws):
    user = await authenticate_before_ready(ws)  # 票据可放 Sec-WebSocket-Protocol 或首包，不能放 URL 日志
    if user is None:
        await ws.close(code=1008, reason="unauthorized")
        return
    subscriptions: set[str] = set()
    try:
        async for raw in ws:
            # 框架层应同时设置 max_size；这里再做业务级字节上限
            raw_size = len(raw) if isinstance(raw, bytes) else len(raw.encode("utf-8"))
            if raw_size > 32 * 1024:
                await ws.close(code=1009, reason="too-big")
                break
            try:
                msg = json.loads(raw)
            except (ValueError, TypeError):
                await ws.send(json.dumps({"type": "error", "reason": "bad-json"}))
                continue
            await handle_message(user, ws, msg, rooms, subscriptions)
    except ConnectionClosed:
        pass
    finally:
        for room in subscriptions:
            members = rooms.get(room)
            if members:
                members.discard(ws)
                if not members:
                    rooms.pop(room, None)

async def serve_forever():
    async with serve(handler, "0.0.0.0", 8080, max_size=64 * 1024,
                     ping_interval=25, ping_timeout=60):
        await asyncio.Future()  # 真实服务中由信号处理器取消
```

- FastAPI 写法很相似：`async def endpoint(websocket: WebSocket)` 先 `await websocket.accept()` 或在校验失败后 `await websocket.close(code=1008)`，再循环 `receive_json/receive_text`，捕获 `WebSocketDisconnect`，最后在 `finally` 移除连接。

不能把 `receive_json` 当作安全校验，它仍会解析攻击者输入；应在外层控制大小、速率和字段。使用多个 Uvicorn worker 时内存字典不会共享，必须接 Redis/NATS 等跨进程路由，或把房间状态集中到可共享层；下一阶段的集群课会说明。
### 第 13 课 `【核心必学】` Go 高并发模型：读写分离与单一写者铁律
#### 核心内容

**一句话：Go 高并发模型：读写分离与单一写者铁律。**

- Go 的 goroutine 很轻，但并不是“每个连接随便开协程然后随处写 WebSocket”。 `gorilla/websocket` 明确规定一个连接最多允许一个并发 reader 和一个并发 writer，控制帧写操作也必须协调。
- 常见而稳妥的模型是：每个连接有一个读 goroutine、一个写 goroutine，读循环只解析协议并把消息送到有界 channel，写循环独占连接写权限；广播不是从多个房间临时直接 `WriteMessage`，而是给每个连接的发送 channel 投递，由写循环串行化。
- channel 满了就按策略断开慢消费者或合并最新状态。

- 读循环要设置读上限、读截止时间与 Pong 处理器；写循环设置写截止时间，并定期 Ping。 关闭时不能只 `conn.Close()` 后继续往 channel 发送，应该通过 `sync.Once` 幂等关闭 done channel，将连接从房间表移除，并让写循环退出。
- 房间注册、注销通过中心 hub 的单 goroutine 或互斥锁完成，避免多个并发 map 读写崩溃。 对每个连接异步鉴权与初始化后，再允许加入房间；广播消息要在服务端重新检查消息大小和速率。

```go
type Client struct {
    conn *websocket.Conn
    send chan []byte // 必须有界，例如 64
}

func (c *Client) writePump(done <-chan struct{}) {
    ticker := time.NewTicker(25 * time.Second)
    defer ticker.Stop()
    for {
        select {
        case msg := <-c.send:
            _ = c.conn.SetWriteDeadline(time.Now().Add(10 * time.Second))
            if err := c.conn.WriteMessage(websocket.TextMessage, msg); err != nil {
                return
            }
        case <-ticker.C:
            _ = c.conn.SetWriteDeadline(time.Now().Add(5 * time.Second))
            if err := c.conn.WriteMessage(websocket.PingMessage, nil); err != nil {
                return
            }
        case <-done:
            _ = c.conn.WriteControl(websocket.CloseMessage,
                websocket.FormatCloseMessage(websocket.CloseGoingAway, "bye"),
                time.Now().Add(3*time.Second))
            return
        }
    }
}

func (c *Client) readPump(onMessage func([]byte), onClose func()) {
    defer onClose()
    c.conn.SetReadLimit(64 * 1024)
    _ = c.conn.SetReadDeadline(time.Now().Add(70 * time.Second))
    c.conn.SetPongHandler(func(string) error {
        return c.conn.SetReadDeadline(time.Now().Add(70 * time.Second))
    })
    for {
        _, data, err := c.conn.ReadMessage()
        if err != nil { return }
        onMessage(data) // 校验 UTF-8、JSON、Schema 与权限后再投递
    }
}
```

#### 核查与边界

- `coder/websocket` 的思路也强调上下文取消和读写边界，选择库时重点看维护状态、并发契约、压缩支持与可观测钩子。
- Go 的高并发优势建立在有界资源上：为每个连接设置 `send` 容量、读上限、写截止、总连接上限与优雅退出；若使用一个 goroutine 处理整个房间广播，要避免它对慢连接做同步写，否则一个客户端就能拖住所有人。 真正压测时要看 goroutine 数、堆内存、GC、文件描述符和 P99，而不是只盯 CPU。
### 第 14 课 `【核心必学】` 鉴权与 CSWSH 防御：Origin、Cookie 与短期票据
**一句话：鉴权与 CSWSH 防御：Origin、Cookie 与短期票据。**

- WebSocket 握手虽然经过 HTTP，但不受同源策略自动保护：攻击者页面可以尝试从另一个站点发起 `new WebSocket("wss://目标站/ws")`，浏览器会带上目标站 Cookie，服务器若不检查 Origin，就可能把攻击者当作已登录用户，这就是 Cross-Site WebSocket Hijacking（CSWSH）。

仅检查“浏览器会发 Origin”不够，服务端必须维护明确允许的 HTTPS Origin 白名单，对缺失或畸形 Origin 的浏览器连接采取拒绝策略；非浏览器客户端可能有不同约定，应使用独立入口与认证，不能把“没有 Origin”直接当可信内部用户。

- 认证方式要区分浏览器与机器。 浏览器同站 Cookie 适合减少内存令牌暴露，但 Cookie 必须 `HttpOnly`、`Secure`、合理 `SameSite`、窄 `Path`，且服务端同时校验 Origin、会话有效性和 CSRF/CSWSH 防护。
- 短期一次性票据可以通过 HTTPS 接口签发，绑定用户、Origin、IP/设备（谨慎使用以免移动网络误伤）、有效期与 jti，握手后在服务端消费；**严禁把长期 JWT 明文拼在 URL `?token=`**，查询串会进入日志、监控、历史与重放链路。

若使用 `Sec-WebSocket-Protocol` 携带短期票据，也需确认代理日志策略并让服务端只选择约定协议。

| 方案 | 适用 | 必须配套 | 明确禁止 |
| :--- | :--- | :--- | :--- |
| 同站 HttpOnly Cookie | 浏览器同域应用 | Origin 白名单、Secure、SameSite、会话吊销与定期重验 | 任意 Origin 放行；把 Cookie 内容打印到日志 |
| 短期一次性票据 | 跨域前端、移动端 | HTTPS 获取、短 TTL、绑定用户、原子消费、重放缓存 | 长期 JWT 放 URL；票据永不过期 |
| mTLS / 服务身份 | 内部服务到服务 | 证书轮换、主体映射、最小权限 | 只凭内网位置就认为可信 |
| 首包认证 | 受限场景 | 极短握手超时、首包大小上限、认证前禁止业务订阅 | 未认证连接加入广播房间或发送敏感消息 |

- 连接建立后仍要持续鉴权。 用户被禁用、角色变化、房间成员被移除时，服务端应主动关闭或撤销订阅；不能“握手时是管理员，之后永远管理员”。 每个消息的 `roomId`、`conversationId` 都从服务端主体查 ACL，拒绝客户端自报的 `senderId`。
- 日志应记录连接 ID、用户哈希或内部 ID、结果与延迟，不记录 Token、Cookie、完整隐私载荷。

想系统补齐认证、会话与 OAuth（第三方授权登录框架） 细节，可继续阅读[服务端认证授权与身份安全_Session_JWT_OAuth21_OIDC_RBAC教程](../auth-security-iam-course/服务端认证授权与身份安全_Session_JWT_OAuth21_OIDC_RBAC教程.html)。
### 第 15 课 `【核心必学】` 协议与输入防御 5 道闸
#### 核心内容

**一句话：第一道闸是限流必须在 JSON.parse 之前。**

第一道闸是**限流必须在 `JSON.parse` 之前**。攻击者可以用海量小包、超大 JSON、超深嵌套或重复连接消耗 CPU 与内存；若先解析再检查每秒消息数，防护已经晚了。服务端在原始字节层按连接、用户、IP 与资源桶做令牌桶，超限时返回受控错误或关闭 `1008/1013`，并限制握手频率和单连接并发。

第二道闸是**字节上限与资源上限**：`maxPayload`、单条解压后大小、分片总量、字符串字段长度、数组长度、递归深度、连接数与每用户房间数都要有硬上限；压缩启用时尤其要防 ZIP Bomb。

- 第三道闸是**严格 UTF-8 与格式校验**。 RFC 6455 要求文本帧是有效 UTF-8；在支持 Node 的解码环境中用 `TextDecoder("utf-8", { fatal: true })` 检测非法字节，失败应按协议关闭 `1007`，不要用宽松替换字符悄悄吞掉。
- UTF-8 通过后再 `JSON.parse`，解析异常只返回结构化业务错误或按策略关闭；随后用 Schema 校验字段白名单与类型。

第四道闸是**输出编码与 XSS 防护**：浏览器用 `textContent`、`createElement` 和受控属性更新 DOM，禁止把用户消息、用户名或错误文本拼到 `innerHTML`；富文本必须经过成熟白名单净化并在隔离环境处理。

- 第五道闸是**对象级授权，防 IDOR（越权访问他人数据漏洞）**。 客户端传 `roomId="vip-42"` 不代表它有权订阅；服务端用 `userCanAccess(roomId, principal)` 查真实 ACL，广播时只发给通过订阅验证的连接，历史查询也要同样校验。 文件下载、撤回消息和邀请链接都不能泄露存在性。
#### 核查与边界

- 业务错误不要把数据库堆栈回传客户端；日志脱敏并加关联 ID。

```javascript
// 顺序必须是：字节限流 → UTF-8 严格解码 → JSON.parse → Schema → ACL
const decoder = new TextDecoder("utf-8", { fatal: true });
function onRawFrame(conn, uint8) {
  if (!conn.rateBucket.take(1, Date.now())) {
    return conn.close(1008, "rate-limited");
  }
  if (uint8.byteLength > conn.maxPayload) {
    return conn.close(1009, "message-too-big");
  }
  let text;
  try {
    text = decoder.decode(uint8);
  } catch {
    return conn.close(1007, "invalid-utf8"); // 文本帧非法 UTF-8
  }
  let message;
  try {
    message = JSON.parse(text);
  } catch {
    return conn.sendError("bad-json"); // JSON 语法错误不等于 UTF-8 错误
  }
  if (!validateEnvelope(message)) return conn.sendError("bad-schema");
  if (!canAccessRoom(conn.user, message.payload.roomId)) {
    return conn.sendError("forbidden");
  }
  routeMessage(conn, message);
}
```

防御要做纵深，而不是靠一条正则：入口代理先限连接与 IP、应用再限用户与资源，数据库层保持约束，浏览器端不信任服务端返回的 HTML。对二进制消息同样有魔数、版本、长度、校验、解压上限和解析器超时。记录被拒原因与关闭码，但不要在日志里保存完整恶意载荷；需要取证时先在隔离安全环境脱敏。
### 第 16 课 `【核心必学】` 全双工关闭礼仪、状态码与停机排空
**一句话：全双工关闭礼仪、状态码与停机排空。**

- WebSocket 的正常关闭是双向握手：一方发送 Close 控制帧，另一方在收到后发送 Close 并停止新消息，底层 TCP 再关闭。 Close 帧可带 2 字节状态码和可选 UTF-8 原因，控制帧载荷最多 125 字节，所以原因不能写成长文。
- 服务端发起关闭后应等待对端确认一小段时间；若对方超时，再强制关闭底层连接。

应用代码要区分“自己主动关闭 1000”和“异常断开 1006”，后者是本地协议栈在没收到 Close 帧时合成的状态，**不能在线路上主动发送 1006**。

| 状态码 | 含义 | 何时使用 | 注意 |
| :--- | :--- | :--- | :--- |
| `1000` | Normal Closure | 用户正常离开、任务完成 | 完成清理，不再自动重连 |
| `1001` | Going Away | 服务端发布、进程停机、页面离开 | 客户端可退避重连 |
| `1006` | Abnormal Closure | 无 Close 帧的异常断开 | 仅本地观察，禁止主动发送 |
| `1007` | Invalid Frame Payload Data | 文本帧非法 UTF-8、数据不符合类型 | 严格解码失败时使用 |
| `1008` | Policy Violation | 未授权、违规内容、限流后持续违规 | 可带简短安全原因，别泄露内部信息 |
| `1009` | Message Too Big | 单条或累计消息超出上限 | 入队前就限制，防 OOM |
| `1011` | Internal Error | 服务端未预期的内部异常 | 不要回传堆栈和密钥 |
| `1013` | Try Again Later | 临时过载、迁移中、应稍后重试 | 客户端需退避与 Jitter |
| `4000–4999` | 应用自定义 | 登录过期、会话被顶、房间关闭等 | 需公开文档化编号与是否可重连 |

- 服务端发布时按阶段排空：先从负载均衡摘除新流量；向存量连接发送 `1001` 或自定义“即将重连”事件；停止接受新订阅并完成短任务；等待 ACK 或最长排空时间；最后强制关闭剩余连接。
- 客户端收到 `1000` 不应自动重连；收到 `1001/1013` 或自定义可恢复码则退避重连；收到 `1008`、认证失败 `4003` 应先刷新身份或停止，避免无效重试。 原因字符串应简短、可观测、无敏感数据，真实错误详情留在服务端关联日志中。

- 应用层还要处理半关闭竞态：发送队列可能还有未 ACK 消息，若立刻切断会丢失；应先停止新增业务、等待短窗口或持久化，再由关闭码表达“是否安全继续”。 负载均衡健康检查与服务端 SIGTERM 要配合，容器编排给足终止宽限期。 关闭流程越清楚，发布时越不会出现全体客户端同时重连、消息丢失和无法判断原因的“玄学断线”。
## 阶段四：深入——RFC 6455 二进制帧与底层原理（第 17–21 课）

### 第 17 课 `【进阶精通】` HTTP/1.1 Upgrade 握手逐行解剖
#### 核心内容

**一句话：RFC 6455 在 HTTP/1.1 上先执行一次协议升级。**

- 客户端发送普通格式的 HTTP 请求，但方法必须是 `GET`，带 `Upgrade: websocket`、`Connection: Upgrade`、`Sec-WebSocket-Version: 13` 和一个随机 `Sec-WebSocket-Key`。


- Key 是 16 个随机字节做 Base64 后的字符串，用来避免缓存或旧代理把普通响应误判成升级。
- 服务端校验方法、版本、Upgrade、Connection、Key 长度与格式、路径、Origin 和认证；通过后返回 `101 Switching Protocols`，从此该 TCP 连接不再解析 HTTP 报文，而按 WebSocket 帧规则工作。

- 接受值算法固定：把客户端 Key 字符串与 GUID `258EAFA5-E914-47DA-95CA-C5AB0DC85B11` 直接拼接，对 ASCII/UTF-8 字节做 SHA-1，再把 20 字节摘要做 Base64。 GUID 是协议命名空间，不是密钥。
- SHA-1 在这里只用于证明服务端理解了 WebSocket 握手，不用于密码存储、令牌签名或内容完整性；不要因为看到 SHA-1 就在认证系统里误用。

RFC 示例 Key `dGhlIHNhbXBsZSBub25jZQ==` 得到 Accept `s3pPLMBiTxaQ9kYGzzhZRbK+xOo=`。

```http
GET /chat HTTP/1.1
Host: server.example.com
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==
Sec-WebSocket-Version: 13
Origin: https://app.example.com

HTTP/1.1 101 Switching Protocols
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=
```

```javascript
import crypto from "node:crypto";
const WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11";
function acceptFromKey(clientKey) {
  if (typeof clientKey !== "string") throw new Error("missing-key");
  const decoded = Buffer.from(clientKey, "base64");
  if (decoded.length !== 16) throw new Error("key-must-be-16-bytes");
  return crypto.createHash("sha1").update(clientKey + WS_GUID, "ascii").digest("base64");
}
```

- 握手失败应按 HTTP 语义返回 `400`、`401`、`403`、`426` 等并关闭连接，不要在返回 `101` 后再补 JSON 错误。
- `Sec-WebSocket-Protocol` 是子协议协商，服务端只能从客户端提供列表中选择自己支持的一项，不能回一个客户端没提的名字；它可以承载 `chat.v1` 等版本约定，但不应当作长期凭证容器。

`Sec-WebSocket-Extensions` 用于压缩等扩展协商，服务端拒绝未知扩展时忽略即可，不应盲目回显。代理可能改写 Connection、添加压缩或缓存 101，部署时要保证 Upgrade 头原样到达后端。

- 握手阶段也是安全入口：Origin 白名单防 CSWSH，Cookie/短期票据必须验证，检查 Host 与公开域名以防错误路由，限制握手速率防 TLS 与哈希消耗攻击。 握手成功后解析器要从 HTTP 字节流中准确切出升级后的剩余字节，不能丢掉与 101 同包到达的首批 WebSocket 帧。
#### 核查与边界

- 原生实现需处理半包、多包、非法长度和慢速攻击；生产优先使用经过审计的库，附录 C 的原生代码用于理解协议，不是完整替代品。
### 第 18 课 `【进阶精通】` RFC 6455 二进制帧结构逐位拆解
#### 核心内容

**一句话：WebSocket 每个帧以一个 2 字节基础头开始。**

- 第 1 字节最高位 `FIN` 表示这是否是消息最后一帧；接着三位 `RSV1/RSV2/RSV3` 默认必须为 0，只有协商扩展后才能使用；低 4 位是 `Opcode`。 第 2 字节最高位 `MASK` 表示载荷是否掩码，低 7 位是长度字段。

- 长度 0–125 直接写在 7 位里；写 `126` 时后面跟 2 字节无符号大端长度；写 `127` 时跟 8 字节无符号大端长度，且最高位必须为 0，长度应为安全整数范围内的业务上限。

```text
Byte 0 bit:  0    1    2    3    4    5    6    7
           [FIN][RSV1][RSV2][RSV3][  OPCODE (4 bit) ]
Byte 1 bit:  0    1    2    3    4    5    6    7
           [MASK][       Payload length (7 bit)      ]

len7 = 0..125 : 直接表示载荷字节数
len7 = 126    : 后接 2 字节大端无符号整数（值应 >= 126）
len7 = 127    : 后接 8 字节大端无符号整数（最高位必须为 0）
MASK = 1      : 后接 4 字节 Masking-Key，载荷逐字节 XOR
MASK = 0      : 无 Masking-Key
```

Opcode 常用值是 `0x0` 延续帧、`0x1` 文本、`0x2` 二进制、`0x8` Close、`0x9` Ping、`0xA` Pong；`0x3–0x7` 与 `0xB–0xF` 保留未定义，客户端发送应拒绝。文本消息的首帧是 `0x1`，后续分片是 `0x0`，最终 FIN 为 1；二进制同理。

控制帧要求 FIN=1、载荷不超过 125 字节，不能分片，但可以插在分片消息之间。控制帧载荷中的 Close 前 2 字节是状态码，其余是 UTF-8 原因；未知或保留码需要按协议策略拒绝。

- 方向铁律来自 RFC：**所有客户端发往服务端的帧必须设置 MASK=1，服务端发往客户端的帧必须 MASK=0；服务端收到未掩码客户端帧应关闭 `1002`。** 掩码不是加密，攻击者知道 Masking-Key 就能还原，它的目的之一是阻止恶意脚本借助浏览器构造可缓存、可代理误解的字节流。
- 载荷变换是 `payload[i] = raw[i] XOR mask[i mod 4]`；解掩码做同一操作即可。 Masking-Key 必须随机生成，不应固定或全零；示例中固定 Key 只用于教学演示。

```javascript
// 编码服务端帧（MASK=0）与客户端帧（MASK=1）时都只处理基础头
function encodeShortFrame({ fin = true, opcode, payload, maskKey }) {
  const len = payload.length;
  if (len > 125 || (maskKey && maskKey.length !== 4)) throw new Error("use-extended-length");
  const first = (fin ? 0x80 : 0) | opcode;
  const second = (maskKey ? 0x80 : 0) | len;
  const key = maskKey || null;
  const body = key ? Buffer.from(payload.map((b, i) => b ^ key[i % 4])) : Buffer.from(payload);
  return Buffer.concat([Buffer.from([first, second]), key ? Buffer.from(key) : Buffer.alloc(0), body]);
}
```

- 解析器必须做边界检查：基础头不足 2 字节就等待；126/127 所需扩展字节不足就等待；声明长度超过缓冲、超过上限、非最短编码（例如 10 字节却用 127）、保留位非零或非法 Opcode，应拒绝而不是继续分配。 长度字段最终要转成有界整数，不能直接信任 64 位巨大值申请内存。
#### 核查与边界

- WebSocket 使用网络字节序大端；分片累计长度和压缩后大小也要检查。

把帧头开销理解为固定 2 字节、扩展长度 0/2/8 字节、客户端掩码键 4 字节，才能真正理解客户端小消息为何至少多 4 字节。
### 第 19 课 `【进阶精通】` 互动工具：RFC 6455 帧头与握手计算演练台
**一句话：这一课把二进制位、长度编码与重连抖动做成离线实验台。**

- 上方第一个标签用于选择 FIN、Opcode、MASK 与载荷字节数，工具会立即计算第 1/2 字节、7/16/64 位长度切换、Masking-Key 开销和完整十六进制帧头，并用二进制 bit 图展示每一位含义。

- 它不会发送真实网络请求，所有计算都在本地完成，适合在阅读 RFC 时对照手算，再与抓包或单元测试结果核对。

- 请重点做四个实验：第一，文本消息长度从 125 改成 126，观察长度字段变成 `126` 并增加 2 字节，总头部从 2 变为 4；第二，再把长度改到 65536，观察 `127` 与 8 字节扩展长度；第三，把服务端帧设为 MASK=0、客户端帧设为 MASK=1，比较是否多出 4 字节 Masking-Key；第四，选择 Close/Ping/Pong 并关闭 FIN 或把长度设成 126，工具会提示控制帧非法。
- 这里不计算真实载荷 XOR 后的字节，避免把“帧头开销”和“载荷内容”混在一起。

- 第二个标签输入基础间隔、倍率、上限和 Full Jitter，列出前 8 次重连的理论等待。 关闭抖动时所有客户端在上限相同的时刻醒来，最容易形成同步冲击；开启后在 `0..cap` 内随机分散。
- 工具展示的是纯数学模型，真实客户端还要处理网络离线、页面后台冻结、服务端 `Retry-After`、认证失败不重试和最大窗口；不要把 8 次列表当作无条件无限重连。

操作后请用一句话复述：客户端帧必须 MASK、服务端帧不得 MASK；7 位长度超过 125 才升级扩展；Close/Ping/Pong 是控制帧，必须 FIN 且短载荷；退避要有上限与 Jitter。若你的实现与工具不一致，优先读 RFC 原文和十六进制抓包，不要凭截图猜。

<!-- WIDGET:ws_frame_lab -->
### 第 20 课 `【进阶精通】` 分片、控制帧插队、permessage-deflate 与压缩风险
**一句话：WebSocket 消息可以由多个帧组成。**

- 发送端先发 `Opcode=0x1` 或 `0x2` 的首帧并设 FIN=0，再发若干 `Opcode=0x0` 的延续帧，最后一个延续帧设 FIN=1。

- 接收端必须按同一连接维护当前消息状态：未开始分片时收到延续帧错误；已开始文本分片时又收到新的文本首帧错误；FIN=1 的延续帧必须完整结束。

控制帧 Close/Ping/Pong 可以在分片未结束时插队，解析器不能把它们当成消息载荷的一部分；浏览器通常隐藏这些细节，但服务端原生解析器必须正确处理。

- 分片不是绕过大小限制的技巧。 服务端要同时限制单帧大小、累计重组大小和重组时间；攻击者可以持续发送 FIN=0 的小帧让内存无限增长，达到总上限或超时应关闭 `1009/1008`。 应用层最好也把大文件切成独立业务消息并带序号，避免一个超大消息占住整个房间。
- 分片可支持流式编码和降低发送端峰值内存，但不会改变消息最终按序交付的语义，也不能据此推断业务优先级。

- RFC 7692 的 `permessage-deflate` 通过握手扩展协商，让一条消息的载荷压缩后在载荷前用 RSV1 标记。
- 协商参数包括窗口大小、`client_no_context_takeover` 与 `server_no_context_takeover`：允许上下文复用会提高连续文本压缩率，但服务器每个连接要保留更多状态，也要防范跨消息信息泄露。

压缩算法基于 DEFLATE，负载解压后的实际大小必须再受业务上限约束。只限制压缩后帧长而不管解压后大小，会让几 KB 的 ZIP Bomb 膨胀成数百 MB，直接拖垮内存或 CPU。

- 压缩还会引入 BREACH 类风险：当秘密与攻击者可控输入进入同一压缩上下文，密文长度变化可能帮助推断秘密。 因此不要把 CSRF（跨站请求伪造） Token、权限秘密和其他用户内容混合在可压缩响应里；高敏连接可直接关闭压缩，或至少隔离上下文并限制响应。
- 解压要在隔离预算下进行，检查压缩比、绝对大小、超时和并发数，超限关闭 `1009`，不要在主事件循环中同步解压巨量数据。 Nginx、云网关和客户端都要显式协商一致，否则可能出现“直连正常、经过代理升级失败或 RSV1 报错”。
### 第 21 课 `【进阶精通】` HTTP/2 与 HTTP/3 上的 WebSocket：RFC 8441 与 RFC 9220
**一句话：RFC 8441 与 RFC 9220。**

- HTTP/1.1 的 WebSocket 升级使用 `Upgrade` 与 `Connection` 头，而 HTTP/2 禁止连接级头，因此不能把同一请求原样塞进 H2。
- RFC 8441 定义了 Bootstrapping WebSockets with HTTP/2：客户端先确认服务端通过 `SETTINGS_ENABLE_CONNECT_PROTOCOL` 允许扩展 CONNECT，再在新 stream 上发送 `:method CONNECT`、`:protocol websocket`，并用 `:scheme`/`:path`/`:authority` 及普通认证头建立隧道；101 不再出现，成功由 2xx CONNECT 响应表示，后续 WebSocket 帧仍遵循 RFC 6455。
- 只有一端支持不够，CDN、负载均衡和语言运行时都要透传。

- HTTP/3 上的 RFC 9220 思路类似，在 QUIC stream 上为 WebSocket 建立引导，解决 TCP 层队头阻塞并利用独立流与加密传输。 需要区分：WebSocket 的“应用消息有序可靠”语义没有变成任意丢包；H3 只是底层不再让一个丢包卡住同 TCP 的其他流。
- 对需要低延迟、可丢数据报的实时游戏或实时媒体，WebTransport（通常基于 HTTP/3 与 QUIC）更直接，但它有自己的会话、流、数据报、兼容性与安全模型；对需要广泛代理兼容、文本控制和简单双向消息的业务，传统 `wss://` 仍是最稳选择。

| 运行方式 | 建连表现 | 主要优势 | 风险与限制 |
| :--- | :--- | :--- | :--- |
| HTTP/1.1 Upgrade | `101 Switching Protocols` | 生态成熟、代理与库覆盖广 | 连接级 Upgrade 经过多层代理易被改写 |
| HTTP/2 Extended CONNECT | `CONNECT` + `:protocol websocket` | 复用 H2 连接、便于统一 TLS/认证 | 需要 RFC 8441 全链路支持；TCP 层 HOL 仍存在 |
| HTTP/3 / RFC 9220 | QUIC stream 引导 | 独立流、连接迁移、减少 TCP HOL | 网关、运行时与可观测链路支持尚未完全一致 |
| WebTransport | HTTP/3 会话 + 流/数据报 | 可选择可靠流或不可靠数据报 | 协议与浏览器支持、运维更复杂，不等于 WebSocket 替代品 |

- 部署时先确认入口、网关、应用服务器和客户端是否共同支持 H2/H3 WebSocket；不支持时回退 `wss://` HTTP/1.1，不要自行发明“在 H2 stream 中发 101”的做法。 抓包分析要分别看 ALPN、SETTINGS、CONNECT 与 WebSocket 帧，排障链路更长。
- 下一阶段转向高并发运行时问题：即使协议握手完全正确，一个慢消费者、默认 60 秒代理超时或内存广播表也足以让线上雪崩。
## 阶段五：精通——百万级高并发、分布式集群与排障（第 22–26 课）

### 第 22 课 `【进阶精通】` 背压与慢消费者：别让一个客户端拖垮所有连接
#### 核心内容

**一句话：WebSocket 是长时间流，发送速度不一定等于接收速度。**

- 服务端广播 1 MB 快照给 10 万连接，瞬时就要组织 100 GB 级写工作量；如果每个连接都有无限 `send` 队列，慢网络或暂停读取的客户端会让内存持续增长，最终拖垮整个进程。

- 背压的本质是让上游知道下游处理不过来，并把“无限等待”改成可观测、可选择的限流策略：暂停读取、缩小队列、合并可覆盖状态、拒绝新任务或断开慢消费者，而不是默默囤积。

#### 核查与边界

- 浏览器发送端可用 `ws.bufferedAmount` 查看已调用 `send()`、尚未实际发往网络的字节数。 业务应设高水位和低水位：超过高水位就暂停截图、行情或进度更新，等降到低水位再恢复；支持时可监听 `bufferedamountlow`，否则用受控定时检查，不要在 `bufferedAmount` 很大时继续塞图片。

浏览器接收端也要控制渲染频率，消息到达很快但 DOM 每秒只能流畅更新有限次数，可用 `requestAnimationFrame` 合并最新状态。核心原则是区分“必须逐条交付的指令”和“只看最新值”的遥测，后者允许覆盖旧值。

服务端同样要限制每个连接的发送队列字节数和数量。Node.js 可看底层 socket 的 `writableLength`、检查 `ws.bufferedAmount` 与发送回调；Go 的 `send` channel 有界，写循环设写截止；Python 用有界 `asyncio.Queue` 和发送超时。

慢消费者达到阈值后可先发送一条控制原因并 Close `1013`/自定义码，再等待短时间；仍不合作就强制断开。强制断开前要记录用户、连接 ID、队列长度与最后进展，防止把网络正常抖动误判为恶意。

```javascript
// 广播队列以“字节预算”而非仅消息条数计费，慢连接被隔离
const HIGH_WATER = 512 * 1024;
function safeSend(conn, payload, { coalescible = false } = {}) {
  const size = Buffer.byteLength(payload);
  if (conn.queueBytes + size > HIGH_WATER) {
    if (coalescible) conn.latestSnapshot = payload; // 仅保留最新可覆盖状态
    else conn.close(1013, "slow-consumer");
    return false;
  }
  conn.queueBytes += size;
  conn.socket.write(payload, () => { conn.queueBytes -= size; flushSnapshot(conn); });
  return true;
}
```

- 广播扇出还要做优先级与批处理：把同一房间同一毫秒的状态合并成一条，减少小包与重复序列化；对审计事件、支付指令和聊天消息保留顺序，对光标、行情、在线人数等允许丢旧值。 服务端不要在主线程同步 `JSON.stringify` 一百次，可序列化一次再复用只读 Buffer；但不同连接若压缩上下文独立，必须分别压缩。

下游数据库或业务服务变慢时，也要限制读取它的速率，防止网关内存成为无限缓冲池。压测应加入故意不读数据的慢消费者，验证系统只牺牲该连接而不是全站 OOM。
### 第 23 课 `【进阶精通】` Nginx / Caddy / 云 LB 反向代理必配清单
#### 核心内容

**一句话：Nginx / Caddy / 云 LB 反向代理必配清单。**

- WebSocket 经过反向代理时，代理必须把客户端的 Upgrade 与 Connection 头传到上游，并维持长连接。 Nginx 默认是 HTTP/1.0 上游和 60 秒读超时，直接代理常表现为“握手 400/502”或“每 60 秒无原因断开”。
#### 核查与边界

- 常见配置是先定义 Upgrade 映射，再在 location 中启用 HTTP/1.1、转发 Upgrade、保留客户端 IP 与 Host、把读写超时设得比心跳周期更长，并在 TLS 入口配置证书与安全协议。 重载 Nginx 前用配置检查，灰度观察 101 状态与 400/502 比例。

```nginx
map $http_upgrade $connection_upgrade {
    default upgrade;
    ''      close;
}

server {
    listen 443 ssl http2;
    server_name ws.example.com;
    # ssl_certificate / ssl_certificate_key 由正规证书管理配置

    location /ws {
        proxy_pass http://ws_backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection $connection_upgrade;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_buffering off;
        proxy_read_timeout 360s;
        proxy_send_timeout 360s;
        proxy_connect_timeout 5s;
    }
}
```

- 超时要成组设计：客户端若 25 秒发一次应用心跳或服务端 Ping，代理读超时可设 `360s`，后端读截止约 70 秒，排队与写超时明确；任何一层比心跳更短都会产生周期性断开。 不要把 `proxy_read_timeout` 设无限大，否则死连接永不清理。
- 云负载均衡还要确认协议类型支持 WebSocket/TCP 透传、空闲超时、连接数配额、健康检查与 TLS 终止位置；若在 LB 终止 TLS，后端私有网络仍要应用认证与 Origin/来源约束。 Caddy 通常能自动处理 Upgrade，但同样要核对超时、TLS、路由与上游健康。

- 容量调优先看文件描述符：每个连接至少占一个 FD，TLS、日志与上游连接还会增加；`worker_connections`、系统 `ulimit -n`、Nginx `worker_rlimit_nofile` 要在留余量后匹配，不能只把一个数字拉满。
- 再看内核监听队列、TCP 内存与端口、反向代理缓冲区、CPU TLS 握手与日志磁盘。

不要盲抄一堆 sysctl；先压测连接建立、稳态心跳、重连风暴、广播扇出与慢消费者，按瓶颈调整。若使用粘性会话（sticky session），它只能让同一客户端回到同一后端，不能解决多节点房间广播；下一课需要分布式路由与共享状态。想系统掌握 Nginx 配置，可阅读[Nginx_从零到求职完整教程](../nginx-zero-to-job/Nginx_从零到求职完整教程.html)。
### 第 24 课 `【进阶精通】` 多节点水平扩展：Redis Pub/Sub、Streams 与在线态去重
**一句话：多节点水平扩展：Redis Pub/Sub、Streams 与在线态去重。**

- 单机用 `Map<roomId, Set<conn>>` 广播在进程重启或增加第二台网关后立即失效：房间用户 A 在节点 1，用户 B 在节点 2，节点 1 只遍历自己的内存集合，B 永远收不到。 水平扩展要把“连接活在哪个节点”和“消息发给整个房间”分开。
- 常见架构是：负载均衡把客户端分配到无状态或轻状态网关；每个网关本地维护连接与写队列；消息通过 Redis Pub/Sub、Redis Streams 或 NATS 等消息系统路由到所有节点；各节点只向自己持有的订阅连接投递。 粘性会话可减少重连抖动，但不是跨节点广播的解决方案。

- Redis Pub/Sub 是低延迟、即发即收的频道广播，节点订阅房间频道或统一网关频道；订阅者离线时消息不会等待，因此它适合临时通知、在线状态和可丢的实时信号，不适合要求不丢的审计与离线补偿。
- Redis Streams 有消息 ID、消费组、阻塞读取和 pending 重放，可支持有状态消费与断点恢复，但会带来存储、清理、重复消费与消费组管理。

NATS 的主题与队列组适合大规模路由，不同产品有持久化与投递语义差异；无论选哪种，都要明确 at-most-once、at-least-once 或业务幂等，不能把“消息总线”当作天然事务。

```text
客户端 A ─┐                         ┌─ 网关 1 ── 本地连接 A
          ├─ Nginx / 云 LB ─────────┤
客户端 B ─┘                         └─ 网关 2 ── 本地连接 B
                                           │
                          ┌────────────────┴────────────────┐
                          │ Redis Pub/Sub 或 Streams / NATS  │
                          │ 消息 ID + 房间 + 游标 + 去重窗口  │
                          └─────────────────────────────────┘
```

- 在线态也要去重。 一个用户可能手机和网页同时在线，不能只用 `userId` 覆盖式写入；可记录 `presence:{userId}` 集合，成员包含 nodeId + connectionId，TTL 定期续租，节点崩溃后由租约过期清理。
- 内存 `Map` 只做本地快速索引，Redis 或数据库保存共享会话与房间路由的最终视图。

广播消息携带全局唯一 `messageId` 和房间 `seq`，同一节点内部也保留短时去重表，防止重试或跨频道重复投递导致客户端收到两条。发送用户消息前在服务端重新检查房间权限，不能信任任意节点转发的 `senderId`。

- 发布到总线的消息要轻量，最好只发序列化后的业务信封、房间和目标游标，不要把每个节点的连接对象或秘密广播出去。 带压缩的节点若压缩上下文独立，网关收到原始压缩流不能直接复用；应传未压缩的规范化信封，由各节点按连接策略编码。 发布失败、重复、延迟与积压要暴露指标，断线重连后客户端按游标补拉。
- 若想理解 Redis 数据结构与集群运维，可衔接[Redis与后端开发零基础到精通完整教程（全68课）](../redis-zero-to-job/Redis与后端开发零基础到精通完整教程（全68课）.html)。
### 第 25 课 `【进阶精通】` 可观测性与线上排障实战
**一句话：可观测性与线上排障实战。**

- WebSocket 故障常被描述成“连不上”“总掉线”“消息延迟”，这些都不是可行动指标。
- 至少要采集：当前活跃连接数、建连速率与成功率、握手拒绝原因（Origin、鉴权、限流、协议）、正常/异常断连码分布、每连接入站/出站消息数与字节、心跳 RTT、发送队列与 `bufferedAmount` 水位、慢消费者踢除数、消息端到端延迟 P50/P95/P99、房间广播扇出耗时、跨节点总线积压与重复丢弃数。
- 连接数按用户、租户、节点和版本分桶，避免高基数标签把监控系统撑爆。

- 延迟不要只看平均值。 P99 表示 99% 的请求低于该值，能暴露少数慢连接；服务端处理耗时应拆成接收排队、鉴权、解析/校验、业务处理、总线转发、写缓冲和网络等待。
- 指标之外还要有结构化日志：连接 ID、用户内部 ID 的哈希、节点、房间、消息类型、大小、关闭码与关联追踪 ID；绝不打 Token、Cookie、密码、完整聊天内容。 发布、扩容、证书轮换、代理改超时都要在时间轴上标注，排障时先看时间相关性，再钻具体连接。

- 线上排查按层次：先看 LB/Nginx 的 101、400、502、连接数与超时；再看网关连接表、心跳和关闭码；接着看消息队列与跨节点延迟；最后才抓包分析 RFC 帧或 TLS。 抓包只能针对自有授权环境，并确保 TLS 解密材料不泄露；对生产优先使用采样日志与协议内可观测事件。
- 火焰图/性能剖析用于定位 JSON 解析、压缩、序列化、GC、锁竞争或同步广播；但连接内存持续增长时要先查监听器、定时器、房间集合和发送队列是否泄漏。

想深入剖析工具与线上节奏，可阅读[服务端性能调优_可观测性与线上排障实战_Profiling_GC_eBPF教程](../backend-perf-troubleshooting-course/服务端性能调优_可观测性与线上排障实战_Profiling_GC_eBPF教程.html)。

| 症状 | 首选证据 | 常见根因 | 修复方向 |
| :--- | :--- | :--- | :--- |
| 每 60 秒断一次 | Nginx/LB 空闲超时、最后帧时间 | 心跳周期大于代理超时 | 25–30 秒心跳 + 代理超时高于心跳 |
| 重连后收不到 | 节点路由、房间订阅、游标 | 状态只在旧节点内存；未重新订阅 | 共享路由、恢复游标、退避 Jitter |
| 少数用户延迟高 | 队列长度、busy、P99、节点资源 | 慢消费者或单连接写阻塞 | 有界队列、合并快照、隔离慢连接 |
| 内存不断涨 | 连接数、队列字节、堆/GC、定时器 | 无限队列、监听器/定时器泄漏 | 上限、关闭清理、压测验证 |
| 多节点重复消息 | 消息 ID、房间 seq、总线日志 | 重试重复、扇出策略错误 | 幂等 ID、游标与去重缓存 |
### 第 26 课 `【求职考证】` 毕业实战：零依赖迷你 WS 架构与面试 8 连问
**一句话：毕业项目是把前面所有知识合成一个可解释的小系统，而不是堆框架。**

- 目标：Node.js 仅用 `http`、`crypto`、`util` 内置模块实现 RFC 6455 握手、文本帧解析、掩码校验、Ping/Pong、Close 与房间广播；房间表有界；每条消息先限流、再检查大小和 UTF-8、再解析 JSON 与 Schema、最后做房间 ACL；客户端至少有指数退避、应用心跳、发送队列与 ACK；部署在 Nginx 后能保持连接；再加一层可选的 Redis 跨节点路由与指标。
- 附录 C 给出可直接运行的零依赖实验服务与浏览器客户端骨架，你要能逐行解释为什么顺序不能颠倒。

- 建议用三个验收脚本场景代替空泛测试：第一，普通客户端握手后发送文本，服务返回同样内容并在 Ping 后回 Pong；第二，故意发送超长/非法 UTF-8/未掩码客户端帧，服务必须按 `1009/1007/1002` 关闭且不崩溃；第三，开两个房间客户端，确认跨房间消息被 ACL 拒绝，节点重启后客户端退避重连并补拉游标。
- 再把 Nginx 空闲超时缩短做一次故障演练，观察心跳如何避免 60 秒误断。 所有演练只在本机或授权测试环境。

面试 8 连问与高质量回答要点：

1. **为什么 WebSocket 不直接等于 TCP？** TCP 提供字节流，WebSocket 在其上定义 HTTP Upgrade、消息边界、文本/二进制帧、控制帧、掩码与关闭语义；应用还要自己解决鉴权、重连与业务协议。
2. **SSE 与 WebSocket 怎么选？** 单向服务端流、文本事件、自动重连选 SSE；双方频繁主动消息、二进制和自定义控制选 WebSocket；具体看代理、运维和丢包语义。
3. **`Sec-WebSocket-Accept` 怎么算，为什么用 SHA-1？** Key 拼固定 GUID，SHA-1 后 Base64；SHA-1 只用于握手确定性证明，不用于密码或签名。
4. **客户端为什么必须掩码，服务端为什么不掩码？** RFC 6455 规定的方向规则用于限制恶意代理/缓存误解；掩码不是加密，XOR 四字节循环，收到错误方向应报协议错误。
5. **如何处理断线不丢消息？** 有界发送队列、ACK、唯一 ID、服务端幂等、房间游标补拉、指数退避 Jitter；区分业务可覆盖最新值与必须逐条消息。
6. **CSWSH 怎么防？** 严格 Origin 白名单、同站安全 Cookie 或短期一次性票据、握手鉴权与后续 ACL、禁止长期 JWT 放 URL，并记录拒绝原因不记敏感值。
7. **慢消费者如何不影响其他连接？** `bufferedAmount`/写缓冲水位、字节队列上限、合并可覆盖状态、隔离或断开慢连接，广播扇出与上游背压。
8. **单机 Map 为什么不能直接扩多节点？** 连接与房间状态在各自进程；要用 Pub/Sub/Streams/NATS 路由、共享在线态租约、消息 ID 去重、游标补拉，粘性会话不能替代跨节点广播。

把这 8 问用“定义—机制—风险—取舍”四步回答，比背术语更能通过面试。真正精通不是能写最强框架，而是能说明每条连接为什么存在、何时关闭、消息从哪里来、失败后会怎样、如何证明系统在压力下仍然可控。

#### Lv1｜零基础最小版（10 分钟跑通）

**做什么**：用 Node 标准库写一个最小 RFC 6455 握手与文本帧编码器，并故意输入错握手头验证 400 分支。

最低版本：`Node.js 22 LTS`（以 Node 官方文档为准）。建目录并创建文件：

```bash
mkdir ws-protocol && cd ws-protocol
```

完整代码 `ws_core.mjs`：

```js
import crypto from "node:crypto";
import assert from "node:assert/strict";

const GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11";

export function acceptKey(key) {
  // RFC 6455 要求把客户端 Key 拼接固定 GUID 后做 SHA-1 再 Base64
  return crypto.createHash("sha1").update(key + GUID, "ascii").digest("base64");
}

export function encodeText(text) {
  const payload = Buffer.from(text, "utf8");
  // 浏览器发来的单帧可能超过 125 字节，126/127 必须写扩展长度而非硬截断
  if (payload.length < 126) {
    return Buffer.concat([Buffer.from([0x81, payload.length]), payload]);
  }
  if (payload.length <= 0xffff) {
    const header = Buffer.alloc(4);
    header[0] = 0x81;
    header[1] = 126;
    header.writeUInt16BE(payload.length, 2);
    return Buffer.concat([header, payload]);
  }
  const header = Buffer.alloc(10);
  header[0] = 0x81;
  header[1] = 127;
  header.writeBigUInt64BE(BigInt(payload.length), 2);
  return Buffer.concat([header, payload]);
}

export function validateUpgrade(headers) {
  const key = String(headers["sec-websocket-key"] || "");
  const version = String(headers["sec-websocket-version"] || "");
  // 缺 Upgrade、Connection、版本或 Key 必须统一 400，不能继续返回 101
  if (
    String(headers.upgrade).toLowerCase() !== "websocket" ||
    !String(headers.connection).toLowerCase().includes("upgrade") ||
    version !== "13" || key.length !== 24
  ) return { ok: false, status: 400 };
  return { ok: true, accept: acceptKey(key) };
}

const good = validateUpgrade({
  upgrade: "websocket", connection: "keep-alive, Upgrade",
  "sec-websocket-version": "13", "sec-websocket-key": "dGhlIHNhbXBsZSBub25jZQ==",
});
assert.equal(good.accept, "s3pPLMBiTxaQ9kYGzzhZRbK+xOo=");
const frame = encodeText("你好");
assert.equal(frame[0], 0x81);
console.log(JSON.stringify({ handshake: good.ok, payloadBytes: frame.length - 2 }));
```

运行命令：`node ws_core.mjs`

预期输出：

```json
{"handshake":true,"payloadBytes":6}
```

**故意改错**：把版本号改成 `12`，`validateUpgrade` 返回 `status:400` 而不是继续升级；原因是 RFC 6455 只接受版本 13；修法：保留 400 响应与 `Connection: close`，并记录握手失败原因而不建立连接对象。

#### Lv2｜进阶升级（正规大厂目录结构）

```text
realtime-hub/
├── src/gateway/{auth,handshake,rooms,heartbeat}/
├── src/protocol/{frame,close-code,utf8}.js
├── src/adapters/{redis-presence,metrics}.js
├── tests/{protocol,load,reconnect}/
├── deploy/{Dockerfile,service.yaml}
└── .github/workflows/realtime.yml
```

| 层 | 职责 | 失败边界 |
|---|---|---|
| Protocol | 握手、掩码、长度、UTF-8 | 非法帧立即 1002/1007 |
| Gateway | 连接、订阅、心跳与背压 | 慢连接不拖垮广播循环 |
| Adapter | 跨实例 presence 与指标 | Redis 故障时本地降级有界 |

关键增量 `src/gateway/room-broadcast.js`：探测背压、限制排队字节并清理断连订阅。

```js
export class RoomHub {
  constructor({ highWaterBytes = 64 * 1024, maxQueuedBytes = 512 * 1024 } = {}) {
    this.rooms = new Map();
    this.limits = { highWaterBytes, maxQueuedBytes };
  }

  join(room, client) {
    const members = this.rooms.get(room) ?? new Set();
    members.add(client);
    this.rooms.set(room, members);
    // close 只清理集合一次，避免重连残留幽灵订阅继续收消息
    client.once("close", () => this.leave(room, client));
  }

  leave(room, client) {
    const members = this.rooms.get(room);
    members?.delete(client);
    if (members?.size === 0) this.rooms.delete(room);
  }

  broadcast(room, frame) {
    for (const client of this.rooms.get(room) ?? []) {
      if (client.destroyed) continue;
      // 超过排队上限就断开慢连接，不能让一个客户端拖垮整个房间
      if (client.writableLength > this.limits.maxQueuedBytes) {
        client.destroy();
        continue;
      }
      client.write(frame);
      if (client.writableLength > this.limits.highWaterBytes) {
        client.pause();
        client.once("drain", () => client.resume());
      }
    }
  }
}
```

#### Lv3｜准上线加固门禁（5 项）

- **握手与来源**：升级前校验方法、HTTP 版本、`Upgrade/Connection/Version/Key` 完整组合，Origin 与登录态走白名单；失败明确 400，未授权 403，不在握手阶段建立可写房间对象。
- **协议与帧安全**：客户端掩码必须存在，控制帧长度与 FIN 合法，文本帧严格 UTF-8，未知 opcode 与超限控制帧返回 1002；关闭码区分 1000/1008/4003，鉴权失败不自动无脑重连。
- **背压与心跳**：每连接有发送队列/缓冲阈值，慢消费者暂停或断开；心跳定时器与连接解绑，服务端可设读取上限并处理半包，心跳写前检查 destroyed，断开后释放计时器和房间集合。
- **安全与可观测**：房间与用户由服务端鉴权映射，客户端订阅 ID 不能越权；日志记录连接哈希、room 哈希、关闭码、重连原因与队列水位，不写消息正文和令牌。
- **CI 与回滚**：流水线跑协议黄金帧、半包、非法 UTF-8、背压与重连测试；版本化部署并支持连接排空，灰度流量只给新实例，失败时停止升级并回滚旧版本，同时保留 1001 迁移关闭码。
- **可测验收**：① 黄金握手、126/127 扩展长度与分片帧全部通过，非法版本/帧返回预期状态；② 单个慢客户端不阻塞房间广播，断开后可重连恢复订阅且重复消息按序去重。
- 简历量化句：实现零依赖 WebSocket 网关，支撑 5000 并发连接与 1200 消息/秒，P95 广播延迟 60 ms，慢消费者隔离后其他连接延迟波动低于 5%。

## 附录

### 附录 A `【进阶精通】` RFC 6455 关闭码、Opcode 与 Nginx 一页速查表

#### 关闭码速查

| 关闭码 | 名称 / 含义 | 常见触发 | 客户端动作 / 边界 |
| :--- | :--- | :--- | :--- |
| `1000` | Normal Closure | 用户主动退出、正常结束 | 不自动重连，完成本地清理 |
| `1001` | Going Away | 服务端发布、停机、浏览器离页 | 可退避重连；服务端必须排空 |
| `1002` | Protocol Error | 帧格式、RSV、Opcode、掩码方向错误 | 修复协议实现，不盲目重连 |
| `1003` | Unsupported Data | 收到仅支持二进制/文本中不支持的类型 | 按业务约定拒绝 |
| `1004` | Reserved | 历史保留，RFC 6455 未定义语义 | 不要主动发送 |
| `1005` | No Status Received | 本地观察：Close 帧没有状态码 | 仅观察，禁止线路上主动发送 |
| `1006` | Abnormal Closure | 未收到 Close 就断开，由协议栈本地合成 | 仅本地观察，加强心跳与排障 |
| `1007` | Invalid Frame Payload Data | 非法 UTF-8 或数据格式不符 | 严格解码失败时关闭 |
| `1008` | Policy Violation | 未授权、违规、限流后仍持续违规 | 记录简短原因；认证问题先刷新身份 |
| `1009` | Message Too Big | 单帧、累计分片或解压后超限 | 发送前有界，早拒绝防 OOM |
| `1010` | Mandatory Extension | 客户端无法协商服务器要求扩展 | 检查扩展支持 |
| `1011` | Internal Error | 服务端未预期异常 | 不泄露堆栈；修复后重试 |
| `1012` | Service Restart | 服务重启（历史语义见 RFC 版本） | 可退避重连，以当前规范为准 |
| `1013` | Try Again Later | 临时过载、迁移、稍后重试 | 指数退避 + Jitter |
| `1014` | Bad Gateway | 网关得到无效上游响应（RFC 6455 后续分配） | 排障代理与上游，不作为普通业务码 |
| `1015` | TLS Handshake | 本地观察 TLS 失败 | 仅观察，禁止主动发送 |
| `4000–4999` | 应用自定义 | 登录过期、会话被顶、房间关闭 | 文档化是否可恢复及重连条件 |

#### Opcode 与长度速查

| Opcode | 名称 | FIN/长度规则 | 用途 |
| :--- | :--- | :--- | :--- |
| `0x0` | Continuation | 不能作为新消息首帧；FIN=1 结束分片 | 续接文本或二进制消息 |
| `0x1` | Text | 载荷必须是合法 UTF-8；可 FIN=0 分片 | JSON 信封、文本聊天 |
| `0x2` | Binary | 任意业务字节，应用自行定义头 | 图片、音频、Protobuf |
| `0x3–0x7` | 保留 | 当前规范未定义 | 未协商自定义扩展时拒绝 |
| `0x8` | Close | 控制帧：FIN=1，载荷 ≤125 字节 | 双向关闭握手 |
| `0x9` | Ping | 控制帧：FIN=1，载荷 ≤125 字节 | 服务端探活，客户端自动 Pong |
| `0xA` | Pong | 控制帧：FIN=1，载荷 ≤125 字节 | 回应 Ping，或作为单向心跳 |
| `0xB–0xF` | 保留控制 | 未定义 | 拒绝，不要当成业务消息 |

#### Nginx 必配核对

| 项目 | 必配 / 核对 | 失败表现 |
| :--- | :--- | :--- |
| `proxy_http_version 1.1` | 上游使用 HTTP/1.1 | Upgrade 失败、400/502 |
| `proxy_set_header Upgrade $http_upgrade` | 透传 Upgrade 头 | 后端看不到升级请求 |
| `proxy_set_header Connection $connection_upgrade` | 用 map 写入 upgrade/close | 连接被当普通请求关闭 |
| `proxy_read_timeout` / `proxy_send_timeout` | 高于心跳周期，且有界 | 默认 60 秒无解释断线 |
| TLS 与证书 | 生产入口 `wss://`，证书正确轮换 | 混合内容、浏览器拒绝、握手失败 |
| `proxy_buffer` / 日志 | 不把 Token 查询串写日志 | 凭证泄露，监控高基数 |
| `ulimit -n` / `worker_connections` | 大于目标连接数并留余量 | EMFILE、accept 失败 |

### 附录 B `【进阶精通】` 10 道折叠自测问答

<details>
<summary>1. 什么时候应该优先选 SSE 而不是 WebSocket？</summary>
当消息主要是服务端向客户端单向流动，尤其是 AI 逐字输出、日志或事件流时，SSE 复用 HTTP、自动重连、文本事件清晰，维护成本低。只有客户端需要频繁主动上行、二进制或自定义双向控制时，WebSocket 的额外工程成本才更值得。
</details>

<details>
<summary>2. 为什么心跳能解决“连接看似开着”的问题？</summary>
移动网络切换或 NAT 过期时，TCP 对象可能仍存在但双方已无法收到数据。Ping/Pong 或应用层心跳让双方用可预期的小消息验证双向路径；超时后主动关闭旧连接、清理资源并触发退避重连，避免对死连接继续堆积写缓冲。
</details>

<details>
<summary>3. 退避为什么必须加入 Jitter？</summary>
服务端重启会让大量客户端同时断开。若所有客户端都按固定 1、2、4 秒重连，它们会在同一毫秒再次冲击入口。Full Jitter 在上限内随机分散等待，配合最大窗口与认证失败不重试，可避免重连风暴。
</details>

<details>
<summary>4. ACK 和 WebSocket 的 TCP 保证有什么不同？</summary>
TCP 只保证当前连接内已收到的字节按序可靠；它不能证明业务持久化、跨断线重发或对端处理成功。ACK 是应用层确认，必须明确“已接收/已校验/已持久化”哪一级，并与唯一消息 ID、幂等、重试和去重配合。
</details>

<details>
<summary>5. 为什么限流必须在 JSON.parse 之前？</summary>
JSON 解析本身会消耗 CPU 与内存，超深嵌套和超大字符串可能造成拒绝服务。先按连接、用户和 IP 对原始字节做速率与大小限制，超限直接拒绝，再严格 UTF-8、解析 JSON、校验 Schema，顺序不能反。
</details>

<details>
<summary>6. CSWSH 的根因和防线是什么？</summary>
浏览器可能从恶意站点发起 WebSocket 并携带目标站 Cookie，而 WebSocket 握手不自动受同源策略保护。服务端必须校验 Origin 白名单，使用安全 Cookie 或短期一次性票据，并在连接后持续做 ACL；长期 JWT 绝不能放 URL 查询串。
</details>

<details>
<summary>7. RFC 帧里客户端和服务端的 MASK 规则为什么相反？</summary>
RFC 6455 规定客户端到服务端的所有帧必须 MASK=1，服务端到客户端必须 MASK=0。它用于限制代理/缓存被恶意字节流误解，不是内容加密。Masking-Key 是 4 字节随机值，载荷逐字节 XOR 循环使用。
</details>

<details>
<summary>8. 7 bit、16 bit、64 bit 长度字段如何判断？</summary>
长度 0–125 直接写入 7 bit；126 表示后面跟 2 字节大端无符号长度；127 表示后面跟 8 字节大端长度且最高位必须为 0。解析时还要检查缓冲是否完整、是否超过业务上限、是否使用最短编码，防止巨大声明导致内存分配。
</details>

<details>
<summary>9. permessage-deflate 有哪些代价？</summary>
它通过 RFC 7692 协商压缩，节省流量但消耗 CPU、增加连接内存与上下文状态；解压后大小必须受限以防 ZIP Bomb，秘密与攻击者可控输入进入同一压缩上下文还可能带来 BREACH 风险。高敏连接可关闭压缩。
</details>

<details>
<summary>10. 多节点 WebSocket 为什么不能只靠粘性会话？</summary>
粘性会话只能让同一客户端回到同一网关，房间成员仍可能分布在不同节点。必须用 Redis Pub/Sub、Streams 或 NATS 把广播路由到各节点，并用全局消息 ID、房间游标、在线态租约和去重缓存保证一致；粘性会话不能替代分布式广播。
</details>

### 附录 C `【进阶精通】` 完整可跑、零外部依赖代码实验室

#### C-1 Node.js 原生 `http` 最小 RFC 6455 文本 Echo / 房间服务

- 保存为 `mini-ws-server.cjs`，用 Node.js 22+ 执行 `node mini-ws-server.cjs`，然后访问 `ws://localhost:8080/ws?room=demo`。
- 它只用内置 `http`、`crypto`、`util`，实现握手、掩码校验、7/16/64 位长度解析、控制帧、分片重组、严格 UTF-8、心跳和同房间广播；它是学习与本地实验代码，生产仍需接入真实认证、持久化消息总线、指标、压缩与压测。

```javascript
const http = require("node:http");
const crypto = require("node:crypto");
const { TextDecoder } = require("node:util");

const GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11";
const MAX_PAYLOAD = 64 * 1024;
const decoder = new TextDecoder("utf-8", { fatal: true });
const clients = new Set();

class ProtocolError extends Error {
  constructor(code, message) {
    super(message);
    this.code = code;
  }
}

function acceptValue(key) {
  return crypto.createHash("sha1").update(key + GUID, "ascii").digest("base64");
}

function encodeFrame(opcode, payload, fin = true) {
  const len = payload.length;
  let header;
  if (len <= 125) {
    header = Buffer.from([(fin ? 0x80 : 0) | opcode, len]);
  } else if (len <= 65535) {
    header = Buffer.alloc(4);
    header[0] = (fin ? 0x80 : 0) | opcode;
    header[1] = 126;
    header.writeUInt16BE(len, 2);
  } else {
    header = Buffer.alloc(10);
    header[0] = (fin ? 0x80 : 0) | opcode;
    header[1] = 127;
    header.writeBigUInt64BE(BigInt(len), 2);
  }
  return Buffer.concat([header, payload]);
}

function parseClientFrame(buffer) {
  if (buffer.length < 2) return null;
  const first = buffer[0];
  const second = buffer[1];
  if ((first & 0x70) !== 0) throw new ProtocolError(1002, "rsv-not-allowed");
  if ((second & 0x80) === 0) throw new ProtocolError(1002, "client-must-mask");
  const fin = (first & 0x80) !== 0;
  const opcode = first & 0x0f;
  let length = second & 0x7f;
  let offset = 2;

  if (length === 126) {
    if (buffer.length < 4) return null;
    length = buffer.readUInt16BE(2);
    offset = 4;
    if (length < 126) throw new ProtocolError(1002, "non-minimal-length");
  } else if (length === 127) {
    if (buffer.length < 10) return null;
    const big = buffer.readBigUInt64BE(2);
    if (big > (1n << 63n) - 1n || big < 65536n) {
      throw new ProtocolError(1002, "bad-64bit-length");
    }
    if (big > BigInt(MAX_PAYLOAD)) throw new ProtocolError(1009, "too-big");
    length = Number(big);
    offset = 10;
  }
  if (length > MAX_PAYLOAD) throw new ProtocolError(1009, "too-big");
  if (buffer.length < offset + 4 + length) return null;

  const mask = buffer.subarray(offset, offset + 4);
  offset += 4;
  const payload = Buffer.allocUnsafe(length);
  for (let i = 0; i < length; i += 1) payload[i] = buffer[offset + i] ^ mask[i & 3];
  return { fin, opcode, payload, total: offset + length };
}

function sendClose(socket, code, reason) {
  if (socket.destroyed) return;
  const reasonBytes = Buffer.from(reason || "", "utf8").subarray(0, 123);
  const payload = Buffer.alloc(2 + reasonBytes.length);
  payload.writeUInt16BE(code, 0);
  reasonBytes.copy(payload, 2);
  socket.write(encodeFrame(0x8, payload));
  socket.end();
}

function isValidCloseCode(code) {
  return (code >= 1000 && code <= 1014 &&
    code !== 1004 && code !== 1005 && code !== 1006) ||
    (code >= 3000 && code <= 4999);
}

function sendJson(conn, object) {
  if (!conn.socket.destroyed) {
    conn.socket.write(encodeFrame(0x1, Buffer.from(JSON.stringify(object), "utf8")));
  }
}

function broadcast(room, object) {
  const frame = encodeFrame(0x1, Buffer.from(JSON.stringify(object), "utf8"));
  for (const conn of clients) if (conn.room === room && !conn.socket.destroyed) conn.socket.write(frame);
}

function handleText(conn, payload) {
  let text;
  try {
    text = decoder.decode(payload);
  } catch {
    return sendClose(conn.socket, 1007, "invalid-utf8");
  }
  let message;
  try {
    message = JSON.parse(text);
  } catch {
    return sendJson(conn, { type: "error", reason: "bad-json" });
  }
  if (!message || typeof message !== "object" || Array.isArray(message)) {
    return sendJson(conn, { type: "error", reason: "bad-object" });
  }
  if (message.type === "ping") {
    return sendJson(conn, { type: "pong", id: message.id || null, ts: Date.now() });
  }
  if (message.type !== "chat" || typeof message.text !== "string" ||
      message.text.length === 0 || message.text.length > 1000) {
    return sendJson(conn, { type: "error", reason: "bad-schema" });
  }
  broadcast(conn.room, {
    type: "chat",
    room: conn.room,
    text: message.text,
    serverTs: Date.now()
  });
}

const server = http.createServer((req, res) => {
  res.writeHead(426, { "Content-Type": "text/plain; charset=utf-8" });
  res.end("请通过 WebSocket 连接 /ws");
});

server.on("upgrade", (req, socket, head) => {
  const key = req.headers["sec-websocket-key"];
  const version = req.headers["sec-websocket-version"];
  const upgrade = String(req.headers.upgrade || "").toLowerCase();
  const connection = String(req.headers.connection || "")
    .toLowerCase().split(/\s*,\s*/);
  const origin = req.headers.origin;
  const originOk = !origin ||
    /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(origin);

  if (req.method !== "GET" || upgrade !== "websocket" ||
      !connection.includes("upgrade") || version !== "13" ||
      typeof key !== "string" || Buffer.from(key, "base64").length !== 16) {
    socket.write("HTTP/1.1 400 Bad Request\r\nConnection: close\r\n\r\n");
    socket.destroy();
    return;
  }
  if (!originOk) {
    socket.write("HTTP/1.1 403 Forbidden\r\nConnection: close\r\n\r\n");
    socket.destroy();
    return;
  }

  let url;
  try {
    url = new URL(req.url, "http://localhost");
  } catch {
    socket.write("HTTP/1.1 400 Bad Request\r\nConnection: close\r\n\r\n");
    socket.destroy();
    return;
  }
  const room = url.searchParams.get("room") || "lobby";
  if (!/^[a-z0-9_-]{1,32}$/.test(room)) {
    socket.write("HTTP/1.1 400 Bad Request\r\nConnection: close\r\n\r\n");
    socket.destroy();
    return;
  }

  socket.write([
    "HTTP/1.1 101 Switching Protocols",
    "Upgrade: websocket",
    "Connection: Upgrade",
    `Sec-WebSocket-Accept: ${acceptValue(key)}`,
    "", ""
  ].join("\r\n"));
  socket.setNoDelay(true);

  if (head.length > MAX_PAYLOAD + 14) {
    sendClose(socket, 1009, "buffer-too-big");
    return;
  }

  const conn = { socket, room, alive: true };
  clients.add(conn);
  let buffer = Buffer.from(head);
  let fragments = [];
  let fragmentOpcode = 0;
  let fragmentBytes = 0;

  const heartbeat = setInterval(() => {
    if (!conn.alive) {
      socket.destroy();
      return;
    }
    conn.alive = false;
    if (!socket.destroyed) socket.write(encodeFrame(0x9, Buffer.from("hb")));
  }, 25_000);

  function cleanup() {
    clearInterval(heartbeat);
    clients.delete(conn);
  }

  socket.on("close", cleanup);
  socket.on("error", cleanup);
  socket.on("data", (chunk) => {
    if (buffer.length + chunk.length > MAX_PAYLOAD + 14) {
      sendClose(socket, 1009, "buffer-too-big");
      return;
    }
    buffer = Buffer.concat([buffer, chunk]);
    try {
      while (true) {
        const frame = parseClientFrame(buffer);
        if (!frame) break;
        buffer = buffer.subarray(frame.total);

        if (frame.opcode >= 8) {
          if (!frame.fin || frame.payload.length > 125) {
            throw new ProtocolError(1002, "bad-control-frame");
          }
          if (frame.opcode === 0x8) {
            if (frame.payload.length === 1) {
              throw new ProtocolError(1002, "bad-close-payload");
            }
            if (frame.payload.length >= 2) {
              const code = frame.payload.readUInt16BE(0);
              if (!isValidCloseCode(code)) {
                throw new ProtocolError(1002, "bad-close-code");
              }
              try {
                decoder.decode(frame.payload.subarray(2));
              } catch {
                throw new ProtocolError(1007, "invalid-close-reason");
              }
            }
            return sendClose(socket, frame.payload.length >= 2
              ? frame.payload.readUInt16BE(0)
              : 1000, "");
          }
          if (frame.opcode === 0x9) socket.write(encodeFrame(0xA, frame.payload));
          if (frame.opcode === 0xA) conn.alive = true;
          if (frame.opcode !== 0x8 && frame.opcode !== 0x9 && frame.opcode !== 0xA) {
            throw new ProtocolError(1002, "unknown-control");
          }
          continue;
        }

        if (frame.opcode === 0x1 || frame.opcode === 0x2) {
          if (fragmentOpcode !== 0) throw new ProtocolError(1002, "nested-fragment");
          if (frame.fin) {
            if (frame.opcode !== 0x1) return sendClose(socket, 1003, "text-only");
            handleText(conn, frame.payload);
          } else {
            fragmentOpcode = frame.opcode;
            fragments = [frame.payload];
            fragmentBytes = frame.payload.length;
          }
          continue;
        }

        if (frame.opcode === 0x0) {
          if (fragmentOpcode === 0) throw new ProtocolError(1002, "unexpected-continuation");
          fragmentBytes += frame.payload.length;
          if (fragmentBytes > MAX_PAYLOAD) throw new ProtocolError(1009, "fragment-too-big");
          fragments.push(frame.payload);
          if (frame.fin) {
            const whole = Buffer.concat(fragments);
            const opcode = fragmentOpcode;
            fragments = [];
            fragmentOpcode = 0;
            fragmentBytes = 0;
            if (opcode !== 0x1) return sendClose(socket, 1003, "text-only");
            handleText(conn, whole);
          }
          continue;
        }
        throw new ProtocolError(1002, "unknown-opcode");
      }
    } catch (error) {
      sendClose(socket, error.code || 1002, error.message || "protocol-error");
    }
  });
});

server.listen(8080, "127.0.0.1", () => {
  console.log("本地实验服务：ws://localhost:8080/ws?room=demo");
});
```


#### C-2 浏览器端 `RobustWSClient`：心跳、指数退避、ACK 与有界发送队列

- 这段类不依赖第三方库，可保存为 `robust-ws-client.js` 并在浏览器模块或控制台加载。 它使用应用层 `ping/pong`，因为浏览器 JavaScript 不暴露 RFC Ping 控制帧；`send()` 返回 Promise，服务端返回 `{type:"ack", payload:{id}}` 后才兑现。
- 真实应用还应把待发队列持久化、按业务区分可覆盖状态，并在 `stop()` 后拒绝所有未完成 Promise。

```javascript
class RobustWSClient {
  constructor(url, options = {}) {
    this.url = url;
    this.baseMs = options.baseMs || 500;
    this.maxMs = options.maxMs || 30000;
    this.ackTimeoutMs = options.ackTimeoutMs || 5000;
    this.heartbeatMs = options.heartbeatMs || 15000;
    this.heartbeatTimeoutMs = options.heartbeatTimeoutMs || 45000;
    this.maxQueue = options.maxQueue || 100;
    this.onMessage = options.onMessage || (() => {});
    this.onStatus = options.onStatus || (() => {});
    this.ws = null;
    this.stopped = true;
    this.attempt = 0;
    this.queue = [];
    this.lastSeen = Date.now();
    this.reconnectTimer = null;
    this.heartbeatTimer = null;
    this.retryTimer = null;
    this._online = () => { if (!this.stopped) this.reconnectNow(); };
    this._visibility = () => {
      if (!this.stopped && document.visibilityState === "visible") this.checkAlive();
    };
  }

  start() {
    if (!this.stopped) return;
    this.stopped = false;
    window.addEventListener("online", this._online);
    document.addEventListener("visibilitychange", this._visibility);
    this.connect();
  }

  stop(code = 1000, reason = "client-stop") {
    this.stopped = true;
    clearTimeout(this.reconnectTimer);
    clearInterval(this.heartbeatTimer);
    clearInterval(this.retryTimer);
    window.removeEventListener("online", this._online);
    document.removeEventListener("visibilitychange", this._visibility);
    if (this.ws && (this.ws.readyState === WebSocket.OPEN ||
                    this.ws.readyState === WebSocket.CONNECTING)) {
      this.ws.close(code, reason);
    }
    for (const item of this.queue.splice(0)) {
      item.reject(new Error("client-stopped"));
    }
  }

  makeId() {
    return globalThis.crypto?.randomUUID?.() ||
      `${Date.now().toString(36)}-${Math.random().toString(36).slice(2)}`;
  }

  connect() {
    if (this.stopped) return;
    clearTimeout(this.reconnectTimer);
    this.onStatus("connecting");
    const ws = new WebSocket(this.url);
    this.ws = ws;
    ws.onopen = () => {
      if (this.ws !== ws) return;
      this.attempt = 0;
      this.lastSeen = Date.now();
      this.onStatus("open");
      clearInterval(this.heartbeatTimer);
      this.heartbeatTimer = setInterval(() => this.heartbeat(ws), this.heartbeatMs);
      clearInterval(this.retryTimer);
      this.retryTimer = setInterval(() => this.retryAcks(), 1000);
      this.flush();
    };
    ws.onmessage = (event) => {
      if (this.ws === ws) this.handleMessage(event.data);
    };
    ws.onerror = () => {};
    ws.onclose = (event) => {
      if (this.ws !== ws) return;
      this.ws = null;
      clearInterval(this.heartbeatTimer);
      for (const item of this.queue) item.sentAt = 0;
      if (this.stopped) return;
      if (event.code === 1000) {
        this.onStatus("closed:1000");
        return;
      }
      if (event.code === 1008 || event.code === 4003) {
        this.onStatus("auth-error:" + event.code);
        return;
      }
      this.scheduleReconnect(event);
    };
  }

  scheduleReconnect(event) {
    clearTimeout(this.reconnectTimer);
    const capDelay = Math.min(this.maxMs, this.baseMs * Math.pow(2, this.attempt));
    const delay = Math.floor(Math.random() * capDelay);
    this.attempt += 1;
    this.onStatus(`backoff:${event.code}:${delay}ms`);
    this.reconnectTimer = setTimeout(() => this.connect(), delay);
  }

  reconnectNow() {
    if (!this.stopped && (!this.ws || this.ws.readyState === WebSocket.CLOSED)) {
      this.connect();
    }
  }

  transmit(object) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(object));
      return true;
    }
    return false;
  }

  send(type, payload, ttlMs = 60000) {
    if (this.stopped) return Promise.reject(new Error("client-not-started"));
    if (this.queue.length >= this.maxQueue) return Promise.reject(new Error("queue-full"));
    const id = this.makeId();
    const envelope = { version: 1, type, id, ts: Date.now(), payload };
    return new Promise((resolve, reject) => {
      this.queue.push({
        envelope, resolve, reject, attempts: 0, sentAt: 0, expiresAt: Date.now() + ttlMs
      });
      this.flush();
    });
  }

  flush() {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) return;
    for (const item of this.queue) {
      if (item.sentAt !== 0) continue;
      if (this.transmit(item.envelope)) {
        item.sentAt = Date.now();
        item.attempts += 1;
      }
    }
  }

  retryAcks() {
    const now = Date.now();
    for (let i = this.queue.length - 1; i >= 0; i -= 1) {
      const item = this.queue[i];
      if (now > item.expiresAt || item.attempts >= 5) {
        item.reject(new Error(item.attempts >= 5 ? "ack-timeout" : "message-expired"));
        this.queue.splice(i, 1);
      } else if (item.sentAt && now - item.sentAt >= this.ackTimeoutMs) {
        item.sentAt = 0;
      }
    }
    this.flush();
  }

  handleMessage(data) {
    this.lastSeen = Date.now();
    let message;
    try {
      message = JSON.parse(data);
    } catch {
      return;
    }
    if (message.type === "ack" && message.payload?.id) {
      const index = this.queue.findIndex((item) => item.envelope.id === message.payload.id);
      if (index !== -1) {
        this.queue[index].resolve(message);
        this.queue.splice(index, 1);
      }
      return;
    }
    if (message.type === "ping") {
      this.transmit({ version: 1, type: "pong", id: this.makeId(), ts: Date.now(), payload: message.payload });
      return;
    }
    if (message.type === "pong") return;
    this.onMessage(message);
  }

  heartbeat(ws) {
    if (this.ws !== ws || ws.readyState !== WebSocket.OPEN) return;
    if (Date.now() - this.lastSeen > this.heartbeatTimeoutMs) {
      ws.close(4001, "heartbeat-timeout");
      return;
    }
    this.transmit({ version: 1, type: "ping", id: this.makeId(), ts: Date.now(), payload: {} });
  }

  checkAlive() {
    for (const item of this.queue) if (item.sentAt && Date.now() - item.sentAt > this.ackTimeoutMs) {
      item.sentAt = 0;
    }
    this.flush();
  }
}
```


#### C-3 限流前置、严格 UTF-8 解码与 Schema 校验片段

- 下列顺序适用于文本消息入口。 限流在 `JSON.parse` 前，字节上限在解码前，UTF-8 严格解码失败返回 `1007`；JSON 语法错误属于格式错误，不应误报成“非法 UTF-8”。 Schema 校验只允许白名单字段，最后才做房间 ACL。 令牌桶只演示单连接维度，生产还应叠加用户、IP 与房间维度。

```javascript
function createTokenBucket(capacity = 20, refillPerSecond = 10) {
  return {
    tokens: capacity,
    updatedAt: Date.now(),
    take(now = Date.now()) {
      const elapsed = Math.max(0, now - this.updatedAt) / 1000;
      this.tokens = Math.min(capacity, this.tokens + elapsed * refillPerSecond);
      this.updatedAt = now;
      if (this.tokens < 1) return false;
      this.tokens -= 1;
      return true;
    }
  };
}

const strictUtf8 = new TextDecoder("utf-8", { fatal: true });
const MAX_MESSAGE_BYTES = 64 * 1024;

function ingestTextMessage(conn, bytes) {
  if (!conn.rateBucket.take()) {
    conn.close(1008, "rate-limited");
    return;
  }
  if (bytes.byteLength > MAX_MESSAGE_BYTES) {
    conn.close(1009, "message-too-big");
    return;
  }

  let text;
  try {
    text = strictUtf8.decode(bytes);
  } catch {
    conn.close(1007, "invalid-utf8");
    return;
  }

  let message;
  try {
    message = JSON.parse(text);
  } catch {
    conn.sendError("bad-json");
    return;
  }

  const allowedTypes = new Set(["chat", "ack", "ping", "pong"]);
  if (!message || typeof message !== "object" || Array.isArray(message) ||
      message.version !== 1 || !allowedTypes.has(message.type) ||
      typeof message.id !== "string" || message.id.length > 64 ||
      !Number.isSafeInteger(message.ts) ||
      !message.payload || typeof message.payload !== "object" || Array.isArray(message.payload)) {
    conn.sendError("bad-schema");
    return;
  }

  if (message.type === "chat") {
    const roomId = message.payload.roomId;
    const textValue = message.payload.text;
    if (typeof roomId !== "string" || typeof textValue !== "string" ||
        textValue.length === 0 || textValue.length > 1000) {
      conn.sendError("bad-schema");
      return;
    }
    if (!conn.canAccessRoom(roomId)) {
      conn.sendError("forbidden");
      return;
    }
    conn.acceptChat(roomId, textValue, message.id);
  }
}
```


#### R3 定向补强 · websocket-realtime-course

##### 官方工具清单：验证握手、帧与关闭原因
- **RFC 6455 与 IANA WebSocket 状态码注册表（官方）**：核对 Sec-WebSocket-Key 校验、掩码、分片、Ping/Pong 与关闭码，不能只记 1000。
- **浏览器 DevTools Network 的 WS Messages**：查看自有测试连接的握手、帧方向与关闭；不要粘贴生产 Cookie 到第三方工具。
- **Postman/Insomnia 官方 WebSocket 客户端**：用两条会话验证广播与定向发送，保存可复现消息及 JSON Schema。
- **Autobahn 测试套件（官方开源）**：针对协议边界做互操作检查；它不能证明业务授权和业务幂等。
- **k6 或框架官方 WebSocket 测试能力**：分别记录连接数、消息率、慢消费者与内存；版本支持以各项目官方文档为准。

排障顺序是先看握手状态，再看帧是否完整、应用层认证是否过期，最后看扇出与背压。对慢客户端设置队列上限并在超限时以明确原因关闭，不能用无限内存 Buffer 持久“保活”。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. **先定方向再选协议**：只推不下用 SSE，一次一结果用 REST，双方高频且有二进制/控制才用 WebSocket；不要让“实时”二字替代选型。生产入口默认 `wss://`，认证永远在服务端完成。
2. **入口先设硬上限**：握手频率、连接数、单条字节、累计分片、解压后大小、发送队列和房间数全部有界；限流放 `JSON.parse` 前，UTF-8 用 fatal 解码，文本帧非法返 `1007`，超大返 `1009`。
3. **心跳与退避必须成对**：心跳周期小于代理超时，客户端超时后关闭半开连接并指数退避加 Jitter；服务端停机用 `1001` 排空，认证失败不机械重连，重连后按游标补拉。

### 二、新人最常「交学费」常见问题与排查顺序

- 典型翻车包括：把长期 JWT 放 `?token=` 被日志收集；不校验 Origin 导致 CSWSH；先 `JSON.parse` 再限流被深嵌套打满 CPU；客户端无限每秒重连形成风暴；服务端给每个连接开多个定时器导致退出后泄漏；广播直接遍历慢连接形成全局 OOM；多节点用内存 Map 却以为粘性会话万能；启用压缩却不限制解压后大小。
- 复盘时不要只问“为什么断”，要问“断线后谁保留了状态、谁清理了资源、谁决定重试”。

- 标准排查顺序是：**先摘流量与止损 → 再保鉴权/证据 → 定位是握手、代理、协议、业务还是容量 → 小流量修复 → 最后补监控与压测**。
- 每 60 秒断先看上次收发帧和代理空闲超时；连接暴涨先限握手与重连并检查负载均衡；内存上涨先看队列/定时器/房间引用和是否慢消费者；重复消息查 ID、幂等和总线重试；异常关闭码分布先查 `1006` 的合成特点，不要只信浏览器 `error` 事件。

- 救火时禁用 `console.log` 打完整消息或 Token，不临时关闭 Origin/鉴权验证来“先恢复”。 需要抓包时只在授权环境采样，脱敏并设时间窗；需要重启网关时先摘流量并发送 `1001`，保护业务 ACK 与跨节点状态。
- 事后把故障写成可执行检查：代理超时、心跳、SLO、线程/事件循环、FD、网络与队列，而不是“加强关注”。

### 三、随身工具箱与老手组合口诀

- 工具箱分五格：第一，**协议卡**——REST/SSE/WebSocket/WebRTC/gRPC 选型与帧 Opcode/关闭码；第二，**线缆测试仪**——`ws_frame_lab` 离线帧头与退避推演；第三，**安全闸**——限流、字节上限、fatal UTF-8、JSON/Schema、Origin、ACL、输出编码；第四，**可靠性包**——心跳、Jitter、队列、ACK、幂等、游标补拉；第五，**容量与架构板**——`bufferedAmount`/发送队列、Nginx Upgrade/timeout、Redis/NATS 路由、连接与 P99 指标。

口诀：“**先选型，后长连；先限流，后解析；先管字节，再谈文本；客户端必掩码，服务端不掩码；心跳短于超时，重连带 Jitter；慢客有界队列，多节点走总线；关闭有码、日志脱敏、发布排空。**”遇到面试或排障，按“协议边界—安全顺序—可靠性状态机—容量与分布式”四层回答，不跳到某个框架 API。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`WebSocket`** | WebSocket | 一次握手后双方随时互相发消息的双向长连接 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`UTF-8`** | Unicode Transformation Format 8-bit | 全球通用文字编码，保存文本和代码默认选它防中文乱码 |
| **`TCP`** | Transmission Control Protocol | 可靠传输协议：先握手、丢包重传，适合网页和文件 |
| **`HTTPS`** | HTTP Secure | 加了 TLS 锁的加密网页协议，防窃听防篡改 |
| **`REST`** | Representational State Transfer | 最常见的 HTTP 接口设计风格（GET/POST/PUT/DELETE） |
| **`JWT`** | JSON Web Token | 带签名防篡改的电子通行证，常保存登录态 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`gRPC`** | gRPC Remote Procedure Call | 高性能服务间调用框架，微服务内部常用 |
| **`P99`** | 99th Percentile Latency | 99% 的请求都比它快，专门抓最慢 1% 长尾延迟 |
| **`HTTP/3`** | HTTP version 3 | 跑在 QUIC（UDP）上的新一代网页协议，弱网更稳 |
| **`HTTP/2`** | HTTP version 2 | 支持多路复用的升级版网页协议，同连接可并行传多个资源 |


### 精通级毕业验收项目与交付标准（WebSocket 实时双向通信：从零基础、RFC 6455 协议帧到安全防御与高并发集群精通（26 课 + 3 附录））

- **综合实战任务**：针对本课核心场景设计完整契约与状态机（含幂等、权限归属、对账或限流方案）。核心检验术语：`WebSocket`、`HTTP`、`TLS`、`JSON`。
- **安全与边界红线**：涉及资金与身份严格保留可追溯审计流水。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 任何重试、越权参数或部分失败都不会造成重复扣费或越权泄密 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只靠前端隐藏按钮防越权，或未做唯一幂等键防并发重放 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
