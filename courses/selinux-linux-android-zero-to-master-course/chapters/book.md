# SELinux 零基础到精通：Linux 强制访问控制、排障治理与 Android SEPolicy 实战（32 课 + 3 附录）


| 维度 | 课程规格与约定 |
| --- | --- |
| 课程体量 | 5 大进阶阶段 · 32 节正课 · 3 份速查附录 · 实战要点工具箱 |
| 实验环境（Linux） | RHEL / Rocky Linux / AlmaLinux 9（或 Fedora 39+），内核启用 SELinux，`policycoreutils-python-utils` 与 `setools-console` 已安装 |
| 实验环境（容器） | Podman 4+ 或 Docker 24+（宿主机保持 Enforcing 模式，禁止用关停 SELinux 替代排障） |
| 实验环境（Android） | AOSP 13 / 14 源码树（仅用于策略分层、contexts 映射与 `neverallow` 编译期约束说明） |
| 核心安全红线 | **生产环境严禁长期 `setenforce 0` 或在 `/etc/selinux/config` 写入 `SELINUX=disabled`**；排查一律优先局部 `semanage permissive -a` 与只读分析工具 `ausearch` / `audit2why` |

---

## 阶段一：零基础破冰——看懂 SELinux 为什么拦你

- 很多工程师第一次遇见 SELinux，都是在凌晨两点的上线窗口：权限明明已经充分放开、属主也是 `root`，但 Nginx 依然返回 `403 Forbidden`，或者 SSH 改个端口就启动失败。 阶段一先帮你把“玄学”拆成可观测的工程机制——看完这 6 课，你将彻底看懂 SELinux 的拦截逻辑与四元组标签。

### 第 1 课 `【零基础必修】` 为什么文件权限已放开还是 Permission denied？
**一句话：为什么文件权限已放开还是 Permission denied。**

- 你一定遇到过这种让人抓狂的场景：明明已经给网页开放了过宽的传统权限，甚至把服务跑在特权账号下，访问页面却依然弹出一行冰冷的 `Permission denied` 或 Nginx `403 Forbidden`。
- 新手第一反应往往是怀疑文件系统只读、路径拼错，或者干脆上网搜到那条“遗臭万年”的建议——把 SELinux 关掉。

**先别关！** 权限已经放得很宽仍然被拒，说明拦截你的根本不是传统的 Linux `rwx` 权限位（DAC，自主访问控制），而是内核里第二道独立安检门——**SELinux（Security-Enhanced Linux，强制访问控制 MAC）**。

在开始理论之前，你可以先用下面嵌入的交互实验室，一键点开“Nginx 静态目录 403”或“SSH 改端口 2222”，亲眼看看一条真实被拦截的 `avc: denied` 日志长什么样，以及它如何被逐字段解码为最小权限修复命令：

<!-- WIDGET:selinux_avc_lab -->

#### 一个直观的实验：同样是 `rwx` 全开，结果截然不同

假设我们在 Rocky Linux 9 上用默认配置部署 Nginx，并做一次“看似完全正确”的文件部署：

```bash
# 1. 在管理员家目录创建网页文件
echo "hello selinux" > /root/index.html

# 2. 设置足以读取的常规权限，并使用 mv 移动到 Web 根目录
chmod 0644 /root/index.html
mv /root/index.html /usr/share/nginx/html/index.html

# 3. 检查传统权限与 SELinux 标签
ls -l /usr/share/nginx/html/index.html
ls -Z /usr/share/nginx/html/index.html

# 4. 本地请求验证
curl -i http://127.0.0.1/index.html
```

你会看到：`ls -l` 显示 `-rwxrwxrwx`，任何用户都可以读；但 `curl` 返回 `403 Forbidden`！关键线索藏在 `ls -Z` 的输出里：

```text
unconfined_u:object_r:admin_home_t:s0 /usr/share/nginx/html/index.html
```

- Nginx 的工作进程运行在受限域 `httpd_t` 中。 策略规定：`httpd_t` 只能读取 `httpd_sys_content_t` 等 Web 内容类型，**绝对不允许读取 `admin_home_t`（管理员家目录类型）**。
- 即便传统权限宽松到足以让其他账号读取，只要类型不匹配，被攻破的 Nginx 进程仍无法顺藤摸瓜读取 `/root` 下的私钥或配置——这正是 SELinux 保护服务器的核心价值。

#### 三类“反直觉”的常见症状对照

| 表面现象 | 传统 DAC 检查结果 | 真实拦截原因（SELinux 视角） | 正确排查第一动作 |
| --- | --- | --- | --- |
| Nginx 返回 403，但文件权限已足够宽 | 读权限充足 | 文件类型停留在 `admin_home_t` / `user_home_t` / `default_t` | `ls -Z` 查看文件类型，与同目录正常文件对比 |
| SSH 改端口为 `2222` 后启动失败 | 端口未被占用且以 `root` 启动 | `2222` 属于 `unreserved_port_t`，非 `ssh_port_t` | `semanage port -l` 检查该端口的标签 |
| PHP-FPM / 应用无法向 `uploads/` 写文件 | 目录属主与 `rwx` 正确 | 目录标签是只读的 `httpd_sys_content_t` | 查看 `audit.log` 是否缺 `write` / `add_name`，改用 `httpd_sys_rw_content_t` |
| Web 服务无法请求后端 API 或数据库 | 防火墙已放行，本机 `curl` 正常 | 布尔开关 `httpd_can_network_connect` 为 `off` | `getsebool -a` 检查相关服务开关 |

---

> **主流开发工具 / IDE**：推荐使用 **Android Studio / VS Code** 配合 **JADX / Ghidra / Frida**（合法授权分析），**勿用系统记事本编辑配置或脚本**。
### 第 2 课 `【零基础必修】` DAC 与 MAC 双门禁模型：传统权限为何不够用

要真正驯服 SELinux，必须先把大脑从单一的 `chmod`/`chown` 思维升级为**双门禁串联思维**。在启用了 SELinux 的 Linux 或 Android 系统里，每一次系统调用（例如 `open`、`read`、`write`、`bind`、`execve`）都要先后穿过两道检查门。

#### 第一道门：DAC（Discretionary Access Control，自主访问控制）

DAC 是经典 UNIX 权限模型，规则围绕 **UID / GID / `rwx` / ACL** 展开。它之所以叫“自主”，是因为文件所有者可以自行决定把权限交给谁（例如随手给所有用户开放写执行权限）。DAC 存在三个结构性短板：

1. **`root` 权限过大**：传统 `UID 0` 几乎无所不能，一旦某个以 `root` 运行的守护进程被漏洞接管，攻击者就能读写全盘任意文件、篡改系统配置。
2. **缺乏进程维度边界**：如果你允许某用户运行 `nginx` 和 `backup.sh`，从 DAC 角度看，这两个进程享有该用户的全部权限——`nginx` 理论上也能读取这个用户拥有的个人账单文件。
3. **用户误操作不可控**：管理员或脚本的一次错误 `chmod` 或 `chown`，就能把敏感配置暴露给全系统。

#### 第二道门：MAC（Mandatory Access Control，强制访问控制）

只有当请求通过了第一道门（DAC），内核才会把它交给第二道门（MAC / SELinux）。**注意这个“与（AND）”关系**：

- DAC 拒绝 → 直接返回 `EACCES`，**根本不会触发 SELinux 检查，也不会在 `audit.log` 里留下 AVC 拒绝日志**。
- DAC 放行 → 进入 SELinux 策略判定：
  - 策略拒绝 + Enforcing 模式 → 拦截操作，返回 `EACCES` 并写入 `avc: denied`。
  - 策略拒绝 + Permissive 模式 → **放行操作**，但依然写入 `avc: denied`（`permissive=1`）。
  - 策略允许 → 真正执行内核资源操作。

> **排障黄金口诀**：先查 DAC，再查 MAC。如果你改半天 SELinux 却发现 `audit.log` 里一条新日志都没有，先回头确认文件的 `rwx`、父目录执行位（`x`）以及 ACL 是否已经卡死在第一道门。

#### DAC 与 MAC 核心维度对照表

| 对比维度 | DAC（自主访问控制） | MAC（SELinux 强制访问控制） |
| --- | --- | --- |
| 决策主体 | UID / GID / 补充组 / Capability | 安全上下文（尤其是 `type` / `domain`） |
| 权限载体 | inode 权限位（`rwx` / suid / sgid / ACL） | 扩展属性 `security.selinux` + 内存策略库 |
| 策略制定者 | 文件属主可自主修改 | 系统安全管理员 / 发行版 / Android 厂商统一编制 |
| `root` 是否受限 | 默认几乎不受限（除非剥离 Capability） | **同样受限**！只要进程运行在受限域，`root` 也不得越权 |
| 拦截顺序 | 第 1 门（先执行） | 第 2 门（仅 DAC 通过后执行） |
| 默认策略哲学 | 属主允许即可 | **默认拒绝（Default Deny）**，未明确 `allow` 一律禁止 |
| 典型应用场景 | 常规多用户文件隔离 | 守护进程最小权限、容器防逃逸、Android 沙箱隔离 |

#### 最小权限原则的现实威力

以 Web 服务为例，传统 DAC 下如果某 PHP 文件被写入 WebShell，它能访问 `www-data` 用户有权碰的一切文件，甚至尝试向内网任意端口发起反弹连接。而在 SELinux Enforcing 模式下，即使 WebShell 拿到代码执行能力，它依然被锁死在 `httpd_t` 域内：

- 不能读取 `/etc/shadow`（`shadow_t`）；
- 不能写入 `/usr/share/nginx/html`（`httpd_sys_content_t` 只读）；
- 不能主动外连内网 Redis 的 `6379` 端口（除非明确放行布尔值或策略）。

这就是为什么安全审计标准（如等保 2.0 三级、CIS Linux Benchmark、PCI-DSS、Android CDD）都明确要求强制开启 SELinux 或同等 MAC 机制。

---

### 第 3 课 `【核心必学】` 内核里的安检线：LSM、Flask 架构与 AVC 缓存机制

如果你只把 SELinux 当成一堆命令来背，遇到复杂排障依然会心虚。这一课用最通俗的工程视角，带你走进 Linux 内核，看清一次文件打开请求到底经过了哪些组件。

> 🖼️ **配图占位（P-632）**：`assets/illustrations/selinux-linux-android-zero-to-master-course/01-selinux-dac-vs-mac-flask.webp`（16:9）—— Linux 自主访问控制 DAC 与 SELinux 强制访问控制 MAC（LSM/Flask）双层拦截决策流程图。

#### LSM：Linux 内核的统一安检插槽

- Linux 内核并不希望把 SELinux、AppArmor、Smack、TOMOYO 等安全模块的代码硬编码混进文件系统和网络栈里。
- 于是内核提供了 **LSM（Linux Security Modules）** 框架——它在 `vfs_open`、`inode_permission`、`socket_bind`、`bprm_check_security` 等关键路径上预埋了钩子函数（Hook）。 启用 SELinux 后，内核就把 SELinux 的检查函数挂载到这些钩子上。

#### Flask 架构：策略与执行彻底解耦

SELinux 源自著名的 Flask（Flux Advanced Security Kernel）架构，核心思想是**将“安全策略怎么判”（Security Server）与“策略结果怎么执行”（Object Manager）彻底分离**：

1. **Object Manager（客体管理器，简称 OM）**：就是内核里的各个子系统（VFS、Socket、IPC、Task），在 Android 中还包括用户态的 `servicemanager`（Binder 服务）和 `property_service`（系统属性）。OM 不懂策略细节，只负责拦截请求、询问结果并强制执行。
2. **Security Server（安全服务器，简称 SS）**：常驻在内核 `selinux/ss` 中，加载着二进制策略文件（Linux 上如 `/etc/selinux/targeted/policy/policy.33`，Android 上如预编译策略或运行时合成的 `precompiled_sepolicy`）。它根据 `(源 SID, 目标 SID, 客体类 tclass)` 计算出允许/拒绝的权限位掩码（Access Vector）。
3. **AVC（Access Vector Cache，访问向量缓存）**：试想一下，如果系统每秒发生 100 万次文件读写，每次都去遍历庞大的策略规则表，CPU 肯定吃不消。因此 LSM 在 OM 与 SS 之间放了一块极速哈希缓存——**AVC**。首次查询未命中（cache miss）才找 SS 计算，并把结果缓存在 AVC 中；后续相同三元组查询直接命中缓存，性能开销通常被压到极低。

#### 关键数据结构：SID（Security Identifier）

内核热路径上不会频繁比较长字符串（如 `system_u:system_r:httpd_t:s0`），而是通过 `sidtab` 把每条唯一的安全上下文映射成一个 32 位无符号整数 **SID**。所以内核里真正做快速查表的键是：

```text
(源进程 SID, 目标对象 SID, 客体类别 tclass)  -->  允许位掩码 (allowed) / 审计位掩码 (auditallow / dontaudit)
```

这也能解释为什么你在日志里看到的不是“某条策略行号”，而是 `avc: denied`——因为最终决定拦截并触发审计记录的，正是 **AVC 层**。

#### Linux 内核与用户态策略同步链路

| 层级 | 组件 / 文件路径 | 职责说明 |
| --- | --- | --- |
| 内核虚拟文件系统 | `/sys/fs/selinux/`（`selinuxfs`） | 暴露运行时控制接口，如 `enforce`（当前模式）、`load`（加载策略）、`avc/cache_stats` |
| 二进制策略库 | `/etc/selinux/targeted/policy/policy.*` | 启动时由 systemd 早期加载进内核 Security Server |
| 策略决策加速 | AVC（Access Vector Cache） | 缓存 `(ssid, tsid, tclass)` 决策位掩码，降低热点系统调用开销 |
| 审计事件出口 | Netlink Audit Socket → `auditd` | 将 `avc: denied` 异步投递给 `/var/log/audit/audit.log`（无 auditd 时进 `journald`/`dmesg`） |
| Android 用户态扩展 | `servicemanager` / `init` | 通过用户态 `libselinux` 调用同一套 AVC/策略机制，管控 Binder 与属性读写 |

```bash
# 查看 AVC 缓存命中率（排查性能或策略重载状态）
cat /sys/fs/selinux/avc/cache_stats

# 查看当前内核加载的 SELinux 策略版本与状态
sestatus
```

<details><summary>思考题：为什么有时候策略明明改了，进程却似乎没立刻生效？</summary>

- 常见原因有三个：① **只在磁盘改了 `.te` 或 `fcontext`，忘了重新编译加载模块（`semodule -i`）或没执行 `restorecon`**；② **进程启动时的域在 `execve` 阶段确定**，改动可执行文件标签后必须重启该服务进程才能完成新的域转换；③ **文件已打开的句柄（fd）缓存了部分检查状态**，重新挂载或重启服务是最可靠的验证方式。

SELinux 策略加载时内核会自动递增策略序号（`seqno`）并刷新 AVC 缓存，因此通常不存在“AVC 缓存不失效”的 Bug。
</details>

---
### 第 4 课 `【零基础必修】` 安全上下文四元组深度拆解：user:role:type:level

SELinux 给系统里“万物”（进程、文件、目录、设备节点、Socket、端口、IPC、Android 属性与 Binder 服务）都贴了一张身份证，叫作 **Security Context（安全上下文）**。无论在 RHEL 还是 Android，它的标准格式永远是由冒号分隔的四段：

```text
user : role : type : level
```


示例（Linux 上的 Nginx 网页文件）：

```text
system_u:object_r:httpd_sys_content_t:s0
```


示例（Linux 上的 Nginx 工作进程）：

```text
system_u:system_r:httpd_t:s0
```


示例（Android 上的第三方 App 进程）：

```text
u:r:untrusted_app:s0:c185,c256,c512,c768
```


#### 四元组逐字段含义解析

| 字段 | 典型后缀 / 写法 | Linux targeted 策略作用 | Android SEPolicy 作用 | 排障关注权重 |
| --- | --- | --- | --- | --- |
| `user`（SELinux 用户） | `_u`（如 `system_u`、`unconfined_u`） | 绑定 Linux 登录账号可切换的 `role` 范围 | 极度简化，固定为 `u` | 低（日常很少改） |
| `role`（角色） | `_r`（进程 `system_r`、文件 `object_r`） | RBAC（基于角色的访问控制），连接用户与允许进入的域 | 极度简化：进程为 `r`，客体为 `object_r` | 低（日常很少改） |
| **`type`（类型 / 域）** | Linux 多以 `_t` 结尾；Android 多样（如 `hal_camera_default`、`vendor_data_file`） | **TE（Type Enforcement）核心决策依据**。作用于进程时常称 **domain（域）**，作用于资源时称 **type（类型）** | **核心决策依据**，所有 `allow` 与 `neverallow` 都围绕它编写 | **极高（90% 排障都在看它）** |
| `level`（安全级别/类别） | `s0`、`s0:c12,c34`、`s0-s0:c0.c1023` | MLS/MCS 维度；容器（Podman/Docker）与 KVM 用 `c` 类别做多租户强隔离 | 强隔离不同 App 私有数据目录（每 App 分配唯一类别组合，如 `c185,c256`） | 中（容器与 Android App 必看） |

#### 为什么说“文件标签存在哪里”很重要？

在支持扩展属性（xattr）的 Linux 文件系统（ext4、xfs、btrfs、f2fs 等）上，文件的 SELinux 上下文**直接保存在 inode 的扩展属性 `security.selinux` 中**。可以用 `getfattr` 亲眼验证：

```bash
# 查看文件底层的 security.selinux 扩展属性
getfattr -n security.selinux /etc/passwd

# 查看普通系统进程的上下文
cat /proc/self/attr/current
```


对于不支持 xattr 的伪文件系统（如 `proc`、`sysfs`、`tmpfs`）或某些网络共享文件系统（如旧版 NFS/CIFS/VFAT），上下文通常由挂载选项（如 `context=...`）或策略中的 `genfscon` 规则动态赋予。

#### 两个极易混淆的初学者误区

