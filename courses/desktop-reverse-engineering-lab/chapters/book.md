# Windows 桌面软件逆向实战实验课：PE → x64dbg → Ghidra → 授权逻辑


> [!WARNING]
> 全部实验对象仅限三类：**本人编写编译的 C/C++ 程序**、**本人拥有的 .NET 项目**、**明确开源许可或取得书面授权的软件**。严禁破解商业软件、制作注册机、绕过 DRM/授权限制或分析未授权目标。所有陌生样本必须在**断网、禁用共享、已拍快照的隔离虚拟机**内静态初筛与观察。

> **主流开发与分析工具**：Ghidra / x64dbg / PE-bear / Detect It Easy / Sysinternals + VS Code（编写 Python/PowerShell 辅助脚本）。所有官方工具下载后先用 `Get-FileHash` 校验官方公布的 `SHA256`。

## 阶段一：先当一个「验尸官」——认识目标（第 1–6 课）

### 第 1 课 桌面逆向的四层观察法：从看界面到看指令 `【零基础必修】`

一个 `.exe` 或 `.dll` 摆在面前，可观察的信息从低成本到高成本分为四层：

| 观察层 | 可获取的核心信息 | 代表合法工具 | 时间与认知成本 | 适用场景 |
| :--- | :--- | :--- | :--- | :--- |
| 行为层 | 弹窗提示、文件读写、注册表变化、网络外连 | ProcMon、TCPView、Wireshark | 最低 | 快速确认程序外部动作 |
| 字符串层 | 界面文案、报错信息、URL、路径、配置键名 | `strings`、PEStudio、DIE | 低 | 定位功能模块与关键锚点 |
| 汇编层 | 函数边界、分支条件、循环算法、API 调用链 | x64dbg、Ghidra、IDA Free | 中 | 还原控制流与校验逻辑 |
| 内存层 | 运行时变量、解密后明文配置、动态对象布局 | x64dbg Dump、WinDbg、Frida | 高 | 验证静态推理、分析动态数据 |

**分析顺序原则**：由上往下逐层下探，能在上层定位就不提前陷入底层汇编。跳过前三层直接读几万行汇编，往往在无意义的编译器启动代码和库函数里浪费数小时。

```text
示例问题：自有编译程序通过什么条件判断输入序列号？
1. 行为层：输入错误值点击验证 → 记录弹窗或控制台精确报错文案
2. 字符串层：strings / Ghidra 检索该文案 → 获取字符串虚拟地址与交叉引用（XREF）
3. 汇编层：定位引用该文案的分支指令 → 向上追溯最近的 call 与 test/cmp 判断
4. 内存层：在比较指令下断点 → 观察 RCX/RDX/RAX 或栈内存中的真实参与值
```

#### Windows PE 软件分析全景流程（仅限合法授权样本）

```text
校验工具与样本 SHA256
        │
        ▼
格式/查壳/签名摸底 (DIE / PE-bear / Sigcheck)
        │
        ├── 托管代码 (.NET) ──► ILSpy / dnSpy（可读 IL 与伪 C#）
        ├── 打包框架 (Electron / PyInstaller) ──► 解包后直接审计脚本
        ├── 加壳/高熵值 ──► 识别壳类型 → 隔离观察或评估投入产出比
        └── 原生 PE (C/C++/Go/Rust)
                │
                ▼
     静态反汇编/反编译 (Ghidra / IDA) ──► 动态调试与断点 (x64dbg) ──► 报告与加固建议
```

#### 零基础核心术语速查

| 术语 | 大白话定义 | 生活类比 |
| :--- | :--- | :--- |
| 二进制文件 | 编译后给 CPU 或运行时读取的字节流文件 | 封好箱的成品设备 |
| 节区（Section） | PE 内按权限和用途切分的连续区块 | 仓库里的工具区、只读档案室 |
| RVA（相对虚拟地址） | 加载到内存后相对模块基址 `ImageBase` 的偏移 | 某房间相对大楼正门的门牌号 |
| 熵值（Entropy） | 衡量字节随机度的指标（0.0–8.0 bits/byte） | 文件被压缩/加密打乱的程度 |
| 交叉引用（XREF） | 记录“哪些指令读写了某地址或调用了某函数” | 书本的反向索引表 |

### 第 2 课 实验室与红线：快照、断网、只用自有程序 `【零基础必修】`

隔离实验环境按三层隔离搭建：

```text
宿主机（日常办公电脑，绝不运行陌生样本）
  │  × 禁用共享文件夹
  │  × 禁用双向剪贴板与拖拽
  ▼
虚拟网络：仅主机（Host-Only）或完全断开网卡（分析未知样本时禁直连公网）
  │
  ▼
分析虚拟机（Windows 10/11，快照：clean-base）
  ├── tools/     官方正版工具目录（校验 Releases SHA256 后入库）
  ├── samples/   只读归档目录，按 YYYYMMDD_<tag>.bin 命名（不保留可执行 .exe 后缀以防误双击）
  └── notes/     VS Code 维护分析笔记、命令记录、哈希清单与脱敏截图
```

官方工具完整性校验与样本登记（PowerShell 只读操作）：

```powershell
# 1. 对下载的官方工具或实验样本计算 SHA256 指纹
Get-FileHash -Path ".\samples\20261229_demo.bin" -Algorithm SHA256

# 2. 传统 cmd 等价命令（Windows 内置）
certutil -hashfile .\samples\20261229_demo.bin SHA256

# 3. 核验工具本身是否带有效官方数字签名
Get-AuthenticodeSignature ".\tools\Procmon64.exe" | Select-Object Status, @{N='Signer';E={$_.SignerCertificate.Subject}}
```

合规边界三条准则：
- 仅分析本人编写、开源许可或具备书面授权文档的目标程序，笔记首页记录授权来源、日期与分析目的。
- 不分析或篡改他人商业软件的授权验证逻辑，不分发破解补丁、注册机或外挂。
- 不在存有个人凭据、浏览器 Cookie 或生产代码权限的工作机上直接运行来源不明的可执行文件。

> [!TIP]
> 自建练习靶标效率最高：用 C 编写含字符串校验、简单哈希循环、配置文件读取的小程序，分别用 MSVC 和 MinGW 按 Debug/Release 编译成 `.exe`，对照源码分析能更快掌握编译器规律。

### 第 3 课 PE 结构速成：用 PE-bear 亲手摸一遍 `【核心必学】`

PE（Portable Executable）是 Windows 下 `.exe`、`.dll`、`.sys`、`.ocx` 共用的可执行容器格式，内部由固定头部结构逐级索引：

```text
+-------------------------------+  File Offset 0x00
| IMAGE_DOS_HEADER (64 bytes)   |  魔数 e_magic = "MZ" (4D 5A)
|   ... 偏移 0x3C: e_lfanew     |  指向 NT 头的文件偏移
+-------------------------------+  File Offset = e_lfanew
| PE Signature (4 bytes)        |  "PE\0\0" (50 45 00 00)
+-------------------------------+
| IMAGE_FILE_HEADER (COFF, 20B) |  Machine / NumberOfSections / TimeDateStamp
+-------------------------------+
| IMAGE_OPTIONAL_HEADER (32/64) |  Magic(0x10B=PE32, 0x20B=PE32+), EntryPoint,
|   + DataDirectory[16]         |  ImageBase, SectionAlignment, FileAlignment, Subsystem
+-------------------------------+
| IMAGE_SECTION_HEADER[N]       |  每节 40B：Name / VirtualSize / VirtualAddress /
|   .text / .rdata / .data ...  |  SizeOfRawData / PointerToRawData / Characteristics
+-------------------------------+
| Section Raw Data (按文件对齐)  |  实际代码、常量、资源、重定位与叠加数据（Overlay）
+-------------------------------+
```

核心字段速查表：

| 结构字段 | 常见值 / 含义 | 分析关注点 |
| :--- | :--- | :--- |
| `Machine` | `0x014C` (x86) / `0x8664` (x64) / `0xAA64` (ARM64) | 决定使用 x32dbg 还是 x64dbg、Ghidra 语言选项 |
| `Optional.Magic` | `0x010B` (PE32) / `0x020B` (PE32+) | 判断 32 位与 64 位更可靠，不受扩展名影响 |
| `AddressOfEntryPoint` | RVA 偏移，加 `ImageBase` 得默认加载 VA | 运行起点（常为 CRT 初始化函数，而非 `main`） |
| `SectionAlignment` / `FileAlignment` | 通常为 `0x1000` / `0x0200` | 硬盘与内存展开尺寸不同的直接原因 |
| `Subsystem` | `2` (GUI 窗口) / `3` (CUI 控制台) | 决定先关注 `WinMain` 还是 `main` |
| `DataDirectory[1]` / `[0]` | Import Table / Export Table | 程序依赖的系统 API 与对外导出函数 |

