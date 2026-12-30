# 单节专注阅读模式（Focus Mode）× 上一节/下一节 × 减负排版 × 纯静态上线报告（2026-12-30）

- 优化后提示词：[goal_focus_reader_prevnext_launch_prompt.md](../prompts/goal_focus_reader_prevnext_launch_prompt.md)
- 覆盖范围：全站 **404 门课程 / 50 个一级分类 / 60 条路线图**
  - **386/386 原生课程**（100% 接入 `assets/course-runtime/course.js?v=3` + `unified-theme.css?v=6`）：默认开启「单节专注模式」+ 底部「上一节 / 标记学完并下一节 / 下一节」导航栏 + 舒适行宽留白；
  - `practical-english-course` 及 `17` 门只读镜像：同步享受 `unified-theme.css?v=6` 舒适排版（未修改 `C:\Users\11154\.gemini\antigravity\scratch` 源目录）。

---

## 一、本次核心体验升级

| 痛点 | 修复方案（单一真相源：[course.js](../assets/course-runtime/course.js) + [unified-theme.css](../assets/course-runtime/unified-theme.css)） |
| :--- | :--- |
| 点进课程几十节课一口气铺满屏，内容太多劝退 | **默认开启「单节专注模式」（Focus Mode）**：每次只展示当前 **1 节**，其余 DOM 原样保留（零数据丢失）；顶栏 `#ztjhModeBtn` 一键在 **`单节模式 / 全文模式`** 间切换并记忆至 `localStorage` (`hub_reader_mode_v1`) |
| 没有上一节 / 下一节 | 当前课时底部自动挂载 `.ztjh-pager`：**`← 上一节（显示真实标题）`** · **`✓ 标记学完并下一节`** · **`下一节（显示真实标题） →`**；翻页自动滚动至顶部、更新目录高亮并保存阅读锚点 |
| 键盘与目录联动 | 支持 **`←` / `→` / `J` / `K`** 翻页、**`C`** 标记完成、**`M`** 收放目录、**`/`** 搜索；搜索/筛选自动切回全量展示匹配课时，清空后恢复单节专注 |
| 互动小工具与锚点直达 | 点击顶部 `.tool-pill`（`#widget-...`）或带 `#hash` 打开课程时，自动激活所属课时并精准滚动至目标工具/锚点 |
| 字体拥挤、文字墙压迫感强 | 内容区收敛舒适行宽 `max-width: 840px`、行高提升至 `1.82`、段间距 `14px`、卡片桌面内边距 `24px 28px` / 手机 `16px 15px`；课时头部仅显示平静简洁的 **`第 X / N 节`**（隐藏易焦虑的阅读时长胶囊） |
| 滚动监听在隐藏课时上误跳目录 | 已增加 `!isFocusActive()` 守卫，单节模式下滚动绝不误改左侧目录高亮与锚点 |
| 打印 / 导出 PDF | `@media print` 强制显示全部课时、阶段横幅与导语，隐藏翻页栏与模式按钮，导出完整 PDF 无缺失 |
| 浏览器旧缓存看不到新功能 | 387 门原生课程 HTML 与 [hobby_book_builder.py](../scripts/hobby_book_builder.py)、[apply_unified_theme.py](../scripts/apply_unified_theme.py) 同步升级为 **`unified-theme.css?v=6`** 与 **`course.js?v=3`** |

---

## 二、回归与纯静态上线终检

- **`node --check`**：`8/8` JS 通过（`JS_FAIL=0`）
- **原生课程挂接完整度**：`BUMPED_NATIVE_HTMLS=387`，`MISSING_HOOKS=0`
- **暗黑模式小工具回归**：`REMAINING_BROKEN_DARK_WIDGETS=0`（94 门课程已修复，`pet_safety_lab` 等自带深色样式不再被 `!important` 覆盖）
- **纯静态上线指标**（`414` 个 HTML）：`EXT_SCRIPTS=0`、`EXT_CSS=0`、`CASE_MISMATCHES=0`、`BROKEN_HTML_REFS=0`、`FILES_OVER_10MB=0`、`PUBLISHED_SECRET_HITS=0`、`.nojekyll` / `404.html` / `robots.txt` / SEO & OG meta 齐备
- **目录与封面精确大小写校验**：`50 tracks, 404 courses, 60 roadmaps, MISS_HREF=0, MISS_COVER=0`

> 备注：全部改动保留在本地工作区**未提交、未推送**；未运行 `verify_hub.py`、未打开浏览器。刷新查看效果后如需提交与 push，告诉我即可。
