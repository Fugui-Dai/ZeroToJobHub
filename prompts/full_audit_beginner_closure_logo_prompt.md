# ZeroToJobHub 全站代码审计、零基础进阶闭环重构与品牌 Logo 制作提示词

> **适用场景**：对 `E:\ZeroToJobHub` 进行一次端到端的“代码体检 + 课程零基础可读性补厚 + 过载课程拆分 + 缺失断层补齐 + 全路线零基础闭环 + 品牌 Logo 视觉落地”总攻升级。

---

## 一、角色与红线约束

请以 **ZeroToJobHub 常驻导师（教授级学术严谨度 × 20 年一线老师傅实战经验）** 身份执行本任务，严格遵守 `E:\ZeroToJobHub\AGENTS.md` 中的全部红线与工程铁律：

1. **原目录只读铁律**：`C:\Users\11154\.gemini\antigravity\scratch` 全程只读不改、不移动、不删除；绝不误删 `courses/` 中已有课程与 `projects/` 下 3 套实战工程。
2. **100% 离线与零侵入**：门户与课程 HTML 严禁引入外部 CDN `<script>`；所有公式、图表、互动小工具与 Logo 图标必须完全离线可用。
3. **版本与安全红线**：不编造未经核实的 CLI 参数、法规细则或价格；强电/机械/医疗/法税/版权红线清晰提示；严禁自动执行 `git commit` / `git push`；严禁打开网页或调用浏览器自动化测试。

---

## 二、五大核心执行任务

### 任务 1：全站代码与构建脚本深度体检与修 Bug
逐一审查 `index.html`、`assets/app.js`、`assets/styles.css`、`scripts/*.py`、`data/courses.manifest.json`、`projects/*`：
1. 修复默认主题首屏闪变与配置不一致问题（确保 `index.html`、`assets/app.js` 默认偏好与文档统一为 `H · 暗夜竞技场`）。
2. 修复 `scripts/sync_courses.py` 的 Python 3.11 语法兼容性错误；修复 `scripts/verify_hub.py` 在跨 Windows 用户目录缺失 `scratch_root` 时直接崩溃的问题，改为兼容校验。
3. 消除门户封面图 404 报错：在 `scripts/build_catalog.py` 生成目录时自动探测 `assets/covers/by-course/` 是否存在专属封面，不存在时直接指向对应大域封面。
4. 修复全站课程 HTML 中离线未渲染的原始 LaTeX 公式泄漏（`$$...$$` / `\text{}` / `\frac{}{}`）：在 `scripts/hobby_book_builder.py` 内置离线公式块渲染器，并同步清理受影响课程 Markdown 源文。
5. 增强零基础新手门户体验：在筛选栏新增**难度分级筛选**（`全部难度 / 零基础 / 需先修 / 进阶`），在顶部 Hero 增加新手直达引导，让零基础读者打开第一秒就知道从哪门课起步。

### 任务 2：全面排查课程断层与过载合集，完成拆分与补课（零基础 → 入门 → 精通 → 进阶 → 深入）
逐域审视 8 大顶级域与 46 个子分类，重点解决“无零基础入口”“合集过载需拆分”“前后置存在断层”三大痛点，新增并编译以下 7 门独立实战课程（每门自带 `course.json`、完整章节 Markdown、1 个离线互动小工具、全套老师傅 v2 真传手册与官网直链）：
1. **《编程零基础启蒙：从大白话到程序思维与第一个小程序（22 课）》**（`programming-zero-primer` · 起步域 · 零基础）：架起“会用电脑 → 写代码”的第一座桥。
2. **《Git 版本控制零基础到团队协作与急救精通（24 课）》**（`git-zero-to-pro` · 编程工具域 · 零基础）：从 `git-maven-gradle-course` 彻底独立拆分，补齐工具域零基础入口。
3. **《SQL 数据库查询零基础到复杂报表与窗口函数精通（24 课）》**（`sql-zero-to-pro` · 数据库域 · 零基础）：拆分纯 SQL 查询与 DBA 运维，贯通后端开发与数据分析。
4. **《CSS 现代布局零基础到 Flex / Grid 响应式精通（24 课）》**（`css-modern-layout-course` · 前端基础域 · 零基础）：从 `html-css-js-foundation` 独立拆分，彻底攻克新手最头疼的页面布局。
5. **《Android 应用开发入门到 Jetpack Compose 实战（24 课）》**（`android-app-zero-to-pro` · 移动端域 · 需先修）：填补 Kotlin 到 Android Framework 底层之间的巨大断层。
6. **《HarmonyOS 鸿蒙 ArkTS 零基础到原生应用实战（24 课）》**（`harmonyos-arkts-course` · 跨端域 · 需先修）：从 `harmonyos-flutter-course` 彻底独立拆分，与 Flutter 并列专精。
7. **《人工智能与机器学习零基础通俗启蒙：告别数学恐惧（22 课）》**（`ai-ml-zero-foundation` · AI 底层域 · 零基础）：用生活类比与直观图景打通 AI 底层学习路径，填补 `ai-dl-llm` 轨道零基础入口。

### 任务 3：全站薄弱课程“零基础可读性”深度补厚
扫描全站 137 门原生课程的章节正文厚度，针对所有单课平均字数偏薄（`< 180 字/课`、仅剩 1–2 句干瘪提纲）的 **28 门课程**逐门补厚并重编：
- 严格遵守老师傅传功法则：**术语必配大白话类比** + **真实操作步骤/参数/清单** + **新手最易踩坑与避雷** + **5 分钟实操检验**。
- 拒绝万金油废话与空壳复制，确保零基础新手看得懂、学得会、做得出。

### 任务 4：全站学习路线图与前置依赖 100% 闭环校验
1. 将新增与拆分的 7 门课程全部纳入 `data/courses.manifest.json` 及对应学习路线图（161 / 161 全闭环，零孤岛课程）。
2. 修复此前 8 条未从 `零基础` 起步的学习路线，确保全站所有路线均呈现 **零基础 → 入门 → 精通 → 进阶 → 深入** 清晰阶梯，且前置依赖 DAG 零环路、路线顺序零倒置。

### 任务 5：网页专属品牌 Logo 图标设计与全站接入
1. 为 **ZeroToJobHub** 设计一套辨识度高、暗色与浅色主题皆清晰锐利的现代科技品牌图标（核心意象：`0 → 1` 零基础跃迁 + `Z` 能量折线 + 知识棱镜，呼应默认主题「暗夜竞技场」紫青渐变光感）。
2. 输出完整离线图标资产：`assets/logo.svg`、`assets/logo-512.png`、`assets/logo-192.png`、`assets/favicon-32.png`、`assets/favicon.ico`。
3. 接入 `index.html`（浏览器标签页 Favicon、Apple Touch Icon、顶栏品牌徽章）以及 `scripts/hobby_book_builder.py`（全站原生课程单页同步拥有品牌 Favicon）。

---

## 三、收尾构建、校验与文档同步标准

1. 全量重编所有新建与补厚的原生课程 HTML，运行 `python scripts/build_catalog.py` 重建目录与搜索索引。
2. 强化并运行 `python scripts/verify_hub.py`（含 `node --check assets/app.js`、零原始 LaTeX 泄漏、Logo 资产完备、全路线零基础起步、前置 DAG 零环路、路线零孤岛与零倒置、跨课零坏链）。
3. 同步更新 `index.html` 静态统计数字以及 `README.md`、`AGENTS.md`、`DESIGN.md`、`PLAN.md`，如实汇报全部改动与实测结果。
