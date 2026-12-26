# PostgreSQL 零基础到精通 · 全栈就业完整教程（共 70 课）

> **给完全零基础的你**：这份教程假设你从来没写过代码、没碰过服务器、也没学过数据库。每一课都遵循同一个节奏：**先说人话打比方 → 拆解核心知识点 → 给能照敲的代码示例 → 点出新手最容易踩的坑 → 留一个小练习（含思路提示）**。
>
> **学习贯穿案例**：为了让你学得不枯燥，教程里尽量都用 **“小书店（bookstore）”** 作为统一案例：书（books）、作者（authors）、顾客（customers）、订单（orders）、订单明细（order_items）。
>
> **T 型学习提醒**：虽然这里有完整 70 课，但千万别等到 70 课全背会才找工作！稳妥做法是：**学完第 1–29 课打牢地基 → 选 1 个主攻方向（数据分析 / 后端 / 运维）深入练并做出 2 个公网可访问的项目 → 边投简历边补其余内容。**
>
> **配套可运行练习包**：同级 `practice/` 目录已备好 `books.csv`、`bookstore_setup.sql`（14 张统一练习表）、`compose.yml`（PG 19 + Redis 8）、`mini_api/`（FastAPI + pytest 起步项目）及 `project_labs/`（项目一/二/四 SQL 脚本与复盘模板）；**附录 A–I** 收录陌生词表、高频小抄、就绪清单、5 个 PG 实战避坑、SQL 笔试 20 题、面试问答卡 20 题、70 课全部参考答案、简历模板以及 **Windows / macOS / Linux 三平台常用命令对照表**。
>
> **三平台通用说明**：本教程完整适配 **Windows（PowerShell）**、**macOS（终端 Terminal）** 和 **Linux（Bash 终端）**；遇到系统差异命令的地方都会直接并列写出，看到 `powershell` / `bash` 代码块按自己电脑选对应那一行即可。

---

## 第一阶段：零基础地基与开机准备（第 1–5 课）

### 第 1 课：数据库全景与核心名词
- **标签**：全员必学｜难度：入门｜建议用时：20 分钟

**大白话理解**
你平时可能用过 Excel 记账。记几百条数据 Excel 很好用；但如果你开了一家网站，有 100 万人、几千人同时下单，Excel 就会卡死、互相覆盖、还不安全。于是我们需要一个专门**“安全、快速、允许很多人同时存和取数据”**的软件，它叫 **数据库管理系统（DBMS）**。**PostgreSQL**（简称 **Postgres**）就是其中最出名、免费开源、功能极强的一款。

**核心知识点**
1. **关系型数据库（RDBMS）**：“关系型”听起来吓人，其实就是用一张张类似 Excel 的二维表格存数据，并且表和表之间能互相建立联系（比如“订单表”里的订单能找到“顾客表”里的那个人）。
2. **PostgreSQL 的五层层级结构**（把电脑里的 PG 想象成一栋档案大楼）：

```text
PostgreSQL 服务（Server / Instance）  ← 整栋档案大楼
 └── 数据库（Database）：bookstore     ← “书店”这个主题档案室
      └── 模式（Schema）：public       ← 档案室里的文件夹（默认都放 public）
           └── 表（Table）：books      ← 文件夹里的一张 Excel 工作表
                ├── 列（Column）       ← 竖着的表头（书名、价格）
                └── 行（Row）          ← 横着的一条数据（具体某一本书）
```

3. **一张表里最核心的 5 个名词**：

| 名词 | 英文 | 一句话理解 | 书店例子 |
| :--- | :--- | :--- | :--- |
| 表 | Table | 装同类数据的表格 | `books`（图书表） |
| 列 / 字段 | Column / Field | 竖着的属性标题 | `id`、`title`、`price` |
| 行 / 记录 | Row / Record | 横着的一整条数据 | `1 \| 三体 \| 59` |
| 数据类型 | Data Type | 规定这一列只能填什么格式 | `price` 只能填数字 |
| 主键 | Primary Key | 每条数据的“身份证号”，不重复、不为空 | `id`（1、2、3） |

4. **服务端 vs 客户端**：服务端是默默在后台管数据的“仓库管理员”；客户端是你给管理员发指令的“对讲机”（黑框框 `psql` 或图形软件 DBeaver / pgAdmin）。
5. **SQL**：结构化查询语言，用来跟数据库“说话”的文字指令，很像大白话英文。

**代码示例（先眼熟，不用背）**
```sql
-- 挑出所有价格大于 40 元的书的书名和价格
SELECT title, price
FROM books
WHERE price > 40;
```

**新手常见坑 & 本课小练习**
- 坑：把 `Database` 和 `Table` 搞混；或看到别人教程提 `Schema` 就懵（记住它就是 PG 数据库里的“文件夹”即可）。
- 练习：如果想给 `books` 表记录“每本书的出版日期”，应该新增**行**还是新增**列**？如果系统报“主键冲突”，是什么原因？
- *参考答案*：新增**列**（每个属性是一列）；主键冲突说明你试图存入一个**已经存在过的 `id`**。

---

### 第 2 课：电脑与命令行基础
- **标签**：全员必学｜难度：入门｜建议用时：30 分钟

**大白话理解**
鼠标点图标像“按电视遥控器”，直观但只能按设定好的功能；**命令行（黑框框 / 终端）**像“直接打字发指令”，精准又快。以后用 `psql` 连数据库、用 Git 存档、操作 Linux 服务器时，全都要靠它。

**核心知识点**
1. **怎么打开终端**：
   - **Windows**：按 `Win` 键 → 输入 `PowerShell` → 回车。
   - **macOS**：按 `Cmd + 空格` → 输入 `Terminal`（终端）→ 回车。
   - **Linux**（Ubuntu 等桌面版）：按 `Ctrl + Alt + T`，或在应用菜单搜索“终端 / Terminal”。
2. **路径（Path）就是电脑里的收货地址**：
   - Windows 示例：`C:\Users\小明\pg_study`（习惯用反斜杠 `\`）
   - macOS 示例：`/Users/xiaoming/pg_study`（习惯用正斜杠 `/`）
   - Linux 示例：`/home/xiaoming/pg_study`（同样用正斜杠 `/`；`~` 代表当前用户的家目录）
   - 记住两个万能符号：`.` 代表**当前文件夹**，`..` 代表**上一层文件夹**。
3. **6 个通用且超安全的命令**（Windows PowerShell / macOS / Linux 基本通用）：

| 命令 | 作用 |
| :--- | :--- |
| `pwd` | 我现在站在哪个文件夹？ |
| `ls` | 看看当前文件夹里有什么 |
| `mkdir pg_study` | 新建一个叫 `pg_study` 的文件夹 |
| `cd pg_study` | 走进去（`cd ..` 退回上一层） |
| `clear` | 清屏（不会删任何文件；老式 Windows CMD 用 `cls`） |
| 打开当前文件夹 | Windows：`explorer .` ｜ macOS：`open .` ｜ Linux：`xdg-open .` |

4. **字符编码与乱码（UTF-8）**：电脑只懂 `0` 和 `1`，编码就是“文字 ↔ 数字”的密码本。如果 A 软件用旧密码本（如 GBK）存中文，B 软件用国际通用密码本（**UTF-8**）去读，就会变 `涓枃` 或 `???` 这类火星文。**铁律：所有 SQL、CSV、数据库一律用 `UTF-8`。**

**命令示例（三平台通用，最后一行按自己系统选）**
```bash
pwd                  # 查看当前位置
mkdir pg_study       # 创建专属学习文件夹
cd pg_study          # 走进这个文件夹
ls                   # 看看里面（目前是空的）
# 弹出文件夹窗口亲眼看看：
explorer .           # Windows (PowerShell)
open .               # macOS (Terminal)
xdg-open .           # Linux 桌面版（纯命令行服务器无图形界面，跳过即可）
```

**新手常见坑 & 本课小练习**
- 坑：文件夹或文件名起中文、带空格，导致后面命令行找不到路径报错。请尽量用英文、数字、下划线（如 `pg_study`、`day01.sql`）。
- 神技：打命令打一半按 **`Tab` 键**，电脑会自动补全名字，省力又防拼错！
- 练习：在终端里创建 `pg_study` 文件夹，退到上一层 `cd ..`，再输入 `cd pg` 按 `Tab` 自动补全重新进去。

---

### 第 3 课：常见数据格式与看懂英文报错
- **标签**：全员必学｜难度：入门｜建议用时：25 分钟

**大白话理解**
不同软件之间搬运数据，最常用两种“标准快递盒”：**CSV** 和 **JSON**。同时，数据库报错都是英文，其实翻来覆去就那么百来个词，眼熟了就不怕红字。

**核心知识点**
1. **CSV（逗号分隔值）**：本质上就是“去掉花里胡哨颜色和公式的纯文字版 Excel”。第一行是表头，后面每行是一条记录，字段之间用英文逗号 `,` 隔开。
2. **JSON（层层嵌套的数据格式）**：网页、手机 App 和后端接口之间传数据最爱用它。用 `{}` 表示一个对象（键值对），用 `[]` 表示一个列表。
3. **怎么看懂英文报错**：别被一整段红字吓住，抓 **3 个关键信息**：**错误类型**（`syntax error` 语法错了）、**出错位置**（`at or near "..."` / `LINE 3`）、**关键原因**（`does not exist` 不存在、`permission denied` 没权限）。
4. **高频报错词汇速查**：

| 英文词 | 人话意思 | 常见场景 |
| :--- | :--- | :--- |
| `syntax error` | 语法错误 | 少写了逗号、引号、分号 |
| `does not exist` | 不存在 | 表名/列名拼错了，或没切对库 |
| `duplicate key` | 主键/唯一值重复 | 身份证号撞车了 |
| `violates not-null` | 违反非空约束 | 必填项留空了 |
| `permission denied` | 权限不足 | 账号没权查/改这张表 |
| `connection refused` | 拒绝连接 | PostgreSQL 服务没启动，或端口错了 |
| `timeout` | 超时 | 网络不通或查询太慢被中断 |

**示例（CSV vs JSON 表示同一本书）**
```csv
id,title,price,tags
1,三体,59,科幻|经典
2,小王子,35,童话|哲学
```
```json
{
  "id": 1,
  "title": "三体",
  "price": 59,
  "tags": ["科幻", "经典"],
  "author": { "name": "刘慈欣", "country": "中国" }
}
```

**新手常见坑 & 本课小练习**
- 坑：在 SQL 和 CSV/JSON 里误用了**中文逗号 `，`、中文引号 `‘’`、中文分号 `；`**！这是零基础前两周最常见的报错元凶，**写代码一律切英文输入法**。
- 练习：看到报错 `ERROR: relation "bok" does not exist`，你第一步应该检查什么？
- *参考答案*：检查表名是不是把 `books` 拼成了 `bok`，或者确认自己是不是连对了数据库和 Schema。

---

### 第 4 课：安装 PostgreSQL 与可视化工具
- **标签**：全员必学｜难度：入门｜建议用时：30 分钟

**大白话理解**
今天我们要把“仓库管理员（PostgreSQL 服务端）”请进你电脑，再顺手装一个“带按钮的中文操作台（DBeaver）”，以后敲黑框框和点界面都能练。

**核心知识点**
1. **安装方式（Windows / macOS / Linux 三选一，截至 2026 年 12 月最新为 PostgreSQL 19，线上仍常见 15–18）**：
   - **Windows**：去 postgresql.org 下载 EDB 安装包（按向导下一步即可）。记住三件事：① 设好 `postgres` 密码（如 `postgres123`，线上务必用强密码）；② 端口保持 **`5432`**；③ Locale 保持默认/UTF-8。若 `psql --version` 提示找不到命令，把 `C:\Program Files\PostgreSQL\<版本号>\bin` 加入系统环境变量 `Path` 后重开终端。
   - **macOS**：推荐使用 **Homebrew**（也可下载 Postgres.app 或官方安装包）。若找不到 `psql`，把 Homebrew 提示的 `bin` 目录加进 `~/.zshrc`。**提示**：Homebrew 默认以你当前 Mac 用户名免密建库，想让 DBeaver 用 `postgres` 账号密码连，登录 `psql postgres` 后执行一次 `ALTER USER postgres PASSWORD '你的密码';`（如无该角色先 `createuser -s postgres`）。
   - **Linux（Ubuntu/Debian 或 Rocky/RHEL）**：可直接用系统源安装，若想装最新 PG 18/19 请先按 `postgresql.org/download/linux` 添加官方 PGDG 仓库。Linux 默认使用 `peer` 认证，首次登录用 `sudo -u postgres psql`，然后改密码方便 DBeaver 连接。
   - **三平台通用省心方案：Docker**（直接用 `practice/compose.yml` 一键起 PG 19 + Redis 8，见第 42 课）。
2. **安装图形界面客户端 DBeaver**（免费开源，支持 Windows / macOS / Linux，以后也能连 MySQL）：
   - Windows：官网下载或 `winget install dbeaver.dbeaver`
   - macOS：官网下载或 `brew install --cask dbeaver-community`
   - Linux：官网 `.deb`/`.rpm` 包或 Flatpak
   - 新建连接 → 选择 `PostgreSQL` → 填 Host `localhost`、Port `5432`、Database `postgres`、Username `postgres`、密码 → 点“测试连接”（首次可能提示自动下载驱动，点下载即可）。

**命令示例（各平台安装与验证）**
```bash
# --- macOS (Homebrew) ---
brew search postgresql@                    # 先看源里已有哪些主版本（如 19 / 18 / 17）
brew install postgresql@18                 # 若有 @19 可直接换 @19
brew services start postgresql@18

# --- Linux (Ubuntu / Debian) ---
sudo apt update && sudo apt install -y postgresql postgresql-client
sudo systemctl enable --now postgresql
sudo -u postgres psql -c "ALTER USER postgres WITH PASSWORD 'postgres123';"

# --- Linux (RHEL / Rocky / Fedora) ---
# sudo dnf install -y postgresql-server postgresql-contrib
# sudo postgresql-setup --initdb && sudo systemctl enable --now postgresql

# --- 三平台通用验证与登录 ---
psql --version
# 预期输出类似：psql (PostgreSQL) 19.x（或你安装的 16/17/18.x）
psql -U postgres -h localhost -p 5432 -d postgres   # 输密码时不显示星号，盲打完回车！
```

**新手常见坑 & 本课小练习**
- 坑：在命令行里输密码时“**键盘好像坏了没反应**”！其实不是坏了，黑框框为了防偷窥故意不显示任何字符（连星号都没有），盲打完直接按回车就行。
- 练习：用 DBeaver 和 `psql` 分别连上一次本机数据库，在查询框里输入 `SELECT version();` 并运行，看到 PostgreSQL 版本号就算大功告成！

---

### 第 5 课：Git 存档工具与 AI 助教用法
- **标签**：全员必学｜难度：入门｜建议用时：30 分钟

**大白话理解**
写作业最怕改乱了却退不回去，于是文件夹里出现 `最终版.sql`、`最终版_真最终.sql`、`最终版_绝对不改了.sql`。**Git** 就是给代码和学习笔记用的**“游戏存档 + 时间机器”**：每次完成一个里程碑就存个档，改坏了随时读档。

**核心知识点**
1. **Git 的三个区域**（想象成寄快递）：
   - **工作区**：你桌面上正在编辑的文件；
   - **暂存区**（`git add`）：放进纸箱里打包好的文件；
   - **仓库**（`git commit`）：正式贴单封箱、记入历史档案。
2. **个人日常存档 4 条命令**：`git init`（初始化存档点）、`git status`（看看哪些文件改了）、`git add .`（全放进纸箱）、`git commit -m "说明"`（正式存档并写备注）。
3. **怎么正确用 AI 当私人助教**：
   - ✅ 推荐让 AI：解释报错信息、用生活例子讲难懂概念、帮你出 SQL 练习题、造假测试数据、点评你写完的 SQL 有没有更好写法。
   - ❌ 不要让 AI：直接替你写完作业不看就复制粘贴。每次用 AI 解释完，**自己遮住答案重敲一遍**！

**三平台安装 Git & 通用命令示例**
```bash
# 安装 Git（只需做一次，选自己系统）：
# Windows: 去 git-scm.com 下载，或运行 winget install Git.Git
# macOS:   xcode-select --install  （或 brew install git）
# Linux:   sudo apt install -y git （Ubuntu/Debian）或 sudo dnf install -y git （RHEL/Rocky）

