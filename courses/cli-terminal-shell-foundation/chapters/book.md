# 命令行终端与开发环境通用基础：Win / macOS / Linux（24 课 + 2 附录）


> **前置知识**：建议先完成 [《电脑硬件与基础操作》](../computer-basics-first-mile/零基础电脑与数字素养先导课_第一公里必修.html)。无论后续学习 Python、Go、Java、前端、Docker、Linux、嵌入式还是各类 AI CLI，绝大多数零基础入门卡点集中在**路径、`PATH`、权限、编码、端口、虚拟环境与包管理器**。本教材提供 Windows PowerShell、macOS zsh 与 Linux bash 的三端对照与可直接核验的常用命令；各系统工具参数以官方最新文档为准。

## 地基准备：工具选择、常用目录与核心术语表

### 典型跨平台开发工作区目录树

```text
~/workspace/                    # 统一纯英文、无空格工作区（Win 如 D:\workspace\）
├── my-app/                     # 独立项目目录
│   ├── .venv/                  # 项目专属 Python 虚拟环境（加入 .gitignore）
│   ├── .env                    # 本机敏感环境变量（严格加入 .gitignore）
│   ├── .env.example            # 无敏感值的配置模板（可提交 Git）
│   ├── src/                    # 源代码目录
│   ├── logs/                   # 本地运行日志（加入 .gitignore）
│   └── README.md               # 启动与排障说明
└── backups/                    # 临时打包备份目录
```

### 主流终端与编辑工具

| 工具 | 平台 | 推荐用途 |
| --- | --- | --- |
| **Windows Terminal** | Windows 10/11 | 多标签分屏运行 PowerShell、WSL2 Linux 与 Git Bash |
| **VS Code 集成终端** | Win / macOS / Linux | 在项目根目录直接运行命令与调试脚本，勿用记事本改脚本 |
| **iTerm2 / macOS 终端** | macOS | 默认搭配 `zsh`，支持分屏与快捷检索 |
| **`tmux` + `ripgrep (rg)` + `fzf`** | Linux / macOS（Win 可用 WSL2） | 断网保活会话、高速代码搜索与模糊筛选历史命令 |

### 核心术语对照表

| 术语 | 大白话定义 | 三端常见实例 |
| --- | --- | --- |
| **Terminal（终端）** | 显示文字、接收按键的窗口外壳 | Windows Terminal / iTerm2 / VS Code 终端 |
| **Shell（解释器）** | 读懂并执行命令的程序 | `PowerShell` / `zsh` / `bash` |
| **CLI（命令行工具）** | 被 Shell 调用干具体活的软件 | `git`、`python`、`node`、`docker` |
| **`PATH`** | 系统查找可执行程序的目录“通讯录” | `Get-Command` / `which` |
| **工作目录（CWD）** | 当前命令默认落脚的文件夹 | `pwd` / `Get-Location` |
| **PID** | 操作系统分配给每个运行中进程的编号 | 查端口占用、精确结束旧服务 |
| **标准流（0/1/2）** | `stdin` 输入、`stdout` 正常输出、`stderr` 报错 | `>`、`>>`、`2>&1` |

---

## 阶段一：破除黑框恐惧，建立终端空间感（第 1–5 课）

### 第 1 课 `【零基础必修】` 终端（Terminal）与 Shell 到底是什么？

鼠标点击桌面图标适合低频操作；命令行（常简称 **CLI**，即用文字敲指令的操作方式）将“打开目录、筛选文件、批量替换、启动服务、抓取日志”转化为**可复制、可回溯、可自动化**的文字指令。下面图里的 **`PATH`** 相当于系统的“软件通讯录”——你敲一个命令名，系统就按这本通讯录挨个文件夹去找程序。

#### 终端、Shell 与操作系统关系全景

```text
你输入的命令 ──► 终端模拟器 (Windows Terminal / iTerm2) ──► Shell 解释器 (PowerShell / Bash / Zsh) ──► 操作系统内核与可执行文件 (按 PATH 查找)
```

- **Windows Shell 关键区别**：Windows 系统自带的 **PowerShell 5.1** 与旧版 `cmd` 和 Linux `bash` 均不同——**PowerShell 5.1 不支持 `&&` / `||` 命令连接符**；多条命令串行需使用 `;` 并检查 `$LASTEXITCODE` 或 `$?`。

**实操**：
- Windows：按 `Win` 键搜索 `Terminal`，输入 `echo hello` 与 `$PSVersionTable.PSVersion` 查看版本；
- macOS：`Cmd + Space` 搜索 `Terminal`，输入 `echo "$SHELL"`；
- Linux：`Ctrl + Alt + T`，输入 `echo "$SHELL"`。

### 第 2 课 `【零基础必修】` 读懂命令行的“语法公式”

绝大多数命令遵循统一结构：

```text
命令名  [子命令]  [选项/开关]  [参数]
```

```bash
git clone --depth 1 https://github.com/example/repo.git
```

| 组成部分 | 示例 | 含义 |
| --- | --- | --- |
| 命令名 | `git` | 调用的可执行程序 |
| 子命令 | `clone` | 要执行的具体操作 |
| 选项/开关 | `--depth 1` | 修改行为（短横线 `-` 后常接单字母，双横线 `--` 接完整单词） |
| 参数 | `https://...` | 操作的目标对象 |

