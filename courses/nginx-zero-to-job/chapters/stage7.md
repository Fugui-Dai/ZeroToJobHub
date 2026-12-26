# 阶段七：Nginx 进阶、安全、监控告警与高可用（第 32~37 课）

> 这一阶段让你的网站**扛得住流量、防得住攻击、出事提前报警、机器坏了不中断**——是区分初级和中级运维的核心分水岭。

## 第 32 课：Nginx 服务端缓存（`proxy_cache`） 【求职必学】

**本课目标**：把热点结果直接缓存在 Nginx 上，让后端 QPS 压力骤降 90%。

```nginx
# 放在 http {} 块中定义缓存目录与大小
proxy_cache_path /var/cache/nginx/api
    levels=1:2
    keys_zone=api_cache:10m   # 索引放内存（10m 约能存 8 万个 key）
    max_size=1g               # 硬盘缓存上限
    inactive=60m              # 60 分钟没人访问自动清掉
    use_temp_path=off;

server {
    listen 80;
    server_name api.example.com;

    location /public-list/ {
        proxy_pass http://app_cluster;
        proxy_cache api_cache;
        proxy_cache_valid 200 302 5m;   # 正常响应缓存 5 分钟
        proxy_cache_valid 404     1m;
        proxy_cache_key "$scheme$request_method$host$request_uri";

        # 方便排错：在响应头里显示到底 HIT（命中）还是 MISS（没命中）！
        add_header X-Cache-Status $upstream_cache_status;

        # 兜底降级：后端挂了或超时，先返回旧缓存顶着，保命神器！
        proxy_cache_use_stale error timeout updating http_500 http_502 http_503 http_504;
    }
}
```
### 面试必背三大缓存问题
- **缓存穿透**：黑客一直查根本不存在的 `id=-999`，缓存没存，每次都砸到数据库 → 对空结果也做短缓存 + 参数校验 / 布隆过滤器。
- **缓存击穿**：某个超级热点 key 刚好过期，瞬间 1 万人同时冲向数据库 → Nginx 加 **`proxy_cache_lock on;`**（只放 1 个人去后端拿，其他人等他拿回来共用）。
- **缓存雪崩**：成千上万个 key 在同一秒过期，数据库瞬间被打挂 → 过期时间加随机值 + 高可用兜底。

### 动手小练习与面试自测
1. **动手练习**：在接口加 `add_header X-Cache-Status $upstream_cache_status;`，连用两次 `curl -I` 观察它从 `MISS` 变成 `HIT`！
2. **面试题**：缓存穿透、击穿、雪崩分别是什么？Nginx 上哪个指令专门缓解“缓存击穿”？

<details>
<summary>💡 点我看参考答案</summary>

- **穿透**：查根本不存在的数据（空值短缓存 + 校验/布隆过滤器）；**击穿**：单个超级热点过期瞬间打穿（Nginx 开 **`proxy_cache_lock on;`**）；**雪崩**：大量缓存同时过期（随机 TTL + `proxy_cache_use_stale` 兜底降级）。

</details>

---

## 第 33 课：限流、限并发与防刷接口 【求职必学】

**本课目标**：用“漏桶算法”挡住恶意爬虫和暴力刷接口。

```nginx
http {
    # 1. 限制请求速率（按访客 IP，每秒平均最多 10 次请求；10m 内存约存 16 万个 IP）
    limit_req_zone $binary_remote_addr zone=req_limit:10m rate=10r/s;

    # 2. 限制同时并发连接数（单 IP 最多同时保持 20 个连接）
    limit_conn_zone $binary_remote_addr zone=conn_limit:10m;
}

server {
    location /api/login {
        # burst=20 允许突发排队 20 个；nodelay 突发额度内不人为拖慢，超过直接拒绝！
        limit_req zone=req_limit burst=20 nodelay;
        limit_req_status 429;     # 返回标准的 429 Too Many Requests

        limit_conn conn_limit 20;
        limit_conn_status 429;

        proxy_pass http://app_cluster;
    }
}
```
> **验证小技巧**：用 `for i in $(seq 1 40); do curl -s -o /dev/null -w "%{http_code} " http://127.0.0.1/api/login; done` 连刷 40 次，你会亲眼看到前面返回 `200`，后面超出配额的立刻返回 `429`！

