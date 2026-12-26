## 阶段一：电脑、Linux 入门与日常操作（第 1～6 课）

> **阶段目标**：彻底摆脱对“黑框框命令行”的恐惧，搞懂服务器长什么样，能独立在 Linux 里找文件、改配置、管权限、装软件、远程登录、管进程和查日志。

### 第 1 课：认识电脑、服务器和命令行
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**服务器就是一台没有显示器、专门 24 小时不关机干活的强壮电脑；命令行就是用“打字发指令”代替“点鼠标”和它对话。**

#### 核心知识（大白话精讲）
如果你以前只用过 Windows 或手机，第一次看到黑色窗口可能会发懵。其实每台电脑（包括云服务器）本质上都是由 **四大件** 组成的：

| 硬件 | 生活类比 | 干什么用 | 运维常担心的问题 |
| :--- | :--- | :--- | :--- |
| **CPU（处理器）** | 厨师 / 大脑 | 负责做计算、处理请求 | 厨师忙不过来（CPU 100%，网页变卡） |
| **内存（RAM）** | 厨房操作台 | 临时放正在运行的程序和数据，**断电清空** | 操作台堆满了（OOM 内存爆掉，程序被杀） |
| **硬盘（Disk / SSD）** | 冰箱 / 仓库 | 永久存文件、数据库、日志，**断电不丢** | 冰箱塞爆了（磁盘 100%，啥都存不进去） |
| **网卡（Network）** | 外卖窗口 / 电话线 | 收发外界发来的请求和数据 | 窗口堵了或网线断了（连不上、超时） |

**为什么公司服务器几乎全用 Linux，而不用 Windows？**
1. **省资源**：Windows 光维持漂亮的桌面、动画、弹窗就要吃掉不少内存和 CPU；Linux 可以干脆不装桌面，把算力全留给网站和数据库。
2. **免费且稳**：Linux 开源免费（比如 Ubuntu、Debian、Rocky Linux），连续运行一两年不重启都很常见。
3. **适合自动化**：点鼠标没法复制给 100 台机器；把命令写成一行文字，就能批量发给 100 台服务器同时执行。

**认识你的两个新朋友**：
- **终端（Terminal）**：那个黑框框窗口本身，负责显示文字、接收你打的字。
- **Shell / Bash**：坐在终端里面的“翻译官”。你敲一句命令按回车，Bash 把它翻译给 Linux 内核去干活，再把结果打印给你。

**看懂最左边的提示符**：`alice@ubuntu-lab:~$`
- `alice`：你当前登录的用户名。
- `@ubuntu-lab`：你当前在哪台电脑上（主机名 `ubuntu-lab`）。
- `~`：你现在站在哪个文件夹里（`~` 是一个缩写，代表“你自己的家目录”，比如 `/home/alice`）。
- `$`：表示你是**普通用户**；如果你看到的是 `#`，说明你是权限极高的**超级管理员（root）**，敲命令要格外小心！

#### 动手实操 / 真实示例
> **运行环境**：Linux、macOS 终端，或 Windows 的 WSL2 (Ubuntu)。

依次敲下下面每条命令，每条敲完按回车（`#` 后面是中文注释，不用敲）：

```bash
whoami          # 问电脑：我是谁？（打印当前用户名）
hostname        # 问电脑：这台机器叫什么名字？
pwd             # Print Working Directory：我现在站在哪个文件夹？
uname -a        # 查看操作系统和内核版本（Linux 排障常看）
date            # 查看服务器当前时间（注意是不是 UTC 时区！）
history         # 查看我刚才敲过哪些命令
clear           # 把黑框框屏幕清干净（快捷键 Ctrl + L 也可以）
```

**三个让你立刻变快的按键技巧**：
1. **`Tab` 键（自动补全）**：敲了命令或文件名的前两三个字母，按一下 `Tab`，电脑自动帮你补齐，既快又不拼错！按两下会列出所有候选项。
2. **方向键 `↑` / `↓`**：调出之前敲过的命令，不用重打。
3. **`Ctrl + C`**：发现命令卡住或敲歪了？按它立刻中断当前动作，**绝对不会弄坏电脑**。

#### 新手最容易踩的坑
1. **分不清大小写和空格**：Linux 严格区分大小写（`ls` 和 `LS` 不是一回事），命令和参数之间**必须有空格**（如 `uname -a`，写成 `uname-a` 会报 `command not found`）。
2. **把提示符 `$` 也复制进去敲**：教程里写 `$ pwd` 只是示意你在终端输入 `pwd`，如果连 `$` 一起粘贴会报错。
3. **用了中文全角符号**：命令行只认英文半角标点（`-`、`:`、`"`、`/`），一旦输入法切成中文打了全角引号 `“` 或短横线 `—`，命令一定会莫名其妙报错。

#### 小练习与思考
1. 在你的终端里运行 `pwd` 和 `whoami`，观察路径里有没有出现你的用户名。
2. 敲 `his` 然后按 `Tab` 键，看看发生了什么；再运行 `date` 看看当前是东八区（CST / +0800）还是世界标准时间（UTC）。

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 如果你的用户名是 `alice`，那么 `pwd` 通常输出 `/home/alice`（macOS 是 `/Users/alice`，`root` 用户是 `/root`）。这说明一打开终端，你默认就在自己的“家目录”里。
2. 敲 `his` 按 `Tab` 通常会自动补全成 `history`。很多初学者看到 `date` 输出 `UTC` 会困惑——云服务器默认大多是 UTC 时间（比北京时间慢 8 小时），以后查日志时一定要记得换算时区！

</details>

---

### 第 2 课：Linux 文件夹与文件操作
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**Linux 没有 C 盘、D 盘，所有文件都挂在一棵名叫 `/`（根目录）的倒置大树下面；命令行里没有“回收站”，`rm` 删掉通常就真没了。**

#### 核心知识（大白话精讲）
Windows 按盘符分家（`C:\`、`D:\`），而 Linux 只有一棵树，顶端的树根叫做 `/`（斜杠，英文 root directory）。记住下面这 6 个最常见的“房间”就够用很久了：

| 路径 | 人话解释 | 典型放什么 |
| :--- | :--- | :--- |
| `/` | 整栋楼的总入口（根目录） | 下面挂着所有其他文件夹 |
| `/home/你的名字` | 你的私人卧室（缩写 `~`） | 日常练习文件、个人配置 |
| `/etc` | 总配电箱 / 说明书柜 | 系统和软件的配置文件（如 `/etc/nginx`） |
| `/var/log` | 监控录像室 | 各种软件和系统的日志文件 |
| `/tmp` | 临时快递暂存区 | 临时文件，重启可能会被系统清空 |
| `/usr/bin` | 工具箱 | 大部分平时敲的命令程序就在这里 |

**路径的两种写法（必懂！）**：
- **绝对路径**：从树根 `/` 开始写完整地址，不管你人在哪都能找准。例如 `/var/log/syslog`。
- **相对路径**：相对于“你当前站的位置”来找。记住两个魔法符号：
  - `.` 表示**当前文件夹**；
  - `..` 表示**上一级文件夹**。

**查大文件 vs 小文件怎么选？**
- 几行的小文件用 `cat` 一股脑打到屏幕；
- 几千行的日志用 `less` 分页看（按空格翻页，按 `q` 退出）；
- 只想瞄开头/结尾用 `head` / `tail`；
- 想实时盯着不断刷新的日志用 `tail -f`。

#### 动手实操 / 真实示例
> **运行环境**：Linux / WSL2 / macOS 终端。

```bash
# 1. 创建练习目录并走进去（-p 表示父目录不存在就顺手一起建）
mkdir -p ~/linux-lab/notes
cd ~/linux-lab/notes
pwd                          # 确认自己在 ~/linux-lab/notes

# 2. 新建、查看、复制、改名（移动）文件
touch hello.txt              # 创建一个空文件
echo "第一行：你好 Linux" > hello.txt    # 写入内容（> 会覆盖原内容）
echo "第二行：加油学习" >> hello.txt     # 追加内容（>> 不覆盖，接在末尾）
cat hello.txt                # 查看全部内容
ls -la                       # 列出当前目录所有文件（含以 . 开头的隐藏文件和权限）

cp hello.txt backup.txt      # 复制一份叫 backup.txt
mv backup.txt old.txt        # mv 同目录就是“改名”，跨目录就是“移动”

