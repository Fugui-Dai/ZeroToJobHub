
---

## 阶段四：真实项目实战、排错急救、协作与刷题

### 第 17 课：听懂业务需求与确认“统计口径” 🆕

**本课目标**：把老板/产品经理口语化的模糊需求，精准翻译成没有歧义的 SQL，避开“数算对了但口径错了”的职场大坑。

#### 1. 现实 vs 考试
* **考试题**：会写明“查 `status = 1` 的非测试用户 2026 年 12 月订单总金额”。
* **真实上班**：老板只会扔来一句话——*“帮我拉一下上个月卖了多少钱，回头客多不多？”*

#### 2. 写 SQL 前必问的「口径确认 6 问清单」
1. **时间范围**：按“自然月（1号～月底）”还是“近 30 天”？按下单时间 `created_at` 还是支付时间 `paid_at`？
2. **有效订单**：未支付的算不算？**取消的、退款/部分退款的**扣不扣？
3. **金额口径**：算**商品原价**（GMV），还是算**用户实付金额**（扣掉优惠券、运费）？
4. **人群范围**：要不要剔除**公司内部测试账号、刷单账号、员工号**？
5. **去重标准**：“买过的人”是按 `user_id` 去重算人数，还是按订单数算人次？
6. **什么叫“回头客”**：历史上买过 ≥2 次？还是上个月买过 ≥2 次？同一天下两单算不算复购？

> **职场加分金句**：交数据给老板时，顺手附上一行字——*“口径说明：统计 2026-12-01 至 12-31 期间，已支付且未全额退款、剔除测试账号的实付金额。”* 别人会觉得你超级专业、靠谱！

> **小练习 17**：运营问你：“上周新注册用户的转化率是多少？” 请列出你在写 SQL 前应该反问确认的至少 3 个口径问题。

<details>
<summary>点击查看参考答案</summary>

1）“上周”具体是指哪一天到哪一天（周一到周日还是近 7 天）？
2）“转化”是指完成**下单**、还是完成**支付**、还是**核销未退款**？
3）转化观察窗口是“注册当天内”、“注册后 7 天内”，还是“截至今天”？
4）是否需要剔除内部测试/作弊注册账号？

</details>

---

### 第 18 课：从零设计一个完整业务数据库（奶茶外卖平台）

**本课目标**：把前面学的所有建表知识用起来，搭建一套可直接运行、贴近真实公司的完整项目库。

#### 1. 核心表关系图（文字 ER 图）
* `users`（顾客） **1 : N** `orders`（订单）
* `orders`（订单） **1 : N** `order_items`（订单明细） **N : 1** `drinks`（饮品）
* `users`（顾客） **1 : N** `user_logins`（登录日志，用来算留存率、连续登录）

