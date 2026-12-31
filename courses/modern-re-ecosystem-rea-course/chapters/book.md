# 现代多形态软件分析、固件审计与 AI 辅助逆向工作流（含 REA / Electron / .NET / Wasm）


> **合法与防御边界声明**：本课程覆盖 2026 年市场上除传统 C/C++ 原生软件之外的全部主流软件形态（.NET / Java / Electron / Python 打包 / WebAssembly / 嵌入式固件 / 二进制差分 / Fuzzing 防线）以及开源 AI 辅助工作流 **REA（`https://github.com/morluto/rea`）**。所有技术与命令**严格用于自有软件/固件发版验收、授权安全审计、遗留系统合规兼容、线上崩溃复盘与蓝队防御取证**，严禁用于破解商业软件、绕过 DRM 或未经授权分析攻击第三方产品！

## 阶段一：现代主流托管与跨端打包软件分析（第 1–6 课）

### 第 1 课 市场全景：为什么现实中 70% 的桌面与企业软件不是纯 C/C++？ `【核心必学】`
- **大白话类比**：除 C/C++ 原生程序外，企业常见桌面软件还包括：企业内部办公软件大量是 **C# (.NET)** 或 **Java**，现代跨平台桌面软件（如编辑器、聊天软件、客户端工具）大量是 **Electron（套壳 Chromium + Node.js）**，数据/AI 工具大量用 **Python（PyInstaller）** 打包，浏览器重计算模块则用 **WebAssembly（`.wasm`）**。
- **学完本阶段的最大职场红利**：不同软件形态对应的工具完全不同——拿反汇编器去硬啃一个 `.NET` 程序或 `Electron` 安装包等于拿铁锤绣花！先精准认清目标形态，分析与自检效率能直接提升十倍。
- **常见避坑**：看任何桌面软件的第一步，永远先看它目录里躺着哪些核心运行库——看到 `electron.asar` / `resources/app.asar` 就是 Electron；看到 `System.Private.CoreLib.dll` / `.NET` 元数据就是托管程序集；看到 `python3xx.dll` / `PYZ` 就是 Python 打包产物。

### 第 2 课 .NET / C# 托管程序集（IL 字节码）分析与安全加固 `【核心必学】`
- **大白话类比**：微软的 C# / .NET 软件默认编译成的是 **IL（Intermediate Language 中间语言）字节码**，装在标准的 Windows PE 外壳里，并且附带了极为完整的类名、方法名与类型元数据表（有点像 Android 的 DEX）。
- **主流合法分析工具与新形态对比**：
  - **传统托管 .NET（Framework / .NET 6–9）**：开源免费的 **ILSpy**（或社区维护的 dnSpyEx）可以直接把**你自己编译的** C# `.dll` / `.exe` 还原成几乎一模一样的 C# 代码，极其适合做自有项目依赖排障与发版自检；
  - **`.NET NativeAOT` 新形态**：近年越来越多桌面/云原生 .NET 服务启用 NativeAOT 直接编译成纯原生机器码（PE/ELF），体积更小、启动更快，此时就回归原生二进制分析路径（如 Ghidra）。
- **正向加固底线**：写 C# 桌面客户端给客户分发时，**绝不能在 `App.config` 或代码里写死 SQL Server 数据库密码或云端管理员密钥**！数据库与核心鉴权必须经过受控后端 Web API 中转。
- **常见避坑**：不要迷信买个商业 .NET 混淆器就能把本地密钥藏住——对业务敏感逻辑和凭据来说，**云端 API 化 + 短期用户令牌**才是唯一治本之道。

### 第 3 课 Java `.jar` / `.class` 与 JVM 字节码透视 `【核心必学】`
- **大白话类比**：`.jar` 文件本质同样是 ZIP 压缩包，里面装满了 `.class` 字节码和 `META-INF/MANIFEST.MF`。遇到线上依赖冲突（“到底加载了哪个版本的类？”）或第三方开源 Jar 疑难 Bug，不用猜，直接用 JDK 官方自带工具看透它！
- **JDK 官方零安装标配命令（用于你自己的构建产物）**：
```bash
# 1. 列出自有 Jar 包内全部文件与目录结构
jar tf target/my-app.jar | head -n 30
# 2. 用官方 javap 反汇编指定类的字节码指令与常量池
javap -c -p -v com/example/OrderService.class | head -n 45
```
- **开源主流反编译工具**：**CFR**、**Fernflower / Vineflower**（IntelliJ IDEA 内置的就是 Fernflower 引擎）。
- **常见避坑**：检查自家 Spring Boot 可执行 Fat Jar 发版包时，务必确认 `BOOT-INF/classes/` 下**没有不小心打入本地 `application-local.yml` 里的测试数据库密码或私钥文件**。

### 第 4 课 Electron 桌面应用与 ASAR 包分析及安全加固 `【核心必学】`
- **大白话类比**：**Electron** 把一个完整浏览器（Chromium）和一个 Node.js 后端塞进了一个桌面安装包里，前端代码通常打包成 **`resources/app.asar`** 归档文件（ASAR 本质是不加密的顺序拼装归档，类似 tar）。
- **Electron 开发与安全审计必查 4 大生死开关**（对照官方 Electron Security Checklist）：
  1. **`contextIsolation: true`**（必须开启！隔离网页脚本与预加载脚本上下文）；
  2. **`nodeIntegration: false`**（必须关闭！严禁让渲染进程里的网页 JS 直接调 `require('child_process')` 执行系统命令）；
  3. **`sandbox: true`**（开启 Chromium 进程级沙箱）；
  4. **严格限制 IPC 与外链跳转**：主进程收到的 IPC 消息必须严格校验参数，绝不把任意外部 URL 直接丢给 `shell.openExternal()`（防恶意协议拉起本地程序）。
- **常见避坑**：开发 Electron 应用发版前，务必检查 `app.asar` 里有没有残留 `.map` SourceMap 文件、开发期开启的 `webSecurity: false` 或明文后端密钥。

### 第 5 课 Python（PyInstaller / Nuitka）与 Node.js 打包形态真相 `【核心必学】`
- **大白话类比**：很多新手用 `PyInstaller --onefile` 把自己的 Python 脚本打成一个 `.exe` 后长舒一口气：“太好了，别人看不到我的源码和 API Key 了！”——**大错特错！**
- **真相拆解**：
  - **PyInstaller** 只是把 Python 解释器、第三方库和你编译后的 **`.pyc` 字节码** 塞进一个自解压外盒里，运行时原封不动解压到临时目录执行——它根本**不是加密工具**。
  - **Nuitka / Cython** 则会把 Python 转译为 C 再编译成原生二进制机器码，显著提升性能与阅读门槛，但依然遵循“客户端不可存核心机密”铁律。