- **新手防坑**：命令名、子命令、选项、参数之间**必须靠空格隔开**，但一个长参数（如 `--depth`）内部不能多敲空格。看到教程里方括号 `[...]` 通常是“**可选，不一定要写**”，真正敲命令时**不要把 `[` 和 `]` 敲进去**。
- **自查习惯**：遇到陌生命令或不确定参数破坏性时，优先执行 `命令 --help`（PowerShell 内置 cmdlet 用 `Get-Help 命令名`）或 `--version`，避免凭记忆盲敲。

### 第 3 课 `【零基础必修】` 目录树、绝对路径与相对路径（核心）

- **绝对路径**：从根目录出发的完整地址（如 `D:\workspace\app\main.py` 或 `/home/alice/app/main.py`），在任何位置含义不变。
- **相对路径**：以**当前所在目录（`pwd`）**为起点（如 `./src/app.py`、`../README.md`）。

| 符号 | 含义 | 示例 |
| --- | --- | --- |
| `.` | 当前所在目录 | `python ./app.py` |
| `..` | 上一层父目录 | `cd ..` |
| `~` | 当前用户主目录 | `cd ~`（Win 约等于 `C:\Users\用户名`） |
| `/` 与 `\` | 路径分隔符 | macOS/Linux 用 `/`；Windows 原生用 `\`（现代 CLI 多兼认 `/`） |

- **典型错误 vs 正确做法**：

| 典型错误 | 正确做法 |
| --- | --- |
| 路径包含中文或空格且不加引号：`cd C:\Users\张三\My App` | 项目目录统一用英文 + 数字 + 短横线；含空格路径一律加双引号 `cd "C:\Users\Demo\My App"` |
| 不看 `pwd` 直接运行相对路径脚本 | 先确认提示符目录或执行 `pwd`，再运行 `./script` |

### 第 4 课 `【零基础必修】` 最省命的键盘快捷键（告别手敲）

| 快捷键 | 作用 | 备注 |
| --- | --- | --- |
| `Tab` | 自动补全命令、文件名与目录 | 防拼写错误最有效习惯 |
| `↑` / `↓` | 浏览历史命令 | 避免反复重打长命令 |
| `Ctrl + R` | 反向模糊搜索历史命令 | 输入关键词即定位旧命令（Win PowerShell 配合 PSReadLine 同样支持） |
| `Ctrl + C` | 强制中断当前命令/服务 | 终端内复制文本通常用 `Ctrl + Shift + C`（macOS `Cmd + C`） |
| `Ctrl + L` / `clear` | 清屏整理视野 | 不影响已运行的后台任务 |

**实操**：在终端输入 `cd ` 后按两次 `Tab` 查看候选补全列表。

### 第 5 课 `【核心必学】` 跨平台文件与目录安全操作

下方交互工具可直接切换对比 Windows PowerShell、macOS zsh 与 Linux bash 的日常命令与高频报错：

<!-- WIDGET:terminal_cmd_translator -->

| 常见动作 | Windows PowerShell | macOS / Linux (`zsh` / `bash`) |
| --- | --- | --- |
| 显示当前目录 | `pwd`（`Get-Location`） | `pwd` |
| 列出含隐藏文件 | `ls -Force` | `ls -la` |
| 创建多级目录 | `New-Item -ItemType Directory -Force a/b/c` | `mkdir -p a/b/c` |
| 复制目录 | `Copy-Item -Recurse src dst` | `cp -r src dst` |
| 移动 / 重命名 | `Move-Item old.txt new.txt` | `mv old.txt new.txt` |
| 查看文本前 20 行 | `Get-Content app.log -Head 20` | `head -n 20 app.log` |

- **三端日常高频动作补充对照表（Rosetta Stone）**：

| 常见动作 | Windows PowerShell 5.1 | macOS / Linux (`zsh` / `bash`) |
| --- | --- | --- |
| 按名称找文件 | `Get-ChildItem -Recurse -Filter "*.py"` | `find . -name "*.py"` |
| 查看磁盘剩余空间 | `Get-PSDrive -PSProvider FileSystem` | `df -h` |
| 查看目录占用大小 | `(Get-ChildItem dir -Recurse \| Measure-Object Length -Sum).Sum` | `du -sh dir/` |
| 查看全部进程 | `Get-Process` | `ps aux` |
| 查本机环境变量 | `Get-ChildItem Env:` | `env`（注意脱敏勿直接截图） |
| 计算文件行数 | `(Get-Content app.py).Count` | `wc -l app.py` |
| 比较两文件差异 | `Compare-Object (Get-Content a) (Get-Content b)` | `diff -u a b` |
| 清空文件内容不删文件 | `Clear-Content app.log` | `: > app.log` |
| 创建空文件 | `New-Item -ItemType File a.txt` | `touch a.txt` |
| 查看当前登录用户 | `whoami` | `whoami` / `id` |

- **删除操作极高危红线**：终端删除（`rm -rf`、`Remove-Item -Recurse -Force`）**不经回收站，回车即永久删除**。执行前严格遵循 4 步核验：
  1. 先跑 `pwd` 确认当前目录；
  2. 先用 `ls` 或 `echo` 预览目标展开后的真实路径（严防 `rm -rf "$DIR/"` 因变量 `$DIR` 为空变成删根目录 `/`）；
  3. 严禁对 `/`、`~`、`C:\`、`*` 执行递归强删；
  4. 审批 AI 代理发起的删除命令前，逐字核验完整绝对路径。

---

## 阶段二：彻底吃透环境变量、`PATH` 与权限（第 6–10 课）

### 第 6 课 `【零基础必修】` 为什么装完 Python/Node/Git 还提示“不是命令”？

```text
输入 python ──► 按 PATH 环境变量顺序逐个目录查找
                 ├── 找到 (如 /usr/bin/python3 或 C:\Python312\python.exe) ──► 启动
                 └── 全部目录均未命中 ──► command not found / 无法将“python”项识别为 cmdlet
