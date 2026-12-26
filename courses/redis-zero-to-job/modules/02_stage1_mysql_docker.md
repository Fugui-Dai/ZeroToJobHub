## 阶段 1：关系型数据库 MySQL 与 Docker（第 8～16 课）

> **阶段导读**：面试里 **MySQL 和 Redis 几乎永远是绑在一起考的**！先搞懂“后台大档案室”怎么建表、建索引、保事务、抗并发，后面学 Redis 缓存与一致性才会像开挂一样顺。第 16 课顺手装好 Docker，从此告别配环境地狱。

---

### 第 8 课：认识数据库与建第一张表

> **🎯 本课目标**：理解关系型数据库、库/表/行/列/主键/字段类型与约束，建出第一张生产级风格的 `users` 表。
> **⏱ 预计耗时**：30 分钟 ｜ **📍 阶段**：阶段 1 ｜ **🔑 核心词**：MySQL、表 Table、行/列、主键 Primary Key、非空 NOT NULL、唯一 UNIQUE

#### 1. 大白话引入

把 **MySQL** 想象成一座**规则极其严格的超级强化版 Excel 大楼**：
- **数据库（Database）** = 一个大文件夹（如 `shop_db`）；
- **表（Table）** = 里面的一张 Excel 表格（如 `users` 用户表、`orders` 订单表）；
- **列（Column/字段）** = 表头（姓名、手机号、余额）；
- **行（Row/记录）** = 一条具体数据（张三的那一行）；
- **主键（Primary Key）** = 每行独一无二的**身份证号**（不能为空、不能重复，一般用 `id`）。

为什么不用真的 Excel？因为 Excel 同时几千人修改会卡死崩溃、没法保证转账不断一半、存 1 亿行直接打不开——MySQL 专门解决这些问题！

#### 2. 核心知识拆解：常用字段类型（别乱选！）

| 场景 | 推荐类型 | 为什么 |
| :--- | :--- | :--- |
| 主键 ID | `BIGINT UNSIGNED` | 能存天文数字，防止几年后自增爆掉 |
| 短文字（昵称/手机号） | `VARCHAR(n)` | 按实际长度省空间 |
| **金额（绝对别用 `FLOAT/DOUBLE`！）** | **`DECIMAL(10, 2)`**（或用 `BIGINT` 存**分**） | 小数点浮点数 `0.1 + 0.2 = 0.30000000000000004`，会丢钱！ |
| 状态/枚举（0=禁用 1=正常） | `TINYINT` | 只占 1 字节，省空间 |
| 创建/更新时间 | `DATETIME` | 可读性好，范围大 |

**重要约束**：`NOT NULL`（必填）、`UNIQUE`（不能重复，如手机号）、`DEFAULT`（默认值）、`COMMENT`（写注释，善待未来的自己）。

#### 3. 动手敲一敲（先看 SQL，第 16 课用 Docker 跑 MySQL 后可直接执行）

```sql
-- 创建数据库（utf8mb4 才能完美存中文和 emoji 表情！）
CREATE DATABASE IF NOT EXISTS shop_db DEFAULT CHARACTER SET utf8mb4;
USE shop_db;

-- 创建用户表
CREATE TABLE users (
    id          BIGINT UNSIGNED AUTO_INCREMENT COMMENT '用户唯一ID（主键）',
    username    VARCHAR(50)     NOT NULL COMMENT '用户名',
    phone       VARCHAR(20)     NOT NULL COMMENT '手机号',
    password    VARCHAR(100)    NOT NULL COMMENT '加密后的密码（绝不存明文！）',
    balance     DECIMAL(10, 2)  NOT NULL DEFAULT 0.00 COMMENT '余额(元)',
    status      TINYINT         NOT NULL DEFAULT 1 COMMENT '状态: 1正常 0封禁',
    created_at  DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_phone (phone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';
```

#### 4. 新手最常踩的坑（⚠️ 红线提醒）

> **⚠️ 两个血泪坑**：① 字符集一定要用 **`utf8mb4`**，别用老的 `utf8`（MySQL 里的历史 `utf8` 只有 3 字节，存个 😀 表情就报错！）；② **钱永远别用 `FLOAT`/`DOUBLE`**，用 `DECIMAL` 或按“分”存整数。

#### 5. 验收练习与自测题

- **🧪 动手任务**：仿照上面 `users` 表，设计一张 `products`（商品表），要求包含 ID、商品名、价格（精确到分）、库存、状态、创建时间。
- **🎯 验收标准**：说得出主键 `PRIMARY KEY` 和唯一键 `UNIQUE KEY` 的区别。

