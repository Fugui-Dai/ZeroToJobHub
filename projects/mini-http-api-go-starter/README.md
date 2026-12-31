# Go 标准库 HTTP API 最小生产骨架

零第三方依赖的 Go 1.22+ `net/http` 服务，演示健康检查、令牌桶限流、请求 ID 日志、请求超时与优雅停机。默认只监听回环地址，不硬编码令牌或密钥。

## 30 秒运行

终端 A：

```powershell
cd E:\ZeroToJobHub\projects\mini-http-api-go-starter
go run .
```

终端 B：

```powershell
curl.exe http://127.0.0.1:8080/healthz
curl.exe -X POST http://127.0.0.1:8080/v1/echo -H "Content-Type: application/json" -d '{\"message\":\"hello\"}'
curl.exe "http://127.0.0.1:8080/v1/slow?wait=3s"
```

预期：健康检查返回 `200`；回显返回 `request_id`；慢请求约 2 秒后得到 `503`；连续快速调用会出现 `429` 与 `Retry-After`。

## 中间件顺序

```text
请求
  ↓
recovery → request ID → timeout → rate limit → ServeMux
  ↓
JSON 响应 + X-Request-ID + 结构化日志
```

- **令牌桶**：容量 `RATE_BURST`，每秒补充 `RATE_PER_SECOND` 个令牌；`/healthz` 不受限。
- **context 超时**：`http.TimeoutHandler` 到期会取消请求上下文并返回 `503`。
- **优雅停机**：收到 `Ctrl+C` 或 `SIGTERM` 后停止接收新连接，在 `SHUTDOWN_GRACE` 内等待在途请求。

## 环境变量

| 变量 | 默认值 | 说明 |
|---|---|---|
| `ADDR` | `127.0.0.1:8080` | 监听地址，生产环境不要裸露公网调试端口 |
| `RATE_PER_SECOND` | `5` | 每秒补充令牌数 |
| `RATE_BURST` | `10` | 桶容量 |
| `REQUEST_TIMEOUT` | `2s` | 单请求超时 |
| `SHUTDOWN_GRACE` | `5s` | 优雅停机等待时间 |

## 验收

1. 用 `curl.exe -i` 确认 `X-Request-ID`、状态码与 JSON 响应一致。
2. 20 个并发快速请求中，至少一部分返回 `429`，且 `/healthz` 仍为 `200`。
3. 运行中按 `Ctrl+C`，日志应依次出现 `shutdown signal received` 与 `graceful shutdown complete`。

> 这是单实例教学骨架。生产部署仍需 TLS、真实身份鉴权、分布式限流、访问日志脱敏和官方最新 Go 安全公告核对。
