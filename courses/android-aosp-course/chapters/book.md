# Android AOSP 源码编译与构建实战（20 课）

> **定位与衔接**：本课是 **Android 底层** 方向的起点，聚焦通用 AOSP 源码体系、构建机硬件算账、`repo`/Soong 构建系统、产物结构、启动链与救砖排障。学完后可衔接 [《Android Framework 系统内核（75 课）》](../android-framework-course/android_framework_course.html) 与 [《RK/全志 BSP、系统移植与 ROM/OTA（52 课）》](../android-aosp-bsp-rk-allwinner/Android_AOSP源码编译_刷机与瑞芯微RK_全志BSP实战教程.html)。
>
> **配套离线互动工具**：[AOSP 源码目录与 RK/全志 BSP 排障实验室](./widgets/aosp_bsp_lab.html)
>
> **安全与合规红线**：解锁、刷机、改分区、擦除、写入 `efuse` 熔丝等操作只允许在自有或获得明确授权的开发板、样机和产线设备上进行。任何写入前必须核对官方文档、目标芯片、供电、串口与备份方案；不泄露私有代码，不绕过安全启动。基础环境可先修 [《Linux Ubuntu》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)。

## 第一部分：AOSP 全景、构建机与源码管理（第 1–7 课）

### 第 1 课 AOSP、GMS、EDLA、OEM 与芯片原厂的分工全景

零基础导读：AOSP 是 Android Open Source Project（安卓开源项目），包含系统源码、构建与验证；GMS、EDLA 和设备厂商各自承担服务、授权与硬件实现。它像一栋公共厨房的施工总图，不同租户共享基础灶台，但菜单服务、卫生许可和自家设备仍分属不同角色；图纸齐全也要按仓库清单施工。

准备构建镜像时，先核对分支与设备清单、硬盘内存、下载缓存和增量产物；输出分区后验证 AVB 与启动日志，遇错按最早失败阶段查。能编出镜像不代表可以发布，开源代码也不自动包含 GMS 或第三方授权；盲目全量清理、照抄参数和跳过签名，会让构建更慢或无法启动。

#### 1. AOSP：概念来路与适用边界

##### 1.1 AOSP：版本与演进

平板、工控屏、广告机、投影仪与智能座舱大多基于开源 AOSP 与国产芯片平台（瑞芯微 RK/全志等）深度定制，形成庞大的 BSP 工程行业。 演进线索：

Project Treble 分离系统框架与芯片供应商实现；边缘 AI SoC 与国产化定制带来持续岗位需求。 关键

节点：

AOSP（Android Open Source Project）是 Google 维护的开源 Android 系统源码项目，构成手机、平板、工控屏与车载座舱的共同系统底座。

**关键节点**：

- **2008**：Google 开放首个 AOSP 源代码仓库
- **2017**：引入 Soong/Blueprint 逐步替代传统 Makefile
- **2019**：Android 10 起推进动态分区与 GKI 架构
- **2023+**：Android 13–15 全面普及 init_boot、dlkm 与 Virtual A/B

Google 开放 AOSP 源代码，

##### 1.2 AOSP：运行机制与判断

全球硬件厂商入局；2010s：

瑞芯微、全志等国产 SoC 席卷消费与商显市场； 2017：

Project Treble 分离系统框架与芯片供应商实现；2020s：

边缘 AI SoC 与国产化定制带来持续岗位需求

演进线索：Project Treble 分离系统框架与芯片供应商实现；

##### 1.3 AOSP：做法、误区与边界

边缘 AI SoC 与国产化定制带来持续岗位需求。

关键节点：2008：Google 开放 AOSP 源代码，全球硬件厂商入局；

2010s：瑞芯微、全志等国产 SoC 席卷消费与商显市场；

2017：Project Treble 分离系统框架与芯片供应商实现；

2020s：边缘 AI SoC 与国产化定制带来持续岗位需求

#### 2. 动手核验：AOSP、GMS、EDLA、OEM 与芯片原厂的分工全景

