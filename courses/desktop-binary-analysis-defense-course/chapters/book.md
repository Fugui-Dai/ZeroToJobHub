# 电脑端软件二进制分析、崩溃排障与恶意样本取证（Windows / Linux / macOS）


> **合法与防御边界声明**：本课程严格服务于**自有桌面软件编译调试、线上崩溃转储排障、蓝队隔离沙箱恶意样本取证（威胁情报与 YARA 检测）以及软件正向安全加固**。严禁将任何二进制分析技术用于商业软件破解、注册机制作、绕过 DRM/授权限制或未经授权的漏洞挖掘与攻击。

> **主流开发与分析工具**：Ghidra / IDA Free / GDB / LLDB / WinDbg / radare2（Rizin）+ VS Code（编写 Python/C 辅助脚本，仅限自有或授权样本）。下载官方工具后先用 `sha256sum` / `Get-FileHash` 核验官方 Releases `SHA256`（参数与版本特性以官方最新文档为准）。

## 阶段一：桌面端三大可执行文件深度解剖（第 1–6 课）

### 三大平台可执行容器总览对比表

| 维度 | Windows PE | Linux ELF | macOS Mach-O |
| :--- | :--- | :--- | :--- |
| 文件魔数（Hex） | `4D 5A` (`MZ`) + `50 45 00 00` (`PE\0\0`) | `7F 45 4C 46` (`\x7fELF`) | `CF FA ED FE` (64B LE) / `CA FE BA BE` (Fat) |
| 关键头部结构 | DOS / COFF / Optional Header | ELF Header + Program/Section Headers | Mach Header + Load Commands |
| 代码与只读数据节 | `.text` / `.rdata` | `.text` / `.rodata` | `__TEXT,__text` / `__TEXT,__cstring` |
| 全局读写数据节 | `.data` | `.data` / `.bss` | `__DATA,__data` / `__DATA,__bss` |
| 动态链接表 | IAT / INT / EAT | `.plt` / `.got` / `.got.plt` / `.dynsym` | `__la_symbol_ptr` / bind opcodes |
| 签名与元数据 | Authenticode (`DataDirectory[4]`) | 发行版 GPG / ELF `.note.gnu.build-id` | `LC_CODE_SIGNATURE` + Notarization |
| 系统自带只读工具 | `dumpbin`、`sigcheck` | `readelf`、`objdump`、`nm` | `otool`、`lipo`、`codesign`、`nm` |

### 第 1 课 Windows PE 文件全景：DOS 头、NT 头与节区布局 `【核心必学】`

PE（Portable Executable）是 Windows `.exe`/`.dll`/`.sys` 的标准容器：
- **DOS 头（偏移 `0x00`，64B）**：魔数 `MZ`；偏移 `0x3C` 的字段 `e_lfanew` 指向真正的 NT 头起始位置。
- **NT 头（`PE\0\0`）**：包含 COFF 头（目标架构 `Machine`、节区数、时间戳）与 Optional Header（`PE32` 为 `0x10B`、`PE32+` 为 `0x20B`、入口点 `AddressOfEntryPoint`、加载基址 `ImageBase`、子系统与 16 项 `DataDirectory`）。
- **节表与节区（Sections）**：每个 `IMAGE_SECTION_HEADER` 占 40 字节，描述 `.text`（代码）、`.rdata`（只读常量与导入表）、`.data`（已初始化全局量）、`.rsrc`（图标/菜单/版本）。

#### RVA 与文件偏移（Raw Offset）实算

```text
FileOffset = PointerToRawData + (RVA - VirtualAddress)

示例：某 64 位 PE 的 .text 节：VirtualAddress = 0x1000, PointerToRawData = 0x0400, VirtualSize = 0x3500
某崩溃地址 = ImageBase (0x140000000) + RVA (0x1240)
则对应磁盘字节位置：FileOffset = 0x0400 + (0x1240 - 0x1000) = 0x0640
```

只读核查命令（Visual Studio Developer Command Prompt）：

```powershell
dumpbin /headers demo.exe
dumpbin /summary demo.exe
```

**常见避坑**：硬盘文件对齐（`FileAlignment`，常为 `0x200`）与内存页对齐（`SectionAlignment`，常为 `0x1000`）不同，不能把 RVA 直接当作磁盘偏移在 Hex 编辑器里跳转。

### 第 2 课 PE 导入表（IAT）与导出表（EAT）：一眼看穿程序的能力清单 `【核心必学】`

程序访问文件、网络、注册表或加密均需调用系统 DLL 函数。**IAT（导入地址表）**记录外部依赖，**EAT（导出表）**列出 DLL 对外暴露的函数。此外，将导入的“DLL+函数名”序列化后计算的 MD5 称为 **`imphash`**，蓝队常用其快速聚类同一编译家族的样本。

```powershell
dumpbin /imports demo.exe
dumpbin /exports mylib.dll
```

#### 典型 Windows API 能力与蓝队误报判读

| API 组合示例 | 表面能力 | 正常软件语境 | 异常可疑语境 |
| :--- | :--- | :--- | :--- |
| `CreateFileW` / `WriteFile` | 文件读写 | 几乎所有桌面软件 | 配合 `FindFirstFileW` 批量改写扩展名 |
| `WinHttpSendRequest` / `WSAStartup` | HTTP / Socket 联网 | 客户端、更新器 | 声称纯离线计算器却携带完整网络栈 |
| `VirtualAllocEx` + `WriteProcessMemory` + `CreateRemoteThread` | 跨进程内存操作 | 调试器、性能分析器 | 无签名未知程序同时导入此三件套 |
| `LoadLibraryA` + `GetProcAddress`（且其余导入极少） | 运行期动态解析 | 插件宿主 | 配合高熵节区（> 7.2）隐藏真实 API 能力 |
| `RegSetValueExW` | 写注册表 | 安装器、设置持久化 | 写入 `Run` 键指向 `Temp`/`AppData` |

> 补充：延迟加载 DLL 记录在 **Delay-Load Import Table（`DataDirectory[13]`）** 中，只检查常规 IAT 时可能遗漏这部分外部调用。

### 第 3 课 Linux ELF 文件结构：链接视图（Section）vs 运行视图（Segment） `【核心必学】`

ELF 为**链接/分析视图（Section 节）**与**运行/加载视图（Segment 段）**双视角设计：链接器按细粒度节区（`.text`、`.rodata`、`.data`、`.bss`、`.symtab`）组织；内核加载器只关心 `Program Headers` 描述的大块权限段。

