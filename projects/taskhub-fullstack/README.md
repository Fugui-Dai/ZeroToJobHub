# TaskHub · 零依赖全栈毕业实战项目（FastAPI + SQLite + 离线前端 + 自动化测试 + Docker）

这是一个**真正能一键跑起来、可直接用于练手、改写、补 E2E / 压测并写进简历**的端到端全栈工程样本！

## 架构图

```text
浏览器（100% 离线 static/index.html，深浅色 + SVG 统计 + 防 XSS textContent）
   │  REST JSON + Bearer Token（HMAC-SHA256 签名）
   ▼
FastAPI 后端（app.py）
   ├─ scrypt 加盐密码哈希（绝不存明文 / MD5）
   ├─ Pydantic 入参校验（防空白 / 超长 / 非法状态）
   ├─ 严格资源归属校验（user_id 隔离，防 IDOR 越权）
   └─ 参数化 SQLite 查询（WAL 模式 + 索引 + 外键，防 SQL 注入）
```

## 一键运行

### 方式 1：本机 Python 直接启动
```powershell
cd E:\ZeroToJobHub\projects\taskhub-fullstack
python -m uvicorn app:app --host 127.0.0.1 --port 8000 --reload
```
打开浏览器访问 `http://127.0.0.1:8000/`（交互式 API 文档在 `http://127.0.0.1:8000/docs`）。

### 方式 2：Docker Compose 一键部署
```bash
cp .env.example .env  # 并替换为随机强密钥！
docker compose up --build -d
```

## 运行自动化接口与安全测试

```powershell
cd E:\ZeroToJobHub\projects\taskhub-fullstack
python -m unittest -v test_api.py
```

测试已覆盖：健康检查、注册/重复注册 409、密码确为 `scrypt` 哈希、错误密码 401、未登录拦截 401、空白标题 422、**跨用户 IDOR 越权篡改/删除拦截 404**、SQL 注入载荷拦截、统计指标联动与删除！

## 核心 API 一览

| 方法 | 路径 | 说明 | 鉴权 |
| :---: | :--- | :--- | :---: |
| `GET` | `/api/health` | 健康检查（供 Docker/监控探测） | 否 |
| `POST` | `/api/auth/register` | 注册并返回签名 Token | 否 |
| `POST` | `/api/auth/login` | 登录并返回签名 Token | 否 |
| `GET` | `/api/tasks?status=&q=` | 查询当前用户任务（支持状态+关键词） | ✅ |
| `POST` | `/api/tasks` | 创建任务 | ✅ |
| `PATCH` | `/api/tasks/{id}` | 修改/切换状态 | ✅ |
| `DELETE` | `/api/tasks/{id}` | 删除任务 | ✅ |
| `GET` | `/api/stats` | 状态汇总与完成率 | ✅ |

## 面试 3 层追问标准参考（读懂后换成你自己的话！）

1. **为什么密码用 `scrypt` 加盐而不用 `MD5` / `SHA256`？**
   - `MD5/SHA256` 算得太快，GPU 每秒可撞几十亿次且无盐易撞彩虹表；`scrypt` 既加随机盐又故意消耗内存和 CPU，极大提高暴力破解成本。
2. **如果并发/数据量翻 100 倍，这套架构哪一环先扛不住？怎么演进？**
   - 单机 SQLite 写锁最先成瓶颈 → 迁移到 **PostgreSQL / MySQL** + 连接池；热点 `/api/stats` 加 **Redis 缓存**；多实例部署务必配置**统一的 `TASKHUB_SECRET` 环境变量**（或升级非对称 JWT/RS256）并前面挂 Nginx 负载均衡。
3. **你用什么方法确保没有越权（IDOR）和 SQL 注入？**
   - 所有任务读写/删除 SQL 强制带 `AND user_id = ?` 绑定 Token 身份；全部查询使用参数化 `?` 占位符；并用 `test_api.py` 自动化测试真实模拟用户 B 改删用户 A 的任务和 `' OR '1'='1` 载荷。
