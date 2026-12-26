# 阶段三：Nginx 正式入门（第 14~19 课）

> 现在地基打牢了，正式请出主角 **Nginx**（读作 Engine-X）！学完这一阶段，你就能独立安装、管理、看懂配置并上线你的第一个网站。

## 第 14 课：Nginx 是谁？为什么网站都离不开它 【求职必学】

**本课目标**：吃透 Nginx 的核心定位、正/反向代理区别和高性能原理。

### 一、Nginx 的四大看家本领
1. **静态资源服务**：直接从硬盘递 HTML/CSS/JS/图片，飞快！
2. **反向代理**：挡在后端程序前面帮忙接请求、藏住真实 IP 和端口。
3. **负载均衡**：把海量请求均匀分配给后面多台服务器，防止单台累趴。
4. **安全与加速入口**：统一处理 HTTPS 加密、压缩、缓存、限流、防盗链。

### 二、正向代理 vs 反向代理（面试超高频！）

| 对比维度 | 正向代理 | 反向代理 |
| :--- | :--- | :--- |
| 站在谁这边 | 站在**客户端（顾客）**这边 | 站在**服务器（后厨）**这边 |
| 谁不知道对方真实身份 | 服务器不知道真实客户端是谁 | 客户端不知道真实后端是谁 |
| 生活例子 | 托同事帮我找老板请假 | 打外卖平台客服电话，内部转给专员处理 |
| 典型场景 | 公司上网代理、校园网代理 | **Nginx 反向代理**、负载均衡网关 |

### 三、为什么 Nginx 能同时扛几万并发？
1. **Master-Worker 进程模型**：
   - `Master`（大堂经理）：不亲自端盘子，专门读配置、管员工、做平滑重载。
   - `Worker`（服务员）：真正干活接待顾客，通常数量等于 CPU 核数，互不干扰（一个挂了经理立刻再拉一个起来）。
2. **异步非阻塞 + `epoll`（大白话）**：
   - 老式服务器像“一对一专属服务员”：点完菜就干等厨师炒完，期间谁都不理。
   - Nginx 像“超级服务员”：把单子交给后厨就去接待下一桌，哪个菜炒好了（`epoll` 通知），立刻回头端走——所以极省内存、速度飞快！

### 四、同类软件简单对比
- **Apache**：老牌稳定、模块丰富，但高并发占用内存比 Nginx 高。
- **Caddy**：配置极简、自动申请 HTTPS 证书很省心，小团队流行。
- **HAProxy**：专注高性能 TCP/HTTP 负载均衡，健康检查比开源 Nginx 强。
- **Nginx**：静态 + 反代 + 负载均衡 + 生态最成熟，目前绝对主流。

### 动手小练习与面试自测
1. **动手练习**：不看笔记，用纸或画图工具画出“浏览器 → Nginx（Master/Worker） → 后端 A/B”的访问流程图。
2. **面试题**：用一句话说清正向代理和反向代理的区别？为什么 Nginx 高并发比传统“一连接一线程”省内存？

<details>
<summary>💡 点我看参考答案</summary>

- **正/反向代理**：正向站在客户端这边，帮用户出去访问并隐藏用户；反向站在服务器这边，替后端接待用户并隐藏后端真实地址。
- **高性能原因**：Master 负责管理，少量 Worker 进程靠 **异步非阻塞 + Linux `epoll` 事件驱动**同时处理成千上万个连接，不阻塞干等、不做频繁线程切换。

</details>

---

## 第 15 课：两种方式安装 Nginx 【求职必学】

**本课目标**：掌握快速安装和生产最常用的源码编译安装。

### 方式一：包管理器一键安装（入门练习最快）
```bash
# Ubuntu / Debian
sudo apt update && sudo apt install -y nginx

# Rocky Linux / AlmaLinux
sudo dnf install -y nginx

# 验证版本和安装成功
nginx -v
sudo systemctl enable --now nginx
```
打开浏览器访问 `http://你的服务器IP`（本机 WSL 则访问 `http://127.0.0.1`），看到 **Welcome to nginx!** 就成功了！

