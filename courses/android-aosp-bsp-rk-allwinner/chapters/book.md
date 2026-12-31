# Android AOSP、RK/全志 BSP、系统移植与 ROM/OTA 实战（80 课 + 附录）


> **安全与合规红线**：解锁、刷机、改分区、擦除、写入 `efuse` 熔丝等操作只允许在自有或获得明确授权的开发板、样机和产线设备上进行。熔丝通常不可逆，错误值可能永久改变启动、密钥或设备能力；任何写入前必须核对官方文档、目标芯片、供电、串口与备份方案。芯片原厂 SDK、NDA 文档和签名工具只从官方或授权渠道取得，不泄露私有代码，不破解 DRM、`Widevine`、`HDCP` 或绕过安全启动。基础环境可衔接 [《Linux Ubuntu》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)、[《Android Framework》](../android-framework-course/android_framework_course.html) 与 [《Linux 内核与 Android 驱动》](../linux-android-driver-course/Linux内核与Android驱动开发实战_字符设备_DTS_I2C_HAL教程.html)；系统移植与车载方向分别参考 [《ROM 与 OTA》](../android-aosp-bsp-rk-allwinner/Android_AOSP源码编译_刷机与瑞芯微RK_全志BSP实战教程.html) 和 [《Android Automotive OS》](../android-automotive-aaos-course/Android_Automotive_OS_AAOS车载座舱系统开发实战教程.html)。

## 第一篇：Android AOSP 源码编译、刷机与瑞芯微/全志 BSP（第 1–40 课）

### 第 1 课 `【零基础必修】` AOSP、GMS、EDLA、OEM 与芯片原厂的分工全景
**一句话：AOSP、GMS、EDLA、OEM 与芯片原厂的分工全景。**

- Android 不是一个由单一公司交付的完整镜像。 AOSP 提供开源框架、构建系统、系统应用与参考实现；GMS 是 Google Mobile Services，包含 Google 应用和服务，并受兼容性协议约束；EDLA 是企业设备许可相关计划，不等于“任意设备都能安装 GMS”。
- OEM 决定产品配置、系统裁剪、品牌体验、认证和量产批次，芯片原厂或授权 BSP 供应商提供内核、Bootloader、固件、硬件抽象与板级适配。 只有把责任边界画清，遇到问题时才知道应该改平台源码、板级配置，还是联系芯片供应商。

| 角色 | 主要交付 | 不该混淆的边界 |
| :--- | :--- | :--- |
| AOSP | 开源系统、Soong、标准 HAL、测试框架 | 不自动包含 GMS、厂商私有驱动或完整量产认证 |
| GMS / EDLA | Google 服务、兼容性要求与商业许可 | 不能把 AOSP 刷成功当成 GMS 已授权或认证通过 |
| OEM / ODM | 产品定义、UI、预装、测试、认证与售后 | 对最终版本、隐私、安全补丁和用户升级负责 |
| 芯片原厂 BSP | Bootloader、内核、HAL、固件、工具与板级文档 | 原厂补丁有许可证与兼容矩阵，不能跨芯片盲用 |
| 社区与上游 | Linux、U-Boot、OP-TEE、TF-A 等公开代码 | 社区支持与商用认证、DRM 授权是不同事情 |

- 从启动看，SoC 内 BootROM 先依据熔丝与外部介质寻找下一阶段，随后经过安全固件、U-Boot、内核、`first_stage_init`、init、Zygote 与 SystemUI。
- OEM 的修改可能分布在 `product_config`、`device.mk`、设备树、SELinux、HAL、RRO 和签名策略中；排障时先确认故障层，再选择对应源码和日志。

Android 版本、BoardConfig、内核分支、原厂补丁和认证基线必须成组管理，禁止只替换一个 `boot.img` 就假设其他镜像仍兼容。

- 学习本课要建立“产物—源码—责任方—证据”台账。 每拿到一块板，记录 SoC 型号、硬件版本、SDK 标签、预置镜像哈希、串口参数、可用下载模式、授权范围和恢复包位置。 现场没有可恢复的官方原包时，不应尝试高风险的熔丝或底层改写。 后续课程中的所有命令都假定目标为自有/授权设备，凭据和签名材料按受控环境管理。

> **主流开发工具 / IDE**：推荐使用 **Android Studio + CLion / VS Code**（C/C++/Java/Kotlin/AIDL/SEPolicy 联合编辑），**勿用系统记事本编写代码**。
### 第 2 课 `【零基础必修】` 编译机硬件算账：CPU、内存、NVMe 与 Swap 底线
**一句话：AOSP 编译是典型的“CPU 吃满、内存峰值高、磁盘随机 I/O 密集”负载。**

- 机器选型应基于目标 Android 版本、是否全编、是否启用 ccache/RBE、是否同时保留多套源码和模拟器来判断。 网上单个“最低配置”不能覆盖所有场景：较新的源码树、GMS 组件、原厂闭源模块和 LTO 可能显著抬高内存峰值。

- 预算不足时，优先保证 NVMe、稳定供电、足够未分配空间和可恢复构建，而不是只追求核心数。

| 资源 | 规划思路 | 主要风险 |
| :--- | :--- | :--- |
| CPU 与并行度 | 核心多能加速，但并行数受内存和磁盘限制 | 直接高并发导致同步卡顿、链接阶段 OOM |
| 内存 | 为链接、Soong、Java、模拟器和原厂模块留余量 | 内核 OOM killer 在构建末尾杀掉进程 |
| NVMe | 源码、`out/`、镜像、ccache 分别评估容量 | 根分区接近满，构建在打包时失败 |
| Swap | 可作为 OOM 缓冲，但吞吐远低于物理内存 | 把 Swap 当内存无限扩容，长时间抖动 |
| 备份与电源 | 外置备份、UPS、可重建记录 | 断电造成源码树或产物损坏 |

- “均字”不是硬件指标，真正要看峰值内存与磁盘余量。 开始前用 `df -h`、`free -h`、`lscpu` 与 `nvme smart-log` 记录基线，构建中监控 `dmesg` 是否有 OOM，结束后保留失败日志和内存曲线。
- Swap 文件需要足够磁盘空间、正确权限和持久化配置；容器里还要确认宿主与容器的内存限制，否则容器内看似有 Swap、宿主仍会杀进程。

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

- 构建机应把源码、缓存和最终可发布镜像分目录保存；不要用网络共享盘存放海量小文件，也不要把个人开发密钥放在多人共享缓存目录。 每个构建任务记录提交、manifest、工具链、命令、并发、耗时、峰值内存和失败点。 资源不足时降低并行度、关闭不必要测试或使用受控远程构建，而不是修改系统安全参数来“强行成功”。
### 第 3 课 `【零基础必修】` Ubuntu 构建依赖与 Docker 隔离多版本 SDK
**一句话：Ubuntu 构建依赖与 Docker 隔离多版本 SDK。**

- AOSP、RK Android 与全志 Android SDK 可能依赖不同的 Ubuntu 版本、Python、Java、Clang、GCC、Make、Ninja 和仓库包。 直接在宿主机反复升降级依赖，极易出现“一套构建成功、另一套全红”。
- 更稳妥的做法是确定每个平台受支持的宿主/容器基线，用 Docker 或虚拟机隔离，只映射源码、输出与受控缓存目录，不把宿主密钥和无关文件暴露给容器。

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

- 上述包只是示例，具体版本必须按目标 AOSP 或原厂 SDK 官方文档调整。 容器内不要默认使用 `--privileged`、挂载整个 `/dev` 或宿主根目录；USB 烧录优先在受控宿主机执行，或只映射必要的设备并最小授权。
- 针对老 SDK 的 Python 2 依赖，可保留专用旧环境，但不要让整个新 AOSP 构建也在过期解释器上运行。

- 环境验收分三步：新建干净容器能解析到正确工具版本；使用官方或厂商最小目标完成一次构建；重建容器后产物哈希或构建日志可解释。 把 Dockerfile、锁定的包版本与启动脚本纳入版本库，但不要把私有 SDK 压缩包直接提交到公开仓库。
- 若团队要求离线构建，应预先镜像依赖与工具链并验证许可证，而不是在构建时临时从不明站点下载。
### 第 4 课 `【零基础必修】` repo、manifest、共享 reference 与 git-lfs
**一句话：AOSP 由上千个 Git 仓库组成。**

- `repo` 是管理 manifest 的 Python 工具：`repo init` 选定 manifest 仓库与分支/标签，`repo sync` 按 XML 并行同步各项目，`repo forall` 批量执行，`repo start` 创建主题分支。

- 直接对每个仓库手工 `git clone` 很难保证提交组合一致。

`repo sync` 的网络与磁盘开销也很大，应选择官方或可信镜像、限制并发并避免在镜像站高负载时反复全量同步。

```bash
repo init -u https://android.googlesource.com/platform/manifest -b android-14.0.0_r1
repo sync -c -j4 --no-tags
# 若团队已有可信 mirror，可用 --reference 指向它，减少重复下载
# repo init ... --reference=/srv/mirrors/aosp.git
```

- `-c` 只取当前分支、`--depth=1` 可减少历史，但会限制后续查阅旧提交和切换分支；是否使用应看团队是否需要完整历史。 `--reference` 指向共享只读对象库可节省空间，但必须理解 alternates/对象依赖，删除或移动 reference 可能影响现有工作树；不要把个人可写仓库当长期 reference。

`git-lfs` 用于大文件指针管理，初始化前确认 LFS 服务、配额、认证和离线保存策略，避免只复制指针却以为拿到了二进制。

- manifest XML 决定哪些仓库在哪个路径、使用哪个 revision、是否 clone-depth、是否有 groups。 镜像、分支和产品补丁可能使用不同 manifest，不能把“`repo sync` 成功”当成“所有设备都可构建”。
- 同步后记录 `repo manifest -r -o manifest-frozen.xml` 和 `repo info`，把实际提交组合冻结；核心补丁通过 Gerrit、主题分支或受控 patch 系列管理。

- 常见排错包括网络中断导致仓库未完成、Git 身份与 hooks 冲突、LFS 对象缺失、磁盘 inode 或容量不足、`repo sync -j` 过大。 遇到失败先看具体项目与错误类型，再用官方建议的安全同步方式恢复；不要删除整个 `.repo` 前不做分析。
- 对闭源厂商仓库，需要有效授权与正确 manifest，禁止从非官方来源获取或传播私有代码。
### 第 5 课 `【零基础必修】` `.repo`、default.xml 与 local_manifests 定制
**一句话：.repo、default.xml 与 local_manifests 定制。**

- `.repo/manifests/default.xml` 及其 include 文件定义全局项目组合。 团队不直接修改上游默认 manifest，而是使用 `.repo/local_manifests/*.xml` 增加本地/授权仓库、替换项目或设置 revision，便于审计和撤销。
- `local_manifests` 的优先级、`remove-project` 与 `extend-project` 等行为随 repo 版本变化，使用前应查当前 repo 文档并用 `repo manifest` 验证最终结果。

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

- 示例域名是占位符。 添加项目后执行 `repo sync -c <path>` 与 `repo manifest -r`，检查路径冲突、重复 name、revision 不存在和访问权限。 `remove-project` 的影响可能让后续模块找不到依赖，所以应尽量用最小范围替换，并在产品变更记录中说明原因。
- 切换项目分支时确认所有引用与 groups，避免一个仓库停在旧 revision。

- 对本地修改，不要直接在 sync 产生的游离状态上长期开发。 用 `repo start <topic> --all` 或按项目创建主题分支，记录 `repo diff`，把补丁按问题拆分；需要上游协作时走 Gerrit/代码评审，内部 BSP 补丁则保留许可证头与责任说明。
- 同步前提交或 stash，避免 `repo sync` 覆盖未保存改动。

验收物包括最终 manifest、每个非上游仓库的授权依据、补丁列表和可复现的源提交。供应链角度还应记录依赖来源与哈希，防止同名仓库被替换。若使用 `reference` 镜像，在干净机器仅凭锁定 manifest 与受控镜像重建，是验证 `.repo` 配置是否自洽的最好方法。
### 第 6 课 `【零基础必修】` 顶层目录地图与源码搜索证据
**一句话：顶层目录地图与源码搜索证据。**

- AOSP 顶层目录多，但可以按职责理解：`build/` 是构建规则与工具，`system/` 是底层原生服务与 init，`frameworks/` 包含 Java API、原生框架和资源，`packages/` 是系统应用与输入法，`device/` 是板级产品配置，`vendor/` 是厂商实现，`hardware/` 是 HAL 接口与实现，`external/` 是第三方库，`bionic/` 是 C 库与动态链接器，`kernel/`/`prebuilts/` 中常出现内核或工具链，`out/` 是构建输出而非源码。

```bash
# 在 source build/envsetup.sh 后常用；没有 lunch 时也可用 rg
rg -n "PRODUCT_PACKAGES" device build
rg -n "Android.bp|Android.mk" hardware/interfaces | head
repo forall -c 'git status --short' | sed -n '1,80p'
```

- 搜索应围绕符号和边界：先找定义再找调用；区分 `Android.bp`/`Android.mk`、接口 AIDL/HIDL、实现、权限、产品包含项与测试。
- Soong 的 `Android.bp` 由 Blueprint 语法描述，`build/soong` 负责解析和生成 Ninja；`Android.mk` 可能由 Soong/Make 兼容层处理。 搜索结果要带文件、行号、提交版本与 grep 条件，不能只截一张图作为结论。

- 常用来源包括 `cs.android.com` 与本地 `rg`，但 Web 信息可能属于不同分支，应回到本地冻结 manifest 核对。
- 对于 `PRODUCT_PACKAGES`、prebuilt、overlay、SELinux 和 manifest 的交叉定位，使用“谁包含、谁提供、谁授权、谁安装”的链路，而不是只搜一个文件名。 闭源模块可能不可见，要查接口文档、厂商交付物和构建日志。

- 建立自己的搜索笔记：问题、当前分支、候选目录、命中定义、调用链、验证实验。 源码修改前检查是否有更好分层：产品配置问题不应硬改 AOSP 核心；资源问题优先 RRO；接口变化需同时更新 VINTF/SELinux/tests；厂商私有逻辑应留在 vendor 边界并遵守许可证。
- 安全、性能与后续升级成本都取决于是否在正确层修复。
### 第 7 课 `【零基础必修】` 互动实验室：lunch、super.img 与救砖决策
**一句话：互动实验室：lunch、super.img 与救砖决策。**

- 本课的离线实验室把两个高频判断做成可反复演练的界面。 第一个标签页输入芯片平台、Android 版本和构建变体，输出 `lunch` 三段目标名、重点镜像与磁盘预估，并提示 `adb remount` 在 `userdebug`/`eng` 与 `user` 构建中的可用性差异。
- 第二个标签页根据故障症状推荐串口、pstore、fastbootd、vbmeta 或下载模式，并给出仅限授权设备的只读诊断与安全恢复顺序。

<!-- WIDGET:aosp_bsp_lab -->

- 工具中的目标名和容量都是教学模型，实际产品名来自 `device/` 产品配置，磁盘需求受源码、ccache、GMS、构建类型和工具链影响。 输入不同平台时，记录“为什么目标的架构与产品名不同”“为什么启动后默认只读”“哪些镜像必须在同一版本组合中刷写”。
- 不要把工具当作真实原厂打包器，也不要输入真实签名密钥、串口凭据或私有 SDK 路径。

- 建议设计三个演练：Cuttlefish Android 15 userdebug 用于安全学习和 CTS；RK3588 设备重点看 boot/vendor_boot/super 与 trust/misc；全志 T527 设备重点看 boot0/U-Boot/env.cfg 与整包。
- 然后故意选择一个不匹配平台的镜像，观察工具是否提示风险。 工具无法验证镜像签名、AVB 公钥或分区表，真实操作必须在设备授权与官方文档下进行。

> 红线：`fastboot -w`、擦除分区、写熔丝、刷错 Loader/FEL 镜像都可能造成用户数据丢失或设备不可启动。救砖先抓日志、确认板型与授权、保存原包哈希，再按厂商恢复路径操作；不要用来源不明的“万能救砖包”或绕过 `secure boot` 的方法。
### 第 8 课 `【零基础必修】` adb / fastboot 入门与安全操作边界

- `adb` 主要与已启动的 Android 系统、recovery 或调试环境通信，`fastboot` 与 Bootloader/fastbootd 通信；二者不是同一协议，也不能假定任意设备都开放相同命令。 开始前核对 USB 设备、序列号、固件、分区表与授权状态，所有命令先做只读查询，记录输出，再决定是否写入。

```bash
adb devices -l
adb shell getprop ro.product.name
adb shell getprop ro.build.type
adb shell getprop ro.build.version.release
fastboot devices
fastboot getvar all
```

- 多设备连接时用 `-s <serial>` 明确目标，避免把包刷到旁边同类板。 `adb reboot bootloader` 只是进入下一阶段，是否允许解锁取决于设备授权与生产安全策略；消费设备解锁可能清空数据并影响保修，工程机也可能已启用 `secure boot`。 不要把消费者设备的解锁流程与授权开发板、产线工具混用。

执行 `fastboot flashing unlock`、`flashing lock` 或 `erase` 前必须确认板子身份、是否允许、是否影响 efuse/密钥和回退路径。

- `adb root` 仅在允许的 `userdebug`/`eng` 构建上可能成功；`user` 构建禁止或限制 root/remount。 `adb remount` 依赖 overlayfs 与最新 Android 的禁用 verity 策略，开发便利不能带到正式发布。
- 不要把 `adb` 当唯一日志入口：Bootloader、内核或 early init 崩溃时串口和 pstore 仍然更重要。

验收练习是在自有 Cuttlefish 上完成版本查询、进入 fastbootd、查看分区并退出，不改写关键分区；在授权 RK/全志板上只读串口与下载模式查询，不随便刷写。记录每台设备的 serial、平台、构建类型、授权范围与恢复镜像位置。只有确认命令作用与退出方案，才进入下一阶段的构建系统。
### 第 9 课 `【核心必学】` envsetup、lunch、tapas 与 banchan
**一句话：envsetup、lunch、tapas 与 banchan。**

- `source build/envsetup.sh` 把 `lunch`、`m`、`mm`、`mma`、`tapas`、`banchan` 等函数载入当前 shell。
- `lunch` 选择 product、release variant 与架构组合；常见三段形式如 `aosp_arm64-userdebug` 隐含产品名、变体和架构信息，而具体名称以本地产品配置和 `lunch` 菜单为准。 不同终端不会继承环境变量，CI 每一步也应显式 source 和 lunch。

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

- `user` 是发布变体，通常限制 root、调试与部分可加载模块；`userdebug` 允许更多调试并可能支持 adb root/remount；`eng` 开启最多工程工具但绝不能当作量产交付。 不要把 `userdebug` 测试通过的 remount 当成 `user` 也具备。
- 切换 lunch 会改变构建配置，尽量清理或确认旧产物不会再被误用。

