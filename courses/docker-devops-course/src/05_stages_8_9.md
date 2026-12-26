## 阶段八：Docker 精通——原理、坑点、安全与排障（第 47～53 课）

> **阶段目标**：彻底告别“只会敲常用命令的初级玩家”！看穿容器在 Linux 内核里的真实面貌，扛住深水区经典坑、安全防逃逸、漏洞扫描与线上故障排查，面试被深挖底层原理也能对答如流。

### 第 47 课：底层原理（上）：Namespace、Cgroups 与 containerd/runc/OCI
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**打破最大的误区：Docker 容器根本不是“轻量级虚拟机”！它在宿主机眼里就是一个被“隔离罩（Namespace）”蒙住眼睛、被“限额器（Cgroups）”锁住手脚的普通 Linux 进程！**

#### 核心知识（大白话精讲）
**1. 两大内核魔法（面试必考！）**：
- **Namespace（命名空间 = 隔离视野，制造“我独占一台机器”的错觉）**：

| Namespace | 隔离什么 | 效果举例 |
| :--- | :--- | :--- |
| **`PID`** | 进程编号 | 容器里 `ps` 只能看到自己，主进程以为自己是 PID 1 |
| **`NET`** | 网卡、IP、端口 | 每个容器有自己独立的 `127.0.0.1`、网卡和路由表 |
| **`MNT`** | 文件系统挂载点 | 容器以为 `/` 就是自己的根目录，看不到宿主机文件 |
| **`UTS`** | 主机名 | 容器有自己独立的 `hostname`（通常是容器 ID 短串） |
| **`IPC`** | 进程间通信 | 隔离共享内存和消息队列 |
| **`USER`** | 用户 UID/GID | 把容器里的 root（0）映射成宿主机上的普通用户（Rootless 核心！） |

- **Cgroups（Control Groups = 资源限额器，防止一个坏容器吃光整台机器）**：  
  限制某个容器最多用 **几个 CPU、多少 MB 内存、多快硬盘 IO**。现代 Linux（Ubuntu 24.04/26.04 LTS 等）已全面转向更统一的 **Cgroups v2**。

**2. 现代容器调用链（从敲回车到进程跑起来）**：
```text
docker CLI（你敲命令）
   │ REST API (/var/run/docker.sock)
   ▼
dockerd（Docker 守护进程：管镜像构建、网络、卷、Compose）
   │ gRPC
   ▼
containerd（高层容器运行时：拉镜像、管容器生命周期 —— K8s 也直接用它！）
   │
   ▼
containerd-shim（贴身小保姆：dockerd 重启了容器照样活着！）
   │ 按 OCI 规范调用
   ▼
runc（低层运行时：调 Linux 内核建 Namespace/Cgroups，启动进程后就退场）
   │
   ▼
真正的容器进程（在 Linux Kernel 上裸跑！）
```
- **OCI（开放容器倡议）**：统一规定了“镜像长什么样”和“容器怎么启动”的行业标准。只要遵守 OCI，Docker 打的镜像在 Podman、containerd、K8s 里全都能直接跑！

#### 动手实操 / 真实示例
> **运行环境**：**Linux 原生或云服务器**（验证“容器就是宿主机上的普通进程”！注：macOS 与 Windows 的 Docker Desktop 把容器跑在后台轻量 Linux 虚拟机里，本机终端直接敲 `ps`/`lsns` 看不到容器进程；Windows 用户请进 WSL2，macOS 用户建议在便宜云 Linux 测试机实操，前两步 `docker exec` 在三平台都通用）。

```bash
# 1. 启动一个只睡 300 秒的容器
docker run -d --name ns-demo alpine:3.25 sleep 300

# 2. 在容器内部看：sleep 的 PID 是 1！
docker exec ns-demo ps aux

# 3. 站在宿主机上看：它其实就是个普通的 sleep 进程，拥有一个真实的宿主机 PID！
HOST_PID=$(docker inspect --format '{{.State.Pid}}' ns-demo)
echo "宿主机上的真实 PID = $HOST_PID"
ps -o pid,ppid,user,cmd -p "$HOST_PID"

# 4. 用 lsns 一眼看穿它身上套着哪几个 Namespace 隔离罩！
sudo lsns -p "$HOST_PID"

# 清理
docker rm -f ns-demo
```

#### 新手最容易踩的坑
1. **面试说“Docker 自带一个精简版 Linux 内核”**：**大错特错！** 容器**共享宿主机内核**！这也是为什么不能直接用普通 Linux 容器去跑需要 Windows 内核的程序。
2. **以为 `dockerd` 重启或升级，正在跑的容器一定会挂**：多亏了 `containerd-shim` 接管父进程职责，开启 `live-restore` 时 `dockerd` 升级重启容器依然稳稳在线。
3. **误以为“Docker 和 K8s 是死对头，K8s 弃用了 Docker”**：准确说是 K8s 弃用了中间适配层 `dockershim`，直接对接下层的 **`containerd`**（符合 CRI/OCI）；但你用 `Dockerfile` 和 `docker build` 打出来的标准镜像，在 K8s 里**完全照常运行**！

#### 小练习与思考
1. 在宿主机上运行 `ps -ef | grep containerd-shim`，观察每一个运行中的容器是不是都有一个 `containerd-shim` 小保姆陪着它？
2. 面试官问：“容器隔离和虚拟机隔离最大的安全性区别是什么？”请用一句话答出核心。

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 会看到形如 `containerd-shim-runc-v2 -namespace moby -id ...` 的进程，每个运行中的容器对应一个 shim。
2. **核心区别在于内核共享**：虚拟机各自运行独立内核，隔离边界更硬；容器共享宿主机内核，一旦宿主机内核出现提权逃逸漏洞（且容器未加固），被攻破的容器理论上可能威胁到整台宿主机！

</details>

---

### 第 48 课：底层原理（下）：OverlayFS2 写时复制、`veth`/`docker0`/`iptables`
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**OverlayFS2 像几张透明玻璃片叠在一起（底层只读共享，改文件时先抄一张复印件到最上面那层再改）；`veth pair` 像一根双头虚拟网线，一头插容器里，一头插在宿主机叫 `docker0` 的交换机上！**

#### 核心知识（大白话精讲）
**1. OverlayFS2 存储驱动与写时复制（Copy-on-Write / CoW）**：  
你启动 100 个基于 `nginx:1.30-alpine` 的容器，硬盘上**不会**复制 100 份 Nginx！它把镜像层叠成 **4 个角色**：
- **`lowerdir`**：镜像的只读层（所有容器共享同一份，极省硬盘！）；
- **`upperdir`**：每个容器独有的薄薄“可写层”（新建、修改文件都落在这）；
- **`work`**：内核干活用的临时中转站；
- **`merged`**：容器里真正看到的“合体视角”。
- **CoW（写时复制）**：容器想修改 `lowerdir` 里的某个旧文件时，内核会先把整个文件**复制一份到 `upperdir`** 再改。**所以频繁修改大文件（如数据库）千万不能放可写层，否则既慢又把 `/var/lib/docker` 撑爆——必须挂 Volume！**