1. **`unconfined_u` 不等于“没有安全限制”**：看到文件标签是 `unconfined_u:object_r:httpd_sys_content_t:s0` 时，无需紧张；在 Linux 默认 `targeted` 策略下，真正决定 `httpd_t` 能不能读这个文件的几乎只有第三段 **`httpd_sys_content_t`**。
2. **文件修改后 `user`、`role` 可能变，但只要 `type` 正确一般就通**：比如管理员用 `cp` 创建的文件通常是 `unconfined_u:object_r:httpd_sys_content_t:s0`，和系统自带的 `system_u:object_r:httpd_sys_content_t:s0` 一样可以被 `httpd_t` 读取。当然，为了整洁规范，通过 `restorecon -RF` 会按策略库将类型一并校准（若加 `-F` 参数连 `user/role/level` 都会强制重置）。

---

### 第 5 课 `【核心必学】` Enforcing / Permissive / Disabled 模式切换与生产红线

SELinux 有三种全局运行模式，它们之间的差别不仅在“拦不拦”，更在“**关机重启后能不能无痛开回来**”。

#### 三种模式核心差异对照表

| 模式 | 策略是否加载 | 是否实际拦截 | 是否记录 `avc: denied` | 能否在线无重启切换 | 新建文件是否打标 | 生产环境评级 |
| --- | --- | --- | --- | --- | --- | --- |
| **Enforcing（强制模式）** | 是 | **是**（拦截并返回 `EACCES`） | 是（`permissive=0`） | 可与 Permissive 互切 | **是** | **唯一推荐** |
| **Permissive（宽容模式）** | 是 | 否（仅告警放行） | 是（`permissive=1`） | 可与 Enforcing 互切 | **是** | 仅限极短时排障/灰度基线 |
| **Disabled（禁用模式）** | **否** | 否 | 否 | **不能**（必须修改配置/内核参数并重启） | **否**（新文件无 xattr） | **严格禁止！** |

#### 常用模式查询与切换命令

```bash
# 查看当前全局模式（输出 Enforcing / Permissive / Disabled）
getenforce

# 查看详细信息（包含加载策略名 targeted/mls 与配置文件模式）
sestatus

# 运行时临时切换到 Permissive（重启失效；生产严禁长期使用！）
setenforce 0

# 运行时立刻恢复 Enforcing
setenforce 1

# 查看永久配置文件（RHEL/Rocky/Fedora）
cat /etc/selinux/config
```


> **特别注意（RHEL 9+ / Fedora 37+ 变化）**：现代发行版已经逐步弃用仅靠 `/etc/selinux/config` 里写 `SELINUX=disabled` 的方式，彻底禁用往往还依赖内核启动参数 `selinux=0`。即便如此，在生产环境**不要去碰它**。

#### 为什么说 `SELINUX=disabled` 是生产环境的“定时炸弹”？

- 假设一台承载核心数据库的服务器，两年前有人为了图省事把它设成 `SELINUX=disabled`。 两年间系统写入了数百万个业务文件、容器镜像层和升级后的二进制包——**这些文件在磁盘上全部缺失 `security.selinux` 扩展属性**（或停留在旧标签）。 某天安全团队做合规整改要求重新开启 SELinux：

1. 直接改为 `Enforcing` 重启，系统极可能因大量文件无标签直接 **Kernel Panic 或无法登录 SSH**；
2. 必须先切 `Permissive` 并创建 `/.autorelabel` 触发全盘重新打标（`fixfiles`）；
3. 对于挂载了 TB 级小文件盘的生产机，**`/.autorelabel` 可能需要耗时数十分钟甚至数小时**，期间服务不可用，且误改的系统目录可能带来二次故障。

#### 更优雅的排障替代方案：局部 Permissive 域

当你需要观察某个服务完整的拒绝链路，又不愿把整台服务器降级为 `setenforce 0` 时，应该使用**局部域宽容**（仅放行这一个域，SSH、数据库、容器等其余域依然严格受控）：

```bash
# 仅让 httpd_t 这一个域进入宽容模式（其他所有服务仍处于 Enforcing！）
semanage permissive -a httpd_t

# 复现业务操作，收集全部相关 AVC 日志
ausearch -m avc -ts recent

# 【排障完毕必须立刻撤销！】
semanage permissive -d httpd_t

# 检查系统中是否还有遗留的局部宽容域（定期巡检项）
semanage permissive -l
```


<details><summary>提醒：Android 手机或车机上能随便 setenforce 0 吗？</summary>

- 在量产 `user` 构建的 Android 设备上，`setenforce 0` 是被严格禁止的（内核甚至可能在编译期关闭开发切换开关，且 SEPolicy 会拦截）。 只有在工程调试用的 `userdebug` / `eng` 构建中，取得 `adb root` 后才允许临时 `setenforce 0` 验证问题归属。

而且 **Android 策略提交前绝对禁止在 `.te` 文件中遗留 `permissive <domain>;`**——在 `user` 构建中这会直接触发构建失败或 CTS 安全测试不通过。
</details>

---

### 第 6 课 `【零基础必修】` 万物皆带标签：ls -Z / ps -eZ / id -Z / ss -tlnpZ 初体验

排查 SELinux 问题有个极省时间的习惯：**在敲传统排查命令时，顺手多加一个大写 `-Z` 参数**。几乎所有主流 GNU/Linux 与 iproute2 工具都原生支持 `-Z` 来展示安全上下文。

#### 排障四剑客 `-Z` 常用命令

```bash
# 1. 查看自己当前 Shell 的安全上下文
id -Z

# 2. 查看文件与目录自身标签（-d 看目录本身，不展开内容）
ls -Zd /var/www/html
ls -Z /var/www/html

# 3. 查看运行中进程的域（domain）
ps -eZ | grep -E "nginx|httpd|sshd|mysqld"

# 4. 查看正在监听的 TCP 端口及其所属进程上下文
ss -tlnpZ
```


#### 从输出中一眼读出“异常信号”

假设你在某台机器上执行 `ps -eZ` 和 `ls -Z`，看到下面两组输出，就能立刻判断系统是否处于健康受限状态：

| 命令输出示例 | 解读与健康评估 |
| --- | --- |
| `system_u:system_r:sshd_t:s0-s0:c0.c1023 1021 ? sshd` | **健康**：`sshd` 通过 systemd 正确进入了受限域 `sshd_t` |
| `unconfined_u:unconfined_r:unconfined_t:s0 4120 pts/0 nginx` | **异常**：有人直接用 root 终端手工拉起了二进制文件（未经过域转换），绕过了 `httpd_t` 保护，可能导致之后写入的文件标签错乱 |
| `system_u:object_r:httpd_sys_content_t:s0 index.html` | **健康**：Web 静态文件带正确只读标签 |
| `unconfined_u:object_r:default_t:s0 app.jar` | **预警**：文件放在非标准根目录，兜底打了 `default_t`，受限服务默认无法读取 |

#### 常用带 `-Z` 选项的命令

```bash
# 创建目录时直接指定上下文（适合初始化脚本）
mkdir -Z -p /srv/demo

# 复制文件时按目标目录默认规则重置上下文（相当于 cp + restorecon）
cp -Z /tmp/index.html /var/www/html/

# 查看磁盘挂载点信息与 SELinux 挂载选项
mount | grep -E "context=|seclabel"

# 在 Android 设备上同样支持 -Z（toybox）
adb shell id -Z
adb shell ps -AZ | grep -i camera
adb shell ls -lZ /dev/binder /data/local/tmp
```


至此，阶段一的 6 课全部结束。本阶段覆盖了“为什么被拦、内核怎么判、标签长什么样、模式红线在哪、怎么用 `-Z` 观测”。接下来进入阶段二，真正动手把 Linux 上最常见的线上故障全部干掉！

---

## 阶段二：入门实战——文件、端口、布尔值与常见服务排障

**80% 以上的 Linux 生产 SELinux 故障，根本不需要写一行 `.te` 策略代码！** 绝大多数问题都只需要动三板斧：**文件上下文（`fcontext` + `restorecon`）**、**布尔开关（`setsebool -P`）**、**端口类型（`semanage port`）**。阶段二逐一拆解。

### 第 7 课 `【核心必学】` chcon 临时改标与 semanage fcontext + restorecon 持久化

初学 SELinux 时最容易犯的错误，就是把 `chcon` 当成 `chmod` 一样到处用——当时业务通了，结果两周后运维跑了一次全盘 `restorecon` 或升级了软件包，网站半夜又 `403` 了。

#### 为什么 `chcon` 只是“贴便利贴”？

- **`chcon`**：只直接改写文件系统上 inode 的 `security.selinux` 扩展属性，**不修改系统策略库里的路径规则（`file_contexts`）**。一旦执行 `restorecon` 或重打标签（`/.autorelabel`），手工改的标签会被瞬间抹平。
- **`semanage fcontext` + `restorecon`**：先把“什么路径对应什么类型”持久化写入本地定制规则库（`/etc/selinux/targeted/contexts/files/file_contexts.local`），再调用 `restorecon` 读取规则库批量落盘。**重启、升级、`restorecon` 全都不会丢！**

#### 对比表格：`chcon` vs `semanage fcontext`

| 维度 | `chcon` | `semanage fcontext` + `restorecon` |
| --- | --- | --- |
| 是否写入策略规则库 | 否（仅改当前磁盘 inode xattr） | **是**（写入 `file_contexts.local`） |
| 经历 `restorecon` 是否保留 | **丢失** | **保留** |
| 经历 `/.autorelabel` 是否保留 | **丢失** | **保留** |
| 适用场景 | 极短时快速验证假设 | **所有正式变更与生产配置** |
| 能否用 `--reference` 参考目录 | 支持（`chcon --reference=src dst`） | 通过明确正则与 `-t <type>` 管控 |

#### 标准持久化操作四步法（必背正则写法）

注意 `semanage fcontext` 的路径参数是**正则表达式**！最经典的错误是忘记写 `(/.*)?`，导致只给目录本身打了标，目录里的文件和子目录全部没生效。

```bash
# 第一步：确认当前路径会匹配哪条规则
matchpathcon /srv/www/myapp
matchpathcon /srv/www/myapp/index.html

# 第二步：新增持久化规则（注意单引号保护正则，(/.*)? 覆盖目录本身及所有子项）
semanage fcontext -a -t httpd_sys_content_t '/srv/www/myapp(/.*)?'

# 若只想改已有自定义规则，把 -a 换成 -m；删除则用 -d
# semanage fcontext -m -t httpd_sys_rw_content_t '/srv/www/myapp/uploads(/.*)?'

# 第三步：按规则库重新打标并输出明细（-R 递归，-F 强制校准四元组，-v 显示过程）
restorecon -RFv /srv/www/myapp

# 第四步：查看本机所有“自定义（非发行版默认）”的文件上下文规则
semanage fcontext -l -C
```


#### 善用 `-e`（equivalence，路径等价映射）省力十倍

如果你的应用整体搬迁到了 `/data/www`（想完全复用 `/var/www` 下几十条官方默认子规则，包括静态目录、CGI、日志、缓存等），不需要一条条抄正则，一条 `-e` 搞定：

```bash
# 让 /data/www 继承 /var/www 的全部默认 SELinux 映射规则
semanage fcontext -a -e /var/www /data/www
restorecon -RFv /data/www
```


<details><summary>坑点排查：为什么我写了 '/srv/www/app/*' 执行 restorecon 却没生效？</summary>

因为 `semanage fcontext` 使用的是 **PCRE 正则表达式**，不是 Shell 通配符！在正则里，`/` 后面的 `*` 表示“零个或多个斜杠”，完全不是匹配任意文件名。正确覆盖“目录本身 + 其下任意层级子文件与子目录”的标准写法永远是 **`'/srv/www/app(/.*)?'`**。

想确认正则写没写对，执行 `restorecon -nRFv /srv/www/app`（加 `-n` 预览不真正修改）即可一眼看出哪些文件会被重标。
</details>

---

### 第 8 课 `【零基础必修】` mv 保留上下文 vs cp 继承父目录：最经典的生产大坑

如果你在生产服务器上问资深 SRE：“SELinux 日常排障排名第一的坑是什么？”十有八九会听到三个字：**“用了 `mv`”**。

#### 底层原理：为什么 `mv` 和 `cp` 行为完全相反？

- **`mv`（同一文件系统内移动）**：底层调用 `rename()` 系统调用，只是修改了目录项（dentry）指向，**inode 编号不变，inode 上的扩展属性 `security.selinux` 原封不动跟着走**！所以从 `/root` 或 `/tmp` 里 `mv` 进 `/var/www/html` 的文件，依然顶着 `admin_home_t` 或 `user_tmp_t` 的帽子。
- **`cp`（新建副本）**：底层在目标目录新建了一个 inode。新建文件的默认上下文通常**继承目标父目录的类型**（或命中策略中的文件名转换规则 `file_trans`）。所以 `cp` 进 `/var/www/html` 的文件会自动变成 `httpd_sys_content_t`。

#### `mv` / `cp` / `install` / `tar` / `rsync` 上下文行为全表

| 命令 / 操作 | 是否保留源文件上下文 | 目标文件最终上下文 | 推荐安全用法 |
| --- | --- | --- | --- |
| `mv src dst`（同分区） | **是（坑点）** | 保持源文件的旧类型 | 移动后立刻执行 `restorecon -RFv dst` |
| `mv src dst`（跨分区） | 先复制后删除，视工具实现可能尝试保留 | 视参数而定，不可靠 | 跨分区移动后同样补 `restorecon -RFv dst` |
| `cp src dst`（新建目标） | 否（默认） | 继承目标父目录类型 | 正常使用；如目标已存在则保留目标原有标签 |
| `cp -a src dst` / `cp -p` | **会保留上下文（坑点）** | 携带源文件的旧类型（包含 xattr） | 若需保留 `rwx` 但重置标签，用 `cp -a --no-preserve=context` 或 `restorecon` |
| `cp -Z src dst` | 否 | 强制按策略库 `file_contexts` 打标 | 推荐用于脚本部署单个配置文件或网页文件 |
| `tar -xvf` | 仅带 `--selinux` 参数才保留 | 默认继承目标父目录 | 解压网站包/配置包后，习惯性跑一次 `restorecon -RFv` |
| `rsync -avz` | 仅加 `-X` 才同步 xattr | 不加 `-X` 时按目标父目录生成 | 同步业务目录时明确决定是否需要 `-X`，避免带入源机 `home_t` |

#### 现场复现与秒修

```bash
# 模拟线上发布翻车：用 cp -a 或 mv 部署配置
touch /tmp/site.conf
ls -Z /tmp/site.conf
# 输出类似 unconfined_u:object_r:user_tmp_t:s0 /tmp/site.conf

mv /tmp/site.conf /etc/nginx/conf.d/site.conf
ls -Z /etc/nginx/conf.d/site.conf
# 依然是 user_tmp_t！Nginx reload 时可能因读不到配置而报错

# 标准修复：按策略库恢复上下文
restorecon -Fv /etc/nginx/conf.d/site.conf
ls -Z /etc/nginx/conf.d/site.conf
# 恢复为 system_u:object_r:httpd_config_t:s0
```


> **发布流水线建议**：任何涉及把构建产物放进 `/etc`、`/var/www`、`/srv`、`/usr/local/bin` 的 Ansible / Shell 部署脚本，都在末尾幂等地加上 `restorecon -RF`（或使用 `ansible.builtin.copy` 的 `setype` 参数），从此彻底告别“上次发版好好的，这次突然挂了”。

---

### 第 9 课 `【核心必学】` 布尔值开关体系：getsebool、setsebool -P 与常见策略开关

如果说 `fcontext` 管的是“文件归谁碰”，那么 **SELinux Boolean（布尔值）** 就是策略开发者提前替你埋好的“场景化功能开关”——不用懂 `.te` 语法，一条命令就能在运行时动态切换一段预设的策略规则（内部对应 `tunable_policy` 条件块）。

#### 查询与持久化修改命令

```bash
# 1. 列出系统全部布尔值及当前状态
getsebool -a

# 2. 按服务关键词筛选（如 httpd / ssh / virt / nfs）
getsebool -a | grep httpd

# 3. 查看布尔值的中文/英文说明与默认状态（-l 列表，-C 仅看已修改项）
semanage boolean -l | grep httpd_can_network_connect
semanage boolean -l -C

# 4. 临时修改（仅内存生效，重启丢失）
setsebool httpd_can_network_connect on

# 5. 【生产标准】持久化修改（加 -P 写入策略库，重启保留）
setsebool -P httpd_can_network_connect on
```

> **提示**：执行 `setsebool -P` 通常会有 1–3 秒停顿，因为它正在重新编译并重载内核中的条件策略块，这是正常现象，切勿中途 `Ctrl+C` 打断。

#### 生产最高频 SELinux 布尔值速查表

| 布尔值名称 | 默认值 | 开启后的含义与典型场景 | 风险评估 |
| --- | --- | --- | --- |
| `httpd_can_network_connect` | `off` | 允许 Web 进程（Nginx/Apache/PHP-FPM）主动外连任意 TCP 端口（反向代理、调用外部 API） | 中（扩大 SSRF 横向移动面） |
| `httpd_can_network_connect_db` | `off` | 仅允许 Web 进程连接数据库端口（MySQL/PostgreSQL/Oracle），**比上一条更收敛** | 低–中（推荐优先使用） |
| `httpd_can_sendmail` | `off` | 允许 Web 应用发送邮件 | 低 |
| `httpd_use_nfs` | `off` | 允许 Web 服务读写挂载的 NFS 共享存储 | 中 |
| `httpd_read_user_content` | `off` | 允许 Web 服务读取用户家目录内容（`user_home_t`） | 中 |
| `httpd_enable_homedirs` | `off` | 允许用户 `~/public_html` 个人站点访问 | 中 |
| `virt_use_nfs` | `off` | 允许 KVM/QEMU 虚拟机使用 NFS 镜像存储 | 低–中 |
| `container_manage_cgroup` | `off` | 允许容器内 systemd 管理 cgroup | 中 |
| `domain_can_mmap_files` | 视版本 | 全局放宽域对文件的 `mmap` 权限 | **高（谨慎开启）** |

