## 阶段三：Git、Shell 脚本与 Python 最小入门（第 16～22 课）

> **阶段目标**：学会给代码和配置做“游戏存档”，能写自动化小脚本代替手工重复劳动，看懂一个真实网站项目的组成，不再对程序员嘴里的词汇两眼一抹黑。

### 第 16 课：Git 入门（给文件做游戏存档）
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**Git 就是给代码和配置文件装上“单机游戏无限存档器”：改坏了配置一秒读档，还能清清楚楚看到“上周三谁改了哪一行、为什么改”。**

#### 核心知识（大白话精讲）
没有 Git 时，新手经常保存出一堆 `nginx_最终版.conf`、`nginx_真的最终版.conf`、`nginx_打死不改版.conf`。Git 用 **3 个区域** 彻底解决这个问题：

| 区域 | 生活类比 | 对应动作 |
| :--- | :--- | :--- |
| **工作区（Working Tree）** | 你桌上摊开正在修改的稿纸 | 平时改文件就在这里 |
| **暂存区（Staging Area）** | 准备装进寄件箱的打包台 | `git add 文件名`（把改好的挑出来准备存档） |
| **本地仓库（Repository）** | 锁进保险柜的正式存档记录 | `git commit -m "说明"`（盖戳生成永久存档） |

**`.gitignore`（忽略清单）**：  
告诉 Git“这些文件绝对别存档”，比如临时日志、庞大的依赖文件夹（`node_modules/`、`venv/`）、以及**绝对绝不能传进仓库的密码文件 `.env` 和私钥 `*.pem`！**

**撤回误改的两招区别**：
- **`git restore 文件名`**：只丢弃还没存档（未 commit）的修改，还原成上次存档。
- **`git revert <存档编号>`**：已经存档甚至推送给团队了，想反悔？它会**新增一次“反向修改”的存档**，安全不破坏历史（团队协作最推荐！）。

#### 动手实操 / 真实示例
> **运行环境**：Linux（`sudo apt install -y git`）/ macOS（`brew install git`）/ Windows（`winget install Git.Git`，安装后自带 Git Bash，也可在 WSL2 内直接用；建议同时执行 `git config --global core.autocrlf input` 避免把 CRLF 换行符提交进 Linux 项目！）。

```bash
# 1. 首次使用设置署名（存档上会记录是谁写的）
git config --global user.name "Alice"
git config --global user.email "alice@example.com"
git config --global init.defaultBranch main

# 2. 创建练习仓库
mkdir -p ~/git-lab && cd ~/git-lab
git init                              # 把普通文件夹变成 Git 仓库（生成隐藏目录 .git）

# 3. 先写好 .gitignore，养成好习惯！
cat << 'EOF' > .gitignore
.env
*.log
*.key
*.pem
EOF

echo "server_name example.com;" > app.conf
git status                            # 随时可敲，零风险！看看当前改动状态
git add .gitignore app.conf           # 放进暂存区
git commit -m "init: 添加初始配置与忽略清单"

# 4. 修改文件，对比差异，再存档
echo "client_max_body_size 20m;" >> app.conf
git diff                              # 绿字表示新增，红字表示删除
git add app.conf
git commit -m "feat: 调大上传体积限制到 20m"

# 5. 查看存档历史（--oneline 一行一条，清爽！）
git log --oneline -n 5
```

#### 新手最容易踩的坑
1. **不小心把密码 `.env` 或私钥提交进 Git**：就算你下次 commit 把它删掉，**它依然永久躺在 Git 历史记录里！** 只要推送到公开仓库，几分钟内就会被扫描机器人盗用。**补救唯一正解：立刻去换掉泄露的密码/密钥，再清理历史。**
2. **改了文件忘了 `git add` 就直接 `git commit`**：Git 会提示 `nothing added to commit`，因为暂存区是空的。
3. **随手把 `commit` 说明写成 `111`、`fix`、`update`**：三个月后排查线上故障翻历史时你会痛恨当时的自己。推荐简单前缀：`feat:`（新增）、`fix:`（修复）、`docs:`（文档）、`chore:`（杂项）。

#### 小练习与思考
1. 在 `~/git-lab` 里新建一个 `.env` 文件写入 `DB_PASS=test`，再运行 `git status`，看看它有没有出现在待提交列表里？
2. 故意往 `app.conf` 追加一行乱码 `oops!`，然后用 `git diff` 看变化，再用 `git restore app.conf` 把它恢复原样。

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 不会出现！因为 `.gitignore` 里写了 `.env`，Git 会自动忽略它。
2. `git restore app.conf` 会直接丢弃未暂存的修改，再用 `cat app.conf` 查看会发现 `oops!` 已经消失了。

</details>

---

### 第 17 课：Git 分支与团队协作（GitHub / GitLab / PR/MR）
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**分支（Branch）就像“平行宇宙”：你在自己的小宇宙里随便改配置做实验，改好了验证没问题，再合并回大家共用的主宇宙（`main`）。**

#### 核心知识（大白话精讲）
如果 10 个同事同时改同一个 `main` 分支，随时互相覆盖搞崩线上。公司标准的协作流程叫 **Pull Request（GitHub 叫 PR）/ Merge Request（GitLab 叫 MR）**：
1. 从主干 `main` 切出一条新分支（如 `feat/add-ssl`）；
2. 在新分支里改动并 `commit` 存档；
3. 用 `git push` 推到远端仓库（GitHub / GitLab）；
4. 在网页上发起一个 **PR / MR**，请同事帮你审查改动（Code Review），同时自动跑 CI 测试；
5. 审查通过后，合并（Merge）回 `main` 分支！

**什么是“冲突（Conflict）”？**  
你和小明同时改了**同一文件的同一行**，Git 不敢替你们猜保留谁的，就会暂停合并，在文件里标出：
```text
<<<<<<< HEAD
你的版本
=======
别人的版本
>>>>>>> feat/other
```
你只需要手动打开文件，删掉不要的那份和 `<<< === >>>` 标记，再 `git add` + `git commit` 就解决了！

#### 动手实操 / 真实示例
> **运行环境**：Linux / WSL2 / macOS（延续 `~/git-lab`）。