# 3. 退回上一级，再删掉刚才那个练习副本（加 -i 会礼貌问你确认！）
cd ..
rm -i notes/old.txt          # 按 y 回车确认删除
```

**两个编辑文字的工具：新手先用 `nano`，再学 `vim` 保命**：
- **`nano notes/hello.txt`**：底部有中文/英文按键提示（`^` 代表 `Ctrl`）。直接打字 → `Ctrl + O` 回车保存 → `Ctrl + X` 退出。
- **`vim notes/hello.txt`**（几乎所有精简服务器都预装了，必须会**进、改、退**）：
  1. 刚进去是“命令模式”，按键盘 `i` 进入编辑模式（左下角出现 `INSERT`）；
  2. 正常修改文字；
  3. 按 `Esc` 回到命令模式；
  4. 输入 `:wq` 回车 = 保存并退出；如果改乱了不想保存，输入 `:q!` 回车 = 强制放弃并退出！

#### 新手最容易踩的坑
1. **`rm` 没有回收站！** 永远不要习惯性敲 `rm -rf *` 或 `rm -rf /某变量/`（如果变量刚好是空的，就变成删根目录灾难）。删之前先用 `ls` 看一眼、尽量用 `rm -i` 或明确写出完整名字。
2. **找不到文件 `No such file or directory`**：90% 是因为你用相对路径时“站错了目录”，先敲 `pwd` 和 `ls` 确认自己在哪。
3. **被困在 `vim` 里出不来**：别慌，狂按两下 `Esc` 键，然后输入 `:q!` 按回车就出来了。

#### 小练习与思考
1. 在 `~/linux-lab` 下创建一个 `logs` 文件夹，里面写一个至少 15 行的文件 `test.log`，分别用 `head -n 3` 和 `tail -n 5` 查看它的头 3 行和尾 5 行。
2. 用 `ls -la ~` 看看你的家目录下有哪些以 `.` 开头的隐藏文件（例如 `.bashrc`）。

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 可以这样快速造一个 15 行文件并验证：
```bash
mkdir -p ~/linux-lab/logs
seq 1 15 > ~/linux-lab/logs/test.log   # seq 生成 1 到 15 的数字
head -n 3 ~/linux-lab/logs/test.log    # 输出 1, 2, 3
tail -n 5 ~/linux-lab/logs/test.log    # 输出 11, 12, 13, 14, 15
```
2. Linux 里凡是名字以点 `.` 开头的文件默认是“隐藏文件”（通常是配置文件，比如 `.bashrc`、`.gitignore`），普通 `ls` 看不到，必须加 `-a` 参数（all）。

</details>

---

### 第 3 课：Linux 用户、权限与防误删
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**Linux 是个管理严格的办公大楼：每个人（用户）有自己的工牌编号（UID），每个文件门上都挂着一张纸条，写清“主人、同组同事、外人”分别能不能读、改、运行。**

#### 核心知识（大白话精讲）
**为什么需要权限？**  
一台服务器常常同时跑着网站、数据库、定时脚本和多个运维人员。如果谁都能随便删掉数据库文件，或者随便看别人密码，系统一天都撑不过去。

- **普通用户**：只能在自己被允许的范围内折腾，比如普通用户改不了 `/etc/nginx/`。
- **`root`（超级管理员，UID 固定为 0）**：大楼总钥匙，无所不能——正因如此，**平时干活绝不直接用 `root` 登录乱敲**，防止手滑误删全系统。
- **`sudo`（借用一下总钥匙）**：在命令前面加 `sudo`（Super User DO），输入自己密码后，临时以管理员身份执行**这一条**命令。

**30 秒看懂 `ls -la` 左侧那串天书**：`-rwxr-xr--`  
拆成 4 小段就秒懂：

| 段落 | 示例 | 含义 |
| :--- | :--- | :--- |
| 第 1 个字符 | `-` 或 `d` 或 `l` | 文件类型：`-` 普通文件，`d` 文件夹，`l` 快捷方式（软链接） |
| 第 2～4 位 | `rwx` | **主人（Owner / u）** 的权限 |
| 第 5～7 位 | `r-x` | **同组人（Group / g）** 的权限 |
| 第 8～10 位 | `r--` | **其他人（Others / o）** 的权限 |

每个字母对应一个数字（方便速记）：**`r`（读）= 4，`w`（写/改）= 2，`x`（执行/进入文件夹）= 1，`-`（无）= 0**。每组把 3 个数字相加就是一位权限码！

| 常见数字 | 对应字母 | 人话解释与典型用途 |
| :---: | :---: | :--- |
| **`644`** | `rw-r--r--` | 普通文本/配置文件：主人可读写，别人只能看 |
| **`755`** | `rwxr-xr-x` | 文件夹或可执行程序/脚本：主人全能，别人能读和运行/进入 |
| **`600`** | `rw-------` | **高机密文件**（如 SSH 私钥、密码文件）：只有主人自己能读写，别人看都不让看 |
| **`777`** | `rwxrwxrwx` | **千万别乱用！** 所有人都能随便改删，是新手最常犯的安全大忌 |

#### 动手实操 / 真实示例
> **运行环境**：Linux / WSL2 / macOS 终端。

```bash
id                             # 查看我的 UID（用户编号）、GID（组编号）和所属组
mkdir -p ~/linux-lab/perm && cd ~/linux-lab/perm

echo "echo 我运行成功啦!" > say.sh
ls -l say.sh                   # 刚建的文件默认通常是 -rw-r--r-- (644)，没有 x 执行权限
./say.sh                       # 会报错：Permission denied（权限被拒绝）

chmod +x say.sh                # 给它加上“可执行”权限（或者 chmod 755 say.sh）
./say.sh                       # 现在输出：我运行成功啦!

# 模拟保护敏感配置
echo "DB_PASS=secret123" > secret.env
chmod 600 secret.env           # 仅自己可读写
ls -l secret.env               # 检查是否变成 -rw-------

# 修改文件主人（需要 sudo 借管理员权限）
# 语法：sudo chown 用户名:用户组 文件名
sudo chown "$USER":"$USER" secret.env
```

#### 新手最容易踩的坑
1. **一遇到 `Permission denied` 就瞎敲 `chmod 777`**：这就像打不开家门干脆把防盗门拆了。正确做法是先用 `ls -l` 看清主人是谁、当前用户是谁，再精准用 `chown` 或 `chmod 644/755/600` 修复。
2. **给文件夹漏了 `x` 权限**：对文件夹来说，`x` 不是“运行”，而是“**能不能 `cd` 进去**”。一个目录如果只有 `r` 没有 `x`，你连里面的文件都访问不了。
3. **SSH 私钥权限太宽被拒**：以后连服务器如果遇到 `UNPROTECTED PRIVATE KEY FILE!`，八成是私钥不是 `600`（敲 `chmod 600 私钥文件` 立刻解决）。

#### 小练习与思考
1. 如果一个文件权限显示为 `-rw-r-----`，把它换算成三位数字是多少？“其他人”能读它吗？
2. 把 `say.sh` 改回 `644` 权限，再尝试运行 `./say.sh`，观察报错提示；然后再用 `bash say.sh` 运行，想想为什么这次又能跑？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. `rw-` = 4+2+0 = `6`；`r--` = 4+0+0 = `4`；`---` = 0+0+0 = `0`。所以是 **`640`**。“其他人”什么权限都没有，不能读也不能写。
2. 改成 `644` 后直接 `./say.sh` 会报 `Permission denied`（系统要求文件必须带 `x` 才能直接执行）。但 `bash say.sh` 实际执行的是 `/bin/bash` 这个程序，它只需要**读取** `say.sh` 的内容（有 `r` 就行），所以能运行。

</details>

---

### 第 4 课：装软件、环境变量与远程登录（SSH）
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**`apt` 是 Linux 的应用商店，`PATH` 是系统找工具的“常用抽屉清单”，而 `SSH` 就是加密的远程遥控器，让你在家里安全操控千里之外的服务器。**

#### 核心知识（大白话精讲）
**1. 包管理器（类比手机应用商店）**：  
在 Linux 上很少像 Windows 那样去百度找 `.exe` 安装包，而是直接用系统自带的“官方应用商店”下载安装，自动解决依赖和更新：
- **Ubuntu / Debian 系**：用 **`apt`**（本教程主要使用）
- **CentOS / Rocky Linux / RHEL 系**：用 **`dnf`**（老版本叫 `yum`）
- **Alpine 精简系统**（Docker 常见）：用 **`apk`**

**2. 环境变量（Environment Variable）与 `PATH`**：  
你在终端敲 `ls` 敲回车，系统怎么知道 `ls` 这个程序藏在 `/usr/bin/ls`？因为它会按顺序翻看一个名叫 **`PATH`** 的变量（用冒号 `:` 分隔的一串目录清单）。  
**环境变量**就是系统或程序运行时的“便签纸配置”（比如把数据库密码、当前语言写进便签纸，程序启动时自己去读）。

**3. SSH（Secure Shell）与 `scp`**：  
云服务器远在机房，不可能接显示器。`SSH` 让你通过加密通道连过去，就像直接坐在服务器前面敲键盘一样，默认走 **22 端口**。`scp` 则顺着这条加密通道互相传文件。

#### 动手实操 / 真实示例
> **运行环境**：Ubuntu / Debian / WSL2。

```bash
# 1. 使用 apt 安装小工具（先 update 刷新“应用商店商品列表”，再 install）
sudo apt update
sudo apt install -y curl tree htop   # -y 表示自动回答 yes

tree ~/linux-lab                     # 用刚装好的 tree 看目录树
# 想卸载某个软件：sudo apt remove htop

# 2. 看看环境变量是什么
echo "$PATH"                         # 打印系统去哪些目录找命令
echo "$HOME"                         # 打印你的家目录
export MY_COURSE="Docker2026"        # 临时设置一个环境变量（关掉终端就消失）
echo "$MY_COURSE"

# 想让它永久生效，写进家目录下的 ~/.bashrc（每次打开新终端都会自动读它）
# echo 'export MY_COURSE="Docker2026"' >> ~/.bashrc
# source ~/.bashrc                   # 让改动立刻在当前窗口生效