#### 最小权限选型心法：能用小开关，别开大开关

举个常见案例：一台运行 PHP 的服务器报错无法连接远程 MySQL（`3306`）。
- 粗暴做法：开 `httpd_can_network_connect on`（它顺带把访问内网任意端口、Redis、云元数据 `169.254.169.254` 的通道全打开了）；
- 精细做法：先检查是否只需开 **`httpd_can_network_connect_db on`**，它只允许连接被标记为数据库端口类型的目标（如 `mysqld_port_t`、`postgresql_port_t`），攻击面小得多。

<details><summary>注意：为什么开启布尔值后，还是觉得不如直接改文件标签干净？</summary>

某些布尔值（例如 `httpd_unified`）为了图省事，会把多种本应分离的内容类型合并放行，直接削弱了“只读代码 vs 可写上传目录”的隔离边界。**优先级原则**：能靠精准 `fcontext` 解决的绝不开宽泛布尔值；能开专用小布尔值（如 `httpd_can_network_connect_db`）的绝不开通用大布尔值（如 `httpd_can_network_connect`）。
</details>

---
### 第 10 课 `【核心必学】` 非标端口治理：semanage port 解决 SSH 与 Web 改端口报错

- 出于安全基线或端口复用需求，运维经常把 SSH 从 `22` 改到 `2222`，或者让 Nginx 监听 `8088`、`8443`、`9000`。 修改完配置文件重启服务，却得到一行 `Permission denied` 或 `cannot assign/bind socket`。
- 此时防火墙早已放行，罪魁祸首往往是 **SELinux 端口类型映射**。

#### 查看系统已登记的端口类型

```bash
# 查看 SSH 允许绑定的端口
semanage port -l | grep -w ssh_port_t

# 查看 HTTP/Nginx 允许绑定的端口
semanage port -l | grep -w http_port_t

# 查看某个特定端口（如 8080、2222、9000）当前归属什么类型
semanage port -l | grep -E '\b(2222|8080|9000)\b'
```


你会看到：`8080` 通常已经在 `http_cache_port_t` 中（或 `http_port_t`），而 `2222` 根本没在 `ssh_port_t` 名单里，落入了兜底类型 `unreserved_port_t`。

#### 新增（`-a`）、修改（`-m`）与删除（`-d`）端口映射

```bash
# 案例 1：允许 SSH 监听非标端口 2222
semanage port -a -t ssh_port_t -p tcp 2222

# 案例 2：允许 Nginx/Apache 监听 8443 或一段范围端口
semanage port -a -t http_port_t -p tcp 8443
semanage port -a -t http_port_t -p tcp 18080-18085

# 案例 3：如果执行 -a 时报错 "Port tcp/9000 already defined"
# 说明该端口已属于某个旧类型（例如 cslistener_port_t），应先确认影响再用 -m 修改
semanage port -m -t http_port_t -p tcp 9000

# 案例 4：查看本机所有自定义端口变更（非常便于交接和迁移）
semanage port -l -C

# 案例 5：回滚删除某条自定义端口映射
semanage port -d -t ssh_port_t -p tcp 2222
```


#### 常见服务端口类型对照表

| 服务 / 守护进程 | 进程域 | 标准端口类型 | 典型默认端口 |
| --- | --- | --- | --- |
| OpenSSH | `sshd_t` | `ssh_port_t` | `tcp/22` |
| Nginx / Apache | `httpd_t` | `http_port_t` | `tcp/80, 443, 488, 8008, 8009, 8443, 9000` |
| MySQL / MariaDB | `mysqld_t` | `mysqld_port_t` | `tcp/1186, 3306, 63132-63164` |
| PostgreSQL | `postgresql_t` | `postgresql_port_t` | `tcp/5432` |
| Redis | `redis_t` | `redis_port_t` | `tcp/6379, 16379` |
| DNS（BIND） | `named_t` | `dns_port_t` | `tcp/udp 53` |
| SMTP（Postfix） | `postfix_master_t` | `smtp_port_t` | `tcp/25, 465, 587` |

> **关键警示**：当你发现某个端口已被其他类型占用而提示 `already defined` 时，**先查清楚宿主机上有没有其他服务正在使用那个旧类型**。`semanage port -m` 会把端口的归属权改写给新类型，如果旧服务也在等这个端口类型，可能会引发连锁拒绝。

---

### 第 11 课 `【核心必学】` Nginx / Apache 与 PHP 典型排障：静态目录、上传目录与反代

Web 技术栈（Nginx / Apache + PHP-FPM）是 SELinux 实战频率最高的战场。这一课把最常见的 4 个故障场景串成一套完整演练脚本，让你一次掌握只读/可写分离、日志目录与反向代理。

#### 场景 A：自定义静态网站根目录 `/srv/web/prod` 报 403

```bash
# 查看拒绝日志
ausearch -m avc -ts recent | audit2why

# 持久化打标为只读内容类型
semanage fcontext -a -t httpd_sys_content_t '/srv/web/prod(/.*)?'
restorecon -RFv /srv/web/prod
```

#### 场景 B：Laravel / WordPress 无法写入 `uploads/`、`storage/` 或 `cache/`

**切记不要把整个站点目录都改成 `httpd_sys_rw_content_t`！** 这样一旦某个上传插件有漏洞，攻击者就能直接覆盖你的 `index.php` 核心代码。正确的最小权限隔离是**“代码只读、数据可写”**：

```bash
# 整个代码根目录保持只读 httpd_sys_content_t
semanage fcontext -a -t httpd_sys_content_t '/srv/web/prod(/.*)?'

# 仅对上传目录与缓存目录叠加更具体的可写规则
# （SELinux fcontext 自动优先匹配更长、更精确的路径正则）
semanage fcontext -a -t httpd_sys_rw_content_t '/srv/web/prod/uploads(/.*)?'
semanage fcontext -a -t httpd_sys_rw_content_t '/srv/web/prod/storage(/.*)?'

restorecon -RFv /srv/web/prod
```

#### 场景 C：自定义日志目录 `/data/logs/nginx` 导致 Nginx 启动失败

```bash
semanage fcontext -a -t httpd_log_t '/data/logs/nginx(/.*)?'
restorecon -RFv /data/logs/nginx
```

#### 场景 D：Nginx 反向代理到本机后端 `http://127.0.0.1:8088` 返回 `502 Bad Gateway`

查 Nginx `error.log` 看到 `connect() to 127.0.0.1:8088 failed (13: Permission denied)`。这正是 SELinux 拦截了 `httpd_t` 的 `name_connect`：

```bash
# 1. 开启 Web 外连布尔值
setsebool -P httpd_can_network_connect on

# 2. 若需进一步收紧或端口不在 http_port_t，可核对端口标签
semanage port -l | grep -E '\b8088\b'
```

#### Web 栈常用 SELinux 文件类型分工表

| 用途 | 推荐 SELinux 类型 | 读写权限（对 `httpd_t`） |
| --- | --- | --- |
| 静态 HTML/CSS/JS 与 PHP 源码 | `httpd_sys_content_t` | 只读（防止 WebShell 篡改业务代码） |
| 上传文件、运行缓存、Session | `httpd_sys_rw_content_t` | 读写（仅限明确的子目录） |
| Nginx/Apache 配置文件 | `httpd_config_t` | 只读 |
| Nginx/Apache 访问与错误日志 | `httpd_log_t` | 追加/写入 |
| CGI / 可执行脚本 | `httpd_sys_script_exec_t` | 读取并执行 |

<details><summary>排查彩蛋：为什么 Nginx 有时候连 TLS 私钥 /data/ssl/site.key 都读不了？</summary>

放证书和私钥到非标准目录时，私钥如果带着 `admin_home_t` 或 `user_tmp_t`，`httpd_t` 会被拦截。建议把 TLS 证书放在标准目录 `/etc/pki/tls/`（或 `/etc/ssl/certs`），如果必须放自定义目录，则为其配置 `httpd_config_t` 或 `cert_t`，同时配合 `chmod 600`（DAC 属主 `root`，Nginx master 启动时以 root 读取后再 drop 权限）。
</details>

---
### 第 12 课 `【进阶精通】` SSH、MySQL/MariaDB 与 NFS 共享目录综合排障实战

脱离了 Web 栈，数据存储与远程登录同样是 SELinux 高频雷区。下面拆解三个生产中最容易踩坑的典型案例。

#### 案例 1：SSH 公钥免密登录始终提示输入密码

明明 `.ssh/authorized_keys` 是 `600`、`.ssh` 是 `700`，甚至 `PermitRootLogin` 也确认无误，SSH 就是不认公钥！此时检查 `/var/log/audit/audit.log` 和 `ls -Za /home/ops/.ssh`：

- 常见成因：自动化脚本或手工拷贝把 `.ssh` 弄成了 `default_t` / `user_home_t`（而非 `ssh_home_t`）。
- 一招修复：

```bash
ls -Za /home/ops/.ssh
restorecon -RFv /home/ops/.ssh
```


如果公司把 `AuthorizedKeysFile` 迁到了自定义路径（例如 `/etc/ssh/authorized_keys/%u`），别忘了用 `semanage fcontext` 给它打上 `ssh_home_t` 或检查策略是否允许 `sshd_t` 读取。

#### 案例 2：将 MySQL / MariaDB 数据目录迁到 `/data/mysql` 后无法启动

把 `/var/lib/mysql` 挪到新挂载的 SSD 数据盘 `/data/mysql` 后，执行 `systemctl start mysqld` 报错失败。这是标准路径规则没有同步覆盖自定义盘的典型症状：

```bash
# 查看错误原因（会看到 mysqld_t 访问 default_t 被拒）
ausearch -m avc -ts recent | audit2why

# 方案 A（推荐）：使用等价映射直接继承 /var/lib/mysql 全部规则
semanage fcontext -a -e /var/lib/mysql /data/mysql
restorecon -RFv /data/mysql

# 方案 B：显式声明数据目录类型（若仅有单个数据目录）
# semanage fcontext -a -t mysqld_db_t '/data/mysql(/.*)?'
# restorecon -RFv /data/mysql

# 若将慢查询/错误日志也放到了 /data/logs/mysql，则单独标记为 mysqld_log_t
semanage fcontext -a -t mysqld_log_t '/data/logs/mysql(/.*)?'
restorecon -RFv /data/logs/mysql
```


#### 案例 3：NFS 挂载盘上的文件标签全是 `nfs_t`，服务拒绝读写

NFSv3 默认不支持在服务端与客户端之间完整透传 SELinux 扩展属性，挂载到客户端后整块目录通常被统一标成 `nfs_t`。直接给 `httpd_t` 或 `mysqld_t` 写手写策略大可不必，官方已提供专门开关：

```bash
# 按需开启对应服务的 NFS 布尔开关
getsebool -a | grep nfs

# 例如：允许 Web 服务访问 NFS
setsebool -P httpd_use_nfs on

# 例如：允许 KVM 虚拟机读取 NFS 磁盘镜像
setsebool -P virt_use_nfs on

# 如确定整块挂载盘专供单一服务使用，也可在 /etc/fstab 用 context= 挂载选项指定
# 10.0.0.10:/export/web  /mnt/web  nfs  defaults,context="system_u:object_r:httpd_sys_content_t:s0"  0 0
```


> **NFSv4.2 进阶提示**：在 RHEL 8/9 之间使用 NFSv4.2 时，内核已支持 **Labeled NFS（`security_label`）**，可在服务端与客户端间真实传递 `security.selinux` 上下文，从而不要把整块共享盘笼统放行给所有服务。

---

### 第 13 课 `【核心必学】` 阶段复盘：排障决策树与上下文校验闭环

学会了一堆命令后，最怕临场乱敲。这一课把从“业务报错”到“验证关闭”的完整闭环画成一张标准流程，让你以后遇到任何 SELinux 问题都能 5 分钟内定位根因。

> 🖼️ **配图占位（P-633）**：`assets/illustrations/selinux-linux-android-zero-to-master-course/02-selinux-context-avc-pipeline.webp`（16:9）—— 安全上下文四元组（user:role:type:level）校验、AVC 缓存查询与 auditd 日志解码排障闭环图。

#### 黄金五步排障决策树

```text
业务报 Permission denied / 403 / 启动失败
  │
  ├─ 第 1 步：查 DAC 与基础配置
  │    （rwx、属主、父目录 x 位、端口冲突、防火墙）
  │    └─ 若 audit.log 无新增 avc: denied → 先排除 DAC/应用配置！
  │
  ├─ 第 2 步：抓 AVC 证据（绝不盲猜）
  │    ausearch -m avc -ts recent | audit2why
  │    （若链路长且被首错阻断，仅临时 semanage permissive -a <domain>）
  │
  ├─ 第 3 步：优先用“三板斧”解决（覆盖 80%+ 场景）
  │    ├─ 文件/目录类型不对？ → semanage fcontext + restorecon -RFv
  │    ├─ 非标端口绑定被拒？ → semanage port -a/-m -t <port_type>
  │    └─ 标准跨边界能力关闭？ → setsebool -P <bool> on
  │
  ├─ 第 4 步：确实超出官方策略设计（< 20% 场景）
  │    └─ 进入阶段三：人工编写最小权限 .te 模块（拒绝无脑 audit2allow -M）
  │
  └─ 第 5 步：复核、回收宽容域与回归验证
       ├─ 若曾局部 permissive，立刻 semanage permissive -d <domain>
       ├─ 核对 getenforce 为 Enforcing、semanage permissive -l 为空
       └─ 验证业务功能完整 + 观察 10 分钟无新增预期外 AVC
```

#### 阶段二常用排障命令速查对照表

| 排查目标 | 推荐命令 | 注意事项 |
| --- | --- | --- |
| 检查刚刚发生的拒绝事件 | `ausearch -m avc -ts recent` | `recent` 默认近 10 分钟 |
| 翻译拒绝原因（只读分析） | `ausearch -m avc -ts recent \| audit2why` | 它会告诉你是否只需改布尔值或 `restorecon` |
| 对比本机所有定制修改 | `semanage export` | 可备份导入到新机器，便于运维迁移 |
| 预演重新打标（不落盘） | `restorecon -nRFv /target/dir` | 变更前确认影响面 |
| 查看与默认不同的文件标签 | `semanage fcontext -l -C` | `-C` = Local Customizations |

<details><summary>自查练习：执行 semanage export 有什么妙用？</summary>

`semanage export` 会把你在当前机器上做的所有持久化 SELinux 定制（包括自定义 `fcontext`、`port`、`boolean`、`permissive` 域等）导出成一段纯文本命令脚本。你可以把它纳入配置管理（Git 仓库 / Ansible / 变更单留档），在新机器灾备重建时直接执行 `semanage import -f backup.selinux` 一键复原全部安全基线。
</details>

---
## 阶段三：进阶治理——AVC 日志解码与手写高质量 .te 策略模块

当“三板斧”（文件标签、端口、布尔值）确实覆盖不了你的自研业务、私有协议或 Android HAL 需求时，就需要真正看懂日志并亲手编写最小权限策略。阶段三带你跨过从“会排障”到“能写策略”的分水岭。

### 第 14 课 `【核心必学】` 逐字段解剖 avc: denied 日志：Linux audit 与 Android logcat

很多初学者看到一整行密密麻麻的 `avc: denied` ，可直接拆解为标准结构：“**谁（scontext）对哪个对象（tcontext, tclass）请求什么动作（perms），被拦没拦（permissive）**”。

#### 真实 Linux `audit.log` 示例解剖

```text
type=AVC msg=audit(1735391204.112:842): avc:  denied  { read } for  pid=2140 comm="nginx" name="index.html" dev="nvme0n1p2" ino=1048921 scontext=system_u:system_r:httpd_t:s0 tcontext=unconfined_u:object_r:admin_home_t:s0 tclass=file permissive=0
```


#### 真实 Android `logcat` 示例解剖

```text
08-19 14:22:18.305   612   612 W hal_camera_defa: type=1400 audit(0.0:194): avc:  denied  { read write open } for  name="video99" dev="tmpfs" ino=18234 scontext=u:r:hal_camera_default:s0 tcontext=u:object_r:device:s0 tclass=chr_file permissive=0
```


#### 逐字段字典对照表

| 日志字段 | 示例取值 | 精确含义 | 排障用法 |
| --- | --- | --- | --- |
| `audit(时间戳:序列号)` | `1735391204.112:842` | Unix 秒级时间戳与同事件关联序列号 | 序列号相同代表同一次系统调用产生的关联记录（如 `AVC` + `SYSCALL` + `PATH`） |
| `denied { ... }` | `{ read write open }` | 内核拒绝的**精确权限集合** | 写 `allow` 规则时放在末尾大括号内 |
| `pid` / `uid` | `pid=2140` / `uid=10185` | 发起请求的进程号与 Linux UID | 定位是哪个服务实例或哪个 Android App |
| `comm` | `"nginx"` | 发起进程短命令名（最多 15 字节） | 辅助识别进程（Android 日志中常被截断为 15 字符） |
| `name` / `path` | `"index.html"` | 被访问文件名或路径（常只记录 basename） | 结合 `dev`/`ino` 可反查全路径：`find / -inum 1048921` |
| `dev` / `ino` | `"nvme0n1p2"` / `1048921` | 所在块设备与 inode 编号 | 在 `name` 只有文件名时精确定位文件位置 |
| `scontext` | `system_u:system_r:httpd_t:s0` | **源上下文（Subject）** | 第三段就是 `allow` 规则的第一参数（源域） |
| `tcontext` | `unconfined_u:object_r:admin_home_t:s0` | **目标上下文（Object）** | 第三段就是 `allow` 规则的第二参数（目标类型） |
| `tclass` | `file` / `chr_file` / `tcp_socket` / `service_manager` | **客体类别（Object Class）** | 决定冒号后的类别，区分普通文件、目录、字符设备、套接字等 |
| `permissive` | `0` 或 `1` | `0` = Enforcing 已拦截；`1` = Permissive 仅记录放行 | 判断当前报错到底是不是真的由这条拒绝触发 |