<details>
<summary>点击查看自测题答案与解析</summary>

- **主键**：每张表只能有 **1 个**，且**不能为 NULL**，通常用来唯一标识并聚簇存储该行。
- **唯一键**：一张表可以有**多个**（如手机号、邮箱），防重复；允许出现 `NULL`（具体行为因数据库而异）。

</details>

---

### 第 9 课：SQL 增删改查与筛选排序分页

> **🎯 本课目标**：掌握日常开发 80% 的 SQL 语句：`INSERT / SELECT / UPDATE / DELETE`、`WHERE`、`ORDER BY`、`LIMIT`、`GROUP BY`。
> **⏱ 预计耗时**：35 分钟 ｜ **📍 阶段**：阶段 1 ｜ **🔑 核心词**：CRUD、WHERE、LIMIT、GROUP BY、聚合函数

#### 1. 大白话引入

**CRUD** 是后端开发最高频的四个词：Create（增）、Read（查）、Update（改）、Delete（删）。学会 SQL 的 CRUD，就等于学会了怎么对数据库大管家“点单干活”。

#### 2. 核心知识拆解 + 动手敲一敲

```sql
-- 1. C - 增 (INSERT)
INSERT INTO users (username, phone, password, balance)
VALUES ('张三', '13800001111', '$2a$10$hash...', 100.00),
       ('李四', '13800002222', '$2a$10$hash...', 250.50),
       ('王五', '13800003333', '$2a$10$hash...', 0.00);

-- 2. R - 查 (SELECT)：绝对别养成线上乱用 SELECT * 的习惯！按需取列！
SELECT id, username, balance
FROM users
WHERE status = 1 AND balance > 50
ORDER BY balance DESC
LIMIT 0, 10;   -- 第 1 页，每页 10 条（跳过 0 条，取 10 条）

-- 3. 统计分组 (GROUP BY + HAVING)
SELECT status, COUNT(*) AS user_cnt, SUM(balance) AS total_money
FROM users
GROUP BY status
HAVING user_cnt >= 1;

-- 4. U - 改 (UPDATE)  ⚠️ 千万确认有 WHERE！
UPDATE users SET balance = balance - 20.00 WHERE id = 1 AND balance >= 20.00;

-- 5. D - 删 (DELETE)  ⚠️ 业务里常用“逻辑删除”（改 status 或 deleted=1），不真删订单！
DELETE FROM users WHERE id = 3;
```

#### 3. 面试常见 SQL 执行顺序（和书写顺序不一样！）

你**写**的是：`SELECT ... FROM ... WHERE ... GROUP BY ... HAVING ... ORDER BY ... LIMIT ...`
MySQL **真正执行**的是：`FROM` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `ORDER BY` → `LIMIT`。
*(这就是为什么 `WHERE` 里不能用 `SELECT` 取的别名！)*

#### 4. 新手最常踩的坑（⚠️ 红线提醒）

> **⚠️ 删库跑路第一名**：敲 `UPDATE` 或 `DELETE` 忘加 `WHERE` → **全表数据一秒全改光/全删光！** 养成习惯：先用**相同的 `WHERE` 写一句 `SELECT`** 确认影响的是哪几行，再改成 `UPDATE/DELETE`！另外，`WHERE col = NULL` 查不到任何东西，判断空值必须用 **`IS NULL` / `IS NOT NULL`**。

#### 5. 验收练习与自测题

- **🧪 动手任务**：写出一条 SQL：查出 `status = 1` 且余额在 10 到 500 之间、按注册时间倒序排的第 2 页数据（每页 5 条）。
- **🎯 验收标准**：说明 `WHERE` 和 `HAVING` 的区别。

<details>
<summary>点击查看自测题答案与解析</summary>

1. **SQL**：`SELECT id, username, balance, created_at FROM users WHERE status = 1 AND balance BETWEEN 10 AND 500 ORDER BY created_at DESC LIMIT 5, 5;`
2. **`WHERE` vs `HAVING`**：`WHERE` 在分组**前**过滤原始行（不能用 `COUNT/SUM` 等聚合函数）；`HAVING` 在分组**后**过滤分组结果（能用聚合函数）。

</details>

---

### 第 10 课：多表关联与表结构设计

> **🎯 本课目标**：搞懂为什么要拆成多张表、一对一/一对多/多对多关系、`INNER JOIN` 与 `LEFT JOIN` 的区别。
> **⏱ 预计耗时**：35 分钟 ｜ **📍 阶段**：阶段 1 ｜ **🔑 核心词**：一对多、多对多、中间表、INNER JOIN、LEFT JOIN、范式/反范式