### 进阶实战：用 `geo` + `map` 给公司内网/白名单 IP 免限流！
```nginx
http {
    # 1 = 在白名单内，0 = 普通外部 IP
    geo $limit_whitelist {
        default         0;
        127.0.0.1/32    1;
        10.0.0.0/8      1;
    }
    # 白名单映射为空字符串 "" —— Nginx 遇到空 key 会自动跳过限流！
    map $limit_whitelist $limit_key {
        0   $binary_remote_addr;
        1   "";
    }
    limit_req_zone $limit_key zone=api_limit:10m rate=10r/s;
}
```

### 动手小练习与面试自测
1. **动手练习**：配置 `rate=2r/s burst=4 nodelay`，连刷 10 次接口，数一数返回了几个 `200` 和几个 `429`。
2. **面试题**：为什么 `limit_req_zone` 用 `$binary_remote_addr` 而不是 `$remote_addr`？`burst` 和 `nodelay` 各自起什么作用？

<details>
<summary>💡 点我看参考答案</summary>

- **`$binary_remote_addr`**：IPv4 只占 **4 字节**（而字符串 `$remote_addr` 要 7~15 字节），内存占用省一大半。
- **`burst` + `nodelay`**：`burst` 给瞬间突发流量留一个“缓冲额度”，不会稍微一抖就误伤正常用户；加上 `nodelay` 后突发额度内的请求立即处理不人为排队延迟，真正超过 `burst` 的才直接回 `429`。

</details>

---

## 第 34 课：安全加固、防盗链与 WAF 认识 【求职必学】

**本课目标**：掌握上线必做的 Nginx 安全加固清单。

```nginx
# 1. 隐藏 Nginx 版本号（别告诉黑客具体版本方便查漏洞！）
server_tokens off;

# 2. 限制上传大小（防大文件打爆内存/磁盘，默认只有 1m，按需调整）
client_max_body_size 20m;

# 3. 禁止访问隐藏敏感文件（如 .git、.env、.htaccess——泄露 .env 等于交出数据库密码！）
location ~ /\.(?!well-known) {
    deny all;
    return 404;
}

# 4. 限制危险 HTTP 方法
if ($request_method !~ ^(GET|HEAD|POST|PUT|DELETE|OPTIONS)$) {
    return 405;
}

# 5. 管理后台加 IP 白名单（或 Basic Auth 双保险）
location /admin/ {
    allow 10.0.0.0/8;        # 只允许公司内网
    deny all;
    # auth_basic "Restricted Area";
    # auth_basic_user_file /etc/nginx/.htpasswd; # 用 htpasswd -c 创建
    proxy_pass http://app_cluster;
}

# 6. 图片防盗链（不让别的网站偷吃你的流量带宽）
location ~* \.(png|jpg|jpeg|gif|webp)$ {
    valid_referers none blocked example.com *.example.com;
    if ($invalid_referer) {
        return 403;
    }
    root /var/www/html;
}

# 7. 常用安全响应头
add_header X-Frame-Options "SAMEORIGIN" always;         # 防点击劫持
add_header X-Content-Type-Options "nosniff" always;     # 防类型嗅探
```

> **⚠️ Nginx 经典反直觉大坑：`add_header` / `proxy_set_header` 覆盖不继承！**  
> 只要你在某个 `location` 里写了**哪怕 1 条** `add_header`（例如 `add_header Cache-Control "no-cache";`），它就会把外层 `server` 块里定义的 `X-Frame-Options`、`X-Content-Type-Options`、HSTS 等**全部清空不继承**！（`proxy_set_header` 也是同样的规则！）  
> **正确做法**：把通用安全头单独写进 `/etc/nginx/snippets/security_headers.conf`，在每个自定义了 `add_header` 的 `location` 里 `include` 一次（或像毕业项目 `app.conf` 里那样显式补齐）。

- **WAF（Web 应用防火墙）**：专门拦截 SQL 注入、XSS 跨站脚本、命令注入等恶意请求。开源常见 **ModSecurity**、**雷池（SafeLine）**、Cloudflare/云厂商云 WAF。