# 3. 远程登录与传文件语法（把 IP 换成你自己的测试服务器）
# ssh -p 22 用户名@服务器IP
# 示例：ssh alice@203.0.113.10
# 退出远程服务器：敲 exit 或按 Ctrl + D（不会关掉服务器，只是断开连接）

# 上传本地文件到服务器（scp 本地文件 远端用户@IP:远端路径）
# scp hello.txt alice@203.0.113.10:/home/alice/
# 从服务器下载文件到本地
# scp alice@203.0.113.10:/home/alice/app.log ./
```

> **三平台速记（macOS / Windows）**：
> - **macOS**：用 `brew install curl tree htop` 代替 `apt`；永久环境变量写进 **`~/.zshrc`** 并执行 `source ~/.zshrc`；`ssh` / `scp` 系统自带直接敲。
> - **Windows（原生 PowerShell）**：用 `winget install ...` 装软件；临时环境变量 `$env:MY_COURSE = "Docker2026"`，看 PATH 用 `$env:PATH`；Win10/11 已内置 OpenSSH，`ssh` / `scp` 可直接用！（推荐用 WSL2 Ubuntu 练习，命令与上面完全一致。）

#### 新手最容易踩的坑
1. **忘了先 `apt update` 就直接 `apt install`**：容易报错 `Unable to locate package`（本地商品目录太旧了，商店里找不到这个软件）。
2. **`export PATH="/my/bin"` 把原 PATH 覆盖了！** 一定要写成 `export PATH="$PATH:/my/bin"`（保留原来的，只在后面追加）。否则覆盖后连 `ls`、`cp` 都找不到了（临时修复：重开一个终端窗口）。
3. **传文件夹给 `scp` 漏了 `-r`**：传整个目录必须加 `-r`（递归），如 `scp -r mydir user@ip:/tmp/`。

#### 小练习与思考
1. 运行 `which ls` 和 `which python3`，看看它们实际藏在哪个目录，再对比一下 `echo "$PATH"` 里是不是包含那个目录。
2. 如果你新写了一个脚本放在 `/opt/mytools/check.sh`，想在任何目录下直接敲 `check.sh` 就能运行，需要满足哪两个条件？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 通常 `which ls` 返回 `/usr/bin/ls`，而 `$PATH` 中包含 `/usr/bin`。
2. 两个条件缺一不可：① 文件必须有可执行权限（`chmod +x /opt/mytools/check.sh`）；② `/opt/mytools` 目录被加进了 `PATH` 环境变量（`export PATH="$PATH:/opt/mytools"`，并写入 `~/.bashrc` 持久化）。

</details>

---

### 第 5 课：进程、后台运行与退出信号
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**躺在硬盘里的程序叫“剧本”，跑起来占着 CPU 和内存干活的那个叫“进程”；`SIGTERM` 是礼貌敲门请它收尾下班，`SIGKILL` 是直接拉电闸。**

#### 核心知识（大白话精讲）
每启动一个程序，Linux 都会给它发一张唯一身份证叫 **`PID`（Process ID，进程号）**，还会记下是谁启动了它（**`PPID`，父进程号**）。

- **前台运行**：霸占着你当前的终端窗口（比如跑 `sleep 60`），你干不了别的事，关掉窗口或按 `Ctrl + C` 它就跟着挂了。
- **后台运行**：加个 `&` 或用 `nohup`，让它默默在后台干活，你继续敲别的命令。

**三个最常用“信号”（Signal，Linux 给进程发通知的方式）**：

| 信号名 | 编号 | 按键 / 命令 | 人话含义 | 程序反应 |
| :--- | :---: | :--- | :--- | :--- |
| **`SIGINT`** | 2 | `Ctrl + C` | 打断一下 | 前台程序通常立即退出 |
| **`SIGTERM`** | **15** | `kill <PID>`（默认） | **礼貌下班** | 程序可以先保存数据、断开数据库再安全退出 |
| **`SIGKILL`** | **9** | `kill -9 <PID>` | **直接拔电源** | 内核立刻强杀，**程序连收尾的机会都没有**，容易丢数据 |

> **跟后面 Docker 的伏笔**：`docker stop` 本质上就是先发 `SIGTERM (15)` 等 10 秒，程序还不退才发 `SIGKILL (9)` 强杀！这一课听懂，第 49 课就秒懂。

#### 动手实操 / 真实示例
> **运行环境**：Linux / WSL2 / macOS 终端。

```bash
# 1. 在后台跑一个“睡 300 秒”的模拟程序
sleep 300 &
# 终端会打印类似 [1] 12345，其中 12345 就是它的 PID

# 2. 找到这个进程（ps aux 列出所有进程，| grep 过滤）
ps aux | grep sleep
pgrep -af sleep                # 更清爽地列出 PID 和完整命令

# 3. 礼貌结束它（发 SIGTERM 15）
kill $(pgrep sleep)            # 也可以直接 kill 12345
ps aux | grep sleep            # 验证它已经不见了

# 4. 让程序在你关闭 SSH 终端后也不死（nohup 忽略挂断信号）
nohup sleep 300 > /tmp/my.log 2>&1 &
# 用完记得清理掉这个测试进程：
pkill -f "sleep 300"
```

#### 新手最容易踩的坑
1. **一上来就无脑 `kill -9`**：对数据库、消息队列或正在写文件的程序直接 `kill -9`，可能导致数据损坏或锁文件残留。**永远先尝试普通 `kill PID`，实在卡死了再 `kill -9`。**
2. **用 `ps aux | grep nginx` 把 grep 自己也算进去了**：会多出一行 `grep --color=auto nginx`。加一个小技巧 `grep [n]ginx` 就只显示真正的进程了。
3. **关闭 SSH 窗口导致后台跑着的程序突然停了**：光在末尾加 `&` 还是挂在你的终端下面，退出窗口会被连带关闭。临时跑测试用 `nohup ... &`，正式长期运行的服务必须交给 **`systemd`（下一课）或 Docker**。

#### 小练习与思考
1. 在前台运行 `sleep 100`，感受终端被占住，然后用 `Ctrl + C` 中断它。
2. 用 `sleep 100 &` 放后台运行，查出它的 PID 和 PPID（`ps -o pid,ppid,cmd -p <PID>`），看看它的父进程是不是你当前的 `bash`？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 按 `Ctrl + C` 会发送 `SIGINT (2)` 信号，`sleep` 立刻退出并把终端提示符还给你。
2. 查出来的 `PPID` 确实是你当前 `bash` 终端的 PID（可以运行 `echo $$` 验证当前 bash 的 PID 是否一致）。正因为有这层父子关系，终端一旦退出，子进程往往会受到影响。

</details>

---

### 第 6 课：查日志神器（grep/sed/awk）与系统管家（systemd/crontab）
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**管道符 `|` 就像工厂传送带，把上一条命令的输出直接交给下一条加工；`systemd` 管 24 小时常驻服务和开机自启，`crontab` 是服务器的智能闹钟。**

#### 核心知识（大白话精讲）
**1. 管道与重定向（串起命令的粘合剂）**：
- `|`（管道符）：把左边的输出喂给右边继续处理。
- `>` 覆盖写入文件；`>>` 追加写入文件；`2>&1` 把“报错信息（2）”和“正常输出（1）”合到一起，方便全写进日志。

**2. 文本处理“三剑客”（新手先记最实用的一招，面试高频！）**：
- **`grep`（找行）**：在一大堆日志里把包含关键词的行捞出来。
- **`sed`（改字）**：批量替换文本里的某个词。
- **`awk`（取列）**：像 Excel 一样按空格/符号切开，把第 1 列、最后一列挑出来。

**3. `systemd`（现代 Linux 的总管家）**：  
以后你在服务器上装好 Nginx、MySQL、Docker，都是交给 `systemd` 管理的，用 **`systemctl`** 命令发指令：让它启动、停止、重启、**开机自动启动**，死了还能自动拉起来。对应的系统日志用 **`journalctl`** 看。

**4. `crontab`（定时任务闹钟）**：  
格式是 **5 颗星 + 要执行的命令**：
```text
┌───────── 分钟 (0 - 59)
│ ┌─────── 小时 (0 - 23)
│ │ ┌───── 日期 (1 - 31)
│ │ │ ┌─── 月份 (1 - 12)
│ │ │ │ ┌─ 星期 (0 - 7，0和7都是周日)
* * * * *  要运行的命令（建议用绝对路径！）
```
例子：`0 3 * * *` = 每天凌晨 3:00 执行；`*/5 * * * *` = 每隔 5 分钟执行一次。

#### 动手实操 / 真实示例
> **运行环境**：Linux / WSL2（注：部分早期 WSL2 默认未开启 systemd，可在 `/etc/wsl.conf` 中配置 `[boot]\nsystemd=true` 后重启 WSL）。

```bash
# 1. 造一份模拟访问日志，练“三剑客”
cat << 'EOF' > /tmp/access.log
192.168.1.10 GET /index.html 200
192.168.1.20 GET /api/user 500
192.168.1.10 POST /login 200
192.168.1.30 GET /api/pay 502
192.168.1.20 GET /api/order 500
EOF

grep -n "500" /tmp/access.log              # 找所有含 500 的行并显示行号
grep -i "error" /tmp/access.log            # -i 忽略大小写
awk '{print $1, $4}' /tmp/access.log       # 只提取第 1 列（IP）和第 4 列（状态码）
sed 's/500/ERR500/g' /tmp/access.log       # 预览把 500 替换成 ERR500（不改原文件！加 -i 才真改）

