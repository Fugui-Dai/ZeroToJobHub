# 【任务 T8 专属对标】《9 Database》有道云笔记深度拆解、纠偏与对标分析（2 目录 · 7 篇 · 70 图）

> **来源参考**：用户分享的有道云公开笔记本 `9 Database`（`https://share.note.youdao.com/s/3w51boyy`，共 **2 个目录、7 篇 MySQL/SQL 笔记、70 张图示/截图、117,193 字符**，篇均 **10 张图**，完整覆盖安装与客户端 → 数据类型字节表 → DDL/DML/DQL/DCL/三范式 → 六大约束 → 多表连接与子查询 → 单/多行函数 → 事务 ACID/隔离级别/存储引擎/视图/B+Tree 索引与失效场景）  
> **安全与隐私核查**：**未发现**真实个人账号密码/QQ/邮箱/手机号泄露；但需规避 **Softonic 捆绑下载站**、**DataGrip 激活绕过技巧**、以及 **命令行明文密码 `-p123456` / 空密码初始化** 风险。  
> **制定日期**：2026-12-30  
> **配套主控总单**：[DEEPSEEK_TEXTBOOK_AUTOLOOP_MASTER_ORDER_2026-12-30.md](./DEEPSEEK_TEXTBOOK_AUTOLOOP_MASTER_ORDER_2026-12-30.md)

---

## 一、笔记本全量盘点（`2` 目录 · `7` 篇 · `70` 图）

| 序号 | 笔记标题 | 图数 | 核心覆盖 |
| :---: | :--- | :---: | :--- |
| 1 | `1 MySQL安装和卸载.note` | 37 | RDBMS/DB/DBMS/SQL 定义、ZIP 与 MSI 双路径安装、环境变量、服务启停、登录与基础 CRUD、注释、`source` 导入、Navicat/SQLyog/DataGrip 图形客户端 |
| 2 | `2 MySQL数据类型 .note` | 8 | 整数（`TINYINT`–`BIGINT`）、浮点与定点（`FLOAT`/`DOUBLE`/`DECIMAL`）、字符串与二进制（`CHAR`/`VARCHAR`/`TEXT`/`BLOB`）、日期时间（`DATE`/`TIME`/`YEAR`/`DATETIME`/`TIMESTAMP`）4 大完整字节/范围表 |
| 3 | `3 SQL语句分类.note` | 5 | SQL 规则与大小写规范、DDL、DML、DQL（查询/NULL/运算/排序/条件/聚合/分组/分页/执行顺序）、DCL 用户权限、`source` 导入、数据库设计三范式与反范式权衡 |
| 4 | `4 约束constraint.note` | 1 | 六大约束（`NOT NULL`/`UNIQUE`/`PRIMARY KEY`/`DEFAULT`/`FOREIGN KEY`/`CHECK`）、列级 vs 表级约束、自然主键 vs 业务主键、自增、外键级联行为 |
| 5 | `5 多表查询.note` | 3 | 一对多/多对多/一对一、笛卡尔积、内连接/左外/右外/自连接/全外/交叉连接、`UNION`/`UNION ALL`、标量/列/行/表四类子查询、SQL92 vs SQL99 |
| 6 | `6 数据处理函数.note` | 0 | 单行函数（字符串/数值/日期/流程控制 `IF`/`IFNULL`/`CASE WHEN`）与多行聚合函数、`GROUP BY` 字段规则 |
| 7 | `7 事务、存储引擎、视图.note` | 16 | 事务 ACID、自动/手动提交、三大并发问题（脏读/不可重复读/幻读）、四大隔离级别、InnoDB/MyISAM/MEMORY 存储引擎对比、视图、B+Tree/Hash/R-Tree/Full-Text 索引、`EXPLAIN` 与 5 大索引失效现场 |
| **合计** | **7 篇完整笔记** | **70** | **篇均 10 张图，零基础图文教学节奏、三范式反范式取舍与索引失效实测非常扎实** |

