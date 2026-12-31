# 现代 API 架构与跨语言通信：REST / gRPC / GraphQL / WebSocket（22 课 + 2 附录）


> **官方规范与参考文档**：[OpenAPI 规范](https://www.openapis.org/) · [gRPC 官方文档](https://grpc.io/docs/) · [Protobuf 指南](https://protobuf.dev/) · [GraphQL 官网](https://graphql.org/learn/) · [MDN Server-Sent Events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events)
> *安全提示：所有对外及内网 API 默认启用 HTTPS/TLS，校验身份与对象归属（防 IDOR/BOLA），设置超时、限流与最大请求体上限，不依赖“内网免鉴权”假设。规范与工具版本变化较快，涉及具体参数以官方最新文档为准。*

> **前置知识与本课定位**：请先掌握 [《网络 / OS / 系统设计》](../network-os-sysdesign-course/计算机网络_OS_消息队列与系统设计深入教程.html) 及任一后端语言基础。

> **主流开发工具与调试环境**：接口契约与代码编写使用 **VS Code（OpenAPI / Protobuf / GraphQL（按需点菜查询的接口语言） 扩展）** 或 **JetBrains 系列（IntelliJ IDEA / GoLand / WebStorm）**，不用系统记事本。联调与契约门禁配合 **Postman / Bruno**、**grpcurl**、**buf**、**Spectral** 与 **oasdiff**。

## 阶段一：选型全景与 REST 工程进阶（第 1–7 课）

### 核心术语与生活类比速查

| 术语 | 大白话定义与类比 | 常见落地载体 |
| :--- | :--- | :--- |
| **契约（Contract）** | 前后端或微服务之间事先签好的“接货清单”，写死字段名、类型、必填与错误码 | `openapi.yaml` / `.proto` / `schema.graphql` |
| **幂等（Idempotency）** | 同一操作执行 1 次和重复执行 10 次，对业务状态产生的最终结果完全一致 | `Idempotency-Key` / 唯一键约束 |
| **背压与限流** | 超过承载阈值时明确返回 `429` 要求调用方放缓，防止下游雪崩 | Token Bucket / `Retry-After` 头 |
| **BFF（服务于前端的后端）** | 面向 Web / iOS / 小程序各自定制数据聚合的薄层，屏蔽内网多微服务细节 | Node / Go 聚合网关 |
| **序列化** | 把内存中的对象结构压成可跨网络传输的字节流（JSON 文本或 Protobuf 二进制） | JSON / Protobuf / MessagePack |

### 第 1 课 `【核心必学】` 没有最好的协议，只有最适合场景的协议

- 选通信协议好比寄货选交通工具：给全球客户寄标准包裹用**标准快递（REST + JSON）**，仓库之间内部高频转运集装箱用**专线货运高铁（gRPC + Protobuf）**，前端界面按需挑字段拼盘用**自助餐（GraphQL）**，AI 打字机单向逐字输出用**单向广播（SSE）**，多人对战或在线聊天室才架**双向对讲机（WebSocket）**。

#### 典型分层通信全景图

```text
浏览器 / App / 第三方开发者
  ├─ 普通读写与缓存 ──► REST / JSON (HTTP/1.1, 2, 3)
  ├─ AI 流式 / 通知 ──► SSE (text/event-stream)
  ├─ 聊天 / 协同实时 ─► WebSocket (wss://)
  └─ 复杂多端聚合 ────► GraphQL (/graphql)
                             │
                             ▼
            API 网关 / BFF (鉴权 / 限流 / CORS / 审计)
                             │ 内网专线 (HTTP/2 + mTLS)
                             ▼
                gRPC / Protobuf 微服务集群
```

**五种通信协议决策矩阵**：

| 协议 | 典型方向 | 传输与格式 | 浏览器原生支持 | CDN/HTTP 缓存 | 最佳主战场 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **REST** | 请求-响应 | HTTP + JSON | 原生 | 极佳（GET/ETag） | 开放平台、CRUD、SEO/公共读 |
| **gRPC** | 响应 / 双向流 | HTTP/2 + Protobuf | 需 gRPC-Web/Connect | 不适用 | 内网多语言微服务、低延迟 RPC |
| **GraphQL** | 查询 / 订阅 | 多为 POST + JSON | 原生 | 需 APQ 持久化查询 | 多端差异大的复杂聚合 BFF |
| **SSE** | 服务端单向流 | HTTP 长连接文本流 | 原生 `EventSource` | 不适用 | AI 逐字吐字、实时告警通知 |
| **WebSocket** | 全双工双向流 | WS/WSS 帧 | 原生 | 不适用 | 聊天室、协作白板、行情推演 |

动手在下方交互选型器里根据业务场景得出推荐方案：

<!-- WIDGET:api_protocol_chooser -->

**常见避坑**：不要因跟风就把开放平台全改 gRPC，也不要为简单单端后台硬上 GraphQL。选型优先衡量长期维护、调试透明度与团队生态成本。

### 第 2 课 `【核心必学】` RESTful 实用规范（别当教条派）

REST 接口好比超市货架与收银小票：路径用清晰复数名词定位资源（`/v1/orders/{id}`），动作交给标准 HTTP 动词（`GET` 查、`POST` 建、`PATCH` 局部改、`DELETE` 删），出错时收银小票（统一错误体）写清机器码、人类提示和排查流水号。

**核心状态码速查**：`200` 成功、`201` 创建成功、`202` 已受理异步处理、`204` 删除无内容、`400` 参数非法、`401` 未认证、`403` 无权限、`404` 不存在、`409` 状态冲突/幂等键冲突、`422` 语义校验失败、`429` 限流触发、`500` 服务端内部错误、`503` 依赖暂不可用。

**错误写法 vs 正确写法（动作接口与 64 位整数 ID）**：

```json
// ❌ 错误：死守名词教条造出诡异路径，且 64 位雪花 ID 用数字返回（JS Number 超过 2^53-1 丢精度）
// POST /v1/order-cancellation-requests
{
  "order_id": 1829374659102938475,
  "err": "fail"
}

// ✅ 正确：自定义动作使用冒号清晰表达 (POST /v1/orders/{id}:cancel)
// 统一遵循 RFC 9457 Problem Details 风格，64 位 ID 序列化为字符串
{
  "type": "https://api.example.com/errors/order-already-paid",
  "title": "Order Already Paid",
  "status": 409,
  "code": "ORDER_ALREADY_PAID",
  "detail": "订单已完成支付，无法直接取消",
  "trace_id": "tr_9f82a1c4"
}
```

### 第 3 课 `【核心必学】` 支付与下单生死线：幂等键（`Idempotency-Key`）
#### 核心内容

**一句话：用户进地铁弱网点“确认付款”，手机超时后自动或手动重发。**

用户进地铁弱网点“确认付款”，手机超时后自动或手动重发。无幂等保护就会扣款两次；幂等键相当于为每笔意图贴上唯一快递单号（UUID），服务端查到相同单号已处理，直接返回初次成功回执，拒绝重复产生副作用。

```text
客户端 ── POST /v1/payments + Idempotency-Key: k1 (hash=H1) ──► 服务
  端
├─ 事务 INSERT (user_id, k1, hash=H1, PROCESSING)
│ ├─ 成功 → 执行扣款 → 更新 SUCCEEDED + 保存响应快照 → 返 201
│ └─ 唯一键冲突 → 查已有记录:
│ ├─ hash != H1 → 返 422/409 (Key 被错复用到不同参数!)
│ ├─ PROCESSING → 返 409 (并发处理中，稍后重试)
│ └─ SUCCEEDED → 原样返回首次保存的响应快照!
```

**PostgreSQL 幂等记录表最小 DDL**：

```sql
CREATE TABLE idempotency_keys (
    user_id        BIGINT      NOT NULL,
    idem_key       VARCHAR(64) NOT NULL,
    request_sha256 CHAR(64)    NOT NULL,
    status         VARCHAR(16) NOT NULL CHECK (status IN ('PROCESSING', 'SUCCEEDED', 'FAILED')),
    response_code  INT,
    response_body  JSONB,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at     TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (user_id, idem_key)
);
CREATE INDEX idx_idem_expires ON idempotency_keys (expires_at);
```

#### 排障顺序与常见避坑

仅靠前端禁用提交按钮无法拦截代理重试、网络重传或脚本重放，幂等防线必须钉在服务端数据库唯一约束上；同时注意对同一 Key 携带不同请求体（SHA-256 不同）立即报警拒绝，且定期清理过期（如 24h 后）记录控制表体积。

**FastAPI 幂等键执行骨架（含参数指纹核验与并发冲突拦截）**：

```python
import hashlib
import json
from fastapi import Header, HTTPException, Request

def canonical_body_hash(raw_body: bytes) -> str:
    try:
        # 规范化 JSON 键顺序，避免客户端重试时字段排列变化误判参数冲突
        normalized = json.dumps(json.loads(raw_body), sort_keys=True, separators=(",", ":"))
    except ValueError:
        raise HTTPException(status_code=400, detail="invalid json")
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

async def handle_create_payment(
    request: Request,
    idempotency_key: str = Header(..., alias="Idempotency-Key", min_length=16, max_length=64),
):
    req_hash = canonical_body_hash(await request.body())
    user_id = request.state.user_id
    # 1. INSERT INTO idempotency_keys(...) VALUES (user_id, key, req_hash, 'PROCESSING', ...) ON CONFLICT DO NOTHING
    # 2. 若插入成功（本请求抢得执行权）：同事务执行业务并 UPDATE status='SUCCEEDED', response_body=...
    # 3. 若发生冲突：查询已有记录
    #    - existing.request_sha256 != req_hash -> raise HTTPException(422, "IDEMPOTENCY_KEY_REUSED")
    #    - existing.status == 'PROCESSING'      -> raise HTTPException(409, "REQUEST_IN_PROGRESS")
    #    - existing.status == 'SUCCEEDED'       -> 直接返回 existing.response_code 与 response_body
    return {"user_id": user_id, "key": idempotency_key, "hash": req_hash}
```

**常见报错排查顺序**：出现偶发双扣款时，① 先查 `idempotency_keys` 表是否存在联合主键 `(user_id, idem_key)`；② 检查是否误把“查幂等表”和“插入业务订单”拆成两个事务导致并发穿透；③ 检查重试客户端是否每次重试都误重新生成了新的 UUID。
### 第 4 课 `【核心必学】` 游标分页（Cursor）vs 偏移分页（Offset）

`LIMIT 100000, 20` 类似从 10 万页书第 1 页逐页数到第 10 万页再撕下 20 页，越翻越慢；翻页途中若头部插入新记录，下一页开头会出现重复项。游标分页类似夹一枚书签，直接从上一页末条记录的 `(created_at, id)` 精确向后读取。

```sql
-- 联合索引支撑：无论翻到第几页都恒定毫秒级
CREATE INDEX idx_orders_tenant_ctime_id ON orders (tenant_id, created_at DESC, id DESC);

-- ❌ 错误：深度 OFFSET 扫丢大量行且并发插入会导致重复/漏条
SELECT id, amount_cents, created_at FROM orders
WHERE tenant_id = $1
ORDER BY created_at DESC, id DESC
OFFSET 100000 LIMIT 20;

-- ✅ 正确：行值比较走联合索引范围定位（next_cursor 为 Base64 编码的 last_created_at|last_id）
SELECT id, amount_cents, created_at FROM orders
WHERE tenant_id = $1
  AND (created_at, id) < ($2, $3)
ORDER BY created_at DESC, id DESC
LIMIT 21; -- 多取 1 条用于判断是否还有下一页 has_more，不返回给前端
```

**常见避坑**：仅使用 `created_at` 单列做游标时，同一毫秒并发写入的多条订单会被截断漏掉；必须叠加唯一主键 `(created_at, id)` 并对客户端封装为不透明 `next_cursor` 字符串，防止前端擅自拼接内部排序字段。

### 第 5 课 `【核心必学】` API 版本演化与向后兼容铁律

已上线且存在多版本 App 并行流量的接口，好比通车高速公路：不能在夜间擅自拆除出口或将公里牌改成英里。

**向后兼容四准则**：
1. **只增不删**：新增字段一律设为可选并赋予安全默认值；客户端遵循“宽容读取”（忽略未知字段）。
2. **不改类型与语义**：避免把 `"paid"` 改为 `2`，避免把金额单位“分”暗改成“元”。
3. **弃用先通告**：响应头返回 RFC 规范弃用信号，配合调用方埋点观察旧流量归零后再下线。
   ```http
   Deprecation: true
   Sunset: Wed, 01 Jul 2027 00:00:00 GMT
   Link: <https://api.example.com/v2/orders>; rel="successor-version"
   ```
4. **破坏性改动升主版本**：并行维护 `/v1/` 与 `/v2/`，并在 CI 中接入契约破坏检查阻止无意修改。

### 第 6 课 `【核心必学】` `OpenAPI / Swagger` 契约先行

前后端协作先合写 `openapi.yaml` 契约图纸，再由工具链自动生成前端 TypeScript 类型、服务端校验桩与 Mock 服务，实现并行开发并拦截偏离。

**最小 `openapi.yaml` 片段（含边界约束与幂等头）**：

```yaml
openapi: 3.1.0
info:
  title: Todo Service API
  version: 1.0.0
paths:
  /v1/todos:
    post:
      operationId: createTodo
      parameters:
        - name: Idempotency-Key
          in: header
          required: true
          schema:
            type: string
            format: uuid
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [title]
              additionalProperties: false
              properties:
                title: { type: string, minLength: 1, maxLength: 120 }
      responses:
        '201':
          description: Created
        '409':
          description: Idempotency conflict
        '429':
          description: Rate limited
          headers:
            Retry-After: { schema: { type: integer } }
```

**工程门禁命令示例**：

```bash
# 校验规范命名与必填字段（如分页上限、错误响应）
npx @stoplight/spectral-cli lint openapi.yaml

# 生成严格 TypeScript 类型
npx openapi-typescript openapi.yaml -o src/api/schema.d.ts

# 在 CI 拦截 PR 中的破坏性 API 变更
oasdiff breaking origin/main:openapi.yaml openapi.yaml --fail-on ERR
```

**安全红线**：生产公网环境默认关闭 `/swagger-ui` 与未鉴权的 `/openapi.json`，避免向扫描器完整暴露内部路径、参数和管理员接口。内部文档应置于鉴权门户或 VPN 后。

### 第 7 课 `【核心必学】` 限流（Rate Limit）、熔断与超时重试

对外发起 HTTP/RPC 调用不设置超时，好比拨打占线电话却拒绝挂断，最终占满所有线路引发全站雪崩。

**稳健参数三件套**：
- **分层超时**：区分连接超时（如 `connect=1~2s`）与读写超时（如 `read=3~5s`），并设置调用链全局预算上限。
- **指数退避 + 抖动**：仅对幂等操作或瞬态故障（`429`、`502/503/504`、连接 reset）重试，延迟 `delay = random(0, min(cap, base * 2^attempt))`。
- **熔断与限流信号**：连续错误率超阈值（如 10s 内 > 50%）打开熔断器快速失败，半开探测恢复；触发限流返回 `429` 并附带 `Retry-After` 秒数。

**放大灾难提醒**：4 层微服务链路若每层各自配置 3 次自动重试，底层故障时下游收到的放大流量可达 $3^4 = 81$ 倍重试风暴。通常只在**最外层入口或指定单跳**启用有限重试，并对未实现幂等键的 `POST` 写接口禁用自动重试。

---

## 阶段二：`gRPC` 与 `Protobuf` 强契约（第 8–13 课）

### 第 8 课 `【核心必学】` 为什么内网微服务爱用 `gRPC`？

- JSON 好比全拼手写信件，每条数据反复传输 `"order_id":` 等键名；gRPC 基于 **HTTP/2 多路复用** 与 **Protobuf 二进制字段编号编码**，仅传递 varint 编号与紧凑载荷，体积通常比 JSON 小 50%–80%，跨多语言（Go / Java / Python / Rust / C++）可由同一份 `.proto` 文件生成强类型桩代码。

**Kubernetes 负载均衡大坑（L4 vs L7）**：

```text
❌ K8s 默认 Service (ClusterIP L4 TCP 转发)
   Client ──1 条 HTTP/2 长连接──► 永远粘死在 Pod-A (扩容出的 Pod-B/C 空转!)

✅ 正确方案 (L7 代理 Envoy/Istio 或 Headless Service + 客户端轮询)
   Client ──► Envoy (HTTP/2 流级感知) ─┬─► Pod-A (Request 1, 4)
                                      ├─► Pod-B (Request 2, 5)
                                      └─► Pod-C (Request 3, 6)
```
### 第 9 课 `【核心必学】` `Protobuf` 字段编号绝对不能乱改

JSON 靠字段名映射，Protobuf 二进制线上格式只识别数字 **tag**（字段编号）。删除老字段 `3` 号再把 `3` 号分配给新字段，老服务发来的数据会被新服务错位解码而引发静默数据腐坏。

```protobuf
syntax = "proto3";
package shop.v1;

message Order {
  // 永久锁死已废弃编号和名称，阻止后来者复用造成错位或 JSON 冲突
  reserved 3, 7 to 9;
  reserved "legacy_note";

  string order_id = 1;       // 1–15 号编码仅占 1 字节，留给高频字段
  int64 amount_cents = 2;
  string currency = 4;       // 新增字段永远分配全新编号
  optional int32 retry = 5;  // 需要区分“未传”与“显式传 0”时使用 optional
}
```

**CI 防破门禁（`buf`）与配置示例**：

```yaml
# buf.yaml
version: v2
modules:
  - path: proto
lint:
  use:
    - STANDARD
breaking:
  use:
    - FILE   # 严格校验字段编号、类型、包名与服务签名兼容性
```

```bash
buf lint
buf breaking --against '.git#branch=main'
buf generate  # 依据 buf.gen.yaml 一键生成 Go / Java / Python / TS 强类型桩
```

**Protobuf 变更兼容性速查表**：

| 变更操作 | 向后兼容？ | 原因与正确做法 |
| :--- | :--- | :--- |
| 新增 `optional` 或新编号字段 | 兼容 | 老端忽略未知字段，新端读默认值 |
| 修改字段名称（不改编号） | 二进制兼容、JSON **不兼容** | JSON 映射与反射依赖字段名，对外慎改 |
| 修改已有字段编号（tag） | **不兼容** | 线上传输仅靠数字 tag 识别，引发解码错位 |
| 删除字段后复用该编号 | **高危不兼容** | 老客户端旧数据会落入新字段，必须加 `reserved` |
| 将 `int32` 改为 `string` | **不兼容** | wire type 完全不同，解码失败 |

### 第 10 课 `【核心必学】` gRPC 四种通信模式

```protobuf
service MarketService {
  // 1. Unary：一问一答（查询详情、下单）
  rpc GetProfile(UserReq) returns (UserResp);
  // 2. Server Streaming：一次请求，服务端连续推送（实时行情、日志流）
  rpc SubscribeQuotes(QuoteReq) returns (stream QuoteTick);
  // 3. Client Streaming：客户端连续上传，服务端汇总返回（分片上传、批量上报）
  rpc UploadChunks(stream FileChunk) returns (UploadSummary);
  // 4. Bidirectional Streaming：全双工并发互传（语音实时翻译、协同编辑）
  rpc LiveTranslate(stream AudioFrame) returns (stream TextFrame);
}
```

**常见避坑**：gRPC 默认单条消息上限常为 **`4 MB`**。禁止在 Unary RPC 中一次性吐出几十 MB 导出结果；大载荷应采用 Server/Client Streaming 分块传输（推荐每块 `64 KB–256 KB`）并配合流控背压。

### 第 11 课 `【进阶精通】` Deadline 超时传递与拦截器（Interceptor）
#### 核心内容

**一句话：Deadline 超时传递与拦截器（Interceptor）。**

客户进店声明“5 秒后上菜”，前台花去 3 秒整理菜单后，后厨剩余可用时间只剩 **2 秒**。gRPC 会通过 HTTP/2 请求头 `grpc-timeout` 自动递减并透传绝对截止时间；超时后上游发送 `RST_STREAM / CANCEL` 帧，下游通过取消上下文立即终止无效 SQL，避免空烧算力。

**Go 客户端设 Deadline 与服务端响应取消示例**：

```go
// 客户端：每次调用显式绑定 Deadline
ctx, cancel := context.WithTimeout(parentCtx, 2*time.Second)
defer cancel()
resp, err := client.GetOrder(ctx, &shopv1.GetOrderRequest{OrderId: "o_123"})

// 服务端：把 req 的 ctx 透传至 DB 查询，超时后自动释放连接
func (s *server) GetOrder(ctx context.Context, req *shopv1.GetOrderRequest) (*shopv1.Order, error) {
    if req.OrderId == "" {
        return nil, status.Error(codes.InvalidArgument, "order_id required")
    }
    return s.repo.FindByID(ctx, req.OrderId) // ctx.Done() 触发时 SQL 会取消
}
```

**拦截器（Interceptor）统一收口**：在框架外围编织鉴权校验、OpenTelemetry `traceparent` 透传、耗时指标统计与错误码映射，不侵入业务函数。

**Go gRPC Unary 服务端拦截器示例（统一耗时、panic 捕获与错误码记录）**：

```go
func UnaryObservabilityInterceptor(
    ctx context.Context,
    req any,
    info *grpc.UnaryServerInfo,
    handler grpc.UnaryHandler,
) (resp any, err error) {
    start := time.Now()
    defer func() {
        if r := recover(); r != nil {
            log.Printf("panic method=%s err=%v", info.FullMethod, r)
            err = status.Error(codes.Internal, "internal server error")
        }
        st, _ := status.FromError(err)
        log.Printf("grpc method=%s code=%s latency_ms=%d",
            info.FullMethod, st.Code(), time.Since(start).Milliseconds())
    }()
    return handler(ctx, req)
}
```

常用 gRPC 调试命令：

```bash
# 使用 grpcurl 免写客户端直连调试（开启反射或指定 -proto）
grpcurl -plaintext -d '{"order_id":"o_123"}' 127.0.0.1:9090 shop.v1.OrderService/GetOrder
# 列出服务所有 RPC 方法（仅限内网/开发环境启用反射）
grpcurl -plaintext 127.0.0.1:9090 list shop.v1.OrderService
```

*(安全提醒：生产公网不开启未鉴权的 gRPC Server Reflection，避免泄露全部内部方法与字段结构)*

**gRPC 状态码与 HTTP 状态码映射参考表**：

| gRPC Code | 对应 HTTP | 典型语义 | 是否建议自动重试 |
| :--- | :--- | :--- | :--- |
| `INVALID_ARGUMENT` | `400` | 入参格式或边界错误 | 否 |
| `UNAUTHENTICATED` | `401` | 凭据缺失或签名非法 | 否（先刷新 Token） |
| `PERMISSION_DENIED` | `403` | 已登录但无权限 | 否 |
| `NOT_FOUND` | `404` | 目标资源不存在 | 否 |
| `ALREADY_EXISTS` / `ABORTED` | `409` | 唯一冲突或乐观锁冲突 | 视幂等设计决定 |
| `RESOURCE_EXHAUSTED` | `429` | 触发限流/配额耗尽 | 指数退避后可重试 |
| `DEADLINE_EXCEEDED` | `504` | 超过 Deadline 预算 | 仅对幂等操作有限重试 |
#### 核查与边界

| `UNAVAILABLE` | `503` | 依赖瞬时不可达/摘流 | 指数退避 + 抖动重试 |
### 第 12 课 `【核心必学】` 浏览器怎么调 gRPC？（`gRPC-Web` / `Connect`）

浏览器 `fetch` API 无法自由操控底层 HTTP/2 Trailer 帧，因此前端无法直接调用原生 gRPC 端口。业界两种主流桥梁：
- **`gRPC-Web` + Envoy**：浏览器发送兼容 HTTP/1.1 或 HTTP/2 的 `gRPC-Web` 帧，Envoy 网关负责协议转换为内网原生 gRPC。
- **`Connect-RPC`**：同一服务端端口同时原生支持标准 gRPC、gRPC-Web 以及人类可读的 HTTP/JSON POST（直接支持 `curl` 调试），显著降低代理运维复杂度。

**务实分层**：多数团队保留“浏览器 ↔ BFF 走 REST/JSON（便于 F12 调试与 CDN 缓存），BFF ↔ 微服务集群走原生 gRPC”，即可同时兼顾前端效率与内网性能。

### 第 13 课 `【核心必学】` JSON vs Protobuf 实事求是对比

| 对比维度 | JSON（REST） | Protobuf（gRPC） |
| :--- | :--- | :--- |
| **人类可读与调试** | 极佳（浏览器/`curl` 直读） | 二进制（需 `grpcurl` + `.proto`/反射） |
| **传输体积与解析速度** | 文本较大、解析较耗 CPU | 体积通常省 50%–80%、序列化快数倍 |
| **契约强类型** | 依赖 OpenAPI / Zod 额外校验 | 编译期强类型天然生成 |
| **空值与零值语义** | 天然区分缺失、`null` 与 `0` | `proto3` 默认标量无存在性，需 `optional` 或 `FieldMask` |
| **最佳主战场** | 开放 API、浏览器端、CDN 缓存读 | 高频内网微服务、跨语言 SDK、IoT 上报 |

---

## 阶段三：`GraphQL` 与实时推送（第 14–22 课）

### 第 14 课 `【核心必学】` `GraphQL` 解决什么痛点？

- 移动端卡片只要“订单号 + 总价”，传统固定 REST 接口却返回 40 个冗余字段（**过度获取 Over-fetching**）；或者渲染首页需要连续发 5 次不同接口（**获取不足 Under-fetching**）。
- GraphQL 通过单一入口（通常 `/graphql`）与强类型 Schema，允许客户端声明所需字段树，一次请求精准拼装。

**选型红线**：仅在多端（Web / iOS / Android / 小程序）字段差异明显且聚合复杂时引入 GraphQL BFF。若只是单端后台 CRUD，强上 GraphQL 只会额外带来 N+1、权限拆解、查询复杂度防御与缓存难题。

### 第 15 课 `【核心必学】` GraphQL 两大工程坑：`N+1` 与恶意深层查询
#### 核心内容

**一句话：GraphQL 两大工程坑：N+1 与恶意深层查询。**

1. **N+1 查询风暴**：查询 50 篇文章及其作者时，朴素字段 Resolver 先发 1 条 SQL 拉文章，再循环发 50 条 SQL 逐个查作者。
2. **嵌套深度炸弹**：攻击者构造 `user { friends { friends { friends ... } } }` 嵌套 15–20 层，一条请求即可打爆 CPU 与内存。

**错误写法 vs 正确写法（Per-Request `DataLoader` 批合并）**：

```javascript
// ❌ 错误：把 DataLoader 声明为全局单例 → 缓存永不释放，且把用户 A 的私有数据串给用户 B！
const globalUserLoader = new DataLoader((ids) => batchLoadUsers(ids));

// ✅ 正确：每个 HTTP 请求周期内新建独立 DataLoader（仅在当次请求内合并去重）
function createRequestContext(req) {
  return {
    currentUser: req.user,
    loaders: {
      userById: new DataLoader(async (ids) => {
        const rows = await db.users.findByIdsAndTenant(ids, req.user.tenantId);
        const map = new Map(rows.map((u) => [u.id, u]));
        return ids.map((id) => map.get(id) ?? null); // 必须严格按输入 ids 顺序返回
      }),
    },
  };
}
```

**生产必配防线**：开启最大查询深度（如 `depthLimit(5)`）、查询复杂度/代价上限（Cost Analysis）、单请求超时上限，并在生产关闭未授权的 Schema **Introspection（内省）**。

**GraphQL `DataLoader` 合并前后 SQL 执行对比**：

```sql
-- ❌ 未使用 DataLoader（查询 50 篇文章 + 作者，触发 1 + 50 = 51 次 DB 往返）
SELECT id, title, author_id FROM articles ORDER BY id DESC LIMIT 50;
SELECT id, name, avatar_url FROM users WHERE id = 101;
SELECT id, name, avatar_url FROM users WHERE id = 102;
-- ... 重复 48 次单行查询 ...

-- ✅ 使用 Per-Request DataLoader（自动收集去重，仅 2 次 DB 往返）
SELECT id, title, author_id FROM articles ORDER BY id DESC LIMIT 50;
SELECT id, name, avatar_url FROM users WHERE tenant_id = $1 AND id = ANY($2);
```

#### Query Cost 复杂度估算规则示例

- 对标量字段记 `0` 分，对象字段记 `1` 分，列表字段按 `limit × 子字段分值` 相乘。
- 若恶意请求查询 `users(first: 100) { posts(first: 100) { comments(first: 100) { body } } }`，预计展开 `1,000,000` 个节点，在执行 Resolver 前即被网关按 `cost > maxCost(500)` 直接拒绝返回错误。
### 第 16 课 `【核心必学】` GraphQL 缓存难题 vs REST 天然 HTTP 缓存

REST 的 `GET /v1/products/42` 自带规范 URL 与 `Cache-Control` / `ETag`，浏览器、Nginx 与全球 CDN 可零回源命中。GraphQL 多数请求走 `POST /graphql` 将查询体藏在 Body 内，传统 CDN 无法直接识别与缓存。

**工程破局**：
- **持久化查询（APQ / Persisted Queries）**：构建期将查询语句哈希为固定 `sha256Hash` 并改走 `GET` 请求，让 CDN 恢复缓存能力，同时构成查询白名单防止任意恶意查询。
- **下层缓存**：在数据访问层与 Resolver 后引入 Redis，配合 Apollo/Relay 客户端规范化缓存（`__typename + id`）。

### 第 17 课 `【核心必学】` SSE：AI 大模型流式输出的黄金搭档
**一句话：SSE：AI 大模型流式输出的黄金搭档。**

- SSE（Server-Sent Events）基于纯标准 HTTP 长连接单向推送 UTF-8 文本流，天然穿越大多数企业代理与 WAF，浏览器内置 `EventSource` 支持借助 `Last-Event-ID` 断点续传（需带自定义 Header 时改用 `@microsoft/fetch-event-source` 或原生 `fetch` + `ReadableStream`）。

```http
HTTP/1.1 200 OK
Content-Type: text/event-stream; charset=utf-8
Cache-Control: no-cache
X-Accel-Buffering: no

id: 42
event: delta
data: {"token": "你好"}

```

*(每条事件以两个连续换行 `\n\n` 结束)*

**Nginx 部署避坑（本地流畅、线上卡 10 秒后一次性吐出）**：

```nginx
location /api/chat/stream {
    proxy_pass http://ai_backend;
    proxy_http_version 1.1;
    proxy_set_header Connection "";
    proxy_buffering off;       # 关键：关闭响应缓冲，让每个 chunk 立即透传
    proxy_cache off;
    proxy_read_timeout 300s;   # 适当拉长空闲读超时，同时后端定期发 ": ping\n\n" 注释保活
}
```
### 第 18 课 `【核心必学】` `WebSocket` 心跳、重连与鉴权

WebSocket 是有状态双向长连接，生产落地需补齐 4 项基建：
1. **Ping/Pong 心跳与 Idle 摘除**：每 `20–30s` 互发心跳，连续 2 次无响应主动关闭释放 fd 与内存。
2. **指数退避 + 抖动重连**：`1s → 2s → 4s…` 上限 `30s` 加随机偏移，防止服务滚动重启引发百万客户端惊群重连。
3. **安全鉴权（避免 URL 泄密）**：尽量不将长期 JWT 直接拼接在 `wss://host/ws?token=eyJ...`（会被反向代理日志与浏览器历史明文留存）；优先使用同源 `HttpOnly Cookie`，或先用 HTTPS 接口换取 **30 秒一次性短期 Ticket** 建连。
4. **跨节点广播与优雅排水**：多副本通过 Redis Pub/Sub、NATS 或 Kafka 同步房间消息；发版前先通知客户端携带随机延迟错峰重连。

**实时推流方案横向对比（轮询 vs 长轮询 vs SSE vs WebSocket）**：

| 方案 | 连接开销 | 方向 | 断线重连 | 典型适用场景 |
| :--- | :--- | :--- | :--- | :--- |
| **短轮询（Short Polling）** | 低并发可接受，高 QPS 空转浪费 | 客户端拉 | 下次定时器自动恢复 | 后台低频状态刷新（5–30s 一次） |
| **长轮询（Long Polling）** | 中（挂起请求占超时） | 伪推送 | 需手动重连 | 兼容极老代理的简单通知 |
| **SSE（EventSource）** | 低（纯 HTTP 单向流） | 服务端→客户端 | **浏览器原生自动带 `Last-Event-ID`** | AI 逐字吐字、告警通知、构建日志 |
| **WebSocket（`wss://`）** | 持续占用长连接 fd 与缓冲 | 全双工双向 | 需自行实现退避 + 抖动 | 聊天 IM、协同编辑、实时对战 |

```text
WebSocket 跨节点消息路由架构：
Client-A ──(wss)──► WS-Gateway-1 ──PUBLISH room:42──► Redis Pub/Sub / NATS
                                                              │
Client-B ──(wss)──► WS-Gateway-2 ◄──SUBSCRIBE room:42─────────┘
```

**Go 服务端 WebSocket 心跳保活核心参数骨架**：

```go
// 读取侧设置 ReadDeadline，收到 Pong 回调时续期，超时自动退出循环清理连接
conn.SetReadLimit(64 * 1024) // 限制单帧最大 64KB，防恶意超大消息 OOM
_ = conn.SetReadDeadline(time.Now().Add(60 * time.Second))
conn.SetPongHandler(func(string) error {
    return conn.SetReadDeadline(time.Now().Add(60 * time.Second))
})
// 写侧独立 ticker 每 25 秒发送一次 Ping 帧（WriteControl/Mutex 串行写，禁并发 WriteMessage）
```

### 第 19 课 `【核心必学】` Webhook 设计：给第三方发事件回调

餐厅不用顾客每隔 3 秒跑柜台问“好了没”，而是发震动取餐器主动通知——但必须为每条回调加盖防伪火漆印（**HMAC-SHA256 签名**），并防止恶意 URL 探测内网（**SSRF**）。

**标准发送请求与 Python 安全验签示例**：

```python
import hashlib
import hmac
import time

def verify_webhook(secret: bytes, raw_body: bytes, timestamp: str, sig_header: str) -> bool:
    # 1. 校验时间戳窗口（±300s），防抓包重放
    try:
        ts = int(timestamp)
    except ValueError:
        return False
    if abs(time.time() - ts) > 300:
        return False

    # 2. 基于未解析的 raw_body 重算签名，使用恒定时间比对防时序攻击
    signed_payload = f"{timestamp}.".encode() + raw_body
    expected = "sha256=" + hmac.new(secret, signed_payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, sig_header)
```

- **接收方 4 步与防 SSRF**：接收方验签后立即按 `event_id` 去重并在 2 秒内返回 `200 OK`，重逻辑交后台 Worker 异步执行。
- 发送方发起用户填写的回调 URL 前，必须解析真实 DNS IP 并拦截 `127.0.0.0/8`、`10.0.0.0/8`、`172.16.0.0/12`、`192.168.0.0/16`、`169.254.169.254`（云元数据）及 IPv6 内网段，并禁用 HTTP 自动重定向。
### 第 20 课 `【核心必学】` 统一 API 网关（鉴权/限流/审计/CORS）

让 20 个微服务各自手写 JWT 校验、限流、请求体限制和 CORS 必然造成策略分裂与漏防。统一 API 网关在入口层一站式收口：TLS 终结、统一鉴权、按租户/IP 令牌桶限流、最大请求体限制（防内存打爆）、生成并透传 `X-Request-Id / traceparent` 与审计日志。

**身份头伪造防线（必查）**：

```nginx
# ❌ 错误：网关仅附加 X-User-Id，若未鉴权路由漏清理，攻击者可自行伪造 X-User-Id: 1
# ✅ 正确：入口处无条件清空外部自带内部身份头，再由鉴权插件写入可信值
proxy_set_header X-User-Id "";
proxy_set_header X-Tenant-Id "";
proxy_set_header X-User-Roles "";
```

**CORS 安全红线**：当 `Access-Control-Allow-Credentials: true` 时，`Access-Control-Allow-Origin` 严禁设为 `*`，也不得将请求头 `Origin` 原样反射回响应——必须严格校验预置域名白名单。

**网关 Redis 滑动/令牌桶限流原子 Lua 脚本（按租户或 IP 保护后端）**：

```lua
-- KEYS[1]: 限流键（如 rl:tenant:42:create_order）
-- ARGV[1]: 时间窗口毫秒数，ARGV[2]: 窗口允许最大请求数，ARGV[3]: 当
  前毫秒时间戳，ARGV[4]: 唯一成员 ID
redis.call('ZREMRANGEBYSCORE', KEYS[1], 0, tonumber(ARGV[3]) - tonum
  ber(ARGV[1]))
local current = redis.call('ZCARD', KEYS[1])
if current >= tonumber(ARGV[2]) then
    return 0  -- 触发限流：网关返回 429 + Retry-After
end
redis.call('ZADD', KEYS[1], tonumber(ARGV[3]), ARGV[4])
redis.call('PEXPIRE', KEYS[1], tonumber(ARGV[1]))
return 1
```

*(工程提醒：高 QPS 场景可用固定窗口计数或漏桶/令牌桶哈希结构进一步降低 Redis ZSet 内存开销，并以集群版 Redis 分片键避免热 Key)*

### 第 21 课 `【求职考证】` API 架构面试高频 5 问

| 面试问题 | 高分回答核心骨架 | 容易漏掉的加分点 |
| :--- | :--- | :--- |
| **幂等键怎么落地？** | 客户端 UUID + `(user_id, key)` 唯一键与业务同事务 + 响应快照 | 同 Key 不同请求体返 `422/409`；防重放窗口与 TTL 清理 |
| **游标分页为何快？** | 避开深度 `OFFSET` 扫丢前 N 行，利用 `(created_at, id)` 索引定位 | 单用时间戳会并发漏条；`LIMIT N+1` 判断 `has_more` |
| **Protobuf 如何兼容？** | 靠数字 tag 识别；只增不删不改类型；废弃标 `reserved` | `proto3` 用 `optional` 区分未传与零值；CI 跑 `buf breaking` |
| **GraphQL 如何防打爆？** | Per-Request `DataLoader` 消 N+1 + `depthLimit` + Cost 配额 | 生产禁未授权 Introspection；APQ 配合 CDN 缓存 |
| **SSE 还是 WebSocket？** | 单向流优先 SSE（纯 HTTP、代理友好、自带重连） | 提及 Nginx `proxy_buffering off;` 与 WS Ticket 鉴权 |

### 第 22 课 `【进阶精通】` 为待办接口编写 `OpenAPI` + `Idempotency-Key` 规范
#### 核心内容

**一句话：为待办接口编写 OpenAPI + Idempotency-Key 规范。**

验收清单：
1. `POST /v1/todos`：声明必填 `Idempotency-Key`（UUID），返回 `201 Created`；重复键返首次快照，参数冲突返 `409`。
2. `GET /v1/todos`：使用不透明 `cursor` 与 `limit`（`minimum: 1, maximum: 100, default: 20`），响应含 `{ items, next_cursor, has_more }`。
3. `PATCH /v1/todos/{id}`：局部更新，补齐 `400 / 401 / 403 / 404 / 409` 标准错误体（含 `code / detail / trace_id`）。
4. 全局定义 `BearerAuth` 安全方案、字符串 `maxLength`、`additionalProperties: false` 以及 `429` + `Retry-After`，并通过 `spectral lint` 零错误校验。

**完整最小可检验 `todo-openapi.yaml` 契约示例**：

```yaml
openapi: 3.1.0
info:
  title: Todo Workspace API
  version: 1.0.0
security:
  - bearerAuth: []
components:
  securitySchemes:
    bearerAuth:
      type: http
      scheme: bearer
      bearerFormat: JWT
  schemas:
    Problem:
      type: object
      required: [code, detail, trace_id]
      properties:
        code: { type: string, maxLength: 64 }
        detail: { type: string, maxLength: 300 }
        trace_id: { type: string, maxLength: 64 }
    TodoItem:
      type: object
      required: [id, title, done, created_at]
      additionalProperties: false
      properties:
        id: { type: string, description: "64 位雪花 ID 一律传字符串" }
        title: { type: string, minLength: 1, maxLength: 120 }
        done: { type: boolean }
        created_at: { type: string, format: date-time }
paths:
  /v1/todos:
    get:
      operationId: listTodos
      parameters:
        - { name: cursor, in: query, schema: { type: string, maxLength: 256 } }
        - { name: limit, in: query, schema: { type: integer, minimum: 1, maximum: 100, default: 20 } }
      responses:
        '200':
          description: OK
          content:
            application/json:
              schema:
                type: object
                required: [items, has_more]
                properties:
                  items: { type: array, items: { $ref: '#/components/schemas/TodoItem' } }
                  next_cursor: { type: [string, 'null'] }
                  has_more: { type: boolean }
        '429':
          description: Rate limited
          headers:
            Retry-After: { schema: { type: integer, minimum: 1 } }
          content:
            application/problem+json:
              schema: { $ref: '#/components/schemas/Problem' }
    post:
      operationId: createTodo
      parameters:
        - { name: Idempotency-Key, in: header, required: true, schema: { type: string, format: uuid } }
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [title]
              additionalProperties: false
              properties:
                title: { type: string, minLength: 1, maxLength: 120 }
      responses:
        '201': { description: Created, content: { application/json: { schema: { $ref: '#/components/schemas/TodoItem' } } } }
        '409': { description: Conflict, content: { application/problem+json: { schema: { $ref: '#/components/schemas/Problem' } } } }
        '429': { description: Rate limited, headers: { Retry-After: { schema: { type: integer } } } }
```

#### 核查与边界

**联调与契约验收命令**：

```bash
# 使用 curl 核验幂等创建、重复重放与游标翻页
IDEM_KEY=$(uuidgen)
curl -i -X POST http://127.0.0.1:8080/v1/todos \
  -H "Authorization: Bearer $TOKEN" \
  -H "Idempotency-Key: $IDEM_KEY" \
  -H "Content-Type: application/json" \
  -d '{"title":"Verify OpenAPI contract"}'
```

---
#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：基于 Go HTTP 骨架先跑通带幂等键的订单 REST 接口，再把同一业务能力抽成 Protobuf/gRPC 与 GraphQL 契约，避免三种协议各写一套校验和错误码。

**Lv1｜零基础最小版**

**要求**：Go 1.23+。先建目录：

```powershell
mkdir multi-protocol-orders
cd multi-protocol-orders
```

保存为 `main.go`。这个最小 HTTP 服务只监听本机，`Idempotency-Key` 相同则返回同一订单，`/healthz` 不访问数据库：

```go
package main
import (
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"sync"
)
type OrderRequest struct { SKU string `json:"sku"`; Quantity int `json:"quantity"` }
type Order struct { ID string `json:"order_id"`; SKU string `json:"sku"`; Quantity int `json:"quantity"` }
type Server struct {
	mu     sync.Mutex
	seq    int
	orders map[string]Order
	idem   map[string]string
}
func writeJSON(w http.ResponseWriter, status int, value any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	if err := json.NewEncoder(w).Encode(value); err != nil {
		log.Printf("encode response: %v", err)
	}
}
func (s *Server) createOrder(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "method_not_allowed"})
		return
	}
	key := r.Header.Get("Idempotency-Key") // 创建订单必须带幂等键，客户端重试才能安全复用同一结果
	if key == "" {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "idempotency_key_required"})
		return
	}
	r.Body = http.MaxBytesReader(w, r.Body, 1<<20) // 请求体限制为 1 MiB，避免超大 JSON 消耗内存
	var req OrderRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil || req.SKU == "" || req.Quantity < 1 || req.Quantity > 99 {
		writeJSON(w, http.StatusUnprocessableEntity, map[string]string{"error": "invalid_order"})
		return
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	if existingID, ok := s.idem[key]; ok { // 命中幂等键时返回原订单，而不是重复扣库存
		writeJSON(w, http.StatusOK, s.orders[existingID])
		return
	}
	s.seq++
	order := Order{ID: fmt.Sprintf("ORD-%04d", s.seq), SKU: req.SKU, Quantity: req.Quantity}
	s.orders[order.ID] = order
	s.idem[key] = order.ID // 订单与幂等键在同一把锁内落表，防止并发请求各自创建
	writeJSON(w, http.StatusCreated, order)
}
func main() {
	s := &Server{orders: map[string]Order{}, idem: map[string]string{}}
	mux := http.NewServeMux()
	mux.HandleFunc("/healthz", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, http.StatusOK, map[string]string{"status": "ok"})
	})
	mux.HandleFunc("/v1/orders", s.createOrder)
	log.Println("listening on 127.0.0.1:8080")
	log.Fatal(http.ListenAndServe("127.0.0.1:8080", mux))
}
```

**运行**（开两个终端，先启动服务再发两次请求）：

```powershell
go run main.go
curl.exe -i -X POST http://127.0.0.1:8080/v1/orders -H "Content-Type: application/json" -H "Idempotency-Key: req-001" -d "{\"sku\":\"BOOK-1\",\"quantity\":2}"
curl.exe -i -X POST http://127.0.0.1:8080/v1/orders -H "Content-Type: application/json" -H "Idempotency-Key: req-001" -d "{\"sku\":\"BOOK-1\",\"quantity\":2}"
```

**预期输出**：第一次为 `HTTP/1.1 201 Created` 和 `{"order_id":"ORD-0001","sku":"BOOK-1","quantity":2}`；第二次为 `HTTP/1.1 200 OK`，`order_id` 仍为 `ORD-0001`。

**真实报错**：若初始化 Server 时漏写 `idem: map[string]string{}`，首次写入会触发 `panic: assignment to entry in nil map`。原因是 Go 的 nil map 只能读不能写；**修法**：在构造 `Server` 时显式 `make(map[string]string)`，并把构造函数集中到一个 `NewServer()`，禁止零值直接接流量。

**Lv2｜进阶升级**

**目录**（契约、领域服务与协议适配器分层，三个入口共享同一应用服务）：

```text
multi-protocol-orders/
├── api/openapi.yaml
├── proto/orders.proto
├── graphql/schema.graphql
├── internal/service/order_service.go
├── internal/transport/http.go
├── internal/transport/grpc.go
└── internal/transport/graphql.go
```

先用同一份字段定义生成 `proto/orders.proto`。跨语言主键使用不可猜测的字符串订单号，不能把数据库自增 ID 直接暴露给客户端：

```protobuf
syntax = "proto3";

package orders.v1;
option go_package = "example.com/orders/gen/ordersv1;ordersv1"; // 显式 go_package 让不同服务的生成代码拥有稳定导入路径

service OrderService {
  rpc CreateOrder(CreateOrderRequest) returns (CreateOrderResponse); // 把创建订单建模为可演化契约，而不是临时拼 HTTP 字段
  rpc GetOrder(GetOrderRequest) returns (Order);
}

message CreateOrderRequest {
  string idempotency_key = 1; // gRPC 契约同样保留幂等键，三个协议入口共享同一语义
  string sku = 2;
  int32 quantity = 3;
}

message CreateOrderResponse {
  Order order = 1;
  bool replayed = 2; // 响应显式告诉调用方是否重放，便于客户端区分新单与旧单
}

message GetOrderRequest {
  string order_id = 1;
}

message Order {
  string order_id = 1;
  string sku = 2;
  int32 quantity = 3;
  string status = 4;
}
```

GraphQL 只做查询聚合，`createOrder` 仍调用同一个 `OrderService`，并在 resolver 内检查租户与字段权限，不能以“查询返回 200”掩盖越权：

```graphql
type Order {
  orderId: ID!
  sku: String!
  quantity: Int!
  status: OrderStatus!
}
enum OrderStatus { CREATED PAID CANCELLED }
input CreateOrderInput { sku: String! quantity: Int! }
type Query { order(orderId: ID!): Order }
type Mutation { createOrder(input: CreateOrderInput!): Order! }
```

三种入口统一把 `INVALID_ARGUMENT` 映射为 `422`、`NOT_FOUND` 映射为 `404`、限流映射为 `429` 并附 `Retry-After`；REST 的 `Idempotency-Key` 与 gRPC metadata、GraphQL header 使用同一个键。

**Lv3｜准上线加固**

- `.env.example` 列出监听地址、数据库连接和上游超时，真实密钥、TLS 私钥与生产 Token 放密钥管理并加入 `.gitignore`；日志不输出完整请求头和签名。
- 三套入口都生成或透传 `request_id`/`trace_id`，JSON 日志记录协议、方法、状态与耗时，脱敏 SKU 中的用户信息；只读 `/healthz` 检查进程，readiness 检查数据库与限流器。
- 客户端设置总超时与退避上限；下单按业务键幂等，重试不会重复扣库存；收到 `SIGTERM` 后停止接收新连接，等待在途请求并关闭连接池。
- OpenAPI/Proto 与字段白名单统一校验数量、长度和枚举；SQL 全部参数化并按租户过滤；GraphQL 禁止任意深度查询，配置查询成本上限与限流，管理接口最小权限。
- CI 运行契约兼容检查、buf breaking、Go 测试与压测；固定 protoc 与插件版本，发布时先生成代码和镜像，保留上一版随时回滚；配套工程见 [Go API 网关骨架](../../projects/mini-http-api-go-starter/README.md)。
- **验收 1**：REST、gRPC 与 GraphQL 对同一非法 SKU 返回一致的 `invalid_order`，同一幂等键重放只产生 1 条订单。**验收 2**：第 101 次突发请求返回 `429` 与 `Retry-After`，`/healthz` 仍为 200，慢查询/深查询被成本上限拒绝。
- **简历**：示例目标：统一 REST、gRPC 与 GraphQL 3 套契约，兼容性破坏 0，幂等键覆盖 100%，核心查询 P95 ≤120 ms。

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：5 种协议极简速查表
- **REST**：开放通用、浏览器与 CDN 友好；**gRPC**：内网高频强契约；**GraphQL**：复杂多端按需取数；**SSE**：单向流（AI 逐字输出/通知）；**WebSocket**：双向高频实时。

#### 附录 B：5 大常见 API 事故与首查方向
1. 下单/支付缺 `Idempotency-Key` → 检查数据库是否缺唯一键与同事务状态机。
2. Protobuf 误复用废弃 tag → 立刻比对 `.proto` 变更历史并启用 `buf breaking` 门禁。
3. 外部 HTTP 未设超时 → 审计所有 HTTP Client 连接/读写超时与重试放大倍数。
4. GraphQL 未限深度 → 检查网关是否拦截高深度/高 Cost 查询并关闭生产 Introspection。
5. Webhook 未验 `raw_body` 签名或未防 SSRF → 改为恒定时间验签 + DNS IP 私有段拦截。

#### 附录 C：Protobuf 兼容演化规范与 GraphQL 防 N+1/深度示例

```protobuf
syntax = "proto3";
package shop.v1;

// 铁律：不修改已有字段编号，弃用字段必须标 reserved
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
# GraphQL 生产需配置 depthLimit（如 maxDepth=5）与 Per-Request DataLoader 批查
query SafeOrderCard($id: ID!) {
  order(id: $id) {
    id
    amountCents
    status
  }
}
```

---

#### R3 定向补强 · api-grpc-graphql-course

##### 反适用边界：什么时候不要用
- 面向公众、缓存简单、资源关系稳定的接口优先 REST + OpenAPI；GraphQL 的灵活字段选择不适合直接开放任意递归查询，深度、复杂度和超时必须由服务端限制，不能靠客户端自律。
- 内部高频二进制调用且双方都能维护强契约时可改用 gRPC，但浏览器直连、普通团队调试成本和代理支持要先确认；流式连接也不是自动水平扩展。 不要为了“统一接口”把文件上传、长任务与实时推送全部塞入 GraphQL mutation，改为预签名上传、任务查询和订阅各司其职。

##### 最小实践闭环：同一库存查询的三次契约审查
- 只实现“按 SKU 查库存、保留库位”，分别写 REST JSON、gRPC proto 和 GraphQL 类型草案，不急着部署三套。 把缺 SKU、负数、字段改名、未知字段、部分库位失败五种变化放入契约，确认旧客户端哪一个能继续工作。
- 用 Schema 校验和样例请求生成可重复检查，记录 N+1 查询风险以及缓存键。 完成证据包括三份契约差异、兼容性判断、错误形状和一次字段弃用流程；最终只保留当前流量真正需要的接口，不为展示学过三种技术而全部上线。

##### 闭卷自测
<details class="qa-box">
<summary>1. 给 GraphQL 字段加非空就一定安全吗？</summary>
<p>不。非空错误会向上冒泡并清空父对象；先评估历史 nullable 数据的迁移，再收紧契约。</p>
</details>
<details class="qa-box">
<summary>2. gRPC 返回 OK，但业务失败放哪里？</summary>
<p>协议传输与业务结果分层：传输失败用状态码；可预期业务结果放明确结果消息或约定错误详情，避免所有失败都伪装成网络错误。</p>
</details>
<details class="qa-box">
<summary>3. 删除 REST 字段前首先查什么？</summary>
<p>查真实调用与版本窗口，先标记弃用并观测，旧版本停用后再删；不能只查本仓库引用。</p>
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 对外发布的接口即合同：只增可选字段、不删不改旧语义；64 位雪花整数 ID 在 JSON 中一律序列化为字符串防 JS 精度截断。
2. Protobuf 已废弃字段编号与名称用 `reserved` 永久锁死，CI 接入 `buf breaking` 拦截破坏性变更。
3. GraphQL 对外服务必须同时配置查询深度限制、复杂度配额、Per-Request `DataLoader` 与生产禁用未授权内省。

### 二、新人高频故障与排查顺序
> ⚠️ 典型事故：GraphQL 嵌套查询打垮 DB、gRPC 修改字段编号导致老客户端错位解码、WebSocket 缺心跳积攒僵尸连接、K8s L4 转发导致 gRPC 流量粘死在单 Pod。排查顺序：① Protobuf 检查 tag 编号与 `buf breaking`；② GraphQL 检查深度/Cost 与 `DataLoader` 生命周期；③ WS 核查 Ping/Pong 与退避重连；④ gRPC 确认使用 L7 代理或客户端负载均衡。

### 三、随身工具箱与组合用法
- `buf`（现代 Protobuf Lint、破坏性变更拦截与多语言代码生成）
- `grpcurl` / **Postman** / **Bruno**（免写客户端快速调试 gRPC 与 REST）
- `Spectral` / `oasdiff` / `openapi-typescript`（契约校验、兼容性比对与类型生成）

> **组合口诀**：对外生态优先 REST/OpenAPI → 内网高性能微服务优先 gRPC/Protobuf → 接口变更先过 `oasdiff` / `buf breaking` 契约门禁再上线。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`gRPC`** | gRPC Remote Procedure Call | 高性能服务间调用框架，微服务内部常用 |
| **`GraphQL`** | GraphQL | 前端按需声明返回字段的查询接口规范 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`REST`** | Representational State Transfer | 最常见的 HTTP 接口设计风格（GET/POST/PUT/DELETE） |
| **`WebSocket`** | WebSocket | 一次握手后双方随时互相发消息的双向长连接 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`CDN`** | Content Delivery Network | 内容分发网络：把静态资源缓存到离用户最近的节点加速 |
| **`HTTP/2`** | HTTP version 2 | 支持多路复用的升级版网页协议，同连接可并行传多个资源 |
| **`UUID`** | Universally Unique Identifier | 随机生成的全局唯一编号，多机生成也不易撞车 |
| **`SSRF`** | Server-Side Request Forgery | 服务端请求伪造：诱骗服务器访问自己内网地址 |
| **`CORS`** | Cross-Origin Resource Sharing | 浏览器同源安全放行规则，前后端不同域名常报它 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`QPS`** | Queries Per Second | 每秒请求/查询数，衡量系统压力 |


### 精通级毕业验收项目与交付标准（现代 API 架构与跨语言通信：REST / gRPC / GraphQL / WebSocket）

- **综合实战任务**：针对本课核心场景设计完整契约与状态机（含幂等、权限归属、对账或限流方案）。核心检验术语：`gRPC`、`GraphQL`、`HTTP`、`JSON`。
- **安全与边界红线**：涉及资金与身份严格保留可追溯审计流水。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 任何重试、越权参数或部分失败都不会造成重复扣费或越权泄密 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只靠前端隐藏按钮防越权，或未做唯一幂等键防并发重放 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
