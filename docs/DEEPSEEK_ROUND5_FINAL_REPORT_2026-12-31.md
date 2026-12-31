# DeepSeek 第五轮全站时效性核验与 2026 基线同步终审报告

- 日期：2026-12-31
- 任务范围：`R5-T1` ～ `R5-T8`
- 最终状态：`DONE`（`docs/deepseek_round5_state.json`）
- 结论：`release_check.py --check-only` 与 `verify_hub.py` 均 PASS；未标历史的废弃/EOL 命中为 0。

## 1. 改动文件清单

### 1.1 课程正文与重建 HTML（27 门）

以下 27 门的 `chapters/book.md` 原地更新，并用 `scripts/hobby_book_builder.py` 重建主 HTML；图解与 `.prereq-card` 按课节回注，随后执行 `inject_origins.py`。

- R5-T1：`java-core-se-course`、`maven-gradle-build-course`、`kotlin-zero-to-job`、`python-zero-to-job`、`go-backend-course`、`csharp-dotnet-course`、`php-laravel-modern-backend`、`rust-systems-course`
- R5-T2：`javascript-core-course`、`typescript-language-course`、`typescript-vue3-course`、`react-core-course`、`react-nextjs-echarts-course`、`tailwind-design-system-components`、`webpack-build-course`、`uniapp-taro-cross-platform-course`
- R5-T3：`android-app-zero-to-pro`、`harmonyos-arkts-course`、`flutter-dart-course`
- R5-T4：`gitlab-bitbucket-gitea-selfhost`、`kubernetes-sre-course`
- R5-T5：`esp32-idf-lvgl-iot-firmware-course`
- R5-T6：`ai-app-architecture-llmops-gateway-course`、`ai-agent-usage-guide`、`mcp-a2a-agent-evals-course`、`ai-coding-ide-cursor-claudecode-course`
- R5-T7：`jvm-internals-gc-concurrency-tuning`

### 1.2 数据、首页与状态文件

- `E:\ZeroToJobHub\data\courses.manifest.json`：27 门 `version_baseline`、46 门 `verified_date` 更新；未改 `tracks(43)`、`order(1..353)`、`roadmaps(70)`、`prereq_level`。
- `E:\ZeroToJobHub\data\catalog.js`、`data\course-details.js`、`data\search-index.js`：由 `scripts\build_catalog.py` 重建。
- `E:\ZeroToJobHub\index.html`：`data/catalog.js?v=1576712a` 更新为 `data/catalog.js?v=12e5753f`；`statTotalLessons` 保持 `11,423`。
- `E:\ZeroToJobHub\docs\deepseek_round5_state.json`：8 个任务完成、三检留痕、`blocked=[]`、最终状态 `DONE`。
- `E:\ZeroToJobHub\docs\DEEPSEEK_ROUND5_FINAL_REPORT_2026-12-31.md`：本报告。

### 1.3 未触碰的边界

- 未修改 `assets/*`、`scripts/*`、`course-runtime/*`、`verify_hub.py`。
- 未修改 `practical-english-course` 与 17 门镜像/数据驱动课（共 18 门受保护课程）。
- 未触碰 `C:\Users\11154\.gemini\antigravity\scratch`；本机该路径不存在，`verify_hub.py` 已按规则跳过并确认 `courses/` 内 17/17 镜像完整。
- 未新增或保留 `test_*.py`、`*.test.ts`、`*.spec.*` 测试文件。
- 未执行 `git add` / `git commit` / `git push` / `git reset --hard`；未打开浏览器。

## 2. manifest `version_baseline` 更新汇总（27 门）

