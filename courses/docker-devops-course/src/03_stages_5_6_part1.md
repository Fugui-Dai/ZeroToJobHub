## 阶段五：数据库与常用中间件运维（第 27～31 课）

> **阶段目标**：网站的用户、订单、密码都要稳稳存在数据库里。学会搭好 MySQL/PostgreSQL 和 Redis、做好备份与“真的恢复一次”演练、看懂为什么变卡、守住生产改数据保命红线，并认识消息队列和搜索引擎两个常见大配角。

### 第 27 课：关系型数据库入门（MySQL / PostgreSQL）
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**关系型数据库就像一个“带严格规矩、能扛上万人同时读写的超级 Excel”：一个软件里可以有多个“数据库（文件夹）”，每个库里有很多“表（Sheet）”，表里是一行行记录和一列列字段。**

#### 核心知识（大白话精讲）
**MySQL 和 PostgreSQL 怎么选？**
- **MySQL**（默认端口 `3306`）：国内中小企业、电商、老牌 Java/PHP 项目极其普及，面试必会。最新 LTS 为 **MySQL 9.7 LTS**（`8.4 LTS` 仍广泛使用中）。
- **PostgreSQL**（简称 PG，默认端口 `5432`）：功能更强大严谨、对复杂查询/JSON/向量扩展支持极好，近年海外和新项目增长极快。最新大版本为 **PostgreSQL 19**（`17`、`18`、`19` 均在活跃维护期）。
- **好消息**：两者日常 SQL 语法 85% 都相通，学会一个切换另一个非常快！

**3 个必懂概念**：
- **主键（Primary Key）**：每一行数据的唯一身份证（如 `id`），不允许重复、不允许为空。
- **CRUD（增删改查）**：所有业务对数据的 4 个基本动作——`INSERT`（增）、`SELECT`（查）、`UPDATE`（改）、`DELETE`（删）。
- **最小权限原则**：**绝对不能**让网站程序用 `root` 管理员账号连数据库！必须专门建一个普通账号，只给它读写自己那个业务库的权限。

#### 动手实操 / 真实示例
> **运行环境**：Linux / WSL2 安装 MySQL 示例（也可以先看个大概，到第 39、44 课我们还会用 Docker 一秒启动 MySQL/PG！）。

```sql
-- 1. 建库（指定完整支持中文和表情包 emoji 的 utf8mb4 编码！）
CREATE DATABASE IF NOT EXISTS shop_db
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- 2. 创建专属业务账号（禁止用 root 给网站连！密码请换成高强度随机串）
CREATE USER 'shop_app'@'10.0.1.%' IDENTIFIED BY 'ChangeMe_StrongP@ss!2026';
GRANT SELECT, INSERT, UPDATE, DELETE ON shop_db.* TO 'shop_app'@'10.0.1.%';
FLUSH PRIVILEGES;

-- 3. 建表与 CRUD 四连操作
USE shop_db;

CREATE TABLE users (
    id         BIGINT AUTO_INCREMENT PRIMARY KEY,
    username   VARCHAR(64) NOT NULL UNIQUE,
    email      VARCHAR(120) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO users (username, email) VALUES ('alice', 'alice@example.com');
SELECT id, username, email FROM users WHERE username = 'alice';
UPDATE users SET email = 'alice.new@example.com' WHERE id = 1;
-- DELETE FROM users WHERE id = 1;   -- 务必带 WHERE 条件！
```

```bash
# 查看数据库连接状态（在终端命令行）
# mysql -h 127.0.0.1 -u root -p -e "SHOW DATABASES;"
# PostgreSQL 对应连接命令：psql -h 127.0.0.1 -U postgres -d shop_db
```

#### 新手最容易踩的坑
1. **建库用了老字符集 `utf8` 而不是 `utf8mb4`**：MySQL 的历史坑——老 `utf8` 只能存 3 字节，用户昵称里一有微信表情包 emoji 就直接报错崩溃！永远用 **`utf8mb4`**。
2. **授权写了 `'shop_app'@'%'` 还不限网络**：`%` 表示允许任何 IP 来连，一旦安全组误开 3306 就完蛋了。尽量限定内网网段如 `10.0.1.%` 或具体应用 IP。
3. **写 `UPDATE` / `DELETE` 忘了加 `WHERE` 条件**：一回车就把整张用户表全部改掉或清空！

#### 小练习与思考
1. 如果一个“订单表”要关联“用户表”里的某位用户，订单表里通常会存哪个字段？它应该对应用户表的主键吗？
2. 为什么给后端服务建的账号 `GRANT SELECT, INSERT, UPDATE, DELETE` 里，通常**不建议**顺手给 `DROP` 权限？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 通常会存一个 `user_id` 字段（对应 `users.id` 主键），避免把用户名、邮箱在每张订单里重复抄一遍。
2. 日常业务只需要增删改查数据行，不需要删除整张表（`DROP TABLE`）或删库（`DROP DATABASE`）。去掉 `DROP` 权限能防止代码 Bug 或 SQL 注入直接把整张表删没！

</details>

---

### 第 28 课：数据库备份、恢复与防删库演练
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**运维界有一句铁律：“从来没有亲手演练过恢复的备份，等于没有备份！”——很多公司真出事时打开备份文件，才绝望地发现里面是空的。**

#### 核心知识（大白话精讲）
**1. 逻辑备份 vs 物理备份**：
- **逻辑备份**（如 **`mysqldump`**、`pg_dump`）：把库里的表结构和数据导出成一份可读的 `.sql` 文本文件。优点是通用、方便跨版本迁移；缺点是几十 GB 以上的大库导起来和恢复起来都很慢。
- **物理备份**（如 `Percona XtraBackup`、`pg_basebackup`）：直接拷贝底层数据文件块，适合上百 GB 的大库，恢复速度飞快。