```bash
# 查看 ELF 头、运行时段表（Segments）、节区表（Sections）与 Build-ID
readelf -h ./my_app
readelf -l ./my_app
readelf -S ./my_app
readelf -n ./my_app
```

#### 关键 ELF Program Header 类型表

| 段类型 | 含义 | 安全检查要点 |
| :--- | :--- | :--- |
| `PT_LOAD` | 须映射进内存的代码/数据段 | 检查 Flags：应严格区分 `R E`（代码）与 `RW`（数据）；出现 `RWE` 违背 `W^X` |
| `PT_DYNAMIC` | 动态链接元数据入口 | 含 `DT_NEEDED`（依赖 `.so` 列表） |
| `PT_INTERP` | 动态链接器路径（如 `/lib64/ld-linux-x86-64.so.2`） | 若缺失，多为静态链接二进制 |
| `PT_GNU_STACK` | 栈内存权限声明 | 须为 `RW`（不可执行 NX）；若为 `RWE` 属高危构建缺陷 |
| `PT_GNU_RELRO` | 启动后须改为只读的重定位区 | 配合 `BIND_NOW` 实现 Full RELRO 防 GOT 篡改 |

**符号表区别**：`.symtab` 存完整开发符号（Release 版常被 `strip` 删除）；`.dynsym` 为动态链接必需导出/导入符号（运行时依赖，无法被完全剥离）。

### 第 4 课 ELF 动态链接机制：PLT 与 GOT 延迟绑定原理 `【进阶精通】`

```text
首次调用 printf@plt（Lazy Binding 延迟绑定）
  call printf@plt ──► jmp [GOT[printf]] ──► (未解析，跳回 PLT 桩)
                                              ──► ld.so 按符号名解析 libc 真实地址
                                              ──► 回填 GOT[printf] 并跳转执行

第二次及以后调用 printf@plt
  call printf@plt ──► jmp [GOT[printf]] ──► 一步直达 libc::printf

Full RELRO（编译参数 -Wl,-z,relro,-z,now）
  进程启动阶段即由 ld.so 一次解析全部符号并把 GOT 映射为只读（杜绝运行期覆写）
```

静态阅读自有 Linux 程序时，看到 `call printf@plt` 代表通过过程链接表跳板调用外部动态库函数，而非业务代码内部函数。安全构建中建议始终启用 **Full RELRO**。

### 第 5 课 macOS Mach-O 格式、Fat 通用二进制与代码签名 `【核心必学】`

macOS 同时支持 Intel (`x86_64`) 与 Apple Silicon (`arm64`)，Universal / Fat 二进制通过 `Fat Header` 索引多个架构切片。核心元数据通过一系列 **Load Commands** 描述：

| Load Command | 作用 | 分析/审计关注点 |
| :--- | :--- | :--- |
| `LC_SEGMENT_64` | 映射 `__PAGEZERO`、`__TEXT`、`__DATA`、`__LINKEDIT` | 核查段权限（`initprot`/`maxprot`） |
| `LC_LOAD_DYLIB` | 依赖的 `.dylib` 与系统 `.framework` | 排查异常外部动态库路径（如可疑 `@rpath`） |
| `LC_MAIN` | 程序入口偏移（替代早期 `LC_UNIXTHREAD`） | 定位主入口地址 |
| `LC_CODE_SIGNATURE` | 指向签名哈希目录与 Entitlements | 验证官方签名完整性与权限声明 |
| `LC_ENCRYPTION_INFO_64` | App Store 加密标志位 | 判定是否受 FairPlay 保护 |

macOS 只读核查命令（用于自有或授权应用）：

```bash
lipo -info /path/to/MyApp                      # 核查架构切片
otool -L /path/to/MyApp                        # 核查动态库依赖
otool -hv /path/to/MyApp                       # 核查 Mach-O 头标志（如 PIE）
codesign -dv --verbose=4 /path/to/MyApp        # 核查签名主体、Team ID 与运行时加固标志
codesign -d --entitlements :- /path/to/MyApp   # 查看授权能力清单（Entitlements）
```

### 第 6 课 资源节、版本元数据与数字签名核验（Authenticode / Cert） `【核心必学】`

PE 的 `.rsrc` 资源节中图标、公司名、版本号等描述信息均可被任意篡改仿造，**仅密码学数字签名校验具备防篡改效力**。

```powershell
# PowerShell 核验 Authenticode 数字签名状态与颁发机构
Get-AuthenticodeSignature "C:\Windows\System32\notepad.exe" |
  Format-List Status, StatusMessage, @{N='Subject';E={$_.SignerCertificate.Subject}}, @{N='NotAfter';E={$_.SignerCertificate.NotAfter}}
```

签名核验 4 个常见误区：
- **证书过期但带有效时间戳（Timestamp）**：只要签名时刻处于证书有效期内且反签时间戳有效，系统通常仍认可该历史签名有效。
- **自签名证书**：虽可完成哈希校验，但根证书不在受信任列表内（`UnknownError`），不具备公开身份背书。
- **签名被吊销或篡改后未重签**：分别提示吊销状态或 `HashMismatch`，须立刻停止运行并溯源分发渠道。
- **只看弹窗厂商名不看证书链**：应核对 `SignerCertificate.Subject` 与官方公布的发布者全称是否一致。

## 阶段二：新手看得懂的 x86-64 与 ARM64 汇编读图法（第 7–12 课）

### 第 7 课 别被几百条指令吓住：日常读图只需先背这 12 条高频汇编 `【核心必学】`

#### x86-64 寄存器位宽别名关系

```text
64-bit:  [                    RAX                    ]
32-bit:                       [         EAX          ]  (写 EAX 会自动将高 32 位清零！)
16-bit:                                  [    AX     ]
 8-bit:                                  [ AH ][ AL  ]
```

四类核心高频指令（Intel 语法，目标操作数在左，源在右）：

