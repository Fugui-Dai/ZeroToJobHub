# 命令行终端与开发环境通用基础：Win / macOS / Linux（24 课 + 2 附录）

> **官方下载、环境安装与权威文档直链**（适配基线：`PowerShell 5.1/7 · zsh · bash · OpenSSH` · 核验 `2026-12`）：[Microsoft Learn PowerShell](https://learn.microsoft.com/en-us/powershell/) · [Windows Terminal 官方页](https://learn.microsoft.com/en-us/windows/terminal/) · [Homebrew 官网](https://brew.sh/) · [GNU Bash 手册](https://www.gnu.org/software/bash/manual/) · [OpenSSH 官网](https://www.openssh.com/) · [Git 官网](https://git-scm.com/)
> *安全提示：一律从上方 `https://` 官网或系统自带包管理器安装，拒绝陌生“一键环境包”与破解脚本；任何涉及删除文件、改权限或改注册表的命令，**先看懂路径再回车！***

> **前置知识与本课定位**：学完 [《彻底零基础第一公里》](../computer-basics-first-mile/零基础电脑与数字素养先导课_第一公里必修.html) 即可开读。无论你以后学 Python、Go、Java、前端、Docker、Linux、嵌入式，还是用 Claude Code / Codex / Antigravity CLI，**80% 的零基础入门卡顿其实不是代码太难，而是终端路径、`PATH`、权限、编码、端口和包管理器没搞明白！** 这 24 课专门把这座桥铺平。

## 阶段一：破除黑框恐惧，建立终端空间感（第 1–5 课）

### 第 1 课 `【零基础必修】` 终端（Terminal）与 Shell 到底是什么？

**生活类比**：鼠标点桌面图标像“看菜单指菜”，命令行像“直接跟厨房报精准菜名”。黑框一点都不神秘，它只是把你平时用鼠标做的“打开文件夹、重命名、运行软件、查看文字”变成**可复制、可重复、可批量执行**的文字指令。

先分清三个常混的词：
- **终端（Terminal）**：外面的窗口壳（如 Windows Terminal、macOS 终端、iTerm2、VS Code 底部终端）；
- **Shell（命令解释器）**：住在窗口里真正听懂并执行命令的程序（Windows 常见 `PowerShell` / 旧版 `cmd`；macOS 默认 `zsh`；Linux 默认 `bash`）；
- **命令行工具（CLI）**：你调用的具体干活软件（如 `git`、`python`、`node`、`docker`）。

**高频误区纠偏**：别把 `PowerShell` 和旧 `cmd` 混为一谈！现代 Windows 教程推荐优先用 **PowerShell**（注意 Windows 自带的是 PowerShell 5.1，**不支持 bash 的 `&&` 链式连接**，多条命令用 `;` 分隔并检查 `$LASTEXITCODE`）。

**今日实操**：
- Windows：按 `Win` 键输入 `Terminal` 打开，输入 `echo hello` 回车；
- macOS：`Cmd + Space` 输入 `Terminal` 打开，输入 `echo hello` 回车；
- Linux：`Ctrl + Alt + T` 打开，输入 `echo hello` 回车。

<details>
<summary>自测：为什么很多教程让你打开终端而不是一直用鼠标点？</summary>
1) 一条命令能精确完成鼠标点 50 次的操作；2) 报错信息清晰可复制给文档或 AI 排查；3) 程序员与服务器绝大多数场景（Docker、SSH、CI/CD、AI CLI）只有命令行界面。
</details>

### 第 2 课 `【零基础必修】` 读懂命令行的“语法公式”

几乎所有命令都遵循同一个极简公式：

```text
命令名  [子命令]  [选项/开关]  [参数]
```

拆解一个真实例子：

```bash
git clone --depth 1 https://github.com/example/repo.git
```

- `git`：命令名（叫谁干活）
- `clone`：子命令（做什么动作）
- `--depth 1`：选项/开关（怎么干：只拉取最近 1 次提交；短横线 `-` 后通常跟单字母，双横线 `--` 后跟完整单词）
- `https://...`：参数（对谁干）