### 动手小练习与面试自测
1. **动手练习**：用 `curl -I http://127.0.0.1` 看看响应头里的 `Server:` 字段，加上 `server_tokens off;` 重载后再看一次对比。
2. **面试题**：线上如果有人把 `.git` 或 `.env` 误放到网页根目录，怎么在 Nginx 层紧急兜底拦截？

<details>
<summary>💡 点我看参考答案</summary>

- 配置 `location ~ /\.(?!well-known) { deny all; return 404; }`（放行 `/.well-known/` 是为了不挡住 Let's Encrypt 证书校验），并立即检查仓库是否已泄露密码密钥、及时轮换密码！

</details>

---

## 第 35 课：日志工程与监控告警闭环 【求职必学】

**本课目标**：告别“靠肉眼盯屏幕”，搭起 **采集 → 展示 → 自动报警** 完整闭环。

### 一、JSON 日志 + `logrotate` 自动切割（防日志塞满硬盘！）
```nginx
log_format json_log escape=json
  '{"time":"$time_iso8601",'
  '"remote_addr":"$remote_addr",'
  '"method":"$request_method",'
  '"uri":"$uri",'
  '"status":$status,'
  '"request_time":$request_time,'
  '"upstream_time":"$upstream_response_time",'
  '"upstream_addr":"$upstream_addr"}';
access_log /var/log/nginx/access.json.log json_log;
```
`/etc/logrotate.d/nginx` 每日自动切割并保留 14 天：
```text
/var/log/nginx/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data adm
    sharedscripts
    postrotate
        [ -f /run/nginx.pid ] && kill -USR1 $(cat /run/nginx.pid)
    endscript
}
```
> 关键点：切割后给 Nginx Master 发 `USR1` 信号（等效 `nginx -s reopen`），让它往新文件写日志，否则会继续写进已被改名的旧文件！

### 二、开启 Nginx 状态监控页 `stub_status`
```nginx
location /nginx_status {
    stub_status on;
    access_log off;
    allow 127.0.0.1;
    deny all;
}
```
访问 `curl http://127.0.0.1/nginx_status` 会看到 `Active connections`、`reading/writing/waiting` 等实时指标。

### 三、生产监控告警闭环架构
```text
服务器（node_exporter 采 CPU/内存/磁盘）
Nginx（nginx-prometheus-exporter 采 QPS/连接/状态）
            │  定时拉取指标
            ▼
       Prometheus（存时序数据 + 判断告警规则）
       ├──► Grafana（画漂亮实时监控大屏）
       └──► Alertmanager（告警路由/去重/静默）──► 钉钉 / 飞书 / 企业微信 / 邮件
```
告警规则示例（`alerts.yml`）：
```yaml
groups:
  - name: nginx_alerts
    rules:
      - alert: NginxDown
        expr: nginx_up == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Nginx 实例 {{ $labels.instance }} 已宕机超过 1 分钟！"
      - alert: DiskAlmostFull
        expr: (1 - node_filesystem_avail_bytes / node_filesystem_size_bytes) > 0.85
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "服务器磁盘使用率超过 85%！"
```
- **集中式日志平台**：机器多以后把 JSON 日志收集进 **ELK**（Elasticsearch + Logstash + Kibana）或更轻量的 **Grafana Loki**，搜全站报错一秒出结果。
- **国内传统企业常见对比：Zabbix vs Prometheus**：**Zabbix**（老牌、偏传统物理机/网络设备/Windows 监控、自带网页告警、国企和外包面试依然高频）；**Prometheus**（云原生时代主流、多维标签查询强大、配 Grafana 生态无敌、K8s 标配）。知道各自定位就很加分！

### 动手小练习与面试自测
1. **动手练习**：开启 `stub_status`，跑 `curl http://127.0.0.1/nginx_status`，确认 `Active connections`、`Reading`、`Writing`、`Waiting` 的含义。
2. **面试题**：`logrotate` 切割完日志后，如果不向 Nginx Master 发 `USR1` 信号，会发生什么怪现象？

<details>
<summary>💡 点我看参考答案</summary>

- **怪现象**：磁盘上旧日志文件被改名（甚至删了），但 Nginx Worker 进程手里还攥着旧文件的文件描述符（inode），会继续往旧文件里狂写！结果新日志文件永远是空的，磁盘空间也一直不释放（需要发 `USR1` 或执行 `nginx -s reopen`）。

</details>

