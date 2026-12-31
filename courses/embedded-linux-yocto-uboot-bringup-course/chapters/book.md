# 嵌入式 Linux 系统构建与 Bring-up：U-Boot、Buildroot/Yocto、根文件系统与 A/B OTA（32 课 + 3 附录）


> **合规、开源许可与安全边界**：
> 1. **GPLv2 / LGPL 开源合规与 SBOM 追踪**：Linux 内核、U-Boot 与 BusyBox 遵循 GPLv2（或 GPLv2-only），量产分发固件时必须履行对应源码提供义务（Written Offer 或源码包公开），并区分内核模块与用户态闭源业务程序的动态/静态链接边界；建议在构建管线中自动产出 **SPDX 2.3 / CycloneDX SBOM** 与许可证清册，降低商业合规风险。
> 2. **安全启动、签名 OTA 与设备安全基准**：联网与工业设备量产前应参照 **EU CRA（欧盟网络弹性法案）** 与 **IEC 62443-4-2** 的基础安全基线设计：开启签名启动（Verified Boot / FIT 签名）、签名 OTA（RAUC/SWUpdate CMS/RSA/ECDSA）、最小权限服务、关闭调试串口/默认弱口令、禁用未加密 Telnet，并建立 CVE 漏洞响应机制。**严禁**将测试用私钥（`dev.key`）打入量产代码仓库或出货固件；任何密钥注入均应在受控产线 HSM/安全工位完成。
> 3. **实验台电源与 UART 安全**：真实开发板 Bring-up 接线前**务必先断电**，严禁在未确认板端电平（1.8 V 还是 3.3 V）的情况下直接插入 USB-TTL 模块，否则极易倒灌烧毁 SoC UART 引脚；使用可调稳压电源首次上电时务必设定限流保护（如 5 V / 500 mA），观察到异常发热或电流骤升立即断电排查短路。

---

## 阶段一：零基础——启动链全景、交叉编译与 QEMU 实验台（第 1–6 课）

### 第 1 课 `【零基础必修】` 互动实验室：A/B 分区规划、构建系统选型与启动排障
#### 核心内容

**一句话：互动实验室：A/B 分区规划、构建系统选型与启动排障。**

在正式敲下第一条 `make` 或 `bitbake` 命令之前，先建立三个贯穿整个嵌入式 Linux 职业生涯的工程直觉：

1. **存储空间算盘**：为什么一块标称 4 GB 的 eMMC 装不下“膨胀到 1.8 GB 的 rootfs × 2”？为什么 SPI-NOR 32 MB 也能做出断电不砖的 A/B 升级？这取决于分区对齐粒度、冗余 U-Boot 环境变量、只读 SquashFS 压缩比与安全余量预留。
2. **构建工具选型**：个人做 1 个网关原型、小团队做 2 款设备、大团队维护 8 个 SoC SKU 且面临 EU CRA 十年安全维护，该选 **Buildroot**、**Yocto Project** 还是 **Debian/Ubuntu Core**？
3. **排障分层定位**：板子上电串口黑屏、卡在 `Starting kernel ...`、报错 `VFS: Unable to mount root fs`、OTA 升级后莫名回滚——嵌入式排障的核心永远是“**先定层级，再看寄存器/日志，最后改代码**”。

下方互动实验室已经把这三个核心决策工具封装在浏览器端，你可以随时回来拖动滑块演算自己的项目参数。

<!-- WIDGET:embed_linux_lab -->

**本课上手任务（5 分钟）**：
- 在标签 1 中依次点击 `SPI-NOR 32 MB` 与 `eMMC 4 GB`，对比为什么 SPI-NOR 往往不强求独立 64 MB 的 `rescue` 分区，而 eMMC 建议按 4 MB 擦除组对齐并预留 ≥ 15% 余量。
- 在标签 2 中把“长期维护、CVE 与 SBOM 合规”从“低”切到“高”，观察 **Buildroot** 与 **Yocto Project** 的评分反转。
#### 核查与边界

- 在标签 3 中把 6 类高频启动/构建故障逐个点一遍，熟悉每一步对应的排查层与命令模板。

---

> **主流开发工具 / IDE**：推荐使用 **CLion / VS Code（C/C++、CMake、Python、Device Tree 扩展）**，**勿用系统记事本编写代码**。
### 第 2 课 `【零基础必修】` MCU/RTOS 与嵌入式 Linux 的本质分水岭

很多硬件和单片机工程师在立项时最容易纠结：“STM32H7 都能跑到 480 MHz 了，为什么还要上 Linux？” 判断标准从来不是主频有多高，而是**硬件是否具备 MMU（内存管理单元）**，以及**软件复杂度、并发隔离、网络协议栈与生态复用**是否跨过了 RTOS（实时操作系统） 的甜点区。

| 对比维度 | MCU + RTOS（FreeRTOS / Zephyr） | 嵌入式 Linux（ARM Cortex-A / RISC-V） |
| :--- | :--- | :--- |
| **关键硬件门槛** | 无需 MMU；几十 KB SRAM、数百 KB Flash 即可运行 | **必须有 MMU**（或特殊 uClinux 场景）；通常 ≥ 32 MB DRAM、≥ 16 MB Flash |
| **内存与进程隔离** | 单一地址空间，一个任务写野指针可能拖垮整机 | 虚拟内存 + 页表保护；单个用户态进程崩溃不影响内核与其他服务 |
| **启动耗时** | 毫秒级（1–50 ms 上电即跑业务） | 常规 5–15 s；深度裁剪可压至 0.8–2 s |
| **实时性边界** | 天然硬实时（中断抖动微秒级） | 默认非硬实时；配合 `PREEMPT_RT` 补丁可达数十微秒级软/准硬实时 |
| **软件生态与网络** | LwIP、mbedTLS、MQTT、基础文件系统 | 完整 TCP/IP/IPv6、OpenSSL/TLS 1.3、Python/Go/Rust、SQLite、容器、音视频、Web |
| **BOM 与功耗** | 芯片几元至十几元，待机 µA 级 | SoC + PMIC + DDR + Flash 整套成本显著更高，待机通常 mW–W 级 |
| **典型场景** | 电机控制、穿戴传感器、超低功耗阀门、CAN 节点 | 工业边缘网关、智能 IPC、路由器、充电桩主控、人机 HMI、边缘 AI 盒子 |

- **32 MB RAM 的工程分界线**：在嵌入式领域，业界常把 **32 MB DRAM + 16 MB SPI-NOR/NAND** 视为经典裁剪版 Linux 的“实用底线”。
- 借助 `musl` C 库、精简版 BusyBox、裁剪后的内核（4–5 MB）与 SquashFS 根文件系统（4–8 MB），可在 32 MB RAM 上稳稳跑起带 TLS 通信和 Web 配置页的路由器或采集器。
- 低于这个规格时，硬塞 Linux 会让工程师陷入无止境的 OOM 折磨，不如踏实选择 RTOS；而如果产品涉及**多协议并发、HTTPS/MQTT/gRPC 加密网关、远程 SSH 运维、频繁 OTA 演进或音视频处理**，Linux 带来的研发效率红利会呈指数级放大。

- **“混合架构”才是现代高端产品的常态**：别把 MCU 和 Linux 看成非此即彼。
- 充电桩、工业 PLC、机器人主控普遍采用 **Linux 负责联网/UI/OTA/算法 + MCU 负责毫秒级安全继电器/PWM/采样** 的异构方案，甚至在单颗 SoC（如 i.MX8M / AM62x / STM32MP1）内通过 **Cortex-A 跑 Linux + Cortex-M 跑 RTOS**，两者经由 **RPMsg / Shared Memory** 通信，兼得安全实时与丰富生态。

---
### 第 3 课 `【零基础必修】` 嵌入式 Linux 的五大核心积木
#### 核心内容

**一句话：BSP 包目录较多，可按五大核心组件拆解理解。**

BSP 包目录较多，可按五大核心组件拆解理解。其实拆开任何一台跑 Linux 的路由器、摄像头或工业网关，它的软件世界永远只由 **五大核心积木** 拼成。只要记住每一块积木“是谁编的、放哪儿、谁负责加载它”，你就拥有了全局地图。

1. **交叉编译工具链（Cross-Toolchain）**：运行在你的 x86_64 开发机上，但生成 ARM64/ARM32/RISC-V 目标机指令的编译器集合。包括 `gcc` / `clang`、二进制工具 `binutils`（`ld`、`as`、`objdump`、`readelf`）、C 标准库（`glibc`、`musl` 或 `uClibc-ng`）以及目标机内核头文件与 `sysroot`。
2. **引导加载程序（Bootloader）**：典型代表是 **U-Boot**（及其前置阶段 TPL/SPL，或 ARM64 上的 TF-A）。它负责在操作系统接管前初始化最关键的硬件（时钟、串口、DDR 内存控制器、存储介质），从 Flash/eMMC/网络加载内核、设备树与内存盘，校验签名，最后把控制权移交给内核。
3. **Linux 内核与设备树（Kernel + DTB）**：内核（如 `Image` / `zImage`）是操作系统心脏，管理进程调度、虚拟内存、网络协议栈、文件系统与驱动框架。**设备树二进制文件（DTB，`.dtb`）** 则把板级硬件描述（哪个引脚做 UART、哪颗 PMIC 供电、网口 PHY 地址是多少）从内核代码中解耦出来，实现“同一份内核镜像适配多款硬件板卡”。
4. **根文件系统（RootFS）**：内核启动完毕后挂载的第一个目录树 `/`，包含标准库（`libc.so`）、基础命令（BusyBox 或 GNU coreutils）、初始化进程（PID 1：`init` 或 `systemd`）、系统配置 `/etc`、驱动内核模块 `/lib/modules` 以及你自己的业务程序。
5. **用户态应用与升级/运维体系（User App & OTA）**：真正产生业务价值的守护进程、Web/MQTT 服务、看门狗喂狗服务，以及支撑设备在野生存活的 **A/B OTA 客户端（RAUC / SWUpdate / OSTree）** 与远程观测代理。

```text
[开发机 Host x86_64]
   └── Cross-Toolchain (aarch64-linux-gnu-gcc + sysroot)
            ├── 编译产出 ① U-Boot (SPL + u-boot.itb)   ──> 烧录至引导区 (RAW / boot0)
            ├── 编译产出 ② Kernel (Image) + DTB (.dtb) ──> 打包为 FIT (fitImage)
            ├── 编译产出 ③ RootFS (squashfs / erofs)   ──> 烧录至 rootfs_a / rootfs_b
            └── 编译产出 ④ User App + RAUC/SWUpdate    ──> 集成进 RootFS 或独立 App 分区
```

#### 初学者最易犯的混用误区

- 把 **Kernel 源码** 当成整个嵌入式 Linux，结果发现编完内核只有几 MB 根本起不来——少了 RootFS 内核就会 panic；或者把 **Buildroot/Yocto** 当成另一种内核——它们其实是**自动化构建编排器**，负责把上述第 1 到第 5 块积木一次性、可复现地拉取源码、打补丁、交叉编译并打包成可烧录镜像。

---

#### 核查与边界

### 第 4 课 `【零基础必修】` 上电完整启动链：从 BootROM 到 PID 1
#### 核心内容

**一句话：上电完整启动链：从 BootROM 到 PID 1。**

按下电源键的 0 毫秒，SoC 的 CPU 寄存器里还没有任何操作系统概念，它只认硬件电路固化的复位向量地址。理解从复位到用户态命令行出现之间每一次“交棒”，是日后排查所有启动卡死的根本前提。

> 🖼️ **配图占位（P-485）**：`assets/illustrations/embedded-linux-yocto-uboot-bringup-course/01-embedded-linux-boot-chain.webp`（16:9）—— 上电固化引导、二级引导程序、内核设备树到用户态根文件系统启动链图。

我们以主流 **ARMv8 (AArch64)** SoC 为例，完整拆解 6 棒接力：

1. **BootROM（片内固化只读 ROM）**：出厂刻死在硅片里，不可修改。上电后读取启动选择引脚（Boot Pins）或 eFuse，确定从 eMMC、SD、SPI-NOR 还是 USB 恢复模式加载下一阶段镜像到片内极小的 SRAM（几十至几百 KB）。如果启用了安全启动，BootROM 会先用熔丝里的公钥哈希验证下一阶段的签名。
2. **TPL / SPL（或 TF-A BL2）**：片内 SRAM 容量有限，塞不下动辄 1 MB 的完整 U-Boot，而此时片外 DDR 内存还没初始化！所以先由 **TPL（Tiny Program Loader）/ SPL（Secondary Program Loader）** 跑在 SRAM 里，完成关键时钟 PLL、供电 PMIC 与最复杂的 **DDR DRAM 训练与校准**。内存可用后，SPL 把主 U-Boot（和 ARM64 下的 BL31/OP-TEE）搬运到 DDR 中并跳转执行。
3. **U-Boot（完整二级引导程序）**：此时 DDR 已就绪，U-Boot 初始化串口、eMMC、以太网、USB、加密引擎，读取环境变量（`bootcmd`、`bootargs`、OTA 槽位计数 `bootcount`），从存储或网络加载 **FIT 镜像（内含 Kernel + DTB + 可选 initramfs）** 到指定 DRAM 地址，校验哈希/RSA/ECDSA 签名，设置好内核启动参数并关闭数据缓存/MMU（按架构启动协议要求），跳转至内核入口。
4. **Linux Kernel 启动阶段**：解压自身（若为压缩镜像），初始化页表、异常向量、调度器、内存管理（Buddy/Slab）、解析 DTB 并按驱动匹配顺序（`probe`）点亮串口、时钟、中断控制器、存储控制器和文件系统。
5. **可选阶段 Initramfs（初始内存根文件系统）**：当真实根文件系统位于加密分区（dm-crypt）、dm-verity 校验卷、NFS 或需要早期用户态解密/拼装 RAID 时，内核会先挂载内存盘里的 `/init` 脚本完成前置准备，再通过 `switch_root` 切换至真正的磁盘/Flash 根文件系统。
6. **PID 1 用户态 Init**：内核执行 `/sbin/init`（或 `bootargs` 里 `init=` 指定的程序，如 BusyBox init、`systemd` 或 `s6`），挂载 `/proc`、`/sys`、`/dev`、`/data`、OverlayFS，启动网络、SSH、业务守护进程与看门狗喂狗，最终打印登录提示符 `login:`。

**核心交棒参数速查**：
- **TPL/SPL → U-Boot**：通常以 `u-boot.itb` 或固件容器格式传递，确保地址空间不重叠。
- **ARM64 U-Boot → Kernel**：寄存器 `x0` 必须存放 **DTB 的物理内存地址**，`x1–x3` 清零；命令行参数 `bootargs` 会由 U-Boot 自动写入 DTB 的 `/chosen/bootargs` 节点。
#### 核查与边界

- **Kernel → PID 1**：以内核态执行 `run_init_process()` 依次尝试 `/sbin/init`、`/etc/init`、`/bin/init`、`/bin/sh`，全部失败则触发 `Kernel panic - not syncing: No working init found`。

---
### 第 5 课 `【零基础必修】` 交叉编译解剖：Triple、ABI、sysroot 与 musl vs glibc
#### 核心内容

**一句话：Triple、ABI、sysroot 与 musl vs glibc。**

交叉编译之所以让新手频频报错，往往不是代码语法错，而是**搞混了三台机器的角色**，或者**把宿主机 `/usr/include` 头文件错误地喂给了目标机编译器**。

