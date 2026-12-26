# -*- coding: utf-8 -*-
import html
import json
import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHAPTERS_DIR = os.path.join(BASE_DIR, "chapters")
OUT_MD = os.path.join(BASE_DIR, "Nginx_从零到求职完整教程.md")
OUT_HTML = os.path.join(BASE_DIR, "Nginx_从零到求职完整教程.html")

INTRO_MD = """# Nginx + Linux 运维从零基础到求职完整教程（48 课全本·精修版）

> **献给完全没有经验的你**：这不是一份只有目录的大纲，而是一本**可以直接离线阅读、随时随地打开就学的完整入门到求职实战手册**（**版本基线已同步至 2026-12 最新稳定/LTS**，含 Nginx 1.30.9、Ubuntu 26.04 LTS、Rocky Linux 10、MySQL 8.4/9.7 LTS、Redis 8/Valkey 9.2、Prometheus v3 LTS、Grafana 13 及 K8s `ingress-nginx` 退役 → Gateway API 演进说明）。  
> 全书共 **8 个阶段、48 课**，**每一课均配齐「动手小练习 + 面试自测 + 可折叠参考答案」**，并附赠 **6 张核心原理图解（HTML 版）** 和一套开箱即跑的 **`graduation-project/` 毕业项目模板**。已覆盖网络/DNS/HTTP/HTTPS、Linux（含挂硬盘/后台守护/时间同步/`rsync`/OOM/SSH 跳板机与隧道/信创常识）、Nginx 全套核心与进阶（含 `default_server`/`map`/`geo`/`stream`/真实 IP/SSE 流式 `proxy_buffering`/`gRPC`）、日志三剑客、Shell、MySQL（含慢查询与 `binlog` 时间点恢复）/Redis（含大 Key/哨兵/集群）、监控告警闭环（含 Zabbix 对比）、Keepalived、Ansible、Git、Docker（含日志上限）/Compose、云平台、CI/CD、Python/OpenResty/K8s 入门、运维规范、毕业项目与求职面试。

## 怎么用这本书最省力？

- **看标签决定优先级**：
  - `【求职必学】`（44 课）：投初级 Linux 运维 / 实施运维 / 应用运维前必须吃透。
  - `【高薪加分】`（4 课）：第 42/44/45/46 课，入职后或冲高薪 SRE / DevOps 时再深挖，**不要因为这 4 课不敢投简历**！
- **推荐时间节奏（每天 2 小时）**：
  - 阶段 1~3（第 1~19 课）：约 1 个月，彻底告别零基础，能独立在 Linux 上部署静态网站。
  - 阶段 4~6（第 20~31 课）：约 1.5 个月，掌握反代/负载均衡/HTTPS/前后端分离/MySQL/Redis/日志排障。
  - 阶段 7~8（第 32~48 课）：约 1.5~2.5 个月，掌握安全/监控告警/压测/高可用/Ansible/Docker/毕业项目与面试。

## 零基础高频名词速查表

| 名词 | 大白话翻译 |
| :--- | :--- |
| **客户端 / 服务器** | 发起请求的软件（浏览器/App）/ 提供网页与数据的 24 小时电脑 |
| **IP / 域名 / DNS** | 数字门牌号 / 好记的店名 / 把店名查成门牌号的电话黄页 |
| **端口（Port）** | 同一台电脑上的房间号（`22` SSH、`80` HTTP、`443` HTTPS、`3306` MySQL、`6379` Redis） |
| **静态资源 / 动态资源** | 现成固定文件（图片/HTML/CSS，像矿泉水）/ 需要程序现算的接口（登录/订单，像现炒菜） |
| **正向代理 / 反向代理** | 替客户端出去访问（藏客户端）/ 替服务器接待访客（藏后端） |
| **负载均衡** | 把客流均匀分配给后面多台服务器，防止单台累趴 |
| **TLS/SSL 证书** | 网站电子身份证，让浏览器地址栏亮起 HTTPS 安全小锁 |
| **平滑重载（reload）** | 换新配置不踢掉正在访问的用户 |
| **QPS** | 每秒钟处理的请求数（衡量网站扛流量能力） |
| **OOM Killer** | 内存彻底爆满时，Linux 内核自动杀掉最大占用进程的自保机制 |
| **容器（Docker）** | 把程序和运行环境打包在一起的轻量小盒子，换电脑照样跑 |
| **高可用（HA）** | 某台机器突然坏了，备用机自动顶上，用户无感知 |
| **幂等性** | 同一个操作执行 1 次和执行 10 次结果一样安全（Ansible 的看家本领） |

---

"""

