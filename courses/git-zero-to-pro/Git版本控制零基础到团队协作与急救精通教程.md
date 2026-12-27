# Git 版本控制零基础到团队协作与急救精通（24 课 + 2 附录）

> **权威官方文档与工具**：[Git 官网与 Pro Git 中文免费电子书](https://git-scm.com/book/zh/v2) · [GitHub Docs](https://docs.github.com/zh) · [Conventional Commits 提交规范](https://www.conventionalcommits.org/zh-hans/) · [Git 官网下载](https://git-scm.com/downloads)
>
> **为什么把 Git 单独拆成 24 课独立专精？** 过去把 Git 和 Java 构建工具 Maven/Gradle 混在一起，导致学 Python、前端、AI 或写作的新手不知从哪看起！**Git 是所有软件与数字创作的“时光机与防丢底座”**，学会本课后可无缝衔接 [《GitHub 开源神器与工作流》](../github-tools-mastery/GitHub开源神器_CCSwitch_Magpie_Orca教程.html) 与 [《CI/CD 自动化流水线》](../cicd-github-actions-ansible-course/CICD自动化流水线与Ansible_GitHubActions_GitLabCI教程.html)。

## 阶段一：零基础入门——把 Git 当作单机游戏存档点（第 1–5 课）

### 第 1 课 `【零基础必修】` 为什么不能再靠 `最终版_v2_打死不改版.zip` 管理文件？
> **大白话类比**：没用 Git 前，改坏了代码只能靠“手动复制文件夹”碰运气；用了 Git 以后，你的项目拥有了一台**精确到每一行文字的时光机**——谁在什么时候改了哪一行、为什么改、随时退回任意一秒钟的历史，全自动记账！

- **分布式架构直觉**：Git 不需要联网也能在你本机记录完整历史（本地仓库），联网时再把存档同步给 GitHub / GitLab / Gitee（远程仓库）。

### 第 2 课 `【零基础必修】` 安装 Git 与 3 条必做初始化配置
安装官方 Git（Windows 装 Git for Windows 自带 Git Bash；macOS 用 `xcode-select --install` 或 Homebrew；Linux 用 `apt install git`），立刻执行这 4 条一次性配置：

```bash
git config --global user.name "你的名字"
git config --global user.email "你的邮箱@example.com"
git config --global init.defaultBranch main
git config --global core.autocrlf input   # Windows 团队跨平台强烈建议统一 LF 或 .gitattributes
```

**新手避坑**：不设 `user.name` 和 `user.email`，第一次 `git commit` 会直接报错拒绝提交；另外切忌把公司私有邮箱填错成陌生邮箱导致 GitHub 贡献绿点不亮。

### 第 3 课 `【零基础必修】` 一张图彻底搞懂三大区域：工作区 / 暂存区 / 本地仓库
> **大白话类比**：把提交流程想象成**逛超市结账**：
> 1. **工作区（Working Directory）**：你硬盘里正在编辑的文件夹（货架上你刚拿起来的商品）。
> 2. **暂存区（Staging Area / Index）**：准备打包一起结账的**购物车**（`git add` 就是放进购物车）。
> 3. **本地仓库（Local Repository / `.git`）**：结完账打印出来的**永久小票存档**（`git commit` 就是正式存档）。

为什么多一个“暂存区”？因为你一下午同时修了登录 Bug 和改了首页文案，可以**分两次 `git add` 分别装车提交**，让每条历史记录只干一件事！

### 第 4 课 `【零基础必修】` 每天用 50 次的核心 5 连招：`init / status / add / commit / log`
```bash
mkdir my-first-git && cd my-first-git
git init                              # 1. 在当前目录建仓（生成隐藏 .git 目录）
echo "# Hello Git" > README.md
git status                            # 2. 随时看现状（新手最该狂敲的命令！）
git add README.md                     # 3. 放进暂存区
git commit -m "docs: 初始化项目说明"  # 4. 生成一个永久存档点
git log --oneline --graph             # 5. 简洁查看历史时间线
```

**5 分钟练习**：修改 `README.md` 加一行文字，分别在 `git add` 之前和之后执行 `git status`，观察文件名颜色从红色（未暂存）变成绿色（已暂存）。
<details><summary>自测：为什么老师傅反复强调“提交前先敲一遍 git status 和 git diff”？</summary>
可以提前揪出误删的文件、调试用的临时日志，以及最危险的 `.env` 密码文件或几百 MB 的压缩包，避免把垃圾和密钥送进历史记录！
</details>

### 第 5 课 `【零基础必修】` `.gitignore` 忽略清单与 `git diff` 差异对比
- **绝不该进 Git 的 4 类文件**：密码密钥（`.env`、`*.pem`）、庞大依赖目录（`node_modules/`、`.venv/`、`target/`）、编译产物（`dist/`、`*.class`）、系统垃圾（`.DS_Store`、`Thumbs.db`）。
- **查看改动细节**：
  - `git diff`：看“工作区 vs 暂存区”的改动。
  - `git diff --staged`：看“暂存区 vs 上次提交”的改动（提交前最后核对神技！）。

## 阶段二：分支并行开发与冲突化解精通（第 6–11 课）

### 第 6 课 `【核心必学】` 分支（Branch）大白话：科幻电影里的平行宇宙
> **大白话类比**：主线剧情叫 `main`（随时可上线的稳定版）。你想大改首页怕改崩，就分出一个平行宇宙 `feat/new-home` 随便折腾；做完验证没问题再合并回 `main`，做废了直接删掉分支，`main` 毫发无损！

Git 分支极轻量（本质只是一个 41 字节的指针文件），切换分支只需毫秒级：
```bash
git switch -c feat/login    # 新建并切换到 feat/login（现代推荐写法，替代易混淆的 checkout -b）
git switch main             # 切回 main 主分支
git branch -a               # 查看本地与远程所有分支
git branch -d feat/login    # 合并完安全删除已用完的分支
```

### 第 7 课 `【核心必学】` 合并分支：`Fast-Forward` 快进 vs 三方合并（3-Way Merge）
- **Fast-Forward（快进）**：`main` 在你开发期间没别人提交，Git 直接把 `main` 指针往前一滑，零合并节点。
- **3-Way Merge（三方合并）**：`main` 和你的分支各自都有新提交，Git 对比两者的“共同祖先”自动整合，并生成一个汇总的 Merge Commit。需要保留清晰功能分组时可用 `git merge --no-ff feat/login`。

### 第 8 课 `【核心必学】` 彻底不再怕合并冲突（Merge Conflict）：3 步拆弹法
> **大白话类比**：冲突不是报错崩溃，而是 Git 礼貌地问你：“张三和李四同时改了第 12 行，我不敢替你瞎选，请你人工裁决留哪边或合并两边。”

冲突文件里会出现三道标记：
```text
<<<<<<< HEAD (当前分支的内容)
timeout = 30
=======
timeout = 60
>>>>>>> feat/fast-api (合并进来的分支内容)
```
**标准 3 步拆弹**：① 打开冲突文件决定保留哪段（或融合两者），**彻底删干净 `<<<<<<<` `=======` `>>>>>>>` 三行标记**；② `git add 冲突文件` 标记已解决；③ `git commit` 完成合并（如果想放弃重来，敲 `git merge --abort` 一秒退回合并前！）。

### 第 9 课 `【核心必学】` `git stash` 临时抽屉：代码写一半被叫去修紧急 Bug
正在 `feat/pay` 改了 6 个文件跑不通，老板突然喊线上首页挂了！千万别硬着头皮提交半成品：
```bash
git stash push -u -m "支付表单写到一半"   # -u 连同新建未跟踪文件一起收进抽屉
git switch main && git switch -c hotfix/home
# ...修完 Bug 并合并...
git switch feat/pay
git stash list                           # 查看抽屉列表
git stash pop                            # 取出最近一次暂存继续写
```

### 第 10 课 `【进阶精通】` `git rebase` 变基：把杂乱提交整理成一条直线
> **大白话类比**：`merge` 像把两条河流汇合（保留所有分叉轨迹）；`rebase` 像把你分支上的 3 次提交**整体剪下来，接到最新 `main` 的末尾重新播放一遍**，历史清爽如一条直线！

- **保命铁律（黄金法则）**：**只对自己本地尚未推给别人的私有分支做 `rebase`！绝对不要对团队共享的 `main` / `dev` 分支做 `rebase`**，否则会重写公共提交哈希导致队友全员拉取冲突。

### 第 11 课 `【进阶精通】` 交互式整理提交：`git rebase -i`（压缩废话提交）
开发过程中难免出现 `wip`、`修个错别字`、`再试一次` 等碎提交。提 PR 前运行 `git rebase -i HEAD~4`，把后几条的 `pick` 改成 `squash`（或 `fixup`），就能把 4 条碎提交优雅合并为 1 条干净专业的提交！

## 阶段三：远程仓库、GitHub 团队协作与规范（第 12–16 课）

### 第 12 课 `【核心必学】` SSH 公私钥免密配置与 `clone / remote`
- 推荐用更安全的 `ed25519` 算法生成 SSH 密钥：
  ```bash
  ssh-keygen -t ed25519 -C "你的邮箱@example.com"
  ```
- 把公钥（`~/.ssh/id_ed25519.pub`）贴到 GitHub/GitLab 账号设置里，**私钥（`id_ed25519`，无 `.pub` 后缀）打死绝不发给任何人、绝不放进代码仓库！**
- 用 `ssh -T git@github.com` 一秒验证是否打通。

### 第 13 课 `【核心必学】` `fetch` vs `pull` 与 `push`：每天早晚的团队同步姿势
- **`git fetch`**：只把远程最新进度下载到本地缓存，**绝不偷偷改你正在写的代码**（最安全！）。
- **`git pull`**：等于 `git fetch` + `git merge`（推荐配置 `git config --global pull.rebase true` 减少无意义的自动合并节点）。
- **`git push -u origin feat/login`**：首次推送新分支用 `-u` 绑定上游，以后只需直接敲 `git push`。

### 第 14 课 `【核心必学】` Pull Request（PR / MR）与 Code Review 实战流程
现代软件公司严禁直接往 `main` 强推代码，标准流程是：
1. 从最新 `main` 切功能分支 `feat/xxx`；
2. 小步多次提交，写清楚“改了什么 + 为什么这么改”；
3. 推送到远程后提 Pull Request / Merge Request，自动触发 CI 测试；
4. 队友 Code Review 提出修改意见 → 在同一分支补提交自动更新 PR → 审批通过后合并并删除旧分支。

### 第 15 课 `【核心必学】` 分支策略选型：GitHub Flow vs Trunk-Based vs Git Flow
- **个人 / 互联网敏捷团队（90% 场景）**：选 **GitHub Flow**（只有常驻 `main` + 短期功能分支 PR，简单高效）。
- **高频发布大厂**：**Trunk-Based**（特性开关 Feature Flag + 极短生命周期分支）。
- **传统按月/季度发版软件（App/客户端/政企）**：**Git Flow**（`main` + `develop` + `release` + `hotfix`）。

### 第 16 课 `【核心必学】` 专业提交规范（Conventional Commits）与 `git tag` 发版打标
采用 `<类型>(<范围>): <简述>` 格式，别人扫一眼 `git log` 就懂全局：
- `feat:` 新功能 · `fix:` 修 Bug · `docs:` 文档 · `refactor:` 重构 · `perf:` 性能优化 · `test:` 测试 · `chore:` 构建/杂项。
- **正式上线打标签**：`git tag -a v1.0.0 -m "首个正式发布版"` → `git push origin v1.0.0`。

## 阶段四：翻车急救大师与底层原理深入（第 17–24 课）

### 第 17 课 `【核心必学】` 互动工具——Git 翻车场景急救与安全命令推演器
记不住 `restore` / `reset` / `revert` / `reflog` 的区别？直接点选下方真实翻车场景，看老师傅怎么安全救火：

> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `git_rescue_sim`。

### 第 18 课 `【核心必学】` `reset` 三档位（`soft / mixed / hard`）与 `revert` 生死区别
| 命令 | 移动分支指针 | 保留暂存区 | 保留工作区改动 | 适用场景 |
| --- | --- | --- | --- | --- |
| `git reset --soft HEAD~1` | 是 | 保留 | 保留 | 撤回提交但留着改动重新 commit |
| `git reset --mixed HEAD~1` | 是（默认） | 清空 | 保留 | 撤回提交和 `add`，保留代码继续改 |
| `git reset --hard HEAD~1` | 是 | 清空 | **彻底丢弃** | 确定彻底不要这段改动（高危！） |
| `git revert <hash>` | 前进新建提交 | 安全 | 安全 | **已 push 到团队公共分支的唯一正路回滚！** |

### 第 19 课 `【进阶精通】` `git reflog` 后悔药：只要 `commit` 过，99% 都能起死回生
哪怕误删了分支或敲了 `git reset --hard`，Git 会在 `.git/logs/HEAD` 里记录你的每一步历史位置。执行 `git reflog` 找到事故前那条哈希，立刻用 `git switch -c rescue <hash>` 满血复活！

### 第 20 课 `【进阶精通】` `git cherry-pick` 精准摘樱桃 & `git bisect` 二分抓虫神技
- **`git cherry-pick <hash>`**：只需要把开发分支上的**某 1 条修 Bug 提交**单独抄到线上 `main` 分支，不用把整个半成品分支全合过来！
- **`git bisect`**：上个月好好的，今天跑挂了，中间隔了 100 次提交？用二分查找只需测 **7 次（log₂ 100 ≈ 7）**就能精准锁定哪一条提交引入了 Bug：
  ```bash
  git bisect start
  git bisect bad                 # 当前版本是坏的
  git bisect good v1.0.0         # v1.0.0 是好的
  # 每次测试完敲 git bisect good 或 bad，找到元凶后 git bisect reset 还原现场
  ```

### 第 21 课 `【进阶精通】` `git worktree` 多分支同时开工 & Git LFS 大文件治理
- **`git worktree add ../hotfix-dir main`**：不用反复 `stash` 切分支，直接在隔壁目录把 `main` 分支检出成独立文件夹，同时开两个窗口对照修 Bug！
- **大文件红线**：Git 原生不适合存几十 MB 的视频、PSD、模型权重（每次改一点仓库体积翻倍），必须用 `.gitignore` 忽略或交给对象存储 / **Git LFS**。

### 第 22 课 `【深入底层】` 打开 `.git` 黑盒：Blob / Tree / Commit 与 SHA-1 内容寻址
Git 之所以快且极难丢数据，是因为它本质上是一个**不可变的键值对象数据库**：
- **Blob**：只存文件内容本身（不存文件名），内容一样就共用同一份哈希。
- **Tree**：存目录结构与文件名到 Blob 的映射。
- **Commit**：指向一个根 Tree + 父 Commit 哈希 + 作者与提交时间。
因为每次提交都包含父节点哈希，形成类似链式的防篡改历史——这也解释了为什么**修改旧提交一定会改变之后所有提交的哈希**！

### 第 23 课 `【深入底层】` Git Hooks 自动化防线：提交前自动拦密钥与低级错
在 `.git/hooks/pre-commit`（或用 `pre-commit` / `husky` 工具）挂上自动脚本，在 `git commit` 落盘前自动检查代码格式、扫描硬编码 API Key（如 `gitleaks`），把低级事故彻底拦在本地电脑里。

### 第 24 课 `【通关实战】` 独立演练一次完整的“多人协作 + 冲突化解 + 事故回滚”闭环
1. 本地新建仓库，完成 `init`、`.gitignore` 配置与 2 次规范提交。
2. 分别切出 `feat/a` 和 `feat/b` 两个分支，故意修改同一个文件的同一行，合并并亲手按 3 步法化解冲突。
3. 演练一次 `git revert` 安全回滚，再故意 `git reset --hard HEAD~1` 并用 `git reflog` 完整救回。完成这一套，你已经超越 80% 只会 `add/commit/push` 的开发者！

## 附录
### 附录 A Git 日常高频命令一页纸速查表
| 任务 | 推荐命令 |
| --- | --- |
| 看状态 / 看改动 | `git status` · `git diff` · `git diff --staged` |
| 暂存与提交 | `git add <file>` · `git commit -m "feat: ..."` |
| 分支切换与合并 | `git switch -c feat/x` · `git switch main` · `git merge feat/x` |
| 同步远程 | `git fetch` · `git pull --rebase` · `git push -u origin <branch>` |
| 暂存抽屉 | `git stash -u` · `git stash list` · `git stash pop` |
| 撤回与救火 | `git restore <file>` · `git revert <hash>` · `git reflog` |

### 附录 B 新手最易踩的 5 大致命雷区
1. **在公共分支强推（`git push --force`）**：如需强制更新自己的私有 PR 分支，也请用更安全的 `git push --force-with-lease`。
2. **把 `node_modules` / `.venv` / `.env` 交进仓库**：建仓第一秒先写 `.gitignore`。
3. **无脑 `git add .` 不看 `git status`**：永远先核对有哪些文件将被提交。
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
git init -b main                         # 建仓库，主分支叫 main
Set-Content README.md '# Git 入门'       # 写一个文件（相当于记事本）
git status --short                        # ?? README.md → 还没被 Git 跟踪（问号）
git add README.md                         # 放入暂存区（候车室）
git status --short                        # A  README.md → 已暂存(待提交)
git commit -m "初始提交：添加 README"     # 提交成为快照
Add-Content README.md '第二行'; git add README.md; git commit -m "第二课：追加一行"
git log --oneline --graph --all           # 看提交图
```
**预期输出（本机实跑节选）**：`Initialized empty Git repository in .../.git/` → `?? README.md` → `A  README.md` → `[main (root-commit) 26e6c13] 初始提交：添加 README` → `[main e12c7db] 第二课：追加一行` → 两行图 `* e12c7db 第二课：追加一行 / * 26e6c13 初始提交：添加 README`。
**失败路径**：忘 `git init` 就 commit → `not a git repository`；文件没 add 就 commit → 空提交；写错文件名 → 什么都没提交。先 `git status` 看清“问号 vs A”。

**实验 2：分支冲突制造与手动解决（看 `<<<<<<<` / `=======` / `>>>>>>>`）**

```powershell
git switch -c feature                  # 建并切到 feature 分支
# 把 README 的“第二行”改成“这行将被 feature 改” → add → commit
git switch main                        # 切回 main
# 把同一行改成“这行将被 main 改” → add → commit
git merge feature                      # 合并 feature → 冲突！
git status --short                      # UU README.md   (both modified)
Get-Content README.md                   # 看冲突标记
# <<<<<<< HEAD / 这行将被 main 改 / ======= / 这行将被 feature 改 / >>>>>>> feature
# 手动改成想要的结果 → git add README.md → git commit -m "解决冲突：合并 feature"
```
**预期输出（实跑）**：`Auto-merging README.md`、`CONFLICT (content): Merge conflict in README.md`、`Automatic merge failed; fix conflicts and then commit the result.`；`git status --short` 显示 `UU README.md`；文件里 `<<<<<<< HEAD`（你的当前分支）→`=======`→`>>>>>>> feature`（对方）。解决后 `git log --oneline --graph --all` 出现菱形 merge 行。
**失败路径**：只看冲突慌/直接 `git merge --abort` 放弃 → 先打开文件找三行标记；**必须删掉标记行**、留下合并后内容 → `git add` → commit；漏删 `=======` 会留在源码里。

**实验 3：三类救命撤销对照——未 add `restore`；已 add `restore --staged`；已 commit `revert` vs `reset`**

| 场景 | 命令（在 temp 实跑） | 差异 / 红线 |
|---|---|---|
| 未 add 的工作区改动 | `git status --short` 是 ` M README.md` → `git restore README.md` → 状态变干净 | 只丢工作区改动，安全 |
| 已 add（暂存） | `git status --short` 是 `M  README.md` → `git restore --staged README.md` → 变 ` M README.md` | 退暂存，不改文件内容 |
| 已 commit，想反向抵消 | `git revert --no-edit HEAD` → `[main 46b27f2] Revert "待撤销的提交"`（新增反向提交） | **不改历史，已推送也能安全用** |
| 已 commit，本地只回退指针 | `git reset --hard HEAD~1` → `HEAD is now at 3a1eceb 待撤销的提交` | **重写历史**，别在共享已推送分支用；**严禁 push --force** |

**实跑输出**：` M README.md`（未 add）→`git restore` 后空；`M  README.md`→`git restore --staged`→` M README.md`；`git revert` 新 commit `46b27f2 Revert "待撤销的提交"`。**红线**：`reset --hard` 会丢未提交修改；共享分支已 push 后又 `push --force` 会覆盖别人的提交 → 用 `revert`；必须先把本地工作区保管好。

**实验 4：`reflog` 找回误删提交 + `.gitignore` 误提交 `.env` 密钥处置红线**

```powershell
git reset --hard HEAD~1         # 模拟误删最后一个提交 → HEAD is now at 3a1eceb 待撤销的提交
git reflog -4                   # 3a1eceb HEAD@{0}: reset: moving to HEAD~1
                                # 46b27f2 HEAD@{1}: revert: Revert "待撤销的提交"
                                # 3a1eceb HEAD@{2}: commit: 待撤销的提交
git reset --hard 'HEAD@{1}'     # 按 reflog 找回 → 回到 46b27f2 Revert ...
git log --oneline -1            # 46b27f2 Revert "待撤销的提交"
```
**实跑输出**：`git reflog -4` 能看到被删 commit 的 `HEAD@{1}`，`git reset --hard 'HEAD@{1}'` 后 `git log` 恢复。
**`.env` 误提交**：`git add -f .env` → commit `20a376f 误提交 .env` → `git rm --cached .env`（输出 `rm '.env'`）→ 写 `.gitignore` 含 `.env` → commit `d767598`；`git ls-files .env` 报 `error: pathspec '.env' did not match any file(s) known to git`。**但 `git rm --cached` 只从索引删，历史里还在**（`git log --all -- .env` 还能看到）——**一旦推送，必须立刻轮换密钥（当作已泄露）；光删文件不够！** 并检查 `git log -p`/泄露扫描。**红线**：永远不要把 `.env`/私钥进 Git；push 之后立刻换 key，通知安全。

#### C3 常见翻车排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
|---|---|---|---|
| `not a git repository` | 没 `git init`/目录错 | `pwd`、`git status` | `git init -b main` 在项目根 |
| commit 说 nothing to commit | 文件没 `git add` | `git status --short` 看 ?? | 先 add 再 commit |
| merge 报 CONFLICT (content) | 两边改了同一行 | 看文件 `<<<<<<< ======= >>>>>>>` | 删标记留最终文本→add→commit |
| `reset --hard` 后提交没了 | 指针被移走 | `git reflog` 有记录 | `git reset --hard HEAD@{n}` 找回 |
| force push 把同事提交弄没 | 已推送共享分支用了 push --force | `git log`/`git reflog` | 立刻告知；改 `git revert`，禁 force |
| `.env` 被 commit/push 了 | .gitignore 没写/已入库 | `git ls-files | findstr .env` | `git rm --cached .env`+`.gitignore`，**立刻轮换密钥** |

#### C4 验收自测题（4 题，先答再看）

<details>
<summary>1. 从空目录到第一次 commit，最少哪几步？`git status --short` 的 ?? 和 A 是什么？</summary>
`git init -b main` → 写文件 → `git status`（?? 未跟踪）→ `git add`（A 已暂存）→ `git commit -m`。`??`=untracked 未跟踪；`A`=已暂存待提交；` M`=工作区改；`M `=暂存区改。
</details>

<details>
<summary>2. 合并冲突长什么样？怎么解决？</summary>
`CONFLICT (content): Merge conflict in README.md` / `UU README.md`；文件有 `<<<<<<< HEAD`（当前分支）→`=======`→`>>>>>>> feature`（对方）。把三行标记删掉、留合并后的文本 → `git add README.md` → `git commit`。不要直接 merge --abort 除非放弃。
</details>

<details>
<summary>3. 三类撤销各用什么命令？为什么共享分支禁 push --force？</summary>
未add：`git restore file`；已add：`git restore --staged file`（变回 M）；已commit：`git revert HEAD`（新增反向提交，可推）；`git reset --hard HEAD~1` 只本地重写历史，已推送共享分支用会覆盖别人 → **严禁 push --force**。
</details>

<details>
<summary>4. 误 reset 丢了 commit 怎么救？误提交 .env 后只 git rm --cached 够吗？</summary>
`git reflog -4` 找 `HEAD@{1}` → `git reset --hard HEAD@{1}` 找回。.env：`git rm --cached .env`+`.gitignore` 只清索引，历史还在；**一旦推送必须立刻轮换密钥**，并考虑历史清理/扫描。永远别把 .env/私钥进 Git。
</details>


## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 每次 `git commit` 前养成肌肉记忆先敲 `git status` 和 `git diff --staged`，肉眼扫描 5 秒就能把误提交的 `.env` 密码、临时日志和大压缩包死死拦在本地。
2. 公共分支（`main` / `dev`）已经推送的提交出 Bug，**永远用 `git revert`** 生成反向提交回滚；严禁在公共分支做 `rebase` 或 `push --force` 改写历史。
3. 遇到 `git reset --hard` 误删提交别慌也别乱删 `.git` 目录——只要之前 `commit` 过，立刻 `git reflog` 找到事故前哈希，`git switch -c rescue <hash>` 10 秒完整救回！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 最惨翻车现场：把含生产 API Key 的 `.env` 直接 `git add .` 推上了 GitHub 公开仓库，以为删掉文件再 commit 一次就没事了（其实历史提交里明文永久可见，3 分钟内就会被扫库脚本盗刷账单！）。救火顺序：① 立刻去云平台吊销并重签该 Key；② 加入 `.gitignore` + `git rm --cached`；③ 用 `git filter-repo` 清洗历史。

### 三、随身工具箱与老手组合口诀
- Git 官方 CLI（配别名 `git lg` 彩色分支图）
- VS Code Git Graph / Diff 视图（可视化审阅冲突和逐行暂存 hunk）
- gitleaks / pre-commit（提交前自动拦截硬编码 API Key 与密码）

> **组合用法口诀**：建仓先写 .gitignore → 切 feat 分支小步提交 → 提交前 status/diff 核对 → PR 审查合并 → 线上出错一律 revert

### 四、「一招验真」带徒弟自检
- **通关动作**：新建一个本地仓库，亲手制造一次双分支同行冲突并干净解决，再用 `git reset --hard` 回退后凭 `git reflog` 无损找回提交。