### 方式二：源码编译安装（公司生产常用，能自由选模块和版本）
```bash
# 1. 先装编译依赖
#    Ubuntu / Debian：
sudo apt install -y build-essential libpcre3-dev zlib1g-dev libssl-dev wget
#    Rocky Linux / AlmaLinux / RHEL：
#    sudo dnf install -y gcc make pcre2-devel zlib-devel openssl-devel wget

# 2. 下载并解压稳定版源码（截至 2026-12 最新稳定版为 1.30.9，主线为 1.31.11，以 nginx.org 为准）
cd /tmp
wget https://nginx.org/download/nginx-1.30.9.tar.gz
tar -xzvf nginx-1.30.9.tar.gz
cd nginx-1.30.9

# 3. 检查环境并指定安装路径和常用模块
./configure \
  --prefix=/usr/local/nginx \
  --with-http_ssl_module \
  --with-http_v2_module \
  --with-http_gzip_static_module \
  --with-http_stub_status_module \
  --with-stream

# 4. 编译并安装
make -j$(nproc)
sudo make install

# 5. 做个软链接，以后直接敲 nginx 就行
sudo ln -sf /usr/local/nginx/sbin/nginx /usr/local/bin/nginx
nginx -V    # 注意大写 V，能看到刚才编译的所有模块参数！
```
> **小贴士**：`--with-stream` 是为了支持 TCP/UDP 四层转发（比如代理 MySQL/Redis 端口）；`--with-http_stub_status_module` 是后面的监控状态页模块。

### 方式三：Windows 与 Mac 本机快速体验版（仅用于临时练手，生产 95% 是 Linux！）
- **Windows 原生体验**：去 `nginx.org/en/download.html` 下载 Windows `.zip`（官方通常推荐 Windows 使用**主线版**，如 `nginx-1.31.11.zip`），解压到**没有中文和空格的路径**（比如 `C:\nginx`）：
  ```powershell
  cd C:\nginx
  start nginx          # 后台启动（不要双击 nginx.exe 多次，会起多个进程！）
  .\nginx.exe -t       # 校验配置
  .\nginx.exe -s reload
  .\nginx.exe -s quit  # 优雅停止（若卡住可用 taskkill /F /IM nginx.exe）
  ```
- **Mac 原生体验（Homebrew）**：
  ```bash
  brew install nginx
  brew services start nginx    # 启动并开机自启
  nginx -t && nginx -s reload
  ```
  > **Mac 芯片路径差异（高频坑！）**：**Apple Silicon（M1/M2/M3/M4）** 配置在 `/opt/homebrew/etc/nginx/nginx.conf`，网页目录在 `/opt/homebrew/var/www`；**Intel 老款 Mac** 配置在 `/usr/local/etc/nginx/nginx.conf`，默认监听端口通常是 **`8080`**（不是 `80`！）。

### 动手小练习与面试自测
1. **动手练习**：在你的 Linux 里装好 Nginx（新手先用 `apt`/`dnf`），运行 `nginx -v` 和 `nginx -V`，对比小写 `-v` 和大写 `-V` 输出的区别。
2. **面试题**：公司生产环境为什么有时选择源码编译安装 Nginx，而不是直接 `apt install`？

<details>
<summary>💡 点我看参考答案</summary>

- **核心原因**：① 可精确锁定统一版本；② 可按需裁剪或加上第三方模块（如 `ngx_brotli`、主动健康检查模块）；③ 可统一安装路径和运行参数，方便多机标准化管理。
- **`-v` vs `-V`**：小写只看版本号；大写还会打印**完整编译参数（`configure arguments`）**，做平滑升级时必用！

</details>

---

## 第 16 课：Nginx 管家手册（目录、命令与平滑升级） 【求职必学】

**本课目标**：养成“改完必测、平滑重载”的职业习惯。

### 一、目录结构对照表（Linux / Mac / Windows 全对照）

