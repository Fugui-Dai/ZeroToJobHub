# 分布式系统深入：CAP / Raft / 分布式锁 / 分布式事务 / 幂等与容错


> *治学提醒：分布式系统最大的成本是复杂度。能用单机 ACID 事务解决的问题，绝不要硬拆成跨库分布式事务！*

> 前置知识与本课定位：请先学习 [《计算机网络、OS 与系统设计》](../network-os-sysdesign-course/计算机网络_OS_消息队列与系统设计深入教程.html) 与 [《分布式消息队列与搜索》](../mq-search-distributed/分布式消息队列与搜索引擎_Kafka_RabbitMQ_RocketMQ_ES教程.html)。本课讲透那些 只在多台机器同时工作且随时可能断网/卡顿/宕机时才会爆发的硬核理论与工业解法。

## 阶段一：零基础 · 分布式第一性原理（第 1–5 课）

### 第 1 课 `【核心必学】` 分布式计算八大谬误与“部分失败”
单机里函数调用要么返回成功、要么抛异常崩掉，结果非黑即白；分布式网络调用存在极其讨厌的 第三种结果：超时（未知状态）——对方可能压根没收到请求，也可能已经把钱扣了、把库存减了，只是回包在半路丢了。
- 工程师思维转折：初级开发老问“怎么把网络超时降到 0%”（答案：不可能，光纤会被挖断、交换机会丢包、GC 会停顿）；资深架构师永远先问 “万一超时重试，怎么保证绝对不重复扣钱、不建两笔订单？”
- 经典八大谬误速记：网络不可靠、延迟不为零、带宽有限、网络不安全、拓扑会变、不止一个管理员、传输有成本、网络不同质——凡是把 RPC 当本地函数直接调用的系统，迟早在线上爆事故。

#### 把本课放进真实生产：可验证的工程闭环

把八大谬误变成设计评审问题：调用是否可能超时但成功、消息是否重复、时钟是否一致、节点是否异构，以及这些情况如何被状态机和对账兜底。


#### 分布式系统最小实验环境与配置清单

- **建议环境**：Docker Compose 启动 3 节点本地集群（模拟网络延迟/分区/节点宕机）；关注核心配置项：选举超时、心跳间隔、租约 TTL、幂等键表与补偿任务队列。


> **主流开发工具 / IDE**：推荐使用 **VS Code（Remote-SSH / YAML / Docker / Git 扩展）** 或 **JetBrains 系列 IDE**，**勿用系统记事本编写代码与配置**。

### 第 2 课 `【核心必学】` 时钟不可信：NTP 跳变、单调时钟与逻辑时钟
- 墙上时钟（Wall Clock）会骗人。 两台服务器的 `System.currentTimeMillis()` / `time.Now()` 永远有几毫秒到几百毫秒的漂移，甚至在 NTP 校时瞬间直接倒退（导致“结束时间 < 开始时间”引发负耗时或雪花 ID 冲突！）。
- 两类时钟各司其职：
  1. 测耗时 / 算超时：必须使用 单调时钟（Monotonic Clock）——如 Go `time.Since`、Java `System.nanoTime()`、Python `time.monotonic()`，保证只往前走绝不回退。
  2. 排跨节点事件先后顺序：使用 逻辑时钟（Lamport Clock / Vector Clock） 或中心数据库的单调递增序列号（LSN / Transaction ID）。

#### 把本课放进真实生产：可验证的工程闭环

墙钟用于排序会发生跳变，经过时间应使用单调时钟；逻辑时钟帮助表达因果，物理时钟只能配合误差边界，不能独自决定资金顺序。

### 第 3 课 `【核心必学】` CAP 定理与更实用的 `PACELC`（面试防答偏）
新手背八股常说“MySQL 是 CA、Redis 是 AP”——面试官一听就知道没踩过真坑！
- 真相 1：只要跨机器走网络，网络分区（`P`）就必然发生，不存在“不选 P 只选 CA”的分布式系统（CA 本质是单机！）。
- 真相 2：CAP 只讲了“断网分区 `P` 时怎么办”——保强一致 `C`（少数派分区拒绝写入，宁可报错也不产生分叉数据，如 Raft/etcd/ZooKeeper）还是保可用 `A`（两边各自接受写入，恢复后再冲突合并，如 DNS/购物推荐）。
- 更贴近日常的 `PACELC`：即使没断网（Else），你依然要在 低延迟（`L`） 和 强一致（`C`） 之间做权衡（例如多机房同步等待多数派落盘 = `C` 更稳但更慢；本地写完异步复制 = `L` 更快但可能丢最近几毫秒数据）。

#### 把本课放进真实生产：可验证的工程闭环

CAP 只在网络分区时讨论一致性与可用性取舍，PACELC 还提醒无分区时延迟与一致性也冲突；先说明业务不变量再选数据库。

#### 深度补强：BASE 不是“放弃一致性”

- ACID 强调原子性、一致性、隔离性和持久性，适合一个数据库事务内的强约束；BASE 是分布式系统里常见的一组取舍：Basically Available（基本可用）、Soft state（软状态）和 Eventually consistent（最终一致）。
- 它的意思不是“不要一致性”，而是承认跨网络、跨服务的原子提交代价很高，在可接受的时间窗口内允许副本或服务状态暂时不同步，通过重试、补偿、对账和幂等让系统最终收敛。

- 基本可用通常意味着故障时保留核心能力或降级，而不是永远返回成功：推荐服务可以暂时只返回缓存，支付服务可以拒绝非关键查询但保证扣款正确；软状态表示中间状态可以被观察到、需要被协调，不是数据库事务里瞬间完成；最终一致则要求给出收敛条件和最大可接受延迟。
- 电商下单后库存、积分、物流状态可能在不同时间更新，但订单状态机、库存预占和退款规则必须明确，不能把“最终一致”当成不设计补偿的借口。

可以把 BASE 当成一份契约来写：

| 问题 | 需要写清楚的内容 |
|---|---|
| 允许什么中间状态 | 已支付未发货、已扣款待入账等状态及可见性 |
| 多久收敛 | 消息重试、补偿任务、对账周期与超时上限 |
| 失败如何恢复 | 幂等键、死信重放、人工干预和回滚边界 |
| 用户看到什么 | 处理中、稍后刷新、幂等重试提示 |

- BASE 常与 CAP/PACELC 一起讨论：网络分区时选择可用性和延迟，就要接受某些副本暂时不一致；分区恢复后如何修复才是工程重点。 它不是一种协议，也不是 NoSQL 的专利；关系数据库多副本、缓存、消息队列和微服务都可能采用最终一致。
- 设计时要写清楚“哪条业务不变量必须强一致”（如账户余额不允许负）、哪些只是展示状态可以延迟，再选择本地事务、Outbox、Saga、TCC 或人工对账的组合。
### 第 4 课 `【核心必学】` 一致性模型谱系：线性一致 vs 顺序一致 vs 因果一致 vs 最终一致
从强到弱认清这 4 档，架构选型才不会过度设计或坑坏用户：
- 线性一致（Linearizability，最强）：表现得像全球只有唯一一份数据副本，任何写一旦返回成功，此后全局任何节点的读都必须立刻看到新值（代价高：需要 Raft/Paxos Quorum 协调，适合选主、扣余额）。
- 读己之写（Read-your-writes）：你改完自己头像/发完帖子，自己刷新必须立刻看到（哪怕别人晚 1 秒看到也无所谓——常见做法是用户写完短时间内把自己路由到主库读）。
- 因果一致（Causal Consistency）：确保“提问”永远出现在“回复”前面，允许无关并发事件乱序。
- 最终一致（Eventual Consistency）：停止写入后过一会儿所有副本总会追平（点赞数、搜索索引、报表汇总最香，吞吐最高成本最低）。

#### 把本课放进真实生产：可验证的工程闭环

一致性不是越强越好：展示数据可最终一致，库存与支付状态必须明确线性化或串行化范围，并把业务不变量写出来。

### 第 5 课 `【核心必学】` 交互式选型器：本地事务 / Outbox / Saga / TCC / 2PC
**一句话：交互式选型器：本地事务 / Outbox / Saga / TCC / 2PC。**

