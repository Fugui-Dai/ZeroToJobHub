# Nginx + Linux 运维从零基础到求职完整教程（48 课全本·精修版）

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

---

# 阶段一：看懂互联网（完全零基础扫盲｜第 1~4 课）

> 这一阶段完全不需要敲命令、不需要装软件。先用生活比喻把“敲下网址后，背后到底发生了什么”彻底弄明白，后面学 Linux 和 Nginx 才会一路顺畅。

## 第 1 课：上网到底发生了什么？ 【求职必学】

**本课目标**：搞懂你在手机或电脑上打开一个网页时，背后到底发生了哪几步。

### 一、餐厅类比
去餐厅吃饭只有 4 步：你坐下点面 → 服务员记下需求喊后厨 → 后厨煮好端出来 → 你看到面并开吃。上网的过程和它一模一样：

| 餐厅角色 / 动作 | 互联网正式名词 | 大白话解释 |
| :--- | :--- | :--- |
| 去吃饭的你 | **客户端（Client）** | 浏览器（Chrome/Edge/Safari）、手机 App、微信小程序，凡是“主动发起需求”的软件都是客户端。 |
| 远方的餐厅 | **服务器（Server）** | 本质上是一台 24 小时不关机、放在机房里的电脑，里面存着网页文件和网站程序。 |
| 点菜 | **请求（Request）** | 浏览器顺着网线/Wi-Fi 发给服务器的一句话，比如“把首页给我”或“我要登录”。 |
| 端菜 | **响应（Response）** | 服务器收到请求后，按要求打包发回来的结果。 |
| 吃面 | **渲染（Rendering）** | 服务器发回的其实是代码图纸（HTML/CSS/JS），浏览器把它们“画”成你看到的漂亮页面。 |

```text
你的浏览器（客户端）
   │   1. 发去请求 Request：“请把首页给我”
   ▼
远方服务器（门口站着 Nginx 前台）
   │   2. 准备文件并打包
   ▼
你的浏览器（客户端）
   3. 收到响应 Response（代码图纸 + 图片）→ 渲染成网页
```

### 二、关键常识
- 网页不是“一直住在你电脑里”的，而是每次打开时，服务器现发给你的一堆文件。断网刷新变白屏，就是请求发不到服务器了。
- 一个网页首页往往包含几十甚至上百个小资源（文字骨架、样式、图标、图片、数据），浏览器会发很多次请求把它们拼起来。
- **Nginx 的位置**：站在服务器大门口的“超级前台领位员”，所有进门的请求都先经过它。

### 三、1 分钟零门槛体验
打开任意网页 → 按 `F12`（Mac 为 `Fn+F12` 或右键点「检查」）→ 切到 **Network（网络）** → 按 `F5` 刷新。看到的每一行，就是一次真实的请求和响应！

### 四、通关自测
1. **动手体验**：按上面步骤打开 `F12 → Network` 刷新任意网站，看一眼总请求数和里面有没有图片/`js`/`css`。
2. **理解题**：断网后网页提示“无法访问”，用餐厅比喻，是哪个环节断了？
3. **面试概念**：客户端和服务器最核心的区别是什么？

<details>
<summary>💡 点我看参考答案</summary>

- **动手要点**：通常一个现代网站首页会有 30~150+ 条请求；找到类型是 `document` 的第一条，那就是主网页 HTML。
- **第 2 题**：相当于“你和餐厅之间的道路断了”，点菜消息（Request）送不到餐厅，饭菜（Response）也端不回来。
- **第 3 题**：**谁主动发起需求**谁就是客户端（浏览器/App）；**谁 24 小时守着并响应需求**谁就是服务器。

</details>

---

## 第 2 课：网络世界的“地址簿”与“房间号” 【求职必学】

**本课目标**：彻底分清 IP、公网/内网、域名、DNS 和端口。

### 一、四个容易混的名词，一次分清

| 名词 | 例子 | 餐厅/快递类比 | 一句话记住 |
| :--- | :--- | :--- | :--- |
| **IP 地址** | `114.114.114.114` | 门牌号（北京市XX路88号） | 每台联网设备在网上的唯一数字编号（常见 IPv4 是四组 0~255 的数字）。 |
| **域名（Domain）** | `www.baidu.com` | 好记的招牌店名 | 人脑记不住一串数字，所以给 IP 起了好记的名字。 |
| **DNS 解析** | 把 `baidu.com` 查出 IP | 查电话黄页 / 通讯录 | 浏览器输入域名后，先问 DNS 服务器“这个店门牌号是多少？”，拿到 IP 再去敲门。 |
| **端口（Port）** | `80`、`443`、`3306` | 同一栋楼里的不同房间号 | 一台服务器可能同时跑网站、数据库、远程登录，靠端口区分谁听哪扇门（范围 `1~65535`）。 |

### 二、必须背下来的常见端口
- `22`：SSH 远程登录 Linux 服务器
- `80`：HTTP 网页默认端口（输入 `http://xxx.com` 时浏览器自动走它）
- `443`：HTTPS 加密网页默认端口
- `3306`：MySQL 数据库默认端口
- `6379`：Redis 缓存默认端口
- `8080` / `3000` / `8000`：开发程序（Java/Node/Python）常用的测试端口

### 三、常见 DNS 记录类型（配域名/HTTPS/CDN 必用！）

| 记录类型 | 干什么用 | 例子 |
| :--- | :--- | :--- |
| **`A` 记录** | 把域名指向一个 **IPv4 地址**（最常用） | `www.example.com` → `123.45.67.89` |
| **`AAAA` 记录** | 把域名指向一个 **IPv6 地址** | `www.example.com` → `2408:...` |
| **`CNAME` 记录** | 给域名起“别名”（指向**另一个域名**，接 **CDN / 云 SLB** 必用） | `img.example.com` → `xxx.cdn.aliyuncs.com` |
| **`MX` 记录** | 指定收企业邮箱邮件的服务器 | `example.com` → `mx.feishu.cn` |
| **`TXT` 记录** | 写一段验证文字（**SSL 域名验证**、防垃圾邮件 SPF 必用） | `_acme-challenge` → `一串验证码` |

### 四、公网 IP vs 内网 IP（局域网）
- **公网 IP**：全世界独一无二，别人顺着互联网能找到你。
- **内网 IP**（常见以 `192.168.`、`10.`、`172.16.~172.31.` 开头）：只在家里路由器或公司机房内部有效，外网的人不能直接连进来。
- **`127.0.0.1`（也叫 `localhost`）**：特殊暗号，永远代表**“我这台电脑自己”**。以后配置 Nginx 反向代理时天天会见到它！

### 五、通关自测
1. **动手体验**：在电脑终端运行 `ping -n 2 www.baidu.com`（Mac/Linux 用 `ping -c 2`），看看域名解析出来的 IP 是多少？
2. **理解题**：为什么我们在浏览器输 `https://www.baidu.com` 时不用在后面加 `:443`？
3. **理解题**：同一台服务器上，Nginx 占了 `80` 端口，还能再开一个程序占 `80` 端口吗？接 CDN 时通常把域名配成 `A` 记录还是 `CNAME` 记录？

<details>
<summary>💡 点我看参考答案</summary>

- **第 2 题**：浏览器约定 `http://` 默认自动连 `80` 端口，`https://` 默认自动连 `443` 端口，所以省略不写。
- **第 3 题**：**不能**，同一 IP+协议下端口不能重复监听（否则报 `Address already in use`）；接 CDN 通常用 **`CNAME`** 记录指向 CDN 厂商给的域名。

</details>

---

## 第 3 课：网页对话的规矩（HTTP 基础） 【求职必学】

**本课目标**：看懂浏览器和服务器“说的话”——请求方法、头信息、状态码和登录记忆。

### 一、HTTP 是什么？
HTTP（超文本传输协议）就是浏览器和服务器提前约定好的**“聊天格式”**。就像寄快递要填“寄件人、收件人、物品清单”，HTTP 报文也分成：**请求行 + 请求头 + 请求体**。

### 二、最常见的请求方法（动作）
- **GET**：向服务器“要东西”（打开网页、搜关键词、拉列表）。参数一般跟在网址 `?` 后面。
- **POST**：向服务器“交东西”（登录、提交表单、上传文件）。数据放在请求体里，更适合放大量或敏感内容。
- 其他了解即可：**PUT**（更新）、**DELETE**（删除）、**HEAD**（只看头不拿正文，常用来做健康检查）、**OPTIONS**（跨域预检请求）。

### 三、请求头与响应头（信封上的备注）
在 `F12 → Network` 点开任意一条请求，可以看到 **Headers**：
- `Host`：你想访问哪个域名（一台 Nginx 管多个网站时全靠它区分！）。
- `User-Agent`：你是 Chrome 还是手机微信还是爬虫脚本。
- `Referer`：你是从哪个页面点过来的（Nginx **防盗链**就靠它）。
- `Content-Type`：内容是什么格式（`text/html` 网页、`application/json` 接口数据、`image/png` 图片）。
- `Cache-Control` / `ETag`：告诉浏览器“这个文件能不能先存你那，下次别来问我了”。

### 四、面试必背 HTTP 状态码（服务器的回执编号）

| 大类 | 常见编号 | 大白话含义 | 常见原因 |
| :--- | :--- | :--- | :--- |
| **2xx 成功** | `200 OK` | 一切顺利 | 正常返回数据 |
| **3xx 跳转/缓存** | `301` | 永久搬家 | 旧域名永久跳新域名（利于 SEO，浏览器会记住） |
| | `302` | 临时改道 | 未登录先跳登录页 |
| | `304` | 没变化 | 浏览器本地缓存还能用，省流量 |
| **4xx 客户端问题** | `400` | 请求写错了 | 参数格式不对 |
| | `401` | 没登录 / 没带凭证 | 需要先登录 |
| | `403 Forbidden` | 知道你是谁，但不准进 | 文件权限不对、缺首页、Nginx 拒绝访问 |
| | `404 Not Found` | 没找到 | 路径写错、文件不存在、前端路由没配 `try_files` |
| | `413` | 上传东西太大 | 超过 Nginx `client_max_body_size` 限制 |
| | `429` | 你刷太快了 | 触发 Nginx 限流 |
| **5xx 服务端问题** | `500` | 后端程序崩了 | 代码报错 |
| | `502 Bad Gateway` | 前台联系不上后厨 | 后端没启动、端口写错、后端崩了 |
| | `504 Gateway Timeout` | 等后厨等超时了 | 后端查询太慢、Nginx 超时时间太短 |

> **Nginx 特有常见码**：`499 Client Closed Request` —— 后厨还没炒完，顾客等不及先关网页走人了。

### 五、网站怎么“记住你已经登录了”？
HTTP 本身是“金鱼记忆”（每次请求互不相识），所以发明了三种机制：
- **Cookie**：服务器塞给浏览器的一张小纸条，浏览器以后每次请求自动带上。
- **Session**：纸条上只写编号，真正的用户信息锁在服务器（或 Redis）的保险柜里，更安全。
- **Token（常见 JWT）**：服务器签发一张“加密防伪通行证”，客户端自己拿着（常放在 `Authorization` 请求头里），适合前后端分离和手机 App。

### 六、通关自测
1. **动手体验**：打开浏览器 `F12 → Network`，随便点一条状态码为 `200` 的请求，在 `Headers` 里找到 `Host`、`User-Agent`、`Content-Type`。
2. **面试题**：网站报 `404`、`502`、`504`、`499`，分别应该先怀疑哪里？
3. **面试题**：`301` 和 `302` 有什么区别？

<details>
<summary>💡 点我看参考答案</summary>

- **第 2 题**：`404` 查路径/文件/前端 `try_files`；`502` 查后端是否启动/端口/崩了；`504` 查后端太慢或代理读超时太短；`499` 是用户等不及后端先主动断开连接。
- **第 3 题**：`301` 是**永久跳转**（浏览器会强缓存，SEO 权重转移，适合换域名）；`302` 是**临时跳转**（浏览器不永久记死，适合未登录跳登录页、活动临时页）。

</details>

---

## 第 4 课：给对话上把防盗锁（HTTPS 加密入门） 【求职必学】

**本课目标**：用大白话理解 HTTPS 为什么安全、证书到底是什么。

### 一、HTTP 的致命问题：明文裸奔
用普通 `http://` 就像寄一张**明信片**，沿途的路由器、咖啡馆公共 Wi-Fi、运营商都能看到你写的账号密码，甚至偷偷把页面篡改成广告。

**HTTPS = HTTP + TLS/SSL 加密层**，相当于把明信片装进了**防盗密码箱**，同时保证：
1. **机密性**：中途偷看也只是一堆乱码。
2. **完整性**：数据如果被半路篡改，接收方立刻发现。
3. **身份验证**：确认你连上的真是“银行官网”，不是骗子搭的假网站。

### 二、对称加密 vs 非对称加密（大白话版）
- **对称加密**：用**同一把钥匙**锁箱子和开箱子。速度极快，但难点是“怎么安全地把钥匙先寄给对方？”。
- **非对称加密**：一对钥匙——**公钥**（公开送人，用来锁箱子）和**私钥**（死死藏在服务器上，只有它能开箱子）。很安全，但算起来慢。
- **HTTPS 的聪明做法**：先用**非对称加密**安全地商量出一把“临时暗号”（对称密钥），接下来真正传网页和图片时全用**对称加密**——既安全又飞快！

### 三、SSL/TLS 证书是什么？
如果骗子也自己造一对公钥和私钥，冒充淘宝呢？
所以需要大家共同信任的“公证处”——**CA 机构**（比如 Let's Encrypt、DigiCert）。
网站老板向 CA 证明“这个域名归我管”，CA 就签发一张**数字证书**，浏览器内置了常见 CA 的名单，一看证书是真的、没过期、域名对得上，地址栏就会亮起**安全小锁**！

> **为什么大公司都在 Nginx 上配 HTTPS？**  
> 与其给后面 20 台业务服务器每台都装证书、做加密计算，不如只在最前面的 **Nginx 大门** 统一加密/解密（叫 **TLS 终结 / SSL Offloading**），管理省事得多！