- 固定配置文件 `build/envsetup.sh` 与 `build/make/envsetup.sh` 的路径可能随版本变化，使用本地 `help` 与官方文档。 将命令写进脚本时设置 `set -e`、检查退出码，并输出关键 `get_build_var` 以便 CI 追踪。
- 不要盲目在全局 `.bashrc` 自动 lunch，多个产品并发构建会互相污染。
### 第 10 课 `【核心必学】` 全编 m、单编 mm/mmm/mma 与 nsjail 沙箱
**一句话：全编用于生成完整产品镜像，单编用于快速验证模块。**

- `m` 可在源码根目录按目标构建，`mm`/`mmm` 与目录相关，`mma` 会构建并安装模块及其就近依赖。 选择命令前确认模块 name、安装分区、product 是否包含它；一个模块编译成功但没进入 `PRODUCT_PACKAGES`，最终镜像仍然没有它。

- 修改接口时还要同时构建实现、客户端、VINTF、SELinux 与测试。

```bash
m -j8
mm -j8
mmm hardware/interfaces/example -j8
mma packages/apps/Example
m Example
```

- 现代 Soong/Make 构建常使用 `nsjail` 将部分动作置于受限命名空间和文件系统沙箱，以隔离工具执行。 `nsjail` 报错可能来自宿主内核、用户命名空间、`/proc`、临时目录权限、容器 seccomp 或路径过长，不能简单删掉沙箱绕过。
- 先核对官方推荐内核与工具，再查具体失败的 action/命令；在企业容器中可能需要管理员提供兼容运行环境。

- 并发 `-j` 不是越大越快。 若链接阶段 OOM，降低并发、保留失败日志，并检查 Ninja action 与内存压力。 单编后若出现安装权限、SELinux label、RRO、overlay 或签名错误，说明模块已编出但产品集成未完成。
- 调试开发板可 `adb push` 或 `adb sync`，但必须确认目标路径、进程重启、权限与 verity/overlay 状态，且只对授权开发设备使用。

验收方式是建立模块—目标—安装路径矩阵：模块 name、源码目录、安装到 system/vendor/product、所属 product、额外权限和测试。用干净构建验证最终镜像中的文件哈希与单编产物一致，再检查 logcat、版本号与功能。不要因单编几十秒成功就跳过全编链接与 OTA 包验证。

- 遇到构建图不一致时，可查看 Ninja 目标、action 输入输出和 `out/soong/build.ninja` 相关节点，确认模块是否被产品选择、是否因条件关闭、是否用了错误工具链。 保留 `SOONG_VERBOSE=1` 等调试输出前先确认不会泄露签名信息；失败日志应包含完整 action 与前置命令。
- 清理问题只针对确认损坏的中间产物，不要动辄删除整个 `out/`，否则会失去定位证据并增加重建时间。
### 第 11 课 `【核心必学】` Soong、Blueprint、Android.bp 与 soong_namespace
**一句话：Soong、Blueprint、Android.bp 与。**

- Soong 是 AOSP 当前主要构建描述系统，`Android.bp` 使用 Blueprint 语法并由 Go/bootstrap 工具解析；最终生成 Ninja 交给构建执行。 `Android.bp` 没有通用编程逻辑，复杂的条件通常由 `select()`、product variables 或独立插件处理。
- 旧 `Android.mk` 仍可能通过兼容层存在，但新代码应优先遵循所在分支规范，不混用互相覆盖的定义。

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

- `soong_namespace` 为源码子树划定命名空间，减少同名模块冲突，并通过 `imports` 引用其他命名空间。 使用时要注意产品 include、visibility 与模块解析；并非所有目录都能随便新增 namespace，既有 AOSP 目录通常已有规则。
- `name` 是全局或命名空间内的模块标识，改名会影响依赖和安装；`visibility` 限制谁可引用，过宽会让耦合失控。

- Blueprint 常见错误包括语法少逗号、类型不符、变量未定义、glob 捕获生成文件、重复 name、缺 `defaults` 或禁用条件。 运行 `m <module>` 时可查看 Soong 解析错误；不要只删除报错模块，要查调用者。
- `bpfmt` 等工具可格式化，修改后重新生成/检查；厂商预编译文件应保留许可证和来源记录。

- 测试策略：为库添加 host/device 单测，为接口更新 AIDL/HIDL 兼容规则，检查 `required`、`vendor_available`/`product_available` 与分区边界。 一个模块能否进 vendor 取决于依赖闭包，不允许为了过编译把 system 私有库拉到 vendor。

评审时同时看 Android.bp 的依赖、init rc、SELinux、VINTF manifest 与测试，才是完整集成。
### 第 12 课 `【核心必学】` product_config、BoardConfig 与 device.mk
**一句话：产品定义回答“最终镜像包含谁”，板级配置回答“这个硬件如何构建”。**

- `product_config` 相关内容会生成/描述产品变量，`BoardConfig.mk` 常定义架构、分区、内核、AVB、文件系统和平台开关，`device.mk` 通过继承和变量把模块、文件与属性组合到产品。

- AOSP 不同版本目录结构变化，但“产品选择—板级硬件—继承链—产物规则”的思想一致。

```make
PRODUCT_PACKAGES += ExampleApp
PRODUCT_COPY_FILES += \
    device/example/common/config.xml:$(TARGET_COPY_OUT_VENDOR)/etc/config.xml
PRODUCT_PROPERTY_OVERRIDES += \
    ro.example.feature.enabled=1
VENDOR_SECURITY_PATCH := 2026-12-05
```

- `PRODUCT_PACKAGES` 决定预装模块，但模块必须可解析、安装路径合法且被分区依赖允许。 `PRODUCT_COPY_FILES` 只适合静态文件，注意源/目标路径、owner、权限和 SELinux context；复杂文件应定义 `prebuilt_etc` 等模块并声明 owner/group/mode。

重复复制同一目标会冲突。`PRODUCT_PROPERTY_OVERRIDES` 会影响系统属性，不得用来绕过安全控制、隐藏采集或伪造构建来源；属性命名应遵循分区与命名空间规则。

- `VENDOR_SECURITY_PATCH` 反映 vendor 镜像的安全补丁级别，必须与实际原厂安全补丁一致，不能随意填未来日期。 产品继承通常涉及 `$(call inherit-product, ...)`、mainline、GSI、Treble 与动态分区设置；改动继承顺序可能导致大量模块进入或消失。
- 使用 `get_build_var`、`dumpvar` 或生成的 product config 对比改动前后差异。

- 安全策略是 product 不依赖未声明的 vendor 库，vendor 不反向依赖 system 私有库；`PRODUCT_SOONG_NAMESPACES`、manifest 与 VINTF 共同维持边界。 改动后至少执行 product config 生成、单模块构建、全编、镜像检查和启动测试。
- 将“为什么预装、谁负责更新、权限/隐私影响”写进产品评审，避免把 demo 包误入量产。
### 第 13 课 `【核心必学】` RRO、静态 Overlay 与资源定制
**一句话：RRO、静态 Overlay 与资源定制。**

- RRO（Runtime Resource Overlay）是在运行时按 Overlayable 与策略覆盖目标包资源的机制；静态 Overlay 在构建时把资源合入，适合必须冻结的默认配置。
- 两者不是“随便改别人资源”的后门：target 需声明可覆盖身份，overlay 需有正确 manifest、targetPackage 与优先级，分区和签名也必须合法。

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

- 资源 ID、qualifier、字符串格式化与语言方向必须兼容；只改默认 `values` 可能让多语言回退不一致。 Overlay 的 AndroidManifest、`overlayable.xml` 与产品预装关系要审查。
- 升级目标 App 时若资源被移除或改名，overlay 必须回归；大量 overlay 也会增加包体和启动时资源解析成本。

- 调试可在 userdebug 上安装授权 overlay，并通过 `cmd overlay list`、`cmd overlay enable/disable` 验证；涉及系统签名或目标分区时按官方条件构建。 命令和权限随 Android 版本变化，以当前设备帮助为准。
- 不要用 overlay 修改安全关键文案、隐藏真实权限说明或伪造系统版本。

验收要覆盖：默认主题与夜间、中文与 RTL、不同屏幕密度、未安装 overlay 的回退、目标 App 更新后的兼容。静态与动态只选一种作为主策略，避免双重覆盖难以追踪。RRO 配置应进入产品包与 OTA，不能只留在开发机 `adb install`；最终在 `user` 正式包中检查生效结果。
### 第 14 课 `【核心必学】` ccache 与 RBE 加速的正确姿势
**一句话：ccache 与 RBE 加速的正确姿势。**

- `ccache` 缓存 C/C++ 编译器结果，适合频繁切换分支、清理产物或重复构建；它不能弥补错误工具链、频繁变化的绝对路径或不可重现参数。
- RBE（Remote Build Execution）把编译动作分发到受控远程执行环境，适合大型团队，但涉及源码/产物传输、认证、平台一致性、网络与数据合规，不能把它当免费的无限 CPU。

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

- `USE_CCACHE` 的名称和生效方式在不同 Soong/AOSP 版本中有变化，必须查本地源码和官方文档。 容量设置要留出源码、out、镜像与系统空间；定期查看命中/未命中与淘汰统计。 不要把未受信 PR 的产物写入共享缓存，也不要缓存含签名密钥路径或敏感构建环境的对象。 签名动作不应为了加速被缓存或跳过。

可复现性要求记录编译器、工具链、环境变量与源提交；若 ccache 命中却得到不同二进制，检查时间戳、路径映射和编译器版本。RBE 需为工具链做摘要、验证输出完整性，并限制谁能读写远端对象。验收比较“清理 out 后重建”和“增量构建”的关键产物/测试结果，不能只看到绿色输出就认为一致。

- 缓存安全还应包含生命周期管理：定期统计容量、淘汰率和损坏对象，升级编译器后重建或隔离旧缓存，任务结束清理临时凭据与源码映射。 共享缓存必须按项目/权限隔离，外部贡献者的不可信构建不能污染正式发布缓存。 若怀疑缓存投毒，立即停止发布、切换干净缓存重建、比较产物哈希与测试签名，并保留审计日志，而不是删日志后重跑掩盖。
### 第 15 课 `【核心必学】` 解剖 out/target/product 的整套产物

- 构建完成后不要只拿最大的 `super.img`。 `out/target/product/<device>/` 中通常有各分区镜像、符号、目标文件、`target_files` 与 OTA 中间产物；具体文件随 Android 版本变化。 镜像是否可发布、能否刷入、是否带正确签名、是否与设备分区表匹配，都要分别验证。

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


检查镜像可用 `file`、`unpack_bootimg`、`avbtool info_image`、`lpunpack` 等工具，但使用前确认工具与镜像版本兼容。稀疏镜像需 `simg2img` 转 raw 或由工具直接处理。校验哈希要与构建记录对应；带 `test-keys` 的产物只用于开发验证，不能发布给用户。

不同分区可能由不同编译/签名流程生成，不能把旧 `vendor_boot` 配新 `system` 后只凭能开机判断合格。

归档应包含源码 manifest、产品名、变体、构建命令、签名模式、SBOM/依赖、测试报告、镜像哈希和恢复包。开发产出与正式发布目录隔离，限制访问和保留时间。下一步进入启动链与动态分区，学会让这些镜像在正确位置被正确引导。

### 第 16 课 `【核心必学】` ARM64 完整启动接力：TF-A、OP-TEE、U-Boot 与 Linux
**一句话：ARM64 完整启动接力：TF-A、OP-TEE、U-Boot 与 Linux。**

- 典型 ARM64 启动链从 SoC BootROM 开始，按平台设计加载下一阶段。
- 常见层次可概括为 BootROM → ARM Trusted Firmware（如 `TF-A` 的 `BL2`、`BL31`）→ 安全世界 `OP-TEE` → 非安全世界 U-Boot（含平台早期 `SPL`）→ Linux Kernel/DTB（可打包为 `FIT` 或压缩的 `Image.lz4`）→ initramfs/`first_stage_init` → init → Zygote → SystemUI。
- 具体顺序、镜像边界和安全世界通信因 SoC BSP 而异，但“信任逐级建立、职责逐级移交”的原则一致。

- `BL2` 常负责早期平台初始化与下一阶段加载，`BL31` 提供运行时服务与 PSCI，`OP-TEE` 提供可信执行环境；`SPL` 是 U-Boot 的早期精简阶段，`FIT` 可承载 kernel、DTB、initramfs 与签名元数据，`Image.lz4` 是压缩内核形式。
- 把这些名词堆在一起没有意义，要能回答每一级“谁验签、谁传参、谁打印、出错时还能不能用 UART/下载模式”。

```text
BootROM
  -> platform early firmware / TF-A BL2
  -> TF-A BL31 + OP-TEE
  -> U-Boot / SPL
  -> FIT or Image.lz4 + DTB
  -> Linux kernel -> first_stage_init -> init -> Zygote -> SystemUI
```

- 调试按最远日志定位：完全无输出可能是供电、启动介质、BootROM/早期固件或串口；TF-A 后停可能安全固件、OP-TEE 或内存参数；U-Boot 停可能引导介质、环境、FIT 或 DTB；kernel 停可能驱动、根文件系统、dm-verity 或模块；`first_stage_init` 停可能 fstab、逻辑分区与 AVB；Zygote 停则查 SELinux、VINTF、服务依赖与 framework。
- 每次改一层后只刷匹配的镜像并记录版本，避免多变量同时改变。

- 为了把分层变成证据，可在串口记录中标注电源/复位、TF-A 打印、OP-TEE 初始化、U-Boot 版本、DTB 模型、kernel command line、init 与 Zygote PID。
- 对照设备树 compatible、memory/reserved-memory、时钟、电源域和串口引脚，确认日志来自目标硬件而不是旧镜像。

若 TF-A/OP-TEE 版本变化，应同时核对安全固件、签名和分区表；若只改 DTB，也要确认 dtbo/vendor_boot 与 kernel 的组合。任何 bootloader/安全固件替换都先在自有板与官方恢复包验证。
### 第 17 课 `【核心必学】` Android 13–15 镜像拆分、init_boot 与 dlkm
**一句话：Android 13–15 镜像拆分、init_boot 与 dlkm。**

- Android 13 以后，通用 ramdisk/init 被拆到 `init_boot.img`，生产设备通常需按目标 First API 和设备设计使用 `boot.img`、`init_boot.img`、`vendor_boot.img` 的组合。
- GKI（Generic Kernel Image）使核心内核可由 Google 提供，而厂商通过 `vendor_boot`、`vendor_dlkm` 承载设备特定模块与配置；是否启用 GKI、模块签名和分区布局完全由产品配置决定。

`dlkm` 是可加载内核模块集合，`vendor_dlkm` 通常放 vendor 模块与相关文件，`system_dlkm` 放 system 侧模块；`vendor_boot.img` 可包含 vendor ramdisk、DTB、bootconfig 等内容，`dtbo.img` 承载设备树 overlay。

`vendor_boot`、`boot`、`init_boot`、`vendor_dlkm` 与 `system_dlkm` 必须配套，不可把不同版本的文件混刷。

```bash
unpack_bootimg --boot_img out/target/product/<device>/init_boot.img --out unpack-init
avbtool info_image --image out/target/product/<device>/vendor_boot.img
ls -lh out/target/product/<device>/*_dlkm.img
```

- 不同设备/工具版本命令参数会变化，先查工具帮助和官方文档。 检查 `fstab`/`first_stage_mount` 的分区名、文件系统、slot、logical partition 与挂载选项；从 Android 12/13 起 first-stage init 负责 early mount 与动态分区加载。

`fstab` 中的条目、dtbo 与 product/vendor 配置若不匹配，会出现“镜像明明刷入但 first-stage mount 失败”。

- 安全上，加载模块必须匹配内核 vermagic、签名和分区策略。 不要把 `kernel` 模块从 `vendor_dlkm` 随手拷贝到 `system_dlkm`；不要把生产设备可加载模块控制关闭来“解决”验证错误。
- 验收要从串口看 init 挂载、检查 `/proc/modules` 或模块加载日志、验证 OTA 更新后所有分区仍与同一 build fingerprint 配套。
### 第 18 课 `【核心必学】` 动态分区：lpunpack、lpmake 与 super.img
**一句话：动态分区：lpunpack、lpmake 与 super.img。**

- 动态分区把 system、vendor、product、odm 等逻辑分区放进 `super` 物理容器，通过 metadata 描述分区表和大小。 `lpunpack` 可查看/解包 `super.img`，`lpmake` 用分区大小、group、metadata 和镜像重新打包。
- 它解决固定分区空间浪费，但也让分区表、槽位和 metadata 成为启动关键，不能把 `super.img` 当普通 tar 包随意压缩。

```bash
lpdump --info super.img
lpunpack super.img unpacked/
lpmake --metadata-size 65536 --super-name super \
  --metadata-slots 2 --device super:<size> \
  --group main:<group-size> \
  --partition system:readonly:<system-size>:main \
  --image system=system.img --output super.repacked.img
```

- 命令字段随工具版本与设备配置变化，以上只展示结构。 大小必须考虑 metadata、slot、group、alignment、稀疏格式和保留空间；重打包必须保持目标分区表、slot 数与 group 配置一致。 先备份原 `super.img` 和分区表，核对哈希、文件大小、sparse/raw 类型，只在授权开发板验证。

- 动态分区不是“空间随便扩大”：物理存储容量、每个 group 的最大大小、`super` 槽位、OTA 复制空间与 metadata 都会限制。 扩容后若 metadata 未更新、分区跨越物理边界或 AVB hash 不匹配，设备会卡在 first-stage init。
- 使用 `lpdump` 比对原始与修改后的 metadata，不要把 AOSP 通用镜像直接塞进厂商设备而忽略 board header。

验收：解包后检查每个镜像名、大小、文件系统、SELinux labels、哈希；用 `lpmake` 重打包但内容不改时，确认 metadata 合理、能刷入、能启动、能读回；再做一次单分区替换测试。所有验证限定在自有/授权样机，不在生产个人设备上尝试。
### 第 19 课 `【核心必学】` A/B 槽位、Virtual A/B 与 fastbootd
**一句话：A/B 槽位、Virtual A/B 与 fastbootd。**

- A/B 设备维护两个系统槽位，更新时写入非活动槽位，成功后再切换；它减少升级停机，但需要足够镜像空间。 Virtual A/B 在部分 Android 版本中用 COW（copy-on-write）快照在共享数据分区暂存变更，合并后释放空间，从而降低双份完整分区占用。
- 具体机制、支持条件和是否启用由产品配置、芯片 BSP 与 Android 版本决定，不能仅凭术语假设所有设备一样。

- `fastbootd` 是用户空间 fastboot，可动态访问逻辑分区和更新流程，适合授权开发机上查看/刷新分区。
- 进入 `fastbootd` 与 Bootloader fastboot 的输出不同，`fastboot getvar current-slot`、`fastboot getvar is-userspace` 可辅助确认。

