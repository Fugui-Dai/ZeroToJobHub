## 阶段一：零基础电脑与 Python 编程启蒙（第 1–9 课）

> 欢迎来到 AI 智能体（AI Agent）工程学习的第一站！别被“编程”“架构”“模型”这些词吓到。这一阶段不假设你写过一行代码，我们会先像教朋友玩电脑一样，把基础工具和 Python 语言的“最小够用工具箱”装进你手里。学完这 9 课，你就能看懂、修改并亲手运行真正的 AI 程序了。

### 第 1 课：到底什么是 AI Agent？（全景图） `【首份工作必学】`

> **一句话记住它**：普通聊天 AI 只会“动嘴皮子”，AI Agent（智能体）则是“长了手脚、能查资料、会自己纠错、把事干完的 AI 同事”。
> **生活打个比方**：你问餐厅前台“明天上海下雨吗？”，他只能凭记忆猜——这是普通聊天 AI；你把任务交给全能助理：“帮我查明天上海天气，如果下雨就顺便改签下午的户外活动并给我发邮件提醒”，他会自己打开天气软件、看日历、发邮件，干完汇报给你——这就是 AI Agent。

#### 这节课你要搞懂什么

- 分清“普通聊天机器人”“固定流程自动化”和“AI Agent”三者的区别。
- 记住 Agent 最核心的工作循环：思考 → 调用工具 → 观察结果 → 再决定下一步。
- 看懂未来整个课程你要一步步搭出来的系统长什么样。

#### 手把手讲解

先看一张全景对比表，用你日常办公的场景来理解：

| 对比维度 | 普通聊天 AI（Chatbot） | 固定流程脚本（Workflow） | AI Agent（智能体） |
| --- | --- | --- | --- |
| 怎么干活 | 你问一句，它答一句 | 严格按程序员写死的 1→2→3 步骤走 | 自己看目标，动态决定先用哪个工具 |
| 能不能碰外部世界 | 不能，只能生成文字 | 能，但只会调预设好的固定接口 | 能，会挑工具查天气、搜文件、写邮件、查数据库 |
| 遇到意外怎么办 | 可能会“一本正经地胡说” | 直接报错停下 | 看懂报错或查到的新结果，换个办法继续试 |
| 常见例子 | 问它“写一首春天的诗” | 每天早上 9 点定时把表格发给老板 | “整理本周客服工单，找出投诉最多的 3 个问题并生成周报草稿” |

那 AI Agent 的“大脑”和“手脚”是怎么配合的呢？它其实一直在跑一个很朴素的小循环（业内常叫 ReAct 循环，意思就是“边想边做”）：

```text
+------------------------------------------------------------+
| 用户目标："查一下北京今天天气，给我穿衣建议"                |
+-----------------------------+------------------------------+
                              |
                              v
+------------------------------------------------------------+
| 1. 大脑思考 (LLM，大语言模型)：                             |
|    "我不知道实时天气，得先调用天气查询工具。"               |
+-----------------------------+------------------------------+
                              |
                              v
+------------------------------------------------------------+
| 2. 伸出手脚 (Tool，工具 / Function，函数)：                 |
|    调用 get_weather(city="北京")                            |
+-----------------------------+------------------------------+
                              |
                              v
+------------------------------------------------------------+
| 3. 观察结果 (Observation)：                                 |
|    工具返回："北京今天 12°C，有小雨，4级北风"               |
+-----------------------------+------------------------------+
                              |
                              v
+------------------------------------------------------------+
| 4. 再想一下：信息够了吗？                                   |
|    - 不够 -> 回到第 1 步继续调用其他工具                    |
|    - 够了 -> 整理成人类能看懂的最终回复！                   |
+------------------------------------------------------------+
```

再往下拆一层，一个能上岗干活的 AI Agent，通常离不开 4 个零件，你可以把它想成一位新入职的实习生：

- **大脑（LLM，Large Language Model，大语言模型）**：负责理解你的话、做推理、写总结。比如 GPT、Claude、DeepSeek、通义千问等。
- **手脚（Tools，工具）**：其实就是我们接下来要用 Python 写的函数——搜网页、读 Excel、查数据库、发飞书消息，全靠它。
- **记事本（Memory，记忆）**：记住刚刚聊过什么（短期记忆），以及公司的产品手册、历史客户资料（长期记忆 / 知识库）。
- **工作流与规矩（Orchestration & Guardrails，编排与护栏）**：规定它什么时候必须先请示老板（比如删数据、转账），防止它干傻事。

#### 本课新词白话卡

- **LLM（大语言模型）**：读过海量文章、超级擅长文字理解和推理的 AI “大脑”。
- **AI Agent（智能体）**：装上了记忆、工具和工作循环，能自主完成多步任务的 AI 系统。
- **Prompt（提示词）**：你发给 AI 的指令或“岗位说明书”。
- **Tool（工具）**：挂在 AI 身上的外部能力，比如“查天气”“查表格”“发邮件”。
- **Workflow（工作流）**：提前规定好顺序的办事流程图。
- **Guardrails（护栏）**：给 AI 设的安全红线，比如“涉及付款必须先让人工确认”。

#### 新手最容易踩的坑

- **把所有事都交给 Agent**：如果一件事步骤 100% 固定（比如每天把 A 表数据加总发给 B），写个普通脚本更便宜、更稳、更不会出错。能用简单流程解决的，别硬上复杂 Agent。
- **以为学 Agent 就是“写提示词”**：提示词只是冰山一角。企业真正花钱招你，是为了让你能用代码把模型、工具、数据库、报错重试、权限安全稳定地接起来。

#### 动笔小练习 & 参考思路

**练习**：打开一张纸或备忘录，想一件你平时觉得最烦的重复工作（比如“整理发票”“挑租房信息”“总结会议纪要”）。按“大脑怎么想 → 需要哪 2 个工具 → 什么情况必须先问你再做”写下 3 行设计。

**参考思路**（以“挑租房信息”为例）：
- 大脑思考：根据预算、通勤时间和朝向给房源打分排序。
- 需要工具：`search_apartments`（搜房源列表）、`calc_commute_time`（算通勤时间）。
- 人工确认红线：可以自动整理表格，但绝对不能擅自联系中介或付定金。

---

### 第 2 课：把电脑调成“能写代码的状态”（VS Code、命令行、路径、虚拟环境） `【首份工作必学】`

> **一句话记住它**：写代码前先收拾好“工作台”——编辑器是桌面，命令行是对讲机，路径是文件门牌号，虚拟环境是互不串味的独立厨房。
> **生活打个比方**：你不会把做川菜的辣椒罐、烘焙的面粉和修自行车的扳手全倒进同一个大盆里。给每个项目开一个“虚拟环境”，就是给每道菜准备一套独立干净的锅碗瓢盆。

#### 这节课你要搞懂什么

- 装好写 Python 必备的两件套：Python 3.11+ 和 VS Code（微软出的免费代码编辑器）——同时给出 **Windows / macOS / Linux** 三套安装方法。
- 学会在 **PowerShell（Windows）** 或 **Terminal（macOS / Linux）** 里查看位置、切换文件夹、新建文件夹。
- 彻底分清“绝对路径”和“相对路径”。
- 会用 `venv` 给项目创建并激活独立的“虚拟环境”。

#### 手把手讲解

**第 1 步：准备两件软件（Windows / macOS / Linux 三选一）**