| 任务 | 课程 | 更新前 | 更新后 |
|---|---|---|---|
| R5-T1 | `java-core-se-course` | JDK 21 LTS | JDK 21/25 LTS · 老项目 JDK 8/11/17 兼容轨 |
| R5-T1 | `maven-gradle-build-course` | Maven 3.9 · Gradle 8.x DSL | JDK 21/25 LTS · Maven 3.9 · Gradle 8.x DSL |
| R5-T1 | `kotlin-zero-to-job` | Kotlin 2.x · JDK 17/21 · Gradle | Kotlin 2.x–2.5 · K2 · JDK 21/25 LTS · Gradle |
| R5-T1 | `python-zero-to-job` | Python 3.11/3.12 · uv | Python 3.12–3.15 · uv · 每版本约 5 年支持 |
| R5-T1 | `go-backend-course` | Go 1.22+ | Go 1.22–1.27 · module/workspace |
| R5-T1 | `csharp-dotnet-course` | .NET 8/9 LTS · C# | .NET 10 LTS · .NET 9 STS · C# |
| R5-T1 | `php-laravel-modern-backend` | PHP 8.4 · Laravel 12 · PHP-FPM/Nginx · Octane | PHP 8.4/8.5 · Laravel 12/13 · PHP-FPM/Nginx · Octane |
| R5-T1 | `rust-systems-course` | Rust 1.8x · Cargo · Tokio | Rust stable · 2024 Edition · Cargo · Tokio · 6 周滚动发布 |
| R5-T2 | `javascript-core-course` | ECMAScript 2024+ · WHATWG HTML/DOM · Canvas 2D · OffscreenCanvas | Node.js 22/24/26 LTS · ECMAScript 2024+ · WHATWG HTML/DOM · Canvas 2D · OffscreenCanvas |
| R5-T2 | `typescript-language-course` | TypeScript 5.x | TypeScript 5.x–7 演进 · 编译器锁定 |
| R5-T2 | `typescript-vue3-course` | Vue 3 · TypeScript · Pinia · Vue Router | Vue 3 · TypeScript · Pinia · Vue Router · Vue 2 EOL 2023-12-31 |
| R5-T2 | `react-core-course` | React 19 / Vite（2026） | React 19.x · React Compiler / useEffectEvent 演进 · Vite |
| R5-T2 | `react-nextjs-echarts-course` | React 19 · Next.js App Router · ECharts 5/6 | React 19 · Next.js 16 App Router · ECharts 5/6 |
| R5-T2 | `tailwind-design-system-components` | Tailwind CSS 现代 CSS-first 配置 · WAI-ARIA APG · WCAG 2.2 | Tailwind CSS v4.x · Oxide · @theme CSS-first · WAI-ARIA APG · WCAG 2.2 |
| R5-T2 | `webpack-build-course` | Webpack 5 / Node.js LTS（2026） | Webpack 5 · Vite 8/Rolldown 演进 · Node.js LTS |
| R5-T2 | `uniapp-taro-cross-platform-course` | uni-app (Vue 3 + Vite) / Taro 4 (React) | uni-app (Vue 3 + Vite) / Taro 4 (React) · Vue 2 EOL 2023-12-31 |
| R5-T3 | `android-app-zero-to-pro` | Android 15 / Compose · 2026 | Android 16 / API 36 · Compose · 2026 |
| R5-T3 | `harmonyos-arkts-course` | HarmonyOS NEXT / API 12+ · 2026 | HarmonyOS NEXT/5/6 演进 · developer.huawei.com 最新 API |
| R5-T3 | `flutter-dart-course` | Flutter 3.x · Dart 3.x | Flutter 3.x stable · Dart 3.x · Impeller |
| R5-T4 | `gitlab-bitbucket-gitea-selfhost` | 2026 官方文档与工具核验 | Ubuntu 24.04 LTS / Rocky Linux 9 · CentOS 7 EOL 2024-06-30 |
| R5-T4 | `kubernetes-sre-course` | K8s 1.3x · Helm · OpenTelemetry | Kubernetes 1.3x · Gateway API · Helm · OpenTelemetry |
| R5-T5 | `esp32-idf-lvgl-iot-firmware-course` | ESP-IDF 5.x · ESP32-S3/C6 · LVGL 8/9 | ESP-IDF v5.x → v6.x 演进 · ESP32-S3/C6 · LVGL 8/9 |
| R5-T6 | `ai-app-architecture-llmops-gateway-course` | SSE/GenUI · Multi-Model Gateway · OTel/Langfuse · FinOps | SSE/GenUI · Multi-Model Gateway · LCEL/LangGraph · Agent Framework Map · OTel/Langfuse · FinOps |
| R5-T6 | `ai-agent-usage-guide` | 2026 工具版（按官网核实） | 2026 工具与 Agent 框架地图（按官网核实） |
| R5-T6 | `mcp-a2a-agent-evals-course` | MCP · A2A · OTel GenAI · Evals | MCP · A2A · Agent Framework Map · OTel GenAI · Evals |
| R5-T6 | `ai-coding-ide-cursor-claudecode-course` | Cursor · Claude Code · AGENTS.md · Git Worktree · CI | Cursor · Claude Code · AGENTS.md · Git Worktree · CI · 2026 Agent Frameworks |
| R5-T7 | `jvm-internals-gc-concurrency-tuning` | HotSpot JVM · G1 / ZGC / Parallel GC · Java 21 并发语义 | HotSpot JVM · G1 / ZGC / Parallel GC · JDK 21/25 LTS |