- **常见避坑**：如果你用 Python 写了一个需要调用大模型 API（如 OpenAI/DeepSeek/Gemini Key）的桌面小工具发给别人用，**绝对不能把你自己的 API Key 写死在 Python 代码里打包分发**！正确架构是要么让用户填自己的 Key，要么搭一层你自己的后端代理做账号鉴权与限额计费。

### 第 6 课 WebAssembly（`.wasm`）与前端生产包合规自检 `【核心必学】`
- **大白话类比**：**WebAssembly（`.wasm`）** 是现代浏览器与边缘计算平台的通用二进制指令格式——C / C++ / Rust 可以编译成 `.wasm` 在网页里跑出接近原生的速度（常用于音视频剪辑、CAD 渲染、图像算法）。
- **合法透视你自己的 `.wasm` 模块**：使用开源官方 **WABT（WebAssembly Binary Toolkit）** 中的 `wasm2wat` 工具，可以把二进制 `.wasm` 一对一转成人类可读的文本汇编格式 `.wat`（S-表达式结构，清晰规整）。
- **前端发布必查 3 件事**：① 生产环境静态 CDN 绝不公开发布 `.js.map` SourceMap（仅上传至私有 Sentry 平台用于报错还原）；② 检查打包产物中无 `VITE_*` / `NEXT_PUBLIC_*` 误暴露的后端私有密钥；③ 不把前端 `.wasm` 当作权限校验或 DRM 保险箱。
- **常见避坑**：记住前端安全黄金法则——**只要发到了用户浏览器里的任何文件（JS / CSS / JSON / `.wasm`），在安全模型上都等于 100% 公开透明**。

## 阶段二：嵌入式/IoT 固件审计与跨架构模拟（第 7–12 课）

### 第 7 课 嵌入式与 IoT 固件镜像全景：路由器/摄像头/车机里面装了什么？ `【核心必学】`
- **大白话类比**：一台智能摄像头、家用路由器或工业网关的固件升级包（`.bin` / `.img`），本质上是将多个分区镜像打包在一起的文件：
  1. **Bootloader（如 U-Boot）**：开机点火器，负责初始化芯片并启动内核；
  2. **Linux 内核（zImage / uImage）**：迷你操作系统大脑；
  3. **只读根文件系统（常见 SquashFS / JFFS2 / UBIFS）**：装满了 `/etc/` 配置、Web 管理后台代码、BusyBox 工具集和业务守护进程。
- **岗位价值**：智能汽车、无人机、扫地机器人、智能家居与医疗器械厂商对 **IoT 固件安全与合规审计工程师** 需求极高，且高度依赖对固件文件系统结构的扎实理解。
- **常见避坑**：固件里最常见的 CPU 架构不再是 x86，而是 **ARM（32/64 位）、MIPS（含大小端 MIPSEL/MIPSEB）和 RISC-V**——前门课打好的大小端与 ELF 基础在这里立刻派上大用场。

### 第 8 课 主流固件解剖工具：`binwalk` 与新一代 `Unblob` 原理（自有/开源固件） `【核心必学】`
- **大白话类比**：面对一个几十 MB、没有扩展名提示的完整嵌入式固件镜像 `.bin`，怎么找到里面哪一段偏移是压缩内核、哪一段偏移是 SquashFS 文件系统？
  - **`binwalk`**：经典开源固件扫描器，按魔数字节签名逐字节扫过整份镜像，标出每一段嵌入组件的精确偏移并按需提取；
  - **`Unblob`**（ONEKEY 开源的新一代引擎）：用 Python/Rust 重构，支持递归精准提取几十种文件系统与压缩归档，抗畸形嵌套能力更强，已成为近年固件审计新宠。
- **自有固件构建验收常用只读命令（Linux 环境）**：
```bash
# 仅扫描自有构建出的固件镜像结构分布与熵值（不执行任何文件）
binwalk -E my_device_firmware.bin
binwalk my_device_firmware.bin
```
- **常见避坑**：提取任何非完全受控的固件文件系统时，同样严防符号链接指向宿主机根目录或超大解压炸弹，务必在隔离的 Linux 虚拟机/容器目录内操作。

### 第 9 课 嵌入式固件发版前必查 6 大安全隐患清单 `【核心必学】`
- 如果你负责审查自家硬件产品的出厂固件或 OTA 升级包，这 6 项查一遍能直接挡住 90% 的硬件召回级安全事故：
  1. **硬编码默认/后门账号**：检查 `/etc/shadow`、`/etc/passwd` 与启动脚本是否存在全设备共用的明文 Root 密码；
  2. **遗留调试服务**：正式量产固件是否忘了关掉开发期的 `telnetd`、`adb` 或无密码串口 Shell；
  3. **过期高危开源组件**：检查固件里的 `OpenSSL`、`BusyBox`、`dnsmasq`、`dropbear` 版本是否带已知严重 CVE；
  4. **明文云端私钥与证书**：检查 `/etc/` 或二进制里是否硬编码了所有设备共用的一把物联网平台私钥（正确做法应是**一机一密**安全芯片/证书下发）；
  5. **不安全的本地 Web 管理接口**：排查路由器/网关内置 Web 服务是否存在命令注入或明文 HTTP 管理口；
  6. **未签名 OTA 升级机制**：OTA 固件包必须经过非对称数字签名校验通过后才允许刷写进 Flash。

### 第 10 课 无硬件模拟运行概念：QEMU User-Mode 与 Unicorn 引擎 `【进阶精通】`
- **大白话类比**：你手头只有一台普通的 x86-64 电脑，但刚交叉编译出一个给 ARM64 或 MIPS 嵌入式主板跑的 Linux 测试程序，手边又没开发板怎么办？
  - **QEMU User-Mode（`qemu-aarch64-static` / `qemu-mipsel-static`）**：开源跨架构指令翻译器！直接在普通 Linux 电脑上把 ARM64 机器码实时翻译成 x86 指令并转发系统调用，零硬件就能跑通自有嵌入式程序的自动化单元测试。
  - **Unicorn Engine**：从 QEMU 剥离出来的纯 CPU 指令级模拟库（支持 Python 调用），常用于安全研究与编译器验证中在无操作系统依赖下独立模拟一段纯计算指令片段。
- **自有交叉编译程序本地安全验证示例**：
```bash
# 在 Ubuntu x86-64 上直接运行你自己交叉编译的 ARM64 演示程序
aarch64-linux-gnu-gcc -static hello_demo.c -o hello_arm64
qemu-aarch64-static ./hello_arm64
```
- **常见避坑**：在 CI 流水线里用 `qemu-*-static` 跑多架构单元测试，是嵌入式和云原生跨平台工程极常用的提效绝招。

