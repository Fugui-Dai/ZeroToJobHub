# AI Agent 与本地大模型深度对标计划（源自用户《Agent》有道云笔记）

> **来源笔记**：`【有道云笔记】Agent`（1 目录 · **12 篇笔记** · **158 张原图** · 约 `252,661` 字）  
> **创建日期**：2026-12-30  
> **文档性质**：第 **10 份**独立对标规划文档（保留前 9 份《1 Java基础》《1 C-C++》《3 Kotlin》《4 移动端》《5 前端》《6 Python》《7 Go》《9 Database》《10 版本控制》对标文档，**绝不覆盖**）  
> **归属主控任务**：[DEEPSEEK_TEXTBOOK_AUTOLOOP_MASTER_ORDER_2026-12-30.md](./DEEPSEEK_TEXTBOOK_AUTOLOOP_MASTER_ORDER_2026-12-30.md) 中的 **`【任务 T10｜AI Agent 与本地大模型 6 门标杆】`（Batch 0J）**

---

## 0. 安全与镜像红线（开工前必读）

### A. 严禁收录泄露凭据与不安全配置
- 原笔记包含多组个人真实凭据（GitHub PAT、Moonshot/DeepSeek/阿里云百炼 API Key、飞书 App ID/App Secret、第三方中转站 Token、本地 Dashboard Token 与系统密码）。**本仓库全部文档、教程代码、配置示例严禁出现任何真实密钥或个人密码**，统一使用 `os.environ.get("DEEPSEEK_API_KEY")` / `${GITHUB_PERSONAL_ACCESS_TOKEN}` / `YOUR_API_KEY_HERE` 等占位符。
- **严禁推广不受信任的第三方中转站或规避工具**：统一优先讲解官方直连 API（DeepSeek / 阿里云百炼 / Moonshot / Anthropic / OpenAI / Google / Ollama 本地）与企业合规代理（标准 `HTTP_PROXY` / `HTTPS_PROXY` 环境变量）。
- **严禁在教程中给新手示范高危开放策略**：包括 OpenClaw 飞书私聊设 `dmPolicy="open"`、GitHub Classic PAT 全部勾选、`hermes dashboard --host 0.0.0.0` 无鉴权裸奔、在沙箱中示范执行 `rm -rf /`、在用户家目录直接授予 CLI Agent 整盘写权限等。

### B. 严格保护 `scratch` 只读镜像（严禁修改！）
- **`ai-agent-course`**（72 课，`source_dir == "ai-agent-course"`）属于 **`17` 门 `scratch` 只读镜像**之一，**严禁任何修改！**
- 本任务 **`【任务 T10】`** 仅升级以下 **6 门原生 `hobby_book_builder.py` 课程**（均经 `data/courses.manifest.json` 实测确认 `source_dir == null`），并**100% 保活既有离线 `.webp` 内联图解**：

| 序号 | 课程 Slug | 现状课数 | 必保活资产（WebP / 多章结构） | 承接笔记模块 |
|---:|---|---:|---|---|
| 1 | `ai-agent-usage-guide` | 36 课（多章 `00_intro.md`..`07_appendices.md`） | 必须按 `course.json["chapters"]` 逐章升级 | 《1 OpenClaw》《2 Hermes Agent》《3 Claude Code》《4 CodeX（补全）》《5 Gemini（补全）》《6 Antigravity CLI》《DeepSeek Harness》 |
| 2 | `ai-coding-ide-cursor-claudecode-course` | 32 课 | **保活 3 张 WebP**：`01-repo-rules-agents-md-hierarchy.webp`、`02-large-repo-refactor-tdd-loop.webp`、`03-headless-cli-ci-pr-review.webp` | 《3 Claude Code》深度配置、`CLAUDE.md`/`settings.json`/`settings.local.json`/Skills/Plugins/MCP/IDE 集成/新项目启动套件 |
| 3 | `vibe-coding-course` | 22 课 | `chapters/book.md` | 《Vibecoding》全篇（Karpathy 理念、多 Agent 三模式、Plan-Act-Observe-Reflect、MECE、SDD = PRD + SPEC + 质量规范）+ 上线安全防线 |
| 4 | `local-llm-vllm-sglang-course` | 24 课 | `chapters/book.md` | 《WSL-Linux部署Ollama》《Win-DeepSeek部署》（CUDA、WSL2、Ollama 手动/systemd 部署、`OLLAMA_MODELS`、Distill 量化显存真相、Chatbox/Cherry Studio、Python Ollama/OpenAI 兼容调用） |
| 5 | `ai-app-architecture-llmops-gateway-course` | 32 课 | **保活 3 张 WebP**：`01-sse-streaming-generative-ui.webp`、`02-multi-model-gateway-cache-fallback.webp`、`03-llmops-trace-eval-guardrails.webp` | 《AI大模型》《LangChain》（Apifox/OpenAI SDK、DeepSeek & 阿里云百炼、SSE 流式与 `reasoning_content`、Streamlit 多会话管理、LangChain 0.3/1.0 LCEL + LangGraph 替代废弃 Chain） |
| 6 | `mcp-a2a-agent-evals-course` | 24 课 | `chapters/book.md` | 《2 Hermes Agent》MCP Stdio vs HTTP、Hooks 8 阶段生命周期审计、Docker 沙箱、Auxiliary 多模型路由、三层记忆与 Agent Harness 评测闭环 |