# 以下 5 条命令在 Windows PowerShell / macOS / Linux 完全通用：
cd pg_study
git init
# （假设你新建了 day01.sql 笔记）
git status
git add .
git commit -m "完成第一课笔记和练习"
git log --oneline     # 查看历史存档列表
```

**新手常见坑 & 本课小练习**
- 坑：**绝对不要把数据库密码、密钥提交到 Git 或公开的 GitHub 上！** 密码应放在被 `.gitignore` 忽略的文件里。
- 练习：安装 Git（git-scm.com），给你的 `pg_study` 文件夹初始化仓库，新建一个 `README.md` 写下学习目标，完成人生第一次 `git commit`。

---

## 第二阶段：SQL 基础——跟单张表对话（第 6–12 课）

### 第 6 课：`psql` 上手与表格导入导出
- **标签**：全员必学｜难度：入门｜建议用时：30 分钟

**大白话理解**
连进 `psql` 后，除了写 SQL（以分号 `;` 结尾），还可以用一批**以反斜杠 `\` 开头的快捷命令**（叫元命令），就像给数据库查户口的小按钮。

**核心知识点**
1. **最常用的 6 个 `psql` 快捷命令**（不用加分号）：

| 命令 | 作用 |
| :--- | :--- |
| `\l` | 列出所有数据库（List databases） |
| `\c bookstore` | 切换到 `bookstore` 数据库（Connect） |
| `\dt` | 列出当前库里的所有表（Describe tables） |
| `\d books` | 查看 `books` 表的结构（有哪些列、什么类型、索引） |
| `\du` | 查看有哪些用户/角色 |
| `\q` | 退出 `psql`（Quit） |

2. **创建一个专属练习库**：不要总在系统自带的 `postgres` 库里乱画，我们自己建一个干净的 `bookstore` 数据库。
3. **批量导入/导出 CSV**：用 `\copy` 命令，可以直接把电脑里的 UTF-8 CSV 表格塞进表里，或者把表导出成 CSV 用 Excel 打开。

**代码 / 命令示例**
```sql
-- 在 psql 里创建并切换到书店数据库
CREATE DATABASE bookstore;
\c bookstore

-- 先一键建好本套教程统一使用的 14 张练习表（见 practice/bookstore_setup.sql，按系统换路径！）：
-- Windows: \i 'C:/你的路径/practice/bookstore_setup.sql'   （建议用正斜杠 /，少踩转义坑）
-- macOS:   \i '/Users/你的用户名/路径/practice/bookstore_setup.sql'
-- Linux:   \i '/home/你的用户名/路径/practice/bookstore_setup.sql'

-- 再用自带的 UTF-8 样例文件 practice/books.csv 练习批量导入（路径同样按系统替换）：
\copy books(title, price, published_date) FROM '/你的路径/practice/books.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');

-- 反过来，把表导出成 CSV 文件
\copy books TO '/你的路径/books_export.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
```

> **直接用现成练习包**：本教程配套的 `practice/bookstore_setup.sql` 和 `practice/books.csv` 已帮你准备好中文边界测试数据（含 `NULL`、并列值、未下单顾客、递归分类树、时区跨天订单），后面的课程与附录 E 的 20 道笔试题都可以直接跑在里面！

**新手常见坑 & 本课小练习**
- 坑：写完 `SELECT * FROM books` 按回车却没反应，提示符变成 `bookstore-#`——这是因为**忘了在结尾加英文分号 `;`**！补一个 `;` 回车就行，或者按 `Ctrl + C` 取消当前行。
- 练习：在 `psql` 里建好 `bookstore` 库，用 `\l` 确认它存在，用 `\c bookstore` 切换进去，再练一次 `\q` 退出。

---

### 第 7 课：数据类型详解与常见坑
- **标签**：全员必学｜难度：入门｜建议用时：30 分钟

**大白话理解**
数据类型就像“收纳盒的标签”：鞋盒装鞋，冰箱装菜，防止你把“便宜”两个字填进价格栏里。选错类型，后期要么算钱出错，要么查起来慢得要命。

**核心知识点**
1. **常用数据类型速查**：

| 分类 | PG 推荐类型 | 例子 | 新手注意 |
| :--- | :--- | :--- | :--- |
| 整数 | `INTEGER` / `BIGINT` | `59`、`10000000000` | 用户 ID、订单 ID 未来可能超过 21 亿，建议用 `BIGINT` |
| 精确小数 | `NUMERIC(10, 2)` | `59.90` | **存钱必须用 `NUMERIC`！** `FLOAT`/`REAL` 会有 `0.1+0.2=0.30000000000000004` 精度误差 |
| 文字 | `TEXT` / `VARCHAR(n)` | `'三体'` | PG 里 `TEXT` 和 `VARCHAR` 性能一样，无长度硬限制时直接用 `TEXT` 更省心 |
| 布尔 | `BOOLEAN` | `true` / `false` | 表示“是否已上架/是否已付款” |
| 日期与时间 | `DATE` / `TIMESTAMPTZ` | `'2026-12-26'` | **存时间戳强烈推荐 `TIMESTAMPTZ`**（带时区），避免跨国或部署到云端差 8 小时 |
| 随机唯一号 | `UUID` | `'550e8400-...'` | 对外暴露 ID 防被猜单量；**PG 18+ 内置 `uuidv7()`**（按时间递增，插 B-Tree 索引不碎片！） |
| JSON 数据 | `JSONB` | `'{"pages": 302}'` | 二进制存储，支持建索引，比纯 `JSON` 更快 |

2. **特别认识 `NULL`（空值）**：`NULL` 不是 `0`，不是 `''`（空字符串），它代表 **“不知道 / 没填”**。比如顾客没填生日，就存 `NULL`，而不能瞎填 `0` 或 `'无'`。

**代码示例**
```sql
SELECT
    0.1::FLOAT + 0.2::FLOAT AS float_result,     -- 浮点数可能有精度坑
    0.1::NUMERIC + 0.2::NUMERIC AS exact_result; -- 精确得 0.3
```

**新手常见坑 & 本课小练习**
- 坑：手机号千万别存成整数（`INTEGER`）！一来可能溢出，二来不会拿手机号做加减乘除，三来可能带 `+86` 或前导零，应存成 `TEXT` 或 `VARCHAR`。
- 练习：为“电商用户表”的以下字段选最合适的类型：用户名、账户余额、注册时间、是否会员、手机号、年龄。
- *参考答案*：`TEXT`、`NUMERIC(12,2)`、`TIMESTAMPTZ`、`BOOLEAN`、`TEXT`、`INTEGER`。

---

### 第 8 课：建表、改表与防填错规则（DDL）
- **标签**：全员必学｜难度：入门｜建议用时：35 分钟

**大白话理解**
**DDL**（数据定义语言）就是用来**“搭架子”**的命令：建表、改表头、删表。建表时顺便加上的**约束（Constraint）**，就是表的“安检门”，谁想塞脏数据进来直接拦住。

**核心知识点**
1. **6 大常用约束（安检门）**：
   - `PRIMARY KEY`（主键）：每行唯一身份证，自动自带非空+唯一。
   - `NOT NULL`（非空）：必填项，不填不让存。
   - `UNIQUE`（唯一）：不能重复，比如邮箱、用户名。
   - `DEFAULT`（默认值）：没填就自动补上，如默认库存为 `0`、创建时间默认 `NOW()`。
   - `CHECK`（检查条件）：比如价格必须 `>= 0`，防止手滑录进 `-50` 元。
   - `GENERATED BY DEFAULT AS IDENTITY`（自动递增编号）：新版 SQL 标准写法，老教程里常见的 `SERIAL` 也是干类似的事。
2. **改表与删表**：上线后加一列用 `ALTER TABLE ... ADD COLUMN ...`；删表用 `DROP TABLE`（**超危险，数据会彻底蒸发！**）。
3. **PG 18+ 生成列新特性**：`GENERATED ALWAYS AS (price * stock) VIRTUAL`（默认虚拟计算，查询时现算、不占表空间；旧版只支持 `STORED` 落盘存储）。

**代码示例**
```sql
CREATE TABLE books (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    title TEXT NOT NULL,
    isbn TEXT UNIQUE,
    price NUMERIC(10, 2) NOT NULL CHECK (price >= 0),
    stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    is_on_sale BOOLEAN NOT NULL DEFAULT true,
    published_date DATE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 后来想加一列“出版社”
ALTER TABLE books ADD COLUMN publisher TEXT;

-- 给价格改个名字或改约束都可以用 ALTER TABLE
-- 安全删表：如果存在才删（练手时用，工作里严禁乱敲！）
-- DROP TABLE IF EXISTS books;
```

**新手常见坑 & 本课小练习**
- 坑：建表时把所有列都设成允许 `NULL`，结果后期查出一堆残缺数据。能确定的必填字段尽量加 `NOT NULL`。
- 练习：试着新建一张 `customers`（顾客表），要求有：自增 `id` 主键、必填的姓名 `name`、唯一的邮箱 `email`、默认为 `NOW()` 的注册时间 `created_at`。

---

### 第 9 课：往表里增、改、删数据（DML）
- **标签**：全员必学｜难度：入门｜建议用时：30 分钟

**大白话理解**
架子搭好了，接下来就要往表格里**填内容、改内容、删内容**。这三件事加查询（`SELECT`），合称数据库最核心的 **CRUD（增删改查）**。

**核心知识点**
1. **`INSERT`（增）**：一次插一行，也可以用逗号一次插很多行（批量插入速度更快！）。
2. **`UPDATE`（改）**：**必须带 `WHERE`！** 忘了写 `WHERE` 会把整张表所有人的价格全改成一样！
3. **`DELETE`（删）**：同样**必须带 `WHERE`！** 一行行删，能配合事务回滚。
4. **`TRUNCATE`（清空）**：一秒把整张表所有行倒空，比不带条件的 `DELETE` 快得多，但危险度极高。
5. **`RETURNING`（PG 超贴心功能）**：插入或修改完，顺手把刚生成的主键 `id` 或改后的结果直接返回给你；**PG 18+ 还支持 `RETURNING OLD.price, NEW.price` 同时拿回修改前和修改后的值！**

**代码示例**
```sql
-- 1. 批量插入 4 本书，并用 RETURNING 看看生成的 id
INSERT INTO books (title, isbn, price, stock, published_date)
VALUES
    ('三体', '9787536692930', 59.00, 100, '2008-01-01'),
    ('小王子', '9787020042494', 35.00, 50, '2003-08-01'),
    ('百年孤独', '9787544253994', 68.00, 20, '2011-06-01'),
    ('SQL必知必会', '9787115524904', 49.00, 80, '2020-05-01')
RETURNING id, title;

-- 2. 修改数据（好习惯：先把 WHERE 条件放到 SELECT 里确认只命中你要改的那一行！）
SELECT * FROM books WHERE title = '小王子';
UPDATE books SET price = 39.00, stock = stock - 1 WHERE title = '小王子';

-- 3. 删除数据（同样先 SELECT 确认）
DELETE FROM books WHERE id = 999;
```

**新手常见坑 & 本课小练习**
- 坑：SQL 里**字符串必须用英文单引号 `'三体'`**，不能用双引号 `"三体"`！在 PostgreSQL 里双引号是给表名/列名用的。
- 练习：再往 `books` 里插入 2 本你喜欢的书（其中一本价格先留 `0` 或故意把 `published_date` 留空），然后用 `UPDATE` 给它改价格。

---

### 第 10 课：精准找数据（查询与筛选）
- **标签**：全员必学｜难度：入门｜建议用时：35 分钟

**大白话理解**
平时工作中 80% 的 SQL 都是**找数据（`SELECT`）**。`SELECT` 决定“**拿哪几列**”，`FROM` 决定“**去哪张表拿**”，`WHERE` 决定“**满足什么条件的才拿**”。

**核心知识点**
1. **不要偷懒天天写 `SELECT *`**：写工作代码时，尽量点名你要的列（如 `SELECT title, price`），省流量、也更不容易因为表加了列而出 bug。
2. **常用筛选运算符**：
   - 比较：`=`、`<>` 或 `!=`（不等于）、`>`、`<`、`>=`、`<=`
   - 组合：`AND`（同时满足）、`OR`（满足其一，**和 `AND` 混用务必加括号！**）、`NOT`（取反）
   - 范围与名单：`BETWEEN 30 AND 60`（含两端）、`IN ('三体', '小王子')`
   - 模糊搜：`LIKE '%SQL%'`（`%` 代表任意个字，`_` 代表恰好 1 个字）；PG 独有的 **`ILIKE`** 不区分大小写！
3. **重磅踩坑：`NULL` 的判断**：任何东西跟 `NULL` 用 `=` 或 `!=` 比，结果都不是真（而是未知）。判断空值**只能用 `IS NULL` 或 `IS NOT NULL`**！

**代码示例**
```sql
-- 1. 挑出书名和价格，别名用 AS 改个中文展示名
SELECT title AS 书名, price AS 价格
FROM books
WHERE (price BETWEEN 35 AND 60)
  AND is_on_sale = true;

-- 2. 不区分大小写搜索书名包含 "sql" 的书
SELECT title, price
FROM books
WHERE title ILIKE '%sql%';

-- 3. 找出还没填出版日期的书（正确写法 vs 错误写法）
SELECT title FROM books WHERE published_date IS NULL;      -- ✅ 对
-- SELECT title FROM books WHERE published_date = NULL;    -- ❌ 永远查不到！
```

**新手常见坑 & 本课小练习**
- 坑：`WHERE a = 1 OR b = 2 AND c = 3` 会先算 `AND` 再算 `OR`，语义容易错！凡是 `AND` 和 `OR` 一起出现，**乖乖加小括号**。
- 练习：查出所有“价格大于 40 **或者**库存大于 60”，并且“在售（`is_on_sale = true`）”的图书。

---

### 第 11 课：排序、去重与翻页
- **标签**：全员必学｜难度：入门｜建议用时：20 分钟

**大白话理解**
数据找出来了，但顺序是乱的、有重复的、而且一万条全糊脸上看不过来。这一课教你像淘宝商品页一样：**按价格排序、去掉重复品牌、每页只看 10 条**。

**核心知识点**
1. **`ORDER BY`（排序）**：`ASC` 从小到大（默认），`DESC` 从大到小。可以写多列，比如先按价格降序，价格一样的再按库存降序；PG 还贴心支持 `NULLS LAST` 把空值排到最后。
2. **`DISTINCT`（去重）**：去掉完全相同的行。PG 还有一个独门绝技 `DISTINCT ON (某列)`（每组留第一条）。
3. **`LIMIT` 和 `OFFSET`（分页）**：`LIMIT 10 OFFSET 20` 就是“跳过前 20 条，拿接下来的 10 条”（也就是第 3 页）。

**代码示例**
```sql
-- 1. 按价格从高到低排，价格相同按库存从多到少排，空日期排最后
SELECT title, price, stock, published_date
FROM books
ORDER BY price DESC, stock DESC, published_date ASC NULLS LAST;

-- 2. 查看一共有哪些不重复的价格档位
SELECT DISTINCT price FROM books ORDER BY price;

-- 3. 分页：每页 2 条，看第 2 页（跳过 2 条，取 2 条）
SELECT id, title, price
FROM books
ORDER BY id ASC
LIMIT 2 OFFSET 2;
```

**新手常见坑 & 本课小练习**
- 坑：**不加 `ORDER BY` 的 `LIMIT` 是不靠谱的！** 数据库不保证每次返回顺序一致，分页时必须配合一个能唯一确定顺序的排序字段（比如末尾带上 `id`）。
- 伏笔：当 `OFFSET` 大到 100 万时，数据库得傻乎乎数完前 100 万条再扔掉，会非常慢！到第 28 课我们会学“游标分页”来解决。
- 练习：查出库存最多的前 3 本书的书名和库存量。

---

### 第 12 课：常用函数与分类汇总
- **标签**：全员必学｜难度：入门～进阶｜建议用时：45 分钟

**大白话理解**
老板不会只问“每本书多少钱”，他更爱问：“**一共卖了多少钱？每个月各卖了多少本？贵书和便宜书各占多少？**” 这就要靠函数和分组统计（就像 Excel 的数据透视表）。

**核心知识点**
1. **高频内置函数**：
   - 文字：`LOWER()`/`UPPER()`（大小写）、`TRIM()`（去首尾空格）、`LENGTH()`（字数）、`title || ' - 畅销'`（拼接）
   - 空值替补：`COALESCE(published_date, '2000-01-01')`（第一个非空的值顶上）
   - 日期：`NOW()`、`CURRENT_DATE`、`DATE_TRUNC('month', created_at)`（按月对齐，做月报神器！）、`EXTRACT(YEAR FROM published_date)`
   - 类型转换：`price::TEXT` 或 `CAST(price AS TEXT)`
2. **`CASE WHEN`（给数据贴标签）**：实现“如果价格 < 40 叫平价，40~60 叫适中，否则叫精品”。
3. **聚合函数**：`COUNT(*)`（数行数）、`COUNT(列)`（数非空值）、`COUNT(DISTINCT 列)`（去重计数）、`SUM()`、`AVG()`、`MAX()`、`MIN()`。
4. **`GROUP BY` 与 `HAVING`**：
   - `WHERE` 在**分组之前**过滤原始行（不能写 `SUM()`/`COUNT()`）；
   - `HAVING` 在**分组之后**过滤汇总结果（专门用来写 `HAVING COUNT(*) > 5`）。
5. **SQL 真正的逻辑执行顺序（超重要！记牢少踩一半坑）**：
   `FROM / JOIN` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `DISTINCT` → `ORDER BY` → `LIMIT`
   （所以 `WHERE` 里不能用 `SELECT` 起的新别名，而 `ORDER BY` 里可以！）

