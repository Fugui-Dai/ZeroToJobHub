# ZeroToJobHub 全站 UI 重构与阅读体验统一方案（v8.0 Precision Docs）

> 生成日期：`2026-12-30`  
> 目标范围：`index.html` 总门户（今日 / 书架 / 路线 / 设置 / 命令面板 / 阅读壳）+ 全部 **404 门课程 HTML**（386 门原生课程 + 17 门 `scratch` 只读镜像副本 + `practical-english-course` 独立构建页）  
> 审美锚点：**GitHub Primer & Docs × Linear × Vercel × Stripe Docs**（大气、克制、工程级秩序感、零广告感、零花哨干扰、久读护眼）  
> 提示词配套：[ui_redesign_full_hub_loop_prompt.md](../prompts/ui_redesign_full_hub_loop_prompt.md)

---

## 一、现状审计结论（基于磁盘实测）

| 层面 | 当前状态 | 主要体验痛点 |
| :--- | :--- | :--- |
| **首页 `index.html` / `styles.v4.css`** | Apple 灰底 + 液体玻璃 SVG 滤镜 + 3D 倾斜叠卡 + 灵动岛胶囊 + 动画天空背景可选 | 视觉元素叠加过多，缺少大厂工程门户（GitHub / Linear / Vercel）的秩序感与呼吸留白；部分控件阴影偏重、顶部灵动岛易分散注意力 |
| **默认浅/深色配色** | 浅色 `#f5f5f7 / #0071e3`，深色纯黑 `#000000 / #2997ff` | OLED 纯黑配白字在长文阅读时眩光偏强；缺少 GitHub/Linear 那种柔和深炭灰（`#0d1117 / #161b22`）与精细发丝线边框体系 |
| **386 门原生课程** | 共享 `course.css` + `unified-theme.css?v=2` + `course.js` | 基础已统一，但正文阅读宽度偏宽、卡片盒子感重、缺少顶部阅读进度条、代码块与表格层次还能更像 Stripe/GitHub Docs |
| **17 门镜像课程（副本）** | 仅挂 `unified-theme.css?v=2` + `code_highlight.js` + `lesson_order_badges.js`，保留各自独立 HTML/CSS | 点进去顶栏高度、侧栏样式、卡片圆角、按钮风格、深浅切换机制与原生课存在明显割裂 |
| **`practical-english-course`** | 独立构建 HTML（仅挂 `ZTJH_ILLUS_START`） | **缺漏** `unified-theme.css`、`code_highlight.js`、`lesson_order_badges.js`，视觉与其他 403 门完全脱节 |
| **已有未提交改动** | 工作区存在 231 个已修改课程源稿（`book.md` 与部分 HTML） | 严禁覆盖/回退内容改动；所有 UI 重构通过**共享运行时、样式层、门户页与幂等注入**完成 |

---

## 二、v8.0 “Precision Docs” 设计系统规范

### 1. 配色与 8 套主题全同步（均需满足 WCAG AA ≥ 4.5:1）
- **G · 极光白纸（默认日间，GitHub × Vercel）**：画布 `#f6f8fa` · 纸面 `#ffffff` · 次级 `#f0f3f6` · 发丝边 `#d0d7de`（浅 `#e5e9ef`）· 墨字 `#0f172a` · 正文 `#24292f` · 次级 `#57606a` · 主色 `#0969da`（按钮 `#0969da` / 悬停 `#0550ae` / 软底 `rgba(9,105,218,.08)`）· 成功 `#1a7f37`
- **H · 曜石深空（默认夜间，GitHub Dark × Linear）**：画布 `#0d1117` · 纸面 `#161b22` · 次级 `#1c2128` · 发丝边 `#30363d`（浅 `#21262d`）· 墨字 `#f0f6fc` · 正文 `#c9d1d9` · 次级 `#8b949e` · 主色 `#58a6ff`（按钮 `#1f6feb` / 软底 `rgba(56,139,253,.15)`）· 成功 `#3fb950`
- **其余 6 套主题同步保留并对齐对比度**：`a` 纯白极简 · `b` 护眼浅绿 · `c` 清爽暖纸 · `d` 深海石墨 · `e` 极光蓝黑 · `f` OLED 纯黑

### 2. 精密建筑网格背景（零 GPU 负担）
- 默认纯 CSS `32px × 32px` 淡雅坐标网格（`radial-gradient` 边缘柔和淡出）+ 顶部克制的单点径向极光晕（浅色 7%、深色 10%），无噪点大图、无干扰动画，保留用户在设置中切换场景氛围的能力。