| 类别 | 高频指令 | 作用 | 阅读提示 |
| :--- | :--- | :--- | :--- |
| 数据搬运 | `mov` / `lea` / `push` / `pop` | 复制、算有效地址不访存、栈操作 | `lea eax, [rcx+rcx*2]` 常用于替代 `imul *3` |
| 算术逻辑 | `add` / `sub` / `xor` / `and` / `or` / `shl` / `shr` | 基础计算与位操作 | `xor eax, eax` 为寄存器清零惯用法 |
| 比较测试 | `cmp a, b` / `test a, b` | 更新标志位（`a-b` / `a&b`），不改操作数 | `test eax, eax` 常紧跟 `je`/`jne` 判布尔值 |
| 控制流 | `jmp` / `je`/`jne`/`jg`/`jl`/`ja`/`jb` / `call` / `ret` | 跳转、函数调用与返回 | 区分有符号（`g/l`）与无符号（`a/b`）跳转 |

### 第 8 课 分支与循环在汇编里长什么样？（只看自有 C 编译产物） `【核心必学】`

高级控制结构编译后的典型 CFG（控制流图）模式：

```asm
; 1. if (x > 10) { foo(); }   —— 反条件跳过
cmp   edi, 10
jle   .after_if              ; 若 x <= 10 直接跳过 if 体
call  foo
.after_if:

; 2. for (int i = 0; i < n; i++) —— 尾部或顶部回边箭头（形成 CFG 环）
xor   ebx, ebx               ; i = 0
.loop:
cmp   ebx, r12d              ; i < n ?
jge   .done
; ... 循环体 ...
inc   ebx
jmp   .loop
.done:

; 3. switch (密集连续值) —— 间接跳转表（Jump Table）
cmp   edi, 5
ja    .default               ; 无符号越界直接落入 default（同时挡住负数！）
lea   rax, [rip + .jtable]
jmp   qword ptr [rax + rdi*8]
```

**阅读策略**：先看函数控制流图整体轮廓（分叉 = 条件、回边 = 循环、密集扇出 = `switch`、调用外部 API 节点 = 能力锚点），最后才细读局部指令细节。

### 第 9 课 函数调用约定（Calling Conventions）与栈帧解剖 `【核心必学】`

| 平台与架构 | 整型/指针参数寄存器 | 浮点参数 | 返回值 | 非易失寄存器（Callee-saved） | 特殊栈约定 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Linux / macOS x86-64**（System V） | `RDI, RSI, RDX, RCX, R8, R9` | `XMM0–XMM7` | `RAX` | `RBX, RBP, RSP, R12–R15` | 栈顶下方有 **128B Red Zone**（叶函数可用） |
| **Windows x86-64**（Microsoft x64） | `RCX, RDX, R8, R9` | `XMM0–XMM3` | `RAX` | `RBX, RBP, RDI, RSI, RSP, R12–R15, XMM6–15` | 调用者预留 **32B Shadow Space** |
| **ARM64 / AArch64**（AAPCS64） | `X0–X7` | `V0–V7` | `X0`（及 `X1`） | `X19–X28, X29(FP), X30(LR), SP` | `SP` 必须严格 16 字节对齐 |

**快速读参技巧**：在 `call` 之前看参数寄存器装入了什么（字符串地址、长度、句柄），在 `call` 之后看 `RAX` / `X0` 是否立即进入 `test`/`cbz` 分支。

### 第 10 课 ARM64 汇编快速入门：Apple Silicon 与移动/服务器统一底座 `【核心必学】`

ARM64（AArch64）采用 RISC 定长 **4 字节**指令，通用寄存器 `X0–X30`（64 位）及其低 32 位视图 `W0–W30`，零寄存器 `XZR`/`WZR`，栈指针 `SP`，帧指针 `X29(FP)`，返回链接寄存器 `X30(LR)`。

#### x86-64 与 ARM64 高频指令对照表

| 动作 | x86-64（Intel） | ARM64（AArch64） | 说明 |
| :--- | :--- | :--- | :--- |
| 寄存器清零 | `xor eax, eax` | `mov w0, wzr` 或 `mov w0, #0` | `wzr` 恒读作 0 |
| 加载/写回内存 | `mov eax, [rdi+8]` | `ldr w0, [x0, #8]` / `str w0, [x0, #8]` | Load/Store 架构不能直接算内存 |
| 算术三操作数 | `add eax, edx` | `add w0, w1, w2` | 源操作数保留，无需先覆盖 `mov` |
| 保存/恢复栈帧 | `push rbp; mov rbp, rsp` | `stp x29, x30, [sp, #-16]!` / `ldp` | `!` 表示前变址更新 `SP` |
| 地址计算（PIC） | `lea rax, [rip+off]` | `adrp x0, page; add x0, x0, :lo12:sym` | 两条指令拼出 4KB 页内绝对地址 |
| 判零即跳 | `test eax, eax; jz lbl` | `cbz w0, lbl`（非零 `cbnz`） | 合并测试与跳转 |
| 调用/返回 | `call func` / `ret` | `bl func`（写 `X30`） / `ret`（跳 `X30`） | 需再调子函数时务必先保存 `X30` |

### 第 11 课 结构体、数组与 C++ 虚函数表在二进制里怎么排布？ `【进阶精通】`

```c
// 64 位常见对齐规则示例：成员按自身大小自然对齐，结构体总大小为最大成员对齐数的倍数
struct User {
    char   role;      // +0x00 (1B)
    // pad 3B         // +0x01..0x03（为 int id 按 4B 对齐）
    int    id;        // +0x04 (4B)
    double balance;   // +0x08 (8B)
};                    // sizeof(struct User) == 16 bytes
```

```text
C++ 多态对象内存布局（64 位）              虚函数表 vtable（只读节）
+-----------------------+ +0x00            +-----------------------+ +0x00
| void **vtable         | ───────────────► | &Derived::init        |
+-----------------------+ +0x08            +-----------------------+ +0x08
| int status            |                  | &Derived::process     |
+-----------------------+                  +-----------------------+
```

遇到反复出现的 `[reg + 0x08]`、`[reg + 0x10]` 访问模式时，在分析器中新建结构体并套用类型，可一次性净化整个模块的反编译伪代码。若看到对象首部解引用后间接 `call [rax + offset]`，即典型虚函数多态分派。

### 第 12 课 认识符号修饰（Name Mangling）与还原工具 `c++filt` `【核心必学】`

| 语言 / 编译器 | 修饰符号示例 | 还原后签名 | 还原工具 |
| :--- | :--- | :--- | :--- |
| Itanium C++ ABI (GCC/Clang) | `_ZN4Calc3addEii` | `Calc::add(int, int)` | `c++filt` / `llvm-cxxfilt` |
| MSVC C++ ABI (Windows) | `?add@Calc@@QEAAHHH@Z` | `public: int Calc::add(int, int)` | `undname`（VS 自带） |
| Rust v0 / Legacy | `_RNvCs...` / `_ZN...` | `crate::mod::fn` | `rustfilt` / 新版 `c++filt` |
| Go | `main.computeHash` | 直接可读包名.函数名 | GoReSym / Ghidra 符号恢复 |