**代码示例**
```sql
-- 1. 给书按价格分档，统计每一档有几本书、平均价格是多少
SELECT
    CASE
        WHEN price < 40 THEN '平价'
        WHEN price < 60 THEN '适中'
        ELSE '精品'
    END AS 价格档位,
    COUNT(*) AS 书本数量,
    ROUND(AVG(price), 2) AS 平均价格,
    SUM(stock) AS 总库存
FROM books
WHERE is_on_sale = true
GROUP BY 1                         -- 1 代表 SELECT 里的第 1 列（也可完整重写 CASE 表达式）
HAVING COUNT(*) >= 1
ORDER BY 平均价格 DESC;

-- 2. 按月份统计（配合 DATE_TRUNC 做月报）
SELECT
    DATE_TRUNC('month', published_date)::DATE AS 出版月份,
    COUNT(*) AS 出版数量
FROM books
WHERE published_date IS NOT NULL
GROUP BY 1
ORDER BY 1;
```

**新手常见坑 & 本课小练习**
- 坑：用了 `GROUP BY` 后，`SELECT` 里不能随便放既不在 `GROUP BY` 里、又没包进 `SUM/COUNT/MAX` 等聚合函数的列，PG 会直接报错提醒你。
- 练习：写一条 SQL，统计 `is_on_sale = true` 的图书总数、最高价、最低价、总库存价值（`SUM(price * stock)`）。（提示：涉及按天统计北京时间订单时，记得看**附录 D 补丁 2** 的时区切天坑！）

---

## 第三阶段：SQL 进阶——多表关联与复杂查询（第 13–18 课）

### 第 13 课：多表设计与关系建模
- **标签**：全员必学｜难度：进阶｜建议用时：40 分钟

**大白话理解**
如果把书名、作者简介、顾客地址、订单信息全塞在一张大表格里，同一作者换个手机号，你得改 10000 行！拆成几张职责清晰的“小表”，再用编号连起来，就是**关系建模**。

**核心知识点**
1. **三种最基本的关系**：
   - **一对一**：1 个用户 ↔ 1 份用户详情（不常一起查时可拆开）。
   - **一对多**：1 个顾客 ↔ 很多张订单。做法：**在“多”的那张表里放一个 `customer_id` 列**。
   - **多对多**：1 本书可以有多个标签，1 个标签下也有多本书。做法：**建一张“中间关联表”**（如 `book_tags(book_id, tag_id)`）。
2. **外键（`FOREIGN KEY`）**：表与表之间的“防呆绳子”。如果 `orders.customer_id` 设了外键指向 `customers.id`，你就不可能录进一个不存在的顾客订单。
3. **三大范式（人话版）**：
   - 一范式：每个格子里只放一个值（别把 `三体,小王子` 塞进同一个格子）。
   - 二/三范式：每张表只描述**一件事**，别把顾客姓名、邮箱到处抄写重复存（下单瞬间需要冻结的快照价格除外！）。

**代码示例（升级我们的完整书店核心表）**
```sql
CREATE TABLE customers (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    city TEXT,
    registered_at TIMESTAMPTZ NOT NULL DEFAULT NOW()  -- 与 practice/bookstore_setup.sql 保持一致
);

CREATE TABLE orders (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(id), -- 外键：必须来自 customers
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'paid', 'shipped', 'cancelled')),
    total_amount NUMERIC(12, 2) NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 订单明细表（一个订单里买了好几本书：解决 orders 和 books 的多对多！）
CREATE TABLE order_items (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    order_id BIGINT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    book_id BIGINT NOT NULL REFERENCES books(id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(10, 2) NOT NULL CHECK (unit_price >= 0) -- 记下单时的成交价快照！
);
```

**新手常见坑 & 本课小练习**
- 坑：订单明细里不存 `unit_price`，以为以后连 `books.price` 就行——结果书一涨价，去年的历史账单全跟着变错了！**历史交易价格必须做快照存下来**。
- 练习：如果书店还要记录“每本书可能有多位作者，每位作者也写了多本书”，你应该新建哪两张表？

---

### 第 14 课：多表拼合 `JOIN`
- **标签**：全员必学｜难度：进阶｜建议用时：45 分钟

**大白话理解**
表拆干净了，查的时候怎么拼回来看？`JOIN` 就是根据两张表里相同的“暗号列”（比如 `orders.customer_id = customers.id`），把相关联的行横着拼在一起。

**核心知识点**
1. **5 种 `JOIN` 一句话分清**：
   - `INNER JOIN`：两边都对得上的才留下（交集）。
   - `LEFT JOIN`（**职场最常用！**）：左边表的行**全部保住**，右边没配上的地方填 `NULL`（例如：查“所有顾客和他们的订单”，没下过单的新顾客也不会丢）。
   - `RIGHT JOIN`：反过来保右边（一般换成 `LEFT JOIN` 更好读）。
   - `FULL OUTER JOIN`：两边全保住，配不上的各自填 `NULL`。
   - `CROSS JOIN`：笛卡尔积，左表每行配右表每行（小心行数爆炸！）。
   - **自连接**：一张表自己拼自己（例如查“每个员工和他的直属领导名字”）。

**代码示例**
```sql
-- 1. 查所有顾客以及他们的消费总额（没下过单的顾客也要显示 0！）
SELECT
    c.id,
    c.name,
    COUNT(o.id) AS 订单数,                          -- 注意用 o.id 而不是 *，否则没单也会数成 1！
    COALESCE(SUM(o.total_amount), 0) AS 总消费
FROM customers c
LEFT JOIN orders o
    ON c.id = o.customer_id
    AND o.status = 'paid'                           -- 过滤右边表条件放 ON 里，保住左表顾客！
GROUP BY c.id, c.name
ORDER BY 总消费 DESC;

-- 2. 查出“从来没下过单的顾客”（经典反连接写法）
SELECT c.id, c.name
FROM customers c
LEFT JOIN orders o ON c.id = o.customer_id
WHERE o.id IS NULL;
```

**新手常见坑 & 本课小练习**
- 坑 1：**在 `LEFT JOIN` 后，把右表的过滤条件写进 `WHERE`**（如 `WHERE o.status = 'paid'`），这会瞬间把 `LEFT JOIN` 退化成 `INNER JOIN`，没下单的顾客全被干掉！
- 坑 2：**数据膨胀/翻倍**：订单表（1 行）JOIN 明细表（3 行）后，`SUM(o.total_amount)` 会被加 3 遍！遇到一对多，务必**先分别聚合到同一粒度再 JOIN**。
- 练习：写一条 SQL，查出每笔已支付订单对应的“订单号、顾客名、书名、购买数量、单价”。

---

### 第 15 课：集合操作与子查询
- **标签**：全员必学｜难度：进阶｜建议用时：35 分钟

**大白话理解**
`JOIN` 是把两张表“横着拼”；**集合操作（`UNION`）**是把两份列数相同的结果“竖着叠”。**子查询**就是把一条查询结果当成一个临时数字或临时表格，塞进另一条查询里用。

**核心知识点**
1. **集合操作**：
   - `UNION ALL`：直接上下堆叠（**快，推荐首选**，保留重复行）。
   - `UNION`：上下堆叠并自动去重（多一步排序/哈希，慢一点）。
   - `INTERSECT`：找两份结果共有的行；`EXCEPT`：找第一份有但第二份没有的行。
2. **`IN` vs `EXISTS` 的关键区别**：
   - 当子查询里**可能出现 `NULL` 时，`NOT IN` 是著名的超级大坑**——只要名单里混进一个 `NULL`，`NOT IN` 整条查询会**直接返回空结果**！
   - 排查“存在/不存在”时，**强烈优先用 `EXISTS` / `NOT EXISTS`**。

**代码示例**
```sql
-- 1. 把价格高于平均价的书找出来（标量子查询）
SELECT title, price
FROM books
WHERE price > (SELECT AVG(price) FROM books);

-- 2. 用 EXISTS 找“至少卖出过 1 本的书”（语义清晰、不怕 NULL）
SELECT b.id, b.title
FROM books b
WHERE EXISTS (
    SELECT 1
    FROM order_items oi
    WHERE oi.book_id = b.id
);

-- 3. 竖向合并活跃名单（示例）
SELECT email FROM customers WHERE city = '上海'
UNION ALL
SELECT email FROM customers WHERE city = '北京';
```

**新手常见坑 & 本课小练习**
- 坑：忘记 `NOT IN` 遇到 `NULL` 会返回 0 行！记住：**防踩坑就用 `NOT EXISTS`**。
- 练习：用 `NOT EXISTS` 找出“从来没被卖出去过”的书。

---

### 第 16 课：让超长 SQL 变清晰（CTE 与递归查询）
- **标签**：全员必学｜难度：进阶｜建议用时：35 分钟

**大白话理解**
如果一个子查询里再套 3 层子查询，过三天你自己都看不懂了。**CTE（`WITH` 语句）**就像写做菜步骤：“先准备 `step1` 切好的菜，再炒 `step2`，最后端出来”。

**核心知识点**
1. **普通 CTE**：写清楚逻辑分层，顺便完美解决上一课说的“多表 JOIN 前先聚合防翻倍”。
2. **递归 CTE（`WITH RECURSIVE`）**：用来查“不知道有几层”的树形数据，比如公司组织架构、无限级商品分类、评论盖楼。结构永远是两段：**起点（锚点）** + `UNION ALL` + **往下找下一层**。

**代码示例**
```sql
-- 1. 用 CTE 清晰算出每个顾客的客单价（只算已支付订单）
WITH paid_orders AS (
    SELECT id, customer_id, total_amount
    FROM orders
    WHERE status = 'paid'
),
customer_stats AS (
    SELECT
        customer_id,
        COUNT(*) AS order_cnt,
        SUM(total_amount) AS total_spent
    FROM paid_orders
    GROUP BY customer_id
)
SELECT
    c.name,
    cs.order_cnt,
    ROUND(cs.total_spent / cs.order_cnt, 2) AS 客单价
FROM customer_stats cs
JOIN customers c ON c.id = cs.customer_id
ORDER BY 客单价 DESC;

-- 2. 递归查询：生成一个 1 到 10 的数字序列（理解递归机制）
WITH RECURSIVE nums AS (
    SELECT 1 AS n             -- 起点
    UNION ALL
    SELECT n + 1 FROM nums    -- 每次 +1
    WHERE n < 10              -- 停止条件！忘了写会死循环
)
SELECT * FROM nums;
```

**新手常见坑 & 本课小练习**
- 坑：写 `WITH RECURSIVE` 忘了加停止条件（或者真实数据里不小心有“A 的上级是 B，B 的上级又是 A”的环），导致无限循环。
- 练习：假设有一张 `categories(id, name, parent_id)` 分类表，思考怎么用递归 CTE 查出“科技”大类下的所有子分类。

---

### 第 17 课：窗口函数——数据分析与面试杀手锏
- **标签**：全员必学｜难度：进阶｜建议用时：60 分钟

**大白话理解**
`GROUP BY` 会把同一个组的 10 行数据**压扁成 1 行**，你看不到每一行原来的样子；**窗口函数（`OVER(...)`）**则非常神奇：**既保留每一行原来的细节，又能在旁边给你多算出一列“组内排名、累计金额、和上个月比涨了多少”！**

**核心知识点**
1. **基本语法**：`函数() OVER (PARTITION BY 按谁分组 ORDER BY 按谁排序)`。
2. **三大排名函数区别**（假设分数是 `100, 100, 90`）：
   - `ROW_NUMBER()`：`1, 2, 3`（强行分出先后，取每组 Top-N 最常用）
   - `RANK()`：`1, 1, 3`（并列占名额，跳号）
   - `DENSE_RANK()`：`1, 1, 2`（并列不跳号）
3. **错位函数**：`LAG(值, 1)` 看**上一行**（算环比/同比神器），`LEAD(值, 1)` 看**下一行**。
4. **累计与滑动平均**：`SUM(金额) OVER (ORDER BY 日期)` 算历史累计；`ROWS BETWEEN 6 PRECEDING AND CURRENT ROW` 算近 7 日滚动均值。

**代码示例**
```sql
-- 1. 求每位顾客消费金额最高的前 2 笔订单（经典分组 Top-N！）
WITH ranked AS (
    SELECT
        customer_id,
        id AS order_id,
        total_amount,
        ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY total_amount DESC, id ASC) AS rn
    FROM orders
    WHERE status = 'paid'
)
SELECT * FROM ranked WHERE rn <= 2;

-- 2. 每月销售额 + 环比上月增长额 + 累计销售额
WITH monthly AS (
    SELECT
        DATE_TRUNC('month', created_at)::DATE AS m,
        SUM(total_amount) AS revenue
    FROM orders
    WHERE status = 'paid'
    GROUP BY 1
)
SELECT
    m AS 月份,
    revenue AS 当月销售额,
    LAG(revenue) OVER (ORDER BY m) AS 上月销售额,
    revenue - LAG(revenue) OVER (ORDER BY m) AS 环比增减,
    SUM(revenue) OVER (ORDER BY m) AS 累计销售额
FROM monthly
ORDER BY m;
```

**新手常见坑 & 本课小练习**
- 坑：想直接在 `WHERE` 里写 `WHERE ROW_NUMBER() OVER (...) <= 2`——**不行！** 因为窗口函数在 `WHERE` 之后才执行，必须先包一层 CTE 或子查询再筛。
- 练习：按图书库存从多到少，给每本书同时打出 `ROW_NUMBER`、`RANK` 和 `DENSE_RANK`，观察如果有两本书库存一样时三者有何不同。

---

### 第 18 课：视图与实用高级 SQL 技巧
- **标签**：全员必学｜难度：进阶｜建议用时：30 分钟

**大白话理解**
一段 50 行的常用查询，每次都复制粘贴太蠢了。把它保存成 **视图（View）**，以后就能当成一张“虚拟表格”直接 `SELECT * FROM 视图名`。

**核心知识点**
1. **普通视图（`VIEW`）vs 物化视图（`MATERIALIZED VIEW`）**：
   - `VIEW`：只是存了一段 SQL 配方，**不占磁盘存数据**，每次查都现场算（数据永远最新）。
   - `MATERIALIZED VIEW`：把算好的结果**真存到硬盘里**（查起来飞快，适合做大报表），数据变了需要定期 `REFRESH MATERIALIZED VIEW` 刷新。
2. **`UPSERT`（有则更新、无则插入）**：PostgreSQL 的 `INSERT ... ON CONFLICT ... DO UPDATE`，在同步数据、更新计数器时极其好用。
3. **`GENERATE_SERIES`**：一秒钟生成连续日期（解决“某天没订单，图表上缺一天”的问题！）或几十万条测试数据。

**代码示例**
```sql
-- 1. 建一个常用报表视图
CREATE OR REPLACE VIEW v_paid_order_summary AS
SELECT c.name, o.id AS order_id, o.total_amount, o.created_at
FROM orders o
JOIN customers c ON c.id = o.customer_id
WHERE o.status = 'paid';

-- 2. UPSERT：如果 isbn 已存在就加库存，不存在就新插一本
-- 注意：practice/bookstore_setup.sql 为了配合软删除，给 isbn 建的是“部分唯一索引”，
-- 所以 ON CONFLICT 必须带上完全一致的 WHERE 条件！（若你的表是普通 isbn UNIQUE，可省略该 WHERE）
INSERT INTO books (title, isbn, price, stock)
VALUES ('三体', '9787536692930', 59.00, 10)
ON CONFLICT (isbn) WHERE deleted_at IS NULL AND isbn IS NOT NULL
DO UPDATE SET stock = books.stock + EXCLUDED.stock;

-- 3. 生成 2026 年 12 月每一天的完整日期列表
SELECT d::DATE AS day
FROM GENERATE_SERIES('2026-12-01'::DATE, '2026-12-31'::DATE, '1 day') AS d;
```

**新手常见坑 & 本课小练习**
- 坑：普通 `VIEW` 并不会让查询变快！嵌套 5 层大视图反而容易让性能变糟糕；需要加速报表时要用**物化视图**。
- 练习：用 `GENERATE_SERIES` 一键生成 1000 条虚拟数据，为后面测索引速度做好准备。

---

## 第四阶段：数据安全、并发与 PG 独门绝技（第 19–23 课）

### 第 19 课：事务与 ACID 铁律
- **标签**：全员必学｜难度：进阶｜建议用时：30 分钟

**大白话理解**
小明给小红转 100 元，数据库要做两步：① 小明余额 `-100`；② 小红余额 `+100`。如果第 ① 步刚做完突然停电，钱就凭空消失了！**事务（Transaction）**就是把这两步捆成“**要么全部成功，要么全部取消退回原样**”的一包操作。