#### 技巧：日志里只有 `name="config.yml"`，怎么找完整路径？

内核出于性能考虑，`avc` 行常常只记录文件短名，不打印全路径。Linux 上有两个绝招：

```bash
# 绝招 1：用 audit 序列号联查同一事件的 SYSCALL / PATH / CWD 记录
ausearch -a 842

# 绝招 2：直接按 inode 反查（配合 -xdev 限定在同一分区，速度快）
find /srv -xdev -inum 1048921 -ls
```


另外，也可以随时回到第 1 课嵌入的交互实验室「① AVC 日志逐字段解码器」，直接粘贴日志行自动高亮解析四元组和推荐修复命令。

---

### 第 15 课 `【核心必学】` 排障工具链全家桶：auditd、ausearch、sealert 与 audit2why

单靠肉眼 `grep audit.log` 效率太低。Linux 发行版已经配备了一套成熟的分层工具链，各自负责“采集 → 检索 → 翻译 → 建议”。

| 工具名称 | 所属软件包（RHEL/Rocky） | 核心作用 | 是否会修改系统策略 |
| --- | --- | --- | --- |
| `auditd` | `audit` | 后台审计守护进程，把内核事件写入 `/var/log/audit/audit.log` | 否 |
| `ausearch` | `audit` | 按事件类型（`-m avc`）、时间（`-ts`）、进程名（`-c`）、序列号（`-a`）精确检索 | 否 |
| `aureport` | `audit` | 生成 AVC 汇总统计报表（适合每日巡检与趋势分析） | 否 |
| `sealert` | `setroubleshoot-server` | 人类友好型诊断顾问，直接给出置信度评分与推荐命令 | 否 |
| `audit2why` | `policycoreutils-python-utils` | 把 `avc: denied` 翻译成“缺布尔值 / 缺 allow / 被 neverallow 拦” | 否 |
| `audit2allow` | `policycoreutils-python-utils` | 根据日志反推 `.te` 规则草稿（**必须人工审查，严禁盲目安装！**） | 仅加 `-M` 并执行 `semodule -i` 才改 |

#### 高效排查组合拳命令

```bash
# 1. 确认 auditd 正在运行（如果没跑，AVC 会散落在 journald/dmesg 中）
systemctl status auditd

# 2. 按时间窗口 + 进程名检索
ausearch -m avc -ts today -c nginx

# 3. 汇总今日拒绝次数排行榜（快速发现刷屏告警源）
aureport -a --summary

# 4. 一键把最近拒绝翻译为原因说明（强烈推荐排障第一步）
ausearch -m avc -ts recent | audit2why

# 5. 如果服务器安装了 setroubleshoot-server，生成可读诊断报告
sealert -a /var/log/audit/audit.log

# 6. 如果机器精简安装没装 auditd，从 journald 提取内核 AVC
journalctl -k -g "avc:.*denied" --since "30 min ago"
```


#### 读懂 `audit2why` 输出的 4 类典型结论

1. **`Missing type enforcement (TE) allow rule`**：策略里真的缺少对应 `allow`，需先确认文件标签（`ls -Z`）是否本来就错了，确认标签无误后再考虑写 `.te`。
2. **`One of the booleans must be set`**：官方早为你准备了布尔开关，`audit2why` 会直接点名布尔值名称（如 `httpd_can_network_connect`）。
3. **`Constrain violation`（约束冲突）**：常见于 MCS/MLS 类别不匹配（例如容器挂卷忘了 `:z`/`:Z`，或者 `level` 不同）。
4. **`Unknown` 或 `permissive=1`**：检查是否是特殊属性或已被其他约束拦截。

> **生产提示**：`setroubleshoot-server` 在极高并发告警的服务器上会消耗不少 CPU 去逐条分析。很多加固基线要求生产机不常驻运行 `setroubleshootd`，而改用无守护进程的 `ausearch` + `audit2why` 离线排查。

---

### 第 16 课 `【核心必学】` 反模式警示：为什么严禁直接 audit2allow -a -M 一键放行

在网上搜 SELinux 报错教程时，出现频率第二高的毒药命令就是（第一名是 `setenforce 0`）：

```bash
# 【反面教材！生产严禁不经审核直接执行！】
audit2allow -a -M mypol
semodule -i mypol.pp
```


这句话看似“优雅”，实际上是在给你的系统埋下极其隐蔽的越权隐患！

#### 直接 `audit2allow -a -M` 的四大致命缺陷

1. **`-a` 把全机历史垃圾全吞进去**：它不仅扫描你当前排查的服务，还把过去几天里所有无关服务、甚至攻击者探测失败留下的 `avc: denied` **一股脑全部放行**。
2. **会把“错标签”固化成“危险策略”**：假设你把 `/root/index.html` 用 `mv` 移到了 Nginx 目录，`audit2allow` 根本不会告诉你“文件放错了，该 `restorecon`”，它只会傻傻生成一句：
   ```text
   allow httpd_t admin_home_t:file { read open getattr };
   ```

   这一句话直接**授权 Nginx 读取整台服务器管理员家目录里的所有文件（包括 SSH 私钥）**。
3. **无视现成布尔值与端口体系**：遇到外连或非标端口，它往往生成宽泛的 `unreserved_port_t` 放行，而不是精确的 `semanage port` 或布尔开关。
4. **可能生成跨服务越权组合**：某些宽泛权限（如 `dac_override`、`execmem`、`sys_admin`）一旦被机械复制进 `.te`，就等于拆掉了 SELinux 最核心的纵深防御。

#### 正确打开方式：把 `audit2allow` 当“草稿纸”，不当“编译器”

```bash
# 正确姿势 1：只用标准输入喂入精确过滤后的日志，且只打印到屏幕看（不加 -M）
ausearch -m avc -ts recent -c my_daemon | audit2allow -w -R

# -w（why）先看解释；-R（reference）尝试生成更安全的官方接口宏而不是裸 allow
```


#### 审核任何自动生成 `.te` 的 5 道红线（一票否决）

| 检查项 | 高危信号（直接打回） | 正确替代方案 |
| --- | --- | --- |
| 目标类型是否是兜底/敏感目录 | `default_t`、`admin_home_t`、`user_home_t`、`tmp_t`、`unlabeled_t` | 先给业务文件定义专属类型并 `semanage fcontext` + `restorecon` |
| 源域是否是特权/宽泛域 | `unconfined_t`、`kernel_t`、`init_t` | 确认进程启动方式与域转换是否正确 |
| 权限里是否有高危能力 | `dac_override`、`sys_admin`、`sys_ptrace`、`execmem`、`execute_no_trans` | 逐一核实程序为什么申请它（往往是权限配置不当引发的副产物） |
| 端口规则是否是通配端口 | `allow xxx unreserved_port_t:tcp_socket name_bind` | 用 `semanage port` 给业务端口分配专属端口类型 |
| 规则是否能被布尔值替代 | 手写 `httpd_t` 外连规则 | 直接用 `setsebool -P httpd_can_network_connect_db on` |

<details><summary>经验之谈：如何用“增量排障”防止策略里混入旧错误？</summary>

在测试机复现问题前，记录当前时间（如 `date "+%H:%M:%S"`），或者记下最新一条 audit 事件时间。复现完操作后，只用 `ausearch -m avc -ts 14:20:00` 精准提取这一段时间窗口内的拒绝事件。**永远不要用 `-a` 扫全量历史日志。**
</details>

---

### 第 17 课 `【进阶精通】` Type Enforcement 核心语法：type、attribute、allow 与 dontaudit

`.te`（Type Enforcement）文件结构清晰，它的核心词汇只有不到 10 个关键词。这一课把 `.te` 的骨架一次性拆透。

#### 一条标准规则的通用语法

```text
规则动词  源类型/属性  目标类型/属性 : 客体类别 { 权限列表 };
```


#### 五大核心规则动词对照表

| 规则动词 | 语义 | Linux / Android 典型用法 |
| --- | --- | --- |
| `allow` | 允许源域对目标客体执行指定权限 | `allow myapp_t myapp_data_t:file { getattr open read };` |
| `dontaudit` | **仍旧拒绝**，但不往日志里写 `avc: denied` | 屏蔽无害的程序探测噪音（如尝试读可选配置或 `/proc` 探针），避免淹没真实告警 |
| `auditallow` | 允许操作，但**每次都强制写审计日志** | 对极敏感操作（如修改关键配置、调用调试节点）留存强审计证据 |
| `neverallow` | **编译期断言铁律**：禁止任何策略出现匹配 `allow` | 策略一旦违规直接编译报错（在 Android AOSP 中是 CTS/VTS 生命线） |
| `type_transition` | 定义新进程域转换或新创建文件的默认类型 | 进程执行二进制时从父域自动切入子域，或在指定目录下建文件自动贴新标签 |

#### `type` 与 `attribute`：面向集合的优雅抽象

如果每新增一个应用，都要给它手写“允许读 libc、允许写 stdout、允许访问随机数设备”等上百条规则，策略很快就会爆炸。SELinux 用 **`attribute`（属性）** 实现了类似“接口/标签组”的机制：

```text
# 声明一个类型并让它加入属性集合（逗号分隔）
type myapp_data_t, file_type, data_file_type;

# 给整个属性集合授权（未来任何新类型只要声明了 data_file_type 即可继承或受 neverallow 约束）
allow backup_t data_file_type:file { getattr open read };

# 在规则中还可以使用减号排除个别例外（常见于 Android neverallow）
neverallow { domain -init -system_server } system_data_file:dir write;
```


#### 常见权限集与宏观缩写

| 客体类别（tclass） | 常见原子权限 | 常用含义说明 |
| --- | --- | --- |
| `file` | `getattr` `open` `read` `write` `append` `create` `unlink` `rename` `ioctl` `lock` `map` | 普通文件生命周期与内存映射 |
| `dir` | `getattr` `open` `read` `search` `add_name` `remove_name` `create` `rmdir` `write` | **注意**：Linux 上新建文件不仅要文件权限，还要父目录的 `write` + `add_name`。 |
| `chr_file` | `getattr` `open` `read` `write` `ioctl` `map` | 字符设备节点（如 `/dev/video*`、`/dev/binder`、传感器节点） |
| `tcp_socket` | `create` `bind` `connect` `listen` `accept` `name_bind` `name_connect` `getopt` `setopt` | 网络套接字控制 |
| `capability` | `net_bind_service` `setuid` `setgid` `chown` `kill` | 进程所需的 Linux 特权能力（尽量保持为空） |

> **排障小窍门**：看到 `dontaudit` 把日志隐藏了，怎么临时把“被静音的拒绝”全部打开排查隐蔽故障？Linux 上执行 **`semodule -DB`**（Disable dontaudit），排查完立刻执行 **`semodule -B`** 恢复！注意 `semodule -DB` 会让日志量瞬间飙升，仅在短时排障窗口开启。

---

### 第 18 课 `【进阶精通】` 手写模块化策略三件套：.te、.fc 与 .if 接口文件实战
#### 核心内容

**一句话：手写模块化策略三件套：.te、.fc 与 .if 接口文件实战。**

当你要为企业内部自研守护进程（例如一个收集指标的 `acme_agent`）构建正式 SELinux 策略时，规范的做法是组织一个标准的**策略模块三件套**：

- **`acme_agent.te`**（Type Enforcement）：定义进程域、文件类型及最小权限规则；
- **`acme_agent.fc`**（File Contexts）：定义该程序二进制、配置、数据、日志文件的持久化标签；
- **`acme_agent.if`**（Interface，可选）：对外暴露安全接口宏，方便其他模块受控访问 `acme_agent` 的资源而不必直接引用其内部类型。

#### 完整最小权限示例：`acme_agent`（只读配置 + 可写自有数据 + 禁碰他物）

**1. 源码文件 `acme_agent.te`（精简可编译版结构）**：

```text
module acme_agent 1.0.0;

require {
    type init_t;
    type bin_t;
    type var_lib_t;
    type var_log_t;
    type node_t;
    type unreserved_port_t;
    class file { getattr open read write append create unlink execute entrypoint };
    class dir { getattr open read search write add_name remove_name };
    class tcp_socket { create bind connect listen accept name_bind getopt setopt read write };
    class process { transition };
}

# 声明专属域与专属类型（不复用 default_t / var_lib_t！）
type acme_agent_t;
type acme_agent_exec_t;
type acme_agent_conf_t;
type acme_agent_data_t;
type acme_agent_log_t;

# 示例：允许自有域读写自有数据目录与日志（不含任何宽泛类型）
allow acme_agent_t acme_agent_conf_t:dir { getattr open read search };
allow acme_agent_t acme_agent_conf_t:file { getattr open read };

allow acme_agent_t acme_agent_data_t:dir { getattr open read search write add_name remove_name };
allow acme_agent_t acme_agent_data_t:file { getattr open read write create unlink };

allow acme_agent_t acme_agent_log_t:dir { getattr search write add_name };
allow acme_agent_t acme_agent_log_t:file { getattr open append create };

# 禁止写入二进制本身与配置目录——即使服务被攻破也无法自我持久化篡改！
```

*(提示：在生产 RHEL 完整 Reference Policy 开发环境中，通常使用 `policy_module(acme_agent, 1.0.0)` 搭配 `domain_type()`、`files_type()`、`init_daemon_domain()` 等标准宏，避免手写冗长 `require {}` 块)*

**2. 上下文文件 `acme_agent.fc`**：

```text
/usr/local/bin/acme-agent       --    gen_context(system_u:object_r:acme_agent_exec_t,s0)
/etc/acme-agent(/.*)?                 gen_context(system_u:object_r:acme_agent_conf_t,s0)
/var/lib/acme-agent(/.*)?             gen_context(system_u:object_r:acme_agent_data_t,s0)
/var/log/acme-agent(/.*)?             gen_context(system_u:object_r:acme_agent_log_t,s0)
```

注意第一行中间的 `--`：它表示只匹配**普通文件（regular file）**；`-d` 表示目录，`-l` 表示软链接，`-c` 表示字符设备。

**3. 接口文件 `acme_agent.if`（按需对外开放只读监控接口）**：