```

**排查 3 步法**：
1. **关闭旧终端并新开一个窗口**（安装器写入的新 `PATH` 不会热更新到已开启的旧终端）；
2. 定位系统当前是否找到以及找到了**哪一份**（防止多版本串台）：
   - Windows：`Get-Command python -All`（或 `where.exe python`）；
   - macOS / Linux：`which -a python3`；
3. 若确实缺失，核查软件官方安装位置，仅将对应 `bin` 目录追加至**用户环境变量 `PATH`**，避免覆盖原有系统路径。

### 第 7 课 `【核心必学】` 环境变量是什么？为什么绝不能把密码写死在代码里？

**大白话理解**：把终端窗户想象成一间办公室，**环境变量**就是贴在墙上的“便利贴”（格式是 `名字 = 值`，例如 `APP_PORT = 8080`）。程序运行时不用把端口或密码写死在代码里，只要抬头看一眼便利贴就行。

- **临时便利贴（下面的命令）**：只在当前打开的终端窗口里有效，**关掉窗口就自动撕掉了**，适合练手和临时测试。
- **永久设置**：需要写进系统环境变量（Windows：`Win` 搜索“编辑系统环境变量”）或 Shell 启动配置文件（见第 10 课）。

```powershell
# Windows PowerShell（仅当前窗口生效）
$env:APP_PORT = "8080"
Write-Output $env:APP_PORT
Remove-Item Env:APP_PORT   # 使用完可清除
```

```bash
# macOS / Linux（仅当前窗口生效）
export APP_PORT="8080"
echo "$APP_PORT"
unset APP_PORT
```

- **机密安全红线**：API Key、数据库密码、私钥路径统一经环境变量或本地 `.env`（务必写入 `.gitignore`）注入，严禁硬编码提交进仓库，也不要随意把全部 `env` 输出截图发到公开群聊。

- **`.env.example` 安全模板（可提交 Git）**：

```text
APP_PORT=8080
DATABASE_URL=postgresql://user:<PASSWORD>@127.0.0.1:5432/app
LOG_LEVEL=info
```

### 第 8 课 `【核心必学】` 文件权限、管理员与 `sudo` 安全准则

Unix/Linux/macOS 使用 3 组权限位（拥有者 / 用户组 / 其他人），每组由读 `r=4`、写 `w=2`、执行 `x=1` 组成：

| 八进制 | 符号 | 含义 | 典型用途 |
| :---: | :---: | --- | --- |
| `600` | `-rw-------` | 仅拥有者可读写 | SSH 私钥、`wg0.conf`、含密钥的 `.env` |
| `644` | `-rw-r--r--` | 拥有者读写，其余只读 | 普通源码、配置文件、文档 |
| `755` | `-rwxr-xr-x` | 拥有者全部，其余读与执行 | 可执行脚本、普通目录 |
| `777` | `-rwxrwxrwx` | 所有人可任意读写执行 | **禁用**：破坏最小权限隔离 |

- 遇到 `Permission denied` 时的排查顺序：先看 `ls -l` 确认归属与权限 → 检查是否误写到系统目录（如 `/usr`）而非自己的用户目录 `~` → 仅对目标文件授予最小必要权限（如 `chmod +x run.sh`）。Windows 平时用普通权限终端，仅在安装系统级工具时按需提权。

### 第 9 课 `【核心必学】` UTF-8 编码与换行符 `CRLF` vs `LF`

> **零基础 1 分钟秒懂**：电脑底层其实只认数字，不认汉字——
> - **字符编码（`UTF-8` vs `GBK`）**：就是“数字 ↔ 文字”的密码本。Windows 老程序常默认用 `GBK` 密码本，而互联网/Mac/Linux/Python 通用 **`UTF-8`**；写和读用的不是同一本，就会变成“烫烫烫/锟斤拷”乱码！**无 BOM** 意思是文件开头不要偷偷塞隐藏标记（老记事本爱塞，容易让脚本报错）。
> - **换行符（`CRLF` vs `LF`）**：每按一次回车，Windows 偷偷记两个暗码（`\r\n`，简称 `CRLF`），Mac 和 Linux 只记一个（`\n`，简称 `LF`）。把 Windows 写的 `.sh` 脚本直接丢进 Linux 跑，Linux 看到多出来的 `\r` 就会报错。

| 故障现象 | 常见原因 | 修复方式 |
| --- | --- | --- |
| 中文日志/CSV 变 `乱码` | Windows 默认 `GBK` 与国际标准 `UTF-8` 混用 | 所有源码/配置存为 **UTF-8（无 BOM）**；PowerShell 临时切码页 `chcp 65001` |
| Linux/WSL 执行 `.sh` 报 `\r: command not found` | 脚本在 Windows 保存为 `CRLF`（`\r\n`） | VS Code 右下角将 `CRLF` 切换为 `LF` 并保存，或用 `sed -i 's/\r$//' run.sh` 转换 |

### 第 10 课 `【核心必学】` 配置文件在哪里？（`.bashrc` / `.zshrc` / `$PROFILE`）

| Shell | 配置文件路径 | 修改后立即生效命令 |
| --- | --- | --- |
| Windows PowerShell | `$PROFILE`（可用 `Test-Path $PROFILE` 查看是否存在） | `. $PROFILE` |
| macOS `zsh` | `~/.zshrc` | `source ~/.zshrc` |
| Linux `bash` | `~/.bashrc` | `source ~/.bashrc` |

- **变更习惯**：编辑启动文件前先做备份（如 `cp ~/.zshrc ~/.zshrc.bak`），改错后可立即还原。

- **安全极简 `~/.zshrc`（macOS / Linux）参考片段**：

```bash
# 确保常见用户级工具目录优先
export PATH="$HOME/.local/bin:$PATH"
# 历史记录放大与去重，配合 Ctrl+R 检索更顺手
export HISTSIZE=10000
export SAVEHIST=10000
setopt HIST_IGNORE_DUPS SHARE_HISTORY
# 高危操作增加交互确认（勿在自动化脚本内依赖别名）
alias rm='rm -i'
alias ll='ls -lah'
```

- **安全极简 PowerShell `$PROFILE` 参考片段**：

```powershell
# 统一 UTF-8 输出，降低跨平台管道与 Python 输出乱码概率
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$OutputEncoding = [Console]::OutputEncoding
# 快捷目录查看函数（保留原生 cmdlet 行为）
function ll { Get-ChildItem -Force @args }
```

---

## 阶段三：输出重定向、管道、搜索与包管理器（第 11–15 课）

### 第 11 课 `【核心必学】` 标准输入/输出/错误（`stdin` / `stdout` / `stderr`）

```text
  stdin (0) ──► [ 命令程序 ] ──► stdout (1) 正常输出
                       └──────► stderr (2) 错误/警告