### 四、通关自测
1. **动手体验**：点开浏览器地址栏左侧的小锁图标，点「连接是安全的 → 证书有效」，看看这个网站的证书是哪个 CA 签发的、什么时候过期。
2. **面试题**：为什么 HTTPS 不全程只用非对称加密？
3. **排查题**：浏览器弹窗提示“您的连接不是私密连接 / 证书已过期”，可能有哪些原因？

<details>
<summary>💡 点我看参考答案</summary>

- **第 2 题**：非对称加密计算开销大、速度慢；所以只在“握手商量临时密钥”时用非对称，真正传网页/图片时全用飞快的对称加密（混合加密）。
- **第 3 题**：常见 4 种原因：① 证书真过期了；② 证书域名和访问域名不匹配；③ 服务端只配了 `cert.pem` 没配完整证书链 `fullchain.pem`；④ 客户端或服务器**系统时间不对**。

</details>

---

# 阶段二：Linux 服务器与安全基础（第 5~13 课）

> 工作里 95% 以上的 Nginx 都跑在 Linux 上。这一阶段不仅覆盖入门操作，还补齐了真实上班第一周就会遇到的**挂硬盘、写后台服务、时间同步、`rsync` 备份、离线装软件、防火墙与 SELinux**。

## 第 5 课：为什么服务器都用 Linux？搭好你的练习场 【求职必学】

**本课目标**：选一个最省事的免费 Linux 练习环境并成功打开它。

### 一、为什么生产服务器几乎全用 Linux？
- **免费开源**、授权成本低（不用给每台服务器买 Windows 授权）。
- **省资源、极稳定**：没有花哨的桌面动画，一台 1 核 1G 内存的小机器也能稳稳跑几年不重启。
- **命令行效率高**：能写脚本自动化管 1000 台机器，点鼠标根本做不到。

### 二、主流 Linux 发行版怎么选？
- **Ubuntu / Debian**（使用 `apt` 装软件）：新手教程最多、云端非常流行。
- **Rocky Linux / AlmaLinux / CentOS Stream**（使用 `dnf`/`yum` 装软件，属于 RHEL 家族）：国内传统企业、金融、政企、运维面试里出现率极高。
- **国产信创系统（国内求职加分常识）**：如 **银河麒麟（Kylin）**、**统信 UOS**、**openEuler（欧拉）**。不用害怕，它们底层生态大多兼容 RHEL 或 Debian/Ubuntu（`dnf`/`yum`/`apt`/`systemctl` 基本通用），面试官提及时你知道它们属于信创国产替代即可！
- **怎么选**：建议新手用 **Ubuntu 26.04 LTS**（24.04 LTS 仍广泛在用）上手，后面面试前把 RHEL 家族的包命令 `dnf`、防火墙 `firewalld` 和 `SELinux` 也熟悉一遍（本教程会同时标注两边差异！）。

### 三、零成本搭建练习场（Windows WSL 2 + 虚拟机、Mac 虚拟机、云服务器全指南）

先看一张表，10 秒选出最适合你的方案：

| 方案 | 平台 | 上手难度 | 优点 | 最适合练哪些课 |
| :--- | :--- | :--- | :--- | :--- |
| **WSL 2** | 仅 Windows | ⭐ 最简单 | 启动秒开、省内存、和 VS Code/Docker 无缝打通 | 日常敲命令、Nginx、Shell、Docker（第 5~41 课） |
| **虚拟机（VM）** | Windows & Mac | ⭐⭐ 简单 | 完整独立系统、支持**快照后悔药**、可开多台模拟集群 | 挂硬盘 `mount`、防火墙、Keepalived 双机热备（全部课程！） |
| **OrbStack / Multipass** | Mac（M 芯片极佳） | ⭐ 最简单 | 秒起 Ubuntu 虚拟机，省电不发烫，替代 Windows 的 WSL 2 | 日常敲命令、Nginx、Docker、多节点练习 |
| **入门云服务器** | 任意电脑 | ⭐⭐ 简单 | 真实公网 IP + 云安全组 + 真实扫描日志 | HTTPS 证书、域名解析、安全实战（第 13、26、43 课） |

> **零基础常问：Mac 上有 WSL 吗？**  
> **没有。** WSL（Windows Subsystem for Linux）是微软专门给 Windows 做的 Linux 子系统；macOS 本身底层就是 Unix 系统，Mac 上想要“像 WSL 一样秒开的轻量 Linux”，直接用 **OrbStack** 或 **Multipass**！

#### 方案 A1：Windows 10/11 —— 安装 WSL 2（日常学习首选）
1. **一键安装 Ubuntu**：以**管理员身份**打开 PowerShell（右键开始菜单 → 终端管理员），运行：
   ```powershell
   wsl --install -d Ubuntu-26.04
   ```
   重启电脑后，按提示设置 Linux 用户名和密码（输密码时屏幕**不会显示星号**，盲输完按回车就行！）。
   > **报错提示“请启用虚拟化 / Virtualization”？** 重启按 `F2`/`Del`/`F10` 进 BIOS，开启 `Intel VT-x` 或 `AMD-V`（SVM Mode），并在 Windows「启用或关闭 Windows 功能」勾选 **适用于 Linux 的 Windows 子系统** 和 **虚拟机平台**。
2. **开启 `systemd`（超关键！否则 `systemctl start nginx` 会报错）**：
   进 Ubuntu 后执行：
   ```bash
   sudo tee /etc/wsl.conf << 'EOF'
   [boot]
   systemd=true
   EOF
   ```
   然后回到 **Windows PowerShell** 执行 `wsl --shutdown` 完全重启一次 WSL，再打开 Ubuntu 运行 `systemctl status` 验证已正常！
3. **WSL 2 日常管理 4 条命令（在 PowerShell 里敲）**：
   ```powershell
   wsl -l -v                                    # 查看已安装的发行版和 WSL 版本（确保是 2）
   wsl --shutdown                               # 彻底关闭释放内存
   wsl --export Ubuntu-26.04 D:\ubuntu_bak.tar  # 备份整台 Linux（学坏前留个存档！）
   wsl --unregister Ubuntu-26.04                # ⚠️ 彻底删除重装（会清空数据！）
   ```
4. **推荐效率工具 & 避坑**：
   - **Windows Terminal**（Win11 自带）、**VS Code + Remote - WSL 插件**、**Docker Desktop for Windows**（勾选 **Use the WSL 2 based engine**）。
   - **路径互通**：Ubuntu 里你的 `C:\` 在 `/mnt/c/`；Windows 资源管理器地址栏输入 `\\wsl$` 可直接打开 Ubuntu 文件。
   - **换行符坑（CRLF vs LF）**：别用记事本写 `.sh` 脚本！用 VS Code（右下角选 **`LF`**），或传进 Linux 后跑 `sed -i 's/\r$//' 脚本名.sh`。

#### 方案 A2：Windows 10/11 —— 安装传统虚拟机（练挂硬盘 / 多台集群必会！）
想模拟 **2~3 台独立服务器**练 `mount` 挂数据盘、Keepalived 双机热备、Ansible 批量管理时，用虚拟机最贴近真实机房！
1. **选软件（二选一，均个人免费）**：
   - **VMware Workstation Pro**（博通已对个人用户免费，稳定且网络功能强，推荐）
   - **Oracle VirtualBox**（开源免费，轻量，新手教程极多）
2. **下载 Linux ISO 镜像（Windows 电脑选 `amd64` / `x86_64` 架构！）**：
   - Ubuntu 26.04 LTS / 24.04 LTS **Server** 版（选 `ubuntu-26.04.x-live-server-amd64.iso`）
   - 或 Rocky Linux 10（`10.3`，9 系仍维护中）Minimal / DVD 版（选 `x86_64`）
3. **新建虚拟机推荐配置（每台）**：`2 核 CPU`、`2GB 内存`、`20GB 硬盘`（练第 11 课挂盘时，在设置里再额外添加一块 `5GB` 虚拟硬盘即可！）。
4. **看懂 3 种虚拟机网络模式（新手最容易迷糊！）**：

   | 网络模式 | 大白话含义 | 能不能上外网 | 本机能不能 SSH 连 | 多台虚拟机互连 |
   | :--- | :--- | :--- | :--- | :--- |
   | **NAT（默认）** | 虚拟机藏在你电脑后面共享上网 | ✅ 能 | 需配端口转发 | ✅ 能（同 NAT 网络下） |
   | **桥接（Bridged）** | 虚拟机像一台真实电脑直接连路由器 | ✅ 能 | ✅ 直接连 | ✅ 能（**最方便！**） |
   | **仅主机（Host-Only）** | 只在你电脑内部组一个封闭小局域网 | ❌ 不能 | ✅ 直接连 | ✅ 能（**练内网/VIP 极稳**） |

   > **推荐组合**：给每台虚拟机同时开 **1 张 NAT 网卡（上外网装软件）+ 1 张 Host-Only 网卡（固定内网 IP 如 `192.168.56.11`/`12` 专门 SSH 和练集群）**，这样即使你换 Wi-Fi 也不丢 IP！
5. **保命习惯：装完系统立刻拍「快照（Snapshot）」！**  
   右键虚拟机 → 拍摄快照（起名 `初始纯净系统`）。以后不管把配置改多炸、甚至误敲 `rm -rf`，**点一下恢复快照 3 秒满血复活！**

#### 方案 B1：Mac —— 轻量虚拟机（OrbStack / Multipass，替代 WSL 2）
先安装 Homebrew（打开「终端（Terminal）」，按 [brew.sh](https://brew.sh) 官方命令安装）。
- **OrbStack（Mac 首选，个人免费）**：启动只要 1 秒、内存自动回收、不发烫，同时自带 **Linux 虚拟机 + Docker 引擎**（支持 Apple Silicon M1/M2/M3/M4 和 Intel）。打开后在 `Machines` 点 `+` 即可创建 Ubuntu / Rocky Linux / Debian。
- **Multipass（官方 Ubuntu，完全免费命令行）**：
  ```bash
  brew install --cask multipass
  multipass launch 26.04 --name lab1 --cpus 2 --memory 2G --disk 10G
  multipass list             # 查看虚拟机状态和 IP
  multipass shell lab1       # 进入 Ubuntu 黑框框
  multipass stop lab1        # 关机省内存（delete --purge 删除）
  ```

#### 方案 B2：Mac —— 图形界面虚拟机（UTM / VMware Fusion，练多台集群）
1. **⚠️ Mac 下载镜像头号大坑：先看芯片选架构！**
   - **Apple Silicon Mac（M1 / M2 / M3 / M4）**：必须下载 **`arm64` / `aarch64`** 版本的 ISO（例如 `ubuntu-26.04-live-server-arm64.iso` 或 Rocky Linux `aarch64`）！下错 `amd64` 会巨卡甚至装不上。
   - **Intel 老款 Mac**：下载 **`amd64` / `x86_64`** 版本的 ISO。
2. **选软件（均个人免费，老版 VirtualBox 对 M 芯片支持较弱，建议优先用下面两个）**：
   - **UTM**（开源免费，M 芯片原生虚拟化速度飞快，App Store 收费但官网 `mac.getutm.app` 免费下载）。
   - **VMware Fusion Pro**（个人免费，界面成熟，支持**快照**和虚拟网卡自定义）。
3. **新建配置与网络**：每台 `2 核 CPU / 2GB 内存 / 20GB 硬盘`；网络选 **共享网络（Shared/NAT）** 即可上外网并从 Mac 终端直接 `ssh 用户名@虚拟机IP`；想模拟多台局域网集群则选 **桥接（Bridged）** 或 **自定义 Host-Only**；装好后同样记得立刻**拍快照**！
4. **效率工具**：推荐 **iTerm2** + **VS Code**（装了 OrbStack 就不用再重复装 Docker Desktop for Mac）。

#### 方案 C：入门云服务器（后期强烈推荐）
阿里云/腾讯云/华为云的学生或新客机（一年几十元），选 Ubuntu 26.04 LTS（或 24.04 LTS），能真正体验公网 IP、安全组和真实攻击日志。

### 动手小练习与面试自测
1. **动手练习**：打开你的 Linux 练习场（WSL 2 / OrbStack / Multipass / 虚拟机），输入 `cat /etc/os-release` 和 `systemctl status`（确认 `systemd` 正常运行）。
2. **面试与常识题**：
   - 国内政企常说的“信创系统”有哪些常见名字？平时练 Ubuntu，进公司碰到 Rocky Linux 或 openEuler 会完全不会用吗？
   - 在 Windows WSL 2 里为什么有时 `systemctl` 报错？Apple Silicon（M 芯片）Mac 装 Linux 虚拟机 ISO 该选 `amd64` 还是 `arm64`？虚拟机 `NAT`、`桥接`、`仅主机` 三种网络模式有什么区别？

<details>
<summary>💡 点我看参考答案</summary>

- **信创系统**：常见有银河麒麟（Kylin）、统信 UOS、openEuler；不会不通用！Linux 核心命令 90% 一致，主要差异在包管理器（`apt` vs `dnf/yum`）和安全策略（`ufw` vs `firewalld`/SELinux）。
- **WSL 2 的 `systemctl`**：默认老环境可能未开 `systemd`，在 `/etc/wsl.conf` 写入 `[boot]` + `systemd=true`，再在 PowerShell 执行 `wsl --shutdown` 重启即可。
- **Mac ISO 架构**：M1/M2/M3/M4 芯片必须选 **`arm64` / `aarch64`**；Intel 老款 Mac 选 `amd64` / `x86_64`。
- **三种网络模式**：`NAT` 共享宿主机上网（默认）；`桥接` 像路由器下独立一台电脑（局域网互访方便）；`仅主机` 封闭内网（无外网但 IP 固定、适合练集群）。

</details>

---

## 第 6 课：像打字聊天一样操作服务器（SSH 与常用命令） 【求职必学】

**本课目标**：学会远程登录 Linux，并在没有鼠标的情况下自如管理文件。

### 一、SSH 远程登录
```bash
# 基本格式：ssh 用户名@服务器IP -p 端口号(默认22可省略)
ssh root@123.45.67.89