**万用保命参数**：遇到任何不认识的命令，先加 `--help`（Windows PowerShell 可用 `Get-Help 命令名`）或 `-v` / `--version`，永远先查说明书再瞎猜！

### 第 3 课 `【零基础必修】` 目录树、绝对路径与相对路径（核心！）

**生活类比**：绝对路径是“中国 XX 省 XX 市 XX 路 18 号”（无论你站在哪都能寄到）；相对路径是“出门左转第二家”（**取决于你当前站在哪个房间**）。

| 符号 | 含义 | 示例 |
| --- | --- | --- |
| `.` | 当前所在目录 | `python ./app.py` |
| `..` | 上一层父目录 | `cd ..`（退回上一级） |
| `~` | 你的用户主目录 | `cd ~`（Win 约等于 `C:\Users\你的用户名`） |
| `/` 与 `\` | 路径分隔符 | macOS/Linux 用 `/`；Windows 习惯用 `\`，但现代程序与 URL 多数也兼容 `/` |

**新手第一大坑**：**路径里包含空格或中文！** 如果路径是 `C:\Users\张三\My Project\a.py`，终端会以为是两个参数！习惯：**项目文件夹一律用英文 + 数字 + 短横线**（如 `D:\code\my-app`）；遇到含空格路径，必须用**双引号**包裹：

```powershell
cd "C:\Users\Demo\My Project"
```

### 第 4 课 `【零基础必修】` 四个最省命的键盘快捷键（告别手敲）

1. **`Tab` 自动补全**：输入前两个字母按 `Tab`，让终端帮你补完长文件名（防拼错神技！）；
2. **`↑` / `↓` 方向键**：翻看刚才敲过的历史命令；
3. **`Ctrl + C` 强制中断**：程序卡死、跑进死循环或想放弃当前输入时按它（**注意：在终端里复制文字通常是 `Ctrl + Shift + C` 或选中后右键 / macOS `Cmd + C`！**）；
4. **`Ctrl + L`（或输入 `clear`）**：清屏让视野干净。

**今日实操**：在终端输入 `cd ` 后按两次 `Tab` 感受自动提示。

### 第 5 课 `【核心必学】` 跨平台文件与目录安全操作

下方交互工具可直接切换对比 Windows PowerShell、macOS zsh 与 Linux bash 的日常命令与高频报错：

> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `terminal_cmd_translator`。

**极高危红线警示**：终端里的删除命令（`rm -rf`、`Remove-Item -Recurse -Force`）**不会经过回收站**，回车即永久消失！执行任何删除前养成 **3 秒确认习惯**：
1. 先跑 `pwd` 确认自己站在哪；
2. 先用 `ls` 看看会被删掉什么；
3. 严禁对 `/`、`~`、`C:\`、`*` 执行递归强删；
4. 让 AI 代理执行删除前，**必须逐字检查完整目标路径**。

<details>
<summary>自测：为什么刚新建了文件却报错 No such file or directory？</summary>
90% 是当前工作目录不对（你以为在项目文件夹里，其实还在主目录）。先用 pwd 查看当前位置，再用 ls 确认文件名大小写与扩展名（Windows 默认有时会隐藏 .txt 后缀！）。
</details>

## 阶段二：彻底吃透环境变量、`PATH` 与权限（第 6–10 课）

### 第 6 课 `【零基础必修】` 为什么装完 Python/Node/Git 还提示“不是命令”？

这是全网新手**排名第 1 的卡关点**！当你输入 `python` 并回车，系统不会把整块硬盘翻个底朝天找 `python.exe`，它只会按照一张叫 **`PATH`（路径清单）** 的目录名单顺序挨个找：
- 找到了 → 立刻启动它；
- 全名单找遍都没找到 → 报错 `command not found` / `不是内部或外部命令`。

**生活类比**：`PATH` 就是你手机里的“通讯录”。软件装好了等于朋友搬到这座城市了，但**没把他的电话存进通讯录**，你喊他名字系统当然找不到！

**排查 3 步法**：
1. 关掉旧终端并**重新打开一个新终端**（新安装的 PATH 变更不会自动刷新到已经开着的旧窗口！）；
2. 用命令查看系统找没找到：`Get-Command python`（Win）或 `which python3`（macOS/Linux）；
3. 如果找不到，去官方安装路径确认它到底装在哪，再按官方说明把该 `bin` 目录加入用户环境变量 `PATH`。

### 第 7 课 `【核心必学】` 环境变量是什么？为什么绝不能把密码写死在代码里？

环境变量就是运行在系统/终端里的 **“键值对便签”**（如 `API_KEY=xxx`、`PORT=8080`）。
- **好处 1**：同一份代码在开发机用测试库地址，在服务器用正式库地址，不用改代码；
- **好处 2（安全红线）**：把 `OPENAI_API_KEY`、数据库密码放进环境变量或 `.env`（**务必写入 `.gitignore`！**），绝不直接硬编码写进公开代码仓库。

```powershell
# Windows PowerShell 仅当前窗口临时生效
$env:APP_PORT="8080"
echo $env:APP_PORT
```

```bash
# macOS / Linux 仅当前窗口临时生效
export APP_PORT="8080"
echo "$APP_PORT"
```

### 第 8 课 `【核心必学】` 文件权限、管理员与 `sudo` 安全准则

- **Windows**：平时用普通终端即可；只有安装系统级驱动/工具时才右键“以管理员身份运行”。
- **macOS / Linux**：用 `ls -l` 查看权限（如 `-rwxr-xr-x`，依次表示 **拥有者 / 用户组 / 其他人** 的读 `r`、写 `w`、执行 `x`）。给自己的脚本加执行权限用 `chmod +x run.sh`。

**严重误区纠偏**：遇到 `Permission denied` 时，**千万别学网上瞎贴 `chmod -R 777` 或全程用 `root/sudo` 跑项目！** 正确顺序是：先看是谁的文件（`ls -l`）→ 是不是该放到自己的 `~` 用户目录而不是系统目录 `/usr` → 只给最小必要权限。

### 第 9 课 `【核心必学】` UTF-8 编码与换行符 `CRLF` vs `LF`

为什么同一段中文代码，在 macOS/Linux 上好好的，一到 Windows 上就变 `乱码` 或者脚本报 `\r: command not found`？
1. **字符编码**：历史上 Windows 中文环境常用 `GBK`，而网页、Git、Python 3、JSON 和 Linux/macOS 世界标准是 **`UTF-8`**。习惯：所有源码、Markdown、CSV 统一保存为 **UTF-8（无 BOM）**；在 PowerShell 临时切 UTF-8 可跑 `chcp 65001`。
2. **换行符**：Windows 默认每行末尾是 `CRLF`（`\r\n`），Linux/macOS 是 `LF`（`\n`）。在 VS Code 右下角点击 `CRLF/LF` 即可切换，跨平台 shell 脚本**必须存为 `LF`**。

### 第 10 课 `【核心必学】` 配置文件在哪里？（`.bashrc` / `.zshrc` / `$PROFILE`）

每次关掉终端，临时设的 `export` 就会消失。想让别名、提示符或工具路径**每次打开终端自动加载**，需要写进你的 Shell 启动配置文件：
- Windows PowerShell：输入 `$PROFILE` 查看文件路径；
- macOS zsh：`~/.zshrc`（修改后执行 `source ~/.zshrc` 生效）；
- Linux bash：`~/.bashrc`（修改后执行 `source ~/.bashrc` 生效）。

**安全习惯**：改配置文件前先复制一份备份（如 `cp ~/.zshrc ~/.zshrc.bak`），改坏了随时秒还原。

## 阶段三：输出重定向、管道、搜索与包管理器（第 11–15 课）

### 第 11 课 `【核心必学】` 标准输入/输出/错误（`stdin` / `stdout` / `stderr`）

每个命令行程序天生有 3 根管子：
- `0 stdin`（标准输入）：你敲进去的文字；
- `1 stdout`（标准输出）：正常打印的结果；
- `2 stderr`（标准错误）：报错和警告信息。

重定向让你可以把结果存成文件，方便以后发给同事或让 AI 分析：

```bash
# > 会覆盖原文件；>> 会在文件末尾追加
python app.py > run.log 2>&1
```

上行意思是：把正常输出和报错**全部**存进 `run.log` 文件。

### 第 12 课 `【核心必学】` 管道符 `|`：把小工具串成流水线

管道符 `|` 的意思极度优雅：**把左边命令吐出来的结果，直接喂给右边命令接着处理。**

```bash
# 在当前项目所有 .py 文件里查 "TODO"，并统计一共多少行
grep -rn "TODO" . | wc -l
```

在 Windows PowerShell 中也能用面向对象管道（更强！）：

```powershell
Get-ChildItem -File | Sort-Object Length -Descending | Select-Object -First 5
```

### 第 13 课 `【核心必学】` 文本查找与日志查看（`grep` / `Select-String` / `tail`）

看 10 万行日志绝对别用记事本双击硬开（会卡死！），直接用终端切头尾或按关键词筛：
- macOS / Linux：`head -n 20 app.log`（看前 20 行）、`tail -f app.log`（**实时滚动盯新报错**）；
- Windows PowerShell：`Get-Content app.log -Tail 20 -Wait`（等效实时盯日志）。

### 第 14 课 `【核心必学】` 包管理器：告别满网找“高速下载站”

包管理器就像**官方干净版的应用商店命令行**，自动帮你下载、校验、安装、升级和卸载工具，彻底远离捆绑全家桶：
- **Windows**：系统自带 **`winget`**（如 `winget install Git.Git`）；
- **macOS**：业界标准 **`Homebrew`**（[brew.sh](https://brew.sh/)，`brew install git`）；
- **Ubuntu/Debian Linux**：系统自带 **`apt`**（`sudo apt update && sudo apt install -y git`）。

### 第 15 课 `【核心必学】` 语言包与多版本共存（虚拟环境直觉）

**最常见的灾难**：A 项目需要 Python 3.10 + 旧版库，B 项目需要 Python 3.12 + 新版库，全都 `pip install` 装在系统全局里，结果装完 B 把 A 搞崩了！

**黄金铁律**：**每个项目必须住进自己独立的“小隔间”（虚拟环境 / 版本管理器）！**
- Python：`python -m venv .venv`（或现代工具 `uv`）；
- Node.js：`nvm` / `fnm` 管理 Node 版本，依赖装在项目自己的 `node_modules` 里；
- Go / Rust / Java：也都有各自的项目依赖清单（`go.mod` / `Cargo.toml` / `pom.xml`）。

<details>
<summary>自测：为什么绝不应该把所有 Python 包都装进系统全局环境？</summary>
不同项目常依赖互相冲突的库版本。给每个项目建独立虚拟环境 .venv，删掉重建只要几秒，绝不会污染系统或其他项目。
</details>

## 阶段四：网络、端口、进程、SSH 与镜像排错（第 16–20 课）

### 第 16 课 `【核心必学】` `localhost`、`127.0.0.1`、`0.0.0.0` 与端口

**生活类比**：IP 地址是**写字楼街道地址**，端口号（如 `8000`、`3000`、`5432`）是**楼里的房间号**。
- `localhost` / `127.0.0.1`：**仅自己这台电脑内部能访问**的回环地址（安全默认）；
- `0.0.0.0`：监听本机所有网卡，**同局域网设备也能访问**（公网服务器务必配合防火墙，**切勿把数据库端口 3306/5432/6379 裸露到公网！**）。

### 第 17 课 `【核心必学】` “端口被占用”30 秒安全排错

启动本地网页或后端报 `Address already in use` 时，通常是你上次开的终端窗口没关彻底：
1. 查占用该端口的进程 `PID`（详见第 5 课互动工具「端口与进程」页签）；
2. 确认它是你自己的旧服务进程（**别乱杀系统关键进程！**）；
3. 关闭它，或者直接给新服务换个端口（如 `8001`）。

### 第 18 课 `【核心必学】` 用 `curl` 和 `ping` 快速测连通性

不要只会靠浏览器白屏干瞪眼！
- `curl -i http://127.0.0.1:8000/health`：直接查看 HTTP 状态码（`200` 正常、`404` 路径不对、`500` 服务端代码崩了）与返回头；
- `curl -I https://example.com`：只拉响应头，快速测外网域名和 HTTPS 是否正常。
- **小提示**：Windows PowerShell 5.1 里 `curl` 是 `Invoke-WebRequest` 的别名，想用原版请打 **`curl.exe`**。

