# JavaGuide（`javaguide.cn`）全章对标与 ZeroToJobHub 缺口分析（2026-12-31）

> **版权与原创红线声明**：本文仅依据公开网站 **`https://javaguide.cn/`** 的章节目录与技术主题进行**原创知识地图梳理与站内缺口对标**。**严禁复制或照搬任何第三方站点的原文、配图或独家题解**；所有后续补强内容必须用本项目《课程编写黄金标准》的原创大白话、现代 LTS 版本与实测命令重新撰写，并遵循 `docs/COURSE_AUTHORING_STANDARD.md`。

---

## 一、JavaGuide 8 大核心模块全景地图

| 模块 | 代表主题（结构梳理） | 对应站内原生可施工课程（禁改 18 门镜像） |
| :--- | :--- | :--- |
| **1. Java 基础与集合** | 值传递、序列化/`serialVersionUID`、泛型通配符、反射、JDK/CGLIB 动态代理、`BigDecimal`、`SPI`、语法糖、`Unsafe`、枚举、`ArrayList`/`LinkedList`/`HashMap`/`ConcurrentHashMap`、Java 8–21 新特性（`Stream`/`Optional`/`record`/`sealed`/虚拟线程） | `java-core-se-course` |
| **2. Java 并发与 JVM** | 运行时数据区、类加载与双亲委派/破坏双亲委派、GC 算法与收集器（CMS/G1/ZGC/Shenandoah）、三色标记/记忆集/卡表、`jps/jstat/jmap/jstack/Arthas/JFR/Async-profiler`、GC 日志、AQS/CAS/ABA/`LongAdder`/`ReentrantLock`/`Condition`/`CountDownLatch`/`CyclicBarrier`/`Semaphore`/`ThreadLocal`/`CompletableFuture`/内存屏障/`happens-before`/锁升级与偏向锁废弃 | `jvm-internals-gc-concurrency-tuning` |
| **3. 常用框架与 ORM** | Spring IoC/AOP、Bean 生命周期与三级缓存循环依赖、事务传播与失效场景、Spring Boot 自动装配、RESTful、Sa-Token / Spring Security；MyBatis `#{}` vs `${}`、一/二级缓存、插件拦截器、分页、真批量插入与 `N+1`；Netty 主从 Reactor / `ByteBuf` / 粘包拆包 | `java-web-servlet-course`、`mybatis-plus-orm-course`、`high-concurrency-net-io-course` |
| **4. 计算机基础与算法** | OSI 七层 / TCP/IP 四层、ARP/NAT/ICMP、TCP 三次握手/四次挥手/滑动窗口/拥塞控制、HTTP/1.1–3.0、TLS；进程线程/IPC/死锁/页面置换（FIFO/LRU/LFU）、`select/poll/epoll`/零拷贝；跳表、AVL、红黑树、B+ 树、Trie、布隆过滤器、LRU/LFU | `network-os-sysdesign-course`、`dsa-algorithms-course` |
| **5. 数据库与缓存** | InnoDB 聚簇/非聚簇索引、最左匹配、覆盖索引/回表、索引下推（ICP）、事务隔离级别、脏读/不可重复读/幻读、MVCC（ReadView + Undo Log）、Redo Log 与 Binlog 两阶段提交、意向锁/临键锁（Next-Key）；多级缓存/Caffeine、缓存穿透/击穿/雪崩、双写一致性/延时双删 | `sql-zero-to-pro`、`high-concurrency-net-io-course`（禁改镜像 `mysql-zero-to-job`、`redis-zero-to-job`、`postgresql-course`） |
| **6. 分布式与微服务** | CAP/BASE、Paxos/Raft/ZAB、Dubbo vs HTTP、ZooKeeper/Nacos、2PC/3PC/TCC/Saga/Seata/本地消息表、分布式锁（Redisson/Watchdog/Redlock 争议）、Snowflake 雪花算法与时钟回拨、网关/令牌桶/漏桶/滑动窗口/熔断降级 | `spring-cloud-alibaba-course`、`distributed-systems-consensus-course` |
| **7. 消息队列** | 异步/解耦/削峰、RocketMQ（NameServer/Broker/事务/顺序/延迟/死信）、RabbitMQ（Direct/Fanout/Topic/Headers）、Kafka（KRaft/ISR/OSR/位移提交/零拷贝/防丢/积压/幂等） | `mq-search-distributed`、`kafka-deep-dive-course` |
| **8. 设计模式、AI 工程化与求职** | SOLID + Spring 中的经典设计模式（单例/工厂/代理/模板/观察者/责任链/策略/适配器）；Java/后端 AI 生态（Spring AI / Spring AI Alibaba / LangChain4j / LangGraph4j / AgentScope）、RAG、Prompt 注入与 MCP 工具越权防御、人工确认（Human-in-the-loop）、Token 限流与多级缓存；校招/社招差异、复习时间表、项目亮点与“八股”正确用法 | `design-patterns-ddd-course`、`ai-app-architecture-llmops-gateway-course`、`career-interview-ai-portfolio` |

