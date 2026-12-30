# Android AOSP 源码编译、刷机与瑞芯微/全志 BSP 实战（40 课 + 3 附录）

> **安全与合规红线**：解锁、刷机、改分区、擦除、写入 `efuse` 熔丝等操作只允许在自有或获得明确授权的开发板、样机和产线设备上进行。熔丝通常不可逆，错误值可能永久改变启动、密钥或设备能力；任何写入前必须核对官方文档、目标芯片、供电、串口与备份方案。芯片原厂 SDK、NDA 文档和签名工具只从官方或授权渠道取得，不泄露私有代码，不破解 DRM、`Widevine`、`HDCP` 或绕过安全启动。基础环境可衔接 [《Linux Ubuntu》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)、[《Android Framework》](../android-framework-course/android_framework_course.html) 与 [《Linux 内核与 Android 驱动》](../linux-android-driver-course/Linux内核与Android驱动开发实战_字符设备_DTS_I2C_HAL教程.html)；系统移植与车载方向分别参考 [《ROM 与 OTA》](../android-porting-rom-ota-course/Android_Linux系统移植与ROM定制实战_裁剪_签名_OTA教程.html) 和 [《Android Automotive OS》](../android-automotive-aaos-course/Android_Automotive_OS_AAOS车载座舱系统开发实战教程.html)。

## 阶段一：零基础破冰——生态全景、构建机与源码下载（第 1–8 课）

### 第 1 课 `【零基础必修】` AOSP、GMS、EDLA、OEM 与芯片原厂的分工全景

Android 不是一个由单一公司交付的完整镜像。AOSP 提供开源框架、构建系统、系统应用与参考实现；GMS 是 Google Mobile Services，包含 Google 应用和服务，并受兼容性协议约束；EDLA 是企业设备许可相关计划，不等于“任意设备都能安装 GMS”。OEM 决定产品配置、系统裁剪、品牌体验、认证和量产批次，芯片原厂或授权 BSP 供应商提供内核、Bootloader、固件、硬件抽象与板级适配。只有把责任边界画清，遇到问题时才知道应该改平台源码、板级配置，还是联系芯片供应商。

| 角色 | 主要交付 | 不该混淆的边界 |
| :--- | :--- | :--- |
| AOSP | 开源系统、Soong、标准 HAL、测试框架 | 不自动包含 GMS、厂商私有驱动或完整量产认证 |
| GMS / EDLA | Google 服务、兼容性要求与商业许可 | 不能把 AOSP 刷成功当成 GMS 已授权或认证通过 |
| OEM / ODM | 产品定义、UI、预装、测试、认证与售后 | 对最终版本、隐私、安全补丁和用户升级负责 |
| 芯片原厂 BSP | Bootloader、内核、HAL、固件、工具与板级文档 | 原厂补丁有许可证与兼容矩阵，不能跨芯片盲用 |
| 社区与上游 | Linux、U-Boot、OP-TEE、TF-A 等公开代码 | 社区支持与商用认证、DRM 授权是不同事情 |

从启动看，SoC 内 BootROM 先依据熔丝与外部介质寻找下一阶段，随后经过安全固件、U-Boot、内核、`first_stage_init`、init、Zygote 与 SystemUI。OEM 的修改可能分布在 `product_config`、`device.mk`、设备树、SELinux、HAL、RRO 和签名策略中；排障时先确认故障层，再选择对应源码和日志。Android 版本、BoardConfig、内核分支、原厂补丁和认证基线必须成组管理，禁止只替换一个 `boot.img` 就假设其他镜像仍兼容。

学习本课要建立“产物—源码—责任方—证据”台账。每拿到一块板，记录 SoC 型号、硬件版本、SDK 标签、预置镜像哈希、串口参数、可用下载模式、授权范围和恢复包位置。现场没有可恢复的官方原包时，不应尝试高风险的熔丝或底层改写。后续课程中的所有命令都假定目标为自有/授权设备，凭据和签名材料按受控环境管理。


> **主流开发工具 / IDE**：推荐使用 **Android Studio + CLion / VS Code**（C/C++/Java/Kotlin/AIDL/SEPolicy 联合编辑），**勿用系统记事本编写代码**。

### 第 2 课 `【零基础必修】` 编译机硬件算账：CPU、内存、NVMe 与 Swap 底线

AOSP 编译是典型的“CPU 吃满、内存峰值高、磁盘随机 I/O 密集”负载。机器选型应基于目标 Android 版本、是否全编、是否启用 ccache/RBE、是否同时保留多套源码和模拟器来判断。网上单个“最低配置”不能覆盖所有场景：较新的源码树、GMS 组件、原厂闭源模块和 LTO 可能显著抬高内存峰值。预算不足时，优先保证 NVMe、稳定供电、足够未分配空间和可恢复构建，而不是只追求核心数。

| 资源 | 规划思路 | 主要风险 |
| :--- | :--- | :--- |
| CPU 与并行度 | 核心多能加速，但并行数受内存和磁盘限制 | 直接高并发导致同步卡顿、链接阶段 OOM |
| 内存 | 为链接、Soong、Java、模拟器和原厂模块留余量 | 内核 OOM killer 在构建末尾杀掉进程 |
| NVMe | 源码、`out/`、镜像、ccache 分别评估容量 | 根分区接近满，构建在打包时失败 |
| Swap | 可作为 OOM 缓冲，但吞吐远低于物理内存 | 把 Swap 当内存无限扩容，长时间抖动 |
| 备份与电源 | 外置备份、UPS、可重建记录 | 断电造成源码树或产物损坏 |

“均字”不是硬件指标，真正要看峰值内存与磁盘余量。开始前用 `df -h`、`free -h`、`lscpu` 与 `nvme smart-log` 记录基线，构建中监控 `dmesg` 是否有 OOM，结束后保留失败日志和内存曲线。Swap 文件需要足够磁盘空间、正确权限和持久化配置；容器里还要确认宿主与容器的内存限制，否则容器内看似有 Swap、宿主仍会杀进程。

```bash
lscpu | sed -n '1,18p'
free -h
df -h / /home /build
swapon --show
# 仅在团队批准的构建机上创建示例；路径、大小与 /etc/fstab 策略由管理员审核
sudo fallocate -l 32G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

构建机应把源码、缓存和最终可发布镜像分目录保存；不要用网络共享盘存放海量小文件，也不要把个人开发密钥放在多人共享缓存目录。每个构建任务记录提交、manifest、工具链、命令、并发、耗时、峰值内存和失败点。资源不足时降低并行度、关闭不必要测试或使用受控远程构建，而不是修改系统安全参数来“强行成功”。

### 第 3 课 `【零基础必修】` Ubuntu 构建依赖与 Docker 隔离多版本 SDK

AOSP、RK Android 与全志 Android SDK 可能依赖不同的 Ubuntu 版本、Python、Java、Clang、GCC、Make、Ninja 和仓库包。直接在宿主机反复升降级依赖，极易出现“一套构建成功、另一套全红”。更稳妥的做法是确定每个平台受支持的宿主/容器基线，用 Docker 或虚拟机隔离，只映射源码、输出与受控缓存目录，不把宿主密钥和无关文件暴露给容器。

| 隔离对象 | 建议 | 检查点 |
| :--- | :--- | :--- |
| 基础系统 | 每个 SDK 固定发行版与更新策略 | glibc、编译器、Python/Java 与官方要求匹配 |
| 工具链 | 优先使用源码自带预编译工具链 | `PATH`、`CC`、`CXX`、Java 版本不被宿主污染 |
| 目录映射 | 源码和 ccache 映射到 ext4/NVMe | UID/GID、权限、磁盘配额和 SELinux 标签 |
| 网络与凭据 | 只在需要时访问官方/授权源 | 不把 SSH key、签名私钥、token 打包进镜像 |
| 构建环境 | 固定密码包与命令记录 | 新成员能按 Dockerfile 重现依赖 |

```bash
sudo apt-get update
sudo apt-get install -y git git-lfs curl python3 openjdk-17-jdk \
  build-essential ninja-build ccache rsync unzip zip
git lfs install
docker run --rm -it \
  -v /build/aosp:/src -w /src ubuntu:22.04 bash