不要把 `fastboot reboot fastboot` 当作无风险操作，先确认设备支持、分区布局和恢复路径。

```bash
fastboot getvar current-slot
fastboot getvar is-userspace
fastboot reboot fastboot
fastboot getvar is-userspace
```

- Virtual A/B 设备常见的 `super` 空间计算要包含 current、inactive 或 COW 临时需求，以及 OTA 合并空间。 若 `lpmake` 把分区做得过满，快照无法应用会导致 `update_engine` 失败。
- OTA 测试必须从指定旧版本升级到目标版本，检查 snapshot merge、重启次数、回滚槽位、用户数据保留和最终 `super` 状态。

- 排障先看 `update_engine` 日志、`logcat -b all`、`fastboot getvar` 和 metadata，不要一上来 `fastboot -w`。 在测试设备上可验证切换槽位并切回，但必须了解设备是否保存 slot 标记与是否擦除数据。
- 生产设备上不可随意解锁或切槽；安全策略、bootloader 锁定状态、AVB 与产品认证可能限制这些操作。 验收应记录机型、slot 数、Virtual A/B 开关、数据分区容量、升级结果和回滚方案。
### 第 20 课 `【核心必学】` AVB、vbmeta、dm-verity 与 rollback_index
**一句话：AVB、vbmeta、dm-verity 与 rollback_index。**

- AVB（Android Verified Boot）用 vbmeta 中的描述符、公钥和签名验证 boot/system/vendor 等镜像完整性；dm-verity 对块设备建立哈希树，发现运行时篡改。 `rollback_index` 用于防回滚，如果旧版本的安全版本号低于设备/熔丝记录，可能无法启动。
- 不同平台对 rollback index 的存储、升级与熔丝策略不同，写入前必须按官方文档确认，不能为了调试随意改 AVB 或熔丝值。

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

- `adb remount` 在现代 AOSP 常依赖 `adb disable-verity`、overlayfs、userdebug 与 reboot；它只应用于短期授权调试，成功后改动可能在重启或 OTA 被清除，user 构建不可假定支持。
- 不要把“关闭验证”作为长期方案，不要修改生产设备 rollback_index/熔丝来装旧包。

修改分区后需要按产品流程重签 vbmeta 并验证 AVB 链，而不是用 `fastboot --disable-verity` 掩盖。

- 验收要从串口/属性确认 verified boot 状态、verity mode、vbmeta digest，再检查 `adb remount` 的构建类型与结果。 升级/回滚测试不要误用降级绕过；验证目标版本安全补丁和 rollback index 合规。
- 若出现 dm-verity 错误，先比对镜像哈希与重签记录，别急着重刷全部分区。
### 第 21 课 `【核心必学】` UART（双线异步串口通信） serial、dmesg、pstore 与 ramoops
**一句话：UART（双线异步串口通信） serial、dmesg、pstore 与。**

- 串口是 Bootloader、早期内核和 early init 的“黑匣子”。 只接 UART TX/GND/RX 时，必须先确认板端电平是 1.8V、3.3V 还是其他规格；**VCC 通常不要接**，错误电压可能烧毁 SoC。 常见 RK 调试串口为 1500000，其他平台可能是 115200，必须以硬件文档为准。
- 串口日志应保存时间、设备序列、固件哈希和完整启动，不要只截最后一行。

```bash
picocom -b 1500000 /dev/ttyUSB0
# 或
python3 -m serial.tools.miniterm /dev/ttyUSB0 1500000
adb shell dmesg
adb shell logcat -b all -d
```

- `dmesg` 反映内核消息，`logcat` 包含 system/main/crash 等缓冲区，`pstore` 可在支持的平台上保存崩溃/重启前日志，后端可为 `ramoops`（保留内存）或其他机制。 是否启用、挂载位置与保留大小取决于内核配置和设备树，不是每块板默认都有。
- 查看 `/sys/fs/pstore`、`/proc/pstore` 或平台文档；读取后保存再清理，避免覆盖下次现场。

- 串口日志要分阶段：无任何字符可能是供电、线序、波特率、BootROM 或固件；固定停在某 bootloader 提示查下一阶段镜像；kernel panic 保留完整 oops/调用栈；early userspace 失败要看 first-stage init；SystemUI 循环则需 logcat、SELinux 与系统服务。
- 不要用猜测替换关键证据，也不要上传包含密钥、序列号、客户数据的完整日志到公共渠道。

建议在实验室搭建串口服务器或可靠 USB TTL，确保地线共地、隔离与防静电。调试时同步记录设备树、内核、U-Boot 与 ramdisk 哈希。通过串口打断启动进入 U-Boot 命令行的行为可能受安全配置限制；只对自有/授权设备使用，且不得绕过 `secure boot` 或访问未授权生产设备。

- 串口采集脚本应从设备上电前开始并持续到系统稳定，按时间戳保存原始字节，避免终端软件把重复行去重或截断。 日志中包含异常重启时，先核对 pstore/ramoops 是否有上次崩溃、查看 reset reason 与 PD/时钟驱动，再判断是软件 panic、看门狗还是供电抖动。
- 复现实验记录每轮镜像哈希、温度、负载和 SD/eMMC 状态；同一块板连续无日志时也检查电源轨与启动介质，而不是只改软件。 抓到的日志先脱敏再共享，保留原始受控副本用于审计。
### 第 22 课 `【核心必学】` 卡 Logo、循环重启与变砖的五步救砖 SOP

救砖的第一原则是停止盲目重刷。先固定现场：设备型号、硬件版本、最后写入的镜像、操作命令、串口完整输出、是否能进 fastboot/下载模式、是否有官方原包和签名恢复工具。五步 SOP 可概括为“确认目标 → 选择最低风险通道 → 保存日志与哈希 → 恢复已知良好组合 → 验证并复盘”。

```text
1. 确认板型/授权/供电/串口/恢复包哈希
2. 能进系统：adb 只读抓日志；能进 fastboot：getvar 查槽位与状态
3. Bootloader/内核早期：UART + pstore；下载模式：MaskROM/FEL 视平台文档
4. 只刷匹配的原厂签名包或已知良好镜像组合，不混用版本
5. 恢复后核验 AVB、分区、版本、SN/MAC/efuse 记录并复盘根因
```

- 能进入 fastboot 不代表应执行 `fastboot -w`；先查 current-slot、build fingerprint、AVB 与错误，确认只是某个分区错误还是分区表被破坏。
- 若 last known good 需要回滚，先确认 rollback_index 是否允许；被防回滚拒绝时按厂商官方恢复路径，不应擦除熔丝或修改安全芯片。

黑砖时需使用官方 `Loader`/`MaskROM` 或 `FEL` 路径，且确保供电、USB 数据线、驱动和目标芯片匹配。

- RK 与全志的下载工具后文详讲，但通用规则相同：不跨芯片刷 Loader/boot0，不用来源不明的“万能固件”，不把个人设备或客户设备当作实验品。 恢复后至少验证串口、启动、触摸/显示、Wi-Fi、音频、传感器、SN/MAC、OTA 与签名状态。
- 把事故原因归属到镜像、分区、签名、bootloader、kernel、SELinux 或硬件，并将最小复现写入复盘。

- 为救砖演练准备一张不可变清单：设备序列与板卡版本、允许使用的恢复模式、官方原包路径与哈希、串口参数、电源适配器、USB 线、可用槽位/分区备份、联系人以及禁止动作（例如禁止写 efuse、禁止 `fastboot -w`、禁止刷未知 Loader）。
- 操作时一人执行一人核对命令与目标序列，任何输出 “waiting for device” 时先确认状态而不是盲目重复。 恢复后若发现 SN/MAC、校准数据或安全状态异常，应停止入库并走返修，不以“能开机”判定成功。
### 第 23 课 `【进阶精通】` 瑞芯微芯片家族与合法 SDK 获取

瑞芯微 RK 平台覆盖从入门平板/工业控制到高性能边缘计算的多代 SoC。常见型号如 `RK3399`（双大核 Cortex-A72 + 四小核 A53）、`RK3566`/`RK3568`（四核 A55，后者常带丰富工业接口）、`RK3576` 与 `RK3588`（多核高性能、多屏和更强 NPU/多媒体）。

具体 CPU/GPU/NPU 规格、接口、ISP 与视频能力以对应 datasheet 和官方文档为准，不能只靠型号数字推断所有板卡功能。

| 平台 | 常见定位 | BSP 学习重点 |
| :--- | :--- | :--- |
| RK3399 | 较早的高性能应用/工控 | 多核调度、传统 Android BSP、显示与多媒体 |
| RK3566 / RK3568 | 主流边缘计算、商业显示、工业终端 | 接口扩展、NPU、Android/Linux 双生态 |
| RK3576 / RK3588 | 更高性能与多屏/AI 场景 | 启动链、动态分区、GKI/内核版本、量产认证 |

- SDK 必须从芯片原厂、正式授权代理或板卡厂商提供的渠道取得；访问前确认账号、许可证、支持周期和对应芯片/板卡版本。 公开 GitHub 可提供部分 U-Boot、内核和工具，但不等于完整 Android 商业 BSP 或认证材料。
- 不要传播 NDA 源码、密钥或客户定制补丁，也不要从论坛下载来路不明的完整 SDK 压缩包。

- 拿到 SDK 后先读 release notes、版本矩阵、已知问题、硬件差异与烧录说明，核对芯片型号、DDR、eMMC、PMIC、Wi-Fi、屏幕与摄像头。
- SDK 目录常包含 bootloader、kernel、Android/系统、外部组件、工具和文档；`rk_android` 等命名因厂商交付方式不同而变化，不要硬改目录名假装适配。 未经授权不要对未知设备尝试 Loader、MaskROM 或 efuse 操作。

- 团队接管 SDK 时建立资产卡：合同/许可证范围、允许使用的项目、SDK 获取渠道与校验、支持联系人、源码分支、预编译 blob 清单、开源与第三方许可证、补丁仓库和到期/维护策略。 把厂商更新包放到只读制品库，由负责人审核后再合并，不在任意成员桌面扩散压缩包。
- 若 SDK 含 NDA 材料，限制访问并禁止提交到公开仓库；产品量产后仍需按合同保留对应源码与取证材料，避免供应链审计时无法解释镜像来源。
### 第 24 课 `【进阶精通】` RK Android SDK、rk_android 与 build.sh
**一句话：RK Android SDK、rk_android 与 build.sh。**

- RK Android SDK 通常将 U-Boot、内核、Android 系统、器件固件与打包工具组合在一起。 `rk_android` 是常见源码组织名或 Android 部分所在语义，不是万能命令；实际布局取决于芯片代数与交付版本。
- 进入 SDK 后先阅读顶层 README、`build.sh -h` 或板厂脚本，核对默认 lunch/product、输出目录与所需环境。

不要直接把 AOSP 的通用命令照搬，原厂构建往往封装了 U-Boot、kernel、resource、rootfs 和 `update.img` 打包。

```bash
# 参数因 SDK 版本而异，执行前先读 build.sh -h 与厂商 README
./build.sh -h
./build.sh lunch
./build.sh -U
./build.sh -K
./build.sh -A
./build.sh -u
```

- 常见选项可能分别构建 U-Boot、kernel、Android 与完整 update 包，但字母和组合必须以当前 `build.sh` 为准。 修改设备树后只编 kernel，修改 bootloader 后只编 U-Boot，变更 Android 框架再编系统；最后仍需生成一致的整包。
- 不要凭记忆输出参数，尤其不要在板厂脚本默认使用 `sudo` 或改宿主全局配置时盲跑。

- SDK 包含预编译 `rkbin`、DDR 初始化、Loader blob、安全固件与工具；这些二进制可能受许可证保护，不能反编译用于绕过安全机制。 源码树里还要区分 `kernel`、`u-boot`、`device`、`external`、`frameworks`、`hardware`、`rkbin` 与输出。
- 构建日志要保存完整命令、提交、产物哈希和分支，不要只保存终端截图。

- 验收是在 Cuttlefish 或授权 RK 板上完成“只读获取当前版本—单编 U-Boot/Kernel—产物替换—整包构建—恢复原镜像”的闭环，不改变熔丝或发布签名。
- 核对 output 中 `trust.img`、boot、rootfs/super、misc 与 parameter 是否配套；如果任意镜像哈希或分区大小变化，先在开发环境解释原因。
### 第 25 课 `【进阶精通】` RK 分区与固件：MiniLoaderAll、trust.img、misc.img
**一句话：MiniLoaderAll、trust.img、misc.img。**

- RK 平台启动与烧录通常涉及 `MiniLoaderAll`（早期 Loader 组合）、`trust.img`（安全世界/Trusted Firmware 相关镜像）、`misc.img`（bootloader 消息/恢复指令与 A/B 控制相关）、`parameter.txt`（分区表）、boot/recovery/system/vendor 等分区，最后由打包工具生成 `update.img`。

不同芯片/Android 版本可能使用 `uboot.img` 或不同安全固件布局，文件存在不代表可以跨板使用。

```bash
# 只读检查示例：先用官方工具，确认芯片与镜像版本
./rkImageMaker -unpack update.img unpacked/  # 参数名以实际工具 -h 为准
cat unpacked/parameter.txt
sha256sum unpacked/*.img update.img
```

- `parameter.txt` 定义分区名、offset、size、文件系统等，必须与设备物理存储、GPT/分区组、super 动态分区和打包工具一致。 `misc.img` 常由 bootloader 读取启动命令、恢复/wipe 状态或 A/B 元数据；随意清空 `misc` 与擦除用户数据不是一回事。
- `trust.img`/安全固件包含的密钥和签名只由授权渠道提供，不能替换成来源不明的镜像以关闭 `secure boot`。

- 解析 `update.img` 时先确认工具版本、芯片代数和封装格式。 镜像包可能包含 file list、checksum、签名、分区镜像与 metadata，不能简单当 zip。 检查包内文件后与原厂发布说明对照；如果解包后重打包导致 header、校验或签名变化，应在授权设备验证并能恢复。
- 不要把 `MiniLoaderAll` 当作通用救砖 loader，MaskROM 工具可能还需要特定 DDR 初始化或下载 bin。

- 量产时还要保留每块板的分区配置、固件版本、序列号与烧录日志。 升级或维修只能使用对应产品/芯片/存储配置的官方包；跨板使用错误分区表可能破坏 GPT、bootloader 与用户数据。
- 若出现 “download boot fail” 或 “check chip match fail”，先核对驱动、线缆、进入的下载模式、芯片 ID 与镜像匹配，不要反复强行写。
### 第 26 课 `【进阶精通】` RK 烧录与救砖：MaskROM、Loader、RKDevTool 与命令行
**一句话：RK 烧录与救砖：MaskROM、Loader、RKDevTool 与命令行。**

- RK 常见烧录模式包括 `Loader` 与 `MaskROM`。 Loader 依赖可运行的部分引导程序，进入快、风险相对低；MaskROM 是 SoC 内部 BootROM 下载模式，常用于引导损坏或无法进入 Loader 的恢复，但具体进入条件、短接点和工具版本以板卡/芯片文档为准。
- `RKDevTool` 用于 Windows 图形烧录，Linux 可用 `upgrade_tool`、`rkdeveloptool` 等官方或社区认可工具，功能有重叠但命令/协议支持不完全相同。

```bash
# 仅对自有/授权设备；先列出设备，不执行写入
upgrade_tool ld
rkdeveloptool ld
rkdeveloptool rci
```

- 读取芯片信息、Loader 版本、存储容量与 security state 后，明确使用整包还是单分区。 整包 `update.img` 适合恢复已知良好构建；单分区刷写适合调试，但必须保证与其余分区版本一致。
- 写入命令可能因版本不同而变化，本文不提供通用“一键强刷”；按厂商工具 `-h` 与板卡说明选择，先备份能读出的关键分区，并确认不会写入 efuse。

- 进入 MaskROM 前核对供电与 USB 线序，不要短接未知引脚。 若短接点错误可能造成短路或损坏；没有硬件经验时使用板卡官方按键/测试点并防静电。 工具识别到芯片并不代表目标存储、Loader 与固件匹配；核对 chip ID、DDR、storage、secure boot 与签名要求。
- 对受安全启动保护的设备，绕过校验既可能失败也违反合规边界。

救砖验证包括：串口能完整启动、fastboot/系统可读回、分区表一致、SN/MAC 保持、OTA 可用、AVB 状态正确。记录从哪一步由黑砖恢复、使用了哪个工具版本和包哈希，形成复盘。不要将临时通过 MaskROM 刷入视为长期生产流程；量产线应有受控烧录站、身份认证、设备绑定与错误处理。

- RK 烧录工具会缓存配置、设备列表或上次镜像路径，工位切换产品时要在开始前核验目标芯片、存储容量、固件版本和操作日志，不能沿用上一位操作员的勾选项。 对只读查询、Loader 下载和整包写入定义不同权限；量产座席不应拥有修改熔丝或未授权调试命令的权限。
- 批量失败按错误码分类隔离，保留串口/USB 枚举、设备序列与工具日志，避免反复重试损坏接口或掩盖批次性供电、DDR、存储问题。
### 第 27 课 `【进阶精通】` RK 硬件加速栈：RGA、MPP 与 RKNN/NPU
**一句话：RK 硬件加速栈：RGA、MPP 与 RKNN/NPU。**

- RK 平台常提供 `RGA`（Raster Graphic Acceleration，2D 缩放/旋转/格式转换等图形加速）、`MPP`（Media Process Platform，硬件编解码/图像处理框架）与 `RKNN`（Rockchip Neural Network 工具链与运行时，用于 NPU 推理或部分芯片 AI 加速）。

能力随 SoC 型号、内核驱动、libdrm/OpenCL 与 Android HAL 封装不同，必须查对应型号能力矩阵。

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

- 集成多媒体时先确认 buffer 格式与 ownership：相机、surface、dmabuf、GPU、RGA 和编码器之间跨组件传帧，错误同步会造成花屏、卡顿或泄漏。 不要为追求速度把私有驱动和库以不兼容许可证打包；不要把 Widevine/HDCP 等受保护内容绕过硬件安全链路。
- RKNN 模型转换应记录原始模型来源、量化数据集、评估指标、输入输出与版本，不能只看 demo 能跑一张图。

- 验收包含功能正确、并发稳定、专业性能采集和异常恢复：连续 30 分钟编解码不泄漏，分辨率与码率覆盖目标场景，RGA 与 GPU/CPU 不产生忙等，NPU 热降频后延迟可解释。 对比关闭硬件加速时的输出、延迟和功耗；若使用 vendor 私有库，保留许可证、ABI、符号和版本清单。
- 最后检查 Android HAL/Codec2、媒体权限、DRM 合规与 CTS/VTS 相关项。
### 第 28 课 `【进阶精通】` 全志芯片家族与 longan、brandy、tina 三套 SDK
**一句话：全志芯片家族与 longan、brandy、tina 三套 SDK。**

