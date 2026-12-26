# 阶段二：Linux 服务器与安全基础（第 5~13 课）

> 工作里 95% 以上的 Nginx 都跑在 Linux 上。这一阶段不仅覆盖入门操作，还补齐了真实上班第一周就会遇到的**挂硬盘、写后台服务、时间同步、`rsync` 备份、离线装软件、防火墙与 SELinux**。

## 第 5 课：为什么服务器都用 Linux？搭好你的练习场 【求职必学】

**本课目标**：选一个最省事的免费 Linux 练习环境并成功打开它。

### 一、为什么生产服务器几乎全用 Linux？
- **免费开源**、授权成本低（不用给每台服务器买 Windows 授权）。
- **省资源、极稳定**：没有花哨的桌面动画，一台 1 核 1G 内存的小机器也能稳稳跑几年不重启。
- **命令行效率高**：能写脚本自动化管 1000 台机器，点鼠标根本做不到。

### 二、主流 Linux 发行版怎么选？
- **Ubuntu / Debian**（使用 `apt` 装软件）：新手教程最多、云端非常流行。
- **Rocky Linux / AlmaLinux / CentOS Stream**（使用 `dnf`/`yum` 装软件，属于 RHEL 家族）：国内传统企业、金融、政企、运维面试里出现率极高。
- **国产信创系统（国内求职加分常识）**：如 **银河麒麟（Kylin）**、**统信 UOS**、**openEuler（欧拉）**。不用害怕，它们底层生态大多兼容 RHEL 或 Debian/Ubuntu（`dnf`/`yum`/`apt`/`systemctl` 基本通用），面试官提及时你知道它们属于信创国产替代即可！
- **怎么选**：建议新手用 **Ubuntu 26.04 LTS**（24.04 LTS 仍广泛在用）上手，后面面试前把 RHEL 家族的包命令 `dnf`、防火墙 `firewalld` 和 `SELinux` 也熟悉一遍（本教程会同时标注两边差异！）。

### 三、零成本搭建练习场（Windows WSL 2 + 虚拟机、Mac 虚拟机、云服务器全指南）

先看一张表，10 秒选出最适合你的方案：

| 方案 | 平台 | 上手难度 | 优点 | 最适合练哪些课 |
| :--- | :--- | :--- | :--- | :--- |
| **WSL 2** | 仅 Windows | ⭐ 最简单 | 启动秒开、省内存、和 VS Code/Docker 无缝打通 | 日常敲命令、Nginx、Shell、Docker（第 5~41 课） |
| **虚拟机（VM）** | Windows & Mac | ⭐⭐ 简单 | 完整独立系统、支持**快照后悔药**、可开多台模拟集群 | 挂硬盘 `mount`、防火墙、Keepalived 双机热备（全部课程！） |
| **OrbStack / Multipass** | Mac（M 芯片极佳） | ⭐ 最简单 | 秒起 Ubuntu 虚拟机，省电不发烫，替代 Windows 的 WSL 2 | 日常敲命令、Nginx、Docker、多节点练习 |
| **入门云服务器** | 任意电脑 | ⭐⭐ 简单 | 真实公网 IP + 云安全组 + 真实扫描日志 | HTTPS 证书、域名解析、安全实战（第 13、26、43 课） |

> **零基础常问：Mac 上有 WSL 吗？**  
> **没有。** WSL（Windows Subsystem for Linux）是微软专门给 Windows 做的 Linux 子系统；macOS 本身底层就是 Unix 系统，Mac 上想要“像 WSL 一样秒开的轻量 Linux”，直接用 **OrbStack** 或 **Multipass**！

#### 方案 A1：Windows 10/11 —— 安装 WSL 2（日常学习首选）
1. **一键安装 Ubuntu**：以**管理员身份**打开 PowerShell（右键开始菜单 → 终端管理员），运行：
   ```powershell
   wsl --install -d Ubuntu-26.04
   ```
   重启电脑后，按提示设置 Linux 用户名和密码（输密码时屏幕**不会显示星号**，盲输完按回车就行！）。
   > **报错提示“请启用虚拟化 / Virtualization”？** 重启按 `F2`/`Del`/`F10` 进 BIOS，开启 `Intel VT-x` 或 `AMD-V`（SVM Mode），并在 Windows「启用或关闭 Windows 功能」勾选 **适用于 Linux 的 Windows 子系统** 和 **虚拟机平台**。
2. **开启 `systemd`（超关键！否则 `systemctl start nginx` 会报错）**：
   进 Ubuntu 后执行：
   ```bash
   sudo tee /etc/wsl.conf << 'EOF'
   [boot]
   systemd=true
   EOF
   ```
   然后回到 **Windows PowerShell** 执行 `wsl --shutdown` 完全重启一次 WSL，再打开 Ubuntu 运行 `systemctl status` 验证已正常！
3. **WSL 2 日常管理 4 条命令（在 PowerShell 里敲）**：
   ```powershell
   wsl -l -v                                    # 查看已安装的发行版和 WSL 版本（确保是 2）
   wsl --shutdown                               # 彻底关闭释放内存
   wsl --export Ubuntu-26.04 D:\ubuntu_bak.tar  # 备份整台 Linux（学坏前留个存档！）
   wsl --unregister Ubuntu-26.04                # ⚠️ 彻底删除重装（会清空数据！）
   ```
