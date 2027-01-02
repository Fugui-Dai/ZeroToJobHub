# 零基础到求职精通：Java 后端与 MyBatis 完整 100 课教程手册（Win / Mac / Linux 三端 · 2026-12 校准封版）

> **这份手册是干什么的？**
> 把「零基础装工具 → Java 核心 → MySQL 底层 → MyBatis 入门到源码精通 → Spring 全家桶 / 权限 / 真实业务 → Redis / MQ / AI → Nginx / Docker / 线上排障 / 微服务 → 算法 → 实战项目 → 面试拿 Offer」**全部写进这一份文档里**。
> 不依赖网络、不用翻几十个网页，在电脑、手机、平板上随时都能打开学。

**标签说明：**
- 没有星标的课程 = **【必学】**（想稳稳找到初级 Java 后端工作，建议扎扎实实学完）
- 带 **⭐ 选修加分** 的课程 = **【加分】**（冲更高薪资或中大型公司时再深入，前期先看懂概念就行）
- **🪟 Windows** / **🍎 Mac** / **🐧 Linux** = 三个系统做法不同的地方，这里全部拆开写清楚（顶部可一键高亮只看你的系统！）

---

## 课程总览（12 个阶段 · 100 课 · 8 大附录 · 6 张矢量图解 · 全套参考答案）