- 全志 Allwinner 面向消费、工业与车载的 SoC 包括 `H616`/`H618`、`A133`、`A523`、`T507` 与 `T527` 等；型号对应 CPU/GPU/NPU、显示、摄像头、接口与长期供货能力不同，不能仅凭一个数字判断 Android 版本或认证状态。
- 研究全志 BSP 应先区分三类 SDK：`longan` 常指较新的 Android/Linux 统一平台树；`brandy` 侧重 bootloader（如 U-Boot/早期引导）及相关组件；`tina` 常用于 Linux 系统/板级 SDK。 命名与分支随芯片代际变化，以厂商文档为准。

- `T527` 等平台可能具有多核应用处理器、图形/多媒体与 AI 加速能力，具体适合工业、商业显示或边缘终端；Android 产品还需处理 GMS/认证、安全启动和分区要求。 先拿到官方/授权 SDK、release notes、硬件原理图、DDR 与 PMIC 配置、烧录说明，再决定研究路径。
- 社区 linux-sunxi 资料有助于理解开源 U-Boot/内核，但不能代替原厂 Android BSP。

```bash
# 只记录 SDK 形态与可用文档，不在未知目录自动执行脚本
find . -maxdepth 2 -type d | sort
git -C <sdk-repo> describe --always --dirty
./build.sh -h
```

- `longan`、`brandy`、`tina` 之间有共享代码也有独立 release，复制补丁时要确认源/目标分支、编译脚本、内核版本、工具链和配置文件。
- 不要把 RK 的 `parameter.txt`、RKDevTool 或 `trust.img` 直接搬到全志；同样不要把全志 `env.cfg`、`sys_config.fex` 当成 AOSP 标准配置。 硬件 BSP 是强绑定关系，跨平台只复方法论。

- 合规上，原厂 SDK 和 NDA 文档不得公开传播，固件包不得包含未授权 DRM keybox 或个人证书。 开发阶段记录每次配置差异、FEL/串口参数、boot0/U-Boot 版本和原厂恢复包哈希。 量产前再核对认证与安全启动要求；如果只有社区支持而没有合法授权，应只做公开资料允许的学习与自有硬件适配。
### 第 29 课 `【进阶精通】` 全志编译配置：u-boot-sunxi、boot0、env.cfg 与 dragon/pack
**一句话：全志编译配置：u。**

- 全志底层通常涉及 `u-boot-sunxi` 源码/分支、芯片相关的 `boot0` 或 SPL 阶段、设备树 `board.dts`、环境配置 `env.cfg`、旧平台遗留的 `sys_config.fex` 与打包工具。
- `sys_config.fex` 是历史配置体系，较新平台更多转向设备树与不同配置工具，不能把旧教程的 fex 修改当成所有新芯片标准。 `dragon` 或 `pack` 常作为厂商构建/打包入口，具体命令以所选 SDK 文档为准。

```bash
# 示例流程，工具名、目录和参数必须由厂商 README 校验
./build.sh config
./build.sh
./build.sh pack
```

- `u-boot-sunxi` 的 defconfig、环境 offsets、boot0/SPL、PMIC/DDR 参数与启动介质有关；`env.cfg` 可定义 boot 命令、串口和控制台行为，修改时注意语法、编码和安全策略。 `board.dts` 描述外设与引脚，需和原理图、pinmux、供电与驱动匹配。
- boot0/SPL 编写错误可能让串口无输出，DDR 参数或 PMIC 错误可能直接无法启动，只能通过 FEL/pack 恢复。

- `dragon` 在不同 SDK 中可能指脚本、配置工具或打包入口，不是统一标准；执行前 `-h`/README。 打包工具按分区表、文件列表、校验和签名生成整机镜像，签名的公钥/私钥、证书与安全启动配置应受控。 不要把 `pack` 输出直接当最终量产包，需核对镜像版本、SN/MAC 写入工具、签名模式与恢复方案。

- 验收采用“从授权板原始包提取基线—只改一个配置—编译—打包—串口观察—恢复”的小步法。 保存 build log、`.dts` 与 `env.cfg` 差异、boot0/U-Boot 哈希和最终包校验。 若串口在 boot0 之前无输出，先查供电/硬件/FEL/工具，不要盲目替换未知 boot0。
- 所有打包/改写只在自有板与授权资料范围内。

- 配置变更最好用版本控制保存原始厂商文件、实验分支和每次回退点，避免直接覆盖 SDK 默认配置。 `board.dts`、PMIC/DDR 参数、`env.cfg` 与 boot0/SPL/U-Boot 分别由谁提供、兼容哪个芯片步进和板卡版本，要写入变更单；不同硬件 revision 应使用独立 dts/defconfig。

打包产物记录分区表、镜像哈希、签名证书与产测参数，不能把开发调试点（例如关闭 SELinux、解锁调试口、任意 root）带入量产固件。若厂商工具版本升级，先重新跑最小启动和恢复测试。
### 第 30 课 `【进阶精通】` 全志烧录与救砖：FEL、EFEX、PhoenixSuit/LiveSuit 与 sunxi-fel
**一句话：全志烧录与救砖：FEL、EFEX、PhoenixSuit/LiveSuit。**

- 全志设备的应急下载通常涉及 BootROM `FEL` 模式；较老平台/产品还可能出现 `EFEX`、PhoenixSuit、LiveSuit 等刷机工具。 工具名称、驱动与镜像格式随 SoC 代际变化，不能把 PhoenixSuit 当所有新芯片的通用工具。
- `sunxi-fel` 是开源工具，可用于识别处于 FEL 模式的设备、读取芯片信息或在授权情况下执行受支持的操作，但它不能替代厂商完整量产烧录链。

```bash
sunxi-fel version
sunxi-fel -l
sunxi-fel sid
```

- 仅读版本、设备列表与芯片信息并不等于写入；任何 `sunxi-fel write`、擦除或执行固件的命令都必须先有设备授权、精确芯片/板型文档、正确 payload 与恢复包。 FEL 模式常通过按键、短接或引导损坏自动进入；操作前确认 USB 线、供电、驱动和板上测试点。
- 错误短接可能损伤电路；不要用未经确认的“一键进入 FEL 脚本”。

- PhoenixSuit/LiveSuit 等图形工具只能在官方支持与授权环境使用，镜像必须匹配板型。 EFEX 等较老工具与驱动可能依赖特定 Windows 版本和签名，不应为了兼容性关闭系统安全或安装来源不明驱动。
- 量产环境应固定工具版本、授权、日志采集与操作员权限，记录每次烧录的设备 SID 或序列、镜像哈希、结果与重试次数。

- 救砖先确认是否进入 FEL、USB 枚举与芯片型号；再判断问题是 boot0/U-Boot、分区表、镜像签名还是硬件。 不要用来源不明固件，不写与目标无关的 efuse/密钥。 恢复后验证串口、rootfs、Wi-Fi/MAC、SN、传感器、AVB/secure boot 与 OTA，并将真实根因和最小复现归档。

- 全志工具链中的驱动、USB 下载协议、镜像格式与芯片代际强相关，工位升级工具前要在备用板验证识别、写入、断电恢复和日志采集。 操作员只看到批准的工单与匹配包，不直接从聊天群或网盘复制未知文件。
- 若设备已启用安全启动或带唯一身份，恢复流程应与授权服务配合，不能以重新烧写普通包绕过签名；无法通过官方路径恢复的设备进入隔离仓，避免反复连接造成更大损失。
### 第 31 课 `【进阶精通】` 全志多媒体：G2D 与 VE/CedarX
**一句话：全志多媒体：G2D 与 VE/CedarX。**

- 全志平台常提供 `G2D` 2D 图形加速与视频引擎 `VE`，软件框架/历史组件中常见 `CedarX` 名称。 `G2D` 可承担 blit、缩放、旋转、格式转换与合成；`VE`/`CedarX` 涉及硬件视频编解码、显示管线与用户态组件。
- 不同芯片和 Android 版本可能已转向 Codec2、libcedar 或其他 HAL 封装，因此要查具体 SDK 的接口与能力，而不能只看旧例程。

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

- 调试多媒体不能用“能播一个 mp4”当完成。 要覆盖目标 codec/容器、分辨率、帧率、横竖屏、旋转缩放、HDR/SDR、音频同步、暂停恢复、seek、连续切换与低内存。 G2D 与 GPU 共享缓冲区时，检查格式和 fence 同步，避免撕裂/花屏；视频解码 buffer 生命周期错误会导致硬件挂起或内存泄漏。
- 记录 YUV 格式、stride、色彩空间和旋转元数据。

- 安全合规方面，DRM 内容须走获得授权的 Widevine/HDCP 链路，不绕过保护，不以 root 修改受保护输出。 自定义硬解组件要核查许可证和专利，不能从未授权 SDK 拷贝闭源库。 性能验证同时看 CPU/GPU/VE 利用率、功耗和温度；热降频后是否掉帧、解码器是否超时恢复，比单次跑分更重要。
- 最后把 Codec2/HAL、权限、SELinux、CTS/VTS 媒体测试纳入发布清单。
### 第 32 课 `【进阶精通】` 原生 AOSP、RK 与全志 BSP 对比选型
**一句话：选芯片和 BSP 不是“核心越多越好”。**

- 原型验证可优先 Cuttlefish 或官方公开开发板；商用产品要同时看 Android 版本与长期安全补丁、GKI/内核策略、认证计划、BSP 质量、NPU/多媒体、接口寿命、供货与工程支持。

- RK 与全志各有广泛生态，但具体能力取决于型号、SDK 和板厂，不能做一个覆盖所有产品的绝对排名。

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
### 第 33 课 `【进阶精通】` 告别 test-keys：release-keys 与 target_files 重签
**一句话：开发构建常用 test-keys，它只能用于验证，不能作为用户版本发布。**

- 正式产品必须使用受控的 `release-keys`（Android 发布密钥体系），覆盖 build、platform、shared、media、networkstack、sdk_sandbox、verity 等不同类型，具体密钥集合随 Android 版本变化。
- 签名私钥应由组织安全保管，使用受控 HSM/签名服务或离线构建环境，禁止进入 Git、镜像缓存或普通日志。

- `target_files.zip` 是重签与 OTA 的关键输入，包含系统分区内容、META、设备配置、原始签名信息与构建指纹信息。
- 重签不能只给最终 `boot.img` 加一层签名就结束，必须使用官方 `sign_target_files_apks` 或当前版本对应工具重建整包，更新 vbmeta/AVB、apk 证书、ota keys 与 release 配置。

不同 Android 版本的脚本路径和参数可能移到 `build/make/tools/releasetools/`，执行前查本地 `-h` 与官方发布构建文档。

```bash
# 示例：Android 构建/重签工具随版本变化，路径与密钥映射以本地帮助为准
./build/make/tools/releasetools/sign_target_files_apks \
  -o -d security/release_keys \
  out/target/product/<device>/target_files-*.zip \
  signed-target_files.zip
```

- 密钥别名与目录映射必须准确，错误映射会导致 APK、OTA 与 AVB 证书不一致。
- 签名前生成干净构建，核对 `BUILD_FINGERPRINT`、`VENDOR_SECURITY_PATCH`、版本号、产品配置与目标设备；签名后验证每个 APK 证书、boot/vbmeta 签名、`avbtool`、target_files 内容和最终镜像哈希。 禁止复用泄露密钥或从网上复制 `testkey.pk8` 冒充正式密钥。

验收要证明“从源码/目标文件到最终包”的完整可追溯链，而不是只展示一个已签名 APK。记录签名操作者、时间、密钥指纹、工具版本、输入输出哈希和审批。个人学习可用临时的自建开发密钥练习流程并在设备明确标注非生产构建，但不要把自建测试密钥或测试证书用于真实上线。
### 第 34 课 `【进阶精通】` OTA：ota_from_target_files、全量/差分与 update_engine
**一句话：OTA：ota_from_target_files、全量/差分与。**

- OTA 包从旧版和新版 `target_files` 或已准备镜像生成，`ota_from_target_files` 可制作全量或差分/增量包；设备端 `update_engine` 负责下载、验证、写入 A/B 槽位或生成 Virtual A/B 快照并触发重启。
- 能否生成差分包取决于两版 `target_files`、工具链、签名和元数据一致，不是把两个 zip 做二进制 diff。

```bash
./build/make/tools/releasetools/ota_from_target_files \
  -i old-target_files.zip \
  signed-target-files.zip \
  ota-incremental.zip

./build/make/tools/releasetools/ota_from_target_files \
  signed-target-files.zip \
  ota-full.zip
```

- 脚本名、参数、Python 环境、payload 与签名方式随 Android 版本变化，示例须按本地帮助和 release 文档核验。 全量 OTA 用于跨大版本或无法差分的场景，体积更大但逻辑简单；增量 OTA 依赖源版本哈希和块数据，若旧机被修改、分区表或 target_files 不匹配会失败。
- 发布前从多个真实源版本升级，不要只在最新版到最新版测试。

- `update_engine` 排障看 logcat 中 update_engine 分区与 `update_engine_sideload`、`/data/misc/update_engine` 日志、分区剩余空间、payload 签名、slot 状态、网络和重启次数。
- Virtual A/B 还要检查快照空间、COW 合并与 OTA 后首次启动是否能完成 merge。 设备时间、证书有效期错误也可能影响验证，但不能通过关验证解决。

验收矩阵：冷启动正常、下载中断恢复、校验失败拒绝、空间不足提示、成功切换/回滚、断电或重启后重试、用户数据保留、版本号与安全补丁正确。保留 OTA 包哈希、前后 target_files、设备序列和完整日志，不能只凭“提示安装成功”。正式 OTA 必须有受控密钥与发布审批。
### 第 35 课 `【进阶精通】` SELinux、neverallow、VINTF 与 compatibility_matrix
**一句话：SELinux、neverallow、VINTF 与。**

- Treble 将 system 与 vendor 解耦，VINTF（Vendor Interface）声明两侧提供的 HAL、服务、内核接口与兼容矩阵。 SELinux 限制进程能访问的对象与权限，`neverallow` 是编译期防止违反核心安全规则的红线。
- Android 启动失败常见链条是“服务起不来→SELinux 拒绝→VINTF 没声明或不匹配→init rc/权限错误”，不能靠 `setenforce 0` 发布。

```bash
adb shell getenforce
adb shell dmesg | grep -i 'avc: denied'
adb shell logcat -b all -d | grep -iE 'avc: denied|vintf|servicemanager'
```

- `avc: denied` 只是表象，要区分主体、对象、权限、类型、userdebug 规则与真实产品需要的策略。 优先修标签/类型/权限最小化，使用 `audit2allow` 生成的规则只能作为线索，必须人工审查并与 `neverallow` 对比。
- 不要新增宽泛 `allow domain self:capability *`、关闭 SELinux、把 data 目录设成 permissive，或把敏感策略从量产构建删除。

- VINTF 方面，HAL 需有正确的 manifest、接口版本、实例与 transport，system 侧需求与 vendor 的 manifest 经 `compatibility_matrix` 校验；`DEVICE_MANIFEST_FILE`、`DEVICE_MATRIX_FILE` 等产品配置与 build 变体要一致。

AIDL/HIDL 版本升级需保持兼容、更新 VTS/CTS 与 `checkvintf`。预编译 HAL 不可只在开发机放文件，还要进产品与 OTA。

- 发布门禁包括：编译阶段 neverallow 无新增违规，运行时 `getenforce` 为 Enforcing，启动无关键 avc denied，VINTF check 通过，相关 CTS/VTS 为绿。 记录策略变更文件、解释、审查人与测试。
- 不要为了让审计通过把 `userdebug` 规则带进 `user` 构建而不试验证。
### 第 36 课 `【进阶精通】` GMS/EDLA、CTS、VTS、GTS 与 STS 的出厂大考
**一句话：认证不是单一“跑一遍 CTS”。**

- 若产品计划使用 GMS，需要 Google 的许可、兼容性要求与相应测试；`EDLA` 等企业设备计划有特定资格和商业流程，必须以 Google 官方项目条款为准。

- Android 兼容性测试通常包含 `CTS`（Android 框架/API 与行为）、`VTS`（Vendor Test Suite，HAL/内核/treble 接口）、`GTS`（Google 专属服务与兼容要求，适用于 GMS 场景）以及 `STS`（Security Test Suite，安全补丁相关）。
- 测试套件版本、计划、豁免与报告规则会更新，执行时使用官方最新版本和正确 release 构建。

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

- 测试前恢复为接近出厂状态，固定 build、SELinux Enforcing、锁定 bootloader/AVB、正确 SN/MAC/区域配置；不要带 root、开发调试应用、未授权密钥或 `userdebug` 行为。 自动化报告需保存测试套件版本、模块、设备指纹、失败日志、复测与 waiver。
- 失败常来自多屏、相机、传感器、Codec、NFC、定位、权限、时钟和原厂应用更新，不应直接修改测试 APK。

整改流程：确认失败是否真实产品缺陷→定位修源码/配置/固件→重新签名构建→重跑失败模块和相关回归→保留报告。外部依赖在正式提交流程中按官方规则申请 waiver，不在本地随意删测试。认证完成不等于长期合规，安全补丁、GMS 更新与系统升级仍要持续回归。
### 第 37 课 `【进阶精通】` 产线 factory 实战：SN、MAC、FCT 与老化验收
**一句话：研发样机能启动不等于可量产。**

- 量产的 `factory` 流程要把固件版本、唯一 `SN`、`MAC`、Wi-Fi/蓝牙校准、传感器校准、密钥/证书、设备认证与测试结果绑定到设备；同一批板卡不能复制同一 MAC、SN 或私有密钥。 工厂工具应受权限控制、联网或离线签名、日志可追溯，并防止把测试固件误当正式 release 固件。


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

- `secure boot` 通过不可变信任根、公钥哈希、签名和启动链验证防止未授权固件运行。 `efuse` 是不可逆或一次性可编程熔丝，可能保存 secure boot 公钥摘要、设备身份、密钥派生/加密能力、生命周期状态或其他厂商配置。
- 不同 SoC 的熔丝字段、编程电压、烧写工具与风险完全不同；**没有官方流程、授权设备、明确操作人与备份/不可恢复确认，禁止写 efuse**。 本文不提供通用熔丝烧写命令，因为一个错误位可能永久变砖或泄露密钥能力。

```bash
# 仅读取公开状态或厂商提供的只读查询接口；不要运行来源不明的 efuse 写入脚本
adb shell getprop ro.boot.verifiedbootstate
adb shell getprop ro.boot.flash.locked
adb shell cat /proc/cmdline
```

- 属性是否存在取决于平台；只读日志也需脱敏。 安全启动要验证 Root of Trust、密钥轮换、调试口、量产与开发生命周期、恢复模式与签名策略是否与法律/认证要求一致。 使用测试密钥可以学习签名流程，但测试密钥不能用于真实安全启动或发布。 若安全芯片/服务器支持，应进行备份与恢复演练，但不要导出明文私钥。