**2. 全量备份 vs 增量备份**：
- **全量备份**：每天把整个数据库完整抄一份（比如周日全量）。
- **增量备份 / Binlog（MySQL 二进制日志）**：只记录“上次备份之后又发生了哪些新改动”。合起来就能实现**PITR（按时间点恢复）**——比如今天下午 14:23 误删了表，可以精准恢复到 **14:22:59** 那一秒！

**3. 主从复制与读写分离直觉**：  
怕一台数据库硬盘坏了全公司瘫痪？就搭 **一主多从**：所有“写（增删改）”都去**主库（Primary/Master）**，主库通过 Binlog 实时同步给**从库（Replica/Slave）**；大量查询“读”请求分摊给从库。主库挂了还能把从库顶上来！

#### 动手实操 / 真实示例
> **核心动作**：导出 → 模拟删表灾难 → 恢复 → 核对行数（请务必只在**本地测试库**演练！）。

```bash
# ===== MySQL 逻辑备份（注意 --single-transaction 保证 InnoDB 备份时不锁表！） =====
# 密码建议放在 ~/.my.cnf (chmod 600) 而不是明文写在 -p 后面！
mysqldump --single-transaction --routines --triggers --source-data=2 \
  shop_db | gzip > ~/backups/shop_db_$(date +%F_%H%M).sql.gz

# 校验压缩包没损坏且不是空的
gzip -t ~/backups/shop_db_*.sql.gz && ls -lh ~/backups/

# ===== 演练恢复到一个新测试库 shop_db_restore =====
mysql -e "CREATE DATABASE IF NOT EXISTS shop_db_restore;"
gunzip -c ~/backups/shop_db_*.sql.gz | mysql shop_db_restore

# 核对表数量与关键表行数是否一致（核对通过才算演练成功！）
mysql -e "SELECT COUNT(*) FROM shop_db.users; SELECT COUNT(*) FROM shop_db_restore.users;"

# ===== PostgreSQL 对应的备份与恢复命令 =====
# pg_dump -h 127.0.0.1 -U postgres -Fc shop_db > shop_db.dump
# pg_restore -h 127.0.0.1 -U postgres -d shop_db_restore --clean shop_db.dump
```

#### 新手最容易踩的坑
1. **在 `mysqldump` 命令行明文写 `-pMySecret123`**：不仅会被 `ps aux` 别人看见，还会永久留在 `~/.bash_history` 里！请配置 `chmod 600 ~/.my.cnf`。
2. **MySQL 备份忘了加 `--single-transaction`**：默认可能锁住整张表不让用户下单，线上备份直接导致业务停摆！（注：`--single-transaction` 对现代默认引擎 InnoDB 有效。）
3. **备份和数据库放在同一块云硬盘里**：记住经典的 **3-2-1 备份原则**——**3 份数据、2 种不同介质/位置、至少 1 份异地**（例如每天定时上传一份加密备份到对象存储 OSS/S3）。

#### 小练习与思考
1. 如果你发现一个 100GB 的数据库每晚 `mysqldump` 要跑 3 小时且严重影响早高峰业务，你会怎么优化备份方案？
2. 某实习生在下午 15:00 误删了表，但公司只有每天凌晨 03:00 的全量备份。想把 03:00～14:59 这 12 小时的订单救回来，还需要提前开启什么功能？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. ① 改用**物理热备工具**（如 Percona XtraBackup）并配合增量备份；② **专门在从库上做备份**，不给线上主库增加 IO 压力。
2. 必须提前开启 **MySQL 的 Binlog（二进制日志）**（或 PG 的 WAL 归档）并定期异地归档！这样才能先恢复 03:00 的全量，再重放 Binlog 到 14:59:59 误操作前一秒（PITR）。

</details>

---

### 第 29 课：数据库“为什么变卡”与生产保命规范
> **标签**：刚需补课 | **里程碑**：M2, M3

#### 一句话搞懂
**索引就像厚书前面的“目录”——没有目录查一个词得从第 1 页翻到第 1000 页（全表扫描），网站直接卡爆；而线上改数据必须系紧“五条安全带”，因为手滑一次可能赔掉一年工资。**

#### 核心知识（大白话精讲）
**1. 为什么数据库会突然变卡？（最常见的 4 个病根）**：
- **没建索引导致“全表扫描”**：表从 1 千行涨到 1000 万行时，原本 0.01 秒的查询瞬间变成 30 秒，CPU 直接 100%！
  - *注意*：索引也不是越多越好——每多一个索引，每次“新增/修改”都要顺便更新目录，写入会变慢、占硬盘也变大。
- **连接池打满（`Too many connections`）**：数据库同时能接待的客人上限是固定的（比如默认 151）。慢 SQL 堵着门不走，新请求全排队报错！
- **事务与行锁 / 死锁**：
  - **事务（Transaction）**：要么全成功、要么全退回（比如转账：A 扣 100 和 B 加 100 必须绑成一件事）。
  - **锁 / 死锁**：A 占着 1 号行等 2 号行，B 占着 2 号行等 1 号行，谁也不松手，业务瞬间卡死。
- **磁盘 IO 瓶颈 / 内存太小**：热数据装不进内存，全靠慢硬盘硬扛。

**2. 生产改数据“保命五条红线”（贴显示器上！）**：
1. **严禁**执行不带 `WHERE` 的 `UPDATE` / `DELETE`；
2. **先 `SELECT` 再改**：把 `UPDATE ... WHERE xxx` 先换成 `SELECT COUNT(*), * ... WHERE xxx`，亲眼看清到底命中了几行；
3. **改前先备份**（哪怕只备份那一张小表或那几行数据）；
4. **放进事务里操作**：先 `BEGIN;`，执行完核对影响行数 `Rows affected`，确认没问题才 `COMMIT;`，发现不对立刻 `ROLLBACK;`（时光倒流！）；
5. **走工单与双人复核审批**，不要一个人半夜迷糊糊直接连生产主库敲 SQL！

