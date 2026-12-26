## 附录 D：5 个 PostgreSQL 真实工作高频避坑补丁

> 下面这 5 个坑在入门教材里很少单列，但在真实公司上线、做报表、以及从 MySQL 转 PG 时**天天都会碰到**。建议结合 `practice/bookstore_setup.sql` 亲手跑一遍！

### 补丁 1：事务里一句 SQL 报错，整个事务进入 `aborted` 状态
在 PostgreSQL 里，只要 `BEGIN;` 之后**有一条语句报错**（比如主键冲突、除以 0），接下来你再执行任何正常 SQL，PG 都会拒绝并提示：
`ERROR: current transaction is aborted, commands ignored until end of transaction block`。
- **解决办法**：要么整个 `ROLLBACK;` 重来，要么提前插一个存档点 **`SAVEPOINT sp1;`**，出错时 `ROLLBACK TO SAVEPOINT sp1;` 只退回这一小步，前面的成果保住！

```sql
BEGIN;
UPDATE accounts SET balance = balance - 100 WHERE id = 1;
SAVEPOINT sp_before_risky;
-- 假设下面这步故意出错（例如违反 CHECK 余额 >= 0）
-- UPDATE accounts SET balance = balance - 99999 WHERE id = 2;
-- 出错后回退到存档点，而不是放弃整笔事务：
ROLLBACK TO SAVEPOINT sp_before_risky;
UPDATE accounts SET balance = balance + 100 WHERE id = 2;
COMMIT;
```

### 补丁 2：时区切天坑（北京时间 vs UTC 零点）
云数据库服务器默认时区往往是 **`UTC`（比北京时间慢 8 小时）**。如果你直接写 `created_at::DATE` 按天统计，**北京时间 `2026-11-11 00:30` 的双十一订单**（见 `bookstore_setup.sql` 第 7 号订单！），会被错算到 `11 月 10 日`！
- **标准写法**：统计前先显式转成业务时区再截断日期！

```sql
SELECT
    id,
    created_at AT TIME ZONE 'UTC' AS utc_time,
    (created_at AT TIME ZONE 'Asia/Shanghai')::DATE AS beijing_date
FROM orders
WHERE id = 7;
```

### 补丁 3：幂等性与防重复下单 / 重复入账
网络一卡，用户连点两下“提交订单”，或者支付宝/微信支付回调重发了两次，如果不防着，就会**生成两笔订单或入账两次**！
- **标准解法**：让前端/上游生成一个唯一请求号 **`idempotency_key`**，给字段加 **`UNIQUE` 约束**，写入时配合 **`ON CONFLICT DO NOTHING`**：

```sql
-- 同一请求号 req-001 重复提交时，不会再插出第二条订单！
INSERT INTO orders (customer_id, status, total_amount, idempotency_key)
VALUES (1, 'pending', 59.00, 'req-001')
ON CONFLICT (idempotency_key) DO NOTHING
RETURNING id;
-- 如果返回 0 行，说明之前已经处理过，直接查出旧订单返回给用户即可！
```

### 补丁 4：软删除（`deleted_at`）与部分唯一索引配合
真实业务通常不直接 `DELETE` 重要记录（怕误删、还要查历史账），而是加一列 `deleted_at TIMESTAMPTZ`。但坑来了：**如果 `isbn` 或 `email` 建了普通 `UNIQUE` 约束，用户注销/图书软删后，同邮箱或同 ISBN 就再也重新注册/上架不了！**
- **标准解法**：改建**部分唯一索引（Partial Unique Index）**（`bookstore_setup.sql` 里已建好 `books` 示例）：

```sql
CREATE UNIQUE INDEX uq_books_isbn_active
    ON books(isbn)
    WHERE deleted_at IS NULL AND isbn IS NOT NULL;
-- 好处：允许历史已删记录保留旧 ISBN，同时保证在架未删的书 ISBN 绝不重复！
```

### 补丁 5：中文模糊搜索与排序规则（`pg_trgm` & `COLLATE`）
1. 普通 B-Tree 索引无法加速 `WHERE title LIKE '%SQL%'`（前导 `%`）。在 PG 里只需开启官方扩展 **`pg_trgm`** 并建 GIN 索引即可提速！（注：极短的 1~2 个字符查询效果有限，通常 3 字符以上效果明显）。
2. 中文默认按 Unicode 码点排序，不是按拼音排序！如果业务真要按中文拼音排，可在建库/查询时留意操作系统的 `ICU` 排序规则（如 `zh-x-icu`）或在表里维护拼音首字母列。

```sql
-- 开启三元组扩展并给书名建模糊搜索 GIN 索引（需超级用户权限）
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX idx_books_title_trgm ON books USING GIN (title gin_trgm_ops);
-- 测试：EXPLAIN SELECT title FROM books WHERE title ILIKE '%SQL%';
```

