# Android / Linux 系统移植与 ROM 定制实战：Bring-up / 裁剪 / 签名与 OTA（40 课 + 3 附录）

> **安全与合法边界**：所有刷写、分区、签名、恢复出厂与安全配置都只能在自有开发板或明确授权的设备上进行。OTA 固件必须使用 `HTTPS`、数字签名与 `SHA256` 校验，并按产品威胁模型启用防回滚；严禁在固件中硬编码私钥、后门账号或调试口令，严禁绕过 `FRP` 或破解他人设备。`efuse`、防回滚索引和安全启动密钥可能不可逆，执行前必须确认板卡版本、备份与回退方案。

> **先修与衔接**：AOSP 编译刷机可先读 [《AOSP 编译与 RK/全志 BSP》](../android-aosp-bsp-rk-allwinner/Android_AOSP源码编译_刷机与瑞芯微RK_全志BSP实战教程.html)，内核与设备树可读 [《Linux 内核与 Android 驱动》](../linux-android-driver-course/Linux内核与Android驱动开发实战_字符设备_DTS_I2C_HAL教程.html)，系统服务可读 [《Android Framework》](../android-framework-course/android_framework_course.html)，车载座舱可读 [《Android Automotive OS》](../android-automotive-aaos-course/Android_Automotive_OS_AAOS车载座舱系统开发实战教程.html)。平台接口、分区格式、签名工具和认证规则会随版本变化，正式量产须以目标 Android/Linux BSP 与官方最新文档为准。

## 阶段一：零基础破冰——系统移植全景与嵌入式 Linux 起步（第 1–6 课）

### 第 1 课 `【零基础必修】` 什么是系统移植和 ROM 定制：与驱动、App、BSP 的职责边界

系统移植是把通用软件栈落到具体 SoC、内存、存储、显示、电源与产品约束上的工程活动。BSP 厂商提供芯片参考实现和基础驱动，系统移植团队负责把参考板差异迁到自定义硬件，并把启动、分区、镜像、升级和安全闭环做成可交付固件。App 团队关心业务功能，驱动团队关心硬件控制接口，二者都不能替代产品板的整体 Bring-up。

| 角色 | 典型交付 | 不负责的边界 |
| :--- | :--- | :--- |
| 硬件/电源 | 原理图、上电时序、器件规格与测量点 | 不替代软件启动链和持久化方案设计 |
| BSP/驱动 | 芯片初始化、驱动、设备树与参考镜像 | 不保证产品级升级、安全与工厂流程 |
| 系统移植 | Bootloader、内核配置、分区、文件系统、HAL 集成 | 不凭空修复硬件设计缺陷 |
| Framework/应用 | 服务、权限模型、Launcher、业务 APK 与交互 | 不绕过内核、签名和平台兼容规则 |
| 发布/安全 | 密钥托管、签名、OTA、漏洞响应与合规证据 | 不接受私钥入库或关闭安全机制换取便利 |

一个最容易被误解的词是 ROM。这里的 ROM 指设备上系统镜像与产品定制的组合，不是 Android 应用开发里的 Jetpack Room 数据库。ROM 主要位于只读系统分区、动态分区或由构建系统生成的镜像集合中；应用数据库则属于用户数据，随 `factory reset` 或应用卸载按规则清除。分清二者，才能理解为什么“改一个默认值”有时需要重编 `system`，而业务数据不能写死在 ROM。

移植工作应围绕输入、产物和证据组织：输入包括原理图、芯片手册、参考 BSP、目标 Android/Linux 版本、法规与认证要求；产物包括签名镜像、分区表、升级包、恢复工具和发布清单；证据包括启动日志、接口测试、VTS/CTS 或 Linux 功能测试、断电恢复和出厂验收记录。每个改动都应说明影响的镜像与升级路径，而不是只提交一条本地编译命令。

新团队先建立“问题属于哪一层”的判断表。串口没有早期输出，优先查供电、时钟、启动介质和 Bootloader；内核已起但屏幕黑，查显示驱动、设备树和背光；Android 到开机动画后卡住，查 `init`、`logcat`、权限和系统服务；只有 OTA 失败，则查分区、payload、签名、槽位与防回滚。把层次分清，能避免用重刷或盲目改配置掩盖根因。


> **主流开发工具 / IDE**：推荐使用 **Android Studio + CLion / VS Code**（C/C++/Java/Kotlin/AIDL/SEPolicy 联合编辑），**勿用系统记事本编写代码**。

### 第 2 课 `【零基础必修】` 新板 Bring-up 标准 7 步点火路线

Bring-up 的目标是把未知硬件变成可复现平台，不是一次性“点亮截图”。每一步都要定义最小验收条件，并把原始日志、固件哈希、跳线和测量值记录在案。建议至少准备同型号好板、串口、限流电源、USB 烧录工具、可恢复引导介质和签核过的测试镜像。

| 步骤 | 关注点 | 最小验收 | 失败时先查 |
| :--- | :--- | :--- | :--- |
| 1 供电与时钟 | 电压、电流上限、复位、晶振、启动模式脚 | 电流受控、串口可测、可进入恢复模式 | 硬件短接、电源时序、启动介质选择 |
| 2 引导初段 | ROM/BootROM、SPL/`TF-A`、外置存储 | 有可读早期启动日志 | 镜像偏移、介质、针脚、签名要求 |
| 3 内存与存储 | DDR 训练、eMMC/UFS/NAND | 内存容量与稳定性测试通过 | 时序、供电、走线、驱动参数 |
| 4 内核与设备树 | 控制台、时钟、中断、存储、电源管理 | 内核启动到用户空间 | `dmesg`、串口日志、DTS/ACPI 对应关系 |
| 5 根文件系统 | `initramfs`、块设备、挂载和初启服务 | shell 或目标服务可用 | 挂载表、驱动、文件系统工具与分区 UUID |
| 6 外设 | 显示、触摸、网络、音频、传感器 | 每个接口有可重复测试 | 供电、总线、GPIO、固件和时钟 |
| 7 Android/产品 | `init`、HAL、服务、Composer、OTA 槽位 | 可稳定进桌面并完成升级回滚 | `logcat`、`dmesg`、VTS/兼容性矩阵和符号 |

```text
power_on -> boot_rom -> spl/tfa -> bootloader -> kernel -> initramfs/rootfs
          -> systemd/init -> HAL/framework -> UI/app
每次跳转只改变一个变量，并保存：板号、镜像哈希、串口日志、复现步骤。
```

回退策略必须早于烧写。可恢复的串口下载模式、外部编程器、备用启动介质和出厂镜像至少有一条可用链路；如果某一步会写 Bootloader、分区表或 efuse，先确认目标板身份、电源稳定和恢复工具。量产板可能关闭调试口或熔断安全配置，开发板的恢复方法不一定还能使用。

验收记录不要只写“已点亮”。至少包含待测版本、硬件批次、核心电压与温度、启动耗时、接口测试、异常日志和未解决风险。若使用自动脚本，应输出每步返回码并保留原始日志；脚本超时不能算通过。后续每次硬件改版都重跑受影响的最小集合，而不是依赖“同芯片应该一样”的经验。

### 第 3 课 `【零基础必修】` 交叉编译地基：cross-compile、toolchain、sysroot 与内核配置

交叉编译是在 x86_64 主机上生成目标 ARM、AArch64、RISC-V 等架构代码的过程。`toolchain` 包含编译器、汇编器、链接器、C 库头文件与运行库；`sysroot` 是目标系统头文件、库和符号链接的根视图。主机编译器能找到 `/usr/include`，并不意味着目标程序能链接正确的目标库，混用主机库是新手最常见的隐蔽故障。

| 概念 | 作用 | 核对方法 |
| :--- | :--- | :--- |
| 目标三元组 | 描述架构、厂商、系统与 ABI | `$CC -dumpmachine`、确认 eabi 或 little-endian |
| `toolchain` 前缀 | 选择对应交叉工具 | `command -v ${CROSS_COMPILE}gcc` |
| `sysroot` | 为头文件和库选择目标根 | 检查编译命令中的 `--sysroot` 与搜索路径 |
| 内核 defconfig | 固化 SoC/板级最小配置 | 保存到受控配置片段，比较差异 |
| `menuconfig` | 交互式调整选项 | 只保存必要 `CONFIG_*`，避免把临时实验全量固化 |

```bash
export ARCH=arm64
export CROSS_COMPILE=aarch64-poky-linux-
export SYSROOT="$SDK_ROOT/sysroots/core2-64-pokymllib64"
make vendor_board_defconfig
make menuconfig
make -j"$(nproc)" Image
make INSTALL_MOD_PATH="$SYSROOT" modules_install
"${CROSS_COMPILE}gcc" -dumpmachine
```

命令里的工具链前缀和 sysroot 路径只是示例，必须换成当前 SDK 实际目录。先确认 `file vmlinux`、`readelf -h` 和 `ldd`（对目标二进制不适合直接运行）等证据，再查动态库依赖。不要通过复制主机 `/lib` 让程序“暂时能跑”，那会把 ABI、glibc 版本和安全更新问题带入固件。

配置管理要有“最小差异”意识。将产品差异放入 config fragment 或独立 defconfig，并记录开启理由；每次编译保存 `.config` 哈希、工具链版本、SDK 提交与源码版本。内核配置影响驱动、电源、文件系统、SELinux 和 OTA，不能把“编得更全”当成稳定，也不应为了缩小镜像随意删除安全相关模块。

### 第 4 课 `【零基础必修】` Bootloader 移植核心：TF-A、U-Boot、SPL、FIT 与 Image.lz4

现代 Arm 平台通常由片上 ROM 启动下一阶段固件，再加载安全监控、引导程序和内核。具体顺序取决于 SoC：常见组合是 BootROM → ROM/SPL → `TF-A` → U-Boot → 内核，也可能由 U-Boot SPL 或厂商 `boot0` 承担早期初始化。名称相同不代表各芯片实现一致，必须以参考 BSP 的启动流程图、内存地址和签名要求为准。

| 阶段 | 责任 | 常见交付与风险 |
| :--- | :--- | :--- |
| ROM/SPL/`boot0` | 最小 DDR、时钟、启动介质初始化 | 镜像头、偏移、介质与签名格式错误会直接不启动 |
| `TF-A` | 安全监控、异常等级与安全启动衔接 | 固件版本、证书与平台配置不匹配 |
| U-Boot | 加载内核/设备树、环境变量与恢复模式 | 镜像地址、DTB、启动参数和环境被污染 |
| `FIT` 镜像 | 将内核、DTB、ramdisk 等纳入可校验容器 | 签名、配置节点与实际加载项不一致 |
| `Image.lz4` | 压缩内核以节省启动介质空间 | 引导端解压能力、校验与版本不适配 |

```text
image.its（示例结构）
/ { images { kernel-1 { data = /incbin/("Image.lz4"); type = "kernel"; arch = "arm64";
compression = "lz4"; load = <...>; entry = <...>; hash-1 { algo = "sha256"; }; };
fdt-1 { data = /incbin/("board.dtb"); type = "flat_dt"; arch = "arm64"; }; };
configurations { default = "conf-1"; conf-1 { kernel = "kernel-1"; fdt = "fdt-1"; }; }; };
mkimage -f image.its image.itb
```

上面的 ITS 是结构示意，地址、节点名与签名节点必须按本板实际配置填写，不能直接复制到另一颗 SoC。签名启动不是只把镜像放进 FIT 就结束，还要保证公钥/证书被正确信任、回退版本策略明确、串口不会泄露敏感密钥。开发阶段可关闭验证以便排障，但量产镜像必须恢复并验证安全策略。

排障顺序是先确认供电与启动脚，再看 ROM 是否有输出，再验证下一阶段镜像被正确读取，最后才检查内核参数。保留每阶段独立日志，不把多个 Bootloader 同时改掉；一次只替换一个阶段，并使用已知可恢复板卡回退。环境变量应审计并最小化，禁止在 `bootargs` 中留下永久调试后门或明文凭据。

### 第 5 课 `【零基础必修】` 最小根文件系统：initramfs、BusyBox、systemd、udev 与 mdev

内核启动后需要第一个用户空间程序完成挂载、设备发现和服务启动。极简系统可使用 `initramfs` 中打包的 BusyBox 与 `/init` 脚本，适合早期诊断、挂载根分区或更新恢复；完整系统常使用 systemd 协调服务与设备。initramfs 可能是临时桥梁，也可能是最终根，必须在设计时区分，否则会出现“initramfs 里有工具、真实根文件系统里却没有”的排障错觉。

| 机制 | 适合场景 | 关键注意点 |
| :--- | :--- | :--- |
| `initramfs` | 内存启动、恢复、挂载复杂根、早期固件加载 | 体积、压缩、驱动顺序；更新时必须与内核配套 |
| BusyBox | 极小 shell/工具集 | applet 能力有限，脚本不能用主机特有参数 |
| `systemd` | 依赖关系、服务生命周期、日志与 target | unit 顺序、权限、重启策略和启动超时 |
| `udev` | 动态设备节点、规则、热插拔和属性 | 规则匹配、rootfs 中 daemon 与权限 |
| `mdev` | 资源极小的 BusyBox 环境 | 功能较少，复杂热插拔与持久设备名要自行补足 |

```ini
[Unit]
Description=Board telemetry bridge
After=local-fs.target
ConditionPathExists=/etc/board/telemetry.conf

[Service]
ExecStart=/usr/bin/telemetry-bridge --config /etc/board/telemetry.conf
Restart=on-failure
RestartSec=2
User=telemetry
NoNewPrivileges=true

[Install]
WantedBy=multi-user.target
```

`systemd` 服务要使用专用低权限用户、最小文件系统权限，不做无条件的 root 重启循环。`mdev` 或 `udev` 规则要为设备命名、权限和固件加载负责，但不要让普通用户因此获得任意物理设备访问。`initramfs` 中的脚本与二进制应和内核模块版本匹配，构建后做可启动镜像但不要求必须进入 shell。

验收时检查四类问题：启动是否由真实 init 接管；服务失败会不会被错误的重启策略掩盖；设备节点在冷启与热插拔后名称是否一致；日志能否落盘或被受控转发。不要在只读根上偷偷写入运行状态，应使用 `tmpfs`、独立 data 分区或明确的可写服务目录。