#### RVA 与文件偏移（Raw Offset）换算实算

```text
公式：FileOffset = PointerToRawData + (RVA - VirtualAddress)
条件：该 RVA 落在目标节区范围 [VirtualAddress, VirtualAddress + max(VirtualSize, SizeOfRawData)) 内

示例：某 .text 节 VirtualAddress = 0x1000，PointerToRawData = 0x0400。
某指令的 RVA 为 0x1230，则其在磁盘文件中的偏移为：
FileOffset = 0x0400 + (0x1230 - 0x1000) = 0x0630
```

常见只读查看命令（Visual Studio Developer Command Prompt）：

```powershell
# 查看文件头、节区表、安全标志（DYNAMICBASE/NX_COMPAT/GUARD_CF）
dumpbin /headers demo.exe | more

# 查看导入 DLL 及具体函数名
dumpbin /imports demo.exe | more

# 查看 DLL 导出函数清单
dumpbin /exports demo.dll | more
```

读 PE 优先抓四个核心点：**位宽与入口点、节区权限与对齐、导入表能力、数据目录异常项（如 TLS 回调先于入口点执行）**。

#### 误判/踩坑 vs 正确方法

| 典型误判/踩坑 | 正确方法 |
| :--- | :--- |
| 把 `EntryPoint` 直接当成开发者写的 `main()` | MSVC/MinGW 入口通常是 `mainCRTStartup`，需跟入其内部定位真正的 `main` |
| 用 RVA 直接去十六进制编辑器跳文件位置 | 按目标节区 `PointerToRawData + (RVA - VirtualAddress)` 换算 Raw Offset |
| 看到 `TimeDateStamp` 就断定真实编译日期 | 该字段可被编译器可复现构建或人工改写，仅作弱辅助参考 |

### 第 4 课 三件套摸底：strings、DIE 查壳、Sigcheck 验签 `【核心必学】`

```powershell
# 1. 提取 ASCII 可读字符串（最短 6 字符）
strings -n 6 demo.exe | findstr /i "http key token reg license"

# 2. 提取 UTF-16LE 宽字符字符串（Windows 原生 API 与中文界面高频使用）
strings -el -n 6 demo.exe | findstr /i "http key token reg 注册 序列"

# 3. Sigcheck（Sysinternals 官方）验证签名、版本与文件描述（加 -h 同时输出哈希）
sigcheck64.exe -a -h demo.exe
```

> 参数说明：Sysinternals `strings` / `sigcheck64` 选项可能随版本小幅调整，以官方最新文档为准。

#### 字节熵值（Entropy）区间判读表

| 熵值范围（max 8.0） | 常见对应内容 | 判断建议 |
| :--- | :--- | :--- |
| `0.0 – 3.5` | 大量全零填充、简单表格或稀疏 `.data`/`.bss` 映射 | 正常低熵数据 |
| `4.5 – 6.8` | 常规编译的 x86/x64 代码节（`.text`）、常规 `.rdata` | 未压缩/未加密标准二进制 |
| `6.8 – 7.2` | 密集查找表、内嵌压缩图标或优化紧凑代码 | 结合节区名与导入表复核 |
| `7.2 – 8.0` | 高强度压缩、加密载荷、打包器/加壳节区（如 UPX/VMP） | 重点标记，核查是否合法资源或加壳 |

分流决策表（决定后续分析工具）：

| 摸底特征 | 初步判定 | 后续路径 |
| :--- | :--- | :--- |
| 存在 CLR 头 / DIE 提示 `.NET` | C#/VB.NET 托管程序 | ILSpy / dnSpy（第 18 课） |
| 熵值 > 7.2、节名异常（`UPX0`、`.vmp0`）、IAT 极小 | 压缩或加密加壳 | 先核查壳类型（第 22 课） |
| 存在 `resources/app.asar` | Electron 桌面应用 | 解包 JS 代码审计（第 19 课） |
| 含 `python3*.dll`、`PYZ-00.pyz`、`_MEI*` | PyInstaller 打包 | 提取 `.pyc` 审计（第 19 课） |
| 含 `runtime.`、`gopclntab`、Go 版本串 | Go 原生二进制 | GoReSym 恢复符号后进 Ghidra（第 19 课） |

### 第 5 课 语言与框架指纹：先认出「它是什么写的」，再选刀 `【核心必学】`

不同编译栈留下的运行时痕迹截然不同，先认准技术栈可避免用错工具：

| 语言 / 框架 | 典型导入库 / 字符串指纹 | 体积与特征 | 首选合法分析工具 |
| :--- | :--- | :--- | :--- |
| C/C++ (MSVC) | `VCRUNTIME140.dll`、`MSVCP140.dll`、修饰名 `?Func@@...` | 体积适中，CRT 清晰 | x64dbg + Ghidra / IDA |
| C/C++ (MinGW/GCC) | `msvcrt.dll`、`libgcc_s_*.dll`、`libstdc++-6.dll` | MinGW 常留较多符号 | 同上，`c++filt` 可还原符号 |
| .NET / C# | `mscoree.dll`、`_CorExeMain`、CLR Metadata | IL 中间语言可读性高 | ILSpy / dnSpy |
| Go | `runtime.gopanic`、`go1.2x`、`.gopclntab` 节区 | 静态打包较大（数 MB–数十 MB） | GoReSym + Ghidra |
| Rust | `core::panicking`、`rust_begin_unwind`、`.rustc` 痕迹 | 常见 `Result`/`Option` 展开与胖指针 | Ghidra + 手动识别符号与切片 |
| Electron | `app.asar`、`chrome_100_percent.pak`、`node.dll` | 体积大（常 >100 MB） | `@electron/asar` 解包审计 JS |
| PyInstaller | `python3*.dll`、`PYZ-00.pyz`、`pyi-runtime-tmpdir` | 内嵌解释器与标准库 | `pyinstxtractor` + `pycdc` |
| Delphi / Lazarus | `SYSTEM` 单元字符串、`TForm`、`.dfm` 资源 | 事件处理器常在 RSRC `RCData` | IDR / Ghidra |

```powershell
# 一次性查看直接依赖 DLL 清单，识别运行时框架比猜测更可靠
dumpbin /dependents demo.exe
```

### 第 6 课 静态侦察：PEStudio 指标面板与「可疑度打分」 `【核心必学】`

PEStudio 对 PE 执行只读静态体检，按“指标（Indicators）”汇总风险线索。核心看四块：**file/hashes（魔数、大小、哈希、熵值）、libraries（依赖 DLL）、imports（高危 API）、strings（URL/IP/路径/命令行）**。

#### Windows 高关注 API 能力矩阵（区分正常用途 vs 可疑组合）

| 能力类别 | 典型 API | 合法软件常见用途 | 蓝队提高警惕的组合信号 |
| :--- | :--- | :--- | :--- |
| 进程内存与注入 | `OpenProcess`、`VirtualAllocEx`、`WriteProcessMemory`、`CreateRemoteThread` | 调试器、性能采样器、游戏反作弊 | 无签名程序同时导入这四项且无合理业务描述 |
| 动态解析 | `LoadLibraryA/W`、`GetProcAddress` | 插件系统、跨版本兼容调用 | 导入表只剩这两项，配合高熵节区隐藏真实 API |
| 持久化 | `RegSetValueExW`、`CreateServiceW` | 安装器、系统工具 | 路径写入 `Run`/`RunOnce` 且本体位于 `Temp`/`AppData` |
| 网络下载 | `URLDownloadToFileW`、`WinHttpSendRequest`、`WSAStartup` | 自动更新器、在线客户端 | 声称纯离线计算器却导入完整 HTTP/Socket 栈 |
| 凭据与加密 | `CryptEncrypt`、`BCryptEncrypt`、`MiniDumpWriteDump` | 合法加密、崩溃转储 | 配合遍历文件 (`FindFirstFileW`) 或读 `lsass.exe` |
| 反调试/环境 | `IsDebuggerPresent`、`CheckRemoteDebuggerPresent` | 常规 CRT 初始化（MSVC 默认调用） | 同时出现时间差探测、枚举调试器进程名 |

> 注意：`IsDebuggerPresent` 常被 MSVC 默认 CRT 异常处理代码自动引入，单凭这一条出现在导入表里**不能判定样本具备恶意反调试**。

## 阶段二：调试器上手——跟着程序一步步走（第 7–13 课）

### 第 7 课 x64dbg 六个窗格：先认清屏幕，再动手 `【核心必学】`

x64dbg 区分 `x32dbg.exe`（分析 32 位 PE）与 `x64dbg.exe`（分析 64 位 PE），打开后核心界面分为六个窗格：