**1. 看懂编译器前缀（GNU Target Triple）**
交叉编译器名称遵循 `arch-vendor-os-abi` 四段（有时省略 vendor）命名法：
- `aarch64-linux-gnu-gcc`：64 位 ARMv8 架构、Linux 内核、GNU glibc 动态库。
- `arm-linux-gnueabihf-gcc`：32 位 ARM 架构、Linux、GNU EABI、**`hf` 表示硬浮点（Hard-Float）**，浮点参数直接走 VFP/NEON 寄存器，性能远高于软浮点 `gnueabi`。**注意**：`gnueabi` 与 `gnueabihf` 二进制绝对不兼容，混链会直接触发难以排查的非法指令或段错误。
- `aarch64-linux-musl-gcc`：64 位 ARMv8、Linux、使用 **musl libc** 而非 glibc。
- `riscv64-linux-gnu-gcc`：64 位 RISC-V 架构。

**2. 理解三元组：`build`、`host`、`target`**
使用 Autotools（`./configure`）编译开源软件时，这三个参数决定一切：
- `build`：正在执行编译动作的机器（通常是 `x86_64-pc-linux-gnu`）。
- `host`：编出来的可执行文件**运行在哪台机器**（例如 `aarch64-linux-gnu`）。
- `target`：只有构建编译器/调试器本身时才有意义，表示“编出来的编译器要生成哪个架构的代码”。

- **3. `sysroot` 为什么是交叉编译的生命线**`sysroot` 是目标机文件系统在开发机上的“微型影子目录”，里面装着目标机专属的 `usr/include` 头文件与 `lib`、`usr/lib` 共享库。
- 传递 `--sysroot=/opt/sdk/sysroot` 能把头文件与库搜索根锚死在目标环境，防止编译器偷用开发机的 x86_64 `.so` 库。

```bash
# 查看工具链默认 sysroot 与编译配置
aarch64-linux-gnu-gcc -print-sysroot
aarch64-linux-gnu-gcc -v

# 用最小命令交叉编译并校验 ELF 目标架构（绝不能是 x86-64）
aarch64-linux-gnu-gcc --sysroot=/path/to/sysroot -O2 -Wall hello.c -o hello
file hello
# 预期输出包含: ELF 64-bit LSB executable, ARM aarch64, dynamically linked, ...
aarch64-linux-gnu-readelf -d hello | grep NEEDED
```

**4. `musl` vs `glibc` 选型对照**

| 维度 | `glibc` | `musl` |
| :--- | :--- | :--- |
| **镜像体积** | 较大（基础 libc + 配套库约 3–8 MB） | 极小（静态/动态可压至 ~600 KB–1 MB） |
| **静态链接** | 不友好（NSS/DNS 解析仍依赖动态 `.so`） | 天生友好，轻松产出零依赖单文件静态二进制 |
| **生态兼容性** | 100% 事实标准（闭源 SDK、AI 推理库、Python 轮子首选） | 偶发兼容坑（线程栈默认 128 KB 小于 glibc 8 MB、部分 GNU 扩展缺失） |
#### 核查与边界

| **适用场景** | eMMC ≥ 4 GB 的网关、视觉、边缘计算、复杂业务 | 16–32 MB Flash 极简固件、OpenWrt 类路由器、容器化单程序 |

---
### 第 6 课 `【零基础必修】` 无硬件实验台：QEMU virt 开发板、串口控制台与 TFTP/NFS
#### 核心内容

**一句话：没有物理开发板同样能完整走通 U-Boot、内核、设备树与根文件系统全流程。**

没有物理开发板同样能完整走通 U-Boot、内核、设备树与根文件系统全流程！**QEMU 的 `virt` 机器**内置标准的 PL011 串口、virtio 块设备、virtio 网卡与标准 ARM 通用定时器，是全球 BSP 工程师验证构建脚本与 CI 冒烟测试的首选武器。

**1. 在 Ubuntu/WSL2 安装最小环境**
```bash
sudo apt update
sudo apt install -y \
  qemu-system-arm qemu-system-misc \
  gcc-aarch64-linux-gnu g++-aarch64-linux-gnu \
  bison flex libssl-dev libncurses-dev bc lzop u-boot-tools \
  device-tree-compiler cpio rsync git python3 \
  tftpd-hpa nfs-kernel-server picocom
```

**2. 理解三件套如何协作加速 Bring-up**
每次改一行内核驱动或应用程序，如果都要重新打包整镜像 → 写回 SD 卡 → 插卡 → 上电，一天调试不了十次。专业 BSP 工程师的桌面标配是 **“本地串口 + TFTP 拉内核 + NFS 挂根文件系统”**：
- **TFTP（UDP 69 端口）**：轻量的无认证文件传输协议，U-Boot 里一行 `tftp ${kernel_addr_r} Image` 几百毫秒就能把新编译的内核和 `.dtb` 拉进内存启动。
#### 核查与边界

- **NFS（网络文件系统）**：让开发板内核直接通过网口把你开发机上的 `/srv/nfs/rootfs` 目录挂载为根目录 `/`！你在宿主机改完应用配置或替换一个二进制，板端即刻生效，不用重启也不用重新烧录。

**3. 跑通你的第一个 QEMU ARM64 串口终端**
```bash
# 假设已有 U-Boot 或 Kernel (Image) + 最小 initramfs.cpio.gz
qemu-system-aarch64 \
  -M virt -cpu cortex-a53 -m 512M -smp 2 \
  -nographic \
  -kernel Image \
  -append "console=ttyAMA0,115200 rdinit=/init earlycon" \
  -initrd rootfs.cpio.gz
```
退出 QEMU 串口的快捷键是：`Ctrl-A`，松开后再按 `X`。记住 `-nographic` 会把 QEMU 的监控台与 PL011 串口都复用到当前终端，适合无界面 CI 自动化。

**4. 一键准备宿主机 TFTP / NFS 共享目录（后续课程复用）**
```bash
sudo mkdir -p /srv/tftp /srv/nfs/rootfs
sudo chown -R $USER:$USER /srv/tftp
# /etc/exports 示例（仅限可信局域网调试网段，切勿暴露公网！）
echo "/srv/nfs/rootfs 192.168.50.0/24(rw,sync,no_subtree_check,no_root_squash)" | sudo tee -a /etc/exports
sudo exportfs -ra
sudo systemctl restart tftpd-hpa nfs-kernel-server
```

---
## 阶段二：入门——U-Boot 深度剖析、FIT 签名镜像与内核/设备树 Bring-up（第 7–13 课）

### 第 7 课 `【核心必学】` U-Boot 内部架构：defconfig、板级初始化与冗余环境变量
#### 核心内容

**一句话：是嵌入式 Linux 世界绝对的事实标准。**

**U-Boot（Universal Boot Loader）** 是嵌入式 Linux 世界绝对的事实标准。从几美元的物联网模块到数千元的工业边缘服务器，超过八成 Linux 设备都在用它引导。理解 U-Boot 不是背命令，而是摸清它的**配置体系、代码分层与环境变量防断电机制**。

**1. 源码骨架与 `defconfig` 机制**
U-Boot 完整借用了 Linux 内核的 Kconfig 构建系统。常用目录分工如下：
- `arch/arm/`：架构级启动汇编（`start.S`）、设备树（`dts/`）与片上外设代码。
- `board/<vendor>/<board>/`：板级初始化代码（引脚、电源、DDR、MAC 读出、环境变量默认配置）。
- `configs/*_defconfig`：每款开发板的出厂配置文件，例如 `qemu_arm64_defconfig`。
- `drivers/`：复用 **Driver Model（DM）** 驱动模型的通用驱动（MMC、ETH、SPI、I2C、USB、RTC、Watchdog）。
- `cmd/`：所有交互式命令行命令（每个 `U_BOOT_CMD(...)` 宏对应一个命令）。

在 QEMU ARM64 上亲手编译 U-Boot 只需 4 行命令：
```bash
git clone --depth 1 -b v2024.10 https://source.denx.de/u-boot/u-boot.git
cd u-boot
make CROSS_COMPILE=aarch64-linux-gnu- qemu_arm64_defconfig
make CROSS_COMPILE=aarch64-linux-gnu- -j$(nproc)
# 产物：u-boot.bin（可直接用 qemu-system-aarch64 -bios u-boot.bin 启动）
```

- **2. 理解环境变量（Environment）与 `CRC32` 冗余双写**U-Boot 用一组 `KEY=VALUE` 字符串控制启动行为（如 `bootdelay`、`bootcmd`、`bootargs`、`ipaddr`、`serverip`、OTA 的 `bootcount`）。
- 一旦执行 `saveenv`，它会把这些变量序列化后连同 **4 字节 CRC32 校验和** 写入 Flash/eMMC 的专用偏移处。

- **单份 Env 的致命隐患**：假设工厂测试或 OTA 升级刚调用 `saveenv` 擦除旧扇区、新数据只写了一半突然拔电，下次上电 CRC32 校验必然失败！
- U-Boot 会报警 `Warning - bad CRC, using default environment` 并回退到写死的默认配置，导致 IP 丢失、A/B 槽位错乱甚至无法启动。

- **量产必修解法：冗余环境变量（Redundant Environment）**在 `defconfig` 中开启 `CONFIG_SYS_REDUNDAND_ENVIRONMENT=y`，分配两个等大的独立分区/偏移（例如 `uboot-env1` 和 `uboot-env2`）。
#### 核查与边界

- 每个副本头部增加 1 字节单调递增的 **世代标记（Flags / Counter）**。 每次 `saveenv` 只写**当前较旧的那个副本**，写完校验无误再更新标记。 即使写入途中断电，另一份副本依然完好有效！

```text
# /etc/fw_env.config（供 Linux 用户态 fw_printenv / fw_setenv 与 RAUC 使用）
# 格式: 设备路径        偏移       大小      擦除块大小
/dev/mmcblk0           0x400000   0x10000   0x10000
/dev/mmcblk0           0x410000   0x10000   0x10000
```
**铁律**：U-Boot 编译时的 `CONFIG_ENV_OFFSET`、`CONFIG_ENV_OFFSET_REDUND`、`CONFIG_ENV_SIZE` 必须与用户态 `/etc/fw_env.config` 逐字节完全一致，否则在 Linux 里执行 `fw_setenv` 会直接写花分区表或内核。

---
### 第 8 课 `【核心必学】` SPL / TPL 与 DDR DRAM 初始化直觉

刚做板卡 Bring-up 的工程师最常疑惑：“为什么编译完 U-Boot 目录里冒出一堆文件：`u-boot.bin`、`u-boot-spl.bin`、`u-boot-tpl.bin`、`u-boot-with-spl.bin`、`u-boot.itb`？” 答案只有一个词：**SRAM 空间约束与 DDR 初始化**。

**1. 为什么非要有 TPL 和 SPL？**
- 当 SoC 刚上电时，片外几百 MB 到几 GB 的 DDR4/LPDDR4 内存**还是一片未通电校准的“死硅”**，CPU 只能运行在片内几十 KB 的静态 SRAM 上。
- 完整的 U-Boot（含网络栈、USB、文件系统、FIT 解密、Shell 命令）体积常达 800 KB–1.5 MB，根本塞不进 SRAM。
- 于是 U-Boot 拆出**“浓缩版先头部队”**：
  - **SPL（Secondary Program Loader）**：仅保留时钟、UART、PMIC、DDR 控制器和最小存储驱动（eMMC/SPI），体积控制在 32–128 KB。它运行在 SRAM 里，点亮串口、完成 DDR 训练，然后把完整 U-Boot 搬到 DDR 并跳转。
  - **TPL（Tiny Program Loader）**：少数片内 SRAM 极端寒酸（如仅 8–16 KB）的 SoC，连 SPL 都塞不下，只好再拆出一级更小的 TPL 专门初始化 DDR，再由 TPL 把 SPL 搬入 DDR，SPL 再加载完整 U-Boot。

```text
BootROM (硅片固化)
   └──> [可选] TPL (8–16 KB SRAM)  ──初始化 DDR──┐
   └──> SPL (32–128 KB SRAM) ────────────────────┴──> 加载 U-Boot Proper (DDR) ──> Kernel
```

**2. DDR 初始化与校准直觉（硬件协作关键）**
软件工程师不必亲手推演差分信号阻抗公式，但必须理解 DDR 初始化在干什么，以及新板卡为什么最容易栽在这里：
- **时序参数（Timings）**：DDR3/DDR4/LPDDR4 颗粒不同品牌/容量/速率，其 `tRCD`、`tRP`、`tRAS`、刷新周期 `tREFI`、Bank/Row/Col 位宽都不同。如果板厂混贴了颗粒或 DTS 选错了 DDR 档位，轻则随机蓝屏死机，重则 SPL 刚跳转 U-Boot 就卡死。
- **ZQ 校准与读写训练（Read/Write Leveling / Training）**：高速 DDR 走线存在皮秒级长度差，SPL 中的 DDR 训练算法会在上电时动态扫描延时窗口（Data Eye 眼图中心），找到最稳定的采样点。
- **实测验证手段**：SPL 跑通但进入内核后偶发随机 Crash（每次出错指令地址都不一样），十有八九是 DDR 眼图裕量不足或供电纹波过大。此时可以在 U-Boot 下跑 `mtest` 压力测试（或跑原厂 DDR Stress Test 扫温测试），甚至尝试把 DDR 频率从 1600 MHz 降到 1333 MHz 做对比定位——如果降频立刻稳定，基本可以锁定是硬件/DDR 参数问题而非 Linux 代码 Bug。

---

### 第 9 课 `【核心必学】` U-Boot 命令行实战：TFTP、NFS、分区操作与启动命令
#### 核心内容

**一句话：U-Boot 命令行实战：TFTP、NFS、分区操作与启动命令。**

进入 U-Boot 交互提示符 `=>`，你就拥有了一把在操作系统启动前自由读写内存、磁盘与网络的瑞士军刀。熟练掌握下面 4 组高频命令，Bring-up 效率能翻三倍。

**1. 环境变量查看、临时修改与固化**
```bash
=> printenv                          # 打印全部环境变量
=> printenv bootcmd bootargs         # 打印指定变量
=> setenv serverip 192.168.50.10     # 临时修改（断电丢失）
=> setenv ipaddr 192.168.50.88
=> saveenv                           # 写入 Flash/eMMC（固化）
=> env default -a                    # 恢复编译默认环境（谨慎，需手动 saveenv 才生效）
```

**2. 网络启动调试（TFTP 拉内核与 DTB）**
```bash
# 查看内存地址规划，确保内核/DTB/Ramdisk 三者绝不重叠！
=> printenv kernel_addr_r fdt_addr_r ramdisk_addr_r
=> ping 192.168.50.10
=> tftp ${kernel_addr_r} Image
=> tftp ${fdt_addr_r} board.dtb
=> setenv bootargs "console=ttyS0,115200 root=/dev/nfs rw nfsroot=192.168.50.10:/srv/nfs/rootfs,v3,tcp ip=192.168.50.88:192.168.50.10:::gw:eth0:off rootwait"
=> booti ${kernel_addr_r} - ${fdt_addr_r}
```
注意三条启动命令的架构分工：
- `bootz`：启动 32 位 ARM 压缩内核 `zImage`（无 FIT）。
- `booti`：启动 **64 位 ARM（AArch64）或 RISC-V** 未压缩内核 `Image`（无 FIT）。
#### 核查与边界

- `bootm`：启动传统 `uImage` 或现代 **FIT 镜像（`.itb` / `fitImage`）**，量产项目强烈推荐统一使用 `bootm` + FIT。

**3. eMMC / SD / SPI-NOR 分区与裸数据检查**
```bash
=> mmc list                          # 列出所有 MMC 设备
=> mmc dev 0                         # 切换到 eMMC (dev 0)
=> mmc info                          # 查看容量、eMMC 版本、boot0/boot1 分区大小
=> part list mmc 0                   # 打印 GPT/MBR 分区表与 PARTUUID
=> ext4ls mmc 0:2 /boot              # 直接浏览 ext4 分区里的文件
=> fatls mmc 0:1 /                   # 浏览 FAT32 分区
=> mmc read 0x42000000 0x800 0x100   # 从扇区 0x800 读取 0x100 个扇区到内存
=> md.b 0x42000000 0x40              # 十六进制查看内存内容，核对镜像魔数
```

