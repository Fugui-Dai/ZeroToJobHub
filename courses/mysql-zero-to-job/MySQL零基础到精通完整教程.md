# MySQL 零基础到精通・完整求职教程（8 阶段・42 课）

> **使用说明**
> * 这份教程专为**完全零基础、没写过代码的新手**编写：每个专业名词第一次出现时，都会配上大白话和生活例子。
> * 全文共 **8 个阶段、42 课**，涵盖：电脑常识 → SQL 基础与进阶 → 20 道真实业务实战 → 报错急救与导入导出 → 需求口径确认 → Git 与 Linux → 底层原理与调优 → 线上安全与工单 → 大厂架构 → 四大求职方向加餐、JD 避坑与面试题。
> * **学习建议**：不用一口气背完。每天学 1 课，亲手把 SQL 敲一遍，做完文末小练习再打勾推进！
> * **附带工具**：文末包含「小白防晕词典（30+ 术语）」和「一页纸 SQL 速查表」，随时翻查。

---

## 学习路线总览

1. **阶段一（第 1～4 课）**：零基础电脑常识 & 破冰入门 — *装好工具、建出第一张表*
2. **阶段二（第 5～9 课）**：SQL 核心基本功 — *增、删、改、查、排序、分组、常用函数*
3. **阶段三（第 10～16 课）**：SQL 进阶与现代特性 — *多表 JOIN、子查询/CTE、窗口函数、版本演进（8.4/9.7 LTS & 向量/JSON）、导入导出*
4. **阶段四（第 17～22 课）**：真实项目实战、排错与刷题 — *确认需求口径、奶茶外卖库、20 道高频 SQL、报错急救、Git、刷题套路*
5. **阶段五（第 23～24 课）**：Linux 服务器基础 — *远程连接、看文件、查进程与日志*
6. **阶段六（第 25～30 课）**：底层原理与性能调优 — *架构、事务、锁与 MVCC、B+ 树索引、EXPLAIN 优化、三大日志*
7. **阶段七（第 31～35 课）**：线上运维、安全红线与架构 — *权限、SQL 注入、工单与红线、备份恢复、主从复制、分库分表*
8. **阶段八（第 36～42 课）**：求职冲刺与岗位加餐 — *四大方向对照、A/B/C/D 加餐、看 JD 避坑与作品集、简历与面试高频 35 题*

---

## 阶段一：零基础电脑常识 & 破冰入门

### 第 1 课：认识数据库、MySQL 与核心名词

**本课目标**：用大白话搞懂数据库、MySQL、表、行、列、主键、SQL 和客户端/服务端这 8 个最高频名词。

#### 1. 什么是数据库和 MySQL？
想象你开了一家**奶茶店**，每天要记菜单、顾客、订单、库存：
* **数据库（Database）**：装着所有账本的**大铁皮文件柜**。
* **MySQL（DBMS，数据库管理系统）**：站在柜子旁、反应飞快、永不算错的**档案管理员**。你说“查一下今天卖出多少杯珍珠奶茶”，他一秒就能找出来。
* 平时大家经常把它们混着叫，你心里清楚：**数据库是“存数据的地方”，MySQL 是“管数据库的软件”**。

#### 2. 服务端 vs 客户端（新手安装后最容易晕的地方）
* **服务端（Server）**：默默在后台干活的“后厨/账房先生”，数据全归它管，**没有花哨窗口**。
* **客户端（Client）**：你用来跟后台说话的“收银台点餐屏”（比如黑框框命令行，或 DBeaver / Navicat 等漂亮软件）。
* 你的日常操作是：**在客户端发指令 → 服务端收到后干活 → 把结果传回给你看**。

#### 3. 一张表里的 5 个核心词（对比 Excel 一秒懂）
打开文件柜里的「饮品表 `drinks`」：

| id（编号） | name（饮品名） | price（价格） | category（分类） |
| :---: | :---: | :---: | :---: |
| 1 | 珍珠奶茶 | 15.00 | 奶茶 |
| 2 | 杨枝甘露 | 22.00 | 果茶 |
| 3 | 柠檬水 | 8.00 | 果茶 |

* **表（Table）**：就是 Excel 里的一个工作表（Sheet）。**一类东西放一张表**（菜单、顾客、订单分开存）。
* **字段 / 列（Column / Field）**：竖着的每一栏，例如 `price`，规定了“要记哪些信息”。
* **记录 / 行（Row / Record）**：横着的一条完整信息，例如 `2 | 杨枝甘露 | 22.00 | 果茶`。
* **主键（Primary Key，简称 PK）**：唯一识别每条记录的“身份证号”，比如 `id`。要求**不重复、不能为空**。不用饮品名做主键，是怕以后出现重名。
* **数据类型（Data Type）**：规定这一列只能放数字、文字还是日期，避免有人把价格写成“十五块”导致没法算总价。
* **关系型数据库**：表和表之间可以建立联系——比如订单表不用反复抄顾客手机号和地址，只记顾客的 `id`，就能顺藤摸瓜连到顾客表。

#### 4. SQL 是什么？长什么样？
**SQL** 是你跟 MySQL 对话的指令语言（念作 S-Q-L 或 “sequel”），长得非常像简单英文：

```sql
-- 查出所有价格不超过 15 元的饮品名和价格
SELECT name, price
FROM drinks
WHERE price <= 15;
```

**返回结果**：`珍珠奶茶 (15.00)`、`柠檬水 (8.00)`。
* `-- ` 开头的是**注释**，给人看的笔记，电脑会自动忽略。
* `;` **英文分号**表示“这一句话我说完了”。
* 平时把**增（Create）、查（Read）、改（Update）、删（Delete）**合称为 **CRUD**，这就是数据库 80% 的日常工作。

> **小练习 1**：如果新建一张「顾客表」，包含 `顾客id`、`姓名`、`手机号`、`注册时间`。
> 1）“张三的所有信息那一横行”叫什么？
> 2）“手机号那一竖栏”叫什么？
> 3）哪一列最适合做主键？

<details>
<summary>点击查看参考答案</summary>

1）**记录 / 行（Row / Record）**。
2）**字段 / 列（Column / Field）**。
3）**顾客id**（因为姓名可能重名，手机号将来也可能换号，专门的 `顾客id` 最稳妥）。

</details>

---

### 第 2 课：零基础必备电脑常识

**本课目标**：搞懂本机/远程服务器、IP/端口、环境变量 PATH 和 `utf8mb4` 编码，装软件和连库再也不发懵。

#### 1. 「本机」vs「远程服务器」
* **本机（Local）**：你眼前这台自己的电脑。练习阶段我们把 MySQL 装在自己电脑上。
* **远程服务器（Server）**：公司机房或阿里云/腾讯云里 24 小时不关机的大电脑，没有鼠标桌面。上班后你通过网络连过去操作数据。

#### 2. IP 地址和端口号——门牌号与房间号
连接数据库时，客户端总要你填**主机（Host）**、**端口（Port）**、**账号和密码**。送奶茶类比一下：
* **IP 地址 / 主机（Host）** = **大楼门牌号**（如 `10.0.0.88`），决定找哪台电脑。
  * **特殊暗号**：`localhost` 和 `127.0.0.1` 都表示 **“我自己这台电脑”**。
* **端口号（Port）** = **大楼里的房间号**，区分同一台电脑上的不同软件。
  * **MySQL 默认端口号是 `3306`**。

所以：连接 `127.0.0.1:3306` = 敲**自己电脑**里 **MySQL 房间**的门。

#### 3. 环境变量（PATH）——电脑的“快捷通讯录”
很多教程装完 MySQL 会让你“把 `bin` 目录加入环境变量 `PATH`”。
* 作用就是告诉电脑：“以后我随便在哪打 `mysql`，你去这个通讯录列表里找对应的程序！”
* **没配置时**：命令行会报错 `不是内部或外部命令` 或 `command not found`。
* **配置好了**：打开命令行直接输入 `mysql --version` 就能看到版本号。

#### 4. 为什么中文会变乱码？认准 `utf8mb4`
电脑只认识 `0` 和 `1`，需要一本“翻译字典（字符集/编码）”来对应汉字。存数据用一套、读数据用另一套，就会变成 `???` 或 `浣犲ソ`。
* **历史大坑**：MySQL 早期的 `utf8` 是**残血版**（最多 3 字节），存普通汉字没问题，但一存**表情符号（😊👍）或生僻字**就报错或变问号！
* **铁律**：建库、建表、连客户端时，**永远认准满血版 `utf8mb4`**（MySQL 8.0 默认就是它）。

> **新手避坑**：以后写所有 SQL 符号（逗号 `,`、分号 `;`、括号 `()`、单引号 `''`）**必须是英文半角**！中文逗号 `，` 和中文引号 `‘’` 是新手最常见的报错元凶。

> **小练习 2**：
> 1）同事发你主机 `192.168.10.25`、端口 `3306`，你要连的是自己电脑还是远程服务器？
> 2）评论区允许用户发 `超好喝👍`，编码必须选 `utf8` 还是 `utf8mb4`？

<details>
<summary>点击查看参考答案</summary>

1）**远程服务器**（只有 `localhost` 或 `127.0.0.1` 才是自己电脑）。
2）**`utf8mb4`**（只有它完整支持 4 字节 emoji 表情）。

</details>

---

### 第 3 课：安装 MySQL 与图形化工具（Windows + Mac + Linux 三系统保姆级）

**本课目标**：不管你用 **Windows**、**Mac** 还是 **Linux**，都能一次把 MySQL 服务端 + 图形客户端 **DBeaver** 装好、配通环境变量、成功连上并跑出第一条查询！

#### 1. 选版本与通用准备
* **推荐版本（2026 年底最新）**：优先安装 **MySQL 8.4 LTS** 或 **MySQL 9.7 LTS**（长期支持稳定版）。**⚠️ 注意**：老教材常推的 **MySQL 8.0 已于 2026 年 4 月正式停止官方支持（EOL）**，不再发安全补丁，新装环境别再选 8.0；官网上还有日历版本号的创新版（如 `26.7`、`26.10`），新手和生产环境选 **LTS** 就对了！
* **root 密码**：安装或初始化时会让你设置最高管理员 **`root`** 的密码。练习阶段设一个自己绝不会忘的密码（如 `123456`）并记下来！*（上班后生产环境必须使用复杂强密码。）*
* **路径避坑**：尽量不要装在带**中文或空格**的自定义文件夹里（保持默认安装路径最省事！）。

#### 2. Windows 完整安装步骤（一步步照做）
1. **下载安装包**：旧版合体式 **MySQL Installer** 只维护到 8.0 就停更了！现在装 **MySQL 8.4 / 9.7 LTS**，去官网（`dev.mysql.com/downloads/mysql/`）直接下载 **Windows (x86, 64-bit), MSI Installer**。
   * *(如果提示缺运行库，按提示装一个微软官方 `Visual C++ Redistributable` 即可。)*
2. **安装与自动配置（MySQL Configurator）**：
   * 双击 `.msi` 一路 Next 保持默认路径，安装完成后会自动弹出（或手动启动）独立的 **`MySQL Configurator`（`mysql_configurator.exe`）** 向导。
3. **关键配置**：
   * **Port（端口）**：保持默认 **`3306`** 不动。
   * **Authentication（认证方式）**：默认 **`caching_sha2_password`**（注意：8.4 起旧版 `mysql_native_password` 已默认禁用，9.0+ 已彻底移除）。
   * **Root Password**：填入你记好的密码，点 Next。
   * **Windows Service**：勾选开机自动启动服务（8.4 默认服务名 **`MySQL84`**，9.7 默认 **`MySQL97`**）。
   * 点 **Execute** 等待所有绿色对勾完成。
4. **配置环境变量 PATH**（让命令行到处能敲 `mysql`）：
   * 按 `Win` 键搜 **「编辑系统环境变量」** → 点右下角 **「环境变量」** → 下方「系统变量」里双击 **`Path`** → 点 **「新建」**，粘贴：`C:\Program Files\MySQL\MySQL Server 8.4\bin`（如果装的是 9.7 就把 `8.4` 改成 `9.7`）→ 一路点确定。
   * **⚠️ 必须关掉旧命令行窗口，重新打开！**
5. **验证成功**：按 `Win + R` 输入 `cmd` 回车，输入下面命令并按提示输入密码（输密码时屏幕**不会显示星号**，盲输完直接按回车！）：
   ```bash
   mysql -u root -p
   ```
   看到 `mysql>` 提示符，Windows 端就装好了！输入 `exit;` 即可退出。

#### 3. Mac 完整安装步骤（Apple Silicon M 系列 & Intel 通用）
* **方法一（最推荐）：Homebrew 一行安装**
  1. 先看终端有没有装过 `brew`：打开「终端（Terminal）」，输入 `brew -v`。没装过的话，去官网 `brew.sh` 复制安装命令（或国内镜像源）先装好 Homebrew。
  2. 安装并启动 **MySQL 8.4 LTS**（⚠️ Homebrew 的 `mysql@8.0` 已被标记弃用 `deprecated`，别再装 8.0！）：
     ```bash
     brew install mysql@8.4
     brew services start mysql@8.4
     ```
  3. **把 `mysql` 加入环境变量（新手最常漏的一步！）**：
     * **M1 / M2 / M3 / M4 芯片 Mac** 执行：
       ```bash
       echo 'export PATH="/opt/homebrew/opt/mysql@8.4/bin:$PATH"' >> ~/.zshrc
       source ~/.zshrc
       ```
     * **老款 Intel 芯片 Mac** 执行：
       ```bash
       echo 'export PATH="/usr/local/opt/mysql@8.4/bin:$PATH"' >> ~/.zshrc
       source ~/.zshrc
       ```
  4. **初始化设置 root 密码**（Homebrew 安装完默认 root 没密码！）：
     ```bash
     mysql_secure_installation
     ```
     一路按提示设置你的 `root` 密码（其余安全性问题练习阶段按 `y` 或回车确认即可）。
  5. **验证成功**：
     ```bash
     mysql -u root -p
     ```
     同样盲输密码回车，看到 `mysql>` 就大功告成！

* **方法二（不喜欢命令行）：官网 `.dmg` 图形安装包**
  去 `dev.mysql.com/downloads/mysql/` 下载对应芯片（`ARM64` 选 M 系列，`x86_64` 选 Intel）的 `.dmg` 包，双击一路下一步并在弹窗中设置 `root` 密码；装完可在「系统设置」最底部看到 MySQL 图标控制启动/停止，命令路径通常在 `/usr/local/mysql/bin`。

#### 4. Linux 完整安装步骤（Ubuntu/Debian & Rocky/AlmaLinux/RHEL 通用）
Linux 下安装后 `mysql` 命令默认就在 `/usr/bin/mysql`，**通常不用手动配 `PATH`**！按你用的发行版二选一：

* **A. Ubuntu / Debian 系（`apt`）——推荐用官方源装 MySQL 8.4 LTS**
  1. 去官网 `dev.mysql.com/downloads/repo/apt/` 复制最新版 **`mysql-apt-config_*.deb`** 下载地址（下面版本号仅作示例，以官网最新为准）：
     ```bash
     wget https://dev.mysql.com/get/mysql-apt-config_0.8.40-1_all.deb
     sudo dpkg -i mysql-apt-config_0.8.40-1_all.deb
     ```
  2. 弹出蓝色配置菜单 → 选 **`MySQL Server & Cluster`** → 选 **`mysql-8.4-lts` / `mysql-8.4`**（想装 9.7 可选 `mysql-9.7`）→ 回车回到主菜单 → 选 **`Ok` / `Apply`** 保存。
  3. 更新源并安装启动：
     ```bash
     sudo apt update
     sudo apt install -y mysql-server
     sudo systemctl enable --now mysql
     sudo systemctl status mysql
     ```
  4. 按提示设好 `root` 密码后，执行验证：
     ```bash
     mysql -u root -p
     ```
  > *(系统自带源提示：**Ubuntu 26.04 LTS** 自带源已默认是 **MySQL 8.4**，可直接 `sudo apt install -y mysql-server`；**Ubuntu 24.04 LTS** 自带源默认仍是 8.0，想用 8.4/9.7 LTS 请按上面用 `mysql-apt-config`！另外系统源装完默认 `auth_socket` 认证，先用 `sudo mysql` 免密进去，再执行 `ALTER USER 'root'@'localhost' IDENTIFIED WITH caching_sha2_password BY '你的密码';` 改密就能给 DBeaver 连了！)*

* **B. Rocky Linux / AlmaLinux / RHEL / CentOS Stream 系（`dnf`）——官方 Yum 源装 MySQL 8.4 LTS**
  1. **仅 8 系系统需要**先禁用自带旧模块（9 系跳过）：
     ```bash
     sudo dnf module disable mysql -y
     ```
  2. 安装官方源 RPM（以 **EL9** 为例；8 系把 `el9` 换成 `el8`；想装 9.7 可去官网 `dev.mysql.com/downloads/repo/yum/` 下对应 RPM）：
     ```bash
     sudo dnf install -y https://dev.mysql.com/get/mysql84-community-release-el9-1.noarch.rpm
     sudo dnf install -y mysql-community-server
     ```
  3. 启动服务并设开机自启（⚠️ 注意服务名是 **`mysqld`**，不是 `mysql`！）：
     ```bash
     sudo systemctl enable --now mysqld
     sudo systemctl status mysqld
     ```
  4. **找出安装时自动生成的临时 `root` 密码**并立刻改密：
     ```bash
     sudo grep 'temporary password' /var/log/mysqld.log
     mysql -u root -p
     ```
     登进去后第一句话必须改密码（否则不让做其他操作）：
     ```sql
     ALTER USER 'root'@'localhost' IDENTIFIED BY 'YourStrong#Pass2026!';
     ```

#### 5. 安装图形化客户端：DBeaver Community（Windows + Mac + Linux 通用）
纯黑框框练手太枯燥，推荐同时装一个**免费、跨平台、公司也在用**的软件 **DBeaver Community**（去 `dbeaver.io` 下载对应系统版本）：
* **Windows / Mac**：下载对应安装包双击下一步即可。
* **Linux 桌面版**：Ubuntu/Debian 下 `.deb` 包执行 `sudo dpkg -i dbeaver-ce_*.deb`（缺依赖补 `sudo apt -f install`）；RHEL/Rocky 下 `.rpm` 包执行 `sudo dnf install ./dbeaver-ce-*.rpm`；也可直接用 Flatpak。
  * *(提示：如果 Linux 是**没有桌面的远程服务器**，不要在服务器上装 DBeaver！把 DBeaver 装在你手边的 Windows/Mac 电脑上，通过 SSH 隧道远程连它即可。)*

连接步骤（三系统完全一样）：
1. 打开 DBeaver → 点左上角 **「新建连接（插头图标）」** → 选 **MySQL** → 下一步。
2. 填写 4 项：
   * `Server Host`：`localhost`
   * `Port`：`3306`
   * `Username`：`root`
   * `Password`：你刚设的密码
3. 点左下角 **「测试连接（Test Connection）」**（第一次会自动弹窗下载 MySQL 驱动文件，点「下载」即可）。
4. 看到绿色对勾 **Connected** → 点「完成」！

**三系统高频快捷键对照（顺手记下来！）**：

| 常用动作 | Windows / Linux | Mac |
| :--- | :---: | :---: |
| 打开新的 SQL 编辑器 | `Ctrl + ]` | `Cmd + ]` |
| 执行**当前光标这一条** SQL | `Ctrl + Enter` | `Cmd + Enter` |
| 执行编辑器里的**全部** SQL | `Alt + X` | `Option + X` |
| 一键格式化排版 SQL | `Ctrl + Shift + F` | `Cmd + Shift + F` |
| 注释 / 取消注释选中行 | `Ctrl + /` | `Cmd + /` |

#### 6. 三系统日常启停服务 & 常见安装报错急救
**服务启停**：
* **Windows**：按 `Win + R` 输入 `services.msc` → 找到 `MySQL84`（或 `MySQL97`）→ 右键「启动 / 停止 / 重启」。
* **Mac（Homebrew）**：`brew services start mysql@8.4` / `stop` / `restart` / `list`。
* **Mac（dmg 包）**：「系统设置 → MySQL」里点按钮启停。
* **Linux（Ubuntu / Debian）**：`sudo systemctl start / stop / restart / status mysql`
* **Linux（RHEL / Rocky / AlmaLinux）**：`sudo systemctl start / stop / restart / status mysqld`

**安装与连接 6 大常见报错速查（三系统对照）**：