```text
+-----------------------------------+-------------------+
| 反汇编窗（CPU）                    | 寄存器窗           |
| 指令、跳转箭头、注释、字符串预览    | RAX..R15, RIP,    |
|                                   | RFLAGS(ZF/CF/SF)  |
+-----------------------------------+-------------------+
| 内存转储窗（Dump）                 | 栈窗（Stack）      |
| Hex + ASCII/UTF-16，Follow in Dump| [RSP] 参数与返回地址|
+-----------------------------------+-------------------+
| 命令栏（最底部）：bp / run / step / dump / mod ...     |
+-------------------------------------------------------+
```

高频快捷键与关键寄存器/标志位：

| 快捷键 | 动作 | 适用时机 |
| :--- | :--- | :--- |
| `F2` | 切换软件断点 | 在目标指令行停靠 |
| `F7` | 单步步入（Step Into） | 进入 `call` 查看内部实现 |
| `F8` | 单步步过（Step Over） | 跳过不关心的 `call`（如 `printf`） |
| `F9` | 继续运行（Run） | 执行到下一个断点或程序结束 |
| `Ctrl+G` | 跳转地址/符号 | 直接飞到指定函数或 API（如 `GetDlgItemTextW`） |
| `Ctrl+F9` | 执行到返回（Execute till Return） | 误入深层库函数后快速返回上层 |
| `Alt+K` | 打开调用栈（Call Stack） | 查看“是谁调用了当前函数” |
| `Ctrl+B` | 特征字节/字符串搜索 | 在内存或模块内搜索明文或 hex 序列 |

#### RFLAGS 核心标志位表（控制条件跳转）

| 标志位 | 全称 | 置 `1` 条件 | 影响的常见跳转 |
| :--- | :--- | :--- | :--- |
| `ZF` | Zero Flag（零标志） | 运算/比较结果为 `0`（两数相等） | `je`/`jz`（`ZF=1`）、`jne`/`jnz`（`ZF=0`） |
| `CF` | Carry Flag（进位/借位） | 无符号运算产生进位或借位 | `jb`/`jc`（`CF=1`）、`ja`（`CF=0 && ZF=0`） |
| `SF` | Sign Flag（符号标志） | 结果最高位为 `1`（有符号为负） | `js`（`SF=1`）、`jns`（`SF=0`） |
| `OF` | Overflow Flag（溢出） | 有符号运算结果溢出 | 配合 `SF` 控制 `jl`（`SF!=OF`）、`jg` |

### 第 8 课 三种断点怎么选：硬件、内存、消息 `【核心必学】`

不同断点底层机制不同，选对断点可直接规避干扰：

| 断点类型 | 底层实现机制 | 数量限制 | 优缺点与最佳场景 |
| :--- | :--- | :--- | :--- |
| 软件断点（`F2`） | 临时把目标指令首字节改写为 `0xCC`（`INT 3`） | 无上限 | 最常用；但改动代码字节，会被 CRC/内存自校验发现 |
| 硬件断点 | 使用 CPU 调试寄存器 `DR0–DR3` 与控制寄存器 `DR7` | 最多 **4 个** | 不改代码字节，支持执行/读写/写入断；可被读取线程上下文检测 |
| 内存断点 | 通过 `VirtualProtect` 设置内存页 `PAGE_GUARD`/无访问权限 | 按页粒度 | 适合定位“谁读写了这段字符串/缓冲区”；触发频率可能较高 |
| 条件断点 | 附加表达式（如 `[rcx]==0x41`） | 依赖上述断点 | 循环执行 1000 次只想在第 500 次停住时避免人工按 `F9` |
| API/消息断点 | 在 `user32!GetWindowTextW` 或窗口过程消息处设断 | 无上限 | 定位 GUI 按钮点击事件回调入口 |

实用命令栏断点示例：

```text
# 在 API 入口下断点（先按 Ctrl+G 或直接敲命令）
bp MessageBoxW
bp strcmp

# 给断点加条件：只在返回值寄存器 RAX 为 0 时中断（假设设在 call 之后）
SetBPX 140001050, ss
SetBreakpointCondition 140001050, "rax==0"

# 启用/禁用/列出断点
bplist
```

**典型误判**：给带自校验或未解压完的代码页下软件断点 `F2`，程序可能校验失败或断点被解压覆盖。此时改用硬件执行断点，或在解包写入完成后的内存访问断点停下。

### 第 9 课 跟一个「输入密码」的自写程序：从字符串到比较函数 `【核心必学】`

自建练习源码（保存为 `demo.c`，用 Visual Studio x64 Native Tools 或 MinGW 编译）：

```c
// demo.c —— MSVC: cl /Zi /Od demo.c   MinGW: gcc -O0 -g demo.c -o demo.exe
#include <stdio.h>
#include <string.h>

int check(const char *in) {
    return strcmp(in, "RE2026") == 0;
}

int main(void) {
    char buf[64] = {0};
    printf("Input serial: ");
    if (scanf("%63s", buf) != 1) return 1;
    if (check(buf)) printf("OK\n");
    else            printf("Invalid\n");
    return 0;
}
```

分步跟练流程：
1. 在 x64dbg 中打开 `demo.exe`，点击 `Symbols` 选择 `demo.exe` 模块，右键 `Search for → Current Module → String references` 搜索 `"Invalid"`。
2. 双击命中项跳到反汇编行，查看其上方最近的 `call` 与 `test eax, eax` / `je`。
3. 在 `call check` 指令按 `F2` 设断点，按 `F9` 运行，在控制台输入 `TEST123` 回车。
4. 断下后查看寄存器 `RCX`（右键 `Follow in Dump` 确认指向 `"TEST123"`），按 `F7` 步入 `check()`。
5. 观察 `strcmp` 调用前 `RCX` 与 `RDX` 各自指向的字符串（一个是用户输入，一个是只读常量 `"RE2026"`）。
6. 按 `F8` 单步走过 `strcmp` 与返回值转换指令，确认 `EAX` 返回 `0` 导致走入 `"Invalid"` 分支。

### 第 10 课 读汇编：`cmp` / `test` / `jz` 三件套与 x64 调用约定 `【核心必学】`

```asm
; Microsoft x64 MSVC 典型 if (check(buf)) 生成结构
sub    rsp, 28h                  ; 0x20 shadow space + 0x08 维持 16 字节栈对齐
lea    rcx, [rsp+30h]            ; 第 1 个参数 buf 地址 -> RCX
call   demo.140001000            ; 调用 check()，返回值存入 RAX/EAX
test   eax, eax                  ; 按位与自身，仅更新 ZF/SF/PF，不修改 EAX
je     demo.140001050            ; ZF=1（即 eax == 0）则跳转至失败分支
lea    rcx, [rip+0x1234]         ; 成功分支字符串地址 -> RCX（RIP 相对寻址）
call   puts
jmp    demo.140001060
```

#### Microsoft x64（fastcall）调用约定与栈布局

```text
高地址  +----------------------------------+
        | 第 6 个参数 [RSP + 0x28] (进入后) |
        | 第 5 个参数 [RSP + 0x20] (进入后) |
        | Caller 预留 Shadow Space (0x20B)  |  <- RCX/RDX/R8/R9 调试时常被溢写于此
        | 返回地址 (8 bytes, call 自动压入) |  <- 函数刚入口时的 [RSP]
低地址  +----------------------------------+  <- 进入函数时 RSP % 16 == 8
```

- **易失寄存器（Caller-saved，子函数可随意修改）**：`RAX`, `RCX`, `RDX`, `R8–R11`, `XMM0–XMM5`。
- **非易失寄存器（Callee-saved，子函数改动须压栈保存并在返回前恢复）**：`RBX`, `RBP`, `RDI`, `RSI`, `RSP`, `R12–R15`, `XMM6–XMM15`。

#### 有符号 vs 无符号条件跳转速查表（混淆即读反逻辑）

| 跳转指令 | 判断语义 | 类型 | 典型 C 语句 |
| :--- | :--- | :--- | :--- |
| `je` / `jz` | 等于 / 为 0 | 通用 | `a == b` 或 `!flag` |
| `jne` / `jnz` | 不等于 / 非 0 | 通用 | `a != b` 或 `flag` |
| `jl` / `jle` | 小于 / 小于等于 | **有符号** (`int`) | `i < n` / `i <= n` |
| `jg` / `jge` | 大于 / 大于等于 | **有符号** (`int`) | `x > 0` / `x >= 0` |
| `jb` / `jbe` | 低于 / 低于等于 | **无符号** (`size_t`/`uint32_t`) | `len < maxLen` |
| `ja` / `jae` | 高于 / 高于等于 | **无符号** (`size_t`/`uint32_t`) | `addr > base` |