**2. 容器网络底层（为什么跨机容器默认不通？）**：
- **`docker0`**：宿主机内核里虚拟出来的“小交换机（Linux Bridge）”，默认网段类似 `172.17.0.1/16`。
- **`veth pair`**：永远成对出现的虚拟网线——一头叫 `eth0` 插在容器的网络命名空间里，另一头叫 `vethxxxx` 插在宿主机 `docker0` 上。
- **`iptables` / `nftables`**：
  - 容器访问百度：靠 **SNAT / MASQUERADE** 把容器私网 IP 改成宿主机 IP 发出去；
  - 外部访问 `-p 8080:80`：靠 **DNAT** 把发给宿主机 8080 的包精准改写目的地转进容器 `172.17.0.2:80`！
- **为什么两台不同服务器上的容器默认不能直通？** 因为每台宿主机各有一个独立的 `172.17.0.0/16`，互相不认识对方的路由（**K8s 靠 Flannel/Calico 等 Overlay/BGP CNI 网络插件解决这个问题！**）。

#### 动手实操 / 真实示例
> **运行环境**：**Linux 原生或云服务器**（直观查看真实网卡、网桥和容器存储层！注：macOS / Windows Docker Desktop 没有直接暴露在宿主机的 `docker0` 网桥，需通过 `-p` 端口映射访问容器，完整网桥实操建议在 Linux 测试机体验）。

```bash
docker run -d --name net-lab nginx:1.30-alpine

# 1. 在宿主机看 docker0 网桥和刚插上去的 veth 虚拟网线！
ip addr show docker0
ip link show master docker0

# 2. 看穿这个容器的 Overlay2 存储层路径（LowerDir / UpperDir / MergedDir）
docker inspect --format '{{json .GraphDriver.Data}}' net-lab

# 3. 看看 Docker 自动往宿主机 iptables 里写了什么转发规则
# sudo iptables -t nat -L DOCKER -n -v

# 清理
docker rm -f net-lab
```

#### 新手最容易踩的坑
1. **往容器可写层里疯狂写 100GB 业务数据或大日志**：不仅 CoW 开销拖慢 IO，容器一删数据全丢，还会迅速填满 `/var/lib/docker` 所在根分区！
2. **发现 `ufw` 禁了 `8080`，但 Docker `-p 8080:80` 外网照样能连！** 因为 Docker 直接在 `iptables` 的 `PREROUTING`/`DOCKER` 链做了 DNAT 转发，排在 `ufw` 默认拦截规则前面！**对策：内部端口写 `-p 127.0.0.1:8080:80`，或配置云安全组！**
3. **手动清空宿主机 `iptables` 规则把 Docker 网络弄瘫**：一旦误刷防火墙规则，通常需要重启 `docker` 服务让它重建规则（或配合 `DOCKER-USER` 链安全自定义规则）。

#### 小练习与思考
1. 在运行 `docker info | grep -iE "storage driver|overlay"` 后，看看你的 Docker 使用的是不是 `overlay2`（或新版 `overlayfs`）？
2. 当你在一台服务器上用 `docker run -d nginx` 开了 10 个 Nginx 容器，请问它们的镜像 `lowerdir` 是存了 10 份还是共享 1 份？修改其中一个容器的 `/etc/nginx/nginx.conf` 会影响另外 9 个吗？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 现代 Linux 默认通常都是 `overlay2`（或基于 containerd image store 的 `overlayfs`）。
2. **共享 1 份** `lowerdir`！修改其中一个容器的配置时，写时复制（CoW）会把它单独复制到该容器自己的 `upperdir` 里修改，完全不影响另外 9 个容器和底层镜像。

</details>

---

### 第 49 课：容器运行时深水区坑点
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**这一课全是用血泪换来的线上真坑：为什么 `docker stop` 总要傻等 10 秒？为什么退出码 `137` 是内存爆了？为什么容器里时间慢了 8 小时、挂出来的目录写不进去？**

#### 核心知识（大白话精讲）
**1. PID 1 与优雅停机（面试超高频！）**：  
在 Linux 里，**PID 1** 是全系统的老大，有两大特殊责任：**① 正确转发/响应停机信号（`SIGTERM`）；② 定期收养并清理死去的“僵尸子进程（Zombie）”！**  
很多新手在 Dockerfile 里写了 Shell 格式 `CMD python app.py`，结果 `/bin/sh` 占了 PID 1——`sh` 默认**不会把 `SIGTERM` 传给里面的 `python`**！所以每次 `docker stop` 都要干等满 10 秒钟，然后被 `SIGKILL (9)` 粗暴砍死，线上发版直接丢请求！  
- **解法**：① 用 **Exec 数组格式** `CMD ["python", "app.py"]`；② 若确实需要启动脚本，脚本最后一行写 **`exec python app.py`**（让 python 顶替 PID 1！）；③ 或运行加 **`--init`**（自动塞入极轻量的 `tini` 进程专管收割僵尸和转信号！）。

**2. 容器退出码破案速查表（贴工位旁边！）**：

| 退出码 | 含义 | 第一排查方向 |
| :---: | :--- | :--- |
| **`0`** | 正常退出 | 一次性任务完成，或主进程意外跑完了 |
| **`1` / `2`** | 程序自身报错退出 | 立刻看 `docker logs` |
| **`125` / `126` / `127`** | docker 参数错 / 命令无权限 / **命令找不到** | 检查拼写、`chmod +x`、换行符 CRLF |
| **`137`** | `128 + 9`（收到 **`SIGKILL`**） | **90% 是内存超限触发 `OOMKilled`！** 用 `docker inspect` 验证 `State.OOMKilled` |
| **`139`** | `128 + 11`（段错误 `SIGSEGV`） | 程序底层内存越界 / C 库不兼容 |
| **`143`** | `128 + 15`（收到 **`SIGTERM`**） | 正常被 `docker stop` 或 K8s 优雅停机 |

**3. 三个高频环境怪癖**：
- **时区差 8 小时**：镜像默认多为 UTC（世界标准时）。加 `-e TZ=Asia/Shanghai`（注意极简 `alpine` 镜像还要提前 `apk add --no-cache tzdata` 才认 `Asia/Shanghai`！）。
- **中文乱码**：日志/文件名变问号或报错 `UnicodeEncodeError`，设置 `LANG=C.UTF-8`。
- **宿主机与容器 UID/GID 权限打架**：容器里非 root 用户 `UID 10001` 试图往宿主机挂载目录 `/data`（主人是 root 或 UID 1000）写文件，立刻报 `Permission denied`！解法：在宿主机执行 `sudo chown -R 10001:10001 /data` 对齐编号，或启动时传 `--user $(id -u):$(id -g)`。

#### 动手实操 / 真实示例
> **运行环境**：任意已装好 Docker 的终端。亲手制造一次 **`137 (OOMKilled)`** 并验尸破案！

