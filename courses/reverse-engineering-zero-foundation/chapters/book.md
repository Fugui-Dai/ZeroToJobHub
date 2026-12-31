# 逆向工程与二进制原理零基础启蒙：核心名词、编译透视与合法安全边界


> **法律与职业红线（首要前提）**：本课程及后续桌面端/移动端分析课程，**严格面向合法、防御与工程场景**：① 分析本人编写并编译的程序以理解底层原理与排障；② 在严格隔离的断网虚拟机沙箱中做蓝队防御性恶意样本取证与威胁情报提取；③ 对自有或获得明确书面授权的软件与 App 做安全加固与合规审计。**严禁**将任何分析技能用于商业软件破解、绕过付费/会员/DRM、制作游戏外挂、篡改第三方 App 或未经授权分析攻击他人系统。

> **主流学习与开发工具**：**VS Code**（安装 C/C++ 与 Hex Editor 扩展）+ GCC/Clang/MinGW（`file`、`sha256sum`、`strings`、`readelf`、`objdump`）+ 官方开源 **Ghidra** + Compiler Explorer（仅粘贴非涉密教学代码）。下载官方工具后先校验官方公布的 `SHA256`（参数与版本特性以官方最新文档为准）。

## 阶段一：破除误区与合法安全边界（第 1–5 课）

### 学习路线全景图（零基础 → 专业分流）

```text
[第 1 门：零基础启蒙（本课程）]
  进制/大小端 · 编译4阶段 · 五大文件魔数 · 合法边界与隔离实验室
        │
        ├──► [桌面二进制分析与防护 / Windows PE 实验]
        │      (PE/ELF/Mach-O, Ghidra, x64dbg, YARA)
        ├──► [Windows 底层与应急取证 DFIR]
        │      (Sysinternals, Sysmon, Sigma, Volatility 3)
        ├──► [Wireshark 网络抓包与流量取证]
        │      (BPF/Display Filter, TCP/DNS/TLS, tshark)
        └──► [Android App 结构分析与合规审计]
               (APK/DEX/Smali/SO, Manifest, Frida, MASVS)
```

### 第 1 课 什么是逆向工程？大白话讲透“正向开发 vs 逆向分析” `【零基础必修】`

正向开发是照着菜谱（源代码）做出成品（`.exe`/`.apk`/`.elf`）；逆向分析是手里只有成品二进制、没有源码时，通过结构检查、反汇编与受控观察反推它的组成与执行逻辑。

#### 四大正当且高价值的工程与防御用途

| 正当场景 | 核心解决的问题 | 典型产出物 |
| :--- | :--- | :--- |
| 蓝队恶意样本取证与威胁情报 | 在断网沙箱拆解病毒/木马行为，定位外连与驻留 | IOC 失陷指标、YARA/Sigma 检测规则 |
| 线上崩溃排障与性能调优 | 定位闭源驱动崩溃、内存踩踏或 ABI 不兼容 | 崩溃根因报告、符号化堆栈还原 |
| 自有软件与 App 安全加固 | 发现自家成品中残留的硬编码密钥、未混淆逻辑 | OWASP MASVS / 加固编译改造单 |
| 老旧系统与协议兼容维护 | 源码丢失的遗留工厂/企业设备数据迁移与互通 | 合规接口文档与兼容解析器 |

#### 零基础高频起点术语表

| 术语 | 一句话大白话 | 对应生活类比 |
| :--- | :--- | :--- |
| 二进制文件（Binary） | 给计算机而非人类直接阅读的 0/1 字节流 | 封装好的成品家电 |
| 编译器（Compiler） | 把高级语言源码翻译为机器指令的工具 | 工厂流水线模具 |
| 字节码（Bytecode） | 给虚拟机（JVM/ART/Python）执行的中间指令 | 跨国通用半成品图纸 |
| 魔数（Magic Bytes） | 文件最开头标识真实格式的固定字节 | 不可伪造的出厂钢印 |
| 哈希（`SHA256`） | 根据文件内容算出的定长唯一密码学指纹 | 文件的“身份证校验码” |
| 沙箱（Sandbox） | 断网、可回滚的隔离观察环境 | 生物安全负压操作柜 |
| IOC（失陷指标） | 恶意哈希、域名、IP、互斥量、异常路径 | 警方通报的通缉特征 |

### 第 2 课 法律与道德高压线：什么绝对不能碰？ `【零基础必修】`

技术能力本身无善恶，但使用对象决定合法边界。操作前先对照下表核验（涉及具体法律认定请以现行法规及执业律师意见为准）：

| 行为类型 | 本人编写/拥有资产 | 取得明确书面授权 | 他人商业软件/未授权目标 |
| :--- | :--- | :--- | :--- |
| 反编译查看结构与编译产物 | 合法（推荐练习） | 合法（按授权范围） | 越界/高风险 |
| 修改授权/付费校验或去广告 | 合法（自测逻辑漏洞） | 仅限书面指定红队验证 | **严禁**（侵权/刑事风险） |
| 制作外挂、重打包分发、绕过 DRM | 严禁用于破坏公平/侵权 | 严禁 | **严禁** |
| 提取恶意样本特征写防御规则 | 合法（断网隔离） | 合法（SOC/DFIR 职责） | 严禁二次利用或外泄样本 |

安全练习的 3 个合规靶标：① 本人用 C/Python/Kotlin/Swift 编写并编译的小程序（对照源码效率最高）；② 开源社区明确发布用于教学取证的无害样本；③ 具备明确规则与授权的蓝队取证竞赛/内部沙箱样本。

### 第 3 课 逆向与二进制安全领域的常见职业岗位图谱 `【零基础必修】`

