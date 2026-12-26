## 附录 A：零基础开机与开发急救课（工具 / 依赖 / Vim / 乱码时区 / 正则）

> **附录导读**：80% 的零基础新手不是败给 Redis 原理，而是第 1 天卡在“代码跑不起来、包下载失败、不小心进了 Vim 出不来、中文变问号”。把这一篇收藏好，遇到问题直接翻过来查！

---

### A.1 开发工具（IDE）与三语言依赖管理保姆清单

#### 1. 三平台基础工具一键安装速查（先装这几样就开工！）

| 工具 | **Windows（PowerShell + `winget`）** | **macOS（终端 + Homebrew `brew`）** | **Linux（Ubuntu/Debian `apt`）** |
| :--- | :--- | :--- | :--- |
| 包管理器 | 系统自带 **`winget`** | 先去 `brew.sh` 装 **Homebrew** | 系统自带 **`apt`** |
| **Git** | `winget install Git.Git` | `brew install git` | `sudo apt install -y git` |
| **Java 25 LTS** | `winget install EclipseAdoptium.Temurin.25.JDK` | `brew install --cask temurin@25` | `sudo apt install -y temurin-25-jdk`（Adoptium 源） |
| **Go** | `winget install GoLang.Go` | `brew install go` | 官网下载 tarball 解压至 `/usr/local/go` |
| **Python 3.15** | `winget install 9NQ7512CXL7T` → `py install 3.15`（Python Install Manager） | `brew install python` | `sudo apt install -y python3 python3-venv python3-pip` |
| **Docker** | `winget install Docker.DockerDesktop`（选 WSL2） | `brew install --cask docker`（或 OrbStack） | `curl -fsSL https://get.docker.com \| sh` |
| **k6 压测** | `winget install k6.k6` | `brew install k6` | 官方 apt 源 `sudo apt install -y k6` |
| **Redis 客户端** | `winget install Redis.RedisInsight`（最新 `v3.12`） | `brew install --cask redis-insight` | 官方 `.AppImage` / `.deb` 或 Docker 版 |

*(提示：在 Windows 上装完任何软件后，**关掉终端重新打开**，新加的 `PATH` 环境变量才会生效！)*

#### 2. 选一个顺手的代码编辑器（三平台均支持）

| 语言 | 新手首选（免费/社区版） | 必装核心插件 |
| :--- | :--- | :--- |
| **Java** | **IntelliJ IDEA**（Community 免费版够学全套） | Lombok、Chinese Language Pack（可选） |
| **Go** | **VS Code** 或 GoLand（付费/学生免费） | 官方 **Go** 插件（装完执行 `Go: Install/Update Tools`） |
| **Python** | **VS Code** 或 **PyCharm** Community | Python、Pylance、Ruff |
| **通用神器** | **DBeaver / DataGrip**（连 MySQL）、**Redis Insight / Another Redis Desktop Manager**（连 Redis） | **Apifox / Postman**（测接口）、Git |

#### 3. 三语言包管理器与国内镜像提速（告别下不动依赖！）

```bash
# ========== 【Java - Maven】 ==========
# 1. 新项目推荐装 Java 25 LTS（JDK 17/21 存量企业极多，核心语法与原理通用；需了解老项目 JDK 8）
java -version
mvn -version
# 2. 国内加速：编辑 settings.xml，在 <mirrors> 中添加阿里云 Maven 镜像：
#    macOS / Linux : ~/.m2/settings.xml
#    Windows       : %USERPROFILE%\.m2\settings.xml
#    镜像地址      : https://maven.aliyun.com/repository/public
# 3. 常用命令：mvn spring-boot:run（启动）、mvn test（跑测试）、mvn clean package -DskipTests（打包）

# ========== 【Go - go mod】（Windows / macOS / Linux 完全相同！） ==========
go version
# 1. 国内加速（只需设一次，终身受益！）
go env -w GO111MODULE=on
go env -w GOPROXY=https://goproxy.cn,direct
# 2. 新建项目标准三步
mkdir my-app && cd my-app
go mod init my-app
go get github.com/gin-gonic/gin
go mod tidy     # 自动清理无用依赖并补齐缺失依赖（天天用！）

# ========== 【Python - venv 虚拟环境 + pip（千万别全往系统 Python 乱装！）】 ==========
python3 --version          # Windows 常用 python --version
# 1. 为每个项目建独立隔离的“小盒子”环境（防止 A 项目和 B 项目版本打架！）
python3 -m venv .venv      # Windows 用：python -m venv .venv
# 2. 激活虚拟环境：
#    macOS / Linux : source .venv/bin/activate
#    Windows PS    : .\.venv\Scripts\Activate.ps1
#      (若报“禁止运行脚本”，先执行一次: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned)
#    Windows CMD   : .venv\Scripts\activate.bat
# 3. 国内镜像临时/永久加速
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
pip install -r requirements.txt
pip freeze > requirements.txt   # 导出依赖清单给别人一键安装
```
*(💡 2026 加分小工具：Python 新手也强烈推荐尝试 **`uv`**，创建虚拟环境和装包比传统 `pip` 快 10～50 倍！)*

---

### A.2 Vim 编辑器“急救 5 键”（再也不怕被困死！）

在 Linux 服务器里敲 `vi redis.conf` 或 `git commit` 没写 `-m`，屏幕突然卡在一个黑乎乎的编辑器里，按 `Ctrl+C` 都退不出去——**那是进了 Vim 的“命令模式”！** 只需记住这 5 步：

| 你想干嘛 | 先按什么 | 再敲什么 |
| :--- | :--- | :--- |
| **开始打字改内容** | 按 **`i`**（左下角出现 `-- INSERT --`） | 正常打字修改 |
| **改完退出打字** | 按 **`Esc`** 键 | 左下角 `-- INSERT --` 消失 |
| **保存并退出** | 在 `Esc` 后的命令模式下 | 输入 **`:wq`** → 回车 |
| **改乱了！不保存强退** | 在 `Esc` 后的命令模式下 | 输入 **`:q!`** → 回车（救命神键！） |
| **搜索某个配置项** | 在 `Esc` 后的命令模式下 | 输入 **`/requirepass`** → 回车（按 `n` 找下一个） |

*(补充：如果只是本地/普通编辑——**Linux/macOS** 可直接用更傻瓜的 **`nano 文件名`**，底部写着 `Ctrl+O` 保存、`Ctrl+X` 退出；**macOS** 还能敲 `open -e 文件名` 唤起文本编辑；**Windows** 直接敲 **`notepad 文件名`** 或装了 VS Code 后在三平台统一敲 **`code 文件名`**！)*

---

### A.3 中文乱码（UTF-8 vs GBK）与时区坑（UTC vs 东八区）