---

## 1. 原笔记 12 篇全景拆解与站内缺口诊断

| 编号 | 笔记名称 | 原图 | 字符数 | 核心精华（必须吸收） | 站内现状实测缺口 |
|---:|---|---:|---:|---|---|
| 01 | `DeepSeek Harness.note` | 0 | 512 | Harness 插件生态（`dshmarket`、`DSH-better-sidebar`、`dsh-context` 上下文与消费监控） | `ai-agent-usage-guide` 提及 Harness，但缺“上下文与费用监控 / 侧边栏工作台 / 评测 Harness”完整架构 |
| 02 | `2 Hermes Agent.note` | 61 | 86,261 | 自学习循环、WSL2 镜像代理 `.wslconfig`、QQ/微信/飞书多通道与配对审批、`SOUL.md`、工具集权限、`SKILL.md` 渐进披露、三层记忆（`MEMORY.md`/`USER.md`/SQLite FTS5 `state.db`）、MCP（Stdio/HTTP）、Cron、Web Dashboard、Auxiliary 8 类副驾路由、8 阶段 Hooks 审计、Docker 沙箱、Sub-Agent | 站内缺三层记忆字符预算、Auxiliary 8 路由表、8 阶段 Hook 审计、Docker 沙箱隔离实操图 |
| 03 | `6 Antigravity CLI.note` | 4 | 2,990 | Windows PowerShell `irm ... | iex` 安装、`agy --version`、`@` 文件引用、`!` 原生终端、`Ctrl+V` 贴图、`/model` `/effort` `/usage` `/permissions` `/resume` | `ai-coding-ide-cursor-claudecode-course` 中 `Antigravity` 与 `Gemini CLI` 出现次数为 `0`；笔记 Linux 安装留空需补全 |
| 04 | `1 OpenClaw.note` | 16 | 28,667 | 本地个人 AI 管家架构（Gateway `127.0.0.1:18789` + Token 鉴权 + 多 IM 渠道 + Skills + Hooks + Web UI）、`openclaw onboard --install-daemon`、`openclaw doctor --fix`、飞书 WebSocket 接入 | 全站 `OpenClaw` 出现次数为 **`0`**，需补入 `ai-agent-usage-guide` 形成与 Hermes Agent 的双框架对比 |
| 05 | `5 Gemini.note` | 0 | 231 | 原笔记为空壳占位 | 须补齐 **Gemini CLI** 安装、认证、配置与斜杠命令，纳入多 CLI Agent 横评 |
| 06 | `AI大模型.note` | 12 | 36,227 | LLM 基础、Apifox 调试 DeepSeek & Ollama、无状态多轮记忆解包、SSE 流式输出、Streamlit 完整实战（页面配置、侧边栏、多会话 JSON 持久化与增删切换） | 站内缺少“从 Apifox 裸调 JSON → OpenAI SDK → Streamlit 可运行聊天应用（含多会话）”的零基础渐进实战 |
| 07 | `WSL-Linux部署Ollama.note` | 12 | 14,751 | CUDA 简介、手动 `.tar.zst` 解压安装 Ollama、systemd 服务配置、PyCharm 远程连接 WSL2 Python 解释器、`ollama.Client`（`list`/`show`/`ps`/`chat`）、Streamlit 对接本地模型 | `local-llm-vllm-sglang-course` 中 `WSL` 仅出现 `1` 次，缺少离线手动包解压、systemd 排坑与 PyCharm-WSL 联调 |
| 08 | `Win-DeepSeek部署.note` | 29 | 17,916 | 指令模型 vs 推理模型类比、Mermaid/Xmind/PPT 结构化输出提示技巧、官方/第三方/本地 4 种访问对比、671B vs 蒸馏小模型、Windows Ollama + `OLLAMA_MODELS` 迁盘 + Chatbox/Cherry Studio | `local-llm-vllm-sglang-course` 中 `DeepSeek` 出现 `0` 次，缺 Windows `OLLAMA_MODELS` 改盘与量化显存速查表 |
| 09 | `Vibecoding.note` | 0 | 15,704 | Karpathy 氛围编程定义、适用与禁区、多 Agent 三模式（Leader-Worker / Pipeline / Peer-to-Peer）、Plan-Act-Observe-Reflect、MECE 分解、SDD（PRD 用户故事+Given/When/Then 验收 + SPEC + 质量规范 + `specs/` 目录） | `vibe-coding-course` 可直接吸收其 SDD 模板，并补齐生产上线 4 大安全防线 |
| 10 | `3 Claude Code.note` | 16 | 37,031 | 标准模式 vs 兼容模式（Kimi/GLM/DeepSeek Anthropic 兼容端点）、全量斜杠命令、Shift+Tab 四模式（Ask/Auto/Plan/YOLO）、配置优先级、Karpathy `CLAUDE.md` 规则、`SKILL.md`/Plugin/MCP、VS Code `/ide`、新项目三件套（`CLAUDE.md` + `settings.json` + `.gitignore`） | 需把原笔记中的 10 处实战致命拼写/配置坑转化为“反面避坑红框” |
| 11 | `4 CodeX.note` | 0 | 248 | 原笔记为空壳占位 | 须补齐 **OpenAI Codex CLI** 安装、`AGENTS.md`、沙箱审批策略与多 CLI 横评 |
| 12 | `LangChain.note` | 8 | 12,123 | LangChain 模块化组件图、云端架构替换本地 Ollama、阿里云百炼 OpenAI 兼容接口（`dashscope.aliyuncs.com/compatible-mode/v1`）、`reasoning_content` 流式输出、OpenAI SDK 统一调本地 Ollama（`localhost:11434/v1`） | 全站 `LangChain`/`LCEL` 在目标 AI 课中出现 `0` 次；必须把旧 `ConversationChain` 升级为 **LangChain 0.3/1.0 LCEL + LangGraph** |