```bash
# 故意给容器只限 32MB 内存，然后用 Python 试图吃掉 100MB 内存！
docker run --name oom-demo --memory="32m" --memory-swap="32m" python:3.14-slim \
  python -c "a = 'x' * (100 * 1024 * 1024); print('没死')" || true

# 验尸！亲眼看到 OOMKilled=true 和 ExitCode=137！
docker inspect --format 'Status={{.State.Status}} ExitCode={{.State.ExitCode}} OOMKilled={{.State.OOMKilled}}' oom-demo

# 验证 --init 注入 tini 作为 PID 1
docker run --rm --init alpine:3.25 ps aux

# 清理
docker rm oom-demo
```

#### 新手最容易踩的坑
1. **看容器退出码 `137` 就猜肯定是 OOM**：也可能是你手动 `docker kill` 或停机等超 10 秒被 `SIGKILL` 了！**必须用 `docker inspect` 看 `OOMKilled` 字段是不是 `true` 才能实锤！**
2. **用 `alpine` 设了 `-e TZ=Asia/Shanghai` 发现时间没变**：因为 `alpine` 默认没装 `tzdata` 时区库，在 Dockerfile 里补 `apk add --no-cache tzdata` 即可。
3. **在启动脚本 `entrypoint.sh` 里直接写 `python app.py` 没加 `exec`**：导致 `bash` 稳坐 PID 1 吞掉了停机信号！改成 **`exec python app.py`**。

#### 小练习与思考
1. 跑完上面 `oom-demo` 实验后，你在 `docker inspect` 输出里看到 `ExitCode` 和 `OOMKilled` 分别是什么？
2. 解释为什么 **`137 = 128 + 9`**、**`143 = 128 + 15`**？如果你以后遇到退出码 `139`，它对应的是哪个编号的信号？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 会输出 `Status=exited ExitCode=137 OOMKilled=true`（若某些极简 WSL2 环境未启用 swap limit 统计，可尝试去掉 `--memory-swap` 观察内核限制日志）。
2. Linux 约定：进程被信号 `N` 杀掉时，退出码 = `128 + N`。所以 `9` = `SIGKILL`（137），`15` = `SIGTERM`（143），而 `139 - 128 = 11` 对应 **`SIGSEGV`（段错误，内存非法访问）**。

</details>

---

### 第 50 课：资源限制、日志治理与磁盘防爆
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**线上最惨的两个“慢刀子杀人”事故：一个没限内存的容器把整台宿主机拖到死机；一个默认无限增长的 `json-file` 日志悄悄吃光 500GB 硬盘！**

#### 核心知识（大白话精讲）
**1. 给容器套紧箍咒（CPU & 内存限制）**：
- 默认情况下，一个容器能吃光宿主机 **100% CPU 和全部内存**！
- **CPU**：`--cpus="1.5"` 表示最多使用 1.5 个核的计算时间。
- **内存**：`--memory="512m"` 硬限制（超过就 OOM 杀这个容器，保住宿主机和其他兄弟容器！）。通常把 `--memory-swap` 设成等于 `--memory` 以禁用 Swap 避免卡成幻灯片。
- **现代语言感知**：新版 Java (17/21/25 LTS) 和 Go (1.19+ 可配合 `GOMEMLIMIT`) 能自动读取容器 Cgroups 限制；老版 Java 必须小心别让 JVM 按宿主机总内存分配堆！

**2. 必须提前治好的头号爆盘杀手：Docker 默认日志！**  
Docker 默认用 `json-file` 驱动，**且默认不限制大小、不轮转！** 跑几个月的 `/var/lib/docker/containers/<ID>/<ID>-json.log` 涨到 80GB 瞬间打爆整台服务器！  
**铁律：每台装好 Docker 的新生产服务器，第一件事就是在 `/etc/docker/daemon.json` 里配好全局日志轮转！**

#### 动手实操 / 真实示例
> **运行环境**：全局日志配置模板 + 磁盘清理。Linux 生产服务器编辑 **`/etc/docker/daemon.json`**；**macOS / Windows（Docker Desktop）** 打开 **`Settings → Docker Engine`** 把下面 JSON 合并进去后点 `Apply & Restart` 即可！

```json
// /etc/docker/daemon.json（配置完需执行 sudo systemctl reload docker 或 restart docker；注意只影响之后新建的容器！）
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "20m",
    "max-file": "3"
  },
  "live-restore": true
}
```
> 上面配置的意思：每个容器最多保留 **3 份**日志文件，每份最大 **20MB**（总封顶 **60MB**，满了自动滚动覆盖最老的，再也别想撑爆磁盘！）。

```bash
# 1. 一秒查清 Docker 各部件到底吃了多少硬盘（镜像/容器/本地卷/构建缓存）
docker system df
docker system df -v | head -n 40

# 2. 安全清理命令（⚠️ 绝不盲敲带 --volumes 的 prune！）
docker image prune -f            # 仅清理没有名字的“悬空旧层 <none>”
docker builder prune -f          # 清理陈旧构建缓存（往往能腾出几十 GB！）
# docker container prune         # 清理已停止的容器（先 docker ps -a 确认没有还要恢复的！）

# ⚠️ 高危慎用：docker system prune -a --volumes（可能误删还没挂载的数据库卷和回滚镜像！）

# 3. 给单个容器临时设资源上限
docker run -d --name limited-web --cpus="0.5" --memory="128m" --memory-swap="128m" \
  --log-opt max-size=10m --log-opt max-file=2 nginx:1.30-alpine
docker rm -f limited-web
```

#### 新手最容易踩的坑
1. **改完 `/etc/docker/daemon.json` 以为旧容器也生效了**：全局日志轮转**只对之后新创建的容器生效**！旧容器必须重建，或者写进 `compose.yaml` 的 `logging:` 段。
2. **线上半夜爆盘，随手敲 `docker system prune -a --volumes`**：顺手把别人停下来维护的数据库容器和唯一一份数据卷给清空了！**永远先跑 `docker system df`，分项小心清理。**
3. **不设 `live-restore: true`**：重启 `docker` 守护进程时把所有业务容器全停了一遍。

#### 小练习与思考
1. 在你的环境跑一次 `docker system df`，看看镜像、容器、本地卷、Build Cache 哪一项占空间最大？
2. 如果你一台服务器上有 30 个容器，每个配了 `max-size: "50m"`、`max-file: "5"`，请问这些容器的 Docker 标准输出日志最多一共占多少硬盘？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 平时练多了 Dockerfile 的机器，往往是 **`Build Cache`** 和 **`Images`** 占用最大，跑 `docker builder prune` 常常立竿见影腾出几个 GB。
2. `30 × 50MB × 5 = 7500MB ≈ 7.3GB`。有了上限，容量规划心里就有底了！

</details>

---

### 第 51 课：Docker 安全加固与防“越狱”
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**默认状态下的容器其实有点“敞开着门”：默认以 `root` 运行、带着多余内核特权、根文件系统随便改。把“防越狱五件套”穿齐，就算网页被黑客攻破，他也只能困在空房间里动弹不得！**

