
---

## 阶段三：SQL 进阶——多表合作、现代特性与复杂统计

### 第 10 课：多表关系与企业级建表规矩

**本课目标**：学会设计多张关联表，懂“三范式”与适度冗余，记住大公司建表的 6 条硬规矩。

#### 1. 表之间的 3 种关系
1. **一对一（1 : 1）**：一个用户 对应 一张“实名认证详情表”。通常用来把不常查的大字段拆出去。
2. **一对多（1 : N）**：一个顾客 可以下 **多笔订单**。设计方法：**在“多”的那张表（订单表）里放一个 `user_id`** 指向顾客表。
3. **多对多（N : N）**：一个订单 可以买 **多种饮品**，一种饮品 也会出现在 **多个订单** 里。设计方法：**专门建一张“中间表”（订单明细表 `order_items`）**，同时记 `order_id` 和 `drink_id`！

#### 2. 什么是“三范式”？（设计不乱的 3 条常识）
* **第一范式（1NF）**：每列只放一个值，不能把“珍珠奶茶×2, 柠檬水×1”塞进同一个格子（否则没法统计卖了几杯！）。
* **第二范式（2NF）**：非主键列必须依赖**完整的主键**（别把商品名称混进只该存关系的表里）。
* **第三范式（3NF）**：别绕弯子重复存信息（比如订单表有 `user_id`，通常不用再重复存 `user_birthday`）。
* **反范式（适度冗余）**：真实工作里**不会死板照抄三范式**！例如订单明细表通常会**刻意多存一份当时的 `drink_price`（下单单价）**——因为奶茶下个月可能涨价，历史账单必须锁死当时的成交价！

#### 3. 为什么很多互联网公司「少用外键（Foreign Key）」？
* **外键**是数据库帮你强制检查：“订单里的 `user_id` 必须在用户表真实存在”。
* 听起来很好，但大公司高并发系统往往**不用物理外键**，而是由后端代码检查：因为外键会影响写入性能、增加锁冲突，而且以后做分库分表非常麻烦。*（但“逻辑上的关联 ID”一定都要有！）*

#### 4. 大公司建表 6 条硬规矩
1. **命名规范**：全小写、单词用下划线隔开（如 `order_items`），不用拼音缩写、不用保留字（别叫 `order`、`desc`）。
2. **存钱用 `DECIMAL(10, 2)` 或存“分”的整数 `BIGINT`**，绝不用 `FLOAT/DOUBLE`。
3. **逻辑删除（假删除）**：加一列 `is_deleted TINYINT DEFAULT 0`（0 正常，1 已删），平时删除只是改标记，防后悔。
4. **审计时间列**：每张核心表必备 `created_at`（创建时间）和 `updated_at`（自动更新 `ON UPDATE CURRENT_TIMESTAMP`）。
5. **状态用数字码 + 注释**：`status TINYINT COMMENT '0待支付 1已支付 2已完成 3已取消'`。
6. **时区统一**：服务器与数据库尽量统一用 `UTC` 或 `Asia/Shanghai`（东八区），并在文档里写清楚，别一半表东八区一半表伦敦时间！

> **小练习 10**：「学生」和「课程」之间是什么关系？需要几张表来存？

<details>
<summary>点击查看参考答案</summary>

**多对多（N : N）**（一个学生可选多门课，一门课有多个学生）。至少需要 **3 张表**：`students`（学生表）、`courses`（课程表）、`enrollments`（选课中间表，存 `student_id` 和 `course_id`）。

</details>

---

### 第 11 课：把多张表拼在一起查（JOIN）

**本课目标**：彻底分清 `INNER JOIN`、`LEFT JOIN`、`RIGHT JOIN`、自连接和 `UNION`，避开“数据翻倍”大坑。

先假设有两张极简表：
* `users`（顾客）：`(1, 张三)`, `(2, 李四)`, `(3, 王五)`
* `orders`（订单）：`(101, user_id=1, 30元)`, `(102, user_id=1, 20元)`, `(103, user_id=2, 50元)` *(王五还没下过单)*

#### 1. 最常用的两种连接（记住 95% 场景）