---

## 第 36 课：压测与高并发性能调优 【求职必学】

**本课目标**：掌握“先压测拿基线 → 找瓶颈 → 调参数 → 再压测对比”的科学方法。

### 一、压测工具（千万别未经允许压别人公网！）
```bash
# ab（ApacheBench，简单快）
ab -n 10000 -c 100 http://127.0.0.1:80/

# wrk（性能强，推荐！）
wrk -t4 -c200 -d30s http://127.0.0.1:80/
```
> **不同电脑怎么装压测工具**：Ubuntu/WSL 2 用 `sudo apt install -y apache2-utils wrk`；Rocky/RHEL 用 `sudo dnf install -y httpd-tools`（`ab`）或源码编译 `wrk`；Mac 用 `brew install wrk`；Windows 原生不自带 `wrk`，建议直接在 **WSL 2** 里跑，或用 Docker 临时跑。

重点看：**QPS（Requests/sec，每秒处理多少请求）**、**P99 延迟**、**非 2xx 错误数**。

### 二、Linux 系统层调优（`/etc/security/limits.conf` 与 `/etc/sysctl.conf`）
```bash
# 提高单个进程能同时打开的文件/连接上限（解决 too many open files！）
echo "* soft nofile 65535" | sudo tee -a /etc/security/limits.conf
echo "* hard nofile 65535" | sudo tee -a /etc/security/limits.conf

# 内核网络参数（/etc/sysctl.conf）
net.core.somaxconn = 65535          # 等待 accept 的队列上限
net.ipv4.tcp_max_syn_backlog = 8192 # 半连接队列上限
net.ipv4.ip_local_port_range = 1024 65535
net.ipv4.tcp_tw_reuse = 1           # 安全复用 TIME_WAIT 端口
# 执行 sudo sysctl -p 生效
```

### 三、Nginx 层黄金调优项
```nginx
worker_processes auto;
worker_cpu_affinity auto;       # 把每个 Worker 绑定到固定 CPU 核心，减少切换损耗
worker_rlimit_nofile 65535;     # 别忘了配这个，否则仍受默认限制！

events {
    use epoll;                  # Linux 高效事件模型
    worker_connections 10240;   # 每个 Worker 最大连接数
    multi_accept on;
}

http {
    sendfile on;                # 零拷贝直接把文件从内核发到网卡，极省 CPU！
    tcp_nopush on;              # 配合 sendfile，攒满数据包再发
    tcp_nodelay on;             # 小数据及时发，降低延迟
    open_file_cache max=10000 inactive=30s; # 缓存静态文件描述符
}

upstream app_cluster {
    server 127.0.0.1:8080;
    keepalive 64;               # 🌟 关键！跟后端保持长连接，极大降低 TIME_WAIT！
}
# 配合 upstream keepalive，location 里必须加这两行：
# proxy_http_version 1.1;
# proxy_set_header Connection "";
```
> **面试计算题**：一台 Nginx 开启了 `4` 个 Worker、每个 `worker_connections 10240`，理论最大并发是多少？  
> - 纯静态服务：`4 × 10240 = 40960`；  
> - 反向代理服务：`4 × 10240 ÷ 2 = 20480`（因为每个用户既占 Nginx 对客户端的连接，又占 Nginx 对后端的连接！）。

### 动手小练习与面试自测
1. **动手练习**：用 `wrk` 或 `ab` 对本机静态页做一次压测，记录不改 `keepalive` 和开启长连接后的 QPS 差异。
2. **面试题**：压测时 Nginx 日志报 `accept4() failed (24: Too many open files)`，要同时调哪两处？为什么 `upstream` 块里加了 `keepalive 64;` 还要在 `location` 里加 `proxy_http_version 1.1` 和 `Connection ""`？

<details>
<summary>💡 点我看参考答案</summary>

- **`Too many open files`**：同时调大操作系统层面（`ulimit -n` / `limits.conf` / systemd 的 `LimitNOFILE=65535`）和 Nginx 配置的 **`worker_rlimit_nofile 65535;`**。
- **后端长连接**：Nginx 默认用 HTTP/1.0 转给后端且默认传 `Connection: close`，必须改成 `HTTP/1.1` 并清空 `Connection` 头，长连接池才会真正复用！

</details>