### 第 6 课 `【零基础必修】` 嵌入式文件系统全景：ext4、erofs、f2fs、squashfs、ubifs 与 overlayfs

文件系统应围着介质、写入方式、容量、启动速度与恢复模式选型。Android `system`/`vendor` 多数是只读、压缩、可验证的镜像；`userdata` 需要可写、掉电一致和加密；SPI NOR/NAND 可能使用 `ubifs`；资源受限固件常用 `squashfs` 加 `overlayfs` 提供只读底座与受控覆盖层。没有一种文件系统适合所有场景。

| 文件系统 | 典型介质/用途 | 优点 | 主要限制 |
| :--- | :--- | :--- | :--- |
| ext4 | eMMC/UFS 可写分区、通用 Linux | 成熟、工具链广、extent 与日志 | 写入磨损、掉电元数据与固定容量管理仍需设计 |
| `erofs` | Android 只读系统与压缩镜像 | 随机读性能好、只读设计清晰、压缩 | 不适合当通用高频写入数据盘 |
| `f2fs` | NAND 闪存与移动设备改分区 | 为闪存优化、写入性能好 | 实现与内核版本相关，掉电恢复需测试 |
| `squashfs` | 只读根、资源镜像、固件只读层 | 高压缩、稳定只读内容 | 不能直接原地更新，需 A/B 或 overlay |
| `ubifs` | 原始 NAND、UBI 卷 | 磨损均衡、坏块管理 | 依赖 UBI 与合适页/块参数，不适用于块设备直接挂载 |
| `overlayfs` | 只读底座 + 可写覆盖 | 出厂镜像可验证、现场改动集中 | upper/lower 合并、删除标记、容量与迁移要管理 |

```bash
mkfs.ext4 -L userdata /dev/example-userdata
mkfs.erofs -zlz4hc system.erofs system-root/
mkfs.f2fs -l userdata /dev/example-userdata
mksquashfs rootfs/ rootfs.squashfs -comp zstd
mkfs.ubifs -r ubifs-root/ -m 2048 -e 126976 -c 2048 -o root.ubifs
```

以上设备与几何参数仅为示例，不能未经确认就对真实块设备执行格式化。`erofs`/`squashfs` 的压缩格式也要由内核配置和启动链支持；`ubifs` 的擦除块、最小 I/O 与页大小必须和 NAND 数据手册一致。`overlayfs` 的可写层要明确容量、权限与升级迁移方式，不能把所有运行日志无限写进启动分区。

验收重点是断电、满盘、只读损坏和升级后首次启动。对写入型分区做文件系统检查策略与恢复流程；对只读镜像校验哈希、挂载失败回退和容量变化；对 overlay 验证删除文件、白化标记与重启持久化。文件系统选型不是“跑分最高”，而是从介质寿命、启动时延、更新方式、可验证性和维护工具共同决定。

## 阶段二：入门——Buildroot / Yocto 与 Android 产品板级移植（第 7–14 课）

### 第 7 课 `【核心必学】` Buildroot 实战：从零构建小型可启动嵌入式 Linux

Buildroot 用配置系统把 toolchain、内核、Bootloader、rootfs、软件包和镜像规则串成可复现流水线。它上手快、产物清晰，适合工业网关、专网设备和资源受限的单一产品；当产品需要大量发行版软件包、长期层化维护和多产品线复用，再评估 Yocto/OpenEmbedded。

```bash
make BR2_EXTERNAL="$PWD/../vendor-board" menuconfig
make savedefconfig BR2_DEFCONFIG=configs/myboard_defconfig
make -j"$(nproc)"
ls -lh output/images/
```

产品差异应放在外部树和配置片段中，不直接改 Buildroot 主仓。`BR2_EXTERNAL` 可放板级 config、内核 fragment、rootfs overlay 与包 recipe；镜像后处理脚本应明确输入、输出和失败退出码。先保证最小系统可启动，再按外设逐项加驱动和工具。

| 需要固化的信息 | 存放位置 | 目的 |
| :--- | :--- | :--- |
| 板级配置 | `configs/<board>_defconfig` | 可重复生成同一组合 |
| 外部包与补丁 | `BR2_EXTERNAL` | 隔离供应商差异 |
| 根文件系统覆盖 | `board/<vendor>/<board>/rootfs-overlay/` | 放只读配置、服务与设备规则 |
| 版本与许可证 | manifest/清单与构建日志 | 追溯 CVE、开源义务和复现 |
| 镜像哈希 | 发布目录或签名记录 | 验证产物没有被替换 |

常见问题包括主机工具污染 PATH、并行构建竞争、补丁依赖顺序和 rootfs 中过大调试符号。构建日志需保留并归档最终 toolchain、包版本与配置。镜像不一定越大越完整：如果产品只用串口网关，就不应默认塞入浏览器和无关服务。发布前用空盘、断电和只读介质测试启动与恢复。

Buildroot 的“快”来自明确取舍，也要承担相应责任：外部补丁需要安全更新，自建包要跟踪上游 CVE，内核与工具链要有人维护。不能把一次能启动的 `output/images` 当作长期产品，应把重建脚本、依赖版本、许可清单和回归用例一起交付。

### 第 8 课 `【核心必学】` Yocto / OpenEmbedded：BitBake、Recipe 与 meta-layer 工业级构建

Yocto 与 `OpenEmbedded` 提供层化 recipe、任务依赖、交叉工具链和可追踪构建。`BitBake` 根据 recipe 执行 fetch、unpack、configure、compile、install 等任务；`meta-layer` 用来隔离芯片厂商、板级差异与产品配置，避免直接修改上游层造成无法升级。代价是概念和学习成本更高，适合多产品线、复杂依赖和长周期维护。

```bash
bitbake-layers show-layers
bitbake-layers create-layer ../meta-myboard
bitbake core-image-minimal
bitbake -c populate_sdk core-image-minimal
bitbake -e virtual/kernel | grep '^S='
```

一个 layer 至少包含 `conf/layer.conf`、板级 machine 配置、recipe 或 bbappend、补丁与许可声明。`BBFILE_PRIORITY` 决定冲突顺序，但优先级不是解决冲突的长期方案；多个层改同一文件时，应通过 append 和命名清晰的文件覆盖，并记录为什么需要。

| 层对象 | 作用 | 审查重点 |
| :--- | :--- | :--- |
| 芯片 BSP layer | SoC 内核、启动固件、基础驱动 | 许可、上游补丁与安全更新 |
| 板级 machine layer | 内存、分区、U-Boot、镜像布局 | 与产品硬件版本匹配 |
| 产品 distro layer | 包策略、systemd、OTA 与安全选项 | 不把调试开关带入量产 |
| 应用 recipe | 服务、配置和自启动 | 可复现、最小权限、依赖完整 |
| bbappend | 对现有 recipe 增补 | 不覆盖上游版本与许可信息 |

构建后要检查 license manifest、package manifest、rootfs 权限与 systemd 状态。SDK 应与目标 rootfs 的 ABI、glibc 和工具链一致；交叉编译应用时不要使用宿主 pkg-config 路径。Yocto 升级通常需要 `bitbake -S` 保存源树快照并评估层兼容。将产品配置与硬件层分开，才能在同一 SoC 基础上维护不同型号。

### 第 9 课 `【核心必学】` 分区表与动态分区算账：super.img、vendor、userdata 与 init_boot

分区容量不是随手在 `parted` 里拉大，而是由 Bootloader、Android 动态分区、A/B 槽位、文件系统元数据与未来升级余量共同决定。`super.img` 是动态分区元数据与逻辑分区的容器，`system`、`vendor`、`product` 等可在构建时分配到其中；`init_boot` 与 `vendor_boot` 是较新 Android 启动链中的独立角色，具体存在与否取决于目标版本和设备架构。

| 分区/对象 | 作用 | 算账注意 |
| :--- | :--- | :--- |
| `boot`/`init_boot` | 内核、ramdisk 或初始化资源 | 压缩方式、AVB 与版本 |
| `vendor_boot` | 供应商 boot 模块、DTB 片段 | 设备类型与供应商接口要求 |
| `super.img` | 动态逻辑分区容器 | metadata 开销、slot 与最大逻辑分区 |
| `vendor`/`system`/`product` | Android 只读系统镜像 | 压缩/erofs、对齐与 ext4 选择 |
| `userdata` | 可写用户数据 | FBE、预留空间、满盘与恢复 |
| `misc`/persist | 启动控制与设备持久数据 | 不能随手清空，需确认用途与备份 |

```bash
lpunpack super.img unpacked/
lpmake --metadata-size 65536 --super-name super \
  --metadata-slots 2 --device super:8589934592 \
  --group main:4294967296 --partition system:readonly:1073741824:main \
  --output build/super.img
```

`lpmake` 参数字节数只是示例，必须用本机 `lpmake --help` 与目标分区表重新计算。先用只读方式解析现有镜像，记录 metadata slots、group 上限、每槽大小与压缩后镜像；不要把未压缩构建大小简单相加，也不要假设 metadata 为零开销。A/B 槽位会增加系统占用的存储总量，`Virtual A/B` 则在首次更新时使用 `COW` 临时空间。

容量验收至少做三种最坏情况：出厂镜像最大包、增量/整包 OTA 同时存在、userdata 接近满盘。若只剩很小余量，OTA 下载和解包可能失败；若随便扩大 `super` 又没有留出 userdata，用户首次使用就会空间不足。分区变更需要更新 GPT/设备树、构建配置、烧录工装与升级策略，属于跨团队契约，不应只在开发板手工操作。

### 第 10 课 `【核心必学】` 新建 Android 产品目录：device、BoardConfig.mk、device.mk 与 soong_namespace

Android 产品移植应创建独立 `device/<vendor>/<board>/` 目录，用继承和变量覆盖参考产品，而不是修改公共 AOSP 或芯片公板文件。常见入口包括 `AndroidProducts.mk`、`<product>.mk`、`BoardConfig.mk`、`device.mk`、`vendorsetup.sh`（如适用）和被产品包含的 app/overlay/service。不同 Android 版本 Soong/Kati 迁移会改变最佳写法，必须对照本分支现有产品。

| 文件 | 常见职责 | 审查点 |
| :--- | :--- | :--- |
| `AndroidProducts.mk` | 注册产品 makefile | 名称唯一、继承链清晰 |
| `<product>.mk` | `PRODUCT_NAME/DEVICE/MANUFACTURER` | 不把测试型号带入正式构建 |
| `BoardConfig.mk` | 内核、分区、架构、AVB、SELinux 等板级变量 | 与 SoC 和分区表一致 |
| `device.mk` | 软件包、预置应用、文件复制与权限 | 依赖完整、最小系统 |
| `soong_namespace` | 声明 Soong 命名空间以隔离模块可见性 | 防止全源码树意外重名冲突 |

```text
device/example/sealboard/
  AndroidProducts.mk
  sealboard.mk
  BoardConfig.mk
  device.mk
  soong_namespace
  init/
  sepolicy/
  overlays/
```

`soong_namespace {}` 文件可放在产品目录，使该目录模块在独立命名空间解析；它不意味着可以随意跨命名空间引用公共模块，仍需处理 allowlist 与可见性。产品命名空间、模块名和 `PRODUCT_PACKAGES` 应保持稳定，避免仅有大小写或后缀不同导致发布物混淆。

新建产品后先跑“最小可识别构建”：`lunch` 是否列出目标、`m` 是否找到 product、模块是否被错误导入，再逐步启用外设与安全配置。每次产品差异只改自有目录或明确维护的 overlay；对公共代码修复应走可升级补丁栈。最后保存 `out/target/product/<board>/` 的配置摘要、分区镜像、符号和验证记录，作为后续 OTA 与复现的基线。

### 第 11 课 `【核心必学】` 外设板级移植（上）：显示、触摸与按键

显示链通常跨越内核 DRM/面板驱动、设备树、Bootloader 启动 Logo、SurfaceFlinger/Composer 与 Android 的显示密度/旋转配置。LCD、MIPI-DSI、eDP 或并行 DPI 的时序、lane、电压、背光、复位与引脚必须来自硬件规格和原理图。能亮屏不等于显示稳定，还要验证冷启、休眠唤醒、热插拔与异常恢复。

| 对象 | 设备树/驱动重点 | Android/用户态重点 |
| :--- | :--- | :--- |
| LCD/MIPI-DSI | 时钟、lane、init sequence、供电与复位 | 分辨率、刷新率、HWC/Composer |
| eDP/DPI | link、色深、时序与连接器 | 缩放、旋转和密度配置 |
| 背光 | PWM/电流控制与默认亮度 | 低亮不闪、权限与省电策略 |
| 触摸 | I2C/SPI 地址、复位、中断、固件加载 | 坐标方向、触控手势与熄屏行为 |
| 按键/旋转 | GPIO 极性、中断、ADC 阈值 | KeyLayout、旋转矩阵、组合键 |

```text
display@0 {
  compatible = "vendor,panel-example";
  reset-gpios = <&gpio 12 0>;
  enable-gpios = <&gpio 13 0>;
  backlight = <&backlight>;
  port { panel_in: endpoint { remote-endpoint = <&mipi_out>; }; };
};
```

设备树片段仅表示连接关系，节点名、GPIO 极性与 panel timing 必须按原理图和驱动绑定文档填写。显示问题先确认背光、供电与串口 DRM 日志，再判断是面板序列、链路或上层合成。旋转若只改应用坐标而忽略触摸矩阵和截图方向，会出现“画面正了、触摸歪了”的半修复。

测试矩阵覆盖多亮度、冷启动、熄屏唤醒、频繁开关和低温/高温。若修改 Bootloader 开机 Logo，要与显示驱动早期时序匹配；若启用低功耗模式，要验证 panel suspend/resume 没有花屏或背光残留。把最终的分辨率、密度、旋转、触摸固件版本与显示测试记录纳入产品配置，不要只保存在工程师个人脚本里。

### 第 12 课 `【核心必学】` 外设板级移植（下）：Wi-Fi/蓝牙、音频与传感器