#### 动手实操 / 真实示例
> **SQL 模板**：用 `EXPLAIN` 抓出慢查询和“安全改数据事务三连”。

```sql
-- 1. 查看 MySQL 是否开启了慢查询日志（超过 long_query_time 秒的 SQL 会被记录）
SHOW VARIABLES LIKE 'slow_query%';
SHOW VARIABLES LIKE 'long_query_time';

-- 2. 用 EXPLAIN 给一条慢 SQL 做 X 光透视！
-- 重点看 type 列：ALL = 全表扫描（危险！），ref / range / const = 走索引了（健康）
-- 重点看 key 列：NULL = 没用到索引！
EXPLAIN SELECT id, username FROM users WHERE email = 'alice@example.com';

-- 给经常查的字段加上索引（大表线上加索引需注意锁表，评估在线 DDL 工具）
CREATE INDEX idx_users_email ON users(email);

-- 3. 生产安全改数据标准示范（系好安全带！）
SELECT id, email FROM users WHERE username = 'alice';   -- ① 先确认命中几行！
BEGIN;                                                  -- ② 开启事务
UPDATE users SET email = 'ok@example.com' WHERE id = 1; -- ③ 用主键精准改
-- 仔细看终端返回：Query OK, 1 row affected（确认真是 1 行！）
COMMIT;                                                 -- ④ 确认无误才提交！
-- 若不小心显示 10000 rows affected：立刻执行 ROLLBACK; 救命！
```

#### 新手最容易踩的坑
1. **看慢查询觉得只是 SQL 太慢，忘了看 `SHOW FULL PROCESSLIST;`**：连上去一看有 50 个一模一样的查询全卡在 `Waiting for table metadata lock`（表锁等待）！
2. **索引建了却没生效**：例如在查询条件里对字段套函数 `WHERE YEAR(created_at) = 2026`，或者左模糊匹配 `LIKE '%alice'`，都会让索引失效变回全表扫描。
3. **在高峰期对几千万行大表直接 `ALTER TABLE ADD INDEX`**：可能锁表几分钟导致全站瘫痪。大表变更必须放低峰期并使用在线 DDL（如 MySQL 8 特性或 `gh-ost` / `pt-online-schema-change`）。

#### 小练习与思考
1. 你在执行 `EXPLAIN SELECT * FROM orders WHERE phone = '13800138000';` 后，看到 `type: ALL`、`key: NULL`、`rows: 5000000`，这句话翻译成人话是什么意思？
2. 某开发让你紧急把线上库 `status = 0` 的 3 条测试订单改成 `status = 9`，请你写出你操作前的 4 个安全步骤。

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 意思就是：**没有用到任何索引（`key: NULL`），数据库准备把这 500 万行数据从头到尾全翻一遍（`type: ALL`）**！高频执行这条语句会把数据库直接拖垮，应该给 `phone` 字段评估建立索引。
2. ① 先跑 `SELECT id, status FROM orders WHERE status = 0;` 核对是不是真的只有那 3 条；② 先导出备份这 3 条原数据（或确认刚有备份）；③ `BEGIN;` 开启事务后执行带精准条件（最好按 `id IN (...)`）的 `UPDATE`，核对显示 `3 rows affected`；④ 没问题再 `COMMIT;`（不对立刻 `ROLLBACK;`），并留好工单记录。

</details>

---

### 第 30 课：Redis 缓存入门
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**如果 MySQL 是放在库房里的大档案柜（容量大但翻起来慢），那 Redis 就是贴在你显示器边框上的“便利贴”（放在内存里，读写快几百倍，专门存最常查的热点数据和登录态！）。**

#### 核心知识（大白话精讲）
> **2026 年顺手认识**：**Redis 8（最新 `8.12`）** 仍是主流，同时 Linux 基金会牵头维护的完全开源平替 **`Valkey`（最新 `9.2`）** 在 AWS/云原生社区普及极快，命令与协议高度兼容，面试听到别懵！

**Redis（默认端口 `6379`）最常见的 4 大用途**：
1. **缓存热点数据**：首页商品信息查一次数据库就贴在 Redis 便利贴上 5 分钟，后面 10 万人全直接看便利贴，数据库轻松喘气！
2. **存登录态（Session / Token 黑名单）**：解决第 12 课提到的“多台后端负载均衡一刷新就掉线”问题。
3. **计数器 / 限流**：比如“同一手机号 1 分钟最多发 1 次验证码”（利用 `EXPIRE` 自动过期）。
4. **简单分布式锁 / 排行榜**。

**必须记住的两个持久化机制（内存断电就清空，Redis 怎么留存档？）**：
- **`RDB`（拍照快照）**：每隔几分钟把整个内存拍张照片存硬盘。恢复快、文件小，但断电时可能丢最后几分钟数据。
- **`AOF`（记流水账）**：每写一条命令就追加记在小本本上。丢数据极少（最多 1 秒），但文件比 RDB 大、恢复稍慢。**生产通常两者结合开启。**

**内存淘汰策略（`maxmemory`）**：  
Redis 住内存里，内存很贵也很有限！**必须**设置 `maxmemory` 上限（比如机器 8G，限 Redis 最多 4G～5G）并配淘汰策略（如 `allkeys-lru`：内存满了就把最久没人看的旧便利贴撕掉，绝不把整台服务器 OOM 拖死！）。

#### 动手实操 / 真实示例
> **运行环境**：Linux 安装 `redis-server`（或使用 Docker 第 34 课秒起）。