---

## 二、现场实测缺口矩阵（15 门原生课 · `309` 词核验 → `105` 项真实缺口）

| 对应任务 | 目标原生课程 | 覆盖率 | 实测真实缺口清单（必须补透，拒绝堆名词！） |
| :--- | :--- | :---: | :--- |
| **`R4-T1`** | `java-core-se-course` | `22/29` | `serialVersionUID`、`SPI`、语法糖、`Unsafe`、JDK 动态代理、`ThreadLocal`、`AQS`（导引级讲解并衔接并发调优课） |
| **`R4-T2`** | `jvm-internals-gc-concurrency-tuning` | `16/37` | `破坏双亲委派`、`CMS`、`Shenandoah`、`三色标记`、`jps`、`jstat`、`jmap`、`jstack`、`JFR`、`Async-profiler`、`GC日志`、`LongAdder`、`Condition`、`CountDownLatch`、`CyclicBarrier`、`Semaphore`、`ThreadLocal`、`CompletableFuture`、`内存屏障`、`偏向锁`（标注 JDK 15+ 已废弃）、`轻量级锁` |
| **`R4-T3`** | `java-web-servlet-course` | `5/16` | `Spring IoC`、`AOP`、`Bean` 生命周期、循环依赖、`事务传播`、`事务失效`、`RESTful`、`Sa-Token`、`Spring Security`、`Spring AI`、`LangChain4j`（定位为 Servlet → Spring 生态平滑过渡指南） |
| **`R4-T4`** | `mybatis-plus-orm-course` & `design-patterns-ddd-course` | `15/16` & `18/19` | `批量插入`（真批量 RewriteBatchedStatements vs 循环单条 `saveBatch` 坑）；`Spring` 中的 8 大设计模式对照表 |
| **`R4-T5`** | `spring-cloud-alibaba-course` | `13/23` | `Dubbo`、`Snowflake` 雪花算法（与时钟回拨）、`Redisson`、`Redlock`（客观交代 Martin Kleppmann 争议与工程边界）、`漏桶`、`Spring AI Alibaba`、`LangChain4j`、`LangGraph4j`、`AgentScope` |
| **`R4-T6`** | `network-os-sysdesign-course` & `dsa-algorithms-course` | `26/32` & `10/15` | `OSI`、`NAT`、`ICMP`、`FIFO`、`LRU`、`LFU`；`跳表 SkipList`、`AVL`、`B+树`、`LFU` |
| **`R4-T7`** | `sql-zero-to-pro` | `8/21` | `非聚簇索引`、`最左匹配`、`索引下推 (ICP)`、`ReadView`、`Undo Log`、`Redo Log`、`Binlog`、`两阶段提交`、`脏读`、`不可重复读`、`意向锁`、`临键锁 (Next-Key)` |
| **`R4-T8`** | `mq-search-distributed` & `kafka-deep-dive-course` | `15/18` & `10/14` | `NameServer`、`延迟队列`、`消息丢失` 全链路三段防丢；`OSR`、`位移提交`、`事务消息`、`顺序消息` |
| **`R4-T9`** | `high-concurrency-net-io-course` & `distributed-systems-consensus-course` | `9/17` & `21/23` | `LengthFieldBasedFrameDecoder`、`多级缓存`、`Caffeine`、`缓存穿透/击穿/雪崩`、`双写一致性`、`延时双删`；`BASE`、`Seata` |
| **`R4-T10`** | `ai-app-architecture-llmops-gateway-course` & `career-interview-ai-portfolio` | `9/17` & `7/12` | `Spring AI`、`LangChain4j`、`LangGraph4j`、`AgentScope`、`Prompt 注入`、`Function Calling`（与 MCP 语义鉴权边界）、`多级缓存`、`人工确认 (Human-in-the-loop)`；`八股` 正确用法、`校招` vs `社招`、`项目亮点`、`复习时间表` |

> **保护红线**：严禁修改 `springboot-zero-to-job`、`java-mybatis-handbook`、`mysql-zero-to-job`、`postgresql-course`、`redis-zero-to-job` 等全部 **18 门镜像/数据驱动课**！
