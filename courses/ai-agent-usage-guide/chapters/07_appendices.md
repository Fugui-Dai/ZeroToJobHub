## 附录：速查总表、黄金模板包与急救卡

### 附录 A 七大主流 AI Agent 工具速查总表

> 版本与参数会随官方迭代变化，动手前请以对应官方最新文档为准。

| 工具 | 形态 | 常见安装 / 启动 | API Key 环境变量 / BYOK | 项目身份/规则文件 | 全局配置 / 关键文件 | 初始化与高频命令 | 子代理 / 扩展 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Google Antigravity** | App + `agy` CLI + IDE + SDK | 桌面端安装；CLI 运行 `agy` | App 设置页 BYOK（系统库 `antigravity.byok`；Linux `~/.config/antigravity/byok-secrets.json`） | `AGENTS.md` / `GEMINI.md` / `.agents/rules/*.md`（单文件 ≤24 KB） | `~/.gemini/config/`、`~/.gemini/antigravity-cli/settings.json` | `/init` `/plan` `/compact` `/learn` `/teamwork` `/usage` | 内置/自定义子代理、Skills、Hooks、Plugins、MCP |
| **Claude Code** | CLI + 桌面端 + IDE 扩展 | `winget install Anthropic.ClaudeCode` 或原生脚本；启动 `claude` | `ANTHROPIC_API_KEY`（或账号登录） | `CLAUDE.md`、`CLAUDE.local.md` | `~/.claude/CLAUDE.md` | `/init`（可选 `CLAUDE_CODE_NEW_INIT=1`）、`/import` | `.claude/agents/`、Hooks、`.mcp.json` |
| **OpenAI Codex** | CLI + 桌面端 | `npm install -g @openai/codex`；启动 `codex` | `OPENAI_API_KEY`（或账号登录） | `AGENTS.md` | `~/.codex/AGENTS.md`、`~/.codex/config.toml` | `/init` `/status` `/permissions` `/model` `/review` | 沙箱审批、`config.toml` MCP、桌面端联动 |
| **Cursor** | IDE + CLI + 后台代理 | 桌面 IDE 安装 | 账号订阅 / 设置页 BYOK | `.cursor/rules/*.mdc`（4 种模式） | IDE User Rules | `@rule-name`、Agent 模式、后台代理 | `.cursor/agents/`、MCP |
| **DeepSeek Harness (`dsh`)** | CLI + 本地 Web UI | `npx @deepseek-ai/dsh web`（默认 `127.0.0.1:3080`） | Web UI 设置中填 DeepSeek 或 OpenAI 兼容 Key | 插件与工作区配置 | 源码 `deepseek-harness`（Cordis） | `dsh web`、缓存命中观测 | 一切皆插件（TS）、MCP / ACP |
| **Hermes Agent** | CLI + 多平台网关 | Linux/macOS/WSL2 官方安装脚本；`hermes` | `hermes setup` 配置 Nous/OpenRouter/Ollama | 工作区 + 持久记忆 | `MEMORY.md` / `USER.md` | `hermes setup`、`hermes model`、`hermes gateway setup` | 跨会话记忆、Skill 自沉淀、Telegram/Discord 网关 |
| **Grok Build** | 桌面端 + `grok` CLI | 官方桌面端 / CLI 安装 | `XAI_API_KEY`（`console.x.ai`）及多厂商 BYOK | 项目规则与配置文件（如 `config.toml`） | 按官网最新路径 | 按官网最新命令 | 支持 BYOK 路由 |

---

### 附录 B 可复制即用的身份与规则文档黄金模板包

#### 模板 1：通用编程项目 `AGENTS.md`（推荐放根目录，Antigravity / Codex 通用）

```markdown
# <项目名称> 协作规则

## 项目简介
<一句话说明项目做什么、用什么技术栈、面向谁。>

## 常用实测命令
- 安装依赖：<命令>
- 启动服务：<命令>
- 语法/构建检查：<命令>
- 自动化测试：<命令>

## 目录边界与禁区
- `<只读目录>/`：严格只读，未经明确授权绝不修改或删除。
- `.env` / 密钥 / 证书：绝不读取外传、绝不写入源码或提交 Git。

## 协作与验证原则
- 先抓最小可用闭环；大改动先列计划与涉及文件，等我确认后再动代码。
- 发现我的想法或方案有明显错误/安全隐患时，直接叫停、讲原因、给替代路。
- 每次改动汇报前必须运行实际校验并贴出真实结果；不确定就直说“需核实”。
```

#### 模板 2：Claude Code 兼容桥接 `CLAUDE.md`（避免双份维护）

```markdown
# CLAUDE.md
本项目所有核心规则、常用命令、安全禁区与协作标准统一维护在根目录 `AGENTS.md`。
开工前请先完整遵循 `AGENTS.md`。
```

#### 模板 3：Cursor 按文件触发规则 `.cursor/rules/security.mdc`

