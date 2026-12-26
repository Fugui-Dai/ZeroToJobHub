### 第 37 课：数据持久化：Volume 命名卷与 Bind Mount 绑定挂载
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**容器本身是个“用完即扔的酒店房间”，新产生的东西默认写进薄薄的临时可写层，退房（`docker rm`）就全清走了；挂载数据卷（Volume）就像接上自己的“外接硬盘”，换再多容器数据都稳稳在外面！**

#### 核心知识（大白话精讲）
Docker 提供 **3 种挂载方式**，现代官方文档更推荐用语义清晰的 **`--mount`** 参数（当然老写法 `-v` 也经常见）：

| 方式 | 长什么样 | 谁管宿主机位置 | 最适合干嘛 |
| :--- | :--- | :--- | :--- |
| **Named Volume（命名卷）** | `--mount type=volume,src=pgdata,dst=/var/lib/postgresql` | **Docker 全权托管**（通常在 `/var/lib/docker/volumes/`） | **生产数据库数据**（PG 18+/19 挂 `/var/lib/postgresql`，老版 PG ≤17 挂 `/var/lib/postgresql/data`！） |
| **Bind Mount（绑定挂载）** | `--mount type=bind,src=/opt/web,dst=/usr/share/nginx/html,readonly` | **你亲自指定宿主机绝对路径** | **本地开发挂代码热重载**、挂载 Nginx 配置文件（加 `readonly` 更安全！） |
| **`tmpfs`（内存盘）** | `--mount type=tmpfs,dst=/tmp` | 仅存在**内存**里，不落硬盘 | 临时缓存、不想留盘痕的敏感小文件（配合只读根文件系统超好用） |

**新手超容易懵的神奇现象（面试常考！）**：  
- 用 **Named Volume** 首次挂到一个**本来有默认文件**的容器目录（比如 `/usr/share/nginx/html`）时，如果卷是空的，Docker 会**贴心地把镜像里的默认文件先拷进卷里**！
- 用 **Bind Mount** 把宿主机一个**空文件夹**挂上去时，Docker **不会**拷贝，而是直接用空文件夹把容器里原来的文件**“盖住/隐藏”**！

#### 动手实操 / 真实示例
> **运行环境**：任意已装好 Docker 的终端。

```bash
# 1. 创建命名卷并查看
docker volume create my-web-data
docker volume ls

# 2. 用命名卷跑 Nginx，写个自定义文件，删掉容器再重建，验证数据还在！
docker run -d --name v-web -p 8083:80 \
  --mount type=volume,src=my-web-data,dst=/usr/share/nginx/html \
  nginx:1.30-alpine

docker exec v-web sh -c 'echo "<h1>删容器我也不丢！</h1>" > /usr/share/nginx/html/index.html'
curl -s http://127.0.0.1:8083

# 删掉旧容器，换一个新名字的新容器挂同一个卷！
docker rm -f v-web
docker run -d --name v-web-new -p 8083:80 \
  --mount type=volume,src=my-web-data,dst=/usr/share/nginx/html \
  nginx:1.30-alpine
curl -s http://127.0.0.1:8083    # 依然输出：<h1>删容器我也不丢！</h1>！

# 3. 绑定挂载 Bind Mount（挂载宿主机配置或静态页，加 readonly 防容器篡改）
mkdir -p ~/docker-site
echo "<h1>来自宿主机目录的页面</h1>" > ~/docker-site/index.html
docker run -d --name bind-web -p 8084:80 \
  --mount type=bind,src="$HOME/docker-site",dst=/usr/share/nginx/html,readonly \
  nginx:1.30-alpine
curl -s http://127.0.0.1:8084

# 4. 备份一个命名卷的标准姿势（用临时 alpine 容器把它打成 tar.gz！）
docker run --rm \
  --mount type=volume,src=my-web-data,dst=/source,readonly \
  --mount type=bind,src="$PWD",dst=/backup \
  alpine:3.25 tar -czf /backup/my-web-data.tar.gz -C /source .

# 清理演示资源
docker rm -f v-web-new bind-web
docker volume rm my-web-data
rm -f my-web-data.tar.gz
```

#### 新手最容易踩的坑
1. **用 `-v /host/empty:/etc/nginx/conf.d` 挂了个空目录**：结果容器里原本的 `default.conf` 瞬间被盖没了，Nginx 启动报错或直接找不到站点！
2. **用 `-v` 挂载不存在的单文件（比如 `-v ./nginx.conf:/etc/nginx/nginx.conf` 拼错了文件名）**：Docker 会自作聪明在宿主机帮你建一个名叫 `nginx.conf` 的**空文件夹**！导致容器报错 `Is a directory`！（用 `--mount type=bind` 会直接清晰报错提醒你源文件不存在，**这也是推荐 `--mount` 的原因**。）
3. **升级镜像版本后发现“怎么还是旧数据/旧静态文件”**：因为命名卷里还留着老版本拷进去的内容，升级数据库通常需要卷数据保留，但前端代码别盲目用 Named Volume 持久化！

#### 小练习与思考
1. 在上面 `bind-web` 运行时，尝试在宿主机直接修改 `~/docker-site/index.html` 的文字，不用重启容器再 `curl http://127.0.0.1:8084`，看看页面变了吗？
2. 如果容器内程序试图在加了 `readonly` 的挂载目录里新建文件，会发生什么？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 立刻就变了！Bind Mount 是宿主机和容器直接共享同一份目录，非常适合本地开发调试时实时生效。
2. 会报错 `Read-only file system`，有效防止了容器被攻破后篡改宿主机上的配置文件或静态资源。

</details>

---

### 第 38 课：Docker 网络基础
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**想让两个容器像邻居一样“直接叫名字聊天”，必须把它们拉进同一个“自定义微信群（自定义 `bridge` 网络）”；千万别记容器的 IP，因为重启就变！**

#### 核心知识（大白话精讲）
**Docker 的 4 种网络模式一张表秒懂**：

