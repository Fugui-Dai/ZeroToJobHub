# backend-auth-outbox-starter

零第三方依赖（纯 Python 3.11+ 标准库 + SQLite WAL）的**服务端生产模式最小可运行参考工程**，配套站内《认证授权与身份安全》《业务后端核心实战》《分布式系统深入》《SQLite 与本地优先》《服务端性能调优》使用。

## 演示的核心模式
1. **`scrypt` + 随机盐 + 常量时间比较**：密码哈希存储铁律
2. **`HttpOnly; SameSite=Lax` 服务端 Session**：数据库中只存 Token SHA-256 哈希，支持瞬时吊销
3. **IDOR 水平越权防御**：查询强制带 `AND user_id = ?`
4. **`Idempotency-Key` 幂等下单**：重复提交返回同一订单（`replayed: true`）
5. **Transactional Outbox 事务发件箱**：订单与 `outbox_events` 在同一个本地事务内原子提交
6. **`/healthz` 与 `/metrics`**：低基数 Prometheus 指标输出

## 运行与自检
```powershell
python test_smoke.py   # 一键运行全部 8 项端到端安全/幂等/越权/Outbox 断言
python server.py       # 本地启动 http://127.0.0.1:8090
```
