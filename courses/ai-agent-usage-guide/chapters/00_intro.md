# 写在前面：从零学会“驾驭 AI Agent 工具”

> **一分钟学习坐标**

> - **现行基线**：以各工具当前官方版本、规则文件和沙箱策略为准；凭据只通过环境变量或本地密钥管理注入。

> - **主线范围**：七工具选型 → OpenClaw Gateway → 插件加载

> - **核对材料**：没有开放 DM、重复插件或过宽 scope

> - **安全边界**：所有令牌、PAT、App Secret 只作环境变量占位；不向公网开放私聊、Dashboard 或插件入口，不授予根目录/整盘权限，不执行破坏性沙箱命令。

- 你以前可能只把 AI 当成一个**网页聊天框**，问它一句、它答一段，然后你自己累得半死去复制、粘贴、改错、重问。
- **而这门课要带你跨过那道门槛**：学会真正使用现代 **AI Agent（智能体）与编程工作台**，无论是 **Claude Code、OpenAI Codex、Google Antigravity、Cursor**，还是开源可扩展的 **DeepSeek Harness（`dsh`）、Hermes Agent、Grok Build**，包括它们的 **CLI（命令行终端版）** 和 **桌面端 / IDE 版**。

> **先分清两门 AI 课，别选混：**

> - **本课《AI Agent 与编程工具实战使用（36 课）》**：教**怎么当“指挥官”**，安装、手动配 API Key、写身份/规则文档、用 `/init`、写高质量提示词、布置任务、派子代理、用 Hooks/Skills/MCP、防踩坑与控账单。零基础可直接学。

> - **隔壁《AI Agent 开发（72 课）》**：教**怎么当“造车工程师”**，用 Python 从零写 ReAct 循环、RAG 知识库、MCP 服务端和 LangGraph 工程并求职。建议先用好工具，再学自己造工具。

## 第一部分：学习路线与标记说明

> **诚实声明（非常重要）**：AI Agent 工具迭代速度极快，菜单名称、模型代号、订阅额度、价格与部分 CLI 参数会随版本更新而调整。本课所有命令与配置路径均基于编写时的公开文档与实测整理；**动手前如发现某界面或参数与文中略有差异，一律以对应工具的官方最新文档为准。** 绝不要把真实 API Key 贴进聊天框、截图或公开代码仓库。

1. **不要怕命令行（CLI）**：终端只是“用打字代替点鼠标”。它比点界面更稳、更容易复用、更容易让 Agent 批量帮你做事。
2. **先跑通一个最小闭环**：你不需要一天学会 7 款工具！先挑 1 款主力（比如 Antigravity / Claude Code / Codex / Cursor），完成“初始化 `/init` → 写规则 → 派一个小任务 → 看 `git diff` 验收”就赢过大多数人了。
3. **你永远是负责人**：AI 写得再快、语气再自信，也可能犯错、瞎编参数或误删文件。学会**拆任务、设护栏、做验证**，才是真正的“更上一层楼”。

### 第 1 课 大模型与 AI Agent 简介

零基础导读：AI Agent 是能围绕目标规划、调用工具、读取结果并继续行动的模型系统；规则文档、子代理、钩子和 MCP 用来约束协作与连接。它像一支随叫随到的助理班组，每人能查文件、改代码和交报告，但进哪间资料室、改完谁验收、工具怎样接入，都要先发门禁和交接单。让编程代理修一个缺陷时，先给仓库规则、复现步骤和禁止范围；它读代码、改小范围并跑检查，关键命令与最终合并仍由人审批。把一句需求丢给代理不等于自动完成项目，工具越多、上下文越长也不一定越可靠；没有边界、测试和人工确认，错改会被执行得更快。

#### 1. 大模型：概念来路与适用边界

##### 1.1 大模型：版本与演进

大语言模型走出实验室后，AI 迅速从“陪聊问答框”演变为能读文件、调工具、写代码并执行多步任务的 Agent 智能体，重塑日常工作流。