#### 1. 大白话引入

如果把“用户昵称、手机号、下单时间、商品名称、商品价格”全塞进一张大 Excel 表：张三买 100 次东西，他的手机号就重复存 100 遍；一旦他改个昵称，得改 100 行！
所以我们要把它们拆成几张各司其职的表，靠 **ID** 串起来：
- **一对多**：1 个用户 → 多张订单（在 `orders` 表里放一个 `user_id`）
- **多对多**：1 个商品可以打多个标签，1 个标签下有多个商品 → **中间加一张关联表 `product_tags(product_id, tag_id)`**

#### 2. 核心知识拆解：`LEFT JOIN` vs `INNER JOIN`

```diagram
INNER JOIN（交集）         LEFT JOIN（左表全要）
   [左表]∩[右表]             [左表]全部 + 匹配的[右表](没匹配填 NULL)
```

```sql
-- 订单表
CREATE TABLE orders (
    id         BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id    BIGINT UNSIGNED NOT NULL COMMENT '下单人ID',
    amount     DECIMAL(10, 2)  NOT NULL COMMENT '实付金额',
    status     TINYINT         NOT NULL DEFAULT 0 COMMENT '0待支付 1已支付 2已取消',
    created_at DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_user_id (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 查“所有用户及其订单”（哪怕某个用户还没下过单也要显示出来，用 LEFT JOIN）
SELECT u.id, u.username, o.id AS order_id, o.amount
FROM users u
LEFT JOIN orders o ON u.id = o.user_id;
```

#### 3. 范式与反范式（工作里的真实权衡）

- **范式设计**：尽量不冗余，改一处全生效（省空间、防不一致）。
- **适当反范式**：**订单表里必须冗余一份“下单时的商品单价和商品名”**！不能因为商家明天把牛奶从 10 块涨到 15 块，你去查去年的订单就变成 15 块了！这就是“快照思想”。

#### 4. 新手最常踩的坑（⚠️ 红线提醒）

> **⚠️ 生产禁忌**：大厂规范（如阿里手册）通常**禁止超过 3 张表的大 `JOIN`**，大表 `JOIN` 极耗内存和 CPU。常见替代方案：先查主表拿到 `user_id` 列表，再批量 `WHERE id IN (...)` 查用户表，在代码内存里拼装（或热门信息直接走 **Redis** 缓存！）。

#### 5. 验收练习与自测题

- **🧪 动手任务**：设计一个“博客文章 + 标签”的表结构（提示：多对多需要几张表？）。
- **🎯 验收标准**：能说清为什么电商订单表里要冗余保存下单时的商品价格。

<details>
<summary>点击查看自测题答案与解析</summary>

1. **表结构**：3 张表——`articles`（文章表）、`tags`（标签表）、`article_tags(article_id, tag_id)`（中间关联表）。
2. **冗余原因**：商品价格会随时间变动，订单记录的是**交易那一刻的历史事实**，必须独立保存快照。

</details>

---

### 第 11 课：索引与 B+ 树直觉

> **🎯 本课目标**：彻底看懂数据库提速第一神器——**索引**，理解 B+ 树、聚簇/二级索引与回表、最左前缀原则、常见索引失效、`EXPLAIN` 读法。
> **⏱ 预计耗时**：50 分钟 ｜ **📍 阶段**：阶段 1 ｜ **🔑 核心词**：索引、B+树、聚簇索引、回表、覆盖索引、最左前缀、EXPLAIN

#### 1. 大白话引入

想象一本 **1000 页没有目录的字典**，让你找“瑞”字，你只能从第 1 页一页页翻（**全表扫描**，慢到哭！）。
如果书前面有**按拼音排好的目录**（**索引**），你 3 秒钟翻过去！

MySQL InnoDB 的“目录”不是普通列表，而是一种**矮胖的多层目录树**，叫 **B+ 树**：
- 每个节点能装几百上千个索引项（一页 **16KB**），所以 **3 层 B+ 树就能装下约 2000 万行数据！**
- 也就是说：查 2000 万条数据，**最多只需要读 3 次硬盘**，快得离谱！
- 并且所有真正的数据都排在最底层的**叶子节点**上，叶子之间用**双向链表**串起来，所以查范围（`BETWEEN` / `>` / `<`）顺着链表一拉就行！

```diagram
         [根节点: 100 | 500]                  ← 第1层 (常驻内存)
        /         |          \
   [1..99]   [100..499]   [500..999]          ← 第2层
     │           │            │
[行1]⇄[行2]⇄ ... [行100]⇄ ... [行999]         ← 第3层叶子节点(双向链表串起)
```