---

## 附录 E：SQL 高频笔试 20 题完整详解（可直接跑在 bookstore 库）

> **刷题说明**：以下 20 题全部基于 `practice/bookstore_setup.sql` 编写，**建议先在自己的数据库里试写，再点开参考答案核对思路和易错点！**

### 第 1 题：分组 Top-N（每部门薪资最高的员工）
- **题目**：查询每个部门薪资最高的员工（含部门名、姓名、薪资；若有并列最高，全部保留）。
- **易错点**：要求“并列全部保留”时不能用 `ROW_NUMBER()`，必须用 `RANK()` 或 `DENSE_RANK()`！

:::answer 查看第 1 题参考答案
```sql
WITH ranked AS (
    SELECT
        d.name AS dept_name,
        e.name AS emp_name,
        e.salary,
        DENSE_RANK() OVER (PARTITION BY e.dept_id ORDER BY e.salary DESC) AS rnk
    FROM employees e
    JOIN departments d ON d.id = e.dept_id
)
SELECT dept_name, emp_name, salary
FROM ranked
WHERE rnk = 1
ORDER BY dept_name, emp_name;
```
:::

### 第 2 题：`ROW_NUMBER` vs `RANK` vs `DENSE_RANK` 对比
- **题目**：对在售且未软删的图书按价格降序排名，同时输出三种排名函数的结果。
- **易错点**：忘记过滤 `deleted_at IS NULL AND is_on_sale = true`；注意 `49.00` 有三本书并列时的跳号差异。

:::answer 查看第 2 题参考答案
```sql
SELECT
    title,
    price,
    ROW_NUMBER() OVER (ORDER BY price DESC, id) AS rn,
    RANK()       OVER (ORDER BY price DESC)     AS rnk,
    DENSE_RANK() OVER (ORDER BY price DESC)     AS dense_rn
FROM books
WHERE is_on_sale = true AND deleted_at IS NULL;
```
:::

### 第 3 题：连续登录 3 天及以上用户（面试头号母题！）
- **题目**：从 `user_logins` 找出曾经**连续登录 3 天及以上**的顾客 ID 和最长连续天数。
- **易错点**：**同一天可能登录多次，必须先按 `(customer_id, 北京时间日期)` 去重！** 否则 `ROW_NUMBER()` 会把同一天编两个号导致断链。

:::answer 查看第 3 题参考答案
```sql
WITH login_days AS (
    SELECT DISTINCT
        customer_id,
        (login_time AT TIME ZONE 'Asia/Shanghai')::DATE AS dt
    FROM user_logins
),
streaks AS (
    SELECT
        customer_id,
        dt,
        dt - (ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY dt))::INT AS grp
    FROM login_days
),
streak_len AS (
    SELECT customer_id, grp, COUNT(*) AS consecutive_days
    FROM streaks
    GROUP BY customer_id, grp
)
SELECT customer_id, MAX(consecutive_days) AS max_streak
FROM streak_len
GROUP BY customer_id
HAVING MAX(consecutive_days) >= 3
ORDER BY max_streak DESC;
```
:::

### 第 4 题：次日留存率与 7 日留存率
- **题目**：按顾客**首次登录日**分组，统计每个日期的新登人数、次日留存率（第 +1 天还登录）和 7 日留存率（第 +6 天或 +7 天——面试常指 `dt + 1` 与 `dt + 7`，写清口径即可）。
- **易错点**：分母要用 `COUNT(DISTINCT first_day_user)` 且防 0 除（`NULLIF`）；分子用 `LEFT JOIN` 或 `EXISTS` 避免同一天多次登录导致留存率超过 100%！

:::answer 查看第 4 题参考答案
```sql
WITH login_days AS (
    SELECT DISTINCT
        customer_id,
        (login_time AT TIME ZONE 'Asia/Shanghai')::DATE AS dt
    FROM user_logins
),
first_login AS (
    SELECT customer_id, MIN(dt) AS first_dt
    FROM login_days
    GROUP BY customer_id
)
SELECT
    f.first_dt,
    COUNT(*) AS new_users,
    ROUND(100.0 * COUNT(d1.customer_id) / NULLIF(COUNT(*), 0), 2) AS d1_retention_pct,
    ROUND(100.0 * COUNT(d7.customer_id) / NULLIF(COUNT(*), 0), 2) AS d7_retention_pct
FROM first_login f
LEFT JOIN login_days d1 ON d1.customer_id = f.customer_id AND d1.dt = f.first_dt + 1
LEFT JOIN login_days d7 ON d7.customer_id = f.customer_id AND d7.dt = f.first_dt + 7
GROUP BY f.first_dt
ORDER BY f.first_dt;
```
:::