#### 1. 为什么中文会变成 `???` 或 `ä½ å¥½`？
电脑只认识 `0` 和 `1`，把文字翻译成数字的字典叫**字符编码**。写的人用 **UTF-8**（全世界互联网通用标准），读的人却按老 Windows 的 **GBK** 解码，就会乱码！
- **根治四件套（全链统一 UTF-8！）**：
  1. 源代码文件保存为 **UTF-8（无 BOM）**；
  2. MySQL 建库建表永远用 **`utf8mb4`**（存中文 + emoji）；
  3. Redis 永远用 UTF-8 JSON 字符串存 Value；
  4. HTTP 响应头保持 `Content-Type: application/json; charset=utf-8`。
- **Windows PowerShell** 遇到终端中文乱码，先执行一次：`chcp 65001`（切到 UTF-8 代码页）。
- **macOS / Linux** 遇到 SSH 登录后中文变 `???`，检查环境变量 `locale`，设为 `LANG=en_US.UTF-8` 或 `zh_CN.UTF-8`。
- **隐藏跨平台坑——换行符 `CRLF` vs `LF`**：Windows 默认用 `\r\n`（CRLF）换行，macOS/Linux 用 `\n`（LF）。如果把 Windows 上写的 `.sh` 脚本传到 Linux 跑，常报错 `\r: command not found`！解决办法：① VS Code 右下角把 `CRLF` 切回 **`LF`**；② Git 统一配：`Windows` 敲 `git config --global core.autocrlf true`（或 `input`），`macOS / Linux` 敲 `git config --global core.autocrlf input`。

#### 2. 为什么订单时间莫名少了 8 小时？
**Docker 容器和 Linux 云服务器默认是 `UTC`（伦敦零时区）**，北京时间是 **`UTC+8`（东八区）**！
- **生产铁律**：
  1. **数据库与容器统一明确指定 `TZ=Asia/Shanghai`**（或全系统统一存 UTC，展示给前端时再按用户时区转换）；
  2. Java JDBC URL 显式带 `serverTimezone=Asia/Shanghai`；
  3. **Redis TTL 和时间戳统一用 Unix 秒/毫秒时间戳**（它全球同一瞬间数值完全一样，天生无时区歧义！）。

---

### A.4 够用一辈子的正则表达式入门（校验 & 搜日志神器）

**正则表达式（Regex）** 就是“**描述一段文字长相的通配密码**”，不必死背天书，掌握这 8 个积木就够用 90% 的场景：

| 符号 | 大白话含义 | 示例 |
| :--- | :--- | :--- |
| `\d` | 任意 1 个数字（`0-9`） | `\d{4}` = 4 位数字（如年份） |
| `\w` | 字母、数字或下划线 | `\w+` = 1 个以上单词字符 |
| `.` | 任意 1 个字符（除了换行） | `a.c` 匹配 `abc`、`a1c` |
| `*` / `+` / `?` | 0 次或多次 / 1 次或多次 / 0 或 1 次 | `colou?r` 匹配 `color` 和 `colour` |
| `{n,m}` | 重复 n 到 m 次 | `\d{6}` = 6 位验证码 |
| `[...]` | 括号里的任意 1 个字符 | `[13-9]` 匹配 `1` 或 `3~9` |
| `^` / `$` | 必须从**开头**匹配 / 必须到**结尾** | `^1[3-9]\d{9}$` = 简易中国大陆手机号 |
| `()` / `\|` | 分组 / “或者” | `(ERROR\|WARN)` 同时搜报错和警告 |

```bash
# 【macOS / Linux / WSL2】一眼捞出所有 ERROR 或 WARN，并匹配含 500/502/504 的状态码！
grep -E "(ERROR|WARN).* (500|502|504) " app.log
```

```powershell
# 【Windows PowerShell】等价正则搜索！
Select-String -Path app.log -Pattern "(ERROR|WARN).* (500|502|504) "
```

---

## 附录 B：新手高频红字报错急救手册（20 症 10 秒定位）

> **附录导读**：看到满屏红色英文千万别慌！99% 的报错其实都在直白告诉你“哪一行、缺了啥、连不上谁”。养成习惯：**先看报错最后一行 + 关键词，再对照下面 20 条秒杀！**

| # | 报错关键词 | 大白话翻译 | 10 秒排查与修复 |
| :---: | :--- | :--- | :--- |
| 1 | `Connection refused` | 对方房间门没开！ | 查目标服务启动了没（`docker compose ps`）；端口对不对；Docker 容器之间通信**别用 `localhost`，要用服务名**（如 `redis:6379`）！ |
| 2 | `Address already in use` | 端口被别人抢占了！ | **Linux**：`ss -tulpn \| grep 6379`；**macOS**：`lsof -iTCP:6379 -sTCP:LISTEN`；**Windows**：`netstat -ano \| findstr 6379`，找到 PID 停掉或换端口 |
| 3 | `NOAUTH Authentication required` | Redis 设了密码你没输！ | `redis-cli -a "密码"` 或连接代码里补上 `password` 配置（*ACL 错账号会报 `WRONGPASS`*） |
| 4 | `WRONGTYPE Operation against a key holding the wrong kind of value` | 用错了收纳盒类型！ | 比如 Key 原本是 `Hash`，你却用 `GET` 去读它。先 `TYPE key` 看清真实类型！ |
| 5 | `CROSSSLOT Keys in request don't hash to the same slot` | Cluster 跨分片批量操作报错！ | 多 Key 的 `MGET`/事务/Lua 在集群下必须落同一槽——用 **Hash Tag `{}`**（如 `order:{1001}:info`） |
| 6 | `OOM command not allowed when used memory > 'maxmemory'` | Redis 内存爆了且不让淘汰！ | 检查是不是忘了设 TTL 或有大 Key；合理调大 `maxmemory` 并把纯缓存策略改为 `allkeys-lru` / `allkeys-lfu` |
| 7 | `READONLY You can't write against a read only replica` | 你往 Redis 从节点上写了！ | 确认业务客户端连的是**主节点**（或哨兵/Cluster 正确地址），不要连到只读从库 |
| 8 | `BUSY Redis is busy running a script` | Lua 脚本写太慢/死循环卡死了！ | 立刻排查脚本（确认无无限循环）；救急只读脚本可用 `SCRIPT KILL`；有写入则需人工评估后重启 |
| 9 | `MySQL Error 1045: Access denied` | 数据库账号或密码不对！ | 核对用户名/密码、以及该用户是否允许从当前 IP 远程连接（`'root'@'%'`） |
| 10 | `MySQL Table '...' doesn't exist` | 没选对库 / 表没建 / 大小写坑！ | 先 `USE shop_db; SHOW TABLES;`；**Linux 下 MySQL 表名严格区分大小写**（Windows/macOS 默认不区分，上线前务必统一小写！） |
| 11 | `Deadlock found when trying to get lock` | 两个事务互锁死等！ | MySQL 自动回滚其中一个。**根治**：所有代码**按固定顺序锁行**（如先按 `id` 升序），并做有限次数重试 |
| 12 | `Access to fetch ... blocked by CORS policy` | 浏览器跨域安全拦截！ | 在后端框架放行指定前端域名、请求头与 `OPTIONS` 预检请求（**不是 Redis/MySQL 的锅！**） |
| 13 | `HTTP 401` vs `HTTP 403` | 没登录 vs 没权限 | `401` 查 Token 有没带/过期没；`403` 查 RBAC 角色权限配置 |
| 14 | `HTTP 502` vs `HTTP 504` | 后端挂了 vs 后端太慢超时 | `502` 查后端进程与 Nginx `proxy_pass` 端口；`504` 查慢 SQL、死锁、外部超时 |
| 15 | `ModuleNotFoundError: No module named 'redis'` | Python 包没装在当前环境里！ | 检查是否忘了激活 `.venv`（Mac/Linux：`source .venv/bin/activate`；Win PS：`.\.venv\Scripts\Activate.ps1`），再 `pip install redis` |
| 16 | `go: cannot find module` / `missing go.sum entry` | Go 依赖清单没同步！ | 执行 `go mod tidy`；网络超时先配 `GOPROXY=https://goproxy.cn,direct` |
| 17 | `NullPointerException`（Java）/ `nil pointer dereference`（Go） | 拿一个**空东西**去点方法/属性！ | 打断点看是哪一个对象为 `null/nil`（查数据库没查到返回空却没判空最常见！） |
| 18 | `command not found` | 系统找不到这个工具！ | 软件没装、拼错了、或没加进环境变量 **`PATH`**（装完重启终端生效） |
| 19 | `Permission denied`（Linux / macOS / Docker） | 权限不够！ | 查文件 `ls -la`（`chmod +x 脚本.sh`）；Linux Docker 权限需把用户加入 `docker` 组；Windows PS 禁止运行 `.ps1` 则执行 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| 20 | `JsonParseException` / `UnicodeDecodeError` | JSON 格式坏了或字符编码错！ | 核对双引号（JSON 键必须双引号、结尾不能有多余逗号！）；确保全链路 **UTF-8** |