**关键节点**：

- **2022**：对话式大模型爆发，Prompt 提示词走红全网
- **2023**：插件与函数调用兴起，AI 开始连接外部工具
- **2024–25**：编程 Agent 与桌面自动化助手成效率标配
- **当下**：会拆任务、定边界、核验结果的人回报最高

##### 1.2 CLI、桌面端、IDE、Web 端怎么选？一张全景对照表

同一个 AI Agent 品牌，现在往往同时提供好几种形态（比如 Antigravity 有 App + `agy` CLI + IDE；Claude Code 有 CLI + 桌面端 + IDE 扩展；Codex 有 CLI + 桌面端）。零基础最常问：“到底该装哪个？”

---

#### 2. 动手核验：什么是大模型、Token、上下文窗口与 AI Agent？

**5 分钟小练习**：

点击上方互动架构图的 3 个模式（普通聊天 / 单体 Agent / 多子代理团队），再逐个点开节点，用自己的话复述“大脑”和“Harness”的区别。

> ⚠️ **避坑提醒**：不要纠结“我必须先选出天下第一的工具”！主流工具底层思想 80% 互通（**规则文件 + `/init` + 提示词 + 上下文 + 权限 + 子代理 + MCP**）。先挑 1 个桌面端或 IDE 跑顺，再加一个 CLI，迁移成本极低。

**5 分钟小练习**：

盘点你目前电脑最常做的 3 件事（例如学编程教程、改静态网页、整理文档），对照上表给每件事标出最顺手的一种形态。

#### 3. 底层结构：什么是大模型、Token、上下文窗口与 AI Agent？

**大白话核心**：很多人听别人聊 Agent、Token、上下文、Harness，觉得像外星语。

其实全部可以用一个**“聪明但失忆的实习生”**来类比：

- **大模型（LLM）＝ 大脑**：读过海量书，推理和写作很强，但它每次上班都是“空白大脑”，不记得昨天发生过什么（除非你把纸条重新递给它）。
- **Token ＝ 字词计费单位**：AI 不是按“一个汉字”或“一个单词”算钱，而是把文本切成一小块一小块的碎片（Token）。粗略记住：英文大约 1 个单词 ≈ 1.3 个 Token；中文大约 1 个汉字 ≈ 0.6～1.5 个 Token（取决于分词器）。**你发给它的话 + 它读的文件 + 它想的过程 + 它回答的话，全部算 Token！**
- **上下文窗口（Context Window）＝ 实习生的办公桌大小**：桌子越大，一次能摊开的资料越多；但桌子摊得越满、越乱，实习生越容易抓不住重点（这叫“上下文腐烂”），而且每次你提问都得把整张桌子的东西重新付一遍阅读费。
- **Harness（外壳/工作台）＝ 办公室 + 工具箱**：光有大脑不能碰电脑。Claude Code、Codex、Antigravity、Cursor、DeepSeek Harness（`dsh`）、Hermes 这些软件，就是给大脑装上**手脚（读文件、改代码、跑终端命令、查网页）**和**规矩（权限审批、沙箱、规则文档）**的工作台。
- **AI Agent（智能体）＝ 会自己干闭环的实习生**：普通聊天是你问一句它答一句；Agent 能“先看文件夹 → 列计划 → 改代码 → 跑测试 → 看报错 → 自己修好 → 再给你汇报”。

<!-- WIDGET:agent_arch_svg -->

---

| 形态 | 长什么样（生活类比） | 最大优点 | 局限；最适合干什么 |
| :--- | :--- | :--- | :--- |
| **Web 网页版** | 去柜台口头咨询 | 零安装、上手最快 | 碰不到你本地项目和终端；学概念、聊方案、润色文本 |
| **IDE 内嵌版**（Cursor / 插件） | 工匠坐在你身边盯着图纸 | 可视化 diff、补全流畅、边看边改 | 一次多任务并行管理不如独立桌面端直观；日常写代码、精准微调某几行 |
| **独立桌面端 App**（Antigravity App / Codex Desktop / Claude Desktop） | 独立的项目指挥室 | 多会话并行、可视审批、能看子代理/产物/浏览器 | 比纯终端略占内存；管理复杂工程、新手入门、多任务协作 |
| **CLI 命令行版**（`claude` / `codex` / `agy` / `hermes` / `grok`） | 对讲机直连特战队员 | 极轻量、最快、易接脚本/CI/SSH 远程服务器 | 零基础对黑框框有点陌生；远程服务器排障、批量自动化、高频键盘流 |