- `keybox` 是厂商用于设备证明与 DRM 签发的一组受保护密钥材料，通常受严格协议和授权约束。 不得购买、传播或把泄露 keybox 注入设备；不得伪造设备证明或绕过 Widevine 吊销。 `Widevine` 的安全级别取决于硬件、TEE、设备认证与内容许可证，AOSP 能编译不等于设备具备正式 L1/L3 授权。
- `HDCP` 用于受保护音视频链路，合规实现需芯片、显示管线与许可证配套。

合规验收检查：设备生命周期状态、bootloader 锁定、AVB、调试能力与量产要求一致；工厂不会误刷调试密钥；DRM 证书链路合法；不保留可绕过设备证明的测试后门。若证书或被攻击，按官方撤销/轮换流程处理，不教用户绕过。教学可使用公开测试内容和合法测试应用，不抓取、解密或分发受保护内容。

- 团队要为不可逆操作建立书面变更审批：目标设备必须属于自有或授权批次，说明原因、熔丝字段/公开寄存器、预期状态、备份与不可恢复后果，由硬件、安全和项目负责人共同确认；执行时保留只读前后状态、工具版本、设备序列与操作员。 若只是验证驱动或启动，不需要碰熔丝就不要碰。
- 安全启动/密钥轮换、设备丢失吊销、DRM 证书失效要提前设计流程并演练沟通与补发，避免量产后才发现无法处理售后或退换机。
### 第 39 课 `【进阶精通】` 毕业综合实战：预装 App、RRO、正式签名与 Virtual A/B OTA
**一句话：毕业综合实战：预装 App、RRO、正式签名与 Virtual A/B OTA。**

- 毕业项目建议在自有 RK3588 板卡或 Cuttlefish 上完成，不接触生产设备。 目标是从干净源码构建一个可控产品：预装一个示例 App、用 RRO 覆盖品牌资源、切换到正式密钥流程生成签名 `release-keys` 包，并完成从旧版到新版的 Virtual A/B OTA。
- 若设备不支持 Virtual A/B，可在 Cuttlefish 上完成该部分并明确区分平台限制。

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

- 流程：冻结 manifest 与工具链→配置 App/RRO 与产品继承→全编→生成 target_files→用练习密钥重签→构建全量/差量 OTA→从旧版本升级→观察 update_engine 与首次启动→检查 slot、merge、AVB、SELinux、RRO 与 App→注入失败场景。
- 教学练习可以生成自己的开发密钥并保存在受控位置，但必须明确不是公司生产密钥；真实量产仍走组织安全流程。

评分不只看“能开机”。要提交 manifest、构建日志、签名/证书摘要、镜像哈希、OTA 日志、失败注入结果、回滚记录、风险清单和复盘。任何未实测项必须诚实标注，例如未在目标硬件验证热降频，不能写成通过。项目完成后应能交给另一位工程师从干净环境复现或审计。
### 第 40 课 `【求职考证】` AOSP / BSP 量产工程师面试 12 连问
#### 核心内容

**一句话：AOSP / BSP 量产工程师面试 12 连问。**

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

#### 核查与边界

面试追问通常会深入“证据在哪里”：提供一次日志—根因—最小修复—复测过程，例如 AVB rollback_index 拒绝降级、first-stage mount 找不到逻辑分区、SELinux neverallow 失败或 NPU 输出精度下降。能讲清工具、边界和未验证风险，比背命令更可信。
## 第二篇：Android / Linux 系统移植与 ROM 定制 / OTA（第 41–80 课）

### 第 41 课 `【零基础必修】` 什么是系统移植和 ROM 定制：与驱动、App、BSP 的职责边界
**一句话：什么是系统移植和 ROM 定制：与驱动、App、BSP 的职责边界。**

- 系统移植是把通用软件栈落到具体 SoC、内存、存储、显示、电源与产品约束上的工程活动。 BSP 厂商提供芯片参考实现和基础驱动，系统移植团队负责把参考板差异迁到自定义硬件，并把启动、分区、镜像、升级和安全闭环做成可交付固件。
- App 团队关心业务功能，驱动团队关心硬件控制接口，二者都不能替代产品板的整体 Bring-up。

| 角色 | 典型交付 | 不负责的边界 |
| :--- | :--- | :--- |
| 硬件/电源 | 原理图、上电时序、器件规格与测量点 | 不替代软件启动链和持久化方案设计 |
| BSP/驱动 | 芯片初始化、驱动、设备树与参考镜像 | 不保证产品级升级、安全与工厂流程 |
| 系统移植 | Bootloader、内核配置、分区、文件系统、HAL 集成 | 不凭空修复硬件设计缺陷 |
| Framework/应用 | 服务、权限模型、Launcher、业务 APK 与交互 | 不绕过内核、签名和平台兼容规则 |
| 发布/安全 | 密钥托管、签名、OTA、漏洞响应与合规证据 | 不接受私钥入库或关闭安全机制换取便利 |

- 一个最容易被误解的词是 ROM。 这里的 ROM 指设备上系统镜像与产品定制的组合，不是 Android 应用开发里的 Jetpack Room 数据库。 ROM 主要位于只读系统分区、动态分区或由构建系统生成的镜像集合中；应用数据库则属于用户数据，随 `factory reset` 或应用卸载按规则清除。
- 分清二者，才能理解为什么“改一个默认值”有时需要重编 `system`，而业务数据不能写死在 ROM。

- 移植工作应围绕输入、产物和证据组织：输入包括原理图、芯片手册、参考 BSP、目标 Android/Linux 版本、法规与认证要求；产物包括签名镜像、分区表、升级包、恢复工具和发布清单；证据包括启动日志、接口测试、VTS/CTS 或 Linux 功能测试、断电恢复和出厂验收记录。
- 每个改动都应说明影响的镜像与升级路径，而不是只提交一条本地编译命令。

- 新团队先建立“问题属于哪一层”的判断表。 串口没有早期输出，优先查供电、时钟、启动介质和 Bootloader；内核已起但屏幕黑，查显示驱动、设备树和背光；Android 到开机动画后卡住，查 `init`、`logcat`、权限和系统服务；只有 OTA 失败，则查分区、payload、签名、槽位与防回滚。
- 把层次分清，能避免用重刷或盲目改配置掩盖根因。

> **主流开发工具 / IDE**：推荐使用 **Android Studio + CLion / VS Code**（C/C++/Java/Kotlin/AIDL/SEPolicy 联合编辑），**勿用系统记事本编写代码**。
### 第 42 课 `【零基础必修】` 新板 Bring-up 标准 7 步点火路线

Bring-up 的目标是把未知硬件变成可复现平台，不是一次性“点亮截图”。每一步都要定义最小验收条件，并把原始日志、固件哈希、跳线和测量值记录在案。建议至少准备同型号好板、串口、限流电源、USB 烧录工具、可恢复引导介质和签核过的测试镜像。

| 步骤 | 关注点 | 最小验收 | 失败时先查 |
| :--- | :--- | :--- | :--- |
| 1 供电与时钟 | 电压、电流上限、复位、晶振、启动模式脚 | 电流受控、串口可测、可进入恢复模式 | 硬件短接、电源时序、启动介质选择 |
| 2 引导初段 | ROM/BootROM、SPL/`TF-A`、外置存储 | 有可读早期启动日志 | 镜像偏移、介质、针脚、签名要求 |
| 3 内存与存储 | DDR 训练、eMMC/UFS/NAND | 内存容量与稳定性测试通过 | 时序、供电、走线、驱动参数 |
| 4 内核与设备树 | 控制台、时钟、中断、存储、电源管理 | 内核启动到用户空间 | `dmesg`、串口日志、DTS/ACPI 对应关系 |
| 5 根文件系统 | `initramfs`、块设备、挂载和初启服务 | shell 或目标服务可用 | 挂载表、驱动、文件系统工具与分区 UUID |
| 6 外设 | 显示、触摸、网络、音频、传感器 | 每个接口有可重复测试 | 供电、总线、GPIO（芯片通用输入输出引脚）、固件和时钟 |
| 7 Android/产品 | `init`、HAL、服务、Composer、OTA 槽位 | 可稳定进桌面并完成升级回滚 | `logcat`、`dmesg`、VTS/兼容性矩阵和符号 |

```text
power_on -> boot_rom -> spl/tfa -> bootloader -> kernel -> initramfs/rootfs
          -> systemd/init -> HAL/framework -> UI/app
每次跳转只改变一个变量，并保存：板号、镜像哈希、串口日志、复现步骤。
```

回退策略必须早于烧写。可恢复的串口下载模式、外部编程器、备用启动介质和出厂镜像至少有一条可用链路；如果某一步会写 Bootloader、分区表或 efuse，先确认目标板身份、电源稳定和恢复工具。量产板可能关闭调试口或熔断安全配置，开发板的恢复方法不一定还能使用。

验收记录不要只写“已点亮”。至少包含待测版本、硬件批次、核心电压与温度、启动耗时、接口测试、异常日志和未解决风险。若使用自动脚本，应输出每步返回码并保留原始日志；脚本超时不能算通过。后续每次硬件改版都重跑受影响的最小集合，而不是依赖“同芯片应该一样”的经验。

### 第 43 课 `【零基础必修】` 交叉编译地基：cross-compile、toolchain、sysroot 与内核配置
**一句话：cross-compile、toolchain、sysroot 与内核配置。**

- 交叉编译是在 x86_64 主机上生成目标 ARM、AArch64、RISC-V 等架构代码的过程。 `toolchain` 包含编译器、汇编器、链接器、C 库头文件与运行库；`sysroot` 是目标系统头文件、库和符号链接的根视图。
- 主机编译器能找到 `/usr/include`，并不意味着目标程序能链接正确的目标库，混用主机库是新手最常见的隐蔽故障。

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

- 命令里的工具链前缀和 sysroot 路径只是示例，必须换成当前 SDK 实际目录。 先确认 `file vmlinux`、`readelf -h` 和 `ldd`（对目标二进制不适合直接运行）等证据，再查动态库依赖。 不要通过复制主机 `/lib` 让程序“暂时能跑”，那会把 ABI、glibc 版本和安全更新问题带入固件。

- 配置管理要有“最小差异”意识。 将产品差异放入 config fragment 或独立 defconfig，并记录开启理由；每次编译保存 `.config` 哈希、工具链版本、SDK 提交与源码版本。
- 内核配置影响驱动、电源、文件系统、SELinux 和 OTA，不能把“编得更全”当成稳定，也不应为了缩小镜像随意删除安全相关模块。
### 第 44 课 `【零基础必修】` Bootloader 移植核心：TF-A、U-Boot、SPL、FIT 与 Image.lz4
**一句话：TF-A、U-Boot、SPL、FIT 与 Image.lz4。**

- 现代 Arm 平台通常由片上 ROM 启动下一阶段固件，再加载安全监控、引导程序和内核。 具体顺序取决于 SoC：常见组合是 BootROM → ROM/SPL → `TF-A` → U-Boot → 内核，也可能由 U-Boot SPL 或厂商 `boot0` 承担早期初始化。
- 名称相同不代表各芯片实现一致，必须以参考 BSP 的启动流程图、内存地址和签名要求为准。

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
### 第 45 课 `【零基础必修】` 最小根文件系统：initramfs、BusyBox、systemd、udev 与 mdev
**一句话：内核启动后需要第一个用户空间程序完成挂载、设备发现和服务启动。**

- 极简系统可使用 `initramfs` 中打包的 BusyBox 与 `/init` 脚本，适合早期诊断、挂载根分区或更新恢复；完整系统常使用 systemd 协调服务与设备。

- initramfs 可能是临时桥梁，也可能是最终根，必须在设计时区分，否则会出现“initramfs 里有工具、真实根文件系统里却没有”的排障错觉。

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

- `systemd` 服务要使用专用低权限用户、最小文件系统权限，不做无条件的 root 重启循环。 `mdev` 或 `udev` 规则要为设备命名、权限和固件加载负责，但不要让普通用户因此获得任意物理设备访问。 `initramfs` 中的脚本与二进制应和内核模块版本匹配，构建后做可启动镜像但不要求必须进入 shell。

验收时检查四类问题：启动是否由真实 init 接管；服务失败会不会被错误的重启策略掩盖；设备节点在冷启与热插拔后名称是否一致；日志能否落盘或被受控转发。不要在只读根上偷偷写入运行状态，应使用 `tmpfs`、独立 data 分区或明确的可写服务目录。
### 第 46 课 `【零基础必修】` 嵌入式文件系统全景：ext4、erofs、f2fs、squashfs、ubifs 与 overlayfs
**一句话：嵌入式文件系统全景。**

- 文件系统应围着介质、写入方式、容量、启动速度与恢复模式选型。
- Android `system`/`vendor` 多数是只读、压缩、可验证的镜像；`userdata` 需要可写、掉电一致和加密；SPI（四线高速芯片通信总线） NOR/NAND 可能使用 `ubifs`；资源受限固件常用 `squashfs` 加 `overlayfs` 提供只读底座与受控覆盖层。 没有一种文件系统适合所有场景。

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

- 以上设备与几何参数仅为示例，不能未经确认就对真实块设备执行格式化。 `erofs`/`squashfs` 的压缩格式也要由内核配置和启动链支持；`ubifs` 的擦除块、最小 I/O 与页大小必须和 NAND 数据手册一致。 `overlayfs` 的可写层要明确容量、权限与升级迁移方式，不能把所有运行日志无限写进启动分区。

验收重点是断电、满盘、只读损坏和升级后首次启动。对写入型分区做文件系统检查策略与恢复流程；对只读镜像校验哈希、挂载失败回退和容量变化；对 overlay 验证删除文件、白化标记与重启持久化。文件系统选型不是“跑分最高”，而是从介质寿命、启动时延、更新方式、可验证性和维护工具共同决定。
### 第 47 课 `【核心必学】` Buildroot 实战：从零构建小型可启动嵌入式 Linux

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

### 第 48 课 `【核心必学】` Yocto / OpenEmbedded：BitBake、Recipe 与 meta-layer 工业级构建
**一句话：BitBake、Recipe 与 meta-layer 工业级构建。**

- Yocto 与 `OpenEmbedded` 提供层化 recipe、任务依赖、交叉工具链和可追踪构建。
- `BitBake` 根据 recipe 执行 fetch、unpack、configure、compile、install 等任务；`meta-layer` 用来隔离芯片厂商、板级差异与产品配置，避免直接修改上游层造成无法升级。 代价是概念和学习成本更高，适合多产品线、复杂依赖和长周期维护。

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

- 构建后要检查 license manifest、package manifest、rootfs 权限与 systemd 状态。 SDK 应与目标 rootfs 的 ABI、glibc 和工具链一致；交叉编译应用时不要使用宿主 pkg-config 路径。
- Yocto 升级通常需要 `bitbake -S` 保存源树快照并评估层兼容。 将产品配置与硬件层分开，才能在同一 SoC 基础上维护不同型号。
### 第 49 课 `【核心必学】` 分区表与动态分区算账：super.img、vendor、userdata 与 init_boot
**一句话：super.img、vendor、userdata 与 init_boot。**

- 分区容量不是随手在 `parted` 里拉大，而是由 Bootloader、Android 动态分区、A/B 槽位、文件系统元数据与未来升级余量共同决定。
- `super.img` 是动态分区元数据与逻辑分区的容器，`system`、`vendor`、`product` 等可在构建时分配到其中；`init_boot` 与 `vendor_boot` 是较新 Android 启动链中的独立角色，具体存在与否取决于目标版本和设备架构。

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

- `lpmake` 参数字节数只是示例，必须用本机 `lpmake --help` 与目标分区表重新计算。 先用只读方式解析现有镜像，记录 metadata slots、group 上限、每槽大小与压缩后镜像；不要把未压缩构建大小简单相加，也不要假设 metadata 为零开销。
- A/B 槽位会增加系统占用的存储总量，`Virtual A/B` 则在首次更新时使用 `COW` 临时空间。

- 容量验收至少做三种最坏情况：出厂镜像最大包、增量/整包 OTA 同时存在、userdata 接近满盘。 若只剩很小余量，OTA 下载和解包可能失败；若随便扩大 `super` 又没有留出 userdata，用户首次使用就会空间不足。
- 分区变更需要更新 GPT/设备树、构建配置、烧录工装与升级策略，属于跨团队契约，不应只在开发板手工操作。
### 第 50 课 `【核心必学】` 新建 Android 产品目录：device、BoardConfig.mk、device.mk 与 soong_namespace
**一句话：新建 Android 产品目录。**

- Android 产品移植应创建独立 `device/<vendor>/<board>/` 目录，用继承和变量覆盖参考产品，而不是修改公共 AOSP 或芯片公板文件。
- 常见入口包括 `AndroidProducts.mk`、`<product>.mk`、`BoardConfig.mk`、`device.mk`、`vendorsetup.sh`（如适用）和被产品包含的 app/overlay/service。 不同 Android 版本 Soong/Kati 迁移会改变最佳写法，必须对照本分支现有产品。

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

- 新建产品后先跑“最小可识别构建”：`lunch` 是否列出目标、`m` 是否找到 product、模块是否被错误导入，再逐步启用外设与安全配置。 每次产品差异只改自有目录或明确维护的 overlay；对公共代码修复应走可升级补丁栈。
- 最后保存 `out/target/product/<board>/` 的配置摘要、分区镜像、符号和验证记录，作为后续 OTA 与复现的基线。
### 第 51 课 `【核心必学】` 外设板级移植（上）：显示、触摸与按键
**一句话：外设板级移植（上）：显示、触摸与按键。**

- 显示链通常跨越内核 DRM/面板驱动、设备树、Bootloader 启动 Logo、SurfaceFlinger/Composer 与 Android 的显示密度/旋转配置。 LCD、MIPI-DSI、eDP 或并行 DPI 的时序、lane、电压、背光、复位与引脚必须来自硬件规格和原理图。
- 能亮屏不等于显示稳定，还要验证冷启、休眠唤醒、热插拔与异常恢复。

| 对象 | 设备树/驱动重点 | Android/用户态重点 |
| :--- | :--- | :--- |
| LCD/MIPI-DSI | 时钟、lane、init sequence、供电与复位 | 分辨率、刷新率、HWC/Composer |
| eDP/DPI | link、色深、时序与连接器 | 缩放、旋转和密度配置 |
| 背光 | PWM/电流控制与默认亮度 | 低亮不闪、权限与省电策略 |
| 触摸 | I2C/SPI 地址、复位、中断、固件加载 | 坐标方向、触控手势与熄屏行为 |
| 按键/旋转 | GPIO 极性、中断、ADC（模拟电压转数字读数） 阈值 | KeyLayout、旋转矩阵、组合键 |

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