### 第 11 课 智能合约字节码（EVM）静态接口分析概念 `【看方向选学】`
- **大白话类比**：以太坊等 EVM 兼容链上部署的智能合约是一段公开的十六进制字节码。每个对外函数名（如 `transfer(address,uint256)`）都会取其 Keccak-256 哈希的前 **4 个字节（函数选择器 Selector，如 `0xa9059cbb`）** 作为入口路由标识。
- **合规分析认知**：离线静态字节码检查器可以通过匹配 4 字节选择器与常见栈指令模式，帮助审计师在不连接任何链或执行合约的前提下，快速推断一份合约大概暴露了哪些接口以及是否包含只读/写状态行为——但注意**纯字节码推断的函数签名存在哈希碰撞和未覆盖分支，永远只能作为“待验证推论”而非绝对源码事实**！
- **常见避坑**：本课仅作技术科普与开源合约审计认知；牢记中国内地禁止虚拟货币相关交易炒作，远离一切未经证实的链上高息噱头！

### 第 12 课 交互实验室：多形态目标分析路由决策器（传统工具 × REA 对照） `【核心必学】`
- **动手提示**：点击下方 8 种市场主流软件与取证目标（Electron / .NET / Java / 固件 / Wasm / Android APK / Linux Core / HAR 归档），对比查看各自的传统主流工具、GitHub REA 对应路由与正向加固要点。
<!-- WIDGET:modern_re_selector -->
- **常见避坑**：遇到新形态目标不要慌，先用这张路由表 10 秒定方向，选对工具事半功倍。

## 阶段三：高级二进制工程与防御前沿主流技术（第 13–18 课）

### 第 13 课 二进制差分对比（Binary Diffing：BinDiff / Diaphora 原理） `【进阶精通】`
- **大白话类比**：两版编译好的软件（比如 `v1.0` 和刚修复完 Bug 的 `v1.1`），哪怕只在源码里改了 1 个 `if` 边界判断，重新编译后成千上万个函数地址全挪了窝，用普通字节 `diff` 根本没法看！**二进制差分（Binary Diffing）** 通过比对两个二进制里所有函数的**控制流图（CFG）拓扑结构、基本块哈希与调用关系**，精准配对出“哪 99.9% 的函数完全没变，究竟是哪 2 个函数发生了实质改动”！
- **两大正规工程用途**：
  1. **发布回归与供应链审计**：确认紧急热修复版本只改了目标函数，没有意外引入无关变更；
  2. **学习公开安全补丁（Patch Analysis）**：在安全公告公开披露某开源组件 CVE 补丁后，蓝队和研发可通过对比补丁前后版本深入理解缺陷成因并检查自家项目是否受影响。
- **主流免费工具**：Google 已正式开源免费的 **BinDiff**（支持对接 Ghidra / IDA / Binary Ninja）以及开源脚本 **Diaphora**。

### 第 14 课 Linux Core Dump 离线崩溃法医与 ELF 静态防护体检 `【核心必学】`
- **大白话类比**：生产服务器不能随便挂调试器暂停业务，但把崩溃瞬间落盘的 **ELF Core Dump** 拉回离线排障机分析，就能把每个线程当时的调用栈、寄存器状态与内存映射还原得一清二楚。
- **离线诊断两大标准动作**：
  1. **静态防护体检**：用开源 `checksec` 或前门课自建的 `projects/binary-app-auditor/auditor.py` 在发版前批量核验 `PIE / NX / Stack Canary / Full RELRO` 是否全绿；
  2. **离线 Core 崩溃还原**：绝不把 Core 里的旧进程号（PID）错当成本机活进程去 attach，始终严格以离线快照只读方式对照独立归档的 `.debug` 符号文件定位源码行号。

### 第 15 课 符号执行、污点分析与程序分析前沿概念（angr / Triton / Z3 科普） `【进阶精通】`
- **大白话类比**：平时测试程序是“代入具体数字 `x = 5` 跑一遍”；而计算机科学里的 **符号执行（Symbolic Execution）** 把输入当成中学代数里的未知数 **`x`**，顺着代码分支一路收集数学不等式（如 `x > 10 && x * 2 == 30`），再把这组方程交给 **SMT 约束求解器（如微软开源 Z3）** 自动反算出满足某条路径条件的合法输入。
- **两大核心概念听懂不懵圈**：
  - **污点分析（Taint Analysis）**：给来自外部不可信入口（如 HTTP 参数、上传文件）的数据贴上红色“污点标签”，追踪它流经几十个函数后有没有未经消毒直接流进危险汇聚点（如 SQL 执行、系统命令）——现代企业高端 SAST/IAST 代码安全扫描器的底层灵魂就是污点分析！
  - **主流学术/开源研究框架认知**：`angr`、`Triton`、`Z3`（常用于形式化验证、编译器优化校验与自动化代码路径分析，计算复杂度受“路径爆炸”限制，工程中多与静态/动态方法混合使用）。
- **常见避坑**：初学阶段不要直接硬啃复杂符号执行框架，先听懂概念、知道它是“代数求解 + 数据流追踪”，面试聊前沿技术视野就能稳稳接住。

### 第 16 课 模糊测试防御左移（Fuzzing：libFuzzer / AFL++ 给自家解析器做压力体检） `【进阶精通】`
- **大白话类比**：你自己写了一个解析图片、JSON 或自定义二进制协议的 C/C++/Rust 模块，手工写 10 条单元测试很难想到畸形越界输入。**覆盖率引导模糊测试（Coverage-Guided Fuzzing）** 就像雇了 10,000 只不知疲倦的测试猴，每秒往**你自己的解析函数**里自动喂几万种变异输入，并盯紧代码覆盖率指标，专挑还没走过的冷门分支猛测，配合 **AddressSanitizer（ASan）** 提前把空指针崩溃和缓冲区越界消灭在上线之前。
- **给自己的 C++ 解析函数跑 10 行官方 `libFuzzer` 防御性测试**：
```cpp
// fuzz_parser.cpp —— 仅用于你自己的解析器模块在 CI 做健壮性自测
#include <cstddef>
#include <cstdint>
extern "C" int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
    // 调用你自己写的解析函数，例如 my_parse_header(data, size);
    (void)data; (void)size;
    return 0;
}
// 编译运行：clang++ -g -O1 -fsanitize=fuzzer,address fuzz_parser.cpp -o fuzz_parser && ./fuzz_parser -max_total_time=30
```
- **常见避坑**：Google OSS-Fuzz 每年替全球开源基础库提前拦截数以万计的潜在崩溃缺陷——在简历里写上“为自家 C/C++/Rust 解析模块引入 `libFuzzer + ASan` 持续健壮性测试”，是极受大厂研发与安全团队欢迎的硬核加分项！

