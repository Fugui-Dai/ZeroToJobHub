## 附录：高频命令与排障速查卡

> 建议把这一页打印出来或收藏在手机里，刚上手记不住命令时直接翻这里，**用多了自然就记住了，不用死背！**

### A. Linux 每天必用 20 条

| 场景 | 命令 | 人话说明 |
| :--- | :--- | :--- |
| 我在哪 / 看文件 | `pwd` / `ls -la` | 当前目录 / 列出全部文件（含隐藏文件与权限） |
| 切换 / 创建 / 删除 | `cd 目录` / `mkdir -p a/b` / `rm -i 文件` | `-p` 自动建父目录；删东西先确认 |
| 查看文件 / 实时看日志 | `less 文件` / `tail -f app.log` | 分页翻看 / 实时滚动盯最新日志 |
| 搜索文本 | `grep -rn "ERROR" ./logs` | 在目录里搜带 ERROR 的行并显示行号 |
| 查谁占了硬盘 | `df -h` / `du -sh * \| sort -hr` | 看磁盘剩余 / 统计当前文件夹大小并倒序 |
| 查内存 / CPU 进程 | `free -h` / `top`（或 `htop`） | 看剩余内存 / 实时看谁吃 CPU |
| 查端口谁在占 | `ss -tulpn` | 列出正在监听的 TCP/UDP 端口和进程 |
| 测试网页 / 测连通 | `curl -i http://127.0.0.1:8080` | 看 HTTP 状态码、响应头和内容 |
| 管理服务 | `systemctl status/restart/enable nginx` | 看状态 / 重启 / 设为开机自启 |
| 改权限 / 改归属 | `chmod 600 ~/.ssh/id_ed25519` / `chown u:g 文件` | 给私钥设仅自己可读 / 改文件主人 |

### B. Git 每天必用 10 条

```bash
git clone <仓库URL>          # 把远端项目下载到本地
git status                   # 查看哪些文件改了（随时敲，零风险）
git diff                     # 看具体改了哪几行
git add .                    # 把改动放进“暂存区”（准备打包存档）
git commit -m "说明改动"      # 正式存档（提交到本地历史）
git push                     # 推送到 GitHub / GitLab
git pull                     # 拉取别人最新的改动
git log --oneline -n 10      # 简洁查看最近 10 次存档
git switch -c feat/login     # 新建并切换到功能分支
git switch main              # 切回主分支
```

### C. Docker 高频速查

```bash
# 镜像
docker pull nginx:1.30-alpine          # 拉取指定版本镜像
docker images                          # 查看本地镜像
docker build -t myapp:1.0 .            # 根据当前目录 Dockerfile 打包
docker rmi myapp:1.0                   # 删除镜像

# 容器
docker run -d --name web -p 8080:80 --restart unless-stopped nginx:1.30-alpine
docker ps                              # 查看运行中的容器
docker ps -a                           # 查看全部容器（含已退出）
docker logs -f --tail 100 web          # 实时看最后 100 行日志
docker exec -it web sh                 # 进容器排查（有 bash 就用 bash）
docker inspect web                     # 查看容器全量 JSON 配置与状态
docker stats --no-stream               # 查看实时 CPU / 内存占用快照
docker stop web && docker rm web       # 先优雅停再删除

# Compose（现代 v5，无连字符，兼容原 v2 YAML）
docker compose up -d --build           # 后台构建并启动全家桶
docker compose ps                      # 看各服务状态
docker compose logs -f api             # 盯某个服务日志
docker compose down                    # 停止并删除容器与网络（保留命名卷）

# 清理（执行前看清楚提示！）
docker system df                       # 看 Docker 占了多少磁盘
docker image prune                     # 清理无标签的悬空镜像
```

### D. Kubernetes (`kubectl`) 高频速查

```bash
kubectl get nodes -o wide              # 看节点状态和 IP
kubectl get pods -A                    # 看所有命名空间里的 Pod
kubectl get svc,ingress -n prod        # 看服务与入口路由
kubectl describe pod <pod名> -n prod   # 查卡住原因（重点看最下面 Events！）
kubectl logs -f <pod名> -n prod        # 看当前容器日志
kubectl logs --previous <pod名> -n prod # 看上一次崩溃退出前的遗言日志！
kubectl exec -it <pod名> -n prod -- sh # 进 Pod 调试
kubectl apply -f app.yaml              # 应用配置清单
kubectl rollout status deploy/web -n prod # 盯发布进度
kubectl rollout undo deploy/web -n prod   # 一秒回滚上一版本！
kubectl top pods -n prod               # 看实时 CPU/内存（需 metrics-server）
```

### E. 线上排障“黄金 5 步口诀”

不管遇到网站打不开、容器崩溃还是服务器变卡，**不要慌，按顺序查**：