### 第 11 课 改内存 vs 打补丁：两种「改」的本质区别 `【核心必学】`

| 对比维度 | 运行时改内存 / 改寄存器 | 静态文件打补丁（Patch） |
| :--- | :--- | :--- |
| 持久化 | 仅当前进程有效，重启即失效 | 永久改动磁盘文件字节 |
| 数字签名影响 | 不改动磁盘文件，签名仍有效 | 破坏 Authenticode 数字签名 |
| 自校验触发概率 | 低（不改 `.text` 字节时） | 高（CRC/Hash 校验会失败） |
| 适用目的 | 快速验证某条分支是否为关键判断 | 仅限自有调试样本验证逻辑修复或教学演示 |

```asm
; 常见短跳转机器码对比（2 字节指令，偏移 0E 为向后跳 14 字节）
; 改前：test eax, eax; je 失败分支
74 0E    je  +0x0E

; 方案一：反转条件（改为 jne）
75 0E    jne +0x0E

; 方案二：两字节 NOP 掉条件跳转，直接顺序落入成功分支
90 90    nop; nop

; 方案三：改为无条件跳转（EB 为短 jmp）
EB 0C    jmp +0x0C
```

操作安全要点：
- 先保留原始备份文件（记录原始 `SHA256`），一次仅改一处并立即验证。
- 在 x64dbg 打完补丁后使用 `Patches → Patch File` **另存为新文件名**（如 `demo_patched.exe`），避免覆盖原始样本。
- 涉及短跳转（`74 xx`）和近跳转（`0F 84 xx xx xx xx`，6 字节）时，务必保证 NOP 数量与原指令长度严格一致，防止破坏后续指令对齐。

### 第 12 课 循环与算法还原：从汇编反推一个校验算法 `【核心必学】`

示例汇编片段（自有练习程序编译结果）：

```asm
xor    ecx, ecx                  ; i = 0
xor    eax, eax                  ; sum = 0
loop_start:
movzx  edx, byte ptr [rbx+rcx]   ; edx = (unsigned char)s[i]（零扩展防负数坑！）
xor    edx, 5Ah                  ; edx = s[i] ^ 0x5A
add    eax, edx                  ; sum += edx
inc    ecx                       ; i++
cmp    ecx, 8                    ; i < 8 ?
jl     loop_start
cmp    eax, 3F2h                 ; sum == 0x3F2 ?
jne    fail_label
```

还原为 C 函数并用 Python 做等价校验（用于确认还原逻辑与原汇编完全一致）：

```c
int verify_sum(const char *s) {
    int sum = 0;
    for (int i = 0; i < 8; i++) {
        sum += ((unsigned char)s[i]) ^ 0x5A;
    }
    return sum == 0x3F2;
}
```

```python
# 只读逻辑核验脚本：验证反推公式与观测到的输入输出是否一致
def verify_sum(text: str) -> tuple[int, bool]:
    raw = text.encode("ascii")[:8]
    total = sum((b ^ 0x5A) for b in raw)
    return total, total == 0x3F2

print(verify_sum("ABCDEFGH"))  # 输出实际 sum 值与布尔结果，与 x64dbg EAX 对照
```

#### 常见编译器优化惯用法速认表

| 汇编片段 | 真实高级语言含义 | 说明 |
| :--- | :--- | :--- |
| `xor eax, eax` | `eax = 0` | 比 `mov eax, 0` 编码更短、执行更快 |
| `lea eax, [rcx+rcx*4]` | `eax = rcx * 5` | 编译器用地址计算单元替代慢速乘法 |
| `shr eax, 1` / `sar eax, 1` | 无符号 / 有符号 `>> 1`（除以 2） | 注意区分逻辑右移与算术右移 |
| 大立即数 `imul` 后接右移 | 除以编译期常量（如 `/ 10`） | 无符号/有符号魔数乘除法优化 |
| `movzx` vs `movsx` | 零扩展（`unsigned`）vs 符号扩展（`signed`） | 决定数据类型符号性 |

### 第 13 课 反调试手段与绕过思路：知道对手怎么防你 `【进阶精通】`

防御与分析人员必须识别常见反调试机制，以区分“程序异常崩溃”与“触发环境检查”：

| 检测机制 | 底层读取对象 | 静态/动态观察信号 | 误判排查说明 |
| :--- | :--- | :--- | :--- |
| `IsDebuggerPresent` | PEB `+0x02` (`BeingDebugged`) | 导入表出现（注意 CRT 常自带） | 仅出现在初始化流程时属正常行为 |
| `CheckRemoteDebuggerPresent` | 调 `NtQueryInformationProcess` | 传入进程句柄与 `PBOOL` | 正当防作弊或崩溃报告器也可能使用 |
| `NtQueryInformationProcess` | `ProcessDebugPort(0x07)` 等 | 查 `ntdll` 导出或动态 `GetProcAddress` | 重点看返回值非 0 后的分支去向 |
| PEB `NtGlobalFlag` | x64 偏移 `+0x68`（调试创建时常含 `0x70`） | 读取 `gs:[0x60]` 后访问 `+0x68` | 正常运行时该位通常为 0 |
| 时间差探测 | `rdtsc`、`GetTickCount64`、`QueryPerformanceCounter` | 两个时间读取间夹杂关键业务代码 | 虚拟机负载高或杀软扫盘也会导致误触发 |
| 异常处理陷阱 | `SetUnhandledExceptionFilter` / SEH / `INT 3` | 异常发生后观察调试器是否吞掉异常 | C++ 异常和正常空指针保护也走 SEH |
| 窗口/进程枚举 | `CreateToolhelp32Snapshot`、`Process32FirstW` | 字符串表含 `x64dbg`、`wireshark` 等 | ProcMon 可捕获枚举行为 |

> [!NOTE]
> 本课仅建立**技术认知**，服务于两个正当目的：① 分析自有软件或授权样本时定位异常退出的原因；② 为自家桌面应用设计合理的检测与加固分层（第 23 课）。

## 阶段三：反编译器与高级静态分析（第 14–19 课）

### 第 14 课 Ghidra 全流程：导入、分析、改名、交叉引用 `【核心必学】`

Ghidra（Apache 2.0 开源）提供反汇编、多架构 P-Code 中间表示、控制流图与伪 C 反编译。标准分析步骤：

1. 启动 Ghidra → `File → New Project → Non-Shared Project` 建立分析库（与原始样本分离存储）。
2. `File → Import File` 导入目标文件，核对识别格式（`PE` / `x86:LE:64:default`）与加载基址。
3. 双击打开进入 CodeBrowser，确认自动分析（Auto Analyze）选项；首次大型二进制可先取消过慢的 `Aggressive Instruction Finder` 以加快初扫。
4. 先查 `Window → Defined Strings` 或 `Symbol Tree → Imports`，通过关键词跳转定位入口附近。
5. 使用下表快捷键持续重命名与标注类型，逐步把 `FUN_140001000`、`param_1` 整理成可读模块。

| Ghidra 快捷键 | 操作 | 作用 |
| :--- | :--- | :--- |
| `L` | Rename（函数/标签/全局） | 赋予可读语义名 |
| `Ctrl+L` | Retype（修改变量类型） | 如把 `undefined8` 改为 `char *` 或自定义结构体 |
| `X` / `Ctrl+Shift+F` | 交叉引用（XREF） | 查询谁调用了该函数或引用了该字符串 |
| `G` | Go To | 跳转到指定地址、符号或函数名 |
| `;` | EOL Comment | 添加行尾注释记录推导依据 |
| `T` | Choose Data Type | 快速应用内置或自定义结构体类型 |
| `F` / `D` / `C` | 创建函数 / 转为代码 / 清除错误定义 | 修正自动分析边界误判 |

只读 Ghidra Python（Jython）辅助脚本示例——批量导出所有引用了网络关键字的字符串地址（用于快速生成线索清单）：

```python
# 在 Ghidra Script Manager 中运行（只读遍历，不修改程序数据库）
# @category Analysis.ZeroToJobHub
from ghidra.program.util import DefinedDataIterator

keywords = ("http://", "https://", "software\\", "mutex", "token")
count = 0
for data in DefinedDataIterator.definedStrings(currentProgram):
    val = str(data.getValue())
    low = val.lower()
    if any(k in low for k in keywords):
        refs = getReferencesTo(data.getAddress())
        ref_addrs = [str(r.getFromAddress()) for r in refs]
        print("[{}] {}  refs={}".format(data.getAddress(), val[:80], ref_addrs))
        count += 1
print("Total matched strings: {}".format(count))
```

### 第 15 课 IDA 与 Ghidra 怎么选：免费够用，商业版强在细节 `【核心必学】`