**4. 一键 NFS 切换辅助函数**在开发阶段可以将网络调试命令写入自定义变量 `netboot`，平时开机依然走 `bootcmd` 正常启动 eMMC，需要调试时只需敲 `run netboot`，既不破坏量产启动链，又能秒级切换内核版本。

---
### 第 10 课 `【核心必学】` FIT 镜像与签名校验：多组件安全封装标准
#### 核心内容

**一句话：FIT 镜像与签名校验：多组件安全封装标准。**

早年嵌入式开发流行把 `zImage`、`board.dtb`、`uInitrd` 分成三个散落的文件放在 `/boot` 里。这样做有三个主要问题：**无法原子配套**（内核升级了却忘了换 DTB）、**不支持多板卡复用**（一颗镜像要为 5 种硬件准备 5 套脚本）、**难以统一签名防篡改**。

- **FIT（Flattened Image Tree）** 是 U-Boot 给出的现代答案。
- 它复用设备树语法（`.its` 描述文件），通过 `mkimage` 把多个内核、多个 DTB、可选 Initramfs、SHA-256 哈希和 RSA/ECDSA 数字签名打包成**单一的 `.itb`（或 Yocto 中习惯称 `fitImage`）**。

**1. 一份真实的 FIT 描述文件（`fit-image.its`）**
```dts
/dts-v1/;

/ {
    description = "Signed FIT Image for Industrial Gateway (ARM64)";
    #address-cells = <1>;

    images {
        kernel-1 {
            description = "Linux Kernel 6.6 LTS";
            data = /incbin/("Image.lz4");
            type = "kernel";
            arch = "arm64";
            os = "linux";
            compression = "lz4";
            load = <0x40200000>;
            entry = <0x40200000>;
            hash-1 { algo = "sha256"; };
        };
        fdt-revA {
            description = "Gateway Board Rev A DTB";
            data = /incbin/("gw-revA.dtb");
            type = "flat_dt";
            arch = "arm64";
            compression = "none";
            hash-1 { algo = "sha256"; };
        };
    };

    configurations {
        default = "conf-revA";
        conf-revA {
            description = "Boot Linux on Gateway Rev A";
            kernel = "kernel-1";
            fdt = "fdt-revA";
            signature-1 {
                algo = "sha256,rsa2048";
                key-name-hint = "prod-signing-key";
                sign-images = "kernel", "fdt";
            };
        };
    };
};
```

**2. 生成签名 FIT 并把公钥注入 U-Boot 控制 DTB**
```bash
# 生成测试用 RSA-2048 密钥对（警告：仅限实验！量产私钥必须在离线 HSM 管理）
openssl genrsa -out keys/dev.key 2048
openssl req -batch -new -x509 -key keys/dev.key -out keys/dev.crt -days 3650

# 打包并签名 FIT，同时将公钥写入 u-boot.dtb 的 /signature 节点
mkimage -f fit-image.its -k keys -K u-boot.dtb -r fitImage.itb
```
- `-r` 表示把公钥标记为 `required = "conf"`，即 U-Boot 启动时**强制要求配置签名通过**，哪怕有人替换了 eMMC 上任意 1 比特的内核或 DTB，U-Boot 都会立刻打印 `Bad Data Hash` / `Signature verification failed` 并拒绝执行。
- 在 U-Boot 中直接一行命令按配置启动：
```bash
=> bootm ${loadaddr}#conf-revA
```
#### 核查与边界

- **常见防坑**：`sign-images = "kernel", "fdt";`（或者直接签署整个 `configuration` 节点）。只签单个 `kernel` 节点而不签 `configuration` 会存在“**节点混拼攻击**”——攻击者把合法内核与恶意/篡改的 DTB 拼到一起绕过校验。因此量产必须签署整个 `configuration`。

---
### 第 11 课 `【核心必学】` Bring-up 视角看设备树（DTS/DTB）：引脚、时钟、电源与在线排查
#### 核心内容

**一句话：Bring-up 视角看设备树（DTS/DTB）：引脚、时钟、电源与在线排查。**

对于嵌入式 Linux 驱动与 BSP 工程师来说，**设备树（Device Tree）就是硬件原理图的代码镜像**。它不写控制逻辑，只声明“板子上有什么外设、挂在哪条总线、寄存器地址是多少、用哪个时钟/电源/引脚复用、触发哪个中断”。

**1. Bring-up 最关键的 4 类属性片段**
下面是一段工业网关上挂载 UART3 与以太网 PHY 的典型 `.dts` 片段：
```dts
&pinctrl {
    uart3_pins: uart3-pins {
        pinmux = <PINMUX_GPIO(2, 4, FUNC_UART3_TX)>,
                 <PINMUX_GPIO(2, 5, FUNC_UART3_RX)>;
        bias-pull-up;
        drive-strength = <4>;
    };
};

&uart3 {
    pinctrl-names = "default";
    pinctrl-0 = <&uart3_pins>;
    clocks = <&cru PCLK_UART3>, <&cru SCLK_UART3>;
    clock-names = "apb_pclk", "baudclk";
    status = "okay";          /* 忘了改 okay 是新手外设不起作用的头号原因！ */
};

&i2c1 {
    status = "okay";
    clock-frequency = <400000>;

    rtc@51 {
        compatible = "nxp,pcf8563";  /* 驱动靠 compatible 字符串完成匹配 */
        reg = <0x51>;                /* 7-bit I2C 从地址 */
        interrupt-parent = <&gpio1>;
        interrupts = <12 IRQ_TYPE_LEVEL_LOW>;
        vdd-supply = <&reg_3v3_always>;
    };
};
```

#### 核查与边界

- **2. 牢记 DTS 的覆盖哲学（Overlay 叠加）**SoC 厂商提供基础的 `soc.dtsi`，核心板厂商提供 `som.dtsi`，你的底板只需写一份极短的 `carrier-board.dts`，通过 `&节点名 { status = "okay"; ... };` 引用并覆盖差异属性即可，避免直接复制一份上千行的 `.dts` 魔改。

**3. 板上运行时必会的 3 个排查指令**
当一个外设死活不出现 `/dev/ttyS3` 或 `/dev/rtc1` 时，别先怀疑芯片坏了，直接在板端用下面命令确认“内核最终吃进去的 DTB”到底长什么样：
```bash
# 1. 直接把当前生效的设备树还原成文本（需 dtc）
dtc -I fs -O dts /sys/firmware/devicetree/base 2>/dev/null | grep -A 12 "uart@"

# 2. 检查某节点 status 是否真的为 "okay"
cat /proc/device-tree/soc/serial@ff1a0000/status; echo

# 3. 检查 pinctrl、时钟、电源与 probe 延迟（EPROBE_DEFER）
cat /sys/kernel/debug/pinctrl/*/pinmux-pins | head -n 40
cat /sys/kernel/debug/clk/clk_summary | grep uart
cat /sys/kernel/debug/devices_deferred
```
**特别提示 `devices_deferred`**：如果某个驱动打印不出来且也不报错，去查 `devices_deferred`——多半是因为它依赖的电源 `regulator` 或 `gpio-controller` 还没就绪，内核把它挂进了延迟探测队列。

---
### 第 12 课 `【核心必学】` Linux 内核配置与裁剪：`menuconfig`、`savedefconfig` 与模块化取舍

原厂给的默认内核往往像辆塞满所有配件的房车，把蓝牙、声卡、几十种冷门网卡和 6 种文件系统全编了进去，体积动辄 25–40 MB，启动慢还扩大了安全攻击面。嵌入式内核工程的核心是 **精简、可复现、分层配置**。

**1. 黄金配置工作流（绝不直接把完整 `.config` 提交 Git）**
完整的 `.config` 有 6,000–10,000 行，跨小版本合并难度很高。标准做法是只维护最小差异的 **`defconfig`**（通常只有 150–400 行）：
```bash
# 1. 载入基础配置
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- defconfig

# 2. 交互式调整选项（可按 / 键搜索 CONFIG_XXX 符号及依赖关系）
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- menuconfig

# 3. 生成最小差异 defconfig 并覆盖保存到 arch/arm64/configs/
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- savedefconfig
cp defconfig arch/arm64/configs/my_gateway_defconfig

# 4. 更进阶的做法：使用配置片段（config fragments）按功能叠加
./scripts/kconfig/merge_config.sh -m .config fragments/readonly-fs.cfg fragments/hardening.cfg
```

**2. `=y`（Built-in 内置）vs `=m`（`.ko` 模块）决策规则**
- **必须设为 `=y`**：启动根文件系统所必需的一切链路——时钟、中断、pinctrl、eMMC/SD/SPI-NOR 控制器、根文件系统类型（如 `CONFIG_SQUASHFS=y`、`CONFIG_EROFS_FS=y`、`CONFIG_EXT4_FS=y`）、以及串口控制台驱动。如果把 `CONFIG_SQUASHFS` 设成 `=m` 又没用 initramfs，开机必触发 `VFS: Unable to mount root fs`。
- **适合设为 `=m`**：非启动关键且体积较大的外设（Wi-Fi/蓝牙驱动、USB 摄像头、4G 模组、特定传感器），以及需要开发阶段快速 `rmmod`/`insmod` 热替换调试的自定义驱动。

**3. 常用裁剪“瘦身大户”清单**
- 关掉不需要的文件系统（Btrfs、XFS、CIFS、FUSE 等）与调试选项（生产版按需关闭 `DEBUG_INFO` 以减缓编译和镜像膨胀，但 CI 务必归档未 strip 的 `vmlinux` 供崩溃回溯）。
- 按需移除多余 SoC 平台支持与 GPU/DRM 栈（纯无头网关关掉 `CONFIG_DRM` 和 `CONFIG_SOUND` 可立减数 MB）。
- 明确 `CONFIG_LOCALVERSION="-gw1.0"`，让 `uname -r` 自带产品标识，杜绝不同版本的 `.ko` 错配加载。

---

### 第 13 课 `【核心必学】` 内核启动参数 `bootargs` 精解：`earlycon`、`rootwait` 与 `panic=`

`bootargs` 是 U-Boot 写进设备树 `/chosen/bootargs` 节点、内核上电第一秒读取的字符串。它虽然只有一两行，却掌控着调试可见性、根文件系统挂载与故障自愈策略。

下面是一份**兼具 Bring-up 调试与量产可靠性**的经典 `bootargs` 模板：
```text
console=ttyS0,115200n8 earlycon=uart8250,mmio32,0xff1a0000 root=PARTUUID=a1b2c3d4-04 rootfstype=squashfs ro rootwait panic=5 oops=panic loglevel=4
```

逐项拆解每个参数的工程含义：

| 参数 | 作用与坑点提示 |
| :--- | :--- |
| `console=ttyS0,115200n8` | 指定标准串口控制台与波特率。可写多个 `console=`，**最后一个**决定 `/dev/console` 归属。量产安全版本可改为 `console=null` 或限制登录，防止物理口泄露 shell。 |
| `earlycon=...` | **卡在 `Starting kernel ...` 时的关键调试手段**！在正式串口驱动与完整内存管理就绪前，直接通过极简轮询写寄存器输出早期崩溃堆栈。排查完量产可去掉以加速启动。 |
| `root=PARTUUID=...` | 指定根文件系统设备。**严禁在多存储设备上硬编码 `/dev/mmcblk0p2`**：插上一张 TF 卡或升级内核后设备探测顺序变化会导致编号漂移，用 `PARTUUID=` 或 `LABEL=` 才稳如泰山。 |
| `rootfstype=squashfs ro` | 明确根文件系统类型并强制**只读挂载**，消除挂载探测耗时并筑牢断电防损坏防线。 |
| `rootwait` | 如果 eMMC/USB/SD 控制器是异步枚举（比 VFS 挂载慢几十毫秒），不加 `rootwait` 会立刻 panic 报错找不到设备；加上后会礼貌等待设备就绪。 |
| `panic=5` | 一旦发生 Kernel Panic，等待 5 秒打印现场后**自动重启**，配合硬件看门狗与 A/B `bootcount`，实现无人值守站点自动脱困或回滚。默认值为 0（永远死锁等待人工断电）！ |
| `loglevel=4` | 控制串口日志输出等级（0=EMERG 到 7=DEBUG）。Bring-up 期间用 `loglevel=7` 或 `ignore_loglevel`；量产降为 `3` 或 `4`，因为**串口 115200 bps 打印 10 KB 日志就要花掉近 1 秒启动时间**。 |
| `initcall_debug` | 仅调试用：打印每个内核初始化函数的精确耗时（微秒），是第 21 课极速启动优化的必备探针。 |

**运行时验证方法**：进入 Linux 后随时执行 `cat /proc/cmdline` 查看内核真正生效的启动参数；用 `dmesg | head -n 5` 核对内核版本与命令行是否与预期完全一致。

---

## 阶段三：进阶——根文件系统、Flash 存储抗断电与 Buildroot / Yocto 工程化（第 14–20 课）

### 第 14 课 `【核心必学】` 极简根文件系统解剖：FHS、BusyBox 与三大虚拟文件系统
#### 核心内容

**一句话：极简根文件系统解剖：FHS、BusyBox 与三大虚拟文件系统。**

哪怕内核已经 100% 跑通，只要 `/` 目录里缺一个关键节点或共享库，系统就会立刻停摆。这一课我们亲手拆解一个“麻雀虽小五脏俱全”的根文件系统最小骨架。

**1. 遵循 FHS 的最小目录树**
```text
rootfs/
├── bin/ sbin/ usr/bin/ usr/sbin/   # 用户态命令（常用 BusyBox 多重软链接）
├── lib/ usr/lib/                   # libc.so、libm.so、ld-linux-aarch64.so.1 与 .ko 模块
├── dev/                            # 设备节点（运行时由 devtmpfs 挂载填充）
├── proc/                           # 进程与内核参数虚拟文件系统（procfs）
├── sys/                            # 设备驱动模型、GPIO/I2C/thermal 虚拟文件系统（sysfs）
├── tmp/ run/ var/                  # 临时与运行时可写目录（常挂载 tmpfs 驻留内存）
├── etc/                            # 配置文件（inittab、fstab、passwd、network、RAUC 配置）
└── data/                           # 挂载独立可写分区（存放持久配置、证书、数据库）
```

**2. 三大虚拟文件系统（必须在启动早期挂载）**
它们不占一字节 Flash，全部由内核在内存中实时合成：
- **`devtmpfs`（挂 `/dev`）**：内核驱动每注册一个设备，自动在 `/dev` 下生成对应节点（如 `mmcblk0`、`ttyS0`），再也无需老式静态 `mknod`。
- **`procfs`（挂 `/proc`）**：暴露 `/proc/cmdline`、`/proc/meminfo`、`/proc/interrupts`、`/proc/sys/*` 等内核状态与调优开关。
- **`sysfs`（挂 `/sys`）**：按总线/类暴露硬件拓扑、LED 亮度、背光、CPU 调频、传感器值与 uevent 热插拔事件。

- **3. BusyBox：“嵌入式瑞士军刀”**如果把 GNU `coreutils`、`findutils`、`grep`、`tar`、`vi`、`udhcpc` 逐个编进固件，光命令就要占掉 15–30 MB。
#### 核查与边界

- **BusyBox** 把 300 多个常用 UNIX 工具压缩进**单一可执行文件 `/bin/busybox`（通常仅 0.8–1.5 MB）**，再为每个工具建一个指向 `/bin/busybox` 的软链接，运行时通过检查 `argv[0]` 决定执行哪个子命令。