| 报错现象 | Windows 解法 | Mac 解法 | Linux 解法 |
| :--- | :--- | :--- | :--- |
| **`command not found` / 不是内部或外部命令** | 把 MySQL 的 `bin` 目录加进系统变量 `Path` 后**重开 cmd** | 执行 `echo 'export PATH="..."' >> ~/.zshrc` 和 `source ~/.zshrc` | 用 `which mysql` 检查；源码/压缩包安装才需手动把 `bin` 加进 `~/.bashrc` |
| **`Public Key Retrieval is not allowed`** | DBeaver 连接编辑 →「驱动属性」里把 `allowPublicKeyRetrieval` 设为 **`true`** | 同左 | 同左 |
| **`mysql_native_password` 未加载 / 认证报错** | 8.4 默认禁用、9.0+ 移除；升级客户端改用 `caching_sha2_password`（8.4 可在 `my.ini` 临时加 `mysql_native_password=ON`） | 同左 | 同左（配置文件在 `my.cnf` / `mysqld.cnf`） |
| **端口 `3306` 被占用 / 启动失败** | `netstat -ano \| findstr 3306` 查 PID，去任务管理器结束或卸载旧版 | `lsof -i :3306` 查 PID，确认无用后 `kill PID` 或 `brew services stop` | `sudo ss -tulpn \| grep 3306`（或 `lsof -i :3306`）查占用进程 |
| **`Access denied for user 'root'@'localhost'`** | 核对大小写；忘密码可用 `--skip-grant-tables` 重置 | Homebrew 初装先试 `mysql -u root` 无密进再改密 | Ubuntu 默认包用 `sudo mysql` 改密；RHEL/Rocky 去 `/var/log/mysqld.log` 查 `temporary password` |
| **中文界面/输出乱码** | cmd 先敲 `chcp 65001`；DBeaver 一般默认 UTF-8 | 终端默认 UTF-8，确保建库用 `utf8mb4` | 检查 `locale` 是否为 `UTF-8`（如 `en_US.UTF-8` / `C.UTF-8`），建库用 `utf8mb4` |

#### 7. 装不上？先用“免安装兜底方案”练手 🆕
如果电脑配置老、公司电脑没权限安装，或安装报错暂时卡住了，**千万别因此放弃！** 选一种方式 1 分钟就能先跑 SQL：
* **在线免安装练习网站**：搜索 **DB Fiddle** 或 **SQLize**，选 `MySQL 8.4`（或 `8.0`），打开网页直接敲 SQL 看结果。
* **会一点 Docker 的同学**：一行命令秒起隔离的 **MySQL 8.4 LTS**（或改成 `mysql:9.7`；**Windows / Mac / Linux 三系统通用**，Linux 若提示权限不足就在前面加 `sudo`，练完可删不污染电脑）：
  ```bash
  docker run -d --name mysql84 -p 3306:3306 -e MYSQL_ROOT_PASSWORD=123456 mysql:8.4
  ```

#### 8. 顺便认识：MySQL vs PostgreSQL / SQLite / SQL Server 🆕
面试偶尔会问“数据库这么多，为啥用 MySQL？”——看懂这张表就行：

| 数据库 | 特点与定位 | 语法小差异举例 |
| :--- | :--- | :--- |
| **MySQL** | 开源、生态大、上手简单，国内互联网业务最主流 | 取前 5 行用 `LIMIT 5` |
| **PostgreSQL（PG）** | 开源、功能更强（复杂查询/JSON/地理数据很猛），近年很火 | `LIMIT 5`，更严格遵循标准 SQL |
| **SQLite** | 零配置单文件小数据库，常嵌在手机 App、浏览器和本地小工具里 | 轻量但几乎不支持高并发多人写入 |
| **SQL Server / Oracle** | 微软 / 甲骨文商业库，银行、政府、传统企业常见 | SQL Server 取前 5 行用 `SELECT TOP 5` |

> **定心丸**：只要把 MySQL 的 SQL 练熟，以后换到 PostgreSQL、Oracle 或数仓 Hive/ClickHouse，**85% 的写法完全通用**，几天就能无缝上手！

> **小练习 3**：安装完成后，在 DBeaver 里打开一个新的 SQL 编辑器（Windows / Linux 按 `Ctrl+]`，Mac 按 `Cmd+]`），输入下面这句话并按 `Ctrl+Enter` / `Cmd+Enter` 运行，看看屏幕输出了什么版本号：
> ```sql
> SELECT VERSION();
> ```

<details>
<summary>点击查看参考答案</summary>

会返回类似 `8.4.x` 或 `9.7.x` 的结果。能看到它，说明你的「客户端 → 服务端」已经彻底打通！

</details>

---

### 第 4 课：新建数据库与设计第一张表

**本课目标**：亲手创建数据库、学会挑对数据类型、给字段加上防错约束。

#### 1. 新建数据库（建文件柜）
```sql
-- 创建奶茶店数据库，指定 utf8mb4 编码
CREATE DATABASE IF NOT EXISTS milktea_shop
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_0900_ai_ci;

-- 切换进这个数据库（告诉 MySQL 接下来的操作都在这个柜子里做）
USE milktea_shop;

-- 顺便记住查看指令
SHOW DATABASES;  -- 看有哪些数据库
SHOW TABLES;     -- 看当前库里有哪些表
```

#### 2. 常用数据类型速查（别乱选！）
| 大类 | 类型名 | 适合存什么 | 新手避坑 |
| :--- | :--- | :--- | :--- |
| **整数** | `TINYINT` | 状态码（0/1/2）、年龄 | 范围 -128~127（无符号 0~255） |
| **整数** | `INT` | 普通数量、小表 ID | 最大约 21 亿 |
| **整数** | `BIGINT` | 大表主键 ID、订单号、手机号（建议手机号用字符串） | 用户/订单超千万必用它 |
| **小数** | `DECIMAL(10, 2)` | **金额、价格！**（总 10 位，小数 2 位） | **绝不用 `FLOAT`/`DOUBLE` 存钱**，会有精度误差（如 `0.1+0.2=0.30000000000000004`） |
| **文字** | `CHAR(n)` | **固定长度**（如 18 位身份证、MD5 码） | 不足会补空格，定长很快 |
| **文字** | `VARCHAR(n)` | **可变长度**（姓名、地址、商品标题） | 最常用！存多少占多少 |
| **长文字** | `TEXT` | 文章正文、商品详情长描述 | 不能设普通默认值 |
| **时间** | `DATE` | 生日等只要年月日的日期 | `2026-12-26` |
| **时间** | `DATETIME` | 下单时间、注册时间（最常用） | 不受时区切换影响，范围大 |
| **时间** | `TIMESTAMP` | 也存日期时间 | 只到 2038 年，且随系统时区变 |

#### 3. 常用约束（给每列定规矩，防止脏数据）
* `PRIMARY KEY`：**主键**，唯一识别每一行，不能为空、不能重复。
* `AUTO_INCREMENT`：**自动编号**，插新数据时 ID 自动 `+1`，不用你手动数。
* `NOT NULL`：**必填**，不允许留空（`NULL`）。
* `UNIQUE`：**不能重复**（比如手机号、用户名）。
* `DEFAULT 值`：**默认值**，你不填就自动用它（如库存默认 `0`）。
* `COMMENT '说明'`：**中文备注**，好习惯！方便自己和同事以后看懂每一列干嘛。

#### 4. 动手建出第一张表
```sql
CREATE TABLE drinks (
  id          BIGINT        PRIMARY KEY AUTO_INCREMENT COMMENT '饮品ID',
  name        VARCHAR(50)   NOT NULL UNIQUE            COMMENT '饮品名称',
  category    VARCHAR(20)   NOT NULL                   COMMENT '分类：奶茶/果茶/咖啡',
  price       DECIMAL(10,2) NOT NULL                   COMMENT '单价（元）',
  stock       INT           NOT NULL DEFAULT 0         COMMENT '库存杯数',
  is_on_sale  TINYINT       NOT NULL DEFAULT 1         COMMENT '是否上架：1是 0否',
  created_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='饮品菜单表';

-- 查看表结构
DESC drinks;
```

> **新手提醒**：不要轻易敲 `DROP TABLE drinks;` 或 `DROP DATABASE milktea_shop;`——这是**连表/连库直接永久删除**，执行前一定要睁大眼睛！

#### 5. 建完表怎么改结构？`ALTER TABLE` 实战 🆕
上班后经常遇到需求变更：“给饮品表加一列 `sugar_level`（默认甜度）！”这时就用 **`ALTER TABLE`**：
```sql
-- 1. 新增一列
ALTER TABLE drinks ADD COLUMN sugar_level VARCHAR(20) NOT NULL DEFAULT '标准糖' COMMENT '默认甜度';

-- 2. 修改列的数据类型或长度（注意：会覆盖原备注和默认值，要写全！）
ALTER TABLE drinks MODIFY COLUMN name VARCHAR(100) NOT NULL COMMENT '饮品名称';

-- 3. 重命名列
ALTER TABLE drinks CHANGE COLUMN sugar_level default_sugar VARCHAR(20) NOT NULL DEFAULT '标准糖';

-- 4. 新增 / 删除索引
ALTER TABLE drinks ADD INDEX idx_category (category);
ALTER TABLE drinks DROP INDEX idx_category;

-- 5. 删除一列（极其危险！先备份再确认没人用！）
ALTER TABLE drinks DROP COLUMN default_sugar;
```
> **线上大表避坑（面试加分！）**：给几千万行大表直接 `ALTER TABLE` 可能会**锁表卡死业务**！大厂通常使用 **Online DDL** 或无锁改表工具 **`gh-ost` / `pt-osc`**（原理：后台悄悄建新表拷贝数据、追平增量后再瞬间切换表名）。

> **小练习 4**：如果你要设计一张「员工表」，以下字段分别该选什么数据类型和约束？
> `员工ID`、`姓名`、`月薪（带两位小数）`、`入职日期`、`在职状态（1在职 0离职）`。

<details>
<summary>点击查看参考答案</summary>

* `员工ID`：`BIGINT PRIMARY KEY AUTO_INCREMENT`
* `姓名`：`VARCHAR(30) NOT NULL`
* `月薪`：`DECIMAL(10, 2) NOT NULL`（存钱一定用 DECIMAL！）
* `入职日期`：`DATE NOT NULL`（只要年月日就用 DATE）
* `在职状态`：`TINYINT NOT NULL DEFAULT 1`

</details>

---

## 阶段二：SQL 核心基本功——增删改查

### 第 5 课：加数据、改数据、删数据

**本课目标**：熟练使用 `INSERT`、`UPDATE`、`DELETE`、`TRUNCATE`，并养成**绝不手滑删光全表**的安全习惯。

#### 1. 增：`INSERT INTO`（往表里放数据）
```sql
-- 一次插入一条（强烈推荐写明列名，清晰不容易错位）
INSERT INTO drinks (name, category, price, stock)
VALUES ('珍珠奶茶', '奶茶', 15.00, 100);

-- 一次批量插入多条（工作中更高效！）
INSERT INTO drinks (name, category, price, stock)
VALUES
  ('杨枝甘露', '果茶', 22.00, 50),
  ('柠檬水',   '果茶',  8.00, 200),
  ('生椰拿铁', '咖啡', 19.00, 80),
  ('芋泥波波', '奶茶', 18.00, 60);
```
> **注意**：`id`、`is_on_sale`、`created_at` 都有自增或默认值，所以可以不写，MySQL 会自动填好。

**两个上班高频进阶增改写法 🆕**：
```sql
-- 1. 有就更新，没有就插入（接口同步、库存累加高频！）
-- 假设 name 有 UNIQUE 唯一索引：如果“珍珠奶茶”已存在，就把库存加上 20
INSERT INTO drinks (name, category, price, stock)
VALUES ('珍珠奶茶', '奶茶', 15.00, 20) AS new_row
ON DUPLICATE KEY UPDATE stock = stock + new_row.stock;  -- 现代标准行别名写法（旧写法 VALUES(stock) 已自 8.0.20 弃用）

-- 2. 连表批量更新（例如把 order_items 表里的成交价同步自 drinks 表的最新价格）
UPDATE order_items oi
JOIN drinks d ON oi.drink_id = d.id
SET oi.unit_price = d.price
WHERE oi.order_id = 101;
```

#### 2. 改：`UPDATE`（修改已有数据）
```sql
-- 把“珍珠奶茶”的价格改成 16 元，库存减 5
UPDATE drinks
SET price = 16.00,
    stock = stock - 5
WHERE name = '珍珠奶茶';
```
> **🚨 超级警告**：`UPDATE` **绝不能忘写 `WHERE`！** 忘了 `WHERE`，整张表所有饮品都会变成 16 块！（新闻里经常有“实习生忘写 WHERE 被辞退”的故事。）

#### 3. 删：`DELETE` vs `TRUNCATE`（删除数据）
```sql
-- 只删除“柠檬水”这一条
DELETE FROM drinks
WHERE name = '柠檬水';
```
面试常问 **`DELETE`、`TRUNCATE`、`DROP` 的区别**：

| 命令 | 删什么？ | 能不能带 `WHERE`？ | 自增 ID 会重置吗？ | 能不能后悔撤回（事务回滚）？ |
| :--- | :--- | :---: | :---: | :---: |
| `DELETE FROM 表` | 一行一行删数据 | ✅ 可以 | ❌ 不会 | ✅ 可以 |
| `TRUNCATE TABLE 表` | 一键清空表里所有数据，保留表结构 | ❌ 不行 | ✅ 重置回 1 | ❌ 通常不行 |
| `DROP TABLE 表` | 数据 + 表结构连锅端 | ❌ 不行 | 表都没了 | ❌ 不行 |

#### 4. 防误删“保命习惯”（现在就养成）
以后每次写 `UPDATE` 或 `DELETE` 之前：
1. **先用同样的 `WHERE` 写一遍 `SELECT *`**，亲眼确认筛选出来的是不是你要动的那几行。
2. 确认无误后，再把 `SELECT *` 改成 `UPDATE` 或 `DELETE`。
3. 客户端（如 DBeaver）里也可以开启“自动提交关闭/安全更新模式”，多一道保险。

> **小练习 5**：请写出 SQL——给所有「果茶」类饮品统一涨价 2 元。

<details>
<summary>点击查看参考答案</summary>

```sql
-- 第一步：先查一下确认要改哪些行
SELECT * FROM drinks WHERE category = '果茶';

-- 第二步：确认无误再更新
UPDATE drinks
SET price = price + 2
WHERE category = '果茶';
```

</details>

---

### 第 6 课：单表查询入门——把想要的数据挑出来

**本课目标**：掌握日常最常用的 `SELECT`、`DISTINCT`、`AS`、`WHERE` 各种筛选条件和模糊匹配。

#### 1. 挑列、起外号（`AS`）、去重（`DISTINCT`）
```sql
-- 1. 挑指定列，并用 AS 起中文外号（AS 可以省略，写上更清楚）
SELECT name AS 饮品名称, price AS 单价
FROM drinks;

-- 2. 看一共有哪几种分类（去掉重复的）
SELECT DISTINCT category
FROM drinks;

-- 3. 看所有列（练习时用；工作中大表尽量别用 SELECT *，只拿需要的列）
SELECT * FROM drinks;
```

#### 2. 条件筛选：`WHERE` 全家桶
```sql
-- 比较运算：=  !=（或 <>）  >  <  >=  <=
SELECT name, price FROM drinks WHERE price >= 18;

-- 并且（AND） / 或者（OR）——混用时一定要加括号！防优先级出错
SELECT name, category, price
FROM drinks
WHERE (category = '奶茶' OR category = '咖啡')
  AND price <= 19;

-- 范围筛选：BETWEEN ... AND ...（包含两端！）
SELECT name, price FROM drinks WHERE price BETWEEN 15 AND 20;

-- 列表筛选：IN（相当于多个 OR，写法清爽很多）
SELECT name, category FROM drinks WHERE category IN ('奶茶', '咖啡');

-- 模糊搜索：LIKE（% 代表任意个字符，_ 代表正好 1 个字符）
SELECT name FROM drinks WHERE name LIKE '%奶茶%';   -- 包含“奶茶”
SELECT name FROM drinks WHERE name LIKE '生%';     -- 以“生”开头
SELECT name FROM drinks WHERE name LIKE '___茶';   -- 4 个字且以“茶”结尾
```

#### 3. 新手头号大坑：怎么找「空值 `NULL`」？
在 SQL 里，`NULL` 表示“**不知道 / 没填**”（注意：它**不等于** `0`，也不等于空字符串 `''`！）。
* ❌ 错误写法：`WHERE phone = NULL`（永远查不到！）
* ✅ 正确写法：`WHERE phone IS NULL` 或 `WHERE phone IS NOT NULL`。

> **小练习 6**：从 `drinks` 表里查出：分类**不是** `'果茶'`、且价格在 `15～20` 元之间、名字里带 `'拿'` 或 `'奶'` 的饮品。

<details>
<summary>点击查看参考答案</summary>

```sql
SELECT name, category, price
FROM drinks
WHERE category <> '果茶'
  AND price BETWEEN 15 AND 20
  AND (name LIKE '%拿%' OR name LIKE '%奶%');
```

</details>

---

### 第 7 课：排序、分页与 SQL 真正的执行顺序

**本课目标**：掌握 `ORDER BY`、`LIMIT` 分页，并理解**为什么 SQL 不是按你写的顺序执行的**。

#### 1. 排序：`ORDER BY`
* `ASC`：从小到大（升序，**默认**）。
* `DESC`：从大到小（降序）。
```sql
-- 先按价格从高到低；价格一样时再按库存从多到少
SELECT name, price, stock
FROM drinks
ORDER BY price DESC, stock DESC;
```

#### 2. 分页：`LIMIT`（刷抖音/淘宝一页一页加载就是它）
```sql
-- 只要前 3 条
SELECT name, price FROM drinks ORDER BY price DESC LIMIT 3;

-- 跳过前 2 条，取接下来的 2 条（第 2 页，每页 2 条）
SELECT name, price FROM drinks ORDER BY price DESC LIMIT 2 OFFSET 2;
-- 简写形式：LIMIT 跳过条数, 取多少条
SELECT name, price FROM drinks ORDER BY price DESC LIMIT 2, 2;
```
> **分页公式**：第 `page` 页、每页 `size` 条 → `LIMIT size OFFSET (page - 1) * size`。

#### 3. 揭秘：编写顺序 vs 执行顺序（超重要！）
**我们写代码的顺序**：
`SELECT` → `FROM` → `WHERE` → `GROUP BY` → `HAVING` → `ORDER BY` → `LIMIT`

**MySQL 真正干活的顺序**：
1. `FROM`（先确定从哪张表拿数据）
2. `WHERE`（先过滤掉不要的行）
3. `GROUP BY`（再分组）
4. `HAVING`（过滤分组后的结果）
5. `SELECT`（挑出要显示的列、起别名）
6. `DISTINCT`（去重）
7. `ORDER BY`（排序）
8. `LIMIT`（截出前几条）

```text
【编写顺序】 SELECT → FROM → WHERE → GROUP BY → HAVING → ORDER BY → LIMIT
【执行顺序】 FROM → WHERE → GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY → LIMIT
```

> **💡 瞬间豁然开朗**：为什么 `WHERE` 里**不能用 `SELECT` 起的中文别名**，但 `ORDER BY` 里**可以**？
> 因为跑 `WHERE` 的时候，`SELECT` 还没执行呢，电脑还不认识那个别名！而跑 `ORDER BY` 时，`SELECT` 已经执行完了！

> **小练习 7**：查出 `drinks` 表里**价格第 2 便宜**的那 1 款饮品。

<details>
<summary>点击查看参考答案</summary>

```sql
SELECT name, price
FROM drinks
ORDER BY price ASC
LIMIT 1 OFFSET 1;
```

</details>

---

### 第 8 课：汇总统计与分组报表

**本课目标**：学会像 Excel 数据透视表一样用 `GROUP BY` 分组统计，彻底分清 `WHERE` 和 `HAVING`。

#### 1. 五大聚合函数（把多行算成 1 个数）
| 函数 | 作用 | 注意坑点 |
| :--- | :--- | :--- |
| `COUNT(*)` | 数总共有多少行 | 推荐数总行数用 `COUNT(*)` |
| `COUNT(列名)` | 数这一列**非 `NULL`** 有多少个 | 会跳过空值！ |
| `SUM(列名)` | 求和 | 自动忽略 `NULL` |
| `AVG(列名)` | 求平均值 | 自动忽略 `NULL`（注意分母不含 NULL） |
| `MAX(列名)` / `MIN(列名)` | 最大值 / 最小值 | 也支持日期和文字比较 |

```sql
SELECT
  COUNT(*)        AS 饮品总数,
  ROUND(AVG(price), 2) AS 平均价格,
  MAX(price)      AS 最贵,
  MIN(price)      AS 最便宜,
  SUM(stock)      AS 总库存
FROM drinks;
```

#### 2. 分组统计：`GROUP BY`
```sql
-- 统计每种分类有几款饮品、平均价是多少
SELECT
  category             AS 分类,
  COUNT(*)             AS 款数,
  ROUND(AVG(price), 2) AS 均价
FROM drinks
GROUP BY category;
```
> **黄金铁律**：用了 `GROUP BY` 后，`SELECT` 后面**只能放**：① `GROUP BY` 里写过的列；② 包裹在 `COUNT/SUM/AVG/MAX/MIN` 里的表达式。（否则 MySQL 8.0 默认会报 `1055` 错误。）

#### 3. 面试高频：`WHERE` vs `HAVING` 有什么区别？
* **`WHERE`**：**分组前**筛选**原始的每一行**（不能写 `COUNT(*)`、`SUM(...)` 这种统计条件）。
* **`HAVING`**：**分组后**筛选**统计出来的组**（专门用来写 `COUNT(*) >= 2` 这种汇总条件）。