```bash
cd ~/git-lab

# 1. 新建并切换到新分支（等价于老写法 git checkout -b）
git switch -c feat/timeout
echo "proxy_read_timeout 60s;" >> app.conf
git add app.conf
git commit -m "feat: 增加代理超时时间配置"

# 2. 切回主分支 main，看看刚才那行在不在？
git switch main
cat app.conf                         # 不在！两个宇宙互不干扰

# 3. 确认没问题，把功能分支合并回 main
git merge feat/timeout
cat app.conf                         # 现在有了！
git branch -d feat/timeout           # 合并完删除已完成的小分支，保持整洁

# 4. 连接远端仓库常用命令（先去 GitHub/GitLab 建仓库并配置 SSH 公钥）
# git clone git@github.com:你的名字/你的项目.git
# git pull origin main               # 每天开工前先拉取队友最新改动！
# git push -u origin feat/my-change  # 把自己的新分支推上去提 PR
```

#### 新手最容易踩的坑
1. **直接在 `main` 主分支上猛改一通**：正规公司往往会开启“主分支保护”，禁止直接 `push` 到 `main`，必须建分支走 PR/MR。
2. **几天不 `git pull` 导致大冲突**：改代码前先切到 `main` 拉取最新代码，再建小分支，改动尽量小而快。
3. **克隆 GitHub 仓库时把 SSH 公钥和私钥搞反了**：贴到 GitHub 设置里的是以 `.pub` 结尾的**公钥**（可以公开）；**私钥**永远留在自己电脑里谁都不给！

#### 小练习与思考
1. 在 `~/git-lab` 尝试制造一次真实冲突：在 `main` 上把 `app.conf` 第一行改成 `A`，切新分支改同一行成 `B`，然后 `merge`，练习手动删掉冲突标记并完成提交。
2. 请用一句话说出 **`git clone`** 和 **`git pull`** 的区别。

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 执行 `git merge` 时 Git 会提示 `CONFLICT (content): Merge conflict in app.conf`。打开文件删掉 `<<<<<<<`、`=======`、`>>>>>>>` 行并保留你想要的内容，然后执行 `git add app.conf && git commit -m "fix: resolve conflict"` 即可完成合并。
2. `git clone` 是**第一次**把远端仓库完整下载到本地；`git pull` 是**本地已经有了**，只把远端新增的改动拉回来合并。

</details>

---

### 第 18 课：Shell 脚本（上）：变量、判断与循环
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**Shell 脚本就是把你平时手动一条条敲的 Linux 命令写进一个文本文件里，加上“如果……就……”和“重复做 10 次”，让电脑自动替你加班。**

#### 核心知识（大白话精讲）
每个专业的 Bash 脚本开头都建议写这两行“安全护身符”：
```bash
#!/usr/bin/env bash
set -euo pipefail
```
- **`#!/usr/bin/env bash`**（叫 Shebang）：告诉 Linux “请用 Bash 翻译官来跑这个文件”。
- **`set -e`**：只要中间有一条命令出错，**立刻停下来！**（防止前面备份失败了，后面照样把原数据删掉！）
- **`set -u`**：遇到没定义过的变量名立刻报错（防止变量拼错变成空字符串酿成惨剧）。
- **`set -o pipefail`**：管道 `a | b` 里只要 `a` 失败了，整条命令就算失败。

**3 个必懂小语法**：
- **变量赋值**：**等号 `=` 两边绝对不能有空格！**（如 `NAME="alice"`），取值时加 `$` 并套双引号 `"$NAME"`（防文件名带空格裂开）。
- **退出码 `$?`**：每条命令跑完都会留个暗语——**`0` 表示成功，非 `0`（如 1、2、127）表示失败！**
- **条件判断 `if [ ... ]; then ... fi`**：常用文件测试 `-f`（是不是文件）、`-d`（是不是文件夹）、`-z`（字符串是不是空的）。

#### 动手实操 / 真实示例
> **运行环境**：Linux / WSL2 / macOS。

```bash
mkdir -p ~/shell-lab && cd ~/shell-lab

cat << 'EOF' > check_env.sh
#!/usr/bin/env bash
set -euo pipefail

# 定义变量（= 两边无空格！）
BACKUP_DIR="${1:-/tmp/my-backup}"   # 读取第 1 个命令行参数，没传就默认 /tmp/my-backup
SERVICES=("ssh" "cron" "nginx")     # 定义数组

echo "=== 开始环境检查 ==="
# 条件判断：目录存在吗？
if [ -d "$BACKUP_DIR" ]; then
    echo "[OK] 备份目录已存在: $BACKUP_DIR"
else
    echo "[WARN] 目录不存在，准备自动创建: $BACKUP_DIR"
    mkdir -p "$BACKUP_DIR"
fi

# 循环检查每一个软件装没装
for svc in "${SERVICES[@]}"; do
    if command -v "$svc" >/dev/null 2>&1; then
        echo "[OK] 找到命令: $svc"
    else
        echo "[MISS] 未找到命令: $svc"
    fi
done

echo "脚本完成！当前时间：$(date '+%F %T')"
EOF

chmod +x check_env.sh               # 赋予执行权限
./check_env.sh                      # 使用默认参数运行
./check_env.sh /tmp/custom-dir      # 传入自定义目录运行
```

#### 新手最容易踩的坑
1. **`NAME = "alice"`（等号两边加了空格）**：Bash 会把 `NAME` 当成一条命令去执行，报 `command not found`。
2. **变量不加双引号 `rm -f $FILE`**：如果文件名是 `my file.txt`（中间有空格），不加引号会变成删 `my` 和 `file.txt` 两个文件！**铁律：引用变量永远套双引号 `"$VAR"`。**
3. **在 Windows 记事本写完脚本传到 Linux 报错 `\r: command not found`**：Windows 换行符是 `CRLF`，Linux 只认 `LF`。用 VS Code 右下角切换成 `LF`，或在 Linux 运行 `dos2unix 脚本.sh`。

#### 小练习与思考
1. 在 `check_env.sh` 末尾运行 `echo $?`，看看输出什么数字？如果把 `if` 里的某个变量改成一个不存在的名字 `echo "$NOT_EXIST"`，受 `set -u` 影响会发生什么？
2. 写一个 5 行小循环，依次打印 `正在检查第 1 台服务器` 到 `正在检查第 5 台服务器`。

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 正常跑完 `echo $?` 输出 `0`。加上 `echo "$NOT_EXIST"` 后会直接报错 `NOT_EXIST: unbound variable` 并立刻终止，这就是 `set -u` 在帮你防低级拼写失误。
2. 参考写法：

   ```bash
   for i in 1 2 3 4 5; do
       echo "正在检查第 ${i} 台服务器"
   done
   ```