### 第 17 课 浏览器与历史网络归档（HAR）被动合规审计 `【核心必学】`
- **大白话类比**：做前端或接口排障时，经常在浏览器 DevTools Network 面板右键 **`Save all as HAR with content`** 导出 `.har` 归档文件。它是一个结构化 JSON，完整记录了当时每一个 HTTP 请求头、响应体与耗时瀑布图。
- **使用 `.har` 文件的绝对安全红线**：
  - `.har` 文件里原封不动躺着你当时的 **登录 `Cookie`、`Authorization: Bearer ...` 令牌和表单提交内容**。
  - **绝对禁止**直接把未脱敏的 `.har` 文件发到公开群聊、GitHub Issue 或陌生网盘！分析与归档前必须用脚本一键清洗其中的凭据头，且离线分析 `.har` 时绝不自动重新请求里面的历史 URL。

### 第 18 课 多形态产品发版前的统一安全验收矩阵 `【核心必学】`
- 汇总桌面原生、托管 .NET/Java、Electron/Web、移动 App 与嵌入式固件五大产线，统一记住四条通用发版底线：
  1. **产物清白**：无 `.env` / `.map` / `.keystore` / 测试账号 / 调试开关残留；
  2. **依赖可溯**：生成 SBOM 并完成已知高危 CVE 扫描；
  3. **签名与符号双闭环**：正式包必签名，对应调试符号（PDB / `.debug` / `mapping.txt` / `.dSYM`）必自动私有归档；
  4. **核心信任归后端**：一切付费、权限、配额与敏感密钥绝不交由客户端本地兜底。

## 阶段四：AI 辅助逆向与 GitHub 开源 REA (`morluto/rea`) 实战工作流（第 19–24 课）

### 第 19 课 2026 前沿范式：为什么“AI 瞎猜”害死人，而“证据驱动 AI 协同”效率翻十倍？ `【核心必学】`
- **大白话类比**：如果你把一个陌生二进制文件名丢给普通聊天 AI 问“这个软件底层怎么写的？”，AI 只会凭印象一本正经地胡说八道（幻觉）。而现代 **证据驱动（Evidence-Driven）AI 辅助分析** 把分工彻底理顺：
  - **确定性底层引擎负责取证**：Ghidra / `readelf` / `aapt2` / `binwalk` / JS-AST 解析器在**你自己的本地电脑**上跑出客观精确的函数列表、符号、字符串、控制流图与配置文件；
  - **AI Agent 负责归纳、关联与写报告**：只基于工具返回的真实 Evidence 梳理架构脉络、比对两版差异、定位遗留模块职责，并明确标出“哪里已经实证、哪里是合理推论、哪里依然未知”！
- **常见避坑**：普通开源项目如果**手头已经有完整源代码**，直接用常规代码检索工具读源码最快，根本不需要绕远路启动二进制分析引擎！只有面对编译产物验收、遗留无源码模块兼容或蓝队取证时，才启用二进制分析工作流。

### 第 20 课 认识 GitHub 热门开源项目 REA（Reverse Engineer Anything） `【核心必学】`
- **大白话类比**：以前做多形态分析，分析桌面原生要切 Ghidra、分析 Electron 要解 ASAR、分析 Android 要开 JADX、分析固件要跑 Binwalk，人和 AI 都在十几个窗口之间切来切去。GitHub 开源项目 **REA（`https://github.com/morluto/rea`）** 把这些能力封装成了一套统一的 **本地 CLI + MCP（Model Context Protocol）服务端**，让主流 AI 编程助手（如 Claude Code、Codex、Cursor、Windsurf、Antigravity、Gemini CLI、VS Code 等）可以直接按标准协议调用本地分析工具。
- **REA 的 4 个核心亮点**（基于公开仓库与官方 Skill 文档核验，版本细节请以 GitHub 仓库最新 README 为准）：
  1. **100% 本地运行**：分析引擎跑在你本机，待分析二进制与包体不上传第三方云端；
  2. **多目标统一路由**：覆盖原生二进制（对接本机已有 Ghidra / IDA MCP / Hopper）、托管 .NET 程序集、Electron/ASAR/JavaScript、Android APK（配合本机 JADX/Java）、ZIP/IPA/DMG 归档、嵌入式固件（配合 Linux 本机 Binwalk/Unblob）、Linux Core Dump、HAR 归档与 EVM 字节码；
  3. **结构化 Evidence 机制**：每步返回带编号的证据记录、关系图谱、局限性与未知项，大幅抑制 AI 幻觉；
  4. **严格不乱装环境**：REA 的 `setup` 只做 MCP 接入配置，**不会擅自替你安装或升级 Node.js、Java、Ghidra、IDA、JADX 或 Binwalk**，底层引擎按需由你自己从官网合法安装。
- **常见避坑**：安装任何开源 MCP / CLI 工具前，务必先核对官方仓库地址（`https://github.com/morluto/rea`）与最新文档，并牢记 **REA 同样只用于分析你自己拥有的软件产物、合法开源/授权目标与合规隔离实验样本**。

### 第 21 课 REA 环境诊断与安全接入流程（先 `doctor` → 再 `--dry-run` 审批） `【核心必学】`
- **大白话类比**：老运维修改系统配置从不闭着眼睛直接覆盖，永远遵循 **“只读体检 → 预览变更计划 → 人工确认执行 → 重启验证”** 四步安全流！
- **标准接入命令参考**（将 `<client>` 替换为你的实际客户端 ID，如 `antigravity` / `cursor` / `claude_code` / `codex` / `vscode`；以官方最新版本说明为准）：
```bash
# 第 1 步：只读诊断当前环境与 MCP 注册状态（不改任何文件！）
npx -y rea-agents@latest doctor --client antigravity --json

# 第 2 步：预演配置修改计划（查看将改动的路径与备份方案，确认无误再落盘）
npx -y rea-agents@latest setup --client antigravity --dry-run --json

# 第 3 步：人工审查通过后再执行正式注册，随后重启客户端使 MCP 工具列表生效
npx -y rea-agents@latest setup --client antigravity --yes
```
- **常见避坑**：记住一个常见误解——只安装 REA 的 Skill 说明文档，并不会自动注册 MCP 服务或装好 Ghidra/JADX！不同任务按需准备对应底座即可（例如分析自己的 Electron / JS 项目，甚至不需要安装 Ghidra 或 Java）。