# 退出登录
exit
```
> 推荐客户端工具：Windows 自带终端 / PowerShell、Tabby、MobaXterm、FinalShell、Xshell；Mac 自带 Terminal / iTerm2。

### 二、看懂 Linux 的“倒立文件夹大树”
Linux 没有 `C:\`、`D:\`，一切都挂在最顶层的斜杠 `/`（根目录）下面：
- `/etc`：**放所有配置文件**（比如 `/etc/nginx/nginx.conf`）
- `/var`：**放经常变动的文件**（日志 `/var/log`、网页默认常放 `/var/www`）
- `/usr`：装软件程序的地方（如 `/usr/local/nginx`）
- `/home`：普通用户的家目录；`/root` 是管理员的家目录
- `/tmp`：临时文件目录（重启可能被清空）
- `/opt`：常用来放第三方/自己部署的独立程序

### 三、每天敲 100 遍的保命命令
```bash
pwd                     # 我当前在哪个目录？
ls -lh                  # 列出文件，-l 看详情，-h 人性化显示大小(KB/MB/GB)
ls -la                  # 包含隐藏文件（以 . 开头的文件）
cd /etc/nginx           # 进入某个目录
cd ..                   # 返回上一级
cd ~                    # 回到自己的家目录
cd -                    # 回到上一次所在的目录（超好用！）

mkdir -p /data/web/app  # 递归创建多层文件夹
touch index.html        # 创建空文件
cp -r src/ dest/        # 复制（-r 用于复制整个文件夹）
mv old.txt new.txt      # 移动或重命名
rm file.txt             # 删除文件（⚠️ Linux 没有回收站！删了几乎找不回！）
rm -rf folder/          # 强制递归删除目录（敲之前检查三遍路径！）

cat file.txt            # 一次性打印小文件全部内容
less file.txt           # 分页看大文件（按空格翻页，/搜索，q退出）
head -n 20 file.txt     # 看前 20 行
tail -n 20 file.txt     # 看后 20 行
tail -f access.log      # 实时滚动盯着新日志（排错神器！Ctrl+C 退出）
find /etc -name "*.conf" # 按名字搜索文件
```

> **高效技巧**：输入命令或文件名时按 **`Tab` 键自动补全**；按 **`↑`/`↓`** 翻历史命令；按 **`Ctrl+C`** 中断卡住的命令。

### 四、软链接 vs 硬链接 & 重定向 / `xargs`（面试基础高频！）
```bash
# 软链接（类似 Windows 快捷方式，Nginx sites-enabled/ 里天天见！）
ln -s /etc/nginx/sites-available/demo.conf /etc/nginx/sites-enabled/demo.conf
# 硬链接（相当于同一份数据的第二个名字，删掉一个另一个还在；不能跨分区、不能链接目录）
ln a.txt a_hard.txt

# 标准输出(1) 与 标准错误(2) 重定向
ls /etc/nginx > ok.log 2> err.log       # 正常和报错分开存
command > all.log 2>&1                  # 正常和报错合并存到一个文件（脚本必备！）
command > /dev/null 2>&1                # 全扔进“黑洞”，静默执行

# xargs：把前面管道传来的多行结果，转成命令的参数！
find /var/log -name "*.gz" -mtime +30 | xargs rm -f
```

### 动手小练习与面试自测
1. **动手练习**：在 `/tmp/lab` 下创建 `a.txt` 和软链接 `a_link`，用 `ls -li` 对比它们的 inode 号，再删掉 `a.txt` 看看 `cat a_link` 会怎样。
2. **面试题**：软链接和硬链接最核心的区别是什么？`2>&1` 是什么意思？

<details>
<summary>💡 点我看参考答案</summary>

- **软链接 vs 硬链接**：软链接是独立的快捷方式文件（inode 不同），源文件删了它就变成“死链”；硬链接和源文件共享同一个 inode，删掉一个不影响另一个，但不能跨磁盘分区也不能给目录建硬链接。
- **`2>&1`**：把标准错误输出（文件描述符 `2`）重定向到和标准输出（`1`）同一个地方，这样正常日志和报错信息能一起写进日志文件。

</details>

---

## 第 7 课：谁能看、谁能改文件？（用户与权限管理） 【求职必学】

**本课目标**：彻底搞懂 `rwx` 和 `755`/`644`，遇到 `Permission denied` 瞬间修复。

### 一、普通用户 vs `root`
- `root` 是 Linux 的“上帝账号”，能删掉整个系统。日常工作尽量用**普通用户**登录，需要管理员权限时在命令前加 **`sudo`**。
```bash
id                      # 查看我是谁、属于哪个用户组
useradd -m -s /bin/bash ops   # 创建新用户 ops
passwd ops              # 给 ops 设置密码
su - ops                # 切换到 ops 用户
```

### 二、看懂 `ls -l` 的第一列
假设你看到：`-rw-r--r-- 1 nginx nginx 1024 Dec 1 10:00 index.html`
- 第 1 位：`-` 表示普通文件，`d` 表示文件夹，`l` 表示快捷方式（软链接）。
- 接下来 9 位分成 3 组，每组 3 位：
  1. **拥有者（u）**：`rw-`（能读能写不能执行）
  2. **所属组（g）**：`r--`（只能读）
  3. **其他人（o）**：`r--`（只能读）

**数字记忆法（面试必考）**：
- `r`（读 Read）= **4**
- `w`（写 Write）= **2**
- `x`（执行 Execute，对文件夹代表“能不能进入”）= **1**
- 把每组加起来：`644` = `rw-r--r--`（**网页文件/配置文件推荐**）；`755` = `rwxr-xr-x`（**文件夹/脚本程序推荐**）；`600` = `rw-------`（**私钥/密码文件推荐**）。

```bash
chmod 644 index.html            # 改权限
chmod 755 backup.sh             # 给脚本可执行权限
chmod -R 755 /var/www/mysite    # 递归改目录（注意别把普通文件也全 777！）
chown -R nginx:nginx /data/web  # 修改拥有者和所属组
```

> **新手大坑**：**千万不要遇到权限报错就无脑 `chmod 777`！** 这相当于把家门钥匙挂在大门口，面试官会直接判你安全意识不合格。

### 动手小练习与面试自测
1. **动手练习**：在 `/tmp` 创建一个 `secret.txt`，把它改成“只有你自己能读写，别人完全不能看”。
2. **面试题**：为什么文件夹通常需要 `x`（执行）权限，没有 `x` 会发生什么？如果 Nginx 提示打不开 `/home/ops/web/index.html`（报 403），即使文件是 `644`，还可能卡在哪里？

<details>
<summary>💡 点我看参考答案</summary>

- **第 1 题**：`chmod 600 secret.txt`（`rw-------`）。
- **第 2 题**：对文件夹来说，`x` 代表“能不能 `cd` 进入/穿过它”。很多时候文件本身是 `644`，但它的**上级目录 `/home/ops` 是 `700`**，导致 Nginx 的 `www-data` 用户根本穿不过去！记住：**排查 403 要从文件逐级往上看所有父目录权限**（`namei -l /路径` 一秒查看）。

</details>

---

## 第 8 课：编辑配置、装软件（含离线包）与管理服务 【求职必学】

**本课目标**：熟练改配置文件、在线/离线装软件、用 `systemctl` 管理后台服务。

### 一、编辑文本：`nano` 与 `vim` 救命指南
- **`nano nginx.conf`**：最适合新手，底下有提示（`Ctrl+O` 保存，`Ctrl+X` 退出）。
- **`vim nginx.conf`**（职场老手标配，至少会这 5 招）：
  1. 打开后默认是**查看模式**（不能打字）。
  2. 按 **`i`** 进入编辑模式，就能正常改字。
  3. 改完按 **`Esc`** 退回命令模式。
  4. 输入 **`:wq`** 回车 = 保存并退出；输入 **`:q!`** 回车 = **不保存强行退出**。
  5. 在命令模式下输入 `/关键词` 搜索，按 `n` 跳下一个；按 `dd` 删除整行，`u` 撤销。

### 二、在线装软件（包管理器）
```bash
# Ubuntu / Debian 系
sudo apt update && sudo apt install -y curl vim wget git

# Rocky Linux / AlmaLinux / CentOS 系
sudo dnf install -y curl vim wget git
```

### 三、内网环境 / 离线装软件常识（国企/实施岗常考）
很多银行、政企、工厂的服务器**不能连外网**。常见办法：
1. 在能上网的同版本机器上把安装包和依赖下载好（Ubuntu 用 `apt download`，RHEL 用 `dnf download --resolve 包名`）。
2. 用 U 盘或跳板机拷进内网服务器。
3. 离线安装：Ubuntu 用 `sudo dpkg -i *.deb`；RHEL 用 `sudo rpm -ivh *.rpm` 或搭建内网局部仓库（`createrepo`）。
4. 或者直接上传**源码包**自行编译安装（第 15 课细讲）。

### 四、管理后台服务：`systemctl`
```bash
sudo systemctl start nginx     # 启动
sudo systemctl stop nginx      # 停止
sudo systemctl restart nginx   # 重启
sudo systemctl reload nginx    # 重新加载配置（不中断连接，优先用这个！）
sudo systemctl status nginx    # 查看状态（看它是不是 active running）
sudo systemctl enable nginx    # 设置开机自动启动
sudo systemctl enable --now nginx  # 启动并设为开机自启
journalctl -u nginx -n 50 --no-pager  # 查看某个服务最近 50 条系统日志
```

### 动手小练习与面试自测
1. **动手练习**：用 `vim` 新建 `/tmp/test.conf`，输入一行文字后保存退出；再打开它乱敲一通后**不保存强制退出**。
2. **面试题**：公司内网服务器完全断外网，让你装一个软件，有哪些可行思路？`systemctl restart` 和 `reload` 有什么区别？

<details>
<summary>💡 点我看参考答案</summary>

- **离线装包**：① 在同系统版本联网机器上把包和所有依赖下载下来（`apt download` / `dnf download --resolve`）拷进内网安装；② 搭内网私有软件源/镜像仓；③ 传源码包编译安装。
- **`restart` vs `reload`**：`restart` 会先彻底停掉服务再启动（会有短暂中断）；`reload` 只让进程重新读取配置，通常不中断现有业务连接。

</details>

---

## 第 9 课：让程序关掉黑框也不死（后台守护与 `.service`） 【求职必学】

**本课目标**：解决新人第一周必踩的坑——“我一关 SSH 窗口，网站就打不开了！”

### 一、为什么会这样？
你在命令行直接运行 `python3 app.py`，这个程序是绑定在你当前 SSH 会话上的。你一断开 SSH，系统就会发挂断信号把程序顺手关掉。

### 二、三种常见解法（从小到大）
1. **临时救急：`nohup` + `&`**
   ```bash
   nohup python3 app.py > app.log 2>&1 &
   ```
   `nohup` 表示忽略挂断信号，`> app.log 2>&1` 把正常和报错日志都写进文件，`&` 放到后台。
2. **多窗口会话神器：`tmux` 或 `screen`**（跑耗时升级任务必备）
   ```bash
   tmux new -s work     # 创建叫 work 的持久窗口
   # 按 Ctrl+B 再按 D，把窗口“藏”到后台（断网也不中断）
   tmux attach -t work  # 重新连上继续看
   ```
3. **生产正规军：自己写 `systemd` 服务文件（强烈推荐掌握！）**
   创建 `/etc/systemd/system/myapp.service`：
   ```ini
   [Unit]
   Description=My Demo Web App
   After=network.target

   [Service]
   Type=simple
   User=www-data
   WorkingDirectory=/opt/myapp
   ExecStart=/usr/bin/python3 /opt/myapp/app.py
   Restart=always
   RestartSec=3

   [Install]
   WantedBy=multi-user.target
   ```
   生效并开机自启：
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable --now myapp
   ```
   好处：**开机自动起、程序崩了 3 秒自动复活、日志统一归 `journalctl` 管！**

### 三、更现代的定时任务：`systemd timer`（了解加分）
除了第 22 课会学的 `crontab`，现代 Linux 也常用 `systemd timer` 做定时任务（自带 `journalctl` 日志、支持补跑错过的任务）：
```ini
# /etc/systemd/system/mybackup.timer（同名配合 mybackup.service）
[Unit]
Description=Run backup daily at 02:30

[Timer]
OnCalendar=*-*-* 02:30:00
Persistent=true

[Install]
WantedBy=timers.target
```
开启：`sudo systemctl enable --now mybackup.timer`，查看所有定时器：`systemctl list-timers`。

### 动手小练习与面试自测
1. **动手练习**：试着用 `nohup sleep 120 > /tmp/s.log 2>&1 &` 起一个后台任务，再用 `ps aux | grep sleep` 找到它并礼貌关掉。
2. **面试题**：线上写一个 `.service` 文件时，改完后必须先执行哪条命令再启动？`Restart=always` 起什么作用？

<details>
<summary>💡 点我看参考答案</summary>

- **必敲命令**：`sudo systemctl daemon-reload`（让 systemd 重新扫描刚改过的 unit 文件）。
- **`Restart=always`**：只要进程异常退出（哪怕崩溃了），systemd 会按 `RestartSec` 等待几秒后自动帮它拉起来，起到进程守护作用。

</details>

---

## 第 10 课：看懂服务器体检表（CPU/内存/硬盘/端口） 【求职必学】

**本课目标**：服务器变慢、磁盘报满、端口冲突时，30 秒内抓出“真凶”。

