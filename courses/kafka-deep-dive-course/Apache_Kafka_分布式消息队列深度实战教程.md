# Apache Kafka 分布式消息队列深度实战：KRaft / 分区 / 零拷贝 / 积压治理

> **官方直链**（适配基线：`Apache Kafka 3.9/4.x · KRaft` · 核验 `2026-12`）：[Kafka 官方文档](https://kafka.apache.org/documentation/) · [KRaft 模式说明](https://kafka.apache.org/documentation/#kraft) · [Debezium CDC 官网](https://debezium.io/)
> *定位说明：本课是对 [《消息队列与搜索引擎通识》](../mq-search-distributed/分布式消息队列与搜索引擎_Kafka_RabbitMQ_RocketMQ_ES教程.html) 的**大厂级 Kafka 独立深挖版**！*

## 阶段一：架构真相与 KRaft（第 1–6 课）
### 第 1 课 `【核心必学】` Kafka 为什么快到每秒百万条？（顺序写盘 + 页缓存 + 零拷贝 `sendfile`）
### 第 2 课 `【核心必学】` **告别 ZooKeeper**：Kafka 4.0 全面进入 **`KRaft`** 自带 Raft 元数据模式！
### 第 3 课 `【核心必学】` `Topic`、`Partition`、`Segment` 与 **`Offset`（只追加不可变日志）**
### 第 4 课 `【核心必学】` 交互估算器：分区并行度、副本与积压排空时间
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `kafka_partition_lag_lab`。
### 第 5 课 `【核心必学】` 副本机制：`Leader / Follower`、`ISR` 与 `HW / LEO` 水位线
### 第 6 课 `【核心必学】` 单分区严格有序 vs 全局无序（订单状态流必用 **`order_id` 当 Key**！）

## 阶段二：生产者不丢不重（第 7–12 课）
### 第 7 课 `【核心必学】` **不丢消息铁律**：`acks=all` + `min.insync.replicas=2` + `replication.factor=3`
### 第 8 课 `【核心必学】` 批处理加速：`batch.size`、`linger.ms` 与 `lz4 / zstd` 压缩
### 第 9 课 `【核心必学】` 幂等生产者（`enable.idempotence=true`）与跨分区事务
### 第 10 课 `【核心必学】` **“Exactly-Once” 真相**：端到端仍需下游消费幂等或 Outbox！
### 第 11 课 `【核心必学】` 最小 Python 生产者/消费者模板（`confluent-kafka`）
```python
from confluent_kafka import Producer
p = Producer({"bootstrap.servers": "127.0.0.1:9092", "acks": "all", "enable.idempotence": True})
p.produce("orders", key="ORD_101", value='{"status":"PAID"}')
p.flush(5)
```
### 第 12 课 `【核心必学】` 大消息陷阱（默认 `1MB` 上限——图片/视频放 S3，Kafka 只传 URL！）

## 阶段三：消费者组、`Rebalance` 风暴与积压治理（第 13–19 课）
### 第 13 课 `【核心必学】` **消费者数量 > 分区数时，多出来的消费者永远空转摸鱼！**
### 第 14 课 `【核心必学】` **`Rebalance` 风暴头号杀手**：消费太慢超 `max.poll.interval.ms`！
### 第 15 课 `【核心必学】` 手动提交 Offset（先处理落库，再 Commit 防丢；重复靠幂等！）
### 第 16 课 `【核心必学】` **消息积压千万条怎么 10 分钟救急排空？**
临时新建一个 3 倍分区数的救火 Topic → 起轻量转发组并发搬运 → 3 倍消费者集群并行消费！
### 第 17 课 `【核心必学】` 死信队列（DLQ）与毒丸消息隔离
### 第 18 课 `【核心必学】` 日志压缩（`cleanup.policy=compact`）：按 Key 只保留最新状态
### 第 19 课 `【核心必学】` Kafka Connect 与 Debezium CDC 实时同步数据库 Binlog

## 阶段四：集群运维、安全与压测（第 20–24 课）
### 第 20 课 `【核心必学】` 热点分区倾斜排查与监控关键指标（`UnderReplicatedPartitions`！）
### 第 21 课 `【核心必学】` ACL / SASL_SCRAM / mTLS 安全防裸奔（绝不开放 `9092` 公网）
### 第 22 课 `【核心必学】` 无盘痛点与下一代分层存储（Tiered Storage / S3）
### 第 23 课 `【核心必学】` 常见 Kafka 选型陷阱：需要复杂延迟队列/优先级/事务回查请评估 RocketMQ/RabbitMQ！
### 第 24 课 `【核心必学】` 毕业实战：本地 Docker 单节点 KRaft 压测并模拟消费者重启零丢失

<details>
<summary>自测：一个 Topic 只有 6 个分区，团队把消费者实例从 6 台扩到了 12 台，吞吐为什么完全没有提升？</summary>
Kafka 规定同一消费者组内，每个分区同一时刻只能分配给 1 个消费者线程以保证分区内顺序消费；因此多余的 6 个实例会处于完全空闲状态，必须先增加分区数才能提高组内并行度。
</details>

<details>
<summary>自测：生产环境想尽量不丢消息，acks、副本数和 min.insync.replicas 推荐如何搭配？</summary>
通常设置 Topic 副本因子 replication.factor=3、min.insync.replicas=2，同时生产者设置 acks=all（-1），保证至少有 2 个 ISR 副本落盘确认后才返回成功。
</details>

## 附录 A：核心参数速查
`acks=all` · `enable.idempotence=true` · `enable.auto.commit=false` · `max.poll.records` 按单批耗时调小防 Rebalance！
## 附录 B：配套衔接
- 事务发件箱与分布式一致性 → [《分布式系统深入》](../distributed-systems-consensus-course/分布式系统深入_CAP_Raft_分布式锁_事务_幂等与容错教程.html)

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 记住 **消费者实例数 > 分区数时多出来的消费者永远干坐发呆**！保单订单状态严格有序必须用 **`order_id` 做 Message Key**。
2. 生产防丢三件套：`acks=all` + `replication.factor=3` + `min.insync.replicas=2` + `enable.idempotence=true`，**手动 Commit Offset**（先落库成功再提交，重复靠幂等！）。
3. 遇到 **`Rebalance` 风暴** 第一时间查单批处理是否超 `max.poll.interval.ms`（调小 `max.poll.records` 或把耗时 IO 异步解耦）；积压千万条临时开 3 倍分区救火 Topic 搬运排空！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：消费端单条处理慢超 `max.poll.interval.ms` 触发无限 Rebalance 停摆、分区数盲设太少扩容困难、业务直接拿无序多分区期望全局严格顺序。救火顺序：① 立刻查 Consumer Group 消费积压与 Rebalance 日志；② 把重活异步解耦或调低单批 `max.poll.records`；③ 有顺序需求按业务 ID 作 Key 路由到同一分区。

### 三、随身工具箱与老手组合口诀
- kafka-consumer-groups.sh（命令行实时盯死 LAG 积压与分配均衡）
- kcat (`kafkacat`)（超轻量生产/消费调试瑞士军刀）
- AKHQ / Kafka UI + Burrow（Lag 告警与集群可视化）

> **组合用法口诀**：KRaft 模式免维护 ZK → 生产者 `acks=all` + 幂等防丢重 → 消费端手动提交 offset 且盯死 Lag 曲线与 Rebalance 频率。

### 四、「一招验真」带徒弟自检
- **通关动作**：模拟把一条消费耗时拉长超过 poll 间隔，亲眼看到 Consumer 被踢出引发 Rebalance 日志，然后通过调整 `max.poll.records` 恢复平稳。