### 第 22 课 REA 零门槛独立 CLI 实战与多引擎路由法则 `【核心必学】`
- **最小可用闭环（零 MCP 配置，直接体验）**：如果你想先对自己本地写好的一个 JavaScript / Electron 打包目录（或 `app.asar`）做一次结构化静态体检，直接跑独立 CLI 即可拿到完整 JSON Evidence：
```bash
# 仅指向你自己的本地测试应用绝对路径，无需预先注册 MCP 或安装原生反编译引擎
npx -y rea-agents@latest analyze-javascript-application /absolute/path/to/your-own-app --json
```
- **不同合法目标在 REA 里的标准路由思路**：
  - **自有 Electron / ASAR / JS 目录** → `analyze_javascript_application`；
  - **自有 ZIP / APK / IPA 成员清点** → `open_binary` + `inspect_artifact`；
  - **自有 Android APK 代码与引用审查** → `inspect_android_package`（需本机 JADX/Java）；
  - **自有 .NET 托管程序集** → `inspect_managed_artifact`；
  - **自有嵌入式固件镜像** → `inspect_firmware_regions`（Linux + 本机 Binwalk/Unblob）；
  - **自有 Linux ELF 离线安全布局** → `inspect_binary_layout`；
  - **自有 Linux x86-64 崩溃 Core Dump** → `inspect_recorded_crash`；
  - **自有编译的 C/C++/Rust 原生二进制** → `open_binary`（对接本机合法 Ghidra / IDA MCP）→ `binary_overview` / `analyze_function`，分析完毕及时 `close_binary` 释放会话。
- **常见避坑**：如果你同时对接了本机合法 IDA MCP，记得向 `open_binary` 传入**原始二进制文件**而非 `.idb`/`.i64` 数据库，并注意区分“只读静态证据”与“运行时动态观测”。

### 第 23 课 用好 AI 辅助分析的最高心法：三层证据账本（观察 / 推论 / 未知） `【进阶精通】`
- **大白话类比**：AI 写总结最容易犯的毛病，就是把“我猜这个函数大概在算加密”写得像“我亲眼看到它在运行 AES-256”。专业工程师使用 REA 或任何 AI 分析助手时，必须强制要求输出**三层清晰分层账本**：
  1. **直接观察（Observed Facts）**：附带精确文件偏移、函数地址、命令输出或 Evidence ID，100% 可复现核对；
  2. **合理推论（Inferences）**：基于观察做出的工程推断，明确标明推理依据与置信度；
  3. **覆盖边界与未知项（Unknowns & Limitations）**：诚实列出哪些混淆区段、动态下发逻辑或未触达分支在静态层面无法证实，绝不把静态读取吹成“已验证运行时行为”！
- **常见避坑**：这套“观察 / 推论 / 未知”写作框架不仅适用于 REA 分析报告，拿去写**蓝队应急响应报告、线上故障复盘（Postmortem）和架构设计评审**同样降维打击！

### 第 24 课 毕业总演练：用 REA 与本地工具对你自己的构建产物完成一份证据驱动审计报告 `【求职考证】`
- **动手闭环清单（100% 针对你自己的开源或本地演示工程）**：
  1. 选一个你自己的本地打包产物（如 Electron/JS 打包目录、Android Release APK 或 C/C++ 编译的 ELF/PE）；
  2. 先用 `projects/binary-app-auditor/auditor.py` 跑出基础魔数、哈希、熵值与合规体检底稿；
  3. 若本机装有 Node.js，用 `npx -y rea-agents@latest analyze-javascript-application <你自己的本地JS目录> --json`（或按需 `doctor` 诊断后结合 Ghidra）获取结构化模块图谱与 Evidence；
  4. 严格按第 23 课的“**直接观察（含 Evidence 依据） / 合理推论 / 局限与未知 / 加固整改清单**”四段式格式，写出你的第一份现代 AI 协同安全审计报告！

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：用 REA 本地 CLI 分析自建 JavaScript/Electron 样本，并把工具、人工与未知结论写入可校验的哈希链证据账本。

**Lv1｜零基础最小版（10 分钟跑通）**

最低版本：`Node.js 22.23.4+`（或 `24.22.1+` / `26.12.1+`，以 `rea-agents` engines 为准）、`Python 3.12+`（通过 `npx` 调用官方 `rea-agents`，以 GitHub `morluto/rea` 最新说明为准）；全程只分析自建本地样本。

建目录（exact 命令）：

```bash
mkdir -p rea-audit-case/{samples/own-electron,evidence,scripts,templates,reports}
cd rea-audit-case
```

完整代码 `run_local_audit.sh`：创建自有 JS 样本，运行只读 `doctor` 与分析 CLI，留 hash 与原始 JSON。

```bash
#!/usr/bin/env bash
set -euo pipefail

root="$PWD"
mkdir -p "$root/samples/own-electron" "$root/evidence"
cat > "$root/samples/own-electron/package.json" <<'JSON'
{"name":"own-lab-app","version":"1.0.0","private":true,"type":"commonjs"}
JSON
cat > "$root/samples/own-electron/main.js" <<'JS'
const path = require("node:path");
function greet(name) {
  return `hello ${name} from ${path.basename(process.cwd())}`;
}
console.log(greet("own-lab"));
JS

node --version > "$root/evidence/node-version.txt"
# 记录样本和工具版本哈希，后续结论才能回指同一输入
sha256sum "$root/samples/own-electron/package.json" \
  "$root/samples/own-electron/main.js" > "$root/evidence/samples.sha256"

# doctor 只读诊断；stderr 单独留档，防止日志污染 JSON
npx -y rea-agents@latest doctor --client codex --json \
  > "$root/evidence/doctor.json" \
  2> "$root/evidence/doctor.stderr.log"

target="$(cd "$root/samples/own-electron" && pwd)"
npx -y rea-agents@latest analyze-javascript-application "$target" --json \
  > "$root/evidence/analyze.json" \
  2> "$root/evidence/analyze.stderr.log"

python3 - "$root/evidence" <<'PY'
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
for name in ("doctor.json", "analyze.json"):
    data = json.loads((root / name).read_text(encoding="utf-8"))
    print(f"{name}=valid type={type(data).__name__}")
print("samples=2 hashes=recorded boundary=own-local")
PY
```

运行命令与预期输出：

```bash
chmod +x run_local_audit.sh && bash run_local_audit.sh
```

```text
doctor.json=valid type=dict
analyze.json=valid type=dict
samples=2 hashes=recorded boundary=own-local
```

真实报错：CLI 的提示日志混入 stdout 时 Python 会报 `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)`。修法：保留 `--json` 输出并把 stderr 重定向到独立日志，再让解析脚本只读取 JSON 文件。

**Lv2｜进阶升级（正规大厂目录结构）**

```text
rea-audit-case/
├── samples/own-electron/        # 自建 JS/Electron 样本
├── evidence/doctor.json         # REA 只读环境诊断
├── evidence/analyze.json        # 本地分析原始证据
├── evidence/evidence.sqlite     # 哈希链证据账本
├── scripts/run_local_audit.sh   # npx 只读调用
├── scripts/append_claims.py     # 参数化入库与链校验
├── templates/claims.json        # 观察/推论/未知模板
└── reports/audit.md             # 证据驱动结论
```

关键增量 `append_claims.py`：从实际样本重算 SHA-256，参数化写入 SQLite，并用前一行哈希串成防篡改链。