**核心知识点**
1. **事务 3 个关键字**：`BEGIN`（开始）、`COMMIT`（确认提交，落袋为安）、`ROLLBACK`（反悔撤回，全部还原）。还有 `SAVEPOINT`（中途插个存档点，局部撤回）。
2. **ACID 四大特性（面试必考，用人话记）**：
   - **A（原子性 Atomicity）**：要么全成功，要么全失败（没有做一半）。
   - **C（一致性 Consistency）**：事务前后都满足规则（如总钱数不变、不能违反 `CHECK` 约束）。
   - **I（隔离性 Isolation）**：很多人同时开事务时，尽量互不干扰。
   - **D（持久性 Durability）**：只要 `COMMIT` 说成功了，哪怕下一秒拔电源，数据也不能丢（靠 WAL 日志保证）。
3. **PG 的厉害之处**：连 `CREATE TABLE`、`DROP TABLE`、`ALTER TABLE` 这些改表操作都能放进事务里回滚！（MySQL 不行哦。）

**代码示例**
```sql
BEGIN;

UPDATE accounts SET balance = balance - 100 WHERE id = 1;
UPDATE accounts SET balance = balance + 100 WHERE id = 2;

-- 假如发现中途出错了，执行下面这句就能把上面两步全部撤销：
-- ROLLBACK;

-- 确认无误，永久生效：
COMMIT;
```

**新手常见坑 & 本课小练习**
- 坑：敲了 `BEGIN;` 忘了 `COMMIT;` 或 `ROLLBACK;`，就去喝咖啡了——这叫“**空闲事务（idle in transaction）**”，它会一直占着锁、阻止数据库清理垃圾！另请务必读一下 **附录 D 补丁 1**（PG 事务里一句报错会让整个事务作废，与 MySQL 不同）。
- 练习：在练习表里开一个 `BEGIN;`，故意 `DELETE` 一行数据，再 `SELECT` 确认“看不到了”，然后敲 `ROLLBACK;`，再 `SELECT` 见证它起死回生！

---

### 第 20 课：多人同时改数据会不会乱？（隔离级别）
- **标签**：后端 / 运维重点，数分了解｜难度：进阶｜建议用时：35 分钟

**大白话理解**
一个店只有 1 个收银员很简单；100 个收银员同时算账、改库存，就可能互相看见“还没结完的半成品账”。**隔离级别**就是在“绝对不出错”和“大家别排队太久”之间做的折中档位。

**核心知识点**
1. **三种经典并发问题**：
   - **脏读（Dirty Read）**：读到了别人还没 `COMMIT`（后来还可能 `ROLLBACK` 撤回）的数据。**PG 里永远不会发生脏读！**
   - **不可重复读**：同一个事务里，前后两次查同一行，结果数值变了（因为别人刚提交了修改）。
   - **幻读**：同一个事务里，前后两次按条件查，突然多出或少了几行（别人刚提交了插入/删除）。
2. **PostgreSQL 的 3 个常用隔离级别**：

| 级别 | 特点 | 适合场景 |
| :--- | :--- | :--- |
| **`Read Committed`**（**PG 默认**） | 每条 SQL 只看开始前已提交的数据；吞吐高 | 绝大多数普通业务 |
| **`Repeatable Read`** | 整个事务拍一张“快照”，前后查结果一致（PG 在此级别也不会出现幻读！） | 导出财务对账报表 |
| **`Serializable`** | 效果等价于一个一个排队执行，最严格，但冲突报错时需代码重试 | 极高一致性的资金/抢号业务 |

**代码示例**
```sql
-- 在某个事务里临时提高隔离级别（例如生成严格一致的财务报表）
BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ;
SELECT SUM(total_amount) FROM orders WHERE status = 'paid';
-- 哪怕此时别人新下了 10 单，我再查一遍数字依然完全一致
SELECT COUNT(*) FROM orders WHERE status = 'paid';
COMMIT;
```

**新手常见坑 & 本课小练习**
- 坑：在 `Read Committed` 下先查余额发现够 100，再算新余额 `UPDATE SET balance = ...`，两个请求同时来就会扣成负数！正确做法是**原子更新**（`WHERE balance >= 100`）或加锁。
- 练习：开两个 `psql` 窗口（A 和 B），分别用默认级别和 `REPEATABLE READ` 模拟“A 改数据并提交，B 前后查两次”的区别。

---

### 第 21 课：锁机制与死锁排查
- **标签**：后端 / 运维必学｜难度：进阶｜建议用时：40 分钟

**大白话理解**
试衣间一次只能进一个人，这就叫**锁（Lock）**。如果两个人同时抢最后一件衣服，数据库会给这行数据上锁让第二个人等一会儿。**死锁（Deadlock）**就是：A 抓着筷子等 B 的勺子，B 抓着勺子等 A 的筷子，谁也不放手！

**核心知识点**
1. **锁的粒度**：表锁（整家店关门）、行锁（只锁“三体”这一行，并发高）。PG 里普通 `SELECT` **不加行锁**，所以读和写一般不打架！
2. **乐观锁 vs 悲观锁**：
   - **悲观锁**：总觉得有人会抢，先用 `SELECT ... FOR UPDATE` 锁住再改。
   - **乐观锁**：不提前锁，给表加个 `version` 版本号，更新时判断 `WHERE id = 1 AND version = 5`，没别人改过才成功。
3. **`SKIP LOCKED` 神器**：多台机器同时抢任务队列时，谁被锁住了直接跳过拿下一条，不排队、超快！
4. **死锁怎么办**：PG 会自动检测死锁，主动杀掉其中一个事务并报 `deadlock detected`。**预防死锁的头号法则**：所有业务代码**按固定顺序**（比如一律按 `id` 从小到大）去锁多行数据！

**代码示例**
```sql
-- 1. 悲观锁安全扣库存（防止超卖）
BEGIN;
SELECT stock FROM books WHERE id = 1 FOR UPDATE;
-- （程序检查 stock >= 1 后再扣）
UPDATE books SET stock = stock - 1 WHERE id = 1 AND stock >= 1;
COMMIT;

-- 2. 多工人抢任务队列（跳过别人正在处理的任务）
SELECT id, payload
FROM jobs
WHERE status = 'pending'
ORDER BY id
LIMIT 1
FOR UPDATE SKIP LOCKED;
```

**新手常见坑 & 本课小练习**
- 坑：在线上高峰期执行某些改表操作（如加 `NOT NULL` 无优化或 `ALTER` 类型）会拿最高级别的**表锁**，把全站所有读写全堵死。第 51 课会专门教无痛改表。
- 练习：开两个 `psql` 窗口，A 锁 `id=1` 再去锁 `id=2`，B 反过来先锁 `id=2` 再去锁 `id=1`，亲眼看一次 `deadlock detected` 报错！

---

### 第 22 课：账号权限与安全底线
- **标签**：全员必学｜难度：进阶｜建议用时：35 分钟

**大白话理解**
千万别让所有程序、实习生、分析工具都用最高权限的 `postgres` 超级管理员连库——就像别把公司保险柜钥匙发给所有人。另外，**SQL 注入**是黑客最古老也最致命的攻击手段，每个人都必须懂怎么防。

**核心知识点**
1. **最小权限原则**：
   - 给数据分析师建**只读账号**（只能 `SELECT`）。
   - 给业务程序建专用账号（只能读写它自己那张表，不能随便 `DROP` 删库）。
2. **`pg_hba.conf`**：PostgreSQL 门口的“保安登记册”，决定哪个 IP、用哪个账号、用哪种验证方式才能进门（密码推荐 `scram-sha-256`；**PG 18+ 已原生支持 OAuth 2.0 认证**，方便对接现代单点登录）。
3. **行级安全（RLS）**：可以做到“同一个账号查同一张表，北京经理只能看见北京的行，上海经理只能看见上海的行”。
4. **防 SQL 注入（保命铁律）**：
   - 坏写法：用字符串拼接把用户输入的 `name` 直接塞进 SQL 里。黑客输入 `' OR '1'='1`，就能把所有用户密码全拖走甚至删库！
   - 正确写法：**永远使用参数化查询（Prepared Statement）**，让数据库把用户输入纯当“文字内容”，绝不当“SQL 指令”。

**代码示例**
```sql
-- 1. 创建一个只读账号给数据分析同事
CREATE ROLE analyst_reader LOGIN PASSWORD '请换成强密码!';
GRANT CONNECT ON DATABASE bookstore TO analyst_reader;
GRANT USAGE ON SCHEMA public TO analyst_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO analyst_reader;
-- 让以后新建的表也自动给它只读权限
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO analyst_reader;
```
```python
# 防 SQL 注入对比（Python 示例）
# ❌ 危险！绝不要这样拼字符串：
# cursor.execute(f"SELECT * FROM users WHERE name = '{user_input}'")

# ✅ 安全！使用参数化占位符：
cursor.execute("SELECT * FROM users WHERE name = %s", (user_input,))
```

**新手常见坑 & 本课小练习**
- 坑：为了图省事，在 `pg_hba.conf` 里把验证方式改成 `trust`（免密直登）并暴露在公网——几小时内就会被黑客勒索删库！
- 练习：试着创建一个只读账号 `ro_user`，用它连进 `bookstore` 后尝试 `SELECT`（应该成功）和 `DELETE`（应该被拒绝报 `permission denied`）。

---

### 第 23 课：PostgreSQL 独门特色武器
- **标签**：全员必学｜难度：进阶｜建议用时：35 分钟

**大白话理解**
为什么这几年越来越多公司爱用 PostgreSQL？因为它就像数据库里的“瑞士军刀”：不光表格强，还能顺手干**文档库、搜索引擎、地图库、AI 向量库**的活！

**核心知识点**
1. **`JSONB`（灵活存扩展属性）**：比如电商里手机有“屏幕尺寸”，衣服有“尺码颜色”，不用建 100 列，直接把动态属性塞进 `JSONB` 列，还能给它建 **GIN 索引**查得飞快！
2. **数组 `ARRAY` & 范围 `RANGE`**：直接存 `tags TEXT[]`，或用 `TSTZRANGE` 存会议室预订时间段并自动防撞车！
3. **内置全文检索（`tsvector`）**：不用另外搭搜索引擎也能做关键词搜索。
4. **三大王牌扩展（Plug-ins）**：
   - `pg_trgm`：中文/英文模糊搜索 `%关键词%` 加速神器。
   - `PostGIS`：全世界最强的开源地图/地理空间扩展（外卖附近 3 公里商家全靠它）。
   - `pgvector`：存 AI 向量，做大模型知识库问答（RAG），**第 69 课会实战！**

**代码示例**
```sql
-- 1. JSONB 操作实战（IF NOT EXISTS 避免在已跑过 bookstore_setup.sql 时重复建列报错）
ALTER TABLE books ADD COLUMN IF NOT EXISTS extra JSONB DEFAULT '{}'::JSONB;
UPDATE books SET extra = '{"pages": 302, "tags": ["科幻", "雨果奖"]}'::JSONB
WHERE title = '三体';

-- 查出 JSONB 里页数大于 200 的书（->> 取成文字，-> 取成 JSON）
SELECT title, extra->>'pages' AS 页数
FROM books
WHERE (extra->>'pages')::INT > 200;

-- 2. 查看数据库有哪些可用的扩展（需要超级用户）
SELECT name, installed_version FROM pg_available_extensions LIMIT 10;
```

**新手常见坑 & 本课小练习**
- 坑：偷懒把**所有核心字段**（如订单金额、用户 ID）都塞进一个大 `JSONB` 里不拆列——这样丢了类型约束，统计和优化都变难。原则：**稳定核心字段用普通列，多变的附加属性用 `JSONB`**。
- 练习：给《小王子》添加 `extra` JSON 信息（页数、语言），再用 `->>` 把它查出来。

---

## 第五阶段：底层原理与性能调优（第 24–29 课）

### 第 24 课：数据库内部长什么样？
- **标签**：后端 / 运维必学，数分了解｜难度：中高｜建议用时：35 分钟

**大白话理解**
把 PostgreSQL 想象成一家大厨房：硬盘是地下室冷库（容量大但拿取慢），内存是厨师手边的操作台（小但拿取飞快），**WAL 日志**是“先记一笔小本本再干活”的防丢草稿纸。

**核心知识点**
1. **进程模型**：每进来一个客户端连接，PG 就派一个独立的**后台服务进程**专门服务它（所以连接数不能无限制开！）。
2. **`Shared Buffers`（共享内存缓存区）**：常用数据先读进这里，下次查直接从内存拿，比读硬盘快成千上万倍。
3. **WAL（预写日志，Write-Ahead Logging）**：修改数据前，**先顺序写一行变更日志到 WAL 并落盘**，再去慢慢改硬盘里的数据页。就算突然断电，重启后照着 WAL 重放一遍，数据一分不丢！同时它也是“主从复制”和“时光倒流恢复”的基石。
   - **PG 18+ 性能飞跃：异步 I/O（AIO）**：通过 `io_method`（如 `worker` 或 Linux `io_uring`）允许一次发出多笔并发读盘请求，`Seq Scan`、Bitmap 扫描和 `VACUUM` 明显提速！
4. **数据页（Page，默认 8KB）**：PG 把表和索引切成一块块 8KB 的小格子存在硬盘里，一行数据叫一个 **Tuple（元组）**。

**命令示例（亲眼看看数据库文件放哪）**
```sql
-- 查看 PostgreSQL 数据目录在硬盘上的位置
SHOW data_directory;

-- 查看当前 books 表的物理文件大小
SELECT
    pg_size_pretty(pg_relation_size('books')) AS 纯表大小,
    pg_size_pretty(pg_total_relation_size('books')) AS 含索引总大小;
```

**新手常见坑 & 本课小练习**
- 坑：以为内存越大越好、把 100% 内存全配给 `shared_buffers`——别忘了操作系统本身也需要内存做文件系统缓存（一般建议给机器总内存的 25% 左右）。
- 练习：在你的库里跑一下 `SHOW data_directory;`，去看看你表占了多少 KB。

---

### 第 25 课：PG 灵魂机制——MVCC 与“表膨胀”
- **标签**：后端 / 运维必学（面试超高频！）｜难度：中高｜建议用时：45 分钟

**大白话理解**
如果老师正在改一篇文章，同时 10 个学生要看这篇文章，怎么办？PG 的办法超级聪明：**不直接在原稿上涂改，而是复印一份新版本写上修改，旧版本暂时留给正在看的学生读！** 这就是 **MVCC（多版本并发控制）**。

**核心知识点**
1. **隐藏的“版本号”列**：PG 的每一行其实都偷偷带着 `xmin`（谁创建了这个版本）和 `xmax`（谁删/改掉它了）。你的事务开始时拍一张快照，只看自己“有资格看到”的那一版——所以**读和写互不阻塞！**
2. **副作用：死元组与表膨胀（Bloat）**：`UPDATE` 一次其实等于“**标记旧行作废 + 新插一行**”。如果一张表每天更新 100 万次，旧行垃圾（死元组）会越积越多，表文件越来越“虚胖”，查起来变慢。
3. **扫地阿姨 `VACUUM` / `AUTOVACUUM`**：
   - 普通 `VACUUM`（自动后台跑）：把死元组标记成“**以后新数据可以覆盖复用**”，不锁表，**但不会把文件体积缩回给操作系统**。
   - `VACUUM FULL`：彻底把表重新搬家压实、缩回硬盘空间，**但会拿独占表锁堵死全站读写！线上慎用！**
   - **在线去膨胀方案**：PG 18 及更早版本常用第三方 **`pg_repack`**；**PostgreSQL 19（2026-11 发布）已内置原生 `REPACK (CONCURRENTLY)`**（支持在线重建回收空间，但表需有主键/复制标识，且需留意对重排前已开启的长快照事务的影响！另外 PG 19 的 `AUTOVACUUM` 还支持了并行索引清理与任务优先级打分）。

**代码示例**
```sql
-- 1. 偷看每行隐藏的 xmin / xmax 和物理位置 ctid
SELECT ctid, xmin, xmax, id, title, price FROM books;

-- 2. 查看哪些表垃圾（死元组）最多，需要关注 autovacuum
SELECT
    relname AS 表名,
    n_live_tup AS 活行数,
    n_dead_tup AS 死行数,
    last_autovacuum AS 上次自动清理时间
FROM pg_stat_user_tables
ORDER BY n_dead_tup DESC;
```

**新手常见坑 & 本课小练习**
- 坑：面试问“为什么 `DELETE` 删了 90% 的数据，磁盘空间却没降？”——标准答案：MVCC 下只是标记为死元组，普通 `VACUUM` 只让内部可复用，不返还空间给操作系统。
- 练习：连续对同一本书 `UPDATE` 3 次，每次前后查一次它的 `ctid` 和 `xmin`，亲眼见证“原地改数据其实是生出新版本”！

---

### 第 26 课：索引——给数据库装“书本目录”
- **标签**：全员必学（面试第一高频！）｜难度：中高｜建议用时：50 分钟

**大白话理解**
一本 1000 页的词典，没有目录你就得从第 1 页翻到第 1000 页（**全表扫描**）。**索引（Index）**就是词典开头的拼音目录：顺着目录 3 步就能找到那一页！代价是：**每次加新词（写入/更新）时，你得多花点时间顺手更新目录**。