---

## 附录 C：Redis 生产配置模板、哨兵/集群一键实验与命令速查表

> **附录导读**：这一篇把“真正上线用的 `redis.conf`”、“可直接复制起实验环境的 **哨兵 & 3 主 3 从 Cluster Docker Compose**”以及“可打印放桌边的 **Redis 一页式命令速查总表**”一次性配齐！

---

### C.1 生产级 `redis.conf` 核心配置模板（逐行大白话注释）

```conf
# ========== 1. 网络与安全 ==========
bind 127.0.0.1 10.0.0.10         # 仅监听内网/本机 IP，绝不对公网裸露！
protected-mode yes                # 保护模式开启
port 6379
tcp-backlog 511                   # 连接等待队列（高并发建议同步调大 Linux somaxconn）
timeout 300                       # 空闲连接 300 秒自动断开，防僵尸连接堆积
tcp-keepalive 60                  # 心跳探活间隔
requirepass "请换成32位随机强密码"  # 配合 ACL 分权更佳

# 禁用/重命名高危命令（或使用 Redis 6+ ACL 限制）
rename-command FLUSHALL ""
rename-command FLUSHDB  ""
rename-command KEYS     ""
rename-command DEBUG    ""

# ========== 2. 内存与淘汰 ==========
maxmemory 4gb                     # 建议仅占物理内存 60%~70%，给 fork COW 留足 30%+ 余量！
maxmemory-policy allkeys-lru      # 纯缓存首选 allkeys-lru；热点极不均选 allkeys-lfu；不能丢数据用 noeviction
maxmemory-samples 10              # 近似 LRU/LFU 抽样数（默认 5，设 10 更准且开销极小）
lazyfree-lazy-eviction yes        # 内存淘汰大 Key 改为后台异步释放，防卡主线程
lazyfree-lazy-expire yes          # 过期大 Key 异步释放
lazyfree-lazy-server-del yes      # 隐式删除改异步
activedefrag yes                  # 内存碎片率过高时开启自动碎片整理（按需）

# ========== 3. 持久化（RDB + AOF 混合持久化） ==========
save 900 1
save 300 10
save 60 10000
rdbcompression yes
appendonly yes                    # 开启 AOF
appendfsync everysec              # 每秒刷盘（兼顾性能与安全，最多丢 ~1s）
no-appendfsync-on-rewrite yes     # RDB/AOF 重写期间暂缓刷盘，降低磁盘 IO 尖峰（极致安全需求改 no）
auto-aof-rewrite-percentage 100   # 文件翻倍且大于 64MB 自动瘦身重写
auto-aof-rewrite-min-size 64mb
aof-use-rdb-preamble yes          # 开启混合持久化（RDB 底图 + 增量 AOF）

# ========== 4. 慢查询与延迟监控 ==========
slowlog-log-slower-than 10000     # 超过 10ms（10000微秒）记入慢查询日志
slowlog-max-len 1024              # 保留最近 1024 条慢日志
latency-monitor-threshold 100     # 超过 100ms 记录延迟事件，用 LATENCY LATEST 查

# ========== 5. 主从与多线程（按需调整） ==========
repl-backlog-size 128mb           # 复制积压缓冲区调大，防短断触发复制风暴！
repl-diskless-sync yes            # 无盘复制，减轻磁盘压力
min-replicas-to-write 1           # 防脑裂：至少连着 1 个健康从节点才允许写
min-replicas-max-lag 10
# io-threads 4                    # 仅在网络 IO 成为 CPU 瓶颈时开启，一般 4 核机器设 4 以内
# io-threads-do-reads yes
```

---

### C.2 一键演练：哨兵模式（1 主 2 从 + 3 哨兵）Docker 实验

新建文件夹 `redis-sentinel-lab`，写入 **`sentinel.conf`** 和 **`docker-compose.yml`**：

```conf
# 保存为 sentinel.conf（仅作为模板，Compose 启动时会拷贝一份可写配置避免只读冲突）
port 26379
sentinel resolve-hostnames yes
sentinel announce-hostnames yes
sentinel monitor mymaster redis-master 6379 2
sentinel down-after-milliseconds mymaster 5000
sentinel failover-timeout mymaster 15000
sentinel parallel-syncs mymaster 1
```

```yaml
# 保存为 docker-compose.yml
services:
  redis-master:
    image: redis:8-alpine
    container_name: s-master
    command: redis-server --appendonly yes --replica-announce-ip redis-master --replica-announce-port 6379
  redis-slave1:
    image: redis:8-alpine
    container_name: s-slave1
    depends_on: [redis-master]
    command: redis-server --replicaof redis-master 6379 --appendonly yes --replica-announce-ip redis-slave1 --replica-announce-port 6379
  redis-slave2:
    image: redis:8-alpine
    container_name: s-slave2
    depends_on: [redis-master]
    command: redis-server --replicaof redis-master 6379 --appendonly yes --replica-announce-ip redis-slave2 --replica-announce-port 6379
  sentinel1:
    image: redis:8-alpine
    container_name: sentinel1
    depends_on: [redis-master, redis-slave1, redis-slave2]
    volumes: ["./sentinel.conf:/tmp/sentinel.conf:ro"]
    command: sh -c "cp /tmp/sentinel.conf /etc/sentinel.conf && exec redis-sentinel /etc/sentinel.conf"
  sentinel2:
    image: redis:8-alpine
    container_name: sentinel2
    depends_on: [redis-master, redis-slave1, redis-slave2]
    volumes: ["./sentinel.conf:/tmp/sentinel.conf:ro"]
    command: sh -c "cp /tmp/sentinel.conf /etc/sentinel.conf && exec redis-sentinel /etc/sentinel.conf"
  sentinel3:
    image: redis:8-alpine
    container_name: sentinel3
    depends_on: [redis-master, redis-slave1, redis-slave2]
    volumes: ["./sentinel.conf:/tmp/sentinel.conf:ro"]
    command: sh -c "cp /tmp/sentinel.conf /etc/sentinel.conf && exec redis-sentinel /etc/sentinel.conf"
```