APPENDIX_MD = r"""
---

# 附录：随身速查命令卡片

```bash
# ===== Linux 急救 =====
df -h && df -i                          # 查磁盘空间与 inode
free -h && uptime                       # 查内存与 CPU 负载
dmesg -T | grep -iE "oom|killed"        # 查是不是内存爆了被系统强杀
ss -tulnp | grep -E '80|443|8080'       # 查端口被谁占用
ip addr && ip route                     # 查网卡 IP 和默认网关
systemctl status nginx                  # 查服务状态
journalctl -u nginx -n 50 --no-pager    # 查服务系统日志

# ===== Nginx 急救 =====
nginx -v / nginx -V                     # 看版本号 / 编译参数
nginx -t                                # 语法检测（改完必敲！）
nginx -T                                # 打印完整生效配置（含所有 include）
nginx -s reload                         # 平滑重载配置
tail -f /var/log/nginx/error.log        # 实时盯报错日志

# ===== 日志 TOP10 统计 =====
awk '{print $1}' /var/log/nginx/access.log | sort | uniq -c | sort -nr | head -n 10
awk '{print $9}' /var/log/nginx/access.log | sort | uniq -c | sort -nr

# ===== 网络 & 证书排查 =====
dig example.com +short                  # 查 DNS 解析
nc -zv 127.0.0.1 8080                   # 测端口连通
curl -vI http://127.0.0.1:80            # 看完整响应头
openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null | openssl x509 -noout -dates

# ===== Docker 急救 =====
docker ps                               # 看运行中的容器
docker compose up -d                    # 一键启动全栈
docker exec -it my-nginx nginx -t       # 容器内校验配置
```

## 三平台（Linux / Mac / Windows）常用命令速查对照表

| 场景 | Linux（Ubuntu / Rocky） | Mac（终端） | Windows（PowerShell） |
| :--- | :--- | :--- | :--- |
| 装软件 | `sudo apt install` / `sudo dnf install` | `brew install` | `winget install`（或用 WSL 2） |
| 查 DNS 解析 | `dig domain +short` | `dig domain +short` | `Resolve-DnsName domain` |
| 测端口连通 | `nc -zv IP 8080` | `nc -zv IP 8080` | `Test-NetConnection IP -Port 8080` |
| 发 HTTP 请求 | `curl -vI URL` | `curl -vI URL` | **`curl.exe -vI URL`**（务必加 `.exe`） |
| 搜日志关键词 | `grep "502" access.log` | `grep "502" access.log` | `Select-String "502" access.log` |
| 原地改文件 | `sed -i 's/a/b/g' file` | **`sed -i '' 's/a/b/g' file`** | VS Code 或在 WSL 2 中用 `sed` |
| 查网卡 / IP | `ip addr` | `ifconfig` | `Get-NetIPAddress -AddressFamily IPv4` |
| 查端口占用 | `ss -tulnp` | `lsof -i :80` | `Get-NetTCPConnection -State Listen` |
| `hosts` 路径 | `/etc/hosts` | `/etc/hosts` | `C:\Windows\System32\drivers\etc\hosts` |
| 核对 SHA256 | `sha256sum file` | `shasum -a 256 file` | `Get-FileHash file -Algorithm SHA256` |
| 传 SSH 公钥 | `ssh-copy-id user@IP` | `ssh-copy-id user@IP` | `Get-Content ...pub \| ssh user@IP "..."` |
| 同步目录 | `rsync -avz src/ dst/` | `rsync -avz src/ dst/` | WSL 2 `rsync` 或 `robocopy src dst /MIR` |

## 彩蛋：老手暗坑与进阶小技巧速查（封版补充）

不用再加新课了，这半页把日常和面试里容易撞到的“小众但关键”的技巧一次收齐：

| 技巧 / 指令 | 解决什么问题 | 关键写法 / 示例 |
| :--- | :--- | :--- |
| **`add_header` / `proxy_set_header` 继承坑** | 子 `location` 写了任意一条就会**清空**外层全部同名头 | 抽成 snippet 在各 `location` 中 `include`，或显式补齐 |
| **IPv6 双栈监听** | 现代云服务器与手机网络大量走 IPv6 | 同时写 `listen 80;` + `listen [::]:80;`（443 同理：`listen [::]:443 ssl;`） |
| **`proxy_redirect`** | 后端发 `302` 时误跳到 `http://127.0.0.1:8080/login` | `proxy_redirect http://127.0.0.1:8080/ https://$host/;` |
| **`proxy_intercept_errors`** | 后端返回 `404/500` 时改由 Nginx 统一展示漂亮错误页 | `proxy_intercept_errors on;` 配合 `error_page 500 502 503 504 /50x.html;` |
| **原生轻量灰度 `split_clients`** | 不上 OpenResty 也能按比例做 A/B 测试或灰度发布 | `split_clients "${remote_addr}${http_user_agent}" $variant { 10% v2; * v1; }` |
| **统一鉴权 `auth_request`** | 把内部后台访问交给一个独立登录校验接口把关 | `auth_request /_auth;`（校验接口回 `200` 放行，回 `401/403` 拦截） |
| **mTLS 双向 HTTPS 认证** | 金融/内网 API 场景：不仅客户端验服务器，服务器也验客户端证书 | `ssl_client_certificate /etc/nginx/ca.crt;` + `ssl_verify_client on;` |
| **Linux `visudo`** | 安全编辑 `/etc/sudoers` 给普通用户按需放权（写错自动拦截） | `sudo visudo`（**不要**直接用 `vim /etc/sudoers`） |
| **Linux `fail2ban`** | 自动监控 SSH/Nginx 日志，连续输错密码或狂扫直接封 IP | `sudo apt install -y fail2ban && sudo systemctl enable --now fail2ban` |
| **Linux `chattr +i`** | 给关键文件（如生产配置/防火墙脚本）加“不可删改锁”，连 root 都不能误删 | 加锁：`sudo chattr +i file`；解锁：`sudo chattr -i file`；查看：`lsattr file` |

> **最后一句寄语**：学习运维和 Nginx 最好的方法不是“看十遍”，而是“亲手敲一遍、故意改错一次、再亲手修好一次”。你每修好一个 `502` 或 `403`，离真正的 Offer 就近了一大步！
"""