| 正规岗位 | 日常核心工作 | 高频合法工具 | 入门作品集建议 |
| :--- | :--- | :--- | :--- |
| 蓝队取证/恶意代码分析（SOC/DFIR） | 样本初筛、行为溯源、产出 IOC 与检测规则 | Ghidra、Sysinternals、Wireshark、YARA、Sigma | 自建模拟样本的静态+动态取证报告 |
| 移动安全加固与合规审计 | 检查自家 App 隐私弹窗前联网、混淆、签名、密钥泄露 | Android Studio、`jadx`、`apksigner`、MobSF | 自建演示 App 的 OWASP MASVS 审计报告 |
| 底层系统研发 / 崩溃排障 | 分析 Crash Dump、编译器优化问题、性能瓶颈 | GDB、LLDB、WinDbg、`addr2line`、`perf` | C/C++ 崩溃现场符号化还原实战记录 |
| 物联网/车联网安全架构 | 固件签名校验、Secure Boot、通信加密审计 | `binwalk`、QEMU、Ghidra、硬件调试规范 | 开源演示固件结构剖析笔记 |

工具界面随版本更新，底层核心始终是**操作系统原理 + 编译原理 + 网络协议 + 安全防御架构**。

### 第 4 课 搭建零风险学习实验室：虚拟机、快照与断网隔离 `【核心必学】`

> **为什么要费事装虚拟机？** 把宿主机想象成你的**家里客厅（放着银行卡、证件和工作文件）**，虚拟机则是**全封闭玻璃防爆实验箱**——分析未知样本前先拍一张“干净快照”并断网，即使样本捣乱也能 3 秒还原，绝不污染真实电脑。

```text
+---------------------------------------------------------------+
| 宿主机（日常办公/网银/个人文件）                                |
|   × 严禁双击未知可执行文件                                     |
|   × 禁用共享文件夹 / 禁用双向剪贴板 / 禁用拖拽                 |
+-------------------------------|-------------------------------+
                                │ 虚拟网络：Host-Only 或断开网卡
                                ▼
+---------------------------------------------------------------+
| 隔离分析虚拟机（Ubuntu Linux / Windows 10-11）                 |
|   ├── 已保存干净快照：clean-base（实验结束立即回滚）            |
|   ├── tools/    官方 Releases 工具（校验 SHA256 后存入）        |
|   └── samples/  只读目录，重命名去掉 .exe 等可执行后缀防误双击   |
+---------------------------------------------------------------+
```

官方工具完整性校验命令：

```bash
# Linux / macOS
sha256sum <下载的工具安装包>
```

```powershell
# Windows PowerShell
Get-FileHash -Path ".\tool_installer.zip" -Algorithm SHA256
```

阶段一至四练习全部基于本人编写的 6–20 行 C 小程序与系统编译器，全程安全可控。

### 第 5 课 零基础学逆向的正确路线：为什么先学“正向编译”，再学“反向阅读”？ `【核心必学】`

不了解变量如何在栈上分配、函数如何传参、编译器如何优化分支，直接打开大型二进制读汇编如同未识字先读古籍。

推荐“正反配对”高效学习法：
1. 写 5–10 行极简 C 代码（如一个 `if`、一个 `for`、一个结构体读取）。
2. 分别以 `-O0 -g`（教学保留结构）和 `-O2 -s`（生产优化剥离符号）编译。
3. 用 `objdump -d -M intel` 并排观察每一行高级代码对应的指令形态。
4. 掌握 20 个常见小模式后，再平滑进入 Ghidra/x64dbg 与跨平台分析课程。

## 阶段二：逆向工程高频名词大白话词典（第 6–12 课）

### 第 6 课 源代码、机器码、汇编语言、字节码：四兄弟一次分清 `【零基础必修】`

```text
执行形态光谱（分析信息保留度由高到低）
[高级源码] ──► [脚本/解释型: JS/Python] ──► [字节码+VM: Java/Kotlin/
  C#] ──► [原生机器码: C/C++/Rust/Go]
(可读性最高) (常见打包形态解包可读) (保留类/方法签名，易反编译) (符
  号常被剥离，门槛较高)
```

| 形态 | 典型后缀/文件 | 执行主体 | 可读性 | 代表语言 |
| :--- | :--- | :--- | :--- | :--- |
| 源代码 | `.c`/`.java`/`.kt`/`.py` | 人类读，编译器/解释器转 | 极高 | 全部高级语言 |
| 字节码 | `.class`/`.dex`/`.pyc`/IL | 虚拟机（JVM/ART/CLR/CPython） | 中 | Java/Kotlin/C#/Python |
| 汇编语言 | `.s`/`.asm` | 汇编器转为机器码 | 较低 | x86-64 / ARM64 指令集 |
| 机器码 | `.exe`/`.elf`/`.so`/Mach-O | 物理 CPU 硬件 | 极低（字节流） | C/C++/Rust/Go/Swift |

### 第 7 课 反汇编（Disassembly）vs 反编译（Decompilation） `【核心必学】`

同一段机器码的两种还原结果直观对照：

```c
// 原始 C 源码（含变量名与注释）
int add_bonus(int base, int extra) {
    // 加上基础分与奖励分
    return base + extra;
}
```

```asm
; 反汇编（objdump）：忠实对应机器码字节，不猜测、不遗漏
push   rbp
mov    rbp, rsp
mov    DWORD PTR [rbp-0x4], edi
mov    DWORD PTR [rbp-0x8], esi
mov    edx, DWORD PTR [rbp-0x4]
mov    eax, DWORD PTR [rbp-0x8]
add    eax, edx
pop    rbp
ret
```

