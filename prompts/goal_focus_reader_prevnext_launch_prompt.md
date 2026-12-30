# ZeroToJobHub「单节专注阅读 × 上一节/下一节 × 减负排版 × 精通与纯静态上线」多轮闭环提示词

> 适用模式：`/goal` 长程自主执行（多轮「扫描 → 设计 → 实现 → 验证 → 复扫」闭环）
> 范围：`E:\ZeroToJobHub`（`404` 门课程 = `386` 门原生 + `practical-english-course` + `17` 门只读镜像；100% 纯静态零后端）

## 一、核心痛点与量化目标

1. **解决“一进去内容太多、字体密密麻麻劝退用户”**
   - 原生 `386/386` 门课默认开启 **「单节专注模式」（Focus Mode）**：每次只渲染展示 **1 节当前课程**（其余隐藏但不删除 DOM，搜索/筛选/打印自动切回全量），并持久化记忆用户偏好（`localStorage`，随时一键切换 **`单节 / 全文`**）。
   - 优化阅读排版（舒适行宽 `max-width: 780px`、舒适行高 `1.82`、卡片呼吸感留白、段落与小标题间距层次），拒绝“文字墙”。
2. **补齐全站「上一节 / 下一节」无缝切换**
   - 每节顶部显示本节进度与预计阅读时长（`第 X / N 节`），底部挂载清晰醒目的 **「← 上一节（含标题）」/「标记学完并继续」/「下一节（含标题） →」** 翻页条；
   - 支持键盘快捷键 **`←` / `→` / `J` / `K`** 翻页、**`C`** 标记完成、**`M`** 展开/收起目录、**`/`** 搜索；
   - 支持从门户「继续上次阅读位置」/ URL `#hash` / 目录点击 / 互动工具锚点 `#widget-...` **无缝直达对应课时或工具**，零断跳。
3. **确保深浅模式、移动端、打印 PDF 与纯静态上线 100% 兼容**
   - 翻页栏、模式切换胶囊、状态指示在**全部 4 套浅色主题 + 4 套深色主题 + OLED 纯黑**下对比度清晰；
   - 移动端（`≤ 900px` / `≤ 640px`）上下按钮自适应换行，点击热区 `≥ 44px`；
   - `@media print` 强制显示全部课时并隐藏翻页按钮，打印/导出 PDF 完整无缺；
   - **纯静态零后端**：`node --check` 校验 JS 语法，`EXT_SCRIPTS=0`、`EXT_CSS=0`、`CASE_MISMATCHES=0`、`BROKEN_HTML_REFS=0`、`.nojekyll` / `404.html` / `robots.txt` / SEO meta 齐备、`PUBLISHED_SECRET_HITS=0`。
4. **确保版本缓存刷新生效与精通闭环保持**
   - 同步更新 `assets/course-runtime/course.js` 与 `unified-theme.css` 引用版本号（cache-busting `?v=`），避免用户浏览器命中旧缓存看不到上一节/下一节；
   - 保持 `404` 门课 / `50` 分类 / `60` 路线、`NO_GLOSSARY_HEAD=0`、`NO_CAPSTONE=0`、`NO_CHECKLIST=0`、`REMAINING_BROKEN_DARK_WIDGET=0` 全部零回归。

## 二、标准闭环步骤

1. 检查 `main` / `.lesson-card` / `.stage-banner` / `.widget-embed` / `.hero` 的真实父子与兄弟 DOM 结构；
2. 在 `assets/course-runtime/course.js`（单一真相源）实现单节专注模式、顶部切换按钮、底部上一节/下一节翻页条、进度与快捷键联动、搜索/筛选/锚点/工具直达自动切换；
3. 在 `assets/course-runtime/unified-theme.css` 实现翻页栏与模式胶囊双主题样式、舒适阅读行宽/行距/留白与 `@media print` 全文还原；
4. 同步刷新课程 HTML 的 runtime 版本查询串并执行静态语法与全站兼容性检查（无浏览器/无测试套件违反规则）；
5. 复扫 `static_launch_audit.py` + `catalog.js` 大小写完整性 + 精通/暗黑模式回归检查，输出终检报告（保留本地未提交状态）。

## 三、红线约束

- 严禁修改 `C:\Users\11154\.gemini\antigravity\scratch` 源目录；
- 严禁引入外部 CDN 脚本或任何后端依赖；
- 严禁破坏深浅模式、代码高亮、笔记划词、Android Java/Kotlin 切换、互动小工具及打印 PDF；
- 严禁自动 `git commit` / `git push` 或打开浏览器。