LESSON_DIAGRAMS = {
    1: """<figure class="diagram-card">
<figcaption>图解：一次网页访问的完整路径（Nginx 站在服务器大门口）</figcaption>
<svg viewBox="0 0 760 175" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="浏览器到Nginx到后端请求响应图">
  <defs>
    <marker id="arr1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0 1 L9 5 L0 9 z" class="svg-arrow-head"/>
    </marker>
  </defs>
  <rect x="20" y="50" width="145" height="72" rx="12" class="svg-box"/>
  <text x="92" y="80" text-anchor="middle" class="svg-title">浏览器 / App</text>
  <text x="92" y="102" text-anchor="middle" class="svg-sub">客户端（顾客）</text>

  <rect x="285" y="42" width="185" height="88" rx="12" class="svg-box-accent"/>
  <text x="377" y="74" text-anchor="middle" class="svg-title">Nginx 网关</text>
  <text x="377" y="96" text-anchor="middle" class="svg-sub">前台领位员（80/443）</text>
  <text x="377" y="114" text-anchor="middle" class="svg-mini">直接递静态 / 转发动态</text>

  <rect x="590" y="18" width="150" height="58" rx="10" class="svg-box"/>
  <text x="665" y="43" text-anchor="middle" class="svg-title">静态文件目录</text>
  <text x="665" y="62" text-anchor="middle" class="svg-sub">HTML / CSS / 图片</text>

  <rect x="590" y="98" width="150" height="58" rx="10" class="svg-box"/>
  <text x="665" y="123" text-anchor="middle" class="svg-title">后端程序</text>
  <text x="665" y="142" text-anchor="middle" class="svg-sub">Java / Python / Node</text>

  <line x1="168" y1="73" x2="281" y2="73" class="svg-line" marker-end="url(#arr1)"/>
  <text x="224" y="65" text-anchor="middle" class="svg-mini">1. Request 请求</text>
  <line x1="281" y1="99" x2="168" y2="99" class="svg-line-dash" marker-end="url(#arr1)"/>
  <text x="224" y="117" text-anchor="middle" class="svg-mini">4. Response 响应</text>

  <line x1="473" y1="68" x2="586" y2="48" class="svg-line" marker-end="url(#arr1)"/>
  <text x="530" y="49" text-anchor="middle" class="svg-mini">2a. 直接拿</text>
  <line x1="473" y1="104" x2="586" y2="125" class="svg-line" marker-end="url(#arr1)"/>
  <text x="530" y="131" text-anchor="middle" class="svg-mini">2b. 反向代理</text>
</svg>
</figure>""",
    4: """<figure class="diagram-card">
<figcaption>图解：HTTPS 混合加密（先非对称安全传钥匙，再对称飞快传数据）</figcaption>
<svg viewBox="0 0 760 198" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="HTTPS混合加密握手流程图">
  <defs>
    <marker id="arr4" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0 1 L9 5 L0 9 z" class="svg-arrow-head"/>
    </marker>
  </defs>
  <rect x="30" y="14" width="150" height="38" rx="8" class="svg-box"/>
  <text x="105" y="38" text-anchor="middle" class="svg-title">浏览器（客户端）</text>
  <rect x="580" y="14" width="150" height="38" rx="8" class="svg-box-accent"/>
  <text x="655" y="38" text-anchor="middle" class="svg-title">Nginx（带证书）</text>
  <line x1="105" y1="54" x2="105" y2="188" class="svg-guide"/>
  <line x1="655" y1="54" x2="655" y2="188" class="svg-guide"/>

  <line x1="109" y1="78" x2="650" y2="78" class="svg-line" marker-end="url(#arr4)"/>
  <text x="380" y="71" text-anchor="middle" class="svg-mini">1. ClientHello：你好，我想加密通信（列出支持的算法）</text>

  <line x1="650" y1="112" x2="109" y2="112" class="svg-line" marker-end="url(#arr4)"/>
  <text x="380" y="105" text-anchor="middle" class="svg-mini">2. ServerHello + 发送 CA 数字证书（含公钥）</text>

  <line x1="109" y1="146" x2="650" y2="146" class="svg-line" marker-end="url(#arr4)"/>
  <text x="380" y="139" text-anchor="middle" class="svg-mini">3. 校验证书可信 → 用非对称算法安全商定「临时对称密钥」</text>

  <line x1="109" y1="178" x2="650" y2="178" class="svg-line-dash" marker-start="url(#arr4)" marker-end="url(#arr4)"/>
  <text x="380" y="171" text-anchor="middle" class="svg-mini">4. 全程改用飞快的「对称密钥」加密传输网页与接口数据</text>
</svg>
</figure>""",
    18: """<figure class="diagram-card">
<figcaption>图解：Nginx location 匹配优先级决策树</figcaption>
<svg viewBox="0 0 760 155" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="location匹配优先级图">
  <defs>
    <marker id="arr18" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M0 1 L9 5 L0 9 z" class="svg-arrow-head"/>
    </marker>
  </defs>
  <rect x="14" y="42" width="142" height="72" rx="10" class="svg-box-accent"/>
  <text x="85" y="69" text-anchor="middle" class="svg-title">① 精确 =</text>
  <text x="85" y="90" text-anchor="middle" class="svg-mini">一字不差立刻停</text>
  <text x="85" y="106" text-anchor="middle" class="svg-mini">优先级最高</text>

  <rect x="196" y="42" width="154" height="72" rx="10" class="svg-box"/>
  <text x="273" y="69" text-anchor="middle" class="svg-title">② 最长前缀 ^~</text>
  <text x="273" y="90" text-anchor="middle" class="svg-mini">取最长，命中即停</text>
  <text x="273" y="106" text-anchor="middle" class="svg-mini">不再看正则！</text>

  <rect x="390" y="42" width="160" height="72" rx="10" class="svg-box"/>
  <text x="470" y="69" text-anchor="middle" class="svg-title">③ 正则 ~ / ~*</text>
  <text x="470" y="90" text-anchor="middle" class="svg-mini">按文件从上到下</text>
  <text x="470" y="106" text-anchor="middle" class="svg-mini">命中第一条就停</text>

  <rect x="590" y="42" width="156" height="72" rx="10" class="svg-box"/>
  <text x="668" y="69" text-anchor="middle" class="svg-title">④ 普通前缀</text>
  <text x="668" y="90" text-anchor="middle" class="svg-mini">无符号前缀匹配</text>
  <text x="668" y="106" text-anchor="middle" class="svg-mini">谁最长谁赢</text>

  <line x1="158" y1="78" x2="192" y2="78" class="svg-line" marker-end="url(#arr18)"/>
  <line x1="352" y1="78" x2="386" y2="78" class="svg-line" marker-end="url(#arr18)"/>
  <line x1="552" y1="78" x2="586" y2="78" class="svg-line" marker-end="url(#arr18)"/>
  <text x="175" y="68" text-anchor="middle" class="svg-mini">未中</text>
  <text x="369" y="68" text-anchor="middle" class="svg-mini">未中</text>
  <text x="569" y="68" text-anchor="middle" class="svg-mini">未中</text>
</svg>
</figure>""",
    21: """<figure class="diagram-card">
<figcaption>图解：TCP 三次握手（建立连接）与四次挥手（优雅挂断）</figcaption>
<svg viewBox="0 0 760 198" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="TCP三次握手与四次挥手图">
  <defs>
    <marker id="arr21" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M0 1 L9 5 L0 9 z" class="svg-arrow-head"/>
    </marker>
  </defs>
  <!-- Left: 3-way handshake -->
  <text x="180" y="22" text-anchor="middle" class="svg-title">三次握手（建立连接）</text>
  <rect x="30" y="34" width="84" height="28" rx="6" class="svg-box"/>
  <text x="72" y="52" text-anchor="middle" class="svg-mini">客户端</text>
  <rect x="246" y="34" width="84" height="28" rx="6" class="svg-box-accent"/>
  <text x="288" y="52" text-anchor="middle" class="svg-mini">服务器</text>
  <line x1="72" y1="64" x2="72" y2="180" class="svg-guide"/>
  <line x1="288" y1="64" x2="288" y2="180" class="svg-guide"/>
  <line x1="76" y1="88" x2="284" y2="104" class="svg-line" marker-end="url(#arr21)"/>
  <text x="180" y="88" text-anchor="middle" class="svg-mini">1. SYN（能听到吗？）</text>
  <line x1="284" y1="120" x2="76" y2="136" class="svg-line" marker-end="url(#arr21)"/>
  <text x="180" y="121" text-anchor="middle" class="svg-mini">2. SYN+ACK（能！你呢？）</text>
  <line x1="76" y1="154" x2="284" y2="170" class="svg-line" marker-end="url(#arr21)"/>
  <text x="180" y="155" text-anchor="middle" class="svg-mini">3. ACK（也能，开聊！）</text>

  <line x1="380" y1="16" x2="380" y2="186" class="svg-guide"/>

  <!-- Right: 4-way wave -->
  <text x="570" y="22" text-anchor="middle" class="svg-title">四次挥手（断开连接）</text>
  <rect x="420" y="34" width="84" height="28" rx="6" class="svg-box"/>
  <text x="462" y="52" text-anchor="middle" class="svg-mini">主动方</text>
  <rect x="636" y="34" width="84" height="28" rx="6" class="svg-box-accent"/>
  <text x="678" y="52" text-anchor="middle" class="svg-mini">被动方</text>
  <line x1="462" y1="64" x2="462" y2="186" class="svg-guide"/>
  <line x1="678" y1="64" x2="678" y2="186" class="svg-guide"/>
  <line x1="466" y1="80" x2="674" y2="92" class="svg-line" marker-end="url(#arr21)"/>
  <text x="570" y="80" text-anchor="middle" class="svg-mini">1. FIN（我说完了）</text>
  <line x1="674" y1="106" x2="466" y2="118" class="svg-line" marker-end="url(#arr21)"/>
  <text x="570" y="106" text-anchor="middle" class="svg-mini">2. ACK（收到，稍等）</text>
  <line x1="674" y1="134" x2="466" y2="146" class="svg-line" marker-end="url(#arr21)"/>
  <text x="570" y="134" text-anchor="middle" class="svg-mini">3. FIN（我也说完了）</text>
  <line x1="466" y1="162" x2="674" y2="174" class="svg-line" marker-end="url(#arr21)"/>
  <text x="570" y="162" text-anchor="middle" class="svg-mini">4. ACK（进入 TIME_WAIT）</text>
</svg>
</figure>""",
    35: """<figure class="diagram-card">
<figcaption>图解：Prometheus + Grafana + Alertmanager 监控告警闭环</figcaption>
<svg viewBox="0 0 760 170" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Prometheus监控告警闭环图">
  <defs>
    <marker id="arr35" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M0 1 L9 5 L0 9 z" class="svg-arrow-head"/>
    </marker>
  </defs>
  <rect x="16" y="20" width="160" height="54" rx="10" class="svg-box"/>
  <text x="96" y="44" text-anchor="middle" class="svg-title">node_exporter</text>
  <text x="96" y="62" text-anchor="middle" class="svg-mini">CPU / 内存 / 磁盘</text>

  <rect x="16" y="96" width="160" height="54" rx="10" class="svg-box"/>
  <text x="96" y="120" text-anchor="middle" class="svg-title">nginx-exporter</text>
  <text x="96" y="138" text-anchor="middle" class="svg-mini">QPS / 连接数 / 存活</text>

  <rect x="260" y="46" width="165" height="78" rx="12" class="svg-box-accent"/>
  <text x="342" y="79" text-anchor="middle" class="svg-title">Prometheus</text>
  <text x="342" y="101" text-anchor="middle" class="svg-mini">定时拉取 + 规则判断</text>

  <rect x="520" y="18" width="218" height="56" rx="10" class="svg-box"/>
  <text x="629" y="43" text-anchor="middle" class="svg-title">Grafana 大屏</text>
  <text x="629" y="62" text-anchor="middle" class="svg-mini">实时曲线图 / 历史趋势</text>

  <rect x="520" y="96" width="218" height="56" rx="10" class="svg-box"/>
  <text x="629" y="121" text-anchor="middle" class="svg-title">Alertmanager 告警</text>
  <text x="629" y="140" text-anchor="middle" class="svg-mini">飞书 / 钉钉 / 企微 / 邮件</text>

  <line x1="178" y1="47" x2="256" y2="75" class="svg-line" marker-end="url(#arr35)"/>
  <line x1="178" y1="123" x2="256" y2="96" class="svg-line" marker-end="url(#arr35)"/>
  <text x="218" y="48" text-anchor="middle" class="svg-mini">拉取</text>

  <line x1="427" y1="72" x2="516" y2="46" class="svg-line" marker-end="url(#arr35)"/>
  <text x="472" y="51" text-anchor="middle" class="svg-mini">查询</text>
  <line x1="427" y1="98" x2="516" y2="124" class="svg-line" marker-end="url(#arr35)"/>
  <text x="472" y="127" text-anchor="middle" class="svg-mini">触发告警</text>
</svg>
</figure>""",
    37: """<figure class="diagram-card">
<figcaption>图解：Keepalived 双机热备 + 四层/七层高可用分工</figcaption>
<svg viewBox="0 0 760 190" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Keepalived双机热备与L4L7架构图">
  <defs>
    <marker id="arr37" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M0 1 L9 5 L0 9 z" class="svg-arrow-head"/>
    </marker>
  </defs>
  <rect x="20" y="64" width="130" height="62" rx="10" class="svg-box"/>
  <text x="85" y="92" text-anchor="middle" class="svg-title">用户流量</text>
  <text x="85" y="112" text-anchor="middle" class="svg-mini">DNS → CDN / L4</text>

  <rect x="205" y="64" width="135" height="62" rx="10" class="svg-box-accent"/>
  <text x="272" y="90" text-anchor="middle" class="svg-title">虚拟 IP (VIP)</text>
  <text x="272" y="111" text-anchor="middle" class="svg-mini">192.168.1.100</text>

  <rect x="405" y="18" width="155" height="64" rx="10" class="svg-box"/>
  <text x="482" y="45" text-anchor="middle" class="svg-title">Master 主节点</text>
  <text x="482" y="66" text-anchor="middle" class="svg-mini">Nginx(L7)+Keepalived</text>

  <rect x="405" y="108" width="155" height="64" rx="10" class="svg-box"/>
  <text x="482" y="135" text-anchor="middle" class="svg-title">Backup 备节点</text>
  <text x="482" y="156" text-anchor="middle" class="svg-mini">心跳断→接管 VIP</text>

  <rect x="615" y="42" width="128" height="106" rx="10" class="svg-box"/>
  <text x="679" y="76" text-anchor="middle" class="svg-title">后端集群</text>
  <text x="679" y="98" text-anchor="middle" class="svg-mini">App 1 / App 2</text>
  <text x="679" y="118" text-anchor="middle" class="svg-mini">MySQL / Redis</text>

  <line x1="152" y1="95" x2="201" y2="95" class="svg-line" marker-end="url(#arr37)"/>
  <line x1="342" y1="84" x2="401" y2="54" class="svg-line" marker-end="url(#arr37)"/>
  <line x1="342" y1="106" x2="401" y2="136" class="svg-line-dash" marker-end="url(#arr37)"/>
  <text x="370" y="140" text-anchor="middle" class="svg-mini">飘移</text>
  <line x1="482" y1="84" x2="482" y2="106" class="svg-line-dash"/>
  <text x="518" y="99" text-anchor="middle" class="svg-mini">VRRP心跳</text>
  <line x1="562" y1="54" x2="611" y2="78" class="svg-line" marker-end="url(#arr37)"/>
  <line x1="562" y1="138" x2="611" y2="114" class="svg-line-dash" marker-end="url(#arr37)"/>
</svg>
</figure>""",
}


