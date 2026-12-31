# DeepSeek 第四轮主控总任务单：对标 JavaGuide 全章 105 项核心缺口补强自治轮询（2026-12-31）

> **状态**：`READY_FOR_DEEPSEEK`（PM 已签发；**全部 `R4-T1 ~ R4-T10` 清空并完成三次独立自检前，严禁每改完 1 个任务就停下来找用户或 PM 确认！**）  
> **参考依据**：`docs/JAVAGUIDE_NOTE_BENCHMARK_2026-12-31.md`（基于 `https://javaguide.cn/` 8 大模块目录梳理，**100% 原创重写，严禁抄袭原文！**）

---

## 0. 开工前置与不可越界红线（Gate 0）

- **仓库根目录**：`E:\ZeroToJobHub`
- **现行基线**：**`359` 门课程**（`IT=216, hobby=143`）/ **`43` 个一级分类**（含独立 `软件测试`）/ **`11,619` 节正课** / **`71` 条路线** / **`98.78 MB`** / **`329` 张离线 WebP 图解** / **`359/359` 起源卡**
- **必读文档（4 份）**：
  1. `E:\ZeroToJobHub\docs\COURSE_AUTHORING_STANDARD.md`（9 大黄金法则 + 6 层语义着色 + MVC/MVVM + DAO/DTO/VO）
  2. `E:\ZeroToJobHub\docs\JAVAGUIDE_NOTE_BENCHMARK_2026-12-31.md`（JavaGuide 8 大模块地图与 105 项缺口矩阵）
  3. `E:\ZeroToJobHub\docs\deepseek_round4_state.json`（精确队列：`10` 个具名任务、`15` 门原生课）
  4. `E:\ZeroToJobHub\prompts\deepseek_round4_javaguide_prompt.md`

### 绝对红线（PM 终审一票否决）
1. **原创红线**：**绝不复制粘贴 `javaguide.cn` 原文、图片或独家题解！** 一律用本项目「教授级导师 × 20 年老师傅」大白话、对比表、ASCII 框图与可验证命令原创讲透。
2. **现代版本准确红线**：
   - Java 基线按 **Java 21 LTS / Java 25 LTS**，明确标出 **偏向锁自 JDK 15 起默认禁用/废弃**、**CMS 自 JDK 14 移除**、`Spring Boot 3.x / 4.x`、`Sa-Token` 与 `Spring Security 6.x`（涉及易变版本号提示「以官方最新文档为准」）。
   - `Redlock` 必须客观交代其分布式时钟假设争议，不要吹成绝对无懈可击。
   - AI Agent 必须强调：**Function Calling / MCP 参数 Schema 只保证格式，业务租户隔离与越权校验必须在后端服务硬鉴权！**
3. **18 门镜像 / 数据驱动课严禁触碰**：`springboot-zero-to-job`、`java-mybatis-handbook`、`mysql-zero-to-job`、`postgresql-course`、`redis-zero-to-job` 等全部 `source_dir != null` 镜像与 `practical-english-course` 零修改！
4. **反灌水 & 体积红线**：严禁脚本批量模板拼接句子，严禁出现 R2 黑名单套话，严禁把所有缺口硬堆成干巴巴的“名词解释大字典”（**必须讲清：是什么 + 为什么 + 对比/框图 + 真实坑点 + 什么时候不要用**）；全站总体积控制在 **≤ `101.0 MB`**（当前 `98.78 MB`，本轮健康增量约 `+0.15 ~ +0.8 MB`）。
5. **保活红线**：每次用 `hobby_book_builder.py` 重建 HTML 后，必按 `<article\b[^>]*\bid="lesson-N"[^>]*>` 精准回注全部原 HTML `<figure class="ztjh-inline-illus">` 与 `.prereq-card`，再跑 `inject_origins.py` 保活起源卡；**严禁降级 `unified-theme.css?v=18`、`reader-chrome.js?v=12`、`course.css?v=11`、`course.js?v=10`！**
6. **严禁 Git / 浏览器 / 测试文件 / 分类变更**：严禁 `git commit` / `git push` / `git reset --hard`、严禁打开浏览器、严禁新建/保留 `test_*.py` / `*.test.ts` / `*.spec.*`、严禁改动 `tracks`（43）、`order`（1..359）、`roadmaps`（71）、`prereq_level`；仅在正课节数真有变化时同步对应 `lessons` / `meta_tag`。

---

## 1. 10 大具名任务清单（与 `docs/deepseek_round4_state.json` 一一对应）

