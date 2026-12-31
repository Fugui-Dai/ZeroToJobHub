# SQL 数据库查询零基础到复杂报表与窗口函数精通（24 课 + 2 附录）

> **一分钟学习坐标**
> - **现行基线**：语法 85% 通用，可在 SQLite / PostgreSQL / MySQL 8.0+ / 8.4 上直接练习；零基础建议先用自带 SQLite 或在线 SQLBolt 起步，不用一上来装数据库服务。
> - **主线范围**：像用 Excel 一样建表插数据 → `SELECT` 查数筛选汇总 → 多表关联与窗口函数报表 → 索引、事务与避坑入门。
> - **完成证据**：能独立用 SQL 完成迷你电商库的商品筛选、月度汇总报表、多表关联查询，并说清常见报错原因。
> - **边界提醒**：只在自己或获授权的练习库操作；执行删除/批量修改（`DROP` / `DELETE` / `UPDATE`）前先备份或加 `WHERE`；密码绝不写进公开代码或发到公网。

> **权威免费标准与演练资源**：[SQLite 官方 SQL 语法文档](https://www.sqlite.org/lang.html) · [PostgreSQL 官方文档（中文）](https://www.postgresql.org/docs/current/sql.html) · [SQLBolt 交互入门](https://sqlbolt.com/) · [Mode SQL Tutorial](https://mode.com/sql-tutorial/)
>
> **课程定位与分工**：很多新手被 MySQL / PostgreSQL 的安装、主从复制、权限运维吓退，**SQL（结构化查询语言）本身只需 1 周就能上手，而且在 MySQL / PostgreSQL / SQLite / Oracle / Hive / ClickHouse 里 85% 语法通用！** 本课聚焦纯粹的“查数、算报表、多表关联、窗口函数与写快 SQL”，全书围绕同一套**迷你电商数据库（`users` / `products` / `orders` / `order_items` / `user_logins`）**演练，学完后可无缝进入 [《SQLite 本地数据库》](../sqlite-local-first-course/SQLite嵌入式数据库与LocalFirst应用实战教程.html)、[《MySQL》](../mysql-zero-to-job/MySQL零基础到精通完整教程.html)、[《PostgreSQL》](../postgresql-course/postgresql_complete_course.html) 或 [《Excel 与 BI 数据分析》](../data-analysis-excel-bi/数据分析与办公自动化_Excel_SQL_Pandas_BI教程.html)。

## 阶段一：零基础破冰——用 Excel 思维 10 分钟懂 SQL（第 1–5 课）

### 第 1 课 `【零基础必修】` 数据库表就是“能装几亿行、多人同时不卡的超级 Excel”
**一句话：数据库表就是“能装几亿行、多人同时不卡的超级 Excel”。**

#### ① 生活痛点

Excel 表一超过 50 万行就卡死转圈，两个人同时改还容易互相覆盖；老板一句“把上个月买过耳机的客户导出来”，你得写 `VLOOKUP` 折腾半小时。

> **大白话类比**：Excel 一个工作簿（Workbook）≈ **数据库（Database）**；里面的每张 Sheet ≈ **数据表（Table）**；每一列 ≈ **字段（Column）**，必须固定数据类型（不能同一列一会儿写数字、一会儿写“待定”）；每一行 ≈ **记录（Row）**。SQL 一条指令就能在几十毫秒内，从几千万行数据里精准筛出结果。

#### 本课贯穿始终的迷你电商样例库

为了让你每学一课都能亲手跑通结果，我们设计 4 张核心表（第 18 课再补 `user_logins`）：

| 表名 | 业务含义 | 关键字段（主键加粗） |
| :--- | :--- | :--- |
| `users` | 用户表 | **`id`**, `name`, `city`, `phone`, `tier`, `created_at` |
| `products` | 商品表 | **`id`**, `title`, `category`, `price`, `stock`, `sales` |
| `orders` | 订单主表 | **`id`**, `user_id`, `status`, `amount`, `created_at` |
| `order_items` | 订单明细表 | **`id`**, `order_id`, `product_id`, `qty`, `unit_price` |

**② 最小可动手步骤**（零安装，用本机自带 Python + `sqlite3` 或 DB Browser for SQLite 即可跑）：
1. 建一张简化商品表 `products`（明确每一列的类型与默认值）。
2. 用一条批量 `INSERT` 插入 5 条样例商品。
3. 执行 `SELECT` 查出所有商品，确认数据已安全入库。

```sql
-- 1. 建表（SQLite / PostgreSQL / MySQL 通用写法）
CREATE TABLE products (
  id       INTEGER PRIMARY KEY,     -- 唯一编号（主键）
  title    TEXT    NOT NULL,        -- 商品名，不允许为空
  category TEXT    NOT NULL,        -- 类目：数码 / 家居 / 图书
  price    DECIMAL(10, 2) NOT NULL, -- 单价，金额别用 FLOAT
  stock    INTEGER DEFAULT 0,       -- 库存默认 0
  sales    INTEGER DEFAULT 0        -- 累计销量默认 0
);

-- 2. 插入 5 条样例商品
INSERT INTO products (id, title, category, price, stock, sales) VALUES
  (1, '无线降噪耳机',   '数码', 299.00, 120, 860),
  (2, '机械键盘 87 键', '数码', 249.00,  65, 520),
  (3, '保温咖啡杯',     '家居',  79.00, 300, 1450),
  (4, '无线充电底座',   '数码',  89.00,  40, 390),
  (5, 'SQL 实战手册',   '图书',  68.00, 200, 610);

-- 3. 查出所有商品，确认入库
SELECT id, title, category, price, sales FROM products;
```

**③ 预期输出（你会看到什么，SQLite 实跑）**：

| id | title | category | price | sales |
| :---: | :--- | :---: | :---: | :---: |
| 1 | 无线降噪耳机 | 数码 | 299 | 860 |
| 2 | 机械键盘 87 键 | 数码 | 249 | 520 |
| 3 | 保温咖啡杯 | 家居 | 79 | 1450 |
| 4 | 无线充电底座 | 数码 | 89 | 390 |
| 5 | SQL 实战手册 | 图书 | 68 | 610 |

**④ 新手最常踩的 2 个报错/困惑现场**：
- **报错 A**：`syntax error near ...`。→ **改哪里**：90% 是漏了语句末尾英文分号 `;`，或输入法在中文状态下误打了全角逗号 `，` / 单引号 `‘’`。
- **困惑 B**：以为 SQL 和 Python 一样要“写循环一行行找”。→ **改哪里**：SQL 是**声明式语言**——你只管告诉数据库“**我要什么结果**”，优化器会自动挑最快路径算出来。

- **随堂小练**：仿照 `products`，写出 `users` 表的 `CREATE TABLE` 语句，包含 `id`、`name`、`city`、`phone`（允许为空，方便后面练 `NULL`）和 `created_at` 五个字段，并插入 4 条不同城市的用户。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 进阶规范（选读）</summary>

- **三种数据库小差异**：SQL 关键字不区分大小写，业内约定关键字大写、表名列名小写。自增主键：SQLite 用 `INTEGER PRIMARY KEY`，MySQL 用 `INT PRIMARY KEY AUTO_INCREMENT`，PostgreSQL 推荐 `INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY`。
- **关系型数据库基础术语速查**：**DB → 表（Table）→ 行（Row）→ 列（Column）**；**主键（PK）** 唯一标识一行，**外键（FK）** 关联另一张表的主键，**事务（ACID）** 保证一组读写要么全成功要么全回滚，**范式（1NF–3NF）** 用于减少数据冗余与更新异常。
- **主流开发工具 / IDE**：推荐 **DataGrip / DBeaver** 或 **VS Code（SQL 扩展）**，**勿用系统记事本编写 SQL 与配置**。
- **下一步衔接**：建好表有了数据，第 2 课立刻学每天敲得最多的核心查询骨架 `SELECT ... FROM ...`。

</details>
### 第 2 课 `【零基础必修】` 最核心的查询骨架：`SELECT ... FROM ...` 与去重 `DISTINCT`
**一句话：SELECT ... FROM ... 与去重 DISTINCT。**

#### ① 生活痛点

一张商品表里塞了 40 列字段，汇报时运营同事只想看“商品名、九折价、累计销售额”——你顺手敲了 `SELECT *`，结果满屏滚动看不清，线上还会把数据库拖慢。

> **大白话类比**：把 `SELECT ... FROM ...` 想象成在 Excel 里**只隐藏你不关心的列，只留要发给老板的那几列**，再顺手给表头改个中文名方便汇报。

**② 最小可动手步骤**（接着第 1 课建好的 `products` 表运行）：
1. 在 `SELECT` 后明确列出要看的列，并用 `AS` 起别名、做四则运算。
2. 末尾加 `LIMIT 3`，养成“探查大表先限制行数”的安全习惯。
3. 用 `SELECT DISTINCT category` 查出有哪些不重复的商品类目。

```sql
-- 指定列名 + 起别名 AS + 计算表达式 + 限制返回行数
SELECT
  id,
  title                 AS 商品名称,   -- AS 起别名（可省略，写了更清晰）
  price                 AS 单价,
  ROUND(price * 0.9, 2) AS 九折活动价, -- 直接在查询里做四则运算
  price * sales         AS 累计销售额  -- 衍生指标不用提前存表里
FROM products
LIMIT 3;                               -- 探查大表必加 LIMIT，防卡死
```

**③ 预期输出（SQLite 实跑）**：

| id | 商品名称 | 单价 | 九折活动价 | 累计销售额 |
| :---: | :--- | :---: | :---: | :---: |
| 1 | 无线降噪耳机 | 299 | 269.1 | 257140 |
| 2 | 机械键盘 87 键 | 249 | 224.1 | 129480 |
| 3 | 保温咖啡杯 | 79 | 71.1 | 114550 |

```sql
-- 单列去重
SELECT DISTINCT category FROM products;
-- 预期输出：3 行 -> 数码 / 家居 / 图书

-- 多列组合去重：统计出现过的「城市 + 会员等级」组合（不是只对 city 去重）
SELECT DISTINCT city, tier FROM users;
```

**④ 新手最常踩的 2 个报错/困惑现场**：
- **报错 A**：写 `SELECT id, DISTINCT category FROM products;` 直接报错。→ **改哪里**：`DISTINCT` 必须紧跟在 `SELECT` 后面，且**作用于后面所有列组成的整行**，不能只修饰某一列。
- **困惑 B**：觉得写 `SELECT *` 省事。→ **改哪里**：老司机严禁生产环境用 `SELECT *`（浪费内存网络、破坏覆盖索引、加列时下标读取程序直接错位）。

- **随堂小练**：从 `products` 查出 `title`、`price` 和每件商品的“库存总货值”（`price * stock`，别名 `stock_value`），只看前 5 行；再用 `DISTINCT` 查出 `orders` 表里有哪些不同的订单状态 `status`。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 进阶规范（选读）</summary>

- **为什么生产严禁 `SELECT *`**：① 表可能有 40 列含大 JSON/富文本，只取 2 列能省 90% 流量；② 查询列全在索引里时可走“覆盖索引”免回表，快 5–10 倍；③ 增删列不破坏程序依赖。
- **方言提示**：生产代码别名尽量用英文下划线（如 `discount_price`）；带空格的别名在 PG / SQLite 用双引号 `"my alias"`，MySQL 默认反引号 `` `my alias` ``。字符串字面量三大库**一律用单引号 `'数码'`**。
#### 核查与边界

- **下一步衔接**：学会“挑列”后，第 3 课学怎么“挑行”——以及 SQL 头号新手巨坑 `NULL`。

</details>
### 第 3 课 `【零基础必修】` 条件筛选：`WHERE`、`IN`、`BETWEEN`、`LIKE` 与 `NULL` 陷阱
**一句话：条件筛选：WHERE、IN、BETWEEN、LIKE 与 NULL 陷阱。**

#### ① 生活痛点

老板让你导出“没填手机号的用户”或“非已取消订单”，你自信写了 `WHERE phone = NULL` 或 `WHERE status != 'cancelled'`，结果查出来一片空白，连空状态的行也全蒸发了！

> **大白话类比**：`WHERE` 就是 Excel 表头的**筛选漏斗**。一行数据只要满足条件，就留下；不满足，立刻丢掉。

**② 最小可动手步骤**（接着 `products` 表执行）：
1. 组合使用 `IN`、`BETWEEN`、`LIKE` 筛出价格在 50–300 之间且以“无线”开头的有货商品。
2. 核对下方的 2 行真实结果。
3. 记住查空值只能用 **`IS NULL` / `IS NOT NULL`**。

```sql
-- 组合筛选：IN 离散集合、BETWEEN 闭区间、LIKE 模糊匹配
SELECT id, title, category, price
FROM products
WHERE category IN ('数码', '家居')  -- 等价于 category='数码' OR category='家居'
  AND price BETWEEN 50 AND 300      -- 闭区间！含 50 和 300
  AND title LIKE '无线%'            -- % 匹配任意字符；_ 匹配 1 个字符
  AND stock > 0;
```

**③ 预期输出（SQLite 实跑）**：

| id | title | category | price |
| :---: | :--- | :---: | :---: |
| 1 | 无线降噪耳机 | 数码 | 299 |
| 4 | 无线充电底座 | 数码 | 89 |

```sql
-- 正确查出「未填手机号」的用户
SELECT id, name FROM users WHERE phone IS NULL;

-- 正确查出「非已取消」的订单（若 status 可能为 NULL，要显式包上）
SELECT id, status FROM orders
WHERE status != 'cancelled' OR status IS NULL;
```

**④ 新手最常踩的 2 个报错/困惑现场**：
- **困惑 A**：混用 `AND` 和 `OR` 没加括号，写 `WHERE category = '数码' OR category = '家居' AND price < 100`，把 299 元数码耳机也漏进来了。→ **改哪里**：`AND` 优先级高于 `OR`，**只要混用一律加括号**：`WHERE (category = '数码' OR category = '家居') AND price < 100`。
- **困惑 B**：用 `WHERE phone = NULL` 永远查出 0 行。→ **改哪里**：SQL 里 `NULL` 代表“未知”，任何 `= / !=` 比较都返回 `UNKNOWN`（不被 `WHERE` 保留）；**一律改写为 `IS NULL` / `IS NOT NULL`**。

- **随堂小练**：查出 `users` 表里 `city` 在 `'北京'` 或 `'上海'` 且 `phone IS NOT NULL` 的用户；再想想 `WHERE status NOT IN ('cancelled', 'refunded')` 在 `status` 有 `NULL` 值时会漏掉什么行。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 进阶规范（选读）</summary>

- **`NULL` 与三值逻辑（Three-Valued Logic）真值表**：在 SQL 里 `NULL` 不是 `0` 也不是 `''`，`WHERE` **只保留 `TRUE` 的行**。

| 表达式 | 求值结果 | `WHERE` 会保留吗？ |
| --- | --- | --- |
| `NULL = NULL` | `UNKNOWN` | ❌ 不保留 |
| `NULL != 'paid'` | `UNKNOWN` | ❌ 不保留（连 `NULL` 都被顺手漏掉） |
| `NOT UNKNOWN` | `UNKNOWN` | ❌ 不保留 |
| `TRUE AND UNKNOWN` | `UNKNOWN` | ❌ 不保留 |
| `TRUE OR UNKNOWN` | `TRUE` | ✅ 保留 |
| `phone IS NULL` | `TRUE`（若为空） | ✅ 保留 |

- **`LIKE` 性能红线与大小写差异**：`'无线%'`（前缀匹配）能走索引；`'%无线%'` 或 `'%耳机'` 会全表扫描。SQLite 的 `LIKE` 对英文默认不区分大小写，PostgreSQL 区分（用 `ILIKE` 不区分），MySQL 取决于排序规则（常见 `utf8mb4_0900_ai_ci` 不区分）。
#### 核查与边界

- **下一步衔接**：学会“挑列 + 挑行”，第 4 课学怎么“排序与分页”，并提前避开百万数据深分页炸弹。

</details>
### 第 4 课 `【零基础必修】` 排序与分页：`ORDER BY`、`LIMIT`、`OFFSET` 与深分页陷阱

> **大白话类比**：排序就是点 Excel 列的“降序排列”；分页就是电商 App 往下刷商品列表——每页只拿 20 条，翻第 3 页就跳过前 40 条。

```sql
-- 多字段排序：先按销量降序，销量相同再按价格升序，最后用 id 兜底
SELECT id, title, sales, price
FROM products
ORDER BY sales DESC, price ASC, id ASC
LIMIT 2 OFFSET 2; -- 跳过前 2 行（第 1 页），取第 2 页的 2 行
```

**预期输出（SQLite 实跑）**：按销量降序完整顺序是 `1450 / 860 / 610 / 520 / 390`，跳过前 2 名后返回第 3、4 名：`(5, 'SQL 实战手册', 610, 68)` 与 `(2, '机械键盘 87 键', 520, 249)`。

- **为什么末尾最好补一个唯一列（如 `id ASC`）？** 如果两件商品销量恰好一样，数据库不保证它们每次返回顺序完全一致。翻页时第 1 页末尾出现过的商品，可能会在第 2 页再次出现，或者干脆漏掉！加上唯一主键 `id` 后，分页顺序就 100% 确定了。
- **`NULL` 排在最前还是最后？** SQLite 与 MySQL 默认 `ASC` 时把 `NULL` 放最前、`DESC` 时放最后；**PostgreSQL 恰好相反**（`ASC` 默认放最后）。PG / SQLite 3.30+ 可以显式写 `ORDER BY price ASC NULLS LAST` 来统一行为。
- **进阶预警——`OFFSET` 深分页炸弹**：
  `LIMIT 20 OFFSET 100000` 并不是“直接跳到第 100,001 行”！数据库必须先扫描并排序前面 **100,020 行**，再把前 100,000 行全扔掉。页码越大越慢，甚至拖垮数据库。
  - **生产解法——游标分页（Seek / Keyset Pagination）**：记住上一页最后一条的 `id`（比如 `last_id = 10020`）：

```sql
-- 第 1 页
SELECT id, title, price FROM products ORDER BY id ASC LIMIT 20;

-- 第 2 页（上一页末条 id = 20），走索引定位，翻第 5 万页也只要 1 毫秒
SELECT id, title, price
FROM products
WHERE id > 20
ORDER BY id ASC
LIMIT 20;
```

- **方言提示**：MySQL 还支持简写 `LIMIT offset, count`（如 `LIMIT 40, 20` 跳过 40 取 20），但**极易写反顺序**，强烈建议三大数据库统一写成语义清晰的 `LIMIT 20 OFFSET 40`！SQL Server 则用 `OFFSET 40 ROWS FETCH NEXT 20 ROWS ONLY`。
- **随堂小练**：按 `amount` 从高到低查询 `orders` 表第 2 名和第 3 名的订单（提示：`LIMIT 2 OFFSET 1`），思考如果存在两笔金额相同的订单，如何让结果完全稳定。

### 第 5 课 `【零基础必修】` 增删改三板斧（`INSERT / UPDATE / DELETE`）与保命铁律

> **20 年实战第一保命铁律**：执行 `UPDATE` 或 `DELETE` 之前，**永远先把语句写成 `SELECT COUNT(*)` 或 `SELECT * FROM 表 WHERE ...` 跑一遍，肉眼确认命中的行数和内容完全正确，再改成 `UPDATE / DELETE`！** 生产环境漏写 `WHERE`，一秒钟就能把全公司用户余额改错，或者把整张表清空。

```sql
-- 1. INSERT：显式写明列名（表以后加列也不容易崩！）
INSERT INTO users (name, city, phone, tier, created_at)
VALUES ('赵六', '杭州', NULL, 'normal', '2026-12-01');

-- 2. 安全 UPDATE 三步法：先 SELECT 核对 -> 包进事务 -> 核对行数
SELECT id, title, price FROM products WHERE category = '图书';

BEGIN;
UPDATE products
SET price = ROUND(price * 0.8, 2),
    stock = stock - 1
WHERE id = 5 AND stock >= 1;   -- 带上 stock >= 1 防超卖
-- 核对受影响行数为 1 后再 COMMIT；如果不对立刻 ROLLBACK
COMMIT;

-- 3. 安全 DELETE：同样先 SELECT，优先考虑「软删除」
SELECT id, status FROM orders
WHERE status = 'cancelled' AND created_at < '2025-01-01';
-- 确认无误后再删：
DELETE FROM orders
WHERE status = 'cancelled' AND created_at < '2025-01-01';
```

- **软删除 vs 硬删除**：业务核心表（用户、订单、商品）通常**不真删行**，而是增加 `is_deleted`（0/1）或 `deleted_at` 时间戳列，用 `UPDATE` 标记删除，这样万一误操作或要财务审计，数据永远还在。
- **`DELETE` vs `TRUNCATE`**：`DELETE FROM t` 逐行删除、可加 `WHERE`、可回滚；`TRUNCATE TABLE t`（MySQL / PG 支持，SQLite 无此关键字）直接清空整表并重置自增计数器，速度极快但往往不可回滚，不要在生产乱敲。
- **常见防错习惯**：① 写 `UPDATE` 时先敲表名和 `WHERE`，最后回头填 `SET`；② 涉及资金/库存更新时把校验条件写进 `WHERE`（如 `AND balance >= 100`）；③ PostgreSQL / SQLite 3.35+ 还支持 `RETURNING` 直接把改完后的新值返回给程序核对。
- **随堂小练**：给 `products` 表里的 `id = 3` 商品增加 50 个库存，写出完整的“先查 → 改 → 核对”三步 SQL；再写出把 `'pending'` 状态且金额为 0 的测试订单删除的 `DELETE` 前置检查查询。

## 阶段二：聚合统计与多表关联精通（第 6–12 课）

### 第 6 课 `【核心必学】` 聚合函数：`COUNT / SUM / AVG / MAX / MIN` 的细节坑

> **大白话类比**：聚合函数就是把一列成千上万行数字，**压缩成 1 个汇总指标**（相当于 Excel 底部的“计数 / 求和 / 平均值 / 最大值 / 最小值”）。

```sql
SELECT
  COUNT(*)                 AS 总订单行数,      -- 含 NULL 行
  COUNT(amount)            AS 有金额订单数,    -- 跳过 amount 为 NULL
  COUNT(DISTINCT user_id)  AS 下单用户数_UV,   -- 去重统计用户数
  COALESCE(SUM(amount), 0) AS 总金额_GMV,      -- 无匹配行兜底为 0
  ROUND(AVG(amount), 2)    AS 客单价_不含NULL, -- 分母忽略 NULL
  MAX(amount)              AS 最大单笔金额,
  MIN(amount)              AS 最小单笔金额
FROM orders
WHERE status = 'paid';
```

- **必须牢记的 3 个 `NULL` 统计坑**：
  1. **`COUNT(*)` ≠ `COUNT(col)`**：假设 `users` 表有 4 人，其中 1 人没填 `phone`，`COUNT(*)` 返回 `4`，而 `COUNT(phone)` 返回 **`3`**！用 `COUNT(col)` 算总行数很容易悄悄少算。
  2. **`AVG(col)` 分母会忽略 `NULL`**：假设 4 笔订单金额是 `100, 200, 300, NULL`，`AVG(amount)` 算的是 `(100+200+300)/3 = 200`，不是 `/4 = 150`！如果业务里 `NULL` 代表“0 元”，必须写成 `AVG(COALESCE(amount, 0))`。
  3. **空结果集的 `SUM` 是 `NULL`**：查询某天 0 单时的 GMV，`SUM(amount)` 返回 `NULL` 而不是 `0`，直接参与加减运算会把整个结果变成 `NULL`（`NULL + 100 = NULL`）。养成习惯包一层 `COALESCE(SUM(amount), 0)`。
- **整数除法陷阱（SQLite / PostgreSQL 必坑）**：在 SQLite 和 PG 里，`1 / 2` 的结果是 **`0`** 而不是 `0.5`（MySQL 默认是 `0.5000`）！算转化率、占比时务必写 `COUNT(a) * 1.0 / COUNT(b)` 或乘以 `100.0` 转成小数再算百分比。
- **随堂小练**：写一条 SQL 统计 `users` 表的总人数、已填手机号人数、未填手机号人数（提示：`COUNT(*) - COUNT(phone)`），以及手机号填写率百分比（保留 1 位小数）。

### 第 7 课 `【核心必学】` 分组汇总：`GROUP BY` 与 `WHERE` vs `HAVING`

> **大白话类比**：统计全校各班成绩时，**`WHERE` 是分组前先刷掉缺考同学**（针对原始每一行），**`GROUP BY` 是按班级分堆**，**`HAVING` 是算完每班平均分后，只留下均分 ≥ 85 的优秀班级**（针对分完组之后的汇总指标）。

```sql
-- 统计「已支付」订单中，总成交额 >= 200 且至少下了 2 单的用户
SELECT
  user_id,
  COUNT(*)              AS order_cnt,
  SUM(amount)           AS total_gmv,
  ROUND(AVG(amount), 2) AS avg_order_amount
FROM orders
WHERE status = 'paid'        -- ① 分组前过滤：先踢掉未支付/已取消
GROUP BY user_id             -- ② 按用户分堆
HAVING SUM(amount) >= 200    -- ③ 分组后过滤：只留成交额达标组
   AND COUNT(*) >= 2
ORDER BY total_gmv DESC;
```

- **铁律：`SELECT` 里没套聚合函数的列，必须出现在 `GROUP BY` 里！**
  - 错写法：`SELECT user_id, created_at, SUM(amount) FROM orders GROUP BY user_id;`（一个用户有 5 个订单、5 个不同时间，数据库不知道该给你展示哪一个 `created_at`）
  - 在 PostgreSQL、开启 `ONLY_FULL_GROUP_BY` 的 MySQL 8+ 中这会**直接报错**；SQLite 虽有时不报错，但会随便吐一个值，极度危险。
- **`WHERE` vs `HAVING` 黄金分工**：
  - 能写在 `WHERE` 里的行级条件（如 `status = 'paid'`、`created_at >= '2026-01-01'`），**绝不要拖到 `HAVING` 里再筛**！提前过滤掉 90% 无关行，分组聚合会快好几倍。
  - `HAVING` 只用来筛**必须等分完组才能知道的结果**（如 `SUM(amount) >= 200`、`COUNT(DISTINCT product_id) >= 3`）。
- **方言提示**：SQLite 允许在 `HAVING` 里直接引用 `SELECT` 别名（如 `HAVING total_gmv >= 200`），MySQL 8+ 多数场景也容忍，但 **PostgreSQL 严格禁止在 `HAVING` 里用 `SELECT` 别名**，必须老老实实重复写 `HAVING SUM(amount) >= 200` 才能三库通用。
- **随堂小练**：按商品表 `products` 的 `category` 分组，统计每个类目的商品数、平均单价和总销量，只保留平均单价 ≥ 80 元的类目，按总销量降序排列。

### 第 8 课 `【核心必学】` SQL 真正的执行顺序（颠覆 90% 新手的认知）

> **大白话类比**：你写 SQL 像“点菜”一样先说“我要看哪些列”（`SELECT`），但数据库后厨**真正干活**必须先“去仓库搬原料”（`FROM / JOIN`）→“挑掉坏菜叶”（`WHERE`）→“分装打包”（`GROUP BY`）→“称重筛掉不够格的包”（`HAVING`）→“最后才摆盘贴标签”（`SELECT`）。

| 书写顺序 | 真正执行顺序 | 核心动作 | 此时能用 `SELECT` 别名吗？ |
| --- | --- | --- | --- |
| 1. `SELECT` | **⑤ `SELECT`** | 计算表达式、起 `AS` 别名、窗口函数求值 | —（正在生成别名） |
| 2. `FROM` / `JOIN` | **① `FROM` / `JOIN`** | 确定数据源、执行 `ON` 连接生成工作集 | ❌ 不能 |
| 3. `WHERE` | **② `WHERE`** | 按行过滤（此时还不能用 `SUM`/`COUNT`） | ❌ 不能 |
| 4. `GROUP BY` | **③ `GROUP BY`** | 把满足 `WHERE` 的行按列分堆 | ❌ 不能（标准 SQL） |
| 5. `HAVING` | **④ `HAVING`** | 对分好堆的结果做聚合条件过滤 | ❌ 不能（标准 SQL） |
| 6. `DISTINCT` | **⑥ `DISTINCT`** | 去掉输出列完全相同的重复行 | — |
| 7. `ORDER BY` | **⑦ `ORDER BY`** | 按指定列或别名排序 | ✅ 可以。 |
| 8. `LIMIT` / `OFFSET` | **⑧ `LIMIT` / `OFFSET`** | 截取最终需要返回的那几行 | ✅ 可以 |

```sql
-- 一眼看懂报错原因：
SELECT
  id,
  price * sales AS gmv          -- 别名 gmv 在第 ⑤ 步才诞生！
FROM products
WHERE gmv > 10000          -- ❌ 错！执行 WHERE 时 gmv 还不存在
ORDER BY gmv DESC;         -- ✅ 对！执行 ORDER BY 时已算好

-- 正确写法：在 WHERE 里写原表达式，或者先包一层子查询/CTE
SELECT id, price * sales AS gmv
FROM products
WHERE price * sales > 10000
ORDER BY gmv DESC;
```

- **这个顺序还能一次性解释 4 大经典困惑**：
  1. 为什么 `WHERE` 里不能用 `SUM()`？因为 `GROUP BY` 在第 ③ 步还没开始。
  2. 为什么窗口函数不能写在 `WHERE` 里？因为窗口函数也在第 ⑤ 步 `SELECT` 才算。
  3. 为什么 `ORDER BY` 里能用别名？因为它在第 ⑦ 步。
  4. 为什么 `LIMIT` 不改变 `SUM()` 的结果？因为 `LIMIT` 在最后第 ⑧ 步才切行数。
- **随堂小练**：不看表格，尝试口述 SQL 的 8 步执行顺序；并解释为什么“先查 `SELECT * FROM products WHERE sales > 500 LIMIT 2`”和“把 `ORDER BY sales DESC` 加上再 `LIMIT 2`”含义完全不同。

### 第 9 课 `【核心必学】` 互动工具——SQL 四大 JOIN 结果可视化对比器
#### 核心内容

**一句话：多表关联是 SQL 从“单表筛选”跃升到“业务报表”的第一道分水岭。**

多表关联是 SQL 从“单表筛选”跃升到“业务报表”的第一道分水岭！

先用下方互动对比器点一点 **`INNER JOIN`、`LEFT JOIN`、`RIGHT JOIN`、`FULL OUTER JOIN`**，直观看看左表 `users`（含从未下单的王五）与右表 `orders`（含孤儿订单 103）如何配对、哪些行被保留、哪些单元格会补上 `NULL`：

<!-- WIDGET:sql_join_viz -->

除了上面可视化器里的 4 种连接，实战里还有第 5 种经常用来**造日期骨架或组合矩阵**的 **`CROSS JOIN`（笛卡尔积）**：左表 3 行 × 右表 4 行，不加 `ON` 条件直接两两配对生成 `3 × 4 = 12` 行。

```sql
-- 1. INNER JOIN：只要两边都能配对上的用户与订单（交集）
SELECT u.id, u.name, o.id AS oid, o.amount
FROM users u
INNER JOIN orders o ON u.id = o.user_id;

-- 2. LEFT JOIN：保留全部用户，没下单的用户订单列补 NULL
SELECT u.id, u.name, o.id AS oid, o.amount
FROM users u
LEFT JOIN orders o ON u.id = o.user_id;

-- 3. RIGHT JOIN：保留全部订单，孤儿单的用户列补 NULL
SELECT u.id, u.name, o.id AS oid, o.amount
FROM users u
RIGHT JOIN orders o ON u.id = o.user_id;

-- 4. CROSS JOIN：生成「所有城市 × 所有商品类目」完整组合骨架
SELECT c.city, p.category
FROM (SELECT DISTINCT city FROM users) c
CROSS JOIN (SELECT DISTINCT category FROM products) p;
```

- **三种数据库方言差异**：**PostgreSQL** 与 **SQLite 3.39+** 原生支持全部 5 种 JOIN；老版本 SQLite（< 3.39）不支持 `RIGHT/FULL OUTER JOIN`；**MySQL 8+ 仍不原生支持 `FULL OUTER JOIN`**，需要用 `LEFT JOIN ... UNION ALL ... RIGHT JOIN ... WHERE left.id IS NULL` 来等价模拟。
#### 核查与边界

- **随堂小练**：如果 `users` 有 3 人、其中 1 人未下单，`orders` 有 5 笔有效订单（每人至少归属这 2 位已下单用户）外加 1 笔 `user_id = 99` 的异常单，请口算 `INNER JOIN`、`LEFT JOIN`、`RIGHT JOIN`、`FULL OUTER JOIN` 分别会返回多少行。
### 第 10 课 `【核心必学】` 多表 `JOIN` 实战：`ON` vs `WHERE` 的致命区别

> **大白话类比**：把 `LEFT JOIN` 想象成“**先让左表所有员工全员到场，再给每人配发对应的报销单**”。条件写在 **`ON`** 里，决定“哪张报销单能配给员工”（没配上的员工照样在场，报销单位置空着）；条件写在 **`WHERE`** 里，是配完之后“**再把不符合条件的人直接赶出会场**”！

```sql
-- ✅ 正确：查每个用户及已支付订单（没付过钱的用户照样保留）
SELECT
  u.id,
  u.name,
  o.id AS paid_order_id,
  COALESCE(o.amount, 0) AS paid_amount
FROM users u
LEFT JOIN orders o
  ON u.id = o.user_id
 AND o.status = 'paid';   -- 右表过滤写在 ON 里，不删未匹配用户

-- ❌ 错误：右表条件放进 WHERE，把 LEFT JOIN 退化成了 INNER JOIN
SELECT u.id, u.name, o.id AS paid_order_id, o.amount
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
WHERE o.status = 'paid';  -- NULL = 'paid' 为 UNKNOWN，整行被踢掉
```

- **排查“从未下单 / 从未支付的沉默用户”黄金模板**：

```sql
SELECT u.id, u.name, u.city
FROM users u
LEFT JOIN orders o ON u.id = o.user_id AND o.status = 'paid'
WHERE o.id IS NULL;        -- 故意筛出右表没匹配上的行，就是沉默用户！
```

- **多表 `JOIN` 必防的“一对多放大（Fan-out）”陷阱**：
  一张订单（`orders`，金额 300）对应 3 条商品明细（`order_items`）。如果直接 `FROM orders o JOIN order_items oi ON o.id = oi.order_id` 然后写 `SUM(o.amount)`，这笔 300 元的订单会被算 **3 次 = 900 元**。
  - **防翻车口诀**：**在明细表粒度上算明细金额（`SUM(oi.qty * oi.unit_price)`），主表金额先按 `order_id` 聚合或去重后再 `JOIN`！**（附录 C2 有完整可复现实验）。
- **随堂小练**：同时关联 `users`、`orders`、`order_items`、`products` 四张表，查出每个用户买过的商品总件数 `SUM(oi.qty)` 和明细总消费 `SUM(oi.qty * oi.unit_price)`，确保连没下过单的用户也出现在结果里（提示：全程 `LEFT JOIN`，并用 `COALESCE(..., 0)` 兜底）。

### 第 11 课 `【核心必学】` `CASE WHEN` 条件打标与“行转列”透视报表

> **大白话类比**：`CASE WHEN ... THEN ... ELSE ... END` 就是 Excel 里的 **`IF(...)` 多重嵌套函数**，只不过写起来比 Excel 的 7 层括号清爽一百倍！它还能配合 `SUM(...)` 做出 Excel 数据透视表一样的“横排分列统计”。

```sql
-- 1. 条件打标：给用户按累计消费划分价值层级
SELECT
  user_id,
  SUM(amount) AS total_spent,
  CASE
    WHEN SUM(amount) >= 1000 THEN '高价值 VIP'
    WHEN SUM(amount) >= 300  THEN '中价值客户'
    ELSE '潜力新客'
  END AS user_segment
FROM orders
WHERE status = 'paid'
GROUP BY user_id;

-- 2. 条件聚合（行转列透视）：一条 SQL 看清各城市各状态订单与 GMV
SELECT
  u.city,
  COUNT(o.id) AS 总订单数,
  SUM(CASE WHEN o.status = 'paid'      THEN 1 ELSE 0 END) AS 已支付单数,
  SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END) AS 已取消单数,
  SUM(CASE WHEN o.status = 'paid' THEN o.amount ELSE 0 END) AS 已支付GMV
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
GROUP BY u.city;
```

- **两个非常容易忽略的细节**：
  1. **`CASE WHEN` 从上到下匹配，命中第一条立刻停止！** 所以数值范围一定要按严格递增或递减写（如果先写 `WHEN spent >= 100`，那 `spent = 2000` 也会提前命中第一条，永远走不到后面的 `>= 1000`）。
  2. **忘写 `ELSE` 会默认返回 `NULL`**：在 `SUM(CASE WHEN ... THEN 1 END)` 里忘写 `ELSE 0`，如果整组都没命中，结果是 `NULL` 而不是 `0`。写 `COUNT(CASE WHEN cond THEN 1 END)` 则刚好可以利用“忽略 `NULL`”来计数（结果恒为 ≥ 0 的整数）。
- **方言提示**：PostgreSQL 还提供更优雅的 `COUNT(*) FILTER (WHERE status = 'paid')` 语法；但 **`SUM(CASE WHEN ... THEN 1 ELSE 0 END)` 在 SQLite / MySQL / PG / Oracle / Hive / Spark 100% 通用**，写报表优先用后者。
- **随堂小练**：用 `products` 表写一条 `CASE WHEN` 透视报表，一行同时输出“数码商品数”、“家居商品数”、“图书商品数”以及“单价 ≥ 200 的高价商品总库存”。

### 第 12 课 `【核心必学】` 结果合并：`UNION ALL` vs `UNION` 与日期字符串常用函数
#### 核心内容

**一句话：结果合并：UNION ALL vs UNION 与日期字符串常用函数。**

> **大白话类比**：`JOIN` 是把两张表**横向拼宽**（增加列）；`UNION` / `UNION ALL` 是把两份结构相同的结果**纵向摞高**（增加行），好比把“2025 年归档订单”和“2026 年在线订单”上下粘成一张总表。

```sql
-- 1. UNION ALL：直接上下拼接（不去重、不排序、极快！）
SELECT id, amount, '在线库' AS source FROM orders WHERE status = 'paid'
UNION ALL
SELECT id, amount, '模拟补单' AS source
FROM (SELECT 999 AS id, 88.00 AS amount);

-- 2. 集合差/交（找两份名单的差异）：SQLite / PG 原生支持 EXCEPT / INTERSECT
-- 例如：买过数码的用户 - 买过家居的用户
SELECT DISTINCT o.user_id FROM orders o
JOIN order_items oi ON o.id = oi.order_id
JOIN products p ON p.id = oi.product_id
WHERE p.category = '数码'
EXCEPT
SELECT DISTINCT o.user_id FROM orders o
JOIN order_items oi ON o.id = oi.order_id
JOIN products p ON p.id = oi.product_id
WHERE p.category = '家居';
```

- **`UNION ALL` vs `UNION` 性能铁律**：`UNION` 会隐式做一次全量排序去重，数据量大时极慢且吃内存。**只要业务上确定不会重复（或你本来就要保留明细），永远优先用 `UNION ALL`！** 另外上下两部分必须**列数相同、对应列类型兼容**，列名以第一段 `SELECT` 为准。
- **高频通用与三库方言函数速查**：

| 需求 | SQLite | MySQL 8+ | PostgreSQL |
| --- | --- | --- | --- |
| 空值兜底 | `COALESCE(a, b, 0)` | `COALESCE(a, b, 0)` | `COALESCE(a, b, 0)` |
| 除零保护 | `a * 1.0 / NULLIF(b, 0)` | `a / NULLIF(b, 0)` | `a * 1.0 / NULLIF(b, 0)` |
| 字符串拼接 | `a \|\| '-' \|\| b` | `CONCAT(a, '-', b)` | `a \|\| '-' \|\| b` |
| 提取年月 | `strftime('%Y-%m', dt)` | `DATE_FORMAT(dt, '%Y-%m')` | `TO_CHAR(dt, 'YYYY-MM')` |
| 日期加 1 天 | `date(dt, '+1 day')` | `DATE_ADD(dt, INTERVAL 1 DAY)` | `dt + INTERVAL '1 day'` |
| 当前时间 | `datetime('now','localtime')` | `NOW()` | `NOW()` |

- **避坑**：`NULLIF(b, 0)` 是防“除以 0 报错”的黄金技巧——当分母 `b = 0` 时返回 `NULL`（除法结果安全变成 `NULL` 而不是崩溃），再外包一层 `COALESCE(..., 0)` 就稳如泰山。
#### 核查与边界

- **随堂小练**：用 `UNION ALL` 合并 `products` 表里的“热销品（`sales >= 600`）”和“高价品（`price >= 200`）”（多加一列 `tag` 区分来源），观察同时满足两个条件的商品是否出现 2 次，再换成 `UNION` 对比区别。
## 阶段三：复杂业务报表利器——子查询、CTE 与窗口函数（第 13–18 课）

### 第 13 课 `【进阶精通】` 子查询与 `EXISTS` vs `IN`

> **大白话类比**：子查询就是“**套娃查询**”——先把里面那句 `SELECT` 算出的结果当成临时值或临时表，再交给外层 `SELECT` 继续筛选或计算。

```sql
-- 1. 标量子查询（返回 1 行 1 列）：查出价格高于平均价的商品
SELECT id, title, price
FROM products
WHERE price > (SELECT AVG(price) FROM products);

-- 2. 相关子查询 + EXISTS：至少有 1 笔已支付订单的用户（找到即停）
SELECT u.id, u.name
FROM users u
WHERE EXISTS (
  SELECT 1 FROM orders o
  WHERE o.user_id = u.id AND o.status = 'paid'
);

-- 3. 查出「从未下单」的用户：永远用 NOT EXISTS，绝不乱用 NOT IN！
SELECT u.id, u.name
FROM users u
WHERE NOT EXISTS (
  SELECT 1 FROM orders o WHERE o.user_id = u.id
);
```

- **SQL 第二大隐藏地雷——`NOT IN` 遇上 `NULL` 整句归零！**
  - 假设 `orders` 表混进哪怕 1 笔 `user_id IS NULL` 脏数据，`WHERE u.id NOT IN (1, 2, NULL)` 会展开成 `u.id != 1 AND u.id != 2 AND u.id != NULL`。
  - 因为 `u.id != NULL` 恒为 `UNKNOWN`，整个 `AND` 表达式永远无法为 `TRUE`，结果直接返回 **0 行** 且没有任何报错。
  - **保命规则**：排查“不在名单里”一律改写为 **`NOT EXISTS`** 或 **`LEFT JOIN ... WHERE right.id IS NULL`**。
- **`EXISTS` vs `IN` 怎么选？** 现代优化器（PG / MySQL 8+ / SQLite）在无 `NULL` 时常会把两者重写成类似的半连接；直观记忆是：子查询结果集很小（如 `IN ('paid','refunded')` 或几十行配置表）用 `IN` 最清爽；子查询是大表且存在索引关联列时用 `EXISTS` 更安全且不会踩 `NULL` 坑。
- **随堂小练**：用 `products` 写一条标量子查询，找出“销量低于同表平均销量、但单价高于同表平均单价”的商品；再把“查询从未买过数码类商品的用户”分别用 `NOT EXISTS` 写出来。

### 第 14 课 `【进阶精通】` CTE（`WITH` 公共表表达式）：把 80 行天书 SQL 写成像流水账一样清爽
#### 核心内容

**一句话：把 80 行天书 SQL 写成像流水账一样清爽。**

> **大白话类比**：嵌套 4 层的子查询就像“套娃里的俄罗斯小说”，别人读代码要从最里面往外倒着看；而 **`WITH`（CTE，Common Table Expression）** 就像写菜谱：**第一步切菜 → 第二步调汁 → 第三步下锅**，每一步都起一个好懂的名字，最后 `SELECT` 一眼读完。

```sql
-- 多步串联 CTE：先算每个用户的已支付 GMV，再打标签，再汇总报表
WITH paid_orders AS (
  -- 第 1 步：只留已支付订单，并按用户汇总
  SELECT user_id, SUM(amount) AS gmv
  FROM orders
  WHERE status = 'paid'
  GROUP BY user_id
),
user_tiers AS (
  -- 第 2 步：给用户分层（直接引用上一步的 paid_orders）
  SELECT
    user_id,
    gmv,
    CASE WHEN gmv >= 300 THEN 'VIP' ELSE 'Normal' END AS tier_label
  FROM paid_orders
)
-- 第 3 步：输出最终汇总报表
SELECT tier_label, COUNT(*) AS user_cnt, SUM(gmv) AS tier_gmv
FROM user_tiers
GROUP BY tier_label;
```

- **CTE 的 3 大实战优势**：① **可读性拉满**：复杂报表拆成 3–6 个清晰步骤，同事 Code Review 10 秒看懂；② **可复用**：同一个 CTE 可以在后续步骤里引用多次，不用复制粘贴一大段子查询；③ **容易分段调试**：哪一步数字不对，直接把末尾改成 `SELECT * FROM paid_orders LIMIT 10;` 就能单步验收。
- **加分彩蛋——`WITH RECURSIVE`（递归 CTE）造连续日期表**：报表里如果某天一单都没有，直接 `GROUP BY dt` 会漏掉那一天。用递归 CTE 就能零依赖生成连续 7 天日历：

```sql
-- SQLite 生成 2026-12-01 至 2026-12-07 连续日期
-- （MySQL/PG 语法类似，日期加减改用 INTERVAL）
WITH RECURSIVE days(dt) AS (
  SELECT '2026-12-01'
  UNION ALL
  SELECT date(dt, '+1 day') FROM days WHERE dt < '2026-12-07'
)
SELECT dt FROM days;
-- 预期输出：7 行，从 2026-12-01 依次到 2026-12-07
```

- **常见误区**：MySQL 8+ / PG 12+ 默认会把只引用一次的简单 CTE 自动内联优化，但若你在一条 SQL 里反复引用超大 CTE 多次，务必用 `EXPLAIN` 确认是否发生重复扫描；**不要忘记 `WITH` 后面多个 CTE 之间用逗号 `,` 分隔，最后一个 CTE 后面不加逗号直接接主 `SELECT`！**
#### 核查与边界

- **随堂小练**：用 2 个串联 CTE 改写一个需求：第 1 步 `cat_sales` 计算每个商品类目的总销售额 `price * sales`，第 2 步 `avg_cat` 计算所有类目销售额的平均值，最后查出销售额高于平均值的类目。
### 第 15 课 `【进阶精通】` 窗口函数（Window Function）入门：分组计算却“不折叠行数”！

> **大白话类比**：`GROUP BY` 像把全班 50 个同学的成绩单**碾成 1 张纸**“班级平均分”，每个同学原本的名字和分数都没了；而**窗口函数 `OVER (PARTITION BY ...)`** 像在每个同学的成绩单旁边**额外贴一张便利贴**，写上“你所在班级的平均分、总分、以及你比平均分高多少”——**50 行明细完完整整一行不少！**

```sql
-- 同行展示：价格 + 所属类目均价 + 价差 + 占类目总销量百分比
SELECT
  id, title, category, price,
  ROUND(AVG(price) OVER (PARTITION BY category), 2) AS cat_avg_price,
  ROUND(price - AVG(price) OVER (PARTITION BY category), 2)
    AS diff_from_avg,
  ROUND(sales * 100.0 / SUM(sales) OVER (PARTITION BY category), 1)
    AS cat_sales_pct
FROM products
ORDER BY category, price DESC;
```

**预期输出（SQLite 实跑，5 行完整保留无折叠）**：

| id | title | category | price | cat_avg_price | diff_from_avg | cat_sales_pct |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| 5 | SQL 实战手册 | 图书 | 68 | 68.0 | 0.0 | 100.0 |
| 3 | 保温咖啡杯 | 家居 | 79 | 79.0 | 0.0 | 100.0 |
| 1 | 无线降噪耳机 | 数码 | 299 | 212.33 | 86.67 | 48.6 |
| 2 | 机械键盘 87 键 | 数码 | 249 | 212.33 | 36.67 | 29.4 |
| 4 | 无线充电底座 | 数码 | 89 | 212.33 | -123.33 | 22.0 |

- **窗口函数的万能语法骨架**：
  `函数名(参数) OVER ( [PARTITION BY 分组列] [ORDER BY 排序列] [ROWS/RANGE 窗口范围] )`
  - `PARTITION BY` 类似 `GROUP BY`，决定“按谁分窗”（省略则整张表是一个大窗口）。
  - `ORDER BY` 决定窗口内的顺序（对排名、累计求和、`LAG/LEAD` 必不可少）。
  - 注意：**一旦在 `SUM(x) OVER (...)` 里加上了 `ORDER BY`**，它就从“全组总和”自动变成了“**从窗口第一行累计到当前行的滚动和**”！
- **头号禁区：窗口函数不能直接写在 `WHERE` / `GROUP BY` / `HAVING` 里！**
  回想第 8 课的执行顺序：窗口函数在第 ⑤ 步 `SELECT` 才计算完毕，而 `WHERE` 在第 ② 步早就跑完了！想按窗口函数的结果筛选（比如取 `rn <= 3`），**必须包一层 CTE 或子查询**，在外层 `WHERE` 里筛选。
- **方言提示**：SQLite 3.25+、MySQL 8.0+、PostgreSQL 9+ 对窗口函数语法**高度统一**，一套写法走天下。
- **随堂小练**：查询 `orders` 表中每笔已支付订单的 `id`、`user_id`、`amount`，并额外增加两列：该用户的“历史累计总消费”（不折叠行）以及“本单占该用户总消费的百分比”。

### 第 16 课 `【进阶精通】` 3 个常用排名函数：`ROW_NUMBER()` vs `RANK()` vs `DENSE_RANK()`

> **大白话类比**：一场跑步比赛出现了两个并列第一（100 分、100 分、90 分），发牌时有 3 种规矩——**抽签排座不准并列**（`ROW_NUMBER`）、**奥运会奖牌榜并列后跳号**（`RANK`）、**只要分数相同就并列且后面紧接排第 2**（`DENSE_RANK`）。

| 原始分数 | `ROW_NUMBER()` | `RANK()` | `DENSE_RANK()` | 典型业务场景 |
| --- | --- | --- | --- | --- |
| 100 | `1` | `1` | `1` | 去重取最新一条、严格限定每组 N 行 |
| 100 | `2` | `1` | `1` | 榜单允许并列、按奖牌规则发奖金 |
| 90 | `3` | `3` | `2` | 查“前 3 档高分/高薪”（并列算同一档） |

```sql
-- 高频王牌需求：取出「每个类目销量 Top-2」的商品
WITH ranked AS (
  SELECT
    id, category, title, sales,
    ROW_NUMBER() OVER (
      PARTITION BY category ORDER BY sales DESC, id ASC
    ) AS rn,
    RANK() OVER (
      PARTITION BY category ORDER BY sales DESC
    ) AS rk,
    DENSE_RANK() OVER (
      PARTITION BY category ORDER BY sales DESC
    ) AS drk
  FROM products
)
SELECT category, title, sales, rn, rk, drk
FROM ranked
WHERE rn <= 2  -- 必须放在外层 WHERE！
ORDER BY category, rn;
```

**预期输出（SQLite 实跑）**：

| category | title | sales | rn | rk | drk |
| :---: | :--- | :---: | :---: | :---: | :---: |
| 图书 | SQL 实战手册 | 610 | 1 | 1 | 1 |
| 家居 | 保温咖啡杯 | 1450 | 1 | 1 | 1 |
| 数码 | 无线降噪耳机 | 860 | 1 | 1 | 1 |
| 数码 | 机械键盘 87 键 | 520 | 2 | 2 | 2 |

- **别忘了加次级排序列（Tie-breaker）！** 用 `ROW_NUMBER()` 取 Top-N 或去重时，如果两行 `sales` 一模一样，不加 `, id ASC` 每次运行拿到的“第 1 名”可能会随机互换；加上唯一列 `id` 后，结果就 100% 可复现。
- **延伸利器——`NTILE(n)` 分桶**：想把全站用户按总消费均分成 4 档（前 25% 叫顶级、最后 25% 叫普通），写 `NTILE(4) OVER (ORDER BY gmv DESC)` 一行搞定。
- **常见坑**：`WHERE ROW_NUMBER() OVER (...) <= 2` 在 SQLite / MySQL / PG 里都会直接报错（提示窗口函数不能用于 WHERE）。（注：Snowflake / DuckDB / BigQuery 有 `QUALIFY` 语法糖，但在三库通用的 SQL 里乖乖包一层 CTE 最稳）
- **随堂小练**：用 `orders` 表写出“每个用户金额最大的 1 笔已支付订单”完整 SQL（用 `ROW_NUMBER()` + `WHERE rn = 1`），并思考如果改用 `RANK()` 且某用户有 2 笔最高金额完全相同的订单，结果行数会发生什么变化。

### 第 17 课 `【进阶精通】` 同比环比与累计求和：`LAG / LEAD` 与滑动窗口 `ROWS BETWEEN`

> **大白话类比**：以往想拿“昨天的销售额”跟今天比，新手要自己把同一张表 `LEFT JOIN` 一遍，又丑又慢；现在 **`LAG` 就像往上一行偷看一眼**，**`LEAD` 就像往下一行偷看一眼**，而 **`ROWS BETWEEN` 就像套着一个会随你滑动的取景框**，框住最近 7 天一起求和或算均值。

```sql
WITH daily_gmv AS (
  -- 先按天汇总已支付 GMV（substr 截取前 10 位 'YYYY-MM-DD' 三库通用）
  SELECT
    SUBSTR(created_at, 1, 10) AS dt,
    SUM(amount) AS gmv
  FROM orders
  WHERE status = 'paid'
  GROUP BY SUBSTR(created_at, 1, 10)
)
SELECT
  dt,
  gmv,
  -- 1. 取上一期 GMV，无上一期时兜底为 0
  LAG(gmv, 1, 0) OVER (ORDER BY dt) AS prev_gmv,
  -- 2. 环比增长率（%）注意 NULLIF 防除 0！
  ROUND((gmv - LAG(gmv, 1) OVER (ORDER BY dt)) * 100.0
        / NULLIF(LAG(gmv, 1) OVER (ORDER BY dt), 0), 1) AS mom_pct,
  -- 3. 历史累计 GMV（从第 1 行累加到当前行）
  SUM(gmv) OVER (
    ORDER BY dt
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
  ) AS running_gmv,
  -- 4. 近 3 行滑动总和（2 改 6 即经典 7 日移动汇总）
  SUM(gmv) OVER (
    ORDER BY dt
    ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
  ) AS rolling_3_gmv
FROM daily_gmv
ORDER BY dt;
```

- **两个必须盯死的细节**：
  1. **`ROWS BETWEEN` vs `RANGE BETWEEN`**：默认不写框架子句时是 `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`——如果排序列有**重复日期或重复金额**，`RANGE` 会把并列的行打包一起累加，造成诡异的阶梯跳变！写**按行滑动窗口**时，请明确写死 **`ROWS BETWEEN`**。
  2. **缺天陷阱**：如果 12 月 3 日一单都没有，`daily_gmv` 表里就没有 12 月 3 日这一行，此时 `LAG(gmv, 1)` 拿到的是 12 月 2 日（隔了两天）！严谨日报表要先用第 14 课的连续日期表 `LEFT JOIN` 补齐 0，再做 `LAG` 或 `6 PRECEDING` 才是真正的自然日 7 日滑动。
- **随堂小练**：把上面 SQL 里的 `LAG(gmv, 1)` 改写成 `LEAD(gmv, 1)` 看看得到的是哪一行的值；再把 `rolling_3_gmv` 改成计算“近 3 行平均 GMV”（`AVG(gmv)`）。

### 第 18 课 `【进阶精通】` 经典大厂面试/业务题：连续登录 3 天与留存率怎么写？

这两道题是数据分析师、后端开发、BI 工程师面试的**常青树**，拆开看全是前面学过的 `LEFT JOIN`、`ROW_NUMBER()` 和日期函数的组合拳。我们先建一张 `user_logins(user_id, login_date)` 活跃表（同一用户同一天可能登录多次，**第一步永远先去重！**）：

#### 题目一：经典「连续登录 ≥ 3 天」——日期减行号法（Gaps and Islands）

> **核心灵感**：如果一个人 `12-01, 12-02, 12-03` 连续登录，排序行号是 `1, 2, 3`。你把「登录日期 − 行号」算一下，会发现三天算出的**锚点日期竟然完全相同**（都是 `11-30`）！一旦中间断了一天变成 `12-05`（行号 `4`），锚点日期立刻跳成 `12-01`！再按 `(user_id, anchor)` 分组 `HAVING COUNT(*) >= 3` 一秒出答案。

```sql
-- SQLite 通用写法（MySQL 8+ 换 DATE_SUB(login_date, INTERVAL rn DAY)；
-- PostgreSQL 换 login_date::date - rn）
WITH dedup_logins AS (
  -- 必须先去重！防止同日登录 3 次被误判
  SELECT DISTINCT user_id, login_date FROM user_logins
),
numbered AS (
  SELECT
    user_id,
    login_date,
    ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) AS rn
  FROM dedup_logins
),
islands AS (
  SELECT
    user_id,
    login_date,
    date(login_date, '-' || rn || ' day') AS grp_anchor
  FROM numbered
)
SELECT
  user_id,
  MIN(login_date) AS start_dt,
  MAX(login_date) AS end_dt,
  COUNT(*)        AS consecutive_days
FROM islands
GROUP BY user_id, grp_anchor
HAVING COUNT(*) >= 3;
```

#### 题目二：经典「新增用户次日留存率（D1 Retention）」

```sql
WITH first_login AS (
  SELECT user_id, MIN(login_date) AS first_dt
  FROM user_logins
  GROUP BY user_id
)
SELECT
  f.first_dt AS 新增日期,
  COUNT(DISTINCT f.user_id) AS 当日新增人数,
  COUNT(DISTINCT l.user_id) AS 次日留存人数,
  ROUND(
    COUNT(DISTINCT l.user_id) * 100.0
    / NULLIF(COUNT(DISTINCT f.user_id), 0), 1
  ) AS 次日留存率_pct
FROM first_login f
LEFT JOIN user_logins l
  ON f.user_id = l.user_id
 -- MySQL 用 DATE_ADD；PG 用 f.first_dt + 1
 AND l.login_date = date(f.first_dt, '+1 day')
GROUP BY f.first_dt
ORDER BY f.first_dt;
```

- **高频扣分点**：① 忘记 `DISTINCT user_id, login_date`，结果用户同一天刷了 3 次 App 就被误算成“连续登录 3 天”；② 次日留存条件错写进 `WHERE` 导致 `LEFT JOIN` 退化、算出的留存率永远是 `100%`。
- **随堂小练**：把次日留存 SQL 扩展成一张同时展示「次日留存（+1 day）」和「第 7 日留存（+7 day）」的留存宽表（提示：把 `ON` 条件放宽成 `OR`，再用 `COUNT(DISTINCT CASE WHEN ... THEN l.user_id END)` 分别计数）。

## 阶段四：建表规范、事务与 SQL 性能调优深入（第 19–24 课）

### 第 19 课 `【进阶精通】` 建表设计与数据类型避坑（别拿 `FLOAT` 存钱）

> **大白话类比**：建表就像设计快递柜的格子尺寸。格子选小了放不下、选错了会把玻璃杯摔碎（金额丢精度），而且一旦塞满几百万个包裹再改格子，停机搬家成本极高。

```sql
-- 接近生产规范的订单表 DDL（PostgreSQL / MySQL 8+ / SQLite 通用）
CREATE TABLE orders (
  id           INTEGER PRIMARY KEY,         -- 主键：唯一且非空
  order_no     VARCHAR(32) NOT NULL UNIQUE, -- 业务单号唯一，防重单
  user_id      INTEGER NOT NULL REFERENCES users(id),
  status       VARCHAR(16) NOT NULL DEFAULT 'pending'
               CHECK (status IN (
                 'pending','paid','cancelled','refunded'
               )),                          -- CHECK 拦截非法脏状态
  amount_cents BIGINT NOT NULL
               CHECK (amount_cents >= 0),   -- 整数「分」存钱零误差
  created_at   VARCHAR(19) NOT NULL         -- PG 用 TIMESTAMPTZ
);
```

- **4 条选型原则**：
  1. **金额绝不用 `FLOAT` / `DOUBLE`**：二进制浮点数算 `0.1 + 0.2 = 0.30000000000000004`，月底对账永远差几分钱！一律用 **`DECIMAL(12, 2)`** 或**整数最小单位“分”（`BIGINT`）**。
  2. **手机号 / 身份证 / 邮编一律存 `VARCHAR`**：因为它们不会参与加减乘除，且可能有前导 `0` 或末尾 `X`，存成数字还会引发隐式类型转换让索引失效。
  3. **时间列存统一标准格式**：推荐 `ISO-8601`（`'2026-12-01 09:30:00'`），字符串排序和自然时间顺序完全一致；跨时区系统在 PG 用 `TIMESTAMPTZ`，MySQL 统一存 UTC。
  4. **把脏数据挡在数据库门外**：合理使用 `NOT NULL`、`UNIQUE`、`CHECK` 和 `DEFAULT`——程序代码有 bug 时，数据库约束是最后一道防线。
- **随堂小练**：审视“用 `FLOAT` 存商品价格、用 `INT` 存手机号、用 `TEXT` 存订单状态不加约束”这 3 个坏设计，逐条写出可能导致的具体线上故障以及正确类型。

### 第 20 课 `【进阶精通】` 事务（Transaction）与 ACID：转账扣款为什么必须“同生共死”？
**一句话：事务（Transaction）与 ACID：转账扣款为什么必须“同生共死”。**

> **大白话类比**：A 给 B 转 100 元包含“A 余额减 100”和“B 余额加 100”两步。如果在两步之间突然断电或报错，就会出现“A 扣了钱、B 没收到”的灾难！**事务**就是把多条 SQL 打包成一个不可分割的原子操作——要么**全部成功提交（`COMMIT`）**，要么**全部撤回原样（`ROLLBACK`）**。

| 特性 | 含义 | 大白话解释 |
| --- | --- | --- |
| **A** Atomicity（原子性） | 全成功或全回滚 | 扣款成功但入账失败？自动撤销扣款 |
| **C** Consistency（一致性） | 遵守所有约束守恒 | 转账前后两人总金额之和不变，余额不变负 |
| **I** Isolation（隔离性） | 并发事务互不偷看脏状态 | A 转账做到一半，别人查不到中间状态 |
| **D** Durability（持久性） | 提交后断电也不丢 | `COMMIT` 返回成功，数据就已落盘安全 |

```sql
-- 原子转账/库存扣减演示（含 SAVEPOINT 局部回滚）
BEGIN; -- 开启事务（MySQL 也支持 START TRANSACTION）

UPDATE accounts SET balance_cents = balance_cents - 10000
WHERE user_id = 1 AND balance_cents >= 10000; -- 防透支写进 WHERE

UPDATE accounts SET balance_cents = balance_cents + 10000
WHERE user_id = 2;

SAVEPOINT after_transfer; -- 打存档点
INSERT INTO audit_log(msg) VALUES ('transfer 100 yuan');
-- 日志失败可局部回滚：ROLLBACK TO SAVEPOINT after_transfer;

COMMIT; -- 全部无误，一次性生效
```

- **高并发必知**：如果两个请求同时抢最后 1 件库存，单靠程序“先 `SELECT stock` 看到 1 → 再 `UPDATE stock = 0`”一定会超卖！正确做法是把判断放进原子 `UPDATE` 里（`WHERE id = 1 AND stock >= 1`），并检查**受影响行数是否等于 1**（等于 0 就说明被别人抢走了，立刻 `ROLLBACK` 提示售罄）。
- **方言提示**：SQLite 是文件级写锁（同一时刻只允许一个写事务，推荐开启 `PRAGMA journal_mode = WAL;` 提升并发读性能）；MySQL 默认隔离级别是 `REPEATABLE READ`，PostgreSQL 默认是 `READ COMMITTED`。
- **随堂小练**：如果一段批处理脚本在 `UPDATE` 了 500 条订单后程序崩溃且未执行 `COMMIT`，重新连上数据库会看到这 500 条被改了吗？（提示：想想原子性与自动提交 `autocommit` 的区别）

#### 深度补强：脏读、不可重复读与 InnoDB `ReadView`

- 事务隔离级别描述并发事务之间能看到多少对方的中间状态。 脏读是读到了另一个事务尚未提交、之后可能回滚的数据；不可重复读是同一事务内两次读同一行，第二次看到了另一个事务已经提交的修改；幻读更偏向“同一范围查询的结果集变了”，例如两次按条件查询突然多出或少了一行。
- 不同数据库、不同隔离级别对它们的保证不完全相同，面试和设计时要说清楚具体引擎与语句类型。

- InnoDB 的 MVCC 通过 `ReadView` 和 `Undo Log` 给一致性读提供版本判断。 一个简化的 ReadView 会记录：创建时仍活跃的读写事务 ID 集合 `m_ids`、最小活跃事务 ID、下一个将分配的事务 ID，以及创建者自己的事务 ID。
- 读取一行时，看该行当前版本的事务 ID：如果就是本事务，自己修改当然可见；如果小于最小活跃 ID，说明创建视图前已经提交，通常可见；如果大于等于下一个事务 ID，说明是视图创建后启动的事务，不可见；若落在活跃集合里，说明创建视图时对方还没提交，也不可见。 不可见时沿着 Undo 版本链找更早的版本。

- 隔离级别影响 ReadView 的创建时机：READ COMMITTED 通常每条一致性读语句创建新视图，所以能看到其他事务在语句之间新提交的数据；REPEATABLE READ 在事务第一次一致性读时创建并复用视图，因此同一事务的普通 SELECT 通常保持同一快照。
- 这里说的是“普通一致性读”；`UPDATE`、`DELETE`、`SELECT ... FOR UPDATE` 等当前读会读取最新版本并借助锁保证并发语义，不能把快照读的结论直接套到当前读。

- 还要注意“可重复读”不等于“整个事务看到所有表永远不变”：自己事务的写入可见，当前读可能看到更新后的数据，DDL 或某些特殊语句也有自己的规则。 长事务一直持有旧 ReadView 时，Undo Log 不能过早清理，历史版本会堆积，数据库空间和回滚段压力都会增加。
- 排查时看事务是否长时间未提交、是否有大事务扫描，而不是只把隔离级别调高或调低。 隔离级别是并发正确性和吞吐之间的选择，必须用并发测试验证业务不变量。

#### 深度补强：Undo Log、Redo Log、Binlog 与两阶段提交

- 三种日志解决的不是同一个问题。
- **Undo Log** 保存事务修改前的逻辑信息，用于回滚和 MVCC 读取旧版本；**Redo Log** 是 InnoDB 存储引擎层的重做日志，记录数据页发生了什么变化，用于崩溃恢复和 WAL（先写日志再刷数据页）；**Binlog** 是 MySQL Server 层的二进制日志，记录提交的逻辑变更，用于主从复制、按时间点恢复和审计。
- 把 Redo 和 Binlog 都说成“备份 SQL”会掩盖它们的层次和恢复方式。

- Undo Log 不是“把整张表备份一份”。 它按修改记录保存撤销信息，事务回滚时逆序恢复，MVCC 通过 Undo 版本链构造旧快照；提交后 Undo 也不能立刻全部删除，因为可能还有旧 ReadView 需要。
- Redo Log 通常由固定大小的日志文件和循环写入组成，LSN 标识日志位置，checkpoint 表示哪些修改已经刷盘；崩溃后从 checkpoint 向前重放 Redo。 它保证已提交事务的修改在异常重启后能恢复，但实际耐久性还受 `innodb_flush_log_at_trx_commit` 等刷盘策略影响。

- Binlog 有三种常见格式：STATEMENT 记录 SQL（可能受不确定性函数影响）、ROW 记录行变更（更利于复制一致性但日志可能更大）、MIXED 由系统按语句选择。 Binlog 的写入与刷盘同样有策略，复制延迟、日志保留期和 binlog 文件增长要纳入容量规划。
- Redo 与 Binlog 若不一致，主库恢复出的数据和从库回放的日志就会分叉，因此 InnoDB 使用内部两阶段提交协调二者。

- 两阶段提交的核心顺序是：事务准备阶段把 Redo 标记为 prepare 并落盘；随后写 Binlog；Binlog 完成并满足持久化条件后，再把 Redo 标记为 commit。
- 崩溃恢复时，如果看到 prepare 的 Redo，会根据对应 Binlog 是否完整决定提交还是回滚，从而让主库数据和可从 Binlog 恢复的逻辑变更保持一致。
- 这不是应用程序跨多个服务的 Seata/XA 分布式事务，也不意味着“只要有两阶段提交就绝不丢数据”：刷盘参数设为性能优先时，断电仍可能丢最近事务；半同步复制和副本确认也有窗口。

- 排障要把三类日志分开看：主从数据不一致先看 Binlog 格式、过滤规则和回放错误；崩溃恢复慢看 Redo 重放与刷盘；Undo 膨胀看长事务、旧 ReadView 和 purge 进度。 备份恢复流程要在测试环境演练，验证全量备份加 Binlog 回放能恢复到指定时间点，不能只在文档里写“有 Binlog 即可”。
- 任何日志都含业务数据，日志文件、备份和复制通道都要做访问控制与加密。

#### 深度补强：意向锁、记录锁、间隙锁与临键锁

- InnoDB 的表级意向锁（IS、IX）主要用来表示“这个事务准备在某些行上加共享锁或排他锁”，而不是直接锁住一整张表的数据。 这样，当另一个事务请求表级排他锁时，不必逐行检查是否已有行锁，只需看意向锁是否冲突。 意向锁之间大多兼容，IS 与 IX 可以共存，表级 X 锁则可能被它们阻塞。
- 理解它的作用是让表锁与行锁协同，不要把它误认为“给整张表加锁”。

行级锁要看索引记录和索引范围：

| 锁 | 作用对象 | 典型意义 |
|---|---|---|
| Record Lock | 单个索引记录 | 锁住已存在的具体行 |
| Gap Lock | 两条索引记录之间的间隙 | 阻止别的事务向间隙插入，防幻读 |
| Next-Key Lock（临键锁） | 记录锁加前面的间隙，区间通常左开右闭 | InnoDB 可重复读下常见的范围锁组合 |
| Insert Intention | 插入位置前的间隙 | 不同位置插入可以并发，但可能与间隙锁冲突 |

- 临键锁并不是“所有查询都自动锁全表”。 普通一致性读靠 MVCC 看快照，不加行锁；`SELECT ... FOR UPDATE`、`SELECT ... FOR SHARE`、`UPDATE`、`DELETE` 等当前读会在扫描到的索引范围加锁。
- 唯一索引等值命中已存在行时，锁可能退化为记录锁；等值条件找不到记录时，可能锁住相邻间隙；没有可用索引的范围扫描可能扫描并锁住很多记录，甚至形成事实上的大范围阻塞。 间隙锁之间是否兼容、什么时候释放，取决于隔离级别、语句、索引和事务边界。

- 锁问题的排查要从执行计划和事务顺序入手：先看查询是否走索引、扫描了多少行、事务持有哪些锁，再看两个事务是否以相反顺序更新同一组记录。 死锁不一定是“数据库 bug”，而可能是业务锁顺序不一致或长事务持有锁后再调用远程服务。 把锁粒度缩小、按固定顺序访问、缩短事务、为高并发写入设计重试和幂等，通常比猛调隔离级别更有效。
- 修改隔离级别或关闭间隙锁前，必须重新验证幻读、唯一性、复制与业务不变量。
### 第 21 课 `【进阶精通】` B+ 树索引直觉：为什么加了索引快 1,000 倍，乱加索引又会拖慢写入？

> **大白话类比**：没有索引查书，只能从第 1 页翻到第 1,000 页（**全表扫描**）。**索引就是书前面的拼音目录（B+ 树）**——有序分层存放，哪怕表里有 **1,000 万行**，也只需要 3–4 次树节点跳转就能精确定位！但目录越多，书里每次新增/修改一行内容，都得同时更新好几份目录，写入自然变慢。

```sql
-- 1. 单列普通索引：加速按手机号精确查找用户
CREATE INDEX idx_users_phone ON users(phone);

-- 2. 联合索引（复合索引）：黄金顺序「等值列在前，范围/排序列在后！」
-- 加速：WHERE user_id = 1 AND status = 'paid' ORDER BY created_at DESC
CREATE INDEX idx_orders_user_status_created
ON orders(user_id, status, created_at);

-- 3. 删除不再使用的冗余索引，给写入松绑
DROP INDEX IF EXISTS idx_users_phone;
```

- **联合索引的「最左前缀原则」**：
  建了 `(a, b, c)` 联合索引，相当于按电话簿“**姓氏 → 名字 → 手机号**”排序。它能加速以下查询前缀：
  - `WHERE a = 1` ✅
  - `WHERE a = 1 AND b = 2` ✅
  - `WHERE a = 1 AND b = 2 AND c > 10` ✅
  - `WHERE b = 2`（跳过了最左列 `a`）❌ 就像没说姓氏直接查名字，目录完全帮不上忙。
  - `WHERE a = 1 AND c > 10` → 只能用到 `a` 这一列，`c` 用不上（中间断了 `b`）。
- **“覆盖索引”与“回表”**：如果查询是 `SELECT user_id, created_at FROM orders WHERE user_id = 1`，所需字段**全部都在 `idx_orders_user_status_created` 索引里**，数据库直接从索引吐结果，无需再“回表”查主数据行，快到飞起！这就是为什么第 2 课反复强调别乱写 `SELECT *`。
- **什么字段不该建索引？** ① 区分度极低的列（如只有 2 个值的 `gender`，选一半还不如直接扫表）；② 频繁被 `UPDATE` 的小表；③ 已经作为联合索引最左前缀的重复单列索引（建了 `(a, b)` 通常不用再单独建 `(a)`）。
- **随堂小练**：你有一张千万行订单表，最常跑的 SQL 是 `WHERE status = 'paid' AND created_at >= '2026-12-01' ORDER BY created_at DESC`。请问联合索引该建成 `(created_at, status)` 还是 `(status, created_at)`？说明理由。

#### 深度补强：非聚簇索引、回表与覆盖索引

- InnoDB 的主键索引是聚簇索引，叶子页里直接放整行数据（或指向溢出页的引用），所以按主键查找通常一次索引树就能拿到记录。 非聚簇索引（二级索引）则是另一棵 B+树，叶子保存索引列的值和主键值；先查二级索引得到主键，再回聚簇索引取其余列，这个二次查找叫回表。
- 非聚簇索引不是“没有聚簇索引的另一种独立表”，它仍然按 B+树组织，只是叶子不携带完整行。

- 因此，`SELECT * FROM user WHERE email = ?` 即使 `email` 有索引，也可能要先扫二级索引再回表；如果查询只需要索引里已有的列，优化器可能只扫二级索引就返回，这叫覆盖索引，执行计划里常见 `Using index`。
- 覆盖索引能减少回表随机 IO，但把很多列都塞进二级索引会增加索引页大小、写放大和存储空间，不能把“所有查询都建覆盖索引”作为默认策略。

一个常见误区是认为主键一定越短越好或 UUID 一定不能用。二级索引都携带主键，主键过大会让每个索引变大；随机主键在插入时更容易造成页分裂和缓存局部性变差；顺序自增主键有利于顺序写入，但也可能带来热点。主键选择要结合写入模式、复制、分库分表和业务标识，确认是否使用代理键，而不是只凭某条口诀。

- 排查慢查询时，先确认用了哪个索引、是否回表、回表次数、扫描行数和返回行数。 `EXPLAIN` 只能展示优化器估计与访问方式，复杂查询还需要 `EXPLAIN ANALYZE`、慢日志和实际 IO/行数验证。 若索引选择率低，优化器可能宁愿全表扫描；若统计信息过期，估计可能严重偏离。
- 不要为了让执行计划“好看”而强行加索引提示，先更新统计信息、改写可索引条件，再评估覆盖索引或联合索引的真实收益。

#### 深度补强：最左匹配与索引下推（ICP）

- 联合索引 `(a, b, c)` 像先按 a 排、a 相同再按 b 排、最后按 c 排的电话簿。 B+树的前缀有序性决定了最左匹配：条件包含 a，或者 a 与 b，或者 a、b、c 的连续前缀，通常能按索引顺序定位；只查 b 或只查 c，不能直接跳过前面的 a 去按索引顺序找。
- 条件顺序在 SQL 文本里可以打乱，优化器会识别 `WHERE b=? AND a=?` 仍然可用 `(a,b)`，关键是条件是否覆盖前缀，不是书写先后。

- 范围条件会改变后续列的使用方式。 例如 `a = ? AND b > ? AND c = ?` 可以用 a、b 做范围定位，但 c 在 b 的范围内通常不能继续缩小索引扫描区间；它可能仍被用于索引下推过滤。 `a > ? AND b = ?` 也不能把 b 当作独立的前缀定位。
- 联合索引的列顺序要根据查询模式、选择性和排序需求设计，不能只看“哪个列过滤性强”就把它放第一位。

- 索引下推（Index Condition Pushdown，ICP）是 MySQL 5.6 引入的优化：存储引擎在遍历索引时，尽量用索引中已有的列先过滤，再把满足条件的行返回 Server 层，减少不必要的回表。
- `EXPLAIN` 中的 `Using index condition` 表示可能使用了 ICP；它和 `Using index` 不同，后者更接近覆盖索引直接返回。 ICP 只能利用索引列和存储引擎可执行的条件，不能把子查询、非索引列上的复杂表达式都变成“索引过滤”，也不是所有版本、引擎、分区表都同样适用。

- 可以用一个场景验证：联合索引 `(user_id, status, created_at)`，查询 `user_id = ? AND status > ? AND created_at < ?`。
- 索引先定位 user_id，再在 status 范围扫描并按 created_at 过滤；如果回表很多，ICP 可能在索引层先挡掉一部分行，但 created_at 仍未必是连续的索引范围。 看执行计划、Handler_read 计数、扫描行数与实际耗时，比只看“有没有用索引”更准确。
- 索引不是越多越好，过多联合索引会拖慢写入并占用缓冲池，新增前要做真实查询画像。
### 第 22 课 `【进阶精通】` 看懂 `EXPLAIN` 执行计划与 6 大索引失效现场

> **大白话类比**：优化慢 SQL 不能靠猜！给任何一条 SQL 前面加上 **`EXPLAIN`**，数据库就会把它的“作战地图”打出来——到底有没有用上目录？有没有把千万行数据掏出来临时硬排序？一眼现形。

```sql
-- 三大数据库查看执行计划命令：
-- SQLite:      EXPLAIN QUERY PLAN SELECT ...
-- MySQL 8+:    EXPLAIN SELECT ...  （或 EXPLAIN ANALYZE SELECT ... 实跑耗时）
-- PostgreSQL:  EXPLAIN ANALYZE SELECT ...

-- 重点盯住信号词：
-- ✅ 好：SEARCH...USING INDEX / ref,range,const / Index Scan
-- ❌ 坏：SCAN <table>（全表扫描）/ ALL / Seq Scan
-- ⚠️ 警报：USE TEMP B-TREE FOR ORDER BY / Using filesort

EXPLAIN QUERY PLAN
SELECT id, amount, created_at
FROM orders
WHERE user_id = 1 AND status = 'paid'
ORDER BY created_at DESC;
```

#### 生产环境最常踩的 6 大索引失效现场

| # | 失效写法 ❌ | 为什么失效 | 正确改写 ✅ |
| --- | --- | --- | --- |
| 1 | `WHERE YEAR(created_at) = 2026` | 对索引列套函数，目录无法直接比对 | `WHERE created_at >= '2026-01-01' AND created_at < '2027-01-01'` |
| 2 | `WHERE phone = 13800138000` | `phone` 是字符型，漏引号触发隐式转换 | `WHERE phone = '13800138000'` |
| 3 | `WHERE title LIKE '%耳机'` | 左模糊通配符开头，无法定位 B+ 树区间 | `WHERE title LIKE '无线%'`（或上全文检索 FTS） |
| 4 | 联合索引 `(a, b, c)` 只查 `WHERE b = 2` | 违反最左前缀原则 | 补齐前导列条件，或调整索引列顺序 |
| 5 | `WHERE indexed_col = 1 OR unindexed_col = 2` | `OR` 右侧无索引，被迫回退全表扫描 | 给右侧补索引，或拆成 `UNION` |
| 6 | 低区分度列写 `!=` / `NOT IN` | 命中行数比例过高，优化器主动放弃索引 | 改写为精准正选 `IN (...)` 或范围查询 |

- **黄金优化流程**：① 定位慢 SQL（慢查询日志）；② `EXPLAIN` 抓出 `SCAN / ALL / Seq Scan` 与临时排序；③ 逐条核对上面 6 个坑改写 SQL 或补精准联合索引；④ **再次 `EXPLAIN` 验证前后变化**。
- **随堂小练**：下面这条 SQL 哪里会让索引失效？请改写成走索引的版本：`SELECT id, amount FROM orders WHERE amount * 100 >= 5000 AND SUBSTR(created_at, 1, 7) = '2026-12';`

### 第 23 课 `【进阶精通】` SQL 注入防线：为什么绝对不能用字符串拼接写 SQL？
#### 核心内容

**一句话：SQL 注入防线：为什么绝对不能用字符串拼接写 SQL。**

> **大白话类比**：拼接字符串写 SQL，就像把顾客填在纸条上的名字直接剪下来粘进“执行命令书”里。万一坏人把名字写成 **“张三; 顺便把所有订单全删了”**，数据库就会忠实照做！**参数化查询**则是先印好带空白填格的固定表格，无论顾客填什么内容，都只会被当成**纯文字**塞进格子里，永远不可能改变命令结构。

```python
import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users(id INT, name TEXT, role TEXT)")
conn.execute(
    "INSERT INTO users VALUES "
    "(1, 'admin', 'superuser'), (2, 'zhangsan', 'user')"
)

user_input = "' OR '1'='1"   # 经典注入载荷！

# ❌ 灾难写法：字符串拼接篡改 WHERE 语义，拖走全库！
bad_sql = f"SELECT id, name, role FROM users WHERE name = '{user_input}'"
print("拼接结果(全库泄露!):", conn.execute(bad_sql).fetchall())

# ✅ 安全写法：参数化占位符，输入严格当成纯文本
safe_sql = "SELECT id, name, role FROM users WHERE name = ?"
print("参数化结果(安全):", conn.execute(safe_sql, (user_input,)).fetchall())
```

**预期输出（Python 3 实跑）**：

```text
拼接结果(全库泄露!): [(1, 'admin', 'superuser'), (2, 'zhangsan', 'user')]
参数化结果(安全): []
```

- **三大主流驱动的占位符写法对照**：
  - **Python `sqlite3`**：使用 `?`（如 `WHERE name = ?`）
  - **MySQL（PyMySQL / mysql-connector）/ PostgreSQL（psycopg）**：使用 `%s`（注意：虽然长得像格式化符号，但它**不是**字符串 `%` 拼接，而是传第二个参数元组 `cur.execute(sql, (val,))`）
  - **PostgreSQL 原生 / Go `pgx` / Node `pg`**：使用 `$1, $2`
- **特别盲区——表名、列名、`ORDER BY` 方向不能用 `?` 占位！**
  占位符只能绑定“数据值”。当业务需要用户选择按哪列排序时，**必须做严格白名单映射**，绝不能直接拼接用户输入：

```python
ALLOWED_SORT = {"price": "price", "sales": "sales", "id": "id"}
sort_col = ALLOWED_SORT.get(user_sort_param, "id") # 越界回退默认值
direction = "DESC" if user_dir_param == "desc" else "ASC"
sql = (
    f"SELECT id, title, price FROM products "
    f"ORDER BY {sort_col} {direction} LIMIT ?"
)
```

#### 核查与边界

- **随堂小练**：检查一句代码 `sql = "SELECT * FROM orders WHERE status = '%s'" % req_status` 为什么看似用了 `%s` 却依然有 SQL 注入漏洞？应该如何正确改写？
### 第 24 课 `【进阶精通】` 独立完成一套“电商经营分析 5 张核心报表 SQL”
#### 核心内容

**一句话：恭喜通关全部 23 课核心知识。**

- 这一课我们把学到的 **`CREATE TABLE`、聚合、`LEFT JOIN`、`CTE`、`ROW_NUMBER()`、`ROWS BETWEEN` 滑动窗口、`EXPLAIN QUERY PLAN`** 全部串成一条真实可跑的 SQL 实战脚本。 把它保存或放进 Python `sqlite3` 即可一键验收。


```sql
-- ============ 0. 初始化电商样例库 ============
CREATE TABLE users (
  id INTEGER PRIMARY KEY, name TEXT, city TEXT, created_at TEXT
);
CREATE TABLE products (
  id INTEGER PRIMARY KEY, title TEXT, category TEXT, price DECIMAL(10,2)
);
CREATE TABLE orders (
  id INTEGER PRIMARY KEY, user_id INTEGER,
  status TEXT, amount DECIMAL(10,2), created_at TEXT
);
CREATE TABLE order_items (
  id INTEGER PRIMARY KEY, order_id INTEGER,
  product_id INTEGER, qty INTEGER, unit_price DECIMAL(10,2)
);

INSERT INTO users VALUES
  (1,'张三','北京','2026-11-25'),(2,'李四','上海','2026-11-28'),
  (3,'王五','广州','2026-12-01'),(4,'赵六','杭州','2026-12-02'),
  (5,'钱七','深圳','2026-12-03');   -- 钱七从未下单（用于沉默用户报表）

INSERT INTO products VALUES
  (1,'无线耳机','数码',299),(2,'机械键盘','数码',249),(3,'充电底座','数码',89),
  (4,'保温杯','家居',79),(5,'台灯','家居',159),(6,'SQL 实战','图书',68);

INSERT INTO orders VALUES
  (101,1,'paid',378,'2026-12-01'),(102,2,'paid',249,'2026-12-01'),
  (103,1,'paid',159,'2026-12-02'),(104,3,'cancelled',299,'2026-12-02'),
  (105,3,'paid',157,'2026-12-03'),(106,4,'paid',299,'2026-12-04'),
  (107,2,'paid',68,'2026-12-05'),(108,1,'paid',89,'2026-12-06'),
  (109,4,'paid',159,'2026-12-07');

INSERT INTO order_items VALUES
  (1,101,1,1,299),(2,101,4,1,79),(3,102,2,1,249),(4,103,5,1,159),
  (5,104,1,1,299),(6,105,3,1,89),(7,105,6,1,68),(8,106,1,1,299),
  (9,107,6,1,68),(10,108,3,1,89),(11,109,5,1,159);

-- ============ 报表 1：每日 GMV、订单数、UV 与客单价 ============
SELECT
  created_at AS dt,
  COUNT(*) AS order_cnt,
  COUNT(DISTINCT user_id) AS uv,
  SUM(amount) AS gmv,
  ROUND(SUM(amount) * 1.0 / COUNT(DISTINCT user_id), 2) AS arppu
FROM orders
WHERE status = 'paid'
GROUP BY created_at
ORDER BY dt;

-- ============ 报表 2：每个类目销量 Top-2（剔除已取消） ============
WITH paid_items AS (
  SELECT oi.product_id, oi.qty
  FROM order_items oi
  INNER JOIN orders o ON o.id = oi.order_id AND o.status = 'paid'
),
prod_sales AS (
  SELECT p.category, p.id, p.title, COALESCE(SUM(pi.qty), 0) AS total_qty
  FROM products p
  LEFT JOIN paid_items pi ON pi.product_id = p.id
  GROUP BY p.category, p.id, p.title
),
ranked AS (
  SELECT *, ROW_NUMBER() OVER (
    PARTITION BY category ORDER BY total_qty DESC, id ASC
  ) AS rn
  FROM prod_sales
)
SELECT category, title, total_qty, rn
FROM ranked WHERE rn <= 2 ORDER BY category, rn;

-- ============ 报表 3：注册但从未完成支付的沉默用户 ============
SELECT u.id, u.name, u.city, u.created_at
FROM users u
LEFT JOIN orders o ON u.id = o.user_id AND o.status = 'paid'
WHERE o.id IS NULL;

-- ============ 报表 4：7 日滑动累计 GMV（含日环比） ============
WITH daily AS (
  SELECT created_at AS dt, SUM(amount) AS gmv
  FROM orders WHERE status = 'paid' GROUP BY created_at
)
SELECT
  dt,
  gmv,
  SUM(gmv) OVER (
    ORDER BY dt ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
  ) AS rolling_7_gmv,
  ROUND((gmv - LAG(gmv, 1) OVER (ORDER BY dt)) * 100.0
        / NULLIF(LAG(gmv, 1) OVER (ORDER BY dt), 0), 1) AS dod_pct
FROM daily
ORDER BY dt;

-- ============ 报表 5：联合索引并验证 EXPLAIN QUERY PLAN ============
CREATE INDEX idx_orders_user_status_dt
ON orders(user_id, status, created_at);
EXPLAIN QUERY PLAN
SELECT id, amount, created_at
FROM orders
WHERE user_id = 1 AND status = 'paid'
ORDER BY created_at DESC;
-- 预期：SEARCH orders USING INDEX idx_orders_user_status_dt
```

**5 张报表关键实跑结果验收（SQLite）**：
- **报表 1**（首尾）：`2026-12-01` → 2 单、UV=2、GMV=627、ARPPU=313.5；`2026-12-07` → 1 单、GMV=159。
- **报表 2**（Top-2）：`图书/SQL 实战(2)`；`家居/台灯(2)、保温杯(1)`；`数码/无线耳机(2)、充电底座(2)`。
- **报表 3**（沉默用户）：仅 1 行 **`(5, '钱七', '深圳', '2026-12-03')`**。
- **报表 4**（7 日滑动）：`12-01` 累计 `627`（环比 `None`）→ `12-07` 累计 **`1558`**（环比 `+78.7%`）。
- **报表 5**（执行计划）：`SEARCH orders USING INDEX idx_orders_user_status_dt (user_id=? AND status=?)`。

#### 核查与边界

- **留给你的进阶挑战**：① 给这套 SQL 补上报表 6：“各城市已支付总 GMV 与占全站总 GMV 的百分比（提示：用 `SUM(gmv) OVER ()` 一行算出全站总分母，注意 SQLite 乘 `100.0` 防整数除法）”；② 如果某一天全站 0 成交，`daily` 会漏掉这一天，试着用第 14 课的 `WITH RECURSIVE` 连续日期表 `LEFT JOIN` 补齐 0，再做真正的自然日 7 日滑动。
#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：用 SQLite 建一张只存整数分的流水表，算出每个账户每日净额与累计余额，再用覆盖索引和键集分页替代会随页码变慢的 `OFFSET`。

**Lv1｜零基础最小版**

**要求**：SQLite 3.44+。先建目录：

```powershell
mkdir sql-window-lab
cd sql-window-lab
```

保存为 `window_report.sql`。不把金额存成浮点，窗口函数按日期累计，最后一个查询核对现金总余额：

```sql
PRAGMA foreign_keys = ON;  -- SQLite 默认外键检查关闭，显式打开才能约束关联表
DROP TABLE IF EXISTS ledger_entries;
CREATE TABLE ledger_entries (
  id INTEGER PRIMARY KEY,
  order_id TEXT NOT NULL,
  account TEXT NOT NULL,
  side TEXT NOT NULL CHECK (side IN ('DR', 'CR')),
  amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
  booked_at TEXT NOT NULL
);

INSERT INTO ledger_entries VALUES
  (1, 'ORD-1', 'cash',    'DR', 10000, '2026-12-01T09:00:00Z'),
  (2, 'ORD-1', 'cash',    'CR',    60, '2026-12-01T09:01:00Z'),
  (3, 'ORD-1', 'revenue', 'CR', 10000, '2026-12-01T09:02:00Z'),
  (4, 'ORD-2', 'cash',    'DR',  5000, '2026-12-02T10:00:00Z'),
  (5, 'ORD-2', 'revenue', 'CR',  5000, '2026-12-02T10:01:00Z'),
  (6, 'ORD-3', 'cash',    'CR',  1000, '2026-12-03T11:00:00Z'),
  (7, 'ORD-3', 'revenue', 'DR',  1000, '2026-12-03T11:01:00Z');

WITH signed_entries AS (
  SELECT account,
         substr(booked_at, 1, 10) AS biz_date,
         CASE side WHEN 'DR' THEN amount_cents ELSE -amount_cents END AS net_cents  -- 借方取正、贷方取负，先把符号统一再按日汇总
  FROM ledger_entries
  WHERE account = 'cash'
),
daily AS (
  SELECT biz_date, SUM(net_cents) AS net_cents
  FROM signed_entries
  GROUP BY biz_date
)
SELECT biz_date,
       net_cents,
       SUM(net_cents) OVER (
         ORDER BY biz_date
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW  -- 窗口累计从首日滚到当日，明确得到运行余额
       ) AS running_cents
FROM daily
ORDER BY biz_date;

SELECT SUM(CASE side WHEN 'DR' THEN amount_cents ELSE -amount_cents END) AS ending_cash  -- 期末现金用同一符号口径全量复核，不能只看窗口最后一行
FROM ledger_entries
WHERE account = 'cash';
```

**运行**：

```powershell
sqlite3 ledger.db ".read window_report.sql"
```

**预期输出**：

```text
2026-12-01|9940|9940
2026-12-02|5000|14940
2026-12-03|-1000|13940
13940
```

**真实报错**：把每日净额过滤写成 `WHERE SUM(net_cents) > 0` 会得到 `Runtime error: misuse of aggregate: SUM()`，因为 `WHERE` 在分组前执行，聚合结果还没产生。**修法**：先在 CTE 聚合，再在外层 `WHERE net_cents > 0` 或使用 `HAVING`；核对报表时把“原始流水、聚合结果、总计”三层查询分开。

**Lv2｜进阶升级**

**目录**（报表、索引、执行计划、测试夹具与 EXPLAIN 证据留档）：

```text
sql-window-lab/
├── window_report.sql
├── indexes.sql
├── keyset_page.sql
├── explain/
├── fixtures/
└── README.md
```

为“某账户按时间倒序取下一屏”建立覆盖索引，并把游标从页码改为 `(booked_at, id)`：

```sql
CREATE INDEX IF NOT EXISTS idx_ledger_account_booked_id
ON ledger_entries(account, booked_at DESC, id DESC, side, amount_cents);  -- 索引顺序匹配游标排序键，覆盖查询字段以减少回表

EXPLAIN QUERY PLAN  -- 先用执行计划确认游标查询命中复合索引，再比对真实结果
SELECT id, booked_at, side, amount_cents
FROM ledger_entries
WHERE account = 'cash'
  AND (booked_at, id) < ('2026-12-02T10:00:00Z', 4)
ORDER BY booked_at DESC, id DESC
LIMIT 2;

-- 第 1 页：倒序取 2 条（返回 6、4），把末条 (booked_at, id) 记作下一页游标
SELECT id, booked_at, side, amount_cents
FROM ledger_entries
WHERE account = 'cash'
ORDER BY booked_at DESC, id DESC
LIMIT 2;

-- 第 2 页：严格小于上一页末条游标，应返回 2、1，无重复无遗漏  -- 第二页严格使用上一页末条做游标，防止边界重复
SELECT id, booked_at, side, amount_cents
FROM ledger_entries
WHERE account = 'cash'
  AND (booked_at, id) < ('2026-12-02T10:00:00Z', 4)
ORDER BY booked_at DESC, id DESC
LIMIT 2;
```

`EXPLAIN QUERY PLAN` 应出现 `SEARCH ledger_entries USING COVERING INDEX idx_ledger_account_booked_id`，而不再出现 `SCAN ledger_entries` 或 `USE TEMP B-TREE FOR ORDER BY`；第一页返回 `6 / 4`，第二页返回 `2 / 1`。分页游标要把 `next_booked_at` 与 `next_id` 返回给客户端，禁止只返回 offset。

**Lv3｜准上线加固**

- `.env.example` 只声明数据库只读账号与连接串变量，真实口令、报表导出密钥走密钥中心并加入 `.gitignore`；测试夹具用虚构账户并脱敏。
- 报表任务写 `run_id`、批次日期、扫描行数与耗时，JSON 日志记录慢查询计划；`/healthz` 查进程，readiness 检查数据库，慢查询单独留 EXPLAIN 证据。
- 报表只读副本设查询超时与行数上限；导出任务按日期范围分片并幂等覆盖同一分区，长时间查询收到终止信号后取消并打印进度。
- SQL 全部使用命名参数或占位绑定，禁止拼接用户输入；视图按角色限制列，金额整数分且 `CHECK > 0`，用户只能查被授权账户，分页游标校验长度。
- CI 固定 SQLite 版本并跑窗口边界、重复时间戳、空结果、深分页计划与总额守恒；迁移先向前兼容，发布记录 schema 版本，异常可按旧视图回滚；配套工程见 [SQL 账本骨架](../../projects/sql-ledger-analytics-starter/README.md)。
- **验收 1**：窗口查询得到 3 天净额 `9940/5000/-1000`、累计 `9940/14940/13940`，现金余额与逐笔求和一致为 13940。**验收 2**：键集分页在 10 万行表中仍走覆盖索引，连续两页无重复无遗漏，查询计划不含 `SCAN` 与临时排序。
- **简历**：示例目标：用窗口函数生成 30 天流水报表，深分页全表扫描 0，EXPLAIN 命中复合索引，查询 P95 ≤80 ms。

## 附录
### 附录：速查表与自查清单（合并）

#### 附录 A SQL 常用子句与窗口函数速查表
| 需求 | 推荐写法 |
| --- | --- |
| 空值兜底 | `COALESCE(col, 0)` |
| 找左表独有记录 | `LEFT JOIN b ON a.id=b.aid WHERE b.id IS NULL` |
| 分组取 Top-N | `ROW_NUMBER() OVER (PARTITION BY grp ORDER BY val DESC)` |
| 取上一期对比 | `LAG(val, 1) OVER (ORDER BY dt)` |
| 条件计数 | `SUM(CASE WHEN cond THEN 1 ELSE 0 END)` |

#### 附录 B 常见数据库方言小差异提示
- **字符串拼接**：MySQL 用 `CONCAT(a, b)`，PostgreSQL / SQLite 用 `a || b`。
- **当前时间**：MySQL/PG 用 `NOW()` / `CURRENT_TIMESTAMP`，SQLite 用 `datetime('now', 'localtime')`。
- **分页**：MySQL/PG/SQLite 均支持 `LIMIT n OFFSET m`，SQL Server 用 `OFFSET m ROWS FETCH NEXT n ROWS ONLY`。

### 附录 C：可运行阶梯实验与验收指南（含失败路径）

#### C1 诚实证据边界声明

- 本附录用 **Python 内置的 `sqlite3`**：**不用装任何数据库、10 秒就能跑**——最适合零基础建立 SQL 直觉。**SQLite 语法与 MySQL/PostgreSQL 有方言差异**（日期函数、自增、`LIMIT`、字符串拼接等），换库请按对应官方文档。
- 下面所有输出都是本机 SQLite 实跑；**不是 MySQL/PG 的实测**。本课 `零基础`，照抄就能跑。
- **底线**：只用自己的样例库玩；别把 SQL 学到“会 SELECT * 就算会”（以下 4 个实验专治常见翻车）。

#### C2 阶梯实验（4 个递进：JOIN 放大 → WHERE/HAVING → 窗口函数 ROW_NUMBER() / SUM() OVER / LAG() → 索引进阶）

先把下面整段保存 `sql_lab.py`，`python -X utf8 sql_lab.py` 一键跑（建表+数据+4 个实验全包含）：

```python
# sql_lab.py — 用 Python 内置 sqlite3（零安装）搭迷你业务库
import sqlite3
c = sqlite3.connect(":memory:")
c.executescript("""
CREATE TABLE users(id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE orders(
  id INTEGER PRIMARY KEY, user_id INTEGER,
  created_at TEXT, amount_cents INTEGER
);
CREATE TABLE order_items(
  id INTEGER PRIMARY KEY, order_id INTEGER,
  product TEXT, qty INTEGER, unit_price_cents INTEGER
);
INSERT INTO users VALUES(1,'张三'),(2,'李四'),(3,'王五');
INSERT INTO orders VALUES
  (1,1,'2026-12-01',3000),(2,1,'2026-12-15',5000),
  (3,2,'2026-12-02',2000),(4,2,'2026-11-20',4000),
  (5,3,'2026-12-05',1000);
INSERT INTO order_items VALUES
  (1,1,'鼠标',2,500),(2,1,'键盘',1,2000),
  (3,2,'显示器',1,5000),(4,3,'鼠标',2,500),
  (5,3,'键盘',1,1000),(6,4,'显示器',1,4000),(7,5,'耳机',1,1000);
""")

print("== ① JOIN 重复行放大金额 ==")
sql_dup = """
SELECT o.id, o.amount_cents, COUNT(*) cnt, SUM(o.amount_cents) s
FROM orders o JOIN order_items oi ON oi.order_id = o.id
GROUP BY o.id
"""
print(c.execute(sql_dup).fetchall())
bad_sum = c.execute(
    "SELECT SUM(o.amount_cents) FROM orders o "
    "JOIN order_items oi ON oi.order_id = o.id"
).fetchone()[0]
real_sum = c.execute("SELECT SUM(amount_cents) FROM orders").fetchone()[0]
print("错误总金额:", bad_sum, "应为:", real_sum)
fix_sql = (
    "SELECT SUM(amount) FROM ("
    "SELECT o.id, MAX(o.amount_cents) amount "
    "FROM orders o JOIN order_items oi ON oi.order_id = o.id "
    "GROUP BY o.id)"
)
print("修复(先去重/子查询):", c.execute(fix_sql).fetchone()[0])

print("== ② WHERE vs HAVING ==")
sql_hv = (
    "SELECT u.name, SUM(o.amount_cents) total "
    "FROM users u JOIN orders o ON o.user_id = u.id "
    "GROUP BY u.id HAVING total > 3000"
)
print(c.execute(sql_hv).fetchall())
try:
    c.execute(
        "SELECT u.name, SUM(o.amount_cents) total "
        "FROM users u JOIN orders o ON o.user_id = u.id "
        "WHERE SUM(o.amount_cents) > 3000 GROUP BY u.id"
    )
except Exception as e:
    print("WHERE 里用聚合函数 →", type(e).__name__, str(e))

print("== ③ 窗口函数：ROW_NUMBER / SUM OVER / LAG ==")
sql_rn = (
    "SELECT user_id, id, amount_cents, "
    "ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY amount_cents DESC) rn "
    "FROM orders ORDER BY user_id, rn"
)
for r in c.execute(sql_rn).fetchall():
    print("RN", r)
sql_run = (
    "SELECT user_id, id, "
    "SUM(amount_cents) OVER (PARTITION BY user_id ORDER BY created_at) run "
    "FROM orders ORDER BY user_id, created_at"
)
for r in c.execute(sql_run).fetchall():
    print("RUN", r)
sql_lag = (
    "SELECT user_id, id, amount_cents, "
    "amount_cents - COALESCE("
    "LAG(amount_cents) OVER (PARTITION BY user_id ORDER BY created_at), 0"
    ") diff FROM orders ORDER BY user_id, created_at"
)
for r in c.execute(sql_lag).fetchall():
    print("LAG", r)

print("== ④ EXPLAIN QUERY PLAN：加索引前后 ==")
eqp = (
    "EXPLAIN QUERY PLAN SELECT * FROM orders "
    "WHERE user_id = 1 ORDER BY created_at"
)
print("before:", c.execute(eqp).fetchall())
c.execute(
    "CREATE INDEX idx_orders_user_created ON orders(user_id, created_at)"
)
print("after: ", c.execute(eqp).fetchall())
```

**预期输出（本机 Python 3 实跑，照抄）**

```text
== ① JOIN 重复行放大金额 ==
[(1, 3000, 2, 6000), (2, 5000, 1, 5000), (3, 2000, 2, 4000),
 (4, 4000, 1, 4000), (5, 1000, 1, 1000)]
错误总金额: 20000 应为: 15000
修复(先去重/子查询): 15000
== ② WHERE vs HAVING ==
[('张三', 8000), ('李四', 6000)]
WHERE 里用聚合函数 → OperationalError misuse of aggregate: SUM()
== ③ 窗口函数：ROW_NUMBER / SUM OVER / LAG ==
RN (1, 2, 5000, 1) ...（张三按金额降序：5000第1、3000第2）
RN (2, 4, 4000, 1) ... / RN (3, 5, 1000, 1)
RUN ... RUN (1,2,8000) / RUN (2,3,6000) / RUN (3,5,1000)
LAG ... LAG (1,2,5000,2000) / LAG (2,3,2000,-2000)
== ④ EXPLAIN QUERY PLAN：加索引前后 ==
before: [(3,0,0,'SCAN orders'),(14,0,0,'USE TEMP B-TREE FOR ORDER BY')]
after:  [(4,0,0,'SEARCH orders USING INDEX idx_orders_user_created')]
```
*(完整 `after` 末尾带 `(user_id=?)`)*
（第③段全量 14 行见你本机输出；重点是 RN/RUN/LAG 每行语义）

- **失败路径**：① 把 `orders.amount_cents` 和 `order_items` 多行 JOIN 后直接求和 → 3000 变 6000、全表 20000 应为15000；必须先在子查询按 order 去重（或别对主表金额 SUM）；② `WHERE SUM(...)>3000` 报 `misuse of aggregate`——聚合先把 WHERE 筛完才能按组分 HAVING；③ `LAG` 第一个分区首个为 NULL 用 COALESCE 补0；④ 没建索引前 `SCAN orders` + 临时排序，建 `(user_id, created_at)` 后 `SEARCH ... USING INDEX`。

**SQLite vs MySQL/PG**：日期用 `date('now')` 和 MySQL`NOW()`不同；自增 `INTEGER PRIMARY KEY` 不是 MySQL `AUTO_INCREMENT`；窗口语法三者基本通用（PG/MySQL8+也支持）。以各自官方文档为准。

#### C3 常见翻车排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
|---|---|---|---|
| 一 JOIN 订单就金额翻倍 | 一对多 JOIN 放大行数 | 比 `COUNT(*)` 与父表行数 | 先子查询按主表去重再 JOIN；别 SUM 主表金额 |
| `misuse of aggregate: SUM()` | 在 WHERE 里用聚合 | 看报错原文 | 改 WHERE 筛行、HAVING 筛组 |
| 每组拿不到第一行 | 不会窗口函数 | 用 `ROW_NUMBER() OVER(PARTITION BY..ORDER BY..)` | 包一层 `WHERE rn<=N` 做 Top-N |
| 累计数不对/首行为 NULL | 没用 OVER 的 ORDER BY / LAG 首行 NULL | 看 `SUM OVER (PARTITION ... ORDER BY ...)` | 按时间排序 + COALESCE(LAG(...),0) |
| 明明有索引还是很慢 | 没建对复合索引/排序字段 | `EXPLAIN QUERY PLAN` 看 SCAN | 建 `(user_id, created_at)` 复合索引 → SEARCH |
| 换 MySQL 跑不通 | 方言差异 | 对比函数/自增/引号 | 日期、AUTO_INCREMENT 按 MySQL 官方文档改 |

#### C4 验收自测题（4 题，先答再看）

<details>
<summary>1. `SELECT SUM(o.amount_cents) FROM orders o JOIN order_items ...` 为什么 15000 变 20000？</summary>
一对多 JOIN 让订单 1 的两行 items 复制了整条 order：每行 3000 被计 2 次→6000；全表 15000→20000。修法：先在子查询按 order 去重（MAX）或直接对 orders 表 SUM，再与明细分开算。
</details>

<details>
<summary>2. WHERE 和 HAVING 谁先？为什么 WHERE 不能写 SUM(...)>? </summary>
WHERE 在分组前对行筛（不能看到聚合值）；HAVING 在 GROUP BY 之后对组筛。`WHERE SUM(...)` 报 `misuse of aggregate`；改 `GROUP BY ... HAVING SUM(...)>3000`（先 WHERE 再 GROUP BY 再 HAVING）。
</details>

<details>
<summary>3. 用窗口函数写「每用户金额前 2 的订单」/累计/环比。</summary>

- 前 2 名：`ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY amount_cents DESC) rn`，外层取 `rn <= 2`。
- 累计 / 环比：`SUM(amount_cents) OVER (...)` 与 `amount - COALESCE(LAG(amount) OVER (...), 0)`。

</details>

<details>
<summary>4. `EXPLAIN QUERY PLAN` 看到 SCAN orders 说明什么？怎么变 SEARCH？</summary>

- `SCAN` = 全表扫描（加临时排序）。
- 建 `idx_orders_user_created ON orders(user_id, created_at)` 后变为 `SEARCH ... USING INDEX`，等值列 `user_id` 在前。

</details>


#### R3 定向补强 · sql-zero-to-pro

##### 反适用边界：什么时候不要用
- 小事实表和清晰查询不要为了“性能”提前反范式化；先写正确连接并用真实数据量看执行计划。 复杂报表需要多次聚合时，临时 CTE 能提高可读性，但数据库可能重复计算，物化视图或报表层是否合适要查版本与刷新成本。 SQL 也不该承担网络调用、复杂文本排版或全天候业务调度。
- `NULL` 表示未知，不等于空字符串和 0；`NOT IN` 遇到含 NULL 子查询可能不返回预期，改用 `NOT EXISTS` 或明确排除空值。 批量 DDL 与回填不得直接压在生产大表，先查锁与在线迁移能力。

##### 学习方法：从结果集关系倒推
- 每看一道查询先声明“一行代表什么、唯一键是什么”，画出两份表在连接前的粒度，再写连接条件；行数变多通常不是数据库错，而是多对多没有对齐粒度。 假学习是看到结果凑巧正确就结束：应构造重复、空值、无匹配和同值日期样例，证明结果定义。 练习时先手算小表，再执行查询；若不同写法结果有差异，解释 NULL、连接扩大或排序并列。
- 最后用 `EXPLAIN` 看扫描量和连接算法，但数字受统计信息影响，必须记录数据版本，不能把一次估算当保证。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 线上敲 `UPDATE` / `DELETE` 前，必须先把同一条 `WHERE` 写成 `SELECT COUNT(*)` 跑一遍核对命中行数，最好再包进 `BEGIN; ... ROLLBACK/COMMIT;` 事务里。
2. `LEFT JOIN` 想保留左表全量数据时，对右表的筛选条件务必写在 **`ON` 后面**而不是 `WHERE` 里，否则 `WHERE` 会把右表为 `NULL` 的行滤掉，悄悄退化成 `INNER JOIN`。
3. 涉及 `NOT IN (SELECT ...)` 一律改用 `NOT EXISTS` 或 `LEFT JOIN ... WHERE right.id IS NULL`，彻底规避子查询混入 1 个 `NULL` 导致整句返回 0 行的隐蔽大坑。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 生产高发翻车：在日期索引列上写了 `WHERE YEAR(created_at) = 2026`，或者拿数字去查 `VARCHAR` 手机号忘加引号，导致千万行订单表瞬间放弃索引走全表扫描把 CPU 打满 100%！排查顺序：① 查慢日志定位 SQL；② `EXPLAIN` 看是否 `ALL / Seq Scan`；③ 改写为纯区间范围查询 `>=` / `<` 并补精准联合索引。

### 三、随身工具箱与老手组合口诀
- SQLite CLI / DB Browser for SQLite（零安装单文件秒练全部 SQL 与窗口函数）
- DBeaver Community（免费跨平台多数据库图形化客户端）
- EXPLAIN / EXPLAIN ANALYZE（每条上线慢 SQL 必跑的执行计划体检仪）

> **组合用法口诀**：先理清表粒度与主键 → 用 WITH 拆清晰步骤 → 查空值用 IS NULL / COALESCE → 上线前必跑 EXPLAIN → 改删必先 SELECT 核行


### 精通级毕业验收项目与交付标准（SQL 数据库查询零基础到复杂报表与窗口函数精通（24 课 + 2 附录））

- **综合实战任务**：针对一张典型业务表完成建模、索引设计、执行计划解读与备份恢复演练。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：线上改表与删改前先核对 WHERE 条件并在低峰期留回滚方案。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | `EXPLAIN` 无意外全表扫描，真实在临时库完成一次备份→恢复核对 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 盲目加冗余索引拖慢写入，或从没实际测过备份文件能不能恢复 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |

## 专题精修：MySQL SQL 查询与事务的关键判据与可复现验收

### 现行基线

- 以当前受支持 MySQL 8.0/8.4 为基线；认证采用 caching_sha2_password，应用代码固定字符集并验证实际版本。

### 版本与高风险纠偏

- 禁止 Softonic 下载站、激活绕过、mysql -p明文密码、--initialize-insecure 后保留空 root 密码；图形客户端选 DBeaver Community、MySQL Workbench 或正版 DataGrip。
- MySQL 单行注释 -- 后必须有空格；SELECT DATABASE() 为单数；列名歧义时用反引号，固定字符串用单引号，ANSI 别名用双引号。
- DECIMAL 每 9 位十进制约占 4 字节，金额与账务不用 FLOAT/DOUBLE；DATETIME 在 MySQL 5.6.4+ 占 5 字节，另设小数秒字节。
- CHAR(255) 是 255 字符；VARCHAR 的 65,535 字节受整行共享限制；BLOB 是二进制字节而不是短文本；大文件放对象存储，表里存 URL。
- 补 JSON、TINYBLOB/BLOB、INT(11) 显示宽度废弃说明；DQL 是 Data Query Language，COMMIT/ROLLBACK/SAVEPOINT 属 TCL 而非 DCL。
- MySQL 8 已移除 GRANT ... IDENTIFIED BY，先 CREATE USER 再 GRANT；caching_sha2_password 是默认认证方向，mysql_native_password 已过时。
- DQL 执行顺序为 FROM → JOIN/ON → WHERE → GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY → LIMIT；书写顺序不等于执行顺序。
- 逻辑条件 id>=1 OR id<=3 恒真；限定列表用 IN 或正确 AND；LIMIT 偏移从 0 起，返回第 32、33 行用 OFFSET 31。
- 六大约束要命名；CHECK 用 AND 不用已废弃 &&；显式外键写 REFERENCES 主表字段，InnoDB 不支持 SET DEFAULT 级联动作。
- MySQL 没有 FULL OUTER JOIN，需 LEFT JOIN UNION 去重 RIGHT JOIN；全外结果含交集；UNION 去重，UNION ALL 保留重复且通常更快。
- NOT IN 子查询含 NULL 可能返回空集，优先验证 NOT EXISTS；FROM 后子查询是派生表；ON 与 WHERE 不要把外连接过滤条件放反。
- COUNT(*) 与 COUNT(1) 都统计行，COUNT(列) 才跳过 NULL；TRIM 用 TRIM('a' FROM col)，格式化用 FORMAT(x,2)，聚合条件放 HAVING 且在 ORDER BY 前。
- NOW()、DATE_FORMAT(date,fmt)、DATEDIFF 不可拼错；24 小时制用 %H、分钟用 %i；AVG 算平均，不能拿 COUNT(age) 冒充。
- 事务用 ACID；隔离级别不是越高越好，像教室隔墙越厚越隔离但并发越低；MySQL 8 查询 @@transaction_isolation。
- InnoDB REPEATABLE READ 的快照读靠 MVCC，当前读靠 Next-Key Lock 降低幻读；InnoDB 独立表空间为 .ibd，8.0 不再使用 .frm。
- InnoDB 现代版本支持压缩、只读表空间与 R-Tree；索引遵循 B+Tree 最左前缀，用 EXPLAIN 验证覆盖索引和函数索引。
- 六类常见失效包括前导 %、OR 未全索引、破坏最左前缀、索引列运算、对索引列套函数、隐式类型转换；CRUD 的 R 是 Retrieve，D 是 Delete。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| CHAR | VARCHAR | CHAR 固定长度字符，VARCHAR 变长且长度受行字节上限影响 | 存放固定代码与变长名称要分开评估 |
| DECIMAL | DOUBLE | DECIMAL 精确十进制，DOUBLE 二进制近似浮点 | 金额、税率和账务求和优先 DECIMAL |
| COUNT(*) | COUNT(col) | 前者统计结果行，后者忽略 col 为 NULL 的行 | 统计覆盖率先写清分子分母与空值口径 |
| UNION | UNION ALL | UNION 去重通常需排序，UNION ALL 直接拼接并保留重复 | 只有明确要集合去重时才用 UNION |
| 快照读 | 当前读 | 普通 SELECT 常走 MVCC 快照，锁定读与更新读取最新可见版本并加锁 | 排查并发时要区分语句类型与隔离级别 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| RDBMS | Relational Database Management System | 用表、约束和事务管理关系数据的系统 |
| DDL | Data Definition Language | CREATE/ALTER/DROP 定义结构 |
| DML | Data Manipulation Language | INSERT/UPDATE/DELETE 操作行 |
| DQL | Data Query Language | SELECT 读取结果集 |
| TCL | Transaction Control Language | COMMIT/ROLLBACK/SAVEPOINT 控制事务 |
| MVCC | Multi-Version Concurrency Control | 快照读按版本可见性工作 |

### 最小验证命令

```bash
mysql -u root -p
# 预期：交互输入密码后出现 mysql>，命令历史不保存明文口令
SELECT VERSION(), DATABASE();
# 预期：返回受支持版本与当前数据库名
SELECT @@transaction_isolation;
# 预期：返回当前事务隔离级别，MySQL 8 不用旧 @@tx_isolation
```

### 操作顺序与通过证据

1. **安全连接**：从官方渠道安装 MySQL 和 DBeaver Community/MySQL Workbench，使用 mysql -u root -p 通过证据：不把密码写进 -p 参数或脚本；SHOW DATABASES 成功
2. **验证执行顺序**：对含 WHERE、GROUP BY、HAVING、ORDER BY、LIMIT 的查询执行 EXPLAIN 通过证据：EXPLAIN 显示访问路径，结果与执行顺序模型一致
3. **验证事务锁**：两个会话分别更新同一行，在 COMMIT 前观察阻塞与版本读 通过证据：一个会话等待锁，提交后按隔离级别看到确定结果

### 结构、内存与执行链图解

#### 安装与安全入口

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 安装与安全入口                                                                 │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 官方安装包与受支持版本                                                  │
│                                       ▼                                        │
│ [处理] 初始化后立即设置强密码                                                  │
│                                       ▼                                        │
│ [处理] mysql -u root -p 交互认证                                               │
│                                       ▼                                        │
│ [输出] DBeaver/Workbench 查看连接                                              │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 数据类型选择

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 数据类型选择                                                                   │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 整数按范围选 TINYINT 至 BIGINT                                          │
│                                       ▼                                        │
│ [处理] 金额用 DECIMAL 避免二进制浮点误差                                       │
│                                       ▼                                        │
│ [处理] 文本区分 CHAR/VARCHAR/TEXT                                              │
│                                       ▼                                        │
│ [输出] 二进制 BLOB 与大对象 URL 分离                                           │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 五类 SQL

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 五类 SQL                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] DDL 定义表和索引                                                        │
│                                       ▼                                        │
│ [处理] DML 增改删数据                                                          │
│                                       ▼                                        │
│ [处理] DQL 查询结果集                                                          │
│                                       ▼                                        │
│ [输出] DCL 授权、TCL 提交回滚                                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### DQL 执行

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ DQL 执行                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] FROM/JOIN 形成候选行                                                    │
│                                       ▼                                        │
│ [处理] WHERE 过滤原始行                                                        │
│                                       ▼                                        │
│ [处理] GROUP BY 与 HAVING 聚合筛选                                             │
│                                       ▼                                        │
│ [输出] SELECT/DISTINCT/ORDER/LIMIT 输出                                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 约束与设计

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 约束与设计                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 主键标识一行                                                            │
│                                       ▼                                        │
│ [处理] 唯一与非空约束守住事实                                                  │
│                                       ▼                                        │
│ [处理] 外键约束引用完整性                                                      │
│                                       ▼                                        │
│ [输出] 三范式为基线，冗余由查询证据决定                                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 连接与集合

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 连接与集合                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] INNER JOIN 保留匹配                                                     │
│                                       ▼                                        │
│ [处理] LEFT/RIGHT JOIN 保留一侧                                                │
│                                       ▼                                        │
│ [处理] UNION 去重、UNION ALL 留重复                                            │
│                                       ▼                                        │
│ [输出] MySQL 全外用左右连接组合模拟                                            │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### NULL 与子查询

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ NULL 与子查询                                                                  │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 标量查询返回单值                                                        │
│                                       ▼                                        │
│ [处理] 列子查询用于 IN/EXISTS                                                  │
│                                       ▼                                        │
│ [处理] 含 NULL 的 NOT IN 需警惕                                                │
│                                       ▼                                        │
│ [输出] NOT EXISTS 逐行判断存在性                                               │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 事务隔离

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 事务隔离                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] START TRANSACTION 建立边界                                              │
│                                       ▼                                        │
│ [处理] 快照读读取可见版本                                                      │
│                                       ▼                                        │
│ [处理] 当前读写锁并生成新版本                                                  │
│                                       ▼                                        │
│ [输出] COMMIT 持久化或 ROLLBACK 回退                                           │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### MVCC 与锁

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ MVCC 与锁                                                                      │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] undo 链保留旧版本                                                       │
│                                       ▼                                        │
│ [处理] Read View 判定快照可见性                                                │
│                                       ▼                                        │
│ [处理] Next-Key 组合记录与间隙锁                                               │
│                                       ▼                                        │
│ [输出] 死锁由数据库回滚并重试                                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### InnoDB 索引

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ InnoDB 索引                                                                    │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] B+Tree 根与内部页定位范围                                               │
│                                       ▼                                        │
│ [处理] 叶子页串联并保存行或主键                                                │
│                                       ▼                                        │
│ [处理] 聚簇索引叶子保存整行                                                    │
│                                       ▼                                        │
│ [输出] 二级索引通过主键回表                                                    │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### EXPLAIN 失效排查

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ EXPLAIN 失效排查                                                               │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 确认索引列与查询谓词                                                    │
│                                       ▼                                        │
│ [处理] 检查前导 % 和函数运算                                                   │
│                                       ▼                                        │
│ [处理] 检查 OR、最左前缀和类型转换                                             │
│                                       ▼                                        │
│ [输出] 用 EXPLAIN 的 key/rows/Extra 复核                                       │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 真实报错与修复

- **Unknown column '列名1'**：单引号会变字符串常量；引用真实标识符按方言使用反引号或标准双引号。
- **Unknown system variable 'tx_isolation'**：MySQL 8 改用 SELECT @@transaction_isolation；同时核对实际服务版本。

> [!WARNING]
> **安全与合规边界**：只在自有或获授权数据库练习；禁止弱口令 root、明文 -p 密码、公网裸露 3306、未备份 DROP/批量 UPDATE，以及记录敏感明文。