- 测试矩阵覆盖多亮度、冷启动、熄屏唤醒、频繁开关和低温/高温。 若修改 Bootloader 开机 Logo，要与显示驱动早期时序匹配；若启用低功耗模式，要验证 panel suspend/resume 没有花屏或背光残留。
- 把最终的分辨率、密度、旋转、触摸固件版本与显示测试记录纳入产品配置，不要只保存在工程师个人脚本里。
### 第 52 课 `【核心必学】` 外设板级移植（下）：Wi-Fi/蓝牙、音频与传感器
**一句话：外设板级移植（下）：Wi-Fi/蓝牙、音频与传感器。**

- 无线与音频往往同时依赖芯片、固件、总线、时钟、电源序列和 HAL。 Wi-Fi/蓝牙可能走 SDIO、USB、UART（双线异步串口通信） 或组合模块；Linux 需要驱动、固件与 `udev`/服务，Android 还需要 HAL、权限、功能配置与接口兼容。
- 仅看到 `ifconfig` 有网卡，不代表蓝牙、低功耗与生产 MAC 写入都完成。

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

- 量产前还应做法规与数据流检查：不同国家/地区对 Wi-Fi 信道、发射功率、蓝牙与录音提示有不同要求，驱动测试报告只能证明硬件链路，不等于产品已获得销售许可。 传感器和音频会影响隐私权限说明，系统应只向获授权的应用暴露必要数据。 无线 MAC、序列号与校准数据由工厂受控写入，测试用固定地址不得复制到整批设备。
- 对同一硬件批次至少抽测高速总线压力、休眠唤醒数百次、并发 Wi-Fi 下载与录音、蓝牙重连以及固件恢复；把失败设备、固件版本和板号关联，才能判断问题来自驱动、供电还是天线设计。
### 第 53 课 `【核心必学】` init.rc、ueventd.rc、fstab 与“假死 / 进不去桌面”排障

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

### 第 54 课 `【核心必学】` 互动实验室：分区容量与文件系统/OTA 选型
#### 核心内容

**一句话：固件架构决策需要算账而非凭感觉。**

固件架构决策需要算账而非凭感觉。`super.img`、A/B 槽、Virtual A/B 的 COW 临时空间和 userdata 共享同一块闪存；只读底座也要考虑压缩、metadata、对齐与未来更新。选错文件系统或 OTA 模式，可能在下一次整包升级时才爆发空间与回滚问题。

<!-- WIDGET:rom_ota_lab -->

- 第一个标签页用于存储估算：选择 16/32/64/128 GB 闪存，输入只读系统镜像总大小，并选择非 A/B、传统 A/B 或 Virtual A/B。 它会把镜像副本、更新临时空间、文件系统与安全余量分开展示，并估算剩余 userdata。
- 容量是教学估算，真实项目必须再加入 vendor_boot、稀疏/压缩差异、工厂测试分区与厂商预留。

- 第二个标签页按场景给出文件系统与 OTA 组合建议：只读极速启动可考虑 `erofs` 或 `squashfs`；可写闪存关注 `f2fs` 与掉电测试；工业 Yocto 设备常比较 `RAUC`、`SWUpdate`、`Mender` 的 A/B、签名和回滚能力；商业 Android 商显评估 Virtual A/B、Mainline 更新余量；断电回滚要求必须和 Bootloader、状态记录、电源硬件一起验证。

> 安全红线：估算器不替代实测。OTA 包必须由发布密钥签名、通过 `HTTPS` 下载并校验 `SHA256`，防回滚策略与密钥一旦配置不当可能影响整批设备；不输入真实私钥，不提供绕过 `FRP`、熔断保护或容量限制的操作步骤。

演练结束后输出一页决策：目标介质、镜像集合、分区总账、OTA 临时空间、最坏情况剩余 userdata、文件系统组合、回滚路径和最需要实测的两个风险。答案是工程约束，不是“系统能编译”就通过。

- 工具结果要回到硬件验证：先用板卡真实 eMMC/UFS 容量和厂商保留空间校准，再依据实际压缩率修正镜像估算。 若 `Virtual A/B` 快照空间在 90% userdata 使用时才失败，就应把下载缓存、解包文件和系统保留分区一起纳入预算，不应靠清用户数据掩盖。
#### 核查与边界

- 文件系统选项也不只看名称，要核对内核版本是否支持所选压缩算法、只读挂载是否可行、可写层是否落在加密分区以及恢复出厂后哪些数据应被清除。 把最终选择、拒绝的方案和验证边界写进设计记录，后续升级时才能解释为什么不能随意替换。
### 第 55 课 `【核心必学】` Project Treble 与 GSI：VNDK、VINTF 与 compatibility_matrix
**一句话：VNDK、VINTF 与 compatibility_matrix。**

- `Project Treble` 将 Android Framework/System 与 SoC/Vendor 实现通过稳定接口解耦，使系统升级不必每次都重做全部 vendor 代码。 `GSI`（Generic System Image）是用于验证兼容性的通用系统镜像，不是“任何设备刷上就能量产”的万能包。
- 它的价值是暴露 vendor 接口、VNDK、SELinux 和启动行为问题。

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

- 调试时先收集 `dumpsys`/`vintf`、`logcat` 中接口缺失和 VNDK 相关错误，区分“实现缺失”“版本范围不匹配”“清单未包含”与“SELinux 拒绝”。
- 不要为了让检查通过把整个 compatibility matrix 改成 `optional` 或删除 HAL 声明；应实现接口或选择目标 Android 支持的兼容级别。 GSI 测试要记录系统镜像版本、vendor 镜像哈希、设备型号和失败接口，形成可重放矩阵。

- 升级设计还要考虑 `init_boot`、`boot`、`vendor_boot` 与 system 的边界：更新 System 时不能悄悄依赖 new vendor 才有的 API；供应商分区必须满足已发布兼容矩阵。
- 把边界规则加入 CI，升级大版本前先用 VTS/GSI 做早期信号，而不是等量产 OTA 才发现 HAL 结构不匹配。
### 第 56 课 `【核心必学】` APEX 与 Mainline：module_sdk 和可更新系统组件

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

- 验证至少覆盖：目标版本支持所需 `module_sdk`；升级/降级被正确拒绝或回退；升级后开机、ART、权限、SELinux 与依赖服务正常；离线设备与锁屏状态下更新策略符合产品预期；企业 `Device Owner` 对更新渠道的控制有文档。
- 自有模块若加入 Mainline，必须承诺兼容窗口和 CVE 响应，不能把“可独立更新”当成无需回归。

- 构建归档时应记录 APEX 的名称、版本、签名证书指纹、目标系统 SDK 与依赖关系；OTA 演练要覆盖模块更新成功后旧版本是否仍被引用、失败时如何回退、系统与 vendor 组合是否仍满足兼容矩阵。 带企业管理的设备要明确员工能否手动暂停更新、哪些安全更新不可延后、离线设备如何缓存与验证。
- 不要从互联网下载来路不明的 APK/APEX 放入系统镜像，也不要把开发者证书或调试签名当成正式发布身份。 模块化不是减少测试，而是把原来一次整机验证拆成模块、平台与组合矩阵，必须用证据证明边界。
### 第 57 课 `【核心必学】` 驱动合规 SELinux：avc: denied 最小放行、file_contexts 与 property_contexts
**一句话：驱动合规 SELinux。**

- SELinux 是强制访问控制，不是普通文件权限的重复。 真正的驱动合规需要把设备节点、库、服务、属性和域转换关系设计清楚，再以最小 `allow`、类型强制和 neverallow 约束实现。 把策略设为 Permissive 或写一条宽泛允许规则，可能让设备“能开机”，但会把攻击面和数据访问边界一起放开。

```text
# 日志示例
avc: denied { read write } for comm="example_hal" name="example_dev"
scontext=u:r:example_hal:s0 tcontext=u:r:device:s0 tclass=chr_file

# 原则：先修正类型/上下文或服务域；确需能力时只加最小权限并附理由
# allow example_hal device:chr_file { read write };
```

- `file_contexts` 给设备节点或文件分配 SELinux 类型，`property_contexts` 给属性前缀分配类型，服务域通过 `init` 与服务声明进入。 `avc: denied` 只是线索：先确认路径、上下文、调用者域和是否由错误命名空间导致；不要直接从日志复制整行生成宽泛规则。
- `audit2allow` 可作为辅助，但输出必须人工审查并与 `neverallow` 校验。

| 问题 | 正确方向 | 禁止捷径 |
| :--- | :--- | :--- |
| 节点上下文错误 | 修 file_contexts/ueventd 后重新打标 | `chmod 777` 掩盖权限 |
| 属性访问被拒 | 定义正确 property type 并限制读写 | 允许所有域读写所有属性 |
| 服务无法启动 | 声明域、入口和最小依赖 | 让 init 永久执行未受控脚本 |
| 设备节点名不稳定 | 在驱动/udev/ueventd 层固定命名 | 策略里使用宽泛通配 |

- 每次策略修改都跑编译、`sepolicy` 检查、VTS/CTS 相关项与开机回归；在 Android 上观察 `logcat`、`dmesg` 与 `audit`。 不要引用来源不明的策略库，不要给外部调试应用域权限。 上线前把关键域、设备和属性映射写成可维护表，SELinux 报错才会从“玄学”变成可定位的接口问题。
### 第 58 课 `【核心必学】` ROM 定制三件套：预置 APK、priv-app 权限与 RRO/Launcher3
**一句话：预置应用不是把 APK 拷进 /system 就结束。**

- 普通应用、特权应用和可卸载更新有不同路径与权限规则；Android 还会检查 `privapp-permissions`、签名与分区依赖。

- `RRO` 通过运行时资源覆盖修改主题、字符串、配置或行为，`Launcher3` 可作为默认桌面或其配置/覆盖目标，但产品不能无审查地把第三方 APK 和任意 overlay 塞入系统镜像。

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
### 第 59 课 `【核心必学】` 开机 Logo、bootanimation.zip、默认语言时区与 Kiosk / MDM / Device Owner
**一句话：开机 Logo、bootanimation.zip、默认语言时区与。**

- 品牌定制分为 Bootloader 早期 Logo、内核/早期显示、Android 开机动画和系统 UI 默认配置。 每一层加载时机、图片格式和权限不同；画面能显示不代表切换无闪烁。
- `bootanimation.zip` 由 `desc.txt` 与图片序列组成，常用无压缩存储避免早期解码压力，具体帧率、分区和格式仍要按设备版本验证。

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

- `Kiosk`、`MDM` 与 `Device Owner` 是行业设备管理能力。 `Device Owner` 由设备所有者管理策略，例如锁定应用、配置 Wi-Fi、禁用未授权账号或限制安装；配置必须在设备拥有者同意与合法资产前提下，通过官方管理方式设置。 不能用它伪装成绕过用户权益、隐藏内置包或规避商店规则的机制。

验收包括：开机各阶段视觉衔接、旋转/分辨率、动画文件损坏时的回退、默认语言时区、管理策略撤销与企业数据清除。为量产保留一个可恢复的管理员配置通道，但绝不能内置通用后门账号或明文口令；企业部署需要文档、离职设备和恢复出厂流程。

- 品牌与行业配置还应与运行状态对应：开发/工厂模式可以用受控资源覆盖，量产后关闭测试提示与调试面板；关机充电动画、低电量动画、多屏显示和首次设置流程都要逐一验证。 默认语言与 RRO 修改不能破坏无障碍语义、文字截断或 RTL 布局。
- `Device Owner` 设备在资产转移、员工离职、保修返修和恢复出厂时需要有明确的数据清除与重新注册步骤；管理平台应记录策略下发时间、版本和结果，避免设备离线后永远残留旧限制。 不要把 kiosk 当成防拆机或绕过用户权利的机制，物理安全、系统安全和合规流程各有边界。
### 第 60 课 `【核心必学】` ROM 极限裁剪瘦身：trim、strip、dexopt 与无用包取舍

裁剪的目标是减少攻击面、启动时间、存储与更新体积，而不是把镜像压到数字最小。应先测量每个模块的依赖、启动必要性、隐私合规和使用频率，再用构建配置排除不需要的包。直接删除已编入镜像的文件或删掉被服务依赖的 APK，往往会在首次开机或 OTA 验证时才暴露。

```bash
# 仅在副本上审计符号与体积，不直接修改已发布产物
find out/target/product/board/system -type f -name '*.so' -printf '%s %p\n' | sort -nr | head
file out/target/product/board/system/bin/example
readelf -d out/target/product/board/system/lib64/libexample.so
# 构建工具链中可使用 target strip 配置，具体工具名按 ABI 选择
aarch64-linux-gnu-strip --strip-unneeded build/lib/libexample.so
```

- `strip` 可移除调试符号和不必要的符号表，但会降低现场定位能力，应把符号、mapping 和调试包单独归档并限制访问。 `dexopt`/`dexpreopt` 要平衡首次启动与镜像占用，不能把未经验证的预编译结果带入不匹配的硬件或系统版本。 `art_apex` 与系统 ART 相关，裁剪时应观察运行时和模块依赖。

- 移除 GMS、电话、NFC、相机或资源包前，必须确认产品类型、地区合规、用户预期、系统服务和 CTS/GTS 需求；不是所有“用不到”的包都可以删。 ROM 的许可证、字体、图标和第三方 SDK 也要随着裁剪更新，不能遗留文件或违反复用条款。 每次裁剪输出体积差、启动差、权限/SDK 变化和回归结果，以数据支撑取舍。

- 裁剪报告要区分镜像文件大小、压缩后大小和运行时内存占用，避免删掉一个预编译缓存后首次启动重新生成，反而拖慢体验。 对每个移除项记录产品决策、依赖图和回退方法；若出现隐藏调用，应通过日志和静态依赖定位，而不是把相关配置一并关掉。 安全补丁升级可能重新引入被裁剪模块或改变依赖，每次大版本合并后都应重跑裁剪差异。
- 若合规或区域要求必须保留某组件，应接受相应体积，而不是用空壳 APK 或假标记让检测“以为存在”。
### 第 61 课 `【核心必学】` 冷启动与低内存优化：boot time、initcall_debug、dexopt、zram、lmkd 与 PSI

- 启动优化先建立可重复测量：同一硬件、同一温度与电源状态，记录 Bootloader、内核、init、系统服务、Launcher 到可交互的时间。 `boot time` 不是单个数字；要说明起点和终点，例如从复位释放到 `sys.boot_completed`，还是到首帧可交互。 没有一致口径，优化数字没有意义。

```bash
# 测试 build 可用，不要在生产 user 设备上长期保留调试参数
adb shell dmesg | grep -i 'initcall' | sort -k7 -n
adb shell getprop sys.boot_completed
adb shell dumpsys meminfo
adb shell cat /proc/pressure/memory
adb shell getprop | grep -E 'zram|swapsize|lmk'
```


- `initcall_debug` 会打印内核初始化耗时，但会改变时序并增加日志，应只用于调试构建。 `dexopt` 与 `dexpreopt` 影响首次开机和后续更新，不要用跳过安全校验的方式缩短启动。
- `zram` 为压缩交换，设置过小无帮助、过大浪费内存和 CPU；`lmkd` 与 `PSI` 反映内存压力与进程回收，必须结合真实用户负载而不是只看平均内存。

优化按影响排序：先减少无效启动服务、阻塞等待和重复 dexopt，再调内存策略，最后才考虑 kernel/config 激进选项。每次改动保存启动轨迹、CPU/内存曲线和回归结果，验证休眠唤醒和 OTA 后冷启动不退化。不要通过隐藏崩溃、无限重启服务或删除安全校验“变快”。

- 优化报告应同时记录 `boot time` 的分段基线、测试温度、是否清空 dex 缓存、是否连接电源/网络和用户数据规模。 建议用 `bootchart` 或 Perfetto 看启动阶段，用内存曲线和 `PSI` 看持续压力，用 `lmkd` 日志观察误杀与抖动。
- 调整 `zram` 或后台服务后要验证相机、多媒体、OTA 与低内存场景，而不是只测桌面空闲。

若优化需要关闭安全验证、跳过 dexopt 或把关键进程放入不受控白名单，应判定为不合格方案；真正可持续的收益通常来自减少阻塞启动工作、消除重复初始化、合理预编译与按需加载。

### 第 62 课 `【核心必学】` 恢复出厂、分区保护与防砖：BCB、misc、persist、factory reset、wipe 与 FRP
**一句话：恢复出厂、分区保护与防砖。**

- `BCB`（Bootloader Control Block）是 Bootloader 与 recovery/update 系统之间的命令传递区域之一，传统 Android 常通过 `misc` 分区保存 bootloader message；不同芯片和启动方案可能使用不同实现。
- `persist` 通常保存设备校准、传感器、无线或工厂数据，不能把它当普通缓存随意擦除。

`factory reset`/`wipe` 会清除用户数据与配置，必须只在设备所有者授权和明确测试场景执行。

| 对象 | 作用 | 误操作风险 |
| :--- | :--- | :--- |
| `BCB`/`misc` | 引导到 recovery、OTA、wipe 等控制消息 | 错误状态可能循环启动或误触恢复流程 |
| `persist` | 校准、传感器/无线等持久数据 | 误清后可能失去工厂校准 |
| `userdata` | 用户数据、应用数据库 | 清空不可恢复；必须确认备份与同意 |
| OTA metadata | payload、slot、签名、回滚状态 | 版本/签名不匹配可能无法启动 |
| `FRP` | 设备丢失/重置后的防未经授权使用机制 | 仅支持合法所有权与官方恢复流程 |

- `FRP`（Factory Reset Protection）不应被当作可以绕过的障碍。 工程人员在自有测试设备上遇到出厂重置后的所有权校验，应使用合法账号、官方解锁/恢复流程或由设备所有者授权的管理平台处理；教程不提供隐藏绕过、改分区或刷第三方工具规避保护的步骤。
- 若企业设备需要统一管理，应在采购与部署阶段设计合法 MDM、资产回收和工厂重置流程。

防砖不只靠 recovery：保留可恢复 Bootloader、校验分区表、保护 `persist`、避免误用 efuse、在 OTA 中验证签名与防回滚、让 recovery 有独立可验证的恢复镜像。出厂前演练断电、错误包、槽位切换失败与恢复出厂，确认每个状态都有可解释的故障提示和授权恢复路径。

- BCB、misc 与 recovery 命令的状态机必须按具体 Bootloader 实现验证，不能把其他芯片的字节布局或命令码直接照搬。 测试恢复出厂时使用专用测试机并明确确认授权，不连接生产账号或重要数据；清空 userdata 前检查备份、加密密钥和恢复包，清空后确认无法通过残留缓存恢复数据。
- `persist` 与校准分区应有受控备份、校验和维修签字流程，不能为了“干净刷机”一并擦除。