| 网络模式 | 人话类比 | 特点 & 适用场景 |
| :--- | :--- | :--- |
| **默认 `bridge`** | 陌生人大厅 | 默认连到 `docker0` 网桥，**不支持用容器名互访**（只能用易变的 IP），生产不推荐 |
| **自定义 `bridge`** | **私人小区/微信群（最推荐！）** | **内置 DNS 服务，容器之间直接用容器名互相访问！** 且天然隔离不同项目的容器 |
| **`host`** | 直接住客厅不用隔断 | 容器共用宿主机网络，没有端口映射开销（性能略高、端口直接占宿主机，仅 Linux 有效） |
| **`none`** | 拔掉网线的密室 | 完全断网，只留 `127.0.0.1`，适合跑离线敏感计算任务 |

**三个超容易混的端口概念**：
- **`EXPOSE 80`（写在 Dockerfile 里）**：**只是贴在门口的“使用说明贴纸”**，提醒看的人“我这程序听 80 端口”，**它并不会真正把端口开到宿主机上！**
- **`-p 8080:80`**：真正把宿主机所有网卡（`0.0.0.0:8080`）映射到容器的 `80` 端口。
- **`-p 127.0.0.1:3306:3306`**：**安全写法！** 只映射给宿主机本机自己连（比如开发机连数据库），外面网段谁都碰不到！

#### 动手实操 / 真实示例
> **运行环境**：任意已装好 Docker 的终端。

```bash
# 1. 创建一个自定义 bridge 网络
docker network create app-net
docker network ls

# 2. 把两个容器放进同一个 app-net！
docker run -d --name web-a --network app-net nginx:1.30-alpine

# 启动第二个临时容器，验证能否直接用名字 "web-a" 访问！
docker run --rm --network app-net alpine:3.25 sh -c \
  "ping -c 2 web-a && wget -qO- http://web-a | head -n 5"

# 3. 对比试验：不加 --network app-net（走默认 bridge），就找不到 "web-a"！
docker run --rm alpine:3.25 ping -c 2 web-a || echo "果然：默认网络无法按容器名解析！"

# 4. 查看这个自定义网络里住了哪些容器和各自的内网 IP
docker network inspect app-net --format '{{range .Containers}}{{.Name}} -> {{.IPv4Address}}{{"\n"}}{{end}}'

# 清理演示资源
docker rm -f web-a
docker network rm app-net
```

#### 新手最容易踩的坑
1. **在后端代码里写 `DB_HOST=127.0.0.1` 想连隔壁 MySQL 容器**：大错特错！**每个容器有自己独立的 `127.0.0.1`**，写它等于找后端容器自己！正确写法是把两个容器放同一自定义网络，然后写 **`DB_HOST=mysql`（数据库容器名/Compose 服务名）**。
2. **以为在 Dockerfile 写了 `EXPOSE 8000` 浏览器就能直接访问 `http://localhost:8000`**：运行 `docker run` 时还是必须加 `-p 8000:8000`！
3. **跑数据库时顺手 `-p 3306:3306` 暴露到公网**：就算服务器装了 `ufw` 防火墙，Docker 直接修改的 `iptables` 规则**会绕过 `ufw` 直接把 3306 暴露到公网！** 数据库要么根本不 `-p`（只走自定义内网给后端连），要么写 `-p 127.0.0.1:3306:3306`！

#### 小练习与思考
1. 如果你同时运行了“项目 A（`web-a` + `db-a`）”和“项目 B（`web-b` + `db-b`）”，应该建 1 个公共网络还是 2 个独立自定义网络？为什么？
2. 某后端容器连接同一网络里的 `nginx` 容器，应该连 `nginx` 的宿主机映射端口 `8080`，还是容器内部监听端口 `80`？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 建 **2 个独立自定义网络**（`proj-a-net` 和 `proj-b-net`）！这样项目 A 的网站即使被攻破，也碰不到项目 B 的数据库，实现最小隔离。
2. 连容器内部监听端口 **`80`**（即 `http://nginx:80`）！容器之间走的是 Docker 内网，根本不经过宿主机 `-p` 映射出来的 `8080` 端口。

</details>

---

### 第 39 课：Dockerfile 基础语法精讲
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**`Dockerfile` 就是一张写给 Docker 看的“自动打包菜谱”——每一行一条指令，按从上到下顺序做出一模一样的镜像。**

#### 核心知识（大白话精讲）
**12 个最常用指令速查表**：

| 指令 | 干嘛用 | 关键提醒 / 最佳实践 |
| :--- | :--- | :--- |
| **`FROM`** | 选底座系统（起点） | 锁具体版本，如 `python:3.14-slim` |
| **`WORKDIR`** | 切换工作目录（不存在会自动建） | 代替到处写 `RUN cd /app` |
| **`COPY`** | 把本地文件拷进镜像 | **首选！** 简单透明可控 |
| **`ADD`** | 拷贝加强版（会自动解压 `.tar` 或下 URL） | 只有真需要自动解压本地 tar 包才用，一般少用 |
| **`RUN`** | **构建镜像时**执行的命令（如装软件） | 只在 `docker build` 阶段跑一次 |
| **`ARG`** | **构建期**变量（如指定软件版本号） | 默认不会留在运行中的容器里 |
| **`ENV`** | **运行期**环境变量（容器启动后依然存在） | 禁写密码/API Key！ |
| **`USER`** | 切换运行身份（如 `USER appuser`） | **生产强烈建议用非 root 用户！** |
| **`EXPOSE`** | 声明程序打算监听哪个端口 | 仅文档说明，不会真开宿主机端口 |
| **`HEALTHCHECK`** | 教 Docker 定期敲门检查容器健不健康 | 配合编排工具感知假死 |
| **`CMD`** | 容器启动时的**默认命令** | `docker run 镜像 新命令` 会**覆盖**它 |
| **`ENTRYPOINT`** | 容器启动时的**固定主程序** | 更像把镜像变成“命令行工具”，新参数追加在后面 |

**超级重点（面试必考！）：`CMD` 的 Shell 格式 vs Exec 数组格式**：
- ❌ **Shell 格式**：`CMD python app.py` → Docker 会套一层 `/bin/sh -c "python app.py"`！导致 `sh` 变成 **PID 1**，收不到 `SIGTERM` 优雅停机信号（`docker stop` 傻等 10 秒强杀！）。
- ✅ **Exec JSON 数组格式（永远首选！）**：`CMD ["python", "app.py"]` → `python` 直接就是 **PID 1**，干净利落接收停机信号！（注意里面必须是**双引号 `"`**，不能是单引号。）