```sql
-- 只统计价格 >= 10 的饮品，按分类汇总后，只留“饮品款数 >= 2”的分类
SELECT category, COUNT(*) AS 款数, AVG(price) AS 均价
FROM drinks
WHERE price >= 10
GROUP BY category
HAVING COUNT(*) >= 2;
```

#### 4. 空值兜底：`IFNULL` 与 `COALESCE`
```sql
-- 如果某列是 NULL，就显示 0
SELECT name, IFNULL(stock, 0) AS 库存 FROM drinks;
-- COALESCE 可以传多个备选，取第一个不是 NULL 的
SELECT COALESCE(NULL, NULL, '默认文本');  -- 返回 '默认文本'
```

> **小练习 8**：按 `category` 分组，查出每类饮品的总库存，并且只保留总库存超过 `100` 的分类，按总库存从高到低排序。

<details>
<summary>点击查看参考答案</summary>

```sql
SELECT category, SUM(stock) AS 总库存
FROM drinks
GROUP BY category
HAVING SUM(stock) > 100
ORDER BY 总库存 DESC;
```

</details>

---

### 第 9 课：常用内置函数实战

**本课目标**：掌握日常报表最高频的文字、数字、日期函数，以及超好用的 `CASE WHEN` 条件标签。

#### 1. 文字（字符串）函数
```sql
SELECT
  CONCAT('热销-', name)            AS 拼接,      -- 拼接文字
  LENGTH('abc')                    AS 字节数,    -- 3（中文 UTF-8 每个占 3 字节）
  CHAR_LENGTH('珍珠奶茶')          AS 字数,      -- 4（真正数有几个字！）
  SUBSTRING('13812345678', 1, 3)   AS 前三位,    -- 138
  TRIM('  hi  ')                   AS 去首尾空格,
  UPPER('abc')                     AS 转大写,
  LOWER('ABC')                     AS 转小写,
  REPLACE('珍珠奶茶', '珍珠', '椰果') AS 替换;
```

#### 2. 数字函数
```sql
SELECT
  ROUND(15.678, 2)  AS 四舍五入,  -- 15.68
  CEIL(15.1)        AS 向上取整,  -- 16
  FLOOR(15.9)       AS 向下取整,  -- 15
  ABS(-10)          AS 绝对值;    -- 10
```

#### 3. 日期时间函数（业务报表天天用！）
```sql
SELECT
  NOW()                                   AS 当前日期时间,
  CURDATE()                               AS 今天日期,
  DATE_FORMAT(NOW(), '%Y-%m')             AS 只要年月,        -- '2026-12'
  YEAR(NOW())                             AS 年,
  MONTH(NOW())                            AS 月,
  DATEDIFF('2026-12-31', '2026-12-26')    AS 相差天数,        -- 5
  DATE_ADD(CURDATE(), INTERVAL 7 DAY)     AS 七天后,
  DATE_SUB(CURDATE(), INTERVAL 30 DAY)    AS 三十天前;
```
> **查询某一天/某个月的避坑**：查 2026 年 12 月的数据，**优先用范围**：
> `WHERE created_at >= '2026-12-01' AND created_at < '2027-01-01'`，**尽量别写** `WHERE DATE_FORMAT(created_at, '%Y-%m') = '2026-12'`——后者会让后面学的“索引”失效，变慢！
>
> **跨时区“差 8 小时”大坑 🆕**：有些公司数据库存的是 **`UTC` 世界标准时间**，而业务按**北京时间（东八区 `+08:00`）**统计！直接按 `DATE(created_at)` 分组会错位 8 小时（凌晨 0～7 点的订单会被算到前一天）。排查方法：先用 `SELECT NOW(), UTC_TIMESTAMP(), @@time_zone;` 看当前时区；需要换算时用 `CONVERT_TZ(created_at, '+00:00', '+08:00')`（或在范围条件里按北京时间转成 UTC 区间再查）。

#### 4. 条件判断神器：`CASE WHEN`（给数据打标签！）
```sql
-- 按价格给每款饮品贴“档位标签”
SELECT
  name,
  price,
  CASE
    WHEN price < 12  THEN '平价'
    WHEN price < 20  THEN '常规'
    ELSE '高端'
  END AS 价格档位
FROM drinks;
```
> **高阶妙用**：把 `CASE WHEN` 放进 `SUM(...)` 里，可以一行算出多列汇总！
> ```sql
> SELECT
>   SUM(CASE WHEN category = '奶茶' THEN 1 ELSE 0 END) AS 奶茶数,
>   SUM(CASE WHEN category = '果茶' THEN 1 ELSE 0 END) AS 果茶数
> FROM drinks;
> ```

#### 5. 再收 3 个上班超实用的“救场小函数” 🆕
```sql
-- 1. NULLIF(分母, 0)：防“除零错误”！分母为 0 时自动变成 NULL，不报错
SELECT ROUND(10 / NULLIF(0, 0), 2) AS 安全除法;  -- 返回 NULL（搭配 IFNULL 可变 0）

-- 2. GROUP_CONCAT()：把分组后的多行文字合并到“同一格”里
SELECT category, GROUP_CONCAT(name ORDER BY price DESC SEPARATOR ' / ') AS 饮品清单
FROM drinks
GROUP BY category;

-- 3. REGEXP：简单正则筛选（例如挑出格式像 11 位 1 开头手机号的记录）
SELECT phone FROM users WHERE phone REGEXP '^1[3-9][0-9]{9}$';
```

> **小练习 9**：把手机号 `'13812345678'` 脱敏成 `'138****5678'`，怎么写 SQL？

<details>
<summary>点击查看参考答案</summary>

```sql
SELECT CONCAT(LEFT('13812345678', 3), '****', RIGHT('13812345678', 4));
```

</details>

---

## 阶段三：SQL 进阶——多表合作、现代特性与复杂统计

### 第 10 课：多表关系与企业级建表规矩

**本课目标**：学会设计多张关联表，懂“三范式”与适度冗余，记住大公司建表的 6 条硬规矩。

#### 1. 表之间的 3 种关系
1. **一对一（1 : 1）**：一个用户 对应 一张“实名认证详情表”。通常用来把不常查的大字段拆出去。
2. **一对多（1 : N）**：一个顾客 可以下 **多笔订单**。设计方法：**在“多”的那张表（订单表）里放一个 `user_id`** 指向顾客表。
3. **多对多（N : N）**：一个订单 可以买 **多种饮品**，一种饮品 也会出现在 **多个订单** 里。设计方法：**专门建一张“中间表”（订单明细表 `order_items`）**，同时记 `order_id` 和 `drink_id`！

#### 2. 什么是“三范式”？（设计不乱的 3 条常识）
* **第一范式（1NF）**：每列只放一个值，不能把“珍珠奶茶×2, 柠檬水×1”塞进同一个格子（否则没法统计卖了几杯！）。
* **第二范式（2NF）**：非主键列必须依赖**完整的主键**（别把商品名称混进只该存关系的表里）。
* **第三范式（3NF）**：别绕弯子重复存信息（比如订单表有 `user_id`，通常不用再重复存 `user_birthday`）。
* **反范式（适度冗余）**：真实工作里**不会死板照抄三范式**！例如订单明细表通常会**刻意多存一份当时的 `drink_price`（下单单价）**——因为奶茶下个月可能涨价，历史账单必须锁死当时的成交价！

#### 3. 为什么很多互联网公司「少用外键（Foreign Key）」？
* **外键**是数据库帮你强制检查：“订单里的 `user_id` 必须在用户表真实存在”。
* 听起来很好，但大公司高并发系统往往**不用物理外键**，而是由后端代码检查：因为外键会影响写入性能、增加锁冲突，而且以后做分库分表非常麻烦。*（但“逻辑上的关联 ID”一定都要有！）*

#### 4. 大公司建表 6 条硬规矩
1. **命名规范**：全小写、单词用下划线隔开（如 `order_items`），不用拼音缩写、不用保留字（别叫 `order`、`desc`）。
2. **存钱用 `DECIMAL(10, 2)` 或存“分”的整数 `BIGINT`**，绝不用 `FLOAT/DOUBLE`。
3. **逻辑删除（假删除）**：加一列 `is_deleted TINYINT DEFAULT 0`（0 正常，1 已删），平时删除只是改标记，防后悔。
4. **审计时间列**：每张核心表必备 `created_at`（创建时间）和 `updated_at`（自动更新 `ON UPDATE CURRENT_TIMESTAMP`）。
5. **状态用数字码 + 注释**：`status TINYINT COMMENT '0待支付 1已支付 2已完成 3已取消'`。
6. **时区统一**：服务器与数据库尽量统一用 `UTC` 或 `Asia/Shanghai`（东八区），并在文档里写清楚，别一半表东八区一半表伦敦时间！

> **小练习 10**：「学生」和「课程」之间是什么关系？需要几张表来存？

<details>
<summary>点击查看参考答案</summary>

**多对多（N : N）**（一个学生可选多门课，一门课有多个学生）。至少需要 **3 张表**：`students`（学生表）、`courses`（课程表）、`enrollments`（选课中间表，存 `student_id` 和 `course_id`）。

</details>

---

### 第 11 课：把多张表拼在一起查（JOIN）

**本课目标**：彻底分清 `INNER JOIN`、`LEFT JOIN`、`RIGHT JOIN`、自连接和 `UNION`，避开“数据翻倍”大坑。

先假设有两张极简表：
* `users`（顾客）：`(1, 张三)`, `(2, 李四)`, `(3, 王五)`
* `orders`（订单）：`(101, user_id=1, 30元)`, `(102, user_id=1, 20元)`, `(103, user_id=2, 50元)` *(王五还没下过单)*

#### 1. 最常用的两种连接（记住 95% 场景）

```text
INNER JOIN :   (左表 ∩ 右表)        —— 只留两边都匹配的
LEFT  JOIN :   [左表全部] + 匹配右表 —— 没匹配到的右表补 NULL
RIGHT JOIN :   匹配左表 + [右表全部] —— 没匹配到的左表补 NULL
LEFT ... WHERE 右.id IS NULL : [仅左表独有] —— 找“从未下过单的人”
```
```sql
-- 1. INNER JOIN（内连接）：只保留“两边都对得上”的行（王五不会出现）
SELECT u.name, o.id AS order_id, o.amount
FROM users u
INNER JOIN orders o ON u.id = o.user_id;

-- 2. LEFT JOIN（左连接）：以左表为主，左表的人全部保留！右边没对上的补 NULL（王五会出现，amount 为 NULL）
SELECT u.name, o.id AS order_id, o.amount
FROM users u
LEFT JOIN orders o ON u.id = o.user_id;
```
> **超高频面试题：找出从来没下过单的顾客！**
> ```sql
> SELECT u.name
> FROM users u
> LEFT JOIN orders o ON u.id = o.user_id
> WHERE o.id IS NULL;
> ```
* `RIGHT JOIN`：和 `LEFT JOIN` 反过来，以右表为主（工作中基本都写成 `LEFT JOIN`，可读性更好）。
* **自连接**：一张表自己连自己，比如员工表里有 `manager_id`（直属领导 ID），用 `employees e JOIN employees m ON e.manager_id = m.id` 就能查出每个人的老板名字。

#### 2. 上下拼接：`UNION` vs `UNION ALL`
* **`JOIN` 是左右拼接**（增加列），**`UNION` 是上下堆叠**（增加行，要求列数相同）。
* **`UNION`**：会自动去重（慢一点）。
* **`UNION ALL`**：**不去重，直接拼**（更快！确定不会重复或需要保留重复时永远用它）。

#### 3. 新手头号大坑：笛卡尔积与“金额翻倍”
1. 忘了写 `ON u.id = o.user_id`，3 个用户 × 3 笔订单会变成 **9 行**（笛卡尔积）！
2. **一对多 JOIN 后直接 `SUM`**：如果一笔订单有 3 个商品明细，把「订单表」和「订单明细表」JOIN 后再对 `orders.amount` 求和，这笔订单的金额会被**重复算 3 次**！
   * **解法**：先在子查询里按 `order_id` 把明细汇总好（变成 1:1），再去 JOIN 订单表！

> **小练习 11**：在 `LEFT JOIN` 里，把筛选条件 `o.status = 1` 写在 **`ON` 后面** 和写在 **`WHERE` 后面**，结果一样吗？

<details>
<summary>点击查看参考答案</summary>

**不一样！**
* 写在 **`ON` 后面**：只过滤右表匹配，左表所有行（哪怕没匹配到已支付订单的用户）**依然保留**，右表显示 `NULL`。
* 写在 **`WHERE` 后面**：先连接完，再把右表不是 `1` 的行（包括 `NULL`）全筛掉——`LEFT JOIN` 就退化成了 `INNER JOIN`！

</details>

---

### 第 12 课：拆解复杂查询——子查询与 CTE

**本课目标**：学会把绕脑子的需求拆成清晰的小步骤，掌握 `EXISTS` 与 MySQL 8.0 超好用的 `WITH ... AS`。

#### 1. 子查询（查询里套另一个查询）
```sql
-- 1. 标量子查询（返回 1 个值）：查比“平均价格”贵的饮品
SELECT name, price
FROM drinks
WHERE price > (SELECT AVG(price) FROM drinks);

-- 2. IN 子查询（返回一列）：查下过单的顾客
SELECT name FROM users
WHERE id IN (SELECT DISTINCT user_id FROM orders);

-- 3. EXISTS（判断“是否存在”，遇到第一条匹配就停，大表常比 IN 高效）
SELECT u.name
FROM users u
WHERE EXISTS (
  SELECT 1 FROM orders o WHERE o.user_id = u.id
);
```
> **⚠️ `NOT IN` 的坑**：如果子查询结果里混进了哪怕 **1 个 `NULL`**，整个 `NOT IN` 会返回**空结果**！所以排查“不存在”优先用 **`NOT EXISTS`** 或 **`LEFT JOIN ... WHERE ... IS NULL`**。

#### 2. 公用表表达式 CTE（`WITH ... AS`）——让代码像作文一样清楚！
以前写 5 层嵌套的子查询，自己隔两天都看不懂。MySQL 8.0 支持 **`WITH ... AS`**，相当于**把每一步结果暂存成一个“临时小表”**，一步步往下接：

```sql
WITH
  -- 第一步：算出每笔已支付订单属于哪个用户
  paid_orders AS (
    SELECT user_id, amount
    FROM orders
    WHERE status = 1
  ),
  -- 第二步：按用户汇总总消费
  user_spend AS (
    SELECT user_id, SUM(amount) AS total_amount
    FROM paid_orders
    GROUP BY user_id
  )
-- 第三步：连上用户表，找出总消费 >= 100 的 VIP
SELECT u.name, s.total_amount
FROM user_spend s
JOIN users u ON u.id = s.user_id
WHERE s.total_amount >= 100
ORDER BY s.total_amount DESC;
```
是不是一眼就看懂了？面试手写复杂 SQL 时用 CTE，面试官会觉得你逻辑特别清晰！

#### 3. 递归 CTE（`WITH RECURSIVE`）——解决「缺日期补 0」与层级树 🆕
做日报/折线图时，如果 `12-02` 一笔订单都没有，普通 `GROUP BY` 结果里会**直接少了 `12-02` 这天**！用递归 CTE 先生成完整连续日期，再 `LEFT JOIN` 订单表就能补上 `0`：
```sql
WITH RECURSIVE calendar AS (
  SELECT DATE('2026-12-01') AS dt
  UNION ALL
  SELECT DATE_ADD(dt, INTERVAL 1 DAY)
  FROM calendar
  WHERE dt < '2026-12-05'
)
SELECT
  c.dt,
  IFNULL(SUM(o.pay_amount), 0) AS 当日营收
FROM calendar c
LEFT JOIN orders o
  ON DATE(o.created_at) = c.dt AND o.status = 1
GROUP BY c.dt
ORDER BY c.dt;
```
> 提醒：MySQL 8.0 默认最大递归深度是 **1000**，生成一两年日期完全够用；递归 CTE 还能顺藤摸瓜查「公司部门上下级」和「评论区盖楼回复」。

#### 4. 面试经典：删除表里的重复数据（保留 `id` 最小的那一条） 🆕
假设 `drinks` 表手滑插了两遍 `'珍珠奶茶'`，只留最早那条（最小 `id`）：
```sql
DELETE d1
FROM drinks d1
JOIN drinks d2
  ON d1.name = d2.name AND d1.id > d2.id;
```
*(写之前老规矩：先改成 `SELECT d1.*` 亲眼确认要删的是哪些重复行！)*

> **小练习 12**：为什么 `WHERE id NOT IN (1, 2, NULL)` 查不出任何数据？怎么改写最安全？

<details>
<summary>点击查看参考答案</summary>

因为在 SQL 三值逻辑里，`id <> NULL` 结果是 `UNKNOWN`（未知），整串 `AND` 条件就变成了未知，一行都过不了。改用 **`NOT EXISTS`** 或 **`LEFT JOIN ... IS NULL`**，或者在子查询里加上 `WHERE col IS NOT NULL`。

</details>

---

### 第 13 课：窗口函数——面试最爱考的神器（MySQL 8.0+）

**本课目标**：掌握排名（`ROW_NUMBER`/`RANK`/`DENSE_RANK`）、累加求和、对比上一行/下一行（`LAG`/`LEAD`），轻松秒杀“每组前 N 名”！

#### 1. 它和 `GROUP BY` 有什么本质区别？
* **`GROUP BY`**：把多行**压缩合并**成 1 行（原来的明细不见了）。
* **窗口函数（`OVER (...)`）**：**保留每一行原始明细**，同时在旁边多加一列统计/排名结果！

#### 2. 三大排名函数（背下来，面试必考！）
假设某分类价格是 `22, 18, 18, 15`：

| 价格 | `ROW_NUMBER()` | `RANK()` | `DENSE_RANK()` |
| :---: | :---: | :---: | :---: |
| 22 | 1 | 1 | 1 |
| 18 | 2 | 2 | 2 |
| 18 | 3 | 2 | 2 |
| 15 | 4 | **4**（跳号） | **3**（不跳号） |

#### 3. 经典题：找出「每个分类价格前 2 名」的饮品（Top-N）
```sql
WITH ranked AS (
  SELECT
    category,
    name,
    price,
    DENSE_RANK() OVER (
      PARTITION BY category    -- 按分类各自划一个“小窗口”
      ORDER BY price DESC      -- 窗口内按价格从高到低排
    ) AS rn
  FROM drinks
)
SELECT category, name, price, rn
FROM ranked
WHERE rn <= 2;
```
> 提醒：窗口函数**不能直接写在 `WHERE` 里**，所以外面包一层 CTE 或子查询再 `WHERE rn <= 2`！

#### 4. 累加求和 & 看上一行/下一行（同比、环比、算差值）
```sql
SELECT
  dt,
  revenue,
  -- 从第一天累加到今天的累计销售额
  SUM(revenue) OVER (ORDER BY dt)           AS 累计营收,
  -- 取“前一天”的销售额（没有就填 0）
  LAG(revenue, 1, 0) OVER (ORDER BY dt)     AS 昨日营收,
  -- 算今天比昨天涨跌了多少
  revenue - LAG(revenue, 1, 0) OVER (ORDER BY dt) AS 日环比增量
FROM daily_sales;
```
* `LEAD(列, 1)` 则相反，是偷看“**下一行**”的值。

#### 5. 窗口函数再认 3 个实用帮手 🆕
* **`NTILE(4) OVER (ORDER BY 消费额 DESC)`**：把用户均匀切成 **4 份（四分位）**，轻松划出 Top 25% 高价值人群。
* **`PERCENT_RANK()`**：算出某个数据排在“**超过百分之多少的人**”（百分位排名）。
* **`FIRST_VALUE(列)` / `LAST_VALUE(列)`**：取窗口里的第一条 / 最后一条（用 `LAST_VALUE` 时别忘加窗口范围 `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`，否则默认只看到当前行！）。

> **小练习 13**：如果要给员工按部门发奖金，工资并列第一的两个人都是第 1 名，下一个人算**第 2 名**（不跳号），应该用哪个排名函数？

<details>
<summary>点击查看参考答案</summary>

**`DENSE_RANK()`**（`RANK()` 会让下一个人变第 3 名；`ROW_NUMBER()` 会强行分出 1、2 名）。

</details>

---

### 第 14 课：版本演进（8.4 / 9.7 LTS & 日历版）、JSON / 向量与排序规则 🆕

**本课目标**：答得出“MySQL 5.7 / 8.0 / 8.4 / 9.7 LTS 和 26.x 有啥区别”，了解最新原生 **`VECTOR`** 与超图优化器，会用 `JSON` 存灵活数据，不踩大小写坑。

