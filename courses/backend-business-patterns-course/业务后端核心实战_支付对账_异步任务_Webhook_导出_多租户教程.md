# 业务后端核心实战：支付对账 / 异步任务 / Webhook / 导入导出 / 时区与多租户

> **官方权威文档直链**（适配基线：`WeChat Pay API v3 · Stripe Webhooks · Cron/Queue · IANA TZ` · 核验 `2026-12`）：[微信支付 API v3 文档](https://pay.weixin.qq.com/doc/v3/merchant/4012062524) · [Stripe Webhooks 最佳实践](https://docs.stripe.com/webhooks/best-practices) · [支付宝开放平台文档](https://opendocs.alipay.com/) · [IANA 时区数据库](https://www.iana.org/time-zones) · [OWASP 文件上传安全](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)
> *合规提示：涉及真实资金的系统严禁跳过**服务端金额复算、签名验真、沙箱测试与每日对账**；前端传来的价格、折扣、支付成功状态**一律不可信**！*

> **前置知识与本课定位**：请先掌握任意一门后端语言、SQL 与 [《认证授权》](../auth-security-iam-course/服务端认证授权与身份安全_Session_JWT_OAuth21_OIDC_RBAC教程.html)。学校与基础课只教 CRUD，而公司真正每天让你写、写错就要赔钱的，正是本课这些 **“教科书不教但上线必用”的业务工程模式**！

## 阶段一：资金、订单状态机与防超卖（第 1–6 课）

### 第 1 课 `【核心必学】` **金钱存储铁律：永远别用 `float / double` 算钱！**
在计算机二进制里 `0.1 + 0.2 = 0.30000000000000004`！
- **正道**：数据库用 **最小货币单位整数 `BIGINT`（如分 cents）** 或 **定点数 `DECIMAL(18, 4)`**，并**同时记录币种 `currency`（如 `CNY`/`USD`）**（注意日元无小数位！）。

### 第 2 课 `【核心必学】` 订单状态机设计（杜绝“已取消订单突然变已支付”！）
画清允许的状态转移图，数据库更新必须带**前置状态 CAS 条件**（乐观防并发乱序）：
```sql
UPDATE orders
SET status = 'PAID', paid_at = NOW(), version = version + 1
WHERE order_no = ? AND status = 'PENDING_PAY';
-- 检查 affected_rows == 1 才继续发货/加会员！否则直接幂等返回成功！
```

### 第 3 课 `【核心必学】` 防止库存超卖与“下单扣还是支付扣”
- **方案 A（预占 + 超时释放，电商主流）**：`UPDATE sku SET stock = stock - ? WHERE id = ? AND stock >= ?`（DB 行锁原子扣减，检查受影响行数 = 1）；15 分钟未支付自动关单回滚库存。
- **方案 B（高并发秒杀）**：Redis Lua 原子预扣 + MQ 异步建单 + 数据库最终兜底（详见 [《分布式系统深入》](../distributed-systems-consensus-course/分布式系统深入_CAP_Raft_分布式锁_事务_幂等与容错教程.html)）。

### 第 4 课 `【核心必学】` 互动演练：支付回调乱序、重复与掉单补偿
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `payment_webhook_lab`。

### 第 5 课 `【核心必学】` 微信 / 支付宝 / Stripe 支付接入 5 条血泪铁律
1. **价格永远服务端查表重算**，绝不信前端传的 `amount=0.01`！
2. **回调必须验签**（平台公钥验证请求签名 + 时间戳防重放），并核对 `out_trade_no` 与**实付金额**是否与订单分毫不差。
3. **回调接口必须幂等**：支付平台会连续重试多次，重复通知绝不能重复发两次会员！
4. **主动查单补偿（兜底）**：网络抖动可能永远收不到回调——定时任务扫描“超过 2 分钟仍 `PENDING_PAY`”的订单主动调平台查单 API！
5. **每日自动对账（T+1）**：下载平台账单 CSV 与本地 `payment_tx` 逐笔比对（多单/漏单/金额不符立即告警）。

### 第 6 课 `【核心必学】` 退款、部分退款与不可变财务流水（双录记账思维）
钱包余额不要只做 `UPDATE balance = balance - 100`，必须伴随一条**只追加不可删改的流水表 `ledger_entries`**（变动前、变动额、变动后、唯一业务单号 `biz_no` 防重入）；每笔退款生成独立 `refund_no`！

<details>
<summary>自测：支付回调接口收到微信/Stripe 通知时，先改订单状态还是先验签、核对金额？</summary>
必须先验证平台签名与时间戳合法性 → 再比对回调订单号与实付金额是否完全等于库中应付金额 → 再在事务内用 WHERE status = 'PENDING_PAY' 做幂等 CAS 更新！顺序错一步就可能被伪造 1 分钱刷走万元商品。
</details>

## 阶段二：异步任务、延迟队列与定时调度（第 7–11 课）

### 第 7 课 `【核心必学】` 什么时候必须异步？（别让用户转圈等 30 秒！）
发邮件、发短信、生成 PDF、转码视频、AI 调用、同步外部 CRM——全部**先落库任务表/入队 → 立即返回 `202 Accepted` + `job_id` → Worker 异步执行 + 状态查询/推送**。

### 第 8 课 `【核心必学】` 优雅处理任务重试：指数退避 + 抖动 + 死信队列（DLQ）
失败了绝不要死循环每秒疯狂重试把对方打挂！
- 间隔公式：`delay = min(max_delay, base * 2^attempt) + random_jitter`。
- 区分**可重试错误**（`429`、`503`、网络超时）与**不可重试错误**（参数错、账号不存在）。超过最大次数进 **DLQ 死信队列**并告警人工处理。

### 第 9 课 `【核心必学】` 分布式定时任务：为什么多实例部署不能直接开本地 Cron？
你有 3 台后端容器，各自跑一个 `@Scheduled` 每天 0 点发扣款短信，用户就会收到 **3 条**！
**正道**：使用带分布式锁/抢占语义的调度器（如 **XXL-JOB / Temporal / BullMQ / Celery Beat 单实例 / PG `FOR UPDATE SKIP LOCKED`**）。

### 第 10 课 `【核心必学】` 延迟任务 4 种落地姿势（如“15 分钟未支付自动关单”）
1. **扫表轮询（中小体量超稳！）**：`WHERE status='PENDING' AND expire_at <= NOW()` 走联合索引分批扫。
2. **Redis ZSet**（score=到期时间戳）+ 消费锁。
3. **MQ 延迟消息**（RocketMQ 定时/延迟、RabbitMQ 插件）。
4. **工作流引擎（Temporal）**：超长周期（如“7 天后发回访邮件”、跨步骤补偿）王者！

### 第 11 课 `【核心必学】` 优雅处理外部依赖超时、限流与邮件/短信模板防轰炸
任何对外 HTTP 调用（短信/支付/AI）**必须设连接超时 + 读取超时**！短信验证码务必加**60 秒冷却 + 单手机号日上限 + 图形验证码**（防止被恶意刷爆几万块短信费！）。

## 阶段三：Webhook 设计、投递与接收双视角（第 12–15 课）

### 第 12 课 `【核心必学】` 当你是 **Webhook 发送方**：签名 + 重试 + 事件 ID
```http
POST https://customer.example.com/webhooks
X-Event-Id: evt_01JXYZ...
X-Timestamp: 1798288000
X-Signature: sha256=HMAC_SHA256(secret, timestamp + "." + raw_body)
```
为每个事件带全局唯一 `event_id`，要求客户端 **5 秒内返回 `2xx`**；超时/失败按指数退避重试 24h，并在控制台提供**投递历史与一键重发**！

### 第 13 课 `【核心必学】` 当你是 **Webhook 接收方**：先验原始体 + 秒回 200 + 异步处理
**头号坑**：验签必须用**原始未解析字节流 `raw_body`**，不能先 `JSON.parse()` 再 `JSON.stringify()`（键顺序或空格一变签名全挂！）。接收端落库 `event_id` 唯一索引去重后立即回 `200`，业务交给 Worker 异步消费！

### 第 14 课 `【核心必学】` 回调安全防护：防 SSRF、防重放与密钥无缝轮换
允许客户填写回调地址时必须屏蔽内网 IP 与元数据地址（防 SSRF）；校验 `|now - timestamp| <= 5 分钟` 防重放；支持**双密钥过渡窗口**（新旧 Secret 同时有效 24h）。

### 第 15 课 `【核心必学】` 对接第三方 API 的抗脆弱封装（适配器 + 沙箱 + 录制回放）
用独立 Adapter 层包住第三方 SDK，**不要让微信/Stripe 的字段名污染你整个系统**；留好 Mock / 沙箱切换开关。

## 阶段四：大文件导入导出、报表与搜索体验（第 16–19 课）

### 第 16 课 `【核心必学】` **导出 50 万行 Excel 为什么把后端 OOM 崩了？**
因为你一次性 `SELECT *` 把 50 万行塞进内存并构建完整 DOM Excel！
**正道**：① 异步任务导出；② 游标/分页（`WHERE id > last_id LIMIT 2000`）**流式写入 CSV 或 Streaming XLSX**；③ 上传对象存储，发预签名下载链接（有效期 24h）；④ **防 CSV 公式注入**：以 `=`, `+`, `-`, `@` 开头的单元格前置单引号或转义！

### 第 17 课 `【核心必学】` 大批量 Excel/CSV 导入：校验报告与分批事务
先传对象存储 → 逐行流式校验 → 明确返回“成功 9,980 条，失败 20 条（附可下载错误明细 CSV：第几行、哪一列、什么原因）”，避免错 1 行导致用户重传 100 次！

### 第 18 课 `【核心必学】` **深度分页性能优化**：告别 `LIMIT 1000000, 20`！
`OFFSET 1000000` 会让 MySQL/PG 扫描并丢弃前面 100 万行！**正道：游标/键集分页（Keyset Pagination）** `WHERE (created_at, id) < (?, ?) ORDER BY created_at DESC, id DESC LIMIT 20`，每页永远 **1–5ms**！

### 第 19 课 `【核心必学】` 软删除（`deleted_at`）与唯一索引冲突巨坑
软删除后“用户注销了邮箱，新用户再注册同邮箱却报唯一键冲突”！解决：PG 用**部分唯一索引** `CREATE UNIQUE INDEX ... ON users(email) WHERE deleted_at IS NULL`；MySQL 8 用生成列或把 `deleted_at` 设为 `0/时间戳`（推荐专用 `active_email` / 归档表！）。

## 阶段五：时间、国际化、审计与多端兼容（第 20–24 课）

### 第 20 课 `【核心必学】` **时区与时间铁律**：数据库永远存 `UTC`！
- 服务器 OS、容器、数据库全部设 **`UTC`**，列类型优先用 **`TIMESTAMPTZ`**（PG）或存 UTC `DATETIME`/Unix 毫秒时间戳；
- 只有展示给用户时才按用户所在 **IANA 时区名**（如 `Asia/Shanghai`、`America/New_York`）转换——**绝不要硬编码 `+08:00` 或算夏令时加减 3600 秒！**

### 第 21 课 `【核心必学】` 国际化（i18n）、Unicode（Emoji 占 4 字节）与排序
MySQL 务必用 **`utf8mb4`**（老 `utf8` 只有 3 字节，存一个 😂 Emoji 直接报错！）；后端错误返回稳定机器码（如 `ERR_INSUFFICIENT_BALANCE`）而非中文硬编码，前端按语言包渲染。

### 第 22 课 `【核心必学】` 操作审计日志与数据变更追溯
敏感操作（改价、退款、导出、授权）记录：`actor_id`、`actor_ip`、`action`、`target_type/id`、`before_json`、`after_json`（脱敏密码/证件！）、`request_id`、`created_at`。

### 第 23 课 `【核心必学】` API 版本演进与灰度发布兼容原则
接口升级遵循 **“只增不删、向后兼容”**：新增可选字段安全，**禁止**直接改字段类型/删字段/改语义；重大破坏升级走 `/api/v2/` 或版本头并给出弃用公告周期。

### 第 24 课 `【核心必学】` 业务后端上线前 CheckList（20 条防赔钱自检）
包含：金额用整数分、订单 CAS 状态机、支付验签核对金额 + 主动查单 + 每日对账、Webhook `raw_body` + 幂等、短信防刷、分布式定时任务、流式导出防 OOM/CSV 注入、UTC `TIMESTAMPTZ`、游标分页、`utf8mb4`、操作审计与敏感字段脱敏。

<details>
<summary>自测：为什么用 WHERE id > last_id LIMIT 20 远快于 OFFSET 1000000 LIMIT 20？</summary>
OFFSET 1000000 需要数据库先扫描并排序前 1000020 条记录再把前 100 万条扔掉；而键集游标分页直接利用主键/联合索引定位到 last_id 后顺序读取 20 条，耗时恒定为 O(log N)。
</details>

## 附录 A：常见业务事故根因速查
| 事故 | 常见根因 | 根治方案 |
| :--- | :--- | :--- |
| **资损 0.01 元** | 信任前端传价 / 漏验回调金额 | 服务端重算 + 验签 + 核对金额分毫 |
| **重复发券/发货** | 支付/MQ 重复投递无幂等 | 状态机 CAS + 唯一业务键约束 |
| **短信费一夜几万** | 验证码接口无限流/无图形码 | IP/手机号双限流 + 冷却 + 日配额告警 |
| **导出拖垮全站** | 内存全量构建大 Excel | 异步 Worker + 游标流式写 CSV + OSS |
| **跨国用户差 8 小时** | 存本地时间/写死 `+8` | 全栈 UTC 存储 + IANA 时区按需转换 |

## 附录 B：配套阅读
- 分布式锁与事务深入见 [《分布式系统深入》](../distributed-systems-consensus-course/分布式系统深入_CAP_Raft_分布式锁_事务_幂等与容错教程.html)；
- 财务报表与发票对账逻辑见 [《公司财务与创业财税》](../company-finance-accounting-course/公司财务_会计报表与创业财税合规教程.html)。

### 附录 C：可运行阶梯实验与验收指南（含失败路径）

#### C1 诚实证据边界声明

- 本附录的 4 个实验都是**本机 Python 3 标准库（sqlite3 / hmac / hashlib / json）可实跑**的最小实验——复制代码保存为 `.py` 后 `python -X utf8 文件名.py` 即可看到真实输出。
- **它们不是生产级**：没有接微信/支付宝/Stripe 官方 SDK、公网 HTTPS、平台证书轮换、异步队列、分布式事务锁、日志监控与压测；真实资金系统必须由持证安全/支付工程师接入官方文档并做对账演练。本附录只帮你建立「幂等、整数分、HMAC、对账」四条最基本直觉，**不能当作“生产级精通”的证据**。

#### C2 阶梯实验（4 个递进：整数分 → 幂等 → 验签 → 对账）

**实验 1：用 `float` 算钱会丢分（先看失败）**

```python
# money_float_bug.py —— 只用标准库
print("0.1 + 0.2 =", 0.1 + 0.2)                 # 0.30000000000000004
print("0.1 + 0.2 == 0.3 ?", (0.1 + 0.2) == 0.3) # False —— 用 float 算钱会丢分
# 正确做法：整数「分」存 BIGINT；currency 一起存（日元无小数位）
cents = 10 + 20                                  # 10 分 + 20 分
print("整数分:", cents, "=", f"{cents/100:.2f} 元") # 30 = 0.30 元
```

预期输出：`0.1 + 0.2 = 0.30000000000000004`、`0.1 + 0.2 == 0.3 ? False`、`整数分: 30 = 0.30 元`。
**失败路径**：把数据库字段设成 FLOAT，0.1+0.2 比较不相等；永远用最小货币单位整数（分）或 DECIMAL 并带 currency。

**实验 2–4：一张标准库脚本跑「HMAC 验签 + event_id 唯一键幂等 + 对账差异」**

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# backend_business_lab.py — 本机可跑：sqlite3 + hmac + hashlib + json（零第三方）
import sqlite3, hmac, hashlib, json

SECRET = b"demo-webhook-secret"   # 演示密钥；生产放 KMS/环境变量，绝不硬编码
conn = sqlite3.connect(":memory:") # 内存库：只作演示；真实数据库要事务锁/唯一索引落盘
conn.execute("CREATE TABLE payments(order_no TEXT PRIMARY KEY, amount_cents INTEGER NOT NULL, paid INTEGER DEFAULT 0)")
conn.execute("CREATE TABLE webhook_events(event_id TEXT PRIMARY KEY, order_no TEXT, amount_cents INTEGER, state TEXT)")
conn.execute("INSERT INTO payments VALUES('ORDER-1', 1000, 0)")  # 订单应收 1000 分

def sign(body: bytes) -> str:      # 用共享密钥对原始 body 算 HMAC-SHA256
    return hmac.new(SECRET, body, hashlib.sha256).hexdigest()

def handle_webhook(body: bytes, signature: str):
    if not hmac.compare_digest(sign(body), signature):   # ①先验签：伪造签名直接拒
        return ("REJECTED", "bad_signature")
    p = json.loads(body)
    try:   # ② event_id 是唯一主键：同一回调重放只能插成功一次 → 幂等
        conn.execute("INSERT INTO webhook_events(event_id,order_no,amount_cents,state) VALUES(?,?,?,?)",
                     (p["event_id"], p["order_no"], p["amount_cents"], "PROCESSED")); conn.commit()
    except sqlite3.IntegrityError:
        return ("DUPLICATE", p["event_id"])
    row = conn.execute("SELECT amount_cents FROM payments WHERE order_no=?", (p["order_no"],)).fetchone()
    if row is None or row[0] != p["amount_cents"]:      # ③服务端按 DB 应收金额核对，不信前端
        return ("REJECTED", "amount_mismatch")
    conn.execute("UPDATE payments SET paid=1 WHERE order_no=? AND paid=0", (p["order_no"],)); conn.commit()
    return ("OK", p["event_id"])

body = json.dumps({"event_id":"evt-1","order_no":"ORDER-1","amount_cents":1000}).encode(); sig = sign(body)
print("1 正常回调      ->", handle_webhook(body, sig))       # ('OK', 'evt-1')
print("2 同一回调重放  ->", handle_webhook(body, sig))       # ('DUPLICATE', 'evt-1') 幂等
print("3 改金额旧签名  ->", handle_webhook(body.replace(b"1000", b"1"), sig))  # ('REJECTED','bad_signature')
bad = json.dumps({"event_id":"evt-2","order_no":"ORDER-1","amount_cents":1}).encode()
print("4 签名对但少 1 分 ->", handle_webhook(bad, sign(bad))) # ('REJECTED','amount_mismatch')
print("paid 状态 ->", conn.execute("SELECT paid FROM payments WHERE order_no='ORDER-1'").fetchone()[0]) # 1

# 实验4：对账差异定位（把平台账单 CSV 与本地流水逐笔比）
local = {"A":1000, "B":500, "C":800}; platform = {"A":1000, "B":499, "D":200}
print("漏单(本地有平台无):", sorted(set(local)-set(platform)))     # ['C']
print("多单(平台有本地无):", sorted(set(platform)-set(local)))     # ['D']
print("金额不符:", sorted(k for k in local.keys() & platform.keys() if local[k]!=platform[k]))  # ['B']
```

**预期输出（本机 Python 3 实跑，实际粘贴）**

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

- **失败路径 1 伪造签名**：把第 3 行改成拿错密钥/改过 body 仍传旧 sig → 返回 `('REJECTED', 'bad_signature')`，订单仍 `paid=0`。
- **失败路径 2 重复回调**：第 2 次同一 `evt-1` → 唯一主键 `IntegrityError` 分支返回 DUPLICATE，不会重复加会员/发券。
- **失败路径 3 金额不符**：正确签名但金额少 1 分 → `('REJECTED','amount_mismatch')`；不能信前端 amount。
- **失败路径 4 只对总额**：漏单+多单可能总额恰好相等；必须按三分类逐笔查。
- **生产必须补**：接平台官方 SDK 验签/证书、公网 HTTPS、异步队列削峰、数据库事务锁与唯一索引落盘、告警和幂等过期策略。

#### C3 常见踩坑排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
|---|---|---|---|
| 对账差 1 分钱、两边总额不等 | 用 float 存钱 / 四舍五入 | `print(0.1+0.2)` 复现；查金额字段类型 | 改整数分(BIGINT)或 DECIMAL + 同存 currency |
| 同一回调重放发了两次券 | 无幂等键/先查再插有并发窗口 | 查 `webhook_events` 唯一键；看日志 event_id | `event_id UNIQUE` / `INSERT ... ON CONFLICT DO NOTHING` |
| 伪造回调变成已支付 | 没验签或先 io 再验签 | 打印 `hmac.compare_digest` 前后；签名重算 | 先验签 + 校金额 + 幂等，再用事务改订单 |
| 回调超时 5s 平台一直重试 | 处理里同步发券/发短信 | 日志看耗时；看重试队列 | 先快速 200 入队，异步处理；幂等兜底 |
| 对账只比总额漏了问题单 | 只对 sum 不对明细 | 按 order_no 做 set 差：漏/多/金额不符 | 三分类逐笔出清单 + 告警 |
| 多租户看到了别人订单 | 查询漏 `tenant_id` | 查 SQL WHERE / 看测试用例 | 全查询强制 tenant_id + 越权用例 |

#### C4 验收自测题（4 题，先答再看）

<details>
<summary>1. 0.1 + 0.2 == 0.3 为什么是 False？生产该怎么存钱？</summary>
**float 二进制无法精确表示 0.1/0.2**，结果是 0.30000000000000004。生产用**最小货币单位整数（分）的 BIGINT**或 DECIMAL，同时存 currency。设计取舍：整数快又精确；日元等零小数位币种要按单位换算。
</details>

<details>
<summary>2. 支付回调为什么「先验签 → 查金额 → 幂等 → 流水」不能换顺序？</summary>
不验签就能被伪造；不查金额可被 1 分钱买 1000 元；不幂等重放会重复发货；不记流水出事无法对账。应先验签（HMAC compare_digest），再以 DB 金额核对，然后唯一键幂等，最后记流水/改订单。
</details>

<details>
<summary>3. 同一事件 callback 第一次成功、第二次为什么是 DUPLICATE 而不是 OK？</summary>
`webhook_events.event_id` 是 PRIMARY KEY，第二次 INSERT 抛 IntegrityError → 返回 DUPLICATE（幂等成功），**不重复执行副作用**；应返回 200 让平台停止重试。
</details>

<details>
<summary>4. 对账：local={A:1000,B:500,C:800} / platform={A:1000,B:499,D:200}，怎么找差异？</summary>
漏单 C（本地有平台无）、多单 D（平台有本地无）、金额不符 B（1000 vs 999? 这里是 500 vs 499）。按 order_no 做集合差后再比金额，不能只比总额；输出三类清单存档告警。
</details>


## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 任何涉及钱的代码：**数据库存最小货币单位整数 `BIGINT` 分 + 币种**，价格一律服务端重算；支付回调遵循「先验签 + 再比金额分毫 + CAS `WHERE status='PENDING_PAY'` + 定时主动查单 + 每日 T+1 对账」。
2. Webhook 验签务必使用**原始未解析字节流 `raw_body`**（先 JSON 解析再 stringify 会导致键顺序变化验签必挂！），先落库去重秒回 200 再异步干活。
3. 大表导出 50 万行绝不能全量塞内存！用**游标分页流式写 CSV/XLSX 上传对象存储**，并对 `= + - @` 开头单元格转义防 Excel 公式注入；数据库时间一律存 **UTC**！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：支付回调没验签且没防重入导致被人伪造回调或重复发券、本地时间存 DB 遇到跨时区账期全乱、十万行 Excel 全放内存把服务 OOM。救火顺序：① 支付回调立刻加「验签 → 查金额 → 幂等锁 → 记流水」四重保险；② 时间一律存 UTC，展示时转时区；③ 导入导出改流式读写 + 异步任务。

### 三、随身工具箱与老手组合口诀
- Stripe CLI / 微信支付沙箱（本地转发回调事件与签名重放联调）
- Temporal / BullMQ / XXL-JOB（可靠分布式延迟任务与工作流编排）
- dbmate / Flyway（版本化管理财务与订单状态机 Schema 迁移）

> **组合用法口诀**：凡涉及钱和权益必有独立流水表与每日对账脚本 → Webhook 必先快速返回 `200` 再异步处理 → 多租户查询统一框架级强隔离 `tenant_id`。

### 四、「一招验真」带徒弟自检
- **通关动作**：模拟同一笔支付 Webhook 连续重放 3 次 + 篡改 1 分钱金额的伪造请求，验证你的代码全部正确拦截且最终余额/订单状态分毫不差。