若设备触发 FRP，应让合法所有者通过官方账号或授权管理平台处理，记录资产编号与操作，不采用隐藏调试入口绕过所有权验证。
### 第 63 课 `【进阶精通】` Android 整包 OTA vs 差分增量 OTA：块级、文件级与 target_files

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

- OTA 发布矩阵应至少覆盖同版本整包、最近两个可升级基线到当前版本、跳过版本、损坏缓存和下载中断。 差分包生成后先在隔离测试网验证目标镜像哈希，再在授权设备执行升级与回滚；若客户端发现基线不匹配、空间不足或签名错误，应明确停止或切换整包，而不是忽略错误继续写分区。
- 服务端保留不可变版本、签名清单和撤销状态，日志只记录构建号、设备型号和错误码，不采集与排障无关的用户数据。 只有把“能生成差分包”和“能在所有允许基线安全升级/回退”都验证，OTA 矩阵才算完整。
### 第 64 课 `【进阶精通】` 现代 A/B 与 Virtual A/B：payload.bin、COW 与 brillo_update_payload

传统 A/B 有两个完整槽位，系统在非活动槽写入新镜像，成功后切换；它简单可靠，但占用接近两套只读系统空间。`Virtual A/B` 通过 `payload.bin` 和动态分区/快照机制在更新期间使用 `COW`（copy-on-write）保存被修改块，从而减少常驻双份空间占用，同时保持首次启动可回滚。

| 组成 | 传统 A/B | Virtual A/B |
| :--- | :--- | :--- |
| 持久系统空间 | 两套 slot 镜像 | 一套基础镜像 + 动态分区 |
| 更新临时空间 | 另一 slot | `COW` 快照与合并过程 |
| 更新载荷 | 镜像/OTA | `payload.bin`、metadata/properties |
| 失败恢复 | 切回旧 slot | 保留快照/旧状态并按状态机回退 |
| 空间风险 | 系统总空间固定增大 | 首次合并前 COW、userdata、下载包同时占空间 |

- `payload.bin` 是 update_engine 使用的更新载荷，`payload_properties.txt` 描述元数据、大小与哈希等信息；具体字段由生成工具和版本决定。
- `brillo_update_payload` 是 AOSP 工具链中的脚本/工具入口，可用于 payload 的属性、哈希或签名相关流程，但不同分支参数可能变化，执行前应查看当前分支帮助，不能照抄旧博客。

```bash
PAYLOAD_TOOL="$ANDROID_BUILD_TOP/system/update_engine/scripts/brillo_update_payload"
"$PAYLOAD_TOOL" --help
"$PAYLOAD_TOOL" properties --help
sha256sum payload.bin payload_properties.txt
```

- 更新包必须由发布密钥签名，服务端通过 `HTTPS` 提供，客户端校验签名、设备产品、当前版本和防回滚索引。 测试覆盖：低电量、断网、下载中断、COW 空间不足、重启后继续、首次启动失败、槽位切换与回滚。
- `Virtual A/B` 不是“没有临时空间”，容量计算必须把下载、解包、快照与 userdata 峰值一起考虑；正式启用前核对目标 Android 版本和设备分区支持。
### 第 65 课 `【进阶精通】` update_engine 状态机、错误码与 fastbootd / sideload 救援
**一句话：update_engine 负责下载、校验、写槽、标记可启动、合并和回滚。**

- 它通常由系统服务驱动，与 Bootloader、misc/BCB、AVB、分区表协同；状态文件中的 `current_slot`、成功标记、错误码或 payload 进度是排障证据。

- 不同 Android 版本的 service 名、状态路径和 D-Bus/日志字段不同，要用目标系统实际命令确认。

| 阶段 | 正常动作 | 失败时要查 |
| :--- | :--- | :--- |
| 下载/校验 | HTTPS、大小、哈希与签名 | 网络代理、证书、CDN 内容、签名版本 |
| 写入备槽/快照 | 分区空间、COW、写保护 | 磁盘满、分区表不匹配、坏块 |
| 标记启动 | Bootloader 成功槽与标志 | BCB/misc、AVB、slot 元数据 |
| 首次启动验证 | 关键服务与系统健康 | bootloop、init/SELinux、payload 兼容 |
| 合并/清理 | COW 合并与旧数据释放 | 电池、温度、掉电重启、空间回收 |

- `fastbootd` 是用户空间的 fastboot 实现，常用于动态分区和逻辑分区操作；`sideload` 是通过 recovery/ADB 安装经签名 OTA 的路径。 它们都是恢复工具，不是绕过设备认证或安装来源不明包的手段。 执行前确认设备处于授权恢复模式、包与设备型号匹配、固件签名可信、电量与数据备份充足。

```text
# 仅作恢复流程示意，不在未知设备或未经授权的量产机执行
adb devices
adb reboot fastboot
fastboot devices
# 进入 fastbootd 后按官方文档核对逻辑分区与 slot；命令参数以设备/版本为准
```

救援时要先保留错误分支：是签名拒绝、版本不满足、空间不足、分区不存在，还是启动后系统服务失败。不要用“清空所有分区”作为首选。量产设备可能关闭调试口，恢复工具必须与工厂授权和售后流程一致；记录每次救援的镜像哈希与设备序列号，才能分析是包问题还是板级问题。

- 救援与 OTA 状态必须保留原始错误证据：下载源、HTTPS/证书、签名、目标槽、分区与剩余空间、错误码、尝试次数及启动后日志。 若设备反复在成功标记前重启，先确认 Bootloader 是否按策略自动回退，再检查 userdata 是否与旧系统兼容；不要通过清空所有分区跳过根因。
- `sideload` 只接受设备信任的签名包，`fastbootd` 写入逻辑分区前需核对产品型号与槽位。

任何解锁、关闭验证或清数据操作都必须由设备所有者授权并走官方流程；远程运维平台还应设置批次暂停、失败上限和人工复核，避免把单机恢复脚本扩散成整批风险。
### 第 66 课 `【进阶精通】` 嵌入式 Linux 工业级 OTA 四大方案：SWUpdate、RAUC、Mender 与 OSTree
**一句话：SWUpdate、RAUC、Mender 与 OSTree。**

- Linux 设备没有统一 Android update_engine，需要根据离线现场、网络条件、A/B 槽、包格式、原子性、签名和运维平台选择。
- `SWUpdate`、`RAUC`、`Mender` 与 `OSTree` 都能实现可靠更新，但抽象层次和集成假设不同；选择时必须验证 Bootloader 与恢复槽位是否具备所需能力，而不是只看宣传表。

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

- 真实 device 节点与 backend 必须匹配设备，不能直接使用示例。
- SWUpdate 的 `.swu` 包、RAUC `.raucb`、Mender artifact 或 OSTree commit 都应有签名和 SHA-256/内容校验；下载由 HTTPS，密钥/证书通过离线签名或受控 HSM，不在固件中硬编码私钥。 测试包括空电/断电、坏包、签名错误、降级、槽位标记失败与恢复控制台。
### 第 67 课 `【进阶精通】` OTA 云端分发与防劫持：CDN、HTTPS、SHA256、canary/staged rollout 与熔断

- 安全 OTA 由“可信构建 → 签名 → 内容寻址分发 → 客户端验证 → 灰度 → 监控回滚”组成。 只用 `HTTPS` 保护传输并不足够：服务端被攻陷或 CDN 配置错误仍可能下发恶意包。 客户端要使用内置信任根或公钥验证签名，校验 `SHA256`、设备产品、版本和防回滚索引；服务端还要能撤销或暂停发布。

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

- `canary` 或 `staged rollout` 可按设备批次、地区、电量与网络分阶段放量，但分流算法要有幂等、可撤回和观测能力。 先 1% 以内小范围验证启动/升级成功，再扩大；每次放量有崩溃、启动失败、回滚率与下载失败阈值。
- 出现异常先暂停新流量、标记故障包、保留旧版本并发布安全公告，不能只删除 CDN 文件就以为客户端不会重试。

- OTA 服务端还要防重放、降级与元数据替换：清单包含产品、硬件版本范围、当前最低版本、目标版本、防回滚索引、payload 哈希与签名；同一设备重试应幂等，旧清单不能因为 CDN 缓存继续生效。 签名验证失败、证书链不完整、内容与设备不匹配时应停止升级并记录不含敏感字段的诊断码。
- 灰度系统支持按批次/地区/设备随机种子分流，确保同一设备阶段一致，同时允许立即暂停和撤回；回滚包需同样经过签名和测试。 密钥可能泄露时，发布系统应能用新信任链和撤销策略阻断旧包，而不是依赖明文 token 或 CDN 地址保密。
### 第 68 课 `【进阶精通】` 正式发布密钥管理与 user 版调试入口收口
**一句话：test-keys 只能用于开发，不是发布身份。**

- 量产固件要用受控的 release 密钥或经批准的托管签名体系，对 system、vendor、boot、OTA payload、APK 与动态模块分别建立信任边界。

- `sign_target_files_apks` 等发行工具通常位于 Android build releasetools，但不同版本路径/参数会变化；应查看当前分支的 `--help` 和签名文档。

```bash
# 仅作受控 CI 意识示例：私钥路径来自秘密管理，绝不写入脚本或仓库
source build/envsetup.sh
lunch sealboard-userrelease
m target-files-package
"$ANDROID_BUILD_TOP/build/make/tools/releasetools/ota_from_target_files" --help
```

- 密钥管理至少包括：生成于隔离环境；按用途分离 dev、staging、release；最少权限、双人审批、硬件/云密钥保护；离线备份与恢复演练；轮换、撤销与历史产物验证；CI 日志脱敏；员工或供应商离职后的权限回收。
- 不要把口令、keystore、p12、服务账号 JSON 加入 Git，也不要把私钥复制到临时构建目录后忘记清理。

`user` 版本要关闭不必要的 root、adb 调试、串口 shell、测试网络和未授权 `Device Owner` 配置。调试口收口需要和生产线返修流程区分：售后可能需要受控授权诊断，但不能在量产固件内置通用后门账号或可预测口令。每个调试入口都要有权限、审计、生命周期与关闭条件。

- 验收时对构建产物做证书指纹与签名链核对，确认 OTA 只接受同产品与允许的签名；在干净用户设备上检查 `ro.debuggable`、`ro.secure`、adb/root、工厂工具和日志敏感信息（按目标版本实际属性）。 密钥泄露演练包含停止发布、吊销/替代、受影响版本清单与用户通知，而不是临时换一把密钥继续推包。

- 密钥轮换要预先设计兼容：设备已信任哪些公钥/证书、是否支持多签名、新密钥何时在旧版本中生效、丢失后如何阻止恶意包、历史已安装版本能否继续验证。 不要把发布密钥和调试密钥放在同一台联网 CI，也不要把签名服务账号当作普通开发账号。
- 验证 user 版时应确认调试属性、测试 APK、工厂模式、日志级别与串口策略符合发布配置，同时保留由组织授权、可审计的售后恢复方式。 密钥泄露处理与普通崩溃不同，需要先止损、保全日志、评估受影响设备，再按正式安全事件通知与修复。
### 第 69 课 `【进阶精通】` AVB、vbmeta、dm-verity 与 anti-rollback
**一句话：AVB、vbmeta、dm-verity 与 anti-rollback。**

- Android Verified Boot（AVB）把 Bootloader、boot/vendor_boot、system/vendor 等启动与系统镜像通过签名链验证，`vbmeta` 携带哈希/元数据或描述符，`dm-verity` 为只读块设备提供完整性验证。
- `anti-rollback` 借助 rollback index 与设备安全存储阻止把已修复漏洞的旧版本降级；该索引一旦提升通常不可随意回退，必须在发布前评估。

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

- 是否允许解锁、关闭验证、写入 vbmeta 由设备所有权与企业策略决定；量产机不应指导用户关闭 secure boot 绕安全保护。 测试验证要包括：签名正确镜像、被篡改镜像、缺失分区、错误公钥、旧 rollback index、断电后重试。
- `anti-rollback` 误升的恢复可能只能依赖官方售后或更高兼容版本，不能事先不做 OTA 矩阵就用开发板随意熔断 efuse。

- AVB 验证失败不一定是恶意篡改：分区表、签名公钥、描述符、`vbmeta` 链、rollback index 或物理坏块都可能造成错误。 排障应先用只读工具核对 `vbmeta` 和镜像哈希，再检查设备槽位与锁定状态，不能直接解锁或关闭验证。
- `anti-rollback` 发布要把版本路线画清楚：安全等级只能在允许阶段提高，旧维修工装与恢复镜像也要更新到可信版本；OTA 灰度设备若回滚，必须回滚到 rollback index 允许且仍满足安全基线的版本。

量产签核要保存 AVB 公钥指纹、vbmeta 描述、rollback 计划与恢复包，而不是只保存一个能启动的 boot 镜像。
### 第 70 课 `【进阶精通】` 硬件安全基线：FBE、KeyMint、StrongBox、secure boot 与 efuse 不可逆风险
**一句话：文件加密、密钥服务和硬件根信任是量产基线。**

- `FBE`（File-Based Encryption）让设备锁屏后按用户凭据和硬件密钥保护文件；`KeyMint` 是新版本 Android Keystore 的密钥管理组件，`StrongBox` 表示独立安全硬件实现能力。

- `secure boot` 从不可变根和签名链验证 Bootloader/内核/系统，`efuse` 可固化密钥哈希、禁用调试或安全状态，但一旦写入通常不可逆。

| 机制 | 主要目标 | 实施前提 |
| :--- | :--- | :--- |
| `FBE` | 锁屏与不同用户数据隔离加密 | 硬件密钥、文件加密策略、恢复与备份兼容 |
| `KeyMint` | 硬件/安全环境中的密钥操作 | HAL/驱动、认证密钥、策略与版本兼容 |
| `StrongBox` | 独立安全芯片/安全域保护密钥 | 设备支持、认证范围与性能退化评估 |
| `secure boot` | 防篡改启动链与未授权固件 | 可信根、签名、回退与恢复流程 |
| `efuse` | 固化身份、调试状态、密钥或安全配置 | 熔断前验证、工装授权、不可逆备份方案 |

- `efuse` 是硬件熔丝/一次性可编程配置的统称，具体能力因芯片而异。 不要把“可以之后再改”当作假设：写错密钥哈希、rollback、调试关闭或安全生命周期，可能让整批板永久无法启动/维修。 任何烧写流程都要在少量授权样机验证、核对板型与工装版本、确认唯一 ID 来源、记录操作人和序列号，并保留未熔断备件。

安全功能会与开发效率冲突：开发板要保留恢复能力，量产板要通过受控工厂流程关闭调试；用户锁屏后密钥不可被后台服务绕过；生产日志不能打印密钥、证书口令或解密材料。验收时以公开的 Android/Linux 安全测试、设备状态和审计证据为准，不用“删掉密码弹窗”冒充安全。

- 硬件安全设计要从威胁模型出发：谁可能物理接触设备、是否企业资产、是否需要恢复锁定数据、密钥由谁托管、售后如何合法解锁。 FBE 与 KeyMint 的实现要配合锁屏、锁屏失败次数、备份和恢复出厂流程，不能为了自动化测试保留万能解密口令。
- StrongBox 并非所有芯片都具备，产品需在能力声明、成本与用户体验间选择；secure boot 启用后也必须有签名的恢复包。

efuse 工装应双人核对板号、公钥哈希和目标生命周期，任何调试关闭或安全状态提升都要先在报废备件上演练并登记，不可逆操作一旦错写无法通过常规刷机修复。
### 第 71 课 `【进阶精通】` 长期维护与安全响应：CVE、ASB、SPL patch 与 security patch 流程
**一句话：量产发布后才进入最长周期。**

- 设备需要跟踪内核、Bootloader、驱动、System、APEX、第三方库和 SDK 的 `CVE`，把 Android `ASB`（月度安全公告）中的适用公告映射到本产品分支。

- `SPL patch`/`security patch` 是安全补丁等级的表示和交付链路，不同 Android 版本、厂商分支与公告日期的映射需要保存证据。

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

- 安全补丁不能只看“日期变大”。 要验证漏洞是否真的被修复、是否引入 ABI/SELinux/启动变化、是否需要 rebase vendor 补丁、是否影响 keymint、FBE、OTA 或认证。 建立每月固定节奏：收集公告 → 自动映射 → 安全负责人分级 → 变更构建 → 测试 → 签名灰度 → 发布与回写状态。
- 紧急 CVE 可以有临时配置缓解，但必须标明临时性质与最终修复。

- 漏洞管理要保留“为什么修、为什么不修、何时修”的记录。 对不能立即合入的高危公告，应说明暴露面、是否需要用户交互、是否能远程利用、临时缓解和最终补丁日期；不能因为测试套件没报错就忽略。
- 维护分支合并安全提交后，应重新构建 release 签名固件，在生产级设备做启动、外设、FBE、OTA 和 anti-rollback 回归，再通过 CDN 灰度发布。

面向用户的 changelog 应区分安全与非安全变更，但不泄露未披露利用细节。给客户交付时附上目标版本、`security patch` 级别、支持的 CVE、受限功能和补丁周期，使漏洞响应成为可审计服务。
### 第 72 课 `【进阶精通】` 合规与商用认证：CTS、VTS、GTS、STS 与 MADA/EDLA 边界
**一句话：认证不是“跑完一个套件”就永久有效。**

- `CTS` 检查 Android API/框架行为兼容，`VTS` 重点验证 vendor/内核 HIDL/AIDL 等接口，`GTS` 面向 Google 服务/生态兼容，`STS` 关注安全测试；另有各芯片、运营商和地区要求。

- `MADA` 与 `EDLA` 是 Android 商业设备/Google 生态相关的授权与准入路径，适用资格、协议和认证清单会变化，必须以 Google、芯片厂商与目标市场最新官方规则为准。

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

- 测试失败先分“产品实现错误”“供应商 BSP 差异”“测试环境/版本不匹配”“合理自定义需求需官方豁免/方案”。 不要伪造报告、修改测试 APK、隐藏应用列表或临时切 SELinux 通过审核。
- 定制 Launcher、Kiosk、MDM、裁剪 GMS 或电话模块可能改变产品类别与认证范围；产品经理、法务、系统、测试和供应链要在立项时确认 `MADA`/`EDLA` 适用判断，而不是出货前才发现不能商用。

- 认证前先做预检矩阵：确定产品类别、目标国家、是否预装 Google 服务、是否需要 `MADA`/`EDLA`、是否使用移动电话或 NFC、企业版 Kiosk 限制和显示/音频能力。 每个套件锁定 Android 版本、测试补丁、设备镜像、测试环境与账号，避免拿不同版本结果拼凑报告。
- 对自定义 Launcher、RRO、Device Owner 和裁剪包，要说明用户能否恢复、是否影响默认完整体验，以及是否需要官方 waiver；认证规则允许的配置与“临时关闭测试服务”不同。