<!-- SVG:join-venn -->
```sql
-- 1. INNER JOIN（内连接）：只保留“两边都对得上”的行（王五不会出现）
SELECT u.name, o.id AS order_id, o.amount
FROM users u
INNER JOIN orders o ON u.id = o.user_id;

-- 2. LEFT JOIN（左连接）：以左表为主，左表的人全部保留！右边没对上的补 NULL（王五会出现，amount 为 NULL）
SELECT u.name, o.id AS order_id, o.amount
FROM users u
LEFT JOIN orders o ON u.id = o.user_id;
```
> **超高频面试题：找出从来没下过单的顾客！**
> ```sql
> SELECT u.name
> FROM users u
> LEFT JOIN orders o ON u.id = o.user_id
> WHERE o.id IS NULL;
> ```
* `RIGHT JOIN`：和 `LEFT JOIN` 反过来，以右表为主（工作中基本都写成 `LEFT JOIN`，可读性更好）。
* **自连接**：一张表自己连自己，比如员工表里有 `manager_id`（直属领导 ID），用 `employees e JOIN employees m ON e.manager_id = m.id` 就能查出每个人的老板名字。

#### 2. 上下拼接：`UNION` vs `UNION ALL`
* **`JOIN` 是左右拼接**（增加列），**`UNION` 是上下堆叠**（增加行，要求列数相同）。
* **`UNION`**：会自动去重（慢一点）。
* **`UNION ALL`**：**不去重，直接拼**（更快！确定不会重复或需要保留重复时永远用它）。

#### 3. 新手头号大坑：笛卡尔积与“金额翻倍”
1. 忘了写 `ON u.id = o.user_id`，3 个用户 × 3 笔订单会变成 **9 行**（笛卡尔积）！
2. **一对多 JOIN 后直接 `SUM`**：如果一笔订单有 3 个商品明细，把「订单表」和「订单明细表」JOIN 后再对 `orders.amount` 求和，这笔订单的金额会被**重复算 3 次**！
   * **解法**：先在子查询里按 `order_id` 把明细汇总好（变成 1:1），再去 JOIN 订单表！

> **小练习 11**：在 `LEFT JOIN` 里，把筛选条件 `o.status = 1` 写在 **`ON` 后面** 和写在 **`WHERE` 后面**，结果一样吗？

<details>
<summary>点击查看参考答案</summary>

**不一样！**
* 写在 **`ON` 后面**：只过滤右表匹配，左表所有行（哪怕没匹配到已支付订单的用户）**依然保留**，右表显示 `NULL`。
* 写在 **`WHERE` 后面**：先连接完，再把右表不是 `1` 的行（包括 `NULL`）全筛掉——`LEFT JOIN` 就退化成了 `INNER JOIN`！

</details>

---

### 第 12 课：拆解复杂查询——子查询与 CTE

**本课目标**：学会把绕脑子的需求拆成清晰的小步骤，掌握 `EXISTS` 与 MySQL 8.0 超好用的 `WITH ... AS`。

#### 1. 子查询（查询里套另一个查询）
```sql
-- 1. 标量子查询（返回 1 个值）：查比“平均价格”贵的饮品
SELECT name, price
FROM drinks
WHERE price > (SELECT AVG(price) FROM drinks);

-- 2. IN 子查询（返回一列）：查下过单的顾客
SELECT name FROM users
WHERE id IN (SELECT DISTINCT user_id FROM orders);

-- 3. EXISTS（判断“是否存在”，遇到第一条匹配就停，大表常比 IN 高效）
SELECT u.name
FROM users u
WHERE EXISTS (
  SELECT 1 FROM orders o WHERE o.user_id = u.id
);
```
> **⚠️ `NOT IN` 的坑**：如果子查询结果里混进了哪怕 **1 个 `NULL`**，整个 `NOT IN` 会返回**空结果**！所以排查“不存在”优先用 **`NOT EXISTS`** 或 **`LEFT JOIN ... WHERE ... IS NULL`**。

#### 2. 公用表表达式 CTE（`WITH ... AS`）——让代码像作文一样清楚！
以前写 5 层嵌套的子查询，自己隔两天都看不懂。MySQL 8.0 支持 **`WITH ... AS`**，相当于**把每一步结果暂存成一个“临时小表”**，一步步往下接：