做架构评审别凭感觉选方案——点下面模拟器按“跨库与否、延迟要求、资损敏感度”一键看推荐解法与避坑提醒：

<!-- WIDGET:consistency_tx_lab -->

#### 把本课放进真实生产：可验证的工程闭环

选型第一步是确认能否用单库事务解决；只有跨服务、长流程或外部副作用无法纳入同一事务时，再比较 Outbox、Saga、TCC 与 2PC 的成本。

- 本地事务、Outbox、Saga、TCC、2PC 解决不同范围的一致性问题。
- 单个数据库内优先用本地 ACID 事务，简单可靠；跨服务但只要求最终一致时，Outbox 把业务数据和待发事件写在同一本地事务，再由投递器发到消息队列，消费方幂等处理；Saga 把长流程拆成一系列本地事务，每步有补偿动作，适合订单/支付/库存等无法长时间持锁的流程，但补偿可能失败且中间态可见，需要业务接受；TCC 是 Try-Confirm-Cancel 三阶段预留业务资源，隔离性较好但对每个参与方要求高；2PC 由协调者统一提交，强一致但同步阻塞、协调者单点和性能成本高，跨组织很少直接用。

- 选型先问：一致性要多强、流程多长、参与方是否能做补偿、能否接受中间态、数据量和延迟预算。 Outbox 要解决重复投递和顺序、消费幂等与死信；Saga 要定义每一步的补偿是否可逆、超时和人工介入；TCC 要处理空回滚、悬挂和幂等；2PC 要评估协调者故障。
- 不要用“最终一致”掩盖资金/库存的业务约束，也不要在能用一个本地事务时硬上分布式事务。 验收产出是一张决策表：场景、一致性、隔离性、失败恢复、运维成本和一个实际状态时序；错误做法是把补偿当回滚保证、忽略重复消息，或用 2PC 承载高并发长流程。
## 阶段二：入门 · 共识算法与分布式协调（第 6–10 课）

### 第 6 课 `【核心必学】` Raft 共识算法直觉拆解（Leader 选举 + 日志复制）
Raft 把难懂的 Paxos 拆成 2 个直白过程，所有节点只有 3 种身份：Leader / Follower / Candidate：
1. Leader 选举：Follower 在随机超时内没收到心跳 → 任期 `Term + 1` 变成 Candidate 拉票 → 拿到 超过半数（Quorum = `floor(N/2) + 1`） 选票就上任！随机超时错开，极大减少平票重选。
2. 日志复制：一切写请求只交给 Leader，它先追加本地日志再并行发给 Follower；收到 Quorum 多数派 确认落盘后才提交（Commit）并返回客户端成功。
3. 节点数铁律：3 节点需 2 台存活（容忍挂 1 台）；4 节点需 3 台存活（依然只能容忍挂 1 台，纯浪费机器）；5 节点容忍挂 2 台——所以共识集群永远部署奇数台（3 / 5）。

#### 把本课放进真实生产：可验证的工程闭环

Raft 中 Leader 必须获得多数票并追加日志，已提交日志在多数派落盘后才对状态机可见；理解 quorum、term 与 commitIndex 才能分析脑裂。

### 第 7 课 `【核心必学】` 分布式锁的残酷真相：Redis `SET NX PX` 为什么并不绝对安全？
**一句话：分布式锁的残酷真相：Redis SET NX PX 为什么并不绝对安全。**

- 假设进程 A 拿到 Redis 锁后突发 15 秒 GC 停顿（Stop-The-World），锁在第 10 秒自动过期，进程 B 顺利抢到锁开始改数据；第 15 秒进程 A 苏醒过来浑然不知锁早就没了，继续写库——两个进程同时改写了同一笔共享资产。
- 此外主从异步复制期间主节点刚挂掉、从节点升主时还没同步这把锁，也会出现双持锁。
- 工程师铁律：Redis 分布式锁非常适合 Efficiency（防重复点击、避免重复计算省 CPU）；凡涉及 Correctness（账务扣款、库存超卖、唯一任务防重跑），必须在底层存储层加上 数据库唯一索引 / 乐观版本号（`WHERE version = old_v`） / Fencing Token（单调递增令牌，由存储层拒绝过期旧令牌） 兜底。

#### 把本课放进真实生产：可验证的工程闭环

Redis SET NX PX 加值只能减少并发，主从切换、GC 停顿和租约过期都可能双持锁；正确性必须由存储层条件或 fencing token 兜底。
### 第 8 课 `【核心必学】` 分布式锁安全实现 3 铁律
即便用于常规并发互斥，也必须守住这 3 条底线，缺一条线上必踩坑：
1. 必须带 TTL 过期时间（`SET lock_key random_uuid NX PX 10000`）：防止持锁进程崩溃断电变成永久死锁；
2. 解锁必须原子校验 Value（用 Lua 脚本先 `GET` 比对 `random_uuid` 相等再 `DEL`）：防止 A 超时后误把 B 新抢到的锁删掉。
3. 长任务必须配合看门狗自动续期（如 Redisson Watchdog 默认每 `TTL/3` 续期一次），且确保业务异常分支在 `finally` 里可靠释放锁。

#### 把本课放进真实生产：可验证的工程闭环

锁值唯一、续期、释放原子和超时只是基础；临界区还要写幂等、版本比较和资源隔离，业务不能假设拿到锁就永不重叠。

### 第 9 课 `【核心必学】` 分布式全局唯一 ID 设计对比
分库分表后不能再靠单库 `AUTO_INCREMENT` 自增主键，主流 3 大方案按场景对号入座：

| 方案 | 优点 | 真实踩坑点 |
| :--- | :--- | :--- |
| UUID v4（随机） | 零协调、无中心、代码一行搞定 | 完全无序 → MySQL InnoDB B+Tree 索引疯狂页分裂，写性能腰斩。 |
| `UUID v7`（RFC 9562 新标准） | 时间戳前缀趋势有序 + 全球唯一 | 128 位（16 字节）略宽，索引占用比 `BIGINT` 多一倍 |
| Snowflake 雪花算法 | 64 位整数趋势递增、吞吐百万级/秒 | 必须防时钟回拨 + 超过 `2^53-1` 后 JS 前端必须转字符串传 防精度丢失变尾数 `00`。 |

#### 把本课放进真实生产：可验证的工程闭环

Snowflake 受时钟回拨影响，号段模式受数据库分配与预取影响，UUID 也有索引局部性差异；ID 要全局唯一、趋势有序且可监控耗尽。

### 第 10 课 `【核心必学】` 服务发现、心跳租约与防脑裂（Split-Brain）
现代微服务（etcd / Consul / Nacos）都靠 Lease（租约）+ 心跳 维护活跃实例列表：实例定期续租；一旦网络抖动或宕机超时未续，注册中心自动摘除下线节点。
- 防脑裂核心思路：机房断网切出两个孤岛时，少数派孤岛拿不到 Quorum 多数派选票，必须主动退位拒绝写入，绝不“两头各自当老大”；配合上游网关健康检查与底层存储 Fencing，做到宁可短暂局部不可写也绝不出现两套互相打架的账本！

#### 把本课放进真实生产：可验证的工程闭环

心跳只能提供证据不能证明对方停止，租约要有单调时钟和续约；Quorum 决定谁有权做主，隔离或 fencing 阻止旧节点继续写。

## 阶段三：进阶 · 分布式事务 4 大工业解法（第 11–15 课）

### 第 11 课 `【核心必学】` 2PC / XA 协议：为什么高并发互联网很少用？
传统两阶段提交（2PC / XA）把协调过程拆成 `Prepare`（所有参与库预执行并死死锁住数据行等协调者命令）和 `Commit / Rollback`。
- 三大致命伤：① 同步长锁——锁持有时间横跨跨机器网络 RTT，高并发下连接池瞬间打满、吞吐暴跌 10 倍；② 协调者单点阻塞——如果协调者在阶段二发出部分 Commit 后突然挂机，参与者既不敢提交也不敢回滚，一直阻塞卡死；③ 吞吐与可用性极差。因此只偶见于低频强一致传统金融核心迁移场景，互联网高并发业务基本淘汰。