### 第 5 题：复购率计算
- **题目**：统计在 `paid` 已支付订单中，买过 2 次及以上的顾客占比（复购率）。
- **易错点**：不要忘记把 `100.0 *` 放前面防止整数除法变 `0`！

:::answer 查看第 5 题参考答案
```sql
WITH buyer_cnt AS (
    SELECT customer_id, COUNT(*) AS order_cnt
    FROM orders
    WHERE status = 'paid'
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS paid_buyers,
    COUNT(*) FILTER (WHERE order_cnt >= 2) AS repeat_buyers,
    ROUND(100.0 * COUNT(*) FILTER (WHERE order_cnt >= 2) / NULLIF(COUNT(*), 0), 2) AS repeat_rate_pct
FROM buyer_cnt;
```
:::

### 第 6 题：行列转换（按月横向展示各城市已支付金额）
- **题目**：每行是一个城市，三列分别是 `oct_amt`（10月）、`nov_amt`（11月）、`dec_amt`（12月）的已支付金额。
- **易错点**：PG 独有且最优雅的写法是 `SUM(...) FILTER (WHERE ...)`，记得外层包 `COALESCE(..., 0)` 避免空白变 `NULL`。

:::answer 查看第 6 题参考答案
```sql
SELECT
    c.city,
    COALESCE(SUM(o.total_amount) FILTER (WHERE DATE_TRUNC('month', o.created_at AT TIME ZONE 'Asia/Shanghai')::DATE = '2026-10-01'), 0) AS oct_amt,
    COALESCE(SUM(o.total_amount) FILTER (WHERE DATE_TRUNC('month', o.created_at AT TIME ZONE 'Asia/Shanghai')::DATE = '2026-11-01'), 0) AS nov_amt,
    COALESCE(SUM(o.total_amount) FILTER (WHERE DATE_TRUNC('month', o.created_at AT TIME ZONE 'Asia/Shanghai')::DATE = '2026-12-01'), 0) AS dec_amt
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id AND o.status = 'paid'
GROUP BY c.city
ORDER BY c.city;
```
:::

### 第 7 题：去重保留每位顾客最新的一笔订单
- **题目**：查出每个下过单的顾客**最近一笔**订单的 `id`、`status`、`total_amount` 和 `created_at`（用 PG 独门 `DISTINCT ON` 和通用 `ROW_NUMBER` 两种思路都能写）。
- **易错点**：用 `DISTINCT ON (customer_id)` 时，`ORDER BY` 的第一列必须也是 `customer_id`，第二列才是 `created_at DESC, id DESC`。

:::answer 查看第 7 题参考答案
```sql
-- 写法一：PostgreSQL 专属超简洁 DISTINCT ON
SELECT DISTINCT ON (customer_id)
    customer_id, id AS order_id, status, total_amount, created_at
FROM orders
ORDER BY customer_id, created_at DESC, id DESC;

-- 写法二：通用标准 SQL（MySQL/Hive 也能跑）
WITH t AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at DESC, id DESC) AS rn
    FROM orders
)
SELECT customer_id, id AS order_id, status, total_amount, created_at
FROM t
WHERE rn = 1;
```
:::

### 第 8 题：薪资高于本部门平均薪资的员工
- **题目**：查出所有薪资严格高于所在部门平均薪资的员工姓名、部门、薪资和部门均薪。
- **易错点**：窗口函数必须包在 CTE/子查询里才能在 `WHERE` 中比较。

:::answer 查看第 8 题参考答案
```sql
WITH emp_with_avg AS (
    SELECT
        e.name,
        d.name AS dept_name,
        e.salary,
        ROUND(AVG(e.salary) OVER (PARTITION BY e.dept_id), 2) AS dept_avg
    FROM employees e
    JOIN departments d ON d.id = e.dept_id
)
SELECT name, dept_name, salary, dept_avg
FROM emp_with_avg
WHERE salary > dept_avg
ORDER BY dept_name, salary DESC;
```
:::

### 第 9 题：累计销售额与近 2 期移动平均
- **题目**：统计 2026-10~12 每月已支付销售额、截止当月的累计销售额、以及当前月与上个月的两期移动平均。
- **易错点**：窗口帧写成 `ROWS BETWEEN 1 PRECEDING AND CURRENT ROW` 才精确代表“前 1 行 + 当前行”。

:::answer 查看第 9 题参考答案
```sql
WITH monthly AS (
    SELECT
        DATE_TRUNC('month', created_at AT TIME ZONE 'Asia/Shanghai')::DATE AS m,
        SUM(total_amount) AS rev
    FROM orders
    WHERE status = 'paid'
    GROUP BY 1
)
SELECT
    m,
    rev,
    SUM(rev) OVER (ORDER BY m) AS cumulative_rev,
    ROUND(AVG(rev) OVER (ORDER BY m ROWS BETWEEN 1 PRECEDING AND CURRENT ROW), 2) AS ma2_rev
FROM monthly
ORDER BY m;
```
:::