无线与音频往往同时依赖芯片、固件、总线、时钟、电源序列和 HAL。Wi-Fi/蓝牙可能走 SDIO、USB、UART 或组合模块；Linux 需要驱动、固件与 `udev`/服务，Android 还需要 HAL、权限、功能配置与接口兼容。仅看到 `ifconfig` 有网卡，不代表蓝牙、低功耗与生产 MAC 写入都完成。

| 外设 | 低层检查 | 上层检查 |
| :--- | :--- | :--- |
| Wi-Fi | SDIO/USB 枚举、固件、NVRAM 与供电 | wpa_supplicant/HAL、扫描连接、休眠恢复 |
| 蓝牙 | UART/SDIO、波特率、固件下载与时钟 | HAL 服务、配对、音频路由和权限 |
| 音频 | Codec/DSP、I2S/TDM、时钟、DAPM 路由 | 通路选择、音量、双麦、回声与录制 |
| 传感器 | I2C/SPI 地址、中断、电源与校准 | HAL、采样率、批处理与权限 |
| USB/网络 | 控制器、PHY、模式与供电 | 网络配置、Tethering 与安全策略 |

```text
sound {
  compatible = "vendor,audio-card";
  model = "board-codec";
  audio-routing = "Headphone", "HP", "Mic", "MIC1";
};
sensor@48 {
  compatible = "vendor,light-sensor";
  reg = <0x48>;
  interrupts-extended = <&gpio 41 1>;
};
```

设备树/ACPI 资源必须来自真实原理图；Wi-Fi 天线、射频法规功率和 MAC 地址属于产品管理，不能把测试值写入量产。音频要分别验证扬声器、耳机、麦克风、通话/录音和低延迟通路，并用回环或声学测试确认没有串音。传感器需验证方向、单位、校准和熄屏行为。

无线测试包括弱信号、重启恢复、休眠唤醒、固件加载失败与 OTA 后台升级时的网络稳定性。音频测试包括拔插检测、通路切换噪声与省电。所有专有固件和 NVRAM 文件都要有许可、版本和签名校验策略，不能从不明来源复制。

量产前还应做法规与数据流检查：不同国家/地区对 Wi-Fi 信道、发射功率、蓝牙与录音提示有不同要求，驱动测试报告只能证明硬件链路，不等于产品已获得销售许可。传感器和音频会影响隐私权限说明，系统应只向获授权的应用暴露必要数据。无线 MAC、序列号与校准数据由工厂受控写入，测试用固定地址不得复制到整批设备。对同一硬件批次至少抽测高速总线压力、休眠唤醒数百次、并发 Wi-Fi 下载与录音、蓝牙重连以及固件恢复；把失败设备、固件版本和板号关联，才能判断问题来自驱动、供电还是天线设计。

### 第 13 课 `【核心必学】` init.rc、ueventd.rc、fstab 与“假死 / 进不去桌面”排障

从内核进入 Android 后，`init` 负责解析 rc、挂载分区、创建设备节点、设置属性并启动服务。`fstab` 定义块设备与挂载选项，`ueventd.rc` 定义设备节点权限，`.rc` 定义服务/触发器/权限。文件系统、SELinux 与属性上下文任何一处错误，都可能让系统停在开机动画或反复重启。

```text
# init.<board>.rc（结构示例）
on early-boot
    chown system system /dev/board_watchdog
    chmod 0660 /dev/board_watchdog

service vendor.example-bridge /vendor/bin/example-bridge
    class late_start
    user system
    group system
    disabled

on property:sys.boot_completed=1
    start vendor.example-bridge
```

`fstab` 中只应声明真实设备与受支持的文件系统，`formattable` 等标志必须符合产品数据策略；`ueventd.rc` 不应为了方便给全局读写权限。rc 中服务不能使用调试后门账号或明文凭据。变动后核对 `selinux` 上下文、能力、可执行文件位和动态库依赖，再观察服务状态。

| 现象 | 优先证据 | 常见根因 |
| :--- | :--- | :--- |
| 内核起、Android 重启循环 | `last_kmsg`/pstore、early logcat | fstab 挂载失败、关键服务退出 |
| 卡在开机动画 | `logcat` 搜 `Fatal`/`avc`、系统服务异常 | HAL、传感器、SurfaceFlinger 未就绪 |
| 服务取不到设备 | `ls -lZ /dev`、`ueventd` 日志 | 节点名/权限/SELinux 不匹配 |
| 数据分区异常 | `mount`、`fsck`/恢复日志 | 分区表、文件系统和加密状态不一致 |

排障不要一上来 `setenforce 0` 或删除服务。先让内核与分区正常、再确保 `/vendor` 与 `/system` 正确挂载、然后逐个检查 rc 服务与属性。串口、pstore、早期 logcat、`dmesg` 与 `/proc` 证据比“再刷一次试试”有效。

### 第 14 课 `【核心必学】` 互动实验室：分区容量与文件系统/OTA 选型

固件架构决策需要算账而非凭感觉。`super.img`、A/B 槽、Virtual A/B 的 COW 临时空间和 userdata 共享同一块闪存；只读底座也要考虑压缩、metadata、对齐与未来更新。选错文件系统或 OTA 模式，可能在下一次整包升级时才爆发空间与回滚问题。

<!-- WIDGET:rom_ota_lab -->

第一个标签页用于存储估算：选择 16/32/64/128 GB 闪存，输入只读系统镜像总大小，并选择非 A/B、传统 A/B 或 Virtual A/B。它会把镜像副本、更新临时空间、文件系统与安全余量分开展示，并估算剩余 userdata。容量是教学估算，真实项目必须再加入 vendor_boot、稀疏/压缩差异、工厂测试分区与厂商预留。

第二个标签页按场景给出文件系统与 OTA 组合建议：只读极速启动可考虑 `erofs` 或 `squashfs`；可写闪存关注 `f2fs` 与掉电测试；工业 Yocto 设备常比较 `RAUC`、`SWUpdate`、`Mender` 的 A/B、签名和回滚能力；商业 Android 商显评估 Virtual A/B、Mainline 更新余量；断电回滚要求必须和 Bootloader、状态记录、电源硬件一起验证。

> 安全红线：估算器不替代实测。OTA 包必须由发布密钥签名、通过 `HTTPS` 下载并校验 `SHA256`，防回滚策略与密钥一旦配置不当可能影响整批设备；不输入真实私钥，不提供绕过 `FRP`、熔断保护或容量限制的操作步骤。

演练结束后输出一页决策：目标介质、镜像集合、分区总账、OTA 临时空间、最坏情况剩余 userdata、文件系统组合、回滚路径和最需要实测的两个风险。答案是工程约束，不是“系统能编译”就通过。

工具结果要回到硬件验证：先用板卡真实 eMMC/UFS 容量和厂商保留空间校准，再依据实际压缩率修正镜像估算。若 `Virtual A/B` 快照空间在 90% userdata 使用时才失败，就应把下载缓存、解包文件和系统保留分区一起纳入预算，不应靠清用户数据掩盖。文件系统选项也不只看名称，要核对内核版本是否支持所选压缩算法、只读挂载是否可行、可写层是否落在加密分区以及恢复出厂后哪些数据应被清除。把最终选择、拒绝的方案和验证边界写进设计记录，后续升级时才能解释为什么不能随意替换。

## 阶段三：进阶——Project Treble、GSI、ROM 定制与瘦身优化（第 15–22 课）

### 第 15 课 `【核心必学】` Project Treble 与 GSI：VNDK、VINTF 与 compatibility_matrix

`Project Treble` 将 Android Framework/System 与 SoC/Vendor 实现通过稳定接口解耦，使系统升级不必每次都重做全部 vendor 代码。`GSI`（Generic System Image）是用于验证兼容性的通用系统镜像，不是“任何设备刷上就能量产”的万能包。它的价值是暴露 vendor 接口、VNDK、SELinux 和启动行为问题。

| 组件 | 作用 | 移植检查 |
| :--- | :--- | :--- |
| Vendor interface | system 与 vendor 之间稳定的 HAL/接口集合 | `device/vendor` manifest 与 framework manifest 匹配 |
| `VNDK` | 为 vendor 提供受控的库与 ABI | VNDK 版本、依赖清单与链接命名空间 |
| VINTF | 以 XML 描述 manifest、framework compatibility matrix | 匹配规则、条件与版本级别 |
| `compatibility_matrix` | 声明 framework 对 vendor 的要求 | `checkvintf` 通过，不手工删除冲突项 |
| GSI | 通用系统验证镜像 | 只能验证兼容/开发，不替代正式产品签名与认证 |

```xml
<!-- vendor manifest 结构示意，标签名/版本以目标 Android 为准 -->
<manifest version="1.0" type="device">
  <hal format="aidl">
    <name>android.hardware.power</name>
    <version>1-3</version>
  </hal>
</manifest>
```

调试时先收集 `dumpsys`/`vintf`、`logcat` 中接口缺失和 VNDK 相关错误，区分“实现缺失”“版本范围不匹配”“清单未包含”与“SELinux 拒绝”。不要为了让检查通过把整个 compatibility matrix 改成 `optional` 或删除 HAL 声明；应实现接口或选择目标 Android 支持的兼容级别。GSI 测试要记录系统镜像版本、vendor 镜像哈希、设备型号和失败接口，形成可重放矩阵。

升级设计还要考虑 `init_boot`、`boot`、`vendor_boot` 与 system 的边界：更新 System 时不能悄悄依赖 new vendor 才有的 API；供应商分区必须满足已发布兼容矩阵。把边界规则加入 CI，升级大版本前先用 VTS/GSI 做早期信号，而不是等量产 OTA 才发现 HAL 结构不匹配。

### 第 16 课 `【核心必学】` APEX 与 Mainline：module_sdk 和可更新系统组件

`APEX` 把部分系统模块打包成带版本、清单和签名的容器，让模块可通过 Mainline 机制独立更新，而不必每次发布整机 system 镜像。它改变了传统“所有系统组件都跟大版本走”的发布节奏，也带来版本兼容、依赖、权限和紧急回滚的新责任。

| 概念 | 含义 | 工程影响 |
| :--- | :--- | :--- |
| APEX | Android 可安装/更新的系统模块格式 | 需检查签名、版本、依赖和挂载 |
| Mainline | 通过 Google/厂商渠道更新部分系统组件的机制 | 企业设备要管理更新策略与兼容验证 |
| `module_sdk` | APEX 对模块 SDK 版本的声明/依赖 | SDK 版本不能超出目标平台支持 |
| `art_apex` | ART 运行时相关的模块化载体示例 | 更新会影响启动、dexopt 与系统服务 |
| 系统回滚 | 模块更新失败后的兼容保护 | 需与 boot、slot 和版本策略协同 |

```json
{
  "apex_manifest": {
    "name": "com.example.system.module",
    "version": 1,
    "min_sdk_version": 30
  }
}
```

示例仅说明 manifest 的核心概念，真实 `apex_manifest.pb`/JSON 生成方式、`module_sdk` 字段和签名流程由目标 AOSP 构建系统决定。不要用调试密钥给可独立更新的 APEX 签名；发布证书应有清晰轮换策略并与整机 OTA 密钥体系隔离。

验证至少覆盖：目标版本支持所需 `module_sdk`；升级/降级被正确拒绝或回退；升级后开机、ART、权限、SELinux 与依赖服务正常；离线设备与锁屏状态下更新策略符合产品预期；企业 `Device Owner` 对更新渠道的控制有文档。自有模块若加入 Mainline，必须承诺兼容窗口和 CVE 响应，不能把“可独立更新”当成无需回归。

构建归档时应记录 APEX 的名称、版本、签名证书指纹、目标系统 SDK 与依赖关系；OTA 演练要覆盖模块更新成功后旧版本是否仍被引用、失败时如何回退、系统与 vendor 组合是否仍满足兼容矩阵。带企业管理的设备要明确员工能否手动暂停更新、哪些安全更新不可延后、离线设备如何缓存与验证。不要从互联网下载来路不明的 APK/APEX 放入系统镜像，也不要把开发者证书或调试签名当成正式发布身份。模块化不是减少测试，而是把原来一次整机验证拆成模块、平台与组合矩阵，必须用证据证明边界。

### 第 17 课 `【核心必学】` 驱动合规 SELinux：avc: denied 最小放行、file_contexts 与 property_contexts

SELinux 是强制访问控制，不是普通文件权限的重复。真正的驱动合规需要把设备节点、库、服务、属性和域转换关系设计清楚，再以最小 `allow`、类型强制和 neverallow 约束实现。把策略设为 Permissive 或写一条宽泛允许规则，可能让设备“能开机”，但会把攻击面和数据访问边界一起放开。

```text
# 日志示例
avc: denied { read write } for comm="example_hal" name="example_dev"
scontext=u:r:example_hal:s0 tcontext=u:r:device:s0 tclass=chr_file

# 原则：先修正类型/上下文或服务域；确需能力时只加最小权限并附理由
# allow example_hal device:chr_file { read write };
```

`file_contexts` 给设备节点或文件分配 SELinux 类型，`property_contexts` 给属性前缀分配类型，服务域通过 `init` 与服务声明进入。`avc: denied` 只是线索：先确认路径、上下文、调用者域和是否由错误命名空间导致；不要直接从日志复制整行生成宽泛规则。`audit2allow` 可作为辅助，但输出必须人工审查并与 `neverallow` 校验。

| 问题 | 正确方向 | 禁止捷径 |
| :--- | :--- | :--- |
| 节点上下文错误 | 修 file_contexts/ueventd 后重新打标 | `chmod 777` 掩盖权限 |
| 属性访问被拒 | 定义正确 property type 并限制读写 | 允许所有域读写所有属性 |
| 服务无法启动 | 声明域、入口和最小依赖 | 让 init 永久执行未受控脚本 |
| 设备节点名不稳定 | 在驱动/udev/ueventd 层固定命名 | 策略里使用宽泛通配 |

每次策略修改都跑编译、`sepolicy` 检查、VTS/CTS 相关项与开机回归；在 Android 上观察 `logcat`、`dmesg` 与 `audit`。不要引用来源不明的策略库，不要给外部调试应用域权限。上线前把关键域、设备和属性映射写成可维护表，SELinux 报错才会从“玄学”变成可定位的接口问题。

### 第 18 课 `【核心必学】` ROM 定制三件套：预置 APK、priv-app 权限与 RRO/Launcher3

