# 阶段五：Nginx 职场核心实战（第 23~29 课）

> 学完这一阶段，你就掌握了公司日常 **80% 以上**的 Nginx 工作内容：能接后端程序、配负载均衡、上 HTTPS、解决前后端分离与跨域、做网站加速。

## 第 23 课：认识 Nginx 身后的“后厨们” 【求职必学】

**本课目标**：知道常见后端程序怎么启动、监听什么端口，以及怎么快速搭一个测试小后端。

| 后端语言/框架 | 常见启动方式 | 典型端口 | 和 Nginx 怎么接 |
| :--- | :--- | :--- | :--- |
| **Java（Spring Boot）** | `java -jar app.jar`（或 Tomcat） | `8080` | `proxy_pass` HTTP 反向代理 |
| **Python（Flask/FastAPI/Django）** | `gunicorn` / `uvicorn` | `8000` | `proxy_pass` HTTP 反向代理 |
| **Node.js（Express/Nest/Next）** | `node app.js` / `pm2 start` | `3000` | `proxy_pass` HTTP 反向代理 |
| **PHP（Laravel/WordPress）** | `php-fpm` | `9000`（或 `.sock`） | **`fastcgi_pass`**（不是 `proxy_pass`！） |

**PHP 接法示例（了解即可）**：
```nginx
location ~ \.php$ {
    include snippets/fastcgi-php.conf;
    fastcgi_pass unix:/run/php/php8.6-fpm.sock; # 2026-12 活跃支持 8.4~8.6，也可用 127.0.0.1:9000
}
```
**10 秒钟用 Python 起一个测试后端（后面 24/25 课实战用！）**：
```bash
# 保存为 mini_api.py（监听 8080，返回当前服务名和它收到的真实 IP 头）
python3 -c '
from http.server import BaseHTTPRequestHandler, HTTPServer
import sys, json
port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        data = {"server": f"backend-{port}", "path": self.path, "real_ip": self.headers.get("X-Real-IP")}
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(body)
HTTPServer(("127.0.0.1", port), H).serve_forever()
' 8080
```
另开终端再起一个 `8081`，你就有两个“后厨”可以练反向代理和负载均衡了！

### 动手小练习与面试自测
1. **动手练习**：启动 `8080` 和 `8081` 两个 Python 测试后端，用 `curl http://127.0.0.1:8080/hello` 确认返回 JSON。
2. **面试题**：Nginx 对接 PHP-FPM 和对接 Java/Node.js 的核心指令有什么不同？

<details>
<summary>💡 点我看参考答案</summary>

- Java/Python/Node.js 通常自身就是 HTTP 服务，Nginx 用 **`proxy_pass`**；PHP-FPM 使用 FastCGI 协议，Nginx 用 **`fastcgi_pass`**（默认 `9000` 端口或 `.sock` 文件）。

</details>

---

## 第 24 课：反向代理实战（斜杠大坑、透传 IP 与超时） 【求职必学】

**本课目标**：把请求正确转发给后端，不丢路径、不丢访客真实 IP、不莫名 `504`。

### 一、标准生产反向代理模板
```nginx
location /api/ {
    proxy_pass http://127.0.0.1:8080;

    # 🔑 必配请求头！不配后端拿到的 IP 全是 127.0.0.1，域名也会丢失
    proxy_set_header Host              $host;
    proxy_set_header X-Real-IP         $remote_addr;
    proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;

    # 超时控制（防止后端慢查询卡死连接或频繁 504）
    proxy_connect_timeout 5s;    # 连上后端的超时时间
    proxy_send_timeout    30s;   # 把请求发给后端的超时时间
    proxy_read_timeout    60s;   # 等后端炒菜返回结果的超时时间
}
```
> **安全提示**：`proxy_add_x_forwarded_for` 会把每一跳代理 IP 追加成列表（如 `真实IP, 代理1`）。如果你的 Nginx 直接暴露在公网，记得在边界正确处理伪造请求头，只信任自家前一层 CDN/LB 传来的头。

### 二、面试超高频大坑：`proxy_pass` 末尾到底加不加 `/`？
假设用户请求 **`http://example.com/api/users`**：

| 配置写法 | `proxy_pass` 末尾有斜杠/路径吗？ | 实际转发给后端的路径 |
| :--- | :--- | :--- |
| `location /api/ { proxy_pass http://127.0.0.1:8080; }` | **无** | `/api/users`（原样保留 `/api/`） |
| `location /api/ { proxy_pass http://127.0.0.1:8080/; }` | **有 `/`** | `/users`（切掉 `/api/`！） |
| `location /api/ { proxy_pass http://127.0.0.1:8080/v2/; }` | **有 `/v2/`** | `/v2/users`（把 `/api/` 换成 `/v2/`） |

