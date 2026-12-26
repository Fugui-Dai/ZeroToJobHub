# Nginx 全栈运维毕业大项目（可运行练习模板）

一套零基础也能一键跑起来的 **Nginx 1.30 统一网关 + 双后端负载均衡 + MySQL 8.4 LTS + Redis 8（兼容 Valkey） + Prometheus v3 LTS + Grafana 13 + Alertmanager** 练习平台，可直接作为你简历里的实战项目底座。

## 目录结构

```text
graduation-project/
├── .env.example              # 环境变量模板（复制为 .env 后改密码）
├── .gitignore                # 防止把 .env / 备份 / 日志提交到 Git
├── docker-compose.yml        # 一键编排全部服务（已配日志轮转上限）
├── nginx/
│   ├── nginx.conf            # 全局配置：JSON 日志、proxy_cache、geo/map 限流白名单
│   └── conf.d/
│       └── app.conf          # 站点配置：负载均衡、缓存、限流、安全加固、stub_status
├── web/
│   ├── index.html            # 可视化测试面板（点按钮亲眼看负载均衡/缓存/限流）
│   └── 404.html              # 自定义中文 404 页面
├── api/
│   └── app.py                # 零依赖 Python 测试后端（带 /api/info /api/login /health）
├── monitoring/
│   ├── prometheus.yml        # 采集 Nginx 和节点指标
│   ├── alerts.yml            # 告警规则（Nginx 宕机 / 节点失联）
│   └── alertmanager.yml      # 告警路由模板（可对接飞书/钉钉/邮件 Webhook）
└── scripts/
    ├── backup.sh             # Linux / Mac / WSL 2 自动备份脚本（含 7 天清理）
    └── backup.ps1            # Windows 原生 PowerShell 自动备份脚本（含 7 天清理）
```

## 快速启动（3 步，Linux / Mac / Windows 全兼容）

**Linux / Mac（终端） / Windows WSL 2：**
```bash
# 1. 复制环境变量文件（请自行修改里面的密码）
cp .env.example .env

# 2. 一键拉起全套服务
docker compose up -d

# 3. 查看全部容器状态（等待约 15 秒让 MySQL 初始化完成）
docker compose ps
```

**Windows（PowerShell）：**
```powershell
# 1. 复制环境变量文件（请自行修改里面的密码）
Copy-Item .env.example .env

# 2. 一键拉起全套服务
docker compose up -d

# 3. 查看全部容器状态
docker compose ps
```

启动后打开浏览器访问：
- **业务网站 & 互动测试面板**：`http://127.0.0.1:8080/`
- **Prometheus 指标中心**：`http://127.0.0.1:9090/`
- **Alertmanager 告警中心**：`http://127.0.0.1:9093/`
- **Grafana 监控大屏**：`http://127.0.0.1:3000/`（账号密码见 `.env`；首次登录后添加数据源 `http://prometheus:9090`）

> Windows / macOS 的 Docker Desktop 用户提示：`node-exporter` 默认指标反映容器宿主机（虚拟机）环境；部署到真实 Linux 服务器时，按 `docker-compose.yml` 注释打开宿主机挂载即可采集真实主机磁盘与内存。

## 必做 5 项简历级实验（做完就有真实数据写进简历！）

### 实验 1：亲眼验证负载均衡
```bash
# Linux / Mac / WSL 2
for i in $(seq 1 8); do curl -s http://127.0.0.1:8080/api/info; echo; done
```
```powershell
# Windows PowerShell
1..8 | ForEach-Object { curl.exe -s http://127.0.0.1:8080/api/info; "" }
```
你会看到请求按权重在 `api-1`（weight=2）和 `api-2`（weight=1）之间分发！

### 实验 2：故障注入（验证无感切换）
```bash
# 故意停掉 api-1，模拟后端宕机
docker compose stop api-1
# 连续请求依然全部 200，自动由 api-2 兜底！（Windows 可换上面的 PowerShell 循环）
for i in $(seq 1 6); do curl -s http://127.0.0.1:8080/api/info; echo; done
# 恢复 api-1
docker compose start api-1
```

### 实验 3：验证服务端缓存（`proxy_cache`）
```bash
# Linux / Mac / WSL 2（Windows PowerShell 把 grep 换成 findstr，curl 换成 curl.exe）
curl -I http://127.0.0.1:8080/api/public-list | grep -i X-Cache-Status   # 第 1 次：MISS
curl -I http://127.0.0.1:8080/api/public-list | grep -i X-Cache-Status   # 第 2 次：HIT
```

### 实验 4：验证限流返回 `429`（本地默认已关闭白名单，直接刷就能触发！）
```bash
# Linux / Mac / WSL 2
for i in $(seq 1 30); do
  curl -s -o /dev/null -w "%{http_code} " http://127.0.0.1:8080/api/login
done
echo
```
```powershell
# Windows PowerShell（注意用 curl.exe！）
1..30 | ForEach-Object { curl.exe -s -o NUL -w "%{http_code} " http://127.0.0.1:8080/api/login }; ""
```

### 实验 5：压测与备份恢复演练
```bash
# 压测（Linux/WSL 2: sudo apt install wrk；Mac: brew install wrk）
wrk -t2 -c50 -d15s http://127.0.0.1:8080/api/public-list

# 执行备份脚本（Linux / Mac / WSL 2）
chmod +x scripts/backup.sh
./scripts/backup.sh

# Windows 原生 PowerShell（无需 WSL 2）：
# .\scripts\backup.ps1
```

## 停止与清理
```bash
# 停止服务（保留数据库数据卷）
docker compose down

# ⚠️ 只有确认想彻底清空测试数据时才加 -v！
# docker compose down -v
```