#### 2. 核心知识拆解（面试必考四大概念）

1. **聚簇索引（主键索引）**：叶子节点直接装着**整行完整数据**。每张表只有 1 棵。
2. **二级索引（普通索引）**：叶子节点只装“**索引字段 + 主键 ID**”。查别的列时，需要拿着主键 ID 再去主键那棵树里找一次完整行——这叫 **回表**！
3. **覆盖索引**：如果 `SELECT` 的列全在二级索引里就能拿到（不用回表），快上加倍！
4. **联合索引与最左前缀原则**：假设建了联合索引 `(a, b, c)`，就像电话本“**先按姓排 → 同姓按名排 → 同名按生日排**”：
   - `WHERE a = 1` → ✅ 走索引
   - `WHERE a = 1 AND b = 2` → ✅ 走索引
   - `WHERE a = 1 AND b = 2 AND c = 3` → ✅ 走索引
   - `WHERE b = 2`（跳过了最左边的 `a`！）→ ❌ **用不上！**（就像不知道姓，直接翻“名”翻不到）
   - `WHERE a = 1 AND c = 3` → ⚠️ 只用得上 `a`，跳过了 `b`
   - `WHERE a = 1 AND b > 2 AND c = 3` → ⚠️ 范围查询右侧的 `c` 通常失效

#### 3. 常见索引失效黑名单（背熟它！）

| 错误写法 | 为什么失效 | 怎么改 |
| :--- | :--- | :--- |
| `WHERE LEFT(phone, 3) = '138'` | 在索引列上套函数/做计算（`id + 1 = 5` 同理） | 改成 `phone LIKE '138%'` |
| `WHERE name LIKE '%张三'` | 左边模糊 `%` 开头，不知道从哪翻 | 改右模糊 `LIKE '张三%'` 或上 **ES** |
| `WHERE phone = 13800001111` | `phone` 是字符串却没加引号，触发**隐式类型转换** | 加引号 `'13800001111'` |
| `WHERE a = 1 OR b = 2`（`b` 没索引） | `b` 还得全表扫，干脆一起扫 | 给 `b` 建索引或改 `UNION` |

#### 4. 动手敲一敲：用 `EXPLAIN` 照妖镜

```sql
-- 在任意 SELECT 前面加个 EXPLAIN，不真查数据，只看执行计划！
EXPLAIN SELECT id, username FROM users WHERE phone = '13800001111';
```
重点盯这 4 列：
- **`type`**（从好到坏）：`const`（主键/唯一键查1行） > `ref`（普通索引） > `range`（范围） > `index`（扫整棵索引树） > **`ALL`（全表扫描，报警！）**
- **`key`**：实际用了哪个索引（如果是 `NULL` 说明没走索引！）
- **`rows`**：估算要扫描多少行（越小越好）
- **`Extra`**：出现 `Using index`（覆盖索引，赞！）；出现 `Using filesort` 或 `Using temporary`（要注意优化！）

#### 5. 新手最常踩的坑（⚠️ 红线提醒）

> **⚠️ 索引不是越多越好！** 每多建一个索引，就像多维护一本新目录——查询是快了，但每次 `INSERT/UPDATE/DELETE` 都要同步修改所有目录，写操作变慢且占硬盘。一般单表索引控制在 **5 个以内**。

#### 6. 验收练习与自测题

- **🎯 验收标准**：说出“为什么 MySQL 选用 B+ 树而不是二叉树 / 红黑树 / 哈希表？”。

<details>
<summary>点击查看自测题答案与解析</summary>

- **比红黑树/AVL树矮得多**：红黑树每个节点只分 2 叉，2000 万数据要 20 多层（20 多次硬盘 IO）；B+ 树每个节点上千叉，只需 **3 层**！
- **比哈希表强在范围查询与排序**：哈希表只能等值查（`=`），没法高效做 `>`、`<`、`BETWEEN`、`ORDER BY`；B+ 树叶子用双向链表串着，范围查询极快！
- **比 B 树强在非叶子节点不存数据**：同样 16KB 一页能塞更多索引键，树更矮胖、更省内存。

</details>

---

### 第 12 课：事务、隔离级别与锁

> **🎯 本课目标**：理解转账怎么保证不出事故（ACID）、并发事务的 3 个坑、4 种隔离级别和常见锁，彻底打牢后端安全底盘。
> **⏱ 预计耗时**：45 分钟 ｜ **📍 阶段**：阶段 1 ｜ **🔑 核心词**：事务 Transaction、ACID、脏读/不可重复读/幻读、RR/RC、行锁/间隙锁