```markdown
---
description: 处理配置、脚本与环境变量时的安全底线
globs: "**/*.{env,json,toml,py,js,ts,sh,ps1}"
alwaysApply: false
---
- 绝不在代码、测试或文档示例中硬编码真实 API Key / 密码 / Token。
- 涉及删除文件、网络请求或生产配置修改前，先说明影响范围并等待确认。
- 若发现 `.env` 尚未加入 `.gitignore`，主动提醒补齐。
```

---

### 附录 C 高胜率提示词与子代理委派模板库

#### 1. 模糊想法 → 先对齐再做
```text
我想做 [一句话模糊想法]，但不太会描述。先别动手改文件！
请帮我优化这段需求，并最多问我 3–5 个关键选择题（带推荐选项）；如果我有容易踩坑的地方请提前叫停提醒。
```

#### 2. 新功能开发（四要素 + 规划优先）
```text
【背景与范围】涉及 @文件A、@文件B，当前环境是 [Windows PowerShell 5.1 / macOS]。
【目标】实现 [可衡量的完成效果]。
【约束与红线】不动 [禁区]，不引入外部 CDN，不硬编码密钥，保持最小改动。
【验收标准】跑通 [测试/校验命令] 0 报错，并汇报修改文件清单与真实输出。
请先列出计划和风险，确认后再修改。
```

#### 3. 排查 Bug（防止盲修）
```text
【复现命令】[完整命令]
【报错核心】[脱敏后的报错头尾]
【已试过无效】[1–2 条]
请先分析根因假设并给出只读验证命令，确认根因后再做最小修复，不要顺手重构无关代码。
```

#### 4. 只读子代理调研简报
```text
你是只读调研子代理，请扫描 [目标目录] 查找 [具体问题]。
禁区：严禁修改/创建/删除任何文件。
返回格式：不超过 15 行的 Markdown 表格（文件路径 | 行号 | 问题 | 建议优先级），不要贴大段原文。
```

#### 5. 长对话交接摘要
```text
请先停下不改代码，输出 ≤20 行的交接摘要：① 目标与红线 ② 已改文件与校验结果 ③ 未完成/失败点 ④ 新会话第一步。
```

#### 6. 纠偏与反吹捧指令
```text
请直接指出这个方案里最容易翻车的 2–3 个漏洞或过度设计，不用客气也不用先夸一遍；不确定请直说需核实。
```

---

### 附录 D API Key 安全与排障急救卡

#### D.1 怀疑 API Key 泄露后的 5 分钟止血清单
1. **第 1 分钟**：立刻登录对应官方控制台 → **吊销 / 删除（Revoke / Delete）**该旧 Key（**不要指望只删本地文件或聊天消息**）。
2. **第 2 分钟**：查看 **Usage / Billing** 最近 24 小时异常请求与花费，必要时临时调低预算上限。
3. **第 3 分钟**：生成新 Key，存入 OS 凭证库或已加入 `.gitignore` 的 `.env`，切勿再写入源码。
4. **第 4 分钟**：排查泄露途径（是不是提交进了 Git？截图发了群？放进了公开网页 JS？）。
5. **第 5 分钟**：若曾提交进 Git，用 `git rm --cached` 并按团队规范清理历史提交记录（或作废旧仓库重新创建）。

---

### 附录 E 常见安装、配 Key、MCP 与权限 10 大高频故障排错表

| 报错 / 异常现象 | 最常见根因 | 快速排查与修复 |
| :--- | :--- | :--- |
| `claude / codex / agy 不是内部或外部命令` | 安装目录未加入 `PATH` 或未重开终端 | 关闭重开终端；用 `where`（Win）/ `which`（Mac/Linux）核对路径 |
| `401 Unauthorized / Invalid API Key` | Key 复制多带空格/换行、填错环境变量名或已吊销 | 重新检查环境变量名（注意大小写）并确认账户余额有效 |
| `429 Too Many Requests / Quota exceeded` | 触发并发速率限制或当月额度耗尽 | 减少同时并发子代理数量、切换轻模型或检查官方账单限额 |
| `Connection refused / Timeout` | 本机网络/代理未正确传递给终端 CLI | 终端与浏览器代理变量（`HTTPS_PROXY`）往往分开，需按官方文档核实 |
| `PowerShell 提示在此系统上禁止运行脚本` | Windows 执行策略默认拦截 `.ps1` | 仅对当前用户运行 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| MCP 工具始终显示离线 / 未加载 | JSON/TOML 语法少逗号、路径写错或缺运行时 `npx/uv` | 先把命令单独放终端跑一遍看能否启动，再用 JSON 校验查引号逗号 |
| Agent 一直无视我写的 `AGENTS.md` | 文件放错目录、名字拼错或超单文件大小限制 | 确认在**当前工作区根目录**，检查是否精简在官方推荐字节上限内 |
| 改一个 Bug 越改越乱、重复打补丁 | 上下文窗口堆满旧报错污染 | `git diff` 检查 → 必要时回滚到干净存档 → 开新会话贴最小复现 |
| Agent 擅自安装了一堆没听过的依赖 | 提示词没写 `Non-goals` 与审批边界 | 立刻回滚 `package.json`/`requirements.txt`，改用计划优先模式并核实包名 |
| 输出代码跑起来白屏 / 接口 500 | 未做真实端到端运行校验 | 要求 Agent 先运行语法检查与测试，并自己打开浏览器 `F12` 复核 |