#### 4. 停手条件：什么是大模型、Token、上下文窗口与 AI Agent？

> ⚠️ **新手高频误区**：以为“模型越贵、桌子越大，什么都能扔进去”。错！把无关文件全塞进上下文，既烧钱又会降低准确度。真正的高手是**精准给资料、及时清桌面**。
### 第 2 课 零基础终端与环境准备（Windows / macOS / Linux）

#### 1. AI Agent 与 AI 编程工具（第 2 课）：核心要点与使用条件

不管你用哪家 AI Agent，迟早要打开一次终端（Terminal）。

先稳住，零基础阶段你只需要学会 **6 个动作**。

**核心名词扫盲：**
- **PowerShell（Windows）**： 打字下命令的窗口。Windows 10/11 按 `Win` 键搜 `PowerShell` 就能开；装了 Windows Terminal 体验更好。
- **Terminal（macOS/Linux）**： 打字下命令的窗口。Windows 10/11 按 `Win` 键搜 `PowerShell` 就能开；装了 Windows Terminal 体验更好。
- **Node.js & npm**： 很多 Agent CLI（如 Codex、`dsh`）是用 JS/TS 写的，靠 Node.js 运行。`npx` 可以理解为“免安装临时借用工具跑一次”。
- **npx**： 很多 Agent CLI（如 Codex、`dsh`）是用 JS/TS 写的，靠 Node.js 运行。`npx` 可以理解为“免安装临时借用工具跑一次”。
- **Python & uv**：Python 系工具和脚本（如 Hermes、各种 MCP 服务）常用环境；`uv` 是新一代超快 Python 包管理工具。
- **Git**：代码“后悔药 / 时光机”。让 Agent 大改代码前拍个快照，改崩了一秒还原。

**最小体检命令（Windows PowerShell）：**

```powershell
# 查看当前你在哪个文件夹（类比：低头看自己站在哪间屋子）
pwd

# 列出当前文件夹里的东西
ls

# 切换目录（示例：进入 E 盘你的项目）
cd E:\ZeroToJobHub

# 检查常见运行环境是否已装
node -v
npm -v
python --version
git --version

```

> ⚠️ **Windows PowerShell 5.1 经典坑**：很多网上的教程写 `cmd1 && cmd2`（bash/macOS 语法），在老版本 Windows PowerShell 5.1 里直接报语法错！要用分号 `;` 分隔，或者分成两行运行。

**5 分钟小练习**：

打开终端，运行 `pwd`、`node -v`、`python --version`、`git --version`，记录下哪些已安装、哪些提示“不是内部或外部命令”。

---

#### 2. API Key 到底是什么？申请、计费、额度上限与防账单爆炸

**大白话类比**：
- **网页订阅登录（OAuth）**：像办一张**健身房月卡**，每月固定交钱，在额度内随便练（有 5 小时/每周/每月窗口限流）。
- **API Key（接口密钥）**：像一张**绑定你银行卡的不记名饭卡**，谁拿到这串密码（比如 `sk-...`、`AIza...`），谁就能刷你的卡点菜，按实际吃的量（Token）扣钱。