---

## 2. 40 处硬核技术纠偏清单（施工必须逐条落地！）

### 模块一：OpenClaw 纠偏（5 处）
1. **卸载验证命令拼写错**：笔记写 `openclaw-cn --version` → 纠偏为 `openclaw --version`。
2. **高危安全红线——飞书私聊禁设 `Open`**：笔记中将飞书 DM 策略选为 `Open (public inbound DMs)`，会导致任意外部/组织成员直接私聊操纵本机高权限 Agent！必须明确默认 `pairing`（配对审批）或 `allowlist`，多用户场景必须配置 `session.dmScope = "per-channel-peer"` 隔离上下文。
3. **飞书权限最小化原则**：笔记盲目同时勾选全部应用身份权限与用户身份权限 → 纠偏为按需最小授权（如 `im:message`、`im:chat`、`contact:user.base:readonly`）。
4. **重复启动网关端口冲突**：守护进程已占用 `18789` 时再运行 `openclaw gateway` 会报 `Port 18789 is already in use` → 改配置后应执行 `openclaw gateway restart`（或先 `openclaw gateway stop`）。
5. **非内置插件自动加载告警**：日志已提示 `plugins.allow is empty` 及 `duplicate plugin id: feishu` → 讲清需在 `openclaw.json` 中显式配置 `plugins.allow` 白名单并清理重复插件目录，防止恶意插件窃取环境变量。