#### 2. 完整建表 + 模拟数据（可直接复制到 DBeaver 整段运行！）
```sql
CREATE DATABASE IF NOT EXISTS tea_mall
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_0900_ai_ci;
USE tea_mall;

-- 1. 顾客表
CREATE TABLE users (
  id          BIGINT      PRIMARY KEY AUTO_INCREMENT,
  nickname    VARCHAR(30) NOT NULL,
  city        VARCHAR(20) NOT NULL DEFAULT '上海',
  is_test     TINYINT     NOT NULL DEFAULT 0 COMMENT '1测试号 0正常用户',
  created_at  DATETIME    NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='顾客表';

-- 2. 饮品表
CREATE TABLE drinks (
  id        BIGINT        PRIMARY KEY AUTO_INCREMENT,
  name      VARCHAR(50)   NOT NULL,
  category  VARCHAR(20)   NOT NULL,
  price     DECIMAL(10,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='饮品表';

-- 3. 订单主表
CREATE TABLE orders (
  id          BIGINT        PRIMARY KEY AUTO_INCREMENT,
  user_id     BIGINT        NOT NULL,
  pay_amount  DECIMAL(10,2) NOT NULL COMMENT '实付金额',
  status      TINYINT       NOT NULL COMMENT '0待支付 1已支付 2已退款 3已取消',
  created_at  DATETIME      NOT NULL,
  INDEX idx_user_time (user_id, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='订单表';

-- 4. 订单明细表（中间表 + 冗余下单单价）
CREATE TABLE order_items (
  id          BIGINT        PRIMARY KEY AUTO_INCREMENT,
  order_id    BIGINT        NOT NULL,
  drink_id    BIGINT        NOT NULL,
  unit_price  DECIMAL(10,2) NOT NULL COMMENT '成交当时单价',
  qty         INT           NOT NULL DEFAULT 1 COMMENT '购买杯数',
  INDEX idx_order (order_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='订单明细表';

-- 5. 登录日志表（算活跃、留存、连续登录）
CREATE TABLE user_logins (
  id          BIGINT   PRIMARY KEY AUTO_INCREMENT,
  user_id     BIGINT   NOT NULL,
  login_date  DATE     NOT NULL,
  UNIQUE KEY uk_user_day (user_id, login_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='每日登录去重表';

-- 灌入模拟数据
INSERT INTO users (id, nickname, city, is_test, created_at) VALUES
  (1, '阿明', '上海', 0, '2026-12-01 09:00:00'),
  (2, '小红', '北京', 0, '2026-12-01 10:30:00'),
  (3, '大壮', '上海', 0, '2026-12-02 14:00:00'),
  (4, '小丽', '广州', 0, '2026-12-03 11:15:00'),
  (5, '测试员', '上海', 1, '2026-12-01 08:00:00');

INSERT INTO drinks (id, name, category, price) VALUES
  (1, '珍珠奶茶', '奶茶', 15.00),
  (2, '杨枝甘露', '果茶', 22.00),
  (3, '生椰拿铁', '咖啡', 19.00),
  (4, '柠檬水',   '果茶',  8.00);

INSERT INTO orders (id, user_id, pay_amount, status, created_at) VALUES
  (101, 1, 37.00, 1, '2026-12-01 12:00:00'),
  (102, 1, 19.00, 1, '2026-12-03 15:00:00'),
  (103, 2, 22.00, 1, '2026-12-01 13:20:00'),
  (104, 3, 15.00, 2, '2026-12-02 16:00:00'), -- 退款
  (105, 4,  8.00, 1, '2026-12-04 18:00:00'),
  (106, 1, 15.00, 1, '2026-12-05 10:00:00'),
  (107, 5, 99.00, 1, '2026-12-01 08:10:00'); -- 测试号订单

INSERT INTO order_items (order_id, drink_id, unit_price, qty) VALUES
  (101, 1, 15.00, 1), (101, 2, 22.00, 1),
  (102, 3, 19.00, 1),
  (103, 2, 22.00, 1),
  (104, 1, 15.00, 1),
  (105, 4,  8.00, 1),
  (106, 1, 15.00, 1),
  (107, 2, 22.00, 4);

INSERT INTO user_logins (user_id, login_date) VALUES
  (1, '2026-12-01'), (1, '2026-12-02'), (1, '2026-12-03'), (1, '2026-12-05'),
  (2, '2026-12-01'), (2, '2026-12-02'), (2, '2026-12-08'),
  (3, '2026-12-02'), (4, '2026-12-03');
```

> **小练习 18**：上面 `orders` 里专门放了一个 `is_test = 1` 的测试用户订单（107 号，99 元）。真实写 SQL 时如果不关联 `users` 表过滤它，报表会多出多少虚假收入？

<details>
<summary>点击查看参考答案</summary>

会虚增 **99.00 元**（比实际有效总收入 101.00 元几乎翻了一倍）！所以业务分析里“过滤测试号”是铁律。

</details>

---

### 第 19 课：20 道企业高频查数实战（直接基于 `tea_mall` 练习！）

**本课目标**：把老板和面试官最爱问的 20 类业务指标全部亲手跑通一遍（默认口径：已支付 `status = 1` 且剔除测试用户 `is_test = 0`）。

