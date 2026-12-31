# ZeroToJobHub 第四轮深度自治轮询（R4-T1 ～ R4-T10）完工报告

日期：2026-12-31  
执行者：DeepSeek  
状态：`DONE`（等待 PM 终审）

## 一、总体结论

- R4 具名任务：**10 / 10 完成**。
- 覆盖原生课程：**15 门**，全部在 `course_checks` 留痕。
- 缺口关闭：**105 / 105**，`blocked = []`。
- 原位融写：**64 个**对应课节插入块，未把内容集中堆到课程末尾。
- 三次自检：15 门均为 `pass1/pass2/pass3 = ok/ok/ok`。
- 全站门禁：`verify_hub.py` **PASS**，`release_check.py --check-only` **PASS**。
- 全站实测：353 门课、11,423 节正课、**96.97 MB**，低于 101.0 MB 上限。
- 保活实测：**329** 张离线内联 WebP 图解、**353** 张起源卡、0 个外链脚本。
- 保护课程：17 门镜像课 + `practical-english-course` 共 18 门未修改，scratch 未触碰。

> 说明：本轮只补内容，不改正课节数、标题、摘要、分类、`order`、`roadmaps` 或 `prereq_level`。`statTotalLessons` 保持 **11,423**。

## 二、R4-T1 ～ R4-T10 任务与三检留痕

| 任务 | 课程 | 关闭缺口 | 原位章节块 | cards / toc / total | 图解 | 三次自检 |
|---|---|---:|---:|---|---:|---|
| R4-T1 | `java-core-se-course` | 7 | 7 | 35 / 35 / 35 | 3 | ok / ok / ok |
| R4-T2 | `jvm-internals-gc-concurrency-tuning` | 21 | 11 | 29 / 29 / 29 | 0 | ok / ok / ok |
| R4-T3 | `java-web-servlet-course` | 11 | 6 | 24 / 24 / 24 | 3 | ok / ok / ok |
| R4-T4 | `mybatis-plus-orm-course` | 1 | 1 | 25 / 25 / 25 | 3 | ok / ok / ok |
| R4-T4 | `design-patterns-ddd-course` | 1 | 1 | 33 / 33 / 33 | 0 | ok / ok / ok |
| R4-T5 | `spring-cloud-alibaba-course` | 10 | 5 | 26 / 26 / 26 | 3 | ok / ok / ok |
| R4-T6 | `network-os-sysdesign-course` | 6 | 4 | 35 / 35 / 35 | 0 | ok / ok / ok |
| R4-T6 | `dsa-algorithms-course` | 5 | 4 | 25 / 25 / 25 | 0 | ok / ok / ok |
| R4-T7 | `sql-zero-to-pro` | 13 | 5 | 26 / 26 / 26 | 2 | ok / ok / ok |
| R4-T8 | `mq-search-distributed` | 3 | 2 | 27 / 27 / 27 | 2 | ok / ok / ok |
| R4-T8 | `kafka-deep-dive-course` | 4 | 4 | 25 / 25 / 25 | 1 | ok / ok / ok |
| R4-T9 | `high-concurrency-net-io-course` | 8 | 3 | 25 / 25 / 25 | 0 | ok / ok / ok |
| R4-T9 | `distributed-systems-consensus-course` | 2 | 2 | 33 / 33 / 33 | 0 | ok / ok / ok |
| R4-T10 | `ai-app-architecture-llmops-gateway-course` | 8 | 5 | 35 / 35 / 35 | 0 | ok / ok / ok |
| R4-T10 | `career-interview-ai-portfolio` | 5 | 4 | 31 / 31 / 31 | 0 | ok / ok / ok |
| **合计** | **15 门** | **105** | **64** | 全部一致 | **17（R4 课内）** | **全部通过** |

### 三次独立自检留痕

- **Pass 1（查证与原创施工）**：逐课读取原课与 `course.json`，在对应概念章节原位融写；每门均重建 HTML，并按课号精准回注既有图解与 `.prereq-card`。
- **Pass 2（原创度、准确性与反灌水）**：105 项缺口逐项规范化命中；新增块对 R2 黑名单、外链 JavaGuide、模板套话、断行与 ASCII 框图宽度检查均为 0 异常。
- **Pass 3（保活、结构与体积）**：`cards == toc == total`；图解数量前后守恒；无重复真实 DOM ID；外链脚本为 0；`ztjh-deepdive` 全部保持 `open`；总体积为 96.97 MB。