预置应用不是把 APK 拷进 `/system` 就结束。普通应用、特权应用和可卸载更新有不同路径与权限规则；Android 还会检查 `privapp-permissions`、签名与分区依赖。`RRO` 通过运行时资源覆盖修改主题、字符串、配置或行为，`Launcher3` 可作为默认桌面或其配置/覆盖目标，但产品不能无审查地把第三方 APK 和任意 overlay 塞入系统镜像。

| 预置方式 | 常见位置 | 权限/升级要点 |
| :--- | :--- | :--- |
| 普通预置 | `/system` 或产品定义的只读分区 | 权限按普通 app 管理，通常不可直接卸载 |
| `priv-app` | `/system/priv-app/<App>/` | 特权权限必须声明在白名单 XML 并核对签名 |
| 可卸载预置 | product/system_ext 或产品策略 | 仅对符合规则的应用生效，恢复出厂行为需测试 |
| RRO | vendor/product overlay 包 | 目标包名、资源键、优先级和签名必须匹配 |
| Launcher3/默认桌面 | system/product | 默认 Intent、权限、快捷方式与用户切换 |

```xml
<!-- privapp-permissions-example.xml 结构示例 -->
<permissions>
  <privapp-permissions package="com.example.systembridge">
    <permission name="android.permission.CONTROL_DISPLAY_BRIGHTNESS"/>
  </privapp-permissions>
</permissions>
```

上面的 XML 必须在产品 `PRODUCT_PACKAGES` 和文件拷贝规则中注册，且只列出应用真正使用、系统允许授予的权限。新 Android 版本对白名单、`privapp-permissions` 和可卸载规则有额外检查，应参照本分支示例。不要把平台签名私钥或调试签名 APK 当量产特权应用。

验证时检查冷启包是否存在、默认 Launcher 是否生效、首次开机语言/时区、RRO 是否覆盖正确资源、权限是否过多、系统升级后 overlay 是否失效。预置包必须有来源、许可证、更新通道和 CVE 责任人。若产品不需要某个应用，优先不编入而不是进入系统后再硬删，以免依赖断裂。

### 第 19 课 `【核心必学】` 开机 Logo、bootanimation.zip、默认语言时区与 Kiosk / MDM / Device Owner

品牌定制分为 Bootloader 早期 Logo、内核/早期显示、Android 开机动画和系统 UI 默认配置。每一层加载时机、图片格式和权限不同；画面能显示不代表切换无闪烁。`bootanimation.zip` 由 `desc.txt` 与图片序列组成，常用无压缩存储避免早期解码压力，具体帧率、分区和格式仍要按设备版本验证。

```text
bootanimation.zip
  desc.txt
  part0/
    frame_0001.png
  part1/
    frame_0001.png

desc.txt 示例：
1080 2400 30
p 0 0 part0
p 1 0 part1
```

打包前确认目标 Android 读取路径、`media` 权限、分辨率与开机阶段；更换动画后测试首次开机、OTA 后开机、低电量与异常重启。开机 Logo 不能包含误导性安全标识或未授权商标。默认语言、时区、字体和显示密度应放在产品配置或受控 overlay，而不是第一次启动后靠人工设置。

`Kiosk`、`MDM` 与 `Device Owner` 是行业设备管理能力。`Device Owner` 由设备所有者管理策略，例如锁定应用、配置 Wi-Fi、禁用未授权账号或限制安装；配置必须在设备拥有者同意与合法资产前提下，通过官方管理方式设置。不能用它伪装成绕过用户权益、隐藏内置包或规避商店规则的机制。

验收包括：开机各阶段视觉衔接、旋转/分辨率、动画文件损坏时的回退、默认语言时区、管理策略撤销与企业数据清除。为量产保留一个可恢复的管理员配置通道，但绝不能内置通用后门账号或明文口令；企业部署需要文档、离职设备和恢复出厂流程。

品牌与行业配置还应与运行状态对应：开发/工厂模式可以用受控资源覆盖，量产后关闭测试提示与调试面板；关机充电动画、低电量动画、多屏显示和首次设置流程都要逐一验证。默认语言与 RRO 修改不能破坏无障碍语义、文字截断或 RTL 布局。`Device Owner` 设备在资产转移、员工离职、保修返修和恢复出厂时需要有明确的数据清除与重新注册步骤；管理平台应记录策略下发时间、版本和结果，避免设备离线后永远残留旧限制。不要把 kiosk 当成防拆机或绕过用户权利的机制，物理安全、系统安全和合规流程各有边界。

### 第 20 课 `【核心必学】` ROM 极限裁剪瘦身：trim、strip、dexopt 与无用包取舍

裁剪的目标是减少攻击面、启动时间、存储与更新体积，而不是把镜像压到数字最小。应先测量每个模块的依赖、启动必要性、隐私合规和使用频率，再用构建配置排除不需要的包。直接删除已编入镜像的文件或删掉被服务依赖的 APK，往往会在首次开机或 OTA 验证时才暴露。

```bash
# 仅在副本上审计符号与体积，不直接修改已发布产物
find out/target/product/board/system -type f -name '*.so' -printf '%s %p\n' | sort -nr | head
file out/target/product/board/system/bin/example
readelf -d out/target/product/board/system/lib64/libexample.so
# 构建工具链中可使用 target strip 配置，具体工具名按 ABI 选择
aarch64-linux-gnu-strip --strip-unneeded build/lib/libexample.so
```

`strip` 可移除调试符号和不必要的符号表，但会降低现场定位能力，应把符号、mapping 和调试包单独归档并限制访问。`dexopt`/`dexpreopt` 要平衡首次启动与镜像占用，不能把未经验证的预编译结果带入不匹配的硬件或系统版本。`art_apex` 与系统 ART 相关，裁剪时应观察运行时和模块依赖。

移除 GMS、电话、NFC、相机或资源包前，必须确认产品类型、地区合规、用户预期、系统服务和 CTS/GTS 需求；不是所有“用不到”的包都可以删。ROM 的许可证、字体、图标和第三方 SDK 也要随着裁剪更新，不能遗留文件或违反复用条款。每次裁剪输出体积差、启动差、权限/SDK 变化和回归结果，以数据支撑取舍。

裁剪报告要区分镜像文件大小、压缩后大小和运行时内存占用，避免删掉一个预编译缓存后首次启动重新生成，反而拖慢体验。对每个移除项记录产品决策、依赖图和回退方法；若出现隐藏调用，应通过日志和静态依赖定位，而不是把相关配置一并关掉。安全补丁升级可能重新引入被裁剪模块或改变依赖，每次大版本合并后都应重跑裁剪差异。若合规或区域要求必须保留某组件，应接受相应体积，而不是用空壳 APK 或假标记让检测“以为存在”。

### 第 21 课 `【核心必学】` 冷启动与低内存优化：boot time、initcall_debug、dexopt、zram、lmkd 与 PSI

启动优化先建立可重复测量：同一硬件、同一温度与电源状态，记录 Bootloader、内核、init、系统服务、Launcher 到可交互的时间。`boot time` 不是单个数字；要说明起点和终点，例如从复位释放到 `sys.boot_completed`，还是到首帧可交互。没有一致口径，优化数字没有意义。

```bash
# 测试 build 可用，不要在生产 user 设备上长期保留调试参数
adb shell dmesg | grep -i 'initcall' | sort -k7 -n
adb shell getprop sys.boot_completed
adb shell dumpsys meminfo
adb shell cat /proc/pressure/memory
adb shell getprop | grep -E 'zram|swapsize|lmk'
```

`initcall_debug` 会打印内核初始化耗时，但会改变时序并增加日志，应只用于调试构建。`dexopt` 与 `dexpreopt` 影响首次开机和后续更新，不要用跳过安全校验的方式缩短启动。`zram` 为压缩交换，设置过小无帮助、过大浪费内存和 CPU；`lmkd` 与 `PSI` 反映内存压力与进程回收，必须结合真实用户负载而不是只看平均内存。

优化按影响排序：先减少无效启动服务、阻塞等待和重复 dexopt，再调内存策略，最后才考虑 kernel/config 激进选项。每次改动保存启动轨迹、CPU/内存曲线和回归结果，验证休眠唤醒和 OTA 后冷启动不退化。不要通过隐藏崩溃、无限重启服务或删除安全校验“变快”。

优化报告应同时记录 `boot time` 的分段基线、测试温度、是否清空 dex 缓存、是否连接电源/网络和用户数据规模。建议用 `bootchart` 或 Perfetto 看启动阶段，用内存曲线和 `PSI` 看持续压力，用 `lmkd` 日志观察误杀与抖动。调整 `zram` 或后台服务后要验证相机、多媒体、OTA 与低内存场景，而不是只测桌面空闲。若优化需要关闭安全验证、跳过 dexopt 或把关键进程放入不受控白名单，应判定为不合格方案；真正可持续的收益通常来自减少阻塞启动工作、消除重复初始化、合理预编译与按需加载。

### 第 22 课 `【核心必学】` 恢复出厂、分区保护与防砖：BCB、misc、persist、factory reset、wipe 与 FRP

`BCB`（Bootloader Control Block）是 Bootloader 与 recovery/update 系统之间的命令传递区域之一，传统 Android 常通过 `misc` 分区保存 bootloader message；不同芯片和启动方案可能使用不同实现。`persist` 通常保存设备校准、传感器、无线或工厂数据，不能把它当普通缓存随意擦除。`factory reset`/`wipe` 会清除用户数据与配置，必须只在设备所有者授权和明确测试场景执行。

| 对象 | 作用 | 误操作风险 |
| :--- | :--- | :--- |
| `BCB`/`misc` | 引导到 recovery、OTA、wipe 等控制消息 | 错误状态可能循环启动或误触恢复流程 |
| `persist` | 校准、传感器/无线等持久数据 | 误清后可能失去工厂校准 |
| `userdata` | 用户数据、应用数据库 | 清空不可恢复；必须确认备份与同意 |
| OTA metadata | payload、slot、签名、回滚状态 | 版本/签名不匹配可能无法启动 |
| `FRP` | 设备丢失/重置后的防未经授权使用机制 | 仅支持合法所有权与官方恢复流程 |

`FRP`（Factory Reset Protection）不应被当作可以绕过的障碍。工程人员在自有测试设备上遇到出厂重置后的所有权校验，应使用合法账号、官方解锁/恢复流程或由设备所有者授权的管理平台处理；教程不提供隐藏绕过、改分区或刷第三方工具规避保护的步骤。若企业设备需要统一管理，应在采购与部署阶段设计合法 MDM、资产回收和工厂重置流程。

防砖不只靠 recovery：保留可恢复 Bootloader、校验分区表、保护 `persist`、避免误用 efuse、在 OTA 中验证签名与防回滚、让 recovery 有独立可验证的恢复镜像。出厂前演练断电、错误包、槽位切换失败与恢复出厂，确认每个状态都有可解释的故障提示和授权恢复路径。

BCB、misc 与 recovery 命令的状态机必须按具体 Bootloader 实现验证，不能把其他芯片的字节布局或命令码直接照搬。测试恢复出厂时使用专用测试机并明确确认授权，不连接生产账号或重要数据；清空 userdata 前检查备份、加密密钥和恢复包，清空后确认无法通过残留缓存恢复数据。`persist` 与校准分区应有受控备份、校验和维修签字流程，不能为了“干净刷机”一并擦除。若设备触发 FRP，应让合法所有者通过官方账号或授权管理平台处理，记录资产编号与操作，不采用隐藏调试入口绕过所有权验证。

## 阶段四：深入——Android 与 Linux 双栈 OTA 升级、签名与安全（第 23–32 课）

### 第 23 课 `【进阶精通】` Android 整包 OTA vs 差分增量 OTA：块级、文件级与 target_files

整包 OTA 提供完整可校验镜像，适合跨大版本、修复损坏分区、首次出厂升级和容灾；差分 OTA 只下发差异，适合小版本节省 CDN 流量与下载时间。差分不是无条件更快：它依赖基线版本、文件系统/块布局、工具链和签名信息，基线不匹配时必须回退到整包。

| 类型 | 优点 | 限制 | 适用场景 |
| :--- | :--- | :--- | :--- |
| 整包 | 逻辑简单、可独立恢复、审核清晰 | 体积大、下载慢 | 大版本、跨分支、修砖 |
| 块级增量 | 不依赖文件内容解析，适合镜像块 | 对分区变化和构建差异敏感 | 同分支小修复 |
| 文件级增量 | 可利用文件差异，节省特定变更 | 需要完整目标文件与严格校验 | 文件改动可控的版本 |
| `target_files` | 生成 OTA 的基线材料包 | 包含敏感构建/符号材料，需受控 | 发行版本构建与差分生成 |

```bash
# 路径、参数和工具位置因 Android 版本而异，先看当前分支 --help
ls out/dist/*target_files*.zip
"$ANDROID_BUILD_TOP/build/make/tools/releasetools/ota_from_target_files" --help
sha256sum out/dist/*target_files*.zip
```

每个 OTA 记录源版本、目标版本、设备产品名、分区布局、payload 哈希、签名证书与适用条件。差分包必须由同一受控基线和相同安全 patch 等级生成，不能拿不同厂商修改或测试签名包当作可升级基线。发布系统保存整包兜底，客户端下载前检查空间与电量，下载后校验签名和哈希，写入失败保留原因。

`target_files` 常含未压缩系统文件、符号、密钥配置或构建元数据，不能公开到 CDN。应限制权限并归档，只发布经过签名、脱敏与校验的 OTA 包。训练和面试中能解释整包/差分取舍，比记住某个命令参数更重要。

OTA 发布矩阵应至少覆盖同版本整包、最近两个可升级基线到当前版本、跳过版本、损坏缓存和下载中断。差分包生成后先在隔离测试网验证目标镜像哈希，再在授权设备执行升级与回滚；若客户端发现基线不匹配、空间不足或签名错误，应明确停止或切换整包，而不是忽略错误继续写分区。服务端保留不可变版本、签名清单和撤销状态，日志只记录构建号、设备型号和错误码，不采集与排障无关的用户数据。只有把“能生成差分包”和“能在所有允许基线安全升级/回退”都验证，OTA 矩阵才算完整。