#### 核心知识（大白话精讲）
**两大绝对红线（见一个毙一个！）**：
1. **严禁随便加 `--privileged`（特权模式）**：等于把容器的隔离罩全砸烂，黑客进容器 10 秒就能拿到**整台宿主机最高 root 控制权（容器逃逸）！**
2. **严禁把 `/var/run/docker.sock` 挂进不可信容器**：谁摸到了 `docker.sock`，谁就能指挥宿主机 Docker 随意挂载 `/` 启动特权容器——**效果等同于交出宿主机 root！**

**生产级容器“防越狱加固 5 件套”**：
1. **非 root 运行**：Dockerfile 里 `USER 10001` 或运行加 `--user 10001:10001`；
2. **剥光内核能力**：`--cap-drop=ALL`（如确实需要绑定 80 端口，只精准加回 `--cap-add=NET_BIND_SERVICE`）；
3. **禁止提权**：`--security-opt no-new-privileges:true`（防止黑客利用 `su`/`sudo`/SUID 程序升级权限）；
4. **只读根文件系统**：`--read-only` + `--tmpfs /tmp`（黑客连往容器里下载木马脚本都写不进去！）；
5. **默认 Seccomp / AppArmor 别关**：它们像保安清单，拦截危险的系统调用（绝不加 `seccomp=unconfined`）。

**进阶概念：Rootless Docker**：  
连 `dockerd` 守护进程本身都用**普通用户**跑起来（依赖 Linux `user_namespaces`），就算 Docker 引擎自身爆出漏洞，黑客拿到的也只是宿主机上的普通用户权限！

#### 动手实操 / 真实示例
> **运行环境**：任意已装好 Docker 的终端。亲手体验“穿满五件套甲”的 Nginx/Alpine 容器！

```bash
# 运行一个高度加固的演示容器（非root + 剥离所有特权 + 禁止提权 + 只读文件系统 + 限内存/进程数）
docker run --rm -it \
  --user 10001:10001 \
  --cap-drop=ALL \
  --security-opt no-new-privileges:true \
  --read-only \
  --tmpfs /tmp:rw,noexec,nosuid,size=16m \
  --memory="128m" \
  --pids-limit=64 \
  alpine:3.25 sh -c '
    id
    touch /evil.sh 2>&1 || echo "✅ 根目录只读，木马写不进去！"
    echo "ok" > /tmp/work.txt && echo "✅ /tmp 可正常写入临时数据！"
  '
```

#### 新手最容易踩的坑
1. **遇到设备访问或 `iptables` 报错就无脑抄博客加 `--privileged`**：应该只精准用 `--device` 或 `--cap-add=NET_ADMIN` 给最小必需能力。
2. **加了 `--read-only` 忘了给应用写临时文件/缓存的目录挂 `--tmpfs`**：Nginx、Python 或 Java 可能需要往 `/tmp`、`/var/cache/nginx`、`/var/run` 写临时文件，启动前检查并精准挂 `tmpfs` 或 Volume。
3. **忘了限制 `--pids-limit`**：一旦遇到 Fork 炸弹死循环创建进程，可能耗尽整台宿主机的进程表让 SSH 都登不上去！

#### 小练习与思考
1. 如果你看到某份网上教程写着 `docker run --privileged -v /var/run/docker.sock:/var/run/docker.sock ...`，请指出这行命令里潜藏哪 **2 个高危安全隐患**？
2. `--tmpfs /tmp:rw,noexec,nosuid` 中的 **`noexec`** 选项防的是什么？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. ① `--privileged` 几乎取消了全部容器安全隔离与能力限制，赋予容器接近宿主机的完全控制权；② 挂载 `docker.sock` 允许容器内任意程序操控宿主机 Docker daemon（可随意启新容器挂载宿主机根目录实现逃逸）。
2. `noexec` 禁止在 `/tmp` 目录里直接**执行程序/脚本**，哪怕黑客设法把木马写进了 `/tmp`，也没法直接运行它！

</details>

---

### 第 52 课：供应链安全与镜像漏洞扫描
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**你写的业务代码可能滴水不漏，但底层镜像里装的某个开源小库（如 `openssl`）爆出了高危 CVE 漏洞，照样能被黑客一锅端！用 **Trivy** 扫描、锁死 `@sha256` 指纹、了解 SBOM 和签名，就是给集装箱装安检 X 光机。**

#### 核心知识（大白话精讲）
- **CVE（Common Vulnerabilities and Exposures）**：全球公开登记的软件漏洞身份证号（如 `CVE-2024-xxxx`），一般分 `LOW` / `MEDIUM` / `HIGH` / **`CRITICAL`（高危严重）** 四级。
- **Trivy**：目前最流行、开源免费的容器安全安检机！不仅能扫镜像里的操作系统包和应用依赖漏洞，还能顺便检查 `Dockerfile` 和 K8s YAML 有没有危险配置（如用了 `root` 或 `--privileged`）！
- **锁定摘要（Digest `@sha256:...`）**：Tag（如 `nginx:1.30-alpine`）有可能被仓库主人覆盖掉包；但 SHA256 内容指纹（如 `nginx@sha256:65645...`）是全球唯一防伪码，改了一个字节指纹就完全变了！
- **SBOM（软件物料清单）**：像食品包装背面的配料表，清清楚楚列出这个镜像里到底装了哪 142 个开源组件和版本，哪天行业突然爆出 Log4j 级核弹漏洞，一秒就能查出自己中没中招！
- **Cosign 镜像签名**：就像给集装箱贴上只有公司 CI 流水线才有的防伪封条，K8s 上线前先验封条真假，伪造镜像一律拒收！

#### 动手实操 / 真实示例
> **运行环境**：已装 Docker（可以直接用 Trivy 官方容器扫描，零本机安装！）。

```bash
# 1. 用 Trivy 扫描 nginx 镜像，只看 HIGH 和 CRITICAL 严重漏洞！
docker run --rm \
  -v /var/run/docker.sock:/var/run/docker.sock \
  aquasec/trivy:latest image \
  --severity HIGH,CRITICAL \
  --ignore-unfixed \
  nginx:1.30-alpine

# （安全说明：仅在可信本地/CI 使用官方 Trivy 容器挂 socket；更推荐本地装 trivy CLI 直接扫镜像 tar 包，零挂载！）

# 2. 查看任意镜像的唯一不可变指纹 Digest (@sha256)
docker inspect --format '{{index .RepoDigests 0}}' nginx:1.30-alpine

# 3. 用 Trivy 给镜像生成一份 CycloneDX 格式的 SBOM 配料表（了解命令形态）
# trivy image --format cyclonedx --output sbom.json nginx:1.30-alpine
```

#### 新手最容易踩的坑
1. **扫出 200 个漏洞就恐慌想一个一个手修**：先加上 **`--ignore-unfixed`**（只看官方**已经有修复补丁**的漏洞），优先升级基础镜像（从老 Debian 升到最新 patch 或 `slim`/`alpine`/`distroless`）往往一下就能消掉 80%！
2. **线上只扫一次上线就不管了**：今天零漏洞的镜像，半年后某个库可能爆出新 CVE！必须在 CI 流水线和 Harbor 里配置**定期自动重扫 + 定期重建基础镜像**。
3. **只查应用依赖忘了扫系统包**，或者只信 tag 不锁 digest。