# 组合拳：统计每个 IP 出现几次，并按从多到少排序（笔试高频题！）
awk '{print $1}' /tmp/access.log | sort | uniq -c | sort -rn

# 2. systemd 管理服务（以 ssh 或以后装的 nginx 为例）
systemctl status ssh --no-pager            # 查看状态（active running 就是正常）
# sudo systemctl restart nginx             # 重启服务
# sudo systemctl enable --now nginx        # 设为开机自启并立刻启动
# journalctl -u nginx -n 50 --no-pager     # 查看某服务最近 50 条日志
# journalctl -u nginx -f                   # 实时滚动盯日志

# 3. crontab 定时任务
crontab -l                                 # 查看我当前的定时任务清单
# crontab -e                               # 编辑定时任务（首次会让你选编辑器，推荐选 nano）
# 示例行：每天 03:30 把磁盘使用情况追加记录到日志
# 30 3 * * * /usr/bin/df -h >> /home/alice/disk.log 2>&1
```

> **三平台速记（macOS / Windows）**：
> - **macOS**：`sed` 原地修改必须多加一个空引号 **`sed -i '' 's/a/b/g' 文件`**；定时任务可用 `crontab -e` 或系统原生的 `launchctl`（无 `systemd`）。
> - **Windows**：原生 PowerShell 搜文本用 `Select-String -Path access.log -Pattern "500"`，定时任务用「任务计划程序」；要练 `systemctl` 和 `crontab` 请放进 **WSL2 Ubuntu**（在 `/etc/wsl.conf` 写入 `[boot]` 和 `systemd=true` 后 `wsl --shutdown` 重开即可）。

#### 新手最容易踩的坑
1. **`crontab` 里命令手动跑得好好的，定时就是不跑！** 90% 是因为 `cron` 的 `PATH` 极简、当前目录也不一样。**铁律：命令和文件路径全部写绝对路径**（用 `which python3` 查路径），并且结尾加上 `>> /tmp/job.log 2>&1` 留报错现场。
2. **用 `sed -i` 批量替换配置文件前没备份**：一旦写错正则可能把整个配置改废。先不加 `-i` 预览结果，确认无误再备份一份再改。
3. **分不清 `start` 和 `enable`**：`systemctl start` 只是“现在开起来”（服务器一重启又没了）；`systemctl enable` 才是“下次开机自动开”。两者合起来用 `enable --now` 最省心。

#### 小练习与思考
1. 在 `/tmp/access.log` 上用一条管道命令，统计出**状态码 200 和 500 分别出现了几次**？
2. 翻译这条 crontab 表达式：`15 */2 * * 1-5` 是什么时候执行？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 运行下面这条管道命令：

   ```bash
   awk '{print $4}' /tmp/access.log | sort | uniq -c | sort -rn
   ```
   结果会显示 `2 200`、`2 500`、`1 502`（注意 `uniq -c` 只合并**相邻**重复行，所以前面必须先 `sort`！）。
2. 每周一到周五（`1-5`），每隔 2 小时的第 15 分钟执行一次（即 00:15、02:15、04:15 …… 22:15）。

</details>

---

## 阶段二：零基础网络与网页服务（第 7～15 课）

> **阶段目标**：搞懂“你在手机上敲一个网址，网页是怎么送到屏幕上的”，掌握 Nginx 反向代理、HTTPS、域名、抓包和跳板机安全入口，遇到“网站打不开”能冷静逐层查出病根。

### 第 7 课：IP 地址、局域网、公网与端口
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**IP 地址就像大楼的门牌号（找到是哪台电脑），端口（Port）就像大楼里的房间号（找到这台电脑上的哪个程序）。**

#### 核心知识（大白话精讲）
一台电脑上可能同时运行着网站、数据库、远程登录 SSH。别人找到你的服务器 IP 后，必须再说明找哪个**房间号（0～65535）**，数据才不会敲错门。

**公网 IP vs 内网（局域网）IP**：
- **公网 IP**：全球唯一，就像你家小区在地图上的真实地址，全世界都能直接寄快递过来（很稀缺，需要花钱买）。
- **内网 IP（私有 IP）**：只在你家 Wi-Fi 或公司内部有效，就像公司内部分机号，大家重复用也没关系。认准这三段，以后一眼能分辨：
  - `10.0.0.0/8`（`10.x.x.x`，大公司和云内网最爱用）
  - `172.16.0.0/12`（`172.16.x.x` ～ `172.31.x.x`，**Docker 默认网段就在这里！**）
  - `192.168.0.0/16`（`192.168.x.x`，家里路由器最常见）

**顺手搞懂 `/24` 是啥（CIDR 表示法）**：  
IPv4 地址一共有 32 个二进制位（4 段，每段 0～255）。`192.168.1.0/24` 意思就是“前 24 位（前 3 段 `192.168.1`）固定不动，最后 1 段随便变”，也就是涵盖 `192.168.1.0` ～ `192.168.1.255` 一共 256 个地址（扣除头尾网络号和广播地址，通常能给 254 台设备用）。`/16` 就是前 2 段固定，范围更大。

**新手最容易懵的超级重点：`127.0.0.1` vs `0.0.0.0`**

| 监听地址 | 人话解释 | 外面的电脑/宿主机能连上吗？ | 常见场景 |
| :--- | :--- | :---: | :--- |
| **`127.0.0.1`（或 `localhost`）** | “只听我自己回音” | **不能！** 只有本机自己能访问 | 本机数据库、仅限 Nginx 反代的内部程序（更安全） |
| **`0.0.0.0`** | “大楼所有门我都听着” | **能！**（前提防火墙放行） | 对外网站、**Docker 容器里的服务必须监听 `0.0.0.0`**，否则端口映射也进不去！ |

**必须认识的 7 个“熟脸端口”**：

| 端口 | 是谁的房间 | 干什么用 |
| :---: | :--- | :--- |
| `22` | SSH | 远程登录 Linux 服务器 |
| `53` | DNS | 域名解析 |
| `80` | HTTP | 普通明文网页 |
| `443` | HTTPS | 加密网页（带小锁） |
| `3306` | MySQL | 常用数据库（**严禁直接暴露公网！**） |
| `5432` | PostgreSQL | 另一款流行数据库（严禁直接暴露公网！） |
| `6379` | Redis | 缓存服务（严禁直接暴露公网！） |

#### 动手实操 / 真实示例
> **运行环境**：Linux / WSL2。

```bash
ip a                          # 查看本机所有网卡和 IP（找 eth0 / ens33 里的 inet）
hostname -I                   # 一键打印本机所有 IP 地址
cat /etc/hosts                # 看看 localhost 是不是对应 127.0.0.1
ss -tulpn                     # 查看当前哪些程序正在“开着门”监听哪些端口
```

> **三平台速记（macOS / Windows）**：
> - **macOS**：看 IP 用 `ipconfig getifaddr en0`（或 `ifconfig`）；查监听端口无 `ss`，改用 **`lsof -iTCP -sTCP:LISTEN -nP`**；`hosts` 文件同样在 `/etc/hosts`。
> - **Windows（原生 PowerShell）**：看 IP 用 `ipconfig`；查监听端口用 **`Get-NetTCPConnection -State Listen`**；`hosts` 文件在 `C:\Windows\System32\drivers\etc\hosts`。

#### 新手最容易踩的坑
1. **程序跑起来了，浏览器就是打不开**：去 `ss -tulpn` 一看，原来它监听的是 `127.0.0.1:8000` 而不是 `0.0.0.0:8000`！在云服务器和 Docker 里这是头号新手坑。
2. **把数据库 3306 / Redis 6379 直接开在公网 `0.0.0.0`**：全网扫描器几分钟内就会扫到你的弱密码，数据库直接被勒索加密。
3. **写 `192.168.1.300`**：IPv4 每段最大值只能是 `255`，超过就不合法。

#### 小练习与思考
1. 在终端运行 `ss -tulpn`，找出本机有没有正在监听 `22` 或其他端口的程序；观察本地地址列写的是 `127.0.0.1`、`::1` 还是 `0.0.0.0`。
2. 某云内网规划写成 `10.0.2.0/24`，请问 `10.0.2.50` 和 `10.0.3.50` 在不在同一个子网里？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 如果显示 `0.0.0.0:22` 或 `[::]:22`，说明它在监听所有网卡的 22 端口；如果显示 `127.0.0.53:53`，那是系统本地 DNS 缓存服务，只对本机提供服务。
2. 不在！`/24` 表示前 3 段必须完全相同，`10.0.2.x` 和 `10.0.3.x` 分属两个不同的子网。

</details>

---

### 第 8 课：域名、DNS、TCP/UDP 与地址转换（NAT）
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**DNS 是互联网电话簿，帮你把好记的网址查成 IP；TCP 像打电话（先喂一句确认对方听清再说正事），UDP 像发传单（扔过去就不管了，但快）；NAT 像公司前台总机，让全屋人共用一个对外电话号码。**

#### 核心知识（大白话精讲）
**1. DNS（域名系统）**：  
人脑记不住 `93.184.216.34`，但记得住 `example.com`。DNS 就是全球分布的电话簿。  
**查电话簿的先后顺序**：先翻你自己的手机小本本（本地 **`/etc/hosts`** 文件，Windows 在 `C:\Windows\System32\drivers\etc\hosts`）→ 找不到再问本地缓存/路由器/运营商 DNS → 再一路往上问根域名服务器、权威 DNS，最后把 IP 告诉你并缓存一段时间。

**2. TCP vs UDP（两种最主要的“送快递规矩”）**：

| 对比项 | TCP | UDP |
| :--- | :--- | :--- |
| **形象比喻** | 顺丰签收 / 打电话 | 广播喊话 / 发传单 |
| **可靠吗** | 很可靠（丢了重发、顺序不错） | 不保证送达和顺序 |
| **速度/开销** | 略慢一点（要先握手确认） | 很快、开销小 |
| **典型用途** | 网页 HTTP/HTTPS、SSH、数据库、传文件 | 视频直播、语音通话、游戏、DNS 普通查询 |

**3. NAT（网络地址转换）**：  
全球公网 IPv4 早在多年前就分完了，但你家里有手机、电脑、电视 10 台设备同时上网，怎么办？路由器就靠 **NAT**：
- 你的手机（内网 `192.168.1.5`）想访问百度，路由器把寄件人改成它自己的**公网 IP** 并贴个临时暗号标签发出去；
- 百度回信给路由器，路由器查表看暗号，精准转递回你的手机！
- **Docker 容器能上网、外部也能通过 `-p 8080:80` 访问容器，底层用的就是这个 NAT 原理！**

#### 动手实操 / 真实示例
> **运行环境**：Linux / WSL2。

```bash
# 查看系统目前配置的 DNS 服务器地址
cat /etc/resolv.conf