**核心知识点**
1. **PG 常用 5 种索引**：
   - **B-Tree**（默认，占 90%）：查 `=`、`<`、`>`、`BETWEEN`、`ORDER BY`、前缀模糊 `'abc%'`。
   - **GIN**：查 `JSONB` 内部、数组包含、全文检索、`pg_trgm` 模糊搜索 `'%abc%'`。
   - **GiST**：地图空间（PostGIS）、时间范围不重叠查询。
   - **BRIN**：超轻量！专治“几十亿行按时间递增”的日志/流水表。
   - **Hash**：只支持纯等值 `=`（平时直接用 B-Tree 就很强）。
2. **联合索引最左匹配原则**：建了 `(city, age)` 的索引，查 `WHERE city='北京' AND age=20` 或 `WHERE city='北京'` **都能用上**；但单独查 `WHERE age=20` 通常**用不上**（就像按“姓+名”排的电话本，只知道“名”没法快速翻！）。
   - **PG 18+ 新进化：B-Tree Skip Scan（跳跃扫描）**：当最左列取值很少（比如 `gender` / `status`）且没写在 `WHERE` 里时，优化器有机会自动“跳过”前导列仍用上联合索引——面试答完传统最左匹配再补这一句，非常加分！
3. **进阶好招**：**部分索引**（只给 `status = 'pending'` 的少量行建索引，省空间飞快！）、**覆盖索引**（`INCLUDE (...)`，避免再回表查原数据）、**表达式索引**（对 `LOWER(email)` 建索引）。
4. **索引失效常见原因**：
   - 对索引列包了一层函数或做计算（如 `WHERE LOWER(email) = ...` 或 `WHERE price + 1 > 50`）；
   - 前导通配符模糊查（`LIKE '%SQL%'`——用 `pg_trgm` GIN 可破）；
   - 隐式类型转换（字符列存 `'123'` 却拿数字 `123` 去比）；
   - 表太小或命中率太高（比如查出占全表 80% 的行，数据库觉得直接翻完整本反而更快！）。

**代码示例**
```sql
-- 1. 普通 B-Tree 索引
CREATE INDEX idx_orders_customer_created ON orders(customer_id, created_at DESC);

-- 2. 部分索引（只给待支付订单建索引，体积极小）
CREATE INDEX idx_orders_pending ON orders(created_at) WHERE status = 'pending';

-- 3. JSONB 的 GIN 索引
CREATE INDEX idx_books_extra_gin ON books USING GIN (extra);

-- 4. 线上生产环境建索引必加 CONCURRENTLY（不锁表阻塞写入！）
CREATE INDEX CONCURRENTLY idx_books_price ON books(price);
```

**新手常见坑 & 本课小练习**
- 坑：以为索引建得越多越好，一张表建 20 个索引，结果每次 `INSERT`/`UPDATE` 慢成乌龟！索引要**精准按高频查询建**。另推荐阅读 **附录 D 补丁 4 & 5**（软删除部分唯一索引、`pg_trgm` 中文模糊搜索加速）。
- 练习：给 `books(price)` 建个普通索引，思考为什么 `WHERE price * 2 > 100` 无法直接用上它，该怎么改写 SQL？（答案：`WHERE price > 50`）。

---

### 第 27 课：读懂执行计划 `EXPLAIN ANALYZE`
- **标签**：后端 / 运维必学，数分推荐｜难度：中高｜建议用时：45 分钟

**大白话理解**
SQL 跑得慢，千万别靠猜！在 SQL 前面加上 **`EXPLAIN ANALYZE`**，PostgreSQL 就会真正跑一遍，然后把它的“**行动路线图 + 每一步花了几毫秒 + 扫了多少行**”一五一十交代清楚。

**核心知识点**
1. **`EXPLAIN` vs `EXPLAIN ANALYZE`**：
   - `EXPLAIN`：只看不跑（预测计划），安全。
   - `EXPLAIN (ANALYZE, BUFFERS)`：**真的会执行一次**，能看到真实耗时和内存/磁盘读取（注意：测 `DELETE`/`UPDATE` 时务必包在 `BEGIN; ... ROLLBACK;` 里！）。
2. **4 种常见扫表方式**：
   - `Seq Scan`（顺序全表扫）：表小的时候很快；百万行表出现这个通常要报警！
   - `Index Scan`：先查目录，再回原表拿完整行。
   - `Index Only Scan`：目录里就有全部要的列，连原表都不用翻，**最快！**
   - `Bitmap Index Scan`：命中行数适中时，先打包记录位置再批量去翻页。
3. **3 种表拼接（Join）算法**：
   - `Nested Loop`：外层一行行去内层找（适合小表配大表有索引）。
   - `Hash Join`：把小表做成哈希表放内存，再扫大表匹配（大表无索引等值关联主力）。
   - `Merge Join`：两表都按连接键排好序了，双指针齐步扫。
4. **排查口诀**：从**缩进最深处**往外看，专抓 **`actual time` 最大**、**`Rows Removed by Filter` 极多**、以及 **`estimated rows` 和 `actual rows` 差十倍以上**的地方！

**代码示例**
```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, title, price
FROM books
WHERE price > 50;
```

**新手常见坑 & 本课小练习**
- 坑：一看到 `Seq Scan` 就以为 SQL 写错了——如果表只有 50 行，全表扫本来就比查索引更快，数据库选得很聪明！
- 练习：用 `GENERATE_SERIES` 造一张 20 万行的测试表，分别在**建索引前**和**建索引后**跑 `EXPLAIN ANALYZE` 查单条记录，对比耗时从几十毫秒变成 `0.05 ms` 的爽感！

---

### 第 28 课：慢查询排查与 SQL 调优实战
- **标签**：后端 / 运维必学，数分推荐｜难度：中高｜建议用时：40 分钟

**大白话理解**
一个线上系统突然变卡，往往不是所有 SQL 都慢，而是那 **1~2 条“害群之马” SQL** 把 CPU 或硬盘吃光了。这节课教你一套标准抓鬼流程。

**核心知识点**
1. **用 `pg_stat_statements` 抓最慢排行榜**：开启这个官方扩展后，它会自动统计每条 SQL 总共耗了多少时间、平均多慢、调用多少次，一眼揪出真凶。
2. **更新统计信息 `ANALYZE`**：如果优化器估算行数离谱（导致选错 Join 算法），手动 `ANALYZE 表名;` 刷新它对数据分布的认知。
3. **3 个最常见的性能杀手与解法**：
   - **深分页（`OFFSET 1000000`）** → 改用**游标分页（Keyset Pagination）**：记住上一页最后一条的 `id`，下一页直接 `WHERE id > 上页最后id ORDER BY id LIMIT 20`！
   - **N+1 查询问题**（先查 100 个订单，再在循环里查 100 次顾客）→ 改成 1 次 `JOIN` 或 `WHERE id = ANY(...)`。
   - **逐行 `INSERT` 一万次** → 改批量多值 `INSERT` 或用 `COPY`。

**代码示例**
```sql
-- 1. 深分页改游标分页（哪怕翻到第 100 万条，依然毫秒级！）
-- ❌ 慢：SELECT id, title FROM books ORDER BY id LIMIT 20 OFFSET 1000000;
-- ✅ 快（假设上一页最后一条 id 是 1000000）：
SELECT id, title
FROM books
WHERE id > 1000000
ORDER BY id
LIMIT 20;

-- 2. 查看 pg_stat_statements 里总耗时最高的 5 条 SQL（需提前开启该扩展）
SELECT calls, ROUND(mean_exec_time::NUMERIC, 2) AS avg_ms, query
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 5;
```

**新手常见坑 & 本课小练习**
- 坑：优化只看“单次耗时”，忘了看“调用次数”！一条每次 5ms 但每秒跑 5000 次的 SQL，比每天半夜跑 1 次耗时 30 秒的报表更伤服务器！
- 练习：把 `OFFSET 100000` 改成游标分页，在 20 万行测试表上用 `EXPLAIN ANALYZE` 实测速度差距。

---

### 第 29 课：大表治理与核心参数直觉
- **标签**：后端 / 运维必学｜难度：中高｜建议用时：40 分钟

**大白话理解**
当一张订单日志表涨到几亿行、几百 GB 时，删老数据慢、建索引慢、备份也慢。**分区表**就是把这本“砖头厚的大书”，按月份拆成“1 月分册、2 月分册、3 月分册”。

**核心知识点**
1. **声明式分区（3 种切法）**：
   - `RANGE`（**最常用**）：按时间范围（如每月一张子表）或 ID 范围。
   - `LIST`：按固定类别（如按地区 `华东`、`华北`）。
   - `HASH`：按哈希打散（均匀分摊）。
   好处：查上月数据时 PG 自动跳过其他月份（**分区裁剪**）；清理 3 年前老数据时直接 `DROP TABLE` 那个旧分册，一秒完成不膨胀！
2. **5 个最关键的性能参数（知道调什么的直觉即可）**：
   - `shared_buffers`：给 PG 当数据缓存的内存（常用起手值：总内存的 25%）。
   - `effective_cache_size`：告诉优化器“算上系统缓存大概有多少内存能帮你”（常用：总内存的 50%~75%）。
   - `work_mem`：单次排序/哈希能用多少内存（别设太大，否则并发一多会爆内存！）。
   - `maintenance_work_mem`：建索引、`VACUUM` 用的内存，可设大点加速维护。
   - `max_connections`：允许同时连多少个客户端（别瞎开几千，搭配 `PgBouncer` 连接池更好！）。

**代码示例**
```sql
-- 按月份切分的日志分区表
CREATE TABLE access_logs (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY,
    user_id BIGINT,
    created_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (id, created_at)   -- 注意：分区表的主键/唯一键必须包含分区键！
) PARTITION BY RANGE (created_at);

-- 创建 2026 年 12 月的分册
CREATE TABLE access_logs_2026_12 PARTITION OF access_logs
    FOR VALUES FROM ('2026-12-01') TO ('2027-01-01');
```

**新手常见坑 & 本课小练习**
- 坑：别把几万行的小表也拿去分区，反而增加规划开销。一般单表到**几千万行 / 数十 GB 以上**才认真考虑分区。
- 练习：在你的本机跑 `SHOW shared_buffers; SHOW work_mem; SHOW max_connections;`，看看默认配置是多少。

---

## 第六阶段：数据分析师 / BI 实战包（第 30–35 课）

### 第 30 课：Excel 进阶衔接
- **标签**：数据分析必学｜难度：入门｜建议用时：30 分钟

**大白话理解**
就算你 SQL 写得再溜，老板还是常常想要一个“发过去就能点开看”的 Excel 表格。正确姿势是：**用 SQL 从几百万行里算好、汇总成几千行干净结果，再导出到 Excel 做二次整理和展示**。

**核心知识点**
1. **必会 4 个函数**（附书店例子）：
   - `SUMIFS`（多条件求和）：`=SUMIFS(D2:D100, B2:B100, "上海", C2:C100, "paid")`
   - `COUNTIFS`（多条件计数）：统计上海已支付订单数
   - `IF` / `IFERROR`（条件与防报错）：`=IFERROR(E2/F2, 0)` 防止除零出现 `#DIV/0!`
   - `XLOOKUP`（升级版查找匹配，比 `VLOOKUP` 更好用）：`=XLOOKUP(A2, 书表!A:A, 书表!B:B, "未找到")`
2. **数据透视表 30 秒操作法**：选中数据区域 → “插入 → 数据透视表” → 把“城市/月份”拖到行，“商品类目”拖到列，“实付金额”拖到值，立刻出交叉汇总表。
3. **CSV 防乱码打开技巧**：带中文的 UTF-8 CSV 如果双击直接变乱码，用 Excel 的“数据 → 从文本/CSV 导入 → 编码选 `65001: UTF-8`”就能完美打开！
4. **条件格式与冻结窗格**：给亏损/下降标红、上涨标绿；冻结首行表头方便老板向下滚动看数。

**新手常见坑 & 本课小练习**
- 坑：用 Excel 直接硬打开 200 万行的 CSV——超过 104 万行会被直接截断丢数据且卡死！大活交给 PostgreSQL 干。
- 练习：从 `books` 或 `orders` 导出一份 CSV，用 Excel 的“从文本/CSV”正确打开并插一张简单透视表。

---

### 第 31 课：统计学零基础入门
- **标签**：数据分析必学｜难度：入门～进阶｜建议用时：40 分钟

**大白话理解**
你和马云的“平均资产”都上千亿，但这显然骗人！统计学就是教你**看穿数字假象，不被老板或直觉忽悠**的防身术。

**核心知识点**
1. **描述数据 4 件套**：
   - **均值 vs 中位数**：有极少数土豪/异常大值时，**看中位数**更真实！
   - **分位数（P50 / P90 / P99）**：比如接口耗时“P99 = 500ms”，意思是 99% 的用户都在半秒内打开了，只有最倒霉的 1% 超过半秒。
   - **标准差**：衡量数据“散不散、稳不稳定”。
2. **相关性 ≠ 因果关系**：夏天冰淇淋卖得多，同时溺水事故也多——难道是吃冰淇淋导致溺水吗？不是，背后共同的原因是“天气热”！
3. **A/B 测试直觉**：想证明“新版红按钮比旧版蓝按钮更能让人下单”，把用户**随机分成两拨**同时测，再用统计检验确认差距不是碰巧运气好（关注 **p 值** 与 **样本量**）。

**代码示例（用 PG 一句算出均值、中位数和 P90）**
```sql
SELECT
    ROUND(AVG(total_amount), 2) AS 平均订单额,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY total_amount) AS 中位数,
    PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY total_amount) AS P90分位
FROM orders
WHERE status = 'paid';
```

**新手常见坑 & 本课小练习**
- 坑：A/B 测试只跑了半天、每组才 30 个人，看到转化率高 2% 就拍板全量上线——样本量太小，纯粹可能是随机波动！
- 练习：思考如果公司给客服算绩效，发现“平均响应时间”很好看，但用户骂声一片，你可能该补充看哪个指标？（提示：P95/P99 分位和最大值）。

---

### 第 32 课：业务指标与分析思维
- **标签**：数据分析必学｜难度：进阶｜建议用时：40 分钟

**大白话理解**
会写 SQL 只是“取数工具人”；懂业务指标，才能升级成“**老板离不开的数据分析师**”。

**核心知识点**
1. **电商/产品 6 个核心指标**：
   - **GMV**（成交总额，含未付款/退款前需看口径）、**实付净额**
   - **DAU / MAU**（日活 / 月活用户数）
   - **转化漏斗**：浏览 → 加购 → 下单 → 支付，看哪一步流失最惨
   - **留存率**：今天新注册的 100 个人，明天还来几个（次日留存）、第 7 天还来几个（7 日留存）
   - **复购率**：买过 2 次及以上的顾客 ÷ 下过单的总顾客
   - **客单价**：总实付金额 ÷ 订单数
2. **RFM 用户分层（超经典！）**：按 **R**（最近一次下单距今几天）、**F**（买了多少次）、**M**（花了多少钱）把客户分成“高价值忠实老客”、“快流失的重点客”、“新客”等，方便运营精准发券。

**代码示例（用 SQL 算核心复购率）**
```sql
WITH buyer_orders AS (
    SELECT customer_id, COUNT(*) AS cnt
    FROM orders
    WHERE status = 'paid'
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS 下单顾客数,
    COUNT(*) FILTER (WHERE cnt >= 2) AS 复购顾客数,
    ROUND(100.0 * COUNT(*) FILTER (WHERE cnt >= 2) / NULLIF(COUNT(*), 0), 2) AS 复购率百分比
FROM buyer_orders;
```

**新手常见坑 & 本课小练习**
- 坑：分母忘了防 `0`（直接除可能报错 `division by zero`）。**养成好习惯：分母包一层 `NULLIF(分母, 0)`**！
- 练习：写 SQL 分别算出每个城市的“订单数、下单人数、客单价”。

---

### 第 33 课：Python 零基础实用入门
- **标签**：数分 / 后端必学｜难度：入门｜建议用时：45 分钟

**大白话理解**
Python 是一门读起来几乎像英语的编程语言，是数据分析和 AI 领域的绝对霸主，也特别适合零基础入门写后端。

**核心知识点**
1. **安装与运行**（截至 2026 年 12 月最新为 **Python 3.15**，UTF-8 已成默认编码；3.12–3.14 也完全兼容）：
   - **Windows**：去 python.org 安装（**务必勾上 `Add python.exe to PATH`**！）；用 `python --version` 验证。
   - **macOS**：去 python.org 安装或 `brew install python`；常用 `python3 --version` 验证。
   - **Linux**（Ubuntu/Debian）：`sudo apt install -y python3 python3-venv python3-pip`（RHEL/Rocky 用 `dnf`）；用 `python3 --version` 验证。
   - **小贴士**：下面示例里的 `python`，在部分 Mac/Linux 上如果提示找不到，直接换成 `python3`（虚拟环境激活后，里面统一都叫 `python` 和 `pip`！）。