```sql
-- 【1】有效订单总数、下单人数、实付总营收(GMV)、客单价
SELECT
  COUNT(*) AS 有效订单数,
  COUNT(DISTINCT o.user_id) AS 下单人数,
  SUM(o.pay_amount) AS 总营收,
  ROUND(SUM(o.pay_amount) / COUNT(*), 2) AS 客单价
FROM orders o
JOIN users u ON u.id = o.user_id
WHERE o.status = 1 AND u.is_test = 0;

-- 【2】按城市统计总消费与人数
SELECT u.city, COUNT(DISTINCT u.id) AS 人数, IFNULL(SUM(o.pay_amount), 0) AS 营收
FROM users u
LEFT JOIN orders o ON u.id = o.user_id AND o.status = 1
WHERE u.is_test = 0
GROUP BY u.city
ORDER BY 营收 DESC;

-- 【3】找出从未下过有效订单的用户
SELECT u.id, u.nickname
FROM users u
LEFT JOIN orders o ON u.id = o.user_id AND o.status = 1
WHERE u.is_test = 0 AND o.id IS NULL;

-- 【4】统计每个饮品的总销量（杯数）和销售额，按销量降序（热销榜）
SELECT d.name, d.category, SUM(oi.qty) AS 销量杯数, SUM(oi.unit_price * oi.qty) AS 销售额
FROM order_items oi
JOIN orders o ON o.id = oi.order_id
JOIN users u ON u.id = o.user_id
JOIN drinks d ON d.id = oi.drink_id
WHERE o.status = 1 AND u.is_test = 0
GROUP BY d.id, d.name, d.category
ORDER BY 销量杯数 DESC;

-- 【5】每日营收 + 累计营收（窗口函数）
WITH daily AS (
  SELECT DATE(o.created_at) AS dt, SUM(o.pay_amount) AS amt
  FROM orders o JOIN users u ON u.id = o.user_id
  WHERE o.status = 1 AND u.is_test = 0
  GROUP BY DATE(o.created_at)
)
SELECT dt, amt AS 当日营收, SUM(amt) OVER (ORDER BY dt) AS 累计营收
FROM daily;

-- 【6】每日营收与前一天差值（环比增量）
WITH daily AS (
  SELECT DATE(o.created_at) AS dt, SUM(o.pay_amount) AS amt
  FROM orders o JOIN users u ON u.id = o.user_id
  WHERE o.status = 1 AND u.is_test = 0
  GROUP BY DATE(o.created_at)
)
SELECT
  dt, amt,
  LAG(amt, 1, 0) OVER (ORDER BY dt) AS 上期营收,
  amt - LAG(amt, 1, 0) OVER (ORDER BY dt) AS 环比增减
FROM daily;

-- 【7】复购率（下过 >=2 笔有效订单的人 ÷ 总下单人数）
WITH user_cnt AS (
  SELECT o.user_id, COUNT(*) AS cnt
  FROM orders o JOIN users u ON u.id = o.user_id
  WHERE o.status = 1 AND u.is_test = 0
  GROUP BY o.user_id
)
SELECT
  COUNT(*) AS 总下单人数,
  SUM(CASE WHEN cnt >= 2 THEN 1 ELSE 0 END) AS 复购人数,
  ROUND(SUM(CASE WHEN cnt >= 2 THEN 1 ELSE 0 END) / COUNT(*) * 100, 2) AS 复购率百分比
FROM user_cnt;

-- 【8】退款率（按订单数）
SELECT
  COUNT(*) AS 非取消总订单,
  SUM(CASE WHEN o.status = 2 THEN 1 ELSE 0 END) AS 退款单数,
  ROUND(SUM(CASE WHEN o.status = 2 THEN 1 ELSE 0 END) / COUNT(*) * 100, 2) AS 退款率百分比
FROM orders o JOIN users u ON u.id = o.user_id
WHERE o.status IN (1, 2) AND u.is_test = 0;

-- 【9】每个用户的首单时间和首单金额（Top-1 窗口法）
WITH ranked AS (
  SELECT o.user_id, o.created_at, o.pay_amount,
         ROW_NUMBER() OVER (PARTITION BY o.user_id ORDER BY o.created_at ASC) AS rn
  FROM orders o JOIN users u ON u.id = o.user_id
  WHERE o.status = 1 AND u.is_test = 0
)
SELECT user_id, created_at AS 首单时间, pay_amount AS 首单金额
FROM ranked WHERE rn = 1;

-- 【10】每个饮品分类最贵的那一款（Top-N）
WITH r AS (
  SELECT category, name, price,
         DENSE_RANK() OVER (PARTITION BY category ORDER BY price DESC) AS rn
  FROM drinks
)
SELECT category, name, price FROM r WHERE rn = 1;

-- 【11】用户 RFM 简易分层（按消费总额打标签）
SELECT u.nickname, IFNULL(SUM(o.pay_amount), 0) AS 总消费,
  CASE
    WHEN IFNULL(SUM(o.pay_amount), 0) >= 50 THEN '高价值客户'
    WHEN IFNULL(SUM(o.pay_amount), 0) >= 20 THEN '潜力客户'
    ELSE '低频/未购客户'
  END AS 客户层级
FROM users u
LEFT JOIN orders o ON u.id = o.user_id AND o.status = 1
WHERE u.is_test = 0
GROUP BY u.id, u.nickname;

-- 【12】次日留存率 & 7日留存率（面试超高频！）
WITH cohort AS (
  SELECT id AS user_id, DATE(created_at) AS reg_date
  FROM users WHERE is_test = 0
)
SELECT
  COUNT(DISTINCT c.user_id) AS 注册总人数,
  COUNT(DISTINCT CASE WHEN DATEDIFF(l.login_date, c.reg_date) = 1 THEN c.user_id END) AS 次日留存人数,
  ROUND(COUNT(DISTINCT CASE WHEN DATEDIFF(l.login_date, c.reg_date) = 1 THEN c.user_id END)
        / COUNT(DISTINCT c.user_id) * 100, 2) AS 次日留存率,
  ROUND(COUNT(DISTINCT CASE WHEN DATEDIFF(l.login_date, c.reg_date) = 7 THEN c.user_id END)
        / COUNT(DISTINCT c.user_id) * 100, 2) AS 七日留存率
FROM cohort c
LEFT JOIN user_logins l ON c.user_id = l.user_id;

-- 【13】连续登录 >= 3 天的用户（经典“日期减去序号”法！）
WITH t AS (
  SELECT user_id, login_date,
         DATE_SUB(login_date, INTERVAL ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) DAY) AS grp
  FROM user_logins
)
SELECT user_id, MIN(login_date) AS 开始日期, MAX(login_date) AS 结束日期, COUNT(*) AS 连续天数
FROM t
GROUP BY user_id, grp
HAVING COUNT(*) >= 3;

-- 【14】找出相邻两笔订单间隔 <= 2 天的用户
WITH g AS (
  SELECT user_id, DATE(created_at) AS dt,
         LAG(DATE(created_at)) OVER (PARTITION BY user_id ORDER BY created_at) AS prev_dt
  FROM orders WHERE status = 1
)
SELECT DISTINCT user_id FROM g WHERE DATEDIFF(dt, prev_dt) <= 2;

-- 【15】销售额占总营收的百分比（窗口函数做分母！）
WITH d_amt AS (
  SELECT d.name, SUM(oi.unit_price * oi.qty) AS amt
  FROM order_items oi
  JOIN orders o ON o.id = oi.order_id AND o.status = 1
  JOIN users u ON u.id = o.user_id AND u.is_test = 0
  JOIN drinks d ON d.id = oi.drink_id
  GROUP BY d.id, d.name
)
SELECT name, amt,
       ROUND(amt / SUM(amt) OVER () * 100, 2) AS 占比百分比
FROM d_amt
ORDER BY amt DESC;

-- 【16】每笔订单买了几种不同饮品、一共几杯（连带率基础）
SELECT order_id, COUNT(DISTINCT drink_id) AS 饮品种类数, SUM(qty) AS 总杯数
FROM order_items
GROUP BY order_id;

-- 【17】同时买过“珍珠奶茶”和“杨枝甘露”的订单
SELECT oi.order_id
FROM order_items oi
JOIN drinks d ON d.id = oi.drink_id
WHERE d.name IN ('珍珠奶茶', '杨枝甘露')
GROUP BY oi.order_id
HAVING COUNT(DISTINCT d.name) = 2;

-- 【18】按周几统计订单量（发现周末还是工作日更忙）
SELECT DAYNAME(created_at) AS 星期, COUNT(*) AS 订单数
FROM orders WHERE status = 1
GROUP BY DAYNAME(created_at);

-- 【19】简易漏斗：注册人数 → 登录过 → 下过单 → 支付成功
SELECT '1_注册' AS 环节, COUNT(*) AS 人数 FROM users WHERE is_test = 0
UNION ALL
SELECT '2_登录过', COUNT(DISTINCT user_id) FROM user_logins l JOIN users u ON u.id = l.user_id WHERE u.is_test = 0
UNION ALL
SELECT '3_下过单', COUNT(DISTINCT user_id) FROM orders o JOIN users u ON u.id = o.user_id WHERE u.is_test = 0
UNION ALL
SELECT '4_已支付', COUNT(DISTINCT user_id) FROM orders o JOIN users u ON u.id = o.user_id WHERE u.is_test = 0 AND o.status = 1;

-- 【20】帕累托 / 累计占比（哪些头部饮品贡献了 80% 营收）
WITH s AS (
  SELECT d.name, SUM(oi.unit_price * oi.qty) AS amt
  FROM order_items oi
  JOIN orders o ON o.id = oi.order_id AND o.status = 1
  JOIN users u ON u.id = o.user_id AND u.is_test = 0
  JOIN drinks d ON d.id = oi.drink_id
  GROUP BY d.id, d.name
)
SELECT name, amt,
       ROUND(SUM(amt) OVER (ORDER BY amt DESC) / SUM(amt) OVER () * 100, 2) AS 累计营收占比
FROM s
ORDER BY amt DESC;
```