另有 46 门课程的 `verified_date` 从 `2026-12-28` 统一更新为 `2026-12`；`R5-T8` 的 `manifest_check` 三检均为 `ok`。

## 3. 三次独立自检

### Pass 1：原位更新、重建与图解保活

- 27 门课程共写入 28 个原位章节块：R5-T1 9 块、R5-T2 8 块、R5-T3 3 块、R5-T4 2 块、R5-T5 1 块、R5-T6 4 块、R5-T7 1 块。
- 每次重建均先提取原有 `ztjh-inline-illus` 与 `.prereq-card`，再按课节回注；27 门 `cards / toc / total` 全部一致，`ztjh-deepdive` 全部保持 `open`。
- `inject_origins.py` 最终输出：`[OK] inject_origins: updated=3 / 353, missing=0`。
- 复核站点保留 `inline_illus=329`、`origin_cards=353`。

### Pass 2：废弃 API / EOL / 反灌水复查

最终 `r5_audit.py` 输出（原始结果）：

```json
{
  "scanned_native_courses": 335,
  "totals": {
    "SimpleDateFormat": {"raw": 12, "unmarked": 0},
    "AsyncTask": {"raw": 5, "unmarked": 0},
    "CentOS 7": {"raw": 6, "unmarked": 0},
    "Node 16/18": {"raw": 3, "unmarked": 0},
    "Vue 2": {"raw": 14, "unmarked": 0},
    "ConversationChain": {"raw": 4, "unmarked": 0},
    "Go 1.18-1.21": {"raw": 3, "unmarked": 0}
  },
  "unmarked_total": 0,
  "raw_total": 47
}
```

前后对比：初始 `unmarked_total=5` / `raw_total=20`，最终 `unmarked_total=0` / `raw_total=47`。raw 数量上升是因为补充了双轨基线与历史对照；所有 raw 命中均在段内明确标注 EOL、废弃、迁移、旧 API 或当前替代方案。

收口前额外修正 4 个未标命中：`javascript-core-course` 的 Node 16/18 表格行、`java-core-se-course` 的 `SimpleDateFormat` 段落、`gitlab-bitbucket-gitea-selfhost` 的两处 CentOS 7 句段。

反灌水扫描结果：

- 新增块 `BANNED` 命中：`0`
- 新增块 `javaguide.cn` 引用：`0`
- 新增块 `ZTJH_R5` 施工标记：`0`
- 新增块三段时间补丁号：`0`（无法核实的易变补丁号统一写「以官方最新文档为准」）
- 27 门课程 Markdown 机械自测/错域套话扫描：`0`

双轨基线保留：Java 保留 `JDK 21/25 LTS` 主线并注明企业常见 `JDK 8/11/17` 兼容轨；`.NET 9` 明确为 STS、`.NET 10` 为 LTS；未删除企业老项目仍常见的 LTS 说明。

### Pass 3：结构、保活与体积

最终结构扫描：