```bash
# 使用命令行客户端连接 Redis（-a 传密码仅演示，交互时可用 AUTH 命令更安全）
redis-cli

# ===== 进到 redis-cli 提示符后尝试这些基础操作 =====
PING                          # 回 PONG 表示活着！
SET course "docker-2026"      # 存一条字符串
GET course                    # 取出值
SET code:138 "849201" EX 60   # 存一条 60 秒后自动消失的验证码！
TTL code:138                  # 查看还剩几秒过期（-1=永不过期，-2=已不存在）

# Hash（像小字典，适合存用户信息）
HSET user:1 name "Alice" role "sre"
HGETALL user:1

# 运维体检命令（生产排查超级常用！）
INFO memory                   # 看用了多少内存、maxmemory 上限
INFO clients                  # 看有多少个连接连着
SLOWLOG GET 5                 # 看最近 5 条卡住的慢命令
```

#### 新手最容易踩的坑
1. **Redis 不设密码 + 绑定 `0.0.0.0:6379` 暴露公网**：这是黑客全网最爱扫的“软柿子”，几分钟就会被写入挖矿定时任务或删库勒索！**铁律：必须设强密码 `requirepass` + 只听内网/防火墙拦截 6379！**
2. **在几百万键的生产 Redis 里敲 `KEYS *`**：Redis 主线程是单线程处理命令的，`KEYS *` 会把它瞬间卡死好几秒，线上全站超时！查键请用游标分批扫的 **`SCAN`**。
3. **忘了给缓存键设过期时间（TTL）**：只往里塞不往外清，迟早把内存撑爆。

#### 小练习与思考
1. 在 `redis-cli` 里存入一个 10 秒后过期的键 `SET tmp "hello" EX 10`，隔几秒敲一次 `TTL tmp`，观察数字变化直到变成 `-2`。
2. 某公司缓存雪崩/Redis 突然挂掉了，导致所有请求瞬间全打向后面的 MySQL，MySQL 跟着也崩了——请思考为什么说“缓存只是加速，关键数据必须以数据库为准”？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. `TTL tmp` 会从 10 倒计时到 1，到期后变为 `-2`，再 `GET tmp` 返回 `(nil)`。
2. Redis 内存容量有限、可能会淘汰键或重启；所以它用来扛读压力和加速，订单、账单等核心真相数据必须可靠落盘在 MySQL/PG 等数据库里，且线上架构最好准备“Redis 高可用哨兵/集群 + 限流降级预案”。

</details>

---

### 第 31 课：认识常见“配角”中间件（RabbitMQ/Kafka 与 Elasticsearch）
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**面试官不一定要求零基础精通它们，但你必须听懂它们是干嘛的：消息队列（RabbitMQ/Kafka）像“快递驿站”帮系统排队防挤爆；Elasticsearch 像“图书馆全文检索卡”帮你 0.1 秒从十亿条日志里搜出一句话。**

#### 核心知识（大白话精讲）
**1. 消息队列（MQ）：解决“瞬间暴增”和“干活慢”**  
比如双十一抢购，1 秒涌入 10 万个订单，后台还要发短信、扣库存、打小票、发积分。如果全挤在一起同步处理，用户转圈半分钟全超时！  
把任务先丢进“快递驿站（消息队列）”就立刻告诉用户“下单成功”，后面的短信服务、积分服务再按自己节奏慢慢领包裹处理。这就是著名的三大作用：**解耦、异步、削峰填谷**。

| 中间件 | 一句话特征 | 典型端口 | 擅长场景 |
| :--- | :--- | :---: | :--- |
| **RabbitMQ** | 灵巧靠谱的“精密邮局”（路由规则花样多） | `5672`（业务）/ `15672`（管理网页） | 常规业务异步任务、订单通知、中小规模 |
| **Kafka** | 吞吐恐怖的“货运高铁”（每秒百万级消息） | `9092` | 海量日志流、用户行为埋点、大数据实时管道 |

**2. Elasticsearch（简称 ES）：全文搜索与日志大仓库**  
MySQL 用 `LIKE '%报错%'` 搜 1 亿条日志要好几分钟；**ES** 提前把每句话拆成词建好“倒排索引（像书尾关键词索引表）”，搜什么都是毫秒级！  
- 默认端口：`9200`（HTTP 接口）。
- **运维头号印象**：ES 底层是 Java 写的，**出了名的吃内存、吃硬盘 IO！** 且生产必须配好 `vm.max_map_count=262144` 内核参数、**绝对不能**不设密码暴露 9200 到公网。

#### 动手实操 / 真实示例
> **记忆体检**：以后在公司架构图上看到这几个软件，用下面这条命令模板确认它们活没活着就行（遇到实际项目再深入查官方文档）：

```bash
# 快速巡检这三个常见中间件的典型健康端口/接口（把主机名换成实际内网地址）
# 1. RabbitMQ 管理后台 API（默认需账号密码）
curl -s http://127.0.0.1:15672/api/overview | head -c 200

# 2. Elasticsearch 集群健康度（green=健康，yellow=副本未齐，red=有分片挂了危险！）
curl -s http://127.0.0.1:9200/_cluster/health?pretty

# 3. 查 ES 必备的 Linux 内核参数（Docker 跑 ES 报错 bootstrap checks failed 九成是它！）
sysctl vm.max_map_count
```

#### 新手最容易踩的坑
1. **在 2G 内存的小服务器上硬跑 ES**：刚启动就直接被 OOM Killer（137）杀掉了。学阶段十一日志方案时，我们会对比更省内存的 **Grafana Loki**！
2. **混淆 RabbitMQ 的 `5672` 和 `15672` 端口**：程序连接队列用 `5672`；人在浏览器打开管理网页用 `15672`，且生产环境严禁把 `15672` 暴露公网并用默认密码 `guest/guest`。
3. **以为消息队列“丢进去就一定只执行一次”**：网络抖动可能导致同一条消息被投递两次，业务代码必须考虑“幂等性”（同一笔订单扣两次不能真扣两份钱）。