4. **推荐效率工具 & 避坑**：
   - **Windows Terminal**（Win11 自带）、**VS Code + Remote - WSL 插件**、**Docker Desktop for Windows**（勾选 **Use the WSL 2 based engine**）。
   - **路径互通**：Ubuntu 里你的 `C:\` 在 `/mnt/c/`；Windows 资源管理器地址栏输入 `\\wsl$` 可直接打开 Ubuntu 文件。
   - **换行符坑（CRLF vs LF）**：别用记事本写 `.sh` 脚本！用 VS Code（右下角选 **`LF`**），或传进 Linux 后跑 `sed -i 's/\r$//' 脚本名.sh`。

#### 方案 A2：Windows 10/11 —— 安装传统虚拟机（练挂硬盘 / 多台集群必会！）
想模拟 **2~3 台独立服务器**练 `mount` 挂数据盘、Keepalived 双机热备、Ansible 批量管理时，用虚拟机最贴近真实机房！
1. **选软件（二选一，均个人免费）**：
   - **VMware Workstation Pro**（博通已对个人用户免费，稳定且网络功能强，推荐）
   - **Oracle VirtualBox**（开源免费，轻量，新手教程极多）
2. **下载 Linux ISO 镜像（Windows 电脑选 `amd64` / `x86_64` 架构！）**：
   - Ubuntu 26.04 LTS / 24.04 LTS **Server** 版（选 `ubuntu-26.04.x-live-server-amd64.iso`）
   - 或 Rocky Linux 10（`10.3`，9 系仍维护中）Minimal / DVD 版（选 `x86_64`）
3. **新建虚拟机推荐配置（每台）**：`2 核 CPU`、`2GB 内存`、`20GB 硬盘`（练第 11 课挂盘时，在设置里再额外添加一块 `5GB` 虚拟硬盘即可！）。
4. **看懂 3 种虚拟机网络模式（新手最容易迷糊！）**：

   | 网络模式 | 大白话含义 | 能不能上外网 | 本机能不能 SSH 连 | 多台虚拟机互连 |
   | :--- | :--- | :--- | :--- | :--- |
   | **NAT（默认）** | 虚拟机藏在你电脑后面共享上网 | ✅ 能 | 需配端口转发 | ✅ 能（同 NAT 网络下） |
   | **桥接（Bridged）** | 虚拟机像一台真实电脑直接连路由器 | ✅ 能 | ✅ 直接连 | ✅ 能（**最方便！**） |
   | **仅主机（Host-Only）** | 只在你电脑内部组一个封闭小局域网 | ❌ 不能 | ✅ 直接连 | ✅ 能（**练内网/VIP 极稳**） |

   > **推荐组合**：给每台虚拟机同时开 **1 张 NAT 网卡（上外网装软件）+ 1 张 Host-Only 网卡（固定内网 IP 如 `192.168.56.11`/`12` 专门 SSH 和练集群）**，这样即使你换 Wi-Fi 也不丢 IP！
5. **保命习惯：装完系统立刻拍「快照（Snapshot）」！**  
   右键虚拟机 → 拍摄快照（起名 `初始纯净系统`）。以后不管把配置改多炸、甚至误敲 `rm -rf`，**点一下恢复快照 3 秒满血复活！**

#### 方案 B1：Mac —— 轻量虚拟机（OrbStack / Multipass，替代 WSL 2）
先安装 Homebrew（打开「终端（Terminal）」，按 [brew.sh](https://brew.sh) 官方命令安装）。
- **OrbStack（Mac 首选，个人免费）**：启动只要 1 秒、内存自动回收、不发烫，同时自带 **Linux 虚拟机 + Docker 引擎**（支持 Apple Silicon M1/M2/M3/M4 和 Intel）。打开后在 `Machines` 点 `+` 即可创建 Ubuntu / Rocky Linux / Debian。
- **Multipass（官方 Ubuntu，完全免费命令行）**：
  ```bash
  brew install --cask multipass
  multipass launch 26.04 --name lab1 --cpus 2 --memory 2G --disk 10G
  multipass list             # 查看虚拟机状态和 IP
  multipass shell lab1       # 进入 Ubuntu 黑框框
  multipass stop lab1        # 关机省内存（delete --purge 删除）
  ```

#### 方案 B2：Mac —— 图形界面虚拟机（UTM / VMware Fusion，练多台集群）
1. **⚠️ Mac 下载镜像头号大坑：先看芯片选架构！**
   - **Apple Silicon Mac（M1 / M2 / M3 / M4）**：必须下载 **`arm64` / `aarch64`** 版本的 ISO（例如 `ubuntu-26.04-live-server-arm64.iso` 或 Rocky Linux `aarch64`）！下错 `amd64` 会巨卡甚至装不上。
   - **Intel 老款 Mac**：下载 **`amd64` / `x86_64`** 版本的 ISO。
2. **选软件（均个人免费，老版 VirtualBox 对 M 芯片支持较弱，建议优先用下面两个）**：
   - **UTM**（开源免费，M 芯片原生虚拟化速度飞快，App Store 收费但官网 `mac.getutm.app` 免费下载）。
   - **VMware Fusion Pro**（个人免费，界面成熟，支持**快照**和虚拟网卡自定义）。
3. **新建配置与网络**：每台 `2 核 CPU / 2GB 内存 / 20GB 硬盘`；网络选 **共享网络（Shared/NAT）** 即可上外网并从 Mac 终端直接 `ssh 用户名@虚拟机IP`；想模拟多台局域网集群则选 **桥接（Bridged）** 或 **自定义 Host-Only**；装好后同样记得立刻**拍快照**！
4. **效率工具**：推荐 **iTerm2** + **VS Code**（装了 OrbStack 就不用再重复装 Docker Desktop for Mac）。

#### 方案 C：入门云服务器（后期强烈推荐）
阿里云/腾讯云/华为云的学生或新客机（一年几十元），选 Ubuntu 26.04 LTS（或 24.04 LTS），能真正体验公网 IP、安全组和真实攻击日志。

### 动手小练习与面试自测
1. **动手练习**：打开你的 Linux 练习场（WSL 2 / OrbStack / Multipass / 虚拟机），输入 `cat /etc/os-release` 和 `systemctl status`（确认 `systemd` 正常运行）。
2. **面试与常识题**：
   - 国内政企常说的“信创系统”有哪些常见名字？平时练 Ubuntu，进公司碰到 Rocky Linux 或 openEuler 会完全不会用吗？
   - 在 Windows WSL 2 里为什么有时 `systemctl` 报错？Apple Silicon（M 芯片）Mac 装 Linux 虚拟机 ISO 该选 `amd64` 还是 `arm64`？虚拟机 `NAT`、`桥接`、`仅主机` 三种网络模式有什么区别？

<details>
<summary>💡 点我看参考答案</summary>

- **信创系统**：常见有银河麒麟（Kylin）、统信 UOS、openEuler；不会不通用！Linux 核心命令 90% 一致，主要差异在包管理器（`apt` vs `dnf/yum`）和安全策略（`ufw` vs `firewalld`/SELinux）。
- **WSL 2 的 `systemctl`**：默认老环境可能未开 `systemd`，在 `/etc/wsl.conf` 写入 `[boot]` + `systemd=true`，再在 PowerShell 执行 `wsl --shutdown` 重启即可。
- **Mac ISO 架构**：M1/M2/M3/M4 芯片必须选 **`arm64` / `aarch64`**；Intel 老款 Mac 选 `amd64` / `x86_64`。
- **三种网络模式**：`NAT` 共享宿主机上网（默认）；`桥接` 像路由器下独立一台电脑（局域网互访方便）；`仅主机` 封闭内网（无外网但 IP 固定、适合练集群）。

</details>

---

## 第 6 课：像打字聊天一样操作服务器（SSH 与常用命令） 【求职必学】

**本课目标**：学会远程登录 Linux，并在没有鼠标的情况下自如管理文件。

### 一、SSH 远程登录
```bash
# 基本格式：ssh 用户名@服务器IP -p 端口号(默认22可省略)
ssh root@123.45.67.89

