# ZeroToJobHub 全站“可读性 × 代入感 × 渲染质量”重构验收报告（2026-12-30）

## 一、背景与目标
针对用户反馈的“零基础乃至全站课程很难代入、没有一步步解释清楚、页面显示存在硬伤”，完成一轮 **架构渲染层根治 + 25 门核心入口课整本教学法重构 + 全站 382 门原生课程密度/结构清扫 + 循环静态复扫**。
全程遵守：**100% 纯静态离线可用**、`C:\Users\11154\.gemini\antigravity\scratch` **零写入**、不自动 `git commit/push`、不擅自打开浏览器或创建测试文件、**340 张内联配图零丢失**。

## 二、核心量化前后对比（399 门课程 / 50 个一级分类 / 12,434 节正课）

| 检查项 | 重构前 | 重构后 | 状态 |
| --- | :---: | :---: | :---: |
| 正文外露 HTML 标签课程数（`<p>`/`<strong>`/`<code>`/`<br>`） | **49 / 399** | **0 / 399** | 清零 |
| 附录标题泄漏 `<details>` 字样 | **6 门** | **0 门**（`html-css-js-foundation` 为教学示例） | 清零 |
| 原生课程重复 `<h1>`（含 Widget 内 `<h1>`） | **19 门** | **0 门** | 清零 |
| `<p>` 直接包裹块级元素 | **1 门** | **0 门** | 清零 |
| 阶段标题跳阶缺失（如 `阶段一 → 阶段三`） | **1 门**（`finance-macro-economics-course` 缺阶段二） | **0 门** | 清零 |
| `<details>` 标签不平衡 | 0 | **0** | 通过 |
| `unified-theme.css` 版本同步 | `v=7` (382) / `v=5` (17) | **`v=8` (399 / 399)** | 统一 |
| `course.js` 版本同步 | `v=6` (381) | **`v=7` (381 / 381 原生)** | 统一 |
| 内联配图 `<img>` 完整性 | 340 | **340（零丢失，断链 0）** | 完整 |
| 外部 `<script>` / `<link rel="stylesheet">` | 0 / 0 | **0 / 0** | 离线纯净 |
| JS 语法校验（`node --check`） | — | **全部通过** | 通过 |
| 过期分类标签（`cat-boardgame` 含“扑克 / 跑得快”） | 1 处 | **0 处** | 清理 |
| 非旗舰原生课密段落拆解（>220 字） | 1,032 处 | **拆为 2,066 个短段落**（116 门课） | 大幅改善 |
| 核心入口课 `<details class="ztjh-deepdive">` 折叠深水区 | 0 | **84 块 / 25 门旗舰课** | 落地 |

## 三、架构与阅读器关键改进

