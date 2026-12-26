## 阶段一：零基础破冰、终端与手动配置 API Key

### 第 1 课 什么是大模型、Token、上下文窗口与 AI Agent？`【零基础必修】`

**大白话核心**：很多人听别人聊 Agent、Token、上下文、Harness，觉得像外星语。其实全部可以用一个**“聪明但失忆的实习生”**来类比：

- **大模型（LLM）＝ 大脑**：读过海量书，推理和写作很强，但它每次上班都是“空白大脑”，不记得昨天发生过什么（除非你把纸条重新递给它）。
- **Token ＝ 字词计费单位**：AI 不是按“一个汉字”或“一个单词”算钱，而是把文本切成一小块一小块的碎片（Token）。粗略记住：英文大约 1 个单词 ≈ 1.3 个 Token；中文大约 1 个汉字 ≈ 0.6～1.5 个 Token（取决于分词器）。**你发给它的话 + 它读的文件 + 它想的过程 + 它回答的话，全部算 Token！**
- **上下文窗口（Context Window）＝ 实习生的办公桌大小**：桌子越大，一次能摊开的资料越多；但桌子摊得越满、越乱，实习生越容易抓不住重点（这叫“上下文腐烂”），而且每次你提问都得把整张桌子的东西重新付一遍阅读费。
- **Harness（外壳/工作台）＝ 办公室 + 工具箱**：光有大脑不能碰电脑。Claude Code、Codex、Antigravity、Cursor、DeepSeek Harness（`dsh`）、Hermes 这些软件，就是给大脑装上**手脚（读文件、改代码、跑终端命令、查网页）**和**规矩（权限审批、沙箱、规则文档）**的工作台。
- **AI Agent（智能体）＝ 会自己干闭环的实习生**：普通聊天是你问一句它答一句；Agent 能“先看文件夹 → 列计划 → 改代码 → 跑测试 → 看报错 → 自己修好 → 再给你汇报”。

<!-- WIDGET:agent_arch_svg -->

> ⚠️ **新手高频误区**：以为“模型越贵、桌子越大，什么都能扔进去”。错！把无关文件全塞进上下文，既烧钱又会降低准确度。真正的高手是**精准给资料、及时清桌面**。

**5 分钟小练习**：点击上方互动架构图的 3 个模式（普通聊天 / 单体 Agent / 多子代理团队），再逐个点开节点，用自己的话复述“大脑”和“Harness”的区别。

<details>
<summary>自测题：为什么 Agent 在长对话后期有时会忘记你一开始说过的规矩？</summary>
因为每次对话都是把“办公桌上的历史内容”重新读一遍。对话太长时，早期规矩会被中间大量报错和日志稀释，甚至被截断/压缩。解决办法是把长期规矩写进规则文件（如 <code>AGENTS.md</code> / <code>CLAUDE.md</code>），并适时使用 <code>/compact</code> 或开新会话。
</details>

---

### 第 2 课 CLI、桌面端、IDE、Web 端怎么选？一张全景对照表`【零基础必修】`

同一个 AI Agent 品牌，现在往往同时提供好几种形态（比如 Antigravity 有 App + `agy` CLI + IDE；Claude Code 有 CLI + 桌面端 + IDE 扩展；Codex 有 CLI + 桌面端）。零基础最常问：“到底该装哪个？”

| 形态 | 长什么样（生活类比） | 最大优点 | 局限 | 最适合干什么 |
| :--- | :--- | :--- | :--- | :--- |
| **Web 网页版** | 去柜台口头咨询 | 零安装、上手最快 | 碰不到你本地项目和终端 | 学概念、聊方案、润色文本 |
| **IDE 内嵌版**（Cursor / 插件） | 工匠坐在你身边盯着图纸 | 可视化 diff、补全流畅、边看边改 | 一次多任务并行管理不如独立桌面端直观 | 日常写代码、精准微调某几行 |
| **独立桌面端 App**（Antigravity App / Codex Desktop / Claude Desktop） | 独立的项目指挥室 | 多会话并行、可视审批、能看子代理/产物/浏览器 | 比纯终端略占内存 | 管理复杂工程、新手入门、多任务协作 |
| **CLI 命令行版**（`claude` / `codex` / `agy` / `hermes` / `grok`） | 对讲机直连特战队员 | 极轻量、最快、易接脚本/CI/SSH 远程服务器 | 零基础对黑框框有点陌生 | 远程服务器排障、批量自动化、高频键盘流 |

