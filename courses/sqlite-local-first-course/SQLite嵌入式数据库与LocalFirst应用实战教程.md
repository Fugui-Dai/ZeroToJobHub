# SQLite 嵌入式数据库与 Local-First 应用实战：WAL / FTS5 / 备份与 Web Wasm

> **官方直链**（适配基线：`SQLite 3.45+ · WAL · FTS5 · Strict Tables` · 核验 `2026-12`）：[SQLite 官网](https://www.sqlite.org/) · [WAL 模式详解](https://www.sqlite.org/wal.html) · [Litestream 实时 S3 备份](https://litestream.io/)
> *定位：独立开发者、桌面/App 嵌入式客户端、中小单机 SaaS 的**零运维神器**——零独立进程、一个文件搞定全部！*

## 阶段一：破除偏见与起手必开 PRAGMA（第 1–8 课）

### 第 1 课 `【核心必学】` 破除迷信：SQLite 不只是玩具！读 QPS 上万的单机神器

很多人把 SQLite 当成“课设小玩具”，一听上线就非要装 MySQL。其实把 MySQL 比作**需要专门雇厨师和传菜员的大酒店厨房**（要走 TCP 网络、建连接池、做序列化），SQLite 则是**就在你手边的便携电磁炉**——它以动态库形式直接嵌在你的进程内存里，查数据就是一次本地函数调用加磁盘页缓存读取，**零网络往返延迟（RTT）**。在普通 NVMe SSD 上，开启 WAL 后单机每秒轻松扛住数万次点查、数千次写入。你的手机微信聊天记录、Chrome 浏览器历史、macOS 相册索引，底层全是 SQLite。

```bash
# 查看本机 SQLite 版本与编译期自带的特性（如 FTS5、JSON1）
sqlite3 --version
sqlite3 :memory: "PRAGMA compile_options;" | grep -E "FTS5|JSON|WAL"
```

> **生产避坑**：别用默认零配置压测 SQLite 后就下结论“性能差”。默认关闭 WAL、每条 INSERT 单独刷盘（fsync）会让吞吐暴跌几十倍；调好 PRAGMA 后再谈基准测试。

### 第 2 课 `【核心必学】` 什么时候选 SQLite vs 什么时候切 PostgreSQL / MySQL？

选数据库就像选交通工具：去楼下菜市场骑电瓶车（SQLite）最爽，拉 30 吨钢材跨省必须上重卡（PostgreSQL/MySQL）。SQLite 同一时刻只允许**一个写者（Single Writer）**，但允许极多读者并发读。因此，桌面软件、移动端 App、边缘 IoT 设备、读多写少且日活数万以内的单机 SaaS，用 SQLite 省去独立数据库运维成本，备份就是拷贝一份一致性快照，香到离谱。一旦业务需要**多台应用服务器同时高频写入同一个库**、需要复杂的行级锁并发事务或异地多活副本，请果断切 PostgreSQL 或 MySQL。

```sql
-- 快速评估你的单机写入瓶颈：开启 WAL 后测单事务写入耗时
PRAGMA journal_mode = WAL;
.timer on
BEGIN IMMEDIATE;
-- 模拟批量写入业务表
INSERT INTO audit_logs(action, created_at) VALUES ('login', unixepoch());
COMMIT;
```

> **生产避坑**：切忌因为“以后可能会有千万用户”就在 MVP 阶段把架构搞重。用标准 SQL + 参数化查询编写数据层，未来真遇到写瓶颈再迁移到 PostgreSQL，成本远低于早期过度运维。

### 第 3 课 `【核心必学】` 交互生成器：一键抄走 SQLite 生产必备 `PRAGMA`

SQLite 就像一台出厂为了兼容 20 年前老硬件而默认“限速”的跑车，上线前必须通过 `PRAGMA` 指令解锁性能与安全护栏。特别要分清两类参数：**持久化级**（如 `journal_mode=WAL`，执行一次写入数据库文件头永久生效）与**连接级**（如 `foreign_keys=ON`、`busy_timeout=5000`、`synchronous=NORMAL`，每个新打开的数据库连接都必须重新执行一遍）。用下面交互工具按你的部署场景（高并发 Web / 桌面客户端 / 内存缓存）直接生成开箱即用的初始化片段：

> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `sqlite_pragma_lab`。

```sql
-- 生产单机 Web 服务最稳健的起手式 PRAGMA 组合
PRAGMA journal_mode = WAL;          -- 开启预写日志，读写并发不阻塞
PRAGMA synchronous = NORMAL;        -- WAL 下安全且兼顾极高写性能
PRAGMA foreign_keys = ON;           -- 强制开启外键完整性校验
PRAGMA busy_timeout = 5000;         -- 遇锁等待 5 秒再报错
PRAGMA temp_store = MEMORY;         -- 临时表/排序放内存提速
PRAGMA cache_size = -64000;         -- 负值表示 KB，分配 64MB 页缓存
```

> **生产避坑**：如果你用了连接池（如 SQLAlchemy / Go `database/sql`），务必把连接级 PRAGMA 写进连接池的 `on_connect` 钩子或 DSN 参数里，千万别只在程序启动时跑一次。

### 第 4 课 `【核心必学】` 默认巨坑 #1：外键默认居然是关闭的！（每次连接必执行 `PRAGMA foreign_keys = ON;`）

老手带新人最常惊呼的 SQLite 奇葩设定：**哪怕你在建表 SQL 里工工整整写了 `REFERENCES users(id)`，SQLite 默认压根不会检查它！** 就像小区大门口立了块“外来车辆禁入”的牌子，但保安默认在睡觉。这是因为 SQLite 为了向后兼容 2009 年之前的老程序，把外键强制检查设为默认关闭。结果删了用户表记录，订单表里留下一堆查无此人的“孤儿数据”，上线半年才发现账对不上。

```sql
PRAGMA foreign_keys = ON;
-- 验证是否真的生效（返回 1 才算开成功）
PRAGMA foreign_keys;

CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL) STRICT;
CREATE TABLE orders (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT
) STRICT;
-- 下面这句将立刻报错：FOREIGN KEY constraint failed
INSERT INTO orders(user_id) VALUES (999);
```

> **生产避坑**：`PRAGMA foreign_keys = ON;` **不能在活跃事务内部修改**（事务内执行会被静默忽略！），必须在连接建立后、开启任何 `BEGIN` 之前执行。

### 第 5 课 `【核心必学】` 默认巨坑 #2：不开启 `WAL` 模式会导致读写互相死锁报 `database is locked`！

SQLite 默认的回滚日志（Rollback Journal）模式好比**借阅室只有一本纸质账本**：只要有人动笔修改，管理员就把全馆清场，所有人连看都不让看；只要有人在看，写的人就只能干等，稍有并发就满屏 `database is locked`。开启 **WAL（Write-Ahead Logging，预写日志）** 后，相当于把新改动先记在旁边的**草稿便签（`app.db-wal`）**上，读者继续安心翻主账本加已完成便签的快照，写者安心往便签末尾追加，**读写彻底并发互不阻塞**，后台定期把便签合并（Checkpoint）回主文件。

```sql
-- 开启 WAL 模式（只需成功执行一次即持久化写入文件头）
PRAGMA journal_mode = WAL;
-- 配合 WAL 推荐把同步级别设为 NORMAL，断电不坏库且写入快数倍
PRAGMA synchronous = NORMAL;
-- 查看当前日志模式与 WAL 自动检查点页数阈值（默认 1000 页 ≈ 4MB）
PRAGMA wal_autocheckpoint;
```

> **生产避坑**：开启 WAL 后，目录里会出现 `app.db-wal` 和 `app.db-shm` 两个伴生文件，**千万别手痒删除它们**！它们保存着尚未合并进主库的最新提交数据，删掉等于直接删库。

### 第 6 课 `【核心必学】` 默认巨坑 #3：动态类型太宽松（数字列能塞字符串！）——新表一律加 `STRICT`！

普通关系数据库像严格分拣的快递柜，写明放整数就绝不让塞字符串。而传统 SQLite 默认采用**动态类型（Dynamic Typing / Type Affinity）**：你在建表时写 `age INTEGER`，业务代码手滑塞了个 `"二十八"` 进去，SQLite 居然笑呵呵地收下了！等哪天执行 `SUM(age)` 或做大于比较时，悄悄算出一堆诡异结果。从 SQLite 3.37 开始，官方终于提供了救星——在建表语句末尾加上 **`STRICT`** 关键字，强行校验每一列的数据类型，塞错直接报错拦截。

```sql
CREATE TABLE products (
  id INTEGER PRIMARY KEY,
  sku TEXT NOT NULL UNIQUE,
  price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
  weight REAL DEFAULT 0.0,
  meta BLOB
) STRICT;

-- 严格拦截：cannot store TEXT value in INTEGER column products.price_cents
INSERT INTO products(sku, price_cents) VALUES ('SKU-001', '99元');
```

> **生产避坑**：`STRICT` 表只允许 6 种明确类型：`INT`、`INTEGER`、`REAL`、`TEXT`、`BLOB`、`ANY`。别再写 `VARCHAR(64)` 或 `DATETIME`，在 STRICT 表里会直接语法报错，时间统一用 `INTEGER` 存 Unix 时间戳或 `TEXT` 存 ISO-8601 字符串。

### 第 7 课 `【核心必学】` `busy_timeout = 5000` 让短暂并发写自动优雅排队不报错

即使开了 WAL，SQLite 同一瞬间依然只允许一个写事务落盘。假设请求 A 正在写一条 3 毫秒的订单，请求 B 恰好在同一毫秒也来写，在默认 `busy_timeout = 0` 的情况下，SQLite 会像急性子柜员一样**立刻摔脸抛 `SQLITE_BUSY (database is locked)`**，一毫秒都不肯等。把 `busy_timeout` 设为 `5000`（单位毫秒），相当于在柜台前画了一条排队线：请求 B 遇锁会自动短暂休眠重试，3 毫秒后轮到自己顺滑写入成功，应用层完全无感。

```python
import sqlite3

# 方式一：connect 的 timeout 参数（秒）会自动映射底层 busy_timeout
conn = sqlite3.connect("app.db", timeout=5.0)
# 方式二：显式执行 PRAGMA（毫秒），双保险更清晰
conn.execute("PRAGMA busy_timeout = 5000;")
```

> **生产避坑**：`busy_timeout` 不是越大越好！设成 60000（60 秒）会让上游 HTTP 请求集体夯死拖垮线程池。Web 后端一般设 **3000–5000ms** 即可，同时配合第 14 课的 `BEGIN IMMEDIATE` 避免锁升级绕过等待机制。

### 第 8 课 `【核心必学】` 绝对禁止把 SQLite 文件放进 NFS/SMB 网络共享盘（极易文件锁损坏！）

新手做容器化部署（Docker/K8s）时常犯的致命错误：为了两台 Pod 共享数据，把 `app.db` 挂在 NFS、SMB、EFS 或云同步盘（如 Dropbox/OneDrive）里。SQLite 的并发安全与 WAL 机制高度依赖操作系统内核提供的 **POSIX 文件锁与本地共享内存（`-shm` mmap）**。网络文件系统对文件锁的实现经常丢锁、缓存延迟或干脆不支持跨机共享内存，就像两台机器同时拿着过期缓存往同一个文件偏移量覆写字节，轻则报 `database disk image is malformed`，重则整个数据库文件彻底写花报废。

```bash
# 排查挂载点是否为本地块存储（ext4/xfs/apfs），绝不能是 nfs/cifs/fuse.sshfs
df -T /var/lib/myapp/app.db
# 定期对本地库做完整性体检，返回 ok 才安心
sqlite3 /var/lib/myapp/app.db "PRAGMA quick_check;"
```

> **生产避坑**：在 Docker/K8s 中，SQLite 必须挂载**本地 SSD 卷或单节点独占云盘（EBS/云硬盘 + ReadWriteOnce）**，且副本数严格锁定 `replicas: 1`。需要多副本共享读写请老老实实换 PostgreSQL。

<details>
<summary>自测：为什么建表时明明写了 FOREIGN KEY，插入不存在的外键 ID 却依然成功了？如何根治？</summary>
因为 SQLite 出于历史兼容性考量，每个数据库连接默认关闭外键约束检查；必须在每次建立连接后、开启事务前执行 PRAGMA foreign_keys = ON;（在事务内部设置无效）。
</details>

## 阶段二：进阶功能与 Python 实操（第 9–15 课）

### 第 9 课 `【核心必学】` `FTS5` 内置极速全文检索（告别 `LIKE '%kw%'`！）

你在 SQL 里写 `WHERE content LIKE '%架构%'`，数据库只能把整张表几万篇文章从头到尾逐字扫描，慢到怀疑人生。而 SQLite 居然原生内置了一个迷你版“搜索引擎”——**`FTS5`（Full-Text Search 5）**！它的原理就像教科书末尾的**关键词索引页**：提前把文章切词建好倒排表，查关键词直接翻索引定位行号，还自带 **BM25 相关性打分**与高亮片段提取，10 万条笔记毫秒级出结果，根本不用为了小规模搜索去重装 Elasticsearch。

```sql
-- 创建 FTS5 虚表，trigram 分词器对中英文子串搜索非常友好
CREATE VIRTUAL TABLE notes_fts USING fts5(
  title, body,
  tokenize = 'trigram'
);

INSERT INTO notes_fts(title, body) VALUES
  ('SQLite 实战', '开启 WAL 模式解决并发锁问题'),
  ('索引优化', '用 FTS5 替代模糊 LIKE 查询');

-- 按 BM25 相关性排序并高亮命中片段
SELECT title, snippet(notes_fts, 1, '【', '】', '...', 12) AS hit
FROM notes_fts
WHERE notes_fts MATCH 'WAL'
ORDER BY bm25(notes_fts);
```

> **生产避坑**：默认 `unicode61` 分词器按空格切词，**搜中文会切不开**！中文场景首选 SQLite 内置的 `trigram` 分词器（要求搜索词至少 3 个字符），或外部内容表配合 Python `jieba` 预分词后用空格拼接写入 FTS5。

### 第 10 课 `【核心必学】` 原生 `JSON1`、生成列与表达式索引

业务字段天天变，不想动不动改表结构，可以把扩展属性存进 `TEXT` 列的 JSON 字符串里。SQLite 3.38+ 已默认集成 **JSON 函数**（支持 `->` 与 `->>` 箭头语法，跟 PostgreSQL 几乎一模一样）。但如果直接用 `json_extract` 做 `WHERE` 过滤还是全表扫描——此时祭出**虚拟生成列（Generated Column）+ 普通索引**或**表达式索引**，就相当于在乱糟糟的杂物箱外面贴了一张条形码标签，查询瞬间走 B-Tree 索引飞起来。

```sql
CREATE TABLE events (
  id INTEGER PRIMARY KEY,
  payload TEXT NOT NULL CHECK (json_valid(payload)),
  -- 虚拟生成列不额外占存储，自动解析 JSON 中的 user_id
  user_id TEXT GENERATED ALWAYS AS (payload ->> '$.user_id') VIRTUAL
) STRICT;

CREATE INDEX idx_events_user_id ON events(user_id);

INSERT INTO events(payload) VALUES ('{"user_id":"u_42","action":"buy","amount":199}');
-- 命中索引 idx_events_user_id
SELECT id, payload ->> '$.amount' AS amount FROM events WHERE user_id = 'u_42';
```

> **生产避坑**：注意 `->` 返回带引号的 JSON 片段（如 `"u_42"`），而 **`->>` 才返回拆箱后的纯 SQL 文本/数字**（如 `u_42`）；写过滤条件几乎总是要用 `->>`！

### 第 11 课 `【核心必学】` Python `sqlite3` 安全模板（WAL + 参数化 + 事务）

写 Python 操作 SQLite 最怕两件事：一是用 f-string 拼 SQL 引来 **SQL 注入**；二是忘了提交事务或异常没回滚把锁一直攥在手里。记住老师傅的“三板斧”封装模板：打开连接立刻刷齐 PRAGMA，开启 `row_factory = sqlite3.Row` 让查出的行支持按列名取值，所有 SQL 参数一律用 `?` 占位符传元组，写入统一放进 `with conn:` 上下文管理器（正常退出自动 `COMMIT`，抛异常自动 `ROLLBACK`）。

```python
import sqlite3

def get_conn(db_path: str = "app.db") -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, timeout=5.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA busy_timeout = 5000;")
    return conn

conn = get_conn()
conn.execute("""
    CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL
    ) STRICT;
""")
with conn:  # 自动提交 / 异常回滚
    conn.execute("INSERT INTO notes (title) VALUES (?)", ("学会开启 WAL 模式",))

row = conn.execute("SELECT id, title FROM notes WHERE id = ?", (1,)).fetchone()
print(dict(row))
conn.close()
```

> **生产避坑**：`with conn:` 在 Python `sqlite3` 里只管**事务提交/回滚，不会关闭连接**！记得最后显式 `conn.close()` 或用 `contextlib.closing(conn)`，否则长期运行会导致文件句柄泄漏。

### 第 12 课 `【核心必学】` `EXPLAIN QUERY PLAN` 检查走没走索引

查询变慢别靠猜，直接请出 SQLite 的 X 光机——**`EXPLAIN QUERY PLAN`**。它就像出发前看导航路线：看到输出里写着 **`SCAN table`**（全表扫描），说明数据库正像无头苍蝇一样把整张表逐行翻完；看到 **`SEARCH table USING INDEX ...`** 甚至 **`USING COVERING INDEX`**（覆盖索引，连主表都不用回查），才证明你的索引真正发挥了威力。联合索引遵循最左前缀原则，建完索引务必拿真实 SQL 照一遍 X 光。

```sql
CREATE INDEX idx_orders_user_status ON orders(user_id, status);

-- 照 X 光查看执行计划
EXPLAIN QUERY PLAN
SELECT id, status FROM orders WHERE user_id = 42 AND status = 'PAID';
-- 期望输出：SEARCH orders USING COVERING INDEX idx_orders_user_status (user_id=? AND status=?)
```

> **生产避坑**：在索引列上套函数（如 `WHERE lower(email) = 'a@b.com'`）会让普通索引瞬间失效退化为 `SCAN`！要么建对应的表达式索引 `CREATE INDEX idx_lower_email ON users(lower(email))`，要么建列时指定 `COLLATE NOCASE`。

### 第 13 课 `【核心必学】` 批量写提速 100 倍：包进同一个事务！

很多新人跑 Python 循环插入 1 万条记录，发现足足跑了 2 分钟，骂 SQLite 太慢。其实错不在 SQLite：在默认自动提交模式下，**每一条 `INSERT` 都是一个独立事务**，都要触发一次磁盘同步确认。这就好比你网购 1 万颗螺丝，每颗螺丝单下 1 个订单让快递员跑 1 万趟！只要把这 1 万条塞进**同一个 `BEGIN ... COMMIT` 事务**里（打包成一个大箱子一次发货），耗时直接从 120 秒骤降到 **0.05 秒**，轻松暴涨上百倍。

```python
import sqlite3, time

conn = get_conn("bench.db")
conn.execute("CREATE TABLE IF NOT EXISTS logs (id INTEGER PRIMARY KEY, msg TEXT) STRICT;")

rows = [(f"event-{i}",) for i in range(10000)]
t0 = time.perf_counter()
with conn:  # 1 万行放进同一个事务 + executemany
    conn.executemany("INSERT INTO logs (msg) VALUES (?)", rows)
print(f"写入 10,000 行耗时: {(time.perf_counter() - t0)*1000:.1f} ms")
```

> **生产避坑**：如果是导入百万级数据，别把 100 万行塞进一个巨型事务（会把 `-wal` 文件撑爆且长时间霸占写锁）。最佳实践是**分批提交，每 5,000–10,000 行提交一次事务**，既快又不卡别人。

### 第 14 课 `【核心必学】` 写事务锁短化：`BEGIN IMMEDIATE` 防读写升级死锁！

SQLite 有个隐蔽到连老手都容易中招的坑：**默认的 `BEGIN`（即 `BEGIN DEFERRED`）在读到一半突然要写时，会尝试把读锁升级为写锁。** 想象两个顾客同时拿着菜单看（读锁），然后两人同时举手要改同一道菜（都想升写锁）：因为谁也不肯先放下菜单，SQLite 发现死锁后会**无视 `busy_timeout`，瞬间把其中一人直接报错踢掉（`SQLITE_BUSY`）**！解决办法极其简单：只要一个事务里确定会执行写操作，开头就用 **`BEGIN IMMEDIATE`**，一进门先排号拿到写锁，彻底杜绝半路锁升级死锁。

```python
# 关闭 Python sqlite3 自动隐式开事务（isolation_level=None），手工精确控锁
conn = sqlite3.connect("app.db", timeout=5.0, isolation_level=None)
conn.execute("PRAGMA busy_timeout = 5000;")

try:
    conn.execute("BEGIN IMMEDIATE;")  # 立刻排号拿写锁，乖乖遵守 busy_timeout
    bal = conn.execute("SELECT balance FROM wallets WHERE id = ?", (1,)).fetchone()[0]
    conn.execute("UPDATE wallets SET balance = ? WHERE id = ?", (bal - 100, 1))
    conn.execute("COMMIT;")
except Exception:
    conn.execute("ROLLBACK;")
    raise
```

> **生产避坑**：持有写事务期间**绝对不要发 HTTP 请求、调第三方 API 或 `sleep`**！把耗时的网络逻辑挪到事务外面算好，事务里只做纯粹的本地读写，把持锁时间压缩在几毫秒内。

### 第 15 课 `【核心必学】` `VACUUM` 回收空间与定期 `PRAGMA optimize`

你在 SQLite 里删掉了 80% 的历史数据，回头一看 `app.db` 文件大小居然**一字节都没变小**！这是因为 SQLite 像书架抽走旧书后只把空位记进“空闲页列表（Freelist）”留给以后复用，不会每次删数据都费劲重排整个文件。想真正把文件瘦身、消除磁盘碎片，可以低峰期跑一次 `VACUUM`（重建紧凑文件）；日常维护则更推荐开启自动增量回收，并在长连接关闭前执行 **`PRAGMA optimize`**，让查询优化器刷新索引统计信息，越跑越聪明。

```sql
-- 查看当前空闲页数量与页大小（估算可回收空间）
PRAGMA freelist_count;
PRAGMA page_size;

-- 让查询优化器按需自动更新统计信息（极轻量，官方推荐定期执行）
PRAGMA optimize;

-- 低峰期紧缩整个数据库文件并回收磁盘空间
VACUUM;
```

> **生产避坑**：执行 `VACUUM` 时需要**原库同等大小的额外剩余磁盘空间**且会锁库阻塞写入！生产环境磁盘快满时贸然跑 `VACUUM` 会直接写爆盘；大库优先在初始化建表前就设好 `PRAGMA auto_vacuum = INCREMENTAL;`。

<details>
<summary>自测：为什么在并发环境下，明明设置了 busy_timeout=5000，使用默认 BEGIN DEFERRED 的“先查后改”事务还是可能立刻抛出 database is locked？</summary>
当两个事务都以 DEFERRED 模式先读后写时，两者同时尝试将读锁升级为写锁会形成死锁；此时等待毫无意义，SQLite 会直接忽略 busy_timeout 立即向其中一个事务返回 SQLITE_BUSY。改用 BEGIN IMMEDIATE 在事务伊始就排号获取写锁即可根治。
</details>

## 阶段三：备份、Local-First 与浏览器 Wasm（第 16–22 课）

### 第 16 课 `【核心必学】` 危险操作：运行中直接 `cp app.db` 可能损坏！（须用 `.backup` 或 `VACUUM INTO`！）

线上跑着服务，直接执行 `cp app.db /backup/app.db` 是最经典的毁库动作。想象会计正在狂写账本，你一边不让他停笔一边直接拍照：前半页是旧余额、后半页是新余额，更糟的是开启 WAL 后，最新提交全在 `app.db-wal` 里，单拷主文件等于拷走了一份残缺过期的“半截尸体”。正确的热备份姿势只有两种：使用 SQLite 自带的在线备份命令 **`.backup`**（逐页一致性拷贝），或者用 **`VACUUM INTO`** 一条 SQL 生成紧凑、独立且绝对一致的单文件快照。

```bash
# 方式一：SQLite CLI 在线一致性热备（安全不丢 WAL 数据）
sqlite3 /var/lib/myapp/app.db ".backup '/backup/app-20261226.db'"

# 方式二：SQL 语句热备并顺带去碎片瘦身（最推荐！）
sqlite3 /var/lib/myapp/app.db "VACUUM INTO '/backup/app-clean.db';"

# 备份后顺手验真：确认快照文件健康无损
sqlite3 /backup/app-clean.db "PRAGMA integrity_check;"
```

> **生产避坑**：`VACUUM INTO` 的目标文件路径**必须尚不存在**，否则报错；写定时备份脚本时记得给文件名拼上时间戳（如 `$(date +%F-%H%M)`），并定期抽检 `integrity_check`。

### 第 17 课 `【核心必学】` `Litestream`：把单机 SQLite WAL 秒级异步备份到 S3/OSS/R2！

单机跑 SQLite 最大的心理阴影是：“万一这台云服务器硬盘彻底挂了怎么办？”开源神器 **Litestream** 完美消除了这块心病。它作为一个极轻量的旁路守护进程，默默盯着 SQLite 的 WAL 日志文件：只要有新页写入，Litestream 就在**秒级异步流式推送到 S3 / Cloudflare R2 / 阿里云 OSS**。它几乎不干扰主程序写入性能，服务器炸了只需要在新机器跑一条 `litestream restore`，几秒就能把数据库还原到宕机前一秒的状态，让单机 SQLite 拥有了媲美云数据库的容灾底气。

```yaml
# /etc/litestream.yml 最小容灾配置示例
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
# 模拟灾难恢复：从对象存储拉回最新一致性数据库文件
litestream restore -config /etc/litestream.yml -o /var/lib/myapp/restored.db /var/lib/myapp/app.db
```

> **生产避坑**：使用 Litestream 时不要同时开启别的脚本去手工强行 `TRUNCATE` WAL 文件，让 Litestream 接管 Checkpoint 节奏即可；务必给 S3/R2 存储桶开启版本控制或定期演练 `restore` 验证密钥权限有效。

### 第 18 课 `【核心必学】` SQLite + WebAssembly（OPFS）在浏览器本地跑真 SQL 数据库！

过去浏览器本地存复杂数据只能硬啃难用的 IndexedDB。如今 SQLite 官方直接发布了 **SQLite Wasm** 版本，配合现代浏览器的 **OPFS（Origin Private File System，源私有文件系统）**，你可以直接在用户的 Chrome/Safari/Firefox 里跑一个真正的 SQLite 数据库！所有查询、JOIN、FTS5 全文检索都在用户电脑本地 0 毫秒完成，数据持久化在沙箱私有文件里，关机重启都不丢，真正把客户端算力榨干。

```javascript
// 在 Web Worker 中使用官方 @sqlite.org/sqlite-wasm + OPFS 持久化
import sqlite3InitModule from '@sqlite.org/sqlite-wasm';

const sqlite3 = await sqlite3InitModule();
// 使用 opfs VFS 将数据库持久化到浏览器私有高速文件系统
const db = new sqlite3.oo1.OpfsDb('/local-notes.sqlite3');
db.exec(`
  CREATE TABLE IF NOT EXISTS memos(id INTEGER PRIMARY KEY, text TEXT) STRICT;
  INSERT INTO memos(text) VALUES ('断网也能秒级写 SQL！');
`);
const rows = db.exec({ sql: 'SELECT * FROM memos', rowMode: 'object', returnValue: 'resultRows' });
console.log(rows);
```

> **生产避坑**：高性能的 OPFS 同步访问句柄（`createSyncAccessHandle`）**只能在 Web Worker 线程中运行**，不能放在浏览器主线程；且为了启用 `SharedArrayBuffer`，服务端 HTTP 响应头必须配置 `Cross-Origin-Opener-Policy: same-origin` 和 `Cross-Origin-Embedder-Policy: require-corp`。

### 第 19 课 `【核心必学】` Local-First（本地优先）应用同步思想（离线秒开 + 增量 Sync）

打开 Linear、Notion 或 Obsidian 为什么丝滑得像本地软件，点任何按钮都没转圈 Loading？秘诀就是 **Local-First（本地优先）架构**：界面永远直接读写本地 SQLite，实现 0ms 响应和天然离线可用；后台同步引擎则在有网时通过**增量游标（Cursor / Lamport 时钟 / 版本号）**与服务端交换变更日志，并用**逻辑删除（`deleted_at` 墓碑标记）**替代物理 `DELETE`，否则离线设备永远不知道那条数据被删了。

```sql
-- Local-First 经典客户端表设计：UUID 主键 + 变更版本 + 墓碑软删
CREATE TABLE docs (
  id TEXT PRIMARY KEY,              -- 客户端本地生成 UUIDv7，避免自增 ID 冲突
  title TEXT NOT NULL,
  updated_at INTEGER NOT NULL,      -- 毫秒时间戳或逻辑时钟
  deleted_at INTEGER DEFAULT NULL,  -- 非空即表示已删除（墓碑）
  dirty INTEGER NOT NULL DEFAULT 1  -- 1 表示本地有未同步到云端的变更
) STRICT;
```

> **生产避坑**：千万别在离线多端同步里用 `AUTOINCREMENT` 自增整数当主键，手机和电脑断网各建一条 `id=5` 的笔记一同步直接撞车！一律用 **UUIDv7 / ULID**，既全局唯一又能按时间大致有序。

### 第 20 课 `【核心必学】` 嵌入式敏感数据加密（SQLCipher 概念）

SQLite 数据库本身是一个明文二进制文件，你拿 `strings app.db` 命令一扫，里面的聊天记录、客户手机号、API Token 全都赤裸裸摊在屏幕上。如果你的桌面软件或移动 App 需要保护用户隐私，必须上整库透明加密——业内最成熟的标准是 **SQLCipher**（基于 OpenSSL 对每个数据库页做 AES-256-CBC 加密 + HMAC 篡改校验）。它对上层 SQL 几乎完全透明，唯一区别是在打开连接后第一时间传入密钥 `PRAGMA key`。

```sql
-- SQLCipher 打开加密库的标准流程（密钥由系统钥匙串/Keychain 注入，绝不硬编码）
PRAGMA key = "x'2DD29CA851E7B56E4697B0E1F08507293D761A05CE4D1B628663F411A8086D99'";
-- 校验密钥是否正确（错误密钥在首次读表时会报错 file is not a database）
SELECT count(*) FROM sqlite_master;
```

> **生产避坑**：千万别把加密密钥写死在客户端源码里（反编译 3 分钟就能扒出来），应结合操作系统的 **Keychain / DPAPI / Android Keystore** 或用户主密码派生（PBKDF2/Argon2）动态获取；同时注意加密库无法直接用普通 `sqlite3` CLI 打开。

### 第 21 课 `【核心必学】` 数据库版本迁移（`PRAGMA user_version` 轻量管理！）

App 发到 v1.2 要加一列，发到 v1.3 要加个索引，怎么知道用户电脑里那份旧 `app.db` 处于哪个版本？根本不需要额外建一张沉重的 `schema_migrations` 表！SQLite 文件头里专门给开发者留了一个 32 位整数字段——**`PRAGMA user_version`**（默认 `0`）。每次启动读取这个整数，按顺序把高于当前版本的迁移脚本逐个包进事务执行，最后把 `user_version` 递增保存，十行代码搞定零依赖数据库升级。

```python
MIGRATIONS = [
    # 版本 1：初始化核心表
    "CREATE TABLE notes (id INTEGER PRIMARY KEY, title TEXT NOT NULL) STRICT;",
    # 版本 2：新增归档标记列
    "ALTER TABLE notes ADD COLUMN archived INTEGER NOT NULL DEFAULT 0;",
]

def migrate(conn: sqlite3.Connection) -> None:
    cur_ver = conn.execute("PRAGMA user_version;").fetchone()[0]
    for target_ver, sql in enumerate(MIGRATIONS, start=1):
        if target_ver > cur_ver:
            with conn:
                conn.executescript(sql)
                conn.execute(f"PRAGMA user_version = {target_ver};")
```

> **生产避坑**：`conn.executescript()` 在 Python `sqlite3` 里会**先隐式提交当前挂起的事务**！因此生产迁移务必使用显式 `BEGIN IMMEDIATE` + 逐条 `execute()`，或在迁移执行前先用 `VACUUM INTO` 自动留一份升级前备份。

### 第 22 课 `【核心必学】` 毕业实战：用 SQLite + WAL + FTS5 写一个本地笔记检索后端

把前面 21 课的兵器全串起来，我们用不到 40 行纯 Python 标准库代码，搭出一个生产级本地笔记检索内核：它具备 **WAL 并发读写、STRICT 强类型表、触发器自动同步 FTS5 倒排索引、以及一行热备能力**。你可以直接把它嵌进 FastAPI、桌面端工具或 CLI 脚本里，零外部数据库依赖，启动耗时不到 5 毫秒。

```python
import sqlite3

def init_note_engine(db_path: str = "notes.db") -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, timeout=5.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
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
    """)
    return conn

conn = init_note_engine()
with conn:
    conn.execute("INSERT INTO notes(title, body) VALUES (?, ?)", ("WAL 备忘", "热备份一律用 VACUUM INTO"))
hits = conn.execute("SELECT title, body FROM notes_fts WHERE notes_fts MATCH ? ORDER BY bm25(notes_fts)", ("VACUUM",)).fetchall()
print([dict(r) for r in hits])
```

> **生产避坑**：上面演示了 `AFTER INSERT` 触发器；完整生产表请务必补齐 **`AFTER DELETE` 与 `AFTER UPDATE`** 触发器同步清理 FTS5 索引（外部内容表需按官方规范写入 `'delete'` 特殊命令），避免删除主表后搜出“幽灵笔记”。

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
- 新表一律加 `STRICT`；写事务显式用 `BEGIN IMMEDIATE`；在线备份用 `.backup` 或 `VACUUM INTO`；绝不放 NFS/SMB 网络盘。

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
