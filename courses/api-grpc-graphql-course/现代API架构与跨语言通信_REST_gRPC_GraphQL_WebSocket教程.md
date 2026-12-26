# 现代 API 架构与跨语言通信：REST / gRPC / GraphQL / WebSocket（22 课 + 2 附录）

> **官方规范与参考文档**：[OpenAPI 规范](https://www.openapis.org/) · [gRPC 官方文档](https://grpc.io/docs/) · [Protobuf 指南](https://protobuf.dev/) · [GraphQL 官网](https://graphql.org/learn/) · [MDN Server-Sent Events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events)
> *安全提示：一切 API 默认强制 HTTPS/TLS，**严格校验身份与对象归属、设置超时/限流/最大请求体大小**，杜绝“内网接口就裸奔”心态！*

> **前置知识与本课定位**：请先掌握 [《网络 / OS / 系统设计》](../network-os-sysdesign-course/计算机网络_OS_消息队列与系统设计深入教程.html) 及任一后端语言基础。

## 阶段一：选型全景与 REST 工程进阶（第 1–7 课）
### 第 1 课 `【核心必学】` 没有最好的协议，只有最适合场景的协议
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `api_protocol_chooser`。
### 第 2 课 `【核心必学】` RESTful 实用规范（别当教条派）
统一资源路径（`/v1/orders/{id}`）、正确 HTTP 动词与状态码（`200/201/400/401/403/404/409/429/500`）与一致的错误体 JSON（含 `trace_id` 方便排查！）。
### 第 3 课 `【核心必学】` **支付与下单生死线：幂等键（`Idempotency-Key`）**
用户网络抖动连点两次“提交付款”，服务端凭客户端带上的唯一 `Idempotency-Key` 保证 **只扣款 1 次、第 2 次直接返回首次结果！**
### 第 4 课 `【核心必学】` 游标分页（Cursor）vs 偏移分页（Offset）
数据量大或实时插入时，`LIMIT 100000, 20` 又慢又会重复漏项；用 `cursor` 游标稳定又飞快！
### 第 5 课 `【核心必学】` API 版本演化与向后兼容铁律
**永远只增不删不乱改老字段类型！** 字段弃用留足迁移期，大破坏性变更才升 `/v2/`。
### 第 6 课 `【核心必学】` `OpenAPI / Swagger` 契约先行
前后端先对齐接口契约并自动生成文档与 TypeScript/客户端 SDK，告别联调扯皮！
### 第 7 课 `【核心必学】` 限流（Rate Limit）、熔断与超时重试
**没有超时时间的 HTTP 调用就像定时炸弹！** 重试务必配合指数退避 + 抖动（Jitter），并仅对幂等操作安全重试！

## 阶段二：`gRPC` 与 `Protobuf` 强契约（第 8–13 课）
### 第 8 课 `【核心必学】` 为什么内网微服务爱用 `gRPC`？
基于 `HTTP/2` 多路复用 + **`Protobuf` 二进制序列化**，比 JSON 更省带宽、解析更快，且 Go/Java/Python/Rust/Kotlin/C++ 一份 `.proto` 自动生成强类型代码！
### 第 9 课 `【核心必学】` `Protobuf` 字段编号绝对不能乱改！
Protobuf 靠 **数字 tag（`= 1`, `= 2`）** 识别字段而不是字段名！删旧字段必须标记 `reserved 3;`，绝不把老编号挪给别的新字段用（否则老客户端数据全串位爆炸！）。
### 第 10 课 `【核心必学】` gRPC 四种通信模式
Unary（一问一答）、Server Streaming、Client Streaming、Bidirectional Streaming（双向流）。
### 第 11 课 `【进阶精通】` Deadline 超时传递与拦截器（Interceptor）
把剩余超时预算顺着调用链透传下去，防止上游早超时放弃了，下游还在傻跑 30 秒烧资源！
### 第 12 课 `【核心必学】` 浏览器怎么调 gRPC？（`gRPC-Web` / `Connect`）
普通浏览器限制直接控制原生 HTTP/2 帧，通常通过 Envoy 网关或 `Connect-RPC` 暴露给前端。
### 第 13 课 `【核心必学】` JSON vs Protobuf 实事求是对比
对外开放、调试排查、浏览器直连优先 JSON；内网高频、多语言强契约、物联网省流量优先 Protobuf！

<details>
<summary>自测：在修改一个线上已经在用的 .proto 文件时，为什么删掉字段 3 后绝不能把编号 3 重新分配给新字段？</summary>
Protobuf 序列化不带字段名，完全依赖数字编号匹配。复用编号 3 会导致新老版本服务把旧字段的字节数据错解成新字段！应使用 reserved 3; 永久锁定废弃编号。
</details>

## 阶段三：`GraphQL` 与实时推送（第 14–22 课）
### 第 14 课 `【核心必学】` `GraphQL` 解决什么痛点？
单端点按客户端所需字段精确查询，解决移动端“字段拿太多浪费流量 / 调 5 个接口拼页面”。
### 第 15 课 `【核心必学】` GraphQL 两大工程坑：`N+1` 与恶意深层查询
- 查 50 篇文章各自作者触发 `1 + 50` 次 SQL → 用 **`DataLoader` 批处理合并** 解决！
- 防止攻击者发 `100 层嵌套查询` 打瘫服务器 → **限制最大查询深度、复杂度成本评分与超时！**
### 第 16 课 `【核心必学】` GraphQL 缓存难题 vs REST 天然 HTTP 缓存
REST `GET` 天然走浏览器和 CDN 缓存；GraphQL 多走 `POST`，缓存成本明显更高！
### 第 17 课 `【核心必学】` **`SSE`：AI 大模型流式输出的黄金搭档**
`Content-Type: text/event-stream`，纯 HTTP 单向流、穿透代理友好、原生支持断线重连！
### 第 18 课 `【核心必学】` `WebSocket` 心跳、重连与鉴权
加 Ping/Pong 心跳踢僵尸连接、断线用指数退避重连防止百万客户端同时压垮刚恢复的服务器（惊群效应！）。
### 第 19 课 `【核心必学】` Webhook 设计：给第三方发事件回调
务必加 **HMAC 时间戳签名校验（防伪造与重放！）**，并要求对方快速返回 `200`，失败异步退避重试。
### 第 20 课 `【核心必学】` 统一 API 网关（鉴权/限流/审计/CORS）
把横切关注点收口网关，让业务服务专心写逻辑。
### 第 21 课 `【求职考证】` API 架构面试高频 5 问
幂等键实现、游标分页、Protobuf 兼容性、GraphQL N+1 与防御、SSE vs WebSocket。
### 第 22 课 `【通关实战】` 为一个虚拟待办接口写清 `OpenAPI` + `Idempotency-Key` 规范
包含创建/列表（游标）/更新状态/统一错误结构与限流响应头 `429` 定义！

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