#### 动手实操 / 真实示例
> **运行环境**：任意已装好 Docker 的终端。

```bash
mkdir -p ~/df-lab && cd ~/df-lab

cat << 'EOF' > Dockerfile
FROM alpine:3.25

# 构建期参数（可通过 --build-arg APP_VER=2.0 覆盖）
ARG APP_VER=1.0
ENV APP_NAME="hello-docker" \
    APP_VERSION="${APP_VER}"

# 安装一个小工具并创建非 root 用户（生产好习惯）
RUN apk add --no-cache curl \
    && adduser -D -u 10001 appuser

WORKDIR /app
COPY hello.sh /app/hello.sh
RUN chmod +x /app/hello.sh && chown appuser:appuser /app/hello.sh

USER appuser
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=3s CMD exit 0

ENTRYPOINT ["/app/hello.sh"]
CMD ["世界"]
EOF

cat << 'EOF' > hello.sh
#!/bin/sh
echo "你好，${1}！我是 ${APP_NAME} v${APP_VERSION}，当前身份 UID=$(id -u)"
EOF

docker build -t hello-df:1.0 .
docker run --rm hello-df:1.0                 # 使用 CMD 默认参数：世界
docker run --rm hello-df:1.0 Docker          # 覆盖 CMD，参数追加给 ENTRYPOINT：Docker

# 用 docker history 看穿这个镜像是由哪几步一层层叠出来的！
docker history hello-df:1.0
```

#### 新手最容易踩的坑
1. **分不清 `RUN` 和 `CMD`**：`RUN` 是**做菜时**（`docker build`）执行的；`CMD` 是**端上桌开吃时**（`docker run`）执行的。把启动服务写成 `RUN python app.py`，构建就会永远卡死在那里！
2. **用 `RUN cd /app` 想改下一行的目录**：每个 `RUN` 都在独立子层跑完就结束，下一行目录又变回 `/` 了！切换工作目录永远用 **`WORKDIR /app`**。
3. **Exec 数组里用了单引号 `CMD ['python', 'app.py']`**：不是合法 JSON，Docker 会退回成 Shell 格式乱执行！必须用双引号 `"`。

#### 小练习与思考
1. 如果执行 `docker build --build-arg APP_VER=2.5 -t hello-df:2.5 .` 再运行它，输出的版本号会变成什么？
2. 解释为什么 `docker run --rm hello-df:1.0 id` 不会真的去运行系统的 `id` 命令，而是打印 `你好，id！...`？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 会输出 `v2.5`，因为 `ARG APP_VER` 在构建时被传给了 `ENV APP_VERSION`。
2. 因为 Dockerfile 使用了 **`ENTRYPOINT ["/app/hello.sh"]`**，你在镜像名后面传入的参数 `id` 不会替换 `ENTRYPOINT`，而是替换掉 `CMD`，作为 `$1` 参数传给了 `/app/hello.sh`！（只有加 `--entrypoint` 才能强行替换 ENTRYPOINT。）

</details>

---

### 第 40 课：镜像分层原理与构建缓存优化
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**Docker 镜像就像一份“千层饼”：每条指令叠一层，没变过的层直接从缓存秒拿！把“很少变的东西（装依赖）”放前面，“天天改的东西（业务代码）”放后面，构建速度能从 3 分钟飙到 3 秒！**

#### 核心知识（大白话精讲）
**1. 三个加速铁律**：
- **缓存失效规则**：从上往下查，**一旦某一行变了（比如某个被 `COPY` 的文件改了一个标点），这一行以及它下面的所有行缓存全部作废重跑！**
- **正确排序**：先 `COPY` 依赖清单（`requirements.txt` / `package.json`）→ `RUN` 安装依赖 → **最后**才 `COPY . .` 拷贝业务代码！这样平时改代码，装依赖那一步 100% 命中缓存（`CACHED`）！
- **合并 `RUN` 并在同一条 `RUN` 里清理缓存**：如果你第 1 行 `RUN apt install`，第 2 行 `RUN rm -rf /var/lib/apt/lists/*`，**第 1 层的垃圾已经焊死在底层删不掉了，镜像一点没变小！** 必须在**同一行**用 `&&` 连起来清理！

**2. 构建上下文（Build Context）与 `.dockerignore`**：  
当你敲 `docker build -t app:1 .` 时，结尾那个点 **`.`** 代表当前目录。Docker 会先把这个目录里**全部文件打包传给构建引擎**！如果里面躺着 500MB 的 `node_modules/`、`.git/` 或机密 `.env`，不仅构建慢到怀疑人生，**还会不小心把密码传进镜像！**  
解决办法：写一个 **`.dockerignore`** 文件（语法跟 `.gitignore` 一样）！

#### 动手实操 / 真实示例
> **模板对比**：反面教材 vs 正确写法 + 通用 `.dockerignore` 模板。

```dockerfile
# ❌ 反面教材：改一行 app.py 就要重新花 2 分钟下载所有 pip 依赖！
# FROM python:3.14-slim
# WORKDIR /app
# COPY . .
# RUN pip install -r requirements.txt

# ✅ 正确写法：先拷依赖清单并安装，最后再拷业务代码！
FROM python:3.14-slim
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 只要 requirements.txt 没变，下面这两行永远秒过缓存！
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 天天改的业务代码放最后
COPY . .
CMD ["python", "app.py"]
```

```text
# ===== 通用必写 .dockerignore 模板 =====
.git
.gitignore
.env
.env.*
!.env.example
node_modules
.venv
__pycache__
*.pyc
*.log
*.tar
dist
build
Dockerfile*
compose*.yaml
README.md
```

