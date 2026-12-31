# Apache Kafka 分布式消息队列深度实战：KRaft / 分区 / 零拷贝 / 积压治理


> **官方直链**（适配基线：`Apache Kafka 3.9/4.x · KRaft` · 核验 `2026-12`）：[Kafka 官方文档](https://kafka.apache.org/documentation/) · [KRaft 模式说明](https://kafka.apache.org/documentation/#kraft) · [Debezium CDC 官网](https://debezium.io/)
> *定位说明：本课是对 [《消息队列与搜索引擎通识》](../mq-search-distributed/分布式消息队列与搜索引擎_Kafka_RabbitMQ_RocketMQ_ES教程.html) 的**大厂级 Kafka 独立深挖版**！*

## 阶段一：架构真相与 KRaft（第 1–6 课）

### 第 1 课 `【核心必学】` Kafka 为什么快到每秒百万条？（顺序写盘 + 页缓存 + 零拷贝 `sendfile`）

- 很多人听说 Kafka 把消息落磁盘，第一反应是“磁盘不是很慢吗”？ 大错特错！ 机械硬盘和 SSD 最慢的是**随机寻道**（像在图书馆满屋子东翻一本西翻一本），而 Kafka 只做**顺序追加写（Append-Only）**，就像顺着稿纸从头往后一路写下去，顺序吞吐直逼内存带宽。
- 更绝的是两记组合拳：第一，写数据先交给操作系统 **Page Cache（页缓存）**，绝不在 JVM 堆里缓存海量对象避免 Full GC 停顿；第二，消费者拉取数据时通过 Linux **`sendfile` 零拷贝**系统调用，数据直接从内核页缓存经 DMA 通道甩给网卡，**绕开用户态反复拷贝和上下文切换**，轻轻松松飙到每秒百万 TPS。

```bash
# 查看 Linux 内核页缓存占用情况（buff/cache 即 Kafka 依赖的黄金加速区）
free -h
# Kafka 官网自带吞吐压测命令：单节点实测顺序写盘速度
kafka-producer-perf-test.sh --topic perf-test --num-records 500000 \
  --record-size 512 --throughput -1 --producer-props bootstrap.servers=127.0.0.1:9092 acks=1
```

> **生产避坑**：不要把服务器全部内存都分给 Kafka 的 JVM 堆！Kafka 进程本身一般给 **6–8 GB 堆内存**就绰绰有余，剩余大头物理内存全部留给操作系统做 **Page Cache**，读写才能命中缓存飞起来。

#### Kafka 架构演进（ZooKeeper → KRaft）与核心名词速查

| 阶段 | 元数据管理 | 关键变化 |
| --- | --- | --- |
| Kafka 2.x 及更早 | 依赖外部 **ZooKeeper** 集群 | 架构复杂、Controller 故障切换慢 |
| Kafka 3.3+ | KRaft 进入生产可用 | 移除外部依赖，自带 Raft 共识 |
| Kafka 4.0+ | **纯 KRaft 模式** | 彻底移除 ZooKeeper |

- **基础术语表**：**`Broker`**（单节点服务）、**`Topic`**（逻辑主题）、**`Partition`**（物理有序分片，并发最小单位）、**`Offset`**（分区内消息序号）、**`Consumer Group`**（消费组，同组内一个分区同一时刻只给一个消费者）、**`ISR`**（与 Leader 同步的副本集合）、**`ACK=all`**（强耐久写入确认）。

> **主流开发工具 / IDE**：推荐使用 **DataGrip / DBeaver** 或 **VS Code（SQL/YAML 扩展）**，**勿用系统记事本编写 SQL 与配置**。
### 第 2 课 `【核心必学】` 告别 ZooKeeper：Kafka 4.0 全面进入 `KRaft` 自带 Raft 元数据模式。

- 早年运维 Kafka 最头疼的是**“买一送一”**——为了跑 Kafka，你还得额外养一套 ZooKeeper 集群来存 Broker 列表、分区 Leader 选举和 Topic 元数据，相当于公司请了个总经理还得再请个外部秘书处，两套系统各自维护、权限割裂、故障切换慢且分区数超 20 万就卡爆。
- 从 Kafka 3.3 起生产可用、到 **Kafka 4.0 彻底移除 ZooKeeper**，全面进入 **`KRaft`（Kafka Raft）**时代：Kafka 内部直接选举出 Controller Quorum 节点，把集群元数据也当成一条高可靠内部日志来复制，不仅部署减半，百万级分区故障秒级切换。

```properties
# server.properties (KRaft 最小单机兼任 broker+controller 核心配置)
process.roles=broker,controller
node.id=1
controller.quorum.voters=1@localhost:9093
listeners=PLAINTEXT://:9092,CONTROLLER://:9093
controller.listener.names=CONTROLLER
log.dirs=/var/lib/kafka/kraft-data
```

```bash
# 首次启动 KRaft 前必须生成集群 UUID 并格式化存储目录
CLUSTER_ID=$(kafka-storage.sh random-uuid)
kafka-storage.sh format -t "$CLUSTER_ID" -c config/kraft/server.properties
```

> **生产避坑**：生产环境（3 节点以上）强烈建议将 **`controller` 角色与 `broker` 角色物理分离**（3 台独立 Controller 节点只管元数据仲裁，避免业务高峰把 Controller 打满引发集群抖动）。
### 第 3 课 `【核心必学】` `Topic`、`Partition`、`Segment` 与 `Offset`（只追加不可变日志）

把 Kafka 想象成一个大型物流分拣中心：**`Topic`** 是一类业务主题（比如 `orders` 订单流）；为了并行吞吐，一个 Topic 会被水平拆成多条独立传送带——这就是 **`Partition`（分区）**。每条分区上的消息按到达顺序编号，这个单调递增的门牌号就是 **`Offset`（偏移量）**。

落到磁盘上，单个分区不会无限涨成一个 1TB 的巨文件，而是按大小（默认 `1GB`）或时间切分成一个个 **`Segment`（分段文件：`.log` 数据 + `.index` 稀疏索引）**，方便老数据按段整块瞬间删除，绝不做耗时的原地抹除。

```bash
# 创建 6 分区、3 副本、数据保留 7 天（168 小时）的订单 Topic
kafka-topics.sh --bootstrap-server 127.0.0.1:9092 --create \
  --topic orders --partitions 6 --replication-factor 3 \
  --config retention.ms=604800000

# 查看分区详情与磁盘段文件结构
kafka-topics.sh --bootstrap-server 127.0.0.1:9092 --describe --topic orders
ls -lh /var/lib/kafka/kraft-data/orders-0/
```


> **生产避坑**：Topic 的**分区数只能增加，不能直接减少**！且增加分区后，原本按 `hash(key) % 分区数` 路由的旧 Key 会重新散列到新分区，破坏既有 Key 的跨时间顺序性，上线前务必留足余量。

### 第 4 课 `【核心必学】` 交互估算器：分区并行度、副本与积压排空时间

- 建 Topic 时到底该给几个分区？ 给少了，后面加多少消费者机器都没法并行；给多了，文件句柄暴涨、Leader 故障切换耗时拉长、端到端延迟反而变差。
- 工程上的核心估算公式非常直白：先算**单分区写入速率 `P`** 与**单消费者消费速率 `C`**，再结合业务峰值流量 `T`，分区数至少取 `max(T/P, T/C)` 并向上取 2 或 3 的倍数（如 6、12、24）。

遇到消息积压时，排空时间等于 `积压总量 / (总消费速率 - 当前新增写入速率)`。用下面交互估算器动手推演你的线上容量：

<!-- WIDGET:kafka_partition_lag_lab -->

```bash
# 查看每个分区的当前日志末尾 LEO、消费者已提交 Offset 与积压 LAG
kafka-consumer-groups.sh --bootstrap-server 127.0.0.1:9092 \
  --describe --group order-billing-group
```


> **生产避坑**：如果当前**新增写入速率已经大于等于你的最大消费速率**，积压永远排不空（数学上发散）！此时必须立刻扩容分区/消费者，或先对非核心上游流量限流降级。

### 第 5 课 `【核心必学】` 副本机制：`Leader / Follower`、`ISR` 与 `HW / LEO` 水位线
#### 核心内容

**一句话：Leader / Follower、ISR 与 HW / LEO 水位线。**

- 为了防止某台服务器断电把消息全弄丢，Kafka 给每个分区配了多个副本（通常 3 份）：其中 1 个是 **Leader**（对外承包全部读写），其余是 **Follower**（像影印机一样不停从 Leader 拉取最新日志）。
- 能跟上 Leader 节奏（落后时间不超过 `replica.lag.time.max.ms`，默认 30 秒）的副本集合，叫做 **`ISR`（In-Sync Replicas，同步副本集）**。

每个副本写到的最末尾叫 **`LEO`（Log End Offset）**，而所有 ISR 副本共同确认同步到的最小偏移量叫 **`HW`（High Watermark，高水位）**——**消费者永远只能读到 `HW` 之前的消息**，确保哪怕 Leader 当场爆炸，新上位的主节点也绝不会出现“刚才读过的数据凭空消失”的灵异事件。

```bash
# 检查是否存在同步落后副本（Isr 数量 < Replicas 数量说明集群正在告警！）
kafka-topics.sh --bootstrap-server 127.0.0.1:9092 \
  --describe --under-replicated-partitions
```

> **生产避坑**：**严禁把 `unclean.leader.election.enable` 改成 `true`**（默认已为 `false`）！一旦打开，允许落后一大截的非 ISR 副本强行当 Leader，会直接永久丢失已经向业务返回成功的已提交消息。

#### 深度补强：ISR、OSR 与副本落后的判定

- Kafka 副本分为 Leader 和 Follower，Leader 处理读写，Follower 从 Leader 拉取日志。
- ISR（In-Sync Replicas）是当前与 Leader 保持足够同步的副本集合，通常包含 Leader；OSR（Out-of-Sync Replicas）则是暂时落后、未在 ISR 中的副本。
- 一个 Follower 因为网络慢、磁盘满、线程卡住或长时间没有追上 Leader，就可能被移出 ISR；它恢复并追到足够靠后的位置后可以重新加入。 OSR 不是“坏副本永久下线”，而是同步状态分类。

- ISR 判定与 `replica.lag.time.max.ms` 一类时间阈值相关，不同版本参数名和默认值会演进；不要只按“落后多少条消息”理解，时间滞后和拉取停滞都很重要。
- 高水位 HW（High Watermark）表示已经被 ISR 充分复制的偏移，消费者通常只能读到 HW 之前的数据；Leader 的 LEO（Log End Offset）可以比 HW 更靠前，所以 Leader 上存在而尚未被充分复制的尾段，切主时可能被截断。

- 可靠性配置要一起看：`acks=all` 表示 Leader 等待 ISR 中足够副本确认；`min.insync.replicas` 规定成功写入至少需要多少同步副本；复制因子 `replication.factor` 决定总副本数。 只有三者配合，并保留足够 ISR，才能避免“Leader 收到但副本没收到就宕机”。
- 若 ISR 数量低于最小同步副本，生产请求应当失败而不是假装成功。 `unclean.leader.election.enable` 让非 ISR 副本在无同步副本时当选，可用性提高但可能丢数据，生产通常应保持关闭并接受短时不可用，具体以版本与业务要求核对。

- 监控不要只看 Broker 是否存活：OSR 数量、ISR 收缩频率、UnderReplicatedPartitions、Leader 分布、磁盘和复制延迟都要看。 KRaft 改变了元数据管理方式，并没有消除副本同步和 HW/LEO 语义。
- 做故障演练时模拟 Follower 暂停、网络分区和 Broker 重启，确认在 `acks=all` 下不会出现“生产成功但切主后消息消失”，同时记录不可用窗口和恢复时间。 副本配置不是数字越大越好，跨机架/跨可用区放置和网络带宽才是可靠性的前提。
### 第 6 课 `【核心必学】` 单分区严格有序 vs 全局无序（订单状态流必用 `order_id` 当 Key）
#### 核心内容

**一句话：单分区严格有序 vs 全局无序（订单状态流必用 order_id 当 Key）。**

- 很多新人踩过的经典业务大坑：订单系统先后发了两条消息——“创建订单”和“取消订单”，结果下游消费端先收到“取消”再收到“创建”，数据库状态彻底乱套！ 原因在于 Kafka **只保证单个 Partition 内部严格 FIFO 有序，不保证跨分区全局有序**。
- 如果发消息不传 `key`，Kafka 会轮询/粘性分发把两条消息扔进不同分区，两个消费者各跑各的必然乱序。

破解方法只有一招：把**业务实体唯一 ID（如 `order_id`）设为 Message Key**，同订单的所有事件必然哈希落入同一分区，天然按发送顺序消费。

```python
# 只要 key 相同，同一订单的 CREATED -> PAID -> SHIPPED 必定落入同一个 Partition
producer.produce(topic="orders", key="ORD_20261201", value='{"event":"CREATED"}')
producer.produce(topic="orders", key="ORD_20261201", value='{"event":"PAID"}')
producer.produce(topic="orders", key="ORD_20261201", value='{"event":"SHIPPED"}')
```

> **生产避坑**：如果生产者开启了重试（`retries > 0`）且未开启幂等性，同时 `max.in.flight.requests.per.connection > 1`，前一批网络失败重试时可能排到后一批后面造成乱序！开启 `enable.idempotence=true` 即可在 5 个并发在途请求内依然保证单分区严格有序。

#### 深度补强：顺序消息的边界：分区内有序，不是全局有序

- Kafka 只保证单个 Partition 内的消息按 Offset 顺序追加；多个 Partition 之间没有全局顺序。 生产者没有指定 Key 时会轮询或按批量分布到多个 Partition，同一业务实体的多次状态变更就可能被分散到不同队列。
- 要获得“同一订单有序”，通常用订单 ID 作为 Key，让同一订单的变更落到同一 Partition；但这同时带来热点风险，超级大客户的 Key 可能压垮一个分区。

- 生产者端还要保证重试不会打乱同分区顺序。 幂等生产者（`enable.idempotence=true`）通过序列号和 Broker 去重，在配置正确时能避免重试造成的重复与乱序；如果关闭幂等、允许多个 in-flight 请求且重试无约束，前一条失败后重发、后一条先成功，Offset 顺序就可能与业务发生顺序不一致。
- 生产者的 `max.in.flight`、重试、超时和 `acks` 要按版本约束配置，不要为了吞吐同时打开所有“可能乱序”的开关。

- 消费者端即使从分区顺序拉取，也不代表业务处理天然有序：把消息交给线程池并行处理、异步回调乱序完成、失败重试放到旁路线程、批量处理后不按 Offset 排序，都可能破坏顺序。
- 最清楚的做法是“一个分区由一个消费线程串行处理”，或者按业务 Key 做单飞/串行队列；失败时阻塞该分区或转入可控重试，不能让后续消息越过未完成的前序状态。 重平衡后要等旧消费者释放分区，避免两个处理者短暂同时写同一订单。

- 不要用“全局顺序”解决所有并发问题：它通常需要单分区或全局协调，吞吐和可用性代价很大。 多数业务只需要同一实体有序，跨实体允许并发；用状态机、版本号、条件更新和幂等约束兜底，即使出现重投也不会重复扣款。
- 验证时发送同一 Key 的多条消息并注入重试、消费者重启和线程池并发，检查最终状态与发生顺序是否一致，而不是只在无故障时观察消费者打印顺序。
## 阶段二：生产者不丢不重（第 7–12 课）

### 第 7 课 `【核心必学】` 不丢消息铁律：`acks=all` + `min.insync.replicas=2` + `replication.factor=3`

- 发消息就像寄重要合同，生产者参数 `acks` 决定了你等多久才算“寄成功”：`acks=0` 是扔进邮筒转身就走（最快，丢了也不知道）；`acks=1` 是邮局前台签收就走（前台着火一样丢）；只有 **`acks=all`（等价 `-1`）** 才要求所有 ISR 副本全部写完才回执。
- 但光有 `acks=all` 还不够——万一另外两台机器挂了，ISR 里只剩 Leader 自己，`acks=all` 就会退化成 `acks=1`！

所以必须搭配服务端配置 **`replication.factor=3` 与 `min.insync.replicas=2`**：要求至少 2 个副本健在并确认落盘，否则直接拒写报错提醒研发介入，保数据绝不悄无声息丢失。

```bash
# 为核心交易 Topic 设置至少 2 个同步副本确认的黄金护栏
kafka-configs.sh --bootstrap-server 127.0.0.1:9092 \
  --alter --entity-type topics --entity-name payments \
  --add-config min.insync.replicas=2
```

> **生产避坑**：3 副本不要把 `min.insync.replicas` 设成 `3`！那样只要集群里任意 1 台节点重启升级，整个 Topic 就会直接不可写，彻底失去高可用意义；**3 副本配 `min.insync.replicas=2`** 是容错与安全的最佳平衡点。
### 第 8 课 `【核心必学】` 批处理加速：`batch.size`、`linger.ms` 与 `lz4 / zstd` 压缩

- 一条条发小消息好比**每次只装 1 盒牛奶就发一辆大卡车上高速**，99% 的开销全浪费在网络包头和系统调用上。
- Kafka 生产者内置了攒批缓冲池：通过调大 `batch.size`（单批字节上限，默认 16KB，可调至 `64KB–128KB`）并设置一点点等待宽限期 **`linger.ms`（如 `5–20ms`）**，让卡车稍微等 10 毫秒装满一车再发；再套上 **`compression.type=lz4` 或 `zstd`** 整批压缩，网络流量和磁盘占用瞬间砍掉 60%–80%，吞吐直接翻几倍。

```python
producer_conf = {
    "bootstrap.servers": "127.0.0.1:9092",
    "acks": "all",
    "linger.ms": 10,             # 最多等 10ms 攒够一批发车
    "batch.size": 65536,         # 64KB 满批即刻发车
    "compression.type": "lz4",   # 极低 CPU 开销，压缩率与延迟最均衡
}
```

> **生产避坑**：压缩是在**生产者端按整个 Batch 批量压缩**的！如果你没配 `linger.ms` 导致每批只有 1 条 100 字节的小消息，开了压缩反而可能变大且白烧 CPU；**攒批 + 压缩**必须成对使用。
### 第 9 课 `【核心必学】` 幂等生产者（`enable.idempotence=true`）与跨分区事务
#### 核心内容

**一句话：幂等生产者（enable.idempotence=true）与跨分区事务。**

- 网络抖动时最常发生“幽灵重发”：Broker 明明已经把扣款消息落盘了，回执包却在半路丢了；生产者以为没发成，自动重试再发一遍，结果消息写重两份！
- 打开 **`enable.idempotence=true`**（Kafka 3.0+ 已默认开启），Broker 会给每个生产者发一个身份证 `PID`，再给发往每个分区的消息贴递增序号 `Seq`——一旦收到重复序号直接优雅去重，完美实现**单分区单会话不重发**。

若你的业务需要“同时往 A、B 两个 Topic 写消息，要么全成功要么全滚回”，则进一步启用 `transactional.id` 跨分区事务。

```python
tx_producer = Producer({
    "bootstrap.servers": "127.0.0.1:9092",
    "enable.idempotence": True,
    "transactional.id": "billing-tx-worker-1",  # 启用跨分区原子事务
})
tx_producer.init_transactions()
tx_producer.begin_transaction()
tx_producer.produce("ledger", key="u1", value='{"delta":-100}')
tx_producer.produce("points", key="u1", value='{"delta":10}')
tx_producer.commit_transaction()
```

> **生产避坑**：消费事务 Topic 时，下游消费者必须显式配置 **`isolation.level=read_committed`**（默认是 `read_uncommitted`），否则消费者照样会把中途回滚（Abort）的脏消息读出来。

#### 深度补强：Kafka 事务消息与跨服务边界的真相

- Kafka 的事务消息由事务生产者提供：配置稳定的 `transactional.id`，调用 `initTransactions()` 取得事务协调者状态，`beginTransaction()` 后发送多条记录，可以在同一事务中提交多个 Partition 的消息；如果同时消费再处理再发送，还能通过 `sendOffsetsToTransaction()` 把消费位移与输出消息原子提交。
- 消费者要设置 `isolation.level=read_committed`，才看不到未提交或已中止事务的记录；`read_uncommitted` 会读到事务中间结果，不适合把 Kafka 当严格事务边界。

- 这不是 RocketMQ 的“半消息 + 本地事务回查”模型。 Kafka 事务解决的是 Kafka 集群内“生产消息 + 提交消费位移”的原子性，让流处理读-处理-写不至于在崩溃后既重复又丢位点；它不把外部数据库、HTTP 支付接口或另一个 Kafka 集群自动纳入同一事务。
- 若处理中调用外部服务，最稳妥的仍是本地事务与 Outbox、幂等键和补偿，不能因为包了 `beginTransaction` 就宣布端到端 Exactly-Once。

- 事务生产者需要处理超时、`abortTransaction`、Producer 重启和 `transaction.timeout.ms`；过短超时会中止长事务，过长会占用协调资源并延迟可见性。 `transactional.id` 相同的新实例会 fencing 旧实例，防止两个生产者同时提交，但应用层仍要避免重复触发。
- 读已提交会带来延迟和存储开销，Last Stable Offset（LSO）会阻止读取尚未结束事务之后的记录，吞吐和堆积监控要把它算进去。

实践判断很简单：只在 Kafka 内部做流式读改写，并且要求原子提交位点时，Kafka 事务值得使用；一旦有数据库写、邮件、扣款等外部副作用，就必须问“外部系统如何幂等、如何补偿、如何对账”。Kafka 事务是流处理语义的一个工具，不是分布式事务的万能替代，也不是业务正确性的证明。
### 第 10 课 `【核心必学】` “Exactly-Once” 真相：端到端仍需下游消费幂等或 Outbox！

- 很多面试和架构评审都会拿 **EOS（Exactly-Once Semantics，精确一次语义）** 当神药，实战给你泼盆清醒水：**Kafka 自身的事务只管“从 Kafka 读 → 写回 Kafka”的闭环！** 一旦你的业务涉及外部数据库（比如先在 MySQL 改订单状态，再发 Kafka；或者消费 Kafka 后去给用户加余额、发短信），Kafka 管不了外部系统的提交状态。

真正的端到端“不丢不重”，靠的是两道工程底牌：**上游用 Transactional Outbox（事务发件箱 / CDC）保发送，下游靠业务唯一键（幂等表 / 去重 Token）保消费**！

```sql
-- 下游消费端防重最稳方案：用事件唯一 ID 建唯一约束，天然拦截重复消费
CREATE TABLE processed_events (
  event_id VARCHAR(64) PRIMARY KEY,
  processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
-- 业务落库与写入去重表放进同一个本地 DB 事务：
-- BEGIN; INSERT INTO processed_events(event_id) VALUES ('evt_8848'); UPDATE ...; COMMIT;
```

> **生产避坑**：永远不要指望“消息队列绝对只投递一次”来免写下游幂等逻辑。分布式世界里，**At-Least-Once（至少一次）+ 业务幂等 = 工程上的真 Exactly-Once**。
### 第 11 课 `【核心必学】` 最小 Python 生产者/消费者模板（`confluent-kafka`）

- Python 生态连接 Kafka 首选 **`confluent-kafka`**（底层封装官方 C 库 `librdkafka`，性能显著优于纯 Python 实现且紧跟 KRaft 新特性）。
- 注意生产端 `produce()` 是**异步入缓冲池**，程序退出前不调 `flush()` 会把滞留内存里的消息全丢掉；同时一定要传 `on_delivery` 回调，才能真正抓到落盘失败异常。

```python
from confluent_kafka import Producer, Consumer

def on_delivery(err, msg):
    if err:
        print(f"发送失败: {err}")
    else:
        print(f"已确认落盘 -> {msg.topic()}[{msg.partition()}]@{msg.offset()}")

p = Producer({"bootstrap.servers": "127.0.0.1:9092", "acks": "all", "enable.idempotence": True})
p.produce("orders", key="ORD_101", value='{"status":"PAID"}', on_delivery=on_delivery)
p.flush(5)  # 阻塞等待全部缓冲消息确认，严禁漏写

c = Consumer({
    "bootstrap.servers": "127.0.0.1:9092",
    "group.id": "order-service",
    "auto.offset.reset": "earliest",
    "enable.auto.commit": False,  # 手动提交防丢消息
})
c.subscribe(["orders"])
msg = c.poll(3.0)
if msg and not msg.error():
    print(msg.key().decode(), msg.value().decode())
    c.commit(message=msg, asynchronous=False)
c.close()
```

> **生产避坑**：不要在每发一条业务消息时都重新 `new Producer()` 再 `flush()`，连接握手和元数据拉取会严重降低吞吐性能；`Producer` 实例是线程安全的，全局复用单例并定时 `poll(0)` 触发回调即可。
### 第 12 课 `【核心必学】` 大消息陷阱（默认 `1MB` 上限——图片/视频放 S3，Kafka 只传 URL）

- 新手常把 10MB 的 PDF、高清截图甚至整份 Base64 视频直接塞进 Kafka，立刻触发 `RecordTooLargeException`（Broker 默认单条上限 `message.max.bytes=1048588`，约 1MB）。 不要顺手把上限调成 50MB！
- Kafka 是为高频小事件设计的传送带，塞进巨型包裹会直接**撑爆内存池、打满副本同步带宽、拖慢同一分区后面所有小消息的消费，还极易触发 GC 停顿与 Rebalance**。

标准解叫**“寄存柜模式（Claim Check Pattern）”**：把大文件丢进 S3/OSS 对象存储，Kafka 消息里只传轻巧的 `s3://bucket/path` 指针和校验哈希。

```json
{
  "event_id": "evt_20261226_09",
  "doc_type": "invoice_pdf",
  "object_url": "s3://finance-docs-prod/2026/12/inv_9910.pdf",
  "sha256": "e3b0c44298fc1c149afbf4c8996fb924",
  "size_bytes": 14829100
}
```

> **生产避坑**：如果业务确有 2–5MB 的不可拆分文本消息，修改限制必须**同时改三处**：生产者 `max.request.size`、Broker/Topic `max.message.bytes`、消费者 `fetch.max.bytes` 和 `max.partition.fetch.bytes`，漏改一处就会卡死。
## 阶段三：消费者组、`Rebalance` 风暴与积压治理（第 13–19 课）

### 第 13 课 `【核心必学】` 消费者数量 > 分区数时，多出来的消费者永远空转摸鱼。

- Kafka 的消费者以**消费者组（Consumer Group）**协同干活。 记住一条死规矩：**在同一个消费者组里，每个分区同一时刻只能分配给 1 个消费者实例**（就像高速公路只有 6 条收费通道，你哪怕派来 12 个收费员，也只能 6 个人坐进亭子干活，剩下 6 个人只能站在路边嗑瓜子）。
- 这就是为什么盲目给 K8s Pod 扩容超过分区数后，监控里的消费速度纹丝不动！

反过来，如果多个**不同的消费者组**（比如“计费组”和“风控组”）订阅同一个 Topic，彼此互不干扰，各自独立读全量数据。

```bash
# 排查是否有消费者空转（某 MEMBER 分配不到任何 PARTITION）
kafka-consumer-groups.sh --bootstrap-server 127.0.0.1:9092 \
  --describe --group order-service --members --verbose
```

> **生产避坑**：如果你确实需要让消费者并行度超过分区数，要么先扩容 Topic 分区数；要么在单个消费者进程内部把非顺序敏感的重任务投递给**本地多线程工作池**处理（但注意手工精确控制 Offset 提交，防乱序提交丢消息）。
### 第 14 课 `【核心必学】` `Rebalance` 风暴头号杀手：消费太慢超 `max.poll.interval.ms`。

- 线上一阵抽风、消费速度归零、日志里疯狂刷 `Revoking previously assigned partitions`，八成是踩中了 **Rebalance（重平衡）风暴**。
- Kafka 消费者组有两个独立心跳：后台线程按 `heartbeat.interval.ms` 报平安，证明进程没死；但更要命的是 **`max.poll.interval.ms`（默认 5 分钟）**——两次调用 `poll()` 的间隔如果超过它，协调者就认定你“活锁卡死了”，一脚把你踢出组并把全组所有消费者集体停工重新分活！

经典死循环：一次拉了 500 条重活，处理花 6 分钟 → 超时被踢 → 这 500 条没提交又分给别人 → 别人也花 6 分钟被踢 → 全集群原地瘫痪。

```python
c = Consumer({
    "bootstrap.servers": "127.0.0.1:9092",
    "group.id": "heavy-ai-worker",
    "max.poll.interval.ms": 300000,   # 允许单批最长处理 5 分钟
    "session.timeout.ms": 45000,
    # 配合 CooperativeStickyAssignor 增量平滑重平衡，避免全局停摆
    "partition.assignment.strategy": "cooperative-sticky",
})
# 每次只拉极少条数（如 Java 里 max.poll.records=10，Python 用 consume(num_messages=10)）
batch = c.consume(num_messages=10, timeout=1.0)
```

> **生产避坑**：解决 Rebalance 风暴别一味把 `max.poll.interval.ms` 调成半小时（真死机了半小时不切活）！核心解法是**大幅调小单次拉取条数（如 500 降到 20）**，同时切换为 **`CooperativeStickyAssignor`（增量协作重平衡）**，减少全局 Stop-The-World 抖动。
### 第 15 课 `【核心必学】` 手动提交 Offset（先处理落库，再 Commit 防丢；重复靠幂等）
#### 核心内容

**一句话：手动提交 Offset（先处理落库，再 Commit 防丢；重复靠幂等）。**

- 消费者默认开启自动提交（`enable.auto.commit=true`，每 5 秒自动签收一次），这就像快递还没拆箱验货就提前签字：刚拉到内存 100 条消息还没来得及写库，后台定时器把 Offset 提交了，紧接着进程 OOM 崩溃——重启后直接从 101 条开始读，那 100 条数据**永久人间蒸发**！

生产黄金法则只有一句话：**关掉自动提交，等业务真正落库成功后再手工 `commit`**。万一刚落库成功、提交 Offset 前宕机，重启后会重复拉到这一条，再由第 10 课的业务幂等逻辑兜底拦截，做到万无一失。

```python
# 手动同步/异步组合提交：常规批量异步提交提速，优雅停机前同步提交兜底
try:
    while running:
        msg = c.poll(1.0)
        if msg is None or msg.error():
            continue
        process_and_save_to_db(msg)           # 1. 先确保业务幂等落库成功
        c.commit(message=msg, asynchronous=True)  # 2. 再提交该条 Offset
finally:
    c.commit(asynchronous=False)              # 停机前做最后一次同步提交
    c.close()
```

> **生产避坑**：注意提交的 Offset 含义是**“下一条要消费的位置（当前消息 offset + 1）”**，大多数客户端传 `message=msg` 会自动 +1，但如果你自己手工构造 `TopicPartition` 偏移量，不要漏 `+1` 导致重启必重放最后一条。

#### 深度补强：位移提交到底提交了什么

- 消费者提交的 Offset 不是“我已经处理到这条”，而是“下一次从这条开始读”的位置。 一个分区有 0 到 9 共十条消息，处理完 0 到 4 后应提交 5；重启后从 5 开始。
- Kafka 的消费者组位点通常保存在内部 `__consumer_offsets` 主题中，不能把位点提交和业务数据库事务混为一谈；提交成功只说明 Kafka 记住了位置，不代表业务处理已经成功。

- 自动提交由 `enable.auto.commit` 与周期控制，可能在消息拉取后、业务处理前后按时间提交；处理时间超过周期或消费者崩溃，就会产生重复；如果先提交再处理失败，则可能丢消息。 需要可控语义时通常设置 `enable.auto.commit=false`，处理成功后手动提交，并配合幂等消费。
- 手动提交也分 `commitSync` 与 `commitAsync`：同步提交会等待结果，便于确认失败并重试；异步提交吞吐更高，但失败回调要处理，并且不能在后一个异步提交已经发出后，用更旧的位移去覆盖它。

- 多分区消费时要一次性提交正确的分区偏移，不要把某分区进度写到另一个分区；`commitSync(map)` 能明确提交各分区。
- 重平衡前旧消费者可能失去分区，新的消费者从已提交位点继续，因此要在撤销分区时停止处理并完成必要提交，使用 `ConsumerRebalanceListener`、合理的 `max.poll.interval.ms` 和 `session.timeout.ms`，避免“旧任务还在跑、新消费者已经接手”的双写窗口。
- 批处理场景如果一批处理成功但只提交一部分，重启后的重复范围会从最后一个成功位点开始，必须接受并去重。

- “先处理后提交”至少保证崩溃窗口里更容易重复而不是丢失，但前提是处理本身幂等、异常不会被静默吞掉、提交失败有重试。 若要一次事务直接读写并提交位点，可用 Kafka 事务的 `sendOffsetsToTransaction`；如果已经写入外部数据库，仍要靠唯一键或业务幂等表。
- 验收时模拟处理成功后崩溃、提交后崩溃和重平衡，检查重复与丢失范围，记录消费位点、业务主键和提交结果，而不是只观察程序是否打印了“消费成功”。
### 第 16 课 `【核心必学】` 消息积压千万条怎么 10 分钟救急排空？

- 半夜告警狂响：下游数据库抖动停了 2 小时，Kafka 订单 Topic 已经积压了 **2,000 万条消息**！ 老 Topic 只有 6 个分区，就算把数据库修好了，6 台消费者全速跑也得消化 6 小时。 这时候怎么 10 分钟极限排空？
- 实战要点救火套路——**“借道分流法”**：① 临时新建一个 **3–5 倍分区数（如 30 分区）** 的救火 Topic；② 写个极轻量的纯转发程序，把原 Topic 的积压消息不做任何重业务，直接高速并发转发到救火 Topic；③ 立刻拉起 **30 台临时弹性消费者** 并行猛吃救火 Topic，吃完即销毁！

```bash
# Step 1: 紧急新建 30 分区的救火分流 Topic
kafka-topics.sh --bootstrap-server 127.0.0.1:9092 --create \
  --topic orders-drain-tmp --partitions 30 --replication-factor 2

# Step 2: 实时盯死积压下降斜率（每 5 秒刷新一次 LAG 总和）
watch -n 5 "kafka-consumer-groups.sh --bootstrap-server 127.0.0.1:9092 --describe --group order-drain-group"
```

> **生产避坑**：如果积压的是**纯历史无用日志/过期的实时大屏指标**，根本不用硬消费，直接用 `kafka-consumer-groups.sh --reset-offsets --to-latest --execute` 一秒跳过积压保当前业务恢复；但资金/订单类数据严禁跳过！
### 第 17 课 `【核心必学】` 死信队列（DLQ）与毒丸消息隔离

- 消费流水线上最怕混进一颗**“毒丸消息（Poison Pill）”**——比如上游手滑发来一段缺了右括号的非法 JSON，或者一条触发空指针异常的畸形订单。 如果消费代码只会直接抛异常重试且不提交 Offset，整个分区就会像被一块大石头堵死的传送带，**后面几百万条正常订单全部陪葬卡死**！
- 工程标准姿势是区分异常类型：**可重试瞬时错误**（网络超时、DB 抖动）做退避重试；**不可恢复格式/业务错误**或超最大重试次数后，立刻连同原始 Header、异常堆栈一起转发到 **`Dead Letter Queue（死信 Topic，如 orders.dlq）`**，提交原 Offset 放行主干道，告警值班人员事后分析重放。

```python
import json

def handle_message(msg, producer):
    try:
        data = json.loads(msg.value().decode("utf-8"))
        process_order(data)
    except (json.JSONDecodeError, ValueError) as exc:
        # 毒丸隔离：原样抄送死信队列并附带报错头，绝不卡死主分区
        producer.produce(
            topic=f"{msg.topic()}.dlq",
            key=msg.key(),
            value=msg.value(),
            headers=[("dlq_error", str(exc)), ("orig_offset", str(msg.offset()))],
        )
        producer.flush(2)
```

> **生产避坑**：**不要忽略死信队列中的异常消息！** 必须给 `*.dlq` 配置告警监控（只要 Lag/写入量 > 0 就发飞书/钉钉群通知），并提供一键人工修复重放脚本。
### 第 18 课 `【核心必学】` 日志压缩（`cleanup.policy=compact`）：按 Key 只保留最新状态

- 普通 Topic 按时间滚动删除（`delete`），7 天前的消息一律清空。 但如果我想用 Kafka 存“全国 50 万家门店的最新营业状态”或“配置中心全量开关”，哪怕某家门店一年没改过状态，也不能 7 天后把它删没了！
- 此时把清理策略改为 **`cleanup.policy=compact`（日志压缩）**，Kafka 后台线程就会按相同的 **Message Key** 定期合并历史旧版本，**每个 Key 永远至少保留最新那一条记录**。

新服务上线从头消费一遍这个 Topic，就能瞬间在本地重建出完整最新状态表（连 Kafka 自己存消费 Offset 的 `__consumer_offsets` 都是用它做的）。

```bash
# 创建日志压缩 Topic 存放商品最新配置状态
kafka-topics.sh --bootstrap-server 127.0.0.1:9092 --create \
  --topic store-config-state --partitions 6 --replication-factor 3 \
  --config cleanup.policy=compact \
  --config min.cleanable.dirty.ratio=0.3
```

> **生产避坑**：想在 Compact Topic 里彻底删除某个 Key，必须发一条 **`key="目标ID", value=None` 的墓碑消息（Tombstone）**；且压缩是后台异步执行的，消费者在压缩完成前依然可能看到同一 Key 的旧值，代码需按最后一条覆盖。
### 第 19 课 `【核心必学】` Kafka Connect 与 Debezium CDC 实时同步数据库 Binlog

- 业务代码里写“先更新 MySQL，再发 Kafka”非常脆弱：万一库写成功了、发 Kafka 时进程挂了，数据就不一致；而且每个微服务都要写一堆同步胶水代码。
- 大厂标配解法是 **Kafka Connect + Debezium CDC（变更数据捕获）**：Debezium 伪装成 MySQL/PostgreSQL 的从库，实时监听底层的 **Binlog / WAL 变更日志**，毫秒级把每一行增删改原汁原味变成标准 JSON 事件流推进 Kafka！

业务代码只管专心写数据库，**零代码侵入、100% 保证数据库与消息流最终一致**，下游搜索（ES）、缓存刷新、数仓同步全都直接订阅 Kafka 即可。

```json
{
  "name": "mysql-orders-cdc",
  "config": {
    "connector.class": "io.debezium.connector.mysql.MySqlConnector",
    "database.hostname": "10.0.1.20",
    "database.port": "3306",
    "database.user": "debezium_ro",
    "database.server.id": "184054",
    "topic.prefix": "prod_db",
    "table.include.list": "shop.orders,shop.order_items",
    "schema.history.internal.kafka.bootstrap.servers": "10.0.1.30:9092",
    "schema.history.internal.kafka.topic": "schema-changes.shop"
  }
}
```

> **生产避坑**：不要直接把内部数据库表字段暴露给外部团队订阅（改一列就炸下游）！最佳实践是让业务往专门设计的 **`outbox` 发件箱表**写标准领域事件，再由 Debezium 采集转发，兼顾解耦与强一致。
## 阶段四：集群运维、安全与压测（第 20–24 课）

### 第 20 课 `【核心必学】` 热点分区倾斜排查与监控关键指标（`UnderReplicatedPartitions`）

明明开了 12 个分区、12 台机器，监控一看 11 台闲得发慌，只有 3 号分区 CPU 飙到 100%、磁盘暴涨——这就是**热点分区倾斜（Data Skew）**！常见罪魁祸首是用 `merchant_id` 当 Key，结果头部超级大商家独占 70% 流量，或者空字符串 `""` 被哈希到了同一分区。

日常运维 Kafka，屏幕大盘盯死 4 个黄金指标足矣：**`UnderReplicatedPartitions`（必须恒为 0）**、**`OfflinePartitionsCount`（必须恒为 0）**、**消费组 `Consumer Lag` 趋势**、以及**各 Broker 磁盘/网络流入均衡度**。

```bash
# 快速查看某个 Topic 各分区的磁盘字节大小，一眼揪出热点倾斜分区
kafka-log-dirs.sh --bootstrap-server 127.0.0.1:9092 \
  --describe --topic-list orders | grep -o '"partition":[0-9]*,"size":[0-9]*'
```


> **生产避坑**：遇到超级大客户导致热点倾斜时，若不需要绝对全局顺序，可以给 Key 加随机后缀打散（如 `merchant_1001#0..3`），或者把大客户独立拆到专属 Topic 隔离保护普通租户。

### 第 21 课 `【核心必学】` ACL / SASL_SCRAM / mTLS 安全防裸奔（绝不开放 `9092` 公网）

- Kafka 默认安装完是**完全不鉴权、明文传输**的！ 历史上无数中小团队把 `9092` 端口绑在公网 IP 上方便本地调试，结果半天之内就被扫描器扫出，恶意注入百万条垃圾消息把磁盘打爆，甚至被拖走全量订单隐私数据。
- 生产环境至少做到三道防线：① 严格内网 VPC 隔离，安全组绝不放行 `0.0.0.0/0` 访问 `9092`；② 启用 **`SASL_SSL`（TLS 加密传输 + `SCRAM-SHA-256/512` 账号密码认证）** 或 **mTLS 双向证书**；③ 开启 **ACL 最小权限授权**，让计费服务只能读 `orders` 而不能删 Topic。

```bash
# 为订单服务账号授予 orders Topic 的最小只写权限（ACL）
kafka-acls.sh --bootstrap-server 127.0.0.1:9092 \
  --add --allow-principal User:svc-order-writer \
  --operation Write --operation Describe --topic orders
```

> **生产避坑**：不要用 `SASL_PLAINTEXT` 传密码（凭据在链路里走明文），必须上 **`SASL_SSL`**；同时给不同微服务建独立账号，方便审计和单点轮换密码，绝不共用超级管理员账号。
### 第 22 课 `【核心必学】` 无盘痛点与下一代分层存储（Tiered Storage / S3）

- 传统 Kafka 集群扩缩容为什么让人头皮发麻？ 因为数据全粘在 Broker 本地硬盘上！ 存 30 天全量日志动辄几十 TB，每次扩容加一台新机器，都要跨机房搬运海量历史分片（Reassign），把线上网卡打满、抖动半天。
- **Kafka 3.6+ 正式落地的分层存储（Tiered Storage，KIP-405）**彻底把计算和存储解耦：最近几小时的**热数据**留在 Broker 本地高速 NVMe SSD 享受极速 Page Cache；较老的**冷分段**自动异步卸载到廉价无限容量的 **S3 / OSS 对象存储**。
- 瞬间实现存储成本骤降 80%，且新节点秒级加入无需搬运历史冷数据。

```bash
# 为支持分层存储的 Topic 开启远端冷存储：本地只留 2 小时热数据，S3 留 30 天
kafka-topics.sh --bootstrap-server 127.0.0.1:9092 --alter --topic click-events \
  --config remote.storage.enable=true \
  --config local.retention.ms=7200000 \
  --config retention.ms=2592000000
```

> **生产避坑**：开启分层存储后，历史回溯（如把消费组重置到 15 天前重跑）会触发从 S3 拉取冷数据，注意监控对象存储的出口流量费用和并发拉取限速配置，避免打爆公有云 API 配额。
### 第 23 课 `【核心必学】` 常见 Kafka 选型陷阱：需要复杂延迟队列/优先级/事务回查请评估 RocketMQ/RabbitMQ。

- 手里拿着锤子看什么都像钉子——Kafka 是日志流、高吞吐解耦、CDC 和实时数仓的绝对王者，但它**不是万能胶**！
- 以下三种典型业务场景，硬用 Kafka 写会极其别扭：① **任意精度延迟消息**（如订单 15 分钟未支付自动关闭，Kafka 原生不支持精准单条延迟，硬靠时间轮自己撸容易翻车）；② **消息优先级插队 / 复杂路由交换机**（VIP 工单优先消费，原生属于 RabbitMQ 强项）；③ **分布式半消息事务回查**（原生属于 RocketMQ 杀手锏）。
- 选型前花 5 分钟对表，能省半年填坑时间。

```text
场景速判对照表：
- 日志采集 / 埋点流 / CDC 同步 / 百万级吞吐削峰  ──▶ 首选 Apache Kafka
- 电商交易 / 任意延迟关单 / 事务半消息回查        ──▶ 重点评估 Apache RocketMQ
- 轻量任务队列 / 复杂路由匹配 / 优先级与微秒延迟  ──▶ 重点评估 RabbitMQ / NATS
```

> **生产避坑**：如果团队体量小、每秒峰值也就几百 QPS，已经有现成 PostgreSQL 或 Redis，甚至不必立刻引入整套 Kafka 集群；用 Redis Streams 或 PG 表队列先跑通业务，等流量真正起量再平迁 Kafka。
### 第 24 课 `【核心必学】` 毕业实战：本地 Docker 单节点 KRaft 压测并模拟消费者重启零丢失

#### Lv1｜零基础最小版（保留本节原实战）

以下原有代码、命令和验收标准继续作为 Lv1 主证据；保留原文不重复堆一套。

纸上谈兵终觉浅，下面用一条纯官方镜像命令在本地 10 秒拉起 **无 ZooKeeper 的 KRaft Kafka 节点**，完成从建 Topic、带幂等与 `acks=all` 生产、到手动提交 Offset 并中途强杀消费者验证**零消息丢失**的全流程闭环演练：

```bash
# 1. 启动单节点 KRaft Kafka（无需 ZooKeeper）
docker run -d --name kafka-kraft -p 9092:9092 \
  -e KAFKA_NODE_ID=1 \
  -e KAFKA_PROCESS_ROLES=broker,controller \
  -e KAFKA_LISTENERS=PLAINTEXT://:9092,CONTROLLER://:9093 \
  -e KAFKA_ADVERTISED_LISTENERS=PLAINTEXT://localhost:9092 \
  -e KAFKA_CONTROLLER_LISTENER_NAMES=CONTROLLER \
  -e KAFKA_LISTENER_SECURITY_PROTOCOL_MAP=CONTROLLER:PLAINTEXT,PLAINTEXT:PLAINTEXT \
  -e KAFKA_CONTROLLER_QUORUM_VOTERS=1@localhost:9093 \
  -e KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR=1 \
  apache/kafka:3.9.0

# 2. 创建 3 分区测试 Topic 并压入 10 万条数据
docker exec kafka-kraft /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 --create --topic demo-orders --partitions 3 --replication-factor 1
docker exec kafka-kraft /opt/kafka/bin/kafka-producer-perf-test.sh \
  --topic demo-orders --num-records 100000 --record-size 256 --throughput -1 \
  --producer-props bootstrap.servers=localhost:9092 acks=all enable.idempotence=true
```


> **生产避坑**：本地单机 Docker 里 `KAFKA_ADVERTISED_LISTENERS` 必须写宿主机能连上的 `localhost:9092`；如果你把容器跑在云服务器上，一定要改成客户端实际访问的内网 IP，否则连接成功连上第一步后，拉完元数据就会卡死在重定向阶段。


##### 运行与验收补全

- **目标**：保留上面的 KRaft 单节点启动与 10 万条压测命令，把它作为 Lv1 本地链路。
- **最低版本**：Docker Engine 兼容当前维护版本，镜像标签以项目锁定或 Apache Kafka 官方发布说明为准。
- **预期输出**：Topic 创建成功，压测摘要显示 `records/sec` 与 `MB/sec`；停止消费者再启动后，消费组最终 `LAG=0`，目标端唯一订单数仍等于源端。
- **故意改错看坑**：把 `KAFKA_ADVERTISED_LISTENERS` 误写成容器内部名且宿主机 DNS 不解析时，客户端先连成功再在元数据重定向处卡住。原因是 Broker 返回了客户端不可达的地址；修法：改成客户端实际可达地址，并在隔离环境验证生产与消费两端。

##### 最小可运行：消费者中断后重启零丢失核验

把上面的单节点容器和 `demo-orders` 准备好后，运行下面脚本：先消费一半消息模拟进程退出，再用同一消费组续跑到 `LAG=0`，避免只看“进程启动成功”就误判。

```bash
#!/usr/bin/env bash
set -euo pipefail

container="${KAFKA_CONTAINER:-kafka-kraft}"
topic="${TOPIC:-demo-orders}"
group="orders-zero-loss-$(date +%s)"
bin="/opt/kafka/bin"

# 读取 Topic 各分区末位点并求和，得到需要核对的总消息数
total="$(docker exec "$container" "$bin/kafka-get-offsets.sh" \
  --bootstrap-server localhost:9092 --topic "$topic" \
  | awk -F: '{sum += $3} END {print sum + 0}')"
[[ "$total" -gt 1 ]] || { echo "KAFKA_GATE=FAIL empty_topic total=$total"; exit 1; }

first_batch=$((total / 2))
rest_batch=$((total - first_batch))

# 第一段消费一半后退出，模拟业务进程中途关闭并保留已提交位点
docker exec "$container" "$bin/kafka-console-consumer.sh" \
  --bootstrap-server localhost:9092 --topic "$topic" --group "$group" \
  --from-beginning --max-messages "$first_batch" \
  --consumer-property enable.auto.commit=true \
  --consumer-property auto.commit.interval.ms=200 >/dev/null
sleep 2

# 同一消费组重启补完剩余消息，验证从已提交位点继续而不是重新消费全部
docker exec "$container" "$bin/kafka-console-consumer.sh" \
  --bootstrap-server localhost:9092 --topic "$topic" --group "$group" \
  --max-messages "$rest_batch" \
  --consumer-property enable.auto.commit=true \
  --consumer-property auto.commit.interval.ms=200 >/dev/null
sleep 2

# 消费组 Lag 必须归零，才能证明中断重启后没有遗留未处理消息
lag="$(docker exec "$container" "$bin/kafka-consumer-groups.sh" \
  --bootstrap-server localhost:9092 --describe --group "$group" \
  | awk 'NR > 1 && $6 ~ /^[0-9]+$/ {sum += $6} END {print sum + 0}')"
printf 'KAFKA_GATE=total=%s consumed=%s lag=%s\n' \
  "$total" "$((first_batch + rest_batch))" "$lag"
[[ "$lag" -eq 0 ]]
```

预期输出：

```text
KAFKA_GATE=total=100000 consumed=100000 lag=0
```

#### Lv2｜进阶升级（正规大厂分层结构）

```text
order-events/
├── producer/
│   ├── serializers/         # 事件版本与兼容字段
│   └── publisher/           # 幂等生产者、acks=all
├── consumer/
│   ├── poller/              # max.poll.records 与提交边界
│   ├── idempotency/         # event_id + 业务键唯一约束
│   └── projector/           # 落库成功后再提交位点
├── topics/
│   ├── orders/              # 分区键与保留策略
│   └── dead-letter/         # 毒消息与重放工具
├── scripts/check_lag.sh     # 发布后零积压门禁
└── dashboards/              # Lag、Rebalance、端到端延迟
```

| 分层 | 职责 | 失败边界 |
| --- | --- | --- |
| `producer/` | 幂等生产者配合 `acks=all` 发布事件 | 序列化不兼容或确认失败不得静默重发 |
| `consumer/` | 分批 poll、唯一约束去重，落库后再提交位点 | 未落库先提交位点即视为数据丢失 |
| `topics/dead-letter/` | 隔离毒消息并提供重放工具 | 未经人工确认不得批量重放死信 |

`scripts/check_lag.sh` 根据官方 CLI 输出计算整组 Lag；先 `bash -n` 做语法检查，再用脱敏样例验证：

```bash
#!/usr/bin/env bash
set -euo pipefail

bootstrap="${KAFKA_BOOTSTRAP:-localhost:9092}"
group="${1:?usage: check_lag.sh consumer-group}"
report="$(mktemp)"
trap 'rm -f "$report"' EXIT

# 只读取消费组位点，不执行重置或删除，避免巡检命令改变生产状态
kafka-consumer-groups.sh \
  --bootstrap-server "$bootstrap" \
  --describe --group "$group" >"$report"

lag_total="$(awk '
  NR == 1 { next }
  $0 ~ /^[[:space:]]*$/ { next }
  {
    # 位点为 "-" 表示没有已提交 offset，不能当作零积压
    if ($4 == "-" || $5 == "-") {
      print "UNASSIGNED_OFFSET" > "/dev/stderr"
      exit 2
    }
    lag += $6
  }
  END { print lag + 0 }
' "$report")"

# 超过一百分区积压时阻断发布，并把报告定位信息留在标准输出便于排查
printf 'GROUP_LAG=%s\n' "$lag_total"
if (( lag_total > 100 )); then
  awk 'NR == 1 || $6 > 0' "$report"
  echo "KAFKA_LAG_GATE=FAIL"
  exit 1
fi
echo "KAFKA_LAG_GATE=PASS"
```

预期输出（健康样例）：

```text
GROUP_LAG=0
KAFKA_LAG_GATE=PASS
```

#### Lv3｜准上线加固清单（Production Readiness Gate）

- [ ] **配置隔离**：Broker、SASL/SCRAM 或 mTLS 凭据走密钥系统；不得裸露 9092 管理链路或把凭据写入 Compose。
- [ ] **可观测**：统一 `trace_id`，监控生产错误、消费 Lag、Rebalance 次数、处理延迟与死信量，日志脱敏订单和用户资料。
- [ ] **稳定性**：生产端 `acks=all + enable.idempotence=true`；消费端先落库后提交；按 `max.poll.interval.ms` 调整批大小，重启拉满验证零丢失。
- [ ] **安全底线**：按主题和消费组授权，传输 TLS、磁盘与备份加密；分区键不混入敏感字段，死信重放需审批。
- [ ] **容量与回滚**：按峰值吞吐预留副本与磁盘；发布记录绑定 Schema 与镜像版本；消费者回退必须兼容旧事件。
- [ ] **CI 门禁**：自动验证重复重放幂等、消费者强杀恢复、Lag 门禁与 Schema 向后兼容。

**可测验收**：① 10 万条消息压测期间强杀消费者并重启，业务表重复事件为 0 且最终 Lag 归 0；② 发布守门脚本在未提交 offset 或 Lag 大于 100 时稳定返回非零。

简历量化表述：搭建 1 套本地 KRaft 压测与消费组 Lag 门禁，通过 `acks=all`、幂等生产和落库后提交，在消费者强杀重启下实现 10 万条消息零丢失。

## 附录 A：核心参数速查
`acks=all` · `enable.idempotence=true` · `enable.auto.commit=false` · `max.poll.records` 按单批耗时调小防 Rebalance。

### 附录：速查表与自查清单（合并）

#### 附录 B：配套衔接
- 事务发件箱与分布式一致性 → [《分布式系统深入》](../distributed-systems-consensus-course/分布式系统深入_CAP_Raft_分布式锁_事务_幂等与容错教程.html)

#### R3 定向补强 · kafka-deep-dive-course

##### 反适用边界：什么时候不要用
- Kafka 是追加日志，不是通用数据库：按键查当前资料、按任意字段查询或长事务改用数据库。 小型任务只要求工作队列时可改用轻量队列，不必承担分区与消费者组治理。 分区内有序不代表全局有序；除非业务定义清楚，不要为了提高并行把同一订单发到随机键。 增大分区也不能立即缩小现有分区，分区数还影响键分布和顺序。
- 消费成功与提交偏移不是同一动作；数据库已写而偏移没提交会重放，因此用幂等键，不能宣布 Kafka 自动“恰好一次”。

##### 官方工具清单
- **Kafka 官方 CLI**：查看 topic、消费组 lag、分区偏移与配置，先确认消息落在哪个分区。
- **Schema Registry（如 Confluent 官方组件）**：约束事件兼容规则；没有采用它的项目用契约测试与版本字段。
- **Kafka 官方指标/JMX 与 OpenTelemetry**：区分生产错误、消费 lag、处理耗时和再均衡，不能只看磁盘占用。
- **数据库唯一约束与事务**：与 Outbox 一起使用，保证事实与待发事件共同提交。
- **容器化本地集群的官方镜像/发行说明**：基线在隔离环境验证，生产连接与凭据不写进脚本。

##### 最小实践闭环：订单通知的重放
- 在事务中写订单和 outbox，再由中继发送到按订单 ID 分区的 topic。 消费端先以事件 ID 唯一约束记录进度，再在本地事务更新投影并提交消费偏移。 人为停止消费者后重放同一批消息，确认投影不重复、坏消息进入受控重试并保留载荷校验结论。
- 完成证据包括各分区顺序、重复投递实际结果、lag 恢复时间、毒消息退出策略和数据库与 topic 不一致时的补偿查询；不能通过手动跳过消息掩盖永久丢失。

##### 闭卷自测
<details class="qa-box">
<summary>1. 为什么三个消费者不能保证同键消息全有序？</summary>
<p>同一键只落一个分区，一个分区在一个组内同一时刻只分配给一个消费者。扩消费者不会打散该键。</p>
</details>
<details class="qa-box">
<summary>2. `acks=all` 表示已经处理成功吗？</summary>
<p>不。它表示分区领导等待配置的副本确认写入日志，不是下游业务已消费。</p>
</details>
<details class="qa-box">
<summary>3. 消费位点提交后宕机，业务写会丢吗？</summary>
<p>若先提交再写，可能丢。应在数据库事务成功后再提交；反过来则可能重放，由幂等吸收。</p>
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 记住 **消费者实例数 > 分区数时多出来的消费者永远干坐发呆**！保单订单状态严格有序必须用 **`order_id` 做 Message Key**。
2. 生产防丢三件套：`acks=all` + `replication.factor=3` + `min.insync.replicas=2` + `enable.idempotence=true`，**手动 Commit Offset**（先落库成功再提交，重复靠幂等）。
3. 遇到 **`Rebalance` 风暴** 第一时间查单批处理是否超 `max.poll.interval.ms`（调小 `max.poll.records` 或把耗时 IO 异步解耦）；积压千万条临时开 3 倍分区救火 Topic 搬运排空。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 常见问题：消费端单条处理慢超 `max.poll.interval.ms` 触发无限 Rebalance 停摆、分区数盲设太少扩容困难、业务直接拿无序多分区期望全局严格顺序。排查顺序：① 立刻查 Consumer Group 消费积压与 Rebalance 日志；② 把重活异步解耦或调低单批 `max.poll.records`；③ 有顺序需求按业务 ID 作 Key 路由到同一分区。

### 三、随身工具箱与老手组合口诀
- kafka-consumer-groups.sh（命令行实时盯死 LAG 积压与分配均衡）
- kcat (`kafkacat`)（超轻量生产/消费调试瑞士军刀）
- AKHQ / Kafka UI + Burrow（Lag 告警与集群可视化）

> **组合用法口诀**：KRaft 模式免维护 ZK → 生产者 `acks=all` + 幂等防丢重 → 消费端手动提交 offset 且盯死 Lag 曲线与 Rebalance 频率。


### 附：Kafka 核心参数与高发故障排查对照表

| 关键参数 / 现象 | 作用 / 典型表现 | 推荐基线与避坑 |
| :--- | :--- | :--- |
| **`acks`** | 生产者等几个副本落盘才算成功 | 核心账务/订单用 `acks=all` + `min.insync.replicas=2` + 幂等开启 |
| **`enable.auto.commit`** | 消费者是否后台自动提交位移 | 关键业务建议设 `false`，**业务处理落库成功后再手动 commit** 防丢消息 |
| **`max.poll.interval.ms`** | 两次 `poll()` 最大间隔 | 消费端单批逻辑慢或外部 HTTP 卡住会触发踢出消费组并反复 Rebalance |
| **Partition 数与并发** | 同组消费者并行上限等于分区数 | 消费者数多于分区数会空转闲置；分区太多会拉高句柄与选主开销 |
| **消费积压（Lag 暴涨）** | 生产速度远高于消费速度或某节点卡死 | 先查下游 DB/接口慢查询与报错率，再临时扩分区/批量消费或降级非核心逻辑 |
| **热点分区倾斜** | 某单一 Key 流量极大导致单节点打满 | 给热点 Key 加随机前缀打散（顺序不敏感时）并监控各分区字节速率 |


### 精通级毕业验收项目与交付标准（Apache Kafka 分布式消息队列深度实战：KRaft / 分区 / 零拷贝 / 积压治理）

- **综合实战任务**：设计一套缓存/检索/消息队列实战方案（含键设计、过期淘汰、积压与一致性策略）。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：内网隔离部署，设内存上限与防雪崩随机过期。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 模拟缓存击穿/消息重复消费/节点切换后系统仍能自稳并输出指标 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 把缓存当唯一真相来源，或自动提交位移导致故障丢消息 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