最终复核原样摘要：

```text
tasks_done= 10 courses_checked= 15 blocked= 0
gaps_final= 105 missing= 0 marker_leaks= []
r4_course_figures= 17 r4_origin_cards= 15
site_root_courses= 353 site_figures= 329 site_origin_cards= 353
```

## 三、修补过程说明

首轮 `verify_hub.py` 发现 R4 内部施工标记（`<!-- ZTJH_R4:... -->`）被构建器转义成页面可见的 `&lt;!--`。正文和缺口未受影响；随后清除 64 个施工标记，逐课重建 HTML、重新回注全部原图解与 `.prereq-card`，再跑 `inject_origins.py`、`build_catalog.py`、`release_check.py --check-only` 与 `verify_hub.py`，最终全绿。

## 四、原创正文抽样（四门跨组别）

### 1. JVM：CMS 的历史位置与版本事实

> CMS 在 JDK 9 已被标记为废弃，JDK 14 正式移除，现代生产环境不要把 `-XX:+UseConcMarkSweepGC` 当成可用选项。教材讲它是为了理解 G1、ZGC 等收集器的设计取舍和旧系统迁移，不是为了继续在新项目里启用。

### 2. SQL：Redo Log、Binlog 与两阶段提交

> 两阶段提交的核心顺序是：事务准备阶段把 Redo 标记为 prepare 并落盘；随后写 Binlog；Binlog 完成并满足持久化条件后，再把 Redo 标记为 commit。崩溃恢复时，如果看到 prepare 的 Redo，会根据对应 Binlog 是否完整决定提交还是回滚。

### 3. Kafka：ISR 与 OSR 不是“坏副本名单”

> ISR（In-Sync Replicas）是当前与 Leader 保持足够同步的副本集合，通常包含 Leader；OSR（Out-of-Sync Replicas）则是暂时落后、未在 ISR 中的副本。一个 Follower 恢复并追到足够靠后的位置后可以重新加入。

### 4. AI 架构：Function Calling、MCP 与后端鉴权

> Function Calling（工具调用）让模型输出“想调用哪个工具、参数是什么”的结构化结果，真正执行仍由应用后端完成。MCP 是连接模型客户端与外部工具、资源、提示服务的开放协议，但不自动带来安全；schema 校验只保证参数形状，资源归属、租户隔离与动作权限必须在服务端硬鉴权。

## 五、技术红线自检

- **Java/JVM**：`JDK 15` 起偏向锁默认禁用并标记废弃；`CMS` 明确写为 `JDK 14` 移除；现代 GC 日志使用 `-Xlog:gc*`，并标明旧参数不应用于新部署。
- **分布式锁**：`Redisson` Watchdog 只负责锁续期，不保证业务成功；`Redlock` 明确写出异步模型、GC 停顿、网络分区与时钟假设的争议，并补充 `fencing token`。
- **AI 工具安全**：`MCP` 与 `Function Calling` 的 schema 校验不等于权限校验，明确要求服务端按租户、资源归属与动作做硬鉴权。
- **数据库与缓存**：区分 MVCC 快照读与当前读、Redo/Binlog 层次、Cache-Aside 与延时双删边界，不把最终一致描述为“绝对不会脏读”。
- **内容规范**：新增正文为原创大白话；无 `javaguide.cn` 链接；无 R2 黑名单；无“以后讲/TODO/FIXME”；ASCII 框图均为闭合结构且单行宽度符合限制。

## 六、R4-T1 ～ R4-T10 补齐内容索引