```text
# summary: ACME Agent monitoring policy interface.

interface(`acme_agent_read_data',`
    gen_require(`
        type acme_agent_data_t;
    ')
    allow $1 acme_agent_data_t:dir { getattr open read search };
    allow $1 acme_agent_data_t:file { getattr open read };
')
```

> **架构设计准则**：不要为了省事直接让 `myapp_t` 复用 `initrc_t` 或 `unconfined_t`。哪怕从最小可用的一小份 `acme_agent.te` 开始，也能把服务牢牢关在自己的沙箱笼子里，后续通过 RPM / 配置管理持续迭代。

---
### 第 19 课 `【进阶精通】` 编译、打包、加载与回滚：checkmodule、semodule_package 与 semodule

写好 `.te` 与 `.fc` 后，怎么安全地编译成内核可加载的策略模块（`.pp`），又怎么在发现问题时 **5 秒内干净回滚**？这一课给出完整的工程流水线。

#### 三步编译打包流水线（Linux 模块化策略）

```bash
# 1. 将 .te 源码编译为二进制中间模块 .mod
#    -M 表示启用 MLS/MCS 支持，-m 表示构建为可加载模块（非 base 策略）
checkmodule -M -m -o acme_agent.mod acme_agent.te

# 2. 将 .mod（与可选的 .fc）打包为最终策略包 .pp
semodule_package -o acme_agent.pp -m acme_agent.mod -f acme_agent.fc

# 3. 安装并激活策略包（高优先级默认 400，不覆盖官方 priority 100 的基础模块）
semodule -i acme_agent.pp

# 4. 如果携带了 .fc，别忘了让文件上下文真正落盘！
restorecon -RFv /usr/local/bin/acme-agent /etc/acme-agent /var/lib/acme-agent /var/log/acme-agent
```


#### 如果使用 Reference Policy 宏（`policy_module(...)`）

在安装了 `selinux-policy-devel` 的 RHEL / Rocky / Fedora 开发机上，推荐使用官方 Makefile 一步编译：

```bash
# 安装开发头文件（仅构建机需要，生产机只需最终 .pp 包）
dnf install -y selinux-policy-devel

# 使用系统 Makefile 一键编译 .te + .fc + .if -> .pp
make -f /usr/share/selinux/devel/Makefile acme_agent.pp
```


#### 策略模块日常运维与回滚管理

| 运维动作 | 命令 | 工程说明 |
| --- | --- | --- |
| 列出全部模块与优先级 | `semodule -lfull` | 查看是否存在同名覆盖或遗留旧测试模块 |
| 查看自定义模块（priority ≥ 400） | `semodule -lfull \| awk '$1 >= 400'` | 审计生产机上到底额外装了哪些策略 |
| 临时禁用模块（不删除） | `semodule -d acme_agent` | 排查某模块是否引发副作用 |
| 重新启用被禁用的模块 | `semodule -e acme_agent` | 恢复生效 |
| **彻底回滚/卸载模块** | `semodule -r acme_agent` | 紧急回滚最常用命令，秒级生效 |
| 升级覆盖已有模块 | `semodule -X 400 -i acme_agent.pp` | 建议显式递增 `.te` 版本号并留存旧 `.pp` 包 |
| 导出模块源码核查（CIL） | `semodule -c -E acme_agent` | 在机器上反查某已安装模块到底放行了什么。 |

<details><summary>回滚彩蛋：semodule -r 卸载后，之前打过标的文件会自动变回去吗？</summary>

策略模块卸载后，配套的 `.fc` 规则确实从规则库移除了，但磁盘上的文件 inode 依然保留当时的 `security.selinux` 扩展属性！所以完整回滚包含两步：① `semodule -r <模块名>`；② 对相关业务路径补跑一次 `restorecon -RFv <路径>`（若原本是自定义目录，会恢复为父目录默认类型）。
</details>

---

### 第 20 课 `【进阶精通】` 现代策略底层：CIL（Common Intermediate Language）与优先级管理

- 从 RHEL 7/8 与 Android 8（Oreo）开始，SELinux 策略工具链完成了一次静默但意义深远的底层升级——引入了 **CIL（Common Intermediate Language，通用中间语言）**。
- 即使你不直接手写 CIL，也必须看懂它，因为**排查策略覆盖冲突、Android Treble 分层拼装和导出运行中模块内容，底层全靠 CIL**。

#### 为什么需要 CIL？

传统 `.pp` 模块在编译期就把所有宏展开成了死板的二进制结构，跨模块依赖脆弱、难以做全局重写与分层升级（尤其是 Android 系统分区 `system` 与厂商分区 `vendor` 独立 OTA 升级时，老方案根本玩不转）。CIL 带来三大优势：

1. **纯文本 S-expression 语法**：结构清晰、便于版本对比、支持声明命名空间（`block`）和可选块（`optional`）；
2. **延迟链接（Late Binding）**：所有模块可以先独立编译成 CIL，最终由 `secilc` 或 `semodule` 统一合成内核二进制策略并集中校验 `neverallow`；
3. **优先级层叠（Module Priority）**：Linux 上每个模块都有一个数字优先级，同名模块只有**最高优先级**那一份生效。

#### Linux `semodule` 默认优先级分层表

| 优先级数字 | 归属方 | 说明 |
| --- | --- | --- |
| `100` | 发行版官方基础策略（`selinux-policy-targeted`） | 系统升级会自动更新，**不要直接改 100 层** |
| `200` | 第三方 RPM 软件自带策略（如 `container-selinux`） | 随容器/数据库软件包升级 |
| `300` | 高级平台/编排工具写入 | 定制分发层 |
| `400` | **管理员手工安装（`semodule -i` 默认值）** | 企业自研 `.te`/`.pp` 标准存放层 |
| `500+` | 紧急热修或局部覆盖层 | 用完应合并回 `400` 避免优先级混乱 |

#### 用 CIL 快速审计“机器上到底装了什么黑盒策略”

接手一台老服务器，发现里面躺着前任留下的 `fix_all_99` 模块，没有源码怎么办？直接用 `semodule` 把它导出为可读 CIL：

```bash
# 查看该模块所在的优先级
semodule -lfull | grep fix_all_99

# 导出为 CIL 文本（当前目录会生成 fix_all_99.cil）
semodule -c -E fix_all_99
cat fix_all_99.cil
```

典型的 CIL 规则长这样——括号前缀，读起来非常直白：

```lisp
(allow httpd_t myapp_data_t (file (getattr open read)))
(typeattributeset domain (acme_agent_t))
(neverallow untrusted_app vendor_file (file (execute)))
```

你甚至可以直接写极短的 `.cil` 文件并通过 `semodule -i custom_rule.cil` 加载，而不必折腾 `.mod`/`.pp` 打包：

```bash
# 验证并安装单文件 CIL（如仅需在测试环境临时调试一条规则）
semodule -i my_minimal_rule.cil
```

**但在正式团队协作中**，建议依然以 `.te` + `.fc`（Linux）或 AOSP 分层 `.te` + `*_contexts`（Android）作为唯一可信源码入库 Git，让 CIL 扮演底层中间表示与反审计工具的角色。

---
## 阶段四：深入跨界——容器/K8s MCS 隔离与 Android AOSP SEPolicy

很多运维以为 SELinux 只是“管单机 Nginx”，而移动/嵌入式工程师又以为 Android SEPolicy 是另一套完全陌生的系统。两者底层共享**同一个内核 LSM/Flask 引擎**！阶段四带你打通容器/K8s 与 Android 两大现代高价值战场。

### 第 21 课 `【进阶精通】` MCS 多类安全与 sVirt：虚拟化与容器防逃逸底层原理

一台宿主机同时跑着 50 个 Docker / Podman 容器或 20 台 KVM 虚拟机。它们在宿主机上看起来都是同一个服务进程域（容器都是 `container_t`，虚拟机都是 `svirt_t`），文件系统也都是 `container_file_t` 或 `svirt_image_t`。

**灵魂拷问**：如果黑客攻破了 A 容器并实现漏洞逃逸，为什么他依然读不到同一台宿主机上 B 容器挂载卷里的数据库文件？

答案就在安全上下文四元组的**第四段——`level`（MCS，Multi-Category Security 多类安全）**。

#### MCS 类别隔离（sVirt）是怎么工作的？

当你启动两个容器时，容器引擎会借助 `container-selinux` 策略，为每个容器随机分配一对**互不相同的类别标签（Categories）**，范围通常是 `c0` 到 `c1023`（组合数超过 50 万对）：

```text
容器 A 进程：system_u:system_r:container_t:s0:c112,c845
容器 A 挂载卷：system_u:object_r:container_file_t:s0:c112,c845

容器 B 进程：system_u:system_r:container_t:s0:c307,c911
容器 B 挂载卷：system_u:object_r:container_file_t:s0:c307,c911
```


内核在判定 `container_t` 能否读写 `container_file_t` 时，除了检查 TE 的 `allow` 规则，还要过一道 **MCS 约束（constraint）**：

> 进程所携带的类别集合，**必须完整包含（dominate）**目标文件所携带的类别集合。

- 容器 A（`c112,c845`）访问容器 A 的卷（`c112,c845`）→ 集合相等，**放行**。
- 容器 A（`c112,c845`）试图偷窥容器 B 的卷（`c307,c911`）→ 类别不匹配，**直接拦截**。
- 容器 A（`c112,c845`）试图读写没有专属类别的宿主机普通目录 → 往往因类型不符（`var_lib_t` / `default_t`）被 TE 层直接拦截。

#### 宿主机查看容器 MCS 标签实操

```bash
# 确认容器进程各自的唯一 MCS 类别
ps -eZ | grep -E "container_t|svirt_t"

# 查看容器运行时给挂载卷打上的标签
ls -Zd /data/app_a /data/app_b
```


#### 单纯靠 Linux Namespace / Cgroup 够吗？为什么还需要 SELinux？

| 隔离技术 | 解决的核心问题 | 若遭遇内核漏洞或挂载错误时 |
| --- | --- | --- |
| Namespaces（PID/MNT/NET） | 让容器“看不见”宿主机和其他容器的视图 | 视图被穿透或特权误挂载后，进程即可直接读写目标 |
| Cgroups | 限制 CPU、内存、IO 资源用量，防吵闹邻居 | 不提供访问控制隔离 |
| Seccomp | 过滤容器进程能调用的系统调用白名单 | 不区分“哪个文件/哪个卷”，只管系统调用类型 |
| **SELinux + MCS（sVirt）** | **对进程与每个挂载卷强制校验类型 + 类别标签** | **即使共享同一宿主机目录路径或遭遇逃逸尝试，仍被内核强拦** |

这就是 Red Hat OpenShift、Fedora CoreOS、RHEL 生产容器集群默认强制开启 SELinux + MCS 的根本原因。

---

### 第 22 课 `【核心必学】` Docker / Podman 挂载卷实战：:z 共享卷与 :Z 独占卷避坑

容器开发者接触 SELinux 最频繁的一刻，就是在 RHEL/Rocky/Fedora 上跑 `podman run -v /data/pg:/var/lib/postgresql/data postgres` 时容器立刻退出并报 `Permission denied`。

很多博客教人加 `--privileged` 或 `--security-opt label=disable`，**这是饮鸩止渴**——等于把整套容器防逃逸装甲全脱光了。正确解法只需要在挂载参数末尾加一个小写 **`:z`** 或大写 **`:Z`**。

#### `:z` 与 `:Z` 的精确区别对照表

| 挂载后缀 | 写入的文件上下文 | MCS 类别处理 | 适用场景 | 危险误用后果 |
| --- | --- | --- | --- | --- |
| 无后缀 | 保持宿主机原标签 | 不变 | 只适用于已预先打好正确标签的卷 | 容器 `container_t` 通常被拒 |
| **`:z`（小写，共享卷）** | `system_u:object_r:container_file_t:s0` | **不含专属类别（共享 `s0`）** | 多个容器同时读写同一个宿主机业务目录（如共享日志、共享配置文件） | 不同容器间可互访该共享卷（按设计预期） |
| **`:Z`（大写，独占卷）** | `system_u:object_r:container_file_t:s0:cX,cY` | **打上当前容器专属随机类别** | 仅允许当前单个容器独享读写（如数据库数据卷、私有上传目录） | 另一个容器若也挂同一目录会报错；**重新对目录用 `:Z` 会抢占旧容器的标签！** |

#### 标准安全用法示例

```bash
# 1. 数据库独占卷：使用大写 :Z（自动赋予唯一 MCS 类别）
podman run -d --name pg-prod \
  -v /data/pg-prod:/var/lib/postgresql/data:Z \
  postgres:16

# 2. 多容器共享配置/静态资源卷：使用小写 :z（共享 container_file_t:s0）
podman run -d --name web-1 \
  -v /data/shared-web:/usr/share/nginx/html:ro,z \
  nginx:alpine

podman run -d --name web-2 \
  -v /data/shared-web:/usr/share/nginx/html:ro,z \
  nginx:alpine

# 3. 核验实际打上去的标签
ls -Zd /data/pg-prod /data/shared-web
```

#### 致命红线：绝对禁止对系统目录加 `:z` 或 `:Z`。

```bash
# 【灾难级误操作！绝对不要执行！】
# -v /:/host:Z
# -v /etc:/etc:Z
# -v /var/log:/logs:Z
# -v /home/ops:/work:Z
```

如果你手滑执行了 `-v /etc:/etc:Z`，容器引擎会瞬间递归把宿主机 `/etc` 下的所有配置文件（`passwd`、`shadow`、`ssh/`）全部改标成 `container_file_t:s0:cX,cY`——宿主机上的 `sshd`、`systemd`、`sudo` 会当场大面积失效！

如果真的不幸误操作，**立刻不要重启 SSH 断开现有 root 会话**，第一时间在当前终端执行 `restorecon -RFv /etc` 抢救。

<details><summary>容器踩坑：必须挂载 Docker/Podman socket（/var/run/docker.sock）时怎么办？</summary>

回答分两条路走：

- **优先走最小权限接口**：确有 CI 构建机或日志采集 Agent 需要读取只读宿主机信息（如 `/var/log` 或容器 socket）时，先检查 HTTP API、Unix Socket 代理或专用最小权限策略；例如用 `udica` 为单个容器生成专属 SELinux 策略模块。切忌对 `/var/log` 打 `:Z`。
- **仅限严格隔离的运维 Agent**：确需访问时，按安全评审决定是否局部设置 `--security-opt label=type:spc_t`（Super Privileged Container 类型）；绝不能为图省事全局关停宿主机 SELinux。
</details>

---
### 第 23 课 `【进阶精通】` Kubernetes seLinuxOptions 与 MLS 多级安全理念

进入 Kubernetes 集群后，单个 Pod 内可能包含多个协作容器，多台节点同时调度数千个工作负载。SELinux 的核心能力从单机扩展到了 **Pod 声明式安全策略**，同时也引出军工/政府高密场景中的 **MLS（Multi-Level Security，多级安全）**。

#### Kubernetes 中控制 SELinux 标签的三种方式

在 K8s 的 `securityContext`（Pod 级或 Container 级）里，通过 `seLinuxOptions` 精确指定四元组：

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: secure-web-pod
spec:
  securityContext:
    # Pod 内所有容器共享这一组专属 MCS 类别，既能让 sidecar 协作共享挂载卷，
    # 又能和其他业务 Pod 彻底隔离
    seLinuxOptions:
      level: "s0:c123,c456"
  containers:
    - name: nginx
      image: nginx:1.27
      securityContext:
        allowPrivilegeEscalation: false
      volumeMounts:
        - name: web-data
          mountPath: /usr/share/nginx/html
  volumes:
    - name: web-data
      persistentVolumeClaim:
        claimName: web-data-pvc
```


#### Kubernetes SELinux 挂载优化：`SELinuxMount` 特性

- 早期 K8s 对包含上百万个小文件的 PV 卷做递归重打标（类似 `chcon -R`）时，Pod 启动极其缓慢。
- 现代 K8s（搭配支持 `mount -o context=...` 的 CSI 驱动）支持 **`seLinuxChangePolicy: MountOption`**，直接在挂载阶段通过内核选项一次性生效，把启动耗时从几分钟降到毫秒级。

#### 延伸认知：MCS 与 MLS（多级安全）有什么区别？

很多面试题喜欢把 MCS 和 MLS 混在一起问。它们底层用同一套 Bell-LaPadula 数学模型，但目标完全不同：

| 对比维度 | MCS（多类安全，默认 `targeted` 包含） | MLS（多级安全，专用 `mls` 策略包） |
| --- | --- | --- |
| 核心关注 | **水平隔离（租户/容器/App 之间互不干扰）** | **垂直保密分级（绝密/机密/秘密/公开）** |
| 典型标签 | `s0:c112,c845`（敏感度全都是 `s0`，只用类别 `c`） | `s2:c1,c5`、`s0-s15:c0.c1023`（多敏感度等级 `s0..s15`） |
| 读写铁律 | 类别集合匹配即可读写（无向上写/向下读概念） | **Bell-LaPadula 模型：禁向下写（No Write Down）、禁向上读（No Read Up）** |
| 典型场景 | Docker/Podman、KVM/sVirt、Android 多 App 沙箱 | 军工涉密系统、政务分级保护终端 |

记住这个区分就够了：**99% 的互联网企业与 Android 手机只用 TE + MCS，不需要把服务器切到 `SELINUXTYPE=mls`**（切了之后连普通日志采集、邮件转发、运维登录都要重新做保密等级规划）。

---

### 第 24 课 `【进阶精通】` Android AOSP SEPolicy 架构与 Treble 四层分区设计

- 如果你从 Linux 运维转向 Android BSP、车机系统或手机厂商安全团队，会瞬间觉得世界很亲切：**Android 的 SELinux 完全基于同一个 Linux 内核 LSM/Flask 实现**，只是为了应对全球数千款芯片平台与厂商定制、实现 **OS 与驱动解耦升级（Project Treble）**，它对策略目录做了一套极具美感的分层架构。

> 🖼️ **配图占位（P-634）**：`assets/illustrations/selinux-linux-android-zero-to-master-course/03-android-sepolicy-treble-layers.webp`（16:9）—— 容器 MCS/sVirt 隔离与 Android Treble 分层 SEPolicy（system/system_ext/vendor/odm）及 neverallow 边界图。

#### Android 与 Linux SELinux 的核心差异

| 维度 | Linux 发行版（RHEL/Rocky/Fedora） | Android AOSP |
| --- | --- | --- |
| 默认运行模式 | Enforcing（`targeted` 策略） | **自 Android 5.0 起强制 Enforcing**（`user` 构建严禁关闭） |
| 四元组简化 | `user_u:role_r:type_t:level` 全启用 | `user` 固定 `u`，`role` 固定 `r`/`object_r` |
| 策略分发与升级 | 运行时 `semodule -i` 动态增删模块 | **编译期静态打包镜像，不支持运行时装 `.pp`** |
| 布尔值机制 | 广泛使用 `setsebool -P` | 基本不使用（精简镜像、减小攻击面） |
| `neverallow` 地位 | 部分基础保护使用 | **绝对红线！直接决定能否编过镜像及通过 CTS/VTS** |
| 用户态扩展对象 | 主要为 Linux 内核客体 | 新增 **Binder 服务、系统属性（property）、HIDL/AIDL HAL 服务** |

#### Treble 四层分区架构与职责边界

为了让 Google 能独立推送 Android 大版本更新（OTA `system.img`）而无需芯片厂商立刻重写底层驱动（`vendor.img`），Android 将 SEPolicy 严格切分为多个分区目录：

| 分区 / 目录层 | 典型源码路径 | 归属维护方 | 存放内容 | 能否跨层互访 |
| --- | --- | --- | --- | --- |
| **`system`（public / private）** | `system/sepolicy/public/` 与 `private/` | Google AOSP | `public` 暴露稳定 API 类型与属性；`private` 存系统私有域（如 `system_server`、`untrusted_app`） | 不可随意修改，受 `neverallow` 严格守卫 |
| **`system_ext`** | `device/<vendor>/sepolicy/system_ext/` | 厂商系统团队 | 厂商扩展的系统级 App/服务策略 | 通过稳定接口与 `system` 协同 |
| **`product`** | `device/<vendor>/sepolicy/product/` | 产品线团队 | 特定产品线预装组件策略 | 受限于平台约束 |
| **`vendor`** | `device/<vendor>/sepolicy/vendor/` | 芯片厂商（SoC） | 内核驱动设备节点、Vendor HAL（Camera/Audio/Sensor）、底层 Daemon | **严禁直接访问 `system` 私有类型！** 必须走 Binder/HAL 稳定接口 |
| **`odm`** | `device/<vendor>/sepolicy/odm/` | 整机/机型定制方 | 针对某一款具体手机/车机硬件 SKU 的差异化策略 | 依附于 `vendor` 层接口 |

- **版本兼容魔法（Mapping File）**：当新版本 `system.img` 运行在旧版本 `vendor.img` 上时，系统会在启动早期读取 `/system/etc/selinux/mapping/<api_level>.cil`，把旧版 `vendor` 引用的类型名平滑映射到新版 `system` 的兼容属性上，再由 `secilc` 在启动期极速合成最终策略。

---

### 第 25 课 `【进阶精通】` Android 四大 contexts 映射：file / service / property / hwservice

在 Linux 上，你平时接触最多的是 `file_contexts`。但在 Android 里，一切跨进程通信与配置读写都要打标，其中最重要的是**四大 `*_contexts` 映射表**（加上 AIDL 时代的 `service_contexts` 替代了旧 HIDL `hwservice_contexts`）。

#### 四大 contexts 文件对照表

| 文件名 | 管控对象 | 客体类（tclass） | 典型映射写法示例 |
| --- | --- | --- | --- |
| **`file_contexts`** | 普通文件、目录、设备节点 `/dev/*`、Unix socket | `file` / `dir` / `chr_file` / `blk_file` / `sock_file` | `/dev/acme_sensor   u:object_r:acme_sensor_device:s0` |
| **`service_contexts`** | Binder 系统服务与 **Stable AIDL** 服务 | `service_manager` | `vendor.acme.diag.IDiag/default   u:object_r:acme_diag_service:s0` |
| **`property_contexts`** | Android 系统属性（`ro.*` / `persist.*` / `vendor.*`） | `property_service` | `persist.vendor.acme.debug   u:object_r:vendor_acme_prop:s0` |
| **`hwservice_contexts`** | 旧版 HIDL HAL 服务（`android.hardware.*`） | `hwservice_manager` | `vendor.acme.hal::ISensor   u:object_r:acme_sensor_hwservice:s0` |

#### Android 最小权限新增硬件节点 & HAL 完整模板

假设我们在 `vendor` 层新增了一个传感器设备节点 `/dev/acme_sensor` 和对应的 Vendor HAL 进程 `/vendor/bin/hw/vendor.acme.sensor-service`：

```text
# 1. device/acme/sepolicy/vendor/device.te
type acme_sensor_device, dev_type;

# 2. device/acme/sepolicy/vendor/file.te
type hal_acme_sensor_exec, exec_type, vendor_file_type, file_type;

# 3. device/acme/sepolicy/vendor/property.te
vendor_internal_prop(vendor_acme_prop)

# 4. device/acme/sepolicy/vendor/file_contexts
/dev/acme_sensor                                 u:object_r:acme_sensor_device:s0
/vendor/bin/hw/vendor\.acme\.sensor-service      u:object_r:hal_acme_sensor_exec:s0

# 5. device/acme/sepolicy/vendor/property_contexts
persist.vendor.acme.sensor.                      u:object_r:vendor_acme_prop:s0

# 6. device/acme/sepolicy/vendor/hal_acme_sensor.te
type hal_acme_sensor_default, domain;
hal_server_domain(hal_acme_sensor_default, hal_acme_sensor)
init_daemon_domain(hal_acme_sensor_default)

allow hal_acme_sensor_default acme_sensor_device:chr_file { getattr open read write ioctl };
set_prop(hal_acme_sensor_default, vendor_acme_prop)
get_prop(hal_acme_sensor_default, vendor_acme_prop)
```

#### Android 调试专属实用技巧

1. **`file_contexts` 里匹配属性或路径注意正则转义**：文件名里的点号 `.` 要写成 `\.`，尤其是二进制路径与服务名。
2. **开机后节点标签仍旧是 `device`？** 检查是不是忘了在 `init.*.rc` 里配节点权限，或者节点由内核动态晚创建，必要时在 `init.rc` 触发 `restorecon /dev/acme_sensor`。
3. **修改属性后报 `avc: denied { set } ... tcontext=u:object_r:default_prop:s0`**：不要给 `default_prop` 添加 `allow`。一定去 `property_contexts` 给自己的前缀（如 `persist.vendor.acme.`）声明专用类型。

<details><summary>注意：Android 新版本对属性命名前缀有什么硬性规定？</summary>

- 在 Treble 架构下，`vendor` 分区的策略定义的属性必须使用 `vendor.*`、`persist.vendor.*`、`ro.vendor.*`、`ctl.vendor.*` 等标准前缀，并且推荐用宏 **`vendor_internal_prop()`**（仅 vendor 内部可读可写）或 **`vendor_public_prop()`**（允许 system/app 受控读取）。

如果直接声明无前缀或跨分区 `sys.*` 属性，编译期会被 `neverallow` 与属性校验脚本直接拦截。
</details>

---
### 第 26 课 `【进阶精通】` neverallow 编译期铁律：为什么过不了 CTS/VTS 与正确解耦思路

每个 Android BSP 新手都会被满屏红字的编译报错震撼一次：

```text
libsepol.report_failure: neverallow on line 412 of system/sepolicy/public/domain.te
(or line 12345 of policy.conf) violated by allow hal_camera_default system_data_file:file { read write open };
```


很多初级工程师的第一反应是：“我去把 `system/sepolicy/public/domain.te` 第 412 行的 `neverallow` 删掉或者加个 `-hal_camera_default` 例外吧！”

- **不要这样做** 就算你本地编译编过了，Google CTS（Compatibility Test Suite，特别是 `SELinuxNeverallowRulesTest`）和 VTS 测试集里带着原厂官方的 `neverallow` 规则库，**照样把你的固件打回，无法通过 GMS 认证，甚至导致安全架构严重违规。**

#### AOSP 最常见的 5 大 `neverallow` 禁区与正确架构解耦

| 触发的 `neverallow` 场景 | 为什么 Google 严禁 | 正确合法的解耦替代方案 |
| --- | --- | --- |
| `untrusted_app` 直接读写 `/dev/*` 或 `vendor_file` | 防止任意下载的第三方 App 绕过权限系统直连底层硬件漏洞 | App → Binder/AIDL API → `system_server` 校验 Android 权限 → 调用 Vendor HAL |
| `hal_*` 直接写 `/data/system` 或 `system_data_file` | 防止 vendor 层驱动被攻破后污染核心系统数据（破坏 Treble 边界） | vendor HAL 只读写 `/data/vendor/<name>`（`vendor_data_file`），如需传数据走 HAL 接口返回给 `system_server` |
| 任意域写 `default_prop` / `default_android_service` / `device` | 兜底类型范围太大，授权它等于拆掉整面墙 | 在对应 `*_contexts` 里为业务节点/属性/服务建立**专属类型** |
| 在 `.te` 中给 `domain` 赋予 `write` + `execute`（W^X）或 `execmem` | 防止代码注入与动态篡改可执行镜像 | 移除自修改代码；JIT 场景仅限严格豁免域 |
| `user` 构建保留 `permissive <domain>;` | 直接令整条域的强制访问控制形同虚设 | 提交前删除所有 `permissive` 声明，补全真实最小权限规则 |

#### 看懂报错并 3 分钟定位冲突

当 `m sepolicy` 报错时，按以下 3 步排查：

1. **找源头行**：报错信息会明确列出违反的是哪一条 `allow`（例如 `allow my_hal default_android_service:service_manager find`）；
2. **找原因行**：打开提示的 `system/sepolicy/.../*.te` 对应行号，阅读那条 `neverallow` 上方的英文注释——Google 工程师通常直接写明了**设计意图与替代接口**；
3. **重绘数据流**：不要问“怎么加 `allow` 绕过去”，要问“**这个文件/服务/属性是不是放错了分区、或漏了专属类型、或应该走系统服务转发？**”

---

## 阶段五：精通落地——域转换、全局审计、生产灰度与求职考证

掌握了 Linux 与 Android 的核心机制之后，最后 6 课帮你完成从“单点解决问题”到“体系化架构与求职面试通关”的跃迁。

### 第 27 课 `【进阶精通】` 域转换（Domain Transition）机制：entrypoint、noatsecure 与类型转换

- 你在第 6 课见过一个奇怪现象：同样是执行 `nginx`，通过 `systemctl start nginx` 启动的进程运行在 **`httpd_t`**，但管理员直接在终端敲 `/usr/sbin/nginx` 却可能停留在 **`unconfined_t`**。 背后起决定作用的机制叫 **Domain Transition（域转换）**。

#### 域转换成立必须同时满足的三大铁律

假设父进程域 `parent_t` 执行了标有 `child_exec_t` 的二进制程序，内核要想把子进程自动切换为 `child_t`，以下 **3 条规则缺一不可**：

```text
# 1. 允许父进程“执行”这个二进制文件
allow parent_t child_exec_t:file { execute open read getattr };

# 2. 允许父进程向目标域发起 transition（进程转换）
allow parent_t child_t:process transition;

# 3. 允许目标二进制作为目标域的“合法入口点（entrypoint）”
allow child_t child_exec_t:file entrypoint;
```


同时，还需要一条**自动触发规则**（否则父进程必须显式调用 `setexeccon()`）：

```text
type_transition parent_t child_exec_t:process child_t;
```


> **安全直觉**：这三条就像机场安检——① 你得拿得到登机牌（`execute`）；② 边检允许你从国内区切到国际区（`transition`）；③ 该登机口确实归目标航班使用（`entrypoint`）。缺任何一条，攻击者都无法任意把进程切进某个受限或高权域。

#### 容易被忽略的副作用：`noatsecure` 与环境变量清洗

在 Linux/Android 中，发生域转换时内核默认会设置 **`AT_SECURE`** 标志位，glibc/bionic 动态链接器看到这个标志就会**自动清洗 `LD_PRELOAD`、`LD_LIBRARY_PATH`、`TMPDIR` 等高危环境变量**——这是防止攻击者通过环境变量劫持高权子进程的黄金防线。

很多开发同学在调试自研二进制时发现：`LD_LIBRARY_PATH` 在终端里好好的，一放到 `systemd` 或 `init.rc` 域转换后就“离奇消失”，跑去搜日志看到 `avc: denied { noatsecure }`。

- **正确做法**：用 `rpath` / `/etc/ld.so.conf.d/` 把依赖库路径固化，**不要盲目放行 `noatsecure`**。
- **同理**：也不要为了省事给脚本放行 `execute_no_trans`（它表示“不切域，继续用父域身份跑子程序”），这会破坏域边界，导致子程序的越权权限需求不断污染父域。

#### 相关机制：文件类型转换（File Type Transition）

不仅进程能转换，新创建的文件也能自动贴标。例如策略中写明：

```text
# 当 httpd_t 在类型为 var_log_t 的目录里创建新文件时，自动把新文件标为 httpd_log_t
type_transition httpd_t var_log_t:file httpd_log_t;
```


甚至还支持**按文件名精确匹配**（Named File Transition）：比如仅当创建名字恰好叫 `nginx.pid` 的文件时，自动打上 `httpd_var_run_t`。

---

### 第 28 课 `【进阶精通】` 全局策略审计：sesearch、seinfo 与 setools 风险路径排查

在安全评审和上线验收中，光看单个模块的 `.te` 源码不够——因为所有模块叠加之后，你必须从**全局生效策略**的视角回答两个关键问题：

1. “现在系统里到底有哪些进程域能读写我们的密钥类型 `app_secret_t`？”
2. “某条敏感 `allow` 或 `permissive` 声明是不是被别的模块偷偷带进来了？”

这就是 **`setools-console`（`sesearch`、`seinfo`）** 的主场。

#### `seinfo`：俯瞰全局策略拓扑

```bash
# 安装工具包（RHEL/Rocky/Fedora）
dnf install -y setools-console

# 1. 查看策略总体规模统计（类型数、属性数、布尔值数、allow 规则总数）
seinfo

# 2. 查看某个属性（例如 domain / port_type / file_type）包含哪些具体类型
seinfo -a port_type -x | grep http

# 3. 列出当前所有处于 permissive 模式的域（安全巡检必查！）
seinfo --permissive
```


#### `sesearch`：像 SQL 一样精准查询全局规则

```bash
# 1. 反向审计：到底有哪些源域能够“写” shadow_t 文件？
sesearch -A -t shadow_t -c file -p write

# 2. 检查某域（httpd_t）对某类型（httpd_sys_rw_content_t）的全部授权
sesearch -A -s httpd_t -t httpd_sys_rw_content_t

# 3. 审计哪些允许规则受特定布尔值控制（-b）
sesearch -A -s httpd_t -b httpd_can_network_connect_db -c tcp_socket

# 4. 查找策略中所有危险的 execute_no_trans 或 dac_override 规则
sesearch -A -s httpd_t -c capability -p dac_override

# 5. 检查域转换链路：init_t 执行 httpd_exec_t 会变成什么域？
sesearch -T -s init_t -t httpd_exec_t -c process
```


#### Android 平台的对应审计工具

| 审计目标 | Linux 工具命令 | Android AOSP 对应工具 |
| --- | --- | --- |
| 查询允许规则 | `sesearch -A -s <src> -t <tgt>` | `sepolicy-analyze <policy> ...` 或 `sesearch` 直接读取编出的 `precompiled_sepolicy` |
| 检查 `permissive` 域 | `seinfo --permissive` | `sepolicy-analyze <policy> permissive` |
| 检查重复/冗余/等价域 | `seinfo` | `sepolicy-analyze <policy> dups` / `typecmp` |
| 校验 `neverallow` 完整性 | `checkpolicy` | `checkpolicy` / `m sepolicy` / CTS `SELinuxNeverallowRulesTest` |

<details><summary>合规巡检彩蛋：一条命令做全机高危基线快照</summary>

在生产发布后的巡检脚本里，把下面三条输出写入巡检日志，一旦发生漂移立刻告警：
① `getenforce`（必须为 `Enforcing`）；
② `semanage permissive -l`（预期为空）；
③ `seinfo --permissive` 与 `semanage fcontext -l -C`（对比白名单基线）。
</details>

---

### 第 29 课 `【进阶精通】` CI/CD（自动化测试与发布流水线） 策略检查、audit 性能调优与日志限速防雪崩

把 SELinux 带进大规模生产集群时，有两个工程问题往往在“上线后第一周”暴露：**一是手工写 `.te` 没有自动化门禁，二是某个服务异常狂刷 `avc: denied` 把磁盘和 CPU 打满！**

#### CI/CD 流水线中的四道自动化安全门禁

1. **静态规则 Lint（提交即阻断）**：用正则/AST 检查新提交的 `.te` / `.cil` 是否包含以下违禁模式：
   - `permissive <domain>;`（生产分支禁止）；
   - `SELINUX=disabled` 或 `setenforce 0`（部署脚本禁止）；
   - 通配符 `*`、取反集合 `~{...}` 或直接授权 `default_t` / `admin_home_t` / `default_prop`。
2. **编译期校验**：
   - Linux：在容器化构建环境跑 `checkmodule` + `semodule_package`；
   - Android：跑完整 `m sepolicy` 并确保 `neverallow` 零冲突。
3. **全局策略 Diff 审查**：在 PR 评论中输出新增的 `allow` 规则清单，标红 `dac_override`、`execmem`、`execute_no_trans`、`sys_admin` 等高危权限，要求安全团队 Approve。
4. **沙箱回归验证**：在 Staging 环境保持 `Enforcing` 模式跑完核心业务烟雾测试，断言测试窗口内 **`ausearch -m avc` 输出为 0 条意外拒绝**。

#### Audit 日志限速与磁盘防雪崩调优

想象一下：某个定时任务每秒触发 10 万次被拒文件访问，如果 audit 毫无节制，几十分钟就能撑爆 `/var/log/audit`，进而引发磁盘满故障甚至触发 `admin_space_left_action` 让服务器关机。

```bash
# 查看当前内核 audit 缓冲区与限速状态
auditctl -s

# 在 /etc/audit/rules.d/99-selinux-tuning.rules 中配置合理缓冲区与限速
# -b 8192：增大内存 backlog，避免突发尖峰丢事件
# -r 200：每秒最多记录 200 条事件，超过限速丢弃并打一条速率限制提醒
```


| 调优参数 | 文件位置 | 推荐生产起始值 | 工程作用 |
| --- | --- | --- | --- |
| `max_log_file` | `/etc/audit/auditd.conf` | `50`（MB） | 单个日志文件上限，配合轮转防爆盘 |
| `num_logs` | `/etc/audit/auditd.conf` | `10` | 保留的历史轮转文件数量 |
| `max_log_file_action` | `/etc/audit/auditd.conf` | `ROTATE` | 满后自动轮转（绝不随意用 `HALT`） |
| `space_left_action` | `/etc/audit/auditd.conf` | `email` 或 `SYSLOG` | 磁盘告急时发告警，切忌盲目配 `HALT` |
| `-b` / `-r` | `/etc/audit/rules.d/*.rules` | `-b 8192` / `-r 200` | 抗突发队列 + 每秒限速防日志雪崩 |

> **关键权衡**：在排障窗口如果怀疑重要 AVC 被限速吞掉，可查看 `dmesg | grep "rate limit"`；切记问题定位后把限速恢复到安全基线。同时，对于确实无害、但高频探测的噪音拒绝，应经评审后精准添加 **`dontaudit`**，而不是关掉整个 `auditd`。

---

### 第 30 课 `【核心必学】` 技术选型横向对比：SELinux vs AppArmor vs Seccomp

架构评审或面试中，经常被问到：“既然 Ubuntu 默认用 AppArmor、容器默认用 Seccomp，为什么还要学 SELinux？”这一课给你一张一眼就能说服面试官和团队的对比决策表。

| 对比维度 | SELinux | AppArmor | Seccomp（BPF） |
| --- | --- | --- | --- |
| **安全控制粒度** | **极细**（基于扩展属性标签，管控文件、设备、端口、IPC、Binder、属性等） | 中–细（基于文件路径字符串） | 聚焦于**系统调用号及部分参数过滤** |
| **重命名 / 硬链接绕过风险** | **极低**（标签绑定在 inode 上，硬链接或改名无法逃逸类型检查） | 相对较高（路径改变后需重新匹配路径规则） | 不涉及文件路径概念 |
| **学习与运维门槛** | 较高（需要理解四元组、fcontext、`.te`、MCS） | **较低**（策略接近可读路径清单，上手快） | 中（JSON/BPF profile，通常由容器 runtime 托管） |
| **默认发行版生态** | RHEL / Rocky / Alma / CentOS / Fedora / OpenShift / **Android 全系** | Ubuntu / Debian / SUSE | Docker / containerd / Kubernetes / 浏览器沙箱 |
| **多租户/容器隔离** | 原生强力支持 **MCS / sVirt** | 支持 profile 隔离，跨卷精细隔离略弱 | 辅助削减内核系统调用攻击面 |
| **策略可审计与防退化** | 原生 **`neverallow`** 编译期断言 + `sesearch` | 主要靠人工 review 与 profile 测试 | 靠 profile 审计与 Fuzz |
| **最佳协作姿势** | **不互斥！** 生产最佳架构是 **SELinux（MAC 客体边界）+ Seccomp（系统调用收敛）+ Capabilities 降权** 三层纵深防御 | Ubuntu 系宿主机默认主力 | 与 SELinux/AppArmor 叠加使用 |

#### 选型建议一句话总结

- **RHEL / Rocky / OpenShift / 高安全金融云 / Android 手机与车机**：毫不犹豫深耕 **SELinux**，不要因为团队嫌麻烦就强行切掉或换方案。
- **纯 Ubuntu 常规应用节点**：沿用系统默认 **AppArmor** 并配齐 profile，同样不要裸奔。
- **容器与云原生工作负载**：**默认开启 Seccomp + Drop Capabilities + SELinux（RHEL 系）或 AppArmor（Ubuntu 系）**，做到纵深防御。

---

### 第 31 课 `【进阶精通】` 大规模生产环境零停机灰度上线方案与应急回滚演练

接手了 500 台存量处于 `Permissive`（甚至历史遗留 `Disabled`）的生产服务器，怎么在不中断核心业务的前提下把 SELinux 全部推进到 `Enforcing`？硬切等于自杀，必须走一套**可观测、可灰度、可秒级回滚**的四阶段治理方案。

#### 四阶段零停机灰度上线路线图

```text
第 1 周：基线摸底与只读盘点
  ├─ 统计全量主机状态：getenforce / sestatus / semanage permissive -l
  ├─ 对历史 Disabled 主机先评估业务窗口：切 Permissive + 规划 /.autorelabel 耗时
  └─ 收集当前所有定制项：semanage export、非标端口、自定义数据盘路径

第 2–3 周：Permissive 观测期（数据驱动收口策略）
  ├─ 保持生产服务运行，集中采集全部节点 /var/log/audit/audit.log 至 SIEM/ELK
  ├─ 按服务维度聚合 Top AVC 拒绝事件（剔除重复刷屏）
  ├─ 逐项治理：80% 补 fcontext/port/boolean，剩余 20% 人工编写最小权限 .te 模块
  └─ 收敛门槛：核心服务连续 7 天零业务相关 AVC 拒绝！

第 4 周：金丝雀灰度切换 Enforcing
  ├─ 优先挑 1%–5% 低峰无状态节点（如 Canary Nginx / Worker）切局部/全局 Enforcing
  ├─ 重点盯防：错误率、P99 延迟、5xx/403 突增、定时任务（Cron）、日志轮转（Logrotate）
  └─ 若触发异常：秒级回滚 setenforce 0（或针对单域 semanage permissive -a）并抓证据

第 5–6 周：分批扩面与基线固化
  ├─ 5% → 25% → 50% → 100% 滚动推进（有状态 DB 主备先切备库验证）
  ├─ 所有策略模块与 fcontext 写入 Ansible / Terraform / RPM，禁止手工漂移
  └─ 开启自动化巡检告警：任一节点偏离 Enforcing 立刻 P1 告警
```


#### 应急回滚分级预案表（按影响范围最小化执行）

| 故障等级 | 现象 | 推荐应急回滚动作（从轻到重） | 恢复后必做动作 |
| --- | --- | --- | --- |
| L1 单个新上线 `.te` 模块异常 | 仅该定制服务报错 | `semodule -r <module>` + 必要时 `restorecon` | 离线分析日志，修正 `.te` 后重新灰度 |
| L2 单个服务域突现未覆盖 AVC | 仅一个守护进程（如 `nginx`）局部阻断 | **`semanage permissive -a <domain>`** | 立刻收集 `ausearch`，补标/补策略后 `-d` 撤销 |
| L3 多服务连锁异常（如误标系统目录） | 多业务同时失败 | 确认若为误打标优先 `restorecon -RFv <误改目录>`；危及全机才极短时 `setenforce 0` | **严禁忘记拉回 `setenforce 1`！** 复盘纳入自动化门禁 |

> **历史遗留 `Disabled` 服务器特别提醒**：切记不要在白天高峰期给一台 Disabled 两年的数据库直接改成 `Enforcing` 重启！正确步骤是先找备库演练：`SELINUX=permissive` + `touch /.autorelabel` → 低峰窗口重启完成全盘打标 → 实测记录打标耗时（作为主库变更评估依据）→ 观测一周零关键 AVC 后再转 `Enforcing`。

---

### 第 32 课 `【求职考证】` RHCSA / RHCE 运维与 Android BSP 安全高频面试 10 问拆解
#### 核心内容

**一句话：RHCSA / RHCE 运维与 Android BSP 安全高频面试。**

无论你是准备考取 **Red Hat RHCSA / RHCE** 认证，还是冲刺大厂 SRE、云原生平台或 Android BSP/系统安全岗，下面这 10 道高频真题覆盖了 90% 的考察口径。先自己思考，再展开参考答法。

<details><summary>第 1 问（RHCSA 必考）：为什么已经开放文件权限，服务还是报 Permission denied？排障第一步做什么？</summary>

**满分答法**：说明拦截发生在第二道门 MAC（SELinux）而非第一道门 DAC（`rwx`）。第一步是检查 `getenforce` 与 `ls -Z` / `ps -eZ`，同时用 `ausearch -m avc -ts recent | audit2why` 提取真实拒绝证据，核对是否是文件类型不匹配、非标端口未登记或布尔值未开启，**绝不能回答“先 `setenforce 0` 然后永久关掉”**。
</details>

<details><summary>第 2 问（RHCSA 实操）：把 /var/www/html 换成 /srv/web 后，需要哪两步才能保证重启和 restorecon 都不失效？</summary>

**满分答法**：① 先用 `semanage fcontext -a -t httpd_sys_content_t '/srv/web(/.*)?'`（注意 PCRE 正则写法覆盖目录本身和子项）将规则持久化写入策略库；② 再执行 `restorecon -RFv /srv/web` 把标签真正落盘到 inode 扩展属性。如对比 `chcon`，要主动指出 `chcon` 仅改磁盘属性，执行 `restorecon` 或重打标就会丢失。
</details>

<details><summary>第 3 问（高频陷阱）：同一分区内 mv 文件和 cp 文件到 Web 目录，SELinux 上下文有什么区别？</summary>

**满分答法**：同分区 `mv` 走 `rename()`，inode 不变，因此**保留源文件的旧扩展属性/上下文**（如 `admin_home_t`），极易导致 `httpd_t` 读取被拒；而默认 `cp`（不带 `-a`/`-p`）会在目标目录新建 inode，从而**继承目标父目录的类型**（`httpd_sys_content_t`）。解决方案是在 `mv` 后补 `restorecon -RFv`，或直接使用 `cp -Z`。
</details>

<details><summary>第 4 问（RHCSA/RHCE）：SSH 改监听端口到 2222 启动失败，怎么精准放行？</summary>

**满分答法**：先用 `semanage port -l | grep -E '\b2222\b'` 确认端口归属类型；未登记时执行 `semanage port -a -t ssh_port_t -p tcp 2222`（若已登记在其他类型下则评估影响后用 `-m`）；最后别忘了同步配置防火墙（`firewall-cmd`）并重启 `sshd`。
</details>

<details><summary>第 5 问（RHCE/SRE）：为什么生产环境严禁长期使用 setenforce 0 或 SELINUX=disabled？</summary>

#### 核查与边界

**满分答法**：两点核心代价：① **安全面失守**：失去进程域隔离与最小权限边界，一次服务漏洞或错误脚本就可能威胁全机；② **运维负债极重**：`SELINUX=disabled` 下新写入的海量文件全部缺失 `security.selinux` 扩展属性，未来合规整改想重新开启时必须通过 `Permissive` + `/.autorelabel` 全盘重打标，大盘节点停机耗时极高。排查时应使用局部 `semanage permissive -a <domain>`。
</details>

<details><summary>第 6 问（进阶排障）：为什么不推荐直接执行 audit2allow -a -M mypol 一键修复？</summary>

**满分答法**：三宗罪：① `-a` 会把全机无关的历史垃圾告警（甚至攻击探测）全部放行；② 它会把“错标签”固化成高危策略（例如给 `httpd_t` 直接授权读 `admin_home_t`）；③ 它绕过了现成的 `fcontext`、端口类型与布尔值机制，容易带入 `dac_override` 或 `unreserved_port_t` 等宽泛权限。正确做法是只按精确时间窗过滤，先 `audit2why` 再人工编写最小权限 `.te` 模块。
</details>

<details><summary>第 7 问（容器/云原生）：Docker/Podman 挂载卷报 Permission denied，:z 和 :Z 有什么区别？什么路径绝对不能加？</summary>

**满分答法**：`:z` 给目录打共享标签 `container_file_t:s0`，适合多个容器共同读写同一业务目录；`:Z` 打上包含当前容器专属 MCS 类别的标签（如 `container_file_t:s0:c112,c845`），实现单容器独占强隔离。**严禁**对 `/`、`/etc`、`/var`、`/home` 等宿主机系统目录加 `:z` 或 `:Z`，否则会破坏宿主机关键文件上下文导致系统服务瘫痪。
</details>

<details><summary>第 8 问（Android BSP 核心）：请解释 Android Treble SEPolicy 四层分区与四大 *_contexts 文件的作用。</summary>

**满分答法**：Treble 将策略按维护归属拆分为 `system`（public/private，核心框架）、`system_ext`、`vendor`（芯片与 HAL）、`odm`（机型定制），通过 mapping CIL 文件支持系统与驱动独立 OTA 升级。四大映射表分别为：`file_contexts`（文件与 `/dev` 节点）、`service_contexts`（Binder/AIDL 服务）、`property_contexts`（系统属性前缀）、`hwservice_contexts`（旧 HIDL HAL 服务）。
</details>

<details><summary>第 9 问（Android 安全必考）：编译报错触发 neverallow 怎么办？能不能删掉 system/sepolicy 里的 neverallow？</summary>

**结论：绝不能删或随意加豁免。** 因为 Google CTS/VTS 自带官方 `neverallow` 测试集，删改规则既无法通过认证，也会破坏安全基线。

- **先读懂意图**：报错说明当前访问路径违反分区或最小权限约束，不能把“编译不报错”当成修复完成。
- **缺专属类型时**：例如误碰 `default_prop`、`device` 或 `default_android_service`，应在 `*_contexts` 里定义明确归属的专属类型。
- **跨分区越界时**：例如 `untrusted_app` 直访 `vendor` 节点，或 `hal` 写 `/data/system`，必须经受控的 Binder/AIDL API 由 `system_server` 转发，或将数据移回 `/data/vendor/`。
</details>

<details><summary>第 10 问（架构与内核）：什么是域转换（Domain Transition）？需要哪三个必要条件和哪条自动触发规则？</summary>

**结论：域转换（Domain Transition）**是父域 `parent_t` 执行二进制 `child_exec_t` 时自动切换到子域 `child_t` 的机制。它需要 3 项授权和 1 条自动触发规则：

1. `allow parent_t child_exec_t:file execute`（含读权限）。
2. `allow parent_t child_t:process transition`。
3. `allow child_t child_exec_t:file entrypoint`。
4. `type_transition parent_t child_exec_t:process child_t;`。

转换时内核默认设置 `AT_SECURE`，并清洗 `LD_PRELOAD`、`LD_LIBRARY_PATH` 等环境变量。
</details>

#### Lv1｜零基础最小版（Bash 5+，只读运维）

**做什么**：在不改策略、不关 SELinux 的前提下采集强制模式、最近 AVC 拒绝与目标域上下文，输出后续修复所需的最小证据。发行版与策略工具版本以官方说明为准。

```bash
mkdir -p selinux-triage && cd selinux-triage
bash --version | head -n 1
cat > selinux_triage.sh <<'SH'
#!/usr/bin/env bash
set -euo pipefail

out="${1:-selinux-triage.txt}"
{
  # 先确认全局模式与策略版本，避免把 permissive 环境的现象误当 enforcing
  getenforce
  sestatus
  rpm -q selinux-policy || true
  echo "---TARGETS---"
  # 只展示服务文件上下文，不接受“放开所有用户写权限”的危险替代方案
  ls -Zd /var/www /etc/nginx /srv 2>/dev/null || true
  echo "---RECENT_AVC---"
  # ausearch 只读最近拒绝，导出时保留 scontext/tcontext/tclass 三要素
  ausearch -m AVC -ts recent 2>/dev/null | tail -n 80 || true
  echo "---BOOLEAN---"
  getsebool -a 2>/dev/null | grep -E 'httpd|nginx|ssh' | head -n 30 || true
} >"$out"

# 说明当前判读重点：先保留拒绝证据，再验证是否只是标签错误
grep -q "Current mode:" "$out" && printf 'SELINUX_TRIAGE=%s\n' "$out"
SH
chmod u+x selinux_triage.sh
bash -n selinux_triage.sh
./selinux_triage.sh
```

预期输出：

```text
SELINUX_TRIAGE=selinux-triage.txt
```

**故意改错看坑**：服务启动失败就执行 `setenforce 0`，虽然立刻不报错，却让所有域边界失效且真实标签问题仍存在。原因是被拒绝不代表策略错误；修法：先保留模式与 AVC 证据，区分文件标签、端口标签和最小布尔值。禁止给目录开放所有用户写权限来绕过限制。

#### Lv2｜进阶升级（正规大厂分层结构）

```text
selinux-governance/
├── inventory/
│   ├── hosts.yaml           # 发行版、策略版本、负责人
│   └── services.yaml        # 服务域、端口和允许访问路径
├── labels/
│   ├── files.fc            # 路径标签变更及验证
│   └── ports.te            # 仅声明必要端口类型
├── policy/
│   ├── custom.te           # 最小 allow 规则与注释
│   └── auditdiff-report.md # AVC 到规则/标签的映射
├── scripts/avc_summary.py  # 聚合拒绝并给出修复优先级
├── tests/                  # 允许与拒绝双向回归
└── runbooks/               # permissive 隔离、回滚与取证
```

| 分层 | 职责 | 失败边界 |
| --- | --- | --- |
| `labels/` | 用 `.fc` 与端口类型声明路径和服务标签 | 标签未验证不得切 enforcing |
| `policy/custom.te` | 最小 allow 规则并注释用途 | 禁止用 permissive 或大范围 allow 代替修复 |
| `scripts/avc_summary.py` | 聚合同类 AVC 并排序修复优先级 | 未确认无新增拒绝不得关闭事件 |

`scripts/avc_summary.py` 只解析已保存的合成 AVC 文本，不执行策略修改；它把重复拒绝聚合成可验证的修复清单：

```python
import re
from collections import Counter

LINE = re.compile(
    r"avc:\s+denied\s+\{([^}]+)\}\s+for\s+\w+=([^\s]+).*?"
    r"scontext=(\S+)\s+tcontext=(\S+)\s+tclass=(\S+)"
)

def summarize(lines: list[str]) -> list[tuple[str, str, str, int]]:
    counter = Counter()
    for line in lines:
        match = LINE.search(line)
        if not match:
            continue
        permission, path, source, target, tclass = match.groups()
        # 先按域与对象类型聚合，图标错与策略缺失即可一眼区分
        key = (permission.strip(), target.split(":")[-2], tclass)
        counter[key] += 1
    # 输出按次数降序，体现影响面而不是随机改第一条日志
    return [(perm, target_type, tclass, count)
            for (perm, target_type, tclass), count in counter.most_common()]

samples = [
    "type=AVC avc: denied { read } for path=/srv/app/data.txt scontext=system_u:system_r:httpd_t:s0 tcontext=system_u:object_r:var_t:s0 tclass=file",
    "type=AVC avc: denied { read } for path=/srv/app/b.txt scontext=system_u:system_r:httpd_t:s0 tcontext=system_u:object_r:var_t:s0 tclass=file",
]
rows = summarize(samples)
assert rows == [("read", "var_t", "file", 2)]
for permission, target_type, tclass, count in rows:
    print(f"{permission} target={target_type} class={tclass} hits={count}")
```

预期输出：

```text
read target=var_t class=file hits=2
```

#### Lv3｜准上线加固清单（Production Readiness Gate）

- [ ] **配置隔离**：策略源文件与审计凭证进版本库，私钥/Token 不入仓库；生产策略变更用审批角色，不共享 root。
- [ ] **可观测**：日志带 `trace_id` 与主机、域、服务字段；集中收集 AVC、策略加载失败与模式变化，避免只保存一条原始文本。
- [ ] **稳定性**：策略包先在隔离主机加载并运行允许/拒绝测试；加载失败有签名校验和回滚，服务重启不改变强制模式。
- [ ] **安全底线**：默认保持 Enforcing；不得关闭 SELinux、切换 Permissive 或给目录开放所有用户写权限来让报错消失，修复必须落到精确标签或最小 allow。
- [ ] **最小权限**：新增规则只覆盖需要的源域、目标类型和 permission；端口与文件上下文通过 `semanage` 记录，不手工乱贴上下文。
- [ ] **交付门禁**：CI 做策略编译、拒绝回归与变更审阅；每季度检查未使用规则、布尔值与标签漂移，并演练策略回滚。

**可测验收**：① AVC 聚合脚本对 2 条同类拒绝输出 `hits=2`，不同域/类型不会误合并；② 策略更新后合法读写通过、越域访问仍被拒绝，且关闭 Enforcing 的建议不会出现在操作手册。

简历量化表述：建立只读 SELinux 取证与 AVC 聚类流程，在不关闭强制模式和开放过度权限的前提下定位 2 条同类拒绝，并把精确标签与策略回归纳入交付门禁。

---
## 附录 A：SELinux 常用命令速查大全与 RHEL / Android 差异对照

### Linux（RHEL / Rocky / Alma / Fedora）核心命令速查

| 分类 | 命令 | 一句话作用 |
| --- | --- | --- |
| **状态与模式** | `getenforce` / `sestatus` | 查看当前运行模式、加载策略名与配置文件状态 |
| **模式切换** | `setenforce 1` / `setenforce 0` | Enforcing 与 Permissive 实时切换（严禁生产长期 `0`） |
| **局部宽容** | `semanage permissive -a/-d/-l <domain>` | 仅对单个域开启/撤销/查看宽容模式（推荐排查手段） |
| **标签观测** | `ls -Z` / `ps -eZ` / `id -Z` / `ss -tlnpZ` | 查看文件、进程、当前用户与监听端口的安全上下文 |
| **上下文持久化** | `semanage fcontext -a/-m/-d -t <type> '<regex>'` | 增删改文件上下文持久规则 |
| **上下文生效** | `restorecon -RFv <path>`（加 `-n` 仅预览） | 按策略库递归重打标签并输出详情 |
| **等价映射** | `semanage fcontext -a -e <src_dir> <dst_dir>` | 让新目录复用标准目录全部子规则 |
| **布尔值** | `getsebool -a` / `semanage boolean -l -C` / `setsebool -P <bname> on` | 查询与持久化开关条件策略 |
| **端口治理** | `semanage port -l` / `-a/-m/-d -t <ptype> -p tcp <port>` | 查看与放行非标服务端口 |
| **日志检索** | `ausearch -m avc -ts recent` / `aureport -a --summary` | 精确检索 AVC 拒绝日志与统计汇总 |
| **原因分析** | `ausearch -m avc -ts recent \| audit2why` | 只读翻译拒绝原因 |
| **策略编译管理** | `checkmodule` / `semodule_package` / `semodule -i/-r/-lfull` | 模块化 `.te` 编译、安装、回滚与清单查看 |
| **静音控制** | `semodule -DB` / `semodule -B` | 临时显示被 `dontaudit` 屏蔽的日志 / 恢复正常 |
| **全局审计** | `sesearch -A/-T` / `seinfo --permissive` | 像查询数据库一样审计全局生效策略 |
| **配置备份迁移** | `semanage export` / `semanage import -f <file>` | 导出/恢复本机全部持久化定制 |

### RHEL vs Android 实战命令差异表

| 常见需求 | Linux（RHEL/Rocky） | Android（AOSP / `adb shell`） |
| --- | --- | --- |
| 查看模式 | `getenforce` | `adb shell getenforce` |
| 查看进程标签 | `ps -eZ` | `adb shell ps -AZ` |
| 查看文件/节点标签 | `ls -lZ /path` | `adb shell ls -lZ /dev/...` |
| 抓最近 AVC 日志 | `ausearch -m avc -ts recent` | `adb logcat -b all \| grep "avc: denied"` 或 `adb shell dmesg \| grep avc` |
| 手动重标单个路径 | `restorecon -RFv /path` | `adb shell restorecon -RF /data/...` |
| 新增策略生效方式 | `semodule -i foo.pp`（在线动态加载） | 修改 `.te` / `*_contexts` 后执行 **`m sepolicy`** 重编刷机 |
| 生成最小草稿 | `audit2allow -w -R` | 可在开发机上用 `adb logcat -d \| audit2allow -p out/.../sepolicy` 辅助阅读（**严禁直接粘贴不审 `neverallow`**） |

---

### 附录：速查表与自查清单（合并）

#### 附录 B：高频 AVC denied 报错速诊字典

| 日志关键特征（`scontext` / `tcontext` / `tclass` / `perms`） | 典型业务现象 | 高概率根因 | 推荐最小权限修复方案 |
| --- | --- | --- | --- |
| `httpd_t` → `admin_home_t` / `user_home_t` / `default_t` : `file { read }` | Nginx/Apache 报 `403` | 用 `mv` 或 `cp -a` 移入文件保留了源标签，或自定义目录未注册 | `semanage fcontext -a -t httpd_sys_content_t '<dir>(/.*)?'` + `restorecon -RFv <dir>` |
| `httpd_t` → `httpd_sys_content_t` : `dir { write add_name }` | Web 上传/缓存/日志写入失败 | 只读与可写目录未分离 | 仅对上传/缓存子目录设 `httpd_sys_rw_content_t` |
| `httpd_t` → `http_port_t` / `unreserved_port_t` : `tcp_socket { name_connect }` | Nginx 反代 502、PHP 连外部 API 失败 | 默认禁止 Web 外连 | 优先 `httpd_can_network_connect_db on`；通用场景再开 `httpd_can_network_connect on` |
| `sshd_t` → `unreserved_port_t` : `tcp_socket { name_bind }` | SSH 改端口后无法启动 | 新端口未登记为 `ssh_port_t` | `semanage port -a -t ssh_port_t -p tcp <port>` |
| `sshd_t` → `user_home_t` / `default_t` : `file { read open }` | 公钥免密登录失效 | `~/.ssh` 标签丢失 | `restorecon -RFv /home/<user>/.ssh` |
| `mysqld_t` → `default_t` / `var_lib_t` : `dir/file { write }` | MySQL 迁数据盘后启动失败 | 自定义目录缺少 `mysqld_db_t` | `semanage fcontext -a -e /var/lib/mysql <new_dir>` + `restorecon -RFv` |
| `httpd_t` / `svirt_t` → `nfs_t` : `file { read write }` | 服务访问 NFS 共享盘被拒 | 未开启对应 NFS 布尔值 | `setsebool -P httpd_use_nfs on`（或 `virt_use_nfs`） |
| `container_t` → `var_lib_t` / `default_t` : `file { write }` | Docker/Podman 挂卷权限报错 | 宿主机目录缺 `container_file_t` 与匹配 MCS 类别 | 业务独占卷加 `:Z`，多容器共享卷加 `:z`（严禁系统根路径） |
| `hal_*` → `device` : `chr_file { read write open }`（Android） | 硬件 HAL 打不开 `/dev/xxx` | 新增设备节点漏写 `file_contexts` | 定义专属 `dev_type` 并在 `file_contexts` 精确映射 |
| `untrusted_app` → `default_android_service` : `service_manager { find }`（Android） | 第三方 App 查找自定义 Binder 服务被拒 | 缺 `service_contexts` 且跨权限域直连 | 补 `service_contexts`；**禁止向 `untrusted_app` 开放敏感 vendor 服务**，应走系统服务 API |
| `init` / `vendor_*` → `default_prop` : `property_service { set }`（Android） | 属性写入报错并常伴随 `neverallow` | 未给 `vendor.*` 属性定义专属类型 | 用 `vendor_internal_prop()` 声明专属类型并写入 `property_contexts` |
| 任意域 → `self` : `process { execmem }` | JIT/脚本解释器或插件被拦 | 违反 W^X 内存安全原则 | 先查是否真需执行权限或配置错误；严禁全局开启 |

---

#### 附录 C：生产禁用关停自查与 .te 策略上线审核清单

上线变更单或 Android 代码评审（Gerrit / PR）前，直接对照下面三张表逐项打勾（也可在第 1 课交互实验室「③ 生产排障与 neverallow 清单」中持久化勾选并导出报告）。

#### R3 定向补强 · selinux-linux-android-zero-to-master-course

##### 反适用边界：什么时候不要用
- 遇到拒绝就执行 `setenforce 0` 或永久关闭保护只是遮住症状；PerEnforcing 改 permissive 只适合隔离机收集审计证据，验证后应恢复 enforcing。 不要把整棵目录改成 `unconfined` 或用宽松布尔值“全部修好”，改用最小域、文件标签和必要能力。
- Android 上也不能把 `neverallow` 当成可随意突破的编译障碍；若新增能力违反平台策略，应评估架构是否越界。 只读挂载不等于 SELinux 不需要，文件 DAC 和 MAC 双层作用；普通小实验服务若现有类型足够，直接写正确上下文而不新造域。

##### 最小实践闭环：修复一个测试服务无法写日志
- 在隔离虚拟机或授权测试镜像里给服务独立目录和正确标签，从审计拒绝开始，记录源类型、目标类型、类别与权限。 优先选择已有合适类型和布尔值；确实需要新规则时只补最小权限，使用官方 `audit2allow` 结果仅作线索，再人工删掉过宽项，编译到目标策略并恢复 enforcing。
- 完成证据包括修复前拒绝、策略差异、重启和文件创建后标签继承、服务只读其目录的对照、禁止越界写入仍被拒、修订与回滚；不要修改真实手机系统分区，Android 测试需可解锁自有设备并接受数据会丢失的风险。

### 1. 生产运行态安全自查（每次巡检 / 变更前）

- [ ] `getenforce` 输出为 `Enforcing`（不是 `Permissive`，更不是 `Disabled`）。
- [ ] `/etc/selinux/config` 中配置为 `SELINUX=enforcing` 且 `SELINUXTYPE=targeted`（或既定基线）。
- [ ] `semanage permissive -l` 输出为空（无排障后忘记删除的遗留宽容域）。
- [ ] `seinfo --permissive`（Linux）或 `sepolicy-analyze permissive`（Android user 构建）符合基线。
- [ ] `auditd` 服务正常运行，`auditctl -s` 显示已配置合理的缓冲 `-b` 与限速 `-r`。
- [ ] 容器部署清单中不存在对 `/`、`/etc`、`/var`、`/home` 的 `:z` / `:Z` 误挂载，且无未经审批的 `label=disable`。

### 2. Linux `.te` 模块提审红线

- [ ] 确认已优先排查 `fcontext`、`port`、`boolean`，确实无法覆盖才新增 `.te`。
- [ ] 规则来源不是直接 `audit2allow -a -M`，每条 `allow` 均已逐行核对 `scontext`、`tcontext`、`tclass`、`perms`。
- [ ] 不存在对 `default_t`、`admin_home_t`、`user_home_t`、`unlabeled_t`、`tmp_t` 的直接业务放行。
- [ ] 不存在未经安全负责人双人复核的 `unconfined_t`、`dac_override`、`sys_admin`、`execute_no_trans`、`execmem`。
- [ ] 模块版本号明确，配套 `.fc` 路径正则已用 `restorecon -nRFv` 预演通过。
- [ ] 变更单已附上 1 分钟回滚命令（`semodule -r <module>` + `restorecon` + 原 `semanage export` 备份）。

### 3. Android SEPolicy 提审与 `neverallow` 核对

- [ ] `.te` 与 `*_contexts` 落在正确 Treble 分区（`system` / `system_ext` / `vendor` / `odm`）。
- [ ] 没有越界修改 `system/sepolicy` 中的 `neverallow` 定义或随意新增例外豁免。
- [ ] 所有新设备节点、属性、Binder/AIDL 服务均已补齐精确映射（未落在 `device`/`default_prop`/`default_android_service`）。
- [ ] 所有 `vendor` 属性均符合 `vendor.*` / `persist.vendor.*` 前缀规范并使用 `vendor_internal_prop()` / `vendor_public_prop()`。
- [ ] 未在任何 `.te` 文件中遗留 `permissive <domain>;`。
- [ ] 完整执行 `m sepolicy` 零 `neverallow` 报错，且 `userdebug` 实机 `Enforcing` 模式下主流程无新增预期外 AVC。

---

## 实战要点与随身工具箱

干了十几年 Linux 内核安全与 Android SEPolicy 评审，踩过的坑能装两卡车。收尾这一节不讲大道理，只留最值钱的“保命干货”。

### 核心避坑铁律

1. **“排障先看 `audit2why`，改标永远不用 `chcon`。”** 临时 `chcon` 是给自己埋下两周后的凌晨告警，把 `semanage fcontext -a` + `restorecon -RFv` 刻进肌肉记忆。
2. **“能开单域宽容，绝不敲 `setenforce 0`。”** `semanage permissive -a <domain>` 能把排障爆炸半径锁死在 1 个服务内，排查完立刻 `-d` 回收，把这一步写进工单完成条件。
3. **“宁可多花 5 分钟写专属类型，也绝不给 `default_t`、`admin_home_t` 或 `default_prop` 开 `allow`。”** 兜底类型就是安全防线的纸糊窗户，一旦开洞，后面所有人都会顺着这个洞往里塞权限。
4. **“正则永远记 `(/.*)?`，`mv` 完永远补 `restorecon`。”** 一条正则少个括号，一条 `mv` 忘了重打标，占掉了日常线上 SELinux 故障的一半。
5. **“Android `neverallow` 报错不是编译器刁难你，而是系统在救你的架构。”** 看到冲突先问自己“跨分区了吗？缺专属类型了吗？”，不要删除 AOSP 的 `neverallow` 护栏。

### 随身工具箱

把这 5 个极短的只读别名写进你个人跳板机或开发机的 `~/.bashrc`（生产变更前随时排查）：

```bash
# 1. 快速看最近 10 分钟的 AVC 并翻译原因
alias avcwhy='ausearch -m avc -ts recent | audit2why'

# 2. 快速按今日统计 AVC 拒绝排行榜
alias avctop='aureport -a --summary'

# 3. 巡检本机所有“非官方默认”的 SELinux 定制（fcontext / port / boolean / permissive）
alias seldiff='echo "=== PERMISSIVE ==="; semanage permissive -l; echo "=== FCONTEXT ==="; semanage fcontext -l -C; echo "=== PORT ==="; semanage port -l -C; echo "=== BOOLEAN ==="; semanage boolean -l -C'

# 4. 预览重打标影响面（只看结果不写入磁盘）
alias rconpreview='restorecon -nRFv'

# 5. Android 一键抓取过滤后的 AVC 行
alias adbsel='adb logcat -d -b all | grep "avc:.*denied"'
```


### 常见失误复盘

- **复盘一：一次 `podman run -v /var/log:/logs:Z` 引发的午夜惊魂**某同事想快速搭一套临时日志收集容器，顺手对宿主机 `/var/log` 加了大写 `:Z`。 几分钟后监控报警炸锅：宿主机 `rsyslogd`、`sshd`、`journald`、`nginx` 全部失去写日志权限，部分服务因为打开日志失败直接退出。
- **现场救火**：万幸现有 SSH 会话未断，立刻停止该容器，执行 `restorecon -RFv /var/log` 把整棵日志目录恢复为系统默认类型，然后逐一重启受影响守护进程，业务 12 分钟恢复。  
- **永久止血**：只在 `/var/log/my-app` 这类独立子目录做只读挂载 `:ro,z`；在 CI/CM 模板检查里直接拦截针对 `/`、`/etc`、`/var`、`/var/log`、`/home` 的 `:z`/`:Z` 挂载规则。

- **复盘二：三年 `SELINUX=disabled` 的老数据库合规整改事故**某团队接到等保复测整改通知，要求周末把 40 台核心机器的 `SELINUX=disabled` 改成 `enforcing`。
- 值班工程师改完 `/etc/selinux/config` 直接重启第一台备库，机器启动到一半卡死在挂载与系统服务启动阶段，SSH 完全连不上，只能进带外控制台（iLO/IPMI）挂单用户模式抢救。
- **根本原因**：三年间系统升过无数包、写过百万个数据文件，全盘缺失 `security.selinux` 扩展属性，直接上 `Enforcing` 必然大面积失联。  
- **标准补救**：带外改回 `Permissive` 并 `touch /.autorelabel`，先用备库完整跑通 48 分钟全盘重打标与 7 天零业务 AVC 观测后，才按滚动批次安全切换 `Enforcing`。

- **复盘三：图省事直接 `audit2allow -a -M` 埋下的越权暗雷**某业务上线后静态文件报 `403`（本质是运维 `mv` 了 `/root/dist` 到 `/srv/www`），值班人员顺手敲了网上抄来的 `audit2allow -a -M fix && semodule -i fix.pp`。
- 当时网站立刻恢复了，但半年后安全渗透测试时，红队利用一个轻微的 PHP 文件读取漏洞，不仅读走了网站配置，还**成功读取了 `/root/.ssh/` 和管理员备份脚本**——复盘 `semodule -c -E fix` 一看，赫然躺着一句 `allow httpd_t admin_home_t:file { read open getattr };`。
- **教训**：**让业务“先跑起来”有 100 种办法，但安全工程只认最小权限那一种。** 掌握了本教程的排查闭环与审核清单，你就再也不会亲手给自己留这种定时炸弹。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`SELinux`** | Security-Enhanced Linux | Linux/Android 强制访问控制安全护栏 |
| **`DAC`** | Digital-to-Analog Converter | 数模转换器：把数字信号变回电压或声音 |
| **`SSH`** | Secure Shell | 加密远程登录协议，运维安全连进 Linux 服务器敲命令 |
| **`HAL`** | Hardware Abstraction Layer | 硬件抽象层：屏蔽芯片差异给上层统一接口 |
| **`AOSP`** | Android Open Source Project | 谷歌开源的 Android 底层源码 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`AIDL`** | Android Interface Definition Language | Android 跨进程调用服务的接口定义语言 |
| **`Kubernetes`** | Kubernetes (K8s) | 大规模容器集群调度、自愈与滚动升级平台 |
| **`K8s`** | Kubernetes | 容器编排系统：自动管大规模容器扩缩容与自愈 |
| **`OTA`** | Over-The-Air Update | 空中无线升级：远程给设备推送新固件 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`PR`** | Pull Request | 合并请求：提交代码前请队友审查改动再合入主分支 |
| **`CI/CD`** | Continuous Integration / Delivery | 自动化构建、测试、打包与发布流水线 |
| **`Ansible`** | Ansible | 免客户端批量配置多台服务器的自动化运维工具 |


### 精通级毕业验收项目与交付标准（SELinux 零基础到精通：Linux 强制访问控制、排障治理与 Android SEPolicy 实战（32 课 + 3 附录））

- **综合实战任务**：独立完成一台 Linux 测试机的安全加固、网络排障与服务反向代理/TLS 部署清单。核心检验术语：`SELinux`、`DAC`、`SSH`、`HAL`。
- **安全与边界红线**：操作前备份配置（如 `sshd_config`），保留备用会话防失联。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 给出复现命令与日志证据，定位 DNS/端口/权限/证书任一常见故障 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 遇到报错就盲目开放所有用户写权限或关防火墙，留下致命安全洞 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
