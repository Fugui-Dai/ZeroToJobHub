# 配套可运行练习文件包（`labs/`）

这里放着教程里最核心、最常用到的练习文件，**Windows（WSL2）/ macOS / Linux 三平台通用**！

> **Windows 特别提醒**：强烈建议把整个 `labs/` 文件夹复制到你的 **WSL2 Ubuntu 家目录**（如 `~/labs`）下再运行，速度更快、文件权限与 `LF` 换行符也更省心。

## 目录说明

| 目录 | 文件 | 怎么练 |
| :--- | :--- | :--- |
| `01_logs_and_scripts/` | `access.log`、`app.jsonl`、`hosts.txt`、`parse_log.py`、`backup_configs.sh` | 练习 `grep/awk/sed`、Python 日志清洗、笔试真题 Top 10 IP 与 5xx 统计、Shell 自动备份 |
| `02_web_compose/` | `compose.yaml`、`compose.prod.yaml`、`.env.example`、`api/`、`nginx/`、`db/` | 一键拉起 **Nginx + Python API + PostgreSQL + Redis** 生产级四件套（含健康检查、内网隔离、非 root、优雅停机） |
| `03_ops_configs/` | `logrotate-myapp.conf`、`loadtest.js` | 学习 Linux `logrotate` 日志切割与 `k6` 压测脚本（仅限压测自己的测试环境！） |
| `04_k8s_and_ci/` | `kustomize/`、`github-actions-ci.yml` | 学习 K8s 原生 `Kustomize` 多环境覆盖与 GitHub Actions CI + Trivy 安全门禁 |

## 快速体验命令（三平台终端通用）

### 1. 跑日志统计与笔试真题（第 6 / 21 / 83 课）
```bash
cd 01_logs_and_scripts
# 统计访问量 Top 10 IP
awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -n 10
# 统计 HTTP 5xx 错误占比（第 9 列是状态码）
awk '{t++} $9 ~ /^5[0-9][0-9]$/ {e++} END {printf "总数=%d, 5xx=%d, 占比=%.2f%%\n", t, e, (e/t)*100}' access.log
# 运行 Python 日志分析脚本（同时处理 access.log 和含坏行的 app.jsonl）
python3 parse_log.py
```

### 2. 一键启动四件套全家桶（第 44 / 79 课）
```bash
cd 02_web_compose
cp .env.example .env
# 提示：请用编辑器把 .env 里的示例密码改成你自己的随机强密码！
docker compose config
docker compose up -d --build
curl http://127.0.0.1:8080/
curl http://127.0.0.1:8080/health
docker compose ps
# 玩完停止（保留数据库卷）
docker compose down
```

### 3. 预览 Kustomize 渲染结果（附录 G）
```bash
kubectl kustomize 04_k8s_and_ci/kustomize/overlays/prod
```

## Windows 原生 PowerShell / macOS / Linux 小贴士

| 平台 | 运行 `01_logs_and_scripts` | 运行 `02_web_compose` |
| :--- | :--- | :--- |
| **Linux（Ubuntu/Rocky）** | 直接运行 `awk`、`python3 parse_log.py`、`chmod +x backup_configs.sh && ./backup_configs.sh` | `cp .env.example .env && docker compose up -d --build` |
| **macOS（Intel / Apple Silicon）** | 命令同 Linux；如需 `shellcheck` 用 `brew install shellcheck`；若要打包给 x86 Linux 服务器使用，加 `docker buildx build --platform linux/amd64` | 同 Linux；Docker Desktop 设置里可分配 4～6 GB 内存 |
| **Windows（推荐 WSL2 Ubuntu）** | 把 `labs/` 复制到 WSL2 的 `~/labs` 里跑，命令与 Linux 100% 相同！ | 同 Linux；Docker Desktop 确认开启 `WSL Integration` |
| **Windows（原生 PowerShell）** | `python parse_log.py`（检查 `python --version`）；搜日志用 `Select-String -Path access.log -Pattern "500"`；打包备份用 `Compress-Archive` | `Copy-Item .env.example .env`；`docker compose up -d --build`；**调 `curl` 请写 `curl.exe http://127.0.0.1:8080/health`！** |
