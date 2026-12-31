# Oracle 数据库零基础到企业级实战：23ai / 19c 与 PL/SQL（24 课 + 4 附录）

> **一分钟学习坐标**
> - **现行基线**：使用当前受支持 Oracle Database 与官方客户端；方言比较以各数据库官方 SQL 参考为准。
> - **主线范围**：方言边界 → Oracle 读一致性 → 全外连接
> - **完成证据**：
> - **边界提醒**：只在授权测试库执行 DDL 和恢复演练；生产变更前备份与审批，不暴露监听器和管理口令。

> **安全与授权提示**：学习一律获取官方免费版（Oracle Database Free），严禁下载破解版商业安装包。企业生产部署须严格遵守 Oracle 商业许可条款（按 CPU/核数计费，未经授权勿用于商业环境）。版本语法与容器标签以 [Oracle 官方文档](https://docs.oracle.com/en/database/oracle/oracle-database/) 最新说明为准。
>
> **跨课衔接**：先修基础 SQL 可参考 [《MySQL 零基础》](../mysql-zero-to-job/MySQL零基础到精通完整教程.html) 与 [《Linux 基础》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)。银行、保险、证券、电信、电网与大型制造 ERP 仍广泛运行 Oracle 核心库；掌握 Oracle 与 `PL/SQL` 是进入金融/政企后端与 DBA 赛道的核心竞争力。
>
> **主流开发工具 / IDE**：推荐使用 **Oracle SQL Developer**、**DataGrip**、**DBeaver** 或 **VS Code（安装 Oracle SQL Developer 扩展）**。避免使用系统记事本编写 SQL 与 PL/SQL 脚本。

---

## 阶段一：全景认知与免费环境搭建（第 1–4 课）

### 第 1 课 `【核心必学】` Oracle 定位与版本演进（11g / 19c LTS / 23ai）

| 版本 | 状态与定位 | 典型场景 | 关键语法差异 |
| :--- | :--- | :--- | :--- |
| `11g` | 遗留维护版（不再推荐新项目） | 老旧金融/ERP 维护 | 无 `IDENTITY`、无 `FETCH FIRST`、无多租户 CDB/PDB |
| `19c`（LTS） | 长期支持生产主力 | 银行核心、政企、电信生产 | 支持 `PDB`、`IDENTITY`、`FETCH FIRST` |
| `23ai` | 新一代（提供免费版 `Free`） | 学习实验与现代化新项目 | JSON Duality Views、AI Vector Search、免 `FROM dual` |

#### 核心 SQL 脚本工程目录树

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

**最小练习**：核查目标公司/岗位使用的 Oracle 版本（多数生产面试基于 `19c`）。

---

### 第 2 课 `【核心必学】` 三端零成本搭建 Oracle Free（Win / macOS / Linux）

本地学习推荐使用官方 **`Oracle Database 23ai Free`** 容器镜像（Docker），配合官方 **SQL Developer** 或 VS Code 扩展连接：

```bash
# 仅绑定本机回环 127.0.0.1:1521，禁止向公网暴露数据库端口
# 密码需通过环境变量或本地终端输入，勿提交到 Git 仓库
docker run -d --name oracle-free \
  -p 127.0.0.1:1521:1521 \
  -e ORACLE_PWD="${ORACLE_PWD}" \
  container-registry.oracle.com/database/free:latest

# 查看启动日志直到出现 DATABASE IS READY TO USE
docker logs -f oracle-free
```

**安全与环境检查**：
- 仅从 `oracle.com` 或 `container-registry.oracle.com` 官方通道获取免费镜像/安装包。
- 默认 `1521` 监听端口绑定 `127.0.0.1` 或受控内网，使用强密码并定期更换。

**最小练习**：确认本机或 Docker 中的 Oracle 服务监听状态（`lsnrctl status` 或容器日志就绪）。

---

### 第 3 课 `【核心必学】` 多租户容器架构：`CDB$ROOT` vs `PDB`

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

**最小练习**：登录后执行 `SHOW CON_NAME;` 并列出当前可见的 PDB（`SHOW PDBS;`）。

---

### 第 4 课 `【核心必学】` Oracle vs MySQL vs PostgreSQL 差异对照器

从 MySQL / PostgreSQL 切换至 Oracle 时，空字符串语义、分页、日期类型与命名大小写均存在实质差异。使用下方交互工具逐项对照：

<!-- WIDGET:oracle_mysql_pg_diff -->

**最小练习**：在对照器中记录至少 3 项容易引发跨库移植 Bug 的语法差异（`''` 与 `NULL`、`DATE` 含时分秒、大小写折叠）。

---

## 阶段二：核心 SQL 差异与易踩坑（第 5–9 课）

### 第 5 课 `【核心必学】` 空字符串 `''` 等价于 `NULL`

在 MySQL / PostgreSQL / SQLite 中，`''`（空字符串）和 `NULL`（未知缺失值）是两个不同概念；而在 Oracle 中，**`''` 直接等价于 `NULL`**。

| 表达式 | MySQL / PG / SQLite | Oracle |
| :--- | :--- | :--- |
| `'' IS NULL` | `FALSE` (0) | **`TRUE`** |
| `WHERE col = ''` | 命中空串行 | **恒为 0 行**（`NULL = NULL` 为 `UNKNOWN`） |
| `LENGTH('')` | `0` | **`NULL`** |
| `COUNT(col)`（含 `''`） | 计入 `''` 行 | **忽略** |
| `'abc' \|\| NULL` | PG/SQLite 返回 `NULL` | 返回 **`'abc'`** |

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

**最小练习**：验证 `SELECT CASE WHEN '' IS NULL THEN 'NULL' ELSE 'STR' END FROM dual;`（23ai 起可省略 `FROM dual`）。

---

### 第 6 课 `【核心必学】` 数据类型选型：`NUMBER`、`VARCHAR2`、`DATE`、`TIMESTAMP`、`CLOB`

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

**最小练习**：检查一张订单表 DDL，将 `amount BINARY_DOUBLE` 与 `name VARCHAR2(20)` 修正为规范类型。

---

### 第 7 课 `【核心必学】` Schema = User 与双引号大小写问题

在 Oracle 中，`User` 与 `Schema` 一一对应：创建用户 `app_user` 即同时拥有名为 `APP_USER` 的专属 Schema。未加双引号的对象名（表名、列名）统一折叠为全大写，查询时不区分大小写。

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

**最小练习**：说明在 Oracle 中 `SELECT * FROM APP_USER.user_info` 与 `SELECT * FROM app_user.USER_INFO` 为何等价。

---

### 第 8 课 `【核心必学】` 序列（`Sequence`）、`IDENTITY` 与 `MERGE INTO`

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

**注意**：序列号（`Sequence` / `IDENTITY`）在事务回滚或实例重启时允许跳号（缓存 `CACHE 20` 丢弃），仅保证唯一性，不保证绝对连续无空洞。

**最小练习**：编写一条把临时表 `stg_customer` 批量合并进 `t_customer` 的 `MERGE INTO` 语句。

---

### 第 9 课 `【核心必学】` 窗口函数与层次查询（`CONNECT BY` vs `WITH RECURSIVE`）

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

**区分**：`ROW_NUMBER()`（1,2,3 唯一序号）、`RANK()`（1,1,3 并列跳号）、`DENSE_RANK()`（1,1,2 并列不跳号）。

**最小练习**：将一段 `START WITH ... CONNECT BY` 改写为标准递归 CTE。

---

## 阶段三：Oracle 核心体系架构（面试重点）（第 10–14 课）

### 第 10 课 `【核心必学】` 实例（Instance）vs 数据库（Database）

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

**最小练习**：说明 `Shared Pool` 过小或硬解析过多为何会直接推高 CPU 并触发 `ORA-04031`。

---

### 第 11 课 `【核心必学】` 表空间（`Tablespace`）与段/区/块四层结构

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

**最小练习**：说明告警 `ORA-01653: unable to extend table` 的直接原因及 2 种处置路径（扩展数据文件上限 / 清理归档历史分区）。

---

### 第 12 课 `【核心必学】` `Undo`、`Redo` 与 `MVCC` 一致性读

- **`Undo` 表空间**：保存修改前的旧镜像，承担**事务回滚（`ROLLBACK`）**与**MVCC 读一致性构造**，实现“读不阻塞写、写不阻塞读”。超大长查询读取期间若所需旧镜像被覆盖，报 **`ORA-01555: snapshot too old`**（解法：优化慢 SQL、调大 `UNDO_RETENTION` 与 Undo 容量）。
- **`Redo Log`（预写日志）**：提交事务时 `LGWR` 先顺序将变更记录落盘再返回 `COMMIT` 成功，保障断电崩溃后已提交事务不丢失。

**最小练习**：用 2 句话区分 `Undo`（保障原子回滚与读旧快照）与 `Redo`（保障持久性与前滚恢复）。

---

### 第 13 课 `【核心必学】` 事务、DDL 隐式提交与锁等待排查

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

**最小练习**：解释为什么 `TRUNCATE TABLE` 不能回滚且释放空间比 `DELETE` 快。

---

### 第 14 课 `【进阶精通】` 归档模式（`ARCHIVELOG`）与闪回（`Flashback`）

- **`ARCHIVELOG` 模式**：生产库必须开启。联机 Redo 写满切换时由 `ARCn` 拷贝为归档日志，配合 RMAN 备份实现**任意时间点恢复（PITR）**。检查命令：`ARCHIVE LOG LIST;`。
- **`Flashback Query`（闪回查询）**：误改数据并提交后，只要 Undo 尚未覆盖，可秒级查看过去某时刻的快照：

```sql
-- 查询 10 分钟前的订单快照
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

**最小练习**：对比 `Flashback`（依赖 Undo 保留窗口，适合快速误操作找回）与 `RMAN`（依赖物理备份+归档，适合硬盘损坏等灾难恢复）。

---

## 阶段四：`PL/SQL` 企业级编程通关（第 15–19 课）

### 第 15 课 `【核心必学】` `PL/SQL` 块骨架：`DECLARE / BEGIN / EXCEPTION / END;`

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

**最小练习**：解释使用 `col%TYPE` 相对硬编码 `VARCHAR2(30)` 的维护优势。

---

### 第 16 课 `【核心必学】` 游标与批量处理（`BULK COLLECT` + `FORALL`）

逐行 `FOR ... LOOP UPDATE` 处理 100 万行会在 PL/SQL 引擎与 SQL 引擎之间发生 100 万次上下文切换，耗时极高。改用 **`BULK COLLECT ... LIMIT` + `FORALL`** 可减少几个数量级的切换开销：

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

**最小练习**：说明为何 `BULK COLLECT` 不能省略 `LIMIT 1000`。

---

### 第 17 课 `【核心必学】` 存储过程、函数与包（`Package`）

工程规范通常用 **`Package`** 收口相关逻辑：`.pks`（包规范：声明公开签名与常量）+ `.pkb`（包体：隐藏实现细节；仅修改包体内部逻辑时，外部依赖方通常无需重编译）。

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

**最小练习**：说明为何应避免在百万行查询的 `WHERE` 条件中调用内部含 SQL 查询的自定义 PL/SQL `Function`（每行触发一次递归查询）。

---

### 第 18 课 `【核心必学】` 强制使用绑定变量（防 SQL 注入 + 防硬解析风暴）

高频拼接字面量 SQL（如 `'SELECT * FROM orders WHERE id = ' || id`）在 Oracle 中同时引发两类严重问题：
1. **SQL 注入**：攻击者可通过构造输入篡改 SQL 语义。
2. **硬解析风暴（Hard Parse Storm）**：每条不同字面量 SQL 被视为全新语句，反复解析执行计划并争用 `Shared Pool` 的 Library Cache Latch，导致 CPU 飙高全库雪崩。

**错误写法 vs 正确写法**：
```sql
-- ✗ 错误：拼接变量，引发硬解析风暴与注入漏洞
EXECUTE IMMEDIATE 'DELETE FROM orders WHERE order_no = ''' || p_no || '''';

-- ✓ 正确：绑定变量复用执行计划并隔离输入数据
EXECUTE IMMEDIATE 'DELETE FROM orders WHERE order_no = :1' USING p_no;
```

**最小练习**：说明软解析与硬解析在 `v$sql` 视图中的表现差异（硬解析产生大量只有字面量不同的 SQL 文本条目）。

---

### 第 19 课 `【核心必学】` 异常处理与慎用触发器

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

**最小练习**：说明 `DBMS_UTILITY.FORMAT_ERROR_BACKTRACE` 相比只记 `SQLERRM` 的排错优势（能打印出错具体行号）。

---

## 阶段五：性能调优、运维备份与应用连接（第 20–24 课）

### 第 20 课 `【进阶精通】` B-Tree / 位图索引与读懂执行计划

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

**最小练习**：列举导致 `WHERE order_no = ...` 出现 `TABLE ACCESS FULL` 的 3 类常见原因（未建索引、传数字触发隐式 `TO_NUMBER`、列上套 `SUBSTR`/`TRIM` 函数）。

---

### 第 21 课 `【核心必学】` 统计信息（`DBMS_STATS`）与表分区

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

**最小练习**：说明按月分区清理一年前日志用 `ALTER TABLE ... DROP PARTITION` 相比 `DELETE` 的 IO 与 Undo 差异。

---

### 第 22 课 `【核心必学】` 备份恢复：`RMAN`（物理）vs `Data Pump`（逻辑）

| 工具 | 备份类型 | 支持 PITR（任意秒恢复） | 典型用途 |
| :--- | :--- | :--- | :--- |
| **`Data Pump`（`expdp` / `impdp`）** | 逻辑导出 | 否 | 跨平台/跨版本迁移小表、导测试数据 |
| **`RMAN`（Recovery Manager）** | 物理块级 | 是（配合 `ARCHIVELOG`） | 生产核心库热全备/增量备与灾难恢复 |

```bash
# 逻辑导出单表（仅用于迁移/抽数，不可替代 RMAN）
expdp app_user/secret@FREEPDB1 tables=orders directory=DATA_PUMP_DIR dumpfile=orders.dmp

# RMAN 基础全库热备命令示意
rman target / << 'EOF'
BACKUP DATABASE PLUS ARCHIVELOG;
EOF
```

高可用金融核心库通常叠加异地 **Data Guard** 备库。**备份验收原则**：未经过独立环境真实恢复演练的备份，按未验证处理。

**最小练习**：解释为什么仅每天做 `expdp` 无法满足核心账务库“恢复到崩溃前一秒”的 RPO 要求。

---

### 第 23 课 `【核心必学】` 应用接入：Python `python-oracledb` 与 Java `HikariCP`

- **Python（`python-oracledb` Thin 纯 Python 模式，免装 Instant Client）**：

```python
import os
import oracledb

# 密码从环境变量读取，禁止硬编码进仓库
dsn = os.environ["ORACLE_DSN"]          # 例: 127.0.0.1:1521/FREEPDB1
with oracledb.connect(user=os.environ["ORACLE_USER"], password=os.environ["ORACLE_PWD"], dsn=dsn) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT id, order_no FROM orders WHERE order_no = :no", no="ORD20261226")
        row = cur.fetchone()
        print(row)
```

- **Java / Spring Boot**：使用 `ojdbc11` 驱动 + **`HikariCP`** 连接池（配置连接超时、`leakDetectionThreshold`），所有动态查询走 `PreparedStatement` 占位符 `?`。配套阅读 [《Spring Boot》](../springboot-zero-to-job/SpringBoot从零到求职完整教程.html) / [《Java 与 MyBatis》](../java-mybatis-handbook/Java_MyBatis_零基础到求职全套教程.html)。

**最小练习**：对比 Python `oracledb` 中绑定变量 `:no` 与字符串 f-string 拼接在安全与解析性能上的差异。

---

### 第 24 课 `【进阶精通】` 综合实战验证清单（5 步闭环）

1. 连接实例后执行 `SHOW CON_NAME;`，确认已切换进 `FREEPDB1` 而非 `CDB$ROOT`。
2. 在独立业务表空间创建最小权限普通业务用户 `app_user`。
3. 建表 `orders(id IDENTITY, order_no VARCHAR2(32 CHAR) UNIQUE, amount NUMBER(12,2), remark VARCHAR2(100 CHAR), created_at DATE)`（无双引号）。
4. 插入样本数据，验证 `'' IS NULL`、左闭右开 `DATE` 范围查询与 `ORDER BY id DESC FETCH FIRST 10 ROWS ONLY` 分页。
5. 对比 `WHERE order_no = 1001`（数字隐式转换 → `TABLE ACCESS FULL`）与 `WHERE order_no = :no`（字符串绑定 → `INDEX UNIQUE/RANGE SCAN`）的 `DBMS_XPLAN` 输出。

#### Lv1｜零基础最小版（Oracle Database，SQLcl/sqlplus）

**做什么**：在练习 schema 中用整数“分”建订单与收款表，找出“已收款金额与订单应收不一致”的订单；版本以 Oracle 官方当前支持矩阵为准。

```bash
mkdir -p oracle-reconcile && cd oracle-reconcile
sqlplus -v
```

把下面 SQL 保存为 `reconcile.sql`，在**专用练习用户**中通过 `sqlplus user/password@localhost:1521/FREEPDB1 @reconcile.sql` 执行：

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

**故意改错看坑**：漏写 `WHERE status = 'SUCCESS'` 会把退款流水算作实收，`ORD-1003` 被误判为匹配。原因是“发生过支付”不等于“资金已结算”；修法：按明确终态过滤，并在月结 SQL 中为状态口径加注释和回归样例。

#### Lv2｜进阶升级（正规大厂分层结构）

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
| --- | --- | --- |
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

#### Lv3｜准上线加固清单（Production Readiness Gate）

- [ ] **配置隔离**：连接串、Wallet 目录和账号来自环境变量或安全配置，源码与日志不保存明文口令。
- [ ] **可观测**：对账任务输出 `request_id`、批次号、处理行数、差异金额与耗时，日志对姓名、证件号脱敏。
- [ ] **稳定性**：批量提交设大小上限，网络瞬断按幂等键重试；长查询设置资源组/超时，维护窗口外自动止损。
- [ ] **安全底线**：应用账号只授予必需表权限，禁用共享高权限账号；SQL 全部绑定变量，审计表记录操作人和变更原因。
- [ ] **备份恢复**：使用 RMAN 全量加归档日志，定期在隔离环境做时间点恢复验证；备份文件加密并异地保留。
- [ ] **交付回滚**：DDL 变更按“扩展→迁移→切换→收缩”分开发布，失败时保留旧列并支持应用回退。

**可测验收**：① 重复执行幂等入库 10 次，记录行数与 `paid_total` 均不增长；② 从练习库制造一笔差异后，报表准确列出订单号、应收、实收和差额。

简历量化表述：设计 Oracle 对账与幂等入库链路，覆盖整单差额、退款过滤和重复提交场景，10 次重试保持 0 条重复流水。

---

## 附录

### 附录 A：常见 `ORA-` 报错排查表

| 错误码 | 含义 | 首要排查动作 |
| :--- | :--- | :--- |
| `ORA-00904` | 无效的标识符（列名不存在） | 核对列名拼写及是否建表时误加了双引号区分大小写 |
| `ORA-00942` | 表或视图不存在 | 检查当前 `PDB`（`SHOW CON_NAME`）、Schema 前缀与 `SELECT` 授权 |
| `ORA-01017` | 用户名或密码无效 | 核对账户状态（是否锁定）与目标 `SERVICE_NAME` |
| `ORA-01031` | 权限不足 | 向 DBA 核实最小权限授权 |
| `ORA-01400` | 无法将 NULL 插入非空列 | 检查是否写入了 `''`（Oracle 中等价 `NULL`） |
| `ORA-01555` | 快照过旧（Snapshot too old） | 优化长慢查询、调大 `UNDO_RETENTION` 与 Undo 表空间 |
| `ORA-01653` | 表空间无法扩展 | 扩容数据文件、核查磁盘剩余空间或归档清理旧分区 |
| `ORA-01722` | 无效数字 | 核查是否对含非数字字符的 `VARCHAR2` 列触发隐式 `TO_NUMBER` |
| `ORA-01843` | 无效月份 | 显式使用 `TO_DATE('2026-12-26', 'YYYY-MM-DD')` 而非依赖会话语言格式 |
| `ORA-04031` | Shared Pool 内存不足 | 排查是否存在大量字面量 SQL 硬解析风暴 |
| `ORA-00001` | 违反唯一约束 | 查重复键或 Sequence 当前值落后于表最大 ID |
| `ORA-00054` | 资源正忙（`NOWAIT`） | 查 `v$locked_object` 与阻塞会话 |
| `ORA-12514` | 监听器不认识该服务名 | 核对连接串 `SERVICE_NAME` 与 `lsnrctl status` |
| `ORA-12899` | 列值过大（字节溢出） | 将列定义从 `VARCHAR2(n)` 改为 `VARCHAR2(n CHAR)` 或扩大长度 |

### 附录 B：5 项 Oracle 常见易错点速记
1. 在 `CDB$ROOT` 而非 `PDB` 下创建业务对象。
2. 用 `WHERE col = ''` 查空值（应改为 `IS NULL`）。
3. 执行 DML 后忘记 `COMMIT;` 直接关闭客户端，导致事务回滚。
4. `VARCHAR2(n)` 存 UTF-8 中文触发字节截断报错（改用 `CHAR` 语义）。
5. 混用 DDL 与未提交事务，或编写 `EXCEPTION WHEN OTHERS THEN NULL` 吞错。

### 附录 C：Oracle 绑定变量、NULL 差异与安全 PL/SQL 事务模板

```sql
-- 1) 登录后第一步：确认当前容器是不是业务 PDB（而非 CDB$ROOT）
SHOW CON_NAME;
-- ALTER SESSION SET CONTAINER = FREEPDB1;

-- 2) Oracle 与 MySQL 的高频差异验证：空字符串 '' 等价于 NULL
SELECT
  CASE WHEN '' IS NULL THEN 'IS_NULL' ELSE 'NOT_NULL' END AS empty_str_check,
  NVL(NULL, '默认文本') AS nvl_demo
FROM dual;

-- 3) 安全 PL/SQL 更新块：使用绑定变量（防硬解析风暴与 SQL 注入）+ 显式异常处理
DECLARE
  v_user_id  NUMBER := 1001;
  v_delta    NUMBER := 50;
  v_rows     NUMBER;
BEGIN
  UPDATE accounts
     SET balance = balance + v_delta,
         updated_at = SYSTIMESTAMP
   WHERE user_id = v_user_id
     AND balance + v_delta >= 0;

  v_rows := SQL%ROWCOUNT;
  IF v_rows = 0 THEN
    RAISE_APPLICATION_ERROR(-20001, '账户不存在或余额不足');
  END IF;
  COMMIT;
EXCEPTION
  WHEN OTHERS THEN
    ROLLBACK;
    RAISE;
END;
/

-- 4) 定位真实执行计划（跑完 SQL 后查 cursor）
SELECT * FROM TABLE(DBMS_XPLAN.DISPLAY_CURSOR(NULL, NULL, 'ALLSTATS LAST'));
```

### 附录 D：可运行阶梯实验与验收指南（含失败路径）

#### D1 诚实证据边界声明

- 本附录的 Python **sqlite3** 脚本是**本机 Python 3 可实跑的真实输出**，但它只做「教学对照」——**SQLite 不是 Oracle，输出不能冒充 Oracle 执行结果**。例如：SQLite 的 `'' IS NULL` 为 0，**Oracle 里 `''` 就是 `NULL`，`'' IS NULL` 为 TRUE**——两者相反，正文已逐条标出。
- **未在真实 Oracle 23ai/19c 实例执行过**：`EXPLAIN PLAN` / `DBMS_XPLAN.DISPLAY` 的语法模板按官方文档编写（未实际运行），版本行为以 Oracle 官方最新文档为准。
- 本课 `prereq_level=需先修`（非零基础）。

#### D2 阶梯实验（4 个递进：NULL/空串 → 隐式转换/绑定 → 索引计划 → 分页）

**实验 1（sqlite3 实跑教学对照）：`''` 与 `NULL` 不是一回事（SQLite）**
```python
# oracle_diff_lab.py —— 只用 Python 标准库 sqlite3
import sqlite3
c = sqlite3.connect(":memory:")
print("SQLite: '' IS NULL ->", c.execute("SELECT '' IS NULL").fetchone()[0], "; NULL IS NULL ->", c.execute("SELECT NULL IS NULL").fetchone()[0])
print("SQLite: '' = '' ->", c.execute("SELECT '' = ''").fetchone()[0])
# 注意：Oracle 里 '' 就是 NULL（'' IS NULL 为 TRUE）！SQLite 输出只是教学对照，不是 Oracle 的答案
```
**预期输出（SQLite 本机实跑）**：`SQLite: '' IS NULL -> 0 ; NULL IS NULL -> 1`；`SQLite: '' = '' -> 1`。
**Oracle 对照（官方语法，未在本机 Oracle 执行）**：`SELECT '' IS NULL FROM dual;` → TRUE；`INSERT INTO t VALUES('')` 存进去是 NULL → `COUNT(列)` 不数它、`= ''` 永远查不到。**失败路径**：把 `WHERE name = ''` 当“查空串”在 Oracle 里永远 0 行（该用 `IS NULL`）。

**实验 2（sqlite3 实跑）：隐式类型转换 vs 参数化绑定（含 SQL 注入失败路径）**
```python
c.execute("CREATE TABLE users(id INTEGER PRIMARY KEY, phone TEXT UNIQUE)")
c.executemany("INSERT INTO users(phone) VALUES(?)", [("13800000001",),("13800000002",),("0512-8888",)])
print("WHERE phone=13800000001（隐式转换）->", c.execute("SELECT count(*) FROM users WHERE phone = 13800000001").fetchone()[0])
print("WHERE phone=? 绑定 ->", c.execute("SELECT count(*) FROM users WHERE phone = ?", ("13800000001",)).fetchone()[0])
name = "' OR '1'='1"
q = "SELECT count(*) FROM users WHERE phone = '" + name + "'"      # ✗ 字符串拼接 = 注入
print("拼接注入 -> count:", c.execute(q).fetchone()[0])            # 3 → 全表被捞出来
print("绑定同样输入 -> count:", c.execute("SELECT count(*) FROM users WHERE phone = ?", (name,)).fetchone()[0])  # 0
```
**预期输出（SQLite 实跑）**：`隐式转换 -> 1`、`绑定 -> 1`、`拼接注入 -> count: 3`、`绑定同样输入 -> count: 0`。
**Oracle 要点（未执行）**：数字字面量对 `VARCHAR2` 列做隐式转换 → Oracle 把列转成 `NUMBER`，索引失效（全表扫）；应写 `phone = '13800000001'` 并使用绑定变量 `:phone` 避免硬解析。

**实验 3（sqlite3 看计划，仅 SQLite 版）+ Oracle EXPLAIN PLAN 语法模板**
```python
c.execute("CREATE INDEX idx_phone ON users(phone)")
print("参数化查询计划:", c.execute("EXPLAIN QUERY PLAN SELECT * FROM users WHERE phone=?", ("13800000001",)).fetchall())
```
**SQLite 实跑输出**：`[(2, 0, 0, 'SEARCH users USING COVERING INDEX sqlite_autoindex_users_1 (phone=?)')]`。
**Oracle 语法模板（未在真 Oracle 跑）**：
```sql
EXPLAIN PLAN FOR
SELECT * FROM users WHERE phone = :phone;      -- 用绑定变量，不要字面量
SET LINESIZE 200
SELECT * FROM TABLE(DBMS_XPLAN.DISPLAY(NULL, NULL, 'BASIC +COST'));
```
**解读**：`TABLE ACCESS FULL` = 全表扫；`INDEX RANGE SCAN` = 走索引。**失败路径**：`WHERE TO_CHAR(phone)=...` 或 `phone = 13800000001` → `TABLE ACCESS FULL`。

**实验 4（Oracle 语法模板）：`ROWNUM` vs `FETCH FIRST` 分页 + 绑定变量防硬解析**
- **错误写法**：`SELECT * FROM t WHERE ROWNUM <= 10 ORDER BY salary DESC`（`ROWNUM` 先于 `ORDER BY` 分配，非 Top 10）。
- **正确写法**：先子查询排序再外层筛 `ROWNUM`，或 12c+ 用 `ORDER BY salary DESC FETCH FIRST 10 ROWS ONLY`。
- **DDL 与 NULL**：DDL 前后隐式提交不可回滚；`NOT IN (含 NULL 子查询)` 结果异常，改用 `NOT EXISTS`。

#### D3 常见翻车排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
|---|---|---|---|
| `WHERE name=''` 永远查不到 | Oracle 中 `''` 就是 NULL | `SELECT '' IS NULL FROM dual;` | 改 `WHERE name IS NULL` |
| 建了索引还是全表扫 | 列被隐式转换/函数包住 | `EXPLAIN PLAN` 看 `TABLE ACCESS FULL` | 保持字面量与列类型一致，去掉列外函数 |
| 分页带 ORDER BY 拿错记录 | ROWNUM 先于 ORDER BY 分配 | 对比结果顺序 | 子查询先排序，或 `FETCH FIRST 10 ROWS ONLY` |
| CPU 高/游标多（硬解析） | SQL 字面量每条不同 | 查 `v$sql` | 用 `:id` 绑定变量共享 SQL |
| DDL 不能回滚 | Oracle DDL 隐式提交 | 核对事务边界 | DDL 与业务 DML 分离 |
| `NOT IN` 子查询无结果 | 子查询含 NULL | 检查 NULL 行 | 改 `NOT EXISTS` 或过滤 `IS NOT NULL` |

#### D4 验收自测题（4 题，先答再看）

<details>
<summary>1. Oracle 里 `'' IS NULL` 是 TRUE 还是 FALSE？和 SQLite 一样吗？</summary>
**Oracle TRUE**（空串即 NULL）；SQLite 的 `'' IS NULL` 是 `0`（FALSE）。查询空值统一用 `IS NULL`。
</details>

<details>
<summary>2. 为什么 VARCHAR2 列写 `WHERE phone = 13800000001` 会不走索引？怎么改？</summary>
数字字面量触发列侧隐式 `TO_NUMBER(phone)`，函数包列导致索引失效。改为带引号字符串或绑定变量 `phone = :phone`。
</details>

<details>
<summary>3. `SELECT * FROM t WHERE ROWNUM<=10 ORDER BY salary DESC` 为什么不是 Top10？</summary>
`ROWNUM` 在 `ORDER BY` 之前分配。先在子查询排序再筛 `ROWNUM`，或 12c+ 用 `FETCH FIRST 10 ROWS ONLY`。
</details>

<details>
<summary>4. Oracle DDL 与绑定变量各有什么坑？</summary>
DDL 前后隐式提交不可回滚，勿与业务 DML 混事务；SQL 统一使用绑定变量 `:name` 防硬解析与注入。
</details>

#### R3 定向补强 · oracle-database-course

##### 反适用边界：什么时候不要用
不要照搬 MySQL 的限制语法、反引号或“空字符串就是 NULL”的假设；Oracle 中空字符串与 NULL、标识符长度与分页都需按官方版本文档确认。小表不需要为了让数据库“更专业”而上分区、物化视图和并行；这些会增加许可、空间与运维成本。分页可改用数据库支持的标准行限制，复杂历史报表再考虑窗口函数或分析查询，不用嵌套 `ROWNUM` 猜测执行顺序。数据迁移先处理字符集、时区、日期精度、默认值和大小写对象名，不能只导 DDL 就称完成。管理员的备份、闪回与高可用特性也不替代应用幂等和输入校验。

## 实战要点与随身工具箱

### 一、核心实战 3 条要点
1. 牢记 Oracle 三项差异：空串 `''` 即 `NULL`（用 `IS NULL`）、`DATE` 含时分秒（整天查询用左闭右开范围）、建表对象名不加双引号。
2. 高并发 OLTP 强制使用绑定变量（`:var`），杜绝拼字面量 SQL 引发硬解析风暴与 SQL 注入。
3. 操作前核对当前容器是业务 `PDB`；金额列统一使用 `NUMBER(p, s)`；生产备份依赖 `RMAN` + `ARCHIVELOG` 并定期演练恢复。

### 二、常见问题排查顺序
1. 查不到业务表 → `SHOW CON_NAME;` 核对是否误连 `CDB$ROOT`。
2. CPU 飙升 / Shared Pool 告急 → 查 `v$sql` 硬解析与 `v$session` 锁等待。
3. 慢 SQL 退化 → 检查统计信息（`LAST_ANALYZED`）与 `DBMS_XPLAN.DISPLAY_CURSOR` 真实计划。

### 三、随身工具箱与组合用法
- Oracle SQL Developer / VS Code 扩展 / DataGrip：图形管理、调试 PL/SQL 与查看执行计划。
- `DBMS_XPLAN.DISPLAY_CURSOR`：对比预估行数（E-Rows）与真实行数（A-Rows）。
- RMAN / AWR 报告：备份恢复与性能体检核心工具。

> **组合流程**：确认 `CON_NAME` 与 Schema → 强制绑定变量 `:p_id` → 慢 SQL 看 `DBMS_XPLAN.DISPLAY_CURSOR`。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`UTF-8`** | Unicode Transformation Format 8-bit | 全球通用文字编码，保存文本和代码默认选它防中文乱码 |
| **`OLTP`** | Online Transaction Processing | 交易型数据库：扛下单/扣款等高频小事务 |
| **`MVCC`** | Multi-Version Concurrency Control | 多版本并发控制：让读写尽量互不阻塞 |
| **`LTS`** | Long-Term Support | 长期支持稳定版，生产项目优先选它 |
| **`ERP`** | Enterprise Resource Planning | 企业资源计划系统：打通财务/采购/库存/生产 |
| **`RPO`** | Recovery Point Objective | 灾备时最多允许丢多久的数据 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`SQL`** | Structured Query Language | 结构化查询语言：跟关系型数据库查数改数的通用语言 |
| **`SQLite`** | SQLite | 免装服务器的单文件轻型数据库 |
| **`MySQL`** | MySQL | 最常用的开源关系型数据库之一 |
| **`CPU`** | Central Processing Unit | 中央处理器（电脑大脑），负责跑程序、做计算和调度任务 |
| **`PostgreSQL`** | PostgreSQL | 功能极强的开源关系型数据库 |
| **`Docker`** | Docker | 容器工具：把程序和依赖打成标准盒子，换机器也能稳跑 |


### 精通级毕业验收项目与交付标准（Oracle 数据库零基础到企业级实战：23ai / 19c 与 PL/SQL）

- **综合实战任务**：针对一张典型业务表完成建模、索引设计、执行计划解读与备份恢复演练。核心检验术语：`UTF-8`、`OLTP`、`MVCC`、`LTS`。
- **安全与边界红线**：线上改表与删改前先核对 WHERE 条件并在低峰期留回滚方案。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | `EXPLAIN` 无意外全表扫描，真实在临时库完成一次备份→恢复核对 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 盲目加冗余索引拖慢写入，或从没实际测过备份文件能不能恢复 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |

## 专题精修：Oracle / MySQL / PostgreSQL 方言的关键判据与可复现验收

### 现行基线

- 使用当前受支持 Oracle Database 与官方客户端；方言比较以各数据库官方 SQL 参考为准。

### 版本与高风险纠偏

- 别名标准使用双引号而非单引号；FULL OUTER JOIN 在 Oracle 与 PostgreSQL 原生支持，MySQL 需组合查询。
- Oracle 格式化用 TO_CHAR，MySQL 用 FORMAT 或 DATE_FORMAT；不要把 MySQL FORMAT(x,2) 照搬进 Oracle。
- Oracle 默认 READ COMMITTED，MySQL InnoDB 默认 REPEATABLE READ；UNDO/Redo/MVCC 职责不同，不能用“MVCC 等于无锁”概括。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| 双引号 | 单引号 | 双引号是标准标识符，单引号是字符串；Oracle 与 PostgreSQL 都遵循这一点 | 别名报错先核对引号 |
| UNDO | REDO | UNDO 支持回滚和读旧版本，REDO 支持变更重放与恢复 | 恢复故障时分别判断前滚与回滚职责 |
| Oracle | MySQL 默认隔离 | Oracle 默认 READ COMMITTED，MySQL InnoDB 默认 REPEATABLE READ | 迁移前以实际查询结果确认 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| ANSI SQL | American National Standards Institute SQL | 标准 SQL 基线 |
| UNDO | Oracle undo segment | 保存旧版本支持事务回滚与读一致性 |
| REDO | Oracle redo log | 记录变更用于实例恢复与介质恢复 |
| MVCC | Multi-Version Concurrency Control | Oracle 读一致性不阻塞写 |
| TO_CHAR | Oracle conversion function | Oracle 日期或数值转字符串 |
| READ COMMITTED | Oracle default isolation | 语句级读一致性 |

### 结构、内存与执行链图解

#### 方言边界

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 方言边界                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] ANSI SQL 作为共同基线                                                   │
│                                       ▼                                        │
│ [处理] Oracle 与 PostgreSQL 解析标准双引号标识符                               │
│                                       ▼                                        │
│ [处理] MySQL 处理反引号和方言函数                                              │
│                                       ▼                                        │
│ [输出] 以当前版本官方文档复核                                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Oracle 读一致性

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Oracle 读一致性                                                                │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 查询取得 SCN 与 Read View                                               │
│                                       ▼                                        │
│ [处理] UNDO 保留先前版本                                                       │
│                                       ▼                                        │
│ [处理] 长查询读取一致快照                                                      │
│                                       ▼                                        │
│ [输出] 写者生成 REDO 与 UNDO 后提交                                            │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 全外连接

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 全外连接                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] INNER 取交集                                                            │
│                                       ▼                                        │
│ [处理] LEFT/RIGHT 取单侧与交集                                                 │
│                                       ▼                                        │
│ [处理] FULL OUTER JOIN 两端独有加交集                                          │
│                                       ▼                                        │
│ [输出] MySQL 用 UNION 去重组合                                                 │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 格式化函数

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 格式化函数                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Oracle 使用 TO_CHAR                                                     │
│                                       ▼                                        │
│ [处理] MySQL 使用 DATE_FORMAT/FORMAT                                           │
│                                       ▼                                        │
│ [处理] PostgreSQL 使用 TO_CHAR                                                 │
│                                       ▼                                        │
│ [输出] 格式模型随方言变化                                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 隔离差异

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 隔离差异                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Oracle 默认 READ COMMITTED                                              │
│                                       ▼                                        │
│ [处理] MySQL InnoDB 默认 REPEATABLE READ                                       │
│                                       ▼                                        │
│ [处理] 快照读与当前读分别观察                                                  │
│                                       ▼                                        │
│ [输出] 锁等待与超时需实验验证                                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 恢复链

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 恢复链                                                                         │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] DML 生成 REDO 与 UNDO                                                   │
│                                       ▼                                        │
│ [处理] 提交写 LGWR 到在线日志                                                  │
│                                       ▼                                        │
│ [处理] 实例故障用 REDO 前滚                                                    │
│                                       ▼                                        │
│ [输出] 未提交变更用 UNDO 回滚                                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 真实报错与修复

- **ORA-00923: FROM keyword not found**：检查方言函数与别名引号，不要照搬 MySQL 语法。
- **ORA-08177: can't serialize access**：串行化冲突需回滚并实现幂等重试，不能静默吞错。

> [!WARNING]
> **安全与合规边界**：只在授权测试库执行 DDL 和恢复演练；生产变更前备份与审批，不暴露监听器和管理口令。