1. **安装 Python 3.11 或 3.12**（推荐 3.11+，兼容性好、报错提示也更友好）：
   - **Windows 10/11**：去官网下载 Python 安装包，第一页底部**务必勾选 `Add python.exe to PATH`**（把 Python 加进系统通讯录）；也可以在 PowerShell 里用 `winget install Python.Python.3.12`。
   - **macOS**：推荐先装 Homebrew 包管理器，再运行 `brew install python@3.12`（也可以直接下载官网 macOS 安装包，装完终端里一般叫 `python3`）。
   - **Linux（Ubuntu / Debian）**：在终端执行 `sudo apt update && sudo apt install -y python3 python3-venv python3-pip`（**务必带上 `python3-venv`**，否则后面建虚拟环境会报错！其他发行版如 Fedora 用 `dnf`、Arch 用 `pacman`）。
2. **安装 VS Code**（三平台通用免费编辑器）：装好后点左侧四个小方块图标（Extensions，扩展商店），搜并安装官方的 `Python` 扩展。*(macOS 想在终端敲 `code` 命令：在 VS Code 里按 `Cmd + Shift + P`，搜并执行 `Shell Command: Install 'code' command in PATH`。)*

**第 2 步：认识命令行与 5 条保命命令**

命令行（Terminal / 终端）就是不用鼠标点图标，直接打字指挥电脑干活。在 VS Code 顶部菜单点 `Terminal -> New Terminal`（新建终端），Windows 默认打开 PowerShell，macOS 默认打开 zsh，Linux 默认打开 bash。

先试着敲下面几条命令（每次敲完按回车执行）：

```bash
# 1. 看看 Python 装好了没
# Windows 通常用 python；macOS / Linux 通常用 python3
python --version        # Windows
python3 --version       # macOS / Linux

# 2. 看看我当前站在哪个文件夹里（三平台通用）
pwd

# 3. 看看当前文件夹里都有什么东西（三平台通用；看隐藏文件 Windows 用 ls -Force，macOS/Linux 用 ls -la）
ls

# 4. 新建一个叫 my-agent 的练习文件夹（三平台通用）
mkdir my-agent

# 5. 走进这个文件夹（三平台通用）
cd my-agent
```

如果你走错房间想退回上一层文件夹，就敲 `cd ..`（两个英文点代表“上一级”）。注意：英文点、空格一个都不能少，中文全角标点会被电脑当成外星语。

**第 3 步：一眼分清“绝对路径”和“相对路径”**

- **绝对路径（完整门牌号）**：从盘符或根目录开始写死，不管你在哪都能找到。
  - Windows：`C:\Users\小明\my-agent\hello.py`
  - macOS：`/Users/小明/my-agent/hello.py`
  - Linux：`/home/小明/my-agent/hello.py`
- **相对路径（指路说法）**：相对于你“现在站在哪”来找。如果我已经在 `my-agent` 里，那 `hello.py` 就叫 `./hello.py`（`.` 代表当前文件夹，`..` 代表上一级）。

写项目时，尽量用相对路径，这样你的代码发给同事，在别人的电脑上也能照常跑。

**第 4 步：创建并激活虚拟环境（非常重要！）**

以后项目 A 可能要用新版的 AI 工具包，项目 B 只能用旧版。全装在电脑默认大盆里就会打架。所以**每个新项目第一件事就是建虚拟环境**：

```powershell
# 【Windows PowerShell】（确保你在 my-agent 文件夹里）
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

```bash
# 【macOS（zsh）与 Linux（bash）】（确保你在 my-agent 文件夹里）
python3 -m venv .venv
source .venv/bin/activate
```

如果成功了，你会发现命令行最前面多出了一个绿色或白色的 `(.venv)` 标记，就像胸口戴上了工牌：“我现在在这个项目的独立厨房里干活啦！”**激活 `.venv` 后，三平台里面就统一只敲 `python` 和 `pip` 即可**；想退出时敲 `deactivate`。

最后，新建一个测试文件 `hello.py` 并运行它：

```bash
# 在 VS Code 里打开或创建 hello.py（你也可以直接在左侧文件栏右键新建）
code hello.py
```

在 `hello.py` 里写下一行：

```python
print("你好，AI Agent 世界！")
```

保存文件（Windows/Linux 按 `Ctrl + S`，macOS 按 `Cmd + S`），回到终端运行：

```bash
python hello.py
```

看到屏幕印出 `你好，AI Agent 世界！`，恭喜你，你已经是能跑起代码的人了！

#### 本课新词白话卡

- **IDE / 代码编辑器（VS Code）**：专门写代码的“超级记事本”，自带颜色高亮和查错提醒。
- **CLI / 命令行（PowerShell / Terminal）**：用文字指令跟电脑对话的黑色窗口。
- **PATH（环境变量路径）**：电脑用来找程序的“通讯录”。
- **虚拟环境（venv）**：每个项目独享的一套 Python 零件箱，防止不同项目版本打架。
- **依赖 / 包（Package）**：别人提前写好、我们可以直接借来用的 Python 工具箱。

#### 新手最容易踩的坑

- **Windows 激活报错 `无法加载文件...因为在此系统上禁止运行脚本`**：这是 Windows 默认的安全锁。只需在 PowerShell 里执行一次 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`，输入 `Y` 回车，再重新激活 `.venv` 就好了（这是微软官方文档认可的当前用户级设置，安全可控）。
- **Linux（Ubuntu / Debian）建虚拟环境报错 `ensurepip is not available`**：说明漏装了 `python3-venv`，运行 `sudo apt install -y python3-venv`，删掉半成品 `.venv` 后再重新执行 `python3 -m venv .venv`。
- **macOS / Linux 装包装到系统里报 `externally-managed-environment`**：这是新版系统的保护机制，防止你弄乱系统自带 Python。**千万别硬加 `--break-system-packages`**，先创建并激活 `.venv` 再 `pip install`！
- **改了代码却发现没生效**：90% 是忘记保存文件（Windows/Linux `Ctrl + S`，macOS `Cmd + S`）！先看 VS Code 文件标签页右边有没有小圆点。
- **文件夹名字带中文或空格**：尽量用全英文 + 短横线（如 `my-agent`），能省掉后面无数玄学报错。

#### 动笔小练习 & 参考思路

**练习**：在桌面外（比如你的用户目录下）新建文件夹 `stage1-lab`，创建并激活 `.venv`，写一个 `check_env.py`，运行后打印出你当前使用的 Python 版本和路径。

**参考思路**（在 `stage1-lab` 的 `check_env.py` 里写入以下代码并运行 `python check_env.py`）：

```python
import sys  # 导入系统信息工具箱

print("Python 版本：", sys.version)
print("当前解释器路径：", sys.executable)
```

看一眼输出的“当前解释器路径”，如果里面包含 `.venv`，就说明你真的已经站在独立虚拟环境里干活啦！

---

### 第 3 课：Python 入门（一）：变量、类型与 if 判断 `【首份工作必学】`

> **一句话记住它**：变量是“贴了标签的收纳盒”，数据类型是“盒子里装的是啥”，`if` 判断是“看情况走哪条岔路”。
> **生活打个比方**：你整理搬家纸箱，箱子上写 `杯子`（变量名），里面放着 4 个玻璃杯（数据值）。后来你决定“如果今天下雨，就先搬衣柜；否则就搬书架”，这就是 `if` 判断。

#### 这节课你要搞懂什么

- 会用变量存信息，懂得给变量起清晰的名字。
- 分清 Python 最常用的 5 种基本类型：`str`（文字）、`int`（整数）、`float`（小数）、`bool`（真假）、`None`（空）。
- 会用 `f-string` 把文字和变量拼成漂亮的句子（以后写 AI 提示词天天用！）。
- 会用 `if / elif / else` 让程序做决定。