#### 新手最容易踩的坑
1. **写完 `RUN apt-get update` 单独一行，`RUN apt-get install ...` 另起一行**：以后新加一个软件包时，`update` 还是命中旧缓存，可能报 `404 Not Found` 装不上旧版包！**铁律：`apt-get update && apt-get install -y --no-install-recommends xxx && rm -rf /var/lib/apt/lists/*` 必须写在同一个 `RUN` 里！**
2. **忘了写 `.dockerignore` 把 `.git` 和 `.env` 顺手 `COPY . .` 进了镜像**：别人拉取镜像就能翻出你的全部源代码历史和数据库密码！
3. **在 `COPY` 之前忘了 `WORKDIR` 或搞错构建上下文路径**：记住 `COPY` 只能拷贝构建上下文 `.` **里面**的文件，写 `COPY ../shared .` 会报错越界。

#### 小练习与思考
1. 如果某个 Node.js 项目的 `Dockerfile` 里，`COPY . .` 写在 `RUN npm install` 的**前面**，请问每次前端改了一行按钮文字颜色，重新 `docker build` 会发生什么？怎么改？
2. 解释为什么 `RUN apt-get install ...` 和 `RUN rm -rf /var/lib/apt/lists/*` **分两行写**，镜像体积不会变小？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 改一行代码导致 `COPY . .` 那一层缓存失效，连带着后面的 `RUN npm install` 每次都要重新下载安装几百 MB 依赖！改法：先把 `COPY package*.json ./` 和 `RUN npm ci` 放前面，再 `COPY . .`。
2. 因为镜像分层是**只读叠加**的！第 1 行生成的层已经包含下载好的 apt 缓存文件，第 2 行只是在上层盖了一个“删除标记（whiteout）”，底层文件依然原封不动留在镜像体积里。必须写在同一条 `RUN` 里用 `&&` 清理！

</details>

---

### 第 41 课：实战：打包三类项目 + 多阶段构建瘦身
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**“多阶段构建（Multi-stage Build）”就像盖房子：施工队带着脚手架、水泥搅拌机（编译器/Node）干完活，最后只把干干净净的新房子（成品文件）搬进最终镜像，体积直接从 1GB 压到 20MB！**

#### 核心知识（大白话精讲）
**基础镜像瘦身阶梯对比**：

| 基础镜像 | 大概体积 | 带 Shell 吗 | 适用场景 & 注意 |
| :--- | :---: | :---: | :--- |
| **`debian` / `ubuntu`** | 80～120 MB+ | 有 bash | 兼容最强，调试方便 |
| **`debian-slim`** | 50～80 MB | 有 bash | Python/Node/Java 生产稳妥首选 |
| **`alpine`** | **~7 MB** | 只有 sh | Nginx/Go 首选；**坑：用 `musl` 而非标准 `glibc`，部分 Python C 扩展包可能装不上或变慢！** |
| **`distroless`** | 2～20 MB | **没有！** | Google 出品，连 shell/包管理器都没有，极难被攻击（排障需用第 53 课技巧） |
| **`scratch`** | **0 MB** | **没有！** | 纯空镜像，只适合静态编译的 Go/Rust 单二进制 |

#### 动手实操 / 真实示例
> **收藏级实战模板**：工作中 90% 的项目都可以直接照这 **3 份现代生产级 Dockerfile** 改！

**① 前端静态网站（Vue/React/Vite + Nginx 多阶段）**：
```dockerfile
# 第一阶段：施工队（装依赖 + 打包出 dist/）
FROM node:26-alpine AS builder
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

# 第二阶段：干净成品（只要 dist/ 丢给 Nginx，彻底丢掉 500MB 的 Node 和 node_modules！）
FROM nginx:1.30-alpine
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

**② Python 后端（FastAPI / Flask + `slim` + 非 root 用户）**：
```dockerfile
FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 建非 root 运行用户
RUN groupadd -r app && useradd -r -g app -u 10001 app

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=app:app . .
USER app
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**③ 编译型后端（Go 多阶段瘦身到 ~15MB；Java Spring Boot 类似用 Maven 阶段产出 `.jar` 拷进 `eclipse-temurin:25-jre-alpine`）**：
```dockerfile
FROM golang:1.26-alpine AS builder
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
# CGO_ENABLED=0 产出的静态二进制没有任何系统库依赖，-ldflags="-s -w" 去掉调试符号更小！
RUN CGO_ENABLED=0 GOOS=linux go build -ldflags="-s -w" -o /out/server .

FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=builder /out/server /server
EXPOSE 8080
USER nonroot:nonroot
ENTRYPOINT ["/server"]
```

#### 新手最容易踩的坑
1. **给 Nginx 的 `CMD` 忘了加 `-g "daemon off;"`**：Nginx 默认会跑到后台去，1 号进程一结束容器就立刻 `Exited (0)`！
2. **盲目把所有 Python 项目都塞进 `alpine`**：装 `numpy`、`pandas`、`psycopg2`、`cryptography` 时现场编译 C 代码直接报错或构建半小时。**Python 生产优先选 `python:3.14-slim`（或最新 `3.15-slim`）！**
3. **Go 二进制没加 `CGO_ENABLED=0` 就丢进 `alpine` 或 `scratch`**：运行立刻报错 `not found`（找不到动态库 glibc）。

#### 小练习与思考
1. 动手试试把第 20 课写好的 `~/web-demo/app.py` 用一个精简 Dockerfile（基于 `python:3.14-slim`、非 root 用户、Exec 格式 `CMD`）打包并运行在 `8085` 端口，用 `curl http://127.0.0.1:8085/health` 验证！
2. 解释在前端 Dockerfile 里，为什么最后镜像里**看不到 `node_modules` 和源码**？这对安全有什么好处？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 最小 Dockerfile 参考：
```dockerfile
FROM python:3.14-slim
RUN useradd -r -u 10001 app
WORKDIR /app
COPY --chown=app:app app.py .
USER app
EXPOSE 8000
CMD ["python", "app.py"]
```
运行：`docker build -t web-demo:1.0 ~/web-demo && docker run --rm -d --name wd -p 8085:8000 web-demo:1.0`。
2. 因为只有第二阶段 `FROM nginx:1.30-alpine` 才会成为最终镜像，第一阶段只拷贝了编译好的 `dist/` 成品过来。好处是：① 体积从近 1GB 骤降到约 50MB，拉取部署快十倍；② 不含编译器、源码和开发依赖，大幅缩小了黑客攻击面。