```

| 语法 | 作用 | 适用场景 |
| --- | --- | --- |
| `cmd > out.txt` | 覆盖写入 `stdout` | 保存最新导出结果 |
| `cmd >> out.txt` | 追加写入 `stdout` | 累计运行记录 |
| `cmd > run.log 2>&1` | 将 `stderr` 合并至 `stdout` 一起落盘 | 完整保留报错现场供排查 |
| `cmd 2> err.log` | 仅收集报错 | 批量脚本过滤告警 |

- **注意**：Windows PowerShell 5.1 中 `>` 默认可能写出 UTF-16LE；若需跨平台兼容 UTF-8 文件，推荐显式使用 `| Set-Content -Encoding utf8 out.txt` 或 `Out-File -Encoding utf8`。

### 第 12 课 `【核心必学】` 管道符 `|`：把小工具串成流水线

**大白话理解**：`|`（读作“管道符”，键盘回车键上方 `Shift + \`）就像**工厂传送带**——左边命令干完的文字结果不直接吐到屏幕上，而是直接送进右边命令里继续筛、排、数。例如下面第 1 条：“先把所有带 `待办标记` 的行找出来 → 传送给 `wc -l` 数一共多少行”。

```bash
# macOS / Linux：统计所有源码中 待办标记 出现行数（推荐 rg，自动跳过 .git / node_modules）
rg -n "待办标记" . | wc -l
```

```powershell
# Windows PowerShell（面向对象管道，直接按属性排序与筛选）
Get-ChildItem -File | Sort-Object Length -Descending | Select-Object -First 5 Name, Length
```

- **高频 JSON 解析实战（API 返回排障）**：

```bash
# macOS / Linux 使用 jq 快速抽取字段（先用 brew/apt 安装 jq）
curl -sS https://api.example.com/health | jq '.status, .version'

# 过滤列表对象中 status=="error" 的条目
cat events.json | jq '.items[] | select(.status == "error") | {id, msg}'
```

```powershell
# Windows PowerShell 原生解析 JSON（无需额外装工具）
$res = curl.exe -sS https://api.example.com/health | ConvertFrom-Json
$res.status; $res.version

# 筛选错误条目并格式化输出表格
(Get-Content events.json -Raw | ConvertFrom-Json).items |
    Where-Object { $_.status -eq 'error' } |
    Select-Object id, msg | Format-Table -AutoSize
```

- **典型错误 vs 正确做法**：

| 典型错误 | 正确做法 |
| --- | --- |
| 用正则硬抠复杂多行 JSON 字段 | 用 `jq` 或 `ConvertFrom-Json` 结构化解析 |
| 在 bash 里用 `ls \| grep` 批量删文件（遇空格/换行文件名出错） | 用 `find ... -print0 \| xargs -0` 或先预览目标列表 |

### 第 13 课 `【核心必学】` 文本查找与日志查看（`grep` / `Select-String` / `tail`）

大日志文件避免用图形编辑器双击硬开，改用流式查看：

| 任务 | macOS / Linux | Windows PowerShell |
| --- | --- | --- |
| 实时跟踪新增日志 | `tail -f app.log` | `Get-Content app.log -Tail 20 -Wait` |
| 按关键词忽略大小写搜索 | `rg -in "error\|timeout" app.log` | `Select-String -Path app.log -Pattern "error\|timeout"` |
| 查看前 50 行 | `head -n 50 app.log` | `Get-Content app.log -TotalCount 50` |

- **统计日志高频状态码 / 错误频次（排查线上报错必备）**：

```bash
# macOS / Linux：统计 nginx/应用日志中各 HTTP 状态码出现次数并降序排列
awk '{print $9}' access.log | sort | uniq -c | sort -nr | head -n 10