### 第 19 课 `【核心必学】` SSH 远程登录与密钥对（开发者必备）

连接云服务器、树莓派、Linux 开发机，行业标准是 **SSH（加密远程终端）**：
1. 在本机生成一把“锁 + 钥匙”：`ssh-keygen -t ed25519`；
2. `.pub` 结尾的是**公钥（锁）**，可以放心放到远端服务器的 `~/.ssh/authorized_keys`；
3. **没有 `.pub` 后缀的是私钥（钥匙），绝对不能发给任何人、截图或提交 Git！**

### 第 20 课 `【进阶精通】` 镜像源、代理环境变量与不关安全校验底线

国内网络偶尔拉取 npm / PyPI / Docker Hub 超时时，**优先切换到官方或知名高校/大厂的 HTTPS 镜像源**（如清华 TUNA 等，核对 `https://` 域名）。如需临时走本地代理，只对当前终端设 `HTTP_PROXY` / `HTTPS_PROXY`。**严禁为了省事随意关闭 TLS/SSL 证书校验（如 `--insecure` 或 `verify=False`）！**

## 阶段五：轻量自动化、与 AI CLI 协作及毕业通关（第 21–24 课）

### 第 21 课 `【核心必学】` 写你的第一个自动化小脚本

把每天要重复敲的 5 条命令写进文本文件，就能一键跑完：
- macOS / Linux (`setup.sh`)：第一行写 `#!/usr/bin/env bash` 与 `set -e`（出错立即停，防连锁灾难！），然后 `chmod +x setup.sh && ./setup.sh`；
- Windows PowerShell (`setup.ps1`)：先用 `Get-Content` 检查脚本内容再运行。**网上来历不明的 `.sh`/`.ps1` 一键脚本，绝不直接 `curl | bash` 盲跑！**