#### 手把手讲解

**第 1 步：变量与 5 种常见数据类型**

新建 `lesson3.py`，照着打一遍然后运行 `python lesson3.py`：

```python
# 变量名 = 值（这里的单个 = 不是数学里的“等于”，而是“把右边放进左边的盒子里”）
agent_name = "小智"       # str（字符串/文字）：必须用引号包起来
max_steps = 5             # int（整数）：不带小数点
temperature = 0.7         # float（浮点数/小数）：常用于控制 AI 说话的“创意度”
is_online = True          # bool（布尔值/开关）：只有 True(真) 和 False(假)，首字母大写
last_error = None         # None（空值）：表示“目前啥都没有”

print(type(agent_name))   # type() 可以查看盒子里装的是什么类型
print(type(max_steps))
print(type(temperature))
print(type(is_online))
print(type(last_error))
```

顺便记住 `str` 和 `int` 不能直接乱加：文字 `"10"` 就像画在纸上的数字，数字 `10` 才能做加减。如果你要把文字转成整数，可以用 `int("10")`；把数字转成文字，用 `str(10)`。

**第 2 步：用 f-string 拼装动态提示词**

在 AI 开发里，我们经常要把用户的名字、问题动态塞进一段提示词模板。Python 里最舒服的写法叫 `f-string`（在引号前面加个字母 `f`，然后用大括号 `{}` 放变量）：

```python
user_name = "阿明"
city = "杭州"
prompt = f"你是一位热情的导游。请用 50 字以内向 {user_name} 推荐 {city} 今天的游玩路线。"
print(prompt)
```

是不是超级直白？以后你看到的 80% 提示词模板，底层就是这么拼出来的。

**第 3 步：用 if / elif / else 做判断**

Agent 干活时必须不断做决定：“用户积分够不够？”“AI 回复有没有超字数？”“要不要叫人类来审核？”在 Python 里全靠 `if`（如果）、`elif`（否则如果）、`else`（都不满足就）：

```python
risk_level = "high"  # 试试改成 "low" 或 "medium" 再运行看看！
user_balance = 120   # 账户余额（元）
cost = 30            # 本次调用花费（元）

# 注意：比较“是不是相等”用两个等号 == ；冒号 : 和下一行的 4 个空格缩进不能漏！
if user_balance < cost:
    print("余额不足，请先充值再调用 AI。")
elif risk_level == "high":
    print("检测到高风险操作（如删文件/转账），暂停并等待人工确认！")
elif risk_level == "medium" and user_balance >= 50:
    print("中等风险，已记录操作日志并自动执行。")
else:
    print("安全操作，直接放行执行！")
```

留意 Python 一个独有的脾气：它**不靠大括号**划分代码块，而是**靠缩进（通常是 4 个空格）**！同一个 `if` 下面的代码，必须往右整齐退 4 格（按一下键盘 `Tab` 键就行）。

你可以把逻辑运算符记成口语：
- `and`（并且）：两边都满足才算真。
- `or`（或者）：只要一边满足就算真。
- `not`（取反）：把真变假，把假变真。

#### 本课新词白话卡

- **变量（Variable）**：带名字的数据盒子，方便后面反复取用。
- **赋值（`=`）与比较相等（`==`）**：一个等号是“存进去”，两个等号是“问它们一样吗”。
- **字符串 / 整数 / 浮点数 / 布尔值 / None**：文字 / 整数 / 小数 / 真假开关 / 空。
- **f-string**：在字符串里用 `{变量名}` 直接挖坑填词的快捷写法。
- **缩进（Indentation）**：代码行首整齐的 4 个空格，用来告诉 Python “哪几行归哪个 `if` 管”。

#### 新手最容易踩的坑

- **把 `==` 写成 `=`**：`if risk_level = "high":` 会直接报错，记住问问题要双等号 `==`。
- **漏写行尾冒号 `:` 或用成中文冒号 `：`**。
- **把 `true` 写成小写**：Python 只认首字母大写的 `True`、`False`、`None`。
- **`input()` 拿到的永远是文字**：如果你写 `age = input("输入年龄：")`，用户敲 `18`，拿到的是文字 `"18"`，要比大小必须先转成 `int(age)`。

#### 动笔小练习 & 参考思路

**练习**：写一个“AI 预算守门员”小程序 `budget_guard.py`：定义变量 `tokens_used`（本次预计消耗的词元数量，先设为 `8000`）和 `is_vip`（是不是 VIP 用户，先设为 `False`）。规则：VIP 超过 `10000` 才提醒，普通用户超过 `5000` 就提醒“预算偏高”，否则打印“正常放行”。

**参考思路**：

```python
tokens_used = 8000
is_vip = False

if is_vip and tokens_used > 10000:
    print("VIP 用户提醒：本次消耗较大，请确认。")
elif (not is_vip) and tokens_used > 5000:
    print("普通用户提醒：预算偏高，建议精简提问内容。")
else:
    print(f"正常放行！预计消耗 {tokens_used} tokens。")
```

---

### 第 4 课：Python 入门（二）：列表、字典与循环 `【首份工作必学】`

> **一句话记住它**：列表（`list`）是“排队领号的长凳”，字典（`dict`）是“按标签查词的通讯录”，循环（`for` / `while`）是“不用复制粘贴、让电脑重复干活的传送带”。
> **生活打个比方**：你去银行排队，1 号、2 号、3 号按顺序坐着——这就是列表；你在手机里搜“妈妈”直接拿到她的电话号码，不用一个个翻——这就是字典；保洁阿姨把整排 100 张桌子逐张擦一遍——这就是 `for` 循环。

#### 这节课你要搞懂什么

- 会用列表存一组有顺序的东西（比如 Agent 的多条对话记录）。
- 会用字典存成对的“键: 值”信息（比如一条消息的 `role` 角色和 `content` 内容——这就是 AI 接口的真实格式！）。
- 会用 `for` 循环批量处理列表里的每一条数据，用 `while` 循环跑“直到完成才停”的 Agent 主循环。
- 认识一下程序员超爱的简写：“列表推导式”。

#### 手把手讲解

**第 1 步：列表（list）——按顺序排好队**

新建 `lesson4.py`。先记住一个程序员世界的怪规矩：**数数永远从 `0` 开始**（第 1 个元素下标是 `0`）。

```python
tools = ["搜索网页", "读取文件", "发送邮件"]  # 用方括号 [] 表示列表

print("第一个工具：", tools[0])       # 输出：搜索网页
print("最后一个工具：", tools[-1])    # -1 是倒数第一个的偷懒写法！

tools.append("查询数据库")            # 往队尾加一个新工具
print("现在共有工具数量：", len(tools)) # len() 数总数
print("完整列表：", tools)
```

**第 2 步：字典（dict）——AI 对话记录的真面目**

几乎所有大模型接口（OpenAI、DeepSeek、通义千问）收发的消息，长相都是**“列表套字典”**！请一定把下面这段看熟：

```python
# 一条消息就是一个字典，用大括号 {} 包起来，里面是 "键(key): 值(value)"
msg = {
    "role": "user",
    "content": "帮我把昨天的会议纪要总结成 3 条待办"
}

print("说话人：", msg["role"])
print("如果键可能不存在，安全取法：", msg.get("timestamp", "未记录时间"))

# 修改和新增字段很简单
msg["tokens"] = 24
print("更新后的消息：", msg)
```

用 `.get("键名", 默认值)` 查字典比 `msg["键名"]` 更安全——万一键不存在，它不会让程序崩溃，而是乖乖给你默认值。

**第 3 步：for 循环——批量过一遍**

