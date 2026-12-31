# 业务后端核心实战：支付对账 / 异步任务 / Webhook / 导入导出 / 时区与多租户


> *合规提示：涉及真实资金的系统严禁跳过**服务端金额复算、回调签名验真、沙箱联调与每日对账**；前端传入的价格、折扣与“支付成功”状态一律不可信。支付平台 SDK、API 版本与加密细节变化频繁，接入时请以官方最新文档为准。*

> **前置知识与本课定位**：请先掌握任意一门后端语言、SQL 与 [《认证授权》](../auth-security-iam-course/服务端认证授权与身份安全_Session_JWT_OAuth21_OIDC_RBAC教程.html)。本课聚焦真实业务上线必踩的高代价工程模式：资金精度、状态机、防超卖、异步重试、Webhook、大导出、深分页、软删除、时区与多租户隔离。

> **主流开发工具与工程环境**：代码与 SQL 迁移编写使用 **VS Code（REST Client / SQLTools / Docker / Git 扩展）** 或 **JetBrains 系列（IntelliJ IDEA / GoLand / DataGrip）**，不用系统记事本。联调与调度配合 **Stripe CLI / 微信支付沙箱**、**Temporal / BullMQ / XXL-JOB** 与 **dbmate / Flyway**。

## 阶段一：资金、订单状态机与防超卖（第 1–6 课）

### 核心业务工程术语与类比速查

| 术语 | 大白话定义与类比 | 核心防线 |
| :--- | :--- | :--- |
| **最小货币单位** | 不存 `19.90 元`，直接存整数 `1990 分`，规避二进制浮点误差 | `BIGINT` + `currency` 字段 |
| **CAS 乐观锁** | 改状态时附带“必须还是上一个状态”条件，防止乱序覆盖 | `WHERE order_no=? AND status='PENDING_PAY'` |
| **双录不可变流水** | 类似银行纸质存折，只准追加新行、不准擦改旧记录 | `ledger_entries`（禁 `UPDATE / DELETE`） |
| **死信队列（DLQ）** | 重试耗尽仍失败的消息转入“异常隔离筐”，告警后人工排查重放 | 独立队列 + 监控 + 重放脚本 |
| **防腐层（Adapter）** | 把微信/Stripe 等第三方私有字段包在独立模块内，防止污染核心订单代码 | 统一内部领域接口 |
| **键集游标分页** | 记住上一页末条的 `(created_at, id)` 书签向后翻，拒绝深度 `OFFSET` | 联合索引范围扫描 |

### 第 1 课 `【核心必学】` 金钱存储铁律：禁用 `float / double` 算钱
#### 核心内容

**一句话：金钱存储铁律：禁用 float / double 算钱。**

IEEE-754 二进制浮点无法精确表示十进制小数 `0.1` 与 `0.2`，计算 `0.1 + 0.2` 得到 `0.30000000000000004`。累加一万笔退款与分摊后，财务对账必然出现分角差额。

- **正道 2 选 1**：
  1. **最小货币单位整数 `BIGINT`**（如人民币/美元存“分”，`¥19.90 → 1990`）。
  2. **定点数 `DECIMAL(18, 4)`**（适用于单价精确到厘或汇率折算场景）。
- **多币种防坑**：与金额成对存储 ISO-4217 **`currency`** 字段。日元 `JPY` 与韩元 `KRW` 为零小数位币种（无“分”），展示与换算时若盲目统一 `÷ 100` 会直接将价格缩水 100 倍。

**多币种最小货币单位对照表（ISO-4217）**：

| 币种代码 | 小数位 | `1.00` 等价最小整数 | 展示换算 |
| :--- | :--- | :--- | :--- |
| `CNY` / `USD` / `EUR` | `2` | `100`（分 / cent） | `minor / 100` |
| `JPY` / `KRW` | **`0`** | **`1`**（无小数位） | `minor / 1` |
| `KWD` / `BHD` | **`3`** | **`1000`** | `minor / 1000` |

**优惠券分摊防丢分算法（最大余数/末尾兜底法 — Python）**：

```python
def split_discount_cents(items_cents: list[int], total_discount: int) -> list[int]:
    """按商品金额比例分摊优惠，保证 sum(shares) == total_discount，不凭空多/少 1 分。"""
    subtotal = sum(items_cents)
    if subtotal <= 0 or total_discount <= 0:
        return [0] * len(items_cents)
    total_discount = min(total_discount, subtotal)
    shares = [amt * total_discount // subtotal for amt in items_cents]
    remainder = total_discount - sum(shares)
    order = sorted(
        range(len(items_cents)),
        key=lambda i: (items_cents[i] * total_discount) % subtotal,
        reverse=True,
    )
    for idx in order[:remainder]:
        shares[idx] += 1
    assert sum(shares) == total_discount
    return shares

# 示例：3 件同价 1000 分商品平摊 100 分券 -> [34, 33, 33]，总和严格等于 100
print(split_discount_cents([1000, 1000, 1000], 100))
```

#### 业务后端典型分层架构与工程目录

```text
客户端 ──► API 网关 / Nginx ──► Controller (鉴权 / 参数校验 / 幂等键提取)
                                        │
                                        ▼
                                   Service (状态机 / 事务 / 金额复算 / 补偿)
                                    ├──► Repository / DB (强一致主数据 · 不可变流水)
                                    ├──► Redis ( Lua 预扣 / 分布式锁 / 限流 / 缓存 )
                                    └──► MQ / Async Worker (通知 / 对账 / 大导入导出)
```

标准目录骨架：`api/`（接口层）、`service/`（业务编排与状态机）、`domain/`（实体与枚举）、`infra/`（DB / MQ / 三方支付 Adapter）、`jobs/`（定时查单补偿与对账任务）。
### 第 2 课 `【核心必学】` 订单状态机设计（杜绝已取消订单变已支付）

> **大白话理解**：订单状态机就是**严格的单行道**——只允许“待支付 → 已支付 → 已发货 → 已完成”，数据库更新语句必须带 `WHERE status = 'PENDING_PAY'` 条件，杜绝回调延迟把已取消订单改回已支付。

```text
               ┌────────(超时关单 / 用户取消)────────► CLOSED
               │                                        ▲
  PENDING_PAY ─┴─(验签 + 核金额 + CAS 成功)──► PAID ──► SHIPPED ──► COMPLETED
                                                │
                                                └──(全额/部分退款)──► REFUNDED
```

**错误写法 vs 正确写法（状态流转 SQL）**：

```sql
-- ❌ 错误：无前置状态条件，延迟到达的旧支付回调会把 CLOSED / REFUNDED 强行改回 PAID！
UPDATE orders SET status = 'PAID', paid_at = NOW() WHERE order_no = $1;

-- ✅ 正确：前置状态 CAS 乐观锁 + 检查受影响行数
UPDATE orders
SET status = 'PAID', paid_at = NOW(), version = version + 1
WHERE order_no = $1
  AND tenant_id = $2
  AND status = 'PENDING_PAY';
-- 若 affected_rows == 1：继续同一事务写流水并触发发货/权益发放
-- 若 affected_rows == 0：回查当前状态
--   - 若已是 PAID：视为幂等重复回调，返回 200 OK
--   - 若是 CLOSED / REFUNDED：异常订单，立即告警并触发原路自动退款人工复核流程！
```

### 第 3 课 `【核心必学】` 防止库存超卖与“下单扣还是支付扣”

并发 100 人抢购 10 件库存时，“先 `SELECT stock` 判断 > 0 再 `UPDATE stock = stock - 1`”因读写分离的竞态窗口必然超卖。

- **方案 A（下单预占 + 超时释放，电商通用）**：依赖数据库行锁原子扣减并检查 `affected_rows == 1`：
  ```sql
  UPDATE skus
  SET stock = stock - $1, updated_at = NOW()
  WHERE id = $2 AND tenant_id = $3 AND stock >= $1;
  ```
  未在规定时间（如 15 分钟）内支付的订单自动关单并回补库存。