# 查一个域名对应的 IP（若没有 dig，可先 sudo apt install -y dnsutils）
getent hosts example.com
dig +short example.com

# 本地 hosts 文件查看（测试环境常在这里把假域名临时指向测试机 IP）
cat /etc/hosts
```

> **三平台速记（macOS / Windows）**：
> - **macOS**：自带 `dig`；查系统当前 DNS 用 `scutil --dns | head -n 30`；刷新 DNS 缓存：`sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder`。
> - **Windows（原生 PowerShell）**：查域名用 `Resolve-DnsName example.com`（或 `nslookup example.com`）；刷新 DNS 缓存：`ipconfig /flushdns`。

#### 新手最容易踩的坑
1. **改完 `/etc/hosts` 测试完忘了删回来**：过两个月真正线上换了 IP，你电脑死活还是打到旧测试机上，查半天查不出原因。
2. **以为容器或内网机器 ping 不通就是彻底断网**：很多公司和云平台为了防攻击禁了 ping（ICMP 协议），或者你的内网根本没配 NAT 出口网关。
3. **DNS 缓存没刷新**：域名刚改了指向，别人打开是新网站，你打开还是旧网站，可能是本地电脑或运营商缓存还没过期（TTL 没到）。

#### 小练习与思考
1. 如果你要给医院开发一套“电子病历保存系统”，底层应该选 TCP 还是 UDP？如果是实时视频会议软件的画面传输呢？
2. 为什么家里的电脑直接开了一个网站监听 `80` 端口，外地朋友输入你电脑上的 `192.168.1.5` 却根本打不开？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 电子病历绝对选 **TCP**（一个字都不能丢、不能乱序）；视频会议画面常用 **UDP**（丢一帧花一下没关系，低延迟流畅更重要）。
2. `192.168.1.5` 是局域网内网地址，全球有几千万台电脑都叫这个名字，公网路由器根本不知道怎么转到你家。需要公网 IP + 路由器端口转发（NAT 映射），或者用云服务器部署。

</details>

---

### 第 9 课：HTTP / HTTPS 与网页请求全流程
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**HTTP 是浏览器和网站之间“点菜与上菜”的统一格式；HTTPS 就是给这张菜单和菜盒套上加密保险箱，防止半路被人偷看或掉包。**

#### 核心知识（大白话精讲）
**你在浏览器输入 `https://example.com/login` 按下回车后，后台悄悄发生了 6 步**：
1. 查 **DNS**：把 `example.com` 变成服务器 IP；
2. 建立 **TCP 连接**（三次握手）；
3. 如果是 HTTPS，再进行 **TLS 加密握手**（验明正身、商量好加密暗号）；
4. 浏览器发送 **HTTP 请求**（我想干啥）；
5. 服务器处理完返回 **HTTP 响应**（状态码 + 网页数据）；
6. 浏览器把 HTML/CSS/JS 画成漂亮页面给你看。

**HTTP 请求的三个组成部分**：
- **方法（Method，你想干嘛）**：`GET`（查/拿网页）、`POST`（提交表单/新建数据）、`PUT`（整体更新）、`DELETE`（删除）。
- **请求头（Header，备注信息）**：如 `Host`（我要找哪个域名）、`User-Agent`（我是啥浏览器）、`Authorization`（我的登录令牌）。
- **请求体（Body，包裹内容）**：`POST` 登录时发的账号密码 JSON 等。

**必须倒背如流的 HTTP 状态码翻译表**（**面试/排障天天用！**）：

| 开头 | 代表 | 高频状态码 | 人话解释 & 第一排查方向 |
| :---: | :--- | :---: | :--- |
| **2xx** | 成功 | `200` / `201` | 正常成功 / 创建成功 |
| **3xx** | 跳转 | `301` / `302` | 永久搬家 / 临时跳转（比如把 HTTP 自动跳到 HTTPS） |
| **4xx** | **客户端（你）问题** | `400` / `401` / `403` / `404` / `429` | 参数写错 / 没登录 / **登录了但没权限** / **路径不存在** / 请求太猛被限流 |
| **5xx** | **服务端（后台）问题** | `500` / `502` / `503` / `504` | 代码自己崩了 / **前台 Nginx 连不上后台程序** / 服务忙或维护 / **后台太慢超时了** |

> **排障秒懂口诀**：**看到 `502` 先查后台程序是不是挂了/端口填错了；看到 `504` 先查后台是不是太慢卡死了；看到 `403` 先查权限和 Nginx 目录配置；看到 `404` 先查路径拼错了没！**

#### 动手实操 / 真实示例
> **运行环境**：Linux / WSL2 / macOS 终端。

```bash
# 用命令行当“没有界面的浏览器”，一眼看清状态码和响应头！
curl -i https://example.com | head -n 20     # -i 同时显示响应头和正文

# 只看响应头，不看网页正文（非常清爽）
curl -I https://example.com

# 只打印纯状态码（写监控脚本超常用！）
curl -s -o /dev/null -w "%{http_code}\n" https://example.com

# 看完整的 DNS + TCP + TLS + 请求 + 响应全过程（排障神器！）
curl -v https://example.com 2>&1 | head -n 35
```

#### 新手最容易踩的坑
1. **把 `502 Bad Gateway` 当成 Nginx 自己挂了**：恰恰相反，**能返回漂亮的 502 页面说明 Nginx 还活着！** 真正死掉或地址写错的是 Nginx 后面代理的那个后端程序。
2. **用 `curl -k` 在生产脚本里绕过证书报错**：`-k` 会关闭 HTTPS 安全校验，临时排查可以，放进正式代码等于把加密锁拆了，可能遭中间人攻击。
3. **误以为带 `https` 的网站就不会被黑**：HTTPS 只防“半路偷看”，如果网站代码本身有漏洞或后台密码是 `123456`，照样会被黑。

#### 小练习与思考
1. 用 `curl -s -o /dev/null -w "状态码:%{http_code} 耗时:%{time_total}s\n" https://example.com` 测一下状态码和耗时。
2. 如果用户打开你的网站收到 `504 Gateway Time-out`，请问最先应该重启 Nginx，还是去查后端接口/数据库为什么慢？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 正常联网时会看到类似 `状态码:200 耗时:0.35s`。
2. 应该先去查**后端接口和数据库为什么响应慢**（比如慢 SQL、外部接口卡住），重启 Nginx 治标不治本，因为 504 是“Nginx 等后台回话等超时了”。

</details>

---

### 第 10 课：网络排查基础工具与防火墙
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**“网站连不上”八成卡在三道门之一：① 程序根本没开着门（没监听）；② 服务器自带防火墙锁了门（`ufw`/`firewalld`）；③ 云厂商外面的保安室拦了人（安全组）。**

#### 核心知识（大白话精讲）
以后遇到任何“远程连不上某个端口”，**按由内到外的顺序敲这 4 步，30 秒定位真凶**：
1. **看门开没开**：在服务器本机敲 `ss -tulpn`，确认程序正在监听 `0.0.0.0:端口`；
2. **本机自测**：在服务器本机敲 `curl http://127.0.0.1:端口`，通了说明程序本身没问题；
3. **查内部防火墙**：看 `ufw status`（Ubuntu 常用）或 `firewall-cmd --list-all`（CentOS/Rocky 常用）是否放行了该端口；
4. **查外部防火墙（云安全组）与网络**：在自己的电脑敲 `nc -zv 服务器IP 端口` 或 `curl`，如果卡住超时多半是云安全组没放行或中间网络被拦。