**新手最容易混淆的三件事：**
1. **月卡 ≠ 饭卡**：你买了 ChatGPT Plus / Claude Pro / Google AI Pro，不代表免费送你无限 API Key 余额！两者通常是**两套独立的计费系统**（具体权益以各家官方最新说明为准）。
2. **输入 + 输出 + 思考全计费**：特别是带“推理/思考（Thinking/Reasoning）”能力的模型，背后看不见的草稿纸 Token 也会计费！
3. **一定要设“硬上限 / 预算告警”**：去各家 Console 后台先开启每月预算上限或只充小额测试金（比如几美元/几十元），防止脚本死循环一夜烧光钱包。

**常用官方 Key 申请入口（请认准官方域名，警惕山寨中转站）：**
- Google Gemini / Antigravity BYOK：`https://aistudio.google.com/`
- **Anthropic Claude**：`https://console.anthropic.com/`
- **OpenAI Codex**：`https://platform.openai.com/`
- **DeepSeek**：`https://platform.deepseek.com/`
- **xAI Grok**：`https://console.x.ai/`

> ⚠️ **安全铁律（背下来）**：

> - 绝不把真实 API Key **发进公开聊天、截图发群、写死在 `.py`/`.js`/`.html` 里**；

> - 绝不提交到 GitHub / Gitee 等任何仓库（有机器人每秒都在扫全网泄露的 Key，几分钟内就能把你刷爆）；

> - 网上兜售“超低价无限中转 Key / 共享账号”有极高的封号、窃取代码和账单失控风险，生产与学习项目尽量走官方渠道。

**5 分钟小练习**：

去你打算使用的 1 家官方平台查看“用量与限额（Usage / Billing / Limits）”页面在哪里，记住**吊销 Key（Revoke/Delete）**按钮的位置。

---

### 第 3 课 手动配置 API Key 实战（4 种正规方式）

理解了饭卡原理，怎么把饭卡安全地插给 CLI 或桌面端？按安全与常用程度，共有 **4 种正规姿势**：

#### 1. AI Agent 与 AI 编程工具（第 3 课）：核心要点与使用条件
关掉终端窗口就自动失效，最干净、不留痕。

```powershell
# Windows PowerShell（把 <YOUR_KEY> 换成你自己的真 Key，不要带尖括号）
$env:OPENAI_API_KEY="<YOUR_KEY>"
$env:ANTHROPIC_API_KEY="<YOUR_KEY>"
$env:XAI_API_KEY="<YOUR_KEY>"

# 检查是否已生效（只看前 6 位，别打印整串录屏！）
if ($env:OPENAI_API_KEY) { "OPENAI_API_KEY 已设置，长度=" + $env:OPENAI_API_KEY.Length }

```

```bash
# macOS / Linux / WSL2
export OPENAI_API_KEY="<YOUR_KEY>"
export ANTHROPIC_API_KEY="<YOUR_KEY>"
export XAI_API_KEY="<YOUR_KEY>"

```

#### 2. 方式 2：系统永久环境变量（天天用 CLI 推荐）

```powershell
# Windows PowerShell 写入“用户级”永久环境变量（执行后必须重开终端窗口！）
[System.Environment]::SetEnvironmentVariable("ANTHROPIC_API_KEY", "<YOUR_KEY>", [System.EnvironmentVariableTarget]::User)

```
也可以在 Windows 搜索“编辑系统环境变量 → 环境变量 → 用户变量 → 新建”，图形界面点完点确定再重开终端。

#### 3. 方式 3：项目级 `.env` 文件（仅限支持 `.env` 的框架/工具）
在项目根目录新建 `.env` 存放：

```env
DEEPSEEK_API_KEY=<YOUR_KEY>

```
**强制配套动作**：立刻确认 `.gitignore` 里有一行 `.env`！

同时提交一份不含真 Key 的 `.env.example` 给自己或队友当模板：

```env
DEEPSEEK_API_KEY=your_key_here

```