- Android 不是一个由单一公司交付的完整镜像。 AOSP 提供开源框架、构建系统、系统应用与参考实现；GMS 是 Google Mobile Services，包含 Google 应用和服务，并受兼容性协议约束；EDLA 是企业设备许可相关计划，不等于“任意设备都能安装 GMS”。
- OEM 决定产品配置、系统裁剪、品牌体验、认证和量产批次，芯片原厂或授权 BSP 供应商提供内核、Bootloader、固件、硬件抽象与板级适配。 只有把责任边界画清，遇到问题时才知道应该改平台源码、板级配置，还是联系芯片供应商。

- 学习本课要建立“产物—源码—责任方—证据”台账。 每拿到一块板，记录 SoC 型号、硬件版本、SDK 标签、预置镜像哈希、串口参数、可用下载模式、授权范围和恢复包位置。 现场没有可恢复的官方原包时，不应尝试高风险的熔丝或底层改写。 后续课程中的所有命令都假定目标为自有/授权设备，凭据和签名材料按受控环境管理。

#### 3. 底层结构：AOSP、GMS、EDLA、OEM 与芯片原厂的分工全景

| 角色 | 主要交付 | 不该混淆的边界 |
| :--- | :--- | :--- |
| **AOSP** | 开源系统、Soong、标准 HAL、测试框架 | 不自动包含 GMS、厂商私有驱动或完整量产认证 |
| **GMS / EDLA** | Google 服务、兼容性要求与商业许可 | 不能把 AOSP 刷成功当成 GMS 已授权或认证通过 |
| **OEM / ODM** | 产品定义、UI、预装、测试、认证与售后 | 对最终版本、隐私、安全补丁和用户升级负责 |
| **芯片原厂 BSP** | Bootloader、内核、HAL、固件、工具与板级文档 | 原厂补丁有许可证与兼容矩阵，不能跨芯片盲用 |
| **社区与上游** | Linux、U-Boot、OP-TEE、TF-A 等公开代码 | 社区支持与商用认证、DRM 授权是不同事情 |

- 从启动看，SoC 内 BootROM 先依据熔丝与外部介质寻找下一阶段，随后经过安全固件、U-Boot、内核、`first_stage_init`、init、Zygote 与 SystemUI。
- OEM 的修改可能分布在 `product_config`、`device.mk`、设备树、SELinux、HAL、RRO 和签名策略中；排障时先确认故障层，再选择对应源码和日志。

> **主流开发工具 / IDE**：推荐使用 **Android Studio + CLion / VS Code**（C/C++/Java/Kotlin/AIDL/SEPolicy 联合编辑），**勿用系统记事本编写代码**。

#### 4. 停手条件：AOSP、GMS、EDLA、OEM 与芯片原厂的分工全景

Android 版本、BoardConfig、内核分支、原厂补丁和认证基线必须成组管理，禁止只替换一个 `boot.img` 就假设其他镜像仍兼容。

### 第 2 课 编译机硬件算账：CPU、内存、NVMe 与 Swap 底线
**一句话：AOSP 编译是典型的“CPU 吃满、内存峰值高、磁盘随机 I/O 密集”负载。**

- 机器选型应基于目标 Android 版本、是否全编、是否启用 ccache/RBE、是否同时保留多套源码和模拟器来判断。 网上单个“最低配置”不能覆盖所有场景：较新的源码树、GMS 组件、原厂闭源模块和 LTO 可能显著抬高内存峰值。

- 预算不足时，优先保证 NVMe、稳定供电、足够未分配空间和可恢复构建，而不是只追求核心数。

| 资源 | 规划思路 | 主要风险 |
| :--- | :--- | :--- |
| **CPU 与并行度** | 核心多能加速，但并行数受内存和磁盘限制 | 直接高并发导致同步卡顿、链接阶段 OOM |
| **内存** | 为链接、Soong、Java、模拟器和原厂模块留余量 | 内核 OOM killer 在构建末尾杀掉进程 |
| **NVMe** | 源码、`out/`、镜像、ccache 分别评估容量 | 根分区接近满，构建在打包时失败 |
| **Swap** | 可作为 OOM 缓冲，但吞吐远低于物理内存 | 把 Swap 当内存无限扩容，长时间抖动 |
| **备份与电源** | 外置备份、UPS、可重建记录 | 断电造成源码树或产物损坏 |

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

