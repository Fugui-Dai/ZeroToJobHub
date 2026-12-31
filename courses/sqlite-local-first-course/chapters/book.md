# SQLite 嵌入式数据库与 Local-First 应用实战：WAL / FTS5 / 备份与 Web Wasm

> **一分钟学习坐标**
> - **现行基线**：使用当前受支持 SQLite 3；STRICT 表与 PRAGMA 能力以实际 sqlite_version() 为准。
> - **主线范围**：连接初始化 → STRICT 表 → WAL 写入
> - **完成证据**：
> - **边界提醒**：本地数据也要备份、加密或最小收集；跨设备同步涉及个人信息时遵守授权、删除和隐私要求。

> **官方直链**（适配基线：`SQLite 3.45+ · WAL · FTS5 · Strict Tables` · 核验 `2026-12`，参数细节以官方最新文档为准）：[SQLite 官网](https://www.sqlite.org/) · [WAL 模式详解](https://www.sqlite.org/wal.html) · [Litestream 实时 S3 备份](https://litestream.io/)
>
> **跨课衔接**：需要多机并发写入、复杂行锁或异地多活时，可迁移至 [《PostgreSQL》](../postgresql-course/postgresql_complete_course.html) 或 [《MySQL》](../mysql-zero-to-job/MySQL零基础到精通完整教程.html)。
>
> **主流开发工具 / IDE**：推荐使用 **DataGrip / DBeaver**、**DB Browser for SQLite** 或 **VS Code（SQL/YAML 扩展）**，勿用系统记事本编写 SQL 与配置。

---

## 阶段一：破除偏见与起手必开 PRAGMA（第 1–8 课）

### 第 1 课 `【核心必学】` SQLite 定位、架构原理与核心术语

如果把 MySQL / PostgreSQL 比作需要独立厨师与传菜员的大型餐厅厨房（走 TCP 网络、维护连接池、协议序列化），SQLite 就是桌面上的便携电磁炉：它以动态库形式直接嵌入业务进程内存，一次查询即一次本地函数调用加页缓存读取，**零网络往返延迟（RTT）**。手机聊天记录、浏览器历史与操作系统相册索引底层均广泛采用 SQLite。

**底层存储一页纸原理**：SQLite 将整个 `.db` 文件切分为固定大小的**页（Page，默认 `4,096` 字节）**，每张表和索引都是磁盘上的 B-Tree。普通表默认带有隐藏 64 位整数主键 **`rowid`**（表按 `rowid` 聚簇组织）；仅含短主键且无大字段的纯键值映射表可评估 `WITHOUT ROWID` 省去二次回表。

#### SQLite WAL 模式读写架构与项目目录布局

```text
+----------------------- 应用进程 (Python / Go / Node / Rust) -----------------------+
|  [ Conn A (读) ]    [ Conn B (读) ]    [ Conn C (唯一写者) ]                         |
+----------│------------------│------------------│-----------------------------------+
           └──────────────────┼──────────────────┘
                              ▼
                     [ SQLite 引擎 + Page Cache ]
                 ┌────────────┼────────────┐
                 ▼            ▼            ▼
            [ app.db ]   [ app.db-wal ] [ app.db-shm ]
            主数据文件     追加写预写日志   本地共享内存索引
                              │
                              ▼ (可选旁路流式异步备份)
                     [ Litestream ] ──▶ S3 / OSS / R2
```

```text
my-sqlite-app/
├── data/
│   ├── app.db          # 生产主库（严禁放 NFS/SMB 网络盘或提交 Git）
│   ├── app.db-wal      # WAL 日志（勿手动删除）
│   └── app.db-shm      # 共享内存索引（勿手动删除）
├── migrations/         # 版本化 SQL 迁移脚本（配合 PRAGMA user_version）
├── backups/            # VACUUM INTO / .backup 快照存放目录
└── src/db.py           # 统一连接工厂（自动刷齐 PRAGMA 与 closing）
```

**核心术语速查**：
- **单文件数据库**：无独立服务端进程，所有表与索引均保存在单个本地文件。
- **`WAL`（Write-Ahead Logging）**：预写日志模式，允许读写并发互不阻塞。
- **`PRAGMA`**：SQLite 专有配置与体检指令，分**持久化级**（写入文件头）与**连接级**（每次连接须执行）。
- **`FTS5`**：内置全文检索虚拟表，支持 BM25 相关性排序与高亮片段。
- **`Local-First`**：优先读写本地 SQLite 实现离线可用与即时响应，联网后后台增量同步。

```bash
# 查看本机 SQLite 版本与编译期特性（确认 FTS5 / JSON / WAL 支持）
sqlite3 --version
sqlite3 :memory: "PRAGMA compile_options;" | grep -E "FTS5|JSON|WAL"
```

**最小练习**：在本机终端运行 `sqlite3 --version` 与 `PRAGMA compile_options;` 检查是否包含 `ENABLE_FTS5`。

---

### 第 2 课 `【核心必学】` 选型矩阵：SQLite vs PostgreSQL / MySQL

| 维度 | SQLite（WAL） | PostgreSQL / MySQL |
| :--- | :--- | :--- |
| 部署形态 | 嵌入进程、零独立运维 | 独立服务端进程 + 连接池 |
| 并发模型 | 多读并发 + **单写者（Single Writer）** | 多读多写 + 行级锁/MVCC |
| 典型适用场景 | 桌面/移动端、IoT、CLI、读多写少单机 SaaS | 多实例 Web 后端、高频并发写、异地副本 |
| 跨机共享盘 | **不支持**（NFS/SMB 易损锁） | 原生支持网络协议共享访问 |
| 金额字段存储 | `INTEGER` 存“分”或定标整数（**禁用 `REAL`**） | `DECIMAL(p,s)` / `NUMERIC(p,s)` |

**何时应从 SQLite 迁往 PostgreSQL / MySQL（触发信号清单）**：
- 业务需要水平扩展到 **2 台及以上无状态应用服务器**共享读写同一业务库；
- 监测到持续出现 `SQLITE_BUSY` 排队延迟或 P99 写事务等待 > `100ms`；
- 单库需细粒度权限隔离（多角色只读/只写账号）、逻辑复制或高并发写入流水（秒级数千独立写事务）。

```sql
-- 快速测试当前硬盘 WAL 模式下单事务写入耗时
PRAGMA journal_mode = WAL;
.timer on
BEGIN IMMEDIATE;
INSERT INTO audit_logs(action, created_at) VALUES ('login', unixepoch());
COMMIT;
```

**最小练习**：列出 2 个适合 SQLite 的项目场景与 2 个应直接选用 PostgreSQL 的场景。

---

### 第 3 课 `【核心必学】` 生产必备 `PRAGMA` 参数表与交互生成器

SQLite 出厂默认偏向兼容老旧环境，上线前需按部署场景刷齐 `PRAGMA`。

| `PRAGMA` 指令 | 作用域 | 默认值 | 生产推荐值 | 作用说明 |
| :--- | :--- | :--- | :--- | :--- |
| `journal_mode` | 持久化（文件头） | `DELETE` | `WAL` | 开启读写并发并提升写入性能 |
| `synchronous` | 连接级 | `FULL` | `NORMAL`（WAL 下） | 兼顾断电安全与高吞吐 |
| `foreign_keys` | 连接级 | `OFF` (0) | `ON` (1) | 强制校验外键约束，防孤儿记录 |
| `busy_timeout` | 连接级 | `0` | `5000` (ms) | 遇写锁等待排队，避免瞬抛忙错误 |
| `temp_store` | 连接级 | `DEFAULT` | `MEMORY` | 临时表/排序优先放内存 |
| `cache_size` | 连接级 | `-2000` (~2MB) | `-64000` (~64MB) | 负值单位 KB，增大页缓存减少磁盘读 |
| `wal_autocheckpoint` | 连接级 | `1000` (~4MB) | `1000` | 控制 WAL 自动合并频率 |

#### `synchronous` 三档安全性权衡表（WAL 模式下）

| 档位 | 进程崩溃丢数据 | 整机断电丢最新事务 | 写入性能 | 适用场景 |
| :--- | :---: | :---: | :---: | :--- |
| `OFF` | 不丢（靠 OS 刷盘） | **可能损坏库文件** | 极高 | 仅可随时重建的临时缓存/测试库 |
| **`NORMAL`** | 不丢 | 极小概率回退最后一次 Checkpoint 前（不损坏库） | **高** | 绝大多数单机 Web 与桌面生产默认 |
| `FULL` | 不丢 | 几乎不丢（每次提交 `fsync`） | 中 | 本地金融/高一致性离线账本 |

<!-- WIDGET:sqlite_pragma_lab -->

```sql
-- 生产单机 Web 服务通用起手配置
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA foreign_keys = ON;
PRAGMA busy_timeout = 5000;
PRAGMA temp_store = MEMORY;
PRAGMA cache_size = -64000;
```

**连接池提醒**：使用 SQLAlchemy、Go `database/sql` 或 Node 连接池时，把**连接级** `PRAGMA` 写入 `on_connect` 初始化钩子或 DSN 参数，确保每条新连接均生效。

**最小练习**：用上方生成器生成桌面客户端与单机 Web 两种场景的配置并核对作用域差异。

---

### 第 4 课 `【核心必学】` 外键默认关闭（`PRAGMA foreign_keys = ON;`）

为兼容历史版本，SQLite 默认不校验外键约束：即使 DDL 写了 `REFERENCES users(id)`，插入不存在的 `user_id` 仍会成功，长期产生“孤儿数据”。

**错误写法 vs 正确写法**：
```sql
-- ✗ 错误：未开 foreign_keys 或在 BEGIN 事务内执行（事务内会被静默忽略）
BEGIN;
PRAGMA foreign_keys = ON;
INSERT INTO orders(user_id) VALUES (999);  -- 静默成功

-- ✓ 正确：在建立连接后、开启任何事务之前执行并确认返回 1
PRAGMA foreign_keys = ON;
PRAGMA foreign_keys;

CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL) STRICT;
CREATE TABLE orders (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT
) STRICT;
-- 下面将按预期报错: FOREIGN KEY constraint failed
INSERT INTO orders(user_id) VALUES (999);

-- 巡检历史存量库是否存在孤儿外键记录
PRAGMA foreign_key_check;
```

| 外键级联策略 | 删除父行时的行为 | 推荐场景 |
| :--- | :--- | :--- |
| `ON DELETE RESTRICT` | 存在子行则报错拒绝删父 | 订单、账单、合同等不可误删核心表 |
| `ON DELETE CASCADE` | 连带自动删除所有子行 | 纯附属明细/缓存标签（防误删整树） |
| `ON DELETE SET NULL` | 将子行外键置为 `NULL` | 审计日志保留但解除用户引用 |

**最小练习**：在内存库测试开启前与开启后向子表插入无效外键的报错差异。

---

### 第 5 课 `【核心必学】` `WAL` 模式解决读写互锁（`database is locked`）

默认 `DELETE` 回滚日志模式下，写操作会独占文件并阻塞全部读取。开启 **WAL** 后，新变更顺序追加写入伴生文件 `app.db-wal`，读者基于一致性快照读取主库 + 已提交 WAL 片段，实现**读写并发互不阻塞**，后台定期 Checkpoint 合并回主文件。

```sql
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA wal_autocheckpoint;
-- 排查 -wal 文件膨胀时查看三元组 (busy, log_frames, checkpointed_frames)
PRAGMA wal_checkpoint(PASSIVE);
```

**`-wal` 文件无限膨胀排障**：若某条**读事务长期未提交或游标未关闭**，Checkpoint 无法越过该读者使用的历史快照帧，导致 `-wal` 文件一路飙升到数 GB。解决：在应用层确保读完结果及时释放游标/提交事务，避免长周期挂着空闲 `SELECT` 事务。

| Checkpoint 模式 | 阻塞读写 | 行为说明 |
| :--- | :---: | :--- |
| `PASSIVE` | 否 | 尽力合并，遇活跃读者立即停下 |
| `FULL` | 轻微 | 等现有写者结束后推进合并 |
| `RESTART` | 较强 | 等所有旧读者退出后从头复用 WAL |
| `TRUNCATE` | 较强 | 合并并将 `-wal` 文件截断归零字节 |

**运维红线**：开启 WAL 后同目录生成的 `app.db-wal` 与 `app.db-shm` 存放尚未合并进主库的最新已提交事务，**禁止手动删除或单独只拷贝 `app.db`**。

**最小练习**：查询 `PRAGMA journal_mode;` 确认返回字符串 `wal`。

---

### 第 6 课 `【核心必学】` 动态类型陷阱与 `STRICT` 强类型表

传统 SQLite 采用动态类型亲和性（Type Affinity），向 `INTEGER` 列插入 `"二十八"` 不会报错，易导致后续 `SUM`、排序和范围过滤结果失真。SQLite 3.37+ 提供表级 **`STRICT`** 关键字强制拦截错误类型。

**错误写法 vs 正确写法**：
```sql
-- ✗ 错误：未加 STRICT，且用 REAL 浮点存价格
CREATE TABLE bad_products (id INTEGER PRIMARY KEY, price REAL, qty INTEGER);
INSERT INTO bad_products(price, qty) VALUES (0.1 + 0.2, 'ten'); -- 静默写入脏数据

-- ✓ 正确：STRICT 强类型 + 金额使用 INTEGER 存“分” + CHECK 约束
CREATE TABLE products (
  id INTEGER PRIMARY KEY,
  sku TEXT NOT NULL UNIQUE,
  price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
  weight REAL DEFAULT 0.0,
  meta BLOB
) STRICT;
-- 报错拦截: cannot store TEXT value in INTEGER column products.price_cents
INSERT INTO products(sku, price_cents) VALUES ('SKU-001', '99元');
```

| 细节 | `INTEGER PRIMARY KEY` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| :--- | :--- | :--- |
| ID 复用 | 删除最大行后可能复用旧 ID | 额外维护 `sqlite_sequence` 表确保永不复用 |
| 性能开销 | 更低（推荐默认） | 略高（写入需多改一次元数据表） |

**`STRICT` 表约束**：仅允许 `INT`、`INTEGER`、`REAL`、`TEXT`、`BLOB`、`ANY` 六种类型名；时间统一用 `INTEGER`（Unix 秒/毫秒时间戳）或 `TEXT`（ISO-8601 字符串）。

**最小练习**：创建一张含 `CHECK (amount_cents >= 0)` 的 `STRICT` 账单表并验证非法文本插入被拦截。

---

### 第 7 课 `【核心必学】` `busy_timeout = 5000` 让短暂并发写排队重试

即使开启 WAL，同一瞬间仍仅允许一个写事务落盘。默认 `busy_timeout = 0` 时，第二位并发写者会立刻抛 `SQLITE_BUSY (database is locked)`。配置 `busy_timeout = 5000` 后，引擎自动短暂停顿重试最多 5 秒。

```python
import sqlite3

# Python: timeout 参数（秒）与 PRAGMA busy_timeout（毫秒）双保险配置
conn = sqlite3.connect("app.db", timeout=5.0)
conn.execute("PRAGMA busy_timeout = 5000;")
```

```text
多语言连接池并发写黄金设置速查：
- Go (database/sql):   写池 db.SetMaxOpenConns(1) 避免进程内抢锁；读池单独多连接开 ?mode=ro
- Node (better-sqlite3): 同步 API 无并发争抢，只需 db.pragma('busy_timeout = 5000')
- Python (Web 多线程): 每线程独立连接 + busy_timeout=5000 + BEGIN IMMEDIATE
```

**阈值建议**：Web 服务一般设为 `3000–5000` ms；过大（如 `60000` ms）会长期阻塞上游 HTTP 工作线程引发雪崩。

**最小练习**：说明为什么配合 `busy_timeout` 仍需在第 14 课使用 `BEGIN IMMEDIATE` 避免锁升级死锁。

---

### 第 8 课 `【核心必学】` 禁用 NFS/SMB 网络共享盘

SQLite 并发锁与 WAL `-shm` 共享内存依赖本地操作系统内核的 POSIX 文件锁与 `mmap` 一致性。将 `.db` 文件放入 NFS、SMB、EFS 或云盘同步目录（OneDrive/Dropbox/iCloud）时，缓存延迟与丢锁极易造成 **`database disk image is malformed`** 损坏。

```bash
# 确认挂载类型为本地块存储（ext4 / xfs / apfs），而非 nfs / cifs / fuse.sshfs
df -T /var/lib/myapp/app.db

# 定期轻量完整性检查，返回 ok 为正常（大库全检用 integrity_check）
sqlite3 /var/lib/myapp/app.db "PRAGMA quick_check;"

# 遭遇文件头或 B-Tree 损坏时的只读抢救导出尝试（勿覆盖原文件）
sqlite3 damaged.db ".recover" | sqlite3 rescued.db
```

**容器部署约束**：Docker/K8s 部署 SQLite 时使用本地 SSD 或单节点独占云盘（`ReadWriteOnce`），且副本数固定 `replicas: 1`。

**最小练习**：在本地环境检查 SQLite 数据库所在挂载点的文件系统类型。

---

## 阶段二：进阶功能与 Python 实操（第 9–15 课）

### 第 9 课 `【核心必学】` `FTS5` 内置全文检索（替代 `LIKE '%kw%'`）

`LIKE '%关键字%'` 无法利用 B-Tree 索引前缀，需全表扫描。内置 **`FTS5`** 虚表通过倒排索引与 **BM25** 评分实现毫秒级关键词检索与高亮。

```sql
-- trigram 分词器适合中英文子串（要求搜索词 ≥ 3 个字符）
CREATE VIRTUAL TABLE notes_fts USING fts5(
  title, body,
  tokenize = 'trigram'
);

INSERT INTO notes_fts(title, body) VALUES
  ('SQLite 实战', '开启 WAL 模式解决并发锁问题'),
  ('索引优化', '用 FTS5 替代模糊 LIKE 查询');

SELECT title, snippet(notes_fts, 1, '【', '】', '...', 12) AS hit
FROM notes_fts
WHERE notes_fts MATCH '"WAL"'   -- 双引号转义用户输入，防止特殊符号报 fts5: syntax error
ORDER BY bm25(notes_fts);

-- 若外部内容表与 FTS5 索引失步，可一键全量重建与校验
INSERT INTO notes_fts(notes_fts) VALUES('rebuild');
INSERT INTO notes_fts(notes_fts) VALUES('integrity-check');
```

**输入安全坑**：用户直接输入含 `-`、`*`、`:`、`"` 的查询词直接传进 `MATCH` 会触发 `fts5: syntax error`（或误解析为布尔/列过滤语法）。应先转义双引号（`"` → `""`）再整体包在双引号短语内。注意：`trigram` 对少于 3 个字符的短词（如 2 字中文“并发”）无法命中索引，短中文词检索需在应用层先做 `jieba` 分词再写入 `unicode61` 虚表，或降级配合 `LIKE`。

**最小练习**：对比短中文词（如 2 字“并发”）在 `trigram` 与“外部 `jieba` 分词 + `unicode61`”两种方案下的召回差异。

---

### 第 10 课 `【核心必学】` 原生 `JSON1`、生成列与表达式索引

SQLite 3.38+ 默认集成 JSON 操作符（`->` 返回带引号 JSON 片段，**`->>` 返回拆箱纯 SQL 值**）。结合虚拟生成列 + 普通索引即可避免 JSON 过滤全表扫描；配合 `json_each` 可把 JSON 数组展开为多行做关联查询：

```sql
CREATE TABLE events (
  id INTEGER PRIMARY KEY,
  payload TEXT NOT NULL CHECK (json_valid(payload)),
  user_id TEXT GENERATED ALWAYS AS (payload ->> '$.user_id') VIRTUAL
) STRICT;

CREATE INDEX idx_events_user_id ON events(user_id);

INSERT INTO events(payload) VALUES ('{"user_id":"u_42","tags":["pay","vip"],"amount_cents":19900}');
SELECT id, payload ->> '$.amount_cents' AS amount_cents
FROM events
WHERE user_id = 'u_42';

-- 展开 JSON 数组字段统计标签分布
SELECT j.value AS tag, COUNT(*) AS cnt
FROM events e, json_each(e.payload, '$.tags') j
GROUP BY j.value;
```

**最小练习**：用 `EXPLAIN QUERY PLAN` 校验 `WHERE user_id = 'u_42'` 命中了 `idx_events_user_id`。

---

### 第 11 课 `【核心必学】` Python `sqlite3` 安全连接模板

**错误写法 vs 正确写法**：
```python
# ✗ 错误 1：f-string 拼 SQL（SQL 注入）；✗ 错误 2：仅用 with conn 未 close 导致句柄泄漏
conn = sqlite3.connect("app.db")
conn.execute(f"SELECT * FROM notes WHERE title = '{user_input}'")

# ✓ 正确：PRAGMA + closing 自动关连接 + ? 参数化占位符 + with conn 控事务
from contextlib import closing
import sqlite3

def open_db(db_path: str = "app.db") -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, timeout=5.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA busy_timeout = 5000;")
    return conn

with closing(open_db()) as conn:
    with conn:
        conn.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, title TEXT NOT NULL) STRICT;")
        conn.execute("INSERT INTO notes (title) VALUES (?)", ("参数化防注入",))
    rows = conn.execute("SELECT id, title FROM notes WHERE title = ?", ("参数化防注入",)).fetchall()
    print([dict(r) for r in rows])
```

**易错点**：Python 标准库中 `with conn:` **仅自动提交或回滚事务，不会关闭连接文件句柄**；必须外包 `contextlib.closing(conn)` 或在 `finally` 中显式 `conn.close()`。

**最小练习**：向上述模板补充按 ID 删除并校验 `cur.rowcount == 0` 返回未找到状态的逻辑。

---

### 第 12 课 `【核心必学】` `EXPLAIN QUERY PLAN` 诊断索引命中

```sql
CREATE INDEX idx_orders_user_status ON orders(user_id, status);

-- 部分索引：仅索引极少数未完成订单，体积缩小 95%+ 且写入极快
CREATE INDEX idx_orders_pending ON orders(created_at) WHERE status = 'PENDING';

EXPLAIN QUERY PLAN
SELECT id, status FROM orders WHERE user_id = 42 AND status = 'PAID';
-- 理想输出: SEARCH orders USING COVERING INDEX idx_orders_user_status (user_id=? AND status=?)
```

| 输出关键词 | 含义 | 处理建议 |
| :--- | :--- | :--- |
| `SCAN table` | 全表逐行扫描 | 检查是否缺索引、列上套函数或违反最左前缀 |
| `SEARCH ... USING INDEX` | 命中索引定位再回表 | 常见合理状态 |
| `USING COVERING INDEX` | 覆盖索引，免回主表 | 最优查询路径 |
| `USE TEMP B-TREE FOR ORDER BY` | 额外排序开销 | 将排序列按顺序并入联合索引末尾 |

**常见失效写法**：`WHERE lower(email) = 'a@b.com'` 会让普通 `email` 索引退化为 `SCAN`。改为创建表达式索引 `CREATE INDEX idx_users_lower_email ON users(lower(email))` 或在列上指定 `COLLATE NOCASE`。

**最小练习**：对比 `WHERE status = 'PAID'`（缺前导列 `user_id`）与 `WHERE user_id = 42 AND status = 'PAID'` 的查询计划差异。

---

### 第 13 课 `【核心必学】` 批量写入提速：事务批处理

默认自动提交模式下，每条 `INSERT` 均视为独立事务并触发同步确认。将多行写入包裹进**同一事务 + `executemany`**，吞吐通常提升数十至上百倍。

```python
from contextlib import closing
from itertools import islice
import sqlite3, time

def batched(iterable, size: int):
    it = iter(iterable)
    while chunk := list(islice(it, size)):
        yield chunk

def bulk_insert_logs(db_path: str, stream, batch_size: int = 5000) -> None:
    t0 = time.perf_counter()
    total = 0
    with closing(open_db(db_path)) as conn:
        with conn:
            conn.execute("CREATE TABLE IF NOT EXISTS logs (id INTEGER PRIMARY KEY, msg TEXT) STRICT;")
        for chunk in batched(stream, batch_size):
            with conn:  # 每 5,000 行提交一次，避免长事务与 -wal 暴涨，内存恒定 O(batch)
                conn.executemany("INSERT INTO logs (msg) VALUES (?)", chunk)
            total += len(chunk)
    print(f"写入 {total} 行耗时: {(time.perf_counter() - t0) * 1000:.1f} ms")
```

离线一次性导入百万行 CSV 时，还可使用 CLI 原生命令更快：`sqlite3 app.db ".mode csv" ".import data.csv logs"`（注意先建好带 `STRICT` 约束的目标表）。

**最小练习**：实测单条提交 1,000 行与单事务 `executemany` 提交 10,000 行的耗时差距。

---

### 第 14 课 `【核心必学】` 写事务锁短化：`BEGIN IMMEDIATE` 防升级死锁

默认 `BEGIN`（`BEGIN DEFERRED`）在“先读后写”时尝试将读锁升级为写锁；若两个连接同时升级，SQLite 为解死锁会**忽略 `busy_timeout`**，直接向其中一方返回 `SQLITE_BUSY`。只要事务包含写操作，开头显式使用 **`BEGIN IMMEDIATE`** 先排号获取写锁。

| 事务模式 | 启动时拿锁 | 是否防读升级写死锁 | 适用场景 |
| :--- | :---: | :---: | :--- |
| `BEGIN DEFERRED`（默认） | 不拿锁 | **否** | 纯只读事务 |
| **`BEGIN IMMEDIATE`** | 立即拿写锁（不阻塞读者） | **是** | 所有含写操作的事务（推荐默认） |
| `BEGIN EXCLUSIVE` | 独占写+读锁 | 是 | 极少用（维护级独占操作） |

```python
import sqlite3

conn = sqlite3.connect("app.db", timeout=5.0, isolation_level=None)
conn.execute("PRAGMA busy_timeout = 5000;")

try:
    conn.execute("BEGIN IMMEDIATE;")
    row = conn.execute("SELECT balance_cents FROM wallets WHERE id = ?", (1,)).fetchone()
    if row is None or row[0] < 10000:
        raise ValueError("余额不足")
    conn.execute("UPDATE wallets SET balance_cents = balance_cents - 10000 WHERE id = ?", (1,))
    conn.execute("COMMIT;")
except Exception:
    conn.execute("ROLLBACK;")
    raise
```

**持锁纪律**：事务块内禁止发起 HTTP 请求、RPC 调用、大模型推理或 `sleep`，把纯计算与外部 IO 全部放在事务外完成。

**最小练习**：说明使用 `UPDATE wallets SET balance_cents = balance_cents - ? WHERE id = ? AND balance_cents >= ?` 原子条件更新相比先查再改的优势。

---

### 第 15 课 `【核心必学】` `VACUUM` 空间回收与 `PRAGMA optimize`

删除大量行后，SQLite 默认将释放页放入空闲列表（Freelist）等待复用，文件体积不会立即缩小。

```sql
-- 估算可回收空闲空间字节数 = freelist_count * page_size
PRAGMA freelist_count;
PRAGMA page_size;

-- 官方推荐：轻量刷新优化器统计信息（长连接定期或关闭前运行）
PRAGMA optimize;

-- 低峰期重建紧缩数据库文件并回收磁盘空间
VACUUM;
```

**容量警告**：执行 `VACUUM` 期间需要**等同当前库大小的额外可用磁盘空间**，且阻塞写入。磁盘剩余空间不足时切勿执行；新建库可在建表前预设 `PRAGMA auto_vacuum = INCREMENTAL;`，后续在业务低峰按需执行 `PRAGMA incremental_vacuum(500);` 分批回收少量空闲页，避免长时间独占阻塞。

**最小练习**：查询 `PRAGMA freelist_count;` 并理解其与 `VACUUM` 触发时机的关系。

---

## 阶段三：备份、Local-First 与浏览器 Wasm（第 16–22 课）

### 第 16 课 `【核心必学】` 在线一致性热备（`.backup` / `VACUUM INTO`）

**错误写法 vs 正确写法**：
```bash
# ✗ 错误：运行中直接 cp 主文件（遗漏 -wal 最新事务且可能拷出半截损坏页）
cp /var/lib/myapp/app.db /backup/app.db

# ✓ 正确方式一：在线一致性热备
sqlite3 /var/lib/myapp/app.db ".backup '/backup/app-$(date +%F-%H%M).db'"

# ✓ 正确方式二：热备并去碎片生成独立单文件快照（推荐）
sqlite3 /var/lib/myapp/app.db "VACUUM INTO '/backup/app-clean-$(date +%F-%H%M).db';"

# 校验快照完整性，返回 ok 为通过（备份完立即验真，别等故障才发现坏包）
sqlite3 /backup/app-clean-*.db "PRAGMA integrity_check;"

# 轮转清理 14 天前的旧快照
find /backup -name "app-clean-*.db" -mtime +14 -delete
```

**最小练习**：说明 `VACUUM INTO` 目标文件已存在时会发生什么（报错拒绝覆盖）。

---

### 第 17 课 `【核心必学】` `Litestream` 实时流式容灾备份至 S3/OSS/R2

开源工具 **Litestream** 作为轻量旁路守护进程（常以 `systemd` 服务托管），持续监听 WAL 文件变更并秒级异步流式复制至 S3 / Cloudflare R2 / 阿里云 OSS，使单机 SQLite 具备接近秒级 RPO（故障时最多容忍丢多久的数据） 的灾备能力。

```yaml
# /etc/litestream.yml（凭证通过系统环境变量注入，不写入文件）
dbs:
  - path: /var/lib/myapp/app.db
    replicas:
      - type: s3
        bucket: my-prod-sqlite-backups
        path: app.db
        endpoint: https://<account_id>.r2.cloudflarestorage.com
        sync-interval: 1s
```

```bash
# 灾难恢复演练命令（定期在隔离目录跑通 restore + integrity_check）
litestream restore -config /etc/litestream.yml -o /var/lib/myapp/restored.db /var/lib/myapp/app.db
sqlite3 /var/lib/myapp/restored.db "PRAGMA integrity_check;"
```

**协同约束**：使用 Litestream 时勿同时运行其他手工 `TRUNCATE` WAL 的任务；将 `LITESTREAM_ACCESS_KEY_ID` / `LITESTREAM_SECRET_ACCESS_KEY` 放在受控环境文件（权限 `600`）或云厂商 IAM 角色中，切勿提交 Git。

**最小练习**：核对目标对象存储桶是否开启版本控制与最小写入/读取权限分离。

---

### 第 18 课 `【核心必学】` SQLite + WebAssembly（OPFS）浏览器本地库

官方 `@sqlite.org/sqlite-wasm` 配合浏览器 **OPFS（Origin Private File System）** 可在用户端沙箱内运行完整持久化 SQLite。

```text
[ UI 主线程 (React/Vue) ] ──postMessage({id, sql, params})──▶ [ Dedicated Web Worker ]
                                                                     │ (独占 OPFS 同步文件句柄)
                                                                     ▼
                                                             [ @sqlite.org/sqlite-wasm ]
```

```javascript
// 必须在 Web Worker 中运行以使用高性能 OPFS 同步访问句柄
import sqlite3InitModule from '@sqlite.org/sqlite-wasm';

const sqlite3 = await sqlite3InitModule();
const db = new sqlite3.oo1.OpfsDb('/local-notes.sqlite3');
db.exec(`
  CREATE TABLE IF NOT EXISTS memos(id INTEGER PRIMARY KEY, text TEXT) STRICT;
  INSERT INTO memos(text) VALUES ('离线环境本地即时读写');
`);
const rows = db.exec({ sql: 'SELECT * FROM memos', rowMode: 'object', returnValue: 'resultRows' });
console.log(rows);
```

**部署要求**：启用 `SharedArrayBuffer` 需服务端响应头配置 `Cross-Origin-Opener-Policy: same-origin` 与 `Cross-Origin-Embedder-Policy: require-corp`（浏览器支持细节以 MDN/SQLite 官方文档为准）。同时注意同源多个浏览器标签页同时打开同一个 OPFS 文件会抢占同步句柄，应通过 Web Locks API 或共享 Worker 协调单写者。

**最小练习**：说明为何不能在浏览器 UI 主线程同步操作 OPFS 文件句柄。

---

### 第 19 课 `【核心必学】` Local-First 应用同步思想

Local-First 架构让 UI 永远直接读写本地 SQLite，后台异步通过增量游标（Cursor / 版本号 / Lamport 时钟）与云端交换变更记录：

```sql
CREATE TABLE docs (
  id TEXT PRIMARY KEY,              -- 客户端生成 UUIDv7/ULID，避免离线自增 ID 冲突
  title TEXT NOT NULL,
  updated_at INTEGER NOT NULL,      -- 毫秒时间戳或逻辑版本
  deleted_at INTEGER DEFAULT NULL,  -- 非空为墓碑软删（同步时通知其他端删除）
  dirty INTEGER NOT NULL DEFAULT 1  -- 1=待推送云端
) STRICT;
```

```json
// 最小增量 Pull/Push 协议载荷示意
{
  "since_cursor": "2026-12-29T08:00:00Z#42",
  "push_changes": [
    { "id": "01J9XYZ...", "title": "离线备忘", "updated_at": 1735468800000, "deleted_at": null }
  ]
}
```

**冲突策略参考**：简单笔记可采用 LWW（Last-Write-Wins，按服务端单调逻辑版本合并，避免客户端本地系统时间不准导致覆盖）或保留双份冲突副本；多人协同富文本编辑需引入 CRDT（如 Yjs / Automerge）。墓碑记录（`deleted_at IS NOT NULL`）需保留超过最大离线设备容忍期（如 90 天）后再物理清理。

**最小练习**：解释为何离线多端同步不能使用物理 `DELETE`（其他离线端重新上线时无法感知该记录被删）。

---

### 第 20 课 `【核心必学】` 嵌入式敏感数据透明加密（SQLCipher）

默认 SQLite `.db` 为明文文件，可用 `strings app.db` 直接查看文本内容。需要本地隐私保护时采用 **SQLCipher**（按页 AES-256-CBC 加密 + HMAC 校验）。

```sql
-- 密钥须从系统 Keychain / DPAPI / Android Keystore 或口令派生获取，禁止硬编码
PRAGMA key = "x'2DD29CA851E7B56E4697B0E1F08507293D761A05CE4D1B628663F411A8086D99'";
SELECT count(*) FROM sqlite_master;   -- 校验密钥是否正确（错则报 file is not a database）
```

**安全边界提示**：SQLCipher 防护的是“静态文件被拷走/设备丢失”的离线读取风险；若运行终端已被 root 或恶意调试器注入，内存中已解密的明文数据仍可能被截获。加密会带来约 5%–15% 读写开销，且依赖带 SQLCipher 编译的驱动包。

**最小练习**：说明客户端源码硬编码 SQLCipher 密钥为何无法防逆向读取。

---

### 第 21 课 `【核心必学】` 轻量数据库版本迁移（`PRAGMA user_version`）

SQLite 对 `ALTER TABLE` 的支持比 PG/MySQL 更克制（可 `ADD COLUMN` / `RENAME COLUMN`，但不能直接原地修改列类型或追加复杂约束）。文件头内置 32 位整数槽位 `PRAGMA user_version`（默认 `0`），配合事务可零依赖管理升级：

```python
import sqlite3

MIGRATIONS: list[tuple[str, ...]] = [
    ("CREATE TABLE notes (id INTEGER PRIMARY KEY, title TEXT NOT NULL) STRICT;",),
    ("ALTER TABLE notes ADD COLUMN archived INTEGER NOT NULL DEFAULT 0;",),
]

def migrate(conn: sqlite3.Connection) -> None:
    cur_ver = conn.execute("PRAGMA user_version;").fetchone()[0]
    for target_ver, statements in enumerate(MIGRATIONS, start=1):
        if target_ver > cur_ver:
            conn.execute("BEGIN IMMEDIATE;")
            try:
                for sql in statements:
                    conn.execute(sql)
                conn.execute(f"PRAGMA user_version = {target_ver};")
                conn.execute("COMMIT;")
            except Exception:
                conn.execute("ROLLBACK;")
                raise
```


需重建表结构变更列约束时，按官方重建模式执行：`PRAGMA foreign_keys = OFF;` → 事务内建 `notes_new` → `INSERT INTO notes_new SELECT ... FROM notes` → `DROP TABLE notes` → `ALTER TABLE notes_new RENAME TO notes` → 重建索引与触发器 → `PRAGMA foreign_key_check;` → `PRAGMA foreign_keys = ON;`。

注意：Python `sqlite3.executescript()` 会隐式提交挂起事务，因此生产迁移用逐条 `execute()` 包裹在显式 `BEGIN IMMEDIATE ... COMMIT` 中；升级前先 `VACUUM INTO` 备份原库。

**最小练习**：向 `MIGRATIONS` 追加版本 3（新增 `updated_at INTEGER` 列并建索引）。

---

### 第 22 课 `【核心必学】` 毕业实战：SQLite + WAL + FTS5 完整增删改同步检索内核

#### Lv1｜零基础最小版（保留本节原实战）

以下原有代码、命令和验收标准继续作为 Lv1 主证据；保留原文不重复堆一套。

下面代码补齐了完整的 **`AFTER INSERT`、`AFTER UPDATE`、`AFTER DELETE`** 触发器与安全检索函数，避免更新或删除主表后 FTS5 残留“幽灵记录”：

```python
from contextlib import closing
import sqlite3
# 只依赖标准库，确保本地优先应用可离线初始化与复现
def init_note_engine(db_path: str = "notes.db") -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, timeout=5.0)
    conn.row_factory = sqlite3.Row
    # WAL 提升读写并发，busy_timeout 避免短暂锁冲突立即失败
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA busy_timeout = 5000;")
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            created_at INTEGER NOT NULL DEFAULT (unixepoch())
        ) STRICT;

        CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts USING fts5(
            title, body, content='notes', content_rowid='id', tokenize='trigram'
        );

        CREATE TRIGGER IF NOT EXISTS notes_ai AFTER INSERT ON notes BEGIN
            INSERT INTO notes_fts(rowid, title, body) VALUES (new.id, new.title, new.body);
        END;

        CREATE TRIGGER IF NOT EXISTS notes_ad AFTER DELETE ON notes BEGIN
            INSERT INTO notes_fts(notes_fts, rowid, title, body) VALUES ('delete', old.id, old.title, old.body);
        END;

        CREATE TRIGGER IF NOT EXISTS notes_au AFTER UPDATE ON notes BEGIN
            INSERT INTO notes_fts(notes_fts, rowid, title, body) VALUES ('delete', old.id, old.title, old.body);
            INSERT INTO notes_fts(rowid, title, body) VALUES (new.id, new.title, new.body);
        END;
    """)
    return conn
def safe_fts_query(raw: str) -> str:
    cleaned = raw.replace('"', '""').strip()
    return f'"{cleaned}"' if cleaned else ""
def search_notes(conn: sqlite3.Connection, raw: str, limit: int = 20, offset: int = 0) -> list[dict]:
    q = safe_fts_query(raw)
    if not q:
        rows = conn.execute(
            "SELECT id, title, body, '' AS hit FROM notes ORDER BY id DESC LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()
        return [dict(r) for r in rows]
    rows = conn.execute(
        """
        SELECT n.id, n.title, n.body, snippet(notes_fts, 1, '【', '】', '...', 12) AS hit
        FROM notes_fts
        JOIN notes n ON n.id = notes_fts.rowid
        WHERE notes_fts MATCH ?
        ORDER BY bm25(notes_fts)
        LIMIT ? OFFSET ?
        """,
        (q, limit, offset),
    ).fetchall()
    return [dict(r) for r in rows]
with closing(init_note_engine()) as conn:
    with conn:
        conn.execute("INSERT INTO notes(title, body) VALUES (?, ?)", ("WAL 备忘", "热备份使用 VACUUM INTO"))
    print(search_notes(conn, "VACUUM"))
```


**最小练习**：验证 `UPDATE` 和 `DELETE` 主表记录后，旧关键词不再出现在 `notes_fts` 检索结果中。

##### 运行与验收补全

- **目标**：保留上面的 WAL、`AFTER INSERT/UPDATE/DELETE` 触发器与 FTS5 查询实现，将它作为本地笔记索引的 Lv1 内核。
- **最低版本**：Python 3.11+、SQLite 3.43+（使用 `STRICT`、`unixepoch()` 与 FTS5 trigram）。运行 `python your_file.py` 后输入记录可检索，更新旧标题、删除主记录后旧关键词均不再命中。
- **预期输出**：插入记录后返回含 `id/title/body/hit` 的一行字典；执行更新与删除后对应搜索结果数量归零。
- **故意改错看坑**：仅保留 `AFTER INSERT` 而删掉两个同步触发器，更新后仍能搜到旧标题。原因是 FTS5 外部内容表不会自动同步；修法：恢复 `notes_au` 与 `notes_ad`，并用更新、删除两个回归断言验证。

#### Lv2｜进阶升级（正规大厂分层结构）

```text
local-first-app/
├── apps/mobile/             # 离线 UI 与冲突提示
├── apps/desktop/
├── packages/local-db/
│   ├── migrations/          # 单向、可校验的 schema 版本
│   ├── index/               # FTS5 与重建命令
│   └── repository/          # 参数化查询与事务
├── packages/sync-engine/
│   ├── outbox/              # 本地待同步变更
│   └── merge/               # 版本向量与冲突策略
├── scripts/rebuild_fts.py   # 从权威表重建搜索索引
└── configs/                 # 批大小、重试与保留期
```

| 分层 | 职责 | 失败边界 |
| --- | --- | --- |
| `packages/local-db/` | 单向迁移、WAL 事务与参数化仓储 | 迁移不可回退或写入未走事务即阻断 |
| `packages/sync-engine/outbox/` | 本地变更进 outbox，按版本向量合并 | 冲突未记录或未解决不得静默覆盖 |
| `scripts/rebuild_fts.py` | 比较权威表与 FTS 行数并重建索引 | 行数漂移不为 0 不得判定检索完整 |

`scripts/rebuild_fts.py` 增加“权威表与 FTS 行数不一致时重建”的维护门；下面是可独立运行的门禁核心：

```python
import sqlite3

def integrity_gate(connection: sqlite3.Connection) -> tuple[bool, int]:
    # 先让 FTS5 检查倒排索引，再比较权威表与索引行数
    integrity = connection.execute(
        "INSERT INTO notes_fts(notes_fts) VALUES('integrity-check')"
    )
    del integrity
    source_count = connection.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
    indexed_count = connection.execute(
        "SELECT COUNT(*) FROM notes_fts"
    ).fetchone()[0]
    # 两个计数必须同时比较，单看总数可能碰巧相等但内容已漂移
    return source_count == indexed_count, source_count - indexed_count

with sqlite3.connect(":memory:") as db:
    db.executescript("""
      CREATE TABLE notes(id INTEGER PRIMARY KEY, title TEXT, body TEXT);
      CREATE VIRTUAL TABLE notes_fts USING fts5(title, body);
      INSERT INTO notes VALUES (1, '离线优先', 'WAL 日志');
      INSERT INTO notes_fts VALUES ('离线优先', 'WAL 日志');
    """)
    ok, drift = integrity_gate(db)
    print(f"fts_integrity={'PASS' if ok else 'FAIL'} drift={drift}")
    assert ok and drift == 0
```

预期输出：

```text
fts_integrity=PASS drift=0
```

#### Lv3｜准上线加固清单（Production Readiness Gate）

- [ ] **配置隔离**：数据库路径、备份目录、加密密钥与同步令牌从环境变量读取，仓库只保留 `.env.example`。
- [ ] **可观测**：记录 `request_id`、数据库版本、WAL checkpoint、同步游标和失败重试，正文与设备标识落日志前脱敏。
- [ ] **稳定性**：写事务短小且幂等，`busy_timeout` 有限值；升级前自动备份；应用收到 `SIGTERM` 时先停写再 checkpoint。
- [ ] **安全底线**：查询全部参数化，FTS 输入统一转义；数据库文件权限最小化，敏感正文启用系统级静态加密。
- [ ] **迁移与回滚**：schema 版本单调递增，保留向下兼容读取；重建 FTS 失败可回退到旧库副本。
- [ ] **CI 门禁**：自动测试插入/更新/删除/重建四条路径，并断言旧关键词不残留、损坏索引可发现。

**可测验收**：① 对同一记录执行 20 次更新删除后，FTS 行数漂移为 0；② 强制中断写事务再启动，已提交记录完整且未提交记录可安全重放。

简历量化表述：实现 SQLite WAL + FTS5 本地检索内核，原子同步增删改并增加完整性门禁，使 20 轮变更后的索引漂移保持 0。

---

## 附录 A：避坑与常见报错排查表

| 报错 / 症状 | 常见根因 | 排查与修复 |
| :--- | :--- | :--- |
| `database is locked` (`SQLITE_BUSY`) | 未开 WAL、缺少 `busy_timeout` 或发生 `BEGIN DEFERRED` 锁升级 | 初始化开启 WAL + `busy_timeout=5000`，写事务改 `BEGIN IMMEDIATE`，缩短持锁时间 |
| `database disk image is malformed` | 放在 NFS/SMB 共享盘、直接 `cp` 热库或手动删了 `-wal` | 迁移至本地 SSD 盘，热备改用 `VACUUM INTO`/`.backup`，尝试 `.recover` 抢救 |
| `FOREIGN KEY constraint failed` | 启用了外键校验但插入了不存在的父 ID 或删父未处理子行 | 检查业务写入顺序与 `ON DELETE` 策略 |
| `cannot store TEXT value in ...` | `STRICT` 表成功拦截错误类型入库 | 修正应用层数据类型映射 |
| `fts5: syntax error` | 未对用户输入中的 `-`/`*`/`"`/`：` 做转义 | 使用 `safe_fts_query()` 转义并包双引号 |
| `file is not a database` | 文件损坏或 SQLCipher 密钥错误 | 确认密钥派生逻辑与文件头 |
| `SQLITE_READONLY` | 目录或 `-wal`/`-shm` 文件权限属主错误 | 检查运行进程用户对**目录与全部伴生文件**均有读写权 |
| `SQLITE_FULL` | 磁盘或 `/tmp`（临时排序）空间耗尽 | 清理日志/旧快照，或确认 `temp_store = MEMORY` |
| `-wal` 文件暴涨至数 GB | 有读事务/游标长期未关闭阻塞 Checkpoint | 修复连接泄漏，按需执行 `wal_checkpoint(PASSIVE)` |

### 附录：速查表与自查清单（合并）

#### 附录 B：配套衔接
- 多机并发、行锁事务与分布式副本 → [《PostgreSQL》](../postgresql-course/postgresql_complete_course.html) · [《MySQL》](../mysql-zero-to-job/MySQL零基础到精通完整教程.html)

#### R3 定向补强 · sqlite-local-first-course

##### 反适用边界：什么时候不要用
SQLite 是一个主机上的嵌入式数据库，不应让多台 Web 服务器把它当共享主库挂在网络文件系统上；多人持续写入的在线服务改用客户端/服务器数据库。高并发单写和长事务会阻塞整理与其他写者，长计算、网络请求不得留在事务里。WAL 适合读写并发但会留下伴随文件，备份不能用普通复制单文件代替在线一致备份；浏览器 OPFS、移动端与服务器文件锁语义也不同，必须核对平台支持。

##### 官方工具清单
- **SQLite 官方 `sqlite3` CLI**：运行 `.schema`、参数绑定、完整性与备份命令；官方页面标注当前稳定版与支持周期。
- **SQLite 官方 `EXPLAIN QUERY PLAN`**：确认索引是否用于排序与查找，别仅凭“有索引”猜。
- **DB Browser for SQLite**：只读查看自有测试库、比较 schema；不把包含个人信息的生产库发给他人。
- **框架官方迁移与测试工具**：每次升级都用旧版文件升级，核对页、日志和临时文件。

##### 学习方法：把本地状态当真实数据库
先设计一张离线笔记表和唯一键，再按“首次启动、进程被杀、磁盘满、升级失败、两个界面并发写”演练。假学习是只在内存库跑成功；应复制旧版数据库文件到新目录，从零用迁移命令升级，再查询用户数据与约束。每次写操作都声明事务边界和返回冲突，关闭连接后再重开验证。

##### 闭卷自测
<details class="qa-box">
<summary>1. WAL 模式下能直接把三个文件逐个复制成备份吗？</summary>
<p>不一致。使用官方在线备份函数或受控检查点流程，保证得到单一时点；恢复后执行完整性检查。</p>
</details>
<details class="qa-box">
<summary>2. 为什么要启用外键并验证？</summary>
<p>连接级开关可能默认关闭，声明本身不够。显式启用，插入孤儿行应失败；迁移时先清理。</p>
</details>
<details class="qa-box">
<summary>3. 查询慢时应不应该立刻加索引？</summary>
<p>先看计划、选择性和写放大的代价；小表顺序扫描可能更快。针对真实过滤与排序列建立最小索引并复测。</p>
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条要点
1. 每次建立生产连接均执行连接级 `PRAGMA`（`synchronous=NORMAL`、`foreign_keys=ON`、`busy_timeout=5000`），库文件持久化开启 `journal_mode=WAL`，新表一律加 `STRICT`，金额使用 `INTEGER` 分值。
2. 在线备份只用 `.backup` 或 `VACUUM INTO`（配合 `Litestream` 流式备份至 S3/OSS/R2），禁止直接 `cp` 运行中的主库文件。
3. 批量写入包入同一事务（每 5k–10k 行提交）；数据库置于本地盘（禁放 NFS/SMB），写事务使用 `BEGIN IMMEDIATE`。

### 二、常见问题排查顺序
1. 并发锁报错 → 核查 `PRAGMA journal_mode;`（须为 `wal`）、`busy_timeout` 及是否存在长事务/锁升级。
2. 外键脏数据 → 核查是否在事务外执行 `PRAGMA foreign_keys = ON;`。
3. 查询慢或文件膨胀 → 跑 `EXPLAIN QUERY PLAN` 查 `SCAN` 全表扫描，按需建索引与执行 `PRAGMA optimize;`。

### 三、随身工具箱与组合用法
- `Litestream`：WAL 秒级异步容灾备份至对象存储。
- `DB Browser for SQLite` / `Datasette`：可视化浏览与数据看板发布。
- `sqlite3` CLI：`.schema` / `.backup` / `EXPLAIN QUERY PLAN` / `PRAGMA integrity_check`。

> **组合流程**：本地/单机 SaaS 用 SQLite WAL + `STRICT` → 关键词搜索优先内置 FTS5 → 定期 `VACUUM INTO` 快照并跑 `integrity_check` 验真。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`WAL`** | Write-Ahead Logging | 预写日志：改数据前先写顺序日志，防断电丢数据 |
| **`S3`** | Simple Storage Service | 对象存储协议标准，用来存图片、视频和备份 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`CLI`** | Command Line Interface | 命令行界面：在黑框/终端里敲指令操作电脑或工具 |
| **`Wasm`** | WebAssembly | 浏览器里接近原生速度运行的二进制代码格式 |
| **`SaaS`** | Software as a Service | 软件即服务：按月/年订阅的云端软件 |
| **`SSD`** | Solid State Drive | 固态硬盘：无机械转动部件，读写快静音，系统和软件首选装它上面 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`BM25`** | Best Matching 25 | 经典关键词相关性打分算法 |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`TCP`** | Transmission Control Protocol | 可靠传输协议：先握手、丢包重传，适合网页和文件 |
| **`RTT`** | Round-Trip Time | 往返耗时：请求从发出到收到回复的毫秒数 |
| **`RPO`** | Recovery Point Objective | 灾备时最多允许丢多久的数据 |
| **`P99`** | 99th Percentile Latency | 99% 的请求都比它快，专门抓最慢 1% 长尾延迟 |


### 精通级毕业验收项目与交付标准（SQLite 嵌入式数据库与 Local-First 应用实战：WAL / FTS5 / 备份与 Web Wasm）

- **综合实战任务**：针对一张典型业务表完成建模、索引设计、执行计划解读与备份恢复演练。核心检验术语：`WAL`、`S3`、`JSON`、`CLI`。
- **安全与边界红线**：线上改表与删改前先核对 WHERE 条件并在低峰期留回滚方案。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | `EXPLAIN` 无意外全表扫描，真实在临时库完成一次备份→恢复核对 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 盲目加冗余索引拖慢写入，或从没实际测过备份文件能不能恢复 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |

## 专题精修：SQLite 本地优先的关键判据与可复现验收

### 现行基线

- 使用当前受支持 SQLite 3；STRICT 表与 PRAGMA 能力以实际 sqlite_version() 为准。

### 版本与高风险纠偏

- PRAGMA foreign_keys=ON 必须在每个连接设置，不是数据库文件的一次性全局开关。
- STRICT 不是把 SQLite 变成服务端数据库；真实类型约束要逐列声明，并在旧库迁移前备份。
- WAL 允许读写并发但只有一个写者；不要把它误解为多进程任意并发写，checkpoint 与 busy_timeout 要纳入验收。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| rollback journal | WAL | 回滚日志写时让读者等待，WAL 让读写可并发但同库仍单写者 | 本地并发先设计单写队列 |
| 类型亲和 | STRICT | 普通表可做亲和转换，STRICT 表严格拒绝不匹配类型 | 新表能否迁移需用实际版本试验 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| STRICT | SQLite strict typing mode | 限制列只能存声明的数据类型 |
| WAL | Write-Ahead Logging | 写前日志提高并发读写能力 |
| PRAGMA | SQLite engine setting | 查询或设置连接级引擎行为 |
| foreign_keys | PRAGMA foreign key switch | 每连接开启后外键才执行 |
| EXPLAIN QUERY PLAN | SQLite query planner output | 显示索引选择的查询计划 |

### 结构、内存与执行链图解

#### 连接初始化

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 连接初始化                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 打开本地数据库文件                                                      │
│                                       ▼                                        │
│ [处理] 执行 PRAGMA foreign_keys=ON                                             │
│                                       ▼                                        │
│ [处理] 设置 busy_timeout                                                       │
│                                       ▼                                        │
│ [输出] 确认 journal_mode=WAL                                                   │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### STRICT 表

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ STRICT 表                                                                      │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 声明列类型为 INT/INTEGER/REAL/TEXT/BLOB/ANY                             │
│                                       ▼                                        │
│ [处理] 插入值按声明类型严格检查                                                │
│                                       ▼                                        │
│ [处理] 不匹配则报错而非静默亲和转换                                            │
│                                       ▼                                        │
│ [输出] 迁移前验证旧表兼容性                                                    │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### WAL 写入

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ WAL 写入                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 写事务追加到 -wal                                                       │
│                                       ▼                                        │
│ [处理] 读者读取已提交快照                                                      │
│                                       ▼                                        │
│ [处理] checkpoint 把页写回主库                                                 │
│                                       ▼                                        │
│ [输出] 繁忙时设置超时与重试                                                    │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 索引计划

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 索引计划                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] WHERE 条件匹配索引前导列                                                │
│                                       ▼                                        │
│ [处理] EXPLAIN QUERY PLAN 看 SEARCH                                            │
│                                       ▼                                        │
│ [处理] 避免 SCAN 全表与表达式失配                                              │
│                                       ▼                                        │
│ [输出] 覆盖索引减少回表                                                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 真实报错与修复

- **datatype mismatch**：核对 STRICT 表声明与实际绑定类型；不要静默关闭严格模式。
- **database is locked**：缩短事务、开启 WAL、设置 busy_timeout，并让写入串行化。

> [!WARNING]
> **安全与合规边界**：本地数据也要备份、加密或最小收集；跨设备同步涉及个人信息时遵守授权、删除和隐私要求。