| 阶段 | 课号 | 主题 | 学完能做到什么 |
| :--- | :--- | :--- | :--- |
| 第 0 阶段 | 第 1～5 课 | 电脑地基与开发工具（Win/Mac/Linux） | 配好所有写代码工具，跑通第一句程序 |
| 第 1 阶段 | 第 6～20 课 | Java 零基础到核心进阶 | 含 Lombok、日期时区、`CompletableFuture`、并发、JVM、设计模式 |
| 第 2 阶段 | 第 21～30 课 | 数据库与 MySQL 底层 | 含 SQL 窗口函数与 5 道手撕真题、B+ 树、MVCC、三大日志 |
| 第 3 阶段 | 第 31～35 课 | MyBatis 入门闭环 | 告别痛苦 JDBC，跑通第一个增删改查 |
| 第 4 阶段 | 第 36～44 课 | MyBatis 进阶高频写法 | 吃透 `#{}`/`${}`、动态 SQL、多表关联、懒加载 |
| 第 5 阶段 | 第 45～54 课 | MyBatis 性能、扩展与源码精通 | 含 `LIKE` 转义、多库 `jdbcType`、代码生成器、代理与源码 |
| 第 6 阶段 | 第 55～68 课 | Spring 全家桶、权限与企业业务 | 含 Jackson 避坑、Boot 3 差异、Maven 排错、RBAC、MP、幂等 |
| 第 7 阶段 | 第 69～76 课 | Redis、消息队列、ES 与 AI 加分 | 会提速、抗高并发、做异步与 AI 智能功能 |
| 第 8 阶段 | 第 77～85 课 | 协作、Linux、Nginx、排障与微服务 | 会上线、会救火查 CPU/OOM、懂团队流程 |
| 第 9 阶段 | 第 86～89 课 | 算法地基与笔试准备 | 80 道高频题规划 + 5 大面试手撕 Java 模板 |
| 第 10 阶段 | 第 90～94 课 | 求职级实战项目（从零到上线） | 攒出能写进简历、可公开访问的真实项目 |
| 第 11 阶段 | 第 95～100 课 | 面试冲刺、HR 面与拿 Offer | 20 题深答、简历、模拟面、HR 面、零成本演示方案 |
| 附录 A～H | — | 词典/双端/50报错/规划/改造/**物料包/乱码/接口测试** | 复制即跑 SQL/Docker/单测，全链路救急手册 |

**2026 年 12 月主流版本校准速查卡（新项目推荐 vs 老公司存量对照）：**

| 技术栈 | 新建学习/求职项目推荐（截至 2026-12） | 老公司存量项目常见 | 升级必看变化 |
| :--- | :--- | :--- | :--- |
| **JDK** | **JDK 25（LTS）** / JDK 21（LTS） | JDK 17 / 21 / 8 | 最低需 JDK 17 才能跑 Spring Boot 3/4 |
| **Spring Boot** | **Spring Boot 4.2** | Spring Boot 3.x | **3.5 已于 2026-06 EOL，4.0 于 2026-12-31 EOL**；Boot 4 默认升级 Jackson 3 |
| **MyBatis Core / Starter** | **`mybatis:3.5.20`** / **`starter:4.1.0`** | `3.5.x` / `3.0.x` | 用法基本不变；Boot 4 用 `starter:4.1.0` |
| **MyBatis-Plus** | **`3.5.19` + `spring-boot4-starter`** | `spring-boot3-starter` | **千万别引错 Boot 3 / Boot 4 starter！** |
| **MySQL / 驱动** | **MySQL 8.4 LTS 或 9.7 LTS** / **`connector-j:26.10.0`** | MySQL 8.0 | **MySQL 8.0 已于 2026-04 EOL**；驱动改为 `YY.M.P` 日历版本 |
| **Redis** | **Redis 8**（`redis:8`） | Redis 7 / 6 | 基础命令与 5 大结构完全兼容 |
| **RabbitMQ** | **RabbitMQ 4**（`rabbitmq:4-management`） | RabbitMQ 3.13 | 核心概念不变，推荐直接上 4.x 镜像 |
| **Excel 流式库** | **Apache Fesod**（`fesod-sheet` / `FesodSheet`） | EasyExcel / FastExcel | 演进路线：`EasyExcel → FastExcel → Apache Fesod` |
| **Spring AI** | **Spring AI 2.1.x**（原生支持 **MCP**） | 1.0.x / 直调 HTTP | 适配 Spring Boot 4 + Jackson 3 |
| **对象存储（S3）** | **RustFS**（`rustfs/rustfs`） / 阿里云 OSS | MinIO（已归档） | **MinIO 开源社区版 2026 年已归档只读且停发免费镜像！** |
| **IDEA / JUnit** | **IDEA 统一安装包**（2025.3+） / **JUnit 6** | Community/Ultimate · JUnit 5 | IDEA 30 天试用后保留免费核心；`@Test` 等用法不变 |

> 💡 **求职定心丸**：外面很多公司存量项目仍在用 `JDK 17/21 + Boot 3.x + MySQL 8.0/8.4`，所以本手册主推 **2026-12 最新稳定版**，同时在关键课程里保留了 **Boot 3 / Jackson 2 / MySQL 8.0 对照提示**，让你既能跟上最新、又不怕进公司看老项目！

---

## 第 0 阶段：电脑地基与开发工具（Windows / Mac 双端）

> 这一阶段专门照顾**从来没写过代码**的人。别急着写程序，先把“工地”和“工具”摆稳。

### 第 1 课：点一下手机按钮，背后发生了什么？（零代码全景图）

**人话讲解：**
想象你打开手机点“查成绩”按钮。手机本身**不保存全校同学的成绩**（否则换台手机就没了），真正干活的是一条分工明确的流水线：

> 📊 **图解 1：一次请求的完整流转（前端 → Nginx → Spring Boot → MyBatis → MySQL / Redis）**（完整矢量图解请双击打开配套离线 `.html` 版查看）

```text
你的手机 / 浏览器（前端：负责长得好看、接点击）
        ↓  发一个请求（例如：我要查张三的成绩）
  网站后台服务器（后端 Java 代码：检查你登录没、算逻辑）
        ↓  把 Java 对象交给 MyBatis 管家
     MyBatis（翻译 + 跑腿管家：发 SQL、把表格结果打包成 Java 对象）
        ↓  通过底层通道 JDBC
   数据库 MySQL（大仓库：把成绩永久存进硬盘）
```

**本课记住 4 个核心角色就够了：**
- **前端**：你眼睛看得到的按钮、页面、图片。
- **后端**：藏在远方机房电脑里算账、管规则的程序（我们要学的就是它！）。
- **数据库**：超级电子表格，专门永久存数据。
- **MyBatis**：夹在 Java 代码和数据库之间的“专业翻译兼跑腿管家”，也是本教程的主角之一。

> ⚠️ **避坑提醒**：很多新手分不清“MyBatis 是不是数据库”。不是！数据库是 MySQL（存数据的仓库）；MyBatis 只是帮你**省力气访问 MySQL** 的 Java 工具包。

🎯 **过关小练习**：用自己的话向朋友解释——外卖软件里你点“提交订单”，前端、后端、MyBatis、MySQL 分别干了啥？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
前端（手机界面）：接点击并把订单内容打包发出去；后端（Java 服务器）：校验登录、算价格、判断库存够不够；MyBatis（翻译跑腿）：把 Java 订单对象翻成 `INSERT` SQL 交给数据库；MySQL（大仓库）：把订单永久存进硬盘。
</details>

---

### 第 2 课：认识电脑文件、路径与命令行黑窗口

**人话讲解：**
平时你用鼠标双击打开文件夹；程序员经常用一个叫“命令行”的黑窗口直接敲字指挥电脑，速度更快、后面连云服务器也必须用它。

**1. 先养成 1 个黄金习惯：建纯英文工作目录**
绝对不要把代码放在桌面或带中文/空格的文件夹（比如 `C:\我的代码\学习 1`），很多工具会因此诡异报错！

**2. Windows、Mac 和 Linux 三端对比操作：**

- 🪟 **Windows**：按 `Win + X`，点「终端 / PowerShell」，敲下面命令建目录并查看：
```powershell
mkdir D:\dev\projects
cd D:\dev\projects
pwd
dir
```
（没有 D 盘就换成 `C:\dev\projects`。）

- 🍎 **Mac**：按 `Cmd + 空格`，输入 `Terminal` 回车打开终端，敲：
```bash
mkdir -p ~/dev/projects
cd ~/dev/projects
pwd
ls -la
```
（`~` 代表你的个人主目录，如 `/Users/zhangsan`。）

- 🐧 **Linux**（Ubuntu / Debian / Rocky / Fedora 桌面版或服务器）：按 `Ctrl + Alt + T` 打开终端（通常默认 `bash`），命令和 Mac **几乎一模一样**：
```bash
mkdir -p ~/dev/projects
cd ~/dev/projects
pwd
ls -la
```
（Linux 的主目录通常是 `/home/zhangsan`，root 用户是 `/root`。）

**3. 什么是“环境变量（PATH）”？**
简单说就是**“常用工具快捷通讯录”**。你不把 Java 装在哪个文件夹记进 `PATH`，每次想运行 Java 都得打一长串地址；记进 `PATH` 后，在任意目录敲 `java` 电脑都认得。
- 🪟 Windows：变量写作 `%JAVA_HOME%`，多个路径之间用英文分号 `;` 隔开。
- 🍎 Mac：写在 `~/.zshrc` 文件里，变量写作 `$JAVA_HOME`，多个路径之间用英文冒号 `:` 隔开。
- 🐧 Linux：写在 `~/.bashrc`（若用 zsh 则为 `~/.zshrc`）文件里，语法与 Mac **完全相同**，改完执行 `source ~/.bashrc` 生效。

> ⚠️ **避坑提醒**：改完环境变量后，**一定要把已经开着的黑窗口/IDEA 全部关掉再重新打开**，否则它读的还是旧通讯录！

🎯 **过关小练习**：在纯英文路径里建好 `projects` 文件夹，并用 `pwd` 打印出它的完整路径。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
实操验收：Windows 看到类似 `D:\dev\projects`、Mac 看到类似 `/Users/你的名字/dev/projects`，确认路径里**没有任何中文和空格**即过关。
</details>

---

### 第 3 课：装好 Java“发动机” JDK 25 / 21（LTS）并跑出 Hello World

**人话讲解：**
你写的 Java 代码是给人看的英文句子（`.java` 文件），电脑 CPU 看不懂。**JDK**（Java 开发工具包）就是装在电脑里的“翻译机 + 运行发动机”，它会把 `.java` 翻译成 `.class` 再跑起来。

**版本怎么选？**
- 2026 年 12 月最新长期支持版是 **JDK 25（LTS）**（2025-09 发布）；**JDK 21（LTS）** 也是目前企业商用极广的主流版本，两者选其一即可（Spring Boot 3/4 最低要求 JDK 17；老公司老项目可能还在用 JDK 8，基础语法 95% 相通）。

**三端安装步骤：**

- 🪟 **Windows**：
  1. 下载 Eclipse Temurin（Adoptium，完全免费无商用授权费）或 Oracle 的 **JDK 25（或 21）Windows x64 `.msi` 安装包**。
  2. 双击安装，勾选 `Set JAVA_HOME variable` 和 `Add to PATH`（省得自己手配！）。
  3. 重开 PowerShell 验证：
```powershell
java -version
javac -version
```

- 🍎 **Mac**：
  1. 先查自己是 **M 芯片（arm64）** 还是 **Intel（x86_64）**：点左上角苹果图标 →「关于本机」，看“芯片/处理器”那一行。
  2. 推荐先装包管家 Homebrew（打开终端运行官网安装命令），然后一键安装：
```bash
brew install --cask temurin@25   # 想装企业存量超多的 21 可改成 temurin@21
# 或直接去 Adoptium 官网下对应 arm64 / x64 的 .pkg 双击安装
java -version
javac -version
```
  3. 如需手动指定 `JAVA_HOME`，在 `~/.zshrc` 末尾加：
```bash
export JAVA_HOME=$(/usr/libexec/java_home -v 25)  # 若装的是 21 则写 -v 21
```
     然后执行 `source ~/.zshrc` 让它立刻生效。

- 🐧 **Linux**（Ubuntu/Debian 或 Rocky/Fedora，注意用 `uname -m` 看是 `x86_64` 还是 `aarch64`）：
  1. 最推荐跨发行版神器 **SDKMAN!**（一行装好并自动配 `JAVA_HOME`）或官方源：
```bash
# 方式一（推荐，任何 Linux 发行版通用）：SDKMAN!
curl -s "https://get.sdkman.io" | bash
source "$HOME/.sdkman/bin/sdkman-init.sh"
sdk install java 25-tem   # 想装 21 写 21-tem

# 方式二（Ubuntu/Debian 使用 Adoptium 源，或下载 .tar.gz 解压配置 PATH）
java -version
javac -version
```
  2. 手动解压 `.tar.gz` 时，在 `~/.bashrc` 末尾加上 `export JAVA_HOME=/opt/jdk-25` 和 `export PATH=$JAVA_HOME/bin:$PATH`，再 `source ~/.bashrc`。

**人生第一个 Java 程序：**
新建文件 `HelloWorld.java`（注意大小写一模一样）：
```java
public class HelloWorld {
    public static void main(String[] args) {
        System.out.println("你好，Java 和 MyBatis！");
    }
}
```
在它所在目录执行：
```bash
javac -encoding UTF-8 HelloWorld.java
java HelloWorld
```
看到屏幕上打印出 `你好，Java 和 MyBatis！` 就大功告成！

> ⚠️ **避坑提醒**：Windows 命令行默认编码有时是 GBK，编译带中文的文件记得加 `-encoding UTF-8`；另外文件名 `HelloWorld.java` 必须和代码里的 `class HelloWorld` 字母大小写完全一致！

🎯 **过关小练习**：把打印内容改成你的名字，重新编译并运行一次。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
把 `System.out.println(...)` 里的文字改成你的名字后，**必须重新执行 `javac -encoding UTF-8 HelloWorld.java` 重新编译**，再执行 `java HelloWorld`，否则跑的还是旧 `.class`！
</details>

---

### 第 4 课：装好写代码神器 IDEA（含三端快捷键与防乱码）

**人话讲解：**
用记事本写代码没有自动补全、没有红色报错波浪线，太折磨人。**IntelliJ IDEA** 是 Java 世界公认最好用的编辑器（**自 2025.3 起已合并为单一统一安装包**，不用再分两个版本下载！首次打开送 30 天 Ultimate 试用，到期后自动保留完全免费的核心功能，还自带基础数据库工具和 Spring/Jakarta 语法高亮；有学校邮箱也可申请完整 Ultimate 教育授权）。

**装完立刻做这 3 项设置：**
1. **全局统一 UTF-8（防中文乱码！）**：打开设置（🪟 `Ctrl + Alt + S` / 🍎 `Cmd + ,`）→ `Editor` → `File Encodings`，把 **Global Encoding**、**Project Encoding**、**Default encoding for properties files** 全选 `UTF-8`，并勾选 `Transparent native-to-ascii conversion`。
2. **开启自动导包**：`Editor` → `General` → `Auto Import`，勾选 `Add unambiguous imports on the fly`。
3. **关联刚才的 JDK**：`File` → `Project Structure` → `SDK` 选择 JDK 25（或 21）。

**最常用的 8 个快捷键对照表：**

| 动作 | 🪟 Windows / 🐧 Linux | 🍎 Mac |
| :--- | :--- | :--- |
| 万能纠错 / 提示 | `Alt + Enter` | `Option + Enter` |
| 自动生成 getter/setter/构造方法 | `Alt + Insert` | `Cmd + N` |
| 格式化代码变整齐 | `Ctrl + Alt + L` | `Cmd + Option + L` |
| 复制当前行 | `Ctrl + D` | `Cmd + D` |
| 删除当前行 | `Ctrl + Y` | `Cmd + Delete` |
| 注释/取消注释 | `Ctrl + /` | `Cmd + /` |
| 全局搜文件/类 | 连按两下 `Shift` | 连按两下 `Shift` |
| 运行当前程序 | `Ctrl + Shift + F10` | `Control + Shift + R` |

> ⚠️ **避坑提醒**：Mac 下载 IDEA 选对 **Apple Silicon** / **Intel**；🐧 Linux 推荐用官方 **JetBrains Toolbox App** 或解压 `.tar.gz`（Ubuntu 也可用 `snap install intellij-idea --classic` 或官方包），快捷键与 Windows 基本一致（`Ctrl`/`Alt`）。

🎯 **过关小练习**：在 IDEA 里新建一个项目，输入 `psvm` 按回车、`sout` 按回车，运行打印一句话。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
输入 `psvm` 回车会生成 `public static void main(String[] args)`，输入 `sout` 回车会生成 `System.out.println();`。点击绿色三角运行能在底部控制台看到打印结果即过关。
</details>

---

### 第 5 课：装好 Maven“下载管家”和 Git“代码后悔药”

**人话讲解：**
- **Maven**：做项目需要用到 MyBatis、MySQL 驱动、Spring 等几十个别人写好的工具包（`.jar` 文件）。Maven 就像“外卖平台”，你在 `pom.xml` 清单里写下名字和版本，它自动去网上下载好。
- **Git**：专门给代码做“存档快照”。改崩了随时一键回退到昨天好使的版本，还能和同事多人一起写同一个项目。

**1. Maven 国内镜像加速（不配会慢到怀疑人生）**
IDEA 自带 Maven，你只需把国内镜像写进 `settings.xml`：
- 🪟 Windows 位置：`C:\Users\你的用户名\.m2\settings.xml`
- 🍎 Mac 位置：`~/.m2/settings.xml`
- 🐧 Linux 位置：`~/.m2/settings.xml`（与 Mac 相同，如 `/home/你的用户名/.m2/settings.xml`）

如果文件不存在就新建一个，填入：
```xml
<settings>
  <mirrors>
    <mirror>
      <id>aliyunmaven</id>
      <mirrorOf>central</mirrorOf>
      <name>阿里云公共仓库</name>
      <url>https://maven.aliyun.com/repository/public</url>
    </mirror>
  </mirrors>
</settings>
```

**2. Git 安装与首次身份设置**
- 🪟 Windows：官网下载 Git for Windows 安装，一路默认即可；顺便设置换行符防误报：
```powershell
git config --global core.autocrlf true
```
- 🍎 Mac：终端运行 `xcode-select --install` 或 `brew install git`，并设置换行符：
```bash
git config --global core.autocrlf input
```
- 🐧 Linux：Ubuntu/Debian 执行 `sudo apt update && sudo apt install -y git`（Fedora/Rocky 用 `sudo dnf install -y git`），换行符同 Mac：
```bash
git config --global core.autocrlf input
```
- 三端都要设置名字和邮箱（以后每条存档记录都会署你的名）：
```bash
git config --global user.name "你的英文或中文名"
git config --global user.email "你的邮箱@example.com"
git --version
```

> ⚠️ **避坑提醒**：`settings.xml` 里的 `mirrors` 如果放在 `<settings>` 外面会直接报错；另外千万别把 `.m2` 目录删了，里面缓存着你下好的所有依赖包。

🎯 **过关小练习**：在终端运行 `git --version` 确认成功，并找到自己电脑上的 `.m2` 文件夹。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
实操验收：终端能打印出 `git version 2.x.x`；并且能找到 `.m2/settings.xml`（Windows 在 `C:\Users\你\.m2\`，Mac 在 `~/.m2/`）。
</details>

---

## 第 1 阶段：Java 编程零基础到核心进阶

> 这一阶段不只教“够学 MyBatis 的语法”，还把**找工作必考的 Java 核心**一次补全。

### 第 6 课：让电脑学会“记东西、做选择、重复干活”

**人话讲解：**
程序干活就三板斧：**变量**（贴标签的小盒子存数据）、**分支 `if`**（看条件决定走哪条路）、**循环 `for`**（同一件事重复做 100 遍）。

```java
public class BasicDemo {
    public static void main(String[] args) {
        int score = 85;             // 整数
        double price = 19.9;        // 小数
        String name = "张三";        // 文字（字符串）
        boolean passed = score >= 60; // 真或假

        if (score >= 90) {
            System.out.println(name + "：优秀");
        } else if (passed) {
            System.out.println(name + "：及格");
        } else {
            System.out.println(name + "：需要补考");
        }

        // 从 1 加到 5
        int sum = 0;
        for (int i = 1; i <= 5; i++) {
            sum += i;
        }
        System.out.println("总和=" + sum);
    }
}
```

**常用基本类型速记：** `int`（普通整数）、`long`（超大整数，如数据库主键 ID，数字末尾加 `L`）、`double`（普通小数，**注意算钱绝不能用 `double`，会丢精度，算钱必须用 `BigDecimal`！**）、`boolean`（true/false）。

> ⚠️ **避坑提醒**：`=` 是“放进去/赋值”，`==` 才是“判断相不相等”。新手写 `if (a = 5)` 会报错；算金额时 `0.1 + 0.2` 等于 `0.30000000000000004`，金融/电商金额一定要用 `BigDecimal`！

🎯 **过关小练习**：写一段代码，循环打印 1 到 100 里所有能被 3 整除的数字。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
参考写法：`for (int i = 1; i <= 100; i++) { if (i % 3 == 0) System.out.println(i); }`（共打印 33 个数，最后一个是 `99`）。
</details>

---

### 第 7 课：面向对象（上）：用“图纸”造出“学生卡片”

**人话讲解：**
如果一个学生有编号、姓名、年龄，你总不能建 `name1`、`name2`、`name100` 一百个变量吧？
**类（`class`）就是图纸**，**对象（`new Student()`）就是按图纸印出来的具体学生卡片**。这就是以后 MyBatis 把数据库一行数据打包成的 `Student` 实体类（POJO / Entity）。

```java
public class Student {
    // 1. 属性（private 表示私密，外部不能乱改）
    private Long id;
    private String name;
    private Integer age;

    // 2. 构造方法（造卡片时的入口）
    public Student() {}

    public Student(Long id, String name, Integer age) {
        this.id = id;
        this.name = name;
        this.age = age;
    }

    // 3. getter / setter（在 IDEA 里按 Alt+Insert / Cmd+N 自动生成！）
    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }
    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
    public Integer getAge() { return age; }
    public void setAge(Integer age) { this.age = age; }
}
```
使用它：
```java
Student s1 = new Student(1L, "张三", 18);
s1.setAge(19);
System.out.println(s1.getName() + " 今年 " + s1.getAge() + " 岁");
```

> ⚠️ **避坑提醒**：实体类里尽量用**包装类**（`Integer`、`Long`）而不是 `int`、`long`！因为数据库字段可能是空的（`NULL`），`Integer` 能表示“没填（`null`）”，而 `int` 默认是 `0`，会把“没考”误当成“考了 0 分”！

🎯 **过关小练习**：仿照 `Student` 写出一个 `Book`（图书类：id、书名、作者、价格 `BigDecimal`），并生成 getter/setter 和 `toString`。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
关键点：`private Long id; private String title; private String author; private BigDecimal price;`（价格一定要用 `BigDecimal` 而不是 `double`！），再按 `Alt+Insert` / `Cmd+N` 一键生成 getter/setter、`toString()` 和无参/全参构造方法。
</details>

---

### 第 8 课：Lombok 省力神器与避坑（告别手写 getter/setter）

**人话讲解：**
每次建实体类都要生成几十行 `getName()`、`setName()`、`toString()`，看代码特别累。**Lombok** 让你在类头顶贴一个标签 `@Data`，编译时它自动帮你把这些样板代码全补上！

**2 步装好它：**
1. IDEA 新版通常自带 Lombok 插件；如果没有，在 `Settings → Plugins` 搜 `Lombok` 安装，并确认开启 `Build, Execution, Deployment → Compiler → Annotation Processors → Enable annotation processing`。
2. 在 Maven `pom.xml` 里加依赖（Spring Boot 3/4 勾选 Lombok 会自动配好；**注意：若使用 JDK 25，Lombok 最低需 `1.18.40+`**，老版本会编译报错！）：
```xml
<dependency>
    <groupId>org.projectlombok</groupId>
    <artifactId>lombok</artifactId>
    <optional>true</optional>
</dependency>
```

**最常用的 4 个注解：**
```java
@Data                  // 自动生成 getter/setter/toString/equals/hashCode
@NoArgsConstructor     // 自动生成无参构造方法（MyBatis 反射常需要！）
@AllArgsConstructor    // 自动生成全参构造方法
public class Student {
    private Long id;
    private String name;
    private Integer age;
}
```
- **`@Slf4j`**：贴在 Service/Controller 类上，直接就能写 `log.info("下单成功 id={}", id);`。
- **`@RequiredArgsConstructor`**：只给 `final` 字段生成构造方法，Spring 推荐的构造注入神器！

> ⚠️ **避坑提醒（Lombok 3 大常见坑！）**：
> 1. 实体类有继承关系时，子类贴 `@Data` 默认不会比较父类字段！需要加 **`@EqualsAndHashCode(callSuper = true)`** 和 `@ToString(callSuper = true)`。
> 2. 两个对象互相引用（如 `Student` 里有 `List<Order>`、`Order` 里有 `Student`）时，`@Data` 自动生成的 `toString()` 会无限递归导致 **`StackOverflowError`**！用 `@ToString(exclude = "orders")` 排除一方。
> 3. **记得保留无参构造方法**：一旦写了 `@AllArgsConstructor`，Java 不再送你默认无参构造，一定要同时加 **`@NoArgsConstructor`**，否则 MyBatis/Jackson 反序列化会报错！

**顺带认识现代 Java 神器：`record` 记录类（写 DTO/VO 一行搞定！）**
在 JDK 17/21/25 里，如果只是用来**只读传数据**（比如接口返回给前端的 `StudentVO`），甚至连 Lombok 都不用：
```java
public record StudentVO(Long id, String name, Integer age) {}
```
编译器自动送你全参构造、`id()`/`name()` 读取器、`equals`、`hashCode` 和 `toString`——而且所有字段默认**不可变**！
（小提醒：MyBatis 传统实体如果依赖无参构造和 `setter`，仍用普通 `class + Lombok`；`record` 最适合做**请求参数 DTO / 返回结果 VO**。）

🎯 **过关小练习**：给一个继承了 `BaseEntity` 的 `Book` 类用 Lombok 注解，确保 `equals` 会比较父类字段 `id`，且保留无参构造。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
参考注解：`@Data @NoArgsConstructor @AllArgsConstructor @EqualsAndHashCode(callSuper = true) @ToString(callSuper = true) public class Book extends BaseEntity { ... }`。
</details>

---

### 第 9 课：面向对象（下）：封装、继承、多态与接口

**人话讲解：**
- **封装**：把属性藏进 `private`，只留安全的门（方法）让人改（比如 age 不能改成 -5）。
- **继承（`extends`）**：儿子继承爸爸的共同属性（例如 `BaseEntity` 放创建/更新时间，所有表对应的实体类都继承它，少写重复代码）。
- **多态**：同样喊一声“发通知！”，短信类发短信、邮件类发邮件——调用方只管喊，不用关心具体是谁。
- **接口（`interface`）**：**极其重要！** 接口就是“只写菜单、不写做菜步骤的纸条”。在 MyBatis 里，你只写 `StudentMapper` 接口（定好有哪些查库方法），**具体的干活代码全由 MyBatis 自动帮你补上**！

```java
public interface Notifier {
    void send(String msg); // 只定规矩，没有大括号实现
}

public class SmsNotifier implements Notifier {
    @Override
    public void send(String msg) {
        System.out.println("发送短信：" + msg);
    }
}
```

> ⚠️ **避坑提醒**：Java 的类只能“单继承”（一个亲爸），但可以实现多个接口（能签好多份合同）。

🎯 **过关小练习**：再写一个 `EmailNotifier` 实现 `Notifier`，体会用 `Notifier n = new EmailNotifier(); n.send("hi");` 调用。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
参考写法：`public class EmailNotifier implements Notifier { @Override public void send(String msg) { System.out.println("发送邮件：" + msg); } }`。用接口类型接收体现了**多态**——以后换微信通知只需再加一个实现类。
</details>

---

### 第 10 课：`String` 不可变、包装类、`==` / `equals` / `hashCode`（面试必考！）

**人话讲解：**
1. **`String` 不可变**：你以为改了字符串，其实 Java 在内存里偷偷造了一个新的！所以**在循环里拼几万次字符串，一定要用 `StringBuilder`**，否则会生成几万个垃圾对象卡爆内存。
2. **`==` 和 `equals` 的区别**：
   - `==`：基本类型比**值**；对象比**是不是内存里同一张卡片（地址）**。
   - `equals`：默认也比地址，但 `String`、`Integer` 等重写了它，用来比**内容一不一样**！
3. **`equals` 和 `hashCode` 为什么必须一起重写？**
   以后把对象放进 `HashSet` 或当 `HashMap` 的钥匙时，系统先看 `hashCode` 找抽屉，再看 `equals` 确认是不是同一个东西。只改一个不改另一个，会出现“明明一模一样的对象却存了两份/找不到”的灵异 bug！
4. **包装类缓存坑**：`Integer a = 127, b = 127;` 用 `==` 是 `true`，但 `Integer c = 128, d = 128;` 用 `==` 是 **`false`**！（因为 `-128~127` 有缓存）。**比大小一律用 `.equals()`！**

```java
String s1 = new String("abc");
String s2 = new String("abc");
System.out.println(s1 == s2);      // false！地址不同
System.out.println(s1.equals(s2)); // true！内容相同
```

> ⚠️ **避坑提醒**：比较字符串怕空指针？把确定的常量放左边：`"admin".equals(username)`，就算 `username` 是 `null` 也不会炸！

🎯 **过关小练习**：解释为什么 `new Integer(100) == new Integer(100)` 是 `false`，而用 `equals` 是 `true`。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
`new Integer(100)` 每次都会在堆里新建两个不同的对象，内存地址不同，所以 `==` 比地址返回 `false`；而 `Integer` 重写了 `equals()` 方法，比较的是里面的数值 `100`，所以返回 `true`。
</details>

---

### 第 11 课：装很多数据的箱子：`List`、`Set`、`Map` 与 `HashMap` 原理

**人话讲解：**
- **`List`（有序、可重复，代表：`ArrayList`）**：像排队买奶茶，有 0、1、2 号位置，同一个人能排两次。
- **`Set`（无序、自动去重，代表：`HashSet`）**：像点名册，同一个名字放进去两次也只留一份。
- **`Map`（成对存：钥匙→值，代表：`HashMap`）**：像字典，输入“学号（key）”秒查出“学生对象（value）”。

```java
List<String> names = new ArrayList<>();
names.add("张三");
names.add("李四");

Map<Long, String> map = new HashMap<>();
map.put(1L, "张三");
System.out.println(map.get(1L)); // 输出：张三
```

> 📊 **图解 2：HashMap（JDK 8+）数组 + 链表 + 红黑树结构**（完整矢量图解请双击打开配套离线 `.html` 版查看）

**面试必考：`HashMap`（JDK 8+）为什么找东西这么快？**
把它想成一排带编号的储物柜（**数组**）：
1. 把钥匙（key）算一下哈希值，直接算出它该放**第几号柜子**（一步直达，不用从头翻！）。
2. 如果两个不同钥匙不小心算到了同一个柜子（**哈希冲突**），就用一条**链表**串在后面。
3. 同一柜子里串得太长（链表长度 ≥ 8 且总数组 ≥ 64），就自动升级成**红黑树**（查找速度从慢慢挨个翻变成秒查）。
4. 放太满了（超过容量 × 负载因子 `0.75`），就自动**扩容成 2 倍**。

> ⚠️ **避坑提醒**：`HashMap` **不是线程安全的**！多人同时往同一个 `HashMap` 里塞数据可能出问题（多线程要用第 17 课的 `ConcurrentHashMap`）。

🎯 **过关小练习**：给一个 `List<String>` 包含 `["苹果","香蕉","苹果"]`，用 `HashMap<String, Integer>` 统计每种水果出现了几次。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
参考写法：`Map<String, Integer> count = new HashMap<>(); for (String f : fruits) { count.put(f, count.getOrDefault(f, 0) + 1); }`，最终输出 `{苹果=2, 香蕉=1}`。
</details>

---

### 第 12 课：贴标签与安全气囊：泛型、枚举、注解与异常

**人话讲解：**
- **泛型 `<T>`**：在箱子外面贴牌子 `List<Student>`，规定只能装学生，装错编译阶段就直接拦住。
- **枚举 `enum`**：限定状态只能选固定几种（比如订单状态只能是 `UNPAID`、`PAID`、`CANCELLED`），告别满天飞的“数字 1 还是 2 谁记得住”。
- **注解 `@XXX`**：贴在类/方法上的“便利贴”，本身不干活，但框架看到它就会执行特殊规则（比如 `@Override`、`@Param`、`@Transactional`）。
- **异常处理 `try-catch-finally`**：程序运行出错时（比如除零、连不上网）套个安全气囊，别直接崩给用户看白屏。

```java
public enum OrderStatus { UNPAID, PAID, CANCELLED }

try {
    int x = 10 / 0;
} catch (ArithmeticException e) {
    System.out.println("出错啦，别崩：" + e.getMessage());
} finally {
    System.out.println("不管成没成，最后都会执行这里（常用来关资源）");
}
```

> ⚠️ **避坑提醒**：千万不要写空的 `catch (Exception e) {}` 把报错悄悄吞掉！出了问题连日志都找不到，排查到半夜哭都来不及。

🎯 **过关小练习**：写出一个包含“男/女”的 `Gender` 枚举，并给它加上 `code`（1/2）和 `desc`（男/女）字段。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
参考写法：`public enum Gender { MALE(1, "男"), FEMALE(2, "女"); private final int code; private final String desc; Gender(int code, String desc) { this.code = code; this.desc = desc; } public int getCode() { return code; } public String getDesc() { return desc; } }`。
</details>

---

### 第 13 课：`LocalDateTime` 日期时间与“差 8 小时”时区大坑

**人话讲解：**
老教程喜欢用 `java.util.Date` 和 `SimpleDateFormat`（超级难用，而且 **`SimpleDateFormat` 多线程不安全，会串时间！**）。在 JDK 8+ 新项目里，**统一用 `java.time` 新日期包**：
- **`LocalDate`**：只存年月日（如生日 `2000-05-01`），对应 MySQL `DATE`。
- **`LocalTime`**：只存时分秒（如 `09:30:00`），对应 MySQL `TIME`。
- **`LocalDateTime`**：年月日时分秒（如下单时间 `2026-12-26 16:30:00`），对应 MySQL `DATETIME`。

```java
LocalDateTime now = LocalDateTime.now();
LocalDateTime nextWeek = now.plusDays(7);
String text = now.format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss"));
```

**新手前 5 大高频 bug：数据库时间返给前端差了 8 小时！**
原因：中国是东八区（`UTC+8`），如果 MySQL、Linux 服务器或 JDBC 连接没统一时区，它就按伦敦时间 `UTC` 给你转了！

**全链路 4 处统一（一次配好再也不差 8 小时！）：**
1. **JDBC URL**：必须加 `serverTimezone=Asia/Shanghai`。
2. **Spring Boot `application.yml`**：
```yaml
spring:
  jackson:
    time-zone: GMT+8
    date-format: yyyy-MM-dd HH:mm:ss
```
3. **实体类字段**（如果需要自定义某一个字段格式）：
```java
@JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
private LocalDateTime createdAt;
```
4. **Linux / Docker 容器**：启动时加环境变量 `-e TZ=Asia/Shanghai`。

> ⚠️ **避坑提醒**：格式字符串里 **`HH`（大写，24 小时制）** 和 `hh`（小写，12 小时制）、**`MM`（月）** 和 `mm`（分）、**`yyyy`（普通年）** 和 `YYYY`（跨年周，12 月底可能变成下一年！）千万别写错！

🎯 **过关小练习**：找出日期格式 `"YYYY-MM-dd hh:mm:ss"` 里的两处隐藏 bug 并改正。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
两处 bug：① `YYYY` 是**跨年周年份**（12 月底可能误算成下一年），应改成 **`yyyy`**；② `hh` 是 **12 小时制**（下午 4 点会变成 `04`），应改成 **`HH`**（24 小时制）。正确写法：`yyyy-MM-dd HH:mm:ss`。
</details>

---

### 第 14 课：简洁写法与“X 光眼”：Lambda、Stream 与反射入门

**人话讲解：**
- **Lambda + Stream**：以前从 100 个学生里挑出“年龄 ≥ 18 的姓名清单”要写十行 `for` + `if`；现在像工厂流水线一样一行写完：
```java
List<String> adultNames = students.stream()
        .filter(s -> s.getAge() >= 18)
        .map(Student::getName)
        .toList();
```
- **反射（Reflection）**：正常写代码是“已知类名去 `new`”；**反射是框架的 X 光眼**——程序跑起来以后，只拿到一个字符串 `"com.demo.Student"`，就能偷看它有哪些字段、调用它的方法、甚至读到上面的注解。**MyBatis 把数据库列塞进你对象、Spring 帮你创建对象，底层全靠反射！**

```java
Class<?> clazz = Class.forName("Student");
System.out.println("类里有多少字段：" + clazz.getDeclaredFields().length);
```

> ⚠️ **避坑提醒**：平时写业务代码**尽量少直接写反射**（难读且稍慢），但你必须看懂它，否则学源码永远像看魔术。

🎯 **过关小练习**：用 Stream 把 `[1, 2, 3, 4, 5, 6]` 里的偶数挑出来并乘以 10，收集成新列表。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
参考写法：`List<Integer> res = List.of(1,2,3,4,5,6).stream().filter(x -> x % 2 == 0).map(x -> x * 10).toList();`，输出 `[20, 40, 60]`。
</details>

---

### 第 15 课：文件读写 IO 与网络编程初体验

**人话讲解：**
- **IO（Input/Output）**：就是让程序把数据**读进内存（Input）** 或 **存进硬盘/发出去（Output）**。用完文件流记得放进 `try (...)` 里，Java 会帮你自动关闭，防止文件被占死。
```java
try (var reader = java.nio.file.Files.newBufferedReader(java.nio.file.Path.of("a.txt"))) {
    System.out.println(reader.readLine());
}
```
- **网络编程本质（Socket）**：两台电脑之间就像打电话，IP 地址是“大楼地址”，端口号（比如 MySQL `3306`、网站 `8080`）是“房间号”，接通后两边互相发字节流。后面学的 HTTP、JDBC 连数据库、Redis 通信，底层全基于它。

> ⚠️ **避坑提醒**：写文件路径时**在 Windows 和 Mac 上统一使用 `/`**（如 `D:/dev/a.txt`），Java 在 Windows 上也能识别正斜杠，还不用写成 `\\` 转义。

🎯 **过关小练习**：用 `Files.writeString` 和 `Files.readString` 往当前目录写入一句话再读出来。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
参考写法：`Path p = Path.of("test.txt"); Files.writeString(p, "你好"); System.out.println(Files.readString(p));`（默认使用 UTF-8 编码，不会乱码）。
</details>

---

### 第 16 课：多线程、`synchronized` 与线程池

**人话讲解：**
一个程序默认只有 1 个服务员（主线程）挨个干活；同时来 100 个客户就会排长队。**多线程**就是多雇几个服务员并行干活。

**危险！并发卖票事故：**
如果 2 个服务员同时看到“剩最后 1 张票”，都卖了出去，票就卖重了！
解法：给关键代码加把锁 **`synchronized`**（进洗手间先锁门，出来下一个人才能进）。

**为什么工作中一定要用“线程池（`ThreadPoolExecutor`）”？**
每来一个请求就临时招一个新员工、干完立刻开除，太费劲还会招爆内存！线程池就是“**固定养一队常驻员工 + 一个排队区**”，重复复用。

**面试必问：线程池 7 大核心参数人话版：**
核心员工数、最大员工数、临时工空闲多久解雇、时间单位、排队队列、招人工厂、**排满实在接不了怎么办（拒绝策略）**。

> ⚠️ **避坑提醒**：真实业务里尽量**别直接用 `Executors.newFixedThreadPool()`**，因为它默认的排队队列无限长，请求一多能把内存撑爆！推荐自己 `new ThreadPoolExecutor(...)` 明确写死队列上限。

**面试加分新特性：虚拟线程（Virtual Threads，JDK 21+ 正式 / JDK 25 更成熟）**
传统平台线程（一个 Java 线程对应一个操作系统线程）太重，开几千个就内存吃紧。**虚拟线程**由 JVM 调度、极其轻量，轻松开几万个专门应对**等数据库/等第三方 HTTP 接口的 IO 密集业务**！在 Spring Boot 3.2+ / 4.x 里只需 `application.yml` 加一行即可开启：
```yaml
spring:
  threads:
    virtual:
      enabled: true
```

🎯 **过关小练习**：说出“核心线程数 2、队列容量 3、最大线程数 5”时，突然同时来了 6 个任务，第 6 个任务是进队列还是新建临时线程？（提示：队列 3 满了，第 6 个会触发新建第 3 个线程！）

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
进**新建的第 3 个非核心线程（临时线程）**！因为核心 2 个忙着，队列 3 个也已排满（2 + 3 = 5），第 6 个任务就会触发创建新线程（直到最大线程数 5）。
</details>

---

### 第 17 课：并发进阶：`ThreadLocal`、`ConcurrentHashMap`、`volatile`、CAS

**人话讲解：**
1. **`ThreadLocal`（每个线程专属的储物柜）**：谁放进去的东西只有自己看得见，别人看不见！Spring 存“当前登录用户”、MyBatis 的 `PageHelper` 存“分页参数”全靠它。
   - **面试必问内存泄漏坑**：用完一定要在 `finally` 里调 **`remove()`**！否则线程池复用线程时，上一位客人的数据可能串到下一位客人身上，还会占着内存不放。
2. **`ConcurrentHashMap`**：多线程安全版 `HashMap`。JDK 8 里用“锁单个桶头节点 + CAS”，性能比老版本锁整张表高得多。
3. **`volatile`**：保证“一个人改了变量，其他人立刻能看见最新值（**可见性**）”，并禁止乱排执行顺序（**有序性**）；但**不保证 `i++` 这种组合操作安全（原子性）**！
4. **CAS（Compare And Swap，比较并交换）**：一种“乐观不加锁”的抢法——“我觉得现在应该是 10，如果真是 10，就帮我改成 11；如果已经被别人改了，我就重试一遍。”

> ⚠️ **避坑提醒**：在线程池里用 `ThreadLocal` 不调 `remove()`，轻则内存泄漏，重则发生“张三登录看到了李四的订单”的严重事故！

🎯 **过关小练习**：用一句话区分 `synchronized`（悲观锁）和 `CAS`（乐观锁）。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
`synchronized` 是**悲观锁**（假设一定有人抢，先关门锁住再干活）；`CAS` 是**乐观锁**（假设大概率没人抢，不锁门，改之前看一眼值还是不是预期值，变了就重试）。
</details>

---

### 第 18 课：`CompletableFuture` 异步编排（并行查多接口提速神器）

**人话讲解：**
商品详情页要同时查 3 件事：① 商品基本资料（耗时 200ms）② 实时库存（耗时 200ms）③ 用户评价（耗时 200ms）。
- **串行挨个查**：`200 + 200 + 200 = 600ms`。
- **用 `CompletableFuture` 并行查**：3 个人同时出发，**总耗时只要最慢的那一个 ≈ `200ms`！**（实际工作中用得比裸 `new Thread` 多得多！）

```java
// 务必传入自定义业务线程池，别用默认的公共 ForkJoinPool！
CompletableFuture<Course> courseFuture = CompletableFuture.supplyAsync(
        () -> courseMapper.findById(id), bizExecutor);
CompletableFuture<Integer> stockFuture = CompletableFuture.supplyAsync(
        () -> stockService.getStock(id), bizExecutor);
CompletableFuture<List<Review>> reviewFuture = CompletableFuture.supplyAsync(
        () -> reviewService.listTop(id), bizExecutor);

// 等 3 个全部完成再拼装结果（加超时保护，防卡死！）
CompletableFuture.allOf(courseFuture, stockFuture, reviewFuture)
        .get(2, TimeUnit.SECONDS);

CourseDetailDTO dto = new CourseDetailDTO(
        courseFuture.join(), stockFuture.join(), reviewFuture.join());
```

**常用 3 招：**
- `supplyAsync(...)`：有返回值；`runAsync(...)`：无返回值。
- `thenApply(...)`：拿到上一步结果继续加工。
- `exceptionally(ex -> fallback)`：出错时优雅返回默认值，不拖垮整个页面。

> ⚠️ **避坑提醒（线上大坑！）**：
> 1. **一定要传自定义线程池 `bizExecutor`**！不传的话默认共用全局 `ForkJoinPool.commonPool()`（大小只有 CPU 核数-1），遇到慢 IO 接口会把整个程序拖瘫。
> 2. **永远不要裸调 `.join()` 不设超时**，以及记得：**Spring 的 `@Transactional` 事务不会自动传播到子线程里**！

🎯 **过关小练习**：如果想在“查评价”超时或报错时不影响“商品资料+库存”正常显示（评价返回空列表），该给 `reviewFuture` 链式加上哪个方法？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
给 `reviewFuture` 链式加上 **`.exceptionally(ex -> List.of())`**（兜底返回空列表），这样评价接口挂掉或出错时不会连带拖垮整个商品详情页！
</details>

---

### 第 19 课：JVM 内存区域与垃圾回收（GC）人话版

**人话讲解：**
Java 程序为什么能在 Windows 和 Mac 上写一份代码到处跑？因为有 **JVM（Java 虚拟机）** 坐在中间当翻译。它把内存分成几个房间：
- **堆（Heap）**：最大的公共仓库，所有 `new` 出来的对象（比如 `Student`）全放这；**GC（垃圾回收保洁阿姨）**主要就在这打扫没人要的对象。
- **虚拟机栈（Stack）**：每个线程专属的小桌子，放方法调用记录和局部变量。方法跑完桌子一清，不用等保洁。
- **元空间（Metaspace）**：放类图纸信息的地方（JDK 8 以后取代了老的永久代）。

**面试高频：怎么知道对象是不是“垃圾”？**
从一些“绝对活着的大树根（GC Roots，如栈里的局部变量、静态变量）”出发顺藤摸瓜，**摸不到的对象**就说明再也没人用了，保洁阿姨会清走。常见清理方法：分代回收（新生代对象大多“朝生夕死”用复制法，老年代用标记-整理/清除法）。

> ⚠️ **避坑提醒**：Java 有 GC 不代表不会爆内存（OOM）！如果你一直把数据塞进一个静态 `List` 里永不清空，保洁阿姨也不敢扫它，早晚崩掉。

🎯 **过关小练习**：`Student s = new Student();` 这行代码里，变量 `s` 放在哪？`new Student()` 这个真实对象放在哪？（答：`s` 在栈里，对象本身在堆里。）

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
引用变量 `s`（存放地址）位于当前线程的**虚拟机栈**的栈帧里；`new Student()` 这个真实对象本体位于**堆（Heap）**里。
</details>

---

### 第 20 课：后端高频 6 大设计模式专课

**人话讲解：**
设计模式就是前人总结的“好用的代码套路”，面试问得最多、工作中也最实用的是这 6 个：

| 模式 | 一句话人话 | 真实业务 / 框架例子 |
| :--- | :--- | :--- |
| **策略模式** | 把一堆 `if-else` 拆成独立“策略卡片”，按类型选一张 | 支付宝/微信/银行卡支付，不用写 500 行 `if-else` |
| **工厂模式** | 要什么对象别自己 `new`，找工厂要 | Spring `BeanFactory`、MyBatis `SqlSessionFactory` |
| **单例模式** | 整个程序里永远只有 1 个实例，省内存 | 工具类、配置中心（常用双检锁 `volatile` 或枚举写法） |
| **代理模式** | 找个中介替你办事，前后偷偷加日志/事务/检查 | Spring AOP、MyBatis `MapperProxy` 动态代理 |
| **模板方法** | 爸爸定好大流程，具体几步留给儿子填 | `JdbcTemplate`、各种支付回调抽象父类 |
| **责任链模式** | 一关一关往下传，每关决定放行还是拦下 | 登录/权限拦截器、MyBatis 插件 `Interceptor` 链 |

> ⚠️ **避坑提醒**：面试被问单例模式时，记得写 **双检锁（DCL）+ `volatile`** 或者 **枚举单例**，解释清楚为什么“懒汉式不加锁在多线程下会造出两个对象”。

🎯 **过关小练习**：如果要给商城加 4 种会员折扣（普通/白银/黄金/钻石），你会用哪种模式代替一长串 `if-else`？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
**策略模式**！把每种会员折扣拆成实现同一 `DiscountStrategy` 接口的小类，放进 `Map<MemberType, DiscountStrategy>` 里按会员等级取出直接算，新增等级不用改原有 `if-else`。
</details>

---

## 第 2 阶段：数据库与 MySQL 底层

> 先把 SQL 写顺，再把面试最爱追问的 MySQL 底层原理吃透。这一阶段直接决定你后面学 MyBatis 顺不顺！

### 第 21 课：装好 MySQL 8.4 / 9.7 LTS 与可视化工具 DBeaver（Win / Mac / Linux）

**人话讲解：**
MySQL 是存数据的“大仓库服务”（在后台默默跑着），**DBeaver** 是免费好用的“Excel 风格窗口”，让你用鼠标也能看表、写 SQL（当然用 Navicat 也可以）。

**三端安装与启停：**
- 🪟 **Windows**：
  1. 去官网下载 **MySQL 8.4 LTS（或 9.7 LTS）** 安装包（注：**MySQL 8.0 已于 2026-04 停止官方维护 EOL**，新装推荐 8.4 LTS 或 9.7 LTS），安装时记住你设的 `root` 密码（本地学习可设简单点，如 `123456`，**但线上服务器绝对禁止弱密码！**）。
  2. 启停服务：按 `Win + R` 输入 `services.msc` 找到 `MySQL84`（或 `MySQL80`）右键启动/停止，或管理员 PowerShell 执行 `net start mysql84`。
- 🍎 **Mac**：
  1. 用 Homebrew 一键装（自动适配 M 芯片和 Intel）：
```bash
brew install mysql@8.4   # 或 brew install mysql 安装最新稳定版（如 9.7 LTS）
brew services start mysql@8.4
mysql_secure_installation   # 按提示设置 root 密码
```
  2. 停止服务：`brew services stop mysql@8.4`（或 `brew services stop mysql`）。

- 🐧 **Linux**：
  1. 最省心方式：直接用 Docker 跑 `mysql:8.4`（见第 80 课），或用系统包管理器安装：
```bash
# Ubuntu / Debian
sudo apt update && sudo apt install -y mysql-server
sudo systemctl enable --now mysql    # 开机自启并立刻启动
sudo mysql_secure_installation       # 设置 root 密码与安全加固
```
  2. 查看状态 / 停止：`sudo systemctl status mysql`、`sudo systemctl stop mysql`；DBeaver 在 Linux 上可下载 `.deb` / `.rpm` 或 Flatpak 安装。

**连接验证：** 打开 DBeaver → 新建连接 → 选 `MySQL` → 主机 `127.0.0.1`、端口 `3306`、用户名 `root`、填密码 → 测试连接（第一次会提示自动下载驱动，点下载即可）。

> ⚠️ **避坑提醒（超级重要！）**：
> 1. 建库务必选编码 **`utf8mb4`**（支持中文和 emoji 表情，老的 `utf8` 在 MySQL 里其实是阉割版）。
> 2. Windows 和 Mac 默认**不区分表名大小写**，但部署到 **Linux 服务器后默认严格区分**！从今天起，**库名、表名、列名一律全小写加下划线**（例如 `student`、`user_order`）！

🎯 **过关小练习**：在 DBeaver 里成功连上本地 MySQL，执行 `SELECT VERSION();` 看到 `8.x`。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
实操验收：在 DBeaver SQL 编辑器里执行 `SELECT VERSION();`，看到 `8.0.x` 或 `8.4.x` 即连库成功。
</details>

---

### 第 22 课：SQL 入门：建库建表与单表增删改查

**人话讲解：**
SQL 就是你指挥数据库干活的“标准口令”。**以后全课都会用下面这两张表！**

```sql
CREATE DATABASE IF NOT EXISTS learn_mybatis DEFAULT CHARACTER SET utf8mb4;
USE learn_mybatis;

CREATE TABLE student (
    id         BIGINT       PRIMARY KEY AUTO_INCREMENT COMMENT '主键编号',
    name       VARCHAR(50)  NOT NULL COMMENT '姓名',
    age        INT          NOT NULL DEFAULT 18 COMMENT '年龄',
    class_name VARCHAR(50)  NOT NULL DEFAULT '一班' COMMENT '班级',
    created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'
) COMMENT '学生表';
```

**四大口令（CRUD）：**
```sql
-- 增 (Create)
INSERT INTO student (name, age, class_name) VALUES ('张三', 18, '一班'), ('李四', 20, '一班'), ('王五', 19, '二班');

-- 查 (Read)
SELECT id, name, age, class_name FROM student WHERE age >= 19;

-- 改 (Update) —— 一定要记得写 WHERE！
UPDATE student SET age = 21 WHERE name = '李四';

-- 删 (Delete) —— 一定要记得写 WHERE！
DELETE FROM student WHERE name = '王五';
```

> ⚠️ **避坑提醒**：`UPDATE` 和 `DELETE` **忘了写 `WHERE`** 会把整张表的数据全改/全删掉！上线前每写一条改删语句，先把它改写成 `SELECT` 确认影响哪几行。

🎯 **过关小练习**：自己再建一张 `student_card`（学生证表：`id`、`student_id`、`card_no`）和 `user_order`（订单表：`id`、`student_id`、`order_no`、`total_amount`、`status`），各插 2 条测试数据。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
参考建表关键点：`student_card` 里 `student_id BIGINT NOT NULL UNIQUE`（保证一对一）；`user_order` 里 `order_no VARCHAR(40) NOT NULL UNIQUE`、`total_amount DECIMAL(10, 2) NOT NULL`。完整可复制 SQL 见**附录 F.1**。
</details>

---

### 第 23 课：SQL 进阶：筛选、排序、分页、分组与 `JOIN` 多表

**人话讲解：**
真实业务不可能只查全表，还要做排行榜、分页、统计汇总和“拼两张表”。

```sql
-- 1. 排序 + 分页：查第 1 页（每页 2 条）年龄最大的学生
SELECT id, name, age FROM student
ORDER BY age DESC, id ASC
LIMIT 0, 2; -- 偏移量=(页码-1)*每页条数

-- 2. 分组统计：每个班有几人、平均年龄多少（只看人数 >= 1 的班）
SELECT class_name, COUNT(*) AS cnt, AVG(age) AS avg_age
FROM student
GROUP BY class_name
HAVING cnt >= 1;

-- 3. 多表联查：LEFT JOIN（左表全保留，右表没匹配上补 NULL）
SELECT s.id, s.name, o.order_no, o.total_amount
FROM student s
LEFT JOIN user_order o ON s.id = o.student_id;
```

**`INNER JOIN` vs `LEFT JOIN` 一句话分清：**
- `INNER JOIN`：两边都有才留（只要下过单的学生）。
- `LEFT JOIN`：左边全留（所有学生都列出来，没下单的订单号显示 `NULL`）。

**SQL 执行顺序（面试常考，别和书写顺序搞混！）：**
`FROM / JOIN` → `WHERE`（先筛选行）→ `GROUP BY` → `HAVING`（再筛选分组）→ `SELECT` → `DISTINCT` → `ORDER BY` → `LIMIT`。

> ⚠️ **避坑提醒**：`WHERE` 里不能用 `COUNT(*)` 这种统计函数，统计后的过滤必须放进 `HAVING`；平时**少写 `SELECT *`**，只写需要的列名（省流量、还能用到覆盖索引）。

🎯 **过关小练习**：写出一条 SQL，统计每位学生名下一共有几笔订单（没下单的学生数量显示 `0`）。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
参考 SQL：`SELECT s.id, s.name, COUNT(o.id) AS order_cnt FROM student s LEFT JOIN user_order o ON s.id = o.student_id GROUP BY s.id, s.name;`。**注意必须用 `COUNT(o.id)` 而不是 `COUNT(*)`**，否则没下单的学生也会被误算成 1！
</details>

---

### 第 24 课：SQL 窗口函数（`ROW_NUMBER` / `RANK`）与 5 道手撕真题

**人话讲解：**
`GROUP BY` 分组后会把多行“压扁成 1 行”，你看不到组内每个人的明细。**窗口函数（MySQL 8.0+ 原生支持）** 像给每个班单独画个“窗口”，**不压扁行数，还能在窗口内排名、算累计、取上一行！**

**3 个排名函数一眼分清（假设分数为 `95, 95, 80`）：**
- **`ROW_NUMBER()`**：`1, 2, 3`（不并列，硬排顺序，最常用于“每组取 Top N”）
- **`RANK()`**：`1, 1, 3`（允许并列，但会跳过第 2 名）
- **`DENSE_RANK()`**：`1, 1, 2`（允许并列，不跳名次）

**面试高频 5 道手撕 SQL 真题（含完整解法）：**

**真题 1：查每个班年龄最大的前 2 名学生（每组 Top N）**
```sql
SELECT id, name, class_name, age FROM (
    SELECT id, name, class_name, age,
           ROW_NUMBER() OVER (PARTITION BY class_name ORDER BY age DESC, id ASC) AS rn
    FROM student
) t
WHERE rn <= 2;
```

**真题 2：查第二高的薪水（没有则返回 `NULL`）**
```sql
SELECT IFNULL(
    (SELECT DISTINCT salary FROM emp ORDER BY salary DESC LIMIT 1, 1),
    NULL
) AS second_salary;
```

**真题 3：找出重复的手机号及出现次数**
```sql
SELECT phone, COUNT(*) AS cnt FROM sys_user GROUP BY phone HAVING cnt > 1;
```

**真题 4：查订单超过 3 笔且总消费 ≥ 500 的学生**
```sql
SELECT student_id, COUNT(*) AS order_cnt, SUM(total_amount) AS total_spent
FROM user_order
WHERE status = 1
GROUP BY student_id
HAVING order_cnt > 3 AND total_spent >= 500;
```

**真题 5：查“连续 3 天登录”的用户 ID（经典难题！）**
```sql
-- 思路：登录日期减去行号天数，连续日期算出来的基准日完全相同！
SELECT DISTINCT user_id FROM (
    SELECT user_id,
           DATE_SUB(login_date, INTERVAL ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) DAY) AS grp
    FROM (SELECT DISTINCT user_id, login_date FROM user_login) d
) t
GROUP BY user_id, grp
HAVING COUNT(*) >= 3;
```

> ⚠️ **避坑提醒**：窗口函数不能直接写在 `WHERE` 里！必须先套一层子查询（或 `CTE WITH ... AS`）再在外面写 `WHERE rn <= 2`。

🎯 **过关小练习**：如果想查“每个部门工资并列第一的所有员工”（两个最高薪都要查出来），应该选 `ROW_NUMBER()` 还是 `DENSE_RANK()`？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
选 **`DENSE_RANK()`**（或 `RANK()`），因为并列第一都会拿到名次 `1`，外面筛选 `WHERE rk = 1` 就能把所有并列最高薪全查出来；用 `ROW_NUMBER()` 只会随机留 1 个人！
</details>

---

### 第 25 课：数据库设计规范、约束与事务 ACID

**人话讲解：**
- **常用字段选型**：主键 ID 用 `BIGINT`（别用 `INT`，21 亿条就满了）；金额用 **`DECIMAL(10, 2)`**（千万别用 `FLOAT/DOUBLE`）；状态用 `TINYINT`；时间用 `DATETIME`。
- **常用约束**：`PRIMARY KEY`（唯一身份证）、`NOT NULL`（必填）、`UNIQUE`（不能重复，如手机号）、`DEFAULT`（默认值）。**中小公司通常不建物理外键（`FOREIGN KEY`）**，而是在业务代码里维护关系，避免高并发锁竞争和迁移麻烦。

**什么是事务（ACID）？—— 用银行转账记住**
张三给李四转 100 元 = ① 张三扣 100 + ② 李四加 100。如果①成功了②突然断电，钱就凭空消失！事务把两步捆成一个整体：
- **A（原子性）**：要么全成功，要么全回滚（撤销），没有“做一半”。
- **C（一致性）**：转前转后两个人总钱数永远不变。
- **I（隔离性）**：两个人同时转账，彼此中间状态互不干扰。
- **D（持久性）**：一旦提交成功，哪怕下一秒机房断电，数据也不会丢。

```sql
START TRANSACTION;
UPDATE account SET balance = balance - 100 WHERE id = 1;
UPDATE account SET balance = balance + 100 WHERE id = 2;
COMMIT;   -- 全部成功才拍板；如果中间出错就执行 ROLLBACK;
```

> ⚠️ **避坑提醒**：MySQL 只有 **InnoDB** 存储引擎支持事务（MySQL 8 默认就是它），老古董 MyISAM 不支持事务和行锁，别选错。

🎯 **过关小练习**：为什么“电商扣减库存”也一定要放在事务里？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
因为扣库存包含“查库存 → 判断 ≥1 → 减库存 → 插订单”多步操作：如果不放事务里，万一减完库存插订单时程序报错，就会出现**库存白白少了、订单却没生成**的账目不一致问题。
</details>

---

### 第 26 课：MySQL 查百万条也秒出的秘密：索引与 B+ 树

**人话讲解：**
把 100 万行数据想成一本 100 万页没目录的书，想找“张三”得一页页翻（**全表扫描**）。**索引**就是给书加的“拼音目录”，翻 3 次就能精准定位到第几页！

> 📊 **图解 3：MySQL InnoDB B+ 树索引与二级索引回表**（完整矢量图解请双击打开配套离线 `.html` 版查看）

**面试必考：为什么 InnoDB 用 B+ 树而不用普通二叉树/哈希？**
1. **矮胖（树高通常只有 3～4 层）**：一次磁盘读取能装很多路牌，1000 万行数据也只需翻 3～4 次硬盘！
2. **叶子节点手拉手（双向链表）**：范围查询（如 `age BETWEEN 18 AND 25`）和排序超快，顺着链表横着走就行，哈希表做不到范围查。
3. **非叶子节点不存整行数据**：只存索引键和路牌，一页能塞下更多路牌，树更矮。

**聚簇索引 vs 二级索引（回表是什么？）：**
- **主键索引（聚簇索引）**：目录叶子上直接放着**整行学生数据**。
- **普通索引（二级索引）**：目录叶子上只放着**对应的主键 ID**。如果 `SELECT *` 用姓名查，要先查姓名索引拿到 ID，再去主键索引拿整行——这多跑的一趟叫 **回表**！
- **覆盖索引**：如果只 `SELECT id, name`，在姓名索引树上就全有了，**不用回表**，快到飞起！

> ⚠️ **避坑提醒**：索引不是越多越好！每次 `INSERT/UPDATE/DELETE` 都要同步维护所有索引目录，写操作会变慢、还占磁盘。通常单表建 3～5 个高频查询索引就够。

🎯 **过关小练习**：给 `student(class_name, age)` 建了联合索引后，查询 `WHERE class_name='一班' AND age=18` 能命中；那么只查 `WHERE age=18` 还能命中吗？（提示：看最左前缀——不能！）

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
**不能！** 联合索引 `(class_name, age)` 遵循**最左前缀法则**，B+ 树先按 `class_name` 排序、相同时才按 `age` 排。跳过了最左列 `class_name` 直接查 `age=18`，无法走索引定位。
</details>

---

### 第 27 课：`EXPLAIN` 体检报告与索引失效 6 大坑

**人话讲解：**
SQL 跑得慢，别瞎猜！在 `SELECT` 前面加上 **`EXPLAIN`**，MySQL 会给你吐出一张体检单：

```sql
EXPLAIN SELECT id, name FROM student WHERE name = '张三';
```
**先看懂这 4 列就够用：**
- **`type`**（访问速度，从好到坏）：`const` / `eq_ref` > `ref` > `range` > `index` > **`ALL`（全表扫描，报警！）**
- **`key`**：真正用到的索引名（如果是 `NULL`，说明没走索引！）
- **`rows`**：估算要扫描多少行（越小越好）
- **`Extra`**：看到 `Using index`（覆盖索引，极棒！）；看到 `Using filesort` 或 `Using temporary`（要警惕优化）。

**索引失效最常见的 6 大坑：**
1. **在索引列上做计算或套函数**：`WHERE YEAR(created_at) = 2026` ❌ → 改成范围查询 `>= '2026-01-01' AND < '2027-01-01'` ✅。
2. **模糊查询以 `%` 开头**：`WHERE name LIKE '%张'` ❌ → 只有 `LIKE '张%'` 才能走索引！
3. **违反最左前缀法则**：联合索引 `(a, b, c)`，只查 `b` 和 `c` 没带 `a`，用不上。
4. **隐式类型转换（MyBatis 联动超级大坑！）**：表里 `phone` 是 `VARCHAR` 字符串，你却写 `WHERE phone = 13800138000`（不加引号），MySQL 会给整列转数字导致索引全废！
5. **`OR` 两边有一边没索引**。
6. **用 `!=` / `NOT IN` / `IS NOT NULL` 扫出大部分数据时**，MySQL 可能觉得直接全表扫更划算。

**真实 `EXPLAIN` 输出长这样（先一眼盯住 `type` / `key` / `rows`）：**

| id | select_type | table | type | key | rows | Extra |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | SIMPLE | student | `ref` | `idx_class_age` | 2 | `Using index`（极快！覆盖索引） |
| 1 | SIMPLE | student | **`ALL`** | **`NULL`** | **100000** | `Using where`（警报！全表扫描） |

> ⚠️ **避坑提醒**：`EXPLAIN` 只是“预测计划”，MySQL 8 还可以用 `EXPLAIN ANALYZE` 看真实耗时和行数。

🎯 **过关小练习**：把 `WHERE age + 1 = 20` 改写成能走 `age` 索引的等价写法。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
等价写法：`WHERE age = 19`（把 `+ 1` 移到等号右边，不要在索引列 `age` 本身上做计算！）。
</details>

---

### 第 28 课：锁、事务隔离级别与 MVCC

**人话讲解：**
1000 个人同时读写同一张表，如果不做协调，会乱套：
- **脏读**：读到了别人还没提交、等下可能回滚的“草稿”。
- **不可重复读**：同一个事务里查了两次同一行，中间被别人改了，两次结果不一样。
- **幻读**：同一个事务里查了两次“年龄>18 的有几人”，中间别人新插了 1 条，莫名多出一条。

**MySQL InnoDB 默认隔离级别：`REPEATABLE READ`（可重复读）**，靠 **锁 + MVCC** 解决：
- **行锁 / 间隙锁**：改某一行只锁这一行（不是锁整张表！）；**注意条件没走索引时，行锁会升级成锁全表！** 范围条件还会加“间隙锁（Next-Key Lock）”挡住别人往中间插新行。
- **MVCC（多版本并发控制）人话版**：每行数据背后其实藏着一条“历史修改时光链（`undo log`）”和“读视图（`ReadView`）”。你查数据时，不用等别人改完放锁，直接去时光链里读**你开工那一瞬间能看到的老版本**！**读不挡写、写不挡读**，所以 MySQL 才那么快。

> 📊 **图解 4：MVCC 的 undo log 版本链与 ReadView 快照**（完整矢量图解请双击打开配套离线 `.html` 版查看）

> ⚠️ **避坑提醒**：事务里千万不要调用耗时的第三方网络接口（比如等支付接口 5 秒）！否则数据库行锁会被占死 5 秒，后面所有请求全堵成一锅粥。

🎯 **过关小练习**：为什么“读已提交（RC）”和“可重复读（RR）”的 MVCC 表现不同？（提示：RC 每次 `SELECT` 都拍一张新的 `ReadView` 快照；RR 只在事务第一次 `SELECT` 时拍一次。）

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
因为 **RC（读已提交）** 在同一个事务里**每次执行 `SELECT`** 都会重新生成一份新的 `ReadView` 快照，所以能看到别人刚提交的新数据；而 **RR（可重复读）** 只在事务**第一次 `SELECT`** 时拍一次快照，后续一直复用它！
</details>

---

### 第 29 课：MySQL 三大日志（`redo` / `undo` / `binlog`）与主从复制

**人话讲解：**
面试超高频！记住这 3 本账本各自干嘛就行：

| 日志 | 归谁管 | 一句话人话 | 核心用途 |
| :--- | :--- | :--- | :--- |
| **`redo log`（重做日志）** | InnoDB | **“防止断电的白纸速记本”** | 改数据时先顺序写这里（超快），断电重启后照着补写进磁盘，保证 **持久性（D）** |
| **`undo log`（回滚日志）** | InnoDB | **“撤销修改的后悔药本”** | 记着修改前的老样子，出错能 **`ROLLBACK` 回滚**（原子性 A），还能拼成时光链给 **MVCC** 用 |
| **`binlog`（归档日志）** | MySQL Server 层 | **“全库流水录像带”** | 记录所有改数据的操作，用于 **主从复制** 和 **按时间点恢复误删数据** |

**两阶段提交（了解即可）：** 更新一条数据时，MySQL 让 `redo log` 先进入 `prepare` 状态，再写 `binlog`，最后把 `redo log` 标成 `commit`——确保断电后两本账不会一本写了、一本没写。

**主从复制（读写分离的基础）：**
主库把改数据操作写进 `binlog` → 从库偷偷拉过去放进自己的 `relay log`（中继日志）→ 从库再回放执行一遍，两边数据就保持同步了！
- **常见线上坑**：主从同步有**几十毫秒延迟**！刚写完立刻去从库查，可能查不到——对实时性要求极高的查询（比如刚下单看订单），必须**强制走主库**！

> ⚠️ **避坑提醒**：`redo log` 是固定大小循环写的（写满会覆盖旧的），不能用来做长期备份恢复；真删库想恢复，靠的是 **全量备份 + `binlog`**！

🎯 **过关小练习**：删错表想恢复数据，应该找 `redo log`、`undo log` 还是 `binlog`？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
找 **`binlog`（归档日志）**！配合最近的**全量备份** + 从备份点到误删前的 `binlog` 回放即可恢复。`redo log` 是循环覆写给断电恢复用的，`undo log` 只管当前未提交事务回滚。
</details>

---

### 第 30 课：⭐ 选修加分：分库分表、雪花算法分布式 ID 与 Flyway

> *注：本课中**雪花算法**面试问得非常频繁，建议至少看懂原理；分库分表和 Flyway 初期了解概念即可。*

**1. 什么时候考虑分库分表？（千万别过早拆！）**
单表超过 **500 万～2000 万行**（或硬盘快满、CPU 撑不住），先做：① 慢 SQL 优化 → ② 加索引 → ③ 加 Redis 缓存 → ④ 读写分离 → **实在扛不住才分库分表**（常用工具：ShardingSphere）。
- **垂直拆分**：把大字段/不常用字段拆成另一张表（或按业务拆成用户库、订单库）。
- **水平拆分**：按规则（如订单表按 `user_id % 8`）拆成 `order_0`～`order_7` 八张表。

**2. 分布式 ID：雪花算法（Snowflake，面试高频！）**
表拆成 8 张后，每张表各自用 `AUTO_INCREMENT` 自增会撞出 8 个 `id=1`！**雪花算法**用 1 个 `64位 long 数字` 拼出全球唯一且趋势递增的 ID：
```text
[1位符号位:0] + [41位时间戳:可用69年] + [10位机器编号:最多1024台机器] + [12位序列号:每毫秒4096个]
```
> ⚠️ **避坑提醒**：雪花算法怕 **时钟回拨**（服务器时间突然往回调了几秒，可能生成重复 ID），一般配合校验或用 Leaf/Redis 发号器；另外 **64 位 `long` 传给前端 JS 会丢精度**（JS 最大安全整数是 53 位），**返回前端 JSON 时要把 ID 转成字符串 `String`！**

**3. Flyway（数据库版本管理）：**
团队 5 个人都在改表结构，靠微信喊“帮我执行这句 SQL”必翻车。**Flyway** 把建表/改表脚本命名成 `V1__init.sql`、`V2__add_phone.sql` 放进代码仓库，项目一启动自动检查哪条没执行过并帮你按顺序跑完，全程留痕。

🎯 **过关小练习**：为什么后端把 `Long` 类型的雪花算法订单 ID 直接返给前端，前端拿到的末尾两位经常变成 `00`？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
JavaScript 的数字（IEEE 754 双精度浮点数）最大安全整数只有 `2^53 - 1`（16 位左右），而雪花算法 ID 是 19 位 `long` 数字，前端解析 JSON 时末尾精度直接丢失变 `00`！解法：返回前端时把 `Long` ID 序列化成 `String` 字符串（详见第 60 课）。
</details>

---

## 第 3 阶段：MyBatis 入门闭环（主线正式开启！）

> 从这里开始进入本手册的核心主角：**MyBatis**。我们会先体验不用它的痛苦，再亲手跑通增删改查。

### 第 31 课：不用 MyBatis 有多痛？亲手写一次原生 JDBC

**人话讲解：**
JDBC 是 Java 自带的底层数据库通道。功能全，但写起来像“每次做饭都要自己从炼铁造锅开始”。感受一下这段查询 `student` 的原生代码：

```java
Connection conn = null;
PreparedStatement ps = null;
ResultSet rs = null;
try {
    conn = DriverManager.getConnection("jdbc:mysql://localhost:3306/learn_mybatis", "root", "123456");
    String sql = "SELECT id, name, age FROM student WHERE id = ?";
    ps = conn.prepareStatement(sql);
    ps.setLong(1, 1L);
    rs = ps.executeQuery();
    if (rs.next()) {
        Student s = new Student();
        s.setId(rs.getLong("id"));
        s.setName(rs.getString("name"));
        s.setAge(rs.getInt("age"));
        System.out.println(s.getName());
    }
} finally {
    // 还要写三段 try-catch 分别关 rs、ps、conn……
}
```

**JDBC 的 5 大痛点（就是 MyBatis 要帮你解决的事）：**
1. 重复代码爆炸：每次查库都要开连接、关资源。
2. 数据库账号密码、SQL 写死在 Java 代码里，改个字段还得重新编译。
3. **手动传参**麻烦（`ps.setLong(1, ...)`），参数一多全乱了。
4. **手动拆结果**麻烦（`rs.getString("name")` 一列一列搬进对象）。
5. 没有自带连接池，每次连完就扔太浪费性能。

> **记住定位**：MyBatis 是**半自动 ORM 框架**——SQL 还是你自己写（灵活可控、好调优），其余脏活累活全归它！

🎯 **过关小练习**：数一数上面的 JDBC 代码，真正属于你业务的“逻辑”有几行？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
真正属于业务的只有那 1～2 行（如 `WHERE id = 1` 和 `System.out.println(s.getName())`），其余二十多行全是在跟连接、占位符、结果集和关资源搏斗！
</details>

---

### 第 32 课：MyBatis 核心零件全景图解（办证大厅比喻）

**人话讲解：**
把 MyBatis 想象成一个**办证大厅**：

```text
mybatis-config.xml（大厅总章程：数据库地址、账号密码、开关设置）
        ↓ 由 SqlSessionFactoryBuilder（装修工，用完就扔）读取
SqlSessionFactory（办证大厅本身：整个程序只要建 1 个！）
        ↓ 每次办事 openSession()
SqlSession（1 个办事窗口：代表一次数据库会话，用完必须关闭！）
        ↓ getMapper(StudentMapper.class)
Mapper 接口 + Mapper.xml（业务菜单 + 菜谱里的具体 SQL）
        ↓ 执行 SQL，自动把表格行装进 Student 对象返回！
```

**每个零件的寿命（面试常问）：**
- `SqlSessionFactoryBuilder`：方法级（用完就丢）。
- `SqlSessionFactory`：**应用级单例**（整个项目只有 1 个）。
- `SqlSession`：**请求/方法级**（绝不能多个线程共用一个！用完立刻 `close()`）。

> ⚠️ **避坑提醒**：`Mapper` 是个**接口**，里面只有方法名没有代码体，真正的 SQL 写在和它对应的 `Mapper.xml`（或注解）里，两者靠 `namespace` 配对。

🎯 **过关小练习**：如果一个网站同时有 1000 个用户访问，应该创建几个 `SqlSessionFactory`？同时会有多少个 `SqlSession`？（答：1 个工厂，各用各的 `SqlSession`。）

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
整个应用只需创建 **1 个 `SqlSessionFactory`**（单例）；同时有 1000 个请求在跑时，各自打开并使用自己独立的 **`SqlSession`**（绝不共用！），用完立刻关闭。
</details>

---

### 第 33 课：搭建第一个纯 MyBatis 项目与开启 SQL 日志

**人话讲解：**
在 IDEA 里新建一个 **Maven 项目**（纯英文路径，如 `D:/dev/projects/mybatis-demo` 或 `~/dev/projects/mybatis-demo`），目录结构长这样：

```text
mybatis-demo/
├── pom.xml
└── src/main/
    ├── java/com/demo/
    │   ├── entity/Student.java
    │   ├── mapper/StudentMapper.java
    │   └── util/MyBatisUtil.java
    └── resources/
        ├── mybatis-config.xml
        └── mapper/StudentMapper.xml
```

**1. `pom.xml` 引入 2 个核心依赖：**
```xml
<dependencies>
    <dependency>
        <groupId>org.mybatis</groupId>
        <artifactId>mybatis</artifactId>
        <version>3.5.20</version>
    </dependency>
    <dependency>
        <groupId>com.mysql</groupId>
        <artifactId>mysql-connector-j</artifactId>
        <version>26.10.0</version> <!-- 日历版本号，兼容 MySQL 8.0 / 8.4 / 9.x -->
    </dependency>
</dependencies>
```

**2. `src/main/resources/mybatis-config.xml`（先开启控制台打印 SQL！）：**
```xml
<?xml version="1.0" encoding="UTF-8" ?>
<!DOCTYPE configuration PUBLIC "-//mybatis.org//DTD Config 3.0//EN"
        "https://mybatis.org/dtd/mybatis-3-config.dtd">
<configuration>
    <settings>
        <!-- 把真正发出的 SQL、参数、查出几行全打印到控制台，新手必备神器！ -->
        <setting name="logImpl" value="STDOUT_LOGGING"/>
        <!-- 自动把 class_name 转成 className -->
        <setting name="mapUnderscoreToCamelCase" value="true"/>
    </settings>

    <environments default="dev">
        <environment id="dev">
            <transactionManager type="JDBC"/>
            <dataSource type="POOLED">
                <property name="driver" value="com.mysql.cj.jdbc.Driver"/>
                <property name="url" value="jdbc:mysql://127.0.0.1:3306/learn_mybatis?useSSL=false&amp;serverTimezone=Asia/Shanghai&amp;characterEncoding=utf8"/>
                <property name="username" value="root"/>
                <property name="password" value="123456"/>
            </dataSource>
        </environment>
    </environments>

    <mappers>
        <mapper resource="mapper/StudentMapper.xml"/>
    </mappers>
</configuration>
```

**3. 封装工具类 `MyBatisUtil.java`：**
```java
public class MyBatisUtil {
    private static final SqlSessionFactory FACTORY;
    static {
        try (InputStream in = Resources.getResourceAsStream("mybatis-config.xml")) {
            FACTORY = new SqlSessionFactoryBuilder().build(in);
        } catch (IOException e) {
            throw new RuntimeException("初始化 MyBatis 失败", e);
        }
    }
    public static SqlSession openSession() {
        return FACTORY.openSession(); // 默认关闭自动提交，写操作要手动 commit！
    }
}
```

> ⚠️ **避坑提醒**：XML 里 URL 的 `&` 必须转义写成 **`&amp;`**，不然 XML 解析器会当场报错！Windows 和 Mac 在 `resource` 路径里统一写 **`/`**。

🎯 **过关小练习**：确认项目目录里的 `StudentMapper.xml` 放在 `src/main/resources/mapper/` 下，而不是 `java/` 下（Maven 默认不打包 `java/` 目录里的 XML！）。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
验收点：打开 `target/classes/mapper/StudentMapper.xml` 确认它被 Maven 正确打包进去了。如果误放进 `src/main/java` 下，默认 Maven 不会复制 `.xml` 文件！
</details>

---

### 第 34 课：跑通第一个查询（三角绑定原理）

**人话讲解：**
MyBatis 靠 **3 个一模一样** 把接口和 SQL 绑起来：
1. XML 的 **`namespace`** === 接口的全类名（包名+类名）。
2. XML 标签的 **`id`** === 接口的方法名。
3. **`resultType`** === 返回的 Java 实体类全名（查 `List<Student>` 也写 `Student`！）。

**`StudentMapper.java`：**
```java
package com.demo.mapper;

import com.demo.entity.Student;
import java.util.List;

public interface StudentMapper {
    Student findById(Long id);
    List<Student> findAll();
}
```

**`src/main/resources/mapper/StudentMapper.xml`：**
```xml
<?xml version="1.0" encoding="UTF-8" ?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
        "https://mybatis.org/dtd/mybatis-3-mapper.dtd">
<mapper namespace="com.demo.mapper.StudentMapper">
    <select id="findById" resultType="com.demo.entity.Student">
        SELECT id, name, age, class_name, created_at
        FROM student
        WHERE id = #{id}
    </select>

    <select id="findAll" resultType="com.demo.entity.Student">
        SELECT id, name, age, class_name, created_at FROM student
    </select>
</mapper>
```

**运行测试：**
```java
try (SqlSession session = MyBatisUtil.openSession()) {
    StudentMapper mapper = session.getMapper(StudentMapper.class);
    Student s = mapper.findById(1L);
    System.out.println("查到了：" + s.getName() + "，班级：" + s.getClassName());
}
```

**真实 `STDOUT_LOGGING` 控制台预期输出长这样（排错永远先盯这 3 行！）：**
```text
==>  Preparing: SELECT id, name, age, class_name, created_at FROM student WHERE id = ?
==> Parameters: 1(Long)
<==      Total: 1
```

> ⚠️ **避坑提醒**：控制台里看到 `Preparing: SELECT ... WHERE id = ?`、`Parameters: 1(Long)`、`Total: 1`，恭喜！以后排错**第一眼永远先看这三行日志**。

🎯 **过关小练习**：在 `StudentMapper` 里新增一个 `findByName(String name)` 并跑通查询。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
接口：`List<Student> findByName(@Param("name") String name);`；XML：`<select id="findByName" resultType="com.demo.entity.Student">SELECT id, name, age, class_name FROM student WHERE name = #{name}</select>`。
</details>

---

### 第 35 课：增删改（C/U/D）、`commit()` 大坑与自增主键回填

**人话讲解：**
新增、修改、删除的返回值通常是 `int`（表示受影响的行数）。**新手 99% 踩过的坑**：写完 `insert` 控制台明明打印成功了，刷新 DBeaver 表里却是空的！因为 `openSession()` 默认**手动提交事务**，方法结束没调用 **`session.commit()`** 就自动回滚了！

**XML 写法（含插入后自动拿回数据库自增 ID！）：**
```xml
<insert id="insert" useGeneratedKeys="true" keyProperty="id">
    INSERT INTO student (name, age, class_name)
    VALUES (#{name}, #{age}, #{className})
</insert>

<update id="updateAge">
    UPDATE student SET age = #{age} WHERE id = #{id}
</update>

<delete id="deleteById">
    DELETE FROM student WHERE id = #{id}
</delete>
```
Java 调用：
```java
try (SqlSession session = MyBatisUtil.openSession()) {
    StudentMapper mapper = session.getMapper(StudentMapper.class);
    Student stu = new Student(null, "赵六", 22, "二班");
    int rows = mapper.insert(stu);
    session.commit(); // 关键！不写这句数据会丢失！
    System.out.println("插入行数=" + rows + "，数据库分配的新ID=" + stu.getId());
}
```

> ⚠️ **避坑提醒**：想省事也能写 `openSession(true)` 开启自动提交，但多条 SQL 组成的业务（比如转账）绝不能自动提交；后期整合 Spring Boot 后，`@Transactional` 会自动帮你管提交/回滚。
> 另外如果遇到不支持自增的老数据库（如 Oracle），可以用 `<selectKey>` 提前查序列号塞进对象。

🎯 **过关小练习**：新增一名学生，打印回填的 `stu.getId()`，再去 DBeaver 里验证确实存进去了。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
验收点：Java 调用后必须执行 `session.commit();`，控制台看到 `Updates: 1` 且 `stu.getId()` 不再是 `null`；去 DBeaver 刷新 `student` 表能看到这条新记录。
</details>

---

## 第 4 阶段：MyBatis 进阶与日常高频写法

> 工作中 **90% 会写到的 MyBatis 语法**全在这一阶段，每一课都很实用！

### 第 36 课：`mybatis-config.xml` 核心配置精讲（标签顺序不能乱！）

**人话讲解：**
核心配置文件里有很多贴心开关，注意官方规定的标签**必须按先后顺序放**：
`properties` → `settings` → `typeAliases` → `typeHandlers` → `environments` → `mappers`。

```xml
<configuration>
    <!-- 1. 把账号密码抽到独立的 db.properties，别硬编码 -->
    <properties resource="db.properties"/>

    <!-- 2. 常用开关 -->
    <settings>
        <setting name="mapUnderscoreToCamelCase" value="true"/> <!-- 下划线转驼峰 -->
        <setting name="cacheEnabled" value="false"/>            <!-- 实战常关二级缓存 -->
        <setting name="lazyLoadingEnabled" value="true"/>       <!-- 按需懒加载 -->
    </settings>

    <!-- 3. 给整个包里的实体类起“短名”，XML 里不用写长长的 com.demo.entity.Student -->
    <typeAliases>
        <package name="com.demo.entity"/>
    </typeAliases>

    <!-- 4. 环境 + 连接池配置略 -->

    <!-- 5. 批量扫整个 Mapper 包（要求接口和同名 XML 在同一包路径下！） -->
    <mappers>
        <package name="com.demo.mapper"/>
    </mappers>
</configuration>
```

> ⚠️ **避坑提醒**：使用 `<mappers><package name="..."/></mappers>` 时，IDEA 里 `resources/com/demo/mapper/` 建多层目录要用 `/`（右键 New → Directory 输 `com/demo/mapper`），千万别建成一个带点的文件夹名 `com.demo.mapper`！

🎯 **过关小练习**：把数据库 URL、账号、密码搬到 `db.properties`，用 `${db.url}`、`#{...}` 区分（注意配置文件里用 `${}`！）引入。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
`db.properties` 里写 `db.url=...`、`db.username=...`、`db.password=...`；在 `mybatis-config.xml` 最前面加 `<properties resource="db.properties"/>`，下面用 `${db.url}` 引用（注意这里是 MyBatis 解析配置文件的属性占位符，用 `${}`）。
</details>

---

### 第 37 课：参数传递全解（彻底告别找不到参数报错）

**人话讲解：**
Java 方法传进来的值，MyBatis 怎么知道 `#{xxx}` 对应哪一个？按下面 5 种情况记死：

| 传参方式 | 接口写法 | XML 写法 |
| :--- | :--- | :--- |
| **1 个普通参数** | `findById(Long id)` | `#{id}`（名字随便写都行，建议同名） |
| **多个普通参数（必加 `@Param`！）** | `find(@Param("name") String name, @Param("age") Integer age)` | `#{name}` 和 `#{age}` |
| **传实体类对象（POJO）** | `insert(Student s)` | `#{name}`、`#{className}`（写对象的**属性名**） |
| **传 `Map`** | `findByMap(Map<String, Object> m)` | `#{key名}`（可读性差，尽量少用） |
| **传 `List` / 数组** | `findByIds(@Param("ids") List<Long> ids)` | 配合 `<foreach collection="ids">` 使用 |

底层小秘密（面试加分）：MyBatis 用 **`ParamNameResolver`** 处理参数——如果多个参数没写 `@Param`，它只认识 `arg0, arg1` 或 `param1, param2`！**所以只要参数 ≥ 2 个，养成死习惯：全加 `@Param`！**

> ⚠️ **避坑提醒**：`#{}` 里面写的是 **Java 对象里的属性名（camelCase）**，不是数据库列名（snake_case），别写混！

🎯 **过关小练习**：写出一个按“班级名 + 最小年龄”查询学生列表的接口方法和对应 XML。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
接口：`List<Student> findByClassAndAge(@Param("className") String className, @Param("minAge") Integer minAge);`；XML：`SELECT id, name, age, class_name FROM student WHERE class_name = #{className} AND age >= #{minAge}`。
</details>

---

### 第 38 课：安全红线：`#{}` 和 `${}` 的区别与 SQL 注入攻防

**人话讲解（面试出现率 99%！）：**

| 对比 | `#{}`（预编译占位符） | `${}`（纯字符串拼接） |
| :--- | :--- | :--- |
| **干了什么** | 先把 SQL 变成 `WHERE name = ?`，再把值安全塞进去 | 直接把文字原样粘进 SQL 句子里！ |
| **引号** | 自动给字符串加单引号 | 不加引号（得自己加） |
| **安全性** | **安全！防 SQL 注入** | **高危！可能被黑客注入攻击** |
| **日常比例** | **99% 的地方用它** | 仅用于动态**表名、列名、排序方向** |

**亲眼看一次 SQL 注入攻击：**
假设登录 SQL 误用了 `${}`：
```sql
SELECT * FROM user WHERE username = '${username}' AND password = '${password}'
```
黑客在用户名输入框里输入：**`admin' -- `**（注意末尾有空格），SQL 就被拼成了：
```sql
SELECT * FROM user WHERE username = 'admin' -- ' AND password = 'xxx'
```
`-- ` 后面全被当成注释吞掉了！**黑客不用密码直接登录成管理员！**

**非要用 `${}` 怎么办？（比如前端选“按年龄/姓名排序”）**
**绝不能直接接收用户输入！必须在 Java 代码里做白名单校验：**
```java
Set<String> allowedCols = Set.of("id", "age", "created_at");
if (!allowedCols.contains(sortCol)) {
    throw new IllegalArgumentException("非法排序字段");
}
String safeDir = "DESC".equalsIgnoreCase(sortDir) ? "DESC" : "ASC";
```

> ⚠️ **避坑提醒**：模糊查询也别写成 `LIKE '%${keyword}%'`！正确安全写法：`LIKE CONCAT('%', #{keyword}, '%')`。

🎯 **过关小练习**：给 `ORDER BY ${col} ${dir}` 加上白名单保护逻辑，防止别人传入 `id; DROP TABLE student;`。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
先用白名单 `Set<String> allowCols = Set.of("id", "age", "created_at");` 校验 `col`，不合法直接抛异常拒绝；`dir` 只允许 `"DESC".equalsIgnoreCase(dir) ? "DESC" : "ASC"`，绝对不把用户输入原样拼进 SQL！
</details>

---

### 第 39 课：`resultMap` 结果集手动映射精讲

**人话讲解：**
平时表字段 `class_name` 和 Java `className` 靠驼峰开关就能自动对上（用 `resultType`）。但遇到这 3 种情况，自动就失灵了，必须手写 **`resultMap`（手工连线表）**：
1. 列名和属性名完全不同（比如数据库叫 `stu_nm`，Java 叫 `name`）。
2. 字段需要自定义类型转换（绑定 `typeHandler`）。
3. **多表联查装进嵌套对象/集合**（第 43 课）。

```xml
<resultMap id="StudentBaseMap" type="com.demo.entity.Student">
    <!-- 主键用 id 标签（性能更好，辅助分组去重） -->
    <id column="id" property="id"/>
    <!-- 普通列用 result 标签 -->
    <result column="stu_nm" property="name"/>
    <result column="class_name" property="className"/>
</resultMap>

<select id="findById" resultMap="StudentBaseMap">
    SELECT id, stu_nm, class_name FROM student WHERE id = #{id}
</select>
```

> ⚠️ **避坑提醒**：`<select>` 标签上 **`resultType` 和 `resultMap` 只能二选一**，不能同时写！另外 `resultMap` 写好一次，同一个 XML 里很多查询都能复用它。

🎯 **过关小练习**：说出 `<id>` 标签和 `<result>` 标签的作用区别。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
`<id>` 用来标明主键列，除了赋值外，还能让 MyBatis 在**一对多联查折叠去重**时精准识别“这几行是不是同一个学生”，比全用 `<result>` 性能更好且不会合并错。
</details>

---

### 第 40 课：注解开发 vs XML 开发（真实职场怎么选）

**人话讲解：**
MyBatis 也可以不写 XML，直接在接口方法上贴注解：
```java
public interface StudentMapper {
    @Select("SELECT id, name, age FROM student WHERE id = #{id}")
    Student findById(Long id);

    @Options(useGeneratedKeys = true, keyProperty = "id")
    @Insert("INSERT INTO student(name, age) VALUES(#{name}, #{age})")
    int insert(Student s);
}
```

**怎么选？（面试标准答案）：**
- **注解**：适合极其简单的单表固定查询（1～2 行 SQL）。一遇到动态 `if` 或多表关联，在 Java 字符串里拼 `<script>` 丑到爆炸、极易漏空格报错！
- **XML**：SQL 与 Java 解耦，支持语法高亮、复杂动态 SQL、`<sql>` 复用、DBA 审查方便。
- **职场黄金组合**：简单单表 CRUD 直接用 **MyBatis-Plus**（第 65 课），复杂 SQL / 多表统计 / 性能调优一律写在 **XML** 里。

🎯 **过关小练习**：把一段 30 行的多表带动态条件查询放进注解合适吗？为什么？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
**不合适！** 在 Java 注解字符串里写 30 行多表动态 SQL 没有语法高亮、满屏 `+` 号和转义、还必须裹上 `<script>` 标签，极难维护和给 DBA 审查。复杂 SQL 应放进 XML。
</details>

---

### 第 41 课：动态 SQL（上）：像搭积木一样拼查询条件

**人话讲解：**
网页上的搜索栏有“姓名”“班级”“年龄”三个框。用户可能全填、只填一个、或全不填！动态 SQL 会**根据你传的值是不是空的，自动决定要不要拼那句条件**。

```xml
<select id="search" resultType="Student">
    SELECT id, name, age, class_name FROM student
    <where>
        <!-- <where> 会自动补上 WHERE，还会自动删掉开头多余的 AND 或 OR！ -->
        <if test="name != null and name != ''">
            AND name LIKE CONCAT('%', #{name}, '%')
        </if>
        <if test="className != null and className != ''">
            AND class_name = #{className}
        </if>
        <if test="minAge != null">
            AND age &gt;= #{minAge}  <!-- XML 里 > 可直接写，但 < 必须写成 &lt; 或放进 CDATA！ -->
        </if>
    </where>
</select>
```

**动态修改（`<set>` 自动帮你去掉末尾多余的逗号 `,`！）：**
```xml
<update id="updateSelective">
    UPDATE student
    <set>
        <if test="name != null">name = #{name},</if>
        <if test="age != null">age = #{age},</if>
    </set>
    WHERE id = #{id}
</update>
```

还有两个常用积木：
- **`<choose>/<when>/<otherwise>`**：相当于 Java 的 `switch-case`（多选一，只进第一个满足的分支）。
- **`<trim prefix="WHERE" prefixOverrides="AND |OR ">`**：`<where>` 和 `<set>` 其实都是 `<trim>` 的快捷版。

> ⚠️ **避坑提醒**：
> 1. **OGNL 表达式大坑**：判断 `Integer` 时**只写 `age != null`**，千万别写 `age != ''`（如果 `age = 0`，MyBatis 会把 `0 == ''` 判成真，条件就神奇消失了！）。
> 2. SQL 里的小于号 `<` 在 XML 中会被误认为标签开始，必须写成 **`&lt;`** 或包在 `<![CDATA[ <= ]]>` 里。

🎯 **过关小练习**：用 `<choose>` 实现：优先按 `id` 查，没传 `id` 就按 `name` 查，都没传就查 `class_name = '一班'`。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
参考写法：`<where><choose><when test="id != null">AND id = #{id}</when><when test="name != null and name != ''">AND name = #{name}</when><otherwise>AND class_name = '一班'</otherwise></choose></where>`。
</details>

---

### 第 42 课：动态 SQL（下）：`<foreach>` 批量操作与 `<sql>` 复用

**人话讲解：**
想写 `WHERE id IN (1, 2, 3)` 或者一次插入 50 名学生，靠 **`<foreach>`** 循环展开：

```xml
<!-- 抽离公共字段，告别到处复制粘贴！ -->
<sql id="baseColumns">id, name, age, class_name</sql>

<!-- 1. IN 查询 -->
<select id="findByIds" resultType="Student">
    SELECT <include refid="baseColumns"/> FROM student
    WHERE id IN
    <foreach collection="ids" item="id" open="(" separator="," close=")">
        #{id}
    </foreach>
</select>

<!-- 2. 批量插入 -->
<insert id="batchInsert">
    INSERT INTO student (name, age, class_name) VALUES
    <foreach collection="list" item="s" separator=",">
        (#{s.name}, #{s.age}, #{s.className})
    </foreach>
</insert>
```

> ⚠️ **避坑提醒（高频线上报错！）**：如果传进来的 `ids` 是个**空集合 `[]`**，`<foreach>` 会拼出 `WHERE id IN ()` 直接触发 SQL 语法报错！**一定要在调用 Mapper 前先判断**：`if (ids == null || ids.isEmpty()) return List.of();`。
> 另外 `<foreach>` 一次 `IN` 也别塞 10 万个 ID，建议按每批 500～1000 个分片查。

🎯 **过关小练习**：写出 `<foreach>` 批量插入 3 条学生的最终生成 SQL 长什么样。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
最终生成的 SQL：`INSERT INTO student (name, age, class_name) VALUES (?, ?, ?), (?, ?, ?), (?, ?, ?)`，一次性把 3 条参数打包发给 MySQL 执行。
</details>

---

### 第 43 课：多表关联映射：一对一、一对多、多对多

**人话讲解：**
平时页面上要“显示一个学生 + 他的学生证（一对一）”或“显示一个学生 + 他的所有订单（一对多）”。

**1. 一对一用 `<association>`（例如 `Student` 里有一个 `StudentCard card` 字段）：**
```xml
<resultMap id="StudentWithCard" type="Student">
    <id column="id" property="id"/>
    <result column="name" property="name"/>
    <association property="card" javaType="StudentCard">
        <id column="card_id" property="id"/>
        <result column="card_no" property="cardNo"/>
    </association>
</resultMap>

<select id="findWithCard" resultMap="StudentWithCard">
    SELECT s.id, s.name, c.id AS card_id, c.card_no
    FROM student s
    LEFT JOIN student_card c ON s.id = c.student_id
    WHERE s.id = #{id}
</select>
```

**2. 一对多用 `<collection>`（例如 `Student` 里有一个 `List<UserOrder> orders` 字段）：**
```xml
<resultMap id="StudentWithOrders" type="Student">
    <id column="id" property="id"/>
    <result column="name" property="name"/>
    <!-- 注意这里用 ofType 指定集合里每个元素的类型！ -->
    <collection property="orders" ofType="UserOrder">
        <id column="order_id" property="id"/>
        <result column="order_no" property="orderNo"/>
        <result column="total_amount" property="totalAmount"/>
    </collection>
</resultMap>
```

**3. 多对多**（如学生选课程）：数据库建一张**中间表 `student_course(student_id, course_id)`**，在 MyBatis 里本质上就是两个“一对多”拼起来！

> ⚠️ **避坑提醒（超级经典坑！）**：两张表都有 `id` 列！联查时**必须给右表 `id` 起别名**（如 `c.id AS card_id`），否则 MyBatis 会把两张表的 `id` 混在一起导致一对多只装进去 1 条！
> 另外**一对多 `LEFT JOIN` 不能直接用 `LIMIT` 分页**（因为 1 个学生 3 条订单会占 3 行，导致一页人数变少！）。

🎯 **过关小练习**：区分 `<association>` 里用的 `javaType` 和 `<collection>` 里用的 `ofType`。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
`javaType` 用于 **`<association>`（一对一）**，指定**单个嵌套对象**的类型（如 `StudentCard`）；`ofType` 用于 **`<collection>`（一对多）**，指定**集合 `List<T>` 里面每个元素**的类型（如 `UserOrder`）。
</details>

---

### 第 44 课：分步查询、按需懒加载与 `N+1` 性能灾难

**人话讲解：**
除了上面一次 `JOIN` 查完，MyBatis 还支持**分步查询**（先查学生，再拿学生 `id` 调另一条 SQL 查他的订单），配合**懒加载**（只有代码真正调用 `stu.getOrders()` 时才发第二条 SQL！）。

```xml
<resultMap id="LazyStudentMap" type="Student">
    <id column="id" property="id"/>
    <result column="name" property="name"/>
    <collection property="orders"
                column="id"
                fetchType="lazy"
                select="com.demo.mapper.OrderMapper.findByStudentId"/>
</resultMap>
```

**什么是著名的 `N+1` 性能灾难？**
如果你查出 100 个学生（第 **1** 次 SQL），然后循环调用 `stu.getOrders()`，MyBatis 会傻乎乎地对着数据库再发 **100** 次 `SELECT * FROM user_order WHERE student_id = ?`！总共发了 **101（N+1）次 SQL**，数据库瞬间被打穿！

**怎么破？**
- 列表页需要关联数据时，**改用一次 `JOIN` 嵌套结果**，或者**先查出 100 个 `studentId`，再用一条 `WHERE student_id IN (...)` 一次全查出来，在 Java 内存里用 `Map` 分组组装！**（大厂最爱用的干净解法！）

> ⚠️ **避坑提醒**：`aggressiveLazyLoading`（积极加载）在新版默认已是 `false`；用懒加载时如果直接返回给 Jackson 转 JSON，序列化工具会自动调用所有 getter，悄悄把所有懒加载全触发一遍！

🎯 **过关小练习**：说说在列表接口里查 50 个订单和对应的商品，用“两次 `IN` 查询 + 内存 Map 组装”为什么比循环查库强？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
循环查库会发出 `1 + 50 = 51` 次 SQL（`N+1` 灾难）；“两次 `IN` 查询 + 内存 `Map` 分组”不管订单有 50 条还是 500 条，**永远只发 2 次 SQL**，网络来回最少，性能稳定且避免大 `JOIN` 数据膨胀！
</details>

---

## 第 5 阶段：MyBatis 性能、缓存、扩展与源码精通

> 学完这一阶段，你就不只是“会写增删改查的初级码农”，而是**真正懂 MyBatis 原理、敢调优、能看懂源码的进阶选手**。

### 第 45 课：分页全面通关（`RowBounds` 坑、`LIMIT` 与 `PageHelper`）

**人话讲解：**
一张表有 100 万条数据，不可能一次全塞进网页。常见 3 种分页方式：

1. **逻辑分页（`RowBounds`，新手大坑！）**：它是先把全表数据查进 Java 内存里再截一小段给你，数据一大直接把服务器内存撑爆（OOM）！**真实项目禁止用它做大数据分页！**
2. **手写 SQL 物理分页（最稳最可控）**：自己写 `LIMIT #{offset}, #{size}` 再配一条 `SELECT COUNT(*)` 算总数。
3. **`PageHelper` 分页插件（国内极常用）**：拦截你下一条 SQL，自动帮你拼上 `COUNT(*)` 和 `LIMIT`。

```java
// 只对你紧跟在后面的“第一条查询”生效！
PageHelper.startPage(pageNum, pageSize);
List<Student> list = studentMapper.findAll();
PageInfo<Student> pageInfo = new PageInfo<>(list);
System.out.println("总条数=" + pageInfo.getTotal() + "，当前页数据=" + pageInfo.getList().size());
```

> ⚠️ **避坑提醒（PageHelper 经典 2 大坑！）**：
> 1. `PageHelper.startPage()` 底层把分页参数塞进了 **`ThreadLocal`**！如果中间突然抛异常或者插了一句别的查询，没被消费的分页参数会**污染下一次无关查询**（甚至导致其他接口莫名只返回 10 条数据）。务必**紧贴查询语句**使用，或使用更安全的 `PageHelper.startPage(...).doSelectPageInfo(() -> studentMapper.findAll())`！
> 2. **深分页坑**：`LIMIT 1000000, 10` 要先扫完前 100 万行再扔掉，超慢！优化方法：先用索引查出主键 ID（延迟关联）或改用“上一页最后一条 ID”游标分页：`WHERE id > #{lastId} ORDER BY id LIMIT 10`。

🎯 **过关小练习**：为什么说 `RowBounds` 不是真正的数据库分页？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
因为 `RowBounds` 执行的 SQL **没有加 `LIMIT`**，它是把整张表（甚至 100 万行）全部拉进 Java JVM 内存里，再跳过前面行截取一小段返回，大数据量下必 OOM！
</details>

---

### 第 46 课：一级缓存与二级缓存（及为何大项目少用二级缓存）

**人话讲解：**
缓存就是“**刚查过的答案顺手记在便利贴上**，下次问同一件事不用再跑去翻数据库仓库”。

| 对比 | 一级缓存 | 二级缓存 |
| :--- | :--- | :--- |
| **作用域** | **同一个 `SqlSession`** | **同一个 `Mapper`（namespace）**，跨 `SqlSession` 共享 |
| **默认状态** | **默认开启** | 默认关闭（需在全局和 XML `<cache/>` 中开启） |
| **实体类要求** | 无 | 必须实现 `Serializable` 序列化接口 |
| **何时生效** | 查询完立刻有效 | `SqlSession` **关闭或提交（commit）后**才写进二级缓存 |

**面试高频：一级缓存什么时候会失效？**
1. 不是同一个 `SqlSession`（整合 Spring 后，**没加 `@Transactional` 时每次查询都会开新关旧，一级缓存基本不生效！**）。
2. 查询条件不同。
3. 两次查询之间执行了任何 `INSERT / UPDATE / DELETE`（MyBatis 会直接清空整个 `SqlSession` 缓存防读脏数据）。
4. 手动调用了 `session.clearCache()`。

**为什么大公司项目里几乎都把 MyBatis 二级缓存关掉？**
- 它是**单机内存级缓存**，公司部署 3 台服务器时各自缓存各的，数据对不上；
- **致命脏读坑**：如果 `OrderMapper.xml` 联查了 `student` 表，学生表改了名（触发 `StudentMapper` 清缓存），但 `OrderMapper` 的二级缓存**根本不知道**，继续返回旧名字！
- 所以职场正解：**关掉 MyBatis 二级缓存，统一交给 Redis！**

🎯 **过关小练习**：整合 Spring Boot 后，连续两次调用同一个没加 `@Transactional` 的 Service 查询方法，会命中一级缓存吗？（答：不会！）

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
**不会命中！** 因为整合 Spring 后没加 `@Transactional` 时，每次调用 Mapper 方法都会新建一个 `SqlSession`、查完立刻关闭；两次查询用的是**两个不同的 `SqlSession`**，一级缓存各自独立。
</details>

---

### 第 47 课：批量写入 10 万条数据提速实测（单条 vs `foreach` vs `BATCH`）

**人话讲解：**
往 MySQL 插 10 万条学生记录，三种写法天差地别：

1. **循环调用 10 万次单条 `insert`**：网络来回跑 10 万趟，最慢（可能要几分钟！）。
2. **`<foreach>` 拼一条超级大 `INSERT ... VALUES (...),(...),...`**：一次发一批（**建议每批 500～1000 条**，太大容易撞上 MySQL 的 `max_allowed_packet` 上限报错）。
3. **`ExecutorType.BATCH` 批处理 + JDBC URL 参数 `rewriteBatchedStatements=true`**：真·王牌写法，让 MySQL 驱动把多条语句合并打包发过去！

```java
// 记得在 JDBC URL 上加 &rewriteBatchedStatements=true，否则效果大打折扣！
try (SqlSession session = factory.openSession(ExecutorType.BATCH, false)) {
    StudentMapper mapper = session.getMapper(StudentMapper.class);
    for (int i = 0; i < students.size(); i++) {
        mapper.insert(students.get(i));
        if ((i + 1) % 1000 == 0) {
            session.flushStatements(); // 每 1000 条冲刷一次，防内存攒爆
        }
    }
    session.commit();
}
```

> ⚠️ **避坑提醒**：`BATCH` 模式下 `mapper.insert()` 返回的受影响行数通常是负数占位值（不是 `1`），不要拿它做 `if (rows == 1)` 判断；另外在 Spring 里使用批量操作不要混在普通事务里乱切执行器，推荐单独开 `SqlSessionTemplate`。

🎯 **过关小练习**：在本地自己造 1 万条 `Student`，实测循环单条 vs 每批 500 条 `<foreach>` 的耗时差距！

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
实测规律：1 万条数据循环单条插入通常需要 **数秒到数十秒**；每批 500 条 `<foreach>` 批量插入通常只需 **几十到几百毫秒**，差距可达数十倍！（取决于本地硬盘和 MySQL 配置。）
</details>

---

### 第 48 课：自定义 `TypeHandler` 类型处理器

**人话讲解：**
数据库只认字符串、数字、日期这些简单类型；但 Java 里你想直接用**枚举 `Gender`**、**集合 `List<String>`（数据库存 JSON）**，或者让手机号“**存进库自动加密、查出来自动解密**”。**`TypeHandler`** 就是夹在中间做格式互转的专职翻译！

```java
// 示例：把 Java 的枚举 code(1/2) 存进数据库 TINYINT，查出来自动变回枚举
@MappedTypes(Gender.class)
@MappedJdbcTypes(JdbcType.TINYINT)
public class GenderTypeHandler extends BaseTypeHandler<Gender> {
    @Override
    public void setNonNullParameter(PreparedStatement ps, int i, Gender g, JdbcType jt) throws SQLException {
        ps.setInt(i, g.getCode());
    }
    @Override
    public Gender getNullableResult(ResultSet rs, String col) throws SQLException {
        int code = rs.getInt(col);
        return rs.wasNull() ? null : Gender.fromCode(code);
    }
    @Override
    public Gender getNullableResult(ResultSet rs, int idx) throws SQLException {
        int code = rs.getInt(idx);
        return rs.wasNull() ? null : Gender.fromCode(code);
    }
    @Override
    public Gender getNullableResult(CallableStatement cs, int idx) throws SQLException {
        int code = cs.getInt(idx);
        return cs.wasNull() ? null : Gender.fromCode(code);
    }
}
```
注册后（在 `mybatis-config.xml` 的 `<typeHandlers>` 或 Spring Boot `type-handlers-package` 里配一下），MyBatis 就全自动帮你转换了！

> ⚠️ **避坑提醒**：`rs.getInt(col)` 遇到数据库 `NULL` 时会偷偷返回 **`0`**，一定要用 **`rs.wasNull()`** 判断一下，不然把空值误翻成枚举 0！

🎯 **过关小练习**：想想如果数据库里 `tags` 字段存 JSON 字符串 `["Java","MySQL"]`，`TypeHandler` 两个核心方向分别该干什么？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
① **写入数据库方向（`setNonNullParameter`）**：把 Java `List<String>` 用 Jackson/Gson 序列化成 JSON 字符串 `ps.setString(i, json)`；② **读出方向（`getNullableResult`）**：拿到 JSON 字符串再反序列化回 `List<String>`（空值返回 `null`）。
</details>

---

### 第 49 课：插件机制 `Interceptor`（手写慢 SQL 耗时报警插件）

**人话讲解：**
MyBatis 预留了 4 个“收费站（核心执行对象）”，允许你的插件用**动态代理 + 责任链**插队进去监控或改写 SQL（`PageHelper`、多租户、数据权限插件全都是这么写的！）：

1. **`Executor`**：总指挥（决定走不走缓存、调哪条查询/更新）。
2. **`StatementHandler`**：管 SQL 语句的组装与执行（改写分页 SQL 最常拦它）。
3. **`ParameterHandler`**：管给 `?` 塞参数。
4. **`ResultSetHandler`**：管把表格结果打包成 Java 对象。

**亲手写一个“慢 SQL 监控报警插件”：**
```java
@Intercepts({
    @Signature(type = StatementHandler.class, method = "query",
               args = {Statement.class, ResultHandler.class}),
    @Signature(type = StatementHandler.class, method = "update",
               args = {Statement.class})
})
public class SlowSqlInterceptor implements Interceptor {
    @Override
    public Object intercept(Invocation invocation) throws Throwable {
        long start = System.currentTimeMillis();
        try {
            return invocation.proceed(); // 放行，继续执行原本的逻辑
        } finally {
            long cost = System.currentTimeMillis() - start;
            if (cost > 500) { // 超过 500 毫秒就报警！
                StatementHandler sh = (StatementHandler) invocation.getTarget();
                System.err.println("[慢SQL报警] 耗时=" + cost + "ms，SQL=" + sh.getBoundSql().getSql());
            }
        }
    }
}
```

> ⚠️ **避坑提醒**：如果多个插件同时拦截同一个对象，是**层层套娃代理**的（像俄罗斯套娃），所以插件里千万别写耗时操作，不然所有 SQL 都变慢。

🎯 **过关小练习**：把上面的阈值临时改成 `0` 毫秒，注册进 `mybatis-config.xml` 的 `<plugins>` 里，观察控制台打印出每条 SQL 的耗时。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
验收点：阈值改为 `0` 后在 `mybatis-config.xml` 的 `<plugins>` 里注册 `SlowSqlInterceptor`，再跑任意查询，控制台 `stderr` 会打印红字 `[慢SQL报警] 耗时=...ms，SQL=SELECT ...`。
</details>

---

### 第 50 课：揭秘：Mapper 只有接口没有实现类，凭什么能跑？

**人话讲解（面试高频王牌题！）：**
你只写了 `public interface StudentMapper { Student findById(Long id); }`，连一行 `class StudentMapperImpl` 都没写，可 `session.getMapper(StudentMapper.class).findById(1L)` 居然真查出数据了！

**真相是：JDK 动态代理（在运行期现造一个“隐身替身”）！**
```java
// 极简原理模拟（真实 MyBatis 里的核心思想就是这 10 行！）
StudentMapper proxy = (StudentMapper) Proxy.newProxyInstance(
    StudentMapper.class.getClassLoader(),
    new Class[]{StudentMapper.class},
    (obj, method, args) -> {
        String key = method.getDeclaringClass().getName() + "." + method.getName();
        System.out.println("我去查 XML 里 id 为 [" + key + "] 的 SQL 啦！参数=" + args[0]);
        // 真实源码里这里会调用 SqlSession.selectOne(key, args[0])
        return new Student(1L, "张三", 18);
    }
);
```

**MyBatis 内部对应类名（面试报出这 3 个名字稳稳加分）：**
`MapperRegistry`（注册表）→ **`MapperProxyFactory`**（造替身的工厂）→ **`MapperProxy`**（替身本体，实现 `InvocationHandler`）→ **`MapperMethod`**（把方法名翻译成 `selectOne` / `selectList` / `insert` 等动作）。

> ⚠️ **避坑提醒**：也正因为它是用 **“接口全名 + 方法名”** 去 `Configuration` 的 Map 里找唯一的一条 `MappedStatement`，所以 **MyBatis 的 Mapper 接口不支持方法重载！**（同名的两个 `findBy` 会冲突报错！）

🎯 **过关小练习**：向别人解释为什么在 `StudentMapper` 里同时写 `find(Long id)` 和 `find(String name)` 会启动报错。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
因为 MyBatis 把每条 SQL 用 **`接口全类名 + "." + 方法名`** 当成唯一 key 存进 `Configuration` 的 `mappedStatements` Map 里。同名重载的方法拼接出来的 key 完全一模一样，无法区分！
</details>

---

### 第 51 课：MyBatis 源码全链路断点追踪与设计模式总结

**人话讲解：**
学会把整个生命周期串成一条直线，看源码再也不迷路：

> 📊 **图解 5：MyBatis 源码执行全链路（含四大核心对象）**（完整矢量图解请双击打开配套离线 `.html` 版查看）

```text
① 启动初始化阶段
   SqlSessionFactoryBuilder.build(inputStream)
     → XMLConfigBuilder 解析 mybatis-config.xml
     → XMLMapperBuilder 解析所有 Mapper.xml
     → 每条 <select>/<insert> 标签变成一个 MappedStatement 存入 Configuration 大字典
     → 返回 DefaultSqlSessionFactory

② 运行执行阶段
   factory.openSession() → 创建 Executor（Simple/Reuse/Batch）+ DefaultSqlSession
   session.getMapper(...) → MapperProxyFactory 用 JDK 动态代理返回 MapperProxy
   mapper.findById(1L)
     → MapperProxy.invoke() → MapperMethod.execute()
     → SqlSession.selectOne() → Executor.query()（先查一/二级缓存）
     → StatementHandler（创建 PreparedStatement）
     → ParameterHandler（把 #{id} 填成 1）
     → 执行 SQL 拿到 ResultSet
     → ResultSetHandler（用反射 + TypeHandler 打包成 Student 对象）返回！
```

**面试彩蛋：MyBatis 里用到的 6 个经典设计模式**
建造者（`SqlSessionFactoryBuilder`）、工厂（`SqlSessionFactory`）、代理（`MapperProxy`）、责任链（插件 `Interceptor`）、模板方法（`BaseExecutor`）、装饰器（`CachingExecutor` 包裹普通 Executor）。

🎯 **过关小练习**：在 IDEA 里对 `mapper.findById(1L)` 打断点，按 `F7` 一步步跟进 `MapperProxy.invoke()` 亲眼看一次！

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
实操验收：进入 `MapperProxy.invoke()` 后能亲眼看到它调用了 `cachedInvoker(method).invoke(...)` → `MapperMethod.execute(sqlSession, args)` → `DefaultSqlSession.selectOne(...)`。
</details>

---

### 第 52 课：并发安全与事务本质（`SqlSession` 非线程安全）

**人话讲解：**
每个 `SqlSession` 内部都揣着一个**数据库连接和专属一级缓存**。如果 2 个线程共用同一个 `SqlSession`：线程 A 还没提交，线程 B 突然把它 `commit()` 或 `close()` 了，直接炸裂！
所以规则死板但救命：**`SqlSession` 绝对不能放进类的静态变量或单例成员变量里！**

**那整合 Spring Boot 后，为什么我们把 `@Autowired StudentMapper` 放进单例 `Service` 里天天并发调用却没事？**
因为 Spring 悄悄偷梁换柱，注入的不是原始 `SqlSession`，而是一个叫 **`SqlSessionTemplate`** 的线程安全代理！它每次执行 SQL 时，都从当前线程自己的 **`TransactionSynchronizationManager`（底层是 `ThreadLocal`）** 里取出“属于这个线程自己的那个 `SqlSession`”！

**两种事务管理器（了解）：**
- `JDBC`：纯 MyBatis 自己调 `conn.commit()` / `rollback()`。
- `MANAGED`：把事务交给外面的容器（比如 Spring）接管。

🎯 **过关小练习**：用一句话回答——为什么 `Service` 是单例的，里面 `@Autowired` 的 `Mapper` 却能安全地被 1000 个用户同时调用？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
因为 Spring 注入的并不是原始的非线程安全 `DefaultSqlSession`，而是线程安全的 **`SqlSessionTemplate` 代理对象**；它每次执行都会从当前线程自己的 **`ThreadLocal`** 里取出独享的 `SqlSession`！
</details>

---

### 第 53 课：MyBatis 边角实战：`LIKE` 转义、多库 `jdbcType` 与代码生成器

**1. `LIKE` 模糊查询遇上用户输入 `%` 或 `_` 通配符**
如果学生在搜索框里直接输入一个 **`%`**，你的 `LIKE CONCAT('%', #{kw}, '%')` 就变成 `LIKE '%%%'`，直接把**整张表全查出来了！**
**正确防通配符写法（Java 先转义 + SQL 配 `ESCAPE`）：**
```java
public static String escapeLike(String kw) {
    return kw.replace("\", "\\").replace("%", "\%").replace("_", "\_");
}
```
```xml
WHERE name LIKE CONCAT('%', #{safeKw}, '%') ESCAPE '\'
```

**2. 换到 Oracle / PostgreSQL / 达梦（国企/外包常见！）必踩的 3 个差异：**
- **`jdbcType` 坑**：MySQL 里传 `null` 没问题，但 **Oracle 里必须写明 `#{name, jdbcType=VARCHAR}`**，否则报 `无效的列类型: 1111`！
- **分页语法不同**：MySQL 用 `LIMIT offset, size`；PostgreSQL 用 `LIMIT size OFFSET offset`；Oracle 12c+ 用 `OFFSET ... ROWS FETCH NEXT ... ROWS ONLY`（配 `PageHelper` 可自动适配方言）。
- **主键自增不同**：Oracle 常用序列（`SEQ.NEXTVAL` + `<selectKey>`），达梦/PG 注意双引号大小写与关键字。

**3. 别再手敲 30 张表的重复代码：代码生成器**
真实公司建好表后，常用 **MyBatis-Plus Generator**（或 IDEA 插件 `MyBatisX` / `EasyCode`）一键根据数据库表自动生成 `Entity`、`Mapper.java`、`Mapper.xml`、`Service`，你只需把精力花在核心业务和复杂 SQL 上！

> ⚠️ **避坑提醒**：`MyBatisX` 插件装在 IDEA 里超香——点接口方法左边的小鸟图标能一键跳到对应的 XML SQL，写错 `id` 还会直接标红提示！

🎯 **过关小练习**：说说在 `student` 表的姓名模糊查询里，如果用户输入 `_三`，不转义的话会误匹配出哪些名字？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
会误匹配出**任意 2 个字且第二个字是“三”的名字**（如 `张三`、`李三`、`王三`），因为 `_` 在 SQL `LIKE` 里代表“任意单个字符”！
</details>

---

### 第 54 课：MyBatis 10 大经典报错排雷与 IDEA 断点调试绝招

**收藏级速查表（遇到报错先查这 10 行）：**

| 报错关键词 | 大概率原因 | 10 秒解决法 |
| :--- | :--- | :--- |
| **`Invalid bound statement (not found)`** | 接口和 XML 没配对上！ | 查 4 处：`namespace` 包名、`id` 方法名、`mapper-locations` 路径、**`target/classes` 里有没有真的打包进去这个 XML！** |
| **`BindingException: Parameter 'xxx' not found`** | 多个参数没加 `@Param` | 所有 ≥2 个参数的方法全补 `@Param("xxx")` |
| **`TooManyResultsException`** | 接口返回单个对象，库里却查出 ≥2 条 | 加 `LIMIT 1`、检查重复数据，或返回值改成 `List<T>` |
| **`NullPointerException`** | 查无此人返了 `null` 还调 `.getName()`；或忘了注入 Mapper | 先判空；检查 `@Mapper` / `@MapperScan` |
| **`ResultMaps collection already contains value`** | 同一个 XML 里两个 `resultMap` / `select` 重名，或方法重载 | 改名字确保唯一 |
| **`Mapped Statements collection does not contain value`** | `mybatis-config.xml` 漏注册了 `<mapper>` | 补上 `<mapper>` 或 `<package>` |
| **`Cannot set property 'x' ... reflection`** | 表字段和 Java 类型不兼容 | 核对列类型与字段类型、检查是否有无参构造方法 |
| **`SQLSyntaxErrorException`** | 拼错 SQL、动态 SQL 多了 `AND`/逗号、`<foreach>` 传了空列表 | 看控制台 `Preparing:` 那一行原句复制到 DBeaver 跑 |
| **`Error parsing SQL Mapper Configuration`** | XML 标签顺序不对，或 URL 里的 `&`、SQL 里的 `<` 没转义 | `&` → `&amp;`，`<` → `&lt;` |
| **写操作不报错，但表里没数据！** | 忘了 `session.commit()`！ | 补 `commit()`，或检查 `@Transactional` 事务配置 |

**IDEA 断点调试 4 键通用对照：**
- 🪟/🍎 下一行：`F8`；钻进方法内部：`F7`；跳出当前方法：`Shift + F8`；放行到下一个断点：`F9`（Mac `Cmd + Option + R`）。
- **高级绝招**：右键红点断点，填入条件（如 `id == 5L`），循环 1000 次也能精准停在第 5 条！

🎯 **过关小练习**：故意把 `StudentMapper.xml` 里的 `id="findById"` 改错一个字母，跑一遍亲眼看一次 `Invalid bound statement` 报错！

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
验收点：运行后会看到经典报错 `org.apache.ibatis.binding.BindingException: Invalid bound statement (not found): com.demo.mapper.StudentMapper.findById`——以后看到它先查 4 处：`namespace`、`id`、`mapper-locations`、`target/classes`！
</details>

---

## 第 6 阶段：Spring 全家桶、权限、联调与真实企业业务

> 这一阶段把 MyBatis 装进真正的现代网站后台里，并补齐**找工作必须懂的联调、权限（RBAC）、Excel、OSS、幂等与 Web 安全**！

### 第 55 课：网络通信人话版：HTTP / HTTPS / JSON / TCP

**人话讲解：**
浏览器和你的 Java 后台之间隔着网线，靠一套全世界统一的“写信格式”沟通：
- **TCP**（底层快递员）：确保信不丢、不乱序；**三次握手**就像打电话先确认“喂听得见吗→听得见，你呢→我也听得见”，**四次挥手**就是客气挂电话。
- **HTTP**（信的格式）：
  - 常用动作（RESTful）：`GET` 查、`POST` 增、`PUT` 改、`DELETE` 删。
  - **必背状态码**：`200` 成功、`400` 你参数传错了、`401` 你没登录、`403` 你登录了但没权限、`404` 地址不存在、`500` 我服务器代码炸了！
- **HTTPS**：给 HTTP 套上 TLS 加密防窃听（网址栏的小锁头）。
- **JSON**：前后端通用的数据打包格式，长这样：`{"id": 1, "name": "张三", "age": 18}`。

🎯 **过关小练习**：说出 `401 Unauthorized` 和 `403 Forbidden` 的本质区别（答：401 是“不知道你是谁/没登录”，403 是“知道你是谁，但你不准进”）。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
`401` 表示**未认证（不知道你是谁，没登录或 Token 过期）**，让用户去登录；`403` 表示**已认证但无权限（知道你是谁，但你的角色不允许访问这个按钮）**。
</details>

---

### 第 56 课：前后端联调必会：浏览器 F12、`CORS` 跨域与 `Knife4j` 接口文档

**人话讲解（新手第一次联调必卡的 3 关）：**
1. **浏览器 `F12`（Mac：`Cmd + Option + I`）看 `Network`（网络）面板**：
   接口调不通别光看后端，按 `F12` 点 `Network` → 过滤 `Fetch/XHR` → 看请求网址、请求头（Token 带没带）、传的 JSON 对不对、返回的状态码和报错信息！
2. **`CORS` 跨域报错（前端说“我被浏览器拦住了！”）**：
   因为安全规则“同源策略”，前端运行在 `http://localhost:5173`，调你后端 `http://localhost:8080` 时，域名/端口不同，**浏览器会直接拦截响应**！
   **后端放行解法（开发环境示例，线上要填具体前端域名！）：**
```java
@Configuration
public class CorsConfig implements WebMvcConfigurer {
    @Override
    public void addCorsMappings(CorsRegistry registry) {
        registry.addMapping("/**")
                .allowedOriginPatterns("http://localhost:*")
                .allowedMethods("GET", "POST", "PUT", "DELETE", "OPTIONS")
                .allowedHeaders("*")
                .allowCredentials(true);
    }
}
```
3. **自动生成接口文档（Swagger / OpenAPI 3 / `Knife4j`）**：
   不用手写 Word 文档发给前端！引个 `com.github.xiaoymin:knife4j-openapi3-jakarta-spring-boot-starter` 依赖（**注意：配 Spring Boot 4 + `springdoc-openapi 3.x` 需用 `Knife4j 5.0.0+`**；老 4.x 混配 Boot 4 会报签名冲突！）、给接口贴上 `@Operation(summary = "按ID查学生")`，启动访问 `/doc.html` 就能在线看文档、直接点按钮测接口！

> ⚠️ **避坑提醒**：`CORS` 拦截是**浏览器**干的，所以你用 Apifox/Postman 测接口正常，不代表前端浏览器能调通！

> 💡 **测接口实操**：没用过 Apifox / Postman / `curl`？请对照文末 **附录 H（接口测试速成卡）** 练一遍。

🎯 **过关小练习**：打开任意网页，按 `F12` 点开 `Network`，刷新页面找出一个返回 `200` 的请求查看它的 `Headers`。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
验收点：在 `Network → Headers` 里能看到 `Request URL`、`Request Method: GET`、`Status Code: 200 OK` 以及响应头里的 `Content-Type`。
</details>

---

### 第 57 课：Spring 核心（上）：IoC 与 DI（告别自己 `new` 对象）

**人话讲解：**
以前你自己写 `StudentService service = new StudentService();`，如果它又依赖 `StudentMapper`、`RedisTemplate`，关系网像蜘蛛网一样乱！
- **IoC（控制反转）**：把造对象的权力交给 **Spring 大仓库（容器）**，你只需贴标签（`@Component`、`@Service`、`@Repository`、`@RestController`），Spring 启动时统一帮你造好并管起来（叫 **Bean**）。
- **DI（依赖注入）**：需要谁直接伸手要，Spring 自动塞给你！**推荐用构造方法注入（配合 Lombok `@RequiredArgsConstructor` 超清爽）**：

```java
@Service
@RequiredArgsConstructor
public class StudentService {
    private final StudentMapper studentMapper; // Spring 自动注入！

    public Student getById(Long id) {
        return studentMapper.findById(id);
    }
}
```

> ⚠️ **避坑提醒**：Spring Bean 默认是**单例**的！千万别在 `Service` 或 `Controller` 里定义用来存某次请求临时数据的成员变量（比如 `private Long currentUserId;`），并发时会把张三的 ID 串给李四！

🎯 **过关小练习**：为什么现在 Spring 官方更推荐“构造方法注入”而不是到处写 `@Autowired` 字段注入？（提示：更清晰、可用 `final` 不可变、方便写单元测试！）

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
构造方法注入的 3 大优势：① 依赖字段可以加 `final`，不可变更安全；② 写单元测试时可以直接 `new StudentService(mockMapper)`，无需启动 Spring；③ 类依赖过多时一眼就能看出来，提醒你拆分职责！
</details>

---

### 第 58 课：Spring 核心（下）：AOP、Bean 生命周期与循环依赖

**人话讲解：**
- **AOP（面向切面编程）**：想给全公司 100 个接口都加上“记录谁在什么时候调了它、花了多少毫秒”？总不能每个方法里复制粘贴吧！AOP 就是**用动态代理给所有方法外面套个透明外壳**，在方法执行前后自动干活。**Spring 的 `@Transactional` 事务、日志审计、限流全靠 AOP！**
- **Bean 生命周期 4 个关键节点（人话版）**：
  ① 造出空壳（实例化）→ ② 把依赖塞进去（属性填充）→ ③ 初始化回调（`@PostConstruct`）→ ④ 放进单例池等你用 → 程序关闭时销毁。
- **循环依赖（面试常问）**：`A` 里面要注入 `B`，`B` 里面又要注入 `A`，谁先出生？Spring 靠**三级缓存**（提前把还没装修完的 A 代理引用暴露出来）解决字段注入的循环依赖——但**最佳实践是重构代码拆开它，别写循环依赖！**

> ⚠️ **避坑提醒**：Spring 默认对接口用 JDK 动态代理，对普通类用 CGLIB 子类代理。

🎯 **过关小练习**：用自己的话举一个适合用 AOP 统一处理的场景。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
常见适合用 AOP 的场景：统一操作审计日志（记录谁在何时改了哪条数据）、接口耗时监控、统一权限校验、防重复提交注解 `@NoRepeatSubmit`、限流等。
</details>

---

### 第 59 课：Spring MVC：打造网站的“前台接待窗口”

**人话讲解：**
前端发来的 HTTP 请求先由 `DispatcherServlet`（前台大管家）分发给你写的 `@RestController`，一个规范的接口必须做好这 4 件事：
1. **统一返回格式 `Result<T>`**：不管成功失败，永远返 `{"code": 200, "msg": "ok", "data": ...}`，前端好处理。
2. **参数校验（Validation）**：实体上加 `@NotBlank`、`@Min(1)`，接口参数加 `@Valid`，不用写一堆 `if (name == null)`。
3. **全局异常捕获 `@RestControllerAdvice`**：把代码里抛出的异常统一包成友好的 JSON 报错返给前端，**绝不能把一大段 Java 报错堆栈暴露给黑客看！**
4. **拦截器 `HandlerInterceptor`**：在进 `Controller` 之前统一查验登录令牌（Token），没登录直接拦在门外返 `401`。

```java
@RestController
@RequestMapping("/api/students")
@RequiredArgsConstructor
public class StudentController {
    private final StudentService studentService;

    @GetMapping("/{id}")
    public Result<Student> getById(@PathVariable Long id) {
        return Result.ok(studentService.getById(id));
    }
}
```

🎯 **过关小练习**：写出一个通用的 `Result<T>` 类，包含 `code`、`msg`、`data` 和 `ok(data)` / `fail(code, msg)` 静态方法。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
参考答案见 **附录 F.3**：`public class Result<T> { private int code; private String msg; private T data; ... }`，配合 `GlobalExceptionHandler` 使用。
</details>

---

### 第 60 课：Jackson JSON 序列化必会与 4 大坑（防泄密 + 防精度丢失）

**人话讲解：**
Spring Boot 默认内置 **Jackson**，负责把你返回的 Java `Student` 对象自动变成 JSON 字符串发给前端，以及把前端发来的 JSON 变回 Java 对象。

**职场必会的 4 个保命注解/配置：**

1. **绝不能把密码返给前端！** —— 在 `User` 实体类上加 **`@JsonIgnore`**（更规范的做法是专门建一个不含 `password` 的 `UserVO` 返回对象！）：
```java
@JsonIgnore
private String password;
```
2. **64 位雪花算法 `Long` ID 传前端变 `...00` 丢精度！**（JS 最大安全整数是 `2^53 - 1`）
   在单个字段加 `@JsonSerialize(using = ToStringSerializer.class)`，或者直接全局把所有 `Long` 序列化成字符串：
```java
// Spring Boot 4 + Jackson 3 最新写法（包名已变为 tools.jackson.*！）
import org.springframework.boot.jackson.autoconfigure.JsonMapperBuilderCustomizer;
import tools.jackson.databind.module.SimpleModule;
import tools.jackson.databind.ser.std.ToStringSerializer;

@Bean
public JsonMapperBuilderCustomizer jsonMapperToStringCustomizer() {
    return builder -> {
        SimpleModule module = new SimpleModule();
        module.addSerializer(Long.class, new ToStringSerializer());
        builder.addModules(module);
    };
}
```
> **老公司 Spring Boot 3 / Jackson 2 对照提示**：若接手老项目，类名是 `Jackson2ObjectMapperBuilderCustomizer`（包名 `com.fasterxml.jackson.*`），写 `builder -> builder.serializerByType(Long.class, ToStringSerializer.instance)`。而 **`@JsonIgnore`、`@JsonFormat`、`@JsonProperty` 等注解在 Jackson 3 中依然留在 `com.fasterxml.jackson.annotation.*`！**
3. **日期字段返回格式不对或差 8 小时** —— 用 `@JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")`（见第 13 课）。
4. **字段不想返 `null` 给前端** —— 全局配 `spring.jackson.default-property-inclusion: non_null`，或单字段 `@JsonInclude(JsonInclude.Include.NON_NULL)`。

> ⚠️ **避坑提醒**：如果写了 `@JsonIgnore` 在字段上，前端**注册传密码**的时候也会被忽略变成 `null`！正确写法：`@JsonProperty(access = JsonProperty.Access.WRITE_ONLY)`（只允许前端写进来，绝不允许返出去！），或者拆成 `LoginDTO` 和 `UserVO`！

🎯 **过关小练习**：为什么说“给 `User` 类拆分成 `UserVO`（返回给前端）和 `User`（数据库实体）”比在 `password` 上贴 `@JsonIgnore` 更安全？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
直接把实体返给前端时，只要哪天同事忘了加 `@JsonIgnore`、或者新加了一个敏感字段（如 `idCard`、`salt`），就会直接泄露给前端！而独立的 `UserVO` 只包含允许展示的字段（**白名单思维**），最安全。
</details>

---

### 第 61 课：Spring Boot 4.2：一键搭好现代后台与三层架构

**人话讲解：**
以前搭老 Spring 项目光配 XML 就能配两天。**Spring Boot** 靠“**约定大于配置 + 自动装配**”，让你引入一个 `starter` 依赖、写 5 行 `application.yml`，就能直接点运行按钮启动内置 Tomcat 服务器！

**规范的三层架构（永远别乱放代码！）：**
```text
Controller（接待员）：接请求、校验参数、返 JSON —— 不写复杂业务、不直接调 Mapper！
    ↓
Service（业务主管）：算钱、判断库存、管事务 @Transactional —— 核心逻辑全在这！
    ↓
Mapper（数据库管家）：只负责发 SQL 查改数据！
```

**怎么建项目？** IDEA 里 `New Project → Spring Initializr`，选 **JDK 25 或 21**、**Spring Boot 4.2**（注：**3.5 已于 2026-06 EOL、4.0 于 2026-12-31 EOL**），勾上 `Spring Web`、`MyBatis Framework`、`MySQL Driver`、`Lombok`、`Validation`！


> ⚠️ **新老教程三代差异避坑（抄网上代码必看！）**：
> 1. **Boot 2 → Boot 3/4**：包名从 `javax.*`（如 `javax.validation.Valid`、`javax.servlet.*`）全部改为 **`jakarta.*`**！
> 2. **Boot 3 → Boot 4（基于 Spring Framework 7）**：默认 JSON 库从 Jackson 2 升级为 **Jackson 3**——核心包名从 `com.fasterxml.jackson.*` 变为 **`tools.jackson.*`**，异常改为非检查的 `JacksonException`，配置项 `spring.jackson.read/write.*` 移至 `spring.jackson.json.read/write.*`；临时兼容旧行为可配 `spring.jackson.use-jackson2-defaults=true`（注释 `@JsonFormat`/`@JsonIgnore` 仍留在 `com.fasterxml.jackson.annotation.*`）。

🎯 **过关小练习**：打开启动类上的 `@SpringBootApplication`，看看它由哪三个核心注解组成（`@SpringBootConfiguration`、`@EnableAutoConfiguration`、`@ComponentScan`）。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
三个核心注解：`@SpringBootConfiguration`（标明这是配置类）、`@EnableAutoConfiguration`（开启自动装配魔法）、`@ComponentScan`（自动扫描当前包及子包里的 `@Service`/`@RestController` 等）。
</details>

---

### 第 62 课：Spring Boot 正式牵手 MyBatis + `@Transactional` 失效 6 大坑

**人话讲解：**
装好 `org.mybatis.spring.boot:mybatis-spring-boot-starter`（Spring Boot 4 对应最新 **`4.1.0`**；注意：**若同时用了 MyBatis-Plus，两者只能二选一，不要重复引入！**）后，再也不用写 `MyBatisUtil` 和 `mybatis-config.xml` 了！全写在 `application.yml` 里：

```yaml
spring:
  datasource:
    url: jdbc:mysql://127.0.0.1:3306/learn_mybatis?serverTimezone=Asia/Shanghai&characterEncoding=utf8
    username: root
    password: ${DB_PASS:123456} # 线上从环境变量读取，不把真密码写死进代码！
mybatis:
  mapper-locations: classpath:mapper/*.xml
  type-aliases-package: com.demo.entity
  configuration:
    map-underscore-to-camel-case: true
```
在启动类加 `@MapperScan("com.demo.mapper")`，在需要事务的 Service 方法上贴 **`@Transactional(rollbackFor = Exception.class)`** 即可！

**面试必考！`@Transactional` 失效的 6 大经典坑：**
1. **同类内部自己调自己**：`this.b()` 没走 Spring 代理对象！解决：拆成两个 Service 或注入自身代理。
2. **方法不是 `public`**（代理默认拦不住 `private`）。
3. **把异常 `try-catch` 吞掉了**没重新抛出去。
4. **抛了检查异常（如 `IOException`），但没写 `rollbackFor = Exception.class`**（默认只回滚 `RuntimeException`！）。
5. **所在的类根本没交给 Spring 管**（忘了加 `@Service`）。
6. **数据库引擎不是 InnoDB**，或者在方法里自己开了新线程去执行 DB 操作（新线程不在同一个事务里！）。

🎯 **过关小练习**：为什么平时一定要养成习惯写成 `@Transactional(rollbackFor = Exception.class)` 而不是只写光秃秃的 `@Transactional`？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
因为 Spring 默认只在抛出 **`RuntimeException`（非检查异常）和 `Error`** 时才自动回滚；如果业务抛出了 `IOException`、`SQLException` 等检查异常，光秃秃的 `@Transactional` **不会回滚**，数据就写脏了！
</details>

---

### 第 63 课：Maven 依赖冲突排查实战（告别 `NoSuchMethodError`）

**人话讲解：**
项目里 A 工具依赖了 `fastjson 1.2.83`，B 工具依赖了 `fastjson 2.0`，Maven 只能选一个版本塞进程序——选错了运行时就会炸 **`NoSuchMethodError`** 或 **`ClassNotFoundException`**！

**3 步精准排雷：**
1. **打印依赖树**（Windows/Mac 终端都能敲）：
```bash
mvn dependency:tree -Dincludes=com.alibaba:fastjson
```
   一眼就能看清到底是**哪个父依赖**悄悄带进了老版本！
2. **排除冲突的老版本 `<exclusions>`**：
```xml
<dependency>
    <groupId>com.example</groupId>
    <artifactId>some-lib</artifactId>
    <version>1.0.0</version>
    <exclusions>
        <exclusion>
            <groupId>com.alibaba</groupId>
            <artifactId>fastjson</artifactId>
        </exclusion>
    </exclusions>
</dependency>
```
3. **最省力神器**：在 IDEA 装插件 **`Maven Helper`** → 打开 `pom.xml` 点底部 `Dependency Analyzer` → 切到 `Conflicts` → 右键红色冲突依赖点 **`Exclude`**，IDEA 自动帮你改好 `pom.xml`！

**Maven 仲裁小规则（面试偶考）：** ① **路径最短优先**（直接依赖赢传递依赖）；② 路径一样长时，**谁写在 `pom.xml` 前面谁赢**。

> ⚠️ **避坑提醒**：改完 `pom.xml` 记得点 IDEA 右上角的 **刷新小图标（Load Maven Changes）**，不然新配置不会生效！遇到莫名其妙缓存坏了可先执行 `mvn clean compile -U`。

🎯 **过关小练习**：如果 `pom.xml` 里 A 依赖了 `X:1.0`（深度 2），你自己直接写了 `X:2.0`（深度 1），Maven 默认会选用哪个版本？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
选用 **`X:2.0`**！因为 Maven 依赖仲裁第一条原则是**“路径最短优先”**——直接依赖（深度 1）赢传递依赖（深度 2）。
</details>

---

### 第 64 课：认证与权限体系：`Cookie`/`Session`/`JWT`、`RBAC` 与 `Sa-Token`/`Spring Security`

**人话讲解（后台系统 90% 都离不开！）：**

**1. 怎么记住“你是谁”？（登录认证演进）**
- **`Cookie` + `Session`**：服务端把你的登录记录存自己内存里，发你一张编号小纸条（Cookie）。缺点：多台服务器（集群）之间默认不共享，得靠 Redis 集中存。
- **`JWT`（令牌）**：服务器用密钥盖章签发一张写着 `userId=1, 过期时间=2小时` 的加密门票发给前端；前端每次请求放请求头 `Authorization: Bearer <token>` 带回来。服务器**验章就知道真假**！
  - ⚠️ **坑**：JWT 一旦签发默认很难半路作废（比如踢人下线），实际公司常配合 **Redis 黑名单/白名单** 使用！

> 📊 **图解 6：RBAC 权限模型 5 张核心表关系**（完整矢量图解请双击打开配套离线 `.html` 版查看）

**2. 怎么管“你能干什么”？（RBAC 权限模型，国内必备！）**
核心 5 张表：**用户表 `sys_user`** ↔ **角色表 `sys_role`** ↔ **菜单/按钮权限表 `sys_menu`**（中间两张关系表：`sys_user_role`、`sys_role_menu`）。
比如：给“运营”角色勾上“导出订单”，给“普通员工”只勾“查看订单”。新员工入职只需给他绑个角色，不用一个个勾权限！

**3. 框架选型：**
- **Spring Security（Boot 4 对应 7.x）**：官方标准、功能极全、面试常问。**避坑**：7.x 彻底删掉了 `.and()` 链式写法和 `authorizeRequests()`，抄老教程时必须改成 **Lambda DSL + `authorizeHttpRequests()`**！
- **Sa-Token（最新 `1.46.x`，`1.45.0+` 起原生支持 Spring Boot 4）**：国产超轻量神器，一行 `StpUtil.login(userId)` + `@SaCheckPermission("order:export")` 就能搞定登录、踢人、权限！中小公司用得越来越多。

🎯 **过关小练习**：画出 RBAC 模型 5 张表的名字以及它们之间是多对多还是多对一关系。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
5 张表：`sys_user`（用户）↔ **`sys_user_role`**（中间表）↔ `sys_role`（角色）↔ **`sys_role_menu`**（中间表）↔ `sys_menu`（菜单/按钮）。用户↔角色是**多对多**，角色↔菜单也是**多对多**，中间两张表各拆成一对 `1:N`。
</details>

---

### 第 65 课：职场神器 MyBatis-Plus（单表几乎不用手写 SQL）

**人话讲解：**
国内一大半 Java 公司都在用 **MyBatis-Plus（简称 MP）**——它**只做增强不做改变**，你原来的 XML 一行不用改，单表增删改查却省掉 80% 重复代码！

```java
// 1. Mapper 继承 BaseMapper，瞬间白嫖 17 个单表方法！
public interface StudentMapper extends BaseMapper<Student> {}

// 2. 用 LambdaQueryWrapper 条件构造器：编译期防拼错字段名！
List<Student> list = studentMapper.selectList(
    new LambdaQueryWrapper<Student>()
        .eq(Student::getClassName, "一班")
        .ge(Student::getAge, 18)
        .orderByDesc(Student::getId)
);
```

**MP 4 大职场高频神器：**
1. **逻辑删除（`@TableLogic`）**：点“删除”其实只执行 `UPDATE SET deleted = 1`，查询自动过滤已删除数据——防止手误真删数据救不回来！
2. **乐观锁（`@Version`）**：给表加 `version` 字段，更新时自动拼 `WHERE id=? AND version=1` 并 `+1`，防止两个人同时改同一条数据互相覆盖！
3. **自动填充（`MetaObjectHandler`）**：插入/更新时自动填入 `createdAt` 和 `updatedAt`，不用每次手动 `set`。
4. **自带分页插件（`MybatisPlusInterceptor`）**：安全物理分页！

> ⚠️ **MP 版本兼容大坑（2026-12 最新：`3.5.19`）**：**Spring Boot 4 项目必须引 `mybatis-plus-spring-boot4-starter`**；老公司 **Spring Boot 3** 项目引 **`mybatis-plus-spring-boot3-starter`**；Spring Boot 2 才是老的 `mybatis-plus-boot-starter`！引错启动直接报错！

> ⚠️ **避坑提醒**：**黄金原则**——单表简单查改用 MP 省时间；**一旦遇到复杂多表统计、动态大报表或性能调优 SQL，果断写回 MyBatis XML！**

🎯 **过关小练习**：用 `LambdaQueryWrapper` 相比老的 `QueryWrapper`（字符串 `"class_name"`）最大好处是什么？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
最大好处是**编译期类型安全 + 重构自动同步**：用方法引用 `Student::getClassName`，拼错名字立刻红线报错，将来改字段名 IDEA 也能一键全项目重命名；老的 `QueryWrapper` 写死字符串 `"class_name"`，拼错直到线上运行才炸！
</details>

---

### 第 66 课：企业天天干的 4 种高频业务（面试官一听就知道你做过真项目！）

1. **文件上传与对象存储（RustFS / 阿里云 OSS，原 MinIO）**
   - **别把图片直接存进数据库（撑爆表）或服务器本地文件夹（多台机器找不到）！** 正确做法：传到兼容 S3 协议的对象存储（本地开源推荐 **RustFS** / **Garage** / **SeaweedFS**；上云用阿里云 OSS / 腾讯云 COS），数据库里**只存图片 URL 地址**；并且校验文件后缀、大小，用 UUID 重命名防覆盖。
   - ⚠️ **2026 重大变化**：老教程爱用的 **MinIO 开源社区版已于 2025-10 停发官方免费 Docker 镜像、2026 年初正式归档只读**（且移除了社区版 Web 控制台），新项目请别再用 `minio/minio:latest`！
2. **Excel 批量导入导出（`Apache Fesod`，原 `EasyExcel` / `FastExcel`）**
   - 老的 Apache POI 导出 10 万行 Excel 会把整个文件塞内存直接 OOM！国内主流演进路线是：**`EasyExcel`（已停止更新） → `FastExcel`（`cn.idev.excel`） → 已捐入 Apache 孵化的 `Apache Fesod`（`org.apache.fesod:fesod-sheet`，入口类 `FesodSheet`）**——同样逐行流式读写不 OOM，API 和注解几乎完全兼容！
3. **定时任务（`@Scheduled` / `XXL-JOB`）**
   - 每天凌晨 2 点自动算账发报表。单台小项目用 Spring 自带 `@Scheduled`；多台服务器集群部署时，用 **`XXL-JOB`** 调度中心，防止 3 台机器同一秒各发一遍重复邮件！
4. **接口幂等性 / 防重复提交（超高频必考！）**
   - 用户网络卡、手抖连点 5 次“立即付款”，**怎么保证只扣 1 次钱、只下 1 张单？**
   - **4 招组合拳**：① 前端点击后按钮立刻置灰；② **唯一索引兜底**（订单号 `order_no` 建 `UNIQUE` 索引）；③ **Redis Token 令牌 / 分布式防重锁**（提交前先删 Token，只有删成功的第 1 次能放行）；④ **状态机乐观锁**（`UPDATE user_order SET status='PAID' WHERE id=? AND status='UNPAID'`，受影响行数为 0 就说明已处理过！）。

🎯 **过关小练习**：说一说“状态机条件更新”为什么能天然防并发重复付款。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
因为 `UPDATE user_order SET status='PAID' WHERE id=? AND status='UNPAID'` 由 MySQL **行锁原子执行**：就算 5 个请求同一毫秒进来，只有**第 1 个**会把 `UNPAID` 改成 `PAID`（返回受影响行数 `1`），后 4 个看到的已经不是 `UNPAID` 了，全都返回 `0`，天然防重！
</details>

---

### 第 67 课：Web 安全红线 + MyBatis & MySQL 联动避坑

**1. 必须守住的 4 条 Web 安全底线：**
- **密码加密**：**绝不能明文存数据库，也别只用裸 MD5**（容易被彩虹表秒破）！必须用 **`BCrypt`**（`BCryptPasswordEncoder`，自动随机加盐，哪怕两个人都设 `123456`，库里存的密文也完全不同！）。
- **防 SQL 注入**：MyBatis 坚持用 `#{}`，禁用未经校验的 `${}`。
- **防 XSS（跨站脚本）**：别人把 `<script>偷Cookie</script>` 当评论存进库，展示给管理员看时自动执行了！解法：前端转义展示 + 后端过滤富文本。
- **防水平越权（最容易被黑客扫出的漏洞！）**：张三把查订单接口 `/orders/1001` 改成 `/orders/1002`，就看到了李四的订单！**永远要在 SQL 条件里带当前登录人 ID：`WHERE id = #{id} AND user_id = #{currentUserId}`！**

**2. MyBatis + MySQL 最隐蔽的线上大坑：**
Java 里传了个 `Long phone = 13800138000L`，但数据库 `phone` 列是 `VARCHAR`！MyBatis 发出 `WHERE phone = 13800138000`（没加引号），**触发 MySQL 隐式类型转换，整张表的索引当场失效，查询从 2ms 变成 3 秒！** 牢记：字段类型和 Java 参数类型必须严格一致！

🎯 **过关小练习**：检查一个“修改收货地址”接口，如果你只写 `UPDATE address SET ... WHERE id = #{id}`，会有什么严重安全漏洞？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
**严重水平越权漏洞！** 恶意用户只要把请求里的 `id` 改成 `1、2、3...`，就能把全站所有用户的收货地址改掉！必须加上 `AND user_id = #{currentUserId}`！
</details>

---

### 第 68 课：企业多环境配置、Logback 日志、连接池与读写分离

**人话讲解：**
- **多环境配置（Profile）**：拆成 `application.yml`（公共）+ `application-dev.yml`（本地开发）+ `application-test.yml`（测试）+ `application-prod.yml`（线上），启动时用 `--spring.profiles.active=prod` 切换，绝不连错库！
- **日志规范（SLF4J + Logback）**：业务里**禁止用 `System.out.println()`**！用 `log.info("下单成功，orderNo={}", orderNo)`（使用 `{}` 占位符，不用 `+` 拼字符串）；配日志滚动切割（按天/大小分文件，防止把磁盘塞满），带上 `traceId` 方便一条请求从头追到尾。
- **数据库连接池 `HikariCP`**：Spring Boot 默认自带的最快连接池。它像“提前养着 10 条通往 MySQL 的电话线”，用完放回池里下次继续用，不用每次重新拨号。
- **读写分离 & 动态多数据源**：业务变大后，用 `AbstractRoutingDataSource` 或 `dynamic-datasource` 把写请求发主库、读请求发从库（注意刚写完立刻要读的地方强制切回主库防延迟！）。
- **上线健康体检：`Spring Boot Actuator`**：引入 `spring-boot-starter-actuator` 后，访问 `/actuator/health` 就能自动告诉 Nginx / 监控系统“我的 Java 服务、MySQL 和 Redis 是否都活着”（注意：线上**不要**把 `env`、`heapdump` 等敏感端点暴露到公网！）。

🎯 **过关小练习**：为什么生产环境日志级别一般设为 `INFO` 而不是 `DEBUG`？（提示：`DEBUG` 会打印海量 SQL 和细节，瞬间打满硬盘并拖慢性能。）

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
`DEBUG` 级别会打印海量框架内部细节和每条 SQL 参数，高并发下会瞬间**打满服务器磁盘**并因频繁写盘拖慢接口响应；生产环境通常设为 `INFO`（关键业务节点）+ `ERROR`（异常报警）。
</details>

---

## 第 7 阶段：提速抗压神器与 2026 AI 亮点

> 数据库 MySQL 存在硬盘上，单台大概扛几千 QPS；网站爆火时，全靠 **Redis** 提速、**消息队列** 排队扛压！

### 第 69 课：Redis 入门与安装（Win / Mac / Linux + 5 大数据结构）

**人话讲解：**
Redis 是住在**内存**里的“超快记事本”，读写速度是 MySQL 的几十到上百倍（每秒能扛 10 万次左右！），所以用来存热点数据、验证码、登录 Token、排行榜和分布式锁。

**三端安装：**
- 🐧 **Linux**：`sudo apt install -y redis-server && sudo systemctl enable --now redis-server`（或直接 Docker 跑 `redis:8`），验证 `redis-cli ping` 返回 `PONG`！
- 🍎 **Mac**：`brew install redis && brew services start redis`
- 🪟 **Windows**：官方不维护原生新版，最推荐用 **Docker** 一键跑（学完第 80 课可直接用：`docker run -d --name redis -p 6379:6379 redis:8`），或在 WSL2 里安装；连上后用 `redis-cli ping` 返回 `PONG` 即成功！

**必会的 5 大数据结构：**

| 类型 | 一句话人话 | 真实场景 |
| :--- | :--- | :--- |
| **`String`** | 存一条文字或数字 | 短信验证码（设 5 分钟过期）、商品 JSON 缓存、计数器 |
| **`Hash`** | 像一个小型 Map 对象 | 购物车（`userId -> {商品ID: 数量}`） |
| **`List`** | 排队的双向清单 | 最新动态列表、简易消息队列 |
| **`Set`** | 自动去重的小袋子 | 点赞用户集合、共同好友 |
| **`ZSet`（有序集合）** | 带分数的排行榜 | 游戏积分榜、热搜榜 Top 10 |

🎯 **过关小练习**：如果想做“今日商品销量 Top 10 排行榜”，你会选 Redis 哪种数据结构？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
选 **`ZSet`（有序集合）**！成员存 `商品ID`，分数（score）存销量，用 `ZINCRBY` 累加销量、`ZREVRANGE key 0 9 WITHSCORES` 秒取 Top 10！
</details>

---

### 第 70 课：Redis + MyBatis 缓存实战与数据一致性策略

**人话讲解：**
标准套路叫 **Cache-Aside（旁路缓存模式）**：
- **读数据时**：先查 Redis → 命中直接秒回；没命中再查 MySQL → 写回 Redis 并**设上过期时间（TTL）** → 返回！
- **改数据时**：**先更新 MySQL，再删除 Redis 里的旧缓存**（不要直接覆盖缓存，并发下更容易出旧数据！）。下次有人读，会自动重新从 MySQL 拉最新的塞进 Redis。

```java
String key = "student:" + id;
String json = redisTemplate.opsForValue().get(key);
if (json != null) return objectMapper.readValue(json, Student.class);
Student s = studentMapper.findById(id);
if (s != null) {
    redisTemplate.opsForValue().set(key, objectMapper.writeValueAsString(s), Duration.ofMinutes(30));
}
return s;
```

> ⚠️ **避坑提醒**：记住我们在第 46 课说过的结论——**不要开 MyBatis 二级缓存，统一用 Redis**！这样多台服务器共享同一份缓存，还能灵活控制过期时间。

🎯 **过关小练习**：为什么更新数据时通常选择“删除缓存”而不是“更新缓存”？（提示：如果 1 分钟内改了 100 次却没人读，删除只需算 1 次，还减少并发写乱序风险！）

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
两个原因：① 如果 1 分钟内连改 100 次却没人读，删除缓存只算轻量操作，下次有人读时才**懒加载**计算 1 次；② 并发下两个线程同时“更新缓存”更容易出现旧值覆盖新值的乱序脏数据！
</details>

---

### 第 71 课：Redis 线上三大事故（穿透 / 击穿 / 雪崩）与持久化

**面试出现率极高，用 3 个生活比喻一辈子不忘：**

| 事故 | 发生了什么 | 怎么修 |
| :--- | :--- | :--- |
| **缓存穿透** | 黑客狂查 **根本不存在** 的商品 `id=-999`，Redis 永远没缓存，请求全砸穿到 MySQL！ | ① 参数校验挡掉非法 ID；② **缓存空值 `""`（设短 TTL 如 1 分钟）**；③ **布隆过滤器**（超快安检门：说不存在就一定不存在） |
| **缓存击穿** | 某个 **超级爆款热点 key** 刚好到期失效，这一瞬间 10 万人同时冲进 MySQL！ | ① 加 **互斥锁**（只放 1 个人去查库重建缓存，其他人等几毫秒）；② 爆款设“逻辑过期”异步刷新 |
| **缓存雪崩** | **成千上万个 key 在同一秒集体过期**（或 Redis 宕机），全流量冲垮 MySQL！ | ① 过期时间加 **随机偏移**（如 `30分钟 + 随机0~5分钟`）；② Redis 做主从哨兵高可用集群；③ 服务限流降级 |

**Redis 断电数据会全丢吗？靠两种持久化备份：**
- **RDB**（定时拍照快照）：恢复快，但可能丢最后几分钟数据。
- **AOF**（把每次写命令记进日志）：数据更完整，文件偏大。线上通常 **RDB + AOF 混合开启**！

🎯 **过关小练习**：如果 Redis 所有商品缓存都写死凌晨 0 点过期，会引发哪一种事故？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
会引发 **缓存雪崩**（成千上万个 key 在同一秒集体过期，流量瞬间全部砸穿到 MySQL！）。解法：给 TTL 加上随机偏移，如 `24h + random(0~30分钟)`。
</details>

---

### 第 72 课：Redis 分布式锁（多台服务器防卖重最后 1 张票）

**人话讲解：**
Java 里的 `synchronized` 只能锁住**这一台电脑**。公司上线了 3 台服务器同时抢最后 1 张演唱会门票，每台自己的锁根本挡不住另外两台！所以需要一把**大家共同认账的“大厅门锁”——Redis 分布式锁**。

**最核心的 3 条保命规矩：**
1. 加锁必须 **原子操作并设过期时间**（防机器突然断电永远不解锁，变成死锁！）：`SET lock:ticket:1 <唯一UUID> NX PX 10000`。
2. 谁加的锁**只能由谁来解**（解锁时用 Lua 脚本比对 `UUID` 再删，防止 A 超时锁自动开了、B 加上锁，结果 A 跑完把 B 的锁给误删了！）。
3. 业务没跑完锁快到期了怎么办？直接用现成成熟库 **Redisson**，它自带 **看门狗（Watchdog）** 机制自动帮业务线程续期！

🎯 **过关小练习**：为什么解 Redis 锁时不能直接写 `redis.delete(lockKey)`？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
如果线程 A 业务卡顿超过锁过期时间，锁自动释放后被线程 B 抢到；此时 A 跑完直接无脑 `delete(lockKey)`，**会把 B 的锁给误删掉**，导致 C 也冲进来产生并发事故！所以必须用 Lua 脚本校验 `UUID` 是自己加的才删。
</details>

---

### 第 73 课：消息队列入门（RabbitMQ / RocketMQ）

**人话讲解：**
双十一你点完“下单”，后台其实还要：① 扣库存 → ② 发短信 → ③ 加积分 → ④ 通知仓库发货。如果用户必须等这 4 步全跑完页面才跳出“成功”，太慢而且 SMS 短信服务一挂整个下单都跟着崩！

**消息队列（MQ）就像餐厅的“排队叫号票箱”：**
订单服务只管扣完库存、往票箱里塞张纸条“张三下单成功啦！”，**10 毫秒立刻返回用户“下单成功”**；短信服务、积分服务各自慢慢从票箱里取纸条干活！

**三大核心价值（背熟这 6 个字！）：**
- **异步**（不用干等非核心步骤）
- **解耦**（短信服务挂了，不影响下单主流程）
- **削峰**（每秒 1 万单涌进来，先排进队列，后台按 MySQL 能承受的速度匀速消费，数据库不崩！）

**选型常识**：中小型项目常用 **RabbitMQ（最新 4.x，Docker `rabbitmq:4-management`）**；国内电商/金融高并发常用 **RocketMQ**；海量日志大数据流常用 **Kafka**。

🎯 **过关小练习**：说出“注册新用户后发欢迎邮件和新人优惠券”为什么非常适合丢进 MQ。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
因为发邮件、发新人券**不需要用户在“点注册”那一刻干等完成**（异步），且邮件服务器偶发故障或促销瞬间涌入大量注册时，也不能让注册主流程失败或压垮数据库（解耦 + 削峰）。
</details>

---

### 第 74 课：消息队列 3 大坑（丢失、重复消费、延迟关单）

1. **消息怎么保证不丢？（三段都上保险）**
   - 生产者发送时：开启 **确认机制（Confirm）**，没收到回执就重试/记表。
   - MQ 服务器自己：开启 **消息持久化** 到硬盘，重启不丢。
   - 消费者处理时：关闭自动确认，**等数据库真正改完了再手动发送 `ACK` 确认**！
2. **重复消费怎么办？（MQ 常保证“至少送到一次”，可能送两遍！）**
   - 消费端必须做好 **幂等性**（比如用订单号建唯一索引，或先查状态是不是已处理过，确保处理 1 次和处理 5 次结果完全一样！）。
3. **经典业务：下单 15 分钟没付款自动取消订单！**
   - 解法：发一条 **延迟消息**（RocketMQ 延迟等级 / RabbitMQ 死信队列或延迟插件），15 分钟后 MQ 才把它投递给消费者；消费者查数据库发现还是“未支付”，就执行关单并**把库存加回去**！（比每秒钟用定时任务扫全表优雅太多！）

🎯 **过关小练习**：为什么消费端收到 MQ 消息时，绝对不能在“还没更新完数据库前”就先回复 `ACK`？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
如果先发 `ACK` 再改数据库，万一改数据库时程序突然崩溃/断电，MQ 以为你已经处理成功把消息丢掉了，**这条业务数据就永久丢失了！** 必须等业务真正落库成功后再手动 `ACK`。
</details>

---

### 第 75 课：⭐ 选修加分：Elasticsearch 全文搜索入门

**人话讲解：**
在 MySQL 里搜商品 `WHERE title LIKE '%透气跑鞋%'`，既**用不了索引**（慢死），又搜不出来“跑步透气运动鞋”（不会分词！）。

**Elasticsearch（简称 ES）** 专门干搜索！它的秘密武器是 **倒排索引**：
先用中文分词器（如 IK）把“透气跑鞋”拆成 `"透气"`、`"跑鞋"` 两个词，建一张反向目录：`“跑鞋” → [商品1, 商品5, 商品9]`。用户一搜关键字，直接毫秒级查出结果并按相关性打分高亮！

> ⚠️ **避坑提醒**：**ES 是搜索用的，不是主数据库！** 真实项目里数据还是稳稳存在 MySQL 里，再通过 MQ 或 Canal 异步同步进 ES 供搜索。

🎯 **过关小练习**：对比 MySQL `B+ 树` 索引和 ES `倒排索引` 各自最擅长的查询场景。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
MySQL **B+ 树** 擅长精确等值、主键、范围排序和强事务一致查询；ES **倒排索引** 擅长海量文本的**中文分词、模糊关键词搜索、相关性打分排序和高亮展示**。
</details>

---

### 第 76 课：⭐ 选修加分：2026 差异化亮点——Spring AI / 大模型 API 与 RAG 问答

**人话讲解：**
2026 年面试初级 Java 岗，如果简历里除了增删改查，还能做一个**能真正用的 AI 小功能**，辨识度直接拉满！

你不用自己去学复杂的 Python 炼大模型！在 Java 里用 **Spring AI 2.1.x**（适配 Spring Boot 4 + Jackson 3，或直接调大模型兼容 OpenAI 格式的 HTTP 接口）只需十几行就能接入：
0. **认识热门标准 MCP（Model Context Protocol）**：Spring AI 2.x 已原生支持 MCP——它像“**AI 的 USB-C 万能接口**”，让大模型能按统一协议安全调用你写的查订单、查库存工具（面试聊到加分极高！）。
1. **最简智能客服**：把用户的商品咨询发给大模型 API，返回自然语言回答。
2. **RAG（检索增强生成 —— 让 AI 基于“你的私有文档”回答，不胡说八道！）**：
   - 第一步：把你的课程介绍/商城售后规则切成小段，转成**向量**存进向量库（如 PGVector / Milvus / Redis Stack）。
   - 第二步：用户问“买错课能退款吗？”，先搜出最相关的 3 段售后规则。
   - 第三步：把“这 3 段规则 + 用户的问题”一起发给大模型，让它**只依据这 3 段内容回答**！

> ⚠️ **避坑提醒**：API Key（密钥）**绝不能写死在代码里推到 GitHub**（会被秒盗刷！），务必放进环境变量里读取！另外流式输出（一个字一个字蹦出来）配合 `SSE` 体验最好。

🎯 **过关小练习**：想一个能塞进你实战项目里的 AI 小功能（如“商品描述智能润色”“自然语言搜订单”“售后规则问答助手”）。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
推荐选“小而实”且和你业务紧耦合的功能，例如：**基于课程退改规则 PDF 的 RAG 客服问答**（能讲清切片→向量化→检索→拼 Prompt 防胡说）或**按自然语言筛选课程**（“找 200 元以内晚上的 Java 课”→转成结构化查询条件）。
</details>

---

## 第 8 阶段：协作、操作系统、Nginx、排障与微服务

> 这一阶段带你走出“只在自己电脑 IDEA 里跑代码”的新手村，真正具备**上线、救火、团队协作**能力！

### 第 77 课：Git 团队协作实战（分支、冲突、`.gitignore`）

**常用 8 条救命命令：**
```bash
git init                          # 初始化仓库
git status                        # 随时看改了啥（最常用！）
git add .                         # 放进暂存区
git commit -m "feat: 完成学生查询" # 提交存档
git checkout -b feature/order     # 开一条新分支开发功能（别直接在 main 上乱改！）
git pull origin main              # 拉取同事最新代码
git push -u origin feature/order  # 推送到 GitHub/Gitee
git log --oneline -n 10           # 查看最近 10 次存档记录
```

**怎么解决“合并冲突”？**
两个人改了同一文件的同一行，Git 会标出 `<<<<<<< HEAD`、`=======`、`>>>>>>>`。别慌！打开 IDEA 的三栏可视化冲突对比窗口，看懂两边代码，保留对的那份（或合并），保存后再 `add` → `commit` 就好了！

**必须在项目根目录放 `.gitignore`：**
```text
target/
.idea/
*.iml
application-secret.yml
.env
```
> ⚠️ **避坑提醒**：把包含数据库密码、阿里云 Key、AI API Key 的文件推上了公开 GitHub，哪怕 1 分钟后删掉提交历史里还能翻出来——必须立刻去平台重置作废密钥！

🎯 **过关小练习**：在本地建仓库，把第 3 阶段的 `mybatis-demo` 提交 2 次并用 `git log --oneline` 查看。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
验收点：执行 `git log --oneline` 至少能看到 2 条提交记录（如 `a1b2c3d feat: 完成增删改查`、`9f8e7d6 init: 初始化项目`）；再执行 `git status` 显示 `working tree clean`。
</details>

---

### 第 78 课：操作系统基础（进程/线程/死锁）与 Linux 20 个高频命令

**1. 面试必问操作系统 3 概念：**
- **进程 vs 线程**：进程是**一整家工厂**（占独立内存资源，如 IDEA、Chrome）；线程是**工厂里的工人**（共享工厂内存，干活更快更轻量）。
- **死锁是什么？怎么破？**：张三拿着筷子 A 等筷子 B，李四拿着筷子 B 等筷子 A，俩人饿死都等不到！**4 个必要条件**：互斥、占有且等待、不可抢占、循环等待。**破局最简单办法：大家都按固定顺序拿锁**（比如都先拿 ID 小的，再拿 ID 大的！）。

**2. 远程连接 Linux 云服务器（Win / Mac 一模一样！）：**
```bash
ssh root@你的服务器IP
```

**3. 后端最常用的 Linux 命令速查：**
- 找文件看目录：`ls -la`、`cd`、`pwd`、`cp`、`mv`、`rm -i`（慎用 `rm -rf`！）。
- **查线上报错日志（天天用！）**：
  - `tail -f app.log`（实时滚屏盯日志）
  - `grep -n "ERROR" app.log`（搜报错行号）
  - `grep -C 10 "NullPointer" app.log`（连带前后 10 行一起看）
- 查程序和端口：`ps -ef | grep java`、`ss -tlnp | grep 8080`（或 `netstat`）、`kill -15 <PID>`（优雅关闭，别上来就 `kill -9`）。
- 看体检数据：`top`（看 CPU/内存）、`df -h`（看硬盘满没满）、`free -h`（看剩多少内存）、`chmod`（改权限）。

🎯 **过关小练习**：写出一行命令，实时追踪 `app.log` 里包含 `OrderController` 的行。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
`tail -f app.log | grep --line-buffered "OrderController"`（小提示：加 `--line-buffered` 可避免输出被缓存住半天才蹦出来！）。
</details>

---

### 第 79 课：线上救火实操：CPU 飙高 100% 与 OOM 内存溢出排查

**人话讲解（面试高频场景题，背下这 4 步秒杀 80% 同龄人！）：**

**场景 1：服务器 CPU 突然飙到 100%（多半是死循环、疯狂正则或拼命 GC）：**
```bash
# ① 找到最吃 CPU 的 Java 进程 ID（PID）
top
# ② 找到这个进程里最吃 CPU 的那个线程 ID（TID）
top -Hp <PID>
# ③ 把线程 ID 转成 16 进制（例如 12345 -> 0x3039）
printf "%x\n" <TID>
# ④ 打印 Java 线程快照，搜这个 16 进制号，一眼看到卡在哪一行代码！
jstack <PID> | grep -A 30 0x3039
```

**场景 2：报 `OutOfMemoryError`（内存溢出 OOM，多半是全表查进内存、Excel 导出炸了、静态集合只加不删）：**
- 上线启动 JAR 时养成习惯加上参数：**`-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/logs/oom.hprof`**。
- 一旦炸了自动保留“案发现场内存快照”，拉回电脑用免费工具 **MAT / VisualVM / IDEA Profiler** 一打开，直接看是谁占了 90% 的内存！

🎯 **过关小练习**：如果线上突然 CPU 100%，说出排查 4 步里用到的 3 个关键命令（`top`、`printf`、`jstack`）。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
关键 4 步用到 3 个核心命令：**`top`**（找进程和线程 `top -Hp <PID>`）→ **`printf "%x\n" <TID>`**（转 16 进制）→ **`jstack <PID> | grep -A 30 0x...`**（定位具体卡死的代码行）。
</details>

---

### 第 80 课：Docker 容器入门（告别“我电脑上能跑！”）

**人话讲解：**
你把代码发给同事或部署上服务器，常常因为“你 JDK 21、他 JDK 11、MySQL 版本不同”跑不起来。**Docker** 就像一个**标准集装箱**——把你的代码 + JDK + 所有依赖打包进一个 **镜像（Image）**，在 Windows、Mac、Linux 任何电脑上一键跑出一个完全隔离的 **容器（Container）**！

**三端安装：**
- 🪟 **Windows**：安装 Docker Desktop（启用 WSL2 后端）。
- 🍎 **Mac**：安装 Docker Desktop（注意选 Apple Silicon 或 Intel 版）。
- 🐧 **Linux**：直接装原生 **Docker Engine**（性能最好、最贴近服务器！）：按 Docker 官方文档装好 `docker-ce` 和 `docker-compose-plugin` 后，执行 `sudo systemctl enable --now docker`；再把当前用户加入 `docker` 组免每次敲 `sudo`：`sudo usermod -aG docker $USER`（重新登录生效）。

**常用 5 条命令 + 一键起 MySQL & Redis：**
```bash
# 一键启动 MySQL 8
docker run -d --name my-mysql -p 3306:3306 -e MYSQL_ROOT_PASSWORD=123456 mysql:8.4

# 一键启动 Redis 7
docker run -d --name my-redis -p 6379:6379 redis:8

docker ps                # 看正在跑哪些容器
docker logs -f my-mysql  # 看容器日志
docker stop my-redis     # 停止容器
```
**打包自己 Spring Boot 项目的 `Dockerfile`（只要 4 行！）：**
```dockerfile
FROM eclipse-temurin:25-jre # 若用 JDK 21 则改为 21-jre
WORKDIR /app
COPY target/app.jar app.jar
ENTRYPOINT ["java", "-jar", "app.jar"]
```

🎯 **过关小练习**：分清 **镜像（Image）** 和 **容器（Container）** 的区别（提示：镜像是类/图纸，容器是 `new` 出来的运行实例！）。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
**镜像（Image）** 是只读的打包模板/图纸（就像 Java 里的 `class` 类）；**容器（Container）** 是镜像真正运行起来的隔离实例（就像 `new` 出来的对象），一个镜像可以起好几个容器！
</details>

---

### 第 81 课：Nginx 反向代理、负载均衡与 HTTPS 证书

**人话讲解：**
真正上线时，**绝对不会让用户直接访问 `http://你的IP:8080`！** 大家都会在 Java 后台最前面放一个门神 —— **Nginx**：
1. **统一入口 & 动静分离**：访问 `/api/**` 转发给后端 Java（`8080`），访问网页 HTML/图片直接由 Nginx 秒发！
2. **解决线上跨域**：前后端都在同一个域名 `https://demo.com` 下，浏览器再也不报 CORS！
3. **负载均衡**：后面挂 3 台 Java 服务器，Nginx 自动把请求轮流分给它们，一台挂了自动跳过。
4. **HTTPS 小锁头**：给 Nginx 配上免费 SSL 证书（如 Let's Encrypt），不用改一行 Java 代码全站变加密 HTTPS！

**最简 `nginx.conf` 示例：**
```nginx
upstream backend {
    server 127.0.0.1:8080;
    server 127.0.0.1:8081;
}
server {
    listen 80;
    server_name demo.example.com;

    location /api/ {
        proxy_pass http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    location / {
        root /var/www/frontend;
        try_files $uri /index.html;
    }
}
```

🎯 **过关小练习**：说出“反向代理”（帮服务器接客）和“正向代理”（帮用户出门）的区别。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
**正向代理**站在**用户这边**，替客户端出门找目标服务器（服务器不知道真实用户是谁）；**反向代理（如 Nginx）**站在**服务器这边**，替后端接待所有用户请求（用户不知道背后有几台 Java 服务器）。
</details>

---

### 第 82 课：⭐ 选修加分：CI/CD 自动部署与线上监控三件套

**人话讲解：**
1. **CI/CD（自动流水线，GitHub Actions / Jenkins）**：
   以前每次改完代码都要手动打包 → 传服务器 → 重启，又累又容易忘步骤。CI/CD 就是：**只要你 `git push` 上去，机器自动帮你跑单元测试 → 打 JAR 包 → 推 Docker 镜像 → 滚动更新上线**！
2. **可观测性监控三件套（中大型公司常用）：**
   - **指标监控（Prometheus + Grafana）**：大屏画折线图，实时盯 CPU、内存、每秒请求数、接口平均耗时，异常自动发钉钉/飞书告警。
   - **日志集中搜索（ELK / Loki）**：10 台服务器不可能一台台 `ssh` 上去查日志，全汇总到一个网页搜索框里查。
   - **分布式链路追踪（SkyWalking）**：一个请求跨了 5 个微服务变慢了，一眼画出时间花在了哪一个服务、哪一条 MySQL SQL 上。

🎯 **过关小练习**：想象一个接口突然变慢到 5 秒，监控三件套里哪一个最适合一眼揪出“是订单服务还是 MySQL 慢了”？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
最适合用 **SkyWalking（分布式链路追踪）**！它能直接画出一条请求的调用瀑布图，一眼标出 5 秒里是“订单服务代码耗时 0.1s、MySQL 查库耗时 4.8s”！
</details>

---

### 第 83 课：⭐ 选修加分：微服务全景入门（Spring Cloud Alibaba）

**人话讲解：**
小卖部（单体项目）只有一个大程序，人多了改个小地方全店都要重启。做成大型超市后，按业务拆成 **用户服务、商品服务、订单服务、支付服务**，各自独立开发和扩容——这就是 **微服务**。

**国内主流 Spring Cloud Alibaba 4 大核心角色：**
- **Nacos**：**通讯录 + 公告栏**（服务注册发现 + 集中改配置不用重启）。**Boot 4 对照坑**：Spring Cloud Alibaba `2025.1.x` + Nacos `3.x` **彻底移除了 `bootstrap.yml`**，必须改在 `application.yml` 中写 `spring.config.import: optional:nacos:app.yml`（且注意 Nacos 3.x 认证凭证配置）。
- **Gateway**：**统一大门卫**（所有请求先过它，统一鉴权、路由转发、限流）。
- **OpenFeign**：**内部电话**（订单服务调用商品服务就像调本地 Java 接口一样简单）。
- **Sentinel**：**熔断限流保险丝**（商品服务快炸了立刻限流或返回兜底提示，防止拖垮整个网站）。

> ⚠️ **避坑提醒**：**中小公司/个人项目别盲目上微服务！** 运维成本翻倍、分布式事务超难搞。先用清晰的模块化单体项目把基础练扎实，理解微服务是为了大厂面试和中后期演进！

🎯 **过关小练习**：画出用户下单请求经过 `Gateway → 订单服务 → (OpenFeign) → 商品服务`，并标出 `Nacos` 站在哪里指路。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
正确链路：用户 → **`Gateway`**（找 **`Nacos`** 问订单服务在哪，转发过去）→ **`订单服务`** → **`OpenFeign`**（再问 **`Nacos`** 问商品服务在哪）→ **`商品服务`**！
</details>

---

### 第 84 课：团队开发流程与读懂“祖传老代码”实战

**真实公司一个需求是怎么跑完的？（进公司第一周不发懵）：**
```text
需求评审（产品讲要做啥） → 技术方案 & 排期（拆表/定接口） → 建分支开发 + 自测
  → 代码评审（PR / Code Review） → 提测（测试同学找 Bug） → 灰度上线 → 观察监控 + 准备好回滚方案
```

**怎么快速读懂公司几万行的“祖传老项目”？（别从第一行硬读！）**
1. 先把项目在本地跑起来，**找一个你最熟的接口 URL 全局搜**找到入口 `Controller`。
2. **打断点（F7/F8）跑一遍请求**，把走过的类和方法画在草稿纸上。
3. 看 `pom.xml` 和 `application.yml`，摸清用了哪些中间件（MySQL/Redis/MQ/MP）。
4. **先改小 Bug 再动大模块**，绝不要一进组就吐槽“这代码写得真烂我全重构”——先搞懂它当年为什么这么写！

🎯 **过关小练习**：说出“灰度发布”为什么比“一下全量切 100% 用户到新版”更安全。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
因为一旦新版藏着线上 Bug，**灰度发布**只放 5%～10% 的流量（或内部员工账号）进新版，观察告警正常再逐步放大到 100%；万一出事只需瞬间切回老版，把影响面压到最小！
</details>

---

### 第 85 课：理性使用 AI 当你的编程副驾（避免沦为“无脑复制机”）

**正确姿势：**
- ✅ 让 AI 帮你写样板 DTO/Entity、生成测试数据、翻译英文报错、写 JUnit 单元测试、提供多种 SQL 方案对比。
- ✅ 自己用**第 1～84 课的真本事**做 **代码安检（Code Review）**！

**必须亲眼替 AI 把关的 5 个高危坑：**
1. AI 有时会顺手写出 **`${}`** 字符串拼接，直接引入 SQL 注入漏洞！
2. AI 写的循环里可能会偷偷调 Mapper 查询，制造 **`N+1` 查库灾难**！
3. AI 可能忘了给 `UPDATE`/`DELETE` 加 `user_id` 校验（水平越权漏洞）！
4. AI 写 `PageHelper` 时可能忘了中间插了一句查库导致分页失效！
5. AI 偶尔会“一本正经胡说八道”编造不存在的依赖版本或方法名——**跑通 + 看懂 + 测试过** 才是你的代码！

🎯 **过关小练习**：把一段 AI 生成的 MyBatis XML 检查清单抄到你的笔记里（看 `#{}`、空集合、索引类型匹配、越权条件、`resultMap` 主键别名）。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
自查清单 5 项：① 参数是否全用 `#{}`（严防 `${}` 注入）；② `<foreach>` 前是否判空；③ 条件列类型和 Java 类型是否一致（防隐式转换）；④ 更新/删除是否带 `user_id`（防越权）；⑤ 联查有没有主键别名冲突或循环查库（`N+1`）。
</details>

---

## 第 9 阶段：算法地基与面试笔试准备

> 不用去刷成千上万道竞赛题！找普通初级/中级 Java 后端，把下面这 **4 课 + 80 道高频题** 练熟就足够应付绝大多数面试手撕题。

### 第 86 课：看懂程序快慢：时间与空间复杂度（人话版）

**人话讲解：**
同一道题，数据量从 10 变成 100 万，好算法 0.01 秒出结果，差算法跑 10 分钟。我们用**大 O 表示法**衡量增长速度（从快到慢）：

- **`O(1)`**（最快）：一步直达，比如 `array[5]` 或 `hashMap.get(key)`。
- **`O(log n)`**（极快）：每次砍掉一半，比如查字典（二分查找）、MySQL B+ 树。
- **`O(n)`**（很快）：从头到尾扫一遍，比如单层 `for` 循环。
- **`O(n log n)`**（不错）：主流好排序（快排/归并）。
- **`O(n^2)`**（慢，小心超时！）：两层嵌套 `for` 循环（10 万条数据就要算 100 亿次！）。

**空间复杂度**：额外多用了多少内存（如建了一个同样大的 `HashMap` 就是 `O(n)`）。

🎯 **过关小练习**：分析 `for (i = 0..n) { for (j = 0..n) ... }` 和用 `HashMap` 把它优化成单层循环后，时间复杂度分别变成了什么？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
双层 `for` 循环是 **`O(n^2)`**（时间）；用 `HashMap` 优化成单层循环后，时间降为 **`O(n)`**，但因为多用了一个哈希表存元素，空间复杂度变为 **`O(n)`**（典型的“用空间换时间”）。
</details>

---

### 第 87 课：高频数据结构一锅端

- **数组**：连续排排坐的座位，按编号查 `O(1)`，往中间插人要全往后挪 `O(n)`。
- **链表**：手拉手的小朋友，插删很方便 `O(1)`（知道前一个节点时），但找第 50 人必须从第 1 人往后数 `O(n)`。
- **栈（Stack）**：像叠盘子，**后进先出（LIFO）**——适合括号匹配、函数调用栈、撤回 Ctrl+Z。
- **队列（Queue）**：像排队买饭，**先进先出（FIFO）**——适合 BFS 层序遍历、任务排队。
- **哈希表（HashMap）**：拿空间换时间，找东西平均 `O(1)`（两数之和神器！）。
- **二叉树**：每个节点最多分左右两个叉；**二叉搜索树**左小右大，**前/中/后序遍历**和**层序遍历**面试常考。

🎯 **过关小练习**：LeetCode 经典第 1 题《两数之和》——不用双层循环，怎么用 `HashMap` 一次扫描解决？

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
思路：遍历数组时算 `need = target - nums[i]`，先去 `HashMap` 查 `need` 在不在；在就直接返回两个下标，不在就把 `(nums[i], i)` 放进 Map。完整 Java 代码见**第 89 课参考模板 1**！
</details>

---

### 第 88 课：最管用的 5 个解题套路

1. **双指针**：一左一右或一快一慢两个指针（判断回文、反转链表、链表有没有环、去重）。
2. **滑动窗口**：一个会伸缩的框框在字符串/数组上滑（“无重复字符的最长子串”）。
3. **二分查找**：前提是**有序数组**！每次拿中间比大小，直接扔掉一半（死记 `left <= right` 和 `mid = left + (right - left) / 2` 防溢出）。
4. **递归**：自己调自己，必须先写清**停下来的终止条件**（二叉树高度、翻转二叉树）。
5. **动态规划入门（DP）**：大问题拆成记着小答案的小问题（如“爬楼梯”：到第 `n` 阶 = 到 `n-1` 的走法 + 到 `n-2` 的走法）。

🎯 **过关小练习**：用双指针（`left=0, right=n-1`）在原地反转一个字符数组。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
参考写法：`int l = 0, r = s.length - 1; while (l < r) { char t = s[l]; s[l] = s[r]; s[r] = t; l++; r--; }`（原地操作，空间 `O(1)`）。
</details>

---

### 第 89 课：精选 80 道面试高频题刷题计划（分 4 周搞定）

- **第 1 周（数组 + 字符串 + 哈希表，20 题）**：两数之和、有效的字母异位词、移动零、最长公共前缀、反转字符串、三数之和、无重复字符的最长子串等。
- **第 2 周（链表 + 栈 + 队列，20 题）**：反转链表、合并两个有序链表、环形链表、相交链表、有效的括号、用栈实现队列、最小栈等。
- **第 3 周（二叉树 + 二分 + 回溯入门，20 题）**：前中后序遍历、最大深度、翻转二叉树、对称二叉树、层序遍历、二分查找、搜索插入位置、全排列等。
- **第 4 周（动态规划 + 经典高频设计题，20 题）**：爬楼梯、买卖股票最佳时机、最大子数组和、打家劫舍、零钱兑换、**LRU 缓存（哈希表 + 双向链表，后端面试超爱考！）**。

> 💡 **刷题秘籍**：想 15 分钟没思路立刻看优质题解，**看懂后关掉答案隔天自己重新默写一遍**，别死磕浪费一下午！

**5 道面试超高频手撕题 Java 参考代码模板（背懂思路+默写一遍！）：**

```java
// 1. 两数之和（HashMap 一次遍历，O(n)）
public int[] twoSum(int[] nums, int target) {
    Map<Integer, Integer> map = new HashMap<>();
    for (int i = 0; i < nums.length; i++) {
        int need = target - nums[i];
        if (map.containsKey(need)) return new int[]{map.get(need), i};
        map.put(nums[i], i);
    }
    return new int[0];
}

// 2. 反转链表（双指针 prev / curr，O(n) 时间 O(1) 空间）
public ListNode reverseList(ListNode head) {
    ListNode prev = null, curr = head;
    while (curr != null) {
        ListNode next = curr.next;
        curr.next = prev;
        prev = curr;
        curr = next;
    }
    return prev;
}

// 3. 有效的括号（栈 LIFO）
public boolean isValid(String s) {
    Deque<Character> st = new ArrayDeque<>();
    for (char c : s.toCharArray()) {
        if (c == '(') st.push(')');
        else if (c == '[') st.push(']');
        else if (c == '{') st.push('}');
        else if (st.isEmpty() || st.pop() != c) return false;
    }
    return st.isEmpty();
}

// 4. 标准二分查找（闭区间 [left, right]）
public int search(int[] nums, int target) {
    int l = 0, r = nums.length - 1;
    while (l <= r) {
        int mid = l + (r - l) / 2;
        if (nums[mid] == target) return mid;
        else if (nums[mid] < target) l = mid + 1;
        else r = mid - 1;
    }
    return -1;
}

// 5. LRU 缓存（后端高频！直接借用 LinkedHashMap 开启访问顺序）
class LRUCache extends LinkedHashMap<Integer, Integer> {
    private final int cap;
    LRUCache(int cap) { super(cap, 0.75f, true); this.cap = cap; }
    public int get(int key) { return super.getOrDefault(key, -1); }
    public void put(int key, int val) { super.put(key, val); }
    @Override protected boolean removeEldestEntry(Map.Entry<Integer, Integer> e) {
        return size() > cap;
    }
}
```
> 面试补充：如果面试官要求“**不准用 `LinkedHashMap`** 手写 LRU”，就用 `HashMap + 双向链表（带伪头/伪尾节点）` 实现——把 `get`/`put` 移动到链表头、超出容量删链表尾！


🎯 **过关小练习**：对照上面 5 道模板，尝试关掉提示用自己的手独立默写出 `twoSum`、`reverseList`、`isValid`、`search` 和 `LRUCache`。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
对照 **5 大模板** 检查自己是否都能不看答案独立默写：① `twoSum`（`HashMap`）、② `reverseList`（三指针）、③ `isValid`（`Deque` 栈）、④ `search`（`l + (r-l)/2` 防溢出）、⑤ `LRUCache`（`LinkedHashMap` 或 `HashMap + 双向链表`）。
</details>

---

## 第 10 阶段：从零到上线求职级实战项目

> 把前 82 课全部串成一个**能公开点开、能演示、能写进简历深挖**的真实作品！

### 第 90 课：项目选型、“去模板化”改造与数据库建模

**推荐题材**：**「在线课程预约与轻量商城平台」**（比烂大街的原样抄外卖/点评更易做出自己特色！见文末附录 E 改造灵感）。

**核心 7 张表规划（全小写 + 下划线 + 统一带 `created_at` / `updated_at` / `deleted`）：**
- RBAC 权限：`sys_user`、`sys_role`、`sys_menu`、`sys_user_role`、`sys_role_menu`
- 业务核心：`course`（课程/商品表，带库存 `stock`、乐观锁 `version`、封面 URL）、`user_order`（订单表，带唯一 `order_no`、金额 `DECIMAL`、状态 `TINYINT`）。

🎯 **过关小练习**：画出这 7 张表的关系，确认哪些列必须加索引（如 `order_no` 唯一索引、`user_id + created_at` 联合索引）。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
必备索引：`sys_user(username)` 唯一、`course(title)`、`course(deleted, created_at)`、`user_order(order_no)` 唯一、`user_order(student_id, created_at)` 联合索引（覆盖“查我的订单按时间倒序”高频查询！）。
</details>

---

### 第 91 课：搭建工程骨架与 RBAC 登录权限

完成清单：
- Spring Boot 4.2（或存量 Boot 3）+ MyBatis-Plus `3.5.19` + MyBatis XML + MySQL 8.4/9.7 + Redis 8 + Knife4j / OpenAPI 3 接口文档。
- 密码 **`BCrypt`** 加密注册登录，JWT + Redis 存登录态（支持主动登出/踢人下线）。
- 拦截器校验 Token + RBAC 菜单按钮权限注解（管理员才能新增课程和导出订单，普通用户只能看自己的订单！）。
- 统一 `Result<T>`、参数校验 `@Valid`、全局异常捕获 `@RestControllerAdvice`、`CORS` 跨域配置。

🎯 **过关小练习**：用普通用户账号尝试调管理员的“删除课程”接口，确认返回 `403`；未登录调用确认返回 `401`。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
验收点：无 Token 调 `/api/admin/courses` 返回 **`401`**；登录普通用户 Token 调删除课程返回 **`403`**；登录管理员 Token 正常返回 **`200`**！
</details>

---

### 第 92 课：核心业务全打通（MP + MyBatis XML + 中间件）

完成清单：
- 课程列表多条件动态搜索 + 分页（**MyBatis XML 动态 SQL**）+ 热点课程详情进 **Redis 缓存**（带防穿透空值缓存与随机过期时间防雪崩）。
- 订单与课程详情 **一对多 / 关联查询** + 防止水平越权（强制带 `user_id`）。
- 课程封面图片上传到 **RustFS（S3 兼容，Docker 启动）** 或阿里云 OSS，数据库只存 URL。
- 管理后台用 **`Apache Fesod`**（原 `EasyExcel` / `FastExcel`）流式导出 1 万条订单报表（测内存不炸！）。
- 顺手体验第 76 课 ⭐ AI 加分项：加一个“根据课程标题自动生成宣传文案”或“售后问答”接口！

🎯 **过关小练习**：在 DBeaver 里改一条课程价格后，验证删缓存流程是否让网页立刻看到新价格。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
流程：后台更新课程价格 → 提交 MySQL 事务 → **删除 Redis 里的 `course:{id}` key** → 下次用户请求未命中缓存，自动从 MySQL 读到新价格并重新写入 Redis（带随机 TTL）。
</details>

---

### 第 93 课：高并发亮点与质量测试（简历含金量最高的一课！）

完成清单：
1. **防超卖**：下单扣库存使用 **条件乐观更新 SQL**：
```sql
UPDATE course SET stock = stock - 1, version = version + 1
WHERE id = #{id} AND stock >= 1 AND version = #{version};
```
   （受影响行数为 `0` 就提示“手慢了，已售罄”！用 Apifox/JMeter 模拟 100 人同时抢 10 份名额验证绝不卖超！）
2. **防重复下单（幂等性）**：提交前先领防重 Token + 订单号 `UNIQUE` 唯一索引兜底。
3. **15 分钟未付款自动关单**：发延迟消息到 **RabbitMQ / RocketMQ**，到期未付自动改状态并回补库存。
4. **单元测试（JUnit 6 / 5 + Mockito）**：Spring Boot 4 默认集成 **JUnit 6**（统一 `6.x` 版本号、最低 Java 17，引入 JSpecify 空安全；`@Test`/`@BeforeEach` 等注解用法与 JUnit 5 完全兼容！），不启动数据库也能秒测 `Service` 层分支！

🎯 **过关小练习**：给 `OrderService.createOrder` 写 2 个单测：① 库存充足下单成功；② 库存不足抛业务异常不生成订单。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
测试要点：Mockito 里分别模拟 `courseMapper.decreaseStock(...)` 返回 `1`（断言生成了订单且调用了 `orderMapper.insert`）和返回 `0`（断言抛出“库存不足”业务异常且 `verify(orderMapper, never()).insert(...)`）。
</details>

---

### 第 94 课：打包上线云服务器（Docker + Nginx + HTTPS）

完成清单：
1. 把项目用 `mvn clean package -DskipTests` 打成 `.jar` 包。
2. 在云服务器用 `docker compose` 一键起 `mysql:8.4`、`redis:8`、`rabbitmq:4-management`、`rustfs` 和你的 `java` 服务（敏感密码全部通过 `.env` 环境变量传入！）。
3. 配上 **Nginx** 反向代理、前后端同域与免费 HTTPS 证书。
4. **终极验收**：亲手在 Linux MySQL 上跑通每一条功能——**彻底检验表名大小写、UTF-8 编码和生产日志滚动**！

🎯 **过关小练习**：用手机流量（非家里 Wi-Fi）打开你的 `https://你的域名` 成功登录并下 1 单！

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
验收点：用手机 4G/5G 流量打开你的网站能正常登录并下单；检查 `docker ps` 所有容器健康运行、`SHOW TABLES` 表名全小写、中文展示无乱码。
</details>

---

## 第 11 阶段：求职冲刺与面试通关

> 把会的知识变成面试官眼里的“稳妥人选”。

### 第 95 课：MyBatis 面试高频 20 题深度参考答案（三段式答法）

> 回答公式：**先一句结论 → 再讲原理 → 最后举一个自己做过/踩过的例子！**

1. **MyBatis 是什么？为什么叫半自动 ORM？** → SQL 自己写（灵活可控好调优），其余 JDBC 脏活（连接、塞参、映射结果、关资源）全自动；全自动如 Hibernate/JPA 会自动生成 SQL，复杂场景不好控。
2. **`#{}` 和 `${}` 的区别？** → `#{}` 是预编译 `?` 占位符，防 SQL 注入；`${}` 是纯字符串拼接，高危，只用于动态表名/列名/排序方向且必须白名单校验。
3. **Mapper 只有接口没有实现类，为什么能执行？** → 启动时解析 XML 到 `Configuration` 的 `MappedStatement`，`getMapper()` 时通过 `MapperProxyFactory` 用 **JDK 动态代理** 生成 `MapperProxy`，调用时转交 `MapperMethod` 去执行 `SqlSession`。
4. **Mapper 接口支持方法重载吗？为什么？** → 不支持！因为内部以 `接口全类名 + 方法名` 作为唯一 key 找 SQL 语句，同名会冲突报错。
5. **一级缓存和二级缓存的区别？** → 一级是 `SqlSession` 级默认开（增删改或不同会话就失效）；二级是 `namespace` 级默认关（跨会话共享、需序列化、commit 后生效）。实战因多机不一致和跨表关联脏读，大多关二级缓存改用 Redis。
6. **整合 Spring 后，一级缓存还生效吗？** → 不加 `@Transactional` 时每次查询开关不同 `SqlSession`，不生效；加了事务在同一事务方法内才共享同一 `SqlSession` 生效。
7. **`SqlSession` 线程安全吗？为什么 Spring 里注入单例 Mapper 却没事？** → 原始 `DefaultSqlSession` 非线程安全；Spring 注入了 `SqlSessionTemplate` 代理，按当前线程从 `ThreadLocal` 获取各自独立的 `SqlSession`。
8. **`resultType` 和 `resultMap` 区别？** → 前者靠同名或驼峰自动映射，后者手动配置列名与字段映射，还能处理多表关联（`association`/`collection`）和 `typeHandler`。
9. **多个参数不加 `@Param` 会怎样？** → 找不到参数名报 `BindingException`，底层 `ParamNameResolver` 只认 `arg0/arg1` 或 `param1/param2`。
10. **动态 SQL 常用哪些标签？** → `if`、`where`、`set`、`trim`、`choose/when/otherwise`、`foreach`、`sql/include`、`bind`。注意空集合传 `foreach` 会报错、整数别写 `!= ''`。
11. **`RowBounds`、`LIMIT`、`PageHelper` 区别？** → `RowBounds` 是逻辑内存分页（大数据量 OOM 坑）；`LIMIT` 和 `PageHelper` 是物理分页，`PageHelper` 借拦截器和 `ThreadLocal` 自动拼分页 SQL，注意紧跟查询防污染。
12. **什么是 `N+1` 问题？怎么解决？** → 分步查列表后再循环逐条查明细（1 + N 次 SQL 拖垮库）。解法：一次 `JOIN` 或“两次 `IN` 查询 + 内存 `Map` 组装”。
13. **插件机制拦截哪四大对象？原理？** → `Executor`、`StatementHandler`、`ParameterHandler`、`ResultSetHandler`；原理是动态代理 + 责任链逐层包裹。
14. **批量插入 10 万条数据怎么最快？** → 避免循环单条；用分批 `<foreach>`（每批 500～1000 条）或 `ExecutorType.BATCH` + `rewriteBatchedStatements=true`。
15. **MyBatis 3 种 Executor？** → `Simple`（每次建新 Statement）、`Reuse`（复用预编译 Statement）、`Batch`（批处理）。
16. **怎么拿到新增记录的自增主键？** → `useGeneratedKeys="true" keyProperty="id"`，非自增库用 `<selectKey>`。
17. **XML 里 `<`、`&` 报错怎么处理？** → 用 `&lt;`、`&amp;` 转义或包在 `<![CDATA[ ... ]]>` 里（注意动态标签别包进 CDATA）。
18. **用到了哪些设计模式？** → 建造者、工厂、动态代理、责任链、模板方法、装饰器。
19. **MyBatis 和 MyBatis-Plus 怎么选？** → 单表简单 CRUD 用 MP 提效，复杂多表、统计、性能调优写回 XML。
20. **MyBatis 线上遇到过哪些性能/安全坑？** → 参数类型不一致导致隐式转换索引失效、`${}` 注入风险、深分页、`foreach` 空列表、一对多 `JOIN` 直接 `LIMIT` 导致条数不对、忘了 `user_id` 越权。


🎯 **过关小练习**：完成本课自检并核对下面的验收要点。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
自测方法：合上答案，随便挑 5 题对着手机录音讲一遍，确保每题都能按**“先一句人话结论 → 再讲核心原理 → 最后举一个自己踩过/做过的例子”**在 60～90 秒内讲清楚！
</details>

---

### 第 96 课：Java + MySQL + Spring + Redis 高频面试总串讲

面试常问的“连环追问主干”，建议你用**大白话录音自测讲一遍**：
- **Java**：`HashMap` 原理与扩容 / `ConcurrentHashMap` / `equals & hashCode` / `ThreadLocal` 内存泄漏 / 线程池 7 参数 / `volatile` vs `synchronized` vs CAS / JVM 堆与 GC Roots。
- **MySQL**：B+ 树原因 / 聚簇索引与回表、覆盖索引 / `EXPLAIN` 与索引失效 / RR vs RC、MVCC / `redo` vs `undo` vs `binlog` / 主从延迟。
- **Spring**：IoC / AOP 与动态代理 / Bean 生命周期 / 循环依赖 / `@Transactional` 失效 6 场景 / Spring Boot 自动装配。
- **Redis & MQ**：5 数据结构 / 缓存一致性 / 穿透击穿雪崩 / 分布式锁看门狗 / MQ 不丢、幂等、延迟关单。
- **线上场景**：CPU 100% 排查 / OOM 排查 / 接口防重提交 / 防超卖 / 如何处理 10 万条 Excel 导出。


🎯 **过关小练习**：完成本课自检并核对下面的验收要点。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
重点检查自己有没有把 **6 个核心主干**串起来（如 `HashMap` → `equals/hashCode` → `ConcurrentHashMap`；`B+ 树` → `EXPLAIN` → `MVCC` → `三大日志`；`AOP` → `@Transactional 6 大坑`）。
</details>

---

### 第 97 课：简历撰写与 GitHub 作品打磨

**好简历 vs 差简历（一眼看出差距）：**
- ❌ 差简历：“使用 Spring Boot + MyBatis 开发了商品和订单的增删改查功能。”（所有培训班都这么写，直接刷掉！）
- ✅ 好简历：“负责课程预约与订单模块：针对高并发抢名额超卖问题，采用 **乐观锁条件更新 + 唯一索引幂等**，压测 100 并发下零超卖；将热点课程详情接入 Redis（随机 TTL + 空值缓存），接口平均响应耗时从 180ms 降至 18ms；排查出手机号参数 `Long` 传入 `VARCHAR` 列导致的隐式类型转换索引失效问题，使查询耗时从 2.4s 降至 5ms。”

> ⚠️ **诚实原则**：写进简历里的**每一句话都要能在真实代码里找到、并且能经得起面试官连问 3 层！** 绝不虚构没做过的亿级流量。


🎯 **过关小练习**：完成本课自检并核对下面的验收要点。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
自查标准：删掉所有“熟悉增删改查”废话，保留 **2～3 条带真实方案和量化结果** 的亮点，并确保每条被面试官追问 3 层（怎么发现的？为什么选这个方案？有没有副作用？）都答得上来！
</details>

---

### 第 98 课：全真模拟技术面试流程与手撕 SQL 演练

一场典型的 45 分钟初级/中级后端面试节奏：
1. **1 分钟自我介绍**（学过/做过什么 + 最拿得出手的项目亮点 + 为什么适合该岗位）。
2. **项目深挖（15 分钟）**：架构图、为什么用这个方案、遇到最难的 Bug 怎么排的。
3. **八股连环问（15 分钟）**：Java → MySQL → MyBatis → Spring → Redis。
4. **手写 SQL / 算法（10 分钟）**：常见如“查每个部门工资最高的人”“分组统计订单超过 3 笔的用户”“反转链表/两数之和”。
5. **反问环节（5 分钟）**：好问题如“团队目前的技术栈和代码规范？”“入职前 3 个月期待新人达成什么目标？”


🎯 **过关小练习**：完成本课自检并核对下面的验收要点。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
参考常见手写 SQL“每个部门工资最高的人”：`SELECT dept_id, name, salary FROM (SELECT *, DENSE_RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rk FROM emp) t WHERE rk = 1;`（详见第 24 课！）。
</details>

---

### 第 99 课：HR 行为面高频 8 题 & 零成本项目演示方案

**1. 别在最后一关挂掉！HR 行为面高频 8 题思路：**
- **为什么转行 / 从上家离职？** → 积极向前（“对后端工程化更感兴趣，已完成完整项目验证”），**绝不吐槽前公司和领导**！
- **你遇到过最难的问题怎么解决的？** → 用 **STAR 法则**：背景（Situation）→ 任务（Task）→ 你做的动作（Action：查日志/EXPLAIN/压测）→ 量化结果（Result：耗时从 2.4s 降到 5ms）。
- **平时怎么学习新技术？** → 讲具体习惯（看官方文档 + 写最小验证 Demo + 沉淀笔记 + 用 AI 对比方案但自己审查）。
- **能接受加班吗？** → 理性表态（“项目上线关键期全力配合，平时更注重效率减少低效加班”）。
- **你的缺点是什么？** → 说一个真实但可控、且已经在改进的点（如“早期爱埋头写代码不爱提前对齐需求，现在会在动手前先画表和接口草图跟大家核对”）。
- **期望薪资？** → 先调研同城市同岗位区间，报一个合理范围，强调看重成长和平台。
- **还有其他 Offer / 在面哪几家？** → 诚实说有在推进流程，表达对本公司的明确兴趣。
- **你有什么想问我的？** → 问团队培养机制、业务成长空间、入职前 3 个月衡量标准。

**2. 没钱买云服务器怎么展示项目？（零成本 / 超低成本方案！）**
- **方案 A（0 元最稳）**：在 GitHub `README.md` 里放 **2 分钟高清演示 GIF/视频链接 + 系统架构图 + 关键压测截图 + 完整 `docker-compose.yml` 一键启动命令**——面试官其实最爱看这个，秒懂你真做过！
- **方案 B（学生/新用户低成本）**：各大云厂商常有新用户/学生优惠机，用来部署展示项目；**域名绑定国内大陆节点通常需要 ICP 备案**（一般耗时 1～2 周），短期面试来不及备案时，可先用 **IP + 端口或合规内网穿透/云托管免费测试域名** 演示（记得关闭调试接口、改掉弱密码！）。

🎯 **过关小练习**：用 STAR 法则写一段 120 字的“排查 MyBatis 隐式类型转换导致慢查询”故事，背熟用来回答“最难的 Bug”。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
示例：“(S) 联调时发现按手机号查学生接口偶尔慢到 2.4 秒；(T) 需排查并降到 50ms 内；(A) 打印 MyBatis 日志后用 `EXPLAIN` 发现 `type=ALL`，定位到 Java 传 `Long` 而表列是 `VARCHAR` 触发隐式转换导致索引失效，把实体/参数统一改为 `String` 并核查同类接口；(R) 复测命中 `ref` 索引，耗时降至 5ms。”
</details>

---

### 第 100 课：投递策略、谈薪与入职第一周指南

- **投递前先别等“100% 完美”**：学完主线 + 做出 1 个上线项目就能开投！用真实面试反推自己哪块弱，越面越强。
- **看 JD（招聘要求）**：只要匹配 **60%～70%** 就大胆投，没有新人满足 100%。
- **入职第一周 5 件稳赢动作**：① 配好内网开发环境并把项目跑起来；② 问清代码分支规范（绝不直接推 `main`）；③ 看懂 3 个核心业务接口的链路；④ 改第 1 个小 Bug 主动提 PR 请老同事 Review；⑤ 遇到卡超过 30 分钟的问题，**带着“报错截图 + 我已经试过的 2 个办法”去请教**，所有人都会喜欢你！


🎯 **过关小练习**：完成本课自检并核对下面的验收要点。

<details class="quiz-answer"><summary>点击查看参考答案 / 验收点</summary>
实操打卡：挑 3 家真实招聘 JD 对照自己：已会的打勾，出现频率高但还薄弱的写进这周 2 小时补课清单，边投递边查漏补缺，立刻行动！
</details>

---

## 附录 A：零基础高频“黑话”小词典（25 词随查）

| 名词 | 一句话人话 |
| :--- | :--- |
| **前端 / 后端** | 手机上看得见的页面 / 远方机房里算账读写数据库的程序 |
| **API / 接口** | 前后端约定好的“点菜窗口地址”（如 `/api/students/1`） |
| **JSON** | 前后端通用的轻量文字数据格式（`{"name":"张三"}`） |
| **SQL** | 跟数据库沟通的标准口令语言 |
| **Entity / POJO** | 只用来装一行数据库记录的普通 Java 类（如 `Student`） |
| **ORM / 半自动** | 把表里一行自动变成 Java 对象；MyBatis 让你自己写 SQL 所以叫半自动 |
| **DAO / Mapper** | 专门负责跑腿访问数据库的那一层代码 |
| **JDBC** | Java 自带的底层连库工具，用起来繁琐，MyBatis 底层靠它干活 |
| **JDK / JVM** | 开发 Java 的工具箱 / 让 Java 跨平台运行的虚拟机 |
| **IDE / IDEA** | 专门写代码的超级软件（提示、报错、一键运行、调试） |
| **Maven / `pom.xml`** | 自动下载工具包的管家 / 写着工具清单的文件 |
| **XML** | 一种用 `<标签>` 组织内容的配置文件格式 |
| **Bug / Debug** | 程序里的毛病 / 一步步打断点找毛病 |
| **OOM** | `OutOfMemoryError`，程序把内存撑爆崩溃了 |
| **QPS / 并发** | 每秒钟能处理多少个请求 / 同一瞬间有多少人同时来访 |
| **事务** | 把几步操作捆成一个整体，要么全成功、要么全退回 |
| **索引** | 数据库的“拼音目录”，查数据不用从头翻整本书 |
| **缓存** | 把常查结果放进更快的记忆纸上，下次不用再查库 |
| **幂等** | 同一件事做 1 次和不小心重复做 5 次，结果完全一样（防重复扣钱） |
| **RBAC** | 用户-角色-权限模型，控制不同岗位的人能看什么菜单/点什么按钮 |
| **CORS 跨域** | 浏览器出于安全拦截了不同端口/域名之间的接口请求 |
| **Cookie/Session/JWT** | 网站用来记住“你是不是已经登录的张三”的三种凭据 |
| **Git** | 给代码做存档后悔药、支持多人一起协作的工具 |
| **Docker** | 把程序和环境打包成一个标准化“搬家集装箱” |
| **Nginx** | 挡在 Java 后台最前面的门卫（转发请求、负载均衡、HTTPS） |

---

## 附录 B：Windows / Mac / Linux 三端全对照速查表

| 对比项 | 🪟 Windows | 🍎 Mac（macOS） | 🐧 Linux（Ubuntu/Debian/Rocky） | 避坑提醒 |
| :--- | :--- | :--- | :--- | :--- |
| **芯片版本** | 常见 x64（Intel/AMD） | **区分 M1~M4（arm64）与 Intel（x64）** | `uname -m` 查 `x86_64` / `aarch64` | 下 JDK/IDEA/MySQL/Docker 必看清 |
| **命令行** | PowerShell / CMD | 终端 Terminal（`zsh`） | 终端（`bash` / `zsh`） | 服务器 Linux 和 Mac 命令几乎一致 |
| **列目录 / 清屏** | `dir` / `cls` | `ls -la` / `clear` | `ls -la` / `clear` | `cd`、`pwd`、`java -version` 三端通用 |
| **环境变量** | 图形界面配，`;` 隔开，`%VAR%` | `~/.zshrc`，`:` 隔开，`$VAR` | `~/.bashrc`，`:` 隔开，`$VAR` | 改完务必**重开窗口或 `source`** |
| **装软件方式** | `.exe` / `.msi` 安装包 | **Homebrew**（`brew install`） / `.dmg` | `apt` / `dnf` / `SDKMAN!` / 官方 tar 包 | 项目目录一律纯英文无空格 |
| **路径 / 编码 / 换行** | `\` / 旧工具易 GBK / `CRLF` | `/` / 默认 UTF-8 / `LF` | `/` / 默认 UTF-8 / `LF` | 代码与 XML 统一写 `/` 与 `UTF-8` |
| **IDEA 常用键** | `Ctrl`/`Alt`（生成 `Alt+Insert`，整理 `Ctrl+Alt+L`） | `Cmd ⌘`/`Option ⌥`（生成 `Cmd+N`，整理 `Cmd+Option+L`） | 同 Windows（`Ctrl`/`Alt`） | 搜文件三端都是连按两下 `Shift` |
| **Maven 配置** | `C:\Users\你\.m2\settings.xml` | `~/.m2/settings.xml` | `~/.m2/settings.xml` | 配阿里云镜像提速 |
| **MySQL 启停** | `services.msc` / `net start mysql84` | `brew services start mysql@8.4` | `sudo systemctl start mysql` / Docker | **Linux 默认表名严格区分大小写！** |
| **Redis 安装** | 推荐 Docker 或 WSL2 | `brew install redis` 或 Docker | `sudo apt install redis-server` / Docker | 统一可用 `redis:8` 容器 |
| **Docker 安装** | Docker Desktop（开 WSL2） | Docker Desktop（分 M/Intel） | 原生 **Docker Engine**（加 `docker` 组） | Linux 原生性能最好、最贴近线上 |
| **SSH 连服务器** | PowerShell `ssh` / FinalShell | 终端直接 `ssh` | 终端直接 `ssh` | 三端命令完全相同 |

---

## 附录 C：新手最常碰到的 50 个英文报错人话速查表

> 根本不用背英语字典！认熟这 50 个高频词，90% 的红色报错你都能自己读懂！

| # | 英文报错关键词 | 人话意思 | 第一排查方向 |
| :--- | :--- | :--- | :--- |
| 1 | `NullPointerException` (NPE) | 空指针：对着 `null` 调方法了 | 看报错行号是哪个变量没赋值/查无此人 |
| 2 | `ClassNotFoundException` | 找不到某个类 | 依赖没引全 / 包名拼错 |
| 3 | `NoClassDefFoundError` | 编译时有，运行时不见了 | Maven 依赖冲突或没打包进去 |
| 4 | `NoSuchMethodError` | 找不到这个方法 | 两个 JAR 包版本打架了 |
| 5 | `ArrayIndexOutOfBoundsException` | 数组下标越界 | 循环把 `<` 写成了 `<=` |
| 6 | `NumberFormatException` | 字符串转数字失败 | `"abc"` 或 `""` 不能转成整数 |
| 7 | `ClassCastException` | 类型强转失败 | 苹果不能强转成香蕉 |
| 8 | `StackOverflowError` | 栈溢出 | 递归忘了写停下来的条件！ |
| 9 | `OutOfMemoryError` (OOM) | 内存爆了 | 查了全表/大 Excel/静态集合只塞不清 |
| 10 | `ConcurrentModificationException` | 边遍历集合边删除 | 改用 `Iterator.remove()` 或 `removeIf` |
| 11 | `ArithmeticException: / by zero` | 除以 0 了 | 算比例前判断分母是不是 0 |
| 12 | `FileNotFoundException` | 找不到文件 | 路径拼错、中文路径、文件不在 `resources` |
| 13 | `IOException` | 读写文件/网络断了 | 查权限、磁盘满没满、网络通不通 |
| 14 | `BindException: Address already in use` | **端口被占用了！** | 停掉上次没关的 Java 程序或换端口 |
| 15 | `Connection refused` | 连不上目标服务 | **MySQL/Redis 没启动！**或 IP 端口错 |
| 16 | `SocketTimeoutException` / `Read timed out` | 对方太慢等超时了 | 查慢 SQL、网络防火墙或对方挂了 |
| 17 | `Access denied for user 'root'` | 数据库账号或密码不对 | 核对 `application.yml` 密码 |
| 18 | `Unknown database 'xxx'` | 没有这个库名 | 先 `CREATE DATABASE` 或查拼写 |
| 19 | `Table 'db.xxx' doesn't exist` | 找不到这张表 | **查 Linux 表名大小写！**或 SQL 拼错 |
| 20 | `Unknown column 'xxx'` | 找不到这个列名 | 字段名拼错或忘了加表别名前缀 |
| 21 | `Duplicate entry ... for key` | 唯一键/主键重复了 | 手机号/订单号已存在，捕获后友好提示 |
| 22 | `Data too long for column` | 存的字太长塞不下 | 加大 `VARCHAR` 长度或做参数校验 |
| 23 | `Deadlock found` | 数据库死锁 | 统一多行加锁顺序并缩短事务时间 |
| 24 | `SQLSyntaxErrorException` | SQL 语法写错了 | 复制 `Preparing:` SQL 去 DBeaver 跑 |
| 25 | `Communications link failure` | MySQL 通讯失败 | 查服务、SSL/时区参数、防火墙 |
| 26 | `Invalid bound statement (not found)` | MyBatis 没找到对应 XML | 查 `namespace`、`id`、`mapper-locations`、`target/` |
| 27 | `BindingException: Parameter not found` | 找不到 SQL 参数名 | 多参数补 `@Param` |
| 28 | `TooManyResultsException` | 期望 1 条却查出多条 | 返回改 `List` 或 SQL 加 `LIMIT 1` |
| 29 | `Mapped Statements collection does not contain` | 漏注册 Mapper XML | 补 `<mapper>` 或 `@MapperScan` |
| 30 | `ResultMaps collection already contains` | ID 或 resultMap 重复 | 改重名/检查方法重载 |
| 31 | `NoSuchBeanDefinitionException` | Spring 找不到这个 Bean | 忘了加 `@Service`/`@Component` 或包没扫到 |
| 32 | `UnsatisfiedDependencyException` | Spring 自动注入失败 | 顺着报错**最底下的 `Caused by`** 查 |
| 33 | `BeanCurrentlyInCreationException` | Spring 出现循环依赖 | 拆解 A↔B 互相依赖 |
| 34 | `HttpRequestMethodNotSupportedException` | GET/POST 方法用反了 | 看接口注解与前端请求方式 |
| 35 | `MethodArgumentNotValidException` | `@Valid` 参数校验没过 | 返给前端具体哪个字段填错了 |
| 36 | `HttpMessageNotReadableException` | 前端 JSON 格式不对 | 查日期格式、逗号、是不是多传了字符串 |
| 37 | `401 Unauthorized` | 未登录 / Token 过期 | 重新登录并检查 `Authorization` 头 |
| 38 | `403 Forbidden` | 没权限访问 | 检查 RBAC 角色菜单绑定或 CORS |
| 39 | `404 Not Found` | 接口路径不存在 | 核对 Controller 类+方法路径、重启没 |
| 40 | `500 Internal Server Error` | 后端代码抛异常了 | 去 IDEA 控制台或 `tail -f` 看堆栈 |
| 41 | `CORS policy: No 'Access-Control-Allow-Origin'` | 浏览器跨域拦截 | 后端配 `CorsConfig` 或走 Nginx 同域 |
| 42 | `SyntaxError` / `cannot find symbol` | 拼写错误/漏分号/少导包 | IDEA 红线处按 `Alt+Enter`/`Option+Enter` |
| 43 | `incompatible types` | 赋值类型不匹配 | 核对左边要的 `Long` 还是 `String` |
| 44 | `Permission denied` | 系统权限不够 | 查 Linux 文件权限 `ls -la` 或私钥 |
| 45 | `No space left on device` | 磁盘满了！ | 清理大日志、旧 Docker 镜像 |
| 46 | `Command not found` | 没装这工具或 PATH 没配 | 安装并重开终端确认环境变量 |
| 47 | `Merge conflict` | Git 多人改同一行冲突 | 打开 IDEA 冲突对比手动保留 |
| 48 | `Connection reset by peer` | 对方突然掐断了连接 | 查服务端是否崩了或被网关踢了 |
| 49 | `Packet for query is too large` | 批量 SQL 太大超上限 | `<foreach>` 拆成每批 500 条以内 |
| 50 | `IllegalStateException` | 状态不对不允许该操作 | 如已关闭的 `SqlSession` 被再次使用 |

> **终极读报错口诀**：看到几百行红字别慌！**从上往下找第一个 `Caused by:`，再找第一个你自己包名（如 `com.demo`）开头的那一行**，真相 90% 就在那！

---

## 附录 D：真实学习时间规划与“何时可以开始投简历”

| 投入节奏 | 入门跑通 MyBatis（到第 5 阶段） | 做出完整项目（到第 10 阶段） | 冲刺面试拿 Offer |
| :--- | :--- | :--- | :--- |
| **全职脱产（每天 5～6 小时）** | 约 1.5～2 个月 | 约 4～5 个月 | 约 **5～7 个月** |
| **业余自学（每天 1.5～2 小时）** | 约 3.5～4 个月 | 约 8～10 个月 | 约 **10～14 个月** |

**别陷入“等全学完才敢投”的陷阱！**
只要你完成了 **第 0～6 阶段 + 第 7 阶段 Redis/MQ 基础 + 第 10 阶段上线 1 个能演示的实战项目 + 附录 C/第 95 课**，就可以开始边投初级岗位、边刷算法和补 `⭐ 选修加分`！

---

## 附录 E：项目“去模板化”差异改造清单（让简历不再撞车）

如果全班 100 个人都把“若依”或原版“外卖/点评”原封不动交上去，面试官看 3 秒就滑走了。教你用 **4 个小改造** 做出独一无二的作品：

1. **换一个真实接地气的垂直业务皮肤**：不要只做“通用商品”，改成“健身房私教预约系统”“校园二手器材租赁平台”“社区维修派单系统”“宠物寄养预约平台”。
2. **保留并讲透 3 个有含金量的技术亮点**：如“乐观锁条件更新防超卖 + 延迟消息 15 分钟自动关单 + Redis 缓存击穿/穿透防护”，配上你真实测出的压测数据或接口耗时对比（**比如：用 `JMeter/Apifox` 压测前后的 QPS/RT 截图**！）。
3. **补上真实企业才有的细节**：RBAC 后台权限 + Excel 流式导出（测 1 万行不 OOM）+ RustFS（S3 对象存储）图片存储 + Nginx HTTPS 上线 + 写清楚 `README.md`（附在线演示地址、账号密码、架构图、排查故事）。
4. **加上 1 个小巧实用的 AI 功能**（第 76 课）：例如“输入一句需求自动筛选可预约课程”或“基于退改规则的迷你 RAG 问答”，立刻从一堆老模板里跳出来！

---

## 附录 F：一键可运行实战物料包（复制即跑，零基础不卡壳！）

> 不用再到处东拼西凑！下面 5 份完整代码直接复制进项目就能跑通。

### F.1 完整建表与测试数据脚本 `init.sql`

```sql
CREATE DATABASE IF NOT EXISTS learn_mybatis DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE learn_mybatis;

DROP TABLE IF EXISTS user_order;
DROP TABLE IF EXISTS student_card;
DROP TABLE IF EXISTS student;
DROP TABLE IF EXISTS course;
DROP TABLE IF EXISTS sys_role_menu;
DROP TABLE IF EXISTS sys_user_role;
DROP TABLE IF EXISTS sys_menu;
DROP TABLE IF EXISTS sys_role;
DROP TABLE IF EXISTS sys_user;

CREATE TABLE student (
    id         BIGINT      PRIMARY KEY AUTO_INCREMENT COMMENT '主键',
    name       VARCHAR(50) NOT NULL COMMENT '姓名',
    age        INT         NOT NULL DEFAULT 18 COMMENT '年龄',
    class_name VARCHAR(50) NOT NULL DEFAULT '一班' COMMENT '班级',
    created_at DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    KEY idx_class_age (class_name, age)
) COMMENT '学生表';

CREATE TABLE student_card (
    id         BIGINT      PRIMARY KEY AUTO_INCREMENT,
    student_id BIGINT      NOT NULL UNIQUE,
    card_no    VARCHAR(32) NOT NULL UNIQUE
) COMMENT '学生证表(1对1)';

CREATE TABLE user_order (
    id           BIGINT         PRIMARY KEY AUTO_INCREMENT,
    student_id   BIGINT         NOT NULL,
    order_no     VARCHAR(40)    NOT NULL UNIQUE,
    total_amount DECIMAL(10, 2) NOT NULL,
    status       TINYINT        NOT NULL DEFAULT 0 COMMENT '0未付 1已付 2已关单',
    created_at   DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_student_time (student_id, created_at)
) COMMENT '订单表(1对多)';

CREATE TABLE course (
    id         BIGINT         PRIMARY KEY AUTO_INCREMENT,
    title      VARCHAR(100)   NOT NULL,
    price      DECIMAL(10, 2) NOT NULL,
    stock      INT            NOT NULL DEFAULT 0,
    version    INT            NOT NULL DEFAULT 0,
    cover_url  VARCHAR(255)   DEFAULT NULL,
    deleted    TINYINT        NOT NULL DEFAULT 0,
    created_at DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) COMMENT '课程表';

CREATE TABLE sys_user (
    id         BIGINT      PRIMARY KEY AUTO_INCREMENT,
    username   VARCHAR(50) NOT NULL UNIQUE,
    password   VARCHAR(100) NOT NULL COMMENT 'BCrypt密文',
    created_at DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE sys_role (id BIGINT PRIMARY KEY AUTO_INCREMENT, role_code VARCHAR(32) NOT NULL UNIQUE, role_name VARCHAR(50) NOT NULL);
CREATE TABLE sys_menu (id BIGINT PRIMARY KEY AUTO_INCREMENT, perm_code VARCHAR(64) NOT NULL UNIQUE, menu_name VARCHAR(50) NOT NULL);
CREATE TABLE sys_user_role (user_id BIGINT NOT NULL, role_id BIGINT NOT NULL, PRIMARY KEY (user_id, role_id));
CREATE TABLE sys_role_menu (role_id BIGINT NOT NULL, menu_id BIGINT NOT NULL, PRIMARY KEY (role_id, menu_id));

INSERT INTO student (name, age, class_name) VALUES ('张三', 18, '一班'), ('李四', 20, '一班'), ('王五', 19, '二班'), ('赵六', 22, '二班');
INSERT INTO student_card (student_id, card_no) VALUES (1, 'CARD-2026-001'), (2, 'CARD-2026-002');
INSERT INTO user_order (student_id, order_no, total_amount, status) VALUES (1, 'ORD20260001', 199.00, 1), (1, 'ORD20260002', 299.00, 0), (2, 'ORD20260003', 99.00, 1);
INSERT INTO course (title, price, stock) VALUES ('Java 与 MyBatis 实战营', 199.00, 20), ('MySQL 性能调优课', 299.00, 10);
```

### F.2 最小纯 MyBatis 项目 `Main.java` 完整入口（配合第 33 课 `pom.xml` / `mybatis-config.xml`）

```java
package com.demo;

import com.demo.entity.Student;
import com.demo.mapper.StudentMapper;
import com.demo.util.MyBatisUtil;
import org.apache.ibatis.session.SqlSession;

public class Main {
    public static void main(String[] args) {
        try (SqlSession session = MyBatisUtil.openSession()) {
            StudentMapper mapper = session.getMapper(StudentMapper.class);
            // 1. 查
            System.out.println("全表学生：" + mapper.findAll());
            // 2. 增（记得 commit！）
            Student s = new Student(null, "钱七", 21, "一班");
            mapper.insert(s);
            session.commit();
            System.out.println("新增成功，自增ID=" + s.getId());
        }
    }
}
```
> **预期运行输出**：控制台先打印 `Preparing: SELECT ...`，再打印 `Total: 4`，最后打印 `新增成功，自增ID=5`！

### F.3 Spring Boot 统一返回 `Result<T>` 与全局异常捕获 `GlobalExceptionHandler`

```java
@Data
@AllArgsConstructor
public class Result<T> {
    private int code;
    private String msg;
    private T data;
    public static <T> Result<T> ok(T data) { return new Result<>(200, "ok", data); }
    public static <T> Result<T> fail(int code, String msg) { return new Result<>(code, msg, null); }
}

@Slf4j
@RestControllerAdvice
public class GlobalExceptionHandler {
    @ExceptionHandler(MethodArgumentNotValidException.class)
    public Result<Void> handleValid(MethodArgumentNotValidException e) {
        String msg = e.getBindingResult().getFieldErrors().stream()
                .map(fe -> fe.getField() + ": " + fe.getDefaultMessage())
                .findFirst().orElse("参数校验失败");
        return Result.fail(400, msg);
    }

    @ExceptionHandler(Exception.class)
    public Result<Void> handleOther(Exception e) {
        log.error("系统异常", e);
        return Result.fail(500, "服务器开小差了，请稍后重试");
    }
}
```

### F.4 本地/云服务器一键起齐中间件：`docker-compose.yml`

```yaml
services:
  mysql:
    image: mysql:8.4
    environment:
      MYSQL_ROOT_PASSWORD: ${DB_PASS:-123456}
      MYSQL_DATABASE: learn_mybatis
      TZ: Asia/Shanghai
    command: --character-set-server=utf8mb4 --collation-server=utf8mb4_unicode_ci
    ports: ["3306:3306"]
    volumes: ["./mysql-data:/var/lib/mysql"]

  redis:
    image: redis:8
    environment:
      TZ: Asia/Shanghai
    ports: ["6379:6379"]

  rabbitmq:
    image: rabbitmq:4-management
    environment:
      TZ: Asia/Shanghai
    ports: ["5672:5672", "15672:15672"]

  rustfs:
    image: rustfs/rustfs:latest
    environment:
      RUSTFS_VOLUMES: /data
      RUSTFS_ADDRESS: 0.0.0.0:9000
      RUSTFS_CONSOLE_ADDRESS: 0.0.0.0:9001
      RUSTFS_CONSOLE_ENABLE: "true"
      RUSTFS_ACCESS_KEY: ${RUSTFS_ACCESS_KEY:-rustfsadmin}
      RUSTFS_SECRET_KEY: ${RUSTFS_SECRET_KEY:-rustfsadmin123}
    ports: ["9000:9000", "9001:9001"]
    volumes: ["rustfs-data:/data"]

volumes:
  rustfs-data:
```
启动命令：`docker compose up -d`（停止：`docker compose down`）。注意：线上请务必在 `.env` 里改掉默认密码（切勿把 `.env` 提交到 Git！）；RustFS 官方容器使用非 root 用户（UID `10001`），采用上面的 Docker 命名卷 `rustfs-data` 可自动避免挂载目录权限报错。

### F.5 不启动数据库也能秒测：JUnit 6 / 5 + Mockito 单元测试模板

```java
@ExtendWith(MockitoExtension.class)
class StudentServiceTest {
    @Mock StudentMapper studentMapper;
    @InjectMocks StudentService studentService;

    @Test
    void shouldReturnStudentWhenFound() {
        when(studentMapper.findById(1L)).thenReturn(new Student(1L, "张三", 18, "一班"));
        Student res = studentService.getById(1L);
        assertEquals("张三", res.getName());
        verify(studentMapper, times(1)).findById(1L);
    }
}
```

---

## 附录 G：中文乱码全链路排查表（Win / Mac / Linux 通治）

| 环节 | 乱码表现 | 检查 & 根治方法 |
| :--- | :--- | :--- |
| **Windows 命令行** | `javac` 报错或中文变问号 | 编译加 `javac -encoding UTF-8`；控制台临时切 UTF-8 执行 `chcp 65001` |
| **IDEA 控制台/文件** | 代码中文或日志变 `锟斤拷` | `Settings → File Encodings` 全部设 `UTF-8` 并勾选 `Transparent native-to-ascii` |
| **Git 输出** | 中文文件名显示 `ä¸­...` | `git config --global core.quotepath false` |
| **HTTP / Spring** | 前端收到中文乱码 | 确认响应头 `Content-Type: application/json;charset=UTF-8` |
| **JDBC 连接串** | Java 写入正常，库里变 `???` | URL 务必加 `characterEncoding=utf8`（MySQL 8 驱动默认协商 utf8mb4） |
| **MySQL 库/表/列** | 存 emoji 报错或乱码 | `SHOW CREATE TABLE student;` 确认字符集是 **`utf8mb4`** 而不是老 `utf8`（utf8mb3） |
| **Excel / CSV 导出** | Excel 打开中文 CSV 乱码 | CSV 需带 UTF-8 BOM 头；业务报表直接用 `Apache Fesod`（原 `EasyExcel`/`FastExcel`）生成 `.xlsx` |
| **Docker / Linux** | 服务器中文日志/文件名异常 | 设置环境变量 `LANG=C.UTF-8` 或 `zh_CN.UTF-8`、`TZ=Asia/Shanghai` |

---

## 附录 H：Apifox / Postman / `curl` 接口测试速成卡

**1. 图形界面（Apifox / Postman，推荐新手）4 步测通任何接口：**
1. 新建环境 `dev`，设变量 `baseUrl = http://localhost:8080` 和 `token = （登录后填入）`。
2. **测登录**：选 `POST`，地址 `{{baseUrl}}/api/auth/login`，切到 `Body → JSON`，填 `{"username":"admin","password":"123"}`，点发送，复制返回的 `token`。
3. **测受保护接口**：选 `GET/POST/PUT/DELETE`，地址 `{{baseUrl}}/api/students/1`，在 `Headers` 里加一行 `Authorization: Bearer {{token}}`，点发送。
4. 看右下角状态码（`200`/`400`/`401`/`403`/`500`）和返回 JSON！**团队还能直接把 Knife4j OpenAPI 地址一键导入 Apifox！**

**2. 终端 `curl` 速查（没有图形软件或连 Linux 服务器时超好用！）：**
- 🍎 **Mac / Linux**：
```bash
# GET 查询
curl http://localhost:8080/api/students/1

# POST JSON + 带 Token
curl -X POST http://localhost:8080/api/students   -H "Content-Type: application/json"   -H "Authorization: Bearer 你的token"   -d '{"name":"张三","age":18,"className":"一班"}'
```
- 🪟 **Windows PowerShell**（注意用 `curl.exe`，避免命中别名 `Invoke-WebRequest`）：
```powershell
curl.exe http://localhost:8080/api/students/1
curl.exe -X POST http://localhost:8080/api/students -H "Content-Type: application/json" -d '{"name":"张三","age":18}'
```

---

> 🎉 **结语**：这份教程把从完全零经验到求职拿 Offer 的每一步路标、命令、代码、坑点、报错全装进这一份文件里了。**不要试图一天看完，把它当成你的随身地图**：打开一课 → 敲一遍 → 故意踩一次坑 → 打勾过关。祝你稳稳入门、精通 MyBatis、顺利拿到理想的 Offer！