| 对比维度 | Ghidra | IDA Free | IDA Pro（商业授权） | radare2 / Rizin |
| :--- | :--- | :--- | :--- | :--- |
| 许可与成本 | 开源免费（Apache 2.0） | 免费（限非商业等条款，以官方为准） | 商业高价授权 | 开源免费 |
| 反编译能力 | 内置多架构反编译器 | 功能受限（部分架构支持） | Hex-Rays 业界成熟度高 | 插件支持（如 r2ghidra/rz-ghidra） |
| 协作与自动化 | Java/Python 脚本 + Ghidra Server | 受限 | IDAPython 生态丰富 | 极强命令行管道批处理 |
| 交叉引用/改名快捷键 | `X` / `L` / `Ctrl+L` | `X` / `N` / `Y` | `X` / `N` / `Y` / `F5` | `axt` / `afn` / `pdg` |

切勿从非官方站点下载所谓“破解版/汉化整合版 IDA”，历史上多次发生安全分析工具被植入后门反向窃取研究员主机凭据的事件。学习与日常防御审计优先使用官方正版 Ghidra。

### 第 16 课 从二进制还原 C：函数边界、调用约定与结构体偏移 `【核心必学】`

伪代码常见的 `undefined8`、`*(int *)(param_1 + 0x10)` 源自类型信息丢失。三步整理法：

```c
// 步骤 1：原始反编译输出
undefined8 check_user(longlong param_1) {
    if ((*(int *)(param_1 + 0x10) == 3) && (*(char *)(param_1 + 0x14) != '\0')) {
        return 1;
    }
    return 0;
}

// 步骤 2：在 Ghidra Data Type Manager 建立结构体（注意 x64 自然对齐）
typedef struct {
    char name[16];     // +0x00 .. +0x0F (16 bytes)
    int  level;        // +0x10 .. +0x13 (4 bytes, 4B 对齐)
    char active;       // +0x14           (1 byte)
    char _pad[3];      // +0x15 .. +0x17 (尾部填充，使 sizeof 为最大成员 4 的倍数 -> 24 bytes)
} UserAccount;

// 步骤 3：应用类型（Ctrl+L -> UserAccount *）后语义清晰
int check_user(UserAccount *user) {
    return (user->level == 3) && (user->active != '\0');
}
```

#### 对齐与常见误判速查

- **偏移规律**：连续 `+0x00, +0x08, +0x10` 多为 64 位指针或 `int64_t`；间隔 4 字节多为 `int`/`float`；间隔 1 字节多为字符数组或布尔标志。
- **结构体与数组区分**：循环下标乘以常数步长（如 `[rdi + rsi*8]`）代表结构体/指针数组，固定偏移代表同一结构体不同成员。
- **符号扩展坑**：反编译器偶尔会把 `uint32_t` 推导成 `int`，遇到 `0xffffffff` 与负数比较异常时切回 Listing 核对是 `jl` 还是 `jb`。

### 第 17 课 C++ 还原：`this` 指针、虚表与 `std::string` 的真面目 `【进阶精通】`

Microsoft x64 下 C++ 成员函数隐式把 `this` 指针放在 `RCX`，显式参数顺延至 `RDX`, `R8`, `R9`。虚函数调用通过对象首部指针间接跳转：

```asm
; obj->speak() 典型调用
mov  rax, qword ptr [rcx]      ; 读取对象前 8 字节：vtable 指针
call qword ptr [rax + 0x10]    ; 索引 2（0x10 / 8）的虚函数槽位
```

```text
C++ 对象内存布局（64 位 MSVC）          虚函数表（.rdata 只读区）
+------------------------+ 0x00         +------------------------+ -0x08
| vtable*                | ─────────►   | RTTI CompleteObjLoc*   | (若开启 /GR RTTI)
+------------------------+ 0x08         +------------------------+  0x00 (vtable 基址)
| int hp                 |              | &Monster::~Monster     |  index 0 (+0x00)
+------------------------+ 0x0C         +------------------------+  0x08
| char name[32]          |              | &Monster::move         |  index 1 (+0x08)
+------------------------+              +------------------------+  0x10
                                        | &Monster::speak        |  index 2 (+0x10)
                                        +------------------------+
```

#### MSVC 64 位 `std::string`（SSO 短字符串优化，常见 32 字节布局）

| 偏移 | 长度 | `capacity < 16`（短串） | `capacity >= 16`（堆串） |
| :--- | :--- | :--- | :--- |
| `+0x00` | 16 B | 字符数组直接内联存放 `buf[16]` | 前 8B 为堆指针 `char* ptr`，后 8B 未使用 |
| `+0x10` | 8 B | 当前长度 `size`（`size_t`） | 当前长度 `size`（`size_t`） |
| `+0x18` | 8 B | 容量 `capacity`（固定 `15`） | 堆缓冲区容量 `capacity`（`>= 15`） |

> 提示：不同 STL 实现（MSVC / libstdc++ / libc++）与 Debug/Release 构建的内部布局不同（如 MSVC Debug 版首部可能含容器代理指针），分析时结合实际编译版本验证。

### 第 18 课 .NET 程序：dnSpy / ILSpy 直接把 C# 源码端上来 `【核心必学】`

.NET 编译产物包含 CLR 头、元数据表（`#Strings`、`#US` 用户字符串、`TypeDef`、`MethodDef`）与 CIL（公共中间语言）字节码，因此反编译保留了类名、属性名与泛型签名。

```powershell
# 使用官方 ILSpy 命令行工具 ilspycmd 只读导出 C# 项目（适合在 VS Code 全局搜索）
# 安装方式（需本机已装 .NET SDK，以官方文档为准）：dotnet tool install -g ilspycmd
ilspycmd -p -o .\out_cs .\samples\MyOwnApp.exe
```

审计自有 .NET 程序时重点检查：
- `app.config` / 内嵌资源中的明文连接串与 API Key；
- 反序列化入口（如 `BinaryFormatter` 等不安全类型）；
- `DllImport` / P/Invoke 声明（指向外部原生 `.dll` 时切回 Ghidra 审计）；
- 是否混淆或启用单文件发布/AOT（NativeAOT 编译为纯机器码后不再保留 IL）。

常见混淆信号：类型与方法名呈随机不可打印字符、方法体含大量 `switch` 状态机（控制流平坦化）、字符串通过集中解密函数返回。评估投入时先确认是否拥有源码或合规测试条件。

### 第 19 课 打包形态专项：Electron / PyInstaller / Go 三招拆解 `【核心必学】`

三类常见“打包外壳”均不是传统纯机器码逆向，认对形态即可直接用对应解包工具进入只读审计：

```powershell
# 1. Electron：解包 app.asar（仅限自有或授权项目）
npx @electron/asar extract ".\resources\app.asar" ".\out_electron"
# 关注重点：package.json（main 入口）、main.js、preload.js 中的 contextIsolation/nodeIntegration 配置

# 2. PyInstaller：提取归档内容与 .pyc 字节码
python pyinstxtractor.py .\samples\my_tool.exe
# 对提取目录内的主模块 .pyc 使用 pycdc 尝试反编译（Python 3.11+ 部分新字节码可能失败，以官方更新为准）
pycdc .\my_tool.exe_extracted\main.pyc > .\out_py\main.py

# 3. Go：使用 GoReSym 恢复函数表与结构体元信息
.\GoReSym.exe -t -d .\samples\my_go_app.exe > .\go_syms.json
```

| 打包形态 | 容易踩的坑 | 正确处理方式 |
| :--- | :--- | :--- |
| Electron | 只看 `app.asar`，漏掉 `app.asar.unpacked` 中的 `.node` 原生插件 | 同步检查 unpacked 目录，`.node` 本质是 PE DLL |
| PyInstaller | 反编译工具版本与打包 Python 版本不匹配导致语法解析失败 | 先用 `file`/魔数字节前 4B 核对 `.pyc` 对应的 Python 版本 |
| Go | 误以为字符串没有 `\0` 结尾导致 Ghidra 识别出巨长乱码串 | Go 字符串采用 `{ptr, len}` 二元组结构体，按长度读取 |

## 阶段四：真实场景与正向加固（第 20–24 课）

### 第 20 课 授权与试用逻辑的典型写法（只在自己程序上练） `【核心必学】`

```c
// 反面教材：全部状态与判断均留在本地客户端
int is_registered(void) {
    // 1) 从 HKCU 注册表读 FirstRun 时间戳（用户可随意删除或改写）
    // 2) 用本地系统时间比对 30 天（改系统时钟即可绕过）
    // 3) 与二进制内明文硬编码字符串 strcmp（strings 直接暴露）
    return strcmp(input_code, "DEMO-2026-XXXX") == 0;
}
```