### 第 10 题：月度销售额与环比增长率（MoM）
- **题目**：算出每月销售额、上月销售额、以及环比增长率百分比。
- **易错点**：第一个月上月是 `NULL`，要防除零！

:::answer 查看第 10 题参考答案
```sql
WITH monthly AS (
    SELECT
        DATE_TRUNC('month', created_at AT TIME ZONE 'Asia/Shanghai')::DATE AS m,
        SUM(total_amount) AS rev
    FROM orders
    WHERE status = 'paid'
    GROUP BY 1
),
with_prev AS (
    SELECT m, rev, LAG(rev) OVER (ORDER BY m) AS prev_rev
    FROM monthly
)
SELECT
    m,
    rev,
    prev_rev,
    ROUND(100.0 * (rev - prev_rev) / NULLIF(prev_rev, 0), 2) AS mom_pct
FROM with_prev
ORDER BY m;
```
:::

### 第 11 题：电商转化漏斗统计
- **题目**：基于 `events` 表统计 `view` → `add_cart` → `checkout` → `pay` 每一步去重人数及相对上一步的转化率。
- **易错点**：按**人**（`COUNT(DISTINCT customer_id)`）算，而不是按事件次数算！

:::answer 查看第 11 题参考答案
```sql
WITH step_users AS (
    SELECT
        COUNT(DISTINCT customer_id) FILTER (WHERE event_name = 'view')     AS view_u,
        COUNT(DISTINCT customer_id) FILTER (WHERE event_name = 'add_cart') AS cart_u,
        COUNT(DISTINCT customer_id) FILTER (WHERE event_name = 'checkout') AS checkout_u,
        COUNT(DISTINCT customer_id) FILTER (WHERE event_name = 'pay')      AS pay_u
    FROM events
)
SELECT
    view_u, cart_u, checkout_u, pay_u,
    ROUND(100.0 * cart_u     / NULLIF(view_u, 0), 2)     AS view_to_cart_pct,
    ROUND(100.0 * checkout_u / NULLIF(cart_u, 0), 2)     AS cart_to_checkout_pct,
    ROUND(100.0 * pay_u      / NULLIF(checkout_u, 0), 2) AS checkout_to_pay_pct,
    ROUND(100.0 * pay_u      / NULLIF(view_u, 0), 2)     AS overall_pct
FROM step_users;
```
:::

### 第 12 题：查找从未下过单的顾客 & 从未售出的在售图书
- **题目**：使用最安全的反连接写法（不怕 `NULL`）找出这两类数据。
- **易错点**：避开 `NOT IN (子查询)` 的 `NULL` 黑洞，优先用 `NOT EXISTS`！

:::answer 查看第 12 题参考答案
```sql
-- 从未下过单的顾客
SELECT c.id, c.name
FROM customers c
WHERE NOT EXISTS (
    SELECT 1 FROM orders o WHERE o.customer_id = c.id
);

-- 从未被卖出去过（指在已支付订单中）的未删除在售图书
SELECT b.id, b.title
FROM books b
WHERE b.deleted_at IS NULL AND b.is_on_sale = true
  AND NOT EXISTS (
      SELECT 1
      FROM order_items oi
      JOIN orders o ON o.id = oi.order_id AND o.status = 'paid'
      WHERE oi.book_id = b.id
  );
```
:::

### 第 13 题：修复“多表 JOIN 导致金额翻倍”经典事故
- **题目**：同时统计每位顾客的“已支付订单总额”和“累计购买图书总册数”，绝不能因为一单多本书而让 `orders.total_amount` 被加多遍！
- **易错点**：**先各自聚合到 `customer_id` 同一粒度，再 JOIN**！

:::answer 查看第 13 题参考答案
```sql
WITH ord_agg AS (
    SELECT customer_id, COUNT(*) AS order_cnt, SUM(total_amount) AS paid_amount
    FROM orders
    WHERE status = 'paid'
    GROUP BY customer_id
),
item_agg AS (
    SELECT o.customer_id, SUM(oi.quantity) AS total_books
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.id
    WHERE o.status = 'paid'
    GROUP BY o.customer_id
)
SELECT
    c.id,
    c.name,
    COALESCE(oa.order_cnt, 0)   AS order_cnt,
    COALESCE(oa.paid_amount, 0) AS paid_amount,
    COALESCE(ia.total_books, 0) AS total_books
FROM customers c
LEFT JOIN ord_agg oa  ON oa.customer_id = c.id
LEFT JOIN item_agg ia ON ia.customer_id = c.id
ORDER BY paid_amount DESC;
```
:::

