# ZeroToJobHub 全站 UI 重构（GitHub × Linear × Vercel 级）长循环提示词

> 用途：直接复制给 AI 执行 1 小时级「扫描 → 重构 → 校验 → 精修 → 复扫」闭环；配套方案见 [UI_REDESIGN_PLAN_2026-12-30.md](../docs/UI_REDESIGN_PLAN_2026-12-30.md)。

```text
请对 E:\ZeroToJobHub 全站（总门户 index.html + 全部 404 门课程 HTML）执行「大厂工程级 UI 推倒重构 + 全站课程阅读页格式统一」的多轮扫描、重构、验证与精修闭环。

【视觉目标】
打造如 GitHub (Primer / Docs)、Linear、Vercel、Stripe Docs 般大气、克制、清晰、久读护眼的 v8.0 "Precision Docs" 设计系统：
1. 字体：现代无衬线中文/西文混排（SF Pro / Segoe UI Variable / PingFang SC / HarmonyOS Sans SC / MiSans / Noto Sans SC / Microsoft YaHei UI），代码、计数（tabular-nums）、快捷键与路径统一使用等宽字体栈；正文 16px / 行高 1.78，标题负字距 -0.025em ~ -0.035em，Windows 下取消中文斜体发虚。
2. 配色与 8 套主题：默认日间 G「极光白纸」（#f6f8fa 画布 / #ffffff 纸面 / #d0d7de 发丝线 / #0969da 主色）；默认夜间 H「曜石深空」（#0d1117 画布 / #161b22 纸面 / #30363d 发丝线 / #58a6ff 主色，避免 OLED 纯黑长文眩光）；全部 8 套主题（g/a/b/c 浅色、h/d/e/f 深色）在 styles.v4.css、unified-theme.css、app.js 三端 100% 同步，且每组主字/次字/弱字/主色/按钮文字均通过 WCAG AA >= 4.5:1 数学校验。
3. 背景与图形：默认采用极简精密建筑坐标网格（纯 CSS 32px 发丝网格 + 边缘径向渐隐 + 顶部单点柔和极光晕），零噪点大图、零花哨动画干扰；卡片采用 hairline 边框 + 克制分层柔影 + 精确悬停高亮，动效统一 140-220ms cubic-bezier(0.22, 1, 0.36, 1)，严格支持 prefers-reduced-motion 与 prefers-reduced-transparency。
4. 首页 index.html：重构顶栏（56px 精简导航 + Ctrl+K 命令触发器）、Hero 橱窗、实时统计条、断点续读 Bento、交互式代码预览窗、八大领域矩阵、课程海报轨、学习路线卡片、书架网格/列表/看板、侧栏导航、设置/备份/笔记弹窗与阅读壳；收拢过于抢眼的灵动岛/重型滤镜，保留全部现有功能与 DOM ID。
5. 全部 404 门课程页格式统一：
   - 重构 shared runtime（course.css、unified-theme.css、illus.css、course.js）：统一顶栏（嵌入阅读器自动收紧 44px）、左侧可折叠目录（活跃项竖条高亮、搜索、进度条）、舒适阅读主栏（max-width 840px）、课程标题区、阶段分割带、清爽课程卡片、GitHub Dark 风格代码块（行号/语言标签/复制反馈）、GitHub Alert 风格提示框、精细表格、折叠问答、图解画廊与灯箱、移动端抽屉、打印样式，并新增顶部 2px 实时阅读进度细线。
   - 在 unified-theme.css?v=3 中加入结构级统一覆写规则，无缝统一 17 门 scratch 只读镜像副本（兼容 data-theme / class="dark" / body.theme-dark）与 independent 页面（practical-english-course），做到点进 404 门任何一门都像同一套大厂官方技术文档。

【硬性安全与质量红线】
1. 绝不修改/移动/删除 C:\Users\11154\.gemini\antigravity\scratch 原始目录；绝不丢失或覆盖工作区已有 book.md 正文修改、widgets 互动工具、doneKey 进度键与安全/合规/医疗/法律/金融警告。
2. 100% 离线可用：零外部 CDN <script>、零在线字体外链、零断链。
3. 严禁打开任何网页或浏览器（屏幕隐私），全部校验通过无界面终端脚本完成（Python WCAG 对比度审计、CSS 括号/变量/死选择器扫描、node --check、镜像与独立课程覆盖率检查、release_check.py、verify_hub.py）。
4. 严禁自动执行 git commit / git push，全部改动保留在工作区等待人工验收。

【多轮闭环流程】
- Round 1（基线扫描）：盘点 404 门课程样式接入情况、8 主题对比度缺口、styles.v4.css 与 unified-theme.css 冲突点。
- Round 2（门户重构）：升级 index.html、assets/styles.v4.css 与 assets/app.js（THEMES、排版、Hero、预览窗、域名矩阵、卡片）。
- Round 3（课程页大一统）：升级 course.css、unified-theme.css、illus.css、course.js，修复 apply_unified_theme.py 并同步全部 404/404 课程（含 practical-english-course）。
- Round 4（深度巡检与精修）：用 Python 脚本逐项排查 WCAG AA 对比度（全 8 主题 × 前后景组合）、CSS 旧色残留、硬编码冲突样式、未闭合括号、未定义 CSS 变量、响应式断点溢出风险，发现任何问题立即回修并复扫直至 0 阻塞项。
- Round 5（总构建与验收）：运行 python -B scripts/release_check.py，确保 catalog、?v= content hash、CSS 括号、5 份 JS 语法、404/404 体检全部 PASS，最后输出详实的量化前后对比与改动文件清单。

如果想挂机跑满更长时间（例如 1 小时多轮深度打磨），建议在聊天框配合 /goal 使用本提示词。
```