#### 1. 大白话引入

A 给 B 转账 100 块，需要两步：① A 余额 `-100`；② B 余额 `+100`。
假如执行完第 1 步，机房突然停电了——**钱凭空蒸发了！**
**事务** 就是把这两步打包成一个“要么全成功（`COMMIT`）、要么全撤回（`ROLLBACK`）”的不可分割整体！

#### 2. 核心知识拆解

##### 2.1 ACID 四大特性（用转账背下来）

| 字母 | 中文名 | 大白话 |
| :--- | :--- | :--- |
| **A** | 原子性 Atomicity | 扣钱和加钱绑定在一起，不会只成一半（靠 `undo log`） |
| **C** | 一致性 Consistency | 转账前后总钱数守恒（A+B 不变），是最终目的 |
| **I** | 隔离性 Isolation | 同时有很多人转账，互不干扰（靠 **锁 + MVCC**） |
| **D** | 持久性 Durability | 一旦提示“转账成功”，断电也不会丢（靠 `redo log`） |

##### 2.2 并发下的 3 个麻烦 & 4 种隔离级别

- **脏读**：我读到了你**还没提交**的数据，结果你回滚了，我读了个寂寞。
- **不可重复读**：我同一个事务里读了两次同一行，中间你把金额改了并提交，我前后看到**数字不一样**。
- **幻读**：我第一次查“有 5 个订单”，中间你新插入 1 个并提交，我再查变成 **6 个订单**（像出现幻觉）。

| 隔离级别 | 脏读 | 不可重复读 | 幻读 | 备注 |
| :--- | :---: | :---: | :---: | :--- |
| 读未提交（RU） | ❌ 会 | ❌ 会 | ❌ 会 | 几乎没人用 |
| **读已提交（RC）** | ✅ 避免 | ❌ 会 | ❌ 会 | Oracle/PG 默认，互联网也常用 |
| **可重复读（RR）** | ✅ 避免 | ✅ 避免 | 大部分避免 | **MySQL InnoDB 默认级别** |
| 串行化（Serializable） | ✅ 避免 | ✅ 避免 | ✅ 避免 | 全排队，并发性能太差 |

##### 2.3 MySQL 常见锁直觉

- **共享锁（S 锁 / 读锁）**：大家都来看书可以，但谁也别撕页。
- **排他锁（X 锁 / 写锁）**：我在改这一行，别人别同时改！
- **行锁 vs 表锁**：InnoDB **只在命中索引时才精准锁住那几行**；如果你 `UPDATE` 条件没走索引，可能瞬间退化升级成**锁住整张表**（业务直接卡爆！）。
- **间隙锁（Gap Lock） / 临键锁（Next-Key Lock）**：RR 级别下，为了防止别人在范围里偷偷插新行（幻读），MySQL 连“记录之间的空隙”也一起锁住！

#### 3. 动手敲一敲（体验一次事务提交与回滚）

```sql
START TRANSACTION;  -- 开启事务

UPDATE users SET balance = balance - 50 WHERE id = 1 AND balance >= 50;
UPDATE users SET balance = balance + 50 WHERE id = 2;

-- 突然后悔了/第二步失败了：撤销刚才全部操作！
ROLLBACK;

-- 如果一切确认无误：正式落盘保存！
-- COMMIT;
```

#### 4. 新手最常踩的坑（⚠️ 红线提醒）

> **⚠️ 两个高频线上事故**：
> 1. **在事务里调慢的外部接口/发短信**：一直占着数据库连接和行锁不放，瞬间拖垮整个数据库！原则：**尽量让事务短小精悍**，只包 SQL 操作。
> 2. **死锁（Deadlock）**：事务 1 锁了 A 行等 B 行，事务 2 锁了 B 行等 A 行，俩人互相死等！防法：永远**按固定顺序更新多行**（如先按 `id` 排序再锁）。

#### 5. 验收练习与自测题

- **🎯 验收标准**：用大白话分清“不可重复读”和“幻读”。

<details>
<summary>点击查看自测题答案与解析</summary>

- **不可重复读**：侧重**同一行被 `UPDATE` 修改**（值变了）。
- **幻读**：侧重**按条件查出的行数变多了/变少了**（被 `INSERT` 或 `DELETE`）。

</details>

---

### 第 13 课：MVCC 多版本并发控制