# 仅提取包含 ERROR 的行并统计总条数
grep -c "ERROR" app.log
```

```powershell
# Windows PowerShell：按级别统计日志行数
Get-Content app.log | Select-String -Pattern "ERROR|WARN|INFO" |
    ForEach-Object { $_.Matches[0].Value } |
    Group-Object | Sort-Object Count -Descending | Select-Object Name, Count
```

### 第 14 课 `【核心必学】` 包管理器：告别满网找“高速下载站”

| 系统 | 官方/主流包管理器 | 安装示例 | 更新索引/软件 |
| --- | --- | --- | --- |
| Windows | `winget` | `winget install Git.Git` | `winget upgrade --all` |
| macOS | `Homebrew`（[brew.sh](https://brew.sh/)） | `brew install git ripgrep` | `brew update && brew upgrade` |
| Ubuntu / Debian | `apt` | `sudo apt update && sudo apt install -y git` | `sudo apt upgrade` |

**什么是包管理器？** 就是电脑命令行版的**“官方应用商店”**！不用再打开浏览器防广告、找安装包、狂点下一步；一行命令直接从官方源下载干净无捆绑的正版工具（带**数字签名校验**，确认安装包没被篡改）。

### 第 15 课 `【核心必学】` 语言包与多版本共存（虚拟环境直觉）

```text
全局污染（反例）：项目 A (要 requests 2.28) ──┐
                                              ├──► 全局 site-packages（版本冲突互相崩）
                  项目 B (要 requests 2.32) ──┘

隔离工作区（正例）：项目 A/.venv (2.28)   项目 B/.venv (2.32)   互不干扰
# 大白话：虚拟环境就像给每个项目单独买一套工具箱，A 用旧螺丝刀、B 用新螺丝刀，互不打架！
```

| 生态 | 推荐项目隔离 / 多版本工具 | 最小创建命令 |
| --- | --- | --- |
| Python | `venv` / `uv` | `python -m venv .venv`（激活后再 `pip install`） |
| Node.js | `fnm` / `nvm` + `node_modules` | `fnm use 22`（版本以官方 LTS 为准） |
| Go / Rust / Java | 原生清单文件 | `go.mod` / `Cargo.toml` / `pom.xml` |

- **常见多版本串台排查命令（`python` 与 `pip` 不一致）**：

```bash
# macOS / Linux：确认 pip 与 python 是否指向同一个虚拟环境
which python3; which pip3
python3 -m pip --version
# 推荐习惯：一律用 python -m pip install，避免装进另一份全局解释器
```

```powershell
# Windows PowerShell：激活虚拟环境并核对真实生效路径
.\.venv\Scripts\Activate.ps1
Get-Command python, pip | Select-Object Name, Source
python -m pip --version
```

---

## 阶段四：网络、端口、进程、SSH 与镜像排错（第 16–20 课）

### 第 16 课 `【核心必学】` `localhost`、`127.0.0.1`、`0.0.0.0` 与端口

| 绑定地址 | 可访问范围 | 安全原则 |
| --- | --- | --- |
| `127.0.0.1` / `localhost` | 仅本机内部回环 | 开发调试服务与数据库默认安全绑定 |
| `0.0.0.0` / `::` | 本机全部网卡（含局域网/公网网卡） | 公网主机必须配合防火墙；数据库 `3306/5432/6379` 严禁裸露公网 |

### 第 17 课 `【核心必学】` “端口被占用”30 秒安全排错

报 `Address already in use` 时按 3 步处理（先查再停，不盲杀系统进程）：

```bash
# macOS / Linux 查 8000 端口占用进程 PID
lsof -i :8000          # 或 ss -tulpn | grep 8000
# 核实确认是自己的旧测试服务后再终止：
kill <PID>
```

```powershell
# Windows PowerShell 查 8000 端口并查看对应进程名
Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | Select-Object OwningProcess,State
Get-Process -Id <PID>
# 确认是旧开发服务后停止：
Stop-Process -Id <PID>
```

### 第 18 课 `【核心必学】` 用 `curl` 和 `ping` 快速测连通性

```bash
# 查看完整 HTTP 响应状态码与响应头
curl -i http://127.0.0.1:8000/health

# 仅拉取响应头，快速测域名/TLS 是否可达
curl -I https://example.com

# 测试 POST JSON 接口
curl -i -X POST http://127.0.0.1:8000/api/items -H "Content-Type: application/json" -d '{"name":"test"}'
```

- **Windows 坑点**：PowerShell 5.1 默认把 `curl` 设为 `Invoke-WebRequest` 的别名，参数不兼容；调用原生工具请显式输入 **`curl.exe`**。

### 第 19 课 `【核心必学】` SSH 远程登录与密钥对（开发者必备）

```bash
# 本机生成 Ed25519 密钥对（默认位于 ~/.ssh/id_ed25519 与 .pub）
ssh-keygen -t ed25519 -C "laptop-2026"
```

- **公私钥边界**：`id_ed25519.pub`（公钥）可配置到远端 `~/.ssh/authorized_keys`；无 `.pub` 后缀的 `id_ed25519`（私钥）权限须保持 `600`，不得发送他人或提交 Git。
- **简化别名配置（`~/.ssh/config`）**：

```text
Host dev-box
    HostName 10.88.0.10
    User alice
    IdentityFile ~/.ssh/id_ed25519