### 模块二：Hermes Agent 纠偏（7 处）
6. **`.wslconfig` 配置节演进与拼写错**：Windows 11 新版 WSL2 中 `networkingMode=mirrored`、`dnsTunneling=true`、`firewall=true`、`autoProxy=true` 已移入 `[wsl2]` 节（`autoMemoryReclaim=gradual` 位于 `[experimental]`）；修正正文多处 `wls` → `wsl`、`fmpeg` → `ffmpeg`。
7. **`SKILL.md` 正文误用 `#` 当注释**：YAML Frontmatter 结束线 `---` 之后的 Markdown 正文里，`# 触发条件说明` 会被渲染成 **H1 一级标题** 而非注释！Markdown 注释必须用 `<!-- ... -->`，仅代码块内 `#` 为注释。
8. **WSL 路径反斜杠误写**：`home\fugui\.hermes\skills\creative` → 纠偏为 Linux 路径 `~/.hermes/skills/creative/shenzhen-weather/SKILL.md`。
9. **GitHub Classic PAT 全部勾选极高危**：配置 GitHub MCP 严禁使用勾选全权限的 Classic PAT 且严禁明文写入 `~/.hermes/config.yaml` → 改为 **Fine-grained PAT（仅授指定仓库最小权限）+ 环境变量注入**。
10. **Web 仪表板监听 `0.0.0.0` 无鉴权风险**：`hermes dashboard --host 0.0.0.0` 会将可管理 API Key 的面板暴露到整个局域网 → 默认严守 `127.0.0.1:9119`，远程管理须经 SSH 端口转发或 Tailscale/鉴权反代。
11. **Docker 沙箱验证严禁示范 `rm -rf /`**：即便是容器演示，一旦挂载宿主机卷或切错终端都会酿成灾难 → 改为无害验证命令（`uname -a`、`touch /tmp/sandbox_probe` 后在宿主机核对文件不存在）。
12. **反检测浏览器 Camofox 合规边界 + 官方 API 优先**：浏览器自动化必须明确遵守 `robots.txt`、站点条款与法律法规，严禁绕过鉴权/验证码；调用模型优先官方 API 或企业可信网关，慎用来路不明的第三方中转站。

### 模块三：Claude Code 纠偏（10 处 — 高频真坑！）
13. **致命代理环境变量拼写错**：`set https_pnoxy=http://127.0.0.1:7890`（`pnoxy` → `proxy`！）会导致 HTTPS 流量完全不走代理；并改为中立标准的企业代理环境变量教学（不推广已归档停更的 Clash for Windows）。
14. **致命全局规则文件名拼写错**：`C:\Users\<user>\.claude\CALUDE.md`（`CALUDE` → `CLAUDE`！）会导致规则文件永远不被加载；必须为 `~/.claude/CLAUDE.md`。
15. **全局 `settings.json` 路径错写**：笔记写成 `.claude\.claude.json` → 纠偏：`~/.claude.json` 是用户状态文件，全局配置是 `~/.claude/settings.json`。
16. **`hasCompletedOnboarding` 数据类型错**：`"hasCompletedOnboarding": "true"`（字符串）→ 纠偏为 JSON 布尔值 `true`。
17. **`settings.json` 含 `//` 注释非法 JSON**：标准 JSON 不允许 `//` 注释，复制即报错 → 教程代码区必须给 100% 合法 JSON，字段说明移至下方表格。
18. **`permissions.allow` 工具名大小写错**：`"write"` / `"write(src/**)"` → Claude Code 工具名为严格 PascalCase，必须写 `"Write"` / `"Write(src/**)"`，否则白名单静默失效！
19. **`SKILL.md` Frontmatter YAML 语法错**：`name:skill的名字`（缺空格）与 `description：技能的描述`（**中文全角冒号 `：`**）会导致 YAML 解析直接失败 → 必须半角冒号加空格 `name: my-skill` / `description: ...`。
20. **斜杠命令与术语拼写错**：`/confg` → `/config`、`rename 对话名字` → `/rename 对话名字`、`Node.is 18+` → `Node.js 18+`（推荐 LTS 20/22+ 或原生安装器）、`intelli]` → `IntelliJ IDEA`、`自从触发` → `自动触发`、`执传 /init` → `执行 /init`。
21. **`/resume` 语义误解**：笔记称“不会修改，只是查看” → 纠偏：`/resume` 会恢复并继续该历史会话，后续消息会继续追加写入。
22. **密钥隔离与 YOLO 模式红线**：项目级 `.claude/settings.json` 会提交 Git 共享，个人 `ANTHROPIC_AUTH_TOKEN` 严禁写入该文件，必须放入系统环境变量或 `.gitignore` 忽略的 `.claude/settings.local.json`；`--dangerously-skip-permissions` 仅限容器/沙箱环境。

