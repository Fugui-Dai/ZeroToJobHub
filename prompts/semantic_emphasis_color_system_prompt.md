# 全站课程语义重点着色规范与执行提示词（Optimized Prompt）

> 目标：在 `ZeroToJobHub` 全部 **358 门课程**（340 门原生课 + 18 门镜像/数据驱动课）的所有章节中，建立一套克制、统一、高对比度、兼顾浅色/深色/护眼米黄/打印模式的**六层语义重点着色体系**，把「普通加粗重点」和「危险红线 / 易错避坑 / 推荐口诀 / 核心概念 / 版本辨析」一眼区分开，同时绝不把教程变成花哨刺眼的“彩虹圣诞树”。

---

## 一、语义色彩设计（6 层克制体系 · WCAG AA 对比度 ≥ 4.5:1）

参考 **GitHub Primer Alerts × Apple HIG × O'Reilly 技术书 × 你的有道云笔记配色习惯**：

| 层级 | 属性值 `data-ztjh-sem` | 适用场景（典型触发词） | 浅色模式 (Light) | 深色模式 (Dark) | 护眼米黄 (Sepia) | 克制原则 |
|---|---|---|---|---|---|---|
| ① **默认重点** | *(无 / `ink`)* | 一般重点、流程步骤、列表小标题、普通术语（占比 **80–85%**） | `#0f172a` 墨黑加粗 (700) | `#f0f6fc` 亮白墨色加粗 | `#2f2618` 深咖墨黑加粗 | **绝大多数重点保持黑色加粗**，避免视觉疲劳 |
| ② **危险 / 红线** | `danger` | `安全红线`、`合规红线`、`严禁`、`禁止`、`切勿`、`绝对不要`、`不可逆`、`永久删除`、`数据丢失`、`--force`、`rm -rf`、`DROP TABLE`、`SQL 注入`、`XSS`、`CSRF`、`密钥/密码泄露`、`触电/短路/烧毁/炸机/中毒/窒息/爆仓`、`高危/致命`、`死锁`、`内存泄漏`、`越界`、`空指针`、`\bOOM\b` | `#b91c1c` 深警示红 + 极淡红底/边（仅短标签） | `#ff7b72` 柔珊瑚红 | `#9f1239` | 必须使用词边界（如 `\bOOM\b`，严防误伤 `Bloom` / `WROOM`）；只对明确红线/高危标红 |
| ③ **警告 / 易错 / 坑点** | `warn` | `常见误区`、`常见坑`、`踩坑`、`常见避坑`、`注意：`、`易错`、`陷阱`、`错误写法 vs 正确写法`、`已废弃/deprecated`、`兼容/局限/不支持`、`报错/异常`、`切记`、`提醒` | `#9a5200` 深琥珀棕（禁用刺眼亮黄文字） | `#e3b341` 柔琥珀金 | `#8a4b00` | 和「致命红色」清晰分层：红=不能碰/会出事，琥珀=容易错/要小心 |
| ④ **推荐 / 口诀 / 最佳实践** | `tip` | `最佳实践`、`推荐`、`正确做法`、`口诀`、`一句话看懂`、`黄金法则`、`LTS`、`长期支持`、`验收证据`、`防呆`、`小贴士`、`为什么今天依然值得学` | `#116329` 森林翠绿 | `#56d364` 薄荷绿 | `#1f6234` | 与红/琥珀形成直觉「红停·橙慎·绿行」信号闭环 |
| ⑤ **核心概念 / 原理** | `concept` | `大白话类比`、`核心框架`、`技术核心`、`教练核心`、`定义`、`原理`、`本质`、`机制`、`简称`、`全称`、`三大特性`、`关键公式` | `#0550ae` 精准钴蓝 | `#79c0ff` 清澈天蓝 | `#1e4e79` | 与全站主色 `--ztjh-accent` 统一，专标底层概念 |
| ⑥ **版本 / 辨析 / 进阶自测** | `meta` | `为什么叫这个名字 / 版本号`、`和前代 / 易混概念的区别`、`现行基线`、`版本基线`、`选读`、`加分项`、`面试高频`、`思考自测`、`过关小练习`、`区别/对比` | `#6639ba` 深靛紫（呼应你笔记里的紫红区分） | `#d2a8ff` 薰衣草紫 | `#5b2c8a` | 严格限于版本、命名辨析、面试加分与自测标签 |