```c
// 反编译伪 C（Ghidra/IDA）：更易阅读，但丢失原注释、原变量名，复杂处可能猜偏
int FUN_00101149(int param_1, int param_2) {
    return param_1 + param_2;
}
```

使用原则：用反编译快速读懂主干逻辑，一旦发现怪异指针强转、可疑边界比较或奇怪常量，立即切回真实汇编核对。

### 第 8 课 静态分析（Static）vs 动态分析（Dynamic） `【核心必学】`

| 对比维度 | 静态分析（Static） | 动态分析（Dynamic） |
| :--- | :--- | :--- |
| 是否运行目标 | **不执行**（安全度最高） | 在隔离沙箱实际运行 |
| 典型工具 | `file`、`strings`、`readelf`、Ghidra、PEStudio | GDB、LLDB、x64dbg、ProcMon、Wireshark |
| 核心优势 | 能看到未触发的隐藏分支、零执行风险 | 跳过繁琐加密推理，直接观测真实行为与内存明文 |
| 典型局限 | 遇到加壳、加密字符串、动态派发时效率低 | 可能遗漏休眠定时或反虚拟机分支 |

分析标准流程：**先静后动、静动结合**。永远先完成只读静态摸底（哈希、格式、字符串、导入能力），再判断是否确需进入隔离沙箱动态观察。

### 第 9 课 CPU 寄存器、内存栈（Stack）与堆（Heap） `【核心必学】`

#### 运行中进程虚拟内存典型布局

```text
高地址  +--------------------------------------+
        | 内核空间（用户态不可直接访问）         |
        +--------------------------------------+
        | 栈 Stack (↓ 向低地址增长)             |  局部变量、函数参数、返回地址（LIFO）
        |        ... 未映射空洞 ...             |
        | 堆 Heap  (↑ 向高地址增长)             |  malloc/new 动态分配的大对象
        +--------------------------------------+
        | .bss  (未初始化全局变量，运行期置零)   |
        | .data (已初始化全局变量，可读可写)     |
        | .rodata (只读字符串/常量表)           |
        | .text (可执行机器指令，只读执行)       |
低地址  +--------------------------------------+
```

#### x86-64 与 ARM64 核心寄存器角色对照表

| 角色 | x86-64 寄存器 | ARM64 寄存器 | 说明 |
| :--- | :--- | :--- | :--- |
| 返回值 | `RAX`（低 32 位 `EAX`） | `X0`（低 32 位 `W0`） | 常用紧随 `call`/`bl` 被判断 |
| 栈指针 | `RSP` | `SP` | 永远指向当前栈顶 |
| 帧指针 | `RBP` | `X29` (`FP`) | 辅助回溯当前栈帧 |
| 指令指针 | `RIP` | `PC`（不可直接写） | 指向当前/下一条指令 |
| 返回地址 | 压在栈顶 `[RSP]` | 存在寄存器 `X30` (`LR`) | 决定函数结束后跳回哪 |

核心概念区分：`0x7ffd1234` 是**地址（快递柜编号）**，而 `[0x7ffd1234]` 是**解引用取值（打开柜门取里面的数据）**。

### 第 10 课 符号表、字符串、导入导出表与控制流图（CFG） `【核心必学】`

| 核心线索 | 它能直接回答什么 | 常用只读命令 | 典型误判 |
| :--- | :--- | :--- | :--- |
| 符号表（`.symtab`/PDB/DWARF） | 函数与变量真实命名、源码行号 | `nm`、`readelf -s` | Release 版常被 `strip`，显示 `FUN_*` 属正常 |
| 字符串（Strings） | 报错文案、URL、路径、日志格式 | `strings -n 5`（Win 加 `-el`） | 漏扫 UTF-16LE 导致误以为“没有中文文案” |
| 导入表（IAT / `.dynsym`） | 程序调用了哪些外部系统能力 | `dumpbin /imports`、`readelf -d` | 单凭出现 `IsDebuggerPresent` 就误判恶意 |
| 控制流图（CFG） | 分支、循环与函数退出路径 | Ghidra Function Graph | 未先识别跳转表导致误读 `switch` 分支 |

### 第 11 课 混淆（Obfuscation）、加壳（Packing）与沙箱（Sandbox） `【核心必学】`

| 技术概念 | 是否改变原功能 | 是否需要运行时解密/解压 | 典型特征 / 熵值区间 |
| :--- | :--- | :--- | :--- |
| 代码混淆（如 R8/ProGuard） | 否（语义等价） | 否 | 类/方法名变为 `a/b/c` 或冗余控制流 |
| 压缩（如 UPX） | 否 | 是（启动时解压） | 体积变小，节区名固定（`UPX0`），熵值常 **7.2–7.8** |
| 加密壳 / 保护器 | 否 | 是（内存解密加载） | 导入表极小、节区异常、熵值常 **7.5–8.0** |
| 常规明文编译代码 | 否 | 否 | `.text` 熵值通常位于 **5.5–6.8** |

**沙箱（Sandbox）**：隔离、断网、带行为监控的受控虚拟环境，用于记录目标启动后的文件、进程、注册表与网络尝试，并在实验后一键回滚。

安全原则：**混淆与加壳只提高静态阅读成本，不能替代服务端鉴权与密钥隔离**。

### 第 12 课 交互实验台：一站式速查逆向名词、魔数与进制大小端 `【零基础必修】`
**一句话：交互实验台：一站式速查逆向名词、魔数与进制大小端。**

在下方离线交互实验台中切换 3 个标签页：检索核心名词（如“反编译”“YARA”）、对照五大文件魔数、输入 `305419896`（`0x12345678`）直观对比大端序与小端序的字节排列差异。

<!-- WIDGET:re_glossary_lab -->