| 用途 | Ubuntu `apt` | Rocky/RHEL `dnf` | Linux 源码编译 | Mac Homebrew（M 芯片 / Intel） | Windows 原生 `.zip` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 主配置 | `/etc/nginx/nginx.conf` | `/etc/nginx/nginx.conf` | `/usr/local/nginx/conf/nginx.conf` | `/opt/homebrew/etc/nginx/nginx.conf` / `/usr/local/etc/nginx/nginx.conf` | `C:\nginx\conf\nginx.conf` |
| 子配置 | `sites-enabled/` 或 `conf.d/` | `conf.d/` | 自定义 `conf/conf.d/` | 同级 `servers/` | 自定义 `conf\conf.d\` |
| 网页目录 | `/var/www/html` | `/usr/share/nginx/html` | `/usr/local/nginx/html` | `/opt/homebrew/var/www` / `/usr/local/var/www` | `C:\nginx\html\` |
| 日志目录 | `/var/log/nginx/` | `/var/log/nginx/` | `/usr/local/nginx/logs/` | `/opt/homebrew/var/log/nginx/` / `/usr/local/var/log/nginx/` | `C:\nginx\logs\` |
| PID 文件 | `/run/nginx.pid` | `/run/nginx.pid` | `/usr/local/nginx/logs/nginx.pid` | 同级 `var/run/nginx.pid` | `C:\nginx\logs\nginx.pid` |

### 二、必须形成肌肉记忆的日常命令
```bash
nginx                   # 启动
nginx -t                # 🔎 语法检查（改完配置第一件事永远敲它！）
nginx -T                # 打印完整生效配置（含所有 include，排错神器！）
nginx -s reload         # ✅ 平滑重载配置（不踢掉正在访问的用户！）
nginx -s quit           # 优雅停止（等手头请求处理完再关）
nginx -s stop           # 立刻强行停止
nginx -s reopen         # 重新打开日志文件（日志切割时必用）
nginx -c /path/to.conf  # 指定别的配置文件启动
```

### 三、生产级操作：平滑升级 Nginx 版本（不停机）
面试常问：“线上有用户正在访问，怎么给 Nginx 升级版本？”
思路：
1. 用**与原来相同的 `./configure` 参数**（通过 `nginx -V` 查看）编译新版本，只执行 `make`，**不要** `make install` 覆盖。
2. 备份旧二进制文件 `mv nginx nginx.old`，把新的 `objs/nginx` 拷过去。
3. 发送 `USR2` 信号给旧 Master：启动新 Master + 新 Worker，此时新旧并存。
4. 发送 `WINCH` 信号给旧 Master：让旧 Worker 优雅退场，请求全走新版本。
5. 验证没问题后发 `QUIT` 给旧 Master 正式收工（如有问题则发 `HUP` 秒回滚）。

### 动手小练习与面试自测
1. **动手练习**：依次执行 `nginx -t`、`nginx -T | head -n 40`，找找你当前主配置文件和日志目录在哪。
2. **面试题**：直接 `nginx -s stop` 和 `nginx -s quit` 有什么区别？给 Nginx 发 `USR1` 信号是干什么用的？

<details>
<summary>💡 点我看参考答案</summary>

- **`stop` vs `quit`**：`stop` 立刻暴力掐断（正在下载/下单的用户会直接断线）；`quit` 是优雅退出（等手头已接收的请求处理完再关闭）。
- **`USR1`**：通知 Nginx 重新打开日志文件（等效 `nginx -s reopen`），配合 `logrotate` 日志切割使用，防止继续写进旧文件。

</details>

---

## 第 17 课：像读菜单一样看懂 `nginx.conf` 【求职必学】

**本课目标**：看到任何一份陌生配置文件，30 秒抓出骨架。

### 一、铁律
- 每条**简单指令**结尾必须写 **分号 `;`**（忘写分号是新手第一大报错）。
- 每组**配置块**用 **大括号 `{ }`** 包起来。
- `#` 开头表示注释（给人类看的说明，Nginx 会忽略）。

### 二、完整骨架（三层嵌套：全局/events → http → server → location）
```nginx
user  www-data;                  # Worker 员工用哪个低权限身份干活
worker_processes  auto;          # 雇几个服务员（auto = CPU 核数）
error_log  /var/log/nginx/error.log warn;
pid        /run/nginx.pid;

events {
    worker_connections  1024;    # 每个服务员最多同时接待多少连接
}

http {
    include       mime.types;    # 认识 .html/.jpg/.css 等文件类型
    default_type  application/octet-stream;

    # 自定义访问日志格式
    log_format main '$remote_addr - [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" "$http_user_agent"';
    access_log  /var/log/nginx/access.log  main;

    sendfile        on;          # 高效发静态文件
    keepalive_timeout  65;       # 保持连接多久不断

    # 🌟 最佳实践：把每个网站的 server 配置拆成单独文件放进 conf.d/
    include /etc/nginx/conf.d/*.conf;
}
```
一个独立网站文件 `/etc/nginx/conf.d/demo.conf`：
```nginx
server {
    listen       80;                  # 听哪个端口
    server_name  demo.example.com;    # 管哪个域名（可写多个，空格隔开）

    location / {
        root   /var/www/demo;
        index  index.html;
    }
}
```

