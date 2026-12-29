# Windows 桌面软件逆向实战实验课：PE → x64dbg → Ghidra → 授权逻辑

> [!WARNING]
> 全部实验对象：**你自己编译的 C/C++ 程序**、**你自己的 .NET 项目**、**开源软件**。不碰商业软件破解、不制作注册机、不绕过他人授权。所有样本在**断网快照虚拟机**里跑。

## 阶段一：先当一个「验尸官」——认识目标（第 1–6 课）

### 第 1 课 桌面逆向的四层观察法：从看界面到看指令 `【零基础必修】`

一个 exe 摆在面前，能看的层次只有四层，从便宜到昂贵：

| 层 | 你看到什么 | 工具 | 成本 |
|---|---|---|---|
| 行为层 | 点一下发生了什么、弹了什么窗、发了什么请求 | Procmon、Wireshark | 最低 |
| 字符串层 | 界面文案、报错信息、URL、注册表路径 | `strings`、PEStudio | 低 |
| 汇编层 | 函数、跳转、比较、循环 | x64dbg、IDA、Ghidra | 中 |
| 内存层 | 运行时的变量值、解密后的字符串、对象 | x64dbg 内存窗、Frida | 高 |

**新手最容易犯的错：跳过前三层直接看汇编。** 正确顺序永远是从上往下，能停就停：

```text
问题：这个程序怎么判断我有没有注册？
1. 行为层：点「未注册」提示 → 弹窗文案是什么？→ 记下来
2. 字符串层：strings 搜这句文案 → 找到它的地址 → 通常是提示函数
3. 汇编层：在提示函数上下断点 → 往回看谁调用了它 → 那个 if 就是判断点
4. 内存层：在比较指令上停住，看两个操作数到底在比什么
```


#### Windows PE 软件分析全景流程（仅限合法授权样本）

```text
查壳与基本信息 (PE-Bear/DIE) ──► 静态反汇编/反编译 (Ghidra/IDA) ──► 动态调试与断点 (x64dbg) ──► 定位核心逻辑与报告复核
```

### 第 2 课 实验室与红线：快照、断网、只用自有程序 `【零基础必修】`

```text
必备三件套
1. 虚拟机：VMware / VirtualBox，Windows 10 或 11，装好常用工具后拍快照 clean-base
2. 断网：分析陌生样本时，网卡设为「仅主机」或直接禁用
3. 样本管理：samples/ 目录按日期命名，每个样本先算 hash（certutil -hashfile x.exe SHA256）
```

三条红线，写进笔记第一页：

- 只分析**自己写的、开源的、书面授权的**程序。
- 不分析、不修改他人商业软件的授权校验逻辑。
- 不在公司电脑上跑来源不明的样本（勒索软件最爱开发机，因为权限高、数据全）。

> [!TIP]
> 最好的练习靶子是自己写：让 C 语言老师出个「输入序列号，对就提示成功」的作业，编译成 exe，然后你反过来拆它。安全、免费、还能反复练。

### 第 3 课 PE 结构速成：用 PE-bear 亲手摸一遍 `【核心必学】`

PE 就是 Windows 的「可执行文件集装箱」，结构固定得像一栋楼：

```text
MZ 头（DOS Header，64 字节）
  └─ 偏移 0x3C 有个 e_lfanew，指向真正的 PE 头
PE 签名  "PE\0\0"
COFF 头  机器类型(x86/x64)、节区数量、时间戳
可选头   入口地址 AddressOfEntryPoint、镜像基址 ImageBase、子系统(窗口/控制台)
节区表   .text 代码 / .rdata 只读数据 / .data 全局变量 / .rsrc 资源 / .reloc 重定位
数据目录 导入表、导出表、资源、TLS、异常表、调试信息……
```

```bash
# 命令行也能看，装 Visual Studio 或 Windows SDK 就有 dumpbin
dumpbin /headers demo.exe | more        # 看节区、入口点、子系统、是否 x64
dumpbin /imports demo.exe | more        # 看它调了哪些 DLL 的哪些函数
dumpbin /exports demo.dll | more        # 导出表（写 DLL 时用）
```