- **方案 B（超高热点秒杀）**：Redis Lua 脚本原子预扣库存 + 发送 MQ 异步建单 + 数据库最终唯一约束兜底（详见 [《分布式系统深入》](../distributed-systems-consensus-course/分布式系统深入_CAP_Raft_分布式锁_事务_幂等与容错教程.html)），避免单行锁击垮 MySQL/PG。
- **取舍**：拍下减库存保证“付款即有货”体验稳；付款减库存防止恶意占坑但需接受极小概率付款后缺货退款。

**高并发秒杀 Redis Lua 原子预扣脚本（防超卖 + 防单人重复抢）**：

```lua
-- KEYS[1]: sku:stock:{sku_id}   KEYS[2]: sku:buyers:{sku_id}
-- ARGV[1]: user_id              ARGV[2]: buy_count
if redis.call('SISMEMBER', KEYS[2], ARGV[1]) == 1 then
    return -1  -- 同一用户已抢过，防黄牛重复下单
end
local stock = tonumber(redis.call('GET', KEYS[1]) or '-1')
local qty = tonumber(ARGV[2])
if stock < qty then
    return 0   -- 库存不足
end
redis.call('DECRBY', KEYS[1], qty)
redis.call('SADD', KEYS[2], ARGV[1])
return 1       -- 预扣成功，后续投递 MQ 异步落库建单
```

**三种防超卖方案对照表**：

| 方案 | 并发承压 | 复杂度 | 适用场景 |
| :--- | :--- | :--- | :--- |
| **DB 原子条件 `UPDATE`** | 数百～千 QPS/单 SKU | 最低 | 常规电商商品、优惠券库存 |
| **DB 悲观锁 `SELECT ... FOR UPDATE`** | 低（长事务易锁排队） | 低 | 账户余额变动、强顺序账本 |
| **Redis Lua 预扣 + MQ 异步建单 + DB 唯一约束** | 万～十万 QPS/单 SKU | 高（需对账回补） | 爆款秒杀、限量抢券 |

### 第 4 课 `【核心必学】` 互动演练：支付回调乱序、重复与掉单补偿

在交互实验台亲自模拟重复投递、篡改金额与回调丢失，验证状态机与补偿闭环：

<!-- WIDGET:payment_webhook_lab -->

### 第 5 课 `【核心必学】` 微信 / 支付宝 / Stripe 支付接入 5 条核心原则
#### 核心内容

**一句话：微信 / 支付宝 / Stripe 支付接入 5 条核心原则。**

1. **服务端重算金额**：前端只准提交 `sku_id + count + coupon_id`，禁止采纳前端传入的 `amount` 或 `discount`。
2. **先验签再核实付金额**：验证原始报文签名与时间戳，并逐分比对回调金额与数据库应收金额（差 1 分立即拒绝发货并告警）。
3. **处理严格幂等**：支付平台在超时/网络抖动下会重复推送同一回调，严禁重复发放会员或加余额。
4. **主动查单补偿（兜底掉单）**：定时任务扫描创建超过 2 分钟仍处于 `PENDING_PAY` 的订单，主动调用平台查单 API 追平状态。
5. **每日自动对账（T+1）**：拉取平台账单与本地 `payment_tx` 按交易单号逐笔做三分类比对——**漏单、多单、金额不符**（完整对接详见 [《微信支付与支付宝支付全端接入实战》](../wechat-alipay-payment-course/微信支付与支付宝支付全端接入实战_手机端_电脑端_验签_退款与对账教程.html)）。

**核心支付与订单表最小生产级 DDL（PostgreSQL）**：

```sql
CREATE TABLE orders (
    id          BIGSERIAL   PRIMARY KEY,
    tenant_id   BIGINT      NOT NULL,
    order_no    VARCHAR(64) NOT NULL UNIQUE,
    user_id     BIGINT      NOT NULL,
    currency    CHAR(3)     NOT NULL DEFAULT 'CNY',
    amount_fen  BIGINT      NOT NULL CHECK (amount_fen >= 0),
    status      VARCHAR(24) NOT NULL CHECK (status IN ('PENDING_PAY','PAID','SHIPPED','COMPLETED','CLOSED','REFUNDED')),
    version     INT         NOT NULL DEFAULT 1,
    expire_at   TIMESTAMPTZ NOT NULL,
    paid_at     TIMESTAMPTZ,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_orders_unpaid_expire ON orders (expire_at) WHERE status = 'PENDING_PAY';
CREATE INDEX idx_orders_tenant_ctime ON orders (tenant_id, created_at DESC, id DESC);

CREATE TABLE payment_tx (
    id            BIGSERIAL   PRIMARY KEY,
    order_no      VARCHAR(64) NOT NULL REFERENCES orders(order_no),
    channel       VARCHAR(24) NOT NULL,  -- 'wechat', 'alipay', 'stripe'
    channel_tx_no VARCHAR(128) UNIQUE,   -- 第三方交易流水号，天然防重入
    amount_fen    BIGINT      NOT NULL,
    refunded_fen  BIGINT      NOT NULL DEFAULT 0 CHECK (refunded_fen <= amount_fen),
    status        VARCHAR(24) NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

**掉单补偿与状态推进全时序图**：

```text
用户        业务后端                  支付平台
 │ ─下单─► 写 orders(PENDING_PAY) ──► 预下单返回支付参数
 │ ──付款──────────────────────────► 扣款成功
 │                   ◄──异步回调──── (路径 A：正常验签 + 核金额 + CAS 更新 PAID)
 │                       [定时扫表任务：>2min 仍 PENDING_PAY]
 │                       ──主动查单──► (路径 B：网络丢回调兜底追平状态)
 │                       ◄──T+1 账单─ (路径 C：逐笔三分类对账，抓漏/多/金额差)