**记忆口诀**：`proxy_pass` 端口号后面**什么都不写** = 路径原样透传；只要写了 **`/` 或新路径** = 把 `location` 匹配到的那段前缀替换掉！

### 三、生产必补 3 招：真实 IP 还原、流式输出（SSE）与 gRPC
```nginx
# ① 前面套了 CDN 或云 SLB 时，还原真实访客 IP（放在 http/server 里）
set_real_ip_from  10.0.0.0/8;          # 只信任自家内网/SLB/CDN 的 IP 段！
set_real_ip_from  172.16.0.0/12;
real_ip_header    X-Forwarded-For;     # 从哪个头取真实 IP
real_ip_recursive on;                  # 跳过可信代理层，取最右侧的真实客户端 IP

# ② 流式输出（如 AI 对话打字机效果 SSE）被卡住？关掉响应缓冲！
location /api/chat-stream {
    proxy_pass http://127.0.0.1:8080;
    proxy_buffering off;               # 不攒满缓冲区，后端吐一个字立刻发给浏览器！
    proxy_cache off;
    proxy_read_timeout 300s;
}

# ③ 代理 gRPC 微服务（HTTP/2）
location /helloworld.Greeter {
    grpc_pass grpc://127.0.0.1:50051;
}
```

### 动手小练习与面试自测
1. **判断练习**：`location /api/ { proxy_pass http://127.0.0.1:8080/; }` 收到请求 `/api/orders` 后，后端实际收到的路径是什么？
2. **面试题**：接入 AI 流式对话接口后前端“卡很久一次性全吐出来”，怎么排查解决？前面有云负载均衡时，为什么不能无脑信任客户端传来的 `X-Forwarded-For`？

<details>
<summary>💡 点我看参考答案</summary>

- **第 1 题**：`/orders`（因为 `8080` 后面多了 `/`，替换掉了 `/api/`）。
- **流式卡顿**：Nginx 默认开启 `proxy_buffering on`，会攒够缓冲区再发；对该接口加 **`proxy_buffering off;`** 和足够长的 `proxy_read_timeout` 即可实时吐字。
- **伪造请求头**：攻击者可以在请求里自己塞假的 `X-Forwarded-For` 绕过 IP 限流/白名单！必须用 `set_real_ip_from` **严格限定只信任自己前置代理/CDN 的网段**。

</details>

---

## 第 25 课：负载均衡与容错机制 【求职必学】

**本课目标**：把流量分给多台后端，挂掉一台用户也毫无察觉。

### 一、定义“后厨小组”：`upstream` 块
写在 `http { ... }` 里面、`server { ... }` 外面：
```nginx
upstream app_cluster {
    # 可选策略（不写默认为轮询 round-robin）：
    # least_conn;              # 最少连接：谁当前闲就给谁
    # ip_hash;                 # 按访客 IP 哈希固定分配（同一用户总进同一台）
    # hash $request_uri consistent;  # 一致性哈希（适合缓存场景）

    server 127.0.0.1:8080 weight=3 max_fails=2 fail_timeout=10s;
    server 127.0.0.1:8081 weight=1 max_fails=2 fail_timeout=10s;
    server 127.0.0.1:8082 backup;   # 备用机：上面全挂了它才顶上！
    # server 127.0.0.1:8083 down;   # 维护下线：暂时不接流量
}

server {
    listen 80;
    server_name app.example.com;

    location / {
        proxy_pass http://app_cluster;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        # 遇某台 502/503/超时，自动重试下一台（非幂等 POST 需谨慎）
        proxy_next_upstream error timeout http_502 http_503 http_504;
    }
}
```

### 二、被动健康检查 vs 主动健康检查（面试加分！）
- **被动检查**（开源 Nginx 自带）：通过 `max_fails=2 fail_timeout=10s`——10 秒内失败 2 次，就先拉黑 10 秒，10 秒后再放一点流量探探活。
- **主动检查**：后台定时主动发请求探测后端是否健康。**开源原版 Nginx 不自带主动 HTTP 健康检查**（商业版 Nginx Plus 支持）；开源场景常用 OpenResty（`lua-resty-upstream-healthcheck`）、第三方模块 `nginx_upstream_check_module` 或 HAProxy/云负载均衡来实现。

> **小坑**：用了 `ip_hash` 后，`backup` 不生效；而且在办公楼或手机运营商 NAT 下大量用户共用一个出口 IP，会导致流量分配不均——现代无状态网站更推荐**把登录态存 Redis + 用轮询/`least_conn`**。