客户端本地校验的四个天然薄弱点：外部状态可改写（注册表/文件/时钟）、明文密钥可提取、分支指令可被内存/文件修改、单函数返回布尔值易被绕过。

正向架构对照（服务端权威校验 + 非对称签名凭证）：

```text
[桌面客户端]                         [授权服务端 (HTTPS/TLS 1.3)]
  │ 1. 登录 / 提交机器摘要与会话请求 ────────► │
  │                                            │ 2. 校验订阅/席位/有效期
  │                                            │ 3. 使用私钥签发短期 JWT/Ed25519 租约
  │ ◄── 4. 返回签名令牌 + 过期时间 + 服务器时间 ── │
  │
  ├─ 本地仅内置「公钥」验签（篡改令牌字段即验签失败）
  ├─ 高价值能力/云端数据按请求在服务端再次鉴权
  └─ 离线宽限期仅限短期缓存，超期后优雅降级为只读模式
```

> [!WARNING]
> 本课仅用于说明本地校验缺陷原理与自家软件授权架构设计，不提供针对第三方商业软件的绕过步骤。

### 第 21 课 网络校验与内存取证：抓包加内存搜索定位凭据 `【核心必学】`

在审计自家桌面程序凭据生命周期时，将网络观测与内存追踪结合可定位敏感数据驻留位置：

1. **网络观测**：用 Wireshark/Fiddler（仅自有调试环境）确认请求使用 TLS 1.2/1.3、是否泄露明文令牌于 URL Query 参数或未加密日志。
2. **内存检索**：在 x64dbg 按 `Ctrl+B` 搜索测试用假令牌片段（同时测试 ASCII 与 UTF-16LE 编码）。
3. **写入断点定位**：对命中的内存地址设硬件写入断点，重启触发登录，观察调用栈（`Alt+K`）确认经过的网络库（WinHTTP / WinINet / libcurl / Schannel）。
4. **生命周期检查**：使用完毕后检查敏感内存是否及时清零（Windows 下用 `SecureZeroMemory`，避免被编译器优化掉 `memset`）。

输出数据流清单模板：

| 阶段 | 代码位置/模块 | 存放介质 | 是否加密/清零 | 风险与改进项 |
| :--- | :--- | :--- | :--- | :--- |
| 读取配置 | `config_loader` | `%APPDATA%\App\cfg.json` | 否（明文） | 改用 DPAPI (`CryptProtectData`) 保护本地缓存 |
| 传输发送 | `http_client` | TLS 请求头 `Authorization` | TLS 1.3 | 禁放 URL 查询串；开启证书校验 |
| 内存驻留 | `session_ctx` | 堆缓冲区 | 登出未清零 | 登出/析构时调用 `SecureZeroMemory` |

### 第 22 课 壳与虚拟化保护：UPX 能脱，VMP 只能认 `【进阶精通】`

```powershell
# 官方 UPX 压缩壳识别与解包（仅限自有构建或授权样本）
.\upx.exe -t .\samples\self_packed.exe    # 先测试归档完整性
.\upx.exe -d .\samples\self_packed.exe -o .\samples\self_unpacked.exe
dumpbin /headers .\samples\self_unpacked.exe | findstr /i "UPX"
```

| 保护形态 | 典型静态特征 | 常见合法/恶意用途 | 分析成本评估 |
| :--- | :--- | :--- | :--- |
| 压缩壳（UPX） | 节名 `UPX0`/`UPX1`、磁盘体积小、解压后恢复 | 合法工具瘦身 / 样本隐藏静态特征 | 低（官方 `-d` 直接还原） |
| 加密壳（Themida / VMProtect 等） | 节名异常、熵值接近 7.8–8.0、IAT 残缺 | 商业软件版权保护 / 恶意样本对抗 | 高（需评估投入产出） |
| 代码虚拟化（VM） | 关键函数转为自定义字节码解释循环 | 核心算法保护 | 极高（实战常转黑盒行为分析） |
| .NET 混淆（ConfuserEx 等） | 控制流平坦化、字符串解密代理、符号乱码 | 托管程序防直接反编译 | 中（部分旧版可还原，新版成本高） |

蓝队防御性 YARA 概念规则示例（仅用于检测自有实验样本或可疑异常高熵 PE 特征，上线前必须用白名单软件集做零误报回归测试）：

```yara
rule Suspicious_High_Entropy_Packed_PE_Concept {
    meta:
        description = "Concept check: PE with UPX-like section naming and small file size"
        purpose     = "Defensive triage only"
    strings:
        $mz    = { 4D 5A }
        $upx0  = "UPX0" ascii
        $upx1  = "UPX1" ascii
    condition:
        $mz at 0 and filesize < 10MB and ($upx0 and $upx1)
}
```

### 第 23 课 给自家软件加固：把「防破解」变成「设计问题」 `【核心必学】`

按投入产出比从高到低排序的桌面软件防护清单：

| 优先级 | 防护层级 | 具体落地措施 | 编译/验证方式 |
| :--- | :--- | :--- | :--- |
| P0 | 服务端权威校验 | 权益判断、配额扣减、敏感密钥与核心算力上云 | 服务端日志审计 + API 鉴权压测 |
| P0 | 最小本地秘密 | 客户端不硬编码 AK/SK、数据库密码、对称主密钥 | 发版前跑 `strings` / secret scanner |
| P1 | 数字签名与更新校验 | 发布包 Authenticode 签名；更新器校验证书链与 SHA256 | `sigcheck64 -a` 确认 `Verified: Signed` |
| P1 | 编译器安全护甲 | 开启 DEP/ASLR/High-Entropy/GS/CFG | MSVC：`/DYNAMICBASE /HIGHENTROPYVA /NXCOMPAT /GS /GUARD:CF` |
| P2 | 内存与输入安全 | 新模块优先 Rust/C#/Go；C/C++ 启用 ASan 与静态分析 | CI 跑 Clang-Tidy / `/analyze` |
| P3 | 适度混淆与水印 | 仅针对敏感辅助逻辑适度混淆，按分发渠道嵌入水印 | 避免驱动级激进对抗导致蓝屏与误报 |

防御核心原则：**本地安全的工程目标是将未经授权篡改或分析的成本抬升至高于正版授权成本，并确保单点客户端被剖析不会牵连服务端或其他用户数据**。

### 第 24 课 毕业实战：写一份「逆向视角 + 加固建议」的分析报告 `【求职考证】`

#### Lv1｜零基础最小版（保留本节原实战）

以下原有代码、命令和验收标准继续作为 Lv1 主证据；保留原文不重复堆一套。

```markdown
# 《自有 Windows 程序安全审计与逆向复盘报告》

1. 目标与授权声明：程序名称、源码仓库 Commit、编译选项、授权类型（自建/开源）。
2. 文件画像：大小、SHA256、架构（PE32/PE32+）、编译工具链、签名状态、节区熵值表、导入表摘要。
3. 定位证据链：采用哪一层观察法 → 命中的字符串/API 地址 → 关键跳转汇编片段（脱敏）。
4. 算法还原与核验：反推的 C 伪代码 + 独立的 Python 核验脚本及至少 3 组输入/输出对比。
5. 风险评级：区分「静态可定位 / 动态可篡改 / 服务端缺失鉴权」，标注置信度（已确认/待核实）。
6. 加固清单：每条风险对应具体修改位置（文件与行号）、验证命令与回归结果。
7. 附录：使用工具版本、官方 SHA256、关键命令与截图索引。
```

验收标准：另一位工程师仅凭你的报告、原始二进制哈希与步骤记录，可在 30 分钟内独立复现关键证据并完成修复核验。


##### 运行与验收补全：Lv1 只读证据核查

原报告模板继续作为交付骨架；下面补一个零依赖的 PE 画像脚本，用来自有无签名样本或内置合成镜像核对哈希、架构、节区数量与最大节区熵值。它只读文件，不加载、不修改、不运行任何待测程序。