### 第 22 课 `【核心必学】` 看懂 AI Agent / CLI 的终端执行请求

使用 Claude Code、Codex CLI、Antigravity 等 AI 代理时，它经常会向你请求执行终端命令。你不需要自己手背所有参数，但**必须具备“审批把关能力”**：
- **安全可放行**：`ls`、`cat`、`git status`、`git diff`、`pytest`、`node --check`；
- **必须暂停看清再同意**：`rm`、`Remove-Item`、`sudo`、改 `~/.ssh`、改全局 `PATH`、执行 `curl ... | sh`、安装陌生第三方包。

### 第 23 课 `【核心必学】` 压缩包、备份与 Git 基础衔接

学完终端，立刻就能无痛衔接 [《Git、Maven 与 Gradle》](../git-maven-gradle-course/Git_Maven_Gradle_零基础到协作教程.html)！记住命令行里最常用的两个备份命令：
- 打包：`tar -czf backup.tar.gz my-project/`
- 解包：`tar -xzf backup.tar.gz`

### 第 24 课 `【通关实战】` 终端毕业小项目：3 分钟搭建干净隔离的跨平台工作区

不用背题，亲手完成这 6 步就算彻底通关：
1. 在桌面以外建英文目录 `workspace/cli-check`；
2. 用命令进入它并创建 `notes.md` 与 `logs/` 子目录；
3. 把当前目录列表重定向写入 `logs/files.txt`（UTF-8）；
4. 用命令查找 `logs/files.txt` 中是否包含 `notes.md`；
5. 检查 `git --version`、`python --version`（或 `python3 --version`）及对应 `PATH` 位置；
6. 最后确认你站在 `workspace/` 目录，用交互检查确认无误后删掉临时练习文件夹 `cli-check`。