#### 把本课放进真实生产：可验证的工程闭环

2PC 的协调者与参与者阻塞、锁持有与启发式决定使其不适合高并发长事务；能用单库事务或 Outbox 时应优先选择简单路径。

#### 深度补强：Seata 的角色、AT 模式与适用边界

- Seata 是开源的分布式事务解决方案，核心角色包括 TC（事务协调者，维护全局事务和分支状态）、TM（事务管理器，发起并提交/回滚全局事务）和 RM（资源管理器，管理本地资源并向 TC 注册分支）。
- 它提供 AT、TCC、Saga、XA 等模式，底层通过代理数据源、RPC 拦截器或事务 API 把多个服务的本地事务纳入一个全局事务。 Seata 不是数据库内核，也不是把网络延迟变成零；它需要 TC 高可用、服务注册配置、超时和重试策略，版本与模式能力应以官方文档为准。

- AT 模式对业务侵入较小：RM 代理 JDBC 数据源，执行业务 SQL 前后记录 undo log 和行镜像，TC 通过全局锁协调提交/回滚；一阶段本地事务提交后保留回滚信息，二阶段根据全局结果异步提交或补偿。
- 它适合以关系数据库为主、希望少改业务的场景，但全局锁会造成热点行竞争，undo log 占空间，隔离级别与普通本地事务不同，脏读/写隔离边界需要按官方说明评估。 把大事务、外部 HTTP 写操作或不可回滚的副作用放进 AT 全局事务，补偿能力就会失效。

- TCC 把 Try（预留资源）、Confirm（确认）、Cancel（取消）交给业务实现，资金冻结、库存预占等能获得更明确的资源隔离，但空回滚、幂等、悬挂和补偿重试都要自己处理；Saga 适合长流程，通过正向步骤和反向补偿维持最终一致，无法补偿的步骤要有人工兜底；XA 走标准两阶段提交，强一致但会锁定资源、依赖数据库和协调器，阻塞时影响面大。
- 选择时不要把所有跨服务调用都包成 Seata 全局事务：单库写用本地事务，跨库非强一致用 Outbox/事件+幂等，只有核心业务确实需要跨服务原子结果时才评估 TCC/Saga/AT/XA。

- 上线前要演练 TC 不可用、网络分区、分支超时、重复回调和补偿失败，观察是否产生悬挂事务、脏数据或长时间全局锁。 所有业务表要有唯一约束和幂等键，补偿接口要可重复执行，日志要带全局事务 ID 和分支 ID；TC 的管理台、凭证和配置要做权限与审计。
- Seata 能减少手写协调代码，但分布式事务的代价仍客观存在：越晚发现失败，回滚和人工修复成本越高。
### 第 12 课 `【核心必学】` 最香的实用冠军：Transactional Outbox（事务发件箱 / 本地消息表）
不搞跨库锁！利用单库本地 ACID 事务，把“改业务数据”和“记录待发事件”捆成原子一体：
1. 在订单库同一个本地事务内同时执行 `INSERT INTO orders (...)` 与 `INSERT INTO outbox_events (event_id, topic, payload, status='NEW')`；
2. 提交成功后，由后台轻量 Relay 定时任务 或 Debezium CDC 读 Binlog 把 `outbox_events` 可靠投递至 Kafka/RocketMQ 并置状态为 `SENT`；
3. 下游消费者用 `processed_events(event_id PRIMARY KEY)` 幂等去重消费！哪怕发 MQ 那一刻网络断了、进程崩了，重启后依然会续发——简单、高性能、零跨库锁、90% 互联网场景通吃。

#### 把本课放进真实生产：可验证的工程闭环

Outbox 把业务写入与事件插入放同一本地事务，再由 relay/CDC 至少一次发布；消费端唯一键与幂等状态机负责去重，发布器可安全重试。

### 第 13 课 `【核心必学】` Saga 模式：长流程编排与反向补偿
像“订机票 → 订酒店 → 租车 → 扣积分”这类横跨 4 个微服务甚至第三方外部接口的长流程，无法把人家锁在事务里。Saga 把它拆成正向链 `T1 → T2 → T3`，若 `T3` 失败就按逆序调补偿 `C2 → C1`（退酒店 → 退机票）。
- 必须防住的 3 个幽灵异常：① 重复补偿（补偿接口必须幂等）；② 空补偿（`T2` 还没收到/没执行，却先收到了 `C2` 回滚命令 → 直接记下回滚标记并返回成功）；③ 悬挂（Hanging）（空补偿跑完后，迟到的正向 `T2` 请求突然抵达 → 查到已回滚标记直接拒绝，绝不扣资源）。

#### 把本课放进真实生产：可验证的工程闭环

Saga 每一步都有补偿，但补偿不是数据库回滚，可能遇到不可补偿、补偿失败与业务变化；编排适合显式流程，协同适合松耦合但要观测全局。

### 第 14 课 `【核心必学】` TCC（Try-Confirm-Cancel）：高并发资金预占方案
如果业务需要同步强一致性体验且并发极高（如大促秒杀扣优惠券/钱包余额），TCC 把每个操作拆成 3 个业务方法：
- `Try`：校验额度并冻结预占（如 `available -= 100, frozen += 100`，资金还没真扣）；
- `Confirm`：确认真扣（`frozen -= 100`——原则上必须绝对成功，失败无限重试 + 告警）；
- `Cancel`：释放冻结（`frozen -= 100, available += 100`）。
- 代价：每个接口都要写 3 套代码且同样要防幂等/空回滚/悬挂，研发维护成本极高——绝不要拿 TCC 杀鸡用牛刀。

#### 把本课放进真实生产：可验证的工程闭环

TCC 的 Try 是资源预留而非最终提交，Confirm/Cancel 必须幂等，并明确处理 Cancel 先到的空回滚与 Try 后到的防悬挂。

### 第 15 课 `【核心必学】` 最终一致性的“最后一公里”：异步对账
不管你用了 Outbox、Saga 还是 MQ，只要不是单机事务，就永远存在极端小概率状态停在半路（例如消息彻底进了死信队列、或人工误改了单边表）。
- 工程兜底铁律：配一套 准实时/T+1 异步对账任务，按业务主键批量扫描超过 N 分钟仍停留在 `PENDING / PROCESSING / PAYING` 的悬而未决记录，向权威上游主动查询并自动推进或转人工告警处理——有了对账，架构师晚上才睡得着。

#### 把本课放进真实生产：可验证的工程闭环

最终一致性不能承诺永远最终：要有超时、告警、人工接管和对账，长期不一致的数据会把“最终”变成事实上的丢失。

## 阶段四：深入 · 弹性容错、幂等与流量治理（第 16–20 课）

### 第 16 课 `【核心必学】` 幂等键（`Idempotency-Key`）标准工业实现
客户端发 `POST /api/orders` 等非幂等写请求时，由前端生成唯一随机 UUID 放在 Header `Idempotency-Key` 里（重试必须沿用同一个 Key）：
1. 后端先用数据库 `UNIQUE` 唯一索引 尝试插入 `(idem_key, status='PROCESSING')`——并发同时进来 5 个相同请求，只有 1 个插成功抢到执行权；
2. 执行完真实业务后，把 HTTP 状态码与 JSON 响应体一并存入该记录并置 `DONE`；
3. 网络超时客户端重发时，查到 `DONE` 直接原样返回上次存好的响应体，零重复建单、零重复扣款！设合理 TTL（如 24 小时）定期归档。

#### 把本课放进真实生产：可验证的工程闭环

幂等键要稳定表达业务意图，数据库唯一约束与请求摘要防同键异参；只在缓存去重或随机换键重试都不安全。

### 第 17 课 `【核心必学】` 重试风暴（Retry Storm） 如何把小抖动放大成全站雪崩？
假设微服务调用链 `A → B → C` 每层都自作聪明地配了“失败自动重试 3 次”：当 C 只是稍微变慢超时时，A 重试 3 次 × B 重试 3 次 = 9 倍（含首次甚至 16 倍！）流量瞬间砸向已经喘不过气的 C，直接把一次 2 秒小抖动放大成全站瘫痪 30 分钟！
- AWS / Google SRE 重试三铁律：① 只在最靠上游的单层重试（下层尽快失败暴露超时）；② 指数退避 + 随机抖动（Full Jitter），错开重发波峰；③ 强制设置 Retry Budget（重试预算，如重试流量不得超过正常请求数的 10%）。