```bash
# Linux / macOS 只读还原修饰名
c++filt _ZN4Calc3addEii
```

## 阶段三：主流分析技术全景与官方崩溃排障实战（第 13–18 课）

### 第 13 课 主流静态分析平台原理与合法选型（Ghidra / IDA / Binary Ninja / Rizin） `【核心必学】`

| 平台 | 许可与获取 | 中间表示（IR）与强项 | 适用人群与场景 |
| :--- | :--- | :--- | :--- |
| **Ghidra** | 免费开源（Apache 2.0） | Sleigh / P-Code；内置多架构反编译、协作服务器 | 自学、教学、蓝队样本取证首选 |
| **IDA Pro / Free** | 商业授权 / 免费版（限条款） | Hex-Rays（商业版）；FLIRT 签名成熟、交互流畅 | 商业安全实验室与专业研究 |
| **Binary Ninja** | 商业/免费版（以官方为准） | LLIL / MLIL / HLIL 多层 IR 清晰 | 自动化程序分析与脚本研发 |
| **radare2 / Rizin + Cutter** | 免费开源 | 极强命令行管道脚本能力；Cutter 提供 GUI | 批量自动化初筛与 CI 集成 |

始终从各工具官网或官方 GitHub Releases 获取安装包并校验 `SHA256`，拒绝不明网盘打包的所谓“破解版”，防范针对分析人员的供应链投毒。

### 第 14 课 反编译器内部是怎么工作的？（IR 中间表示、SSA 与交叉引用 XREF） `【进阶精通】`

```text
原始机器码字节
  │ 1. 解码与递归反汇编（区分代码与数据）
  ▼
IR 中间表示（如 Ghidra P-Code / LLVM-like 抽象指令）
  │ 2. 控制流图（CFG）恢复 & 函数边界判定
  ▼
SSA（静态单赋值）优化（常量传播、死代码消除、寄存器重命名）
  │ 3. 数据类型推导 & 调用约定匹配
  ▼
结构化恢复（if/else/for/switch）──► 类 C 伪代码输出
```

常见反编译伪代码失真警示（遇到异常必切回真实汇编核对）：
- **有符号/无符号混淆**：将无符号比较显示为 `int < 0`。
- **栈变量别名合并**：多个复用同一栈槽的局部变量被合成一个奇怪名字 `local_18`。
- **尾调用优化（Tail Call）**：`jmp func_b` 替代了 `call func_b; ret`，伪代码可能误显示为内联跳转或少了一层返回。
- **死代码误裁**：未识别的手写汇编/特殊寄存器副作用被 SSA 误判无用。

### 第 15 课 用 GDB / LLDB 动态调试你自己的 C/C++ 程序 `【核心必学】`

#### 三大官方调试器常用命令对照表（仅调试自有编译程序）

| 操作 | GDB（Linux） | LLDB（macOS/Linux） | WinDbg（Windows） |
| :--- | :--- | :--- | :--- |
| 在 `main` 下断 | `b main` | `b main` | `bp my_app!main` |
| 启动运行 | `run` (`r`) | `run` (`r`) | `g` |
| 单步步过（指令） | `nexti` (`ni`) | `ni` | `p` |
| 单步步入（指令） | `stepi` (`si`) | `si` | `t` |
| 内存写入监视点 | `watch *(int*)0x...` | `watch set expr ...` | `ba w4 0x...` |
| 查看寄存器 | `info registers` | `register read` | `r` |
| 查看调用栈 | `backtrace` (`bt`) | `bt` | `kp` |
| 内存 Hex 查看 | `x/16bx $rsp` | `x/16bx $sp` | `db rsp L10` |

```bash
# Linux 自有程序带调试信息编译与 GDB 演练
gcc -O0 -g hello_debug.c -o hello_debug
gdb -q ./hello_debug -ex "b main" -ex "run" -ex "disassemble" -ex "info registers rax rdi rsp"
```

### 第 16 课 Windows 官方调试与线上崩溃排障：WinDbg 与 `.dmp` 蓝屏/闪退分析 `【核心必学】`

用户端发生未捕获异常时生成的 **Minidump（`.dmp`）** 保留了崩溃瞬间线程上下文、异常码与栈内存。能否精确还原源码行号，取决于 **`.pdb` 符号文件与崩溃模块内部记录的 `GUID + Age` 是否完全匹配**。

```text
# WinDbg 崩溃转储标准排查指令序列
.sympath srv*C:\Symbols*https://msdl.microsoft.com/download/symbols;C:\MyApp\pdbs
.reload /f
!analyze -v          # 自动输出异常代码（如 0xC0000005 访问违例）、故障模块与堆栈
.ecxr                # 切换到引发异常时的准确寄存器与指令上下文
lmvm my_app          # 检查加载模块版本、时间戳、基址与 PDB 是否匹配
~*kb                 # 查看全部线程调用栈（排查死锁）
```

工程留存规范：每次正式构建 Windows 发布版时，按 `版本号 + Git Commit + SHA256` 将 `.pdb` 归档至**私有受控符号服务器**（严禁随公开发行包分发，亦不可随意删除）。

### 第 17 课 Linux 线上 Core Dump 排障与 `addr2line` 符号化还原 `【核心必学】`

```bash
# 1. 构建发布阶段抽离独立 DWARF 调试符号并保留 Build-ID
objcopy --only-keep-debug ./app ./app.debug
strip --strip-debug --strip-unneeded ./app
objcopy --add-gnu-debuglink=./app.debug ./app

# 2. 校验主程序与调试文件 Build-ID 是否完全一致
readelf -n ./app ./app.debug | grep -A1 "Build ID"

# 3. 线上崩溃拿到地址 0x401189 后离线符号化还原源码行号
addr2line -f -C -e ./app.debug 0x401189

# 4. 配合 core 文件查看完整堆栈与局部变量
gdb -q ./app ./core.12345 -ex "set debug-file-directory ." -ex "bt full" -ex "quit"
```

