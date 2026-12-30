# DeepSeek 全站图文讲义型升级终审报告（2026-12-30 · PM R1 返工收口版）

> 状态：**PM R1 四项硬门禁全部为 `0`，可提交复审。**  
> 机械拼接块已从 Markdown 与 HTML 两侧清零；328 门通用课恢复原正文，40 门标杆课改为独立专题精修。  
> `verify_hub.py` 主体指标通过，退出码仍为 `1`，仅剩两条任务单禁止擅改的既有路线起点冲突。

## 1. 任务 A：清理 328 门 T13–T16 通用课

- 删除 `328 / 328` 门课程中的 `<!-- ZTJH_COURSE_ATLAS_2026_12_30:START --> ... END` 块，并重建 Markdown 对应 HTML。
- 通用课只执行精确块删除、恢复块后原正文并运行 builder；未保留任何“切标题、截前 80 字、拼证据、原词对照”的输出。
- Markdown 与 HTML 中 `ZTJH_COURSE_ATLAS_2026_12_30`、`原词对照`、`原文课节复核索引`、`本课可核对的定义线索`、`│  证据：`、`├─ 01｜第 1 课：` 均为 `0`。
- 现有 `widgets` 逐门守恒；原有内联图解逐门未减少。

## 2. 任务 B：精修 40 门 T1–T12 标杆课

- 删除旧顶部 10KB 拼接块；每门顶部只保留 5 行“一分钟学习坐标”，包含现行基线、主线范围、完成证据与边界提醒。
- 纠偏、真实报错、命令、可跑案例与结构图解归入正文末尾的独立专题，不再全部堆在 `00_intro.md` 开头。`ai-agent-usage-guide/00_intro.md` 已从约 `11.2KB` 污染块恢复为约 `3.8KB`。
- 易混概念统一为四列标准表：`| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |`，表头与前两列复读均为 `0`。
- 原 `┌ ├─ ... │ 证据：... └` 目录复读机已替换为完整封闭框：`┌──┐ / │ [触发]/[处理]/[输出] ... │ / ▼ / └──┘`。每个流程节点只出现一次，并明确入口、处理阶段与最终产物。
- Java、Python、Go 等专题中的命令和示例保留各自真实语法与纠偏；不再使用通用句拼接。

### 2.1 标题层级的 builder 约束说明

返工单要求把 `### 第 26 课` 改为 `## 第 26 课`。但只读核对 `scripts/hobby_book_builder.py:509-529` 后确认：builder **只在三级标题 `###` 进入 lesson 分支时创建 `<article class="lesson-card">`**；`##` 会被当成 stage-banner。实测把 Java 正课改成 `##` 后，34 张正课学习卡消失，只剩 2 张附录卡，打卡键与课节结构同时受损。

因此本次没有破坏性降级标题，而是恢复站点既有协议：`## 阶段...` 管阶段、`### 第 N 课...` 管正课。Java 当前有 `34` 张正课卡 + `2` 张附录卡；全站仍为 `12,425` 节。该冲突已如实留痕，请 PM 复审时确认以 builder 既有协议为准；若坚持改为 `##`，必须先获准修改 builder，而不能只改 Markdown。

### 2.2 盘活 7 张原生 WebP

| 课程 | 课节 | 图片 | 语义 |
| :--- | :--- | :--- | :--- |
| `computer-basics-first-mile` | 第 2 课 | `02-pc-case-internal-parts.webp` | 机箱内部全景 |
| `computer-basics-first-mile` | 第 6 课 | `04-hdd-vs-ssd-nvme.webp` | HDD/SATA SSD/NVMe 对照 |
| `computer-basics-first-mile` | 第 10 课 | `01-common-ports-lineup.webp` | 常见外设接口 |
| `computer-basics-first-mile` | 第 10 课 | `03-monitor-cable-gpu-vs-mobo.webp` | 显示器接独显而非主板 |
| `java-core-se-course` | 第 12 课 | `02-collection-hierarchy.webp` | 集合层次 |
| `java-core-se-course` | 第 18 课 | `03-thread-states.webp` | 线程状态流转 |
| `java-core-se-course` | 第 22 课 | `01-jvm-memory-areas.webp` | JVM 运行时内存区域 |

当前 7 张图均位于对应 `article` 内，并确认 HTML 引入 `illus.css` 与 `illus.js`。逐课资产对账：内联图解 `333 → 340`，widgets `326 → 326`。

### 2.3 40 门标杆课最终结构计数