**4. 一份可运行的最小 `/etc/fstab` 与 `/etc/inittab`**
```text
# /etc/fstab —— 只读系统 + 内存临时区 + 持久数据区
proc            /proc       proc     defaults                  0  0
sysfs           /sys        sysfs    defaults                  0  0
devtmpfs        /dev        devtmpfs mode=0755,nosuid          0  0
tmpfs           /tmp        tmpfs    defaults,size=32M,nosuid  0  0
tmpfs           /run        tmpfs    defaults,size=16M,nosuid  0  0
LABEL=data      /data       ext4     defaults,noatime,sync     0  2
```
```text
# /etc/inittab —— BusyBox init 启动脚本示例
::sysinit:/bin/mount -a
::sysinit:/etc/init.d/rcS
ttyS0::respawn:/sbin/getty -L ttyS0 115200 vt100
::restart:/sbin/init
::ctrlaltdel:/sbin/reboot
::shutdown:/bin/umount -a -r
```

---
### 第 15 课 `【核心必学】` Init 系统横评：BusyBox init、SysVinit、systemd 与 s6

内核启动完毕拉起的第一个用户态进程（**PID 1**）身兼两职：拉起所有系统服务，并接管/回收所有孤儿僵尸进程。一旦 PID 1 崩溃，内核立刻 panic。选择哪种 Init 系统，本质是在 **启动速度、内存开销、可观测性与服务依赖治理能力** 之间做权衡。

| 维度 | BusyBox init | SysVinit | `systemd` | `s6` / `runit` |
| :--- | :--- | :--- | :--- | :--- |
| **二进制 + 内存开销** | 极小（KB 级） | 小（< 1 MB） | 大（10–30 MB+，含 udev/journald/networkd 等） | 极小（几百 KB，模块化） |
| **启动耗时** | 最快（< 100 ms 到脚本） | 较快（串行执行 S01→S99） | 并行依赖启动，裁剪后 0.5–2 s | 极快（并发监督） |
| **服务崩溃自动拉起** | 仅支持 `inittab` 级有限 respawn | 弱（需自写守护脚本或 monit） | **极强**（`Restart=on-failure`、限速、Watchdog） | **极强**（专业进程监管监督树） |
| **资源隔离（cgroup）** | 无 | 无 | **原生深度支持**（内存/CPU 上限、沙箱） | 可配合脚本手动配置 |
| **日志与依赖管理** | 手写 Shell + syslog | 顺序编号 `S20/S30` | **`journald` + Unit DAG 依赖** | 轻量 `s6-log` 管道轮转 |
| **典型适用** | 极简 SPI-NOR 路由器、采集器 | 遗留老项目、小团队稳妥方案 | eMMC ≥ 4 GB 的工业网关、车载/边缘计算、RAUC 生态 | 安全极简设备、追求小体积又需强守护 |

**写一个量产可用的 `systemd` 业务服务单元（含看门狗与权限加固）**
```ini
[Unit]
Description=Edge Gateway Telemetry Daemon
After=network-online.target data.mount
Wants=network-online.target

[Service]
Type=notify
User=gateway
Group=gateway
ExecStart=/usr/bin/gw-daemon --config /data/etc/gw.toml
Restart=always
RestartSec=3
WatchdogSec=15
MemoryMax=128M
ProtectSystem=strict
ReadWritePaths=/data/var /run/gw
PrivateTmp=true

[Install]
WantedBy=multi-user.target
```
- 看到了吗？ 如果团队存储充裕（eMMC ≥ 4 GB、RAM ≥ 256 MB），`systemd` 带来的 **`Type=notify` 健康就绪通知、进程级 `WatchdogSec`、cgroup 内存封顶、只读系统沙箱** 远比自己在 BusyBox 下用几百行脆皮 Shell 脚本凑出来的方案可靠得多。
- 反之，在 32 MB RAM / 16 MB Flash 环境下，果断选 BusyBox init 或 `s6`。

---
### 第 16 课 `【核心必学】` Flash 文件系统精要与只读 OverlayFS 抗断电架构
#### 核心内容

**一句话：Flash 文件系统精要与只读 OverlayFS 抗断电架构。**

嵌入式设备与服务器最大的物理差异之一就是：**服务器有 UPS，而客户随时会一把拔掉你的设备电源。** 不同的存储介质底层物理特性完全不同，选错文件系统会让设备在现场半年内批量无法启动。

**1. Raw Flash（SPI-NOR / Raw NAND）vs Managed Flash（eMMC / SD / NVMe）**
- **Raw Flash（无内置主控）**：Linux 直接面对擦除块（Erase Block，如 64 KB–256 KB）、**写前必须整块擦除**、擦写寿命有限（通常 1 万–10 万次），且 Raw NAND 存在出厂坏块和位翻转！因此**绝对不能把 ext4/FAT32 直接放 Raw Flash 上**，必须使用专门理解 Flash 特性、自带磨损均衡（Wear Leveling）的 MTD 文件系统：**UBIFS**（Raw NAND 首选，挂在 UBI 卷上）、**JFFS2**（小容量 NOR 可用，挂载慢）或 **SquashFS**（只读压缩，放静态固件）。
- **Managed Flash（eMMC / SD）**：芯片内部封装了主控 FTL（Flash Translation Layer），自动处理坏块映射、ECC 与磨损均衡，对 Linux 呈现为标准块设备 `/dev/mmcblk0`。常用文件系统为 **ext4**（通用可写日志型）、**SquashFS / EROFS**（高压缩/高速只读）。

**2. 黄金只读抗断电方案：SquashFS/EROFS + OverlayFS + `/data`**哪怕是带日志的 ext4，作为 `/` 根目录长期高频读写后遭遇频繁断电，依然可能损坏 superblock 或让业务配置变成 0 字节！工业级量产设备的铁律是 **“系统区只读，业务数据分家”**：

- **底层（`lowerdir`）**：`rootfs_a` / `rootfs_b` 使用 **SquashFS（高压缩省空间）或 EROFS（Android/现代 Linux 兴起的极速只读文件系统，按需解压随机读性能极佳）**，挂载为 `ro`。物理上根本写不进去，断电一万次也零损坏！
- **上层可写层（`upperdir`）**：仅用于存放少数必须修改的系统配置（如 `/etc`），指向独立可写分区 `/data/overlay/upper` 或纯内存 `tmpfs`（重启即还原出厂干净状态）。
#### 核查与边界

- **业务大文件与日志**：直接写向独立 `/data`（ext4 `noatime,commit=1` 或 UBIFS），并为 `/var/log` 配置体积上限或内存环缓冲，避免写爆 Flash 磨损寿命。

```bash
# initramfs 或挂载脚本中手动装配只读根 + OverlayFS 的核心原理
mount -t squashfs -o ro /dev/mmcblk0p4 /mnt/lower
mount -t ext4 -o noatime,errors=remount-ro /dev/mmcblk0p7 /mnt/data
mkdir -p /mnt/data/overlay/upper /mnt/data/overlay/work
mount -t overlay overlay \
  -o lowerdir=/mnt/lower,upperdir=/mnt/data/overlay/upper,workdir=/mnt/data/overlay/work \
  /mnt/newroot
exec switch_root /mnt/newroot /sbin/init
```
**注意事项**：`upperdir` 与 `workdir` 必须在**同一个挂载点且同一个文件系统**内；此外**切忌在 A/B OTA 升级后盲目保留全量 `/etc` overlay**——否则新固件修改的 `/etc/systemd` 服务或 `/etc/passwd` 会被旧 `upperdir` 里的同名老文件“阴影遮蔽”，引发极难排查的诡异故障！最佳实践是只对 `/etc/NetworkManager`、`/etc/machine-id` 等少数可写子目录做 bind-mount，或直接让整个 `/etc` 保持只读、动态配置统一读写 `/data/etc/`。

---
### 第 17 课 `【核心必学】` Buildroot 深度实战：`defconfig`、`BR2_EXTERNAL` 与自定义软件包
#### 核心内容

**一句话：defconfig、BR2_EXTERNAL 与自定义软件包。**

如果你需要快速为一颗 ARM 或 RISC-V 芯片构建一套体积 10–150 MB、启动飞快、结构透明的定制嵌入式 Linux，**Buildroot** 是最锋利的武器。它的本质是一套优雅的 **Makefile + Kconfig** 引擎。

- **1. 为什么绝对不要直接修改 Buildroot 源码目录？**初学者最爱直接往 `buildroot/configs/`、`buildroot/package/` 里塞自己的代码，结果半年后想升级 Buildroot LTS 修复内核/OpenSSL 漏洞时，发现冲突根本解不开。
- **专业做法是 100% 使用 `BR2_EXTERNAL` 外挂树**：
```text
my-product-br/                 # 你自己的独立 Git 仓库
├── external.desc              # 声明名称: name: MY_GATEWAY
├── external.mk # include $(sort $(wildcard $(BR2_EXTERNAL_MY_GATEWA
  Y_PATH)/package/*/*.mk))
├── Config.in # source "$BR2_EXTERNAL_MY_GATEWAY_PATH/package/gw-app
  /Config.in"
├── configs/
│ └── gw_qemu_defconfig # 产品最小配置（引用 Buildroot 内置组件与自
  定义包）
├── board/gw/
│   ├── post-build.sh          # 打包镜像前修改 /etc、写入版本号
│   ├── post-image.sh          # 调用 genimage 拼装完整 SD/eMMC 镜像
│   ├── genimage.cfg           # 声明 GPT/MBR 分区表布局
│   └── rootfs-overlay/        # 直接覆盖进根文件系统的配置与脚本
└── package/gw-app/
    ├── Config.in
    └── gw-app.mk
```

**2. 写一个真实的自定义业务包（`package/gw-app/gw-app.mk`）**
```makefile
GW_APP_VERSION = 1.2.0
GW_APP_SITE = $(BR2_EXTERNAL_MY_GATEWAY_PATH)/../src/gw-app
GW_APP_SITE_METHOD = local
GW_APP_LICENSE = Proprietary
GW_APP_LICENSE_FILES = LICENSE
GW_APP_DEPENDENCIES = openssl libcurl

define GW_APP_INSTALL_TARGET_CMDS
	$(INSTALL) -D -m 0755 $(@D)/build/gw-app $(TARGET_DIR)/usr/bin/gw-app
	$(INSTALL) -D -m 0644 $(@D)/gw-app.service $(TARGET_DIR)/usr/lib/systemd/system/gw-app.service
endef

$(eval $(cmake-package))
```
只需这十几行，Buildroot 就会自动传递交叉编译器、正确的 `sysroot`、等待 `openssl` 与 `libcurl` 编好、调用 CMake 交叉编译，并把产物安装进目标根文件系统。

**3. 常用高速迭代命令**
```bash
# 首次构建（绑定外部树 + 独立输出目录 O=）
make -C buildroot BR2_EXTERNAL=$(pwd)/my-product-br O=$(pwd)/out gw_qemu_defconfig
make -C out -j$(nproc)

# 仅重新编译自己的业务包并快速重新生成镜像（秒级！）
make -C out gw-app-rebuild
make -C out
```
- **Buildroot 的天然局限（必须知道）**：Buildroot 不追踪精细的构建依赖失效——当你改了 `toolchain` 或某底层共享库选项时，通常必须 `make clean && make` 全量重编；它也不擅长给一个镜像同时生成 5 个不同硬件变体的软件包仓库。
- 当你跨过这个阈值，就该请出下一课的重装武器：**Yocto Project**。

---
### 第 18 课 `【核心必学】` Yocto Project / OpenEmbedded 核心：Poky、BitBake、Layers 与 Recipe
#### 核心内容

**一句话：Poky、BitBake、Layers 与 Recipe。**

**Yocto Project** 不是一个“Linux 发行版”，而是**“制造专属 Linux 发行版的自动化工厂”**。工业网关、车载娱乐/智驾平台、医疗仪器、通信基站以及几乎所有头部 SoC 厂商（NXP、TI、ST、Renesas、AMD/Xilinx）的官方 BSP，都以 Yocto 为一等公民。

> 🖼️ **配图占位（P-486）**：`assets/illustrations/embedded-linux-yocto-uboot-bringup-course/02-buildroot-yocto-layers-recipe.webp`（16:9）—— 嵌入式系统构建工具多层配方叠加、交叉编译工具链与镜像裁剪产出图。

**1. 四个核心概念**
- **Poky**：Yocto 官方参考发行版仓库，打包了构建引擎 **BitBake**、核心元层 **`meta`（OE-Core）** 和 **`meta-poky`**。
- **Layer（层，目录常以 `meta-` 开头）**：模块化叠加的“透明胶片”。常见分层职责：**`meta-openembedded`**（提供海量开源软件配方）、**`meta-freescale` / `meta-st-stm32mp` / `meta-ti`**（SoC 厂商硬件 BSP 层）、**`meta-rauc`**（OTA 功能层）、**`meta-myproduct`**（你自己的产品业务层，永远独立维护）。
- **Recipe（配方，`.bb` 文件）**：描述“如何获取某个软件包源码、打补丁、配置、编译、打包并安装”的菜谱。**`.bbappend`** 则是Yocto 最强大的非侵入式定制机制——无需修改原厂 `.bb` 文件，只需在自己的层建同名 `.bbappend` 即可追加补丁或修改编译开关。
#### 核查与边界

- **`MACHINE` 与 `DISTRO`**：**`MACHINE`** 定义“跑在什么硬件上”（CPU 架构、U-Boot、内核、DTB、串口）；**`DISTRO`** 定义“软件发行版长什么样”（用 `systemd` 还是 SysVinit、是否启用 IPv6/Wayland/SELinux、C 库选 glibc 还是 musl）。两者彻底解耦，实现“同一套 DISTRO 一键编译 5 款不同硬件 `MACHINE`”。

**2. 一份简洁的配方 `.bb` 与 `.bbappend` 示例**
```bitbake
# meta-myproduct/recipes-apps/gw-agent/gw-agent_1.2.bb
SUMMARY = "Edge Gateway Telemetry Agent"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=0123456789abcdef0123456789abcdef"

SRC_URI = "git://git.example.com/gw-agent.git;protocol=https;branch=main"
SRCREV = "a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6a1b2"
DEPENDS = "openssl curl"

S = "${WORKDIR}/git"
inherit cmake systemd

SYSTEMD_SERVICE:${PN} = "gw-agent.service"
```
```bitbake
# meta-myproduct/recipes-core/busybox/busybox_%.bbappend
# % 为通配符，自动匹配上游小版本更新，追加自定义配置片段
FILESEXTRAPATHS:prepend := "${THISDIR}/files:"
SRC_URI += "file://enable-watchdog.cfg"
```
注意：Yocto 4.0（Kirkstone）及 5.0（Scarthgap LTS）之后，**变量覆写语法已从旧式下划线 `_append` 全面切换为冒号 `:append` / `:prepend` / `:remove`**，抄网上老博客代码时务必留意这一语法差异。

---
### 第 19 课 `【进阶精通】` Yocto 进阶：sstate-cache、SDK/eSDK、devtool 与 SPDX SBOM 合规

新手用 Yocto 最崩溃的体验是“编一次 3 小时、改一行又要重来”。掌握下面四大进阶武器，才能显著提升 Yocto 构建与迭代效率。

- **1. `DL_DIR` 与 `sstate-cache`（Shared State Cache）**BitBake 把每个任务（`do_fetch`、`do_compile`、`do_install`、`do_package`）的输入变量、补丁与依赖树算成一个哈希签名。 只要签名未变，就直接从 **`SSTATE_DIR`** 秒级解压复用预编译产物！ 团队最佳实践：
- 在内网搭建只读 HTTP 镜像供所有工程师共享 CI 编好的 `sstate-cache` 与 `DL_DIR`（源码下载缓存）；
- 开启 **Hash Equivalence Server（`BB_HASHSERVE`）**，即使上游某包的注释或无关变量变了、输出二进制哈希未变，下游几百个包也无需重编。
- 排查缓存失效用：`bitbake-diffsigs -t my-image do_rootfs`。

