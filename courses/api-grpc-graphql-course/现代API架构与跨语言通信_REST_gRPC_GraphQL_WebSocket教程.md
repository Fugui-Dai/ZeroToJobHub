# 现代 API 架构与跨语言通信：REST / gRPC / GraphQL / WebSocket（22 课 + 2 附录）

> **官方规范与参考文档**：[OpenAPI 规范](https://www.openapis.org/) · [gRPC 官方文档](https://grpc.io/docs/) · [Protobuf 指南](https://protobuf.dev/) · [GraphQL 官网](https://graphql.org/learn/) · [MDN Server-Sent Events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events)
> *安全提示：一切 API 默认强制 HTTPS/TLS，**严格校验身份与对象归属、设置超时/限流/最大请求体大小**，杜绝“内网接口就裸奔”心态！*

> **前置知识与本课定位**：请先掌握 [《网络 / OS / 系统设计》](../network-os-sysdesign-course/计算机网络_OS_消息队列与系统设计深入教程.html) 及任一后端语言基础。

## 阶段一：选型全景与 REST 工程进阶（第 1–7 课）

### 第 1 课 `【核心必学】` 没有最好的协议，只有最适合场景的协议
- **大白话类比**：选通信协议就像寄货选交通工具——对外给全球客户寄标准包裹用**顺丰快递（REST + JSON）**，仓库之间内部高频倒腾集装箱用**专线货运高铁（gRPC + Protobuf）**，客户端挑三拣四按需拼盘用**自助餐（GraphQL）**，AI 打字机单向吐字用**单向广播（SSE）**，多人在线对战或聊天室才架**双向对讲机（WebSocket）**。
- **核心决策维度**：优先看调用方是谁（外部浏览器/第三方 vs 内网多语言微服务）、数据流向（请求响应 vs 单向流 vs 双向全双工）以及缓存与调试成本。动手在下方交互选型器里根据你的业务场景得出推荐协议。
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `api_protocol_chooser`。
- **老师傅避坑**：千万别因为“听说 gRPC 或 GraphQL 很高级”就把公开开放平台全改成 gRPC，或把简单增删改查硬套 GraphQL——架构选型永远以**最低长期维护与对接成本**为王！

### 第 2 课 `【核心必学】` RESTful 实用规范（别当教条派）
- **大白话类比**：写 REST 接口就像设计超市货架与小票——货架路径用清晰复数名词（`/v1/orders/{id}`），动作交给标准 HTTP 动词（`GET` 查、`POST` 建、`PATCH` 局部改、`DELETE` 删），出问题时收银小票（错误 JSON）写清错因和流水号方便立刻追查。
- **核心实用约定**：
  - 常用状态码用准不乱编：`200` 成功、`201` 创建成功、`400` 参数错、`401` 未登录、`403` 无权限、`404` 不存在、`409` 状态冲突、`429` 限流、`500` 服务端错。
  - 统一错误体结构（如 `RFC 9457 Problem Details`）：
```json
{ "code": "ORDER_ALREADY_PAID", "message": "订单已完成支付", "trace_id": "tr_9f82a1" }
```
- **老师傅避坑**：不要为了死守“路径绝不能出现动词”而硬造一堆反人类资源名！遇到“取消订单”“发送验证码”这类明显动作，大方写 `POST /v1/orders/{id}:cancel` 清晰明了；另外**64 位雪花整数 ID 在 JSON 里务必传字符串**，防止前端 JS `Number` 超过 $2^{53}-1$ 悄悄丢精度！

### 第 3 课 `【核心必学】` 支付与下单生死线：幂等键（`Idempotency-Key`）
- **大白话类比**：用户坐地铁进隧道时点“确认付款”，手机转圈超时后又补点了一下。如果没有幂等保护，服务器会老实巴交扣两遍钱；**幂等键**就像每一笔付款请求贴上的唯一快递单号（UUID），服务器看到“这个单号已经扣过款了”，直接把第一次的成功回执原样递回去，绝不扣第二遍！
- **核心实现流程**：
  1. 客户端在发起写请求前生成 UUID 放入 Header：`Idempotency-Key: <uuid>`（重试必须复用同一个 Key！）。
  2. 服务端在数据库/Redis 对 `(user_id, idempotency_key)` 建唯一约束，将状态机（`PROCESSING → SUCCEEDED / FAILED`）与业务写入放进**同一个事务**，并记录响应快照（保留 24h）。
  3. 同一 Key 带着不同请求体参数重发时，返回 `422 / 409` 报警拒绝，防止客户端错复用了旧 Key。
- **老师傅避坑**：绝不能只在前端写个“按钮点完变灰”就当做了幂等！网络闪断自动重试、代理重发、恶意脚本重放都能轻松绕过前端，**支付、扣库存、发优惠券的幂等防线必须钉死在服务端！**

### 第 4 课 `【核心必学】` 游标分页（Cursor）vs 偏移分页（Offset）
- **大白话类比**：传统偏移分页 `LIMIT 100000, 20` 像让你从 10 万页厚书第 1 页一页页数到第 10 万页再撕下 20 页，越往后翻越慢；而且当你正翻到第 2 页时，第 1 页刚插进 2 条新动态，你看到的第 2 页开头立刻重复出现刚看过的老内容！**游标分页**则是夹一枚书签，直接从“上一页最后一条的 `(created_at, id)`”精准往后取 20 条。
- **核心 SQL 对比**：
```sql
-- ❌ 慢且会漂移重复：SELECT * FROM orders ORDER BY id DESC LIMIT 100000, 20;
-- ✅ 游标分页走索引恒定毫秒级，不重不漏：
SELECT id, amount_cents, created_at FROM orders
WHERE (created_at, id) < (?, ?)
ORDER BY created_at DESC, id DESC LIMIT 20;
```
- **老师傅避坑**：单靠 `created_at` 时间戳做游标在并发同一毫秒插入多条记录时会漏数据！游标字段必须保证**严格全局唯一且有联合索引**（典型组合 `(created_at, id)`），并用 Base64 编码成不透明 `next_cursor` 返回给前端。

### 第 5 课 `【核心必学】` API 版本演化与向后兼容铁律
- **大白话类比**：已经上线且有几十万老版本 App 在跑的接口，就像已经通车的高速公路——你不能半夜一声不吭把 3 号出口拆了或者把限速牌单位从公里改成英里，否则老司机全得翻车！
- **向后兼容黄金四律**：
  1. **只增不删**：新增字段一律设为可选并给合理默认值。
  2. **不改类型与语义**：绝不把字符串 `status: "paid"` 改成数字 `status: 2`，也不把单位“元”暗改成“分”。
  3. **弃用先预警**：通过 `Deprecation` 与 `Sunset` 响应头提前通告老字段下线日期，配合埋点确认老流量归零再清理。
  4. **实在破坏性改版才升大版本**（如 `/v1/` → `/v2/`），且新老版本并行维护窗口期。
- **老师傅避坑**：前端解析响应 JSON 时应忽略自己不认识的新增字段（宽容读取）；后端则用自动化契约测试（Contract Testing）在 CI 里死守任何破坏性字段改动！

### 第 6 课 `【核心必学】` `OpenAPI / Swagger` 契约先行
- **大白话类比**：盖大楼不能等砖头砌到五楼了，水电工才发现墙里没留管槽。**契约先行（Contract-First）** 就是前后端在写业务代码前，先合写一份标准 `openapi.yaml` 图纸，对齐字段名、必填项、枚举和错误码，然后用工具一键生成前端 TypeScript 类型与 Mock 服务，双方并行开发零扯皮！
- **核心工程链路**：
  - 用 `openapi-typescript` 生成 100% 严格同步的前端 SDK 类型；
  - 用 `Spectral` 在 CI 里自动校验接口命名规范、是否漏写分页与错误码定义；
  - 用 `oasdiff` 自动对比 PR 前后的 OpenAPI 文件，第一时间拦下偷偷破坏兼容性的字段删改。
- **老师傅避坑**：**千万别在线上生产公网直接把 `/swagger-ui` 文档页面裸露给全世界！** 公开 Swagger 等于把你所有内部管理接口路径和字段结构打包送给扫描器，生产环境应关闭 Swagger 或严格隔离在内网鉴权门户后。

### 第 7 课 `【核心必学】` 限流（Rate Limit）、熔断与超时重试
- **大白话类比**：对外调下游接口不设超时，就像打电话给占线的客服却死活不挂机，最终把公司所有电话线全占死导致全站雪崩！**超时**是挂断底线，**限流**是地铁站限流护栏，**熔断**是家里跳闸防电线起火，**退避重试**是打不通隔几秒再拨且别所有人同一秒一起拨。
- **核心稳健参数三件套**：
  - **分段超时**：区分连接超时（如 `connect=2s`）与读写超时（如 `read=5s`），总超时必有硬上限。
  - **指数退避 + 随机抖动（Exponential Backoff with Full Jitter）**：`delay = random(0, min(cap, base * 2^attempt))`，彻底打散惊群效应。
  - **限流响应规范**：超限时返回 HTTP `429 Too Many Requests` 并附带 `Retry-After` 头，告知客户端何时安全重试。
- **老师傅避坑**：**绝对不要对未实现幂等的 `POST` 下单/扣款请求做盲目自动重试！** 且多层微服务调用切忌每层都设 3 次重试——4 层串联下来 $3^4 = 81$ 倍重试风暴，瞬间就能把刚喘口气的数据库彻底压死！

## 阶段二：`gRPC` 与 `Protobuf` 强契约（第 8–13 课）

### 第 8 课 `【核心必学】` 为什么内网微服务爱用 `gRPC`？
- **大白话类比**：JSON 像寄一封用中文全拼手写的信，每次都得重复写 `"order_id":`, `"amount_cents":`，既占信纸又慢；**gRPC** 则是基于 **HTTP/2 多路复用**的高速专线 + **Protobuf 二进制密电码**，只传紧凑的字段编号和二进制值，体积常常只有 JSON 的 1/3–1/5，序列化快一个数量级！
- **核心工程优势**：
  - **多语言一份契约通吃**：一份 `.proto` 文件，用 `buf` 或 `protoc` 一键生成 Go、Java、Python、Rust、C++ 强类型客户端与服务端代码，杜绝字段拼写错误。
  - **HTTP/2 连接复用**：单条 TCP 长连接并发跑成百上千条 RPC 请求，省去大量握手开销，原生支持头部压缩与流式传输。
- **老师傅避坑**：gRPC 基于 HTTP/2 长连接，如果你在 Kubernetes 里只配了普通的 L4（TCP）负载均衡，所有请求会粘死在同一台新旧 Pod 上造成严重负载不均！必须使用 **L7 代理（Envoy / Istio）或客户端负载均衡**。

### 第 9 课 `【核心必学】` `Protobuf` 字段编号绝对不能乱改！
- **大白话类比**：JSON 靠字段名认人，Protobuf 则像部队报数只认编号（`1`, `2`, `3`）！如果你把以前表示“用户年龄”的 `3` 号删掉，转身把 `3` 号发给新字段“账户余额”，老版本服务发来的“年龄 28”就会被新服务当成“余额 28”直接错位爆炸！
- **核心演化铁律**：
```protobuf
message Order {
  reserved 3, 7 to 9;            // 永久锁死已废弃编号，禁止任何后来者复用！
  reserved "legacy_note";        // 同时锁死旧字段名，防 JSON 映射冲突
  string order_id = 1;
  int64 amount_cents = 2;
  string currency = 4;           // 新增字段永远使用全新编号
}
```
- **老师傅避坑**：`1–15` 号字段在 Protobuf 编码中只占 1 字节，留给最常出现的高频字段；并且强烈建议把 **`buf breaking`** 接入 CI 流水线，任何误改编号或类型的提交在合并前就会被机器当场拦下！

### 第 10 课 `【核心必学】` gRPC 四种通信模式
- **大白话类比**：gRPC 不止能一问一答，它把四种现实通信节奏全原生内置了——**Unary** 像查余额（一问一答）；**Server Streaming** 像订阅实时行情（你问一次，服务器源源不断推）；**Client Streaming** 像分片传大文件/物联网上报（你不停传，最后服务器回个总确认）；**Bidirectional Streaming** 像实时语音翻译（双方同时收发互不阻塞）。
- **核心 `.proto` 定义速览**：
```protobuf
service ChatService {
  rpc GetProfile(UserReq) returns (UserResp);                       // 1. Unary
  rpc SubscribeQuotes(QuoteReq) returns (stream QuoteTick);         // 2. Server Stream
  rpc UploadChunks(stream FileChunk) returns (UploadSummary);       // 3. Client Stream
  rpc LiveTranslate(stream AudioFrame) returns (stream TextFrame);  // 4. Bi-Di Stream
}
```
- **老师傅避坑**：切忌在一条 Unary RPC 里一次性返回 50MB 超大列表（gRPC 默认单消息上限仅 `4MB` 且极易打爆内存）！大数据导出或文件传输请使用 **Server/Client Streaming 分块**（每块 `64KB–256KB`）并配合流控背压。

### 第 11 课 `【进阶精通】` Deadline 超时传递与拦截器（Interceptor）
- **大白话类比**：顾客进店点餐声明“我赶高铁，5 秒后必须上菜”。如果前台（服务 A）花了 3 秒才把菜单递给后厨（服务 B），后厨拿到的剩余预算就只剩 **2 秒**——这就是 **Deadline 透传**！如果后厨不知情还傻傻炖 10 秒，菜做好时顾客早检票上车了，全白忙活！
- **核心机制**：
  - **Deadline 传播**：gRPC 自动把绝对截止时间沿 HTTP/2 头 `grpc-timeout` 逐跳递减传递，一旦超时，上游发出 `CANCEL` 帧，下游通过 `ctx.Done()` 立刻中止数据库查询释放资源。
  - **拦截器（Interceptor）**：相当于 HTTP 中间件，统一在框架外围织入鉴权校验、OpenTelemetry 链路追踪、结构化日志与错误码映射，让业务 Handler 干干净净。
- **老师傅避坑**：客户端发 gRPC 调用时**必须始终设置 Deadline**！不设 Deadline 在默认情况下等于“无限期死等”，下游只要发生一次网络黑洞，上游协程和连接池分分钟被拖死。

### 第 12 课 `【核心必学】` 浏览器怎么调 gRPC？（`gRPC-Web` / `Connect`）
- **大白话类比**：普通浏览器出于安全和底层封装限制，前端 JS 无法直接精细操控原生 HTTP/2 的 Trailer 帧，所以浏览器没法像 Go/Java 服务那样直接连原生 gRPC 端口，必须中间架一座“翻译桥”。
- **核心落地两大方案**：
  - **`gRPC-Web` + Envoy 代理**：前端发 `gRPC-Web` 帧到网关（Envoy），由网关无损翻译成标准原生 gRPC 发给内网服务。
  - **`Connect-RPC`（现代新宠）**：服务端同时原生兼容标准 gRPC、gRPC-Web 与人类可读的 HTTP/JSON POST（甚至能直接用 `curl` 调试！），省去额外代理层运维成本。
- **老师傅避坑**：如果前端只和少数业务 BFF 通信，**不必为了“全栈 gRPC”强行把浏览器端搞复杂**——外部“浏览器 ↔ BFF”走 REST/JSON，内部“BFF ↔ 微服务集群”走原生 gRPC，依然是业界最稳妥好维护的黄金分层！

### 第 13 课 `【核心必学】` JSON vs Protobuf 实事求是对比
- **大白话类比**：JSON 像自带中文字幕的普通话——任何人打开 F12 开发者工具一眼看懂，调试门槛为零；Protobuf 像专业电报简码——必须拿着 `.proto` 密码本才能解码，但传输速度、体积和强类型约束遥遥领先。
- **核心客观选型表**：
| 对比维度 | JSON（REST） | Protobuf（gRPC） |
| :--- | :--- | :--- |
| 人类可读与调试 | 极佳（浏览器/`curl` 直看） | 二进制（需 `grpcurl` / 反射配合 `.proto`） |
| 传输体积与解析性能 | 较大、文本解析耗 CPU | 体积省 50%–80%、序列化快 3–10 倍 |
| 契约强类型保障 | 依赖额外 OpenAPI/Zod 校验 | 编译期强类型天然生成 |
| 最佳主战场 | 对外开放 API、浏览器 BFF | 内网高频微服务、多语言互通、IoT |
- **老师傅避坑**：使用 Protobuf 时注意 **`proto3` 标量字段默认值与“未传”无法直接区分**（比如 `int32 count = 0` 与没传在二进制里一样），遇到必须区分“未修改”还是“改成了 0”的场景，请显式使用 `optional int32 count = 1;` 或 `FieldMask`！

<details>
<summary>自测：在修改一个线上已经在用的 .proto 文件时，为什么删掉字段 3 后绝不能把编号 3 重新分配给新字段？</summary>
Protobuf 序列化不带字段名，完全依赖数字编号匹配。复用编号 3 会导致新老版本服务把旧字段的字节数据错解成新字段！应使用 reserved 3; 永久锁定废弃编号。
</details>

## 阶段三：`GraphQL` 与实时推送（第 14–22 课）

### 第 14 课 `【核心必学】` `GraphQL` 解决什么痛点？
- **大白话类比**：REST 接口像套餐菜单——移动端首页只想要“订单号 + 总价”，却被迫接回包含 40 个冗余字段的巨型 JSON（过度获取 Over-fetching）；或者为了拼一个个人中心页，被迫连发 5 个接口（获取不足 Under-fetching）。**GraphQL** 就像点菜小票，客户端精确勾选要哪几个字段，一次请求不多不少全打包回来！
- **核心机制**：单一端点（通常 `/graphql`）、强类型 Schema（`Query` 查、`Mutation` 改、`Subscription` 订阅）与客户端声明式查询树，尤其适合 Web、iOS、Android、小程序等多端界面字段差异巨大的复杂聚合 BFF。
- **老师傅避坑**：如果你的系统只是单端简单 CRUD 后台管理，**强上 GraphQL 只会白白引入 Schema 维护、权限拆解、N+1 和缓存四座大山**——没有强烈多端灵活聚合痛点，就安心用 REST + OpenAPI！

### 第 15 课 `【核心必学】` GraphQL 两大工程坑：`N+1` 与恶意深层查询
- **大白话类比**：① **N+1 灾难**：你要查 50 篇文章和每篇的作者头像，GraphQL 朴素的字段 Resolver 会先发 1 条 SQL 查 50 篇文章，再循环发 **50 条独立 SQL** 逐个查作者，瞬间打垮数据库！② **嵌套炸弹**：恶意请求写 `user { friends { friends { friends ... } } }` 套 20 层，一条请求就能把 CPU 和内存干到 100%！
- **核心必配双防线**：
  - **用 `DataLoader` 消灭 N+1**：在单次请求周期内自动收集同批次的 50 个 `author_id`，合并成 1 条 `SELECT * FROM users WHERE id IN (...)` 批量回填。
  - **防恶意深层查询**：网关或服务端必须强制开启 **最大查询深度（`maxDepth <= 5`）**、**查询复杂度评分上限（Query Cost Analysis）**、执行超时，并在生产关闭未授权的 Schema 内省（Introspection）。
- **老师傅避坑**：`DataLoader` 的实例**必须按每次 HTTP 请求新建（Per-Request）**！千万不要把 `DataLoader` 声明成全局单例，否则缓存永远不释放，还会把用户 A 的私有数据串到用户 B 的请求里造成灾难性越权！

### 第 16 课 `【核心必学】` GraphQL 缓存难题 vs REST 天然 HTTP 缓存
- **大白话类比**：REST 的 `GET /v1/products/42` 就像贴了标准条形码的瓶装水，浏览器、Nginx 和全球 CDN 节点一眼就认得，自动缓存直接零回源响应；而 GraphQL 绝大多数请求都走 `POST /graphql`、查询体藏在 HTTP Body 里，普通 CDN 根本看不懂也没法直接缓存！
- **核心破局手段**：
  - **持久化查询（Persisted Queries / APQ）**：客户端预先把查询语句编译成固定短哈希（如 `?extensions={"persistedQuery":{"sha256Hash":"..."}}`）改走 `GET` 请求，让 CDN 重新能够按 URL 缓存，顺带还能防陌生任意恶意查询！
  - **细粒度服务端缓存**：在 Resolver 下层数据服务引入 Redis 缓存，配合 Apollo/Relay 客户端规范化缓存（按 `__typename + id` 更新本地图谱）。
- **老师傅避坑**：对高读低写、强依赖 CDN 抗洪峰的公共页面（如商品详情、新闻文章），直接走 REST `GET` + `Cache-Control` / `ETag` 往往比硬拗 GraphQL 缓存省心十倍。

### 第 17 课 `【核心必学】` SSE：AI 大模型流式输出的黄金搭档
- **大白话类比**：AI 聊天网页的“逐字打字机”效果本质是“你发一次问题，服务器单向不断把字流出来”。**SSE（Server-Sent Events）** 就像一条纯标准 HTTP 管道，不用费劲升级协议，天然穿过企业代理与网关，断网了浏览器 `EventSource` 还会自动带着 `Last-Event-ID` 断点重连！
- **核心协议格式**：
```http
HTTP/1.1 200 OK
Content-Type: text/event-stream; charset=utf-8
Cache-Control: no-cache

id: 42
event: delta
data: {"token": "你好"}

```
  *(注意每条事件以两个连续换行 `\n\n` 结束！)*
- **老师傅避坑**：生产部署 SSE 最常见的诡异故障是“本地丝滑吐字，一上测试环境就卡住 10 秒后一次性全蹦出来”——九成九是因为 Nginx 开启了响应缓冲！立刻在网关加 `proxy_buffering off;` 并返回头 `X-Accel-Buffering: no` 即可立竿见影修复。

### 第 18 课 `【核心必学】` `WebSocket` 心跳、重连与鉴权
- **大白话类比**：WebSocket 像拨通后一直不挂断的双向热线电话——如果对方手机突然进电梯没信号了，你这边不定时“喂？听得到吗？”（**Ping/Pong 心跳**），线路就会变成占着茅坑不拉屎的僵尸连接；如果服务器重启瞬间 50 万台手机同一秒疯狂重拨，刚起来的服务器立刻又会被拍死（**惊群效应**）！
- **核心生产四件套**：
  1. **应用层/协议层心跳**：每 20–30 秒互发 Ping/Pong，连续 2 次无应答果断踢掉释放 FD 与内存。
  2. **指数退避 + 随机抖动重连**：1s → 2s → 4s…（上限 30s）叠加随机偏移，平滑分散重连洪峰。
  3. **安全鉴权**：尽量避免把长期 JWT 直接明文放进 URL Query（会被代理日志明文落盘！），优先走同源 `HttpOnly Cookie` 或先换取 30 秒一次性短期 Ticket 建连。
  4. **横向扩容**：多实例节点通过 Redis Pub/Sub / NATS / Kafka 广播跨节点消息。
- **老师傅避坑**：WebSocket 是**有状态长连接**，发布滚动更新时必须优雅排水（先停接新连接、通知老客户端错峰重连），并调优 Linux 内核 `ulimit -n` 最大文件描述符上限！

### 第 19 课 `【核心必学】` Webhook 设计：给第三方发事件回调
- **大白话类比**：你去餐厅点餐不用每隔 3 秒跑柜台问“菜好了没？”（低效轮询），柜台给你个震动取餐器，菜好了主动叫你（**Webhook 事件回调**）。但为了防坏人自己买个假取餐器骗你发货，每条回调通知都必须盖上只有双方知道秘钥的防伪火漆印（**HMAC 签名**）！
- **核心安全与可靠性规范**：
  - **签名防伪与防重放**：对 `f"{timestamp}.{raw_body}"` 计算 `HMAC-SHA256` 放入请求头；接收方先校验 `timestamp` 在 ±5 分钟窗口内（防重放攻击！），再用恒定时间函数 `hmac.compare_digest` 验签。
  - **异步快返 + 幂等消费**：接收方验完签立刻把事件丢进队列并在 2 秒内返回 `200 OK`，后台按 `event_id` 去重处理；发送方遇到非 `2xx` 按指数退避重试并设死信告警。
- **老师傅避坑**：发送 Webhook 时由用户输入回调 URL，极易引入 **SSRF 漏洞**（恶意填 `http://169.254.169.254` 探测云元数据或内网接口）！发出前必须解析真实 IP 拦截全部私有内网与回环地址段并禁用自动重定向。

### 第 20 课 `【核心必学】` 统一 API 网关（鉴权/限流/审计/CORS）
- **大白话类比**：如果每个业务微服务都自己写一遍“验 JWT、做限流、配 CORS、记审计日志、防超大请求体”，就像小区里 20 栋楼每家每户门口各雇一个保安——不仅成本爆炸，标准还不统一，漏掉一户就成了突破口。**API 网关**就是小区总大门，把所有横切关注点一站收口！
- **核心网关职责清单**：
  - TLS 终结、统一身份认证（验证 JWT / Session 并向下游透传清洗后的可信内部用户头）、按租户/IP 令牌桶限流、请求体大小上限（防内存打爆）、统一生成并透传 `X-Request-Id / traceparent` 以及跨域 CORS 管控。
- **老师傅避坑**：网关向下游转发经过鉴权的用户身份头（如 `X-User-Id`）之前，**务必先剥离/覆盖客户端外部自带的同名请求头**！否则攻击者在请求里自己伪造一个 `X-User-Id: 1`，一旦网关漏清就会导致彻底的身份冒充！

### 第 21 课 `【求职考证】` API 架构面试高频 5 问
- **大白话类比**：后端架构面试聊 API，面试官绝不是让你背 HTTP 状态码表，而是考察你在**高并发、弱网、多版本并存、恶意请求**四个极端场景下有没有保命底牌。
- **必考 5 题核心得分点**：
  1. **幂等键落地**：客户端 UUID + 服务端 `(user, key)` 唯一键与业务同事务 + 快照返回 + 参数冲突校验。
  2. **游标分页原理**：为何深度 `OFFSET` 慢且漂移，如何用 `(created_at, id)` 联合索引实现恒定耗时。
  3. **Protobuf 向后兼容**：靠数字 tag 识别、只增不改、弃用必标 `reserved`、`buf breaking` 门禁。
  4. **GraphQL N+1 与防御**：Per-Request `DataLoader` 批合并 SQL + `maxDepth` + 复杂度配额 + 持久化查询缓存。
  5. **SSE vs WebSocket 选型**：单向流优先 SSE（纯 HTTP、代理友好、重连简单），高频双向低延迟才选 WebSocket + 心跳退避。
- **老师傅避坑**：回答每道题时主动补上一句“安全或监控兜底”（如“Webhook 除了 HMAC 还要防时间戳重放和 SSRF”），立刻从普通搬砖 coder 拉开成资深架构师档次！

### 第 22 课 `【通关实战】` 为一个虚拟待办接口写清 `OpenAPI` + `Idempotency-Key` 规范
- **大白话类比**：学完协议理论，亲手起草一份能直接交给前后端开工、经得起架构评审挑刺的 `openapi.yaml` 契约文档，才算真正把 API 设计内化成肌肉记忆。
- **核心验收清单**：
  1. `POST /v1/todos`：强制支持 `Idempotency-Key` Header，返回 `201 Created`（重复键返回首次结果，参数不符返 `409`）。
  2. `GET /v1/todos`：采用不透明 `cursor` + `limit`（默认 20，最大 100）游标分页，返回 `{ items, next_cursor }`。
  3. `PATCH /v1/todos/{id}`：局部更新状态，支持 `404` / `409` 规范错误体（含 `code / message / trace_id`）。
  4. 全局声明安全方案（BearerAuth）、统一限流 `429` + `Retry-After` 响应头，并用校验工具验证零语法警告。
- **老师傅避坑**：别忘了在 Schema 里给每个字符串加上 `maxLength`、给分页 `limit` 加上 `minimum: 1, maximum: 100`！没有边界上限的 API 契约，一上线就会被一条 `limit=9999999` 查库请求拖垮。

<details>
<summary>自测：做 AI 聊天网页的“逐字打字机回复”，为什么行业通常优先选 SSE 而不是 WebSocket？</summary>
AI 回复本质上是“发一次提问 → 服务端单向流式吐字”。SSE 基于标准 HTTP，代理/负载均衡/网关/CORS 兼容性更好且自带重连语义，实现与运维远比双向 WebSocket 简单。
</details>

## 附录
### 附录 A 5 种协议极简速查表
- **REST**：开放通用；**gRPC**：内网高速强契约；**GraphQL**：复杂多端按需取数；**SSE**：单向流（AI 输出/通知）；**WebSocket**：双向高频实时。

### 附录 B 5 大常见 API 事故
1. 下单/支付缺 `Idempotency-Key`，网络重试双倍扣款。
2. Protobuf 乱改/复用老字段编号。
3. 外部 HTTP 调用没设超时，把线程池全拖死。
4. GraphQL 没限查询深度被一条嵌套请求打爆 CPU。
5. Webhook 没验 HMAC 签名被伪造回调白嫖发货！

### 附录 C：Protobuf 兼容演化规范与 GraphQL 防 N+1/深度示例

```protobuf
syntax = "proto3";
package shop.v1;

// 铁律：永远不要修改已有字段编号，弃用字段必须标 reserved！
message Order {
  reserved 3;
  reserved "legacy_note";

  string order_id = 1;
  int64 amount_cents = 2;
  string currency = 4; // 新增可选字段使用新编号，兼容老客户端
}

service OrderService {
  rpc GetOrder(GetOrderRequest) returns (Order);
}

message GetOrderRequest {
  string order_id = 1;
}
```

```graphql
# GraphQL 必须配 depthLimit（如 maxDepth=5）与 DataLoader 批查，防恶意嵌套打爆数据库
query SafeOrderCard($id: ID!) {
  order(id: $id) {
    id
    amountCents
    status
  }
}
```

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 接口对外命名与语义一旦发布就等于“签了合同”：**只增可选字段、绝不删字段或改字段含义！** 大整数 ID（雪花 64 位）在 JSON 里**必须传字符串**防前端 JS 精度丢失。
2. gRPC Protobuf **已废弃的字段编号（tag number）绝不能复用给新字段**，必须用 `reserved` 锁死防新老客户端反序列化串数据！
3. GraphQL 对公网开放务必加 **查询深度限制（Depth Limit）+ 复杂度配额 + DataLoader 批量消 N+1**，否则一条恶意 10 层嵌套查询就能把 DB 打趴！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：GraphQL 未限查询深度被人一个 10 层嵌套查询打爆 DB、gRPC 改了 Protobuf 字段编号造成老客户端反序列化全错、WebSocket 断线没心跳成僵尸连接。救火顺序：① Protobuf 严守只增不改编号（弃用标 `reserved`）；② GraphQL 必开深度/复杂度限制与 DataLoader 防 N+1；③ WS 必配 Ping/Pong 与指数退避重连。

### 三、随身工具箱与老手组合口诀
- buf（现代 Protobuf 规范检查、破坏性变更拦截与多语言代码生成）
- grpcurl / Postman / Bruno（无需写客户端直接调试 gRPC 与 REST）
- Spectral / OpenAPI Generator（自动化检验 REST 契约与生成 SDK）

> **组合用法口诀**：对外公共生态优先 REST/OpenAPI → 内部高性能微服务优先 gRPC/Protobuf → 接口变更先在契约测试与 `buf breaking` 检查后再上线。

### 四、「一招验真」带徒弟自检
- **通关动作**：在 `.proto` 里尝试删除或复用旧字段编号并跑兼容检查体会报错原因，再正确改成 `reserved` 并补充新可选字段。