```python
from hashlib import sha256
from pathlib import Path
import json, sqlite3, sys

ALLOWED = {"observation", "inference", "unknown"}
def chain_hash(prev: str, fields: list[str]) -> str:
    raw = json.dumps([prev, *fields], ensure_ascii=False, separators=(",", ":"))
    return sha256(raw.encode("utf-8")).hexdigest()
def main() -> None:
    db_path, artifact, claims_path = sys.argv[1:4]
    digest = sha256(Path(artifact).read_bytes()).hexdigest()  # 从样本现场重算，不信任声明值
    claims = json.loads(Path(claims_path).read_text(encoding="utf-8"))
    with sqlite3.connect(db_path) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS evidence (
            id INTEGER PRIMARY KEY AUTOINCREMENT, artifact_sha256 TEXT,
            engine TEXT, version TEXT, claim_type TEXT, claim TEXT,
            evidence_ref TEXT, prev_hash TEXT, row_hash TEXT)""")
        last = con.execute("SELECT row_hash FROM evidence ORDER BY id DESC LIMIT 1").fetchone()
        prev = last[0] if last else "0" * 64  # 首行用全零前序，后续绑定上一行摘要
        for item in claims:
            if item["claim_type"] not in ALLOWED:
                raise SystemExit("invalid claim_type")
            fields = [digest, item["engine"], item["version"],
                      item["claim_type"], item["claim"], item["evidence_ref"]]
            row = chain_hash(prev, fields)
            con.execute("""INSERT INTO evidence(
                artifact_sha256, engine, version, claim_type, claim,
                evidence_ref, prev_hash, row_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""", [*fields, prev, row])
            prev = row
        rows = con.execute(
            "SELECT artifact_sha256, engine, version, claim_type, claim, "
            "evidence_ref, prev_hash, row_hash FROM evidence ORDER BY id").fetchall()
        counts = dict(con.execute(
            "SELECT claim_type, COUNT(*) FROM evidence GROUP BY claim_type"))
    for index, row in enumerate(rows):
        expected_prev = rows[index - 1][7] if index else "0" * 64
        assert row[6] == expected_prev and row[7] == chain_hash(row[6], list(row[:6]))  # 同时验链与内容
    print(f"rows={sum(counts.values())} "
        f"observation={counts.get('observation', 0)} "
        f"inference={counts.get('inference', 0)} "
        f"unknown={counts.get('unknown', 0)} chain=valid"
    )
if __name__ == "__main__":
    main()
```

创建三条声明并入库：

```bash
cat > templates/claims.json <<'JSON'
[
  {"engine":"rea","version":"latest","claim_type":"observation","claim":"package name is own-lab-app","evidence_ref":"analyze.json"},
  {"engine":"manual","version":"sha256sum","claim_type":"inference","claim":"sample is local JavaScript only","evidence_ref":"samples.sha256"},
  {"engine":"human","version":"review-1","claim_type":"unknown","claim":"runtime behavior was not observed","evidence_ref":"doctor.json"}
]
JSON
python scripts/append_claims.py evidence/evidence.sqlite \
  samples/own-electron/main.js templates/claims.json
```

```text
rows=3 observation=1 inference=1 unknown=1 chain=valid
```

**Lv3｜准上线加固（Production Readiness Gate）**

- **样本与秘密隔离**：仅分析自己的构建物或书面授权样本；`.env`、密钥、客户数据不送 CLI/MCP，源码与证据中扫描真实密钥，AI 结论不替代签名或法律判断。
- **可观测与追踪**：每个命令记录工具版本、样本 SHA-256、时间、退出码、stderr 与证据引用；日志隐藏绝对主目录、用户名、令牌和私有仓库地址。
- **稳定性与时限**：CLI/引擎调用设超时和文件数/大小上限；全本地执行、按需关闭网络，失败保留原始 stderr 与哈希，重复运行写新批次不覆盖旧证据。
- **安全与授权边界**：不绕过授权、防篡改、DRM 或商业保护；`--dry-run` 审批前不落盘配置，MCP 只注册可信客户端，分析后关闭二进制会话。
- **CI 与回滚**：固定 `rea-agents` 版本与 JSON schema，用合成样本验证观察/推论/未知字段；版本升级失败回退旧 CLI 并保持证据账本向后兼容。
- **验收**：①每个结论含哈希、命令、版本和证据定位，至少 2 种工具互证关键事实；②故意篡改账本一行后链校验失败，恢复后 3 条记录链 100% 有效。
- **简历**：示例写法（按证据账本替换数值）：完成 7 种文件形态证据审计，交叉核验 28 项结论，产出 16 条加固建议与可复现脚本，证据链异常为 0。

## 附录与自测

### 附录 A：官方权威文档与开源项目入口
- REA（Reverse Engineer Anything）GitHub 官方仓库：`https://github.com/morluto/rea`
- ILSpy（开源免费 .NET 程序集浏览器与反编译器）：`https://github.com/icsharpcode/ILSpy`
- Electron 官方安全检查清单（Security Checklist）：`https://www.electronjs.org/docs/latest/tutorial/security`
- Unblob（新一代开源固件提取引擎）：`https://unblob.org/`
- Google BinDiff（开源二进制差分对比工具）：`https://github.com/google/bindiff`
- WABT（WebAssembly 官方二进制工具链 `wasm2wat`）：`https://github.com/WebAssembly/wabt`

### 附录 C：可运行阶梯实验与验收指南（含失败路径）

> **合规红线（置顶）：仅限自有资产、明确书面授权的目标、防御审计与合法靶场。严禁破解商业授权 / 制作外挂 / 未授权渗透 / 绕过 DRM。** 本附录不读任何外部二进制，只对「字节串现场构造的迷你样本」做标准库演示，属防御分析方法教学。

#### C1 诚实证据边界声明

- 本附录的 Python 标准库脚本（魔数分流 / 香农熵 / ZIP-Slip 拦截）**可在本机 Python 3 直接实跑**；样本都是 `bytes` 现场构造，**未读取任何真实安装包**。
- **未在本机执行 Binwalk / QEMU / IDA / Frida**，**未接任何真实商业样本/固件**。它只演示多格式分流与防御逻辑，不代表「已经会逆向某商业软件」。
- 本课 `prereq_level=进阶`。

#### C2 阶梯实验（4 个递进：魔数分流 → 熵初筛 → Zip-Slip 拦截 → 证据报告清单）

**实验 1（Python 直跑）：多格式魔数识别分流器（未知格式必须回退失败）**