> **小练习 19**：理解第【13】题“连续登录”的巧思——为什么 `2026-12-01`、`12-02`、`12-03` 各自减去 `1, 2, 3` 天后，得到的结果完全一样？

<details>
<summary>点击查看参考答案</summary>

* `12-01` 减 1 天 = `11-30`
* `12-02` 减 2 天 = `11-30`
* `12-03` 减 3 天 = `11-30`
* 而中断后的 `12-05` 减 4 天 = `12-01`（不一样了！）
连续的日子**同步加 1、序号也同步加 1**，相减后得到的锚点日期完全相同，再按这个锚点 `GROUP BY` 计数就行了！这是面试高频神技！

</details>

---

### 第 20 课：常见红色报错码急救与排错心法 🆕

**本课目标**：看到红色英文报错不再慌张，学会 10 秒定位 90% 的新手常见错误，并学会高效查资料/向 AI 提问。

#### 1. 新手高频 10 大报错码急救表
| 报错码 | 常见英文关键词 | 大白话原因 | 立刻怎么修？ |
| :---: | :--- | :--- | :--- |
| **`1064`** | `syntax error near ...` | **语法写错了**（中文逗号、少括号、关键字拼错） | 盯紧 `near` **前面**那几个字！ |
| **`1045`** | `Access denied for user` | 账号或密码错了，或没允许该 IP 登录 | 核对密码和用户权限 |
| **`2003`** | `Can't connect to MySQL server` | 连不上服务（服务没开/端口错/防火墙拦了） | 先确认 MySQL 服务在运行、端口是不是 3306 |
| **`1054`** | `Unknown column` | 表里根本没这一列（拼写错或表别名错） | 用 `DESC 表名;` 核对列名 |
| **`1146`** | `Table doesn't exist` | 找不到这张表（或忘写 `USE 数据库名;`） | `SHOW TABLES;` 看当前在哪个库 |
| **`1062`** | `Duplicate entry` | **主键或唯一列重复**了 | 检查是否重复插入同一条 ID/手机号 |
| **`1055`** | `ONLY_FULL_GROUP_BY` | `GROUP BY` 后 `SELECT` 了没分组也没聚合的列 | 补进 `GROUP BY` 或套上 `MAX/ANY_VALUE` |
| **`1366`** | `Incorrect string/integer value` | 编码不兼容（如往 `utf8` 塞 emoji）或往数字列塞文字 | 检查编码是否 `utf8mb4`，核对数据类型 |
| **`1205`** | `Lock wait timeout exceeded` | 等锁等太久超时了（别的事务一直占着没提交） | 检查是不是开了事务忘了 `COMMIT`/`ROLLBACK` |
| **`1213`** | `Deadlock found` | **死锁**，MySQL 自动回滚了其中一个事务 | 代码里重试一次该事务；检查加锁顺序 |