### 第 14 题：补全缺失日期（没有订单的日子也要显示 0！）
- **题目**：输出 `2026-12-01` 到 `2026-12-10` 每一天的北京时间已支付订单数与金额。
- **易错点**：直接 `GROUP BY` 会漏掉没下单的日子；必须用 `GENERATE_SERIES` 生成完整日期骨架再 `LEFT JOIN`！

:::answer 查看第 14 题参考答案
```sql
WITH calendar AS (
    SELECT d::DATE AS dt
    FROM GENERATE_SERIES('2026-12-01'::DATE, '2026-12-10'::DATE, '1 day') AS d
),
daily_sales AS (
    SELECT
        (created_at AT TIME ZONE 'Asia/Shanghai')::DATE AS dt,
        COUNT(*) AS cnt,
        SUM(total_amount) AS amt
    FROM orders
    WHERE status = 'paid'
    GROUP BY 1
)
SELECT
    cal.dt,
    COALESCE(ds.cnt, 0) AS order_cnt,
    COALESCE(ds.amt, 0) AS amount
FROM calendar cal
LEFT JOIN daily_sales ds ON ds.dt = cal.dt
ORDER BY cal.dt;
```
:::

### 第 15 题：均值、中位数与 P90 分位
- **题目**：计算 `paid` 订单金额的均值、中位数（P50）和 P90 分位值。
- **易错点**：PG 用有序集合聚合 `PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY ...)`。

:::answer 查看第 15 题参考答案
```sql
SELECT
    ROUND(AVG(total_amount), 2) AS avg_amt,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY total_amount) AS median_amt,
    PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY total_amount) AS p90_amt
FROM orders
WHERE status = 'paid';
```
:::

### 第 16 题：自连接——查每位员工和他的直属领导
- **题目**：列出所有员工姓名和其直属领导姓名，没有领导的总监显示 `'无（最高层）'`。
- **易错点**：务必用 `LEFT JOIN` 而不是 `INNER JOIN`，否则 `manager_id IS NULL` 的大老板会消失！

:::answer 查看第 16 题参考答案
```sql
SELECT
    e.name AS employee,
    COALESCE(m.name, '无（最高层）') AS manager
FROM employees e
LEFT JOIN employees m ON m.id = e.manager_id
ORDER BY e.id;
```
:::

### 第 17 题：递归 CTE——查分类树完整路径
- **题目**：从 `categories` 表查出所有分类及其从根到自己的层级路径（如 `全部图书 > 科技 > 数据库 > PostgreSQL专题`）。
- **易错点**：路径拼接时注意类型一致（统一转 `TEXT`）。

:::answer 查看第 17 题参考答案
```sql
WITH RECURSIVE tree AS (
    SELECT id, name, parent_id, 1 AS depth, name::TEXT AS full_path
    FROM categories
    WHERE parent_id IS NULL
    UNION ALL
    SELECT c.id, c.name, c.parent_id, t.depth + 1, t.full_path || ' > ' || c.name
    FROM categories c
    JOIN tree t ON c.parent_id = t.id
    WHERE t.depth < 10
)
SELECT id, depth, full_path
FROM tree
ORDER BY full_path;
```
:::

### 第 18 题：RFM 简易用户分层
- **题目**：假设参考日为 `'2026-12-26'`，按已支付订单算出每位顾客的 `R`（距今几天）、`F`（订单数）、`M`（累计金额），并简单打标分层。
- **易错点**：在 PG 里两个 `DATE` 相减直接得到整数天数，非常方便！

:::answer 查看第 18 题参考答案
```sql
WITH rfm AS (
    SELECT
        customer_id,
        '2026-12-26'::DATE - MAX((created_at AT TIME ZONE 'Asia/Shanghai')::DATE) AS recency_days,
        COUNT(*) AS frequency,
        SUM(total_amount) AS monetary
    FROM orders
    WHERE status = 'paid'
    GROUP BY customer_id
)
SELECT
    c.name,
    r.recency_days,
    r.frequency,
    r.monetary,
    CASE
        WHEN r.recency_days <= 30 AND r.frequency >= 2 AND r.monetary >= 200 THEN '重要价值客户'
        WHEN r.recency_days <= 30 THEN '近期活跃/新客'
        ELSE '沉睡需召回客户'
    END AS segment
FROM rfm r
JOIN customers c ON c.id = r.customer_id
ORDER BY r.monetary DESC;
```
:::