```python
# 真实的对话历史：一个列表，里面装着好几个字典
messages = [
    {"role": "system", "content": "你是一个严谨的办公助手。"},
    {"role": "user", "content": "帮我查上海天气。"},
    {"role": "assistant", "content": "上海今天晴，20°C。"},
]

for index, item in enumerate(messages, start=1):  # enumerate 顺便帮我们编个从 1 开始的号
    print(f"第 {index} 条 | {item['role']} 说：{item['content']}")

# 小彩蛋：列表推导式（一行代码从旧列表挑出想要的东西）
user_texts = [item["content"] for item in messages if item["role"] == "user"]
print("所有用户说过的话：", user_texts)
```

**第 4 步：while 循环——Agent 干活的心跳**

`for` 适合“知道有几件事”的情况；`while` 适合“不知道要试几次，直到条件满足或达到上限才停”——比如 AI Agent 的循环！

```python
step = 0
max_steps = 4
task_done = False

while (not task_done) and (step < max_steps):
    step += 1  # 等价于 step = step + 1
    print(f"第 {step} 步：Agent 正在思考并调用工具...")
    if step == 3:
        task_done = True
        print("拿到足够信息，任务完成！")

if not task_done:
    print("达到最大步数限制，为防死循环烧钱，已强制停止。")
```

看！以后写任何 Agent，一定要加 `max_steps`（最大步数上限），就像给扫地机器人定“最多工作 60 分钟”，防止它卡在墙角一直转圈把你钱包烧光。

#### 本课新词白话卡

- **列表（`list`）**：用 `[]` 包起来的有顺序集合，第 1 个元素的编号是 `0`。
- **字典（`dict`）**：用 `{}` 包起来的“标签: 内容”配对本，查东西极快。
- **嵌套（Nested）**：列表里装着字典，字典里又装着列表——真实业务数据几乎都长这样。
- **遍历 / `for` 循环**：把集合里的每一项按顺序拿出来处理一遍。
- **`while` 循环**：只要条件还是 `True`，就一直重复执行，必须记得设退出条件。
- **列表推导式**：把简单的 `for` + `if` 筛选浓缩成一行方括号写法。

#### 新手最容易踩的坑

- **下标越界 `IndexError`**：列表只有 3 个东西，编号只有 `0, 1, 2`，去取 `tools[3]` 就会报错。
- **查不存在的键 `KeyError`**：用 `dict["不存在"]` 会崩，不确定有没有时记得用 `dict.get("键", 默认值)`。
- **`while` 忘记更新条件导致死循环**：窗口一直疯狂刷屏停不下来？别慌，按键盘 `Ctrl + C` 强行刹车！
- **一边 `for` 遍历列表，一边删减它**：很容易漏掉元素，如果要过滤，建议建个新列表或用列表推导式。

#### 动笔小练习 & 参考思路

**练习**：模拟一份客服工单列表 `tickets`（包含 3 个字典，每个有 `"title"` 标题和 `"urgent"` 是否紧急）。写一段代码：只把紧急工单挑出来打印，并统计一共有几条紧急工单。

**参考思路**：

```python
tickets = [
    {"title": "登录页面白屏", "urgent": True},
    {"title": "建议增加夜间模式", "urgent": False},
    {"title": "客户付款后未开通会员", "urgent": True},
]

urgent_tickets = [t for t in tickets if t["urgent"]]
for t in urgent_tickets:
    print("紧急待处理：", t["title"])
print("紧急工单总数：", len(urgent_tickets))
```

---

### 第 5 课：Python 入门（三）：函数、类与报错处理 `【首份工作必学】`

> **一句话记住它**：函数（`def`）是“能反复按的快捷按钮”，类（`class`）是“画好的设计图纸”，`try/except` 是“给程序系上的安全气囊”。
> **生活打个比方**：你每次泡咖啡都得磨豆、烧水、倒奶太累了，买台咖啡机（函数）——放进去豆子（参数），按一下就出咖啡（返回值）；而工厂制造咖啡机的设计图纸就是类（`class`），按图纸造出的那台摆你桌上的机器叫对象（`instance`）。

#### 这节课你要搞懂什么

- 学会把重复代码打包成函数，搞懂参数、默认值和 `return` 返回值。
- 读懂并能写最基础的 `class`（类）——因为后面所有 AI 框架里到处都是 `agent = Agent(...)` 这种写法。
- 学会用 `try / except` 优雅接住报错，不让一个网络抖动毁掉整个程序。

#### 手把手讲解

**第 1 步：函数——造一个可以挂给 AI 的“工具”**

新建 `lesson5.py`。还记得第 1 课说的吗？AI Agent 的“手脚（工具）”，本质上就是 Python 函数！

```python
# def = define（定义函数）；city 是必填参数，unit 是带默认值的可选参数
def get_weather(city, unit="℃"):
    """查询指定城市的天气（三引号里写的是函数说明书，AI 未来就靠它看懂工具！）"""
    fake_db = {"北京": 12, "上海": 20, "广州": 26}
    temp = fake_db.get(city)
    if temp is None:
        return f"暂时查不到 {city} 的天气"
    return f"{city}当前气温：{temp}{unit}"

# 调用函数：拿返回值存进变量
result1 = get_weather("北京")
result2 = get_weather("上海", unit="摄氏度")
print(result1)
print(result2)
```

特别注意 `print` 和 `return` 的区别：`print` 只是把字打印到屏幕上给你看，程序后续拿不到；`return` 才是真的把结果“递回给调用它的人（或 AI 大脑）”。

**第 2 步：类（class）——造一个有记忆的“迷你 Agent 员工”**

为什么光有函数还不够？因为函数干完活就忘了刚才发生过什么。类可以把“数据（记事本）”和“行为（动作）”打包到同一个员工身上：

```python
class MiniAgent:
    # __init__ 是“入职初始化方法”，造员工时自动运行一次
    # self 就是“我这个员工自己”，用来存属于我自己的记事本
    def __init__(self, name):
        self.name = name
        self.memory = []  # 每个 Agent 实例都有自己独立的记事本

    def remember(self, note):
        self.memory.append(note)
        return f"[{self.name}] 已记下：{note}"

    def show_memory(self):
        return f"[{self.name}] 当前共记住 {len(self.memory)} 条：{self.memory}"

# 按图纸造出两个互不干扰的员工（实例化）
bot_a = MiniAgent("客服小美")
bot_b = MiniAgent("财务小王")

print(bot_a.remember("用户张先生偏好微信联系"))
print(bot_b.remember("报销需附电子发票"))
print(bot_a.show_memory())
print(bot_b.show_memory())
```

以后看到第三方库写 `client = OpenAI(...)`、`response = client.chat.completions.create(...)`，你就秒懂了：`OpenAI` 是图纸，`client` 是造出来的员工，点号 `.` 后面就是让它执行的动作！

**第 3 步：try / except——别让一个小意外掀翻整张桌子**

调 AI 接口、读网络、转数字，随时可能翻车。不加保护，程序当场红字崩溃；加上 `try / except`，就能稳稳接住错误并给出一句人话反馈：

```python
def safe_divide(total, count):
    try:
        # 放“可能出事”的代码
        return total / count
    except ZeroDivisionError:
        # 只精准接住“除以零”这种错误，绝不瞎吞所有错误！
        return "出错啦：除数不能为 0，请检查人数。"
    except TypeError:
        return "出错啦：请输入数字，而不是文字。"

print(safe_divide(100, 4))
print(safe_divide(100, 0))
print(safe_divide(100, "五"))
```

#### 本课新词白话卡