</details>

---

### 第 19 课：Shell 脚本（下）：自动备份与清理实用脚本实战
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**真正能在工作中拿得出手的 Shell 脚本长这样：检查目录、生成带时间戳的备份包、验证包没坏、自动清理 N 天前的旧包、每一步都写日志！**

#### 核心知识（大白话精讲）
写生产运维脚本的 **4 个专业习惯**：
1. **带时间戳命名**：如 `config_20261226_030000.tar.gz`，每天不会互相覆盖。
2. **先备份再清理旧的**：只有今天的新备份成功了，才去删 7 天前的旧备份！
3. **用 `find ... -mtime +7` 精确删旧文件**：别手写复杂的日期计算；**首次测试先用 `-print` 看一眼会删哪些文件，确认无误再换 `-delete`！**
4. **用 `shellcheck` 给脚本做体检**：就像给代码请了个老专家挑刺，提前抓出没加引号、隐藏 Bug。

#### 动手实操 / 真实示例
> **运行环境**：Linux / WSL2（`sudo apt install -y shellcheck`）/ macOS（`brew install shellcheck`，脚本通用！）。Windows 原生 PowerShell 若需打包备份，可用 `Compress-Archive -Path .\notes -DestinationPath .\notes.zip`，生产服务器脚本仍统一用 Bash。

```bash
cat << 'EOF' > ~/shell-lab/backup_configs.sh
#!/usr/bin/env bash
set -euo pipefail

# ===== 可配置参数 =====
SRC_DIR="${1:-$HOME/linux-lab}"         # 要备份的源目录
BACKUP_ROOT="${2:-$HOME/backups}"       # 备份存放目录
KEEP_DAYS=7                             # 保留最近 7 天
TS="$(date '+%Y%m%d_%H%M%S')"
ARCHIVE="${BACKUP_ROOT}/lab_${TS}.tar.gz"
LOG_FILE="${BACKUP_ROOT}/backup.log"

# 简单日志函数
log() {
    echo "[$(date '+%F %T')] $*" | tee -a "$LOG_FILE"
}

# 1. 前置检查
if [ ! -d "$SRC_DIR" ]; then
    echo "错误：源目录不存在: $SRC_DIR" >&2
    exit 1
fi
mkdir -p "$BACKUP_ROOT"

# 2. 打包压缩（-C 先切到父目录，避免把冗长绝对路径打进去）
log "开始备份 $SRC_DIR -> $ARCHIVE"
tar -czf "$ARCHIVE" -C "$(dirname "$SRC_DIR")" "$(basename "$SRC_DIR")"

# 3. 校验压缩包是否完好且非空
if [ ! -s "$ARCHIVE" ]; then
    log "失败：生成的备份文件为空！"
    exit 1
fi
SIZE="$(du -h "$ARCHIVE" | awk '{print $1}')"
log "备份成功！文件大小: $SIZE"

# 4. 清理超过 KEEP_DAYS 天的旧备份（安全双保险：限定文件名模式和 -type f）
log "清理 ${KEEP_DAYS} 天前的旧备份..."
find "$BACKUP_ROOT" -maxdepth 1 -type f -name 'lab_*.tar.gz' -mtime +"$KEEP_DAYS" -print -delete >> "$LOG_FILE" 2>&1

log "本次备份任务全部完成。"
EOF

chmod +x ~/shell-lab/backup_configs.sh
~/shell-lab/backup_configs.sh
ls -lh ~/backups/
# 如已安装 shellcheck，跑一次体检（零警告就是高质量脚本！）
# shellcheck ~/shell-lab/backup_configs.sh
```

> **挂进定时任务（每天凌晨 3 点自动跑）**：执行 `crontab -e`，加上一行（注意替换成你实际的绝对路径）：
> `0 3 * * * /home/你的用户名/shell-lab/backup_configs.sh >> /home/你的用户名/backups/cron.log 2>&1`

#### 新手最容易踩的坑
1. **`find` 清理没加 `-name` 和 `-type f` 限制**：一不小心把备份目录里的脚本、日志甚至子目录全删了。
2. **用 `bash -n 脚本.sh` 不知道**：交脚本前敲 `bash -n backup_configs.sh` 可以只检查语法不真执行！
3. **只备份本地硬盘**：如果服务器整块硬盘坏了，放同一块盘里的备份跟着一起没了！**正式生产备份一定要定期同步到异地或云对象存储（OSS/S3）。**

#### 小练习与思考
1. 运行两次 `~/shell-lab/backup_configs.sh`，然后用 `tar -tzf ~/backups/lab_*.tar.gz | head` 预览压缩包里的目录结构（不真解压）。
2. 如果你把 `src_dir` 写成 `/nonexistent`，脚本退出码是多少？为什么？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 应该能看到干净的 `linux-lab/...` 相对路径，而不是冗长的 `home/alice/linux-lab/...`（因为用了 `-C` 参数）。
2. 退出码（`echo $?`）是 `1`（非零失败），因为脚本前置检查发现源目录不存在，直接向标准错误 `>&2` 打印提示并 `exit 1`，不会继续生成空垃圾包。

</details>

---

### 第 20 课：看懂一个最简单的 Web 项目
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**不管是 Python、Node.js、Go 还是 Java 写的网站项目，扒开外表都只有 5 样东西：源代码、依赖清单、外部配置、构建产物、监听端口。**

#### 核心知识（大白话精讲）
以后开发扔给你一个项目目录让你用 Docker 打包上线，你只要 2 分钟就能摸清它的脾气，对照这张“翻译表”找 5 样东西就行：

| 要素 | Python 项目常见 | Node.js / 前端常见 | Go / Java 常见 | 上线要关心啥 |
| :--- | :--- | :--- | :--- | :--- |
| **源代码** | `app.py` / `main.py` | `src/` / `index.js` | `main.go` / `src/` | 业务代码本体 |
| **依赖清单** | `requirements.txt` / `pyproject.toml` | `package.json` + `package-lock.json` | `go.mod` / `pom.xml` | 装第三方库用（Docker 要先装它好走缓存！） |
| **构建产物** | 一般直接跑源码 | 前端 `dist/`（HTML/JS/CSS 静态文件） | 二进制文件 / `.jar` 包 | 真正跑在生产环境里的成品 |
| **外部配置** | `.env` / 环境变量 | `.env` / 环境变量 | `.env` / `application.yml` | 数据库地址、密码（**绝不写死进代码！**） |
| **启动与端口** | `uvicorn main:app --host 0.0.0.0 --port 8000` | `npm start` / 静态托管给 Nginx | `./server` / `java -jar app.jar` | **必须监听 `0.0.0.0`！** |