### 第 19 题：把慢速深分页改写成毫秒级游标分页
- **题目**：假设上一页最后一条已查到的排序锚点是 `last_created_at = '2026-12-05 14:20:00+08'`、`last_id = 9`，按 `(created_at DESC, id DESC)` 稳定拿下一页 3 条。
- **易错点**：只写 `WHERE created_at < last_created_at` 会漏掉同一时间戳的其他订单！**正确写法是用 PostgreSQL 的行值比较 `(created_at, id) < (...)`！**

:::answer 查看第 19 题参考答案
```sql
SELECT id, customer_id, total_amount, created_at
FROM orders
WHERE (created_at, id) < ('2026-12-05 14:20:00+08'::TIMESTAMPTZ, 9)
ORDER BY created_at DESC, id DESC
LIMIT 3;
```
:::

### 第 20 题：经典 `NOT IN` + `NULL` 陷阱排查
- **题目**：如果有一个列表 `('上海', '北京', NULL)`，为什么 `SELECT name FROM customers WHERE city NOT IN ('上海', '北京', NULL);` 一行都查不到？怎么修？
- **易错点**：`x NOT IN (a, b, NULL)` 等价于 `x <> a AND x <> b AND x <> NULL`，最后一项永远是 `UNKNOWN`，整句变假！

:::answer 查看第 20 题参考答案
```sql
-- 正确写法 1：用 <> ALL 之前先去掉 NULL
SELECT name, city FROM customers
WHERE city IS DISTINCT FROM '上海'
  AND city IS DISTINCT FROM '北京';

-- 正确写法 2：涉及子查询时，永远改用 NOT EXISTS，彻底杜绝 NULL 黑洞！
SELECT name, city FROM customers c
WHERE NOT EXISTS (
    SELECT 1 FROM (VALUES ('上海'), ('北京'), (NULL)) AS blacklist(city)
    WHERE blacklist.city = c.city
);
```
:::

---

## 附录 F：技术面试高频问答卡（20 题大白话答法）

> 面试回答黄金结构：**先用 1 句话说结论 → 再补 2~3 个核心关键词/机制 → 最后提 1 个实战注意点**，听起来既扎实又不像死背书！

### 1. 什么是索引？为什么常用 B-Tree 而不是哈希？
:::answer 参考答法 + 常追问
- **答法**：索引就像书的目录，避免从头到尾全表扫描。PostgreSQL 默认用 B-Tree（多路平衡树），不仅查等值 `=` 快（`O(log n)`），还天然支持**范围查询（`<`、`>`、`BETWEEN`）、排序（`ORDER BY`）和前缀模糊（`'abc%'`）**；而 Hash 索引只支持纯等值，用途窄得多。
- **常追问**：什么时候用 GIN / BRIN？（JSONB、数组、全文检索、`pg_trgm` 模糊查用 GIN；几亿行按时间递增日志用超轻量的 BRIN。）
:::

### 2. 联合索引 `(a, b, c)`，只查 `WHERE b = 1` 能不能用上？
:::answer 参考答法 + 常追问
- **答法**：通常用不上索引快速定位，因为索引是先按 `a` 排、再按 `b` 排、最后按 `c` 排的，遵循**最左匹配原则**（就像只知道“名”不知道“姓”，翻不了电话本）。如果查询只需要 `a, b, c` 这几列，数据库有时会扫整个索引（Index Only Scan）。
- **2026 加分补充（PG 18+）**：如果前导列 `a` 基数较低（不同值很少），**PG 18+ 支持 B-Tree Skip Scan（跳跃扫描）**，即使不写 `a` 也有机会利用联合索引！
- **实战建议**：建联合索引时，仍建议把**等值过滤、区分度高、高频最先出现的列**放前面，范围查询放后面。
:::

### 3. 哪些情况会导致索引失效？
:::answer 参考答法 + 常追问
- **答法**：最常见 5 类：① 对索引列套函数或做计算（如 `LOWER(email)`、`price + 1 > 50`）；② 前导 `%` 模糊查（`LIKE '%sql%'`）；③ 隐式类型转换（文本列拿数字去比）；④ 不符合最左匹配原则；⑤ 命中比例太高（比如要查全表 60% 的行，优化器觉得直接顺序扫比反复跳转查目录更快）。
:::

### 4. PostgreSQL 的 MVCC 是怎么做到“读不挡写、写不挡读”的？
:::answer 参考答法 + 常追问
- **答法**：PG 每行都藏着 `xmin`（创建事务号）和 `xmax`（删除/更新事务号）。修改数据不是原地覆盖，而是把旧行标上 `xmax` 并追加一行新版本。查询时按当前快照只看“自己该看到”的版本，所以普通 `SELECT` 和 `INSERT/UPDATE/DELETE` 互相不阻塞。
- **常追问**：副作用是什么？（产生死元组和表膨胀，需要 `AUTOVACUUM` 清理回收复用。）
:::