### 第 3 课 Ubuntu 构建依赖与 Docker 隔离多版本 SDK
**一句话：Ubuntu 构建依赖与 Docker 隔离多版本 SDK。**

- AOSP、RK Android 与全志 Android SDK 可能依赖不同的 Ubuntu 版本、Python、Java、Clang、GCC、Make、Ninja 和仓库包。 直接在宿主机反复升降级依赖，极易出现“一套构建成功、另一套全红”。
- 更稳妥的做法是确定每个平台受支持的宿主/容器基线，用 Docker 或虚拟机隔离，只映射源码、输出与受控缓存目录，不把宿主密钥和无关文件暴露给容器。

| 隔离对象 | 建议 | 检查点 |
| :--- | :--- | :--- |
| **基础系统** | 每个 SDK 固定发行版与更新策略 | glibc、编译器、Python/Java 与官方要求匹配 |
| **工具链** | 优先使用源码自带预编译工具链 | `PATH`、`CC`、`CXX`、Java 版本不被宿主污染 |
| **目录映射** | 源码和 ccache 映射到 ext4/NVMe | UID/GID、权限、磁盘配额和 SELinux 标签 |
| **网络与凭据** | 只在需要时访问官方/授权源 | 不把 SSH key、签名私钥、token 打包进镜像 |
| **构建环境** | 固定密码包与命令记录 | 新成员能按 Dockerfile 重现依赖 |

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

- **环境验收分三步**：新建干净容器能解析到正确工具版本；使用官方或厂商最小目标完成一次构建；重建容器后产物哈希或构建日志可解释。 把 Dockerfile、锁定的包版本与启动脚本纳入版本库，但不要把私有 SDK 压缩包直接提交到公开仓库。
- 若团队要求离线构建，应预先镜像依赖与工具链并验证许可证，而不是在构建时临时从不明站点下载。

### 第 4 课 repo、manifest、共享 reference 与 git-lfs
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

### 第 5 课 `.repo`、default.xml 与 local_manifests 定制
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

验收物包括最终 manifest、每个非上游仓库的授权依据、补丁列表和可复现的源提交。

供应链角度还应记录依赖来源与哈希，防止同名仓库被替换。
若使用 `reference` 镜像，在干净机器仅凭锁定 manifest 与受控镜像重建，是验证 `.repo` 配置是否自洽的最好方法。

### 第 6 课 顶层目录地图与源码搜索证据与互动实验室

**一句话：顶层目录地图与源码搜索证据。**

- AOSP 顶层目录多，但可以按职责理解：`build/` 是构建规则与工具，`system/` 是底层原生服务与 init，`frameworks/` 包含 Java API、原生框架和资源，`packages/` 是系统应用与输入法，`device/` 是板级产品配置，`vendor/` 是厂商实现，`hardware/` 是 HAL 接口与实现，`external/` 是第三方库，`bionic/` 是 C 库与动态链接器，`kernel/`/`prebuilts/` 中常出现内核或工具链，`out/` 是构建输出而非源码。

```bash
# 在 source build/envsetup.sh 后常用；没有 lunch 时也可用 rg
rg -n "PRODUCT_PACKAGES" device build
rg -n "Android.bp|Android.mk" hardware/interfaces | head
repo forall -c 'git status --short' | sed -n '1,80p'

```

- **搜索应围绕符号和边界**：先找定义再找调用；区分 `Android.bp`/`Android.mk`、接口 AIDL/HIDL、实现、权限、产品包含项与测试。
- Soong 的 `Android.bp` 由 Blueprint 语法描述，`build/soong` 负责解析和生成 Ninja；`Android.mk` 可能由 Soong/Make 兼容层处理。 搜索结果要带文件、行号、提交版本与 grep 条件，不能只截一张图作为结论。

- 常用来源包括 `cs.android.com` 与本地 `rg`，但 Web 信息可能属于不同分支，应回到本地冻结 manifest 核对。
- 对于 `PRODUCT_PACKAGES`、prebuilt、overlay、SELinux 和 manifest 的交叉定位，使用“谁包含、谁提供、谁授权、谁安装”的链路，而不是只搜一个文件名。 闭源模块可能不可见，要查接口文档、厂商交付物和构建日志。