### 三、最常用的内置变量（记几个就行）
- `$host`：请求的域名
- `$remote_addr`：客户端 IP（经过 CDN/代理时可能是上一层代理的 IP）
- `$request_uri`：带参数的完整路径（如 `/search?q=nginx`）
- `$uri`：不带参数的路径（如 `/search`）
- `$args`：`?` 后面的查询参数（如 `q=nginx`）
- `$status`：返回的状态码（如 `200`）
- `$request_time`：整个请求耗时（单位秒，查慢接口神器）

### 四、防恶意域名解析：`default_server` 与 `return 444`
互联网上有大量扫描器直接拿 IP 或乱填域名敲你的 80/443 端口。放一个兜底黑洞 `server` 把不认识的域名直接掐断，非常专业：
```nginx
server {
    listen 80 default_server;
    server_name _;
    return 444;    # Nginx 独有非标状态码：不回任何内容，直接断开连接，省带宽防探测！
}
```
> **小提示（Nginx 处理请求的阶段顺序，精简版）**：Nginx 收到请求后大致按 `rewrite（重写/跳转） → access（allow/deny 权限控制） → content（读文件/代理后端）` 的顺序执行。所以不要奇怪为什么 `return` 总比 `deny all` 先触发！

### 动手小练习与面试自测
1. **动手练习**：运行 `nginx -T | grep -E "server_name|listen"`，看看当前机器上所有 `server` 块各监听了哪些端口和域名。
2. **面试题**：为什么 Nginx 配置里通常建议把每个网站拆到 `/etc/nginx/conf.d/*.conf`？`return 444` 是什么意思？

<details>
<summary>💡 点我看参考答案</summary>

- **拆分好处**：避免主 `nginx.conf` 臃肿难改，某个站点改动/回滚/下线互不影响，方便 Git 追踪和 Ansible 批量分发。
- **`return 444`**：Nginx 特有动作，不给客户端返回任何响应头或正文，直接关闭连接，常用于 `default_server` 挡掉恶意 IP 直连或未授权域名。

</details>

---

## 第 18 课：`location` 匹配规则与 `root`/`alias` 大坑 【求职必学】

**本课目标**：给你 5 条规则和一个网址，能 100% 猜中命中哪一条。

### 一、`location` 匹配符号与优先级（从高到低！）

| 优先级 | 写法 | 含义 | 例子 |
| :--- | :--- | :--- | :--- |
| **1（最高）** | `location = /path` | **精确匹配**（一字不差） | `= /` 只匹配首页 |
| **2** | `location ^~ /path` | **前缀匹配**（匹配上就停止，不再看正则！） | `^~ /static/` |
| **3** | `location ~ 正则` | **正则匹配（区分大小写）** | `~ \.php$` |
| **3** | `location ~* 正则` | **正则匹配（不区分大小写）** | `~* \.(jpg|png|gif)$` |
| **4（最低）** | `location /path` | **普通前缀匹配**（取匹配最长的那条） | `/api/` 优先于 `/` |

> **注意**：正则匹配按配置文件里**从上到下**的顺序，命中第一条就停；普通前缀匹配不管顺序，**谁最长谁赢**！

```nginx
location = / {              # 访问 / 时命中这条（最快！）
    return 200 "home";
}
location ^~ /images/ {      # 访问 /images/a.png 命中这条，不会再匹配下面的正则
    root /data;
}
location ~* \.(jpg|png)$ {  # 访问 /pic/a.PNG 命中这条
    root /data/media;
}
location / {                # 其他所有路径的兜底
    root /var/www/html;
}
```

### 二、经典大坑：`root` vs `alias`
假设用户访问 **`http://example.com/static/logo.png`**：

- **用 `root`**：把 `location` 路径**拼在**目录后面！
  ```nginx
  location /static/ {
      root /var/www;   # 实际找文件：/var/www/static/logo.png
  }
  ```
- **用 `alias`**：把 `location` 路径**替换掉**！
  ```nginx
  location /static/ {
      alias /var/www/assets/;  # 实际找文件：/var/www/assets/logo.png
  }
  ```