# 退出登录
exit
```
> 推荐客户端工具：Windows 自带终端 / PowerShell、Tabby、MobaXterm、FinalShell、Xshell；Mac 自带 Terminal / iTerm2。

### 二、看懂 Linux 的“倒立文件夹大树”
Linux 没有 `C:\`、`D:\`，一切都挂在最顶层的斜杠 `/`（根目录）下面：
- `/etc`：**放所有配置文件**（比如 `/etc/nginx/nginx.conf`）
- `/var`：**放经常变动的文件**（日志 `/var/log`、网页默认常放 `/var/www`）
- `/usr`：装软件程序的地方（如 `/usr/local/nginx`）
- `/home`：普通用户的家目录；`/root` 是管理员的家目录
- `/tmp`：临时文件目录（重启可能被清空）
- `/opt`：常用来放第三方/自己部署的独立程序

### 三、每天敲 100 遍的保命命令
```bash
pwd                     # 我当前在哪个目录？
ls -lh                  # 列出文件，-l 看详情，-h 人性化显示大小(KB/MB/GB)
ls -la                  # 包含隐藏文件（以 . 开头的文件）
cd /etc/nginx           # 进入某个目录
cd ..                   # 返回上一级
cd ~                    # 回到自己的家目录
cd -                    # 回到上一次所在的目录（超好用！）

mkdir -p /data/web/app  # 递归创建多层文件夹
touch index.html        # 创建空文件
cp -r src/ dest/        # 复制（-r 用于复制整个文件夹）
mv old.txt new.txt      # 移动或重命名
rm file.txt             # 删除文件（⚠️ Linux 没有回收站！删了几乎找不回！）
rm -rf folder/          # 强制递归删除目录（敲之前检查三遍路径！）