```bash
# 启动并亲手演练故障自动转移！
docker compose up -d
# 1. 看当前谁是老板（预期输出 redis-master）
docker exec -it sentinel1 redis-cli -p 26379 SENTINEL get-master-addr-by-name mymaster
# 2. 亲手模拟老板突然宕机！
docker stop s-master
# 3. 等 8~10 秒再问哨兵：老板已经自动变成 s-slave1 或 s-slave2 了！
sleep 10
docker exec -it sentinel1 redis-cli -p 26379 SENTINEL get-master-addr-by-name mymaster
# 4. 演练完毕清理：docker compose down
```

---

### C.3 一键演练：Redis Cluster 分片集群（3 主 3 从）Docker 实验

新建文件夹 `redis-cluster-lab`，按你的操作系统选 **1 份** `docker-compose.yml`：

**方式 1：Windows / macOS / Linux 三平台通用版（静态桥接网段，无需 `host` 网络！）**

```yaml
services:
  node1: &redis-node
    image: redis:8-alpine
    command: redis-server --port 7001 --cluster-enabled yes --cluster-config-file nodes.conf --cluster-node-timeout 5000 --appendonly yes --cluster-announce-ip 172.28.0.11 --cluster-announce-port 7001 --cluster-announce-bus-port 17001
    networks:
      redis-cluster-net:
        ipv4_address: 172.28.0.11
  node2:
    <<: *redis-node
    command: redis-server --port 7002 --cluster-enabled yes --cluster-config-file nodes.conf --cluster-node-timeout 5000 --appendonly yes --cluster-announce-ip 172.28.0.12 --cluster-announce-port 7002 --cluster-announce-bus-port 17002
    networks:
      redis-cluster-net:
        ipv4_address: 172.28.0.12
  node3:
    <<: *redis-node
    command: redis-server --port 7003 --cluster-enabled yes --cluster-config-file nodes.conf --cluster-node-timeout 5000 --appendonly yes --cluster-announce-ip 172.28.0.13 --cluster-announce-port 7003 --cluster-announce-bus-port 17003
    networks:
      redis-cluster-net:
        ipv4_address: 172.28.0.13
  node4:
    <<: *redis-node
    command: redis-server --port 7004 --cluster-enabled yes --cluster-config-file nodes.conf --cluster-node-timeout 5000 --appendonly yes --cluster-announce-ip 172.28.0.14 --cluster-announce-port 7004 --cluster-announce-bus-port 17004
    networks:
      redis-cluster-net:
        ipv4_address: 172.28.0.14
  node5:
    <<: *redis-node
    command: redis-server --port 7005 --cluster-enabled yes --cluster-config-file nodes.conf --cluster-node-timeout 5000 --appendonly yes --cluster-announce-ip 172.28.0.15 --cluster-announce-port 7005 --cluster-announce-bus-port 17005
    networks:
      redis-cluster-net:
        ipv4_address: 172.28.0.15
  node6:
    <<: *redis-node
    command: redis-server --port 7006 --cluster-enabled yes --cluster-config-file nodes.conf --cluster-node-timeout 5000 --appendonly yes --cluster-announce-ip 172.28.0.16 --cluster-announce-port 7006 --cluster-announce-bus-port 17006
    networks:
      redis-cluster-net:
        ipv4_address: 172.28.0.16

networks:
  redis-cluster-net:
    driver: bridge
    ipam:
      config:
        - subnet: 172.28.0.0/16
```

```bash
# 【macOS / Linux / WSL2】启动并自动组网（3 主 3 从，16384 槽）
docker compose up -d
docker compose exec node1 redis-cli --cluster create \
  172.28.0.11:7001 172.28.0.12:7002 172.28.0.13:7003 \
  172.28.0.14:7004 172.28.0.15:7005 172.28.0.16:7006 \
  --cluster-replicas 1 --cluster-yes
# ⚠️ 加 -c 参数启用客户端自动 MOVED 重定向！
docker compose exec node1 redis-cli -c -h 172.28.0.11 -p 7001
```

```powershell
# 【Windows PowerShell】同样丝滑（单行写法，不踩 \ 换行坑！）
docker compose up -d
docker compose exec node1 redis-cli --cluster create 172.28.0.11:7001 172.28.0.12:7002 172.28.0.13:7003 172.28.0.14:7004 172.28.0.15:7005 172.28.0.16:7006 --cluster-replicas 1 --cluster-yes
docker compose exec node1 redis-cli -c -h 172.28.0.11 -p 7001
```

*(进去敲 `SET foo bar`，会亲眼看到 `-> Redirected to slot [12182] located at 172.28.0.13:7003`！敲 `CLUSTER NODES` 看清 3 主 3 从各管哪些槽。)*

**方式 2：Linux / WSL2 原生 `network_mode: host` 极简版**（可从宿主机 `127.0.0.1:7001~7006` 直连）

```yaml
services:
  node1: &redis-node
    image: redis:8-alpine
    network_mode: host
    command: redis-server --port 7001 --cluster-enabled yes --cluster-config-file nodes-7001.conf --cluster-node-timeout 5000 --appendonly yes --appendfilename appendonly-7001.aof
  node2:
    <<: *redis-node
    command: redis-server --port 7002 --cluster-enabled yes --cluster-config-file nodes-7002.conf --cluster-node-timeout 5000 --appendonly yes --appendfilename appendonly-7002.aof
  node3:
    <<: *redis-node
    command: redis-server --port 7003 --cluster-enabled yes --cluster-config-file nodes-7003.conf --cluster-node-timeout 5000 --appendonly yes --appendfilename appendonly-7003.aof
  node4:
    <<: *redis-node
    command: redis-server --port 7004 --cluster-enabled yes --cluster-config-file nodes-7004.conf --cluster-node-timeout 5000 --appendonly yes --appendfilename appendonly-7004.aof
  node5:
    <<: *redis-node
    command: redis-server --port 7005 --cluster-enabled yes --cluster-config-file nodes-7005.conf --cluster-node-timeout 5000 --appendonly yes --appendfilename appendonly-7005.aof
  node6:
    <<: *redis-node
    command: redis-server --port 7006 --cluster-enabled yes --cluster-config-file nodes-7006.conf --cluster-node-timeout 5000 --appendonly yes --appendfilename appendonly-7006.aof
```