**2. 应用工程师与 BSP 工程师解耦：SDK / eSDK**
业务 C++/Qt/Rust 开发人员根本不需要在自己笔记本上装 300 GB 的 Yocto！BSP 团队定期产出：
- **标准 SDK**（`bitbake -c populate_sdk my-image`）：生成一个 `.sh` 自解压安装包，内含精准匹配的交叉编译器与完整 `sysroot`，开发人员 2 分钟即可完成环境安装。
- **eSDK（Extensible SDK）**（`bitbake -c populate_sdk_ext my-image`）：额外内置 `devtool`，让开发人员直接调用配方增量调试并无缝合回主线。

**3. 使用 `devtool` 高速修改内核与业务包**
```bash
# 拉取源码到 workspace/sources/linux-yocto 直接改代码与 DTS
devtool modify virtual/kernel
# 改完编译并部署到板端测试
devtool build virtual/kernel
devtool deploy-target gw-agent root@192.168.50.88
# 满意后自动生成规范的 Git 补丁和 .bbappend 合入 meta-myproduct 层！
devtool finish gw-agent meta-myproduct
```

**4. 一键产出 EU CRA / 审计合规所需的 SPDX SBOM 与 CVE 报告**
在 `conf/local.conf`（或 `distro.conf`）中只需加入两行，即可在每次量产构建时自动生成机器可读的软件物料清单（SPDX JSON）与已知漏洞扫描报告：
```bitbake
INHERIT += "create-spdx"
INHERIT += "cve-check"
# 可选：屏蔽不含 GPLv3 的开源包（严格商业产品合规常见配置）
INCOMPATIBLE_LICENSE = "GPL-3.0-only GPL-3.0-or-later"
```
产物会自动出现在 `tmp/deploy/spdx/` 和 `tmp/deploy/cve/` 下，直接对接企业的漏洞监控平台和客户合规审计。

---

### 第 20 课 `【核心必学】` Buildroot vs Yocto vs Debian/Ubuntu Core 终极决策矩阵

没有“最好的构建工具”，只有“最匹配当前团队阶段、硬件约束和合规寿命的工具”。在架构评审会上，直接用下表拍板，避免无意义的信仰争论：

| 评估维度 | Buildroot | Yocto Project / OpenEmbedded | Debian / Ubuntu Core |
| :--- | :--- | :--- | :--- |
| **核心隐喻** | 一体化高速固件编译脚本 | 模块化 Linux 发行版工厂 | 现成通用二进制发行版裁剪 |
| **典型镜像大小** | 4 MB – 120 MB | 15 MB – 600 MB | 300 MB – 2 GB+ |
| **学习成本** | 低（1–3 天上手） | 高（2–6 周掌握套路） | 最低（熟悉 Linux 运维即可） |
| **构建资源需求** | 低（8–16 GB RAM、40 GB 盘） | 高（32–64 GB RAM、250–500 GB NVMe） | 极低（主要做根文件系统装配） |
| **多型号 SKU 复用** | 偏弱（多套 defconfig 维护） | **极强**（Layer/MACHINE/DISTRO） | 中（依赖定制 apt 仓） |
| **动态在线装包** | 无（设计哲学就是整包刷写） | 可选（opkg/rpm/deb，但 A/B 主流关闭） | **极强**（海量 `apt` 生态） |
| **SPDX SBOM / CVE** | 基础（`make legal-info` / `pkg-stats`） | **业界标杆**（原生 `create-spdx` / `cve-check`） | 依靠发行版安全公告（APT/USN） |
| **适合场景** | 1–3 人小团队、SPI-NOR 小系统、快速量产定型设备 | 工业/医疗/车载/长期维护 5–10 年、多硬件 SKU 产品线 | 原型验证、ROS 机器人、边缘 AI 重 Python/CUDA 应用 |

- **务实的分阶段演进路线**：初创硬件团队第一代样机用 **Debian** 迅速打通业务演示和客户拿单；产品进入量产定型（硬件固定、需抗断电、体积可控）时，如果团队小且产品单一，果断用 **Buildroot** 半年收口；如果融资后扩充到 3 条以上产品线、需面对欧美客户 EU CRA/SBOM 审计与 5 年以上安全补丁维护，平稳迁移至 **Yocto LTS（如 Scarthgap 5.0）**——并且可以用第 1 课互动实验室的加权评分器随时复核。

---
## 阶段四：深入——极速启动、实时调优、看门狗、A/B OTA 与安全启动（第 21–26 课）

### 第 21 课 `【进阶精通】` 极速启动工程：从 15 秒压到 2 秒以内的全链路优化

车载倒车影像、工业扫码枪、智能门锁、继电器终端都对上电可用时间有严格要求。想把启动时间从 15 秒砍到 2 秒以内，切忌凭感觉瞎删服务——**第一步永远是打点测量，找出真正吃掉时间的大头**。

**1. 三段式精准计时法**
- **BootROM/SPL/U-Boot 段**：借助串口日志时间戳（如 `picocom -b 115200 --imap lfcrlf` 或主机脚本 `grabserial -d /dev/ttyUSB0 -b 115200 -t`），测出从上电到 `Starting kernel ...` 的毫秒数。
- **Kernel 段**：`bootargs` 追加 `initcall_debug printk.time=1`，用内核自带脚本 `/scripts/bootgraph.pl` 解析 `dmesg`，一眼揪出哪个驱动 `probe` 睡了 1.5 秒（常见罪魁：PHY 协商等待、未接硬件的 I2C 超时重试、USB 枚举阻塞）。
- **用户态段**：如果用 `systemd`，执行 `systemd-analyze`、`systemd-analyze blame` 与 `systemd-analyze critical-chain` 获取精确到毫秒的关键路径图。

**2. 各阶段最具性价比的“瘦身手术”**

| 阶段 | 高收益优化动作 | 典型收益 |
| :--- | :--- | :--- |
| **U-Boot** | 设 `bootdelay=0`（量产改用按键/串口特殊组合中断）；关掉不需要的 USB/PCIe/屏幕自检；用 LZ4 替代 Gzip 解压内核；缩短 `bootcmd` 冗长检测 | 省 **1.5–4 s** |
| **Kernel** | 去掉冗余驱动与文件系统；将 `loglevel=3` 或 `quiet` 打开（115200 波特率输出极慢）；把异步探测的外设改到模块懒加载或异步 `probe`；选用更快的解压算法（LZ4/LZO 往往比 XZ/Bzip2 解压快数倍） | 省 **1.5–4 s** |
| **RootFS / Init** | 用 **EROFS / 未压缩或 LZ4 SquashFS** 替代 Gzip/XZ 极慢解压；核心业务服务提前拉起（无需死等 `network-online.target` 才显示界面或采传感器）；去掉无用的 Shell 启动脚本、uDev 全量触发与多余 `sleep` | 省 **2–6 s** |
| **网络** | 静态 IP 或快速 DHCP 客户端（如 `systemd-networkd` / `udhcpc` 并调小初始超时），切勿阻塞业务主进程初始化 | 省 **1–3 s** |

- **进阶黑科技——Falcon Mode（U-Boot 猎鹰模式）**：如果连 U-Boot Proper 的 500 ms 都不想等，可以让 **SPL 直接从 Flash 加载并引导 Linux Kernel（跳过完整的 U-Boot）**！
- 代价是调试交互能力降低（通常保留一个按键触发才进完整 U-Boot），但能把上电到内核入口压进 100–300 ms。

---

### 第 22 课 `【进阶精通】` 内存、Flash 寿命与实时性调优：PREEMPT_RT、cgroup 与 zram

嵌入式系统往往在“没有风扇、没有 Swap 分区、Flash 擦写次数有限、RAM 刚好卡死”的严苛条件下 7×24 小时连续运行几年。这一课聚焦三个线上最常见的隐形杀手。

- **1. 实时性调优：`PREEMPT_RT` 与核心隔离**主线 Linux 6.12 起已将 `PREEMPT_RT` 实时补丁核心部分正式合入主线！ 开启 `CONFIG_PREEMPT_RT=y` 后，内核中的绝大多数自旋锁会变成可抢占的实时互斥锁，中断处理线程化（Threaded IRQ）。
- 结合以下用户态配置，可将 ARM Cortex-A 上的最坏调度延迟压至数十微秒级：
- 在 `bootargs` 中加入 `isolcpus=3 nohz_full=3 rcu_nocbs=3`，把第 3 号 CPU 核心专门腾给高优先级控制任务。
- 控制线程使用 `SCHED_FIFO` 实时调度策略，并在启动时调用 `mlockall(MCL_CURRENT | MCL_FUTURE)` 锁住内存页，**杜绝运行时缺页中断（Page Fault）引发毫秒级抖动**。

- **2. 无 Swap 环境的内存防护：`zram` 与 `cgroup v2`**嵌入式设备**严禁在 eMMC/SD/Flash 上开传统 Swap 分区**——那会在几周内写爆 Flash 擦除寿命！ 如果偶发峰值内存吃紧，更推荐启用内存压缩块设备 **`zram`**（用一点 CPU 把冷内存页按 2:1–3:1 压缩留在 RAM 里）：
```bash
modprobe zram num_devices=1
echo lz4 > /sys/block/zram0/comp_algorithm
echo 128M > /sys/block/zram0/disksize
mkswap /dev/zram0
swapon -p 100 /dev/zram0
```
同时在 `systemd` 中为每个非核心业务（如 OTA 代理、Web UI、遥测上报）设置 `MemoryMax=` 与 `OOMScoreAdjust=+500`，确保即使某个外围进程发生内存泄漏，OOM Killer 也只会精准杀掉并重启它，绝不会误杀核心控制守护进程。

**3. Flash 写入放大治理（保护 eMMC/NAND 寿命）**
- 所有只读文件系统加上 `noatime`，可写分区使用 `noatime,nodiratime`（避免每次读文件都回写一次访问时间戳）。
- 将 `/var/log` 设为内存 `tmpfs` 或 `systemd-journald` 的 **`Storage=volatile`** + `RuntimeMaxUse=16M`，仅在发生严重告警或定期汇总时异步落盘到 `/data`。
- 定期监控 eMMC 健康寿命寄存器（`EXT_CSD` 的 `Device life time estimation`）：
```bash
mmc extcsd read /dev/mmcblk0 | grep -E "LIFE_TIME|PRE_EOL"
# 0x01 表示已消耗 0–10% 寿命；接近 0x09–0x0B 时应上报告警提醒运维换板！
```

---
### 第 23 课 `【进阶精通】` 远程调试与可观测性：gdbserver、strace、perf 与日志限额

在开发机上可以随时插 JTAG、看串口，但真正上线后，设备挂在工厂车间、风机塔筒或客户屋顶。搭建一套**轻量、低侵入、带资源边界**的调试与可观测工具链，决定你解决现场疑难杂症需要 10 分钟还是 3 天。

**1. 远程源码级调试：`gdbserver`**
开发机上跑交叉 `gdb-multiarch`，板端只放几百 KB 的 `gdbserver`（无需把数 GB 调试符号放进固件）：
```bash
# 目标板端
gdbserver :2345 /usr/bin/gw-daemon --debug

# 开发机 Host 端（加载带完整符号的未 strip 二进制！）
gdb-multiarch ./build-debug/gw-daemon \
  -ex "set sysroot /opt/sdk/sysroot" \
  -ex "target remote 192.168.50.88:2345"
```
**黄金习惯**：CI 每次打包量产固件时，**务必同步归档一份带调试符号的 `vmlinux` 和业务二进制（unstripped）**，并按版本 tag 索引！否则客户发回一份 Core Dump，没有符号表就像看天书。

**2. 现场三板斧：`strace`、`perf` 与 `/proc`**
```bash
# 查进程卡在哪个系统调用、缺哪个配置文件或权限被拒
strace -f -e trace=openat,connect,ioctl -p $(pidof gw-daemon)

# 定位 CPU 飙高热点函数（比猜代码准 100 倍）
perf record -F 99 -g -p $(pidof gw-daemon) -- sleep 15
perf report --stdio

# 零依赖快速查内存泄漏趋势与文件描述符泄漏
cat /proc/$(pidof gw-daemon)/status | grep -E "VmRSS|Threads"
ls /proc/$(pidof gw-daemon)/fd | wc -l
```

**3. 生产级日志限额配置（`/etc/systemd/journald.conf.d/10-embed.conf`）**
```ini
[Journal]
Storage=volatile
RuntimeMaxUse=16M
RuntimeMaxFileSize=4M
MaxLevelStore=info
Compress=yes
ForwardToSyslog=no
```
把严重错误通过轻量 TLS MQTT/HTTPS 代理定期批量脱敏上报到车队/设备管理后台，同时务必遵守“**只上报诊断指标与堆栈，不上报客户隐私与密钥凭证**”的安全底线。

---

### 第 24 课 `【进阶精通】` 硬件看门狗、ramoops/pstore 与无人值守自愈

在没有人工插拔电源的野外站点，一台因为偶发死锁、驱动挂死或总线干扰而永远沉默的设备，等同于彻底报废。**硬件看门狗（Hardware Watchdog）+ 崩溃黑匣子（pstore/ramoops）** 是保障“死机能自己重启，重启后还能查出为什么死”的黄金搭档。

**1. 正确的“喂狗”哲学：禁止在独立线程中无条件定时喂狗。**
新手最常犯的蠢错误是写一个单独的 `while(1) { write(wdt_fd, "1", 1); sleep(5); }` 线程——结果业务主线程早已死锁、网口彻底卡死，那个喂狗线程却还在欢快地喂狗，导致看门狗形同虚设。

**专业喂狗三层闭环**：
- **内核层（硬件直连）**：确保硬件 Watchdog 驱动已在 U-Boot 或内核早期启用（如 `systemd` 配置 `RuntimeWatchdogSec=30s`、`ShutdownWatchdogSec=2min`）。推荐选支持 **Nowayout（`CONFIG_WATCHDOG_NOWAYOUT=y`）** 的配置：一旦打开，即便进程崩了、设备节点关了，看门狗也不会停，超时必硬复位主板。
- **业务健康探测层**：由主控制循环完成一轮真实业务事务（如采集完成、队列未堵、心跳线程有进展）后再调用 `sd_notify(0, "WATCHDOG=1")`，改为基于业务健康状态的喂狗机制。
- **升级回滚联动层**：如果设备因新固件异常连续触发看门狗复位，必须与下一课的 **U-Boot `bootcount` + `bootlimit`** 联动，自动切回上一健康槽位。

- **2. 崩溃黑匣子：`ramoops` / `pstore`（死后留遗言）**设备发生 Kernel Panic 后自动硬复位，常规内存里的 `dmesg` 全没了，怎么办？ 答案是利用 **DRAM 在热复位（Warm Reset）期间内容不会立刻消失的物理特性**！ 在设备树中划出一段 1–2 MB 的保留内存给 `ramoops`：
```dts
reserved-memory {
    #address-cells = <2>;
    #size-cells = <2>;
    ranges;

    ramoops@41000000 {
        compatible = "ramoops";
        reg = <0x0 0x41000000 0x0 0x00100000>; /* 1 MB 保留区 */
        record-size = <0x00010000>;
        console-size = <0x00040000>;
        pmsg-size = <0x00010000>;
    };
};
```
系统下次重启后，内核自动把刚才崩溃时的 Oops/Panic 调用栈挂载到 `/sys/fs/pstore/dmesg-ramoops-0`！在你的开机上报脚本里顺手把它读出、上传后台并删除，现场幽灵重启从此无所遁形。

