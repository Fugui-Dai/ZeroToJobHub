# ZeroToJobHub 全站 UI / 排版重构与 404 课格式统一方案（v9.0 Precision Docs）

> 生成日期：`2026-12-30` · 基线版本：`v1.0.8`（`06c63b4`）  
> 目标范围：`index.html` 总门户（今日 / 书架 / 路线 / 设置 / 命令面板 / 笔记 / 阅读壳）+ 全部 **404 门课程 HTML**（386 原生 + 17 只读镜像副本 + `practical-english-course`）+ **333 个离线互动小工具（`widgets/`）**  
> 当前规模：**404 门课程 · 50 个一级扁平分类 · 60+ 条路线图 · 12,574 节正课 · 749+ 个 HTML**  
> 审美锚点：**GitHub Primer & Docs × Linear × Vercel × Stripe Docs**（大气克制、清晰排版、层次分明、久读护眼）  
> 配套长循环提示词：[ui_redesign_full_hub_loop_prompt.md](../prompts/ui_redesign_full_hub_loop_prompt.md)

---

## 一、v9.0 深度取证审计发现（相比 v8.0 新挖掘出的真实痛点）

| 层面 | 磁盘实测发现 | 本轮 v9.0 解决方案 |
| :--- | :--- | :--- |
| **排版字体阶梯杂乱** | `styles.v4.css` 存在 **32 种** 零散字号声明，含 **14 处 `<11px`**（`9.5px`、`10px`、`10.5px`）过小难读文字 | 建立清晰的字号 Token，**全站清零 `<11px` 极小字**（徽章/角标下限提升至 `11px`，标签与正文清晰拉开层次） |
| **门户视觉呼吸与组件一致性** | `.today-view` 间距 `38px` 偏紧；`.td-panel` 用 `var(--shadow)` + `18px` 圆角，与 `.fl-continue`（`1px` 边 + `16px`）不统一；`.back-top-btn` 存在 **2 处重复声明**且仍带旧式塑料高光；8 大领域磁贴缺乏专属图标 | `.today-view` 放宽至 **`44px` 章节呼吸节奏**；所有卡片统一 `1px solid var(--border)` + `16px` 圆角 + `var(--shadow-xs)`；合并重写 `.back-top-btn`；为 8 大领域补齐**极简线性 SVG 专属图标**（100% 离线零请求） |
| **17 门镜像课尺寸割裂** | 实测 `topbar` 高度混杂 **`54 / 56 / 58 / 60px`**，侧栏宽度混杂 **`292 / 300 / 305 / 310 / 320 / 326px`**，其中 **9 门用 `position: fixed`**、**8 门用 `position: sticky`** | 在 `unified-theme.css?v=5` 中以 **`--topbar-h: 52px; --sidebar-w: 296px`**（嵌入态 `44px`）安全统一；严格区分 `fixed` 与 `sticky` 顶栏，绝不遮挡第 1 课标题 |
| **`practical-english-course`** | `topbar: 58px`、存在 `<11.5px` 小字、独立色板 | 接入 `unified-theme.css?v=5` + 强制 `52px / 296px` + 统一卡片圆角/边框 + `2px` 阅读进度细线 + `ztjh:theme` 联动 |
| **333 个互动小工具 (`widgets/`)** | **231 / 333** 缺少 `<meta name="viewport">`（手机端易缩放失真），**1 个** (`win_mac_switch_lab.html`) 残留旧色 `#0071e3` | 批量安全注入 `viewport` meta，清理 `#0071e3` → `#0969da`，保障全站移动端排版可读 |

---

## 二、v9.0 核心设计规范

1. **排版节奏（Typography & Layout）**：
   - 门户字号阶梯：`11px`（最小辅助角标）→ `12px`（元信息/徽章）→ `13px`（次级文案/导航）→ `14.5px`（默认 UI）→ `16px`（卡片标题/正文）→ `19–20px`（区块小标题）→ `24px`（大节标题）→ `clamp(32px, 3.8vw, 52px)`（Hero 主标题）
   - 门户章节垂直间距 `44px`（桌面）/ `28px`（手机），卡片网格 `gap: 24px 20px`
   - 课程阅读页正文固定 `16px / 1.78` 行高、主栏 `max-width: 900px`（舒适阅读宽度与宽表/代码块兼顾）、标题 `scroll-margin-top` 精准避让顶栏、段间距与标题上下留白清晰分层
2. **配色与 8 套主题全矩阵 WCAG AA（≥ 4.5:1）**：
   - 默认日间 `G · 极光白纸`（`#f6f8fa` / `#ffffff` / `#d0d7de` / `#0969da`）
   - 默认夜间 `H · 曜石深空`（`#0d1117` / `#161b22` / `#30363d` / `#58a6ff`）
   - 同步其余 6 套主题（`a` 纯白极简、`b` 护眼浅绿、`c` 清爽暖纸、`d` 深海石墨、`e` 极光蓝黑、`f` OLED 纯黑）及 `sepia`
3. **图形与克制特效**：
   - 纯 CSS `36px` 精密建筑坐标网格 + 顶部柔和极光晕
   - **8 大领域专属线性 SVG 图标**（起步指南针 / 编程代码 / 移动图形 / AI 算力星芒 / 硬件芯片 / 商业层级 / 金融天平 / 生活叶片）
   - 标准 **GitHub Dark Default** 代码高亮（在 `#0d1117` 上最低对比度 `6.15:1`）
   - **404 / 404** 课程统一搭载 **`2px` 顶部实时滚动阅读进度细线**
4. **安全红线**：
   - 绝不修改 `C:\Users\11154\.gemini\antigravity\scratch` 源目录
   - 绝不丢弃或覆盖 `book.md` 正文、安全/合规警告、`doneKey` 进度键
   - 100% 离线（0 外链 `<script>`、0 在线字体）
   - 全程**不打开网页/浏览器**、**不自动执行 `git commit` / `git push`**

---

## 三、多轮闭环验收门槛

1. `styles.v4.css`：**`0` 处 `<11px` 极小字**、**`0` 处 `0.5px` 模糊边框**、**`0` 处 `transition: all`**、**`0` 处旧色残留**、**`0` 处重复 `.back-top-btn` / `.topbar`**
2. `index.html`：8 大领域全部拥有专属离线 SVG 图标，无断链，content hash 同步
3. `unified-theme.css?v=5`：**`404 / 404`** 课程全覆盖，`fixed`/`sticky` 顶栏安全隔离
4. `widgets/`：**`333 / 333`** 全部具备 `<meta name="viewport">`，**`0`** 旧色残留
5. **WCAG AA**：门户 **8/8 主题（80 组）** 与课程 **9/9 主题** 全部 **`≥ 4.5:1`**
6. **总门禁**：`python -B scripts/release_check.py` 与 `verify_hub.py` 全部 **`PASS` (exit code 0)**