---

## 二、值得全站数据库课重点借鉴的 5 大亮点

1. **极高的图文实操密度（篇均 10 图）**：安装与客户端连接（37 图）、事务/存储引擎/索引实测（16 图）、数据类型 4 大范围对照表（8 图），零基础照做就能跑通。
2. **「教室隔墙」比喻事务隔离级别**：用“A 教室和 B 教室之间的一道墙，墙越厚隔离越高、越安全、并发性能越差”讲隔离级别，通俗到位。
3. **三范式 + 工程反范式辩证思维**：明确指出三范式是理论基线，但实战中为了减少多表 `JOIN` 成本与复杂度，允许有意识地“拿适度冗余换查询速度”。
4. **DQL 书写顺序 vs 执行顺序意识**：明确拆解 `FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY`（站内需补齐 `JOIN/ON`、`DISTINCT` 与 `LIMIT`）。
5. **用 `EXPLAIN` 实测 5 大索引失效现场**：结合具体 SQL 演示前导 `%`、`OR`、最左前缀失效、索引列做运算、索引列套函数。

---

## 三、逐篇深度纠偏与现代化清单（共揪出 **42 处 SQL 语法错、MySQL 8.0/8.4 失效命令、概念颠倒与笔误**，DeepSeek 施工时严禁照搬！）

### 1. 安装、安全与客户端纠偏（第 1 篇）
- **🚫 规避高风险下载站与绕过激活**：
  - `SQLyog` 链接指向 **`softonic.com`**（第三方捆绑广告高风险站）→ 严禁收录！推荐官方开源免费 **DBeaver Community** / **MySQL Workbench** / 正版 **DataGrip**（删除 DataGrip 激活绕过说明）。
- **密码与初始化安全红线**：
  - `mysqld --initialize-insecure` 会创建**空密码 root**，务必强调初始化后立即设置强密码；
  - 命令行明文写 `mysql -uroot -p<你的密码>` / `-p123456` 会留存在命令历史与进程列表中，规范写法是 **`mysql -u root -p`** 交互输入密码。
- **CLI 命令与注释 4 处语法错误**：
  - `select databases()` → **`SELECT DATABASE();`**（单数！）；
  - `varcha(20)` → **`VARCHAR(20)`**；`whrer id=1` → **`WHERE id = 1`**；
  - **`-- ` 注释规则写反了**：原笔记写 `(前面有空格)` → MySQL 单行注释要求 `--` **后面**必须跟至少一个空格或控制字符（`-- 注释内容`）！
  - 纠正 `Navicat Perminum` → `Navicat Premium`、`mis格式` → `.msi`、`EXceute` → `Execute`、`社区办` → `社区版`。

### 2. 数据类型表重大纠偏（第 2 篇）
- **⚠️ `DECIMAL(M, D)` 字节与范围全错**：
  - 表中拼错成 `DECIM(M,D)`，且存储大小写 `M+2`、范围照抄了 `DOUBLE`（`-1.79E+308`）→ **完全错误！** MySQL 5.0+ 中 `DECIMAL` 按压缩二进制存储（**每 9 位十进制占 4 字节**，最大 `M=65, D=30`），绝对不是 `DOUBLE` 范围！并强调**金额/账务一律用 `DECIMAL`，禁用 `FLOAT`/`DOUBLE`**。
- **⚠️ `CHAR`/`VARCHAR` 单位与行上限误区**：
  - `CHAR(M)` 最大是 `255` **字符**而非字节；`VARCHAR` 的 `65,535` 字节是**整行所有列共享上限**（在 `utf8mb4` 下单列上限约 16,383 字符，不是 65,535 个汉字）。