### 第 24 课 `【进阶精通】` 现代 A/B 与 Virtual A/B：payload.bin、COW 与 brillo_update_payload

传统 A/B 有两个完整槽位，系统在非活动槽写入新镜像，成功后切换；它简单可靠，但占用接近两套只读系统空间。`Virtual A/B` 通过 `payload.bin` 和动态分区/快照机制在更新期间使用 `COW`（copy-on-write）保存被修改块，从而减少常驻双份空间占用，同时保持首次启动可回滚。

| 组成 | 传统 A/B | Virtual A/B |
| :--- | :--- | :--- |
| 持久系统空间 | 两套 slot 镜像 | 一套基础镜像 + 动态分区 |
| 更新临时空间 | 另一 slot | `COW` 快照与合并过程 |
| 更新载荷 | 镜像/OTA | `payload.bin`、metadata/properties |
| 失败恢复 | 切回旧 slot | 保留快照/旧状态并按状态机回退 |
| 空间风险 | 系统总空间固定增大 | 首次合并前 COW、userdata、下载包同时占空间 |

`payload.bin` 是 update_engine 使用的更新载荷，`payload_properties.txt` 描述元数据、大小与哈希等信息；具体字段由生成工具和版本决定。`brillo_update_payload` 是 AOSP 工具链中的脚本/工具入口，可用于 payload 的属性、哈希或签名相关流程，但不同分支参数可能变化，执行前应查看当前分支帮助，不能照抄旧博客。

```bash
PAYLOAD_TOOL="$ANDROID_BUILD_TOP/system/update_engine/scripts/brillo_update_payload"
"$PAYLOAD_TOOL" --help
"$PAYLOAD_TOOL" properties --help
sha256sum payload.bin payload_properties.txt
```

更新包必须由发布密钥签名，服务端通过 `HTTPS` 提供，客户端校验签名、设备产品、当前版本和防回滚索引。测试覆盖：低电量、断网、下载中断、COW 空间不足、重启后继续、首次启动失败、槽位切换与回滚。`Virtual A/B` 不是“没有临时空间”，容量计算必须把下载、解包、快照与 userdata 峰值一起考虑；正式启用前核对目标 Android 版本和设备分区支持。

### 第 25 课 `【进阶精通】` update_engine 状态机、错误码与 fastbootd / sideload 救援

`update_engine` 负责下载、校验、写槽、标记可启动、合并和回滚。它通常由系统服务驱动，与 Bootloader、misc/BCB、AVB、分区表协同；状态文件中的 `current_slot`、成功标记、错误码或 payload 进度是排障证据。不同 Android 版本的 service 名、状态路径和 D-Bus/日志字段不同，要用目标系统实际命令确认。

| 阶段 | 正常动作 | 失败时要查 |
| :--- | :--- | :--- |
| 下载/校验 | HTTPS、大小、哈希与签名 | 网络代理、证书、CDN 内容、签名版本 |
| 写入备槽/快照 | 分区空间、COW、写保护 | 磁盘满、分区表不匹配、坏块 |
| 标记启动 | Bootloader 成功槽与标志 | BCB/misc、AVB、slot 元数据 |
| 首次启动验证 | 关键服务与系统健康 | bootloop、init/SELinux、payload 兼容 |
| 合并/清理 | COW 合并与旧数据释放 | 电池、温度、掉电重启、空间回收 |

`fastbootd` 是用户空间的 fastboot 实现，常用于动态分区和逻辑分区操作；`sideload` 是通过 recovery/ADB 安装经签名 OTA 的路径。它们都是恢复工具，不是绕过设备认证或安装来源不明包的手段。执行前确认设备处于授权恢复模式、包与设备型号匹配、固件签名可信、电量与数据备份充足。

```text
# 仅作恢复流程示意，不在未知设备或未经授权的量产机执行
adb devices
adb reboot fastboot
fastboot devices
# 进入 fastbootd 后按官方文档核对逻辑分区与 slot；命令参数以设备/版本为准
```

救援时要先保留错误分支：是签名拒绝、版本不满足、空间不足、分区不存在，还是启动后系统服务失败。不要用“清空所有分区”作为首选。量产设备可能关闭调试口，恢复工具必须与工厂授权和售后流程一致；记录每次救援的镜像哈希与设备序列号，才能分析是包问题还是板级问题。

救援与 OTA 状态必须保留原始错误证据：下载源、HTTPS/证书、签名、目标槽、分区与剩余空间、错误码、尝试次数及启动后日志。若设备反复在成功标记前重启，先确认 Bootloader 是否按策略自动回退，再检查 userdata 是否与旧系统兼容；不要通过清空所有分区跳过根因。`sideload` 只接受设备信任的签名包，`fastbootd` 写入逻辑分区前需核对产品型号与槽位。任何解锁、关闭验证或清数据操作都必须由设备所有者授权并走官方流程；远程运维平台还应设置批次暂停、失败上限和人工复核，避免把单机恢复脚本扩散成整批风险。

### 第 26 课 `【进阶精通】` 嵌入式 Linux 工业级 OTA 四大方案：SWUpdate、RAUC、Mender 与 OSTree

Linux 设备没有统一 Android update_engine，需要根据离线现场、网络条件、A/B 槽、包格式、原子性、签名和运维平台选择。`SWUpdate`、`RAUC`、`Mender` 与 `OSTree` 都能实现可靠更新，但抽象层次和集成假设不同；选择时必须验证 Bootloader 与恢复槽位是否具备所需能力，而不是只看宣传表。

| 方案 | 核心思路 | 适合场景 | 必查风险 |
| :--- | :--- | :--- | :--- |
| `SWUpdate` | 基于描述文件/脚本的镜像安装代理 | 嵌入式 Linux、A/B 或 recovery 更新 | 描述文件、签名、依赖与回滚钩子 |
| `RAUC` | 双槽 bundle 更新，与 Bootloader 状态联动 | Yocto 工业网关、A/B 根文件系统 | slot 状态、bootloader backend、断电恢复 |
| `Mender` | 客户端 + 管理服务，支持 rootfs A/B 与制品 | 远程运维、设备群管理与回滚 | 设备身份、服务端、证书和通道 |
| `OSTree` | 内容寻址只读 deployments，原子切换 | 长期维护 Linux 系统、容器/桌面设备 | 提交签名、部署策略、存储与引导 |

RAUC 配置示例体现槽位与 bootloader backend 的概念：

```ini
[system]
compatible=vendor,industrial-gateway
bundle-formats=verity

[slot.rootfs.0]
device=/dev/example-root-a
type=ext4
bootname=A

[slot.rootfs.1]
device=/dev/example-root-b
type=ext4
bootname=B
```

真实 device 节点与 backend 必须匹配设备，不能直接使用示例。SWUpdate 的 `.swu` 包、RAUC `.raucb`、Mender artifact 或 OSTree commit 都应有签名和 SHA-256/内容校验；下载由 HTTPS，密钥/证书通过离线签名或受控 HSM，不在固件中硬编码私钥。测试包括空电/断电、坏包、签名错误、降级、槽位标记失败与恢复控制台。

### 第 27 课 `【进阶精通】` OTA 云端分发与防劫持：CDN、HTTPS、SHA256、canary/staged rollout 与熔断

安全 OTA 由“可信构建 → 签名 → 内容寻址分发 → 客户端验证 → 灰度 → 监控回滚”组成。只用 `HTTPS` 保护传输并不足够：服务端被攻陷或 CDN 配置错误仍可能下发恶意包。客户端要使用内置信任根或公钥验证签名，校验 `SHA256`、设备产品、版本和防回滚索引；服务端还要能撤销或暂停发布。

```json
{
  "product": "sealboard",
  "channel": "stable",
  "version": "2.4.0",
  "min_current_version": "2.0.0",
  "payload_sha256": "REPLACE_WITH_HEX",
  "signature_ref": "offline-release-key-2026",
  "rollout": 0.01
}
```

示例是发布清单概念，不是任何平台的万能格式；签名使用受控工具在离线或受保护环境中生成。CDN 只拿到公开产物、校验文件与公钥/证书链，拿不到私钥。下载通道使用 HTTPS，内容地址使用不可变版本名和哈希；当文件被替换、缓存污染或回滚时，清单签名与客户端策略应拒绝。

`canary` 或 `staged rollout` 可按设备批次、地区、电量与网络分阶段放量，但分流算法要有幂等、可撤回和观测能力。先 1% 以内小范围验证启动/升级成功，再扩大；每次放量有崩溃、启动失败、回滚率与下载失败阈值。出现异常先暂停新流量、标记故障包、保留旧版本并发布安全公告，不能只删除 CDN 文件就以为客户端不会重试。

OTA 服务端还要防重放、降级与元数据替换：清单包含产品、硬件版本范围、当前最低版本、目标版本、防回滚索引、payload 哈希与签名；同一设备重试应幂等，旧清单不能因为 CDN 缓存继续生效。签名验证失败、证书链不完整、内容与设备不匹配时应停止升级并记录不含敏感字段的诊断码。灰度系统支持按批次/地区/设备随机种子分流，确保同一设备阶段一致，同时允许立即暂停和撤回；回滚包需同样经过签名和测试。密钥可能泄露时，发布系统应能用新信任链和撤销策略阻断旧包，而不是依赖明文 token 或 CDN 地址保密。

### 第 28 课 `【进阶精通】` 正式发布密钥管理与 user 版调试入口收口

`test-keys` 只能用于开发，不是发布身份。量产固件要用受控的 release 密钥或经批准的托管签名体系，对 system、vendor、boot、OTA payload、APK 与动态模块分别建立信任边界。`sign_target_files_apks` 等发行工具通常位于 Android build releasetools，但不同版本路径/参数会变化；应查看当前分支的 `--help` 和签名文档。

```bash
# 仅作受控 CI 意识示例：私钥路径来自秘密管理，绝不写入脚本或仓库
source build/envsetup.sh
lunch sealboard-userrelease
m target-files-package
"$ANDROID_BUILD_TOP/build/make/tools/releasetools/ota_from_target_files" --help
```

密钥管理至少包括：生成于隔离环境；按用途分离 dev、staging、release；最少权限、双人审批、硬件/云密钥保护；离线备份与恢复演练；轮换、撤销与历史产物验证；CI 日志脱敏；员工或供应商离职后的权限回收。不要把口令、keystore、p12、服务账号 JSON 加入 Git，也不要把私钥复制到临时构建目录后忘记清理。

`user` 版本要关闭不必要的 root、adb 调试、串口 shell、测试网络和未授权 `Device Owner` 配置。调试口收口需要和生产线返修流程区分：售后可能需要受控授权诊断，但不能在量产固件内置通用后门账号或可预测口令。每个调试入口都要有权限、审计、生命周期与关闭条件。

验收时对构建产物做证书指纹与签名链核对，确认 OTA 只接受同产品与允许的签名；在干净用户设备上检查 `ro.debuggable`、`ro.secure`、adb/root、工厂工具和日志敏感信息（按目标版本实际属性）。密钥泄露演练包含停止发布、吊销/替代、受影响版本清单与用户通知，而不是临时换一把密钥继续推包。

密钥轮换要预先设计兼容：设备已信任哪些公钥/证书、是否支持多签名、新密钥何时在旧版本中生效、丢失后如何阻止恶意包、历史已安装版本能否继续验证。不要把发布密钥和调试密钥放在同一台联网 CI，也不要把签名服务账号当作普通开发账号。验证 user 版时应确认调试属性、测试 APK、工厂模式、日志级别与串口策略符合发布配置，同时保留由组织授权、可审计的售后恢复方式。密钥泄露处理与普通崩溃不同，需要先止损、保全日志、评估受影响设备，再按正式安全事件通知与修复。

### 第 29 课 `【进阶精通】` AVB、vbmeta、dm-verity 与 anti-rollback

Android Verified Boot（AVB）把 Bootloader、boot/vendor_boot、system/vendor 等启动与系统镜像通过签名链验证，`vbmeta` 携带哈希/元数据或描述符，`dm-verity` 为只读块设备提供完整性验证。`anti-rollback` 借助 rollback index 与设备安全存储阻止把已修复漏洞的旧版本降级；该索引一旦提升通常不可随意回退，必须在发布前评估。

| 机制 | 保护对象 | 失败后的动作 |
| :--- | :--- | :--- |
| AVB | boot、dtbo、vbmeta、只读分区链 | 拒绝启动/进入恢复或受限流程 |
| `vbmeta` | 签名、哈希、描述符与分区关联 | 校验镜像/描述符不一致 |
| `dm-verity` | 只读挂载块完整性 | 发现篡改块、系统拒绝或进入错误处理 |
| `anti-rollback` | 防旧版漏洞固件降级 | 安全版本不可被更低 rollback index 覆盖 |
| `rollback_index` | 版本安全状态计数 | 升级不可逆地提高，误操作可能无法降级 |

```bash
# 只读查看与验证，不在未知设备执行写入/烧录
avbtool info_image --image vbmeta.img
avbtool verify_image --image vbmeta.img
fastboot getvar current-slot
fastboot getvar unlocked
```

是否允许解锁、关闭验证、写入 vbmeta 由设备所有权与企业策略决定；量产机不应指导用户关闭 secure boot 绕安全保护。测试验证要包括：签名正确镜像、被篡改镜像、缺失分区、错误公钥、旧 rollback index、断电后重试。`anti-rollback` 误升的恢复可能只能依赖官方售后或更高兼容版本，不能事先不做 OTA 矩阵就用开发板随意熔断 efuse。

AVB 验证失败不一定是恶意篡改：分区表、签名公钥、描述符、`vbmeta` 链、rollback index 或物理坏块都可能造成错误。排障应先用只读工具核对 `vbmeta` 和镜像哈希，再检查设备槽位与锁定状态，不能直接解锁或关闭验证。`anti-rollback` 发布要把版本路线画清楚：安全等级只能在允许阶段提高，旧维修工装与恢复镜像也要更新到可信版本；OTA 灰度设备若回滚，必须回滚到 rollback index 允许且仍满足安全基线的版本。量产签核要保存 AVB 公钥指纹、vbmeta 描述、rollback 计划与恢复包，而不是只保存一个能启动的 boot 镜像。