#### 动手实操 / 真实示例
> **运行环境**：Linux / WSL2 / macOS（需 `python3`）。用不到 20 行纯标准库 Python，亲手跑起一个真实 HTTP 接口！

```bash
mkdir -p ~/web-demo && cd ~/web-demo

cat << 'EOF' > app.py
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

# 从环境变量读配置，没设就用默认值（这就是“配置外置”！）
PORT = int(os.getenv("PORT", "8000"))
APP_ENV = os.getenv("APP_ENV", "dev")

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self._send_json(200, {"status": "ok", "env": APP_ENV})
        elif self.path == "/":
            self._send_json(200, {"message": "你好，这是我的第一个 Web 接口！"})
        else:
            self._send_json(404, {"error": "not found"})

    def _send_json(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    print(f"服务启动在 http://0.0.0.0:{PORT} (env={APP_ENV})")
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
EOF

# 在后台启动它，并测试两个接口！
APP_ENV=staging PORT=8000 python3 app.py &
SERVER_PID=$!
sleep 1
curl -i http://127.0.0.1:8000/
curl -s http://127.0.0.1:8000/health
kill "$SERVER_PID"
```

#### 新手最容易踩的坑
1. **不懂前端和后端的区别**：Vue/React 前端项目在“构建（`npm run build`）”后只是一堆静态网页文件（`dist/`），生产环境不需要开 Node 服务跑它，直接丢给 **Nginx** 展示即可！
2. **启动代码里写死 `127.0.0.1`**：本机测试没问题，一放进 Docker 容器外面永远连不上，必须改成 `0.0.0.0`。
3. **不知道为什么要留 `/health` 健康检查接口**：这个小接口专门给 Nginx、Docker Compose 和 K8s 探针定期敲门问“你还活着、能连上数据库吗？”，生产项目必备！

#### 小练习与思考
1. 修改上面的运行方式：传入 `PORT=9090 APP_ENV=prod python3 app.py &`，用 `curl` 访问 `/health` 验证返回 JSON 里的 `"env"` 是否变成了 `"prod"`？
2. 观察 `/abc` 路径会返回哪个状态码？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. `curl -s http://127.0.0.1:9090/health` 会返回 `{"status": "ok", "env": "prod"}`。不用改一行代码就能切换环境，这就是第 42 课要讲的 12-Factor 配置外置核心思想！
2. 返回 **`404`** 和 `{"error": "not found"}`（测完记得 `kill` 停掉后台进程）。

</details>

---

### 第 21 课：Python 最小入门（上）：变量、列表/字典、判断、循环、读写文件
> **标签**：必学 | **里程碑**：M1, M2, M3

#### 一句话搞懂
**Shell 适合拼命令（几十行以内）；一旦要处理复杂的 JSON、表格、接口报警或超过 100 行逻辑，Python 就是运维工程师最顺手的瑞士军刀。**

#### 核心知识（大白话精讲）
你不需要学成 Python 算法专家，运维日常 90% 只用到这 **6 个积木**：
1. **变量**：给数据起名字（如 `host = "web-01"`、`port = 80`、`ok = True`）。
2. **列表（List）**：排好队的一串东西，用 `[]` 包起来，如 `ips = ["10.0.0.1", "10.0.0.2"]`。
3. **字典（Dict）**：带标签的抽屉（键→值），用 `{}` 包起来，如 `server = {"name": "web-01", "cpu": 82}`（**和 JSON 长得几乎一模一样！**）。
4. **判断 `if / elif / else`**：注意 Python 靠 **4 个空格缩进** 划分代码块，不用大括号！
5. **循环 `for`**：逐个处理列表或文件里的每一行。
6. **函数 `def` 与 `with open(...)`**：把常用操作封装起来；`with` 保证文件读完自动关掉不泄漏句柄。

**小概念：`venv`（Python 虚拟环境）**：  
如果项目 A 需要旧版 `requests 2.25`，项目 B 需要新版 `requests 2.32`，全装到系统里会打架！`python3 -m venv .venv` 会创建一个独立小盒子，只装这个项目自己的依赖包。

#### 动手实操 / 真实示例
> **运行环境**：Linux / WSL2 / macOS（需 Python 3.8+）。

```bash
mkdir -p ~/py-lab && cd ~/py-lab

cat << 'EOF' > parse_log.py
# 实用小工具：统计日志里各个状态码出现的次数，超过阈值打印告警
from pathlib import Path

log_file = Path("/tmp/access.log")
if not log_file.exists():
    print(f"找不到测试日志 {log_file}，先生成一份示例...")
    log_file.write_text(
        "192.168.1.10 GET / 200\n"
        "192.168.1.20 GET /api 500\n"
        "192.168.1.30 GET /pay 502\n"
        "192.168.1.10 POST /login 200\n"
        "192.168.1.20 GET /api/v2 500\n",
        encoding="utf-8",
    )

counts = {}  # 空字典：{状态码: 次数}

with log_file.open("r", encoding="utf-8") as f:
    for line in f:
        parts = line.strip().split()   # 去掉首尾换行并按空格切片成列表
        if len(parts) < 4:
            continue                   # 跳过残缺行，防报错
        code = parts[3]                # 列表从 0 开始数，parts[3] 是第 4 列
        counts[code] = counts.get(code, 0) + 1

print("状态码统计结果：", counts)

error_5xx = sum(v for k, v in counts.items() if k.startswith("5"))
if error_5xx >= 2:
    print(f"[ALERT] 发现 {error_5xx} 次 5xx 服务端异常，请立刻排查！")
EOF

python3 parse_log.py
```

#### 新手最容易踩的坑
1. **缩进混用 Tab 和空格**：Python 对缩进极其严格，一混用就报 `IndentationError`。编辑器里统一设成“按 Tab = 4 个空格”。
2. **数列表下标忘了从 `0` 开始**：第 1 个元素是 `parts[0]`，第 4 个元素是 `parts[3]`，超出长度会报 `IndexError`。
3. **直接 `sudo pip install` 污染系统 Python**：可能把 Ubuntu 自己依赖的包版本搞乱。用 `python3 -m venv .venv && source .venv/bin/activate` 在独立环境里装包。