> ⚠️ **避坑提醒**：不要纠结“我必须先选出天下第一的工具”！主流工具底层思想 80% 互通（**规则文件 + `/init` + 提示词 + 上下文 + 权限 + 子代理 + MCP**）。先挑 1 个桌面端或 IDE 跑顺，再加一个 CLI，迁移成本极低。

**5 分钟小练习**：盘点你目前电脑最常做的 3 件事（例如学编程教程、改静态网页、整理文档），对照上表给每件事标出最顺手的一种形态。

<details>
<summary>自测题：如果你需要在没有图形界面的远程 Linux 服务器上修 Nginx，优先选哪种形态？</summary>
优先选 <strong>CLI 命令行版</strong>（如 <code>claude</code>、<code>codex</code>、<code>agy</code> 或 <code>hermes</code>），直接通过 SSH 在服务器上交互，无需图形桌面。
</details>

---

### 第 3 课 零基础终端与环境准备（Windows / macOS / Linux）`【零基础必修】`

不管你用哪家 AI Agent，迟早要打开一次终端（Terminal）。别慌，零基础阶段你只需要学会 **6 个动作**。

**核心名词扫盲：**
- **PowerShell（Windows） / Terminal（macOS/Linux）**：打字下命令的窗口。Windows 10/11 按 `Win` 键搜 `PowerShell` 就能开；装了 Windows Terminal 体验更好。
- **Node.js & npm / npx**：很多 Agent CLI（如 Codex、`dsh`）是用 JS/TS 写的，靠 Node.js 运行。`npx` 可以理解为“免安装临时借用工具跑一次”。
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

**5 分钟小练习**：打开终端，运行 `pwd`、`node -v`、`python --version`、`git --version`，记录下哪些已安装、哪些提示“不是内部或外部命令”。

<details>
<summary>自测题：为什么在让 AI Agent 修改任何重要项目前，强烈建议先初始化并提交一次 Git？</summary>
因为 Agent 可能会改错逻辑或误删内容。有 Git 提交作为“存档点”，随时能用 <code>git diff</code> 看它改了什么，用 <code>git restore</code> / <code>git checkout</code> 安全回滚。
</details>

---

### 第 4 课 API Key 到底是什么？申请、计费、额度上限与防账单爆炸`【零基础必修】`

**大白话类比**：
- **网页订阅登录（OAuth）**：像办一张**健身房月卡**，每月固定交钱，在额度内随便练（有 5 小时/每周/每月窗口限流）。
- **API Key（接口密钥）**：像一张**绑定你银行卡的不记名饭卡**——谁拿到这串密码（比如 `sk-...`、`AIza...`），谁就能刷你的卡点菜，按实际吃的量（Token）扣钱！

**新手最容易混淆的三件事：**
1. **月卡 ≠ 饭卡**：你买了 ChatGPT Plus / Claude Pro / Google AI Pro，不代表免费送你无限 API Key 余额！两者通常是**两套独立的计费系统**（具体权益以各家官方最新说明为准）。
2. **输入 + 输出 + 思考全计费**：特别是带“推理/思考（Thinking/Reasoning）”能力的模型，背后看不见的草稿纸 Token 也会计费！
3. **一定要设“硬上限 / 预算告警”**：去各家 Console 后台先开启每月预算上限或只充小额测试金（比如几美元/几十元），防止脚本死循环一夜烧光钱包。