- **⚠️ `TINYBLOB` 描述错误**：写成“短文本字符串” → `BLOB` 全称 Binary Large Object（**二进制字节数据**，不带字符集/排序规则），且生产严禁把大图/视频塞进 `LONGBLOB`（应存对象存储 OSS/S3，表里存 URL）。
- **⚠️ `DATETIME` 字节数已过时**：自 **MySQL 5.6.4+** 起，`DATETIME` 仅占 **`5 字节`**（加 0–3 字节小数秒），不是老版本的 8 字节！另补充现代 **`JSON` 原生类型**，并说明 MySQL 8.0.17+ 已废弃 `INT(11)` 显示宽度（它从不限制存储范围！）。

### 3. SQL 分类、DQL/DCL 与 MySQL 8.0+ 语法纠偏（第 3 篇）
- **分类概念纠偏**：
  - `DQL` 英文全称错写成 `Structure Query Language` → 应为 **`Data Query Language`**；
  - `COMMIT` / `ROLLBACK` / `SAVEPOINT` 属于 **`TCL`（Transaction Control Language 事务控制语言）**，不属于 `DCL`。
- **⚠️ 9 处致命 SQL 语法/逻辑错误**：
  1. `select '列名1', 列名2 from 表名;` → 加单引号查出来的是**固定字符串常量 `'列名1'`**，绝不是列名！MySQL 转义关键字标识符用**反引号 `` `name` ``**；
  2. **别名引号跨库规范写反**：原笔记称“双引号在 Oracle 用不了，单引号是标准” → **完全相反！** ANSI SQL / Oracle / PostgreSQL 中**双引号 `"别名"` 才是标识符/别名标准**，单引号 `'别名'` 在 Oracle/PostgreSQL 会直接报错！
  3. `CREATE TABLE (...)[commit 表注释];` → **`COMMENT='表注释'`**（非 `commit`），字段注释 `COMMENT '注释'` 也须加单引号；
  4. `alter 表名 add ...` → 漏了 `TABLE`（**`ALTER TABLE 表名 ADD ...`**）；
  5. `select 工资(ifnull(工资,0))` → 语法错（应为 `SELECT IFNULL(工资, 0)`）；`select 列名1x10` → 乘号是 **`*`** 非字母 `x`；
  6. **`where id>=1 or id<=3` 逻辑恒真 Bug！** 原注释想查 `id` 为 `1/2/3`，但 `>=1 OR <=3` 对所有非空整数永远成立！应写 `id = 1 OR id = 2 OR id = 3` 或 `id IN (1, 2, 3)`；
  7. **`LIMIT 32, 2` / `LIMIT 2 OFFSET 32` 行号偏移错 1 位**：索引从 0 开始，`OFFSET 32` 跳过前 32 行，返回的是**第 33 和第 34 条**（查第 32、33 条应写 `LIMIT 2 OFFSET 31`）！且 `LIMIT ... OFFSET ...` 并非 MySQL 8.0 新特性；
  8. **日期格式与函数名错**：`%h` 是 12 小时制，24 小时制长日期必须是 **`%H`**（`%Y-%m-%d %H:%i:%s`）；`new()` → **`NOW()`**；`date_fromat` → **`DATE_FORMAT`**；`conut(*)`（3 处！）→ **`COUNT(*)`**；求平均年龄误用了 `count(age)`（应为 **`AVG(age)`**）；
  9. **MySQL 8.0+ 已彻底移除 `GRANT ... IDENTIFIED BY ...`！** 在 MySQL 8.0/8.4 中必须先 `CREATE USER`，再单独执行 `GRANT`；同时 `mysql_native_password` 在 8.0 已废弃、8.4 默认禁用（默认认证插件为 **`caching_sha2_password`**）。
- **补全完整 DQL 执行顺序**：`FROM → JOIN / ON → WHERE → GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY → LIMIT`。