#### 小练习与思考
1. 修改 `parse_log.py`，让它顺便统计出**访问次数最多的 IP**（即第 1 列 `parts[0]`）并打印出来。
2. 为什么字典里要用 `counts.get(code, 0) + 1` 而不是直接 `counts[code] + 1`？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 再建一个 `ip_counts = {}`，在循环里加 `ip = parts[0]; ip_counts[ip] = ip_counts.get(ip, 0) + 1`，最后用 `top_ip = max(ip_counts, key=ip_counts.get)` 就能找出最忙的 IP！
2. 第一次遇到某个状态码（如 `"200"`）时，它还不在字典里，直接写 `counts[code]` 会报 `KeyError` 崩溃；`.get(code, 0)` 表示“找不到就默认返回 0”。

</details>

---

### 第 22 课：Python 最小入门（下）：调用接口、解析 JSON、网站存活检测脚本
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**学会“请求网页 + 读懂 JSON + 抓异常不崩”，你就能自己写小巡检脚本、对接企业微信/钉钉/飞书告警机器人，把枯燥的值班活自动化。**

#### 核心知识（大白话精讲）
- **JSON**：几乎所有现代 API 接口返回的数据格式，长这样：`{"status": "ok", "latency_ms": 120, "tags": ["prod", "api"]}`。Python 的 **`json.loads()`** 把它秒变字典，**`json.dumps()`** 把字典变回 JSON 文字。
- **`try ... except`（安全气囊）**：网络随时可能超时或断线。不套安全气囊，巡检 10 个网站时第 1 个超时脚本就整个崩了；套上后可以捕获异常、打印 `[DOWN]` 并继续检查剩下 9 个！
- **只用 Python 标准库 `urllib.request`**：好处是零安装依赖，扔到任何一台干净 Linux 服务器上都能直接跑！

#### 动手实操 / 真实示例
> **运行环境**：Linux / WSL2 / macOS（纯标准库，无需 `pip install`）。

```bash
cat << 'EOF' > ~/py-lab/health_check.py
import json
import os
import sys
import time
import urllib.error
import urllib.request

# 优先从环境变量读取目标列表（逗号分隔），否则用默认演示地址
raw_urls = os.getenv("CHECK_URLS", "https://example.com,http://127.0.0.1:59999/health")
URLS = [u.strip() for u in raw_urls.split(",") if u.strip()]
TIMEOUT = float(os.getenv("CHECK_TIMEOUT", "5"))

results = []
failed = 0

for url in URLS:
    start = time.perf_counter()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "OpsHealthCheck/1.0"})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            code = resp.status
            ms = round((time.perf_counter() - start) * 1000, 1)
            ok = 200 <= code < 400
            results.append({"url": url, "ok": ok, "code": code, "ms": ms})
            if not ok:
                failed += 1
    except urllib.error.HTTPError as e:
        ms = round((time.perf_counter() - start) * 1000, 1)
        results.append({"url": url, "ok": False, "code": e.code, "ms": ms})
        failed += 1
    except Exception as e:
        ms = round((time.perf_counter() - start) * 1000, 1)
        results.append({"url": url, "ok": False, "error": str(e), "ms": ms})
        failed += 1

print(json.dumps({"failed": failed, "results": results}, ensure_ascii=False, indent=2))
sys.exit(1 if failed > 0 else 0)  # 有失败就返回退出码 1，方便对接 CI/CD 和监控！
EOF

python3 ~/py-lab/health_check.py; echo "退出码: $?"
```

#### 新手最容易踩的坑
1. **发起网络请求不设 `timeout`**：对方服务器卡死不回话，你的脚本就会永远挂在那里不动！**铁律：任何 HTTP 请求必须带 `timeout`。**
2. **用 `except:` 啥都不写直接 `pass` 吞掉报错**：出问题连错在哪都不知道，排错噩梦。至少要把异常原因 `str(e)` 打印进日志。
3. **检查脚本永远返回退出码 `0`**：CI/CD 流水线和监控系统靠退出码判断是否失败，失败时记得 `sys.exit(1)`。

#### 小练习与思考
1. 运行 `CHECK_URLS="https://example.com" python3 ~/py-lab/health_check.py; echo "退出码: $?"`，观察返回 JSON 与退出码的变化。
2. 思考一下：如果脚本需要把告警发到钉钉/飞书 Webhook 机器人，你应该把 Webhook 地址写死在 Python 代码里，还是放进环境变量里？为什么？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 如果当前环境能正常访问 `example.com`，会返回 `"failed": 0`、`"ok": true`、`"code": 200`，且退出码是 `0`。
2. 必须放进**环境变量**（或密钥管理系统）！因为 Webhook URL 里通常包含签名 Token，一旦提交进 Git 仓库，别人就能冒充你往公司群里刷假告警甚至垃圾消息。

</details>

---

## 阶段四：Linux 进阶运维、服务器体检与虚拟化常识（第 23～26 课）

> **阶段目标**：服务器半夜报“磁盘 100%”或“CPU 卡死”时，能像经验丰富的医生一样按步骤体检找出病根；筑牢基础防黑意识；顺带认识传统公司的虚拟机混跑环境。

### 第 23 课：硬盘、挂载、打包压缩与“磁盘爆满”排查
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**新买的硬盘就像一块毛坯空地，要经过“分区 → 格式化（建文件系统） → 挂载（挂到某个目录门牌上）”才能往里搬文件；而“磁盘满”不只有容量满，还有“文件名卡片（inode）发完了”和“删了但被程序抓着不放”两大经典奇案！**