#### 4. 方式 4：桌面端 BYOK / 操作系统凭证库（以 Antigravity 为例）
像 Google Antigravity 这类桌面应用，支持 **BYOK（Bring Your Own Key，自带密钥）**，比明文写配置文件更安全：
- 打开 **Settings → Models & Usage（或 Models → API Keys）**，填入来自 Google AI Studio 的 Gemini API Key；
- **重要**：保存后**必须彻底退出并重启桌面端 App**，路由才会重新初始化；
- **本地安全存储位置**：Windows / macOS 存入系统凭证管理器 `antigravity.byok`；Linux 存入仅本人可读的 `~/.config/antigravity/byok-secrets.json`（具体界面随版本微调，以官网最新文档为准）；
- **费用提醒**：一旦启用 BYOK，**自定义 Key 优先级高于套餐默认额度**，每一步（含隐藏推理 Token）都直接计入你的 API 账单；若 Key 余额不足会直接报错，不会自动切回套餐额度。

> ⚠️ **排查检查**：当你发现“明明配了 Key 还是报 `401 Unauthorized`”，90% 是这 4 个原因：① 忘了**重开终端/重启 App**；② 变量名拼错（多空格/引号）；③ 复制漏掉了 Key 开头或末尾字符；④ 把甲厂商的 Key 填给了乙厂商的接口。

**5 分钟小练习**：

在自己的 PowerShell 或终端里，先用**假字符串** `"demo-test-123"` 走一遍“临时设置 → 打印长

度验证 → 关窗口再开确认已消失”的安全演练。

---

### 第 4 课 身份与规则文档体系全景：给 AI 发一份《员工手册》

为什么别人用 AI 像请了个十年老兵，你用 AI 像天天重新教实习生？

核心区别往往只有一个：**有没有在项目里放“身份与规则文档”！**

**生活类比**：每次你新开一个对话，AI 都是第一天入职。

规则文档就是压在他键盘底下的那张 **《岗位手册 + 红线贴士》**，只要他坐下来开工，工具就会自动先读一遍。

**主流工具对应的规则文档速查：**

| 工具 | 项目级规则文档（跟代码走，提交 Git） | 全局个人规则（全电脑通用） | 特色机制 |
| :--- | :--- | :--- | :--- |
| **Google Antigravity** | `AGENTS.md` / `GEMINI.md` / `.agents/rules/*.md` | `~/.gemini/config/` | 单文件规则上限 24 KB，常驻规则共享 20,000 Token 预算，目录向上继承并去重 |
| **Claude Code** | `CLAUDE.md`（及个人本地 `CLAUDE.local.md`） | `~/.claude/CLAUDE.md` | 分层加载：企业 → 全局 → 项目 → 本地覆盖 |
| **OpenAI Codex** | `AGENTS.md` | `~/.codex/AGENTS.md` | 可在 `~/.codex/config.toml` 配 `project_doc_fallback_filenames` 兼容别的文件名 |
| **Cursor** | `.cursor/rules/*.mdc`（取代旧版 `.cursorrules`） | IDE User Rules | 支持 YAML frontmatter 实现 4 种触发模式（Always / Intelligent / Glob / Manual） |
| **Hermes Agent** | 工作区上下文 + 跨会话记忆 | `MEMORY.md` / `USER.md` | 会把成功经验沉淀成可复用 Skill |

- **“一份写多处用”的省心建议：**很多现代工具都认 **`AGENTS.md`** 作为事实上的通用项目约定。
- 如果你同时使用 Antigravity 和 Codex，一份 `AGENTS.md` 就能两边通吃；如果还要用 Claude Code，可以在 `CLAUDE.md` 里只写一句简洁的“核心规范请先遵循根目录 `AGENTS.md`”，避免维护两份互相打架的手册。

> ⚠️ **新手最易踩的坑**：把 500 行公司 Wiki 全塞进 `AGENTS.md`！规则文件太胖有两个坏处：① 每次对话都白烧 Token；② 真正重要的红线（比如“别删原目录”）被废话淹没。记住：**只写“不说它就会犯错”的硬规矩**，详细步骤放进按需加载的 **Skill** 或普通文档里！

**5 分钟小练习**：打开本项目根目录的 `AGENTS.md`，划出 3 条你认为最关键的防误改规则。
