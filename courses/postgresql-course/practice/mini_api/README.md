# mini_api：FastAPI + PostgreSQL 最小可运行后端脚手架

对应教程 **第 37、38、55、64 课**，已内置：
- `psycopg_pool` 连接池 & 参数化查询（彻底防 SQL 注入）
- 游标分页 `GET /books?after_id=0&limit=20`
- 事务 + 幂等键防重 + 原子扣库存防超卖 `POST /orders`
- `pytest` 基础单元测试与参数校验测试（无需数据库也能先跑绿灯！）

## 启动步骤

1. 先跑好数据库：`docker compose up -d`（位于上一级 `practice/`），并执行 `bookstore_setup.sql`；
2. 复制环境变量文件为 `.env`，改成你的真实密码（Win PowerShell：`Copy-Item .env.example .env`；macOS / Linux：`cp .env.example .env`）；
3. 创建虚拟环境并安装依赖（按系统选激活命令）：
   ```bash
   # Windows (PowerShell):
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

   # macOS / Linux:
   python3 -m venv .venv
   source .venv/bin/activate

   # 激活后三平台统一安装：
   pip install -r requirements.txt
   ```
4. 运行测试与启动服务（三平台通用）：
   ```bash
   pytest -v
   uvicorn main:app --reload
   ```
5. 浏览器打开 `http://127.0.0.1:8000/docs` 直接点按钮测试全部接口！

## 进阶改造挑战（写进你的简历亮点！）
- 增加 `users` 表 + `Argon2` 密码哈希 + JWT 登录态（见第 63 课）；
- 给 `GET /books` 热点排行加上 Redis 60 秒缓存（见第 41 课）；
- 引入 Alembic 表结构迁移（见第 40 课）。