```bash
# 1. 看 CPU 和整体负载（load average）
uptime          # 看最后三个数字：1/5/15 分钟平均负载（长期超过 CPU 核数说明忙不过来）
nproc           # 查看有几个 CPU 核心
top             # 实时任务管理器（按 P 按 CPU 排序，按 M 按内存排序，q 退出）

# 2. 看内存（重点看 available 可用内存，别被 buff/cache 吓到！）
free -h

# 3. 看硬盘容量和哪一个文件夹吃满了硬盘
df -h           # 看每个分区剩余空间
df -i           # 看 inode（小文件太多也会导致“有空间但写不进文件”！）
du -sh /var/log/* | sort -h   # 查哪个日志最大

# 4. 看进程和端口占用（排查 80 端口冲突神器）
ps aux | grep nginx
ss -tulnp                     # 列出所有正在监听的 TCP/UDP 端口和对应程序（推荐）
sudo lsof -i :80              # 专门查 80 端口被谁占了
kill -15 <PID>                # 礼貌通知进程退出（先用这个）
kill -9 <PID>                 # 强制秒杀进程（最后手段）
```

> **经典面试题**：`df -h` 显示还有 20G 空余，为什么还是报错 `No space left on device`？  
> **答案**：用 `df -i` 查一下，很可能是小文件数量把 **inode 编号耗尽**了；或者有个大文件被 `rm` 删了但进程还占着句柄没释放（用 `lsof +L1` 查）。

### 补充杀招：进程莫名消失？查是不是被 OOM 杀掉了！
服务器内存彻底耗尽时，Linux 内核的 **OOM Killer（内存杀手）** 会挑一个占内存最大的进程直接杀掉（常见受害者：MySQL、Java、大缓存程序），这时候业务自己的日志往往什么都来不及写！
```bash
# 查内核有没有触发 OOM 杀进程记录
sudo dmesg -T | grep -iE "oom|killed process"
sudo journalctl -k | grep -i "out of memory"
```

### Windows 与 Mac 等价体检命令速查

| 体检项 | Linux | Mac（终端） | Windows（PowerShell） |
| :--- | :--- | :--- | :--- |
| CPU / 内存占用 | `top` / `free -h` | `top` / `vm_stat` | `Get-Process \| Sort-Object CPU -Desc \| Select-Object -First 10` |
| 磁盘剩余空间 | `df -h` / `df -i` | `df -h` | `Get-PSDrive -PSProvider FileSystem` |
| 查 80 端口被谁占 | `ss -tulnp` / `sudo lsof -i :80` | `lsof -i :80` | `Get-NetTCPConnection -LocalPort 80 -State Listen` |
| 强杀进程 | `kill -9 <PID>` | `kill -9 <PID>` | `Stop-Process -Id <PID> -Force` |

### 动手小练习与面试自测
1. **动手练习**：依次运行 `uptime`、`free -h`、`df -h`、`df -i`、`ss -tulnp`，学会找到自己系统的可用内存（`available`）和磁盘剩余。
2. **面试题**：后端程序突然自己挂了，业务日志和 `error.log` 都没报错，你会怀疑什么？怎么确认？

<details>
<summary>💡 点我看参考答案</summary>

- 重点怀疑 **OOM Killer**（内存爆了被系统内核强杀）或被别人误发 `kill -9`。立即查 `dmesg -T | grep -i oom` 和 `journalctl -k` 验证；确认后再查内存泄漏、限制进程最大内存或加监控告警。

</details>

---

## 第 11 课：挂硬盘与时间同步（`mount`/`fstab`/LVM/`chrony`） 【求职必学】

**本课目标**：掌握新服务器上线必做的两件事——挂载数据盘和校准系统时间。

### 一、挂硬盘 4 步曲（云服务器买了新数据盘必用）
```bash
# 1. 看有哪些硬盘和分区（比如发现一块没挂载的 /dev/sdb）
lsblk

# 2. 分区（示例：大于 2TB 建议用 parted；小盘用 fdisk）
sudo fdisk /dev/sdb        # 依次按 n → p → 回车 → 回车 → 回车 → w

# 3. 格式化成文件系统（常用 ext4 或 xfs）
sudo mkfs.ext4 /dev/sdb1

# 4. 创建挂载点并挂载
sudo mkdir -p /data
sudo mount /dev/sdb1 /data
```
**关键一步：设置开机自动挂载**（否则一重启挂载就丢了！）：
1. 查分区 UUID：`sudo blkid /dev/sdb1`
2. 写入 `/etc/fstab`（末尾追加一行）：
   ```text
   UUID=你的UUID  /data  ext4  defaults  0  0
   ```
3. **测试一下别写错**（写错可能导致开不了机！）：`sudo mount -a`（没报错就稳了）。

- **LVM（逻辑卷）概念**：把多块物理硬盘拼成一个“大水池”，以后硬盘不够时可以**在线扩容**，生产环境非常常见（记住 `PV 物理卷 → VG 卷组 → LV 逻辑卷` 三层关系即可）。

### 二、时间同步（`chrony` / NTP）
多台服务器如果时间差了几分钟，HTTPS 证书可能校验失败、数据库主从和日志时间线全会乱套！
```bash
# 查看当前时间、时区、是否已开启同步
timedatectl
# 设置上海时区
sudo timedatectl set-timezone Asia/Shanghai
# 安装并启动 chrony（现代 Linux 推荐）
sudo apt install -y chrony    # RHEL 用 sudo dnf install -y chrony
sudo systemctl enable --now chronyd
chronyc tracking              # 检查同步状态
```

### 动手小练习与面试自测
1. **动手练习**：运行 `lsblk` 和 `timedatectl`，确认当前机器有哪些块设备、时区是不是 `Asia/Shanghai`、时间同步是不是开启的。
2. **面试题**：为什么写完 `/etc/fstab` 后**必须**执行 `mount -a`？如果多台服务器时间相差 10 分钟会引发什么问题？

<details>
<summary>💡 点我看参考答案</summary>

- **`mount -a`**：它会按 `/etc/fstab` 立刻试挂一次，如果有语法错误或 UUID 写错能当场发现，避免下次重启直接进不了系统（Emergency Mode）。
- **时间不同步的危害**：HTTPS 证书校验报错、Prometheus 监控曲线错乱、数据库主从与分布式日志时间线无法对齐、JWT/TOTP 令牌验证失败。

</details>

---

## 第 12 课：文件传输、打包与增量备份（`tar`/`scp`/`rsync`） 【求职必学】

**本课目标**：学会安全高效地传文件、打包压缩和做增量备份。

### 一、打包与压缩：`tar`
```bash
# 打包并 gzip 压缩：-c 创建, -z gzip, -v 显示过程, -f 指定文件名
tar -czvf nginx_bak_20261226.tar.gz /etc/nginx

# 解压到指定目录：-x 解压, -C 目标目录
tar -xzvf nginx_bak_20261226.tar.gz -C /tmp/restore/

# 不解压先偷看里面有什么
tar -tzvf nginx_bak_20261226.tar.gz
```

### 二、跨服务器传文件：`scp` 与 `rsync`
```bash
# scp：简单一次性复制（注意大写的 -P 指定 SSH 端口）
scp -P 22 index.html root@1.2.3.4:/var/www/html/
scp -r dist/ root@1.2.3.4:/var/www/html/

# rsync：增量同步神器！（只传改动过的部分，速度极快，支持断点续传）
# -a 归档保留权限时间戳  -v 显示详情  -z 传输压缩
rsync -avz /var/www/html/ root@1.2.3.4:/var/www/html/
```
> **⚠️ `rsync` 斜杠大坑**：  
> - `src/`（有斜杠）：把 `src` **里面的内容**同步到目标目录。  
> - `src`（没斜杠）：把**整个 `src` 文件夹本身**放进目标目录。

### 三、`rsync` 生产安全 3 宝 & 文件完整性校验
```bash
# ① 先演练不真改！（--dry-run / -n，防止路径写反删错文件！）
rsync -avzn --delete /data/web/ /backup/web/

# ② 排除不需要同步的目录，并限制带宽（单位 KB/s，防把生产网卡打满！）
rsync -avz --bwlimit=20480 --exclude='*.log' --exclude='.git' /data/web/ root@1.2.3.4:/data/web/

# ③ 传输大包或离线包后核对 SHA256 校验值（防传一半损坏或被篡改）
sha256sum nginx-1.30.9.tar.gz          # Linux
shasum -a 256 nginx-1.30.9.tar.gz      # Mac
# Windows PowerShell：Get-FileHash nginx-1.30.9.tar.gz -Algorithm SHA256
```
> **三平台差异提示**：`tar` 与 `scp` 在 **Linux、Mac、Windows 10/11 PowerShell** 里均已自带；`rsync` 在 **Linux 和 Mac** 里自带（Windows 原生无 `rsync`，推荐进 **WSL 2** 使用，或本机目录同步用自带的 `robocopy src dst /MIR`）。
>
> **警告**：`--delete` 会把“目标里有、源里没有”的文件全部删掉！**每次带 `--delete` 执行前，必须先加 `-n` 预演一遍看清单！**

### 动手小练习与面试自测
1. **动手练习**：在 `/tmp` 建 `src/` 和 `dst/` 两个目录，在 `src/` 放两个文件，分别用 `rsync -avz src/ dst/` 和 `rsync -avz src dst/` 观察结果差异。
2. **面试题**：`scp` 和 `rsync` 最大区别是什么？大文件线上同步为什么推荐加 `--bwlimit` 和 `--dry-run`？

<details>
<summary>💡 点我看参考答案</summary>

- **区别**：`scp` 每次全量覆盖复制；`rsync` 只传有差异的增量数据块，支持断点续传、排除文件和限速，大目录日常同步快得多。
- **`--bwlimit` 与 `--dry-run`**：限速防止同步任务抢光业务带宽；预演能避免配了 `--delete` 或写漏斜杠时误删线上数据。

</details>

---

## 第 13 课：服务器第一道防线（防火墙/安全组/密钥/SELinux） 【求职必学】

**本课目标**：学会“只开该开的门”，并排查“明明配对了却打不开”的经典坑。

### 一、两道门的概念：云安全组 + 系统防火墙
外网访问你服务器上的 Nginx，必须同时通过两道安检：
1. **云厂商控制台的「安全组」**（在机房外面的大楼保安）
2. **Linux 系统内部防火墙**（你自己房间门口的锁）

```bash
# Ubuntu 常见：ufw
sudo ufw allow 22/tcp       # 先放行 SSH！否则把自己锁外面！
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
sudo ufw status

# Rocky Linux / CentOS 常见：firewalld
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --reload
sudo firewall-cmd --list-all
```

### 二、SSH 密钥登录（告别弱密码被爆破）
黑客程序每天 24 小时在互联网上猜服务器密码。用密钥登录安全 100 倍：
```bash
# 1. 在你自己的电脑上生成一对钥匙（一路回车即可）
ssh-keygen -t ed25519 -C "my-laptop"

# 2. 把公钥（.pub）上传到服务器
#    Linux / Mac / Git Bash 写法：
ssh-copy-id ops@123.45.67.89

#    Windows PowerShell 没有内置 ssh-copy-id，改用这一行等效命令：
Get-Content "$env:USERPROFILE\.ssh\id_ed25519.pub" | ssh ops@123.45.67.89 "mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"

# 3. 验证不用输密码能登录后，再改服务器 /etc/ssh/sshd_config：
#    PasswordAuthentication no
#    PermitRootLogin no
#    然后执行 sudo systemctl restart sshd
```
> **安全提醒**：改 SSH 配置前，**务必保留一个已登录的窗口别关**，另开新窗口测试能登录再退出！

### 三、RHEL/CentOS 经典拦路虎：SELinux
有时候防火墙开了、权限 `755` 也对了，但 Nginx 代理后端还是报 `502` 或读静态目录报 `403`，可能是 **SELinux** 拦住了：
```bash
getenforce                  # 看状态：Enforcing 表示强制拦截
# 常见正确放行方式（比直接关闭 SELinux 更专业）：
sudo setsebool -P httpd_can_network_connect 1      # 允许 Nginx 反向代理连后端
sudo chcon -Rt httpd_sys_content_t /data/web       # 给自定义网页目录打标签
```

### 四、SSH 跳板机与端口转发隧道（安全连内网必会！）
公司里数据库和后台管理页面通常藏在内网，不允许公网直连。老手都这么安全连进去：
```bash
# ① 经由跳板机(bastion)直接登录内网目标机（ProxyJump）
ssh -J ops@跳板机公网IP ops@10.0.1.20

# ② 本地端口转发（SSH 隧道）：把远端内网的 3306 安全“拉”到你本机的 13306！
#    连上后，本机数据库客户端连 127.0.0.1:13306 就等于安全连上了内网 MySQL
ssh -N -L 13306:10.0.1.30:3306 ops@跳板机公网IP
```

### 动手小练习与面试自测
1. **动手练习**：在自己电脑生成一对 `ed25519` 密钥（如果已有可跳过），看看 `~/.ssh/` 下 `.pub` 公钥和无后缀私钥各是什么权限。
2. **面试题**：云服务器上 Nginx 配好且本机 `curl 127.0.0.1` 正常，但外网死活打不开，你按什么顺序排查？

<details>
<summary>💡 点我看参考答案</summary>

- **排查顺序**：① 检查 Nginx 是否监听 `0.0.0.0:80`（而不是仅 `127.0.0.1:80`）；② 检查 Linux 系统防火墙（`ufw`/`firewalld`）；③ 检查云厂商控制台**安全组入方向规则**是否放行 `80/443`；④ 若是 RHEL/CentOS 且反代报错，再查 **SELinux**（`getenforce`）。

</details>

---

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

---

# 阶段四：日志排查与脚本自动化（第 20~22 课）

> 真正把“会装软件的新手”和“能独当一面的运维”拉开差距的，是排查问题的速度和让电脑替你干活的能力。

## 第 20 课：十万行日志一秒找答案（`grep`/`sed`/`awk`） 【求职必学】

**本课目标**：掌握运维面试超高频的“日志分析三剑客”。

管道符 **`|`** 就像流水线：把左边命令的输出，直接交给右边继续加工。