---

## 第 37 课：消除单点故障（Keepalived 高可用与 L4/L7） 【求职必学】

**本课目标**：如果连 Nginx 这台服务器都断电了，怎么做到业务不断线？

### 一、Nginx + Keepalived 双机热备
```text
             用户请求 → 虚拟 IP (VIP: 192.168.1.100)
                        │
        ┌───────────────┴───────────────┐
        ▼（正常持有 VIP）                ▼（备份待命）
   主节点 Master                    备节点 Backup
   (Nginx + Keepalived)            (Nginx + Keepalived)
```
- 两台机器靠 **VRRP 协议**互发心跳。
- 当主节点的 Keepalived 挂了，或者检测脚本发现本机 Nginx 挂了，**虚拟 IP（VIP）会秒级飘移到备节点**，用户毫无感知！
- **核心配置思路**（`/etc/keepalived/keepalived.conf` 主节点）：
  ```text
  vrrp_script chk_nginx {
      script "/usr/local/bin/check_nginx.sh"  # 检测 Nginx 进程，挂了返回非 0 降低优先级
      interval 2
      weight -20
  }
  vrrp_instance VI_1 {
      state MASTER
      interface eth0
      virtual_router_id 51     # 主备必须一致
      priority 100             # 主 100 > 备 90
      advert_int 1
      authentication {
          auth_type PASS
          auth_pass MyVrrpPass
      }
      virtual_ipaddress {
          192.168.1.100
      }
      track_script {
          chk_nginx
      }
  }
  ```
- **什么是“脑裂”？**：主备之间心跳网线断了，两台都以为对方死了，**同时抢着挂 VIP**，导致流量错乱。解决：双心跳链路、防火墙放行 VRRP（协议号 112）、仲裁机制。
- **本地实验提示**：用第 5 课的 **2 台虚拟机**（Windows 用 VMware/VirtualBox 配 `NAT + 仅主机` 网卡；Mac 用 VMware Fusion / UTM / Multipass / OrbStack）把两台放进同一内网段，停掉主节点 Nginx 即可亲眼看到 VIP 飘移到备节点！

### 二、超大流量入口怎么分工？（四层 vs 七层）
- **四层负载均衡（L4，如 LVS、云 NLB）**：只看 IP 和端口就直接转发，**不拆开 HTTP 包**，性能怪兽（轻松百万并发），但不能按 `/api/` 路径分流。
- **七层负载均衡（L7，如 Nginx、HAProxy、云 ALB）**：能看懂完整 HTTP 域名、路径、Header、Cookie，功能极其灵活。
- **大厂经典组合**：`DNS → CDN → LVS（四层） → Nginx 集群（七层） → 后端集群`。

### 三、Nginx 自己也能做四层 TCP 代理：`stream {}` 完整示例
前提：编译时带了 `--with-stream`（主流发行版安装包通常已自带）。注意 **`stream {}` 和 `http {}` 平级**，不要写进 `http {}` 里面！
```nginx
stream {
    upstream mysql_tcp {
        server 10.0.1.30:3306 max_fails=2 fail_timeout=10s;
        server 10.0.1.31:3306 backup;
    }
    server {
        listen 3307;              # 对内暴露 3307 端口，纯 TCP 透传转发给内网 MySQL
        proxy_connect_timeout 5s;
        proxy_timeout 300s;
        proxy_pass mysql_tcp;
    }
}
```

### 动手小练习与面试自测
1. **面试题**：什么是 Keepalived “脑裂”？怎么避免？四层负载均衡和七层负载均衡的核心区别是什么？
2. **面试题**：`stream {}` 块在 `nginx.conf` 里应该放在哪一层？

<details>
<summary>💡 点我看参考答案</summary>

- **脑裂**：主备心跳断了，双方都认为对方宕机，同时绑定同一个 VIP，导致客户端请求错乱。通过双心跳链路、放行 VRRP（协议号 112）、第三方仲裁或告警来防备。
- **L4 vs L7**：四层只看 IP+端口转发（性能极高、支持非 HTTP 协议如 MySQL/Redis）；七层能解析域名/URL/Header/Cookie（灵活但开销略高）。
- **`stream {}` 位置**：写在 `nginx.conf` 顶层，与 `http {}` **平级**。

</details>