**常见端口测试现象翻译**：
- **`Connection refused`（连接被拒绝）**：包裹寄到大楼了，但人家明确说“这房间没人上班” → 通常是**程序没启动**或只监听了 `127.0.0.1`。
- **`Connection timed out`（连接超时）**：寄出去石沉大海没人回 → 通常是**防火墙/安全组直接把包扔了**，或者路由不通。

#### 动手实操 / 真实示例
> **运行环境**：Ubuntu / Debian / WSL2。

```bash
# 1. 看看本机网络是否通畅（-c 4 只发 4 个包，别无限刷）
ping -c 4 223.5.5.5

# 2. 查看本机正在监听的 TCP/UDP 端口和对应进程（需要 sudo 才能看到全部进程名）
sudo ss -tulpn

# 3. 测试某个远端 IP 的端口通不通（不发真数据，秒出结果！）
nc -zv -w 3 example.com 443       # 成功会显示 succeeded / open
nc -zv -w 3 example.com 12345     # 不通会超时或 refused

# 4. Ubuntu 简易防火墙 ufw（务必先放行 SSH 22 端口再 enable！！）
# sudo ufw status verbose          # 查看当前规则
# sudo ufw allow 22/tcp            # 【保命第一条！】放行远程登录
# sudo ufw allow 80/tcp            # 放行 HTTP
# sudo ufw allow 443/tcp           # 放行 HTTPS
# sudo ufw enable                  # 开启防火墙
```

> **三平台速记（macOS / Windows）**：
> - **macOS**：自带 `ping`、`nc -zv`；系统防火墙在「系统设置 → 网络 → 防火墙」（底层为 `pf`，无需 `ufw`）。
> - **Windows（原生 PowerShell）**：测端口用 **`Test-NetConnection example.com -Port 443`**；调 `curl` 务必写 **`curl.exe`**；防火墙在「Windows Defender 防火墙 → 高级设置」（`ufw`/`firewalld` 仅用于 Linux 服务器）。

#### 新手最容易踩的坑
1. **开防火墙前忘了放行 `22` 端口**：敲完 `ufw enable` 的瞬间，自己的 SSH 连接断开，再也登不进去！**铁律：开防火墙前必须先 `allow 22/tcp`。**
2. **用 `ping` 不通就断定网站挂了**：很多服务器为了安全默认禁 ping，但 `443` 端口明明正常提供服务。测网站请用 `curl` 或 `nc -zv IP 443`。
3. **只放行了 `ufw`，忘了去云平台网页配安全组**：云服务器默认有**两道保安**（系统内防火墙 + 云平台安全组），少放一道都不通！

#### 小练习与思考
1. 如果你在自己电脑上测试 `nc -zv 服务器IP 8080` 显示 **`Connection refused`**，而另一个端口 `8081` 显示 **`timed out`**，它们分别最可能是什么原因？
2. 敲 `sudo ss -tulpn | grep 22` 试试，你还能用 `grep` 快速查出 `80` 或 `443` 端口有没有人在听吗？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. `refused`（拒绝）：数据包已经到达服务器且通过了防火墙，但该端口没有程序在监听（或只绑了 `127.0.0.1`）。`timed out`（超时）：包大概率在半路被防火墙或云安全组直接丢弃了。
2. `sudo ss -tulpn | grep -E ':(80|443)\b'` 可以精准过滤出 80 和 443 端口（`-E` 支持扩展正则）。

</details>

---

### 第 11 课：Nginx 入门与反向代理
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**Nginx 是互联网公司里最能干的“前台接待员”：静态文件（图片、HTML）它直接递给访客；动态请求（登录、下单）它悄悄转交给后台干活的程序，专业名词叫“反向代理”。**

#### 核心知识（大白话精讲）
**正向代理 vs 反向代理（面试超高频，一张表秒懂）**：

| 对比项 | 正向代理（Forward Proxy） | 反向代理（Reverse Proxy） |
| :--- | :--- | :--- |
| **谁雇来的** | **用户（客户端）** 这边的人 | **公司（服务器）** 这边的人 |
| **替谁隐藏** | 替**用户**藏住真实身份（公司不知道是谁） | 替**后端服务器**藏住真实地址（用户不知道背后有几台机器） |
| **生活例子** | 你找跑腿代购帮你买咖啡 | 你打公司总机，前台把你转接给销售部或财务部 |

**Nginx 的重要目录（Ubuntu/Debian）**：
- `/etc/nginx/nginx.conf`：总配置文件（一般少动它）。
- `/etc/nginx/sites-available/`：存放各个网站的“备选配置纸”（每个网站一个文件）。
- `/etc/nginx/sites-enabled/`：真正生效的网站（是指向 `sites-available` 的快捷方式/软链接）。
- `/var/www/html/`：默认放静态网页的地方。
- `/var/log/nginx/`：`access.log`（访客记录）和 `error.log`（报错记录）。

#### 动手实操 / 真实示例
> **运行环境**：Ubuntu / WSL2。

```bash
# 1. 安装并确认运行
sudo apt update && sudo apt install -y nginx
systemctl status nginx --no-pager

# 2. 放一个最简单的静态首页
echo "<h1>你好！这是我的第一个 Nginx 网页</h1>" | sudo tee /var/www/html/index.html
curl http://127.0.0.1

# 3. 写一个最小反向代理配置（把访问 80 端口 /api/ 的请求转发给本机 8000 端口的后端）
sudo tee /etc/nginx/sites-available/demo.conf > /dev/null << 'EOF'
server {
    listen 80;
    server_name _;                         # 匹配任意域名（正式环境填真实域名如 example.com）

    root /var/www/html;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;  # 前端单页应用常用写法
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8000/; # 转交给后端干活！
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
EOF

# 4. 启用它（先停用 default，再软链接，再“先体检后生效”！）
sudo rm -f /etc/nginx/sites-enabled/default
sudo ln -sf /etc/nginx/sites-available/demo.conf /etc/nginx/sites-enabled/demo.conf

sudo nginx -t            # 【铁律！】先检查语法，看到 syntax is ok / test is successful 再 reload！
sudo systemctl reload nginx   # 平滑重载，不停机不中断现有连接
```

> **三平台速记（macOS / Windows）**：
> - **macOS**：`brew install nginx`（Apple Silicon 配置通常在 `/opt/homebrew/etc/nginx/`，Intel 在 `/usr/local/etc/nginx/`）；用 `nginx -t` 体检、`brew services start/reload nginx` 管理服务。
> - **Windows**：最推荐直接放 **WSL2 Ubuntu** 或 **Docker 容器**（第 33 课）里练 Nginx，路径和线上 Linux 服务器 100% 一致！

#### 新手最容易踩的坑
1. **改完配置忘了 `nginx -t` 直接 `restart`**：如果少打了一个分号 `;`，Nginx 直接挂掉，线上全站白屏。**铁律：改完永远先 `sudo nginx -t`，通过了再用 `reload`（无缝重载）！**
2. **`proxy_pass` 末尾加不加斜杠 `/`**：`proxy_pass http://127.0.0.1:8000/;`（有斜杠）会把 `/api/user` 变成 `/user` 发给后端；不加斜杠则会原样把 `/api/user` 发给后端。很多人联调 404 就死在这一个斜杠上！
3. **忘了加 `X-Real-IP` 请求头**：后端程序看到所有用户的 IP 全是 `127.0.0.1`，没法做限流或安全审计。

#### 小练习与思考
1. 在你当前没启动 8000 端口后端的情况下，访问 `curl -i http://127.0.0.1/api/test`，看看返回了哪个三位数字状态码？这印证了第 9 课的什么结论？
2. 故意把 `demo.conf` 里某行的分号删掉，跑一次 `sudo nginx -t`，学会看 Nginx 的报错行号，然后再补回去。

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 会返回 **`502 Bad Gateway`**！这完美印证了：502 不是 Nginx 挂了，而是 Nginx 试图连后端 `127.0.0.1:8000` 没连上。
2. `nginx -t` 会明确打印出错误文件名、行号和类似 `unexpected "}"` 的原因。记住：只要 `nginx -t` 失败，旧配置仍在继续正常服务，你可以从容修好再 `reload`。

</details>

---

### 第 12 课：HTTPS 安全小锁、负载均衡与日志排错
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**HTTPS 就是给前台戴上带防伪公章（证书）的加密对话器；负载均衡就是一台后台忙不过来时，前台把客人按顺序分给 3 台后台一起接待。**

#### 核心知识（大白话精讲）
**1. HTTPS 与 SSL/TLS 证书**：  
需要两样配对的文件：
- **证书（公钥 / `fullchain.pem`）**：公开给浏览器看的“防伪营业执照”，证明这个网站确实是 `example.com` 且由权威机构（CA，比如免费的 Let's Encrypt）签发。
- **私钥（`privkey.pem`）**：绝对保密的“印章”，**绝不能泄露或传进 Git 仓库**！

**2. 负载均衡（Load Balancing）**：  
当 1 台后端服务扛不住流量，或者发版不想停机时，在 Nginx 里定义一个 **`upstream` 后端池**，常见的分发策略：
- **轮询（默认）**：A、B、C、A、B、C 依次派单；
- **权重（`weight`）**：强壮的机器权重设大点（如 `weight=3`），多干点活；
- **最少连接（`least_conn`）**：谁手头客人最少就派给谁；
- **`ip_hash`**：同一用户的请求固定分到同一台（适合老项目本地存 session）。