### 5. 为什么删了 90% 的数据，磁盘空间却没变小？`VACUUM` 和 `VACUUM FULL` 有啥区别？
:::answer 参考答法 + 常追问
- **答法**：MVCC 下 `DELETE` 只是标记旧行为死元组。普通 `VACUUM` 不锁表，只是把死元组占的坑标成“**以后新数据可以覆盖复用**”，但不会缩减物理文件大小给操作系统；`VACUUM FULL` 会重写整张表压实释放硬盘空间，但需要独占表锁堵死全站读写，线上严禁乱跑（旧版常用 `pg_repack` 在线重组；**PG 19 已原生内置 `REPACK (CONCURRENTLY)`**，需注意表有主键及长快照限制）。
:::

### 6. 事务的 ACID 是什么？PG 默认隔离级别是什么？
:::answer 参考答法 + 常追问
- **答法**：A 原子性（全成功或全回滚）、C 一致性（约束与业务规则前后成立）、I 隔离性（并发互不干扰）、D 持久性（提交后靠 WAL 保证断电不丢）。PG 默认是 **`Read Committed`**，它不会出现脏读；需要整段报表前后数字完全一致时可升到 `Repeatable Read`（PG 在此级别也不出现幻读）；极严场景用 `Serializable` 并配合应用层重试。
:::

### 7. 电商怎么防止超卖？遇到死锁怎么查和避免？
:::answer 参考答法 + 常追问
- **答法**：防超卖核心是**数据库层原子扣减**：`UPDATE books SET stock = stock - 1 WHERE id = 1 AND stock >= 1;`，检查受影响行数是否为 1（或事务里 `SELECT ... FOR UPDATE` 悲观锁 / `version` 乐观锁）。死锁是两个事务互等对方的锁，PG 会自动检测并杀掉一个报错；查原因看 PostgreSQL 日志里的 `deadlock detected` 或实时查 `pg_blocking_pids()`；预防的铁律是**所有代码按固定顺序（如按 ID 从小到大）加锁，且保持事务尽量短小**。
:::

### 8. 一条 SQL 很慢，你的标准排查流程是什么？
:::answer 参考答法 + 常追问
- **答法**：① 用 `pg_stat_statements` 或慢日志定位最耗时的 SQL（兼顾单次耗时 × 调用频次）；② 跑 `EXPLAIN (ANALYZE, BUFFERS)` 看执行计划，重点盯 `actual time` 最大节点、`Seq Scan`、`Rows Removed by Filter`、估算与实际行数差距；③ 针对性修复（补合适索引、`ANALYZE` 更新统计信息、改写深分页为游标、拆掉 N+1 或索引列函数）；④ 用 `pg_stat_activity` 排除是不是被锁等待拖慢的；⑤ 复测并记录前后耗时。
:::

### 9. PostgreSQL 和 MySQL（InnoDB）最核心的区别？
:::answer 参考答法 + 常追问
- **答法**：客观说各有强项：① 存储上 MySQL 是**聚簇索引表**（行数据挂主键 B+Tree 叶子上），PG 是**堆表**（索引指向物理位置）；② MVCC 上 MySQL 把旧版本放 `Undo Log`，PG 多版本同存表内靠 `VACUUM` 清理；③ 功能上 PG 的复杂 SQL、CTE、窗口函数、`JSONB`、DDL 可事务回滚、以及 `PostGIS`/`pgvector` 扩展生态明显更强；④ MySQL 在国内存量老项目极广、生态资料多。选型看业务场景和团队熟悉度。
:::

### 10. 主从复制能代替备份吗？PITR 是怎么实现的？
:::answer 参考答法 + 常追问
- **答法**：**绝不能！** 主从复制防的是“机器硬盘烧了”，但如果你手滑 `DROP TABLE`，主从 0.1 秒内会把误删也同步过去。防误操作必须靠**定期备份 + PITR（时间点恢复）**：全量物理基础备份（`pg_basebackup`）+ 持续归档下来的 WAL 日志，就能像读档一样精准恢复到事故发生前的那一秒。
:::

### 11. 为什么不能把 `max_connections` 直接开到 5000？`PgBouncer` 有啥用？
:::answer 参考答法 + 常追问
- **答法**：PG 是**每连接一进程**模型，开 5000 个连接会吃光内存并导致 CPU 剧烈上下文切换，反而越开越慢。用 `PgBouncer` 做连接池（推荐 `transaction` 事务级模式），外部来几千个客户端排队，实际打到 PG 的只有几十个活跃真连接，既省内存又稳如老狗。
:::

