# DeepSeek Round 13 主控总单：以 HTML5 零基础入门为标杆优化全站（9 项任务）

> **状态**：`READY`（由 PM 主代理签发，2026-12-31）  
> **参考标杆**：`courses/html-css-js-foundation/`（`HTML5 零基础入门（11 课）`，已定稿：1 组平铺、16 张离线 `html-demo` 左代码/右实时预览卡、无强贴段位、无重复附录）  
> **进度状态文件**：`docs/DEEPSEEK_ROUND13_STATE.json`  
> **最终报告输出**：`docs/DEEPSEEK_ROUND13_FINAL_REPORT_2026-12-31.md`  
> **执行模式**：自主轮巡（**严禁每做完 1 项就停下问人**；每批做完自检 ≥3 次并更新 State JSON，全部完成后一次性汇报等待 PM 验收）

---

## 0. 开工前必读红线与真实接口速查（防返工护栏）

### 严禁越界清单
1. **严禁修改 `18` 门只读镜像 / 数据驱动课程**：凡 `data/courses.manifest.json` 中 `source_dir != null` 的 `17` 门镜像课 + `practical-english-course`，一律只读。
2. **严禁自动 `git add` / `git commit` / `git push`**，严禁新建/保留 `test_*.py`、`*.test.ts`、`*.spec.*` 测试文件，严禁打开任何浏览器或网页。
3. **严禁破坏既有标识**：改课名/标题时**不得修改** `slug`、`output_basename`、`storage_prefix` / `doneKey`（保证用户既有学习进度不丢失）。
4. **严禁引入外链 CDN**：所有实时预览卡片必须 `100%` 离线可用、`iframe sandbox=""`、纯 DOM API（禁拼接陌生字符串进 `innerHTML`）。
5. **Windows PowerShell 5.1 语法**：命令串联用 `;` 不用 `&&`；多行 Python/Node 一律用 here-string `@' ... '@ | python -`。

### 真实底座签名速查（已实测）
- **构建命令**：
  - `python scripts/hobby_book_builder.py courses/<slug1> courses/<slug2> ...`
  - `python scripts/inject_origins.py`
  - `python scripts/build_catalog.py`
  - `python scripts/release_check.py --check-only`
  - `python scripts/verify_hub.py`
- **`scripts/hobby_book_builder.py` 已知关键行**：
  - `normalize_widget_html()`（约 L266–287）：其正则 `re.search(r"(?is)<body\b[^>]*>(.*?)</body>", raw)` 与 `re.sub(r"(?is)<style\b[^>]*>(.*?)</style>", ...)` **会误匹配并截断 `<script>` 字符串里的 `<style>` 和 `</body>`**！在 JS 字符串里必须写成 `\x3cstyle\x3e` / `\x3c/body\x3e`，或先安全保护 `<script>` 块再做 CSS scoping。
  - `L1356`：本地 runtime 脚本注入点：`<!-- ZTJH_ORDER_START -->\n<script src="{rt_rel}/lesson_order_badges.js"></script>\n<!-- ZTJH_ORDER_END -->`
  - `L1366`：`ext_scripts` 仅拦截 `https?://` 外链脚本，允许本地相对路径脚本。
- **既有实时预览实现源头**：`courses/html-css-js-foundation/widgets/html5_semantic_lab.html`（含 `buildPreviewDoc()`、`ensureDemoCss()`、`upgradeHtmlDemos()`，已通过 `node --check`）。
- **既有全局运行时脚本**：`assets/course-runtime/lesson_order_badges.js`（已停用强贴五档段位、已加 `syncFilterChips()`，**除非发现 bug 否则不要回退改动**）。

---

## 1. 任务清单（共 3 批 · 9 项）

### Batch A｜共享底座与前端入门双核心（P0）

#### `R13-T1`｜抽离共享实时预览引擎 `assets/course-runtime/html_demo_live.js`
- **目标**：消除后续多门前端课复制粘贴 `upgradeHtmlDemos()` 的冗余代码。
- **范围**：
  - 新建：`assets/course-runtime/html_demo_live.js`
  - 修改：`courses/html-css-js-foundation/widgets/html5_semantic_lab.html`（移除重复的 `buildPreviewDoc / ensureDemoCss / upgradeHtmlDemos`，仅保留语义化自检台交互）
  - 修改：`scripts/hobby_book_builder.py`（当生成 HTML 含 `lang-html-demo` 时，自动在 `ZTJH_ORDER_END` 后注入 `<script src="{rt_rel}/html_demo_live.js"></script>`；不含的课程零开销）
  - 顺手加固 `normalize_widget_html()`：正则提取/作用域改写前先占位保护 `<script\b[\s\S]*?</script>`，结束后原样还原（彻底根除截断隐患）。