### 一、三大神器核心用法
```bash
# 1. grep：找包含关键词的行
grep "502" /var/log/nginx/access.log          # 找出所有 502 请求
grep -i "error" /var/log/nginx/error.log      # -i 忽略大小写
grep -v "200" access.log                      # -v 反向筛选（排除 200 的）
grep -c "404" access.log                      # -c 直接统计有多少行
grep -E "502|504" access.log                  # -E 支持正则“或”

# 2. awk：按空格分列提取和计算（默认第 1 列是 $1，最后一列是 $NF）
awk '{print $1}' access.log                   # 打印所有访客 IP（通常在第 1 列）
awk '$9 == 502 {print $1, $7}' access.log     # 找出所有状态码为 502 的 IP 和 URL

# 3. sed：批量查找替换（常用改配置）
sed -i 's/old_domain/new_domain/g' demo.conf     # Linux (GNU sed)：直接改文件
sed -i '' 's/old_domain/new_domain/g' demo.conf  # Mac (BSD sed)：-i 后必须多加一个空引号 ''！
sed -n '10,20p' access.log                       # 只看第 10 到第 20 行
```
> **三平台提示**：Mac 终端自带的 `sed` 是 BSD 版本，`sed -i` 不加 `''` 会报错！**Windows PowerShell** 用户推荐在 **WSL 2** 里直接用三剑客；若临时在原生 PowerShell 搜关键字，可用 `Select-String -Pattern "502" access.log`（或 `findstr "502" access.log`）。

### 二、面试必背 3 条经典日志统计命令
```bash
# ① 访问量最高的前 10 个 IP（排查恶意刷接口神器！）
awk '{print $1}' access.log | sort | uniq -c | sort -nr | head -n 10

# ② 访问最多的前 10 个网址路径
awk '{print $7}' access.log | sort | uniq -c | sort -nr | head -n 10

# ③ 统计各种状态码各出现了多少次
awk '{print $9}' access.log | sort | uniq -c | sort -nr
```
> 解释：`sort` 把相同内容排到一起 → `uniq -c` 合并去重并计数 → `sort -nr` 按数字从大到小排 → `head -n 10` 取前 10 名。

### 动手小练习与面试自测
1. **动手练习**：针对你的 `access.log` 跑上面第 ① 和第 ③ 条统计命令，再试着只统计“返回 404 的 URL 前 5 名”。
2. **面试题**：写出一条命令，从 Nginx 日志找出状态码为 `502` 且请求时间集中在今天的记录条数。

<details>
<summary>💡 点我看参考答案</summary>

- **404 URL Top5**：`awk '$9 == 404 {print $7}' access.log | sort | uniq -c | sort -nr | head -n 5`
- **今日 502 条数**：`awk '$9 == 502' access.log | grep "$(date +%d/%b/%Y)" | wc -l`（若日志是 JSON 格式则推荐用 `jq` 或匹配 `"status":502`）。

</details>

---

## 第 21 课：网络通不通、慢在哪？（TCP 握手与抓包排查） 【求职必学】

**本课目标**：用大白话理解 TCP 握手/挥手，并学会标准的 4 步网络排障法。

### 一、TCP 三次握手与四次挥手（大白话版）
HTTP 底层靠 **TCP** 来保证数据不丢不乱。每次建立可靠连接前都要“打招呼”：

- **三次握手（建立连接——打电话）**：
  1. 客户端：“喂，能听到吗？”（`SYN`）
  2. 服务器：“能听到！你能听到我吗？”（`SYN+ACK`）
  3. 客户端：“也能！开始说正事吧。”（`ACK`）
- **四次挥手（断开连接——挂电话）**：
  1. 客户端：“我说完了，先挂吧。”（`FIN`）
  2. 服务器：“收到，等我把最后几句话说完。”（`ACK`）
  3. 服务器：“我也说完了，再见。”（`FIN`）
  4. 客户端：“好的再见！”（`ACK`）——然后主动断开的一方会进入 **`TIME_WAIT`** 状态等一会儿，防止最后一句没送到。

> 高并发时，如果服务器产生大量 `TIME_WAIT`，就是短连接开太猛、关太快造成的（第 36 课会教怎么优化）。

### 二、网站打不开？按这 4 步从外到内查！
```bash
# 第 1 步：查域名解析对不对（DNS）
dig www.example.com +short          # 或 nslookup www.example.com

# 第 2 步：查网络和端口通不通
ping -c 4 www.example.com           # 注意：很多云服务器禁 ping，不通不代表网站挂了！
nc -zv 127.0.0.1 8080               # 测试目标端口有没有真打开（推荐！）
traceroute www.example.com          # 看中间哪个路由器节点卡住了

# 第 3 步：用 curl -v 透视完整 HTTP 对话和耗时
curl -vI http://127.0.0.1:80
# 看各个阶段耗时（单位秒，查慢请求超好用！）
curl -o /dev/null -s -w "DNS:%{time_namelookup} 连接:%{time_connect} TLS:%{time_appconnect} 首字:%{time_starttransfer} 总计:%{time_total}\n" https://www.baidu.com

# 第 4 步：终极杀器 tcpdump 抓包（看看包到底有没有到达网卡）
sudo tcpdump -i any port 80 -nn -c 20
```

### 三、Windows PowerShell 与 Mac 终端的常用等价排查命令
> **⚠️ Windows PowerShell 超级大坑**：在 PowerShell 5.1 里，敲 `curl` 其实调用的是 `Invoke-WebRequest`（参数和 Linux 完全不一样！）。**真要用 curl 必须敲 `curl.exe`！**

```powershell
# ===== Windows PowerShell =====
Resolve-DnsName www.example.com             # 替代 dig
Test-NetConnection 127.0.0.1 -Port 8080     # 替代 nc -zv 测端口连通
curl.exe -vI http://127.0.0.1:80            # 一定要加 .exe！
Get-NetIPAddress -AddressFamily IPv4        # 替代 ip addr
Get-NetRoute                                # 替代 ip route
# Windows hosts 文件位置：C:\Windows\System32\drivers\etc\hosts（需管理员权限编辑）
```
```bash
# ===== Mac 终端 =====
dig www.example.com +short                  # 系统自带
nc -zv 127.0.0.1 8080                       # 系统自带
ifconfig                                    # 查网卡 IP（Mac 没有 ip addr）
netstat -rn                                 # 查默认网关路由
# Mac hosts 文件位置：/etc/hosts（sudo vim /etc/hosts，改后若未生效执行 sudo dscacheutil -flushcache）
```

### 四、看懂 Linux 本机网络配置（网卡 / 路由 / DNS 文件）
```bash
ip addr                 # 查看网卡名称和本机 IP（代替老命令 ifconfig）
ip route                # 查看默认网关和路由表（出不去网先看 default via）
cat /etc/resolv.conf    # 查看当前系统用哪台 DNS 服务器查域名
cat /etc/hosts          # 本机最高优先级“静态地址本”（测试新域名上线前常改它绕过 DNS！）
```

### 动手小练习与面试自测
1. **动手练习**：运行 `ip addr`、`ip route` 和 `curl -o /dev/null -s -w "总耗时:%{time_total}s\n" https://www.baidu.com`。
2. **面试题**：`ping` 不通一台云服务器，是否就说明这台服务器上的网站挂了？想在正式改 DNS 前提前测试新服务器上的 `www.example.com`，怎么测？

<details>
<summary>💡 点我看参考答案</summary>

- **`ping` 不通 ≠ 网站挂**：很多服务器和云安全组禁用了 ICMP（ping），应该用 `nc -zv IP 80/443` 或 `curl -I` 测业务端口。
- **提前测试新站**：在自己测试机改 `/etc/hosts` 临时把域名指向新 IP，或者更优雅地直接用 `curl --resolve www.example.com:443:新IP https://www.example.com/`！

</details>

---

## 第 22 课：让重复工作自动跑起来（Shell 与 `crontab`） 【求职必学】

**本课目标**：写一个真正能在公司用的 Nginx 配置自动备份脚本，并让它每天凌晨自己跑。

### 一、Shell 脚本 10 分钟入门
创建 `backup_nginx.sh`：
```bash
#!/bin/bash
# Nginx 配置自动备份脚本（保留最近 7 天）

set -euo pipefail   # 遇错立刻停，防止带病继续执行

SRC_DIR="/etc/nginx"
BAK_DIR="/data/backups/nginx"
DATE=$(date +"%Y%m%d_%H%M%S")
OUT_FILE="${BAK_DIR}/nginx_${DATE}.tar.gz"

mkdir -p "${BAK_DIR}"

if [ -d "${SRC_DIR}" ]; then
    tar -czf "${OUT_FILE}" "${SRC_DIR}"
    echo "[$(date)] 备份成功: ${OUT_FILE}"
else
    echo "[$(date)] 错误: 找不到目录 ${SRC_DIR}" >&2
    exit 1
fi

# 清理 7 天前的旧备份
find "${BAK_DIR}" -name "nginx_*.tar.gz" -mtime +7 -delete
```
赋权限并手动试跑一次：
```bash
chmod +x backup_nginx.sh
sudo ./backup_nginx.sh
```

### 二、`crontab` 定时任务
时间表达式有 **5 个星号**，记住口诀：**「分 时 日 月 周」**：
```text
*  *  *  *  *   要执行的命令
│  │  │  │  └─ 星期几 (0-7，0和7都是周日)
│  │  │  └──── 月份 (1-12)
│  │  └─────── 日期 (1-31)
│  └────────── 小时 (0-23)
└───────────── 分钟 (0-59)
```
常用例子：
```bash
crontab -e      # 编辑定时任务
# 每天凌晨 2 点 30 分执行备份，并把日志追加到文件
30 2 * * * /usr/local/bin/backup_nginx.sh >> /var/log/backup_nginx.log 2>&1

# 每 5 分钟跑一次健康检测
*/5 * * * * /usr/local/bin/check_web.sh

crontab -l      # 查看已有任务
```
> **⚠️ `crontab` 经典坑**：定时任务里的 `PATH` 环境变量很精简，**脚本和命令尽量写绝对路径**（比如 `/usr/local/bin/backup_nginx.sh`），并且务必先手动跑通再挂到定时任务里！
>
> **⚠️ Windows 写脚本传 Linux 的大坑**：如果在 Windows 记事本写完 `.sh` 脚本传到服务器执行报错 `$'\r': command not found`，是因为 Windows 默认用了 `CRLF` 换行！用 VS Code 把右下角切换为 `LF` 保存，或在 Linux 上执行 `sed -i 's/\r$//' backup_nginx.sh` 即可修复。

### 动手小练习与面试自测
1. **动手练习**：亲手跑一次 `backup_nginx.sh`，再用 `tar -tzf 生成的备份文件 | head` 确认里面真的有 `nginx.conf`！
2. **面试题**：为什么脚本手动运行正常，放到 `crontab` 里却报错找不到命令？`*/10 * * * *` 代表什么频率？

<details>
<summary>💡 点我看参考答案</summary>

- **定时任务报错原因**：`cron` 默认环境变量极简（`PATH` 可能不包含 `/usr/local/bin`），也没有加载用户的 `.bashrc`。解决：在脚本顶部写明 `PATH=...` 且命令全部使用绝对路径；同时把日志 `>> log 2>&1` 留下来排查。
- **`*/10 * * * *`**：每隔 10 分钟执行一次。

</details>

---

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

---

# 阶段六：数据库与缓存实操补丁（第 30~31 课）

> 几乎所有初级 Linux 运维 / 实施运维面试都会问 MySQL 和 Redis。不用学成 DBA，但**安装、权限、基础命令、备份与恢复演练、主从概念**必须亲手做一遍！

## 第 30 课：MySQL 运维实操（安装、授权、SQL、备份恢复与主从） 【求职必学】

**本课目标**：能独立部署 MySQL、管理账号、跑基础 SQL、做备份并真的恢复回来。

> **⚠️ 版本提醒（截至 2026-12）**：**MySQL 8.0 已于 2026 年 4 月停止官方社区维护（EOL）**，不再发布安全补丁！新项目请直接选 **MySQL 8.4 LTS**（生态最稳）或最新的 **MySQL 9.7 LTS**（创新版已改用 `YY.M.P` 日历版本号，如 `26.10`）。

### 一、安装与安全初始化
```bash
# Linux（Ubuntu / Debian）
sudo apt update && sudo apt install -y mysql-server
sudo systemctl enable --now mysql

# Linux（Rocky Linux / AlmaLinux / RHEL）
# sudo dnf install -y mysql-server && sudo systemctl enable --now mysqld

# Mac（Homebrew）
# brew install mysql && brew services start mysql

# Windows：推荐在 WSL 2 里按上方 Ubuntu 安装，或用 Docker（mysql:8.4），也可装官方 MySQL Installer

# 安全初始化（设置 root 策略、删匿名用户/测试库、禁远程 root 登录）
sudo mysql_secure_installation
sudo mysql -u root -p
```

### 二、建库、建用户、授权与基础 SQL（增删改查）
```sql
-- 1. 建数据库和最小权限的业务账号（千万别让程序用 root 连数据库！）
CREATE DATABASE shop DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'shop_app'@'127.0.0.1' IDENTIFIED BY 'StrongPass_2026!';
GRANT SELECT, INSERT, UPDATE, DELETE ON shop.* TO 'shop_app'@'127.0.0.1';
FLUSH PRIVILEGES;

-- 2. 查看数据库和表
SHOW DATABASES;
USE shop;
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. 基础增删改查（CRUD）
INSERT INTO users (name) VALUES ('Alice'), ('Bob');
SELECT * FROM users WHERE name = 'Alice';
UPDATE users SET name = 'Alice_New' WHERE id = 1;
DELETE FROM users WHERE id = 2;   -- ⚠️ DELETE / UPDATE 敲之前务必先写 WHERE！
```

