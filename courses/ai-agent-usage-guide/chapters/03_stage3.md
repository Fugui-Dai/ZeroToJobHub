## 阶段三：七大主流 AI Agent 工具逐一通关（CLI + 桌面端）

> **阅读提醒**：不需要把 7 款全装一遍！先精读你主力用的 **1～2 款**，其余当成地图速览即可。软件更新很快，凡涉及最新价格、安装包名、界面入口与模型列表，请以对应**官方最新文档为准**。

### 第 13 课 Claude Code 全通关（CLI + 桌面端 + IDE 扩展）`【核心必学】`

**定位一句话**：Anthropic 官方的工程化 Coding Agent 标杆，终端 CLI 极其成熟，同时提供桌面端应用与 VS Code / JetBrains 扩展，适合重度代码改造、自动化与严谨审查。

**1. 安装与手动配 Key（Windows PowerShell）：**
```powershell
# 方法 A：WinGet 安装（注意 WinGet 不会自动更新，后续用 winget upgrade Anthropic.ClaudeCode）
winget install Anthropic.ClaudeCode

# 重启终端后验证
claude --version

# 认证二选一：
# ① 直接启动 claude 按浏览器提示登录 Anthropic 订阅账号
# ② 手动用 API Key（按量计费）：
$env:ANTHROPIC_API_KEY="<YOUR_KEY>"
# 永久写入用户环境变量（需重开终端生效）：
# [System.Environment]::SetEnvironmentVariable("ANTHROPIC_API_KEY", "<YOUR_KEY>", "User")
```
*(注：官方也提供原生 PowerShell 安装脚本，详见 Claude Code 官方安装文档，支持更方便的自动更新。)*

**2. 身份/规则文档与 `/init`：**
- **层级顺序**：企业策略 → 全局 `~/.claude/CLAUDE.md` → 项目 `./CLAUDE.md` → 本地个人覆盖 `./CLAUDE.local.md`（后者记得放 `.gitignore`）。
- 进入项目根目录执行 `claude`，再输入 **`/init`**，即可扫描仓库生成 `CLAUDE.md` 草稿。设置环境变量 `CLAUDE_CODE_NEW_INIT=1` 可启用交互式初始化向导（以官方文档为准）。

**3. 进阶三件套（先记住名字，阶段五展开）：**
- **Subagents（子代理）**：定义在 `.claude/agents/` 或通过 `--agents` 传入，各自拥有独立上下文窗口。
- **Hooks（钩子）**：在 `SessionStart`、`UserPromptSubmit`、`PreToolUse`、`PostToolUse`、`Stop` 等生命周期自动跑脚本（拦截危险操作、自动格式化）。
- **MCP**：通过项目 `.mcp.json` 或全局配置接入外部数据库/文档/工具。

> ⚠️ **常见坑**：`CLAUDE.md` 是自然语言指导，**不是硬性防火墙**！真正不能违背的安全底线（例如禁止某条删除命令），要配合权限审批（`allow` / `ask` / `deny`）与 `PreToolUse` Hook 一起锁死。

**5 分钟小练习**：写下 Claude Code 的项目级规则文件、本地个人覆盖文件和 MCP 配置文件分别叫什么名字。

<details>
<summary>自测题：如果团队共享了一份 <code>CLAUDE.md</code>，但你自己只想加一条“平时回答尽量简短”，应该放哪？</summary>
放在项目根目录的 <code>CLAUDE.local.md</code>（加入 <code>.gitignore</code>）或个人全局的 <code>~/.claude/CLAUDE.md</code>，不要污染团队共享文件。
</details>

---

### 第 14 课 OpenAI Codex 全通关（CLI + 桌面端）`【核心必学】`

**定位一句话**：OpenAI 官方终端编程 Agent，与桌面端应用共享统一配置体系，主打沙箱安全、清晰的代码审查（`/review`）和简洁的 `AGENTS.md` + `config.toml` 配置哲学。