读 PE 只要抓三个数：**入口点（程序从哪开始）、导入表（它靠谁干活）、节区（数据放哪）**。其余细节用到再查。

### 第 4 课 三件套摸底：strings、DIE 查壳、Sigcheck 验签 `【核心必学】`

```bash
# 1. 可读字符串（Windows 上常要 -el 读 UTF-16，中文软件几乎都是宽字符）
strings -n 6 demo.exe | findstr /i "http key token reg"
strings -el -n 6 demo.exe | more        # 宽字符版本

# 2. Detect It Easy：查编译器、查壳、查是否 .NET/Go/Rust（GUI 工具，拖进去就看）
#    输出示例：Microsoft Visual C++(19.3x) / 未加壳 / 64-bit

# 3. Sigcheck（Sysinternals 官方）：验证数字签名与版本信息
sigcheck -a demo.exe
#   关键字段：Verified（签名是否有效）、Publisher、Product、CompanyName
```

判断表（决定后面用哪把刀）：

| 特征 | 结论 | 下一步 |
|---|---|---|
| `.NET` 字样 / CLR 头存在 | C#/VB.NET 托管程序 | dnSpy / ILSpy（第 18 课） |
| 熵值接近 7.9、节区名怪（`.vmp0`、UPX0） | 加壳 | 第 22 课，先脱壳 |
| 有 `app.asar` 或 `resources/app` | Electron | 第 19 课，直接读 JS |
| 有 `PYZ-00.pyz`、`python3x.dll` | PyInstaller | 第 19 课，拆回 pyc |
| 符号里一堆 `runtime.` `gopclntab` | Go | 第 19 课，GoReSym |

### 第 5 课 语言与框架指纹：先认出「它是什么写的」，再选刀 `【核心必学】`

| 语言/框架 | 指纹 | 首选工具 |
|---|---|---|
| C/C++ (MSVC) | 导入 `MSVCP140.dll`、`VCRUNTIME140.dll`，函数名有 `?`（C++ 修饰） | x64dbg + Ghidra/IDA |
| C/C++ (MinGW) | 导入 `msvcrt.dll`、`libgcc_s_*.dll` | 同上，符号更好读 |
| .NET / C# | DIE 显示 `.NET`，节区 `.text` 里有 CLR 头 | dnSpy / ILSpy（能直接出源码） |
| Go | 体积大、字符串里有 `runtime.gopanic`、`go1.x` | GoReSym + IDA/Ghidra |
| Rust | 字符串里有 `core::panicking`、`rust_panic` | Ghidra + 手动认符号 |
| Electron | 目录里有 `app.asar`、`chrome_100_percent.pak` | `asar extract` 直接看 JS |
| Python 打包 | `python3*.dll`、`PYZ-00.pyz` | pyinstxtractor + pycdc |
| 加壳 | 节区名怪、导入表极小、熵值高 | DIE 确认 → 第 22 课 |

```bash
# 一次性看清「它依赖谁」，比猜语言准得多
dumpbin /dependents demo.exe
```

### 第 6 课 静态侦察：PEStudio 指标面板与「可疑度打分」 `【核心必学】`

PEStudio 免费版会把一个 exe 拆成「指标（indicators）」列表，红黄绿三色分级，新手用它入门最省力：

```text
看四块就够：
1. file / hashes        → 体积、哈希、编译时间（编译时间可伪造，别全信）
2. libraries            → 导入了哪些 DLL，出现 ws2_32(网络)/crypt32(加密) 要留意
3. imports              → 具体函数：CreateRemoteThread、VirtualAllocEx 这类是高危信号
4. strings              → 内嵌 URL、IP、注册表路径、可疑命令行
```

自己写程序时也建议跑一遍：**你会亲眼看到「编译器的默认行为」和「恶意行为」在指标上有什么差别**，这个直觉比背 100 条规则值钱。

## 阶段二：调试器上手——跟着程序一步步走（第 7–13 课）

### 第 7 课 x64dbg 六个窗格：先认清屏幕，再动手 `【核心必学】`

打开 x64dbg 载入 demo.exe，界面就六块：