### 4. 约束与多表查询纠偏（第 4–5 篇）
- **约束 4 处纠偏**：
  - `NOT NULL + UNIQUE` 不会在逻辑上自动变成 `PRIMARY KEY` 约束（InnoDB 仅在缺显式主键时临时将其作为聚簇索引）；
  - `CHECK (age > 0 && age <= 120)` 应改用标准 SQL **`AND`**（`&&` 在 MySQL 8.0.17+ 已废弃）；
  - `on update cascade no delete cascade` → **`ON DELETE CASCADE`**，且 `references 主表名(子表字段名)` 应为 **`主表字段名`**；提醒 InnoDB **不支持 `SET DEFAULT`**；纠正重复列名、`foreign kye`、`复核主键`/`符合组件`、`字表`。
- **多表查询 6 处必错纠偏**：
  - **⚠️ MySQL 不支持 `FULL OUTER JOIN`！** 在 MySQL 中执行 `full outer join` 直接报语法错（PostgreSQL / Oracle 支持；MySQL 需用 `LEFT JOIN ... UNION RIGHT JOIN ...` 模拟）；且全外连接结果包含**左独有 + 交集 + 右独有**（原笔记漏了交集）；
  - 纠正多处拼写/语法错：`left outer jion`、`left right jion`（应 `RIGHT JOIN`）、`on where 条件`、`form`→`FROM`、`between n.idbetween`、`where ='张无忌'`（缺列名）、`from emp name='...'`（缺 `WHERE`）、`group by jon`；
  - 梳理清 **`UNION`（去重）vs `UNION ALL`（不去重、不排序、性能远高于 `UNION`）**（原笔记两句前后矛盾）；
  - 补充 **`NOT IN` 遇 `NULL` 返回空集**的经典生产坑（优先用 `NOT EXISTS`）；`FROM` 子查询是**派生表（表子查询）**而非列子查询。

### 5. 数据处理函数 8 处必崩纠偏（第 6 篇）
1. `trim('a', 'aaaaaaaabacdaaaaa')` 报语法错 → 必须写 **`TRIM('a' FROM 'aaaaaaaabacdaaaaa')`**；
2. `format(sal, '$999,999')` 混用了 Oracle `TO_CHAR` 写法 → MySQL 是 **`FORMAT(sal, 2)`**；
3. **`count(1)` 注释严重错误**！`COUNT(*)` 与 `COUNT(1)` **都会统计含 `NULL` 的所有行**，只有 **`COUNT(列名)`** 才会忽略该列的 `NULL`；
4. **`GROUP BY ... ORDER BY ... HAVING ...` 子句顺序颠倒直接报错** → 必须是 **`GROUP BY → HAVING → ORDER BY`**；
5. `select new()` / `date_add(new(), ...)` → **`NOW()`**；
6. `sr_to_date(...)` → **`STR_TO_DATE(...)`**；
7. **`date_formate('%m-%d-%Y', '9-13-1999')` 错两处**：函数名是 **`DATE_FORMAT`**，且参数顺序是 **`DATE_FORMAT(date, format)`**（日期在前、格式在后！）；
8. `datadiff(...)` → **`DATEDIFF(...)`**；另纠正 `fromat`、`tirm`、`form student`。

### 6. 事务、存储引擎、视图与索引纠偏（第 7 篇）
- **⚠️ 重大字母颠倒（`CRUD`）**：原笔记把 `R: Retrieve` 写成了“删”、把 `D: Delete` 写成了“查” → 必须纠正：**`C = Create（增）、R = Retrieve（查）、U = Update（改）、D = Delete（删）`**！
- **⚠️ MySQL 8.0+ 已删除 `@@tx_isolation`**：`SELECT @@tx_isolation` 在 MySQL 8.0 直接报错 → 必须改用 **`SELECT @@transaction_isolation;`**！另纠正 `set global trasaction` → **`TRANSACTION`**。
- **InnoDB 原理与文件扩展名纠偏**：
  - 独立表空间扩展名是 **`.ibd`**（不是 `.iba`！）；MySQL 8.0 已移除 `.frm` 文件（元数据内嵌至事务数据字典与 `.ibd` SDI）；
  - InnoDB 并非“效率不高/不能压缩/不能只读”，现代 InnoDB 在并发下全面领先 MyISAM，支持行压缩与只读表空间；
  - **R-Tree 空间索引**自 MySQL 5.7+ 起 **InnoDB 同样支持**（不再“只支持 MyISAM”）；
  - 准确解释 InnoDB `REPEATABLE READ`：快照读靠 **MVCC**，当前读靠 **Next-Key Lock（行锁 + 间隙锁）**大幅避免幻读。