#### 核心知识（大白话精讲）
- **挂载（Mount）**：在 Linux 里，一块新硬盘（比如 `/dev/sdb1`）没有 `D:` 盘符，你必须把它“挂”到某个空目录上（比如 `/data`），以后往 `/data` 写文件，实际上就写进这块新硬盘。开机自动挂载写在 **`/etc/fstab`** 里。
- **LVM（逻辑卷管理）**：简单理解为“能随时拼乐高扩容的硬盘池”——以后硬盘不够，云上加块盘就能无缝把 `/data` 撑大，不用搬家。
- **面试必考的“磁盘爆满”三连查**：
  1. **`df -h`（看剩余空间）**：是不是容量真到 `100%` 了？
  2. **`df -i`（看 inode 数量）**：**超经典大坑！** 磁盘明明还有 50% 空余，却报 `No space left on device`！因为有人往里塞了几百万个 1 字节的碎小文件，把文件索引编号（inode）用光了！
  3. **`lsof +L1`（查“鬼文件”）**：**另一个面试必考坑！** 你明明 `rm` 删掉了 50GB 的大日志，`df -h` 却纹丝不动！因为某个正在运行的进程还捏着这个文件的句柄没放手（只有重启/让该进程重新打开日志，空间才会真正归还系统！）。

#### 动手实操 / 真实示例
> **运行环境**：Linux / WSL2。

```bash
# 1. 磁盘与分区体检
lsblk                                   # 树形看所有硬盘和挂载点
df -h                                   # 查各分区容量百分比（-h 人类易读 GB/MB）
df -i                                   # 查各分区 inode 文件数使用率！

# 2. 逐层揪出“是谁吃光了硬盘”（从 / 或 /var 开始往下钻）
sudo du -sh /* 2>/dev/null | sort -hr | head -n 10
sudo du -sh /var/log/* 2>/dev/null | sort -hr | head -n 10

# 3. 排查“已经 rm 删掉、但进程还攥着不放”的空间占用！
sudo lsof +L1 2>/dev/null | head -n 20

# 4. 打包压缩常用三连（c创建 x解压 z用gzip t预览 f指定文件名）
tar -czf /tmp/notes.tar.gz ~/linux-lab/notes    # 打包压缩
tar -tzf /tmp/notes.tar.gz                      # 不解压先看看里面有啥
tar -xzf /tmp/notes.tar.gz -C /tmp/restore/     # 解压到指定目录（需先 mkdir -p）
```

> **三平台速记（macOS / Windows）**：
> - **macOS**：`df -h`、`du -sh *`、`tar`、`lsof` 可直接用；查看硬盘列表用 **`diskutil list`**（无 `lsblk`）。
> - **Windows（原生 PowerShell）**：查磁盘剩余用 `Get-PSDrive -PSProvider FileSystem`（或 `Get-Volume`），图形化用「磁盘管理」；`lsblk`/`df -i`/`lsof +L1` 属于 Linux 排查重点，请进 **WSL2 Ubuntu** 或云测试机实操。

> **安全清空正在被写入的大日志**（代替直接 `rm` 导致空间不释放！）：  
> **`truncate -s 0 /var/log/huge.log`** 或 **`> /var/log/huge.log`**（把文件内容截断清零，进程继续正常往里写，空间瞬间释放！操作前确认是可丢弃的日志，不要对数据库文件这么做！）。

#### 新手最容易踩的坑
1. **改完 `/etc/fstab` 不验证就重启**：写错一行可能导致服务器开机卡死在紧急救援模式！**铁律：改完立刻运行 `sudo mount -a` 测试（无报错才行），并且挂数据盘加上 `nofail` 选项。**
2. **线上磁盘满直接 `rm` 大日志**：空间没回来，应用还继续往看不见的旧文件里狂写直到彻底挂死。正解是先 `truncate` 或配置 **`logrotate`** 自动切割旧日志。
3. **忘了 `du` 统计慢**：生产机上挂着百万小文件的大目录直接 `du -sh /` 可能卡很久，尽量先用 `df -h` 锁定哪个分区满了，再针对那个分区往下查（推荐安装可视化交互神器 **`ncdu`**）。

#### 小练习与思考
1. 运行 `df -h` 和 `df -i`，记录你当前根分区 `/` 的容量使用率与 inode 使用率分别是多少？
2. 面试官问你：“服务器告警磁盘 100%，你进去 `du -sh /*` 加起来明明只用了 20G，但硬盘总共有 100G，怎么回事？”请你给出 2 个最常见的原因。

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 大多数健康系统两者都远低于 80%；如果看到 `IUse%` 接近 `100%`，就要重点找碎小文件最多的目录（如邮件队列、PHP session、缓存碎文件）。
2. 最常见 2 个原因：① **有大文件被 `rm` 删除但仍被某运行中的进程打开占用**（用 `lsof +L1` 找到对应进程，重新加载日志或重启释放）；② **挂载点下面盖住了旧文件**（比如往 `/data` 写了 80G 文件，后来又把新硬盘挂载到 `/data`，原 80G 文件被“遮挡”在底层看不见但仍占着根分区空间，排查需看卸载或 bind mount 底层根目录）。

</details>

---

### 第 24 课：CPU、内存、磁盘 IO 卡顿体检
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**看懂服务器的体检单，就像去医院分清“是大脑烧了（CPU）、桌子堆满了（内存）、还是仓库取货太慢（硬盘 IO）”。**

#### 核心知识（大白话精讲）
**1. 两个常被混淆的 CPU 指标**：
- **CPU 使用率（%）**：厨师此刻炒菜有多忙（0%～100%）。
- **Load Average（平均负载）**：看 `uptime` 或 `top` 右上角的 3 个数字（1 分钟、5 分钟、15 分钟平均值）——它代表**“正在炒菜 + 排队等锅的人总数”**！
  - 比如一台 **4 核 CPU** 的机器：Load = `2.0` 挺轻松，Load = `4.0` 刚好满负荷，Load = `12.0` 就是严重排队！
  - **经典坑**：Load 很高但 CPU 使用率很低！说明大家不是在算数学，而是在**等慢硬盘 IO**（状态 `D` 不可中断睡眠）！

**2. 看懂 `free -h` 里的内存（新手 99% 会看错！）**：  
Linux 有个好习惯：**把空闲内存顺手借来当“文件缓存（buff/cache）”加速读写**。所以看到 `used` 很高、`free` 很小**千万别慌！** 真正还剩多少能给新程序用的内存，**永远看 `available` 那一列！**

**3. 谁突然杀掉了我的程序？——查 OOM Killer**：  
当物理内存彻底吃爆时，Linux 内核会派出“内存警察”**OOM Killer**（Out Of Memory Killer），挑一个最占内存的进程一刀砍死（退出码 **`137`**！），并在系统日志留下作案记录。

#### 动手实操 / 真实示例
> **运行环境**：Linux / WSL2。