- **【R4-T1｜Java 基础进阶补透（`java-core-se-course` · 7 项）】**
  - 补透：`serialVersionUID`（兼容与反序列化安全）、`SPI` 机制（对比 API）、语法糖（编译期解糖真相）、`Unsafe`（现代替代 `VarHandle` 与禁用红线）、JDK 动态代理（对比 CGLIB 与接口限制）、`ThreadLocal`（导引 + 内存泄漏防坑）、`AQS` 概念导引（衔接并发调优课）。
- **【R4-T2｜JVM 调优与 JUC 并发深水区（`jvm-internals-gc-concurrency-tuning` · 21 项）】**
  - 补透：`破坏双亲委派`（JDBC SPI / Tomcat / OSGi）、`CMS`（JDK 14 已移除历史对照）、`Shenandoah`、`三色标记`（增量更新 vs 原始快照 SATB）、`jps / jstat / jmap / jstack / JFR / Async-profiler` 线上排障命令与预期输出、`GC日志`（现代 `-Xlog:gc*` 取代老 `-XX:+PrintGCDetails`）、`LongAdder` vs `AtomicLong`、`Condition`、`CountDownLatch / CyclicBarrier / Semaphore` 三兄弟对比、`ThreadLocal`、`CompletableFuture`（自定义线程池防公共池阻塞）、`内存屏障`、`偏向锁（JDK 15+ 已废弃） / 轻量级锁 / 重量级锁` 演进。
- **【R4-T3｜JavaWeb 到 Spring 全家桶过渡桥（`java-web-servlet-course` · 11 项）】**
  - 补透：面向学完 Servlet 即将跃迁 Spring Boot 的衔接专题——`Spring IoC`、`AOP`、`Bean` 生命周期、`循环依赖`（三级缓存原理与何时解不了）、`事务传播`、`事务失效` 8 大坑、`RESTful` 规范、`Sa-Token` vs `Spring Security` 选型、Java AI 入门预览（`Spring AI` / `LangChain4j`）。
- **【R4-T4｜ORM 批量性能与 Spring 设计模式（`mybatis-plus-orm-course` + `design-patterns-ddd-course` · 2 项）】**
  - `mybatis-plus-orm-course`：补透**真批量插入**（`rewriteBatchedStatements=true`、MyBatis Batch Executor vs MP `saveBatch` 逐条陷阱与分批 500–1000 条实战）。
  - `design-patterns-ddd-course`：补一张 **`Spring` 框架中的 8 大经典设计模式对照表**（工厂、单例、JDK/CGLIB 代理、模板方法、观察者、责任链、适配器、策略）。
- **【R4-T5｜分布式微服务与 Java AI 生态（`spring-cloud-alibaba-course` · 10 项）】**
  - 补透：`Dubbo`（vs HTTP/OpenFeign 选型）、`Snowflake` 雪花算法（64 位结构框图 + **时钟回拨** 3 种解法）、`Redisson`（Watchdog 看门狗）与 `Redlock`（客观交代争议）、`漏桶` vs 令牌桶/滑动窗口、Java AI 生态地图（`Spring AI Alibaba` / `LangChain4j` / `LangGraph4j` / `AgentScope`）。
- **【R4-T6｜计算机网络、OS 与数据结构底层（`network-os-sysdesign-course` + `dsa-algorithms-course` · 11 项）】**
  - `network-os-sysdesign-course`：`OSI` 七层 vs `TCP/IP` 四层对照、`NAT`、`ICMP`（`ping`/`traceroute` 原理）、页面置换算法 **`FIFO / LRU / LFU`** 对比。
  - `dsa-algorithms-course`：**跳表（`SkipList`）**、`AVL` 树 vs 红黑树、**`B+` 树**（为何数据库选它）、`LFU` 缓存设计。
- **【R4-T7｜MySQL / InnoDB 内核与事务锁（`sql-zero-to-pro` · 13 项）】**
  - 补透：`聚簇 vs 非聚簇索引`、`最左匹配`、`索引下推 (ICP)`、`脏读 / 不可重复读 / 幻读`、`MVCC`（`ReadView` + `Undo Log` 版本链框图）、**`Redo Log` + `Binlog` 两阶段提交（2PC）**、**`意向锁`** 与 **`临键锁 (Next-Key Lock)`**。
- **【R4-T8｜消息队列核心与 Kafka 可靠性（`mq-search-distributed` + `kafka-deep-dive-course` · 7 项）】**
  - `mq-search-distributed`：RocketMQ `NameServer` 架构、`延迟队列`（RabbitMQ DLX/插件 vs RocketMQ 定时消息）、全链路 **`消息丢失`** 三段防丢（生产者/Broker/消费者）。
  - `kafka-deep-dive-course`：`OSR`（与 `ISR/AR` 关系）、`位移提交`（自动 vs 手动防漏防重）、`事务消息`、`顺序消息`（单 Partition Key 路由与多线程消费坑）。