- **100 分验收标准**：
  - `node --check assets/course-runtime/html_demo_live.js` 退出码 `0`。
  - 支持 ```` ```html-demo ````（纯 HTML 片段自动包裹预览文档、带 `<!doctype` 直接渲染），含 `改改看 / 还原 / 复制`、`iframe sandbox=""`、暗色主题适配、`blockquote/pre/code/kbd/dl/ruby/video/table` 基础预览样式、纯 DOM API（0 `innerHTML`）。
  - 重建 `html-css-js-foundation` 后 `16` 张互动卡代码与脚本注入完整。

#### `R13-T2`｜改造 `css-modern-layout-course`（补破冰、去重复、加实时预览卡）
- **目标**：像 `HTML5 零基础入门` 一样边改 CSS 边看右边真实盒子变化。
- **范围**：`courses/css-modern-layout-course/chapters/book.md`、`course.json`、`data/courses.manifest.json`（仅该课条目）。
- **具体要求**：
  1. 在最前面补 **1 课零基础破冰**（`CSS 怎么引入 + 选择器（标签 / .class / #id）+ 颜色/背景/边框/宽高的第一眼效果`），避免新手还没写过一条 CSS 就撞上 `box-sizing: border-box` 和权重计算。
  2. 原第 2 课（`行内 vs 块级 vs 行内块`）与 `html-css-js-foundation` 第 7 课重复：**精简为 CSS 视角切换课**（重点讲用 `display: block / inline / inline-block / flex / grid / none` 互相改变，基础说明链接到 `../html-css-js-foundation/HTML_CSS_JS_零基础到实战教程.html`）。
  3. 至少挑选 **`12` 个最直观的例子**（选择器上色、盒模型 padding/border/margin、`box-sizing` 对比、`Flex` 主轴/交叉轴、`gap`/`flex-wrap`、`flex: 1` 防撑爆、`margin-left: auto`、`Grid` 多列卡片、`position` 定位、`sticky` 吸顶等）升级为 ```` ```html-demo ```` 左代码/右实时预览卡。
  4. 课数与 `第 X 课` 编号连续无断档，同步 `book.md` H1、`course.json` 与 `data/courses.manifest.json` 课数。

#### `R13-T3`｜纠偏 `javascript-core-course` 顺序（DOM 提前到异步/CORS 之前）并精简课名
- **目标**：修正全站唯一的真·阶段顺序倒置，让新手先会“点按钮改文字”，再学 `Promise` / `Event Loop` / `fetch` / `SSE` / `CORS`。
- **范围**：`courses/javascript-core-course/chapters/book.md`、`course.json`、`data/courses.manifest.json`（仅该课条目）。
- **具体要求**：
  1. 将原 **阶段四（DOM、事件、BOM、存储与模块化）** 调到原 **阶段三（异步编程、事件循环与网络请求）** **前面**。
  2. 严格重编 `### 第 1 课` ~ `### 第 N 课` 连续无断档，**全课检索并修复所有内部 `第 X 课` 交叉引用**（尤其注意刚迁入原第 27 课的「原生交互控件联动：`<details>/<dialog>/<progress>/<meter>`」以及 `html-css-js-foundation` 若有链接/文字提到 JS 课号需同步）。
  3. 保留 `javascript-core-course` 既有全部 `ztjh-inline-illus` 图解与交互 widget（**严禁删减配图**）。
  4. 精简标题：主标题压到简洁清晰的 `JavaScript 核心编程（49 课 + 附录）`（保留原 `49` 或实际课数，将 `ES6+ / 异步 / DOM / BOM / 渲染与 Canvas` 移到 `subtitle`/`summary`）。

---

### Batch B｜低风险批量精修（P1，按 HTML5 标杆清虚高与冗余）

#### `R13-T4`｜`6` 门短课（≤25 课）标题去掉虚高「精通」
- **目标课程**：
  1. `home-cooking-mealprep-course`（20 课）
  2. `mybatis-plus-orm-course`（22 课）
  3. `sql-zero-to-pro`（24 课）
  4. `svn-zero-to-pro`（24 课）
  5. `audit-zero-to-pro`（24 课）
  6. `mahjong-zero-to-pro`（24 课）
- **要求**：同步修改 `book.md` H1、`course.json`、`data/courses.manifest.json` 的 `title` / `short_title`（把「零基础到精通 / 实战精通」改为更诚实的「入门与实战 / 核心实战 / 从零上手」；**严禁改 `slug`、`output_basename`、`storage_prefix`**）。

#### `R13-T5`｜清理 `6` 门短课孤立单个 `【求职考证】` 标签 + 精简 `nosql-storage-sharding-course` 附录
- **目标 A（逐课核对仅 1 节 `career` 标签的 6 门短课）**：
  - `btc-eth-tron-principles-course`
  - `mobile-h5-course`
  - `rl-llm-alignment-course`
  - `gpu-cuda-triton-infra`
  - `cv-embodied-ai-course`
  - `speech-ai-asr-tts-course`
  - 若该课确属科普/基础而非认证考证，移除标题里的 `` `【求职考证】` ``（避免筛选栏出现仅 1 课的鸡肋按钮）。