**3. 读懂两个保命日志文件**：
- `/var/log/nginx/access.log`：谁、什么时候、请求了什么路径、返回什么状态码、用了多久。
- `/var/log/nginx/error.log`：**排错第一站！** `Connection refused`（502）、`upstream timed out`（504）、`Permission denied`（403）全在这里写得清清楚楚。

#### 动手实操 / 真实示例
> **配置模板**：展示带 HTTPS、强制跳转和负载均衡的标准企业写法（真实域名证书用第 15 课的 Certbot 自动获取）。

```nginx
# 1. 定义后端服务器池（两台后台机器一起干活）
upstream backend_pool {
    least_conn;                              # 谁最闲给谁
    server 10.0.1.11:8000 max_fails=3 fail_timeout=30s;
    server 10.0.1.12:8000 max_fails=3 fail_timeout=30s;
}

# 2. HTTP 80 端口：统一 301 跳转到 HTTPS（防用户输不带 s 的网址）
server {
    listen 80;
    server_name example.com www.example.com;
    return 301 https://$host$request_uri;
}

# 3. HTTPS 443 端口：正式对外服务
server {
    listen 443 ssl;
    http2 on;                                # 现代 Nginx 写法（旧单行 listen ... http2; 已废弃！）
    server_name example.com www.example.com;

    ssl_certificate     /etc/letsencrypt/live/example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/example.com/privkey.pem;
    ssl_protocols       TLSv1.2 TLSv1.3;     # 禁用老旧不安全的 TLS 1.0/1.1

    client_max_body_size 20m;                # 允许上传最大 20MB 文件（默认只有 1MB！）

    location / {
        proxy_pass http://backend_pool;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 60s;              # 后端超过 60 秒不回话就报 504
    }
}
```

```bash
# 快速定位 Nginx 报错日志
sudo tail -n 30 /var/log/nginx/error.log
sudo tail -f /var/log/nginx/access.log
```

#### 新手最容易踩的坑
1. **用户上传 2MB 图片报 `413 Request Entity Too Large`**：Nginx 默认只允许 1MB 请求体，加一句 `client_max_body_size 20m;` 即可解决。
2. **证书配置了 `cert.pem` 而不是 `fullchain.pem`**：电脑浏览器可能勉强能打开，但手机 App 和 `curl` 会报“证书链不完整 / 不受信任”。**永远优先用 `fullchain.pem`！**
3. **负载均衡后台 2 台机器，用户登录后一刷新就掉线**：因为登录状态存在 A 机器内存里，刷新被分到了 B 机器。现代正解是把登录状态放进 **Redis（第 30 课）** 或使用无状态 Token。

#### 小练习与思考
1. 如果你在 `error.log` 里看到 `connect() failed (111: Connection refused) while connecting to upstream`，说明发生了哪类 HTTP 报错？该去哪排查？
2. 为什么 Nginx `server` 里要配置 `ssl_protocols TLSv1.2 TLSv1.3;` 而不是把所有老版本全打开？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 这是典型的 **`502 Bad Gateway`**：Nginx 试图连接 `upstream` 里写的后端 IP:端口，被对方拒绝。说明后端程序没启动、挂了、崩了或者端口写错了。
2. 老版本 TLS 1.0/1.1 和 SSLv3 存在已知加密漏洞，不安全且不符合现代合规审计要求，只开 `TLSv1.2` 和 `TLSv1.3` 才是行业标准。

</details>

---

### 第 13 课：真实公网域名解析、CDN、CORS 跨域、WebSocket 与 gRPC
> **标签**：刚需补课 | **里程碑**：M2, M3

#### 一句话搞懂
**这一课补齐真公司联调部署时开发天天喊的 5 个黑话：域名解析、全国快递前置仓（CDN）、浏览器同源防盗门（CORS）、实时对讲机（WebSocket）和内部高速专线（gRPC）。**

#### 核心知识（大白话精讲）
**1. 域名解析记录与国内备案**：
买好域名后，在阿里云/腾讯云/Cloudflare 的 DNS 控制台里添加记录：
- **`A` 记录**：把域名直接指到一个 **IPv4 地址**（如 `app.example.com → 203.0.113.10`）。
- **`AAAA` 记录**：指到一个 IPv6 地址。
- **`CNAME` 记录**：给域名起“别名”，指向另一个域名（接 CDN、对象存储时必用）。
- **`TXT` 记录**：放一段验证文字（验证域名所有权、自动签 HTTPS 证书、防垃圾邮件 SPF）。
- **`TTL`**：这条记录在别人缓存里留多久（比如 `600` 秒 = 10 分钟）。准备换服务器前，记得提前把 TTL 调短到 60 秒！
- **国内 ICP 备案**：只要服务器放在**中国大陆机房**且对外用域名提供 80/443 网页访问，**必须提前完成 ICP 备案**（通常 1～2 周），否则会被云厂商拦截。中国香港或海外服务器无需 ICP 备案。

**2. CDN（内容分发网络）**：  
你的服务器在北京，广州用户打开 5MB 大图慢怎么办？CDN 就像京东在全国各地建的**前置仓库**：把不变的图片、CSS、JS 提前缓存到离用户最近的机房。  
*常见坑*：前端发了新版本，用户看到的还是旧页面 → 去 CDN 后台点**刷新缓存**（或者给静态文件名带版本号/哈希）。

**3. CORS（跨域资源共享）**：  
浏览器有条安全规矩：网页在 `https://a.com` 打开，默认**不准**它偷偷去调 `https://api.b.com` 的接口（协议、域名、端口只要有一个不同就算“跨域”）。后端必须在响应头里明确返回 `Access-Control-Allow-Origin` 放行，否则浏览器控制台会飙红报错！**（注意：CORS 是浏览器拦的，你用 `curl` 测永远不会报跨域！）**

**4. WebSocket & gRPC**：
- **WebSocket（`ws://` / `wss://`）**：普通 HTTP 是一问一答就挂；WebSocket 是**一直连着的实时对讲机**（网页聊天、股票实时行情、容器日志流）。Nginx 代理它时**必须加 `Upgrade` 头**，否则连接一直断！
- **gRPC**：Google 推出的内部微服务高速对话协议，底层跑在 **HTTP/2** 上，数据用紧凑的二进制（Protobuf）而非文字 JSON，速度很快。

#### 动手实操 / 真实示例
> **配置片段**：Nginx 正确代理 WebSocket 长连接与 gRPC 常用写法。

```nginx
# 代理 WebSocket 长连接（缺了下面两行 Upgrade 头，聊天/终端必然连不上！）
location /ws/ {
    proxy_pass http://127.0.0.1:8080;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_read_timeout 3600s;   # 长连接别设 60 秒，否则闲一分钟就断
}

# 代理 gRPC 服务（注意是 grpc_pass 而非 proxy_pass）
location /myservice.Api/ {
    grpc_pass grpc://127.0.0.1:50051;
}
```

#### 新手最容易踩的坑
1. **用 `curl` 测接口正常，就跟前端吵架说“我接口没问题”**：结果是浏览器报 CORS 跨域拦截！记得用浏览器 F12（Network 面板）看 `OPTIONS` 预检请求和 `Access-Control-*` 响应头。
2. **忘了给 Nginx 配 `Upgrade` 头**：网页终端、实时通知、监控推送死活断线，报 400 或 502。
3. **买了国内云服务器和域名立刻部署，结果被提示“未备案阻断”**：提前预留备案时间；想马上练手也可以先用 IP 访问或使用海外节点。

#### 小练习与思考
1. 如果网页地址是 `https://www.shop.com`，它去请求下面哪个接口**会触发** CORS 跨域？① `https://www.shop.com/api/items`；② `https://api.shop.com/items`；③ `http://www.shop.com/api/items`；④ `https://www.shop.com:8443/api`。
2. 某前端工程师反馈“刚上线的新 Logo 图片刷新了十遍还是旧的”，除了让他清浏览器缓存，运维还应该查什么？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. **②、③、④ 都会触发跨域！** 因为“同源”要求协议（http/https）、域名（含子域名）、端口三者完全一致。只有 ① 是同源的。
2. 检查 **CDN 缓存**（执行目录/URL 刷新）以及 Nginx / 应用返回的 `Cache-Control` 缓存头是否缓存时间过长。

</details>

---

### 第 14 课：网络进阶排查：TCP 握手/挥手、`dig`/`mtr`/`tcpdump` 抓包
> **标签**：刚需补课 | **里程碑**：M2, M3

#### 一句话搞懂
**进阶面试最爱问“接口偶尔卡顿/超时怎么查”——先用 `dig` 查地址、用 `mtr` 查半路丢包、用 `ss` 看连接堆积，实在说不清就用 `tcpdump` 把线上包裹原样抓下来看真相！**

#### 核心知识（大白话精讲）
**1. TCP 三次握手（打电话建立连接）**：
- ① 客户端 → 服务端：“喂，听得到吗？”（`SYN`）
- ② 服务端 → 客户端：“听得到！你听得到我吗？”（`SYN + ACK`）
- ③ 客户端 → 服务端：“听得到，开始说正事！”（`ACK`）

**2. TCP 四次挥手（挂电话）**：  
双方各自要说一句“我说完了”（`FIN`）并等对方回“收到”（`ACK`），一共 4 次。