```

配好后直接执行 `ssh dev-box` 即可连接。

- **SSH 本地端口转发（安全调试远端内网数据库/面板，替代公网开放端口）**：

```bash
# 将远端内网仅监听 127.0.0.1:5432 的数据库安全映射到本地 15432 端口
# -N：仅做转发不打开远程 Shell；Ctrl+C 结束即断开
ssh -N -L 127.0.0.1:15432:127.0.0.1:5432 dev-box
```

完成后本地客户端直接连接 `127.0.0.1:15432`，数据库端口全程不暴露公网。

- **SSH 密钥权限常见报错修复**：

```bash
chmod 700 ~/.ssh
chmod 600 ~/.ssh/id_ed25519 ~/.ssh/config
chmod 644 ~/.ssh/id_ed25519.pub
```

Windows 下若 OpenSSH 提示 `Permissions are too open`，右键私钥 → 属性 → 安全 → 高级 → 禁用继承并仅保留当前用户只读权限。

### 第 20 课 `【进阶精通】` 镜像源、代理环境变量与不关安全校验底线

- 拉取 PyPI / npm / Docker 官方源超时时，优先切换官方或知名高校/大厂的 **HTTPS** 镜像源（核实域名拼写与证书有效性）。
- 临时使用本机代理时仅在当前会话导出变量（如 `export HTTPS_PROXY=http://127.0.0.1:7890`），避免写入全局系统配置文件污染内网请求（同时设置 `NO_PROXY=localhost,127.0.0.1`）。
- **安全底线**：禁止为图省事关闭 TLS/SSL 证书校验（如 `curl -k`、`--insecure`、`verify=False`、`NODE_TLS_REJECT_UNAUTHORIZED=0`）。

---

## 阶段五：轻量自动化、与 AI CLI 协作及毕业通关（第 21–24 课）

### 第 21 课 `【核心必学】` 写你的第一个自动化小脚本

- **macOS / Linux 安全 Bash 脚本模板（`setup.sh`，务必以 `LF` 保存）**：

```bash
#!/usr/bin/env bash
set -euo pipefail  # 遇错即停、未定义变量报错、管道任一环失败即报错

mkdir -p logs src
echo "initialized" > logs/init.log
```

执行：`chmod +x setup.sh && ./setup.sh`。

- **Windows PowerShell**：运行 `.ps1` 前先 `Get-Content setup.ps1` 阅读全文；来源不明的一键安装命令（如 `curl ... | bash` 或 `iex (irm ...)`）一律先下载落盘审阅，禁止直接管道盲跑。

- **Windows PowerShell 安全脚本模板（`setup.ps1`）**：

```powershell
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'   # 遇到未捕获错误立即停止，防带病继续执行

$workDir = Join-Path $PSScriptRoot 'logs'
New-Item -ItemType Directory -Force -Path $workDir | Out-Null
"initialized" | Set-Content -Path (Join-Path $workDir 'init.log') -Encoding utf8
```

- **Windows 开发者三种终端环境选型矩阵**：

| 环境 | 最适合场景 | 注意事项 |
| --- | --- | --- |
| **PowerShell 5.1 / 7** | 原生 Windows 管理、`.NET`、调用 `winget` 与路径含盘符 | 5.1 不支持 `&&`；原生 `curl` 写 `curl.exe` |
| **WSL2（Ubuntu Linux）** | Python AI/Docker、C++/Rust、服务端 Linux 一致性开发 | 项目代码放 WSL2 文件系统内（`~/...`），勿长期放 `/mnt/c` 下导致 IO 变慢 |
| **Git Bash** | 轻量运行常用 POSIX 命令（`grep`/`sed`/`ssh`/`tar`） | 处理原生 Windows 程序路径时注意 `/c/...` 转换陷阱 |

### 第 22 课 `【核心必学】` 看懂 AI Agent / CLI 的终端执行请求

| 风险等级 | 典型命令 | 审批动作 |
| --- | --- | --- |
| **低风险（只读/检查）** | `ls`、`pwd`、`rg`、`git status`、`git diff`、`node --check` | 核对目标目录在工作区内后可放行 |
| **中风险（改写/装包）** | `pip install`、`npm install`、写脚本、覆盖文件 | 核验包名防仿冒（Typosquatting）并确认仅在虚拟环境/项目内 |
| **高风险（破坏/提权）** | `rm -rf`、`Remove-Item -Recurse`、`sudo`、改 `~/.ssh`、改全局 `PATH`、`curl \| sh` | 暂停执行，逐字审查完整路径与后果后再决定 |

### 第 23 课 `【核心必学】` 压缩包、备份与 Git 基础衔接

衔接 **[《Git 版本控制零基础到精通》](../git-zero-to-pro/Git版本控制零基础到团队协作与急救精通教程.html)** 前，掌握跨平台原生 `tar` 备份：

```bash
# 打包并 gzip 压缩（排除大体积缓存目录）
tar --exclude='node_modules' --exclude='.venv' -czf backup.tar.gz my-app/

# 先仅查看压缩包目录，不盲目解压覆盖
tar -tzf backup.tar.gz | head -n 20

# 解包到指定新目录
mkdir -p restore_tmp && tar -xzf backup.tar.gz -C restore_tmp
```

- **压缩格式与三端命令速查**：