### 动手小练习与面试自测
1. **动手练习**：配置 `upstream` 指向 `8080` 和 `8081`，连敲 6 次 `curl http://127.0.0.1/api/` 观察轮询效果；然后停掉 `8081` 再连敲 6 次确认业务不中断。
2. **面试题**：开源原版 Nginx 支持“主动健康检查”吗？生产上一般怎么补齐？

<details>
<summary>💡 点我看参考答案</summary>

- 开源版 Nginx 默认只自带**被动健康检查**（`max_fails`/`fail_timeout`，有真实请求失败才摘除）；如需后台主动探测，可用 **OpenResty**（`lua-resty-upstream-healthcheck`）、第三方模块 `nginx_upstream_check_module`、**HAProxy**、云 ALB/SLB 或商业版 Nginx Plus。

</details>

---

## 第 26 课：HTTPS / SSL 证书申请与自动续期 【求职必学】

**本课目标**：把网站变成带“安全小锁”的 HTTPS，再也不用担心证书过期。

### 一、用 Certbot 免费申请 Let's Encrypt 证书（真实公网域名）
前提：你的域名已经 DNS 解析到这台服务器公网 IP，且防火墙/安全组放行了 `80` 和 `443`。
```bash
# Ubuntu / Debian
sudo apt install -y certbot python3-certbot-nginx
# Rocky Linux / AlmaLinux / RHEL
# sudo dnf install -y epel-release && sudo dnf install -y certbot python3-certbot-nginx
# Mac（本地管理或 DNS 验证签证书用）
# brew install certbot
# Windows：生产一般跑在 Linux 服务器/WSL 2/Docker 中；原生 Windows IIS/Nginx 可了解 win-acme

sudo certbot --nginx -d example.com -d www.example.com
# 测试自动续期是否正常（Let's Encrypt 证书有效期 90 天，Certbot 默认会配好定时续期）
sudo certbot renew --dry-run
# ⚠️ 关键！如果用 certonly 手动签证书，记得加续期后自动重载钩子：
sudo certbot certonly --webroot -w /var/www/html -d example.com --deploy-hook "systemctl reload nginx"
```
> 另一个非常强大的续期工具是 **`acme.sh`**（支持通过阿里云/腾讯云 DNS API 验证，不用开 80 端口也能签**泛域名证书 `*.example.com`**！并且支持 `--reloadcmd "systemctl reload nginx"` 自动生效）。

### 二、标准 HTTPS 生产配置（Nginx 1.25.1+ 推荐 `http2 on;`）
```nginx
# 80 端口全部 301 永久跳转到 HTTPS
server {
    listen 80;
    server_name example.com www.example.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    http2 on;   # 老版本 Nginx(<1.25.1) 写成 listen 443 ssl http2;
    server_name example.com www.example.com;

    # 证书链（注意用 fullchain.pem，不是 cert.pem，避免手机端报不信任！）
    ssl_certificate     /etc/letsencrypt/live/example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/example.com/privkey.pem;

    # 只开启安全的 TLS 1.2 和 1.3
    ssl_protocols       TLSv1.2 TLSv1.3;
    ssl_session_cache   shared:SSL:10m;
    ssl_session_timeout 10m;

    # HSTS：告诉浏览器未来 1 年内直接走 HTTPS（确认全站稳定后再开！）
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    location / {
        root /var/www/html;
        index index.html;
    }
}
```
- **HTTP/2 与 HTTP/3（QUIC）**：HTTP/2 支持多路复用（一条连接同时传很多图片/JS，大幅提速）；HTTP/3 改用更快的 UDP/QUIC，弱网（地铁/高铁）体验更好，Nginx 1.25+ 已实验/逐步支持 `listen 443 quic reuseport;`。

### 动手小练习与面试自测
1. **动手练习**：在任意有网环境运行 `openssl s_client -connect www.baidu.com:443 -servername www.baidu.com </dev/null 2>/dev/null | openssl x509 -noout -dates`，学会用命令行查任意网站证书有效期！
2. **面试题**：为什么证书续期成功后，网站还是报“证书已过期”？为什么 `ssl_certificate` 推荐填 `fullchain.pem` 而不是 `cert.pem`？

<details>
<summary>💡 点我看参考答案</summary>

- **续期后仍过期**：Nginx 启动时把证书加载进内存了，续期只替换了磁盘文件，**必须配 `--deploy-hook "systemctl reload nginx"`** 才会真正加载新证书！
- **`fullchain.pem`**：包含站点证书 + 中间 CA 证书链；只填 `cert.pem` 时某些手机浏览器或 `curl` 找不到完整信任链会报错。