#### 1. MySQL 版本演进全景（2026 年底最新面试必知！）
| 版本 | 状态（截至 2026 年底） | 你必须知道的变化 |
| :--- | :---: | :--- |
| **MySQL 5.7** | 早已停服（老系统遗留） | **不支持**窗口函数、CTE；默认字符集还是老版 `latin1` |
| **MySQL 8.0** | **2026 年 4 月已 EOL**（最后一版 `8.0.46`） | 经典里程碑：加入窗口函数、CTE、默认 `utf8mb4`、隐藏/降序/函数索引、移除查询缓存、数据字典进 InnoDB |
| **MySQL 8.4 LTS** | **当前主流稳定 LTS** | 默认禁用 `mysql_native_password`；**彻底移除旧版 `MASTER`/`SLAVE` 复制命令**（改用 `SOURCE`/`REPLICA`/`BINARY LOG`） |
| **MySQL 9.7 LTS** | **2026 年 4 月新 LTS（支持至 2034）** | **彻底移除** `mysql_native_password`；社区版重磅加入 **超图优化器**、原生 **`VECTOR`** 向量类型、**JSON 对偶视图**、**JavaScript 存储程序（MLE）** |
| **MySQL 26.x（如 `26.7` / `26.10`）** | 创新版（Innovation） | 9.7 之后**改用日历版本号 `YY.M.P`**（年.月.补丁），每季度发新功能，尝鲜测试用，生产首选 **LTS** |

**3 个最值得了解的 MySQL 9.7 LTS 现代新特性（面试加分！）**：
1. **原生 `VECTOR` 向量类型（拥抱 AI / RAG）**：InnoDB 表里可以直接存 AI 向量，搭配 `STRING_TO_VECTOR()`、`VECTOR_TO_STRING()` 和相似度计算 `VECTOR_DISTANCE()`（支持 `COSINE`、`EUCLIDEAN` 等）。
2. **Hypergraph Optimizer（超图优化器）**：过去只有商业版/云版能用，9.7 已进入免费社区版！面对复杂多表分析查询能挑出更聪明的连接顺序（可通过 `SET optimizer_switch = 'hypergraph_optimizer=on';` 开启测试）。
3. **JSON Duality Views & JavaScript 存储程序**：既能按“表格关系”读写、又能按“JSON 文档”直接增删改同一份数据；还能通过 MLE 组件用 **`LANGUAGE JAVASCRIPT`** 写存储函数和过程。

#### 2. `JSON` 字段基础（半结构化数据）
电商里商品属性千奇百怪（奶茶有“甜度/冰量”，衣服有“尺码/颜色”），用 `JSON` 列存拓展信息很方便：
```sql
CREATE TABLE product_ext (
  id   BIGINT PRIMARY KEY,
  attr JSON COMMENT '扩展属性'
);

INSERT INTO product_ext VALUES (1, '{"sweet": "少糖", "ice": "去冰", "toppings": ["珍珠", "椰果"]}');

-- 取出 JSON 里的某个值（->> 会去掉双引号，比 -> 更常用）
SELECT
  id,
  attr->>'$.sweet'       AS 甜度,
  attr->>'$.toppings[0]' AS 第一种小料
FROM product_ext
WHERE attr->>'$.ice' = '去冰';
```
> 原则：经常用来过滤/关联/统计的核心字段**一定要单独建列**；只有零散、不固定、偶尔查一下的拓展信息才放进 `JSON`。

#### 3. 排序规则 Collation（`'abc'` 到底等不等于 `'ABC'`？）
你可能见过这串吓人的名字：`utf8mb4_0900_ai_ci`，拆开看其实特简单：
* `utf8mb4`：满血版字符集。
* `ai` = *accent insensitive*（不区分重音符号，如 `e` 和 `é` 算一样）。
* **`ci`** = *case insensitive*（**不区分大小写！** 所以 `'abc' = 'ABC'` 会判为相等！）。
* **`utf8mb4_bin`** 或 `utf8mb4_0900_bin`：**区分大小写**（按二进制逐字节比）。
> **避坑**：如果业务里的兑换码、邀请码需要区分大小写（`'Ab12'` ≠ `'ab12'`），建这一列时记得指定 `COLLATE utf8mb4_bin`，或在查询时用 `BINARY`。

> **小练习 14**：老项目用的 MySQL 5.7，你写的 `ROW_NUMBER()` 报错了，为什么？怎么改？

<details>
<summary>点击查看参考答案</summary>

因为 **MySQL 5.7 不支持窗口函数**（8.0 才加入）。在 5.7 中要么升级数据库，要么用“用户变量 `@rn`”或“自连接计数”模拟排名。

</details>

---

### 第 15 课：视图、临时表、存储过程与触发器

**本课目标**：知道这四个“进阶对象”各是什么、什么时候用，以及为什么大公司一般禁/少用后两个。

1. **视图（View）——保存下来的“查询快捷方式”**
   * 不真正存数据，只是把一段常用的长 `SELECT` 起个名字，下次像普通表一样查：
     ```sql
     CREATE VIEW v_hot_drinks AS
     SELECT name, price FROM drinks WHERE price <= 20;

     SELECT * FROM v_hot_drinks;
     ```
   * **适用**：给只看某几列的同事“脱敏展示”（比如隐藏手机号、工资列），或复用固定报表。
2. **临时表（Temporary Table）——用完即焚的草稿纸**
   * `CREATE TEMPORARY TABLE tmp_xxx ...`，只在你当前这个连接里看得见，断开连接自动销毁，不污染正式库。
3. **存储过程（Stored Procedure）——写在数据库里的“程序脚本”**
   * 能把循环、判断、多条 SQL 打包存进数据库里调用。
4. **触发器（Trigger）——“自动连锁反应开关”**
   * 例如“每往订单表插一行，就自动扣一次库存”。

> **为什么互联网大厂普遍限制/禁止「存储过程」和「触发器」？**
> 1. **难排查**：代码藏在数据库里，开发人员找 Bug 时根本看不到暗地里触发了什么。
> 2. **难协作、难版本管理**：不像 Java/Python 代码能方便在 Git 里评审、回滚。
> 3. **给数据库增加负担**：数据库是最难扩容的瓶颈，应该专心存数据，复杂逻辑放在后端代码里。
> *(但在银行、传统 ERP 或部分数据仓库里依然会见到它们，所以面试要懂原理！)*

> **小练习 15**：想让实习生查订单数据，但不想让他看到用户的真实手机号和住址，用本课的哪个工具最合适？

<details>
<summary>点击查看参考答案</summary>

创建一个**视图（View）**，视图里只选取非敏感列（或把手机号脱敏），然后只给实习生账号授予这个视图的查询权限。

</details>

---

### 第 16 课：Excel / CSV 导入导出实战 🆕

**本课目标**：搞定上班第一天最常见的杂活——把 Excel/CSV 稳稳导进 MySQL，以及导出给老板不乱码。

#### 1. 导入前必做的 4 个检查（避开 90% 的坑）
1. **转成 `CSV UTF-8` 格式**：Excel 的 `.xlsx` 先另存为 **CSV UTF-8（逗号分隔）**。
2. **防长编号变科学计数法**：订单号、身份证超过 15 位，在 Excel 里双击打开会变成 `1.23457E+17` 并且**后面的数字永久变 0**！记住：用 **记事本 / VS Code** 打开查看，别用 Excel 直接点“保存”。
3. **统一日期格式**：尽量改成标准的 `2026-12-26 14:30:00`，别混用 `2026/12/26` 和 `26-Dec`。
4. **清理表头和空行**：删掉 Excel 顶部合并单元格的“大标题”、底部“合计行”。

#### 2. 怎么导入？
* **小白/几万行以内（最推荐）**：用 **DBeaver** 右键表名 →「导入数据（Import Data）」→ 选 CSV 文件 → 一一核对列映射 → 确认编码是 `UTF-8` → 执行！
* **几百万行大文件（飞快！）**：用 MySQL 的 **`LOAD DATA INFILE`** 命令（比一条条 `INSERT` 快几十倍）：
  ```sql
  LOAD DATA LOCAL INFILE '/path/to/orders.csv'
  INTO TABLE orders
  CHARACTER SET utf8mb4
  FIELDS TERMINATED BY ','
  ENCLOSED BY '"'
  LINES TERMINATED BY '\n'
  IGNORE 1 LINES;  -- 跳过第一行表头
  ```
  > *Windows / Mac / Linux 换行符小提醒*：Windows 生成的 CSV 换行符通常是 `\r\n`，Mac 和 Linux 通常是 `\n`。如果导入后最后一列莫名多出空格或回车，把 `LINES TERMINATED BY '\n'` 改成 `'\r\n'`（或直接用 DBeaver 导入，会自动识别）。

#### 3. 导出给老板/运营看，怎么防止 Excel 打开乱码？
* 在 DBeaver 查询结果上右键 →「导出数据」→ 可以**直接导成 `.xlsx`**，省心不乱码！
* 如果必须导 `.csv`，记得勾选 **UTF-8 with BOM**（Excel 双击打开才不会中文变乱码）。

> **小练习 16**：运营发给你一份 5 万行的订单 Excel，里面有 18 位数字的订单号。直接用 Excel 打开再点保存会出什么惨剧？怎么避免？

<details>
<summary>点击查看参考答案</summary>

18 位订单号会被 Excel 自动转为科学计数法，最后几位**永久丢失变成 `000`**！避免方法：用 Excel 的「数据 → 从文本/CSV 导入」把该列指定为**文本格式**，或直接用 DBeaver/Python 脚本读取原始文件导入。

</details>

---

## 阶段四：真实项目实战、排错急救、协作与刷题

### 第 17 课：听懂业务需求与确认“统计口径” 🆕

**本课目标**：把老板/产品经理口语化的模糊需求，精准翻译成没有歧义的 SQL，避开“数算对了但口径错了”的职场大坑。

#### 1. 现实 vs 考试
* **考试题**：会写明“查 `status = 1` 的非测试用户 2026 年 12 月订单总金额”。
* **真实上班**：老板只会扔来一句话——*“帮我拉一下上个月卖了多少钱，回头客多不多？”*

#### 2. 写 SQL 前必问的「口径确认 6 问清单」
1. **时间范围**：按“自然月（1号～月底）”还是“近 30 天”？按下单时间 `created_at` 还是支付时间 `paid_at`？
2. **有效订单**：未支付的算不算？**取消的、退款/部分退款的**扣不扣？
3. **金额口径**：算**商品原价**（GMV），还是算**用户实付金额**（扣掉优惠券、运费）？
4. **人群范围**：要不要剔除**公司内部测试账号、刷单账号、员工号**？
5. **去重标准**：“买过的人”是按 `user_id` 去重算人数，还是按订单数算人次？
6. **什么叫“回头客”**：历史上买过 ≥2 次？还是上个月买过 ≥2 次？同一天下两单算不算复购？

> **职场加分金句**：交数据给老板时，顺手附上一行字——*“口径说明：统计 2026-12-01 至 12-31 期间，已支付且未全额退款、剔除测试账号的实付金额。”* 别人会觉得你超级专业、靠谱！

> **小练习 17**：运营问你：“上周新注册用户的转化率是多少？” 请列出你在写 SQL 前应该反问确认的至少 3 个口径问题。

<details>
<summary>点击查看参考答案</summary>

1）“上周”具体是指哪一天到哪一天（周一到周日还是近 7 天）？
2）“转化”是指完成**下单**、还是完成**支付**、还是**核销未退款**？
3）转化观察窗口是“注册当天内”、“注册后 7 天内”，还是“截至今天”？
4）是否需要剔除内部测试/作弊注册账号？

</details>

---

### 第 18 课：从零设计一个完整业务数据库（奶茶外卖平台）

**本课目标**：把前面学的所有建表知识用起来，搭建一套可直接运行、贴近真实公司的完整项目库。

#### 1. 核心表关系图（文字 ER 图）
* `users`（顾客） **1 : N** `orders`（订单）
* `orders`（订单） **1 : N** `order_items`（订单明细） **N : 1** `drinks`（饮品）
* `users`（顾客） **1 : N** `user_logins`（登录日志，用来算留存率、连续登录）

#### 2. 完整建表 + 模拟数据（可直接复制到 DBeaver 整段运行！）
```sql
CREATE DATABASE IF NOT EXISTS tea_mall
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_0900_ai_ci;
USE tea_mall;

-- 1. 顾客表
CREATE TABLE users (
  id          BIGINT      PRIMARY KEY AUTO_INCREMENT,
  nickname    VARCHAR(30) NOT NULL,
  city        VARCHAR(20) NOT NULL DEFAULT '上海',
  is_test     TINYINT     NOT NULL DEFAULT 0 COMMENT '1测试号 0正常用户',
  created_at  DATETIME    NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='顾客表';

-- 2. 饮品表
CREATE TABLE drinks (
  id        BIGINT        PRIMARY KEY AUTO_INCREMENT,
  name      VARCHAR(50)   NOT NULL,
  category  VARCHAR(20)   NOT NULL,
  price     DECIMAL(10,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='饮品表';

-- 3. 订单主表
CREATE TABLE orders (
  id          BIGINT        PRIMARY KEY AUTO_INCREMENT,
  user_id     BIGINT        NOT NULL,
  pay_amount  DECIMAL(10,2) NOT NULL COMMENT '实付金额',
  status      TINYINT       NOT NULL COMMENT '0待支付 1已支付 2已退款 3已取消',
  created_at  DATETIME      NOT NULL,
  INDEX idx_user_time (user_id, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='订单表';

-- 4. 订单明细表（中间表 + 冗余下单单价）
CREATE TABLE order_items (
  id          BIGINT        PRIMARY KEY AUTO_INCREMENT,
  order_id    BIGINT        NOT NULL,
  drink_id    BIGINT        NOT NULL,
  unit_price  DECIMAL(10,2) NOT NULL COMMENT '成交当时单价',
  qty         INT           NOT NULL DEFAULT 1 COMMENT '购买杯数',
  INDEX idx_order (order_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='订单明细表';

-- 5. 登录日志表（算活跃、留存、连续登录）
CREATE TABLE user_logins (
  id          BIGINT   PRIMARY KEY AUTO_INCREMENT,
  user_id     BIGINT   NOT NULL,
  login_date  DATE     NOT NULL,
  UNIQUE KEY uk_user_day (user_id, login_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='每日登录去重表';

-- 灌入模拟数据
INSERT INTO users (id, nickname, city, is_test, created_at) VALUES
  (1, '阿明', '上海', 0, '2026-12-01 09:00:00'),
  (2, '小红', '北京', 0, '2026-12-01 10:30:00'),
  (3, '大壮', '上海', 0, '2026-12-02 14:00:00'),
  (4, '小丽', '广州', 0, '2026-12-03 11:15:00'),
  (5, '测试员', '上海', 1, '2026-12-01 08:00:00');

INSERT INTO drinks (id, name, category, price) VALUES
  (1, '珍珠奶茶', '奶茶', 15.00),
  (2, '杨枝甘露', '果茶', 22.00),
  (3, '生椰拿铁', '咖啡', 19.00),
  (4, '柠檬水',   '果茶',  8.00);

INSERT INTO orders (id, user_id, pay_amount, status, created_at) VALUES
  (101, 1, 37.00, 1, '2026-12-01 12:00:00'),
  (102, 1, 19.00, 1, '2026-12-03 15:00:00'),
  (103, 2, 22.00, 1, '2026-12-01 13:20:00'),
  (104, 3, 15.00, 2, '2026-12-02 16:00:00'), -- 退款
  (105, 4,  8.00, 1, '2026-12-04 18:00:00'),
  (106, 1, 15.00, 1, '2026-12-05 10:00:00'),
  (107, 5, 99.00, 1, '2026-12-01 08:10:00'); -- 测试号订单

INSERT INTO order_items (order_id, drink_id, unit_price, qty) VALUES
  (101, 1, 15.00, 1), (101, 2, 22.00, 1),
  (102, 3, 19.00, 1),
  (103, 2, 22.00, 1),
  (104, 1, 15.00, 1),
  (105, 4,  8.00, 1),
  (106, 1, 15.00, 1),
  (107, 2, 22.00, 4);

INSERT INTO user_logins (user_id, login_date) VALUES
  (1, '2026-12-01'), (1, '2026-12-02'), (1, '2026-12-03'), (1, '2026-12-05'),
  (2, '2026-12-01'), (2, '2026-12-02'), (2, '2026-12-08'),
  (3, '2026-12-02'), (4, '2026-12-03');
```

> **小练习 18**：上面 `orders` 里专门放了一个 `is_test = 1` 的测试用户订单（107 号，99 元）。真实写 SQL 时如果不关联 `users` 表过滤它，报表会多出多少虚假收入？

<details>
<summary>点击查看参考答案</summary>

会虚增 **99.00 元**（比实际有效总收入 101.00 元几乎翻了一倍）！所以业务分析里“过滤测试号”是铁律。

</details>

---

### 第 19 课：20 道企业高频查数实战（直接基于 `tea_mall` 练习！）

**本课目标**：把老板和面试官最爱问的 20 类业务指标全部亲手跑通一遍（默认口径：已支付 `status = 1` 且剔除测试用户 `is_test = 0`）。