```text
反汇编窗（CPU）   当前指令、跳转箭头、函数调用（call）
寄存器窗           RAX RBX RCX RDX RSI RDI RSP RBP R8-R15 + ZF/CF 等标志位
栈窗               [rsp] 往上，函数参数与返回地址都在这
内存转储窗（Dump） 十六进制看数据，右键「Follow in Dump」从寄存器/地址跳过来
断点窗             所有断点列表，双击可禁用
命令栏（最下面）   可以直接敲命令：bp、run、step、dump
```

快捷键先记 6 个，够用一整年：

| 键 | 作用 | 什么时候按 |
|---|---|---|
| `F2` | 在当前行下断点 | 想让程序停在这 |
| `F7` | 单步进入（step into） | 想看 call 里面发生了什么 |
| `F8` | 单步跳过（step over） | 不关心 call 内部，只要结果 |
| `F9` | 运行 | 继续跑到下一个断点 |
| `Ctrl+G` | 跳到表达式/地址 | 知道地址直接飞过去 |
| `Ctrl+F9` | 执行到返回 | 快速跳出当前函数 |

### 第 8 课 三种断点怎么选：硬件、内存、消息 `【核心必学】`

| 断点 | 怎么下 | 适合什么 |
|---|---|---|
| 软件断点（`F2`，改 0xCC） | 在指令行按 F2 | 常规停靠；但会被自校验发现 |
| 硬件断点（调试 → 硬件断点，最多 4 个） | 对**地址/内存**设「读/写/执行」 | 找不到谁改了某个变量时；不修改代码，反调试较难发现 |
| 内存断点（Dump 窗右键 → 断点 → 内存访问） | 对一整片内存设读写断 | 「谁访问了这个字符串/这个结构体」——逆向里最好用的一招 |
| 消息断点 | 对窗口消息设断 | 想知道「点这个按钮触发了哪段代码」 |

实战里最常用的是**字符串内存断点**：把提示语在 Dump 窗里找到，设「内存访问」断点，点一下按钮，程序立刻停在读取该字符串的指令上。

### 第 9 课 跟一个「输入密码」的自写程序：从字符串到比较函数 `【核心必学】`

自写靶子（C 语言，编译成 exe）：

```c
// demo.c —— 编译：cl demo.c  或  gcc demo.c -o demo.exe
#include <stdio.h>
#include <string.h>
int check(char *in) {                       // ← 我们要找到并读懂这个函数
    return strcmp(in, "RE2026") == 0;       // 1 = 正确，0 = 错误
}
int main() {
    char buf[64];
    printf("请输入序列号：");
    scanf("%63s", buf);
    if (check(buf)) printf("注册成功\n");
    else            printf("序列号无效\n");   // ← 用这句文案当锚点
    return 0;
}
```

跟练步骤（每一步都要看寄存器，不要光看代码）：

```text
1. 用 strings 找到「序列号无效」的地址（或 x64dbg 里 Ctrl+G 搜字符串）
2. 在引用该字符串的指令附近找 call（那就是 printf/输出函数）
3. 往上翻 3-10 行，会看到一个 test eax,eax / cmp / jz 结构 → 这就是 if 判断
4. 在判断前一行下断点，重新运行，输入任意密码
5. 停下时看 RAX：那是 check() 的返回值 → 0 表示失败，1 表示成功
6. 从 call check 那行按 F7 进去，就站在 check 函数第一行了
```

### 第 10 课 读汇编：`cmp` / `test` / `jz` 三件套与 x64 调用约定 `【核心必学】`

```asm
; 判断 if (check(buf)) —— 典型编译结果（x64 MSVC）
call   demo.140001000        ; 调用 check，返回值放在 RAX（x64 约定：返回值走 RAX）
test   eax, eax              ; 等价于 cmp eax,0，只看结果是否为 0
je     demo.140001050        ; ZF=1（也就是 eax==0）就跳到「失败」分支
lea    rcx, ["注册成功"]      ; 成功分支
call   printf
jmp    demo.140001070
```

x64 传参铁律（`fastcall`）：