- **函数（Function / `def`）**：一段起好名字、可反复调用的办事步骤。
- **参数（Parameter）与返回值（Return）**：放进机器的原料，和机器吐出来的成品。
- **类（Class）与实例（Instance）**：图纸与按图纸造出来的具体东西。
- **`self`**：类里面用来指代“当前这个具体对象自己”的代词。
- **异常（Exception）与 `try/except`**：程序运行时的意外状况，以及专门用来接住意外的安全垫。

#### 新手最容易踩的坑

- **函数里只 `print` 不 `return`**：你在外面写 `ans = my_func()`，结果打印出来 `ans` 居然是 `None`！要让别人拿到结果，必须 `return`。
- **随手写光秃秃的 `except:`**：什么错误都吞掉假装没事，以后代码出 Bug 你连死在哪都不知道！尽量写明具体错误类型，或至少把 `except Exception as e:` 的 `e` 打印出来。
- **写类时忘记参数里的 `self`**：Python 会报 `takes 1 positional argument but 2 were given`，十有八九就是方法括号里漏写了 `self`。

#### 动笔小练习 & 参考思路

**练习**：写一个 `CalculatorTool`（计算器工具类），给它一个 `add(self, a, b)` 方法和一个带保护的 `divide(self, a, b)` 方法；再加一个 `history` 列表，每次成功计算就把算式记录下来。

**参考思路**：

```python
class CalculatorTool:
    def __init__(self):
        self.history = []

    def add(self, a, b):
        res = a + b
        self.history.append(f"{a} + {b} = {res}")
        return res

    def divide(self, a, b):
        try:
            res = a / b
            self.history.append(f"{a} / {b} = {res}")
            return res
        except ZeroDivisionError:
            return "错误：除数不能为 0"

calc = CalculatorTool()
print(calc.add(12, 8))
print(calc.divide(10, 0))
print("历史记录：", calc.history)
```

---

### 第 6 课：文件操作、正则表达式与“不怕英文报错/文档” `【首份工作必学】`

> **一句话记住它**：`pathlib` + `json` 帮 Agent 稳稳读写文件，正则表达式（regex）是“超级找字放大镜”，而读英文报错其实只要看“最后一行 + 文件行号”。
> **生活打个比方**：以前用记事本手动翻 100 份合同抄手机号会眼花；正则表达式就像你给电脑一张“找字模具”（比如 `1 开头后面跟 10 个数字`），一眨眼全帮你挑出来。至于英文报错，它其实不是骂你，而是快递员在门外大喊“第几行送错啦”！

#### 这节课你要搞懂什么

- 用现代写法 `pathlib.Path` 和 `with open(...)` 安全读写纯文本和 JSON 文件（告别乱码！）。
- 用几条最常用的正则表达式提取邮箱、手机号或日志里的关键词。
- 掌握“3 秒看懂英文报错（Traceback）”和“读英文官方文档”的偷懒秘籍。

#### 手把手讲解

**第 1 步：现代文件读写（永远记住加 `encoding="utf-8"`）**

在 Windows 上，如果不写 `encoding="utf-8"`，读中文文件很容易变成一堆“锟斤拷”乱码。另外用 `with` 打开文件，就像进图书馆借书自动登记归还，哪怕中途报错也会自动关文件：

```python
from pathlib import Path
import json

# 1. 用 Path 拼接路径，Windows(\) 和 Mac/Linux(/) 全自动兼容！
data_dir = Path("demo_data")
data_dir.mkdir(exist_ok=True)  # 文件夹不存在就自动建一个

# 2. 写纯文本文件
note_path = data_dir / "note.txt"
note_path.write_text("第一条知识：退款需在 7 天内申请。\n", encoding="utf-8")

# 3. 写 JSON 文件（AI 项目里存配置、存记忆、存接口数据最常用的格式）
config_path = data_dir / "agent_config.json"
config = {"name": "客服小智", "max_steps": 5, "tools": ["查订单", "查政策"]}
with open(config_path, "w", encoding="utf-8") as f:
    # ensure_ascii=False 让中文正常显示，不要变成 \u5ba2\u670d 这种暗号
    json.dump(config, f, ensure_ascii=False, indent=2)

# 4. 读回 JSON 文件，变回 Python 字典
with open(config_path, "r", encoding="utf-8") as f:
    loaded = json.load(f)
print("读出的配置：", loaded["name"], loaded["tools"])
```

**第 2 步：正则表达式（Regex）——不用死背，先会查 4 个符号**

Regex（Regular Expression，正则表达式）就是“按规律找文字的模板”。入门只需要记住这 4 个高频符号：

| 符号 | 白话意思 | 例子 |
| --- | --- | --- |
| `\d` | 任意 1 个数字（0–9） | `\d{4}` 表示连续 4 个数字（比如年份 `2026`） |
| `\w` | 字母、数字或下划线 | `\w+` 表示一串单词字符 |
| `.` 和 `+` / `*` | `.` 是几乎任意字符，`+` 是 1 个以上，`*` 是 0 个以上 | `订单号：\d+` 找所有订单号 |
| `r"..."` | Python 原始字符串，告诉它“别乱解释里面的反斜杠 `\`” | 写正则时前面永远加个 `r` |

```python
import re

text = "客户李雷电话 13812345678，订单号 #OD-90421，邮箱 lilei@example.com。"
# \b 表示词边界，避免把一长串数字截断误认
phones = re.findall(r"\b1\d{10}\b", text)
order_ids = re.findall(r"OD-\d+", text)
emails = re.findall(r"[\w.-]+@[\w.-]+\.\w+", text)

print("手机号：", phones)
print("订单号：", order_ids)
print("邮箱：", emails)
```

以后遇到复杂的正则（比如身份证号、日期格式），不用自己憋，直接问 AI “帮我写个匹配 XX 的 Python 正则并附测试用例”，你只需要能看懂、会测试就行！

**第 3 步：3 秒破译英文报错（Traceback）**

新手看到满屏红字就慌，其实 **Python 的报错是从下往上读的**：

```text
Traceback (most recent call last):
  File "lesson6.py", line 12, in <module>    <-- 第 2 眼看这里：哪份文件、第几行出事了
    print(user["age"])
          ~~~~^^^^^^^
KeyError: 'age'                              <-- 第 1 眼看最后一行：到底犯了什么错！
```

高频英文报错翻译卡（背下来一半就不怕红字了）：
- `SyntaxError`：语法拼写错误（漏冒号、括号没成对、用了中文标点）。
- `IndentationError`：缩进没对齐（有的 4 格有的 2 格）。
- `NameError`：变量名打错字，或还没定义就先用了。
- `ModuleNotFoundError`：包没装，或者忘了激活 `.venv` 虚拟环境！
- `KeyError` / `IndexError`：字典没这个键 / 列表编号超出范围。
- `TypeError`：类型对不上（比如拿文字去除以数字）。

看英文官方文档也一样：别从头到尾像小说一样翻译！只找 3 样东西：**Quickstart（快速上手代码块）**、**Parameters（参数表）**、**Examples（示例）**，不懂的长段先用浏览器整页翻译对照看，慢慢常用词就认识了。

#### 本课新词白话卡

- **UTF-8**：全世界通用的文字编码标准，读写中文文件必写 `encoding="utf-8"`。
- **JSON**：长得几乎和 Python 字典/列表一模一样的数据交换格式，是 AI 接口的“普通话”。
- **`pathlib`**：Python 自带的现代路径工具，用 `/` 拼路径就能跨平台通用。
- **正则表达式（Regex）**：用简短符号描述文字规则、用来批量查找或校验的工具。
- **Traceback（报错回溯）**：红字报错信息，记住“先看最后一行定罪名，再往上看行号找案发现场”。

#### 新手最容易踩的坑

- **忘写 `encoding="utf-8"` 或 `ensure_ascii=False`**：Windows 读写中文极易乱码或变成 `\uXXXX` 暗号。
- **把文件名起成 `json.py` 或 `re.py`**：这会“遮盖”住 Python 自带的工具箱，导致 `import json` 突然报错！永远别拿标准库名字当自己的文件名。
- **报错不读全文只截一半去问人**：以后问 AI 或同事，把**完整的报错最后几行 + 对应的那几行代码**一起贴过去，解决速度快十倍。

#### 动笔小练习 & 参考思路

**练习**：把一段包含 2 个订单号的客服消息存到 `demo_data/msg.txt`（UTF-8 编码），再读回来用正则提取所有 `OD-` 开头的订单号，把结果以列表形式保存成 `demo_data/orders.json`。

**参考思路**：

```python
from pathlib import Path
import json
import re