```sql
WITH
  -- 第一步：算出每笔已支付订单属于哪个用户
  paid_orders AS (
    SELECT user_id, amount
    FROM orders
    WHERE status = 1
  ),
  -- 第二步：按用户汇总总消费
  user_spend AS (
    SELECT user_id, SUM(amount) AS total_amount
    FROM paid_orders
    GROUP BY user_id
  )
-- 第三步：连上用户表，找出总消费 >= 100 的 VIP
SELECT u.name, s.total_amount
FROM user_spend s
JOIN users u ON u.id = s.user_id
WHERE s.total_amount >= 100
ORDER BY s.total_amount DESC;
```
是不是一眼就看懂了？面试手写复杂 SQL 时用 CTE，面试官会觉得你逻辑特别清晰！

#### 3. 递归 CTE（`WITH RECURSIVE`）——解决「缺日期补 0」与层级树 🆕
做日报/折线图时，如果 `12-02` 一笔订单都没有，普通 `GROUP BY` 结果里会**直接少了 `12-02` 这天**！用递归 CTE 先生成完整连续日期，再 `LEFT JOIN` 订单表就能补上 `0`：
```sql
WITH RECURSIVE calendar AS (
  SELECT DATE('2026-12-01') AS dt
  UNION ALL
  SELECT DATE_ADD(dt, INTERVAL 1 DAY)
  FROM calendar
  WHERE dt < '2026-12-05'
)
SELECT
  c.dt,
  IFNULL(SUM(o.pay_amount), 0) AS 当日营收
FROM calendar c
LEFT JOIN orders o
  ON DATE(o.created_at) = c.dt AND o.status = 1
GROUP BY c.dt
ORDER BY c.dt;
```
> 提醒：MySQL 8.0 默认最大递归深度是 **1000**，生成一两年日期完全够用；递归 CTE 还能顺藤摸瓜查「公司部门上下级」和「评论区盖楼回复」。

#### 4. 面试经典：删除表里的重复数据（保留 `id` 最小的那一条） 🆕
假设 `drinks` 表手滑插了两遍 `'珍珠奶茶'`，只留最早那条（最小 `id`）：
```sql
DELETE d1
FROM drinks d1
JOIN drinks d2
  ON d1.name = d2.name AND d1.id > d2.id;
```
*(写之前老规矩：先改成 `SELECT d1.*` 亲眼确认要删的是哪些重复行！)*

> **小练习 12**：为什么 `WHERE id NOT IN (1, 2, NULL)` 查不出任何数据？怎么改写最安全？

<details>
<summary>点击查看参考答案</summary>

因为在 SQL 三值逻辑里，`id <> NULL` 结果是 `UNKNOWN`（未知），整串 `AND` 条件就变成了未知，一行都过不了。改用 **`NOT EXISTS`** 或 **`LEFT JOIN ... IS NULL`**，或者在子查询里加上 `WHERE col IS NOT NULL`。

</details>

---

### 第 13 课：窗口函数——面试最爱考的神器（MySQL 8.0+）

**本课目标**：掌握排名（`ROW_NUMBER`/`RANK`/`DENSE_RANK`）、累加求和、对比上一行/下一行（`LAG`/`LEAD`），轻松秒杀“每组前 N 名”！

#### 1. 它和 `GROUP BY` 有什么本质区别？
* **`GROUP BY`**：把多行**压缩合并**成 1 行（原来的明细不见了）。
* **窗口函数（`OVER (...)`）**：**保留每一行原始明细**，同时在旁边多加一列统计/排名结果！

#### 2. 三大排名函数（背下来，面试必考！）
假设某分类价格是 `22, 18, 18, 15`：

| 价格 | `ROW_NUMBER()` | `RANK()` | `DENSE_RANK()` |
| :---: | :---: | :---: | :---: |
| 22 | 1 | 1 | 1 |
| 18 | 2 | 2 | 2 |
| 18 | 3 | 2 | 2 |
| 15 | 4 | **4**（跳号） | **3**（不跳号） |