| 任务 | 课程 slug | 封闭框图 | 表格组 | 内联图解 |
| :--- | :--- | ---: | ---: | ---: |
| T1 | `java-core-se-course` | 15 | 7 | 3 |
| T2 | `qt-cpp-gui-course` | 10 | 38 | 0 |
| T2 | `esp32-idf-lvgl-iot-firmware-course` | 10 | 18 | 0 |
| T3 | `kotlin-zero-to-job` | 13 | 15 | 1 |
| T4 | `android-app-zero-to-pro` | 10 | 19 | 4 |
| T4 | `harmonyos-arkts-course` | 47 | 50 | 3 |
| T4 | `flutter-dart-course` | 45 | 45 | 2 |
| T4 | `jni-ndk-course` | 9 | 22 | 1 |
| T4 | `mobile-arch-mvi-modular-cicd` | 8 | 6 | 0 |
| T5 | `html-css-js-foundation` | 9 | 16 | 0 |
| T5 | `css-modern-layout-course` | 9 | 20 | 2 |
| T5 | `mobile-h5-course` | 10 | 19 | 1 |
| T5 | `wechat-miniprogram-cloud` | 8 | 6 | 0 |
| T5 | `typescript-vue3-course` | 9 | 8 | 0 |
| T6 | `python-zero-to-job` | 13 | 14 | 3 |
| T6 | `web-scraping-compliance-course` | 12 | 16 | 0 |
| T6 | `python-fastapi-django-prod` | 8 | 7 | 0 |
| T6 | `python-pandas-polars-duckdb-analytics-course` | 8 | 24 | 0 |
| T7 | `go-backend-course` | 12 | 7 | 1 |
| T8 | `sql-zero-to-pro` | 11 | 17 | 2 |
| T8 | `oracle-database-course` | 9 | 10 | 3 |
| T8 | `sqlite-local-first-course` | 7 | 13 | 1 |
| T9 | `git-zero-to-pro` | 11 | 13 | 2 |
| T9 | `svn-zero-to-pro` | 16 | 15 | 0 |
| T9 | `gitlab-bitbucket-gitea-selfhost` | 10 | 12 | 0 |
| T10 | `ai-agent-usage-guide` | 10 | 13 | 0 |
| T10 | `ai-coding-ide-cursor-claudecode-course` | 9 | 20 | 0 |
| T10 | `vibe-coding-course` | 7 | 15 | 0 |
| T10 | `local-llm-vllm-sglang-course` | 10 | 22 | 0 |
| T10 | `ai-app-architecture-llmops-gateway-course` | 14 | 20 | 0 |
| T10 | `mcp-a2a-agent-evals-course` | 11 | 18 | 0 |
| T11 | `software-testing-automation-course` | 14 | 5 | 3 |
| T11 | `api-load-testing-k6-jmeter-pytest` | 7 | 5 | 0 |
| T11 | `frontend-testing-playwright-vitest` | 6 | 10 | 0 |
| T11 | `mobile-app-qa-appium-maestro-perf` | 6 | 5 | 0 |
| T12 | `javascript-core-course` | 12 | 14 | 3 |
| T12 | `typescript-language-course` | 9 | 15 | 3 |
| T12 | `rust-systems-course` | 11 | 11 | 1 |
| T12 | `csharp-dotnet-course` | 9 | 18 | 3 |
| T12 | `php-laravel-modern-backend` | 8 | 4 | 0 |

## 3. 四项硬门禁原样输出

```text
bad_sliced_tables = 0
dup_header_tables = 0
robotic_diagrams = 0
old_blacklist_hits = 0
atlas_blocks_remaining = 0
```

补充扫描：全站 Markdown 与 HTML 中 `ZTJH_COURSE_ATLAS_2026_12_30 = 0`、`ZTJH_TEXTBOOK_UPGRADE_2026_12_30 = 0`、`原词对照 = 0`、`原文课节复核索引 = 0`、`│  证据： = 0`。

## 4. 目录与静态体检

### 4.1 `build_catalog.py`

```text
[OK] courses=386 (IT=237, hobby=149), lessons=12425, total_size=103.67MB, catalog.js=639.1KB, course-details.js=604.6KB, search-index.js=1744.4KB (18846 headings)
```

- `index.html` 已同步 `data/catalog.js?v=59054b04` 与 `statTotalLessons=12,425`。
- 相对返工前，污染内容清理使站点正文体积减少约 `10.46 MB`。

### 4.2 `verify_hub.py`

```text
Verified HTML files scanned: 726
Courses: 386 (IT=237, hobby=149), Lessons=12425, Size=103.67MB
Unique done keys: 386 / 386
External scripts: 0, gstatic remnants: 0
Scratch source path absent on this Windows user (skipped); mirrored courses intact in courses/: 17/17
FAIL:
  - Roadmaps not starting with 零基础 course: [('go-cloud-native-microservices', 'linux-ubuntu-course', '需先修'), ('wechat-ecosystem-fullpath', 'mobile-h5-course', '需先修')]
```

两条路线起点冲突为既有元数据，不在 R1 白名单内，本轮未擅自修改路线图或用镜像课伪装零基础。

## 5. 状态与红线

- `docs/deepseek_loop_state.json`：`r1_rework.status = completed`，`generic_cleaned=328`、`benchmark_polished=40`、四项门禁均为 `0`。
- 未修改 `C:\Users\11154\.gemini\antigravity\scratch`、17 门只读镜像课、`practical-english-course`、路线图、`scripts/*`、`assets/app.js`、`styles.v4.css`、`course-runtime/*`。
- 未执行 `git add`、`git commit`、`git push`、`git reset`；未打开浏览器；未新建或保留测试文件；未引入外部 CDN。