```text
第 1 个参数 → RCX
第 2 个参数 → RDX
第 3 个参数 → R8
第 4 个参数 → R9
第 5 个及以后 → 从 [rsp+0x20]、[rsp+0x28]… 取（调用者预留 0x20 字节 shadow space）
返回值      → RAX（浮点走 XMM0）
```

看到 `test eax,eax` + `je/jne`，基本可以断言：**上面那个 call 返回了一个布尔值**。这个模式在逆向里出现频率高到离谱，认准它就赢一半。

### 第 11 课 改内存 vs 打补丁：两种「改」的本质区别 `【核心必学】`

```text
改内存（运行时）
  在 x64dbg 里直接把 ZF 标志改成 1，或把 RAX 改成 1 → 程序这次就走成功分支
  特点：不改文件，重启就没了；适合验证「这个判断就是关键点」

打补丁（改文件）
  把 je（74 xx）改成 jne（75 xx），或把条件跳转直接 NOP 掉（90 90）
  特点：永久生效；但会破坏数字签名，且可能触发自校验
```

```asm
; 补丁示例：让「失败跳转」永远不成立
; 改前
test eax, eax
je   失败分支          ; 74 0E  （短跳转，0E 是偏移）
; 改后（方案一：反转条件）
jne  失败分支          ; 75 0E
; 改后（方案二：无条件跳过判断）
jmp  成功分支          ; EB 0C
```

三个必知细节：

- **PE 校验和（CheckSum）**：普通 exe 改了通常不影响运行（系统只在驱动等场景严格校验），但 `sigcheck` 会显示签名失效。
- **改完要另存**：x64dbg 补丁后右键「复制到可执行文件 → 保存文件」，别在原文件上覆盖。
- **自校验**：如果程序启动就闪退，多半有文件 hash/大小校验，回到第 6 课看导入表有没有 `CryptHashData`。

### 第 12 课 循环与算法还原：从汇编反推一个校验算法 `【核心必学】`

自写靶子：把输入的每位字符异或 `0x5A` 后累加，再和一个常量比。

```asm
; 反推过程：先认循环骨架，再认操作，最后写成 C
xor    ecx, ecx              ; i = 0（ecx 是累加器/计数器）
mov    eax, 0                ; sum = 0
loop_start:
movzx  edx, byte ptr [rbx+rcx]   ; edx = s[i]
xor    edx, 5Ah                  ; edx = s[i] ^ 0x5A   ← 关键运算
add    eax, edx                  ; sum += edx
inc    ecx                       ; i++
cmp    ecx, 8                    ; i < 8 ?
jl     loop_start                ; 循环体结束
cmp    eax, 3F2h                 ; sum == 0x3F2 ?         ← 比较常量
jne    失败
```

还原成 C（这就是「算法还原」的成品）：

```c
// 由上面 8 条汇编反推出来的算法
int verify(const char *s) {
    int sum = 0;
    for (int i = 0; i < 8; i++) sum += (unsigned char)s[i] ^ 0x5A;
    return sum == 0x3F2;
}
```

心法：**认循环看 `inc/cmp/jl`，认运算看 `xor/add/shl`，认常量看 `cmp` 后面那个立即数**。三条都拿到，算法就出来了。

### 第 13 课 反调试手段与绕过思路：知道对手怎么防你 `【进阶精通】`

| 手段 | 原理 | 观察点 |
|---|---|---|
| `IsDebuggerPresent` | 读 PEB 的 `BeingDebugged` 字节 | 导入表能看到；返回值强制改 0 |
| `CheckRemoteDebuggerPresent` | 查是否有调试器附加 | 同上 |
| `NtQueryInformationProcess` | `ProcessDebugPort`(0x7) 非 0 说明被调试 | 该 API 被调用就是信号 |
| 时间差检测 | `rdtsc` 或 `GetTickCount` 前后差过大 | 单步时程序突然判定「超时」 |
| 异常检测 | 故意触发异常，看调试器是否接管 | 反汇编里出现 `int 3` 陷阱 |
| 窗口/进程名扫描 | 枚举进程找 `x64dbg.exe`、`ollydbg.exe` | Procmon 能看到 `Process32First` |