### 模块四：多 CLI Agent（Codex / Gemini CLI / Antigravity CLI / DeepSeek Harness）补齐（2 处）
23. **补齐空白占位节点**：填平笔记中空白的《4 CodeX》《5 Gemini》与简略的《DeepSeek Harness》，构建 **OpenClaw / Hermes Agent / Claude Code / Codex CLI / Gemini CLI / Antigravity CLI (`agy`) / DeepSeek Harness** 七工具全景选型表（形态、配置目录、规则文件、MCP/Skills/Hooks、沙箱机制）。
24. **Antigravity CLI 工作区安全边界**：补齐 Linux/macOS 安装命令，并强调启动 `agy` 时应先 `cd` 进入具体项目目录，切勿直接在 `C:\Users\<用户名>` 或 `/` 根目录授予整盘读写信任。

### 模块五：AI 大模型 API 与 Streamlit 实战纠偏（6 处）
25. **模型名时效性与官方基线**：笔记中硬编码 `deepseek-v4-pro` + `reasoning_effort` + `extra_body.thinking` → 明确标注 DeepSeek 官方标准模型名（`deepseek-chat` / `deepseek-reasoner`）及参数演进规则，提示以官方 API 文档最新模型列表为准。
26. **流式思维链 `reasoning_content` 与空 `choices` 防崩溃**：开启思考模式时，流式 chunk 会先输出 `delta.reasoning_content` 再输出 `delta.content`；且末尾统计帧可能出现 `chunk.choices == []`，必须先判 `if not chunk.choices: continue` 防止 `IndexError`。
27. **多处拼写与标识符错**：Apifox 中 `stream: ture` → `true`；`AT助理` → `AI助理`；`AI只能伴侣` → `AI智能伴侣`；`Stremlit` → `Streamlit`；`nake_name` → `nick_name`；`选软` → `渲染`。
28. **注释与排序方向相反**：`session_list.sort(reverse=True) # 升序` → **`reverse=True` 是降序**（最新时间排最前）。
29. **Streamlit API 版本兼容与流式不闪烁写法**：标注 `st.button(..., width="stretch")` 为 Streamlit 1.49+ 新语法（旧版用 `use_container_width=True`）；流式输出优先使用 `st.chat_message("assistant").write_stream(gen)` 或在 `with st.chat_message("assistant"):` 内刷新单个 `st.empty()`，避免整块气泡高频闪烁。
30. **无界上下文爆 Token + `%s` 格式化崩溃隐患**：`*st.session_state.message` 无截断发送终将触发上下文超限与高额费用 → 补充滑动窗口截断/摘要压缩；`system_prompt % (a, b)` 遇用户输入含 `%` 会抛 `TypeError`，改用 `str.format` 或 f-string。

### 模块六：WSL2 / Linux 部署 Ollama 纠偏（4 处 — 含直接报错 Bug！）
31. **致命 `SyntaxError`**：笔记两处写出 `st.chat_message("message").append("role":"user", "content":prompt)` → 既调错了对象又漏了字典大括号，必须修正为 `st.session_state["message"].append({"role": "user", "content": prompt})`！
32. **致命 `TypeError` + `IndentationError` + 伪记忆**：`client.chat(modle="deepseek-r1:1.5b", message=[...])` 参数名全错（应为 `model=`、`messages=`），下方缩进多 1 格直接报 `IndentationError`，且未传入完整历史 `st.session_state["message"]` 导致没有多轮记忆。
33. **Systemd `Environment="PATH=$PATH"` 无效 + WSL2 systemd 与 PEP 668**：systemd 单元文件不展开 `$PATH` 变量，须写明确路径；WSL2 使用 `systemctl` 须先在 `/etc/wsl.conf` 启用 `[boot]\nsystemd=true`；Ubuntu 24.04 内置 Python 3.12（非 3.8），直接全局 `pip install` 会触发 PEP 668 保护，推荐用 `uv` 或 `python3 -m venv`。
34. **命令拼写与大小写规范**：`clent.list()` → `client.list()`，`olama`/`olma` → `ollama`，模型标签统一小写 `deepseek-r1:1.5b`。

