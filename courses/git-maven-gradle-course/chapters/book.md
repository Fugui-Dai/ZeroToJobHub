# Git 版本控制与团队协作实战（全语言通用）

> **官方下载、环境安装与权威文档直链**（适配基线：`Git · Maven · Gradle` · 核验 `2026-12`）：[Git 官网](https://git-scm.com/downloads) · [Apache Maven 官网](https://maven.apache.org/download.cgi) · [Gradle 官网](https://gradle.org/releases/) · [Eclipse Temurin JDK](https://adoptium.net/)  
> *安全提示：一律从上方 `https://` 官网或官方 GitHub Releases 下载，拒绝第三方高速下载站与破解包；安装路径避免中文与空格，版本参数以官方最新文档为准。*

> **拆分导航**：本课聚焦 **全语言通用的 Git 版本控制与团队协作**（前端 / Python / Go / Java / AI 协作均适用）。Java / Kotlin 生态专属的构建工具已拆分为独立姊妹课 [《Maven 与 Gradle 构建工具实战》](../maven-gradle-build-course/Maven与Gradle构建工具实战_Java与Kotlin教程.html)。

哪怕你是写前端、Python、Go 还是 Java，**Git** 是每个开发者和用 AI Agent 改代码的人的“后悔药 + 协作底座”；而 **Maven** 和 **Gradle** 则是 Java / Spring Boot / Android / Kotlin 生态的“自动下载管家与打包流水线”。

*(注：本课通用三端，仅在路径/脚本如 `mvnw`/`gradlew.bat` 处标注 Win/macOS/Linux 差异。)*

## 阶段一：Git 零基础到团队协作（第 1–10 课）

### 第 1 课：为什么不能再靠 `项目_最终版_改2_真最终版.zip`？`【零基础必修】`
**生活类比**：Git 就是游戏里的**存档树**。三块核心区域：① **工作区**（你正在编辑的桌面）；② **暂存区（Stage）**（准备打包寄出的纸箱）；③ **本地仓库（Repository）**（已盖章封存的历史保险柜）；外加远端 **GitHub / GitLab / Gitee**（云端异地备份）。

**5 分钟练习**：在纸上画出 `工作区 --(git add)--> 暂存区 --(git commit)--> 本地仓库 --(git push)--> 远端`。
<details>
<summary>自测：只执行了 `git commit` 没执行 `git push`，电脑硬盘坏了代码还在吗？</summary>
不在！`commit` 只存本机，必须 `push` 到远端备份或另行拷贝。
</details>
### 第 2 课：初始化配置、`.gitignore` 与第一次提交`【零基础必修】`
```bash
git config --global user.name "你的名字"
git config --global user.email "you@example.com"
git init
git status
git add .
git commit -m "init: 初始化项目骨架"
```
**开局必建 `.gitignore`**：把 `.env`、`*.key`、`node_modules/`、`target/`、`bin/`、`obj/`、`__pycache__/`、`.venv/`、`.DS_Store` 拦在门外！

**5 分钟练习**：用 `git log --oneline -n 5` 查看你的提交历史。
<details>
<summary>自测：Windows 团队和 Linux 团队协作时常出现“整份文件全被标红修改”，常见元凶是什么？</summary>
换行符 CRLF (`\r\n`) 与 LF (`\n`) 差异；可用 `git config core.autocrlf` 或 `.gitattributes` 统一。
</details>
### 第 3 课：看懂 `git diff`（验收 AI 改代码的必备眼力）`【零基础必修】`
- `git diff`：工作区 vs 暂存区（还没 `add` 的改动）；
- `git diff --cached`：暂存区 vs 上次提交（提交前最后安检，防夹带 API Key！）；
- `git diff --stat`：3 秒扫清改了几个文件、增删多少行。

**5 分钟练习**：随便改一个测试文件 1 行，分别跑 `git status`、`git diff` 感受绿 `+` 红 `-`。
<details>
<summary>自测：执行 `git commit` 前跑哪条命令能专门检查“即将被提交的内容里有没有密钥”？</summary>
`git diff --cached`。
</details>
### 第 4 课：分支（Branch）与日常开发流程`【核心必学】`
分支就像**平行宇宙**——`main` 永远保持干净稳定，开一条 `feat/login` 新功能分支放手折腾，写完测试通过再合并回来！
```bash
git switch -c feat/search   # 创建并切换新分支（现代写法，比 checkout 清晰）
git switch main             # 切回主分支
git merge feat/search       # 合并
```

**5 分钟练习**：在练习仓库建一条 `feat/demo` 分支改完提交，再合并回 `main`。
<details>
<summary>自测：现代 Git 推荐用哪条命令代替容易混淆的 `git checkout` 来切分支？</summary>
`git switch`（恢复文件用 `git restore`）。
</details>
### 第 5 课：解决合并冲突（Merge Conflict，一点也不可怕！）`【核心必学】`
两个人同时改了同一行时，Git 不敢替你瞎决定，会标出：
```text
<<<<<<< HEAD
主分支的写法
=======
功能分支的写法
>>>>>>> feat/login
```
**解决 3 步**：① 读懂两边业务意图（必要时找同事确认）；② 手工保留最终正确代码并**删干净 `<<< === >>>` 标记**；③ 跑测试 → `git add` → `git commit`！

**5 分钟练习**：故意在两个分支改同一行触发冲突并手工解决干净。
<details>
<summary>自测：解决冲突后忘了删掉 `=======` 就提交会怎样？</summary>
冲突标记会变成源码里的语法错误直接把编译搞崩！
</details>
### 第 6 课：三大“后悔药”：撤销修改、回滚与 `reflog` 救命`【核心必学】`
- **还没 commit**：`git restore 文件名` 丢弃工作区改动；
- **已 push 到共享分支**：**用 `git revert <commit>`**（新增一条反向提交，安全不篡改历史！）；
- **仅本机还没 push**：`git reset --soft HEAD~1`（撤回提交但保留代码改动）。
- **手滑删分支/硬 reset 救命**：`git reflog` 查看本机操作黑匣子找回 SHA！

> ⚠️ **团队大忌**：绝不要在公共 `main` 分支执行 `git push --force`（会抹掉队友的提交！）！如非改自己个人分支，用更安全的 `--force-with-lease`。

**5 分钟练习**：解释 `git revert` 和 `git reset --hard` 哪个适合已经推送到团队主分支的提交。
<details>
<summary>自测：不小心 `git reset --hard` 丢了刚提交的本地代码，还有救吗？</summary>
通常有！立刻查 `git reflog` 找到刚才的 commit hash，再切回或 reset 到它。
</details>
### 第 7 课：`git stash`（临时收桌）与 `rebase` vs `merge``【进阶精通】`
手头改了一半突然要切分支修紧急 Bug → `git stash push -m "wip"` 收进抽屉，修完 `git stash pop` 掏回来。**黄金法则**：仅在**自己还没推给别人共享的本地分支**上使用 `rebase` 整理提交；共享分支一律用 `merge` 或 `revert`。

**5 分钟练习**：说出 `git stash` 的 1 个典型使用场景。
<details>
<summary>自测：把已经多人协作推上远端的主分支强行 `rebase` 重写历史会引发什么灾难？</summary>
导致队友提交链分叉冲突、历史混乱。
</details>
### 第 8 课：远端协作、PR / Code Review 与 Commit 规范`【核心必学】`
规范化提交前缀（Conventional Commits）：`feat:` 新功能、`fix:` 修 Bug、`docs:` 文档、`refactor:` 重构、`test:` 测试。PR（Pull Request）描述写清：**改了什么、为什么改、怎么验证的、有无破坏性风险**。

**5 分钟练习**：把“改了点东西”改写为规范的 Conventional Commit 消息。
<details>
<summary>自测：拉取远端更新时 `git fetch` 和 `git pull` 有什么区别？</summary>
`fetch` 只下载远端记录不改本地工作区；`pull` 等于 `fetch` + 合并/变基当前分支。
</details>
### 第 9 课：`git worktree`：多任务与多 AI Agent 并行神器`【进阶精通】`
不想来回 `stash` 切分支，或者想让两个 AI Agent 同时改两个功能不互相覆盖？用 **`git worktree add ../proj-feat feat/a`**，在隔壁文件夹直接挂出同一仓库的第二个独立工作目录，共享 `.git` 历史，秒开零拷贝！

**5 分钟练习**：想一想 `worktree` 相比把整个大仓库 `git clone` 两份省了什么。
<details>
<summary>自测：同一个分支名能否同时在两个 `worktree` 里检出？</summary>
不能，Git 规定同一分支同一时刻只能在一个工作树里检出（防冲突）。
</details>
### 第 10 课：Git 密钥泄漏急救与日常卫生`【核心必学】`
记住：**已经加进 Git 历史的密钥，删一行再 commit 没用！** 第一时间去官网吊销换新 Key；用 `git rm --cached .env` 取消对已误跟踪文件的管控。

**5 分钟练习**：检查 `.gitignore` 是否对已跟踪文件生效（提示：不生效！）。
<details>
<summary>自测：为什么在 `.gitignore` 里补了 `.env` 后 `git status` 依然显示它的改动？</summary>
因为它在加进忽略规则前已经被跟踪了；须先执行 `git rm --cached .env`。
</details>
## 阶段二：Maven 彻底通关（Java 生态，第 11–16 课）

### 第 11 课：Maven 是什么？为什么告别手动下载 JAR 包？`【零基础必修】`
没有 Maven 以前，想用 Spring + MySQL，得自己到处找 40 个 `.jar` 拖进 `lib/`，缺一个依赖运行时当场崩。**Maven** 就是“自动外卖管家”——你只需在 `pom.xml` 写下坐标，它连带“依赖的依赖（传递依赖）”一次全下好，还附带标准目录（`src/main/java`、`src/test/java`、`target/`）和一键打包。

**5 分钟练习**：认清 GAV 三坐标：`groupId`（组织域名反写）、`artifactId`（项目名）、`version`（版本）。
<details>
<summary>自测：Maven 下载下来的第三方 `.jar` 包默认缓存在本机哪里？</summary>
用户主目录 `~/.m2/repository/`（Windows 为 `C:\Users\<你>\.m2\repository\`）。
</details>
### 第 12 课：读懂 `pom.xml` 与依赖作用域（`scope`）`【核心必学】`
牢记 4 个高频 `scope`：
- `compile`（默认）：编译、测试、打包运行全带着；
- `test`（如 JUnit）：**只给测试用，不打进线上包！**；
- `provided`（如 Servlet API / Lombok）：编译时用，运行时容器自带不重复打包；
- `runtime`（如 MySQL 驱动）：写代码只面 JDBC 接口，跑起来才需要它。

**5 分钟练习**：判断 `junit-jupiter` 和 `mysql-connector-j` 各自该用什么 `scope`。
<details>
<summary>自测：如果把 `junit` 忘了标 `<scope>test</scope>` 会怎样？</summary>
测试库会被无谓打进生产包增加体积和潜在依赖冲突。
</details>
### 第 13 课：Maven 三大生命周期与常用命令（+ `mvnw` Wrapper）`【核心必学】`
记住高频一条龙：**`clean`（清空 `target/`）→ `compile` → `test` → `package`（打 jar/war）→ `install`（装进本地 `.m2` 仓）**。
**强烈推荐用项目自带的 Wrapper**：Windows 跑 `.\mvnw.cmd test`，macOS/Linux 跑 `./mvnw test`（全队自动锁死同一 Maven 版本，免装！）。

> ⚠️ **切忌滥用 `-DskipTests`**：只在紧急本地确认打包时偶尔跳过；发版与 CI 必须真跑测试！

**5 分钟练习**：说明 `mvn package` 和 `mvn install` 的区别。
<details>
<summary>自测：执行 `mvn clean package` 时，`test` 阶段会自动跑吗？</summary>
会！Maven 会按生命周期顺序把前面的 `compile` 和 `test` 全部跑一遍。
</details>
### 第 14 课：依赖冲突与 `mvn dependency:tree` 破案`【核心必学】`
报 `NoSuchMethodError` 或 `ClassNotFoundException` 往往是传递依赖引了**两个不同版本**的同一个库！用 **`mvn dependency:tree -Dincludes=groupId:artifactId`** 一眼揪出谁偷偷拉进了老版本，再用 `<exclusions>` 排除或在 `<dependencyManagement>` 统一锁死版本！

**5 分钟练习**：默写 Maven 解决传递依赖版本仲裁的两个默认原则（最短路径优先、先声明者优先）。
<details>
<summary>自测：想把多模块项目里子模块的公共依赖版本统一管起来不重复写，用哪个标签？</summary>
`<dependencyManagement>`。
</details>
### 第 15 课：多模块聚合工程（Parent / Modules）`【进阶精通】`
企业项目常拆成 `common`、`api`、`service`、`web` 多个子模块，父 `pom.xml` 用 `<packaging>pom</packaging>` 和 `<modules>` 一键统一构建全部子模块。

**5 分钟练习**：画出 `order-parent` 下挂 `common / service / web` 的依赖箭头（严禁循环依赖！）。
<details>
<summary>自测：Maven 子模块之间允许 A 依赖 B 且 B 同时依赖 A 吗？</summary>
不允许（循环依赖），构建会直接报错；应把公共部分下沉到 `common`。
</details>
### 第 16 课：镜像加速、`settings.xml` 与私服概念`【核心必学】`
下载依赖慢可在 `~/.m2/settings.xml` 配国内镜像源；公司内部私有 jar 放在 Nexus / Artifactory 等私服仓库中，**私服密码同样严禁提交进公开 Git 仓库！**

**5 分钟练习**：核查自己电脑的 Maven `settings.xml` 是否误放进某个项目源码仓库。
<details>
<summary>自测：某个依赖下了一半断网生成了 `.lastUpdated` 文件导致下次一直报找不到怎么办？</summary>
删掉 `.m2` 对应目录下残留的 `.lastUpdated` 文件，再加 `-U` 强制刷新（`mvn -U`）。
</details>
## 阶段三：Gradle 现代构建实战（Java / Kotlin / Android，第 17–22 课）

### 第 17 课：Gradle 为什么在 Android 与新项目中越来越火？`【核心必学】`
Maven 的 XML 写起来啰嗦死板；**Gradle** 用代码脚本（**推荐现代 Kotlin DSL `build.gradle.kts`**），天然支持**增量构建、构建缓存、并行任务与极高灵活性**，是 Android 官方唯一推荐与 Spring Boot 新项目热门选择。

**5 分钟练习**：对比 Maven（声明式 XML）与 Gradle（编程式 DSL + 增量缓存）各 1 个优点。
<details>
<summary>自测：新开 Gradle 项目推荐选老的 Groovy `build.gradle` 还是 Kotlin `build.gradle.kts`？</summary>
优先 `build.gradle.kts`（IDE 自动补全与类型提示强得多）。
</details>
### 第 18 课：读懂 `build.gradle.kts`、`settings.gradle.kts` 与 `gradlew``【核心必学】`
- `settings.gradle.kts`：管项目名与子模块 `include(":app", ":core")`；
- `build.gradle.kts`：配插件 `plugins {}`、仓库 `repositories { mavenCentral() }` 与依赖 `dependencies {}`；
- **铁律**：全队统一跑 **`./gradlew build`**（Windows `.\gradlew.bat build`），**别用各自电脑乱装的全局 `gradle`！**

**5 分钟练习**：把 Maven 的 `compile/test/runtime/provided` 一一对应到 Gradle 依赖配置。
<details>
<summary>自测：Gradle 里写单元测试依赖用什么关键字？</summary>
`testImplementation(...)`。
</details>
### 第 19 课：`implementation` vs `api`（加速编译的秘密）`【进阶精通】`
用 **`implementation`**：A 依赖 B，B 用 `implementation` 引了 C → B 改内部 C 时 A 不用重编，大幅加速大型工程！只有当 B 的对外公开方法签名直接暴露了 C 的类型时才用 `api`。

**5 分钟练习**：判断“模块内部只用 Gson 解析 JSON 存数据库”应该用 `implementation` 还是 `api`。
<details>
<summary>自测：哪个依赖配置能防止依赖悄悄泄漏给上游消费者并提升增量编译速度？</summary>
`implementation`。
</details>
### 第 20 课：依赖树排查与版本目录（Version Catalog `libs.versions.toml`）`【进阶精通】`
排查命令：`./gradlew dependencies --configuration runtimeClasspath` 或 `./gradlew dependencyInsight --dependency jackson`。现代多模块统一把版本号集中写在 `gradle/libs.versions.toml`，干净整洁零拼错！

**5 分钟练习**：对比 `<dependencyManagement>` 与 `libs.versions.toml` 的共同目的。
<details>
<summary>自测：Gradle 缓存了旧快照或莫名抽风时，可尝试加什么参数强制刷新？</summary>
`--refresh-dependencies`。
</details>
### 第 21 课：Maven vs Gradle 选型决策表`【核心必学】`
- 传统企业 Java/Spring Boot 团队、追求极简规矩统一 → **Maven**；
- Android 开发、Kotlin/KMP、超大工程追求增量编译速度与定制任务 → **Gradle**。
**两家思想 80% 互通（仓库 + 坐标 + 依赖作用域 + 传递冲突 + Wrapper）！**

**5 分钟练习**：分别为“新开 Android App”和“传统银行 Spring Boot 后台”选型。
<details>
<summary>自测：为什么说学通 Maven 后上手 Gradle 只需 1 天？</summary>
底层仓库模型、GAV 坐标、传递依赖冲突与 Wrapper 机制完全相通。
</details>
### 第 22 课：毕业自检：从空仓库到规范协作与自动构建`【求职考证】`
演练完整闭环：`git init` + `.gitignore` → 建分支改代码 → 跑 `./mvnw test` 或 `./gradlew test` → `git diff --cached` 查密钥 → 规范 commit → 解决一次故意制造的冲突 → 用 `revert` 安全回滚一次错误提交。

**5 分钟练习**：检查你目前电脑里 1 个常用项目是否配备了 `.gitignore` 和 Wrapper。
<details>
<summary>自测：在团队 PR 合并前最该自动跑的三道关卡是什么？</summary>
构建编译 + 单元测试/静态检查 + 无密钥泄漏扫描。
</details>
## 附录

### 附录 A：Git / Maven / Gradle 高频命令一表通
| 目的 | Git | Maven | Gradle |
| :--- | :--- | :--- | :--- |
| 状态/版本 | `git status` | `./mvnw -v` | `./gradlew -v` |
| 构建测试 | — | `./mvnw clean test` | `./gradlew clean test` |
| 打包 | — | `./mvnw package` | `./gradlew build` |
| 查依赖树 | — | `./mvnw dependency:tree` | `./gradlew dependencies` |
| Windows Wrapper | — | `.\mvnw.cmd` | `.\gradlew.bat` |

### 附录 B：Maven ↔ Gradle 依赖作用域对照
| 作用 | Maven `<scope>` | Gradle Kotlin DSL |
| :--- | :--- | :--- |
| 内部实现/打包 | `compile` | `implementation` |
| 对外暴露 API | `compile` | `api` |
| 仅测试 | `test` | `testImplementation` |
| 编译用运行容器提供 | `provided` | `compileOnly` |
| 仅运行时 | `runtime` | `runtimeOnly` |

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 不小心 `git reset --hard` 搞丢提交别哭！**只要曾经 `commit` 过，`git reflog` 都能在 30 天内把提交救回来！**
2. 协作铁律：已 `push` 到公共共享分支（`main`）的历史**绝不要 `rebase + push --force`**，要覆盖个人分支请用更安全的 **`git push --force-with-lease`**！
3. 误提交了密钥进 Git：删文件再 commit 没用（历史里还有！），**第 1 秒立刻去服务商控制台吊销/轮换该密钥**！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：在 `main` 分支硬推覆盖队友代码、不小心把 `.env` 或 500MB 构建包提交进历史、冲突后乱选 “Accept Both” 留残骸。救火顺序：① 先停手别 `push -f`，跑 `git reflog` 找回误删提交；② 密钥一旦入库立刻轮换密钥（删历史也挡不住已拉走的人）；③ 解冲突后必跑编译和测试再提交。

### 三、随身工具箱与老手组合口诀
- lazygit（终端里颜值爆表的交互式 Git，解决冲突/交互 rebase 飞快）
- delta（彩绘升级版 `git diff`，一眼看清行内改动）
- gitleaks / pre-commit（提交前本地拦截 `.env` 与 AK/SK 泄露）

> **组合用法口诀**：新功能必开短命分支 + 小步语义化 `commit` → 推前习惯 `git status && git diff --staged` 验货 → 写死 `.gitignore` 挡 `.env/node_modules/target`。

### 四、「一招验真」带徒弟自检
- **通关动作**：故意制造一次双分支同一行冲突、一次 `git reset --hard` 误删提交，然后亲手解完冲突并用 `git reflog` 把“删掉”的提交无损救回来。