<details>
<summary>自测：拿到一条 AI 给你的命令，按下回车前必查哪 3 件事？</summary>
1) 这条命令是只读查询，还是会删除/覆盖/联网上传？2) 目标路径是不是我当前项目的正确路径（没有误指系统盘或主目录）？3) 有没有需要 sudo、关闭 SSL 校验或泄露密钥的可疑参数？
</details>

## 附录

### 附录 A 命令行高频符号与名词速查表

| 符号 / 名词 | 大白话含义 | 常见例子 |
| --- | --- | --- |
| `PATH` | 系统找命令的通讯录目录列表 | `which git` / `Get-Command git` |
| `~` | 当前用户的家目录 | `~/.ssh`、`~/Desktop` |
| `.` / `..` | 当前目录 / 上一级目录 | `cd ..`、`./run.sh` |
| `|` | 管道（把上一步结果交给下一步） | `grep err app.log \| wc -l` |
| `>` / `>>` | 输出覆盖写入文件 / 追加到文件末尾 | `echo ok > out.txt` |
| `2>&1` | 把报错输出合并到正常输出 | `python a.py > log.txt 2>&1` |
| `Ctrl+C` | 强制中断当前运行的命令 | 停掉本地服务器或死循环 |
| `PID` | 进程身份证号（Process ID） | 查端口占用后按 PID 结束进程 |
| `CRLF` / `LF` | Win 换行符 / macOS 与 Linux 换行符 | Shell 脚本务必保存为 `LF` |

