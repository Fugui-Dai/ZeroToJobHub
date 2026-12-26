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