#### 小练习与思考
1. 如果你有 `nginx:1.30`（完整版）和 `nginx:1.30-alpine`（精简版）两个镜像，用 Trivy 扫出来的漏洞数量通常是哪个明显更少？为什么？
2. 解释为什么说 **“基础镜像越小（如 `distroless`），不仅拉取快，安全性也更高”**？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. **`alpine` 版明显更少**！因为完整版 Debian 里装了上百个平时用不到的命令行工具和库，每个都可能携带 CVE 漏洞。
2. 攻击面（Attack Surface）大幅缩小：没有 `curl`、`wget`、`bash`、`apt`，既减少了已知漏洞数量，也让黑客即使钻进来也缺少趁手的作案工具。

</details>

---

### 第 53 课：Docker 生产故障排查通用套路（SOP）
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**遇到容器线上故障别乱敲重启，按“5 类症状决策树”冷静定位；就算碰上连 `sh` 都没有的极简 `distroless` 镜像，我们也有 `nsenter` 这把“透视手术刀”直接从宿主机抓包排查！**

#### 核心知识（大白话精讲）
**5 类常见容器事故排查树**：

| 故障症状 | 第 1 步 | 第 2 步 | 第 3 步 |
| :--- | :--- | :--- | :--- |
| **1. 启动即退 / 不断重启** | `docker ps -a` 看退出码 | `docker logs --tail 50` 找首条报错 | `docker inspect` 查 `OOMKilled` / `Cmd` / `Env` / 挂载 |
| **2. 网络不通 / 502** | 看端口监听是否 `0.0.0.0` | `docker network inspect` 看是否同网络 | `exec` 用 `wget`/Python 测服务名连通，或 `nsenter` 抓包 |
| **3. CPU/内存飙高** | `docker stats --no-stream` 锁凶手 | `docker top 容器名` 看哪个子进程 | 查应用慢日志/GC/死循环/限额过小 |
| **4. 宿主机磁盘爆满** | `df -h` + `df -i` + `docker system df` | 查 `/var/lib/docker/containers/*/*-json.log` | 查可写层大文件（`docker diff`）与悬空缓存 |
| **5. 偶发异常/莫名重启** | **`docker events --since 1h`** 看谁动了它 | 宿主机 `dmesg -T` 查 OOM/内核异常 | 对照最近发版/CI 变更记录 |

**高手绝招：极简镜像（Distroless / Scratch）连 `sh`、`curl`、`ping` 都没有怎么办？**  
别把调试工具全塞进生产镜像！用 **`nsenter`** 从宿主机直接“钻进”目标容器的网络命名空间，借用宿主机上现成的 `curl`、`ss`、`tcpdump` 给他做体检！

#### 动手实操 / 真实示例
> **运行环境**：`docker events`/`diff` 与临时调试容器 `netshoot` 在 **Windows / macOS / Linux 三平台通用**！`nsenter` 仅限 **Linux 原生/云服务器**（macOS / Windows 排查极简容器直接用下面第 4 步 `netshoot` 共享网络方案！）。

```bash
# 1. 回放过去 30 分钟 Docker 发生的全部大事件（创建、启动、OOM、健康检查失败、杀死！）
docker events --since 30m --until 0s

# 2. 看看某个运行中容器里改动/新增了哪些可写层文件（C=修改, A=新增, D=删除）
# docker diff my-web | head -n 30

# 3. 终极排查技：对“无 shell / 无工具”的极简容器抓包和查端口！（以实际容器名为例）
# ① 先查容器在宿主机上的真实 PID
# HOST_PID=$(docker inspect --format '{{.State.Pid}}' my-distroless-app)
# ② 只进入它的网络命名空间 (-n)，借宿主机工具看它的监听端口和连接！
# sudo nsenter -t "$HOST_PID" -n ss -tulpn
# sudo nsenter -t "$HOST_PID" -n tcpdump -i any -nn -c 20

# 4. 或者起一个“共享它网络”的临时调试小容器（netshoot 是运维界的瑞士军刀镜像！）
# docker run --rm -it --network container:my-distroless-app nicolaka/netshoot
```

#### 新手最容易踩的坑
1. **出故障第一反应就是 `docker restart`**：重启完业务暂时好了，但内存快照、现场连接状态和崩溃线索全被抹光了，三天后半夜还会准时再崩一次！先快速留存 `logs`/`inspect`/`stats` 证据，再止血恢复！
2. **忘了查 `docker events`**：有时候容器其实是健康检查连续失败或别人脚本重启的，看一眼时间线立刻真相大白。
3. **为了方便排障把 `curl`、`vim`、`netcat`、`tcpdump` 全装进正式生产镜像**：白白增大体积和攻击面，黑客进来了还感谢你准备好了全套武器。

#### 小练习与思考
1. 在你机器上随便启动一个 `nginx:1.30-alpine` 并跑 `docker diff`，观察它刚启动时在可写层新建了哪些文件（提示：通常是 pid 或缓存目录）？
2. 如果线上一个 Go 编译进 `scratch`（完全空底座）的容器连不上数据库，你用 `docker exec -it app sh` 必然失败。请说出至少 **2 种** 不用重建镜像就能排查网络连通性的方法。

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 会看到类似 `A /run/nginx.pid`、`A /var/cache/nginx/...` 等运行期临时文件。
2. ① 在宿主机用 **`nsenter -t <PID> -n`** 借宿主机工具看它的网络状态与抓包；② 使用 `docker run --rm -it --network container:<目标容器名> nicolaka/netshoot`（或 `busybox`/`alpine`）挂载共享它的网络栈进行 `nc`/`dig`/`curl` 测试！

</details>

---

## 阶段九：云平台、高可用省钱与批量自动化（第 54～58 课）

> **阶段目标**：走出单台个人电脑，学会管理公司放在阿里云/腾讯云/AWS 上的多台服务器和网络，牢记防扣费铁律，理解容灾省钱，并用 Ansible 和 Terraform 实现批量自动化与基础设施即代码（IaC）。

### 第 54 课：云平台入门（ECS/CVM/EC2、VPC、子网、安全组）
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**云平台就是一座超豪华“科技公寓楼”：VPC 是你包下的独立楼层（私网），子网是不同功能的房间（接待厅=公有子网，金库=私有子网），安全组就是每间房门口的保安！**

#### 核心知识（大白话精讲）
**三大云厂商核心名词对照表（学通一套，全通！）**：

| 通俗概念 | 阿里云 | 腾讯云 | AWS |
| :--- | :--- | :--- | :--- |
| **云服务器** | ECS | CVM | EC2 |
| **私有虚拟网络** | VPC | VPC | VPC |
| **云端防火墙** | 安全组 | 安全组 | Security Group |
| **对象存储（存图片视频）** | OSS | COS | S3 |
| **托管云数据库** | RDS | CDB / TDSQL | RDS |
| **负载均衡器** | SLB / ALB | CLB | ELB / ALB |
| **子账号与权限** | RAM | CAM | IAM |

