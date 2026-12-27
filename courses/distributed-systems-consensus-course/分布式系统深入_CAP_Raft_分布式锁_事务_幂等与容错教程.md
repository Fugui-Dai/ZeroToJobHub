# 分布式系统深入：CAP / Raft / 分布式锁 / 分布式事务 / 幂等与容错

> **官方权威文档直链**（适配基线：`Raft · etcd · Seata · Temporal · Martin Kleppmann DDIA 范式` · 核验 `2026-12`）：[Raft 共识可视化官网](https://raft.github.io/) · [Jepsen 分布式一致性测评](https://jepsen.io/) · [etcd 官方文档](https://etcd.io/docs/) · [Temporal 文档](https://docs.temporal.io/) · [AWS Builders' Library（重试/退避/幂等）](https://aws.amazon.com/builders-library/)
> *治学提醒：分布式系统最大的成本是复杂度。**能用单机 ACID 事务解决的问题，绝不要硬拆成跨库分布式事务！***

> **前置知识与本课定位**：请先学习 [《计算机网络、OS 与系统设计》](../network-os-sysdesign-course/计算机网络_OS_消息队列与系统设计深入教程.html) 与 [《分布式消息队列与搜索》](../mq-search-distributed/分布式消息队列与搜索引擎_Kafka_RabbitMQ_RocketMQ_ES教程.html)。本课讲透那些 **只在多台机器同时工作且随时可能断网/卡顿/宕机时才会爆发的硬核理论与工业解法**！

## 阶段一：分布式第一性原理（第 1–5 课）

### 第 1 课 `【核心必学】` 分布式计算八大谬误与“部分失败”
单机里函数调用要么成功要么崩；分布式网络调用有 **第三种结果：超时（未知！）**——对方可能压根没收到，也可能已经把钱扣了只是回包丢了！所以永远别问“怎么避免网络超时”，而要问 **“超时后怎么安全重试且不重复扣钱”**！

### 第 2 课 `【核心必学】` **时钟不可信**：NTP 跳变、单调时钟与逻辑时钟
- 两台服务器的物理墙上时间（`System.currentTimeMillis()` / `time.Now()`）永远存在偏差，甚至会因 NTP 校时**倒退**！
- **计耗时/算超时**必须用 **单调时钟（Monotonic Clock）**；判断跨节点事件先后顺序需要 **逻辑时钟（Lamport / Vector Clock）** 或数据库单调序列！

### 第 3 课 `【核心必学】` CAP 定理与更实用的 `PACELC`（面试防答偏！）
网络分区（`P`）**在真实广域网/机房中必然发生**，所以你不是“选 CA/CP/AP”，而是在 **`P` 发生时二选一**：保强一致 `C`（拒绝部分写入，如 Raft/etcd/ZooKeeper）还是保可用 `A`（继续响应允许暂不一致，如 DNS/购物车缓存）。**PACELC** 补充了无分区 `E` 时的真实日常权衡：低延迟 `L` vs 强一致 `C`！

### 第 4 课 `【核心必学】` 一致性模型谱系：线性一致 vs 顺序一致 vs 因果一致 vs 最终一致
- **线性一致（Linearizability，最强）**：一旦写入成功，全局所有后续读立刻看到最新值（代价高：跨节点 Quorum/RTT）。
- **读己之写（Read-your-writes）**：用户改完自己头像刷新必须看到新头像（最实用体验底线！）。
- **最终一致（Eventual）**：停止写入后过一会儿大家总会一致（如点赞数、搜索索引）。

### 第 5 课 `【核心必学】` 交互式选型器：本地事务 / Outbox / Saga / TCC / 2PC
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `consistency_tx_lab`。

## 阶段二：共识算法与分布式协调（第 6–10 课）

### 第 6 课 `【核心必学】` Raft 共识算法直觉拆解（Leader 选举 + 日志复制）
所有节点分 **Leader / Follower / Candidate**：
1. 任何写入只找 **Leader**，先追加到本地日志再并行发给 Follower；
2. 收到 **超过半数（Quorum = `N/2 + 1`）** 节点落盘确认才算提交（所以 3 节点容忍挂 1 台，5 节点容忍挂 2 台，**别部署 4 节点——和 3 节点一样只能挂 1 台！**）；
3. `Term`（任期号）确保新老 Leader 不会出现双主脑裂！

### 第 7 课 `【核心必学】` 分布式锁的残酷真相：Redis `SET NX PX` 为什么并不绝对安全？
假设进程 A 拿到锁后发生 **15 秒 GC 停顿（Stop-The-World）**，锁自动过期，进程 B 拿到锁开始写库，此时进程 A 苏醒继续写库——**两个进程同时修改了共享资源！**
- **真相**：Redis 锁适合 **防重复点击/效率优化**；若涉及**强正确性（账务/库存/抢占选主）**，必须配合 **数据库唯一约束 / 乐观版本号 / Fencing Token（单调递增令牌，由存储层拒绝过期令牌！）**！

### 第 8 课 `【核心必学】` 分布式锁安全实现 3 铁律
① 必须带过期 TTL 防持锁节点崩溃死锁；② Value 放随机 UUID，解锁时用 **Lua 脚本原子校验再删**（防误删别人的锁！）；③ 长任务配合看门狗续期（如 Redisson）。

### 第 9 课 `【核心必学】` 分布式全局唯一 ID 设计对比
| 方案 | 优点 | 坑 |
| :--- | :--- | :--- |
| **UUID v4** | 零协调、无中心 | 无序随机 → B+Tree 索引疯狂页分裂！ |
| **`UUID v7`（RFC 9562 新标准！）** | **时间戳前缀有序 + 全球唯一** | 128 位略宽，存储比 `BIGINT` 多 8 字节 |
| **Snowflake 雪花算法** | 64 位整数趋势递增、高性能 | **需处理时钟回拨** + JS 前端须转字符串防精度丢失！ |

### 第 10 课 `【核心必学】` 服务发现、心跳租约与防脑裂（Split-Brain）
理解 etcd / Consul / Nacos 的 Lease 租约机制；脑裂保护核心靠 **Quorum 多数派**（少数派分区自动拒绝写入）与 Fencing。

<details>
<summary>自测：为什么一个分布式集群部署 4 台 Raft 节点，容错能力其实并不比 3 台强？</summary>
Raft 多数派 Quorum 要求至少 floor(N/2)+1 节点存活。3 台需 2 台存活（容忍挂 1 台）；4 台需 3 台存活（依然只能容忍挂 1 台！），还平白多了一份网络复制开销。所以共识集群总是用奇数台（3 / 5）。
</details>

## 阶段三：分布式事务 4 大工业解法（第 11–15 课）

### 第 11 课 `【核心必学】` 2PC / XA 协议：为什么高并发互联网很少用？
协调者先 `Prepare`（所有参与者锁住数据库行等消息）再 `Commit/Rollback`。**致命伤**：锁持有时间横跨网络 RTT，吞吐暴跌；若协调者在阶段二挂机，参与者会一直阻塞卡死。

### 第 12 课 `【核心必学】` **最香的实用冠军：Transactional Outbox（事务发件箱 / 本地消息表）**
不搞跨库锁！在订单库**同一个本地事务**里同时做两件事：
1. `INSERT INTO orders (...)`；
2. `INSERT INTO outbox_events (event_id, payload, status='NEW')`。
随后后台 Relay（或 Debezium **CDC 读 Binlog**）把 `outbox_events` 可靠投递给 Kafka/下游 → 下游按 `event_id` **幂等消费**！简单、零性能黑洞、90% 场景通吃！

### 第 13 课 `【核心必学】` Saga 模式：长流程编排与反向补偿
把跨服务事务拆成 `T1 → T2 → T3`，若 `T3` 失败则按逆序执行补偿 `C2 → C1`（如“扣款失败→取消航班→释放酒店”）。注意：**补偿必须幂等、允许空补偿（未执行先收到回滚）与防悬挂（回滚后迟到的正向请求不再执行）！**

### 第 14 课 `【核心必学】` TCC（Try-Confirm-Cancel）：高并发资金预占神器
- **Try**：检查并**冻结**资源（如把余额 100 移入 `frozen=100`）；
- **Confirm**：确认扣减（要求绝对成功、幂等）；
- **Cancel**：释放冻结。代码侵入性强，仅用于**高并发金融/秒杀扣额**场景。

### 第 15 课 `【核心必学】` 最终一致性的“最后一公里”：异步对账
任何基于 MQ/Outbox/Saga 的分布式事务，都要配一道 **定时对账兜底任务**（扫超期悬而未决状态），做到 **万无一失可自愈**！

## 阶段四：弹性容错、幂等与流量治理（第 16–20 课）

### 第 16 课 `【核心必学】` 幂等键（`Idempotency-Key`）标准工业实现
客户端发 `POST /orders` 带随机 `Idempotency-Key: uuid` → 后端用数据库**唯一索引**锁住记录并缓存最终响应体；网络超时重试带同一个 Key 时，后端**直接返回上次保存的结果**，绝不建第二单！

### 第 17 课 `【核心必学】` **重试风暴（Retry Storm）** 如何把小抖动放大成全站雪崩？
假设 `A → B → C` 三层各有 3 次重试：C 稍慢，A 重试 3 次 × B 重试 3 次 = **9 倍流量砸向已经濒死的 C！**
**铁律**：① **只在最靠用户/调用链单层重试**；② 指数退避 + **Jitter 随机抖动**；③ 加 **Retry Budget（重试预算，如不超过正常流量的 10%）**！

### 第 18 课 `【核心必学】` 限流算法 4 兄弟与真实选型
- **固定窗口**：边界突刺（59 秒和 01 秒各打满一次 = 2 倍流量！）；
- **滑动窗口**：平滑准确；
- **令牌桶（Token Bucket，最常用）**：允许合理短期突发；
- **漏桶（Leaky Bucket）**：绝对平滑匀速流出（保护脆弱下游）。

### 第 19 课 `【核心必学】` 熔断器（Circuit Breaker）、舱壁隔离（Bulkhead）与降级
- **熔断**：下游错误率超过阈值直接“跳闸”（Closed → Open）快速失败，30 秒后 Half-Open 放少量探测请求验证恢复；
- **舱壁**：把慢接口（报表导出）和核心接口（下单）拆成**独立线程池/连接池**，防止慢接口耗尽全局资源拖死核心交易！

### 第 20 课 `【核心必学】` 缓存三大灾难（穿透/击穿/雪崩）与双删一致性真相
- **穿透**（查不存在的 ID）：布隆过滤器 + 缓存短 TTL 空对象；
- **击穿**（单热点 Key 过期瞬间被打穿）：互斥锁/SingleFlight 回源；
- **雪崩**（大批量同时过期）：TTL 加随机抖动 + 多级本地缓存；
- **更新正道**：**先更新数据库 → 再删除缓存**（别“先更新后更新缓存”，并发乱序必脏！）；若删除失败则靠 MQ/Canal 订阅 Binlog 重试删除。

## 阶段五：多活架构、背压与混沌验证（第 21–24 课）

### 第 21 课 `【核心必学】` 负载均衡算法与一致性哈希
轮询/加权/最少连接/一致性哈希（带虚拟节点，加减 1 台节点只迁移 `1/N` 缓存数据，不会引发全站缓存雪崩！）。

### 第 22 课 `【核心必学】` 同城双活 vs 异地多活（单元化 Set 架构）
按用户 ID 维度把流量路由到**各自独立单元（计算 + 缓存 + 分片库完整闭环）**，避免跨城写数据库导致几十毫秒 RTT 拖死交易。

### 第 23 课 `【核心必学】` 混沌工程与故障注入演练（验证容错不是 PPT）
在预发/受控生产环境模拟：丢包 20%、下游延迟 5s、干掉 1 个可用区节点、Redis 主从切换——**没演练过的容灾预案 = 没有预案！**

### 第 24 课 `【核心必学】` 架构权衡评审模板（如何写一份让 CTO 点头的 RFC）
写清：背景与量化目标（QPS/P99/SLA） → 2–3 个备选方案对比（含成本与运维复杂度！） → 故障模式与降级预案 → 数据迁移与回滚路径 → 可观测指标。

<details>
<summary>自测：更新用户资料时，为什么推荐“先更新 DB 再删缓存”而非“先改 DB 再改缓存”？</summary>
并发两个写请求 A(值=1) 和 B(值=2) 时，可能出现 DB 写入顺序 A→B（最终值 2），但缓存写入网络乱序 B→A（最终值 1），导致永久脏数据；改为“删除缓存”后下次读取会从 DB 拉最新值 2 自动纠正。
</details>

## 附录 A：核心概念一句话速查
- **Quorum**：至少 `N/2 + 1` 票确认，杜绝脑裂。
- **Fencing Token**：存储层拒收旧令牌，彻底根治 GC 停顿导致的锁失效覆盖写。
- **Outbox**：本地事务同时写业务表与消息表，兼得强原子性与高吞吐。
- **SingleFlight**：同进程内 1000 个并发请求查同一失效 Key，合并成 1 次回源 DB。

## 附录 B：配套阅读
- 向上对接 [《服务端性能调优与排障》](../backend-perf-troubleshooting-course/服务端性能调优_可观测性与线上排障实战_Profiling_GC_eBPF教程.html) 与 [《云架构与容灾》](../cloud-arch-iac-finops-course/云架构与基础设施实战_DNS_CDN_LB_VPC_Terraform_灾备_FinOps教程.html)。

### 附录 C：Transactional Outbox 事务发件箱最小 SQL + 幂等消费模板

```sql
-- 业务表与 Outbox 表在同一本地事务内原子提交，彻底避免「写库成功但发 MQ 失败」
CREATE TABLE orders (
  order_id    TEXT PRIMARY KEY,
  user_id     TEXT NOT NULL,
  amount_cent INTEGER NOT NULL CHECK (amount_cent > 0),
  status      TEXT NOT NULL
);

CREATE TABLE outbox_events (
  event_id    TEXT PRIMARY KEY,
  topic       TEXT NOT NULL,
  payload     TEXT NOT NULL,
  status      TEXT NOT NULL DEFAULT 'PENDING',
  created_at  TEXT NOT NULL
);

-- 消费端幂等去重表：同一 event_id 无论投递几次只处理一次
CREATE TABLE processed_events (
  event_id     TEXT PRIMARY KEY,
  processed_at TEXT NOT NULL
);
```

```python
def handle_payment_event(conn, event_id: str, order_id: str) -> bool:
    """幂等消费：先插 processed_events 唯一键，冲突说明已处理直接返回。"""
    cur = conn.execute(
        "INSERT OR IGNORE INTO processed_events(event_id, processed_at) VALUES (?, datetime('now'))",
        (event_id,),
    )
    if cur.rowcount == 0:
        return False  # 重复投递，安全跳过
    conn.execute(
        "UPDATE orders SET status = 'PAID' WHERE order_id = ? AND status = 'PENDING'",
        (order_id,),
    )
    conn.commit()
    return True
```

## 附录 D：五级阶梯通关实验（可跑 · 可验）

前面 24 课把名词讲清楚了；下面的 4 个实验让你有「我做过、能讲」的证据。全部只用 Python 标准库。

### 阶梯 1（零基础 → 入门）：3 行算出几个节点才能容忍几台挂

```python
def quorum(n: int) -> int:
    return n // 2 + 1

for n in (3, 4, 5, 7):
    print(n, "节点 → 多数派", quorum(n), "，可容忍挂", n - quorum(n), "台")
```

预期：`3 → 2 可容忍 1`、`4 → 3 可容忍 1`（4 台并不比 3 台强！）、`5 → 3 容忍 2`、`7 → 4 容忍 3`。
**验收**：不看答案说出「为什么共识集群爱用奇数台」。

### 阶梯 2（入门 → 进阶）：给事件排个逻辑顺序（Lamport 时钟）

```python
def lamport(events):
    t = 0
    out = []
    for e in events:
        t += 1          # 每发生一个本地事件，时钟 +1
        out.append((e, t))
    return out

for e, t in lamport(["下单", "扣库存", "写消息"]):
    print(e, t)
```

**验收**：说出「两台电脑的墙钟同一毫秒怎么办」「为什么不能用物理时间给分布式事件排序」；能画出 3 个事件的全序。

### 阶梯 3（进阶 → 深入）：用唯一约束做幂等（别再靠 if 查询）

```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE idem(k TEXT PRIMARY KEY, v TEXT)")

def handle(key, value):
    try:
        conn.execute("INSERT INTO idem(k, v) VALUES(?, ?)", (key, value))
        return "created"
    except sqlite3.IntegrityError:
        return "duplicate → 直接返回第一次的结果"

print(handle("order-1", "ok"))   # created
print(handle("order-1", "ok"))   # duplicate → 直接返回第一次的结果
```

**验收**：解释「为什么先 SELECT 再 INSERT 在并发下不行」「幂等键存哪、TTL 多长、冲突返回 200 还是 409」；再用同表写一条 `outbox` 的 SQL 练习（见附录 C）。

### 阶梯 4（深入 → 精通）：写一份能跑的故障注入演练单

| 项 | 填写 |
|---|---|
| 注入什么 | 下游超时 / 重复消费 / 丢响应 / 锁过期 |
| 在哪注入 | 本地 docker、单测里 mock，还是预发 |
| 预期现象 | 错误率、延迟、重试量、是否数据错乱 |
| 如何判定成功 | 从日志/指标里读到什么（具体字段和阈值） |
| 结果与复盘 | 修复前后对比；哪些没有验证（写 `未验证`）|

**验收**：亲手跑 1 个重复消费 + 1 个超时，贴一份日志；说不清止损方案就只能算「进阶」。做不到就如实写「当前最高：进阶」。

---

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 遇到跨服务超时别以为“肯定失败了”，它可能是“**对方已扣款但回包丢了**”！一切写操作先设计 `Idempotency-Key` 幂等，再谈安全重试。
2. Redis 分布式锁不是银弹：GC 停顿或主从切换可能导致锁失效双写；**凡涉钱与强一致，务必靠存储层唯一约束 / 乐观版本号 / Fencing Token 兜底！**
3. 重试必带 **指数退避 + 随机 Jitter** 且**只在调用链单层重试**（A→B→C 各重试 3 次 = 9 倍雪崩风暴！）；共识集群永远部署奇数节点（3 / 5，别用 4！）。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：拿普通 `SETNX` 没加唯一值和续期当分布式锁，GC 停顿后两台机器同时进临界区双扣款；把分布式事务误当零成本套在所有小接口。救火顺序：① 能单库事务解决绝不上分布式事务；② 分布式锁仅用于降耗而非唯一正确性保证（底层 DB 必挂唯一键/乐观锁兜底）；③ 跨服务一致性优先 Outbox + 异步幂等重试。

### 三、随身工具箱与老手组合口诀
- raft.github.io（交互可视化秒懂 Leader 选举与日志复制）
- Debezium + Outbox（零跨库锁实现高可靠最终一致）
- toxiproxy / Chaos Mesh（本地注入延迟/断网演练容错预案不是 PPT）

> **组合用法口诀**：核心写链路先画失败分支（网络超时≠对方失败！）→ 幂等键 + Outbox 表 + 对账兜底组成黄金铁三角 → 用 Chaos 断网/延迟测试验活。

### 四、「一招验真」带徒弟自检
- **通关动作**：用一张纸画清“A 扣完库，调 B 超时，但其实 B 已经成功执行”时，你的接口靠什么机制防止重发请求扣两次钱或漏掉状态。