#### 小练习与思考
1. 如果一个电商系统想“收集全站每天 500GB 的用户点击流水做实时分析”，应该优先选 **RabbitMQ** 还是 **Kafka**？
2. 如果你用 `curl http://es:9200/_cluster/health` 看到 `"status": "red"`，说明发生了什么？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 优先选 **Kafka**，它专门为超高吞吐量、海量流式数据与日志管道设计。
2. **`red`** 说明至少有一个**主分片（primary shard）不可用或丢失**，部分数据目前无法读写，属于需要立刻介入排查的高优故障！（`yellow` 通常只是副分片没分配齐，比如单节点环境。）

</details>

---

## 阶段六：Docker 入门与核心基本功（第 32～41 课）

> **阶段目标**：真正跨进容器世界！从零装好 Docker，熟练管理容器、镜像和报错排障，掌握数据持久化（Volume）、网络互通、Dockerfile 语法、构建缓存优化以及多阶段镜像瘦身实战。

### 第 32 课：为什么需要 Docker？核心名词大白话
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**“在我电脑上明明能跑，一上服务器就报错！”——Docker 把程序、依赖库、配置文件全部打包进一个密封的标准“集装箱”，放到谁的机器上打开都一模一样。**

#### 核心知识（大白话精讲）
先把 Docker 里最吓人的 **9 个名词** 全部翻译成人话，只要记住这一张表就跨过最大门槛了：

| 名词（英文） | 一句话生活类比 | 通俗解释 |
| :--- | :--- | :--- |
| **宿主机（Host）** | 大楼 / 地基 | 真正安装了 Docker 的那台电脑或云服务器 |
| **镜像（Image）** | 预制菜包 / 安装光盘 | **只读的打包模板**，冻住了软件和它所需的一切环境，不能直接改 |
| **容器（Container）** | 加热端上桌的那盘菜 | **镜像跑起来后的实例**，是一个隔离的小房间；同一镜像可跑很多个容器 |
| **仓库（Registry）** | 应用商店 / 集装箱码头 | 存放分享镜像的地方，官方公共仓库叫 **Docker Hub** |
| **标签（Tag）** | 软件版本号 | 区分版本，如 `nginx:1.30-alpine`；不写默认是 `:latest` |
| **Dockerfile** | 自动做菜的菜谱 | 纯文本说明书，写清怎么一步步做出镜像 |
| **数据卷（Volume）** | 外接 U 盘 | 容器删掉后数据也会没，把宿主机文件夹挂进去实现“删容器不丢数据” |
| **端口映射（`-p`）** | 门口的转接窗口 | 外面默认进不了容器，`-p 8080:80` 把宿主机 8080 转进容器 80 |
| **CLI vs Daemon** | 点单员 vs 后厨管家 | 你敲 `docker` 是 CLI 客户端；真正后台干活的是 **Docker Daemon (`dockerd`)** |

**容器（Container）vs 虚拟机（VM）对比**：  
- **虚拟机**像盖几栋**独栋别墅**：每栋自己装一整套操作系统，重、启动慢（几十秒～几分钟）、占几个 GB。
- **Docker 容器**像一栋大楼里的**精装公寓**：共享宿主机操作系统的内核，每间公寓互相隔离，轻、启动快（几毫秒～几秒）、占几十 MB、一台机器能开几十上百个！

#### 动手实操 / 真实示例
> 这一课先不急着敲，花 1 分钟在脑子里把下面这条**完整生命周期**走顺：

```text
写 Dockerfile（打包说明书）
    ── docker build ──>  本地 Image（镜像模板）
                             │  ▲
                 docker push │  │ docker pull（或从 Docker Hub / Harbor 下载）
                             ▼  │
                          Registry（镜像仓库）
                             │
                docker run（启动为运行实例）
                             ▼
                       Container（容器小房间）
                    ├── -p 8080:80  ← 端口映射（左外右内）
                    └── --mount ... ← 挂载 Volume 数据卷（删容器数据还在）
```

#### 新手最容易踩的坑
1. **分不清镜像和容器**：记住 **“镜像 = 静态图纸/光盘，容器 = 跑起来的进程实例”**。删除容器不会删掉镜像；镜像删掉之前必须先删掉还在使用它的容器。
2. **以为容器就是“轻量虚拟机”，喜欢 SSH 登进去长期手动改文件**：容器的设计哲学是 **“随时可丢、随时重建”**。配置写进 `Dockerfile` 或环境变量，数据挂在 Volume 里，别在容器里手工养宠物！
3. **看到 `Cannot connect to the Docker daemon` 就慌**：这句报错翻译成人话就是——**Docker 后台管家还没启动**（比如 Windows 没开 Docker Desktop，或 Linux 上 `systemctl start docker` 没起）。

#### 小练习与思考
1. 如果你同时需要 3 个完全独立、互不干扰的测试网站（分别监听你电脑的 `8081`、`8082`、`8083` 端口），你需要下载 **3 份** `nginx` 镜像，还是 **1 份** 镜像跑出 **3 个** 容器？
2. 当你遇到报错 `Cannot connect to the Docker daemon at unix:///var/run/docker.sock`，第一步应该检查什么？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 只需要 **1 份** `nginx` 镜像！用同一份镜像启动 **3 个** 容器，各自映射不同宿主机端口（`-p 8081:80`、`-p 8082:80`、`-p 8083:80`）和不同名字即可。
2. 检查 Docker 引擎/后台服务本身是不是没启动（Windows/macOS 检查 Docker Desktop 是否打开运行；Linux 检查 `sudo systemctl status docker`）。

</details>

---

### 第 33 课：安装 Docker 与跑起第一个容器
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**Linux 原生跑 Docker 最丝滑；Windows 靠 `WSL2 + Docker Desktop`；macOS 装 `Docker Desktop`；装好后跑起 `nginx` 并打开 `http://localhost:8080`，你就正式入门 Docker 了！**