1. **构建器修复** — [hobby_book_builder.py](file:///E:/ZeroToJobHub/scripts/hobby_book_builder.py)
   - `format_inline()` 支持安全内联格式标签（`<br>`、`<strong>`/`<b>`、`<em>`/`<i>`、`<code>`），同时保留 HTML 教程有意展示的代码示例转义。
   - `normalize_widget_html()` 自动将 Widget 内 `<h1>` 降级为 `<h2>`，保证单页唯一语义 `<h1>`。
   - `parse_markdown()` 支持保留 `<details class="ztjh-deepdive">` 自定义类名。
   - 构建标签升级至 `unified-theme.css?v=8` 与 `course.js?v=7`。
2. **阅读器交互修复** — [course.js](file:///E:/ZeroToJobHub/assets/course-runtime/course.js)
   - 修复全局劫持 `ArrowLeft`/`ArrowRight` 导致用户在横向滚动 `<pre>` 或互动 `<canvas>`/组件内按左右键时**误翻课并误标“已学完”**的缺陷（`J`/`K` 仍全屏快捷翻课）。
   - 代码块默认折叠阈值由 **`25` 行 → `45` 行**，减少新手照抄完整示例的额外点击。
   - 为包含制表符/框线的 ASCII 流程图自动标记 `.is-ascii-diagram`，并为横向溢出代码块动态维护 `.is-scrollable` 提示状态。
3. **排版与渐进披露样式** — [unified-theme.css](file:///E:/ZeroToJobHub/assets/course-runtime/unified-theme.css)
   - 新增 `details.ztjh-deepdive` 可折叠深水区样式（默认收起，不吓退新手；懂技术的人点开看完整原理/规范/源码）。
   - ASCII 图采用自适应紧凑等宽字号（`clamp(0.68rem, 1.15vw, 0.78rem)`）并隐藏干扰对齐的行号栏；宽代码右侧增加渐变滚动提示。
   - 同步更新 [apply_unified_theme.py](file:///E:/ZeroToJobHub/scripts/apply_unified_theme.py) 至 `?v=8`。
4. **无损配图保护重建器**：在对话 scratch 目录编写 `safe_rebuild.py`，在重建任意原生课程前按 `lesson_id` 快照并还原全部内联 `<figure class="ztjh-inline-illus">` 与历史 `ZTJH_ILLUS_START..END` 块，并强制断言 `after_imgs >= before_imgs`。

## 四、25 门旗舰入口课整本教学法重构（“5 步代入节奏”）

全部 **25 门**课程均完成整本 `chapters/book.md` 逐课检查、L1–L3 “**痛点/画面感 → 1-2-3 最小可跑步骤 → 确定性预期输出 → 新手常见报错现场 → `<details class="ztjh-deepdive">` 折叠原理/规范**”重构，且全部保留安全红线与内联配图：

- **起步 / 工具（4 门）**：`computer-basics-first-mile`（5 块折叠, 4 图）、`mac-basics-first-mile`（4 块, 清理重复段）、`git-zero-to-pro`（3 块, 本地 `git` 实跑核验输出, 2 图）、`sql-zero-to-pro`（3 块, 本地 `sqlite3` 实跑核验输出, 2 图）。
- **前端核心（3 门）**：`html-css-js-foundation`（3 块, 纠正 `BOM` 串台词条, 0 裸标签）、`css-modern-layout-course`（4 块, L24 主干瘦身至 710 字, 2 图）、`javascript-core-course`（3 块, L1 改 5 行可交互变色/改字/计数, 移除无关 `JDK`, 纠正 `BOM` 串台, 3 图）。
- **后端核心（3 门）**：`python-zero-to-job`（3 块, 代码 `37→57`, 预期输出 `0→18`, 7 列宽表 `1→0`, 3 图）、`java-core-se-course`（3 块, 代码 `29→55`, 预期输出 `9→24`, 密段 `35→0`, 3 图）、`go-backend-course`（3 块, 代码 `1→32`, 预期输出 `0→12`, 密段 `79→0`, 修错字 `removestatus`, 1 图）。
- **框架与移动端（3 门）**：`typescript-vue3-course`（3 块, 代码 `5→39`, 无代码课 `31/36→0/36`）、`react-core-course`（3 块, 代码 `8→28`, 补齐空白附录 B 8 道问答）、`android-app-zero-to-pro`（3 块, L2 主干 `5,529→1,955` 字, 修 49 行双标点, 保留全部 12 组 `java/kotlin`/`kotlin/groovy` 双语切换, 4 图）。
- **启蒙 / AI / 数据 / Rust（4 门）**：`programming-zero-primer`（3 块, 1 图）、`ai-ml-zero-foundation`（3 块, Python 实测数学输出并诚实标注 `sklearn` 依赖, 2 图）、`python-pandas-polars-duckdb-analytics-course`（4 块, 拆 27 处密段, L32 主干 `4,049→859` 字, 实测 `pandas/pyarrow`）、`rust-systems-course`（3 块, 诚实声明未预装 `rustc`, 1 图）。
- **Kotlin / Flutter / .NET / IoT（4 门）**：`kotlin-zero-to-job`（4 块, 代码 `23→40`, 1 图）、`flutter-dart-course`（3 块, 拆 37 处密段, 2 图）、`csharp-dotnet-course`（6 块, 代码 `23→34`, 3 图）、`esp32-arduino-micropython-zero-to-master-course`（3 块, 保留 3.3V/强电/电池红线, 补万用表实测值, 修 2 处错字）。
- **经管 / 财税 / 电商（4 门）**：`finance-macro-economics-course`（3 块, 补回缺失“阶段二”标题, 2 图）、`personal-finance-tax-course`（3 块, 修 L14/L16 错位并纠偏 14 课结构倒置, 1 图）、`company-finance-accounting-course`（3 块, 纠偏 28 课结构倒置, 1 图）、`ecommerce-zero-to-pro`（3 块, 新增 `0%/20%/40%` 退货率暴击保本表, 统一 `ROI/ROAS` 口径, 2 图）。

## 五、诚实边界与后续建议
1. **17 门只读镜像课**：因严守 `scratch` 原目录只读铁律，仅统一升级了副本的 `unified-theme.css?v=8`（含 ASCII 自适应紧凑字号与滚动提示），未向不兼容 DOM 强行注入 `course.js`。其中 7 门自带 `上一节/下一节`，其余 10 门若未来需要单节专注模式，需单独设计针对镜像 DOM 的轻量适配脚本或经授权从源仓库升级。
2. **剩余约 236 行 >260 字长段**（多分布在含长链接/表格说明/分号串句的技术专项课，如 `svn-zero-to-pro` 16 行、`websocket-realtime-course` 12 行）：可在后续专项批次按课程逐一手动润色拆解。
3. **其余 357 门非旗舰课程**：本轮已完成全站渲染硬伤清零、密段落拆解（116 门）、重复 `<h1>` 修复（19 门）与跨领域术语串台复查（0 残留）；若需继续把其他垂直赛道也升级到“5 步代入节奏 + 实跑预期输出”，建议按模块每批 10–15 门分轮推进。
4. **验证提醒**：所有改动均保持在本地工作区**未提交**；浏览器端查看时请按 `Ctrl+F5` 强制刷新缓存以加载最新 `unified-theme.css?v=8` 与 `course.js?v=7`。