</details>

---

## 阶段七：Docker 工程化与多容器协作（第 42～46 课）

> **阶段目标**：告别几十行敲到手酸的 `docker run`！学会安全外置配置、用现代 Docker Compose V2 一键拉起前后端 + 数据库 + Redis 全家桶、搭建企业私有仓库 Harbor，并掌握 BuildKit 多架构打包。

### 第 42 课：配置外置与敏感信息保护
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**同一份镜像必须像“万能家电”一样，插到开发、测试、生产哪个环境插座（环境变量/`.env`）就能在哪个环境跑——绝对不能把密码烤进镜像馅儿里！**

#### 核心知识（大白话精讲）
著名的 **12-Factor App** 原则有一条核心铁律：**严格分离“构建制品”与“环境配置”**。
- **错的做法**：做 `myapp:dev`、`myapp:test`、`myapp:prod` 三个内容不一样的镜像，分别把对应数据库密码写进代码。
- **对的做法**：只构建 **1 份** `myapp:v1.2.3`，启动时通过 `-e` 或 `--env-file` 注入不同的 `DB_HOST`、`DB_PASS`、`APP_ENV`。

**为什么绝不能把密码写进 Dockerfile 的 `ARG`、`ENV` 或 `COPY .env`？**  
就算你下一行 `RUN rm .env`，**这个文件依然永久躺在上一层镜像里！** 任何人拿到镜像敲一句 `docker history` 或 `docker inspect`，你的数据库密码和阿里云密钥就会明文跳出来！

**`.env` + `.env.example` 黄金搭档**：
- **`.env`**：填真实密码，**必须写进 `.gitignore` 和 `.dockerignore`**，绝不进 Git、绝不进镜像！
- **`.env.example`**：放一份脱敏模板（如 `DB_PASS=change_me`），提交到 Git，方便队友知道需要配哪些变量。

#### 动手实操 / 真实示例
> **运行环境**：任意已装好 Docker 的终端。

```bash
mkdir -p ~/env-lab && cd ~/env-lab

# 1. 创建脱敏模板（可以安心提交进 Git）
cat << 'EOF' > .env.example
APP_ENV=dev
DB_HOST=postgres
DB_PASSWORD=please_change_me
EOF

# 2. 复制出真实环境文件并锁紧权限 600
cp .env.example .env
chmod 600 .env
# 用编辑器修改 .env 里的真实强密码

# 3. 启动容器时一次性注入
docker run --rm --env-file .env alpine:3.25 sh -c 'echo "环境=$APP_ENV, 数据库主机=$DB_HOST"'

# 4. 亲眼看看为什么 ENV 藏不住秘密！
docker run --rm -e SECRET_DEMO="dont-put-in-image" --name leak-test alpine:3.25 sleep 2 &
sleep 0.5
docker inspect --format '{{.Config.Env}}' leak-test
```

#### 新手最容易踩的坑
1. **在 `.env` 里写 `DB_PASS = 123`（加了空格）或给值随便加多余引号**：不同工具解析引号规则略有差异，一般写 `DB_PASS=123`（无空格、纯字符不乱加引号）。
2. **在公开 GitHub 搜到自己误传的 `.env`**：就算删了 commit 也要立刻**轮换（更换）所有泄露过的密码和 API Key**！
3. **以为 `ARG` 比 `ENV` 安全**：错！构建参数 `ARG` 一样可能留在 `docker history --no-trunc` 历史记录里。构建期真要传私钥或私有源 Token，必须用第 46 课的 **`--mount=type=secret`**！

#### 小练习与思考
1. 如果你把线上一个正在跑的容器的 `DB_PASSWORD` 放进 `.env`，别人能通过 `docker pull` 拿到这个镜像后看见你的密码吗？
2. 谁如果能执行宿主机上的 `docker inspect`，他能看到通过 `-e` 传入的密码吗？这提醒我们什么安全原则？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 看不到！因为 `.env` 是在**启动容器（运行期）**注入的，不在镜像本身里。
2. **能看到！** 所以能访问 Docker daemon 的权限非常敏感；对于更高安全级别的生产环境，会结合 Kubernetes Secret 静态加密或专业密钥管家（如 HashiCorp Vault / 云 KMS）以及 Docker Secrets 文件挂载（`/run/secrets/...`）。

</details>

---

### 第 43 课：Docker Compose 入门（现代 v5 标准）
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**当你有网站、接口、数据库、缓存 4 个容器时，把它们全写进一份 `compose.yaml` 清单里，以后只需要敲一句 `docker compose up -d`，全家桶全自动按规矩建网、建卷、启动！**

#### 核心知识（大白话精讲）
**一定要记住 2026 年现代标准（别再抄老博客！）**：
- **版本说明**：Docker 已跳过 v3/v4，从 v2 直接升到 **Compose v5（最新 `v5.8.1`）**，消除和老文件格式 `version: "3"` 的混淆！两者都遵循统一的 **Compose Specification**，老的 V2 YAML 直接兼容。
- **命令**：用 **`docker compose`**（中间是**空格**），**不再用**淘汰的老 `docker-compose`（带连字符）。
- **文件名**：优先叫 **`compose.yaml`**（老名 `docker-compose.yml` 仍兼容），**开头不用再写 `version: "3.8"`** 了（写了会弹废弃警告！）。
- **v5 新亮点**：内部构建已彻底交给 **Docker Bake**；新增 **`pre_start` 钩子**（初始化容器体验）和顶层 **`jobs:`**（直接在 Compose 里声明一次性/定时任务！），并提供官方 Go SDK。

**YAML 语法三条铁律（写错一个空格直接报错）**：
1. **只能用空格缩进**（统一 2 个空格），**绝对不能按 Tab 键！**
2. 冒号 `:` 后面**必须有一个空格**（如 `image: nginx:1.30-alpine`）。
3. 列表项用短横线加空格 `- `。

**`compose.yaml` 的三个核心区块**：
- **`services`**：要跑哪些容器（每个服务名自动就是 DNS 域名！）；
- **`volumes`**：声明需要持久化的命名卷；
- **`networks`**：声明网络（不写 Compose 也会贴心地为当前项目自动创建一个专属自定义网络！）。