**公有子网 vs 私有子网（企业最标准拓扑）**：
- **公有子网（Public Subnet）**：连着公网网关（IGW），放 **负载均衡器（ALB）、跳板机（Bastion）、NAT 网关**。
- **私有子网（Private Subnet）**：**不分配公网 IP！** 放真正核心的 **应用服务器、K8s 节点、数据库 RDS、Redis**。它们如果想主动出门下补丁/拉镜像，经由 **NAT 网关** 单向出去，外面黑客永远进不来！

**安全组（Security Group）黄金法则**：  
- **默认全拒，按需放行**（最小原则）；
- 放行 SSH `22` 时，**来源 IP 千万别偷懒写 `0.0.0.0/0`！** 写成你自己的固定办公 IP 或跳板机安全组 ID；
- **引用安全组代替写死 IP**：比如让 RDS 数据库的安全组只允许“来自 `web-app-sg` 安全组”的 `3306` 流量——以后应用服务器随便扩容 10 台都不用改防火墙！

#### 动手实操 / 真实示例
> **设计练习**：画出你第一套安全云上网络架构 checklist（买云服务器开建时逐项核对）：

```text
[互联网用户]
     │  只允许 80/443 (来源 0.0.0.0/0)
     ▼
[公有子网 10.0.1.0/24] ──► ALB 负载均衡（或单台公网 Nginx + 跳板机）
     │                        │  只允许 22 (来源：我的固定IP/VPN!)
     │  仅允许 8000 (来源：ALB 安全组)
     ▼
[私有子网 10.0.2.0/24] ──► 应用服务器（无公网 IP！跑 Docker）
     │
     │  仅允许 5432/3306 (来源：应用安全组)
     ▼
[数据子网 10.0.3.0/24] ──► 云数据库 RDS + Redis（严禁公网访问！）
```

#### 新手最容易踩的坑
1. **给数据库 RDS 顺手点了“开启外网访问”且白名单填 `0.0.0.0/0`**：哪怕密码挺复杂也极高危，生产数据库永远关公网！
2. **安全组放行了 `8080` 却连不上**：先检查是不是云账号下的**子网网络 ACL** 或服务器里的 `ufw` 没放行，再查程序监听地址是不是 `0.0.0.0`。
3. **VPC 网段规划得太小或和公司内网撞车**：比如家里/公司 VPN 都是 `192.168.1.0/24`，云上 VPC 建议用 `10.x.0.0/16`（避开常见冲突，且留足扩容空间）。

#### 小练习与思考
1. 在“公有子网 + 私有子网”架构里，一台私有子网里的应用服务器没有公网 IP，它要怎么安全地从 Docker Hub 拉取镜像？
2. 为什么安全组放行数据库 `3306` 时，“来源填应用服务器的安全组 ID”比“填 `0.0.0.0/0`”甚至比“填单台 IP”更好？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 通过给私有子网的路由表配置默认路由指向公有子网里的 **NAT 网关**，实现“只出不进”的单向访问外网（或者拉取同内网的私有镜像仓库如 ACR/Harbor，更安全且免公网流量费！）。
2. 安全组引用实现了动态最小权限：既挡住了所有非应用来源的非法连接，又能在应用弹性扩容/换机器换 IP 时自动生效，无需手动维护一长串 IP。

</details>

---

### 第 55 课：常用云服务与防扣费指南
> **标签**：必学 | **里程碑**：M2, M3

#### 一句话搞懂
**中小企业上云最省心的组合是“图片存对象存储 OSS/S3 + 数据放托管 RDS + 入口挂 SLB”；而新手上云第一件事不是建服务器，而是打开“账单预算告警”防一觉醒来欠费几千块！**

#### 核心知识（大白话精讲）
**4 个必懂常用云服务**：
- **对象存储（OSS / COS / S3）**：无限扩容的云端超级网盘，专门存**用户头像、商品图、视频、静态备份包**（别再傻傻塞进应用服务器本地硬盘了！）。**安全红线**：私有文件 bucket 绝不开“公共读写”！
- **云数据库 RDS**：云厂商帮你管好安装、补丁、主从高可用、自动每日备份和故障切换——**虽然比自建贵一点，但小团队用它能省掉大半夜爬起来救库的命！**
- **负载均衡（SLB / ALB）**：高可用的云端超级前台，自带健康检查、HTTPS 证书挂载，把流量稳稳分给后面多台机器。
- **IAM / RAM 子账号**：**绝不把主账号（Root 账号）的 AccessKey（AK/SK）交给程序员或写进脚本！** 给每个人和每个应用建最小权限子账号并开启 **MFA 双因素认证（手机验证码）**。

**血泪防扣费 5 条保命清单（新手必看！）**：
1. **开好账号第一秒设置预算告警**（比如消费超过 ¥50 / \$10 立刻发短信+邮件提醒）；
2. **注意“关机不等于不收费”**：云服务器按量停机后，通常仍会扣**云硬盘、弹性公网 IP（EIP）、负载均衡器、NAT 网关、云数据库**的钱！不用了要**彻底释放/销毁**；
3. **慎选公网“按使用流量”无封顶**：万一遭遇恶意刷流量下载大文件，一晚上就能刷爆银行卡！（学习机选固定小带宽或低封顶，大文件走带防盗链和流量封顶的 CDN）；
4. **定期清理残留孤儿资源**：测完 K8s/负载均衡记得查一下自动建出来的云盘、快照和 EIP 删干净没；
5. **严禁把 `AccessKey ID/Secret` 提交到公开 GitHub**：黑客爬虫几秒就能抓到并用来批量开 100 台昂贵 GPU 服务器挖矿，一夜账单上万！

#### 动手实操 / 真实示例
> **安全配置习惯**：查看常见云 CLI（以 AWS CLI 或阿里云 cli 思想为例）的凭证管理，永远不写死在代码里。

```bash
# 仅演示本地安全检查习惯：绝不把 ~/.aws/credentials 或 AK/SK 提交进任何仓库！
# 推荐在团队 Git 仓库装一个密钥泄露防线（如 gitleaks）防止误提交：
# docker run --rm -v "$PWD:/repo" zricethezav/gitleaks:latest detect --source="/repo"
```

#### 新手最容易踩的坑
1. **把 OSS/S3 存储桶设成“公共读写”**：不仅文件被别人看光，还会被黑客当免费网盘塞黄片/木马，流量费全算你头上！
2. **给测试应用配了主账号全权限 AccessKey**：一旦应用泄露，黑客能删掉你全公司的云数据库和备份。
3. **实验做完只删了虚拟机，忘了删绑着的公网 IP 和自动快照**：每个月默默扣几十块连续扣一年。

#### 小练习与思考
1. 如果你买了一台“按量计费”云测试机做实验，周末不想用，只点“关机（停止）”而不“释放”，哪些关联资源可能还在继续计费？
2. 为什么说 **“小公司如果没专职 DBA，核心业务数据库优先买托管 RDS”**？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 挂载的**云硬盘（磁盘空间）**、单独申请保留的**弹性公网 IP（EIP）**、已有的**磁盘快照**以及可能配套开启的 **NAT 网关 / SLB / RDS** 通常都在按小时持续计费！彻底不用记得全部释放并核对费用中心。
2. 托管 RDS 自动帮你承担了主从容灾、故障秒切、定时备份 + PITR 时间点恢复、安全补丁和监控告警，大幅降低人为失误丢数据的风险，让小团队把精力聚焦在核心业务上。