- **视图与索引补充**：说明多表 `JOIN` / 聚合视图不可随意 `INSERT`/`UPDATE`；在 5 大索引失效外补齐 **#6 隐式类型转换失效**（如 `VARCHAR` 列传数字）、**覆盖索引**与 **MySQL 8.0 函数索引**；全篇批量纠正 `事物`→`事务`、`不可重复度`→`不可重复读`、`forgeign key`。

---

## 四、仓库关联课程映射（严格守护 3 门数据库只读镜像！）

| 课程 slug | 现课数 | 镜像状态 | 归属任务与施工重点 |
| :--- | :---: | :---: | :--- |
| **`sql-zero-to-pro`** | 24（建议扩至 **28–30 课**） | **原生可改**（保留 `01-sql-joins-venn.webp`、`02-sql-execution-order.webp` 与 `sql_join_viz.html`！） | **提级为【任务 T8｜Batch 0H 数据库核心标杆】**：彻底清除旧模板灌水块！全量吸收《9 Database》7 篇精华并落地全部 **42 处纠偏**：DB/DBMS/RDBMS/SQL 脉络、安全安装与 DBeaver/CLI 规范、4 大数据类型字节与选型表（纠偏 `DECIMAL`/`DATETIME` 5 字节/`JSON`/`CHAR` vs `VARCHAR`）、DDL/DML/DQL/DCL/TCL 五分类、完整 DQL 执行顺序框图、六大约束与三范式/反范式权衡、多表连接（**明确 MySQL 无 `FULL OUTER JOIN`**）与 `NOT IN`+`NULL` 陷阱、单/多行函数（纠偏 `COUNT(*)`/`COUNT(1)`/`COUNT(col)`、`TRIM(... FROM ...)`、`DATEDIFF`/`DATE_FORMAT`）、事务 ACID/隔离级别（教室隔墙类比 + **`@@transaction_isolation`** + MVCC/Next-Key Lock 框图）、InnoDB `.ibd` 存储引擎与视图边界、B+Tree 索引与 **6 大索引失效实战**、纠正 `CRUD` 含义。配 **≥ 10 张专属数据库框图**！ |
| **`oracle-database-course`** | 24 | **原生可改**（保留 3 张 WebP 图解与 `oracle_mysql_pg_diff.html`！） | **提级为【任务 T8｜Batch 0H 数据库标杆】**：强化 Oracle vs MySQL vs PostgreSQL 核心差异对照（双引号别名标准、`FULL OUTER JOIN` 原生支持、`TO_CHAR` vs `FORMAT`、默认 `READ COMMITTED` vs MySQL `REPEATABLE READ`、`Undo/Redo/MVCC` 框图）。 |
| **`sqlite-local-first-course`** | 22 | **原生可改**（保留 `01-wal-log-flow.webp` 与 `sqlite_pragma_lab.html`！） | **提级为【任务 T8｜Batch 0H 数据库标杆】**：对照《9 Database》强化类型亲和与 `STRICT` 表、`PRAGMA foreign_keys = ON` 外键开关、`WAL` 并发模型与索引执行计划框图。 |
| `mysql-zero-to-job` / `postgresql-course` / `redis-zero-to-job` | 42 / 70 / 68 | **🚫 `scratch` 只读镜像** | **绝对严禁修改！** 所有 MySQL/SQL 8.0/8.4 纠偏与对比全部写入上述 3 门原生数据库标杆课及 `Batch 2` 原生迁移/NoSQL 课中。 |