### 三、备份与“真恢复”演练（运维保命第一技能！）
```bash
# 备份：--single-transaction 可以在不锁死 InnoDB 业务表的情况下一致备份！
mysqldump -u root -p --single-transaction --routines --triggers shop > /data/backups/shop_20261226.sql

# 模拟误删后恢复
mysql -u root -p -e "DROP DATABASE shop; CREATE DATABASE shop DEFAULT CHARACTER SET utf8mb4;"
mysql -u root -p shop < /data/backups/shop_20261226.sql

# 验证表和数据是不是真回来了！（没验证过的备份等于没有备份！）
mysql -u root -p -e "SELECT * FROM shop.users;"
```

### 四、面试必问：MySQL 主从复制原理（大白话 3 步）
一台负责写（**主库 Primary/Master**），另一台自动抄作业负责读（**从库 Replica/Slave**），既做容灾又做读写分离：
1. 主库把所有修改写进自己的日记本——**`binlog`（二进制日志）**。
2. 从库的 **I/O 线程** 连上主库，把新日记抄回自己本地的 **`relay log`（中继日志）**。
3. 从库的 **SQL 线程** 把本地中继日志按顺序重新执行一遍，数据就同步了！

> **安全红线**：**永远不要把 MySQL 的 `3306` 端口直接暴露到公网！** 应该只监听内网或 `127.0.0.1`，并在安全组里严格限制来源 IP。

### 五、慢查询排查与时间点恢复（面试进阶高频！）
```sql
-- ① 查看慢查询日志是否开启及阈值（默认常用 1~2 秒）
SHOW VARIABLES LIKE 'slow_query%';
-- ② 用 EXPLAIN 看 SQL 有没有走索引（重点盯 type=ALL 全表扫描！）
EXPLAIN SELECT * FROM users WHERE name = 'Alice';
```
```bash
# ③ 下午 3 点有人误 DROP TABLE 了，凌晨 2 点的备份怎么找回 2:00~14:59 的新数据？
#    先恢复凌晨全备，再用 mysqlbinlog 回放 binlog 到误操作之前那一秒！
mysqlbinlog --start-datetime="2026-12-26 02:00:00" \
            --stop-datetime="2026-12-26 14:59:50" \
            /var/lib/mysql/binlog.000012 | mysql -u root -p
```

### 动手小练习与面试自测
1. **动手练习**：亲手做一次“建表插数据 → `mysqldump` 备份 → `DROP DATABASE` 删库 → 从 `.sql` 恢复 → `SELECT` 验证”全流程。
2. **面试题**：`mysqldump` 为什么要加 `--single-transaction`？简述 MySQL 主从复制的 3 个核心步骤。

<details>
<summary>💡 点我看参考答案</summary>

- **`--single-transaction`**：针对 InnoDB 引擎利用一致性快照（MVCC）导出，**备份期间不锁表**，业务可继续正常写入。
- **主从 3 步**：主库写 `binlog` → 从库 I/O 线程拉回写进 `relay log` → 从库 SQL 线程按顺序重放。

</details>

---

## 第 31 课：Redis 运维实操（安装、密码、内存与持久化） 【求职必学】

**本课目标**：会部署和保护 Redis，懂它为什么快、怎么和 Nginx/后端配合。

> **📌 2026-12 生态常识（面试加分！）**：Redis 最新稳定版已到 **Redis 8.12**（开源版采用 RSALv2 / SSPLv1 / AGPLv3 三协议）。由于许可证变化，越来越多云厂商和开源项目也在用 Linux 基金会旗下 BSD 协议的高性能兼容分支——**Valkey**（最新 **Valkey 9.2**），命令与客户端基本无缝兼容！

### 一、它和 MySQL 的区别是什么？
- **MySQL**（硬盘仓库）：容量大、持久化最稳、适合存订单/用户信息等核心账本。
- **Redis**（内存快取）：数据放内存里，读写比 MySQL 快几十上百倍，常用来存**热点数据缓存、登录 Session、限流计数器、验证码**。

### 二、安装与安全配置
```bash
# Linux（Ubuntu / Debian）
sudo apt install -y redis-server
sudo systemctl enable --now redis-server

# Linux（Rocky Linux / AlmaLinux / RHEL）
# sudo dnf install -y redis && sudo systemctl enable --now redis

# Mac（Homebrew）
# brew install redis && brew services start redis

# Windows：官方不直接维护原生 Windows Redis 包，推荐用 WSL 2 或 Docker（redis:8-alpine）！
```
打开 `/etc/redis/redis.conf` 检查 3 个关键安全项：
```text
bind 127.0.0.1 -::1         # 别写 0.0.0.0 对公网裸奔！
requirepass StrongRedis!26  # 必须设强密码！
maxmemory 256mb             # 限制最大内存，防止吃爆整台服务器
maxmemory-policy allkeys-lru # 内存满了自动淘汰最久没用的缓存
```
改完重启：`sudo systemctl restart redis-server`。

### 三、常用排查命令
```bash
redis-cli -a 'StrongRedis!26'
# 在交互界面里：
PING                        # 回 PONG 说明活着
SET site:name "my-shop" EX 60   # 存一个 60 秒自动过期的值
GET site:name
TTL site:name               # 还有几秒过期
INFO memory                 # 查看内存占用情况
INFO replication            # 查看主从状态
CONFIG GET dir              # 看数据文件存哪
```

### 四、面试必问：Redis 持久化 RDB vs AOF
Redis 数据在内存里，断电就没了，所以需要落盘保存：
- **RDB（快照）**：隔一段时间给整个内存“拍张照”存成 `.rdb` 文件。优点：体积小、恢复快；缺点：可能丢掉最后几分钟数据。
- **AOF（操作日记）**：把每一条写命令追加记进日记本。优点：最多丢 1 秒数据，更安全；缺点：文件相对大、恢复稍慢。
- **生产常用**：**两者都开（混合持久化）**，既保安全又恢复快。

> **和 Nginx 的黄金搭档**：后端集群（挂在 Nginx `upstream` 后面的 3 台服务器）把用户登录态 Session 统一放进 **Redis**，这样 Nginx 就能放心用普通轮询负载均衡，用户被分到哪台都能认出他！

### 五、高可用与排查常识（面试常问）
- **查大 Key**（防止单个超大 Key 阻塞单线程 Redis）：`redis-cli -a '密码' --bigkeys`。
- **热 Key**：瞬间几十万请求全打同一个 Key（如秒杀爆款商品）→ 可配合本地缓存 / Nginx `proxy_cache` / 分片分摊。
- **主从 vs 哨兵（Sentinel）vs 集群（Cluster）**：
  - **主从**：读写分离 + 备份，但主挂了需要手动切换。
  - **哨兵（Sentinel）**：在主从基础上加几个“裁判员”，主挂了**自动选新主并切换**（中小规模最稳）。
  - **集群（Cluster）**：把数据拆成 16384 个槽分给多组主从，**既高可用又能横向扩内存**。

### 动手小练习与面试自测
1. **动手练习**：启动 Redis 后执行 `SET k1 v1 EX 30`、`TTL k1`、`INFO memory`，确认密码验证生效。
2. **面试题**：Redis 的 RDB 和 AOF 有什么区别？为什么 Redis 绝不能无密码监听 `0.0.0.0:6379` 暴露公网？

<details>
<summary>💡 点我看参考答案</summary>

- **RDB vs AOF**：RDB 定期拍内存快照（恢复快、体积小、可能丢几分钟数据）；AOF 追加记录每条写命令（更安全、通常最多丢 1 秒、体积大恢复慢）；生产多开混合持久化。
- **暴露公网危险**：黑客会直接扫 6379 端口，删库勒索，甚至利用写文件功能往 `~/.ssh/authorized_keys` 注入公钥直接控制你的整台 Linux！

</details>

---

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

---

# 阶段八：现代工具、批量运维、云原生与求职冲刺（第 38~48 课）

> 最后一阶段把招聘 JD 里最常出现的大杀器补齐（Ansible、Git、Docker、Compose、云平台、毕业项目与求职攻略），并附上 4 门标有 `【高薪加分】` 的进阶选修课，帮你清楚知道“入门到哪算够，涨薪往哪走”。

## 第 38 课：Ansible 批量自动化运维入门 【求职必学】

**本课目标**：用一条命令同时管理 50 台服务器，告别一台一台 SSH 手敲！

Ansible 最大优点：**不用在目标服务器上装代理软件**，直接靠 SSH 就能干活！

### 一、安装与主机清单（`inventory.ini`）
```bash
# Linux（Ubuntu / Debian）
sudo apt install -y ansible
# Linux（Rocky Linux / AlmaLinux / RHEL）
# sudo dnf install -y epel-release && sudo dnf install -y ansible
# Mac（Homebrew）
# brew install ansible
# Windows：Ansible 控制端不支持原生 Windows，请直接在 WSL 2 的 Ubuntu 中安装运行！
```
```ini
[web_servers]
192.168.1.11 ansible_user=ops
192.168.1.12 ansible_user=ops
```
先用 Ad-hoc 临时命令批量测试连通性：
```bash
ansible -i inventory.ini web_servers -m ping
```

### 二、写第一个 Playbook（批量装 Nginx + 下发配置 + 校验重载）
保存为 `deploy_nginx.yml`：
```yaml
---
- name: 批量部署并配置 Nginx
  hosts: web_servers
  become: yes
  tasks:
    - name: 安装 Nginx
      apt:
        name: nginx
        state: present
        update_cache: yes

    - name: 分发站点配置并先做语法校验
      copy:
        src: ./demo.conf
        dest: /etc/nginx/conf.d/demo.conf
        mode: "0644"
        validate: "nginx -t -c /etc/nginx/nginx.conf"
      notify: Reload Nginx

    - name: 确保 Nginx 处于运行且开机自启状态
      service:
        name: nginx
        state: started
        enabled: yes

  handlers:
    - name: Reload Nginx
      service:
        name: nginx
        state: reloaded
```
执行：`ansible-playbook -i inventory.ini deploy_nginx.yml`（**幂等性**：重复执行 10 次也不会搞坏环境！）。

### 动手小练习与面试自测
1. **面试题**：Ansible 相比 SaltStack/手写 SSH 循环最大的优势是什么？什么叫 Playbook 的“幂等性”？上面例子里 `validate:` 和 `notify:` 各起什么作用？

<details>
<summary>💡 点我看参考答案</summary>

- **优势**：**Agentless（无代理）**，目标机只需有 SSH 和 Python，不用提前装客户端。
- **幂等性**：同一剧本跑 1 遍和跑 10 遍系统最终状态一致、不会重复追加或把配置搞坏；`validate:` 在覆盖配置前先跑 `nginx -t` 校验防炸线上；`notify:` 只有在配置文件**真发生变化**时才触发 Handler 平滑重载 Nginx！

</details>

---

## 第 39 课：Git 版本管理入门 【求职必学】

**本课目标**：把 Nginx 配置和脚本像代码一样管起来，改错了 1 秒后悔回滚。

### 一、先懂 3 个区域的“拍照”心智模型
把 Git 想象成游戏里的**存档点**：
1. **工作区**：你正在改文件的桌面。
2. **暂存区**（`git add`）：把确认要存档的文件放进“待拍照框”。
3. **本地仓库**（`git commit`）：按下快门，生成一条永久历史记录（带版本号和备注），以后随时能查谁改了哪一行、一秒退回昨天！

### 二、三平台安装与日常高频命令
```bash
# Linux（Ubuntu / Debian）：sudo apt install -y git
# Linux（Rocky / RHEL）：    sudo dnf install -y git
# Mac：                      xcode-select --install  （或 brew install git）
# Windows（PowerShell）：    winget install Git.Git   （跨平台推荐配：git config --global core.autocrlf input）

git config --global user.name "Your Name"
git config --global user.email "you@example.com"

# 1. 初始化仓库并提交第一次修改
cd /opt/nginx-configs
git init
git status
git add .
git commit -m "feat: 初始化生产 Nginx 配置与备份脚本"

# 2. 日常修改与看差异（比肉眼对比强一万倍！）
git diff
git log --oneline

# 3. 开新分支试改动，稳了再合并回 main
git checkout -b feat/add-rate-limit
# ...改完测试通过...
git checkout main
git merge feat/add-rate-limit

# 4. 改炸了想吃后悔药
git checkout -- demo.conf    # 撤销未提交的修改
git revert <commit_id>       # 安全撤销某次历史提交（生成一条反向提交，适合团队协作）

# 5. 推送到 GitHub / GitLab / Gitee
git remote add origin git@github.com:yourname/nginx-ops.git
git push -u origin main
```

### 三、千万别提交的敏感文件：`.gitignore`
在项目根目录放一个 `.gitignore`，**防止把密码、私钥、证书、大日志传上 GitHub！**
```text
.env
*.key
*.pem
*.log
backups/
```

### 动手小练习与面试自测
1. **动手练习**：在 `/tmp/git-lab` 初始化仓库，创建 `demo.conf` 提交一次；改一行后再用 `git diff` 看红绿对比；最后把 `.env` 写进 `.gitignore` 验证 `git status` 会忽略它。
2. **面试题**：团队协作已经推到远端的错误提交，应该用 `git revert` 还是 `git reset --hard` + 强推？为什么？

<details>
<summary>💡 点我看参考答案</summary>

- 优先用 **`git revert`**：它会新增一条“反向抵消提交”，保留完整历史记录，不会打乱同事本地的提交树；`reset --hard` 改写历史且强推容易丢同事代码。

</details>

---

## 第 40 课：Docker 容器入门 【求职必学】

**本课目标**：彻底解决“在我电脑上好好的，到服务器就报错”的千古难题。

### 一、大白话理解镜像与容器
- **镜像（Image）**：打包好的“软件集装箱模板”（包含程序 + 运行环境 + 依赖）。
- **容器（Container）**：用模板启动出来的“一个正在运行的独立小盒子”，秒级启动、彼此隔离。

### 二、三平台安装与用 Docker 规范跑起 Nginx
- **Linux（Ubuntu/Rocky）**：用官方脚本或包源安装 Docker Engine（`sudo usermod -aG docker $USER` 重新登录后即可免 `sudo`）。
- **Mac（M 芯片 / Intel）**：推荐 **OrbStack**（极轻省电）或 **Docker Desktop for Mac**。
- **Windows**：安装 **Docker Desktop for Windows**，勾选 **Use the WSL 2 based engine**。