- **【R4-T9｜Netty、多级缓存与分布式一致性（`high-concurrency-net-io-course` + `distributed-systems-consensus-course` · 8 项）】**
  - `high-concurrency-net-io-course`：Netty `LengthFieldBasedFrameDecoder` 解粘包拆包、**`多级缓存`（本地 `Caffeine` + Redis）**、**`缓存穿透 / 击穿 / 雪崩`** 对策表、**`双写一致性`（Cache-Aside / `延时双删` / Binlog 异步删）**。
  - `distributed-systems-consensus-course`：`BASE` 理论（与 `CAP` / `ACID` 对比）、`Seata`（AT/TCC/Saga/XA 四模式选型与适用边界）。
- **【R4-T10｜AI 网关安全 + Java AI 编排 + 面试方法论（`ai-app-architecture-llmops-gateway-course` + `career-interview-ai-portfolio` · 13 项）】**
  - `ai-app-architecture-llmops-gateway-course`：Java AI 编排生态（`Spring AI` / `LangChain4j` / `LangGraph4j` / `AgentScope`）、`Prompt 注入` 隔离防线、`Function Calling` 后端语义鉴权与越权熔断、`多级缓存`（语义/精确/Prompt 前缀缓存）、**`人工确认 (Human-in-the-loop)`** 审批断点。
  - `career-interview-ai-portfolio`：**`八股`** 正确理解法（拒绝死背）、**`校招` vs `社招`** 考察重心对比表、**`项目亮点`** 量化改造示范、**`复习时间表`**（4 周冲刺节奏）。

---

## 2. 强制「三次独立自检（Triple-Pass）」与自治轮询流程

```text
FOR task_id IN [R4-T1 .. R4-T10]:
  逐门读取 state.tasks[task_id] 里的 slug 与 missing_topics：

  【Pass 1 · 查证与原创施工】
    - 仅在核实前提下写现代版本号/命令（无法联网核实处注明“以官方最新文档为准”）。
    - 备份原 HTML 全部 <figure class="ztjh-inline-illus"> 与 .prereq-card。
    - 在该课合适章节原地融写（不要全堆成末尾补丁垃圾桶！），讲清「是什么/为什么/对比表/框图/真实坑点/反适用边界」，100% 涵盖 missing_topics。
    - 用 hobby_book_builder.py 重建 HTML -> 按 <article\b[^>]*\bid="lesson-N"[^>]*> 精准回注全部图解与 .prereq-card -> 保持 unified-theme.css?v=18 / reader-chrome.js?v=12。

  【Pass 2 · 原创度、技术准确性与反灌水审查】
    - 检查是否 100% 命中该课全部 missing_topics？
    - 检查有无抄袭腔/模板套话/R2 黑名单？
    - 检查技术硬伤（偏向锁 JDK 15+ 废弃、CMS JDK 14 移除、Redlock 争议、MCP 参数校验不等于权限鉴权、GC 日志 -Xlog:gc*、Cache-Aside vs 延时双删顺序）。
    - ASCII 框图单行 ≤ 72 等宽字符，不切断中文词语。

  【Pass 3 · 保活、结构与体积校验】
    - 校验：inline_illus 守恒、cards == toc == total、0 空课卡、0 外部 CDN <script>、0 真实重复 DOM id、附录字母同步、ztjh-deepdive 保持 open、单课增量合理。
    - 任一项失败 -> 原地自修并重跑 Pass 3（最多 3 轮，仍失败写入 blocked[] 继续下一任务）。

  更新 docs/deepseek_round4_state.json -> 立刻推进下一任务，绝不中途停下问用户！

FINALIZE:
  1. 运行 python -B E:\ZeroToJobHub\scripts\inject_origins.py（359/359 起源卡保活）
  2. 若有正课数变化，同步 data/courses.manifest.json 对应课程 lessons / meta_tag
  3. 运行 python -B E:\ZeroToJobHub\scripts\build_catalog.py，同步 index.html 中 catalog.js?v=<hash>
  4. 运行 python -B E:\ZeroToJobHub\scripts\verify_hub.py（PASS）+ release_check.py --check-only（PASS）
  5. 确认全站 105 项缺口全数清零（105 -> 0）、总体积 ≤ 101.0 MB、18 门镜像课零改动、R2 黑名单 = 0
  6. 写入验收报告：E:\ZeroToJobHub\docs\DEEPSEEK_ROUND4_FINAL_REPORT_2026-12-31.md
     （按 R4-T1~R4-T10 列出补齐项数、三次自检留痕、抽样 4 门原创正文片段、verify_hub.py 原样输出）
  7. 至此才一次性通知用户：「R4-T1 ~ R4-T10 全部完成并完成三次自检，请 PM 终审」
```