> [!NOTE]
> 这一课的定位是**认知**：知道对方会怎么防，你才知道自己写的软件该怎么防（第 23 课正向加固），也才知道调试时为什么会「莫名退出」。不做成品对抗工具。

## 阶段三：反编译器与高级静态分析（第 14–19 课）

### 第 14 课 Ghidra 全流程：导入、分析、改名、交叉引用 `【核心必学】`

```text
1. File → New Project → Non-Shared Project，建一个分析库
2. File → Import File 选 demo.exe（Ghidra 会自动识别 PE 格式）
3. 双击打开 → 弹窗问 "Analyze?" → 选 Yes，默认选项即可（会跑几分钟）
4. 左侧 Symbol Tree 找 functions，中间 Listing 是汇编，右侧 Decompile 是伪 C
5. 光标放在函数上按 F 重新识别函数；按 L 重命名（改成 checkLicense 这类可读名）
6. 在伪 C 里选中变量按 Ctrl+L 改变量名，读起来立刻顺
7. 找谁调用了它：右键 → References → Show References to
8. 想找字符串：Search → For Strings，双击跳到引用处
9. 改字节：右键 → Patch Instruction，改完 File → Export Program 导出新 exe
```

Ghidra 的价值就是**免费 + 反编译质量足够读逻辑**。新手先用它把「汇编 → C」这层心理门槛打掉，之后再上 IDA 会轻松很多。

### 第 15 课 IDA 与 Ghidra 怎么选：免费够用，商业版强在细节 `【核心必学】`

| 维度 | Ghidra | IDA Pro | IDA Free |
|---|---|---|---|
| 价格 | 免费开源 | 商业授权（贵） | 免费 |
| 反编译 | 自带（质量不错） | Hex-Rays，业界标杆 | 通常不含反编译 |
| 调试 | 有限 | 强（本地/远程） | 有限 |
| 生态 | 插件多、脚本用 Java/Python | 插件生态最成熟（IDAPython） | 同上但受限 |
| 适合 | 学习、日常分析、预算有限 | 专业逆向、漏洞研究 | 只看汇编、看结构 |

结论：**学习阶段 Ghidra 完全够用**；工作里遇到 IDA 就学它的三件事——`F5` 反编译、`N` 改名、`X` 看交叉引用。这三个动作和 Ghidra 一一对应，切换零成本。

### 第 16 课 从二进制还原 C：函数边界、调用约定与结构体偏移 `【核心必学】`

反编译出来的代码常有 `undefined8`、`param_1`、`*(int *)(param_1 + 0x10)`，看着难受。三步收拾干净：

```c
// 原始反编译输出（难读）
undefined8 check(long param_1) {
  if (*(int *)(param_1 + 0x10) == 3) return 1;
  return 0;
}

// 第 1 步：认出 param_1 是结构体指针 → 定义结构体
typedef struct {
    char name[16];   // 偏移 0x00
    int  level;      // 偏移 0x10  ← 对应 +0x10
} User;

// 第 2 步：套进去，改成人话
int check(User *u) {
    return u->level == 3;   // 等级等于 3 就通过
}
```

技巧清单：

- 偏移是 4 的倍数 → 很可能是 `int`/指针；是 1 的倍数且连续 → 字符数组。
- 出现 `*(char *)(x + 0x10)` 且 x 来自 `malloc` → `std::string` 的内部指针（SSO 布局，第 17 课）。
- 反复出现的同一个偏移 → 一定是结构体成员，值得建类型。

### 第 17 课 C++ 还原：`this` 指针、虚表与 `std::string` 的真面目 `【进阶精通】`

```asm
; 调用虚函数 obj->speak() 的典型形态（x64）
mov  rax, qword ptr [rcx]        ; rax = *(void***)this → 取虚表指针
call qword ptr [rax + 0x10]      ; 调用虚表里第 3 个函数（0x10/8 = index 2）
```

```c
// 反推：C++ 对象内存布局（前 8 字节是虚表指针）
typedef struct {
    void **vtable;     // +0x00 虚表
    int    hp;         // +0x08
    char   name[32];   // +0x0C
} Monster;
```