> **⚠️ 高危安全漏洞（面试加分项）**：  
> `alias` 后面**必须和 `location` 一样以 `/` 结尾**！比如下面这种错误写法：

```nginx
# ❌ 错误示范：location 没斜杠，alias 有斜杠
location /i {
    alias /data/images/;
}
```

> 攻击者访问 `/i../etc/passwd` 会被拼成 `/data/images/../etc/passwd`，直接窃取服务器敏感文件（叫 **Alias 目录穿越漏洞**）！

### 动手小练习与面试自测
1. **判断练习**：按上面 4 条 `location` 示例，访问 `/static/a.png` 和 `/images/b.jpg` 分别命中哪条？
2. **面试题**：若 `location /app/ { alias /data/web/; }`，访问 `/app/index.html` 时 Nginx 会去硬盘哪个路径找文件？如果把 `alias` 换成 `root` 呢？

<details>
<summary>💡 点我看参考答案</summary>

- **第 1 题**：`/static/a.png` 命中正则 `~* \.(jpg|png)$`；`/images/b.jpg` 命中 `^~ /images/`（因为 `^~` 命中后就不再匹配正则！）。
- **第 2 题**：用 `alias` 去 **`/data/web/index.html`**（替换掉 `/app/`）；用 `root` 去 **`/data/web/app/index.html`**（把 `/app/` 拼上去）。

</details>

---

## 第 19 课：把你的第一个网站放上网（静态站与基础日志） 【求职必学】

**本课目标**：亲手部署一个静态网站、配置自定义 404 页面、在日志里找到自己的访问记录。

### 一、动手做：创建网页和配置
```bash
sudo mkdir -p /var/www/hello
echo "<h1>你好！这是我的第一个 Nginx 网站</h1>" | sudo tee /var/www/hello/index.html
echo "<h1>哎呀，页面走丢啦（404）</h1>" | sudo tee /var/www/hello/404.html
```
新建 `/etc/nginx/conf.d/hello.conf`：
```nginx
server {
    listen 8088;                    # 先用 8088 演示，不和默认 80 冲突
    server_name _;

    root /var/www/hello;
    index index.html index.htm;
    charset utf-8;                  # 防止中文乱码！

    # 自定义 404 页面
    error_page 404 /404.html;
    location = /404.html {
        internal;                   # 只允许 Nginx 内部错误时跳转
    }

    # 如果想做一个简单的文件下载站，取消下面注释即可：
    # location /files/ {
    #     autoindex on;             # 开启目录列表
    #     autoindex_exact_size off; # 大小显示成 MB/KB
    #     autoindex_localtime on;   # 显示服务器本地时间
    # }
}
```
检测并重载：
```bash
sudo nginx -t && sudo nginx -s reload
curl http://127.0.0.1:8088/          # 看到中文欢迎页
curl -i http://127.0.0.1:8088/abc    # 看到 404 和自定义页面
```

### 二、看懂两条最关键的日志
- **访问日志 `access.log`**：谁、什么时候、要了什么网址、返回什么状态码、用了多大流量。
  ```text
  127.0.0.1 - - [26/Dec/2026:16:10:01 +0800] "GET /abc HTTP/1.1" 404 38 "-" "curl/8.5.0"
  ```
- **错误日志 `error.log`**：只要网站出问题（403/404/500/502/启动失败），**永远先看 `error.log`！**
  ```bash
  sudo tail -n 30 /var/log/nginx/error.log
  ```
  - 看到 `Permission denied` → 查文件权限和 SELinux。
  - 看到 `No such file or directory` → 查 `root`/`alias` 路径写错没。
  - 看到 `Connection refused` → 后端程序没启动或端口不对。

### 动手小练习与面试自测
1. **动手练习**：按本课配置启动 8088 静态站，故意把 `/var/www/hello/index.html` 改名后访问首页，观察 `access.log` 和 `error.log` 各新增了什么。
2. **面试题**：线上排查任何 Nginx 异常，第一眼看哪个文件？`internal;` 放在自定义错误页 `location` 里有什么作用？

<details>
<summary>💡 点我看参考答案</summary>

- **第 1 眼**：永远先看 `error.log`（往往直接写明了路径、权限或拒绝连接的具体原因）。
- **`internal;`**：只允许 Nginx 内部跳转（如发生 404 时）访问该文件，防止用户直接敲 `/404.html` 看到错误页。

</details>