def inline_md(text: str) -> str:
    text = html.escape(text, quote=False)
    code_tokens = []

    def save_code(m):
        idx = len(code_tokens)
        code_tokens.append(f"<code>{m.group(1)}</code>")
        return f"\x00CODE{idx}\x00"

    text = re.sub(r"`([^`]+)`", save_code, text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', text)
    text = text.replace("<code>【求职必学】</code>", '<span class="badge badge-must">求职必学</span>')
    text = text.replace("<code>【高薪加分】</code>", '<span class="badge badge-bonus">高薪加分</span>')
    text = text.replace("【求职必学】", '<span class="badge badge-must">求职必学</span>')
    text = text.replace("【高薪加分】", '<span class="badge badge-bonus">高薪加分</span>')
    for idx, tok in enumerate(code_tokens):
        text = text.replace(f"\x00CODE{idx}\x00", tok)
    return text


def render_blocks(lines, track_toc=False, toc_stages=None, state=None):
    out = []
    if state is None:
        state = {"current_stage": None, "in_lesson": False, "stage_count": 0}
    i = 0

    def close_lesson():
        if track_toc and state["in_lesson"]:
            out.append("</article>")
            state["in_lesson"] = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Collapsible <details> block
        if stripped == "<details>":
            i += 1
            summary = "💡 点我看参考答案"
            inner_lines = []
            while i < len(lines) and lines[i].strip() != "</details>":
                s = lines[i].strip()
                sm = re.match(r"^<summary>(.*)</summary>$", s)
                if sm:
                    summary = sm.group(1).strip()
                else:
                    inner_lines.append(lines[i])
                i += 1
            if i < len(lines) and lines[i].strip() == "</details>":
                i += 1
            inner_html = render_blocks(inner_lines, track_toc=False)
            out.append(
                f'<details class="answer-box">'
                f'<summary>{inline_md(summary)}</summary>'
                f'<div class="answer-body">{inner_html}</div>'
                f'</details>'
            )
            continue

        # Fenced code block
        if stripped.startswith("```"):
            lang = stripped[3:].strip() or "text"
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            escaped_code = html.escape("\n".join(code_lines))
            out.append(
                f'<div class="code-wrap">'
                f'<div class="code-bar"><span class="code-lang">{html.escape(lang)}</span>'
                f'<button class="copy-btn" type="button" onclick="copyCode(this)">复制</button></div>'
                f'<pre><code class="lang-{html.escape(lang)}">{escaped_code}</code></pre>'
                f'</div>'
            )
            continue

        # Horizontal rule
        if re.match(r"^-{3,}$", stripped):
            close_lesson()
            out.append("<hr />")
            i += 1
            continue

        # Headings
        hm = re.match(r"^(#{1,4})\s+(.*)$", line)
        if hm:
            level = len(hm.group(1))
            raw_title = hm.group(2).strip()
            if level == 1 and track_toc:
                close_lesson()
                if raw_title.startswith("阶段") or raw_title.startswith("附录"):
                    state["stage_count"] += 1
                    sid = f"stage-{state['stage_count']}"
                    state["current_stage"] = {"id": sid, "title": raw_title, "lessons": []}
                    toc_stages.append(state["current_stage"])
                    out.append(f'<section class="stage-banner" id="{sid}"><h1>{inline_md(raw_title)}</h1></section>')
                else:
                    out.append(f'<header class="hero"><h1>{inline_md(raw_title)}</h1></header>')
            elif level == 2 and track_toc:
                lm = re.match(r"^第\s*(\d+)\s*课[：:]\s*(.+)$", raw_title)
                if lm:
                    close_lesson()
                    num = int(lm.group(1))
                    lid = f"lesson-{num}"
                    tag = "bonus" if "高薪加分" in raw_title else "must"
                    clean_title = raw_title.replace("【求职必学】", "").replace("【高薪加分】", "").strip()
                    if state["current_stage"] is None:
                        state["stage_count"] += 1
                        state["current_stage"] = {"id": f"stage-{state['stage_count']}", "title": "课程", "lessons": []}
                        toc_stages.append(state["current_stage"])
                    state["current_stage"]["lessons"].append({
                        "id": lid,
                        "num": num,
                        "title": clean_title,
                        "tag": tag,
                    })
                    state["in_lesson"] = True
                    badge = (
                        '<span class="badge badge-bonus">高薪加分</span>'
                        if tag == "bonus"
                        else '<span class="badge badge-must">求职必学</span>'
                    )
                    out.append(
                        f'<article class="lesson-card" id="{lid}" data-lesson="{num}" data-tag="{tag}">'
                        f'<div class="lesson-head">'
                        f'<label class="check-wrap" title="标记为已学完">'
                        f'<input type="checkbox" class="lesson-check" data-lesson="{num}" />'
                        f'<span class="checkmark"></span>'
                        f'</label>'
                        f'<h2>{inline_md(clean_title)} {badge}</h2>'
                        f'</div>'
                    )
                    if num in LESSON_DIAGRAMS:
                        out.append(LESSON_DIAGRAMS[num])
                else:
                    out.append(f'<h2 class="sub-h2">{inline_md(raw_title)}</h2>')
            elif level == 3:
                out.append(f"<h3>{inline_md(raw_title)}</h3>")
            else:
                out.append(f"<h4>{inline_md(raw_title)}</h4>")
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            bq_html = "<br />".join(inline_md(x) for x in bq_lines if x != "")
            out.append(f"<blockquote>{bq_html}</blockquote>")
            continue

        # Table (respects | inside backticks)
        if "|" in line and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:|-]+\|[\s:|-]+\|?\s*$", lines[i + 1]):
            def split_row(r):
                r = r.strip()
                if r.startswith("|"):
                    r = r[1:]
                if r.endswith("|"):
                    r = r[:-1]
                cells, cur, in_code = [], [], False
                for ch in r:
                    if ch == "`":
                        in_code = not in_code
                        cur.append(ch)
                    elif ch == "|" and not in_code:
                        cells.append("".join(cur).strip())
                        cur = []
                    else:
                        cur.append(ch)
                cells.append("".join(cur).strip())
                return cells

            headers = split_row(line)
            i += 2
            rows = []
            while i < len(lines) and "|" in lines[i] and lines[i].strip() != "":
                rows.append(split_row(lines[i]))
                i += 1
            thtml = ['<div class="table-wrap"><table><thead><tr>']
            for hcell in headers:
                thtml.append(f"<th>{inline_md(hcell.replace(r'\|', '|'))}</th>")
            thtml.append("</tr></thead><tbody>")
            for row in rows:
                thtml.append("<tr>")
                for c in row:
                    thtml.append(f"<td>{inline_md(c.replace(r'\|', '|'))}</td>")
                thtml.append("</tr>")
            thtml.append("</tbody></table></div>")
            out.append("".join(thtml))
            continue

        # Unordered list
        if re.match(r"^\s*[-*]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
                item_text = re.sub(r"^\s*[-*]\s+", "", lines[i])
                items.append(inline_md(item_text))
                i += 1
                while i < len(lines) and re.match(r"^\s{2,}[^-*\s]", lines[i]) and not lines[i].strip().startswith(("```", "<details>")):
                    items[-1] += " " + inline_md(lines[i].strip())
                    i += 1
            out.append("<ul>" + "".join(f"<li>{it}</li>" for it in items) + "</ul>")
            continue

        # Ordered list
        if re.match(r"^\s*\d+\.\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                item_text = re.sub(r"^\s*\d+\.\s+", "", lines[i])
                items.append(inline_md(item_text))
                i += 1
            out.append("<ol>" + "".join(f"<li>{it}</li>" for it in items) + "</ol>")
            continue

        if stripped == "":
            i += 1
            continue

        para = [line.strip()]
        i += 1
        while (
            i < len(lines)
            and lines[i].strip() != ""
            and not lines[i].strip().startswith(("#", "```", ">", "---", "<details>", "</details>"))
            and not re.match(r"^\s*[-*]\s+", lines[i])
            and not re.match(r"^\s*\d+\.\s+", lines[i])
            and "|" not in lines[i]
        ):
            para.append(lines[i].strip())
            i += 1
        out.append("<p>" + "<br />".join(inline_md(p) for p in para) + "</p>")

    close_lesson()
    return "\n".join(out)


def render_md_to_html(md_text: str):
    toc_stages = []
    body_html = render_blocks(md_text.splitlines(), track_toc=True, toc_stages=toc_stages)
    return body_html, toc_stages


def build_sidebar_html(toc_stages):
    parts = []
    for st in toc_stages:
        short_title = st["title"].split("（")[0].strip()
        parts.append('<div class="toc-group">')
        parts.append(f'<a class="toc-stage" href="#{st["id"]}">{html.escape(short_title)}</a>')
        for les in st["lessons"]:
            tag_cls = "bonus" if les["tag"] == "bonus" else "must"
            dot = "★" if les["tag"] == "bonus" else "•"
            toc_title = les["title"].replace("`", "")
            parts.append(
                f'<a class="toc-link" href="#{les["id"]}" data-lesson="{les["num"]}" data-tag="{les["tag"]}">'
                f'<span class="toc-status" data-status="{les["num"]}">○</span>'
                f'<span class="toc-text">{html.escape(toc_title)}</span>'
                f'<span class="toc-dot {tag_cls}">{dot}</span>'
                f'</a>'
            )
        parts.append("</div>")
    return "\n".join(parts)


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Nginx + Linux 运维从零基础到求职完整教程（48 课精修版）</title>
<style>
  :root {
    --bg: #f6f8fb;
    --surface: #ffffff;
    --surface-2: #f1f5f9;
    --text: #0f172a;
    --muted: #475569;
    --border: #e2e8f0;
    --accent: #0f766e;
    --accent-soft: #ccfbf1;
    --accent-text: #115e59;
    --bonus: #b45309;
    --bonus-soft: #fef3c7;
    --code-bg: #0f172a;
    --code-text: #e2e8f0;
    --code-bar: #1e293b;
    --quote-bg: #f0fdfa;
    --quote-border: #0d9488;
    --shadow: 0 1px 3px rgba(15, 23, 42, 0.06), 0 8px 24px rgba(15, 23, 42, 0.04);
    --sidebar-w: 312px;
  }
  [data-theme="dark"] {
    --bg: #0b1120;
    --surface: #111827;
    --surface-2: #1f2937;
    --text: #f1f5f9;
    --muted: #94a3b8;
    --border: #1e293b;
    --accent: #2dd4bf;
    --accent-soft: #134e4a;
    --accent-text: #99f6e4;
    --bonus: #fbbf24;
    --bonus-soft: #451a03;
    --code-bg: #020617;
    --code-text: #e2e8f0;
    --code-bar: #0f172a;
    --quote-bg: #042f2e;
    --quote-border: #14b8a6;
    --shadow: 0 2px 12px rgba(0, 0, 0, 0.35);
  }
  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.75;
    font-size: 16px;
  }
  .topbar {
    position: fixed;
    top: 0; left: 0; right: 0;
    height: 58px;
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 0 16px;
    z-index: 40;
  }
  .menu-btn, .theme-btn {
    border: 1px solid var(--border);
    background: var(--surface-2);
    color: var(--text);
    border-radius: 8px;
    padding: 6px 10px;
    cursor: pointer;
    font-size: 14px;
    white-space: nowrap;
  }
  .menu-btn { display: none; }
  .brand {
    font-weight: 700;
    font-size: 15px;
    color: var(--text);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .progress-wrap {
    margin-left: auto;
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 140px;
  }
  .progress-bar {
    width: 120px;
    height: 8px;
    background: var(--surface-2);
    border-radius: 999px;
    overflow: hidden;
    border: 1px solid var(--border);
  }
  .progress-fill {
    height: 100%;
    width: 0%;
    background: var(--accent);
    transition: width 0.25s ease;
  }
  .progress-text {
    font-size: 13px;
    font-weight: 600;
    color: var(--muted);
    white-space: nowrap;
  }
  .sidebar {
    position: fixed;
    top: 58px; left: 0; bottom: 0;
    width: var(--sidebar-w);
    background: var(--surface);
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    z-index: 30;
    transition: transform 0.22s ease;
  }
  .sidebar-controls {
    padding: 12px;
    border-bottom: 1px solid var(--border);
  }
  .search-input {
    width: 100%;
    padding: 8px 11px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--bg);
    color: var(--text);
    font-size: 14px;
    outline: none;
  }
  .search-input:focus { border-color: var(--accent); }
  .filter-row, .util-row {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 8px;
  }
  .filter-btn, .util-btn {
    border: 1px solid var(--border);
    background: var(--bg);
    color: var(--muted);
    font-size: 12px;
    padding: 3px 8px;
    border-radius: 999px;
    cursor: pointer;
  }
  .util-btn { border-radius: 6px; }
  .util-btn:hover { background: var(--surface-2); color: var(--text); }
  .filter-btn.active {
    background: var(--accent);
    color: #ffffff;
    border-color: var(--accent);
  }
  [data-theme="dark"] .filter-btn.active { color: #042f2e; font-weight: 700; }
  .toc-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 10px 8px 28px;
  }
  .toc-group { margin-bottom: 10px; }
  .toc-stage {
    display: block;
    font-size: 12px;
    font-weight: 700;
    color: var(--muted);
    text-decoration: none;
    padding: 6px 10px 4px;
  }
  .toc-link {
    display: flex;
    align-items: center;
    gap: 7px;
    padding: 5px 10px;
    border-radius: 7px;
    text-decoration: none;
    color: var(--text);
    font-size: 13px;
    line-height: 1.4;
  }
  .toc-link:hover { background: var(--surface-2); }
  .toc-link.done .toc-status { color: var(--accent); font-weight: 700; }
  .toc-link.done .toc-text { color: var(--muted); text-decoration: line-through; }
  .toc-status { flex-shrink: 0; font-size: 12px; color: var(--muted); width: 14px; text-align: center; }
  .toc-text { flex: 1; }
  .toc-dot { font-size: 11px; flex-shrink: 0; }
  .toc-dot.must { color: var(--accent); }
  .toc-dot.bonus { color: var(--bonus); }
  .main {
    margin-left: var(--sidebar-w);
    margin-top: 58px;
    padding: 28px 28px 80px;
  }
  .container { max-width: 900px; margin: 0 auto; }
  .hero {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 28px 30px;
    box-shadow: var(--shadow);
    margin-bottom: 20px;
  }
  .hero h1 { margin: 0; font-size: 27px; line-height: 1.35; color: var(--accent-text); }
  .sub-h2 {
    margin: 26px 0 12px;
    font-size: 20px;
    border-left: 4px solid var(--accent);
    padding-left: 10px;
  }
  .stage-banner {
    margin: 34px 0 16px;
    padding: 18px 24px;
    border-radius: 14px;
    background: linear-gradient(135deg, var(--accent-soft), var(--surface));
    border: 1px solid var(--border);
    scroll-margin-top: 74px;
  }
  .stage-banner h1 { margin: 0; font-size: 22px; color: var(--accent-text); }
  .lesson-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 22px 26px;
    margin-bottom: 18px;
    box-shadow: var(--shadow);
    scroll-margin-top: 74px;
  }
  .lesson-card.is-done { border-color: var(--accent); }
  .lesson-head {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    padding-bottom: 12px;
    margin-bottom: 14px;
    border-bottom: 1px solid var(--border);
  }
  .lesson-head h2 { margin: 0; font-size: 20px; line-height: 1.4; flex: 1; }
  .check-wrap {
    position: relative;
    display: inline-flex;
    align-items: center;
    cursor: pointer;
    margin-top: 3px;
    flex-shrink: 0;
  }
  .check-wrap input { position: absolute; opacity: 0; width: 0; height: 0; }
  .checkmark {
    width: 22px; height: 22px;
    border: 2px solid var(--muted);
    border-radius: 6px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    transition: all 0.15s ease;
    background: var(--bg);
  }
  .check-wrap input:checked + .checkmark { background: var(--accent); border-color: var(--accent); }
  .check-wrap input:checked + .checkmark::after { content: "✓"; color: #fff; font-size: 14px; font-weight: 800; }
  [data-theme="dark"] .check-wrap input:checked + .checkmark::after { color: #042f2e; }
  .badge {
    display: inline-block;
    font-size: 12px;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 999px;
    vertical-align: middle;
    margin-left: 4px;
  }
  .badge-must { background: var(--accent-soft); color: var(--accent-text); }
  .badge-bonus { background: var(--bonus-soft); color: var(--bonus); }
  /* Inline SVG Diagrams */
  .diagram-card {
    margin: 14px 0 18px;
    padding: 12px 14px 10px;
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: 12px;
  }
  .diagram-card figcaption {
    font-size: 13px;
    font-weight: 600;
    color: var(--muted);
    margin-bottom: 8px;
    text-align: center;
  }
  .diagram-card svg { width: 100%; height: auto; display: block; }
  .svg-box { fill: var(--surface); stroke: var(--border); stroke-width: 1.8; }
  .svg-box-accent { fill: var(--accent-soft); stroke: var(--accent); stroke-width: 2; }
  .svg-title { fill: var(--text); font-size: 14px; font-weight: 700; }
  .svg-sub { fill: var(--muted); font-size: 12px; }
  .svg-mini { fill: var(--muted); font-size: 11.5px; }
  .svg-line { stroke: var(--accent); stroke-width: 2; fill: none; }
  .svg-line-dash { stroke: var(--muted); stroke-width: 1.7; stroke-dasharray: 5 4; fill: none; }
  .svg-guide { stroke: var(--border); stroke-width: 1.4; stroke-dasharray: 4 4; }
  .svg-arrow-head { fill: var(--accent); }
  /* Collapsible answer boxes */
  details.answer-box {
    margin: 12px 0 4px;
    border: 1px solid var(--border);
    border-radius: 10px;
    background: var(--bg);
    overflow: hidden;
  }
  details.answer-box summary {
    padding: 9px 14px;
    cursor: pointer;
    font-weight: 600;
    font-size: 14.5px;
    color: var(--accent-text);
    background: var(--surface-2);
    list-style: none;
    user-select: none;
  }
  details.answer-box summary::-webkit-details-marker { display: none; }
  details.answer-box summary::before { content: "▸ "; display: inline-block; transition: transform 0.15s ease; }
  details.answer-box[open] summary::before { transform: rotate(90deg); }
  .answer-body { padding: 10px 16px 12px; font-size: 14.8px; }
  h3 { font-size: 16.5px; margin: 18px 0 8px; color: var(--text); }
  p { margin: 8px 0; }
  ul, ol { margin: 8px 0 12px; padding-left: 22px; }
  li { margin: 4px 0; }
  blockquote {
    margin: 12px 0;
    padding: 11px 16px;
    background: var(--quote-bg);
    border-left: 4px solid var(--quote-border);
    border-radius: 0 10px 10px 0;
    color: var(--text);
    font-size: 15px;
  }
  code {
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
    background: var(--surface-2);
    padding: 1px 6px;
    border-radius: 5px;
    font-size: 0.9em;
  }
  .code-wrap { margin: 12px 0 16px; border-radius: 10px; overflow: hidden; border: 1px solid var(--border); }
  .code-bar {
    background: var(--code-bar);
    color: #94a3b8;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 5px 12px;
    font-size: 12px;
  }
  .copy-btn {
    border: 1px solid #334155;
    background: #1e293b;
    color: #e2e8f0;
    border-radius: 6px;
    padding: 2px 9px;
    font-size: 12px;
    cursor: pointer;
  }
  .copy-btn:hover { background: #334155; }
  pre {
    margin: 0;
    padding: 14px 16px;
    background: var(--code-bg);
    color: var(--code-text);
    overflow-x: auto;
    line-height: 1.55;
    font-size: 13.5px;
  }
  pre code { background: transparent; padding: 0; border-radius: 0; font-size: inherit; color: inherit; }
  .table-wrap { overflow-x: auto; margin: 12px 0 16px; }
  table { width: 100%; border-collapse: collapse; font-size: 14.5px; background: var(--surface); }
  th, td { border: 1px solid var(--border); padding: 9px 12px; text-align: left; vertical-align: top; }
  th { background: var(--surface-2); font-weight: 700; }
  hr { border: 0; border-top: 1px solid var(--border); margin: 28px 0; }
  .hidden { display: none !important; }
  .empty-tip { text-align: center; padding: 40px 20px; color: var(--muted); display: none; }
  .fab-top {
    position: fixed;
    right: 20px; bottom: 20px;
    width: 42px; height: 42px;
    border-radius: 50%;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    box-shadow: var(--shadow);
    cursor: pointer;
    font-size: 18px;
    z-index: 25;
  }
  .overlay { display: none; position: fixed; inset: 58px 0 0 0; background: rgba(15, 23, 42, 0.45); z-index: 28; }
  @media (max-width: 960px) {
    .menu-btn { display: inline-block; }
    .sidebar { transform: translateX(-100%); box-shadow: var(--shadow); }
    .sidebar.open { transform: translateX(0); }
    .overlay.open { display: block; }
    .main { margin-left: 0; padding: 18px 14px 72px; }
    .lesson-card { padding: 18px 16px; }
    .progress-bar { width: 70px; }
    .brand { font-size: 14px; }
  }
  @media print {
    .topbar, .sidebar, .fab-top, .copy-btn, .check-wrap { display: none !important; }
    .main { margin: 0 !important; padding: 0 !important; }
    .lesson-card { break-inside: avoid-page; box-shadow: none; border-color: #cbd5e1; }
    details.answer-box { break-inside: avoid; }
    pre { white-space: pre-wrap; word-break: break-word; }
  }
</style>
</head>
<body>
<header class="topbar">
  <button class="menu-btn" type="button" onclick="toggleSidebar()">☰ 目录</button>
  <div class="brand">Nginx + 运维零基础到求职（48 课精修版）</div>
  <div class="progress-wrap">
    <div class="progress-bar"><div class="progress-fill" id="progressFill"></div></div>
    <span class="progress-text" id="progressText">0 / 48</span>
  </div>
  <button class="theme-btn" type="button" id="themeBtn" onclick="toggleTheme()">🌙 深色</button>
</header>

<div class="overlay" id="overlay" onclick="toggleSidebar(false)"></div>

<aside class="sidebar" id="sidebar">
  <div class="sidebar-controls">
    <input type="search" class="search-input" id="searchInput" placeholder="搜索课程、命令、报错（如 502 / map / OOM）" />
    <div class="filter-row">
      <button class="filter-btn active" data-filter="all" type="button">全部</button>
      <button class="filter-btn" data-filter="must" type="button">求职必学</button>
      <button class="filter-btn" data-filter="bonus" type="button">高薪加分</button>
      <button class="filter-btn" data-filter="todo" type="button">未完成</button>
      <button class="filter-btn" data-filter="done" type="button">已完成</button>
    </div>
    <div class="util-row">
      <button class="util-btn" type="button" onclick="toggleAllAnswers(true)">展开答案</button>
      <button class="util-btn" type="button" onclick="toggleAllAnswers(false)">收起答案</button>
      <button class="util-btn" type="button" onclick="exportProgress()">导出进度</button>
      <button class="util-btn" type="button" onclick="triggerImport()">导入</button>
      <button class="util-btn" type="button" onclick="resetProgress()">重置</button>
      <input type="file" id="importFile" accept=".json" style="display:none" />
    </div>
  </div>
  <nav class="toc-scroll" id="tocNav">
    __SIDEBAR_HTML__
  </nav>
</aside>

<main class="main">
  <div class="container">
    __BODY_HTML__
    <div class="empty-tip" id="emptyTip">没有找到匹配的课程，换个关键词或筛选条件试试。</div>
  </div>
</main>

<button class="fab-top" type="button" title="回到顶部" onclick="window.scrollTo({top:0,behavior:'smooth'})">↑</button>

<script>
(function () {
  const TOTAL = __TOTAL_LESSONS__;
  const STORAGE_DONE = 'nginx_course_done_v1';
  const STORAGE_THEME = 'nginx_course_theme_v1';
  let doneSet = new Set();
  let activeFilter = 'all';

  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_DONE) || '[]');
    if (Array.isArray(saved)) doneSet = new Set(saved.map(Number).filter(n => n >= 1 && n <= TOTAL));
  } catch (e) {}

  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    document.getElementById('themeBtn').textContent = theme === 'dark' ? '☀️ 浅色' : '🌙 深色';
  }
  const initTheme = localStorage.getItem(STORAGE_THEME) || (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  applyTheme(initTheme);

  window.toggleTheme = function () {
    const cur = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    localStorage.setItem(STORAGE_THEME, cur);
    applyTheme(cur);
  };

  window.toggleSidebar = function (force) {
    const sb = document.getElementById('sidebar');
    const ov = document.getElementById('overlay');
    const open = typeof force === 'boolean' ? force : !sb.classList.contains('open');
    sb.classList.toggle('open', open);
    ov.classList.toggle('open', open);
  };

  window.toggleAllAnswers = function (open) {
    document.querySelectorAll('details.answer-box').forEach((d) => { d.open = open; });
  };

  window.exportProgress = function () {
    const payload = { version: 1, exportedAt: new Date().toISOString(), done: Array.from(doneSet).sort((a, b) => a - b) };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'nginx_learning_progress.json';
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 500);
  };

  window.triggerImport = function () {
    document.getElementById('importFile').click();
  };

  document.getElementById('importFile').addEventListener('change', (ev) => {
    const file = ev.target.files && ev.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const obj = JSON.parse(String(reader.result));
        if (Array.isArray(obj.done)) {
          doneSet = new Set(obj.done.map(Number).filter(n => n >= 1 && n <= TOTAL));
          syncProgress();
          alert('学习进度已导入！');
        } else {
          alert('文件格式不正确。');
        }
      } catch (e) {
        alert('解析 JSON 失败。');
      }
      ev.target.value = '';
    };
    reader.readAsText(file);
  });

  window.resetProgress = function () {
    if (!confirm('确定清空全部学习打卡进度吗？建议先点「导出进度」备份。')) return;
    doneSet.clear();
    syncProgress();
  };

  window.copyCode = function (btn) {
    const code = btn.closest('.code-wrap').querySelector('pre code').innerText;
    const ok = () => {
      const old = btn.textContent;
      btn.textContent = '已复制 ✓';
      setTimeout(() => (btn.textContent = old), 1400);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(code).then(ok).catch(() => fallbackCopy(code, ok));
    } else {
      fallbackCopy(code, ok);
    }
  };

  function fallbackCopy(text, cb) {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); cb(); } catch (e) {}
    document.body.removeChild(ta);
  }

  function syncProgress() {
    const count = doneSet.size;
    const pct = TOTAL ? Math.round((count / TOTAL) * 100) : 0;
    document.getElementById('progressFill').style.width = pct + '%';
    document.getElementById('progressText').textContent = `${count} / ${TOTAL} (${pct}%)`;
    document.querySelectorAll('.lesson-check').forEach((cb) => {
      const n = Number(cb.dataset.lesson);
      const isDone = doneSet.has(n);
      cb.checked = isDone;
      cb.closest('.lesson-card').classList.toggle('is-done', isDone);
    });
    document.querySelectorAll('.toc-link').forEach((link) => {
      const n = Number(link.dataset.lesson);
      const isDone = doneSet.has(n);
      link.classList.toggle('done', isDone);
      const st = link.querySelector('.toc-status');
      if (st) st.textContent = isDone ? '✓' : '○';
    });
    localStorage.setItem(STORAGE_DONE, JSON.stringify(Array.from(doneSet)));
    applyFilters();
  }

  function applyFilters() {
    const q = (document.getElementById('searchInput').value || '').trim().toLowerCase();
    let visibleCount = 0;

    document.querySelectorAll('.lesson-card').forEach((card) => {
      const n = Number(card.dataset.lesson);
      const tag = card.dataset.tag;
      const isDone = doneSet.has(n);
      const matchFilter =
        activeFilter === 'all' ||
        (activeFilter === 'must' && tag === 'must') ||
        (activeFilter === 'bonus' && tag === 'bonus') ||
        (activeFilter === 'done' && isDone) ||
        (activeFilter === 'todo' && !isDone);
      const matchQuery = !q || card.innerText.toLowerCase().includes(q);
      const show = matchFilter && matchQuery;
      card.classList.toggle('hidden', !show);
      if (show) visibleCount++;

      const link = document.querySelector(`.toc-link[data-lesson="${n}"]`);
      if (link) link.classList.toggle('hidden', !show);
    });

    document.querySelectorAll('.toc-group').forEach((g) => {
      const links = g.querySelectorAll('.toc-link');
      if (links.length === 0) return;
      const anyVisible = Array.from(links).some((l) => !l.classList.contains('hidden'));
      g.classList.toggle('hidden', !anyVisible);
    });

    document.getElementById('emptyTip').style.display = visibleCount === 0 ? 'block' : 'none';
  }

  document.querySelectorAll('.lesson-check').forEach((cb) => {
    cb.addEventListener('change', () => {
      const n = Number(cb.dataset.lesson);
      if (cb.checked) doneSet.add(n);
      else doneSet.delete(n);
      syncProgress();
    });
  });

  document.getElementById('searchInput').addEventListener('input', applyFilters);

  document.querySelectorAll('.filter-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.filter-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      activeFilter = btn.dataset.filter;
      applyFilters();
    });
  });

  document.querySelectorAll('.toc-link, .toc-stage').forEach((a) => {
    a.addEventListener('click', () => {
      if (window.innerWidth <= 960) toggleSidebar(false);
    });
  });

  syncProgress();
})();
</script>
</body>
</html>
"""


def main():
    stage_files = [f"stage{i}.md" for i in range(1, 9)]
    parts = [INTRO_MD.strip()]
    for fname in stage_files:
        path = os.path.join(CHAPTERS_DIR, fname)
        with open(path, "r", encoding="utf-8") as f:
            parts.append(f.read().strip())
    parts.append(APPENDIX_MD.strip())

    full_md = "\n\n---\n\n".join(parts) + "\n"
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write(full_md)

    body_html, toc_stages = render_md_to_html(full_md)
    total_lessons = sum(len(s["lessons"]) for s in toc_stages)
    lesson_nums = sorted(l["num"] for s in toc_stages for l in s["lessons"])
    sidebar_html = build_sidebar_html(toc_stages)

    page_html = (
        HTML_TEMPLATE.replace("__SIDEBAR_HTML__", sidebar_html)
        .replace("__BODY_HTML__", body_html)
        .replace("__TOTAL_LESSONS__", str(total_lessons))
    )
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(page_html)

    print(json.dumps({
        "md_path": OUT_MD,
        "md_bytes": os.path.getsize(OUT_MD),
        "html_path": OUT_HTML,
        "html_bytes": os.path.getsize(OUT_HTML),
        "stages": len(toc_stages),
        "total_lessons": total_lessons,
        "lesson_numbers_contiguous": lesson_nums == list(range(1, 49)),
        "missing_lessons": sorted(set(range(1, 49)) - set(lesson_nums)),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