</details>

---

## 第 27 课：网址变形记（正则、`return`/`rewrite` 与 `if` 避坑） 【求职必学】

**本课目标**：搞定域名跳转、旧地址引流，并避开 Nginx 里最著名的 `if` 陷阱。

### 一、只需要先背这 6 个正则符号
- `^`：开头；`$`：结尾
- `.`：任意单个字符；`.*`：任意多个字符
- `\.`：真正的点号（比如 `\.jpg$` 匹配以 `.jpg` 结尾）
- `( )`：捕获分组，后面可以用 `$1`、`$2` 取出来

### 二、能用 `return` 就别用 `rewrite`！
```nginx
# ✅ 推荐：裸域名跳转到 www 域名（快、清晰、不容易错）
server {
    listen 80;
    server_name example.com;
    return 301 https://www.example.com$request_uri;
}

# 旧路径批量改写：/old/abc → /new/abc
location /old/ {
    rewrite ^/old/(.*)$ /new/$1 permanent;  # permanent = 301, redirect = 302
}
# 内部隐蔽重写（浏览器地址栏不变，继续在 Nginx 里找新规则）：
rewrite ^/item/(\d+)$ /product.html?id=$1 last;
```
- `last`：重写后重新走一遍 `location` 匹配；`break`：不再重新匹配，直接按当前 `location` 找文件。
- **`301`（永久）**适合正式换域名（浏览器和搜索引擎会记住）；**`302`（临时）**适合活动页、维护跳转。

### 三、为什么老手都说 “If Is Evil”？用 `map` 优雅替代！
在 `location` 里乱用 `if` 会引发诡异行为（比如部分指令不继承、跳出预期逻辑）。**安全用法**：`if` 里面尽量**只写 `return` 或 `rewrite ... last`**；碰到按 User-Agent、来源域名、请求头做条件判断时，优先用 **`map`**（写在 `http {}` 里，性能高且绝不踩坑！）：
```nginx
# 放在 http {} 中：屏蔽已知恶意扫描 UA，正常流量放行
map $http_user_agent $is_bad_bot {
    default             0;
    ~*(sqlmap|nikto)    1;
}

server {
    if ($is_bad_bot) { return 403; }
}
```

### 动手小练习与面试自测
1. **判断练习**：`rewrite ^/old/(.*)$ /new/$1 permanent;` 和 `rewrite ^/old/(.*)$ /new/$1 last;` 有什么不同？浏览器地址栏会变吗？
2. **面试题**：把 `example.com` 跳到 `www.example.com` 推荐用 `return` 还是 `rewrite`？`if` 里面放什么动作最安全？

<details>
<summary>💡 点我看参考答案</summary>

- **`permanent` vs `last`**：`permanent` 返回 `301` 外部重定向，**地址栏会变成 `/new/...`**；`last` 是 Nginx 内部重写并重新匹配 `location`，**地址栏不变**。
- **最佳实践**：简单跳转优先用 **`return 301`**（比正则 `rewrite` 快且清晰）；`if` 里最安全的是只放 `return` 或 `rewrite ... last`，复杂条件用 `map`/`geo`。

</details>

---

## 第 28 课：前后端分离部署、跨域与 WebSocket 【求职必学】

**本课目标**：独立部署 Vue/React + 后端接口项目，彻底解决刷新 404、跨域报错和实时推送。

### 一、Vue / React 单页应用（SPA）刷新 404 修复
前端打包出来的 `dist/` 只有一个 `index.html`，点按钮跳 `/user/profile` 是前端假装切换网址，一按 `F5` 刷新，浏览器真去问 Nginx 要 `/user/profile` 文件，就会报 404！
解法就是一行 **`try_files`**：
```nginx
server {
    listen 80;
    server_name web.example.com;

    root /var/www/dist;
    index index.html;

    # 1. 前端路由兜底：先找文件，再找目录，都没有就交回 index.html 让前端路由接管！
    location / {
        try_files $uri $uri/ /index.html;
    }

    # 2. 同域名下把 /api/ 转给后端，顺便天然消除跨域问题！
    location /api/ {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    # 3. WebSocket 实时通信代理（聊天室/通知推送必须加这 3 行！）
    location /ws/ {
        proxy_pass http://127.0.0.1:8080;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_read_timeout 3600s;
    }
}
```