**1. 安装与手动配 Key（Windows PowerShell）：**
```powershell
# 确保已装 Node.js LTS
node -v
npm install -g @openai/codex
codex --version

# 认证方式：直接启动按账号登录，或手动设置 OPENAI_API_KEY
$env:OPENAI_API_KEY="<YOUR_KEY>"

# 启动交互界面
cd C:\path\to\your\project
codex

# 也可以不进交互界面的单次提问
codex "请只读分析当前目录结构，说明如何运行测试"
```

**2. 身份/规则文档与 `/init`：**
- **全局**：`~/.codex/AGENTS.md`
- **项目**：`./AGENTS.md`（提交到 Git）
- 在交互界面里执行 **`/init`**，自动分析项目并生成 `AGENTS.md` 初稿。
- **高频斜杠命令**：`/status`（看当前配置与模型）、`/permissions`（调整允许执行的命令范围）、`/model`（切换模型/推理强度）、`/review`（审查未提交改动）。

**3. 核心配置文件 `~/.codex/config.toml`：**
```toml
# 示例：具体模型名请按你账号实际可用列表替换，以官方最新文档为准
reasoning_effort = "medium"

# 如果仓库原来用别的说明文件名，可以设 fallback 兼容
project_doc_fallback_filenames = ["AGENTS.md", "TEAM_GUIDE.md"]

# 示例：接入一个 MCP 工具
[mcp_servers.sqlite]
command = "uvx"
args = ["mcp-server-sqlite", "--db-path", "./data.db"]
```

> ⚠️ **常见坑**：很多人把 `config.toml` 的缩进或引号写错（TOML 对字符串引号、数组括号很严格），导致 Codex 启动报错。改完 TOML 先检查括号成对、引号闭合，且**不要把真 API Key 硬编码进 `config.toml` 再到处复制**！

**5 分钟小练习**：对比 Claude Code 和 Codex CLI，在纸上画出两者的“规则文件名 / 初始化命令 / 配置文件 / 代码审查命令”对照表。

<details>
<summary>自测题：如果一个老项目已经有了 <code>TEAM_GUIDE.md</code> 而没有 <code>AGENTS.md</code>，Codex 怎么兼容读取？</summary>
在 <code>~/.codex/config.toml</code> 中配置 <code>project_doc_fallback_filenames = ["TEAM_GUIDE.md", "AGENTS.md"]</code>。
</details>

---

### 第 15 课 Google Antigravity 全通关（App + `agy` CLI + IDE + SDK）`【核心必学】`

**定位一句话**：AI 原生的全能开发平台，同时提供 **桌面端 App**（多会话并行 + 子代理/任务/产物侧栏）、**轻量终端 CLI（`agy`）**、**独立 IDE 及主流编辑器扩展**（VS Code/JetBrains 等）以及 **Python SDK**。

**1. 启动与认证（账户登录 vs 手动配置 BYOK Key）：**
- **常规登录**：在 App 或运行 `agy` 后按提示选择 Google 个人/Workspace 账号、企业 SSO 或 Google Cloud Pay As You Go。
- **手动配置 API Key（BYOK）**：
  1. 前往 Google AI Studio (`https://aistudio.google.com/`) 生成 Gemini API Key；
  2. 打开桌面端 App → **Settings → Models & Usage（或 Settings → Models → API Keys）**，粘贴你的 Key；
  3. **必须彻底退出并重启 App**，路由与模型列表才会在启动时重新加载！
  4. **本地存储位置**：Windows / macOS 保存在系统安全凭证库 `antigravity.byok`；Linux 保存在仅本人可读的 `~/.config/antigravity/byok-secrets.json`。
  5. ⚠️ **计费红线**：填了 BYOK 后，**自定义 Key 永远优先于默认套餐额度**，所有输入、输出与思考 Token 直接走 API 计费，且余额耗尽时不会自动回退套餐额度！

**2. 模型家族怎么选（按官网最新权益为准）：**
- **Hydrogen**：轻量快速，全套餐通用，适合简单检索、小改与高速执行；
- **Carbon / Neon**：高阶推理与复杂工程模型（含 Low/Medium/High/Extra 思考级别，通常面向付费方案或 BYOK）；
- **Orchestrator**：规划模型（如 Neon/Carbon）+ 快速执行模型（如 Hydrogen）组合协同。