#### 3. 经典题：找出「每个分类价格前 2 名」的饮品（Top-N）
```sql
WITH ranked AS (
  SELECT
    category,
    name,
    price,
    DENSE_RANK() OVER (
      PARTITION BY category    -- 按分类各自划一个“小窗口”
      ORDER BY price DESC      -- 窗口内按价格从高到低排
    ) AS rn
  FROM drinks
)
SELECT category, name, price, rn
FROM ranked
WHERE rn <= 2;
```
> 提醒：窗口函数**不能直接写在 `WHERE` 里**，所以外面包一层 CTE 或子查询再 `WHERE rn <= 2`！

#### 4. 累加求和 & 看上一行/下一行（同比、环比、算差值）
```sql
SELECT
  dt,
  revenue,
  -- 从第一天累加到今天的累计销售额
  SUM(revenue) OVER (ORDER BY dt)           AS 累计营收,
  -- 取“前一天”的销售额（没有就填 0）
  LAG(revenue, 1, 0) OVER (ORDER BY dt)     AS 昨日营收,
  -- 算今天比昨天涨跌了多少
  revenue - LAG(revenue, 1, 0) OVER (ORDER BY dt) AS 日环比增量
FROM daily_sales;
```
* `LEAD(列, 1)` 则相反，是偷看“**下一行**”的值。

#### 5. 窗口函数再认 3 个实用帮手 🆕
* **`NTILE(4) OVER (ORDER BY 消费额 DESC)`**：把用户均匀切成 **4 份（四分位）**，轻松划出 Top 25% 高价值人群。
* **`PERCENT_RANK()`**：算出某个数据排在“**超过百分之多少的人**”（百分位排名）。
* **`FIRST_VALUE(列)` / `LAST_VALUE(列)`**：取窗口里的第一条 / 最后一条（用 `LAST_VALUE` 时别忘加窗口范围 `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`，否则默认只看到当前行！）。

> **小练习 13**：如果要给员工按部门发奖金，工资并列第一的两个人都是第 1 名，下一个人算**第 2 名**（不跳号），应该用哪个排名函数？

<details>
<summary>点击查看参考答案</summary>

**`DENSE_RANK()`**（`RANK()` 会让下一个人变第 3 名；`ROW_NUMBER()` 会强行分出 1、2 名）。

</details>

---

### 第 14 课：版本演进（8.4 / 9.7 LTS & 日历版）、JSON / 向量与排序规则 🆕

**本课目标**：答得出“MySQL 5.7 / 8.0 / 8.4 / 9.7 LTS 和 26.x 有啥区别”，了解最新原生 **`VECTOR`** 与超图优化器，会用 `JSON` 存灵活数据，不踩大小写坑。

#### 1. MySQL 版本演进全景（2026 年底最新面试必知！）
| 版本 | 状态（截至 2026 年底） | 你必须知道的变化 |
| :--- | :---: | :--- |
| **MySQL 5.7** | 早已停服（老系统遗留） | **不支持**窗口函数、CTE；默认字符集还是老版 `latin1` |
| **MySQL 8.0** | **2026 年 4 月已 EOL**（最后一版 `8.0.46`） | 经典里程碑：加入窗口函数、CTE、默认 `utf8mb4`、隐藏/降序/函数索引、移除查询缓存、数据字典进 InnoDB |
| **MySQL 8.4 LTS** | **当前主流稳定 LTS** | 默认禁用 `mysql_native_password`；**彻底移除旧版 `MASTER`/`SLAVE` 复制命令**（改用 `SOURCE`/`REPLICA`/`BINARY LOG`） |
| **MySQL 9.7 LTS** | **2026 年 4 月新 LTS（支持至 2034）** | **彻底移除** `mysql_native_password`；社区版重磅加入 **超图优化器**、原生 **`VECTOR`** 向量类型、**JSON 对偶视图**、**JavaScript 存储程序（MLE）** |
| **MySQL 26.x（如 `26.7` / `26.10`）** | 创新版（Innovation） | 9.7 之后**改用日历版本号 `YY.M.P`**（年.月.补丁），每季度发新功能，尝鲜测试用，生产首选 **LTS** |