1. **看现象范围**：是“只有我打不开”，还是“所有人都打不开”？报错状态码是啥（4xx / 5xx / 超时）？
2. **看最近变更**：刚才是不是有人发版、改配置、动过防火墙或证书到期了？（**80% 的事故源于刚做的变更**）
3. **看资源底座**：硬盘满了吗（`df -h` + `df -i`）？内存爆了吗（`free -h` / OOM）？CPU 跑满了吗（`top`）？
4. **看日志与状态**：服务/容器/Pod 活着吗？`systemctl status`、`docker logs`、`kubectl describe` + `logs --previous` 里第一条 `ERROR` 是什么？
5. **先止血再查根因**：能回滚先回滚、能重启恢复先恢复业务，留好日志现场，事后再冷静复盘根因！

---

### F. Windows / macOS / Linux 三平台零基础环境搭建与命令对照

> 不管你现在手上用的是哪台电脑，照对应一节配好，**全书 85 课都能顺畅跟练！**

#### 1. Windows 10 / 11（推荐路线：WSL2 + Ubuntu + Docker Desktop）

```powershell
# ① 用「管理员身份」打开 PowerShell，一键安装 WSL2 和 Ubuntu 26.04 LTS（24.04 同样稳定可用）
wsl --install -d Ubuntu-26.04
# （装完重启电脑，首次打开 Ubuntu 会让你创建一个普通用户名和密码——记住输入密码时屏幕不显示星号，正常输完按回车！）

# ② 常用 WSL 维护命令（在 Windows PowerShell 执行）
wsl --status                  # 查看 WSL 版本（确保是 WSL 2）
wsl --update                  # 报错内核太旧时更新 WSL 内核
wsl -l -v                     # 查看已安装的 Linux 子系统与运行状态
wsl --shutdown                # 彻底重启 WSL2（改完 .wslconfig 或 systemd 后用）
```

**Windows 必避 4 个大坑**：
1. **Docker Desktop 安装勾选**：确认勾选 **`Use WSL 2 based engine`**；装完进 `Settings → Resources → WSL Integration` 打开 `Ubuntu-26.04` 开关，否则 Ubuntu 终端里敲 `docker` 会找不到！
2. **代码放哪才快？** 把练习项目放进 **Ubuntu 家目录 `~/...`**（速度极快、权限正常！），**不要**放在 `/mnt/c/Users/...` 里挂载给数据库或 `node_modules`（跨文件系统 IO 慢几倍且容易权限异常）。从 Windows 资源管理器访问 Ubuntu 文件只需在地址栏输 **`\\wsl$`**。
3. **CRLF 换行符报错 `\r: command not found`**：用 VS Code 编辑 `.sh` / `Dockerfile` 时，点右下角把 **`CRLF` 改成 `LF`**！
4. **控制 WSL2 内存防吃光 Windows 内存**：可在 `C:\Users\你的用户名\.wslconfig` 写入：
   ```ini
   [wsl2]
   memory=6GB
   processors=4
   ```
   然后执行 `wsl --shutdown` 生效。

#### 2. macOS（Intel / Apple Silicon M1～M4）

```bash
# ① 安装 macOS 最好的“应用商店” Homebrew（如未安装，见官网 https://brew.sh）
# ② 装好常用运维与云原生 CLI 工具
brew install git curl wget tree htop jq shellcheck
brew install kubectl kind helm k6 trivy

# ③ 安装 Docker Desktop（图形化安装也可直接用 brew）
# 官网下载时务必要认准芯片：M 系列选 "Apple Silicon"，老款 Intel 选 "Intel chip"！
brew install --cask docker
```

**macOS 必避 3 个大坑**：
1. **Apple Silicon（M 芯片）跨架构报错 `exec format error`**：本地是 `arm64`，大多数 Linux 云服务器是 `amd64`。打包给 Linux 服务器用的镜像务必加 **`docker buildx build --platform linux/amd64 ...`**（见第 46 课）！
2. **自带命令和 GNU Linux 参数略有不同**：比如 macOS 的 `sed -i` 要写成 `sed -i '' 's/a/b/g' file`、`ss` 不存在（可用 `lsof -iTCP -sTCP:LISTEN -nP` 代替）、`free -h` 不存在（可用 `vm_stat` 或活动监视器）。想用完整 Linux 命令可以装 `brew install coreutils` 或临时进 Docker `alpine`/`ubuntu` 容器练！
3. **没有原生的 `docker0` 网桥可供宿主机直接 `ping` 容器 IP**：Docker Desktop 在 macOS 里跑在轻量虚拟机内，请统一通过 **`-p` 端口映射** 访问容器（如 `http://localhost:8080`）。

#### 3. Linux（Ubuntu / Debian / Rocky Linux）