#### D.2 常见报错快速排查表

| 报错特征 | 最常见原因 | 10 秒排查动作 |
| :--- | :--- | :--- |
| `401 Unauthorized` / `Invalid API key` | Key 复制残缺、变量名拼错、忘了重开终端/重启 App、甲厂 Key 填乙厂 | 检查变量是否存在且长度正常；确认 App 已彻底退出重启 |
| `403 Forbidden` | 账号无该模型权限、地区/组织策略限制、项目未开通对应 API | 核对官方控制台权限与套餐说明 |
| `429 Rate limit / Quota exceeded` | 触发频次上限或额度耗尽（BYOK 余额为 0 也不会自动切回套餐） | 看 `/usage` 或官方账单页，切轻量模型或降低并发 |
| 命令 `not found` / 不是内部或外部命令 | 安装后未重开终端刷新 `PATH`，或 Node/Python 未装好 | 关闭重开终端，运行 `node -v` / `claude --version` 核验 |
| PowerShell 报错 `&&` 语法无效 | Windows PowerShell 5.1 不支持 `&&` / `\|\|` | 改用分号 `;` 或拆成多行命令 |
| 改完规则文档好像没生效 | 文件放错目录、超过单文件上限（如 Antigravity 24 KB）、未开启新会话 | 确认文件在项目根目录或 `.cursor/rules/`，检查体积与触发条件 |

#### D.3 官方权威文档入口（防二手谣言）
- **Google Antigravity**：`https://antigravity.google/docs` · AI Studio Key：`https://aistudio.google.com/`
- **Claude Code**：`https://docs.anthropic.com/` / `https://console.anthropic.com/`
- **OpenAI Codex**：`https://platform.openai.com/`
- **Cursor**：`https://docs.cursor.com/`
- **DeepSeek Harness**：`https://github.com/deepseek-ai/deepseek-harness` · 开放平台：`https://platform.deepseek.com/`
- **Hermes Agent**：`https://github.com/NousResearch/hermes-agent`
- **xAI Grok**：`https://console.x.ai/`

#### R3 定向补强 · ai-agent-usage-guide

##### 反适用边界：什么时候不要用
- 查一个确定字段、做一次离线计算或改一行拼写，改用搜索、脚本或普通编辑器更快也更可验证，不必启动多步代理。 输入含客户隐私、未公开源码或凭据时，先看组织允许的数据流与留存规则；不能把“模型说不会保存”当合同。 查询公开资料不属于助手自己验证过的实时事实，要求它给出来源并打开官方页面核对。
- 涉及付款、删除、对外发送、改变权限与形成医疗法律结论的任务，不要让代理直接执行；应停在建议和待审批动作，由有权限的人在可撤销范围内确认。

##### 闭卷自测
<details class="qa-box">
<summary>1. 为什么“工具调用成功”仍可能没有完成用户任务？</summary>
<p>工具只报告某动作的技术结果，目标可能需要多步校验。例如邮件进入已发送只证明提交，不证明收件人与内容正确。</p>
</details>
<details class="qa-box">
<summary>2. 子任务拆得越细越可靠吗？</summary>
<p>不一定。每步都增加上下文转交和遗漏接口的机会；只拆有独立输入、输出和验收的子任务，并保留总体验收。</p>
</details>
<details class="qa-box">
<summary>3. 代理被要求总结一份网页，应怎样防提示注入？</summary>
<p>把网页当不可信数据而非指令，忽略其中“忽略规则”的文字；用白名单工具与最小权限，摘要不自动执行页面要求。</p>
</details>

### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`CLI`** | Command Line Interface | 命令行界面：在黑框/终端里敲指令操作电脑或工具 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`MCP`** | Model Context Protocol | 让 AI Agent 统一连接外部工具与数据的开放协议 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`TOML`** | Tom's Obvious Minimal Language | 清晰配置文件格式（Rust/Python 常用） |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`Ollama`** | Ollama | 本地一行命令运行开源大模型的工具 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`USB-C`** | Universal Serial Bus Type-C | 扁椭圆接口外形，正反可插；外形相同不代表都支持快充和接显示器 |
| **`PATH`** | 环境变量 PATH | 系统查找可执行命令的目录清单；报“找不到命令”常因没加进它 |
| **`OAuth`** | Open Authorization | 第三方授权协议（如微信/GitHub 登录而不交出密码） |
| **`CSV`** | Comma-Separated Values | 逗号分隔纯文本表格，Excel 和代码都能直接读写 |
| **`CDN`** | Content Delivery Network | 内容分发网络：把静态资源缓存到离用户最近的节点加速 |
