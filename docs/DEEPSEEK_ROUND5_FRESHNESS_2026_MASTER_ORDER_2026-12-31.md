# DeepSeek 第五轮主控总任务单：2026 全站时效性核验、废弃 API 清理与新生态补强（2026-12-31）

> **状态**：`READY_FOR_DEEPSEEK`（PM 已签发；**全部 `R5-T1 ~ R5-T8` 清空并完成三次独立自检前，严禁每改完 1 个任务就停下来找用户或 PM 确认！**）  
> **核心目标**：消除全站剩余 **未标注废弃的老旧 API / EOL 版本**，同步 **2026-12 最新 LTS / 稳定基线与 `version_baseline` 双轨说明**（企业主流 LTS + 最新演进），补齐 **2026 新兴 AI Agent 生态框架对照**，严禁触碰 18 门镜像课！

---

## 0. 开工前置与不可越界红线（Gate 0）

- **仓库根目录**：`E:\ZeroToJobHub`
- **现行基线**：**`353` 门课程**（`IT=216, hobby=137`）/ **`43` 个一级分类**（含独立 `软件测试`、`嵌入式开发`、`Git / SVN`）/ **`11,423` 节正课** / **`70` 条路线** / **`96.97 MB`** / **`329` 张离线 WebP 图解** / **`353/353` 起源卡**
- **必读文件（3 份）**：
  1. `E:\ZeroToJobHub\docs\COURSE_AUTHORING_STANDARD.md`
  2. `E:\ZeroToJobHub\docs\deepseek_round5_state.json`
  3. `E:\ZeroToJobHub\prompts\deepseek_round5_freshness_prompt.md`

### 绝对红线（PM 终审一票否决）
1. **双轨基线原则（严禁一刀切删光企业老 LTS！）**：
   - 如 Java 写 **`JDK 21 LTS / Java 25 LTS`**（并标注公司老系统仍常见 `8 / 11 / 17`）；
   - `.NET` 纠正 **`.NET 9` 为 STS 而非 LTS**，现行 LTS 为 **`.NET 10 LTS`**；
   - Android 补入 **`Android 16 / API 36`**（注明 Google Play 目标 API 要求）；
   - 所有易变小版本号（如 `3.15.x`、`1.101.x`）**若无法当场联网核实，严禁写死具体补丁号，统一写「以官方最新文档为准」**！
2. **严禁触碰 18 门镜像 / 数据驱动课**：`practical-english-course` + 17 门 `source_dir != null` 镜像课（`mysql`/`postgresql`/`redis`/`springboot`/`java-mybatis`/`nodejs`/`c`/`cpp`/`linux`/`nginx`/`docker`/`android-framework`/`apple-dev`/`cocos`/`unity`/`ai-agent`/`embedded`）正文与内联 JS 零修改！
3. **保活红线**：每次用 `hobby_book_builder.py` 重建 HTML 后，必精准回注全部 `<figure class="ztjh-inline-illus">` 与 `.prereq-card`，再跑 `inject_origins.py` 保活起源卡；**严禁降级 `unified-theme.css?v=20`、`reader-chrome.js?v=13`、`course.css?v=11`、`course.js?v=10`！**
4. **严禁脚本套话 / 隐私泄露 / 破解链接 / `git commit` / `git push` / 浏览器 / 测试文件 / 改动分类与 `order`**；总体积控制 **≤ `99.5 MB`**。

---

## 1. 8 大具名任务清单（与 `docs/deepseek_round5_state.json` 一一对应）

### 【R5-T1｜后端语言与运行时 2026 基线同步（6 门）】
- `java-core-se-course`、`maven-gradle-build-course`、`kotlin-zero-to-job`、`python-zero-to-job`、`go-backend-course`、`csharp-dotnet-course`、`php-laravel-modern-backend`、`rust-systems-course`（共 8 门）：
  - **必纠错误**：`.NET 9` 误标 LTS → 改为 **`.NET 10 LTS`**（注明 `.NET 9` 为 STS）；`java-core-se-course` 与 `maven-gradle-build-course` 中 6 处未标废弃的 `SimpleDateFormat` 明确标「线程不安全/旧 API，改用 `java.time.format.DateTimeFormatter`」；`jvm-internals-gc-concurrency-tuning` 若有未标历史的 JDK 8/11 默认推荐一并标清（放 `R5-T2` 复查）。
  - 补入现代版本说明：`Java 21/25 LTS`、`Kotlin 2.x–2.5`、`Python 3.12–3.15`（注明无传统 LTS 概念、每版本支持 5 年 + `uv`）、`Go 1.22–1.27`（清理 3 处未标历史的 Go 1.18–1.21）、`PHP 8.4/8.5 + Laravel 12/13`、`Rust 2024 Edition`（6 周滚动发布机制）。

### 【R5-T2｜Web 前端与 Node 生态 2026 基线同步（6 门）】
- `javascript-core-course`、`typescript-language-course`、`typescript-vue3-course`、`react-core-course`、`react-nextjs-echarts-course`、`tailwind-design-system-components`、`webpack-build-course`、`uniapp-taro-cross-platform-course`：
  - 清理 `javascript-core-course` 中 `Node 16/18 EOL` 未标停服处，补充 **`Node.js LTS` 现行基线**（22/24/26，以 `nodejs.org` 为准）；
  - 清理 `typescript-vue3-course` 与 `uniapp-taro-cross-platform-course` 中未标历史的 `Vue 2` 处（明确 Vue 2 已于 2023-12-31 EOL）；
  - 补充 **React 19.x**（React Compiler / `useEffectEvent`）、**Next.js 16**、**Tailwind CSS v4.x**（Oxide Rust 引擎、`@theme` CSS-first）、**Vite 8 / Rolldown** 与 **TypeScript 6/7** 演进简述（易变处标「以官网为准」）。