- **Ubuntu / Debian 系（新手首选）**：
  ```bash
  sudo apt update && sudo apt install -y git curl wget tree htop jq netcat-openbsd dnsutils mtr-tiny tcpdump shellcheck
  curl -fsSL https://get.docker.com | sh
  sudo systemctl enable --now docker
  sudo usermod -aG docker "$USER"   # 重新登录生效；多用户生产环境慎用！
  ```
- **Rocky Linux / AlmaLinux / RHEL / CentOS Stream 系**：
  ```bash
  sudo dnf install -y git curl wget tree htop jq nmap-ncat bind-utils mtr tcpdump ShellCheck
  # 按 Docker 官方文档添加 repo 安装 docker-ce docker-ce-cli containerd.io docker-compose-plugin
  sudo systemctl enable --now docker
  # 防火墙用 firewalld：sudo firewall-cmd --permanent --add-service=http && sudo firewall-cmd --reload
  ```
- **WSL2 开启 `systemd`（方便练第 6、11 课 `systemctl`）**：在 Ubuntu 里创建 `/etc/wsl.conf` 写入 `[boot]` 和 `systemd=true`，然后回 Windows PowerShell 跑 `wsl --shutdown` 再重开即可。

#### 4. 三平台日常命令一键对照表

| 常用操作 | Linux (Ubuntu/Rocky) | macOS (Terminal) | Windows (原生 PowerShell) |
| :--- | :--- | :--- | :--- |
| 当前目录 / 列文件 | `pwd` / `ls -la` | `pwd` / `ls -la` | `Get-Location` / `ls -Force` |
| 看文件内容 / 实时日志 | `cat` / `tail -f app.log` | `cat` / `tail -f app.log` | `Get-Content` / `Get-Content -Wait` |
| 搜关键词 | `grep -rn "ERR" .` | `grep -rn "ERR" .` | `Select-String -Path * -Pattern "ERR"` |
| 看本机 IP | `ip a` | `ifconfig` / `ipconfig getifaddr en0` | `ipconfig` |
| 看监听端口 | `sudo ss -tulpn` | `lsof -iTCP -sTCP:LISTEN -nP` | `Get-NetTCPConnection -State Listen` |
| 测远端端口通不通 | `nc -zv -w 3 host 443` | `nc -zv -w 3 host 443` | `Test-NetConnection host -Port 443` |
| 测 HTTP 接口 | `curl -i https://example.com` | `curl -i https://example.com` | `curl.exe -i https://example.com` *(加 `.exe`!)* |
| 查进程 | `ps aux` / `htop` | `ps aux` / `htop` | `Get-Process` |
| 装 CLI 软件 | `sudo apt install` / `sudo dnf install` | `brew install` | `winget install` |
| Docker 数据盘位置 | `/var/lib/docker` | VM 虚拟盘内 | WSL2 虚拟盘内 |

---

### G. 查漏补缺 4 个实战微专题

#### 1. `logrotate` 日志切割模板（配合第 23、50、81 课）
Docker 容器日志靠 `daemon.json` 轮转，但直接跑在宿主机上的 Nginx / Python / 自研老服务日志，**必须靠 Linux 自带的 `logrotate` 每天自动切割压缩，防爆盘！**

```text
# 放到 /etc/logrotate.d/myapp（详见配套 labs/03_ops_configs/logrotate-myapp.conf）
/var/log/myapp/*.log {
    daily                   # 每天切一次（也可改 weekly 或配合 size 100M）
    rotate 14               # 最多保留 14 份旧日志，再老自动删除
    missingok               # 日志文件不存在也别报错
    notifempty              # 空文件不切
    compress                # 旧日志 gzip 压缩省 80%+ 空间
    delaycompress           # 刚切下来的上一份先不压，防止进程还在收尾写入
    copytruncate            # 复制后清空原文件（无需重启老进程；支持信号重开的程序优先用 postrotate！）
}
```
手动演练校验（不真切文件！）：`sudo logrotate -d /etc/logrotate.d/myapp`；强行测试一次：`sudo logrotate -f /etc/logrotate.d/myapp`。

#### 2. `Kustomize` 免模板多环境覆盖（配合第 73、74 课）
很多团队觉得 Helm 模板语法 `{{ .Values.xxx }}` 太花哨，就会用 K8s 原生内置的 **`Kustomize`**（直接写纯 YAML！）：维护一份 `base/` 公共清单，再给 `dev/`、`prod/` 各自写一个小补丁 `overlays/`！

```yaml
# kustomization.yaml（prod 覆盖示例，详见配套 labs/04_k8s_and_ci/kustomize/）
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - ../../base
namePrefix: prod-
patches:
  - path: patch-replicas.yaml
images:
  - name: ghcr.io/your-org/demo-api
    newTag: v1.0.0
```
预览渲染结果：`kubectl kustomize labs/04_k8s_and_ci/kustomize/overlays/prod`；直接下发：`kubectl apply -k ...`（**ArgoCD 原生直接支持 Kustomize！**）。