**3 个最值得了解的 MySQL 9.7 LTS 现代新特性（面试加分！）**：
1. **原生 `VECTOR` 向量类型（拥抱 AI / RAG）**：InnoDB 表里可以直接存 AI 向量，搭配 `STRING_TO_VECTOR()`、`VECTOR_TO_STRING()` 和相似度计算 `VECTOR_DISTANCE()`（支持 `COSINE`、`EUCLIDEAN` 等）。
2. **Hypergraph Optimizer（超图优化器）**：过去只有商业版/云版能用，9.7 已进入免费社区版！面对复杂多表分析查询能挑出更聪明的连接顺序（可通过 `SET optimizer_switch = 'hypergraph_optimizer=on';` 开启测试）。
3. **JSON Duality Views & JavaScript 存储程序**：既能按“表格关系”读写、又能按“JSON 文档”直接增删改同一份数据；还能通过 MLE 组件用 **`LANGUAGE JAVASCRIPT`** 写存储函数和过程。

#### 2. `JSON` 字段基础（半结构化数据）
电商里商品属性千奇百怪（奶茶有“甜度/冰量”，衣服有“尺码/颜色”），用 `JSON` 列存拓展信息很方便：
```sql
CREATE TABLE product_ext (
  id   BIGINT PRIMARY KEY,
  attr JSON COMMENT '扩展属性'
);

INSERT INTO product_ext VALUES (1, '{"sweet": "少糖", "ice": "去冰", "toppings": ["珍珠", "椰果"]}');

-- 取出 JSON 里的某个值（->> 会去掉双引号，比 -> 更常用）
SELECT
  id,
  attr->>'$.sweet'       AS 甜度,
  attr->>'$.toppings[0]' AS 第一种小料
FROM product_ext
WHERE attr->>'$.ice' = '去冰';
```
> 原则：经常用来过滤/关联/统计的核心字段**一定要单独建列**；只有零散、不固定、偶尔查一下的拓展信息才放进 `JSON`。

#### 3. 排序规则 Collation（`'abc'` 到底等不等于 `'ABC'`？）
你可能见过这串吓人的名字：`utf8mb4_0900_ai_ci`，拆开看其实特简单：
* `utf8mb4`：满血版字符集。
* `ai` = *accent insensitive*（不区分重音符号，如 `e` 和 `é` 算一样）。
* **`ci`** = *case insensitive*（**不区分大小写！** 所以 `'abc' = 'ABC'` 会判为相等！）。
* **`utf8mb4_bin`** 或 `utf8mb4_0900_bin`：**区分大小写**（按二进制逐字节比）。
> **避坑**：如果业务里的兑换码、邀请码需要区分大小写（`'Ab12'` ≠ `'ab12'`），建这一列时记得指定 `COLLATE utf8mb4_bin`，或在查询时用 `BINARY`。

> **小练习 14**：老项目用的 MySQL 5.7，你写的 `ROW_NUMBER()` 报错了，为什么？怎么改？

<details>
<summary>点击查看参考答案</summary>

因为 **MySQL 5.7 不支持窗口函数**（8.0 才加入）。在 5.7 中要么升级数据库，要么用“用户变量 `@rn`”或“自连接计数”模拟排名。

</details>

---

### 第 15 课：视图、临时表、存储过程与触发器

**本课目标**：知道这四个“进阶对象”各是什么、什么时候用，以及为什么大公司一般禁/少用后两个。

1. **视图（View）——保存下来的“查询快捷方式”**
   * 不真正存数据，只是把一段常用的长 `SELECT` 起个名字，下次像普通表一样查：
     ```sql
     CREATE VIEW v_hot_drinks AS
     SELECT name, price FROM drinks WHERE price <= 20;

     SELECT * FROM v_hot_drinks;
     ```
   * **适用**：给只看某几列的同事“脱敏展示”（比如隐藏手机号、工资列），或复用固定报表。
2. **临时表（Temporary Table）——用完即焚的草稿纸**
   * `CREATE TEMPORARY TABLE tmp_xxx ...`，只在你当前这个连接里看得见，断开连接自动销毁，不污染正式库。