#### 2. 高效排查 & 给 AI 提问的万能模板
千万别只发一句“我 SQL 报错了怎么办？”。把下面 4 要素一起发出来，问题一秒解决：
1. **你的 SQL 版本**（如 MySQL 8.4 LTS / 9.7 LTS）
2. **相关表的结构**（贴 `SHOW CREATE TABLE 表名;` 或列名）
3. **你运行的完整 SQL**
4. **完整的红色报错原文** + 你本来想查出什么

> **小练习 20**：报错 `Error 1064: You have an error in your SQL syntax near 'FROM drinks'`，问题通常在 `FROM drinks` 自己，还是它**前面的那一行**？

<details>
<summary>点击查看参考答案</summary>

十有八九在它**前面**！比如上一行末尾多了一个逗号（`SELECT name, price, FROM drinks;`）或者漏了右括号。

</details>

---

### 第 21 课：团队协作、Git 版本管理与 SQL 规范

**本课目标**：学会像正规工程师一样保存和管理 SQL 脚本，不让“改坏了找不回”的悲剧发生。

#### 1. Git 是什么？（代码的“时光机 / 游戏存档”）
* 团队开发时，不要存一堆 `统计报表_最终版_真的最终版2.sql`。
* 用 **Git** 把 `.sql` 文件存进仓库（如 GitHub / GitLab）：每次修改写一句说明（叫 Commit），谁改的、什么时候改的、改了哪一行，一清二楚，随时能回退！
* 最常用的 4 条命令：
  ```bash
  git status               # 看看哪些文件改过了
  git add report.sql       # 放进“待存档区”
  git commit -m "新增复购率SQL"  # 正式存档并写备注
  git push                 # 上传到团队云端仓库
  ```