**常用官方 Key 申请入口（请认准官方域名，警惕山寨中转站）：**
- Google Gemini / Antigravity BYOK：`https://aistudio.google.com/`
- Anthropic Claude：`https://console.anthropic.com/`
- OpenAI Codex：`https://platform.openai.com/`
- DeepSeek：`https://platform.deepseek.com/`
- xAI Grok：`https://console.x.ai/`

> ⚠️ **安全铁律（背下来）**：
> - 绝不把真实 API Key **发进公开聊天、截图发群、写死在 `.py`/`.js`/`.html` 里**；
> - 绝不提交到 GitHub / Gitee 等任何仓库（有机器人每秒都在扫全网泄露的 Key，几分钟内就能把你刷爆）；
> - 网上兜售“超低价无限中转 Key / 共享账号”有极高的封号、窃取代码和账单失控风险，生产与学习项目尽量走官方渠道。

**5 分钟小练习**：去你打算使用的 1 家官方平台查看“用量与限额（Usage / Billing / Limits）”页面在哪里，记住**吊销 Key（Revoke/Delete）**按钮的位置。

<details>
<summary>自测题：如果你在写教程或给 AI 贴报错时，不小心把真实 API Key 粘了出来，第一步应该做什么？</summary>
不要指望“删掉那条消息”就安全了！第一步立刻去对应官方后台<strong>吊销（Revoke/Delete）这张旧 Key</strong>，再重新生成一张新 Key，并检查账单有无异常调用。
</details>

---

### 第 5 课 手动配置 API Key 实战（4 种正规方式）`【零基础必修】`

理解了饭卡原理，怎么把饭卡安全地插给 CLI 或桌面端？按安全与常用程度，共有 **4 种正规姿势**：

#### 方式 1：当前终端临时变量（最适合临时测试）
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

#### 方式 2：系统永久环境变量（天天用 CLI 推荐）
```powershell
# Windows PowerShell 写入“用户级”永久环境变量（执行后必须重开终端窗口！）
[System.Environment]::SetEnvironmentVariable("ANTHROPIC_API_KEY", "<YOUR_KEY>", [System.EnvironmentVariableTarget]::User)
```
也可以在 Windows 搜索“编辑系统环境变量 → 环境变量 → 用户变量 → 新建”，图形界面点完点确定再重开终端。

#### 方式 3：项目级 `.env` 文件（仅限支持 `.env` 的框架/工具）
在项目根目录新建 `.env` 存放：
```env
DEEPSEEK_API_KEY=<YOUR_KEY>
```
**强制配套动作**：立刻确认 `.gitignore` 里有一行 `.env`！同时提交一份不含真 Key 的 `.env.example` 给自己或队友当模板：
```env
DEEPSEEK_API_KEY=your_key_here
```

#### 方式 4：桌面端 BYOK / 操作系统凭证库（以 Antigravity 为例）
像 Google Antigravity 这类桌面应用，支持 **BYOK（Bring Your Own Key，自带密钥）**，比明文写配置文件更安全：
- 打开 **Settings → Models & Usage（或 Models → API Keys）**，填入来自 Google AI Studio 的 Gemini API Key；
- **重要**：保存后**必须彻底退出并重启桌面端 App**，路由才会重新初始化；
- 本地安全存储位置：Windows / macOS 存入系统凭证管理器 `antigravity.byok`；Linux 存入仅本人可读的 `~/.config/antigravity/byok-secrets.json`（具体界面随版本微调，以官网最新文档为准）；
- **费用提醒**：一旦启用 BYOK，**自定义 Key 优先级高于套餐默认额度**，每一步（含隐藏推理 Token）都直接计入你的 API 账单；若 Key 余额不足会直接报错，不会自动切回套餐额度。

> ⚠️ **防翻车检查**：当你发现“明明配了 Key 还是报 `401 Unauthorized`”，90% 是这 4 个原因：① 忘了**重开终端/重启 App**；② 变量名拼错（多空格/引号）；③ 复制漏掉了 Key 开头或末尾字符；④ 把甲厂商的 Key 填给了乙厂商的接口。

