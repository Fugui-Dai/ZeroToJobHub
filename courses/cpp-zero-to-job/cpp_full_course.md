# 零基础 C++ 从入门到精通及求职完整教程（108 课全本）

> **献给完全没写过一行代码、但想真正学会 C++ 并能靠它找到工作的你（完整覆盖 Windows / macOS / Linux 三平台！）。**
>
> 这本手册把 **现代 C++ 语言 + 职场工具链（Git / Linux / macOS 终端 / PowerShell / CMake / Python / AI 协作）+ 数据结构与算法 + 计算机底层四大件 + 安全与监控 + 五大就业方向选修 + 求职与入职指南** 全部融合成一套按顺序排列的 **108 课**，并附带 **8 大实战附录**：10 张高清矢量图解、6 份完整手写核心源码、全部 108 课练习参考答案、106 行（150+ 词）名词与报错词典、50 道高频面试题双版本答案库、脱产/业余双轨周计划、一页三平台速查小抄，以及 Windows / macOS / Linux 环境搭建完全指南。
>
> **怎么读这本手册最有效？**
> 1. **别急着一天看完**：每天学 1–2 课，把里面的示例代码**亲手敲一遍、故意改错看报错**。
> 2. **善用离线搜索和进度勾选**：如果你在用配套的 `cpp_full_course.html` 打开本教程，可以随时搜索关键词、切换深浅色主题、复制代码，并勾选已学完的课程（进度自动保存在当前浏览器）。
> 3. **阶段 10 的 5 个就业方向是“五选一”**：这里全部列出来方便你对比，真学到那里时**任选 1 个深挖即可**（实际必修大约 96 课）。
> 4. **关于“精通”的实在话**：学完本手册并做出 2 个扎实项目，可以达到**胜任初级 / 准中级 C++ 岗位**的水平。真正的“精通”没有捷径，是在真实工作里排查大量棘手 Bug、读懂庞大老代码、做性能调优 2–5 年慢慢打磨出来的。

---

## 全书学习地图（11 个阶段 · 108 课）

| 阶段 | 课程范围 | 这一阶段带你完成什么 |
| :--- | :--- | :--- |
| 阶段 1：零基础破冰 | 第 1–6 课 | 认清电脑、代码、编译器、编码、调试器，跑通第一行代码 |
| 阶段 2：C++ 语法起步 | 第 7–16 课 | 学会变量、十六进制与位运算、判断、循环、函数、列表与结构体，做出记账本/待办清单 |
| 阶段 3：职场工具与 AI 协作 | 第 17–22 课 | 提前装备 Git、Linux、Python、英文查资料与 AI 辅助编程审查能力 |
| 阶段 4：内存、对象与资源 | 第 23–32 课 | 搞透栈/堆、引用、指针、类、RAII 智能指针、多态、深浅拷贝与 C 语言兼容 |
| 阶段 5：工程化与标准库 | 第 33–42 课 | 多文件拆分、编译链接 4 步、CMake、报错处理、文件读写、时间与随机数、STL、Lambda 与模板 |
| 阶段 6：数据结构与算法 | 第 43–53 课 | 掌握复杂度、链表/栈/队列/哈希/排序/树/堆/图/动规，以及国内机试 ACM 输入输出模式 |
| 阶段 7：计算机四大件与排障 | 第 54–66 课 | 组成原理、操作系统、TCP/HTTP/Socket、抓包与 `strace`、二进制协议、MySQL/Redis/SQLite |
| 阶段 8：现代 C++、并发与安全 | 第 67–78 课 | 移动语义、Concepts、Ranges、多线程、内存模型、协程直觉、设计模式、安全编程与开源协议 |
| 阶段 9：底层精通与工程质量 | 第 79–88 课 | UB 与对齐、虚表与 ABI、缓存与内存池、Sanitizers、性能分析、跨平台、单测 CI、可观测性与线程池/日志项目 |
| 阶段 10：五大就业方向（五选一） | 第 89–103 课 | 后端 / 嵌入式·机器人 / 客户端·音视频 / 游戏·图形学 / 底层基建·AI 部署 |
| 阶段 11：作品、简历与求职 | 第 104–108 课 | 2 个求职项目打磨、简历与现实投递策略、面试三件套、线上故障排查与入职头 90 天 |
| **附录 A–H（实战弹药库）** | **全书配套** | **SVG 图解、手写经典源码、108 课练习答案、150+ 词典、50 题面试答案、周计划、三平台速查与安装指南** |

---

## 阶段 1：零基础破冰——认识电脑和工具（第 1–6 课）

> **阶段目标**：消除对“写代码”“黑框框”“红字报错”的恐惧，搞懂最基础的电脑常识，亲手跑通并调试你的第一个 C++ 程序。

---

### 第 1 课：电脑到底怎么干活？（CPU、内存、硬盘与 `0` 和 `1`）

**一句话看懂**：电脑就像一间厨房——**CPU** 是手速飞快的厨师，**内存**是厨师面前的操作台，**硬盘**是墙角的大冰箱；而你写的程序，就是递给厨师的一份菜谱。

**名词小辞典**：
- **CPU（中央处理器）**：真正做计算和发号施令的“大脑”。
- **内存（RAM）**：临时存放**正在运行**的数据和程序。速度很快，但一断电里面的东西全清空。
- **硬盘（SSD / HDD）**：长期保存文件、照片、代码的地方。断电也不丢，但比内存慢很多。
- **二进制（Binary）**：只用 `0` 和 `1` 两个数字的计数方式（比如开关的“关”和“开”、电压的“低”和“高”）。
- **比特（bit）与字节（Byte）**：1 个 `0` 或 `1` 叫 1 比特；每 8 个比特捆成 1 字节（1 Byte）。常见单位：`1 KB = 1024 B`、`1 MB = 1024 KB`、`1 GB = 1024 MB`（硬盘厂商有时按 1000 算，所以新买 1 TB 硬盘显示约 931 GB）。

**核心讲解**：
当你双击桌面上的微信图标时，电脑依次做了 3 件事：
1. 从**硬盘**（大冰箱）把微信程序搬进**内存**（操作台）。
2. **CPU**（厨师）从内存里一条一条读出指令并执行。
3. 你看到的画面、输入的文字，都先放在内存里飞速处理；点击“保存”时，再写回硬盘长期存起来。

为什么电脑只认识 `0` 和 `1`？因为电脑内部是数以亿计的微型电子开关，区分“有电 / 没电”最稳、最不容易出错。你在 C++ 里写的英文字母、数字、汉字，最终都会被翻译成一长串 `0` 和 `1`。

**新手常见坑**：
- 混淆“内存”和“硬盘”：朋友问“你电脑内存多大”，答“512G”其实说的是硬盘；内存通常是 `8GB / 16GB / 32GB`。

**1 分钟小练习**：
打开你电脑的任务管理器（Windows 按 `Ctrl + Shift + Esc`），看看此刻 CPU、内存、磁盘各自占了多少。想一想：如果写代码时没按保存就突然停电，丢失的内容原本放在哪里？

---

### 第 2 课：代码、编译器和程序是什么？

**一句话看懂**：**源代码**是写给人看的操作说明，**编译器**是严厉的翻译官，**可执行程序**是翻译完电脑能直接跑的成品。

**名词小辞典**：
- **源代码（Source Code）**：程序员敲出来的文本文件。C++ 源代码通常以 `.cpp` 结尾。
- **编译器（Compiler）**：把 `.cpp` 文本翻译成电脑能懂的 `0` 和 `1`（机器码）的软件。常见三大编译器：**MSVC**（微软）、**GCC**（Linux/开源界最常见，命令是 `g++`）、**Clang**（苹果和 LLVM 生态常用，命令是 `clang++`）。
- **编译（Compile）**：执行翻译的这个过程。
- **可执行文件**：翻译完生成的成品，Windows 上常见 `.exe`，Linux / macOS 上通常没有后缀。
- **编译型语言 vs 解释型语言**：C++ 是编译型（先整本翻译成 `.exe` 再跑，所以速度飞快）；Python 是解释型（一边读一边翻译运行，写起来省事但一般慢很多）。

**核心讲解**：
为什么不能直接写 `0` 和 `1`？太反人类了。所以发明了 C++ 这种接近人类思维的语言。

工作流程长这样：
```text
你写的 hello.cpp  --->  编译器 (g++ / clang++ / MSVC)  --->  hello.exe / hello
   (人能看懂)                  (严格检查语法并翻译)               (电脑直接运行)
```

注意：**编译器特别挑剔**。漏一个分号、拼错一个字母，它都会拒绝翻译，并甩给你一堆报错。别被红字吓到——报错其实是在帮你提前抓错，而不是在骂你！

**新手常见坑**：
- 改完 `.cpp` 文件后**忘了重新编译**就直接运行旧的 `.exe`，结果奇怪地发现“我明明改了代码怎么没变化！”。

**1 分钟小练习**：
用自己的话向朋友解释：如果你写了一份 C++ 代码发给不会装开发工具的朋友，应该发 `.cpp` 文件给他，还是发编译好的 `.exe`？（提示：他电脑上没有翻译官。）

---

### 第 3 课：认识并装好写代码的工具（编辑器 vs IDE）

**一句话看懂**：**编辑器**是顺手的“智能记事本”，**IDE** 是把记事本、翻译官、调试器、运行按钮全装进一个大厅的“一站式工作台”。

**名词小辞典**：
- **文本编辑器（Editor）**：比如 VS Code，启动快、轻便，但默认不自带 C++ 编译器，需要自己配好插件和编译器路径。
- **IDE（集成开发环境）**：比如 Windows 上的 **Visual Studio（注意不是 VS Code！）**，或跨平台的 **CLion**。装完点“新建项目 → 运行”就能跑，最省心。
- **终端 / 命令行（Terminal）**：用打字发命令的黑框框，以后学 Linux 和编译构建天天见。
- **在线编译器**：打开网页就能写代码跑的网站（如 Compiler Explorer / OnlineGDB），适合没装环境时立刻试手。

**核心讲解**：
零基础起步，按你的电脑选**一条最省心的路线**就行：

1. **Windows 零基础推荐**：装免费的 **Visual Studio Community（社区版）**，安装时勾选“**使用 C++ 的桌面开发**”。创建项目选“控制台应用”，点绿色三角按钮就能运行。
2. **想要轻便通用（推荐阶段 3 之后也熟悉）**：装 **VS Code** + C++ 编译器（Windows 可装 MinGW-w64 或直接在 WSL2 里用 Linux 的 `g++`；macOS 用 Xcode Command Line Tools 的 `clang++`；Linux 用 `sudo apt install g++ gdb cmake`）。
3. **如果你暂时不想装任何软件**：先搜索“OnlineGDB C++”在网页上练阶段 1–2 的小程序。

用命令行编译运行你的第一份 `hello.cpp`（Windows / macOS / Linux 三平台通用命令对照；详细安装步骤见文末**附录 H**）：
```bash
# macOS (终端，装完 xcode-select --install 后用 clang++) 或 Linux (装完 g++)
clang++ -std=c++20 -Wall -Wextra hello.cpp -o hello   # macOS 推荐
g++ -std=c++20 -Wall -Wextra hello.cpp -o hello       # Linux / WSL2 / MinGW
./hello

# Windows (VS 开发者命令行 / PowerShell 下 MSVC)
cl /std:c++20 /W4 /utf-8 /EHsc hello.cpp
.\hello.exe
```
> **Mac 用户小贴士**：Apple Silicon（M1/M2/M3/M4）和 Intel Mac 都通用！先打开“终端”，敲 `xcode-select --install` 装上苹果官方命令行工具（自带 `clang++` 和 `lldb` 调试器），再装 **Homebrew** 一键 `brew install cmake ninja`。

你的第一份代码 `hello.cpp`：
```cpp
#include <iostream>

int main() {
    std::cout << "Hello, World!" << std::endl;
    return 0;
}
```

**新手常见坑**：
- **把 Visual Studio 和 VS Code 当成同一个软件**：VS Code 只是轻量编辑器，装完不能直接编译 C++，还需要额外装编译器。
- **项目路径或文件名带中文和空格**：新手极易因此触发莫名其妙的编译/调试报错，建议代码文件夹全用英文和短横线，比如 `C:\code\cpp-learn`。

**1 分钟小练习**：
选好你的环境，亲手让屏幕印出 `Hello, <你的英文名/拼音>!`。做到这一步，你已经比只看不动手的人领先一半了！

---

### 第 4 课：看懂程序的基本骨架

**一句话看懂**：每份 C++ 程序都像一封格式严谨的信——先声明“借哪些工具书”，再从名叫 `main` 的大门口一行行往下读，每句话以英文分号结尾。

**名词小辞典**：
- **头文件（Header）**：像工具书目录，用 `#include <...>` 引入。例如 `<iostream>` 负责和键盘、屏幕打交道。
- **入口函数 `main`**：电脑运行程序时永远第一个走进来的地方，一份完整程序里只能有一个 `main`。
- **语句（Statement）**：让电脑做一件事的一行指令，通常用英文分号 `;` 结束。
- **代码块 `{ ... }`**：一对花括号，把若干句话包成一组。
- **注释（Comment）**：写给人看、编译器完全忽略的说明文字。`//` 管到本行末尾，`/* ... */` 可以跨多行。

**核心讲解**：
逐行拆解骨架代码：
```cpp
#include <iostream>  // 1. 借工具书：我要往屏幕上印字

int main() {         // 2. 程序总入口。int 表示结束时会汇报一个整数
    // 这是一行注释，电脑会跳过它
    std::cout << "Step 1" << '\n';  // 3. std::cout 往屏幕输出，'\n' 表示换行
    std::cout << "Step 2" << '\n';  // 4. 顺序执行：先印 Step 1，再印 Step 2
    return 0;        // 5. 汇报 0，约定俗成表示“一切顺利，没有出错”
}                    // 6. 大括号收尾
```

**怎么读你的第一条报错？**
假设你忘了第 3 行末尾的分号 `;`，编译器大概会说：
`error: expected ';' before 'std'`
阅读报错的秘诀只有 3 步：
1. **先看第一条错误**（后面的很多报错是第一条连累出来的）。
2. **找到行号**（如 `hello.cpp:6:5` 表示第 6 行第 5 列）。
3. **盯住关键词**（`expected ';'` = 它在附近期待一个分号没看到，常常就在**上一行结尾**）。

**新手常见坑**：
- **中英文标点混用**：打成了中文分号 `；` 或中文双引号 `“ ”`，编译器不认识！写代码时输入法务必切到英文标点。
- **拼写大小写错**：C++ 区分大小写，`Main` 不是 `main`，`Cout` 不是 `cout`。

**1 分钟小练习**：
故意把示例里的一行分号删掉，或者把 `cout` 改成 `Cout`，编译一次看看编译器怎么提示你，然后再修好。**亲眼见过报错，下次就不怕了。**

---

### 第 5 课：为什么中文有时会变乱码？（字符编码与 UTF-8）

**一句话看懂**：电脑根本不认识汉字和字母，它只是靠一本“数字 ↔ 文字”密码本查表显示；**存的时候用 A 密码本，读的时候错用了 B 密码本，就变成乱码了。**

**名词小辞典**：
- **字符编码（Character Encoding）**：约定哪个数字代表哪个字的对照表。
- **ASCII**：最早的英文密码本，只管 128 个英文字母、数字和常见符号（如数字 `65` 代表 `'A'`）。
- **GBK / GB2312**：早期 Windows 中文系统常用的密码本。
- **UTF-8**：如今全世界的绝对主流标准！能装下全球所有文字和 emoji，而且完全兼容英文 ASCII。
- **控制台（Console）**：就是运行程序时弹出那个显示文字的黑框框。

**核心讲解**：
为什么 Windows 新手一印 `std::cout << "你好";` 常常出来一堆 `浣犲ソ` 或 `？？？`？
因为：
- 你的代码文件往往是以 **UTF-8** 保存的；
- 老版 Windows 命令行窗口默认却用 **GBK** 解码来显示！两个密码本对不上。

最省心的解决办法（跨平台通用习惯）：
1. 在编辑器/IDE 里确认源代码保存编码是 **UTF-8（无 BOM）**。
2. 在 Windows 旧控制台跑中文时，可以在程序开头临时切换控制台编码为 UTF-8（代码页 `65001`），或在终端先敲 `chcp 65001`；用 MSVC 编译可加 `/utf-8` 参数。

```cpp
#include <iostream>

#ifdef _WIN32
#include <windows.h>
#endif

int main() {
#ifdef _WIN32
    SetConsoleOutputCP(CP_UTF8); // 让 Windows 控制台按 UTF-8 显示输出
    SetConsoleCP(CP_UTF8);       // 让 Windows 控制台按 UTF-8 读取输入
#endif
    std::cout << "你好，C++ 世界！\n";
    return 0;
}
```
> **小说明**：`#ifdef _WIN32` 的意思是“只有这段代码在 Windows 电脑上编译时才启用”，Linux/macOS 默认就是 UTF-8，会自动跳过这几行。

**新手常见坑**：
- 改了编辑器编码却没在终端切 UTF-8（或反过来），结果越改越乱——记住**源文件、编译器、终端三者必须用同一本密码本**。

**1 分钟小练习**：
记下这个铁律：以后所有代码文件统一存成 **UTF-8**。如果哪天看到 `浣犲ソ` 这类怪字，第一反应应该怀疑什么？（答：UTF-8 被当成 GBK 解码了。）

---

### 第 6 课：像侦探一样抓虫子——调试器（Debug）入门

**一句话看懂**：新手靠眼睛死瞪代码找 Bug，老手用**调试器**把时间暂停，一行一行慢放、亲眼盯着每个数字怎么变。

**名词小辞典**：
- **Bug**：程序里出现的错误或不符合预期的行为。
- **调试器（Debugger）**：能控制程序“暂停、单步走、查看内部状态”的工具（如 Visual Studio 内置调试器、Linux 常用 **GDB**、macOS 常用 **LLDB**）。
- **断点（Breakpoint）**：你在某一行代码左侧点下的红点，意思是“程序跑到这儿给我停住！”。
- **单步跳过（Step Over，常见快捷键 `F10`）**：执行完当前这一行，停在下一行。
- **单步进入（Step Into，常见快捷键 `F11`）**：如果当前行调用了一个函数，就钻进函数里面看细节。
- **继续运行（Continue，常见快捷键 `F5`）**：松开暂停，跑到下一个断点或程序结束。
- **监视（Watch）**：把关心的变量放进小窗口，每走一步实时看它变成了几。

**核心讲解**：
看下面这段有“隐形 Bug”的代码（算 1 到 3 的总和，结果却不对）：
```cpp
#include <iostream>

int main() {
    int sum = 0;
    for (int i = 1; i <= 3; ++i) {
        sum = i;  // 哎呀！不小心写成了 = 而不是 +=
    }
    std::cout << "Sum is: " << sum << '\n'; // 印出 3，而不是 6！
    return 0;
}
```
怎么用调试器 10 秒抓出来？
1. 在 `sum = i;` 那一行左边点一下，设一个**断点**（红点）。
2. 点“**开始调试**”（别点“不调试直接运行”）。
3. 程序会在红点停住，把 `sum` 和 `i` 加进观察窗。
4. 连按 `F10`：你立刻亲眼看到第 2 轮 `i = 2` 后，`sum` 竟然变成了 `2` 而不是 `1 + 2 = 3`！Bug 一眼破案。

在三平台命令行下调试的常用命令对照（Windows GUI 用 VS 按 `F9` 打断点、`F5` 调试、`F10` 单步、`F11` 步入）：
```bash
# Linux / WSL2：使用 GDB
g++ -g -O0 buggy.cpp -o buggy   # -g 带上调试信息，-O0 不要打乱行号优化
gdb ./buggy
# 进入后常用: b 6 (断点) | run (运行) | n (单步跳过) | p sum (看值) | bt (调用栈) | q (退出)

# macOS：使用苹果自带 LLDB（命令和 GDB 几乎一模一样！）
clang++ -g -O0 buggy.cpp -o buggy
lldb ./buggy
# 进入后常用: b 6 (断点) | r (运行) | n (单步跳过) | p sum (看值) | bt (调用栈) | q (退出)
```

**新手常见坑**：
- 编译时忘了加 `-g`（或用了 Release 模式调试），断点根本停不住，或者变量显示 `<optimized out>`。调试一定要用 **Debug 模式**！

**1 分钟小练习**：
在你的 IDE 里给 `Hello, World` 或上面的 `sum` 代码打一个断点，试着单步走完它，亲眼看 `i` 和 `sum` 怎么一格一格变化。

## 阶段 2：C++ 起步——记事、算数、做决定（第 7–16 课）

> **阶段目标**：掌握所有程序通用的“数据 + 计算 + 判断 + 循环 + 函数 + 集合”，能独立写出 200 行左右的命令行小软件。

---

### 第 7 课：变量与常量（储物盒与基础类型）

**一句话看懂**：**变量**就是贴了名字标签的“储物盒”，不同类型决定盒子多大、能装整数还是小数；**常量**则是贴了封条、装好就不许改的盒子。

**名词小辞典**：
- **变量（Variable）**：用来存放数据、并且可以改值的内存空间。
- **数据类型（Data Type）**：告诉编译器这盒子里装的是什么东西。
- **初始化（Initialization）**：造出盒子的同时就放进初始值。在 C++ 里强烈推荐用花括号 `{}` 初始化，能帮你拦住不少粗心错误！
- **常量（`const`）**：一旦设定好就不能再修改的值。

**核心讲解**：
新手最常用的 5 种基础类型：

| 类型 | 装什么 | 大约占多大 | 示例 |
| :--- | :--- | :--- | :--- |
| `int` | 普通整数 | 通常 4 字节（约 ±21 亿） | `int age{20};` |
| `long long` | 超大整数 | 至少 8 字节 | `long long pop{8000000000LL};` |
| `double` | 小数（双精度） | 通常 8 字节（约 15 位有效数字） | `double price{19.99};` |
| `char` | **单个**字符（用单引号） | 1 字节 | `char grade{'A'};` |
| `bool` | 真或假 | 1 字节 | `bool passed{true};` |

```cpp
#include <iostream>

int main() {
    int apples{5};            // 可改的整数盒子
    apples = apples + 2;      // 现在里面是 7

    const double pi{3.14159}; // 加了 const，以后写 pi = 3; 编译器会直接拦下！
    char level{'B'};
    bool is_hungry{true};     // true 显示为 1，false 显示为 0

    std::cout << "Apples: " << apples << ", Pi: " << pi
              << ", Level: " << level << ", Hungry: " << is_hungry << '\n';
    return 0;
}
```

**为什么推荐写 `int x{5};` 而不是 `int x;` 或 `int x = 5.9;`？**
- `int x;` 没有给初值，盒子里装着上次留下的随机垃圾（读它属于严重错误！）。
- `int x{5.9};` 用花括号初始化时，编译器会直接报错提醒你“丢小数啦！”。

**新手常见坑**：
- **起名字乱来**：写 `a`, `b`, `temp1`，三天后自己都忘了是啥。好习惯是见名知意，比如 `user_age`、`total_price`。
- **单引号和双引号搞混**：`'A'` 是单个字符（`char`），`"A"` 是一段文字（字符串），两者不是一回事。

**1 分钟小练习**：
假设你要记录一个商品的名称（暂不用管）、价格、库存数量、是否打折，分别会选上面哪几种类型？哪个值适合加 `const`？

---

### 第 8 课：算数、比较与“且 / 或 / 非”

**一句话看懂**：程序员每天就是把现实规则翻译成三类符号：算数符号做计算，比较符号判大小，逻辑符号拼条件。

**名词小辞典**：
- **运算符（Operator）**：`+ - * / %`、`== != < >`、`&& || !` 这些做运算的符号。
- **取余（`%`）**：除法后剩下的“余数”，例如 `7 % 3` 结果是 `1`。判断奇偶最爱用 `n % 2 == 0`。
- **短路求值（Short-circuit）**：用 `&&`（且）时左边已经为假，右边直接不算；用 `||`（或）时左边已经为真，右边直接不算。

**核心讲解**：
```cpp
#include <iostream>

int main() {
    // 1. 算数运算符的头号新手坑：整数相除会丢掉小数！
    std::cout << (5 / 2) << '\n';     // 输出 2（不是 2.5！）
    std::cout << (5.0 / 2) << '\n';   // 输出 2.5（有一边是小数，结果就是小数）

    int a{5}, b{2};
    // 变量间做精确除法：用 static_cast<double> 显式转换
    double ratio = static_cast<double>(a) / b;
    std::cout << "ratio = " << ratio << '\n'; // 2.5

    // 2. 自增与复合赋值
    int count{10};
    count += 5;   // 等价于 count = count + 5，现在是 15
    ++count;      // 加 1，现在是 16

    // 3. 比较运算符（注意：判断是否相等是两个等号 == ！）
    bool is_equal = (count == 16); // true

    // 4. 逻辑运算符：&& (且)、|| (或)、! (非)
    int age{22};
    bool has_ticket{true};
    bool can_enter = (age >= 18) && has_ticket; // 两个都满足才为真

    std::cout << "equal=" << is_equal << ", enter=" << can_enter << '\n';
    return 0;
}
```

**新手常见坑**：
- **把 `==` 写成 `=`**：`if (x = 5)` 是把 `5` 塞进 `x`，不是问“x 等不等于 5”！
- **连着写数学不等式**：`if (18 <= age <= 60)` 在 C++ 里大错特错！它会被算成 `(18 <= age)` 得到 `0` 或 `1`，再去跟 `60` 比，永远为真！正确写法：`if (age >= 18 && age <= 60)`。

**1 分钟小练习**：
心算一下：`10 % 3`、`7 / 4`、`7 / 4.0`、以及 `!(true && false)` 分别等于什么？

---

### 第 9 课：十六进制与位运算入门（补丁①）

**一句话看懂**：二进制太长人眼看花，于是工程师每 **4 位二进制打包写成 1 个十六进制字符**；而**位运算**就是把一个整数当成一排独立的小电灯开关，一次开/关/查某一个。

**名词小辞典**：
- **十六进制（Hex，开头写 `0x`）**：逢 16 进 1，用 `0–9` 再加上 `A–F`（分别代表 10–15）。比如 `0xFF` 就是十进制 `255`、二进制 `1111 1111`。你在内存地址、网页颜色（如 `#FF8800`）、网络协议、错误码里天天会见到它！
- **位运算（Bitwise Operations）**：直接按二进制的每一位逐位计算：
  - `&` 按位与（两盏灯都亮才亮）——常用来“检查某位是不是 1”
  - `|` 按位或（有一盏亮就亮）——常用来“把某位打开”
  - `^` 按位异或（不一样才亮）——常用来“把某位翻转”
  - `~` 按位取反（0 变 1，1 变 0）
  - `<<` 左移（整体往左挪，低位补 0；对正数每左移 1 位大致等于 ×2）
  - `>>` 右移（整体往右挪）
- **标志位 / 掩码（Bit Flag / Mask）**：用一个整数的不同二进制位同时存好几个开关状态（嵌入式、操作系统权限、游戏状态超常用）。

**核心讲解**：
用 **1 个整数**同时存 3 个文件权限（读、写、执行）：
```cpp
#include <iostream>

int main() {
    // 用 1 << n 造出只有第 n 位是 1 的“开关掩码”
    constexpr unsigned int kRead  = 1u << 0; // 二进制 001 (十进制 1)
    constexpr unsigned int kWrite = 1u << 1; // 二进制 010 (十进制 2)
    constexpr unsigned int kExec  = 1u << 2; // 二进制 100 (十进制 4)

    unsigned int perm = 0;       // 一开始什么权限都没有 (000)
    perm |= (kRead | kWrite);    // 打开“读”和“写” (011)

    // 检查有没有某个权限：用 &
    std::cout << "Can read?  " << ((perm & kRead) != 0) << '\n';   // 1 (有)
    std::cout << "Can exec?  " << ((perm & kExec) != 0) << '\n';   // 0 (没有)

    perm &= ~kWrite;             // 关掉“写”权限 (001)
    perm ^= kExec;               // 翻转“执行”权限 (101)

    std::cout << "Hex value: 0x" << std::hex << perm << '\n';      // 0x5
    return 0;
}
```
> 提示：做位运算时优先用 **无符号整数 `unsigned int`**，避免符号位带来的意外行为。

**新手常见坑**：
- **把 `&&` 和 `&`、`||` 和 `|` 写混**：两个的是逻辑判断（只看真假），一个的是逐位运算！
- **忽视运算符优先级**：`perm & kRead != 0` 会先算 `!=`！保险做法是**多加括号**：`(perm & kRead) != 0`。

**1 分钟小练习**：
十六进制 `0x10` 等于十进制多少？（提示：`1 * 16 + 0`。）如果要把上面代码里的 `kRead` 权限关掉，应该写哪一行？

---

### 第 10 课：让程序和你对话（输入输出与简易计算器）

**一句话看懂**：`std::cout` 把话“推到”屏幕上，`std::cin` 把键盘敲的东西“拉进”变量里——箭头方向就是数据流动的方向。

**名词小辞典**：
- **`std::cin`**：标准输入流（从键盘读数据）。
- **提取运算符 `>>`**：箭头从 `cin` 指向变量，把数据读进变量；遇到空格或换行会自动停下。
- **输入失败状态**：如果你期待读数字，用户却敲了 `"abc"`，`cin` 就会“闹脾气进入失败状态”，必须清理才能继续用。

**核心讲解（完整小作品：简易计算器）**：
```cpp
#include <iostream>
#include <limits>

int main() {
    double a{};
    double b{};
    char op{};

    std::cout << "Enter expression (e.g. 3.5 * 2): ";
    if (!(std::cin >> a >> op >> b)) {
        std::cout << "Input error! Please enter: number operator number\n";
        std::cin.clear(); // 清除出错标志
        std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
        return 1; // 返回非 0 表示异常结束
    }

    if (op == '+') std::cout << a + b << '\n';
    else if (op == '-') std::cout << a - b << '\n';
    else if (op == '*') std::cout << a * b << '\n';
    else if (op == '/') {
        if (b == 0.0) std::cout << "Cannot divide by zero!\n";
        else std::cout << a / b << '\n';
    } else {
        std::cout << "Unknown operator: " << op << '\n';
    }
    return 0;
}
```

**新手常见坑**：
- **用 `std::cin >> name;` 读带空格的句子**：比如输入 `Zhang San`，它只读走 `Zhang`！想读整行文字要用 `std::getline(std::cin, name);`（第 14 课会细讲）。
- **从不检查 `std::cin` 是否成功**：一输错字母程序就开始拿垃圾数据乱算甚至死循环。

**1 分钟小练习**：
编译运行这个计算器，试试输入 `10 / 0` 和 `abc`，看看它是否稳稳拦住异常而不崩溃。

---

### 第 11 课：条件判断——让电脑学会做决定

**一句话看懂**：`if / else` 就是十字路口的交警，看哪个条件成立，就指挥电脑往哪条岔路走；`switch` 则像按电梯楼层按钮，专门处理“对号入座”的多选一。

**名词小辞典**：
- **分支（Branch）**：代码根据条件决定走哪条路。
- **`switch` 穿透（Fallthrough）**：忘记在每个 `case` 末尾写 `break;` 时，程序会一路滑到下一个 `case` 里继续执行。
- **三目运算符 `条件 ? 值A : 值B`**：简单二选一的简写。

**核心讲解**：
```cpp
#include <iostream>

int main() {
    int score{85};

    // 1. if / else if / else：从上到下检查，命中第一个就停
    if (score >= 90) {
        std::cout << "Grade A\n";
    } else if (score >= 80) {
        std::cout << "Grade B\n";
    } else if (score >= 60) {
        std::cout << "Grade C\n";
    } else {
        std::cout << "Need retry\n";
    }

    // 2. switch：适合针对一个整数/字符/枚举做等值匹配
    int day{3};
    switch (day) {
        case 1: std::cout << "Monday\n"; break;
        case 2: std::cout << "Tuesday\n"; break;
        case 3: std::cout << "Wednesday\n"; break;
        default: std::cout << "Other day\n"; break;
    }

    // 3. 三目运算符：短小清晰时用
    const char* status = (score >= 60) ? "Pass" : "Fail";
    std::cout << "Status: " << status << '\n';
    return 0;
}
```

**新手常见坑**：
- **给 `if (...)` 后面多写了一个分号**：`if (score >= 90); { ... }` 会导致不管分数多少，大括号里永远都会执行！
- **直接用 `==` 比较两个小数**：由于二进制精度限制，`0.1 + 0.2 == 0.3` 可能是 `false`！判断小数相等应看差值绝对值是否足够小（`std::abs(a - b) < 1e-9`）。

**1 分钟小练习**：
写一段 `if` 判断一个年份是不是闰年（规则：能被 4 整除但不能被 100 整除，或者能被 400 整除）。

---

### 第 12 课：循环——让电脑不厌其烦地重复干活

**一句话看懂**：知道要干几次，用 `for` 循环；只知道“直到某件事发生为止”，用 `while` 循环。

**名词小辞典**：
- **迭代（Iteration）**：循环体每执行一轮叫一次迭代。
- **`break`**：立刻跳出整个循环，不干了。
- **`continue`**：跳过本轮剩下的代码，直接开始下一轮。
- **死循环（Infinite Loop）**：结束条件永远达不到，程序卡死在循环里转个不停。

**核心讲解（完整小作品：猜数字游戏）**：
```cpp
#include <iostream>

int main() {
    const int secret{42}; // 先用固定数字，第 38 课学 <random> 再换成真随机
    int guess{};
    int attempts{0};

    std::cout << "Guess the number (1-100):\n";
    while (true) {
        std::cout << "> ";
        if (!(std::cin >> guess)) {
            std::cout << "Please enter an integer!\n";
            break;
        }
        ++attempts;

        if (guess < 1 || guess > 100) {
            std::cout << "Out of range, try 1-100.\n";
            continue; // 跳过下面的大小比较，直接进入下一轮
        }
        if (guess < secret) {
            std::cout << "Too small!\n";
        } else if (guess > secret) {
            std::cout << "Too big!\n";
        } else {
            std::cout << "Correct! Attempts: " << attempts << '\n';
            break;    // 猜中了，跳出循环
        }
    }
    return 0;
}
```
再看最标准的 `for` 循环（印 1 到 5）：
```cpp
for (int i = 1; i <= 5; ++i) {
    std::cout << i << ' ';
}
// 输出: 1 2 3 4 5
```

**新手常见坑**：
- **多走一轮或少走一轮（Off-by-one）**：比如要跑 5 次，写了 `i = 0; i <= 5` 结果跑了 6 次。记住标准习惯：**从 `0` 开始配合 `< n`**，刚好跑 `n` 次。

**1 分钟小练习**：
改造上面的猜数字游戏：最多只给用户 7 次机会，超过 7 次还没猜中就打印 `"Game over"` 并结束。

---

### 第 13 课：函数——把常用步骤打包成“小按钮”

**一句话看懂**：把一段会重复用到的代码收进一个有名字的“机器”里，塞进原料（**参数**），吐出成品（**返回值**），以后一按名字就干活。

**名词小辞典**：
- **参数（Parameter）**：函数工作需要的输入材料。
- **返回值（Return Value）**：函数干完活交回的结果；如果不需要交回结果，返回类型写 `void`（空）。
- **作用域（Scope）**：变量能被看到和使用的范围，通常是一对大括号 `{}` 之内。出了括号它就自动销毁了。
- **函数重载（Overloading）**：可以给多个函数起**同一个名字**，只要它们的参数个数或类型不一样，编译器会自动帮你挑对的那个。

**核心讲解**：
```cpp
#include <iostream>

// 函数声明与定义：计算两个整数的最大值
int max_of(int a, int b) {
    return (a > b) ? a : b;
}

// 函数重载：同名，但处理的是小数 double
double max_of(double a, double b) {
    return (a > b) ? a : b;
}

// void 表示只做事，不返回结果
void greet(int times) {
    for (int i = 0; i < times; ++i) {
        std::cout << "Hi!\n";
    }
}

int main() {
    std::cout << max_of(3, 9) << '\n';       // 调用 int 版 -> 9
    std::cout << max_of(2.5, 1.8) << '\n';   // 调用 double 版 -> 2.5
    greet(2);
    return 0;
}
```
好函数的一个金标准：**一个函数只做好一件事**，长度最好别超过 30–40 行，读起来像读英文目录一样清晰。

**新手常见坑**：
- **忘了 `return`**：声明返回 `int` 却在某条分支忘了写 `return`——这是严重错误（未定义行为）。
- **想在函数里改外面的变量却没生效**：默认传参是“**复印一份**”给函数，改的只是复印件！第 24 课学了引用（`&`）就能真正改到原件。

**1 分钟小练习**：
写一个 `bool is_even(int n)` 函数，判断整数 `n` 是不是偶数；再写一个 `int sum_to(int n)` 计算 `1 + 2 + ... + n`。

---

### 第 14 课：文字与清单（`string`、`array` 与 `vector`）

**一句话看懂**：`std::string` 是装一整句话的弹性信封；`std::array` 是固定格子的药盒；`std::vector` 是最常用、想装多少就能自动加格子的魔术背包。

**名词小辞典**：
- **下标（Index）**：列表里每个元素的编号。**程序员世界从 `0` 开始数！** 第一个元素是 `[0]`，最后一个是 `[size - 1]`。
- **`std::vector<T>`**：动态数组，`T` 可以换成 `int`、`double`、`std::string` 等任何类型。
- **范围 `for` 循环**：自动把容器里的东西一个一个拿出来，不用自己数下标，最安全！

**核心讲解**：
```cpp
#include <array>
#include <iostream>
#include <string>
#include <vector>

int main() {
    // 1. 字符串 string
    std::string name{"Alice"};
    name += " Chen";
    std::cout << "Hello, " << name << " (len=" << name.size() << ")\n";

    // 2. 固定长度数组 array（长度在写代码时就定死了）
    std::array<int, 3> fixed{10, 20, 30};
    std::cout << "First fixed: " << fixed[0] << '\n';

    // 3. 动态数组 vector（C++ 日常开发首选容器！）
    std::vector<int> scores{88, 92};
    scores.push_back(75);              // 往末尾追加一个元素
    scores.push_back(99);

    int total{0};
    for (int s : scores) {             // 范围 for：依次取出 scores 里的每个分数
        total += s;
    }
    std::cout << "Average: " << static_cast<double>(total) / scores.size() << '\n';
    return 0;
}
```
关于整行读取含空格的字符串：
```cpp
std::string line;
std::getline(std::cin, line); // 读到回车为止，空格也会保留！
```

**新手常见坑**：
- **下标越界**：`scores` 有 4 个元素（编号 `0, 1, 2, 3`），却去访问 `scores[4]`——`[]` 不会自动报错，可能悄悄读坏内存甚至崩溃。初学者调试时可以优先用 `scores.at(4)`，越界会立刻抛出清晰提示。
- **混用 `cin >>` 和 `getline`**：`cin >> x;` 会把你按下的回车留在输入缓冲里，紧接着的 `getline` 会立刻读到空行！先写 `std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');` 清掉回车。

**1 分钟小练习**：
把你喜欢的 3 道菜名放进 `std::vector<std::string>`，再用范围 `for` 逐行打印出来。

---

### 第 15 课：枚举与结构体（把数据捆成“信息卡片”）

**一句话看懂**：**枚举**是给一堆有限状态起好听的名字（告别让人看不懂的 `0/1/2`）；**结构体**是把一个事物的多个属性捆在一起，变成一张定制卡片。

**名词小辞典**：
- **强类型枚举（`enum class`）**：现代 C++ 推荐写法，不会把不同枚举的名字搞混。
- **结构体（`struct`）**：自定义的一种组合数据类型，比如把“标题 + 金额 + 是否完成”打包成一条 `Task` 或 `Record`。

**核心讲解**：
```cpp
#include <iostream>
#include <string>
#include <vector>

// 强类型枚举：代替让人摸不着头脑的魔法数字 0, 1, 2
enum class Priority { Low, Medium, High };

// 结构体：一张“任务卡片”
struct Task {
    std::string title;
    Priority priority{Priority::Medium};
    bool done{false};
};

int main() {
    std::vector<Task> list;
    list.push_back({"Buy milk", Priority::Low, false});
    list.push_back({"Practice C++", Priority::High, true});

    for (const Task& t : list) { // const& 只是先借来看一眼，避免白复制（第24课细讲）
        std::cout << (t.done ? "[x] " : "[ ] ") << t.title << '\n';
    }
    return 0;
}
```

**新手常见坑**：
- **结构体结尾漏了分号 `;`**：`struct Task { ... };` 右大括号后面**必须有分号**！这是 C++ 最经典的语法细节坑之一。
- **用旧式 `enum` 导致撞名**：两个枚举里都写 `None` 会报错，用 `enum class` 就能靠 `Priority::Low` 区分开。

**1 分钟小练习**：
定义一个 `struct Book`，包含书名 `title`、作者 `author`、页数 `pages` 和是否读完 `finished`，再创建 1 本你喜欢的书并打印信息。

---

### 第 16 课：阶段小作品——命令行待办清单 / 记账本

**一句话看懂**：不学新语法，把第 7–15 课的积木拼在一起，亲手做出你人生中第一个真正有用的 C++ 小工具！

**核心讲解（完整可运行代码）**：
```cpp
#include <iostream>
#include <limits>
#include <string>
#include <vector>

struct TodoItem {
    std::string title;
    bool done{false};
};

void show_list(const std::vector<TodoItem>& items) {
    if (items.empty()) {
        std::cout << "(empty)\n";
        return;
    }
    for (std::size_t i = 0; i < items.size(); ++i) {
        std::cout << (i + 1) << ". "
                  << (items[i].done ? "[x] " : "[ ] ")
                  << items[i].title << '\n';
    }
}

int main() {
    std::vector<TodoItem> items;
    while (true) {
        std::cout << "\n1) Add  2) List  3) Done  4) Quit\n> ";
        int cmd{};
        if (!(std::cin >> cmd)) {
            std::cin.clear();
            std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
            std::cout << "Invalid input.\n";
            continue;
        }
        std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');

        if (cmd == 1) {
            std::cout << "Title: ";
            std::string title;
            std::getline(std::cin, title);
            if (!title.empty()) items.push_back({title, false});
        } else if (cmd == 2) {
            show_list(items);
        } else if (cmd == 3) {
            show_list(items);
            std::cout << "Item number: ";
            std::size_t idx{};
            if ((std::cin >> idx) && idx >= 1 && idx <= items.size()) {
                items[idx - 1].done = true;
            } else {
                std::cin.clear();
                std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
                std::cout << "Invalid number.\n";
            }
        } else if (cmd == 4) {
            break;
        } else {
            std::cout << "Choose 1-4.\n";
        }
    }
    return 0;
}
```
注意这个程序的唯一遗憾：关掉后清单就清空了。别急，学到**第 37 课（文件读写）**我们就会给它加上“永久存档”！

**新手常见坑**：
- 一上来就把整个文件 100 行全写完才编译。**专业习惯是：写完一个小功能（比如只做“添加+显示”）就立刻编译运行一次**，每步都能跑通最踏实！

**1 分钟小练习**：
在这个程序里再加一个菜单项 `5) Delete`，删掉指定编号的待办事项（提示：`items.erase(items.begin() + (idx - 1));`）。

## 阶段 3：职场常用工具与 AI 协作入门（第 17–22 课）

> **阶段目标**：提前把程序员每天上班必用的 5 件趁手工具装进背包（Git、Linux、Python、查资料、AI 审查），后面的学习和做项目会轻松十倍。

---

### 第 17 课：Git 入门——给代码装个“时光机”

**一句话看懂**：再也不用建 `项目_最终版`、`项目_真最终版`、`项目_打死不改版` 了——**Git** 每次存档都会拍一张完整快照，哪天改崩了一秒回到昨天。

**名词小辞典**：
- **Git**：装在你电脑里的代码版本管理软件。
- **仓库（Repository / Repo）**：被 Git 管起来的整个项目文件夹（里面隐藏了一个 `.git` 目录）。
- **提交（Commit）**：给当前改动拍一张快照，并写一句简短说明（比如 `"Add todo delete feature"`）。
- **GitHub / Gitee**：放在网上的代码备份与展示平台，找工作时简历里贴的就是你的 GitHub 链接！
- **`.gitignore`**：告诉 Git 别把垃圾文件（编译出的 `.exe`、临时缓存、密码配置）传上去。

**核心讲解（日常 90% 只用这 6 条命令）**：
```bash
git init                              # 1. 在当前文件夹启用 Git
git status                            # 2. 看看哪些文件改了、哪些没存档
git add main.cpp                      # 3. 把想存档的文件放进“准备区”（全选可用 git add .）
git commit -m "Add calculator demo"   # 4. 正式拍照存档，写清这次改了啥
git log --oneline                     # 5. 查看历史存档列表
git diff                              # 6. 对比“我改了什么还没存档”
```
顺手配置 `.gitignore`（C++ 项目模板）：
```text
build/
*.exe
*.o
*.obj
.env
```

**新手常见坑**：
- **把密码、API Key 或编译产物（几百 MB 的 `build/`）提交进 Git**！哪怕后来删掉了，历史记录里依然能翻出来。
- **提交说明全写 `"update"` `"fix"`**——两周后自己翻历史根本不知道哪次改了啥，尽量写清楚“做了什么”。

**1 分钟小练习**：
把第 16 课的待办清单文件夹做一次 `git init` → `git add` → `git commit`，再随便改一行文字运行 `git diff`，感受它有多清楚。

---

### 第 18 课：Git 团队协作——多人改代码不打架

**一句话看懂**：**分支（Branch）**就像平行宇宙——你在自己的平行宇宙放心实验新功能，测好了再稳稳**合并（Merge）**回主线，绝对不会把同事的代码搞炸。

**名词小辞典**：
- **分支（Branch）**：一条独立的开发线路，默认主线一般叫 `main`。
- **合并（Merge）**：把某个分支的改动融合进当前分支。
- **变基（Rebase）**：把你的改动“摘下来”重新接在主线最新提交后面，让历史看起来像一条干净直线（**不要对已经共享给别人的公共分支乱 rebase！**）。
- **合并冲突（Conflict）**：你和同事同时改了同一个文件的同一行，Git 不敢替你决定留谁的，会标出 `<<<<<<<` 等你手动选好再提交。
- **Pull Request（PR）/ Merge Request（MR）**：在 GitHub/公司平台发起“我想把代码合进主线，请大家帮我检查一下（Code Review）”。

**核心讲解**：
```bash
git switch -c feat/delete-item   # 开一条新分支并切过去
# ... 写代码、测试 ...
git add .
git commit -m "Support deleting todo items"

git switch main                  # 切回主线
git pull                         # 先拉取别人最新改动
git merge feat/delete-item       # 把新功能合并回主线
git branch -d feat/delete-item   # 功能合好了，删掉临时分支
```
遇到冲突时别慌，打开标红文件会看到：
```text
<<<<<<< HEAD
std::cout << "Hello\n";
=======
std::cout << "Hi there\n";
>>>>>>> feat/greeting
```
把 `<<<`、`===`、`>>>` 这几行标记删掉，保留你想要的最终代码，然后 `git add` → `git commit` 就解决了！

**新手常见坑**：
- **直接在 `main` 上闷头改几十个文件不新建分支**，改崩了很难单独退回某一个功能。

**1 分钟小练习**：
在测试仓库里开一个新分支改同一行文字，切回 `main` 也改那一行，然后尝试 `git merge`——亲手制造并解决一次冲突，上班就再也不怕它！

---

### 第 19 课：Linux 命令行破冰（含 Windows 下 WSL2）

**一句话看懂**：世界上绝大多数服务器、云计算、嵌入式设备都跑在 **Linux** 上，没有漂亮桌面，全靠敲简短命令高效操控。

**名词小辞典**：
- **Shell（常见 `bash` / `zsh`）**：你敲命令、它帮你转发给系统执行的翻译壳。
- **WSL2（Windows Subsystem for Linux）**：微软官方提供的功能，让你在 Windows 电脑里一键跑一个原汁原味的 Ubuntu Linux，学习体验极佳！
- **绝对路径 vs 相对路径**：`/home/alice/code`（从根目录 `/` 出发的完整地址）vs `./main.cpp`（当前文件夹下的文件，`..` 代表上一级）。
- **管道（`|`）**：把上一个命令的输出直接喂给下一个命令当输入。
- **权限 `rwx`**：读（read）、写（write）、执行（execute），分三组给：文件主人、同组人、其他人。

**核心讲解（上班天天敲的 12 个高频命令）**：
```bash
pwd                     # 我现在在哪个文件夹？
ls -la                  # 列出所有文件（含隐藏文件和权限）
cd path/to/dir          # 切换目录（cd .. 回上一级）
mkdir -p a/b/c          # 建文件夹
cp a.cpp b.cpp          # 复制
mv old.cpp new.cpp      # 移动或重命名
rm file.txt             # 删除（小心！命令行删除不进回收站！）
cat main.cpp            # 查看短文件内容（长文件用 less）
grep -rn "TODO" src/    # 在 src/ 里递归搜索含 TODO 的行
find . -name "*.cpp"    # 按名字找文件
ps aux | grep my_app    # 查某个程序是不是正在运行（用到了管道 |）
chmod +x run.sh         # 给脚本加上“可执行”权限
```
Windows 安装 WSL2：用管理员打开 PowerShell 敲 `wsl --install`，重启后就能从开始菜单打开 Ubuntu 啦（装完记得 `sudo apt update && sudo apt install g++ gdb cmake git python3`）。

**三平台终端命令速查对照（Windows PowerShell / macOS Zsh / Linux Bash）**：

| 常见操作 | Linux / WSL2 (Bash) | macOS (Zsh) | Windows (PowerShell) |
| :--- | :--- | :--- | :--- |
| 列出全部文件 | `ls -la` | `ls -la` | `Get-ChildItem -Force` |
| 建多级目录 | `mkdir -p a/b/c` | `mkdir -p a/b/c` | `mkdir a\b\c` |
| 搜文件内容 | `grep -rn "TODO" src/` | `grep -rn "TODO" src/` | `Select-String -Path src\* -Pattern "TODO"` |
| 用文件管理器打开当前目录 | `xdg-open .` | `open .` | `explorer .` |
| 装软件 / 开发库 | `sudo apt install <包>` | `brew install <包>` | `winget install <包>` 或 `vcpkg` |

> **macOS 小提醒**：macOS 自带的是 **BSD 版**命令工具（如 `sed -i ''` 需要多跟一对空引号），跟 Linux 的 GNU 版个别参数略有差别，遇到怪报错搜 `"macos <命令>"` 一秒解决！

**新手常见坑**：
- **随手敲 `rm -rf`**：删错了**几乎救不回来**！删之前务必先看清当前路径和通配符，可以先用 `ls` 确认要删哪些。

**1 分钟小练习**：
在 Linux/WSL2 终端里创建一个 `practice` 目录，放两个 `.cpp` 文件，用 `grep -rn "main" .` 找出哪一行包含 `main`。

---

### 第 20 课：Python 小助手入门

**一句话看懂**：C++ 适合写追求速度与底层控制的“主程序”，**Python** 适合写 20 行就能搞定的“自动化小工具”（造测试数据、批量重命名、画性能图、自动跑回归测试）。

**名词小辞典**：
- **脚本语言**：写完不用手动编译，直接 `python3 script.py` 就能跑。
- **缩进语法**：Python 不用 `{}`，而是严格靠前面空几格（通常 4 格）来划分代码块。

**核心讲解（一个真正能帮 C++ 偷懒的脚本：批量造 10 万条测试数据）**：
```python
import random

# 生成一个包含 100000 个随机整数的文件，供你的 C++ 排序/查找程序测速
with open("numbers.txt", "w", encoding="utf-8") as f:
    count = 100_000
    f.write(f"{count}\n")
    for _ in range(count):
        f.write(f"{random.randint(1, 1_000_000)}\n")

print("Done! Generated numbers.txt")
```
再用 `subprocess` 自动跑你的 C++ 程序并核对输出：
```python
import subprocess

result = subprocess.run(["./my_app"], input="3 + 4\n", text=True, capture_output=True)
assert "7" in result.stdout, f"Unexpected output: {result.stdout}"
print("Test passed!")
```

**新手常见坑**：
- **把 Python 当主业学歪了**——作为 C++ 工程师，你不需要钻研 Django/Web 全栈，会读写文件、列表/字典、循环、调用命令就足够让你工作效率翻倍！

**1 分钟小练习**：
试着用 5 行 Python 统计一个文本文件里一共有多少行、最长的一行有几个字。

---

### 第 21 课：怎么自己查英文资料和看懂报错

**一句话看懂**：哪怕工作 10 年的资深工程师，每天也在查文档！高手和新手的区别不是背得多少，而是**卡住后 2 分钟内就能精准找到权威答案**。

**名词小辞典**：
- **`cppreference.com`**：全宇宙最权威的 C++ 标准库在线字典（查函数参数、返回值、从哪个 C++ 版本开始支持）。
- **`learncpp.com`**：公认讲解最清晰、零基础也能读懂的免费 C++ 英文教程。
- **`man` 手册**：Linux 终端自带的离线说明书，敲 `man grep` 或 `man 2 open` 就能看官方用法。

**核心讲解（高效排查 4 步法）**：
1. **去掉你自己的变量名和绝对路径**再搜索：例如 `error: 'cout' is not a member of 'std'`，直接搜这句（多半忘了 `#include <iostream>`）。
2. **认准权威来源**：语言用法先看 `cppreference`，概念教程看 `learncpp`，报错讨论看 Stack Overflow 或官方 GitHub Issues，**别信年代久远、还在教 `void main()` 的老博客**。
3. **善用网页翻译，但保留英文关键词**：比如知道“未定义行为”就是 `undefined behavior`、“悬空指针”就是 `dangling pointer`，搜英文资料质量高十倍。
4. **看 `cppreference` 的三个重点**：① 需要 `#include` 哪个头文件 ② `(since C++20)` 版本标签（你编译器开没开到这个版本） ③ 最下面的 **Example** 代码段（最快看懂用法）。

**新手常见坑**：
- **看到英文报错就关掉或瞎蒙改代码**——把报错第一句复制下来查 30 秒，比瞎猜改半小时快 60 倍。

**1 分钟小练习**：
查一下 `std::vector::push_back` 的头文件是什么、它是在末尾加元素还是开头？再查一下 `std::optional` 是从 C++ 哪个标准版本开始有的？（答案：`C++17`。）

---

### 第 22 课：AI 写代码时代的正确姿势（补丁⑧）

**一句话看懂**：AI 是超级能干但偶尔会“一本正经胡说八道”的实习生——**你可以让它帮你提效，但最终签字负责、能讲清楚每一行的，必须是你。**

**名词小辞典**：
- **幻觉（Hallucination）**：AI 有时会编造根本不存在的 C++ 函数、库参数或错误的边界结论。
- **代码审查（Code Review）**：逐行核对代码逻辑、安全性、边界条件、内存与并发是否正确。

**核心讲解**：
**适合放心让 AI 帮忙的 4 件事**：
1. 用大白话解释一条又长又晦涩的编译器报错（特别是模板报错）。
2. 帮你写重复性代码、CMake 骨架、单元测试用例。
3. 给你讲解陌生概念的生活比方，或把你写的代码做“挑刺评审”。
4. 帮你把自然语言思路翻成初步代码草稿。

**必须亲手逐行审查 AI 写的 C++ 代码的 5 条检查清单**：
1. **有没有越界 / 空指针？**（`v[i]` 有没先判 `i < v.size()`？指针解引用前判 `nullptr` 没？）
2. **有没有泄漏或悬空？**（AI 偶尔还写裸 `new/delete`！优先换成 `vector` / `unique_ptr`；返回引用或 `string_view` 会不会指向已销毁的局部变量？）
3. **有没有用错 C++ 版本？**（你项目用 C++17，AI 却用了 C++20 的 `std::span` 或 `std::format`。）
4. **有没有数据竞争？**（多线程读写同一变量加锁或用 `atomic` 了吗？）
5. **你自己能关掉 AI 重新讲出来吗？**（面试时考官通常不让用 AI，而且会盯着你简历上的项目连追 5 问“为什么这里这样写？”）

**好的提问模板**：
> “我在学 C++20，用 GCC 13 编译。这段代码想实现 [目标]，目前报错是 [贴完整报错原文]。请先告诉我**根本原因**，再给出修改方案，并用注释解释改了哪里。”

**新手常见坑**：
- **阶段 1–4 刚入门时就让 AI 代写全部练习**：就像看别人做俯卧撑以为自己练出了腹肌，一上面试“手撕代码”直接露馅！**练习时先自己写，卡住 15 分钟再让 AI 给“提示而不是完整答案”。**

**1 分钟小练习**：
找一段第 16 课你自己写的函数，问 AI：“请在不改变功能的前提下，像严格的资深 C++ 工程师一样帮我挑 3 个潜在问题或可改进处”，然后**独立判断**它说的每一条到底对不对。

## 阶段 4：C++ 核心关卡——内存、对象与资源（第 23–32 课）

> **阶段目标**：彻底拿下新手最容易劝退的“地址、引用、指针、栈/堆、类、RAII 智能指针、多态与 C 语言兼容”，真正踏入现代 C++ 的核心世界。

---

### 第 23 课：内存到底长什么样？（地址门牌号、栈区 vs 堆区）

**一句话看懂**：内存就是一排排编好门牌号的储物柜；**栈区（Stack）**是随手用、出大括号自动清空的小桌子，**堆区（Heap）**是可以按需申请、空间超大但得自己管借还的大仓库。

**名词小辞典**：
- **内存地址（Address）**：每个字节对应的唯一门牌号（常用十六进制表示，如 `0x7ffee4b2`）。
- **栈区（Stack）**：存放函数里的普通局部变量和调用记录。分配回收极快、大小有限（通常几 MB），变量一离开 `{}` 自动消失。
- **堆区（Heap）**：空间很大（受可用内存限制），适合存大小在运行时才确定的大块数据；手动借用必须记得归还（现代 C++ 用 `vector` / 智能指针自动替你管）。
- **栈溢出（Stack Overflow）**：往栈上塞了太大数组（比如局部写 `int big[10000000];`）或递归死循环停不下来，把小桌子压塌了，程序直接崩！

**核心讲解**：
```cpp
#include <iostream>
#include <vector>

void demo() {
    int local_x{42};                 // 放在栈区，demo() 结束它就自动消失
    std::vector<int> big(100000, 1); // big 的“控制头”在栈上，10 万个整数本体在堆上！
    std::cout << "local_x value = " << local_x
              << ", address = " << &local_x << '\n'; // & 取出门牌号
} // 到这里：local_x 销毁，big 也会自动帮你把堆上的 10 万个整数归还！

int main() {
    demo();
    return 0;
}
```
> 记住一个黄金结论：**普通小变量放栈上；大块/变长数据优先交给 `std::vector` / `std::string`，它们会自动安全地帮你用堆！**

**新手常见坑**：
- 在函数里建一个局部变量，然后试图把它的地址交回外面用——函数一结束桌子清空，那个地址就成了“空屋子”。

**1 分钟小练习**：
运行上面代码连续调用 `demo()` 两次，观察打印出的 `&local_x` 门牌号长什么样；再想一想，为什么 `big` 退出 `demo()` 时不用你手动还内存？

---

### 第 24 课：引用（`&`）——给变量起个“外号”

**一句话看懂**：引用不是新造一个盒子，而是**给已有的储物盒多贴一个外号**——对“外号”做的所有修改，其实就是在改原件本身。

**名词小辞典**：
- **引用（Reference，`T&`）**：变量的别名。必须一出生就绑定到某个真实变量，而且这辈子不能改绑给别人！
- **常量引用（`const T&`）**：“只准看一眼、不准动手改”的别名。函数传大对象（比如 `std::string`、`std::vector`）时的**绝对首选**！

**核心讲解**：
```cpp
#include <iostream>
#include <string>

// 普通传参：会白白复印一份 x，而且改不到原件！
void add_one_copy(int x) { x += 1; }

// 引用传参：x 就是外面那个变量的外号，能真正改原件！
void add_one_ref(int& x) { x += 1; }

// const& 传参：不复印大字符串，还保证函数不会偷偷改掉它
void print_length(const std::string& text) {
    std::cout << "Length of \"" << text << "\" = " << text.size() << '\n';
}

int main() {
    int count{10};
    add_one_copy(count);
    std::cout << "After copy: " << count << '\n'; // 还是 10

    add_one_ref(count);
    std::cout << "After ref:  " << count << '\n'; // 变成 11！

    std::string book{"C++ Handbook for Beginners"};
    print_length(book);
    return 0;
}
```
经验法则：
- 小东西（`int`、`double`、`char`、`bool`）：直接值传递 `int x`。
- 大对象只读（`std::string`、`std::vector`、大 `struct`）：`const T&`。
- 需要函数帮我原地修改：非 const 引用 `T&`。

**新手常见坑**：
- **把“声明里的 `&`”和“表达式里的 `&`”搞混**：`int& r = a;` 是**引用（起外号）**；`&a` 是**取地址（查门牌号）**。长相一样，含义不同，多看几眼就习惯了！

**1 分钟小练习**：
写一个 `void swap_ints(int& a, int& b)` 函数，交换两个整数的值，并在 `main` 里验证交换成功。

---

### 第 25 课：指针（`*`）彻底讲透

**一句话看懂**：引用是“同一个人的外号”，**指针**就是“一张写着别人家门牌号的小纸条”——纸条可以换人写、也可以是空白（`nullptr`），顺着纸条找过去就能读写那家东西。

**名词小辞典**：
- **指针（Pointer，`T*`）**：存放另一个变量内存地址的变量。
- **空指针（`nullptr`）**：纸条上啥都没写（不指向任何有效对象）。解引用空指针会立刻崩溃！
- **解引用（Dereference，`*p`）**：拿着门牌号纸条 `p`，真的开门走进那间屋子读写里面的东西。
- **野指针（Wild Pointer）**：没初始化、纸条上印着随机乱码门牌号——极度危险！
- **悬空指针（Dangling Pointer）**：原本指向的屋子已经被拆掉了（变量销毁/内存释放），纸条却还留着旧门牌号！

**核心讲解**：
```cpp
#include <iostream>

int main() {
    int hp{100};
    int* p = &hp;          // p 这张纸条上写着 hp 的门牌号
    std::cout << "hp addr: " << p << '\n';
    std::cout << "hp val:  " << *p << '\n'; // *p 开门看里面的值 -> 100

    *p = 80;               // 顺着纸条进去改成 80
    std::cout << "hp now:  " << hp << '\n'; // hp 真的变成 80！

    int mp{50};
    p = &mp;               // 纸条改写成 mp 的地址（引用做不到换绑！）
    std::cout << "*p now:  " << *p << '\n'; // 50

    p = nullptr;           // 暂时不指任何人，务必设成 nullptr
    if (p != nullptr) {    // 永远先判空再开门！
        std::cout << *p << '\n';
    }
    return 0;
}
```
**什么时候用引用，什么时候用指针？**
- 只要“一定存在、不用换人”：**优先用引用 `&`**（更安全、不用判空）。
- 如果“可能为空（找不到/可选）”或“需要重新指向别的对象”：用指针 `*`（或现代 C++ 用 `std::optional`）。

**面试必考口诀：`const` 修饰指针的 3 种写法（从右往左读！）**：
```cpp
int x = 1, y = 2;
const int* p1 = &x;       // 从右往左读：指针 -> 指向 const int（不能通过 *p1 改 x，但可以 p1 = &y 换指别人）
int* const p2 = &x;       // 从右往左读：const 指针 -> 指向 int（可以 *p2 = 9 改 x，但不能换指别人）
const int* const p3 = &x; // 双重锁死：既不能改 *p3，也不能换指别人！
```
*(小记忆法：看 `const` 贴在 `*` 左边还是右边——**左定值，右定向**！)*

**新手常见坑**：
- **把 `int* p;` 不初始化就直接 `*p = 5;`**——就像顺着一张乱写门牌号的小纸条去踹陌生人家门！养成习惯：**声明指针立刻赋地址或 `nullptr`**。

**1 分钟小练习**：
对比 `int* p = &a;` 里的 `*` 和 `*p = 99;` 里的 `*`，用自己的话说清它们分别是什么意思。

---

### 第 26 课：手动借还内存与四大灾难

**一句话看懂**：用 `new` 向堆仓库借一块地，用完必须配对写 `delete` 归还——忘了还、还两次、用过界、乱摸已销毁的地，就是 C++ 臭名昭著的四大灾难。

**名词小辞典**：
- **`new` / `delete`**：在堆上申请单个对象 / 释放单个对象。
- **`new[]` / `delete[]`**：申请数组 / 释放数组（**必须成对！** 申请带 `[]`，释放也必须带 `[]`）。
- **内存泄漏（Memory Leak）**：只借不还，程序跑久了把电脑内存吃光被系统杀掉。
- **重复释放（Double Free）**：同一块地 `delete` 两次，直接破坏内存管理表导致崩溃或安全漏洞。
- **未定义行为（Undefined Behavior, UB）**：违反 C++ 规则（如越界、悬空、未初始化读取）。编译器不保证报错，可能今天“碰巧正常”、明天上线突然炸掉！

**核心讲解**：
看懂原理（**但日常写代码尽量别手写 `new`/`delete`，第 29 课马上教你更好的智能指针！**）：
```cpp
#include <iostream>

int main() {
    int* p = new int{42};   // 向堆申请 1 个 int
    std::cout << *p << '\n';
    delete p;               // 用完归还
    p = nullptr;            // 立刻把纸条擦空，防后续误用成悬空指针

    // 数组版本（现实里请直接用 std::vector<int>(5)！）
    int* arr = new int[5]{1, 2, 3, 4, 5};
    delete[] arr;           // 必须带 [] !
    arr = nullptr;
    return 0;
}
```
> 现代 C++ 第一铁律：**能用 `std::vector`、`std::string`、`std::unique_ptr`，就绝对别自己手写裸 `new` / `delete`！**

**新手常见坑**：
- 申请了 `new int` 后，中途函数提前 `return` 了或者抛异常了，结果跳过 `delete` 泄漏了——这就是为什么下一节的 **RAII** 如此伟大！

**1 分钟小练习**：
找出这句代码的隐患：`int* a = new int[10]; delete a;`（答：应该用 `delete[] a;`；更好的办法是直接 `std::vector<int> a(10);`。）

---

### 第 27 课：类（`class`）——把“数据”和“动作”打包

**一句话看懂**：`struct` 像一张只写信息的表格，**`class`（类）**像一台带保护外壳的咖啡机——里面有豆仓和管线（私有数据 `private`），外面只露出安全的按钮（公开接口 `public`）。

**名词小辞典**：
- **封装（Encapsulation）**：把容易改坏的内部数据藏进 `private`，只允许通过 `public` 方法按规矩操作（例如银行账户余额不能被外面直接改成 `-99999`）。
- **对象 / 实例（Object / Instance）**：按“类”这张图纸造出来的具体实物（图纸叫 `BankAccount`，你的账户叫 `my_acc`）。
- **成员函数（Method）**：属于这个类的函数；后面加 `const` 表示“只读不改”。
- **`this` 指针**：成员函数里隐含指向“当前正在操作哪一个对象自己”的指针。
- **`struct` vs `class`**：技术上唯一区别是默认访问权限：`struct` 默认 `public`，`class` 默认 `private`。习惯上纯打包数据用 `struct`，需要保护规则（不变量）用 `class`。

**核心讲解**：
```cpp
#include <iostream>

class BankAccount {
public:
    explicit BankAccount(double initial_balance)
        : balance_{initial_balance >= 0 ? initial_balance : 0.0} {}

    bool deposit(double amount) {
        if (amount <= 0) return false;
        balance_ += amount;
        return true;
    }

    bool withdraw(double amount) {
        if (amount <= 0 || amount > balance_) return false;
        balance_ -= amount;
        return true;
    }

    double balance() const { return balance_; } // const 表示保证不修改账户

private:
    double balance_{0.0}; // 锁起来，外面写 acc.balance_ = 999999; 会被编译器拦截！
};

int main() {
    BankAccount acc{100.0};
    acc.deposit(50.0);
    std::cout << "Withdraw 200 ok? " << acc.withdraw(200.0) << '\n'; // 0 (失败)
    std::cout << "Balance: " << acc.balance() << '\n';               // 150
    return 0;
}
```

**新手常见坑**：
- 写类时把所有成员函数都忘了写 `public:`，结果外面啥都调用不到（因为 `class` 默认全都是 `private`）。
- 没给 getter 函数（只读函数）加末尾的 `const`，导致别人拿到 `const BankAccount&` 时竟然连 `balance()` 都调不了！

**1 分钟小练习**：
给 `BankAccount` 加一个成员函数 `bool can_afford(double price) const`，判断余额够不够买某个价格的商品。

---

### 第 28 课：对象的出生与退场（构造、析构与初始化列表）

**一句话看懂**：每个对象都有**出生仪式（构造函数）**和**退场收拾（析构函数）**——刚生出来自动准备工具，离开 `{}` 消失前自动关门关灯。

**名词小辞典**：
- **构造函数（Constructor）**：名字和类相同、没有返回类型；造出对象时自动调用。
- **成员初始化列表**：构造函数冒号 `:` 后面的初始化写法，效率更高，也是 `const` 成员和引用成员唯一能初始化的地方。
- **`explicit`**：防止编译器偷偷把一个参数“自动变身”成你的类对象（单参数构造函数通常都应加 `explicit`）。
- **析构函数（Destructor，`~类名()`）**：对象生命结束时自动执行，负责释放占用的文件、锁、内存等资源。
- **拷贝构造函数**：用已有对象“复印”出一个新对象时调用。

**核心讲解**：
```cpp
#include <iostream>
#include <string>

class Logger {
public:
    explicit Logger(std::string tag) : tag_{std::move(tag)} {
        std::cout << "[Open ] " << tag_ << '\n';
    }
    ~Logger() {
        std::cout << "[Close] " << tag_ << '\n';
    }
private:
    std::string tag_;
};

int main() {
    Logger outer{"Outer"};
    {
        Logger inner{"Inner"};
        std::cout << "Doing work...\n";
    } // 离开小括号：inner 立刻自动析构！
    std::cout << "Back in outer\n";
    return 0;
} // 离开 main：outer 自动析构！
// 输出顺序：Open Outer -> Open Inner -> Doing work -> Close Inner -> Back in outer -> Close Outer
```
注意析构顺序永远与构造顺序**相反**（先开的最后关，像叠盘子一样）。

**新手常见坑**：
- **在初始化列表里乱排顺序**：成员真正初始化的顺序**永远是它们在 `private:` 里声明的顺序**，不是你写在冒号后面的顺序！

**1 分钟小练习**：
预测如果把两个对象 `a` 和 `b` 顺序写在同一个大括号里（先 `a` 后 `b`），谁先析构？（答：`b` 先析构，`a` 后析构。）

---

### 第 29 课：RAII 与智能指针（C++ 最重要的安全哲学）

**一句话看懂**：**RAII**（资源获取即初始化）的本质就一句话——**“借什么东西，就把它交给一个栈上小管家；不管函数正常结束、提前 `return` 还是报错崩溃，小管家退场时都会自动把东西还回去。”**

**名词小辞典**：
- **RAII（Resource Acquisition Is Initialization）**：C++ 的灵魂哲学。内存、打开的文件、数据库链接、多线程锁，全部靠对象的构造获取、析构释放！
- **`std::unique_ptr<T>`（独占智能指针）**：一块堆内存**同时只能有 1 个主人**，几乎零额外开销，主人离开作用域自动 `delete`。**日常默认首选！**
- **`std::shared_ptr<T>`（共享智能指针）**：允许多个主人共同拥有，内部记一个“引用计数”（几个人在用），最后 1 个人走时才释放。
- **`std::weak_ptr<T>`（弱引用）**：只是“偶尔看看在不在”，不增加引用计数。专门破解 `shared_ptr` 互相指着对方导致谁也释放不掉的**循环引用**死局！

**核心讲解**：
```cpp
#include <iostream>
#include <memory>
#include <string>

struct Hero {
    std::string name;
    explicit Hero(std::string n) : name{std::move(n)} { std::cout << name << " created\n"; }
    ~Hero() { std::cout << name << " destroyed\n"; }
};

int main() {
    // 1. 独占指针：永远优先用 std::make_unique，告别裸 new/delete！
    auto p1 = std::make_unique<Hero>("Warrior");
    std::cout << "Name: " << p1->name << '\n'; // -> 等于先解引用再取成员

    // unique_ptr 不能复制，但可以“转移所有权”给 p2
    auto p2 = std::move(p1); // 移交后 p1 自动变成 nullptr

    // 2. 共享指针：确实需要多个地方共同持有时才用
    auto s1 = std::make_shared<Hero>("Mage");
    {
        auto s2 = s1; // 引用计数变成 2
        std::cout << "use_count = " << s1.use_count() << '\n';
    } // s2 销毁，计数变回 1，Mage 还活着！
    std::cout << "use_count = " << s1.use_count() << '\n';
    return 0;
} // s1 和 p2 自动销毁，两个 Hero 全部安全释放，0 泄漏！
```

**新手常见坑**：
- **无脑到处用 `shared_ptr`**：增加了原子计数开销，还容易制造循环引用泄漏。记住：**默认用栈对象/容器 → 需要动态多态或堆对象用 `unique_ptr` → 真有多方共享所有权才用 `shared_ptr`**！
- **互相 `shared_ptr`**：A 持有 B 的 `shared_ptr`，B 又持有 A 的 `shared_ptr`，计数永远为 1，永远释放不掉！把其中一边改成 `weak_ptr` 就解开了。

**1 分钟小练习**：
画一张小图：如果 `s1` 指向 `Mage`，又拷贝给 `s2` 和 `s3`，`use_count()` 是多少？当 `s2` 离开作用域后又是多少？

---

### 第 30 课：继承与多态（虚函数、接口与组合）

**一句话看懂**：**继承**让不同类共用同一份骨架（比如猫和狗都是动物）；**多态**让你只需要喊一声“叫吧！”，系统会自动看眼前其实是猫就“喵”、是狗就“汪”。

**名词小辞典**：
- **基类 / 父类（Base）** 与 **派生类 / 子类（Derived）**。
- **虚函数（`virtual`）**：允许子类重写、并在运行期自动按“真实对象类型”挑对的版本调用。
- **`override`**：告诉编译器“我确实想重写父类的虚函数”，拼错函数名时编译器会立刻提醒你！**务必每次都写上！**
- **纯虚函数（`= 0`）与抽象类（接口）**：父类只定规矩不写具体做法，子类必须实现。
- **虚析构函数（`virtual ~Base() = default;`）**：**只要一个类打算被继承并当基类指针用，析构函数就必须加 `virtual`！** 否则 `delete base_ptr` 只会调父类析构、漏掉子类资源。

**核心讲解**：
```cpp
#include <iostream>
#include <memory>
#include <vector>

class Shape {
public:
    virtual ~Shape() = default;         // 铁律：多态基类一定要有虚析构！
    virtual double area() const = 0;    // 纯虚函数：每种形状必须自己算面积
};

class Circle : public Shape {
public:
    explicit Circle(double r) : r_{r} {}
    double area() const override { return 3.14159 * r_ * r_; }
private:
    double r_;
};

class Rect : public Shape {
public:
    Rect(double w, double h) : w_{w}, h_{h} {}
    double area() const override { return w_ * h_; }
private:
    double w_, h_;
};

int main() {
    std::vector<std::unique_ptr<Shape>> shapes;
    shapes.push_back(std::make_unique<Circle>(2.0));
    shapes.push_back(std::make_unique<Rect>(3.0, 4.0));

    for (const auto& s : shapes) {
        std::cout << "Area = " << s->area() << '\n'; // 自动调对各自的版本！
    }
    return 0;
}
```
工程经验：**组合优于继承**！如果只是想复用别人的功能（比如“汽车**有一个**引擎”，而不是“汽车**是一种**引擎”），把 `Engine` 当作 `Car` 的成员变量，代码会灵活清爽得多。

**新手常见坑**：
- **对象切片（Object Slicing）**：把 `Circle` 直接按值存进 `std::vector<Shape>`（不是指针/引用），多出来的 `r_` 部分会被“一刀切掉”！多态必须搭配指针或引用使用。

**1 分钟小练习**：
在上面例子里再加一个 `Triangle`（底 `b`、高 `h`，面积 `0.5 * b * h`）放进 `shapes`，你会发现主循环 `for` 一行都不用改！

---

### 第 31 课：运算符重载与深浅拷贝（三/五/零法则）

**一句话看懂**：运算符重载让你的自定义类型也能用 `+`、`==` 写得像数学一样顺眼；而“深浅拷贝”讲的是**复印一把带钥匙的盒子时，只复印了钥匙（两人共用一屋迟早打架），还是连屋子也重新造一间。**

**名词小辞典**：
- **浅拷贝（Shallow Copy）**：逐字段照抄。如果类里藏着裸指针，拷贝后两个对象指着**同一块内存**，析构时会重复释放两次崩溃！
- **深拷贝（Deep Copy）**：给新对象重新申请一块独立内存，把内容完整复制过去。
- **零法则（Rule of Zero）**：尽量只用 `string`/`vector`/`unique_ptr` 当成员，这样你**一个**析构/拷贝/移动函数都不用手写！**（最强推荐）**
- **三 / 五法则（Rule of Three / Five）**：万一你的类确实自己管着裸资源，只要手写了析构函数、拷贝构造、拷贝赋值中的任何一个，就通常需要把它们（加上 C++11 的移动构造、移动赋值共 5 个）全部考虑清楚并写全或 `= delete` 禁掉。

**核心讲解**：
```cpp
#include <iostream>

struct Vec2 {
    double x{0}, y{0};

    // 重载 + ：让两个二维向量可以直接 v1 + v2
    Vec2 operator+(const Vec2& other) const {
        return {x + other.x, y + other.y};
    }
    // C++20 可以一行生成 == 和 !=
    bool operator==(const Vec2& other) const = default;
};

int main() {
    Vec2 a{1.0, 2.0}, b{3.0, 4.0};
    Vec2 c = a + b;
    std::cout << "(" << c.x << ", " << c.y << ")\n"; // (4, 6)
    std::cout << "Same? " << (c == Vec2{4.0, 6.0}) << '\n';
    return 0;
}
```

**新手常见坑**：
- **为了炫技乱重载运算符**：比如用 `+` 去删文件、用 `<<` 去发邮件。**只有语义像数学/容器那样一目了然时**才重载！

**1 分钟小练习**：
为什么用了 `std::vector<int>` 当成员变量的类，自动就满足“零法则”且不会浅拷贝崩溃？（答：`vector` 自己已经写好了正确的深拷贝、移动和析构。）

---

### 第 32 课：C 语言兼容性必修课

**一句话看懂**：C++ 是站在 C 语言肩膀上长出来的，公司里大量底层库、硬件驱动、音视频库（如 FFmpeg）还是纯 C 接口——会看懂它，工作里少踩一半坑。

**名词小辞典**：
- **`malloc` / `free`**：C 语言手动借还内存的函数（不会调 C++ 构造/析构函数，**绝不能和 `new`/`delete` 混搭！**）。
- **C 风格字符串（`const char*`）**：一串末尾带隐藏 `'\0'` 结束符的字符数组。忘了留位置放 `'\0'` 就会一路读爆内存！
- **函数指针**：存着某个函数入口地址的变量，C 语言常用它实现“干完活通知我”（回调）。
- **`extern "C"`**：告诉 C++ 编译器“请按 C 语言的简单起名规则导出/引用这个函数”，用来和 C 库无缝对接。

**核心讲解**：
```cpp
#include <cstdio>   // C 语言的 printf 在 C++ 里的头文件
#include <cstring>  // strlen 等
#include <string>

// 函数指针：接收一个返回 int、参数为 (int, int) 的函数
using MathOp = int(*)(int, int);
int add(int a, int b) { return a + b; }

extern "C" int c_compatible_api(int x) { return x * 2; }

int main() {
    const char* cstr = "hello"; // 实际占 6 字节: 'h','e','l','l','o','\0'
    std::printf("len=%zu, text=%s\n", std::strlen(cstr), cstr);

    // 边界：和 C 接口交互时，std::string::c_str() 随时可以交出 const char*
    std::string modern{"world"};
    std::printf("modern=%s\n", modern.c_str());

    MathOp op = &add;
    std::printf("op(3, 4) = %d\n", op(3, 4));
    return 0;
}
```

**新手常见坑**：
- 用 `malloc` 申请的对象拿 `delete` 释放，或者 `new` 的拿 `free` 释放——这是铁板钉钉的未定义行为！
- 用老式不检查长度的 `strcpy` / `gets`（`gets` 已被删除！），写 C 字符串必须注意边界，能用 `std::string` 就用 `std::string`。

**1 分钟小练习**：
字符串 `"ABC"` 在内存里作为 C 字符串存着时，一共占几个字节？最后一个字节是什么？（答：4 个字节，最后是 `'\0'`。）

## 阶段 5：多文件工程、构建与标准库（第 33–42 课）

> **阶段目标**：告别“几百行全塞一个文件”，学会拆工程、看懂编译链接、用 CMake 管项目、处理错误、读写文件、掌握时间/随机数和强大的 STL 官方工具箱。

---

### 第 33 课：把代码拆成多个文件（`.h` 与 `.cpp`）

**一句话看懂**：写一本书不能全挤在一张纸上——**头文件（`.h` / `.hpp`）**是“目录”，告诉别人你提供了什么功能；**源文件（`.cpp`）**是“正文”，写清楚具体怎么实现。

**名词小辞典**：
- **声明（Declaration）**：只说“有这么个函数叫 `add`”，不写大括号里的内容。
- **定义（Definition）**：真正把函数体实现出来。
- **`#pragma once`（或头文件保护符 `#ifndef`）**：防止同一个头文件被不小心引入两次造成“重复定义”报错。
- **ODR（单一定义规则）**：普通非 `inline` 函数或全局变量，在整个程序里**只能定义一次**（但可以声明很多次）。

**核心讲解**：
推荐的 3 文件结构：

`math_utils.h`（目录）：
```cpp
#pragma once

int add(int a, int b); // 只有声明
```

`math_utils.cpp`（正文）：
```cpp
#include "math_utils.h" // 引自己的头文件用双引号 ""，系统库用尖括号 <>

int add(int a, int b) {
    return a + b;
}
```

`main.cpp`（使用方）：
```cpp
#include <iostream>
#include "math_utils.h"

int main() {
    std::cout << add(3, 5) << '\n';
    return 0;
}
```
编译时把所有 `.cpp` 一起交给编译器（**不用把 `.h` 列在命令里**）：
```bash
g++ -std=c++20 main.cpp math_utils.cpp -o app
```

**新手常见坑**：
- **在 `.h` 里写 `using namespace std;`**：会把整个标准库的名字强行倒进所有包含它的文件里，早晚引起大面积撞名报错！永远别在头文件里写 `using namespace std;`。
- **把普通非 `inline` 函数体直接写进 `.h`**：两个 `.cpp` 同时 `#include` 它就会在链接阶段报 `multiple definition`！

**1 分钟小练习**：
把第 13 课里的 `is_even` 和 `sum_to` 拆成 `utils.h`、`utils.cpp`、`main.cpp` 三个文件并编译运行。

---

### 第 34 课：揭秘代码变成程序的 4 步（预处理 → 编译 → 汇编 → 链接）

**一句话看懂**：按下“运行”按钮后，幕后有一条 4 站流水线；看懂这条流水线，你就能一眼分清“语法错”和“找不到实现”。

**名词小辞典**：
- **预处理（Preprocessing）**：处理所有 `#` 开头的指令（如把 `#include` 对应文件原地粘贴进来、替换 `#define` 宏）。
- **编译（Compilation）**：把单个 `.cpp` 翻译成汇编语言（检查语法和类型）。
- **汇编（Assembly）**：把汇编翻成机器码目标文件（`.o` / `.obj`）。
- **链接（Linking）**：把所有 `.o` 文件和用到的库拼成最终的 `.exe`/可执行程序，帮每处函数调用连上真正的实现地址！
- **静态库（`.a` / `.lib`）**：直接把库代码整块拷进你的成品文件——文件变大，但搬去别处不怕缺库。
- **动态库（`.so` / `.dll` / `.dylib`）**：成品文件只留个记号，**运行时**才去加载它——多个程序可共享省内存，但找不到库会启动失败！

**核心讲解**：
以后看到两大经典报错立刻破案：
1. **`error: 'foo' was not declared in this scope`**（编译阶段）→ 没写 `#include` 或没声明。
2. **`undefined reference to 'foo(int)'`** 或 MSVC `LNK2019`（**链接阶段**）→ 声明了，但**忘了写实现，或者漏把对应的 `.cpp`/库加进编译命令**！

**查库依赖与符号的三平台三剑客（排 `undefined reference` 和缺动态库神器！）**：
```bash
# Linux
ldd ./app                      # 查看程序依赖哪些 .so 动态库、是不是 not found
nm -C math_utils.o             # 看 .o 或库里导出了哪些函数符号（-C 自动还原 C++ 名字）
readelf -s ./app | grep add    # 看 ELF 符号表细节

# macOS
otool -L ./app                 # 等价于 ldd，查依赖哪些 .dylib 与 @rpath
nm -gC math_utils.o            # 看导出的符号表

# Windows（VS 开发者命令行）
dumpbin /dependents app.exe    # 查依赖哪些 .dll
dumpbin /symbols math_utils.obj # 查符号表（也可下载图形工具 Dependencies 查缺失 DLL）
```

**新手常见坑**：
- 只改了一个 `.cpp` 时，CMake/IDE 只会重新编译这个文件，然后重新链接——这就是为什么要拆文件，大项目不用每次全量重编半小时！

**1 分钟小练习**：
运行 `g++ -c math_utils.cpp -o math_utils.o` 看看单独生成 `.o` 目标文件；再试着只写 `g++ main.cpp -o app`（故意漏掉 `math_utils.cpp`），亲眼见识一次经典的 `undefined reference` 报错！

---

### 第 35 课：CMake 入门——一键指挥编译的管家

**一句话看懂**：当项目有 20 个 `.cpp` 和 3 个第三方库时，谁还手敲 `g++` 命令？**CMake** 就是你写好一张清单 `CMakeLists.txt`，它替你生成各个平台对应的构建脚本，一键编译！

**名词小辞典**：
- **CMake**：跨平台构建系统生成器（业界绝对主流标准）。
- **Target（目标）**：CMake 里的核心单位——比如一个可执行程序（`add_executable`）或一个库（`add_library`）。
- **Out-of-source build（目录外构建）**：把所有编译垃圾全丢进独立的 `build/` 文件夹，源码干干净净，想重来删掉 `build/` 就行！

**核心讲解（现代 CMake 干净模板 `CMakeLists.txt`）**：
```cmake
cmake_minimum_required(VERSION 3.20...4.0)
project(my_todo LANGUAGES CXX)

# 统一指定 C++20 标准
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# 定义一个可执行程序 Target，列出它的源文件
add_executable(my_todo
    src/main.cpp
    src/math_utils.cpp
)

# 给这个 Target 单独配头文件搜索路径和警告选项（推荐写法！）
target_include_directories(my_todo PRIVATE include)
if(MSVC)
    target_compile_options(my_todo PRIVATE /W4 /utf-8)
else()
    target_compile_options(my_todo PRIVATE -Wall -Wextra -Wpedantic)
endif()
```
标准构建三步命令（Windows / Linux / macOS 完全一样！）：
```bash
cmake -S . -B build          # 1. 根据清单生成构建文件到 build/
cmake --build build          # 2. 真正编译链接
./build/my_todo              # 3. 运行（Windows 多配置一般在 build/Debug/my_todo.exe）
```

**新手常见坑**：
- **在源码根目录直接敲 `cmake .`**：会把临时文件撒得满屋都是！永远用 `-S . -B build`。
- 改了目录结构后忘了把新 `.cpp` 加进 `CMakeLists.txt`（老手也建议显式列出，比 `GLOB` 更稳）。
- **CMake 4.x 常见坑（2026 年最新）**：CMake 4（当前 4.5.x）已彻底移除对 `< 3.5` 的旧策略兼容！新项目请用 `VERSION 3.20...4.0` 范围写法；若编译老旧第三方库报错，可临时加上 `-DCMAKE_POLICY_VERSION_MINIMUM=3.5`。

**1 分钟小练习**：
把第 33 课的 3 文件项目套上这份 `CMakeLists.txt`，跑通 `cmake -S . -B build` 和 `cmake --build build`。

---

### 第 36 课：命名空间与“出错了怎么办”

**一句话看懂**：**命名空间**像姓氏（张家的 `print` 和李家的 `print` 不撞名）；而**错误处理**决定程序遇到意外时是优雅提示用户，还是直接暴毙。

**名词小辞典**：
- **`namespace`**：给函数、类加一层“姓氏前缀”。官方标准库都在 `std` 里。
- **异常（Exception：`try / catch / throw`）**：出错时直接“向上呼救”，一路弹回有人接住的地方（适合很少发生的严重错误；注意游戏/嵌入式/高频交易很多公司会禁用异常）。
- **`std::optional<T>`（C++17）**：“可能有值，也可能没有（`std::nullopt`）”——用来替代“返回 `-1` 代表没找到”的脆弱老套路！
- **`std::expected<T, E>`（C++23）**：要么成功带着结果 `T`，要么失败带着错误原因 `E`。
- **`assert`（断言）**：开发期调试用的“不可能发生”检查（Release 发布版通常会被关闭，**不能用它校验用户输入**）。

**核心讲解**：
```cpp
#include <cassert>
#include <iostream>
#include <optional>
#include <stdexcept>
#include <string>

namespace mylib {
    // 推荐：可预期的“找不到/解析失败”，用 optional 或错误码，干净利落
    std::optional<int> find_first_even(int a, int b) {
        if (a % 2 == 0) return a;
        if (b % 2 == 0) return b;
        return std::nullopt; // 明确表示“没找到”
    }

    // 异常示例：不合法参数时抛出
    int divide(int a, int b) {
        if (b == 0) throw std::invalid_argument("divisor cannot be zero");
        return a / b;
    }
}

int main() {
    auto res = mylib::find_first_even(3, 8);
    if (res.has_value()) std::cout << "Found: " << *res << '\n';

    try {
        std::cout << mylib::divide(10, 0) << '\n';
    } catch (const std::exception& e) {
        std::cout << "Caught error: " << e.what() << '\n';
    }
    return 0;
}
```

**新手常见坑**：
- **用异常控制普通业务流程**（比如在正常循环里每秒抛几千次异常）——性能差且代码像乱飞的跳转。
- **`catch (...)` 吞掉错误啥也不干**——出了问题连一点线索都没留下，最让队友崩溃！

**1 分钟小练习**：
把 `find_first_even(3, 5)` 跑一遍，看看 `res.value_or(-1)` 会返回什么？（答：`-1`，非常清爽的默认值写法！）

---

### 第 37 课：文件读写与文件夹操作（让记账本永久存档！）

**一句话看懂**：`std::ifstream` 像从硬盘文件“倒水读出来”，`std::ofstream` 像往硬盘文件“灌水写进去”，而 **`std::filesystem`** 帮你新建文件夹、查文件存不存在、遍历目录。

**名词小辞典**：
- **`std::ifstream`**：读文件流（input file stream）。
- **`std::ofstream`**：写文件流（output file stream），默认会覆盖原文件；想往末尾追加要加 `std::ios::app`。
- **`std::filesystem`（C++17）**：官方跨平台文件管理库（路径拼接自动帮你处理 Windows `\` 和 Linux `/`！）。

**核心讲解**：
```cpp
#include <filesystem>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

namespace fs = std::filesystem;

void save_todos(const fs::path& file, const std::vector<std::string>& items) {
    std::ofstream out(file);
    if (!out) {
        std::cerr << "Failed to open for writing: " << file << '\n';
        return;
    }
    for (const auto& s : items) {
        out << s << '\n';
    }
} // 离开作用域 out 自动关闭文件（又是 RAII！）

std::vector<std::string> load_todos(const fs::path& file) {
    std::vector<std::string> items;
    if (!fs::exists(file)) return items;

    std::ifstream in(file);
    std::string line;
    while (std::getline(in, line)) {
        if (!line.empty()) items.push_back(line);
    }
    return items;
}

int main() {
    fs::path p = fs::path{"data"} / "todos.txt"; // / 会自动拼出跨平台路径
    fs::create_directories(p.parent_path());

    save_todos(p, {"Learn fstream", "Save my progress"});
    for (const auto& item : load_todos(p)) {
        std::cout << "- " << item << '\n';
    }
    return 0;
}
```

**二进制文件读写（`std::ios::binary`，存数值/协议/自定义数据格式必备）**：
```cpp
#include <cstdint>
#include <fstream>
#include <iostream>

int main() {
    std::uint32_t magic = 0x12345678u;
    {
        std::ofstream bout("data.bin", std::ios::binary);
        bout.write(reinterpret_cast<const char*>(&magic), sizeof(magic));
    }
    std::uint32_t loaded = 0;
    {
        std::ifstream bin("data.bin", std::ios::binary);
        bin.read(reinterpret_cast<char*>(&loaded), sizeof(loaded));
    }
    std::cout << std::hex << "loaded = 0x" << loaded << '\n';
    return 0;
}
```
*(提示：跨机器传输或长期存档的二进制文件，务必按第 63 课约定好**固定宽度整数**与**大小端序**，不要盲目把带指针或对齐空洞的 `struct` 直接 `write` 出去！)*

**新手常见坑**：
- **不检查 `if (!out)` / `if (!in)`** 就闷头读写，路径写错或没权限时静默失败还以为成功了！
- **相对路径找错地方**：程序运行时是以“当前工作目录”为起点找文件的，不一定等于 `.exe` 所在文件夹。

**1 分钟小练习**：
把第 16 课的待办清单接上 `save_todos` 和 `load_todos`：启动时自动读取 `todos.txt`，退出前自动保存——你的第一个“重启不丢数据”的小软件就诞生了！

---

### 第 38 课：时间库 `std::chrono` 与靠谱随机数 `<random>`（补丁②）

**一句话看懂**：测量代码跑多久必须用**只往前走的秒表（单调时钟）**，而别用可能被网路校准拨回昨天的挂钟；生成随机数也请告别粗糙的老 `rand()`，改用 `<random>`。

**名词小辞典**：
- **`steady_clock`（单调时钟）**：只增不减的秒表，**永远用来算耗时和超时！**
- **`system_clock`（系统墙钟）**：电脑右下角的当前日期时间，会受用户改时间/NTP 对时/夏令时影响，用来打时间戳和显示日期。
- **时区与夏令时坑**：服务端存储和传输时间**一律用 UTC（世界协调时间）或 Unix 时间戳（自 1970-01-01 的秒/毫秒数）**，只在给用户看的那一刻再转成本地时区！
- **MT19937 伪随机引擎**：`<random>` 里的常用高质量随机生成器。

**核心讲解**：
```cpp
#include <chrono>
#include <iostream>
#include <random>

int main() {
    using namespace std::chrono;

    // 1. 靠谱随机数：掷 5 次 1~6 骰子
    std::random_device rd;
    std::mt19937 gen{rd()}; // 如果想让结果可复现（方便调试），把 rd() 换成固定种子如 42
    std::uniform_int_distribution<int> dist{1, 6};

    // 2. 用 steady_clock 精确计时
    auto start = steady_clock::now();
    long long sum{0};
    for (int i = 0; i < 1'000'000; ++i) sum += dist(gen);
    auto elapsed = duration_cast<milliseconds>(steady_clock::now() - start);

    std::cout << "Sum=" << sum << ", took " << elapsed.count() << " ms\n";

    // 3. 取当前 Unix 秒级时间戳（UTC）
    auto now_sec = duration_cast<seconds>(system_clock::now().time_since_epoch()).count();
    std::cout << "UTC timestamp: " << now_sec << '\n';
    return 0;
}
```

**新手常见坑**：
- **用 `system_clock` 算“超时 3 秒没”**：万一系统半夜自动对时往前/往后拨了 5 秒，超时逻辑直接失灵！
- **在循环里反复创建 `std::mt19937` 并用同一个种子**：每次都吐出同一个“随机”数。引擎应该在循环外面只创建一次！

**1 分钟小练习**：
把第 12 课猜数字游戏里的固定答案 `secret{42}`，换成用 `<random>` 每次启动随机生成 `1–100` 的数字！

---

### 第 39 课：官方工具箱（STL）常用“容器”全景

**一句话看懂**：容器就是不同形状的收纳箱——没有哪一个天下第一，选对了容器，代码又短又快好几倍。

**常用容器速查表**：

| 容器 | 像什么生活物品 | 强项 | 弱项 | 日常出场率 |
| :--- | :--- | :--- | :--- | :--- |
| `std::vector` | 连续排开的可伸缩书架 | 按下标秒查、遍历飞快（对 CPU 缓存极友好） | 往中间/开头插删慢 | **90% 首选！** |
| `std::deque` | 两头都能加减的车厢 | 头尾插删都快、支持下标 | 不完全连续 | 常用 |
| `std::list` | 双向串起来的珠链 | 已有位置时插删快 | 不能随机下标、缓存极差 | 极少用 |
| `std::map` / `std::set` | 按字母排好序的词典 | 自动有序、查改稳稳 $O(\log n)$ | 比哈希慢点、内存占得多 | 常用（需要顺序时） |
| `std::unordered_map` / `unordered_set` | 带编号直达柜门的寄存柜 | 平均秒查秒改 $O(1)$ | 无序、极端哈希冲突可能变慢 | **超高频！** |

**核心讲解**：
```cpp
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>

int main() {
    std::vector<std::string> words{"apple", "banana", "apple", "pear", "apple"};
    std::unordered_map<std::string, int> freq;

    for (const auto& w : words) {
        freq[w] += 1; // 找不到时会自动先建一个 0，然后 +1
    }

    for (const auto& [word, count] : freq) { // C++17 结构化绑定！
        std::cout << word << ": " << count << '\n';
    }
    return 0;
}
```

**新手常见坑**：
- **用 `freq[key]` 只想“查一下在不在”**：`[]` 发现 key 不存在会**偷偷插进去一个默认值**！只查是否存在请用 `freq.contains(key)`（C++20）或 `freq.find(key) != freq.end()`。
- **边遍历 `vector` 边往里 `push_back`**：扩容搬家后旧的迭代器/引用全部失效，直接崩！已知大概数量可以先 `v.reserve(1000)`。

**1 分钟小练习**：
如果你要存 10 万个学生 ID 并根据 ID 瞬间查成绩，也不要求按 ID 排序，你会选表里的哪一个容器？（答：`std::unordered_map`。）

---

### 第 40 课：迭代器、标准算法与现代排版（`format` / `print` 速览）

**一句话看懂**：别老是自己手写 15 行容易出错的嵌套循环——**官方 `<algorithm>` 库**早就把排序、查找、计数、去重打包成经过千锤百炼的现成招式。

**名词小辞典**：
- **迭代器（Iterator）**：指向容器里某个位置的通用“手指”。`v.begin()` 指第一个元素，`v.end()` 指**最后一个元素的后面一格**（半开区间 `[begin, end)`）。
- **`std::format`（C++20）/ `std::print`（C++23）**：像 Python 一样清爽安全的字符串排版方式，彻底告别啰嗦的 `cout << std::setw(...)` 和危险的 `printf`。

**核心讲解**：
```cpp
#include <algorithm>
#include <iostream>
#include <numeric>
#include <vector>

int main() {
    std::vector<int> nums{5, 2, 9, 2, 7, 1};

    std::sort(nums.begin(), nums.end()); // 升序排序: 1 2 2 5 7 9

    // 去重经典组合：unique 把相邻重复挪到末尾并交出新边界，再 erase 真正删掉
    auto new_end = std::unique(nums.begin(), nums.end());
    nums.erase(new_end, nums.end());     // 现在: 1 2 5 7 9

    // 查找
    auto it = std::find(nums.begin(), nums.end(), 5);
    if (it != nums.end()) {
        std::cout << "Found 5 at index " << (it - nums.begin()) << '\n';
    }

    int total = std::accumulate(nums.begin(), nums.end(), 0);
    std::cout << "Sum = " << total << '\n';
    return 0;
}
```
> **C++20 / C++23 排版小预告**：编译器够新时（最低 GCC 13+ / Clang 17+ / MSVC 19.30+；截至 2026 年底最新已到 **GCC 16**、**LLVM/Clang 23**、**Visual Studio 2026**），可以 `#include <format>` 写 `std::format("Hello, {}, score={:.2f}", name, 95.678)`，或 C++23 `#include <print>` 直接 `std::println("Sum = {}", total);`，超级顺手！

**4 个超实用的日常小工具（面试和刷题偶遇不发懵）**：
```cpp
#include <bitset>
#include <charconv>
#include <compare>
#include <iostream>
#include <regex>
#include <string_view>

struct Version {
    int major{}, minor{};
    auto operator<=>(const Version&) const = default; // C++20 三路比较：一行自动生成 < <= > >= == !=
};

int main() {
    // 1. std::bitset：把整数轻松当成一排可视化的二进制开关打印和统计
    std::bitset<8> flags{0b00001010};
    std::cout << "flags=" << flags << ", ones=" << flags.count() << '\n';

    // 2. std::from_chars：超快、零堆分配、不受系统小数点区域设置影响的解析神器（C++17）
    std::string_view sv{"12345"};
    int val = 0;
    auto [ptr, ec] = std::from_chars(sv.data(), sv.data() + sv.size(), val);
    if (ec == std::errc{}) std::cout << "parsed=" << val << '\n';

    // 3. 三路比较验证
    std::cout << "1.2 < 1.10 ? " << (Version{1, 2} < Version{1, 10}) << '\n';

    // 4. <regex> 正则表达式基础（小心：编译慢，且复杂回溯正则遭遇恶意输入会卡死 ReDoS！）
    static const std::regex email_like(R"(\w+@\w+\.\w+)");
    std::cout << "match? " << std::regex_match("hi@test.com", email_like) << '\n';
    return 0;
}
```

**新手常见坑**：
- **以为 `std::unique` 不先排序也能去掉所有重复**：`unique` 只去除**相邻**重复！而且它并不会缩短 `vector` 长度，必须配 `erase`。

**1 分钟小练习**：
怎么用 `std::sort` 让 `nums` 从大到小排？（提示：传 `std::greater<int>{}` 作为第 3 个参数，或者传 `nums.rbegin(), nums.rend()`。）

---

### 第 41 课：Lambda 匿名小函数与可调用对象

**一句话看懂**：有时你只想给 `sort` 临时传一条“按分数排序”的小规则，专门去外面起名字写个函数太麻烦——**Lambda** 就是允许你**就地随手捏一个一次性小函数**。

**名词小辞典**：
- **Lambda 语法**：`[捕获列表](参数){ 函数体 }`。
- **捕获列表 `[...]`**：告诉小函数怎么借用外面的变量：`[=]` 按值复印，`[&]` 按引用借用，`[x, &y]` 显式点名（**工程里最推荐显式点名！**）。
- **`std::function<签名>`**：能统一装下普通函数、Lambda、函数对象的通用“函数口袋”（略有一点点额外开销）。

**核心讲解**：
```cpp
#include <algorithm>
#include <functional>
#include <iostream>
#include <string>
#include <vector>

struct Student {
    std::string name;
    int score;
};

int main() {
    std::vector<Student> list{{"Alice", 85}, {"Bob", 95}, {"Carol", 72}};

    // 就地写排序规则：按分数从高到低排
    std::sort(list.begin(), list.end(),
              [](const Student& a, const Student& b) { return a.score > b.score; });

    int threshold{80};
    // [threshold] 按值捕获外部变量 threshold
    auto passed = std::count_if(list.begin(), list.end(),
                                [threshold](const Student& s) { return s.score >= threshold; });

    std::cout << "Top: " << list[0].name << ", Passed: " << passed << '\n';

    std::function<int(int)> double_it = [](int x) { return x * 2; };
    std::cout << "double(6) = " << double_it(6) << '\n';
    return 0;
}
```

**新手常见坑**：
- **引用捕获悬空**：把一个写了 `[&]` 的 Lambda 存起来、等函数返回后再去调用它——它借用的局部变量早销毁了，直接爆炸！跨作用域保存的 Lambda 优先按值捕获 `[=]` 或点名复制。

**1 分钟小练习**：
把上面 `list` 的排序规则改成“先按分数从高到低；如果分数一样，按名字字母序排”。

---

### 第 42 课：基础模板入门——“万能模具”（阶段项目：迷你日志器）

**一句话看懂**：`std::vector<int>` 和 `std::vector<std::string>` 为什么不用官方写两遍？靠的就是**模板（Template）**——写一个“留出类型空位 `T` 的模具”，你塞进什么类型，编译器就自动帮你浇铸一份专用函数或类！

**名词小辞典**：
- **函数模板 / 类模板**：用 `template <typename T>` 开头定义。
- **实例化（Instantiation）**：编译器看到你调用 `clamp_val<int>` 时，自动帮你生成 `int` 版本的机器码（所以**模板定义一般都要写在 `.h` 头文件里**！）。

**核心讲解**：
```cpp
#include <iostream>
#include <string>

template <typename T>
T pick_larger(const T& a, const T& b) {
    return (a > b) ? a : b;
}

template <typename T>
struct Box {
    T value;
    void print() const { std::cout << "Box: " << value << '\n'; }
};

int main() {
    std::cout << pick_larger(3, 7) << '\n';                        // T 自动推成 int
    std::cout << pick_larger(2.5, 1.9) << '\n';                    // T 自动推成 double
    std::cout << pick_larger(std::string{"ant"}, std::string{"bee"}) << '\n';

    Box<int> b1{42};
    Box<std::string> b2{"hello"};
    b1.print();
    b2.print();
    return 0;
}
```
> **阶段 5 综合小项目建议**：用多文件 + CMake + `std::filesystem` + `std::chrono` + `std::ofstream` 写一个**迷你日志库 `SimpleLogger`**：支持 `INFO/WARN/ERROR` 等级、每行自动带 UTC 时间戳、同时打印到屏幕和 `app.log` 文件。写完记得 `git commit` 推到 GitHub！

**新手常见坑**：
- **把模板实现放进了 `.cpp` 文件**：链接时一定报 `undefined reference`！记住模板代码要放在 `.h`/`.hpp` 里让所有调用者都能看到完整模具。

**1 分钟小练习**：
写一个模板函数 `template <typename T> void print_vec(const std::vector<T>& v)`，让它既能打印 `vector<int>` 又能打印 `vector<std::string>`。

## 阶段 6：数据结构与算法——面试“手撕代码”必修（第 43–53 课）

> **阶段目标**：学会评估代码快慢、掌握招聘笔试面试必考的 9 大数据结构与算法套路，并专门攻克国内公司机试最坑的 **ACM 输入输出模式**。建议配合 LeetCode 同步练手！

---

### 第 43 课：怎么衡量代码快不快？（复杂度与二分查找）

**一句话看懂**：别拿不同电脑比跑了几秒！**大 $O$ 复杂度**看的是“当数据量从 100 涨到 100 万时，干活步数会暴涨多少倍”。

**名词小辞典**：
- **时间复杂度（Time Complexity）**：最常见 5 档（从快到慢）：
  - $O(1)$：瞬间直达（数组按下标取）
  - $O(\log n)$：每次砍一半！100 万条数据只要约 20 步（二分查找）
  - $O(n)$：从头到尾看一遍
  - $O(n \log n)$：高效排序（`std::sort`）
  - $O(n^2)$：两层嵌套循环（10 万条数据就是 100 亿次，基本超时！）
- **空间复杂度**：额外多占了多少内存。
- **二分查找（Binary Search）**：**前提是数据已排好序**，像猜数字一样每次猜正中间，一步排除一半！

**核心讲解**：
```cpp
#include <iostream>
#include <vector>

// 在升序数组中找 target，找到返回下标，找不到返回 -1
int binary_search(const std::vector<int>& nums, int target) {
    int left = 0;
    int right = static_cast<int>(nums.size()) - 1;
    while (left <= right) {
        int mid = left + (right - left) / 2; // 这样算防 left + right 溢出！
        if (nums[mid] == target) return mid;
        if (nums[mid] < target) left = mid + 1;
        else right = mid - 1;
    }
    return -1;
}

int main() {
    std::vector<int> a{2, 5, 8, 12, 16, 23, 38};
    std::cout << "Index of 16: " << binary_search(a, 16) << '\n'; // 4
    return 0;
}
```
经验判断：**一般竞赛/机试 1 秒大约能跑 $10^7 \sim 10^8$ 次简单操作**——看题目给的 `n` 就能倒推该写什么复杂度：`n <= 10^5` 必须 $O(n \log n)$ 或 $O(n)$！

**新手常见坑**：
- 写 `(left + right) / 2` 当数组极大时可能整数溢出；统一写 `left + (right - left) / 2`。
- 边界死循环：`left <= right` 必须配 `mid + 1` 和 `mid - 1`。

**1 分钟小练习**：
在 10 亿（$10^9$）个有序数字里二分查找一个数，最多只要猜几次？（答：约 30 次，因为 $2^{30} \approx 10^9$！）

---

### 第 44 课：链表、栈和队列

**一句话看懂**：**链表**像串糖葫芦（一颗拉着下一颗）；**栈**像叠盘子（后放上的先拿走，LIFO）；**队列**像奶茶店排队（先来的先拿到，FIFO）。

**名词小辞典**：
- **单链表节点**：存一份数据 + 一个指向下一颗节点的指针 `next`。
- **栈（`std::stack`）**：常用来做括号匹配、撤销操作（Ctrl+Z）、函数调用记录。
- **队列（`std::queue`）**：常用来做任务排队、消息缓冲、BFS 层序搜索。

**核心讲解（经典面试题：用栈判断括号是否合法）**：
```cpp
#include <iostream>
#include <stack>
#include <string>

bool is_valid_parens(const std::string& s) {
    std::stack<char> st;
    for (char c : s) {
        if (c == '(' || c == '[' || c == '{') {
            st.push(c);
        } else {
            if (st.empty()) return false;
            char top = st.top();
            st.pop();
            if ((c == ')' && top != '(') ||
                (c == ']' && top != '[') ||
                (c == '}' && top != '{')) {
                return false;
            }
        }
    }
    return st.empty(); // 最后必须刚好全部配对清空
}

int main() {
    std::cout << is_valid_parens("({[]})") << '\n'; // 1
    std::cout << is_valid_parens("([)]") << '\n';   // 0
    return 0;
}
```
> 链表面试最爱考“**反转链表**”“**快慢指针判环**”“**合并两个有序链表**”，建议用画箭头的方式把指针改向一步步演练 3 遍！

**新手常见坑**：
- 调 `st.top()` / `st.pop()` 或 `q.front()` 前忘了判 `!st.empty()`——空栈取顶直接未定义行为崩！

**1 分钟小练习**：
画图演示：把链表 `1 -> 2 -> 3 -> nullptr` 反转成 `3 -> 2 -> 1 -> nullptr`，需要用到哪 3 个指针？（答：`prev`、`curr`、`next`。）

---

### 第 45 课：哈希表与两大刷题绝招（双指针、滑动窗口）

**一句话看懂**：**哈希表**用“空间换时间”实现瞬间查重；**双指针**和**滑动窗口**像两根尺子夹在数组上往前滑，把两层傻循环 $O(n^2)$ 压成一层 $O(n)$！

**核心讲解（经典面试第一题：两数之和 + 滑动窗口思想）**：
```cpp
#include <iostream>
#include <unordered_map>
#include <vector>

// 两数之和：用哈希表一边走一边记“我见过哪些数和它的下标” -> O(n)
std::vector<int> two_sum(const std::vector<int>& nums, int target) {
    std::unordered_map<int, int> seen;
    for (int i = 0; i < static_cast<int>(nums.size()); ++i) {
        int need = target - nums[i];
        if (auto it = seen.find(need); it != seen.end()) {
            return {it->second, i};
        }
        seen[nums[i]] = i;
    }
    return {};
}

// 滑动窗口：求“无重复字符的最长子串”长度 -> O(n)
int longest_unique(const std::string& s) {
    std::unordered_map<char, int> last_pos;
    int left = 0, best = 0;
    for (int right = 0; right < static_cast<int>(s.size()); ++right) {
        if (auto it = last_pos.find(s[right]); it != last_pos.end() && it->second >= left) {
            left = it->second + 1; // 撞重复了，左边界跳到重复字符右边
        }
        last_pos[s[right]] = right;
        best = std::max(best, right - left + 1);
    }
    return best;
}

int main() {
    auto ans = two_sum({2, 7, 11, 15}, 9);
    std::cout << "two_sum: " << ans[0] << ", " << ans[1] << '\n'; // 0, 1
    std::cout << "longest_unique: " << longest_unique("abcabcbb") << '\n'; // 3
    return 0;
}
```

**新手常见坑**：
- 在滑动窗口里忘了加 `it->second >= left`：左边界倒退回去了，直接算错！

**1 分钟小练习**：
手动模拟 `longest_unique("pwwkew")` 每一步的 `left`、`right`、`best` 变化，验证最终答案是不是 `3`（`"wke"`）。

---

### 第 46 课：常用排序算法全搞懂

**一句话看懂**：排序是算法界的内功；平时写工程直接用 `std::sort`，但面试要你讲清“快速排序为什么快、归并排序为什么稳定”。

**5 大经典排序对照表**：

| 排序 | 核心思路 | 平均时间 | 最坏时间 | 稳定性（相同数顺序不变吗） |
| :--- | :--- | :--- | :--- | :--- |
| 冒泡 / 插入 | 挨个比较交换 / 像抓扑克插牌 | $O(n^2)$ | $O(n^2)$ | 稳定（数据几乎有序时插入极快） |
| **归并排序** | 一分为二分别排好再拉链合并 | $O(n \log n)$ | $O(n \log n)$ | **稳定**（需额外 $O(n)$ 空间） |
| **快速排序** | 选基准数把小的甩左边、大的甩右边 | $O(n \log n)$ | $O(n^2)$ | 不稳定（原地快） |
| **堆排序** | 建最大堆，反复把堆顶拎出来放末尾 | $O(n \log n)$ | $O(n \log n)$ | 不稳定（额外 $O(1)$ 空间） |

> **小知识**：C++ 标准库的 `std::sort` 底层通常是 **Introsort（内省排序）**——平时用快排，递归太深怕退化就自动切堆排，小区间切插入排序，集齐三家优点！需要保持相等元素原顺序时用 `std::stable_sort`。

**新手常见坑**：
- 写 `std::sort` 自定义比较器时写 `return a <= b;`（**严重 UB！**）——比较器必须是“严格弱序”，相等时**必须返回 `false`**，所以要写 `<` 而不是 `<=`！

**1 分钟小练习**：
思考一下：如果一个电商订单列表先按“下单时间”排好了，现在再按“金额”排序且要求同金额订单仍保持时间先后，应该用 `std::sort` 还是 `std::stable_sort`？

---

### 第 47 课：递归与回溯

**一句话看懂**：**递归**是把大问题拆成“小一号的同款问题”；**回溯**像走迷宫——选一条路试着走进去，发现走不通或算完后，**退回原位把脚印擦掉**，再试下一条！

**核心讲解（万能回溯模板：生成所有子集）**：
```cpp
#include <iostream>
#include <vector>

void backtrack(const std::vector<int>& nums, int start,
               std::vector<int>& path, std::vector<std::vector<int>>& ans) {
    ans.push_back(path); // 每一步都是一个合法子集
    for (int i = start; i < static_cast<int>(nums.size()); ++i) {
        path.push_back(nums[i]);         // 1. 做选择
        backtrack(nums, i + 1, path, ans);// 2. 递归探索下一层
        path.pop_back();                 // 3. 撤销选择（擦掉脚印，回到原状！）
    }
}

int main() {
    std::vector<int> nums{1, 2, 3};
    std::vector<int> path;
    std::vector<std::vector<int>> ans;
    backtrack(nums, 0, path, ans);
    std::cout << "Total subsets: " << ans.size() << '\n'; // 2^3 = 8
    return 0;
}
```
记住任何递归必有 **出口条件（Base Case）**，不然就栈溢出！

**新手常见坑**：
- 做了 `push_back` 却忘了对称写 `pop_back`——后面的分支全被上一轮残留污染了。

**1 分钟小练习**：
画一棵决策树，看看 `nums = {1, 2}` 会按什么顺序把 `[]`, `[1]`, `[1,2]`, `[2]` 收进 `ans`。

---

### 第 48 课：树（二叉树、搜索树与红黑树直觉）

**一句话看懂**：如果链表是一条线，**树**就是倒挂着长的大树（根在最顶上），每个节点最多分出左右两个叉就叫**二叉树**。

**名词小辞典**：
- **前序 / 中序 / 后序遍历**：按“根-左-右” / “左-根-右” / “左-右-根”的顺序逛遍整棵树。
- **二叉搜索树（BST）**：左边都比我小，右边都比我大（**中序遍历恰好是从小到大排好序！**）。
- **平衡树 / 红黑树**：普通 BST 如果按 `1, 2, 3, 4, 5` 顺序插入会退化成一条斜线（慢成链表）；**红黑树**通过变色和旋转保证树高永远大约 $O(\log n)$——这就是 `std::map` 和 `std::set` 的幕后英雄！

**核心讲解**：
```cpp
struct TreeNode {
    int val;
    TreeNode* left{nullptr};
    TreeNode* right{nullptr};
};

// 算二叉树最大深度：递归三行搞定！
int max_depth(const TreeNode* root) {
    if (!root) return 0;
    return 1 + std::max(max_depth(root->left), max_depth(root->right));
}
```

**新手常见坑**：
- 面试不需要手写 300 行红黑树插入，但**一定要能讲出它的核心特性**（自平衡 BST、增删查稳 $O(\log n)$、旋转维护大致平衡、不是绝对严格平衡所以旋转次数比 AVL 少）。

**1 分钟小练习**：
把 `max_depth` 改成算“二叉树一共有多少个节点” `count_nodes(root)`。（提示：把 `std::max` 改成 `+`！）

---

### 第 49 课：堆（优先队列）与前缀树（Trie）

**一句话看懂**：**堆**是随时都能瞬间掏出“当前最大/最小那个”的神奇口袋；**前缀树**像英文字典的逐字母索引，输入 `app` 一秒弹出 `apple`、`apply`、`appstore`。

**核心讲解**：
```cpp
#include <iostream>
#include <queue>
#include <vector>

// 经典高频题：找数组里第 k 大的数（维护一个容量为 k 的“小顶堆”！）
int kth_largest(const std::vector<int>& nums, int k) {
    std::priority_queue<int, std::vector<int>, std::greater<int>> min_heap;
    for (int x : nums) {
        min_heap.push(x);
        if (static_cast<int>(min_heap.size()) > k) {
            min_heap.pop(); // 把最小的踢掉，剩下的永远是最大的 k 个！
        }
    }
    return min_heap.top();
}

int main() {
    std::cout << kth_largest({3, 2, 1, 5, 6, 4}, 2) << '\n'; // 第 2 大 -> 5
    return 0;
}
```
> 注意：`std::priority_queue<int>` 默认是**大顶堆**（顶部最大）；想变小顶堆要加 `std::greater<int>`。

**新手常见坑**：
- 误以为堆里面全部元素都是排好序的——**不是！** 堆只保证“顶部是最值”，按顺序取出要一个个 `pop`。

**1 分钟小练习**：
如果一个 1 亿条的日志流里只想找出耗时最长的 Top 10 请求，应该用大顶堆还是容量为 10 的小顶堆？（答：容量为 10 的**小顶堆**，省内存又快！）

---

### 第 50 课：图与搜索（DFS / BFS）

**一句话看懂**：地图路口、社交好友、课程依赖都是**图**；**DFS（深度优先）**是一条路走到撞墙再回头，**BFS（广度优先）**像往水里丢石头，一圈一圈向外扩散——**在每条边长度相同时，BFS 第一个找到的一定是最短路！**

**名词小辞典**：
- **邻接表**：存图的常用方式，`vector<vector<int>> adj(n)` 表示每个点连着哪些邻居。
- **`visited` 访问数组**：防绕圈死循环！走过的点必须立刻打勾。
- **拓扑排序**：解决“学完 A 才能学 B”的依赖顺序（比如编译器决定先编哪个模块）。

**核心讲解（BFS 求无权图最短步数骨架）**：
```cpp
#include <iostream>
#include <queue>
#include <vector>

int shortest_path(const std::vector<std::vector<int>>& adj, int start, int target) {
    std::vector<int> dist(adj.size(), -1);
    std::queue<int> q;
    dist[start] = 0;
    q.push(start);

    while (!q.empty()) {
        int u = q.front();
        q.pop();
        if (u == target) return dist[u];
        for (int v : adj[u]) {
            if (dist[v] == -1) {     // 没走过就立刻标记并入队！
                dist[v] = dist[u] + 1;
                q.push(v);
            }
        }
    }
    return -1; // 走不到
}
```
> 遇到带权重的非负最短路，把普通队列换成小顶堆就是大名鼎鼎的 **Dijkstra 算法**！

**新手常见坑**：
- BFS 在**出队**时才标记 `visited`——同一节点会被重复塞进队列好几次导致超时/爆内存！一定要在**入队瞬间**就标记！

**1 分钟小练习**：
迷宫求最少步数出口，应该选 DFS 还是 BFS？（答：BFS。）

---

### 第 51 课：贪心算法与动态规划入门

**一句话看懂**：**贪心**是“只顾眼前选最划算的”（并非所有题都灵）；**动态规划（DP）**是“老老实实把小问题的答案填成一张表记下来，后面直接查表”，告别指数级重复傻算！

**核心讲解（从爬楼梯理解 DP 3 要素）**：
每次只能爬 1 阶或 2 阶，爬到第 `n` 阶有几种走法？
1. **状态定义**：`dp[i]` = 爬到第 `i` 阶的走法数。
2. **状态转移方程**：最后一步要么从 `i-1` 跨 1 阶，要么从 `i-2` 跨 2 阶，所以 `dp[i] = dp[i-1] + dp[i-2]`！
3. **初始值**：`dp[1] = 1, dp[2] = 2`。

```cpp
#include <iostream>
#include <vector>

int climb_stairs(int n) {
    if (n <= 2) return n;
    std::vector<int> dp(n + 1, 0);
    dp[1] = 1;
    dp[2] = 2;
    for (int i = 3; i <= n; ++i) {
        dp[i] = dp[i - 1] + dp[i - 2];
    }
    return dp[n];
}
```
> 如果用暴力递归直接算 `f(n) = f(n-1) + f(n-2)`，`n=45` 就能慢到卡死；用 DP 只要 `45` 步！

**新手常见坑**：
- 一上来硬套“贪心”却没验证反例（例如硬币面额 `{1, 3, 4}` 凑 `6` 块，贪心拿 `4+1+1` 要 3 枚，其实 `3+3` 只要 2 枚！这时候就得靠 DP）。

**1 分钟小练习**：
注意到 `dp[i]` 只用到了前两个值，你能把上面 `climb_stairs` 的 `vector<int>` 省掉，只用 `prev1, prev2` 两个变量把空间压到 $O(1)$ 吗？

---

### 第 52 课：动态规划进阶与高效刷题法

**一句话看懂**：面试里的 DP 题看着千变万化，其实 80% 就那 4 种模版：**线性 DP、背包、子序列、网格路径**。

**经典 0-1 背包 10 行核心（每件物品最多拿 1 次）**：
```cpp
// weights/values 为物品重量与价值，cap 为背包容量
int knapsack_01(const std::vector<int>& w, const std::vector<int>& v, int cap) {
    std::vector<int> dp(cap + 1, 0);
    for (std::size_t i = 0; i < w.size(); ++i) {
        // 关键：必须倒序遍历容量！防止同一件物品被重复拿多次
        for (int c = cap; c >= w[i]; --c) {
            dp[c] = std::max(dp[c], dp[c - w[i]] + v[i]);
        }
    }
    return dp[cap];
}
```
**零基础高效刷 150–250 道高频题路线**：
1. 先按题型分类刷（如“LeetCode 热题 100”）：数组/双指针 → 哈希 → 链表 → 栈队列 → 二叉树 → 回溯 → 二分 → 图/BFS → 动态规划。
2. **15 分钟法则**：想 15 分钟没思路就看题解，看懂后**关掉题解自己从空白敲出来**。
3. **间隔复习**：做不出来的题标星号，3 天后、2 周后再重敲一遍——比一口气刷 600 道忘光管用得多！

**新手常见坑**：
- 一边看题解一边抄过去就点“提交通过”——那叫打字练习，不叫刷题。

**1 分钟小练习**：
想一想上面 `knapsack_01` 如果把内层循环改成正序 `for (int c = w[i]; c <= cap; ++c)` 会发生什么？（答：变成每件物品可以无限拿的“完全背包”！）

---

### 第 53 课：国内机试专属坑——ACM 输入输出模式（补丁⑥）

**一句话看懂**：LeetCode 像做填空题（给你写好函数框）；但**国内很多公司的笔试（牛客、赛码网等）要求你自己写 `main`、自己从键盘读入各种奇奇怪怪的多行数据**！

**高频 4 种 ACM 输入模板（考前一定要背熟练顺！）**：
```cpp
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

int main() {
    // 机试提速神句：解绑 C 和 C++ 的 IO 同步，百万级输入快 5~10 倍！
    // 注意：开了这句后，就不要再混用 printf/scanf 了！
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    // 模板 1：第一行给个 n，后面跟 n 个数
    // int n; std::cin >> n;
    // std::vector<int> a(n);
    // for (int i = 0; i < n; ++i) std::cin >> a[i];

    // 模板 2：没告诉有几组，一直读到输入结束 (EOF)
    // int x, y;
    // while (std::cin >> x >> y) {
    //     std::cout << x + y << '\n'; // 机试用 '\n'，别用缓慢的 std::endl！
    // }

    // 模板 3：一整行逗号或空格分隔的数字（例如 "1,2,3,4"）
    std::string line{"10,20,30"};
    std::stringstream ss(line);
    std::string token;
    while (std::getline(ss, token, ',')) {
        std::cout << std::stoi(token) << ' ';
    }
    std::cout << '\n';
    return 0;
}
```

**新手常见坑**：
- 在百万行输出里用 `std::endl` 疯狂刷新缓冲区导致直接**超时（TLE）**——永远用 `'\n'`！
- 忘了 `long long` 导致答案算着算着溢出成负数（数据范围达到 $10^9$ 相加相乘必开 `long long`）。

**1 分钟小练习**：
上牛客网做一道“A+B 输入输出练习”，亲手体验一次完整 ACM 模式提交并拿到 `AC`（通过）。

## 阶段 7：计算机底层“四大件”与实战排障工具（第 54–66 课）

> **阶段目标**：补齐计算机科班最核心的底层内功（组成原理、操作系统、计算机网络、数据库），并学会用 `Wireshark` / `tcpdump` / `curl` / `strace` 排查真实世界里的故障！

---

### 第 54 课：组成原理①——数字在电脑里怎么存（补码、浮点与大小端）

**一句话看懂**：电脑里连减法都不爱单独做，而是用**补码**把减法变成加法；不同厂家摆字节的顺序还分“大头朝前”和“小头朝前”。

**名词小辞典**：
- **补码（Two's Complement）**：负数存储规则（正数按位取反再加 1）。好处：`0` 只有一种表示，且 `5 + (-3)` 直接用加法器算！
- **浮点数（IEEE 754）**：用“符号 + 指数 + 尾数”科学计数法存小数。因为 `0.1` 在二进制里是无限循环小数，所以 `0.1 + 0.2 != 0.3`！**金融记账金额千万别用 `double`，用“整数分”或专用十进制库！**
- **大端序 vs 小端序（Endianness）**：数字 `0x12345678` 拆成 4 字节放进内存时：
  - **小端序**（Intel/AMD x86、绝大多数 ARM 手机）：低字节 `78` 放低地址（反着摆）。
  - **大端序（网络字节序）**：高字节 `12` 放低地址（符合人眼顺序）。

**核心讲解（用 C++ 快速探测当前机器是不是小端序）**：
```cpp
#include <bit>
#include <iostream>

int main() {
    if constexpr (std::endian::native == std::endian::little) {
        std::cout << "Little-endian (x86/ARM usual)\n";
    } else {
        std::cout << "Big-endian\n";
    }
    double a = 0.1, b = 0.2;
    std::cout << "0.1 + 0.2 == 0.3 ? " << (a + b == 0.3) << '\n'; // 0 (false!)
    return 0;
}
```

**新手常见坑**：
- **拿 `unsigned` 和负数比较**：`int a = -1; unsigned int b = 1; a < b` 竟然是 **`false`!** 因为 `-1` 被隐式转成超大的无符号数 `4294967295` 了。

**1 分钟小练习**：
为什么网上转账和发网络包时，双方必须先统一转成“网络字节序（大端序）”？（答：否则一台小端电脑发的 `1` 到大端电脑上会变成 `16777216`！）

---

### 第 55 课：组成原理②——CPU 和多级缓存

**一句话看懂**：CPU 算一次加法只要约 **0.3 纳秒**，去内存拿一次数据却要 **约 60–100 纳秒**（慢了两百倍！）——所以 CPU 在自己贴身装了三级“小抽屉”（**L1 / L2 / L3 缓存**），提前把附近数据整排拉过来！

**名词小辞典**：
- **局部性原理**：刚用过的数据（时间局部性）和它旁边紧挨着的数据（空间局部性），很快大概率还会再用！
- **流水线（Pipeline）与分支预测**：CPU 像工厂流水线一样同时预处理多条指令；遇到 `if` 会提前“猜”走哪条分支——**猜错就得清空流水线重来（非常慢！）**。

**速度数量级直觉（记这几个数字面试超加分！）**：
- CPU 寄存器 / L1 缓存：约 1 纳秒
- L2 / L3 缓存：约 4–15 纳秒
- 内存（RAM）：约 60–100 纳秒
- 固态硬盘（NVMe SSD）：约几十微秒（慢约 1000 倍）
- 跨城市网络往返：几十毫秒（慢约 100 万倍）

**新手常见坑**：
- 遍历二维数组时“一列一列跳着读”而不是“一行一行挨着读”——每次都错过缓存，慢好几倍！

**1 分钟小练习**：
为什么同样装 100 万个整数，遍历 `std::vector<int>` 往往比遍历 `std::list<int>` 快 5–10 倍？

---

### 第 56 课：操作系统①——进程、线程与系统调用

**一句话看懂**：**操作系统**（Windows / Linux）是整台电脑的大物业管家，管着所有程序谁能用 CPU、谁能用内存。程序跑起来是一个**进程**（一间独立房子），进程里的**线程**是屋里同时干活的好几个室友。

**名词小辞典**：
- **进程（Process）**：资源分配的基本单位，每个进程有自己独立的地址空间（A 程序崩了一般不会拖死 B 程序）。
- **线程（Thread）**：CPU 调度的基本单位，同一进程里的线程**共享内存**（沟通快，但得加锁防抢东西！）。
- **用户态 vs 内核态**：普通程序跑在受限制的“用户态”，不能直接乱碰硬盘和网卡；需要读文件、发网络包时，必须敲门发**系统调用（System Call）**请操作系统切到高权限“内核态”代劳。
- **上下文切换**：CPU 在不同线程/进程间快速来回切换保存进度——切得太勤会白白耗掉 CPU 时间！

**新手常见坑**：
- 以为“开的线程越多越快”：如果只有 4 核 CPU，做纯计算开 1000 个线程反而疯狂切换慢得像蜗牛！（计算密集型一般开 `≈ CPU 核数` 个线程。）

**1 分钟小练习**：
打开浏览器同时开了音乐网页和文档网页，如果音乐标签页崩了整个浏览器不一定崩，这利用了什么机制？（答：多进程隔离！）

---

### 第 57 课：操作系统②——虚拟内存与分页

**一句话看懂**：每个进程打开门看到的都是“我自己独享一整块干净连续的超大地址空间”——这是操作系统用**页表**演的魔术，偷偷把逻辑门牌号映射到真实的物理内存条上！

**名词小辞典**：
- **页（Page）**：内存管理的最小块，Linux 常见每页 `4 KB`。
- **缺页异常（Page Fault）**：程序摸到了一个“账本上登记了、但还没真正搬进物理内存条”的地址，系统暂停一下把这一页补好再继续跑。
- **TLB**：专门缓存“虚拟页 → 物理页”翻译结果的超快小字典。
- **OOM（Out Of Memory）**：系统物理内存真吃光了，Linux 的 OOM Killer 会挑一个最肥的进程直接强制杀掉（`Killed`）！

**新手常见坑**：
- 看到 Linux `top` 里某个程序“虚拟内存 VIRT”占了几十 G 就吓坏了——**真正看吃没吃光物理内存，要看 `RSS`（常驻物理内存）！**

**1 分钟小练习**：
如果两个进程同时加载了同一个只读动态库 `libc.so`，物理内存需要放两份吗？（答：不需要，两张页表映射到同一份物理页即可，省大量内存！）

---

### 第 58 课：操作系统③——文件描述符、IPC 与系统体检

**一句话看懂**：Linux 的设计哲学是**“一切皆文件”**——硬盘文件、键盘、屏幕、网络连接，在系统眼里全都是一张带编号的“号码牌”（**文件描述符 fd**）。

**名词小辞典**：
- **文件描述符（fd）**：非负整数（`0` 标准输入，`1` 标准输出，`2` 标准错误输出，新打开的文件/Socket 从 `3` 开始发号）。**忘了关 fd 也会泄漏！**（单进程默认常上限 1024，高并发服务器必须调大 `ulimit -n`。）
- **IPC（进程间通信）**：不同进程想聊天不能直接看对方内存，得靠：管道（Pipe）、Unix Domain Socket、消息队列、**共享内存（最快，需配合信号量/锁）**。
- **`strace`**：偷窥一个 Linux 程序到底调用了哪些操作系统接口（打开了什么文件、卡在哪个 `read`）。

**常用系统体检命令**：
```bash
top                        # 实时看 CPU / 内存占用排名（或装更直观的 htop）
free -h                    # 看总内存和剩余可用内存
df -h                      # 看硬盘快满没
lsof -p <PID>              # 看某个进程打开了哪些文件和端口
strace -f ./my_app         # 跟踪程序发出的所有系统调用！
```

**新手常见坑**：
- 程序一运行报 `Too many open files`——99% 是循环里不断打开文件或 Socket 没关闭，把 fd 号码牌发完了！

**1 分钟小练习**：
在 Linux/WSL2 里跑一次 `strace -e trace=openat ls`，亲眼看看连一个小小 `ls` 背后都悄悄打开了哪些文件！

---

### 第 59 课：网络①——消息怎么穿越互联网（IP、端口、DNS、UDP）

**一句话看懂**：发网络消息就像寄快递——**IP 地址**是小区楼号，**端口（Port）**是具体房间号（比如 80/443 是网页，3306 是 MySQL），**DNS** 是帮把网址查成 IP 的电话本。

**名词小辞典**：
- **IP 地址**：定位哪台设备（IPv4 如 `142.250.190.46`，IPv6 地址更长）。`127.0.0.1`（`localhost`）永远指“本机自己”。
- **端口（0–65535）**：区分同一台电脑上的不同程序。
- **DNS**：把 `example.com` 翻译成对应 IP 的分布式查表系统。
- **UDP**：像“发平信/喊一嗓子”——不先打招呼、不保证送到、不保证顺序，但**延迟极低、开销小**（适合语音通话、直播、实时游戏位置同步、DNS）。

**新手常见坑**：
- **本地启动了服务却连不上**：先检查它监听的是 `127.0.0.1`（只能本机连）还是 `0.0.0.0`（允许外网连），以及防火墙放行端口没。

**1 分钟小练习**：
在终端敲 `ping localhost` 或 `nslookup example.com`（按 `Ctrl+C` 停止），亲眼看一次 DNS 查出的 IP。

---

### 第 60 课：网络②——TCP 为什么这么“靠谱”

**一句话看懂**：如果 UDP 是喊一嗓子，**TCP** 就是打正式电话——接通前双方先确认“听得见吗”，通话中每句话编好号、没收到就重说、对方忙不过来就放慢语速，挂断前还要礼貌互相道别。

**面试必背 5 个核心概念**：
1. **三次握手（建立连接）**：`客户端: 在吗(SYN)` → `服务端: 在的，你听见没(SYN+ACK)` → `客户端: 听见啦(ACK)`。（为什么不能两次？防止早已过期的旧请求突然冒出来白占服务端连接！）
2. **四次挥手（断开连接）**：因为 TCP 是双向通话，每一方都要单独说“我说完了”（`FIN`）和“收到”（`ACK`）。主动关闭的一方最后要等 `TIME_WAIT`（常见约 1–2 分钟）确保最后的 `ACK` 没丢。
3. **可靠传输**：序号 + 确认号（ACK）+ 超时重传 + 校验和。
4. **流量控制 vs 拥塞控制**：前者防**接收方**内存装不下（滑动窗口）；后者防**中间网络路由器**堵车（慢启动、拥塞避免）。
5. **TCP 是“字节流”不是“一条条消息”！**（俗称**粘包 / 拆包**）：你连发 `"hi"` 和 `"ok"`，对方可能一次读到 `"hiok"`，也可能先读到 `"h"` 再读到 `"iok"`！解决办法：在消息头先写清**长度**，或者用特殊分隔符 `\r\n`。

**新手常见坑**：
- 写 Socket 程序直接 `recv()` 一次就以为刚好拿到了对方 `send()` 的一整条 JSON——网络一波动立刻截断崩溃！

**1 分钟小练习**：
用一句话说清：为什么 TCP 适合传文件/网页/转账，而实时语音通话宁愿用 UDP（配合应用层纠错）？

---

### 第 61 课：网络③——HTTP/HTTPS 与 Socket 编程

**一句话看懂**：**Socket（套接字）**就是操作系统留给你的网络插座，插上就能收发字节；而 **HTTP** 是插通后双方约定好的“聊天格式”（如 `GET /index.html HTTP/1.1`）。

**核心概念**：
- **HTTP 常见方法**：`GET`（查）、`POST`（新建/提交）、`PUT`（更新）、`DELETE`（删除）。
- **HTTP 常见状态码**：`200` 成功、`301/302` 跳转、`400` 你请求写错了、`401` 没登录、`403` 没权限、`404` 找不到、`500` 服务器内部炸了、`502/504` 网关/超时。
- **HTTPS** = HTTP + **TLS 加密**（防止咖啡馆 Wi-Fi 偷看或篡改你的密码）。

**Linux 最小 TCP 客户端 Socket 核心步骤（示意骨架）**：
```cpp
#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>
#include <cstring>
#include <iostream>

int main() {
    int fd = socket(AF_INET, SOCK_STREAM, 0); // 1. 申请 TCP 插座
    if (fd < 0) return 1;

    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(8080);              // 端口转成网络大端字节序！
    inet_pton(AF_INET, "127.0.0.1", &addr.sin_addr);

    if (connect(fd, reinterpret_cast<sockaddr*>(&addr), sizeof(addr)) == 0) {
        const char* msg = "Hello server!\n";
        send(fd, msg, std::strlen(msg), 0);   // 2. 发数据
    }
    close(fd);                                // 3. 用完关闭（正式项目请用 RAII 管 fd！）
    return 0;
}
```
> 服务端流程则是：`socket` → `bind`（绑端口）→ `listen`（开张接待）→ `accept`（接来客人）→ `recv/send` → `close`。
>
> **三平台差异提醒**：**macOS 与 Linux** 都用上面同一套 POSIX Socket API；**Windows** 则用 **Winsock2**（引 `<winsock2.h>` / `<ws2tcpip.h>`，链接 `ws2_32.lib`），启动先 `WSAStartup()`、句柄类型为 `SOCKET`、关闭用 `closesocket()`、退出 `WSACleanup()`。跨平台项目推荐用现成库 **`Boost.Asio`** 或 `libuv`，写一次三端通跑！

**新手常见坑**：
- 忘记 `htons(port)`！直接把 `8080` 塞进 `sin_port`，结果实际连到完全错误的端口上！

**1 分钟小练习**：
记牢 HTTP `4xx` 和 `5xx` 的大区别（答：`4xx` 多半是调用方/客户端的问题；`5xx` 是服务端自己出了故障）。

---

### 第 62 课：网络抓包与接口实测工具（补丁③）

**一句话看懂**：客户端程序员说“我发出去了！”，服务端说“我没收到！”——别吵架，拿 **Wireshark / `tcpdump`** 往网线上一抓包，铁证如山！

**职场最常用 3 把排障武器**：
```bash
# 1. curl：命令行秒测 HTTP 接口（比打开浏览器快十倍）
curl -i https://example.com                                  # -i 连响应头一起看
curl -X POST -H "Content-Type: application/json" \
     -d '{"user":"alice"}' http://127.0.0.1:8080/login

# 2. tcpdump：Linux 服务器上无图形界面抓包，存成 .pcap 下回电脑用 Wireshark 打开看！
sudo tcpdump -i lo port 8080 -w capture.pcap

# 3. ss：快速看哪些端口正在监听、连接卡在什么状态
ss -tulnp
```
在 **Wireshark**（免费图形软件）里的过滤神器：
- `tcp.port == 8080` 只看 8080 端口
- `http` 只看 HTTP 请求响应
- 右键任意包 → **Follow → TCP Stream** 直接把双方整段对话还原成纯文本！

**新手常见坑**：
- 抓 HTTPS 包只能看到加密后的乱码（正常现象！那是加密起作用了）；联调自己本地开发的服务可以先用 HTTP，或配测试密钥解密查看。

**1 分钟小练习**：
在终端敲 `curl -I https://example.com`，看看返回的第一行状态码是不是 `200`，再找找 `Content-Type` 是什么。

---

### 第 63 课：数据格式与二进制协议（JSON / YAML / TLV，补丁⑤a）

**一句话看懂**：两个程序聊天得商量好格式——**JSON/YAML** 像方便人阅读的纸质表单，**Protobuf / TLV 二进制协议**像压缩紧凑的暗号箱，网络传输省流量、解析飞快。

**常见格式对比**：
- **JSON**：网页/前后端接口绝对主流，人眼好看，但体积偏大、解析比二进制慢。
- **YAML / TOML**：最常用来写**配置文件**（支持注释！注意 JSON 不支持注释）。
- **Protobuf**：Google 出品，写一份 `.proto` 图纸，自动生成 C++/Python/Go 解析代码，**微服务/游戏/RPC 最常用**。
- **自定义 TLV 帧（解决 TCP 粘包/拆包！）**：
  `[ Type: 2字节消息类型 ] [ Length: 4字节正文长度(大端!) ] [ Value: 正文内容 ]`

```cpp
#include <cstdint>
#include <vector>

// 演示跨平台安全写入 4 字节大端长度（避免直接强转指针碰对齐/大小端坑！）
void append_u32_be(std::vector<std::uint8_t>& buf, std::uint32_t v) {
    buf.push_back(static_cast<std::uint8_t>((v >> 24) & 0xFF));
    buf.push_back(static_cast<std::uint8_t>((v >> 16) & 0xFF));
    buf.push_back(static_cast<std::uint8_t>((v >> 8) & 0xFF));
    buf.push_back(static_cast<std::uint8_t>(v & 0xFF));
}
```

**新手常见坑**：
- **直接 `send(fd, &my_struct, sizeof(my_struct), 0)` 把 C++ 结构体整个发给对面**：不同电脑编译器对齐空洞、大小端可能全不一样，对面读出来全是乱码！

**1 分钟小练习**：
假设用 TLV 格式发送 `"hello"`（5 字节），`Length` 字段的 4 个大端字节依次是多少？（答：`00 00 00 05`。）

---

### 第 64 课：数据库①——MySQL 入门与原理

**一句话看懂**：数据不能只存 txt 文件里——**MySQL** 是专门帮千万级表格数据做“快速查询、多人同时改不出错、断电不丢”的超级 Excel。

**必备 4 大概念**：
1. **基础 SQL 语句**：
   ```sql
   CREATE TABLE users (id BIGINT PRIMARY KEY, name VARCHAR(64), age INT);
   INSERT INTO users (id, name, age) VALUES (1, 'Alice', 22);
   SELECT name FROM users WHERE age >= 18;
   UPDATE users SET age = 23 WHERE id = 1;
   DELETE FROM users WHERE id = 1;
   ```
2. **为什么索引（B+ 树）这么快？**：没索引就像从第 1 页翻到第 100 万页逐行找；**B+ 树索引**像书的层级目录，3–4 次硬盘读取就能从几千万行里精准定位！而且叶子节点连成链表，范围查询（`age BETWEEN 20 AND 30`）也飞快。
3. **事务（Transaction）与 ACID**：比如“A 扣 100 元、B 加 100 元”必须**要么全成功，要么全取消**（原子性 Atomicity），绝不能扣了 A 的钱系统断电没给 B 加！
4. **隔离级别**：解决多人同时查改带来的脏读、不可重复读、幻读（MySQL InnoDB 默认 `REPEATABLE READ`）。

**新手常见坑**：
- **在代码里用字符串拼接 SQL**：`"SELECT * FROM users WHERE name = '" + input + "'"`——这是头号高危漏洞 **SQL 注入**！永远用**参数化查询（预处理语句 Prepared Statement）**。

**1 分钟小练习**：
用自己的话说清：为什么一张 5000 万行的用户表，“加太多索引”反而会变慢？（答：每次插入/更新/删除数据，所有索引目录都得跟着同步维护，还会额外占磁盘。）

---

### 第 65 课：数据库②——Redis 高速缓存入门

**一句话看懂**：MySQL 存硬盘稳妥但扛不住每秒几万次狂查；**Redis** 直接把热点数据放在超快的**内存**里当“前台接待”，瞬间应答，帮后面的 MySQL 挡掉 95% 流量！

**核心知识点**：
- **常用 5 种数据结构**：`String`（缓存/计数器）、`Hash`（存对象字段）、`List`（简单队列）、`Set`（去重/共同好友）、`ZSet`（有序集合，**游戏排行榜神器！**）。
- **过期时间（TTL）与持久化**：`RDB`（定时拍照快照）与 `AOF`（逐条记操作流水账）。
- **面试三大缓存灾难**：
  - **缓存穿透**：黑客疯狂查根本不存在的 ID，每次都漏到 MySQL → 解法：缓存空值或**布隆过滤器**。
  - **缓存击穿**：某个超级热点 key 刚好过期，瞬间几万请求砸向 MySQL → 解法：加互斥锁重建或热点永不过期。
  - **缓存雪崩**：一大批 key 在同一秒同时过期（或 Redis 挂了） → 解法：过期时间加**随机抖动** + 集群高可用。

**新手常见坑**：
- 写代码没给缓存设过期时间，内存默默涨满把 Redis 撑爆！

**1 分钟小练习**：
如果要做一个全服前 100 名玩家积分实时排行榜，Redis 的 5 种结构选哪个最顺手？（答：`ZSet`。）

---

### 第 66 课：数据库③——轻量单文件数据库 SQLite（补丁⑤b）

**一句话看懂**：写桌面客户端、手机 App 或嵌入式设备时，不可能要求用户先装个 MySQL 服务器！**SQLite** 把整个数据库藏进**一个 `.db` 小文件**里，嵌进你的 C++ 程序直接就能用 SQL！

**什么时候选 SQLite vs MySQL？**
- **SQLite**：单机桌面软件（如浏览器书签、微信本地聊天记录）、测试工具、嵌入式设备配置与本地缓存。零配置、零运维、极稳！
- **MySQL / PostgreSQL**：多人多机同时高并发联网访问的服务端业务。

**最小 SQLite C API 示例（参数化防注入 + 事务批量插入！完整文件见 `exercises/12_sqlite_demo.cpp`）**：
```cpp
#include <sqlite3.h>
#include <iostream>

int main() {
    sqlite3* db = nullptr;
    if (sqlite3_open("demo.db", &db) != SQLITE_OK) return 1;

    sqlite3_exec(db, "CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT);",
                 nullptr, nullptr, nullptr);

    sqlite3_exec(db, "BEGIN;", nullptr, nullptr, nullptr);
    sqlite3_stmt* stmt = nullptr;
    sqlite3_prepare_v2(db, "INSERT INTO users(name) VALUES (?);", -1, &stmt, nullptr);
    const char* name = "Alice";
    sqlite3_bind_text(stmt, 1, name, -1, SQLITE_TRANSIENT); // ? 占位绑定，彻底防 SQL 注入！
    sqlite3_step(stmt);
    sqlite3_finalize(stmt);
    sqlite3_exec(db, "COMMIT;", nullptr, nullptr, nullptr);

    sqlite3_close(db);
    std::cout << "SQLite insert OK!\n";
    return 0;
}
```
*(编译安装：macOS `brew install sqlite` / 系统自带 `-lsqlite3`；Linux `sudo apt install libsqlite3-dev` 后加 `-lsqlite3`；Windows 用 `vcpkg install sqlite3`。)*

**新手常见坑**：
- 在循环里逐条 `INSERT` 1 万行不包事务：每行都刷一次硬盘慢成乌龟！**用 `BEGIN; ... 1万条 ... COMMIT;` 包进一个事务里，速度立刻快上百倍！**

**1 分钟小练习**：
想想你平时电脑上用的 Chrome 或微信，本地存历史记录/书签最可能用的是 MySQL 还是 SQLite？（答：SQLite。）

## 阶段 8：现代 C++ 进阶、并发与安全（第 67–78 课）

> **阶段目标**：从“能写”进化到“写出安全、高速、线程友好、防漏洞的现代 C++ 代码”，同时能看懂真实公司的老代码和开源许可证雷区。

---

### 第 67 课：移动语义——用“搬家”替代“复印”

**一句话看懂**：把一本 1000 页的大书从左手交到右手，没必要再复印一遍然后把旧书烧掉——直接把书页指针**“搬”**过去就行，几乎零耗时！

**名词小辞典**：
- **左值（lvalue）**：有名字、能取地址、还会继续活着的持久对象（如 `std::string s;`）。
- **右值（rvalue）**：快消失的临时值（如 `"hello"` 或函数刚算出的返回值）。
- **右值引用（`T&&`）**：专门绑定即将销毁的临时值，允许安全“掏空它的内部资源”。
- **`std::move(x)`**：**真相揭秘！它自己一行搬家代码都不干**，只是强转一下类型，贴个纸条说：“`x` 我不要了，你可以放心搬走它里面的资源！”
- **完美转发（`std::forward<T>`）**：写模板包装函数时，原封不动保留参数原本是左值还是右值的属性。

**核心讲解**：
```cpp
#include <iostream>
#include <string>
#include <utility>
#include <vector>

int main() {
    std::string big(1000000, 'a'); // 1 MB 大字符串
    std::vector<std::string> box;

    box.push_back(std::move(big)); // 移动：只拷贝了指针和长度！没复印那 1 MB 数据
    // 移动后 big 处于“有效但值未指定”状态——别再读它内容，除非重新赋值或 clear()
    std::cout << "box[0].size() = " << box[0].size() << '\n';
    return 0;
}
```

**新手常见坑**：
- **在 `return std::move(local_var);` 里乱加 `std::move`！** 反而破坏了编译器的**返回值优化（RVO/NRVO）**（原本连移动都不用的！），直接写 `return local_var;` 就好！
- 对一个 `const` 对象写 `std::move(c)`——没用！因为 `const` 不允许被掏空，会悄悄退回成拷贝！

**1 分钟小练习**：
为什么说 `std::move` 本身只是“类型转换”？想把大字符串传进类构造函数并存到成员变量里，怎么写既安全又高效？（答：按值接参然后成员初始化列表里 `tag_{std::move(tag)}`！）

---

### 第 68 课：现代 C++ 顺手新工具

**一句话看懂**：现代 C++（11/14/17/20）给工程师添了一堆“少打字、少出错、跑得更快”的贴心小道具。

**核心讲解**：
```cpp
#include <iostream>
#include <map>
#include <string>
#include <variant>

// constexpr：如果输入在编译期已知，编译器直接提前帮你算好答案，运行时 0 耗时！
constexpr int square(int x) { return x * x; }

int main() {
    constexpr int area = square(12); // 编译完直接就是 144！

    // 1. auto 自动推导类型（让冗长迭代器/模板类型清爽起来）
    auto msg = std::string{"hello"};

    // 2. 结构化绑定（C++17）：一次拆开 pair/tuple/结构体
    std::map<std::string, int> ages{{"Alice", 22}, {"Bob", 25}};
    for (const auto& [name, age] : ages) {
        std::cout << name << " is " << age << '\n';
    }

    // 3. std::variant（C++17）：类型安全的“多选一盒子”，全面替代危险的 C union
    std::variant<int, std::string> v = "text";
    if (auto* p = std::get_if<std::string>(&v)) {
        std::cout << "variant holds string: " << *p << " (area=" << area << ")\n";
    }
    return 0;
}
```
> 另外还有 `std::any`（类似能装任何类型的保险箱，但尽量优先用明确候选列表的 `std::variant`）。

**新手常见坑**：
- 全文件无脑 `auto` 导致读代码的人完全猜不出变量到底是什么类型——原则是“**类型在右边已经写明（如 `make_unique<Hero>`）或极其冗长（如迭代器）时用 `auto`**”。

**1 分钟小练习**：
如果你要存“解析配置得到的值可能是整数、小数或字符串”，选 `std::variant<int, double, std::string>` 还是危险的裸 `union`？

---

### 第 69 课：模板进阶与 C++20 Concepts

**一句话看懂**：老式 C++ 模板写错一个类型，编译器能甩你 300 行天书报错；C++20 的 **Concepts（约束）** 给“万能模具”贴上清晰说明书，不合规格立刻 1 行报错说人话！

**核心讲解**：
```cpp
#include <concepts>
#include <iostream>

// C++20 Concept：要求 T 必须支持 + 运算，或直接复用标准库约束 std::integral / std::floating_point
template <typename T>
requires std::integral<T> || std::floating_point<T>
T add_numbers(T a, T b) {
    return a + b;
}

// 可变参数模板 + 折叠表达式 (C++17)：想传几个参数加起来都行！
template <typename... Args>
auto sum_all(Args... args) {
    return (args + ...);
}

int main() {
    std::cout << add_numbers(3, 5) << '\n';         // OK
    // add_numbers("hi", "yo");                     // 报错极其清晰：不满足约束！
    std::cout << sum_all(1, 2, 3, 4, 5) << '\n';    // 15
    return 0;
}
```
> 顺便了解历史名词：**`type_traits`**（`<type_traits>` 在编译期问“T 是不是指针/整数？”）和 **SFINAE / `enable_if`**（C++20 以前用来限制模板的绕口技巧，看老代码遇到知道它是干嘛的就行，新代码请优先用 `Concepts`！）。

**新手常见坑**：
- 过度把简单业务逻辑全写成“模板体操”——队友维护起来想打人。**模板是用来做通用库和消除重复的，不是用来炫技的！**

**1 分钟小练习**：
给 `add_numbers` 试着传入两个 `std::string`，看看你当前编译器开启 `-std=c++20` 后报错是不是清爽多了。

---

### 第 70 课：零拷贝视图与管道式 Ranges

**一句话看懂**：以前传一个 `"hello"` 字面量进 `const std::string&`，竟然会偷偷分配堆内存复印一份！**`std::string_view`** 和 **`std::span`** 就像“透明放大镜”——不复印，直接借看原数据。

**核心讲解**：
```cpp
#include <iostream>
#include <ranges>
#include <span>
#include <string_view>
#include <vector>

// string_view 只是一个 (指针, 长度) 轻巧组合，不复制字符！
void greet(std::string_view name) {
    std::cout << "Hello, " << name.substr(0, 5) << '\n'; // substr 也是零拷贝！
}

// span 可以同时接受 vector、std::array、普通 C 数组！
int sum_span(std::span<const int> data) {
    int s = 0;
    for (int x : data) s += x;
    return s;
}

int main() {
    greet("Alice Wonderland"); // 0 次堆内存分配！

    std::vector<int> nums{1, 2, 3, 4, 5, 6};
    std::cout << "sum = " << sum_span(nums) << '\n';

    // C++20 Ranges 管道：滤出偶数 -> 平方（惰性求值，不建中间临时 vector！）
    auto view = nums
        | std::views::filter([](int x) { return x % 2 == 0; })
        | std::views::transform([](int x) { return x * x; });

    for (int v : view) std::cout << v << ' '; // 4 16 36
    std::cout << '\n';
    return 0;
}
```

**新手常见坑**：
- **用 `std::string_view` 指向一个即将销毁的临时 `std::string`！**（`std::string_view sv = std::string{"hi"} + "!";` → 悬空炸弹！）还有：`string_view` **不保证末尾有 `'\0'`**，别直接塞给期望 C 字符串的 API！

**1 分钟小练习**：
为什么只读函数参数里 `std::string_view` 比 `const std::string&` 更省开销，但它绝不应该乱当函数返回值？（答：可能返回悬空视图！）

---

### 第 71 课：编译期计算与“零开销抽象”

**一句话看懂**：C++ 的核心信念叫**“你不用的东西，绝不为它付钱”**——把能提前算好的规则全放到**编译期**检查完，上线运行时又安全又快！

**核心讲解**：
```cpp
#include <iostream>
#include <type_traits>

template <typename T>
void describe(const T& x) {
    static_assert(sizeof(T) <= 16, "Type is unexpectedly large!");
    // if constexpr：编译期就剪掉另一条分支，不会产生运行期 if 开销！
    if constexpr (std::is_integral_v<T>) {
        std::cout << "Integer: " << x << '\n';
    } else {
        std::cout << "Other: " << x << '\n';
    }
}

int main() {
    describe(42);
    describe(3.14);
    return 0;
}
```
> 了解概念 **CRTP（静态多态）**：让子类把自己作为模板参数传给父类 `class Dog : public Animal<Dog>`，不用虚函数查表也能多态。但日常代码没测出性能瓶颈时，普通 `virtual` 更清晰易懂！

**新手常见坑**：
- 误以为 `if` 改成 `if constexpr` 就能让所有变量生效——`if constexpr` 的条件**必须在编译期就能确定**！

**1 分钟小练习**：
想想 `static_assert` 和普通 `assert` 最大差别在哪？（答：`static_assert` 编译失败直接拦住不让生成 `.exe`，运行时 0 开销。）

---

### 第 72 课：多线程入门与“抢东西”问题

**一句话看懂**：两个工人（线程）同时往同一本账本的“总数”上加 1，没商量好顺序就会互相覆盖漏加——这就是**数据竞争（Data Race）**；解决办法是给账本装一把门锁（**互斥锁 `mutex`**），一次只准一个人进去改！

**名词小辞典**：
- **`std::thread` / `std::jthread`（C++20）**：启动新线程干活。`jthread` 离开作用域会自动 `join()` 等待结束，更安全防崩溃！
- **数据竞争**：多个线程同时访问同一块内存、至少有一个是写、且没同步——**直接属于未定义行为（UB）！**
- **互斥锁（`std::mutex`）** + **RAII 锁管家（`std::lock_guard` / `std::scoped_lock`）**：进门自动上锁，出门（哪怕抛异常）自动解锁！
- **死锁（Deadlock）**：A 拿着筷子等 B 的勺子，B 拿着勺子等 A 的筷子，两人永远僵死！破解法：**永远按固定顺序加锁，或用 `std::scoped_lock(m1, m2)` 一次安全锁两把！**

**核心讲解**：
```cpp
#include <iostream>
#include <mutex>
#include <thread>

int main() {
    int counter = 0;
    std::mutex mtx;

    auto worker = [&]() {
        for (int i = 0; i < 100'000; ++i) {
            std::lock_guard<std::mutex> lock(mtx); // 构造加锁，离开本轮大括号自动解锁！
            ++counter;
        }
    };

    std::thread t1(worker);
    std::thread t2(worker);
    t1.join(); // 等 t1 干完
    t2.join(); // 等 t2 干完

    std::cout << "counter = " << counter << '\n'; // 稳稳输出 200000！
    return 0;
}
```

**新手常见坑**：
- **忘了 `join()` 或 `detach()` 就让 `std::thread` 销毁**：程序当场 `std::terminate()` 惨死！
- **手动写 `mtx.lock(); ... mtx.unlock();`** 中途抛异常忘了 `unlock()`，锁永远解不开全队死锁！永远用 `lock_guard` / `scoped_lock`。

**1 分钟小练习**：
把上面代码里的 `std::lock_guard` 暂时注释掉跑 3 次，亲眼看看 `counter` 每次怎么变成奇怪的小于 `200000` 的数字！

---

### 第 73 课：线程配合与异步任务（条件变量、原子变量、`future`）

**一句话看懂**：只靠互斥锁不断空转“有货没？有货没？”太费 CPU；**条件变量**让没活干的线程先安心睡觉，等有货再轻轻敲醒它；而简单的计数器只需用无锁轻巧的 **`std::atomic`**！

**核心讲解（经典“生产者-消费者”线程安全队列核心片段）**：
```cpp
#include <atomic>
#include <condition_variable>
#include <future>
#include <iostream>
#include <mutex>
#include <queue>

int main() {
    // 1. 简单计数：用 atomic 就够了，比 mutex 轻快得多！
    std::atomic<int> done_tasks{0};
    done_tasks.fetch_add(1);

    // 2. 条件变量配合：等待队列非空（务必用 while 或带 lambda 的 wait 防“虚假唤醒”！）
    std::mutex mtx;
    std::condition_variable cv;
    std::queue<int> q;

    // 3. 最省心的后台异步任务：future / async
    auto fut = std::async(std::launch::async, []() { return 6 * 7; });
    std::cout << "Async answer: " << fut.get() << ", done=" << done_tasks.load() << '\n';
    return 0;
}
```
条件变量标准等待姿势：
```cpp
std::unique_lock<std::mutex> lock(mtx);
cv.wait(lock, [&]() { return !q.empty(); }); // 自动释放锁睡觉，醒来自动重查条件！
int item = q.front();
q.pop();
```

**新手常见坑**：
- 用 `if (q.empty()) cv.wait(lock);`——操作系统可能“虚假唤醒”（其实队列还是空的），必须用带条件的 `wait(lock, predicate)` 或 `while` 循环！

**1 分钟小练习**：
对比一下：如果只想统计一个全局“累计请求数”，应该用 `std::atomic<long long>` 还是 `std::mutex` + `long long`？如果要同时修改一个 `vector` 和一个 `map`，能只靠两个 `atomic` 吗？（答：不能，需要同一把 `mutex` 保护它们的整体一致性！）

---

### 第 74 课：C++ 内存模型直觉（为什么不加锁会“玄学出错”）

**一句话看懂**：为了让单线程飞快，**编译器和 CPU 都会偷偷调换互不依赖的读写顺序**，每个核还有自己的私密缓存——多线程不通过同步手段“约定先后”（`happens-before`），A 线程改了值，B 线程可能半天看不见或看到乱序！

**最实用的 3 档内存序（面试高频，新手先记工程直觉！）**：
- **`memory_order_seq_cst`（默认）**：最严格也最符合人类直觉，全局顺序一致——**拿不准就用默认！**
- **`acquire` / `release` 配对**：常用于“A 把数据准备好，再 `release` 置位标志；B 看到标志 `acquire` 后，保证能看到 A 在标志之前写的所有数据！”。
- **`relaxed`**：只保证这一笔操作本身不撕裂，**不管前后顺序**（适合单纯统计监控计数器 `total_reqs.fetch_add(1, relaxed)`）。

**新手常见坑**：
- 听信远古博客以为 `volatile` 能解决多线程同步——**大错特错！** `volatile` 只用来防编译器优化硬件寄存器读写，**在 C++ 里它不是线程同步原语！** 多线程请用 `std::atomic` / `std::mutex`。

**1 分钟小练习**：
记住这句话去面试就赢了一半：“在 C++ 多线程里，`volatile` 不提供原子性也不防 CPU 重排，只用于内存映射硬件 IO 等特殊场景；同步必须用 `atomic` 或 `mutex`。”

---

### 第 75 课：协程（Coroutines）直觉扫盲（补丁⑦a）

**一句话看懂**：**线程**像请了 1000 个正式员工（每个占几 MB 内存、换班贵）；**协程**是只请 4 个手脚麻利的员工，谁的手头任务在等网络回信，就先**把进度记在便签上暂停放一边**，转身去干下一个任务！

**为什么后端/游戏越来越爱谈协程？**
- C++20 加入了语言级协程关键字：`co_await`（等会儿恢复）、`co_yield`（先吐出一个值）、`co_return`（结束）。
- **核心区别**：
  - **线程**由操作系统内核抢占调度，切换较重，真能多核并行。
  - **协程**在用户态主动让出/恢复，极其轻巧（可同时挂起几十万个网络等待任务！），而且写异步代码像写顺序代码一样清晰，告别“回调地狱”。
- **现实提醒**：C++20 标准只给了底层“引擎零件”，日常项目多配合现成库（如 `Boost.Asio`、游戏框架或公司内部协程库）使用。零基础阶段**先懂概念、不急着硬写自定义 promise_type**！

**新手常见坑**：
- 以为“用了协程就能在单线程上加速死循环算圆周率”——错！协程主要优化的是 **IO 等待并发**（网络、磁盘），纯计算加速还得靠多线程多核！

**1 分钟小练习**：
面试常问：“线程和协程的区别是什么？”试着用 3 个关键词回答出来（答：调度者不同、切换开销不同、适合场景不同）。

---

### 第 76 课：常用设计模式与代码结构原则

**一句话看懂**：设计模式不是用来背八股的“魔法符咒”，而是前人被改需求折磨无数遍后总结出的**几种好维护的拼积木套路**。

**最值得先掌握的 4 个套路 + 1 条大原则**：
1. **SOLID 里的黄金两条**：**单一职责**（一个类别又管网络又管算钱又管写日志）、**依赖倒置**（依赖抽象接口，方便以后换数据库或做测试 Mock）。
2. **PIMPL（编译防火墙）**：在 `.h` 里只放一个指向私有实现结构体的 `unique_ptr<Impl>`——改动私有细节时不用让所有引用它的文件全部重编！
3. **策略模式（Strategy）**：把可替换的算法（比如压缩用 zip 还是 zstd）抽成接口或 `std::function` 传进来，告别满屏 `if-else`。
4. **工厂模式 / 观察者模式**：集中创建对象 / 事件发生了通知所有订阅者。
5. **单例模式（慎用！）**：如果真要用，现代 C++ 用局部静态变量 `static Config& instance() { static Config c; return c; }`（C++11 起线程安全！），但别滥用成“穿马甲的全局变量”。

**新手常见坑**：
- 为了凑“我用了 6 种设计模式”，把一个 50 行简单工具拆成 18 个文件绕晕自己——**简单能解决的绝不复杂设计！**

**1 分钟小练习**：
想一想：写一个支持切换“支付宝/微信/银行卡”三种付款方式的模块，最适合用上面哪一种模式？（答：策略模式。）

---

### 第 77 课：安全编程与加密常识（补丁④a）

**一句话看懂**：C++ 给你的自由度极高，所以一旦疏忽，黑客最爱盯着 C++ 程序找洞钻——**防住这 5 个高危坑，你写出的代码就已经超过绝大多数新手！**

**C++ 5 大经典安全漏洞与防法**：
1. **缓冲区溢出（Buffer Overflow）**：往 10 字节数组塞 100 字节，直接冲坏旁边变量甚至被黑客控制执行恶意代码！→ 防法：用 `std::string` / `std::vector` / `std::span`，绝不用 `gets`/`strcpy`。
2. **释放后使用（Use-After-Free, UAF）**：内存还了又继续拿旧指针去用（浏览器和内核高危漏洞常客！）。→ 防法：用 RAII / 智能指针，并用 ASan 扫一遍。
3. **格式化字符串漏洞**：把用户输入直接当 `printf(user_input)` 的第一个参数！→ 防法：永远写 `printf("%s", user_input)` 或用 `std::cout` / `std::format`。
4. **SQL 注入 / 命令注入**：把用户输入拼进 SQL 或 `system()` 命令里！→ 防法：SQL 用预处理参数，尽量别用 `system()`。
5. **整数溢出**：算出 `width * height` 回绕成很小的数，导致申请的内存不够用！→ 防法：校验用户输入上限，做敏感乘法前先检查。

**密码与加密 3 条铁律（绝不要自己发明加密算法！）**：
- **存用户密码**：绝不存明文！也绝不只做普通 MD5！用**加盐慢哈希**（如 `Argon2` / `bcrypt`）。
- **网络传输**：直接用经过验证的成熟库（如 **OpenSSL**）走 **TLS/HTTPS**，别关掉证书校验！
- **机密配置**：密码、私钥永远不写死在源代码或 Git 仓库里。

**1 分钟小练习**：
找出这行代码的致命问题：`void log_msg(const char* user_text) { std::printf(user_text); }`（如果用户输入 `"%s%s%n"` 会怎样？）。

---

### 第 78 课：真实公司的“老代码”、开源库与开源协议（补丁④b）

**一句话看懂**：公司项目不会每出新标准就重写一遍——既要能写出漂亮的现代 C++20，也要能读懂十年前的 C++11/98 老代码，更要认清哪些开源库**不能随便拷进公司闭源软件**！

**常见高质量开源轮子清单（用成熟轮子不重复造！）**：
- 排版：`fmt`（`std::format` 的前身）
- 日志：`spdlog`（高性能、易用）
- JSON：`nlohmann/json` 或更快的 `simdjson`
- 网络：`Boost.Asio` / `muduo`
- 测试：`GoogleTest`（最新 `v1.18.0`，最低要求 C++17） / `Catch2`
- 序列化/RPC：`Protobuf` / `gRPC`

**C++26 前沿进度简注（截至 2026 年 12 月，面试谈资加分！）**：
> 零基础与日常求职主线仍以 **C++20**（辅以 C++17/23）为绝对核心，暂无需深学 C++26，但知道两大焦点很有用：① **静态反射（Static Reflection，`P2996`）**——用 `^`、`std::meta::info` 与 `[: refl :]` 实现零运行时开销编译期反射，有望彻底改变序列化与元编程；② **契约（Contracts，`P2900`）**——引入语言级 `pre`/`post` 前后置条件（如 `pre<enforced>(p)`）。2026 年 10 月初版 C++26 DIS 草案曾因 Contracts 争议遭 ISO 国家成员体首次否决，委员会随后在巴西 Búzios 会议上完成修订并重新定稿准备第二轮投票。

**⚠️ 开源协议红绿灯（入职必知，真的会惹法务！）**：
- 🟢 **MIT / BSD / Apache-2.0（宽松协议）**：基本可以放心商用进公司闭源软件（保留版权声明即可）。
- 🟡 **LGPL**：通常允许**动态链接**使用，但不能直接改源码合并进闭源。
- 🔴 **GPL / AGPL（强传染协议！）**：如果你直接把 GPL 代码拷进公司闭源项目发布，**按协议你有义务把整个公司产品源代码也全部开源！** 引入任何新库前先看它的 `LICENSE` 文件！

**新手常见坑**：
- 看到网上一段现成功能顺手复制进工作仓库，连它是 GPL 还是哪来的都没看。

**1 分钟小练习**：
去 GitHub 随便点开一个你听过的库（如 `fmt` 或 `spdlog`），找到它的 `LICENSE` 文件，看看它是 MIT 还是 GPL。

## 阶段 9：底层精通、性能调优、可观测性与工程质量（第 79–88 课）

> **阶段目标**：掌握资深 C++ 工程师日常最看重的“排错、测速、跨平台、自动化测试、监控上线”全套硬核内功，并亲手完成一个能放进简历的**线程池 + 异步日志库**大项目！

---

### 第 79 课：深入“未定义行为（UB）”与内存对齐

**一句话看懂**：为了让 CPU 拿数据顺手，编译器会在结构体里悄悄塞几格“空垫片”凑整（**对齐**）；而一旦踩到**未定义行为（UB）**，优化器有权把你以为很稳的 `if` 检查整个删掉！

**核心讲解**：
```cpp
#include <iostream>

struct BadLayout {
    char a;   // 1 字节 (+ 3 字节空洞)
    int b;    // 4 字节
    char c;   // 1 字节 (+ 3 字节空洞)
}; // 总共竟然占 12 字节！

struct GoodLayout {
    int b;    // 4 字节
    char a;   // 1 字节
    char c;   // 1 字节 (+ 2 字节空洞)
}; // 把大字段放前面，瞬间省成 8 字节！

int main() {
    std::cout << "BadLayout:  " << sizeof(BadLayout)  << " bytes\n";
    std::cout << "GoodLayout: " << sizeof(GoodLayout) << " bytes\n";
    return 0;
}
```
**最容易中招的 4 种隐蔽 UB**：
1. **有符号整数溢出**：`INT_MAX + 1`（无符号会合法回绕，有符号则是 UB！）。
2. **解引用空指针 / 越界访问 / 读取未初始化变量**。
3. **违反严格别名规则（Strict Aliasing）**：拿 `float*` 强转去读写一块 `int` 内存（想按字节看内存请用 `std::bit_cast` (C++20) 或 `std::memcpy`！）。
4. **移位超出位宽**：对 32 位 `int` 左移 32 位。

**新手常见坑**：
- 写 `if (x + 1 < x)` 检查有符号整数有没有溢出——开了 `-O2` 优化后，编译器认为“有符号溢出是 UB 绝不会发生”，直接把整个 `if` 当作 `false` 删了！

**1 分钟小练习**：
如果你有一个存了 1 亿条的结构体数组，把 `BadLayout` 改成 `GoodLayout` 一共能白白省下多少内存？（答：4 亿字节 ≈ 381 MB！）

---

### 第 80 课：虚函数表与动态库兼容性揭秘（vtable & ABI）

**一句话看懂**：多态背后其实一点也不神秘——每个带虚函数的对象肚子里多藏了一个小指针（`vptr`），指着一张函数地址目录表（**虚表 `vtable`**）；而 **ABI** 就是组件升级后还能不能严丝合缝插上不崩溃的规矩。

**面试高频核心直觉**：
- **动态分派怎么工作**：调用 `shape->area()` 时，程序顺着 `shape` 的 `vptr` 找到真实类（如 `Circle`）的 `vtable`，再按固定偏移量找到 `Circle::area` 的地址跳进去。**代价**：对象多了 8 字节（64位），每次调用多一次间接查表、并可能妨碍内联优化。
- **为什么构造函数/析构函数里别调虚函数？**：造子类时父类先建、子类还没建好，此时调用虚函数不会走到子类版！
- **符号修饰（Name Mangling）**：C++ 支持重载，所以编译后编译器会把 `add(int,int)` 改写成类似 `_Z3addii` 的名字。
- **ABI（二进制接口兼容）**：改了库里某个类的私有成员大小或虚函数顺序，老程序没重新编译直接换上新 `.so`/`.dll` 就会直接乱读内存崩！库开发常用 PIMPL 或纯 C 接口稳定 ABI。

**新手常见坑**：
- 把一个带 STL 容器（如 `std::string`）的类直接跨不同编译器/不同运行库版本编译的 `.dll` 边界传递——内部布局不一致直接崩！

**1 分钟小练习**：
算一下一个空类 `class Empty {};` 占几字节？（答：1 字节，为了区分不同对象地址。）如果加上一个 `virtual void f();`，64 位机器上通常会变成几字节？（答：8 字节，放 `vptr`！）

---

### 第 81 课：顺着 CPU 缓存脾气写超快代码

**一句话看懂**：写出高性能 C++ 的第一秘诀往往不是钻奇技淫巧，而是**“把要一起用的人挨着住”**——顺着 CPU 的 **64 字节缓存行（Cache Line）**来摆数据！

**3 大核心技巧**：
1. **连续存储（SoA / `vector` 优先）**：别用满天散落的指针链表；连在一排的 `std::vector` 跑起来快到飞起。
2. **警惕伪共享（False Sharing）**：线程 1 疯狂改变量 `a`，线程 2 疯狂改变量 `b`，恰好 `a` 和 `b` 挤在**同一条 64 字节缓存行**里，两个 CPU 核就会互相抢来抢去让速度暴跌 10 倍！解法：用 `alignas(64)` 把两个高频写变量隔开（或各自用局部变量算完再汇总）。
3. **内存池 / 对象池思路**：频繁 `new`/`delete` 小对象很慢还会产生碎片；高频场景先一次性批发一大块内存，自己切分复用。

**新手常见坑**：
- 还没测量过就瞎给每个结构体乱加 `alignas(64)`——反而浪费大量内存塞爆缓存！**先测出热点再动手。**

**1 分钟小练习**：
假设你要同时处理 100 万个游戏粒子，是把它们存进 `std::vector<Particle>` 还是 `std::vector<std::shared_ptr<Particle>>` 更快？（答：前者连续内存，快得多！）

---

### 第 82 课：自动捉虫探测器（Sanitizers + 静态检查）

**一句话看懂**：肉眼找内存越界、悬空指针和并发冲突就像在黑屋里抓蚊子——编译时顺手装上 **Sanitizers**，一运行只要碰了半点规矩，它立刻开大灯精准报出**第几行哪块内存出事！**

**工程团队标配 4 大神器**：
```bash
# 1. ASan (AddressSanitizer) + UBSan：抓越界、泄漏、UAF、重复释放、未定义行为！
g++ -g -O1 -fsanitize=address,undefined -fno-omit-frame-pointer app.cpp -o app
./app

# 2. TSan (ThreadSanitizer)：抓多线程数据竞争！（注意不能和 ASan 同时开）
g++ -g -O1 -fsanitize=thread -fno-omit-frame-pointer mt_app.cpp -o mt_app
./mt_app
```
3. **把编译器警告拉满**：`-Wall -Wextra -Wpedantic`（甚至 CI 里加 `-Werror` 把警告当错误拦下来！）。
4. **静态分析 `Clang-Tidy`**：不用运行程序，就能扫描出潜在危险写法、过时语法、可简化逻辑。

*(注：Windows 上新版 MSVC 也已支持 `/fsanitize=address`！)*

**新手常见坑**：
- **交作业/提 PR 前从不挂 ASan 跑一遍测试**——其实很多“偶现闪退”在 ASan 下 1 秒就原形毕露！

**1 分钟小练习**：
故意写一段越界代码（比如 `vector<int> v{1,2}; std::cout << v[5];`），分别不加和加上 `-fsanitize=address` 运行，亲眼感受这个神器的威力！

---

### 第 83 课：性能体检——别靠猜去优化！

**一句话看懂**：90% 的程序员凭直觉猜“最慢的是这里”都猜错了！**性能优化的铁律：先测速 → 找最宽的热点 → 只改那 1% 的关键代码 → 再测一遍看数据。**

**核心工具与习惯**：
1. **千万别在 Debug 模式下测性能！** 必须开 **Release（`-O2` / `-O3`）**，否则测出来的结果全是假象。
2. **微基准测试**：用 **Google Benchmark**（会自动帮你多跑几轮、防止编译器把没用的计算直接优化删掉！）。
3. **找热点（Profiling）**：
   - Linux 上用 **`perf record -g ./app` → `perf report`** 或生成**火焰图（FlameGraph）**（越宽的横条代表耗费 CPU 越多！）。
   - 游戏/实时系统推荐超直观的图形工具 **Tracy**；Intel CPU 可用 **VTune**。

**新手常见坑**：
- 测速时忘了把算出的结果打印或喂给“防优化黑洞”——结果 `-O3` 直接把你整个循环删成 0 纳秒，你还以为自己写出了光速算法！

**1 分钟小练习**：
对比用 `-O0`（Debug）和 `-O2`（Release）编译第 38 课那个 100 万次循环程序，看看耗时能差多少倍！

---

### 第 84 课：进阶 CMake、跨平台坑与编译加速（补丁⑦b）

**一句话看懂**：项目在自己电脑跑得好好的，换台机器就编不过、找不到库、中文炸裂、编译要等半小时——这节课把这些**跨平台实战脏活**一次踩透。

**必备 3 大本事**：
1. **包管理（vcpkg / Conan）**：别再手动把别人 `.lib/.so` 拷来拷去！用 `vcpkg install fmt spdlog gtest`（配 `-DCMAKE_TOOLCHAIN_FILE=...`），CMake 里直接 `find_package(fmt CONFIG REQUIRED)` → `target_link_libraries(app PRIVATE fmt::fmt)`，换电脑一键还原！
2. **三平台（Windows / macOS / Linux）经典坑对照**：
   - **换行符**：Windows 是 `\r\n`（CRLF），macOS/Linux 是 `\n`（LF）——Shell 脚本带 `\r` 在 Linux 直接报错，用 `.gitattributes` 统一！
   - **中文编码与路径**：Windows 原生 API 常用 UTF-16（`wchar_t`），macOS/Linux 全用 UTF-8。**建议内部统一 UTF-8**，只在调 Windows 接口边界转换；macOS 文件名还常碰到 Unicode 规范化（NFD vs NFC）小坑。
   - **动态库查找**：Windows 找不到 `.dll` 闪退（通常放 `.exe` 同目录）；Linux 用 `.so`（`RPATH` / `LD_LIBRARY_PATH`）；**macOS 用 `.dylib`（`@rpath` / `install_name_tool` / `DYLD_LIBRARY_PATH`）**。
   - **头文件大小写**：Windows 和 macOS 默认 APFS 不区分大小写（`#include "Foo.h"` 能找到 `foo.h`），**推上 Linux CI 当场编不过！** 始终保持大小写 100% 精确一致。
   - **macOS 专属提醒**：Apple Silicon（`arm64`）与 Intel（`x86_64`）双架构可打 **Universal Binary**（`CMAKE_OSX_ARCHITECTURES "arm64;x86_64"`）；分发给别人运行 App/可执行文件常需 **签名与公证（`codesign` / Notarization）**。
   - **工具链警告差异**：MSVC 用 `/W4 /WX /utf-8`，GCC 与 Clang 用 `-Wall -Wextra -Wpedantic -Werror`（用 `if(MSVC)` 分支写最稳）。
3. **编译加速**：多核并行 `cmake --build build -j`；装 **Ninja** 生成器；装 **`ccache`**（缓存以前编译过的 `.o`，切分支再编译秒完！）；大项目合理用前向声明与 **预编译头（PCH）** 减少重复解析大头文件。

**新手常见坑**：
- 在 Windows 上把本地绝对路径 `C:/Users/Alice/libs/...` 硬写死进 `CMakeLists.txt`——换谁的电脑都编不过！

**1 分钟小练习**：
检查你的项目 `.h` 文件引用大小写和文件名是不是 100% 一致，并在编译命令加上 `-j` 感受多核提速。

---

### 第 85 课：单元测试、测试金字塔与自动化 CI

**一句话看懂**：靠“我手动点两下看着没问题”叫运气，不叫保障——给代码写一套**自动考试题（单元测试）**，再雇一个免费机器人（**GitHub Actions CI**）每次提交代码自动替你全跑一遍！

**测试金字塔（从多到少）**：
1. **单元测试（GoogleTest / Catch2）**：测单个函数/类（正常值、空输入、最大值、边界、报错分支）。跑得最快，数量最多！
2. **集成测试**：测几个模块拼起来（例如“接口 + 真数据库”）能不能配合。
3. **压力测试 / 性能测试**：模拟几千人同时压过来会不会挂、延迟多高。
4. **模糊测试（Fuzzing，如 `libFuzzer`）**：自动往你的解析器里疯狂灌几百万条乱七八糟的畸形数据，专挖崩溃和安全漏洞！（安全/基础架构大厂很看重！）

**最小 GoogleTest 示例**：
```cpp
#include <gtest/gtest.h>

int add(int a, int b) { return a + b; }

TEST(MathTest, HandlesPositiveAndNegative) {
    EXPECT_EQ(add(2, 3), 5);
    EXPECT_EQ(add(-1, 1), 0);
}
```
再配一份 `.github/workflows/ci.yml`：每次 `git push` 自动在 Linux/Windows 云端跑 CMake 编译 + `ctest` + ASan，绿勾看着超级踏实！顺便配一份 `.clang-format` 自动统一缩进和大括号风格。

**新手常见坑**：
- 只测“正常顺风场景”，从不测空字符串、负数、0、超大数——线上 90% 的 Bug 就藏在这些边界里！

**1 分钟小练习**：
为你之前写的 `BankAccount` 类想出 5 个必测的边界用例（例如：存负数、取超额、刚好取光到 0……）。

---

### 第 86 课：配置管理、日志分级与监控可观测性（补丁⑤c）

**一句话看懂**：程序上线不是“双击跑起来”就结束了——你得能随时知道它**现在健不健康、慢不慢、谁在报错**，就像汽车仪表盘。

**上线必备 4 件套**：
1. **配置外置**：IP、端口、超时、数据库密码绝不写死在代码里！放到 YAML/TOML/JSON 配置文件或**环境变量**里，方便不同环境（开发/测试/线上）切换。
2. **日志分级**（推荐 `spdlog`）：
   - `DEBUG`：开发排查细节（线上通常关闭，免得把硬盘瞬间打爆！）
   - `INFO`：关键业务状态变化（服务启动、用户下单）
   - `WARN`：有点异常但还能撑（如重试一次成功）
   - `ERROR`：真的出错了，需要人关注！
3. **监控核心指标（Metrics）**：
   - **QPS**：每秒处理多少请求。
   - **延迟分位数（P50 / P95 / P99）**：**别只看平均值！** 平均值 10ms 可能掩盖了 1% 的倒霉用户每次卡 5 秒——**P99** 才暴露真实尾部卡顿！
   - **错误率** & 资源占用（CPU/内存/fd/磁盘）。
4. **链路追踪 & 灰度回滚直觉**：给每个请求发一个 `trace_id` 串起所有服务日志；上线新版本先放 **1%–5% 用户流量观察（灰度发布）**，发现异常指标飙升**立刻一键回滚**到上一版！

**新手常见坑**：
- 在每秒 10 万次的高频循环里打 `INFO` 日志——光写硬盘就把程序拖垮、半小时塞爆 100GB 磁盘！

**1 分钟小练习**：
面试常问：“接口平均响应只有 20ms，但很多用户投诉很卡，为什么？”试着用 P99 延迟解释一遍。

---

### 第 87 课：读懂一个优秀的中大型开源 C++ 项目

**一句话看懂**：学校只教你从空白写 100 行，公司却丢给你 50 万行老代码——**读代码的能力，比从零写代码更常用！**

**读开源源码 5 步法（推荐从 `fmt` / `spdlog` / `nlohmann/json` 入手）**：
1. **先跑起来**：看 `README.md`，用 CMake 编译并跑通它的单元测试。
2. **看目录树和 `CMakeLists.txt`**：搞懂有哪些模块、对外暴露了哪些头文件。
3. **从最简单的测试/示例文件切入**！别从最深最复杂的头文件第 1 行硬啃。
4. **用 IDE 跳转定义 + 调试器打断点单步跟**：亲眼看一次调用是怎么穿过各层的。
5. **只抓主干，画一张纸质流程图**：别纠结每个宏和兼容冷门编译器的 `#ifdef`！

**新手常见坑**：
- 一上来就点开 `spdlog` 某文件从第 1 行逐行读到末尾，20 分钟就劝退。**永远按“入口 → 主流程 → 细节”自顶向下读！**

**1 分钟小练习**：
打开 GitHub 浏览 `gabime/spdlog`，只花 10 分钟找出它的 `example/` 示例、`include/` 头文件目录、以及 `tests/` 测试目录。

---

### 第 88 课：综合基础设施大项目——多线程线程池 + 异步高性能日志库

**一句话看懂**：这是你简历上的 **1 号王牌通用项目**——面试官看一眼就知道你真的懂现代 C++、并发、内存、CMake、测试与性能压测！

**项目验收清单（全勾上就超硬核！）**：
- **模块 1：线程池（`ThreadPool`）**
  - 支持固定线程数启动、安全析构（不丢已提交任务、不死锁、用 `jthread`/`join` 收尾）。
  - `submit(fn, args...)` 利用模板 + `std::packaged_task` + `std::future` 支持任意参数和返回值！
  - 条件变量无忙等、无虚假唤醒。
- **模块 2：异步日志库（`AsyncLogger`）**
  - 支持日志等级、UTC 时间戳、线程 ID。
  - **双缓冲（Double Buffering）** 思路：业务线程只往内存缓冲块塞字符串瞬间返回，后台专门 1 个写线程批量刷进磁盘，极大降低 IO 阻塞！
  - 支持按文件大小切分滚动日志（防撑爆磁盘）。
> **完整可运行参考源码已放在文末附录 B**，以及独立工程 `exercises/08_thread_pool.cpp` 和 `exercises/09_async_logger.cpp`，打开就能编译跑通！
- **工程质量铁证**：
  - 现代 `CMakeLists.txt` + Git 版本记录 + 清晰 `README.md`（附架构图）。
  - `GoogleTest` 单元测试全绿。
  - **ASan + UBSan + TSan** 跑压力测试 **0 报错、0 泄漏、0 数据竞争**！
  - `Google Benchmark` 压测对比：“同步写日志 vs 异步双缓冲写日志”的真实 **每秒写入条数（QPS）** 和延迟数据！

**新手常见坑**：
- 写进简历却只贴了代码链接，没有测试数据和架构图——面试官平均只看简历 15 秒，**把你的压测数字和排查过的并发 Bug 亮点直接放前面！**

**1 分钟小练习**：
先画一张 4 格草图：业务线程 → 前端缓冲 `bufA` → 交换指针 → 后台线程把 `bufB` 批量写进硬盘。这就是工业界异步日志（如 `muduo`）最经典的骨架！

## 阶段 10：五大就业方向选修（第 89–103 课 · 五选一深挖！）

> **阶段目标**：C++ 的就业市场分成 5 条差异很大的赛道。这里把 **5 个方向全部列全**方便你横向了解，但**真学习求职时只需坚定挑 1 个方向深挖 3 课并做出对应项目**！如果你还没决定，**方向 A（Linux 后端）** 和 **方向 C（Qt 客户端/音视频）** 最容易入手且资料丰富；喜欢硬件动手可选 **方向 B（嵌入式/机器人）**。

---

### 方向 A：Linux 后端 / 服务端开发（岗位最多，推荐多数人首选）

#### 第 89 课：`epoll` 与 Reactor 高并发网络模型

**一句话看懂**：早年一个客人配一个线程，来 1 万个客人就把服务器内存撑爆；**`epoll` + Reactor** 像一个超能前台大堂经理——**平时 1 个人同时盯着 5 万桌，哪桌真按铃点菜了，才叫醒厨师去端那桌！**

**名词小辞典**：
- **阻塞 vs 非阻塞 IO**：阻塞 = 没数据就原地死等；非阻塞 = 没数据立刻返回“还没好”。
- **IO 多路复用（`select` / `poll` / `epoll`）**：
  - `select`（上限常 1024）和 `poll` 每次都要把所有连接从头遍历一遍。
  - **`epoll`**（Linux 专属神器）：在内核维护事件表，只返回**真正有动静的那几个连接**，连几万个空闲连接也几乎不费 CPU！
- **LT（水平触发） vs ET（边缘触发）**：LT = 还有未读数据就一直提醒你（省心稳妥）；ET = 状态刚变化时只提醒你 **1 次**（高效，但必须**配合非阻塞循环读光到 `EAGAIN`**！）。
- **Reactor 模型**：`主循环 epoll_wait` 负责收发 IO 事件，耗时的业务计算丢给**线程池**处理（主从 Reactor + 线程池是工业界标配）。

**核心 API 三板斧**：`epoll_create1` → `epoll_ctl`（增删改监听 fd）→ `epoll_wait`（等事件醒来）。

**三平台高并发 IO 多路复用对照**：
- **Linux**：**`epoll`**（`O(1)` 返回就绪事件）
- **macOS / BSD**：**`kqueue`**（概念和 `epoll` 高度相似！完整 macOS 示例见 `exercises/14_kqueue_echo_macos.cpp`）
- **Windows**：**IOCP（完成端口）**（真正异步完成通知模型）
- 跨平台生产项目通常用 **`Boost.Asio`** 或 `libuv` 自动帮你选用当前系统最快的那一个！

**最小 Linux `epoll` 主循环骨架（完整回显服务器见 `exercises/13_epoll_echo_linux.cpp`）**：
```cpp
#include <sys/epoll.h>
#include <unistd.h>

int run_loop(int listen_fd) {
    int ep = epoll_create1(0);
    epoll_event ev{};
    ev.events = EPOLLIN; // LT 水平触发（新手稳妥）；高阶可配合非阻塞用 EPOLLET
    ev.data.fd = listen_fd;
    epoll_ctl(ep, EPOLL_CTL_ADD, listen_fd, &ev);

    epoll_event events[128];
    while (true) {
        int n = epoll_wait(ep, events, 128, -1); // 没事件时睡觉不占 CPU！
        for (int i = 0; i < n; ++i) {
            int fd = events[i].data.fd;
            // 若 fd == listen_fd 则 accept 并加入 ep；否则 recv/send 处理数据
            (void)fd;
        }
    }
    close(ep);
    return 0;
}
```

**新手常见坑**：
- 在 ET 模式下只调一次 `read()` 没读完剩下的数据，结果再也没触发通知、连接永远卡死！

**1 分钟小练习**：
面试高频必问：“`epoll` 为什么比 `select` 快？”试着用两个关键词答出（答：① 不用每次全量拷贝/轮询 fd 集合 ② 回调机制只返回就绪事件）。

---

#### 第 90 课：手写轻量 HTTP / RPC 网络服务器

**一句话看懂**：把你前面学的 **Socket + `epoll` + 非阻塞读写缓冲 + 定时器 + 第 88 课的线程池 + 异步日志** 全部拼装起来，你就拥有了一台真正扛得住高并发压测的 C++ 服务器！

**核心模块拆解**：
1. **TcpServer & Connection**：每个连接带 `input_buffer` / `output_buffer`（解决 TCP 粘包拆包！），并用 RAII 管理 `fd` 防泄漏。
2. **HTTP 状态机解析器**：安全解析请求行、Headers、`Content-Length`，防恶意超长请求撑爆内存。
3. **定时器（时间轮或小顶堆）**：自动踢掉长时间发呆的空闲连接。
4. **压力测试（`wrk` / `ab`）**：记录真实 QPS、P99 延迟、错误率与内存稳定性。

**新手常见坑**：
- **多线程同时操作同一个 `Connection` 导致崩溃（UAF）**：经典解法是把 `Connection` 用 `std::shared_ptr` 管起来，并在定时/回调里用 `std::weak_ptr` 先 `lock()` 检查它还活着没（`muduo` 核心技巧！）。

**1 分钟小练习**：
在 Linux 上用 `wrk -t4 -c200 -d10s http://127.0.0.1:8080/` 压测一下你写好的 echo 或 HTTP 服务，截图保存 QPS 和 P99 数据放进 README！

---

#### 第 91 课：后端上线生态（`Protobuf` / `gRPC`、Docker、MySQL + Redis 联调）

**一句话看懂**：写完代码只是半程，现代后端公司要求你的服务能**用 `gRPC` 跟其他语言服务高效聊天、接上 MySQL 和 Redis、最后装进 Docker 集装箱一键部署到任何服务器！**

**核心三件套**：
1. **Protobuf + gRPC**：定义 `.proto` 接口后自动生成高速二进制序列化和跨语言 RPC 调用（比如 C++ 推理服务直接给 Go/Java 网关调）。
2. **连接池**：别每次来请求都现连 MySQL！提前建好 10–20 条连接复用，响应快好几倍。
3. **Docker 容器化**：写一份 `Dockerfile` 把你的程序和依赖库打包成镜像，彻底告别“我电脑上好好的，线上咋跑不起来！”。

**服务端必备：信号处理与优雅退出（Graceful Shutdown）**：
线上发版或按 `Ctrl+C` 时，绝不能一刀切暴力中断正在写到一半的订单和日志！
```cpp
#include <csignal>
#include <iostream>

// 信号处理函数里只能改 volatile std::sig_atomic_t 标志位（不能调 cout / malloc / 加锁！）
volatile std::sig_atomic_t g_stop = 0;
void on_signal(int) { g_stop = 1; }

int main() {
    std::signal(SIGINT, on_signal);   // Ctrl+C（Windows/macOS/Linux 都支持）
#ifdef SIGTERM
    std::signal(SIGTERM, on_signal);  // Linux/macOS 的 kill 默认优雅停机信号
#endif
    while (!g_stop) {
        // 正常处理请求...
        break;
    }
    std::cout << "Cleaning up logs & connections, exiting cleanly...\n";
    return 0;
}
```
*(Windows 服务端关闭控制台事件还可用 `SetConsoleCtrlHandler`；Linux 里 `kill -9`（`SIGKILL`）无法捕获，所以发版必须先发 `SIGTERM` 等几秒收尾！)*

```dockerfile
# 简化版多阶段构建思路：先用带编译器的镜像编译，再只把成品拷进极小运行镜像
FROM ubuntu:26.04
COPY build/my_server /usr/local/bin/my_server
EXPOSE 8080
CMD ["/usr/local/bin/my_server"]
```

**新手常见坑**：
- 把几 GB 的编译工具链和源码全打进线上生产镜像——又大又增加安全攻击面，记得用**多阶段构建（Multi-stage build）**！

**1 分钟小练习**：
用一句话向新手解释 Docker 和虚拟机的最大区别（答：Docker 共享宿主机内核、启动只要毫秒到秒级、占用极轻）。

---

### 方向 B：嵌入式 / 物联网 / 车载 / 机器人

#### 第 92 课：硬件打交道基础与单片机（STM32）

**一句话看懂**：以前的代码只能印字到屏幕上，**嵌入式**让你的代码真的去点亮一盏 LED 灯、读出温度传感器、驱动机械臂转起来！

**名词小辞典**：
- **MCU（微控制器/单片机，如 STM32 / ESP32）**：把小 CPU、几百 KB 闪存、几十 KB 内存全压进一颗指甲盖大小的芯片。没操作系统（裸机）或只跑微型 RTOS。
- **GPIO / 中断 / 定时器 / ADC**：控制引脚高低电平 / 按钮按下瞬间打断主循环立刻响应 / 精准计时 / 把电压模拟量变成数字。
- **`volatile` 的真正主场**：硬件寄存器随时可能被芯片外部电路改写，必须加 `volatile` 告诉编译器“每次老老实实去读硬件，别瞎缓存优化！”。

**新手常见坑**：
- 在硬件板上滥用动态内存（`new`/`malloc`）、大递归、异常和重量级 STL——几十 KB 内存分分钟碎裂撑爆！嵌入式 C/C++ 常禁用异常/RTTI，优先静态分配固定大小数组。

**1 分钟小练习**：
买一块几十元的 STM32 或 ESP32 开发板（或者先用免费网页模拟器 **Wokwi**），写程序让板载 LED 每 500ms 闪烁一次。

---

#### 第 93 课：硬件对话协议与实时操作系统（RTOS）

**一句话看懂**：主芯片不能单打独斗，得靠**串口/总线协议**跟传感器、屏幕、汽车刹车模块“讲规范暗号”；而 **FreeRTOS** 确保紧急任务（比如踩刹车！）**准时准点绝不迟到！**

**高频协议速览**：
- **UART（串口）**：两根线发文字日志和调试最常用。
- **I2C**：两根线挂一堆慢速小传感器（温度、陀螺仪），靠设备地址区分。
- **SPI**：四根线速度飞快（接小屏幕、Flash 存储芯片）。
- **CAN 总线**：**汽车/车载电子绝对霸主**，抗干扰极强，多节点靠报文优先级仲裁。

**实时操作系统（RTOS）核心**：硬实时 = 晚 1 毫秒都可能出事故！重点掌握任务优先级抢占、信号量、消息队列、以及**避免在中断服务函数（ISR）里做耗时操作或阻塞等待**。

**新手常见坑**：
- 接 I2C/UART 忘了共地（GND 没连一起）或发送/接收（TX/RX）没交叉接——调试两小时结果是线插反了！

**1 分钟小练习**：
用一句话说清“为什么普通 Linux 不适合直接当汽车安全气囊控制系统的核心，而要用 RTOS？”（答：普通系统调度延迟不可严格保证。）

---

#### 第 94 课：嵌入式 Linux 与机器人（ROS2）入门

**一句话看懂**：智能摄像头、无人机、扫地机器人、自动驾驶域控制器往往跑着 **嵌入式 Linux**——在你的强力电脑上**交叉编译**出适合 ARM 芯片的程序再传上板子跑！

**核心 3 概念**：
1. **交叉编译（Cross-compilation）**：你的开发机是 `x86_64`，目标板子是 `ARM`，需用专用工具链（如 `aarch64-linux-gnu-g++` + CMake Toolchain 文件）替板子编代码。
2. **Linux 设备与驱动概念**：区分**应用层**（读写 `/dev/...`、控制业务逻辑）和**内核驱动层**（直接碰硬件寄存器，门槛更高）。
3. **ROS2（机器人操作系统中间件）**：把雷达、视觉、导航、轮子控制拆成一个个独立**节点（Node）**，靠**话题（Topic 发布/订阅）**和**服务（Service）**协作！

**新手常见坑**：
- 拿错平台编译的 `.so`/可执行文件扔进 ARM 板子，报 `Exec format error`——用 `file ./my_app` 一眼确认目标架构！

**1 分钟小练习**：
了解 ROS2 里最核心的两个通信模型：持续广播激光雷达数据适合用 **Topic** 还是 **Service**？（答：Topic！）

---

### 方向 C：客户端 / 桌面软件 / 音视频

#### 第 95 课：Qt 跨平台桌面界面开发

**一句话看懂**：写一份 C++ 界面代码就能同时在 Windows / macOS / Linux 上长出漂亮的窗口、按钮和列表——**Qt** 是 C++ 客户端界面的绝对王者！

**核心概念**：
- **信号与槽（Signals & Slots）**：Qt 最经典的松耦合联动机制（例如“按钮发出 `clicked` 信号 → 列表执行 `refresh` 槽函数”）。
- **对象树内存管理**：给子控件指定父窗口 `parent`，父窗口销毁时自动把所有子控件一并删掉（和现代 C++ RAII 思路相通！）。
- **界面绝不卡死铁律**：**主线程（UI 线程）只管画界面响应点击！** 任何网络请求、大文件扫描、视频解码全丢进工作线程，干完活再发信号通知界面更新。

**新手常见坑**：
- 在后台线程里直接改 `QLabel::setText()` 或 `QWidget`——轻则花屏乱码，重则随机闪退！必须靠信号槽投递回主线程。

**1 分钟小练习**：
想一想：点击“下载大文件”按钮后窗口变成“未响应”转圈，最可能违反了哪条铁律？（答：把耗时下载直接放在 UI 主线程执行了。）

---

#### 第 96 课：Windows / macOS 原生开发、崩溃 dump 与打包发布

**一句话看懂**：软件跑在自己开发机上没用，得打包成普通用户双击就能装的安装包，而且**万一在用户电脑上闪退了，你还能靠崩溃报告隔空破案！**

**职场实战 3 件事**：
1. **平台接口直觉**：Windows API（进程、注册表、句柄 `HANDLE`、Win32 窗口、UTF-16 宽字符）、动态库加载。
2. **崩溃收集（Crash Dump）**：线上用户软件闪退，集成 **Breakpad / Crashpad**（或 Windows `.dmp` / Linux `core dump`）+ 保存对应版本的**符号文件（`.pdb` / debuginfo）**，瞬间定位到用户当时崩在哪一行代码！
3. **打包与签名**：Windows 常用 Inno Setup / NSIS / WiX；别忘把依赖的 Qt/CRT 运行库打包全，并注意发布版代码签名防杀毒软件误报。

**新手常见坑**：
- 发版时把 `.pdb`（调试符号表）顺手删了！结果收到用户发回来的 `.dmp` 崩溃文件，打开只能看到一堆看不懂的十六进制地址！**每个正式发版的符号表必须归档留存！**

**1 分钟小练习**：
记住这个排查铁律：**“.dmp 文件” + “完全同一次编译产出的 .pdb 符号表” = 精确还原崩溃现场代码行！**

---

#### 第 97 课：音视频基础（FFmpeg、WebRTC 与音画同步）

**一句话看懂**：1 分钟无压缩高清视频要占好几个 GB，看视频直播/打视频电话全靠 **FFmpeg（解码/转码/封装瑞士军刀）** 和 **WebRTC（超低延迟实时通话）**！

**必须懂的 5 个入门概念**：
1. **封装格式（Container，如 `.mp4` / `.mkv` / `.flv`）**：像装视频流、音频流、字幕流的“包装盒”。
2. **编码标准（Codec，如 H.264 / H.265 / AV1、AAC / Opus）**：真正把画面和声音大幅压缩变小的算法。
3. **关键帧（I 帧）、预测帧（P 帧）、双向帧（B 帧）**：I 帧是完整照片（拖动进度条靠它），P/B 帧只存“和前后帧哪里动了”。
4. **音视频常见像素/采样格式**：视频常用 `YUV`（人眼对亮度比颜色更敏感），音频常用 `PCM`（采样率如 48kHz）。
5. **音画同步**：给每帧打上展示时间戳 **PTS**，最常用**“以音频时钟为准”**（因为人耳对声音卡顿/变调远比人眼对跳帧敏感！）。

**新手常见坑**：
- 刚用 FFmpeg 时直接硬抄几百行旧版 `avcodec_decode_video2`（早就废弃了！）——认准新版 `avcodec_send_packet` / `avcodec_receive_frame` API，且严防 `AVPacket` / `AVFrame` 忘释放导致疯狂泄漏！

**1 分钟小练习**：
把 `.mp4` 里的音频单独抽出来（`ffmpeg -i input.mp4 -vn out.aac`），感受一下“拆包装盒”的概念！

---

### 方向 D：游戏开发 / 图形学

#### 第 98 课：游戏与 3D 必须会的一点数学

**一句话看懂**：别被高数吓跑！游戏和 3D 渲染每天用的数学其实很有画面感：**向量**管“朝哪边走多远”，**矩阵**管“旋转缩放搬家”，**点乘/叉乘**管“敌人在我前面还是背后、光线怎么反射”。

**超实用 4 招**：
1. **向量与归一化**：把速度/朝向向量拉回长度为 1（单位向量），防斜着走比直着走快 $\sqrt{2}$ 倍！
2. **点乘（Dot Product）**：判断两个方向夹角——`> 0` 在前面，`== 0` 垂直，`< 0` 在背后！（潜行游戏判视野超常用！）
3. **叉乘（Cross Product）**：在 3D 里求出同时垂直于两个方向的法线（算表面朝向、光照）。
4. **MVP 变换矩阵**：把物体一步步从自身坐标系（Model）→ 世界（World/View）→ 压成屏幕 2D 画面（Projection）。（旋转防万向节锁还要认识**四元数 Quaternion**！）

**新手常见坑**：
- 忘了**帧率无关移动**：写 `pos += speed;` 在 144Hz 电脑上比 60Hz 快两倍多！永远乘以本帧耗时：`pos += speed * delta_time;`。

**1 分钟小练习**：
玩家朝向向量 `(0, 1)`，敌人在相对位置 `(0, -3)`，算一下点乘结果是正还是负？他在玩家前面还是背后？（答：`-3 < 0`，在背后！）

---

#### 第 99 课：图形渲染入门（OpenGL / Vulkan / DirectX 与着色器）

**一句话看懂**：不管游戏画面多逼真，拆到最底层都是**成千上万个小三角形**——显卡（GPU）靠你写的小程序 **着色器（Shader）** 并行算出每个像素最后该涂什么颜色！

**渲染流水线极简版**：
`CPU 传顶点数据 -> 顶点着色器 (算出三角形在哪) -> 光栅化 (铺成屏幕小格子) -> 片元/像素着色器 (算光照贴图颜色) -> 深度测试 (近的挡远的) -> 屏幕！`

**三大 API 怎么选？**
- **OpenGL**：历史久、概念最简单，**新手入门画第一个三角形强烈首选**（推荐免费神站 `learnopengl.com`！）。
- **Vulkan / DirectX 12**：现代高性能底层 API，可控性强、更贴近大厂要求，但画一个三角形要写约 1000 行代码——**等 OpenGL 入门后再学！**

**新手常见坑**：
- 一上来就强啃 Vulkan，写了一星期还黑屏直接劝退。**先用 OpenGL 花 2 天画出彩色旋转立方体，成就感爆棚！**

**1 分钟小练习**：
解释一下为什么显卡（GPU）比 CPU 适合画 1080p/4K 画面？（答：画面有几百万像素同时独立计算，GPU 有成千上万个简单小核心专门干大规模并行！）

---

#### 第 100 课：主流游戏引擎实战（Unreal Engine C++）

**一句话看懂**：现代商业游戏一般不会从零造引擎，**Unreal Engine（虚幻引擎）**是 3A 与 C++ 游戏岗最核心的生产工具，它用**蓝图（可视化连线）+ C++（高性能核心逻辑）**双剑合璧！

**UE C++ 与普通 C++ 的 3 大不同**：
1. **自带反射与垃圾回收（GC）**：对象多继承自 `UObject` / `AActor`，用 `UCLASS()`、`UPROPERTY()`、`UFUNCTION()` 宏标出来，让编辑器和蓝图认识它。**（`UObject` 指针要加 `UPROPERTY()` 防止被 GC 误回收！）**
2. **自带容器和字符串**：常用 `TArray`、`TMap`、`FString`、`FVector`，而不是直接满屏 `std::vector`。
3. **Tick 与事件驱动**：尽量少在每帧 `Tick` 里塞重活，优先用定时器、碰撞事件、委托（Delegate）驱动。

**新手常见坑**：
- 对 `AActor` / `UObject` 手动写 `delete` 或塞进 `std::unique_ptr`——会跟引擎自己的 GC/生命周期管理正面撞车崩溃！

**1 分钟小练习**：
思考一下：在 UE 里，为什么通常把“复杂高频计算和核心架构”放 C++，把“美术调整、UI 表现和快速原型”放蓝图？（答：兼顾运行性能和策划/美术迭代速度！）

---

### 方向 E：底层基建 / 数据库 / AI 推理部署 / 高频交易

#### 第 101 课：存储引擎与分布式共识直觉（WAL、LSM 树、Raft）

**一句话看懂**：写数据库或分布式系统，核心就问两件事——**“突然断电怎么不丢刚存的数据？”（WAL）**和**“一台机器挂了，其他几台怎么听谁的？”（Raft 共识）**。

**3 大核心思想**：
1. **WAL（预写日志，Write-Ahead Logging）**：真去改复杂的磁盘树结构前，先飞快地把“我要改什么”顺手追加到日志末尾并落盘——就算立刻断电，重启后照着日志重放一遍就能完整恢复！
2. **LSM 树（RocksDB / LevelDB 核心）**：把磁盘随机写变成超快的**内存暂存（MemTable）+ 顺序追加落盘（SSTable）+ 后台合并压缩（Compaction）**，写吞吐量极其凶猛！
3. **Raft 共识直觉**：多台服务器选一个“老大（Leader）”，所有写操作先经老大发给小弟，**超过半数（Quorum）点头落盘才算成功！** 老大死机了，小弟超时自动重新竞选新老大。

**新手常见坑**：
- 低估网络分区的诡异：现实中“对方不回消息”既可能是它死了，也可能是网线抖动它还活着（**脑裂**隐患），绝不能拍脑袋假设！

**1 分钟小练习**：
3 台服务器组成的 Raft 集群，最多允许挂掉几台还能正常写入？（答：1 台，因为还剩 2 台超过半数 3/2。）如果 5 台呢？（答：2 台。）

---

#### 第 102 课：极致性能压榨（SIMD、无锁队列与汇编视角）

**一句话看懂**：普通代码一次加 1 个数，**SIMD** 让 CPU 一条指令一口气同时加 **8 个/16 个数**；而高频交易甚至会为了省下 50 纳秒锁开销去研究无锁队列和汇编指令！

**高阶工具与视角**：
1. **SIMD（单指令多数据，如 x86 AVX2 / ARM NEON）**：音视频处理、AI 矩阵乘、向量数据库、解析 JSON（`simdjson`）能瞬间提速 4–16 倍！很多时候编译器在 `-O3` 下就能**自动向量化**，但必须写连续无依赖的干净循环。
2. **无锁队列直觉（SPSC Ring Buffer）**：**单生产者-单消费者环形缓冲区**——用两个 `std::atomic` 索引（`head` / `tail`）配合 `acquire/release` 内存序，完全不加 `mutex`，延迟稳到几十纳秒！
3. **看懂关键汇编（Compiler Explorer：`godbolt.org`）**：粘贴几行 C++ 实时对比生成的汇编，看看有没有多余拷贝、分支跳转或没内联。

**新手常见坑**：
- 刚学几天就盲目去手写复杂 MPMC（多生产者多消费者）无锁数据结构——**连资深专家都极易写出 ABA 问题或隐藏内存序 Bug**！先用 `mutex` / 现成经过验证的库，真有极致热点再考虑 SPSC。

**1 分钟小练习**：
打开网页 `godbolt.org`，输入 `int add(int a, int b) { return a + b; }`，开启 `-O2`，感受一下现代编译器生成的汇编有多精炼！

---

#### 第 103 课：AI 模型推理部署与显卡计算（ONNX / TensorRT / CUDA 概览）

**一句话看懂**：研究员通常用 Python 训练 AI 大模型，但真把它部署到工厂摄像头、自动驾驶汽车、手机或海量并发服务器上，**靠的是 C++ 工程师把它跑得又快又省显存！**

**核心链路全景**：
1. **模型格式导出**：PyTorch/TensorFlow 模型 → 导出成通用中间图纸 **ONNX**。
2. **推理引擎加速**：**ONNX Runtime**（跨平台通用）、**TensorRT**（NVIDIA 显卡最强）、**ncnn / MNN / llama.cpp**（端侧/CPU/手机轻量神库！）。
3. **常见提速手段**：**量化**（把 32 位小数压成 INT8/FP16，显存减半、速度快几倍）、算子融合、KV Cache、批处理（Batching）。
4. **CUDA 编程直觉**：写一个 `<<<blocks, threads>>>` 的“核函数”，让显卡上几千个线程同时算矩阵乘法；记住**最常见瓶颈往往是“CPU ↔ GPU 来回搬运数据太慢”**！

**新手常见坑**：
- 误以为 AI 部署岗要求你会推导出神经网络反向传播论文——其实多数 C++ 推理岗更看重**系统性能、内存/显存调度、多线程流水线、算子优化和工程落地**！

**1 分钟小练习**：
去 GitHub 看一眼 `ggml-org/llama.cpp` 的 README，感受一下纯 C/C++ 在 AI 时代为什么反而越来越吃香！

## 阶段 11：作品打磨、求职通关与入职落地（第 104–108 课）

> **阶段目标**：把你学到的所有本事打包成面试官眼前一亮、问不倒、愿意发 Offer 的求职竞争力，并顺利度过入职头 90 天！

---

### 第 104 课：打磨 2 个镇场子的求职项目

**一句话看懂**：简历上的项目**宁精勿多**——与其放 5 个“贪吃蛇、图书管理、计算器”，不如拿出 **2 个能展示深度、配齐测试和数据的硬核作品**！

**黄金项目组合公式**：
- **项目 1（通用底层功力）**：第 88 课的 **线程池 + 双缓冲异步日志库**（证明你会现代 C++、并发、RAII、CMake、单测、ASan/TSan、Benchmark）。
- **项目 2（贴近目标方向）**：从阶段 10 选的方向做出 1 个贴合岗位真实场景的项目（例如：`epoll` 高并发 HTTP/RPC 服务器 / Qt 多线程实用工具 + SQLite / STM32+FreeRTOS 采集上报系统 / OpenGL 或 UE 可玩原型）。

**每个 GitHub 项目必须配齐的“门面 5 件套”**：
1. 清晰的 `README.md`（一句话介绍、解决什么问题、技术栈、怎么一键编译运行）。
2. 一张**架构流程图**（让人 10 秒看懂模块关系）。
3. **量化压测/对比数据**（例如：“开启双缓冲后日志吞吐从 X 万条/秒提升至 Y 万条/秒，P99 延迟下降 Z%”）。
4. **单元测试绿勾 CI + Sanitizer 无报错记录**。
5. 一段“**遇到的难点与排查过程**”（面试官最爱问这句！）。

**新手常见坑**：
- 照着网上视频一字不差敲完就挂简历，连核心类的析构顺序和参数为啥这么设都答不上来——**哪怕只加 1 个自己设计的新功能、自己跑通一次压测并修掉一个真实 Bug，项目就真正变成你的了！**

**1 分钟小练习**：
把你目前最满意的小项目传上 GitHub，检查它有没有 `.gitignore`（别把 `build/` 传上去！）和简洁清晰的 `README.md`。

---

### 第 105 课：把简历写到面试官愿意点开 & 现实投递策略

**一句话看懂**：招聘官看一份简历平均只有 **10–20 秒**；用 **STAR 法则 + 真实数字** 直击岗位关键词，并且选对最适合你背景的赛道投递！

**简历高分写法对比**：
- ❌ **弱写法**：“使用 C++ 编写了一个日志库和服务器，用到了多线程、智能指针和 `epoll`。”
- ✅ **强写法**：“基于 C++20 实现多线程异步双缓冲日志库，通过前后端缓冲交换将业务线程写日志阻塞降至微秒级；在 4 核 Linux 环境使用 Google Benchmark 压测吞吐达 **XX 万条/秒**；接入 GoogleTest 与 GitHub Actions CI，通过 ASan/TSan 压力测试 **0 泄漏、0 数据竞争**。”

**诚实的投递策略（课程之外但极其关键！）**：
1. **校招 vs 社招差别很大**：C++ 大厂核心后台对校招/科班学历偏好明显；如果是零基础转行走社招，**中小技术公司、嵌入式/工控/车载、桌面客户端（Qt）、音视频、C++ 方向测试开发**往往比大厂核心后台更容易拿到第一份入场券——**先上车攒 1–2 年实战经验，后面路就宽很多！**
2. **需求拆解与提问软实力**：上班没有选择题，常见一句模糊需求（如“加个导出功能”）。先问清边界（最大多少条？失败咋办？格式要求？），写简短设计方案确认后再敲代码。向同事提问记住**三件套**：我想做什么 + 完整报错原文 + 我已经试过哪些排查。

**新手常见坑**：
- 技能栏乱写“**精通** C++、精通 Linux、精通数据库”——面试官会按资深专家标准往死里问！请老实写“**熟悉 / 掌握 / 了解**”，写上去的每一行都要经得起追问！

**1 分钟小练习**：
对照 3 个真实的招聘 JD（岗位描述），圈出出现频率最高的 5 个技能词，核对你的简历和项目有没有准确呼应它们。

---

### 第 106 课：攻克面试三件套（算法 + 原理 + 项目深挖）

**一句话看懂**：C++ 技术面试翻来覆去就是 3 关：**① 手撕算法写得对 ② 底层原理讲得透 ③ 项目细节经得起连环 5 问！**

**高频核心问题自测清单（能用自己的话流畅讲清就稳了！）**：
- **C++ 基础与现代特性**：指针 vs 引用？`unique_ptr`/`shared_ptr`/`weak_ptr` 原理及循环引用？虚表和虚析构？移动语义与 `std::move`？`vector` 扩容机制与迭代器失效？`map` vs `unordered_map` 底层？`static` / `const` / `volatile`？内存对齐与常见 UB？
- **操作系统**：进程 vs 线程 vs 协程？虚拟内存与分页？用户态/内核态切换？死锁四个条件怎么防？`epoll` 为什么比 `select` 快、LT vs ET？
- **计算机网络**：三次握手/四次挥手/`TIME_WAIT`？TCP 可靠传输、流量 vs 拥塞控制？粘包拆包怎么解？从输入网址到网页显示经历了什么？
- **数据库**：MySQL B+ 树索引为什么快、事务隔离级别？Redis 为什么快、穿透/击穿/雪崩怎么防？
- **项目连环追问模板**：*你遇到什么问题 → 你选了什么方案 → **为什么不选另一个方案？** → 如果流量暴增 10 倍，哪里会先崩？*

**新手常见坑**：
- 死背网上“八股文”却不理解原理，面试官稍微换个角度问“如果在你的项目里……”立刻卡壳！**把每个知识点都联系到自己写过的某段代码上，记忆最牢！**

**1 分钟小练习**：
对着镜子或录音机，假装面前坐着面试官，用 2 分钟流畅讲一遍你最得意的一个项目和它遇到的最难 Bug。

---

### 第 107 课：系统设计与线上故障排查场景题

**一句话看懂**：面试最后常丢来一道开放题：“**线上服务半夜突然炸了 / CPU 飙到 100% / 内存一直在涨，你怎么查？**”——别慌，按一套冷静有序的排查 SOP 回答就能拿高分！

**4 大经典故障排查 SOP**：
1. **CPU 飙到 100%**：`top` 找最高进程 PID → `top -Hp <PID>` 找最高线程 TID → `perf top` 或 `printf "%x\n" <TID>` 后用 `gdb`/`pstack` 看该线程此刻卡在哪个函数循环！
2. **内存一直在涨（怀疑泄漏）**：看 `RSS` 趋势 → 测试环境复现挂 **ASan / LeakSanitizer / Valgrind / jemalloc heap profile** 抓哪一行不断分配没释放；同时检查容器/缓存是不是忘了设上限或淘汰策略！
3. **程序半夜突然崩溃（Crash）**：打开核心转储 **`ulimit -c unlimited`** 留住崩溃现场快照 **`core dump`** → `gdb ./app core` → 敲 **`bt`**（backtrace）瞬间打印崩溃时的完整函数调用栈！
4. **服务变慢 / 接口超时**：查监控 P99 和依赖（是不是数据库慢查询？Redis 抖动？磁盘打满 `df -h`？锁竞争严重？`strace` 看卡在哪个系统调用？）。

> **线上止血永远第一！** 影响大量用户时，**先灰度回滚 / 重启 / 限流保命**，留好现场日志和 `core dump`，**事后再慢慢查根本原因**并写复盘文档防再犯！

**新手常见坑**：
- 线上都崩得用户骂娘了还在原地慢悠悠加日志调试——记住顺序：**先止血恢复业务，再查根因！**

**1 分钟小练习**：
背下这三个救命组合：`gdb ./app core` + `bt`、`top -Hp <PID>`、`ulimit -c unlimited`。

---

### 第 108 课：模拟面试、入职头 90 天指南与迈向“精通”

**一句话看懂**：拿到第一份 Offer 只是新起点！头 90 天做到**“能独立看懂老代码、稳妥提干净的小 PR、不乱改别人没让你动的地方”**，你就稳稳在 C++ 行业扎下根了！

**入职头 90 天生存法则**：
- **第 1–30 天（能跑起来、听懂行话）**：把项目在本地顺利编译跑通、跑完单测；记下团队的编码规范、分支流程和发布方式；从修小 Bug、补小测试开始熟悉代码。
- **第 31–60 天（小步交付）**：独立完成小需求；提交 PR 前自己先过一遍 `diff`、跑好单测和 ASan；虚心把同事 Code Review 意见变成下次的肌肉记忆。
- **第 61–90 天（开始理解系统全貌）**：画得出自己负责模块和上下游的交互图，能独立排查常见测试/线上问题，敢在技术讨论里说出有依据的想法。

**真正的“精通”怎么继续走？**
1. **读经典硬书**：《Effective Modern C++》、《C++ Concurrency in Action》、《深入理解计算机系统（CSAPP）》。
2. **参与小而真实的开源贡献**：先从修文档错别字、补一个边界单元测试开始，体验顶级开源社区的 Code Review。
3. **养成“写技术笔记和复盘”的习惯**：每解决一个折腾超过半天的难题，记下现象、根因、解法——2 年后回头看，你已经是最靠谱的资深 C++ 工程师了！

> **接下来请善用文末 8 大实战附录（附录 A–H）**：高清图解、6 份面试必考完整源码、108 课练习参考答案、106 行（150+ 词）名词与报错词典、50 道高频面试题双版本答案库、双轨周计划表、一页三平台速查小抄，以及 Windows / macOS / Linux 环境搭建完全指南！

---

## 附录 A：10 张核心概念高清矢量图解

> 在离线网页版 `cpp_full_course.html` 中，下面 10 张图会自动渲染为适配深浅色主题的高清矢量图（SVG）；在纯 Markdown 阅读器中也附有一句话文字导读。

### 图 A1：108 课全路径学习地图
```text
阶段1 破冰(1-6) -> 阶段2 语法(7-16) -> 阶段3 工具/AI(17-22) -> 阶段4 内存对象(23-32)
-> 阶段5 工程/STL(33-42) -> 阶段6 算法/ACM(43-53) -> 阶段7 四大件/排障(54-66)
-> 阶段8 现代C++/并发/安全(67-78) -> 阶段9 底层/调优/质量(79-88)
-> 阶段10 五大就业方向五选一(89-103) -> 阶段11 作品/简历/求职(104-108)
```
<!-- SVG_DIAGRAM:roadmap -->

### 图 A2：内存布局——栈区（Stack） vs 堆区（Heap）
> 低地址放代码段、全局/静态数据，往上长的是**堆区**（手动/智能指针申请），高地址往下长的是**栈区**（局部变量，出大括号自动清空）。
<!-- SVG_DIAGRAM:memory_layout -->

### 图 A3：引用（外号） vs 指针（门牌号纸条） vs 空/悬空指针
> `int& r = hp;` 与 `hp` 指同一个格子；`int* p = &hp;` 自己独立占一格存着 `hp` 的地址 `0x1004`；`nullptr` 不指任何有效格子。
<!-- SVG_DIAGRAM:ref_vs_ptr -->

### 图 A4：编译与链接 4 步流水线
> `.cpp/.h` → **预处理** → **编译** → **汇编**（`.o`/`.obj`）→ **链接**（拼入 `.a`/`.lib` 静态库或记录 `.so`/`.dylib`/`.dll` 动态库）→ 可执行程序。
<!-- SVG_DIAGRAM:build_pipeline -->

### 图 A5：虚指针（`vptr`）与虚表（`vtable`）动态分派
> `Circle` 与 `Rect` 对象头部各自藏着 `vptr`，指向各自类的 `vtable`；调用 `shape->area()` 时查表跳到真实实现。
<!-- SVG_DIAGRAM:vtable -->

### 图 A6：Git 分支（Branch）、提交（Commit）与合并（Merge）
> `main` 主线保持稳妥；开 `feat/todo` 平行分身独立实验并提交，测试通过后再稳稳合并回 `main`。
<!-- SVG_DIAGRAM:git_flow -->

### 图 A7：TCP 三次握手与四次挥手时序图
> 建连：SYN → SYN+ACK → ACK；断连：FIN → ACK（半关闭）→ FIN → ACK（主动方等 `TIME_WAIT`）。
<!-- SVG_DIAGRAM:tcp_handshake -->

### 图 A8：`select` / `poll` vs `epoll`（附 macOS `kqueue` / Windows `IOCP`）
> `select/poll` 每次把所有连接全量搬进内核扫描一遍；`epoll` 只靠事件回调交出**真正有消息的那几个连接**。
<!-- SVG_DIAGRAM:epoll_vs_select -->

### 图 A9：MySQL B+ 树索引结构
> 非叶子节点只存路标（索引键），所有真实数据/指针都落在底层叶子节点，且叶子节点双向连成有序链表，范围查询飞快。
<!-- SVG_DIAGRAM:bplus_tree -->

### 图 A10：双缓冲异步日志（Double Buffering）
> 业务线程只把日志飞快塞进前端 `bufA`（几乎不卡顿）；写满或定时后与后端 `bufB` 瞬时交换指针，由后台线程批量刷入硬盘。
<!-- SVG_DIAGRAM:double_buffer -->

---

## 附录 B：面试必考 6 份完整手写源码（带逐行注释）

> 下面 6 份源码均已同步放入独立工程 **`exercises/`** 目录（使用 C++20，兼容 Windows MSVC / macOS Clang / Linux GCC），可直接用 CMake 一键编译运行自测！

### B1：五法则完整类 `MyString` + `copy-and-swap` 惯用法（`exercises/05_mystring_rule5.cpp`）

```cpp
#include <cassert>
#include <cstddef>
#include <cstring>
#include <iostream>
#include <utility>

class MyString {
public:
    // 1. 普通构造
    explicit MyString(const char* s = "")
        : len_{s ? std::strlen(s) : 0},
          data_{new char[len_ + 1]} {
        if (s && len_ > 0) std::memcpy(data_, s, len_);
        data_[len_] = '\0';
    }

    // 2. 析构函数（Rule of 5 第 1 项）
    ~MyString() { delete[] data_; }

    // 3. 拷贝构造函数：深拷贝（第 2 项）
    MyString(const MyString& other)
        : len_{other.len_},
          data_{new char[len_ + 1]} {
        std::memcpy(data_, other.data_, len_ + 1);
    }

    // 4. 移动构造函数：偷走指针，置空对方，务必标 noexcept！（第 3 项）
    MyString(MyString&& other) noexcept
        : len_{std::exchange(other.len_, 0)},
          data_{std::exchange(other.data_, nullptr)} {}

    // 5. 统一赋值运算符：copy-and-swap 惯用法（同时优雅搞定拷贝赋值和移动赋值！第 4、5 项）
    //    - 传入左值 -> 调用拷贝构造造出临时副本 other
    //    - 传入右值 -> 调用移动构造造出临时副本 other
    //    - 交换内部成员 -> 旧内存由 other 离开函数时自动释放，天然防自赋值、强异常安全！
    MyString& operator=(MyString other) noexcept {
        swap(other);
        return *this;
    }

    void swap(MyString& other) noexcept {
        std::swap(len_, other.len_);
        std::swap(data_, other.data_);
    }

    const char* c_str() const noexcept { return data_ ? data_ : ""; }
    std::size_t size() const noexcept { return len_; }

private:
    std::size_t len_{0};
    char* data_{nullptr};
};

int main() {
    MyString a{"hello"};
    MyString b{a};                  // 深拷贝
    MyString c{"world"};
    c = a;                          // copy-and-swap 拷贝赋值
    MyString d{std::move(b)};       // 移动构造（b 变为空安全态）
    MyString e;
    e = std::move(c);               // copy-and-swap 移动赋值

    assert(std::strcmp(a.c_str(), "hello") == 0);
    assert(std::strcmp(d.c_str(), "hello") == 0);
    assert(std::strcmp(e.c_str(), "hello") == 0);
    assert(b.size() == 0);
    std::cout << "MyString Rule-of-5 tests passed!\n";
    return 0;
}
```

### B2：简化版 `SimpleSharedPtr<T>`（引用计数控制块，`exercises/06_simple_shared_ptr.cpp`）

```cpp
#include <atomic>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <utility>

template <typename T>
class SimpleSharedPtr {
public:
    explicit SimpleSharedPtr(T* raw = nullptr)
        : ptr_{raw},
          ref_count_{raw ? new std::atomic<std::size_t>{1} : nullptr} {}

    ~SimpleSharedPtr() { release(); }

    SimpleSharedPtr(const SimpleSharedPtr& other) noexcept
        : ptr_{other.ptr_}, ref_count_{other.ref_count_} {
        if (ref_count_) ref_count_->fetch_add(1, std::memory_order_relaxed);
    }

    SimpleSharedPtr(SimpleSharedPtr&& other) noexcept
        : ptr_{std::exchange(other.ptr_, nullptr)},
          ref_count_{std::exchange(other.ref_count_, nullptr)} {}

    SimpleSharedPtr& operator=(SimpleSharedPtr other) noexcept {
        swap(other);
        return *this;
    }

    void swap(SimpleSharedPtr& other) noexcept {
        std::swap(ptr_, other.ptr_);
        std::swap(ref_count_, other.ref_count_);
    }

    std::size_t use_count() const noexcept {
        return ref_count_ ? ref_count_->load(std::memory_order_acquire) : 0;
    }

    T* get() const noexcept { return ptr_; }
    T& operator*() const noexcept { return *ptr_; }
    T* operator->() const noexcept { return ptr_; }
    explicit operator bool() const noexcept { return ptr_ != nullptr; }

private:
    void release() noexcept {
        if (ref_count_ && ref_count_->fetch_sub(1, std::memory_order_acq_rel) == 1) {
            delete ptr_;
            delete ref_count_;
        }
        ptr_ = nullptr;
        ref_count_ = nullptr;
    }

    T* ptr_{nullptr};
    std::atomic<std::size_t>* ref_count_{nullptr};
};

struct Tracker {
    static inline int alive = 0;
    int id;
    explicit Tracker(int i) : id{i} { ++alive; }
    ~Tracker() { --alive; }
};

int main() {
    {
        SimpleSharedPtr<Tracker> p1{new Tracker{7}};
        assert(p1.use_count() == 1 && Tracker::alive == 1);
        {
            SimpleSharedPtr<Tracker> p2 = p1;
            assert(p1.use_count() == 2 && p2->id == 7);
            SimpleSharedPtr<Tracker> p3 = std::move(p2);
            assert(p1.use_count() == 2 && !p2 && p3.use_count() == 2);
        }
        assert(p1.use_count() == 1 && Tracker::alive == 1);
    }
    assert(Tracker::alive == 0);
    std::cout << "SimpleSharedPtr tests passed!\n";
    return 0;
}
```
> **面试追问加分点**：真实 `std::shared_ptr` 用 `std::make_shared<T>(...)` 时会把**控制块和对象合并在一次堆分配里**，更省缓存！另外真实控制块还维护一个 `weak_count` 来支撑 `weak_ptr`。

### B3：LRU 缓存（`unordered_map` + `std::list::splice`，$O(1)$ 大厂 Top 5！`exercises/07_lru_cache.cpp`）

```cpp
#include <cassert>
#include <cstddef>
#include <iostream>
#include <list>
#include <unordered_map>
#include <utility>

class LRUCache {
public:
    explicit LRUCache(std::size_t capacity) : cap_{capacity} {}

    int get(int key) {
        auto it = map_.find(key);
        if (it == map_.end()) return -1;
        // O(1) 把命中的节点挪到链表头部（表示“最近刚刚用过”）
        items_.splice(items_.begin(), items_, it->second);
        return it->second->second;
    }

    void put(int key, int value) {
        if (cap_ == 0) return;
        if (auto it = map_.find(key); it != map_.end()) {
            it->second->second = value;
            items_.splice(items_.begin(), items_, it->second);
            return;
        }
        if (items_.size() == cap_) {
            // 容量满了，淘汰链表尾部最久未使用的元素
            int old_key = items_.back().first;
            map_.erase(old_key);
            items_.pop_back();
        }
        items_.emplace_front(key, value);
        map_[key] = items_.begin();
    }

private:
    using Node = std::pair<int, int>;
    std::size_t cap_;
    std::list<Node> items_; // 头部最新，尾部最旧
    std::unordered_map<int, std::list<Node>::iterator> map_;
};

int main() {
    LRUCache cache{2};
    cache.put(1, 10);
    cache.put(2, 20);
    assert(cache.get(1) == 10);  // 1 变成最新
    cache.put(3, 30);            // 淘汰 2！
    assert(cache.get(2) == -1);
    assert(cache.get(3) == 30);
    std::cout << "LRUCache tests passed!\n";
    return 0;
}
```

### B4：完整可运行跨平台线程池 `ThreadPool`（`exercises/08_thread_pool.cpp`）

```cpp
#include <cassert>
#include <condition_variable>
#include <cstddef>
#include <functional>
#include <future>
#include <iostream>
#include <memory>
#include <mutex>
#include <queue>
#include <stdexcept>
#include <thread>
#include <type_traits>
#include <utility>
#include <vector>

class ThreadPool {
public:
    explicit ThreadPool(std::size_t num_threads = std::thread::hardware_concurrency()) {
        if (num_threads == 0) num_threads = 2;
        workers_.reserve(num_threads);
        for (std::size_t i = 0; i < num_threads; ++i) {
            workers_.emplace_back([this]() {
                while (true) {
                    std::function<void()> task;
                    {
                        std::unique_lock<std::mutex> lock(mtx_);
                        cv_.wait(lock, [this]() { return stop_ || !tasks_.empty(); });
                        if (stop_ && tasks_.empty()) return; // 干完存量任务再优雅退出！
                        task = std::move(tasks_.front());
                        tasks_.pop();
                    }
                    task(); // 解锁后执行任务，避免堵住其他线程！
                }
            });
        }
    }

    ~ThreadPool() {
        {
            std::lock_guard<std::mutex> lock(mtx_);
            stop_ = true;
        }
        cv_.notify_all();
        for (auto& t : workers_) {
            if (t.joinable()) t.join();
        }
    }

    ThreadPool(const ThreadPool&) = delete;
    ThreadPool& operator=(const ThreadPool&) = delete;

    template <typename F, typename... Args>
    auto submit(F&& f, Args&&... args)
        -> std::future<std::invoke_result_t<F, Args...>> {
        using Ret = std::invoke_result_t<F, Args...>;
        auto pkg = std::make_shared<std::packaged_task<Ret()>>(
            std::bind(std::forward<F>(f), std::forward<Args>(args)...));
        std::future<Ret> fut = pkg->get_future();
        {
            std::lock_guard<std::mutex> lock(mtx_);
            if (stop_) throw std::runtime_error("ThreadPool already stopped");
            tasks_.emplace([pkg]() { (*pkg)(); });
        }
        cv_.notify_one();
        return fut;
    }

private:
    std::vector<std::thread> workers_;
    std::queue<std::function<void()>> tasks_;
    std::mutex mtx_;
    std::condition_variable cv_;
    bool stop_{false};
};

int main() {
    ThreadPool pool{4};
    std::vector<std::future<int>> results;
    for (int i = 1; i <= 10; ++i) {
        results.push_back(pool.submit([](int x) { return x * x; }, i));
    }
    int sum = 0;
    for (auto& f : results) sum += f.get();
    assert(sum == 385);
    std::cout << "ThreadPool passed! sum of squares 1..10 = " << sum << '\n';
    return 0;
}
```

### B5：跨平台双缓冲异步日志库 `AsyncLogger`（`exercises/09_async_logger.cpp`）

```cpp
#include <chrono>
#include <condition_variable>
#include <cstddef>
#include <ctime>
#include <fstream>
#include <iostream>
#include <mutex>
#include <sstream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <thread>
#include <utility>
#include <vector>

class AsyncLogger {
public:
    enum class Level { Debug, Info, Warn, Error };

    explicit AsyncLogger(const std::string& filepath, std::size_t flush_batch = 100)
        : out_{filepath, std::ios::app}, flush_batch_{flush_batch} {
        if (!out_) throw std::runtime_error("Cannot open log file: " + filepath);
        writer_ = std::thread([this]() { background_loop(); });
    }

    ~AsyncLogger() {
        {
            std::lock_guard<std::mutex> lock(mtx_);
            stop_ = true;
        }
        cv_.notify_one();
        if (writer_.joinable()) writer_.join();
        out_.flush();
    }

    AsyncLogger(const AsyncLogger&) = delete;
    AsyncLogger& operator=(const AsyncLogger&) = delete;

    void log(Level lv, std::string_view msg) {
        std::ostringstream line;
        line << utc_now() << " [" << level_str(lv) << "] " << msg << '\n';
        bool need_wake = false;
        {
            std::lock_guard<std::mutex> lock(mtx_);
            front_.push_back(line.str());
            need_wake = (front_.size() >= flush_batch_);
        }
        if (need_wake) cv_.notify_one();
    }

private:
    static const char* level_str(Level lv) noexcept {
        switch (lv) {
            case Level::Debug: return "DEBUG";
            case Level::Info:  return "INFO";
            case Level::Warn:  return "WARN";
            case Level::Error: return "ERROR";
        }
        return "INFO";
    }

    static std::string utc_now() {
        using namespace std::chrono;
        auto now = system_clock::now();
        std::time_t t = system_clock::to_time_t(now);
        std::tm utc_tm{};
#ifdef _WIN32
        gmtime_s(&utc_tm, &t);   // Windows MSVC 参数顺序
#else
        gmtime_r(&t, &utc_tm);   // macOS / Linux POSIX 参数顺序
#endif
        char buf[32]{};
        std::strftime(buf, sizeof(buf), "%Y-%m-%dT%H:%M:%SZ", &utc_tm);
        return buf;
    }

    void background_loop() {
        std::vector<std::string> back;
        back.reserve(flush_batch_);
        while (true) {
            {
                std::unique_lock<std::mutex> lock(mtx_);
                cv_.wait_for(lock, std::chrono::milliseconds(500),
                             [this]() { return stop_ || !front_.empty(); });
                if (stop_ && front_.empty()) break;
                front_.swap(back); // O(1) 指针交换！瞬间释放锁让业务线程继续跑
            }
            for (const auto& s : back) out_ << s;
            out_.flush();
            back.clear();
        }
    }

    std::ofstream out_;
    std::size_t flush_batch_;
    std::mutex mtx_;
    std::condition_variable cv_;
    std::vector<std::string> front_;
    std::thread writer_;
    bool stop_{false};
};

int main() {
    AsyncLogger logger{"async_demo.log"};
    for (int i = 0; i < 50; ++i) {
        logger.log(AsyncLogger::Level::Info, "Request handled #" + std::to_string(i));
    }
    logger.log(AsyncLogger::Level::Warn, "Demo warning line");
    std::cout << "AsyncLogger finished! Check async_demo.log\n";
    return 0;
}
```

### B6：无锁 SPSC 环形缓冲区 `SpscRingBuffer`（`exercises/10_spsc_ring_buffer.cpp`）

```cpp
#include <atomic>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <optional>
#include <thread>

// 单生产者 - 单消费者（SPSC）无锁队列：Cap 需 >= 2（留 1 格区分满与空）
template <typename T, std::size_t Cap>
class SpscRingBuffer {
    static_assert(Cap >= 2, "Capacity must be >= 2");
public:
    bool push(const T& item) {
        const auto tail = tail_.load(std::memory_order_relaxed);
        const auto next = (tail + 1) % Cap;
        if (next == head_.load(std::memory_order_acquire)) return false; // 满了
        buf_[tail] = item;
        // release 保证上面的 buf_[tail] 写入对消费者一定可见！
        tail_.store(next, std::memory_order_release);
        return true;
    }

    std::optional<T> pop() {
        const auto head = head_.load(std::memory_order_relaxed);
        if (head == tail_.load(std::memory_order_acquire)) return std::nullopt; // 空了
        T val = buf_[head];
        head_.store((head + 1) % Cap, std::memory_order_release);
        return val;
    }

private:
    T buf_[Cap]{};
    // alignas(64) 把生产者写指针和消费者读指针隔开到不同缓存行，防伪共享！
    alignas(64) std::atomic<std::size_t> head_{0};
    alignas(64) std::atomic<std::size_t> tail_{0};
};

int main() {
    SpscRingBuffer<int, 1024> rb;
    constexpr int N = 100'000;
    long long sum = 0;

    std::thread producer([&]() {
        for (int i = 1; i <= N; ++i) {
            while (!rb.push(i)) std::this_thread::yield();
        }
    });
    std::thread consumer([&]() {
        for (int i = 0; i < N; ++i) {
            std::optional<int> v;
            while (!(v = rb.pop()).has_value()) std::this_thread::yield();
            sum += *v;
        }
    });

    producer.join();
    consumer.join();
    assert(sum == 1LL * N * (N + 1) / 2);
    std::cout << "SpscRingBuffer passed! sum = " << sum << '\n';
    return 0;
}
```

---

## 附录 C：全部 108 课「1 分钟小练习」参考答案与提示

> **使用方式**：先自己动脑或敲代码试 5–10 分钟，卡住了再点开对应课号查看参考答案（在 HTML 版里默认折叠，不怕提前剧透！）。

- **第 1 课**：未保存就断电丢失的内容原本放在**内存（RAM）**里，因为内存一断电就会清空，只有按保存写入硬盘后才持久。
- **第 2 课**：发编译好的成品程序（如 Windows `.exe`）。注意对方还得是**同操作系统同架构**（Windows `.exe` 不能直接在 macOS 上双击运行）。
- **第 3 课**：把输出改成 `std::cout << "Hello, Alice!\n";`，重新编译并运行。macOS 用 `clang++`，Linux/WSL2 用 `g++`，Windows VS 直接点运行按钮。
- **第 4 课**：删分号通常提示 `expected ';' before ...`（指向下一行开头附近）；`Cout` 会提示 `'Cout' is not a member of 'std'`（区分大小写）。
- **第 5 课**：看到 `浣犲ソ` 这类乱码，第一反应是**源文件按 UTF-8 保存，但终端/程序却错用 GBK 解码了**，统一成 UTF-8 即可。
- **第 6 课**：把 `sum = i;` 改成 `sum += i;`；在调试器单步 `F10`/`n` 下观察每轮 `i` 为 1、2、3 时 `sum` 依次变为 1、3、6。
- **第 7 课**：价格用 `double`（真收付款系统推荐用整数“分”或十进制库）、库存 `int`、是否打折 `bool`；若税率/固定折扣不变适合加 `const`。
- **第 8 课**：`10 % 3 == 1`、`7 / 4 == 1`、`7 / 4.0 == 1.75`、`!(true && false) == true`。
- **第 9 课**：`0x10` 等于十进制 `16`；关闭 `kRead` 权限写 `perm &= ~kRead;`。
- **第 10 课**：`10 / 0` 应提示不能除以 0 而不崩；输入 `abc` 会进入 `if (!(std::cin >> a >> op >> b))` 分支安全退出。
- **第 11 课**：`bool is_leap = (year % 4 == 0 && year % 100 != 0) || (year % 400 == 0);`
- **第 12 课**：把 `while (true)` 改为 `while (attempts < 7)`，在 `else` 猜中分支设 `bool won = true; break;`；循环结束后若 `!won` 打印 `"Game over"`。
- **第 13 课**：`bool is_even(int n) { return n % 2 == 0; }`；`int sum_to(int n) { int s = 0; for (int i = 1; i <= n; ++i) s += i; return s; }`。
- **第 14 课**：`std::vector<std::string> foods{"Ramen", "Dumplings", "Tacos"}; for (const auto& f : foods) std::cout << f << '\n';`
- **第 15 课**：`struct Book { std::string title; std::string author; int pages{0}; bool finished{false}; }; Book b{"CSAPP", "Bryant", 1000, false};`
- **第 16 课**：菜单增加 `5) Delete`，校验 `idx >= 1 && idx <= items.size()` 后执行 `items.erase(items.begin() + static_cast<std::ptrdiff_t>(idx - 1));`。
- **第 17 课**：`git diff` 会用红 `-` 标出删掉的旧行、绿 `+` 标出新增的新行，帮你提交前自查是否改错或漏了调试打印。
- **第 18 课**：冲突解决就是打开文件删掉 `<<<<<<<`、`=======`、`>>>>>>>` 三行标记，保留想要的最终代码，再执行 `git add .` 和 `git commit`。
- **第 19 课**：在 `practice` 目录执行 `grep -rn "main" .`（Windows PowerShell 等价：`Select-String -Path *.cpp -Pattern "main"`）。
- **第 20 课**：`lines = open("a.txt", encoding="utf-8").read().splitlines(); print(len(lines), max((len(l) for l in lines), default=0))`
- **第 21 课**：`std::vector::push_back` 在 `<vector>` 里、往**末尾**追加元素；`std::optional` 是从 **C++17** 开始加入标准库的。
- **第 22 课**：判断标准是：① 是否符合你的 C++ 标准版本 ② 有没有引入裸指针/越界/未检查返回值 ③ 自己能否不看 AI 复述原因。
- **第 23 课**：`big` 是栈上的 `std::vector` 局部对象，离开 `demo()` 时它的**析构函数**自动调用并归还堆上申请的 10 万个整数（RAII！）。
- **第 24 课**：`void swap_ints(int& a, int& b) { int tmp = a; a = b; b = tmp; }`（工程里也可以直接用 `std::swap(a, b)`）。
- **第 25 课**：`int* p = &a;` 里的 `*` 是**类型修饰符**（说明 `p` 是个存地址的指针）；`*p = 99;` 里的 `*` 是**解引用运算符**（按地址进去修改值）。
- **第 26 课**：`new[]` 必须配 `delete[] a;`；更好的现代写法是直接用 `std::vector<int> a(10);`。
- **第 27 课**：`bool can_afford(double price) const { return price >= 0 && balance_ >= price; }`
- **第 28 课**：先构造 `a` 后构造 `b`，退场析构顺序相反：**`b` 先析构，`a` 后析构**。
- **第 29 课**：`s1, s2, s3` 并存时 `use_count()` 为 `3`；`s2` 离开作用域后降为 `2`。
- **第 30 课**：定义 `class Triangle : public Shape` 重写 `double area() const override { return 0.5 * b_ * h_; }`，再 `shapes.push_back(std::make_unique<Triangle>(4.0, 5.0));` 即可。
- **第 31 课**：因为 `std::vector` 内部已经写好了正确的深拷贝、移动语义和析构释放，组合它的类无需手写这 5 个特殊成员函数（零法则）。
- **第 32 课**：`"ABC"` 作为 C 字符串占 **4 字节**（`'A'`, `'B'`, `'C'`, `'\0'`），最后一个字节是空终止符 `'\0'`。
- **第 33 课**：`utils.h` 放 `#pragma once` 与两个函数声明；`utils.cpp` 放实现并 `#include "utils.h"`；编译时同时列出 `main.cpp utils.cpp`。
- **第 34 课**：漏掉 `math_utils.cpp` 会触发链接器报错 `undefined reference to 'add(int, int)'`（MSVC 为 `LNK2019`）；用 `nm`/`dumpbin` 可核对目标文件里有没有对应符号。
- **第 35 课**：`cmake -S . -B build` 生成构建文件，`cmake --build build` 编译；macOS/Linux 在 `./build/` 运行，Windows 多配置一般在 `.\build\Debug\`。
- **第 36 课**：`find_first_even(3, 5)` 返回 `std::nullopt`，因此 `res.value_or(-1)` 返回 `-1`。
- **第 37 课**：程序启动先调用 `items = load_todos(p);`，选择 `4) Quit` 退出前调用 `save_todos(p, items);`（注意同时保存 `done` 标记可用 `1|标题` 格式）。
- **第 38 课**：在 `main` 开头创建一次 `std::random_device rd; std::mt19937 gen{rd()}; std::uniform_int_distribution<int> dist{1, 100}; const int secret = dist(gen);`。
- **第 39 课**：选 **`std::unordered_map<int, int>`**（哈希表平均 $O(1)$ 查找，无需有序）。
- **第 40 课**：`std::sort(nums.begin(), nums.end(), std::greater<int>{});` 或 `std::sort(nums.rbegin(), nums.rend());`。
- **第 41 课**：`[](const Student& a, const Student& b) { if (a.score != b.score) return a.score > b.score; return a.name < b.name; }`
- **第 42 课**：`template <typename T> void print_vec(const std::vector<T>& v) { for (const auto& x : v) std::cout << x << ' '; std::cout << '\n'; }`（放头文件中）。
- **第 43 课**：最多只需猜约 **30 次**（因为 $2^{30} \approx 1.07 \times 10^9$）。
- **第 44 课**：`prev`（已反转的前驱）、`curr`（当前节点）、`next`（临时保存原下一节点防断链）。
- **第 45 课**：`"pwwkew"`：`w` 重复时 `left` 跳到 `2`；后续 `"wke"` 长度为 `3`；最后 `'w'` 再次重复时 `left` 跳到 `3`，最大仍为 `3`。
- **第 46 课**：选 **`std::stable_sort`**，保证相等金额订单仍保持原本下单时间的先后顺序。
- **第 47 课**：输出收集顺序：`[]` → `[1]` → `[1, 2]` → `[2]`。
- **第 48 课**：`int count_nodes(const TreeNode* root) { if (!root) return 0; return 1 + count_nodes(root->left) + count_nodes(root->right); }`
- **第 49 课**：用容量为 10 的**小顶堆**（堆顶是前 10 里最小的，来更大的就把堆顶踢掉），空间 $O(10)$，时间 $O(n \log 10)$。
- **第 50 课**：选 **BFS**（广度优先按层扩散，第一次到达终点一定是步数最少的）。
- **第 51 课**：`int p2 = 1, p1 = 2; for (int i = 3; i <= n; ++i) { int cur = p1 + p2; p2 = p1; p1 = cur; } return p1;`（空间 $O(1)$）。
- **第 52 课**：内层改为正序遍历后，同一件物品可能在同一轮被累加多次，等价于每件物品无限次选取的**完全背包**。
- **第 53 课**：在牛客练习页用 `while (std::cin >> a >> b) { std::cout << a + b << '\n'; }` 即可通过多组不定长输入题。
- **第 54 课**：因为不同 CPU 架构端序不同，若不统一转网络大端序，接收方会把高低字节颠倒读出完全错误的数值。
- **第 55 课**：`std::vector` 内存连续，CPU 预取整条 64 字节缓存行命中率极高；`std::list` 节点散落堆各处，每次跳转几乎都缓存未命中。
- **第 56 课**：**多进程隔离**（各进程拥有独立虚拟地址空间，单个标签页崩溃不直接破坏其他进程内存）。
- **第 57 课**：不需要！两进程的页表把各自的虚拟页映射到**同一份只读物理页**（共享库代码段复用）。
- **第 58 课**：运行后能看到 `ls` 打开了动态库（`.so`）、当前目录、语言本地化文件等一系列系统调用记录。
- **第 59 课**：`localhost` 会解析到本机回环地址 `127.0.0.1`（或 IPv6 `::1`）；`nslookup` 会显示 DNS 返回的真实 IP。
- **第 60 课**：TCP 保证不丢不乱适合文件/网页/金融；实时语音宁愿偶发丢 1 帧也绝不能卡顿重传半秒，所以首选 UDP。
- **第 61 课**：HTTP **`4xx`** 多为客户端请求问题（参数错/未登录/无权限/路径错）；**`5xx`** 为服务端内部错误或上游超时。
- **第 62 课**：`curl -I` 只发 `HEAD` 拉取响应头，第一行可见 `HTTP/2 200`（或 `1.1 200 OK`），下方有 `Content-Type: text/html...`。
- **第 63 课**：`Length` 为 5 的 4 字节大端表示为 `00 00 00 05`。
- **第 64 课**：每个索引都是一棵额外的 B+ 树，每次写操作（INSERT/UPDATE/DELETE）都必须同步更新所有索引，且占磁盘和缓冲池。
- **第 65 课**：选 **`ZSet`**（有序集合，按分数 `score` 排序，增改与查 Top 100 都很高效）。
- **第 66 课**：选 **SQLite**（单文件嵌入式零配置，不需要在普通用户电脑上后台跑一个独立 MySQL 服务）。
- **第 67 课**：构造函数按值接参（`std::string s`）并在初始化列表里写 `s_{std::move(s)}`；直接 `return local_var;` 不要加多余 `std::move` 以保留 NRVO。
- **第 68 课**：选 **`std::variant<int, double, std::string>`**（编译期/运行期类型安全，知道当前装的是哪种，不会读错内存）。
- **第 69 课**：传入 `std::string` 后编译器直接给出简洁的约束不满足报错（`constraints not satisfied`），告别几百行老式模板天书。
- **第 70 课**：如果把局部 `std::string` 返回成 `std::string_view`，函数结束字符串销毁，返回的视图就指向已释放内存（悬空 UB）。
- **第 71 课**：`static_assert` 在**编译期**直接阻断生成程序、运行时 0 开销；普通 `assert` 在运行期检查（且 Release 常被禁用）。
- **第 72 课**：去掉锁后两个线程同时执行“读-加1-写回”相互覆盖，最终结果往往小于 `200000` 且每次跑都不一样（数据竞争）。
- **第 73 课**：单计数器用 `std::atomic<long long>` 最快最轻；同时维护两个关联容器必须用**同一把 `std::mutex`** 保护整体一致性。
- **第 74 课**：要点：① `volatile` 不保证原子性 ② 不防编译器/CPU 重排 ③ 仅用于硬件寄存器等场景，线程同步必须用 `atomic` 或 `mutex`。
- **第 75 课**：三关键词：① **调度者**（内核 vs 用户态） ② **切换与内存开销**（MB 级较重 vs KB 级极轻） ③ **适合场景**（多核并行计算 vs 高并发 IO 等待）。
- **第 76 课**：选**策略模式**（定义统一支付接口或回调，运行时按选择切换具体实现）。
- **第 77 课**：用户输入被当作**格式字符串**解析，`%s` 会越界读栈内存，`%n` 甚至可能往内存写入数据！应改为 `std::printf("%s", user_text);`。
- **第 78 课**：`fmt` 和 `spdlog` 均为 **MIT** 宽松协议（可商用，保留版权声明即可）。
- **第 79 课**：每个结构体省 `12 - 8 = 4` 字节，1 亿条共省 `400,000,000` 字节 ≈ **381 MB**。
- **第 80 课**：空类占 **1 字节**（保证不同对象地址不同）；加虚函数后 64 位机器通常为 **8 字节**（存 `vptr` 指针）。
- **第 81 课**：**`std::vector<Particle>`** 更快，内存连续无额外指针跳转和引用计数开销，对 CPU 缓存最友好。
- **第 82 课**：加 `-fsanitize=address` 后运行会立刻报 `heap-buffer-overflow` 并精确印出越界代码行号与调用栈。
- **第 83 课**：`-O2` 通常比 `-O0` 快好几倍到几十倍（因为开启了内联、寄存器分配、循环优化等）。
- **第 84 课**：确保 `#include "Foo.h"` 与磁盘文件名大小写完全一致，否则 Windows/Mac 能过而 Linux CI 直接编译失败；并行编译 `cmake --build build -j`。
- **第 85 课**：5 个必测边界：初始余额为负数、存 0/负数、取 0/负数、刚好取光余额变 `0`、取超额返回 `false` 且余额不变。
- **第 86 课**：平均值会被 99% 的快请求拉低，如果 1% 的请求慢到 5 秒（**P99 很高**），高活跃用户几乎天天会撞上一次卡顿！
- **第 87 课**：`spdlog` 顶层目录里 `include/spdlog/` 是核心头文件、`example/` 是入门样例、`tests/` 是单元测试。
- **第 88 课**：草图要点：多线程加短锁写入 `front_` → 满批/定时/析构时用 `swap` 与后台 `back_` 交换 → 解锁后后台单线程批量写入硬盘。
- **第 89 课**：两个关键词：① **免全量拷贝/轮询**（注册进内核红黑树/事件表，不用每次传全部 fd） ② **就绪事件回调**（只返回活跃 fd）。
- **第 90 课**：使用 `wrk` 压测后把线程数、并发连接、持续时间、QPS、P99 延迟与机器核数一起记在 README 里才客观可信！
- **第 91 课**：虚拟机虚拟出整套独立操作系统内核（重、GB 级）；Docker 共享宿主机内核仅做进程/文件系统隔离（轻、毫秒~秒级启动）。
- **第 92 课**：Wokwi 网页模拟器选择 ESP32，主循环交替 `digitalWrite(LED, HIGH/LOW)` + `delay(500)` 即可看到灯闪。
- **第 93 课**：普通 Linux 调度策略面向吞吐量，可能被其他进程或中断延迟数毫秒以上；安全气囊等必须靠硬实时 RTOS 保证确定性响应上限。
- **第 94 课**：持续广播雷达点云适合用 **Topic（发布/订阅）**；偶尔一次“查询当前电量/重设目标点”适合用 **Service**。
- **第 95 课**：违反了**“绝不在 UI 主线程执行耗时操作”**的铁律，导致事件循环被堵死无法重绘窗口和响应点击。
- **第 96 课**：`.dmp` / `core dump` + 当次构建留存的 `.pdb` / 调试符号文件，就能精确还原用户崩溃现场的源码行与调用栈。
- **第 97 课**：`-vn` 表示丢弃视频轨道只抽取音频轨，把封装盒子 `.mp4` 里的 `.aac` 流直接解包出来（不重编码加 `-acodec copy` 更快）。
- **第 98 课**：点乘 `0*0 + 1*(-3) = -3 < 0`，说明敌人在玩家**背后**。
- **第 99 课**：画面渲染是典型的“几百万像素各自独立做类似数学运算”，GPU 拥有成千上万个并行计算核心，吞吐远超少量大核 CPU。
- **第 100 课**：C++ 负责高频性能核心与底层架构，蓝图方便策划与美术快速调整参数、拼 UI 和验证原型，分工互补。
- **第 101 课**：3 台最多容忍挂 **1 台**（剩 2 > 1.5）；5 台最多容忍挂 **2 台**（剩 3 > 2.5）。
- **第 102 课**：`-O2` 下 `add(int,int)` 通常直接优化成 2–3 条汇编指令（如 x86 `lea eax, [rdi+rsi]; ret`），无栈帧开销！
- **第 103 课**：`llama.cpp` 证明了纯 C/C++ 无重依赖、跨 Windows/Mac(Metal)/Linux(CUDA)/CPU 的极致内存与算力控制，在端侧 AI 时代极具不可替代性。
- **第 104 课**：`.gitignore` 必须忽略 `build/`、`*.exe`、`*.o`、`*.obj`、`*.log`、`.DS_Store`（macOS 垃圾文件！）；README 至少写清“编译命令 + 架构图 + 压测数据”。
- **第 105 课**：把 JD 高频关键词自然融入你的项目描述中，并用真实指标替换空洞形容词，避免瞎写“精通”。
- **第 106 课**：按“问题背景 → 选型理由 → 踩过的最深 Bug（现象/定位/根因/修复）→ 量化收益”4 句收尾，控在 2 分钟内最抓住面试官！
- **第 107 课**：`ulimit -c unlimited`（留崩溃现场）、`gdb ./app core` + `bt`（查崩溃调用栈）、`top -Hp <PID>`（找占满 CPU 的热点线程）。
- **第 108 课**：恭喜学完全部 108 课！真正精通始于第一个真实业务 PR——保持每周复盘一个排查故事的习惯，未来可期！

---

## 附录 D：零基础 C++ 名词与英文报错词典（106 行 · 覆盖 150+ 词）

> 遇到不懂的专业词或英文报错直接搜！本表按“**入门基础 → C++ 语法与内存 → 工程与三平台工具 → 算法与四大件 → 并发与安全 → 高频英文报错**”分类整理（HTML 版内置独立实时词典筛选框）。

### D1：入门与电脑常识
| 词条 | 英文 | 一句话人话解释 |
| :--- | :--- | :--- |
| 源代码 | Source Code | 人写给电脑看的文本指令（C++ 一般为 `.cpp` / `.h`） |
| 编译器 | Compiler | 把 `.cpp` 翻译成 `0` 和 `1` 机器码的软件（GCC / Clang / MSVC） |
| 可执行文件 | Executable | 翻译完成能直接跑的程序（Win `.exe` / Mac 与 Linux 无后缀） |
| 编辑器 | Editor | 轻量写代码工具（如 VS Code），需另配编译器 |
| 集成开发环境 | IDE | 写代码、编译、调试全装一起的工作台（Visual Studio / CLion / Xcode） |
| 控制台 / 终端 | Console / Terminal | 敲命令、看文字输出的黑框框 |
| 二进制 / 比特 / 字节 | Binary / bit / Byte | `0` 和 `1`；1 位叫 bit，8 位捆成 1 Byte |
| 十六进制 | Hexadecimal (`0x...`) | 每 4 位二进制简写成 1 个字符（`0–9`, `A–F`），常用于地址和颜色 |
| 字符编码 | Character Encoding | 数字 ↔ 文字的密码本，全平台开发请统一 **UTF-8** |
| 乱码 | Mojibake / Garbled | 存和读用了不同密码本（如 UTF-8 被错当 GBK） |
| 调试器 | Debugger | 能设断点暂停、单步慢放、看变量值的排错神器（GDB / LLDB / VS） |
| 断点 | Breakpoint | 标记某行“程序跑到这儿先停住” |
| 内存 / 硬盘 | RAM / SSD·HDD | 断电清空的快工作台 vs 断电保留的大仓库 |
| 大小端序 | Endianness | 多字节数字在内存里的摆法（x86/ARM 多小端，网络协议用大端） |
| 补码 | Two's Complement | 电脑存负数的规则，让减法也能用加法器算 |

### D2：C++ 语法、内存与面向对象
| 词条 | 英文 | 一句话人话解释 |
| :--- | :--- | :--- |
| 变量 / 常量 | Variable / Constant | 贴标签的可改储物盒 / 加了 `const` 封条不许改 |
| 初始化 | Initialization | 造盒子时就放进初值（推荐 `{}` 初始化） |
| 作用域 | Scope | 变量生效的范围（通常是 `{}` 内） |
| 函数 / 重载 | Function / Overload | 打包的功能小按钮 / 同名不同参数的多版本按钮 |
| 枚举 / 结构体 | `enum class` / `struct` | 给状态起名字 / 把相关字段捆成一张信息卡 |
| 字符串 / 动态数组 | `std::string` / `std::vector` | 存一整段文字 / 最常用可自动伸缩的连续列表 |
| 栈区 / 堆区 | Stack / Heap | 出大括号自动清空的小桌 / 空间大但需管借还的大仓库 |
| 内存地址 | Memory Address | 内存中每个字节的门牌号 |
| 引用 | Reference (`T&`) | 给已有变量起的“外号”，不可换绑也不为空 |
| 指针 | Pointer (`T*`) | 存着别人家门牌号的“纸条变量”，可换绑可为空 |
| 空指针 / 野指针 / 悬空 | `nullptr` / Wild / Dangling | 空白纸条 / 乱码未初始化纸条 / 屋子已拆但留着旧地址 |
| 解引用 | Dereference (`*p`) | 拿着地址纸条真的开门读写里面的值 |
| 常量指针 / 指针常量 | `const int*` / `int* const` | 左定值（不能改 `*p`），右定向（不能改 `p`） |
| 内存泄漏 / 重复释放 | Memory Leak / Double Free | 借了堆内存忘了还 / 同一块地还两次导致崩溃 |
| 未定义行为 | Undefined Behavior (UB) | 踩破规则后的“玄学状态”，结果随机不可信任 |
| 类 / 对象 / 封装 | Class / Object / Encapsulation | 造实物的图纸 / 具体造出来的东西 / 藏起 `private` 只露 `public` |
| 构造 / 析构函数 | Constructor / Destructor | 对象出生自动初始化 / 退场自动收拾释放资源 |
| RAII | Resource Acquisition Is Init. | 把资源绑在对象寿命上，离开作用域自动归还（C++ 灵魂！） |
| 智能指针 | `unique_ptr` / `shared_ptr` / `weak_ptr` | 自动释放堆内存的小管家（独占 / 共享引用计数 / 破循环引用） |
| 继承 / 多态 | Inheritance / Polymorphism | 复用父骨架 / 同一句话调出不同子类的具体行为 |
| 虚函数 / 虚表 | `virtual` / `vtable` | 允许运行期按真实对象分派的函数 / 背后存函数地址的表 |
| 对象切片 | Object Slicing | 把子类按值塞进父类盒子时多出的字段被切掉 |
| 浅拷贝 / 深拷贝 | Shallow / Deep Copy | 只复印钥匙共住一屋 / 连屋子也完整重新造一间 |
| 零 / 三 / 五法则 | Rule of 0 / 3 / 5 | 尽量不手管资源（零）；若手写析构则拷贝移动全配齐 |
| 模板 / 概念约束 | Template / Concepts (C++20) | 按类型自动浇铸代码的万能模具 / 给模具贴规格说明 |
| 移动语义 / 左值右值 | Move Semantics / lvalue·rvalue | 用“搬家转移”代替大对象“复印”，`std::move` 只做类型转换 |
| 零拷贝视图 | `string_view` / `span` | 只借看原数据不分配复制（谨防指向临时变量悬空） |
| 编译期求值 | `constexpr` / `static_assert` | 编译时就把结果算好、把错误拦住，运行时 0 开销 |
| 迭代失效 | Iterator Invalidation | `vector` 扩容或删元素后旧指针/迭代器指到无效位置 |
| 单一定义规则 | ODR | 非 `inline` 函数/变量在整个程序里只能有 1 份定义 |
| 符号修饰 | Name Mangling | 编译器为区分重载给函数生成的内部怪名字（如 `_Z3addii`） |
| 二进制接口兼容 | ABI | 库升级后老程序不用重编还能不能兼容不崩的布局规矩 |

### D3：工程、构建、三平台与版本管理
| 词条 | 英文 | 一句话人话解释 |
| :--- | :--- | :--- |
| 头文件 / 源文件 | Header (`.h`) / Source (`.cpp`) | 功能“目录” / 具体实现“正文” |
| 预处理 / 编译 / 汇编 / 链接 | Preprocess / Compile / Assemble / Link | 源代码变可执行文件的 4 站流水线 |
| 静态库 / 动态库 | Static (`.a`/`.lib`) / Shared (`.so`/`.dylib`/`.dll`) | 融进成品不怕缺 / 运行时动态加载可共享 |
| 构建系统生成器 | CMake | 写一份 `CMakeLists.txt` 跨 Win/Mac/Linux 一键生成工程 |
| 包管理器 | `vcpkg` / `Conan` / Homebrew | 像装 App 一样自动下载配置第三方库 |
| 仓库 / 提交 / 分支 / 合并 | Repo / Commit / Branch / Merge | Git 项目文件夹 / 历史快照 / 平行实验线 / 合回主线 |
| 冲突 / 变基 | Conflict / Rebase | 两人改了同一行需手选 / 把改动重接到主线末尾 |
| 代码评审 | Code Review / PR·MR | 合代码前请队友帮忙把关检查 |
| 持续集成 | CI (GitHub Actions) | 每次推代码自动云端编译、跑测试的机器人 |
| 单元测试 / 模糊测试 | Unit Test / Fuzzing | 自动测单个函数边界 / 乱灌畸形数据专挖崩溃 |
| 静态检查 / 动态捉虫 | Clang-Tidy / Sanitizers (ASan·UBSan·TSan) | 不运行提前查隐患 / 运行时抓越界、泄漏、UB 和竞争 |
| 性能剖析 / 火焰图 | Profiling / FlameGraph | 实测找最耗 CPU 函数（Linux `perf`、Tracy、VTune） |
| 换行符差异 | CRLF vs LF | Win `\r\n` vs Mac/Linux `\n`（用 `.gitattributes` 统一） |
| 动态库搜索路径 | `RPATH` / `@rpath` / DLL dir | Linux / macOS / Windows 找动态库的机制 |
| 交叉编译 | Cross-compilation | 在 x86 电脑上编出跑在 ARM 板子上的程序 |
| 调试符号文件 | `.pdb` / DWARF debuginfo | 把崩溃地址翻译回源代码第几行的对照表（发版必存！） |
| 核心转储 | `core dump` / `.dmp` | 程序崩溃瞬间拍下的内存现场快照 |
| 宽松 / 传染开源协议 | MIT·Apache / GPL·AGPL | 前者可放心商用；后者拷进闭源有被迫开源整个产品的风险 |

### D4：算法、四大件、安全与线上运维
| 词条 | 英文 | 一句话人话解释 |
| :--- | :--- | :--- |
| 时间 / 空间复杂度 | Time / Space Complexity | 数据变大时步数与内存如何增长（大 $O$ 记号） |
| 哈希表 / 冲突 | Hash Table / Collision | 按键瞬间算柜门号（$O(1)$） / 两个键撞同一格 |
| 红黑树 / B+ 树 | Red-Black Tree / B+ Tree | `std::map` 自平衡树 / MySQL 磁盘索引树 |
| 栈 / 队列 / 堆 | Stack / Queue / Heap | 后进先出 / 先进先出 / 顶部永远是最值 |
| 动态规划 / 回溯 / 贪心 | DP / Backtracking / Greedy | 填表复用子答案 / 试错退回擦脚印 / 眼前最划算 |
| 深度/广度优先 | DFS / BFS | 一条路走到黑 / 一圈圈向外扩散（无权最短路） |
| ACM 模式 | ACM IO Mode | 国内笔试常见：自己写 `main` 读标准输入多组数据 |
| 进程 / 线程 / 协程 | Process / Thread / Coroutine | 独立资源房子 / 共享内存室友 / 用户态极轻异步任务 |
| 系统调用 / 用户内核态 | Syscall / User·Kernel Mode | 找 OS 帮忙办特权事（读盘/联网）的入口 |
| 虚拟内存 / 分页 / 缺页 | Virtual Memory / Paging / Page Fault | 每进程独享地址魔术 / 按 4KB 分块 / 首次用到再搬入物理内存 |
| 文件描述符 / 常驻内存 | `fd` / `RSS` | Linux 一切皆文件的编号 / 真正吃掉的物理内存（看 `RSS` 别只看 `VIRT`） |
| 缓存行 / 伪共享 | Cache Line / False Sharing | CPU 一次搬 64 字节 / 俩线程改同一行的不同变量互相拖慢 |
| IO 多路复用 | `epoll` / `kqueue` / `IOCP` | 一线程高效盯几万连接（Linux / macOS / Windows） |
| 三次握手 / 四次挥手 | 3-way Handshake / 4-way Wave | TCP 建立可靠连接 / 双方各自优雅关闭连接 |
| 粘包拆包 | TCP Framing Issue | TCP 是字节流不是独立消息包，需靠长度头或分隔符拆分 |
| 事务 / 索引 / 隔离级别 | Transaction / Index / Isolation | 全成功或全撤销 / 加速查表目录 / 多人并发防乱读 |
| 缓存穿透/击穿/雪崩 | Penetration / Breakdown / Avalanche | 查不存在 ID / 热点过期 / 大批同时过期或 Redis 挂 |
| 缓冲区溢出 / UAF | Buffer Overflow / Use-After-Free | 写超数组边界 / 释放后继续摸旧指针（高危漏洞！） |
| SQL 注入 / 盐值慢哈希 | SQL Injection / Salted Hash | 拼接 SQL 被篡改 / 密码加随机盐用 Argon2/bcrypt 存储 |
| 吞吐量 / P99 延迟 | QPS / P99 Latency | 每秒处理请求数 / 99% 请求都不超过的响应耗时（抓长尾卡顿！） |
| 灰度发布 / 回滚 | Canary Rollout / Rollback | 先放小流量试水 / 异常立刻退回上一稳妥版本 |
| 优雅停机 | Graceful Shutdown | 收到 `SIGINT`/`SIGTERM` 后等手头请求和日志收尾完再退 |
| 序列化 / 协议 | Protobuf / JSON / TLV | 把内存对象编成可传输字节流（类型-长度-值帧） |

### D5：18 条最常见英文报错速查翻译
| 报错关键词 | 什么意思 | 第一反应查什么 |
| :--- | :--- | :--- |
| `expected ';' before ...` | 期待一个分号没看见 | 多半是**上一行末尾**漏了 `;` 或 `}` |
| `was not declared in this scope` | 这个名字没见过 | 忘 `#include`、拼写大小写错、或漏写 `std::` |
| `is not a member of 'std'` | 标准库里没这个东西 | 漏引头文件，或 `-std=` 版本太低（如 C++17 用了 `std::span`） |
| `undefined reference to ...` / `LNK2019` | 链接找不到实现 | 漏把 `.cpp` 或库放进 CMake / 编译命令，或只有声明没定义 |
| `multiple definition of ...` / `LNK2005` | 重复定义 | 把非 `inline` 函数/变量定义写进了 `.h` 被多处包含 |
| `cannot convert ... to ...` | 类型对不上 | 检查 `int`/指针/`string`/`const` 是否匹配 |
| `no matching function for call to` | 没找到参数匹配的该函数 | 核对参数个数、类型和 `const` 修饰 |
| `discards qualifiers` | 把 `const` 弄丢了 | 常因给只读成员函数漏写末尾 `const` |
| `narrowing conversion` | 花括号 `{}` 初始化丢精度 | 例如 `int x{3.5};`，确认是否应改用 `double` 或显式强转 |
| `use of deleted function` | 调用了禁用拷贝的函数 | 如拷贝 `unique_ptr` / `std::mutex`，应改用引用或 `std::move` |
| `Segmentation fault` / `SIGSEGV` | 非法访问内存崩了！ | 查空指针、悬空指针、数组越界、栈溢出（立刻挂 ASan！） |
| `Abort trap: 6` / `std::terminate` | 程序主动中止（常见 macOS/Linux） | 查 `thread` 忘了 `join()`、未捕获异常或 `assert` 失败 |
| `stack overflow` | 栈压爆了 | 无限递归，或在局部声明了超大数组（改 `std::vector`） |
| `heap-buffer-overflow` (ASan) | 堆数组越界 | 下标超过 `size()` 或 `malloc` 算小了长度 |
| `heap-use-after-free` (ASan) | 内存已释放又继续用 | 悬空指针/引用/失效迭代器/`string_view` 指了临时对象 |
| `Address already in use` | 端口被占用 | 旧程序没关掉，或刚退处于 `TIME_WAIT`（`SO_REUSEADDR`） |
| `Too many open files` | 文件描述符 `fd` 发完了 | 循环里打开文件/Socket 忘了关（用 RAII！） |
| `Exec format error` | 二进制架构和当前机器不匹配 | 把 x86 程序拷进 ARM 板子，或 macOS/Linux 混用 |

---

## 附录 E：50 道高频面试题标准参考答案库（双版本）

> 每道题都配了两个版本：**秒懂版**（帮你自己真搞透）和 **专业版**（面试时出口清晰、直击评分点）。在 HTML 版中默认折叠，建议先在脑里试着答一遍再点开核对！

### E1：C++ 基础、内存与面向对象（第 1–18 题）

**Q1. 指针和引用的区别？**
- **秒懂版**：引用是“外号”，必须一出生就绑人、不能为空、不能换人；指针是“门牌号纸条”，能空（`nullptr`）、能换人、自己也占一格内存。
- **专业版**：引用是对象的别名，声明时必须初始化、不可重绑定、语义上无空引用；指针是独立对象，存地址，可为 `nullptr`、可改向、支持多级指针与指针运算。工程原则：非空且不重绑定优先用引用（只读大对象 `const T&`）。

**Q2. `const int*`、`int* const`、`const int* const` 有何区别？**
- **秒懂版**：看 `const` 在 `*` 左还是右——左定值（不能改屋里的东西），右定向（不能换纸条上的门牌号）。
- **专业版**：从右往左读声明：`const int*` 是指向常量整数的指针（可改指向不可改值）；`int* const` 是常量指针（不可改指向可改值）；`const int* const` 两者均不可修改。

**Q3. 栈（Stack）和堆（Heap）的区别？**
- **秒懂版**：栈是自动借还、快但小的小桌；堆是超大但要自己管借还的大仓库。
- **专业版**：栈由编译器自动管理，后进先出、分配只需移动栈指针，空间通常几 MB 且连续，缓存友好；堆用于动态/大生命周期对象，需 `new/delete`（现代 C++ 用容器/智能指针）管理，分配涉及空闲链表等较慢且可能产生碎片与泄漏。

**Q4. `new/delete` 与 `malloc/free` 的区别？**
- **秒懂版**：`new/delete` 会顺手调用对象的出生/退场函数（构造和析构），`malloc/free` 只傻傻划一片生肉内存。
- **专业版**：`new/delete` 是 C++ 运算符，类型安全、自动计算大小、失败抛 `std::bad_alloc`、会调用构造与析构；`malloc/free` 是 C 库函数，返回 `void*`、失败返回 `NULL`、不触发构造析构。二者严禁混配，且 `new[]` 必须配 `delete[]`。

**Q5. 什么是 RAII？为什么它是 C++ 最重要的思想？**
- **秒懂版**：借来的东西（内存、文件、锁）全交给一个栈上小管家，它离开大括号一定自动归还，哪怕中途报错也不漏！
- **专业版**：RAII（资源获取即初始化）把资源的获取与释放绑定到对象的构造函数与析构函数上，利用 C++ 局部对象离开作用域必析构的确定性语义，实现异常安全与零泄漏资源管理（如 `unique_ptr`、`lock_guard`、`fstream`）。

**Q6. `unique_ptr`、`shared_ptr`、`weak_ptr` 的原理与选择？**
- **秒懂版**：独占一份用 `unique_ptr`；多处共同拥有才用 `shared_ptr`（数人数，归零才删）；怕两人互指死不释放用 `weak_ptr` 打破。
- **专业版**：`unique_ptr` 独占所有权，禁用拷贝仅支持移动，几乎零开销，默认首选；`shared_ptr` 维护堆控制块中的原子强引用计数（`make_shared` 可将对象与控制块一次分配，线程安全仅限计数增减而不保对象本体）；`weak_ptr` 不增加强计数，使用前通过 `lock()` 升级判断对象存活，解决循环引用与回调悬空。

**Q7. 虚函数底层怎么实现？为什么多态基类析构函数必须是虚函数？**
- **秒懂版**：对象肚子藏个指针指向一张“函数通讯录（虚表）”，运行期查表找真函数；父类析构不加 `virtual`，拿父类指针删子类时会漏删子类资源！
- **专业版**：含虚函数的类拥有虚函数表（`vtable`），对象通常包含隐藏虚表指针（`vptr`，64 位占 8 字节），运行期通过 `vptr -> vtable[offset]` 动态分派。若基类析构非虚，`delete base_ptr` 仅调用基类析构并构成未定义行为（资源泄漏）。

**Q8. 构造函数、析构函数可以是虚函数吗？为什么？**
- **秒懂版**：造人之前“通讯录（vptr）”还没搭好呢，所以构造不能虚；析构不仅能虚，基类还必须虚！
- **专业版**：构造函数不能是虚函数，因为虚分派依赖对象已初始化的 `vptr`，且构造时对象类型已编译期确定；同理构造/析构函数内调用虚函数不会多态分派到派生类。析构函数可以是且多态基类应当是虚函数。

**Q9. 什么是对象切片（Object Slicing）？**
- **秒懂版**：把“带轮子的跑车”硬塞进只装得下“普通车架”的盒子里，多出来的部分被一刀削掉了。
- **专业版**：将派生类对象按值拷贝/赋值给基类对象（非引用/指针）时，派生类新增的数据成员和虚表行为被截断丢弃。避免方式：使用基类指针/引用或 `std::unique_ptr<Base>`。

**Q10. `static` 和 `const` 常见用法？**
- **秒懂版**：`static` 让变量活完整场程序（或限制在本文件/类共享）；`const` 保证不许乱改。
- **专业版**：`static` 用于函数内局部静态变量（首次执行初始化、C++11 起线程安全）、文件/匿名命名空间内部链接、类静态成员（全类共享）。`const` 用于常量、只读参数 `const T&`、以及常成员函数（承诺不改对象非 `mutable` 状态，可被 `const` 对象调用）。

**Q11. `volatile` 能不能用于多线程同步？**
- **秒懂版**：不能！它只管“别把读硬件寄存器偷懒省掉”，不管多线程抢东西和乱序！
- **专业版**：在 C++ 中 `volatile` 不提供原子性、不建立 `happens-before` 内存屏障，也无法防止 CPU 指令重排；它仅用于内存映射硬件 IO、信号处理 `sig_atomic_t` 等场景。多线程同步必须使用 `std::atomic` 或 `std::mutex`。

**Q12. 左值、右值、`std::move` 和移动语义是什么？**
- **秒懂版**：有名字长期住着的是左值，快消失的临时货是右值；`std::move` 不搬家，只贴张“快搬走别复印”的纸条。
- **专业版**：左值可取地址、具持久身份；右值（纯右值/将亡值）可安全被窃取内部资源。移动构造/赋值通过转移指针等句柄把 $O(n)$ 深拷贝降为 $O(1)$；`std::move` 本质是 `static_cast<T&&>` 类型转换。切忌写 `return std::move(local);`，以免破坏 RVO/NRVO。

**Q13. 什么是零/三/五法则？**
- **秒懂版**：尽量全用标准库成员，啥都不用自己写（零法则）；万一自己手管了堆内存，析构/拷贝/移动 5 个得全盘设计好！
- **专业版**：零法则优先组合自带 RAII 的成员（`vector`/`string`/`unique_ptr`），不自定义任何特殊成员函数。若因管理裸资源自定义了析构函数，则编译器可能生成危险的浅拷贝，应按三/五法则补齐或 `= delete` 拷贝构造、拷贝赋值、移动构造（`noexcept`）和移动赋值（推荐 `copy-and-swap`）。

**Q14. `std::vector` 扩容机制及为何常见 1.5 倍 / 2 倍？什么情况迭代器失效？**
- **秒懂版**：格子不够了就租块更大的连续新地、搬家、销毁旧地——这样平均每次追加还是 $O(1)$！搬家后老地址纸条全作废。
- **专业版**：常见实现按 1.5 倍（MSVC）或 2 倍（libstdc++/libc++）几何扩容，使 `push_back` 均摊时间复杂度为 $O(1)$（1.5 倍更利于后续释放空间复用）。引发扩容的插入会使所有迭代器、指针、引用失效；不扩容的中间插删仅使其后位置失效。已知规模应先 `reserve()`。

**Q15. `std::map` 和 `std::unordered_map` 的区别与选型？**
- **秒懂版**：`map` 像按字母排好序的词典（稳稳不退化）；`unordered_map` 像编号柜门（平时秒拿，但要设计好哈希函数）。
- **专业版**：`map` 底层多为红黑树（自平衡 BST），键自动有序、增删查最坏 $O(\log n)$、迭代器稳定；`unordered_map` 底层为拉链哈希表，无序、平均 $O(1)$、极端哈希冲突退化 $O(n)$、rehash 会使迭代器失效。要顺序/范围查/稳定最坏延迟选 `map`，追求极致单点查改选 `unordered_map`。

**Q16. `std::string_view` 和 `std::span` 的优势与陷阱？**
- **秒懂版**：借一眼看原数据不复印，快极了——但别借看一个马上就被销毁的临时字符串！
- **专业版**：`string_view`（指针+长度）避免字符串字面量隐式构造 `std::string` 导致的堆分配；`span` 统一借用任意连续数组。两大陷阱：① 绑定临时对象或容器扩容后导致悬空 UB ② `string_view` 不保证空终止 `'\0'`，不可直接传 `c_str` 风格 C API。

**Q17. 结构体内存对齐规则及原因？**
- **秒懂版**：CPU 喜欢整块整块抓数据，所以编译器会塞几格空隙凑整；大字段放前、小字段放后能省下不少内存！
- **专业版**：每个成员按自身对齐要求（常为 `min(sizeof(member), align)`）放置，结构体总大小为最大成员对齐值的整数倍（确保数组内每元素均对齐）。未对齐读取可能多次访存降速，在部分架构甚至触发硬件故障。

**Q18. 什么是未定义行为（UB）？举 4 个例子。**
- **秒懂版**：一旦踩破 C++ 规矩，程序不保证崩也不保证对，优化器甚至能把你的检查删没！
- **专业版**：C++ 标准不对违规代码施加任何行为要求，编译器可假设 UB 永不发生并据此激进优化。常见例：① 有符号整数溢出 ② 解引用空/悬空指针及越界 ③ 未初始化读取 ④ 多线程数据竞争（违反严格别名规则也属 UB）。日常用 `-fsanitize=address,undefined` 排查。

---

### E2：现代特性、并发与工程（第 19–28 题）

**Q19. C++11/14/17/20 最常用新特性各举 2–3 个？**
- **秒懂版**：11 彻底重塑现代 C++，17 变得更顺手，20 加上了约束和管道视图！
- **专业版**：C++11（智能指针、移动语义、Lambda、`thread/mutex/atomic`、`auto`）；C++14（泛型 Lambda、`make_unique`）；C++17（结构化绑定、`optional`/`variant`/`string_view`、`filesystem`、`if constexpr`、`scoped_lock`）；C++20（`Concepts`、`Ranges`、`span`、`jthread`、`<=>`、`format`、协程语言层）。

**Q20. 进程、线程、协程的区别？**
- **秒懂版**：进程是独立房子（安全隔离）；线程是屋里共用桌子干活的室友（快但要加锁）；协程是一个超麻利员工记便签切换等回信的任务（极轻！）。
- **专业版**：进程是 OS 资源分配单位，地址空间隔离；线程是内核调度单位，共享进程内存、切换需陷入内核与刷新部分缓存；协程在用户态协作切换，仅保存少量栈帧/状态（KB 级），适合高并发 IO 等待，纯 CPU 密集计算仍需多线程利用多核。

**Q21. 死锁产生的 4 个必要条件与破解法？**
- **秒懂版**：互斥、占着不放、不让硬抢、互相成环干等——只要破坏其中任何一条，死锁就拆开了！
- **专业版**：① 互斥 ② 占有且等待 ③ 不可剥夺 ④ 循环等待。工程常用破坏法：**按固定全局顺序加锁**、使用 `std::scoped_lock(m1, m2)`（无死锁算法一次锁多把）、带超时锁 `try_lock_for`、尽量缩短持锁区间且不在持锁时调外部未知回调。

**Q22. 为什么条件变量 `wait` 必须配合 `while` 或谓词？**
- **秒懂版**：线程有时会“没来货就迷糊醒一次”（虚假唤醒），醒来必须再看一眼篮子是不是真有货！
- **专业版**：OS 允许多核调度下的虚假唤醒（Spurious Wakeup），且另一消费者可能抢先取走数据；用 `cv.wait(lock, [&]{ return !q.empty(); })` 等价于 `while (!pred()) wait(lock);`，同时保证条件满足前不会继续执行。

**Q23. `std::atomic` 与 `std::mutex` 怎么选？什么是内存序？**
- **秒懂版**：只加减单个计数器/改个开关用 `atomic`；要保证好几个变量一起变用 `mutex`；内存序拿不准就用默认 `seq_cst`！
- **专业版**：`atomic` 借助 CPU 原子指令（如 CAS）实现无锁安全修改单一变量，开销低；复合不变量仍需 `mutex`。内存序控制跨线程可见性与重排约束：`relaxed` 仅保原子性（统计计数），`acquire/release` 建立发布-订阅 `happens-before`，`seq_cst` 提供全局一致顺序。

**Q24. 为什么不要用 `std::endl` 在高频输出或机试里疯狂刷？**
- **秒懂版**：`endl` 不只换行，还逼着立刻冲刷缓冲区写磁盘/屏幕，跑十万次直接卡爆！
- **专业版**：`std::endl` 等价于输出 `'\n'` 加 `flush()`，强制发起系统调用清空缓冲。除交互式实时调试需立即可见外，日常及 ACM 机试统一使用 `'\n'`。

**Q25. 什么是伪共享（False Sharing）？怎么解决？**
- **秒懂版**：俩线程各改各的变量，却刚好挤在同一条 64 字节“搬运托盘”上，两个 CPU 核抢来抢去慢 10 倍！
- **专业版**：CPU 缓存一致性协议（如 MESI）以缓存行（通常 64 字节）为单位同步。两个线程高频写位于同一缓存行的不同变量会触发反复失效乒乓。解法：用 `alignas(64)`（或 `hardware_destructive_interference_size`）隔开，或线程内用局部累加器最后汇总。

**Q26. 静态库与动态库的区别？动态库升级要注意什么？**
- **秒懂版**：静态库打包融进成品不怕缺文件；动态库运行时再加载省空间，但升级不能乱改对象大小和函数布局（ABI）！
- **专业版**：静态库（`.a`/`.lib`）链接期拷入可执行文件，体积大但部署简单；动态库（`.so`/`.dylib`/`.dll`）运行期由加载器按 `RPATH`/`@rpath`/DLL 目录加载，省内存可独立更新补丁，但需保证 ABI 兼容（常用 PIMPL 或纯 C 接口稳定导出符号）。

**Q27. 预处理、编译、汇编、链接各干什么？`undefined reference` 在哪一步？**
- **秒懂版**：先粘贴头文件 → 再翻译语法 → 再变机器目标块 → 最后把所有块拼在一起连线；“找不到实现”就在最后一步！
- **专业版**：预处理展开 `#include`/宏；编译生成汇编；汇编产出 `.o`/`.obj`；链接合并符号与库地址。`undefined reference` / `LNK2019` 发生在链接阶段，通常因声明了函数但未提供定义、漏编 `.cpp` 或漏链库顺序错误。

**Q28. ASan / UBSan / TSan 分别抓什么？能不能同时开？**
- **秒懂版**：ASan 抓越界泄漏悬空，UBSan 抓未定义行为，TSan 抓多线程抢东西！
- **专业版**：AddressSanitizer 检测堆/栈越界、UAF、重复释放及泄漏（LSan）；UBSan 检测溢出、空解引用、移位越界等；ThreadSanitizer 检测数据竞争。ASan 与 UBSan 可同开（`-fsanitize=address,undefined`），但 TSan 与 ASan 互斥需分开编译运行。

---

### E3：操作系统（第 29–35 题）

**Q29. 用户态和内核态的区别？什么操作会触发切换？**
- **秒懂版**：普通程序不能直接乱动硬盘和网卡（用户态），想办事得敲门让物业管理员（内核态）代劳！
- **专业版**：通过 CPU 特权级隔离保护系统安全。三类切换来源：① 系统调用（`read`/`write`/`epoll_wait`）② 硬件中断（时钟/网卡/键盘）③ 异常（缺页/除零）。频繁切换会带来保存寄存器与缓存污染开销。

**Q30. 虚拟内存和分页有什么好处？**
- **秒懂版**：每个软件都以为自己独占一整栋干净大楼，互不串门踩坏，还能省下物理内存按需加载！
- **专业版**：OS 配合 MMU 与页表（常 4KB/页）+ TLB 缓存实现虚拟→物理地址映射。好处：① 进程地址空间隔离安全 ② 物理内存不连续也能提供连续虚拟空间 ③ 支持按需调页、共享只读库与写时复制（COW）。

**Q31. 什么是文件描述符（`fd`）？`Too many open files` 怎么查？**
- **秒懂版**：Linux 把文件、Socket、管道都发一个数字号码牌；忘了还就会发完报错！
- **专业版**：`fd` 是进程打开文件表数组的非负整数下标（0/1/2 为 stdin/stdout/stderr）。排查步骤：`lsof -p <PID>` 或 `ls /proc/<PID>/fd | wc -l` 看哪类资源暴涨，代码用 RAII 关闭句柄，高并发服务按需调高 `ulimit -n` 与系统上限。

**Q32. `epoll` 为什么比 `select` / `poll` 快？LT 和 ET 区别？**
- **秒懂版**：`select` 每次都要挨桌问一万个人“点菜没”；`epoll` 坐在前台，谁按铃才只去看那桌！
- **专业版**：`select` 有 `FD_SETSIZE`（常 1024）限制且每次全量拷贝与 $O(n)$ 轮询；`epoll` 将注册与等待分离，内核红黑树维护监听 fd、就绪回调填入链表，`epoll_wait` 近似 $O(1)$ 返回活跃事件。LT（水平触发）缓冲未读完会反复通知；ET（边缘触发）仅状态变化通知 1 次，必须配合非阻塞循环读至 `EAGAIN`。*(补充：macOS 对应 **`kqueue`**，Windows 对应异步完成端口 **`IOCP`**。)*

**Q33. `top` 里的 `VIRT` 和 `RSS` 分别是什么？排查内存涨看哪个？**
- **秒懂版**：`VIRT` 是你开口向银行申请的授信额度，`RSS` 才是你兜里真正拿出来花掉的钱！
- **专业版**：`VIRT` 是进程映射的全部虚拟地址大小（含未分配物理页、映射库）；`RSS` 是实际驻留在物理内存条中的字节数。排查内存泄漏重点观察 `RSS` 随时间单调增长趋势。

**Q34. 进程间通信（IPC）有哪些？哪个最快？**
- **秒懂版**：管道、消息队列、Unix Socket、信号、共享内存——**共享内存最快**（不用来回搬运拷贝！）。
- **专业版**：管道（匿名/命名）、消息队列、信号（异步通知）、Unix Domain Socket（常用且跨语言方便）、共享内存（`shm_open`+`mmap`，零内核拷贝速度最快，但必须自行配合互斥锁/信号量同步）。

**Q35. 线上 `kill` 和 `kill -9` 有什么区别？**
- **秒懂版**：`kill`（SIGTERM）是礼貌通知“收完摊子下班”，`kill -9`（SIGKILL）是直接拉电闸，容易把写了一半的数据搞坏！
- **专业版**：`kill` 默认发 `SIGTERM(15)`，进程可捕获并执行优雅停机（停止接新请求、处理完存量、刷盘日志）；`SIGKILL(9)` 由内核直接强制终结，不可捕获或忽略。发版永远先 `SIGTERM` 等宽限期后再兜底。

---

### E4：计算机网络（第 36–43 题）

**Q36. TCP 三次握手过程？为什么不能两次？**
- **秒懂版**：客户端说“在吗”，服务端回“在，听得见吗”，客户端再回“听见啦”；两次的话，很久以前迷路的旧敲门声会把服务端骗着白开一间房！
- **专业版**：SYN → SYN+ACK → ACK。三次握手同时确认双方收发能力正常、同步初始序列号（ISN），并防止早已失效的历史连接请求突然抵达服务端导致单方面建连空耗资源。

**Q37. TCP 四次挥手？为什么主动关闭方要等 `TIME_WAIT`（2MSL）？**
- **秒懂版**：两边各自说“我说完啦”和“收到”；等一两分钟是为了怕最后那声“收到”丢了对方重问，同时也等网线上的老残包彻底散光！
- **专业版**：双向独立关闭（FIN → ACK，再 FIN → ACK）。`TIME_WAIT` 持续 2MSL（最大报文段生存时间×2）：① 确保最后发送的 ACK 丢失时能响应对方重传的 FIN ② 让旧连接残留在网络中的延迟报文消散，不污染后续同四元组的新连接。

**Q38. TCP 怎么保证可靠传输？流量控制 vs 拥塞控制？**
- **秒懂版**：编号 + 确认 + 重发 + 校验；流量控制防“接收方吃撑”，拥塞控制防“路上堵车”。
- **专业版**：靠序列号、确认号（ACK）、超时/快速重传、校验和、去重排序保证有序不丢。流量控制靠接收端通告的滑动窗口（`rwnd`）；拥塞控制靠发送端维护拥塞窗口（`cwnd`）的慢启动、拥塞避免、快重传与快恢复（或 BBR 等）。

**Q39. TCP 粘包与拆包怎么产生、怎么解决？**
- **秒懂版**：TCP 像水管流水，不分“一条消息”；要靠“先报长度再发内容”或者“每条末尾加暗号”来切！
- **专业版**：TCP 是面向字节流协议，无消息边界，受 Nagle/缓冲区聚合与 MTU 分片影响会产生粘包/半包。常见解法：① 固定长度帧 ② 特殊分隔符（如 HTTP `\r\n\r\n`）③ 长度前缀协议（如 TLV：类型+4 字节大端长度+正文）。

**Q40. UDP 与 TCP 的区别和典型应用？**
- **秒懂版**：TCP 可靠但稍慢（网页/文件/转账）；UDP 无连接极快但不保送到（语音/直播/游戏位置/DNS）。
- **专业版**：TCP 面向连接、字节流、有序可靠、开销较高；UDP 无连接、保留报文边界、尽力交付、头部仅 8 字节低延迟（现代如 QUIC/HTTP3 在 UDP 上按需自建多路复用与可靠传输）。

**Q41. 从浏览器输入 URL 到页面显示经历了什么？**
- **秒懂版**：查电话本（DNS）→ 拨电话握手（TCP）→ 加密确认（TLS）→ 问网页（HTTP GET）→ 浏览器画出来！
- **专业版**：DNS 解析域名得 IP → 建立 TCP 三次握手 → 若 HTTPS 进行 TLS 握手验证证书协商密钥 → 发送 HTTP 请求经网关/服务器处理返回 → 浏览器解析 HTML/CSS/JS 渲染页面 → 连接按 keep-alive 复用或挥手关闭。

**Q42. HTTPS 的加密大致流程？（为什么同时用非对称 + 对称加密？）**
- **秒懂版**：先用“慢但安全”的锁交换一把临时密码钥匙，后面聊大段内容全用“飞快”的那把临时钥匙！
- **专业版**：TLS 握手阶段利用证书（CA 公钥验真防中间人）和非对称密钥交换算法（如 ECDHE）安全协商出共享会话密钥；随后大量业务数据使用高吞吐的对称加密（如 AES-GCM / ChaCha20）与校验防篡改。

**Q43. HTTP 常见状态码 `401 / 403 / 404 / 500 / 502 / 504`？**
- **秒懂版**：401 没带工牌，403 带了但没权限进这门，404 没这间房；500 内部程序炸了，502 上游回话乱码/挂了，504 等上游超时。
- **专业版**：401 Unauthorized（未认证）、403 Forbidden（已认证无权限）、404 Not Found；500 Internal Server Error、502 Bad Gateway（网关收到了无效上游响应）、504 Gateway Timeout（上游响应超时）。

---

### E5：数据库、算法与工程排查（第 44–50 题）

**Q44. MySQL 为什么选 B+ 树做索引而不是哈希表或普通二叉树？**
- **秒懂版**：矮胖几层就找完（省磁盘读取！），而且底部排好队连成链，查“20 到 30 岁”顺手一溜就扫出来！
- **专业版**：B+ 树高扇出矮胖（百万级常 3–4 层，极大减少磁盘 IO）；内部节点仅存键不存行数据可装更多分支；叶子节点包含全量有序键/数据并双向链表相连，天然高效支持范围查询与排序（哈希表不支持范围查询，红黑树树高过高）。

**Q45. 什么是事务 ACID？MySQL InnoDB 常见隔离级别？**
- **秒懂版**：转账必须全成或全撤（A/C/D），多人同时算互不乱看（I）！
- **专业版**：原子性（Atomicity，靠 undo log）、一致性（Consistency）、隔离性（Isolation，靠锁+MVCC）、持久性（Durability，靠 redo log）。四级：读未提交、读已提交（RC）、可重复读（RR，InnoDB 默认，配合 MVCC 与间隙锁缓解幻读）、串行化。

**Q46. Redis 为什么这么快？三大缓存问题怎么防？**
- **秒懂版**：住内存、不用锁争抢单线程处理事件循环、底层结构精巧；防穿透（布隆/空缓存）、击穿（锁/永不过期）、雪崩（随机过期+集群）。
- **专业版**：Redis 主命令基于纯内存 + 单线程 Reactor（`epoll`/`kqueue`）避免上下文切换与锁开销 + 高效数据结构（SDS/跳表/压缩列表）。穿透：缓存空值或布隆过滤器；击穿：互斥重建或逻辑过期；雪崩：TTL 加随机抖动、高可用哨兵/集群与限流降级。

**Q47. 设计一个 $O(1)$ 的 LRU 缓存思路？**
- **秒懂版**：一本按“刚用过排最前”放的链条，加上一张瞬间找到每个人位置的哈希表！
- **专业版**：双向链表维护访问时序（头新尾旧）+ `unordered_map` 存 `key -> list::iterator`。`get`/`put` 命中时用 `splice` $O(1)$ 移到链表头，容量满时 $O(1)$ 淘汰链表尾并同步从哈希表删除。完整源码见附录 B3！

**Q48. 线上进程 CPU 突然飙到 100% 怎么排查？**
- **秒懂版**：先找哪个进程 → 再找哪条线程 → 看这条线程正在哪个函数死转！
- **专业版**：① 若影响线上先限流/重启/回滚止血 ② `top` 锁定高 CPU 进程 PID ③ `top -Hp <PID>` 定位高耗线程 TID ④ 用 `perf top -p <PID>` / `perf record -g` 生成火焰图，或 `gdb -p` / `pstack` 检查热点线程调用栈，排查死循环、正则回溯、频繁 GC/锁自旋或异常重试风暴。

**Q49. 线上内存持续上涨（疑泄漏）怎么查？**
- **秒懂版**：看 `RSS` 趋势确认真涨 → 测试环境挂 ASan 或 Heap Profiler 抓谁只借不还，也查一下缓存有没有设上限！
- **专业版**：区分真泄漏（未释放对象）与逻辑增长（无界队列/无 TTL 缓存/内存池不归还 OS）。先用测试流量挂 ASan/LSan、Valgrind 或 jemalloc/tcmalloc heap profiler 抓取分配栈热点，结合业务日志核查容器容量上限。

**Q50. 你项目里遇到最难的一个 Bug 是什么？（面试万金油回答公式）**
- **秒懂版**：别只说“语法写错了”！挑一个真正动了脑筋的并发、内存、编码或网络坑，按 4 步讲出来最加分！
- **专业版**：**① 现象**（压测/运行偶现什么报错或卡顿）→ **② 排查过程**（怎么用 ASan/TSan/GDB/LLDB/`curl`/抓包一步步缩小范围）→ **③ 根因**（底层机制为什么出问题）→ **④ 修复与沉淀**（改了什么、补了什么回归单测/CI 防止再犯）。

---

## 附录 F：双轨周计划学习打卡表、经典书单与 5 大避坑指南

> 零基础最怕“不知道这周该学啥”。按你每天能挤出的时间，二选一跟着打卡就行（HTML 版支持每周复选框存档！）。

### F1：脱产高强度版（24 周 / 约 6 个月，每天 6–8 小时）

- **第 1–2 周**：阶段 1–2（第 1–16 课）——装好环境、亲手敲完计算器/猜数字/待办清单（不抄！）
- **第 3 周**：阶段 3（第 17–22 课）——把练习传上 GitHub、熟悉终端（WSL2 / macOS Zsh / PowerShell）和 AI 审查
- **第 4–6 周**：阶段 4（第 23–32 课）——攻克指针/引用/`const`/RAII/智能指针/多态，手敲附录 B1 与 B2！
- **第 7–8 周**：阶段 5（第 33–42 课）——多文件 + CMake + 持久化待办 + 迷你日志器 + 小工具
- **第 9–12 周**：阶段 6（第 43–53 课）——按题型刷 **LeetCode 高频 100 题** + 练熟牛客 ACM 输入输出 + 手敲附录 B3（LRU）
- **第 13–15 周**：阶段 7（第 54–66 课）——四大件 + `curl`/抓包/`strace` + SQLite 实操
- **第 16–18 周**：阶段 8–9（第 67–87 课）——现代特性、多线程、Sanitizers、性能剖析、跨平台与单测 CI
- **第 19 周**：完成 **1 号王牌项目**（附录 B4/B5 扩展：线程池 + 异步滚动日志库 + GTest + ASan/TSan + Benchmark + README）
- **第 20–22 周**：阶段 10 五选一深学 3 课 + 完成 **2 号方向项目**（如 `epoll`/`kqueue` 服务器、Qt+SQLite 工具、STM32 采集板等）
- **第 23–24 周**：阶段 11（第 104–108 课）+ 附录 E（50 题口述过 2 遍）+ 改简历 + 开始分批投递并复盘面经！

### F2：业余稳健版（52 周 / 约 12 个月，每天 2–3 小时）

- **第 1–4 周**：阶段 1–2（第 1–16 课），周末专做计算器/猜数字/待办清单
- **第 5–6 周**：阶段 3（第 17–22 课），学会每天 `git commit` 存档
- **第 7–12 周**：阶段 4（第 23–32 课），慢一点吃透内存、引用、指针、RAII、多态与 B1/B2
- **第 13–16 周**：阶段 5（第 33–42 课），搭建规范 CMake 工程并跑通文件存档与迷你日志器
- **第 17–24 周**：阶段 6（第 43–53 课），每天 1–2 道 LeetCode，累积 **120–180 题** + 熟练 ACM 模式
- **第 25–30 周**：阶段 7（第 54–66 课），四大件配合抓包、SQLite、`top`/`strace` 边看边试
- **第 31–36 周**：阶段 8（第 67–78 课），移动语义、多线程、内存模型、安全与开源协议
- **第 37–40 周**：阶段 9（第 79–88 课），Sanitizers、Benchmark、CI，打磨完成 **1 号王牌项目**
- **第 41–46 周**：阶段 10 坚定选 1 个方向深挖 3 课并完成 **2 号求职项目**
- **第 47–52 周**：阶段 11 + 附录 E 刷熟 50 题 + 模拟面试 + 投递复盘拿到第一份 Offer！

### F3：分阶段经典书单与新手 5 大避坑指南

- **零基础起步**：本手册 + **`learncpp.com`** + 轻快概览 **《A Tour of C++》**
- **进阶与字典**：**《C++ Primer（第 5 版）》**（当字典查，别从第 1 页背到最后）、**《Effective Modern C++》**、**《算法图解》**
- **并发与底层**：**《C++ Concurrency in Action》**、**《深入理解计算机系统（CSAPP）》**
- **权威字典**：**`cppreference.com`**（含 C++11–23 每个函数示例）
- **5 大避坑铁律**：① **30% 看 + 70% 亲手敲代码改 Bug** ② 别钻无营养偏门语法（如 `i++ + ++i`） ③ 别只背语法忽视 Git/CMake/调试/Linux/安全 ④ 阶段 10 **一定坚定五选一做深** ⑤ 别等“全部学透才做项目”，边学边做最快！

---

## 附录 G：一页打印级全平台速查小抄（Win / Mac / Linux · 2026 年 12 月版）

### G0：2026 年 12 月主流三平台工具链版本基线
| 平台 | 最新主流系统 / IDE | 主流编译器 | GitHub Actions Runner |
| :--- | :--- | :--- | :--- |
| **Windows** | Windows 11 / Server 2025 · **Visual Studio 2026（18.13.x）** | MSVC（支持 C++20/23） | `windows-latest`（默认 VS 2026；旧用 `windows-2022`；ARM 用 `windows-11-arm`） |
| **macOS** | **macOS Tahoe（26.x）** · **Xcode 27（27.3）** | Apple Clang（`clang++` / `lldb`） | `macos-latest`（macOS 26 ARM64 + Xcode 27+；Intel 用 `macos-15-intel`） |
| **Linux** | **Ubuntu 26.04 LTS**（Resolute Raccoon，2026.04） | **GCC 16** / **LLVM·Clang 23** | `ubuntu-latest`（Ubuntu 26.04 x64；ARM 用 `ubuntu-26.04-arm`） |
| **通用工具** | **CMake 4.5.2**（范围写 `3.20...4.0`） | **GoogleTest `v1.18.0`** | **`actions/checkout@v7`** |

### G1：编译器、调试与符号排查对照
| 场景 | Windows (MSVC) | macOS (Clang / Apple Silicon·Intel) | Linux / WSL2 (GCC) |
| :--- | :--- | :--- | :--- |
| 编译运行单文件 | `cl /std:c++20 /W4 /utf-8 /EHsc a.cpp` | `clang++ -std=c++20 -Wall -Wextra a.cpp -o a && ./a` | `g++ -std=c++20 -Wall -Wextra a.cpp -o a && ./a` |
| 开调试模式 | VS 选 `Debug` (`/Zi /Od`) | `clang++ -g -O0 a.cpp -o a` | `g++ -g -O0 a.cpp -o a` |
| 开 ASan + UBSan | `/fsanitize=address` | `-fsanitize=address,undefined -fno-omit-frame-pointer` | `-fsanitize=address,undefined -fno-omit-frame-pointer` |
| 命令行调试器 | VS GUI (`F9`/`F5`/`F10`/`F11`) | `lldb ./a` (`b`/`r`/`n`/`p`/`bt`/`q`) | `gdb ./a` (`b`/`run`/`n`/`p`/`bt`/`q`) |
| 查依赖动态库 | `dumpbin /dependents a.exe` | `otool -L ./a` | `ldd ./a` |
| 查导出符号 | `dumpbin /symbols a.obj` | `nm -gC a.o` | `nm -C a.o` / `readelf -s ./a` |
| 高并发 IO 模型 | `IOCP` | `kqueue` | `epoll` |
| Socket API | Winsock2 (`ws2_32.lib`) | POSIX Socket | POSIX Socket |
| 常用包管理 | `vcpkg` | `Homebrew` (`brew install`) / `vcpkg` | `apt` / `dnf` / `vcpkg` |

### G2：Git + CMake + 性能体检常用 1 行命令
```bash
# CMake 跨平台通用三板斧（Win / Mac / Linux 一模一样！CMake 4 编老库报错加 -DCMAKE_POLICY_VERSION_MINIMUM=3.5）
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug    # 配置（想测速改 Release！）
cmake --build build -j                          # 多核并行编译
ctest --test-dir build --output-on-failure      # 跑全部单元测试

# Git 高频日常
git status  |  git diff  |  git log --oneline --graph -10
git switch -c feat/name  |  git add -A  |  git commit -m "clear message"
git pull --rebase  |  git push -u origin feat/name

# 常用 C++20 小口诀
const int* p1;        // 左定值：不能改 *p1，可改 p1
int* const p2 = &x;   // 右定向：不能改 p2，可改 *p2
std::cout << '\n';    // 永远优先用 '\n'，少用刷新缓冲的 std::endl
```

---

## 附录 H：Windows / macOS / Linux 三平台环境搭建完全指南

> 不管你手里是 Windows 笔记本、MacBook（M1/M2/M3/M4 或 Intel），还是 Linux/Ubuntu，照着自己那一节做 10 分钟就能亲手编译跑通配套 **`exercises/`** 里的全部练习！

### H1：Windows（零基础最推荐双方案）

**方案 1：Visual Studio Community 2026（最省心，点按钮就跑！老机子用 2022 也完全通用）**
1. 搜索并下载免费的 **Visual Studio Community 2026**（注意不是 VS Code！）。
2. 安装界面勾选 **“使用 C++ 的桌面开发”**（含 MSVC 编译器 + CMake 工具 + Windows SDK）。
3. **打开配套练习**：打开 VS → “打开本地文件夹” → 选中 `C:\Users\11154\.gemini\antigravity\scratch\cpp-zero-to-job\exercises` → 等顶部出现目标下拉框，选 `01_hello_utf8.exe` 点绿色运行按钮！
4. **命令行编译（PowerShell 里想用 `cmake` / `cl`）**：从开始菜单打开 **“x64 Native Tools Command Prompt for VS”**，进入 `exercises` 目录执行：
   ```bash
   cmake -S . -B build
   cmake --build build --config Debug
   .\build\Debug\01_hello_utf8.exe
   ```

**方案 2：VS Code + WSL2（学 Linux 后端开发强烈推荐！）**
1. 管理员身份打开 PowerShell，敲 `wsl --install`，重启后打开开始菜单里的 **Ubuntu** 设置用户名和密码。
2. 在 Ubuntu 里安装全套工具：
   ```bash
   sudo apt update && sudo apt install -y g++ clang gdb cmake ninja-build git python3 libsqlite3-dev
   ```
3. 装好 VS Code 并装上微软官方插件 **WSL** 与 **C/C++**，在 Ubuntu 终端进入项目敲 `code .` 即可无缝写代码 + 调试！

**Windows 常见安装坑**：
- 项目文件夹路径**别带中文或空格**（如放 `C:\code\cpp`）；
- 控制台打印中文乱码 → 确认源码保存为 **UTF-8**，MSVC 编译加 `/utf-8`（配套 `CMakeLists.txt` 已自动为你配好！）。

---

### H2：macOS（Apple Silicon M 系列 / Intel 全部适用！最新 macOS 26 Tahoe + Xcode 27）

1. **打开“终端”（Terminal，按 `Cmd + 空格` 搜 `Terminal`）**，安装苹果官方命令行开发工具（自带 `clang++`、`lldb`、`git`、`make`；如需完整 IDE 可装 **Xcode 27**，需 macOS 26.6+）：
   ```bash
   xcode-select --install
   # 验证安装成功：
   clang++ --version
   ```
2. **安装 Homebrew（Mac 程序员神器）并用它装 CMake / Ninja**：
   - 前往官网 `brew.sh` 复制最新安装命令在终端执行；
   - Apple Silicon（M1–M4）装完记得按屏幕提示把 `/opt/homebrew/bin` 加进 `~/.zprofile`；
   - 安装常用工具：
     ```bash
     brew install cmake ninja python3 sqlite
     ```
3. **选一个顺手编辑器**：
   - 轻便推荐：**VS Code** + 插件 **C/C++**、**CMake Tools**、**CodeLLDB**（Mac 上用 LLDB 调试最稳！）；
   - 一站式推荐：**CLion**（或苹果自带免费 **Xcode**，新建 `macOS → Command Line Tool → C++`）。
4. **一键编译跑通配套 `exercises/`（含 Mac 专属 `14_kqueue_echo_macos`！）**：
   ```bash
   cd ~/path/to/cpp-zero-to-job/exercises
   cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug
   cmake --build build
   ./build/01_hello_utf8
   ./build/05_mystring_rule5
   ```
5. **macOS 常见小坑**：
   - 苹果自带 `g++` 命令其实是指向 `clang++` 的别名！如果以后遇到个别 Linux 专属代码（如 `<sys/epoll.h>`），请直接用 `14_kqueue_echo_macos.cpp` 或装 **OrbStack / Docker** 跑一个 Linux 容器练 `epoll` 和 `perf`！
   - 若要用 `gcc` 调试或 `gdb`（M 系列 Mac 签名很麻烦），**强烈建议直接用自带的 `lldb`！**
   - 启用 AddressSanitizer 只需在 CMake 加上 `-DENABLE_ASAN=ON`！

---

### H3：Linux（Ubuntu 26.04 LTS / 24.04 / Debian / Arch 等）

```bash
# Ubuntu 26.04 LTS / Debian（2026 年底最新 GCC 16 / Clang 23 主线，发行版默认自带较新版本即可）
sudo apt update && sudo apt install -y g++ clang gdb cmake ninja-build git python3 libsqlite3-dev

# 编译并跑通配套 exercises/（含 Linux 专属 13_epoll_echo_linux！）
cd /path/to/cpp-zero-to-job/exercises
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug -DENABLE_ASAN=ON
cmake --build build
ctest --test-dir build --output-on-failure
```

> **下一步行动**：环境装好后，立刻打开 `exercises/README.md`，亲手把 `01_hello_utf8` 编出来跑一遍——看到屏幕印出 **`你好，C++ 世界！`** 的那一刻，你就正式是一名写 C++ 的人啦！