**3. 身份/规则文档与加载优先级：**
- **规则位置**：项目目录 `AGENTS.md`、`GEMINI.md`、`.agents/rules/*.md`（向上逐层查找到 Git 根目录并自动去重），以及全局 `~/.gemini/config/`。
- **体量限制**：单规则文件上限 **24 KB**；常驻规则共享 **20,000 Token** 预算（超出会被降级为路径指针按需读取）。
- **CLI 配置文件**：`~/.gemini/antigravity-cli/settings.json`。
- **完整自定义体系**：Skills（`.agents/skills/<name>/SKILL.md` 按需加载）、Plugins、Hooks（`hooks.json`）、MCP（`mcp_config.json`）。

**4. 核心斜杠命令速查：**
- `/init`：初始化项目结构/规则上下文；
- `/plan`：只调研写方案，等你确认后再动代码；
- `/compact`：压缩长对话上下文、释放 Token；
- `/learn`：把刚才纠正过的坑沉淀成可复用规则/Skill；
- `/teamwork`：大工程多代理协作流水线（可用性取决于方案）；
- `/usage`（CLI 查看额度） / `/help`（看全部可用命令） / `/exit`（或连按两次 `Ctrl+D` 退出 CLI）。

> ⚠️ **新手高频误区**：Antigravity 的 App 右上角/设置里有 **工具执行策略**（`always-proceed` / `request-review` / `strict` / `proceed-in-sandbox`）与 **非工作区文件访问策略**。刚上手建议保持需要审阅或沙箱模式，**绝不要一上来把所有权限全改成无脑放行**！

**5 分钟小练习**：检查本项目的 `AGENTS.md` 大小是否远低于 24 KB，并确认你已分清“个人套餐 `/usage` 额度”与“手动 BYOK Key 账单”的区别。

<details>
<summary>自测题：在 Antigravity 桌面端填入 Gemini API Key 后，为什么有时看不到变化或没走新 Key？</summary>
因为 API Key 路由与模型锁在启动时初始化，保存后必须<strong>彻底退出并重启桌面端应用</strong>。
</details>

---

### 第 16 课 Cursor 全通关（IDE + CLI + Background Agent）`【核心必学】`

**定位一句话**：把 AI 深度长进 VS Code 手感里的主力 IDE，Tab 补全、多文件编辑、内联修改、CLI 与后台代理一体化，最适合“喜欢亲眼看着代码边写边改”的开发者。

**1. 规则文档升级：从 `.cursorrules` 到 `.cursor/rules/*.mdc`**
旧版根目录单个 `.cursorrules` 文件已被结构化目录 `.cursor/rules/*.mdc` 取代。每个 `.mdc` 文件头部带一段 YAML 元数据，控制**什么时候把这条规则喂给 AI**：

```markdown
---
description: 接口层必须做参数校验
globs: "src/api/**/*.ts"
alwaysApply: false
---
# API 规范
- 每个接口必须用校验库验证请求体，禁止手写裸 if 糊弄。
- 错误响应保持统一 JSON 结构。
```

**4 种触发模式（省 Token 神器！）：**
1. **Always Apply**（`alwaysApply: true`）：每次对话必带，只放最核心的 3～5 条全局铁律；
2. **Apply Intelligently**：由 AI 根据 `description` 判断当前任务是否需要读取；
3. **Apply to Specific Files**：按 `globs` 文件通配符自动生效（如只改 `src/api/**` 时加载）；
4. **Apply Manually**：需要时你在输入框手动 `@rule-name` 召唤。

**2. 子代理与后台代理（Background Agents）：**
- **`.cursor/agents/`**：把独立且喧闹的任务（如全库搜索、跑大测试套、只读审计）拆给隔离上下文的子代理，只把精炼结论带回主对话；
- **CLI 与后台执行**：耗时较长的多文件重构或排障可挂到后台异步跑，主窗口继续干别的，避免打断思路。

> ⚠️ **常见坑**：把 10 个 `.mdc` 全勾选成 `Always Apply`！这会让每次提问都背着沉重的包袱。正确做法：**全局只留 1～2 份极短 Always Apply，其余全用 `globs` 或 `description` 按需触发！**

