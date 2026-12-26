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

<!-- SVG:exec-order -->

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