- 逆向名词先建立地图：文件格式看 PE（Windows `.exe/.dll`）、ELF（Linux `.so`/可执行）、Mach-O（macOS/iOS）；观察工具有 `file`、十六进制查看器、`strings`、`readelf`/`objdump`、PE 浏览器；分析概念包括表头、段（section）、符号表、导入/导出函数、重定位、栈/堆、调用约定和编译器优化。
- 魔数是文件开头的标识：PE 常见 `MZ`，ELF 常见 `0x7f 45 4c 46`（`\x7fELF`），Mach-O 有自己的 `MH_MAGIC` 值；仅凭后缀不可靠，先看魔数和结构再决定工具。

- 大小端是字节序：大端把高位放低地址，小端相反；x86/x86_64 通常小端，网络协议/文件格式常使用大端，解析时要按格式文档转换。 反汇编前先确认架构、位数、编译器和优化级别，理解 `call`/返回、寄存器、参数传递和间接调用；看到高熵或陌生段先判断是否压缩/加密/打包，不要直接运行未知样本。
- 以上内容只用于自有软件、授权样本和防御教学，不用于破解授权软件、绕过 DRM 或获取他人数据。 验收产出是一份样本分析笔记：哈希、文件类型、魔数、字节序、导入函数、可疑字符串和结论；错误做法是只凭 `strings` 里一个网址就断定恶意，或把未脱敏的真实样本/许可证密钥上传到公共平台。
## 阶段三：透视程序诞生全过程与五大文件“包装盒”（第 13–17 课）

### 第 13 课 进制直觉：为什么底层世界钟爱十六进制（Hex）？ `【零基础必修】`

1 个十六进制字符恰好对应 **4 位二进制**，1 个字节（8 bit）永远精准对应 **2 位十六进制**（`0x00–0xFF`）。

#### 十六进制 / 二进制 / 十进制速查表

| Dec | Hex | Bin | Dec | Hex | Bin |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 0 | `0x0` | `0000` | 8 | `0x8` | `1000` |
| 1 | `0x1` | `0001` | 9 | `0x9` | `1001` |
| 2 | `0x2` | `0010` | 10 | `0xA` | `1010` |
| 3 | `0x3` | `0011` | 11 | `0xB` | `1011` |
| 4 | `0x4` | `0100` | 12 | `0xC` | `1100` |
| 5 | `0x5` | `0101` | 13 | `0xD` | `1101` |
| 6 | `0x6` | `0110` | 14 | `0xE` | `1110` |
| 7 | `0x7` | `0111` | 15 | `0xF` | `1111` |

高频 ASCII 与位运算锚点：
- 常见 ASCII：`0x00`（`\0` 串结束符）、`0x0A`（`\n`）、`0x0D`（`\r`）、`0x20`（空格）、`0x30–0x39`（`'0'–'9'`）、`0x41–0x5A`（`'A'–'Z'`）、`0x61–0x7A`（`'a'–'z'`）。
- 常见位运算：`AND`（按位掩码提取标志）、`OR`（置位标志）、`XOR`（自身清零/简单可逆变换）、`SHL`/`SHR`（乘以/除以 2 的幂）。

### 第 14 课 大小端序（Endianness）：为什么内存里的数字看起来“倒着写”？ `【核心必学】`

以 32 位整数 `0x12345678` 与 ASCII 字符串 `"ABCD"`（`41 42 43 44`）为例：

| 内存地址（低 → 高） | `+0` | `+1` | `+2` | `+3` | 常见场景 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **小端序（Little-Endian）** `0x12345678` | `78` | `56` | `34` | `12` | x86-64、ARM64（桌面/手机主流内存） |
| **大端序（Big-Endian）** `0x12345678` | `12` | `34` | `56` | `78` | **TCP/IP 网络字节序**、部分网络硬件 |
| **字符串 `"ABCD"`（不受大小端影响）** | `41` | `42` | `43` | `44` | ASCII / UTF-8 文本均按字符顺序存 |

查看十六进制 Dump 看到 `00 10 40 00` 时，按小端序倒读还原为 `0x00401000`（常见加载基址/入口）。

### 第 15 课 一行 C 代码如何变成可执行软件？（预处理→编译→汇编→链接） `【核心必学】`

| 阶段 | GCC 命令参数 | 产出物 | 这一步完成的核心工作 |
| :--- | :--- | :--- | :--- |
| 1. 预处理 | `gcc -E` | `.i` | 展开 `#include`、替换 `#define`、去注释 |
| 2. 编译 | `gcc -S` | `.s` | 语法分析、优化、生成目标 CPU 汇编文本 |
| 3. 汇编 | `gcc -c` | `.o`/`.obj` | 将汇编一对一翻译为目标机器码（外部地址尚留占位） |
| 4. 链接 | `gcc`（默认） | ELF / `.exe` | 拼装多个目标文件与库、填入口点与动态依赖表 |

```bash
# 1. 创建自有 7 行演示源码
cat << 'EOF' > hello_demo.c
#include <stdio.h>
int add_bonus(int base, int extra) { return base + extra; }
int main(void) {
    int total = add_bonus(40, 2);
    printf("Result=%d\n", total);
    return 0;
}
EOF

# 2. 查看编译生成的汇编（-O0 保留完整教学结构）
gcc -O0 -S -masm=intel hello_demo.c -o hello_demo.s

# 3. 并排编译 Debug 版与优化剥离符号 Release 版
gcc -O0 -g hello_demo.c -o hello_debug
gcc -O2 -s hello_demo.c -o hello_release
```

### 第 16 课 静态链接 vs 动态链接：DLL、SO 与 Dylib 是什么？ `【核心必学】`