base = Path("demo_data")
base.mkdir(exist_ok=True)
(base / "msg.txt").write_text("退货 OD-10086，换货 OD-20099。", encoding="utf-8")

raw = (base / "msg.txt").read_text(encoding="utf-8")
orders = re.findall(r"OD-\d+", raw)

with open(base / "orders.json", "w", encoding="utf-8") as f:
    json.dump({"orders": orders}, f, ensure_ascii=False, indent=2)
print("已提取并保存：", orders)
```

---

### 第 7 课：Git 与 GitHub（代码“后悔药”与绝不泄露密钥） `【首份工作必学】`

> **一句话记住它**：Git 是装在你电脑里的“代码时光机”，GitHub 是把时光机备份到云端并和同事协作的“共享网盘”。
> **生活打个比方**：你写毕业论文一定干过这种事：`论文_最终版.docx`、`论文_真的最终版.docx`、`论文_打死不改版.docx`……Git 让你永远只维护一个文件夹，但随时能一键“存个档”，改崩了随时一键“读档重生”！

#### 这节课你要搞懂什么

- 理解 Git 的 3 个格子：工作区 → 暂存区 → 本地仓库。
- 学会日常高频的 6 条 Git 命令，敢放心大胆地改代码。
- 学会写 `.gitignore` 文件，**死守绝不上传 `.env` 密钥和 `.venv` 的安全铁律**！

#### 手把手讲解

先看一张图，彻底明白 Git 为什么每次都要 `add` 再 `commit`：

```text
+------------------+    git add     +------------------+   git commit   +------------------+
| 工作区 (桌面上)   | -------------> | 暂存区 (打包箱)   | -------------> | 本地仓库 (保险柜) |
| 你正在修改的文件   |                | 挑好这次要存哪些  |                | 贴上标签永久存档  |
+------------------+                +------------------+                +--------+---------+
                                                                                 |
                                                                       git push  | (上传备份)
                                                                                 v
                                                                        +------------------+
                                                                        | GitHub 云端仓库   |
                                                                        +------------------+
```

**第 1 步：装好 Git 后做一次自我介绍**

在 PowerShell（Mac/Linux 终端同理）里运行下面两行（把名字和邮箱换成你自己的）：

```powershell
git --version
git config --global user.name "你的英文或拼音名字"
git config --global user.email "你的邮箱地址"
```

**第 2 步：在项目文件夹里建好 `.gitignore`（护身符！）**

在你项目根目录新建一个名字就叫 `.gitignore` 的文件（前面有个英文点），写入：

```text
# 绝对不要上传虚拟环境（几百 MB，别人电脑上也跑不了）
.venv/
# 绝对不要上传存放 API Key（密钥/密码）的文件！
.env
# Python 自动生成的缓存垃圾
__pycache__/
*.pyc
```

以后只要接入大模型 API，你都会拿到一串类似密码的 `API Key`（调用要花真金白银！）。**永远把它放进 `.env` 文件，并且把 `.env` 写进 `.gitignore`！** 绝对不要直接写死在 `.py` 代码里上传到 GitHub。

**第 3 步：走一遍日常存档 6 件套**

```powershell
# 1. 初始化当前文件夹，开启时光机（一个项目只需要执行一次）
git init

# 2. 看看现在有哪些文件被修改了、有没有漏掉不该传的东西（最常用的体检命令！）
git status

# 3. 把改动放进暂存打包箱（"." 表示当前所有没被忽略的改动）
git add .

# 4. 正式存档，并写一句人话说明这次干了啥
git commit -m "完成第一版天气查询工具"

# 5. 查看历史存档记录（--oneline 让每条只占一行，非常清爽）
git log --oneline

# 6. 想开一条“平行宇宙”试新功能，不弄坏主线？（分支）
git checkout -b feat-add-memory
```

等你注册好 GitHub 并在网页新建一个空仓库后，按页面提示把本地仓库连上云端，以后只要 `git push` 就能把代码备份上去；想把别人的开源项目拉到自己电脑，就用 `git clone <仓库地址>`。

万一改崩了想反悔：
- 还没 `add`、只是某个文件改乱了：先用 `git diff` 看看改了啥，确认不要了再用 `git restore 文件名` 还原。
- 千万记住：做危险回退操作前，先用 `git status` 看一眼，不确定就新建个备份文件夹再操作！

#### 本课新词白话卡

- **Git**：安装在本机的免费版本控制工具（代码时光机）。
- **GitHub**：托管 Git 仓库的云端网站，也是程序员展示作品集的名片。
- **Commit（提交）**：一次正式的代码存档点，附带一句修改说明。
- **Branch（分支）**：从主线分出来的“平行测试线”，改好了再合并回去。
- **`.gitignore`**：一份“忽略名单”，告诉 Git 哪些文件绝不存档、绝不上传。
- **API Key（密钥）**：调用付费 AI 模型的“银行卡密码”，一旦泄露会被别人盗刷账单！

#### 新手最容易踩的坑

- **把 `.env` 密钥传上了 GitHub**：网络上有专门的扫描机器人，**几秒钟**就会抓走你公开仓库里的 Key 去盗刷！一旦不小心泄露，别光想着删代码（历史记录里还在！），必须**立刻去 AI 平台后台作废旧 Key 并重新生成**。
- **没配 `.gitignore` 就 `git add .`**：把几千个 `.venv` 文件全塞进仓库，卡死不说，上传还一直失败。每次 `commit` 前顺手敲一下 `git status` 检查一遍，能救命！
- **存档说明全写 `update` 或 `111`**：三天后你自己都不知道哪个存档是干嘛的。养成习惯写清楚：“修复预算判断 bug”“新增 JSON 读取功能”。

#### 动笔小练习 & 参考思路

**练习**：在你第 2 课建的 `stage1-lab` 文件夹里，先创建 `.gitignore`（忽略 `.venv/` 和 `.env`），再建一个写着 `OPENAI_API_KEY=假密钥测试` 的 `.env` 文件，执行 `git init` 和 `git status`，确认 `.env` 和 `.venv` **没有**出现在待提交列表里，然后完成第一次 `commit`。

**参考思路**：执行 `git status` 时，如果你只看到 `.gitignore`、`check_env.py` 等代码文件，而看不到 `.env` 和 `.venv`，就说明护身符生效了！之后依次执行 `git add .`、`git commit -m "初始化阶段一练习项目"`、`git log --oneline` 看到一条存档记录即通关。

---

### 第 8 课：给数据定规矩（类型标注、Pydantic 与 ruff 代码规范） `【首份工作必学】`

> **一句话记住它**：类型标注是“给盒子贴成分表”，Pydantic（v2）是“自带安检门的翻译官”，`ruff` 是“帮你把代码整理干净的自动扫地机”。
> **生活打个比方**：AI 大模型有时候很调皮，你让它返回数字 `20`，它可能返回文字 `"二十"` 或者干脆漏掉字段。Pydantic 就像机场安检门——数据必须符合你画的表格格式才能放行进程序，不合格当场拦住并告诉你哪一项不对！

#### 这节课你要搞懂什么

- 学会给函数参数和返回值写“类型标注”（Type Hints），让 VS Code 自动提醒你哪里写错了。
- 学会用 **Pydantic v2** 定义“结构化数据图纸”，自动校验并转换数据（后面做 Agent 工具调用和结构化输出天天要用！）。
- 会用 `ruff` 一键检查并格式化代码，让新手写出的代码也像老手一样清爽。

#### 手把手讲解

**第 1 步：在 `.venv` 里安装 Pydantic v2 和 ruff**

确认命令行前面有 `(.venv)` 标记，然后运行：

```powershell
pip install "pydantic>=2.0" ruff
```

**第 2 步：类型标注（Type Hints）——贴给队友和 AI 看的说明书**

Python 本来允许你往盒子里乱塞东西，但加上类型标注后（比如 `name: str`、`age: int`），代码瞬间清晰十倍，AI 框架还能直接读懂你的参数要求：

```python
# 参数后面的 : str / : int 和箭头 -> str 就是类型标注
# str | None 是 Python 3.10+ 的现代写法，表示“文字，或者空值 None”
def make_greeting(name: str, count: int = 1, title: str | None = None) -> str:
    prefix = f"{title} " if title else ""
    return f"你好，{prefix}{name}！" * count