- **建立自己的搜索笔记**：问题、当前分支、候选目录、命中定义、调用链、验证实验。 源码修改前检查是否有更好分层：产品配置问题不应硬改 AOSP 核心；资源问题优先 RRO；接口变化需同时更新 VINTF/SELinux/tests；厂商私有逻辑应留在 vendor 边界并遵守许可证。
- 安全、性能与后续升级成本都取决于是否在正确层修复。

<hr class="ztjh-merge-sep" />

**衔接：互动实验室：lunch、super.img 与救砖决策**

**一句话：互动实验室：lunch、super.img 与救砖决策。**

- 本课的离线实验室把两个高频判断做成可反复演练的界面。 第一个标签页输入芯片平台、Android 版本和构建变体，输出 `lunch` 三段目标名、重点镜像与磁盘预估，并提示 `adb remount` 在 `userdebug`/`eng` 与 `user` 构建中的可用性差异。
- 第二个标签页根据故障症状推荐串口、pstore、fastbootd、vbmeta 或下载模式，并给出仅限授权设备的只读诊断与安全恢复顺序。

<!-- WIDGET:aosp_bsp_lab -->

- 工具中的目标名和容量都是教学模型，实际产品名来自 `device/` 产品配置，磁盘需求受源码、ccache、GMS、构建类型和工具链影响。 输入不同平台时，记录“为什么目标的架构与产品名不同”“为什么启动后默认只读”“哪些镜像必须在同一版本组合中刷写”。
- 不要把工具当作真实原厂打包器，也不要输入真实签名密钥、串口凭据或私有 SDK 路径。

- **建议设计三个演练**：Cuttlefish Android 15 userdebug 用于安全学习和 CTS；RK3588 设备重点看 boot/vendor_boot/super 与 trust/misc；全志 T527 设备重点看 boot0/U-Boot/env.cfg 与整包。
- 然后故意选择一个不匹配平台的镜像，观察工具是否提示风险。 工具无法验证镜像签名、AVB 公钥或分区表，真实操作必须在设备授权与官方文档下进行。

> 红线：`fastboot -w`、擦除分区、写熔丝、刷错 Loader/FEL 镜像都可能造成用户数据丢失或设备不可启动。救砖先抓日志、确认板型与授权、保存原包哈希，再按厂商恢复路径操作；不要用来源不明的“万能救砖包”或绕过 `secure boot` 的方法。

### 第 7 课 adb / fastboot 入门与安全操作边界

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

验收练习是在自有 Cuttlefish 上完成版本查询、进入 fastbootd、查看分区并退出，不改写关键分区；在授权 RK/全志板上只读串口与下载模式查询，不随便刷写。
记录每台设备的 serial、平台、构建类型、授权范围与恢复镜像位置。

只有确认命令作用与退出方案，才进入下一阶段的构建系统。

## 第二部分：编译系统、Soong、定制与构建产物（第 8–14 课）

### 第 8 课 envsetup、lunch、tapas 与 banchan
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

### 第 9 课 全编 m、单编 mm/mmm/mma 与 nsjail 沙箱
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

验收方式是建立模块—目标—安装路径矩阵：

模块 name、源码目录、安装到 system/vendor/product、所属 product、额外权限和测试。 用干净构建验证最终镜像中的文件哈希与单编产物一致，再检查 logcat、版本号与功能。不要因单编几十秒成功就跳过全编链接与 OTA 包验证。

用干净构建验证最终镜像中的文件哈希与单编产物一致，再检查 logcat、版本号与功能。

不要因单编几十秒成功就跳过全编链接与 OTA 包验证。

- 遇到构建图不一致时，可查看 Ninja 目标、action 输入输出和 `out/soong/build.ninja` 相关节点，确认模块是否被产品选择、是否因条件关闭、是否用了错误工具链。 保留 `SOONG_VERBOSE=1` 等调试输出前先确认不会泄露签名信息；失败日志应包含完整 action 与前置命令。
- 清理问题只针对确认损坏的中间产物，不要动辄删除整个 `out/`，否则会失去定位证据并增加重建时间。

### 第 10 课 Soong、Blueprint、Android.bp 与 soong_namespace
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