| 格式 | macOS / Linux | Windows PowerShell |
| --- | --- | --- |
| `.tar.gz` 打包/解包 | `tar -czf a.tar.gz dir/` / `tar -xzf a.tar.gz` | Windows 10/11 内置 `tar.exe` 同左 |
| `.zip` 打包 | `zip -r a.zip dir/` | `Compress-Archive -Path dir -DestinationPath a.zip` |
| `.zip` 解包 | `unzip -l a.zip`（先预览） / `unzip a.zip -d out/` | `Expand-Archive -Path a.zip -DestinationPath out` |
| 校验文件 SHA256 | `sha256sum file`（macOS `shasum -a 256 file`） | `Get-FileHash file -Algorithm SHA256` |

- **下载校验习惯**：从开源 Release 下载二进制或安装包后，对比官方公布的 `SHA256` 校验值一致再运行，防范劫持或损坏包。

### 第 24 课 `【进阶精通】` 终端毕业小项目：搭建干净隔离的跨平台工作区

按顺序独立完成以下 6 步核验：
1. 在桌面以外创建纯英文目录 `workspace/cli-check`；
2. 进入该目录，创建 `notes.md` 与 `logs/` 子目录；
3. 将目录列表以 UTF-8 编码重定向写入 `logs/files.txt`；
4. 用 `rg` / `Select-String` 检索 `logs/files.txt` 中是否包含 `notes.md`；
5. 执行 `git --version`、`python --version`（或 `python3 --version`）及 `Get-Command` / `which` 核验当前生效路径；
6. 退回 `workspace/`，确认 `pwd` 与 `ls cli-check` 内容无误后清理该临时练习目录。

---

## 附录

### 附录 A：命令行高频符号与名词速查表

| 符号 / 名词 | 大白话含义 | 常见例子 |
| --- | --- | --- |
| `PATH` | 系统查找命令的通讯录目录列表 | `which git` / `Get-Command git` |
| `~` | 当前用户主目录 | `~/.ssh`、`~/workspace` |
| `.` / `..` | 当前目录 / 上一级目录 | `cd ..`、`./run.sh` |
| `\|` | 管道（左命令结果送右命令） | `rg err app.log \| wc -l` |
| `>` / `>>` | 覆盖写入文件 / 追加到文件末尾 | `echo ok > out.txt` |
| `2>&1` | 合并报错流 `stderr` 到 `stdout` | `python a.py > log.txt 2>&1` |
| `Ctrl+C` | 强制中断当前运行的命令 | 停掉本地服务或死循环 |
| `PID` | 进程编号（Process ID） | 查端口占用后精确停旧进程 |
| `CRLF` / `LF` | Win 换行符 / macOS 与 Linux 换行符 | Shell 脚本统一存为 `LF` |

### 附录 B：零基础常见终端报错排查表

| 报错特征 | 常见根因 | 排查与解决 |
| --- | --- | --- |
| `command not found` / 无法识别 cmdlet | 未安装、未重开终端刷新 `PATH`、或命令名拼错（如 `python3`） | 重开终端 → `which` / `Get-Command` 查生效路径 |
| `No such file or directory` | 所在目录不对、大小写错误或路径含空格未加引号 | 执行 `pwd` 与 `ls`，路径用双引号包裹 |
| PowerShell 报 `&&` 语法错 | Windows PowerShell 5.1 不支持 `&&` | 改用 `;` 并检查 `$LASTEXITCODE` |
| `\r: command not found` | `.sh` 脚本为 `CRLF` 换行 | VS Code 切 `LF` 保存或用 `sed -i 's/\r$//'` |
| 中文乱码 | `GBK` 与 `UTF-8` 混用 | 统一保存 UTF-8 无 BOM；PowerShell 跑 `chcp 65001` |
| `Address already in use` | 旧服务仍占用端口 | 查 PID 并确认是自己的旧服务后停止或换端口 |
| `Permission denied` | 权限不足、归属异常或文件被占用 | `ls -l` 排查，禁用 `chmod -R 777` |
| `curl` 参数报语法错（Win） | PowerShell 将 `curl` 映射为别名 | 改打 `curl.exe` |

- **常见错误 vs 正确做法（跨平台脚本与管道）**：

| 典型错误 | 正确做法 |
| --- | --- |
| 在 Windows PowerShell 5.1 里直接跑 `npm ci && npm run build` | 改写为 `npm ci; if ($LASTEXITCODE -eq 0) { npm run build }` |
| 在 Linux 脚本里用 `pip install pkg` 不管当前是否在 `.venv` | 统一写 `python3 -m pip install` 并前置校验 `$VIRTUAL_ENV` |
| 用 `sudo npm install -g` 或 `chmod -R 777` 强解权限错 | 排查目录归属与用户级版本管理器（`fnm`/`nvm`/`uv`） |
| 长期将项目代码放 WSL2 的 `/mnt/c/Users/...` | 将源码移入 WSL2 原生 `~/workspace/` 提升文件 IO 与监听速度 |
| 在脚本中拼接 `rm -rf $TARGET/*` 未校验变量非空 | 改为 `rm -rf "${TARGET:?}/"*`（变量为空立即报错中止） |
| 用 `curl -k` 或 `verify=False` 绕过 HTTPS 证书校验 | 修复系统根证书或改用合法 HTTPS 镜像源 |

- **终端卡死或异常排查 4 步急救**：
  1. 先按 `Ctrl + C` 尝试优雅中断；无响应时按 `Ctrl + Z` 挂起或关闭对应分屏；
  2. 涉及输出乱码或按键错位（常见于二进制文件误 `cat` 到终端），在 Linux/macOS 输入 `reset` 恢复终端状态；
  3. 遇到未知后台占用，按第 17 课用 `lsof`/`ss`/`Get-NetTCPConnection` 查清 PID 后再决定终止；
  4. 任何重要项目第一天就初始化 Git 并定期推送或离线打包备份，防止误删不可逆。