```sql
-- 【1】有效订单总数、下单人数、实付总营收(GMV)、客单价
SELECT
  COUNT(*) AS 有效订单数,
  COUNT(DISTINCT o.user_id) AS 下单人数,
  SUM(o.pay_amount) AS 总营收,
  ROUND(SUM(o.pay_amount) / COUNT(*), 2) AS 客单价
FROM orders o
JOIN users u ON u.id = o.user_id
WHERE o.status = 1 AND u.is_test = 0;

-- 【2】按城市统计总消费与人数
SELECT u.city, COUNT(DISTINCT u.id) AS 人数, IFNULL(SUM(o.pay_amount), 0) AS 营收
FROM users u
LEFT JOIN orders o ON u.id = o.user_id AND o.status = 1
WHERE u.is_test = 0
GROUP BY u.city
ORDER BY 营收 DESC;

-- 【3】找出从未下过有效订单的用户
SELECT u.id, u.nickname
FROM users u
LEFT JOIN orders o ON u.id = o.user_id AND o.status = 1
WHERE u.is_test = 0 AND o.id IS NULL;

-- 【4】统计每个饮品的总销量（杯数）和销售额，按销量降序（热销榜）
SELECT d.name, d.category, SUM(oi.qty) AS 销量杯数, SUM(oi.unit_price * oi.qty) AS 销售额
FROM order_items oi
JOIN orders o ON o.id = oi.order_id
JOIN users u ON u.id = o.user_id
JOIN drinks d ON d.id = oi.drink_id
WHERE o.status = 1 AND u.is_test = 0
GROUP BY d.id, d.name, d.category
ORDER BY 销量杯数 DESC;

-- 【5】每日营收 + 累计营收（窗口函数）
WITH daily AS (
  SELECT DATE(o.created_at) AS dt, SUM(o.pay_amount) AS amt
  FROM orders o JOIN users u ON u.id = o.user_id
  WHERE o.status = 1 AND u.is_test = 0
  GROUP BY DATE(o.created_at)
)
SELECT dt, amt AS 当日营收, SUM(amt) OVER (ORDER BY dt) AS 累计营收
FROM daily;

-- 【6】每日营收与前一天差值（环比增量）
WITH daily AS (
  SELECT DATE(o.created_at) AS dt, SUM(o.pay_amount) AS amt
  FROM orders o JOIN users u ON u.id = o.user_id
  WHERE o.status = 1 AND u.is_test = 0
  GROUP BY DATE(o.created_at)
)
SELECT
  dt, amt,
  LAG(amt, 1, 0) OVER (ORDER BY dt) AS 上期营收,
  amt - LAG(amt, 1, 0) OVER (ORDER BY dt) AS 环比增减
FROM daily;

-- 【7】复购率（下过 >=2 笔有效订单的人 ÷ 总下单人数）
WITH user_cnt AS (
  SELECT o.user_id, COUNT(*) AS cnt
  FROM orders o JOIN users u ON u.id = o.user_id
  WHERE o.status = 1 AND u.is_test = 0
  GROUP BY o.user_id
)
SELECT
  COUNT(*) AS 总下单人数,
  SUM(CASE WHEN cnt >= 2 THEN 1 ELSE 0 END) AS 复购人数,
  ROUND(SUM(CASE WHEN cnt >= 2 THEN 1 ELSE 0 END) / COUNT(*) * 100, 2) AS 复购率百分比
FROM user_cnt;

-- 【8】退款率（按订单数）
SELECT
  COUNT(*) AS 非取消总订单,
  SUM(CASE WHEN o.status = 2 THEN 1 ELSE 0 END) AS 退款单数,
  ROUND(SUM(CASE WHEN o.status = 2 THEN 1 ELSE 0 END) / COUNT(*) * 100, 2) AS 退款率百分比
FROM orders o JOIN users u ON u.id = o.user_id
WHERE o.status IN (1, 2) AND u.is_test = 0;

-- 【9】每个用户的首单时间和首单金额（Top-1 窗口法）
WITH ranked AS (
  SELECT o.user_id, o.created_at, o.pay_amount,
         ROW_NUMBER() OVER (PARTITION BY o.user_id ORDER BY o.created_at ASC) AS rn
  FROM orders o JOIN users u ON u.id = o.user_id
  WHERE o.status = 1 AND u.is_test = 0
)
SELECT user_id, created_at AS 首单时间, pay_amount AS 首单金额
FROM ranked WHERE rn = 1;

-- 【10】每个饮品分类最贵的那一款（Top-N）
WITH r AS (
  SELECT category, name, price,
         DENSE_RANK() OVER (PARTITION BY category ORDER BY price DESC) AS rn
  FROM drinks
)
SELECT category, name, price FROM r WHERE rn = 1;

-- 【11】用户 RFM 简易分层（按消费总额打标签）
SELECT u.nickname, IFNULL(SUM(o.pay_amount), 0) AS 总消费,
  CASE
    WHEN IFNULL(SUM(o.pay_amount), 0) >= 50 THEN '高价值客户'
    WHEN IFNULL(SUM(o.pay_amount), 0) >= 20 THEN '潜力客户'
    ELSE '低频/未购客户'
  END AS 客户层级
FROM users u
LEFT JOIN orders o ON u.id = o.user_id AND o.status = 1
WHERE u.is_test = 0
GROUP BY u.id, u.nickname;

-- 【12】次日留存率 & 7日留存率（面试超高频！）
WITH cohort AS (
  SELECT id AS user_id, DATE(created_at) AS reg_date
  FROM users WHERE is_test = 0
)
SELECT
  COUNT(DISTINCT c.user_id) AS 注册总人数,
  COUNT(DISTINCT CASE WHEN DATEDIFF(l.login_date, c.reg_date) = 1 THEN c.user_id END) AS 次日留存人数,
  ROUND(COUNT(DISTINCT CASE WHEN DATEDIFF(l.login_date, c.reg_date) = 1 THEN c.user_id END)
        / COUNT(DISTINCT c.user_id) * 100, 2) AS 次日留存率,
  ROUND(COUNT(DISTINCT CASE WHEN DATEDIFF(l.login_date, c.reg_date) = 7 THEN c.user_id END)
        / COUNT(DISTINCT c.user_id) * 100, 2) AS 七日留存率
FROM cohort c
LEFT JOIN user_logins l ON c.user_id = l.user_id;

-- 【13】连续登录 >= 3 天的用户（经典“日期减去序号”法！）
WITH t AS (
  SELECT user_id, login_date,
         DATE_SUB(login_date, INTERVAL ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) DAY) AS grp
  FROM user_logins
)
SELECT user_id, MIN(login_date) AS 开始日期, MAX(login_date) AS 结束日期, COUNT(*) AS 连续天数
FROM t
GROUP BY user_id, grp
HAVING COUNT(*) >= 3;

-- 【14】找出相邻两笔订单间隔 <= 2 天的用户
WITH g AS (
  SELECT user_id, DATE(created_at) AS dt,
         LAG(DATE(created_at)) OVER (PARTITION BY user_id ORDER BY created_at) AS prev_dt
  FROM orders WHERE status = 1
)
SELECT DISTINCT user_id FROM g WHERE DATEDIFF(dt, prev_dt) <= 2;

-- 【15】销售额占总营收的百分比（窗口函数做分母！）
WITH d_amt AS (
  SELECT d.name, SUM(oi.unit_price * oi.qty) AS amt
  FROM order_items oi
  JOIN orders o ON o.id = oi.order_id AND o.status = 1
  JOIN users u ON u.id = o.user_id AND u.is_test = 0
  JOIN drinks d ON d.id = oi.drink_id
  GROUP BY d.id, d.name
)
SELECT name, amt,
       ROUND(amt / SUM(amt) OVER () * 100, 2) AS 占比百分比
FROM d_amt
ORDER BY amt DESC;

-- 【16】每笔订单买了几种不同饮品、一共几杯（连带率基础）
SELECT order_id, COUNT(DISTINCT drink_id) AS 饮品种类数, SUM(qty) AS 总杯数
FROM order_items
GROUP BY order_id;

-- 【17】同时买过“珍珠奶茶”和“杨枝甘露”的订单
SELECT oi.order_id
FROM order_items oi
JOIN drinks d ON d.id = oi.drink_id
WHERE d.name IN ('珍珠奶茶', '杨枝甘露')
GROUP BY oi.order_id
HAVING COUNT(DISTINCT d.name) = 2;

-- 【18】按周几统计订单量（发现周末还是工作日更忙）
SELECT DAYNAME(created_at) AS 星期, COUNT(*) AS 订单数
FROM orders WHERE status = 1
GROUP BY DAYNAME(created_at);

-- 【19】简易漏斗：注册人数 → 登录过 → 下过单 → 支付成功
SELECT '1_注册' AS 环节, COUNT(*) AS 人数 FROM users WHERE is_test = 0
UNION ALL
SELECT '2_登录过', COUNT(DISTINCT user_id) FROM user_logins l JOIN users u ON u.id = l.user_id WHERE u.is_test = 0
UNION ALL
SELECT '3_下过单', COUNT(DISTINCT user_id) FROM orders o JOIN users u ON u.id = o.user_id WHERE u.is_test = 0
UNION ALL
SELECT '4_已支付', COUNT(DISTINCT user_id) FROM orders o JOIN users u ON u.id = o.user_id WHERE u.is_test = 0 AND o.status = 1;

-- 【20】帕累托 / 累计占比（哪些头部饮品贡献了 80% 营收）
WITH s AS (
  SELECT d.name, SUM(oi.unit_price * oi.qty) AS amt
  FROM order_items oi
  JOIN orders o ON o.id = oi.order_id AND o.status = 1
  JOIN users u ON u.id = o.user_id AND u.is_test = 0
  JOIN drinks d ON d.id = oi.drink_id
  GROUP BY d.id, d.name
)
SELECT name, amt,
       ROUND(SUM(amt) OVER (ORDER BY amt DESC) / SUM(amt) OVER () * 100, 2) AS 累计营收占比
FROM s
ORDER BY amt DESC;
```

> **小练习 19**：理解第【13】题“连续登录”的巧思——为什么 `2026-12-01`、`12-02`、`12-03` 各自减去 `1, 2, 3` 天后，得到的结果完全一样？

<details>
<summary>点击查看参考答案</summary>

* `12-01` 减 1 天 = `11-30`
* `12-02` 减 2 天 = `11-30`
* `12-03` 减 3 天 = `11-30`
* 而中断后的 `12-05` 减 4 天 = `12-01`（不一样了！）
连续的日子**同步加 1、序号也同步加 1**，相减后得到的锚点日期完全相同，再按这个锚点 `GROUP BY` 计数就行了！这是面试高频神技！

</details>

---

### 第 20 课：常见红色报错码急救与排错心法 🆕

**本课目标**：看到红色英文报错不再慌张，学会 10 秒定位 90% 的新手常见错误，并学会高效查资料/向 AI 提问。

#### 1. 新手高频 10 大报错码急救表
| 报错码 | 常见英文关键词 | 大白话原因 | 立刻怎么修？ |
| :---: | :--- | :--- | :--- |
| **`1064`** | `syntax error near ...` | **语法写错了**（中文逗号、少括号、关键字拼错） | 盯紧 `near` **前面**那几个字！ |
| **`1045`** | `Access denied for user` | 账号或密码错了，或没允许该 IP 登录 | 核对密码和用户权限 |
| **`2003`** | `Can't connect to MySQL server` | 连不上服务（服务没开/端口错/防火墙拦了） | 先确认 MySQL 服务在运行、端口是不是 3306 |
| **`1054`** | `Unknown column` | 表里根本没这一列（拼写错或表别名错） | 用 `DESC 表名;` 核对列名 |
| **`1146`** | `Table doesn't exist` | 找不到这张表（或忘写 `USE 数据库名;`） | `SHOW TABLES;` 看当前在哪个库 |
| **`1062`** | `Duplicate entry` | **主键或唯一列重复**了 | 检查是否重复插入同一条 ID/手机号 |
| **`1055`** | `ONLY_FULL_GROUP_BY` | `GROUP BY` 后 `SELECT` 了没分组也没聚合的列 | 补进 `GROUP BY` 或套上 `MAX/ANY_VALUE` |
| **`1366`** | `Incorrect string/integer value` | 编码不兼容（如往 `utf8` 塞 emoji）或往数字列塞文字 | 检查编码是否 `utf8mb4`，核对数据类型 |
| **`1205`** | `Lock wait timeout exceeded` | 等锁等太久超时了（别的事务一直占着没提交） | 检查是不是开了事务忘了 `COMMIT`/`ROLLBACK` |
| **`1213`** | `Deadlock found` | **死锁**，MySQL 自动回滚了其中一个事务 | 代码里重试一次该事务；检查加锁顺序 |

#### 2. 高效排查 & 给 AI 提问的万能模板
千万别只发一句“我 SQL 报错了怎么办？”。把下面 4 要素一起发出来，问题一秒解决：
1. **你的 SQL 版本**（如 MySQL 8.4 LTS / 9.7 LTS）
2. **相关表的结构**（贴 `SHOW CREATE TABLE 表名;` 或列名）
3. **你运行的完整 SQL**
4. **完整的红色报错原文** + 你本来想查出什么

> **小练习 20**：报错 `Error 1064: You have an error in your SQL syntax near 'FROM drinks'`，问题通常在 `FROM drinks` 自己，还是它**前面的那一行**？

<details>
<summary>点击查看参考答案</summary>

十有八九在它**前面**！比如上一行末尾多了一个逗号（`SELECT name, price, FROM drinks;`）或者漏了右括号。

</details>

---

### 第 21 课：团队协作、Git 版本管理与 SQL 规范

**本课目标**：学会像正规工程师一样保存和管理 SQL 脚本，不让“改坏了找不回”的悲剧发生。

#### 1. Git 是什么？（代码的“时光机 / 游戏存档”）
* 团队开发时，不要存一堆 `统计报表_最终版_真的最终版2.sql`。
* 用 **Git** 把 `.sql` 文件存进仓库（如 GitHub / GitLab）：每次修改写一句说明（叫 Commit），谁改的、什么时候改的、改了哪一行，一清二楚，随时能回退！
* 最常用的 4 条命令：
  ```bash
  git status               # 看看哪些文件改过了
  git add report.sql       # 放进“待存档区”
  git commit -m "新增复购率SQL"  # 正式存档并写备注
  git push                 # 上传到团队云端仓库
  ```

#### 2. 团队管理表结构变更的小技巧
* 建表/改表的 SQL 统一按顺序编号保存：
  * `V001__init_tables.sql`
  * `V002__add_user_city.sql`
  * `V003__add_order_index.sql`
* 这样谁拿到项目，按编号顺序跑一遍，本地就能还原出一模一样的数据库（真实项目常用 Flyway / Liquibase 自动跑这些脚本）。

> **小练习 21**：同事把你上周写的 `复购率.sql` 改坏了，如果文件放在 Git 里，最方便的好处是什么？

<details>
<summary>点击查看参考答案</summary>

能**精确对比（diff）改了哪几行**，并且能**一键回退**到上周正常工作的历史存档。

</details>

---

### 第 22 课：刷题训练——6 大高频解题套路

**本课目标**：从“看答案懂”练到“自己闭眼写出来”，总结面试刷题的 6 大万金油模板。

#### 1. 去哪刷题？（按顺序来，别乱跳）
1. **LeetCode（力扣）《SQL 50 题》**：最适合建立手感，题目贴近真实业务。
2. **牛客网「SQL 篇」**：国内大厂校招/社招真题特别多，界面接地气。

#### 2. 6 大高频解题套路（以后看到题直接套）
| 题型特征 | 一眼想到的解法模板 |
| :--- | :--- |
| 找“从来没有过 XX 记录”的人 | **`LEFT JOIN ... WHERE 右表.id IS NULL`** |
| 找“每组前 N 名 / 最高 / 最新” | **窗口函数 `ROW_NUMBER`/`DENSE_RANK` + `PARTITION BY`** |
| 找“连续 N 天登录 / 连续出现” | **`DATE_SUB(日期, INTERVAL ROW_NUMBER() DAY)` 按结果分组** |
| 算“留存率 / 转化率 / 占比” | **`COUNT(DISTINCT CASE WHEN ... END) / COUNT(DISTINCT ...)`** |
| 对比“今天 vs 昨天 / 上一行” | **`LAG()` / `LEAD()`** 或自连接 |
| 查“第 N 高的值（可能空）” | **`ORDER BY ... DESC LIMIT 1 OFFSET N-1`** + `IFNULL(..., NULL)` |

> **小练习 22**：刷题卡住超过 20 分钟怎么办？

<details>
<summary>点击查看参考答案</summary>

果断看优秀题解，**合上答案用自己的话重敲一遍**，记下属于哪一种套路，3 天后再独立重做一次——效率比硬死磕高 5 倍！

</details>

---

## 阶段五：Linux 服务器基础

### 第 23 课：认识 Linux 与远程连接入门

**本课目标**：不怕服务器里的“黑框框”，学会用 SSH 远程登录并掌握最常用的 12 条命令。

#### 1. 为什么公司里的 MySQL 几乎都跑在 Linux 上？
* 稳定（可以连续开机几年不重启）、省钱（免费开源）、省资源（没有花哨桌面界面，算力全留给数据库）、安全性高。

#### 2. 怎么连上远程 Linux 服务器？（SSH）
* 工具：Windows 自带终端 / MobaXterm / FinalShell；Mac 和 Linux 桌面自带「终端」，直接敲 `ssh` 即可。
* 命令：
  ```bash
  ssh 用户名@服务器IP
  # 例如：ssh admin@10.0.0.88
  ```

#### 3. 必会 12 条生存命令（够应付 90% 日常）
| 命令 | 大白话作用 | 例子 |
| :--- | :--- | :--- |
| `pwd` | 我现在在哪个文件夹？ | `pwd` |
| `ls -la` | 看看当前文件夹有啥（含大小/权限） | `ls -la` |
| `cd 路径` | 走进某个文件夹（`cd ..` 返回上一层） | `cd /var/log` |
| `cat` / `less` | 查看文件内容（大文件用 `less`，按 `q` 退出） | `less error.log` |
| `tail -n 50 -f` | **实时盯着日志最后 50 行滚** | `tail -n 50 -f mysqld.log` |
| `grep` | 在文件里搜索关键词 | `grep -i "error" mysqld.log` |
| `mkdir` | 新建文件夹 | `mkdir backup` |
| `cp` / `mv` | 复制 / 移动（或重命名） | `cp a.sql b.sql` |
| `rm` | 删除（**慎用 `rm -rf`！没有回收站！**） | `rm old.sql` |
| `df -h` | 看硬盘还剩多少空间 | `df -h` |
| `free -h` | 看内存还剩多少 | `free -h` |
| `ps -ef \| grep` | 查某个程序是不是正在运行 | `ps -ef \| grep mysql` |

> **小练习 23**：线上同事说“磁盘快满了，去看看日志里有没有报错”，你会先敲哪两条命令？

<details>
<summary>点击查看参考答案</summary>

1）`df -h` 看磁盘空间使用率；
2）`grep -i "error" 日志文件名` 或 `tail -n 100 日志文件名` 查最新报错。

</details>

---

### 第 24 课：在 Linux 上管理 MySQL

**本课目标**：学会查 MySQL 运行状态、重启服务、找配置文件和错误日志，懂基础权限 `rwx`。

#### 1. 常用服务管理命令（`systemctl`）
```bash
# RHEL / Rocky / AlmaLinux / CentOS 服务名是 mysqld（Ubuntu / Debian 把 mysqld 换成 mysql！）
systemctl status mysqld    # 看 MySQL 活着没（绿色 active running 就是正常）
systemctl start mysqld     # 启动
systemctl restart mysqld   # 重启（修改配置后常用）
systemctl stop mysqld      # 停止（线上极度慎用！）
```

#### 2. 三个必知文件路径（排查问题第一站）
| 项目 | RHEL / Rocky / AlmaLinux / CentOS | Ubuntu / Debian |
| :--- | :--- | :--- |
| **主配置文件** | `/etc/my.cnf` | `/etc/mysql/mysql.conf.d/mysqld.cnf` |
| **数据目录** | `/var/lib/mysql/`（绝不手贱乱删！） | `/var/lib/mysql/`（绝不手贱乱删！） |
| **错误日志** | `/var/log/mysqld.log` | `/var/log/mysql/error.log` |

*(端口、内存、字符集、慢查询开关都在主配置文件里调；MySQL 启动失败时，错误日志里一定写了真正原因！)*

#### 3. 简单看懂 Linux 权限
执行 `ls -la` 时看到 `-rw-r-----`：
* `r` = 读（read，4）、`w` = 写（write，2）、`x` = 执行（execute，1）。
* 分为 3 组：**自己 / 同组人 / 其他人**。例如 `chmod 600 my.cnf` 表示只有文件主人能读写，别人一律不许偷看（适合放密码的文件）。

> **小练习 24**：你在 Linux 上改完 `/etc/my.cnf` 后发现 MySQL 启动失败了，第一步该去查什么？

<details>
<summary>点击查看参考答案</summary>

查看**错误日志**（如 `tail -n 50 /var/log/mysqld.log`），里面会精准告诉你哪一行配置写错了或哪个端口被占用了。

</details>

---

## 阶段六：MySQL 底层原理与提速调优

### 第 25 课：一条 SQL 在 MySQL 里经历了什么

**本课目标**：脑海里画出 MySQL 的完整内部架构图，分清 `InnoDB` 和 `MyISAM`。

#### 1. MySQL 内部流水线（两大层）
**Server 层（大脑，所有引擎共用）**：
1. **连接器**：检查你的账号、密码、权限，建立连接（连接太久没说话会自动断开）。
2. **解析器**：看懂你的 SQL 有没有语法错误（拼错了就报 `1064`），拆成一棵“语法树”。
3. **优化器**：**决定走哪条路线最省力**（比如用哪个索引、哪张表先连）。
4. **执行器**：先核对你有没有这张表的权限，然后指挥底下的“存储引擎”一行行拿数据。

*(小知识：MySQL 8.0 已经**移除了查询缓存**，因为表一有更新就整表缓存作废，反而拖慢性能。)*

**存储引擎层（仓库管理员，负责真正把数据存硬盘、读出来）**：
* 你可以按表选择不同的仓库管理员，但现代项目 99.9% 都用 **`InnoDB`**！

#### 2. 面试经典：`InnoDB` vs `MyISAM`
| 对比项 | `InnoDB`（MySQL 默认） | `MyISAM`（老古董） |
| :--- | :---: | :---: |
| **支持事务（ACID）** | ✅ 支持 | ❌ 不支持 |
| **锁粒度** | **行锁**（高并发强） | 表锁（一写全表卡住） |
| **崩溃恢复** | ✅ 有 Redo Log，安全 | ❌ 断电易损表 |
| **支持外键** | ✅ 支持 | ❌ 不支持 |
| **适用场景** | 几乎所有现代业务系统 | 只读归档极少场景 |

> **小练习 25**：执行一条 `SELECT`，检查你有没有“查询这张表的权限”和“选哪个索引更快”，分别是由哪个组件负责的？

<details>
<summary>点击查看参考答案</summary>

选索引更快由 **优化器** 负责；检查表级权限主要在 **执行器**（连接时先确认身份和全局/连接权限）执行前完成。

</details>

---

### 第 26 课：事务——怎么保证转账不会出错

**本课目标**：吃透 ACID、三种并发读异常和四种隔离级别，用白话在面试中讲明白。

#### 1. 什么是事务（Transaction）？
小明给小红转 100 块，包含两步：① 小明扣 100；② 小红加 100。
* 如果第 ① 步成功、第 ② 步突然断电失败，钱就凭空消失了！
* 把这两步包进一个 **事务** 里：**要么全部成功（提交 `COMMIT`），要么全部撤回当没发生（回滚 `ROLLBACK`）！**
```sql
START TRANSACTION;
UPDATE accounts SET balance = balance - 100 WHERE id = 1;
UPDATE accounts SET balance = balance + 100 WHERE id = 2;
COMMIT;     -- 都没错就正式生效
-- 出错了就执行：ROLLBACK;
```

#### 2. 事务的 4 大特性：ACID
* **A — 原子性（Atomicity）**：要么全做，要么全不做（靠 `Undo Log` 回滚）。
* **C — 一致性（Consistency）**：转账前后总金额不变，业务规则不被破坏（最终目的）。
* **I — 隔离性（Isolation）**：两个人同时操作，尽量互不干扰（靠**锁 + MVCC**）。
* **D — 持久性（Durability）**：一旦 `COMMIT` 成功，哪怕下一秒停电数据也不丢（靠 `Redo Log`）。

#### 3. 并发读的 3 种“乱套现象”
1. **脏读**：读到了别人**还没提交**、后来又回滚撤销的假数据。
2. **不可重复读**：同一个事务里两次查同一行，**数据内容变了**（因为别人刚提交了修改）。
3. **幻读**：同一个事务里两次按条件查范围，**莫名多出或少了几行**（像出现幻觉，因为别人刚插入/删除了数据）。

#### 4. 四种隔离级别（防干扰等级从低到高）
| 隔离级别 | 脏读 | 不可重复读 | 幻读 | 说明 |
| :--- | :---: | :---: | :---: | :--- |
| `READ UNCOMMITTED`（读未提交） | 可能 | 可能 | 可能 | 几乎不用 |
| `READ COMMITTED`（读已提交，简称 **RC**） | 防住 | 可能 | 可能 | Oracle/PostgreSQL 默认 |
| **`REPEATABLE READ`（可重复读，简称 RR）** | 防住 | 防住 | **基本防住** | **MySQL InnoDB 默认！** |
| `SERIALIZABLE`（串行化） | 防住 | 防住 | 防住 | 排队执行，太慢少用 |