**5 分钟小练习**：在自己的 PowerShell 或终端里，先用**假字符串** `"demo-test-123"` 走一遍“临时设置 → 打印长度验证 → 关窗口再开确认已消失”的安全演练。

<details>
<summary>自测题：为什么把 <code>.env</code> 写进了 <code>.gitignore</code>，有时 <code>git status</code> 里还是能看见它？</summary>
如果这个 <code>.env</code> 文件在你加进 <code>.gitignore</code> <strong>之前</strong>就已经被 <code>git add</code> 跟踪过，<code>.gitignore</code> 对已跟踪文件无效！必须先用 <code>git rm --cached .env</code> 取消跟踪，并且若曾提交推送过，立即吊销旧 Key。
</details>

---

### 第 6 课 身份与规则文档体系全景：给 AI 发一份《员工手册》`【零基础必修】`

为什么别人用 AI 像请了个十年老兵，你用 AI 像天天重新教实习生？核心区别往往只有一个：**有没有在项目里放“身份与规则文档”！**

**生活类比**：每次你新开一个对话，AI 都是第一天入职。规则文档就是压在他键盘底下的那张 **《岗位手册 + 红线贴士》**——只要他坐下来开工，工具就会自动先读一遍。

**主流工具对应的规则文档速查：**

| 工具 | 项目级规则文档（跟代码走，提交 Git） | 全局个人规则（全电脑通用） | 特色机制 |
| :--- | :--- | :--- | :--- |
| **Google Antigravity** | `AGENTS.md` / `GEMINI.md` / `.agents/rules/*.md` | `~/.gemini/config/` | 单文件规则上限 24 KB，常驻规则共享 20,000 Token 预算，目录向上继承并去重 |
| **Claude Code** | `CLAUDE.md`（及个人本地 `CLAUDE.local.md`） | `~/.claude/CLAUDE.md` | 分层加载：企业 → 全局 → 项目 → 本地覆盖 |
| **OpenAI Codex** | `AGENTS.md` | `~/.codex/AGENTS.md` | 可在 `~/.codex/config.toml` 配 `project_doc_fallback_filenames` 兼容别的文件名 |
| **Cursor** | `.cursor/rules/*.mdc`（取代旧版 `.cursorrules`） | IDE User Rules | 支持 YAML frontmatter 实现 4 种触发模式（Always / Intelligent / Glob / Manual） |
| **Hermes Agent** | 工作区上下文 + 跨会话记忆 | `MEMORY.md` / `USER.md` | 会把成功经验沉淀成可复用 Skill |

**“一份写多处用”的省心建议：**
很多现代工具都认 **`AGENTS.md`** 作为事实上的通用项目约定。如果你同时使用 Antigravity 和 Codex，一份 `AGENTS.md` 就能两边通吃；如果还要用 Claude Code，可以在 `CLAUDE.md` 里只写一句简洁的“核心规范请先遵循根目录 `AGENTS.md`”，避免维护两份互相打架的手册。

> ⚠️ **新手最易踩的坑**：把 500 行公司 Wiki 全塞进 `AGENTS.md`！规则文件太胖有两个坏处：① 每次对话都白烧 Token；② 真正重要的红线（比如“别删原目录”）被废话淹没。记住：**只写“不说它就会犯错”的硬规矩**，详细步骤放进按需加载的 **Skill** 或普通文档里！

**5 分钟小练习**：打开本项目根目录的 `AGENTS.md`，划出 3 条你觉得最能“防 AI 翻车”的硬规矩。

<details>
<summary>自测题：如果某项规范“只有编辑后端接口时才需要看”，放哪里比塞进常驻的 <code>AGENTS.md</code> 更聪明？</summary>
放进按文件匹配触发的规则（如 Cursor 的 <code>.cursor/rules/*.mdc</code> 配 <code>globs</code>）或按需加载的 Skill / 子目录局部规则文档，这样平时做别的事不会浪费 Token 和稀释注意力。
</details>