cat file.txt            # 一次性打印小文件全部内容
less file.txt           # 分页看大文件（按空格翻页，/搜索，q退出）
head -n 20 file.txt     # 看前 20 行
tail -n 20 file.txt     # 看后 20 行
tail -f access.log      # 实时滚动盯着新日志（排错神器！Ctrl+C 退出）
find /etc -name "*.conf" # 按名字搜索文件
```

> **高效技巧**：输入命令或文件名时按 **`Tab` 键自动补全**；按 **`↑`/`↓`** 翻历史命令；按 **`Ctrl+C`** 中断卡住的命令。

### 四、软链接 vs 硬链接 & 重定向 / `xargs`（面试基础高频！）
```bash
# 软链接（类似 Windows 快捷方式，Nginx sites-enabled/ 里天天见！）
ln -s /etc/nginx/sites-available/demo.conf /etc/nginx/sites-enabled/demo.conf
# 硬链接（相当于同一份数据的第二个名字，删掉一个另一个还在；不能跨分区、不能链接目录）
ln a.txt a_hard.txt

# 标准输出(1) 与 标准错误(2) 重定向
ls /etc/nginx > ok.log 2> err.log       # 正常和报错分开存
command > all.log 2>&1                  # 正常和报错合并存到一个文件（脚本必备！）
command > /dev/null 2>&1                # 全扔进“黑洞”，静默执行

# xargs：把前面管道传来的多行结果，转成命令的参数！
find /var/log -name "*.gz" -mtime +30 | xargs rm -f
```

### 动手小练习与面试自测
1. **动手练习**：在 `/tmp/lab` 下创建 `a.txt` 和软链接 `a_link`，用 `ls -li` 对比它们的 inode 号，再删掉 `a.txt` 看看 `cat a_link` 会怎样。
2. **面试题**：软链接和硬链接最核心的区别是什么？`2>&1` 是什么意思？

<details>
<summary>💡 点我看参考答案</summary>

- **软链接 vs 硬链接**：软链接是独立的快捷方式文件（inode 不同），源文件删了它就变成“死链”；硬链接和源文件共享同一个 inode，删掉一个不影响另一个，但不能跨磁盘分区也不能给目录建硬链接。
- **`2>&1`**：把标准错误输出（文件描述符 `2`）重定向到和标准输出（`1`）同一个地方，这样正常日志和报错信息能一起写进日志文件。

</details>

---

## 第 7 课：谁能看、谁能改文件？（用户与权限管理） 【求职必学】

**本课目标**：彻底搞懂 `rwx` 和 `755`/`644`，遇到 `Permission denied` 瞬间修复。

### 一、普通用户 vs `root`
- `root` 是 Linux 的“上帝账号”，能删掉整个系统。日常工作尽量用**普通用户**登录，需要管理员权限时在命令前加 **`sudo`**。
```bash
id                      # 查看我是谁、属于哪个用户组
useradd -m -s /bin/bash ops   # 创建新用户 ops
passwd ops              # 给 ops 设置密码
su - ops                # 切换到 ops 用户
```

### 二、看懂 `ls -l` 的第一列
假设你看到：`-rw-r--r-- 1 nginx nginx 1024 Dec 1 10:00 index.html`
- 第 1 位：`-` 表示普通文件，`d` 表示文件夹，`l` 表示快捷方式（软链接）。
- 接下来 9 位分成 3 组，每组 3 位：
  1. **拥有者（u）**：`rw-`（能读能写不能执行）
  2. **所属组（g）**：`r--`（只能读）
  3. **其他人（o）**：`r--`（只能读）

**数字记忆法（面试必考）**：
- `r`（读 Read）= **4**
- `w`（写 Write）= **2**
- `x`（执行 Execute，对文件夹代表“能不能进入”）= **1**
- 把每组加起来：`644` = `rw-r--r--`（**网页文件/配置文件推荐**）；`755` = `rwxr-xr-x`（**文件夹/脚本程序推荐**）；`600` = `rw-------`（**私钥/密码文件推荐**）。

```bash
chmod 644 index.html            # 改权限
chmod 755 backup.sh             # 给脚本可执行权限
chmod -R 755 /var/www/mysite    # 递归改目录（注意别把普通文件也全 777！）
chown -R nginx:nginx /data/web  # 修改拥有者和所属组
```

> **新手大坑**：**千万不要遇到权限报错就无脑 `chmod 777`！** 这相当于把家门钥匙挂在大门口，面试官会直接判你安全意识不合格。

### 动手小练习与面试自测
1. **动手练习**：在 `/tmp` 创建一个 `secret.txt`，把它改成“只有你自己能读写，别人完全不能看”。
2. **面试题**：为什么文件夹通常需要 `x`（执行）权限，没有 `x` 会发生什么？如果 Nginx 提示打不开 `/home/ops/web/index.html`（报 403），即使文件是 `644`，还可能卡在哪里？

<details>
<summary>💡 点我看参考答案</summary>

- **第 1 题**：`chmod 600 secret.txt`（`rw-------`）。
- **第 2 题**：对文件夹来说，`x` 代表“能不能 `cd` 进入/穿过它”。很多时候文件本身是 `644`，但它的**上级目录 `/home/ops` 是 `700`**，导致 Nginx 的 `www-data` 用户根本穿不过去！记住：**排查 403 要从文件逐级往上看所有父目录权限**（`namei -l /路径` 一秒查看）。

</details>

---

## 第 8 课：编辑配置、装软件（含离线包）与管理服务 【求职必学】

**本课目标**：熟练改配置文件、在线/离线装软件、用 `systemctl` 管理后台服务。

### 一、编辑文本：`nano` 与 `vim` 救命指南
- **`nano nginx.conf`**：最适合新手，底下有提示（`Ctrl+O` 保存，`Ctrl+X` 退出）。
- **`vim nginx.conf`**（职场老手标配，至少会这 5 招）：
  1. 打开后默认是**查看模式**（不能打字）。
  2. 按 **`i`** 进入编辑模式，就能正常改字。
  3. 改完按 **`Esc`** 退回命令模式。
  4. 输入 **`:wq`** 回车 = 保存并退出；输入 **`:q!`** 回车 = **不保存强行退出**。
  5. 在命令模式下输入 `/关键词` 搜索，按 `n` 跳下一个；按 `dd` 删除整行，`u` 撤销。

### 二、在线装软件（包管理器）
```bash
# Ubuntu / Debian 系
sudo apt update && sudo apt install -y curl vim wget git