`std::string` 的坑：MSVC 下小字符串（≤15 字符）直接存在对象内部（SSO），超过才去堆上分配。所以你会看到「有时读 `+0x10` 是字符数组，有时是指针」——不是你看错了，是它在切换。

### 第 18 课 .NET 程序：dnSpy / ILSpy 直接把 C# 源码端上来 `【核心必学】`

.NET 程序编译成 IL（中间语言），元数据完整保留，所以**几乎等于拿到源码**：

```text
1. 用 DIE 确认是 .NET → 拖进 dnSpy（或 ILSpy）
2. 左侧树形展开命名空间 → 类 → 方法，右侧直接显示反编译的 C#
3. 右键「编辑方法」可以直接改 C# 再保存（dnSpy 支持回写，仅限自有程序）
4. 想看 IL 就点工具栏的 IL 视图，理解「C# 一行 = 几条 IL」
```

混淆怎么办（认知）：

```text
常见 .NET 混淆：类名/方法名变成乱码、控制流混淆、字符串加密（ConfuserEx 最常见）
判断：DIE 显示 ConfuserEx / 方法体里出现大量 switch + 无意义运算
处理：de4dot 这一类工具能还原一部分；遇到新版混淆，老实承认性价比低
```

### 第 19 课 打包形态专项：Electron / PyInstaller / Go 三招拆解 `【核心必学】`

```bash
# 1. Electron：核心逻辑在 app.asar 里，本质是个打包的 JS 目录
npx @electron/asar extract resources/app.asar app_out
# 拿到 app_out/main.js、package.json → 直接读 JS，不需要任何逆向功底

# 2. PyInstaller：解出 pyc 再反编译回 py
python pyinstxtractor.py demo.exe        # 产出 demo.exe_extracted/
# 里面 主脚本.pyc 用 pycdc / decompyle3 反编译
pycdc demo.exe_extracted/main.pyc > main.py

# 3. Go：符号表信息丰富，用 GoReSym 恢复函数名
GoReSym.exe -t -d demo.exe > demo_sym.json
# 拿到符号后用 IDA/Ghidra 打开，函数名不再是 sub_xxx
```

这三类的共同点：**它们都不是「机器码逆向」，而是「打包格式逆向」**。认对了形态，难度立刻从地狱级降到读代码级。

## 阶段四：真实场景与正向加固（第 20–24 课）

### 第 20 课 授权与试用逻辑的典型写法（只在自己程序上练） `【核心必学】`

```c
// 教科书式的「错误示范」：全部校验都在客户端本地
int is_registered(void) {
    // 1) 读注册表里的试用起始时间
    RegOpenKeyEx(HKEY_CURRENT_USER, "Software\\Demo", 0, KEY_READ, &hKey);
    RegQueryValueEx(hKey, "FirstRun", NULL, NULL, (BYTE*)buf, &size);
    // 2) 试用 30 天
    if (now - first_run > 30 * 86400) return 0;
    // 3) 再校验一个写死的注册码
    return strcmp(input_code, "DEMO-2026-XXXX") == 0;
}
```

逆向视角看，这段代码有四个「一改就过」的点：注册表时间、天数常量、`strcmp` 参数、返回值。

正向视角看，正确做法（第 23 课展开）：**关键授权判断放服务端**，客户端只缓存一个服务端签发的、带过期时间的 token，并且每次启动都校验签名。

> [!WARNING]
> 本课只讲「典型实现长什么样、为什么它不安全」，用于写自己软件的防御设计。任何针对他人软件的授权绕过都不在本课范围内。

### 第 21 课 网络校验与内存取证：抓包加内存搜索定位凭据 `【核心必学】`

```text
场景：程序启动时向服务器要一个 token，之后每次请求都带上它。

步骤 1 抓包：Wireshark 或 Fiddler 抓启动瞬间的请求 → 看到 token 的形态（长度、是否 JWT）
步骤 2 内存搜索：x64dbg 里 Ctrl+B 搜字符串片段（ASCII/Unicode 都试）→ 找到内存中的 token
步骤 3 下内存断点：对该地址设「写入」断点 → 重新启动 → 停在写入处
步骤 4 看调用栈：Alt+K 打开调用栈 → 一眼看到是哪个函数、哪个网络库（WinHTTP / libcurl）
```