2. **6 个最核心积木**：
   - **变量**：给数据贴标签 `price = 59`
   - **类型**：整数 `int`、小数 `float`、文字 `str`、布尔 `bool`、空值 `None`
   - **列表（`list`）**：一排按顺序放的东西 `['三体', '小王子']`
   - **字典（`dict`）**：成对的“名字: 值” `{'title': '三体', 'price': 59}`（长得几乎跟 JSON 一模一样！）
   - **判断与循环**：`if / elif / else` 和 `for`
   - **函数（`def`）**：把常用几行代码打包起个名字反复用

**代码示例**
```python
books = [
    {"title": "三体", "price": 59},
    {"title": "小王子", "price": 35},
    {"title": "百年孤独", "price": 68},
]

def calc_discount(price, rate=0.8):
    return round(price * rate, 2)

for b in books:
    if b["price"] >= 50:
        print(f"{b['title']} 折后价: {calc_discount(b['price'])} 元")
```

**新手常见坑 & 本课小练习**
- 坑：Python **靠缩进（通常是 4 个空格）区分代码块**，别乱混 Tab 和空格；改完 `.py` 文件记得保存（Win/Linux `Ctrl+S`、Mac `Cmd+S`）再运行！
- 练习：把上面的代码存成 `practice.py` 在终端跑 `python practice.py`，再自己加一本书并算出所有书的总价。

---

### 第 34 课：Python + PostgreSQL + `pandas` 联动
- **标签**：数据分析必学｜难度：进阶｜建议用时：45 分钟

**大白话理解**
**`pandas`** 就是“代码版超级 Excel”：能把 PostgreSQL 里几百万行的数据直接读进来清洗、算分组、画图表，而且下次有新数据时，重新跑一遍脚本 3 秒搞定！

**核心知识点**
1. **用虚拟环境管理包（三平台对照）**：先 `python -m venv .venv`（Mac/Linux 也可用 `python3 -m venv .venv`），把不同项目的库隔离开不打架：
   - **Windows PowerShell**：`.\.venv\Scripts\Activate.ps1`（若提示禁止运行脚本，用 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` 或改用 `.venv\Scripts\activate.bat`）
   - **macOS / Linux**：`source .venv/bin/activate`
   - *（进阶选修）*：2026 年 Python 社区也常使用超快的 **`uv`**（一键替代 `venv` + `pip`），入门先会上面的标准做法即可。
2. **常用组合**：`psycopg`（PostgreSQL 官方推荐的新驱动）+ `sqlalchemy` + `pandas`。
3. **典型工作流**：SQL 负责粗筛和聚合 → `pd.read_sql` 拉成 `DataFrame`（表格对象）→ 处理缺失值/异常值 → 导出 Excel 或画图（`matplotlib`）。

**代码示例**
```bash
# 激活虚拟环境后，三平台安装命令完全一致：
pip install "psycopg[binary]" sqlalchemy pandas matplotlib openpyxl

# 临时设置环境变量（绝不把真实密码写死提交到 Git！）：
# Windows PowerShell: $env:DATABASE_URL="postgresql+psycopg://postgres:你的密码@localhost:5432/bookstore"
# macOS / Linux:      export DATABASE_URL="postgresql+psycopg://postgres:你的密码@localhost:5432/bookstore"
```
```python
import os
import pandas as pd
from sqlalchemy import create_engine

# 从环境变量读取连接串（绝不把真实密码写死提交到 Git！）
db_url = os.getenv("DATABASE_URL", "postgresql+psycopg://postgres:你的密码@localhost:5432/bookstore")
engine = create_engine(db_url)

sql = "SELECT id, title, price, stock FROM books WHERE is_on_sale = true"
df = pd.read_sql(sql, engine)

print(df.head())                        # 看前 5 行
df["inventory_value"] = df["price"] * df["stock"]
df.to_excel("books_report.xlsx", index=False)  # 一键导出 Excel！
```

**新手常见坑 & 本课小练习**
- 坑：别把数据库里 5000 万行原封不动拉进 Python 内存里再算 `SUM`——重体力活先让 SQL 干完，Python 专注建模、清洗和画图。
- 练习：用这段代码把你的 `books` 表导出成一个真正的 `books_report.xlsx`，看看是不是比手工导 CSV 更爽！

---

### 第 35 课：BI 可视化看板与分析报告
- **标签**：数据分析必学｜难度：进阶｜建议用时：35 分钟

**大白话理解**
老板没有耐心看你密密麻麻的表格。**BI 工具**（如开源免费的 **Metabase**、微软 **Power BI**、**Tableau**、国内常见的 **帆软 FineBI**）可以直连 PostgreSQL，把 SQL 结果变成能点、能筛选、自动刷新的折线图和柱状图大屏！

**核心知识点**
1. **怎么选图不翻车**：
   - 看**时间趋势** → 折线图
   - 比**不同类别大小** → 柱状图 / 条形图
   - 看**构成占比**（不超过 5 类）→ 饼图（类太多别用饼图，改条形图！）
   - 看**两个数值之间的关系** → 散点图
   - 看**一步步流失** → 漏斗图
2. **3 分钟在本地跑起免费开源看板 Metabase**（Windows/Mac 装 **Docker Desktop**，Linux 装 **Docker Engine**）：
```bash
# Windows PowerShell / macOS：
docker run -d -p 3000:3000 --name metabase metabase/metabase:latest

# Linux（加上 --add-host 才能在容器里用 host.docker.internal 连宿主机 PG）：
docker run -d -p 3000:3000 --add-host=host.docker.internal:host-gateway --name metabase metabase/metabase:latest
# 浏览器打开 http://localhost:3000，按向导添加 PostgreSQL 数据源，Host 填 host.docker.internal！
```
3. **一页纸分析报告黄金结构（结论先行！）**：
   **① 核心结论（一句话） → ② 关键数据证据（配图） → ③ 原因拆解 → ④ 可落地的行动建议**。

**新手常见坑 & 本课小练习**
- 坑：为了炫技一张图塞 8 种颜色、柱状图 Y 轴不从 0 开始（误导视觉差距）、只堆图不写结论。
- 练习：想象给书店老板汇报月报，选出 4 个你最想放进看板首页的指标（例如：本月实付 GMV、订单数、复购率、畅销 Top 10 图书），并决定每个指标用什么图。

---

## 第七阶段：后端开发实战包（第 36–42 课）

### 第 36 课：网络与 HTTP 接口常识
- **标签**：后端必学｜难度：入门～进阶｜建议用时：30 分钟

**大白话理解**
你在手机上点“下单”，手机并不会直接去连公司的 PostgreSQL（那样黑客也能连进来删库！）。手机是通过 **HTTP 协议**，像顾客去餐厅点餐一样，向后端服务发一个请求；后端厨师做好（读写 PG）再端回一盘 **JSON** 数据。这个点餐窗口叫 **API**。

**核心知识点**
1. **REST API 4 个常用动词**：
   - `GET`：查询（如 `GET /books` 看书单）
   - `POST`：新增（如 `POST /books` 加新书）
   - `PUT` / `PATCH`：修改（如 `PATCH /books/1` 改价格）
   - `DELETE`：删除（如 `DELETE /books/1`）
2. **必背的 5 个 HTTP 状态码**：
   - **`200`** / **`201`**：成功 / 创建成功
   - **`400`**：你传的数据格式不对（客户端错）
   - **`401`** / **`403`**：没登录 / 登录了但没权限
   - **`404`**：找的页面或资源不存在
   - **`500`**：后端程序自己崩了（服务器端错，快去查日志！）

**示例（一次 HTTP 请求和响应）**
```http
GET /books/1 HTTP/1.1
Host: api.mybookstore.com

--- 服务器返回 ---
HTTP/1.1 200 OK
Content-Type: application/json

{"id": 1, "title": "三体", "price": 59.0}
```

**新手常见坑 & 本课小练习**
- 坑：分不清 `401`（你是谁？没登录）和 `403`（我知道你是谁，但你没资格干这事）。
- 练习：分别说出“查询 id=999 不存在的书”、“没登录就去删书”、“后端连不上 PG 报错”各应该返回什么状态码。

---

### 第 37 课：写你的第一个后端接口（FastAPI）
- **标签**：后端必学｜难度：进阶｜建议用时：40 分钟

**大白话理解**
**FastAPI** 是现在 Python 最火、最对新手友好的后端框架——写 15 行代码，不仅能启动接口服务，还**免费送你一个能直接点按钮测试接口的网页文档**（`/docs`）！

**核心知识点**
1. 安装 `fastapi` 和启动服务器工具 `uvicorn`。
2. 用 `@app.get(...)` 装饰器规定“用户访问哪个网址时，执行哪段 Python 函数”。
3. 用 Pydantic `BaseModel` 自动校验前端传来的 JSON 参数对不对（比如价格是不是负数）。

**代码示例**
```bash
pip install fastapi uvicorn
```
```python
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="小书店 API")

fake_books = [{"id": 1, "title": "三体", "price": 59.0}]

class BookCreate(BaseModel):
    title: str
    price: float = Field(ge=0)  # 自动拦截负数价格！

@app.get("/books")
def list_books():
    return fake_books

@app.post("/books", status_code=201)
def create_book(book: BookCreate):
    new_item = {"id": len(fake_books) + 1, **book.model_dump()}
    fake_books.append(new_item)
    return new_item
```
```bash
# 启动服务（--reload 代表改代码后自动重启）
uvicorn main:app --reload
# 浏览器打开 http://127.0.0.1:8000/docs 亲手点按钮测试！
```

**新手常见坑 & 本课小练习**
- 坑：上面用 `fake_books` 列表存数据，程序一重启书就全没了——下一课我们立刻把它接到真实的 PostgreSQL 里！
- 练习：跑起上面的代码，打开 `http://127.0.0.1:8000/docs`，尝试用 `POST /books` 故意传 `price: -5` 看它怎么自动拦截报错。

---

### 第 38 课：后端连接 PostgreSQL 最佳实践
- **标签**：后端必学｜难度：进阶｜建议用时：35 分钟

**大白话理解**
每来一个用户请求就重新拨号连一次 PostgreSQL，打完就挂断，既慢又费资源。**连接池（Connection Pool）**就是提前连好 10 条电话线养在池子里，请求来了借一条，用完放回池子给下一个人用！

**核心知识点**
1. **配置和密码绝不写死在代码里**：用 `.env` 文件 + 环境变量读取 `DATABASE_URL`，并把 `.env` 加进 `.gitignore`！
2. **用 `psycopg_pool` 创建连接池**，并且每次查询都用 `with` 自动归还连接（防泄漏！）。
3. **参数化查询**防 SQL 注入（第 22 课学过的铁律）。

**代码示例**
```python
import os
from fastapi import FastAPI, HTTPException
from psycopg_pool import ConnectionPool
from psycopg.rows import dict_row

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:你的密码@localhost:5432/bookstore")
pool = ConnectionPool(DATABASE_URL, min_size=1, max_size=10)
app = FastAPI()

@app.get("/books")
def get_books():
    with pool.connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT id, title, price, stock FROM books ORDER BY id LIMIT 50")
            return cur.fetchall()

@app.get("/books/{book_id}")
def get_book(book_id: int):
    with pool.connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT id, title, price, stock FROM books WHERE id = %s", (book_id,))
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="找不到这本书")
            return row
```

**新手常见坑 & 本课小练习**
- 坑：忘记关连接或没用 `with` 上下文管理器，很快就会把 PostgreSQL 的 `max_connections` 占满，导致整个网站报 `too many clients already`！
- 练习：把第 37 课的假数据替换成真实的 PostgreSQL 查询，重启服务看看数据是不是稳稳还在！

---

### 第 39 课：ORM“翻译官” vs 原生 SQL
- **标签**：后端必学｜难度：进阶｜建议用时：30 分钟

**大白话理解**
很多程序员不想天天手写 SQL 字符串，就用 **ORM（对象关系映射，如 Python 的 SQLAlchemy、Java 的 MyBatis/JPA、JS 的 Prisma）**——它像个“翻译官”，让你写 `session.query(Book).filter(Book.price > 50)`，它偷偷翻译成 SQL 发给数据库。

**核心知识点**
1. **ORM 好在哪**：开发简单增删改查快、代码有自动补全、天然带参数化防注入。
2. **ORM 容易闯什么祸**：
   - **黑盒隐藏慢查询**：写一行代码它背后可能偷偷发了 100 条 SQL（**N+1 问题**）。
   - **复杂分析报表写起来反而像绕口令**：多层 CTE、窗口函数还是直接写原生 SQL 清晰十倍！
3. **老手共识**：**简单单表 CRUD 用 ORM，复杂报表、性能敏感核心 SQL 直接写原生 SQL，同时永远记得打开 SQL 日志看翻译官到底发了什么 SQL！**

**示例（SQLAlchemy 声明一张模型）**
```python
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class Book(Base):
    __tablename__ = "books"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    price: Mapped[float]
```

**新手常见坑 & 本课小练习**
- 坑：只学 ORM 不学原生 SQL——一旦遇到慢查询、死锁或复杂统计直接傻眼。你有这 70 课打底，早就稳赢了！
- 练习：说出 2 个“适合用 ORM”的场景和 2 个“更适合写原生 SQL”的场景。

---

### 第 40 课：数据库结构迁移管理（Migration）
- **标签**：后端 / 运维必学｜难度：进阶｜建议用时：30 分钟

**大白话理解**
你在自己电脑上给 `books` 表加了 `publisher` 列；同事拉了你的代码一运行却报错“列不存在”！上线时更惨，谁记得三个月来改过多少次表？**迁移工具（如 Python 的 Alembic、Java 的 Flyway、Go 的 golang-migrate）**就是**专门给表结构用的 Git**：每改一次表就生成一份带编号的“升级脚本”，团队和服务器一键按顺序同步。

**核心知识点**
1. 每个迁移脚本都包含两段：**`upgrade()`（升级：比如加一列）** 和 **`downgrade()`（回退：万一改砸了删掉这一列）**。
2. **铁律**：已经提交并在线上跑过的旧迁移脚本**绝对不要回头修改**！要改就新建一个迁移脚本往前叠加。

**命令示例（Alembic 常用流程）**
```bash
pip install alembic
alembic init migrations                                  # 初始化迁移目录
alembic revision -m "add publisher column to books"      # 生成一个新迁移脚本
# 编辑脚本里的 upgrade() 和 downgrade() 后执行：
alembic upgrade head                                     # 一键升级到最新版表结构
alembic downgrade -1                                     # 回退一步（开发测试时用）
```

**新手常见坑 & 本课小练习**
- 坑：直接手改线上表结构，却忘了同步补进迁移脚本，导致下个同事新部署环境和测试环境彻底不一致！
- 练习：画出一个流程图：你在本地加了字段 → 写进迁移脚本 → 推到 Git → 生产服务器怎么安全执行。

---

### 第 41 课：缓存 Redis 与后台任务初识
- **标签**：后端必学｜难度：进阶｜建议用时：30 分钟

**大白话理解**
如果双十一首页每秒 5 万人都在看“畅销书排行榜”，每次都跑 SQL 算一遍，PostgreSQL 累趴了。**Redis** 就像贴在门上的**“内存便利贴”**：把算好的结果放内存里 60 秒，5 万人来了直接看便利贴（耗时 < 1ms！），60 秒过期再回 PG 更新一次。

**核心知识点**
1. **Redis vs PostgreSQL**：Redis 把数据放**内存**，飞快但容量贵、不适合做复杂多表查询；PostgreSQL 是**主仓库（真相来源）**，稳如泰山、支持复杂事务和 JOIN。
2. **最常用缓存套路（Cache-Aside）**：先查 Redis → 有就直接返回 → 没有就查 PG → 写回 Redis 并设过期时间 `TTL` → 再返回。
3. **异步/后台任务**：像“给 1000 个用户发邮件”、“生成 50MB 的 PDF 报表”这种慢活，别让网页转圈圈干等！把任务扔进队列，立刻告诉用户“已提交，稍后好”，后台工人慢慢干。

**代码示例（Redis 缓存伪代码）**
```python
import json, redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)

def get_hot_books():
    cached = r.get("hot_books")
    if cached:
        return json.loads(cached)       # 命中便利贴，瞬间返回！
    data = query_pg_hot_books()         # 没命中，再去查 PG
    r.setex("hot_books", 60, json.dumps(data, ensure_ascii=False))  # 贴 60 秒
    return data
```

**新手常见坑 & 本课小练习**
- 坑：写进 Redis 忘了设过期时间（`TTL`），结果内存越来越满最后把 Redis 撑爆；或者改了书的价格忘了顺手删掉旧缓存，用户看到旧价格！
- 练习：想一想，书店系统里哪些数据适合缓存进 Redis？哪些绝对不能只靠 Redis？

---

### 第 42 课：用 Docker 一键打包运行
- **标签**：后端 / 运维必学｜难度：进阶｜建议用时：40 分钟

**大白话理解**
程序员最经典甩锅名言：“**在我电脑上明明能跑啊！**”原因往往是你电脑 Python 3.15、服务器 3.11，或者你装了某个库他没装。**Docker** 就像标准化的**“软件集装箱”**：把你的代码、运行环境、依赖库全密封进一个箱子（镜像），运到任何电脑或服务器上打开就一模一样地跑起来！