```bash
# Linux / Mac / Windows WSL 2：-d 后台  -p 宿主机8080:容器80  -v 挂载本地配置（改配置不用进容器！）
docker run -d --name my-nginx \
  -p 8080:80 \
  -v $(pwd)/html:/usr/share/nginx/html:ro \
  -v $(pwd)/default.conf:/etc/nginx/conf.d/default.conf:ro \
  nginx:1.30.9-alpine

# Windows PowerShell 写法（注意用 ${PWD} 和反引号 ` 换行）：
# docker run -d --name my-nginx -p 8080:80 `
#   -v "${PWD}/html:/usr/share/nginx/html:ro" `
#   -v "${PWD}/default.conf:/etc/nginx/conf.d/default.conf:ro" `
#   nginx:1.30.9-alpine

# 日常管理必备 5 条
docker ps                       # 看正在跑的容器
docker logs -f my-nginx         # 实时看日志（官方镜像已把日志连到标准输出 stdout/stderr）
docker exec -it my-nginx sh     # 进入容器内部排查
docker exec my-nginx nginx -t   # 在容器外直接检查 Nginx 配置
docker exec my-nginx nginx -s reload
docker rm -f my-nginx           # 删除容器
```

### 三、生产必配大坑：防止 Docker 日志吃爆硬盘！
Docker 默认把容器日志写进 `json-file` **且永不限制大小**！线上跑半年，磁盘莫名 100% 满八成就是它。创建或编辑 `/etc/docker/daemon.json`：
```json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "50m",
    "max-file": "3"
  }
}
```
重启 Docker 生效（`sudo systemctl restart docker`），或在 `docker-compose.yml` 里给每个服务单独写 `logging:` 限制。

### 动手小练习与面试自测
1. **动手练习**：用 `docker run -d --name demo-web -p 8088:80 nginx:1.30.9-alpine` 跑起来，访问 `http://127.0.0.1:8088` 后再用 `docker logs demo-web` 看一眼刚才的访问记录，最后删掉容器。
2. **面试题**：容器删掉后再新建，为什么默认里面的数据会丢？怎么解决？Docker 镜像和容器的区别是什么？

<details>
<summary>💡 点我看参考答案</summary>

- **镜像 vs 容器**：镜像是只读的模板（好比安装包/菜谱），容器是镜像跑起来的隔离实例（好比按菜谱做出来的菜）。
- **防数据丢失**：容器可写层随删除而消失，必须用 **数据卷（Volume）或宿主机目录挂载（Bind Mount `-v`）** 把 MySQL 数据、配置文件等持久化到容器外面。

</details>

---

## 第 41 课：Dockerfile 与 Docker Compose 一键拉起全栈 【求职必学】

**本课目标**：换一台新电脑，一条命令拉起 **Nginx + 后端 + MySQL + Redis**！

### 一、前端多阶段构建 `Dockerfile`（体积从 1GB 缩到 25MB！）
```dockerfile
# 第 1 阶段：用 Node 打包前端静态文件
FROM node:26-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# 第 2 阶段：只把打包好的 dist/ 放进极轻量的 Nginx 镜像
FROM nginx:1.30.9-alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
```

### 二、`docker-compose.yml` 一键编排全栈项目
```yaml
services:
  nginx:
    image: nginx:1.30.9-alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx/conf.d:/etc/nginx/conf.d:ro
      - ./web:/usr/share/nginx/html:ro
    depends_on:
      - api
    restart: unless-stopped

  api:
    image: python:3.15-slim
    command: python -m http.server 8000
    restart: unless-stopped

  mysql:
    image: mysql:8.4
    environment:
      MYSQL_ROOT_PASSWORD: ${MYSQL_ROOT_PASSWORD:-ChangeMe_2026!}
      MYSQL_DATABASE: appdb
    volumes:
      - mysql_data:/var/lib/mysql    # 数据卷持久化，删容器数据不丢！
    restart: unless-stopped

  redis:
    image: redis:8-alpine
    command: redis-server --requirepass "${REDIS_PASSWORD:-ChangeRedis_2026!}" --appendonly yes
    volumes:
      - redis_data:/data
    restart: unless-stopped

volumes:
  mysql_data:
  redis_data:
```
一键启动与查看：
```bash
docker compose up -d
docker compose ps
docker compose logs -f nginx
```
> 在 Docker Compose 内部网络里，**直接用服务名当主机名**！所以 Nginx 配置里直接写 `proxy_pass http://api:8000;` 就行，完全不用记容器 IP！

### 动手小练习与面试自测
1. **动手练习**：记住 `docker compose up -d`、`ps`、`logs -f`、`down` 四连；特别注意 **`down -v` 会把持久化数据卷一起删掉，生产严禁乱敲！**
2. **面试题**：前端 Dockerfile 为什么要做“多阶段构建（Multi-stage build）”？

<details>
<summary>💡 点我看参考答案</summary>

- 第 1 阶段用 Node 镜像打包生成纯静态 `dist/`；第 2 阶段只把 `dist/` 拷进极小的 `nginx:alpine` 镜像。这样把几百 MB 的 Node 和 `node_modules` 全部甩掉，镜像体积大幅缩小（通常 1GB → 25~50MB），拉取更快、漏洞攻击面也更小！

</details>

---

## 第 42 课：CI/CD 自动化部署入门 【高薪加分】

**本课目标**：理解“改一行代码提交 Git → 自动测试、检查、发布上线”的现代化流水线。

### 一、先用大白话分清 CI 和 CD
- **CI（持续集成）**：每次大家提交代码，自动跑语法校验（比如 `nginx -t`）、单元测试、打包成 Docker 镜像——**把错误拦在合并前**。
- **CD（持续交付 / 持续部署）**：打包好的镜像自动发布到测试/生产环境，并跑一次健康检查；如果失败就自动回滚——**告别周五晚上手工传错文件**。

常见工具：**GitHub Actions**、**GitLab CI**（中小公司流行）、**Jenkins**（传统企业存量大）。

### 二、GitHub Actions 实战示例（`.github/workflows/deploy.yml`）
```yaml
name: Nginx Config Check
on:
  push:
    branches: [ main ]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - name: 校验 Nginx 配置语法
        run: |
          docker run --rm \
            -v "$PWD/nginx/conf.d:/etc/nginx/conf.d:ro" \
            nginx:1.30.9-alpine nginx -t
```
> **安全铁律**：SSH 私钥、服务器密码、云 API Token **绝对不能写死在 YAML 里**，要放进平台的 **Secrets / 加密变量** 里引用（如 `${{ secrets.SSH_PRIVATE_KEY }}`）。

### 动手小练习与面试自测
1. **面试题**：CI/CD 流水线发布 Nginx 或后端新版本时，怎么做“失败自动回滚”最稳妥？

<details>
<summary>💡 点我看参考答案</summary>

- 用带版本号/Git Commit 标签的 Docker 镜像（不要只覆写 `latest`）；发布后自动请求 `/health` 探测接口，若连续失败则一键切回上一个已验证通过的镜像标签；配置变更则在部署机先执行 `nginx -t`，不通过绝不 `reload`。

</details>

---

## 第 43 课：主流云平台“云上积木” 【求职必学】

**本课目标**：看懂阿里云/腾讯云/AWS 架构图里的缩写，知道云产品和自建 Nginx 的关系。

| 云产品缩写 | 大白话含义 | 和自建 Nginx 的关系 |
| :--- | :--- | :--- |
| **ECS / EC2** | 云服务器（租来的虚拟电脑） | 你的 Nginx、后端就跑在这上面 |
| **VPC** | 私有网络（公司专属隔离局域网） | 数据库放内网子网，不暴露公网 |
| **SLB / ALB / NLB** | 云端托管负载均衡 | 帮你省去自己搭 Keepalived，流量进来后常再转给后端 Nginx 或 K8s |
| **CDN** | 全球就近加速缓存节点 | 帮 Nginx 挡掉 80%+ 的图片/JS/视频流量 |
| **OSS / S3** | 对象存储（无限大的云盘） | 存用户上传的图片、视频、备份文件，别塞服务器硬盘 |

**现代公司标准架构图**：
```text
用户 → DNS → CDN（加速静态） → 云负载均衡 SLB/ALB（抗大流量/TLS） → Nginx/K8s 网关 → 后端集群 → MySQL/Redis/OSS
```
> **强烈建议**：花几十块钱体验 1 个月真实云服务器 + 便宜域名，亲手看一眼 `access.log` 里全世界的扫描器都在试探什么路径（如 `/.env`、`/wp-login.php`），安全感立刻飙升！

### 云上新人 3 个避坑常识
1. **防账单刺客**：按量付费的带宽、NAT 网关、云数据库忘了删会持续扣费！练手完记得彻底释放资源，并设好费用预警。
2. **CDN 缓存刷新**：把新网页发上去了但用户还看到旧图/旧页面，别只怀疑 Nginx——很可能是 **CDN 节点还缓存着旧版本**，去控制台执行“刷新预热”！
3. **安全组最小化**：不要图省事把所有端口 `0.0.0.0/0` 全放开；公网只开 `80/443`（和限制自己 IP 的 `22`）。

### 动手小练习与面试自测
1. **面试题**：用户上传的 10GB 视频和大批商品图片，应该存服务器本地硬盘还是 OSS/S3？为什么？

<details>
<summary>💡 点我看参考答案</summary>

- 存 **OSS/S3 对象存储**（配合 CDN 加速）：① 服务器本地盘容量有限、扩容贵且容易被塞爆；② 多台后端服务器共享同一份文件非常方便；③ 持久性极高且带宽费用远比直接走 ECS 出网便宜。

</details>

---

## 第 44 课：Python 运维自动化入门 【高薪加分】

**本课目标**：知道什么时候该用 Python 代替 Shell，并能看懂一个简单的巡检告警脚本。

- **Shell**：粘合 Linux 命令、简单备份/日志统计，写起来最快（50 行以内首选）。
- **Python**：解析复杂 JSON、调飞书/钉钉/云厂商 API、做巡检报表和并发探测（逻辑复杂时完胜 Shell）。
- **三平台安装与运行**：Linux（`sudo apt/dnf install -y python3`，运行 `python3 script.py`）；Mac（`brew install python`，运行 `python3 script.py`）；Windows（`winget install Python.Python.3.15` 或官网安装时勾选 Add to PATH，运行 `py script.py` 或 `python script.py`）。

网站健康探测 + 飞书/钉钉告警示例（`health_check.py`）：
```python
import urllib.request, json, sys

TARGET_URL = "https://example.com/health"
WEBHOOK_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/你的TOKEN"

def send_alert(msg: str):
    payload = json.dumps({"msg_type": "text", "content": {"text": msg}}).encode()
    req = urllib.request.Request(WEBHOOK_URL, data=payload, headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=5)

try:
    with urllib.request.urlopen(TARGET_URL, timeout=5) as resp:
        if resp.status != 200:
            send_alert(f"[告警] {TARGET_URL} 返回异常状态码: {resp.status}")
            sys.exit(1)
    print("OK")
except Exception as e:
    send_alert(f"[紧急告警] {TARGET_URL} 访问失败: {e}")
    sys.exit(1)
```

### 动手小练习与面试自测
1. **面试题**：什么时候用 Shell、什么时候改用 Python？

<details>
<summary>💡 点我看参考答案</summary>

- 50 行以内、以粘合系统命令为主（打包、备份、`grep/awk` 统计）用 **Shell** 最快；需要解析复杂 JSON/YAML、调用 HTTP/云平台 API、做异常重试和并发巡检、或代码超过百行需要维护时用 **Python**。

</details>

---

## 第 45 课：OpenResty 与 Lua 动态网关入门 【高薪加分】

**本课目标**：了解大厂怎么在不 `reload` 的前提下实现动态路由、灰度发布和复杂防刷。

### 一、为什么普通 Nginx 满足不了超大厂？
- 改一次黑名单、加一条灰度规则就要改 `nginx.conf` 然后 `reload`——如果一秒钟变化几十次，或者后面挂着上千个动态域名，频繁 `reload` 会耗光内存！
- **OpenResty** = **Nginx + LuaJIT 引擎** + 丰富的非阻塞扩展库（`lua-resty-redis`、`lua-resty-http`、`lua-resty-upstream-healthcheck` 等），让你能用轻巧的 **Lua 脚本**直接插进 Nginx 的请求生命周期里干活，**性能几乎不掉**！
- **三平台快速体验**：Linux（按官网 `openresty.org` 添加官方源安装）；Mac（`brew install openresty/brew/openresty`）；Windows（官网下载 `.zip` 或**三平台通用 Docker 一行启动**：`docker run --rm -p 8080:80 openresty/openresty:alpine`）。

### 二、典型实战场景 1：极简动态回应
```nginx
location /hello-lua {
    default_type text/plain;
    content_by_lua_block {
        ngx.say("Hello from OpenResty! 客户端IP: ", ngx.var.remote_addr)
    }
}
```

### 三、典型实战场景 2：查 Redis 动态黑名单（不用 `reload`！）
```nginx
location /api/ {
    access_by_lua_block {
        local redis = require "resty.redis"
        local red = redis:new()
        red:set_timeout(200)
        local ok = red:connect("127.0.0.1", 6379)
        if ok then
            -- 生产环境记得 auth 与 keepalive 连接池！
            local banned = red:get("ban:" .. ngx.var.remote_addr)
            red:set_keepalive(10000, 100)
            if banned and banned ~= ngx.null then
                return ngx.exit(403)
            end
        end
    }
    proxy_pass http://app_cluster;
}
```
> 灰度发布（金丝雀切流）也是同样思路：在 `access_by_lua_block` 或 `balancer_by_lua_block` 里看 Cookie / Header（例如 `X-Canary: 1`），把 5% 流量切给新版本后端，没报错再全量放开！
> 延伸生态：基于 OpenResty 的著名开源 API 网关有 **APISIX** 和 **Kong**。