# Rocky Linux / AlmaLinux / CentOS 系
sudo dnf install -y curl vim wget git
```

### 三、内网环境 / 离线装软件常识（国企/实施岗常考）
很多银行、政企、工厂的服务器**不能连外网**。常见办法：
1. 在能上网的同版本机器上把安装包和依赖下载好（Ubuntu 用 `apt download`，RHEL 用 `dnf download --resolve 包名`）。
2. 用 U 盘或跳板机拷进内网服务器。
3. 离线安装：Ubuntu 用 `sudo dpkg -i *.deb`；RHEL 用 `sudo rpm -ivh *.rpm` 或搭建内网局部仓库（`createrepo`）。
4. 或者直接上传**源码包**自行编译安装（第 15 课细讲）。

### 四、管理后台服务：`systemctl`
```bash
sudo systemctl start nginx     # 启动
sudo systemctl stop nginx      # 停止
sudo systemctl restart nginx   # 重启
sudo systemctl reload nginx    # 重新加载配置（不中断连接，优先用这个！）
sudo systemctl status nginx    # 查看状态（看它是不是 active running）
sudo systemctl enable nginx    # 设置开机自动启动
sudo systemctl enable --now nginx  # 启动并设为开机自启
journalctl -u nginx -n 50 --no-pager  # 查看某个服务最近 50 条系统日志
```

### 动手小练习与面试自测
1. **动手练习**：用 `vim` 新建 `/tmp/test.conf`，输入一行文字后保存退出；再打开它乱敲一通后**不保存强制退出**。
2. **面试题**：公司内网服务器完全断外网，让你装一个软件，有哪些可行思路？`systemctl restart` 和 `reload` 有什么区别？

<details>
<summary>💡 点我看参考答案</summary>

- **离线装包**：① 在同系统版本联网机器上把包和所有依赖下载下来（`apt download` / `dnf download --resolve`）拷进内网安装；② 搭内网私有软件源/镜像仓；③ 传源码包编译安装。
- **`restart` vs `reload`**：`restart` 会先彻底停掉服务再启动（会有短暂中断）；`reload` 只让进程重新读取配置，通常不中断现有业务连接。

</details>

---

## 第 9 课：让程序关掉黑框也不死（后台守护与 `.service`） 【求职必学】

**本课目标**：解决新人第一周必踩的坑——“我一关 SSH 窗口，网站就打不开了！”

### 一、为什么会这样？
你在命令行直接运行 `python3 app.py`，这个程序是绑定在你当前 SSH 会话上的。你一断开 SSH，系统就会发挂断信号把程序顺手关掉。

### 二、三种常见解法（从小到大）
1. **临时救急：`nohup` + `&`**
   ```bash
   nohup python3 app.py > app.log 2>&1 &
   ```
   `nohup` 表示忽略挂断信号，`> app.log 2>&1` 把正常和报错日志都写进文件，`&` 放到后台。
2. **多窗口会话神器：`tmux` 或 `screen`**（跑耗时升级任务必备）
   ```bash
   tmux new -s work     # 创建叫 work 的持久窗口
   # 按 Ctrl+B 再按 D，把窗口“藏”到后台（断网也不中断）
   tmux attach -t work  # 重新连上继续看
   ```
3. **生产正规军：自己写 `systemd` 服务文件（强烈推荐掌握！）**
   创建 `/etc/systemd/system/myapp.service`：
   ```ini
   [Unit]
   Description=My Demo Web App
   After=network.target

   [Service]
   Type=simple
   User=www-data
   WorkingDirectory=/opt/myapp
   ExecStart=/usr/bin/python3 /opt/myapp/app.py
   Restart=always
   RestartSec=3

   [Install]
   WantedBy=multi-user.target
   ```
   生效并开机自启：
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable --now myapp
   ```
   好处：**开机自动起、程序崩了 3 秒自动复活、日志统一归 `journalctl` 管！**