```bash
docker compose up -d
docker compose exec node1 redis-cli --cluster create \
  127.0.0.1:7001 127.0.0.1:7002 127.0.0.1:7003 \
  127.0.0.1:7004 127.0.0.1:7005 127.0.0.1:7006 \
  --cluster-replicas 1 --cluster-yes
docker compose exec node1 redis-cli -c -p 7001
```

---

### C.4 Redis 一页式命令速查总表（Pocket Cheat Sheet）

| 分类 | 核心命令（高频精选） |
| :--- | :--- |
| **通用管理** | `EXISTS k`、`TYPE k`、`DEL k`、`UNLINK k`（异步删）、`EXPIRE k s`、`TTL k`（-1永存/-2无）、`PERSIST k`、`SCAN cursor MATCH p* COUNT n`、`OBJECT ENCODING k` |
| **String** | `SET k v [EX s] [NX\|XX] [KEEPTTL]`、`GET k`、`MGET/MSET`、`INCR/DECR/INCRBY`、`STRLEN k` |
| **Hash** | `HSET k f v`、`HGET k f`、`HMGET k f1 f2`、`HDEL k f`、`HINCRBY k f n`、`HLEN k`、`HSCAN`、`HEXPIRE`（7.4+） |
| **List** | `LPUSH/RPUSH`、`LPOP/RPOP`、`BLPOP/BRPOP`（阻塞）、`LRANGE k 0 -1`、`LTRIM k 0 n`、`LLEN k` |
| **Set** | `SADD/SREM`、`SISMEMBER`、`SCARD`、`SPOP`（移出抽奖）、`SRANDMEMBER`（放回）、`SINTER/SUNION/SDIFF`、`SSCAN`、`SEXPIRE/STTL/SADDEX`（8.12 成员级 TTL） |
| **ZSet** | `ZADD k score m`、`ZINCRBY`、`ZSCORE`、`ZREVRANK`（0起算）、`ZRANGE k 0 9 REV WITHSCORES`、`ZRANGEBYSCORE`、`ZREMRANGEBYSCORE`、`ZMOVE/BZMOVE`（8.12 原子转移） |
| **Bitmap** | `SETBIT k offset 0\|1`、`GETBIT k offset`、`BITCOUNT k`、`BITOP`、`BITRANGEINTARRAY`（8.12 压缩位图） |
| **HLL / GEO** | `PFADD`、`PFCOUNT`、`PFMERGE` ｜ `GEOADD`、`GEODIST`、`GEOSEARCH ... BYRADIUS` |
| **Stream** | `XADD`、`XGROUP CREATE`、`XREADGROUP`、`XACK`、`XLEN`、`XPENDING` |
| **事务/脚本** | `MULTI`、`EXEC`、`DISCARD`、`WATCH` ｜ `EVAL`、`SCRIPT LOAD`、`EVALSHA` |
| **运维排查** | `INFO [section]`、`SLOWLOG GET n`（8.12 含 CPU 耗时）、`MEMORY USAGE k`、`BLESS k`（8.12 防淘汰保护）、`--bigkeys`、`--hotkeys`、`--latency`、`--stat`、`ACL SETUSER`、`CONFIG GET` |

---

## 附录 D：Redis 进阶盲点与高频“冷不防”追问

> **附录导读**：这几个知识点平常用的人不多，但中高级面试官**特别爱突然冷不防问一句**来试探你是不是真踩过坑！

### D.1 隐蔽大坑：`SET` 覆盖旧值会悄悄清空 TTL！

```text
127.0.0.1:6379> SET code "123456" EX 300
OK
127.0.0.1:6379> TTL code
(integer) 295
127.0.0.1:6379> SET code "654321"      # ❌ 没带 EX 也没带 KEEPTTL！
OK
127.0.0.1:6379> TTL code
(integer) -1                           # 😱 变成永久不过期了！内存泄漏就这么来的！
```
- **正确做法**：更新值时要么显式重新带 `EX 300`，要么使用 **`SET code "654321" KEEPTTL`** 保留原倒计时！
- *(顺带一提：`RENAME a b` 会直接静默覆盖原来的 `b`，并把 `a` 的值和 TTL 搬给 `b`；想安全改名防误覆用 `RENAMENX`。)*

### D.2 `Redlock`（红锁）到底靠不靠谱？——经典架构争论

- **背景**：普通单主 Redis 分布式锁有个极限漏洞——“客户端 A 刚在主库加锁成功，主库还没同步给从库就断电了！哨兵选出新主库，客户端 B 也能成功加同一把锁 → **两台机器同时进临界区！**”
- **Redis 作者提出的 Redlock**：部署 **5 个完全独立、无主从关系的 Redis 节点**，依次加锁——**只有至少 3 个（过半数）成功且总耗时 < 锁有效期**，才算加锁成功；否则全释放。
- **著名反对派（Martin Kleppmann）质疑**：① **依赖系统时钟**（一旦某台机器发生 NTP 时钟跳跃，锁提前过期失效）；② **GC 停顿问题**（拿到锁后本机 JVM STW 卡了 40 秒，醒来以为自己还拿着锁继续写数据库！）。
- **工程共识答法**：“**99% 业务场景直接用 Redisson 单主/Cluster 锁 + 业务侧幂等/版本号兜底（如 MySQL 乐观锁）就够了**；如果真是金融级强互斥且绝不能允许双持锁，建议直接改用基于 Raft/Paxos 共识协议的 **etcd / ZooKeeper**！”

### D.3 内存碎片率 `mem_fragmentation_ratio` & 禁用 `MONITOR` 警告

- **`mem_fragmentation_ratio = used_memory_rss ÷ used_memory`**：
  - 正常值：**`1.0 ~ 1.5`** 之间（分配器如 `jemalloc` 略有预留）；
  - **`> 1.5` 偏高**：大量小 Key 频繁删改产生内存碎片！可通过配置 **`activedefrag yes`** 自动平滑整理碎片（或低峰期重启从库切换）；
  - **`< 1.0` 极其危险！**：说明操作系统已经**把 Redis 内存挤进硬盘 Swap 了**，延迟马上爆炸！
- **⚠️ 绝对禁止在生产高并发时随手敲 `MONITOR`！** 它会实时把全库每一条命令吐给你的连接，瞬间让 Redis **吞吐量腰斩（甚至降 50% 以上）**并迅速撑爆输出缓冲区！排错用 `SLOWLOG`、`--stat`（每秒轻量化打印 QPS/内存/连接数）。

### D.4 RESP3 协议、Client-Side Caching 与 Redis Functions

- **RESP3（Redis 6.0+）**：升级版网络协议，原生支持 Map、Set、Boolean、Double 类型，不再把所有东西全塞数组里猜；
- **Client-Side Caching（客户端缓存）**：把极热 Key 直接缓存在**业务进程本地内存**里；一旦该 Key 在 Redis 上被改了，Redis **主动发失效通知**让客户端踢掉本地旧值！（极大缓解热 Key，需开启 RESP3，Redisson / Lettuce / go-redis 等现代客户端已支持）；
- **Redis Functions（Redis 7.0+）**：Lua 脚本的升级版——脚本作为一等公民持久化并随主从同步、重启不丢，更适合团队统一治理服务端原子函数。