#### 把本课放进真实生产：可验证的工程闭环

重试只在单层、幂等、瞬态错误和剩余预算内发生；指数退避加 jitter 并按调用链观察总尝试数，避免每层三次形成指数放大。

### 第 18 课 `【核心必学】` 4 种常用限流算法与选型
| 算法 | 优点 | 缺点与适用场景 |
| :--- | :--- | :--- |
| 固定窗口计数 | 实现最简单（Redis `INCR + EXPIRE`） | 临界双倍突刺。 第 59 秒和第 01 秒各打满 100 = 2 秒内涌入 200 |
| 滑动窗口 | 切细小槽平滑统计，消除临界突刺 | 内存略增，适合精确 API 配额（如“每分钟 60 次”） |
| 令牌桶（Token Bucket） | 恒速发令牌、允许合理短期突发 | 互联网网关（Nginx/Envoy/Sentinel）默认首选。 |
| 漏桶（Leaky Bucket） | 强制绝对匀速流出、保护脆弱下游 | 无法响应正常突发流量，适合写库削峰/短信发送队列 |

#### 把本课放进真实生产：可验证的工程闭环

固定窗口有边界突刺，滑动近似更平滑，漏桶强调排队平滑，令牌桶允许容量内突发；还要配并发限制，分布式脚本必须原子。

### 第 19 课 `【核心必学】` 熔断器（Circuit Breaker）、舱壁隔离（Bulkhead）与降级
- 熔断器（三态状态机）：下游错误率或慢调用比例超过阈值 → 从 `Closed` 跳闸到 `Open`（后续请求毫秒级快速失败返回降级值，不继续耗尽本端线程等待超时）→ 冷静期（如 30s）后切 `Half-Open` 放 1–3 个探测请求，全成功才恢复 `Closed`。
- 舱壁隔离（Bulkhead）：像巨轮水密隔舱一样，把 慢接口（PDF 导出、大报表查询） 和 核心交易（登录、下单、支付） 拆进独立线程池与数据库连接池——就算导出报表全卡死，核心下单照样满血运行。
- 有损降级：大促极端峰值时，优先保“下单/付款”核心链路，暂时关闭推荐个性化、评论区图片等非核心旁路。

#### 把本课放进真实生产：可验证的工程闭环

熔断器要区分 Closed/Open/Half-Open、慢调用和最小样本，半开只放探针；舱壁按依赖隔池，降级不能伪造写成功。

### 第 20 课 `【核心必学】` 缓存三大灾难（穿透/击穿/雪崩）与双删一致性真相
- 穿透（查压根不存在的 ID）：恶意随机 `user_id=-999` 绕过缓存直击 DB → 布隆过滤器 + 缓存短 TTL（如 60s）空值对象。
- 击穿（单个超级热点 Key 过期瞬间）：10000 并发同时去 DB 查同一条爆款商品 → `SingleFlight` / 分布式互斥锁，只放 1 个 请求回源 DB 重建缓存，其余等待复用结果。
- 雪崩（大批 Key 同一秒过期或 Redis 宕机）：所有 TTL 加上随机偏移 `±10%` 打散 + 热点加本地 Caffeine/L1 缓存兜底。
- 缓存更新正道：优先 “先更新 DB → 再删除缓存”（而不是“先改 DB 再改缓存”——并发写乱序会永久留下脏数据！）；删除失败可订阅 Binlog 异步重试删除，必要时辅以极短延时双删。

#### 把本课放进真实生产：可验证的工程闭环

缓存穿透用空值/布隆与限流，击穿用 singleflight 和逻辑过期，雪崩用 TTL jitter 与多级缓存；更新 DB 后删除缓存并处理删除失败重试。

## 阶段五：精通 · 多活、背压、混沌与事务体系精通（第 21–32 课）

### 第 21 课 `【核心必学】` 负载均衡算法与一致性哈希
常见策略：轮询（Round Robin）、加权轮询（按机器配置分配）、最少连接（Least Connections，长短耗时混合接口最稳）。
- 有状态节点 / 分布式缓存扩缩容必用 一致性哈希（Consistent Hashing）：把节点和数据映射到同一个 `0 ~ 2^32-1` 哈希环上，加减 1 台机器时只影响相邻 `1/N` 的数据迁移（普通取模 `hash % N` 会导致几乎 100% 缓存全部失效引发大雪崩）。生产实现务必开启 虚拟节点（Virtual Nodes，如每台物理机 100–200 个） 避免数据倾斜热爆单机。

#### 把本课放进真实生产：可验证的工程闭环

一致性哈希减少扩缩容迁移，但热点键仍会集中；虚拟节点、复制与热点拆分并行考虑，不能把均匀哈希等同均匀负载。

### 第 22 课 `【核心必学】` 同城双活 vs 异地多活（单元化 Set 架构）
机房停电/光纤挖断怎么办？
- 同城双活：两个机房距离通常 `< 30km`（光速 RTT `< 1–2ms`），可部署同一套数据库主从/Raft 多副本，兼顾低延迟与单机房级灾备。
- 异地多活（跨城/跨国 `> 500km`，RTT `15–50ms+`）：如果让北京的应用每次同步跨网写上海的主库，光来回 5 次 SQL 延迟就飙破 200ms！工业标准解法是 单元化 Set 架构——按 `user_id` 哈希把流量路由到各自独立的 完整闭环单元（该单元内置专属计算 + 缓存 + 分片库），用户数据只在本单元读写，跨单元仅异步同步只读/中心全局表。

#### 把本课放进真实生产：可验证的工程闭环

单元化以稳定用户分片，单主边界处理强不变量，全局服务与共享数据单独设计；故障演练要证明单单元爆炸半径与数据切换。

### 第 23 课 `【核心必学】` 混沌工程与故障注入演练（验证容错不是 PPT）
SRE 有一句名言：“没有演练过的容灾预案 = 根本没有预案！” 别等真断网那天发现熔断阈值配反了、降级页 500 了！
- 最小安全演练流程：先定义 稳态指标（如正常 P99 < 150ms、错误率 < 0.1%）→ 在预发/低峰受控环境用 Toxiproxy / Chaos Mesh 注入小范围可控故障（下游延迟 +3s、丢包 20%、摘除 1 个副节点、Redis 切主）→ 实时核验监控告警是否按期触发、熔断降级是否生效、有无数据错乱 → 记录复盘并补短板。

#### 把本课放进真实生产：可验证的工程闭环

混沌先定业务稳态、控爆炸半径、有独立急停、避免裸跑生产；从延迟/丢包到节点故障逐级验证，恢复后检查积压与数据。

### 第 24 课 `【核心必学】` 架构权衡评审模板（如何写一份让 CTO 点头的 RFC）
高级工程师和架构师的核心产出之一是 设计文档（RFC / ADR），避免拍脑袋乱上微服务！一份靠谱模板包含 6 块：
1. 背景与量化目标：今天 QPS / 数据量 / 未来 12 个月预期、可验收 SLA 与 P99 目标；
2. 明确不做（Non-Goals）：划清边界防范围失控；
3. 2–3 个备选方案对比表：必须包含“最简方案（如单库加索引）” vs “目标方案”，诚实列出运维复杂度与云账单成本！
4. 故障模式分析（FMEA）：DB 挂了、MQ 积压了、缓存空了、超时重试了各会怎样；
5. 数据迁移、灰度与回滚路径：确保能无损退回旧版本；
6. 可观测性指标与告警阈值：上线第一天就能看见真问题。

#### 把本课放进真实生产：可验证的工程闭环

RFC 要写问题、约束、备选方案、数据与一致性、失败模式、成本、迁移、回滚和验证证据；不能只画组件框不说明业务不变量。

### 第 25 课 `【核心必学】` 2PC 与 3PC：原子提交为何会阻塞，互联网系统何时不该用