print(make_greeting("小美", title="工程师"))
```

注意：Python 本身不会强行拦住你传错类型（它只是贴标签提示）；想要**真正拦住坏数据**，就得请出 Pydantic v2！

**第 3 步：Pydantic v2——AI 时代的“数据安检门”**

假设我们让 AI 分析一条客服工单，希望它返回固定格式。新建 `lesson8.py` 运行试试：

```python
from pydantic import BaseModel, Field, ValidationError

# 继承 BaseModel，就画出了一张带自动安检功能的表格图纸
class TicketResult(BaseModel):
    title: str = Field(description="工单简短标题")
    priority: int = Field(ge=1, le=5, description="紧急程度，必须是 1 到 5 的整数")
    tags: list[str] = Field(default_factory=list, description="分类标签列表")

# 情况 1：合法数据（甚至 "4" 这种数字文字，Pydantic 还能贴心地帮你转成整数 4！）
good_raw = {"title": "无法支付", "priority": "4", "tags": ["账单", "紧急"]}
ticket = TicketResult.model_validate(good_raw)  # v2 新写法：model_validate
print("校验通过：", ticket)
print("转回普通字典：", ticket.model_dump())   # v2 新写法：model_dump

# 情况 2：AI 抽风给了坏数据（priority=99 超范围了！）
bad_raw = {"title": "页面卡顿", "priority": 99}
try:
    TicketResult.model_validate(bad_raw)
except ValidationError as err:
    print("安检门拦下了坏数据：\n", err)
```

你甚至可以打印 `TicketResult.model_json_schema()`，看看 Pydantic 自动生成的那份 JSON 说明书——未来大模型正是靠读这份说明书，才知道应该给你吐出什么格式！

**第 4 步：ruff——一秒把代码整理得漂漂亮亮**

写完代码后，在终端敲两行（假设文件叫 `lesson8.py`）：

```powershell
# 检查有没有未使用变量、写错规范等小毛病（加 --fix 还能自动修！）
ruff check lesson8.py

# 自动把空格、换行、引号整理成专业工程师风格
ruff format lesson8.py
```

#### 本课新词白话卡

- **类型标注（Type Hints）**：写在变量和函数上的类型标签，如 `city: str`。
- **Pydantic v2**：Python 最火的数据校验库，定义 `BaseModel` 后自动检查字段类型和取值范围。
- **结构化输出（Structured Output）**：不让 AI 吐一堆乱七八糟的聊天文字，而是吐出规整的 JSON 数据。
- **JSON Schema**：用标准 JSON 格式写出来的“数据填写说明书”。
- **`ruff`**：超快的 Python 代码体检和自动排版工具。

#### 新手最容易踩的坑

- **照搬网上的旧教程用了 Pydantic v1 写法**：如果你看到 `.dict()`、`.parse_obj()`、`@validator`，那是老版本 v1 的写法！在 Pydantic v2 里要分别用 `.model_dump()`、`.model_validate()`、`@field_validator`。
- **直接把可变空列表写成默认值**：在 Pydantic 的 `Field` 里，空列表推荐写 `Field(default_factory=list)` 而不是 `= []`，这样更安全、也不会踩到多个对象共用同一个默认列表的陷阱（下一课还会细讲）。
- **以为类型标注会自动报错**：单纯写 `def f(x: int):`，运行 `f("哈哈")` 时 Python 默认是不会拦你的；需要运行时强制安检，请用 Pydantic。

#### 动笔小练习 & 参考思路

**练习**：用 Pydantic v2 定义一个 `WeatherRequest`（天气查询请求）模型，包含：`city`（城市名，必填文字，至少 2 个字 `min_length=2`）、`days`（查询几天，整数，默认 `1`，范围 `1` 到 `7`）。分别用一组正确数据和一组 `days=30` 的错误数据测试它，最后跑一遍 `ruff check` 和 `ruff format`。

**参考思路**：

```python
from pydantic import BaseModel, Field, ValidationError

class WeatherRequest(BaseModel):
    city: str = Field(min_length=2, description="城市名称")
    days: int = Field(default=1, ge=1, le=7, description="未来查询天数")

print(WeatherRequest.model_validate({"city": "成都"}))
try:
    WeatherRequest.model_validate({"city": "成都", "days": 30})
except ValidationError as e:
    print("成功拦截非法天数：", e.error_count(), "处错误")
```

---

### 第 9 课：Python 高频坑与代码设计直觉（深浅拷贝、生成器、GIL、设计模式） `【加分进阶】`

> **一句话记住它**：这一课是帮你避开“隐蔽虫子”的防坑地图——分清“复印一份还是共用同一张”，学会“流式一口一口吃数据”，并听懂面试里常聊的 GIL 与极简设计模式。
> **生活打个比方**：你把一份在线共享文档的链接发给朋友（赋值/浅拷贝），他改了一个字，你这边也跟着变；如果把文档另存为新文件再发（深拷贝），他随便涂改都不影响你。生成器呢，就像吃回转寿司——做好一盘端一盘（省内存），而不是非要一次摆满 1 万盘才让你动筷子！

#### 这节课你要搞懂什么

> 本课标为 `【加分进阶】`：第一遍学如果觉得某个概念有点抽象，完全可以先“混个脸熟”，等后面写到流式对话和并发请求时再回来翻，会恍然大悟！

- 搞懂“赋值 / 浅拷贝 / 深拷贝”和“可变默认参数”这两个 Python 经典暗坑。
- 看懂生成器（`yield`）为什么是大模型“逐字吐出回复（流式输出）”的背后功臣。
- 用大白话记住什么是 **GIL（全局解释器锁）**，以及什么时候该选异步/多线程/多进程。
- 认识 2 个在 AI Agent 代码里最常见的“设计套路”（策略模式与工厂模式）。

#### 手把手讲解

**第 1 步：赋值、浅拷贝 vs 深拷贝（为什么改 B 会误伤 A？）**

在 Python 里，列表和字典是“可变”的。直接写 `b = a`，其实只是给同一张纸贴了两个名字！

```python
import copy