| 维度 | 静态链接（Static Linking） | 动态链接（Dynamic Linking） |
| :--- | :--- | :--- |
| 打包内容 | 将所需库代码直接并入主程序 | 主程序仅记录依赖库名与导入符号 |
| 文件形态 | 单一大体积二进制 | Windows `.dll` / Linux & Android `.so` / macOS `.dylib` |
| 安全补丁维护 | 库升级后须重新编译分发所有程序 | 操作系统统一更新共享库即可惠及所有依赖程序 |
| 静态分析入口 | 库函数混杂业务代码，需靠签名识别（如 FLIRT/GoReSym） | `NEEDED` / IAT 清晰暴露系统能力清单 |

```bash
# 安全查看 ELF 动态依赖库（纯静态解析，绝不触发动态加载器）
readelf -d ./hello_release | grep NEEDED
```

**安全避坑**：分析陌生或可疑 Linux 样本时**禁止直接运行 `ldd`**（某些构造环境下 `ldd` 可能间接触发动态加载器代码执行），一律改用纯静态的 `readelf -d`。

### 第 17 课 认识五大常见软件“包装盒”：PE / ELF / Mach-O / APK / IPA `【核心必学】`

| 格式 | 平台 | 头部魔数（Hex） | 内部核心内容 | 只读核查工具 |
| :--- | :--- | :--- | :--- | :--- |
| **PE** | Windows | `4D 5A` (`MZ`) | `.text`/`.rdata`/`.data`/`.rsrc`、IAT | `dumpbin`、PE-bear |
| **ELF** | Linux / Android 原生库 | `7F 45 4C 46` (`\x7fELF`) | Segments / Sections、`.dynsym` | `readelf`、`objdump` |
| **Mach-O** | macOS / iOS | `CF FA ED FE` (64B) / `CA FE BA BE` (Fat) | Load Commands、`__TEXT`/`__DATA` | `otool`、`lipo`、`codesign` |
| **APK / AAB** | Android App | `50 4B 03 04` (`PK..` ZIP) | `AndroidManifest.xml`、`classes*.dex`、`lib/*.so` | `unzip`、`aapt2`、`jadx` |
| **IPA** | iOS App | `50 4B 03 04` (`PK..` ZIP) | `Payload/*.app/`（Mach-O + `Info.plist` + 签名） | `unzip`、`plutil`、`otool` |

第一铁律：**永远不信任扩展名**。文件改名为 `.jpg` 或 `.txt` 不改变魔数，第一步永远用 `file <filename>` 验证真实类型。

## 阶段四：零门槛安全动手初体验——拆解你自己的小程序（第 18–22 课）

### 第 18 课 第一把瑞士军刀：`file`、`sha256sum` 与 `strings`（只测自有程序） `【核心必学】`

```bash
file ./hello_debug ./hello_release
sha256sum ./hello_debug ./hello_release
strings -n 5 ./hello_release | grep -E "Result|GCC"
```

如何逐词读懂 `file` 的典型输出：

```text
hello_release: ELF 64-bit LSB pie executable, x86-64, version 1 (SYS
  V), dynamically linked, stripped
│ │ │ │ │ │ │
│ │ │ │ │ │ └─ 已剥离调试符号表
│ │ │ │ │ └─ 动态链接（依赖 libc 等）
│ │ │ │ └─ CPU 架构（决定 Ghidra/GDB 语言）
               │   │      │   └─ 位置无关可执行（支持 ASLR）
               │   │      └─ LSB = 小端序（MSB = 大端序）
               │   └─ 64 位地址空间
               └─ 容器格式（Linux ELF）
```

> Windows 提醒：大量中文路径与 API 提示语采用 **UTF-16LE（宽字符）**，若默认 `strings` 未命中，加上 `-el` 重新扫描。

### 第 19 课 用 `readelf` / `objdump` 亲眼看见你写的函数变成机器码 `【核心必学】`

```bash
# 对照本人源码看 Intel 语法反汇编（-S 仅对带 -g 的 debug 版有效）
objdump -d -S -M intel ./hello_debug | grep -A 18 "<add_bonus>:"

# 查看 ELF 节区表（重点看 Flags：A=Alloc加载内存, W=Write可写, X=Execute可执行）
readelf -S ./hello_debug
```

重点观察三件事：
1. 函数头尾的栈帧建立与销毁指令（`push rbp` … `pop rbp; ret`）。
2. 两数相加指令（`add eax, edx`）与返回值寄存器（`EAX`）。
3. 字符串 `"Result=%d\n"` 存放在 `.rodata`（属性 `A`，只读不可写不可执行），机器码在 `.text`（属性 `AX`，可读可执行不可写）。

**避坑**：`objdump` 默认输出 AT&T 语法（源左目右、带 `%`/`$`），加 **`-M intel`** 切换后与 Ghidra/x64dbg 保持一致。

### 第 20 课 编译期优化有多聪明？对比 `-O0` 与 `-O2` 的震撼差异 `【进阶精通】`

```bash
objdump -d -M intel ./hello_release | grep -A 15 "<main>:"
```

`-O0` 与 `-O2` 核心变化对比：

| 观察项 | `-O0 -g`（调试版） | `-O2 -s`（优化发布版） | 逆向阅读启示 |
| :--- | :--- | :--- | :--- |
| `add_bonus(40, 2)` 调用 | 保留完整独立函数与 `call` | **函数内联 + 常量折叠**：直接把 `42` 传给 `printf` | Release 版里找不到部分短小业务函数属正常 |
| 局部变量位置 | 频繁存取栈内存 `[rbp-0x4]` | 尽量全程驻留寄存器 | 减少无效栈操作干扰 |
| 除常数（如 `/ 10`） | 可能保留 `idiv` | 转为大常数乘法 + 右移 | 遇巨型神奇乘数先排查是否编译期除法优化 |
| 函数名 | 保留完整符号 | 被剥离为裸地址偏移 | 需靠字符串/API XREF 推断用途 |