这一步的产出通常是一张「数据流图」：`配置读取 → 请求构造 → 签名 → 发送 → 缓存`。有了它，第 22 课的加固才有针对性。

### 第 22 课 壳与虚拟化保护：UPX 能脱，VMP 只能认 `【进阶精通】`

```bash
# UPX 是最友好的一种壳：自带解壳功能
upx -d packed.exe -o unpacked.exe
# 脱完再 dumpbin /headers 看节区名，UPX0/UPX1 应该消失

# 判断有没有壳：DIE 看「保护器」一栏；或看节区名/熵值
#   正常 exe 熵值 6.0-6.5；接近 7.9 基本就是加密/压缩过的
```

| 保护类型 | 特征 | 处理难度 |
|---|---|---|
| 压缩壳（UPX、ASPack） | 节区名固定、体积明显变小 | 低，工具能脱 |
| 加密壳（Themida、VMProtect） | 节区 `.vmp0`、导入表极小、启动慢 | 高，通常需要专用手段 |
| 虚拟化（VMProtect 的 VM 段） | 一段代码被翻译成自定义字节码 | 极高，实战中通常放弃 |
| .NET 混淆（ConfuserEx） | DIE 直接报名字 | 中，de4dot 能救一部分 |

**职业判断力比技术更重要**：评估一个目标「值不值得继续啃」，也是面试官爱问的题。

### 第 23 课 给自家软件加固：把「防破解」变成「设计问题」 `【核心必学】`

```text
优先级从高到低（这是行业共识，不是技巧）：
1. 关键逻辑上云：授权判断、额度计算、内容解密密钥，全部服务端做
2. 客户端只存「服务端签发的凭证」：带过期时间 + 签名，本地只验签不生成
3. 完整性：启动时校验自身签名/关键文件 hash，异常则降级运行（不是直接崩）
4. 反调试/反注入：只作为「提高成本」的辅助，别当主防线
5. 混淆与字符串加密：让静态分析变慢，但一定有办法绕过
6. 灰度与水印：给不同客户发不同水印的包，泄露能溯源
```

一句话总结：**客户端安全的目标不是「不可破解」，而是「破解的成本 > 正版的价格」**。

### 第 24 课 毕业实战：写一份「逆向视角 + 加固建议」的分析报告 `【求职考证】`

```text
1. 目标与授权      自建 exe / 开源项目，附源码仓库与编译参数
2. 文件画像        架构、编译器、是否加壳、签名状态、导入表要点
3. 关键逻辑定位    用哪种断点、停在哪个地址、看到什么寄存器值（贴截图，脱敏）
4. 算法还原        从汇编还原出的 C 代码 + 验证用例（输入 → 期望输出）
5. 风险评级        按「可被静态改 / 可被动态绕 / 需服务端配合」三档分类
6. 加固方案        每条风险对应一条改法，写清楚改哪个文件哪一行
7. 附录            命令、脚本、工具版本
```

面试加分项：把你的报告做成 2 页 PDF，第 1 页结论，第 2 页证据。**能讲清「我怎么找到的」比「我找到了」值钱十倍。**

## 附录与自测

### 附录 A：工具清单与官方入口 `【核心必学】`

| 工具 | 用途 | 入口 |
|---|---|---|
| x64dbg | Windows 调试器（免费开源） | https://x64dbg.com/ |
| Ghidra | 反汇编 + 反编译（免费） | https://ghidra-sre.org/ |
| PE-bear / CFF Explorer | PE 结构查看 | https://github.com/hasherezade/pe-bear |
| Detect It Easy | 查壳/查编译器 | https://github.com/horsicq/Detect-It-Easy |
| PEStudio | 静态指标面板 | https://www.winitor.com/ |
| Sysinternals（Sigcheck/Procmon） | 签名核验、行为监控 | https://learn.microsoft.com/sysinternals/ |
| ILSpy / dnSpy | .NET 反编译 | https://github.com/icsharpcode/ILSpy |
| pyinstxtractor / pycdc | PyInstaller 拆包 | https://github.com/extremecoders-re/pyinstxtractor |
| GoReSym | Go 符号恢复 | https://github.com/mandiant/GoReSym |
| UPX | 压缩壳（也能脱） | https://upx.github.io/ |