### 三、更现代的定时任务：`systemd timer`（了解加分）
除了第 22 课会学的 `crontab`，现代 Linux 也常用 `systemd timer` 做定时任务（自带 `journalctl` 日志、支持补跑错过的任务）：
```ini
# /etc/systemd/system/mybackup.timer（同名配合 mybackup.service）
[Unit]
Description=Run backup daily at 02:30

[Timer]
OnCalendar=*-*-* 02:30:00
Persistent=true

[Install]
WantedBy=timers.target
```
开启：`sudo systemctl enable --now mybackup.timer`，查看所有定时器：`systemctl list-timers`。

### 动手小练习与面试自测
1. **动手练习**：试着用 `nohup sleep 120 > /tmp/s.log 2>&1 &` 起一个后台任务，再用 `ps aux | grep sleep` 找到它并礼貌关掉。
2. **面试题**：线上写一个 `.service` 文件时，改完后必须先执行哪条命令再启动？`Restart=always` 起什么作用？

<details>
<summary>💡 点我看参考答案</summary>

- **必敲命令**：`sudo systemctl daemon-reload`（让 systemd 重新扫描刚改过的 unit 文件）。
- **`Restart=always`**：只要进程异常退出（哪怕崩溃了），systemd 会按 `RestartSec` 等待几秒后自动帮它拉起来，起到进程守护作用。

</details>

---

## 第 10 课：看懂服务器体检表（CPU/内存/硬盘/端口） 【求职必学】

**本课目标**：服务器变慢、磁盘报满、端口冲突时，30 秒内抓出“真凶”。

```bash
# 1. 看 CPU 和整体负载（load average）
uptime          # 看最后三个数字：1/5/15 分钟平均负载（长期超过 CPU 核数说明忙不过来）
nproc           # 查看有几个 CPU 核心
top             # 实时任务管理器（按 P 按 CPU 排序，按 M 按内存排序，q 退出）

# 2. 看内存（重点看 available 可用内存，别被 buff/cache 吓到！）
free -h

# 3. 看硬盘容量和哪一个文件夹吃满了硬盘
df -h           # 看每个分区剩余空间
df -i           # 看 inode（小文件太多也会导致“有空间但写不进文件”！）
du -sh /var/log/* | sort -h   # 查哪个日志最大

# 4. 看进程和端口占用（排查 80 端口冲突神器）
ps aux | grep nginx
ss -tulnp                     # 列出所有正在监听的 TCP/UDP 端口和对应程序（推荐）
sudo lsof -i :80              # 专门查 80 端口被谁占了
kill -15 <PID>                # 礼貌通知进程退出（先用这个）
kill -9 <PID>                 # 强制秒杀进程（最后手段）
```

> **经典面试题**：`df -h` 显示还有 20G 空余，为什么还是报错 `No space left on device`？  
> **答案**：用 `df -i` 查一下，很可能是小文件数量把 **inode 编号耗尽**了；或者有个大文件被 `rm` 删了但进程还占着句柄没释放（用 `lsof +L1` 查）。

### 补充杀招：进程莫名消失？查是不是被 OOM 杀掉了！
服务器内存彻底耗尽时，Linux 内核的 **OOM Killer（内存杀手）** 会挑一个占内存最大的进程直接杀掉（常见受害者：MySQL、Java、大缓存程序），这时候业务自己的日志往往什么都来不及写！
```bash
# 查内核有没有触发 OOM 杀进程记录
sudo dmesg -T | grep -iE "oom|killed process"
sudo journalctl -k | grep -i "out of memory"
```

### Windows 与 Mac 等价体检命令速查

| 体检项 | Linux | Mac（终端） | Windows（PowerShell） |
| :--- | :--- | :--- | :--- |
| CPU / 内存占用 | `top` / `free -h` | `top` / `vm_stat` | `Get-Process \| Sort-Object CPU -Desc \| Select-Object -First 10` |
| 磁盘剩余空间 | `df -h` / `df -i` | `df -h` | `Get-PSDrive -PSProvider FileSystem` |
| 查 80 端口被谁占 | `ss -tulnp` / `sudo lsof -i :80` | `lsof -i :80` | `Get-NetTCPConnection -LocalPort 80 -State Listen` |
| 强杀进程 | `kill -9 <PID>` | `kill -9 <PID>` | `Stop-Process -Id <PID> -Force` |

### 动手小练习与面试自测
1. **动手练习**：依次运行 `uptime`、`free -h`、`df -h`、`df -i`、`ss -tulnp`，学会找到自己系统的可用内存（`available`）和磁盘剩余。
2. **面试题**：后端程序突然自己挂了，业务日志和 `error.log` 都没报错，你会怀疑什么？怎么确认？

<details>
<summary>💡 点我看参考答案</summary>

- 重点怀疑 **OOM Killer**（内存爆了被系统内核强杀）或被别人误发 `kill -9`。立即查 `dmesg -T | grep -i oom` 和 `journalctl -k` 验证；确认后再查内存泄漏、限制进程最大内存或加监控告警。

</details>

---

## 第 11 课：挂硬盘与时间同步（`mount`/`fstab`/LVM/`chrony`） 【求职必学】

**本课目标**：掌握新服务器上线必做的两件事——挂载数据盘和校准系统时间。