- **R4-T1**：`serialVersionUID`、SPI、语法糖、Unsafe、JDK 动态代理、ThreadLocal、AQS。
- **R4-T2**：破坏双亲委派、CMS、Shenandoah、三色标记、jps/jstat/jmap/jstack、JFR、Async-profiler、GC 日志、LongAdder、Condition、CountDownLatch、CyclicBarrier、Semaphore、ThreadLocal、CompletableFuture、内存屏障、偏向锁、轻量级锁。
- **R4-T3**：Spring IoC、AOP、循环依赖、Bean、事务传播、事务失效、RESTful、Sa-Token、Spring Security、Spring AI、LangChain4j。
- **R4-T4**：MyBatis 真批量插入；Spring 框架中的模式组合。
- **R4-T5**：Dubbo、Spring AI Alibaba、LangChain4j、LangGraph4j、AgentScope、Snowflake、雪花算法、Redisson、Redlock、漏桶。
- **R4-T6**：OSI、NAT、ICMP、FIFO、LRU、LFU；跳表、SkipList、AVL、B+树、LFU。
- **R4-T7**：非聚簇索引、最左匹配、索引下推、ICP、ReadView、Undo Log、Redo Log、Binlog、两阶段提交、脏读、不可重复读、意向锁、临键锁。
- **R4-T8**：NameServer、延迟队列、消息丢失；OSR、位移提交、事务消息、顺序消息。
- **R4-T9**：LengthFieldBasedFrameDecoder、多级缓存、Caffeine、缓存穿透、缓存击穿、缓存雪崩、双写一致性、延时双删；BASE、Seata。
- **R4-T10**：Spring AI、LangChain4j、LangGraph4j、AgentScope、Prompt 注入、Function Calling、多级缓存、人工确认；八股、校招、社招、项目亮点、复习时间表。

## 七、统一收尾与门禁原样输出

收尾顺序：

```powershell
python -B E:\ZeroToJobHub\scripts\inject_origins.py
python -B E:\ZeroToJobHub\scripts\build_catalog.py
python -B E:\ZeroToJobHub\scripts\release_check.py --check-only
python -B E:\ZeroToJobHub\scripts\verify_hub.py
```

`inject_origins.py` 最终输出：

```text
[OK] inject_origins: updated=15 / 353, missing=0
```

`build_catalog.py` 最终输出：

```text
[OK] courses=353 (IT=216, hobby=137), lessons=11423, total_size=96.97MB, catalog.js=578.7KB, course-details.js=558.6KB, search-index.js=1589.4KB (17126 headings)
```

`index.html` 已同步：

```text
data/catalog.js?v=1576712a
statTotalLessons = 11,423
```

`release_check.py --check-only` 原样输出：

```text
[OK] CSS brace balance verified (4 files)
[OK] JS syntax verified (5 files)
[OK] release_check --check-only passed
```

`verify_hub.py` 原样输出：

```text
Verified HTML files scanned: 665
Courses: 353 (IT=216, hobby=137), Lessons=11423, Size=96.97MB
Unique done keys: 353 / 353
External scripts: 0, gstatic remnants: 0
Scratch source path absent on this Windows user (skipped); mirrored courses intact in courses/: 17/17
PASS: ZeroToJobHub static portal passed all checks!
```

## 八、改动范围与红线确认

- 修改的正文范围：仅 R4-T1 ～ R4-T10 对应的 **15 门原生课** `chapters/book.md` 及其课程 HTML。
- 通过规定脚本生成的登记/索引产物：`data/catalog.js`、`data/course-details.js`、`data/search-index.js`、`index.html` 的目录版本哈希与 `docs/deepseek_round4_state.json`。
- 起源卡：通过 `scripts/inject_origins.py` 保活，最终 353 张；未手改保护课程。
- **未修改**：17 门镜像课、`practical-english-course`、分类与 `order`、路线图、`prereq_level`、`assets/*`、`styles.v4.css`、`scripts/*`、`course-runtime/*`、`verify_hub.py`。
- 主题运行时保持当前高版本：`unified-theme.css?v=19`、`reader-chrome.js?v=13`，未降级 `v18/v12`；`course.css?v=11`、`course.js?v=10` 保持。
- 未触碰 `C:\Users\11154\.gemini\antigravity\scratch`。
- 未新建/保留测试文件，未打开浏览器，未执行 `git add`、`git commit`、`git push`、`git reset --hard`。
- 检查点状态：`docs/deepseek_round4_state.json` 为 `DONE`，`blocked=[]`，15 门 `course_checks` 全部保留 Pass 1/2/3 留痕。