#### 2. 团队管理表结构变更的小技巧
* 建表/改表的 SQL 统一按顺序编号保存：
  * `V001__init_tables.sql`
  * `V002__add_user_city.sql`
  * `V003__add_order_index.sql`
* 这样谁拿到项目，按编号顺序跑一遍，本地就能还原出一模一样的数据库（真实项目常用 Flyway / Liquibase 自动跑这些脚本）。

> **小练习 21**：同事把你上周写的 `复购率.sql` 改坏了，如果文件放在 Git 里，最方便的好处是什么？

<details>
<summary>点击查看参考答案</summary>

能**精确对比（diff）改了哪几行**，并且能**一键回退**到上周正常工作的历史存档。

</details>

---

### 第 22 课：刷题训练——6 大高频解题套路

**本课目标**：从“看答案懂”练到“自己闭眼写出来”，总结面试刷题的 6 大万金油模板。

#### 1. 去哪刷题？（按顺序来，别乱跳）
1. **LeetCode（力扣）《SQL 50 题》**：最适合建立手感，题目贴近真实业务。
2. **牛客网「SQL 篇」**：国内大厂校招/社招真题特别多，界面接地气。

#### 2. 6 大高频解题套路（以后看到题直接套）
| 题型特征 | 一眼想到的解法模板 |
| :--- | :--- |
| 找“从来没有过 XX 记录”的人 | **`LEFT JOIN ... WHERE 右表.id IS NULL`** |
| 找“每组前 N 名 / 最高 / 最新” | **窗口函数 `ROW_NUMBER`/`DENSE_RANK` + `PARTITION BY`** |
| 找“连续 N 天登录 / 连续出现” | **`DATE_SUB(日期, INTERVAL ROW_NUMBER() DAY)` 按结果分组** |
| 算“留存率 / 转化率 / 占比” | **`COUNT(DISTINCT CASE WHEN ... END) / COUNT(DISTINCT ...)`** |
| 对比“今天 vs 昨天 / 上一行” | **`LAG()` / `LEAD()`** 或自连接 |
| 查“第 N 高的值（可能空）” | **`ORDER BY ... DESC LIMIT 1 OFFSET N-1`** + `IFNULL(..., NULL)` |

> **小练习 22**：刷题卡住超过 20 分钟怎么办？

<details>
<summary>点击查看参考答案</summary>

果断看优秀题解，**合上答案用自己的话重敲一遍**，记下属于哪一种套路，3 天后再独立重做一次——效率比硬死磕高 5 倍！

</details>