安全警示：Core Dump 包含崩溃进程完整虚拟内存，可能夹带会话令牌、数据库密码或用户隐私数据；生产环境须严格限制目录权限、禁止随意拷贝或外传，并配合 `coredumpctl` 配额定期清理。

### 第 18 课 交互实验室：桌面端二进制结构对照、防护核对与 YARA 规则生成 `【核心必学】`

在下方离线交互工具中切换 3 个标签页：① 横向对比 PE / ELF / Mach-O 结构与合法工具；② 核对自有程序的编译防护基线；③ 练习生成规范的蓝队防御性 YARA 规则骨架。

<!-- WIDGET:desktop_binary_inspector -->

- 桌面二进制防御分析先看结构和可疑行为，不急着运行。 PE 看 DOS/NT 头、节区、导入/导出、时间戳、签名和资源；ELF 看段、动态依赖、符号、rpath、RELRO/NX/PIE 等加固；Mach-O 看加载命令和签名。
- 用 `file`、`xxd`、`readelf -h/S/d`、`objdump -d`、`strings -n 8`、`pefile`、`sigcheck` 等静态查看；计算 SHA-256 和 imphash 做样本标识，观察入口点、导入 API（如网络、加密、进程注入相关）、节区熵和签名是否有效。
- 高熵不自动等于恶意，可能只是压缩/加密资源，要结合路径、签名和上下文。

- YARA 规则要从行为/字符串/结构特征写，先写元数据和可解释条件，例如目标平台 `pe`、特定导入函数集合、可打印字符串和节区特征，再在正常样本上验证误报率；不要只凭一个常见字符串或文件名下结论。 生成规则后做标注、版本管理和审查，报告中区分“高置信”“可疑”“需人工”。
- 分析不可信样本要在隔离机/沙箱、禁用自动执行、保存原始证据，不访问真实账号和网络；只做授权防御和恶意样本分析，不提供免杀、绕过防护或破解步骤。 验收产出是一份样本报告：哈希、文件结构、导入、签名、字符串、YARA 规则、误报验证和处置建议。
## 阶段四：蓝队防御性恶意样本取证与现代桌面软件加固（第 19–24 课）

### 第 19 课 蓝队恶意样本静态初筛 SOP（断网安全取证流程） `【核心必学】`

| 步骤 | 执行动作（断网只读隔离环境） | 关键量化阈值 / 信号 | 产出 |
| :--- | :--- | :--- | :--- |
| 1. 隔离指纹 | 移去可执行扩展名，算 `SHA256`（PE 另算 `imphash`） | 记录原始路径与收集时间 | 唯一样本指纹 |
| 2. 魔数与签名 | `file` 验真实类型 + 验证数字签名 | 伪装双扩展名（`.pdf.exe`）、`HashMismatch`、无签名 | 真伪与身份结论 |
| 3. 节区与熵值 | 查节名、权限、熵值及尾部 **Overlay 叠加数据** | `.text`/自定义节熵值 **> 7.2**、存在 `RWX` 节 | 初步加壳/隐藏载荷判断 |
| 4. 字符串与 API | 提取 ASCII + UTF-16LE；扫导入/延迟导入 | URL/IP、Mutex、Run 键、高危注入 API 组合 | 行为能力假设 |
| 5. 威胁情报沉淀 | 仅用 `SHA256` 查情报（**严禁上传含机密内部文件！**） | 整理待封禁 IOC 与初筛评级 | 初筛取证报告 |

### 第 20 课 隔离沙箱动态行为取证：Process Monitor 与 Wireshark 留证 `【进阶精通】`

当静态分析遇到加密字符串或动态加载而受阻时，仅在专用隔离分析虚拟机执行动态观察：

隔离核查清单：
- 网络模式设为 **Host-Only**（如需观察域名请求，使用隔离网内的 `INetSim` 模拟 DNS/HTTP 响应，禁止真实出公网）。
- 关闭宿主机共享文件夹、双向剪贴板与 USB 直通。
- 启动前确认已保存干净快照 `clean-base`。
- Windows 侧用 `ProcMon`（按目标进程名过滤 `Process Create`/`CreateFile`/`WriteFile`/`RegSetValue`），Linux 侧用 `strace -f -e trace=file,network,process` 或 `auditd`，网络侧用 Wireshark/`tcpdump`。
- 采集完日志与产物哈希后立即回滚虚拟机至干净快照。

### 第 21 课 蓝队核心武器：编写高质量 YARA 特征检测规则 `【进阶精通】`

```yara
import "pe"

rule BlueTeam_Demo_Suspicious_Dropper {
    meta:
        description = "Detect lab sample exhibiting specific mutex and config marker"
        author      = "SOC_Analyst"
        severity    = "medium"
        scope       = "Authorized defensive triage"
    strings:
        $mutex   = "Global\\LabDemoMutex_2026" ascii wide
        $cfg_tag = { 43 46 47 5F 56 32 00 }
    condition:
        uint16(0) == 0x5A4D and
        filesize < 5MB and
        pe.is_pe and
        ($mutex and $cfg_tag)
}
```

#### YARA 质量与防误报核查清单

- **锚定魔数与体积上限**：优先用 `uint16(0) == 0x5A4D`（MZ）或 `uint32(0) == 0x464C457F`（ELF，注意小端序）与 `filesize < ...`，避免无界扫描拖慢 EDR。
- **避免通用短字符串**：禁止单独使用 `"http://"`、`"kernel32"`、`"CreateFile"` 或少于 4 字节的高频序列（易拖慢性能并引发海量误报）。
- **上线前白名单回归**：先对已知正常操作系统文件集与企业常用办公/业务软件目录执行试扫描，确认零误报后再推全网检测。

### 第 22 课 现代操作系统与编译器二进制防护体系（ASLR / DEP / Canary / CFI） `【进阶精通】`

| 防护机制 | Linux（GCC/Clang） | Windows（MSVC） | macOS（Clang） | 核查命令示例 |
| :--- | :--- | :--- | :--- | :--- |
| DEP / NX（数据不可执行） | 默认开启（禁 `-z execstack`） | `/NXCOMPAT` | 默认开启 | `readelf -l` 查 `GNU_STACK` 为 `RW` |
| ASLR / PIE（地址随机化） | `-fPIE -pie` | `/DYNAMICBASE /HIGHENTROPYVA` | 默认 `PIE` | `readelf -h` 为 `DYN`；`dumpbin /headers` |
| Stack Canary（栈金丝雀） | `-fstack-protector-strong` | `/GS`（默认开启） | 默认开启 | `nm` 查 `__stack_chk_fail` / `__security_cookie` |
| RELRO（只读重定位） | `-Wl,-z,relro,-z,now` | 不适用（改用 IAT 只读保护机制） | `__DATA_CONST` | `readelf -d` 查 `BIND_NOW` + `GNU_RELRO` |
| 控制流完整性（CFG/CFI） | `-fsanitize=cfi` / CET | `/GUARD:CF` | 硬件 PAC（arm64e） | `dumpbin /headers` 查 `Guard CF` |