**核心知识点**
1. **3 个词秒懂 Docker**：
   - **镜像（Image）**：只读的安装包/集装箱模板（如 `postgres:19` / `postgres:18` / `redis:8-alpine`）。
   - **容器（Container）**：把镜像跑起来之后的实例（一个模板能开好多个容器）。
   - **数据卷（Volume）**：把数据库的数据**挂到容器外面的硬盘上**（**超重要！否则容器一删，数据全没了！**）。
     > **⚠️ PG 18+ Docker 重大变更**：从 `postgres:18` 起，官方镜像把默认数据卷路径从旧的 `/var/lib/postgresql/data` 改成了 **`/var/lib/postgresql`**（内部自动按大版本放子目录，方便 `pg_upgrade`）。老项目写 `postgres:17` 仍用旧路径，千万别混用！
2. **`docker compose`**：用一个 `compose.yml` 小清单，一行命令同时启动 **PostgreSQL + Redis + 你的后端 API**！

**代码示例（`compose.yml`）**
```yaml
services:
  db:
    image: postgres:19
    environment:
      POSTGRES_DB: bookstore
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: change_me_in_prod
    ports:
      - "127.0.0.1:5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql   # PG 18/19 官方新挂载路径！

  redis:
    image: redis:8-alpine
    ports:
      - "127.0.0.1:6379:6379"

volumes:
  pgdata:
```
```bash
# 三平台安装 Docker：
# Windows / macOS: 安装 Docker Desktop（docker.com）
# Linux (Ubuntu):  按 docs.docker.com/engine/install 安装 Docker Engine + docker-compose-plugin

# 以下 3 条命令在 Windows / macOS / Linux 完全通用：
docker compose up -d      # 后台一键启动全部服务！
docker compose ps         # 看看都在不在健康运行
docker compose logs db    # 查看数据库日志
```

**新手常见坑 & 本课小练习**
- 坑：启动 PostgreSQL 容器时忘了配 `volumes` 数据卷，重启或删容器后几天写的数据瞬间蒸发！
- 练习：安装 Docker（Win/Mac 用 Docker Desktop，Linux 用 Docker Engine），用上面的 `compose.yml` 一键启动 **PG 19 + Redis 8**，并用 DBeaver 连上它！

---

## 第八阶段：Linux、网络与运维/DBA 实战包（第 43–52 课）

### 第 43 课：Linux 服务器零基础
- **标签**：运维/DBA 必学，后端常用｜难度：进阶｜建议用时：40 分钟

**大白话理解**
真实公司的 PostgreSQL 几乎都跑在 **Linux 服务器**上（比如 Ubuntu / Debian / Rocky Linux）——便宜、稳定、没花哨桌面、全靠命令行操控。你第 2 课学的 `pwd`/`ls`/`cd`/`mkdir` 在这里 **100% 直接通用**！

**核心知识点**
1. **SSH 远程登录**：像发遥控指令一样连上千里之外的云服务器：`ssh 用户名@服务器IP`（**Windows PowerShell、macOS Terminal、Linux 终端都已自带 `ssh`，不用额外装软件！**）。
2. **文件权限 `rwx`**：Linux 里每个文件都有“读 `r` / 写 `w` / 执行 `x`”三项权限，分别对应“主人 / 同组 / 外人”。PG 的私钥和数据目录权限要求极严（比如只能本人读写 `chmod 600`）。
3. **巡检服务器健康的 5 个命令**：
   - `df -h`：硬盘还剩多少？（**硬盘 100% 满是数据库挂掉的头号原因之一！**）
   - `free -h`：内存还剩多少？
   - `top` 或 `htop`：哪个进程把 CPU 吃光了？
   - `tail -f 日志文件`：实时滚动看最新报错日志。
   - `systemctl status postgresql`：看 PG 服务活没活着（`restart`/`reload` 重启或重载配置）。

**命令示例**
```bash
df -h                                  # 查看各磁盘剩余空间
free -h                                # 查看内存使用
sudo systemctl status postgresql       # 查看 PG 运行状态
sudo tail -n 50 /var/log/postgresql/postgresql-19-main.log   # 版本号按实际安装的 16/17/18/19 替换
```

**新手常见坑 & 本课小练习**
- 坑：用 `sudo rm -rf` 时手抖多敲了一个空格——Linux 的删除**没有回收站**！删前先 `ls` 看一眼路径，养成终身保命习惯。
- 练习：在 Linux 虚拟机或 Docker 容器（`docker run -it ubuntu bash`）里亲手敲一遍 `pwd`、`ls -la`、`df -h`、`free -h`。

---

### 第 44 课：IP、端口、DNS 与防火墙
- **标签**：运维/DBA 必学，后端常用｜难度：进阶｜建议用时：30 分钟

**大白话理解**
把互联网想象成写字楼：**IP 地址**（如 `123.45.67.89`）是楼号；**域名**（如 `baidu.com`）是好记的公司名，**DNS** 是查公司名对应几号楼的通讯录；**端口**（`80`/`443`/`5432`）是这栋楼里的窗口号（5432 就是 PG 数据库窗口！）。

**核心知识点**
1. **常记的 4 个端口号**：`22`（SSH）、`80`（HTTP）、`443`（HTTPS 加密网页）、**`5432`（PostgreSQL）**、`6379`（Redis）。
2. **`127.0.0.1` / `localhost` vs `0.0.0.0`**：前者只认“自己这台电脑内部”；后者监听“所有网卡”，让外部能连进来。
3. **防火墙（安全铁律）**：**绝对不要把 `5432` 和 `6379` 端口直接对全世界公网放开！** 数据库只允许放在内网，让后端服务器去连；你自己调试时用 **SSH 隧道**或 VPN 进来。

**命令示例（排查“连不上数据库”三板斧）**
```bash
ping 127.0.0.1                         # 看网络通不通
ss -tlnp | grep 5432                   # 看 PG 有没有在 5432 端口开门迎客
# Ubuntu 简单防火墙示例：只允许特定内网 IP 连 5432
# sudo ufw allow from 10.0.0.0/24 to any port 5432 proto tcp
```

**新手常见坑 & 本课小练习**
- 坑：改了 `postgresql.conf` 的 `listen_addresses` 却忘了重启，或者没配防火墙/云安全组，折腾两小时连不上。
- 练习：画一张图：用户手机 → `443` 端口（网页后端） → 内网 `5432` 端口（PostgreSQL），想明白为什么用户不应该直连 `5432`。

---

### 第 45 课：Shell 自动化脚本与定时任务
- **标签**：运维/DBA 必学｜难度：进阶｜建议用时：30 分钟

**大白话理解**
每天凌晨 3 点你总不能爬起来手动备份数据库吧？写一个 **Shell 脚本**把那几条命令存起来，再交给 Linux 的闹钟 **`cron`**，到点它自己乖乖干活！

**核心知识点**
1. **Shell 脚本基础**：开头写 `#!/usr/bin/env bash`，加上 `set -euo pipefail`（一旦某步出错立刻停下，别假装成功！）。
2. **`cron` 五个星号含义**：`分 时 日 月 周 命令`。例如 `0 3 * * *` = 每天凌晨 3:00 执行！

**代码示例（每天自动备份脚本 `backup.sh`）**
```bash
#!/usr/bin/env bash
set -euo pipefail

BACKUP_DIR="/var/backups/pg"
mkdir -p "$BACKUP_DIR"
FILE="$BACKUP_DIR/bookstore_$(date +%Y%m%d_%H%M%S).dump"

pg_dump -Fc -U postgres bookstore > "$FILE"
# 自动清理超过 7 天的旧备份
find "$BACKUP_DIR" -name "*.dump" -mtime +7 -delete
echo "备份成功: $FILE"
```
```bash
chmod +x backup.sh
# 编辑定时任务：crontab -e，添加下面一行
# 0 3 * * * /home/ubuntu/backup.sh >> /var/log/pg_backup.log 2>&1
```

**新手常见坑 & 本课小练习**
- 坑：`cron` 跑的时候环境变量很干净，找不到密码（应配 `.pgpass` 权限 `600`），或者没写绝对路径导致失败。脚本写完务必**手动跑通 + 查日志**！
- 练习：翻译 `30 2 * * 1` 是什么时候执行？（每周一凌晨 2 点 30 分）。

---

### 第 46 课：Docker 进阶与容器化数据库（K8s 概念）
- **标签**：运维/DBA 必学，后端常用｜难度：中高｜建议用时：30 分钟

**大白话理解**
如果一台服务器上跑 10 个容器，Docker 自己就能管；但大公司有 1000 个容器分散在 50 台服务器上，哪台坏了怎么自动挪走？这就需要“超级集装箱港口总管”——**Kubernetes（简称 K8s）**。

**核心知识点**
1. **容器里跑数据库的 3 条底线**：① 必须挂持久化数据卷（Volume）；② 设置重启策略 `restart: unless-stopped`；③ 限制好内存/CPU 并留意 `/dev/shm` 共享内存大小（PG 并行查询会用到！）。
2. **K8s 只要先懂 4 个词**：`Pod`（最小运行单位）、`Deployment`（管无状态程序）、`StatefulSet`（管数据库这类有状态服务）、`PVC`（持久硬盘申请单）。

**命令示例**
```bash
docker volume ls                       # 查看所有持久化数据卷
docker exec -it 容器名 psql -U postgres # 直接钻进容器里开 psql
```

**新手常见坑 & 本课小练习**
- 坑：敲 `docker compose down -v` 时多带了 `-v` 参数——这会**把数据卷连同数据库数据一起清空！** 平时停服务只用 `docker compose down` 或 `stop`。
- 练习：用 `docker volume ls` 找到你第 42 课创建的 `pgdata` 卷，并用 `docker exec` 钻进去查一次表。

---

### 第 47 课：备份、恢复与“时光倒流”（PITR）
- **标签**：运维/DBA 必学（保命第一课！）｜难度：中高｜建议用时：45 分钟

**大白话理解**
世界上只有两种数据库管理员：已经经历过丢数据的，和即将经历丢数据的。**数据库备份不是为了“有”，而是为了事故发生那天真能“救回来”！**

**核心知识点**
1. **逻辑备份（`pg_dump` / `pg_restore`）**：导出的是 SQL 或紧凑二进制文件。优点：跨版本好迁移、能单独恢复某一张表；缺点：库上 TB 级时速度慢。
2. **物理基础备份（`pg_basebackup`）**：直接把整个数据目录字节级打包拷贝，恢复大型库非常快。
3. **PITR（时间点恢复，王牌绝招！）**：**全量物理备份 + 持续归档下来的 WAL 日志** = 像游戏随时读档！哪怕下午 14:32 有人手滑删了整张订单表，你也能把数据库精准恢复到 **14:31:59**！（生产中常配合 `pgBackRest` 工具管理）。

**命令示例**
```bash
# 1. 逻辑备份（-Fc 自定义压缩格式，强烈推荐！）
pg_dump -Fc -U postgres -d bookstore -f bookstore.dump

# 2. 逻辑恢复到一个新建的空库里做演练
createdb -U postgres bookstore_restore
pg_restore -U postgres -d bookstore_restore bookstore.dump

# 3. 物理基础备份（需要配合归档 WAL 才能实现 PITR）
pg_basebackup -U postgres -D /var/backups/base_20261226 -Ft -z -P
```

**新手常见坑 & 本课小练习**
- 坑：备份文件存在**和数据库同一台服务器同一块硬盘**上！硬盘一坏全没了。遵循 **3-2-1 备份原则**：3 份副本、2 种介质、1 份异地（比如上传到云对象存储），并且**定期演练恢复！**
- 练习：用 `pg_dump -Fc` 备份你的 `bookstore`，新建一个 `bookstore_test` 库用 `pg_restore` 恢复出来，核对行数一致！

---

### 第 48 课：主从复制与高可用架构
- **标签**：运维/DBA 必学｜难度：高｜建议用时：40 分钟

**大白话理解**
只有一台数据库机器太悬了——主板一烧全站瘫痪。**主从复制（Streaming Replication）**就是安排一个“**主库（老大）**”专门负责写入，再安排一个或多个“**从库（小弟）**”实时把主库的 WAL 日志抄过去：平时分担只读查询，老大一挂小弟立刻接班！

**核心知识点**
1. **异步复制 vs 同步复制**：
   - **异步**：主库提交完不等从库确认，速度快，但极端宕机可能丢最后几毫秒数据。
   - **同步**：主库等从库说“我也收到了”才返回成功，零丢失，但延迟略高一点。
2. **复制延迟（Replication Lag）**：从库抄作业慢了几秒，用户刚改完资料刷新页面查从库可能一时看不到。要持续监控延迟字节/秒数！
3. **自动故障转移（Failover）**：靠人工半夜切换太慢，生产高可用常用 **Patroni**（配合 etcd/Consul 投票选新老大），防“两个老大同时写”的**脑裂**问题。
4. **PG 19 复制新亮点**：物理从库新增 **`WAIT`** 命令实现“读己之写”；在 `wal_level = replica` 下支持**免重启开启逻辑复制**，且逻辑复制原生支持**序列（Sequence）**！

**代码示例（在主库查看从库同步状态和延迟）**
```sql
SELECT
    application_name,
    state,
    sync_state,
    pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn)) AS 复制延迟字节
FROM pg_stat_replication;
```

**新手常见坑 & 本课小练习**
- 坑：把“主从复制”当成“备份”！如果你在主库手滑 `DROP TABLE`，**从库 0.1 秒后也会乖乖跟着把表删掉！** 复制防硬件挂掉，防误操作只能靠备份/PITR！
- 练习：用自己的话解释：“为什么有了主从复制，还是必须做定期备份？”

---

### 第 49 课：连接池 `PgBouncer` 与线上急救
- **标签**：运维/DBA 必学｜难度：高｜建议用时：40 分钟

**大白话理解**
每个连接进 PG 都占一个进程和几 MB 内存。如果微服务扩容到 100 台、每台开 50 个连接，瞬间就有 5000 个连接冲进来把 PG 撑趴。**`PgBouncer`** 就像银行门口的**“叫号大厅”**：外面可以来 5000 人等着，大厅里只保持 50 个真连接给 PG 干活，干完一个叫下一个！

**核心知识点**
1. **PgBouncer 三种池模式**：`session`（会话级）、**`transaction`（事务级，最常用，复用率超高）**、`statement`（语句级，不支持多句事务）。
2. **线上数据库突然卡死的 30 秒急救包**（直查 `pg_stat_activity`）：
   - 谁跑得最久？
   - 谁卡在 `idle in transaction`（开事务忘了提交）？
   - 谁在等锁？是谁锁住了它？

**代码示例（线上急救 SQL，收藏好！）**
```sql
-- 1. 看看当前正在跑的 SQL，按持续时间从长到短排
SELECT
    pid,
    usename,
    state,
    NOW() - query_start AS 已跑多久,
    wait_event_type,
    LEFT(query, 80) AS sql摘要
FROM pg_stat_activity
WHERE state <> 'idle'
ORDER BY 已跑多久 DESC;

-- 2. 查出“谁挡住了谁”（锁等待排查）
SELECT pid, pg_blocking_pids(pid) AS 被谁挡住, LEFT(query, 60) AS query
FROM pg_stat_activity
WHERE cardinality(pg_blocking_pids(pid)) > 0;

-- 3. 温柔取消一条失控的查询（不踢掉连接）；实在不行才用 pg_terminate_backend(pid)
-- SELECT pg_cancel_backend(12345);
```

**新手常见坑 & 本课小练习**
- 坑：在 `PgBouncer` 的 `transaction` 模式下，某些会话级临时状态（如 `SET`、临时表、传统预处理语句）可能表现异常，应用层需留意兼容性。
- 练习：开两个 `psql` 窗口，在 A 里跑 `SELECT pg_sleep(60);`，立刻切到 B 跑上面第 1 条急救 SQL，亲手用 `pg_cancel_backend(pid)` 把它叫停！

---

### 第 50 课：监控与告警大屏
- **标签**：运维/DBA 必学｜难度：中高｜建议用时：30 分钟

**大白话理解**
千万别等用户打电话骂“网站打不开了”才知道数据库挂了！工业界黄金组合是：**`postgres_exporter`（采集 PG 指标） → `Prometheus`（存时间序列指标） → `Grafana`（画酷炫大屏 + 发告警到钉钉/飞书/邮件）**。

**核心知识点**
1. **必盯的 7 个黄金监控指标**：
   - ① 数据库是否存活、连接数占比（快接近 `max_connections` 提前报警！）
   - ② QPS / TPS（每秒查多少次、写多少个事务）
   - ③ 慢查询数量与 P95/P99 耗时
   - ④ 锁等待数量与死锁次数
   - ⑤ 复制延迟（如果开了主从）
   - ⑥ 磁盘空间剩余、CPU、内存 IO
   - ⑦ 表膨胀率与最老事务年龄（防 XID 事务号回卷大事故！）