- **测试策略**：为库添加 host/device 单测，为接口更新 AIDL/HIDL 兼容规则，检查 `required`、`vendor_available`/`product_available` 与分区边界。 一个模块能否进 vendor 取决于依赖闭包，不允许为了过编译把 system 私有库拉到 vendor。

评审时同时看 Android.bp 的依赖、init rc、SELinux、VINTF manifest 与测试，才是完整集成。

### 第 11 课 product_config、BoardConfig 与 device.mk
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

重复复制同一目标会冲突。

重复复制同一目标会冲突。`PRODUCT_PROPERTY_OVERRIDES` 会影响系统属性，不得用来绕过安全控制、隐藏采集或伪造构建来源；属性命名应遵循分区与命名空间规则。

属性命名应遵循分区与命名空间规则。

- `VENDOR_SECURITY_PATCH` 反映 vendor 镜像的安全补丁级别，必须与实际原厂安全补丁一致，不能随意填未来日期。 产品继承通常涉及 `$(call inherit-product, ...)`、mainline、GSI、Treble 与动态分区设置；改动继承顺序可能导致大量模块进入或消失。
- 使用 `get_build_var`、`dumpvar` 或生成的 product config 对比改动前后差异。

- 安全策略是 product 不依赖未声明的 vendor 库，vendor 不反向依赖 system 私有库；`PRODUCT_SOONG_NAMESPACES`、manifest 与 VINTF 共同维持边界。 改动后至少执行 product config 生成、单模块构建、全编、镜像检查和启动测试。
- 将“为什么预装、谁负责更新、权限/隐私影响”写进产品评审，避免把 demo 包误入量产。

### 第 12 课 RRO、静态 Overlay 与资源定制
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

验收要覆盖：

默认主题与夜间、中文与 RTL、不同屏幕密度、未安装 overlay 的回退、目标 App 更新后的兼容。静态与动态只选一种作为主策略，避免双重覆盖难以追踪。

静态与动态只选一种作为主策略，避免双重覆盖难以追踪。
RRO 配置应进入产品包与 OTA，不能只留在开发机 `adb install`；最终在 `user` 正式包中检查生效结果。

### 第 13 课 ccache 与 RBE 加速的正确姿势
**一句话：ccache 与 RBE 加速的正确姿势。**

- `ccache` 缓存 C/C++ 编译器结果，适合频繁切换分支、清理产物或重复构建；它不能弥补错误工具链、频繁变化的绝对路径或不可重现参数。
- RBE（Remote Build Execution）把编译动作分发到受控远程执行环境，适合大型团队，但涉及源码/产物传输、认证、平台一致性、网络与数据合规，不能把它当免费的无限 CPU。

| 加速方式 | 适用场景 | 主要风险 |
| :--- | :--- | :--- |
| **本地 ccache** | 单机重复编译 C/C++ | 缓存失效、磁盘满、密钥/敏感源码共享 |
| **RBE** | 多人、大源码批量构建 | 远端权限、数据边界、工具链不一致 |
| **增量 out** | 小改单模块 | 损坏输出导致假成功，切换配置污染 |
| **并行度优化** | 内存充足的机器 | 并发过高触发 OOM 与 I/O 抖动 |

```bash
export USE_CCACHE=1
export CCACHE_DIR=/build/ccache
ccache -M 100G
ccache -s
# 具体 RBE 开关以当前 AOSP 官方 build/soong 文档为准

```

- `USE_CCACHE` 的名称和生效方式在不同 Soong/AOSP 版本中有变化，必须查本地源码和官方文档。 容量设置要留出源码、out、镜像与系统空间；定期查看命中/未命中与淘汰统计。 不要把未受信 PR 的产物写入共享缓存，也不要缓存含签名密钥路径或敏感构建环境的对象。 签名动作不应为了加速被缓存或跳过。

可复现性要求记录编译器、工具链、环境变量与源提交；若 ccache 命中却得到不同二进制，检查时间戳、路径映射和编译器版本。

RBE 需为工具链做摘要、验证输出完整性，并限制谁能读写远端对象。

验收比较“清理 out 后重建”和“增量构建”的关键产物/测试结果，不能只看到绿色输出就认为一致。