> **小练习 26**：转账时如果没用事务，扣完款服务器断电了，违背了 ACID 里的哪一个特性？

<details>
<summary>点击查看参考答案</summary>

违背了 **A（原子性）**（也最终破坏了 **C 一致性**——总金额凭空少了）。

</details>

---

### 第 27 课：锁机制与 MVCC（多人抢数据怎么办）

**本课目标**：搞懂表锁/行锁/间隙锁/死锁、乐观锁悲观锁，以及 `InnoDB` 神器 **MVCC**。

#### 1. 常见的锁（排队规则）
* **按范围分**：
  * **表锁**：锁整张表（别人谁都动不了，并发差）。
  * **行锁**：只锁你正在改的那一行（`InnoDB` 靠索引实现行锁；**如果 `WHERE` 没走索引，会升级成锁整张表！**）。
* **按读写分**：
  * **共享锁（S 锁 / 读锁）**：大家一起看，但谁都不能改。
  * **排他锁（X 锁 / 写锁）**：我改的时候，别人既不能改也不能加锁读。
* **防幻读的特殊锁（RR 级别）**：
  * **间隙锁（Gap Lock）**：锁住两个记录**中间的空隙**，不让别人往缝里插新行！
  * **临键锁（Next-Key Lock）**：= 行锁 + 间隙锁（InnoDB 默认的行锁单位）。

#### 2. 乐观锁 vs 悲观锁（业务抢购高频！）
* **悲观锁**：总觉得有人会跟我抢，一上来直接加锁（如 `SELECT ... FOR UPDATE`）。
* **乐观锁**：先不加锁，改的时候带个“版本号”核对一下，没人动过才成功：
  ```sql
  UPDATE products
  SET stock = stock - 1, version = version + 1
  WHERE id = 10 AND stock > 0 AND version = 3;
  -- 看“影响行数”：如果是 1 说明抢到了；如果是 0 说明被人抢先改过了，重试即可！
  ```

#### 3. 什么是死锁？
事务 A 拿着 1 号锁等 2 号锁，事务 B 拿着 2 号锁等 1 号锁，**互相死等**。
* **MySQL 怎么办？** 会自动检测到死锁，**强行回滚代价小的那个事务**（报 `1213` 错误）。
* **怎么预防？** 所有代码尽量**按相同顺序访问表和行**、事务尽量短小、查死锁现场用 `SHOW ENGINE INNODB STATUS;`。

#### 4. MVCC（多版本并发控制）——不加锁也能读得又快又准！
你可以把 MVCC 想象成**“给数据库拍时间快照”**：
* 每行记录背后都藏着两个小字段：**最后改它的事务编号 `trx_id`** 和 **上一版本的地址 `roll_pointer`**。
* 历史旧版本顺着链条串在 **`Undo Log`** 里。
* 你开始查询时，MySQL 给你发一张 **`ReadView`（可见性清单）**，规定“哪些编号的改动你能看，哪些还不能看”。
* **结果**：普通的 `SELECT` **不用加锁**，直接读属于你那个时刻的“快照”，写的人也不耽误读的人，并发飞快！
  * **RC 和 RR 的区别**：RC **每次查询**都重新拍一张新 `ReadView`；RR 只在事务**第一次查询**时拍一张并一直沿用！

> **小练习 27**：在 RR 隔离级别下，事务 A 刚开始读了一次余额 100；事务 B 把余额改成了 50 并提交；事务 A 再做一次普通 `SELECT`，会看到 100 还是 50？

<details>
<summary>点击查看参考答案</summary>

会看到 **100**！因为 RR 模式下 MVCC 沿用的是事务 A 第一次查询时生成的 `ReadView` 快照，不受事务 B 后来提交的影响。

</details>

---

### 第 28 课：索引原理——查百万数据只需 0.01 秒

**本课目标**：用“字典目录”彻底看懂 **B+ 树**，掌握回表、覆盖索引、联合索引和最左前缀原则。

#### 1. 索引是什么？为什么选 B+ 树？
没有索引查数据 = **把一本书从第 1 页翻到最后一页（全表扫描）**。
加上索引 = **先查书前面的目录，直接翻到第 382 页**。

**为什么 InnoDB 用 B+ 树，而不用哈希表或普通二叉树？**
* **比普通二叉树**：更“矮胖”！一棵 **3 层 B+ 树**就能存下约 **两千万条数据**，最多读硬盘 3 次就能找到！
* **比哈希表**：B+ 树叶子节点按大小排好序，并且用**双向链表**连在一起，查范围（`BETWEEN`、`>`、`ORDER BY`）飞快！哈希表查范围就废了。
* **比 B 树**：非叶子节点不存完整行数据，只存索引键和指针，每页能塞下更多目录项，树更矮、扫范围更方便。

```text
第 1 层 (根节点/页)        [  10  |  50  |  90  ]
                          /      |      |      \
第 2 层 (目录页)      [1..9]  [10..49] [50..89] [90..]
                       |        |        |        |
第 3 层 (叶子页/双向链表) <-> [数据行1..9] <-> [数据行10..49] <-> [数据行50..89] <-> ...
```

#### 2. InnoDB 数据页（16KB）与「为什么别用 UUID 做主键？」🆕
* InnoDB 读写硬盘的基本单位叫**页（Page，默认 16KB）**，B+ 树的每个节点就是一页。
* **推荐用自增整数 `BIGINT` 做主键**：每次插新数据都是按顺序往**最后一页末尾追加**，紧凑、几乎不搬家，二级索引里存的主键值也只有 8 字节。
* **尽量别用随机字符串 UUID 做聚簇主键**：
  1. **页分裂**：UUID 是乱序的，新数据总往中间插；那一页塞满了就要强行拆成两页并搬动一半数据，写入变慢、硬盘产生大量碎片！
  2. **索引膨胀**：UUID 占 36 字节（比 `BIGINT` 大 4 倍多），而**每一个二级索引的叶子节点都要存一份主键**，内存和磁盘空间暴涨！
  *(需要全局不重复 ID 时，大厂通常用**按时间大致递增的雪花算法 Snowflake / ULID**，而不是纯随机 UUID。)*

#### 3. 聚簇索引 vs 二级索引 vs 回表
* **聚簇索引（主键索引）**：叶子节点里**直接装着整行完整数据**。
* **二级索引（普通/联合索引）**：叶子节点里只装着**索引列的值 + 对应的主键值**。
* **回表**：通过二级索引找到主键 `id` 后，**再跑回聚簇索引里捞一次整行数据**——多查一次树，稍微慢一点。
* **覆盖索引（提速神器！）**：如果你要查的列**全都在这个二级索引里已经有了**，直接返回，**不用回表！**（这就是为什么尽量少写 `SELECT *`！）

#### 4. 联合索引与「最左前缀原则」（面试必考！）
假如建了一个联合索引：`INDEX idx_abc (a, b, c)`。
它相当于电话本：**先按 `a` 排，同 `a` 再按 `b` 排，同 `b` 再按 `c` 排**。
* ✅ `WHERE a = 1` → **走索引**
* ✅ `WHERE a = 1 AND b = 2` → **走索引**
* ✅ `WHERE a = 1 AND b = 2 AND c = 3` → **走索引**
* ✅ `WHERE b = 2 AND a = 1` → **也走！**（优化器会帮你把顺序调成 `a, b`）
* ❌ `WHERE b = 2` → **不走索引**（跳过最左边的 `a`，电话本直接找“名叫小红的人”没法查）
* ⚠️ `WHERE a = 1 AND b > 5 AND c = 3` → `a`、`b` 走索引，范围后面的 **`c` 无法用索引定位**。
* **索引下推（ICP）**：MySQL 5.6+ 优化，在二级索引阶段就顺手先过滤掉不满足条件的 `c`，减少无意义的“回表”次数！

> **小练习 28**：给表建了联合索引 `(city, age)`，执行 `SELECT city, age FROM users WHERE city = '上海' AND age = 25;` 需要回表吗？

<details>
<summary>点击查看参考答案</summary>

**不需要回表！** 因为要查询的 `city` 和 `age` 都在这个联合索引里，直接走**覆盖索引**返回，速度极快。

</details>

---

### 第 29 课：SQL 体检与性能优化实战

**本课目标**：看懂 `EXPLAIN` 体检报告，抓出慢查询，牢记导致索引失效的 10 个经典踩坑点。

#### 1. 怎么给 SQL 做体检？加 `EXPLAIN`！
```sql
EXPLAIN SELECT id, pay_amount FROM orders WHERE user_id = 1;
-- MySQL 8.0.18+ 还可以用 EXPLAIN ANALYZE：会“真跑一遍”，输出每一步实际耗时和真实行数！（别在生产大表瞎跑！）
EXPLAIN ANALYZE SELECT id, pay_amount FROM orders WHERE user_id = 1;
```
重点盯住这 5 列就够应付 90% 面试和工作：
* **`type`**（访问速度，从最好到最差）：`system` > `const`（主键等值） > `eq_ref` > `ref`（普通索引等值） > `range`（范围） > `index`（全扫描索引树） > **`ALL`（全表扫描，看到它就要警惕！）**
* **`key`**：实际用到了哪个索引（`NULL` 说明没用索引！）。
* **`rows`**：估算大概扫了多少行（越少越好）。
* **`Extra`**：
  * `Using index`：🎉 走**覆盖索引**了，超快！
  * `Using index condition`：用了**索引下推**。
  * `Using filesort`：⚠️ 没法靠索引直接排好序，得额外排序。
  * `Using temporary`：⚠️ 建了临时表（常见于复杂分组/去重），需注意优化。

#### 2. 索引失效的 10 个经典大坑
1. 违反最左前缀原则（跳过联合索引最左列）。
2. **在索引列上做计算或套函数**：`WHERE YEAR(created_at) = 2026` ❌ → 改成 `created_at >= '2026-01-01' AND created_at < '2027-01-01'` ✅。
3. **`LIKE` 以 `%` 开头**：`LIKE '%奶茶'` ❌（`LIKE '奶茶%'` 可以走索引 ✅）。
4. **隐式类型转换**：手机号列是 `VARCHAR`，你却写 `WHERE phone = 13812345678`（不加引号）❌。
5. `OR` 连接了一个没有索引的列。
6. 使用 `!=` / `<>` / `NOT IN` 往往不走索引（视数据分布而定）。
7. 优化器觉得“要查表里一半以上数据，走全表扫描反而比回表快”。
8. 两表 `JOIN` 时关联列**字符集或编码不同**。
9. 范围查询（`>`/`<`）后面的联合索引列不能继续用于精确定位。
10. 对小表建一堆没用索引（反而拖慢 `INSERT`/`UPDATE`）。

#### 3. 两个大表高频优化套路
* **深分页优化**：`LIMIT 1000000, 10` 会扫 100 万零 10 行再扔掉前 100 万行！
  * **优化**：用“游标/上一页最大 ID”翻页：`WHERE id > 上一页最大id ORDER BY id LIMIT 10`，或者先查 ID 再回表 JOIN（延迟关联）。
* **`COUNT(*)` 优化**：InnoDB 精确统计大表总数很慢；如果是展示“大概多少条”，可用缓存计数或汇总表维护总数。

#### 4. 慢查询日志实战 & `my.cnf` 必知核心参数 🆕
**① 怎么抓出慢得像蜗牛的 SQL？（开启慢查询日志）**
```sql
-- 查看当前开关和阈值（默认 10 秒）
SHOW VARIABLES LIKE 'slow_query%';
SHOW VARIABLES LIKE 'long_query_time';

-- 临时开启（重启会失效；想永久生效就写进 /etc/my.cnf）
SET GLOBAL slow_query_log = ON;
SET GLOBAL long_query_time = 1;  -- 超过 1 秒的 SQL 就会被记下来（重开连接生效）
```
在 Linux 终端里用自带工具汇总排名前 10 的最慢 SQL：
```bash
mysqldumpslow -s t -t 10 /var/lib/mysql/slow.log
```

**② 面试常问的 4 个 `my.cnf` 核心参数**
| 参数名 | 大白话作用 | 常见经验设置 |
| :--- | :--- | :--- |
| **`innodb_buffer_pool_size`** | InnoDB 用来缓存热点数据和索引的“内存大仓库”（最重要！） | 专用数据库机器通常设为物理内存的 **60%～70%** |
| **`max_connections`** | 最多允许同时有多少人连着 MySQL | 视业务调整（如 `500`～`2000`），避免报错 `Too many connections` |
| **`innodb_flush_log_at_trx_commit`** | 每次提交事务，`Redo Log` 多积极刷进硬盘 | **`1`**（最安全，绝不丢数据） |
| **`sync_binlog`** | 每多少次提交，`Binlog` 强制刷进硬盘 | **`1`**（和上面合称保命 **“双 1”配置**！） |

> **小练习 29**：下面哪条 SQL 更可能走 `created_at` 上的索引？
> A) `WHERE DATE(created_at) = '2026-12-01'`
> B) `WHERE created_at >= '2026-12-01' AND created_at < '2026-12-02'`

<details>
<summary>点击查看参考答案</summary>

**B！** A 在索引列上套了函数 `DATE(...)`，会导致索引失效变成全表扫描。

</details>

---

### 第 30 课：三大日志——防断电丢数据的保险箱

**本课目标**：用大白话记住 `Undo Log`、`Redo Log`、`Binlog` 三本账本各自干嘛、怎么打配合。

#### 1. 三大日志一张表秒懂
| 日志名 | 归谁管 | 形象比喻 | 核心作用 |
| :--- | :--- | :--- | :--- |
| **`Undo Log`** | InnoDB | **后悔药 / 时光草稿** | ① 事务出错时**回滚撤回**；② 配合 **MVCC** 提供历史旧版本快照 |
| **`Redo Log`** | InnoDB | **防断电急救小黑本** | 改数据时先顺序飞快记一笔再写硬盘（WAL 预写日志）。就算突然断电，重启后照小黑本补写，**保证持久性（D）不丢数据！** |
| **`Binlog`** | Server 层 | **全量记账归档本** | 记录所有数据变更逻辑，用来 **① 主从复制同步**；**② 误删数据按时间点恢复（PITR）** |

#### 2. 什么是“两阶段提交”？（面试高分点）
为了防止 `Redo Log` 和 `Binlog` 内容对不上（比如主机恢复出来的数据和从机同步的不一致），InnoDB 写入时会分两步：
1. 写入 `Redo Log` 并标为 **`prepare`（准备好了）**；
2. 写入 `Binlog` 并刷盘；
3. 把 `Redo Log` 改为 **`commit`（正式完成）**。

*(原理：只要崩溃恢复时发现 Redo 处于 `prepare` 状态，就去查 Binlog 有没有完整写好——有就补提交，没有就回滚，永远保持两本账完全一致！)*

> **小练习 30**：老板不小心执行 `DELETE` 误删了半小时前的一批订单，想找回来，主要要靠哪本日志？

<details>
<summary>点击查看参考答案</summary>

**`Binlog`！**（结合最近的完整备份 + `Binlog` 按时间点重放，就能精准找回误删前那一秒的数据。）

</details>

---

## 阶段七：线上运维、安全红线、工单与大厂架构

### 第 31 课：账号权限与安全防黑

**本课目标**：绝不谁都给 `root` 权限，彻底懂黑客常用的 **SQL 注入** 怎么防。

#### 1. 最小权限原则（需要啥只给啥）
```sql
-- 创建一个“只读报表账号”，只能从指定网段连，只能 SELECT 查询 tea_mall 库
CREATE USER 'bi_reader'@'10.0.0.%' IDENTIFIED BY 'Strong#Pass2026!';
GRANT SELECT ON tea_mall.* TO 'bi_reader'@'10.0.0.%';

-- 撤销权限
REVOKE SELECT ON tea_mall.* FROM 'bi_reader'@'10.0.0.%';

-- 查看某账号有哪些权限
SHOW GRANTS FOR 'bi_reader'@'10.0.0.%';
```

#### 2. 什么是「SQL 注入」？（头号安全漏洞！）
假如程序偷懒把用户输入直接**拼**进 SQL 字符串：
```sql
-- 正常登录：SELECT * FROM users WHERE name = '小明' AND pwd = '123'
-- 黑客在用户名框里输入：' OR '1'='1' -- 
-- 拼出来变成：
SELECT * FROM users WHERE name = '' OR '1'='1' -- ' AND pwd = '随便填';
```
`'1'='1'` 永远成立，黑客不用密码就登进来了，甚至能删表、拖光数据！
* **终极防法**：**永远使用「参数化查询 / 预编译（PreparedStatement）」**（把用户输入当成“纯数据”传参，绝不当成 SQL 指令拼接！），并做好输入校验和最小权限。

#### 3. 敏感信息处理
* **用户密码**：绝对不能明文存数据库！要用专门的加盐哈希（如 `bcrypt` / `Argon2`）存。
* **手机号/身份证**：展示时脱敏（`138****5678`），必要时加密存储。

> **小练习 31**：运营同事只需要每天查一下报表，应该给他发 `root` 账号还是专门的 `SELECT` 只读账号？

<details>
<summary>点击查看参考答案</summary>

**只读账号（只有 `SELECT` 权限）**！遵循最小权限原则，就算他手滑误操作也绝不会删改到线上数据。

</details>

---

### 第 32 课：职场数据安全红线与线上工单流程 🆕

**本课目标**：入职不踩公司高压红线，熟悉大公司里“改表、发 SQL”的正规流程。

#### 1. 职场数据安全 5 条红线（踩了可能直接被开除/追责！）
1. **绝不**把公司真实用户手机号、身份证、账单截图发微信群或贴给外部 AI 工具！
2. **绝不**私自把线上敏感表全量导回个人电脑/U 盘。
3. **查线上大表必须加 `LIMIT` 和时间范围**，别在业务高峰期（如午饭点/双 11）跑大 `JOIN` 把数据库 CPU 打满！
4. **尽量查“只读从库 / 数据仓库”**，不要直接怼着支撑下单的主库跑慢报表。
5. **下班或离开工位记得锁屏**，不在代码里明文写死数据库密码上传到公开 GitHub。

#### 2. 正规公司的「SQL 工单流程」
大公司一般不让普通员工直接连着线上主库敲 `UPDATE`/`DELETE`/`ALTER`。通常走工单平台（如 Archery、Yearning 或自研系统）：
1. **提交工单**：写明变更 SQL + 影响行数估算 + 原因 + **回滚方案**（改错了怎么恢复原样）。
2. **自动语法与规范审核**：平台自动检查有没有忘写 `WHERE`、有没有缺索引。
3. **人工审核**：Leader 或 DBA 点头批准。
4. **低峰期执行与验证**：执行后抽查数据确认无误。

> **小练习 32**：如果你想在白天高峰期统计公司 5000 万行订单表里上个月的总销售额，直接连线上主库跑合适吗？该怎么办？

<details>
<summary>点击查看参考答案</summary>

**不合适！** 容易拖垮主库影响正常用户下单。应该连**只读从库或离线数据仓库**查询，并确保用上了时间范围条件和索引。

</details>

---

### 第 33 课：备份、恢复与线上“救命法则”

**本课目标**：学会逻辑备份 `mysqldump`、懂按时间点恢复（PITR），牢记线上改删数据四步保命法。

#### 1. 常见备份方式
* **逻辑备份（`mysqldump`）**：把数据库导成一个 `.sql` 文本文件，适合中小库（几十 GB 以内）：
  ```bash
  # 备份整个 tea_mall 库（--single-transaction 保证 InnoDB 不锁表一致备份）
  mysqldump -u root -p --single-transaction --routines tea_mall > backup_20261226.sql

  # 恢复回去
  mysql -u root -p tea_mall < backup_20261226.sql
  ```
* **物理备份（如 Percona XtraBackup）**：直接拷贝底层数据文件，适合几百 GB / TB 级大库，备份和恢复都飞快。
* **铁律**：**没演练过恢复的备份 = 没备份！** 线上必须定时把备份演练恢复到测试库验证，并做好异地多副本备份。

#### 2. 误删救命：PITR（按时间点恢复）
假如凌晨 2 点有完整备份，上午 10:15 有人误删了表：
1. 先把凌晨 2 点的**完整备份**恢复到临时库；
2. 找到 2 点到 10:15 的 `Binlog` 文件，用 `mysqlbinlog` 工具提取**截止到 10:14:59**（跳过那条误删操作）的变更记录重放；
3. 把恢复好的数据核对无误后导回正式库！

#### 3. 线上手动改/删数据「保命四步法」
1. **先 `SELECT`**：确认命中行数和内容。
2. **先备份**：把即将要改的这几行导出来留个底。
3. **开事务执行**：`START TRANSACTION;`，跑完 `UPDATE/DELETE` **立刻盯住返回的“影响行数”**！
4. **对得上才 `COMMIT`**，不对立刻 `ROLLBACK`！