</details>

---

### 第 56 课：高可用容灾与云省钱基础（多可用区、RPO/RTO、FinOps）
> **标签**：选修加分 | **里程碑**：M3

#### 一句话搞懂
**“鸡蛋别放一个篮子里”就是高可用（HA）；面试最爱问的两个灾备数字：**`RPO`** 是“最多丢多久的数据”，**`RTO`** 是“出事后多久能重新上线”；而 **FinOps** 就是教你怎么替老板把云账单砍掉 30%！**

#### 核心知识（大白话精讲）
**1. 两个地理概念**：
- **可用区（AZ, Availability Zone）**：同一座城市里两栋**供电、网络完全独立**的机房楼（比如北京 A 楼和北京 B 楼），延迟极低（1～2ms），适合做**同城高可用（防停电、防挖断光纤）**。
- **地域（Region）**：不同的城市（比如北京和上海），适合防地震/城市级灾难的**异地容灾**。

**2. 面试必考：RPO vs RTO**：
- **RPO（Recovery Point Objective，数据丢失容忍度）**：如果数据库每小时备份一次，真炸了最多丢 **1 小时**的数据 → RPO = 1 小时；如果实时同步从库，RPO 接近 **0**。
- **RTO（Recovery Time Objective，停机恢复时间目标）**：从炸掉到网站重新能正常打开需要多久（如 RTO = 15 分钟 vs RTO = 4 小时）。
- *实在规律*：RPO 和 RTO 越接近 0，架构成本就呈指数级暴涨！根据业务价值做取舍（支付系统要求接近 0，内部报销小工具 RTO 2 小时完全够用）。

**3. FinOps 云省钱 5 招（真进公司极易出彩！）**：
1. **给开发/测试机定时“下班关机”**：晚上和周末全关掉，直接省约 **65%** 费用！
2. **清理“僵尸资源”**：没人挂的孤儿云盘、过期快照、闲置弹性 IP、零流量的负载均衡。
3. **长期稳定机器换包年包月 / 预留实例（RI / Savings Plan）**：直接打 5～7 折！
4. **容忍中断的离线批处理任务用竞价实例（Spot）**：便宜 70%～90%！
5. **容器“右尺寸调优（Rightsizing）”**：开发拍脑袋申请了 4 核 8G，实际监控只用了 0.2 核 300MB——收回来一半账单立减！

#### 动手实操 / 真实示例
> **设计练习**：给一个典型业务做 RPO/RTO 需求分级表：

| 业务类型 | 建议架构 | 目标 RPO | 目标 RTO | 成本级别 |
| :--- | :--- | :---: | :---: | :---: |
| 内部测试/开发环境 | 单机 + 定时关机 | 24 小时 | 4 小时 | 低 |
| 常规企业官网/SaaS | 单地域 **多可用区** RDS 主备 + 双机负载均衡 | < 1 分钟 | < 5 分钟 | 中 |
| 核心支付/交易系统 | 同城多活 + 异地灾备同步 + 定期真演练 | ≈ 0 | < 1 分钟 | 高 |

#### 新手最容易踩的坑
1. **把同一应用开 2 台机器全塞进同一个可用区**：机房一断电，2 台一起挂，伪高可用！
2. **只在 PPT 里写了“支持容灾”，从来没演练过主备切换**：真切换时发现备用库权限少了一条、域名 TTL 设了一天切不过去！
3. **全靠人工看云账单忘了打标签（Tags）**：云资源不按 `env=prod`、`team=shop`、`owner=alice` 打标签，月底根本查不出是谁花光了预算。

#### 小练习与思考
1. 如果一个公司每天凌晨 02:00 才做一次数据库全量备份（未开启 Binlog），且人工恢复演练耗时 90 分钟，请问它目前的 RPO 和 RTO 大概分别是多少？
2. 某测试环境 10 台 4 核 8G 的机器平时晚上 20:00 到早上 09:00 以及整个周末完全没人用，粗略算一下开“定时启停”大约能省多少钱？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 最坏情况下 01:59 出事，会丢失近 **24 小时**数据，所以 **RPO ≈ 24 小时**；人工恢复耗时 **90 分钟**，所以 **RTO ≈ 90 分钟**（实际还要加上发现故障和确认的时间）。
2. 一周 168 小时里，工作日每天 11 小时 × 5 = 55 小时在用，约占 33%；剩下约 **67% 的时间**都在闲置！按量机器定时关机至少能省下 60% 左右的计算费。

</details>

---

### 第 57 课：Ansible 批量运维入门
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**有 20 台服务器都要装 Nginx、改同一行配置？别傻傻 SSH 登 20 次！Ansible 只需要在你自己电脑上装，顺着 SSH 一条命令批量搞定所有机器，而且天生“幂等”（跑 10 遍和跑 1 遍结果完全一样安全！）。**

#### 核心知识（大白话精讲）
- **最大优点：免装代理（Agentless）！** 被管理的 20 台服务器上**什么都不用装**，只要 SSH 能连、有 Python 就行！
- **三个核心词**：
  - **Inventory（主机清单 `inventory.ini`）**：写清你要管哪些机器、分成哪几组（如 `[web]`、`[db]`）。
  - **Ad-hoc（临时命令）**：一行搞定小活，如批量问候 `ping`、看磁盘剩余。
  - **Playbook（剧本 `.yml`）**：把一连串安装/配置/重启步骤写成 YAML 文件，放进 Git 版本管理，谁都能一键复现同样干净的服务器！
- **幂等性（Idempotency）**：比如 Playbook 写“确保 Nginx 已安装且处于启动状态”。第 1 次跑会安装并启动（`changed`）；再跑第 2 次发现已经装好了就啥也不动直接绿字通过（`ok`），绝不会重复安装搞坏系统！

#### 动手实操 / 真实示例
> **运行环境**：Linux（`pipx install ansible` 或 `sudo apt install -y ansible`）/ macOS（`brew install ansible`）/ Windows（**官方不支持原生 Windows 作为 Ansible 控制端，请放在 WSL2 Ubuntu 里安装运行！**）。

```ini
# inventory.ini（主机清单）
[web]
web01 ansible_host=10.0.1.11 ansible_user=alice
web02 ansible_host=10.0.1.12 ansible_user=alice

[db]
db01  ansible_host=10.0.1.21 ansible_user=alice
```

```yaml
# setup_nginx.yml（标准 Ansible Playbook）
- name: 批量安装并启动 Nginx
  hosts: web
  become: true                    # 相当于 sudo 提权
  tasks:
    - name: 安装 nginx 软件包
      ansible.builtin.apt:
        name: nginx
        state: present
        update_cache: true

    - name: 部署自定义首页
      ansible.builtin.copy:
        content: "<h1>Hello from {{ inventory_hostname }}!</h1>\n"
        dest: /var/www/html/index.html
        mode: "0644"
      notify: 重载 Nginx

    - name: 确保 nginx 正在运行并开机自启
      ansible.builtin.service:
        name: nginx
        state: started
        enabled: true

  handlers:
    - name: 重载 Nginx
      ansible.builtin.service:
        name: nginx
        state: reloaded
```