#### 核心知识（大白话精讲）
- **为什么 Windows / macOS 要装 Docker Desktop？**  
  因为 Docker 本质上依赖 **Linux 内核**！Windows 和 macOS 不是 Linux，所以 Docker Desktop 会在后台悄悄帮你开一个极轻量的 Linux 虚拟机（Windows 上用 **WSL2**），让你无缝体验。
- **拉取镜像慢/超时怎么办？**  
  Docker Hub 官方服务器在海外。国内网络环境如果拉镜像超时，可以：① 在 `/etc/docker/daemon.json`（或 Docker Desktop 的 Settings → Docker Engine）里配置可用合规的国内镜像加速地址（`registry-mirrors`），② 或在终端/Docker Desktop 里配置 HTTP/HTTPS 代理，③ 也可使用阿里云/腾讯云 ACR 等托管镜像仓库。

#### 动手实操 / 真实示例
> **运行环境**：按你的操作系统选一段执行。

```bash
# ===== 方案 A：Ubuntu / Debian Linux（生产与云服务器最推荐） =====
curl -fsSL https://get.docker.com | sh
sudo systemctl enable --now docker

# 允许当前普通用户不敲 sudo 直接用 docker（注意安全提醒！！）
sudo usermod -aG docker "$USER"
# ⚠️ 安全提示：加入 docker 组等同于拥有宿主机 root 级别权限，仅在个人开发机/受信任环境使用！
# 执行完必须退出重新登录终端（或运行 newgrp docker）才会生效！

# ===== 方案 B：Windows =====
# 1. 在管理员 PowerShell 执行：wsl --install  （安装 WSL2 + Ubuntu 后重启电脑）
# 2. 官网下载安装 Docker Desktop，设置里确认勾选 "Use the WSL 2 based engine"
# 3. Settings -> Resources -> WSL Integration 打开对应 Ubuntu 开关

# ===== 方案 C：macOS =====
# 官网下载对应芯片版本（Apple Silicon M 系列 / Intel）的 Docker Desktop 拖入 Applications 打开
# 或使用 Homebrew 一键安装：brew install --cask docker

# ===== 装好后统一验收 3 连 =====
docker version                        # 同时看到 Client 和 Server 两个段落才算真成功！
docker run --rm hello-world           # 跑第一个容器（--rm 跑完自动清理）
docker run -d --name my-web -p 8080:80 nginx:1.30-alpine   # 跑一个真正的网页服务器！
curl -I http://127.0.0.1:8080         # Windows 原生 PowerShell 请写 curl.exe -I！返回 200 OK 即成功！
```

#### 新手最容易踩的坑
1. **`usermod -aG docker $USER` 后立刻敲 `docker ps` 还是报 `permission denied`**：组权限改动不会影响**当前已经打开**的终端，必须注销重登 SSH 或执行 `newgrp docker`。
2. **`docker version` 只有 Client 没有 Server**：Docker 后台服务没启动（Linux 执行 `sudo systemctl start docker`；Win/Mac 检查右下角/右上角鲸鱼图标是否变稳）。
3. **Windows 装完 Docker Desktop 报 WSL2 内核太旧 / 虚拟化未开启**：按提示运行 `wsl --update`，或在电脑 BIOS 中开启虚拟化（VT-x / AMD-V）。

#### 小练习与思考
1. 在浏览器打开 `http://localhost:8080`，确认能看到 **Welcome to nginx!** 页面；再运行 `docker ps` 找到 `my-web`。
2. 为什么说“把某用户加入 `docker` 用户组，几乎等于给了他 `root` 管理员权限”？（提示：想想挂载宿主机根目录 `/`！）

<details><summary>点击查看参考答案 / 排查思路</summary>

1. `docker ps` 会显示 `my-web` 状态为 `Up ...`，端口列为 `0.0.0.0:8080->80/tcp`。
2. 因为能敲 `docker` 命令的人，可以直接运行 `docker run -v /:/host -it alpine sh`，以容器内 root 身份任意修改宿主机 `/etc/shadow` 或 SSH 配置！所以多用户生产服务器上不能随便把不信任的人加进 `docker` 组（以后第 51 课会学 Rootless Docker）。

</details>

---

### 第 34 课：容器的完整生命周期管理
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**`docker run` 是把“造箱子 + 开机”合成一步的万能命令；只要记住 `-p` 端口“左外右内”，还有 `stop` 只是关灯睡觉、`rm` 才是真正扔掉，容器管理就稳了。**

#### 核心知识（大白话精讲）
**拆解 `docker run` 最常用的 7 个参数**：

| 参数 | 人话解释 | 示例 |
| :--- | :--- | :--- |
| **`-d`** | detached：后台悄悄跑，不霸占终端 | `-d` |
| **`--name`** | 给容器起个好记的名字 | `--name my-web` |
| **`-p`** | 端口映射，**口诀：左外右内（左宿主机:右容器）** | `-p 8080:80` |
| **`-e`** | 往容器里传环境变量配置 | `-e TZ=Asia/Shanghai` |
| **`--rm`** | 容器一停就**自动删掉**（一次性测试神器） | `--rm` |
| **`-it`** | 打开交互式命令行（`i` 保持输入 + `t` 分配伪终端） | `-it alpine sh` |
| **`--restart`** | 容器挂了或服务器重启后怎么办 | `--restart unless-stopped` |

**4 种自动重启策略（生产必备！）**：
- `no`（默认）：死了就死了，不自动拉起。
- `on-failure[:3]`：只在**异常退出**（退出码非 0）时重启，最多试 3 次。
- `always`：不管啥原因停了甚至服务器重启，都拉起来（就算你手动 `stop` 过，重启 Docker 后还是会拉起来）。
- **`unless-stopped`（生产最推荐！）**：挂了/开机自动拉起，但**如果你亲手 `docker stop` 停掉了，它就乖乖保持停止状态**。