### 一、挂硬盘 4 步曲（云服务器买了新数据盘必用）
```bash
# 1. 看有哪些硬盘和分区（比如发现一块没挂载的 /dev/sdb）
lsblk

# 2. 分区（示例：大于 2TB 建议用 parted；小盘用 fdisk）
sudo fdisk /dev/sdb        # 依次按 n → p → 回车 → 回车 → 回车 → w

# 3. 格式化成文件系统（常用 ext4 或 xfs）
sudo mkfs.ext4 /dev/sdb1

# 4. 创建挂载点并挂载
sudo mkdir -p /data
sudo mount /dev/sdb1 /data
```
**关键一步：设置开机自动挂载**（否则一重启挂载就丢了！）：
1. 查分区 UUID：`sudo blkid /dev/sdb1`
2. 写入 `/etc/fstab`（末尾追加一行）：
   ```text
   UUID=你的UUID  /data  ext4  defaults  0  0
   ```
3. **测试一下别写错**（写错可能导致开不了机！）：`sudo mount -a`（没报错就稳了）。

- **LVM（逻辑卷）概念**：把多块物理硬盘拼成一个“大水池”，以后硬盘不够时可以**在线扩容**，生产环境非常常见（记住 `PV 物理卷 → VG 卷组 → LV 逻辑卷` 三层关系即可）。

### 二、时间同步（`chrony` / NTP）
多台服务器如果时间差了几分钟，HTTPS 证书可能校验失败、数据库主从和日志时间线全会乱套！
```bash
# 查看当前时间、时区、是否已开启同步
timedatectl
# 设置上海时区
sudo timedatectl set-timezone Asia/Shanghai
# 安装并启动 chrony（现代 Linux 推荐）
sudo apt install -y chrony    # RHEL 用 sudo dnf install -y chrony
sudo systemctl enable --now chronyd
chronyc tracking              # 检查同步状态
```

### 动手小练习与面试自测
1. **动手练习**：运行 `lsblk` 和 `timedatectl`，确认当前机器有哪些块设备、时区是不是 `Asia/Shanghai`、时间同步是不是开启的。
2. **面试题**：为什么写完 `/etc/fstab` 后**必须**执行 `mount -a`？如果多台服务器时间相差 10 分钟会引发什么问题？

<details>
<summary>💡 点我看参考答案</summary>

- **`mount -a`**：它会按 `/etc/fstab` 立刻试挂一次，如果有语法错误或 UUID 写错能当场发现，避免下次重启直接进不了系统（Emergency Mode）。
- **时间不同步的危害**：HTTPS 证书校验报错、Prometheus 监控曲线错乱、数据库主从与分布式日志时间线无法对齐、JWT/TOTP 令牌验证失败。

</details>

---

## 第 12 课：文件传输、打包与增量备份（`tar`/`scp`/`rsync`） 【求职必学】

**本课目标**：学会安全高效地传文件、打包压缩和做增量备份。

### 一、打包与压缩：`tar`
```bash
# 打包并 gzip 压缩：-c 创建, -z gzip, -v 显示过程, -f 指定文件名
tar -czvf nginx_bak_20261226.tar.gz /etc/nginx

# 解压到指定目录：-x 解压, -C 目标目录
tar -xzvf nginx_bak_20261226.tar.gz -C /tmp/restore/

# 不解压先偷看里面有什么
tar -tzvf nginx_bak_20261226.tar.gz
```

### 二、跨服务器传文件：`scp` 与 `rsync`
```bash
# scp：简单一次性复制（注意大写的 -P 指定 SSH 端口）
scp -P 22 index.html root@1.2.3.4:/var/www/html/
scp -r dist/ root@1.2.3.4:/var/www/html/

# rsync：增量同步神器！（只传改动过的部分，速度极快，支持断点续传）
# -a 归档保留权限时间戳  -v 显示详情  -z 传输压缩
rsync -avz /var/www/html/ root@1.2.3.4:/var/www/html/
```
> **⚠️ `rsync` 斜杠大坑**：  
> - `src/`（有斜杠）：把 `src` **里面的内容**同步到目标目录。  
> - `src`（没斜杠）：把**整个 `src` 文件夹本身**放进目标目录。

### 三、`rsync` 生产安全 3 宝 & 文件完整性校验
```bash
# ① 先演练不真改！（--dry-run / -n，防止路径写反删错文件！）
rsync -avzn --delete /data/web/ /backup/web/

# ② 排除不需要同步的目录，并限制带宽（单位 KB/s，防把生产网卡打满！）
rsync -avz --bwlimit=20480 --exclude='*.log' --exclude='.git' /data/web/ root@1.2.3.4:/data/web/

# ③ 传输大包或离线包后核对 SHA256 校验值（防传一半损坏或被篡改）
sha256sum nginx-1.30.9.tar.gz          # Linux
shasum -a 256 nginx-1.30.9.tar.gz      # Mac
# Windows PowerShell：Get-FileHash nginx-1.30.9.tar.gz -Algorithm SHA256
```
> **三平台差异提示**：`tar` 与 `scp` 在 **Linux、Mac、Windows 10/11 PowerShell** 里均已自带；`rsync` 在 **Linux 和 Mac** 里自带（Windows 原生无 `rsync`，推荐进 **WSL 2** 使用，或本机目录同步用自带的 `robocopy src dst /MIR`）。
>
> **警告**：`--delete` 会把“目标里有、源里没有”的文件全部删掉！**每次带 `--delete` 执行前，必须先加 `-n` 预演一遍看清单！**