```bash
# Linux / Clang 生产推荐加固编译选项（用于本人 C/C++ 项目）
gcc -O2 -fPIE -pie -fstack-protector-strong -D_FORTIFY_SOURCE=2 -Wl,-z,relro,-z,now my_app.c -o my_app
```

不要为追求微弱性能收益在生产构建中关闭栈保护或开启可执行栈；现代硬件下这些护甲开销极低，却是防御内存破坏的关键底线。

### 第 23 课 正向软件保护架构：为什么绝不能把校验全押在客户端本地？ `【核心必学】`

安全架构基本定理：**凡分发至用户终端运行的本地代码与存储文件，均处于不可信环境**。

| 资产 / 业务目标 | 脆弱的纯客户端设计 | 正向纵深防御架构 |
| :--- | :--- | :--- |
| 账号会员/授权校验 | 本地 `if (is_paid)` 或改写注册表时间 | 服务端权威校验，下发短期非对称签名令牌，核心数据按次鉴权 |
| 第三方 API / DB 凭证 | 二进制内硬编码 AK/SK 或数据库密码 | 客户端零长效密钥，统一经由受控后端网关或 STS 临时凭证访问 |
| 客户端更新包 | HTTP 明文下载后直接执行 | HTTPS + 官方代码签名证书验签 + `SHA256` 完整性校验 |
| 内存安全漏洞面 | 老旧 C 裸指针 + 关闭编译器防护 | 新模块优先 Rust / Go / C#；存量 C/C++ 跑 ASan/UBSan/Clang-Tidy |

### 第 24 课 毕业演练：给自己的 C/C++ 项目完成一次“构建加固 + 崩溃还原 + YARA”全流程 `【求职考证】`

仅针对本人编写的练习项目完成以下 4 项验收产物：
1. 使用第 22 课加固参数编译，生成 `strip` 发布版与独立调试符号（`app.debug` / `.pdb`），校验 `Build ID` 或 `GUID` 一致。
2. 用 `readelf -l -S -d`（或 `dumpbin /headers`）核验 `PIE`/`NX`/`RELRO`/`GS`/`CFG` 标志均已生效。
3. 在测试分支受控触发一次空指针解引用产生 `core` / `.dmp`，离线配合符号文件精确还原出错源码文件名与行号。
4. 编写 1 条基于魔数 + 体积上限 + 自定义版本标记字符串的 YARA 规则，验证命中自有程序且扫描系统目录零误报。

> **配套实战工程**：[binary-app-auditor](../../projects/binary-app-auditor/README.md) 可直接运行。建议动手：用自有 PE/ELF 练 ASLR、DEP、RWX 与 CI 门禁。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：编译自有可控崩溃程序，完成符号化回溯、构建加固检查与正负语料 YARA 误报门禁。

**Lv1｜零基础最小版（10 分钟跑通）**

最低版本：`Ubuntu 24.04`、`GCC 13+`、`GDB 15+`、`binutils 2.42+`；只分析自有源码与构建物。

建目录（exact 命令）：

```bash
mkdir -p desktop-defense/{src,bin,reports,scripts,rules,corpus} && cd desktop-defense
```

完整代码 `crash_trace.sh`：编译加固的自有样本，触发可控空指针崩溃并保存栈帧与段属性。

```bash
#!/usr/bin/env bash
set -euo pipefail

root="$PWD"
cat > "$root/src/crash_demo.c" <<'C'
#include <stdio.h>

static void crash_now(void) {
    volatile int *ptr = 0;
    *ptr = 1;
}

int main(void) {
    char marker[16] = "own-lab";
    (void)marker;
    puts("before crash");
    crash_now();
    return 0;
}
C

gcc -g -O0 -fno-omit-frame-pointer \
  -fstack-protector-strong -fPIE -pie \
  -Wl,-z,relro,-z,now -D_FORTIFY_SOURCE=2 \
  -o "$root/bin/crash_demo" "$root/src/crash_demo.c"

# 仅运行自有崩溃样本；把 GDB 输出写入文件，避免噪声混入终端摘要
gdb -q -batch -ex run -ex "bt 3" -ex quit \
  "$root/bin/crash_demo" \
  > "$root/reports/crash-backtrace.txt" 2>&1 || true
readelf -W -l "$root/bin/crash_demo" \
  > "$root/reports/program-headers.txt"
readelf -d "$root/bin/crash_demo" \
  > "$root/reports/dynamic.txt"

# 把加固产物检查写成可重复脚本，CI 不再依赖人工目测
# 自动断言 RELRO、NX 与符号栈，加固标志缺失时直接失败
grep -q 'GNU_RELRO' "$root/reports/program-headers.txt"
grep -q 'BIND_NOW' "$root/reports/dynamic.txt"
! grep 'GNU_STACK' "$root/reports/program-headers.txt" | grep -q 'RWE'
grep -q 'crash_now' "$root/reports/crash-backtrace.txt"

printf 'crash_signal=SIGSEGV backtrace_hit=crash_now relro=yes nx=yes\n'
```

运行命令与预期输出：

```bash
chmod +x crash_trace.sh && bash crash_trace.sh
```

```text
crash_signal=SIGSEGV backtrace_hit=crash_now relro=yes nx=yes
```

`before crash` 已保存在 `reports/crash-backtrace.txt`，不会再次写到标准输出。

真实报错：缺少调试器时出现 `gdb: command not found`。修法：执行 `sudo apt-get update && sudo apt-get install -y build-essential binutils gdb`，再重跑脚本。

**Lv2｜进阶升级（正规大厂目录结构）**

```text
desktop-defense/
├── src/crash_demo.c             # 自有可控崩溃样本
├── bin/crash_demo               # 加固后的调试产物
├── reports/crash-backtrace.txt  # 符号化栈帧
├── rules/demo.yar               # 自有语料检测规则
├── corpus/{positive,negative}/  # 2 正例与 5 负例
├── scripts/hardening_gate.sh    # 加固与 YARA 门禁
└── .github/workflows/build.yml  # 固定工具链与误报回归
```

