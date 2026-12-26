# 分布式消息队列与搜索引擎：Kafka / RabbitMQ / RocketMQ / ES（22 课 + 2 附录）

> **官方权威文档直链**（适配基线：`Kafka · RabbitMQ · RocketMQ · Elasticsearch` · 核验 `2026-12`）：[Apache Kafka 文档](https://kafka.apache.org/documentation/) · [RabbitMQ 文档](https://www.rabbitmq.com/docs) · [Apache RocketMQ](https://rocketmq.apache.org/docs/) · [Elasticsearch 文档](https://www.elastic.co/guide/en/elasticsearch/reference/current/index.html)
> *安全提示：Kafka、RabbitMQ、ES 生产环境**务必开启认证鉴权与内网隔离**，绝不把 9200 / 9092 / 5672 / 15672 裸露公网！*

> **前置知识与本课定位**：请先掌握 [《Linux 基础》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)、[《Docker》](../docker-devops-course/零基础到云原生运维与Docker全能实战教程.html) 及任一后端语言（Java/Go/Python/Node）。本课把 [《Spring Cloud Alibaba》](../spring-cloud-alibaba-course/SpringCloudAlibaba_微服务与中间件实战教程.html) 与 [《网络与系统设计》](../network-os-sysdesign-course/计算机网络_OS_消息队列与系统设计深入教程.html) 中零散的 MQ 和搜索彻底串成完整体系！

## 阶段一：为什么需要消息队列（第 1–5 课）
### 第 1 课 `【核心必学】` MQ 三大核心价值：异步、解耦、削峰填谷
用户下单后同步发短信 + 扣积分 + 通知物流，既慢又容易因为短信接口挂掉导致下单失败！塞进 MQ 后主流程毫秒级返回，下游各自慢慢消化。
### 第 2 课 `【核心必学】` 三大主流 MQ 怎么选？（不盲从！）
| 选型 | 强项 | 常见场景 |
| --- | --- | --- |
| **RabbitMQ** | 路由灵活、延迟低、上手简单 | 业务异步任务、中小微服务 |
| **RocketMQ** | 金融/电商级、原生延迟消息与事务消息 | 订单超时关单、国内 Java 微服务 |
| **Kafka** | 超高吞吐、日志持久化、生态霸主 | 埋点日志、CDC 数据流、大数据管道 |
### 第 3 课 `【核心必学】` RabbitMQ 模型：Exchange、Queue 与 Binding
理解 Direct / Topic / Fanout 交换机、确认机制（ACK）与死信队列（DLX）。
### 第 4 课 `【进阶精通】` Kafka 核心：Topic、Partition、Offset 与 Consumer Group
顺序写磁盘 + 零拷贝（`sendfile`）是 Kafka 百万 TPS 吞吐的秘密！记住：**同一消费组里，一个 Partition 同一时刻最多被 1 个消费者消费**（增加并发就得增加分区数！）。
### 第 5 课 `【进阶精通】` RocketMQ 特色：延迟消息与事务消息
“下单 15 分钟未支付自动关单”就是延迟消息经典战场！

## 阶段二：MQ 三大灵魂拷问（面试必考！）（第 6–10 课）
### 第 6 课 `【核心必学】` 怎么保证消息“不丢”？
三段全守住：① 生产者等 Broker 确认（`acks=all` + 失败重试/本地消息表）；② Broker 多副本落盘；③ **消费者处理完业务逻辑再手动提交 ACK / Offset！**
### 第 7 课 `【核心必学】` 怎么保证“不重复消费”？（幂等设计）
网络抖动必然带来至少一次投递（At-Least-Once）。**下游必须靠唯一业务键（如订单号 + 唯一索引 / Redis 去重 / 状态机条件更新）做到幂等！**
### 第 8 课 `【核心必学】` 怎么保证“顺序消费”？
Kafka/RocketMQ 只保证 **单分区/单队列内有序**！把同一个 `order_id` 的创建/付款/取消路由到同一个 Partition，并在消费端单线程或按 Key 排队处理。
### 第 9 课 `【核心必学】` 消息积压百万条怎么紧急救援？
先修复报错根因 → 临时扩容消费节点/分区或转存转发主题加速泄洪 → 监控 `Consumer Lag` 回到正常基线！
### 第 10 课 `【核心必学】` 死信队列（DLQ）与毒消息隔离
遇到怎么重试都解析失败的“毒消息”，重投 3 次后直接送进死信队列并报警人工排查，**绝不能卡死整条正常消费队列！**

<details>
<summary>自测：为什么分布式 MQ 几乎总是承诺“至少一次投递”而不是神秘的“绝对只投递一次”？</summary>
跨网络 ACK 丢失在物理上无法彻底消除。所以工程标准是在链路中允许极少量重复，由消费端通过数据库唯一约束、状态机或幂等键安全去重。
</details>

## 阶段三：Elasticsearch 搜索引擎通关（第 11–17 课）
### 第 11 课 `【核心必学】` 为什么 `LIKE '%手机%'` 慢成蜗牛？认识倒排索引！
MySQL 全表模糊搜索要从头扫 1000 万行；**ES 把文档拆成词条（Term）并建立“词 → 文档 ID 列表”的倒排索引**，像查字典目录一样毫秒级命中！
### 第 12 课 `【核心必学】` ES 基础概念与关系库对照
`Index`（类似表）→ `Document`（JSON 行）→ `Mapping`（字段类型定义）→ **`Shard`（主/副本分片）**。
### 第 13 课 `【核心必学】` 分词器（Analyzer）与中文搜索（IK）
`text` 字段会分词做全文检索（如“智能手机”拆词），`keyword` 字段不分词做精确匹配与聚合（如订单状态、城市 ID）！
### 第 14 课 `【核心必学】` DSL 查询：布尔组合、过滤与高亮
善用 **`filter` 上下文**（不计算相关性评分且自动走缓存，比 `must` 更快！）；深分页别用 `from=100000`，改用 **`search_after`**！
### 第 15 课 `【核心必学】` 聚合分析（Aggregations）与向量混合搜索
支持多维分桶统计；现代 ES 也支持结合 kNN 向量做 **BM25 + 语义混合检索**（直接服务 RAG 知识库！）。
### 第 16 课 `【进阶精通】` MySQL ↔ ES 双写一致性怎么保？
**禁止在业务里简单同时写完 MySQL 再顺手写 ES 就当完事！** 推荐靠 **Canal/Debezium 监听 binlog 异步同步** 或 MQ + 定期全量对账兜底。
### 第 17 课 `【进阶精通】` ES 常见性能与集群健康（Green/Yellow/Red）
控制合理分片大小（常见 10–50GB/分片，别建几千个空小分片！）、留一半物理内存给 OS 文件缓存、关注 JVM Heap 不要超过约 `32GB`（指针压缩阈值）。

## 阶段四：运维、安全与通关实战（第 18–22 课）
### 第 18 课 `【核心必学】` 大消息别塞 MQ / 监控必看指标
MQ 用来传轻事件（ID/状态），10MB 大文件放对象存储只传 URL；盯紧 Kafka `Lag`、ES 磁盘水位与 Heap 使用率。
### 第 19 课 `【核心必学】` 轻量替代方案（小项目省钱省事）
小体量业务完全可以用 Redis Streams 或 PostgreSQL 队列表 + `pg_trgm`/`pgvector`，等真正扛不住再上独立 Kafka + ES 集群！
### 第 20 课 `【核心必学】` 安全加固清单（防勒索抹库！）
历史上无数裸露无密码的 ES 9200 端口被爬虫秒级删库勒索！必开 TLS/账号密码/内网防火墙并定期快照备份。
### 第 21 课 `【求职考证】` 高频面试 5 连问
Kafka 为什么快、如何保证不丢不重有序、RabbitMQ vs RocketMQ vs Kafka、ES 倒排索引与 `text` vs `keyword`、MySQL 与 ES 同步方案。
### 第 22 课 `【通关实战】` 本地 Docker 跑通“下单异步发通知 + 幂等去重”小实验
用 `docker-compose` 拉起 RabbitMQ（或 Kafka）+ 简单生产者/消费者脚本，模拟重复投递同一 `order_id` 2 次并验证消费端只入库 1 次！

<details>
<summary>自测：为什么 Elasticsearch 里做深分页（如第 10000 页）禁止直接用 from/size？</summary>
集群协调节点需要从每个分片拉回前 from+size 条记录再全局排序丢掉前面大部分，内存与 CPU 会瞬间飙高甚至 OOM；应改用 search_after 游标分页。
</details>

## 附录
### 附录 A 常见术语速查
- **Partition / Queue**：分区/队列；**Offset**：消费进度游标；**Consumer Lag**：积压未消费条数；**DLQ**：死信队列；**倒排索引**：词条→文档列表；**`search_after`**：高性能深分页游标。

### 附录 B 5 大生产高频坑点
1. ES `9200` 无密码裸露公网被扫库清空。
2. Kafka 消费者未设合理 `max.poll.interval.ms` 导致不断 Rebalance 抖动。
3. 消费逻辑未做幂等，重放一次数据重复入账。
4. 把 10MB 图片/视频 Base64 直接塞进消息体。
5. ES 用默认动态 Mapping 让字段类型错乱或分片爆炸。

### 附录 C：MQ 死信消费与 Elasticsearch `_analyze` / `search_after` 请求样例

```json
// 1) 检查分词效果（查搜不到词的第一步）
POST /products/_analyze
{
  "analyzer": "ik_smart",
  "text": "无线蓝牙降噪耳机"
}

// 2) 深翻页禁用 from=50000，改用 search_after + 排序唯一键
POST /products/_search
{
  "size": 20,
  "sort": [
    { "created_at": "desc" },
    { "id": "asc" }
  ],
  "search_after": ["2026-12-26T10:00:00Z", "p_1024"],
  "query": {
    "term": { "status": "ON_SALE" }
  }
}
```

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 引入 MQ 前先问自己：**真的需要解耦/削峰/异步吗？** 单机定时扫表就能稳跑的小业务，硬上集群只会平白多一套运维炸弹。
2. 不管 Kafka、RabbitMQ 还是 RocketMQ，**消费端必须天生幂等**（按业务唯一 ID 去重！），因为分布式网络保证的是“至少一次”，**重复投递是常态不是 Bug**！
3. Elasticsearch 永远当**可从主库重建的派生检索库**，绝不要当唯一账本；本课通识看完，建议继续看站内独立的《Kafka 深度实战》与《ES / OpenSearch 深入》！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：MQ 消费者没做幂等导致重复扣款发短信、无死信队列一条毒消息无限重试堵死整组消费、ES 把状态枚举误存 `text` 导致分词搜乱套。救火顺序：① 消费端立即挂幂等去重表/唯一索引；② 限制重试次数把毒消息挪进 DLQ 人工排查；③ ES 精确字段改 `keyword` 并用别名重建索引。

### 三、随身工具箱与老手组合口诀
- AKHQ / Kafka UI（可视化透视 Topic/消费组 Lag 积压）
- Elasticvue / OpenSearch Dashboards（轻量查索引 Mapping 与 DSL 调试）
- RabbitMQ Management UI（实时看队列速率、Unacked 与死信）

> **组合用法口诀**：MQ 生产端确认落盘 + 消费端必写幂等与 DLQ → ES 改 mapping 一律「建新索引 → 全量同步 → 切 alias」零停机 → 盯消费积压与分片均衡。

### 四、「一招验真」带徒弟自检
- **通关动作**：设计一段“消费同一条订单支付成功消息 2 次”的测试逻辑，验证数据库最终只记 1 笔流水且第 2 次不会抛错卡死队列。
