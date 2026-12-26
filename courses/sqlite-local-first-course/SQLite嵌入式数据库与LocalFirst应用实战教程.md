# SQLite 嵌入式数据库与 Local-First 应用实战：WAL / FTS5 / 备份与 Web Wasm

> **官方直链**（适配基线：`SQLite 3.45+ · WAL · FTS5 · Strict Tables` · 核验 `2026-12`）：[SQLite 官网](https://www.sqlite.org/) · [WAL 模式详解](https://www.sqlite.org/wal.html) · [Litestream 实时 S3 备份](https://litestream.io/)
> *定位：独立开发者、桌面/App 嵌入式客户端、中小单机 SaaS 的**零运维神器**——零独立进程、一个文件搞定全部！*

## 阶段一：破除偏见与起手必开 PRAGMA（第 1–8 课）
### 第 1 课 `【核心必学】` **破除迷信**：SQLite 不只是玩具！读 QPS 上万的单机神器
### 第 2 课 `【核心必学】` 什么时候选 SQLite vs 什么时候切 PostgreSQL / MySQL？
单机读写/桌面端/手机端/边缘节点/日活数万的中小 SaaS → **SQLite 极其香！** 需要多机高频并发写、复杂分布式多副本 → 上 **PostgreSQL**！
### 第 3 课 `【核心必学】` 交互生成器：一键抄走 SQLite 生产必备 `PRAGMA`
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `sqlite_pragma_lab`。
### 第 4 课 `【核心必学】` **默认巨坑 #1**：外键默认居然是**关闭**的！（每次连接必执行 `PRAGMA foreign_keys = ON;`）
### 第 5 课 `【核心必学】` **默认巨坑 #2**：不开启 **`WAL` 模式**会导致读写互相死锁报 `database is locked`！
### 第 6 课 `【核心必学】` **默认巨坑 #3**：动态类型太宽松（数字列能塞字符串！）——新表一律加 **`STRICT`**！
### 第 7 课 `【核心必学】` `busy_timeout = 5000` 让短暂并发写自动优雅排队不报错
### 第 8 课 `【核心必学】` 绝对禁止把 SQLite 文件放进 **NFS/SMB 网络共享盘**（极易文件锁损坏！）

## 阶段二：进阶功能与 Python 实操（第 9–15 课）
### 第 9 课 `【核心必学】` `FTS5` 内置极速全文检索（告别 `LIKE '%kw%'`！）
### 第 10 课 `【核心必学】` 原生 `JSON1`、生成列与表达式索引
### 第 11 课 `【核心必学】` Python `sqlite3` 安全模板（WAL + 参数化 + 事务）
```python
import sqlite3

conn = sqlite3.connect("app.db", timeout=5.0)
conn.execute("PRAGMA journal_mode = WAL;")
conn.execute("PRAGMA synchronous = NORMAL;")
conn.execute("PRAGMA foreign_keys = ON;")
conn.execute("""
    CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL
    ) STRICT;
""")
with conn:  # 自动提交/异常回滚！
    conn.execute("INSERT INTO notes (title) VALUES (?)", ("学会开启 WAL 模式",))
```
### 第 12 课 `【核心必学】` `EXPLAIN QUERY PLAN` 检查走没走索引
### 第 13 课 `【核心必学】` 批量写提速 100 倍：包进**同一个事务**！
### 第 14 课 `【核心必学】` 写事务锁短化：`BEGIN IMMEDIATE` 防读写升级死锁！
### 第 15 课 `【核心必学】` `VACUUM` 回收空间与定期 `PRAGMA optimize`

## 阶段三：备份、Local-First 与浏览器 Wasm（第 16–22 课）
### 第 16 课 `【核心必学】` **危险操作**：运行中直接 `cp app.db` 可能损坏！（须用 `.backup` 或 `VACUUM INTO`！）
### 第 17 课 `【核心必学】` **`Litestream`**：把单机 SQLite WAL 秒级异步备份到 S3/OSS/R2！
### 第 18 课 `【核心必学】` SQLite + WebAssembly（OPFS）在浏览器本地跑真 SQL 数据库！
### 第 19 课 `【核心必学】` Local-First（本地优先）应用同步思想（离线秒开 + 增量 Sync）
### 第 20 课 `【核心必学】` 嵌入式敏感数据加密（SQLCipher 概念）
### 第 21 课 `【核心必学】` 数据库版本迁移（`PRAGMA user_version` 轻量管理！）
### 第 22 课 `【核心必学】` 毕业实战：用 SQLite + WAL + FTS5 写一个本地笔记检索后端

<details>
<summary>自测：为什么在 SQLite 运行写入期间，直接用 Linux cp app.db backup.db 复制数据库文件是不安全的？</summary>
直接 cp 可能只拷到事务写了一半的中间状态，或漏掉尚未合并进主文件的 -wal/-shm 日志文件，导致备份文件损坏或丢数据；正确姿势是使用在线备份 API、sqlite3 .backup 命令或 VACUUM INTO。
</details>

<details>
<summary>自测：为什么每次新建 SQLite 连接时都建议显式执行 PRAGMA foreign_keys = ON; 和 busy_timeout？</summary>
SQLite 出于历史兼容性考量，默认关闭外键约束检查且并发遇锁立即报错返回 SQLITE_BUSY；这两个连接级配置必须每次打开连接时重新设置才生效。
</details>

## 附录 A：避坑速查
- 记得**连接级**设置每次都要跑：`foreign_keys`、`busy_timeout`、`synchronous`、`cache_size`。
## 附录 B：配套衔接
- 大型多机并发库 → [《PostgreSQL》](../postgresql-course/postgresql_complete_course.html) · [《MySQL》](../mysql-zero-to-job/MySQL零基础到精通完整教程.html)

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 打开任何生产 SQLite 连接第 1 秒跑齐保命四件套：**`journal_mode=WAL` + `synchronous=NORMAL` + `foreign_keys=ON` + `busy_timeout=5000`**（外键默认是关的！），新表一律加 `STRICT`。
2. 运行中绝不直接 `cp app.db` 备份（会拷半截坏库！），必须用 **`.backup` / `VACUUM INTO`** 或挂载 **Litestream** 实时流式备份到 S3/R2！
3. 批量插入 1 万行若不包进同一个事务会慢上百倍；绝不把 SQLite 文件放进 NFS/SMB 网络共享盘（锁损坏高发！）。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：并发读写没开 `WAL` 模式满屏报 `database is locked`、忘了开 `PRAGMA foreign_keys = ON` 导致孤儿记录横行、直接 `cp` 正在写入的 `.db` 文件备份出坏库。救火顺序：① 连接初始化立刻执行 `PRAGMA journal_mode=WAL; busy_timeout=5000; foreign_keys=ON;`；② 备份改用 `.backup` 或 `VACUUM INTO`；③ 定期 `PRAGMA integrity_check;`。

### 三、随身工具箱与老手组合口诀
- Litestream（单机 SQLite 秒级异步容灾备份至对象存储神器）
- DB Browser for SQLite / Datasette（可视化浏览、查询与一键发数据看板）
- sqlite3 CLI（自带 `.schema` / `.backup` / `EXPLAIN QUERY PLAN`）

> **组合用法口诀**：本地桌面/App 首选 SQLite WAL + 单写队列 → 关键词搜索直接上内置 FTS5 少引外依赖 → 发版前用 `VACUUM INTO` 生成一致快照并校验。

### 四、「一招验真」带徒弟自检
- **通关动作**：用 Python/CLI 跑通开 `WAL` + `FTS5` 全文检索最小库，并亲手用 `VACUUM INTO` 在有事务打开的同时热备份出一个完整新文件。