### 12. 线上大表加字段、建索引怎么不拖垮业务？
:::answer 参考答法 + 常追问
- **答法**：① 加普通索引必加 `CREATE INDEX CONCURRENTLY`；② 加固定默认值新列（PG 11+）是瞬间元数据操作；③ 加约束用 `NOT VALID` + 后续 `VALIDATE CONSTRAINT` 分两步；④ 任何线上 DDL 前必设 `SET lock_timeout = '2s';`——抢不到锁立刻主动放弃，绝不在队列里卡死后面几百个正常请求。
:::

### 13. Redis 和 PostgreSQL 怎么配合？会有什么一致性问题？
:::answer 参考答法 + 常追问
- **答法**：PG 是主库（真相来源），Redis 是内存高速便利贴。常用 Cache-Aside：读先查 Redis，没命中再查 PG 并回写设 `TTL`；写时先更新 PG 再**删除**对应 Redis 缓存（比直接覆盖缓存更少脏数据），如果删缓存偶发失败靠合理 `TTL` 兜底。
:::

### 14. 什么是 N+1 查询问题？ORM 怎么避坑？
:::answer 参考答法 + 常追问
- **答法**：比如查 100 笔订单发了 1 条 SQL，然后循环每笔订单又去查 1 次顾客，总共发了 `1 + 100 = 101` 条 SQL，把网络延迟放大 100 倍。解法是改成 1 次 `JOIN`、批量 `WHERE id = ANY(...)` 或 ORM 的预加载（eager loading），并且开发时一定要打开 SQL 日志看 ORM 背后到底发了多少句！
:::

### 15. `Session + Cookie` 和 `JWT` 有啥区别？密码怎么安全存储？
:::answer 参考答法 + 常追问
- **答法**：Session 状态存服务端（好随时踢人下线）；JWT 把用户信息签上防伪章发给客户端（免查库、适合多服务，但提前作废需配合黑名单），且务必设合理过期时间和强密钥。密码**绝不能明文或用 MD5/SHA1 存**，必须用 **`argon2` 或 `bcrypt`** 做加盐不可逆慢哈希。
:::

### 16. 什么是 SQL 注入？怎么彻底防止？
:::answer 参考答法 + 常追问
- **答法**：把用户输入直接用字符串拼接进 SQL，让输入内容被误当成 SQL 命令执行（如 `' OR '1'='1` 拖库）。根治办法是**全链路使用参数化查询（Prepared Statement）**，把 SQL 模板和数据彻底分开；同时配合数据库最小权限原则兜底。
:::

### 17. 什么是跨域（CORS）？怎么解决？
:::answer 参考答法 + 常追问
- **答法**：浏览器出于安全保护，默认禁止 `A 域名/端口` 的网页脚本去读取 `B 域名/端口` 的接口响应。它不是数据库或后端挂了，解决办法是在后端配置 `CORS` 白名单响应头（允许指定前端来源），上线别图省事无脑配 `*`。
:::

### 18. 数仓为什么要分层（ODS/DWD/DWS/ADS）？事实表和维度表啥区别？
:::answer 参考答法 + 常追问
- **答法**：分层是为了**复用、口径统一、出问题好定位**（ODS 存原样、DWD 洗干净明细、DWS 按主题轻汇总、ADS 直接喂看板）。事实表记录“发生的业务事件和数字”（如订单金额、数量），维度表记录“背景属性”（如用户、商品、时间），合起来组成星型模型方便分析切片。
:::

### 19. 昨天订单销售额突然跌了 20%，你怎么排查？
:::answer 参考答法 + 常追问
- **答法**：① **先排假跌**：ETL 断了没、埋点漏了没、口径变了没、是不是正常周末波动；② **拆公式**：`GMV = UV × 转化率 × 客单价`，看哪一项掉得最狠；③ **切维度下钻**：渠道、新老客、城市、品类、端版本（iOS/Android）；④ **核对动作**：发版 Bug、支付故障、活动下线、竞品促销。最后给有数据证据的结论和止血建议。
:::

### 20. 介绍一下你最得意的一个项目难点（通用万能话术骨架）
:::answer 参考答法骨架
- **STAR 4 句**：
  1. **背景（S）**：我在做 `[项目名]` 时，模拟/处理了 `[50万行订单数据 / 多人并发下单]`；
  2. **难点（T）**：遇到了 `[查询耗时 800ms+ / 并发扣库存超卖 / 表膨胀]` 的问题；
  3. **行动（A）**：我用 `[EXPLAIN ANALYZE / 原子条件更新 / 复合索引+游标分页]` 定位并改造，顺便补了 `[pytest 测试 / 备份恢复演练]`；
  4. **结果（R）**：最终把 `[耗时降到 1.2ms / 并发压测零超卖 / 成功从 PITR 恢复全量数据]`，代码和复盘报告都已开源在 GitHub。
:::
