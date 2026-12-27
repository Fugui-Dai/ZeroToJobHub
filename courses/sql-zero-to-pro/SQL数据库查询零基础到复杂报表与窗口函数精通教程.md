# SQL 数据库查询零基础到复杂报表与窗口函数精通（24 课 + 2 附录）

> **权威免费标准与演练资源**：[SQLite 官方 SQL 语法文档](https://www.sqlite.org/lang.html) · [PostgreSQL 官方文档（中文）](https://www.postgresql.org/docs/current/sql.html) · [SQLBolt 交互入门](https://sqlbolt.com/) · [Mode SQL Tutorial](https://mode.com/sql-tutorial/)
>
> **课程定位与分工**：很多新手被 MySQL / PostgreSQL 的安装、主从复制、权限运维吓退，其实 **SQL（结构化查询语言）本身只需 1 周就能上手，而且在 MySQL / PostgreSQL / SQLite / Oracle / Hive / ClickHouse 里 85% 语法通用！** 本课聚焦纯粹的“查数、算报表、多表关联、窗口函数与写快 SQL”，学完后可无缝进入 [《SQLite 本地数据库》](../sqlite-local-first-course/SQLite嵌入式数据库与LocalFirst应用实战教程.html)、[《MySQL》](../mysql-zero-to-job/MySQL零基础到精通完整教程.html)、[《PostgreSQL》](../postgresql-course/postgresql_complete_course.html) 或 [《Excel 与 BI 数据分析》](../data-analysis-excel-bi/数据分析与办公自动化_Excel_SQL_Pandas_BI教程.html)。

## 阶段一：零基础破冰——用 Excel 思维 10 分钟懂 SQL（第 1–5 课）

### 第 1 课 `【零基础必修】` 数据库表其实就是“能装几亿行、多人同时不卡的超级 Excel”
> **大白话类比**：Excel 一个工作簿（Workbook）≈ **数据库（Database）**；里面的每张 Sheet 表 ≈ **数据表（Table）**；每一列 ≈ **字段（Column）**；每一行 ≈ **记录（Row）**。只不过 Excel 超过 50 万行就卡死，而 SQL 一条指令 0.05 秒就能从 5,000 万行里精准筛出你要的 10 行！

- **零安装练手秘诀**：不用一上来折腾装大型数据库服务！用本机自带的 Python + `sqlite3` 或 [《SQLite》](../sqlite-local-first-course/SQLite嵌入式数据库与LocalFirst应用实战教程.html) 单文件 3 秒就能建表敲 SQL。

### 第 2 课 `【零基础必修】` 最核心的查询骨架：`SELECT ... FROM ...` 与去重 `DISTINCT`
```sql
SELECT name, price           -- 我要看哪几列（别在生产乱用 SELECT *！）
FROM products                -- 从哪张表查
LIMIT 10;                    -- 只看前 10 行防止一下拖出几百万行卡死
```
- **为什么老司机严禁生产环境写 `SELECT *`？** ① 把用不到的长文本/大字段全拖过网络浪费带宽；② 破坏“覆盖索引”让查询变慢 10 倍；③ 以后表加列时可能弄崩依赖列顺序的程序。
- **去重**：`SELECT DISTINCT city FROM users;` 快速查看用户分布在哪些不重复的城市。

### 第 3 课 `【零基础必修】` 条件筛选：`WHERE`、`IN`、`BETWEEN`、`LIKE` 与 `NULL` 陷阱
```sql
SELECT id, title, price
FROM products
WHERE category IN ('数码', '家居')
  AND price BETWEEN 50 AND 300
  AND title LIKE '无线%';
```
- **SQL 头号新手巨坑——`NULL`（空值）不能用 `=` 比较！**
  - 错写法：`WHERE phone = NULL`（永远查出 0 行！因为 `NULL` 代表“未知”，未知不等于未知）。
  - 对写法：`WHERE phone IS NULL` 或 `WHERE phone IS NOT NULL`。
- **`LIKE` 性能红线**：`'苹果%'`（前缀匹配）能走索引；`'%苹果%'`（左模糊）会导致全表扫描，百万行表立刻变慢！

### 第 4 课 `【零基础必修】` 排序与分页：`ORDER BY`、`LIMIT`、`OFFSET` 与深分页陷阱
```sql
SELECT name, sales FROM products
ORDER BY sales DESC, price ASC   -- 先按销量从高到低，销量相同按价格从低到高
LIMIT 20 OFFSET 40;              -- 跳过前 40 条，取第 3 页的 20 条
```
- **进阶提前预警**：`OFFSET 1000000` 翻到第 5 万页时，数据库必须先扫完前面 100 万行再全扔掉，极慢！生产大表翻页要用**游标分页（Seek Pagination）**：`WHERE id > 上页最后一条id ORDER BY id LIMIT 20`。

### 第 5 课 `【零基础必修】` 增删改三板斧（`INSERT / UPDATE / DELETE`）与保命铁律
> **20 年老师傅第一保命铁律**：执行 `UPDATE` 或 `DELETE` 之前，**永远先把命令写成 `SELECT * FROM 表 WHERE ...` 跑一遍，肉眼确认命中的行数完全对得上，再改成 `UPDATE / DELETE`！** 忘写 `WHERE` 会一秒把全公司用户的余额改成同一个数，或者把整张表删空！

## 阶段二：聚合统计与多表关联精通（第 6–12 课）

### 第 6 课 `【核心必学】` 聚合函数：`COUNT / SUM / AVG / MAX / MIN` 的细节坑
- `COUNT(*)` 统计总行数（含 `NULL`）；`COUNT(col)` **自动忽略 `col` 为 `NULL` 的行**；`COUNT(DISTINCT user_id)` 统计去重下单人数（UV）！
- `SUM()` 在全表无匹配行时返回 `NULL` 而不是 `0`，报表里记得包一层 `COALESCE(SUM(amount), 0)` 变成干净的 `0`。

### 第 7 课 `【核心必学】` 分组汇总：`GROUP BY` 与 `WHERE` vs `HAVING`
> **大白话类比**：做全校成绩统计时，**`WHERE` 是分组前先刷掉缺考同学**（针对原始每一行），**`GROUP BY` 是按班级分堆**，**`HAVING` 是算完每班平均分后，只留下均分 ≥ 85 的优秀班级**（针对分组后的汇总结果）！

```sql
SELECT city, COUNT(*) AS order_cnt, SUM(amount) AS total_gmv
FROM orders
WHERE status = 'paid'             -- 1. 先剔除未支付订单
GROUP BY city                     -- 2. 按城市分组
HAVING SUM(amount) >= 10000       -- 3. 只看成交额破万的城市
ORDER BY total_gmv DESC;
```

### 第 8 课 `【核心必学】` SQL 真正的执行顺序（颠覆 90% 新手的认知！）
你写的顺序是 `SELECT → FROM → WHERE → GROUP BY → HAVING → ORDER BY → LIMIT`，但数据库引擎**真正执行的顺序**是：
1. `FROM` / `JOIN`（先找表并拼表）
2. `WHERE`（筛掉不需要的原始行）
3. `GROUP BY`（分组）
4. `HAVING`（筛分组汇总）
5. `SELECT`（此时才生成列别名 `AS` 与计算表达式！）
6. `DISTINCT` → `ORDER BY` → `LIMIT`

这就解释了为什么 **`WHERE` 里不能直接用 `SELECT` 里刚起的别名**，而 `ORDER BY` 可以！

### 第 9 课 `【核心必学】` 互动工具——SQL 四大 JOIN 结果可视化对比器
多表关联是 SQL 第一道分水岭！直接点击下方 4 种 JOIN，一眼看懂谁留下、谁变 `NULL`：

> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `sql_join_viz`。

### 第 10 课 `【核心必学】` 多表 `JOIN` 实战：`ON` vs `WHERE` 的致命区别
在 `LEFT JOIN` 中，把右表的过滤条件写在 `ON` 里还是 `WHERE` 里，结果天差地别：
- 写在 `ON` 里：`LEFT JOIN orders o ON u.id = o.user_id AND o.status = 'paid'` → **仍然保留没付过钱的用户**（其订单列为 `NULL`）。
- 写在 `WHERE` 里：`WHERE o.status = 'paid'` → 会把 `o.status` 为 `NULL` 的行全刷掉，**悄悄把 `LEFT JOIN` 退化成了 `INNER JOIN`！**

### 第 11 课 `【核心必学】` `CASE WHEN` 条件打标与“行转列”透视报表
想在一张 SQL 里同时算出“高价值 / 中价值 / 低价值”客户分布，或者按月份横排统计销售额，靠的就是 `CASE WHEN`：
```sql
SELECT
  COUNT(*) AS total_users,
  SUM(CASE WHEN total_spent >= 1000 THEN 1 ELSE 0 END) AS vip_cnt,
  SUM(CASE WHEN total_spent < 1000 THEN 1 ELSE 0 END) AS normal_cnt
FROM user_summary;
```

### 第 12 课 `【核心必学】` 结果合并：`UNION ALL` vs `UNION` 与日期字符串常用函数
- **`UNION ALL`** 直接拼接两段查询结果（快！）；**`UNION`** 会额外做全局排序去重（慢！明确不会重复时一律优先 `UNION ALL`）。
- 常用函数：`COALESCE(a, b, 0)`（取第一个非空值）、`DATE_TRUNC` / `strftime`（按天/按月截断日期）、`ROUND(x, 2)`。

## 阶段三：复杂业务报表利器——子查询、CTE 与窗口函数（第 13–18 课）

### 第 13 课 `【进阶精通】` 子查询与 `EXISTS` vs `IN`
- 子查询就是“一条 `SELECT` 嵌套在另一条 `SELECT` 里”。
- **避坑**：`NOT IN (SELECT ...)` 只要子查询里混进哪怕 **1 个 `NULL`**，整个查询就会诡异地返回 **0 行**！排查“不在名单里”一律优先用 **`NOT EXISTS`** 或 **`LEFT JOIN ... WHERE right.id IS NULL`**！

### 第 14 课 `【进阶精通】` CTE（`WITH` 公共表表达式）：把 80 行天书 SQL 写成像流水账一样清爽
多层嵌套子查询像俄罗斯套娃根本没法读；用 `WITH` 拆成命名步骤，维护性瞬间拉满：
```sql
WITH paid_orders AS (
  SELECT user_id, SUM(amount) AS gmv
  FROM orders WHERE status = 'paid' GROUP BY user_id
),
ranked AS (
  SELECT user_id, gmv, RANK() OVER (ORDER BY gmv DESC) AS rk
  FROM paid_orders
)
SELECT * FROM ranked WHERE rk <= 10;
```

### 第 15 课 `【进阶精通】` 窗口函数（Window Function）入门：分组计算却“不折叠行数”！
> **大白话类比**：`GROUP BY` 像把每个班 50 个同学压成 1 行“班级平均分”，单个同学信息没了；**窗口函数 `OVER (PARTITION BY ...)`** 像给每个同学成绩单旁边**额外贴一张便签纸**，写着“你在本班排第几、比班级均分高多少”，50 行明细完整保留！

### 第 16 课 `【进阶精通】` 排名三兄弟：`ROW_NUMBER()` vs `RANK()` vs `DENSE_RANK()`
假设分数为 `100, 100, 90`：
- `ROW_NUMBER()`：`1, 2, 3`（绝不并列，**分组取 Top-N 如“每个品类销量前 3 名”必用神器！**）
- `RANK()`：`1, 1, 3`（并列后跳号，像奥运会奖牌榜）
- `DENSE_RANK()`：`1, 1, 2`（并列后不跳号）

### 第 17 课 `【进阶精通】` 同比环比与累计求和：`LAG / LEAD` 与滑动窗口 `ROWS BETWEEN`
- **`LAG(gmv, 1) OVER (ORDER BY month)`**：直接拿到“上个月销售额”，1 行写出月环比增长率，再也不用丑陋的自连接！
- **`SUM(gmv) OVER (ORDER BY dt ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)`**：1 行算出精准的**7 日移动总销售额**！

### 第 18 课 `【进阶精通】` 经典大厂面试/业务题：连续登录 3 天与留存率怎么写？
- **次日留存核心思路**：把用户首日活跃表 `LEFT JOIN` 活跃明细表，关联条件为 `b.dt = a.first_dt + 1 day`，用 `COUNT(DISTINCT b.user_id) / COUNT(DISTINCT a.user_id)` 即得次日留存率。
- **连续登录 N 天经典技巧（日期减行号法）**：按用户去重日期排序生成 `ROW_NUMBER()`，如果日期连续，`日期 - 行号` 会得到**完全相同的基准日期**，再按基准日期 `GROUP BY` 计数即可！

## 阶段四：建表规范、事务与 SQL 性能调优深入（第 19–24 课）

### 第 19 课 `【进阶精通】` 建表设计与数据类型避坑（别拿 `FLOAT` 存钱！）
- **金额字段**：一律用 `DECIMAL(12, 2)` 或整数“分（`BIGINT`）”，绝不用 `FLOAT/DOUBLE` 防止二进制精度丢失。
- **主键与约束**：显式设置 `PRIMARY KEY`、`NOT NULL`、`UNIQUE` 与默认值，把脏数据挡在数据库门外。

### 第 20 课 `【进阶精通】` 事务（Transaction）与 ACID：转账扣款为什么必须“同生共死”？
> **大白话类比**：A 给 B 转 100 元包含“A 减 100”和“B 加 100”两步，中间断电了怎么办？用 `BEGIN; ... COMMIT;` 包成一个事务，要么两步全部生效，要么遇到错误 `ROLLBACK` 全部撤回原样，绝不会凭空多钱或少钱！

### 第 21 课 `【深入底层】` B+ 树索引直觉：为什么加了索引快 1,000 倍，乱加索引又会拖慢写入？
> **大白话类比**：没索引查书要从第 1 页翻到第 1,000 页（全表扫描）；索引就是书前面的**拼音目录（B+ 树）**，3 次跳转就能从 1,000 万行里定位到目标页！但目录越多，每次新增/修改一行数据都要同步改所有目录，所以**只给高频 `WHERE / JOIN / ORDER BY` 列建精准联合索引**。

### 第 22 课 `【深入底层】` 看懂 `EXPLAIN` 执行计划与 6 大索引失效现场
在任何慢 SQL 前面加 `EXPLAIN`（PostgreSQL 用 `EXPLAIN ANALYZE`），重点盯是否出现 `ALL` / `Seq Scan`（全表扫描）和 `Using filesort`！
- **最常见 6 大索引失效坑**：
  1. 在索引列上套函数或算术：`WHERE YEAR(created_at) = 2026` ❌ → 改为范围查询 `WHERE created_at >= '2026-01-01' AND created_at < '2027-01-01'` ✅！
  2. 隐式类型转换：手机号字段是 `VARCHAR`，却写 `WHERE phone = 13800138000`（漏引号！）❌。
  3. 左模糊 `LIKE '%手机'` ❌。
  4. 破坏联合索引**最左前缀原则**（建了 `(a, b, c)` 却只查 `b`）。
  5. `OR` 连接了未建索引的列。
  6. `!=` / `NOT IN` 在区分度低的字段上往往放弃索引。

### 第 23 课 `【深入底层】` SQL 注入防线：为什么绝对不能用字符串拼接写 SQL？
永远使用**参数化查询 / 预编译占位符**（`WHERE email = ?` 或 `%s`），绝不写 `f"SELECT * FROM users WHERE name = '{user_input}'"`！因为恶意输入 `' OR '1'='1` 会直接篡改整条 SQL 语义拖走全库数据。

### 第 24 课 `【通关实战】` 独立完成一套“电商经营分析 5 张核心报表 SQL”
用本地 SQLite 创建 `users / products / orders` 三张表并灌入 20 条模拟数据，独立写出并跑通：
1. 每日成交额（GMV）与下单人数（UV）趋势表；
2. 每个类目销量 Top-3 商品（用 `ROW_NUMBER()` 窗口函数）；
3. 注册但从未下单的沉默用户清单（用 `LEFT JOIN ... IS NULL`）；
4. 7 日滚动累计销售额；
5. 给 `orders(user_id, created_at)` 建联合索引，并用 `EXPLAIN QUERY PLAN` 验证命中索引！

## 附录
### 附录 A SQL 常用子句与窗口函数速查表
| 需求 | 推荐写法 |
| --- | --- |
| 空值兜底 | `COALESCE(col, 0)` |
| 找左表独有记录 | `LEFT JOIN b ON a.id=b.aid WHERE b.id IS NULL` |
| 分组取 Top-N | `ROW_NUMBER() OVER (PARTITION BY grp ORDER BY val DESC)` |
| 取上一期对比 | `LAG(val, 1) OVER (ORDER BY dt)` |
| 条件计数 | `SUM(CASE WHEN cond THEN 1 ELSE 0 END)` |

### 附录 B 常见数据库方言小差异提示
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
# sql_lab.py — 只用 Python 内置 sqlite3（零安装）搭迷你业务库：用户/订单/订单项
import sqlite3
c = sqlite3.connect(":memory:")
c.executescript("""
CREATE TABLE users(id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE orders(id INTEGER PRIMARY KEY, user_id INTEGER, created_at TEXT, amount_cents INTEGER);
CREATE TABLE order_items(id INTEGER PRIMARY KEY, order_id INTEGER, product TEXT, qty INTEGER, unit_price_cents INTEGER);
INSERT INTO users VALUES(1,'张三'),(2,'李四'),(3,'王五');
INSERT INTO orders VALUES(1,1,'2026-12-01',3000),(2,1,'2026-12-15',5000),(3,2,'2026-12-02',2000),(4,2,'2026-11-20',4000),(5,3,'2026-12-05',1000);
INSERT INTO order_items VALUES(1,1,'鼠标',2,500),(2,1,'键盘',1,2000),(3,2,'显示器',1,5000),(4,3,'鼠标',2,500),(5,3,'键盘',1,1000),(6,4,'显示器',1,4000),(7,5,'耳机',1,1000);
""")

print("== ① JOIN 重复行放大金额 ==")   # 订单1 的 amount=3000，被它 2 行订单项 JOIN 成 2 行 → SUM 变 6000
rows=c.execute("SELECT o.id, o.amount_cents, COUNT(*) cnt, SUM(o.amount_cents) s FROM orders o JOIN order_items oi ON oi.order_id=o.id GROUP BY o.id").fetchall()
print(rows)
print("错误总金额:", c.execute("SELECT SUM(o.amount_cents) FROM orders o JOIN order_items oi ON oi.order_id=o.id").fetchone()[0], "应为:", c.execute("SELECT SUM(amount_cents) FROM orders").fetchone()[0])
print("修复(先去重/子查询):", c.execute("SELECT SUM(amount) FROM (SELECT o.id, MAX(o.amount_cents) amount FROM orders o JOIN order_items oi ON oi.order_id=o.id GROUP BY o.id)").fetchone()[0])

print("== ② WHERE vs HAVING ==") # WHERE 在分组前筛行；HAVING 在 GROUP BY 后筛组
print(c.execute("SELECT u.name, SUM(o.amount_cents) total FROM users u JOIN orders o ON o.user_id=u.id GROUP BY u.id HAVING total>3000").fetchall())
try: c.execute("SELECT u.name, SUM(o.amount_cents) total FROM users u JOIN orders o ON o.user_id=u.id WHERE SUM(o.amount_cents)>3000 GROUP BY u.id")
except Exception as e: print("WHERE 里用聚合函数 →", type(e).__name__, str(e))

print("== ③ 窗口函数：ROW_NUMBER / SUM OVER / LAG ==")
for r in c.execute("SELECT user_id, id, amount_cents, ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY amount_cents DESC) rn FROM orders ORDER BY user_id, rn").fetchall(): print("RN",r)
for r in c.execute("SELECT user_id, id, SUM(amount_cents) OVER (PARTITION BY user_id ORDER BY created_at) run FROM orders ORDER BY user_id, created_at").fetchall(): print("RUN",r)
for r in c.execute("SELECT user_id, id, amount_cents, amount_cents - COALESCE(LAG(amount_cents) OVER (PARTITION BY user_id ORDER BY created_at),0) diff FROM orders ORDER BY user_id, created_at").fetchall(): print("LAG",r)

print("== ④ EXPLAIN QUERY PLAN：加索引前后 ==")
print("before:", c.execute("EXPLAIN QUERY PLAN SELECT * FROM orders WHERE user_id=1 ORDER BY created_at").fetchall())
c.execute("CREATE INDEX idx_orders_user_created ON orders(user_id, created_at)")
print("after: ", c.execute("EXPLAIN QUERY PLAN SELECT * FROM orders WHERE user_id=1 ORDER BY created_at").fetchall())
```

**预期输出（本机 Python 3 实跑，照抄）**

```text
== ① JOIN 重复行放大金额 ==
[(1, 3000, 2, 6000), (2, 5000, 1, 5000), (3, 2000, 2, 4000), (4, 4000, 1, 4000), (5, 1000, 1, 1000)]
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
after:  [(4,0,0,'SEARCH orders USING INDEX idx_orders_user_created (user_id=?)')]
```
（第③段全量 14 行见你本机输出；重点是 RN/RUN/LAG 每行语义。）

**失败路径**：① 把 `orders.amount_cents` 和 `order_items` 多行 JOIN 后直接求和 → 3000 变 6000、全表 20000 应为15000；必须先在子查询按 order 去重（或别对主表金额 SUM）；② `WHERE SUM(...)>3000` 报 `misuse of aggregate`——聚合先把 WHERE 筛完才能按组分 HAVING；③ `LAG` 第一个分区首个为 NULL 用 COALESCE 补0；④ 没建索引前 `SCAN orders` + 临时排序，建 `(user_id, created_at)` 后 `SEARCH ... USING INDEX`。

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
`ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY amount_cents DESC) rn` 子查询取 rn<=2；累计 `SUM(amount_cents) OVER (PARTITION BY user_id ORDER BY created_at)`；环比 `amount - COALESCE(LAG(amount) OVER (... ),0)`。
</details>

<details>
<summary>4. `EXPLAIN QUERY PLAN` 看到 SCAN orders 说明什么？怎么变 SEARCH？</summary>
SCAN = 全表扫描（+TEMP B-TREE FOR ORDER BY）；建 `CREATE INDEX idx_orders_user_created ON orders(user_id, created_at)` 后应看到 `SEARCH orders USING INDEX ... (user_id=?)`。WHERE user_id 等值在前接 ORDER BY created_at，复合索引顺序要对。
</details>


## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 线上敲 `UPDATE` / `DELETE` 前，必须先把同一条 `WHERE` 写成 `SELECT COUNT(*)` 跑一遍核对命中行数，最好再包进 `BEGIN; ... ROLLBACK/COMMIT;` 事务里。
2. `LEFT JOIN` 想保留左表全量数据时，对右表的筛选条件务必写在 **`ON` 后面**而不是 `WHERE` 里，否则 `WHERE` 会把右表为 `NULL` 的行滤掉，悄悄退化成 `INNER JOIN`！
3. 涉及 `NOT IN (SELECT ...)` 一律改用 `NOT EXISTS` 或 `LEFT JOIN ... WHERE right.id IS NULL`，彻底规避子查询混入 1 个 `NULL` 导致整句返回 0 行的隐蔽大坑。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 生产高发翻车：在日期索引列上写了 `WHERE YEAR(created_at) = 2026`，或者拿数字去查 `VARCHAR` 手机号忘加引号，导致千万行订单表瞬间放弃索引走全表扫描把 CPU 打满 100%！救火顺序：① 查慢日志定位 SQL；② `EXPLAIN` 看是否 `ALL / Seq Scan`；③ 改写为纯区间范围查询 `>=` / `<` 并补精准联合索引。

### 三、随身工具箱与老手组合口诀
- SQLite CLI / DB Browser for SQLite（零安装单文件秒练全部 SQL 与窗口函数）
- DBeaver Community（免费跨平台多数据库图形化客户端）
- EXPLAIN / EXPLAIN ANALYZE（每条上线慢 SQL 必跑的执行计划体检仪）

> **组合用法口诀**：先理清表粒度与主键 → 用 WITH 拆清晰步骤 → 查空值用 IS NULL / COALESCE → 上线前必跑 EXPLAIN → 改删必先 SELECT 核行

### 四、「一招验真」带徒弟自检
- **通关动作**：你能不查资料一口气说出 SQL 的真实执行顺序（FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT），并用 `ROW_NUMBER() OVER (PARTITION BY ...)` 写出分组 Top-3 SQL。