### 附录 B：高频名词速查与自测 10 问 `【核心必学】`

| 名词 | 一句话 |
|---|---|
| PE | Windows 可执行文件格式（exe/dll/sys 都是） |
| 节区（Section） | PE 内部按用途切块：代码、只读数据、资源 |
| IAT | 导入地址表，记录「我要用别人哪些函数」 |
| 入口点（OEP） | 程序开始执行的第一条指令地址 |
| RVA / VA | 相对虚拟地址 / 绝对虚拟地址 |
| 调用约定 | 参数放哪、谁清栈（x64 默认 RCX/RDX/R8/R9） |
| 虚表（vtable） | C++ 多态的实现，对象前 8 字节指向它 |
| 补丁（Patch） | 直接改二进制字节，永久生效但破坏签名 |
| 加壳（Packer） | 运行时自解压/自解密的包装层 |
| 混淆（Obfuscation） | 让代码难读，但不改变功能 |

自测：

1. `MZ` 和 `PE\0\0` 分别在哪、`e_lfanew` 干什么用？
2. `dumpbin /imports` 里出现 `ws2_32.dll` 说明什么？
3. 软件断点为什么会被自校验发现？硬件断点为什么不容易？
4. x64 下第 3 个参数放在哪个寄存器？
5. `test eax,eax` + `je` 通常在表达什么？
6. 想找「谁读取了这段字符串」，该用哪种断点？
7. UPX 壳怎么脱？VMP 为什么脱不了？
8. 反编译里出现 `*(int *)(param_1 + 0x10)` 你第一步做什么？
9. Electron 程序的核心逻辑在哪个文件里？
10. 为什么说「客户端安全的目标是提高破解成本」？

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招

- **永远先从字符串下手**：90% 的定位都是从一句提示语开始的，`strings` 比读汇编快得多。
- **一次只改一个字节，改完立刻验证**：改多了出问题，你连「哪次改坏的」都不知道。
- **把「我不知道」写进笔记**：逆向最怕自我欺骗。写下「这里没看懂」，第二天往往一眼就通了。

### 二、新人最常「交学费」翻车复盘

| 现象 | 真因 | 救火顺序 |
|---|---|---|
| 一启动就退出 | 反调试（`IsDebuggerPresent`）或自校验 | 先在入口点断下，看第一个判断跳去哪 |
| 断点打不上 | 目标地址是动态生成/解压出来的 | 用「内存断点」或「硬件执行断点」 |
| 补丁后程序拒绝运行 | PE 校验和/签名校验 | 恢复备份，改用运行时改内存验证思路 |
| 反编译一片红 | 选错架构（x86 当成 x64）或文件加壳 | 回第 4 课重新用 DIE 确认 |
| 找不到 main | Go/Rust/加壳程序入口被重写 | 用 GoReSym 或从 `entry` 往下跟 |

### 三、随身工具箱

`x64dbg` · `Ghidra` · `PE-bear` · `DIE` · `PEStudio` · `Sigcheck` · `Procmon` · `strings` · `ILSpy/dnSpy` · `UPX` · 一台能回滚的虚拟机。

### 四、「一招验真」带徒弟自检

> 给你一个自己编译的 exe，你能不能做到：**不联网、不猜、在 30 分钟内说出它「判断成功的条件」并给出汇编证据？** 能，这套功夫就上身了。

## 新增互动实验与配图说明

本课保留原 24 课正文不变，新增 PE 节区权限、导入能力组合与隔离分析步骤三合一线下实验。工具只处理合成输入或本地自有样本的摘要，不加载、不执行、不联网。课堂配图：后续新增豆包占位图 `P-306` 对应 DOS/PE 头与 `.text`、`.rdata`、`.data`、`.rsrc` 布局及异常节熵提示，见页面底部占位卡。

<!-- WIDGET:pe_section_lab -->