### 二、什么是跨域（CORS）？怎么解决？
浏览器有“同源策略”：**协议 + 域名 + 端口**只要有一个不一样（例如前端在 `http://a.com`，后端在 `http://api.a.com`），浏览器就会拦住请求报 CORS 错误。
- **最佳解法（推荐）**：用上面 Nginx 反代把前后端统一放在同一个域名下（前端调 `/api/`），**压根不跨域**！
- **备选解法**：若必须跨域名，配合 `map` 动态校验白名单域名后加 CORS 允许头（不要在带凭证时配 `*`！）：
  ```nginx
  # 放在 http {} 中：安全支持多个前端域名跨域
  map $http_origin $cors_origin {
      default                          "";
      "https://web.example.com"        $http_origin;
      "https://admin.example.com"      $http_origin;
  }
  # 放在 server/location {} 中
  add_header Access-Control-Allow-Origin $cors_origin always;
  add_header Access-Control-Allow-Methods "GET, POST, PUT, DELETE, OPTIONS" always;
  add_header Access-Control-Allow-Headers "Authorization, Content-Type" always;
  if ($request_method = OPTIONS) {
      return 204;
  }
  ```

### 动手小练习与面试自测
1. **面试题**：Vue/React 前端点击站内跳转正常，一按 `F5` 刷新就报 `404`，怎么一行解决？
2. **面试题**：Nginx 代理 WebSocket 时，除了 `proxy_pass` 还必须额外加哪 3 行关键配置？

<details>
<summary>💡 点我看参考答案</summary>

- **SPA 刷新 404**：在 `location /` 中加 **`try_files $uri $uri/ /index.html;`**。
- **WebSocket 必加 3 行**：`proxy_http_version 1.1;`、`proxy_set_header Upgrade $http_upgrade;`、`proxy_set_header Connection "upgrade";`（同时把 `proxy_read_timeout` 调长防止空闲断开）。

</details>

---

## 第 29 课：让网页加载飞起来（动静分离、压缩与缓存） 【求职必学】

**本课目标**：用 F12 亲眼看到网页体积缩小 70%、二次打开秒开。

```nginx
# 1. 开启 Gzip 压缩（放在 http {} 中，压缩文本/代码，别压本来就压缩过的 jpg/png/zip！）
gzip on;
gzip_min_length 1k;        # 小于 1KB 没必要压
gzip_comp_level 5;         # 1-9，一般 4~6 性价比最高（省 CPU）
gzip_vary on;
gzip_types text/plain text/css application/javascript application/json image/svg+xml;

# 2. 动静分离 + 浏览器强缓存（放在 server {} 中）
# 带哈希指纹的静态资源（如 app.a1b2c3.js）可以大胆缓存 30 天或 1 年
location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff2)$ {
    root /var/www/dist;
    expires 30d;
    add_header Cache-Control "public, max-age=2592000, immutable";
    access_log off;        # 静态资源日志太多可选择关闭，省磁盘
}

# index.html 入口页面不要强缓存，否则发布新版本用户还看到旧页面！
location = /index.html {
    root /var/www/dist;
    add_header Cache-Control "no-cache";
}
```
- **强缓存**（`Cache-Control: max-age` / `expires`）：过期前浏览器**压根不发请求**，直接从本地拿，最快（状态码显示 `200 (from disk/memory cache)`）。
- **协商缓存**（`no-cache` + `ETag` / `Last-Modified`）：浏览器先问一句“文件改过没？”，没改 Nginx 回个轻飘飘的 **`304 Not Modified`**，省带宽又不怕发版看到旧内容。
- **Brotli**：比 Gzip 压缩率更高（约多省 15%~20%），需要安装/编译 `ngx_brotli` 模块。

### 动手小练习与面试自测
1. **动手练习**：打开 `curl -I -H "Accept-Encoding: gzip" http://你的域名/静态css`，检查响应头里有没有出现 `Content-Encoding: gzip`。
2. **面试题**：为什么不建议给 `index.html` 配强缓存 `max-age=2592000`，却可以给 `app.a1b2c3.js` 配？为什么 `gzip` 不该去压 `.jpg` 和 `.zip`？

<details>
<summary>💡 点我看参考答案</summary>

- **缓存策略**：`app.a1b2c3.js` 文件名带内容哈希指纹，发版时文件名会变，强缓存不会看到旧代码；`index.html` 文件名永远不变，若强缓存则发版后用户长期看到旧版本（应配 `no-cache` 走协商缓存 `304`）。
- **压缩类型**：`.jpg`/`.png`/`.mp4`/`.zip` 本身已是高度压缩格式，再开 Gzip 几乎压不动，反而白白烧光服务器 CPU。

</details>