### D.5 2026 必知：Redis 8.x 与 Valkey 9.x 核心新特性速览

*(截止 **2026 年 12 月**，基础命令、三大坑、主从/哨兵/Cluster 架构在两者上依然 99% 通用；知道这些前沿变化，面试加分极明显！)*

| 对比项 | **Redis 8.x（最新 `8.12`）** | **Valkey 9.x（最新 `9.2.2`）** |
| :--- | :--- | :--- |
| **开源协议** | **AGPLv3** / RSALv2 / SSPLv1 三协议可选（Redis 8.0 起恢复 OSI 开源合规路径） | **BSD-3-Clause**（无网络传染约束，云厂商与社区广泛采用） |
| **内置模块 / 新类型** | **JSON、Search、TimeSeries、Bloom/Cuckoo/Top-K/t-digest** 直接合入核心二进制；新增原生 **Vector Sets**（AI 向量检索）、**8.12 新增 Set 成员级 TTL**（`SEXPIRE/SPEXPIRE/STTL/SADDEX`）、**`ZMOVE/BZMOVE/ZMOVEMEMBER`** 原子跨 ZSet 移动与 **Roaring 压缩位图** | 新增 **Path Hash** 数据类型（路由/LLM 推理缓存单命令匹配） |
| **底层与性能亮点** | 30+ 项核心性能与吞吐优化、紧凑哈希内存优化与更快复制；**8.12 新增 `BLESS` 防淘汰保护关键 Key**、HNSW 向量 **`SQ8` 8-bit 量化**降内存、深层 JSON 路径自动创建、`SLOWLOG GET` 报告精确 **CPU 时间**、`INFO STREAMS`（`stream-stats yes`）增强消费者组可见性 | **无 fork 快照/全量同步**（降低高写入下内存翻倍压力）、大 ZSet 支持 **B+ 树**底层（节省最高约 43% 成员内存）、**LZ4/Zstd** 复制压缩、原生 **Hot Key 检测** 与 **ACL Roles** |

---

## 附录 E：分布式邻居概念与前端最小常识

> **附录导读**：补齐面试里常顺手插进来考你、却经常被新手漏掉的 5 块“跨界邻居知识”——**每一块只要掌握大白话直觉就够用！**

---

### E.1 CAP 与 BASE 定理（理解 Redis vs etcd/ZK 的总钥匙）

分布式系统面对网络故障（**P：分区容错，真实网络一定会断，必须选！**），只能二选一：
- **C（Consistency 强一致性）**：宁可暂时报错拒绝服务，也绝不返回不一致的旧数据！（代表：**ZooKeeper / etcd**，底层 Raft/ZAB 协议）；
- **A（Availability 高可用性）**：只要节点还活着就先响应你，允许主从间短暂有几毫秒不一致！（代表：**Redis Cluster / 哨兵异步复制**、Cassandra）；
- **BASE 理论**：AP 派的工程妥协——**基本可用（BA） + 软状态（S，允许短暂延迟） + 最终一致性（E）**！（正是第 43 课 MySQL ↔ Redis 异步同步的指导哲学！）

### E.2 分布式 ID（雪花算法 Snowflake）与时钟回拨

在分库分表或秒杀订单表里，不能用单库自增 `AUTO_INCREMENT`（会撞 ID、且暴露真实总单量！）。
**Snowflake（雪花算法）**把一个 64 位 `long` 整数拆成 4 段，**零数据库交互、每秒单机生成 400 万个趋势递增唯一 ID！**

```diagram
[0 (1位符号)] - [41位 毫秒时间戳 (可用69年)] - [10位 机器ID (最多1024台)] - [12位 自增序列号 (每毫秒4096个)]
```

- **常见对比**：**UUID**（太长、完全无序，插 MySQL 主键 B+ 树会频繁裂页变慢！）；**号段模式**（每次向 DB 批领 1000 个 ID 放内存发，简单稳定）；**Redis `INCR`**（简单，但依赖 Redis 高可用）。
- **面试必问：雪花算法遇到“时钟回拨”（服务器时间被 NTP 回调了几毫秒）怎么办？**
  - 回拨小（< 5ms）：原地 `sleep` 等时间追回来；回拨大：报错告警 / 切换备用机器 ID 位 / 改用美团 Leaf 号段或时钟同步保护方案。

### E.3 分布式事务直觉（跨库/跨服务怎么保证一起成？）

当“**扣库存服务**”和“**创建订单服务**”拆成两个微服务、各自一个数据库时，MySQL 本地事务就不管用了！常见 4 种思路（面试说得出定位即可）：
1. **本地消息表 + MQ（互联网最常用、性价比最高！）**：扣完业务和写一条“待发消息记录”放进**同一个本地 DB 事务** → 后台任务扫表投递 MQ → 下游**幂等消费**（保最终一致）；
2. **RocketMQ 事务消息**：先发半消息，本地事务成了再确认提交，失败回滚；
3. **TCC（Try-Confirm-Cancel）**：手工写“冻结钱 → 真扣钱 → 释放冻结”三套接口，金融常用但代码极重；
4. **Saga / Seata AT**：长链路拆成多步，后面某步炸了按反方向挨个执行“补偿撤销”（Seata 框架可帮忙自动代理）。

### E.4 前端最小常识（Cookie / Storage、CORS、OAuth2 扫码登录）

1. **浏览器 3 个存储地对比**：
   - **Cookie**：仅约 **4KB**，**每次发请求会自动带上**（适合配 `HttpOnly; Secure; SameSite=Lax` 存 Session ID 防 XSS/CSRF）；
   - **`localStorage`**：约 **5MB**，长期保留（关闭浏览器不丢）；
   - **`sessionStorage`**：约 **5MB**，关掉当前标签页就清空。
   *(注：前端 JS 存 `localStorage` 里的 Token，一旦网页被注入 XSS 就可能被偷走，需做好 XSS 防护。)*
2. **CORS（跨域资源共享）**：浏览器为了安全，默认拦截“协议 + 域名 + 端口”任意一个不同的请求（如前端 `http://localhost:5173` 调后端 `http://localhost:8080`）。后端只需配好响应头 `Access-Control-Allow-Origin`（指定精确域名，**配了携带 Cookie 凭证时绝不能写 `*`！**）并放行 `OPTIONS` 预检请求。
3. **OAuth2 / 微信/GitHub 第三方登录 4 步直觉**：
   - ① 你点“用微信登录” → 跳到微信授权页点同意；
   - ② 微信带着一个一次性短期 **`code`（授权码）** 跳回你的网站；
   - ③ **你的后端**拿着 `code` + 保密的 `client_secret` 私下找微信换取 **`access_token` 与用户 `openid`**（绝不经过前端暴露密钥！）；
   - ④ 你的后端在自己库里绑定/创建用户，签发自己平台的登录 Token 存进 **Redis**！