### 模块七：Windows 部署 DeepSeek 与量化科普纠偏（3 处）
35. **显存估算严重失真 + 满血版 vs 蒸馏版架构科普**：`deepseek-r1:1.5b`（Q4 约 1.1 GB）仅需 **2–4 GB 显存（甚至纯 CPU 8 GB 内存）** 即可运行，绝非“需要 10G 显存”（10–12 GB 显存可跑 7B/8B/14B 量化版！）；明确 **DeepSeek-R1 满血版是 671B MoE（每 Token 激活 37B）** 而非 660B；6 个蒸馏小模型是基于 Qwen2.5/Llama3 稠密基座蒸馏而来；`Bilion` → `Billion`。
36. **URL 拼写错 + 价格时效性与 Token 换算纠偏**：`百度干帆` / `.../gianfan/...` → `百度千帆` / `qianfan`；严禁将历史单价写死为永久事实（提示查官网 Pricing）；并纠偏“100 万 tokens = 50–70 万字”：按 DeepSeek 官方约 `1 中文字符 ≈ 0.6 token` 计算，100 万 tokens 约对应 **150–170 万中文字符**（英文约 75 万词）。
37. **Mermaid / Markdown 代码块语言标签误标 `java`**：流程图/甘特图/思维导图代码块应标注 `mermaid` / `markdown`，而非 `java`。

### 模块八：Vibe Coding 深化（1 处）
38. **从 Vibe Coding 到安全可上线的 4 条硬防线**：在完整吸收原笔记 SDD（PRD + Given/When/Then + SPEC + `specs/`）与多 Agent 三模式的基础上，补强：① AI 常见隐蔽漏洞清单（SQL 注入、IDOR 越权、硬编码密钥、幻觉依赖包 Slopsquatting）；② Git 小步存档与随时回滚；③ 自动化 Lint / TypeCheck / 单测验收；④ 原型探索期 vs 生产核心系统的切换边界。

### 模块九：LangChain 纠偏与现代升级（4 处 — 含语法错与废弃 API！）
39. **多处直接无法运行的语法/SDK 错误**：
    - `form langchain_utll import get_response` → `from langchain_util import get_response`；
    - `{"role":"system","content","You are a helpful assistant."}` 冒号写成逗号直接报 `SyntaxError`；
    - `OpenAI(base_url="http://localhost:11434/v1")` 漏传 `api_key="ollama"`，未设 `OPENAI_API_KEY` 时新版 SDK 直接抛 `OpenAIError`；
    - `for chunk in completion:` 多前导空格报 `IndentationError`。
40. **LangChain 0.3 / 1.0 现代化升级（淘汰已废弃 Chain）**：
    - 原笔记的 `ConversationChain`、`ConversationBufferMemory`、`langchain_community.llms.Tongyi` 均属 **LangChain 0.1/0.2 已废弃 API**（0.3 报废弃警告、1.0+ 已移除至 `langchain-classic`）；
    - 统一升级为现代写法：**`ChatOpenAI`（对接百炼 OpenAI 兼容端点）或 `ChatTongyi` + LCEL 管道（`prompt | model | StrOutputParser()`）+ `RunnableWithMessageHistory` 或 `LangGraph`（`MemorySaver` Checkpointer）**；
    - 同步纠偏 `DASHSCOPE_API _KEY`（去掉中间非法空格）、百炼流式 `end=" "` 改成 `end=""`（否则中文每 token 被空格切碎）及 `if chunk.choices:` 判空。

---

## 3. 六门标杆课专属结构框图要求（禁止空壳模板，每门 ≥ 6–10 张！）

1. **`ai-agent-usage-guide`（≥ 10 张框图）**：
   - 七大 CLI/个人 Agent 定位象限图（OpenClaw / Hermes / Claude Code / Codex / Gemini CLI / Antigravity / DeepSeek Harness）；
   - OpenClaw 本地 Gateway（`127.0.0.1:18789`）↔ 飞书/IM WebSocket ↔ 配对审批流图；
   - Hermes Agent 闭环自进化图（对话 → `SOUL.md` + `MEMORY.md`/`USER.md` → 工具集/MCP → 15 轮自动 Skill Review 沉淀）；
   - Hermes Auxiliary 8 类副驾模型路由省钱图；
   - WSL2 镜像网络 `.wslconfig` 解决代理链路图；
   - Claude Code 四模式切换（Ask / Auto / Plan / YOLO）与安全权限围栏图。