---

## 二、提示框（Callout）全站统一语义映射

- **Danger 红框**：`callout-danger` / `callout-red` / `callout-security`，以及标题含明确红线/高危词的 `callout` / `callout-warning`
- **Warning 琥珀框**：`callout-pit` / `callout-warn` / `callout-warning` / `callout-caution` / `ztjh-me-warn`
- **Tip 绿框**：`callout-tip` / `callout-try` / `callout-done` / `callout-celebrate` / `ztjh-me-tip`
- **Concept 蓝框**：`callout-gist` / `callout-goal` / `callout-note` / `callout-info`
- **Meta 紫框**：`callout-quiz` / `callout-task`
- **通用 `.callout`（2,318 处）**：按开头前 28 字语义自动补齐 `data-ztjh-co="danger|warn|tip|concept|meta"`

---

## 三、工程实施约束（Zero-Risk 执行原则）

1. **单一真相源**：配色 Token 与样式全部集中维护在 `assets/course-runtime/unified-theme.css`，分类逻辑集中维护在 `assets/course-runtime/reader-chrome.js`。
2. **全站零破坏覆盖 358 门课**：
   - **禁止**用正则大批量改写 18 门镜像课（`springboot-zero-to-job`、`c-zero-to-job`、`cpp-zero-to-job`、`mysql-zero-to-job`、`linux-ubuntu-course`、`ai-agent-course`、`embedded-course` 等）的内联 JS 数据；改由 `reader-chrome.js` 通过幂等扫描 + 轻量 `MutationObserver` 自动为动态渲染的新章节着色。
   - **禁止**给超过 38 个字符的长加粗整句强行涂满红/绿/紫（除非本身是明确的 `安全/合规红线` 短标题）；长句子默认保持墨黑加粗。
   - **排除区域**：导航栏 `.topbar`、侧边栏 `.sidebar` / `.toc-scroll`、标题 `h1..h6`、表格表头 `th`、代码块 `pre` / `code`、`svg`、按钮、徽章 `.badge` / `.pr-pill`、以及用户手工划线高亮 `mark.ztjh-hl`。
3. **补齐未加粗的明确领起词**：对正文 `<p>` / `<li>` 开头未加粗但自带冒号的短标签（如 `注意：`、`红线提醒：`、`口诀：`、`踩坑：`、`原理：`、`切记：`、`常见误区：`、`安全提示：`），自动包裹为 `<strong class="ztjh-sem-lead" data-ztjh-sem="...">`。
4. **轻量无干扰提示**：不在每节课顶部新增重复图例框；改为给着色词条挂上精简原生 `title` 提示（悬停可见语义类型）。
5. **打印友好**：`@media print` 下保持清晰字重与深色可打印语义色，去除背景晕染。
6. **缓存版本同步**：同步升级全部 358 门课 HTML 及 `apply_unified_theme.py` / `hobby_book_builder.py` / `sync_courses.py` 中的 `unified-theme.css?v=17` 与 `reader-chrome.js?v=12`。

---

## 四、验收标准

1. `node --check assets/course-runtime/reader-chrome.js` 零语法错误。
2. `unified-theme.css` 花括号配平、`prefers-reduced-motion` 完好、浅色/深色/护眼米黄三套主题均有完整变量。
3. 以真实 358 门课程语料跑一次静态规则抽样统计：确认 **80% 以上** `<strong>` 保持墨黑加粗，无 `Bloom` / `WROOM` 类子串误报。
4. `python scripts/verify_hub.py` 返回 **`PASS`**，且未误动任何镜像课内联数据。
5. 未经用户要求，不自动 `git commit` / `git push`，不打开浏览器。