---

### 第 25 课 `【进阶精通】` A/B 原子 OTA 升级：RAUC / SWUpdate 与 U-Boot bootcount 自动回滚
#### 核心内容

**一句话：A/B 原子 OTA 升级。**

原地覆写（In-place Update）自己正在运行的操作系统文件，是嵌入式领域导致升级失败不可用的主要原因——只要升级途中哪怕断一次电、断一次网、或者新固件少了个动态库，设备立刻瘫痪且只能派人去现场刷机。

**A/B 双槽位原子升级（Atomic Dual-Slot OTA）** 的思想简单却无敌：**当前正在运行 A 槽时，升级包静默写向闲置的 B 槽；写完校验完整哈希与签名后，只修改一条引导标志并重启；如果新槽位 B 无法通过健康自检，U-Boot 看门狗自动回滚至完好无损的 A 槽！**

> 🖼️ **配图占位（P-487）**：`assets/illustrations/embedded-linux-yocto-uboot-bringup-course/03-readonly-overlayfs-ab-ota.webp`（16:9）—— 只读根文件系统叠加可写配置层与双分区原子升级看门狗回滚防砖图。

**1. 主流开源框架横评**
- **RAUC**：设计清晰简洁，基于 CMS/X.509 签名 `.raucb` 升级包，与 Yocto（`meta-rauc`）/ Buildroot、`systemd`、U-Boot/GRUB 集成度极高，支持 **casync / HTTP 流式差分更新（adaptive streaming）**，是现代工业与物联网首选。
- **SWUpdate**：高度模块化（支持 Lua 钩子、WebUI 上传、Hawkbit 车队管理、实时加密流式写盘），在存量项目与深度定制场景应用广泛。
#### 核查与边界

- **OSTree / Aktualizr**：类似“给整个根文件系统做 Git”，文件级硬链接去重省空间，适合大体积发行版或容器宿主机（如 TorizonOS）。

**2. 一份真实的 RAUC 系统配置（`/etc/rauc/system.conf`）**
```ini
[system]
compatible=acme-gw-v1
bootloader=uboot

[keyring]
path=/etc/rauc/prod-ca.cert.pem

[slot.rootfs.0]
device=/dev/mmcblk0p4
type=raw
bootname=A

[slot.rootfs.1]
device=/dev/mmcblk0p5
type=raw
bootname=B
```

**3. U-Boot 槽位选择与自动回滚核心脚本（`boot.cmd`）**
U-Boot 利用 `BOOT_ORDER`（如 `"A B"` 或 `"B A"`）与每槽倒计数 `BOOT_A_LEFT`、`BOOT_B_LEFT`（默认 `3`）：
```text
test -n "${BOOT_ORDER}" || setenv BOOT_ORDER "A B"
test -n "${BOOT_A_LEFT}" || setenv BOOT_A_LEFT 3
test -n "${BOOT_B_LEFT}" || setenv BOOT_B_LEFT 3

setenv bootargs
for BOOT_SLOT in "${BOOT_ORDER}"; do
  if test "x${bootargs}" != "x"; then
    # 已选中目标槽位
  elif test "x${BOOT_SLOT}" = "xA"; then
    if test ${BOOT_A_LEFT} -gt 0; then
      setexpr BOOT_A_LEFT ${BOOT_A_LEFT} - 1
      setenv load_part "mmc 0:2"
      setenv bootargs "console=ttyS0,115200 root=/dev/mmcblk0p4 ro rootwait rauc.slot=A panic=5"
    fi
  elif test "x${BOOT_SLOT}" = "xB"; then
    if test ${BOOT_B_LEFT} -gt 0; then
      setexpr BOOT_B_LEFT ${BOOT_B_LEFT} - 1
      setenv load_part "mmc 0:3"
      setenv bootargs "console=ttyS0,115200 root=/dev/mmcblk0p5 ro rootwait rauc.slot=B panic=5"
    fi
  fi
done

if test -n "${bootargs}"; then
  saveenv
  load ${load_part} ${loadaddr} fitImage && bootm ${loadaddr}
else
  echo "No valid slot found! Resetting counters..."
  setenv BOOT_A_LEFT 3; setenv BOOT_B_LEFT 3; saveenv
  reset
fi
```
- **点睛之笔**：新槽位 B 成功启动后，**绝不能一进 `/sbin/init` 就立刻执行 `rauc status mark-good`！** 一定要等核心业务、网络连通性（如本地数据库可打开、主守护进程心跳正常）验证通过后，再由健康检查脚本执行 `rauc status mark-good` 将 `BOOT_B_LEFT` 重置为 `3`。
- 否则“内核起来了但业务死循环崩溃”的毒包也会被误判为好版本！

---
### 第 26 课 `【进阶精通】` 嵌入式 Linux 安全启动与量产加固：Verified Boot、dm-verity 与 TEE
#### 核心内容

**一句话：Verified Boot、dm-verity 与 TEE。**

随着 **EU CRA（欧盟网络弹性法案）** 与 **IEC 62443** 成为工业、能源、医疗和消费电子出海的硬门槛，出厂“默认 `root/root` + 关防火墙 + 明文固件”的时代已经终结。量产安全是一条**从硅片熔丝一直延伸到用户态应用的信任链（Chain of Trust）**：

```text
[SoC eFuse 公钥哈希]
   ──验签──> BootROM ──验签──> TPL/SPL (TF-A) ──验签──> U-Boot (FIT 验签公钥)
      ──验签──> FIT (Kernel + DTB + initramfs)
         ──dm-verity 逐块哈希校验──> 只读 SquashFS / EROFS RootFS
            ──最小权限 + 防火墙 + TLS 1.3──> 业务守护进程
```

**1. 信任链四道防线**
- **硬件信任根（RoT）**：将签核 SPL/BL2 的公钥 SHA-256 哈希烧录入 SoC 一次性可编程熔丝（**eFuse / OTP**，如 NXP HAB/AHAB、ST SSP、Rockchip Secure Boot）。注意：烧熔丝不可逆，**量产测试板先验证全流程再动熔丝！**
- **内核与设备树校验**：采用第 10 课的 **签名 FIT 镜像**，并让 U-Boot 编译开启 `CONFIG_FIT_SIGNATURE=y`、禁用任意未授权串口命令行中断（或加密码保护/生产环境设 `bootdelay=-2`）。
- **根文件系统运行时完整性（`dm-verity`）**：签名 FIT 只能保住启动那一刻，万一有人拆下 eMMC 用读卡器改了 `/usr/bin/gw-daemon` 怎么办？**`dm-verity`** 在块设备层维护一棵 **Merkle Hash Tree**，其根哈希（Root Hash）封存在**已签名的 FIT / initramfs** 中。内核每次从 SquashFS 读取 4 KB 块时自动做 SHA-256 校验，发现 1 字节被篡改立刻报 I/O Error 拒绝执行。
#### 核查与边界

- **TPM 2.0 / TEE（OP-TEE）**：私钥、设备唯一证书与磁盘加密密钥（LUKS/fscrypt）绝不能明文放在 `/data` 里！用外置 **TPM 2.0** 芯片或片内 **ARM TrustZone + OP-TEE** 做密钥封印与签名运算，确保即便攻击者偷走整颗 eMMC 镜像也无法克隆设备身份。

**2. 出厂前必查的 6 条系统加固基线**
1. 禁用 SSH 密码登录与 root 远程登录，仅开放密钥登录或按需关闭 SSH（量产无运维需求时直接不打包 `openssh-server`）。
2. 默认开启 `nftables` / `iptables` 入站最小放行规则（默认 DROP，仅开业务必要端口）。
3. 删除测试账号、默认弱口令与所有调试工具（`gdbserver`、`tcpdump`、`nc`、`strace` 从生产镜像剥离）。
4. 生产设备锁定物理 JTAG / 串口控制台登录或限制 U-Boot Shell。
5. 启用内核加固选项（如 `CONFIG_STRICT_KERNEL_RWX`、`CONFIG_STACKPROTECTOR_STRONG`、`CONFIG_SECURITY_YAMA`）与 `ASLR`/`PIE`。
6. 在 CI 中保留每版固件的 **SPDX SBOM + CVE 报告**，确保客户报出任意 OpenSSL/BusyBox 漏洞时 2 小时内就能判断产品是否受影响。

---
## 阶段五：精通——新板卡 Bring-up、CI/CD、量产烧录、故障复盘与面试通关（第 27–32 课）

### 第 27 课 `【进阶精通】` 新定制板卡 Bring-up 10 步标准作业清单

第一次拿到热乎乎的定制 PCB 首版（Rev A）工程样板，兴奋之余最容易犯的大忌就是“直接灌入整包镜像然后祈祷它启动”。Bring-up 应严格执行分层验证，而是严格按照下面 **10 步分层递增法**，每点亮一步打一个勾：

1. **目检与对地阻值复测（未上电）**：用万用表二极管/电阻档量测 `VCC_IN`、`5V`、`3V3`、`1V8`、`VDD_CORE`、`VDD_DDR` 对地是否短路，检查极性元件、芯片 1 脚丝印方向与焊接连锡。
2. **限流首次上电与电源轨核验**：可调稳压电源设 **限流保护（如 5 V / 500 mA）** 上电，逐轨测量各电压偏差是否在 ±3%–±5% 内，核对 `RESET` 复位信号是否正常释放、主晶振（24/25/26 MHz）是否起振。
3. **调试串口回环与电平确认**：先量板端 UART TX 对地电平确认是 **1.8 V 还是 3.3 V**，匹配对应电平的 USB-TTL 模块并断开供电脚（只接 **TX、RX、GND** 三线）。
4. **验证 BootROM 通信与下载通道**：确认 SoC 处于 USB DFU / MaskROM / SD 卡启动拨码位置，能被原厂烧录工具识别或读出 BootROM 串口提示。
5. **点亮 TPL/SPL 与 DDR 初始化**：烧录最小 SPL，看到串口打印版本与 `DRAM: 512 MiB`（或预期容量），跑通 `mtest` 确认内存稳定无位翻转。
6. **点亮完整 U-Boot 与基础存储**：确认 `mmc info`、`sf probe`、`part list` 能识别板载 eMMC/SPI-NOR，测试冗余 Env 的 `saveenv` 断电重启保留。
7. **点亮网口 PHY 与 TFTP**：验证 MDIO 总线读到 PHY ID、`link up`，配置静态 IP 后成功 `ping` 通开发机并用 `tftp` 拉取测试文件。
8. **点亮最小 Linux 内核 + DTB**：加载裁剪后的内核与首版底板 `.dts`，借助 `earlycon` 确认顺利打印到挂载 rootfs 前的所有驱动日志且无异常 Panic/Oops。
9. **挂载 RootFS（先 NFS/Initramfs 后本地 Flash）**：优先用 NFS 挂载验证用户态，再切到只读 SquashFS/eMMC，逐个测试 GPIO、I2C（`i2cdetect`）、SPI、USB、RTC、ADC（模拟电压转数字读数）、硬件看门狗与网口吞吐。
10. **输出《Rev A 硬件问题汇总单（Bring-up Report）》**：将所有飞线、电阻跳线、器件错贴、上拉缺失、DDR 时序异常和外设功耗实测记录完整反馈给硬件工程师，闭环进 Rev B 改版。

**职业经验**：**硬件工程师和 BSP 工程师不是敌人**，一起拿着示波器和万用表查信号时，用波形和寄存器快照说话，永远比互相甩锅效率高十倍。

---

### 第 28 课 `【进阶精通】` 自动化 CI 固件构建流水线：Docker 可复现构建、QEMU 冒烟与签名归档
#### 核心内容

**一句话：“我电脑上编出来的镜像能启动，你编的怎么就报错。**

- ”——这句经典噩梦在嵌入式团队比纯软件团队更致命，因为宿主机 GCC、Python、OpenSSL、libelf 版本哪怕差一个小版本就可能让构建崩溃。 量产团队的铁律是：**一切出货固件必须由隔离容器里的 CI 服务器自动编译，严禁从工程师个人笔记本拷文件发版。**

**1. 最小可复现构建容器设计**
- 基于固定版本的 **Ubuntu 22.04 LTS**（或 24.04 LTS）构建 `Dockerfile`，锁死构建依赖与 `LC_ALL=C.UTF-8` 时区语言环境。
- 在 CI 宿主机挂载持久化卷给 **`DL_DIR`（源码包缓存）** 与 **`SSTATE_DIR`（Yocto 缓存）**，避免每次跑流水线都重新从外网下载几十 GB 源码。

**2. 典型 GitLab CI / GitHub Actions 流水线阶段**
```yaml
stages: [lint, build, smoke_test, sign_release]

build_firmware:
  stage: build
  image: registry.example.com/embed/yocto-scarthgap:1.0
  variables:
    DL_DIR: /cache/yocto/downloads
    SSTATE_DIR: /cache/yocto/sstate
  script:
    - source poky/oe-init-build-env build
    - bitbake my-gateway-image
    - bitbake my-gateway-bundle   # 产出未签名或测试签名 RAUC bundle
  artifacts:
    paths:
      - build/tmp/deploy/images/
      - build/tmp/deploy/spdx/
      - build/tmp/deploy/cve/
    expire_in: 14 days

qemu_smoke_test:
  stage: smoke_test
  image: registry.example.com/embed/qemu-runner:1.0
  script:
- python3 ci/boot_check.py --timeout 90 --expect "gw-login:" --check
  -rauc-good

sign_and_archive:
  stage: sign_release
  rules:
    - if: '$CI_COMMIT_TAG =~ /^v[0-9]+\.[0-9]+\.[0-9]+$/'
  script:
- ./ci/sign_with_hsm.sh build/tmp/deploy/images/*.raucb # 调用受控签
  名机/KMS，CI 不落私钥！
    - sha256sum release/* > release/SHA256SUMS
```

**3. 自动化 QEMU 冒烟验证必测 4 项**
- 90 秒内是否成功打印登录提示符 `login:` 且无 `Kernel panic` / `Call trace` / `EXT4-fs error`？
- 核心守护进程是否处于 `active (running)`？
- 根文件系统是否真正以 `ro`（SquashFS/EROFS）+ OverlayFS 挂载？
#### 核查与边界

- 若 CI 涉及 A/B 升级，模拟写入新 bundle → 重启 → 校验新版本 → 模拟故障未标记 good → 验证是否自动回滚至旧槽。

---
### 第 29 课 `【进阶精通】` 产线量产烧录与一机一密置备：uuu / bmaptool 与身份注入

研发在桌上刷 3 块板子可以慢慢 `dd`，产线一天要出 5,000 台设备，靠人工 `dd` + 输命令一定会把工厂逼疯，而且极易漏刷序列号、导致几千台设备 **MAC 地址撞车**。

**1. 产线高速烧录工具三剑客**
- **`bmaptool`（块映射极速烧录）**：常规 `dd` 会把 4 GB 镜像里 3 GB 的全零空白区域傻乎乎全写一遍；`bmaptool` 配合构建阶段生成的 `.bmap` 块位图文件，只写真正有数据的区块并顺手完成 **SHA-256 校验**，烧录速度常快 **3–10 倍**。
```bash
# 生成 bmap（Buildroot/Yocto 可自动产出）并高速烧录
bmaptool create -o gw-image.wic.bmap gw-image.wic
sudo bmaptool copy gw-image.wic /dev/sdX
```
- **USB 恢复/量产烧录工具**：不同 SoC 厂商均提供走 BootROM USB 协议的批量烧录工具，如 NXP 的 **`uuu`（Universal Update Utility）**、Rockchip 的 **`rkdeveloptool` / `upgrade_tool`**、Allwinner 的 **`sunxi-fel`**、ST 的 **`STM32_Programmer_CLI`**。配合工装夹具的“上电即自动拉脚进下载模式”，工人插上线 15 秒绿灯亮起即完成整机烧录。
- **eMMC 产前预烧录（Gang Programming）**：百万级大批量出货时，直接把校验好的整镜像发给芯片代理商或烧录厂，贴片前就写进 eMMC 芯片，下线即启动。