### 动手小练习与面试自测
1. **面试题**：OpenResty 相比原版 Nginx 解决了哪类痛点？举 2 个真实场景。

<details>
<summary>💡 点我看参考答案</summary>

- 解决了**高频动态规则变动需要频繁 `reload`** 的痛点，并赋予网关实时编程能力。常见场景：① 动态 IP 黑名单/风控限流；② 按 Cookie/Header/地域做灰度发布；③ 网关统一鉴权与主动健康检查。

</details>

---

## 第 46 课：Kubernetes（K8s）与 Gateway API / Ingress 入口网关入门 【高薪加分】

**本课目标**：看懂大公司里 Nginx 与现代 K8s 入口网关是怎么演进的。

> **🚨 2026 重大行业变化（面试超高频！）**：Kubernetes 官方维护的 **`ingress-nginx` 已于 2026 年 3 月正式退役并归档**，不再提供任何安全补丁！传统 `Ingress` API 本身冻结不再加新功能，**新项目全面转向新一代 `Gateway API`**（存量集群可用 `ingress2gateway` 辅助迁移，或改用仍在维护的控制器如 **Traefik、HAProxy、F5 NGINX Ingress Controller**）。
>
> **三平台本地玩 K8s 最省事方式**：**Linux** 装 `kubectl` + `kind` 或 `minikube`；**Mac** 直接在 **OrbStack** 设置里一键开启 Kubernetes（或 `brew install kubectl kind`）；**Windows** 在 **Docker Desktop** 设置里勾选 **Enable Kubernetes**（或在 WSL 2 里装 `kind`）。

- **为什么有 K8s？**：当公司有几百台服务器、几千个 Docker 容器时，手动管理谁挂了重启、谁忙了扩容根本管不过来——K8s 就是“容器大管家”。
- **必须认识的 4 个核心词**：
  - **Pod**：K8s 调度的最小单位（里面通常跑 1 个业务容器）。
  - **Deployment**：负责管 Pod 的副本数（比如永远保持 3 份，挂了自动补 1 份）。
  - **Service**：给一组会随时换 IP 的 Pod 提供一个固定内网入口。
  - **Gateway API / Ingress**：**集群的总大门！** 现代主流用 **Gateway API**（常用实现：**Envoy Gateway**、**Cilium Gateway**、**kgateway**、Kong 等），把角色和路由拆分得更安全清晰：
    ```yaml
    apiVersion: gateway.networking.k8s.io/v1
    kind: HTTPRoute
    metadata:
      name: shop-route
    spec:
      parentRefs:
        - name: main-gateway
      hostnames: ["shop.example.com"]
      rules:
        - matches:
            - path: { type: PathPrefix, value: /api }
          backendRefs:
            - name: api-svc
              port: 8080
    ```
  *(你依然会在老公司看到传统 `kind: Ingress` YAML——结构类似，只是注意别在新项目里继续选已退役的社区版 `ingress-nginx`！)*

### 动手小练习与面试自测
1. **面试题**：在现代 K8s 里，一个外部用户访问 `https://shop.example.com/api`，请求经过哪几层到达业务容器？如果面试官问“为什么新项目不再用社区版 `ingress-nginx`”，你怎么答？

<details>
<summary>💡 点我看参考答案</summary>

- **经典链路**：外部用户 → 云 LB → **Gateway API 控制器（如 Envoy Gateway / Cilium Gateway，或仍在维护的 Ingress 控制器）**（按域名/路径路由） → **Service**（固定虚拟内网入口，负载均衡） → **Pod**（真正运行业务代码的容器）。
- **为何不再用 `ingress-nginx`**：社区版 `ingress-nginx` 已于 **2026 年 3 月正式退役归档**、停止安全补丁（长期维护人力不足 + snippet 注解存在安全隐患）；新项目建议直接上 **Gateway API**，老项目可用 `ingress2gateway` 逐步迁移或切换到 Traefik / HAProxy / F5 NGINX Ingress Controller。

</details>

---

## 第 47 课：运维规范与毕业大项目 【求职必学】

**本课目标**：养成让面试官放心的“专业规范”，亲手做出能写进简历的项目！

### 一、改变职场评价的 4 条黄金规范（变更与回滚）
1. **改前必备份**：改任何线上配置前 `cp demo.conf demo.conf.bak.$(date +%F)`（或靠 Git 管理）。
2. **先测试再上线**：先在测试环境验 → `nginx -t` → `nginx -s reload`（避开业务高峰期）。
3. **随时能回滚**：任何变更必须提前写好“出事了 1 分钟怎么退回旧版本”。
4. **事后必复盘**（模板可直接套用）：`故障时间与影响范围 → 现象 → 根因定位 → 应急恢复过程 → 长期改进措施（如加监控/加限流）`。

### 二、毕业大项目：《高可用全栈 Web 平台运维部署》
把前面 46 课串起来，在自己机器或云服务器上完整落地并写一份带架构图的 README 文档：
1. **架构**：Nginx 统一入口（HTTPS + HTTP/2 + 动静分离 + 压缩）→ 2 个后端容器负载均衡 → MySQL 8.4 LTS + Redis 8（数据卷持久化）。
2. **安全与稳定**：限流防刷（`429`）、隐藏版本、防敏感文件泄露、日志 JSON 化 + `logrotate`。
3. **自动化与监控**：Git 管理配置 + `crontab` 自动备份脚本 + Docker Compose 一键启动 + Prometheus/Grafana/Alertmanager 监控告警面板。
4. **压测与演练**：用 `wrk` 跑出调优前后 QPS 对比截图；故意关掉 1 个后端容器验证无缝故障转移；演练 1 次 `mysqldump` 备份与完整恢复。

> 做完这个项目，你的简历就不再是“会装 Nginx”，而是**“独立设计、部署、调优并监控了一套高可用 Web 架构”**！

### 三、已附赠可运行毕业项目模板！
在本教程同级目录下已经为你准备好了 **`graduation-project/`** 练习模板（包含 `docker-compose.yml`、生产风 `nginx.conf`/`app.conf`、双后端测试 API、前端互动测试页、Prometheus + Alertmanager 规则 + Grafana、以及双平台自动备份脚本 `scripts/backup.sh` 与 Windows 原生 `scripts/backup.ps1`）：
1. 复制 `.env.example` 为 `.env` 并改掉默认密码（首次启动前可先跑 `docker compose config` 校验编排文件）。
2. 执行 `docker compose up -d` 一键拉起全套平台。
3. 按照 `graduation-project/README.md` 完成 **负载均衡验证 → 停机容错演练 → 限流 429 测试 → `wrk` 压测 → 监控大屏 → `mysqldump` 备份恢复**！

### 动手小练习与面试自测
1. **动手练习**：完整跑通一次 `graduation-project/`，并把你亲手测得的 1 张 Grafana 截图和 1 组压测对比数字记进你的项目笔记里。
2. **面试题**：上线一次生产 Nginx 变更，你的完整标准流程（含回滚）是什么？

<details>
<summary>💡 点我看参考答案</summary>

- **标准 5 步**：① 提前写好变更说明与 1 分钟回滚步骤；② 备份旧配置（或 Git 留痕）；③ 在测试环境验证；④ 低峰期上线执行 `nginx -t` → `nginx -s reload` 并盯 `error.log` 和监控 5xx 曲线；⑤ 一旦异常立刻恢复旧配置 `reload` 回滚，事后写复盘改进措施。

</details>

---

## 第 48 课：全景报错排查与求职通关 【求职必学】

**本课目标**：遇到线上报错 10 秒理出排查路线，自信拿下初级运维/实施/应用运维 Offer！

### 一、Nginx 线上高频报错速查表（面试必背！）

| 现象 / 报错 | 最常见原因 | 排查第一步 |
| :--- | :--- | :--- |
| **`502 Bad Gateway`** | 后端没起、端口写错、后端崩溃、SELinux 拦截、PHP-FPM 挂了 | 看 `error.log` → `ss -tulnp` 查后端端口 → `curl` 直连后端 |
| **`504 Gateway Timeout`** | 后端处理太慢（慢 SQL/死锁）或 `proxy_read_timeout` 太短 | 看 `$upstream_response_time` → 查后端和数据库慢查询 |
| **`499 Client Closed`** | 后端太慢，用户不等了先关网页或重试 | 优化后端耗时 / 适当调客户端超时 |
| **`413 Request Entity Too Large`** | 上传文件超过 Nginx 默认 `1m` 限制 | 调大 `client_max_body_size` |
| **`403 Forbidden`** | 目录权限不足、缺 `index.html`、`deny all`、SELinux | 看 `error.log` → 查 `ls -ld` 目录每层权限 |
| **`404 Not Found`** | `root`/`alias` 路径拼错、文件不存在、SPA 路由刷新缺 `try_files` | 看 `error.log` 里 Nginx 实际去哪个路径找文件了 |
| **`too many open files`** | 并发连接数超过系统/Nginx 文件句柄上限 | 调大 `ulimit -n`、`worker_rlimit_nofile` 并 `reload` |
| **配置改了不生效** | 忘了 `reload`、改错文件（另有 `include` 覆盖）、浏览器强缓存 | `nginx -T` 看最终生效配置，用 `curl -I` 绕过浏览器缓存 |
| **HTTPS 报不安全** | 证书过期、域名不匹配、没用 `fullchain.pem`、系统时间不对 | `timedatectl` + `openssl s_client -connect 域名:443` |
| **AI/SSE 流式接口卡顿** | Nginx 默认响应缓冲攒满再吐字 | 对该接口加 `proxy_buffering off;` |
| **日志/限流全是一个 IP** | 前面有 CDN/云 SLB 未透传真实 IP | 配置 `set_real_ip_from` + `real_ip_header` |
| **后端莫名挂了无报错** | 内存耗尽触发内核 OOM Killer | 查 `dmesg -T | grep -i oom` |
| **Docker 跑久了磁盘满** | `json-file` 容器日志未设上限 | 配 `max-size` / `max-file` 并排查 `/var/lib/docker` |

### 二、高频面试 10 问精简答案
1. **正向代理 vs 反向代理？** → 正向替客户端请求别人（藏客户端）；反向替服务器接请求（藏后端）。
2. **`nginx -s reload` 为什么不中断业务？** → Master 读新配置校验通过后拉起新 Worker 接新连接，老 Worker 处理完手头请求再优雅退出。
3. **`root` 和 `alias` 区别？** → `root` 拼接路径，`alias` 替换路径（末尾斜杠必须一致防目录穿越）。
4. **`location` 优先级？** → `=` > `^~` > `~`/`~*`（按顺序） > 普通前缀（最长匹配）。
5. **负载均衡策略有哪些？** → 轮询、`weight`、`least_conn`、`ip_hash`、一致性哈希。
6. **怎么拿到访客真实 IP？** → 代理层传 `X-Real-IP` / `X-Forwarded-For`；经过多层代理/CDN 时配合 `set_real_ip_from` 与 `real_ip_header`。
7. **502 和 504 怎么区分排查？** → 502 是“连不上/后端异常断开”，504 是“连上了但等响应超时”。
8. **怎么防止线上日志打满硬盘？** → `logrotate` 每日切割压缩 + 定时保留策略 + Docker `max-size`/`max-file` + Alertmanager 磁盘 85% 告警。
9. **Zabbix 和 Prometheus 怎么选？** → 传统物理机/网络设备/老企业多用 Zabbix；云原生/容器/K8s/高维指标大屏首选 Prometheus + Grafana + Alertmanager。
10. **没碰过国产信创系统（麒麟/统信/openEuler）怎么办？** → 它们核心命令行/服务管理/`dnf` 或 `apt` 生态与主流 RHEL/Ubuntu 基本兼容，迁移上手成本很低，诚实说明并体现学习能力即可。

### 模拟面试通关自测
试着不看上面笔记，对着手机录音回答：“**线上突然大面积报 502，你从第 1 分钟到恢复业务，每一步怎么做？**”

<details>
<summary>💡 点我看参考答案</summary>

- **黄金 5 步回答框架**：① 先看监控/告警确认影响范围（全站还是单接口、是否刚发过版）；② 立刻看 Nginx **`error.log`** 确认具体原因（`Connection refused` / `reset by peer` / `SELinux`）；③ 若刚发版则**优先回滚止血**（先恢复业务再慢慢查根因！）；④ 排查后端进程状态（`ps`/`systemctl`/`docker ps`）、端口（`ss -tulnp`）、直连测试（`curl`）、系统资源与 **OOM**（`free -h`/`dmesg`）；⑤ 恢复后持续观察 5xx 曲线，事后补上复盘文档、健康检查或限流/告警规则防止复发。

</details>

### 三、简历写法 & 自我介绍模板
- **项目描述公式（动作 + 技术 + 量化结果）**：
  - ❌ 差：“学习了 Nginx 部署网站和负载均衡。”
  - ✅ 好：“基于 Docker Compose + Nginx 独立部署高可用前后端分离平台，配置 HTTPS（HTTP/2）、动静分离、Gzip 及 `proxy_cache`，结合限流与安全加固，接入 Prometheus + Grafana + Alertmanager 实现秒级故障告警；经 `wrk` 压测并调优 `keepalive` 与内核参数后，QPS 从 X 提升至 Y，完成 2 次故障切换与 `mysqldump` 恢复演练。”
- **60 秒自我介绍框架**：教育/转型背景（诚恳简短）→ 掌握的核心技能栈（Linux/网络/Nginx/MySQL/Docker/监控）→ 重点讲毕业项目解决的 1 个真实问题（如压测调优或模拟 502 排查）→ 表达严谨规范的回滚与文档习惯。
- **关于考证**：零基础没对口经历时，可考虑 **阿里云 ACP（云计算）**、**红帽 RHCSA** 或后续进阶 **CKA（K8s）** 作为过 HR 简历关的加分项；但**动手项目与排障思路永远比证书更重要**，别花大价钱买水证。

---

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