```bash
mkdir -p pe-audit && cd pe-audit
python --version
cat > pe_profile.py <<'PY'
import hashlib
import math
import struct
import sys
from collections import Counter
from pathlib import Path
def shannon(data: bytes) -> float:
    if not data:
        return 0.0
    counts = Counter(data)
    total = len(data)
    return -sum((n / total) * math.log2(n / total) for n in counts.values())
def build_fixture() -> bytes:
    # 构造最小合成 PE 镜像，只用于离线验证解析器，不含可执行代码
    image = bytearray(0x800)
    image[0:2] = b"MZ"
    struct.pack_into("<I", image, 0x3C, 0x40)
    image[0x40:0x44] = b"PE\0\0"
    struct.pack_into("<HHIIIHH", image, 0x44, 0x8664, 2, 0, 0, 0, 0xF0, 0x22)
    struct.pack_into("<H", image, 0x58, 0x20B)
    for index, (name, raw_at) in enumerate(((b".text\0\0\0", 0x400), (b".rdata\0\0", 0x600))):
        offset = 0x148 + index * 40
        struct.pack_into("<8sIIII", image, offset, name, 0x200, 0x1000 + index * 0x1000, 0x200, raw_at)
    image[0x400:0x500] = b"\x90" * 256
    image[0x500:0x600] = b"A" * 256
    image[0x600:0x800] = b"B" * 512
    return bytes(image)
def profile(data: bytes) -> dict:
    if data[:2] != b"MZ":
        raise ValueError("not a PE file: missing MZ")
    pe_off = struct.unpack_from("<I", data, 0x3C)[0]
    if data[pe_off:pe_off + 4] != b"PE\0\0":
        raise ValueError("bad PE signature")
    sections = struct.unpack_from("<H", data, pe_off + 6)[0]
    opt_size = struct.unpack_from("<H", data, pe_off + 20)[0]
    magic = struct.unpack_from("<H", data, pe_off + 24)[0]
    arch = {0x20B: "PE32+", 0x10B: "PE32"}.get(magic, "UNKNOWN")
    # 逐节读取原始字节计算熵值，帮助发现加壳或异常高熵节区
    table = pe_off + 24 + opt_size
    entropies = []
    for index in range(sections):
        offset = table + index * 40
        raw_size, raw_ptr = struct.unpack_from("<II", data, offset + 16)
        end = min(len(data), raw_ptr + min(raw_size, 8 * 1024 * 1024))
        entropies.append(shannon(data[raw_ptr:end]))
    return {
        "arch": arch,
        "sections": sections,
        "max_entropy": max(entropies) if entropies else 0.0,
        "sha256": hashlib.sha256(data).hexdigest(),
    }
if __name__ == "__main__":
    # 传入路径时分析本人自有二进制；不传参数则用内存合成样本自测
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    blob = target.read_bytes() if target else build_fixture()
    info = profile(blob)
    print(
        f"PE_PROFILE=PASS arch={info['arch']} sections={info['sections']} "
        f"max_entropy={info['max_entropy']:.2f} sha256={info['sha256'][:12]}"
    )
PY
python pe_profile.py
```

预期输出（合成样本固定为 `arch=PE32+ sections=2 max_entropy=1.00`，哈希前缀每次应一致）：

```text
PE_PROFILE=PASS arch=PE32+ sections=2 max_entropy=1.00 sha256=85171c37a111
```

也可执行 `python pe_profile.py C:\Windows\System32\notepad.exe` 读取本机系统自带 PE 文件，输出其真实架构、节区数与哈希前缀；该命令仍为只读，不进行调试或修改。

**故意改错看坑**：对普通文本文件执行 `python pe_profile.py README.txt` 会得到 `ValueError: not a PE file: missing MZ`。原因是脚本按 MZ 与 PE 签名识别格式，不会猜测；修法：确认对象确实是免费工具或自建程序生成的 PE 文件，并先用 SHA256 与授权清单核对样本来源。

#### Lv2｜进阶升级（正规大厂分层结构）

```text
windows-audit-workspace/
├── samples/                  # 自建/开源程序与 SHA256 清单
├── tools/pe_profile.py       # PE 头、节区熵值与哈希画像
├── tools/strings_readonly.py # 仅提取可见字符串并脱敏
├── evidence/                 # 调试命令、截断汇编与输入输出对照
├── scripts/evidence_gate.py  # 证据包完整性与哈希复核
├── reports/                  # 授权声明、发现与加固清单
├── configs/tooling.lock      # 工具版本与官方哈希
└── runbooks/                 # 复现失败、误报与修复回归
```

| 分层 | 职责 | 失败边界 |
| --- | --- | --- |
| `tools/pe_profile.py` | 离线解析自建或开源样本的 PE 头、节区熵与 SHA256 | 样本来源或哈希不在清单即拒绝分析 |
| `scripts/evidence_gate.py` | 校验授权声明、哈希、I/O 对与修复项字段完整 | 报告哈希与样本不一致即判证据无效 |
| `reports/` + `runbooks/` | 固化授权范围、脱敏发现与修复回归 | 无授权或修复复验不得关闭发现 |

`scripts/evidence_gate.py` 对复盘报告与样本哈希做交叉校验，防止“报告写了一个哈希、演示的是另一个程序”：

```python
import hashlib

# 证据包清单：哈希与报告字段必须互相印证，避免只靠口头结论
POLICY = {
    "required": ("authorization", "binary_sha256", "algorithm", "io_pairs", "fixes", "tool_versions"),
    "min_io_pairs": 3,
}

def gate(bundle: dict, sample_bytes: bytes) -> list[str]:
    problems = []
    for field in POLICY["required"]:
        if bundle.get(field) in (None, "", []):
            problems.append(f"missing:{field}")
    actual_hash = hashlib.sha256(sample_bytes).hexdigest()
    # 报告中的哈希必须与实际样本一致，保证复核者拿到的是同一份二进制
    if bundle.get("binary_sha256") != actual_hash:
        problems.append("hash_mismatch")
    if len(bundle.get("io_pairs", [])) < POLICY["min_io_pairs"]:
        problems.append("io_pairs_lt_3")
    # 每条加固必须带验证结果，未复核的修复不能写成已关闭
    for fix in bundle.get("fixes", []):
        if fix.get("verified") is not True:
            problems.append(f"fix_unverified:{fix.get('id', 'unknown')}")
    return problems

sample = b"synthetic-own-binary-fixture"
bundle = {
    "authorization": "self-owned-lab",
    "binary_sha256": hashlib.sha256(sample).hexdigest(),
    "algorithm": "xor-rolling-demo",
    "io_pairs": [{"in": "a", "out": "1"}, {"in": "b", "out": "2"}, {"in": "c", "out": "3"}],
    "fixes": [{"id": "F-01", "verified": True}, {"id": "F-02", "verified": True}],
    "tool_versions": ["python-3.11", "pe_profile-1"],
}
issues = gate(bundle, sample)
print(
    f"EVIDENCE_GATE={'PASS' if not issues else 'FAIL'} fields=6 "
    f"hash_match={str('hash_mismatch' not in issues).lower()} fixes={len(bundle['fixes'])}"
)
raise SystemExit(1 if issues else 0)
```

预期输出：

```text
EVIDENCE_GATE=PASS fields=6 hash_match=true fixes=2
```

#### Lv3｜准上线加固清单（Production Readiness Gate）

- [ ] **授权与范围**：仅分析自建程序、开源项目或取得书面授权的样本；报告中固定写明授权类型、样本 SHA256 与来源，不绕过 license、不提供未授权补丁或破解步骤。
- [ ] **配置隔离**：分析环境使用隔离虚拟机或专用目录，工具配置、符号路径与样本哈希写入 `tooling.lock`；不把真实密钥、用户数据或内部二进制提交进仓库。
- [ ] **可观测**：每条证据记录工具名与版本、命令行、样本哈希、时间与复核人；汇编与日志摘录先脱敏，置信度明确区分“已确认”和“待核实”。
- [ ] **稳定性**：解析脚本限制文件大小与节区上限，异常输入返回可读错误而非崩溃；调试器与反汇编步骤只读快照，原始样本保留只读副本便于重复核验。
- [ ] **交付与回滚**：风险分为静态可定位、动态可篡改与服务端缺失鉴权三类，每项加固写明文件行号、验证命令与回归结果；修复失败可回到原始快照重放。
- [ ] **CI 门禁**：把证据包字段完整性、样本哈希一致、至少 3 组输入输出核验与修复回归接入本地验收脚本，未通过不得生成“已关闭”结论。

**可测验收**：① 无参数运行 `pe_profile.py` 与读取本机系统 PE 文件均能输出正确 `arch`、`sections` 与 64 位哈希；② 修改报告中的 `binary_sha256` 或把任意修复标为未验证，`evidence_gate.py` 立即返回非零并给出具体失败字段。

简历量化表述：产出 1 套 Windows 自有程序逆向复盘与证据门禁，覆盖 3 组输入输出核验，并把哈希不一致与未复核修复 100% 拦截。

## 附录与自测

### 附录 A：工具清单与官方入口 `【核心必学】`