在线辅助对照工具：Compiler Explorer（`https://godbolt.org/`）——**仅粘贴教学或公开示例片段，严禁粘贴公司私有源码或涉密算法**。

### 第 21 课 主流逆向与二进制分析技术生态地图（2026 全景） `【核心必学】`

| 阵营 | 核心解决的问题 | 代表合法工具（版本以官网为准） | 后续对应课程 |
| :--- | :--- | :--- | :--- |
| **静态解剖与反编译** | 不运行目标，读结构、CFG 与伪 C | Ghidra（开源）、IDA Free/Pro、Binary Ninja、`readelf`/`objdump` | 桌面二进制分析课 |
| **官方调试与崩溃排障** | 调试自有代码、还原 `.dmp`/`core` | GDB、LLDB、WinDbg、`addr2line`、VS Code | 桌面二进制分析课 |
| **蓝队取证与威胁检测** | 隔离观测样本、流量/日志溯源、写规则 | Sysinternals、Sysmon、Wireshark、`tshark`、YARA、Sigma、Volatility 3 | Windows DFIR / Wireshark 课 |
| **移动 App 合规与加固** | 审计自家 APK/IPA、混淆、签名、隐私 | Android Studio、`aapt2`、`jadx`、`apktool`、MobSF、Frida（自有包）、OWASP MASVS | Android 逆向实验课 |
| **多形态与 AI 协同** | .NET/Electron/固件/差分与证据驱动 | ILSpy、`binwalk`/Unblob、BinDiff、QEMU、GitHub `REA` | 多形态与 REA 专精课 |

学习优先级：先精通**编译器自带命令行（`file`/`strings`/`readelf`/`objdump`）+ 1 款开源静态平台（Ghidra）+ 1 款调试器（GDB 或 x64dbg）**，再按岗位需求扩展细分工具。

### 第 22 课 毕业小实战：为自己的小程序写一份标准静态分析报告 `【求职考证】`

将以下空白报告模板复制到 VS Code，仅对你本人编译的 `hello_debug` / `hello_release` 填写真实输出：

```markdown
# 《自有小程序静态分析对照报告》

## 1. 目标与授权
- 样本来源：本人编写 hello_demo.c（附编译器版本 gcc --version）
- 授权范围：自有教学代码，无第三方版权与敏感数据

## 2. 文件指纹与格式画像
| 文件名 | 字节大小 | SHA256 | `file` 输出关键特征 | 动态依赖（readelf -d） |
| --- | --- | --- | --- | --- |
| hello_debug | | | | |
| hello_release | | | | |

## 3. 字符串与节区摘要
- `.rodata` 关键明文字符串（3 条）：
- `.text` / `.rodata` / `.data` 权限 Flags（A/W/X）确认：

## 4. 优化对比结论（-O0 vs -O2）
- `add_bonus` 在 `hello_release` 中是否保留独立符号与 `call`？
- 若已被内联与常量折叠，写出对应的 1–3 行汇编证据：
```

完成本报告后，按目标方向平滑衔接：**桌面二进制分析与防护 / Windows PE 实验**、**Windows DFIR**、**Wireshark 流量取证** 或 **Android App 审计**。

> **配套实战工程**：[binary-app-auditor](../../projects/binary-app-auditor/README.md) 可直接运行。建议动手：只用自有构建物练习魔数、节区和静态合规审计。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：只编译自己的小 C 程序，对比 `-O0/-O2` 产物、哈希、ELF 头与反汇编，形成可复现静态分析记录。

**Lv1｜零基础最小版（10 分钟跑通）**

最低版本：`GCC 13+`、`binutils 2.42+`（Windows 用 WSL2 Ubuntu 24.04）；只分析自己编写的样本。

建目录（exact 命令）：

```bash
mkdir -p reverse-lab/bin reverse-lab/reports && cd reverse-lab
```

完整代码 `elf_lab.sh`：生成自有 C 源码，编译两档优化、运行并保存哈希/头/反汇编证据。

```bash
#!/usr/bin/env bash
set -euo pipefail

root="$PWD"
mkdir -p "$root/src" "$root/bin" "$root/reports"
cat > "$root/src/probe.c" <<'C'
#include <stdio.h>

__attribute__((noinline))
static int add(int a, int b) {
    return a + b;
}

int main(void) {
    int value = add(20, 22);
    printf("value=%d\n", value);
    return 0;
}
C

# -O0 保留更多调试结构，-O2 便于观察优化差异
gcc -O0 -g -fno-omit-frame-pointer -o "$root/bin/probe_O0" "$root/src/probe.c"
gcc -O2 -g -o "$root/bin/probe_O2" "$root/src/probe.c"

out0="$("$root/bin/probe_O0")"
out2="$("$root/bin/probe_O2")"
echo "probe_O0=$out0"
echo "probe_O2=$out2"

# 把二进制哈希与反汇编证据绑定，后续结论可回到同一产物
sha256sum "$root/bin/probe_O0" "$root/bin/probe_O2" \
  > "$root/reports/hashes.sha256"
readelf -h "$root/bin/probe_O0" > "$root/reports/headers.txt"
objdump -d "$root/bin/probe_O0" > "$root/reports/disasm-O0.txt"
objdump -d "$root/bin/probe_O2" > "$root/reports/disasm-O2.txt"

elf_class="$(awk '/Class:/ {print $2}' "$root/reports/headers.txt")"
entries="$(find "$root/reports" -type f | wc -l)"
printf 'class=%s reports=%s sha256=recorded\n' "$elf_class" "$entries"
```