3. **存储过程（Stored Procedure）——写在数据库里的“程序脚本”**
   * 能把循环、判断、多条 SQL 打包存进数据库里调用。
4. **触发器（Trigger）——“自动连锁反应开关”**
   * 例如“每往订单表插一行，就自动扣一次库存”。

> **为什么互联网大厂普遍限制/禁止「存储过程」和「触发器」？**
> 1. **难排查**：代码藏在数据库里，开发人员找 Bug 时根本看不到暗地里触发了什么。
> 2. **难协作、难版本管理**：不像 Java/Python 代码能方便在 Git 里评审、回滚。
> 3. **给数据库增加负担**：数据库是最难扩容的瓶颈，应该专心存数据，复杂逻辑放在后端代码里。
> *(但在银行、传统 ERP 或部分数据仓库里依然会见到它们，所以面试要懂原理！)*

> **小练习 15**：想让实习生查订单数据，但不想让他看到用户的真实手机号和住址，用本课的哪个工具最合适？

<details>
<summary>点击查看参考答案</summary>

创建一个**视图（View）**，视图里只选取非敏感列（或把手机号脱敏），然后只给实习生账号授予这个视图的查询权限。

</details>

---

### 第 16 课：Excel / CSV 导入导出实战 🆕

**本课目标**：搞定上班第一天最常见的杂活——把 Excel/CSV 稳稳导进 MySQL，以及导出给老板不乱码。

#### 1. 导入前必做的 4 个检查（避开 90% 的坑）
1. **转成 `CSV UTF-8` 格式**：Excel 的 `.xlsx` 先另存为 **CSV UTF-8（逗号分隔）**。
2. **防长编号变科学计数法**：订单号、身份证超过 15 位，在 Excel 里双击打开会变成 `1.23457E+17` 并且**后面的数字永久变 0**！记住：用 **记事本 / VS Code** 打开查看，别用 Excel 直接点“保存”。
3. **统一日期格式**：尽量改成标准的 `2026-12-26 14:30:00`，别混用 `2026/12/26` 和 `26-Dec`。
4. **清理表头和空行**：删掉 Excel 顶部合并单元格的“大标题”、底部“合计行”。

#### 2. 怎么导入？
* **小白/几万行以内（最推荐）**：用 **DBeaver** 右键表名 →「导入数据（Import Data）」→ 选 CSV 文件 → 一一核对列映射 → 确认编码是 `UTF-8` → 执行！
* **几百万行大文件（飞快！）**：用 MySQL 的 **`LOAD DATA INFILE`** 命令（比一条条 `INSERT` 快几十倍）：
  ```sql
  LOAD DATA LOCAL INFILE '/path/to/orders.csv'
  INTO TABLE orders
  CHARACTER SET utf8mb4
  FIELDS TERMINATED BY ','
  ENCLOSED BY '"'
  LINES TERMINATED BY '\n'
  IGNORE 1 LINES;  -- 跳过第一行表头
  ```
  > *Windows / Mac / Linux 换行符小提醒*：Windows 生成的 CSV 换行符通常是 `\r\n`，Mac 和 Linux 通常是 `\n`。如果导入后最后一列莫名多出空格或回车，把 `LINES TERMINATED BY '\n'` 改成 `'\r\n'`（或直接用 DBeaver 导入，会自动识别）。

#### 3. 导出给老板/运营看，怎么防止 Excel 打开乱码？
* 在 DBeaver 查询结果上右键 →「导出数据」→ 可以**直接导成 `.xlsx`**，省心不乱码！
* 如果必须导 `.csv`，记得勾选 **UTF-8 with BOM**（Excel 双击打开才不会中文变乱码）。

> **小练习 16**：运营发给你一份 5 万行的订单 Excel，里面有 18 位数字的订单号。直接用 Excel 打开再点保存会出什么惨剧？怎么避免？

<details>
<summary>点击查看参考答案</summary>

18 位订单号会被 Excel 自动转为科学计数法，最后几位**永久丢失变成 `000`**！避免方法：用 Excel 的「数据 → 从文本/CSV 导入」把该列指定为**文本格式**，或直接用 DBeaver/Python 脚本读取原始文件导入。

</details>