两阶段提交先 Prepare 再 Commit，由协调者统一决定原子提交；参与者在 Prepare 后要锁资源并等待决定。协调者或网络故障会让资源长期阻塞，3PC 通过更多阶段降低阻塞假设但依赖同步网络和超时准确性，仍不适合高并发长事务。

#### 把机制讲透

1. Prepare 阶段每个参与者验证约束、写日志并承诺可提交，随后必须等待全局 Commit/Abort；锁持有时间跨网络往返。

2. 协调者故障、消息丢失和参与者不确定会使库存、账务或数据库锁无法释放；恢复要靠日志和协调者/参与者协议。

3. 3PC 增加预提交以减少部分阻塞，但在网络分区与超时误判下仍可能不一致，成本和复杂度高，不能当成普遍银弹。

4. 互联网交易优先单库事务、Outbox、TCC/Saga 或对账；XA/2PC 适合可控环境、短事务和成熟事务管理器，必须评估锁、吞吐与故障恢复。

#### 工程推演：把它放进真实系统

一次跨订单库和库存库的 2PC 在 Prepare 后库存库网络分区。订单库与库存库都保留锁等待协调者，用户请求超时，连接池被占满；即使最终恢复，吞吐已经崩塌。团队改用同库业务表加 Outbox 事件，库存预占由幂等 consumer 和补偿处理，不再跨库持锁。

#### 红线与反例

把 2PC 用在用户等待的秒杀链路；协调者单点且日志未持久化；Prepare 已成功却因超时当失败重试，参与者保留多份锁。

#### 可验证交付

1. 写出协调者/参与者日志、资源锁、超时和故障恢复，计算持锁最坏时长。

2. 验证协调者宕机、消息丢失和参与者恢复后的状态，不出现静默不一致。

3. 说明为什么业务选择单库事务、Outbox 或 Saga，而不是默认引入 XA。