#### 动手实操 / 真实示例
> **运行环境**：已装 Docker Engine / Docker Desktop（自带 Compose 插件，建议 `v5.x`；旧版 `v2.40+` 语法完全通用）。

```bash
docker compose version     # 确认显示 v5.x（旧环境 v2.x 也可通用！）

mkdir -p ~/compose-intro && cd ~/compose-intro
cat << 'EOF' > compose.yaml
services:
  web:
    image: nginx:1.30-alpine
    restart: unless-stopped
    ports:
      - "8080:80"
    depends_on:
      - cache

  cache:
    image: redis:8-alpine    # 开源平替也可选 valkey/valkey:9-alpine
    restart: unless-stopped
    command: ["redis-server", "--appendonly", "yes"]
    volumes:
      - redis_data:/data

volumes:
  redis_data:
EOF

# 常用 6 大命令（在 compose.yaml 所在目录执行）
docker compose config          # 先验证 YAML 语法对不对！（极推荐）
docker compose up -d           # 后台启动全部服务
docker compose ps              # 看每个服务的运行状态
docker compose logs -f web     # 盯某个服务日志（Ctrl+C 退出）
docker compose exec cache redis-cli ping   # 进容器执行命令，返回 PONG！
docker compose down            # 停止并删除容器和网络（✅ 命名卷 redis_data 稳稳保留！）
```

> **⚠️ 高危警告：`docker compose down` vs `docker compose down -v`**  
> 加了 **`-v`** 会把 **`volumes:` 里所有数据库命名卷连根删除！** 生产环境敲之前务必三思、再三思！

#### 新手最容易踩的坑
1. **在 YAML 里按了 Tab 键缩进**，或者冒号后面漏了空格：立刻跑 `docker compose config`，它会直接指明哪一行语法错了。
2. **改了 Dockerfile 代码后只跑 `docker compose up -d`**：Compose 发现镜像名已经存在，**不会重新打包**！必须加 **`--build`**：`docker compose up -d --build`。
3. **习惯性敲 `docker compose down -v` 重启服务**：结果把辛苦攒的测试/生产数据库全清空了！重启只用 `restart` 或 `down`（不带 `-v`）。

#### 小练习与思考
1. 在 `~/compose-intro` 里运行 `docker compose up -d`，用 `docker compose ps` 看它们自动起了什么容器名字？再用 `docker network ls` 看看 Compose 是不是偷偷建了一个项目专属网络？
2. 把 `compose.yaml` 里 `ports: - "8080:80"` 改成只允许本机访问的写法，该怎么写？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 默认按“目录名-服务名-1”命名（如 `compose-intro-web-1`），并且会自动建一个名为 `compose-intro_default` 的自定义 bridge 网络，所以 `web` 里可以直接通过名字 `cache` 访问 Redis！
2. 写成 `- "127.0.0.1:8080:80"` 即可。

</details>

---

### 第 44 课：Compose 实战：Nginx + API + 数据库 + Redis 全家桶与健康检查
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**光写 `depends_on: [db]` 只管“先按开关”，不管数据库是不是真准备好了！加上 `healthcheck` + `condition: service_healthy`，才能彻底告别“后端启动太快连不上数据库直接崩溃”的经典毛病。**

#### 核心知识（大白话精讲）
真实中小网站的经典四件套架构：
```text
用户浏览器 ──► Nginx (80/443 前台)
                 ├── 静态页直接返回
                 └── /api/ 反代给 ──► API 后端 (内部 8000，不暴露公网！)
                                        ├──► PostgreSQL / MySQL (内部 5432/3306，不暴露公网！)
                                        └──► Redis (内部 6379，不暴露公网！)
```
**三个生产级亮点**：
1. **只有 Nginx 对外映射端口！** API、数据库、Redis 全关在内网，外面黑客连门都摸不到！
2. **网络隔离**：Nginx 放 `frontend` 网络，数据库放 `backend` 网络，API 同时跨两个网络（Nginx 就算被黑也没法直连数据库！）。
3. **自动建表初始化**：PostgreSQL / MySQL 官方镜像在**首次启动（数据卷为空时）**会自动按字母顺序执行挂进 `/docker-entrypoint-initdb.d/` 的 `.sql` 或 `.sh` 脚本！

#### 动手实操 / 真实示例
> **完整可跑架构模板**：保存好下面这份 `compose.yaml`（这是第 79 课毕业项目 1 的核心骨架！）。

```yaml
services:
  nginx:
    image: nginx:1.30-alpine
    restart: unless-stopped
    ports:
      - "8080:80"
    volumes:
      - ./nginx/default.conf:/etc/nginx/conf.d/default.conf:ro
    depends_on:
      api:
        condition: service_healthy
    networks:
      - frontend

  api:
    build: ./api
    restart: unless-stopped
    env_file:
      - .env
    environment:
      DB_HOST: db
      REDIS_HOST: redis
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]
      interval: 10s
      timeout: 3s
      retries: 5
      start_period: 10s
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
    networks:
      - frontend
      - backend

  db:
    image: postgres:19-alpine
    restart: unless-stopped
    environment:
      POSTGRES_DB: ${POSTGRES_DB:-appdb}
      POSTGRES_USER: ${POSTGRES_USER:-appuser}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?请在 .env 中设置 POSTGRES_PASSWORD}
    volumes:
      # ⚠️ PostgreSQL 18+/19 重大变更：必须挂到 /var/lib/postgresql（不再是旧的 /var/lib/postgresql/data！）
      - pg_data:/var/lib/postgresql
      - ./db/init.sql:/docker-entrypoint-initdb.d/01_init.sql:ro
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER:-appuser} -d $${POSTGRES_DB:-appdb}"]
      interval: 5s
      timeout: 3s
      retries: 10
    networks:
      - backend

  redis:
    image: redis:8-alpine      # 也可用完全开源兼容的 valkey/valkey:9-alpine
    restart: unless-stopped
    command: ["redis-server", "--appendonly", "yes", "--requirepass", "${REDIS_PASSWORD:?请设置 REDIS_PASSWORD}", "--maxmemory", "256mb", "--maxmemory-policy", "allkeys-lru"]
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD-SHELL", "REDISCLI_AUTH=\"${REDIS_PASSWORD}\" redis-cli ping | grep -q PONG"]
      interval: 5s
      timeout: 3s
      retries: 5
    networks:
      - backend

networks:
  frontend:
  backend:
    internal: true    # 连数据库的内网干脆断掉外网出口，安全拉满！

volumes:
  pg_data:
  redis_data:
```