**5 分钟小练习**：写一段 `.cursor/rules/offline-web.mdc` 示例，让它“仅在编辑 `**/*.html` 文件时自动提醒禁止引入外部 CDN”。

<details>
<summary>自测题：相比老旧的单文件 <code>.cursorrules</code>，<code>.cursor/rules/*.mdc</code> 最大的工程优势是什么？</summary>
可以按主题拆分规则，并通过 <code>alwaysApply</code> / <code>description</code> / <code>globs</code> / 手动 <code>@</code> 四种模式按需加载，显著减少 Token 浪费和无关规则干扰。
</details>

---

### 第 17 课 DeepSeek Harness（`dsh` CLI + Web UI）入门`【进阶精通】`

**定位一句话**：DeepSeek AI 开源的、**“一切皆插件”的模型无关 Agent 框架与编码工作台**（命令行工具叫 `dsh`），基于 Cordis 插件架构，既能配 DeepSeek 模型，也能接其他厂商或本地 OpenAI 兼容端点。

**1. 两种最快上手方式：**
```powershell
# 方式 A：免克隆源码，直接用 npx 一键启动本地 Web UI（需先装 Node.js）
npx @deepseek-ai/dsh web
# 默认监听 http://127.0.0.1:3080（以仓库最新 README 为准）

# 方式 B：想自己改插件 / 二次开发时克隆源码
git clone https://github.com/deepseek-ai/deepseek-harness.git
cd deepseek-harness
pnpm install
pnpm run build
pnpm dsh web
```

**2. 核心使用心法：**
- **手动配置 Key**：打开本地 `http://127.0.0.1:3080` 设置界面，填入你的 DeepSeek API Key 或兼容端点 Key；界面通常直接展示 Prompt 追踪、Token 统计与**缓存命中率**（对控账单特别友好！）。
- **“一切皆插件”的意义**：工具、模型适配器、UI、权限策略、Skill 循环都可以像乐高积木一样替换。如果你是 JS/TS 开发者，还能用 TypeScript 自己注册自定义插件。
- **跨工具互操作**：可结合 MCP 服务器与 Agent Client Protocol（ACP）联动其他开发工具。

> ⚠️ **防踩坑**：启动本地 Web UI 后请保持绑定在 `127.0.0.1`（仅本机访问），**千万不要随便对外网暴露未加鉴权的本地 Agent 端口**，否则别人可能借你的浏览器面板跑命令、烧你的 API Key！

**5 分钟小练习**：解释“模型无关（Model-Agnostic）”是什么意思——它为什么对你长期不被一家厂商绑死很重要？

<details>
<summary>自测题：在 DeepSeek Harness 界面里盯着“缓存命中（Cache Hit）”指标看有什么实际好处？</summary>
命中上下文缓存时，重复读取的前缀 Token 计费通常会显著降低、响应更快；如果命中率很低，说明你可能频繁改写系统规则开头或不断乱序塞大段内容，可以优化提问顺序省钱。
</details>

---

### 第 18 课 Hermes Agent（NousResearch CLI + Gateway）入门`【进阶精通】`

**定位一句话**：Nous Research 开源（MIT 协议）的**常驻自进化 CLI Agent**，最大亮点是**跨会话持久记忆 + 把成功流程沉淀成 Skill + 多平台消息网关**（能接到 Telegram / Discord / Slack / WhatsApp 等）。

**1. 安装与初始化：**
> ⚠️ **Windows 用户注意**：官方一键安装脚本面向 **Linux / macOS / WSL2**。如果你是 Windows，建议先在 **WSL2（Ubuntu）** 终端里运行：
```bash
# 1. 官方脚本安装（自动准备 Python / uv 等依赖，无需 sudo）
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash

# 2. 交互式向导配置模型后端与 API Key（支持 Nous Portal / OpenRouter / 本地 Ollama 等）
hermes setup

# 3. 以后想换模型
hermes model

# 4. 启动交互 CLI
hermes

# 5. （可选）接入 Telegram / Discord 等消息网关
hermes gateway setup
hermes gateway
```

**2. 长期记忆与学习闭环：**
- 通过 **`MEMORY.md`** 和 **`USER.md`** 记住你的偏好和长期背景；
- 当某套工作流跑通后，它可以把经验沉淀成可复用 Skill，越用越顺手；
- 可接本地 `Ollama` / `llama.cpp` 模型实现高隐私离线实验（前提是电脑显存/内存够用）。

> ⚠️ **安全红线**：如果把 `hermes gateway` 接到 Telegram/Discord，务必只放行**你自己的白名单账号 ID**！绝不要把能跑本地终端命令的 Agent 放进陌生人大群并开放所有人调用！

**5 分钟小练习**：对比“每次从零开的临时编程会话（如普通单次任务）”和“带 `MEMORY.md` 的常驻个人助手（如 Hermes）”，分别列出 1 个最适合的场景和 1 个隐私注意点。

<details>
<summary>自测题：在给任何开源一键安装脚本执行 <code>curl ... | bash</code> 之前，最稳妥的安全习惯是什么？</summary>
先确认 URL 确实来自<strong>官方仓库</strong>（如核对 GitHub 主页），最好先下载脚本看一眼内容再执行，绝不盲跑来源不明的网帖命令。
</details>

---

### 第 19 课 Grok Build（CLI + 桌面端）与其他主流工具地图`【看方向选学】`

**1. Grok Build（xAI 生态：桌面端 + `grok` CLI）**
- **获取 API Key**：登录官方 `https://console.x.ai/` → 进入 **API Keys** → 点击创建并立即复制（**通常只显示一次**），按需查看 Billing 额度。
- **手动配置环境变量**：
```powershell
# Windows PowerShell 临时设置
$env:XAI_API_KEY="<YOUR_KEY>"
```
- **BYOK 多模型支持**：Grok Build 桌面端和 CLI 支持在设置或配置文件（如 `config.toml`）中接入其他厂商 Key（具体配置键以官方最新文档为准）。

**2. 一张选型地图：还要认识哪些常见伙伴？**

| 工具 / 项目 | 定位特点 | 什么时候值得顺手了解 |
| :--- | :--- | :--- |
| **Claude Code** | 工程化强、CLI/Hooks/Subagents 生态成熟 | 重度代码重构与自动化主战 |
| **OpenAI Codex** | 沙箱扎实、`AGENTS.md` + `config.toml` 清晰 | 稳定协作、代码 `/review` |
| **Google Antigravity** | App + `agy` + IDE + SDK + 浏览器自动化一体化 | 零基础全能指挥室、多任务并行 |
| **Cursor** | IDE 手感最好、`.cursor/rules/*.mdc` 精细 | 喜欢边看编辑器边微调代码 |
| **DeepSeek Harness (`dsh`)** | 开源插件化、模型无关、Web UI + 缓存观测 | 低成本实验、自定义 TS 插件 |
| **Hermes Agent** | 开源常驻、跨会话记忆、多消息网关 | 打造个人长期自动化管家 |
| **Grok Build** | xAI 原生桌面端 + CLI、支持 BYOK | 体验 xAI 模型与多 Key 路由 |
| **其他常见开源/商业同伴** | Gemini CLI、OpenCode、Aider、Cline / Roo Code、Windsurf | 对比替代方案、了解行业生态 |

> ⚠️ **反焦虑提醒**：工具每个月都在出新款，**但底层能力永远不变**——能写清楚需求、管住上下文、守住 Key 与权限、用测试和 `git diff` 验货的人，换哪款工具都是高手；反之换 10 款也是盲目抽卡。

**5 分钟小练习**：在上面 7 款主流工具中，给自己圈定 **1 款主力 + 1 款备用（最好是开源/模型无关）**，并写一句选择理由。

<details>
<summary>自测题：在 <code>console.x.ai</code> 生成 API Key 时，页面只显示一次，正确的保存方式是什么？</summary>
立刻存入本地密码管理器或 OS 凭证库/受保护的本地 <code>.env</code>（已加 <code>.gitignore</code>）；绝不要贴进备忘录群聊、云文档公开页或代码仓库里。
</details>