```bash
uptime                          # 一眼看运行多久、1/5/15 分钟平均负载 Load Average
nproc                           # 看这台机器有几个 CPU 核心（判断 Load 高不高全靠它！）
free -h                         # 看内存：重点盯 available 列，别被 buff/cache 吓到！

# 非交互式打印一次最耗 CPU / 内存的前 5 个进程（写排障截图超清爽）
ps aux --sort=-%cpu | head -n 6
ps aux --sort=-%mem | head -n 6

# 动态监控神器（按 q 退出；top 里按 P 按 CPU 排，按 M 按内存排）
htop                            # 比 top 更直观（未装用 top 即可）

# 快速查看最近有没有发生 OOM 强杀内存事件！
sudo dmesg -T | grep -iE "killed process|out of memory" | tail -n 10

# 进阶 IO 观察（需 sudo apt install -y sysstat）
vmstat 1 5                      # 每 1 秒采样一次，共 5 次（重点看 wa 列 IO 等待、si/so swap）
# iostat -xz 1 3                # 看哪块硬盘读写 %util 跑满 100%
```

> **三平台速记（macOS / Windows）**：
> - **macOS**：核数用 `sysctl -n hw.ncpu`，内存快照用 `vm_stat`，综合看「活动监视器」或 `brew install htop`；`free -h`/`dmesg`/`iostat` 请在 Linux 或云服务器实操。
> - **Windows（原生 PowerShell）**：看 CPU/内存前 5 进程用 `Get-Process | Sort-Object CPU -Descending | Select-Object -First 5`，直观体检用「任务管理器 / 资源监视器」；`free -h`/`vmstat` 请进 **WSL2 Ubuntu** 练。

#### 新手最容易踩的坑
1. **看 `free -h` 发现 `free` 只剩 100MB 就半夜拉警报扩容**：只要 `available` 还有好几个 G，系统健康得很，那是内核在帮你缓存热文件。
2. **只看 CPU 和内存正常，忘了查 `wa`（IO wait）**：数据库或大日志狂写磁盘时，CPU 往往只占 20%，但系统卡成幻灯片，全卡在 `wa` 上！
3. **看到一大堆 `Swap` 在频繁读写（`vmstat` 里 `si/so` 不为 0）**：Swap 是借硬盘充当内存，速度比真内存慢几百倍，说明真内存已经严重吃紧了。

#### 小练习与思考
1. 运行 `nproc`、`uptime` 和 `free -h`，结合今天学的知识写出你这台机器的 3 行“健康体检结论”。
2. 一台 **2 核 CPU** 的服务器，Load Average 显示 **`10.50, 9.80, 8.20`**，但 CPU 用户态 `us` 只有 `12%`、`wa` 高达 `75%`。请问瓶颈最可能出在哪里？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 示例结论：“本机 4 核 CPU，近 5 分钟负载 0.35（远低于 4，很轻松）；内存总计 7.8G，available 可用 5.2G（健康）。”
2. 瓶颈在 **磁盘 IO（读写太慢或被某程序打爆）**！因为 `wa` 高达 75%，大量进程卡在等待硬盘返回数据（`D` 状态），抬高了平均负载，但 CPU 实际上很闲。下一步应使用 `iotop` / `iostat -xz 1` 找是谁在狂读狂写磁盘。

</details>

---

### 第 25 课：服务器基础安全与防黑常识
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**一台刚买来的公网服务器，只要开着 22 端口弱密码，几分钟内就会被全球黑客机器人疯狂猜密码！防黑的核心就 8 个字：密钥登录、最小权限。**

#### 核心知识（大白话精讲）
黑客攻击入门服务器 90% 靠的不是电影里的炫酷零日漏洞，而是**最朴素的 4 招**：猜弱 SSH 密码、扫暴露的 Redis/数据库、钻长期没打补丁的旧软件漏洞、利用 `root` 过度授权。

对应 **最实用 5 道防线**：
1. **SSH 密钥登录（代替密码）**：在自己电脑生成一对钥匙（`id_ed25519` 私钥留自己电脑 + `id_ed25519.pub` 公钥放到服务器 `~/.ssh/authorized_keys`）。想暴力猜破 256 位随机密钥比中彩票难一万亿倍！
2. **禁 `root` 直接密码登录**：平时用普通用户 + `sudo`。
3. **只开必要端口**：除了 22（最好限定办公室/跳板机 IP）、80、443，其他端口（数据库、管理后台、监控）全部关在防火墙/安全组里面。
4. **`fail2ban` 自动拉黑**：谁 5 分钟内连续输错 5 次密码，自动把他的 IP 关进小黑屋几小时。
5. **定期更新安全补丁 & 看登录审计**：知道谁什么时候登过你的服务器。

#### 动手实操 / 真实示例
> **运行环境**：Linux / macOS / Windows 10·11 原生 PowerShell **均内置 `ssh-keygen`**（Windows 密钥默认存在 `C:\Users\你的用户名\.ssh\id_ed25519`；注：`ssh-copy-id` 在 Windows 原生无内置，可手动把 `.pub` 内容追加到服务器 `~/.ssh/authorized_keys`，或进 WSL2 用 `ssh-copy-id`）；后半段 `sshd` 加固仅在**测试 Linux 服务器**上操作。

```bash
# 1. 在你自己的电脑生成现代推荐的 ed25519 密钥对（建议给私钥设个 passphrase 口令！）
ssh-keygen -t ed25519 -C "alice-laptop"
# 默认生成：~/.ssh/id_ed25519（私钥，绝不外泄！）和 ~/.ssh/id_ed25519.pub（公钥）

# 2. 把公钥送到服务器（自动配置好权限）
# ssh-copy-id -i ~/.ssh/id_ed25519.pub alice@203.0.113.10

# 3. 验证用密钥能无密码登进去之后，再加固 /etc/ssh/sshd_config：
#    PermitRootLogin no
#    PasswordAuthentication no
#    PubkeyAuthentication yes
# 【保命操作顺序】：
#   ① 先运行 sudo sshd -t 检查配置语法！
#   ② sudo systemctl reload ssh（不会踢掉当前窗口！）
#   ③ 保留当前窗口别关！！新开一个终端窗口确认能用密钥正常 SSH 登录且能 sudo！
#   ④ 确认成功后再关旧窗口！

# 4. 查看最近的登录记录和可疑爆破尝试
last -n 10                                  # 最近成功登录记录
sudo grep -i "Failed password" /var/log/auth.log | tail -n 10  # 看看有多少机器人在撬你门
```

