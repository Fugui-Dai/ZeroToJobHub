# 业务后端核心实战：支付对账 / 异步任务 / Webhook / 导入导出 / 时区与多租户

> **官方权威文档直链**（适配基线：`WeChat Pay API v3 · Stripe Webhooks · Cron/Queue · IANA TZ` · 核验 `2026-12`）：[微信支付 API v3 文档](https://pay.weixin.qq.com/doc/v3/merchant/4012062524) · [Stripe Webhooks 最佳实践](https://docs.stripe.com/webhooks/best-practices) · [支付宝开放平台文档](https://opendocs.alipay.com/) · [IANA 时区数据库](https://www.iana.org/time-zones) · [OWASP 文件上传安全](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)
> *合规提示：涉及真实资金的系统严禁跳过**服务端金额复算、签名验真、沙箱测试与每日对账**；前端传来的价格、折扣、支付成功状态**一律不可信**！*

> **前置知识与本课定位**：请先掌握任意一门后端语言、SQL 与 [《认证授权》](../auth-security-iam-course/服务端认证授权与身份安全_Session_JWT_OAuth21_OIDC_RBAC教程.html)。学校与基础课只教 CRUD，而公司真正每天让你写、写错就要赔钱的，正是本课这些 **“教科书不教但上线必用”的业务工程模式**！

## 阶段一：资金、订单状态机与防超卖（第 1–6 课）

### 第 1 课 `【核心必学】` 金钱存储铁律：永远别用 `float / double` 算钱！
在计算机 IEEE-754 二进制浮点里，连最简单的 `0.1 + 0.2` 都等于 **`0.30000000000000004`**！拿 `float` 记账，跑 1 万笔退款和优惠券分摊就会凭空多出/少掉几分钱，财务月底对账直接炸锅！
- **正道 2 选 1**：① **最小货币单位整数 `BIGINT`**（人民币/美元存“分” `¥19.90 → 1990`，微信支付 API v3 全用它！）；② **定点数 `DECIMAL(18, 4)`**（适合涉汇率/单价精确到厘的场景）。
- **多币种防坑**：永远同时保存 **`currency` 币种字段**（如 `CNY / USD / JPY`）——**日元 `JPY` 与韩元 `KRW` 没有小数位（无“分”），盲目 `÷ 100` 会直接把价格砍掉 100 倍！**

### 第 2 课 `【核心必学】` 订单状态机设计（杜绝“已取消订单突然变已支付”！）
新手写 `UPDATE orders SET status = 'PAID' WHERE order_no = ?`，遇上“用户刚取消订单 0.1 秒后延迟的支付成功回调抵达”或“退款完成后旧回调重发”，直接把 `REFUNDED / CLOSED` 覆盖回 `PAID` 导致白白发货亏钱！
- **工程铁律**：把合法流转画成状态机（如 `PENDING_PAY → PAID → SHIPPED → COMPLETED`，或 `PENDING_PAY → CLOSED`），每条更新 SQL 强制带 **前置状态 CAS 条件**（乐观锁！）：
```sql
UPDATE orders
SET status = 'PAID', paid_at = NOW(), version = version + 1
WHERE order_no = ? AND status = 'PENDING_PAY';
-- 务必检查受影响行数 affected_rows == 1 才准执行后续发货/开通会员！
-- 若 affected_rows == 0：查当前状态——若已是 PAID 则幂等返回成功；若是 CLOSED 则触发异常退款告警！
```

### 第 3 课 `【核心必学】` 防止库存超卖与“下单扣还是支付扣”
商品只有 `10` 件，双十一瞬间涌进 `100` 人同时点击下单，用“先 `SELECT stock` 判断 > 0 再 `UPDATE stock = stock - 1`”在并发下 100% 卖出 30 件超卖赔违约金！
- **方案 A（下单预占 + 超时释放，电商主流）**：一条原子 SQL `UPDATE sku SET stock = stock - ? WHERE id = ? AND stock >= ?`（依赖 InnoDB 行锁 + `affected_rows == 1` 判定抢到！），15 分钟未支付自动关单加回库存。
- **方案 B（超级热点秒杀）**：Redis Lua 脚本原子预扣库存 + 发 MQ 异步建单 + 数据库最终兜底（详见 [《分布式系统深入》](../distributed-systems-consensus-course/分布式系统深入_CAP_Raft_分布式锁_事务_幂等与容错教程.html)），绝不让 10 万并发直接打穿 MySQL 单行锁！
- **选型对比**：“拍下减库存”体验稳、防付完钱没货；“付款减库存”防恶意占坑不付款（常配合限购与极短锁库时间折中）。

### 第 4 课 `【核心必学】` 互动演练：支付回调乱序、重复与掉单补偿
先在下面交互实验台亲自模拟一遍“重复投递 / 伪造金额 / 回调丢失”，把状态机和补偿直觉刻进脑子里：

<!-- WIDGET:payment_webhook_lab -->

### 第 5 课 `【核心必学】` 微信 / 支付宝 / Stripe 支付接入 5 条血泪铁律
1. **价格永远服务端查库重算**：前端只准传 `sku_id + count + coupon_id`，绝不信前端传来的 `amount=0.01`！
2. **回调必须先验签再核金额**：用平台公钥验证原始报文签名与时间戳防伪造重放，并逐分核对 `out_trade_no` 与**实付金额 == 数据库应收金额**（多/少 1 分立刻告警拒发！）。
3. **回调处理必须幂等**：网络抖动时支付平台一定会重复推送多次，重复通知绝不能发两次会员或加两次余额！
4. **主动查单补偿（兜底防掉单）**：发版重启刚好错过回调怎么办？定时任务扫“超过 2 分钟仍 `PENDING_PAY`”的订单主动调平台查单 API 追平！
5. **每日自动对账（T+1）**：拉平台交易账单与本地 `payment_tx` 逐笔比对（抓长款/短款/金额差，详见 [《微信支付与支付宝支付全端接入实战》](../wechat-alipay-payment-course/微信支付与支付宝支付全端接入实战_手机端_电脑端_验签_退款与对账教程.html)）。

### 第 6 课 `【核心必学】` 退款、部分退款与不可变财务流水（双录记账思维）
绝对不要只建一个可变字段 `users.balance` 做 `balance = balance - 100`——一旦某天客户投诉“我昨天少了 50 块去哪了”，你连根毛都查不出来！
- **不可变流水表 `ledger_entries`（只准 `INSERT` 追加，严禁 `UPDATE / DELETE`！）**：每笔变动必须记录 `entry_id`、`account_id`、`before_fen`、`delta_fen`（正进负出）、`after_fen`、`biz_type`（`ORDER_PAY / REFUND / ADJUST`）和 **全局唯一业务单号 `biz_no`（天然防重入！）**。
- **部分退款铁律**：同一事务锁住原支付单并校验 **`累计已退金额 + 本次退款金额 ≤ 实付金额`**，每笔退款生成独立唯一 `out_refund_no`！

<details>
<summary>自测：支付回调接口收到微信/Stripe 通知时，先改订单状态还是先验签、核对金额？</summary>
必须先验证平台签名与时间戳合法性 → 再比对回调订单号与实付金额是否完全等于库中应付金额 → 再在事务内用 WHERE status = 'PENDING_PAY' 做幂等 CAS 更新！顺序错一步就可能被伪造 1 分钱刷走万元商品。
</details>

## 阶段二：异步任务、延迟队列与定时调度（第 7–11 课）

### 第 7 课 `【核心必学】` 什么时候必须异步？（别让用户转圈等 30 秒！）
同步 HTTP 接口只适合 **< 200ms** 的核心读写；凡涉及发邮件、发短信、生成 PDF/Excel、视频转码、调用慢速大模型 API、同步第三方 CRM——全部遵循 **“落库任务表/入队 → 立即返回 `202 Accepted` + `job_id` → 后台 Worker 异步执行 → 前端轮询/SSE/WebSocket 查进度！”**
- 这样做的好处：① 彻底释放 Web 线程/连接池防雪崩；② 失败了可独立重试不拖累主下单事务；③ 支持削峰填谷平滑应对流量暴涨。

### 第 8 课 `【核心必学】` 优雅处理任务重试：指数退避 + 抖动 + 死信队列（DLQ）
外部依赖挂掉 30 秒时，死循环每秒狂试只会把对方彻底打死！
- **标准退避公式**：`delay = min(max_delay, base * 2^attempt) + random_jitter`（如 `2s → 4s → 8s → 16s`，加随机抖动防止 1000 个任务同一秒醒来共振！）。
- **先分类再重试**：`429 / 503 / 网络超时` 属于可重试瞬时故障；**参数格式错、余额不足、账号已注销** 属于永久性错误，重试 100 次也必败，直接标记失败！
- **死信队列（DLQ）**：超过最大重试次数（如 5 次）的消息转入 DLQ 并推告警，排查修好 Bug 后支持人工/脚本一键安全重放。

### 第 9 课 `【核心必学】` 分布式定时任务：为什么多实例部署不能直接开本地 Cron？
开发期单台机器跑 `@Scheduled("0 0 9 * * ?")` 一切正常；一上 K8s 扩成 **3 个副本容器**，第二天早上 9 点每个客户都收到 **3 条催缴短信 / 扣 3 次续费**，直接投诉炸锅！
- **正道 3 选 1**：① 轻量中小项目用 **PostgreSQL `FOR UPDATE SKIP LOCKED`** 或 Redis 分布式租约锁抢占执行权；② 中型服务用 **BullMQ / Celery Beat 单调度节点** 或 **XXL-JOB** 统一调度；③ 复杂多步编排用 **Temporal**！

### 第 10 课 `【核心必学】` 延迟任务 4 种落地姿势（如“15 分钟未支付自动关单”）
| 方案 | 优点 | 坑与适用体量 |
| :--- | :--- | :--- |
| **扫表轮询（Indexed Poll）** | **最简单可靠、重启不丢！** | 建 `(status, expire_at)` 联合索引分批扫，中小体量首选！ |
| **Redis ZSet（score=到期戳）** | 毫秒级延迟精准 | 需防消费丢消息 + Redis 持久化告警 |
| **MQ 延迟/定时消息** | 天然削峰解耦（RocketMQ 等） | 不同 MQ 延迟粒度/最大时长限制不同 |
| **工作流引擎 Temporal** | **超长周期（7 天/30 天）与补偿王者** | 运维成本相对较高，复杂业务超值 |

### 第 11 课 `【核心必学】` 优雅处理外部依赖超时、限流与邮件/短信模板防轰炸
- **零裸请求铁律**：任何对外 HTTP 调用（短信/支付/邮件/AI）**必须显式设置 `connect_timeout`（如 2–3s）+ `read_timeout`（如 5–10s）**！缺超时一个卡死的第三方能把你全部工作线程吃光！
- **短信验证码防刷护城河**：单手机号 `60s` 冷却 + 日上限（5–10 条）+ 同 IP/设备限流 + 发送前必过行为/图形验证码 + 监控日账单超阈值告警——没配这些，黑产一夜能刷爆你几万块短信费！

## 阶段三：Webhook 设计、投递与接收双视角（第 12–15 课）

### 第 12 课 `【核心必学】` 当你是 Webhook 发送方：签名 + 重试 + 事件 ID
对接 B 端客户系统时，主动推送事件通知必须做到可验伪、可去重、可追溯：
```http
POST https://customer.example.com/webhooks
X-Event-Id: evt_01JXYZ...
X-Timestamp: 1798288000
X-Signature: sha256=HMAC_SHA256(secret, timestamp + "." + raw_body)
```
- 给每个事件附带全局唯一 `event_id`；要求对方 **5 秒内返回 `2xx`**（别等对方干完慢业务！）；失败按指数退避持续重试（如 24 小时内最多 8–10 次）；控制台务必提供 **投递日志与“一键重发”按钮**，极大降低售后联调成本！

### 第 13 课 `【核心必学】` 当你是 Webhook 接收方：先验原始体 + 秒回 200 + 异步处理
**90% 新手必踩的头号大坑**：在 Express/FastAPI/Spring 里让框架自动把请求体解析成 JSON 对象，然后再 `JSON.stringify(obj)` 去验签——**哪怕键顺序变了一位或少了个空格，HMAC/RSA 签名立刻验证失败！**
- **标准接收 4 步**：① 读取原始字节流 **`raw_body`** 验签（必须用恒定时间比较 `hmac.compare_digest` 防时序攻击！）；② 将 `event_id` 插入去重表（`UNIQUE` 冲突直接秒回 `200`）；③ 立刻回 `200 OK` 告知发送方停止重试；④ 把载荷丢给后台 Worker 慢慢跑真实业务！

### 第 14 课 `【核心必学】` 回调安全防护：防 SSRF、防重放与密钥无缝轮换
- **防 SSRF（服务器请求伪造）**：只要允许客户自己填 Webhook URL，**必须严格限制仅 `https://`，DNS 解析后封禁一切内网与回环 IP**（`127.0.0.0/8`、`10.0.0.0/8`、`172.16.0.0/12`、`192.168.0.0/16`、以及致命的云元数据地址 **`169.254.169.254`**！），且禁用自动跟随重定向跳进内网！
- **防重放攻击**：验签同时校验 `|now - X-Timestamp| <= 300 秒`（5 分钟窗口）；
- **无痛密钥轮换**：支持 **双 Secret 过渡期**（24 小时内同时接受新旧两把签名），防止一换密钥全网客户回调瞬间断流！

### 第 15 课 `【核心必学】` 对接第三方 API 的抗脆弱封装（适配器 + 沙箱 + 录制回放）
绝不要把微信支付、Stripe、阿里云短信或物流公司的私有字段名（如 `wx_errcode`、`trade_state`）到处散落在核心订单代码里！抽一层薄薄的 **Adapter 防腐层**，对外只暴露你自己干净的领域接口；同时预留沙箱开关和Mock 录制回放能力，将来换供应商时只改 1 个适配器文件！

## 阶段四：大文件导入导出、报表与搜索体验（第 16–19 课）

### 第 16 课 `【核心必学】` 导出 50 万行 Excel 为什么把后端 OOM 崩了？
因为你写了同步 `SELECT * FROM orders` 一次把 50 万行全拽进 JVM/Python 内存，再拼一整棵 DOM `.xlsx` 树——单次导出吃掉 `4 GB` 内存直接引发 OOM Killer 干死整台业务容器！
- **生产级导出 4 步正道**：① 走 **异步任务**（点完弹出“正在后台生成，完成后可下载”）；② 用 **键集游标分页**（`WHERE id > last_id ORDER BY id LIMIT 2000`）分批拉取并**流式写入 CSV 或 Streaming XLSX（如 EasyExcel / openpyxl write_only）**；③ 写完上传对象存储 OSS/S3，下发带短有效期（如 24h）的 **预签名下载链接**；④ **防 CSV 公式注入**：任何以 `= / + / - / @` 开头的文本单元格前置单引号 `'` 转义，防止财务双击打开 Excel 触发恶意宏公式！

### 第 17 课 `【核心必学】` 大批量 Excel/CSV 导入：校验报告与分批事务
最反人类的设计是：用户好不容易整理好 `10,000` 行商品表上传，第 `8,742` 行漏填了个价格，系统直接回一句冷冰冰的 **“导入失败：格式错误！”**！
- **友好稳健做法**：先落对象存储 → 后台流式逐行校验（区分必填/类型/业务唯一性）→ 分批（每 500 行）事务写入合法行 → 最终出具清晰报告：“**成功 9,980 条，失败 20 条**”，并附一份**可下载错误明细 CSV**（精确写明 `第几行 / 哪一列 / 错误原因`）！

### 第 18 课 `【核心必学】` 深度分页性能优化：告别 `LIMIT 1000000, 20`！
用户或爬虫翻到第 50,000 页时，`SELECT * FROM orders ORDER BY id DESC LIMIT 1000000, 20` 会强迫数据库先从索引树扫描并回表排序 `1,000,020` 条记录，再痛苦地扔掉前面 `100 万` 条！
- **工业标准解法：键集/游标分页（Keyset Pagination）**
  ```sql
  -- 传入上一页最后一条的 (created_at, id)，永远走联合索引精确跳跃！
  SELECT id, order_no, amount_fen, created_at
  FROM orders
  WHERE (created_at, id) < (?, ?)
  ORDER BY created_at DESC, id DESC
  LIMIT 20;
  ```
  无论翻到第 1 页还是第 10 万页，耗时永远稳定在 **`1–5 ms`**！（若业务需要“跳到第 38 页”页码，通常限制最大翻页深度如 100 页并引导用筛选/搜索缩范围！）

### 第 19 课 `【核心必学】` 软删除（`deleted_at`）与唯一索引冲突巨坑
几乎所有团队都踩过这个经典坑：给 `users` 表建了 `UNIQUE(email)` 并加了 `deleted_at` 软删除；结果客户 `a@b.com` 注销账号后，一个月后重新用 `a@b.com` 注册——数据库直接炸出 **`Duplicate entry 'a@b.com'`**！
- **两大优雅根治法**：
  1. **PostgreSQL（最爽！）**：直接建 **部分唯一索引** `CREATE UNIQUE INDEX uk_active_email ON users(email) WHERE deleted_at IS NULL;`；
  2. **MySQL 8 / 通用方案**：改用 **归档表**（删除时 `INSERT` 进 `users_archive` 再真实 `DELETE` 主表！），或者用 **生成列**（未删时映射真实邮箱、已删置 `NULL`，因唯一索引不冲突多个 `NULL`）！

## 阶段五：时间、国际化、审计与多端兼容（第 20–24 课）

### 第 20 课 `【核心必学】` 时区与时间铁律：数据库永远存 `UTC`！
系统刚卖到新加坡或美国，立刻冒出“昨天 23 点下的单算成今天业绩、账单整整差 8 小时、夏令时那天定时任务少跑 1 小时”！
- **全栈时间 3 条铁律**：① 服务器 OS、Docker 容器、数据库连接池与字段全部统一 **`UTC`**（PG 首选 **`TIMESTAMPTZ`**，MySQL 推荐 UTC `DATETIME(3)` 或 `BIGINT` 毫秒戳）；② **只在前端/报表最终展示给用户那一刻**，按用户所属 **IANA 标准时区名**（如 `Asia/Shanghai`、`America/New_York`）转换；③ **绝不要硬编码 `+08:00` 或手动加减 `3600` 秒计算跨夏令时日期！**

### 第 21 课 `【核心必学】` 国际化（i18n）、Unicode（Emoji 占 4 字节）与排序
- **MySQL 字符集铁律**：新建库表一律 **`utf8mb4`** + `utf8mb4_0900_ai_ci`（老遗留 `utf8` 最多只存 3 字节，用户昵称带一个 `😊` Emoji 写入直接报 `Incorrect string value`！）；
- **错误码契约**：后端返回稳定机器码（如 `{ code: "ERR_INSUFFICIENT_BALANCE", params: { need: 100 } }`），不要写死中文文案，前端按当前语言包优雅翻译渲染！

### 第 22 课 `【核心必学】` 操作审计日志与数据变更追溯
后台管理员“谁把 VIP 商品价格从 `999` 改成了 `0.99`？”——没有审计日志只能大家大眼瞪小眼背锅！
- **高危操作（改价、退款、导出明细、角色授权、删数据）必记 8 字段**：`actor_id`、`actor_ip`、`action`、`target_type / target_id`、`before_json`、`after_json`（**务必脱敏密码、Token、完整手机号与身份证！**）、`request_id`（串联全链路日志）、`created_at (UTC)`，并且只允许追加写入防篡改！

### 第 23 课 `【核心必学】` API 版本演进与灰度发布兼容原则
手机 App 用户不会在同一天全员更新！后端接口升级必须遵循 **“只增不删、向后兼容（Expand & Contract）”**：
- **安全变更**：新增可选响应字段、新增带默认值的可选入参；
- **破坏性变更（严禁直接上线！）**：删旧字段、改字段类型（如 `int → string`）、改枚举语义。若确需重构，必须起新路径 `/api/v2/` 或版本头，保留旧版本足够长的过渡期并监控旧版调用流量归零后再下线！

### 第 24 课 `【核心必学】` 业务后端上线前 CheckList（20 条防赔钱自检）
上线前拉上开发 + 测试 + 负责人逐条打钩，划掉一条少赔十万：
- **资金与订单（1–6）**：金额存整数分/`DECIMAL` 含币种 · 价格服务端重算 · 订单状态机 CAS 防回滚 · 库存原子扣减防超卖 · 支付回调验签+核金额+幂等+主动查单+T+1 对账 · 不可变双录流水表。
- **异步与外部调用（7–12）**：慢操作异步返回 `202` · 指数退避+Jitter+DLQ · 多实例定时任务加分布式锁 · 所有外部 HTTP 设连接/读超时 · 短信验证码限流防刷 · Webhook 验 `raw_body` 并防 SSRF。
- **数据、时间与兼容（13–20）**：大导出流式写防 OOM 与 CSV 注入 · 导入输出逐行错误明细 · 深度分页改键集游标 · 软删除处理唯一索引冲突 · 全栈 `UTC` + IANA 时区 · MySQL `utf8mb4` · 敏感操作审计脱敏 · API 向后兼容与多租户 `tenant_id` 全链路隔离！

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