失败结果应能追到产品差异和修复提交，公开证书、兼容矩阵和安全补丁同样需要保留，认证通过后每次大版本和硬件改版重新评估。
### 第 73 课 `【进阶精通】` 产线量产全流程：烧录、唯一 SN/MAC、校准与产测 APK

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

### 第 74 课 `【进阶精通】` 整机稳定性烤机：Monkey、MTBF、ANR/OOM/Kernel Panic 与休眠唤醒

稳定性测试要模拟长时间、低电、高温、弱网、前后台切换与异常重启，而不是只看几分钟演示。Monkey 可生成伪随机事件，适合暴露崩溃与 ANR，却不能证明业务路径、功能正确性或低功耗设计；需要与脚本化场景、真实用户负载和睡眠测试组合。

```bash
adb shell monkey -p com.example.app --throttle 100 --ignore-crashes \
  --ignore-timeouts --monitor-native-crashes -v 100000
adb shell dumpsys activity processes | head -n 80
adb shell logcat -b crash -d
adb shell dumpsys batterystats --reset
```

- 仅对测试机和测试应用执行 Monkey；`--ignore-crashes` 只是让测试继续收集事件，不代表崩溃可以忽略。 统计指标包括 MTBF、重启次数、ANR、Java/Native crash、Kernel Panic、OOM、温度、电流和休眠唤醒成功率。
- 记录构建哈希、机型/批次、环境、事件序列和复现时间，失败时保留 tombstone、pstore、`last_kmsg`（版本支持时）、logcat 与内存快照。

低功耗要控制变量：清后台、固定亮度与网络、对比基线；观察 `batterystats`、wakeup、suspend 和 radio/Wi-Fi 状态。不要把“设备能动起来”当作稳定，也不要通过无限重启、忽略崩溃或强制保活掩盖根因。修复后重跑相同压力与场景，比较失败分布和耗电曲线。

- 烤机要覆盖真实使用边界：高低温、反复休眠唤醒、弱网/断网、电量耗尽、长时间视频/音频、存储满盘、OTA 中断、频繁账户切换和传感器压力。 热问题可能触发降频、音频破音、无线掉线或电池充电异常，必须同时记录温度、电流和功能错误，而不是只看应用是否崩溃。
- 电源测试应隔离 GPU/CPU 唤醒、射频扫描和后台服务，使用同一亮度、网络与账号状态对比基线。

失败样本保留完整日志与时间线，修复后重复相同条件；若问题是低概率、批次相关，扩大样本并记录 SN/MAC 范围，避免用平均指标掩盖少数持续重启的设备。
### 第 75 课 `【进阶精通】` 团队工程化：Git/Repo 补丁栈、基线升级与 Jenkins/GitLab CI 自动出固件
**一句话：团队工程化：Git/Repo 补丁栈、基线升级与 Jenkins。**

- 系统移植代码量大、供应商分支多，必须用可追溯的补丁栈管理。 Git 管理产品改动与提交说明，Repo manifest 锁定各仓库版本；`repo manifest -r` 可保存可重建快照。 每项补丁写清上游提交、影响镜像、测试结果和升级负责人。
- 不要直接把供应商分支快进到未知大版本，也不要让本地未提交脚本成为唯一构建步骤。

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

- 工程化不只追求 CI 绿灯，还要能证明“产物与源码一致”。 每个发布记录锁定 manifest、工具链镜像、构建参数、补丁栈、镜像和 OTA 哈希、签名公钥指纹、测试报告与例外审批；干净环境重建失败或哈希差异无法解释时，应阻断发布。
- CI 权限分层为开发构建、受控签名、灰度发布三类，签名节点尽量不直接接触公网与开发者凭据。

大版本基线升级先拉出长期分支，把产品补丁按功能归类并做自动冲突提示，再由负责人重新验证硬件。自动构建缓存不可作为唯一证据，至少定期在无缓存 Runner 上完成一次重建和升级演练；这样即使原工程师离开，团队也能从锁定输入恢复可验证固件。
### 第 76 课 `【进阶精通】` 跨平台案例复盘：Yocto+RAUC 工业网关 vs RK Android+Virtual A/B 商显平板
**一句话：跨平台案例复盘：Yocto+RAUC 工业网关 vs RK。**

- 案例一：工业网关使用 ARM SoC、Yocto `meta-layer`、只读 `squashfs` 根、可写 data 分区、`RAUC` 双槽与串口恢复。 它关注十年维护、离线现场、固定功能和断电回滚。
- 案例二：商显平板使用 Rockchip Android、自定义 `device/`、`erofs` 瘦身、`RRO` 品牌、`release-keys` 与 `Virtual A/B` 差分 OTA，关注显示兼容、Mainline/APEX、CTS/VTS、MDM 与商用认证。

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
### 第 77 课 `【进阶精通】` 经典量产事故复盘：super 爆空间、anti-rollback 误升、test-keys 与 SELinux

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

- 事故处理分阶段：立即止损是暂停灰度、停止发布可疑版本、保全镜像与日志；隔离是确认受影响 SN/批次、证书或分区状态；修复应在授权样机上验证负向场景；恢复是使用签名回滚包或官方恢复链，而不是解锁和清空未知分区。
- 对 efuse/anti-rollback 与密钥事件，禁止擅自尝试“绕过”造成更大不可逆损坏，应升级到安全、法务、供应链和芯片支持。

事后复盘要记录检测时间、发现渠道、根因、临时措施、永久修复和门禁改进，并运行一次故障注入确认新门禁能拦截同类问题。未报告的风险即使未造成事故，也应作为 near miss 归档，因为同一容量或签名缺陷可能在下一批次爆发。

### 第 78 课 `【进阶精通】` 可交付固件 Release Runbook 模板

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


- Runbook 应包括“发布前检查”“上线步骤”“异常判断”“回滚/止损”“客户沟通”“恢复出厂授权流程”和“事后清理”。 每个步骤写清执行人、输入、输出和停止条件。
- 例如灰度启动异常率超阈值时立即暂停 CDN 流量、保留旧 slot/旧版本、记录设备批次和升级包哈希；若涉及签名或密钥问题，按安全事件升级，不能只更换下载链接。

文档中必须明确 `anti-rollback` 和设备安全状态：哪些版本不可降级、哪些设备不可关闭 secure boot、哪些操作需要 efuse 工装。固件恢复工具只能用于自有或已授权设备。发布结束核对发布包、哈希、SBOM、证书指纹、测试签字和回滚包均在受控存储，随后归档本次决策与偏差。

### 第 79 课 `【进阶精通】` 毕业综合实战：自定义 device、erofs、RRO、release-keys 与 Virtual A/B 灰度

#### Lv1｜零基础最小版（保留本节原实战）

以下原有代码、命令和验收标准继续作为 Lv1 主证据；再补一个可运行的最小验证脚本，不重复堆一套。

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


最低基线：Linux 构建机上的 Bash 4+、Python 3.11+，AOSP manifest 与分支以目标 BSP 官方发布说明为准。先建目录并把预检脚本放到 `tools/release/release_preflight.sh`：

```powershell
python -c "from pathlib import Path; Path('aosp-release-guard/tools/release').mkdir(parents=True, exist_ok=True)"
```

下面把现有发布流程清单落实成只读预检脚本，先证明工作区和产品配置齐全，再允许进入耗时的整包构建：

```bash
#!/usr/bin/env bash
set -euo pipefail

AOSP_ROOT="${AOSP_ROOT:-}"
PRODUCT="${PRODUCT:-gms_phone_arm64}"
RELEASE_MODE="${RELEASE_MODE:-staging}"

# 为什么：先校验 AOSP_ROOT，拿错构建目录时立刻失败而不是产出空包
if [[ -z "$AOSP_ROOT" || ! -d "$AOSP_ROOT" ]]; then
  echo "PREFLIGHT_FAIL root_missing" >&2
  exit 2
fi
if [[ ! -f "$AOSP_ROOT/build/envsetup.sh" ]]; then
  echo "PREFLIGHT_FAIL envsetup_missing" >&2
  exit 2
fi

required=(
  "device/demo/seal/AndroidProducts.mk"
  "device/demo/seal/seal.mk"
  "device/demo/seal/BoardConfig.mk"
  "device/demo/seal/vintf/manifest.xml"
  "device/demo/seal/sepolicy/device.te"
)
missing=0
for rel in "${required[@]}"; do
  if [[ -f "$AOSP_ROOT/$rel" ]]; then
    echo "OK file=$rel"
  else
    echo "MISSING file=$rel" >&2
    missing=1
  fi
done

# 为什么：debug 证书/宽松策略一旦混入 release 证书目录，灰度包可能阻断安全启动链
if [[ "$RELEASE_MODE" == "production" && "${TARGET_BUILD_VARIANT:-user}" != "user" ]]; then
  echo "PREFLIGHT_FAIL variant=${TARGET_BUILD_VARIANT:-unset}" >&2
  exit 3
fi
if grep -R "androidboot.selinux=permissive" "$AOSP_ROOT/device/demo/seal" >/dev/null 2>&1; then
  echo "PREFLIGHT_FAIL permissive_boot" >&2
  exit 4
fi
if (( missing )); then
  exit 1
fi
echo "PREFLIGHT=PASS product=$PRODUCT mode=$RELEASE_MODE"
```

用于模拟工作区时，在 `AOSP_ROOT` 下放齐上述 5 个文件并运行 `RELEASE_MODE=staging AOSP_ROOT=/tmp/aosp_fixture bash tools/release/release_preflight.sh`；**预期输出**依次包含 `OK file=` 并以 `PREFLIGHT=PASS product=gms_phone_arm64 mode=staging` 结束。真正构建前再执行 `. build/envsetup.sh && lunch <product>-user && m`，产物与日志必须带构建号和 SHA-256。

**真实报错与修法**：漏放 `device/demo/seal/vintf/manifest.xml` 时脚本会打印 `MISSING file=device/demo/seal/vintf/manifest.xml` 并以退出码 `1` 结束，后续整包构建被拦截。原因是产品目录未准备完整；修法是补齐 VINTF、BoardConfig 与 sepolicy 文件并重新执行预检，禁止删除清单检查绕过门禁。

#### Lv2｜进阶升级：产品目录分层与 OTA 元数据门禁

```text
aosp-device-seal/
├── device/demo/seal/                  # 产品清单、BoardConfig 与 RRO
├── vendor/demo/seal/                  # vendor 模块、权限与预编译约束
├── packages/apps/SealConsole/         # 只读状态面板与更新提示
├── build/release/                     # release-keys 与 ab 分区
├── tools/{release,ota}/               # 发布预检与回滚检查
└── .github/workflows/aosp-image.yml    # 锁定 manifest、构建与签名产检
```

| 层 | 所有者 | 变更红线 |
|---|---|---|
| `device/**` | 产品系统组 | 不反向修改公共基线目录 |
| `vendor/**` | 驱动/供应链 | 依赖锁定并归档许可证与哈希 |
| `tools/ota` | 发布工程 | 只认证已签名 payload，不生成生产私钥 |

`ota_manifest_guard.py` 校验灰度清单的 schema、哈希长度、回滚序号与灰度比例：

```python
from pathlib import Path
import json
import re
import sys

def validate(meta: dict) -> tuple[bool, list[str]]:
    errors = []
    if meta.get("schema") != 1:
        errors.append("schema")
    if not re.fullmatch(r"[0-9a-f]{64}", meta.get("sha256", "")):
        errors.append("sha256")
    rollback = meta.get("rollback_index", -1)
    max_rollback = meta.get("max_rollback", -1)
    if not isinstance(rollback, int) or not isinstance(max_rollback, int):
        errors.append("rollback_type")
    elif rollback > max_rollback:
        errors.append("rollback_exceeds_fuse")  # 为什么：超过熔丝上限的 OTA 会在设备侧永久拒绝
    canary = meta.get("canary_percent")
    if not isinstance(canary, int) or not 0 <= canary <= 10:
        errors.append("canary_range")  # 为什么：首批灰度先用小比例暴露供电与签名问题
    return not errors, errors

if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    ok, failures = validate(data)
    print(json.dumps({"pass": ok, "errors": failures}, ensure_ascii=False))
    raise SystemExit(0 if ok else 1)
```

用含 64 位十六进制哈希、`rollback_index:3`、`max_rollback:4`、`canary_percent:1` 的清单运行，预期 `{"pass": true, "errors": []}`；把回滚序号改为 `8` 会返回失败并报 `rollback_exceeds_fuse`。

#### Lv3｜准上线加固清单

- 凭证与熔丝：生产密钥只在组织密钥托管/受控工装使用；未知硬件不写 efuse、不提升 rollback index，课堂只用测试证书和模拟容量。
- 启动链完整性：release-keys、AVB 校验、SELinux enforcing、关闭不必要调试口全部有指纹与原始日志；禁止切 permissive。
- 分区与回滚：Virtual A/B 或目标 A/B 的 metadata、COW 空间、槽位切换与整包兜底经断电/断网注入；失败能自动回旧槽。
- 更新安全：payload 签名、哈希、回滚序号、canary 比例在发布前双人复核；CDN 只读发布目录，熔断阈值和一键暂停流程可演练。
- 构建可复现：锁定 manifest、工具链与预编译输入；记录 SBOM、许可证、产物 SHA-256，干净构建机可重放。
- 可观测与回滚：采集 OTA 成功/失败、启动失败与回收站指标并脱敏；保留上一签名镜像和授权恢复步骤，异常立即停止扩量。

**验收标准**：① 预检脚本在产品目录缺文件、错误 variant、permissive 启动项三种输入下分别以非零退出；② 一次模拟 OTA 完成灰度、断电回滚、回旧槽与发布签字，证据可逐项复现。

简历量化表述：为授权开发板搭建 AOSP 量产发布门禁，覆盖设备树、release-keys、AVB、Virtual A/B 与 1% 灰度回滚演练，所有配置变更可由锁定 manifest 重放。

### 第 80 课 `【求职考证】` 系统移植 / ROM / OTA 高级工程师面试 12 连问
#### 核心内容

**一句话：面试回答要讲原理、边界、验证和证据，不把某个厂商实现说成所有设备通用。**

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

#### 核查与边界

准备一个真实案例：从故障现象、日志证据、根因、修复、验证到预防门禁完整讲述。面试官追问“如何证明不是偶然”时，应给出重复实验、边界条件、负向测试和发布记录，而不是只展示成功截图。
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

- 报错先分层：编译器错误看 action/依赖；first-stage 看 fstab/逻辑分区；kernel panic 看串口/oops；服务失败看 SELinux/VINTF/init；OTA 看 update_engine/payload/空间/签名；烧录失败看驱动/模式/chip ID/包。
- 保存原始日志、镜像哈希与版本，再一次只改一个变量。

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

#### R3 定向补强 · android-aosp-bsp-rk-allwinner

##### 结构图解：板级 Bring-up 的依赖层
```text
┌─────────────────────────┐
│ AOSP system/vendor 分区 │
│          │              │
│          ▼              │
│ 芯片 BSP：内核/驱动/库  │
│          │              │
│          ▼              │
│ 开发板配置：DTS/引脚/PMIC│
│          │              │
│          ▼              │
│ 硬件验证：串口/时序/显示 │
└─────────────────────────┘
```
- Rockchip 与 Allwinner 的构建脚本、分区表、Loader 与内核策略不同，不能互换命令或 BSP blob。 Bring-up 先让串口稳定、存储可读、设备树匹配板号，再逐项启用显示、触摸、网络与音频；每次只改变一层并保存版本组合。
- 厂商闭源二进制与内核许可、再分发条款要单独核对，不把“编出镜像”误认为 GPL 合规。 Android 的 vendor 接口、AVB 与分区大小由整包决定，局部替换必须保持签名与兼容。 无法获得硬件时只做配置图和交叉编译计划，不声称启动成功。

### 专项1·拓展附录
### 专项1·附录 A 文件系统、双栈 OTA、BCB/payload 与安全认证速查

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

### 专项1·附录 B 高频自测 12 问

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

### 专项1·附录 C 可复用工程模板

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

### 一、四条保命提效绝招

- 第一，先识别板型、芯片与授权边界，再谈刷机和 BSP；无法恢复的 efuse、secure boot、keybox 与未知生产设备一律不碰。 第二，所有修改按“manifest 冻结—单模块—全编—重签—镜像验证—串口启动”推进，每次只改一个变量。
- 第三，把串口、pstore、dmesg、logcat、update_engine 与 avbtool 证据同时保存，先判断停在哪一层再救砖。 第四，源码、输出、ccache、签名密钥和产线数据分区管理，重要操作双人复核并记录哈希。

### 二、常见失误复盘与标准排查顺序

- 常见翻车有：在 NTFS/空间不足机器构建导致莫名权限错误；高并发无 Swap 在链接末尾 OOM；把 `userdebug` 的 remount 当发布版能力；Android 13+ 只刷 boot 忘 init_boot/vendor_dlkm；`lpmake` 容量或 slot 写错卡在 first-stage init；AVB rollback_index 拒绝降级却误称镜像损坏；串口接了 VCC 或电平不匹配烧板；RK 跨板刷 Loader、全志 boot0/pack 版本不匹配；`avc: denied` 用 setenforce 0 掩盖；用 test-keys 交付或把泄露 keybox 写入设备。

排查顺序：停止继续写入并记录最后操作→确认供电、串口、下载模式与芯片→采集完整日志和哈希→选用匹配的官方恢复包或已知良好镜像→验证启动、分区、AVB/SELinux、SN/MAC 与 OTA→复盘根因并补自动化门禁。不要用来源不明“救砖实用工具”、关闭安全启动或格式化全盘代替诊断。

### 三、随身工具箱与组合口诀

- 构建/源码：repo、git-lfs、Docker/虚拟机、Ninja、Soong、ccache、RBE、rg、repo manifest -r。
- 镜像/验证：unpack_bootimg、avbtool、lpdump/lpunpack/lpmake、simg2img、target_files、releasetools、CTS/VTS/GTS/STS。
- 调试/烧录：官方 platform-tools、安全 UART、pstore/ramoops、RKDevTool/rkdeveloptool/upgrade_tool、FEL/sunxi-fel 或授权厂商工具。
- 量产：受控签名/HSM、SN/MAC 数据库、FCT/老化、SBOM/哈希、secure boot/keybox 合规管理和不可逆操作审批。
- 组合口诀：先冻结再编译，先备份再刷写；启动分层看串口，修策略不关 SELinux；签名用 release-keys，熔丝授权才碰。

### 四、一招验真：带徒弟做可恢复演练

- 给一块明确授权且有原厂恢复包的板卡，要求徒弟不看笔记完成：画出 BootROM 到 SystemUI 的启动链并标注每段镜像；从 `target_files` 的干净构建验证 release 签名流程；用 `lpdump` 解释 super 分区表和 slot；在模拟或授权设备上制造一个安全的启动失败并依据 UART/pstore 定位；恢复后检查 AVB、SELinux、SN/MAC 与 OTA。
- 全程记录命令、哈希、日志与未验证风险。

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
