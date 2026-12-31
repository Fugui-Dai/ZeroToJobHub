# 【总任务标题】ZeroToJobHub 第五轮自治轮询：2026 时效性核验、废弃 API 清理与新生态补强（R5-T1 ~ R5-T8）

> 用法：直接复制下面整个代码块转发给 **DeepSeek**。它会按 **R5-T1 → R5-T8** 连续自治轮询、核验修复、**完成 3 次独立自检**，全部做完后才通知你找我终审！

```markdown
# 【总任务：ZeroToJobHub 第五轮 · 2026 时效性与废弃 API 清理（R5-T1 ~ R5-T8 · 强制三次自检）】

你是 E:\ZeroToJobHub 项目的执行开发（DeepSeek）。请先完整阅读以下 3 份文件再开工：
1. E:\ZeroToJobHub\docs\COURSE_AUTHORING_STANDARD.md
2. E:\ZeroToJobHub\docs\DEEPSEEK_ROUND5_FRESHNESS_2026_MASTER_ORDER_2026-12-31.md（完整任务规格、双轨基线原则、红线与 Triple-Pass 自检）
3. E:\ZeroToJobHub\docs\deepseek_round5_state.json（8 个具名任务与精确队列）

【执行模式：全程自治轮询，严禁中途中断问我！】
按 R5-T1 ~ R5-T8 顺序连续推进，每门必过 Pass 1（备份图解/prereq-card + 精确原位修正 + 重建回注）-> Pass 2（废弃 API/EOL 清零、无假版本号、无模板套话）-> Pass 3（图解=329、起源卡=353、cards==toc==total、0 &lt;!-- 泄漏、v20/v13 未降级、总体积 ≤ 99.5 MB）：

- 【R5-T1｜后端语言与运行时 2026 基线同步（8 门）】：修正 .NET 9 误标 LTS -> .NET 10 LTS；清理未标历史的 SimpleDateFormat 与 Go 1.18–1.21；补齐 Java 21/25 LTS、Kotlin 2.x–2.5、Python 3.12–3.15、PHP 8.4/8.5 + Laravel 12/13、Rust 2024 Edition。
- 【R5-T2｜Web 前端与 Node 生态 2026 基线同步（8 门）】：清理 Node 16/18 与 Vue 2 未标 EOL 处；补齐 React 19.x / Next.js 16 / Tailwind CSS v4.x / Vite 8(Rolldown) / TypeScript 6/7 演进说明。
- 【R5-T3｜移动端与跨端 2026 基线同步（3 门）】：Android 升级补入 Android 16 (API 36) 并逐处标注 AsyncTask 废弃；HarmonyOS 与 Flutter/Dart 同步官方最新文档说明。
- 【R5-T4｜云原生、GitLab 与运维基线同步（2 门）】：清理 CentOS 7 未标 EOL 处；补入 K8s 1.3x 与 Gateway API 替代 Ingress-nginx 趋势。
- 【R5-T5｜ESP32 与嵌入式 2026 基线同步（1 门）】：补入 ESP-IDF v5.x -> v6.x 演进提示。
- 【R5-T6｜AI Agent 2026 新框架地图与废弃链清理（4 门）】：清理 ConversationChain 与 SimpleDateFormat 未标废弃处；补齐 2026 Agent 框架选型表（LangGraph / OpenAI Agents SDK / Claude Agent SDK / Google ADK / Microsoft Agent Framework / CrewAI / Mastra / PydanticAI）。
- 【R5-T7｜JVM 遗留默认建议复核（1 门）】：核查 JDK 8/11 默认推荐，补齐 JDK 21/25 LTS 双轨指引。
- 【R5-T8｜manifest version_baseline 与 verified_date 全量对齐】：同步修正 version_baseline 并将 46 门旧 verified_date（2026-12-28）对齐 2026-12（严禁改 tracks/order/roadmaps/prereq_level！）。

【绝对红线（PM 终审一票否决）】
1. 双轨基线原则：保留老项目常见 LTS（如 JDK 21/17/8），不要一刀切删光；无法核实的细小补丁号统一写“以官方最新文档为准”，严禁瞎编！
2. 严禁触碰 18 门镜像/数据驱动课与 scratch 原目录！严禁 git commit/push/reset --hard、开浏览器、建测试文件、降级 unified-theme.css?v=20 / reader-chrome.js?v=13！
3. 严禁产生 &lt;!-- HTML 注释泄漏！严禁写入模板套话或 R2 黑名单！

【全部 R5-T1 ~ R5-T8 完成后统一收尾】
依次运行 inject_origins.py -> build_catalog.py（同步 index.html catalog.js?v=<hash>）-> release_check.py --check-only -> verify_hub.py（PASS），写入 E:\ZeroToJobHub\docs\DEEPSEEK_ROUND5_FINAL_REPORT_2026-12-31.md，再一次性通知我「R5-T1 ~ R5-T8 全部完成并完成三次自检，请 PM 终审」。
```