```python
# rea_lab.py — 只用标准库；所有样本 bytes 现场构造，不读外部文件
SAMPLES = {
 "PE(MZ)": b"MZ\x90\x00" + b"\x00"*60,
 "ELF": b"\x7fELF\x02\x01\x01" + b"\x00"*50,
 "Mach-O": b"\xcf\xfa\xed\xfe" + b"\x00"*50,
 "ZIP/APK/JAR": b"PK\x03\x04" + b"\x00"*50,
 "WASM": b"\x00asm\x01\x00\x00\x00" + b"\x00"*30,
 "JavaClass": b"\xca\xfe\xba\xbe" + b"\x00"*40,
 "UNKNOWN": b"hello world" + b"\x00"*20,
}
def guess(b: bytes):
    if b[:2]==b"MZ": return "PE"
    if b[:4]==b"\x7fELF": return "ELF"
    if b[:4] in (b"\xcf\xfa\xed\xfe", b"\xfe\xed\xfa\xcf", b"\xce\xfa\xed\xfe", b"\xfe\xed\xfa\xce"): return "Mach-O"
    if b[:4]==b"PK\x03\x04": return "ZIP/APK/JAR"
    if b[:4]==b"\x00asm": return "WebAssembly"
    if b[:4]==b"\xca\xfe\xba\xbe": return "JavaClass"
    return "UNKNOWN → 回退：问清来源 / 交人工，不硬猜"
for name, b in SAMPLES.items(): print(name, "->", guess(b), "| magic", b[:4].hex())
```

**预期输出**：`PE(MZ) -> PE | magic 4d5a9000`；`ELF -> ELF | 7f454c46`；`Mach-O -> Mach-O | cffaedfe`；`ZIP/APK/JAR -> ZIP/APK/JAR | 504b0304`；`WASM -> WebAssembly | 0061736d`；`JavaClass -> JavaClass | cafebabe`；`UNKNOWN -> UNKNOWN → 回退… | 68656c6c`。
**失败路径**：只信扩展名 `.exe`（改后缀就骗过你）→ 必须看魔数；看到未知就硬猜一个格式 → 应回退「交人工/问来源」；Mach-O 只认一种字节序会漏 32/64 位。

**实验 2（Python 直跑）：香农熵高熵区段初筛（疑似压缩/加密 vs 普通文本）**

```python
import math
from collections import Counter
def entropy(b: bytes) -> float:   # -Σ p·log2 p，0~8
    p=Counter(b); n=len(b)
    return -sum((c/n)*math.log2(c/n) for c in p.values()) if n else 0.0
print("plain entropy: %.2f" % entropy(b"hello world, this is plain text. "*20))  # ~3.8 普通文本
print("高熵 entropy: %.2f" % entropy(bytes(range(256))*4))                       # 8.0 随机=疑似压缩/加密
print("零熵: %.2f" % entropy(b"\x00"*512))                                         # ~0 填充
print("判定: >7.5 疑似压缩/加密；3-7 普通；接近0 填充")
```

**预期输出**：`plain entropy: 3.80`；`高熵 entropy: 8.00`；`零熵: -0.00`（浮点显示为 -0.00 也写作 0.00）。
**失败路径**：把「高熵=一定加密」当实锤 → 压缩数据/图片也高熵，只能**初筛**不能定性；熵按全文件算会被大段零填充稀释 → 要**分块/按区段**算。

**实验 3（Python 直跑）：ZIP/APK 安全解压——Zip-Slip（`../`）拦截失败路径**

```python
import zipfile, io, os
def safe_zip_extract(zf, dest):
    for zi in zf.infolist():
        tgt=os.path.realpath(os.path.join(dest, zi.filename))   # 解析后的真实路径
        if not tgt.startswith(os.path.realpath(dest)+os.sep):
            print("  拦截 Zip-Slip:", zi.filename); continue     # 想写到 dest 外 → 拒
        print("  SAFE:", zi.filename)
buf=io.BytesIO()
with zipfile.ZipFile(buf,"w") as z:
    z.writestr("good.txt","hello"); z.writestr("../../evil.txt","PWNED")   # 恶意路径
buf.seek(0)
with zipfile.ZipFile(buf) as z: safe_zip_extract(z, "/tmp/sandbox_rea_extract")
```

**预期输出**：`SAFE: good.txt` 然后 `拦截 Zip-Slip: ../../evil.txt`。
**失败路径**：直接 `ZipFile.extractall()` → `../../evil.txt` 可以写到解压目录外（覆盖系统文件）；修复：对每个 `infolist().filename` 做 `realpath` 前缀检查/拒绝 `..` 与绝对路径；还有 symlink 攻击、解压炸弹（限制大小）。

**实验 4：证据驱动分析报告清单模板（对应 REA 工作流规范）**

```text
1. 样本 SHA256: ____ (输入文件名/来源/授权状态=自有或书面授权)
2. 工具版本: ____ (名称/版本/命令/CVE 已知?)
3. 原始证据定位: 文件偏移/节区/字符串地址/截图 hash
4. 观察到的事实(实锤): ____  (只写原始输出可复现)
5. 推断(待验证): ____  (标注置信度与依据；不能写成实锤)
6. 待验证项: ____  (下一步怎么证/证伪，谁负责)
7. 结论: ____ (含局限、时间、复核人)
```

**失败路径**：把「推断」写「实锤」（比如“一定加了 VMP”没证据）；不记 SHA256/工具版本=不可复现；只写结论不留原始证据定位=无法复核。**REA 规范：先证据→后假设→再验证，报告分清 事实 / 推断 / 待验证**。

#### C3 常见翻车排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
|---|---|---|---|
| 把一个 APK 误当 PE | 只按扩展名 | 看前 4 字节魔数 | `PK\x03\x04` → ZIP 系再找 AndroidManifest.xml |
| 未知格式硬猜 | 经验主义 | 十六进制 `XXD` 看魔数 | 回退 UNKNOWN，问来源/交人工 |
| 高熵就喊“加密” | 压缩/图片也高熵 | `entropy()` 分块算 | 仅初筛；再查节区/字符串佐证 |
| 解压后系统文件被覆盖 | Zip-Slip 路径穿越 | 看 `infolist()` 是否有 `../` | realpath 前缀校验+拒 `..`；限大小 |
| 报告结论被问就崩 | 没留原始证据/版本 | 查报告有没有 SHA256/偏移 | 按 4 段模板如实写 事实/推断/待验证 |
| 一分析就被反杀 | 未授权/恶意样本 | 看授权书/隔离环境 | 只能自有资产/书面授权/合法靶场，断网沙箱 |

#### C4 验收自测题（4 题，先答再看）

<details>
<summary>1. 只给扩展名能不能信？PE/ELF/WASM/ZIP 各看什么魔数？</summary>
不能（改后缀就骗过）。看 `b[:2]==b"MZ"`→PE；`b[:4]==b"\x7fELF"`→ELF；`b[:4]==b"\x00asm"`→WASM；`b[:4]==b"PK\x03\x04"`→ZIP/APK/JAR；Mach-O 4 种字节序；未知→回退。实验1输出 4d5a9000/7f454c46/0061736d/504b0304。
</details>