#### 4. 线上突然卡死救急：`SHOW PROCESSLIST` + `KILL` 🆕
如果大家反馈“系统突然转圈打不开”，先看是不是某条慢 SQL 或未提交事务把数据库占住了：
```sql
SHOW FULL PROCESSLIST;  -- 看看当前所有连接都在跑什么 SQL（重点盯 Time 秒数很大、State 在 Waiting lock 的！）
KILL 12345;             -- 确认是“查大表卡死的只读报表”且无业务风险后，按 Id 掐掉救急！（慎杀大写入事务，回滚会很久）
```

> **小练习 33**：刚在事务里执行 `DELETE FROM users WHERE id = 10;`，结果提示 `Query OK, 5000 rows affected`，第一步你该干什么？

<details>
<summary>点击查看参考答案</summary>

立刻敲 **`ROLLBACK;`** 撤回！（绝不能关窗口也绝不能 `COMMIT`！）

</details>

---

### 第 34 课：主从复制、读写分离与高可用

**本课目标**：搞懂“一台扛不住了怎么办”，用白话讲清主从同步原理和延迟处理思路。

#### 1. 主从复制（Source-Replica，旧称 Master-Slave）
* 一台服务器（**主库 / 源库 Source**，老同事常叫 Master）专门扛**写操作**（增删改）；
* 多台服务器（**从库 / 副本库 Replica**，老同事常叫 Slave）专门扛**读操作**（查询、报表）——这就是 **读写分离**！
* **同步三步流程（面试必背！）**：
  1. 主库把变更写进自己的 **`Binlog`**；
  2. 从库的 **I/O 线程** 连过来把 Binlog 拉到本地存成 **`Relay Log`（中继日志）**；
  3. 从库的 **SQL 线程** 读 `Relay Log` 把这些操作重放一遍，数据就追上主库了！

```text
写入 → [主库 Source] → 写入 Binlog
                           ↓ (网络拉取)
                       [从库 Replica I/O 线程] → 写入 Relay Log（中继日志）
                                                      ↓ (顺序重放)
                                                  [从库 Replica SQL 线程] → 数据同步完成（供只读查询）
```

> **🚨 8.4+ 命令改名避坑（写旧词直接报语法错！）**：从 **MySQL 8.4** 起，含 `MASTER` / `SLAVE` 的旧命令已**彻底移除**！请认准新写法：
> * `SHOW MASTER STATUS` → **`SHOW BINARY LOG STATUS`**
> * `SHOW SLAVE STATUS` → **`SHOW REPLICA STATUS`**
> * `START SLAVE` / `STOP SLAVE` → **`START REPLICA`** / **`STOP REPLICA`**
> * `CHANGE MASTER TO` → **`CHANGE REPLICATION SOURCE TO`**

#### 2. 经典难题：“刚下单，立刻刷新却查不到？”（主从延迟）
从库同步总可能慢几十毫秒甚至几秒。常见 4 种解法：
1. **强一致读强制走主库**（如支付完立刻查订单状态）。
2. **写后短时间内读主库**（在缓存记一个 3 秒标记，3 秒内该用户读主库）。
3. **半同步复制**（主库提交前至少等一台从库收到 Binlog）。
4. 升级 **并行复制** + 避免大事务（一个事务改 100 万行会直接卡死从库同步）。

#### 3. 高可用（主机突然挂了不宕机）
* 通过 **MGR（MySQL Group Replication）**、云数据库 **主备自动切换** 或中间件配合心跳检测：主库真宕机时，自动把最同步的备库提拔成新主库顶上！
* **GTID 复制（面试进阶了解）🆕**：传统主从靠“Binlog 文件名 + 字节位置号”对接，主库挂了切新主很容易找错位置；**GTID（全局事务 ID）** 给每笔提交发一个全球唯一编号（`server_uuid:序号`），从库只要说“我缺哪些编号”，切换和扩容省心很多。

> **小练习 34**：主从复制中，负责把 `Relay Log` 里的改动真正执行到从库数据里的线程叫什么？

<details>
<summary>点击查看参考答案</summary>

**SQL 线程**（拉日志的是 **I/O 线程**，执行日志的是 **SQL 线程**）。

</details>

---

### 第 35 课：分库分表与好搭档选型

**本课目标**：建立大厂架构视野，知道数据多到千万/上亿怎么拆，以及什么时候该请 MySQL 的“外援”。

#### 1. 什么时候考虑拆分？
单表行数达到 **千万级**、且加索引/归档历史冷数据后依然慢，才考虑分库分表（别过早折腾！）。
* **垂直拆分**：把宽表按冷热列拆开（如用户基本信息 vs 个人长简介），或按业务拆库（用户库、订单库、商品库）。
* **水平拆分**：同一张超级大表按规则切到多张表/多个库里，比如按 **`user_id % 4`** 把订单分散存进 4 张表。
* **拆分难点**：跨表 JOIN 变难、分页/排序难、需要**分布式全局唯一 ID**（如**雪花算法 Snowflake**，不再靠单机 `AUTO_INCREMENT`）。

#### 2. MySQL 的 3 位黄金搭档（术业有专攻）
| 需求场景 | 请谁来搭档？ | 一句话解释 |
| :--- | :--- | :--- |
| 扛超高并发热点读（秒杀/Token/排行榜） | **Redis** | 存在内存里，读写快到起飞的“临时缓存” |
| 复杂关键词搜索（像淘宝搜商品、高亮分词） | **Elasticsearch** | 专为全文搜索打造的“超级搜索引擎” |
| 几十亿条历史数据的复杂统计报表 | **ClickHouse / Doris / 数仓** | 按列存储的“分析型大怪兽”，不跟线上业务抢资源 |

> **小练习 35**：电商网站想做“按商品标题和描述做中文分词模糊搜索（毫秒级响应）”，用 MySQL 的 `LIKE '%词%'` 好还是引入哪个搭档更好？

<details>
<summary>点击查看参考答案</summary>

引入 **Elasticsearch**（专门做全文倒排索引搜索），MySQL 只负责稳稳存交易核心数据。

</details>

---

## 阶段八：求职冲刺与“上岗配套课”

### 第 36 课：选定你的求职路线全景图

**本课目标**：清醒定位——单靠 MySQL 不够直接拿 Offer，选定 1 条最适合你的主线去深挖！

| 求职方向 | 每天上班干什么？ | MySQL 要练到多深？ | 还要另外系统学什么？ | 零基础友好度 |
| :--- | :--- | :--- | :--- | :---: |
| **数据分析 / BI / 运营分析** | 取数、做看板、分析涨跌原因、给业务建议 | **第 1～22 课练到极熟** + 第 28～29 课了解 | Excel 透视表、Tableau/Power BI、指标体系、基础统计、Python（Pandas） | ⭐⭐ 最推荐切入 |
| **软件测试工程师** | 测新功能找 Bug、写用例、核对数据一致性 | **第 1～16、20 课** + 第 26 课事务基础 | 测试理论、用例设计、接口测试（Postman/Pytest）、抓包、Linux 基础 | ⭐⭐ 非常友好 |
| **后端开发工程师** | 写网站/App 的后台接口和业务逻辑 | **全部核心课都要吃透** | Java/Python/Go 任选一门、Web 框架、ORM、Redis、Git、Linux 部署 | ⭐⭐⭐⭐ 周期较长 |
| **DBA / 数据库运维** | 守护几百台数据库不挂、调优、容灾演练 | **全 42 课深入吃透** | Linux 深度运维、Shell/Python、监控告警、网络与存储、云数据库 | ⭐⭐⭐⭐⭐ 门槛最高 |

---

### 第 37 课：【加餐 A】数据分析与 BI 衔接

**核心衔接清单**：
1. **标准工作流**：MySQL 取清洗好的数据 → 导进 **Excel / Power BI / Tableau** 做图表看板 → 结合业务讲“**为什么跌了、接下来该怎么办**”。
2. **必懂指标思维**：北极星指标、AARRR（拉新-激活-留存-变现-推荐）、同比 vs 环比、漏斗分析、用户分层（RFM）。
3. **Python 衔接（Pandas）**：在 Python 里用 `pymysql` / `sqlalchemy` + `pandas.read_sql()` 一行把查询结果读成 DataFrame 做进一步统计与画图。
4. **必须另外补的功课**：描述性统计（均值/中位数/分位数防止被极端值带偏）、假设检验基础、至少 2 份图文并茂的完整分析报告作品。

---

### 第 38 课：【加餐 B】软件测试数据库实战

**核心衔接清单**：
1. **验证数据一致性**：你在页面上点了“提交订单”，**必须查库确认**金额、状态、库存扣减、创建时间全都准确落库了（防止前端假成功！）。
2. **构造边界测试数据**：用 SQL 快速插一批边界数据（金额为 0、超长昵称、已过期优惠券、退款中状态），测系统会不会崩。
3. **清理测试脏数据**：测完记得按测试账号标记清理，别污染别人测试环境。
4. **必须另外补的功课**：等价类/边界值用例设计、Bug 生命周期（Jira/禅道）、Postman/JMeter 接口与简单压测、抓包工具（Charles/Fiddler）。

---

### 第 39 课：【加餐 C】后端开发数据库衔接

**核心衔接清单**：
1. **ORM 框架**（如 Java 的 MyBatis-Plus、Python 的 SQLAlchemy/Django ORM）：把表映射成代码里的对象，省去大量手写重复 SQL，但**底层依然是 SQL**！
2. **数据库连接池**（如 HikariCP）：每次连数据库都现握手太慢，连接池提前备好一群连接重复借用，大大提速。
3. **后端最常踩的 3 个数据库坑**：
   * **`N + 1` 查询问题**：在 `for` 循环里反复查数据库 1000 次（应改成一次 `IN` 或 `JOIN` 批量查！）。
   * **大事务里夹杂网络请求**：事务开着的时候去调第三方支付/发短信，直接把连接和锁占死。
   * **忘加索引 / 分页太深**：测试库几百行飞快，上线几百万行直接超时崩溃。

---

### 第 40 课：【加餐 D】数据库运维（DBA）进阶视野

**核心衔接清单**：
1. **自动化脚本**：用 Shell / Python 定时巡检磁盘、慢查询、备份有效性，异常立刻发告警。
2. **监控告警体系**：学会看 **Prometheus + Grafana** 监控大盘：QPS/TPS、连接数、CPU/IO、锁等待、主从延迟秒数。
3. **拥抱云数据库**：现在很多公司直接买 **阿里云 RDS / PolarDB、腾讯云 CynosDB、AWS RDS**，重点变成容量规划、参数调优、跨区容灾和成本控制。

---

### 第 41 课：看懂招聘 JD、避坑与作品集打造 🆕

**本课目标**：像HR一样读懂招聘要求，绕开骗子培训和低质坑，准备好能让人眼前一亮的作品集。

#### 1. 怎么拆解招聘启事（JD）？
* 把目标岗位的 **10～15 份真实 JD** 复制下来，统计出现频率最高的 5 个技能词——**它们就是你未来 1 个月的最高优先级！**
* 别被“熟练/精通”吓退：JD 往往写的是理想满分版，只要匹配 **60%～70%** 核心要求就能大胆投递。

#### 2. 零基础找工作避坑提醒
* 警惕“**招学徒/带薪培训/转正高薪**”实则让你签贷款分期买课的机构！
* 外包岗不是绝对不能去，但要问清薪资结构、社保基数、能否接触真实业务、有没有成长空间。
* 拒绝“口头画饼”，入职前看清合同主体、试用期薪资和加班制度。

#### 3. 没有工作经验，怎么做出“能拿得出手的作品集”？
在 GitHub / Gitee / 语雀 / 个人博客里放 **2 个完整项目**：
1. **写清楚背景与业务目标**（如：模拟奶茶外卖平台经营分析）。
2. **放上完整的 ER 表关系图 + 建表 SQL + 20 个业务指标 SQL**。
3. **加上可视化的结论图表**（截图展示营收趋势、复购率、Top 商品）和**优化前后对比**（如用 `EXPLAIN` 展示加索引后从 `ALL` 扫 10 万行降到 `ref` 扫 20 行）。

---

### 第 42 课：简历包装、面试流程与高频 35 题速览

**本课目标**：用人话稳稳回答面试官最爱问的问题，把自己的努力最大化转化成 Offer。

#### 1. 简历里写 MySQL 的正确姿势（用 STAR 法则，别只写“熟悉 MySQL”！）
* ❌ 普通写法：熟悉 MySQL 增删改查、索引、事务。
* ✅ 亮眼写法：
  > *基于 MySQL 8.4 LTS 独立设计奶茶外卖分析库（5 张核心表、5 万级模拟订单），编写 CTE 与窗口函数完成 GMV、次日/7日留存、复购率及连续登录等 20 项业务指标分析；通过 `EXPLAIN` 定位慢查询并优化联合索引与深分页写法，将全表扫描查询耗时显著降低。*

#### 2. 现场手写 SQL 面试的 4 步稳健流程
1. **先确认口径**（去重吗？剔除空值/取消单吗？并列怎么排名？）。
2. **先用 `WITH` 拆步骤**（先写出中间层，思路清晰不易错）。
3. **检查 3 个易错点**：关联条件漏没漏、分母是不是 `0`、空值 `NULL` 怎么处理。
4. **用脑子代 2 行测试数据走一遍**，口述给面试官听。

#### 3. 面试高频 35 题核心要点速查（背理解，别死背字）
1. **MySQL 5.7 / 8.0 / 8.4 / 9.7 LTS 主要区别？** → 5.7 无窗口函数/CTE；8.0 已于 2026 年 4 月 EOL；8.4 默认禁用 `mysql_native_password` 并移除 `MASTER`/`SLAVE` 旧命令；**9.7 LTS** 彻底移除旧认证，社区版加入超图优化器、原生 `VECTOR`、JSON 对偶视图和 JS 存储程序（后续创新版改日历号 `26.x`）。
2. **`utf8` 和 `utf8mb4` 区别？** → 前者最多 3 字节存不了 emoji，后者 4 字节满血版。
3. **`CHAR` 和 `VARCHAR` 区别？** → 定长补空格 vs 变长省空间。
4. **`DECIMAL` 和 `FLOAT` 区别？** → 存钱必须 `DECIMAL`，浮点数有精度误差。
5. **`DELETE`、`TRUNCATE`、`DROP` 区别？** → 行删可回滚 vs 清空重置ID vs 连表结构删除。
6. **SQL 编写与执行顺序？** → 先 `FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT`。
7. **`WHERE` 和 `HAVING` 区别？** → 分组前筛行 vs 分组后筛汇总组。
8. **`UNION` 和 `UNION ALL` 区别？** → 去重（慢） vs 不去重（快）。
9. **`LEFT JOIN` 条件放 `ON` 和 `WHERE` 区别？** → `ON` 保留左表全部行；`WHERE` 可能筛掉左表变成内连接。
10. **`NOT IN` 为什么踩坑？** → 子查询含 `NULL` 时整个结果为空。
11. **`ROW_NUMBER` / `RANK` / `DENSE_RANK`？** → `1,2,3,4` vs `1,2,2,4` vs `1,2,2,3`。
12. **为什么少用物理外键和存储过程？** → 影响并发性能、难扩缩容、逻辑分散难排查与版本管理。
13. **三范式与反范式？** → 减少冗余避免更新异常；为性能/历史快照（如成交单价）适度冗余。
14. **一条 SQL 执行流程？** → 连接器 → 解析器 → 优化器 → 执行器 → 存储引擎。
15. **`InnoDB` 和 `MyISAM` 区别？** → 事务、行锁、外键、崩溃恢复。
16. **ACID 分别是什么？** → 原子性、一致性、隔离性、持久性。
17. **三种并发读异常？** → 脏读、不可重复读、幻读。
18. **默认隔离级别是什么？** → `REPEATABLE READ`（RR 可重复读）。
19. **MVCC 怎么实现？** → 隐藏版本列 + `Undo Log` 版本链 + `ReadView` 可见性规则。
20. **RC 和 RR 在 MVCC 上区别？** → 每次查重新生成 `ReadView` vs 事务首次查生成并复用。
21. **什么是间隙锁和临键锁？** → 锁住记录间隙防止插入幻影行；临键锁 = 行锁 + 间隙锁。
22. **乐观锁和悲观锁？** → 先加锁防冲突 vs 靠版本号核对冲突。
23. **死锁怎么产生和排查？** → 互相等锁；MySQL 自动回滚其一，统一加锁顺序预防。
24. **为什么索引选 B+ 树？** → 层数矮（3层存千万）、非叶子只存键、叶子双向链表范围查快。
25. **什么是回表和覆盖索引？** → 二级索引拿主键再查聚簇索引叫回表；查询列全在索引里免回表叫覆盖。
26. **最左前缀原则？** → 联合索引 `(a,b,c)` 必须从最左列 `a` 开始连续匹配。
27. **索引失效常见场景？** → 套函数/计算、前导 `%`、隐式类型转换、跳最左列、范围后失效等。
28. **`EXPLAIN` 重点看哪些列？** → `type`、`key`、`rows`、`Extra`（警惕 `ALL`、`filesort`、`temporary`）。
29. **三大日志的作用？** → `Undo`（回滚+MVCC）、`Redo`（防断电持久）、`Binlog`（复制+恢复），两阶段提交保一致。
30. **主从复制原理与延迟解法？** → Binlog → I/O 线程拉到 Relay Log → SQL 线程重放；强一致走主库、半同步、并行复制、避免大事务。
31. **为什么推荐自增 ID、别用 UUID 做主键？** → UUID 无序会引起 16KB 数据页频繁**页分裂**、写入变慢且碎片多；占 36 字节还会让所有二级索引膨胀。
32. **`my.cnf` 保命“双 1”配置是什么？** → `innodb_flush_log_at_trx_commit = 1` + `sync_binlog = 1`，每次提交都刷盘防止崩溃丢数据。
33. **线上千万级大表怎么改结构（加列/加索引）？** → 直接 `ALTER` 可能锁表，用 Online DDL 或无锁改表工具 **`gh-ost` / `pt-osc`**（建影子表拷贝追平后秒切）。
34. **报表里某天没订单怎么也显示 `0`？** → 用 **`WITH RECURSIVE` 递归 CTE** 生成连续日期表，再 `LEFT JOIN` 订单表配合 `IFNULL(..., 0)`。
35. **MySQL 和 PostgreSQL 有什么区别？** → 都是开源关系型库；MySQL 生态大、上手简单；PG 遵循标准更严、复杂查询与 JSON/地理扩展更强，85% SQL 写法通用。

---

## 附录 A：零基础小白“防晕词典”（30+ 核心术语）

| 术语 | 大白话一句话解释 |
| :--- | :--- |
| **数据库（Database）** | 装很多张表格的“文件柜” |
| **MySQL / DBMS** | 专门帮你管理文件柜的“档案管理员软件” |
| **服务端 / 客户端** | 后台干活的“后厨” / 你面前操作发指令的“点餐屏” |
| **表 / 行 / 列** | Excel 的工作表 / 横着一条记录 / 竖着一个字段 |
| **主键（Primary Key）** | 唯一识别每条记录的“身份证号”，不空不重 |
| **SQL** | 跟数据库对话的指令语言，很像简单英文 |
| **CRUD** | 增（Create）、查（Read）、改（Update）、删（Delete）的简称 |
| **`localhost` / `127.0.0.1`** | 都指“你自己眼前这台电脑” |
| **端口号（3306）** | 区分同一台电脑里不同软件的“房间号” |
| **环境变量 PATH** | 电脑快捷找程序的“通讯录” |
| **`utf8mb4`** | MySQL 里支持中文和表情符号的“满血版编码字典” |
| **Collation（排序规则）** | 决定字符怎么排序、要不要区分大小写（`ci` 不区分，`bin` 区分） |
| **逻辑删除** | 不真删数据，只把标记列从 `0` 改成 `1`（装作删了） |
| **ER 图** | 展示多张表之间怎么连线关联的“关系图” |
| **笛卡尔积** | 忘写连接条件导致两张表行数“相乘爆炸” |
| **CTE（`WITH ... AS`）** | 给复杂查询的中间步骤起临时名字，像写草稿一样清楚 |
| **窗口函数** | 保留每一行明细的同时做组内排名、累加或对比上下行 |
| **GMV** | 商品交易总额（具体口径要确认含不含退款和优惠） |
| **复购率 / 留存率** | 买过又来买的比例 / 注册后某天又回来活跃的比例 |
| **Git** | 给 SQL 和代码做历史版本存档的“时光机” |
| **Linux / SSH** | 服务器上常用的无鼠标系统 / 远程安全连上它的工具 |
| **InnoDB** | MySQL 默认的靠谱存储引擎，支持事务和行锁 |
| **事务 / ACID** | 打包一起成功或一起撤回的操作组 / 衡量它安不安全的 4 个标准 |
| **MVCC** | 靠历史版本快照做到“不加锁也能读得又快又准” |
| **B+ 树** | 像多层字典目录一样的有序结构，找数据飞快 |
| **回表 / 覆盖索引** | 二级索引查完再回主表捞一次 / 索引里全有不用回表 |
| **`EXPLAIN`** | 放在 SQL 前面的“体检命令”，看它慢在哪里 |
| **SQL 注入** | 黑客往输入框塞恶意 SQL 骗数据库的攻击 |
| **PITR** | 靠完整备份 + Binlog 把误删数据精准找回到某秒钟 |
| **主从复制** | 一台写、多台同步跟着读，分担压力并防单机宕机 |
| **分库分表** | 数据多到一张表扛不住时，拆成多张表/多个库存放 |
| **ORM** | 代码里自动把对象翻译成 SQL 的便利工具 |
| **Redis** | 放内存里、读写超快的“临时小缓存” |
| **`ALTER TABLE`** | 给已经建好的表加列、改列类型、加删索引的命令 |
| **Online DDL / `gh-ost`** | 不卡死线上业务，悄悄给大表改结构的工具与机制 |
| **页分裂** | 16KB 数据页塞满后往中间插新数据，被迫拆成两页搬家（UUID 主键常见坑） |
| **双 1 配置** | 让 Redo Log 和 Binlog 每次提交都落盘的安全设置 |
| **递归 CTE** | 能自己反复生成下一行（连续日期补零、上下级树）的查询 |
| **`NULLIF(a, b)`** | 如果 `a` 等于 `b` 就返回 `NULL`，最常用来防止除以 0 报错 |
| **`GROUP_CONCAT`** | 把分组里的多行文字用逗号拼成“一格” |
| **PostgreSQL（PG）** | 功能很强的另一款主流开源关系型数据库，写法与 MySQL 大体通用 |
| **`EXPLAIN ANALYZE`** | MySQL 8.0.18+ 真跑一遍 SQL，返回每一步的实际耗时和真实扫描行数 |
| **GTID** | 全局事务 ID，给每个提交发唯一编号，让主从切换和同步更省心 |
| **`SHOW PROCESSLIST` / `KILL`** | 查看正在跑的 SQL 并掐掉卡死慢查询的线上急救命令 |
| **UTC / 时区偏移** | 世界标准时间（比北京时间慢 8 小时），跨时区查日报要防错位 |
| **LTS / 日历版本号** | 长期支持稳定版（如 8.4/9.7）；创新版用 `年.月.补丁`（如 `26.10`） |
| **`Source` / `Replica`** | MySQL 8.4+ 对主从复制的新官方术语（替代已移除的 `MASTER`/`SLAVE` 命令） |
| **`VECTOR`（向量类型）** | MySQL 9.7 LTS 原生支持 AI 向量存储与相似度计算的数据类型 |
| **Hypergraph Optimizer** | 超图优化器，9.7 社区版新增，优化复杂多表查询连接计划更强 |