官方资料：[XA Transactions](https://pubs.opengroup.org/onlinepubs/009680699/toc.pdf)；[PostgreSQL Transactions](https://www.postgresql.org/docs/current/transaction-iso.html)。

### 第 26 课 `【核心必学】` TCC 的 Try/Confirm/Cancel：空回滚、防悬挂与幂等三坑

TCC 把业务拆成 Try 预留资源、Confirm 确认、Cancel 释放。三个动作都可能重试或乱序：Cancel 先到时没有 Try 资源，之后迟到 Try 又会占用永远无人确认的资源，这就是空回滚与悬挂。

#### 把机制讲透

1. Try 插入唯一的 TC 记录并预占资源，状态从 INIT 到 TRIED；资源包括冻结库存、余额或额度，不放行最终效果。

2. Cancel 若找不到 Try 要写一条 CANCELED 空回滚记录；迟到 Try 必须先看到 CANCELED 并拒绝，防止悬挂。

3. Confirm/Cancel 都幂等并按 TC ID 条件更新，失败重试安全；Confirm 只能确认已 Try 且未被取消的资源。

4. 业务状态、预留表和幂等键要能在数据库唯一约束下原子变化；TC coordinator 只驱动，正确性不能只依赖消息顺序。

#### 工程推演：把它放进真实系统

扣余额 Try 先冻结 50 元并写 tc=42 TRIED；若 Cancel 因消息乱序先到，没有冻结记录就写 tc=42 CANCELED。之后迟到 Try 看到 CANCELED，直接返回已取消而不冻结。Confirm 到达时只有 TRIED 能转 CONFIRMED，其余重复返回原结果。

#### 红线与反例

Cancel 发现无记录直接返回，迟到 Try 又冻结资金；Confirm 重复执行扣两次；只用状态机在内存里不留 TC 唯一行。

#### 可验证交付

1. 实现 TC 记录唯一键与 INIT/TRIED/CONFIRMED/CANCELED 状态约束。

2. 模拟 Cancel 先到、Try 后到、Confirm 重复和 coordinator 重试四种乱序。

3. Confirm/Cancel 幂等且资源冻结、实扣、释放金额与实际账务一致。

官方资料：[Temporal Saga/Durable Execution](https://docs.temporal.io/)；[MQ Transactions](https://kafka.apache.org/documentation/)。

### 第 27 课 `【核心必学】` Saga 编排与协同：长流程补偿、不可补偿步骤和可观测性

Saga 把长事务拆为本地事务和补偿动作。编排由中央流程定义步骤、重试与分支，容易观测但可能集中；协同由服务监听事件自行推进，松耦合但全局状态和死锁风险难查。

#### 把机制讲透

1. 每一步明确本地事务、产生事件、正向重试与补偿动作；补偿也必须幂等，并能处理补偿失败和人工接管。

2. 编排器保存流程状态与版本，超时触发补偿；服务只做自己的动作，避免 orchestrator 直接改库。

3. 协同式用事件关联 correlation_id，需追踪全局进度、循环、缺失事件和重复消费；复杂跨团队流程通常更适合显式编排。

4. 支付、发券、短信等外部副作用可能不可完全补偿，先做可逆资源预留、幂等和业务退款，不能让日志回滚掩盖现实世界。

#### 工程推演：把它放进真实系统

下单 Saga 依次创建订单、预占库存、扣款、发权益。扣款成功但发权益永久失败时，流程先重试并告警，再决定自动退款与释放库存；短信不可取消则记录已发生副作用。编排器按订单保存每步状态和补偿结果，运营能看到卡在哪与是否可以人工继续。

#### 红线与反例

只有正向没有补偿；补偿失败后流程状态丢失；把“超时”当步骤失败直接补偿，而外部其实已成功；协同式没有全局视图，没人知道流程是否完成。

#### 可验证交付

1. 画出步骤、本地事务、事件、补偿、重试和人工接管，标注不可补偿副作用。

2. 验证任一步超时/失败后补偿幂等、可重试，最终状态可查询。

3. 为编排流程设置版本、超时和审计，为协同流程设关联追踪与缺失检测。

官方资料：[Temporal Documentation](https://docs.temporal.io/)；[Temporal Saga](https://docs.temporal.io/encyclopedia/compensating-transactions)。

### 第 28 课 `【核心必学】` Transactional Outbox 与 CDC：可靠发布事件的双保险

业务数据库提交成功但 MQ 发布失败，是跨服务不一致的经典来源。Outbox 在同一个本地事务写业务表与事件表，再由 relay 或 CDC 捕获事件发布；这样事件不会凭空丢失，但仍可能重复，消费端必须幂等。

#### 把机制讲透

1. 业务表变化和 outbox 行在同一数据库事务提交，outbox 含 event_id、aggregate_id、type、payload、created_at 与状态。

2. Relay 轮询或 Debezium 等 CDC 读取已提交日志并发送 MQ，可重试、可批量；记录发布位点或 outbox 状态保证不漏。

3. 通常实现至少一次：发布后进程崩溃可能再发，消费端用 event_id 唯一表与业务状态条件更新去重。

4. Outbox 要归档和监控积压，payload 带 schema 版本；CDC connector 权限、复制槽与故障恢复要演练。

#### 工程推演：把它放进真实系统

- 订单事务同时写 orders 与 outbox(order-created)。 Debezium 读取 WAL 并发布 Kafka；发布后 consumer 已扣库存，但 connector 崩溃未更新位点，重启再次发送同一 event_id。
- consumer 的 processed_events 唯一键识别重复并返回已处理，不会二次扣减。

#### 红线与反例

业务提交后直接 try publish，失败丢失；先发 MQ 再写库，消费方读到不存在订单；双写看似事务其实没有；消费没有幂等，重发即双扣。

#### 可验证交付

1. 验证业务与 outbox 同事务，进程在提交/发布各点崩溃都不丢事件。

2. Relay/CDC 位点与积压可观测，schema 演进和归档有方案。

3. 消费端唯一键与业务状态幂等，重复事件不产生第二次副作用。

官方资料：[Debezium Outbox](https://debezium.io/documentation/reference/stable/transformations/outbox-event-router.html)；[Kafka](https://kafka.apache.org/documentation/)。

### 第 29 课 `【核心必学】` 分布式 ID：Snowflake 时钟回拨、号段模式与趋势有序

分布式 ID 要全局唯一、高吞吐且尽量趋势递增以便索引。Snowflake 用时间、机器位和序列组合，机器位冲突或时钟回拨会重复；号段模式由数据库批量发区间，减少竞争但要处理重启、预取和耗尽。

#### 把机制讲透

1. Snowflake 的唯一性取决于 epoch、节点 ID 分配、时间不倒退和序列不溢出；NTP 回拨时要等待、拒绝或进入安全模式，不能硬重发。

2. 机器/数据中心位通过租约或配置唯一分配，容器短生命周期频繁启动要有回收与冲突检测。

3. 号段数据库用事务分配 [start,end]，实例内存发号并分段持久化；重启会跳号但不应重复，预取和最大等待要监控。

4. 64 位 ID 在 JSON 中超过 JS 安全整数，对外统一字符串；业务可接受跳号不代表可接受重复或无序依赖。

#### 工程推演：把它放进真实系统

订单服务使用号段模式，每次从数据库取 1000 个 ID。实例崩溃会丢掉未使用区间造成跳号但无重复；多实例竞争只影响取段。若改用 Snowflake，监控发现时钟回拨 300ms 时暂停发号直到安全，不把序列绕回。API 响应把 64 位 ID 序列化为字符串。

#### 红线与反例

不同容器复制同一 workerId 导致重复；时钟回拨直接继续生成；数据库号段事务读后加一并发发放两个相同起点；前端 Number 精度截断 ID。

#### 可验证交付

1. 证明节点 ID 唯一分配/回收、时钟回拨策略和序列溢出处理。

2. 号段领取原子、重启跳号不重号，监控耗尽与等待。

3. ID 在数据库、消息、日志和 JSON 中类型一致，对外按字符串保护 64 位。

官方资料：[RFC 9562 UUID](https://www.rfc-editor.org/rfc/rfc9562)；[Snowflake Paper](https://www.usenix.org/legacy/event/tidc11/tech/final_files/Twitter.pdf)。

### 第 30 课 `【进阶精通】` 分布式锁 Redlock 争议与 Fencing Token：正确性不能寄托超时

Redlock 在多个 Redis 节点争取租约，看似降低单实例风险，但进程暂停、时钟漂移、网络延迟与锁过期仍可能让两个客户端同时进入临界区。Martin Kleppmann 与 antirez 的争论核心不是锁快不快，而是持有者假设能否证明旧持有者已停止写。

#### 把机制讲透

1. 锁只适合减少重复工作或提高效率，不能单独保护资金扣减、唯一编号、库存不超卖等强不变量。

2. 客户端获得锁时拿单调递增 fencing token，资源服务器拒绝小于已见 token 的写请求；GC 停顿的旧客户端恢复后 token 过期也无法覆盖新结果。

3. 正确性最终由数据库唯一约束、条件更新/版本比较或共识系统保证；分布式锁用于优化时也要设租约、续期与唯一 owner 值。

4. 不要自写时钟猜租约；跨节点单调 token 本身需要共识或持久序列，才能不受各客户端本地时钟影响。

#### 工程推演：把它放进真实系统

两个 worker 争同一订单执行导出，Redis 锁用于避免重复消耗 CPU；即使锁失效也不会产生资金错误，因为导出结果写入以订单加版本唯一约束。对提现等强动作，不依赖 Redis 锁，而在数据库用 status 条件和 version 校验，并给每笔出款单调序号。

#### 红线与反例

GC 暂停超过锁租期后旧 holder 恢复继续写，第二个 holder 已开始；用本机时间判断 token 新旧；为了“锁安全”只增加 Redis 节点却不改变临界区写入。

#### 可验证交付

1. 区分锁用于效率还是正确性，强不变量必须由资源存储层兜底。

2. 验证进程暂停、锁过期、网络分区、主从切换和旧持有者恢复。

3. Fencing token 在存储端被强制比较，单调来源和持久化有证明。

官方资料：[Martin Kleppmann: How to do distributed locking](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html)；[Redis Distributed Locks](https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/)。

### 第 31 课 `【进阶精通】` 读写分离“读自己写”、Raft 日志复制/压缩与网络分区自愈

读写分离能扩容，但异步副本看不见刚写入；Raft 通过 Leader 日志复制、多数派提交和日志压缩维持一致状态机。网络分区时旧 Leader 只有连接多数派才能推进，少数派无法提交，恢复后用 term/log 规则回退冲突日志。

#### 把机制讲透

1. 写后读可结合主库读、会话 LSN 等待、monotonic read token 或 read_index；普通副本无法保证线性读，除非走共识查询。

2. Leader 接收命令追加日志并复制到多数派，提交后才应用；term、nextIndex 与 matchIndex 决定选主和新 Leader 修复 follower。

3. Snapshot 压缩日志但不是删除状态，安装快照与后续日志必须和 commitIndex 一致；快照传输要限速并支持断点。

4. 分区少数派旧 Leader 的日志可能未提交，恢复后必须截断被新 Leader 覆盖的冲突尾项，业务不能把本机写成功但未提交当已确认。

#### 工程推演：把它放进真实系统

- 用户保存设置后马上读取，副本延迟导致旧值。 系统把写响应带 commit_index/read token，本次会话读先等副本 APPLIED>=token，超时则读主。
- Raft 集群网络分区后旧 Leader 所在少数派无法获得 quorum，新 Leader 多数派继续提交；旧 Leader 恢复并按新 term 截断未提交日志。

#### 红线与反例

客户端收到 Leader 本地追加日志就认为提交；读任意副本不检查 apply index；快照后丢掉需要的日志；分区恢复直接用旧 Leader 覆盖新多数派。

#### 可验证交付

1. 定义 read-your-writes 所需 token、等待与超时降级，不让普通副本冒充强读。

2. 验证 Raft 提交多数派、选主 term、日志冲突修复和快照安装。

3. 少数派分区的客户端得到明确拒绝或未知，不承诺未提交写成功。

官方资料：[Raft Paper](https://raft.github.io/raft.pdf)；[etcd Learning](https://etcd.io/docs/v3.5/learning/)。

### 第 32 课 `【求职考证】` 真实电商库存与扣款跨服务一致性实战收官

电商下单要同时守住库存不超卖、支付不重复、订单可恢复、券与积分不套现、最终能对账。正确方案通常是本地事务加资源预留、Outbox 事件、幂等消费、TCC/Saga 补偿和日终对账组合，不是选择一个“万能分布式事务框架”。

#### 把机制讲透

1. 库存预占用库存行条件更新或分桶，订单与预留记录同库事务；幂等键绑定订单 SKU，超时释放通过状态与对账确认。

2. 支付 Intent 独立于订单状态，回调 raw body 验签后写事件与 Outbox；订单 consumer 条件迁移并触发权益，重复通知不重复发券。

3. 取消或支付失败走 Saga/TCC 补偿释放库存/优惠并退款；Confirm/Cancel 幂等、空回滚防悬挂，补偿失败进入人工工单。

4. P-233 对比 2PC、TCC、Saga、Outbox 的锁、延迟、补偿与适用边界；P-234 画出 Raft 多数派选主、日志复制与分区自愈。

#### 工程推演：把它放进真实系统

- 用户提交 1 件库存与 100 元支付。 订单事务预占库存并写 Outbox；支付成功后 consumer 以 event_id 和订单状态把订单从待支付转已支付、确认库存、发权益。 支付超时主动查单；取消 Saga 释放预占；日终对账检查渠道支付、订单、库存与账务。
- 网络分区时数据库/共识只允许多数派写入，旧主恢复不能覆盖新提交。

#### 红线与反例

只在内存锁库存、支付回调直接发货不验签、库存和订单两库双写无 Outbox、取消与支付成功同时到达互相覆盖、补偿失败无人处理、用 LWW 多主解决余额。

#### 可验证交付

1. 提交完整状态机、库存预留、幂等事件、补偿/对账和故障时间线。

2. 用并发下单、重复回调、支付超时、取消竞态与分区切换证明核心不变量。

3. 说明 2PC/TCC/Saga/Outbox 选择理由与成本，保留可运行和可审计证据。

官方资料：[Jepsen Consistency](https://jepsen.io/)；[Temporal](https://docs.temporal.io/)。

> P-233 行内图解标记：`04-tcc-outbox-saga-compare.webp` 对比 2PC、TCC、Saga 与 Outbox 四种分布式事务路径。

> P-234 行内图解标记：`05-raft-leader-election-split.webp` 展示 Raft 多数派选主、日志复制与网络分区自愈。

> **配套实战工程**：[backend-auth-outbox-starter](../../projects/backend-auth-outbox-starter/README.md) 可直接运行。建议动手：用 Outbox 重试讨论至少一次投递、幂等和一致性边界。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：用三个内存节点模拟选主、任期递增、日志复制和网络分区，亲眼看到只有多数派确认的库存变更才提交，以及节点恢复后如何追赶日志。

**Lv1｜零基础最小版**

**要求**：Python 3.11+，只用标准库。先建目录：

```powershell
mkdir consensus-lab
cd consensus-lab
```

保存为 `consensus_sim.py`。这是用于理解多数派与任期的教学模型，不是生产 Raft 实现：

```python
from dataclasses import dataclass, field

@dataclass
class Node:
    name: str
    alive: bool = True
    term: int = 0
    voted_for: str | None = None
    log: list[str] = field(default_factory=list)
    committed: int = 0

def elect(nodes: dict[str, Node], candidate_id: str, quorum: int = 2) -> tuple[bool, int]:
    candidate = nodes[candidate_id]
    if not candidate.alive:
        return False, 0
    term = candidate.term + 1
    votes = 1
    for peer in nodes.values():
        if peer.name == candidate_id or not peer.alive:
            continue
        if peer.term < term:
            peer.term = term
            peer.voted_for = candidate_id
            votes += 1
        elif peer.term == term and peer.voted_for in (None, candidate_id):
            peer.term = term
            peer.voted_for = candidate_id
            votes += 1
    if votes >= quorum:  # 候选者必须先拿到过半票数才能成为 leader
        candidate.term = term
        candidate.voted_for = candidate_id
        return True, votes
    return False, votes

def append_entry(nodes: dict[str, Node], leader_id: str, value: str, quorum: int = 2) -> tuple[bool, int]:
    leader = nodes[leader_id]
    if not leader.alive:
        return False, 0
    index = len(leader.log)
    leader.log.append(value)
    acks = 1
    for peer in nodes.values():
        if peer.name == leader_id or not peer.alive or peer.term != leader.term:
            continue
        if len(peer.log) < index:
            peer.log.extend(leader.log[len(peer.log):index])
        if len(peer.log) == index:
            peer.log.append(value)
            acks += 1
    if acks >= quorum:  # 日志复制同样要过半确认，少数节点不能单方面宣称提交
        leader.committed = len(leader.log)  # 只有达到多数派确认后才推进 committed 索引
    return acks >= quorum, acks

nodes = {name: Node(name) for name in ("n1", "n2", "n3")}
print("elect_n1=", elect(nodes, "n1"))
print("append_1=", append_entry(nodes, "n1", "order:1"))
nodes["n3"].alive = False  # 模拟一节点故障，剩下两节点仍可组成多数派验证可用性
print("partition_append_2=", append_entry(nodes, "n1", "order:2"))
nodes["n1"].alive = False
nodes["n3"].alive = True
print("elect_n2=", elect(nodes, "n2"))
print("recovery_append_3=", append_entry(nodes, "n2", "order:3"))
print("n2_log=", nodes["n2"].log, "n2_committed=", nodes["n2"].committed)
print("n3_log=", nodes["n3"].log)
```

**运行**：

```powershell
python consensus_sim.py
```

**预期输出**：

```text
elect_n1= (True, 3)
append_1= (True, 3)
partition_append_2= (True, 2)
elect_n2= (True, 2)
recovery_append_3= (True, 2)
n2_log= ['order:1', 'order:2', 'order:3'] n2_committed= 3
n3_log= ['order:1', 'order:2', 'order:3']
```

**真实报错**：若分区时把 `acks >= quorum` 误写成 `acks >= 1`，演示会打印 `partition_append_2= (True, 1)` 并宣称提交成功，新主上任后该记录可能被覆盖，已返回成功的订单库存又消失。**修法**：任何变更必须等多数派持久化并确认，提交返回前记录 leader term 与日志索引，读操作也必须确认当前 leader 未失联。

**Lv2｜进阶升级**

**目录**（日志、传输、节点状态机与故障场景独立，WAL 单独做恢复测试）：

```text
consensus-lab/
├── src/wal.py
├── src/node.py
├── src/replication.py
├── fault/scenarios.json
├── reconcile/report.py
└── runbook.md
```

生产节点必须在回复投票或提交前把任期和日志刷到 WAL；下面是带校验和与“撕裂尾行”处理的简化追加器：

```python
import hashlib
import json
from pathlib import Path

def append_wal(path: Path, entry: dict[str, object]) -> None:
    payload = json.dumps(entry, ensure_ascii=False, separators=(",", ":"))
    checksum = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:12]  # 每行 WAL 带截短校验和，损坏记录恢复时可识别
    with path.open("a", encoding="utf-8") as wal:
        wal.write(f"{checksum} {payload}\n")
        wal.flush()
        import os
        os.fsync(wal.fileno())  # 追加后强制刷盘，避免进程崩溃时日志还停在页缓存

def replay_wal(path: Path, commit_index: int) -> list[dict[str, object]]:
    events: list[dict[str, object]] = []
    for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        try:
            checksum, payload = raw.split(" ", 1)
            if hashlib.sha256(payload.encode("utf-8")).hexdigest()[:12] != checksum:  # 重放时重新算校验和，坏行不能进入状态机
                continue
            event = json.loads(payload)
        except (ValueError, json.JSONDecodeError):  # 尾部半行或坏 JSON 直接跳过，保留此前的完整日志
            continue
        if int(event["index"]) <= commit_index:
            events.append(event)
    return events

wal = Path("node.wal")
append_wal(wal, {"term": 2, "index": 1, "value": "order:1"})
append_wal(wal, {"term": 2, "index": 2, "value": "order:2"})
wal.write_text(wal.read_text(encoding="utf-8")[:-7], encoding="utf-8")
print(replay_wal(wal, commit_index=2))
```

真实测试还要注入：网络延迟、半边分区、leader 崩溃、旧 leader 恢复后收到更高任期、同一职位重复提交。客户端写请求带幂等键，只有 `applied_index` 追平 `commit_index` 才允许返回。

**Lv3｜准上线加固**

- `.env.example` 只声明节点地址、集群 ID 与证书路径，节点密钥、快照加密密钥走密钥管理并加入 `.gitignore`；日志不得泄露业务明文载荷。
- 每个提案带 `request_id`、`term`、`index`，JSON 审计记录 leader、投票、提交与回放结果；`/healthz` 查进程，readiness 查 WAL 可用和是否已追平。
- 选主与复制设选举超时、心跳间隔和请求超时；写请求按业务键幂等，重试遇到新 leader 先查询提交状态，`SIGTERM` 先停止接新提案并刷新 WAL。
- 集群通信双向 TLS，节点身份证书定期轮换；客户端不能直接修改日志，管理命令最小权限，快照与日志校验和损坏时拒绝启动而不是带病扩散。
- CI 覆盖 3 节点正常复制、少数派不可提交、leader 崩溃恢复、旧 leader 回切和幂等重放；固定镜像与配置版本，升级按一次一个节点滚动，指标异常自动暂停；配套工程见 [Go API 网关骨架](../../projects/mini-http-api-go-starter/README.md)。
- **验收 1**：三节点中仅两台存活时可提交，单独一台始终无法提交；旧 leader 恢复后遇到更高任期立即退位并补齐日志。**验收 2**：杀掉 leader 后新主在选举超时内产生，已确认的 3 条库存记录在新主上一条不少，WAL 截断尾行可安全跳过。
- **简历**：示例目标：实现 3 节点多数派选主与日志复制，50 次分区/崩溃注入后已提交库存丢失 0，重复提案 0。

## 附录 A：核心概念一句话速查
- Quorum：至少 `N/2 + 1` 票确认，杜绝脑裂。
- Fencing Token：存储层拒收旧令牌，彻底根治 GC 停顿导致的锁失效覆盖写。
- Outbox：本地事务同时写业务表与消息表，兼得强原子性与高吞吐。
- SingleFlight：同进程内 1000 个并发请求查同一失效 Key，合并成 1 次回源 DB。

### 附录：速查表与自查清单（合并）

#### 附录 B：配套阅读
- 向上对接 [《服务端性能调优与排障》](../backend-perf-troubleshooting-course/服务端性能调优_可观测性与线上排障实战_Profiling_GC_eBPF教程.html) 与 [《云架构与容灾》](../cloud-arch-iac-finops-course/云架构与基础设施实战_DNS_CDN_LB_VPC_Terraform_灾备_FinOps教程.html)。

#### 附录 C：Transactional Outbox 事务发件箱最小 SQL + 幂等消费模板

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

#### 附录 D：五级阶梯通关实验（可跑 · 可验）

前面 24 课把名词讲清楚了；下面的 4 个实验让你有「我做过、能讲」的证据。全部只用 Python 标准库。

#### R3 定向补强 · distributed-systems-consensus-course

##### 结构图解：多数派提交与少数派恢复
```text
┌─────────────────────────┐
│ 客户端命令 → 领导者日志 │
│                 │       │
│                 ▼       │
│ 追加并复制到多数派      │
│                 │       │
│                 ▼       │
│ 提交索引前移 → 回复     │
│        │                │
│        ▼                │
│ 旧领导者：冲突日志截断  │
└─────────────────────────┘
```
提交不要求所有节点在线；多数派集合必须相交，所以新领导者能看见已提交项。未提交日志可能被覆盖，客户端读到“已写入磁盘”不等于已经提交。领导者租约依赖时钟假设，时钟跳变可能双主；必须保留 fencing token 或受约束的租约条件，不能让过期领导者继续写外部系统。

##### 最小实践闭环：确定性网络实验
- 用三节点教学状态机实现复制日志的最小接口，不调用真实集群密钥。 把节点间消息放入可暂停、乱序、重复和丢包的本地事件队列；剧本覆盖“领导者落盘后未复制即宕机”“旧领导者分区仍在接收”“恢复节点日志落后”。 每步检查日志匹配、任期、提交索引与客户端重复命令。
- 完成证据包括种子、完整事件轨迹、唯一提交前缀不反转、任意多数派恢复后可读已提交项、重复命令只生效一次；如果只验证无故障投票，不算完成。

##### 闭卷自测
<details class="qa-box">
<summary>1. 三个节点一个宕机，还能写吗？</summary>
<p>能。剩两节点构成多数派。但新领导者需要完成选举和日志复制，不能跳过确认。</p>
</details>
<details class="qa-box">
<summary>2. 为什么提交条目必须能从新领导者状态机看到？</summary>
<p>任何两个多数派相交，投票限制保证候选人的日志至少一样新。违反这一点就可能丢已确认写。</p>
</details>
<details class="qa-box">
<summary>3. 共识解决“消息绝不重复”吗？</summary>
<p>不。多数派提交保证顺序和持久决定，客户端-服务端之间仍可能重试，需要幂等键和结果查询。</p>
</details>

### 阶梯 1（零基础 → 入门）：3 行算出几个节点才能容忍几台挂

```python
def quorum(n: int) -> int:
    return n // 2 + 1

for n in (3, 4, 5, 7):
    print(n, "节点 → 多数派", quorum(n), "，可容忍挂", n - quorum(n), "台")
```

预期：`3 → 2 可容忍 1`、`4 → 3 可容忍 1`（4 台并不比 3 台强）、`5 → 3 容忍 2`、`7 → 4 容忍 3`。
验收：不看答案说出「为什么共识集群爱用奇数台」。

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

验收：说出「两台电脑的墙钟同一毫秒怎么办」「为什么不能用物理时间给分布式事件排序」；能画出 3 个事件的全序。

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

验收：解释「为什么先 SELECT 再 INSERT 在并发下不行」「幂等键存哪、TTL 多长、冲突返回 200 还是 409」；再用同表写一条 `outbox` 的 SQL 练习（见附录 C）。

### 阶梯 4（深入 → 精通）：写一份能跑的故障注入演练单

| 项 | 填写 |
|---|---|
| 注入什么 | 下游超时 / 重复消费 / 丢响应 / 锁过期 |
| 在哪注入 | 本地 docker、单测里 mock，还是预发 |
| 预期现象 | 错误率、延迟、重试量、是否数据错乱 |
| 如何判定成功 | 从日志/指标里读到什么（具体字段和阈值） |
| 结果与复盘 | 修复前后对比；哪些没有验证（写 `未验证`）|

验收：亲手跑 1 个重复消费 + 1 个超时，贴一份日志；说不清止损方案就只能算「进阶」。做不到就如实写「当前最高：进阶」。

---

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 遇到跨服务超时别以为“肯定失败了”，它可能是“对方已扣款但回包丢了”！一切写操作先设计 `Idempotency-Key` 幂等，再谈安全重试。
2. Redis 分布式锁不是银弹：GC 停顿或主从切换可能导致锁失效双写；凡涉钱与强一致，务必靠存储层唯一约束 / 乐观版本号 / Fencing Token 兜底。
3. 重试必带 指数退避 + 随机 Jitter 且只在调用链单层重试（A→B→C 各重试 3 次 = 9 倍雪崩风暴）；共识集群永远部署奇数节点（3 / 5，别用 4）。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 常见问题：拿普通 `SETNX` 没加唯一值和续期当分布式锁，GC 停顿后两台机器同时进临界区双扣款；把分布式事务误当零成本套在所有小接口。排查顺序：① 能单库事务解决绝不上分布式事务；② 分布式锁仅用于降耗而非唯一正确性保证（底层 DB 必挂唯一键/乐观锁兜底）；③ 跨服务一致性优先 Outbox + 异步幂等重试。

### 三、随身工具箱与老手组合口诀
- raft.github.io（交互式演示 Leader 选举与日志复制）
- Debezium + Outbox（零跨库锁实现高可靠最终一致）
- toxiproxy / Chaos Mesh（本地注入延迟/断网演练容错预案不是 PPT）

> 组合用法口诀：核心写链路先画失败分支（网络超时≠对方失败）→ 幂等键 + Outbox 表 + 对账兜底组成黄金铁三角 → 用 Chaos 断网/延迟测试验活。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`Raft`** | Raft Consensus Algorithm | 分布式多节点选主与日志一致协议 |
| **`TTL`** | Time To Live | 生存时间：网络包最多跳多少次，或缓存多久自动过期 |
| **`GC`** | Garbage Collection | 垃圾回收：自动清理无用内存，太频繁会卡顿 |
| **`CDC`** | Change Data Capture | 变更数据捕获：盯数据库日志实时同步改动到下游 |
| **`UUID`** | Universally Unique Identifier | 随机生成的全局唯一编号，多机生成也不易撞车 |
| **`CAP`** | Consistency, Availability, Partition Tolerance | 分布式三难：网络分区时强一致与高可用只能二选一 |
| **`RTT`** | Round-Trip Time | 往返耗时：请求从发出到收到回复的毫秒数 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`P99`** | 99th Percentile Latency | 99% 的请求都比它快，专门抓最慢 1% 长尾延迟 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`ACID`** | Atomicity, Consistency, Isolation, Durability | 数据库事务四大铁律：要么全成要么全回滚 |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`WAL`** | Write-Ahead Logging | 预写日志：改数据前先写顺序日志，防断电丢数据 |


### 精通级毕业验收项目与交付标准（分布式系统深入：CAP / Raft / 分布式锁 / 分布式事务 / 幂等与容错（32 课 + 4 附录））

- **综合实战任务**：完成一次分布式故障演练设计（超时、丢包、节点宕机、队列积压）与恢复步骤。核心检验术语：`Raft`、`TTL`、`GC`、`CDC`。
- **安全与边界红线**：变更与演练先在隔离预发环境验证，保留逃生通道。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 明确量化 SLA/SLO/RPO/RTO 指标并给出可落地的熔断降级参数 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只画高大上架构图，出事时说不清先看哪条监控、怎么止损回滚 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