**示例（Prometheus + Grafana 最小监控配置骨架）**
```yaml
# prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'postgresql'
    static_configs:
      - targets: ['postgres-exporter:9187']
```
```yaml
# 告警规则示例（alert_rules.yml）：连接数超过 85% 持续 2 分钟触发
groups:
  - name: pg_alerts
    rules:
      - alert: HighConnections
        expr: pg_stat_database_numbackends / pg_settings_max_connections > 0.85
        for: 2m
        labels:
          severity: warning
        annotations:
          summary: "PostgreSQL 连接数占比超过 85%，请排查连接泄漏或启用 PgBouncer"
```
> 搭建步骤：① 在 PG 里建一个只读监控账号（`pg_monitor` 角色）；② 启动 `postgres_exporter`；③ Prometheus 抓指标；④ Grafana 导入社区经典的 **PostgreSQL Database 仪表盘（ID: 9628）**，1 分钟就有专业大屏！

**新手常见坑 & 本课小练习**
- 坑：配了一堆没意义的“狼来了”告警，一天响 200 次，真出大事时没人看了！**告警原则：响了就必须有人需要立刻处理。**
- 练习：如果磁盘使用率达到 80%、90%、98%，你分别会设成“提醒 / 警告 / 紧急电话叫醒”哪一级？

---

### 第 51 课：线上无痛改表与大版本升级
- **标签**：运维/DBA 必学｜难度：高｜建议用时：35 分钟

**大白话理解**
大卡车在高速上跑着，你不能让它急刹车原地换轮胎。百万用户正在访问时怎么改表？核心原则就是：**尽量只做瞬间完成、不拿长期重锁的操作！**

**核心知识点**
1. **线上改表避坑清单**：
   - ✅ **加普通索引**：务必加 **`CONCURRENTLY`**（不阻塞线上读写）。
   - ✅ **加带固定默认值的列**（PG 11+）：瞬间完成，不再重写整张表！
   - ✅ **加非空检查**：先 `ADD CONSTRAINT ... NOT VALID`（不扫老数据，不长锁），再单独 `VALIDATE CONSTRAINT`（低锁级慢慢查）。
   - ⚠️ **改列类型 / 删列 / 改大表名**：小心阻塞业务，务必在低峰期 + 设 `lock_timeout`（抢不到锁 2 秒就主动放弃，别排长队拖垮全站！）。
2. **版本升级**：
   - 小版本（如 `19.0 → 19.1`）：修 Bug 安全补丁，直接替换二进制重启即可（务必及时升！）。
   - 大版本（如 `17 → 19`）：常用 **`pg_upgrade --link`**（硬链接原地飞快升；**PG 18+ 已能在大版本升级时保留优化器统计信息，告别升完立刻变慢！**）或 **逻辑复制**（做到几乎零停机平滑切换）。

**代码示例（保命参数 `lock_timeout`）**
```sql
-- 给当前会话设锁等待上限 2 秒：如果 2 秒没拿到锁就立刻报错退出，绝不阻塞后面几百个正常请求！
SET lock_timeout = '2s';
SET statement_timeout = '30s';
ALTER TABLE orders ADD COLUMN coupon_code TEXT;
```

**新手常见坑 & 本课小练习**
- 坑：一条 `ALTER TABLE` 没拿锁在排队，结果后面所有 `SELECT` 全卡死在它屁股后面，10 秒内雪崩拖垮全站！记住线上 DDL **永远带 `lock_timeout`**。
- 练习：解释为什么在生产环境建索引要用 `CREATE INDEX CONCURRENTLY`？它失败了会留下什么？（会留下一个 `INVALID` 无效索引，需 `DROP` 后重来）。

---

### 第 52 课：安全加固、云数据库与选型对比（面试高频！）
- **标签**：全员必学｜难度：中高｜建议用时：35 分钟

**大白话理解**
到了这里，你要有“架构师眼光”：什么时候自己装数据库，什么时候直接买云厂商托管的？**面试官超爱问的“PostgreSQL 和 MySQL 有什么区别”**也在这节课一次讲透！

**核心知识点**
1. **安全加固 4 件套**：强制 SSL/TLS 加密传输、强密码与 `scram-sha-256`、最小权限 + 定期审计（`pgaudit`）、及时打小版本安全补丁。
2. **自建 vs 云托管（RDS / AWS Aurora / Supabase / Neon）**：中小团队强烈推荐云托管（帮你管好备份、高可用、监控、补丁，省出一个全职 DBA 工资）；超大体量或强合规要求才考虑自建。
3. **PostgreSQL vs MySQL vs Redis vs ClickHouse（面试必背对比！）**：

| 对比维度 | PostgreSQL | MySQL (InnoDB) | Redis | ClickHouse |
| :--- | :--- | :--- | :--- | :--- |
| **定位** | 功能超全的关系型全能王 | 经典轻量 Web 关系型库 | 内存极速缓存/小结构 | 列式超大规模分析数仓 |
| **存储结构** | **堆表**（主键索引指向物理位置） | **聚簇索引表**（数据直接挂主键 B+Tree 叶子上） | 内存为主 | 列式压缩存储 |
| **MVCC** | 多版本同存表内，靠 `VACUUM` 清理 | 旧版本存 `Undo Log`，回滚段清理 | 无 | 不适合高频单行改 |
| **特色强项** | 复杂 SQL、JSONB、GIS、pgvector、DDL 可回滚、扩展生态 | 生态极广、国内老项目存量极大、主从普及 | 微秒级读写、排行榜、限流 | 十亿级聚合报表秒出 |

**新手常见坑 & 本课小练习**
- 坑：面试被问到对比时踩一捧一（“MySQL 垃圾，PG 无敌”）——成熟工程师会客观说：“**没有银弹，看场景和团队技术栈**”。
- 练习：如果公司要做 ① 秒杀库存计数器、② 核心交易订单系统、③ 每天 5 亿条广告曝光统计报表，你会分别怎么选库？

---

## 第九阶段：四大综合实战项目（第 53–56 课）

> **本阶段已配好全套起步脚手架！** 在教程同级目录 `practice/project_labs/` 和 `practice/mini_api/` 里，你可以直接打开可运行的代码模板边改边做，真正产出一份拿得出手的 GitHub 作品集！

### 第 53 课：项目一｜小书店/电商数据库完整建模
- **标签**：全员必学（作品集）｜难度：综合实战｜建议用时：2–4 小时

**项目目标**：从零独立设计一套能扛住真实电商场景的完整数据库，写出安全防超卖下单事务，并配上一张能一眼看懂的 ER 图。

**核心表关系速览（可放进项目 README）**
```text
users(1) ──── (N) orders(1) ──── (N) order_items(N) ──── (1) skus(N) ──── (1) books
                      │
                      ├── (N) payments（支付流水）
                      └── (N) refunds（退款记录）
users(1) ──── (N) user_coupons(N) ──── (1) coupons（优惠券）
```

**分步验收清单**
1. 直接基于起步脚本 `practice/project_labs/ecommerce_schema.sql` 跑通建表与样例数据；
2. 确认所有金额用 `NUMERIC(12,2)`、时间用 `TIMESTAMPTZ`、下单明细保存 `unit_price` 成交快照、订单带 `idempotency_key` 防重复下单；
3. 亲手跑通脚本里的 **原子条件更新防超卖事务**，并故意超量下单测试 `stock >= qty` 自动拦截回滚；
4. 尝试给这套表补充 `reviews`（商品评价，约束评分 `1~5` 且每人每单每书只评一次）作为你的独立改造亮点！

---

### 第 54 课：项目二｜百万级电商数据分析与 BI 看板
- **标签**：数据分析核心作品｜难度：综合实战｜建议用时：3–5 小时

**项目目标**：证明你能从海量真实感数据里清洗口径、挖出趋势、并给出可落地的业务建议。

**分步实操指南**
1. **一键造数**：运行 `practice/project_labs/analytics_100k.sql`，用 `GENERATE_SERIES` 生成 **10 万～50 万行**（改个数字即可扩到 100 万）带随机波动与复购特征的模拟订单；
2. **完成 5 大分析 SQL**（全部用 CTE + 窗口函数 + `Asia/Shanghai` 北京时间口径）：
   - 月度 GMV、订单数、客单价及环比（MoM）；
   - 渠道转化对比与城市贡献 Top 5；
   - 按首购月分组的 **次月留存矩阵（Cohort）**；
   - **RFM 用户分层**与各层级营收占比；
   - 缺失日期补零的近 30 天趋势；
3. **可视化看板**：用第 35 课的 Docker 命令启动 **Metabase**（或用 Power BI），直连 PostgreSQL 拖出 1 张包含 4~6 张核心图表的清爽看板并截图；
4. **输出报告**：按“核心结论 → 关键图证 → 原因拆解 → 行动建议”写一份 1 页 Markdown《经营复盘报告》，与 SQL 脚本一起推上 GitHub！

---

### 第 55 课：项目三｜可部署的全栈后端 API 小应用
- **标签**：后端核心作品｜难度：综合实战｜建议用时：4–8 小时

**项目目标**：证明你能做出“真能跑、带鉴权思路、防注入、带自动化测试、能一键启动”的后端服务。

**直接起步：`practice/mini_api/` 可运行脚手架**
1. 先用 `practice/compose.yml` 一键起好 PostgreSQL 19 + Redis 8，再运行 `practice/bookstore_setup.sql`；
2. 进入 `practice/mini_api/` 创建并激活虚拟环境（Win：`.\.venv\Scripts\Activate.ps1`；Mac/Linux：`source .venv/bin/activate`），安装依赖、复制 `.env.example` 为 `.env`，启动服务：
```bash
pip install -r requirements.txt
uvicorn main:app --reload
# 浏览器打开 http://127.0.0.1:8000/docs 测试全部接口！
pytest -v   # 跑自带的自动化测试！
```
3. **推荐你在此起步项目上亲手补完 3 个简历亮点**：
   - ① 接上第 63 课的 **注册/登录（`argon2` + JWT）** 并保护下单接口；
   - ② 接入 **Redis** 缓存热门图书榜（TTL 60s，改价时删缓存）；
   - ③ 加入 **Alembic** 迁移目录，并用第 69 课方案免费部署到公网拿到可点开网址！

---

### 第 56 课：项目四｜线上事故模拟与救火复盘文档
- **标签**：运维/DBA & 后端高阶加分作品｜难度：综合实战｜建议用时：3–4 小时

**项目目标**：面试官看到一份真实的“故障复盘报告”，能立刻看出你不仅背过概念，还真排查救过火！

**直接起步：`practice/project_labs/incident_lab.sql` + `postmortem_template.md`**
1. **灾难一（慢查询事故）**：在 20 万行表上查无索引列 & 对列套函数 → 用 `EXPLAIN (ANALYZE, BUFFERS)` 记录优化前耗时与 `Seq Scan` → 建合适索引并改写 SQL → 记录优化后 `< 1 ms` 对比截图；
2. **灾难二（双会话死锁）**：按脚本开两个窗口反序锁账户，亲眼捕获 `deadlock detected`，再用 `pg_blocking_pids()` 观察等待链，最后改统一按 ID 排序加锁根治；
3. **灾难三（表膨胀事故）**：批量 `UPDATE` 制造大量死元组 → 用 `pg_stat_user_tables` 查出 `n_dead_tup` 飙升 → 对比普通 `VACUUM` 与空间复用的区别；
4. **灾难四（误删核心表）**：提前用 `pg_dump -Fc` 备份 → 故意 `DROP` 练习表 → 用 `pg_restore` 完整恢复并核对行数与总金额一分不差！
5. **输出成果**：照着 `postmortem_template.md` 填入你的真实截图和耗时数据，存为 GitHub 项目里的 `incident_postmortem.md`！

---

## 第十阶段：求职冲刺与入职准备（第 57–60 课）

### 第 57 课：简历打磨与作品集包装
- **标签**：求职必学｜难度：实战

**大白话理解**：HR 看一份简历平均只花 **10 秒**！不要写成流水账“学过 PostgreSQL、学过 Python”，要写成 **“问题 → 行动 → 量化结果”**！
- **好写法对比**：
  - ❌ `学习了 PostgreSQL 索引和慢查询优化。`
  - ✅ `基于 20 万行模拟电商订单表，通过 EXPLAIN ANALYZE 定位无索引与深分页瓶颈，引入复合索引与游标分页，将高频查询 P95 耗时从 840ms 降至 1.2ms。`
- **作品集必放 3 样东西**：① 干净的 GitHub 仓库（带漂亮 `README`、截图、架构图）；② 尽量放一个**能直接点开的公网演示链接**（见第 69 课）；③ 一页纸精选简历（导出 PDF，文件名写清 `姓名-应聘岗位-年限.pdf`）。
- **直接套模板**：打开本教程 **附录 H**，直接复制对应岗位（数分 / 后端 / 运维助理）的简历模板和 `README.md` 骨架填空！

---

### 第 58 课：SQL 高频笔试手写题特训
- **标签**：求职必学｜难度：高频实战

**把这 8 类面试母题练到闭着眼都能写出骨架**（完整 **20 道带数据、易错点和折叠答案的刷题库**见 **附录 E**，全部可直接跑在 `practice/bookstore_setup.sql` 里！）：
1. **每组前 N 名（Top-N）**：`ROW_NUMBER() / DENSE_RANK() OVER (PARTITION BY ... ORDER BY ... DESC)`
2. **连续登录 N 天**（超经典！）：先按天去重，再用 `日期 - ROW_NUMBER()::INT` 得到连续组键，最后 `GROUP BY` 计数！
3. **次日 / 7日留存率**：首日用户 `LEFT JOIN` 第 `N` 天有行为的用户，算比例（注意 `NULLIF` 防除零）。
4. **行列转换（Pivot）**：`SUM(...) FILTER (WHERE ...)` 或 `CASE WHEN`。
5. **去重保留最新一条**：`ROW_NUMBER()` 取 `rn = 1`，或 PG 独门 `DISTINCT ON`。
6. **超过部门平均薪资的员工**：窗口函数 `AVG(salary) OVER (PARTITION BY dept_id)` 或关联子查询。
7. **累计求和与同比/环比**：`SUM() OVER (ORDER BY ...)` 与 `LAG()`。
8. **查出从来没有过交易记录的实体**：`LEFT JOIN ... WHERE 右表.id IS NULL` 或 `NOT EXISTS`（避开 `NOT IN` 的 `NULL` 黑洞！）。

**经典母题示例：连续登录 3 天及以上用户（与 `bookstore_setup.sql` 字段完全一致）**
```sql
WITH login_days AS (
    SELECT DISTINCT
        customer_id,
        (login_time AT TIME ZONE 'Asia/Shanghai')::DATE AS d
    FROM user_logins
),
grouped AS (
    SELECT
        customer_id,
        d,
        d - (ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY d))::INT AS grp_key
    FROM login_days
)
SELECT DISTINCT customer_id
FROM grouped
GROUP BY customer_id, grp_key
HAVING COUNT(*) >= 3;
```

---

### 第 59 课：技术面试连环追问模拟
- **标签**：求职必学｜难度：实战

**面试官最爱“顺藤摸瓜”连环追问，提前练顺嘴**（完整 **20 题大白话标准答法 + 追问**见 **附录 F**！）：
- **索引链**：什么是索引？→ 为什么用 B-Tree 不用哈希？→ 联合索引 `(a, b, c)` 只查 `b` 行不行？→ 什么情况索引会失效？→ 怎么看 SQL 有没有走索引？
- **事务与并发链**：ACID 各自是什么？→ PG 默认隔离级别？→ 怎么防超卖？→ 遇到死锁怎么查、怎么避免？
- **PG 深度链**：MVCC 怎么实现读写不冲突？→ 为什么删了数据表还很大？→ `VACUUM` 和 `VACUUM FULL` 区别？→ PG 和 MySQL 区别？
- **不会的题怎么答**：**诚实说“这块我还没实战过，但按我的理解……”**，千万别瞎编硬扛，展示你的排查思路比背死答案更讨喜！

---

### 第 60 课：入职第一天生存指南
- **标签**：求职必学｜难度：实战

**恭喜拿到 Offer！入职后记住这 4 条让你少走 2 年弯路**：
1. **怎么摸清公司“祖传大库”**：先找团队要只读账号，用 DBeaver 自动导出 ER 关系图，抓住最核心的 5~10 张业务表（用户、订单、商品、状态字段），别一上来就试图看懂全部 300 张表。
2. **线上数据操作“保命三件套”**：
   - ① 改/删前**必先在测试环境演练** + **先 `SELECT` 确认行数**；
   - ② 涉及批量改线上数据，**先备份影响的行** + **放进事务里核对 `affected rows` 对不对再 `COMMIT`**；
   - ③ 大变更写好**回退方案**，找老同事 Double Check（双人复核）。
3. **写好交接和 SQL 注释**：把复杂口径、特殊业务规则（如“状态=9 代表历史老系统作废单”）写在注释里，救未来的自己和同事！
4. **保持好奇，定期复盘**：每踩一个坑就记进你的 Git 笔记库里，两年后你就是团队里最靠谱的数据库专家。