```

#### 核查与边界

### 第 6 课 `【核心必学】` 退款、部分退款与不可变财务流水（双录记账思维）

仅靠 `UPDATE accounts SET balance = balance - 100` 无法回答“余额何时因何变动”。生产必须配套只允许 `INSERT` 追加的不可变流水表：

```sql
CREATE TABLE ledger_entries (
    id           BIGSERIAL   PRIMARY KEY,
    tenant_id    BIGINT      NOT NULL,
    account_id   BIGINT      NOT NULL,
    biz_type     VARCHAR(32) NOT NULL,  -- 'ORDER_PAY', 'REFUND', 'ADJUST'
    biz_no       VARCHAR(64) NOT NULL,  -- 全局唯一业务单号，天然防重复记账
    currency     CHAR(3)     NOT NULL,
    before_fen   BIGINT      NOT NULL,
    delta_fen    BIGINT      NOT NULL,  -- 正进负出
    after_fen    BIGINT      NOT NULL CHECK (after_fen = before_fen + delta_fen),
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (biz_type, biz_no)
);
```

**部分退款铁律**：同一事务内 `SELECT ... FOR UPDATE` 锁定原支付单，严格校验 `累计已退金额 + 本次退款金额 <= 实付金额`，每笔退款生成独立唯一 `out_refund_no`。

---

## 阶段二：异步任务、延迟队列与定时调度（第 7–11 课）

### 第 7 课 `【核心必学】` 什么时候必须异步？（返回 `202 Accepted`）

- 同步 HTTP 接口只承载 `< 200 ms` 的核心读写。 发邮件/短信、导出 Excel/PDF、音视频转码、调用慢速大模型 API、同步第三方 CRM 统一走：**落库任务表/入队 → 立即返回 `202 Accepted` + `job_id` → 后台 Worker 执行 → 前端轮询/SSE/WebSocket 获取进度**。

```json
HTTP/1.1 202 Accepted
{
  "job_id": "job_01JXYZ8899",
  "status": "PENDING",
  "status_url": "/v1/jobs/job_01JXYZ8899"
}
```

### 第 8 课 `【核心必学】` 优雅处理任务重试：指数退避 + 抖动 + 死信队列（DLQ）

- **区分可重试与永久错误**：`429 / 502 / 503 / 网络超时` 属于瞬时故障可退避重试；参数格式错、余额不足、账号注销属于永久性错误，应立即终止并标记失败。
- **指数退避 + 随机抖动**：`delay = random(0, min(max_delay, base * 2^attempt))`，打散 1,000 个任务同时苏醒的重试共振。
- **死信队列（DLQ）**：超过最大重试次数（如 5 次）转入 DLQ 并推送告警；修好缺陷后支持按 `job_id` 安全幂等重放。

### 第 9 课 `【核心必学】` 分布式定时任务：多实例部署为什么禁开本地 Cron？

K8s 扩容为 3 个 Pod 后，若每台容器各自运行 `@Scheduled("0 0 9 * * ?")`，早上 9 点客户会收到 3 条催缴短信甚至被扣 3 次续费。

**三种生产调度方案**：
1. **轻量级（PostgreSQL `FOR UPDATE SKIP LOCKED`）**：无需额外部件即可安全多 Worker 并发抢占任务：
   ```sql
   WITH picked AS (
       SELECT id FROM async_jobs
       WHERE status = 'PENDING' AND run_at <= NOW()
       ORDER BY run_at ASC
       LIMIT 10
       FOR UPDATE SKIP LOCKED
   )
   UPDATE async_jobs j
   SET status = 'RUNNING', locked_at = NOW(), attempts = attempts + 1
   FROM picked WHERE j.id = picked.id
   RETURNING j.*;
   ```
2. **中型服务**：**BullMQ** / **Celery Beat（单调度器）** / **XXL-JOB**。
3. **复杂长周期编排**：**Temporal**（持久化执行状态与补偿）。

**异步任务表 `async_jobs` 完整 DDL 与重试调度参数**：

```sql
CREATE TABLE async_jobs (
    id           BIGSERIAL   PRIMARY KEY,
    tenant_id    BIGINT      NOT NULL,
    job_type     VARCHAR(64) NOT NULL,   -- 'EXPORT_ORDERS_CSV', 'SEND_WEBHOOK'
    payload      JSONB       NOT NULL,
    status       VARCHAR(16) NOT NULL CHECK (status IN ('PENDING','RUNNING','SUCCEEDED','DEAD')),
    attempts     INT         NOT NULL DEFAULT 0,
    max_attempts INT         NOT NULL DEFAULT 5,
    run_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    locked_at    TIMESTAMPTZ,
    last_error   TEXT,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_async_jobs_ready ON async_jobs (run_at) WHERE status = 'PENDING';
```

**指数退避 + 抖动重试时间表参考（`base=10s`, `max=3600s`）**：

| 第 N 次失败 | 基础退避 | 加全抖动实际区间 | 动作 |
| :--- | :--- | :--- | :--- |
| 1 | `20s` | `0–20s` | 回到 `PENDING` |
| 2 | `40s` | `0–40s` | 回到 `PENDING` |
| 3 | `80s` | `0–80s` | 回到 `PENDING` |
| 4 | `160s` | `0–160s` | 回到 `PENDING` |
| 5（耗尽） | — | — | 转 `DEAD`（DLQ）并触发告警 |

*(务必配套一个“卡死任务回收”扫描：若 Worker 容器崩溃导致某任务处于 `RUNNING` 超过租约如 `10 分钟`，自动重置回 `PENDING` 并增加重试计数)*

### 第 10 课 `【核心必学】` 延迟任务 4 种落地姿势（如“15 分钟未支付自动关单”）
**一句话：延迟任务 4 种落地姿势（如“15 分钟未支付自动关单”）。**

| 方案 | 优点 | 坑与适用体量 |
| :--- | :--- | :--- |
| **索引扫表轮询** | 最简单可靠、重启不丢 | 建 `(status, expire_at)` 联合索引分批扫，中小体量首选 |
| **Redis ZSet（score=到期戳）** | 毫秒级触发精准 | 需防消费中断丢任务并配持久化告警 |
| **MQ 延迟/定时消息** | 天然削峰解耦（RocketMQ 等） | 注意各 MQ 支持的延迟精度与最大时长限制 |
| **工作流引擎 Temporal** | 超长周期（7 天/30 天）与失败补偿极强 | 引入额外集群运维成本 |

- 延迟任务（例如 15 分钟未支付自动关单）常见四种落地：数据库轮询扫描到期时间，简单但高频扫描和锁竞争要处理；定时任务框架/延时队列，按到期时间调度，要做持久化和重试；消息队列延迟消息/TTL + 死信，适合已有 MQ，但要注意消息丢失和消费幂等；Redis ZSet/延时队列，性能好但需持久化和故障恢复方案。
- 选型看规模、可靠性、是否已有基础设施和可运维性，不要默认“上一个 MQ 就万事大吉”。 订单关闭还要和支付回调做竞态处理：只有仍处于待支付且超过截止时间才关闭，已支付不能误关。

- 实现时给订单保存 `expire_at` 和状态版本，任务执行使用分布式锁或条件更新，重复执行只生效一次；用户支付成功后取消延迟任务或让任务发现状态已变直接跳过。 任务失败要有重试上限、死信和人工补单，不能静默丢失；对大量订单按时间分片、批量读取，避免一次性加载。
- 验收产出是一张时序表：创建订单、设置到期、任务触发、支付回调、关单/释放库存和通知，附重复消息、任务延迟、服务重启后的结果。 错误做法是用内存定时器，进程一重启订单永远不关；或只用 `if status == unpaid` 却没有数据库条件更新，导致支付与关单互相覆盖。
### 第 11 课 `【核心必学】` 外部依赖超时、限流与短信验证码防刷
**一句话：外部依赖必须假设“会慢、会挂、会重复”。**

- **零裸请求**：所有对外 HTTP 调用必须显式设置 `connect_timeout`（2–3s）与 `read_timeout`（5–10s）。
- **短信验证码防刷护城河**：单手机号 `60s` 冷却 + 日上限（5–10 条）+ 同 IP/设备频控 + 前置图形/行为验证码 + 每日费用异常告警，防止黑产一夜刷爆短信账单。

---

- 外部依赖必须假设“会慢、会挂、会重复”。 为每个第三方接口设连接/读取超时、重试上限、退避与抖动、熔断和并发/频率限制，重试只用于幂等请求；短信、支付、邮件等有副作用的调用要带幂等键并记录客户端请求 ID。
- 短信验证码还要防刷：按手机号、IP、设备、账号和场景做频率与配额，图形/行为验证，验证码短有效期、一次性、错误次数限制，发送接口异步化并监控异常峰值；不要在响应里泄露手机号是否注册。

- 超时和限流要分层设值，确保上游超时大于下游总预算，避免线程/连接被饿死；降级路径要明确：短信供应商失败切换备用或提示稍后重试，支付查询失败不要自动重复扣款而是查询最终状态。 记录每次调用的耗时、状态码、供应商错误码、重试次数和费用，告警看错误率/延迟/配额而不只是异常日志。
- 验收时用故障注入模拟超时、429、500、重复回调和慢响应，确认系统不会重试风暴、不会重复发短信/扣款、不会拖垮线程池；错误做法是无限重试、把所有错误吞掉当成功，或只按 IP 限流导致代理后全部用户被误伤。
## 阶段三：Webhook 设计、投递与接收双视角（第 12–15 课）

### 第 12 课 `【核心必学】` 当你是 Webhook 发送方：签名 + 重试 + 事件 ID

```http
POST https://customer.example.com/webhooks
Content-Type: application/json
X-Event-Id: evt_01JXYZ...
X-Timestamp: 1798288000
X-Signature: sha256=HMAC_SHA256(secret, timestamp + "." + raw_body)
```

要求接收方在 **5 秒内返回 `2xx`**；失败按指数退避重试（如 24 小时内最多 8–10 次）；向 B 端客户控制台提供投递日志与手动重发按钮。

**Webhook 发送方配置与投递日志表 DDL**：

```sql
CREATE TABLE webhook_endpoints (
    id              BIGSERIAL    PRIMARY KEY,
    tenant_id       BIGINT       NOT NULL,
    target_url      TEXT         NOT NULL,  -- 入库与发送前均需校验 HTTPS + 禁私网/元数据 IP
    secret_enc      BYTEA        NOT NULL,  -- KMS/信封加密存储，禁明文落库
    prev_secret_enc BYTEA,                  -- 轮换过渡期旧密钥
    enabled         BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE TABLE webhook_deliveries (
    id           BIGSERIAL   PRIMARY KEY,
    endpoint_id  BIGINT      NOT NULL REFERENCES webhook_endpoints(id),
    event_id     VARCHAR(64) NOT NULL,
    event_type   VARCHAR(64) NOT NULL,
    payload      JSONB       NOT NULL,
    http_status  INT,
    attempts     INT         NOT NULL DEFAULT 0,
    next_retry   TIMESTAMPTZ,
    delivered_at TIMESTAMPTZ,
    UNIQUE (endpoint_id, event_id)
);
```

### 第 13 课 `【核心必学】` 当你是 Webhook 接收方：先验原始体 + 秒回 200 + 异步处理

**高频踩坑**：让 Web 框架自动解析 JSON 后再 `JSON.stringify(obj)` 拼回去验签——键顺序或空格变化会导致签名验证必然失败。

**标准接收 4 步**：① 读取未解析原始字节流 **`raw_body`** 并使用恒定时间比对验签；② 校验时间戳窗口（`±300s`）并将 `event_id` 插入去重表（冲突直接秒回 `200`）；③ 立即返回 `200 OK`；④ 投递后台 Worker 异步执行重业务。

```python
# 错误写法 vs 正确写法（FastAPI 接收原始字节流验签）
from fastapi import FastAPI, Request, HTTPException
import hmac, hashlib, time

app = FastAPI()

# ❌ 错误：def webhook(payload: dict) -> 自动反序列化后重序列化，签名会失配
# ✅ 正确：通过 await request.body() 拿到原始字节流 raw_body
@app.post("/webhooks/payment")
async def payment_webhook(request: Request):
    raw_body = await request.body()
    ts = request.headers.get("X-Timestamp", "")
    sig = request.headers.get("X-Signature", "")
    if not ts.isdigit() or abs(time.time() - int(ts)) > 300:
        raise HTTPException(status_code=400, detail="expired timestamp")
    secret = get_webhook_secret_from_kms()  # 环境变量/KMS 注入，禁硬编码
    expected = "sha256=" + hmac.new(secret, f"{ts}.".encode() + raw_body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, sig):
        raise HTTPException(status_code=401, detail="invalid signature")
    # 此处插入 webhook_events(event_id UNIQUE) 去重并投递队列，秒回 200
    return {"received": True}
```

### 第 14 课 `【核心必学】` 回调安全防护：防 SSRF、防重放与密钥无缝轮换

- **防 SSRF**：用户自填 Webhook URL 时仅允许 `https://`，DNS 解析校验拒绝 `127.0.0.0/8`、`10.0.0.0/8`、`172.16.0.0/12`、`192.168.0.0/16` 与云元数据 **`169.254.169.254`**（及 IPv6 内网段），并禁用自动重定向。
- **防重放**：校验 `|now - X-Timestamp| <= 300s`。
- **双密钥无缝轮换**：轮换期间（如 24 小时）在签名校验逻辑中同时信任 `current_secret` 与 `previous_secret`，避免一刀切换钥造成客户回调中断。

**支持双 Secret 过渡期验签示例（Python）**：

```python
import hashlib
import hmac

def verify_with_rotation(raw_body: bytes, timestamp: str, sig_header: str, secrets: list[bytes]) -> bool:
    """secrets 传入 [current_secret, previous_secret]，过渡期结束移除旧密钥。"""
    msg = f"{timestamp}.".encode("utf-8") + raw_body
    for secret in secrets:
        if not secret:
            continue
        expected = "sha256=" + hmac.new(secret, msg, hashlib.sha256).hexdigest()
        if hmac.compare_digest(expected, sig_header):
            return True
    return False
```

### 第 15 课 `【核心必学】` 对接第三方 API 的抗脆弱封装（适配器 + 沙箱 + 录制回放）
**一句话：对接第三方 API 的抗脆弱封装（适配器 + 沙箱 + 录制回放）。**

严禁将微信支付 `trade_state`、Stripe `payment_intent` 等外部字段名散落在核心订单模块。通过独立 **Adapter 防腐层** 对外暴露稳定领域接口，并预留沙箱开关与 HTTP 录制回放能力，降低供应商切换和回归成本。

---

- 对接第三方 API 的抗脆弱封装要把“业务”和“供应商协议”隔离：定义内部端口（例如 `PaymentGateway.charge/query/refund`），每个供应商写适配器，负责签名、字段映射、错误码翻译、超时和重试；业务层只依赖端口和统一结果。
- 不要把供应商 SDK 类型散落到订单服务，否则换供应商会改遍业务；也不要把多个供应商差异藏在一个巨大 if 中。 适配器要保留原始请求 ID 和供应商标识，便于对账和排障。

- 测试用沙箱、契约测试和录制回放：沙箱验证真实签名/回调，录制脱敏后的请求响应作为固定夹具，回放验证适配器解析和错误映射；回放不能替代真实沙箱，因为供应商可能改字段、限流或证书。 回调处理要验签、验时间戳、防重放、幂等并按订单状态机更新；失败进入重试/死信，人工可查。 版本升级时先做双跑或影子流量，再切换。
- 验收产出是一张供应商适配表：能力、字段、错误码、超时、重试、限流、沙箱与生产差异，以及一次“供应商超时/错误码变更/重复回调”的故障演练；错误做法是把第三方 SDK 直接塞进核心领域、把失败当成异常抛出却不补偿。
## 阶段四：大文件导入导出、报表与搜索体验（第 16–19 课）

### 第 16 课 `【核心必学】` 导出 50 万行 Excel 为什么把后端 OOM？

同步执行 `SELECT * FROM orders` 把 50 万行全拽进内存并构造完整 DOM（网页文档结构树） `.xlsx` 对象树，单次即可吃掉数 GB 触发容器 OOM Kill。

- **生产导出 4 步**：① 异步任务返回 `202`；② 键集游标（`WHERE id > last_id ORDER BY id LIMIT 2000`）分批拉取并流式写 CSV 或 Streaming XLSX（如 EasyExcel / `openpyxl` `write_only=True`）；③ 上传对象存储 OSS/S3 返回短时预签名下载链接（如 24h）；④ **防 CSV 公式注入**。

```python
def sanitize_csv_cell(value: object) -> str:
    """防止 Excel 打开 =CMD|... 等恶意公式触发代码执行。"""
    s = "" if value is None else str(value)
    if s.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + s
    return s

def stream_orders_csv(fetch_batch, tenant_id: int, batch_size: int = 2000):
    """基于键集游标分批拉取并流式产出 CSV 行，内存占用恒定 O(batch_size)。"""
    import csv, io
    last_id = 0
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["order_no", "currency", "amount_yuan", "status", "created_at_utc"])
    yield buf.getvalue()
    while True:
        rows = fetch_batch(tenant_id=tenant_id, after_id=last_id, limit=batch_size)
        if not rows:
            break
        buf.seek(0); buf.truncate(0)
        for r in rows:
            writer.writerow([
                sanitize_csv_cell(r["order_no"]),
                sanitize_csv_cell(r["currency"]),
                f"{r['amount_fen'] / 100:.2f}",
                sanitize_csv_cell(r["status"]),
                r["created_at"],
            ])
        last_id = rows[-1]["id"]
        yield buf.getvalue()
```
### 第 17 课 `【核心必学】` 大批量 Excel/CSV 导入：校验报告与分批事务
#### 核心内容

**一句话：上传 1 万行商品在第 8,742 行报错时，返回一句“导入失败”体验极差。**

上传 1 万行商品在第 8,742 行报错时，返回一句“导入失败”体验极差。稳健流程：先存对象存储 → 后台流式逐行校验（必填/类型/唯一性）→ 按每批 `500` 行事务入库合法数据 → 生成摘要报告（“成功 9,980 条，失败 20 条”）并提供可下载的错误明细 CSV（注明行号、列名与原因）。

**流式校验与错误报告生成示例（Python）**：

```python
import csv
from dataclasses import dataclass

from decimal import Decimal, InvalidOperation

@dataclass
class ImportErrorRow:
    row_no: int
    field: str
    reason: str

def parse_yuan_to_fen(raw: str) -> int:
    """严格用 Decimal 将元字符串转为整数分，拒绝科学计数法、负数与超 2 位小数。"""
    d = Decimal(raw)
    if not d.is_finite() or d <= 0:
        raise ValueError("must be positive finite decimal")
    if d.as_tuple().exponent < -2:
        raise ValueError("max 2 decimal places allowed")
    return int((d * 100).to_integral_exact())

def validate_and_import_sku_csv(file_path: str, batch_insert_fn, batch_size: int = 500) -> dict:
    valid_batch: list[dict] = []
    errors: list[ImportErrorRow] = []
    seen_codes: set[str] = set()
    succeeded = 0

    with open(file_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row_no, row in enumerate(reader, start=2):  # 第 1 行为表头
            sku_code = (row.get("sku_code") or "").strip()
            price_str = (row.get("price_yuan") or "").strip()
            if not sku_code:
                errors.append(ImportErrorRow(row_no, "sku_code", "必填项为空"))
                continue
            if sku_code in seen_codes:
                errors.append(ImportErrorRow(row_no, "sku_code", "文件内编码重复"))
                continue
            try:
                price_fen = parse_yuan_to_fen(price_str)
            except (InvalidOperation, ValueError):
                errors.append(ImportErrorRow(row_no, "price_yuan", "价格须为大于 0 且最多 2 位小数的金额"))
                continue
            seen_codes.add(sku_code)
            valid_batch.append({"sku_code": sku_code, "price_fen": price_fen})
            if len(valid_batch) >= batch_size:
                succeeded += batch_insert_fn(valid_batch)  # ON CONFLICT DO NOTHING 防重入
                valid_batch.clear()
    if valid_batch:
        succeeded += batch_insert_fn(valid_batch)
    return {"succeeded": succeeded, "failed": len(errors), "errors": errors}
```

#### 核查与边界

### 第 18 课 `【核心必学】` 深度分页性能优化：告别 `LIMIT 1000000, 20`

`LIMIT 1000000, 20` 迫使数据库扫过并丢弃前 100 万行。改用键集游标分页配合 `(tenant_id, created_at DESC, id DESC)` 联合索引，无论翻到第几页耗时均稳定在 `1–5 ms`：

```sql
SELECT id, order_no, amount_fen, created_at
FROM orders
WHERE tenant_id = $1
  AND (created_at, id) < ($2, $3)
ORDER BY created_at DESC, id DESC
LIMIT 20;
```

若业务要求支持任意页码跳转，通常限制最大翻页深度（如 100 页）并引导通过筛选缩小结果集。

### 第 19 课 `【核心必学】` 软删除（`deleted_at`）与唯一索引冲突巨坑

给 `users` 表加了 `UNIQUE(email)` 与 `deleted_at` 后，注销用户重新用同邮箱注册会触发 `Duplicate entry`。

- **PostgreSQL 部分唯一索引（首选）**：
  ```sql
  CREATE UNIQUE INDEX uk_active_email ON users(email) WHERE deleted_at IS NULL;
  ```
- **MySQL 8 通用方案**：① 删除时移入归档表 `users_archive` 并真实 `DELETE` 主表；或 ② 新增虚拟生成列 `active_email = IF(deleted_at IS NULL, email, NULL)` 并对该列建唯一索引（MySQL 唯一索引允许多个 `NULL` 并存）。

```sql
-- MySQL 8 虚拟生成列方案：未删除邮箱唯一，已注销邮箱置 NULL 释放给重新注册
ALTER TABLE users
  ADD COLUMN active_email VARCHAR(255)
    GENERATED ALWAYS AS (IF(deleted_at IS NULL, email, NULL)) VIRTUAL,
  ADD UNIQUE KEY uk_active_email (active_email);
```

---

## 阶段五：时间、国际化、审计与多端兼容（第 20–24 课）

### 第 20 课 `【核心必学】` 时区与时间铁律：数据库永远存 `UTC`

1. 服务器 OS、容器、数据库连接与字段全部统一 **`UTC`**（PG 用 `TIMESTAMPTZ`，MySQL 用 UTC `DATETIME(3)` 或 `BIGINT` 毫秒戳）。
2. 仅在最终前端/报表展示时刻，按用户 **IANA 标准时区名**（如 `Asia/Shanghai`、`America/New_York`）转换。
3. 严禁硬编码 `+08:00` 或手动加减 `3600` 秒计算跨夏令时日期。

**按用户时区统计“某自然日营业额”的正确 SQL（不破坏索引）**：

```sql
-- ❌ 错误：在列上做时区转换函数，索引失效全表扫描
SELECT SUM(amount_fen) FROM orders
WHERE DATE(created_at AT TIME ZONE 'Asia/Shanghai') = '2026-12-29';

-- ✅ 正确：先在应用层算好该时区当天 [00:00, 次日 00:00) 对应的 UTC 半开区间，直接走索引
SELECT SUM(amount_fen) FROM orders
WHERE tenant_id = $1
  AND created_at >= '2026-12-28T16:00:00Z'
  AND created_at <  '2026-12-29T16:00:00Z';
```

*(夏令时提醒：`America/New_York` 春季跳时当天仅 23 小时，秋季回拨当天有 25 小时且存在重复的凌晨 1:30，须借助标准 IANA 时区库计算日边界，切勿手动 `+ timedelta(hours=24)`)*

### 第 21 课 `【核心必学】` 国际化（i18n）、Unicode（Emoji 4 字节）与排序

- MySQL 新表一律使用 **`utf8mb4`**（遗留 `utf8` 仅支持 3 字节，写入 Emoji 昵称会报 `Incorrect string value`）。
- 后端接口返回稳定机器码（如 `{"code": "ERR_INSUFFICIENT_BALANCE", "params": {"need": 100}}`），由前端按语言包渲染文案，避免后端写死中文。

### 第 22 课 `【核心必学】` 操作审计日志与数据变更追溯
**一句话：操作审计日志与数据变更追溯。**

- 改价、退款、导出明细、角色授权与删数据等高危操作必须记录不可篡改审计日志，包含 8 字段：`actor_id`、`actor_ip`、`action`、`target_type / target_id`、`before_json`、`after_json`（脱敏密码/Token/手机号/身份证）、`request_id` 与 `created_at (UTC)`。

**不可篡改审计表 DDL（PostgreSQL 权限最小化 + 只追加）**：

```sql
CREATE TABLE audit_logs (
    id          BIGSERIAL   PRIMARY KEY,
    tenant_id   BIGINT      NOT NULL,
    actor_id    BIGINT      NOT NULL,
    actor_ip    INET,
    action      VARCHAR(64) NOT NULL,  -- 'SKU_PRICE_UPDATE', 'ROLE_GRANT'
    target_type VARCHAR(32) NOT NULL,
    target_id   VARCHAR(64) NOT NULL,
    before_json JSONB,
    after_json  JSONB,
    request_id  VARCHAR(64) NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_audit_tenant_target ON audit_logs (tenant_id, target_type, target_id, created_at DESC);

-- 生产应用账号只授予 INSERT / SELECT，回收 UPDATE / DELETE 权防篡改
REVOKE UPDATE, DELETE ON audit_logs FROM app_user;
GRANT INSERT, SELECT ON audit_logs TO app_user;
```
### 第 23 课 `【核心必学】` API 版本演进与灰度发布兼容原则

App 不会在同一天全员升级，采用 **Expand & Contract（只增不删、向后兼容）** 原则：
- 安全变更：新增可选响应字段、新增带默认值的可选入参。
- 破坏性变更：删旧字段、改类型、改枚举语义 → 须启用 `/v2/` 并行窗口，监控旧版流量归零后再下线。

- API 版本演进的原则是“新增兼容、删除分阶段、消费者可观测”。 新增可选字段、扩展枚举值通常可兼容，但要告诉客户端忽略未知字段；改变字段类型、删除字段、改变错误码或语义必须新版本或明确迁移窗口。
- 版本可以放 URL（`/v1`）、Header 或媒体类型，团队要统一并写进契约；不要悄悄改变旧接口行为，让老客户端在用户升级前崩溃。 为每个 API 记录消费者、调用量、错误率、版本分布和最早支持版本，才能判断何时下线。

- 灰度发布先给内部/小比例客户端，监控新旧版本错误率、延迟和业务成功率；数据库迁移采用扩展—迁移—收缩，让新旧代码同时可读写，避免发布时锁表。 弃用要有公告、迁移文档、截止日期和监控，超期后按策略拒绝并返回明确错误；OpenAPI/契约测试在 CI 中检查破坏性变更。
- 验收产出是一张兼容性矩阵：变更类型、是否兼容、迁移步骤、灰度比例、回滚方式和下线日期；错误做法是直接删除旧字段或让前端靠猜返回结构，结果旧版本 App 和新接口互相不兼容。
### 第 24 课 `【核心必学】` 业务后端上线前 CheckList（20 条防资损自检）

- **资金与订单（1–6）**：① 整数分 `BIGINT` / `DECIMAL` + `currency`；② 价格服务端重算；③ 订单状态机 CAS；④ 库存原子扣减防超卖；⑤ 支付验签+核金额+幂等+主动查单+T+1 对账；⑥ 不可变双录流水表。
- **异步与外部调用（7–12）**：⑦ 慢操作异步返 `202`；⑧ 指数退避+抖动+DLQ；⑨ 多实例定时任务加锁/`SKIP LOCKED`；⑩ 外部 HTTP 全配超时；⑪ 短信限流防刷；⑫ Webhook 验 `raw_body` 并防 SSRF。
- **数据、时间与兼容（13–20）**：⑬ 大导出游标流式写防 OOM 与 CSV 公式注入；⑭ 导入输出逐行错误 CSV；⑮ 深分页键集游标；⑯ 软删除解唯一索引冲突；⑰ 全栈 `UTC` + IANA 时区；⑱ MySQL `utf8mb4`；⑲ 审计日志脱敏追加写；⑳ API 向后兼容与 `tenant_id` 全链路隔离。

**多租户 `tenant_id` 全链路防漏模式（Repository 显式必传 + PG RLS 双保险）**：

```go
// 通过强类型 Context 或 Repository 强制所有方法显式携带 TenantID，
// 避免开发手抖写出漏带 tenant_id 的 SQL。
type TenantCtx struct {
    TenantID int64
    UserID   int64
}

func (r *OrderRepo) GetByOrderNo(ctx context.Context, tc TenantCtx, orderNo string) (*Order, error) {
    if tc.TenantID <= 0 {
        return nil, errors.New("missing tenant_id in context")
    }
    const q = `
        SELECT id, order_no, currency, amount_fen, status
        FROM orders
        WHERE tenant_id = $1 AND order_no = $2
    `
    return r.scanOne(ctx, q, tc.TenantID, orderNo)
}
```

---

> **配套实战工程**：[backend-auth-outbox-starter](../../projects/backend-auth-outbox-starter/README.md) 可直接运行。建议动手：用 Outbox 和 Idempotency-Key 实战事务与重放。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：用 SQLite 跑通“幂等下单命令 + 事务 Outbox + 失败补偿”，亲眼确认重复请求不重复扣款、 broker 短暂失败时消息不丢、重试后最终只发布一次。

**Lv1｜零基础最小版**

**要求**：Python 3.11+，标准库 `sqlite3`。先建目录：

```powershell
mkdir outbox-command-lab
cd outbox-command-lab
```

保存为 `outbox_demo.py`。命令结果与事件在同一事务提交，发布失败不会回滚已落账的业务事实：

```python
import json
import sqlite3
import time
conn = sqlite3.connect("app.db")
conn.row_factory = sqlite3.Row
conn.executescript("""
CREATE TABLE IF NOT EXISTS commands (
  idem_key TEXT PRIMARY KEY,
  result_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS ledger (
  order_id TEXT PRIMARY KEY,
  amount_cents INTEGER NOT NULL CHECK(amount_cents > 0)
);
CREATE TABLE IF NOT EXISTS outbox (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  event_type TEXT NOT NULL,
  payload_json TEXT NOT NULL,
  published_at TEXT
);
""")
def execute_order(key: str, order_id: str, amount_cents: int) -> dict[str, object]:
    if amount_cents <= 0:
        raise ValueError("amount_must_be_positive")
    with conn:
        conn.execute("BEGIN IMMEDIATE")  # 先拿写锁再查幂等键，避免两个并发请求同时通过首次检查
        old = conn.execute("SELECT result_json FROM commands WHERE idem_key = ?", (key,)).fetchone()  # 幂等结果与业务写入同库，重放时不重复记账
        if old:
            result = json.loads(old["result_json"])
            result["replayed"] = True
            return result
        conn.execute("INSERT INTO ledger(order_id, amount_cents) VALUES (?, ?)", (order_id, amount_cents))
        result = {"replayed": False, "order_id": order_id, "amount_cents": amount_cents}
        conn.execute("INSERT INTO outbox(event_type, payload_json) VALUES (?, ?)", ("OrderPaid", json.dumps(result, ensure_ascii=False)))  # 业务数据和 Outbox 事件在同一事务提交，杜绝“账成功消息丢”
        conn.execute("INSERT INTO commands(idem_key, result_json) VALUES (?, ?)", (key, json.dumps(result, ensure_ascii=False)))
    return result
def publish_once(simulate_failure: bool = False) -> bool:
    row = conn.execute(
        "SELECT id, event_type, payload_json FROM outbox WHERE published_at IS NULL ORDER BY id LIMIT 1"
    ).fetchone()
    if row is None:
        return False
    if simulate_failure:
        raise RuntimeError("broker_unavailable")
    with conn:
        changed = conn.execute(
            "UPDATE outbox SET published_at = ? WHERE id = ? AND published_at IS NULL",
            (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), row["id"]),  # 带 published_at IS NULL 的条件更新保证同一事件只发布一次
        ).rowcount
    return changed == 1
first = execute_order("req-001", "ORD-1", 12900)
replay = execute_order("req-001", "ORD-1", 12900)
try:
    publish_once(simulate_failure=True)
except RuntimeError as error:
    print("first_publish=" + str(error))
published = publish_once()
pending = conn.execute("SELECT COUNT(*) FROM outbox WHERE published_at IS NULL").fetchone()[0]
print("first", first)
print("replay", replay)
print("retry_published=", published, "pending=", pending)
```

**运行**：

```powershell
python outbox_demo.py
```

**预期输出**：

```text
first_publish=broker_unavailable
first {'replayed': False, 'order_id': 'ORD-1', 'amount_cents': 12900}
replay {'replayed': True, 'order_id': 'ORD-1', 'amount_cents': 12900}
retry_published= True pending= 0
```

演示库会持久化到 `app.db`；在同一目录重复运行会看到 `first` 也变成 `replayed=True`，这正说明跨进程幂等生效。想观察首次输出了再换一个空目录即可。

**真实报错**：若先调用 broker 再写数据库，会遇到 `first_publish=broker_unavailable` 而订单已经扣款、Outbox 表却为空，重启后永远没有事件可重发。根因是把两个系统放进一个假想事务；**修法**：业务表与 Outbox 在本地事务一起提交，后台 worker 至少一次投递，消费者按事件 ID 去重。

**Lv2｜进阶升级**

**目录**（命令、Outbox worker、重试策略与补偿处理器隔离，便于替换消息中间件）：

```text
outbox-command-lab/
├── commands/create_order.py
├── outbox/worker.py
├── outbox/backoff.py
├── handlers/refund_compensation.py
├── migrations/001_init.sql
└── audit/events.jsonl
```

当履约失败时写一条逆账与补偿命令，补偿本身也必须幂等。下面片段要求与主命令共用同一个数据库连接，并检查原始流水是否存在：

```python
def compensate_order(conn: sqlite3.Connection, order_id: str, refund_key: str) -> dict[str, object]:
    with conn:
        conn.execute("BEGIN IMMEDIATE")  # 补偿也必须先串行化幂等检查与记账
        old = conn.execute(
            "SELECT result_json FROM commands WHERE idem_key = ?", (refund_key,)
        ).fetchone()
        if old:  # 退款键命中时直接返回原结果，重试不会重复冲账
            return {**json.loads(old["result_json"]), "replayed": True}
        paid = conn.execute(
            "SELECT amount_cents FROM ledger WHERE order_id = ?", (order_id,)
        ).fetchone()
        if paid is None:
            raise LookupError("original_order_not_found")
        entry = conn.execute(
            "SELECT 1 FROM ledger WHERE order_id = ?", ("REV-" + order_id,)
        ).fetchone()
        if entry is not None:  # 原单已存在反向分录时拒绝重复退款，避免资金双退
            raise RuntimeError("refund_already_posted")
        conn.execute(
            "INSERT INTO ledger(order_id, amount_cents) VALUES (?, ?)",
            ("REV-" + order_id, paid["amount_cents"]),  # 反向分录金额与已收金额相等，借贷两侧保持可追溯
        )
        result = {"order_id": order_id, "refunded_cents": paid["amount_cents"]}
        conn.execute(
            "INSERT INTO outbox(event_type, payload_json) VALUES (?, ?)",
            ("OrderRefunded", json.dumps(result, ensure_ascii=False)),
        )
        conn.execute(
            "INSERT INTO commands(idem_key, result_json) VALUES (?, ?)",
            (refund_key, json.dumps(result, ensure_ascii=False)),
        )
    return result
```

若真实账本禁止重复 `order_id`，应把逆账存为独立 `ledger_entries` 行并带正负方向，而不是覆盖原订单。worker 采用 `locked_until` 租约与指数退避，租约过期的消息可重新认领，事件消费者按 `event_id` 建唯一索引。

**Lv3｜准上线加固**

- `.env.example` 只声明数据库地址、消息队列与发件地址，真实密码、Token 和签名密钥走环境或密钥中心并加入 `.gitignore`；日志禁止输出完整支付载荷。
- 命令与事件都带 `request_id`、`command_id`、`trace_id`，JSON 审计记录操作者、租户和结果码；`/healthz` 检查进程，readiness 检查数据库与 Outbox 积压。
- 外部调用设总超时，发布失败按有界指数退避并记录下次重试时间；消费端按事件 ID 幂等，收到 `SIGTERM` 后停止认领新任务、等待当前事务提交再退出。
- 所有 SQL 使用参数绑定，金额用整数分并加正数约束；状态迁移只允许白名单边，后台接口校验租户和角色，数据库不对公网暴露，发件与回调配置最小权限。
- CI 覆盖重复命令、broker 失败重试、并发 worker 抢同一条、补偿重复调用和事务回滚；固定依赖与迁移版本，发布前先跑向后兼容迁移，失败可按镜像版本回滚；配套工程见 [SQL 账本骨架](../../projects/sql-ledger-analytics-starter/README.md)。
- **验收 1**：同一 `req-001` 重放两次只有 1 条 `ledger`、1 条 `outbox` 与 1 次实际发布，重放返回原结果。**验收 2**：模拟 broker 失败后 `pending=1`，重启 worker 变为 `pending=0`；重复补偿返回同一结果且不会二次冲正。
- **简历**：示例目标：在 SQLite 账本上落地幂等命令与 Outbox，50 次并发重复下单仅入账 1 次，补偿后消息丢失 0。

## 附录 A：常见业务事故根因速查

| 事故 | 常见根因 | 根治方案 |
| :--- | :--- | :--- |
| **资损 0.01 元** | 信任前端传价 / 漏验回调金额 | 服务端重算 + 验签 + 逐分核对 |
| **重复发券/发货** | 回调/MQ 重复投递缺幂等 | 状态机 CAS + 唯一业务键约束 |
| **短信费一夜剧增** | 验证码无限流/缺图形验证 | IP/手机号双限流 + 冷却 + 日配额告警 |
| **导出拖垮全站** | 内存全量构建大 Excel | 异步 Worker + 游标流式写 + OSS |
| **跨国账期差 8 小时** | 存本地时间/硬编码 `+8` | 全栈 UTC + IANA 时区按需转换 |

### 附录：速查表与自查清单（合并）

#### 附录 B：配套阅读

- [《分布式系统深入》](../distributed-systems-consensus-course/分布式系统深入_CAP_Raft_分布式锁_事务_幂等与容错教程.html)
- [《公司财务与创业财税》](../company-finance-accounting-course/公司财务_会计报表与创业财税合规教程.html)

#### 附录 C：可运行阶梯实验与验收指南（含失败路径）

#### R3 定向补强 · backend-business-patterns-course

##### 反适用边界：什么时候不要用
- 只有一张表、一个写入路径的设置页改用普通事务服务即可，不必为每次 CRUD 上 CQRS、事件溯源与 Saga。 CQRS 适合读写模型、查询形状或负载明显不同，但维护两套模型和同步延迟是真实成本；强一致库存扣减更不能为追求模式先异步。
- Outbox 解决“数据库提交与消息发布可能不一致”，不是自动 Exactly-once；消费端仍需幂等键。 Saga 应留给跨服务、无法使用一个本地事务的长流程，并给每个补偿动作写清“补偿失败怎么办”。 不要为了 DDD 给每个字段包一层 Value Object，业务不变式确实需要时才建模。

##### 官方工具清单
- **OpenAPI 官方规范**：先明确命令、查询和失败响应，再决定内部模式。
- **PostgreSQL 官方文档（事务、唯一约束、LISTEN/NOTIFY）**：验证原子写入与竞争边界；数据事实以约束为准。
- **OpenTelemetry 官方规范**：为命令、Outbox 中继与消费传递关联 ID，不能只靠文本日志。
- **测试容器或框架官方测试支持**：在真实数据库隔离环境中重放重复消息与并发扣减。
- **消息系统官方控制台**：观察积压、重试次数与死信，任何工具版本与支持状态以官方最新文档为准。

使用时先证明问题，再引入最小模式：一笔写入有原子事实和外部通知时才考虑 Outbox；查询慢先测执行计划，不预先拆读写库。

### C1 诚实证据边界声明

- 以下 4 个实验仅依赖 **Python 3 标准库（`sqlite3 / hmac / hashlib / json`）**，可直接复制运行。
- 它们不是生产级实现：未接入真实支付平台官方 SDK、公网 HTTPS、证书轮换、异步队列与监控告警。真实资金系统必须遵循平台官方文档并完成沙箱联调与对账演练。

### C2 阶梯实验（整数分 → 幂等 → 验签 → 对账）

**实验 1：用 `float` 算钱丢分复现**

```python
print("0.1 + 0.2 =", 0.1 + 0.2)                  # 0.30000000000000004
print("0.1 + 0.2 == 0.3 ?", (0.1 + 0.2) == 0.3)  # False
cents = 10 + 20                                   # 整数分
print("整数分:", cents, "=", f"{cents/100:.2f} 元")  # 30 = 0.30 元
```

**实验 2–4：HMAC 验签 + `event_id` 唯一键幂等 + 对账三分类定位**

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sqlite3, hmac, hashlib, json

SECRET = b"demo-webhook-secret"   # 演示密钥；生产放 KMS/环境变量，禁硬编码
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE payments(order_no TEXT PRIMARY KEY, amount_cents INTEGER NOT NULL, paid INTEGER DEFAULT 0)")
conn.execute("CREATE TABLE webhook_events(event_id TEXT PRIMARY KEY, order_no TEXT, amount_cents INTEGER, state TEXT)")
conn.execute("INSERT INTO payments VALUES('ORDER-1', 1000, 0)")

def sign(body: bytes) -> str:
    return hmac.new(SECRET, body, hashlib.sha256).hexdigest()

def handle_webhook(body: bytes, signature: str):
    if not hmac.compare_digest(sign(body), signature):
        return ("REJECTED", "bad_signature")
    p = json.loads(body)
    try:
        conn.execute(
            "INSERT INTO webhook_events(event_id,order_no,amount_cents,state) VALUES(?,?,?,?)",
            (p["event_id"], p["order_no"], p["amount_cents"], "PROCESSED"),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        return ("DUPLICATE", p["event_id"])
    row = conn.execute("SELECT amount_cents FROM payments WHERE order_no=?", (p["order_no"],)).fetchone()
    if row is None or row[0] != p["amount_cents"]:
        return ("REJECTED", "amount_mismatch")
    conn.execute("UPDATE payments SET paid=1 WHERE order_no=? AND paid=0", (p["order_no"],))
    conn.commit()
    return ("OK", p["event_id"])

body = json.dumps({"event_id": "evt-1", "order_no": "ORDER-1", "amount_cents": 1000}).encode()
sig = sign(body)
print("1 正常回调      ->", handle_webhook(body, sig))
print("2 同一回调重放  ->", handle_webhook(body, sig))
print("3 改金额旧签名  ->", handle_webhook(body.replace(b"1000", b"1"), sig))
bad = json.dumps({"event_id": "evt-2", "order_no": "ORDER-1", "amount_cents": 1}).encode()
print("4 签名对但少 1 分 ->", handle_webhook(bad, sign(bad)))
print("paid 状态 ->", conn.execute("SELECT paid FROM payments WHERE order_no='ORDER-1'").fetchone()[0])

local = {"A": 1000, "B": 500, "C": 800}
platform = {"A": 1000, "B": 499, "D": 200}
print("漏单(本地有平台无):", sorted(set(local) - set(platform)))
print("多单(平台有本地无):", sorted(set(platform) - set(local)))
print("金额不符:", sorted(k for k in local.keys() & platform.keys() if local[k] != platform[k]))
```

预期输出：
```text
1 正常回调      -> ('OK', 'evt-1')
2 同一回调重放  -> ('DUPLICATE', 'evt-1')
3 改金额旧签名  -> ('REJECTED', 'bad_signature')
4 签名对但少 1 分 -> ('REJECTED', 'amount_mismatch')
paid 状态 -> 1
漏单(本地有平台无): ['C']
多单(平台有本地无): ['D']
金额不符: ['B']
```

### C3 常见踩坑排查表

| 症状 | 根因 | 排查方向 | 修复措施 |
| :--- | :--- | :--- | :--- |
| 对账差 1 分钱 | 使用 `float` 算钱 | 复现 `0.1+0.2` 并查字段类型 | 改 `BIGINT` 分或 `DECIMAL` + `currency` |
| 重复回调发两次券 | 无唯一键幂等约束 | 查 `webhook_events` 索引 | `event_id UNIQUE` / `ON CONFLICT DO NOTHING` |
| 伪造回调变成已支付 | 漏验签或后验签 | 检查 `hmac.compare_digest` 顺序 | 先验签 → 核金额 → 幂等 → CAS 改状态 |
| 回调超时触发重试风暴 | 同步执行慢业务逻辑 | 查看回调耗时日志 | 落库去重秒回 `200`，后台异步消费 |
| 对账只比总额漏单 | 正负差异相互抵消 | 按 `order_no` 集合求差 | 输出漏单/多单/金额差三类清单 |
| 多租户串数 | SQL 漏 `tenant_id` | 审计 WHERE 与回归用例 | 全链路强制 `tenant_id` + 越权单测 |

### C4 验收题（4 题，先作答再展开）

<details>
<summary>1. `0.1 + 0.2 == 0.3` 为什么是 False？生产该怎么存钱？</summary>
二进制浮点无法精确表示 0.1/0.2。生产使用最小货币单位整数（分）`BIGINT` 或 `DECIMAL` 并同时记录 `currency`，零小数位币种（如日元）单独处理换算。
</details>

<details>
<summary>2. 支付回调为什么「先验签 → 核金额 → 幂等 → 流水」不能调换顺序？</summary>
不验签可被伪造；不核金额可 1 分买高价商品；不幂等会重复发权益；无流水无法追溯对账。
</details>

<details>
<summary>3. 同一回调第二次返回 DUPLICATE 而不是再次执行发货？</summary>
`event_id` 是主键，第二次插入触发 `IntegrityError` 后走幂等分支返回 `200`，通知平台停止重试且不重复产生副作用。
</details>

<details>
<summary>4. 对账 `local={A:1000,B:500,C:800}` / `platform={A:1000,B:499,D:200}` 如何定位？</summary>
漏单 `C`、多单 `D`、金额不符 `B`（500 vs 499）。必须按单号逐笔分类比对，不可仅比总额。
</details>

---

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 资金代码默认存整数分 `BIGINT` + `currency`；价格服务端重算；支付回调严格执行「验签 → 核金额 → CAS 状态机 → 查单补偿 → T+1 对账」。
2. Webhook 验签必须读取**未解析原始字节流 `raw_body`**，落库去重秒回 `200` 再异步执行业务，并做好 SSRF 防护与双密钥轮换。
3. 大表导出走游标流式写 CSV/XLSX 上传 OSS，转义 `= + - @` 防公式注入；全栈时间统一存 **`UTC`**。

### 二、新人高频故障与排查顺序
> ⚠️ 典型事故：支付回调漏验签/漏防重入造成重复发券或伪造入账；本地时间入库跨时区账期错乱；十万行 Excel 全放内存导致 OOM。排查顺序：① 支付回调补齐「验签 → 核金额 → 幂等锁 → 不可变流水」；② 时间统一改 `UTC`；③ 导入导出改异步流式读写。

### 三、随身工具箱与组合用法
- **Stripe CLI** / 微信支付沙箱（本地转发事件回调与验签联调）
- **Temporal** / **BullMQ** / **XXL-JOB**（可靠分布式延迟任务与编排）
- `dbmate` / **Flyway**（版本化管理财务与订单 Schema 迁移）

> **组合口诀**：涉及资金与权益必配不可变流水表与每日对账脚本 → Webhook 秒回 `200` 后异步消费 → 多租户查询统一强制 `tenant_id`。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`CSV`** | Comma-Separated Values | 逗号分隔纯文本表格，Excel 和代码都能直接读写 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`SSRF`** | Server-Side Request Forgery | 服务端请求伪造：诱骗服务器访问自己内网地址 |
| **`OOM`** | Out Of Memory | 内存溢出：程序吃光内存被系统强杀 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`SKU`** | Stock Keeping Unit | 最小库存单位（如“红色 L 码”算一个 SKU） |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`QPS`** | Queries Per Second | 每秒请求/查询数，衡量系统压力 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`CLI`** | Command Line Interface | 命令行界面：在黑框/终端里敲指令操作电脑或工具 |
| **`WebSocket`** | WebSocket | 一次握手后双方随时互相发消息的双向长连接 |
| **`S3`** | Simple Storage Service | 对象存储协议标准，用来存图片、视频和备份 |
| **`REST`** | Representational State Transfer | 最常见的 HTTP 接口设计风格（GET/POST/PUT/DELETE） |
| **`K8s`** | Kubernetes | 容器编排系统：自动管大规模容器扩缩容与自愈 |


### 精通级毕业验收项目与交付标准（业务后端核心实战：支付对账 / 异步任务 / Webhook / 导入导出 / 时区与多租户）

- **综合实战任务**：针对本课核心场景设计完整契约与状态机（含幂等、权限归属、对账或限流方案）。核心检验术语：`CSV`、`API`、`SSRF`、`OOM`。
- **安全与边界红线**：涉及资金与身份严格保留可追溯审计流水。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 任何重试、越权参数或部分失败都不会造成重复扣费或越权泄密 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只靠前端隐藏按钮防越权，或未做唯一幂等键防并发重放 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