关键增量 `hardening_gate.sh`：同时校验 PIE、RELRO、NX、Canary 与 YARA 正负样本。

```bash
#!/usr/bin/env bash
set -euo pipefail

binary="${1:?用法: ./hardening_gate.sh BIN}"
mkdir -p rules reports corpus/positive corpus/negative

cat > rules/demo.yar <<'YAR'
rule own_lab_marker {
    meta:
        scope = "own-lab"
    strings:
        $marker = "ZTJH_YARA_POS" ascii
    condition:
        $marker
}
YAR
printf 'own sample ZTJH_YARA_POS one\n' > corpus/positive/p1.bin
printf 'own sample ZTJH_YARA_POS two\n' > corpus/positive/p2.bin
for index in 1 2 3 4 5; do
  printf 'benign sample %s\n' "$index" > "corpus/negative/n${index}.bin"
done

positive="$(yara -r rules/demo.yar corpus/positive | wc -l)"
negative="$(yara -r rules/demo.yar corpus/negative | wc -l)"
# 先跑正负语料再检查二进制，误报会让门禁立即退出
# 正例必须全部命中，负例必须零误报，规则才允许进入 CI
test "$positive" -eq 2
test "$negative" -eq 0

# 用 readelf 证据核对编译器加固项，不靠源码注释猜测
readelf -h "$binary" > reports/header.txt
readelf -W -l "$binary" > reports/segments.txt
readelf -d "$binary" > reports/dynamic.txt
readelf -sW "$binary" > reports/symbols.txt
grep -q 'Type:.*DYN' reports/header.txt
grep -q 'GNU_RELRO' reports/segments.txt
grep -q 'BIND_NOW' reports/dynamic.txt
! grep 'GNU_STACK' reports/segments.txt | grep -q 'RWE'
grep -q '__stack_chk_fail' reports/symbols.txt

printf 'yara_pos=%s yara_neg_fp=%s pie=yes relro=full nx=yes canary=yes\n' \
  "$positive" "$negative"
```

运行与预期输出：

```bash
chmod +x hardening_gate.sh
bash hardening_gate.sh bin/crash_demo
```

```text
yara_pos=2 yara_neg_fp=0 pie=yes relro=full nx=yes canary=yes
```

**Lv3｜准上线加固（Production Readiness Gate）**

- **样本与密钥隔离**：只处理自有源码、隔离构建副本与自制语料；生产符号文件、崩溃转储和私有令牌不放 Git，仓库仅保留脱敏摘要。
- **证据与追踪**：记录二进制 SHA-256、编译器版本、完整编译参数、崩溃地址、符号位置与 YARA 版本；日志隐藏原始终端路径和用户标识。
- **稳定性与超时**：GDB/符号化命令设超时与指令数上限，崩溃样本禁止联网；构建可复现并保留失败转储哈希，重复运行互不覆盖。
- **安全边界**：不调试生产系统或他人二进制，不运行未知样本；禁用 `strcpy/sprintf` 等危险写法作正例，YARA 规则只匹配自有标记。
- **CI 与回滚**：CI 固定工具链，检查 Canary/PIE/RELRO/NX 与正负语料；误报或加固标志缺失即阻断，发布产物保留旧构建哈希供回滚。
- **验收**：①符号化栈帧能定位到 `crash_demo.c` 的行号与 `crash_now`；②YARA 命中 2 个自有正样本、5 个负样本误报 0，四项加固标志齐全。
- **简历**：示例写法（按构建报告替换数值）：加固 11 个自有 C/C++ 程序，还原 8 个崩溃，编写 15 条 YARA 规则且误报 0，构建加固门禁覆盖率 100%。

## 附录与自测

### 附录 A：官方权威文档与合法工具入口

- Microsoft PE Format 官方规范：`https://learn.microsoft.com/en-us/windows/win32/debug/pe-format`
- System V AMD64 ABI 官方参考与 Linux `elf(5)` 手册：`https://man7.org/linux/man-pages/man5/elf.5.html`
- Microsoft Sysinternals 官方工具集：`https://learn.microsoft.com/en-us/sysinternals/`
- WinDbg 官方文档与崩溃分析指南：`https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/`
- YARA 官方文档：`https://yara.readthedocs.io/`
- Ghidra 官方开源站点：`https://ghidra-sre.org/`

### 附录 B：高频自测问答

1. **PE 文件里 `RVA` 和 `FileOffset` 为什么通常不相等？**  
   因为硬盘按 `FileAlignment`（常 `0x200`）对齐，内存按 `SectionAlignment`（常 `0x1000`）对齐，必须用目标节区的 `PointerToRawData + (RVA - VirtualAddress)` 换算。
2. **ELF 中 Section（节）和 Segment（段）分别给谁看？**  
   Section 给链接器、调试器与分析人员看（细粒度分类）；Segment 给操作系统内核加载器看（按 `R/W/X` 权限映射内存）。
3. **开启 Full RELRO（`-Wl,-z,relro,-z,now`）主要解决什么风险？**  
   在程序启动时立刻完成所有外部符号解析并将 GOT 表锁定为只读，消除运行期 GOT 指针被篡改的风险。
4. **ARM64 汇编中 `cbz w0, label` 等价于 x86-64 的哪两条指令组合？**  
   等价于 `test eax, eax` 紧跟 `je label`（值为 0 则跳转）。
5. **Windows x64 与 Linux x86-64 的前 4 个整数参数寄存器分别是什么？**  
   Windows x64 使用 `RCX, RDX, R8, R9`（另有 32B Shadow Space）；Linux/macOS System V 使用 `RDI, RSI, RDX, RCX`（第 5/6 个为 `R8, R9`）。
6. **为什么公司发版必须留存匹配的 `.pdb` 或 `app.debug` 符号文件？**  
   线上生成的 `.dmp` / `core` 文件仅含裸地址；没有匹配 `GUID+Age` 或 `Build-ID` 的符号文件，无法将崩溃地址还原为精确函数与源码行号。
7. **拿到公司内部可疑敏感文件时，为什么禁止直接上传至公开在线沙箱？**  
   公开沙箱可能将上传文件归档供全球检索，导致源代码、私钥或内部配置外泄；应先仅查询其 `SHA256` 哈希。