> **亮点语法解释**：`${POSTGRES_PASSWORD:?报错提示}` —— 如果忘记在 `.env` 里配密码，Compose 会直接拒绝启动并打印中文提醒，绝不让你拿空密码或弱默认密码上线！  
> **双美元符 `$$`**：告诉 Compose 不要在解析 YAML 时提前替换，留到容器里的 shell 执行时再取环境变量。

#### 新手最容易踩的坑
1. **改了 `./db/init.sql` 重启发现没重新执行**：因为 `/docker-entrypoint-initdb.d/` **只在数据卷为空的第一次启动执行一次！**（防止每次重启把生产数据覆盖。）想改表结构请走数据库迁移工具（或测试环境清理卷重建）。
2. **`healthcheck` 里用了 `curl`，但 `alpine` / `slim` 镜像根本没装 `curl`**：导致容器永远卡在 `unhealthy`！Python 镜像直接用标准库 `urllib` 探测，或提前确认命令存在。
3. **忘记配置 `nginx` 里 `proxy_pass http://api:8000;`**：注意用服务名 `api` 而不是 `127.0.0.1`！

#### 小练习与思考
1. 在上面的架构里，黑客即使攻破了暴露在公网的 `nginx` 容器，他能直接扫描或连接到 `db` 吗？为什么？
2. 如果你给 `compose.yaml` 新增了 `api` 的环境检查 `env_file`，却忘了把 `.env` 建好，直接运行 `docker compose up -d` 会出现什么情况？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 不能直接连到！因为 `nginx` 只在 `frontend` 网络，而 `db` 只在 `backend` 网络，且没有映射宿主机端口，网络层直接隔离开（只能通过 `api` 接口间接访问）。
2. 会报错提醒找不到 `.env` 文件，并且因为密码变量写了 `:?` 必填保护，即使跳过 `env_file` 也会阻止空密码启动。

</details>

---

### 第 45 课：Compose 进阶与私有镜像仓库 Harbor
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**公司代码绝不能传到公开的 Docker Hub——企业会把私有镜像放进自家仓库 **Harbor**，再配合多份 Compose 叠加文件，干净利落管理开发、测试、生产三套环境。**

#### 核心知识（大白话精讲）
**1. Compose 进阶 3 招**：
- **多文件覆盖（Override）**：公共部分写 `compose.yaml`；本地开发专属（挂代码、开调试端口）写 `compose.override.yaml`（Compose 会自动合并！）；生产覆盖（资源限制、日志轮转、拉镜像不现场 build）写 `compose.prod.yaml`，用 `-f` 显式叠加：
  `docker compose -f compose.yaml -f compose.prod.yaml up -d`
- **`profiles` 按需启动**：把可选工具（比如数据库管理网页 pgAdmin、监控组件）贴上 `profiles: ["tools"]`，平时启动不拖慢机器，需要时加 `--profile tools` 才拉起！
- **`compose watch`（开发神器）**：改本地代码自动热同步进容器或触发重建，告别手动重启。

**2. 私有镜像仓库：轻量 Registry vs 企业级 Harbor**：
- **官方 `registry:3`（CNCF 托管，取代老旧 `registry:2`）**：一个轻量小容器，几行就能跑起来存镜像，但没有漂亮网页、权限细分和漏洞扫描。*注意*：v3 默认配置路径改为 `/etc/distribution/config.yml`，内置 OpenTelemetry 追踪（单机无 Collector 时设 `OTEL_TRACES_EXPORTER=none` 避免报错日志）。
- **Harbor（CNCF 毕业的企业标准！）**：自带中文/英文 Web 控制台，支持**项目隔离、RBAC 角色权限、LDAP/SSO 对接、集成 Trivy 自动漏洞扫描、镜像签名校验、主从复制（多机房同步）、定期清理过期镜像（GC 垃圾回收）**！

**3. 企业镜像打标规范**：
```text
harbor.company.com/shop/order-api:v1.4.2-a8f3c2d
      仓库地址       项目  镜像名    语义版本 + Git Commit 短 SHA
```
这样出了事故一秒钟就能查到：**线上跑的到底是哪一次代码提交打出来的包！**

#### 动手实操 / 真实示例
> **配置片段**：`compose.prod.yaml` 生产覆盖示例 + `profiles` 用法。

```yaml
# compose.prod.yaml（与 compose.yaml 叠加使用）
services:
  api:
    image: harbor.company.com/shop/order-api:${APP_TAG:?请指定 APP_TAG}
    # 生产直接拉仓库里的镜像，不要在生产机现 build！
    build: !reset null
    deploy:
      resources:
        limits:
          cpus: "1.0"
          memory: 512M
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"

  # 按需启动的调试工具：平时 up -d 不会启动它！
  # ⚠️ 安全提醒：Adminer 旧版曾于 2026-12 披露高危未授权 RCE（CVSS 9.8），请确认所用镜像含上游 6.3.4+ 修复补丁，且严禁暴露公网（只绑 127.0.0.1 或经 VPN 访问）！
  adminer:
    image: adminer:5-standalone
    profiles: ["debug"]
    ports:
      - "127.0.0.1:8088:8080"
```

```bash
# 预览合并后的最终配置（排查多文件覆盖超好用！）
docker compose -f compose.yaml -f compose.prod.yaml config

# 登录私有仓库并推送带版本号和 Git SHA 的镜像
# SHA="$(git rev-parse --short HEAD)"
# docker login harbor.company.com
# docker build -t harbor.company.com/shop/order-api:v1.0.0-"${SHA}" .
# docker push harbor.company.com/shop/order-api:v1.0.0-"${SHA}"

# 仅在排查时临时启动 debug profile
# docker compose --profile debug up -d adminer
```