2. **`ai-coding-ide-cursor-claudecode-course`（≥ 8 张框图 + 保活 3 张 WebP）**：
   - 配置优先级覆盖链（`settings.local.json` > 项目 `settings.json` > 全局 `~/.claude/settings.json`）；
   - `CLAUDE.md` 三层作用域继承树（全局 / 仓库根 / 模块子目录）；
   - Skill / Plugin / MCP / Hooks 四大扩展机制关系图；
   - Git 存档护栏开发循环（Commit → AI 改动 → 校验 → 通过再提交 / 失败 `git checkout` 回滚）。
3. **`vibe-coding-course`（≥ 6 张框图）**：
   - 多 Agent 三大协作架构图（Leader-Worker / Pipeline / Peer-to-Peer）；
   - Plan → Act → Observe → Reflect 闭环图；
   - SDD 规范驱动开发流水线（模糊想法 → `PRD.md` → `SPEC.md` → `specs/` 上下文喂入 → 验收上线）；
   - MECE 需求拆解树 + 4 大生产安全防线检查图。
4. **`local-llm-vllm-sglang-course`（≥ 8 张框图）**：
   - 满血 671B MoE（激活 37B）vs 蒸馏小模型（1.5B/7B/14B/32B）显存与算力对照图；
   - WSL2 + CUDA + Ollama systemd 服务架构图；
   - Ollama 模型存储迁移（`OLLAMA_MODELS`）与 OpenAI 兼容 API（`:11434/v1`）多端接入图（Chatbox / Cherry Studio / Python SDK / Streamlit）；
   - 本地开发（Ollama）vs 生产高并发（vLLM / SGLang）吞吐与显存选型决策树。
5. **`ai-app-architecture-llmops-gateway-course`（≥ 8 张框图 + 保活 3 张 WebP）**：
   - LLM 无状态本质与 `messages` 历史解包 + 滑动窗口截断图；
   - SSE 流式输出双通道状态机（`reasoning_content` 思考流 → `content` 答案流 → `usage` 尾帧）；
   - Streamlit 单脚本重载循环与 `st.session_state` + `sessions/*.json` 多会话状态图；
   - LangChain 旧架构（`ConversationChain` 废弃）vs 现代架构（LCEL + LangGraph Checkpointer）演进对比图；
   - 统一 OpenAI SDK 通过 `base_url` 零代码切换 DeepSeek / 阿里云百炼 / 本地 Ollama 网关图。
6. **`mcp-a2a-agent-evals-course`（≥ 6 张框图）**：
   - MCP 双传输协议对比图（本地 Stdio 子进程 vs 远程 Streamable HTTP + Bearer 鉴权）；
   - Agent 8 阶段生命周期 Hooks 拦截与审计日志流图；
   - 三层记忆架构图（System Prompt 冻结快照 `MEMORY.md`/`USER.md` → 外挂向量/图记忆 → SQLite FTS5 `state.db` 兜底）；
   - Docker 沙箱与多 Profile 权限隔离架构图。

---

## 4. PM 终审针对 `【任务 T10】` 的必查验收点

1. **`ai-agent-course` 只读镜像 0 字节改动**；
2. **`ai-coding-ide-cursor-claudecode-course`（3 张 WebP）与 `ai-app-architecture-llmops-gateway-course`（3 张 WebP）内联图解 100% 守恒**；
3. **`ai-agent-usage-guide` 多章（`00_intro.md`..`07_appendices.md`）按 `course.json["chapters"]` 完整升级**，绝不误建孤立 `book.md`；
4. **全仓 0 处真实个人 API Key / GitHub PAT / 飞书 Secret / 密码**，0 处外部 CDN `<script>`，0 处第 2.5 节黑名单套话；
5. **上述 40 处纠偏全部落实**（重点抽检：`https_proxy`、`CLAUDE.md`、`"Write"`、合法纯 JSON、`st.session_state["message"].append({...})`、`model=`/`messages=`、`api_key="ollama"`、LangChain LCEL/LangGraph 替代 `ConversationChain`、1.5B 显存 2–4GB 纠偏、`dmPolicy="pairing"` 安全红线）。
