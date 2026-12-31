# 【总任务标题】ZeroToJobHub 第四轮自治轮询：对标 JavaGuide 全章 105 项核心缺口补强（R4-T1 ~ R4-T10）

> 用法：直接复制下面整个代码块转发给 **DeepSeek**。它会按 **R4-T1 → R4-T10** 连续自治轮询、查证资料、原创融写、**完成 3 次独立检查与自修**，全部做完后才通知你找我终审！

```markdown
# 【总任务：ZeroToJobHub 第四轮 · 对标 JavaGuide 105 项缺口自治轮询（R4-T1 ~ R4-T10 · 强制三次自检）】

你是 E:\ZeroToJobHub 项目的执行开发（DeepSeek）。请先完整阅读以下 4 份文件再开工：
1. E:\ZeroToJobHub\docs\COURSE_AUTHORING_STANDARD.md（9 大黄金法则 + 6 层语义着色 + 架构与安全红线）
2. E:\ZeroToJobHub\docs\JAVAGUIDE_NOTE_BENCHMARK_2026-12-31.md（JavaGuide 8 大模块知识地图与 105 项缺口矩阵）
3. E:\ZeroToJobHub\docs\DEEPSEEK_ROUND4_JAVAGUIDE_MASTER_ORDER_2026-12-31.md（完整任务规格、技术准确红线、Triple-Pass 三次自检与收尾交付）
4. E:\ZeroToJobHub\docs\deepseek_round4_state.json（10 个具名任务、15 门原生课与精确缺项清单）

【执行模式：全程自治轮询，严禁中途中断问我！】
按 R4-T1 ~ R4-T10 顺序连续推进，每门课原地融写进对应章节（拒绝堆在末尾当垃圾桶！），并强制通过：
- Pass 1（查证现代版本 + 原创融写 + 备份图解/prereq-card + 重建 HTML + 精准回注）
- Pass 2（技术准确性/反抄袭/反套话/ASCII 框图 ≤72 字符不切断中文审查）
- Pass 3（图解守恒、cards==toc==total、0 空课卡、0 外链、附录字母同步、起源卡保活、体积合理校验）
每门结果记录进 deepseek_round4_state.json 的 course_checks[slug]，失败原地自修（最多 3 轮，仍失败写进 blocked[] 继续下一门）：

- 【R4-T1｜Java 基础进阶补透（java-core-se-course · 7 项）】
- 【R4-T2｜JVM 调优与 JUC 并发深水区（jvm-internals-gc-concurrency-tuning · 21 项）】
- 【R4-T3｜JavaWeb 到 Spring 全家桶过渡桥（java-web-servlet-course · 11 项）】
- 【R4-T4｜ORM 批量性能与 Spring 设计模式（mybatis-plus-orm-course + design-patterns-ddd-course · 2 项）】
- 【R4-T5｜分布式微服务与 Java AI 生态（spring-cloud-alibaba-course · 10 项）】
- 【R4-T6｜计算机网络、OS 与数据结构底层（network-os-sysdesign-course + dsa-algorithms-course · 11 项）】
- 【R4-T7｜MySQL / InnoDB 内核与事务锁（sql-zero-to-pro · 13 项）】
- 【R4-T8｜消息队列核心与 Kafka 可靠性（mq-search-distributed + kafka-deep-dive-course · 7 项）】
- 【R4-T9｜Netty、多级缓存与分布式一致性（high-concurrency-net-io-course + distributed-systems-consensus-course · 8 项）】
- 【R4-T10｜AI 网关安全 + Java AI 编排 + 面试方法论（ai-app-architecture-llmops-gateway-course + career-interview-ai-portfolio · 13 项）】

【绝对红线（PM 终审一票否决）】
1. 100% 原创大白话讲透，严禁抄袭 javaguide.cn 原文或配图！严禁脚本套话灌水！
2. 必纠现代版本细节：偏向锁自 JDK 15 废弃、CMS 自 JDK 14 移除、GC 日志用 -Xlog:gc*、Redlock 客观交代争议、MCP/Function Calling 参数校验≠业务越权鉴权。
3. 严禁修改 18 门镜像/数据驱动课（含 springboot-zero-to-job / java-mybatis-handbook / mysql-zero-to-job / postgresql-course / redis-zero-to-job）与 scratch 原目录！
4. 严禁 git commit/push/reset --hard、开浏览器、建测试文件、改动 tracks(43)/order(1..359)/roadmaps(71)/prereq_level、降级 unified-theme.css?v=18 / reader-chrome.js?v=12；全站总体积控制 ≤ 101.0 MB。

【全部 R4-T1 ~ R4-T10 完成后统一收尾】
依次运行 inject_origins.py → build_catalog.py（同步 index.html catalog.js?v=<hash>）→ release_check.py --check-only → verify_hub.py（PASS），核验 105 项缺口全数清零，写入 E:\ZeroToJobHub\docs\DEEPSEEK_ROUND4_FINAL_REPORT_2026-12-31.md（含 4 门原创正文抽样），至此才一次性通知我「R4-T1 ~ R4-T10 全部完成并完成三次自检，请 PM 终审」。
```