```bash
# 1. 先测试所有机器 SSH 通不通
ansible all -i inventory.ini -m ping

# 2. 批量查所有机器磁盘剩余
ansible web -i inventory.ini -a "df -h /"

# 3. 执行 Playbook 前先做“空跑预演”（--check 不会真改服务器，超级安全！）
ansible-playbook -i inventory.ini setup_nginx.yml --check --diff

# 4. 确认无误后正式执行
ansible-playbook -i inventory.ini setup_nginx.yml
```

#### 新手最容易踩的坑
1. **在 Playbook 里偷懒全用 `shell:` 拼命令**：虽然能跑，但容易失去幂等性（跑两次就追加两行重复配置！）。**能用内置模块（`apt`/`copy`/`lineinfile`/`template`/`service`）就绝不用 `shell`！**
2. **忘了加 `--check --diff` 预演直接往 50 台生产机跑**。
3. **把 SSH 密码或数据库密码明文写进 `inventory.ini` 提交 Git**：请使用 SSH 密钥 + **`ansible-vault`** 加密敏感变量文件！

#### 小练习与思考
1. 如果你把上面 `setup_nginx.yml` 连续运行 **2 次**，第 2 次终端里显示的 `changed=` 数量应该变成多少？这体现了什么特性？
2. 在 Playbook 里 `notify: 重载 Nginx` 的作用是什么？如果首页内容没有任何变化，Nginx 会被无端 reload 吗？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 正常情况下第 2 次 `changed=0`（全绿色 `ok`），这就是 **幂等性**——系统已经处于期望状态，Ansible 不会做多余改动。
2. 只有当 `copy` 任务**真正修改了首页文件（状态为 `changed`）**时，才会触发末尾 `handlers` 里的 reload；没变化就不触发，非常优雅且少打扰线上！

</details>

---

### 第 58 课：Terraform / OpenTofu 基础设施即代码（IaC）入门
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**Terraform / OpenTofu 是云资源的“自动建筑图纸”：不再去阿里云/AWS 网页里点 50 次鼠标建 VPC、子网、安全组和服务器——写一份代码，`apply` 一键全盖好，`destroy` 一键全拆光不留半点扣费垃圾！**

#### 核心知识（大白话精讲）
> **2026 年生态必知：Terraform vs OpenTofu**  
> - **HashiCorp Terraform（`1.17.x`）**：改用 **BSL 1.1** 源码可用许可证（内部自用免费，不能拿来做竞品商用），与 HCP 云平台集成紧密。  
> - **OpenTofu（`1.13.x`）**：Linux 基金会 / CNCF 托管的 **MPL 2.0 完全开源平替**！HCL 语法高度兼容，还自带**客户端原生状态加密（State Encryption）**和临时凭证资源（Ephemeral Resources），学会一套另一套立刻会用！

**Ansible 和 Terraform 怎么分工？（面试超高频！）**
- **Terraform**：负责**“把楼盖起来”**——创建/销毁 VPC、子网、安全组、云服务器、RDS 数据库、S3 存储桶（基础设施层）。
- **Ansible**：负责**“进屋精装修”**——连进建好的服务器装软件、改配置（配置管理层）。

**核心 4 件套 + 状态文件**：
- **`provider`**：对接哪个云厂商（如 `aws`、`alicloud`、`tencentcloud`）。
- **`resource`**：你要造的云资源（如一个 VPC、一台服务器）。
- **`variable` / `output`**：输入参数与建完后打印的结果（如服务器 IP）。
- **`terraform.tfstate`（核心账本！绝不能丢、绝不能提交 Git！）**：记录“图纸对应的现实云资源 ID”。因为状态文件里常常藏着敏感属性，**团队协作必须放远端存储（如 OSS/S3 + 锁机制防止两人同时 apply 打架）！**

**标准工作流 4 步**：`terraform init`（下载插件）→ **`terraform plan`（先预览要新建/修改/销毁什么！必看！）** → `terraform apply`（正式施工）→ `terraform destroy`（实验完彻底拆光防扣费）。

#### 动手实操 / 真实示例
> **最小 HCL 示例**：用 Terraform 在 AWS（同样思路换成 `alicloud` 插件即可）声明一个私有安全存储桶。

```hcl
# main.tf
terraform {
  required_version = ">= 1.10.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = var.region
}

variable "region" {
  type    = string
  default = "ap-northeast-1"
}

variable "bucket_name" {
  type        = string
  description = "全局唯一的存储桶名称"
}

resource "aws_s3_bucket" "backups" {
  bucket = var.bucket_name
  tags = {
    Env     = "learning"
    Managed = "terraform"
  }
}

# 显式关闭公共访问（安全好习惯！）
resource "aws_s3_bucket_public_access_block" "backups" {
  bucket                  = aws_s3_bucket.backups.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

output "bucket_arn" {
  value = aws_s3_bucket.backups.arn
}
```

```bash
terraform init                    # 初始化并下载云厂商 Provider 插件
terraform fmt && terraform validate  # 格式化与语法校验
terraform plan -var="bucket_name=my-demo-bucket-20261226"   # 先看施工预览计划！
# terraform apply -var="bucket_name=my-demo-bucket-20261226"
# 实验完立刻彻底销毁，避免遗忘扣费：
# terraform destroy -var="bucket_name=my-demo-bucket-20261226"
```

#### 新手最容易踩的坑
1. **不看 `terraform plan` 输出就盲敲 `apply`**：注意看计划里的红字 **`-/+ destroy and then create replacement`**——有些修改会导致数据库被**先销毁再重建（数据直接归零！）**。
2. **把 `terraform.tfstate` 或 `.terraform/` 提交进 Git**：必须加进 `.gitignore`！状态文件可能含明文密码，且多人本地各存一份账本会把环境彻底弄乱。
3. **建完后自己又去网页控制台手动改了配置（配置漂移 Drift）**：下次跑 `terraform plan` 会试图改回图纸上的状态，尽量坚持“全走代码改，不手点网页”。

#### 小练习与思考
1. 如果你把 `main.tf` 里的 `bucket` 名称改了一个字母然后运行 `terraform plan`，推测它准备做什么操作（原地修改 `~`，还是销毁重建 `-/+`）？这对有数据的生产存储桶有多危险？
2. 请用一句话对比 **Terraform** 与 **Ansible** 各自最擅长干什么。

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 云存储桶名称通常不可原地修改，因此 `plan` 会提示 **`-/+ destroy and then create replacement`**（销毁旧桶再建新桶）！所以正式生产资源往往会加上 `lifecycle { prevent_destroy = true }` 防止误删数据！
2. **Terraform** 擅长声明式地创建、变更和销毁云基础设施（VPC/机器/RDS/S3）；**Ansible** 擅长登录已经建好的机器批量安装软件、下发配置与日常变更。

</details>