#### 动手实操 / 真实示例
> **运行环境**：任意已装好 Docker 的终端。

```bash
# 1. 启动一个带自动重启和时区环境变量的 Nginx 容器
docker run -d \
  --name web-demo \
  -p 8081:80 \
  -e TZ=Asia/Shanghai \
  --restart unless-stopped \
  nginx:1.30-alpine

# 2. 查看状态
docker ps                         # 只看正在运行的（Up）
docker ps -a                      # 看全部（包括 Exited 已经停掉的）

# 3. 启停与删除
docker stop web-demo              # 先发 SIGTERM(15) 优雅停，等 10 秒没退再 SIGKILL(9)
docker ps -a                      # 它还在！状态变成 Exited (0)
docker start web-demo             # 一秒重新启动（之前的名字和参数全还在）
docker restart web-demo           # 重启

# 4. 清理掉不再需要的练习容器
docker stop web-demo && docker rm web-demo
# 如果想一步强制删（相当于 kill -9 再删，数据库容器别乱用！）：docker rm -f web-demo

# 5. 临时进一个全新 Linux 小盒子玩完即扔（加了 --rm，exit 就自动消失）
docker run --rm -it alpine:3.25 sh
# 进去后可以敲 uname -a、cat /etc/os-release，玩够了敲 exit 退出！
```

#### 新手最容易踩的坑
1. **以为 `docker stop` 就把容器删了**：再运行一个同名容器时会报错 `The container name "/web-demo" is already in use`！记得先 `docker rm web-demo`。
2. **分不清 `-p` 的顺序**：永远记住 **左外（你电脑/服务器）: 右内（容器里面软件本来听的端口）**。Nginx 默认听 80，想用本机 8081 访问就写 `-p 8081:80`。
3. **对着没有持续前台进程的镜像跑 `-d`**：例如 `docker run -d ubuntu:26.04`，一跑完立刻 `Exited (0)`！记住铁律：**容器里必须有一个长期在前台跑的主进程**，它退出了容器也就跟着停了。

#### 小练习与思考
1. 如果你用 `docker run --rm --name temp-web -p 8082:80 -d nginx:1.30-alpine` 启动了一个容器，然后敲 `docker stop temp-web`，再用 `docker ps -a` 看，它还在不在？为什么？
2. 某测试环境用 `docker run -d --restart always` 跑了个容器，你手动 `docker stop` 维护了它，半夜服务器重启了一下，第二天早上它会自己跑起来吗？换成 `unless-stopped` 呢？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 不在了！因为加了 **`--rm`**，容器一旦停止就被 Docker 自动删除了。
2. `always` 会在 Docker 服务/服务器重启后**再次把它自动拉起来**；`unless-stopped` 记住了你是手动 `stop` 的，服务器重启后它会继续乖乖保持停止状态。

</details>

---

### 第 35 课：镜像管理与仓库使用
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**去 Docker Hub 挑镜像就像在应用商店下 App——认准“官方徽章”、锁定具体版本号（生产禁用 `latest`），内网没网也能用 `save/load` 把镜像装 U 盘搬进去！**

#### 核心知识（大白话精讲）
**1. 怎么一眼分辨靠谱镜像（防挖矿木马！）**：
- 优先选 **Docker Official Image**（官方认证，如 `nginx`、`python`、`postgres`、`redis`）或 **Verified Publisher**（官方厂商维护）；
- 看下载量（Pulls）、Stars 数、以及最近更新时间（几年前没更新的镜像可能满身 CVE 漏洞！）。

**2. 镜像标签后缀大对比（新手必看！）**：

| 后缀 | 大概大小 | 基础系统 | 适合场景 |
| :--- | :---: | :--- | :--- |
| **无后缀 / `bookworm`** | 几百 MB～1 GB | 完整 Debian | 调试方便，但体积大、漏洞面广 |
| **`-slim`** | 100～200 MB | 精简 Debian | **Python / Node 生产最均衡首选！** |
| **`-alpine`** | **5～50 MB** | 超小 Alpine Linux | 体积超小、拉取极快（Nginx/Go 首选；部分 C 扩展 Python 包可能编译报错） |

**3. 为什么生产环境严禁只写 `:latest`？**  
`latest` 不是固定版本，它只是一个会随时挪窝的指针！今天你测试用的是 v1.0，下周服务器扩容新拉一次 `latest` 悄无声息变成不兼容的 v2.0，线上直接爆炸，**而且你都不知道怎么回滚！** 生产务必锁具体版本，如 `nginx:1.30.9-alpine`。

#### 动手实操 / 真实示例
> **运行环境**：任意已装好 Docker 的终端。

```bash
# 1. 拉取两个不同版本的 nginx 对比体积！
docker pull nginx:1.30
docker pull nginx:1.30-alpine
docker images nginx                 # 你会惊讶地发现 alpine 版小了好多倍！

# 2. 给镜像重新打标签（准备推到自己的私有仓库前必做）
# 语法：docker tag 原镜像:旧标签 仓库地址/用户名/镜像名:新标签
docker tag nginx:1.30-alpine myregistry.local/ops/web:v1.0.0

# 3. 内网/断网机房搬运镜像！（save/load 是标准完整镜像导出/导入）
docker save -o nginx-1.30-alpine.tar nginx:1.30-alpine
ls -lh nginx-1.30-alpine.tar
# （把 .tar 文件拷贝到离线服务器后执行：）
docker load -i nginx-1.30-alpine.tar

# 4. 清理不再使用的镜像标签与包
docker rmi myregistry.local/ops/web:v1.0.0
rm -f nginx-1.30-alpine.tar
```