### E.5 RPC（gRPC / Dubbo）与 Kubernetes（K8s）半页速懂

- **RPC（远程过程调用）**：微服务之间内部沟通，如果老用 HTTP + JSON 文本传输，体积大且解析慢。**gRPC**（基于 HTTP/2 + Protobuf 二进制压缩）和 **Dubbo** 让你**像调用本地函数一样高速调用另一台服务器上的服务**！
- **Kubernetes（K8s）**：第 16 课学了 Docker——单机起 5 个容器用 `docker compose` 超爽；但公司有 **500 台服务器、3000 个容器**，某台机器深夜炸了谁自动补位？流量翻倍谁自动扩容 10 倍？**K8s 就是管理成千上万个 Docker 集装箱的“自动化港口调度大总管”！**（初级岗先懂“它管 Pod、Service、自动重启与扩缩容”即可，入职后再深挖。）

---

## 附录 F：综合项目可运行最小骨架清单（星选秒杀平台）

> **附录导读**：照着这 3 个文件，哪怕你还没写完整业务代码，今天就能在电脑上**5 分钟起一套带 MySQL + Redis + Redis Insight + Prometheus 监控的完整项目底座**！

### F.1 一键启动基础设施 `docker-compose.yml`

```yaml
services:
  mysql:
    image: mysql:8.4          # 推荐 8.4 LTS 或 9.7 LTS（8.0 已于 2026.4 EOL）
    container_name: sx-mysql
    restart: unless-stopped
    environment:
      MYSQL_ROOT_PASSWORD: "Learn@2026!"
      MYSQL_DATABASE: "starselect_db"
      TZ: "Asia/Shanghai"
    ports: ["3306:3306"]
    volumes:
      - sx_mysql_data:/var/lib/mysql
      - ./init.sql:/docker-entrypoint-initdb.d/01_init.sql:ro
    command: --character-set-server=utf8mb4 --collation-server=utf8mb4_unicode_ci --innodb-buffer-pool-size=256M

  redis:
    image: redis:8-alpine
    container_name: sx-redis
    restart: unless-stopped
    ports: ["6379:6379"]
    volumes:
      - sx_redis_data:/data
    command: redis-server --requirepass "Redis@2026!" --appendonly yes --maxmemory 512mb --maxmemory-policy allkeys-lru

  redis-insight:
    image: redis/redisinsight:latest
    container_name: sx-redis-insight
    restart: unless-stopped
    ports: ["5540:5540"]     # 浏览器打开 http://localhost:5540 可视化管理 Redis！

  redis-exporter:
    image: oliver006/redis_exporter:latest
    container_name: sx-redis-exporter
    depends_on: [redis]
    environment:
      REDIS_ADDR: "redis://sx-redis:6379"
      REDIS_PASSWORD: "Redis@2026!"
    ports: ["9121:9121"]     # Prometheus 抓取地址：http://localhost:9121/metrics

volumes:
  sx_mysql_data:
  sx_redis_data:
```

### F.2 配套最小测试种子数据 `init.sql`（接第 60 课 5 张建表语句末尾）

```sql
INSERT INTO shops (id, name, category, avg_price, score, lng, lat) VALUES
  (1, '星选精品咖啡馆', '咖啡', 3800, 4.9, 116.4012, 39.9035),
  (2, '深夜食堂拉面', '日料', 6500, 4.7, 116.4088, 39.9061);

INSERT INTO seckill_vouchers (id, shop_id, title, stock, begin_time, end_time) VALUES
  (1001, 1, '全场通用 50 元抵扣券', 100, '2026-01-01 00:00:00', '2027-12-31 23:59:59');
```

### F.3 启动与自检 3 步命令

```bash
# 1. 拉起整套底座（init.sql 会自动建表灌数据！）
docker compose up -d
# 2. 预热秒杀库存进 Redis
docker exec -it sx-redis redis-cli -a "Redis@2026!" SET sx:seckill:1001:stock 100
# 3. 确认 MySQL 种子数据与 Prometheus 指标页正常
docker exec -it sx-mysql mysql -uroot -pLearn@2026! -e "SELECT id,name FROM starselect_db.shops;"
curl -s http://localhost:9121/metrics | head -n 5
# 【Windows PowerShell 请用】：curl.exe -s http://localhost:9121/metrics | Select-Object -First 5
```

*(当你决定好主语言 Java / Go / Python 后，只需在这个底座上接上第 21～25、36～38、61 课的代码模块，再跑第 62 课的 `k6` 压测，就是一个完全拿得出手的企业级作品！)*

---

## 附录 G：上线收尾补丁包（Dockerfile / SQL 窗口函数 / Linux 守护 / Prometheus / 实时通信）

> **附录导读**：这是全书**正式封板**的最后 5 块实用拼图，专门补齐“照着上线时缺的文件、SQL 笔试最高频题型、后台挂机定时备份、监控抓数配置与最后 2 个高频小概念”。

---

### G.1 三语言 `Dockerfile` 多阶段构建模板（镜像直降 90%！）

**为什么要用“多阶段构建”？** 编译工具（JDK 编译器 / Go 编译器）动辄 500MB～1GB；多阶段构建先在“大构建阶段”编出可执行文件，再**只把成品拷进极简运行环境**，既省磁盘、上线拉取飞快，又更安全！

```dockerfile
# 【Java - Spring Boot 4（JDK 25 LTS；存量 3.x / JDK 21 同样适用；Maven 3.9 LTS 维护线，亦可切 3.10+）】
FROM maven:3.9-eclipse-temurin-25 AS builder
WORKDIR /build
COPY pom.xml .
COPY src ./src
RUN mvn -q clean package -DskipTests

FROM eclipse-temurin:25-jre-alpine
WORKDIR /app
COPY --from=builder /build/target/*.jar app.jar
EXPOSE 8080
# 小内存云服务器加 -Xmx512m 防 OOM！
ENTRYPOINT ["java", "-Xmx512m", "-jar", "app.jar"]
```

```dockerfile
# 【Go - Gin】成品通常仅 15~30 MB，极度清爽！
FROM golang:1.27-alpine AS builder
WORKDIR /build
ENV GOPROXY=https://goproxy.cn,direct
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 GOOS=linux go build -ldflags="-s -w" -o server .

FROM alpine:3.25
RUN apk add --no-cache tzdata ca-certificates
ENV TZ=Asia/Shanghai
WORKDIR /app
COPY --from=builder /build/server .
EXPOSE 8080
CMD ["./server"]
```

```dockerfile
# 【Python - FastAPI】使用轻量 slim 镜像
FROM python:3.15-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 TZ=Asia/Shanghai
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
COPY . .
EXPOSE 8080
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
```

*(配好 `.dockerignore`，忽略 `.git`、`.env`、`target/`、`.venv/`、`node_modules/`，防止把本地垃圾和密码打进镜像！)*

---

### G.2 SQL 笔试最高频三件套：窗口函数、`CASE WHEN`、`WITH`（CTE）