运行命令与预期输出（地址和哈希随编译器变化，报告会记录真实值）：

```bash
chmod +x elf_lab.sh && bash elf_lab.sh
```

```text
probe_O0=value=42
probe_O2=value=42
class=ELF64 reports=4 sha256=recorded
```

真实报错：未安装编译链时出现 `gcc: command not found`。修法：在 Ubuntu 24.04 执行 `sudo apt-get update && sudo apt-get install -y build-essential binutils`，再重跑脚本。

**Lv2｜进阶升级（正规大厂目录结构）**

```text
reverse-lab/
├── src/probe.c                    # 自有样本源码与编译说明
├── bin/probe_O0                   # 可调试产物
├── bin/probe_O2                   # 优化后对照产物
├── reports/static-analysis.md     # 事实、推论、证据定位分栏
├── reports/hashes.sha256          # 产物摘要与工具版本
└── scripts/elf_inspect.py         # ELF64 头解析门禁
```

关键增量 `elf_inspect.py`：不调用反汇编器，直接解析 ELF64 头并核验架构、PIE 与入口地址。

```python
from hashlib import sha256
from pathlib import Path
import struct
import sys

MACHINE = {3: "x86", 40: "arm", 62: "x86_64", 183: "aarch64"}
TYPE = {2: "EXEC", 3: "PIE_or_DYN"}

def inspect(path: Path) -> None:
    data = path.read_bytes()
    # 先校验魔数，避免把任意二进制当 ELF 继续解字段
    if data[:4] != b"\x7fELF":
        raise SystemExit("ELF_FAIL magic")
    if data[4] != 2 or data[5] != 1:
        raise SystemExit("ELF_FAIL expected ELF64 little-endian")
    e_type = struct.unpack_from("<H", data, 16)[0]
    e_machine = struct.unpack_from("<H", data, 18)[0]
    # 入口地址按 ELF64 小端字段读取，后续与 objdump 交叉核对
    e_entry = struct.unpack_from("<Q", data, 24)[0]
    if e_machine not in MACHINE:
        raise SystemExit(f"ELF_FAIL machine={e_machine}")
    digest = sha256(data).hexdigest()
    # 摘要长度固定 64，便于把报告与原始产物一一对应
    print(
        f"file={path.name} class=ELF64 endian=little "
        f"type={TYPE.get(e_type, e_type)} "
        f"machine={MACHINE[e_machine]} entry=0x{e_entry:x} "
        f"sha256_len={len(digest)}"
    )

if __name__ == "__main__":
    inspect(Path(sys.argv[1]))
```

运行与预期输出：

```bash
python scripts/elf_inspect.py bin/probe_O0
```

```text
file=probe_O0 class=ELF64 endian=little type=PIE_or_DYN machine=x86_64 entry=0x1040 sha256_len=64
```

**Lv3｜准上线加固（Production Readiness Gate）**

- **样本与秘密隔离**：只分析自有源码/构建产物，仓库不提交商业软件、授权不明固件或密钥；报告中的路径和用户主机名脱敏。
- **证据追踪**：每条观察记录工具版本、命令、文件 SHA-256、偏移/地址与时间；事实、推论、未知分栏，结论必须能回到原始证据。
- **稳定性与只读**：分析副本只读打开，反汇编与脚本设置超时；重复运行生成相同哈希清单，任何输入变化都新建证据批次。
- **安全与授权**：不绕过许可证、不调试未授权进程、不传播恶意代码；优化差异只从自有注释源码与反汇编交叉验证。
- **CI 与回滚**：CI 固定编译器/binutils 版本并重跑哈希与 ELF 门禁；报告版本保留旧产物摘要，升级工具失败可回退旧环境。
- **验收**：①`probe_O0` 与 `probe_O2` 的 SHA-256、入口和 `main` 栈帧均可复现；②至少 3 处优化差异均附地址证据，事实/推论/未知无混写。
- **简历**：示例写法（按实验记录替换数值）：对 9 个自有程序完成 ELF 静态分析，映射 37 个函数与 14 处优化差异，哈希/报告复现率 100%。

## 附录与自测

### 附录 A：官方权威学习与文档入口

- Compiler Explorer（源码与多架构汇编实时对照）：`https://godbolt.org/`
- Ghidra 官方开源站点与文档：`https://ghidra-sre.org/`
- GNU Binutils 官方手册（`objdump`/`readelf`/`strings`/`nm`）：`https://sourceware.org/binutils/docs/`
- OWASP 官方安全工程社区：`https://owasp.org/`

### 附录 B：高频自测问答

1. **正向开发与逆向分析的核心区别是什么？**  
   正向开发从源码编译出二进制；逆向分析是在无源码（或对照排障）前提下，通过结构解析、反汇编与受控观察反推程序组成与逻辑。
2. **为什么分析陌生 Linux 可执行文件时建议用 `readelf -d` 而不是 `ldd`？**  
   `readelf -d` 为纯静态读取 ELF 元数据；`ldd` 在某些构造下可能间接调用动态加载器执行代码，存在运行风险。
3. **32 位整数 `0x12345678` 在小端序内存与网络字节序中的字节顺序分别是什么？**  
   小端序（x86-64/ARM64）从低地址到高地址为 `78 56 34 12`；网络字节序（大端序）为 `12 34 56 78`。
4. **纯文本 `"Hello"` 在大端序和小端序机器上排列有区别吗？**  
   没有。ASCII / UTF-8 字符串按单字节字符依次存放，不受多字节整数大小端翻转影响。
