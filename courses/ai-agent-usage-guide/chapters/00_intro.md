# 写在前面：从零学会“驾驭 AI Agent 工具”

> **官方下载、环境安装与权威文档直链**（适配基线：`2026 工具版（按官网核实）` · 核验 `2026-12`）：[Antigravity 官方下载](https://antigravity.google/download) · [Claude Code 官方文档](https://docs.anthropic.com/en/docs/claude-code/) · [Codex CLI 官方文档](https://learn.chatgpt.com/docs/codex/cli) · [Cursor 官网下载](https://cursor.com) · [DeepSeek Harness (GitHub)](https://github.com/deepseek-ai/deepseek-harness) · [Hermes Agent (GitHub)](https://github.com/NousResearch/hermes-agent) · [Grok Build (GitHub)](https://github.com/xai-org/grok-build)  
> *安全提示：一律从上方 `https://` 官网或官方 GitHub Releases 下载，拒绝第三方高速下载站与破解包；安装路径避免中文与空格，版本参数以官方最新文档为准。*

你以前可能只把 AI 当成一个**网页聊天框**——问它一句、它答一段，然后你自己累得半死去复制、粘贴、改错、重问。  
而这门课要带你跨过那道门槛：学会真正使用现代 **AI Agent（智能体）与编程工作台**——无论是 **Claude Code、OpenAI Codex、Google Antigravity、Cursor**，还是开源可扩展的 **DeepSeek Harness（`dsh`）、Hermes Agent、Grok Build**——包括它们的 **CLI（命令行终端版）** 和 **桌面端 / IDE 版**。

> **先分清两门 AI 课，别选混：**
> - **本课《AI Agent 与编程工具实战使用（36 课）》**：教**怎么当“指挥官”**——安装、手动配 API Key、写身份/规则文档、用 `/init`、写高质量提示词、布置任务、派子代理、用 Hooks/Skills/MCP、防踩坑与控账单。零基础可直接学！
> - **隔壁《AI Agent 开发（72 课）》**：教**怎么当“造车工程师”**——用 Python 从零写 ReAct 循环、RAG 知识库、MCP 服务端和 LangGraph 工程并求职。建议先用好工具，再学自己造工具。

## 学习路线与标记说明

| 阶段 | 课程范围 | 核心目标 | 适合人群 |
| :--- | :--- | :--- | :--- |
| 阶段一 | 第 1–6 课 | 概念扫盲、终端准备、手动安全配置 API Key、看懂规则文档 | 完全零基础 |
| 阶段二 | 第 7–12 课 | 掌握 `/init`、写 `AGENTS.md`/`CLAUDE.md`、提示词公式与上下文投喂 | 所有想少返工的人 |
| 阶段三 | 第 13–19 课 | 七大主流工具逐一通关（Claude Code / Codex / Antigravity / Cursor / `dsh` / Hermes / Grok Build） | 按自己主力工具精读 |
| 阶段四 | 第 20–25 课 | 布置大小任务、`/plan`、`/compact`、沙箱权限、`git diff` 验收与账单控制 | 每天干活提效 |
| 阶段五 | 第 26–31 课 | 子代理隔离分工、并行团队、Skills、Hooks 与 MCP 进阶 | 想更上一层楼 |
| 阶段六 | 第 32–36 课 | 安全红线、防依赖症、跨工具组合拳、非编程迁移与职业化证据 | 长期进阶与求职 |

> **诚实声明（非常重要）**：AI Agent 工具迭代速度极快，菜单名称、模型代号、订阅额度、价格与部分 CLI 参数会随版本更新而调整。本课所有命令与配置路径均基于编写时的公开文档与实测整理；**动手前如发现某界面或参数与文中略有差异，一律以对应工具的官方最新文档为准。** 绝不要把真实 API Key 贴进聊天框、截图或公开代码仓库！

## 开始前的最小心态

1. **不要怕命令行（CLI）**：终端只是“用打字代替点鼠标”。它比点界面更稳、更容易复用、更容易让 Agent 批量帮你做事。
2. **先跑通一个最小闭环**：你不需要一天学会 7 款工具！先挑 1 款主力（比如 Antigravity / Claude Code / Codex / Cursor），完成“初始化 `/init` → 写规则 → 派一个小任务 → 看 `git diff` 验收”就赢过大多数人了。
3. **你永远是负责人**：AI 写得再快、语气再自信，也可能犯错、瞎编参数或误删文件。学会**拆任务、设护栏、做验证**，才是真正的“更上一层楼”。