8. **YARA 规则中使用 `uint32(0) == 0x464C457F` 匹配 ELF 时为何字节顺序是反的？**  
   YARA 的 `uint32(0)` 按小端序读取前 4 字节 `\x7f E L F`（`7F 45 4C 46`），故数值写作 `0x464C457F`。
9. **PE 的 `imphash` 有什么取证价值？**  
   对导入表归一化后的 DLL/函数序列求哈希，可快速聚类同一源码模板或同一编译环境生成的相似变种样本。
10. **为什么单纯依靠客户端加壳或混淆不能保护商业软件的核心付费权益？**  
    本地代码处于用户可控环境，分析人员最终可在运行时观察或篡改；核心鉴权、数据与算力须放在受控服务端。

#### R3 定向补强 · desktop-binary-analysis-defense-course

##### 反适用边界：什么时候不要用
- 只分析自编译版本、公开教学样机或书面授权的样本；不要移除商业保护、绕过许可证、提取他人密钥或对未授权设备植入调试。 哈希命中与字符串出现“powershell”只能提供线索，不能单独定性；无网络不等于安全，宏、压缩包与解释器都可能继续投递。 分析可疑程序改用隔离虚拟机、无共享剪贴板和快照，不在日常主机直接双击。
- 静态与动态结果冲突时先核对架构、加壳、加载器和环境差异，不选符合偏见的那个。 防御目标是识别行为、影响和修补，不生成破坏载荷。

##### 官方工具清单
- **Ghidra、x64dbg/WinDbg、GNU binutils 官方资料**：保留只读副本，记录版本、架构、基址与哈希；符号来源可信。
- **PE/ELF/Mach-O 官方格式资料与系统签名工具**：检查导入、节、权限、签名与证书链；签名有效不证明软件无害。
- **进程/文件/网络监控工具官方文档**：隔离机内的 Procmon、系统调用与虚拟网络流量，采集最小时间窗。
- **YARA 官方规则工具**：只写可解释规则与误报样本，不照搬“所有加壳都恶意”。
- **虚拟化平台官方快照/隔离网络文档**：每样本从干净快照，主机剪贴板与共享目录关闭。

##### 最小实践闭环：自有启动器的行为报告
- 写一个读取配置、落文件并访问本地模拟 HTTP 的无害小程序，故意加一个不易发现的延迟分支。 静态预测导入与字符串线索，动态记录进程、文件、网络，验证哪条假设错了。
- 完成证据包括样本来源与哈希、隔离措施、只读报告、行为时间线、最少必要权限、误报反例、与正常软件重叠项、修补建议和验证结果；不做真实账户登录，不向公网目标发包。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. **读二进制先抓两头**：从导入 API 与引用字符串 XREF 切入核心模块，避免从第 1 行汇编顺序盲读。
2. **工具来源严格验签**：仅用官网或官方 GitHub Releases 免费正版并校验 `SHA256`，远离不明第三方“破解汉化工具包”。
3. **发版三件套同步归档**：每次正式发布归档“产物哈希 + 独立符号文件 PDB/DWARF + 编译加固参数清单”。

### 二、新人常见失误与排障顺序

| 现象 | 常见真因 | 排查顺序 |
| :--- | :--- | :--- |
| 内部敏感样本误传公开沙箱 | 未区分“查哈希”与“传原文件” | 立即上报安全团队评估泄露面 → 轮换涉及凭据 → 改用内网隔离沙箱 |
| YARA 上线后误报隔离正常业务 | 条件过宽（单短字符串/无魔数约束） | 立即撤回规则并恢复误判文件 → 增加魔数/大小/组合特征 → 白名单回归验证 |
| WinDbg `!analyze -v` 只显示裸偏移 | `.pdb` 缺失或 `GUID+Age` 不匹配 | 跑 `lmvm` 核对模块符号匹配状态 → 修正 `.sympath` 指向对应构建版本 |
| `readelf` 发现 `GNU_STACK` 可执行 | 编译链接引入 `-z execstack` 或遗留汇编缺 `.note.GNU-stack` | 排查构建脚本与内嵌汇编源，恢复非执行栈保护 |

### 三、随身工具箱

`Ghidra` · `GNU Binutils (readelf/objdump/addr2line/c++filt)` · `WinDbg / GDB / LLDB` · `Sysinternals ProcMon / Sigcheck` · `Wireshark` · `YARA` · `VS Code`

> **标准工作流口诀**：算哈希验签名 → 看头节与熵值 → 隔离快照观测行为 → 归档符号与加固编译 → YARA 白名单回归上线。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`ELF`** | Executable and Linkable Format | Linux / Android 可执行程序与 `.so` 动态库格式 |
| **`SHA256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对下载文件完整性 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`Mach-O`** | Mach Object | macOS / iOS 可执行程序与动态库格式 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`SOP`** | Standard Operating Procedure | 标准作业程序：照着做不出错的书面操作清单 |
| **`MD5`** | Message-Digest Algorithm 5 | 老旧指纹算法，易碰撞伪造，禁用于密码或安全签名 |
| **`HTTPS`** | HTTP Secure | 加了 TLS 锁的加密网页协议，防窃听防篡改 |
| **`GUI`** | Graphical User Interface | 图形界面：有窗口、按钮和图标，用鼠标点击操作 |
| **`EDR`** | Endpoint Detection and Response | 装在终端电脑上的行为监控与威胁响应工具 |
| **`DNS`** | Domain Name System | 域名系统（互联网电话本）：把网址翻译成 IP 地址 |
| **`URL`** | Uniform Resource Locator | 统一资源定位符，就是浏览器地址栏里完整的网址 |
| **`Git`** | Git | 分布式版本控制工具：记录代码历史、支持分支协作和回滚 |


### 精通级毕业验收项目与交付标准（电脑端软件二进制分析、崩溃排障与恶意样本取证（Windows / Linux / macOS））

- **综合实战任务**：仅在授权样本/自有程序上完成「静态结构梳理 → 动态/流量取证 → 防护加固建议」闭环。核心检验术语：`ELF`、`SHA256`、`API`、`Mach-O`。
- **安全与边界红线**：严格遵守授权范围与离线隔离分析，禁作外挂或破解商业软件。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 结论必须有地址、字节、报文或日志证据支撑，区分事实与推断 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 凭工具猜结果就下结论，跳过哈希保全与环境隔离 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
