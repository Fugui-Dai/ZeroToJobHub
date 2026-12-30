# ZeroToJobHub 全站 UI / 排版 / 404 课格式统一（v9.0）1 小时级长循环提示词

> 用途：配合 `/goal` 挂机执行多轮「取证扫描 → 精准重构 → 校验 → 精修 → 复扫」闭环。  
> 配套蓝图：[UI_REDESIGN_PLAN_2026-12-30.md](../docs/UI_REDESIGN_PLAN_2026-12-30.md)

```text
请对 E:\ZeroToJobHub（v1.0.8：index.html 总门户 + 404 门课程 HTML + 50 个一级分类 + 333 个离线互动小工具）执行「GitHub × Linear × Vercel × Stripe Docs 级 UI、排版、字体、配色、背景、图形与 404 课格式全面统一」的多轮深度闭环重构。

【设计目标】
1. 排版与字号纪律（Typography & Layout）：
   - 门户建立清晰字号阶梯，彻底清零所有 <11px（9.5px/10px/10.5px）极小难读文字；章节垂直间距放宽至 44px，卡片网格与留白呼吸匀称；所有主卡片统一 1px 发丝边框 + 16px 圆角 + 分层极柔阴影。
   - 合并并清理重复 CSS 选择器（如重复的 .back-top-btn / .topbar），移除旧式塑料高光与冗余动效。
   - 课程阅读页正文保持 16px / 1.78 行高与舒适阅读宽度，标题层次、表格留白、代码块、提示框与移动端 390px 排版清晰舒展。
2. 配色、背景与 8 套主题：
   - 默认日间 G「极光白纸」（#f6f8fa / #ffffff / #d0d7de / #0969da）；默认夜间 H「曜石深空」（#0d1117 / #161b22 / #30363d / #58a6ff）。
   - 全 8 套主题（g/a/b/c 浅、h/d/e/f 深）及 sepia 在 styles.v4.css、unified-theme.css、app.js 三端 1:1 同步，所有前后景对比度通过 WCAG AA >= 4.5:1。
   - 背景采用纯 CSS 36px 精密建筑坐标网格 + 柔和单点极光晕（零噪点大图、零 GPU 负担）。
3. 图形与视觉细节：
   - 为首页「八大学科领域」矩阵补充 8 枚风格统一的极简线性 SVG 专属图标（100% 离线内联，零外链）。
   - 全站暗色代码块统一为标准 GitHub Dark Default 语法高亮（底色 #0d1117，最低对比度 >= 6.0:1）。
   - 全站 404/404 门课程统一配备 2px 顶部实时滚动阅读进度细线。
4. 404 门课程页安全大一统（含 17 门只读镜像副本 + practical-english-course）：
   - 在 unified-theme.css?v=5 中统一 --topbar-h: 52px（嵌入 iframe 时 44px）与 --sidebar-w: 296px，严格区分 9 门 position: fixed 顶栏镜像课与 8 门 position: sticky 镜像课，绝不造成第 1 课标题被顶栏遮挡。
   - 同步升级 practical-english-course 排版与暗色兼容，保持其进度键与交互 100% 不变。
5. 333 个离线小工具移动端适配：
   - 扫描并批量安全补齐缺失的 <meta name="viewport" content="width=device-width, initial-scale=1.0" />，清理旧色残留。

【硬性安全红线】
1. 绝不修改/移动/删除 C:\Users\11154\.gemini\antigravity\scratch 原始目录；绝不丢失任何课程正文、安全/医疗/法律/金融警告与 doneKey 进度键。
2. 100% 离线可用：零外部 CDN <script>、零在线字体、零坏链。
3. 严禁打开任何网页或浏览器（屏幕隐私），全程通过无界面 Python/Node 终端脚本完成所有审计与验证。
4. 严禁自动执行 git commit / git push，改动保留在工作区等待人工验收。

【5 轮闭环流程】
- Round 1（基线取证）：扫描 font-size 分布与 <11px 文字、重复 CSS 选择器、17 门镜像 fixed/sticky 与尺寸差异、333 个 widget viewport 缺口、WCAG 对比度。
- Round 2（门户排版与图形重构）：升级 styles.v4.css（排版节奏、清零 <11px、统一卡片/边框/返回顶部）与 app.js（8 大域专属 SVG 线性图标、排版细节）。
- Round 3（404 课与 333 小工具大一统）：升级 unified-theme.css?v=5 与 course.css，执行 apply_unified_theme.py 同步 404/404，安全补齐 231 个小工具 viewport 并清理旧色。
- Round 4（多维度复扫与精修）：用 Python 校验 <11px=0、0.5px=0、transition:all=0、重复选择器=0、80+ 组 WCAG AA >= 4.5:1、404/404 v5 覆盖与进度条覆盖、333/333 viewport 覆盖。
- Round 5（总构建与验收）：运行 python -B scripts/release_check.py，确认 catalog、hash、CSS/JS 语法、verify_hub.py 全部 PASS，输出量化前后对比报告。
```