### 第 30 课 `【进阶精通】` 硬件安全基线：FBE、KeyMint、StrongBox、secure boot 与 efuse 不可逆风险

文件加密、密钥服务和硬件根信任是量产基线。`FBE`（File-Based Encryption）让设备锁屏后按用户凭据和硬件密钥保护文件；`KeyMint` 是新版本 Android Keystore 的密钥管理组件，`StrongBox` 表示独立安全硬件实现能力。`secure boot` 从不可变根和签名链验证 Bootloader/内核/系统，`efuse` 可固化密钥哈希、禁用调试或安全状态，但一旦写入通常不可逆。

| 机制 | 主要目标 | 实施前提 |
| :--- | :--- | :--- |
| `FBE` | 锁屏与不同用户数据隔离加密 | 硬件密钥、文件加密策略、恢复与备份兼容 |
| `KeyMint` | 硬件/安全环境中的密钥操作 | HAL/驱动、认证密钥、策略与版本兼容 |
| `StrongBox` | 独立安全芯片/安全域保护密钥 | 设备支持、认证范围与性能退化评估 |
| `secure boot` | 防篡改启动链与未授权固件 | 可信根、签名、回退与恢复流程 |
| `efuse` | 固化身份、调试状态、密钥或安全配置 | 熔断前验证、工装授权、不可逆备份方案 |

`efuse` 是硬件熔丝/一次性可编程配置的统称，具体能力因芯片而异。不要把“可以之后再改”当作假设：写错密钥哈希、rollback、调试关闭或安全生命周期，可能让整批板永久无法启动/维修。任何烧写流程都要在少量授权样机验证、核对板型与工装版本、确认唯一 ID 来源、记录操作人和序列号，并保留未熔断备件。

安全功能会与开发效率冲突：开发板要保留恢复能力，量产板要通过受控工厂流程关闭调试；用户锁屏后密钥不可被后台服务绕过；生产日志不能打印密钥、证书口令或解密材料。验收时以公开的 Android/Linux 安全测试、设备状态和审计证据为准，不用“删掉密码弹窗”冒充安全。

硬件安全设计要从威胁模型出发：谁可能物理接触设备、是否企业资产、是否需要恢复锁定数据、密钥由谁托管、售后如何合法解锁。FBE 与 KeyMint 的实现要配合锁屏、锁屏失败次数、备份和恢复出厂流程，不能为了自动化测试保留万能解密口令。StrongBox 并非所有芯片都具备，产品需在能力声明、成本与用户体验间选择；secure boot 启用后也必须有签名的恢复包。efuse 工装应双人核对板号、公钥哈希和目标生命周期，任何调试关闭或安全状态提升都要先在报废备件上演练并登记，不可逆操作一旦错写无法通过常规刷机修复。

### 第 31 课 `【进阶精通】` 长期维护与安全响应：CVE、ASB、SPL patch 与 security patch 流程

量产发布后才进入最长周期。设备需要跟踪内核、Bootloader、驱动、System、APEX、第三方库和 SDK 的 `CVE`，把 Android `ASB`（月度安全公告）中的适用公告映射到本产品分支。`SPL patch`/`security patch` 是安全补丁等级的表示和交付链路，不同 Android 版本、厂商分支与公告日期的映射需要保存证据。

| 输入 | 处理 | 输出证据 |
| :--- | :--- | :--- |
| 月度 ASB/CVE | 判定受影响组件与可利用条件 | 影响分析、优先级和例外审批 |
| 上游安全提交 | 合入本地分支并解决冲突 | patch stack、提交哈希与回归记录 |
| OTA 发布 | 生成安全补丁版本与升级说明 | 目标版本、哈希、签名和回滚包 |
| 漏洞披露 | 评估远程/本地、用户数据与缓解 | 紧急发布、临时熔断和公告 |

```bash
# 只读审计示例：定位跟踪分支中的安全提交（命令因仓库结构而异）
git log --all --oneline --grep='CVE-2025'
git log --format='%H %s' --since='2025-01-01' -- security/
repo manifest -r -o manifest-snapshot.xml
```

安全补丁不能只看“日期变大”。要验证漏洞是否真的被修复、是否引入 ABI/SELinux/启动变化、是否需要 rebase vendor 补丁、是否影响 keymint、FBE、OTA 或认证。建立每月固定节奏：收集公告 → 自动映射 → 安全负责人分级 → 变更构建 → 测试 → 签名灰度 → 发布与回写状态。紧急 CVE 可以有临时配置缓解，但必须标明临时性质与最终修复。

漏洞管理要保留“为什么修、为什么不修、何时修”的记录。对不能立即合入的高危公告，应说明暴露面、是否需要用户交互、是否能远程利用、临时缓解和最终补丁日期；不能因为测试套件没报错就忽略。维护分支合并安全提交后，应重新构建 release 签名固件，在生产级设备做启动、外设、FBE、OTA 和 anti-rollback 回归，再通过 CDN 灰度发布。面向用户的 changelog 应区分安全与非安全变更，但不泄露未披露利用细节。给客户交付时附上目标版本、`security patch` 级别、支持的 CVE、受限功能和补丁周期，使漏洞响应成为可审计服务。

### 第 32 课 `【进阶精通】` 合规与商用认证：CTS、VTS、GTS、STS 与 MADA/EDLA 边界

认证不是“跑完一个套件”就永久有效。`CTS` 检查 Android API/框架行为兼容，`VTS` 重点验证 vendor/内核 HIDL/AIDL 等接口，`GTS` 面向 Google 服务/生态兼容，`STS` 关注安全测试；另有各芯片、运营商和地区要求。`MADA` 与 `EDLA` 是 Android 商业设备/Google 生态相关的授权与准入路径，适用资格、协议和认证清单会变化，必须以 Google、芯片厂商与目标市场最新官方规则为准。

| 套件/准入 | 主要问题 | 常见失败根因 |
| :--- | :--- | :--- |
| `CTS` | 是否像 Android 一样符合公开行为 | 私有修改、权限、渲染、传感器与默认应用 |
| `VTS` | vendor 与兼容性矩阵/HAL 是否匹配 | VNDK、接口缺失、SELinux、内核选项 |
| `GTS` | Google 服务与生态要求 | 组件、账号、地区与应用依赖 |
| `STS` | 安全补丁与攻击面测试 | 补丁缺失、调试服务、配置漏洞 |
| `MADA`/`EDLA` | 商用设备生态准入与许可 | 产品类别、预装、地区、协议与品牌 |

```text
发布门禁示例：
构建/签名哈希 -> 启动稳定性 -> CTS/VTS 适用套件 -> 安全补丁检查
-> GTS/地区专项（如适用） -> 工厂验收 -> 灰度 -> 全量
```

测试失败先分“产品实现错误”“供应商 BSP 差异”“测试环境/版本不匹配”“合理自定义需求需官方豁免/方案”。不要伪造报告、修改测试 APK、隐藏应用列表或临时切 SELinux 通过审核。定制 Launcher、Kiosk、MDM、裁剪 GMS 或电话模块可能改变产品类别与认证范围；产品经理、法务、系统、测试和供应链要在立项时确认 `MADA`/`EDLA` 适用判断，而不是出货前才发现不能商用。

认证前先做预检矩阵：确定产品类别、目标国家、是否预装 Google 服务、是否需要 `MADA`/`EDLA`、是否使用移动电话或 NFC、企业版 Kiosk 限制和显示/音频能力。每个套件锁定 Android 版本、测试补丁、设备镜像、测试环境与账号，避免拿不同版本结果拼凑报告。对自定义 Launcher、RRO、Device Owner 和裁剪包，要说明用户能否恢复、是否影响默认完整体验，以及是否需要官方 waiver；认证规则允许的配置与“临时关闭测试服务”不同。失败结果应能追到产品差异和修复提交，公开证书、兼容矩阵和安全补丁同样需要保留，认证通过后每次大版本和硬件改版重新评估。

## 阶段五：精通——产线量产、烤机稳定性、工程化与面试冲刺（第 33–40 课）

### 第 33 课 `【进阶精通】` 产线量产全流程：烧录、唯一 SN/MAC、校准与产测 APK

工程样机通过不代表能量产。产线要能对每台设备可靠完成身份烧录、固件写入、射频/传感器校准、功能测试、日志归档与不良品隔离。流程设计原则是“先确认板型与授权，再写不可逆信息，再验证，最后才放行”，避免返修或错板导致密钥、序列号、MAC 被写错。

| 工位 | 输入 | 关键控制 | 输出 |
| :--- | :--- | :--- | :--- |
| 上料/身份 | 板号、批次、唯一序列号来源 | 扫描、防重、权限、绑定关系 | 设备档案与可追溯 ID |
| 烧录 | 签名量产镜像与分区表 | 哈希、签名、板型匹配、保持供电 | 烧录结果与失败码 |
| 校准 | 传感器/触摸/音频/射频校准工具 | 标定环境、范围校验、不能跳过 | `persist`/校准数据与结果 |
| 产测 APK | 屏幕、触摸、按键、Wi-Fi、音频、充电 | 自动化用例、人工确认点 | 每项通过/失败日志 |
| 放行 | 版本、SN/MAC、校准、测试 | 规则引擎与不良品隔离 | 可发布成品与批次报表 |

```yaml
device_record:
  serial_number_ref: "WMS中的唯一记录"
  board_revision: "EVT/SMT/DVT/MP"
  image_sha256: "REPLACE_WITH_RELEASE_HASH"
  firmware_channel: "factory"
calibration:
  touch: "pass"
  sensors: "pass"
audio:
  speaker: "pass"
  microphone: "pass"
factory_test:
  result: "pass"
  operator: "工位账号"
```

SN/MAC 写入要使用受控工装和不可泄露的管理接口，唯一性由数据库保证；绝不能把同一默认 MAC 复制到整批产品。产测 APK 应为受控版本并校验自身签名，原始日志只存必要字段，不上传敏感用户数据。产测失败必须可重试、可隔离、可追溯，不能在“为了产量”时跳过校准或伪造通过。

量产签核包括：固件和签名清单冻结、工装版本、烧录成功率、校准通过率、产测不良率、批次抽样与售后恢复流程。版本升级后先小批试产，比较各工位时间、异常与数据分布；只有良率和可追溯性达标才扩大。

### 第 34 课 `【进阶精通】` 整机稳定性烤机：Monkey、MTBF、ANR/OOM/Kernel Panic 与休眠唤醒

稳定性测试要模拟长时间、低电、高温、弱网、前后台切换与异常重启，而不是只看几分钟演示。Monkey 可生成伪随机事件，适合暴露崩溃与 ANR，却不能证明业务路径、功能正确性或低功耗设计；需要与脚本化场景、真实用户负载和睡眠测试组合。

```bash
adb shell monkey -p com.example.app --throttle 100 --ignore-crashes \
  --ignore-timeouts --monitor-native-crashes -v 100000
adb shell dumpsys activity processes | head -n 80
adb shell logcat -b crash -d
adb shell dumpsys batterystats --reset
```

仅对测试机和测试应用执行 Monkey；`--ignore-crashes` 只是让测试继续收集事件，不代表崩溃可以忽略。统计指标包括 MTBF、重启次数、ANR、Java/Native crash、Kernel Panic、OOM、温度、电流和休眠唤醒成功率。记录构建哈希、机型/批次、环境、事件序列和复现时间，失败时保留 tombstone、pstore、`last_kmsg`（版本支持时）、logcat 与内存快照。

低功耗要控制变量：清后台、固定亮度与网络、对比基线；观察 `batterystats`、wakeup、suspend 和 radio/Wi-Fi 状态。不要把“设备能动起来”当作稳定，也不要通过无限重启、忽略崩溃或强制保活掩盖根因。修复后重跑相同压力与场景，比较失败分布和耗电曲线。

烤机要覆盖真实使用边界：高低温、反复休眠唤醒、弱网/断网、电量耗尽、长时间视频/音频、存储满盘、OTA 中断、频繁账户切换和传感器压力。热问题可能触发降频、音频破音、无线掉线或电池充电异常，必须同时记录温度、电流和功能错误，而不是只看应用是否崩溃。电源测试应隔离 GPU/CPU 唤醒、射频扫描和后台服务，使用同一亮度、网络与账号状态对比基线。失败样本保留完整日志与时间线，修复后重复相同条件；若问题是低概率、批次相关，扩大样本并记录 SN/MAC 范围，避免用平均指标掩盖少数持续重启的设备。

### 第 35 课 `【进阶精通】` 团队工程化：Git/Repo 补丁栈、基线升级与 Jenkins/GitLab CI 自动出固件

系统移植代码量大、供应商分支多，必须用可追溯的补丁栈管理。Git 管理产品改动与提交说明，Repo manifest 锁定各仓库版本；`repo manifest -r` 可保存可重建快照。每项补丁写清上游提交、影响镜像、测试结果和升级负责人。不要直接把供应商分支快进到未知大版本，也不要让本地未提交脚本成为唯一构建步骤。

| 层级 | 管理对象 | 审核要求 |
| :--- | :--- | :--- |
| AOSP/BSP 基线 | 上游仓库与版本 | 锁定 manifest、记录安全 patch |
| 芯片/板级层 | BSP、设备树、启动配置 | 与硬件版本和芯片文档对齐 |
| 产品层 | device、分区、预置、策略 | 产品差异隔离、可回退 |
| CI 流水线 | 构建、测试、签名、发布 | 受保护密钥、最少权限、可追溯 |
| 发布制品 | 镜像、OTA、SBOM/哈希、回滚包 | 不可变、签名、归档 |

```yaml
stages:
  - lint
  - build-user
  - unit-and-static-checks
  - boot-smoke
  - package-and-sign
  - stage-release
rules:
  - if: '$CI_COMMIT_TAG =~ /^v[0-9]+\.[0-9]+\.[0-9]+$/'
    when: manual
```

CI 只负责执行受审配置，不应把私钥打印到日志或让任意分支拿到生产密钥。Android 构建慢，可缓存只读依赖但不能缓存掉变更安全；每个发布制品记录源码 manifest、工具链、签名证书指纹、补丁列表和测试报告。签名步骤使用隔离 Runner/密钥服务，产物只从受控存储发布。