**面试必考的两个连接状态（用 `ss -s` 或 `ss -tan` 查看）**：
- **大量 `TIME_WAIT`**：通常是**主动挂断方**在正常等待 2MSL（防止网络上残留迟到的旧包裹串台）。少量完全正常；如果几万个导致端口不够用，说明程序没用长连接（keepalive），频繁开关短连接！
- **大量 `CLOSE_WAIT`**：**高危！** 对方已经说“我挂了”，但**我们这边的程序代码一直没调用 `close()` 关闭连接**，通常是**代码 Bug / 连接泄漏**，要喊开发修代码！
- **大量 `SYN_SENT`**：敲了门但没人回话，通常是防火墙丢包、目标挂了或网络不通。

**3. 三个进阶排障利器**：
- **`dig`**：比 `ping` 更专业，看域名到底由哪台 DNS 解析出来的、TTL 剩几秒。
- **`mtr`**：结合了 `ping` 和路由追踪，一眼看出数据包经过 10 个路由器时，**是在第几跳开始丢包或延迟飙高的**。
- **`tcpdump`**：命令行抓包神器，能把网卡进出的真实包裹录下来保存成 `.pcap` 文件，拖到电脑上的 **Wireshark**（可视化抓包软件）里慢慢分析。

#### 动手实操 / 真实示例
> **运行环境**：Linux（`sudo apt install -y dnsutils mtr-tiny tcpdump`）。

```bash
# 1. 查看 TCP 各个状态的连接数汇总（秒查 CLOSE_WAIT / TIME_WAIT 堆积）
ss -tan | awk 'NR>1 {print $1}' | sort | uniq -c | sort -rn

# 2. 用 dig 详查域名（+trace 可追根溯源看每层 DNS 怎么查）
dig example.com A
dig example.com A @223.5.5.5       # 指定问阿里云公共 DNS，对比是否被本地污染/缓存

# 3. 用 mtr 看路由每一跳的丢包和延迟（-r 报告模式，-c 10 发 10 个包）
mtr -rw -c 10 example.com

# 4. tcpdump 最小抓包（-i any 监听所有网卡，-nn 不翻译IP和端口更快，-c 20 抓20个就停）
sudo tcpdump -i any port 80 -nn -c 20

# 抓包存文件，拿回本地用 Wireshark 图形化打开分析（务必加 -c 防止把硬盘抓爆！）
sudo tcpdump -i any host 203.0.113.10 and port 443 -nn -c 500 -w /tmp/debug.pcap
```

> **三平台速记（macOS / Windows）**：
> - **macOS**：自带 `dig` 和 `tcpdump`；补装 `mtr` 用 `brew install mtr`（运行需 `sudo mtr ...`）；可视化看 `.pcap` 装 `brew install --cask wireshark`。
> - **Windows（原生）**：DNS 查询用 `Resolve-DnsName example.com`，路由排查用 `tracert example.com` / `pathping example.com`；抓包推荐直接装图形化 **Wireshark**（命令行抓包进 WSL2 Ubuntu 或连测试 Linux 服务器练 `tcpdump`）。

#### 新手最容易踩的坑
1. **看 `mtr` 中间某一跳丢包 80% 就大惊小怪**：如果**中间第 5 跳丢包，但最后终点（第 10 跳）0% 丢包且延迟很低**，那是第 5 跳路由器故意不理探测包（限速 ICMP），业务根本没问题！**一定要看最后一跳，以及“从哪一跳开始一直丢到终点”。**
2. **在生产机开 `tcpdump -w` 不加 `-c` 数量限制**：大流量机器几十秒就能把几十 GB 硬盘塞爆导致宕机！永远加 `-c` 或 `-G` 限制大小/时间。
3. **抓包看不懂加密的 HTTPS 内容**：`tcpdump` 抓 `443` 端口能看清“有没有握手成功、有没有重传/重置 RST、谁先挂的”，但看不到加密后的网页明文。

#### 小练习与思考
1. 在线上发现一台后端服务器有 5000 个 **`CLOSE_WAIT`** 连接，内存不断涨、接口卡死。请问这是“重启一下系统就彻底好了”的网络问题，还是该找谁解决？
2. 解释下面这条抓包命令里每个参数的意思：`sudo tcpdump -i eth0 tcp port 3306 -nn -c 50`。

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 大量 `CLOSE_WAIT` 基本可以断定是**本机应用程序没有正确关闭连接（连接泄漏 Bug）**。重启只是临时止血，应该保留现场并联系开发排查代码里 HTTP/数据库连接用完是否忘了 `close` 或异常分支没释放。
2. 在 `eth0` 网卡上（`-i eth0`），只抓走 TCP 协议且涉及 `3306` 端口（MySQL）的数据包；不做域名和服务名反解（`-nn`，更快）；抓满 50 个包就自动停止（`-c 50`）。

</details>

---

### 第 15 课：企业内网安全入口（跳板机/VPN）与 SSL 证书自动续签
> **标签**：刚需补课 | **里程碑**：M2, M3

#### 一句话搞懂
**跳板机和 VPN 是公司机房的“安检门”——员工绝不直接从咖啡馆连生产数据库；而证书自动续签是给网站雇个“自动续费闹钟”，免得证书过期引发全站社死事故。**

#### 核心知识（大白话精讲）
**1. 为什么真公司禁止你直接 SSH 连生产内网？**  
如果 50 台服务器每台都开公网 `22` 端口，相当于开 50 个大门让黑客逐个撬锁。正规公司只留 **1 道严防死守的安检门**：
- **跳板机 / 堡垒机（Bastion Host）**：唯一有公网入口且严密加固、带审计录像的机器。所有人先登录跳板机，再从跳板机内网跳转到目标服务器（现代企业常用开源 **JumpServer**）。
- **VPN（如 WireGuard / OpenVPN）**：给你的电脑和公司内网之间拉一条加密“秘密隧道”，连上后你的电脑就像坐在公司办公室里一样访问内网 IP。

**2. 免费的 HTTPS 证书与自动续签（Certbot / acme.sh）**：  
以前 HTTPS 证书一年几千块，现在最流行的是免费公益机构 **Let's Encrypt**，唯一特点是：**每张证书有效期只有 90 天**！所以**必须自动化续签**，绝不能靠人记在备忘录里。
- 验证方式：① HTTP-01（验证你确实控制这个域名 80 端口上的文件）；② DNS-01（自动加一条 TXT 记录验证，适合签泛域名 `*.example.com` 和内网服务）。

#### 动手实操 / 真实示例
> **运行环境**：Linux / WSL2。

```bash
# 1. SSH 一键穿过跳板机直达内网机器（ProxyJump -J，不用登两次！）
# 语法：ssh -J 跳板机用户@跳板机IP 目标用户@内网IP
ssh -J alice@203.0.113.10 app@10.0.1.25

# 把它写进 ~/.ssh/config，以后敲 "ssh prod-web" 一秒直达！
cat << 'EOF' >> ~/.ssh/config
Host bastion
    HostName 203.0.113.10
    User alice
    IdentityFile ~/.ssh/id_ed25519

Host prod-web
    HostName 10.0.1.25
    User app
    ProxyJump bastion
EOF
chmod 600 ~/.ssh/config

# 2. 用 Certbot 自动为 Nginx 申请并配置 Let's Encrypt 证书（需真实公网域名指向本机）
# sudo apt install -y certbot python3-certbot-nginx
# sudo certbot --nginx -d example.com -d www.example.com

# 测试自动续签是否正常（不会真改证书，演练一遍！）
# sudo certbot renew --dry-run

# 3. 检查任意线上网站的证书什么时候过期（运维巡检必备！）
echo | openssl s_client -servername example.com -connect example.com:443 2>/dev/null \
  | openssl x509 -noout -dates -subject
```

#### 新手最容易踩的坑
1. **以为签完 Certbot 就一劳永逸，结果 90 天后全站报“您的连接不是私密连接”**：常见原因是有人后来改了 Nginx 配置或关了 80 端口，导致后台定时续签任务默默失败了没人发现！**一定要跑 `certbot renew --dry-run` 并给证书剩余天数配监控告警（低于 14 天立刻报警！）。**
2. **把 SSH 私钥复制到跳板机上**：危险！如果跳板机被攻破，黑客顺手就拿走你连接所有机器的钥匙。用上面的 `ProxyJump (-J)`，你的私钥永远只留在自己电脑上！
3. **忘了给 `~/.ssh/config` 设 `600` 权限**：SSH 会直接拒绝读取该配置文件并报错 `Bad owner or permissions`。

#### 小练习与思考
1. 运行上面第 3 步的 `openssl` 命令查看 `example.com` 的证书有效期（`notBefore` 和 `notAfter`）。
2. 如果公司有一张泛域名证书 `*.internal.example.com` 用在内网测试环境（没有公网 80 端口），Let's Encrypt 应该选 HTTP-01 还是 DNS-01 验证方式？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 会打印出类似 `notBefore=...`、`notAfter=...` 和 `subject=CN = ...`，这就是编写证书过期监控脚本的核心命令。
2. 选 **DNS-01** 验证！因为内网没有暴露公网 80 端口给 Let's Encrypt 访问，而 DNS-01 只需要往域名 DNS 控制台临时添加一条 TXT 验证记录，且只有 DNS-01 支持签发 `*.example.com` 泛域名证书。

</details>