- **目标 B**：检查 `nosql-storage-sharding-course`（14 课 + 3 附录），将与正文重复的附录条目精简合并，最多保留 **1 个**高质量速查/排障附录（无损保留独有知识点与安全底线）。

#### `R13-T6`｜精简首批 `40` 门超长课程标题（>48 字或 ≥4 个 `/`）
- **要求**：从 `data/courses.manifest.json` 按 `(斜杠数 desc, 字符长度 desc)` 取出前 `40` 门原生课（排除 18 门只读镜像及已在 T2–T4 改过的课）。
- 主标题 `title` 压到 **`≤28` 字 + `（XX 课）`**（保留核心主题与定位，**不得丢失实际课数**）；原有长串关键词完整迁入 `subtitle` / `summary`，同步 `book.md` H1 与 `course.json`。
- 在最终报告附上 `40` 门修改前后标题对照表。

---

### Batch C｜体验与亲和度升级（P2）

#### `R13-T7`｜`7` 门入门/软技能课第一阶段去除硬词「底层」
- **目标课程**：
  - `internet-life-theories-decoded`
  - `reverse-thinking-inversion-course`
  - `systems-thinking-structured-course`
  - `eq-expression-eye-voice-course`
  - `english-grammar-sentence-rebuild-course`
  - `english-listening-shadowing-course`
  - `mobile-h5-course`
- **要求**：把阶段一标题中劝退新手的 `底层心法 / 底层骨架 / 底层机制 / 屏幕适配底层` 改为更直观的 `入门直觉 / 先看懂 / 屏幕适配基础`（同步阶段说明与 TOC，不动正文干货）。

#### `R13-T8`｜再为 `5` 门高流量前端入门课补入 `html-demo` 实时预览卡（每门 ≥4 张）
- **目标课程**：
  - `mobile-h5-course`（视口/rem/safe-area/100dvh 模拟盒模型卡片）
  - `tailwind-design-system-components`（纯等效 CSS 样式预览卡片，标注零 CDN 离线模拟）
  - `typescript-vue3-course`（模板结构与静态状态前后对比预览卡）
  - `react-core-course`（组件树与渲染前后 UI 对比预览卡）
  - `wechat-miniprogram-cloud`（小程序布局等价 HTML/CSS 示意卡，**必须标注“离线静态示意，非真机 `wx.` API 运行”**）
- **要求**：直接复用 `R13-T1` 抽离的 `assets/course-runtime/html_demo_live.js`，**严禁复制粘贴预览引擎 JS**。

#### `R13-T9`｜全站重建、至少 3 轮自检与最终报告
- **必须执行命令**：
  1. 对本轮所有修改过的原生课批量跑 `python scripts/hobby_book_builder.py ...`
  2. `python scripts/inject_origins.py`
  3. `python scripts/build_catalog.py`
  4. `python scripts/release_check.py --check-only`
  5. `python scripts/verify_hub.py`
- **≥3 轮自主核验必查项**（写入报告，逐项给出实测数字）：
  - 第 1 轮（结构与语法）：`html_demo_live.js` 与全部受影响 widget `node --check` 退出码 `0`；全站 `non_seq == 0`、`dup_h2 == 0`、`broken_links == 0`、`app_badges == 0`。
  - 第 2 轮（一致性与边界）：`course.json` / `manifest.json` / `book.md` H1 课数漂移 `== 0`；`18` 门只读镜像与 `storage_prefix` `0` 改动；新增 `html-demo` 卡片无外链 `http(s)` 脚本、无 `innerHTML` 拼接。
  - 第 3 轮（产物与回退核验）：无新增 `test_*.py` / 临时脚本残留；未执行任何 `git commit` / `git push`；`verify_hub.py` 返回 `PASS`。
- 产出 `docs/DEEPSEEK_ROUND13_FINAL_REPORT_2026-12-31.md`（含：改动课程清单、40 门标题精简前后对照、3 轮自检实测输出、遗留项诚实说明），并将 `docs/DEEPSEEK_ROUND13_STATE.json` 中全部任务标为 `SELF_CHECKED`。

---

## 2. 汇报格式（全部完成后一次性输出）
1. `R13-T1 ~ R13-T9` 完成状态表（含改动文件数与 `html-demo` 新增数量）
2. 3 轮自检真实数字（语法、断链、重号、课数漂移、镜像未动）
3. `release_check.py --check-only` 与 `verify_hub.py` 最后 10 行原文输出
4. 明确标注 `等待 PM 终审验收，本地改动未提交`。