<details>
<summary>2. 香农熵 8.0 说明什么？能直接说“加密”吗？</summary>
高熵（接近8）→ 疑似压缩/加密/随机数据，但压缩图片也是高熵 → **只能初筛**、不能定性；要按区段算（防大段零填充稀释）并结合节区、字符串等证据。
</details>

<details>
<summary>3. Zip-Slip 怎么发生？防护关键是什么？</summary>
恶意 zip 条目名含 `../`（或绝对路径/symlink）→ 解压时写出目标目录之外覆盖系统文件。关键：逐个 `infolist().filename` 做 `realpath` 前缀校验+拒绝 `..` 绝对路径，再限制解压大小。实验3 会打印 `拦截 Zip-Slip: ../../evil.txt`。
</details>

<details>
<summary>4. 一份证据驱动分析报告必须有什么？</summary>
输入 SHA256/授权状态；工具版本；原始证据定位（偏移/节区/哈希）；**事实（实锤）与推断（待验证）分开**；待验证项与下一步；结论局限/时间/复核人。任何“我觉得”都不当实锤。
</details>


#### R3 定向补强 · modern-re-ecosystem-rea-course

##### 反适用边界：什么时候不要用
只有自己或授权样本可使用逆向平台；不要自动上传商业固件、恶意样本或个人文件到不支持隐私约束的在线分析服务。Ghidra、Binary Ninja、IDA、Rizin、radare2、Lief 各有格式/自动化与许可取舍，改用源码和调试符号能解决就不移植整套工作流。AI 反编译器给出的名称与伪代码可能幻觉，必须回到字节、调用和动态行为核对。插件来自未维护仓库时先审供应链，不在分析样本的高权限宿主运行未知脚本，也不把恶意样本提交到会公开分享的服务。

##### 结构图解：可复现分析流水线
```text
┌────────────────────────┐
│ 获取授权样本 → 哈希/隔离│
│          │             │
│          ▼             │
│ 格式识别 → 静态结构图   │
│          │             │
│          ▼             │
│ 动态最小输入 → 行为证据│
│          │             │
│          ▼             │
│ 脚本导出→交叉验证→报告  │
└────────────────────────┘
```

##### 最小实践闭环：一种格式、一个可重跑脚本
选自己的 ELF/PE/Mach-O 小程序，先列目标（识别函数、依赖和配置），再用两套工具交叉检查。把加载、函数识别与可疑条件导出成版本化脚本，只依赖锁定工具；在干净隔离环境重跑，确认哈希、基址和输出。完成证据包括样本与权限、磁盘/内存证据哈希、工具与插件来源、自动命名的手工纠正、静态与动态一致/冲突、误报反例、复现环境以及给防御团队的 IOCs/修复建议。对 AI 解释记录使用了哪些输入与如何逐条验证；没有授权时只解析公开无害格式，不分析第三方闭源软件。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. **分析任何软件先花 30 秒定性“它是哪类打包形态”**：先查是不是 Electron ASAR / .NET IL / Java JAR / PyInstaller / 固件 SquashFS，选对专用工具比拿通用反汇编器硬啃省 90% 时间。
2. **有源码直接读源码，别为了炫技硬上二进制引擎**：REA 和 Ghidra 是用来啃编译产物、对比发布版本差异、做合规验收与蓝队取证的，手头有完整仓库时直接读源码才是最快正路。
3. **分享 `.har` 抓包或 Core Dump 前必做脱敏检查**：`.har` 里全是明文 Cookie 和 Bearer Token，Core Dump 里全是进程内存现场，外发排障前不脱敏等于亲手交出账号钥匙。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 常见问题：开发用 Electron 或 PyInstaller 打包桌面客户端发给客户，忘了关 `nodeIntegration` 或把公司大模型 API Key 直接打包进了 `app.asar` / `.pyc` 里，发布半天就被自动化脚本提取刷爆账单；或者把包含管理员会话 Cookie 的原始 `.har` 文件直接贴进公开 GitHub Issue 求助。排查顺序：① 立刻吊销并轮换已暴露的 API Key 与相关登录会话（强制踢出旧 Session）；② 将核心密钥调用全面迁移到受控后端代理鉴权接口，Electron 立刻收紧 `nodeIntegration: false` + `contextIsolation: true` + `sandbox: true`；③ 删除公开 Issue 中的 `.har` 附件并在 CI 接入静态扫描拦截明文密钥与 `.map` 残留。

### 三、随身工具箱与老手组合口诀
- 托管与 Web 形态工具箱：ILSpy（.NET）+ JDK `javap`/CFR（Java）+ WABT `wasm2wat`（Wasm）
- 固件与差分工具箱：Binwalk / Unblob + QEMU User-Mode + Google BinDiff + `libFuzzer/ASan`
- AI 证据驱动协作引擎：GitHub 开源 **REA（`morluto/rea`）** + 本地合法 Ghidra / JADX

> **组合用法口诀**：先定形态选对刀 → 本地取证留编号 → 观察推论分清楚 → 信任归云防线牢。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`ELF`** | Executable and Linkable Format | Linux / Android 可执行程序与 `.so` 动态库格式 |
| **`APK`** | Android Package | Android 应用安装包（`.apk`） |
| **`MCP`** | Model Context Protocol | 让 AI Agent 统一连接外部工具与数据的开放协议 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`CLI`** | Command Line Interface | 命令行界面：在黑框/终端里敲指令操作电脑或工具 |
| **`Mach-O`** | Mach Object | macOS / iOS 可执行程序与动态库格式 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`Wasm`** | WebAssembly | 浏览器里接近原生速度运行的二进制代码格式 |
| **`SHA256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对下载文件完整性 |
| **`OTA`** | Over-The-Air Update | 空中无线升级：远程给设备推送新固件 |
| **`JDK`** | Java Development Kit | Java 开发工具包（含编译器和运行时） |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`CVE`** | Common Vulnerabilities and Exposures | 全球公开漏洞编号（如 `CVE-2024-xxxx`） |
| **`SBOM`** | Software Bill of Materials | 软件物料清单：列出程序用到的全部第三方依赖和版本 |


### 精通级毕业验收项目与交付标准（现代多形态软件分析、固件审计与 AI 辅助逆向工作流（含 REA / Electron / .NET / Wasm））

- **综合实战任务**：仅在授权样本/自有程序上完成「静态结构梳理 → 动态/流量取证 → 防护加固建议」闭环。核心检验术语：`ELF`、`APK`、`MCP`、`API`。
- **安全与边界红线**：严格遵守授权范围与离线隔离分析，禁作外挂或破解商业软件。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 结论必须有地址、字节、报文或日志证据支撑，区分事实与推断 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 凭工具猜结果就下结论，跳过哈希保全与环境隔离 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