> **🎯 本课目标**：看懂 MySQL 如何在**不加锁**的情况下实现“你改你的、我读我的”互不阻塞——这是中高级面试最爱考的原理之一。
> **⏱ 预计耗时**：30 分钟 ｜ **📍 阶段**：阶段 1 ｜ **🔑 核心词**：MVCC、隐藏列 trx_id/roll_pointer、ReadView、快照读 vs 当前读

#### 1. 大白话引入

假设你在读一本账本的某一行余额 `100`，同一瞬间会计要把这行改成 `200`。如果每次都要加锁互相等待，整个系统就慢透了。
**MVCC（多版本并发控制）**的聪明办法就像 **Git 存档**：每次修改不直接把旧纸撕碎，而是在旁边记一串**历史版本链**，再给每个来读的人发一张**“拍照时间表”（ReadView）**——“你来得早，就只看你拍照之前已提交的旧版本；新改的别看！”

#### 2. 核心知识拆解（3 个核心零件）

1. **每行自带的隐藏列**：
   - `DB_TRX_ID`：最后一次改这行的**事务 ID**（递增编号）；
   - `DB_ROLL_PTR`：一个指针，指向 **`undo log` 里的上一个历史版本**（串成一条版本链！）。
2. **`undo log` 版本链**：`当前行(余额200, trx=20) → 旧版(余额100, trx=10) → 更旧版(余额50, trx=5)`。
3. **ReadView（读视图）**：事务读数据时拍张快照，记下“当前正在活跃、还没提交的事务 ID 列表”和最小/最大 ID。沿版本链一条条往下找，**找到第一个“对你可见（已提交且在你之前）”的版本**！

- **RC vs RR 的核心区别（一句话秒懂面试题！）**：
  - **RC（读已提交）**：**每次 `SELECT` 都重新拍一张新的 ReadView** → 别人刚提交的修改，你下一句就能看见（所以不可重复读）。
  - **RR（可重复读）**：**整个事务只在第一次 `SELECT` 时拍一张 ReadView**，后面一直复用它 → 看到的永远是同一个时间点的世界！
- **快照读 vs 当前读**：普通 `SELECT` 走 MVCC（**快照读**，不加锁）；`SELECT ... FOR UPDATE`、`UPDATE`、`DELETE` 必须读最新真实数据并加锁（**当前读**）。

#### 3. 验收练习与自测题

- **🎯 验收标准**：脱稿说出 RC 和 RR 在 MVCC 层面最本质的那一句区别。

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：**生成 ReadView 的时机不同！** RC 每次普通查询都新建 ReadView；RR 只在事务首次普通查询时生成一次并全程复用。

</details>

---

### 第 14 课：MySQL 三大日志（redo / undo / binlog）

> **🎯 本课目标**：分清 `redo log`、`undo log`、`binlog` 各自干嘛、为什么缺一不可，以及两阶段提交如何保证崩溃不乱账（**后面学 Redis + MySQL Canal 同步全靠 `binlog`！**）。
> **⏱ 预计耗时**：35 分钟 ｜ **📍 阶段**：阶段 1 ｜ **🔑 核心词**：redo log、undo log、binlog、WAL、两阶段提交

#### 1. 大白话引入

开一家店，光靠脑子记账肯定乱，数据库每天偷偷维护 **3 本账本**：

| 日志名 | 归谁管 | 记的是什么 | 大白话作用 |
| :--- | :--- | :--- | :--- |
| **`redo log`**（重做日志） | InnoDB 引擎 | **物理日志**（“第 5 页偏移量 20 改成 99”） | **防崩溃丢数据（保持久性 D）**！先写小本子再慢慢改大表（WAL 技术） |
| **`undo log`**（回滚日志） | InnoDB 引擎 | **反向逻辑**（“刚才把 100 改成 200，撤回就改回 100”） | **保原子性 A**（`ROLLBACK` 撤销） + 支撑 **MVCC 历史版本链** |
| **`binlog`**（归档日志） | MySQL Server 层 | **逻辑日志**（“某表某行改成了啥”） | **主从复制、数据备份恢复、Canal 同步给 Redis/ES！** |

> **💡 为什么写 `redo log` 比直接改数据表快得多？** 直接改硬盘上的表是**随机写**（磁头到处乱跳，慢！）；先追加写到 `redo log` 是**顺序写**（一口气往末尾写，快几十倍！），等空闲时再刷进表文件——这就是 **WAL（Write-Ahead Logging，预写日志）**！ *(注意：第 41 课你会发现 Redis 的 AOF 也是完全一样的思想！)*

#### 2. 什么是“两阶段提交（2PC）”？