# 模拟 Agent 的配置：里面套了一个列表（嵌套数据）
template = {"name": "助手", "tools": ["搜索"]}

alias = template                  # 仅仅多贴了个标签（同一个东西！）
shallow = template.copy()         # 浅拷贝：外层复制了，内层列表还共用！
deep = copy.deepcopy(template)    # 深拷贝：里里外外全复印了一份，彻底独立！

alias["tools"].append("计算器")
print("原模板也被改了！", template["tools"])   # ['搜索', '计算器']
print("浅拷贝也被牵连！", shallow["tools"])    # ['搜索', '计算器']
print("深拷贝稳如泰山：", deep["tools"])       # ['搜索']
```

还有个兄弟暗坑叫“可变默认参数”：**永远不要写 `def add_msg(msg, history=[])`**！因为那个 `[]` 只在定义函数时创建一次，所有调用者会共用同一个“记事本”导致客户数据串台！正确写法是 `history=None`，在函数里面写 `if history is None: history = []`。

**第 2 步：生成器（`yield`）——一口一口吐数据的魔法**

如果 AI 要生成 1000 个字，或者你要读取一个 5GB 的超大日志文件，一次全塞进内存电脑会卡爆。生成器用 `yield` 替代 `return`，每次“吐”出一小段就暂停等你来拿下一段：

```python
def fake_llm_stream(answer: str):
    """模拟大模型逐字流式吐出回复"""
    for char in answer:
        yield char  # 吐出当前这个字，然后原地暂停，等下一轮再来要

# 像普通列表一样用 for 接住它，但内存中永远只存着当下这一个字！
for chunk in fake_llm_stream("你好，我是流式输出的 AI！"):
    print(chunk, end="", flush=True)  # end="" 不换行，像打字机一样连起来
print()
```

**第 3 步：大白话搞懂 GIL（为什么调 AI 可以同时发很多请求？）**

**GIL（Global Interpreter Lock，全局解释器锁）**是 Python 解释器里的一个历史规则：同一时刻，一个 Python 进程里只允许一个线程执行 Python 计算代码。

别背概念，看表秒懂你写 AI 程序时该怎么办：

| 任务类型 | 典型场景 | 受不受 GIL 拖累 | 应该用什么提速 |
| --- | --- | --- | --- |
| **等待型（I/O 密集）** | 等大模型接口回复、查网页、读数据库 | 几乎不受！（等待时 Python 会把锁放开） | **`asyncio` 异步** 或 多线程（最常见！） |
| **死算型（CPU 密集）** | 本地算大模型、批量图像裁剪、复杂数学 | 受影响！ | 多进程（`multiprocessing`） |

**第 4 步：Agent 代码里最实用的 2 个“设计模式”**

设计模式不是高深玄学，就是老程序员总结的“好用套路”：

- **工厂模式（按名字造员工）**：把 `if provider == "openai": ... elif provider == "deepseek": ...` 集中写进一个 `create_llm(provider)` 函数里。以后换模型只需改一个字符串配置，不用翻遍 50 个文件。
- **策略模式（可插拔的做事方式）**：比如给 Agent 设计不同的记忆策略（“只记最近 10 条”或“超长就自动摘要”），只要它们都提供一个同样名字的 `.get_context()` 方法，主程序随时可以无缝替换。

```python
def get_client(provider: str) -> str:
    """极简工厂函数示例：统一入口按名称创建不同模型客户端"""
    mapping = {
        "deepseek": "DeepSeekClient(已连接)",
        "qwen": "QwenClient(已连接)",
    }
    if provider not in mapping:
        raise ValueError(f"暂不支持的模型服务商：{provider}")
    return mapping[provider]

print(get_client("deepseek"))
```

#### 本课新词白话卡

- **浅拷贝 / 深拷贝**：只复印封面（里面共享），还是从头到尾彻底复印一套独立副本。
- **可变默认参数**：把 `[]` 或 `{}` 直接放函数默认值里，导致多次调用互相“串记忆”的经典 Bug。
- **生成器（Generator / `yield`）**：随用随产、不占大内存的“流水线”，流式输出的核心直觉。
- **GIL（全局解释器锁）**：让纯计算多线程跑不满多核的锁；但调 AI 接口这类“等待网络”任务不受阻。
- **工厂模式 / 策略模式**：统一入口造对象的套路 / 随时可插拔替换做法的套路。

#### 新手最容易踩的坑

- **多用户共用 Agent 时写 `def run(msg, history=[])`**：结果用户 B 看到了用户 A 的聊天记录！这是极严重的安全隐患，默认值永远用 `None`。
- **为了并发调 10 个大模型 API 强上多进程**：纯属大炮打蚊子还巨耗内存；调网络接口属于等待型任务，用后面的 `asyncio` 异步或线程池就飞快了。
- **一开始就为了“炫技”硬套十几种设计模式**：写 50 行能搞定的小脚本别拆成 10 个文件！代码变复杂、真的需要换零件时，再顺理成章引入工厂或策略模式。

#### 动笔小练习 & 参考思路

**练习**：修复下面这段有“串记忆暗坑”的函数，让它每次不传 `notes` 时都拥有全新的列表：`def save_note(text, notes=[]): notes.append(text); return notes`。连续调用 `save_note("买菜")` 和 `save_note("写代码")`，验证第二次返回值里**不包含** `"买菜"`。

**参考思路**：

```python
def save_note(text: str, notes: list[str] | None = None) -> list[str]:
    if notes is None:
        notes = []
    notes.append(text)
    return notes

print(save_note("买菜"))    # ['买菜']
print(save_note("写代码"))  # ['写代码'] —— 彻底不串台！
```

---

#### 本阶段过关自检清单

学完阶段一后，不用急着往下冲，先逐条自测一下。每打上一个勾，就说明你已经稳稳踩实了一级台阶：

- [ ] 我能用自己的话向不懂技术的人解释：普通聊天 AI、固定脚本、AI Agent 分别有什么区别，并画出 Agent 的思考→工具→观察小循环。
- [ ] 我已经在电脑上装好了 Python 3.11+ 和 VS Code，能在 PowerShell（或终端）里用 `pwd / ls / cd / mkdir` 导航，并能解释绝对路径与相对路径的区别。
- [ ] 我能独立创建、激活 `.venv` 虚拟环境，并运行一个打印 Python 版本和路径的 `.py` 文件。
- [ ] 我能看懂并手写变量、`f-string`、`if / elif / else`、`list`、`dict`、`for` 和带 `max_steps` 保护的 `while` 循环。
- [ ] 我能写带参数、默认值和 `return` 返回值的函数，能看懂简单的 `class` 和 `self`，并懂得用精准的 `try / except` 接住报错。
- [ ] 我能用 `pathlib` 和 `encoding="utf-8"` 安全读写文本和 JSON 文件，能看懂基础正则，并知道读英文报错先看最后一行。
- [ ] 我已经学会用 `git status / add / commit / log` 给代码存档，且每个项目都会先配好 `.gitignore` 绝不提交 `.env` 密钥和 `.venv/`。
- [ ] 我会给函数加类型标注，能用 Pydantic v2（`BaseModel`、`Field`、`model_validate`、`model_dump`）给数据装“安检门”，并会跑 `ruff check` 和 `ruff format`。
- [ ] （加分项）我知道为什么不要写 `history=[]` 当默认参数、深浅拷贝的区别、生成器如何逐字吐出数据，以及为什么调 AI 接口不怕 GIL。