| 工具 | 用途 | 官方入口 |
| :--- | :--- | :--- |
| x64dbg | Windows 开源动态调试器 | https://x64dbg.com/ |
| Ghidra | 开源反汇编与反编译平台 | https://ghidra-sre.org/ |
| PE-bear | PE 结构与头部解析 | https://github.com/hasherezade/pe-bear |
| Detect It Easy (DIE) | 查壳/查编译器/熵值分析 | https://github.com/horsicq/Detect-It-Easy |
| PEStudio | PE 静态指标体检 | https://www.winitor.com/ |
| Sysinternals（Sigcheck/ProcMon/Strings） | 签名校验、行为监控、字符串提取 | https://learn.microsoft.com/sysinternals/ |
| ILSpy / ilspycmd | .NET 反编译与项目导出 | https://github.com/icsharpcode/ILSpy |
| pyinstxtractor / pycdc | PyInstaller 提取与 `.pyc` 反编译 | https://github.com/extremecoders-re/pyinstxtractor |
| GoReSym | Go 二进制符号恢复 | https://github.com/mandiant/GoReSym |
| UPX | 压缩壳识别与解包 | https://upx.github.io/ |

> 下载上述工具后均须核对官方 Releases 页面公布的 `SHA256`；参数与版本支持情况以官方最新文档为准。

### 附录 B：高频名词速查与自测 10 问 `【核心必学】`

| 名词 | 一句话释义 |
| :--- | :--- |
| PE | Windows 可执行文件格式（`.exe`/`.dll`/`.sys`） |
| 节区（Section） | PE 内部按权限用途切块：`.text`/`.rdata`/`.data`/`.rsrc` |
| IAT / EAT | 导入地址表（借用外部函数）/ 导出表（对外提供函数） |
| OEP | 原始入口点，程序真正开始执行的指令地址（含脱壳后真实入口） |
| RVA / VA | 相对虚拟地址（相对 `ImageBase`）/ 绝对虚拟地址 |
| 调用约定 | 参数传递、栈清理与寄存器保存规范（Microsoft x64 为 `RCX/RDX/R8/R9`） |
| vtable | C++ 虚函数表，实现运行时多态，指针位于对象首部 |
| Patch | 直接改动二进制字节，会破坏数字签名并可能触发自校验 |
| Packer | 压缩或加密封装层，运行时由 stub 解压到内存执行 |
| Obfuscation | 保持语义不变的前提下降低代码可读性的变换 |

#### 10 道核心概念核查问答

1. **为什么 `strings` 搜不到某款中文软件的弹窗文案？**  
   Windows 原生 API 多使用 UTF-16LE 宽字符存储字符串，需加 `-el` 参数扫描；若仍无结果，可能存在运行时拼接或加密存储。
2. **PE 文件里 `TimeDateStamp` 能否作为确定编译时间的唯一证据？**  
   不能。可复现构建或人为修改均可改变该字段，须结合签名时间戳与文件来源交叉验证。
3. **x64dbg 里看到 `test eax, eax` 后跟 `je`，跳转发生时 `EAX` 是多少？**  
   `test eax, eax` 计算 `EAX & EAX`，结果为 0 时置 `ZF=1`，因此 `je` 发生代表 `EAX == 0`。
4. **为什么 `jl` 和 `jb` 不能互换理解？**  
   `jl` 用于有符号整数比较（关注 `SF != OF`），`jb` 用于无符号整数比较（关注 `CF == 1`），涉及 `0x80000000` 以上数值时结论相反。
5. **软件断点为何有时导致程序直接退出？**  
   软件断点会把指令首字节改为 `0xCC`，改动 `.text` 字节会被自校验/CRC 检测捕获；可改用不改字节的硬件执行断点。
6. **Ghidra 里看到 `IsDebuggerPresent` 就等于恶意程序吗？**  
   不是。MSVC 默认 CRT 异常处理代码常会导入并调用该 API，需结合调用上下文及行为特征判断。
7. **为什么 `MSVC x64` 调用函数前常见 `sub rsp, 28h`？**  
   `0x20` 是调用约定强制预留的 Shadow Space，额外 `0x08` 用于抵消 `call` 压入返回地址造成的偏差，保证被调函数内 `RSP` 按 16 字节对齐。
8. **RVA 与磁盘 Raw Offset 相等吗？**  
   通常不相等。内存按 `SectionAlignment`（常 `0x1000`）对齐，磁盘按 `FileAlignment`（常 `0x0200`）对齐，需按所在节区换算。
9. **发现一个 `exe` 的 `.text` 节熵值高达 7.9 且导入表只有 `LoadLibraryA`/`GetProcAddress`，说明什么？**  
   高度提示文件被加壳或加密打包，运行时会动态解密代码并解析所需 API。
10. **桌面软件防篡改最根本的工程防线是什么？**  
    将核心授权、密钥与敏感计算迁移到受控服务端，客户端仅保留最小权限短期令牌、强数字签名与基础编译器安全护甲。

#### R3 定向补强 · desktop-reverse-engineering-lab

##### 反适用边界：什么时候不要用
涉及 DRM、许可校验、付费墙、未公开密钥、竞争软件或嵌入个人数据的客户端，没有明确授权一律改用供应方 SDK、公开协议或安全研究协作渠道。即便软件免费，也可能禁止改包与再分发；补丁绕过登录也不能当互操作证据。调试器能跳过分支不等于理解业务，合法目标也应先尝试日志、源码、符号和崩溃报告。不得在真实业务机器关杀软、运行来源不明插件或连接生产服务；恶意样本研究必须隔离并考虑法律链。

##### 最小实践闭环：恢复一个自有程序缺失符号
用自己写的小型状态机程序，编译时剥离符号，先记录可观察输入输出。用反汇编识别主函数与跳转，在虚拟机中下断点，对照寄存器与内存；再编译带调试符号版本验证猜测。完成证据包括二进制哈希、平台和工具版本、函数命名依据、控制流/调用表、每个输入路径的分支与副作用、预测错误及原因、可复现分析命令和防御修复；如果无法合法取得样本或调试环境，只做格式解析与流程计划，不修改任何第三方可执行文件。最终提出兼容性建议与可验证补丁，不交付绕过保护的修改器。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

- **先字符串与导入表，后读汇编**：大多数定位问题都能从报错文案或特定系统 API 的 XREF 快速锁定目标函数。
- **单变量验证**：每次仅修改一处假设、记录前后状态并立即复核，避免同时改动多处导致无法归因。
- **记录未解决疑问**：将暂未看懂的函数地址、寄存器疑问写入分析笔记，复查前后文或换动静视角核对。

### 二、新人常见失误与排障顺序

| 现象 | 常见真因 | 排查顺序 |
| :--- | :--- | :--- |
| 启动即退出 | 缺失运行库、反调试检测或文件自校验 | 核查 `ProcMon` 退出码/缺失 DLL → 入口点跟进首段判断 |
| 断点无法命中 | 目标尚未解压/动态加载或选错位宽调试器 | 用 DIE 确认 32/64 位 → 改用硬件/内存断点或 DLL 加载断点 |
| Patch 后拒跑 | 破坏 Authenticode 或程序自身 Hash 校验 | 恢复原始备份 → 改用运行时修改内存验证思路 |
| Ghidra 反编译混乱 | 架构/基址错误、加壳或函数边界识别异常 | 重验 DIE 信息 → 手动按 `D`/`C`/`F` 修正函数定义 |
| 找不到 `main` | Go/Rust/GUI 或 CRT 包装入口 | 从 `EntryPoint` 跟踪或先用 GoReSym 恢复符号 |

### 三、随身工具箱

`x64dbg` · `Ghidra` · `PE-bear` · `DIE` · `PEStudio` · `Sigcheck` · `ProcMon` · `strings` · `ILSpy/ilspycmd` · `GoReSym` · `UPX` · `VS Code` · 一台断网可回滚快照虚拟机。

### 四、动手验收标准

对一个自己编写并编译的 C/C++ 小程序，不联网、不偷看源码，能在 30 分钟内给出：① 文件架构与导入表摘要；② 成功分支的判断汇编片段；③ 反推的等价 C 逻辑与验证输入；④ 至少两条服务端或编译器加固建议。

## 新增互动实验与配图说明

本课保留原 24 课正文结构不变，新增 PE 节区权限、导入能力组合与隔离分析步骤三合一线下实验。工具只处理合成输入或本地自有样本的摘要，不加载、不执行、不联网。课堂配图：后续新增豆包占位图 `P-306` 对应 DOS/PE 头与 `.text`、`.rdata`、`.data`、`.rsrc` 布局及异常节熵提示，见页面底部占位卡。

<!-- WIDGET:pe_section_lab -->


### 精通级毕业验收项目与交付标准（Windows 桌面软件逆向实战实验课：PE → x64dbg → Ghidra → 授权逻辑）

- **综合实战任务**：仅在授权样本/自有程序上完成「静态结构梳理 → 动态/流量取证 → 防护加固建议」闭环。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：严格遵守授权范围与离线隔离分析，禁作外挂或破解商业软件。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 结论必须有地址、字节、报文或日志证据支撑，区分事实与推断 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 凭工具猜结果就下结论，跳过哈希保全与环境隔离 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