> **面试加分小辨析**：**`save/load`** vs **`export/import`**？  
> - `docker save` / `load`：操作的是**镜像**，完整保留所有分层、历史记录、环境变量、`CMD`/`ENTRYPOINT` 等元数据（**99% 场景用它！**）；
> - `docker export` / `import`：把某个**容器**拍扁成一个普通文件系统快照，丢失镜像层和启动命令。

#### 新手最容易踩的坑
1. **`docker rmi` 删镜像报错 `image is being used by stopped container`**：就算容器停着没跑，只要没 `rm` 删容器，镜像就删不掉。先删关联容器，再删镜像。
2. **给镜像打 `tag` 后以为多占了一份硬盘空间**：其实只是多贴了一张“标签纸”，看 `IMAGE ID` 是一样的，零额外空间！
3. **随手从不知名个人账号拉镜像**：可能内含恶意后门或挖矿程序，企业里通常只允许使用官方基础镜像或公司私有仓库 Harbor 里审核过的镜像。

#### 小练习与思考
1. 运行 `docker images nginx`，计算 `nginx:1.30` 和 `nginx:1.30-alpine` 相差多少 MB？
2. 公司有一台完全断网的银行内网服务器，需要把你在外网电脑拉好的 `postgres:19-alpine` 搬进去运行，请写出完整两条关键命令。

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 通常 `nginx:1.30` 约 180～200 MB，而 `nginx:1.30-alpine` 仅约 45～55 MB，直接瘦身约 70%+！
2. 在外网机导出：`docker save -o pg19.tar postgres:19-alpine`；通过合法介质/SCP 拷入内网机后导入：`docker load -i pg19.tar`（注：需注意两台机器 CPU 架构是否一致，如都是 `amd64` 或都是 `arm64`！）。

</details>

---

### 第 36 课：查看日志、进入容器与新手常见报错排错
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**容器出了问题别瞎猜：先看 `logs` 听它的“遗言”，再看 `inspect` 查体检表，需要亲眼摸文件就用 `exec` 钻进去——掌握 5 大高频报错，你就超过一半新手了！**

#### 核心知识（大白话精讲）
**新手必背的 5 大经典报错速查表**：

| 报错现象 / 关键词 | 人话翻译 | 第一修复动作 |
| :--- | :--- | :--- |
| `port is already allocated` | 宿主机这个端口已经被别人占了 | 换个 `-p 8089:80`，或 `sudo ss -tulpn` 找谁占着 |
| `container name "/xxx" is already in use` | 有个旧容器（哪怕已停）重名了 | `docker ps -a` 找到它，确认不要就 `docker rm` |
| 容器刚启动就秒退 `Exited (0)` / `Exited (1)` | 没前台主进程，或程序启动就报错崩了 | **立刻跑 `docker logs 容器名` 看最后 20 行！** |
| `Cannot connect to the Docker daemon` | Docker 后台服务没开，或当前用户没权限 | 启服务（`systemctl start docker`/开 Desktop），或检查权限 |
| `context deadline exceeded` / `timeout` | 拉镜像网络不通或超时 | 检查代理、DNS 或镜像加速源配置 |

#### 动手实操 / 真实示例
> **运行环境**：任意已装好 Docker 的终端。

```bash
# 先起一个演示容器（如果之前已经删了 my-web）
docker run -d --name dbg-web -p 8080:80 nginx:1.30-alpine
curl -s http://127.0.0.1:8080 > /dev/null

# 1. 看日志（排错第一站！）
docker logs --tail 20 dbg-web          # 只看最后 20 行
# docker logs -f dbg-web               # 实时盯滚动日志（Ctrl+C 退出查看，不关容器！）

# 2. 钻进容器小房间里敲命令（注意 alpine 没有 bash，要用 sh！）
docker exec -it dbg-web sh
# 进去后可试试：ls /etc/nginx/conf.d  然后敲 exit 退出（容器仍在继续跑！）

# 3. 宿主机和容器之间互相拷文件
docker cp dbg-web:/etc/nginx/nginx.conf /tmp/nginx.conf.bak
ls -lh /tmp/nginx.conf.bak

# 4. 精准查看容器配置与状态（--format 超级好用！）
docker inspect --format '{{.State.Status}} | ExitCode={{.State.ExitCode}} | IP={{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' dbg-web

# 5. 一秒看实时 CPU / 内存占用快照（加 --no-stream 不刷屏）
docker stats --no-stream dbg-web

# 清理演示容器
docker rm -f dbg-web
```

#### 新手最容易踩的坑
1. **用 `docker attach` 进去看，出来顺手 `exit` 把容器关掉了！** `attach` 会直接连上容器的 1 号主进程。日常排查请永远用 **`docker exec -it 容器名 sh`（或 `bash`）**，用完 `exit` 绝对不影响容器继续跑。
2. **对 `alpine` 镜像敲 `docker exec -it xxx bash` 报错 `executable file not found`**：精简的 Alpine 默认只带 `sh`，把 `bash` 换成 `sh` 就行。
3. **对着秒退的容器疯狂 `docker exec`**：已停止（Exited）的容器是进不去的！必须先看 `docker logs` 查为什么退。

#### 小练习与思考
1. 故意制造一次“端口冲突”报错：同时启动两个容器都绑定 `-p 8099:80`，读一遍 Docker 打印的完整英文报错，再换个端口修复并清理掉它们。
2. 用 `docker run --name bad-app ubuntu:26.04 sleep 1` 运行完后，用 `docker inspect --format '{{.State.ExitCode}}' bad-app` 查它的退出码，再想想它为什么显示 `Exited (0)` 而不是 `Up`？（完事记得 `docker rm bad-app`。）

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 第二个容器会报类似 `Bind for 0.0.0.0:8099 failed: port is already allocated`，只需把第二个改成 `-p 8100:80` 即可同时运行。
2. 退出码是 `0`（正常结束）。因为 `sleep 1` 只睡 1 秒就执行完了，容器里没有其他前台进程，所以自然正常退出了！

</details>