### 附录 B 零基础 8 大常见终端卡点排错清单

1. **命令找不到**：先重开终端 → `which` / `Get-Command` 查是否在 `PATH` → 确认没拼错（如 macOS/Linux 常是 `python3` 而非 `python`）。
2. **文件找不到**：`pwd` 看当前位置，`ls` 看准确大小写与隐藏扩展名，含空格路径加双引号。
3. **PowerShell 报 `&&` 语法错**：Windows PowerShell 5.1 不支持 `&&`，改用 `;` 并检查 `$LASTEXITCODE`。
4. **中文乱码**：统一 UTF-8 无 BOM；PowerShell 先执行 `chcp 65001`。
5. **端口被占用**：按第 5 课工具查对应端口 `PID`，确认是旧服务后停掉或换端口。
6. **无权限**：别无脑 `777`，先检查目录归属与是否有其他软件锁住文件。
7. **删错担忧**：记住终端删除不进回收站；重要项目第一天就初始化 Git 做版本备份！
8. **脚本刚改完不生效**：如果是 `~/.zshrc` / `~/.bashrc` 改完要跑 `source` 或新开终端；如果是服务进程要重启服务。

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 敲 `rm -rf` 或批量覆盖前，先换成 `ls` 或加 `echo` 预览一遍命中哪些文件；删除大目录养成 `rm -rf ./target`（带 `./` 看清当前 `pwd`！）。
2. 别每次上下箭头翻 50 次历史：`Ctrl+R` 反向模糊搜历史命令，效率立涨 10 倍；`!!` 重跑上一条命令。
3. 多行脚本或排查命令先用引号包住含空格的路径（`"$file"`），Windows PowerShell 里调真 curl 请写 `curl.exe`。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：删文件手抖 `rm -rf $DIR/` 而 `$DIR` 为空变量直接灾难级清目录，或 Windows 照搬 bash `&&` 报语法错。救火顺序：① 立即 `Ctrl+C` 中断；② 凡带变量的删除先用 `echo` 打印路径核验；③ 养成删除前 `pwd` 看当前目录的肌肉记忆。

### 三、随身工具箱与老手组合口诀
- ripgrep (`rg`)（比老 grep 快十倍，默认忽略 `.git`/`node_modules`）
- fzf（模糊搜索历史命令、文件、Git 分支神器）
- tmux / Windows Terminal（分屏常驻会话，SSH 断网不杀任务）

> **组合用法口诀**：先 `pwd` + `ls` 确认位置 → `rg` 搜内容、`find` 找文件 → 复杂命令用 `| Out-Host` 或 `| less` 预览，确认无误再落盘执行。

### 四、「一招验真」带徒弟自检
- **通关动作**：盲敲出查看当前绝对路径、按关键词搜目录内文本、把结果追加写进临时文件再看最后 5 行的 3 条命令（Win PowerShell 或 Bash 二选一跑通）。