#### 新手最容易踩的坑
1. **在 Harbor 里删了旧镜像标签，硬盘空间却没变小**：Harbor 删标签只是标记“可删”，必须去系统管理里运行一次 **Garbage Collection（垃圾回收）** 才会真正释放硬盘！
2. **往生产机器传源码现场 `docker build`**：又慢又吃生产 CPU/内存，还可能导致同一版本在不同服务器构建出不同依赖。正解是：**CI 流水线构建一次推 Harbor → 生产只 `pull` 现成镜像！**
3. **忘了给 `compose.prod.yaml` 覆盖开发挂载**：把本地代码目录挂进生产容器可能直接覆盖掉镜像里的打包产物。

#### 小练习与思考
1. 如果你把线上镜像版本命名为 `v1.4.2-a8f3c2d`（含 Git SHA），突然线上出 Bug 需要查改动记录，你该拿哪个字符串去 Git 仓库查？
2. 为什么大公司都要求 Harbor 配置“镜像保留策略（比如只保留最近 20 个版本）”？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 拿 **`a8f3c2d`**！直接执行 `git show a8f3c2d` 就能精准定位是哪次提交的代码，零猜谜。
2. 每天几十个微服务的 CI/CD 不断推送新镜像，几个月就会把 Harbor 几 TB 硬盘塞爆！定期按规则清理 + GC 垃圾回收（同时保留正在运行的版本和正式 Release 标签）是运维日常标配。

</details>

---

### 第 46 课：现代 BuildKit 与多架构打包
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**苹果 M 芯片电脑是 `arm64`，大部分云服务器是 `amd64`——以前跨电脑打镜像一上服务器就报 `exec format error`！用现代 BuildKit + `buildx`，还能把依赖缓存提速 10 倍、构建期塞密钥不留层痕迹。**

#### 核心知识（大白话精讲）
**BuildKit** 是 Docker 现代默认的构建引擎（比老引擎更快、支持并发构建多阶段），有 **3 个必会的超强本领**：
1. **缓存挂载（`--mount=type=cache`）**：把 `/root/.cache/pip` 或 `/root/.npm` 变成跨构建共享的持久缓存！就算改了 `requirements.txt` 新增 1 个小包，之前下载过的 50 个大包也不用重新下！
2. **密钥挂载（`--mount=type=secret`）**：构建时需要私钥/私有包仓库 Token？临时以只读文件挂进 `/run/secrets/xxx`，用完立刻消失，**永远不会留在任何镜像层或 `docker history` 里！**
3. **多架构构建（`docker buildx`）**：一条命令同时产出 `linux/amd64`（Intel/AMD 服务器）和 `linux/arm64`（苹果 M 系列、阿里云倚天/AWS Graviton ARM 服务器），推到仓库变成一个**同名多架构清单（Manifest List）**，任何机器拉取都会自动拿到适合自己 CPU 的那一版！

#### 动手实操 / 真实示例
> **配置模板**：带 BuildKit 缓存挂载与构建期密钥挂载的现代 Dockerfile + `buildx` 命令。

```dockerfile
# syntax=docker/dockerfile:1
FROM python:3.14-slim
WORKDIR /app

COPY requirements.txt .
# 1. 缓存挂载：pip 下载缓存跨构建复用，增删一个包也能秒装！
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements.txt

# 2. 构建期密钥挂载（示例）：用完即走，绝对不留在镜像层里！
# RUN --mount=type=secret,id=pip_token \
#     PIP_TOKEN="$(cat /run/secrets/pip_token)" pip install ...

COPY . .
CMD ["python", "app.py"]
```

```bash
# 查看本机当前构建器与支持的平台架构
docker buildx ls

# 创建一个支持多架构的构建器（首次用执行一次即可）
docker buildx create --name multiarch --use --bootstrap

# 一次构建同时支持 amd64 和 arm64（--push 直接推仓库，因为本地镜像库默认存不了多架构清单）
# docker buildx build \
#   --platform linux/amd64,linux/arm64 \
#   --secret id=pip_token,env=PIP_TOKEN \
#   -t harbor.company.com/team/app:v1.0.0 \
#   --push .

# 如果只是在苹果 M 芯片 Mac 上临时打一个给 x86 云服务器用的单架构镜像：
# docker buildx build --platform linux/amd64 -t myrepo/app:v1.0.0 --load .
```

#### 新手最容易踩的坑
1. **在 M1/M2/M3/M4 Mac 上 `docker build` 完直接传到 Linux x86 服务器运行**：一启动就报错 **`exec /app/server: exec format error`**！记住：**跨 CPU 架构必须加 `--platform linux/amd64` 或用多架构构建！**
2. **用 `buildx build --platform linux/amd64,linux/arm64 --load` 报错**：老 Docker 存储后端不支持把多架构清单 `--load` 到本地，多架构通常直接 `--push` 到仓库（或启用 containerd 镜像存储）。
3. **忘了在缓存挂载时去掉 `--no-cache-dir`**：既然用了 `--mount=type=cache,target=/root/.cache/pip`，就别再传 `--no-cache-dir` 了，而且这个缓存目录本身并不会被打进最终镜像体积里！

#### 小练习与思考
1. 在你的终端运行 `docker buildx ls` 和 `uname -m`，确认你当前机器属于 `amd64 (x86_64)` 还是 `arm64 (aarch64)`。
2. 某同事抱怨：“我把私人 Git SSH Key 用 `COPY id_ed25519 /root/.ssh/` 拷进 Dockerfile 拉私有依赖，下一行立刻 `RUN rm -f /root/.ssh/id_ed25519`，应该安全了吧？”请指出他错在哪、该用什么现代特性替代？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. `x86_64` 对应 Docker 的 `linux/amd64`；`aarch64` / `arm64` 对应 `linux/arm64`。
2. 大错特错！镜像是只读叠层的，`COPY` 那一层里依然永久留着完整的私钥，下一行 `rm` 只是遮盖！正解是使用 BuildKit 的 **`--mount=type=secret`**（或拉 SSH 依赖用 **`--mount=type=ssh`**），私钥仅在执行该 `RUN` 的瞬间挂载，绝不写入任何镜像层。

</details>