### 动手小练习与面试自测
1. **动手练习**：在 `/tmp` 建 `src/` 和 `dst/` 两个目录，在 `src/` 放两个文件，分别用 `rsync -avz src/ dst/` 和 `rsync -avz src dst/` 观察结果差异。
2. **面试题**：`scp` 和 `rsync` 最大区别是什么？大文件线上同步为什么推荐加 `--bwlimit` 和 `--dry-run`？

<details>
<summary>💡 点我看参考答案</summary>

- **区别**：`scp` 每次全量覆盖复制；`rsync` 只传有差异的增量数据块，支持断点续传、排除文件和限速，大目录日常同步快得多。
- **`--bwlimit` 与 `--dry-run`**：限速防止同步任务抢光业务带宽；预演能避免配了 `--delete` 或写漏斜杠时误删线上数据。

</details>

---

## 第 13 课：服务器第一道防线（防火墙/安全组/密钥/SELinux） 【求职必学】

**本课目标**：学会“只开该开的门”，并排查“明明配对了却打不开”的经典坑。

### 一、两道门的概念：云安全组 + 系统防火墙
外网访问你服务器上的 Nginx，必须同时通过两道安检：
1. **云厂商控制台的「安全组」**（在机房外面的大楼保安）
2. **Linux 系统内部防火墙**（你自己房间门口的锁）

```bash
# Ubuntu 常见：ufw
sudo ufw allow 22/tcp       # 先放行 SSH！否则把自己锁外面！
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
sudo ufw status

# Rocky Linux / CentOS 常见：firewalld
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --reload
sudo firewall-cmd --list-all
```

### 二、SSH 密钥登录（告别弱密码被爆破）
黑客程序每天 24 小时在互联网上猜服务器密码。用密钥登录安全 100 倍：
```bash
# 1. 在你自己的电脑上生成一对钥匙（一路回车即可）
ssh-keygen -t ed25519 -C "my-laptop"

# 2. 把公钥（.pub）上传到服务器
#    Linux / Mac / Git Bash 写法：
ssh-copy-id ops@123.45.67.89

#    Windows PowerShell 没有内置 ssh-copy-id，改用这一行等效命令：
Get-Content "$env:USERPROFILE\.ssh\id_ed25519.pub" | ssh ops@123.45.67.89 "mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"

# 3. 验证不用输密码能登录后，再改服务器 /etc/ssh/sshd_config：
#    PasswordAuthentication no
#    PermitRootLogin no
#    然后执行 sudo systemctl restart sshd
```
> **安全提醒**：改 SSH 配置前，**务必保留一个已登录的窗口别关**，另开新窗口测试能登录再退出！

### 三、RHEL/CentOS 经典拦路虎：SELinux
有时候防火墙开了、权限 `755` 也对了，但 Nginx 代理后端还是报 `502` 或读静态目录报 `403`，可能是 **SELinux** 拦住了：
```bash
getenforce                  # 看状态：Enforcing 表示强制拦截
# 常见正确放行方式（比直接关闭 SELinux 更专业）：
sudo setsebool -P httpd_can_network_connect 1      # 允许 Nginx 反向代理连后端
sudo chcon -Rt httpd_sys_content_t /data/web       # 给自定义网页目录打标签
```

### 四、SSH 跳板机与端口转发隧道（安全连内网必会！）
公司里数据库和后台管理页面通常藏在内网，不允许公网直连。老手都这么安全连进去：
```bash
# ① 经由跳板机(bastion)直接登录内网目标机（ProxyJump）
ssh -J ops@跳板机公网IP ops@10.0.1.20

# ② 本地端口转发（SSH 隧道）：把远端内网的 3306 安全“拉”到你本机的 13306！
#    连上后，本机数据库客户端连 127.0.0.1:13306 就等于安全连上了内网 MySQL
ssh -N -L 13306:10.0.1.30:3306 ops@跳板机公网IP
```

### 动手小练习与面试自测
1. **动手练习**：在自己电脑生成一对 `ed25519` 密钥（如果已有可跳过），看看 `~/.ssh/` 下 `.pub` 公钥和无后缀私钥各是什么权限。
2. **面试题**：云服务器上 Nginx 配好且本机 `curl 127.0.0.1` 正常，但外网死活打不开，你按什么顺序排查？

<details>
<summary>💡 点我看参考答案</summary>

- **排查顺序**：① 检查 Nginx 是否监听 `0.0.0.0:80`（而不是仅 `127.0.0.1:80`）；② 检查 Linux 系统防火墙（`ufw`/`firewalld`）；③ 检查云厂商控制台**安全组入方向规则**是否放行 `80/443`；④ 若是 RHEL/CentOS 且反代报错，再查 **SELinux**（`getenforce`）。

</details>