#### 3. 数据库表结构迁移工具（Flyway / Alembic / Liquibase，配合第 29、44 课）
开发中表经常要“加一列、改个索引”。千万别靠口头喊运维去生产库手工粘贴 `ALTER TABLE`（测试库和生产库很快就会对不上！）。
- **核心做法**：把每次表结构改动写成**按版本号排序的 SQL 文件**（如 `V1__init.sql`、`V2__add_user_phone.sql`），提交进 Git 仓库，让迁移工具自动记录 `schema_history` 表：哪条跑过了绝不重跑，新来的按顺序执行！
- **常见工具**：Java/通用项目常用 **Flyway / Liquibase**，Python 常用 **Alembic**，Node/TS 常用 **Prisma Migrate**。
- **运维铁律**：改大表字段前先评估是否锁表，**先备份、先在预发库演练、遵循“先兼容新增→发代码→再删旧列”的扩缩步（Expand & Contract）**，否则回滚代码会报错！

#### 4. `kubeadm` 证书/升级常识 + 3 个高频云原生趋势词认识卡
- **`kubeadm` 集群证书到期排查**：自建 K8s 默认内部证书有效期 **1 年**！过期会导致 `kubectl` 全挂。巡检命令：`sudo kubeadm certs check-expiration`；升级小版本标准节奏是 **每次只跨 1 个次版本**（如 `1.36 → 1.37 → 1.38`），逐节点 **`drain` 驱逐业务 → 升级 `kubeadm/kubelet/kubectl` → `uncordon` 恢复调度**（先升级控制面，再逐台升工人节点）。
- **Istio / 服务网格（Service Mesh）**：给几百个微服务每个 Pod 旁边塞个透明小保姆（Sidecar 代理）或无 Sidecar（Ambient），统一搞定服务间自动加密（mTLS）、精细灰度切流、超时重试和调用观测，业务代码不用改！（小团队别盲上，太重。）
- **Cilium / eBPF**：现代超火的 Linux 内核黑科技（eBPF 允许安全高效地在内核里挂小探针），**Cilium** 用 eBPF 代替传统慢吞吞的 `iptables`，实现高性能 K8s 网络、NetworkPolicy 和零侵入可观测性（Hubble），面试提到加分！

---

### H. 配套可运行 `labs/` 练习文件包使用指南

教程同级目录已经帮你生成了即开即用的 **`labs/`** 文件夹，不用自己从零新建文件和抄长配置：

| 子目录 | 里面有什么 | 对应哪些课 |
| :--- | :--- | :--- |
| **`labs/01_logs_and_scripts/`** | 模拟 Nginx 日志 `access.log`、含坏行的 `app.jsonl`、`hosts.txt`、`parse_log.py`、`backup_configs.sh` | 第 6、18、19、21、83 课 |
| **`labs/02_web_compose/`** | 完整四件套：`compose.yaml` + `compose.prod.yaml` + `.env.example` + Python API（含 `/health` 与优雅停机 `SIGTERM`）+ 非 root `Dockerfile` + Nginx 反代 + `db/init.sql` | 第 20、37～45、49、79 课 |
| **`labs/03_ops_configs/`** | `logrotate-myapp.conf`（日志轮转）+ `loadtest.js`（`k6` 压测脚本） | 第 23、50、81、82 课 + 附录 G |
| **`labs/04_k8s_and_ci/`** | `kustomize/`（`base` + `overlays/prod`）+ `github-actions-ci.yml`（Buildx + Trivy 门禁模板） | 第 60、61、65、73、74、80 课 + 附录 G |

**3 分钟跑起 `labs/02_web_compose/` 完整全家桶（Windows WSL2 / macOS / Linux 命令完全一样！）**：

```bash
cd labs/02_web_compose
cp .env.example .env            # 先改成你自己的随机强密码！
docker compose config           # 先校验 YAML 语法
docker compose up -d --build    # 一键拉起 Nginx + API + PostgreSQL + Redis！
curl http://127.0.0.1:8080/     # 验证接口通畅
curl http://127.0.0.1:8080/health
docker compose logs -f api      # 查看结构化 JSON 日志
# 玩完停止（不加 -v 保留数据卷！）：docker compose down
```

### I. 祝你一路通关！

> 这本教程你可以反复翻阅：第一遍先抓大意和跑通 `labs/` 里的命令；等有了第一份工作或准备跳槽前，再重点重刷 **阶段八（Docker 原理与安全）**、**阶段十一（K8s 与可观测性）** 和 **阶段十二（项目与面试）**，每次重读都会有全新的收获。