- **缓存安全还应包含生命周期管理**：定期统计容量、淘汰率和损坏对象，升级编译器后重建或隔离旧缓存，任务结束清理临时凭据与源码映射。 共享缓存必须按项目/权限隔离，外部贡献者的不可信构建不能污染正式发布缓存。 若怀疑缓存投毒，立即停止发布、切换干净缓存重建、比较产物哈希与测试签名，并保留审计日志，而不是删日志后重跑掩盖。

### 第 14 课 解剖 out/target/product 的整套产物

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

检查镜像可用 `file`、`unpack_bootimg`、`avbtool info_image`、`lpunpack` 等工具，但使用前确认工具与镜像版本兼容。 稀疏镜像需 `simg2img` 转 raw 或由工具直接处理。校验

哈希要与构建记录对应；带 `test-keys` 的产物只用于开发验证，不能发布给用户。

稀疏镜像需 `simg2img` 转 raw 或由工具直接处理。

校验哈希要与构建记录对应；带 `test-keys` 的产物只用于开发验证，不能发布给用户。

不同分区可能由不同编译/签名流程生成，不能把旧 `vendor_boot` 配新 `system` 后只凭能开机判断合格。

归档应包含源码 manifest、产品名、变体、构建命令、签名模式、SBOM/依赖、测试报告、镜像哈希和恢复包。

开发产出与正式发布目录隔离，限制访问和保留时间。

下一步进入启动链与动态分区，学会让这些镜像在正确位置被正确引导。

## 第三部分：启动链、镜像拆分、AVB 与救砖排障（第 15–20 课）

### 第 15 课 ARM64 完整启动接力：TF-A、OP-TEE、U-Boot 与 Linux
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

- **调试按最远日志定位**：完全无输出可能是供电、启动介质、BootROM/早期固件或串口；TF-A 后停可能安全固件、OP-TEE 或内存参数；U-Boot 停可能引导介质、环境、FIT 或 DTB；kernel 停可能驱动、根文件系统、dm-verity 或模块；`first_stage_init` 停可能 fstab、逻辑分区与 AVB；Zygote 停则查 SELinux、VINTF、服务依赖与 framework。
- 每次改一层后只刷匹配的镜像并记录版本，避免多变量同时改变。

- 为了把分层变成证据，可在串口记录中标注电源/复位、TF-A 打印、OP-TEE 初始化、U-Boot 版本、DTB 模型、kernel command line、init 与 Zygote PID。
- 对照设备树 compatible、memory/reserved-memory、时钟、电源域和串口引脚，确认日志来自目标硬件而不是旧镜像。

若 TF-A/OP-TEE 版本变化，应同时核对安全固件、签名和分区表；若只改 DTB，也要确认 dtbo/vendor_boot 与 kernel 的组合。
任何 bootloader/安全固件替换都先在自有板与官方恢复包验证。

### 第 16 课 Android 13–15 镜像拆分、init_boot 与 dlkm

**一句话：Android 13–15 镜像拆分、init_boot 与 dlkm。**

- Android 13 以后，通用 ramdisk/init 被拆到 `init_boot.img`，生产设备通常需按目标 First API 和设备设计使用 `boot.img`、`init_boot.img`、`vendor_boot.img` 的组合。
- GKI（Generic Kernel Image）使核心内核可由 Google 提供，而厂商通过 `vendor_boot`、`vendor_dlkm` 承载设备特定模块与配置；是否启用 GKI、模块签名和分区布局完全由产品配置决定。

`dlkm` 是可加载内核模块集合，`vendor_dlkm` 通常放 vendor 模块与相关文件，`system_dlkm` 放 system 侧模块；`vendor_boot.img` 可包含 v

endor ramdisk、DTB、bootconfig 等内容，`dtbo.img` 承载设备树 overlay。

`dlkm` 是可加载内核模块集合，`vendor_dlkm` 通常放 vendor 模块与相关文件，`system_dlkm` 放 system 侧模块；`vendor_boot.img` 可包含 v

endor ramdisk、DTB、bootconfig 等内容，`dtbo.img` 承载设备树 overlay。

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

<hr class="ztjh-merge-sep" />

**衔接：动态分区：lpunpack、lpmake 与 super.img**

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