面试官最爱出的一道 SQL 题：**“查出每个分类下评分最高的前 3 家店铺！”**（普通 `GROUP BY` 搞不定，用 `ROW_NUMBER()` 窗口函数秒杀！）

```sql
-- 1. WITH (CTE 公共表表达式，让复杂 SQL 像搭积木一样可读！) + 窗口函数每组 Top N
WITH ranked AS (
    SELECT
        id,
        category,
        name,
        score,
        ROW_NUMBER() OVER (PARTITION BY category ORDER BY score DESC, id ASC) AS rn
    FROM shops
)
SELECT category, name, score, rn
FROM ranked
WHERE rn <= 3;

-- 记住 3 个窗口排名函数区别：
--   ROW_NUMBER(): 1, 2, 3, 4  (同分也强行排出先后)
--   RANK():       1, 1, 3, 4  (同分并列，跳过第 2 名)
--   DENSE_RANK(): 1, 1, 2, 3  (同分并列，不跳名次)

-- 2. CASE WHEN 条件统计（一条 SQL 一次算出多个状态的数量！）
SELECT
    COUNT(*) AS total_orders,
    SUM(CASE WHEN status = 1 THEN 1 ELSE 0 END) AS paid_orders,
    SUM(CASE WHEN status = 3 THEN 1 ELSE 0 END) AS canceled_orders
FROM voucher_orders;
```

---

### G.3 Linux / macOS / Windows 后台守护进程与定时备份

*(线上生产服务器几乎全是 Linux，但本地开发调试在 macOS / Windows 上同样需要知道怎么挂后台和设闹钟！)*

```bash
# ========== 【Linux（生产主力）】 ==========
# 1. nohup：临时让程序在后台安静跑（退出 SSH 也不死）
nohup ./server > app.log 2>&1 &

# 2. tmux：可“断线重连”的超级黑框（Linux & macOS 通用，强烈推荐！）
tmux new -s work        # 新建名叫 work 的会话；按 Ctrl+B 再按 D 暂时离开
tmux attach -t work     # 第二天回来一键接回原现场！

# 3. systemctl：Linux 正式服务管理（开机自启 / 挂了自动拉起）
sudo systemctl status nginx
sudo systemctl restart nginx
sudo systemctl enable nginx

# 4. crontab：Linux / macOS 定时闹钟任务（编辑输入 crontab -e，格式：分 时 日 月 周 命令）
# 每天凌晨 03:00 自动备份 MySQL 并只保留最近 7 天！（生产建议再同步一份到云端对象存储）
0 3 * * * docker exec sx-mysql mysqldump -uroot -p'Learn@2026!' starselect_db > /backup/sx_$(date +\%F).sql
10 3 * * * find /backup -name "sx_*.sql" -mtime +7 -delete

# ========== 【macOS 专属服务管理】 ==========
brew services list             # 看 brew 装的 redis / mysql / nginx 状态
brew services start redis      # 后台启动并开机自启（底层自动写 launchd plist）
brew services stop redis
```

```powershell
# ========== 【Windows PowerShell 后台运行 & 定时任务】 ==========
# 1. 后台作业运行（关闭当前窗口前有效）
Start-Job -Name "my-app" -ScriptBlock { Set-Location C:\app; .\server.exe }
Get-Job
Stop-Job -Name "my-app"; Remove-Job -Name "my-app"

# 2. Windows 定时任务（也可打开“任务计划程序”图形界面点选！）
# 每天凌晨 03:00 运行备份脚本
schtasks /Create /TN "MySQLBackup" /SC DAILY /ST 03:00 /TR "powershell.exe -File C:\backup\backup.ps1"

# 💡 最推荐跨平台方案：Windows / macOS / Linux 都直接用 Docker 的 restart: unless-stopped 托管服务！
```

---

### G.4 Prometheus 抓数配置（`prometheus.yml`）与 3 条经典告警规则

附录 F 已经把 `redis-exporter`（`9121` 端口）起好了；只需再写一份极简 **`prometheus.yml`** 并加上 Prometheus + Grafana 容器，监控大盘就彻底闭环了：

```yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: "redis"
    static_configs:
      - targets: ["redis-exporter:9121"]
```

**上生产建议立刻配好这 3 条基础告警阈值**（飞书/钉钉/企微机器人通知）：
1. **内存预警**：`redis_memory_used_bytes / redis_memory_max_bytes > 0.75`（超过 75% 警惕 `fork` OOM）；
2. **开始被迫逐出 Key**：`increase(redis_evicted_keys_total[5m]) > 0`（持续增长说明内存已不够用！）；
3. **缓存命中率骤降**：`rate(redis_keyspace_hits_total[5m]) / (rate(redis_keyspace_hits_total[5m]) + rate(redis_keyspace_misses_total[5m])) < 0.8`（排查是不是雪崩、大批过期或业务发错 Key 前缀！）。

---

### G.5 三个收尾彩蛋：从库过期机制、`WebSocket / SSE` 与手机阅读提醒

1. **Redis 从库上的 Key 到点过期了，读从库会读到吗？**
   - **机制**：从库**不会自己主动扫描或删除过期 Key**，一切以主库为准——主库删掉过期 Key 时，会往复制流里发一条 `DEL` 命令同步给从库（保证主从一致！）。
   - **演进细节**：Redis 3.2 之前读从库可能读到已过期未收到 `DEL` 的旧值；**Redis 3.2+ 已修复**——从库处理读命令时也会**逻辑检查**过期时间，发现已过期直接返回 `(nil)`（等主库发 `DEL` 再真正释放内存）。
2. **`WebSocket` vs `SSE`（聊天室 & AI 逐字打字流式输出必用！）**
   - **HTTP**：你问一句我答一句（服务端没法主动找你）；
   - **`WebSocket`**：建立一次连接后**双向实时对讲**（适合在线聊天室、协作白板、游戏对战）；
   - **`SSE`（Server-Sent Events）**：基于普通 HTTP 的**服务端单向持续推送**（极轻量、自带断线重连）——你平时用 ChatGPT / DeepSeek 看到的**一个字一个字蹦出来**的流式回答，底层几乎全靠 **SSE**！
3. **📱 电脑与手机打开本离线 HTML 文件的小贴士**
   - **电脑端（Windows / macOS / Linux）**：直接双击 `.html` 文件，用 **Chrome / Edge / Safari / Firefox** 打开即可 100% 离线使用全部功能。
   - **手机端（Android / iOS）**：部分手机的**微信/QQ 内置预览器**或系统自带“文件快览”会为了安全禁用本地 JS（导致搜索框、主题切换和勾选进度失效）。把 `.html` 保存到本地后，选择用 **Android Chrome / Edge** 或 **iOS Safari / Edge / Documents** 打开；跨设备同步进度直接点侧栏的 **「导出 / 导入」** 复制粘贴一小串 JSON 即可！

---

> **🏁 封板结语**：至此，整份教程（**68 课 + 7 大实战附录**）已经从零基础开机一路闭环到上线监控与拿到 Offer。**别再继续加文档啦——选定 Java / Go / Python 其中一门，今天就开始动手敲下第 1 行代码吧！**