**2. 一机一密与唯一身份置备（Provisioning）**
绝对不能让所有出厂设备共用同一套 MAC 地址、序列号或 TLS 客户端私钥！标准产线流程：
1. 主镜像本身完全一致（**不含任何单机身份或私钥**），便于签核与管理。
2. 在产线治具测试工位上，设备启动进“产测固件”或工厂专用通道，由 MES（制造执行系统）下发本机唯一的 **SN 序列号、合法 IEEE OUI 分配的 MAC 地址、硬件校准参数与独立设备证书/CSR**。
3. 写入**独立的只读保护分区/eMMC RPMB/EEPROM 或 TPM 2.0**（最好做写保护或熔丝锁定），确保后续无论客户怎么恢复出厂设置或做 A/B OTA 升级，设备身份永远不丢。
4. 完成后写入 `factory_pass=1` 标记，切出产测模式进入正常用户固件，**封口锁机**。

---

### 第 30 课 `【核心必学】` 致命启动故障复盘实战：4 类典型启动故障排查

在真实 BSP 职场里，岗位考核重点往往不是“你会不会照着教程编镜像”，而是“板子在客户现场起不来了，你半小时内怎么把它救活？” 下面拆解 4 个最高频的灾难现场与抢救路径。

**现场一：串口彻底无输出（Silent UART）**
- **经典误判**：上来就狂改 U-Boot 代码重编 3 次。
- **正确动作**：按“电 → 时钟 → 线 → 启动源 → SPL 偏移”顺序排查：量核心电压与复位脚；短接 USB-TTL 自身 TX/RX 做回环排除线缆与驱动问题；确认 1.8 V/3.3 V 电平匹配与波特率（无流控）；核对 Boot 拨码引脚；最后用 `hexdump` 检查 SPL 镜像是否真的写在了 SoC BootROM 要求的精确扇区偏移（常见 8 KB / 32 KB / 64 KB）。

**现场二：卡在 `Starting kernel ...` 死寂**
- **经典误判**：以为内核彻底挂死，其实内核早已启动只是串口参数错。
- **正确动作**：先在 U-Boot 里核对 `console=` 设备名（`ttyS0`、`ttyAMA0`、`ttymxc0`、`ttySTM0` 因芯片而异）和波特率；再临时追加 **`earlycon`** 看早期寄存器输出；接着排查 `kernel_addr_r`、`fdt_addr_r`、`ramdisk_addr_r` 是否在 DRAM 中互相重叠覆盖；最后检查 DTB 的 `memory` 节点是否超出实际贴片 DDR 容量。

**现场三：`VFS: Unable to mount root fs on unknown-block(179,2)`**
- **经典误判**：以为根文件系统损坏。
- **正确动作**：`unknown-block(179,2)` 表示主设备号 179（MMC）、次设备号 2 的块设备根本没出现在内核眼里！回看 Panic 上方 30 行打印了哪些 `mmcblk` 分区；确认 `bootargs` 里有 **`rootwait`**；核对 `CONFIG_SQUASHFS=y`（或 `EXT4_FS=y`）是 **`=y` 而非 `=m`**；最终改为 `root=PARTUUID=...` 根治设备号漂移。

**现场四：批量断电后 `ext4` 元数据损坏 / DTS pinmux 配错导致网卡失效**
- **ext4 断电损坏抢救**：先用串口进救援 shell 或 U-Boot 挂 TFTP initramfs，对可写数据分区执行 `e2fsck -p -f /dev/mmcblk0p7` 修复，**治本方案是立刻迁移为“只读 SquashFS/EROFS + OverlayFS + 独立 `/data`”**！
- **DTS pinmux 冲突**：当两个外设节点（比如 GPIO LED 和 SPI 片选）同时抢占了同一颗管脚，内核会在启动早期打印 `pin XX already requested by ...; cannot claim for ...`！搜索 `dmesg | grep -i "pinctrl\|pin .* already"`，一秒即可锁定冲突节点。

---

### 第 31 课 `【核心必学】` 综合实战结业：端到端无头工业 IoT 网关（Yocto + 只读 SquashFS + RAUC A/B + 签名 FIT）

#### Lv1｜零基础最小版（10 分钟跑通）

做什么：先不用开发板，解析一份 U-Boot/RAUC 演练状态，验证“当前槽、剩余尝试次数、镜像摘要”三者一致才允许升级。

1. 建文件并确认 Bash 5.x 与 OpenSSL 3.x：

```bash
mkdir -p gateway-ab-lab && cd gateway-ab-lab
bash --version && openssl version
```

2. 保存为 `ab_gate.sh`：

```bash
#!/usr/bin/env bash
set -euo pipefail

# 真实设备从 fw_printenv 读取；本练习用环境文件复现坏槽场景
BOOT_SLOT="${BOOT_SLOT:-A}"
TRIES_A="${TRIES_A:-3}"
TRIES_B="${TRIES_B:-0}"
BUNDLE="${BUNDLE:-gw-v1.1.0.raucb}"
EXPECTED="${EXPECTED:-sha256-demo}"

if [[ ! -f "$BUNDLE" ]]; then
  echo "AB_GATE_FAIL missing_bundle=$BUNDLE"
  exit 2
fi

# 训练包没有私钥，所以这里仅比对已下发的摘要清单，不在终端打印凭据
LINE="$(sha256sum "$BUNDLE")"
ACTUAL="${LINE%% *}"
if [[ "$ACTUAL" != "$EXPECTED" ]]; then
  echo "AB_GATE_FAIL digest_mismatch"
  exit 3
fi

case "$BOOT_SLOT" in
  A) TARGET=B; TARGET_TRIES="$TRIES_B" ;;
  B) TARGET=A; TARGET_TRIES="$TRIES_A" ;;
  *) echo "AB_GATE_FAIL invalid_boot_slot=$BOOT_SLOT"; exit 4 ;;
esac

# 剩余尝试次数为 0 代表目标槽尚未完成启动确认，升级请求必须拒绝
if (( TARGET_TRIES <= 0 )); then
  echo "AB_GATE_FAIL target_unconfirmed=$TARGET"
  exit 5
fi

echo "AB_GATE_PASS current=$BOOT_SLOT target=$TARGET remaining=$TARGET_TRIES"
```

3. 运行：先 `printf 'demo-bundle\n' > gw-v1.1.0.raucb`，再执行

```bash
EXPECTED="$(sha256sum gw-v1.1.0.raucb | cut -d' ' -f1)" TRIES_B=2 bash ab_gate.sh
```

预期输出：`AB_GATE_PASS current=A target=B remaining=2`。

真实报错：把 `TRIES_B` 改成 `0` 会出现 `AB_GATE_FAIL target_unconfirmed=B`。原因是目标槽尚未被健康服务确认；修法是先在健康检查通过后执行 `rauc status mark-good`，再允许下一轮升级，绝不能跳过确认。

#### 核心内容

**一句话：综合实战结业：端到端无头工业 IoT 网关（Yocto + 只读。**

让我们把前面 30 课的所有知识融会贯通，完整设计并验收一台**可直接投产标准的“无头工业 IoT 边缘网关（`acme-gw-v1`）”**。你可以用 Buildroot 快速复刻这套骨架，或按以下 Yocto 分层落地生产版。

**1. 硬件基准与分区定案（eMMC 4 GB，4 MB 对齐）**

| 分区 | 大小 | 文件系统 / 内容 | 安全属性 |
| :--- | :--- | :--- | :--- |
| `boot/spl`（+ `boot0`） | 4 MB | SPL + U-Boot（带 FIT 验签公钥） | 出厂写保护 |
| `env1` / `env2` | 1 MB × 2 | U-Boot 冗余环境变量 + CRC32 | 乒乓原子双写 |
| `boot_a` / `boot_b` | 32 MB × 2 | 签名 `fitImage`（Kernel + DTB） | 只读 + RSA/ECDSA 验签 |
| `rootfs_a` / `rootfs_b` | 512 MB × 2 | SquashFS（含 `systemd` + `gw-daemon` + `rauc`） | 只读 + 可选 `dm-verity` |
| `rescue` | 64 MB | 最小 FIT initramfs 救援系统 | 离线救砖兜底 |
| `data` | 1536 MB | ext4（`noatime`）存配置、证书与缓存数据库 | 可写数据区（单独挂载） |
| **未分配安全余量** | **~1024 MB** | eMMC FTL 磨损均衡与后续扩容余量 | ≥ 25% 健康余量 |

（在课 1 的互动实验室里选 `eMMC 4 GB` 预设，你会看到几乎一模一样的健康布局）

#### Lv2｜进阶升级（正规大厂分层结构）

**2. 仓库分层目录规范（清晰可协作）**
```text
acme-gw-bsp/
├── meta-acme-bsp/          # 机器定义、U-Boot env、内核 DTS
├── meta-acme-distro/       # systemd、只读根、nftables、SPDX
├── meta-acme-apps/         # gw-daemon 配方、健康检查与 mark-good
├── ci/                     # Dockerfile、QEMU 冒烟与 bmaptool 打包
└── docs/                   # Bring-up、分区图与 OTA 回滚记录
```

**3. 端到端 6 步验收 checklist（结业即达标）**
1. **构建验收**：在干净 Docker 容器中一条命令产出 `.wic` + `.wic.bmap` + `.raucb` + `SPDX SBOM` + `CVE 报告`。
2. **启动验收**：上电至业务守护进程就绪 ≤ 4 s；`mount` 确认 `/` 为 `squashfs (ro)`，`/data` 独立挂载。
3. **安全验收**：篡改 `boot_b` 中 `fitImage` 任意 1 字节后强制切到 B 槽，确认 U-Boot 拒启并自动回退至 A 槽；`nmap` 扫描无未授权端口开放。
#### 核查与边界

4. **A/B OTA 正常升级**：在 A 槽执行 `rauc install gw-v1.1.0.raucb` → 重启进 B 槽 → 健康服务自检通过后执行 `rauc status mark-good` → `fw_printenv` 确认 `BOOT_B_LEFT=3`。
5. **OTA 毒包防砖演练**：构建一个故意让 `gw-daemon` 启动即崩溃的毒包 `gw-bad.raucb` → 升级并重启 → 确认触发 3 次重启/看门狗后自动回滚回完好的 A 槽。
6. **断电压力测试**：用程控继电器随机间隔断电重启 **200 次**，验证零文件系统损坏、配置完好且设备自愈在线率 100%。

关键增量：把“摘要校验 + 槽位确认 + 回滚计数”固化为发布前门禁，任何一项失败都 fail closed。

```bash
#!/usr/bin/env bash
set -euo pipefail

verify_staged_bundle() {
  local bundle="$1" manifest="$2"
  local name digest actual
  # 清单由受控发布流水线生成，只允许白名单文件名进入设备
  while IFS=$'\t' read -r name digest; do
    [[ "$name" =~ ^[A-Za-z0-9._-]+$ ]] || return 41
    [[ "$bundle" == "$name" ]] || continue
    actual="$(sha256sum "$bundle" | cut -d' ' -f1)"
    [[ "$actual" == "$digest" ]] || return 42
    echo "staged_bundle=OK slot_budget=3 rollback=armed"
    return 0
  done < "$manifest"
  return 43
}

# 用固定测试向量验证通过分支；失败码 42 会阻止 systemd 启动安装服务
verify_staged_bundle gw-v1.1.0.raucb bundles.sha256
```

#### Lv3｜准上线加固（Production Readiness Gate）

- 配置与密钥：RAUC 签名私钥只存在于离线签发环境；设备只带公钥和信任链，不把证书口令写进仓库。
- 可观测与健康检查：启动后上报当前槽、重启计数、只读挂载状态与 NTP 偏差；日志脱敏 Wi-Fi/证书序列。
- 稳定性：升级前检查 `/data` 余量与写保护，安装超时自动取消；健康服务确认前保留旧槽，绝不先清回滚镜像。
- 安全与硬件底线：`/` 保持只读，数据区单独挂载并限额；调试串口默认锁闭，量产关未使用网络服务，不留默认口令。
- 交付与回滚：CI 产出 `.raucb`、SBOM、漏洞与签名报告；发布顺序为 A→试运行→确认→B，禁止跳过 mark-good。
- 边界与验证：强电/机柜作业交由持证人员并在断电验电挂牌后实施；软件签名无法弥补硬件看门狗和电源掉电保护缺失。

可测验收：① 篡改 bundle 任意 1 字节，门禁必须以非零码拒绝且当前槽不变；② 健康脚本永不确认时，连续 3 次重启后自动回到旧槽并保持 SSH/业务可恢复。  
简历写法：交付 Yocto 只读根文件系统与 RAUC A/B 升级样板，200 次随机断电演练设备恢复成功率 100%。

---
### 第 32 课 `【求职考证】` 嵌入式 Linux / BSP 工程师高频面试 10 题与答题框架
#### 核心内容

**一句话：嵌入式 Linux / BSP 工程师高频面试 10 题与答题框架。**

掌握了原理和项目还不够，面试时要做到 **“先给结论，再拆层级，最后抛实战细节/数据”**。先独立思考每道题，再点击展开参考答案对照查漏补缺。

**Q1：请完整描述一块 ARM64 嵌入式板卡从上电到用户态业务启动经历了哪几步？为什么要有 TPL/SPL？**

<details>
<summary>点击查看参考答案</summary>
**结论：完整启动链**

`BootROM → TPL/SPL（或 TF-A BL2）→ U-Boot Proper（及 BL31/OP-TEE）→ Linux Kernel（解析 DTB）→ 可选 Initramfs → PID 1（init/systemd）→ 业务进程`

- **为什么先跑 TPL/SPL**：上电时片外 DDR 尚未初始化，CPU 只能使用几十至几百 KB 的片内 SRAM，装不下动辄 1 MB 的完整 U-Boot。
- **交接顺序**：由 TPL/SPL 先在 SRAM 中初始化关键时钟、PMIC，并完成 DDR 训练与校准；内存就绪后，再把完整 U-Boot 搬到 DDR 跳转执行。
</details>

**Q2：上电后串口停在 `Starting kernel ...` 不动，你会按什么顺序排查？**

<details>
<summary>点击查看参考答案</summary>
**顺序排查：**① 先核对 `bootargs` 中的 `console=` 设备名（如 `ttyS0` vs `ttyAMA0`）与波特率，排除“内核其实已启动但没打印”；② 追加 `earlycon` 获取极早期寄存器级输出，定位是否崩溃在驱动/内存初始化；③ 检查 `kernel_addr_r`、`fdt_addr_r`、`ramdisk_addr_r` 是否重叠；④ 检查 DTB 与硬件板卡是否匹配、`memory` 节点及 `reserved-memory` 是否冲突；⑤ 若偶发随机卡死，在 U-Boot 跑 `mtest` 验证 DDR 参数稳定性。
</details>

**Q3：`VFS: Unable to mount root fs` 的常见根因有哪些？为什么推荐 `PARTUUID=` 而不是 `/dev/mmcblk0p2`？**