#### 新手最容易踩的坑
1. **改完 `PasswordAuthentication no` 就立刻关掉当前 SSH 窗口**：万一刚才公钥没放对位置，你自己就被永久锁在服务器门外了！（只能去云平台网页 VNC 救援台修）。
2. **以为把 SSH 端口从 22 改成 2222 就能防黑**：只能挡掉极少量低端扫描，真正管用的是**密钥登录 + 防火墙限来源 IP**。
3. **不看登录审计，中了挖矿木马都不知道**：平时感觉 CPU 突然 100%，用 `top`、`last`、`crontab -l` 检查一下有没有不认识的异常进程和定时任务。

#### 小练习与思考
1. 如果你把 `~/.ssh/id_ed25519.pub` 误发进了微信群，需要立刻作废这把钥匙吗？如果误发的是 `id_ed25519`（没有 `.pub` 后缀）呢？
2. 执行 `ssh-keygen` 时如果不小心覆盖了旧密钥会怎样？所以平时生成多把钥匙可以怎么命名？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 误发 `.pub` **公钥**不会导致他人直接登录（公钥本来就是锁，公开无妨）；但一旦误发了**私钥** `id_ed25519`，必须**立刻**从所有服务器的 `~/.ssh/authorized_keys` 里删除对应公钥，并重新生成新密钥对！
2. 覆盖后原本靠旧钥匙登录的服务器就登不上去了！可以使用 `-f ~/.ssh/id_ed25519_work` 指定不同文件名，并在 `~/.ssh/config` 里按主机指定使用哪把钥匙。

</details>

---

### 第 26 课：虚拟化与传统公司混跑常识（VMware/KVM/Proxmox 与 Windows Server）
> **标签**：选修加分 | **里程碑**：M3

#### 一句话搞懂
**虽然互联网大厂全在讲 Docker 和 K8s，但当你去传统企业、国企、银行或做项目实施时，经常碰上“楼下跑着 VMware/KVM 虚拟机、隔壁还站着几台 Windows Server”——听懂它们就不会进门懵圈。**

#### 核心知识（大白话精讲）
**1. 虚拟化（Virtualization）是干嘛的？**  
一台花 10 万元买的强壮物理服务器（128 核 CPU、512G 内存），如果只跑一个小网站太浪费了。**Hypervisor（虚拟机管理程序）**能把它切分成 20 台互相完全独立的“虚拟电脑（VM）”，每台都能装自己独立的操作系统（有的跑 Ubuntu，有的跑 Windows Server）。

| 常见平台 | 一句话认识 | 常见出没地 |
| :--- | :--- | :--- |
| **VMware ESXi / vSphere** | 老牌商业霸主，功能强界面成熟（收费贵） | 传统大企业、银行、医院、政府机房 |
| **KVM** | Linux 内核自带的免费开源虚拟化底座 | **阿里云、腾讯云、AWS 底层大多靠它！** |
| **Proxmox VE（PVE）** | 开源好用的“平替版 VMware”，同时管 VM 和容器 | 中小公司私有云、技术爱好者家庭实验室 |

**两个常用词**：
- **快照（Snapshot）**：给虚拟机拍一张“此刻状态照片”，升级系统前拍一下，升挂了 10 秒钟整机还原！（注意：快照不能当长期备份，且留太多会拖慢磁盘。）
- **热迁移（Live Migration）**：物理机要修主板？把上面正在跑的虚拟机几乎无感地“搬家”到另一台物理机上！

**2. Windows Server 常识（混跑环境必备印象）**：
- 远程桌面协议叫 **RDP**，默认端口 **`3389`**（同样严禁裸露公网！）；
- **AD 域控（Active Directory）**：管全公司员工账号密码和电脑权限的“总户籍处”；
- **IIS**：Windows 上的网页服务器（相当于 Linux 的 Nginx）；
- **PowerShell**：Windows 的现代化命令行（比老 `cmd` 强得多）。

#### 动手实操 / 真实示例
> **运行环境**：Linux（查看当前机器是不是跑在虚拟机里、是什么虚拟化技术）；Windows PowerShell 对比体验。

```bash
# 在 Linux 上一秒看穿：自己是在物理机上，还是某种虚拟机里？
systemd-detect-virt || true        # 可能输出 kvm / vmware / microsoft / none（物理机）
lscpu | grep -iE "model name|hypervisor|virtualization"
```

```powershell
# 在 Windows PowerShell 里体验与 Linux 对应的日常检查命令
Get-Process | Sort-Object CPU -Descending | Select-Object -First 5   # 对应 top 看 CPU
Get-NetTCPConnection -State Listen | Select-Object LocalAddress, LocalPort -First 10  # 对应 ss
Test-NetConnection -ComputerName example.com -Port 443               # 对应 nc -zv
```

#### 新手最容易踩的坑
1. **把虚拟机快照长期当成正式备份**：快照依赖原虚拟磁盘存在，一旦底层硬盘损坏，原盘和快照一起报废；且长期挂着老快照会严重拖慢硬盘读写。
2. **把 RDP `3389` 端口直接暴露到公网**：Windows 服务器的 3389 是勒索病毒最爱扫的目标之一，必须走 VPN / 堡垒机访问。
3. **非此即彼地认为“有了容器就没有虚拟机了”**：真实生产里最常见的是**套娃组合**——物理机 → KVM/VMware 虚拟机 → 虚拟机里跑 Linux → Linux 里跑 Docker / K8s！

#### 小练习与思考
1. 如果你用一台装有 64G 内存的物理机，需要同时给财务部跑一套老的 Windows 财务软件（只支持 Windows Server），给开发部跑一套 Linux + Docker 网站，你应该怎么搭最合理？
2. 为什么说云平台本质上也是利用了虚拟化技术？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 在物理机上安装 Hypervisor（如 KVM/PVE 或 VMware ESXi），开 2 台虚拟机：一台装 Windows Server 跑财务软件，一台装 Ubuntu Linux 在里面部署 Docker 和网站，既互不干扰又吃满硬件资源。
2. 因为云厂商买了数以万计的超大物理机，通过 KVM 等虚拟化技术切分成成千上万台弹性云服务器（ECS/EC2），按小时/按月租给不同客户且彼此隔离。

</details>
