# Git 版本控制零基础到团队协作与急救精通（24 课 + 2 附录）

> **一分钟学习坐标**
> - **现行基线**：以 Git 2.23+ 现代命令为教学主线：switch/restore、main、ed25519 与 Fine-grained PAT。
> - **主线范围**：四状态流转 → 创建仓库 → 分支合并
> - **完成证据**：ssh -T 或受保护推送成功，不在仓库出现令牌
> - **边界提醒**：只操作自有或授权仓库；禁止把 PAT、SSH 私钥、口令写入文件或命令日志；不执行未经确认的 reset --hard、强推和清除数据命令。

> **权威官方文档与工具**：[Git 官网与 Pro Git 中文免费电子书](https://git-scm.com/book/zh/v2) · [GitHub Docs](https://docs.github.com/zh) · [Conventional Commits 提交规范](https://www.conventionalcommits.org/zh-hans/) · [Git 官网下载](https://git-scm.com/downloads)
>
> **为什么把 Git 单独拆成 24 课独立专精？** 过去把 Git 和 Java 构建工具 Maven/Gradle 混在一起，导致学 Python、前端、AI 或写作的新手不知从哪看起！**Git 是所有软件、科研与数字创作的“时光机与防丢底座”**，学会本课后可无缝衔接 [《GitHub 开源实用工具与工作流》](../github-tools-mastery/GitHub开源神器_CCSwitch_Magpie_Orca教程.html) 与 [《CI/CD（自动化测试与发布流水线） 自动化流水线》](../cicd-github-actions-ansible-course/CICD自动化流水线与Ansible_GitHubActions_GitLabCI教程.html)。
> **安全红线**：**永远不要把 `.env`、API Key、私钥或密码提交进仓库！** 公共共享分支严禁 `git push --force`（如须强推自己的私有 PR 分支，也请使用更安全的 `--force-with-lease`）。

## 阶段一：零基础入门——把 Git 当作单机游戏存档点（第 1–5 课）

### 第 1 课 `【零基础必修】` 为什么不能再靠 `最终版_v2_打死不改版.zip` 管理文件？

**① 生活痛点**：桌面躺着 `毕业论文_终稿`、`毕业论文_真终稿`、`毕业论文_老板说再改一次`，某天改崩了想退回上周五那版，翻遍十几个压缩包却完全不知道哪份才是对的。

> **大白话类比**：用了 Git 以后，你只保留**唯一一个干净文件夹**，但背后多了一台**精确到每一行文字的时光机**——谁、在什么时候、改了哪一行、为什么改、随时退回任意历史节点，全部自动记账。

**② 最小可动手步骤**（不动代码，先建立体感）：
1. 打开你电脑里任意一个旧课程或工作文件夹。
2. 数一数里面有没有名字带 `backup`、`最终`、`改`、`v2` 的重复文件。
3. 记住下面这张对比表，并把 **Git（本地工具）** 和 **GitHub（云端网站）** 分开。

**③ 你会看到什么（预期对比结果）**：

```text
没用 Git：                          用了 Git：
  项目_v1/                           my-project/        (唯一干净目录)
  项目_v2_终稿/                        ├── README.md
  项目_v3_真终稿/                      └── .git/        (完整历史档案)
```

| 对比维度 | 手动复制文件夹 / zip | Git 版本控制 |
| :--- | :--- | :--- |
| 退回上周五那版 | 靠文件名猜 | 一条命令精确回到任意存档点 |
| 看清改了哪一行 | 肉眼挨行对比 | 自动高亮新增/删除的每一行 |
| 断网能不能存档 | 能 | **能！**（完整历史就在本地 `.git/`） |

**④ 新手最常踩的 2 个困惑现场**：
- **困惑 A**：把 **Git** 和 **GitHub** 当成同一个东西，以为没注册 GitHub 就不能用 Git。→ **改哪里**：记住 **Git 像照相机，GitHub 像放照片的云相册**；完全断网、不注册任何网站，你照样能用 Git 给本机项目做版本存档。
- **困惑 B**：打算把几 GB 的视频素材、PSD 源文件和数据库导出包也全部丢进 Git。→ **改哪里**：Git 专为**文本文件**设计；大二进制文件应写进 `.gitignore` 或改用 Git LFS（详见第 5、21 课）。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 进阶规范（选读）</summary>

- **分布式架构到底“分布”在哪？** 早期集中式工具（如 SVN）离开公司内网服务器就几乎没法提交历史；Git 是**分布式**的，你电脑里隐藏的 `.git` 文件夹就保存着**完整历史档案**，坐飞机断网也能新建分支、提交存档、查看变更；等有网了再把新存档同步到 GitHub / GitLab / Gitee（远程仓库）。
- **哪些人最值得学 Git？** 不只是程序员！科研写 LaTeX 论文、产品写需求文档、作家改长篇小说、运维管配置文件，只要是以文本文件为主的创作，都适合用 Git 做版本管理与防丢失。
- **下一步衔接**：明白 Git 解决什么问题后，第 2 课立刻把它装到你电脑上，并做好一次性的身份配置。

</details>

### 第 2 课 `【零基础必修】` 安装 Git 与 3 条必做初始化配置

**① 生活痛点**：刚装好 Git 兴冲冲想存第一个档，结果终端直接甩出一串英文红字 `Author identity unknown`，或者莫名其妙被关进黑底白字的 Vim 界面怎么按键盘都退不出来。

先去官网下载正版安装器，避免使用来源不明的第三方修改版：
- **Windows**：安装 [Git for Windows](https://git-scm.com/downloads)（安装向导一路默认即可，附带好用的 **Git Bash**；默认编辑器建议选 VS Code 或 Nano，免得误入 Vim 出不来）。
- **macOS**：终端敲 `xcode-select --install` 或 `brew install git`。
- **Linux（Ubuntu/Debian）**：`sudo apt update && sudo apt install -y git`。

**② 最小可动手步骤**（安装完打开终端，依次执行）：
1. 检查版本号，确认 `git` 已在环境变量 `PATH` 中生效。
2. 写入全局作者名与邮箱（会永久记录进每一次提交）。
3. 设置默认分支名为 `main` 及换行符/拉取习惯，最后列出核对。

```bash
# 1. 确认安装成功
git --version

# 2. 设置提交作者名与邮箱（想关联 GitHub 绿点请填同一邮箱）
git config --global user.name "你的名字"
git config --global user.email "you@example.com"

# 3. 现代默认规范：主分支叫 main，初学者默认 merge 拉取
git config --global init.defaultBranch main
# macOS/Linux 用 input；Windows 建议配合 .gitattributes 统一 LF
git config --global core.autocrlf input
git config --global pull.rebase false

# 4. 核对刚才写入的全部配置
git config --global --list
```

**③ 预期输出（你会看到什么，本机实跑节选）**：

```text
git version 2.53.0.windows.3
user.name=你的名字
user.email=you@example.com
init.defaultbranch=main
core.autocrlf=input
pull.rebase=false
```

*(版本号因你安装时间而异，只要显示 `git version 2.x` 且能看到你填入的 `user.name`、`user.email` 即配置成功！)*

**④ 新手最常踩的 2 个报错现场**：
- **报错 A**：第一次 `git commit` 报 `Author identity unknown`。→ **改哪里**：忘了配全局身份；补敲上面第 2 步的 `user.name` 和 `user.email` 两行即可。
- **报错 B**：突然误入 Vim 黑色编辑界面动弹不得，按 `Ctrl+C` 也退不出。→ **改哪里**：先按 **`Esc`** 退出插入模式，再盲输 **`:q!`** 回车安全退出（或提前运行 `git config --global core.editor "code --wait"` 把默认编辑器换成 VS Code）。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 进阶规范（选读）</summary>

- **这些配置存在哪？** 加了 `--global` 的配置会写进你个人主目录下的 **`~/.gitconfig`** 纯文本文件，以后你电脑上所有仓库默认共用它；某个公司项目想单独换工作邮箱，可在该项目目录内不加 `--global` 再执行一次。
- **为什么主分支改叫 `main`？** 现代 GitHub/GitLab 新建仓库默认主分支已统一为 `main`，提前配好 `init.defaultBranch main` 可避免本地叫 `master`、远程叫 `main` 的对不上号。
- **下一步衔接**：工具装好、名片印好了，第 3 课用一张超市结账图把 Git 的 3 个核心区域彻底刻进脑海。

</details>

### 第 3 课 `【零基础必修】` 一张图彻底搞懂三大区域：工作区 / 暂存区 / 本地仓库

**① 生活痛点**：背了几十条 Git 命令还是晕头转向，每次改完代码都要靠百度：“我到底该先 `add` 还是先 `commit`？为什么刚改的文件没存进去？”

本质上是没建立**“三大区域 + 远程仓库”**的心理地图。把提交流程想象成**去超市买菜结账**：

1. **工作区（Working Directory）**：你正在编辑的普通项目文件夹——就像超市货架与拿在手里的菜，随时可改可重做。
2. **暂存区（Staging Area / Index）**：准备这一次一起结账的**“购物车”**（`git add` 就是把文件放进购物车）。
3. **本地仓库（Local Repository / `.git`）**：结完账打印出来的**永久小票存档**（`git commit` 定格成带哈希编号的永久快照）。
4. **远程仓库（Remote Repository）**：GitHub / GitLab / Gitee 云端金库（`git push` 同步到云端，`git fetch / pull` 拉取队友改动）。

**② 最小可动手步骤**（拿张纸跟着画 1 分钟）：
1. 横排画 4 个方框：**工作区 → 暂存区 → 本地仓库 → 远程仓库**。
2. 在从左往右的 3 个箭头上分别写上：**`git add`**、**`git commit`**、**`git push`**。
3. 在从右往左的箭头上记下：**`git fetch / pull`**（远程→本地）和 **`git restore`**（放弃工作区未提交修改）。

**③ 你会看到什么（预期流转图与 4 种文件状态）**：

```text
 [工作区] ──git add──> [暂存区] ──git commit──> [本地仓库] ──git push──> [远程]
   编辑中               购物车                   永久快照                 云端
```

- **文件生命周期 4 种状态速查**：
  - `Untracked`（未跟踪）：刚新建的文件，Git 从没管过它；
  - `Modified`（已修改）：跟踪过的文件改了内容，但还没放进购物车；
  - `Staged`（已暂存）：已 `git add` 进购物车，随时等 `commit`；
  - `Committed`（已提交）：安全落盘进 `.git` 历史库。

**④ 新手最常踩的 2 个困惑现场**：
- **困惑 A**：改完文件直接敲 `git commit`，提示 `no changes added to commit`。→ **改哪里**：你把菜拿在了手里，却忘了放进购物车！先 `git add 文件名`，再 `git commit`。
- **困惑 B**：以为敲了 `git add` 文件就已经永久存档了，接着又改坏了覆盖掉。→ **改哪里**：只有 **`git commit`** 才会打印永久小票写进 `.git`；写完一个小段落就尽快完成 `add → commit`。

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 进阶规范（选读）</summary>

- **为什么 Git 非要多设计一个“暂存区”？** 真实开发里，你一下午可能同时**修复了登录页 Bug**、又**顺手改了一半首页样式**，还加了临时调试打印。没有暂存区就只能全混成一坨提交，以后没法单独回滚；有了暂存区，你可以**分两次放车**：第 1 次 `git add login.py && git commit -m "fix: 修复登录空指针"`，第 2 次完善首页再提交，历史清清爽爽。
- **下一步衔接**：心里有了这张地图，第 4 课马上在一个全新空文件夹里亲手敲通每天用 50 次的核心 5 连招！

</details>

### 第 4 课 `【零基础必修】` 每天用 50 次的核心 5 连招：`init / status / add / commit / log`

打开终端，在一个**全新的空文件夹**里亲手敲通这 5 条天天要用的黄金命令：

```bash
# 1. 新建并进入空实验目录，初始化仓库（生成隐藏 .git 目录，别手删！）
mkdir my-first-git && cd my-first-git
git init -b main
# 2. 创建第 1 个文件并查看状态（新手最该狂敲的安全雷达！）
echo "# Hello Git" > README.md
git status
# 3. 放进暂存区（购物车），简洁版状态：A 代表新加入暂存区
git add README.md
git status --short
# 4. 正式生成永久存档点（-m 后写清做了什么）
git commit -m "docs: 初始化项目说明"
# 5. 再改一次并提交，最后用简洁时间线查看历史
echo "第二行学习记录" >> README.md
git add README.md
git commit -m "docs: 追加第一天学习记录"
git log --oneline --graph --decorate
```

**预期输出（本机实跑节选，你的哈希值会不同）**：

```text
Initialized empty Git repository in .../my-first-git/.git/
A  README.md
[main (root-commit) 3f69997] docs: 初始化项目说明
 1 file changed, 1 insertion(+)
 create mode 100644 README.md
[main c392116] docs: 追加第一天学习记录
* c392116 (HEAD -> main) docs: 追加第一天学习记录
* 3f69997 docs: 初始化项目说明
```

- **怎么读懂 `git status --short` 两个字母暗号？**
  - `?? file`：全新未跟踪文件；
  - ` M file`（空格在左、`M` 在右）：工作区改了，**还没 `add`**；
  - `M  file`（`M` 在左、空格在右）：已经 `add` 进暂存区，**准备 `commit`**；
  - `MM file`：暂存过一次，**暂存后又在工作区继续改了**（直接 commit 只会提交暂存的那版）。
- **好 commit 信息怎么写？** 别再写 `update`、`111`、`fix`！哪怕给自己看也写成 **`动宾短句：说明改了什么 + 为什么`**（例：`feat: 新增手机号登录校验`）。
- **常见翻车**：修改完文件忘了 `git add` 直接敲 `git commit -m "..."`，Git 会提示 `no changes added to commit`——立刻敲 `git status` 检查是不是漏了放购物车。
- 
### 第 5 课 `【零基础必修】` `.gitignore` 忽略清单与 `git diff` 差异对比

新建仓库后做的**第 1 件正事不是写业务代码，而是写 `.gitignore`！** 这个隐藏文件告诉 Git：“清单里的文件永远别跟踪、别提示我、也别打包提交！”

- **绝不该进 Git 仓库的 4 大类文件**：
  1. **敏感凭证与密钥**：`.env`、`.env.local`、`*.pem`、`*.key`、`id_rsa`、带真实密码/Token 的本地配置；
  2. **海量可重装依赖**：`node_modules/`、`.venv/`、`venv/`、`__pycache__/`、`target/`、`vendor/`；
  3. **编译构建产物**：`dist/`、`build/`、`*.class`、`*.o`、`*.exe`、`*.apk`；
  4. **系统与编辑器个人垃圾**：`.DS_Store`、`Thumbs.db`、`*.log`、`.idea/`（或仅忽略其中个人本地文件）。

```gitignore
# 示例：通用 Python + 前端项目 .gitignore 模板
.env
.env.*
!.env.example            # 感叹号代表“例外保留”：只提交不含真密钥的示例模板！
*.pem
node_modules/
.venv/
__pycache__/
dist/
.DS_Store
Thumbs.db
```

- **精准看清改了哪一行的 `git diff` 三件套**：
  - `git diff`：对比 **工作区 vs 暂存区**（你还没 `add` 的改动）；
  - `git diff --staged`：对比 **暂存区 vs 上次 commit**（**正式提交前最后一道肉眼安检门！**）；
  - `git diff HEAD~1 HEAD`：对比 **上一版 vs 最新提交** 改了什么。
- **常见翻车与急救**：如果某文件**以前已经被 `git commit` 跟踪进仓库了**，后面再把它写进 `.gitignore` 是**不会自动生效的**！必须执行 `git rm --cached 文件名`（只从 Git 跟踪移除，**保留硬盘原文件！**）再提交一次。⚠️ *注意：如果是真密钥曾经提交过且推到远程，光 `rm --cached` 远远不够——历史里明文还在，必须立刻去平台吊销并轮换新密钥！*
- **3 分钟动手小练**：在实验仓新建 `.env` 写一行假占位符 `FAKE_DEMO=1`，再建 `.gitignore` 写入 `.env`，运行 `git status` 确认 `.env` 已从未跟踪列表里彻底隐身。

## 阶段二：分支并行开发与冲突化解精通（第 6–11 课）

### 第 6 课 `【核心必学】` 分支（Branch）大白话：科幻电影里的平行宇宙

> **大白话类比**：主线剧情叫 **`main`**，它是永远能正常运行、随时敢发给用户的稳定版本。你想大改支付页面却怕把整个网站改崩，就开一个平行宇宙分支 **`feat/pay-ui`** 在里面大胆试错；改好测稳再合并回 `main`，改砸了直接删掉分支，`main` 连一根汗毛都不会伤到。

- **为什么 Git 切换分支快到 1 毫秒？**
  - Git 不会像你手动复制文件夹那样把 10,000 个文件拷两遍！**一个分支本质上只是 `.git/refs/heads/` 里一个仅 41 字节的小文本文件**，里面只写着当前最新那条 commit 的哈希 ID；切分支只是把名为 `HEAD` 的指针拨到另一条分支名上而已。
- **现代推荐分支命令（用 `git switch` 替代容易混淆的旧 `checkout`）**：

```bash
# 查看本地所有分支（带 * 的是当前分支）与远程分支
git branch -a
# 一条命令：新建 feat/login 分支并立刻切过去
git switch -c feat/login
# 安全切回 main 主分支
git switch main
# 给分支重命名
git branch -m old-name new-name
# 合并完成后安全删除（未合并会贴心拦截！）
git branch -d feat/login
# 确定彻底放弃未合并改动时，才用大写 -D 强删
git branch -D feat/trash
```

**预期输出（节选）**：`git switch -c feat/login` 输出 `Switched to a new branch 'feat/login'`；`git branch -a` 显示 `* feat/login` 和 `  main`。

- **常见翻车**：人在 `main` 上吭哧吭哧写了一下午新功能才发现忘建分支了！怎么救？**只要还没 commit**，直接运行 `git switch -c feat/my-work`，所有未提交改动会原封不动跟你带进新分支。
- **3 分钟动手小练**：在实验仓敲 `git switch -c feat/hello`，改一行文字提交后再敲 `git switch main`，打开文件看看刚刚那行字是不是瞬间“消失”了（它仍保存在原分支的提交记录中）。

### 第 7 课 `【核心必学】` 合并分支：`Fast-Forward` 快进 vs 三方合并（3-Way Merge）

开发完毕，切回主分支 `main` 把功能分支并进来，Git 会根据两边历史长相自动选择两种合并方式：

1. **Fast-Forward（快进合并）**：在你开发 `feat/login` 的这段时间里，`main` 分支**没有任何别人提交新代码**。此时 `main` 正好排在你的提交正前方，Git 只需要把 `main` 指针直接“往前一滑”指到最新 commit，**不会多出额外的合并节点**，历史是一条直线；
2. **3-Way Merge（三方合并）**：在你开发期间，队友也往 `main` 提交了新功能，两边各自长出分叉。Git 会自动找到两人的**共同祖先（Merge Base）**，把两边相对于共同祖先的改动整合起来，并生成一个新的 **Merge Commit（拥有 2 个父节点）**。

```bash
# 1. 先切到“想接收改动的目标分支”！（方向别搞反！）
git switch main
# 2. 把 feat/login 合并进来（默认允许 Fast-Forward）
git merge feat/login
# 可选：强制保留分支合并弧线，方便以后整块回滚！
git merge --no-ff feat/login -m "merge: 合并登录功能"
# 3. 直观查看直线 vs 分叉菱形合并图
git log --oneline --graph --all
```

- **何时选 `--no-ff`？** 当一个功能分支包含 5–6 条细碎提交、未来上线出问题想一眼看出“这 5 条全属于登录功能”时，用 `--no-ff` 留一个合并节点，复盘极其清晰。
- **新手高频错**：想把 `feat/a` 合进 `main`，却忘了 `git switch main` 就直接在 `feat/a` 上执行 `git merge main`，结果把主干合进了自己分支。合并前默念：**“站进谁里，就吃进谁！”**
- **3 分钟动手小练**：新建 `feat/ff` 提交 1 次切回 `main` 用 `git merge feat/ff` 观察无 Merge Commit；再另建 `feat/noff` 用 `--no-ff` 合并，对比 `git log --oneline --graph` 图形差异。

### 第 8 课 `【核心必学】` 彻底不再怕合并冲突（Merge Conflict）：3 步拆弹法

> **大白话类比**：冲突不是 Git 坏了，也不是你闯了大祸！而是 Git 极其负责地举手暂停：“张三和李四**同时修改了同一个文件的同一行**，我没资格替你们瞎拍板，请人工裁决留哪边、或者两边都留下！”

当你看到 `CONFLICT (content): Merge conflict in config.ini` 时，**先深呼吸，打开那个文件**，你会看到三道极其醒目的路标：

```text
<<<<<<< HEAD
timeout = 30              # 这一段是【你当前所在分支】写的内容
=======
timeout = 60              # 这一段是【正在合并进来分支】写的内容
>>>>>>> feat/fast-api
```

- **标准 3 步无痛拆弹 SOP**：
  1. **人工裁决并彻底删干净三行标记！** 比如决定取折中值 `timeout = 45`（或保留其中一边），**务必把 `<<<<<<<`、`=======`、`>>>>>>>` 这 3 行标记删得一根不剩**（留一行在代码里程序直接语法报错）；
  2. **告诉 Git 已解决**：`git add config.ini`（先用 `git status` 确认还有没有其他 `UU` 冲突文件）；
  3. **完成合并提交**：`git commit`（保存编辑器里的默认合并说明即可）。
- **紧急后悔药（发现合错了方向）**：在还没 commit 前随时敲 **`git merge --abort`**，一秒钟干干净净退回合并前的安全状态。
- **工程提效工具**：用 VS Code 打开冲突文件，三道标记上方会自动出现 **`Accept Current / Accept Incoming / Accept Both`** 彩色按钮，点一下就能精准选择，不用肉眼删半天。
- **3 分钟动手小练**：在实验仓让 `main` 和 `feat/conflict` 同时修改 `README.md` 第 2 行，故意触发一次冲突，用 3 步法手动解决并 `git log --graph` 验收。

### 第 9 课 `【核心必学】` `git stash` 临时抽屉：代码写一半被叫去修紧急 Bug

真实职场天天上演这一幕：你正在 `feat/pay` 分支里改了 6 个文件，代码还满屏红波浪线跑不通；突然需要切去修复线上紧急故障时，**不要为了切分支而提交未完成的临时 commit。** 把半成品暂时塞进 Git 的 **临时抽屉 `stash`** 就行：

```bash
# -u 极其重要！连同【新建未跟踪文件】一起收进抽屉
git stash push -u -m "支付表单写到一半"
# 瞬间变干净！可以安心切分支修线上 Bug 了
git status
git switch main && git switch -c hotfix/home
# ...修好线上 Bug、测试、提交并合并回 main...
git switch feat/pay
# 查看抽屉清单（stash@{0}, stash@{1}...）
git stash list
# 取出最近 1 份改动并自动删掉这条抽屉记录
git stash pop
```

**预期输出（本机实跑节选）**：`Saved working directory and index state On feat/login: 支付表单写到一半` → `git stash list` 显示 `stash@{0}: On feat/login: 支付表单写到一半` → `git stash pop` 恢复改动并打印 `Dropped refs/stash@{0}`。

- **`pop` vs `apply` 的区别**：
  - `git stash pop`：恢复改动 **+ 同时删除抽屉记录**（日常最常用）；
  - `git stash apply stash@{0}`：恢复改动 **但保留抽屉备份**（更稳妥，确认没冲突后再手动 `git stash drop stash@{0}`）。
- **常见翻车与急救**：① 漏加 `-u`，新创建的 `.js`/`.py` 文件根本没被收进抽屉，带去 `hotfix` 分支造成污染；② 忘了给 `stash` 写 `-m "说明"`，抽屉攒了 6 份全叫 `WIP on main`，完全不知道哪份是啥！③ 注意 `git stash` 只属于**你本机**，不会随 `git push` 传到服务器。
- **3 分钟动手小练**：在实验仓改一行字不提交 → `git stash push -u -m "临时存档"` → `git status` 看是否干净 → `git stash pop` 确认改动完整回来。

### 第 10 课 `【进阶精通】` `git rebase` 变基：把杂乱提交整理成一条直线

> **大白话类比**：假设你基于 `main` 的第 2 次提交切出了 `feat/search` 分支，期间队友往 `main` 又推进了 3 次提交。
> - **`git merge`** 像把两条河流汇入一条河，保留所有历史分叉轨迹（真实记录发生顺序）；
> - **`git rebase main`** 像把你分支上的那 2 次提交**整体“剪切”下来，重新“粘贴播放”在最新 `main` 的最末尾！** 历史瞬间变成一条笔直干净的时间线。

```bash
git switch feat/search            # 1. 站在【你自己的私有功能分支】上！
git fetch origin                  # 2. 先拉取远程最新信息（不动你代码）
git rebase origin/main            # 3. 把你的提交重放到最新 main 的最顶端
# 如果中途出现冲突：逐个解决 -> git add 冲突文件 -> git rebase --continue
# 如果发现彻底乱套想悔棋：git rebase --abort 一秒回到变基前！
```

- **⚠️ 保命铁律（Git 黄金法则）**：**绝对不要对已经推送给队友、或多人共用的 `main` / `dev` 分支执行 `rebase`！** 因为 `rebase` 本质上是**创建一批全新的提交（哈希全变了）**，会重写公共历史，害得全组队友 `pull` 时全部撞车惨烈冲突。
- **记住口诀**：**公共主干用 `merge` 保真实，个人未合入分支用 `rebase` 保整洁。**
- **3 分钟动手小练**：在实验仓让 `main` 前进 1 次、`feat/rb` 前进 1 次，在 `feat/rb` 上运行 `git rebase main`，用 `git log --oneline --graph --all` 对比分叉是不是变成了一根直线。

### 第 11 课 `【进阶精通】` 交互式整理提交：`git rebase -i`（压缩废话提交）

写功能时我们习惯频繁小步提交保命，结果分支上难免攒出一串难看的记录：`wip`、`修个拼写`、`忘加分号`、`再试一次`。在发起 PR 给同事审查前，可以用 **`git rebase -i`（Interactive 交互式变基）** 把这 4 条碎提交优雅揉成 1 条清晰提交。

```bash
git rebase -i HEAD~4      # 打开最近 4 条提交的编辑清单（仅限本地未共享分支！）
```

编辑器里会出现类似清单（**注意顺序：最旧的提交在最上面！**）：
```text
pick a1b2c3d feat: 新增用户搜索接口骨架
pick d4e5f6g wip: 调试打印
pick h7i8j9k fix: 修错别字
pick m0n1o2p style: 调整缩进
```
改成下面这样保存退出：
```text
pick a1b2c3d feat: 新增用户搜索接口骨架
# squash（简写 s）：并入上一条并允许重写提交说明
squash d4e5f6g wip: 调试打印
# fixup（简写 f）：并入上一条并直接丢弃这条废话说明！
fixup h7i8j9k fix: 修错别字
fixup m0n1o2p style: 调整缩进
```

- **高频指令速记**：`pick`（保留不动）、`reword`（只改提交说明）、`squash`（合并进上一条并编辑说明）、`fixup`（默默并入上一条）、`drop`（删除整条提交，慎用）。
- **常见翻车**：如果 `rebase -i` 中途把顺序挪乱引发大面积冲突，直接执行 **`git rebase --abort` 完整取消并回到变基前状态**，重来即可。
- **3 分钟动手小练**：在个人测试分支连做 3 条 `echo >> README.md` 小提交，跑 `git rebase -i HEAD~3` 把后 2 条改成 `fixup`，用 `git log --oneline` 验收是不是只剩干净的 1 条。

## 阶段三：远程仓库、GitHub 团队协作与规范（第 12–16 课）

### 第 12 课 `【核心必学】` SSH 公私钥免密配置与 `clone / remote`

天天输账号密码既麻烦又容易被 GitHub 拒绝（GitHub 早已禁用普通登录密码直接推 HTTPS，必须用 Token 或 SSH）。**配置一次 SSH 公私钥，未来几年免密秒推**：

> **大白话类比**：**公钥（`.pub`）** 像你寄给银行保险箱的“锁头”，随便公开给 GitHub/GitLab 装上；**私钥（无 `.pub`）** 像只留在你钱包里的“唯一钥匙”，**打死绝不发给任何人、绝不上传网盘或仓库！**

```bash
# 生成现代高安全 ed25519 密钥对（一路回车即可，可设口令）
ssh-keygen -t ed25519 -C "you@example.com"
# 复制输出的整行 ssh-ed25519 AAA... 到 GitHub Settings -> SSH keys
cat ~/.ssh/id_ed25519.pub
# 验证连通：看到 "Hi 用户名! You've successfully authenticated" 即成功
ssh -T git@github.com

# 常用远程仓库操作
git clone git@github.com:user/repo.git
# 查看当前仓库绑定了哪些远程地址（默认叫 origin）
git remote -v
# 给本地新建的仓库绑上远程地址
git remote add origin git@github.com:u/r.git
```

- **常见翻车**：① 不小心把**不带 `.pub` 的私钥**贴到了 GitHub 甚至聊天群（立刻删除本地旧密钥重新生成并吊销）；② 公司内网防火墙屏蔽 22 端口导致 `Connection timed out`，可改用 GitHub 官方支持的 HTTPS + Personal Access Token（PAT）或 443 端口 SSH 配置（以官方 Docs 为准）。
- **3 分钟动手小练**：在你现有仓库运行 `git remote -v`，确认远程别名（`origin`）及拉取/推送地址是 SSH 还是 HTTPS。

### 第 13 课 `【核心必学】` `fetch` vs `pull` 与 `push`：每天早晚的团队同步姿势

多人协作每天开工第一件事和收工最后一件事，分清 **`fetch`** 和 **`pull`** 能帮你避开 80% 莫名其妙的覆盖惊吓：

| 命令 | 底层干了什么 | 是否自动改动你的当前工作区/分支 | 安全性 |
| :--- | :--- | :--- | :--- |
| **`git fetch origin`** | 只把远程最新提交下载到 `.git` 里的 `origin/main` 指针 | **否！绝不偷偷动你正在写的代码！** | 最安全，强烈推荐先看再合 |
| **`git pull`** | 等价于 `git fetch` + `git merge`（若设 `pull.rebase true` 则是 `fetch` + `rebase`） | **是！直接尝试并入你当前分支** | 方便，但建议工作区干净时执行 |
| **`git push -u origin feat/x`** | 把本地分支提交推上去，`-u` 建立长期上下游跟踪关系 | 改变远程分支 | **首次推送新分支必带 `-u`**，之后只需 `git push` |

- **标准开工同步姿势**：
  ```bash
  git status                          # 确保本地干净（有半成品先 stash）
  git fetch origin                    # 拉取最新远程状态
  git log --oneline HEAD..origin/main # 偷看一眼队友刚合了哪几条提交。
  git pull                            # 安心合并到本地
  ```
- **为什么 `git push` 被拒绝报 `rejected (non-fast-forward)`？** 因为队友在你推之前先一步推了新代码到同一个分支！**不要盲目执行 `--force`。** 先执行 `git pull` 把队友改动整合下来（如有冲突解决之），确认无误后再 `git push`。
- **3 分钟动手小练**：对照上表用一句话向自己复述：`fetch` 和 `pull` 最核心的区别是什么？

### 第 14 课 `【核心必学】` Pull Request（PR / MR）与 Code Review 实战流程

正规软件团队里，哪怕是技术总监也**严禁直接往 `main` 分支 `git push`！**（通过 GitHub Branch Protection / GitLab Protected Branch 直接锁死）行业标准 **PR（Pull Request，GitLab 叫 MR Merge Request）协作 6 步闭环**：

1. **同步最新主干并切新分支**：`git switch main && git pull && git switch -c feat/export-csv`；
2. **小步多次规范提交**：每个 commit 只干一件事，跑通本地构建/检查；
3. **推送分支**：`git push -u origin feat/export-csv`；
4. **打开网页提 PR / MR**：清晰写明 **① 改了什么（背景/问题）② 怎么验证的（截图/命令）③ 有无风险/回滚方案**；
5. **等自动 CI 门禁变绿 + 同事 Code Review**：如果同事留评指出某处边界 bug，**不要关掉重提 PR！** 直接在本地同一个 `feat/export-csv` 分支继续修改、commit 并 `git push`，网页 PR 会自动刷新更新。
6. **审批通过后合并并清理**：点击合并（团队常选 `Squash and merge` 保持主干一条功能一个 commit）→ 删除远程与本地已合并分支。

- **Code Review 沟通礼仪**：对事不对人！提意见多用“这里如果输入为空会不会空指针？建议加个判空”，而不是“你这代码写得真烂”。
- **3 分钟动手小练**：在心里写一份 4 行迷你 PR 描述模板（背景 / 改动 / 验证方式 / 影响范围），存进自己常用笔记里。

### 第 15 课 `【核心必学】` 分支策略选型：GitHub Flow vs Trunk-Based vs Git Flow

别照搬别人大厂的复杂流程折磨 3 人小团队！先看清 3 种主流分支模型各自适配的节奏：

| 模型 | 常驻分支 | 特点 | 最适合什么团队 |
| :--- | :--- | :--- | :--- |
| **GitHub Flow** | 仅 **`main`** | 简单高效：从 `main` 切短期分支 → PR → 合并即上线 | **90% 的个人项目、初创与互联网 SaaS 团队** |
| **Trunk-Based（主干开发）** | 仅 **`main`** | 分支存活极短（常 <1 天），配合 **Feature Flag 特性开关**灰度上线 | 高频日发版几十次、自动化测试极强的成熟工程团队 |
| **Git Flow** | `main` + `develop`（外加 `release` / `hotfix`） | 严谨分轨，适合同时维护 v1.x / v2.x 多个历史版本 | 传统按月/季发版客户端、嵌入式固件、政企交付 |

- **给新手的务实结论**：个人项目与大多数中小型团队 **直接选 GitHub Flow 就够了！** 只有当你真的需要同时给客户 A 维护 `v1.2`、给客户 B 开发 `v2.0` 时，才需要额外引入 `release/*` 分支。
- **常见翻车**：3 个人写一个小工具却硬套 Git Flow 建 5 类分支，结果每天光把 `hotfix` 合回 `develop` 和 `main` 就撞冲突撞到怀疑人生。
- **3 分钟动手小练**：判断你当前在做的项目属于上表哪一类，写出应该保留的常驻分支名。

### 第 16 课 `【核心必学】` 专业提交规范（Conventional Commits）与 `git tag` 发版打标

统一使用 **`<type>(<scope>): <简明中文或英文说明>`** 格式，不仅团队一眼能扫懂历史，还能配合自动化工具一键生成版本更新日志（`CHANGELOG.md`）。

| 前缀 Type | 什么时候用 | 示例 |
| :--- | :--- | :--- |
| `feat:` | 新增功能 | `feat(auth): 增加邮箱验证码登录` |
| `fix:` | 修复 Bug | `fix(cart): 修复金额浮点精度丢失` |
| `docs:` | 仅修改文档/注释 | `docs: 补充本地启动环境变量说明` |
| `refactor:` | 重构代码（不改业务行为） | `refactor(api): 抽离统一错误响应函数` |
| `perf:` | 性能优化 | `perf(sql): 为订单用户 ID 补充联合索引` |
| `test:` | 补充/修改测试 | `test: 增加优惠券边界用例` |
| `chore:` | 构建/依赖/杂项调整 | `chore: 升级 ESLint 配置` |

- **正式发版务必打语义化版本标签（SemVer：`主版本.次版本.修订号`）**：
  ```bash
  # -a 创建带作者/时间/说明的附注标签（推荐）
  git tag -a v1.0.0 -m "首个正式稳定发布版"
  git tag -l "v1.*"
  # push 默认不推标签！必须显式推送
  git push origin v1.0.0
  # 临时切到历史版本查阅（会进入 detached HEAD，查看完切回 main）
  git checkout v1.0.0
  ```
- **3 分钟动手小练**：把你以前写过的 3 条含糊提交信息（如 `update`、`改bug`、`搞定了`），按 `<type>(<scope>): <简述>` 格式改写一遍。

## 阶段四：翻车急救大师与底层原理深入（第 17–24 课）

### 第 17 课 `【核心必学】` 互动工具——Git 翻车场景急救与安全命令推演器

记不住 `restore`、`reset`、`revert`、`reflog`、`stash` 到底什么时候用哪一个？别死背！直接在下方互动推演器里**点选你遇到的真实常见问题**，立刻看到最稳妥的实战救火命令与红线警告：

<!-- WIDGET:git_rescue_sim -->

- **日常急救黄金判断顺序（先问 2 个问题再敲回车！）**：
  1. **这份改动有没有 `commit`？** 没提交 → 工作区用 `git restore`，暂存区用 `git restore --staged`；
  2. **已经 `commit` 了，有没有 `push` 到多人共享分支？** 已推共享 → **唯一正路是 `git revert`**；仅在自己本地未共享 → 才可考虑 `reset` 或 `rebase -i`。
- **3 分钟动手小练**：在上方互动器里分别点击至少 3 个翻车场景（未提交改烂 / 已推公共分支 / `reset --hard` 误删），对比每个场景“能救”与“高危禁区”。

### 第 18 课 `【核心必学】` `reset` 三档位（`soft / mixed / hard`）与 `revert` 生死区别

彻底搞懂回退命令的四象限，从此敲回退手不再抖：

| 命令 | 移动分支指针 `HEAD` | 保留暂存区（已 `add`） | 保留工作区改动 | 适用场景与安全等级 |
| :--- | :---: | :---: | :---: | :--- |
| **`git reset --soft HEAD~1`** | ✅ 退 1 步 | ✅ 保留 | ✅ 保留 | 刚提交完发现漏改一行/信息写错，撤回后直接重 commit（**极安全**） |
| **`git reset --mixed HEAD~1`** | ✅ 退 1 步 | ❌ 清空回工作区 | ✅ 保留 | 默认档！想重新筛选哪些文件该 `add`（**较安全**） |
| **`git reset --hard HEAD~1`** | ✅ 退 1 步 | ❌ 清空 | **💥 彻底丢弃！** | 确定彻底不要这段改动（**高危！未 commit 改动丢了救不回！**） |
| **`git revert <hash>`** | ➡️ 前进新建反向提交 | 安全 | 安全 | **已 push 到共享分支的唯一正路回滚！** |

```bash
# 场景 A：刚 commit 完发现少加了 1 个文件，又不想多一条 commit
git add forgotten.txt
git commit --amend --no-edit     # 无痛并入刚刚那条未推送的 commit！

# 场景 B：已经 push 到 main 的某条 commit 导致线上报错
# 新增一条“反向抵消”的提交，历史完全安全可追溯！
git revert abc1234
# 正常推送，不需要任何 --force！
git push origin main
```

- **生死提醒**：`git revert` 是“写一笔红字冲账发票”，`git reset --hard` 是“直接撕掉账本最后一页”——团队共享账本绝对不能撕页！
- **3 分钟动手小练**：在实验仓先后体验一次 `reset --soft HEAD~1` 和一次 `revert HEAD`，每次执行后都敲 `git status` 和 `git log --oneline -3` 观察差别。

### 第 19 课 `【进阶精通】` `git reflog` 后悔药：只要 `commit` 过，99% 都能起死回生

哪怕你手滑敲了 **`git reset --hard HEAD~3`**、甚至误删了一个还没合并的分支（`git branch -D feat/important`），先**绝对不要删 `.git` 文件夹、也不要立刻关机绝望！** Git 会在本机 `.git/logs/HEAD` 里默默记录你最近一段时间（默认可达数十天）的每一次指针移动。

```bash
git reflog -n 10                         # 查看 HEAD 的真实移动黑匣子日志
# 输出示例：
# 3a1eceb HEAD@{0}: reset: moving to HEAD~2   <- 刚才闯祸那一步
# 9f8e7d6 HEAD@{1}: commit: feat: 完成核心模块 <- 闯祸前活生生的提交哈希！
# ...

# 最稳妥的救回姿势：在事故前哈希上【新建抢救分支】，绝不二次乱覆盖！
git switch -c rescue/from-reflog 9f8e7d6
git log --oneline -3                     # 亲眼确认失踪的代码全部满血复活！
```

- **唯一连 `reflog` 都救不了的盲区是什么？**
  - **从未执行过 `git commit` 的工作区改动！** 如果你改了一下午连 `add/commit` 都没做就敲了 `git reset --hard`，或者删了未跟踪文件（`git clean -fd`），Git 根本没给它建过档案——所以实战反复叮嘱：**完成一个小段落就随手 commit！**
- **提醒**：`reflog` 只存在你**自己本机电脑**上，不会随仓库推给同事；如果长期不引用，超过 GC 垃圾回收期（通常默认 30–90 天）才会被清理。
- **3 分钟动手小练**：在实验仓提交 1 条新内容 → 记下文字 → 故意敲 `git reset --hard HEAD~1` 让它“消失” → 敲 `git reflog` 找出哈希并用 `git switch -c rescue <hash>` 亲手救回。

### 第 20 课 `【进阶精通】` `git cherry-pick` 精准摘樱桃 & `git bisect` 二分抓虫神技

两个一旦用上就让人直呼“Git 太优雅了”的实战绝活：

1. **`git cherry-pick <hash>`（只抄 1 条修复，不要整棵树）**：开发分支 `dev` 上攒了 20 条还没测完的新功能，其中**只有 1 条 `fix: 紧急修复订单算错`**需要立刻上线到 `main`：
   ```bash
   git switch main
   # 把这一条修复单独精准复制到 main 顶端！（若冲突一样 3 步法解决）
   git cherry-pick 8a4b2c1
   ```
2. **`git bisect`（100 次提交里 7 步精准揪出 Bug 元凶）**：上个月 `v1.0.0` 好好的，今天跑挂了，中间隔了 **128 次提交**——难道要一个个 checkout 测 128 遍？用二分查找只需测 **`7` 次（log₂ 128 = 7）！**
   ```bash
   git bisect start
   git bisect bad                  # 告诉 Git：当前最新版是坏的
   git bisect good v1.0.0          # 告诉 Git：v1.0.0 当时确定是好的
   # Git 会自动切到正中间那次提交！你跑一下测试/复现：
   git bisect bad                  # 如果依然复现 Bug，就敲 bad
   # 或 git bisect good            # 如果正常通过，就敲 good
   # 重复 6–7 次，Git 直接打印出精确元凶提交哈希。
   git bisect reset                # 定位完成后务必复位回原分支
   ```

- **高阶加分**：如果你的 Bug 能用一条命令判定（退出码 0 正常 / 非 0 失败），甚至可以运行 **`git bisect run python check_bug.py`** 全自动挂机抓虫。
- **3 分钟动手小练**：在心里算一笔账：如果有 **1,024** 次提交，`git bisect` 最多只需要测试几次就能锁定元凶？（答案：10 次）

### 第 21 课 `【进阶精通】` `git worktree` 多分支同时开工 & Git LFS 大文件治理

1. **`git worktree`（同时开两个分支窗口，告别来回 `stash`）**：当你正在 `feat/big-ui` 跑着超慢的编译或大测试，突然需要切去修 `main` 的紧急 Bug——用 `worktree` **直接把另一个分支检出到隔壁文件夹**，两个目录共享同一个 `.git` 历史库，各自互不打扰。
   ```bash
   git worktree add ../hotfix-dir main   # 在上一级建隔壁目录并检出 main 分支
   # 去 ../hotfix-dir 修完 Bug 提交合并后：
   git worktree remove ../hotfix-dir     # 干干净净撤掉临时工作树目录
   git worktree list                     # 查看当前挂载了哪些工作树
   ```
   *(限制：同一分支不能同时被两个 worktree 检出)*
2. **Git 大文件治理与 Git LFS**：Git 每次对二进制大文件（如 200 MB 视频、PSD、AI 模型权重 `.safetensors`、数据库导出）哪怕改 1 字节，都会存下整份副本导致 `.git` 体积瞬间爆炸到几十 GB！
   - **正确做法**：① 绝大多数生成物/视频/模型权重**直接写进 `.gitignore`**，改放云盘 / S3 / MinIO；② 确实需要随代码版本跟踪的少量素材，采用 **[Git LFS](https://git-lfs.com/)**（只把轻量文本指针放进 Git 仓库，真二进制放对象存储）。
- **3 分钟动手小练**：检查你常用仓库下 `.git` 目录大小（macOS/Linux `du -sh .git`，PowerShell 看属性），如果超过几百 MB，查查是不是误交进了大视频或压缩包。

### 第 22 课 `【进阶精通】` 打开 `.git` 黑盒：Blob / Tree / Commit 与 SHA-1 内容寻址

懂一点底层模型，你以后遇到任何怪异报错都不会盲猜！Git 之所以快如闪电、防篡改且绝不轻易丢数据，是因为 **`.git/objects/` 本质上是一个以内容哈希为 Key 的不可变对象数据库**：

| 对象类型 | 存了什么 | 没存什么 / 核心洞察 |
| :--- | :--- | :--- |
| **`Blob`** | 纯文件内容字节（压缩后） | **不存文件名！** 两个不同目录里内容完全一样的文件共用同一个 Blob。 |
| **`Tree`** | 目录结构（权限 + 类型 + 哈希 + 文件名/子目录名） | 像文件夹清单，把名字和 Blob 串起来 |
| **`Commit`** | 根 `Tree` 哈希 + **父 `Commit` 哈希** + 作者/时间戳 + 提交说明 | 每次 commit 构成一条不可篡改的**有向无环图（DAG）** |

```bash
# 查看对象类型 -> 输出：commit
git cat-file -t HEAD
# 亲眼拆开最新 Commit 里面装了什么！（tree / parent / author / message）
git cat-file -p HEAD
# 查看根 Tree 里记录了哪些文件与 Blob 哈希
git ls-tree HEAD
```

**预期输出（本机实跑节选）**：

```text
commit
tree 659a2ccb793f97e2097a6c6063e991567ddd4c77
parent 3f699975684e03832a03cd7d0fe5dfd854e5e682
author Demo <demo@example.com> 1798599407 +0800
committer Demo <demo@example.com> 1798599407 +0800

docs: 追加第一天学习记录
100644 blob 62c5fc15c47ee5492d1debc6d5c45f8bb6b37e2b	README.md
```

- **为什么改了半年前一条旧提交，后面所有提交哈希全变了？**
  - 因为每个 Commit 的哈希由它的内容**包含父 Commit 哈希**一起计算得出！只要改了祖先任意一字节，祖先哈希变了，它所有子孙的 `parent` 字段跟着全变——这也从数学上解释了**为什么不要对共享公共分支执行 `rebase`。**
- **3 分钟动手小练**：在实验仓执行 `git cat-file -p HEAD`，亲眼看看 `tree` 和 `parent` 这两行真实输出。

### 第 23 课 `【进阶精通】` Git Hooks 自动化防线：提交前自动拦密钥与低级错

靠人脑“每次提交前记得别传密码和格式错误代码”早晚会失手；真正靠谱的团队把规矩写进 **Git Hooks（钩子脚本）**——在 `git commit` 真正落盘之前，让电脑自动替你把关。

- **常见关键钩子时机**：
  - `pre-commit`：提交前自动运行代码格式化、Lint 与**密钥扫描（如 `gitleaks`）**，不合格直接拦截提交。
  - `commit-msg`：校验提交信息是否符合 `feat:/fix:/docs:` 规范；
  - `pre-push`：推送前自动跑关键检查或构建门禁。
- **跨团队同步最佳实践**：本地 `.git/hooks/` **不会随 `git push` 共享给队友！** 实际工程里通常使用 **[pre-commit](https://pre-commit.com/)**（Python/通用）或 **Husky + lint-staged**（Node/前端）把钩子配置放进仓库根目录受版本管理：

```yaml
# .pre-commit-config.yaml（配置后全员运行一次 pre-commit install 即生效）
repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.21.2
    hooks:
      # 每次 git commit 自动扫描有没有硬编码的 API Key / 私钥
      - id: gitleaks
```

- **提醒**：虽然 `git commit --no-verify` 能临时跳过钩子，但**严禁把它当成绕过安全检查的坏习惯**；服务端 CI 也必须再挂一层相同安全扫描兜底！
- **3 分钟动手小练**：查看实验仓 `.git/hooks/` 目录，看看 Git 默认放了哪些 `.sample` 示例钩子文件。

### 第 24 课 `【进阶精通】` 独立演练一次完整的“多人协作 + 冲突化解 + 事故回滚”闭环

不敲完闭环不算学会！花 **15 分钟** 在一个**全新空目录（绝不拿生产项目练）**里一口气走通以下 **6 个通关动作**，每一步都敲 `git status` 和 `git log --oneline --graph --all` 核对结果：

1. **规范建仓**：`mkdir git-final-lab && cd git-final-lab && git init -b main`，写好 `.gitignore`（屏蔽 `.env` 和 `*.log`），创建 `app.txt` 与伪 `.env`，确认 `git status` 看不到 `.env` 后完成首次规范提交 `chore: 初始化项目与忽略清单`；
2. **双分支并行制造冲突**：从 `main` 切 `feat/a` 改 `app.txt` 第 1 行提交；切回 `main` 再切 `feat/b` 改 `app.txt` **同一行**提交；
3. **合并并拆弹冲突**：回 `main` 依次合并 `feat/a`（Fast-Forward）与 `feat/b`（触发 `CONFLICT`），手动融合两行内容、**删净三行冲突标记** → `git add` → `git commit`；
4. **演练 `stash` 插单**：改 `app.txt` 不提交 → `git stash push -u -m "临时改一半"` → 验证 `git status` 干净 → `git stash pop` 恢复；
5. **演练安全回滚 `revert`**：对最新 1 条功能提交执行 `git revert --no-edit HEAD`，确认新增了反向提交而非抹掉历史；
6. **演练 `reflog` 起死回生**：故意执行 `git reset --hard HEAD~2`，立刻敲 `git reflog -n 6` 找到事故前哈希并用 `git switch -c rescue/final <hash>` 无损救回。

- **毕业验收标准**：走完上面 6 步且全程没有误删 `.git` 或留下 `<<<<<<<` 标记，你已经稳稳超越绝大多数只会 `add / commit / push` 三板斧的开发者。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：在本机自建 Git 练习仓库，跑通分支冲突解决、`revert` 回退与 `reflog` 找回误删提交。

**Lv1｜零基础最小版（10 分钟跑通）**

最低版本：`Git 2.40+`（Windows 用 Git for Windows，macOS/Linux 用包管理器官方版本）。

建目录（exact 命令）：

```bash
mkdir -p git-lab && cd git-lab
```

完整代码 `git_min.sh`：初始化仓库、制造并解决冲突、回退提交、输出审计记录。

```bash
#!/usr/bin/env bash
set -euo pipefail

repo="practice"
mkdir -p "$repo"
cd "$repo"

# 本地身份只用于练习仓库，不写全局配置，也不使用真实邮箱
git init -b main
git config user.name "Lab Learner"
git config user.email "lab@example.invalid"

printf 'limit = 5\n' > policy.txt
git add policy.txt
git commit -m "chore: initial limit"

# 两个分支改同一行，故意制造可复现冲突
git switch -c feature/policy
printf 'limit = 20\n' > policy.txt
git commit -am "feat: raise feature limit"
git switch main
printf 'limit = 10\n' > policy.txt
git commit -am "fix: set main limit"

if git merge --no-edit feature/policy; then
  echo "预期出现冲突" >&2
  exit 1
fi

# 人工决策后写回合并结果，并留下清晰合并提交
printf 'limit = 10\n' > policy.txt
git add policy.txt
git commit -m "merge: keep main limit after review"

# 普通提交可安全 revert，不重写共享历史
printf 'reviewed_by = "lab"\n' >> policy.txt
git add policy.txt
git commit -m "docs: record lab review"
git revert --no-edit HEAD
git log --oneline --graph -n 4
git reflog -n 4
git fsck --full
```

运行命令与预期输出：

```bash
chmod +x git_min.sh && bash git_min.sh
```

```text
CONFLICT (content): Merge conflict in policy.txt
Automatic merge failed; fix conflicts and then commit the result.
[main 5a67455] Revert "docs: record lab review"
* 5a67455 Revert "docs: record lab review"
* 486fda8 docs: record lab review
```

真实报错：未设置身份直接 `git commit` 会出现 `Author identity unknown` 与 `fatal: unable to auto-detect email address`。修法：在练习仓库执行 `git config --local user.name "Lab Learner" && git config --local user.email "lab@example.invalid"`。

**Lv2｜进阶升级（正规大厂目录结构）**

```text
team-repo/
├── .githooks/pre-commit       # 本地门禁：冲突标记、密钥与空白检查
├── .github/workflows/ci.yml   # 受保护分支执行同一套检查
├── docs/adr/                  # 关键决策记录，含替代方案
├── scripts/release.sh         # 打附注标签并输出可回滚 SHA
├── src/                       # 业务源码
└── tests/                     # 单元与集成测试
```

关键增量 `.githooks/pre-commit`：拦截冲突标记、超大文件与疑似密钥，且不修改暂存内容。

```bash
#!/usr/bin/env bash
set -euo pipefail

# 只检查已暂存差异；--cached 防止把工作区未审内容混入
if git diff --cached --check >/dev/null 2>&1; then
  echo "whitespace=ok"
else
  echo "发现行尾空格或冲突标记，请先修复" >&2
  exit 1
fi

files="$(git diff --cached --name-only --diff-filter=ACMR)"
if git diff --cached --unified=0 |
  grep -E '^\+(<<<<<<<|=======|>>>>>>>)' >/dev/null; then
  echo "conflict_marker=found" >&2
  exit 1
fi

# 逐个检查暂存文件字节数，防止大文件把仓库和后续克隆拖慢
while IFS= read -r file; do
  [[ -n "$file" ]] || continue
  # 从暂存对象读取大小，避免工作区在暂存后变化造成误判
  bytes="$(git cat-file -s ":$file")"
  if (( bytes > 5 * 1024 * 1024 )); then
    echo "large_file=$file bytes=$bytes" >&2
    exit 1
  fi
done <<< "$files"

# 仅做防御性提示：真正吊销仍由密钥平台与安全响应执行
if git diff --cached --unified=0 |
  grep -E '^\+.*(BEGIN (RSA|OPENSSH|EC) PRIVATE KEY|ghp_[A-Za-z0-9]{20,})' >/dev/null; then
  echo "secret_like_content=blocked" >&2
  exit 1
fi

echo "precommit=PASS files=$(printf '%s\n' "$files" | sed '/^$/d' | wc -l | tr -d ' ')"
```

启用与预期输出：

```bash
git config core.hooksPath .githooks
git add . && git commit -m "feat: add guarded pre-commit hook"
```

```text
whitespace=ok
precommit=PASS files=3
```

**Lv3｜准上线加固（Production Readiness Gate）**

- **密钥隔离**：真实令牌、SSH 私钥、`.env` 永不入库；示例只写 `REPLACE_WITH_*` 并使用 `.gitignore`，泄露后先吊销轮换再清理历史。
- **审计与追踪**：提交使用签名和 Conventional Commits；CI 记录 `run_id`、操作者、源 SHA 与执行命令，日志隐去令牌和个人邮箱。
- **稳定性与停机**：共享分支不 `reset --hard`、不强制推送；回滚优先 `git revert`，发布标签不可移动，合并前 rebase 演练并保留原 SHA。
- **安全边界**：受保护分支要求 2 人审批与必需状态检查；CI 最小权限 `contents: read`，外部 Action 固定完整提交 SHA。
- **交付与回滚**：CI 跑 `git diff --check`、单测与密钥扫描；发布保留附注标签、清单哈希和上一版 SHA，回滚不重写历史。
- **验收**：①注入冲突标记和模拟密钥后提交 100% 被钩子拒绝；②删除分支后可凭 `reflog` 定位并恢复提交，`git fsck --full` 为 0 错误。
- **简历**：示例写法（按演练日志替换数值）：为 8 人团队落地 Git 钩子与发布门禁，在 3 次演练中拦截 7 个问题提交，事故恢复演练 100% 找回指定 SHA。

## 附录
### 附录：速查表与自查清单（合并）

#### 附录 A Git 日常高频命令一页纸速查表
| 任务 | 推荐命令 |
| --- | --- |
| 看状态 / 看改动 | `git status` · `git diff` · `git diff --staged` |
| 暂存与提交 | `git add <file>` · `git commit -m "feat: ..."` |
| 分支切换与合并 | `git switch -c feat/x` · `git switch main` · `git merge feat/x` |
| 同步远程 | `git fetch` · `git pull --rebase` · `git push -u origin <branch>` |
| 暂存抽屉 | `git stash -u` · `git stash list` · `git stash pop` |
| 撤回与救火 | `git restore <file>` · `git revert <hash>` · `git reflog` |

#### 附录 B 新手最易踩的 5 大致命雷区
1. **在公共分支强推（`git push --force`）**：如需强制更新自己的私有 PR 分支，也请用更安全的 `git push --force-with-lease`。
2. **把 `node_modules` / `.venv` / `.env` 交进仓库**：建仓第一秒先写 `.gitignore`。
3. **直接 `git add .` 不看 `git status`**：永远先核对有哪些文件将被提交。
4. **几周不 commit 憋大招**：写完一个小功能点就提交，小步快跑才有退路。
5. **用 `git reset --hard` 回滚已经推上去的公共代码**：已推送公共分支一律用 `git revert`。

### 附录 C：可运行阶梯实验与验收指南（含失败路径）

#### C1 诚实证据边界声明

- 本附录的 Git 命令是**在临时目录用本机真实 git（git version 2.53.0.windows.3）实跑**出的真实输出（2026-12-27）；**跑完整个临时目录已删，绝不留在你的仓库里**。你的 commit hash、行号会不同（正常）。Git 版本不同输出可能略有差异，以 `git help` 为准。
- 本附录**不是在你的项目仓库里跑**：请自己新建一个空临时目录照着做（`mkdir git-lab; cd git-lab; git init -b main`），不要拿正在做的项目练 `reset --hard`。大白话、零基础可抄。
- 全程没有 push。**已推送的共享分支绝不要 `push --force`**（会覆盖别人的提交）；更多以官方 Git 文档为准。

#### C2 阶梯实验（4 个递进：最小闭环 → 冲突 → 三类撤销 → reflog/.env）

**实验 1：从 `git init` → add → commit → status / log 最小闭环**

```powershell
mkdir git-lab; cd git-lab
git init -b main
Set-Content README.md '# Git 入门'
git status --short                        # ?? README.md（未跟踪）
git add README.md
git status --short                        # A  README.md（已暂存）
git commit -m "初始提交：添加 README"
Add-Content README.md '第二行'; git add README.md
git commit -m "第二课：追加一行"
git log --oneline --graph --all
```
**预期输出（本机实跑节选）**：`Initialized empty Git repository in .../.git/` → `?? README.md` → `A  README.md` → `[main (root-commit) 26e6c13] 初始提交：添加 README` → `[main e12c7db] 第二课：追加一行` → 两行图 `* e12c7db 第二课：追加一行 / * 26e6c13 初始提交：添加 README`。
**失败路径**：忘 `git init` 就 commit → `not a git repository`；文件没 add 就 commit → 空提交；写错文件名 → 什么都没提交。先 `git status` 看清“问号 vs A”。

**实验 2：分支冲突制造与手动解决（看 `<<<<<<<` / `=======` / `>>>>>>>`）**

```powershell
git switch -c feature
# 把 README 的“第二行”改成“这行将被 feature 改” → add → commit
git switch main
# 把同一行改成“这行将被 main 改” → add → commit
git merge feature                         # 触发冲突！
git status --short                        # UU README.md (both modified)
Get-Content README.md                     # 查看冲突标记
# 标记：<<<<<<< HEAD / ... / ======= / ... / >>>>>>> feature
# 手动改成想要的结果 → git add → git commit -m "解决冲突"
```
**预期输出（实跑）**：`Auto-merging README.md`、`CONFLICT (content): Merge conflict in README.md`、`Automatic merge failed; fix conflicts and then commit the result.`；`git status --short` 显示 `UU README.md`；文件里 `<<<<<<< HEAD`（你的当前分支）→`=======`→`>>>>>>> feature`（对方）。解决后 `git log --oneline --graph --all` 出现菱形 merge 行。
**失败路径**：只看冲突慌/直接 `git merge --abort` 放弃 → 先打开文件找三行标记；**必须删掉标记行**、留下合并后内容 → `git add` → commit；漏删 `=======` 会留在源码里。

**实验 3：三类常见撤销对照——未 add `restore`；已 add `restore --staged`；已 commit `revert` vs `reset`**

| 场景 | 命令（在 temp 实跑） | 差异 / 红线 |
|---|---|---|
| 未 add 的工作区改动 | `git status --short` 是 ` M README.md` → `git restore README.md` → 状态变干净 | 只丢工作区改动，安全 |
| 已 add（暂存） | `git status --short` 是 `M  README.md` → `git restore --staged README.md` → 变 ` M README.md` | 退暂存，不改文件内容 |
| 已 commit，想反向抵消 | `git revert --no-edit HEAD` → `[main 46b27f2] Revert "待撤销的提交"`（新增反向提交） | **不改历史，已推送也能安全用** |
| 已 commit，本地只回退指针 | `git reset --hard HEAD~1` → `HEAD is now at 3a1eceb 待撤销的提交` | **重写历史**，别在共享已推送分支用；**严禁 push --force** |

**实跑输出**：` M README.md`（未 add）→`git restore` 后空；`M  README.md`→`git restore --staged`→` M README.md`；`git revert` 新 commit `46b27f2 Revert "待撤销的提交"`。**红线**：`reset --hard` 会丢未提交修改；共享分支已 push 后又 `push --force` 会覆盖别人的提交 → 用 `revert`；必须先把本地工作区保管好。

**实验 4：`reflog` 找回误删提交 + `.gitignore` 误提交 `.env` 密钥处置红线**

```powershell
# 模拟误删最后一个提交 → HEAD is now at 3a1eceb 待撤销的提交
git reset --hard HEAD~1
git reflog -4
# 3a1eceb HEAD@{0}: reset: moving to HEAD~1
# 46b27f2 HEAD@{1}: revert: Revert "待撤销的提交"
# 3a1eceb HEAD@{2}: commit: 待撤销的提交
# 按 reflog 找回 → 回到 46b27f2 Revert ...
git reset --hard 'HEAD@{1}'
git log --oneline -1
```
**实跑输出**：`git reflog -4` 能看到被删 commit 的 `HEAD@{1}`，`git reset --hard 'HEAD@{1}'` 后 `git log` 恢复。

**`.env` 误提交处置（实跑）**：
- 先执行 `git add -f .env` → commit `20a376f 误提交 .env` → `git rm --cached .env`（输出 `rm '.env'`）→ 写 `.gitignore` 含 `.env` → commit `d767598`。
- `git ls-files .env` 报 `error: pathspec '.env' did not match any file(s) known to git`。
- **关键红线**：`git rm --cached` 只从索引删，历史里明文还在（`git log --all -- .env` 还能看到）——**一旦推送，必须立刻轮换密钥（当作已泄露）；光删文件不够！** 永远不要把 `.env`/私钥提交进 Git。

#### C3 常见翻车排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
|---|---|---|---|
| `not a git repository` | 没 `git init`/目录错 | `pwd`、`git status` | `git init -b main` 在项目根 |
| commit 说 nothing to commit | 文件没 `git add` | `git status --short` 看 ?? | 先 add 再 commit |
| merge 报 CONFLICT (content) | 两边改了同一行 | 看文件 `<<<<<<< ======= >>>>>>>` | 删标记留最终文本→add→commit |
| `reset --hard` 后提交没了 | 指针被移走 | `git reflog` 有记录 | `git reset --hard HEAD@{n}` 找回 |
| force push 把同事提交弄没 | 已推送共享分支用了 push --force | `git log`/`git reflog` | 立刻告知；改 `git revert`，禁 force |
| `.env` 被 commit/push 了 | .gitignore 没写/已入库 | `git ls-files \| findstr .env` | `git rm --cached .env`+`.gitignore`，**立刻轮换密钥** |

#### C4 验收自测题（4 题，先答再看）

<details>
<summary>1. 从空目录到第一次 commit，最少哪几步？`git status --short` 的 ?? 和 A 是什么？</summary>
`git init -b main` → 写文件 → `git status`（?? 未跟踪）→ `git add`（A 已暂存）→ `git commit -m`。`??`=untracked 未跟踪；`A`=已暂存待提交；` M`=工作区改；`M `=暂存区改。
</details>

<details>
<summary>2. 合并冲突长什么样？怎么解决？</summary>

`CONFLICT (content): Merge conflict in README.md` / `UU README.md`；文件里有 `<<<<<<< HEAD`（当前分支）→ `=======` → `>>>>>>> feature`（对方）。

把三行标记删掉、留合并后的文本 → `git add README.md` → `git commit`。

</details>

<details>
<summary>3. 三类撤销各用什么命令？为什么共享分支禁 push --force？</summary>
未add：`git restore file`；已add：`git restore --staged file`（变回 M）；已commit：`git revert HEAD`（新增反向提交，可推）；`git reset --hard HEAD~1` 只本地重写历史，已推送共享分支用会覆盖别人 → **严禁 push --force**。
</details>

<details>
<summary>4. 误 reset 丢了 commit 怎么救？误提交 .env 后只 git rm --cached 够吗？</summary>
`git reflog -4` 找 `HEAD@{1}` → `git reset --hard HEAD@{1}` 找回。.env：`git rm --cached .env`+`.gitignore` 只清索引，历史还在；**一旦推送必须立刻轮换密钥**，并考虑历史清理/扫描。永远别把 .env/私钥进 Git。
</details>


#### R3 定向补强 · git-zero-to-pro

##### 反适用边界：什么时候不要用
Git 提交不是备份：误删分支、磁盘损坏与恶意改写需要远端副本和备份策略；Git 也不适合大量二进制录像、数据库文件或含密钥的配置，改用对象存储、制品库和秘密管理。已经共享的主干上不能随意 `reset --hard` 或强推改变历史，改用新提交与 revert。超大文件要事先用 LFS 或构建产物发布，历史一旦提交就很难靠删除当前文件变小。只有一个人临时草稿时不必强行做复杂分支策略，但提交信息仍要说明意图。

##### 官方工具清单
- **Git 官方文档与 `git help`**：核对提交图、merge/rebase、reflog 与 bisect；先读操作说明再强改。
- **`git status`/`diff --check`/测试命令**：提交前看工作区、空白错误和项目真实校验，不靠“文件保存了”。
- **`git bisect` 与可重复测试**：在已知好/坏提交间二分，测试需无外部副作用。
- **GitHub/GitLab 等官方保护与签名文档**：远端分支保护、审阅、签名只能提高追溯，不替代本地核对。

##### 学习方法：把每个 Git 命令对应到三棵树
先画工作区、暂存区、提交对象的差异，再执行 `add`、`restore`、`commit`、`switch`。假学习是死记 `reset` 三个参数却不知哪些已提交存在；应在自己创建的临时仓库用无害文本故意保存、暂存、切换和恢复，并用 `git log --graph` 核对。学习冲突时先命名两边意图，逐块保留或合并，再运行测试，而不是全选 ours。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 每次 `git commit` 前养成肌肉记忆先敲 `git status` 和 `git diff --staged`，肉眼扫描 5 秒就能把误提交的 `.env` 密码、临时日志和大压缩包死死拦在本地。
2. 公共分支（`main` / `dev`）已经推送的提交出 Bug，**永远用 `git revert`** 生成反向提交回滚；严禁在公共分支做 `rebase` 或 `push --force` 改写历史。
3. 遇到 `git reset --hard` 误删提交时，不要删除 `.git` 目录；只要之前 `commit` 过，立刻 `git reflog` 找到事故前哈希，`git switch -c rescue <hash>` 10 秒完整救回。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 最惨常见问题：把含生产 API Key 的 `.env` 直接 `git add .` 推上了 GitHub 公开仓库，以为删掉文件再 commit 一次就没事了（历史提交仍保留明文，公开后极易被自动脚本扫描盗用）。排查顺序：① 立刻去云平台吊销并重签该 Key；② 加入 `.gitignore` + `git rm --cached`；③ 用 `git filter-repo` 清洗历史。

### 三、随身工具箱与老手组合口诀
- Git 官方 CLI（配别名 `git lg` 彩色分支图）
- VS Code Git Graph / Diff 视图（可视化审阅冲突和逐行暂存 hunk）
- gitleaks / pre-commit（提交前自动拦截硬编码 API Key 与密码）

> **组合用法口诀**：建仓先写 .gitignore → 切 feat 分支小步提交 → 提交前 status/diff 核对 → PR 审查合并 → 线上出错一律 revert


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`PR`** | Pull Request | 合并请求：提交代码前请队友审查改动再合入主分支 |
| **`SSH`** | Secure Shell | 加密远程登录协议，运维安全连进 Linux 服务器敲命令 |
| **`MR`** | Merge Request | 合并请求（GitLab 里的 PR） |
| **`HTTPS`** | HTTP Secure | 加了 TLS 锁的加密网页协议，防窃听防篡改 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`SaaS`** | Software as a Service | 软件即服务：按月/年订阅的云端软件 |
| **`SVN`** | Apache Subversion | 集中式版本控制工具，代码统一存中央服务器 |
| **`SOP`** | Standard Operating Procedure | 标准作业程序：照着做不出错的书面操作清单 |
| **`S3`** | Simple Storage Service | 对象存储协议标准，用来存图片、视频和备份 |
| **`GC`** | Garbage Collection | 垃圾回收：自动清理无用内存，太频繁会卡顿 |
| **`DAG`** | Directed Acyclic Graph | 有向无环图：任务按依赖排开且不能形成死循环 |
| **`CLI`** | Command Line Interface | 命令行界面：在黑框/终端里敲指令操作电脑或工具 |
| **`CI/CD`** | Continuous Integration / Delivery | 自动化构建、测试、打包与发布流水线 |
| **`Git`** | Git | 分布式版本控制工具：记录代码历史、支持分支协作和回滚 |


### 精通级毕业验收项目与交付标准（Git 版本控制基础到团队协作与故障恢复（24 课 + 2 附录））

- **综合实战任务**：搭建一条包含回归用例、报告输出与失败截图/日志归档的自动化验证流程。核心检验术语：`PR`、`SSH`、`MR`、`HTTPS`。
- **安全与边界红线**：版本控制禁提交密钥与大临时产物，留清 README 复现步骤。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 能稳定区分“真实业务缺陷”与“脆弱用例/环境抖动” | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 盲目堆一堆依赖固定 `sleep` 的脆测试，失败了没人信 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |

## 专题精修：Git 分支、远程与恢复的关键判据与可复现验收

### 现行基线

- 以 Git 2.23+ 现代命令为教学主线：switch/restore、main、ed25519 与 Fine-grained PAT。

### 版本与高风险纠偏

- Ubuntu/Debian 用 sudo apt install git；现代命令主讲 git switch 与 git restore，checkout/reset 只作兼容解释并默认使用 main。
- git diff a.txt b.txt 会分别比较两个文件相对暂存区的改动；任意两文件对比用 git diff --no-index a.txt b.txt。
- 合并冲突解决后先 git add，再直接 git commit；合并期间给 commit 传路径会报 fatal: cannot do a partial commit during a merge。
- 删除已合并分支用 git branch -d，仅确认放弃未合并历史才用 -D；误操作先查 reflog，不用盲目 reset --hard。
- GitHub 密码登录已废弃；HTTPS 用最小权限、设过期时间的 Fine-grained PAT，禁止 Classic PAT 全权限，令牌不进仓库或日志。
- SSH 可管理多账号：ssh-keygen -t ed25519 并为每个 Host 配 ~/.ssh/config 与 IdentityFile，不再说 SSH 只能单账号。
- clone 已自动创建 origin；remote 属于仓库级配置。项目根 .gitignore 随库共享，全局 core.excludesfile 使用正斜杠并位于用户目录。
- IDEA 状态色：红=未跟踪、绿=已暂存新增、蓝=已修改；冲突用三栏合并，不凭颜色猜状态。
- GitFlow 的分支名是 develop；--no-ff 保留拓扑、--squash 压成单提交、rebase 重写为线性历史，适用边界不能混讲。
- 把文件四种状态画成 Untracked→Staged→Unmodified→Modified；操作前后用 status/diff 验证。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| switch | restore | switch 只管理分支切换，restore 处理工作区或暂存区文件恢复 | 职责分开可减少 checkout 的双重误操作 |
| --no-ff | --squash | no-ff 保留分支拓扑合并提交，squash 把若干提交聚成一个线性结果 | 审计拓扑与整洁历史按团队政策选择 |
| merge | rebase | merge 保留真实分叉结构，rebase 重放提交改写父链和哈希 | 已共享历史不做无协调的重写 |
| git diff | --no-index | 普通 diff 对照提交/工作区/索引，--no-index 可直接比较两个路径 | 排查误用先写出命令比较的两个对象 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| Git | distributed version control system | 每个克隆都含完整提交历史 |
| index | staging area | 下一次提交的候选快照 |
| origin | default remote name | clone 时自动配置的远程别名 |
| reflog | reference log | 本地引用移动历史与恢复线索 |
| PAT | Personal Access Token | 最小权限、可过期的远程认证凭据 |
| Fast-forward | linear ref movement | 目标提交是当前提交祖先时仅移动引用 |

### 最小验证命令

```bash
git switch -c feature/demo
# 预期：创建并切换到新分支
git diff --no-index a.txt b.txt
# 预期：按文件比较 a.txt 与 b.txt
git reflog -5
# 预期：显示最近引用移动，为误操作恢复提供线索
```

### 操作顺序与通过证据

1. **恢复文件**：用 git restore 与 git restore --staged 分别处理工作区与暂存区 通过证据：git status 显示目标区域恢复
2. **解决合并冲突**：编辑冲突文件，git add 标记已解决，然后直接 git commit 不带文件名 通过证据：merge 提交成功且包含完整冲突解决
3. **远程认证**：生成 ed25519 并用 ~/.ssh/config 管理账号，或创建最小权限 Fine-grained PAT 通过证据：ssh -T 或受保护推送成功，不在仓库出现令牌

### 结构、内存与执行链图解

#### 四状态流转

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 四状态流转                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 工作区新建产生 Untracked                                                │
│                                       ▼                                        │
│ [处理] git add 把快照送入 Staged                                               │
│                                       ▼                                        │
│ [处理] commit 后成为 Unmodified                                                │
│                                       ▼                                        │
│ [输出] 继续编辑变为 Modified                                                   │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 创建仓库

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 创建仓库                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] git config 设置身份和默认分支                                           │
│                                       ▼                                        │
│ [处理] git init 建立 .git 对象库                                               │
│                                       ▼                                        │
│ [处理] git add 计算 blob 并写索引                                              │
│                                       ▼                                        │
│ [输出] git commit 建立 tree 与 commit                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 分支合并

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 分支合并                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 分支引用指向提交图                                                      │
│                                       ▼                                        │
│ [处理] 目标变化生成新提交拓扑                                                  │
│                                       ▼                                        │
│ [处理] 三方合并发现冲突                                                        │
│                                       ▼                                        │
│ [输出] 标记解决并提交完整合并                                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 冲突提交

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 冲突提交                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] MERGE_HEAD 标记合并状态                                                 │
│                                       ▼                                        │
│ [处理] 编辑冲突达到期望结果                                                    │
│                                       ▼                                        │
│ [处理] git add 把它们标记 resolved                                             │
│                                       ▼                                        │
│ [输出] 直接 git commit 无路径参数                                              │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 远程协作

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 远程协作                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Fine-grained PAT 或 SSH 证明身份                                        │
│                                       ▼                                        │
│ [处理] push 发送缺失对象                                                       │
│                                       ▼                                        │
│ [处理] PR 执行评审与检查                                                       │
│                                       ▼                                        │
│ [输出] merge/squash/rebase 选择策略                                            │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### SSH 多账号

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ SSH 多账号                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 生成 ed25519 私钥与公钥                                                 │
│                                       ▼                                        │
│ [处理] Host 别名匹配仓库域名                                                   │
│                                       ▼                                        │
│ [处理] IdentityFile 选择对应私钥                                               │
│                                       ▼                                        │
│ [输出] known_hosts 校验远端指纹                                                │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 恢复路径

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 恢复路径                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 提交与引用先后被 reflog 记录                                            │
│                                       ▼                                        │
│ [处理] 确认目标提交和未提交改动                                                │
│                                       ▼                                        │
│ [处理] restore 恢复文件区域                                                    │
│                                       ▼                                        │
│ [输出] reset --hard 仅在确认丢失边界后使用                                     │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 合并策略

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 合并策略                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] --no-ff 始终保留 merge commit                                           │
│                                       ▼                                        │
│ [处理] --squash 合并内容为单个新提交                                           │
│                                       ▼                                        │
│ [处理] rebase 重放提交改写哈希                                                 │
│                                       ▼                                        │
│ [输出] 公共历史避免任意强推                                                    │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### GitFlow

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ GitFlow                                                                        │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] main 保存发布版本                                                       │
│                                       ▼                                        │
│ [处理] develop 集成日常开发                                                    │
│                                       ▼                                        │
│ [处理] feature/release/hotfix 分工                                             │
│                                       ▼                                        │
│ [输出] 多版本并行时才值得承担复杂度                                            │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 现代工作流

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 现代工作流                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 短生命周期分支                                                          │
│                                       ▼                                        │
│ [处理] 小提交持续集成                                                          │
│                                       ▼                                        │
│ [处理] PR 评审后合入 main                                                      │
│                                       ▼                                        │
│ [输出] GitHub Flow 或 Trunk-Based 快速部署                                     │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 真实报错与修复

- **fatal: cannot do a partial commit during a merge**：冲突文件全部 git add 后执行无路径 git commit。
- **Permission denied (publickey)**：检查 Host/IdentityFile、ssh-agent 与远端注册的公钥，不在仓库写私钥。

> [!WARNING]
> **安全与合规边界**：只操作自有或授权仓库；禁止把 PAT、SSH 私钥、口令写入文件或命令日志；不执行未经确认的 reset --hard、强推和清除数据命令。