基线升级要做影响评估：AOSP 大版本、内核、Bootloader、分区、Vendor interface、APEX/模块与安全补丁分别滚动。先在分支上跑编译、启动和 VTS，再逐项合并产品补丁。CI 可在合并前发现签名泄露、未跟踪配置、镜像超限和测试未执行，但最终质量仍要靠真板回归。

工程化不只追求 CI 绿灯，还要能证明“产物与源码一致”。每个发布记录锁定 manifest、工具链镜像、构建参数、补丁栈、镜像和 OTA 哈希、签名公钥指纹、测试报告与例外审批；干净环境重建失败或哈希差异无法解释时，应阻断发布。CI 权限分层为开发构建、受控签名、灰度发布三类，签名节点尽量不直接接触公网与开发者凭据。大版本基线升级先拉出长期分支，把产品补丁按功能归类并做自动冲突提示，再由负责人重新验证硬件。自动构建缓存不可作为唯一证据，至少定期在无缓存 Runner 上完成一次重建和升级演练；这样即使原工程师离开，团队也能从锁定输入恢复可验证固件。

### 第 36 课 `【进阶精通】` 跨平台案例复盘：Yocto+RAUC 工业网关 vs RK Android+Virtual A/B 商显平板

案例一：工业网关使用 ARM SoC、Yocto `meta-layer`、只读 `squashfs` 根、可写 data 分区、`RAUC` 双槽与串口恢复。它关注十年维护、离线现场、固定功能和断电回滚。案例二：商显平板使用 Rockchip Android、自定义 `device/`、`erofs` 瘦身、`RRO` 品牌、`release-keys` 与 `Virtual A/B` 差分 OTA，关注显示兼容、Mainline/APEX、CTS/VTS、MDM 与商用认证。

| 维度 | Yocto+RAUC 工业网关 | RK Android+Virtual A/B 商显 |
| :--- | :--- | :--- |
| 构建 | `BitBake`、recipe、`meta-layer` | Soong/Kati、`device/<vendor>/<board>` |
| 根系统 | squashfs/erofs + overlay，应用以服务交付 | system/vendor/product 动态分区，APK/APEX |
| 更新 | RAUC bundle、双槽、受控回滚 | payload.bin、A/B/COW、update_engine |
| 引导 | U-Boot + FIT、串口恢复 | Bootloader、AVB/vbmeta、fastbootd |
| 安全 | secure boot、签名、最小服务 | release-keys、SELinux、FBE/KeyMint |
| 运维 | 设备群、低带宽、离线维护 | 商显管理、CDN、灰度与认证 |

对比的目的不是分出高低，而是展示同一约束如何产生不同架构。工业设备若只用单槽加 overlay，小更新可能简单但断电风险高；Android 若盲目删除 system 服务，CTS、更新和默认应用会失败。两者共同需要：可重建构建、签名密钥管理、版本清单、分区/容量预算、可观测升级与可恢复失败。

若网关需要图形界面，可评估 Wayland/嵌入式 Qt 与资源；若商显运行 Android，则遵循 Android 兼容与商店/Google 生态边界。方案迁移前先做需求矩阵：可靠性、更新频率、认证、交互、供应链、长期维护和团队技能，再决定技术栈，而不是看到别的团队用了某工具就直接照搬。

### 第 37 课 `【进阶精通】` 经典量产事故复盘：super 爆空间、anti-rollback 误升、test-keys 与 SELinux

事故一：逻辑分区镜像总大小看似小于 `super.img`，但遗漏 metadata、slot 与压缩差异，OTA 写入时爆空间或启动后 userdata 枯竭。根因是容量计算用未压缩文件和单槽估算。修复是构建时自动比较各组上限、COW 峰值与 userdata 最坏情况，出厂测试加入满盘与升级场景。

事故二：为阻止降级随意提高 `anti-rollback`/rollback index，测试设备与旧恢复镜像无法互刷，售后回退路径被切断。根因是没有理解索引不可逆和版本矩阵。修复是把 rollback 决策纳入发布审批，先在授权样机验证版本路线，制定升级不可逆的客户说明与售后更高兼容版本。

事故三：发布构建误用 `test-keys`、公开调试证书或把私钥带入库。根因是本地脚本默认 dev 配置、CI 未检查证书指纹。修复是按用途隔离密钥、发布前强制证书指纹门禁、CI 日志脱敏与密钥轮换；泄露私钥应评估受影响版本并停止信任，而不是重签后不通知。

| 事故 | 前兆 | 防线 |
| :--- | :--- | :--- |
| `super.img` 爆空间 | 构建无容量报告、OTA 只在测试机试 | 预算门禁、最大包、COW 和满盘回归 |
| `anti-rollback` 锁死 | 版本回退无矩阵、开发人员自行改索引 | 发布审批、样机演练、不可逆说明 |
| `test-keys`/硬编码私钥 | 脚本默认 dev key、日志出现证书内容 | 指纹门禁、Secret 管理、代码扫描 |
| SELinux 漏规则卡开机 | 盲目删除服务/宽泛 allow | 最小策略、VTS、neverallow、日志审阅 |

事故复盘要区分技术根因、流程缺失和责任边界，并把补救变成自动化检查。不能只写“加强培训”；应说明哪条门禁在哪个阶段阻断，谁有权例外，例外多久复核。量产安全是一次错误就可能不可逆的工程，预防成本永远低于召回成本。

事故处理分阶段：立即止损是暂停灰度、停止发布可疑版本、保全镜像与日志；隔离是确认受影响 SN/批次、证书或分区状态；修复应在授权样机上验证负向场景；恢复是使用签名回滚包或官方恢复链，而不是解锁和清空未知分区。对 efuse/anti-rollback 与密钥事件，禁止擅自尝试“绕过”造成更大不可逆损坏，应升级到安全、法务、供应链和芯片支持。事后复盘要记录检测时间、发现渠道、根因、临时措施、永久修复和门禁改进，并运行一次故障注入确认新门禁能拦截同类问题。未报告的风险即使未造成事故，也应作为 near miss 归档，因为同一容量或签名缺陷可能在下一批次爆发。

### 第 38 课 `【进阶精通】` 可交付固件 Release Runbook 模板

发布文档要让新同事在半夜也能按步骤恢复和回滚。至少包括：版本/产品/渠道、源码与 build 环境、签名证书指纹、镜像和 OTA 哈希、变更日志、测试证据、灰度范围、监控指标、回滚包与联系人。不要把私钥、口令或 token 写进文档，只写受控 Secret 引用和审批路径。

```yaml
release:
  product: sealboard
  channel: stable
  version: 2.4.0
  source_manifest: "manifests/2.4.0.xml"
  image_sha256: "REPLACE_WITH_HEX"
  ota_sha256: "REPLACE_WITH_HEX"
  signing_cert_fingerprint: "REPLACE_WITH_PUBLIC_FINGERPRINT"
  rollback_package: "artifact-store/sealboard/2.3.9"
  staged_rollout: ["canary-1pct", "10pct", "50pct", "100pct"]
  security_patch: "按实际构建核对"
  owners:
    release: ""
    security: ""
    support: ""
```

```bash
sha256sum system.img vbmeta.img payload.bin payload_properties.txt > SHA256SUMS
sha256sum --check SHA256SUMS
# 对签名/OTA 做只读验证，具体证书与工具参数由受控发布环境提供
avbtool info_image --image vbmeta.img
```

Runbook 应包括“发布前检查”“上线步骤”“异常判断”“回滚/止损”“客户沟通”“恢复出厂授权流程”和“事后清理”。每个步骤写清执行人、输入、输出和停止条件。例如灰度启动异常率超阈值时立即暂停 CDN 流量、保留旧 slot/旧版本、记录设备批次和升级包哈希；若涉及签名或密钥问题，按安全事件升级，不能只更换下载链接。

文档中必须明确 `anti-rollback` 和设备安全状态：哪些版本不可降级、哪些设备不可关闭 secure boot、哪些操作需要 efuse 工装。固件恢复工具只能用于自有或已授权设备。发布结束核对发布包、哈希、SBOM、证书指纹、测试签字和回滚包均在受控存储，随后归档本次决策与偏差。

### 第 39 课 `【进阶精通】` 毕业综合实战：自定义 device、erofs、RRO、release-keys 与 Virtual A/B 灰度

毕业项目以一块授权开发板为对象，目标不是追求最大功能，而是交付一套可复现、可恢复、可审计的最小量产方案。假设产品是带一块显示屏、触摸、Wi-Fi/蓝牙和单个系统应用的公司内部门禁平板；若实际硬件不同，应据实调整依赖与测试，不要照抄配置。

| 里程碑 | 最低交付 | 验收证据 |
| :--- | :--- | :--- |
| 产品目录 | 自有 `device/<vendor>/<board>/`，不改公共基线 | source manifest、产品继承和模块清单 |
| 启动链 | 可控 Bootloader、内核/DTB、fstab 与 init | 串口启动日志、分区挂载与关键服务 |
| 瘦身与品牌 | erofs/只读分区、必要服务、RRO/Launcher 配置 | 镜像大小、权限、开机和界面回归 |
| 安全 | release 签名、SELinux enforcing、关闭调试口 | 证书指纹、AVB、策略检查和用户版状态 |
| OTA | Virtual A/B 或目标方案 payload，整包兜底 | 签名/哈希、失败回滚、COW 空间测试 |
| 灰度 | CDN/HTTPS 下载、canary 1%→扩大、熔断阈值 | 成功/失败率、日志、回滚与通知演练 |
| 发布 | Runbook、SBOM/哈希、员工/产品验收 | 测试报告、已知问题和授权恢复步骤 |

```text
验收顺序：
USB/串口恢复可用 -> 正常启动 -> SELinux enforcing -> 关键外设 -> 出厂重置
-> 签名与防回滚 -> 整包 OTA -> 差分/灰度 -> 断网/断电/失败回滚 -> 发布签字
```

不要实际在未知硬件上写入 efuse、提高 rollback index 或签入生产私钥。课堂可使用测试证书、只读镜像包和模拟容量数据完成流程演练；生产发布时由组织密钥托管和授权工装执行。报告需明确哪些是实板验证、哪些只是静态/模拟验证；未实测的硬件行为不得写成通过。

最终给评审演示四件事：一份干净构建如何从锁定 manifest 重放；故障注入后如何回到可用槽/旧版本；灰度异常如何暂停与通知；新同事如何按 Runbook 找到运行版本、证书指纹、哈希与回滚包。这四项比“能开机”更接近高级系统工程师交付。

### 第 40 课 `【求职考证】` 系统移植 / ROM / OTA 高级工程师面试 12 连问

面试回答要讲原理、边界、验证和证据，不把某个厂商实现说成所有设备通用。遇到会破坏安全或不可逆的操作，先提醒授权、备份与回滚。

1. **Bring-up 最先做什么？** 先确认供电/时钟/启动介质和可恢复路径，保存串口与版本证据；按 BootROM→SPL/TF-A→Bootloader→内核→rootfs→外设→Android 分层定位，每步只改一个变量。
2. **交叉编译为什么不能直接用主机库？** 主机 glibc/头文件与目标架构/ABI 不匹配（不适用时按目标 C 库判断）；用匹配 toolchain、sysroot、`--sysroot` 和 pkg-config 交叉文件，验证 ELF 与依赖。
3. **U-Boot 启动失败如何定位？** 确认镜像阶段、偏移、FIT 签名、DTB/加载地址与串口日志；用已知好镜像逐段替换，不用关闭安全验证解决量产问题。
4. **为什么选 erofs 或 squashfs？** 它们的只读压缩优势适合系统镜像，但更新需要 A/B、overlay 或镜像替换；可写用户数据另选 f2fs/ext4/FBE 并做掉电测试。
5. **Buildroot 和 Yocto 怎么选？** Buildroot 简单轻量、产物清晰；Yocto 的 BitBake/recipe/meta-layer 更适合多产品线、复杂依赖与长期维护，选择看团队和生命周期而非流行。
6. **super.img 如何算容量？** 计入 metadata、slot、group 上限、压缩后镜像与 COW/临时空间，保留 userdata 安全和更新余量；用目标 lpmake 配置和实测镜像校验，不把未压缩大小简单相加。
7. **GSI 为什么不能直接当产品系统？** GSI 是兼容性验证工具，产品还需厂商 HAL、VNDK/VINTF、签名、认证与正式 OTA；要说明 vendor interface 和 compatibility matrix 的匹配。
8. **AVC denied 怎么处理？** 先确认 file_contexts/property_contexts、调用域和节点，做最小类型与 allow；审查 neverallow、跑 VTS/CTS，不能长期 Permissive 或宽泛放开。
9. **Virtual A/B 有什么风险？** payload 签名、COW 临时空间、电池/断电、合并失败与回滚需要端到端测试；防回滚索引和密钥管理错误可能让降级不可逆。
10. **OTA 如何防劫持？** HTTPS 防传输攻击，客户端验证发布签名与 SHA256/设备匹配，防回滚配合 AVB/安全启动；CDN 不放私钥，灰度可暂停并保留回滚包。
11. **如何做量产安全基线？** release-keys 与密钥托管、user 版关闭调试口、SELinux enforcing、FBE/KeyMint/StrongBox、secure boot、ASB/CVE 更新和授权 efuse 工装；所有不可逆操作先验证。
12. **认证与裁剪冲突怎么处理？** 用 CTS/VTS/GTS/STS 和 MADA/EDLA 适用矩阵评估，产品需求通过官方合规方案调整，不修改测试、不隐藏组件、不用虚假证书；保留测试证据和例外审批。

准备一个真实案例：从故障现象、日志证据、根因、修复、验证到预防门禁完整讲述。面试官追问“如何证明不是偶然”时，应给出重复实验、边界条件、负向测试和发布记录，而不是只展示成功截图。

## 附录

### 附录 A 文件系统、双栈 OTA、BCB/payload 与安全认证速查

