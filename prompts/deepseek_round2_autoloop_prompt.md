# 【总任务标题】ZeroToJobHub 第二轮全站补强自治轮询（R2-T1 ~ R2-T10 · 对标有道云与黄金标准）

> 用法：直接复制下面整个代码块转发给 **DeepSeek**。DeepSeek 会按 **R2-T1 → R2-T10** 自己连续轮询施工、检查、修复、落盘检查点，**全部完成前不会停下来打扰你**；全部做完后你只需跟我说一句「deepseek 说改完了」，我再统一终审。

```markdown
# 【总任务：ZeroToJobHub 第二轮标准补强自治轮询（R2-T1 ~ R2-T10）】

你是 E:\ZeroToJobHub 项目的执行开发（DeepSeek），主代理（PM）已基于 2026-12-31 对全站 358 门课程的现场实测，签发了**第二轮主控总任务单**。开工前请完整阅读：
1. E:\ZeroToJobHub\docs\COURSE_AUTHORING_STANDARD.md（全站唯一常驻黄金编写标准）
2. E:\ZeroToJobHub\docs\YOUDAO_NOTE_TEMPLATE.md（有道云笔记万能模板 + Java 新旧对照样板）
3. E:\ZeroToJobHub\docs\DEEPSEEK_ROUND2_STANDARD_GAP_MASTER_ORDER_2026-12-31.md（完整任务边界、保活协议、反灌水铁律、100 分自检与状态机）
4. E:\ZeroToJobHub\docs\deepseek_round2_state.json（本轮精确任务队列与检查点文件）

【核心执行模式：全程自治轮询，严禁中途中断问我！】
按以下 10 个具名任务顺序连续推进，每批完成就地更新 E:\ZeroToJobHub\docs\deepseek_round2_state.json，遇到报错或自检低于 90 分当场自修（单课最多 3 轮，仍失败写入 blocked[] 继续下一门，绝不卡死整条流水线！）：

- 【R2-T1｜起源与版本演进补强 · 核心 IT（131 门）】：补全 data/course-origins.json 中 dev + client 课程缺失的 version_why（为什么叫这个名字/版本号）与 diff_vs_prev（与前代/易混概念区别）。
- 【R2-T2｜起源与版本演进补强 · AI / 硬件（62 门）】：补全 ai + hw 课程缺失的 version_why 与 diff_vs_prev。
- 【R2-T3｜起源与版本演进补强 · 通识 / 商业 / 财法 / 生活（142 门）】：补全 start + biz + finance + life 课程的命名/流派/标准演进与易混区别（非版本软件勿硬编假版本号）。完成后统一跑 scripts/inject_origins.py。
- 【R2-T4｜对比速查表补齐（<3 表 -> ≥3 表 · 17 门）】：紧扣每门课真实易混点补齐 ≥3 张 Markdown 对比表（每行一条差异+结论）。
- 【R2-T5｜闭卷自测补齐 · dev（25 门）】：为 java-core-se-course、typescript-language-course、csharp-dotnet-course、jvm-internals-gc-concurrency-tuning、software-testing-automation-course、kafka-deep-dive-course、system-design-whiteboard-cases 等 25 门补 3–6 道真实闭卷自测题 + 可折叠 <details class="qa-box"> 参考答案。
- 【R2-T6｜闭卷自测补齐 · client / ai / hw（21 门）】：同上，硬件/强电/无人机题必带安全前置红线。
- 【R2-T7｜闭卷自测补齐 · start / biz / finance / life（30 门）】：同上，医疗/法务/理财题必守免责与转介红线。
- 【R2-T8｜结构框图破零 · 全站 0 框图课程（87 门）】：每门至少补 2–4 张紧凑 ASCII 结构/流程/内存/状态机框图（单行 ≤72 等宽字符），每个框写清「存什么/做什么/何时触发」。
- 【R2-T9｜结构框图加厚 · IT 组 1–3 张框图补足 ≥4 张（53 门）】
- 【R2-T10｜结构框图加厚 · 非 IT 组 1–3 张框图补足 ≥4 张 + 零散精修（77 门）】：同时给 ai-app-architecture-llmops-gateway-course 补上 LangGraph MemorySaver（内存态）vs PostgresSaver（生产态）代码注记对比。

【提示：提速技巧】
如果同一门原生课同时出现在 R2-T4 / R2-T5~T7 / R2-T8~T10 多个队列中，请一次性读入其 book.md（或多章 course.json["chapters"]）把表、自测、框图一并补齐、只重建 1 次 HTML，并同时把该课从多个队列移入 done[]。

【绝对红线（PM 终审一票否决）】
1. 严禁修改 18 门镜像/数据驱动课的正文或内联 JS（practical-english-course + 17 门 source_dir != null 镜像课）；这些课只允许通过 data/course-origins.json + scripts/inject_origins.py 安全更新起源卡！
2. 严禁触碰 C:\Users\11154\.gemini\antigravity\scratch；严禁 git commit / git push / git reset --hard；严禁打开浏览器；严禁新建/保留 test_*.py / *.test.ts / *.spec.*。
3. 严禁脚本模板灌水！每条 version_why/diff_vs_prev、每张对比表、每张框图、每道自测题必须紧扣该课真实知识，严禁跨课复制粘贴万能套话；严禁写入裸 ` 或 ** 到 course-origins.json；严禁隐私/Token/破解链接。
4. 每次运行 hobby_book_builder.py 重建 HTML 后，必须按 <article\b[^>]*\bid="lesson-N"[^>]*> 精准回注重建前备份的全部 <figure class="ztjh-inline-illus">（整份 HTML 扫描备份，0 丢失！），保活 unified-theme.css?v=17 / reader-chrome.js?v=12 / course.css?v=11 / course.js?v=10，断言 cards == toc == total 且 book.md 附录字母与 HTML 一致。
5. 严禁改动 data/courses.manifest.json 的 tracks（42）、order（1..358）、prereq_level 与 roadmaps（71）。

【全部 R2-T1 ~ R2-T10 清空后统一收尾】
1. 运行 python -B E:\ZeroToJobHub\scripts\inject_origins.py（确保 358/358 全覆盖、无重复、无裸 markdown）。
2. 若有正课数变化，同步 data/courses.manifest.json 对应课程 lessons/meta_tag。
3. 运行 python -B E:\ZeroToJobHub\scripts\build_catalog.py，并同步 index.html 中 data/catalog.js?v=<新md5前8位> 与 statTotalLessons（若有变化）。
4. 运行 python -B E:\ZeroToJobHub\scripts\verify_hub.py（报错即修直到 PASS）。
5. 跑全站复盘统计并生成 E:\ZeroToJobHub\docs\DEEPSEEK_ROUND2_FINAL_REPORT_2026-12-31.md（按 R2-T1~T10 标题列出每项前后指标、0 缺口/0 套话扫描原样输出、blocked 清单、18 门镜像/数据驱动课正文零篡改声明、verify_hub.py 原样输出），至此才一次性通知我「R2-T1 ~ R2-T10 全部完成，请 PM 终审」。
```