```

上述包只是示例，具体版本必须按目标 AOSP 或原厂 SDK 官方文档调整。容器内不要默认使用 `--privileged`、挂载整个 `/dev` 或宿主根目录；USB 烧录优先在受控宿主机执行，或只映射必要的设备并最小授权。针对老 SDK 的 Python 2 依赖，可保留专用旧环境，但不要让整个新 AOSP 构建也在过期解释器上运行。

环境验收分三步：新建干净容器能解析到正确工具版本；使用官方或厂商最小目标完成一次构建；重建容器后产物哈希或构建日志可解释。把 Dockerfile、锁定的包版本与启动脚本纳入版本库，但不要把私有 SDK 压缩包直接提交到公开仓库。若团队要求离线构建，应预先镜像依赖与工具链并验证许可证，而不是在构建时临时从不明站点下载。

### 第 4 课 `【零基础必修】` repo、manifest、共享 reference 与 git-lfs

AOSP 由上千个 Git 仓库组成。`repo` 是管理 manifest 的 Python 工具：`repo init` 选定 manifest 仓库与分支/标签，`repo sync` 按 XML 并行同步各项目，`repo forall` 批量执行，`repo start` 创建主题分支。直接对每个仓库手工 `git clone` 很难保证提交组合一致。`repo sync` 的网络与磁盘开销也很大，应选择官方或可信镜像、限制并发并避免在镜像站高负载时反复全量同步。

```bash
repo init -u https://android.googlesource.com/platform/manifest -b android-14.0.0_r1
repo sync -c -j4 --no-tags
# 若团队已有可信 mirror，可用 --reference 指向它，减少重复下载
# repo init ... --reference=/srv/mirrors/aosp.git
```

`-c` 只取当前分支、`--depth=1` 可减少历史，但会限制后续查阅旧提交和切换分支；是否使用应看团队是否需要完整历史。`--reference` 指向共享只读对象库可节省空间，但必须理解 alternates/对象依赖，删除或移动 reference 可能影响现有工作树；不要把个人可写仓库当长期 reference。`git-lfs` 用于大文件指针管理，初始化前确认 LFS 服务、配额、认证和离线保存策略，避免只复制指针却以为拿到了二进制。

manifest XML 决定哪些仓库在哪个路径、使用哪个 revision、是否 clone-depth、是否有 groups。镜像、分支和产品补丁可能使用不同 manifest，不能把“`repo sync` 成功”当成“所有设备都可构建”。同步后记录 `repo manifest -r -o manifest-frozen.xml` 和 `repo info`，把实际提交组合冻结；核心补丁通过 Gerrit、主题分支或受控 patch 系列管理。

常见排错包括网络中断导致仓库未完成、Git 身份与 hooks 冲突、LFS 对象缺失、磁盘 inode 或容量不足、`repo sync -j` 过大。遇到失败先看具体项目与错误类型，再用官方建议的安全同步方式恢复；不要删除整个 `.repo` 前不做分析。对闭源厂商仓库，需要有效授权与正确 manifest，禁止从非官方来源获取或传播私有代码。

### 第 5 课 `【零基础必修】` `.repo`、default.xml 与 local_manifests 定制

`.repo/manifests/default.xml` 及其 include 文件定义全局项目组合。团队不直接修改上游默认 manifest，而是使用 `.repo/local_manifests/*.xml` 增加本地/授权仓库、替换项目或设置 revision，便于审计和撤销。`local_manifests` 的优先级、`remove-project` 与 `extend-project` 等行为随 repo 版本变化，使用前应查当前 repo 文档并用 `repo manifest` 验证最终结果。

```xml
<?xml version="1.0" encoding="UTF-8"?>
<manifest>
  <remote name="vendor" fetch="ssh://git.example.invalid/" />
  <remove-project name="platform/packages/apps/Example" />
  <project path="packages/apps/Example"
           name="android/apps/Example"
           remote="vendor" revision="refs/heads/release-14" />
</manifest>
```

示例域名是占位符。添加项目后执行 `repo sync -c <path>` 与 `repo manifest -r`，检查路径冲突、重复 name、revision 不存在和访问权限。`remove-project` 的影响可能让后续模块找不到依赖，所以应尽量用最小范围替换，并在产品变更记录中说明原因。切换项目分支时确认所有引用与 groups，避免一个仓库停在旧 revision。

对本地修改，不要直接在 sync 产生的游离状态上长期开发。用 `repo start <topic> --all` 或按项目创建主题分支，记录 `repo diff`，把补丁按问题拆分；需要上游协作时走 Gerrit/代码评审，内部 BSP 补丁则保留许可证头与责任说明。同步前提交或 stash，避免 `repo sync` 覆盖未保存改动。

验收物包括最终 manifest、每个非上游仓库的授权依据、补丁列表和可复现的源提交。供应链角度还应记录依赖来源与哈希，防止同名仓库被替换。若使用 `reference` 镜像，在干净机器仅凭锁定 manifest 与受控镜像重建，是验证 `.repo` 配置是否自洽的最好方法。

### 第 6 课 `【零基础必修】` 顶层目录地图与源码搜索证据

AOSP 顶层目录多，但可以按职责理解：`build/` 是构建规则与工具，`system/` 是底层原生服务与 init，`frameworks/` 包含 Java API、原生框架和资源，`packages/` 是系统应用与输入法，`device/` 是板级产品配置，`vendor/` 是厂商实现，`hardware/` 是 HAL 接口与实现，`external/` 是第三方库，`bionic/` 是 C 库与动态链接器，`kernel/`/`prebuilts/` 中常出现内核或工具链，`out/` 是构建输出而非源码。

```bash
# 在 source build/envsetup.sh 后常用；没有 lunch 时也可用 rg
rg -n "PRODUCT_PACKAGES" device build
rg -n "Android.bp|Android.mk" hardware/interfaces | head
repo forall -c 'git status --short' | sed -n '1,80p'
```

搜索应围绕符号和边界：先找定义再找调用；区分 `Android.bp`/`Android.mk`、接口 AIDL/HIDL、实现、权限、产品包含项与测试。Soong 的 `Android.bp` 由 Blueprint 语法描述，`build/soong` 负责解析和生成 Ninja；`Android.mk` 可能由 Soong/Make 兼容层处理。搜索结果要带文件、行号、提交版本与 grep 条件，不能只截一张图作为结论。

常用来源包括 `cs.android.com` 与本地 `rg`，但 Web 信息可能属于不同分支，应回到本地冻结 manifest 核对。对于 `PRODUCT_PACKAGES`、prebuilt、overlay、SELinux 和 manifest 的交叉定位，使用“谁包含、谁提供、谁授权、谁安装”的链路，而不是只搜一个文件名。闭源模块可能不可见，要查接口文档、厂商交付物和构建日志。

建立自己的搜索笔记：问题、当前分支、候选目录、命中定义、调用链、验证实验。源码修改前检查是否有更好分层：产品配置问题不应硬改 AOSP 核心；资源问题优先 RRO；接口变化需同时更新 VINTF/SELinux/tests；厂商私有逻辑应留在 vendor 边界并遵守许可证。安全、性能与后续升级成本都取决于是否在正确层修复。

### 第 7 课 `【零基础必修】` 互动实验室：lunch、super.img 与救砖决策

本课的离线实验室把两个高频判断做成可反复演练的界面。第一个标签页输入芯片平台、Android 版本和构建变体，输出 `lunch` 三段目标名、重点镜像与磁盘预估，并提示 `adb remount` 在 `userdebug`/`eng` 与 `user` 构建中的可用性差异。第二个标签页根据故障症状推荐串口、pstore、fastbootd、vbmeta 或下载模式，并给出仅限授权设备的只读诊断与安全恢复顺序。

<!-- WIDGET:aosp_bsp_lab -->

工具中的目标名和容量都是教学模型，实际产品名来自 `device/` 产品配置，磁盘需求受源码、ccache、GMS、构建类型和工具链影响。输入不同平台时，记录“为什么目标的架构与产品名不同”“为什么启动后默认只读”“哪些镜像必须在同一版本组合中刷写”。不要把工具当作真实原厂打包器，也不要输入真实签名密钥、串口凭据或私有 SDK 路径。

建议设计三个演练：Cuttlefish Android 15 userdebug 用于安全学习和 CTS；RK3588 设备重点看 boot/vendor_boot/super 与 trust/misc；全志 T527 设备重点看 boot0/U-Boot/env.cfg 与整包。然后故意选择一个不匹配平台的镜像，观察工具是否提示风险。工具无法验证镜像签名、AVB 公钥或分区表，真实操作必须在设备授权与官方文档下进行。

> 红线：`fastboot -w`、擦除分区、写熔丝、刷错 Loader/FEL 镜像都可能造成用户数据丢失或设备不可启动。救砖先抓日志、确认板型与授权、保存原包哈希，再按厂商恢复路径操作；不要用来源不明的“万能救砖包”或绕过 `secure boot` 的方法。

### 第 8 课 `【零基础必修】` adb / fastboot 入门与安全操作边界

`adb` 主要与已启动的 Android 系统、recovery 或调试环境通信，`fastboot` 与 Bootloader/fastbootd 通信；二者不是同一协议，也不能假定任意设备都开放相同命令。开始前核对 USB 设备、序列号、固件、分区表与授权状态，所有命令先做只读查询，记录输出，再决定是否写入。

```bash
adb devices -l
adb shell getprop ro.product.name
adb shell getprop ro.build.type
adb shell getprop ro.build.version.release
fastboot devices
fastboot getvar all
```

多设备连接时用 `-s <serial>` 明确目标，避免把包刷到旁边同类板。`adb reboot bootloader` 只是进入下一阶段，是否允许解锁取决于设备授权与生产安全策略；消费设备解锁可能清空数据并影响保修，工程机也可能已启用 `secure boot`。不要把消费者设备的解锁流程与授权开发板、产线工具混用。执行 `fastboot flashing unlock`、`flashing lock` 或 `erase` 前必须确认板子身份、是否允许、是否影响 efuse/密钥和回退路径。

`adb root` 仅在允许的 `userdebug`/`eng` 构建上可能成功；`user` 构建禁止或限制 root/remount。`adb remount` 依赖 overlayfs 与最新 Android 的禁用 verity 策略，开发便利不能带到正式发布。不要把 `adb` 当唯一日志入口：Bootloader、内核或 early init 崩溃时串口和 pstore 仍然更重要。

验收练习是在自有 Cuttlefish 上完成版本查询、进入 fastbootd、查看分区并退出，不改写关键分区；在授权 RK/全志板上只读串口与下载模式查询，不随便刷写。记录每台设备的 serial、平台、构建类型、授权范围与恢复镜像位置。只有确认命令作用与退出方案，才进入下一阶段的构建系统。

## 阶段二：入门——Soong 编译系统、产品配置与产物解剖（第 9–15 课）

### 第 9 课 `【核心必学】` envsetup、lunch、tapas 与 banchan

`source build/envsetup.sh` 把 `lunch`、`m`、`mm`、`mma`、`tapas`、`banchan` 等函数载入当前 shell。`lunch` 选择 product、release variant 与架构组合；常见三段形式如 `aosp_arm64-userdebug` 隐含产品名、变体和架构信息，而具体名称以本地产品配置和 `lunch` 菜单为准。不同终端不会继承环境变量，CI 每一步也应显式 source 和 lunch。

| 入口 | 常见用途 | 注意点 |
| :--- | :--- | :--- |
| `lunch <target>` | 选择完整产品或通用目标 | 核对输出目录、构建变体与是否启用 GMS/厂商模块 |
| `tapas` | 选择部分 App/模块与目标组合 | 适合局部验证，不等同完整产品发布 |
| `banchan` | 选择更窄的构建目标，如单个 APEX 或组件 | 依赖与安装路径仍需产品配置支持 |
| `m` / `mm` / `mmm` | 按模块、目录或全树构建 | 单编成功不等于系统镜像可发布 |
| `mma` | 构建模块并处理部分依赖/安装 | 仍要验证最终镜像和权限 |

```bash
source build/envsetup.sh
lunch aosp_arm64-userdebug
get_build_var TARGET_PRODUCT
get_build_var TARGET_BUILD_VARIANT
tapas
banchan
```

`user` 是发布变体，通常限制 root、调试与部分可加载模块；`userdebug` 允许更多调试并可能支持 adb root/remount；`eng` 开启最多工程工具但绝不能当作量产交付。不要把 `userdebug` 测试通过的 remount 当成 `user` 也具备。切换 lunch 会改变构建配置，尽量清理或确认旧产物不会再被误用。

固定配置文件 `build/envsetup.sh` 与 `build/make/envsetup.sh` 的路径可能随版本变化，使用本地 `help` 与官方文档。将命令写进脚本时设置 `set -e`、检查退出码，并输出关键 `get_build_var` 以便 CI 追踪。不要盲目在全局 `.bashrc` 自动 lunch，多个产品并发构建会互相污染。

### 第 10 课 `【核心必学】` 全编 m、单编 mm/mmm/mma 与 nsjail 沙箱

全编用于生成完整产品镜像，单编用于快速验证模块。`m` 可在源码根目录按目标构建，`mm`/`mmm` 与目录相关，`mma` 会构建并安装模块及其就近依赖。选择命令前确认模块 name、安装分区、product 是否包含它；一个模块编译成功但没进入 `PRODUCT_PACKAGES`，最终镜像仍然没有它。修改接口时还要同时构建实现、客户端、VINTF、SELinux 与测试。

```bash
m -j8
mm -j8
mmm hardware/interfaces/example -j8
mma packages/apps/Example
m Example
```

现代 Soong/Make 构建常使用 `nsjail` 将部分动作置于受限命名空间和文件系统沙箱，以隔离工具执行。`nsjail` 报错可能来自宿主内核、用户命名空间、`/proc`、临时目录权限、容器 seccomp 或路径过长，不能简单删掉沙箱绕过。先核对官方推荐内核与工具，再查具体失败的 action/命令；在企业容器中可能需要管理员提供兼容运行环境。

并发 `-j` 不是越大越快。若链接阶段 OOM，降低并发、保留失败日志，并检查 Ninja action 与内存压力。单编后若出现安装权限、SELinux label、RRO、overlay 或签名错误，说明模块已编出但产品集成未完成。调试开发板可 `adb push` 或 `adb sync`，但必须确认目标路径、进程重启、权限与 verity/overlay 状态，且只对授权开发设备使用。

验收方式是建立模块—目标—安装路径矩阵：模块 name、源码目录、安装到 system/vendor/product、所属 product、额外权限和测试。用干净构建验证最终镜像中的文件哈希与单编产物一致，再检查 logcat、版本号与功能。不要因单编几十秒成功就跳过全编链接与 OTA 包验证。

遇到构建图不一致时，可查看 Ninja 目标、action 输入输出和 `out/soong/build.ninja` 相关节点，确认模块是否被产品选择、是否因条件关闭、是否用了错误工具链。保留 `SOONG_VERBOSE=1` 等调试输出前先确认不会泄露签名信息；失败日志应包含完整 action 与前置命令。清理问题只针对确认损坏的中间产物，不要动辄删除整个 `out/`，否则会失去定位证据并增加重建时间。

### 第 11 课 `【核心必学】` Soong、Blueprint、Android.bp 与 soong_namespace

Soong 是 AOSP 当前主要构建描述系统，`Android.bp` 使用 Blueprint 语法并由 Go/bootstrap 工具解析；最终生成 Ninja 交给构建执行。`Android.bp` 没有通用编程逻辑，复杂的条件通常由 `select()`、product variables 或独立插件处理。旧 `Android.mk` 仍可能通过兼容层存在，但新代码应优先遵循所在分支规范，不混用互相覆盖的定义。

```bp
soong_namespace {
    imports: ["hardware/example/interfaces"],
}

cc_library_shared {
    name: "libexample_hal",
    srcs: ["src/*.cpp"],
    shared_libs: ["liblog", "libbase"],
    visibility: [":__subpackages__"],
}
```

`soong_namespace` 为源码子树划定命名空间，减少同名模块冲突，并通过 `imports` 引用其他命名空间。使用时要注意产品 include、visibility 与模块解析；并非所有目录都能随便新增 namespace，既有 AOSP 目录通常已有规则。`name` 是全局或命名空间内的模块标识，改名会影响依赖和安装；`visibility` 限制谁可引用，过宽会让耦合失控。

Blueprint 常见错误包括语法少逗号、类型不符、变量未定义、glob 捕获生成文件、重复 name、缺 `defaults` 或禁用条件。运行 `m <module>` 时可查看 Soong 解析错误；不要只删除报错模块，要查调用者。`bpfmt` 等工具可格式化，修改后重新生成/检查；厂商预编译文件应保留许可证和来源记录。

测试策略：为库添加 host/device 单测，为接口更新 AIDL/HIDL 兼容规则，检查 `required`、`vendor_available`/`product_available` 与分区边界。一个模块能否进 vendor 取决于依赖闭包，不允许为了过编译把 system 私有库拉到 vendor。评审时同时看 Android.bp 的依赖、init rc、SELinux、VINTF manifest 与测试，才是完整集成。

### 第 12 课 `【核心必学】` product_config、BoardConfig 与 device.mk

产品定义回答“最终镜像包含谁”，板级配置回答“这个硬件如何构建”。`product_config` 相关内容会生成/描述产品变量，`BoardConfig.mk` 常定义架构、分区、内核、AVB、文件系统和平台开关，`device.mk` 通过继承和变量把模块、文件与属性组合到产品。AOSP 不同版本目录结构变化，但“产品选择—板级硬件—继承链—产物规则”的思想一致。

```make
PRODUCT_PACKAGES += ExampleApp
PRODUCT_COPY_FILES += \
    device/example/common/config.xml:$(TARGET_COPY_OUT_VENDOR)/etc/config.xml
PRODUCT_PROPERTY_OVERRIDES += \
    ro.example.feature.enabled=1
VENDOR_SECURITY_PATCH := 2026-12-05
```

`PRODUCT_PACKAGES` 决定预装模块，但模块必须可解析、安装路径合法且被分区依赖允许。`PRODUCT_COPY_FILES` 只适合静态文件，注意源/目标路径、owner、权限和 SELinux context；复杂文件应定义 `prebuilt_etc` 等模块并声明 owner/group/mode。重复复制同一目标会冲突。`PRODUCT_PROPERTY_OVERRIDES` 会影响系统属性，不得用来绕过安全控制、隐藏采集或伪造构建来源；属性命名应遵循分区与命名空间规则。

`VENDOR_SECURITY_PATCH` 反映 vendor 镜像的安全补丁级别，必须与实际原厂安全补丁一致，不能随意填未来日期。产品继承通常涉及 `$(call inherit-product, ...)`、mainline、GSI、Treble 与动态分区设置；改动继承顺序可能导致大量模块进入或消失。使用 `get_build_var`、`dumpvar` 或生成的 product config 对比改动前后差异。

安全策略是 product 不依赖未声明的 vendor 库，vendor 不反向依赖 system 私有库；`PRODUCT_SOONG_NAMESPACES`、manifest 与 VINTF 共同维持边界。改动后至少执行 product config 生成、单模块构建、全编、镜像检查和启动测试。将“为什么预装、谁负责更新、权限/隐私影响”写进产品评审，避免把 demo 包误入量产。

### 第 13 课 `【核心必学】` RRO、静态 Overlay 与资源定制

RRO（Runtime Resource Overlay）是在运行时按 Overlayable 与策略覆盖目标包资源的机制；静态 Overlay 在构建时把资源合入，适合必须冻结的默认配置。两者不是“随便改别人资源”的后门：target 需声明可覆盖身份，overlay 需有正确 manifest、targetPackage 与优先级，分区和签名也必须合法。

```xml
<overlay android:targetPackage="com.example.target"
         android:targetName="AppTheme"
         android:isStatic="false"
         android:priority="10" />
```

```xml
<resources>
    <string name="app_title">Release Assistant</string>
    <color name="brand_primary">#145DA0</color>
</resources>
```

资源 ID、qualifier、字符串格式化与语言方向必须兼容；只改默认 `values` 可能让多语言回退不一致。Overlay 的 AndroidManifest、`overlayable.xml` 与产品预装关系要审查。升级目标 App 时若资源被移除或改名，overlay 必须回归；大量 overlay 也会增加包体和启动时资源解析成本。

调试可在 userdebug 上安装授权 overlay，并通过 `cmd overlay list`、`cmd overlay enable/disable` 验证；涉及系统签名或目标分区时按官方条件构建。命令和权限随 Android 版本变化，以当前设备帮助为准。不要用 overlay 修改安全关键文案、隐藏真实权限说明或伪造系统版本。

验收要覆盖：默认主题与夜间、中文与 RTL、不同屏幕密度、未安装 overlay 的回退、目标 App 更新后的兼容。静态与动态只选一种作为主策略，避免双重覆盖难以追踪。RRO 配置应进入产品包与 OTA，不能只留在开发机 `adb install`；最终在 `user` 正式包中检查生效结果。

### 第 14 课 `【核心必学】` ccache 与 RBE 加速的正确姿势

`ccache` 缓存 C/C++ 编译器结果，适合频繁切换分支、清理产物或重复构建；它不能弥补错误工具链、频繁变化的绝对路径或不可重现参数。RBE（Remote Build Execution）把编译动作分发到受控远程执行环境，适合大型团队，但涉及源码/产物传输、认证、平台一致性、网络与数据合规，不能把它当免费的无限 CPU。

| 加速方式 | 适用场景 | 主要风险 |
| :--- | :--- | :--- |
| 本地 ccache | 单机重复编译 C/C++ | 缓存失效、磁盘满、密钥/敏感源码共享 |
| RBE | 多人、大源码批量构建 | 远端权限、数据边界、工具链不一致 |
| 增量 out | 小改单模块 | 损坏输出导致假成功，切换配置污染 |
| 并行度优化 | 内存充足的机器 | 并发过高触发 OOM 与 I/O 抖动 |

```bash
export USE_CCACHE=1
export CCACHE_DIR=/build/ccache
ccache -M 100G
ccache -s
# 具体 RBE 开关以当前 AOSP 官方 build/soong 文档为准
```

`USE_CCACHE` 的名称和生效方式在不同 Soong/AOSP 版本中有变化，必须查本地源码和官方文档。容量设置要留出源码、out、镜像与系统空间；定期查看命中/未命中与淘汰统计。不要把未受信 PR 的产物写入共享缓存，也不要缓存含签名密钥路径或敏感构建环境的对象。签名动作不应为了加速被缓存或跳过。

可复现性要求记录编译器、工具链、环境变量与源提交；若 ccache 命中却得到不同二进制，检查时间戳、路径映射和编译器版本。RBE 需为工具链做摘要、验证输出完整性，并限制谁能读写远端对象。验收比较“清理 out 后重建”和“增量构建”的关键产物/测试结果，不能只看到绿色输出就认为一致。

缓存安全还应包含生命周期管理：定期统计容量、淘汰率和损坏对象，升级编译器后重建或隔离旧缓存，任务结束清理临时凭据与源码映射。共享缓存必须按项目/权限隔离，外部贡献者的不可信构建不能污染正式发布缓存。若怀疑缓存投毒，立即停止发布、切换干净缓存重建、比较产物哈希与测试签名，并保留审计日志，而不是删日志后重跑掩盖。

### 第 15 课 `【核心必学】` 解剖 out/target/product 的整套产物

构建完成后不要只拿最大的 `super.img`。`out/target/product/<device>/` 中通常有各分区镜像、符号、目标文件、`target_files` 与 OTA 中间产物；具体文件随 Android 版本变化。镜像是否可发布、能否刷入、是否带正确签名、是否与设备分区表匹配，都要分别验证。

| 产物 | 作用 | 核验重点 |
| :--- | :--- | :--- |
| `boot.img` / `init_boot.img` | 内核或通用启动镜像/init 相关分区 | Android 13+ 的 init 放置变化，需与设备 First API 匹配 |
| `vendor_boot.img` / `dtbo.img` | vendor boot、设备树 overlay | 板型、DTB、模块与分区版本一致 |
| `vendor_dlkm.img` / `system_dlkm.img` | vendor/system 可加载内核模块 | 模块签名、linker 依赖、AVB 与文件系统 |
| `system.img` / `vendor.img` / `product.img` | 逻辑分区内容 | 分区组、稀疏格式、文件权限与 SELinux |
| `super.img` | 动态分区容器 | 分区表、容量、槽位、metadata 与镜像组合 |
| `target_files.zip` | 重签与 OTA 输入 | 必须包含完整产品信息与原始密钥元数据 |

```bash
find out/target/product -maxdepth 2 -type f -name '*.img' -printf '%p %s\n' | sort
ls -lh out/target/product/<device>/target_files*.zip
```

检查镜像可用 `file`、`unpack_bootimg`、`avbtool info_image`、`lpunpack` 等工具，但使用前确认工具与镜像版本兼容。稀疏镜像需 `simg2img` 转 raw 或由工具直接处理。校验哈希要与构建记录对应；带 `test-keys` 的产物只用于开发验证，不能发布给用户。不同分区可能由不同编译/签名流程生成，不能把旧 `vendor_boot` 配新 `system` 后只凭能开机判断合格。

归档应包含源码 manifest、产品名、变体、构建命令、签名模式、SBOM/依赖、测试报告、镜像哈希和恢复包。开发产出与正式发布目录隔离，限制访问和保留时间。下一步进入启动链与动态分区，学会让这些镜像在正确位置被正确引导。

## 阶段三：进阶——启动链、动态分区、刷机与救砖（第 16–22 课）

### 第 16 课 `【核心必学】` ARM64 完整启动接力：TF-A、OP-TEE、U-Boot 与 Linux

典型 ARM64 启动链从 SoC BootROM 开始，按平台设计加载下一阶段。常见层次可概括为 BootROM → ARM Trusted Firmware（如 `TF-A` 的 `BL2`、`BL31`）→ 安全世界 `OP-TEE` → 非安全世界 U-Boot（含平台早期 `SPL`）→ Linux Kernel/DTB（可打包为 `FIT` 或压缩的 `Image.lz4`）→ initramfs/`first_stage_init` → init → Zygote → SystemUI。具体顺序、镜像边界和安全世界通信因 SoC BSP 而异，但“信任逐级建立、职责逐级移交”的原则一致。

`BL2` 常负责早期平台初始化与下一阶段加载，`BL31` 提供运行时服务与 PSCI，`OP-TEE` 提供可信执行环境；`SPL` 是 U-Boot 的早期精简阶段，`FIT` 可承载 kernel、DTB、initramfs 与签名元数据，`Image.lz4` 是压缩内核形式。把这些名词堆在一起没有意义，要能回答每一级“谁验签、谁传参、谁打印、出错时还能不能用 UART/下载模式”。

```text
BootROM
  -> platform early firmware / TF-A BL2
  -> TF-A BL31 + OP-TEE
  -> U-Boot / SPL
  -> FIT or Image.lz4 + DTB
  -> Linux kernel -> first_stage_init -> init -> Zygote -> SystemUI
```

调试按最远日志定位：完全无输出可能是供电、启动介质、BootROM/早期固件或串口；TF-A 后停可能安全固件、OP-TEE 或内存参数；U-Boot 停可能引导介质、环境、FIT 或 DTB；kernel 停可能驱动、根文件系统、dm-verity 或模块；`first_stage_init` 停可能 fstab、逻辑分区与 AVB；Zygote 停则查 SELinux、VINTF、服务依赖与 framework。每次改一层后只刷匹配的镜像并记录版本，避免多变量同时改变。

为了把分层变成证据，可在串口记录中标注电源/复位、TF-A 打印、OP-TEE 初始化、U-Boot 版本、DTB 模型、kernel command line、init 与 Zygote PID。对照设备树 compatible、memory/reserved-memory、时钟、电源域和串口引脚，确认日志来自目标硬件而不是旧镜像。若 TF-A/OP-TEE 版本变化，应同时核对安全固件、签名和分区表；若只改 DTB，也要确认 dtbo/vendor_boot 与 kernel 的组合。任何 bootloader/安全固件替换都先在自有板与官方恢复包验证。

### 第 17 课 `【核心必学】` Android 13–15 镜像拆分、init_boot 与 dlkm

Android 13 以后，通用 ramdisk/init 被拆到 `init_boot.img`，生产设备通常需按目标 First API 和设备设计使用 `boot.img`、`init_boot.img`、`vendor_boot.img` 的组合。GKI（Generic Kernel Image）使核心内核可由 Google 提供，而厂商通过 `vendor_boot`、`vendor_dlkm` 承载设备特定模块与配置；是否启用 GKI、模块签名和分区布局完全由产品配置决定。

`dlkm` 是可加载内核模块集合，`vendor_dlkm` 通常放 vendor 模块与相关文件，`system_dlkm` 放 system 侧模块；`vendor_boot.img` 可包含 vendor ramdisk、DTB、bootconfig 等内容，`dtbo.img` 承载设备树 overlay。`vendor_boot`、`boot`、`init_boot`、`vendor_dlkm` 与 `system_dlkm` 必须配套，不可把不同版本的文件混刷。

```bash
unpack_bootimg --boot_img out/target/product/<device>/init_boot.img --out unpack-init
avbtool info_image --image out/target/product/<device>/vendor_boot.img
ls -lh out/target/product/<device>/*_dlkm.img
```

不同设备/工具版本命令参数会变化，先查工具帮助和官方文档。检查 `fstab`/`first_stage_mount` 的分区名、文件系统、slot、logical partition 与挂载选项；从 Android 12/13 起 first-stage init 负责 early mount 与动态分区加载。`fstab` 中的条目、dtbo 与 product/vendor 配置若不匹配，会出现“镜像明明刷入但 first-stage mount 失败”。

安全上，加载模块必须匹配内核 vermagic、签名和分区策略。不要把 `kernel` 模块从 `vendor_dlkm` 随手拷贝到 `system_dlkm`；不要把生产设备可加载模块控制关闭来“解决”验证错误。验收要从串口看 init 挂载、检查 `/proc/modules` 或模块加载日志、验证 OTA 更新后所有分区仍与同一 build fingerprint 配套。

### 第 18 课 `【核心必学】` 动态分区：lpunpack、lpmake 与 super.img

动态分区把 system、vendor、product、odm 等逻辑分区放进 `super` 物理容器，通过 metadata 描述分区表和大小。`lpunpack` 可查看/解包 `super.img`，`lpmake` 用分区大小、group、metadata 和镜像重新打包。它解决固定分区空间浪费，但也让分区表、槽位和 metadata 成为启动关键，不能把 `super.img` 当普通 tar 包随意压缩。

```bash
lpdump --info super.img
lpunpack super.img unpacked/
lpmake --metadata-size 65536 --super-name super \
  --metadata-slots 2 --device super:<size> \
  --group main:<group-size> \
  --partition system:readonly:<system-size>:main \
  --image system=system.img --output super.repacked.img
```

命令字段随工具版本与设备配置变化，以上只展示结构。大小必须考虑 metadata、slot、group、alignment、稀疏格式和保留空间；重打包必须保持目标分区表、slot 数与 group 配置一致。先备份原 `super.img` 和分区表，核对哈希、文件大小、sparse/raw 类型，只在授权开发板验证。

动态分区不是“空间随便扩大”：物理存储容量、每个 group 的最大大小、`super` 槽位、OTA 复制空间与 metadata 都会限制。扩容后若 metadata 未更新、分区跨越物理边界或 AVB hash 不匹配，设备会卡在 first-stage init。使用 `lpdump` 比对原始与修改后的 metadata，不要把 AOSP 通用镜像直接塞进厂商设备而忽略 board header。

验收：解包后检查每个镜像名、大小、文件系统、SELinux labels、哈希；用 `lpmake` 重打包但内容不改时，确认 metadata 合理、能刷入、能启动、能读回；再做一次单分区替换测试。所有验证限定在自有/授权样机，不在生产个人设备上尝试。

### 第 19 课 `【核心必学】` A/B 槽位、Virtual A/B 与 fastbootd

A/B 设备维护两个系统槽位，更新时写入非活动槽位，成功后再切换；它减少升级停机，但需要足够镜像空间。Virtual A/B 在部分 Android 版本中用 COW（copy-on-write）快照在共享数据分区暂存变更，合并后释放空间，从而降低双份完整分区占用。具体机制、支持条件和是否启用由产品配置、芯片 BSP 与 Android 版本决定，不能仅凭术语假设所有设备一样。

`fastbootd` 是用户空间 fastboot，可动态访问逻辑分区和更新流程，适合授权开发机上查看/刷新分区。进入 `fastbootd` 与 Bootloader fastboot 的输出不同，`fastboot getvar current-slot`、`fastboot getvar is-userspace` 可辅助确认。不要把 `fastboot reboot fastboot` 当作无风险操作，先确认设备支持、分区布局和恢复路径。

```bash
fastboot getvar current-slot
fastboot getvar is-userspace
fastboot reboot fastboot
fastboot getvar is-userspace
```

Virtual A/B 设备常见的 `super` 空间计算要包含 current、inactive 或 COW 临时需求，以及 OTA 合并空间。若 `lpmake` 把分区做得过满，快照无法应用会导致 `update_engine` 失败。OTA 测试必须从指定旧版本升级到目标版本，检查 snapshot merge、重启次数、回滚槽位、用户数据保留和最终 `super` 状态。

排障先看 `update_engine` 日志、`logcat -b all`、`fastboot getvar` 和 metadata，不要一上来 `fastboot -w`。在测试设备上可验证切换槽位并切回，但必须了解设备是否保存 slot 标记与是否擦除数据。生产设备上不可随意解锁或切槽；安全策略、bootloader 锁定状态、AVB 与产品认证可能限制这些操作。验收应记录机型、slot 数、Virtual A/B 开关、数据分区容量、升级结果和回滚方案。

### 第 20 课 `【核心必学】` AVB、vbmeta、dm-verity 与 rollback_index

AVB（Android Verified Boot）用 vbmeta 中的描述符、公钥和签名验证 boot/system/vendor 等镜像完整性；dm-verity 对块设备建立哈希树，发现运行时篡改。`rollback_index` 用于防回滚，如果旧版本的安全版本号低于设备/熔丝记录，可能无法启动。不同平台对 rollback index 的存储、升级与熔丝策略不同，写入前必须按官方文档确认，不能为了调试随意改 AVB 或熔丝值。

| 验证层 | 验证什么 | 常见失败现象 |
| :--- | :--- | :--- |
| Bootloader/AVB | 引导镜像签名、vbmeta 链与 rollback | 红/黄状态、拒绝启动或进入 recovery |
| dm-verity | 只读分区块级完整性 | I/O 错误、分区损坏或 remount 后验证失败 |
| dm-verity + overlayfs | 开发调试的临时覆盖 | user 构建不允许、重启恢复原样或调试接口不可用 |
| rollback_index | 版本防回滚 | 降级包被拒绝，需理解官方恢复策略 |

```bash
avbtool info_image --image vbmeta.img
avbtool verify_image --image vbmeta.img
adb shell getprop ro.boot.veritymode
adb shell getprop ro.boot.verifiedbootstate
adb shell getprop ro.boot.vbmeta.digest
```

`adb remount` 在现代 AOSP 常依赖 `adb disable-verity`、overlayfs、userdebug 与 reboot；它只应用于短期授权调试，成功后改动可能在重启或 OTA 被清除，user 构建不可假定支持。不要把“关闭验证”作为长期方案，不要修改生产设备 rollback_index/熔丝来装旧包。修改分区后需要按产品流程重签 vbmeta 并验证 AVB 链，而不是用 `fastboot --disable-verity` 掩盖。

验收要从串口/属性确认 verified boot 状态、verity mode、vbmeta digest，再检查 `adb remount` 的构建类型与结果。升级/回滚测试不要误用降级绕过；验证目标版本安全补丁和 rollback index 合规。若出现 dm-verity 错误，先比对镜像哈希与重签记录，别急着重刷全部分区。

### 第 21 课 `【核心必学】` UART serial、dmesg、pstore 与 ramoops

串口是 Bootloader、早期内核和 early init 的“黑匣子”。只接 UART TX/GND/RX 时，必须先确认板端电平是 1.8V、3.3V 还是其他规格；**VCC 通常不要接**，错误电压可能烧毁 SoC。常见 RK 调试串口为 1500000，其他平台可能是 115200，必须以硬件文档为准。串口日志应保存时间、设备序列、固件哈希和完整启动，不要只截最后一行。

```bash
picocom -b 1500000 /dev/ttyUSB0
# 或
python3 -m serial.tools.miniterm /dev/ttyUSB0 1500000
adb shell dmesg
adb shell logcat -b all -d
```

`dmesg` 反映内核消息，`logcat` 包含 system/main/crash 等缓冲区，`pstore` 可在支持的平台上保存崩溃/重启前日志，后端可为 `ramoops`（保留内存）或其他机制。是否启用、挂载位置与保留大小取决于内核配置和设备树，不是每块板默认都有。查看 `/sys/fs/pstore`、`/proc/pstore` 或平台文档；读取后保存再清理，避免覆盖下次现场。

串口日志要分阶段：无任何字符可能是供电、线序、波特率、BootROM 或固件；固定停在某 bootloader 提示查下一阶段镜像；kernel panic 保留完整 oops/调用栈；early userspace 失败要看 first-stage init；SystemUI 循环则需 logcat、SELinux 与系统服务。不要用猜测替换关键证据，也不要上传包含密钥、序列号、客户数据的完整日志到公共渠道。

建议在实验室搭建串口服务器或可靠 USB TTL，确保地线共地、隔离与防静电。调试时同步记录设备树、内核、U-Boot 与 ramdisk 哈希。通过串口打断启动进入 U-Boot 命令行的行为可能受安全配置限制；只对自有/授权设备使用，且不得绕过 `secure boot` 或访问未授权生产设备。

串口采集脚本应从设备上电前开始并持续到系统稳定，按时间戳保存原始字节，避免终端软件把重复行去重或截断。日志中包含异常重启时，先核对 pstore/ramoops 是否有上次崩溃、查看 reset reason 与 PD/时钟驱动，再判断是软件 panic、看门狗还是供电抖动。复现实验记录每轮镜像哈希、温度、负载和 SD/eMMC 状态；同一块板连续无日志时也检查电源轨与启动介质，而不是只改软件。抓到的日志先脱敏再共享，保留原始受控副本用于审计。

### 第 22 课 `【核心必学】` 卡 Logo、循环重启与变砖的五步救砖 SOP

救砖的第一原则是停止盲目重刷。先固定现场：设备型号、硬件版本、最后写入的镜像、操作命令、串口完整输出、是否能进 fastboot/下载模式、是否有官方原包和签名恢复工具。五步 SOP 可概括为“确认目标 → 选择最低风险通道 → 保存日志与哈希 → 恢复已知良好组合 → 验证并复盘”。

```text
1. 确认板型/授权/供电/串口/恢复包哈希
2. 能进系统：adb 只读抓日志；能进 fastboot：getvar 查槽位与状态
3. Bootloader/内核早期：UART + pstore；下载模式：MaskROM/FEL 视平台文档
4. 只刷匹配的原厂签名包或已知良好镜像组合，不混用版本
5. 恢复后核验 AVB、分区、版本、SN/MAC/efuse 记录并复盘根因
```

能进入 fastboot 不代表应执行 `fastboot -w`；先查 current-slot、build fingerprint、AVB 与错误，确认只是某个分区错误还是分区表被破坏。若 last known good 需要回滚，先确认 rollback_index 是否允许；被防回滚拒绝时按厂商官方恢复路径，不应擦除熔丝或修改安全芯片。黑砖时需使用官方 `Loader`/`MaskROM` 或 `FEL` 路径，且确保供电、USB 数据线、驱动和目标芯片匹配。

RK 与全志的下载工具后文详讲，但通用规则相同：不跨芯片刷 Loader/boot0，不用来源不明的“万能固件”，不把个人设备或客户设备当作实验品。恢复后至少验证串口、启动、触摸/显示、Wi-Fi、音频、传感器、SN/MAC、OTA 与签名状态。把事故原因归属到镜像、分区、签名、bootloader、kernel、SELinux 或硬件，并将最小复现写入复盘。

为救砖演练准备一张不可变清单：设备序列与板卡版本、允许使用的恢复模式、官方原包路径与哈希、串口参数、电源适配器、USB 线、可用槽位/分区备份、联系人以及禁止动作（例如禁止写 efuse、禁止 `fastboot -w`、禁止刷未知 Loader）。操作时一人执行一人核对命令与目标序列，任何输出 “waiting for device” 时先确认状态而不是盲目重复。恢复后若发现 SN/MAC、校准数据或安全状态异常，应停止入库并走返修，不以“能开机”判定成功。

## 阶段四：深入——瑞芯微（RK）与全志（Allwinner）双原厂 BSP 实战（第 23–32 课）

### 第 23 课 `【进阶精通】` 瑞芯微芯片家族与合法 SDK 获取

瑞芯微 RK 平台覆盖从入门平板/工业控制到高性能边缘计算的多代 SoC。常见型号如 `RK3399`（双大核 Cortex-A72 + 四小核 A53）、`RK3566`/`RK3568`（四核 A55，后者常带丰富工业接口）、`RK3576` 与 `RK3588`（多核高性能、多屏和更强 NPU/多媒体）。具体 CPU/GPU/NPU 规格、接口、ISP 与视频能力以对应 datasheet 和官方文档为准，不能只靠型号数字推断所有板卡功能。

| 平台 | 常见定位 | BSP 学习重点 |
| :--- | :--- | :--- |
| RK3399 | 较早的高性能应用/工控 | 多核调度、传统 Android BSP、显示与多媒体 |
| RK3566 / RK3568 | 主流边缘计算、商业显示、工业终端 | 接口扩展、NPU、Android/Linux 双生态 |
| RK3576 / RK3588 | 更高性能与多屏/AI 场景 | 启动链、动态分区、GKI/内核版本、量产认证 |

SDK 必须从芯片原厂、正式授权代理或板卡厂商提供的渠道取得；访问前确认账号、许可证、支持周期和对应芯片/板卡版本。公开 GitHub 可提供部分 U-Boot、内核和工具，但不等于完整 Android 商业 BSP 或认证材料。不要传播 NDA 源码、密钥或客户定制补丁，也不要从论坛下载来路不明的完整 SDK 压缩包。

拿到 SDK 后先读 release notes、版本矩阵、已知问题、硬件差异与烧录说明，核对芯片型号、DDR、eMMC、PMIC、Wi-Fi、屏幕与摄像头。SDK 目录常包含 bootloader、kernel、Android/系统、外部组件、工具和文档；`rk_android` 等命名因厂商交付方式不同而变化，不要硬改目录名假装适配。未经授权不要对未知设备尝试 Loader、MaskROM 或 efuse 操作。

团队接管 SDK 时建立资产卡：合同/许可证范围、允许使用的项目、SDK 获取渠道与校验、支持联系人、源码分支、预编译 blob 清单、开源与第三方许可证、补丁仓库和到期/维护策略。把厂商更新包放到只读制品库，由负责人审核后再合并，不在任意成员桌面扩散压缩包。若 SDK 含 NDA 材料，限制访问并禁止提交到公开仓库；产品量产后仍需按合同保留对应源码与取证材料，避免供应链审计时无法解释镜像来源。

### 第 24 课 `【进阶精通】` RK Android SDK、rk_android 与 build.sh

RK Android SDK 通常将 U-Boot、内核、Android 系统、器件固件与打包工具组合在一起。`rk_android` 是常见源码组织名或 Android 部分所在语义，不是万能命令；实际布局取决于芯片代数与交付版本。进入 SDK 后先阅读顶层 README、`build.sh -h` 或板厂脚本，核对默认 lunch/product、输出目录与所需环境。不要直接把 AOSP 的通用命令照搬，原厂构建往往封装了 U-Boot、kernel、resource、rootfs 和 `update.img` 打包。

```bash
# 参数因 SDK 版本而异，执行前先读 build.sh -h 与厂商 README
./build.sh -h
./build.sh lunch
./build.sh -U
./build.sh -K
./build.sh -A
./build.sh -u
```

常见选项可能分别构建 U-Boot、kernel、Android 与完整 update 包，但字母和组合必须以当前 `build.sh` 为准。修改设备树后只编 kernel，修改 bootloader 后只编 U-Boot，变更 Android 框架再编系统；最后仍需生成一致的整包。不要凭记忆输出参数，尤其不要在板厂脚本默认使用 `sudo` 或改宿主全局配置时盲跑。

SDK 包含预编译 `rkbin`、DDR 初始化、Loader blob、安全固件与工具；这些二进制可能受许可证保护，不能反编译用于绕过安全机制。源码树里还要区分 `kernel`、`u-boot`、`device`、`external`、`frameworks`、`hardware`、`rkbin` 与输出。构建日志要保存完整命令、提交、产物哈希和分支，不要只保存终端截图。

验收是在 Cuttlefish 或授权 RK 板上完成“只读获取当前版本—单编 U-Boot/Kernel—产物替换—整包构建—恢复原镜像”的闭环，不改变熔丝或发布签名。核对 output 中 `trust.img`、boot、rootfs/super、misc 与 parameter 是否配套；如果任意镜像哈希或分区大小变化，先在开发环境解释原因。

### 第 25 课 `【进阶精通】` RK 分区与固件：MiniLoaderAll、trust.img、misc.img

RK 平台启动与烧录通常涉及 `MiniLoaderAll`（早期 Loader 组合）、`trust.img`（安全世界/Trusted Firmware 相关镜像）、`misc.img`（bootloader 消息/恢复指令与 A/B 控制相关）、`parameter.txt`（分区表）、boot/recovery/system/vendor 等分区，最后由打包工具生成 `update.img`。不同芯片/Android 版本可能使用 `uboot.img` 或不同安全固件布局，文件存在不代表可以跨板使用。

```bash
# 只读检查示例：先用官方工具，确认芯片与镜像版本
./rkImageMaker -unpack update.img unpacked/  # 参数名以实际工具 -h 为准
cat unpacked/parameter.txt
sha256sum unpacked/*.img update.img
```

`parameter.txt` 定义分区名、offset、size、文件系统等，必须与设备物理存储、GPT/分区组、super 动态分区和打包工具一致。`misc.img` 常由 bootloader 读取启动命令、恢复/wipe 状态或 A/B 元数据；随意清空 `misc` 与擦除用户数据不是一回事。`trust.img`/安全固件包含的密钥和签名只由授权渠道提供，不能替换成来源不明的镜像以关闭 `secure boot`。

解析 `update.img` 时先确认工具版本、芯片代数和封装格式。镜像包可能包含 file list、checksum、签名、分区镜像与 metadata，不能简单当 zip。检查包内文件后与原厂发布说明对照；如果解包后重打包导致 header、校验或签名变化，应在授权设备验证并能恢复。不要把 `MiniLoaderAll` 当作通用救砖 loader，MaskROM 工具可能还需要特定 DDR 初始化或下载 bin。

量产时还要保留每块板的分区配置、固件版本、序列号与烧录日志。升级或维修只能使用对应产品/芯片/存储配置的官方包；跨板使用错误分区表可能破坏 GPT、bootloader 与用户数据。若出现 “download boot fail” 或 “check chip match fail”，先核对驱动、线缆、进入的下载模式、芯片 ID 与镜像匹配，不要反复强行写。

### 第 26 课 `【进阶精通】` RK 烧录与救砖：MaskROM、Loader、RKDevTool 与命令行

RK 常见烧录模式包括 `Loader` 与 `MaskROM`。Loader 依赖可运行的部分引导程序，进入快、风险相对低；MaskROM 是 SoC 内部 BootROM 下载模式，常用于引导损坏或无法进入 Loader 的恢复，但具体进入条件、短接点和工具版本以板卡/芯片文档为准。`RKDevTool` 用于 Windows 图形烧录，Linux 可用 `upgrade_tool`、`rkdeveloptool` 等官方或社区认可工具，功能有重叠但命令/协议支持不完全相同。

```bash
# 仅对自有/授权设备；先列出设备，不执行写入
upgrade_tool ld
rkdeveloptool ld
rkdeveloptool rci
```

读取芯片信息、Loader 版本、存储容量与 security state 后，明确使用整包还是单分区。整包 `update.img` 适合恢复已知良好构建；单分区刷写适合调试，但必须保证与其余分区版本一致。写入命令可能因版本不同而变化，本文不提供通用“一键强刷”；按厂商工具 `-h` 与板卡说明选择，先备份能读出的关键分区，并确认不会写入 efuse。

进入 MaskROM 前核对供电与 USB 线序，不要短接未知引脚。若短接点错误可能造成短路或损坏；没有硬件经验时使用板卡官方按键/测试点并防静电。工具识别到芯片并不代表目标存储、Loader 与固件匹配；核对 chip ID、DDR、storage、secure boot 与签名要求。对受安全启动保护的设备，绕过校验既可能失败也违反合规边界。

救砖验证包括：串口能完整启动、fastboot/系统可读回、分区表一致、SN/MAC 保持、OTA 可用、AVB 状态正确。记录从哪一步由黑砖恢复、使用了哪个工具版本和包哈希，形成复盘。不要将临时通过 MaskROM 刷入视为长期生产流程；量产线应有受控烧录站、身份认证、设备绑定与错误处理。

RK 烧录工具会缓存配置、设备列表或上次镜像路径，工位切换产品时要在开始前核验目标芯片、存储容量、固件版本和操作日志，不能沿用上一位操作员的勾选项。对只读查询、Loader 下载和整包写入定义不同权限；量产座席不应拥有修改熔丝或未授权调试命令的权限。批量失败按错误码分类隔离，保留串口/USB 枚举、设备序列与工具日志，避免反复重试损坏接口或掩盖批次性供电、DDR、存储问题。

### 第 27 课 `【进阶精通】` RK 硬件加速栈：RGA、MPP 与 RKNN/NPU

RK 平台常提供 `RGA`（Raster Graphic Acceleration，2D 缩放/旋转/格式转换等图形加速）、`MPP`（Media Process Platform，硬件编解码/图像处理框架）与 `RKNN`（Rockchip Neural Network 工具链与运行时，用于 NPU 推理或部分芯片 AI 加速）。能力随 SoC 型号、内核驱动、libdrm/OpenCL 与 Android HAL 封装不同，必须查对应型号能力矩阵。

| 组件 | 典型用途 | 集成检查 |
| :--- | :--- | :--- |
| `RGA` | 图像缩放、裁剪、旋转、格式转换 | 驱动/内核节点、权限、gralloc/dmabuf 格式、并发与性能 |
| `MPP` | H.264/H.265 等硬编解码与帧处理 | codec 白名单、buffer 生命周期、错误恢复、版权/DRM边界 |
| `RKNN` / NPU | 模型转换、量化、推理、零拷贝集成 | 算子支持、量化精度、内存带宽、热降频与 SDK 版本 |

```bash
# 只读观察设备文件和版本，具体接口以 SDK/内核文档为准
ls /dev | grep -E 'rga|mpp|dri|npu' || true
cat /proc/version
adb shell getprop | grep -iE 'rga|mpp|rknn|npu' || true
```

集成多媒体时先确认 buffer 格式与 ownership：相机、surface、dmabuf、GPU、RGA 和编码器之间跨组件传帧，错误同步会造成花屏、卡顿或泄漏。不要为追求速度把私有驱动和库以不兼容许可证打包；不要把 Widevine/HDCP 等受保护内容绕过硬件安全链路。RKNN 模型转换应记录原始模型来源、量化数据集、评估指标、输入输出与版本，不能只看 demo 能跑一张图。

验收包含功能正确、并发稳定、专业性能采集和异常恢复：连续 30 分钟编解码不泄漏，分辨率与码率覆盖目标场景，RGA 与 GPU/CPU 不产生忙等，NPU 热降频后延迟可解释。对比关闭硬件加速时的输出、延迟和功耗；若使用 vendor 私有库，保留许可证、ABI、符号和版本清单。最后检查 Android HAL/Codec2、媒体权限、DRM 合规与 CTS/VTS 相关项。

### 第 28 课 `【进阶精通】` 全志芯片家族与 longan、brandy、tina 三套 SDK

全志 Allwinner 面向消费、工业与车载的 SoC 包括 `H616`/`H618`、`A133`、`A523`、`T507` 与 `T527` 等；型号对应 CPU/GPU/NPU、显示、摄像头、接口与长期供货能力不同，不能仅凭一个数字判断 Android 版本或认证状态。研究全志 BSP 应先区分三类 SDK：`longan` 常指较新的 Android/Linux 统一平台树；`brandy` 侧重 bootloader（如 U-Boot/早期引导）及相关组件；`tina` 常用于 Linux 系统/板级 SDK。命名与分支随芯片代际变化，以厂商文档为准。

`T527` 等平台可能具有多核应用处理器、图形/多媒体与 AI 加速能力，具体适合工业、商业显示或边缘终端；Android 产品还需处理 GMS/认证、安全启动和分区要求。先拿到官方/授权 SDK、release notes、硬件原理图、DDR 与 PMIC 配置、烧录说明，再决定研究路径。社区 linux-sunxi 资料有助于理解开源 U-Boot/内核，但不能代替原厂 Android BSP。

```bash
# 只记录 SDK 形态与可用文档，不在未知目录自动执行脚本
find . -maxdepth 2 -type d | sort
git -C <sdk-repo> describe --always --dirty
./build.sh -h
```

`longan`、`brandy`、`tina` 之间有共享代码也有独立 release，复制补丁时要确认源/目标分支、编译脚本、内核版本、工具链和配置文件。不要把 RK 的 `parameter.txt`、RKDevTool 或 `trust.img` 直接搬到全志；同样不要把全志 `env.cfg`、`sys_config.fex` 当成 AOSP 标准配置。硬件 BSP 是强绑定关系，跨平台只复方法论。

合规上，原厂 SDK 和 NDA 文档不得公开传播，固件包不得包含未授权 DRM keybox 或个人证书。开发阶段记录每次配置差异、FEL/串口参数、boot0/U-Boot 版本和原厂恢复包哈希。量产前再核对认证与安全启动要求；如果只有社区支持而没有合法授权，应只做公开资料允许的学习与自有硬件适配。

### 第 29 课 `【进阶精通】` 全志编译配置：u-boot-sunxi、boot0、env.cfg 与 dragon/pack

全志底层通常涉及 `u-boot-sunxi` 源码/分支、芯片相关的 `boot0` 或 SPL 阶段、设备树 `board.dts`、环境配置 `env.cfg`、旧平台遗留的 `sys_config.fex` 与打包工具。`sys_config.fex` 是历史配置体系，较新平台更多转向设备树与不同配置工具，不能把旧教程的 fex 修改当成所有新芯片标准。`dragon` 或 `pack` 常作为厂商构建/打包入口，具体命令以所选 SDK 文档为准。

```bash
# 示例流程，工具名、目录和参数必须由厂商 README 校验
./build.sh config
./build.sh
./build.sh pack
```

`u-boot-sunxi` 的 defconfig、环境 offsets、boot0/SPL、PMIC/DDR 参数与启动介质有关；`env.cfg` 可定义 boot 命令、串口和控制台行为，修改时注意语法、编码和安全策略。`board.dts` 描述外设与引脚，需和原理图、pinmux、供电与驱动匹配。boot0/SPL 编写错误可能让串口无输出，DDR 参数或 PMIC 错误可能直接无法启动，只能通过 FEL/pack 恢复。

`dragon` 在不同 SDK 中可能指脚本、配置工具或打包入口，不是统一标准；执行前 `-h`/README。打包工具按分区表、文件列表、校验和签名生成整机镜像，签名的公钥/私钥、证书与安全启动配置应受控。不要把 `pack` 输出直接当最终量产包，需核对镜像版本、SN/MAC 写入工具、签名模式与恢复方案。

验收采用“从授权板原始包提取基线—只改一个配置—编译—打包—串口观察—恢复”的小步法。保存 build log、`.dts` 与 `env.cfg` 差异、boot0/U-Boot 哈希和最终包校验。若串口在 boot0 之前无输出，先查供电/硬件/FEL/工具，不要盲目替换未知 boot0。所有打包/改写只在自有板与授权资料范围内。

配置变更最好用版本控制保存原始厂商文件、实验分支和每次回退点，避免直接覆盖 SDK 默认配置。`board.dts`、PMIC/DDR 参数、`env.cfg` 与 boot0/SPL/U-Boot 分别由谁提供、兼容哪个芯片步进和板卡版本，要写入变更单；不同硬件 revision 应使用独立 dts/defconfig。打包产物记录分区表、镜像哈希、签名证书与产测参数，不能把开发调试点（例如关闭 SELinux、解锁调试口、任意 root）带入量产固件。若厂商工具版本升级，先重新跑最小启动和恢复测试。

### 第 30 课 `【进阶精通】` 全志烧录与救砖：FEL、EFEX、PhoenixSuit/LiveSuit 与 sunxi-fel

全志设备的应急下载通常涉及 BootROM `FEL` 模式；较老平台/产品还可能出现 `EFEX`、PhoenixSuit、LiveSuit 等刷机工具。工具名称、驱动与镜像格式随 SoC 代际变化，不能把 PhoenixSuit 当所有新芯片的通用工具。`sunxi-fel` 是开源工具，可用于识别处于 FEL 模式的设备、读取芯片信息或在授权情况下执行受支持的操作，但它不能替代厂商完整量产烧录链。

```bash
sunxi-fel version
sunxi-fel -l
sunxi-fel sid
```

仅读版本、设备列表与芯片信息并不等于写入；任何 `sunxi-fel write`、擦除或执行固件的命令都必须先有设备授权、精确芯片/板型文档、正确 payload 与恢复包。FEL 模式常通过按键、短接或引导损坏自动进入；操作前确认 USB 线、供电、驱动和板上测试点。错误短接可能损伤电路；不要用未经确认的“一键进入 FEL 脚本”。

PhoenixSuit/LiveSuit 等图形工具只能在官方支持与授权环境使用，镜像必须匹配板型。EFEX 等较老工具与驱动可能依赖特定 Windows 版本和签名，不应为了兼容性关闭系统安全或安装来源不明驱动。量产环境应固定工具版本、授权、日志采集与操作员权限，记录每次烧录的设备 SID 或序列、镜像哈希、结果与重试次数。

救砖先确认是否进入 FEL、USB 枚举与芯片型号；再判断问题是 boot0/U-Boot、分区表、镜像签名还是硬件。不要用来源不明固件，不写与目标无关的 efuse/密钥。恢复后验证串口、rootfs、Wi-Fi/MAC、SN、传感器、AVB/secure boot 与 OTA，并将真实根因和最小复现归档。

全志工具链中的驱动、USB 下载协议、镜像格式与芯片代际强相关，工位升级工具前要在备用板验证识别、写入、断电恢复和日志采集。操作员只看到批准的工单与匹配包，不直接从聊天群或网盘复制未知文件。若设备已启用安全启动或带唯一身份，恢复流程应与授权服务配合，不能以重新烧写普通包绕过签名；无法通过官方路径恢复的设备进入隔离仓，避免反复连接造成更大损失。

### 第 31 课 `【进阶精通】` 全志多媒体：G2D 与 VE/CedarX

全志平台常提供 `G2D` 2D 图形加速与视频引擎 `VE`，软件框架/历史组件中常见 `CedarX` 名称。`G2D` 可承担 blit、缩放、旋转、格式转换与合成；`VE`/`CedarX` 涉及硬件视频编解码、显示管线与用户态组件。不同芯片和 Android 版本可能已转向 Codec2、libcedar 或其他 HAL 封装，因此要查具体 SDK 的接口与能力，而不能只看旧例程。

| 层 | 作用 | 验证 |
| :--- | :--- | :--- |
| 硬件 | G2D/VE/显示控制器与内存总线 | 设备节点、时钟/电源、带宽与热 |
| 内核驱动 | DMA-buf、IOMMU、中断与电源管理 | dmesg、并发、错误恢复与泄露 |
| 用户态库/框架 | CedarX、Codec2/Stagefright HAL 或厂商适配 | 格式、分辨率、色彩、时间戳与权限 |
| 应用 | 播放器、相机、投屏、合成 | 帧率、音画同步、文件与 DRM 合规 |

```bash
adb shell dumpsys media.player | sed -n '1,120p'
adb shell dumpsys SurfaceFlinger --list
adb logcat -d | grep -iE 'cedar|g2d|ve|codec2' | tail -n 80
```

调试多媒体不能用“能播一个 mp4”当完成。要覆盖目标 codec/容器、分辨率、帧率、横竖屏、旋转缩放、HDR/SDR、音频同步、暂停恢复、seek、连续切换与低内存。G2D 与 GPU 共享缓冲区时，检查格式和 fence 同步，避免撕裂/花屏；视频解码 buffer 生命周期错误会导致硬件挂起或内存泄漏。记录 YUV 格式、stride、色彩空间和旋转元数据。

安全合规方面，DRM 内容须走获得授权的 Widevine/HDCP 链路，不绕过保护，不以 root 修改受保护输出。自定义硬解组件要核查许可证和专利，不能从未授权 SDK 拷贝闭源库。性能验证同时看 CPU/GPU/VE 利用率、功耗和温度；热降频后是否掉帧、解码器是否超时恢复，比单次跑分更重要。最后把 Codec2/HAL、权限、SELinux、CTS/VTS 媒体测试纳入发布清单。

### 第 32 课 `【进阶精通】` 原生 AOSP、RK 与全志 BSP 对比选型

选芯片和 BSP 不是“核心越多越好”。原型验证可优先 Cuttlefish 或官方公开开发板；商用产品要同时看 Android 版本与长期安全补丁、GKI/内核策略、认证计划、BSP 质量、NPU/多媒体、接口寿命、供货与工程支持。RK 与全志各有广泛生态，但具体能力取决于型号、SDK 和板厂，不能做一个覆盖所有产品的绝对排名。

| 维度 | 原生 AOSP / Cuttlefish | Rockchip RK BSP | Allwinner BSP |
| :--- | :--- | :--- | :--- |
| 学习与验证 | 上游、透明、适合构建/CTS/OTA | 需授权 SDK、板卡文档与厂商工具 | 需区分 longan/brandy/tina 等形态 |
| 启动/烧录 | fastboot/Cuttlefish 为主 | Loader/MaskROM、RKDevTool/命令行 | FEL/EFEX、厂商工具、历史兼容 |
| 多媒体/AI | 依上游支持与虚拟设备 | RGA/MPP/RKNN/NPU 等按型号 | G2D/VE/CedarX 等按 SDK |
| 量产重点 | 参考而非完整商用机型 | 正式签名、认证、产线 SN/MAC/安全启动 | 同样需认证、签名、产线与授权 |
| 主要风险 | 需自己补硬件与产品化 | SDK 版本/板卡绑定、供应商锁定 | SDK 碎片、旧配置与传统兼容 |

```text
评估顺序示例：
硬件接口与功耗 -> 目标 Android/内核 BSP 支持 -> 认证与安全能力
-> 多媒体/NPU 实测 -> SDK 源码可见性/维护周期 -> 供货与成本 -> 小批试产
```

评估 POC 要明确测试负载而不是只看规格表：视频并发、摄像头延迟、AI 推理精度、NPU 热降频、多屏、网络、CAN/串口、长期稳定性、开机时间与 OTA 回滚。若产品需要 GMS/EDLA，则要同步确认资格、兼容性测试和商业合同；若做工业终端，要考虑供货年限、长期安全补丁和维修备件。

对比报告必须记录 SDK 分支/提交、板卡硬件版本、内核/固件、签名与测试工具。任何“性能提升 X 倍”的结论应附同一环境对比与样本。对未公开规格和 NDA 资料，只做内部受控记录，不公开泄露。

## 阶段五：精通——正式签名、OTA、合规认证与产线量产交付（第 33–40 课）

### 第 33 课 `【进阶精通】` 告别 test-keys：release-keys 与 target_files 重签

开发构建常用 `test-keys`，它只能用于验证，不能作为用户版本发布。正式产品必须使用受控的 `release-keys`（Android 发布密钥体系），覆盖 build、platform、shared、media、networkstack、sdk_sandbox、verity 等不同类型，具体密钥集合随 Android 版本变化。签名私钥应由组织安全保管，使用受控 HSM/签名服务或离线构建环境，禁止进入 Git、镜像缓存或普通日志。

`target_files.zip` 是重签与 OTA 的关键输入，包含系统分区内容、META、设备配置、原始签名信息与构建指纹信息。重签不能只给最终 `boot.img` 加一层签名就结束，必须使用官方 `sign_target_files_apks` 或当前版本对应工具重建整包，更新 vbmeta/AVB、apk 证书、ota keys 与 release 配置。不同 Android 版本的脚本路径和参数可能移到 `build/make/tools/releasetools/`，执行前查本地 `-h` 与官方发布构建文档。

```bash
# 示例：Android 构建/重签工具随版本变化，路径与密钥映射以本地帮助为准
./build/make/tools/releasetools/sign_target_files_apks \
  -o -d security/release_keys \
  out/target/product/<device>/target_files-*.zip \
  signed-target_files.zip
```

密钥别名与目录映射必须准确，错误映射会导致 APK、OTA 与 AVB 证书不一致。签名前生成干净构建，核对 `BUILD_FINGERPRINT`、`VENDOR_SECURITY_PATCH`、版本号、产品配置与目标设备；签名后验证每个 APK 证书、boot/vbmeta 签名、`avbtool`、target_files 内容和最终镜像哈希。禁止复用泄露密钥或从网上复制 `testkey.pk8` 冒充正式密钥。

验收要证明“从源码/目标文件到最终包”的完整可追溯链，而不是只展示一个已签名 APK。记录签名操作者、时间、密钥指纹、工具版本、输入输出哈希和审批。个人学习可用临时的自建开发密钥练习流程并在设备明确标注非生产构建，但不要把自建测试密钥或测试证书用于真实上线。

### 第 34 课 `【进阶精通】` OTA：ota_from_target_files、全量/差分与 update_engine

OTA 包从旧版和新版 `target_files` 或已准备镜像生成，`ota_from_target_files` 可制作全量或差分/增量包；设备端 `update_engine` 负责下载、验证、写入 A/B 槽位或生成 Virtual A/B 快照并触发重启。能否生成差分包取决于两版 `target_files`、工具链、签名和元数据一致，不是把两个 zip 做二进制 diff。

```bash
./build/make/tools/releasetools/ota_from_target_files \
  -i old-target_files.zip \
  signed-target-files.zip \
  ota-incremental.zip

./build/make/tools/releasetools/ota_from_target_files \
  signed-target-files.zip \
  ota-full.zip
```

脚本名、参数、Python 环境、payload 与签名方式随 Android 版本变化，示例须按本地帮助和 release 文档核验。全量 OTA 用于跨大版本或无法差分的场景，体积更大但逻辑简单；增量 OTA 依赖源版本哈希和块数据，若旧机被修改、分区表或 target_files 不匹配会失败。发布前从多个真实源版本升级，不要只在最新版到最新版测试。

`update_engine` 排障看 logcat 中 update_engine 分区与 `update_engine_sideload`、`/data/misc/update_engine` 日志、分区剩余空间、payload 签名、slot 状态、网络和重启次数。Virtual A/B 还要检查快照空间、COW 合并与 OTA 后首次启动是否能完成 merge。设备时间、证书有效期错误也可能影响验证，但不能通过关验证解决。

验收矩阵：冷启动正常、下载中断恢复、校验失败拒绝、空间不足提示、成功切换/回滚、断电或重启后重试、用户数据保留、版本号与安全补丁正确。保留 OTA 包哈希、前后 target_files、设备序列和完整日志，不能只凭“提示安装成功”。正式 OTA 必须有受控密钥与发布审批。

### 第 35 课 `【进阶精通】` SELinux、neverallow、VINTF 与 compatibility_matrix

Treble 将 system 与 vendor 解耦，VINTF（Vendor Interface）声明两侧提供的 HAL、服务、内核接口与兼容矩阵。SELinux 限制进程能访问的对象与权限，`neverallow` 是编译期防止违反核心安全规则的红线。Android 启动失败常见链条是“服务起不来→SELinux 拒绝→VINTF 没声明或不匹配→init rc/权限错误”，不能靠 `setenforce 0` 发布。

```bash
adb shell getenforce
adb shell dmesg | grep -i 'avc: denied'
adb shell logcat -b all -d | grep -iE 'avc: denied|vintf|servicemanager'
```

`avc: denied` 只是表象，要区分主体、对象、权限、类型、userdebug 规则与真实产品需要的策略。优先修标签/类型/权限最小化，使用 `audit2allow` 生成的规则只能作为线索，必须人工审查并与 `neverallow` 对比。不要新增宽泛 `allow domain self:capability *`、关闭 SELinux、把 data 目录设成 permissive，或把敏感策略从量产构建删除。

VINTF 方面，HAL 需有正确的 manifest、接口版本、实例与 transport，system 侧需求与 vendor 的 manifest 经 `compatibility_matrix` 校验；`DEVICE_MANIFEST_FILE`、`DEVICE_MATRIX_FILE` 等产品配置与 build 变体要一致。AIDL/HIDL 版本升级需保持兼容、更新 VTS/CTS 与 `checkvintf`。预编译 HAL 不可只在开发机放文件，还要进产品与 OTA。

发布门禁包括：编译阶段 neverallow 无新增违规，运行时 `getenforce` 为 Enforcing，启动无关键 avc denied，VINTF check 通过，相关 CTS/VTS 为绿。记录策略变更文件、解释、审查人与测试。不要为了让审计通过把 `userdebug` 规则带进 `user` 构建而不试验证。

### 第 36 课 `【进阶精通】` GMS/EDLA、CTS、VTS、GTS 与 STS 的出厂大考

认证不是单一“跑一遍 CTS”。若产品计划使用 GMS，需要 Google 的许可、兼容性要求与相应测试；`EDLA` 等企业设备计划有特定资格和商业流程，必须以 Google 官方项目条款为准。Android 兼容性测试通常包含 `CTS`（Android 框架/API 与行为）、`VTS`（Vendor Test Suite，HAL/内核/treble 接口）、`GTS`（Google 专属服务与兼容要求，适用于 GMS 场景）以及 `STS`（Security Test Suite，安全补丁相关）。测试套件版本、计划、豁免与报告规则会更新，执行时使用官方最新版本和正确 release 构建。

| 测试 | 主要验证 | 常见问题处理 |
| :--- | :--- | :--- |
| `CTS` | 框架、权限、媒体、安全、设备行为 | 查具体 test/error、修代码或产品配置，不伪造成绩 |
| `VTS` | HAL、内核模块、VINTF、Treble 边界 | 修接口/兼容矩阵、SELinux、模块签名与服务 |
| `GTS` | GMS 应用与许可要求 | 需合法 GMS 构建与授权，不把 AOSP 当 GMS |
| `STS` | 安全补丁与漏洞回归 | 核补丁级别、内核/CVE、测试版本与设备状态 |

```bash
# 仅作通用入口示意；测试计划、模块与参数按官方 test mapping 和当前套件帮助执行
run cts -m <module> --test <method>
run vts -m <module>
run sts -m <module>
```

测试前恢复为接近出厂状态，固定 build、SELinux Enforcing、锁定 bootloader/AVB、正确 SN/MAC/区域配置；不要带 root、开发调试应用、未授权密钥或 `userdebug` 行为。自动化报告需保存测试套件版本、模块、设备指纹、失败日志、复测与 waiver。失败常来自多屏、相机、传感器、Codec、NFC、定位、权限、时钟和原厂应用更新，不应直接修改测试 APK。

整改流程：确认失败是否真实产品缺陷→定位修源码/配置/固件→重新签名构建→重跑失败模块和相关回归→保留报告。外部依赖在正式提交流程中按官方规则申请 waiver，不在本地随意删测试。认证完成不等于长期合规，安全补丁、GMS 更新与系统升级仍要持续回归。

### 第 37 课 `【进阶精通】` 产线 factory 实战：SN、MAC、FCT 与老化验收

研发样机能启动不等于可量产。量产的 `factory` 流程要把固件版本、唯一 `SN`、`MAC`、Wi-Fi/蓝牙校准、传感器校准、密钥/证书、设备认证与测试结果绑定到设备；同一批板卡不能复制同一 MAC、SN 或私有密钥。工厂工具应受权限控制、联网或离线签名、日志可追溯，并防止把测试固件误当正式 release 固件。

| 环节 | 目标 | 产线证据 |
| :--- | :--- | :--- |
| 初始烧录 | 写入匹配芯片/硬件的 bootloader、分区与签名系统 | 工位、工具版本、镜像哈希、日志 |
| 唯一身份 | 分配 SN 与 MAC，校验重复和格式 | 序列号池、数据库事务、重试规则 |
| 校准 | Wi-Fi/BT、屏幕触摸、传感器、摄像头、音频 | 原始值、校准值、上下限与设备绑定 |
| FCT | 功能测试、接口、按键、指示灯、充电 | 测试程序版本、结果、失败码 |
| 老化 | 高温/常温通断电、压力、网络与存储 | 时长、循环次数、异常与复测 |

```json
{
  "serial": "<unique-device-sn>",
  "mac_wifi": "<unique-mac>",
  "build_fingerprint": "<verified-release-fingerprint>",
  "firmware_sha256": "<artifact-hash>",
  "fixture": "line-03",
  "station": "FCT-02",
  "result": "pass",
  "timestamp": "2026-12-28T00:00:00Z"
}
```

示例字段不代表所有工厂数据库 Schema。写入 SN/MAC 前要在受控分区或 efuse/安全芯片能力范围内确认，不能未经授权写熔丝。生产数据应只上传必要字段，传输加密、访问审计、保留期限与隐私合规满足公司制度。测试失败要有明确重试上限和隔离仓，不能反复强烧掩盖硬件问题。

量产前做小批试产，统计首件、良率、失败码分布、返修与工位节拍；验证 SN/MAC 不重复、升级不丢身份、恢复出厂保留正确的设备身份。产线程序不得依赖开发者个人电脑、未锁定依赖或不明脚本；应固定版本并签名。返修时重新测试功能与安全状态，防止误把未完成测试的设备装箱。

### 第 38 课 `【进阶精通】` 安全启动与 DRM 边界：efuse、secure boot、keybox、Widevine、HDCP

`secure boot` 通过不可变信任根、公钥哈希、签名和启动链验证防止未授权固件运行。`efuse` 是不可逆或一次性可编程熔丝，可能保存 secure boot 公钥摘要、设备身份、密钥派生/加密能力、生命周期状态或其他厂商配置。不同 SoC 的熔丝字段、编程电压、烧写工具与风险完全不同；**没有官方流程、授权设备、明确操作人与备份/不可恢复确认，禁止写 efuse**。本文不提供通用熔丝烧写命令，因为一个错误位可能永久变砖或泄露密钥能力。

```bash
# 仅读取公开状态或厂商提供的只读查询接口；不要运行来源不明的 efuse 写入脚本
adb shell getprop ro.boot.verifiedbootstate
adb shell getprop ro.boot.flash.locked
adb shell cat /proc/cmdline
```

属性是否存在取决于平台；只读日志也需脱敏。安全启动要验证 Root of Trust、密钥轮换、调试口、量产与开发生命周期、恢复模式与签名策略是否与法律/认证要求一致。使用测试密钥可以学习签名流程，但测试密钥不能用于真实安全启动或发布。若安全芯片/服务器支持，应进行备份与恢复演练，但不要导出明文私钥。

`keybox` 是厂商用于设备证明与 DRM 签发的一组受保护密钥材料，通常受严格协议和授权约束。不得购买、传播或把泄露 keybox 注入设备；不得伪造设备证明或绕过 Widevine 吊销。`Widevine` 的安全级别取决于硬件、TEE、设备认证与内容许可证，AOSP 能编译不等于设备具备正式 L1/L3 授权。`HDCP` 用于受保护音视频链路，合规实现需芯片、显示管线与许可证配套。

合规验收检查：设备生命周期状态、bootloader 锁定、AVB、调试能力与量产要求一致；工厂不会误刷调试密钥；DRM 证书链路合法；不保留可绕过设备证明的测试后门。若证书或被攻击，按官方撤销/轮换流程处理，不教用户绕过。教学可使用公开测试内容和合法测试应用，不抓取、解密或分发受保护内容。

团队要为不可逆操作建立书面变更审批：目标设备必须属于自有或授权批次，说明原因、熔丝字段/公开寄存器、预期状态、备份与不可恢复后果，由硬件、安全和项目负责人共同确认；执行时保留只读前后状态、工具版本、设备序列与操作员。若只是验证驱动或启动，不需要碰熔丝就不要碰。安全启动/密钥轮换、设备丢失吊销、DRM 证书失效要提前设计流程并演练沟通与补发，避免量产后才发现无法处理售后或退换机。

### 第 39 课 `【进阶精通】` 毕业综合实战：预装 App、RRO、正式签名与 Virtual A/B OTA

毕业项目建议在自有 RK3588 板卡或 Cuttlefish 上完成，不接触生产设备。目标是从干净源码构建一个可控产品：预装一个示例 App、用 RRO 覆盖品牌资源、切换到正式密钥流程生成签名 `release-keys` 包，并完成从旧版到新版的 Virtual A/B OTA。若设备不支持 Virtual A/B，可在 Cuttlefish 上完成该部分并明确区分平台限制。

| 验收阶段 | 交付物 | 通过条件 |
| :--- | :--- | :--- |
| 产品配置 | `device.mk`、RRO、App 与测试 | `PRODUCT_PACKAGES`/文件路径正确，区分分区 |
| 构建 | 全编日志、manifest、镜像哈希 | `user` 发布变体，无 test-keys 混入 |
| 签名 | release keys、signed target_files | APK、boot/vbmeta、OTA 证书一致 |
| OTA | old/new target_files、增量包 | 真实旧版升级、签名验证、数据保留 |
| 动态分区 | `lpunpack`/`lpmake` 报告 | metadata、slot、容量与 AVB 正确 |
| 系统验证 | 串口/logcat/容器日志 | 启动、RRO、权限、SELinux Enforcing |
| 回滚 | 失败注入与恢复记录 | 失败拒绝、可回到已知良好版本 |

```bash
# 验收记录骨架；所有路径与目标替换为自有实验环境
repo manifest -r -o artifacts/manifest-frozen.xml
sha256sum out/target/product/<device>/*.img > artifacts/images.sha256
adb shell getprop ro.build.fingerprint
adb shell getprop ro.boot.veritymode
adb shell getprop ro.boot.vbmeta.digest
```

流程：冻结 manifest 与工具链→配置 App/RRO 与产品继承→全编→生成 target_files→用练习密钥重签→构建全量/差量 OTA→从旧版本升级→观察 update_engine 与首次启动→检查 slot、merge、AVB、SELinux、RRO 与 App→注入失败场景。教学练习可以生成自己的开发密钥并保存在受控位置，但必须明确不是公司生产密钥；真实量产仍走组织安全流程。

评分不只看“能开机”。要提交 manifest、构建日志、签名/证书摘要、镜像哈希、OTA 日志、失败注入结果、回滚记录、风险清单和复盘。任何未实测项必须诚实标注，例如未在目标硬件验证热降频，不能写成通过。项目完成后应能交给另一位工程师从干净环境复现或审计。

### 第 40 课 `【求职考证】` AOSP / BSP 量产工程师面试 12 连问

1. **AOSP、GMS 与 OEM/原厂 BSP 怎么分？** AOSP 是开源平台；GMS 是受协议约束的服务与兼容性；OEM 对产品体验和认证负责；原厂提供芯片/板级 BSP。能开机不代表 GMS 已授权或量产认证完成。
2. **`repo` 的 manifest 和 local_manifests 有什么用？** manifest 决定仓库组合与 revision；local_manifests 用于授权本地项目、替换或增补，必须 `repo manifest -r` 冻结并审计，避免同名冲突与私有代码泄露。
3. **为什么 AOSP 机器会 OOM，Swap 应怎么理解？** 链接、Soong、Java 和工具链峰值高；Swap 只是缓冲，不替代内存。应监控 dmesg、降低并发、优化缓存与预算，记录构建资源。
4. **Soong/Android.bp 与 Android.mk 有何区别？** Soong 使用 Blueprint/Go 解析 `Android.bp` 生成 Ninja，Android.mk 是 Make 兼容生态；soong_namespace 处理命名和隔离，跨分区依赖必须合法。
5. **`PRODUCT_PACKAGES`、`PRODUCT_COPY_FILES` 的常见坑？** 模块需被包含、可解析、分区与权限正确；copy 文件的 owner/mode/SELinux 与目标冲突要处理，属性不能乱写或伪造安全状态。
6. **Android 13+ 为什么有 `init_boot.img`、`vendor_dlkm`？** init/ramdisk 拆分和 GKI/dlkm 让通用内核与厂商模块更清晰；boot/init_boot/vendor_boot/vendor_dlkm 必须版本配套。
7. **`lpunpack`/`lpmake` 最怕什么？** 错的分区表、metadata、group、slot、容量或镜像格式；要保留原 super、比对 lpdump、验证 AVB 和 first-stage mount。
8. **Virtual A/B 与普通 A/B、AVB 有什么关系？** A/B 管理槽位，Virtual A/B 以 COW 快照降低空间，AVB/rollback_index 保证完整性和防回滚；概念不能混为一谈。
9. **串口、dmesg、pstore/ramoops 各自看什么？** serial 看 BootROM/TF-U-Boot 早期，dmesg 看内核，pstore 看保留内存中的崩溃日志；先抓完整现场再按五步 SOP 救砖。
10. **RK 与全志烧录救砖路径有何差异？** RK 常见 Loader/MaskROM 与 RKDevTool/upgrade_tool/rkdeveloptool；全志常见 FEL/EFEX 与厂商工具/sunxi-fel。都要匹配芯片与授权包，写入前确认风险。
11. **为什么 `test-keys` 绝不能发布，`sign_target_files_apks` 要解决什么？** test-keys 不安全；正式 release-keys 需要覆盖 APK、boot/vbmeta、OTA 与目标文件整链，密钥在受控环境，签名后验证所有证书与哈希。
12. **`efuse`、secure boot、keybox、Widevine/HDCP 的边界？** efuse 不可逆且高风险，secure boot 建立启动信任链，keybox/DRM 需官方授权并尊重吊销；禁止泄露密钥、伪造证明或绕过 DRM。

面试追问通常会深入“证据在哪里”：提供一次日志—根因—最小修复—复测过程，例如 AVB rollback_index 拒绝降级、first-stage mount 找不到逻辑分区、SELinux neverallow 失败或 NPU 输出精度下降。能讲清工具、边界和未验证风险，比背命令更可信。

## 附录

### 附录 A AOSP、RK 与全志命令、镜像和报错速查

| 目标 | 常用命令/位置 | 风险与核对 |
| :--- | :--- | :--- |
| 环境与目标 | `source build/envsetup.sh`、`lunch`、`get_build_var` | 每次重新选择产品与变体，记录输出目录 |
| 构建 | `m`、`mm`、`mmm`、`mma` | 单编模块不等于产品集成完成，查安装与权限 |
| 源码变更 | `repo start`、`repo diff`、`repo manifest -r` | 不把未保存改动长期留游离 HEAD |
| 镜像 | `unpack_bootimg`、`avbtool`、`lpdump`、`lpunpack`/`lpmake` | 确认工具/镜像版本、容量、slot 与签名 |
| 串口/日志 | `picocom`、`dmesg`、`logcat`、`/sys/fs/pstore` | 电平/VCC 和隐私脱敏，不盲目清现场 |
| RK | `build.sh`、RKDevTool、rkdeveloptool、upgrade_tool | Loader/MaskROM 与芯片匹配，不跨板写 |
| 全志 | longan/brandy/tina、pack/dragon、FEL/sunxi-fel | boot0/U-Boot/环境与 FEL 工具对应 |
| 安全/认证 | release-keys、sign_target_files_apks、CTS/VTS/GTS/STS | 不用 test-keys，不绕过安全与 DRM |

报错先分层：编译器错误看 action/依赖；first-stage 看 fstab/逻辑分区；kernel panic 看串口/oops；服务失败看 SELinux/VINTF/init；OTA 看 update_engine/payload/空间/签名；烧录失败看驱动/模式/chip ID/包。保存原始日志、镜像哈希与版本，再一次只改一个变量。

### 附录 B 高频自测 12 问

<details>
<summary>1. repo sync 成功为什么仍不能保证产品可构建？</summary>
sync 只保证 manifest 指向的仓库下载到工作树。产品还依赖正确 manifest/分支、授权厂商项目、LFS 对象、依赖锁、工具链与 product 配置。应冻结 `repo manifest -r` 并用干净构建验证。
</details>

<details>
<summary>2. 为什么 local_manifests 比直接修改 default.xml 更适合团队？</summary>
它把本地/授权增补与上游 manifest 分开，便于审查、撤销和重现；仍需检查项目冲突、revision、visibility 与最终 `repo manifest`，不能把它当绕过许可证的入口。
</details>

<details>
<summary>3. 单编模块成功，最终镜像里却没有，查什么？</summary>
查模块 name、`PRODUCT_PACKAGES`、product 继承、安装分区、Soong visibility、文件权限、init/SELinux 与构建 target。也要确认查看的是正确输出目录和最新镜像。
</details>

<details>
<summary>4. PRODUCT_COPY_FILES 为什么会造成权限或 SELinux 问题？</summary>
它复制静态文件但不自动表达完整模块 owner/group/mode/context 语义。复杂文件优先用 prebuilt_etc 等类型，明确权限、分区与标签；避免目标冲突和任意放宽策略。
</details>

<details>
<summary>5. Android 13+ 为什么有 init_boot.img？</summary>
为支持通用内核与系统/厂商拆分，通用 ramdisk/init 相关镜像与 boot 分离；是否必需取决于设备 First API 和产品配置。boot、init_boot、vendor_boot、dlkm 必须配套。
</details>

<details>
<summary>6. lpunpack 后重打包需要满足哪些约束？</summary>
保留正确的 super metadata、组大小、slot、分区大小、sparse/raw 格式、镜像顺序与 AVB。先备份并用 lpdump 对比，在授权设备上验证 first-stage mount 与升级。
</details>

<details>
<summary>7. Virtual A/B 如何节省空间，又会带来什么容量要求？</summary>
它利用 COW 快照在数据分区暂存变化并合并，避免完整双份分区；但需要快照空间和 merge 流程。super/lpmake 太满、空间不足会导致 update_engine 失败。
</details>

<details>
<summary>8. rollback_index 与普通版本降级有什么区别？</summary>
rollback_index 是 AVB/防回滚安全版本，不是业务版本号。设备可能拒绝低于安全版本的旧镜像；不能为了降级擦除熔丝或绕过验证，应按官方恢复与发布流程。
</details>

<details>
<summary>9. 有 /dev/rga、/dev/mpp 就说明硬件加速可用吗？</summary>
设备节点只是线索。还要跑目标分辨率/格式/并发，验证驱动、buffer 同步、Codec2/HAL、SELinux、功耗热降频与错误恢复；NPU RKNN 还需算子、量化精度与版本匹配。
</details>

<details>
<summary>10. test-keys 构建为什么只能开发使用？</summary>
test-keys 公开或不安全，无法证明发布者身份；正式 release-keys 需受控密钥并重签 APK、boot/vbmeta、OTA 等全链，否则用户设备信任、系统升级和安全策略会失效。
</details>

<details>
<summary>11. avc: denied 出现后能否直接 setenforce 0？</summary>
不能。应查主体、对象、权限与标签，修最小策略并对比 neverallow；关闭 SELinux 或扩大规则会破坏安全认证。编译期和设备启动测试都要验证 Enforcing 状态。
</details>

<details>
<summary>12. efuse 和 DRM keybox 为什么不能“试一下”？</summary>
efuse 往往不可逆，错误位可永久变砖或改变安全状态；keybox/Widevine/HDCP 是受许可和吊销约束的安全资产。只能在官方授权设备与流程下读取/操作，禁止泄露、伪造或绕过。
</details>

### 附录 C 三套工程模板

#### C-1：local_manifests 与最小 device.mk 片段

```xml
<?xml version="1.0" encoding="UTF-8"?>
<manifest>
  <remote name="vendor" fetch="ssh://git.example.invalid/" />
  <project path="device/example/board"
           name="device/example/board"
           remote="vendor" revision="refs/heads/release-14" />
</manifest>
```

```make
PRODUCT_PACKAGES += ExampleApp ExampleOverlay
PRODUCT_COPY_FILES += \
    device/example/board/config/example.xml:$(TARGET_COPY_OUT_VENDOR)/etc/example.xml
PRODUCT_PROPERTY_OVERRIDES += ro.example.feature.enabled=1
VENDOR_SECURITY_PATCH := 2026-12-05
```

示例域名、日期和路径必须替换。修改后先 `repo manifest -r`、product config 对比、单编，再全编；`VENDOR_SECURITY_PATCH` 必须反映真实安全补丁。

#### C-2：sign_target_files_apks 与 OTA 脚本骨架

```bash
set -euo pipefail
TARGET_FILES="$1"
KEY_DIR="$2"
SIGNED="signed-target_files.zip"
FULL_OTA="ota-full.zip"

./build/make/tools/releasetools/sign_target_files_apks \
  -o -d "$KEY_DIR" "$TARGET_FILES" "$SIGNED"

./build/make/tools/releasetools/ota_from_target_files \
  "$SIGNED" "$FULL_OTA"
```

脚本路径、选项与密钥目录映射需按当前 Android 分支核验；私钥不能放在仓库或构建缓存。签名后验证 target_files、vbmeta、APK 与 OTA 证书，并记录哈希和审批。

#### C-3：动态分区只读检查与重打包骨架

```bash
set -euo pipefail
SUPER="$1"
WORK="super-unpack"
mkdir -p "$WORK"
lpdump --info "$SUPER" > super-before.txt
lpunpack "$SUPER" "$WORK"
sha256sum "$WORK"/*.img > unpacked.sha256

# 仅示例：保留原 group/metadata/slot 参数，不要直接用于生产设备
# lpmake --metadata-size 65536 --super-name super --metadata-slots 2 \
#   --device super:<size> --group main:<group-size> \
#   --partition system:readonly:<system-size>:main \
#   --image system=system.img --output super.repacked.img
```

任何重打包前备份原镜像、比对 metadata、确认 slot/AVB/容量并在自有或授权设备验证；不确定参数时停止。

## 实战要点与随身工具箱

### 一、四条保命提效绝招

第一，先识别板型、芯片与授权边界，再谈刷机和 BSP；无法恢复的 efuse、secure boot、keybox 与未知生产设备一律不碰。第二，所有修改按“manifest 冻结—单模块—全编—重签—镜像验证—串口启动”推进，每次只改一个变量。第三，把串口、pstore、dmesg、logcat、update_engine 与 avbtool 证据同时保存，先判断停在哪一层再救砖。第四，源码、输出、ccache、签名密钥和产线数据分区管理，重要操作双人复核并记录哈希。

### 二、常见失误复盘与标准排查顺序

常见翻车有：在 NTFS/空间不足机器构建导致莫名权限错误；高并发无 Swap 在链接末尾 OOM；把 `userdebug` 的 remount 当发布版能力；Android 13+ 只刷 boot 忘 init_boot/vendor_dlkm；`lpmake` 容量或 slot 写错卡在 first-stage init；AVB rollback_index 拒绝降级却误称镜像损坏；串口接了 VCC 或电平不匹配烧板；RK 跨板刷 Loader、全志 boot0/pack 版本不匹配；`avc: denied` 用 setenforce 0 掩盖；用 test-keys 交付或把泄露 keybox 写入设备。

排查顺序：停止继续写入并记录最后操作→确认供电、串口、下载模式与芯片→采集完整日志和哈希→选用匹配的官方恢复包或已知良好镜像→验证启动、分区、AVB/SELinux、SN/MAC 与 OTA→复盘根因并补自动化门禁。不要用来源不明“救砖实用工具”、关闭安全启动或格式化全盘代替诊断。

### 三、随身工具箱与组合口诀

- 构建/源码：repo、git-lfs、Docker/虚拟机、Ninja、Soong、ccache、RBE、rg、repo manifest -r。
- 镜像/验证：unpack_bootimg、avbtool、lpdump/lpunpack/lpmake、simg2img、target_files、releasetools、CTS/VTS/GTS/STS。
- 调试/烧录：官方 platform-tools、安全 UART、pstore/ramoops、RKDevTool/rkdeveloptool/upgrade_tool、FEL/sunxi-fel 或授权厂商工具。
- 量产：受控签名/HSM、SN/MAC 数据库、FCT/老化、SBOM/哈希、secure boot/keybox 合规管理和不可逆操作审批。
- 组合口诀：先冻结再编译，先备份再刷写；启动分层看串口，修策略不关 SELinux；签名用 release-keys，熔丝授权才碰。

### 四、一招验真：带徒弟做可恢复演练

给一块明确授权且有原厂恢复包的板卡，要求徒弟不看笔记完成：画出 BootROM 到 SystemUI 的启动链并标注每段镜像；从 `target_files` 的干净构建验证 release 签名流程；用 `lpdump` 解释 super 分区表和 slot；在模拟或授权设备上制造一个安全的启动失败并依据 UART/pstore 定位；恢复后检查 AVB、SELinux、SN/MAC 与 OTA。全程记录命令、哈希、日志与未验证风险。

最后用发布评审方式答辩：为什么改这一层、对 system/vendor 边界有什么影响、谁负责密钥和供应链、如何确认没有碰 efuse/DRM、如何回滚、证据在哪。能把这些说清并由另一位工程师复现，才算完成从“会编译”到“能交付可恢复的量产 BSP”的跨越。



### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`OTA`** | Over-The-Air Update | 空中无线升级：远程给设备推送新固件 |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`SELinux`** | Security-Enhanced Linux | Linux/Android 强制访问控制安全护栏 |
| **`AOSP`** | Android Open Source Project | 谷歌开源的 Android 底层源码 |
| **`HAL`** | Hardware Abstraction Layer | 硬件抽象层：屏蔽芯片差异给上层统一接口 |
| **`NPU`** | Neural Processing Unit | 专做低功耗 AI 推理加速的芯片单元 |
| **`SoC`** | System on Chip | 片上系统：一颗芯片集成 CPU/GPU/NPU 等模块 |
| **`OOM`** | Out Of Memory | 内存溢出：程序吃光内存被系统强杀 |
| **`APK`** | Android Package | Android 应用安装包（`.apk`） |
| **`UART`** | Universal Async. Receiver/Transmitter | 双线串口（TX 发 / RX 收），打日志接模块必用 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`NVMe`** | Non-Volatile Memory Express | 固态硬盘高速通信协议，比老式 SATA 快数倍 |
| **`AIDL`** | Android Interface Definition Language | Android 跨进程调用服务的接口定义语言 |
| **`SOP`** | Standard Operating Procedure | 标准作业程序：照着做不出错的书面操作清单 |