```text
courses=353 tracks=43 lessons=11423 (build_catalog/verify_hub canonical)
inline_illus=329 origin_cards=353 deepdive_open=72 deepdive_total=72
ext_scripts=0 visible_comment_leak=0 empty_origin_cards=0
runtime_versions={"unified-theme.css":[20],"reader-chrome.js":[13],"course.css":[11],"course.js":[10]}
r5_courses_checked=27 bad27=0 blocked=0
courses_size_mb=97.08
```

说明：`visible_comment_leak=0` 按可见渲染文本核验，已排除 `<pre>/<code>/<script>/<style>` 与标签属性；镜像课 `data-search` 属性中的转义代码文本不属于页面注释泄漏。27 门本轮课程的 `cards == toc == total` 全部通过，空起源卡为 0，外链脚本为 0，运行时不低于 `v20/v13`、`v11/v10`。

## 4. 2026 Agent 框架地图摘要

R5-T6 的 4 门 AI 课程已融入以下选型维度（适用场景 / 语言 / 什么时候别用）：

- **LangGraph**：需要显式状态图、循环、人工介入和持久检查点的多步 Agent；不要把简单单轮问答硬画成复杂图。
- **OpenAI Agents SDK**：OpenAI 生态下的工具调用、handoff 与轻量多 Agent 编排；模型生态不匹配时不要硬套。
- **Claude Agent SDK**：Claude 工具使用与编码/研究型 Agent；不要用于要求完全本地离线且无对应模型服务的场景。
- **Google ADK**：Gemini / Vertex AI 生态的 Agent 开发与评估；跨云模型选型要先验证适配成本。
- **Microsoft Agent Framework**：整合 Semantic Kernel 与 AutoGen 的 .NET/Python 企业 Agent 路线；遗留项目迁移前先核对原有插件与编排资产。
- **CrewAI**：角色分工式多 Agent 协作原型；对强确定性事务不要用角色扮演替代状态机与权限控制。
- **Mastra**：TypeScript 全栈 Agent/工作流；纯 Python 数据栈项目不要为了统一语言强行引入。
- **PydanticAI**：Python 类型安全、结构化输出优先的 Agent；需要复杂图编排时与 LangGraph 等组合，而不是期待单一 SDK 包办。

同时已明确 `ConversationChain` 属于旧链式写法，迁移方向为 LCEL 或 LangGraph `StateGraph`，并补充了 MCP/A2A 工具协议与评估课程的 2026 框架对照。

## 5. 命令与原始输出

### 5.1 构建与回注

```text
[OK] inject_origins: updated=3 / 353, missing=0
[OK] courses=353 (IT=216, hobby=137), lessons=11423, total_size=97.08MB, catalog.js=579.2KB, course-details.js=558.6KB, search-index.js=1589.6KB (17126 headings)
```

`index.html` 已同步：

```text
data/catalog.js?v=12e5753f
statTotalLessons = 11,423
```

### 5.2 `release_check.py --check-only` 原样输出

```text
[OK] CSS brace balance verified (4 files)
[OK] JS syntax verified (5 files)
[OK] release_check --check-only passed
```

### 5.3 `verify_hub.py` 原样输出

```text
Verified HTML files scanned: 665
Courses: 353 (IT=216, hobby=137), Lessons=11423, Size=97.08MB
Unique done keys: 353 / 353
External scripts: 0, gstatic remnants: 0
Scratch source path absent on this Windows user (skipped); mirrored courses intact in courses/: 17/17
PASS: ZeroToJobHub static portal passed all checks!
```

## 6. 检查点收口

- `tasks`：R5-T1 ～ R5-T8 全部 `done`
- `course_checks`：27 门
- `blocked`：`[]`
- `triple_check_required`：`false`
- 顶层 `status`：`DONE`
- `final_checks` 已记录：`unmarked_history=0`、`inline_illus=329`、`origin_cards=353`、`empty_origin_cards=0`、`external_scripts=0`、`visible_comment_leaks=0`、`deepdive_open=72`、课程数/体积与 `release_check`/`verify_hub` 均 PASS

未执行 `git add` / `git commit` / `git push` / `git reset --hard`；未打开浏览器；未新建测试文件。