为了防止 `redo log` 和 `binlog` 一份写成功了、另一份没写成功（导致主库和从库数据对不上！），MySQL 把提交拆成两步：
1. 写入 `redo log`，状态标为 **`prepare`**（准备好啦）；
2. 写入 `binlog` 并刷盘；
3. 把 `redo log` 改为 **`commit`**（正式完成！）。

哪怕中间任意一刻断电重启：系统只要看 **`binlog` 写完整没有**——写完整了就补提交，没写完整就靠 `undo log` 回滚。两本账永远一致！

#### 3. 验收练习与自测题

- **🎯 验收标准**：说明为什么不能只留 `binlog` 不要 `redo log`。

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：① `binlog` 是 Server 层的逻辑日志，**没有 Crash-Safe（崩溃自动恢复）能力**，InnoDB 不知道断电前哪几页数据已刷盘、哪几页没刷盘；② `redo log` 是循环写、固定大小的物理日志，专门精准恢复内存里丢失的脏页。

</details>

---

### 第 15 课：慢查询排查、深分页优化与分库分表概念

> **🎯 本课目标**：掌握数据库上线后的性能优化三板斧——抓慢 SQL、优化 `LIMIT 1000000, 10` 深分页、知道数据多到爆炸时分库分表的思路。
> **⏱ 预计耗时**：30 分钟 ｜ **📍 阶段**：阶段 1 ｜ **🔑 核心词**：慢查询日志、深分页、延迟关联、游标分页、分库分表

#### 1. 核心知识拆解

##### 1.1 怎么揪出拖后腿的 SQL？

在 MySQL 配置里打开**慢查询日志（`slow_query_log = ON`）**，设阈值 `long_query_time = 1`（超过 1 秒的 SQL 自动记小本本），再拿出来用 **`EXPLAIN`** 看是不是没走索引！

##### 1.2 经典难题：`LIMIT 1000000, 10` 为什么慢到怀疑人生？

MySQL 执行这句时，要老老实实查出并**回表读取前 1,000,010 行完整数据**，然后把前 100 万行全扔掉，只留最后 10 行！
**两大解法**：
1. **游标/书签分页（App 下拉刷新的标配，最快！）**：记住上一页最后一条的 `id`，下一页直接写：
   ```sql
   SELECT id, title, created_at FROM articles
   WHERE id > 1000000 ORDER BY id ASC LIMIT 10;  -- 直接走主键树秒跳！
   ```
2. **延迟关联（必须跳页码时用）**：先用覆盖索引快速定位 10 个主键 ID，再关联回表拿完整列：
   ```sql
   SELECT a.* FROM articles a
   INNER JOIN (
       SELECT id FROM articles ORDER BY id ASC LIMIT 1000000, 10
   ) t ON a.id = t.id;
   ```

##### 1.3 分库分表概念（面试能说清思路就够！）

当单表超过 **500 万～2000 万行**（或硬盘/写入扛不住）时：
1. **先加 Redis 缓存、读写分离（一主多从）、冷热数据归档**——千万别一上来就分库分表！
2. 真扛不住了再拆：
   - **垂直拆分**：把大表里的冷字段/大文本拆到扩展表，或按业务拆成“用户库、订单库”。
   - **水平拆分**：把同一张 1 亿行的 `orders` 表按 `user_id` 取模或时间拆成 `orders_0 ~ orders_15`（需注意跨分片查询、分布式 ID 雪花算法等难题）。

#### 2. 验收练习与自测题

- **🎯 验收标准**：说出“如果用户表有 100 万行，你按什么顺序做性能优化？”。

<details>
<summary>点击查看自测题答案与解析</summary>

- **推荐顺序**：① SQL 与索引优化（`EXPLAIN`） → ② **接入 Redis 缓存** → ③ MySQL 读写分离（主写从读） → ④ 冷热数据归档/清理历史数据 → ⑤ 最后迫不得已才上分库分表。

</details>

---

### 第 16 课：Docker 与 Docker Compose（环境救星）

> **🎯 本课目标**：彻底告别“装个 MySQL / Redis 折腾一整天还报错”！学会用 Docker 一键拉起并销毁任何软件。
> **⏱ 预计耗时**：45 分钟 ｜ **📍 阶段**：阶段 1 ｜ **🔑 核心词**：Docker、镜像 Image、容器 Container、端口映射、数据卷 Volume、docker-compose

#### 1. 大白话引入