---

## 附录 B：一页纸 SQL 速查表（Cheat Sheet）

```sql
-- 1. 库和表
SHOW DATABASES;
USE 库名;
SHOW TABLES;
DESC 表名;
SHOW CREATE TABLE 表名;

-- 2. 增删改
INSERT INTO 表 (列1, 列2) VALUES (值1, 值2), (值3, 值4);
UPDATE 表 SET 列1 = 新值 WHERE 条件;      -- 记得写 WHERE！
DELETE FROM 表 WHERE 条件;                -- 记得写 WHERE！

-- 3. 完整查询骨架（记住编写顺序）
SELECT DISTINCT 列1, 聚合函数(列2) AS 别名
FROM 左表 a
LEFT JOIN 右表 b ON a.id = b.a_id
WHERE 原始行筛选条件
GROUP BY 列1
HAVING 汇总结果筛选条件
ORDER BY 列1 DESC
LIMIT 条数 OFFSET 跳过条数;

-- 4. 常用窗口函数
ROW_NUMBER() OVER (PARTITION BY 分组列 ORDER BY 排序列 DESC)
DENSE_RANK() OVER (PARTITION BY 分组列 ORDER BY 排序列 DESC)
SUM(数值列)  OVER (PARTITION BY 分组列 ORDER BY 排序列)
LAG(列, 1, 0)  OVER (ORDER BY 排序列)     -- 上一行
LEAD(列, 1, 0) OVER (ORDER BY 排序列)     -- 下一行

-- 5. 实用补丁
ALTER TABLE 表 ADD COLUMN 新列 VARCHAR(50) NOT NULL DEFAULT '';
INSERT INTO 表 (k, v) VALUES (1, 10) AS n ON DUPLICATE KEY UPDATE v = v + n.v;
UPDATE a JOIN b ON a.id = b.a_id SET a.val = b.val;
SELECT NULLIF(分母, 0);                  -- 防除零
SELECT GROUP_CONCAT(name SEPARATOR ', ') FROM drinks GROUP BY category;

-- 6. 性能、复制与排查（8.4+ 新术语）
EXPLAIN SELECT ...;
EXPLAIN ANALYZE SELECT ...;   -- 8.0.18+ 实际执行耗时
SHOW VARIABLES LIKE 'slow_query%';
SHOW FULL PROCESSLIST;        -- 看当前有哪些正在跑的 SQL
KILL 连接ID;                  -- 掐掉卡死的慢查询（慎杀大写入！）
SHOW BINARY LOG STATUS;       -- 替代旧 SHOW MASTER STATUS
SHOW REPLICA STATUS;          -- 替代旧 SHOW SLAVE STATUS
SHOW ENGINE INNODB STATUS;    -- 看最近死锁详情
```

---

## 附录 C：学习时间规划参考（每天 1.5～2 小时）

| 阶段 | 建议周期 | 达成标志 |
| :--- | :---: | :--- |
| 阶段一～二（第 1～9 课） | 2～3 周 | 环境搭好，单表增删改查和分组统计完全顺手 |
| 阶段三～四（第 10～22 课） | 4～6 周 | 能独立完成业务建模、20 道高频 SQL、看懂常见报错并刷完 SQL 50 题 |
| 阶段五～七（第 23～35 课） | 5～7 周 | 懂 Linux 基础、底层原理、优化、安全、备份与大厂架构 |
| 阶段八（第 36～42 课 + 主方向深挖） | 视目标岗位 2～6 个月 | 补齐目标岗位主技能、做好作品集、开始投递面试 |

---

## 附录 D：5 万行自动造数脚本 & `EXPLAIN` 性能对比实验 🆕

> **为什么要做这个实验？** 第 18 课的 `tea_mall` 只有 7 笔订单，数据太少时加不加索引几乎没区别。用下面这段造数脚本（兼容 **MySQL 8.4 / 9.7 LTS** 及 8.0），无需修改任何配置，**2 秒钟就能自动生成 50,000 笔模拟订单**，让你亲眼看到索引的威力！

```sql
USE tea_mall;

-- 1. 创建一张用来做性能实验的大表（先不给 user_id 建索引）
CREATE TABLE orders_big (
  id          BIGINT        PRIMARY KEY AUTO_INCREMENT,
  user_id     BIGINT        NOT NULL,
  pay_amount  DECIMAL(10,2) NOT NULL,
  status      TINYINT       NOT NULL,
  created_at  DATETIME      NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='5万行性能实验表';

-- 2. 用“10行递归CTE × 交叉连接”秒造 50,000 行（不会触发默认 1000 层递归上限！）
INSERT INTO orders_big (user_id, pay_amount, status, created_at)
WITH RECURSIVE d AS (
  SELECT 0 AS n
  UNION ALL
  SELECT n + 1 FROM d WHERE n < 9
),
seq AS (
  SELECT a.n + b.n * 10 + c.n * 100 + e.n * 1000 + f.n * 10000 AS num
  FROM d a
  CROSS JOIN d b
  CROSS JOIN d c
  CROSS JOIN d e
  CROSS JOIN (SELECT n FROM d WHERE n < 5) f  -- 想造 10 万行就把 5 改成 10！
)
SELECT
  (num % 5000) + 1                                    AS user_id,
  ROUND(8 + (num % 30) * 1.5, 2)                      AS pay_amount,
  CASE WHEN num % 20 = 0 THEN 2 ELSE 1 END            AS status,
  DATE_ADD('2026-01-01 00:00:00', INTERVAL (num * 10) MINUTE) AS created_at
FROM seq;

-- 确认数量（应该返回 50000）
SELECT COUNT(*) FROM orders_big;
```

**动手做一次 `EXPLAIN` 对比实验**：
```sql
-- ① 加索引前体检：重点看 type（通常是 ALL）和 rows（约 50000 行！）
EXPLAIN SELECT id, pay_amount FROM orders_big WHERE user_id = 888;

-- ② 加上联合索引（覆盖 user_id 和 pay_amount）
ALTER TABLE orders_big ADD INDEX idx_user_pay (user_id, pay_amount);

-- ③ 加索引后再体检：重点看 type（变成 ref）、rows（降到约 10 行）和 Extra（Using index 覆盖索引！）
EXPLAIN SELECT id, pay_amount FROM orders_big WHERE user_id = 888;
```

> **把实验截图放进作品集！** 面试时你能说出“我亲手造了 5 万行数据跑 `EXPLAIN`，看着它从 `type=ALL, rows≈50000` 变成 `type=ref, rows≈10, Using index`”，说服力直接拉满！

---

## 附录 E：10 道脱离答案的验收盲测题（基于 `tea_mall`） 🆕

> **规则**：先别翻回第 19 课！打开 DBeaver 切到 `tea_mall` 库（第 18 课建的 5 张表），**独立写 SQL**。下面只给你**预期结果数字**——全部对上，你的 SQL 基本功就算正式出师啦！
> *(统一口径：除非题目另说，有效订单 = `status = 1` 且剔除测试用户 `is_test = 0`。)*

| 题号 | 业务需求（不看提示独立写） | 预期结果（核对用） |
| :---: | :--- | :--- |
| **1** | 查出有效订单总数、下单人数、实付总营收、客单价（保留 2 位小数） | `5` 单 / `3` 人 / `101.00` 元 / `20.20` 元 |
| **2** | 按城市统计**正常用户人数**与**有效总营收**（没消费的城市也要显示 `0`） | 上海：`2` 人、`71.00`；北京：`1` 人、`22.00`；广州：`1` 人、`8.00` |
| **3** | 找出**从未下过有效订单**的正常用户昵称 | `大壮` |
| **4** | 统计每款饮品的有效销量杯数和销售额，按销量降序、销售额降序排 | 杨枝甘露 `2` 杯(`44.00`)、珍珠奶茶 `2` 杯(`30.00`)、生椰拿铁 `1` 杯(`19.00`)、柠檬水 `1` 杯(`8.00`) |
| **5** | 算出复购率（下过 `≥2` 笔有效订单的人数 ÷ 总下单人数，百分比 2 位小数） | `1 / 3` → **`33.33%`** |
| **6** | 列出 **`2026-12-01` 到 `2026-12-05` 每一天**的有效营收（没单那天补 `0`！） | `12-01: 59.00`、`12-02: 0.00`、`12-03: 19.00`、`12-04: 8.00`、`12-05: 15.00` |
| **7** | 算出退款率（在 `status IN (1, 2)` 的正常用户订单里，退款单占比） | `1 / 6` → **`16.67%`** |
| **8** | 计算正常用户的**次日留存率**与**7 日留存率** | 总人数 `4`；次日 `2` 人（**`50.00%`**）；7 日 `1` 人（**`25.00%`**） |
| **9** | 查出 `101` 号订单买了哪几款饮品，把名字用 ` / ` 拼成**同一格**展示 | `珍珠奶茶 / 杨枝甘露` |
| **10** | 找出**连续登录 ≥ 3 天**的用户、开始日期、结束日期和连续天数 | `user_id=1（阿明）`，`2026-12-01` ~ `2026-12-03`，共 **`3`** 天 |

> **验收自检**：如果 10 道题里你能**不查答案独立写对 8 道以上**，说明你已经具备应对绝大多数初中级 SQL 笔试和日常查数工作的硬实力！卡住的题随时发给我，我帮你逐行讲透。

---

## 附录 F：30 天入门打卡计划 & 后续主技能路线（封版指南） 🆕

> **🎉 恭喜！到这里，这本 MySQL 教程已经正式封版！** 不用再囤更多 MySQL 资料了——照着下面这张 **30 天行动表** 每天打卡 1.5 小时，先跑通、再进阶！

### 1. 30 天 MySQL 上手打卡表
| 周期 | 对应课次 | 每天的具体行动 & 过关标准 |
| :---: | :---: | :--- |
| **第 1～4 天** | 第 1～4 课 | 装好 MySQL + DBeaver（或先用 DB Fiddle），亲手建出 `milktea_shop` 和 `drinks` 表，练一次 `ALTER TABLE` |
| **第 5～9 天** | 第 5～9 课 | 练熟增删改查、排序分页、分组统计、`CASE WHEN`、`NULLIF`、`GROUP_CONCAT`，做完每课小练习 |
| **第 10～14 天** | 第 10～16 课 | 吃透 `JOIN`、`WITH ... AS`、窗口函数、递归 CTE 补零、删重、JSON 与 CSV 导入导出 |
| **第 15～20 天** | 第 17～22 课 | 搭建 `tea_mall` 库，敲通 **20 道高频实战 SQL**，看懂 10 大报错码，把脚本传进 Git |
| **第 21～23 天** | **附录 E** | 不看答案完成 **10 道验收盲测题**，至少对上 8 道预期结果数字！ |
| **第 24～27 天** | 第 23～30 课 + **附录 D** | 记熟 12 条 Linux 命令；跑 **5 万行造数 + `EXPLAIN` 加速实验**并截图；吃透事务/MVCC/B+ 树/三大日志 |
| **第 28～30 天** | 第 31～35 + 42 课 | 记牢安全红线、工单与主从原理，用自己的话脱稿讲通 **35 道高频面试题** 的核心要点 |

*(接下来再花 2～3 周刷完 LeetCode《SQL 50 题》或牛客 SQL 题库，你的 MySQL 实战就非常扎实了！)*

### 2. 封版后去学什么？（简版一览，详见下方附录 G）
* **数据分析 / BI 方向**：Excel → Power BI / Tableau → 指标与统计 → Python（Pandas）→ 报告作品集。
* **软件测试方向**：测试理论与用例 → Bug 管理 → Postman / Pytest 接口测试 → 抓包 → 自动化入门。
* **后端开发方向**：Java / Python / Go → Web 框架 → ORM 与连接池 → Redis → Docker / Linux 部署。
* **DBA / 数据库运维方向**：Linux 深度运维与脚本 → 监控告警 → 网络与磁盘 IO 调优 → 云数据库灾备。

---

## 附录 G：四大求职方向「主技能」零基础完整学习路线（12～24 周） 🆕

> **怎么用这一份？** 学完 MySQL 后，**不要四个方向同时学！** 挑 **1 个**最适合你的方向，照着下面的阶段表把另一半拼图补齐，才能真正自信投简历。

### 路线 1：数据分析师 / BI / 运营分析（推荐零基础首选・约 12～16 周）
| 阶段 | 周次 | 要学什么（从零到能干活） | 阶段产出（放进作品集！） |
| :--- | :---: | :--- | :--- |
| **第 1 关** | 第 1～3 周 | **MySQL 核心（第 1～22 课）** + 刷完 SQL 50 题 | 完成 `tea_mall` 20 个业务指标 SQL + 盲测 10 题 |
| **第 2 关** | 第 4～5 周 | **Excel 职场硬功夫**：函数（`VLOOKUP`/`XLOOKUP`/`IF`/`SUMIFS`）、数据透视表、切片器、清洗数据、常用图表 | 做 1 张带交互筛选的「奶茶门店销售日报模板」 |
| **第 3 关** | 第 6～8 周 | **BI 看板工具**：Power BI 或 Tableau 任选其一，学建模、KPI 卡片、漏斗图、趋势图、钻取联动 | 把 `tea_mall` 数据连进 BI，做出 1 套经营大盘截图 |
| **第 4 关** | 第 9～10 周 | **业务指标思维 & 基础统计**：AARRR、RFM、留存/复购/归因拆解、均值/中位数/分位数、基础 A/B 测试概念 | 针对“某月营收下跌 15%”写一页完整的分析拆解思路 |
| **第 5 关** | 第 11～14 周 | **Python 数据分析入门**：基础语法 → `Pandas` 清洗分组 → `Matplotlib` 画图 → `read_sql` 连 MySQL | 完成 2 份图文并茂的完整行业分析报告（PDF/网页） |
| **第 6 关** | 第 15～16 周 | **简历 & 投递**：按 JD 改写 STAR 简历，练习“SQL 手写 + 业务异动归因”双面试 | 投递实习/初级数据分析、运营分析、BI 助理岗位 |

### 路线 2：软件测试工程师（零基础友好・约 12～16 周）
| 阶段 | 周次 | 要学什么（从零到能干活） | 阶段产出（放进作品集！） |
| :--- | :---: | :--- | :--- |
| **第 1 关** | 第 1～2 周 | **测试理论与用例设计**：软件开发流程、黑盒测试、等价类/边界值/场景法、Bug 严重级别与生命周期 | 挑“微信发红包 / 奶茶下单”写 50 条规范测试用例 |
| **第 2 关** | 第 3～5 周 | **MySQL 数据库验证（第 1～16、20、26 课）** + **Linux 基础（第 23～24 课）** | 能独立查日志、查库核对页面显示与数据库是否一致 |
| **第 3 关** | 第 6～8 周 | **网络 & 抓包**：HTTP 请求/响应、状态码（200/400/401/404/500）、JSON 格式、Charles/Fiddler 抓包改包 | 演示一次用抓包定位“前后端谁的锅” |
| **第 4 关** | 第 9～11 周 | **接口测试**：先用 Postman 测增删改查接口与断言，再学 Python 基础 + `requests` + `Pytest` 写接口脚本 | 对一个开源/练习电商后端写出 30 个自动化接口用例 |
| **第 5 关** | 第 12～14 周 | **Web/App 自动化 & 压测入门**：了解 Playwright/Selenium、JMeter 基础压测、Bug 管理工具 Jira/禅道 | 整理完整测试计划 + 测试报告 + Git 仓库脚本 |
| **第 6 关** | 第 15～16 周 | **简历 & 投递**：重点练“给你一个杯子/登录框怎么测”及常见接口/SQL 问题 | 投递功能测试、接口测试、测试助理岗位 |

### 路线 3：后端开发工程师（薪资天花板高・周期较长，约 24～36 周）
| 阶段 | 周次 | 要学什么（从零到能干活） | 阶段产出（放进作品集！） |
| :--- | :---: | :--- | :--- |
| **第 1 关** | 第 1～6 周 | **选定一门主语言**（Java 岗位最多；Python 上手最快；Go 云原生热门）+ 数据结构与基础算法 | 熟练写函数、面向对象、异常、集合与文件处理 |
| **第 2 关** | 第 7～10 周 | **HTTP 与 Web 框架**：Java（Spring Boot）/ Python（FastAPI/Django）/ Go（Gin），写 RESTful API | 写出支持注册登录、商品列表、下单接口的服务 |
| **第 3 关** | 第 11～15 周 | **MySQL 全通关（本教程第 1～35 课）** + **ORM**（MyBatis-Plus / SQLAlchemy）+ 连接池 | 把接口真正连上 MySQL，解决事务、乐观锁防超卖、索引优化 |
| **第 4 关** | 第 16～19 周 | **Redis 缓存 + 安全鉴权**：JWT 登录态、缓存击穿/穿透/雪崩、密码哈希 | 给奶茶商城加上热点菜单缓存与登录鉴权 |
| **第 5 关** | 第 20～24 周 | **工程化与部署**：Git 协作、Linux + Nginx + Docker 一键部署到云服务器、接口文档（Swagger） | 把 1～2 个完整项目上线，附带线上访问地址或演示视频 |
| **第 6 关** | 第 25 周+ | **八股文 + 刷题 + 投递**：刷算法基础题、串讲本教程第 42 课 35 题 + 语言/框架高频题 | 投递后端实习、初级开发工程师 |

### 路线 4：数据库运维 / DBA（高门槛・建议先做运维/开发过渡，约 24 周+）
| 阶段 | 周次 | 要学什么 | 关键目标 |
| :--- | :---: | :--- | :--- |
| **第 1 关** | 第 1～6 周 | **Linux 深度运维**（文件系统、权限、磁盘 LVM、网络排障、防火墙、`systemd`）+ **Shell/Python 脚本** | 能独立写定时备份与巡检告警脚本 |
| **第 2 关** | 第 7～14 周 | **吃透本教程全部 42 课**，在虚拟机里亲手搭**一主两从 + GTID 复制 + PITR 误删恢复演练** | 能独立排查慢查询、死锁、主从延迟、磁盘爆满 |
| **第 3 关** | 第 15～20 周 | **监控与高可用**：Prometheus + Grafana + `mysqld_exporter`、Orchestrator/MGR、Percona XtraBackup | 搭出完整可视化监控大盘与故障自动切换演练 |
| **第 4 关** | 第 21～24 周+ | **云数据库与多引擎**：阿里云 RDS/PolarDB、Redis 哨兵/集群、PostgreSQL 基础、考证了解（如官方认证） | 投递初级运维、云技术支持、DBA 助理过渡 |

> **写在最后**：零基础学技术，最怕“一开始想全部学会”。只要你每天推进 1 小步、亲手敲代码、遇报错不慌张，坚持 3 个月后回头看，你会惊讶自己居然已经掌握了这么多！加油！