5. **反汇编与反编译的核心差异是什么？**  
   反汇编将机器码忠实映射为汇编指令；反编译在此基础上做语义归纳输出类 C 伪代码，更易读但丢失原注释/变量名，遇复杂优化可能误判。
6. **同样是二进制，为何 Java/Kotlin 生成的 DEX 通常比 C/C++ 生成的 ELF 更易读？**  
   DEX 为面向虚拟机的字节码，默认保留较多类、方法签名与类型结构；C/C++ 编译为原生机器码且 Release 版常剥离符号，信息损失更大。
7. **为什么正常程序 `.text` 节熵值约 5.5–6.8，而接近 7.8–8.0 值得警惕？**  
   高熵表示字节高度接近随机分布，常见于经过高强度压缩或加密加壳封装的载荷。
8. **在 `objdump` 中加上 `-M intel` 有什么作用？**  
   将默认 AT&T 汇编语法切换为 Intel 语法（目标操作数在左、无 `%`/`$` 符号），与 x64dbg/Ghidra 阅读习惯一致。
9. **为何 `-O2` 编译出的 Release 版里可能搜索不到某个短小的 C 函数？**  
   编译器会执行函数内联（Inlining）与常量折叠，把函数体直接融进调用方甚至提前算出结果。
10. **哪两项隔离措施是分析来源不明文件前的最低要求？**  
    在**禁用共享与剪贴板、断开公网/仅主机模式（Host-Only）且提前打好快照的独立虚拟机**内只读初筛，绝不在日常宿主机双击运行。

#### R3 定向补强 · reverse-engineering-zero-foundation

##### 反适用边界：什么时候不要用
- 只分析自己编译的程序、公开恶意样本（隔离研究）或有明确授权的文件；不要绕过软件许可、DRM、付费内容、别人设备或反欺诈系统，需要互操作时改用官方文档、公开协议或供应商书面授权。 字符串表和反汇编看到的不一定是程序实际执行分支，不能据一个“可疑 API”下结论。
- 遇到加壳或反调试并不等于恶意，先确认来源与授权；商业软件自动分析可能违反许可，公开样本也可能带真实数据。 简单性能问题先用源码与火焰图，不需要逆向。

##### 官方工具清单
- **Ghidra 官方项目与发布说明**：用于自有样本静态分析，记录版本、架构、加载基址与符号；Java 环境按官方要求。
- **x64dbg/WinDbg 与 GNU binutils 官方资料**：在隔离测试机动态观察自有程序，快照后运行，不下载来源不明调试插件。
- **文件与哈希工具（官方/系统工具）**：先测 SHA-256、PE/ELF/Mach-O 头与导入表，保留原始副本，禁止在宿主机打开可疑样本。
- **strings/objdump/readelf 等官方工具**：从已知格式开始，注意压缩/编码字符串未必可直接阅读。

##### 最小实践闭环：分析自己的小校验器
- 写一个只读取自有配置、打印错误码的 C 小程序，分别生成开启/关闭优化、符号剥离与加密配置版本。 先用静态列表预测每条错误路径，再在隔离调试器验证一个输入；记录地址、调用、参数与预期不符处。 完成证据包括哈希、样本来源、只读报告、控制流图、两个输入的分支追踪、推测被证伪的记录和补齐符号对照；不要修改真实软件许可检查。
- 目标是理解行为并给出修补建议，不是获取他人凭据。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. **拿自己写的 10 行 C 代码做对照实验**：遇不懂的指令或优化现象，直接用 `gcc -O0/-O2` 或 `godbolt.org` 实时对比（勿上传涉密源码）。
2. **先魔数与指纹，后深入读码**：`file` + `sha256sum` + `strings`（Windows 补 `-el`）全程不执行文件即可建立准确第一判断。
3. **严守法律与环境双边界**：仅在自有/授权目标上练习，拒绝不明网盘“破解工具合集”，所有陌生样本仅入断网快照虚拟机。

### 二、新人常见失误与排障顺序

| 现象 | 常见真因 | 排查顺序 |
| :--- | :--- | :--- |
| 宿主机误双击来路不明文件 | 未建立隔离虚拟机习惯 | 立刻断网隔离 → 在另一台干净设备改密并吊销凭据 → 全面核查或重装系统 |
| 看到满屏 `FUN_0010xxxx` 以为坏了 | Release 版正常 `strip` 剥离了符号 | 从 `strings` 与导入 API 的 XREF 入手逐个重命名推导 |
| `strings` 搜不到预期中文 | 未扫描 UTF-16LE 宽字符 | Windows 目标改用 `strings -el` 或在 Ghidra Defined Strings 检索 |
| 一上来啃大型商业加壳软件卡死 | 跳过基础直接选错练手目标 | 回到自建 10 行 C 小程序或开源演示样本建立正反馈 |

### 三、随身工具箱

`Compiler Explorer (godbolt.org)` · `GNU Binutils (file/sha256sum/strings/readelf/objdump -M intel)` · `VirtualBox / VMware 快照隔离环境` · `Ghidra` · `VS Code`

> **标准工作流口诀**：立红线打快照 → 自写小例看编译 → `file`/`sha256`/`strings` 摸底 → 静动结合画导图。


### 精通级毕业验收项目与交付标准（逆向工程与二进制原理零基础启蒙：核心名词、编译透视与合法安全边界）

- **综合实战任务**：仅在授权样本/自有程序上完成「静态结构梳理 → 动态/流量取证 → 防护加固建议」闭环。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：严格遵守授权范围与离线隔离分析，禁作外挂或破解商业软件。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 结论必须有地址、字节、报文或日志证据支撑，区分事实与推断 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 凭工具猜结果就下结论，跳过哈希保全与环境隔离 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