你以前装软件，经常遇到：“网上教程说能跑，但我电脑装了报错、版本冲突、卸也卸不干净！”
**Docker** 就像**海运标准集装箱**：把软件本身 + 它需要的操作系统精简环境 + 依赖库全部打包封在一个盒子里：
- **镜像（Image）**：**集装箱的设计图纸/安装包**（只读，拉一次永久复用）。
- **容器（Container）**：按图纸**造出来正在运行的盒子**。可以一键启动、停止、删掉重开，丝毫不污染你自己的电脑！
- **数据卷（Volume）**：给盒子开个门连到你电脑硬盘上，这样**容器删掉了，MySQL 和 Redis 里的数据不会跟着没！**
- **Docker Compose**：一张“**一键编排菜单**” (`docker-compose.yml`)——敲一句 `docker compose up -d`，同时启动 MySQL + Redis + Nginx + 你的后端！

#### 2. 动手敲一敲（装好 Docker 并一键起 MySQL + Redis！）

1. **按你的电脑系统安装 Docker（三平台任选其一）**：
   - **Windows**：安装 **Docker Desktop for Windows**（勾选 **WSL2** 后端，记得在 BIOS 开启虚拟化；也可直接命令行 `winget install Docker.DockerDesktop`）；
   - **macOS**：安装 **Docker Desktop for Mac**（⚠️ 看清芯片选 **Apple Silicon [M1–M4]** 还是 **Intel**！也可 `brew install --cask docker`，或用更轻快省电的 **OrbStack**）；
   - **Linux（Ubuntu / Debian）**：推荐官方脚本一键装，再把当前用户加进 `docker` 组免每次敲 `sudo`：
     ```bash
     # 【Linux】安装 Docker Engine + Compose 插件
     curl -fsSL https://get.docker.com | sh
     sudo usermod -aG docker $USER && newgrp docker
     ```
2. 在电脑建个目录 `backend-env`，放一个 `docker-compose.yml`（先收藏，后面阶段 3 和综合项目天天用！*以下命令在 Windows PowerShell / macOS / Linux 三平台通用！*）：

```yaml
services:
  mysql:
    image: mysql:8.4          # MySQL 8.0 已于 2026.4 EOL，新项目推荐 8.4 LTS 或 9.7 LTS
    container_name: learn-mysql
    restart: unless-stopped
    environment:
      MYSQL_ROOT_PASSWORD: "Learn@2026!"
      MYSQL_DATABASE: "shop_db"
      TZ: "Asia/Shanghai"
    ports:
      - "3306:3306"          # 宿主机端口:容器内端口
    volumes:
      - mysql_data:/var/lib/mysql
    command: --character-set-server=utf8mb4 --collation-server=utf8mb4_unicode_ci

  redis:
    image: redis:8-alpine     # Redis 8.x 最新稳定线（2026.12 已至 8.12），向后兼容 7.x 全部命令
    container_name: learn-redis
    restart: unless-stopped
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    command: redis-server --requirepass "Redis@2026!" --appendonly yes

volumes:
  mysql_data:
  redis_data:
```

```bash
# 1. 后台一键启动全部服务
docker compose up -d

# 2. 查看是不是都 Up 了
docker compose ps

# 3. 钻进 MySQL 容器里敲 SQL！（输密码 Learn@2026!）
docker exec -it learn-mysql mysql -uroot -p

# 4. 钻进 Redis 容器里打个招呼！
docker exec -it learn-redis redis-cli -a "Redis@2026!" ping
# 预期输出：PONG

# 5. 查看容器日志（排错必备）
docker logs -f learn-redis

# 6. 下课停止（数据保留！千万别乱加 -v 否则会删数据卷）
docker compose stop
```

#### 3. 新手最常踩的坑（⚠️ 红线提醒）

> **⚠️ 两个大坑**：① `docker compose down -v` 中的 **`-v` 会直接删掉数据库数据卷**，小心手滑！② 端口冲突（比如报错 `port is already allocated`），说明你本机已经装了另一个 MySQL/Redis 占着 3306/6379，把左侧改成 `"3307:3306"` 或停掉本机旧服务即可。

#### 4. 验收练习与自测题

- **🧪 动手任务**：用上面的 `docker-compose.yml` 成功拉起 MySQL 8.4 LTS 和 Redis 8，进入 MySQL 执行第 8 课的 `CREATE TABLE users` 语句，并确认 Redis 回复了 `PONG`。
- **🎯 验收标准**：用大白话讲清“镜像”和“容器”的关系。

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：镜像像**做月饼的模具（只读图纸）**，容器像**压出来的具体月饼（运行实例）**。一个镜像可以同时开出好几个容器；数据要挂 **Volume** 才能在删掉容器后依然保留。

</details>