### 3. 排版与阅读尺度
- **无衬线字体栈**：`-apple-system, BlinkMacSystemFont, "Segoe UI Variable Display", "PingFang SC", "HarmonyOS Sans SC", "MiSans", "Noto Sans SC", "Microsoft YaHei UI", "Segoe UI", system-ui, sans-serif`
- **等宽字体栈**（仅用于代码、`tabular-nums` 数据、快捷键、路径）：`ui-monospace, "SF Mono", "JetBrains Mono", "Cascadia Code", Menlo, Consolas, monospace`
- **课程正文阅读体验**：默认 `16px / 1.78` 行高、阅读主栏 `max-width: 840px`（宽表/代码自适应横向滚动）、取消 Windows 中文斜体锯齿（改为微加粗正体）、标题负字距 `-0.025em`、明确层次的字重对比。

### 4. 图形与微交互
- 精简无意义的视觉噪声（去掉重型 SVG 位移滤镜与夸张弹跳阴影），采用 **发丝边框 + 分层柔影 + 精确 `140–220ms cubic-bezier(0.22, 1, 0.36, 1)` 动效**。
- 顶部 `56px` 固定导航栏（毛玻璃 + `1px` 底线），阅读器内置 **`2px` 实时滚动阅读进度细线**。
- 首页灵动岛收拢为克制、优雅的底部/顶部状态提示，不抢占视线、不遮挡顶栏。
- 全部尊重 `prefers-reduced-motion` 与 `prefers-reduced-transparency`。

---

## 三、全站统一课程页改造策略（404/404 零例外）

1. **共享层单一权威源（零风险覆盖 386 门原生课）**：
   - 重构 `assets/course-runtime/course.css`：顶栏、左侧 TOC（带高亮指示条与搜索过滤）、Stage 章节分割带、清爽课程卡片、GitHub Dark 风格代码块、GitHub Alert 风格提示框、斑马纹精细表格、折叠问答、移动端抽屉、打印排版。
   - 重构 `assets/course-runtime/illus.css`：与 v8.0 token 完全对齐的图解画廊、豆包占位卡与灯箱视图。
   - 升级 `assets/course-runtime/course.js`：新增**顶部 2px 实时阅读进度细线**（纯滚动节流零卡顿），保持打卡、笔记高亮、快捷键 `J/K/C/M`、字号/主题 `postMessage` 联动、导出/导入进度 100% 兼容。
2. **全局统一覆写层（无缝统一 17 门镜像副本 + `practical-english-course`）**：
   - 重构 `assets/course-runtime/unified-theme.css?v=3`：不仅统一色板/字体/滚动条，还新增结构级统一规则，覆盖镜像课常见的 `header.topbar`、`aside.sidebar`、`main.main / .content / .content-wrap`、`.lesson-card / .card`、`.code-wrap / .code-block / pre`、`.callout`、`table`、`.stage-banner`、`blockquote`、`details`，让 **所有 404 门课程点进去都像同一家大厂出品的官方技术文档站**。
3. **补齐唯一漏网课程 `practical-english-course`**：
   - 幂等注入 `ZTJH_THEME_START`（`unified-theme.css?v=3`），不改动英语正文与 `eng_course_72_state_v1` 进度键，并对全站 404 门执行 `apply_unified_theme.py` 刷新 `?v=3`。
4. **安全红线**：
   - 绝不修改 `C:\Users\11154\.gemini\antigravity\scratch` 源目录。
   - 绝不丢失或改写任何课程的 `doneKey`、`book.md` 正文、交互小工具（`widgets/`）与安全警告。
   - 绝不引入外部 CDN `<script>` 或字体外链（100% 离线可用）。

---

## 四、执行波次与闭环验收

| 阶段 | 内容 | 验收门槛 |
| :--- | :--- | :--- |
| **Phase 0：基线审计** | 扫描 404 门课程运行时引用、8 主题对比度、CSS/JS 语法 | 明确缺失项（`practical-english-course`）与基线数据 |
| **Phase 1：门户 v8.0 重构** | 更新 `index.html`、`assets/styles.v4.css`、`assets/app.js` 主题与卡片/预览窗/Hero | 保留全部 JS ID 与功能；CSS 括号平衡、`node --check` 通过 |
| **Phase 2：课程阅读页全统一** | 重构 `course.css`、`unified-theme.css`、`illus.css`、`course.js`，并同步 `?v=3` 到 404/404 | 404/404 全部接入 `unified-theme.css?v=3`，零漏网 |
| **Phase 3：多轮扫描与精修** | 无界面 Python 审计：WCAG AA 对比度（8 主题全矩阵）、CSS Token 完整性、死选择器/硬编码旧色排查、镜像 DOM 覆盖度、响应式断点核查 | 8 主题全部 ≥ 4.5:1，0 旧版冲突硬编码色残留 |
| **Phase 4：构建与终检** | 运行 `python -B scripts/release_check.py`（重建 catalog + 同步 `?v=` hash + CSS/JS 检查 + `verify_hub.py`） | 全量 PASS，改动保留在工作区未提交，输出完整前后对比报告 |

> **约束提醒**：遵循屏幕隐私规则，全程**不打开网页/浏览器**；遵循 Git 安全规则，全程**不执行 `git commit` / `git push`**。