| 主题 | 速查结论 | 验证证据 |
| :--- | :--- | :--- |
| 只读系统 | erofs/squashfs 关注压缩、随机读、校验与 A/B | 镜像哈希、挂载、OTA 与启动时间 |
| 可写闪存 | ext4/f2fs 关注掉电、空间、磨损与 FBE | 断电测试、满盘、fsck 与数据恢复 |
| NAND | ubifs 依赖 UBI 几何与坏块 | 参数、坏块处理、挂载与升级 |
| overlay | lower 只读、upper 容量与迁移 | 删除白化、重启、空间回收 |
| Linux OTA | SWUpdate/RAUC/Mender/OSTree 按设备与运维选型 | bundle 签名、槽位、回滚和断电 |
| Android OTA | A/B payload、COW、update_engine、AVB | 签名、payload 哈希、slot、错误码 |
| 启动控制 | BCB/misc、persist、factory reset/wipe 保护 | 授权恢复、持久数据和回滚日志 |
| 安全 | release-keys、FBE/KeyMint/StrongBox、secure boot、anti-rollback | 证书指纹、AVB、策略与 efuse 审批 |
| 认证 | CTS、VTS、GTS、STS 与 MADA/EDLA | 版本矩阵、报告、官方许可与安全 patch |

排错通用顺序：先确认硬件与供电，再确认 Bootloader/分区/挂载，再确认内核/驱动/SELinux，最后才判断 Framework/OTA 状态。不要用关闭安全、删除错误日志、恢复宽泛策略或“清 userdata”掩盖证据；直到找到可重复根因并保留修复后的回归记录。

### 附录 B 高频自测 12 问

<details>
<summary>1. ROM 定制和应用里的 Room 数据库是一回事吗？</summary>
不是。课程里的 ROM 指系统镜像和产品定制（如 system/vendor、Launcher、RRO、启动动画、OTA），位于设备系统镜像；Room 是 Android 应用数据库库，数据通常位于 userdata，受应用卸载、factory reset 和备份策略影响。两者变更、签名和升级路径完全不同。
</details>

<details>
<summary>2. 为什么新板先接串口，而不是一上来反复烧 Android？</summary>
串口能提供 BootROM、SPL、TF-A、U-Boot、内核和 init 的早期日志，帮助定位供电、启动介质、镜像偏移、DDR 或设备树问题。没有早期证据就反复整包烧录，既慢又可能破坏恢复路径。先确认可恢复链路并逐步验证每一阶段最小启动能力。
</details>

<details>
<summary>3. 交叉编译为什么容易链接到主机库？</summary>
编译器/链接器若未正确指向目标 toolchain 与 sysroot，头文件和库搜索路径会混入主机 `/usr`，产生架构不匹配、ABI 或运行库依赖问题。检查 `--sysroot`、pkg-config、ELF 架构和动态库路径，必要时用 sysroot 的交叉 pkg-config 文件彻底隔离。
</details>

<details>
<summary>4. 为什么 U-Boot 能启动，换成 FIT 或 Image.lz4 就不行？</summary>
可能缺少对应解压/校验能力、配置节点不在默认 configuration、加载地址错误、证书签名不被信任，或镜像与 DTB 不配套。先看 U-Boot 报错与校验结果，再逐项对比已知可用镜像；量产出货前必须恢复签名和 secure boot 验证。
</details>

<details>
<summary>5. 为什么只读系统还要考虑临时空间？</summary>
即使 system 只读，下载 OTA、解包、Virtual A/B 的 COW 快照、首次合并和 userdata 写入都会占用同一物理闪存。容量估算要算 OTA 包、快照/备槽、保留空间与最大用户数据；否则系统能安装但更新时爆盘或首次使用空间不足。
</details>

<details>
<summary>6. GSI 能证明 vendor 完全兼容吗？</summary>
不能单独证明。GSI 可以帮助暴露 Framework 与 vendor HAL/VNDK/VINTF 的兼容问题，但正式产品还需要厂商配置、驱动、认证、安全补丁和产品 OTA。应以目标系统版本、vendor manifest、compatibility matrix 和官方测试套件综合判断，不把烧上 GSI 当成量产通过。
</details>

<details>
<summary>7. avc: denied 都能直接 audit2allow 吗？</summary>
不能。audit2allow 只是辅助生成候选规则，必须先查调用域、路径、file_contexts、property_contexts、服务域和 neverallow。常应修设备节点/属性类型或服务启动方式，而不是给调用域宽泛权限；验证还要跑 SELinux 检查和平台兼容测试。
</details>

<details>
<summary>8. Virtual A/B 为什么能节省空间，却仍可能 OTA 失败？</summary>
它减少常驻双槽镜像，但首次更新仍需 payload 下载、COW 快照和合并空间，并受电量、温度、断电、签名、slot 元数据和出现启动失败后的回滚影响。必须把峰值空间和断电恢复纳入测试，不能因为“Virtual”就认为不需要临时容量。
</details>

<details>
<summary>9. OTA 内容通过 HTTPS 下载，为什么还要数字签名和 SHA256？</summary>
HTTPS 保护传输，不一定保护发布服务器/CDN 被攻陷后的内容。签名证明包来自受信发布密钥，SHA256 可验证完整性；再结合设备型号、版本与 anti-rollback 策略，客户端才能拒绝被替换、损坏或非法降级的内容。私钥不能硬编码在固件或上传到 CDN。
</details>

<details>
<summary>10. efuse 为什么不能为了测试随手写？</summary>
efuse/一次性可编程配置可能固化密钥、调试关闭、安全状态或 rollback 信息，写入后往往不可逆，错误会导致整板永久无法启动、无法维修或无法降级。只能在授权板卡、明确板型与工装批准下按流程执行，保留未熔断备件、序列号记录和恢复方案。
</details>

<details>
<summary>11. FRP 相关的自有设备应如何合法恢复？</summary>
使用合法账号、设备所有者授权的官方恢复/管理流程，保留资产和所有权证明。不要使用改分区、隐藏工具、调试口绕过或任何“解锁脚本”。企业部署应在采购阶段设计 MDM、资产回收、合法 factory reset 与数据清除流程，并按最新官方政策处理。
</details>

<details>
<summary>12. 为什么系统移植也需要关注 CVE、ASB 和 security patch？</summary>
设备交付后仍暴露在内核、Bootloader、媒体、网络、FBE、KeyMint 与第三方组件风险中。必须把 Android ASB 的安全公告映射到本分支，合入 SPL/security patch，评估是否影响兼容、分区、签名与回滚，并经过测试、签名、灰度与公告。补丁日期只是输入，修复证据与回归才是输出。
</details>

### 附录 C 可复用工程模板

以下模板只演示结构与流程，模块名、设备路径、分区大小、签名工具位置与版本参数必须按目标 Android/Linux 分支替换。所有密钥、口令、SN/MAC 与 efuse 操作使用受控系统和授权工装，不把私钥写进模板。

**模板一：预置 APK、privapp 权限与 Android.bp**

```xml
<!-- packages/apps/ExampleBridge/privapp-permissions-example.xml -->
<permissions>
  <privapp-permissions package="com.example.bridge">
    <permission name="android.permission.CONTROL_DISPLAY_BRIGHTNESS"/>
  </privapp-permissions>
</permissions>
```

```text
# device/<vendor>/<board>/device.mk 片段
PRODUCT_PACKAGES += ExampleBridge
PRODUCT_COPY_FILES += \
  $(LOCAL_PATH)/privapp-permissions-example.xml:$(TARGET_COPY_OUT_SYSTEM)/etc/permissions/privapp-permissions-example.xml

# packages/apps/ExampleBridge/Android.bp 核心结构
android_app { name: "ExampleBridge"; srcs: ["src/**/*.java"];
  platform_apis: true; certificate: "platform"; privileged: true; }
```

`certificate: "platform"`、`privileged: true` 与权限列表必须经过安全审查，只有系统确实需要的特权应用才可这样配置。普通产品 App 应使用普通签名和最少权限，并保留卸载/更新策略。

**模板二：init.<board>.rc、property_contexts 与 SELinux 最小策略**

```text
# init.<board>.rc 结构示例
on boot
    chown system system /dev/example_led
    chmod 0660 /dev/example_led
service vendor.example-led /vendor/bin/example-led
    class late_start
    user system
    disabled
on property:sys.boot_completed=1
    start vendor.example-led
```

```text
# property_contexts 与最小类型示意（名称/属性按产品定义）
persist.vendor.example.  u:object_r:vendor_example_prop:s0
# example.te 中仅声明必要域、允许与 neverallow 约束；
# 先修复文件/属性类型与服务域，不以宽泛 allow 或 Permissive 代替。
```

**模板三：payload/OTA 工具与发布哈希清单**

```bash
# 先查看当前 AOSP 分支工具帮助，路径和参数以实际版本为准
PAYLOAD_TOOL="$ANDROID_BUILD_TOP/system/update_engine/scripts/brillo_update_payload"
"$PAYLOAD_TOOL" --help
"$PAYLOAD_TOOL" properties --help
ls "$ANDROID_BUILD_TOP/build/make/tools/releasetools/ota_from_target_files"

# 只对受控发布目录生成校验清单；不包含私钥/口令
cd release-artifacts
sha256sum payload.bin payload_properties.txt system.img vbmeta.img > SHA256SUMS
sha256sum --check SHA256SUMS
```

发布检查表：确认私钥只在受保护签名环境；payload/OTA 使用 release 证书；下载走 `HTTPS`；客户端校验签名、`SHA256`、型号与 anti-rollback；保留整包兜底与回滚；在授权设备完成断电和灰度演练。

## 实战要点与随身工具箱

### 一、实战经验四条保命提效绝招

第一，先建立可恢复链路再点系统：串口、恢复模式、备用板、授权烧录和镜像哈希要在第一次改 Bootloader 前准备好。第二，所有系统差异放进独立 `device/`、layer 或 overlay，提交消息写影响镜像与验证，绝不把个人临时修改留在公共目录。第三，容量按最坏情况算：镜像、metadata、A/B/COW、OTA 下载、userdata 满盘与后续安全补丁一起预算。第四，发布密钥与不可逆安全配置分级审批：release 私钥不上 CI 日志，efuse/anti-rollback 先在授权样机演练，任何关闭安全的行为都要有淘汰期限。

### 二、新人最常交学费的常见失误复盘与排查顺序

常见问题包括：把主机库链接进目标固件导致运行崩溃；改了 Bootloader 却没准备恢复介质；U-Boot 能加载但忘记 FIT 签名；Yocto 多头改同一 recipe 造成层冲突；`super.img` 没有算 metadata/COW，量产包一更新就爆空间；`erofs` 配置了内核不支持压缩；SELinux 以 Permissive 上线后卡开机；预置 APK 没写 privapp 权限；误用 `test-keys` 签了正式 OTA；为排斥旧漏洞固件提高 rollback_index 后发现售后无法降级；把设备 SN/MAC 或校准值误写；错误清理 persist 导致校准丢失。

排查顺序：先停止扩大故障/发布，保留串口、pstore、logcat 与镜像哈希；确认是否影响 Bootloader/分区/签名/efuse；使用授权恢复链路回到可用槽或出厂镜像；在最少样机上修复并做负向测试；最后把根因写成构建门禁、容量检查、签名指纹检查或 Runbook。不要靠关闭安全、刷来源不明包、绕过 FRP 或反复清分区掩盖问题。

### 三、随身工具箱与组合口诀

- 启动与内核：串口、U-Boot、TF-A/SPL、FIT、设备树、DRM、`dmesg`、pstore、initcall 调试。
- 构建与根文件系统：Buildroot、Yocto/BitBake、meta-layer、sysroot、erofs、f2fs、squashfs、ubifs、overlayfs。
- Android ROM：Repo/Git、Soong、VNDK/VINTF、SELinux、APEX、RRO、Launcher、`sign_target_files_apks`、`lpunpack`/`lpmake`。
- OTA 与恢复：`payload.bin`、`COW`、update_engine、`fastbootd`、SWUpdate、RAUC、Mender、OSTree、AVB/vbmeta、anti-rollback。
- 安全与量产：release 密钥托管、FBE、KeyMint、StrongBox、secure boot、efuse 工装、ASB/CVE、CTS/VTS/GTS/STS、MADA/EDLA。
- 组合口诀：先恢复再点火，差异进自有目录；只读底座可验证，可写数据做断电；签名哈希加防回滚，容量按峰值算；不可逆先小批证，灰度监控能回退。

### 四、一招验真：带徒弟完成一次可审阅的发布

给一块授权开发板或模拟分区表，让徒弟独立交付一份发布包：从锁定 manifest 重建 `device/` 与 `erofs`/只读系统，说明 init/SELinux 关键路径，完成 release 签名与 AVB 检查，生成经签名校验的 OTA/整包兜底，模拟一次 COW 爆盘或断电失败并按 Runbook 回滚。必须提供实际命令输出、镜像哈希、证书公开指纹、测试日志与未验证风险；任何 `efuse`、FRP、真实私钥或量产机操作都不得在无授权演练中出现。能把这些证据解释给另一位工程师复现，才说明真正掌握了从新板 Bring-up 到量产维护的闭环。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`OTA`** | Over-The-Air Update | 空中无线升级：远程给设备推送新固件 |
| **`SELinux`** | Security-Enhanced Linux | Linux/Android 强制访问控制安全护栏 |
| **`ROM`** | Read-Only Memory | 只读存储器：断电不丢数据的固定存储 |
| **`APK`** | Android Package | Android 应用安装包（`.apk`） |
| **`CDN`** | Content Delivery Network | 内容分发网络：把静态资源缓存到离用户最近的节点加速 |
| **`HAL`** | Hardware Abstraction Layer | 硬件抽象层：屏蔽芯片差异给上层统一接口 |
| **`HTTPS`** | HTTP Secure | 加了 TLS 锁的加密网页协议，防窃听防篡改 |
| **`CVE`** | Common Vulnerabilities and Exposures | 全球公开漏洞编号（如 `CVE-2024-xxxx`） |
| **`SoC`** | System on Chip | 片上系统：一颗芯片集成 CPU/GPU/NPU 等模块 |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`SHA256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对下载文件完整性 |
| **`AOSP`** | Android Open Source Project | 谷歌开源的 Android 底层源码 |
| **`XML`** | eXtensible Markup Language | 尖括号成对标签的结构化数据格式（Android 布局常用） |
| **`SPI`** | Serial Peripheral Interface | 比 I2C 更快但多用线的同步总线，屏幕/Flash 常用 |
