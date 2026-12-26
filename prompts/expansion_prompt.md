# 42 门全能扩充计划 · 优化版执行提示词（可复用）

本文件记录了将 `E:\ZeroToJobHub` 从 27 门扩充至 42 门时的原始需求分析与优化后提示词模板。

## 原始诉求 vs 教授级优化点

| 你的原话 | 优化后的工程要求 |
| :--- | :--- |
| “再加 11 大类教程，如果项目里已有可以提取出来” | 先扫描现有 27 门课做**查重矩阵**：不重复造已有 Java 核心（`java-mybatis-handbook`）、Spring Boot、Cocos、Unity；补齐真正空白的 **JavaWeb、前端/Vue、构建工具、小程序、三端游戏架构**，并在每门新课开头写明“与现有课程的分工衔接”。 |
| “编程语言要有 Windows、Mac、Linux 平台（HTML/直播等不用）” | 明确区分：`C#`、`Qt`、`Python`、`Go`、`JavaWeb`、`Git/Maven/Gradle` 给完整三端安装/命令/路径差异；`HTML/CSS/JS`、`TS/Vue`、`摄影剪辑`、`AI 视频`、`英语`、`直播` 聚焦通用工作流，不硬塞无意义三端对比。 |
| “加上 GitHub 上的 CC Switch、Magpie、Orca” | **先联网核实真实仓库**（`farion1231/cc-switch`、`Blinue/Magpie`、`stablyai/orca` 与同名 `OrcaSlicer/OrcaSlicer`），绝不靠猜捏造功能；并加上开源软件防投毒、认准官方 Release 的安全红线。 |
| “零基础入门到精通 + 先写计划再执行” | 先落地 `EXPANSION_PLAN.md` 与新分类架构，再分批编写 15 门零基础到进阶课程（含 6 个离线互动工具）、重建索引、跑全量脚本校验与 Git 提交。 |

## 可复用完整执行提示词

```text
请严格遵循 E:\ZeroToJobHub\AGENTS.md，在不改动 C:\Users\11154\.gemini\antigravity\scratch 原件、不删除 courses/ 内任何现有课程的前提下，执行 11 项全能课程扩充：
1. 先盘点现有课程重叠点，避免重复编写 Java 核心与引擎基础；联网核实 CC Switch、Magpie、Orca 等开源项目真实信息。
2. 编写 EXPANSION_PLAN.md 记录查重矩阵、分类结构、15 门新课清单与验收标准。
3. 在 data/courses.manifest.json 中新增it-lang（现代编程语言）、it-frontend（前端与小程序）、hobby-media（影像创作与直播）、hobby-lang（实用英语与出海）四个分类，新增对应推荐学习路线图。
4. 按“零基础大白话 + 生活类比 + 可执行步骤 + ⚠️ 避坑红线 + 5 分钟练习 + <details> 自测”标准，批量创建 15 门新课与 6 个零依赖离线互动工具：
   - 含 Win/macOS/Linux 三端：C#/.NET、Qt 6、Python、Go、JavaWeb 原生底座、Git/Maven/Gradle
   - 聚焦通用工作流：HTML/CSS/JS、TypeScript/Vue 3、微信小程序与云开发、游戏三端架构与发布、拍照调参与剪辑、AI 生成视频、实用英语（交流/软件/外贸）、GitHub 开源神器（CC Switch/Magpie/Orca 等）、直播操盘与合规
5. 使用 hobby_book_builder.py 构建全部 15 门新课，更新 index.html / AGENTS.md / README.md / DESIGN.md / PLAN.md，运行 build_catalog.py、node --check、py_compile、verify_hub.py 校验 42 门全部通过，并创建干净的 Git 提交。
```