- **高风险命令人工把关清单（含 AI Agent 审批）**：

| 命令片段 | 潜在后果 | 安全替代 / 核验步骤 |
| --- | --- | --- |
| `rm -rf /` 或 `rm -rf $EMPTY/` | 系统或整盘数据永久消失 | 先 `echo` 预览路径，改用 `"${DIR:?}/"` |
| `chmod -R 777 .` | 破坏权限隔离、SSH 拒绝密钥登录 | 按最小权限 `600`/`644`/`755` 精确调整 |
| `curl URL \| bash` / `iex (irm URL)` | 未审阅直接执行远端任意代码 | 先下载文件审阅内容并核验官方 SHA256 |
| `git reset --hard` / `git push --force` | 丢失未提交修改或覆盖远端历史 | 先 `git status`、`git diff` 或创建备份分支 |
| `sudo` 修改 `/etc/` 系统配置 | 误改 `sshd_config`/`fstab` 导致失联 | 改前先 `cp file file.bak`，改后跑校验命令 |
| 导出全部 `env` 或读取 `~/.ssh/id_*` | 泄露 API Key、数据库密码与私钥 | 仅按单个非敏感键名查看，禁止整段粘贴给外部 |

- **三端快捷键与导航速查表**：

| 操作 | Windows Terminal / PowerShell | macOS (`zsh`) | Linux (`bash`) |
| --- | --- | --- | --- |
| 光标移到行首 / 行尾 | `Home` / `End` | `Ctrl + A` / `Ctrl + E` | `Ctrl + A` / `Ctrl + E` |
| 删除光标前一整行 | `Esc` 或 `Ctrl + U`（PSReadLine） | `Ctrl + U` | `Ctrl + U` |
| 删除光标前一个单词 | `Ctrl + Backspace` / `Ctrl + W` | `Ctrl + W` | `Ctrl + W` |
| 反向搜历史命令 | `Ctrl + R` | `Ctrl + R` | `Ctrl + R` |
| 中断当前进程 | `Ctrl + C` | `Ctrl + C` | `Ctrl + C` |
| 退出当前终端 / SSH | `exit` / `Ctrl + D` | `exit` / `Ctrl + D` | `exit` / `Ctrl + D` |

- **常用进阶组合速查**：

| 目标场景 | 实用组合命令 |
| --- | --- |
| 统计源码目录各扩展名文件数（Linux/macOS） | `find . -type f -not -path '*/.git/*' \| sed 's/.*\.//' \| sort \| uniq -c \| sort -nr` |
| 找出当前目录前 10 个最大文件（PowerShell） | `Get-ChildItem -Recurse -File \| Sort-Object Length -Descending \| Select-Object -First 10 Name,Length` |
| 快速起一个仅监听本机的静态文件预览 | `python3 -m http.server 8000 --bind 127.0.0.1` |
| 检查某域名 DNS 解析结果（Win/macOS/Linux） | `nslookup example.com`（Linux/macOS 也可用 `dig +short example.com`） |
| 测试远端 TCP 端口是否可达（PowerShell） | `Test-NetConnection -ComputerName 127.0.0.1 -Port 8000` |

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. 执行删除或批量覆盖命令前，先用 `pwd` 确认位置并用 `ls`/`echo` 预览命中路径；尽量使用显式相对前缀（如 `./target`），杜绝空变量展开。
2. 善用 `Ctrl + R` 反向模糊搜索历史命令替代反复按上方向键；Windows PowerShell 调用原生 HTTP 调试工具显式写 `curl.exe`。
3. 所有含空格路径一律加双引号（`"$file"`）；跨平台脚本统一 UTF-8 无 BOM + `LF` 换行，Bash 脚本开头加 `set -euo pipefail`。

### 二、常见问题与排查顺序

> 典型问题：变量为空导致 `rm -rf $DIR/` 误删上层目录、在 PowerShell 5.1 照搬 bash `&&` 报错、修改 `.zshrc`/`.bashrc` 后未 `source` 以为不生效。排查顺序：① 失控立刻 `Ctrl + C` 中断；② 带变量的写/删操作先 `echo` 打印完整路径；③ 环境变量与配置文件改动后重开终端或执行 `source`。

### 三、随身工具箱与组合用法

- **`ripgrep (rg)`**：高速文本搜索，默认忽略 `.git` 与 `node_modules`
- **`fzf`**：模糊检索历史命令、文件与 Git 分支
- **`tmux` / Windows Terminal**：分屏与常驻会话，SSH 断网不中断长任务

- **快速理解 `tmux` 断网保活（Linux / macOS / WSL2）**：

```bash
tmux new -s work          # 新建名为 work 的持久会话
# 按 Ctrl+B 再按 D 键暂离会话（后台任务继续运行）
tmux ls                   # 查看当前所有会话
tmux attach -t work       # SSH 重连后回到原现场
```

- **Windows Terminal 高效分屏快捷键**：`Alt + Shift + +`（上下分屏）、`Alt + Shift + -`（左右分屏）、`Alt + 方向键`（切换窗格）、`Ctrl + Shift + W`（关闭当前窗格）。

> **组合用法口诀**：先 `pwd` + `ls` 确认位置 → `rg` 搜内容、`find` 找文件 → 复杂操作先通过 `| less` 或 `echo` 预览，确认无误再落盘执行。