验收：解包后检查每个镜像名、大小、文件系统、SELinux labels、哈希；
用 `lpmake` 重打包但内容不改时，确认 metadata 合理、能刷入、能启动、能读回；再做一次单分区替换测试。
所有验证限定在自有/授权样机，不在生产个人设备上尝试。

### 第 17 课 A/B 槽位、Virtual A/B 与 fastbootd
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

### 第 18 课 AVB、vbmeta、dm-verity 与 rollback_index
**一句话：AVB、vbmeta、dm-verity 与 rollback_index。**

- AVB（Android Verified Boot）用 vbmeta 中的描述符、公钥和签名验证 boot/system/vendor 等镜像完整性；dm-verity 对块设备建立哈希树，发现运行时篡改。 `rollback_index` 用于防回滚，如果旧版本的安全版本号低于设备/熔丝记录，可能无法启动。
- 不同平台对 rollback index 的存储、升级与熔丝策略不同，写入前必须按官方文档确认，不能为了调试随意改 AVB 或熔丝值。

| 验证层 | 验证什么 | 常见失败现象 |
| :--- | :--- | :--- |
| **Bootloader/AVB** | 引导镜像签名、vbmeta 链与 rollback | 红/黄状态、拒绝启动或进入 recovery |
| **dm-verity** | 只读分区块级完整性 | I/O 错误、分区损坏或 remount 后验证失败 |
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

### 第 19 课 UART（双线异步串口通信） serial、dmesg、pstore 与 ramoops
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

- **串口日志要分阶段**：无任何字符可能是供电、线序、波特率、BootROM 或固件；固定停在某 bootloader 提示查下一阶段镜像；kernel panic 保留完整 oops/调用栈；early userspace 失败要看 first-stage init；SystemUI 循环则需 logcat、SELinux 与系统服务。
- 不要用猜测替换关键证据，也不要上传包含密钥、序列号、客户数据的完整日志到公共渠道。

建议在实验室搭建串口服务器或可靠 USB TTL，确保地线共地、隔离与防静电。

调试时同步记录设备树、内核、U-Boot 与 ramdisk 哈希。

通过串口打断启动进入 U-Boot 命令行的行为可能受安全配置限制；只对自有/授权设备使用，且不得绕过 `secure boot` 或访问未授权生产设备。

- 串口采集脚本应从设备上电前开始并持续到系统稳定，按时间戳保存原始字节，避免终端软件把重复行去重或截断。 日志中包含异常重启时，先核对 pstore/ramoops 是否有上次崩溃、查看 reset reason 与 PD/时钟驱动，再判断是软件 panic、看门狗还是供电抖动。
- 复现实验记录每轮镜像哈希、温度、负载和 SD/eMMC 状态；同一块板连续无日志时也检查电源轨与启动介质，而不是只改软件。 抓到的日志先脱敏再共享，保留原始受控副本用于审计。

### 第 20 课 卡 Logo、循环重启与变砖的五步救砖 SOP

救砖的第一原则是停止盲目重刷。

救砖的第一原则是停止盲目重刷。先固定现场：

设备型号、硬件版本、最后写入的镜像、操作命令、串口完整输出、是否能进 fastboot/下载模式、是否有官方原包和签名恢复工具。 五步 SOP 可概括为“确认目标 → 选择最低风险通道 → 保存日志与哈希 → 恢复

已知良好组合 → 验证并复盘”。

五步 SOP 可概括为“确认目标 → 选择最低风险通道 → 保存日志与哈希 → 恢复已知良好组合 → 验证并复盘”。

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

- **为救砖演练准备一张不可变清单**：设备序列与板卡版本、允许使用的恢复模式、官方原包路径与哈希、串口参数、电源适配器、USB 线、可用槽位/分区备份、联系人以及禁止动作（例如禁止写 efuse、禁止 `fastboot -w`、禁止刷未知 Loader）。
- 操作时一人执行一人核对命令与目标序列，任何输出 “waiting for device” 时先确认状态而不是盲目重复。 恢复后若发现 SN/MAC、校准数据或安全状态异常，应停止入库并走返修，不以“能开机”判定成功。

<hr class="ztjh-merge-sep" />