### 【R5-T3｜移动端与跨端 2026 基线同步（3 门）】
- `android-app-zero-to-pro`、`harmonyos-arkts-course`、`flutter-dart-course`：
  - `android-app-zero-to-pro`：将 baseline 从 `Android 15` 升级并补充 **`Android 16 / API 36`** 目标要求；复核全部 **`4` 处 `AsyncTask` 提及**，确保每处均明确标注「Android 11 (API 30) 起已废弃 → 改用 Kotlin 协程」。
  - `harmonyos-arkts-course`：补充最新 HarmonyOS 版本演进提示，统一指向 `developer.huawei.com` 最新 API 文档。
  - `flutter-dart-course`：同步 `Flutter 3.x / Dart 3.x` 演进提醒（以 `flutter.dev` / `dart.dev` 为准）。

### 【R5-T4｜云原生、GitLab 与运维基线同步（2 门）】
- `gitlab-bitbucket-gitea-selfhost`、`kubernetes-sre-course`：
  - `gitlab-bitbucket-gitea-selfhost`：清理 `2` 处未标停服的 **`CentOS 7`**（明确 2024-06-30 已 EOL，改用 Ubuntu 24.04 LTS / Rocky Linux 9）。
  - `kubernetes-sre-course`：补充最新 K8s 1.3x 演进与 **Gateway API 取代旧 Ingress-nginx 趋势**（以 `kubernetes.io` 官方文档为准）。

### 【R5-T5｜ESP32 与嵌入式 2026 基线同步（1 门）】
- `esp32-idf-lvgl-iot-firmware-course`：补充 `ESP-IDF v5.x` 到 **`ESP-IDF v6.x`** 演进提示与升级自查清单（以 `docs.espressif.com` 为准）。

### 【R5-T6｜AI Agent 2026 新框架地图与废弃链清理（4 门）】
- `ai-app-architecture-llmops-gateway-course`、`ai-agent-usage-guide`、`mcp-a2a-agent-evals-course`、`ai-coding-ide-cursor-claudecode-course`：
  - 清理 `ai-app-architecture-llmops-gateway-course` 中未标废弃的 `ConversationChain`（改用 LCEL / LangGraph StateGraph）；
  - 清理 `ai-coding-ide-cursor-claudecode-course` 中未标线程不安全的 `SimpleDateFormat` 示例（若出现在 Java 对比里）；
  - **补入 2026 主流 Agent 框架选型速查表**：`LangGraph`、`OpenAI Agents SDK`、`Claude Agent SDK`、`Google ADK`、**`Microsoft Agent Framework`（整合原 Semantic Kernel + AutoGen）**、`CrewAI`、`Mastra`（TS 全栈）、`PydanticAI`（Python 类型安全），写清「适用场景 / 语言 / 什么时候别用」。

### 【R5-T7｜JVM 遗留默认建议复核（1 门）】
- `jvm-internals-gc-concurrency-tuning`：核查那 `1` 处未标历史的 `JDK 8/11` 默认推荐，补齐 **`JDK 21 LTS / JDK 25 LTS`** 双轨基线指引。

### 【R5-T8｜manifest `version_baseline` 与 `verified_date` 全量对齐（46 门旧日期 + 以上 27 门）】
- 仅更新 `data/courses.manifest.json` 中 **`version_baseline`**（对齐上述核实基线，如修正 `.NET 9 LTS` → `.NET 10 LTS`、`Android 15` → `Android 15/16 (API 36)`、`JDK 21 LTS` → `JDK 21/25 LTS` 等）与那 `46` 门仍为 `2026-12-28` 的 `verified_date` → `2026-12`（**严禁改动 `tracks`、`order`、`roadmaps`、`prereq_level`！**）。

---

## 2. 强制「三次独立自检（Triple-Pass）」与收尾交付

```text
FOR task_id IN [R5-T1 .. R5-T8]:
  Pass 1: 备份全部 ztjh-inline-illus 与 .prereq-card -> 原位精确更新过期表述与新生态对照 ->
          rebuild HTML -> 按 <article\b[^>]*\bid="lesson-N"[^>]*> 精准回注 -> 保留 v20 / v13。
  Pass 2: 逐条复查废弃 API / EOL 扫描器命中归零（未标历史的 SimpleDateFormat / AsyncTask /
          CentOS 7 / Node 16-18 / Vue 2 / ConversationChain / Go 1.18-1.21 = 0）；
          确认无伪造补丁号、无模板灌水、无 R2 黑名单、无外链抄袭。
  Pass 3: 校验 inline_illus=329、origin_cards=353、cards==toc==total、0 空卡、0 外链、
          0 &lt;!-- 泄漏、ztjh-deepdive open=72、总体积 ≤ 99.5 MB。
  落盘更新 docs/deepseek_round5_state.json -> 立刻下一任务，绝不中途停下问用户！

FINALIZE:
  1. python -B E:\ZeroToJobHub\scripts\inject_origins.py（353/353 保活）
  2. python -B E:\ZeroToJobHub\scripts\build_catalog.py（同步 index.html catalog.js?v=<hash>）
  3. python -B E:\ZeroToJobHub\scripts\release_check.py --check-only（PASS）
  4. python -B E:\ZeroToJobHub\scripts\verify_hub.py（PASS）
  5. 写入 E:\ZeroToJobHub\docs\DEEPSEEK_ROUND5_FINAL_REPORT_2026-12-31.md
     （含废弃/EOL 扫描前后对比、更新的 version_baseline 汇总表、18 门镜像零篡改声明、verify_hub.py 原样输出）
  6. 至此才一次性通知用户：「R5-T1 ~ R5-T8 全部完成并完成三次自检，请 PM 终审」
```
