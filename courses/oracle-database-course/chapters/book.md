# Oracle 数据库零基础到企业级实战：23ai / 19c 与 PL/SQL

> **一分钟学习坐标**
> - **现行基线**：使用当前受支持 Oracle Database 与官方客户端；方言比较以各数据库官方 SQL 参考为准。
> - **主线范围**：方言边界 → Oracle 读一致性 → 全外连接
> - **边界提醒**：只在授权测试库执行 DDL 和恢复演练；生产变更前备份与审批，不暴露监听器和管理口令。

> **安全与授权提示**：学习一律获取官方免费版（Oracle Database Free），严禁下载破解版商业安装包。企业生产部署须严格遵守 Oracle 商业许可条款（按 CPU/核数计费，未经授权勿用于商业环境）。版本语法与容器标签以 [Oracle 官方文档](https://docs.oracle.com/en/database/oracle/oracle-database/) 最新说明为准。
>
> **跨课衔接**：先修基础 SQL 可参考 [《MySQL 零基础》](../mysql-zero-to-job/MySQL零基础到精通完整教程.html) 与 [《Linux 基础》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)。银行、保险、证券、电信、电网与大型制造 ERP 仍广泛运行 Oracle 核心库；掌握 Oracle 与 `PL/SQL` 是进入金融/政企后端与 DBA 赛道的核心竞争力。
>
> **主流开发工具 / IDE**：推荐使用 **Oracle SQL Developer**、**DataGrip**、**DBeaver** 或 **VS Code（安装 Oracle SQL Developer 扩展）**。避免使用系统记事本编写 SQL 与 PL/SQL 脚本。

---

## 第一部分：全景认知与免费环境搭建；核心 SQL 差异与易踩坑

### 第 1 课 Oracle 定位与版本演进（11g / 19c LTS / 23ai）

零基础导读：Oracle 数据库用多租户容器与可插拔数据库、事务和 Undo/Redo、PL/SQL 与恢复工具管理大型数据；SQL 方言有明显边界。它像分馆办公、每次改动都留痕的档案馆，总馆和分馆共享设施却各有门牌，任何修改都能回看并恢复，但不能把别馆目录当本地规则。迁移查询时要检查空字符串、日期和分页语法差异；

批处理用集合操作和绑定变量，执行计划与 Undo 增长一起观察，定期演练恢复。Oracle 在空字符串、分页、函数和锁行为上不等于 MySQL；RMAN 有备份文件也不代表能恢复到指定时刻，恢复演练和目标日志缺一不可。

#### 1. Oracle 定位：概念来路与适用边界

##### 1.1 Oracle 定位：版本与演进

**Oracle Database** 由 Oracle 公司在 1979 年发布，长期用于金融、电信与企业核心系统。

19c LTS（2019）是当前存量系统常见长期支持版本，23ai（2023/2024）引入 AI 向量与更多自治能力。

Oracle 的“数据库”常指实例 + 数据文件，

##### 1.2 Oracle 定位：运行机制与判断

而多租户架构把它拆成 **CDB**（容器数据库）与 **PDB**（可插拔数据库）。

| 时间 | 版本 | 变化 |
| :--- | :--- | :--- |
| 1992–2001 | Oracle 7 / 8i / 9i | PL/SQL、Java 与企业管理能力扩展 |
| 2019 | 19c LTS | 长期支持，多租户与自动化成熟 |
| 2023–2024 | 23ai | 向量检索、JSON 与 AI 工作负载进入内核 |

##### 1.3 Oracle 定位：对比与取舍

与 MySQL 相比，Oracle 的优化器、PL/SQL、RAC 与分区能力更适合大型企业，但许可与运维成本高；与 PostgreSQL 相比，Oracle 更容易遇到 `'' = NULL` 等方言差异。

迁移时不要假设 SQL 总可原样搬运。

#### 2. 一条可核对的分页查询

```sql
SELECT id, amount_cents
FROM orders
WHERE customer_id = :customer_id
ORDER BY created_at DESC
OFFSET :offset ROWS FETCH NEXT :size ROWS ONLY;
```

先确认 `created_at` 有索引，再用 `DBMS_XPLAN.DISPLAY_CURSOR` 查看执行计划；Oracle 中空字符串 `''` 等价于 `NULL`，写 `WHERE name = ''` 不会返回“空名字”的记录。

#### 3. 常见 Oracle 故障

- **`ORA-00942: table or view does not exist`**：先查用户/Schema 与同义词，双引号会保留大小写；未加引号的标识符默认转大写。
- **`ORA-00001: unique constraint violated`**：定位具体约束名与重复键；用 `MERGE` 或先查后插时也要考虑并发，最终依赖唯一约束。
- **日期与字符集错误**：不要依赖会话 `NLS_DATE_FORMAT`，用 `TIMESTAMP` 与显式 `TO_TIMESTAMP`/`AT TIME ZONE`，迁移时核对字符集。

#### 4. 11g / 19c LTS / 23ai 核心差异表

| 版本 | 状态与定位 | 典型场景 | 关键语法差异 |
| :--- | :--- | :--- | :--- |
| `11g` | 遗留维护版（不再推荐新项目） | 老旧金融/ERP 维护 | 无 `IDENTITY`、无 `FETCH FIRST`、无多租户 CDB/PDB |
| `19c`（LTS） | 长期支持生产主力 | 银行核心、政企、电信生产 | 支持 `PDB`、`IDENTITY`、`FETCH FIRST` |
| `23ai` | 新一代（提供免费版 `Free`） | 学习实验与现代化新项目 | JSON Duality Views、AI Vector Search、免 `FROM dual` |

> **关于脚本工程目录树**：入门先在单份 SQL 文件里练熟查询与建表；完整 `oracle-app-db/` 工程目录树已移到 **第 12 课《综合实战验证清单》**。


### 第 2 课 多租户容器架构：CDB$ROOT vs PDB

#### 1. 多租户容器架构：常见误判与修正办法

Oracle 12c 起采用 **Multitenant 多租户架构**：

```text
+-------------------------------------------------------+
|              CDB (Container Database)                 |
|  +-------------------------------------------------+  |
|  | CDB$ROOT (根容器 / 物业总部：仅存系统元数据)       |  |
|  +-------------------------------------------------+  |
|  | PDB$SEED (只读模板)  | FREEPDB1 (业务房间 A)      |  |
|  |                      |   ├─ APP_USER Schema      |  |
|  |                      |   └─ APP_DATA Tablespace  |  |
|  +-------------------------------------------------+  |
+-------------------------------------------------------+
```

- **`CDB$ROOT`**：相当于写字楼物业总部，仅存放公共元数据与全局管理对象，**不在此建业务表**。
- **`PDB`（如 `FREEPDB1` / `ORCLPDB1`）**：相当于独立业务房间，业务用户、表空间与数据文件均位于 PDB 内。

```sql
-- 每次连接后第一步：核验当前容器
SHOW CON_NAME;

-- 若显示 CDB$ROOT，立即切入业务 PDB
ALTER SESSION SET CONTAINER = FREEPDB1;
```

**错误写法 vs 正确写法**：

- ✗ 直接用 `SYS AS SYSDBA` 连入 `CDB$ROOT` 创建业务表。
- ✓ 切换至 `FREEPDB1` → 创建独立业务表空间 → 创建普通业务用户并仅授予最小权限（`CREATE SESSION`、`CREATE TABLE`、`CREATE VIEW`、`CREATE SEQUENCE`、`CREATE PROCEDURE` 与表空间配额）。

**最动手任务**：登录后执行 `SHOW CON_NAME;` 并列出当前可见的 PDB（`SHOW PDBS;`）。

---

#### 2. Oracle vs MySQL vs PostgreSQL 差异对照器

从 MySQL / PostgreSQL 切换至 Oracle 时，空字符串语义、分页、日期类型与命名大小写均存在实质差异。使用下方交互工具逐项对照：

使用下方交互工具逐项对照：

<!-- WIDGET:oracle_mysql_pg_diff -->

**最动手任务**：在对照器中记录至少 3 项容易引发跨库移植 Bug 的语法差异（`''` 与 `NULL`、`DATE` 含时分秒、大小写折叠）。

---


### 第 3 课 空字符串 '' 等价于 NULL

#### 1. Oracle 数据库零基础到企业级实（第 3 课）：操作顺序与验收点

在 MySQL / PostgreSQL / SQLite 中，`''`（空字符串）和 `NULL`（未知缺失值）是两个不同概念；而在 Oracle 中，**`''` 直接等价于 `NULL`**。

| 表达式 | MySQL / PG / SQLite | Oracle |
| :--- | :--- | :--- |
| `'' IS NULL` | `FALSE` (0) | **`TRUE`** |
| `WHERE col = ''` | 命中空串行 | **恒为 0 行**（`NULL = NULL` 为 `UNKNOWN`） |
| `LENGTH('')` | `0` | **`NULL`** |
| `COUNT(col)`（含 `''`） | 计入 `''` 行 | **忽略** |
| `'abc' || NULL` | PG/SQLite 返回 `NULL` | 返回 **`'abc'`** |

**错误写法 vs 正确写法**：

```sql
-- ✗ 错误：查空备注永远返回 0 行
SELECT id, remark FROM t_order WHERE remark = '';

-- ✓ 正确：使用 IS NULL 与 NVL / COALESCE
SELECT id, NVL(remark, '无备注') AS remark
FROM t_order
WHERE remark IS NULL;

-- ✗ 错误：NOT IN 子查询中只要含 1 个 NULL，外层结果恒为空
SELECT id FROM users WHERE id NOT IN (SELECT user_id FROM blacklist);

-- ✓ 正确：使用 NOT EXISTS 或排除 NULL
SELECT u.id FROM users u
WHERE NOT EXISTS (SELECT 1 FROM blacklist b WHERE b.user_id = u.id);
```

**最动手任务**：

- 验证 `SELECT CASE WHEN '' IS NULL THEN 'NULL' ELSE 'STR' END FROM dual;`（23ai 起可省略 `FROM dual`）。

---

#### 2. 数据类型选型：NUMBER、VARCHAR2、DATE、TIMESTAMP、CLOB

| 数据类型 | 存储与精度 | 常见误区与推荐规范 |
| :--- | :--- | :--- |
| `NUMBER(12, 2)` | 定点十进制，无浮点误差 | **金额必须使用 `NUMBER(p, s)`**，禁止 `BINARY_FLOAT` / `BINARY_DOUBLE` |
| `VARCHAR2(50 CHAR)` | 可变长字符串（按字符计） | 避免裸写 `VARCHAR2(50)`（默认按字节，UTF-8 下中文占 3 字节易报 `ORA-12899`） |
| `DATE` | 日期 + **时分秒**（精度 1 秒） | 非纯日期！不可用 `= DATE '2026-12-26'` 查整天 |
| `TIMESTAMP(6)` | 含小数秒（微秒级） | 适合流水审计与高并发事件时间 |
| `CLOB` / `BLOB` | 大文本 / 二进制对象 | 不可直接参与常规等值比较与普通 B-Tree 索引 |

**`DATE` 整天查询错误写法 vs 正确写法**：

```sql
-- ✗ 错误 1：仅匹配 2026-12-26 00:00:00 那 1 秒
SELECT * FROM orders WHERE created_at = DATE '2026-12-26';

-- ✗ 错误 2：函数包裹索引列，导致 B-Tree 索引失效引发全表扫描
SELECT * FROM orders WHERE TRUNC(created_at) = DATE '2026-12-26';

-- ✓ 正确：左闭右开区间，既查全天又走 created_at 索引
SELECT id, order_no, amount
FROM orders
WHERE created_at >= DATE '2026-12-26'
  AND created_at <  DATE '2026-12-27';
```

**最动手任务**：检查一张订单表 DDL，将 `amount BINARY_DOUBLE` 与 `name VARCHAR2(20)` 修正为规范类型。

---

### 第 4 课 Schema = User 与双引号大小写问题

#### 1. Schema = User：概念来路与适用边界

在 Oracle 中，`User` 与 `Schema` 一一对应：

创建用户 `app_user` 即同时拥有名为 `APP_USER` 的专属 Schema。

未加双引号的对象名（表名、列名）统一折叠为全大写，查询时不区分大小写。

**错误写法 vs 正确写法**：

```sql
-- ✗ 错误：建表加双引号强制固定大小写，后续所有 SQL 均需加双引号且区分大小写
CREATE TABLE "userInfo" ("userId" NUMBER, "userName" VARCHAR2(50 CHAR));
SELECT userName FROM userInfo;   -- 报错 ORA-00942

-- ✓ 正确：一律不加双引号，采用下划线命名
CREATE TABLE user_info (
  user_id   NUMBER PRIMARY KEY,
  user_name VARCHAR2(50 CHAR) NOT NULL
);
SELECT user_name FROM user_info;
```

**最动手任务**：说明在 Oracle 中 `SELECT * FROM APP_USER.user_info` 与

`SELECT * FROM app_user.USER_INFO`

为何等价。

---

#### 2. 序列（Sequence）、IDENTITY 与 MERGE INTO

12c+ 新表主键推荐直接声明 `GENERATED BY DEFAULT AS IDENTITY`；老系统（11g）使用 `SEQUENCE` + `seq.NEXTVAL`。

```sql
CREATE TABLE t_customer (
  id         NUMBER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
  cust_code  VARCHAR2(32 CHAR) NOT NULL UNIQUE,
  cust_name  VARCHAR2(100 CHAR) NOT NULL,
  updated_at DATE DEFAULT SYSDATE NOT NULL
);

-- 原子 UPSERT（存在则更新、不存在则插入），优于先 SELECT 再决定 INSERT/UPDATE
MERGE INTO t_customer t
USING (
  SELECT :code AS cust_code, :name AS cust_name FROM dual
) s
ON (t.cust_code = s.cust_code)
WHEN MATCHED THEN
  UPDATE SET t.cust_name = s.cust_name, t.updated_at = SYSDATE
WHEN NOT MATCHED THEN
  INSERT (cust_code, cust_name, updated_at)
  VALUES (s.cust_code, s.cust_name, SYSDATE);
```

**注意**：序列号（`Sequence` / `IDENTITY`）在事务回滚或实例重启时允许跳号（缓存 `CACHE20` 丢弃），仅保证唯一性，不保证绝对连续无空洞。

**最动手任务**：编写一条把临时表 `stg_customer` 批量合并进 `t_customer` 的 `MERGE INTO` 语句。

---

### 第 5 课 窗口函数与层次查询（`CONNECT BY` vs `WITH RECURSIVE`）

```sql
-- 1. 窗口函数：按部门算薪资排名与上行差值
SELECT
  dept_id, emp_name, salary,
  ROW_NUMBER() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rn,
  DENSE_RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS drk,
  LAG(salary)  OVER (PARTITION BY dept_id ORDER BY salary DESC) AS prev_salary
FROM employees;

-- 2. Oracle 传统层次查询（政企老代码高频）
SELECT dept_id, dept_name, LEVEL
FROM dept
START WITH parent_id IS NULL
CONNECT BY PRIOR dept_id = parent_id;

-- 3. 跨数据库可移植标准写法（Recursive CTE）
WITH dept_tree (dept_id, dept_name, lvl) AS (
  SELECT dept_id, dept_name, 1 FROM dept WHERE parent_id IS NULL
  UNION ALL
  SELECT d.dept_id, d.dept_name, t.lvl + 1
  FROM dept d JOIN dept_tree t ON d.parent_id = t.dept_id
)
SELECT dept_id, dept_name, lvl FROM dept_tree;
```

**区分**：`ROW_NUMBER()`（1, 2, 3 唯一序号）、`RANK()`（1, 1, 3 并列跳号）、`DENSE_RANK()`（1, 1, 2 并列不跳号）。

**最动手任务**：将一段 `START WITH ... CONNECT BY` 改写为标准递归 CTE。

---

## 第二部分：Oracle 核心体系架构（面试重点）

### 第 6 课 实例（Instance）vs 数据库（Database）

```text
+-------------------------------------------------------------------+
|                     Instance (内存 + 后台进程)                      |
|  [ SGA 共享内存 ]                                 [ PGA 会话私有 ] |
|   ├─ Shared Pool (解析树/执行计划缓存)              ├─ Sort Area   |
|   ├─ Buffer Cache (热数据块缓存)                   └─ Hash Area   |
|   └─ Redo Log Buffer (日志缓冲)                                    |
|  [ 后台进程 ]: DBWn (写脏块) | LGWR (写Redo) | CKPT | PMON | SMON  |
+------------------------------▲------------------------------------+
                               │ 挂载/读写
+------------------------------v------------------------------------+
|                     Database (磁盘持久化文件)                       |
|   Data Files (*.dbf)  |  Control Files (*.ctl)  |  Redo Logs      |
+-------------------------------------------------------------------+
```

- **Instance（实例，动态运行态）**：SGA 共享内存 + PGA 会话私有内存 + 后台进程组。
- **Database（数据库，静态磁盘文件）**：数据文件 `.dbf`、控制文件 `.ctl`（记录结构与 SCN）、联机重做日志文件 `Redo Log`。单机通常是 1 实例对应 1 数据库，RAC 集群则是多实例共享一套数据库文件。

**最动手任务**：说明 `Shared Pool` 过小或硬解析过多为何会直接推高 CPU 并触发 `ORA-04031`。

---

#### 1. Database：核心要点与使用条件

#### 2. 表空间（`Tablespace`）与段/区/块四层结构

逻辑存储层次：`Tablespace（表空间） → Segment（段：表/索引） → Extent（区：连续块） → Data Block（数据块，常见 8 KB）`。

- **规范**：业务表与索引建立在独立业务表空间（如 `APP_DATA`、`APP_IDX`），禁止放入 `SYSTEM` / `SYSAUX` 系统表空间。
- **日常水位巡检 SQL**：

```sql
SELECT
  df.tablespace_name,
  ROUND(df.bytes / 1024 / 1024, 1) AS total_mb,
  ROUND((df.bytes - NVL(fs.free_bytes, 0)) / 1024 / 1024, 1) AS used_mb,
  ROUND((df.bytes - NVL(fs.free_bytes, 0)) * 100 / df.bytes, 1) AS used_pct
FROM (SELECT tablespace_name, SUM(bytes) AS bytes FROM dba_data_files GROUP BY tablespace_name) df
LEFT JOIN (SELECT tablespace_name, SUM(bytes) AS free_bytes FROM dba_free_space GROUP BY tablespace_name) fs
  ON df.tablespace_name = fs.tablespace_name
ORDER BY used_pct DESC;
```

**最动手任务**：说明告警 `ORA-01653: unable to extend table` 的直接原因及 2 种处置路径（扩展

数据文件上限

/

清理归档历史分区）。

---

#### 3. Undo、Redo 与 MVCC 一致性读

- **`Undo` 表空间**：保存修改前的旧镜像，承担**事务回滚（`ROLLBACK`）**与**MVCC 读一致性构造**，实现“读不阻塞写、写不阻塞读”。超大长查询读取期间若所需旧镜像被覆盖，报 **`ORA-01555: snapshot too old`**（解法：优化慢 SQL、调大 `UNDO_RETENTION` 与 Undo 容量）。
- **`Redo Log`（预写日志）**：提交事务时 `LGWR` 先顺序将变更记录落盘再返回 `COMMIT` 成功，保障断电崩溃后已提交事务不丢失。

**最动手任务**：用 2 句话区分 `Undo`（保障原子回滚与读旧快照）与 `Redo`（保障持久性与前滚恢复）。

---

### 第 7 课 事务、DDL 隐式提交与锁等待排查

#### 1. Oracle 数据库零基础到企业级实（第 7 课）：操作顺序与验收点

两大高频陷阱：

1. **默认不自动提交**：执行 `INSERT/UPDATE/DELETE` 后需显式 `COMMIT;`（否则关闭会话即自动回滚）。
2. **DDL 强制隐式提交**：执行 `CREATE` / `ALTER` / `DROP` / `TRUNCATE` 前后会强制把当前未提交的 DML 事务提交，无法再用 `ROLLBACK` 撤销。

线上发生锁等待卡顿时，先查阻塞源头会话再决策：

```sql
SELECT
  s.sid, s.serial#, s.username, s.status,
  s.blocking_session, s.event, s.seconds_in_wait, s.sql_id
FROM v$session s
WHERE s.blocking_session IS NOT NULL
   OR s.sid IN (SELECT blocking_session FROM v$session WHERE blocking_session IS NOT NULL);
```

**最动手任务**：解释为什么 `TRUNCATE TABLE` 不能回滚且释放空间比 `DELETE` 快。

---

#### 2. 归档模式（`ARCHIVELOG`）与闪回（`Flashback`）

- **`ARCHIVELOG` 模式**：生产库必须开启。联机 Redo 写满切换时由 `ARCn` 拷贝为归档日志，配合 RMAN 备份实现**任意时间点恢复（PITR）**。检查命令：`ARCHIVE LOG LIST;`。
- **`Flashback Query`（闪回查询）**：误改数据并提交后，只要 Undo 尚未覆盖，可秒级查看过去某时刻的快照：

```sql
-- 查询 短时前的订单快照
SELECT * FROM orders
AS OF TIMESTAMP (SYSTIMESTAMP - INTERVAL '10' MINUTE)
WHERE order_id = 1001;

-- 确认后按快照精准回补（避免直接覆盖他人正常新增数据）
UPDATE orders o
SET o.status = (
  SELECT old.status FROM orders AS OF TIMESTAMP (SYSTIMESTAMP - INTERVAL '10' MINUTE) old
  WHERE old.order_id = o.order_id
)
WHERE o.order_id = 1001;
```

**最动手任务**：对比 `Flashback`（依赖 Undo 保留窗口，适合快速误操作找回）与 `RMAN`（依赖物理备份+归档，适合硬盘损坏等灾难恢复）。

---

## 第三部分：`PL/SQL` 企业级编程通关

### 第 8 课 PL/SQL` 块骨架：`DECLARE / BEGIN / EXCEPTION / END;

#### 1. PL/SQL 块骨架：操作顺序与验收点

```sql
DECLARE
  v_user_id  t_users.id%TYPE := 1001;     -- 动态引用列类型，表结构变更免改代码
  v_name     t_users.name%TYPE;
  v_row      t_users%ROWTYPE;             -- 引用整行结构
BEGIN
  SELECT name INTO v_name FROM t_users WHERE id = v_user_id;
  DBMS_OUTPUT.PUT_LINE('User: ' || v_name);
EXCEPTION
  WHEN NO_DATA_FOUND THEN
    DBMS_OUTPUT.PUT_LINE('未找到用户 ID=' || v_user_id);
END;
/
```

**最动手任务**：解释使用 `col%TYPE` 相对硬编码 `VARCHAR2(30)` 的维护优势。

---

#### 2. 游标与批量处理（`BULK COLLECT` + `FORALL`）

逐行 `FOR ... LOOP UPDATE` 处理 100 万行会在 PL/SQL 引擎与 SQL 引擎之间发生

100 万次上下文切换，耗时极高。

改用 **`BULK COLLECT ... LIMIT` + `FORALL`** 可减少几个数量级的切换开销：

```sql
DECLARE
  CURSOR c_orders IS
    SELECT id FROM orders WHERE status = 'EXPIRED';
  TYPE t_id_tab IS TABLE OF orders.id%TYPE;
  v_ids t_id_tab;
BEGIN
  OPEN c_orders;
  LOOP
    FETCH c_orders BULK COLLECT INTO v_ids LIMIT 1000;  -- 必须加 LIMIT 防止撑爆 PGA
    EXIT WHEN v_ids.COUNT = 0;

    FORALL i IN 1 .. v_ids.COUNT
      UPDATE orders SET status = 'CLOSED', updated_at = SYSDATE
      WHERE id = v_ids(i);

    COMMIT;
  END LOOP;
  CLOSE c_orders;
END;
/
```

**最动手任务**：说明为何 `BULK COLLECT` 不能省略 `LIMIT 1000`。

---

### 第 9 课 存储过程、函数与包（`Package`）

#### 1. Package：操作顺序与验收点

工程规范通常用 **`Package`** 收口相关逻辑：

`.pks`（包规范：声明公开签名与常量）+ `.pkb`（包体：

隐藏实现细节；仅修改包体内部逻辑时，外部依赖方通常无需重编译）。

```sql
-- 1. 包规范 (pkg_account.pks)
CREATE OR REPLACE PACKAGE pkg_account AS
  PROCEDURE adjust_balance(p_user_id IN NUMBER, p_delta IN NUMBER);
END pkg_account;
/

-- 2. 包体 (pkg_account.pkb)
CREATE OR REPLACE PACKAGE BODY pkg_account AS
  PROCEDURE adjust_balance(p_user_id IN NUMBER, p_delta IN NUMBER) IS
  BEGIN
    UPDATE accounts
    SET balance = balance + p_delta, updated_at = SYSTIMESTAMP
    WHERE user_id = p_user_id AND balance + p_delta >= 0;

    IF SQL%ROWCOUNT = 0 THEN
      RAISE_APPLICATION_ERROR(-20001, '账户不存在或余额不足');
    END IF;
  END adjust_balance;
END pkg_account;
/
```

**最动手任务**：说明为何应避免在百万行查询的 `WHERE` 条件中调用内部含 SQL 查询的自定义 PL/SQL `Function`（每行触发一次递归查询）。

---

#### 2. 强制使用绑定变量（防 SQL 注入 + 防硬解析风暴）

高频拼接字面量 SQL（如 `'SELECT * FROM orders WHERE id = ' || id`）在

Oracle

中同时引发两类严重问题：

1. **SQL 注入**：攻击者可通过构造输入篡改 SQL 语义。
2. **硬解析风暴（Hard Parse Storm）**：每条不同字面量 SQL 被视为全新语句，反复解析执行计划并争用 `Shared Pool` 的 Library Cache Latch，导致 CPU 飙高全库雪崩。

**错误写法 vs 正确写法**：

```sql
-- ✗ 错误：拼接变量，引发硬解析风暴与注入漏洞
EXECUTE IMMEDIATE 'DELETE FROM orders WHERE order_no = ''' || p_no || '''';

-- ✓ 正确：绑定变量复用执行计划并隔离输入数据
EXECUTE IMMEDIATE 'DELETE FROM orders WHERE order_no = :1' USING p_no;
```

**最动手任务**：说明软解析与硬解析在 `v$sql` 视图中的表现差异（硬解析产生大量只有字面量不同的 SQL 文本条目）。

---

#### 3. 异常处理与慎用触发器

**错误写法 vs 正确写法**：

```sql
-- ✗ 错误：静默吞掉所有异常，数据不一致且无任何日志线索
EXCEPTION
  WHEN OTHERS THEN
    NULL;

-- ✓ 正确：回滚并记录错误上下文，然后继续上抛
EXCEPTION
  WHEN OTHERS THEN
    ROLLBACK;
    log_error(SQLCODE, DBMS_UTILITY.FORMAT_ERROR_BACKTRACE);
    RAISE;
```

**触发器使用约束**：核心业务扣款、发券与状态机流转留在清晰的服务层代码中；把隐蔽逻辑藏进表级触发器会增加排查难度、压测盲区以及未来跨库迁移成本。

**最动手任务**：说明 `DBMS_UTILITY.FORMAT_ERROR_BACKTRACE` 相比只记 `SQLERRM`

的排错优势（能打印出错具体行号）。

---

## 第四部分：性能调优、运维备份与应用连接

### 第 10 课 B-Tree / 位图索引与读懂执行计划

#### 1. B-Tree / 位图索引：操作顺序与验收点

```sql
-- 1. 查看预估执行计划
EXPLAIN PLAN FOR
SELECT id, order_no, amount FROM orders WHERE order_no = :no;
SELECT * FROM TABLE(DBMS_XPLAN.DISPLAY);

-- 2. 查看实际运行后的真实计划（重点对比 E-Rows 与 A-Rows 偏差）
SELECT * FROM TABLE(DBMS_XPLAN.DISPLAY_CURSOR(NULL, NULL, 'ALLSTATS LAST'));
```

- **关注操作**：`TABLE ACCESS FULL`（全表扫描：核查是否缺索引、列套函数或发生隐式类型转换）、`INDEX RANGE SCAN`（正常走索引范围扫描）、`INDEX UNIQUE SCAN`（唯一索引等值点查）。
- **索引类型选型**：高并发 OLTP 业务默认使用 **B-Tree 索引**；**位图索引（Bitmap Index）** 仅适用于低基数（如性别/地区码）且以只读/批量加载为主的数仓表，在高并发更新表上建位图索引会锁住大段行导致严重阻塞。

**最动手任务**：列举导致 `WHERE order_no = ...` 出现 `TABLE ACCESS FULL` 的 3 类常见原因（未建索引、传数字触发隐式 `TO_NUMBER`、列上套 `SUBSTR`/`TRIM` 函数）。

---

#### 2. 统计信息（`DBMS_STATS`）与表分区

数据规模暴增或大批量灌入数据后若执行计划劣化，先检查表的 `LAST_ANALYZED` 是否过期：

```sql
-- 刷新表及索引统计信息
BEGIN
  DBMS_STATS.GATHER_TABLE_STATS(
    ownname          => 'APP_USER',
    tabname          => 'ORDERS',
    estimate_percent => DBMS_STATS.AUTO_SAMPLE_SIZE,
    cascade          => TRUE
  );
END;
/

-- 亿级流水表按月 Range 分区（查询带 created_at 触发分区裁剪，归档直接 DROP PARTITION）
CREATE TABLE order_events (
  id         NUMBER PRIMARY KEY,
  created_at DATE NOT NULL,
  payload    VARCHAR2(400 CHAR)
)
PARTITION BY RANGE (created_at) INTERVAL (NUMTOYMINTERVAL(1, 'MONTH')) (
  PARTITION p_init VALUES LESS THAN (DATE '2026-01-01')
);
```

**最动手任务**：说明按月分区清理一年前日志用 `ALTER TABLE ... DROP PARTITION` 相比 `DELETE

` 的 IO 与 Undo 差异。

---

### 第 11 课 备份恢复：`RMAN`（物理）vs `Data Pump`（逻辑）

#### 1. 备份恢复：概念来路与适用边界

| 工具 | 备份类型 | 支持 PITR（任意秒恢复） | 典型用途 |
| :--- | :--- | :--- | :--- |
| **`Data Pump`（`expdp` / `impdp`）** | 逻辑导出 | 否 | 跨平台/跨版本迁移小表、导测试数据 |
| **`RMAN`（Recovery Manager）** | 物理块级 | 是（配合 `ARCHIVELOG`） | 生产核心库热全备/增量备与灾难恢复 |

```bash
# Oracle 数据库零基础到企业级实战：23ai / 19c 与 PL/SQL
expdp app_user/secret@FREEPDB1 tables=orders directory=DATA_PUMP_DIR dumpfile=orders.dmp

# Oracle 数据库零基础到企业级实战：23ai / 19c 与 PL/SQL
rman target / << 'EOF'
BACKUP DATABASE PLUS ARCHIVELOG;
EOF
```

高可用金融核心库通常叠加异地 **Data Guard** 备库。

**备份验收原则**：未经过独立环境真实恢复演练的备份，按未验证处理。

**最动手任务**：解释为什么仅每天做 `expdp` 无法满足核心账务库“恢复到崩溃前一秒”的 RPO 要求。

---

#### 2. 应用接入：Python python-oracledb 与 Java HikariCP

- **Python（`python-oracledb` Thin 纯 Python 模式，免装 Instant Client）**：

```python
import os
import oracledb

# Oracle 数据库零基础到企业级实战：23ai / 19c 与 PL/SQL
dsn = os.environ["ORACLE_DSN"]          # 例: 127.0.0.1:1521/FREEPDB1
with oracledb.connect(user=os.environ["ORACLE_USER"], password=os.environ["ORACLE_PWD"], dsn=dsn) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT id, order_no FROM orders WHERE order_no = :no", no="ORD20261226")
        row = cur.fetchone()
        print(row)
```

- **Java**： 使用 `ojdbc11` 驱动 + **`HikariCP`** 连接池（配置连接超时、`leakDetectionThreshold`），所有动态查询走 `PreparedStatement` 占位符 `?`。配套阅读 [《Spring Boot》](../springboot-zero-to-job/SpringBoot从零到求职完整教程.html) / [《Java SE 核心语言》](../java-core-se-course/Java_SE核心语言零基础到进阶_JDK21教程.html)。
- **Spring Boot**： 使用 `ojdbc11` 驱动 + **`HikariCP`** 连接池（配置连接超时、`leakDetectionThreshold`），所有动态查询走 `PreparedStatement` 占位符 `?`。配套阅读 [《Spring Boot》](../springboot-zero-to-job/SpringBoot从零到求职完整教程.html) / [《Java SE 核心语言》](../java-core-se-course/Java_SE核心语言零基础到进阶_JDK21教程.html)。

**最动手任务**：对比 Python `oracledb` 中绑定变量 `:no` 与字符串 f-string 拼接在安全与解析性能上

的差异。

---

### 第 12 课 综合实战验证清单（5 步闭环）

#### 附：核心 SQL 脚本工程目录树（`oracle-app-db/`）

```text
oracle-app-db/
├── schema/
│   ├── 001_tablespace_user.sql   # 业务表空间与最小权限用户（禁在 SYS 下建业务表）
│   ├── 002_tables.sql            # 建表 DDL（不加双引号，金额用 NUMBER(12,2)）
│   └── 003_indexes.sql           # B-Tree 索引与分区定义
├── packages/
│   ├── pkg_settlement.pks        # 包规范（对外接口契约）
│   └── pkg_settlement.pkb        # 包体（内部实现）
└── ops/
    ├── check_locks.sql           # 锁等待排查脚本
    └── check_tablespace.sql      # 表空间水位巡检
```

**最动手任务**：核查目标公司/岗位使用的 Oracle 版本（多数生产面试基于 `19c`）。

---

#### 6. 三端零成本搭建 Oracle Free（Win / macOS / Linux）

本地学习推荐使用官方 **`Oracle Database 23ai Free`** 容器镜像（Docker），配合官方 **SQL Developer** 或 VS Code 扩展连接：

```bash
# Oracle 数据库零基础到企业级实战：23ai / 19c 与 PL/SQL
# Oracle 数据库零基础到企业级实战：23ai / 19c 与 PL/SQL
docker run -d --name oracle-free \
  -p 127.0.0.1:1521:1521 \
  -e ORACLE_PWD="${ORACLE_PWD}" \
  container-registry.oracle.com/database/free:latest

# Oracle 数据库零基础到企业级实战：23ai / 19c 与 PL/SQL
docker logs -f oracle-free
```

**安全与环境检查**：

- 仅从 `oracle.com` 或 `container-registry.oracle.com` 官方通道获取免费镜像/安装包。
- 默认 `1521` 监听端口绑定 `127.0.0.1` 或受控内网，使用强密码并定期更换。

**最动手任务**：确认本机或 Docker 中的 Oracle 服务监听状态（`lsnrctl status` 或容器日志就绪）。

---



1. 连接实例后执行 `SHOW CON_NAME;`，确认已切换进 `FREEPDB1` 而非 `CDB$ROOT`。
2. 在独立业务表空间创建最小权限普通业务用户 `app_user`。
3. 建表 `orders(id IDENTITY, order_no VARCHAR2(32 CHAR) UNIQUE, amount NUMBER(12,2), remark VARCHAR2(100 CHAR), created_at DATE)`（无双引号）。
4. 插入样本数据，验证 `'' IS NULL`、左闭右开 `DATE` 范围查询与 `ORDER BY id DESC FETCH FIRST 10 ROWS ONLY` 分页。
5. 对比 `WHERE order_no = 1001`（数字隐式转换 → `TABLE ACCESS FULL`）与 `WHERE order_no = :no`（字符串绑定 → `INDEX UNIQUE/RANGE SCAN`）的 `DBMS_XPLAN` 输出。

#### 1. Oracle 数据库零基础到企业级实（第 12 课）：概念来路与适用边界

**做什么**：在练习 schema 中用整数“分”建订单与收款表，找出“已收款金额与订单应收不一致”的订单；版本以 Oracle 官方当前支持矩阵为准。

```bash
mkdir -p oracle-reconcile && cd oracle-reconcile
sqlplus -v
```

把下面 SQL 保存为 `reconcile.sql`，在**专用练习用户**中通过 `sqlplus user/password@localhost:1521/FREEPDB1 @reconcile.sql`

执行：

```sql
-- 金额使用 NUMBER 整数分，避免浮点累计误差污染对账结论
CREATE TABLE orders_demo (
  order_id       VARCHAR2(32) PRIMARY KEY,
  expected_cents NUMBER(14)   NOT NULL CHECK (expected_cents > 0)
);

-- 收款流水与订单一对多，后续按订单聚合再比较
CREATE TABLE payments_demo (
  payment_id  VARCHAR2(32) PRIMARY KEY,
  order_id    VARCHAR2(32) NOT NULL,
  paid_cents  NUMBER(14)   NOT NULL CHECK (paid_cents > 0),
  status      VARCHAR2(16) NOT NULL,
  CONSTRAINT fk_pay_order FOREIGN KEY (order_id)
    REFERENCES orders_demo(order_id)
);

INSERT INTO orders_demo VALUES ('ORD-1001', 12900);
INSERT INTO orders_demo VALUES ('ORD-1002', 8800);
INSERT INTO orders_demo VALUES ('ORD-1003', 5000);

INSERT INTO payments_demo VALUES ('PAY-1', 'ORD-1001', 12900, 'SUCCESS');
INSERT INTO payments_demo VALUES ('PAY-2', 'ORD-1002', 5000, 'SUCCESS');
INSERT INTO payments_demo VALUES ('PAY-3', 'ORD-1002', 3000, 'SUCCESS');
INSERT INTO payments_demo VALUES ('PAY-4', 'ORD-1003', 5000, 'REFUNDED');
COMMIT;

WITH settled AS (
  SELECT order_id, SUM(paid_cents) AS received_cents
  FROM payments_demo
  WHERE status = 'SUCCESS'
  GROUP BY order_id
)
SELECT o.order_id,
       o.expected_cents,
       NVL(s.received_cents, 0) AS received_cents,
       o.expected_cents - NVL(s.received_cents, 0) AS diff_cents,
       CASE
         WHEN o.expected_cents = NVL(s.received_cents, 0) THEN 'MATCH'
         ELSE 'REVIEW'
       END AS reconcile_status
FROM orders_demo o
LEFT JOIN settled s ON s.order_id = o.order_id
ORDER BY o.order_id;
```

预期输出：

```text
ORD-1001  12900  12900      0 MATCH
ORD-1002   8800   8000    800 REVIEW
ORD-1003   5000      0   5000 REVIEW
```

**故意改错看坑**：漏写 `WHERE status = 'SUCCESS'` 会把退款流水算作实收，`ORD-1003` 被误判为匹配。

原因是“发生过支付”不等于“资金已结算”；修法：按明确终态过滤，并在月结 SQL 中为状态口径加注释和回归样例。

#### 2. Lv2｜进阶升级（正规一线团队分层结构）

```text
finance-db/
├── db/
│   ├── tables/              # 主键、外键、金额 CHECK 约束
│   ├── indexes/             # 对账键与查询过滤列
│   └── grants/              # 按角色最小授权
├── sql/
│   ├── reconcile.sql        # 只读对账报表
│   └── merge_payments.sql   # 幂等 UPSERT
├── procedures/              # 审计与重跑入口
├── backup/                  # RMAN 策略与恢复验证
└── reports/                 # 脱敏差异证据
```

| 分层 | 职责 | 失败边界 |
| :--- | :--- | :--- |
| `db/tables/` + `db/indexes/` | 主键、外键、金额 CHECK 与对账键索引 | 缺约束或全表扫描的对账 SQL 不得上线 |
| `sql/merge_payments.sql` | 以 `payment_id` 唯一键做幂等 MERGE | 余额与记账不相符时回滚整批 |
| `db/grants/` | 按角色最小授权，区分只读与写入 | 业务账号不得拥有 DBA 或改任意表权限 |

`sql/merge_payments.sql` 用业务主键做幂等入库，重复执行不会重复记账：

```sql
-- 目标表以 payment_id 唯一约束，网络重试时 MERGE 仍保持单行事实
MERGE INTO payments_demo t
USING (
  SELECT 'PAY-3' AS payment_id,
         'ORD-1002' AS order_id,
         3000 AS paid_cents,
         'SUCCESS' AS status
  FROM dual
) s
ON (t.payment_id = s.payment_id)
WHEN MATCHED THEN
  UPDATE SET t.paid_cents = s.paid_cents,
             t.status = s.status
WHERE t.status <> 'SETTLED'
WHEN NOT MATCHED THEN
  INSERT (payment_id, order_id, paid_cents, status)
  VALUES (s.payment_id, s.order_id, s.paid_cents, s.status);

-- 校验同一支付单只存在一行，并可按订单重算终态金额
SELECT order_id, COUNT(*) AS payment_rows, SUM(paid_cents) AS paid_total
FROM payments_demo
WHERE status = 'SUCCESS'
GROUP BY order_id
ORDER BY order_id;
COMMIT;
```

预期输出包含 `ORD-1002` 的 `payment_rows=2`、`paid_total=8000`；再次执行后行数与金额不变。

#### 3. Lv3｜准上线加固清单（Production Readiness Gate）

- [ ] **配置隔离**：连接串、Wallet 目录和账号来自环境变量或安全配置，源码与日志不保存明文口令。
- [ ] **可观测**：对账任务输出 `request_id`、批次号、处理行数、差异金额与耗时，日志对姓名、证件号脱敏。
- [ ] **稳定性**：批量提交设大小上限，网络瞬断按幂等键重试；长查询设置资源组/超时，维护窗口外自动止损。
- [ ] **安全底线**：应用账号只授予必需表权限，禁用共享高权限账号；SQL 全部绑定变量，审计表记录操作人和变更原因。
- [ ] **备份恢复**：使用 RMAN 全量加归档日志，定期在隔离环境做时间点恢复验证；备份文件加密并异地保留。
- [ ] **交付回滚**：DDL 变更按“扩展→迁移→切换→收缩”分开发布，失败时保留旧列并支持应用回退。

**可测验收**： 重复执行幂等入库 10 次，记录行数与 `paid_total` 均不增长；从练习库制造一笔差异后，报表准确列出订单号、应收、实收和差额。

简历量化表述：设计 Oracle 对账与幂等入库链路，覆盖整单差额、退款过滤和重复提交场景，10 次重试保持 0 条重复流水。

---
