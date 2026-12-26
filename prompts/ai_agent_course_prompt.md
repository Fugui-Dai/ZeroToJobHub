# AI Agent 使用教程增补与门户升级 · 优化版任务提示词

本文件记录了本次需求的原始描述、优化后的执行提示词与验收标准，方便你日后想再让 AI 新增或扩充其他课程时直接复用。

---

## 原始诉求 vs 优化拆解

| 原始描述 | 潜在风险 / 易漏点 | 优化后的执行要求 |
| :--- | :--- | :--- |
| “加上 AI Agent 的使用，Claude、Codex、Antigravity、DeepSeek Harness、Hermes、Cursor、Grok 的 CLI 和桌面端” | 若不先查证当前官方文档，容易编造错误的 CLI 命令、配置文件路径或环境变量名 | 先查阅本机技能文档（`antigravity-guide` / `agy-customizations`）与联网检索官方文档，严格区分**已核实命令/路径**与**随版本变动需核对官网**的部分 |
| “Antigravity 怎么手动配置 key，哪些文档设置身份，执行 `/init` 命令，怎么布置任务、子代理、怎么写提示词” | 零基础最容易被术语劝退，或把真实 API Key 写进代码/Git 导致盗刷 | 专门设“零基础破冰 + API Key 安全配置 + 身份规则文档对比 + `/init` 实操 + 提示词模板 + 子代理/Hooks/Skills/MCP”全链路课程，并内嵌**2 个离线互动工具**（架构图解 + 提示词/配置生成器） |
| “你看 AI 要不要单独列出来，不要和游戏放在一起” | AI（开发与使用）和游戏引擎受众、工具栈、求职路线完全不同，混在一起影响查找 | 在 `data/courses.manifest.json` 中正式拆分为 **`it-game`（游戏开发引擎）** 与 **`it-ai`（AI 大模型与 Agent）** 两个独立分类，并补充 **AI 工具与 Agent 驾驭路线** |
| “你的身份是不是也要更新了” | 原 `AGENTS.md` 只泛泛提到“AI 使用技巧”，且写死了“9 门原生课程” | 同步更新 `AGENTS.md` 与 `prompts/mentor_persona.md`：加入 AI Agent 工具链、密钥卫生、规则文档、子代理与不捏造参数边界，并把原生课程数量更新为 **10 门**（9 兴趣 + 1 AI 使用教程） |

---

## 优化后的完整执行提示词（可复用模板）

```text
请严格遵循项目根目录 AGENTS.md 的“全能教授型导师”身份（严谨、平等、不虚构履历与未核实参数、先验证再汇报），为 E:\ZeroToJobHub 完成以下 5 项工作：

1. 先核实再动笔：
   - 核对 Claude Code、OpenAI Codex CLI/Desktop、Google Antigravity（App / agy CLI / IDE / SDK）、Cursor、DeepSeek Harness（dsh）、Hermes Agent（NousResearch）、Grok Build 的真实安装方式、环境变量/BYOK 方式、身份与规则文档位置、/init 与核心斜杠命令、子代理与 MCP 机制。
   - 凡涉及易随版本迭代的细节，明确提示“以官方最新文档为准”。

2. 独立拆分 AI 分类：
   - 将 data/courses.manifest.json 中的 it-game-ai 拆为 it-game（游戏开发引擎）与 it-ai（AI 大模型与 Agent）。
   - 为 AI 路线增加“AI 工具与 Agent 驾驭路线”，并确保不删除、不改动 C:\Users\11154\.gemini\antigravity\scratch 原件与 courses/ 下任何现有课程。

3. 新增《AI Agent 与编程工具实战使用全套教程》（ai-agent-usage-guide，36 课 + 4 附录）：
   - 明确与隔壁《AI Agent 开发（72 课）》的分工（本课教驾驭工具，隔壁课教写 Agent 后端）。
   - 由浅入深覆盖：基础概念与终端环境 → 手动配置 API Key 与安全红线 → 身份规则文档与 /init → 提示词工程与上下文管理 → 七大主流工具逐一通关（CLI + 桌面端/IDE）→ 布置任务/沙箱权限/diff 验收/排障止损 → 子代理/并行/Teamwork/Skills/Hooks/MCP → 防注入、反依赖与职业化迁移。
   - 每课包含大白话解释、生活类比、实操步骤/示例、常见坑 ⚠️ 提示、1 个可执行小练习与 <details> 自测。
   - 内嵌 2 个 100% 离线、无外部 CDN 的互动工具：
     a) agent_arch_svg.html（普通对话 vs Agent vs 多子代理团队架构互动图）
     b) prompt_rule_builder.html（提示词模板生成器 + 7 工具配置/Key 命令速查生成器）

4. 同步升级导师身份与文档：
   - 更新 AGENTS.md、prompts/mentor_persona.md、index.html、README.md、DESIGN.md、PLAN.md。

5. 全链路验证后交付：
   - 构建课程 HTML/MD、重建 catalog.js 与 search-index.js、通过 node --check / py_compile / verify_hub.py。
   - 启动本地 UTF-8 服务做真实浏览器视觉检查（核对 AI/游戏分类分离、新课互动工具、深浅色与移动端/桌面端可读性）。
   - 检查 git status（无临时文件、无缓存、无密钥），创建清晰提交，并用简洁诚实的汇报总结结果。
```