<details>
<summary>点击查看参考答案</summary>
**根因：**① `bootargs` 缺 `rootwait`，异步探测的 eMMC/SD/USB 尚未就绪；② 根文件系统类型（SquashFS/EROFS/ext4/UBIFS）误编成了 `=m` 模块且无 initramfs；③ 存储控制器 DTS 节点、pinmux、regulator 或时钟未使能；④ 分区编号漂移。
**为何用 PARTUUID：**在多块 MMC/TF 卡或内核小版本升级改变控制器探测顺序后，`/dev/mmcblk0` 与 `/dev/mmcblk1` 可能互换，而 GPT 分区的 `PARTUUID` 唯一固化在分区表里，永远不会漂移。
</details>

**Q4：U-Boot 环境变量为什么要做“冗余双写”？Linux 下的 `fw_setenv` 与 U-Boot 有何约束？**

<details>
<summary>点击查看参考答案</summary>
单份 Env 在 `saveenv` 或 OTA 切槽写入途中若突然掉电，会导致 CRC32 校验失败，U-Boot 会回退默认环境，轻则丢配置、重则切错启动槽无法启动。启用 `CONFIG_SYS_REDUNDAND_ENVIRONMENT=y` 后维护主备两份带单调递增世代标记的副本，每次只写旧副本，实现原子乒乓提交。
Linux 用户态 `/etc/fw_env.config` 中的设备路径、偏移、大小和擦除块大小必须与 U-Boot 编译宏逐字节一致，否则写错位置会破坏邻近分区。
</details>

**Q5：为什么量产嵌入式设备推荐 FIT 镜像而不是分散的 `Image` + `.dtb` + `uInitrd`？签名的防坑点是什么？**

<details>
<summary>点击查看参考答案</summary>
FIT 用设备树描述语言把内核、多份 DTB、可选 initramfs 打包成单一镜像，实现原子配套更新、多硬件配置按名选择及统一哈希/签名校验。
**核心防坑：**必须签署整个 `configuration` 节点（而非只签单个 `kernel` 节点），否则攻击者可以实施“节点混拼攻击”——把合法内核与恶意修改过的 DTB 组合起来绕过校验。
</details>

**Q6：Raw NAND/SPI-NOR 与 eMMC/SD 的文件系统选型有什么本质区别？为什么量产推荐只读根 + OverlayFS？**

<details>
<summary>点击查看参考答案</summary>
- **Raw Flash**：无主控 FTL，必须自己面对擦除块、写前整块擦除、坏块与擦写寿命，因此不能直接用 ext4/FAT。NAND 常用 UBIFS，小容量 NOR 用 JFFS2，只读场景用 SquashFS。
- **eMMC/SD**：内置主控 FTL，可直接使用 ext4、SquashFS 或 EROFS。
- **掉电安全根文件系统**：即使 ext4 带日志，频繁断电仍可能损坏可写根目录的元数据。根文件系统宜做成只读 SquashFS/EROFS，把持久化数据独立放到 `/data`，仅必要子目录叠 OverlayFS 或 bind-mount，并给日志设限额。
</details>

**Q7：Buildroot 和 Yocto Project 的核心差异是什么？各自适合什么团队和项目？**

<details>
<summary>点击查看参考答案</summary>
- **Buildroot**：基于 Makefile + Kconfig，简单透明、编译快、资源占用低。适合 1–3 人团队、固定硬件和小容量 Flash（如 SPI-NOR）的快速量产；短板是包级增量缓存、多 SKU 复用与合规 SBOM 较弱。
- **Yocto/OpenEmbedded**：基于 BitBake + Layer/Recipe/MACHINE/DISTRO 分层，提供 `sstate-cache`、SDK/eSDK、`devtool` 及原生 `create-spdx`/`cve-check`。学习曲线陡且吃服务器资源，但适合 3 人以上、多型号平台矩阵和 5–10 年长周期项目，例如工业、车载、医疗与 EU CRA 合规。
</details>

**Q8：如何设计一套“断电不砖、毒包自愈”的 A/B OTA 升级流程？**

<details>
<summary>点击查看参考答案</summary>
#### 核查与边界

核心四要素：① 双槽位分区（A/B）+ 独立 `/data` 分区 + 冗余 U-Boot Env；② 运行 A 槽时将签名升级包（如 RAUC `.raucb`）静默写入 B 槽并校验哈希签名；③ 设置 `BOOT_ORDER="B A"`、`BOOT_B_LEFT=3` 后重启；④ 结合硬件看门狗与 `panic=5`，**必须等待核心业务与网络健康自检通过后**才执行 `mark-good`，否则连续失败 3 次自动切回完好 A 槽。
</details>

**Q9：如果客户反馈某台设备每周随机重启一次，既无串口又在异地，你怎么定位？**

<details>
<summary>点击查看参考答案</summary>
① 部署 `ramoops`/`pstore` 预留 1–2 MB DRAM，在下次启动时从 `/sys/fs/pstore/` 抓取热复位前的 Panic/Oops 堆栈并异步上报；② 检查硬件看门狗复位原因寄存器区分“软件 panic、看门狗超时、欠压掉电（BOR）还是过温保护”；③ 远程监控进程 RSS/FD 曲线排除 OOM Killer（看 `dmesg`/journal 历史）；④ 核对 eMMC 寿命寄存器与供电电源纹波。
</details>

**Q10：面对 EU CRA 或 IEC 62443 审计，嵌入式 Linux 量产软件必须做到哪些基线动作？**

<details>
<summary>点击查看参考答案</summary>
① 安全启动与签名 OTA（eFuse 信任根 → 签名 FIT → dm-verity → 签名 RAUC/SWUpdate）；② 去除默认弱口令、测试账号与多余调试服务/端口，默认启用防火墙最小放行；③ 构建管线自动产出 **SPDX SBOM** 与 **CVE 漏洞报告**，并履行 GPLv2/LGPL 源码合规义务；④ 每台设备独立身份/密钥（产线置备至 TPM/TEE/受保护区），严禁量产仓库硬编码私钥。
</details>

---
## 附录

### 附录 A：核心术语与缩写速查表

| 缩写/术语 | 全称 | 一句话工程解释 |
| :--- | :--- | :--- |
| **BSP** | Board Support Package | 让操作系统在特定硬件板卡上跑起来的引导、内核、DTB、驱动与配置集合 |
| **TPL / SPL** | Tiny / Secondary Program Loader | 跑在片内 SRAM、负责初始化 DDR 并加载完整 U-Boot 的先导微型引导程序 |
| **FIT** | Flattened Image Tree | 基于设备树语法打包内核、多 DTB、initramfs 与哈希/签名的单一镜像格式 |
| **DTS / DTB** | Device Tree Source / Blob | 文本/二进制形式的板级硬件描述文件，将硬件差异从内核代码中解耦 |
| **FHS** | Filesystem Hierarchy Standard | Linux 根文件系统标准目录布局（`/bin`、`/etc`、`/lib`、`/proc`、`/sys` 等） |
| **FTL** | Flash Translation Layer | eMMC/SD 主控内置的闪存转换层，屏蔽物理坏块与磨损均衡细节 |
| **UBI / UBIFS** | Unsorted Block Images (FS) | 专为 Raw NAND 设计的卷管理层与日志型文件系统，支持坏块与磨损均衡 |
| **EROFS** | Enhanced Read-Only File System | 现代高速只读文件系统，按需解压随机读性能常显著优于传统 SquashFS |
| **sstate-cache** | Shared State Cache | Yocto/BitBake 的任务级预编译缓存，命中后可秒级跳过重复编译 |
| **SBOM / SPDX** | Software Bill of Materials | 机器可读软件物料清单与开源许可证/漏洞追踪国际标准（如 SPDX 2.3） |
| **dm-verity** | Device-Mapper Verity | Linux 内核块设备级只读完整性校验（Merkle Tree），防运行时篡改 |
| **ramoops / pstore** | RAM Oops / Persistent Storage | 借助热复位后短时保留的 DRAM 记录崩溃堆栈，实现无人值守黑匣子取证 |

### 附录 B：日常高频排障与构建命令速查卡

```bash
# --- 交叉编译与二进制核验 ---
aarch64-linux-gnu-gcc -print-sysroot
file my_app && aarch64-linux-gnu-readelf -d my_app | grep NEEDED

# --- U-Boot 常用命令 ---
printenv kernel_addr_r fdt_addr_r bootcmd bootargs
part list mmc 0
tftp ${kernel_addr_r} fitImage && bootm ${kernel_addr_r}

# --- 内核 / 设备树 / 存储排查 ---
cat /proc/cmdline
dtc -I fs -O dts /sys/firmware/devicetree/base 2>/dev/null > live.dts
cat /sys/kernel/debug/devices_deferred
zgrep -E "CONFIG_(SQUASHFS|EROFS|OVERLAY_FS|DM_VERITY)" /proc/config.gz
mmc extcsd read /dev/mmcblk0 | grep -E "LIFE_TIME|PRE_EOL"

# --- Buildroot / Yocto 加速排查 ---
make -C out <pkg>-rebuild && make -C out
bitbake-diffsigs -t <image> do_rootfs
devtool modify <recipe> && devtool build <recipe>

# --- A/B OTA 与系统可靠性 ---
rauc status --detailed
fw_printenv BOOT_ORDER BOOT_A_LEFT BOOT_B_LEFT
ls -la /sys/fs/pstore/
```

### 附录 C：开源合规与量产发布前核对清单

| 检查类别 | 必须确认项 | 未通过风险 |
| :--- | :--- | :--- |
| **GPLv2 / LGPL** | 确认内核/U-Boot/BusyBox 改动源码归档完整，已备 Written Offer 或公开下载途径 | 商业诉讼、产品下架、客户法务拒收 |
| **SBOM 与 CVE** | 本版固件已同步导出 SPDX JSON 与 `cve-check` 报告，高危漏洞已修补或有书面缓解说明 | 无法通过 EU CRA 及大客户安全准入 |
| **私钥管理** | 确认量产镜像与 Git 仓库中**零**测试私钥（`dev.key`）或硬编码凭证 | 整批设备被伪造固件接管 |
| **存储与断电** | `/` 已设为只读（SquashFS/EROFS），Env 已启用冗余双写，随机断电压测 ≥ 100 次通过 | 现场批量无法启动、售后成本爆表 |
| **A/B 与看门狗** | 毒包未 `mark-good` 可在 `bootlimit` 次后自动回滚；业务死锁能触发硬件看门狗复位 | 一次误发 OTA 导致全量设备失联 |
| **调试与符表** | 生产版本已移除无认证 Shell/弱口令，CI 已归档未 strip `vmlinux` 与业务符号表 | 物理口泄露或线上崩溃无法定位 |

---

#### R3 定向补强 · embedded-linux-yocto-uboot-bringup-course

##### 反适用边界：什么时候不要用
- 随机复制的 Yocto layer、bootloader 环境与 kernel 分支未必适配实际开发板；有现成 SDK 且只做应用时先固定厂商版本，不必追主线重写启动链。 不要长期关闭开机验证、SELinux 或打开调试串口 root 来让板子跑起来，改用正确设备树、分区与签名并保留恢复。
- 串口能打印不等于内核已稳定：DDR、时钟、电源、存储与 DTB 版本需逐层确认。 厂商二进制许可和 GPL 源码义务与系统可启动是两件事；修改分区表前无恢复镜像可能变砖。

##### 最小实践闭环：先在 QEMU/官方可恢复板启动
- 选课程支持的目标，固定 layer、内核、U-Boot 与工具链提交，记录每层差异。 先让串口/日志到用户态，再启用存储、网络和一个服务；故意放错 DTB 节点或 rootfs 路径，确认错误发生在哪阶段并从已知好镜像恢复。
- 完成证据包括 manifest 锁定、构建哈希、启动日志、分区表、内核/DTB 匹配、服务健康、重启两轮和恢复时间；有真实板才做硬件测试，否则在 QEMU 仅验证模拟设备并明确 GPIO/电源未覆盖，不把镜像烧进日常设备。

## 工程要点与常用工具

### 常见故障复盘：5 个量产案例

1. **“改了 `/etc/systemd/system` 里的配置，升级完 B 槽却没生效！”**
  - **复盘**：团队图省事把整个 `/etc` 做成了持久化 OverlayFS（`upperdir` 放 `/data`）。 旧系统曾经改过一次某个 `.service` 文件，结果 OTA 升级到新固件后，`upperdir` 里的旧版本永远“盖”在了 `lowerdir` 的新版本上面！
  - **做法**：让 `/etc` 保持 100% 只读，业务动态配置统一放 `/data/etc/` 或仅对极少数运行时文件（如 `machine-id`、Wi-Fi 密码）做软链/精确 bind-mount。

2. **“工厂样机 10 台全正常，量产第一批 500 台有 30 台启动随机卡死！”**
  - **复盘**：硬件二供换了同容量不同批次的 DDR4 颗粒，研发只在室温下跑了 `mtest` 几分钟。 进高低温箱 60 °C 拷机后时序眼图塌缩！ **做法**：每次换料/改板，强制跑满 **12 小时高低温（-20 °C / 室温 / +65 °C）DDR 压力测试与断电重启循环**，别信“参数差不多能兼容”。

3. **“客户现场设备全部掉线，查了半天是 eMMC 分区表从 `mmcblk0` 变成了 `mmcblk1`！”**
  - **复盘**：升级了一次主线 LTS 内核，SDIO/eMMC 驱动异步初始化顺序变了，写死在 `bootargs` 里的 `root=/dev/mmcblk0p4` 直接找不着盘。 **做法**：全项目禁用硬编码块设备序号，统一改用 GPT **`PARTUUID=`** 或 **`LABEL=`**。

4. **“OTA 升级包签了名，结果安全渗透测试还是把设备攻破了！”**
  - **复盘**：只对 FIT 里的 `kernel` 子节点做了哈希签名，忘了签整个 `configuration` 节点，渗透工程师替换了里面的 DTB 注入了恶意 `bootargs` 参数 `init=/bin/sh`。 **做法**：永远签整个 `configuration` 节点，并核实 U-Boot `bootdelay` 与物理串口保护策略。

5. **“半年后客户报了一个 OpenSSL 高危漏洞，团队花了两周才查清哪些型号用了受影响版本！”**
  - **复盘**：没有做 CI 自动归档 `buildhistory`、`SPDX` 和 `manifest` 清单，靠翻聊天记录猜当时编译时拉的是哪个 commit。 **做法**：从第一天起就把 `create-spdx` 与 `cve-check` 写进 CI，每个出货版本号永久绑定一套不可变的构建清单与未 strip 符号表。

### 随身物理工具箱清单（BSP 工程师背包常备）

- **电平自适应 USB-TTL 调试器**（支持 **1.8 V / 3.3 V** 切换，带独立 GND/TX/RX 杜邦线，最好带隔离保护防止烧电脑 USB 口）。
- **带限流显示的桌面可调直流稳压电源**（首次上电必开限流保护）。
- **入门级逻辑分析仪（24 MHz–100 MHz，8 通道）**：抓 I2C、SPI、UART 时序和 `RESET`/`PWR_EN` 上电先后顺序的常用工具。
- **万用表（带通断蜂鸣与二极管档）**：量对地阻值、供电电压与串口电平。
- **工业级 MicroSD 卡 + 读卡器 + 网线直连转接头**：随时切回 SD 启动救砖、搭建桌面 TFTP/NFS 独立子网。


### 精通级毕业验收项目与交付标准（嵌入式 Linux 系统构建与 Bring-up：U-Boot、Buildroot/Yocto、根文件系统与 A/B OTA（32 课 + 3 附录））

- **综合实战任务**：在台架完成最小硬件/仿真闭环（供电测量 → 驱动通信 → 异常看门狗 → 文档与 BOM）。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：无人机室内调试必先拆桨；强电/高压严守隔离与持证红线。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 连续运行稳定无复位，断电上电可恢复，实测关键波形/电压留痕 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 未测供电短路就直上电烧板，或忽略上拉/电平匹配/共地 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
