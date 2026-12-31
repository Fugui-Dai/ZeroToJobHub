# FPGA 与 Verilog/SystemVerilog 数字逻辑开发实战：FSM、跨时钟域 CDC、时序收敛与 AXI（32 课 + 3 附录）


> **课程定位**：这是一门面向嵌入式工程师、电子/自动化/计算机专业学生与准数字 IC 前端工程师的 **RTL 硬件工程实战课**。它不把 Verilog 当成另一门“语法怪异的 C 语言”，而是从真实硅片结构（LUT、FF、BRAM、DSP48、时钟树）出发，系统讲解并行思维、可综合编码规范、FSM 与流水线、跨时钟域 CDC / 格雷码异步 FIFO、静态时序分析 STA 与 XDC/SDC 约束，直到 AXI4 总线、Verilator 极速仿真与上板 ILA 调试闭环。前置建议先了解基础电路与二进制概念（可先读 [《低压电子电路基础》](../electronics-circuits-foundation/电子电路与电工基础_芯片单片机物联网无人机必修.html) 或 [《半导体芯片与开发板》](../semiconductor-chip-dev-course/半导体芯片开发_FPGA与主流开发板教程.html)）。

> **实验与工具合规边界**：本课程所有语法与工程流程优先兼容 **100% 合法开源工具链**（`Verilator`、`Icarus Verilog`、`Yosys`、`nextpnr`、`GTKWave`）与各厂商官方免费/正版授权版本（如 AMD Vivado ML Standard 免费版、Intel Quartus Prime Lite、Lattice Radiant/Diamond 授权、高云 Gowin EDA、安路 TD 合法授权），**严禁使用破解软件、非授权 License 或盗版 IP 核**。上板硬件实验仅限低压直流开发板（常见 `3.3V / 5V / 12V` USB 或稳压适配器供电），**接线前务必核对原理图与 XDC/约束文件中的 `IOSTANDARD` 与目标 Bank 供电电压（`1.2V / 1.5V / 1.8V / 2.5V / 3.3V`）**，禁止将 `5V` 信号直连 `3.3V` 或 `1.8V` FPGA 引脚，以免永久击穿 IO Bank；带电严禁拔插 FMC / PMOD / 排线接口。


> **主流开发工具 / IDE**：Vivado / Quartus / Verilator + VS Code（Verilog/SystemVerilog 插件）（勿用系统记事本写 RTL）。

## 阶段一：硬件并行思维、FPGA 架构与工具链全景（第 1–6 课）

### 第 1 课 `【零基础必修】` FPGA 实验室全景与课程路线
#### 核心内容

**一句话：FPGA 实验室全景与课程路线。**

- 初次接触 FPGA 时（现场可编程门阵列，Field-Programmable Gate Array），容易产生两种极端印象：要么把它当成“贵一点的 STM32 单片机”，要么觉得它是“只有资深数字 IC 博士才能碰的神秘黑盒”。
- 其实用一句大白话就能讲清 FPGA 的位置：**单片机是“一条流水线按顺序执行软件指令”，而 FPGA 是“一块空白的乐高数字电路底板，你用硬件描述语言把专用的电路结构直接焊出来”**。

- 举个最直观的例子：你要同时采集 16 路超声波回波、对 4 路高清视频流做实时边缘检测，或者以 100 MHz 的固定节奏产生精准相移 PWM（脉宽调制调速/调压） 波形。
- CPU 或 MCU 只能靠定时器中断和任务调度轮流伺候，路数一多就会抖动、丢拍；FPGA 则可以在硅片内部同时摆出 16 套独立计数器、4 条独立视频流水线，它们共享或各自拥有时钟心跳，**每个时钟上升沿全部并行推进一次，彼此互不抢占**。

这就是硬件在确定性延迟（Deterministic Latency）和并行吞吐（Parallel Throughput）上不可替代的价值。

本课程共 **5 个阶段、32 课 + 3 个速查附录**，沿着一条真实工业级交付主线推进：
1. **阶段一（第 1–6 课）**：建立硬件并行直觉，拆解 FPGA 内部硅片资源，跑通“RTL → 仿真 → 综合 → 布局布线 → STA → 比特流”全链路，夯实补码与定点数算术；
#### 核查与边界

2. **阶段二（第 7–13 课）**：掌握可综合 Verilog-2001 / SystemVerilog 核心规范，用铁律杜绝阻塞/非阻塞混用、意外锁存器与位宽陷阱，完成 UART/SPI/消抖/PWM 与自检 Testbench；
3. **阶段三（第 14–20 课）**：攻克工业核心模块——三段式安全 FSM、带反压的流水线 Skid Buffer、LUTRAM/BRAM 推断、定点 DSP（MAC/FIR/DDS/CIC）、时钟树 BUFG 与高速 DDR/LVDS IO；
4. **阶段四（第 21–26 课）**：跨过初中级工程师核心难点——亚稳态、单比特 CDC、格雷码异步 FIFO、复位域跨越 RDC、STA 时序余量数学与 XDC/SDC 约束工程；
5. **阶段五（第 27–32 课）**：掌握时序收敛 6 大刀法、AXI4-Lite/Stream/Full 协议家族、SoC FPGA（PS+PL）与 ILA 在线抓波，最终完成端到端流式信号管线与 10 道高频面试题。

学完本课后，建议先把下面这个**离线交互实验台**收藏在脑海里：它覆盖了本课程最核心的三大工程算账工具——**STA 建立/保持余量计算器、格雷码异步 FIFO 最小深度估算器、以及综合/CDC/上板调试诊断树**。后面讲到相关章节时，你可以随时拉回这里代入数字验证直觉。

<!-- WIDGET:fpga_timing_lab -->
### 第 2 课 `【零基础必修】` 硬件并行思维 vs 软件顺序执行：为什么 Verilog 不是 C 语言

有软件编程背景的读者刚写 Verilog 时，90% 的错误都源于同一个思维惯性：**下意识觉得代码是从上到下“一行行依次执行”的**。但在可综合 RTL（Register Transfer Level，寄存器传输级）世界里，你写的不是“步骤清单”，而是**电路连线图（Netlist）**。

对比下面两段看起来极像的代码，先看 C 语言逻辑：

```c
// C 语言：CPU 一条一条指令按顺序改写内存
int tmp = a;
a = b;
b = tmp; // 执行完后 a 和 b 完成交换
```


再看 Verilog 的可综合时序逻辑：

```verilog
// Verilog：描述两个物理 D 触发器，在同一个时钟上升沿同时锁存
always @(posedge clk) begin
    a <= b;
    b <= a;
end
```


在 FPGA 芯片里，这段 Verilog 综合出来的并不是“先算第一行再算第二行”，而是**两颗并排放置的 D 触发器（Flip-Flop）**：触发器 A 的输入端 `D` 连着触发器 B 的输出端 `Q`，触发器 B 的 `D` 连着 A 的 `Q`，两颗触发器的时钟脚 `CK` 接在同一根全局时钟线上。

时钟上升沿到达时，两颗触发器同时采样对方“上升沿之前那一刻的旧值”，于是不需要任何中间变量 `tmp`，`a` 与 `b` 就完成了物理交换。

再看更典型的差异——**`if / else` 和 `for` 循环在硬件里是什么**：
- 软件里的 `if / else` 是**跳转分支**，CPU 同一时刻只执行其中一个分支；硬件里的 `if / else`（组合逻辑）通常是把两个分支的电路**全部造出来**，再用一个**多路选择器（MUX）**挑出最终送往输出的那一路。
- 软件里的 `for (i = 0; i < 8; i++)` 是**时间上的循环**，耗费 8 轮时间；可综合 RTL 里的 `for` 循环或 `generate for` 是**空间上的展开**——综合器直接复制 8 份相同的硬件电路并排摆开！如果你写一个 `for (i = 0; i < 10000; i++)` 去做累加，综合器会试图展开一万级加法器链，直接把芯片面积爆掉或综合卡死。

建立硬件思维只需要记住三句口诀：
1. **`assign` 和组合块 = 焊在板上的导线与逻辑门**：输入一变，经过门延迟后输出跟着变，彼此全部同时通电工作。
2. **`always @(posedge clk)` = 带节拍器的触发器阵列**：所有寄存器在同一拍边沿齐步更新，中间没有任何先后次序。
3. **写代码前先在草稿纸上画框图**：只要你能画出“哪几个信号是触发器、中间穿过什么算术/MUX、时钟和复位从哪来”，你的 Verilog 一定干净又好收敛。

### 第 3 课 `【核心必学】` 拆开 FPGA 看内部：LUT4/LUT6、触发器、进位链、BRAM、DSP48 与互连网格
#### 核心内容

**一句话：LUT4/LUT6、触发器、进位链、BRAM、DSP48 与互连网格。**

要写出又快又省资源的 RTL，必须知道综合器到底把你的代码塞进了硅片里的哪些积木。现代主流 FPGA 不是由零散的“与门、或门、非门”堆出来的，而是由以下 **6 类硬核积木** 和一张规模庞大的 **可编程互连开关矩阵（Routing Fabric）** 组成：

> 🖼️ **配图占位（P-482）**：`assets/illustrations/fpga-verilog-digital-ic-basics-course/01-fpga-lut-ff-routing-fabric.webp`（16:9）—— 可编程逻辑门阵列查找表、触发器、块内存、DSP 与可编程互连网格图。

1. **LUT（Look-Up Table，查找表）**：这就是 FPGA 实现任意组合逻辑的灵魂。一颗 `LUT4`（常见于 Lattice、高云等中低端芯片）本质上是一块 `16 × 1 bit` 的微型配置 SRAM，能实现任意 4 输入布尔函数；一颗 `LUT6`（AMD/Xilinx 7 系列、UltraScale 等主力架构）则是 `64 × 1 bit` 真值表，能实现任意 6 输入逻辑函数（或拆成两个共享输入的小 `LUT5`）。当你写 `assign y = (a & b) | (~c & d);` 时，芯片里并没有真的切换出一颗与门和一颗或门，而是把这张真值表的 `0/1` 结果写进 LUT 的配置位里。
2. **Flip-Flop（触发器，FF）**：每颗 LUT 旁边都紧贴着 1～2 颗 D 触发器（支持可选时钟使能 `CE`、同步/异步置位复位 `S/R`）。因为 FF 就在 LUT 隔壁，所以走“LUT → 同 Slice 的 FF”这段线几乎零延迟；这也是**多插寄存器（流水线）在 FPGA 里往往比你想象中更便宜**的根本原因！
3. **Carry Chain（高速专用进位链）**：如果用普通 LUT 和开关矩阵去做 32 位加法器，进位信号得一路穿墙跨线，慢得离谱。因此 FPGA 在相邻逻辑单元之间竖向铺设了硅片硬连线的专用进位链（如 Xilinx 的 `CARRY4/CARRY8`），让 32 位、64 位加减法和比较器跑得飞快。
4. **BRAM（Block RAM，块随机存储器）**：如果你需要缓存几 KB 到几 MB 的图像行缓存、FIFO 或查找表，绝不能拿 Flip-Flop 硬搭（会耗尽全片寄存器）。FPGA 芯片内嵌了成排的硬核双口 SRAM 块（如 AMD 的 `RAMB18E1 / RAMB36E1`，每块 18 Kb 或 36 Kb；Intel 的 `M20K`；高云/安路的 `BSRAM`），支持读写独立时钟（真双口 TDP）、独立位宽和硬件级联。
5. **DSP 切片（如 AMD `DSP48E1/E2`）**：专用于高速数字信号处理的硬核模块，内部固化了预加器、有符号乘法器（如 `25×18` 或 `27×18` 位）和 `48` 位累加器，以及多级内部流水线寄存器。用它做 FIR 滤波、FFT、矩阵乘加，频率动辄 `350–600 MHz`，且几乎不占 LUT。
6. **时钟管理与可编程互连（MMCM/PLL + Switch Matrix）**：芯片内嵌专用低抖动锁相环生成多路时钟，并通过全局金属时钟树 `BUFG` 分发到全片 FF，避免偏斜。占芯片硅片面积和功耗大头的，往往反而是把上述所有模块连起来的**可编程布线矩阵**——所以工程上常说“**FPGA 跑不快，往往不是逻辑算得慢，而是布线绕太远（Route Delay 占了 60%–70%）**”。

| FPGA 内部资源 | 典型单块容量 / 规格 | 擅长场景 | 新手常见误用 |
| --- | --- | --- | --- |
| `LUT4 / LUT6` | `16×1` / `64×1 bit` | 组合逻辑、MUX、小位宽译码、分布式 LUTRAM | 大位宽乘法全用 LUT 拼，资源开销激增 |
| `Flip-Flop (FF)` | 1 bit / 颗，带 CE/R/S | 流水线打拍、FSM 状态、计数器 | 用 FF 阵列硬做 4KB 以上 FIFO |
| `Carry Chain` | 专用竖向硬连线 | 多位加减法、计数器、大小比较 | 手动拆成低效串行级联逻辑 |
| `BRAM` | `18Kb / 36Kb / 20Kb` | 大深度 FIFO、视频行缓存、ROM 系数表 | 异步读端口导致工具无法推断出 BRAM |
| `DSP48 / DSP` | `25×18` 乘 + `48` 位累加 | MAC、FIR、CIC、高速数控运算 | 忘记打入输出寄存器，拖垮 Fmax |
#### 核查与边界

| `IOB + SerDes` | 支持 DDR/LVDS/多电压 | 外部高速接口、ADC/DAC、DDR 控制器 | 忽略 Bank 电压或忘记用 IDDR/ODDR |
### 第 4 课 `【零基础必修】` 主流 FPGA 生态与 0 元开源工具链：Verilator、Yosys、NextPNR 与 GTKWave

选对平台和工具链，能省掉一半弯路。目前工程界主流 FPGA 生态按市场和上手门槛大致分为四大阵营：

- **AMD（原 Xilinx）**：全球高端与工业主流生态（Artix-7、Kintex-7、Zynq-7000、UltraScale+），配套 `Vivado` 工具链成熟度最高、资料最多，免费 Standard 版已覆盖入门到中大型 7 系列及部分 Zynq 器件，是国内求职最通用的敲门砖。
- **Intel（原 Altera）**：老牌强厂（Cyclone IV/10、Arria 10、Agilex），高校教学与通信行业存量巨大，配套 `Quartus Prime Lite` 免费版支持 Cyclone 系列；需要注意其综合报告和 SDC 约束语法与 Vivado 高度相通。
- **Lattice（莱迪思）**：主打低功耗、小封装与边缘接口（iCE40、ECP5、Nexus）。它最大的惊喜是对**纯开源工具链支持最成熟**，只需几十元到一两百元的一块 iCE40/ECP5 板子，就能全程在 Linux/macOS/Windows 下零授权跑通全流程。
- **国产主力（高云 Gowin / 安路 Anlogic / 紫光同创 Pango 等）**：近年在工业控制、显示接口、车规及国产替代中增长极快（例如 Gowin Tang Nano 系列性价比极高、开源工具链 `Project Apicula` 也支持部分高云型号）。

如果你今天想 **0 元合法起步**，最推荐的工业级开源黄金组合是：**`Verilator`（极速仿真 + 严格 Lint）+ `Icarus Verilog`（标准教学仿真）+ `GTKWave`（波形查看器）+ `Yosys`（RTL 综合）+ `nextpnr`（布局布线）**。

```bash
# 1. Ubuntu / Debian 一键安装开源 FPGA 与仿真工具链（或 Windows 使用 OSS CAD Suite 便携包）
sudo apt install -y verilator iverilog gtkwave yosys nextpnr-ice40 fpga-icestorm

# 2. 用 Verilator 做最严格的静态语法与可综合检查（比普通编译器挑刺狠十倍）
verilator --lint-only -Wall --top-module my_top rtl/my_top.sv

# 3. 用 Icarus Verilog 编译运行 Testbench 并打开 GTKWave 看波形
iverilog -g2012 -o sim.out rtl/my_top.sv tb/tb_my_top.sv
vvp sim.out
gtkwave wave.vcd
```


Windows 用户若不便使用 WSL2 编译，可以直接从 YosysHQ 官方 GitHub Releases 下载 **`OSS CAD Suite`** 便携压缩包，解压后一条命令就能同时拥有上述全部开源 EDA 工具，无需破解、无需注册、零版权风险。

### 第 5 课 `【核心必学】` 从 RTL 到 Bitstream 全流程：Lint、仿真、综合、布局布线与 STA

很多初学者以为“点一下 Vivado 左边那个 Generate Bitstream 按钮就完事了”，一旦报错就抓瞎。把这条工业流水线拆开看清每个阶段的输入、输出与检查门槛，你排错的速度会快一个数量级：

1. **RTL Lint（静态代码体检）**：相当于软件开发里的 `clang-tidy`。不跑仿真、不耗几分钟综合，几秒内就把位宽不匹配、组合环路、未连接端口、意外 Latch、悬空信号全部抓出来。**好习惯：每次改动 RTL 先过 `--lint-only -Wall`，告警清零再往下走。**
2. **功能仿真（Behavioral Simulation）**：用 Testbench 给待测模块（DUT）灌入正常激励、边界条件与随机激励，验证逻辑行为是否符合协议预期。记住：**此阶段默认所有门和线都是零延迟，仿真通过绝对不代表上板能跑通！**
3. **逻辑综合（Synthesis）**：综合器读取 RTL 代码与目标芯片器件库，翻译并化简成由 `LUT`、`FF`、`BRAM`、`DSP48` 和网表连线组成的**门级网表（Netlist）**。这一步要重点看资源利用率报告（Utilization）和关键告警（尤其 `latch`、`multi-driven net`、`black box`、被优化掉的大块逻辑）。
4. **布局布线（Implementation / Place & Route, P&R）**：
   - **布局（Place）**：决定网表里的每一颗 LUT、FF 和 BRAM 具体坐在硅片网格的哪个坐标 `(X, Y)` 上；
   - **布线（Route）**：在有限的金属开关通道里把成千上万条连线接通，同时尽量满足你的时钟周期约束。
5. **静态时序分析（STA, Static Timing Analysis）**：工具在**不运行任何测试向量**的前提下，穷举芯片里所有合法的寄存器到寄存器、输入到寄存器、寄存器到输出路径，在慢角（Slow Corner，低温/高温最慢延迟）查**建立时间 Setup Slack**，在快角（Fast Corner，最快延迟）查**保持时间 Hold Slack**。只要 **WNS（最差建立负余量）≥ 0** 且 **WHS（最差保持负余量）≥ 0**，时序才算收敛。
6. **比特流生成与下载（Bitstream Generation）**：把布局布线后的开关配置矩阵压缩打包成 `.bit`（SRAM 型掉电丢失）或固化到外部 Flash 的 `.bin / .mcs`（上电自动加载）。

| 流程阶段 | 常见输入 | 核心产出 | 必查验收指标 |
| --- | --- | --- | --- |
| `Lint` | `.v / .sv` | 静态告警清单 | 零位宽截断、零 Latch、零未驱动 |
| `Sim` | RTL + Testbench | `.vcd / .fst` 波形与日志 | Scoreboard 零 Error、覆盖边界场景 |
| `Synthesis` | RTL + 器件型号 | 门级网表 + 利用率 | 无异常优化、无 Latch、BRAM/DSP 正确推断 |
| `P&R` | 网表 + `.xdc/.sdc` | 物理实现网表 | 无布线拥塞、IO Bank 电压匹配 |
| `STA` | 物理延迟 + 时钟约束 | Timing Summary | `WNS ≥ 0`、`WHS ≥ 0`、`TNS = 0`、`THS = 0` |
| `Bitstream` | 实现结果 | `.bit / .bin` | 上板前确认引脚约束与电压无误 |

### 第 6 课 `【核心必学】` 布尔代数、补码有符号运算与定点 Q 格式算数
#### 核心内容

**一句话：布尔代数、补码有符号运算与定点 Q 格式算数。**

- 在 FPGA 里算数学，绝不像 C 语言那样随手写个 `float` 或 `double`——一颗单精度浮点乘法器就要吞掉好几百甚至上千个 LUT 加上多拍流水线。 绝大多数数字信号处理、电机控制与图像滤波，都必须依赖 **二进制补码（Two's Complement）** 和 **定点数（Fixed-Point Q 格式）**。

先掌握**有符号补码与位宽扩展**：
- 一个 `N` 位有符号补码能表示的范围是 `−2^(N−1)` 到 `2^(N−1) − 1`。例如 `8` 位有符号数范围是 `−128` 到 `+127`；取反加一就是求相反数（注意 `−128` 的相反数 `+128` 在 8 位下会溢出）。
- **加法位宽规则**：两个 `N` 位无符号数相加，最大结果需 `N+1` 位；两个 `N` 位有符号数相加，同样至少预留 `N+1` 位防止溢出。
- **乘法位宽规则**：`M` 位乘 `N` 位，完整无损积需要 `M+N` 位！**特别提醒**：两个有符号 `Q1.7` 数的乘积会得到 `Q2.14`（有两个符号位，高位重复一位冗余符号位），截断回 `Q1.7` 时必须先算清小数点对齐位置。

什么是 **定点数 `Qm.n` 格式**？它其实就是**约定好小数点停在哪个比特之间**，硬件里依然是普通整数加法器和乘法器：
- 总位宽 = `1（符号位） + m（整数位） + n（小数位）`（注：部分教材记作 `Qm.n` 含符号位共计 `m+n` 位，工程注释里务必直接写清总位宽和小数位，例如 **`Q1.15` 表示 16 位有符号数：1 位符号 + 15 位小数**，分辨率 = `2^(−15) ≈ 0.0000305`，范围 `[−1, +0.99997]`）。
#### 核查与边界

- **例子**：想在 FPGA 里算 `y = x × 0.375`（`x` 是 `16` 位有符号音频样本）：把系数 `0.375` 乘以 `2^15 = 32768`，取整得整数 **`12288`**；RTL 里只做一次整数乘法 `x * 16'sd12288`，得到 32 位结果，再**算术右移 `15` 位（`>>> 15`）** 并做**饱和截断（Saturation）** 就得到了精准的 `Q1.15` 结果，几乎零成本。

```systemverilog
// 可综合定点乘法 + 舍入 (Round Half Up) + 饱和截断 (Saturation) 示例
module fx_mul_q15 (
    input  logic signed [15:0] a,     // Q1.15
    input  logic signed [15:0] b,     // Q1.15
    output logic signed [15:0] y      // Q1.15
);
    logic signed [31:0] prod;
    logic signed [31:0] rounded;
    logic signed [16:0] shifted;

    always_comb begin
        prod    = a * b;                        // 范围包含 Q2.30
        rounded = prod + 32'sd16384;            // 加 0.5 LSB (2^14) 实现四舍五入
        shifted = rounded[31:15];               // 保留 17 位用于检查溢出
        if (shifted > 17'sd32767)
            y = 16'sd32767;                     // 正向饱和 (+0.99997)
        else if (shifted < -17'sd32768)
            y = -16'sd32768;                    // 负向饱和 (-1.0)
        else
            y = shifted[15:0];
    end
endmodule
```

> **工程约束**：永远不要直接粗暴写 `prod[30:15]` 来代替饱和处理！一旦 `(-1.0) × (-1.0) = +1.0` 超出 `Q1.15` 上限，直接截断会翻转成 **`-1.0` 最大负数**，在音频里就是一声刺耳的“啪”爆音，在电机控制里就是直接反转飞车。

---
## 阶段二：Verilog/SystemVerilog 可综合编码与仿真验证（第 7–13 课）

### 第 7 课 `【核心必学】` 模块结构、端口规范与 `wire`、`reg`、`logic` 本质辨析

在传统 Verilog-2001 里，新手被问倒的第一道题永远是：“`reg` 难道一定是寄存器（Flip-Flop）吗？”**大错特错！**

`reg` 在 Verilog-2001 里真正的含义仅仅是“**可以在过程块（`always` / `initial`）里被赋值的变量**”：
- 在 `always @(posedge clk)` 里赋值的 `reg`，综合出来才是真正的触发器（Flip-Flop）；
- 在 `always @(*)` 里赋值的 `reg`，如果分支覆盖完整，综合出来**纯粹是组合逻辑连线与 LUT，一颗触发器都不会生成**。
- 而 `wire` 是物理连线，只能由 `assign` 连续赋值或子模块输出端口驱动，不能出现在 `always` 左边。

正因为 `wire` 和 `reg` 的命名极具误导性，现代可综合工程（Vivado、Quartus、Yosys、Verilator 均已良好支持）强烈推荐使用 **SystemVerilog 的 `logic` 类型**作为默认单驱动信号：
- `logic` 既可以写在 `assign` 左边，也可以写在 `always_comb` / `always_ff` 左边，还可以直接接在子模块输出端口上；
- 它唯一的限制是**只允许单一驱动源**——这反而是个巨大福利：当你不小心在两个 `always` 块里重复驱动同一根信号时，编译器会当场报错拦住你，避免上板后出现难以定位的冲突。
- 只有真正需要**多驱动三态总线**（如片外 `I2C SDA` 双向 IO 端口 `inout`）时，才必须用 `wire` 配高阻态 `1'bz`。

```systemverilog
// 现代简洁规范的 SystemVerilog 模块模板（ANSI 风格端口列表）
module counter_en #(
    parameter int WIDTH = 8
) (
    input  logic             clk,
    input  logic             rst_n,     // 低电平有效复位约定加 _n 后缀
    input  logic             en,
    output logic [WIDTH-1:0] cnt,
    output logic             tc         // Terminal Count 计数满指示
);
    always_ff @(posedge clk) begin
        if (!rst_n)
            cnt <= '0;                  // '0 自动全位宽填零，比 8'd0 更适合参数化
        else if (en)
            cnt <= cnt + 1'b1;          // 或 {{(WIDTH-1){1'b0}}, 1'b1}
    end

    assign tc = en && (&cnt);           // 缩减与 &cnt：全为 1 时拉高
endmodule
```


### 第 8 课 `【核心必学】` 阻塞赋值 `=` 与非阻塞赋值 `<=` 铁律：彻底消灭仿真竞争

如果整门课程只能背两条编码铁律，其中一条一定是**阻塞赋值 `=` 与非阻塞赋值 `<=` 的严格分工**。把它们混用，会导致前仿真波形看起来“偶尔对、有时错”，不同仿真器甚至跑出完全不同的结果（Race Condition 仿真竞争）。

先看两者的执行机制：
- **阻塞赋值（Blocking，`=`）**：立刻计算右边并马上更新左边，下一行代码读到的已经是新值。适合用来描述**组合逻辑**。
- **非阻塞赋值（Non-blocking，`<=`）**：在当前时间步里，先把所有语句的右边表达式用“旧值”算好排进更新队列，等整个时间步的求值全部结束，再统一把所有左边触发器同时翻新。它完美对应**物理 D 触发器在时钟上升沿齐步采样**的行为！

用经典移位寄存器对比一眼看穿事故现场：

```verilog
// 【致命错误】时序块里误用阻塞赋值 =
always @(posedge clk) begin
    q1 = d;   // q1 立刻变成 d
    q2 = q1;  // q2 读到了刚改的 q1，也立刻变成 d！两级移位坍塌成一级！
end

// 【唯一正解】时序块里永远使用非阻塞赋值 <=
always_ff @(posedge clk) begin
    q1 <= d;  // 用旧的 d 更新 q1
    q2 <= q1; // 用时钟沿之前旧的 q1 更新 q2，稳稳实现 2 拍延迟！
end
```


请刻在工位显示器边框上的 **Cummings 黄金四准则（可综合 RTL 铁律）**：
1. **时序逻辑（`always_ff @(posedge clk ...)`）内部，一律只用非阻塞赋值 `<=`**。
2. **组合逻辑（`always_comb` / `always @(*)`）内部，一律只用阻塞赋值 `=`**。
3. **同一个 `always` 块内绝不混用 `=` 和 `<=`**（极少数只在 Testbench 里临时计算的局部中间变量例外，但尽量拆分）。
4. **绝不在两个不同的 `always` 块里对同一个变量赋值**（杜绝多驱动 Multi-Driven 冲突）。

只要你 100% 遵守这四条，仿真竞争和前/后仿不一致的问题就能直接砍掉九成。

### 第 9 课 `【核心必学】` 组合逻辑 `always_comb` 与意外锁存器（Latch）清零实战

新手综合工程里最高频的黄标警告，往往长这样：`WARNING: [Synth 8-327] inferring latch for variable 'out_data_reg'`。

- **什么是锁存器（Latch）？** 触发器（FF）只在时钟上升沿采样；而锁存器（Latch）是**电平敏感**的——使能电平有效期间输入一有毛刺就直接透传到输出，使能关闭时才硬记住旧值。
- 在 FPGA 架构里，原生资源是为**边沿触发的 FF** 优化的，用 Latch 不仅浪费布线、透传组合逻辑毛刺，还会让静态时序分析（STA）难以收敛（存在时间借用 Time Borrowing 隐患）。

为什么综合器会“强行推断”出锁存器？原因只有一个：**你写的组合逻辑 `if / else` 或 `case` 没有覆盖所有输入分支，综合器发现“某些情况下你没说输出该是什么，那我只好造个 Latch 帮它记住上一次的值！”**

```systemverilog
// 【反面教材】缺少 else 与 default 分支 -> 同时推断出 sel_out 和 flag 两个 Latch！
always @(*) begin
    case (mode)
        2'b00: begin
            sel_out = a;
            flag    = 1'b1;
        end
        2'b01: begin
            sel_out = b;
            // 惨案：忘了给 flag 赋值！
        end
        // 惨案：漏了 2'b10, 2'b11 和 default！
    endcase
end

// 【满分写法】SystemVerilog always_comb + 块顶部统一赋默认值 + 补齐 default
always_comb begin
    sel_out = '0;     // 顶部统一默认兜底：彻底消灭漏赋值可能
    flag    = 1'b0;
    unique case (mode)
        2'b00: begin
            sel_out = a;
            flag    = 1'b1;
        end
        2'b01: sel_out = b;
        2'b10: sel_out = c;
        default: begin
            sel_out = '0;
            flag    = 1'b0;
        end
    endcase
end
```

这里还要额外夸一下 SystemVerilog 的 **`always_comb`** 相对传统 `always @(*)` 的三大优势：
1. 自动把函数内部读到的信号也加入敏感列表，不会漏信号；
2. 仿真器在 `t = 0` 时刻会自动触发计算一次，避免初始未知态 `X`；
3. 如果你还是不小心写出了推断锁存器的残缺分支，`always_comb` 本身就向工具宣告了“我意图生成纯组合逻辑”，Lint 工具和 Vivado/Verilator 会立刻报出更精准的告警甚至错误！
### 第 10 课 `【核心必学】` 时序逻辑 `always_ff` 与复位策略：同步复位 vs 异步复位同步释放

上电或按复位键时，芯片内部触发器必须回到确定初值，但复位策略选错往往会带来隐蔽的**时序违例和随机启动失败**。工程上主要有三种复位流派，必须看懂各自代价：

1. **同步复位（Synchronous Reset）**：
   `always_ff @(posedge clk) if (!rst_n) q <= '0;`
   - **优点**：完全同步，没有复位毛刺和异步撤销恢复违例（Recovery/Removal）；能干净地被打包进 **DSP48 / BRAM 内部硬核寄存器**（AMD/Xilinx 7 系列及 UltraScale 官方建议数据通路与 DSP/BRAM 优先使用**高电平有效同步复位**或干脆不复位）。
   - **缺点**：复位期间**必须有时钟在跑**；如果时钟本身还没锁相（PLL 未锁定）或已经停振，同步复位无法生效。
2. **纯异步复位（Asynchronous Reset，直接连外部引脚）**：
   `always_ff @(posedge clk or negedge rst_n) if (!rst_n) q <= '0;`
   - **优点**：无时钟也可立即清零状态。
   - **致命隐患**：**异步释放（Deassertion）**！外部按键或复位芯片的释放边沿与 FPGA 内部时钟上升沿完全异步，不同 FF 收到的复位撤销时间存在微秒/纳秒级差异，一部分触发器在当前拍退出了复位、另一部分要等下一拍才退出，直接导致 FSM 分裂和亚稳态。
3. **异步复位、同步释放（Async Assert, Sync Deassert）——工程黄金折中**：
   用两级触发器（Reset Bridge）把异步复位引脚同步到本时钟域：复位**拉下时立刻生效**，复位**撤销时则严格对齐时钟上升沿**释放。

```systemverilog
// 标准 Reset Bridge：异步复位、同步释放（高有效输出 rst_sync，适配 Xilinx/通用同步域）
module reset_sync (
    input  logic clk,
    input  logic arst_n,     // 外部异步低电平复位（或 ~pll_locked）
    output logic rst_sync    // 输出给本时钟域使用的高有效同步复位
);
    (* ASYNC_REG = "TRUE" *) logic [1:0] sync_ff;

    always_ff @(posedge clk or negedge arst_n) begin
        if (!arst_n)
            sync_ff <= 2'b11;           // 异步立即置 1 进入复位态
        else
            sync_ff <= {sync_ff[0], 1'b0}; // 同步两拍平滑释放到 0
    end

    assign rst_sync = sync_ff[1];
endmodule
```


> **资源优化建议**：数据通路寄存器（例如 64 位乘法流水线的中间拍、图像像素移位缓存）如果带着合法的 `valid` 指示信号一路推进，**其实根本不需要连全局复位线**！只复位控制通路（FSM、计数器、`valid`、读写指针），能显著降低复位信号的高扇出（Fanout），让时序轻松收敛。

### 第 11 课 `【进阶精通】` 参数化可复用模块、`generate` 循环与位宽/符号位陷阱

真实项目里不会把 8 位 FIFO、16 位 FIFO、32 位 FIFO 复制粘贴成三份文件。用好 **`parameter`、`localparam`、`$clog2`** 与 **`generate for / if`**，一份干净的 RTL 就能通吃多种规格。

```systemverilog
// 参数化 N 通道饱和累加器：演示 localparam、$clog2 与 generate for
module multi_ch_acc #(
    parameter int CH_NUM  = 4,
    parameter int DATA_W  = 16,
    parameter int ACC_W   = 24,
    parameter bit USE_REG = 1'b1
) (
    input  logic                              clk,
    input  logic                              rst,
    input  logic [CH_NUM-1:0]                 valid_i,
    input  logic signed [CH_NUM-1:0][DATA_W-1:0] data_i,
    output logic signed [CH_NUM-1:0][ACC_W-1:0]  acc_o
);
    // 用 localparam 派生不可被外部覆盖的内部常量
    localparam int IDX_W = (CH_NUM > 1) ? $clog2(CH_NUM) : 1;

    genvar g;
    generate
        for (g = 0; g < CH_NUM; g = g + 1) begin : gen_ch
            if (USE_REG) begin : gen_seq
                always_ff @(posedge clk) begin
                    if (rst)
                        acc_o[g] <= '0;
                    else if (valid_i[g])
                        acc_o[g] <= acc_o[g] + ACC_W'(data_i[g]); // 显式符号扩展
                end
            end else begin : gen_comb
                assign acc_o[g] = ACC_W'(data_i[g]);
            end
        end
    endgenerate
endmodule
```


写参数化代码时，**三大隐蔽位宽与符号位陷阱**几乎每个人都会踩中一次：
1. **无符号与有符号混合运算**：Verilog 规范规定，只要表达式里混入了**任何一个无符号操作数**（比如无符号的 `1'b1`、`8'd5` 或普通的 `logic [7:0]`），整个表达式会**全部按无符号数重新解释**！负数会被解释为大整数。解法：运算前统一用 `$signed(...)` 或全部声明 `signed`。
2. **字面量默认 32 位陷阱**：直接写 `assign y = a + 1;` 在 `Verilator -Wall` 下会报 `WIDTH` 告警，因为 `1` 默认是 32 位整数；应写成 `1'b1` 或 `WIDTH'(1)`。
3. **切片位宽越界与 `for` 循环无符号回绕**：若写 `parameter DEPTH = 1;`，直接算 `$clog2(1)` 结果是 **`0`**，`logic [ADDR_W-1:0]` 就变成了可怕的 `[-1:0]`！务必加保护三目运算 `localparam int ADDR_W = (DEPTH > 1) ? $clog2(DEPTH) : 1;`。

### 第 12 课 `【核心必学】` 写干净的 Testbench：自检 Scoreboard、GTKWave 波形与 Verilator C++ 极速仿真
#### 核心内容

**一句话：写干净的 Testbench。**

- 靠肉眼盯 GTKWave 波形拉来拉去查 10 拍数据还行，一旦项目变成 10 万拍图像流或带随机背压的 AXI 总线，肉眼看波形就等同于大海捞针。
- 专业数字前端的做法是：**写自检（Self-Checking）Testbench——用一个“黄金参考模型（Golden Model）+ Scoreboard”自动逐拍比对，只有出错时才打开波形定位！**

#### 核查与边界

下面是一个简洁的 SystemVerilog 自检 Testbench 骨架（兼容 Icarus Verilog `-g2012` 与 Vivado XSim）：

```systemverilog
`timescale 1ns/1ps
module tb_counter_en;
    logic       clk = 1'b0;
    logic       rst_n = 1'b0;
    logic       en = 1'b0;
    logic [7:0] cnt;
    logic       tc;

    // 100 MHz 时钟（周期 10 ns）
    always #5 clk = ~clk;

    counter_en #(.WIDTH(8)) dut (.*); // .* 自动同名连接

    int errors = 0;
    logic [7:0] exp_cnt = 8'd0;

    // 黄金参考模型与自动检查
    always @(posedge clk) begin
        if (!rst_n) begin
            exp_cnt <= 8'd0;
        end else begin
            // 比对上一拍输出是否与预期一致
            if (cnt !== exp_cnt) begin
                $display("[FAIL] t=%0t got=%0d exp=%0d", $time, cnt, exp_cnt);
                errors++;
            end
            if (en) exp_cnt <= exp_cnt + 8'd1;
        end
    end

    initial begin
        $dumpfile("wave.vcd");
        $dumpvars(0, tb_counter_en);

        repeat (3) @(posedge clk);
        rst_n = 1'b1;
        for (int i = 0; i < 600; i++) begin
            @(negedge clk);              // 故意在下降沿驱动激励，避免与 DUT 上升沿竞争
            en = ($urandom_range(0, 3) != 0);
        end
        @(posedge clk);
        if (errors == 0)
            $display("[PASS] All checks passed!");
        else
            $display("[FAIL] Total errors = %0d", errors);
        $finish;
    end
endmodule
```

- 当仿真周期达到百万拍甚至要模拟整帧 `1920×1080` 视频流时，传统事件驱动仿真器（Icarus/ModelSim）会运行较慢。
- 这时就轮到 **`Verilator`** 登场了：它把你的 RTL 直接编译成高度优化的 **C++ 周期精确模型（Cycle-Accurate Model）**，速度常比普通仿真器快 **10～100 倍**，还能直接无缝对接 OpenCV、Python 或 C 参考模型。

```bash
# 使用 Verilator 生成带 FST 压缩波形（比 VCD 小 10 倍）的可执行仿真程序
verilator --cc --exe --build --trace-fst -Wall -j 0 \
    rtl/counter_en.sv tb/sim_main.cpp -o Vcounter_en
./obj_dir/Vcounter_en
gtkwave wave.fst
```
### 第 13 课 `【核心必学】` 外设 RTL 迷你实战：UART 收发、SPI 主机、按键消抖与 PWM
#### 核心内容

**一句话：学完语法立刻用 4 个经典外设建立工程手感。**

学完语法立刻用 4 个经典外设建立工程手感。它们的共同秘诀是：**全部保持单一主时钟（例如 `50 MHz` 或 `100 MHz`），内部靠“分频计数产生单周期使能脉冲 `tick`”驱动，绝不用分频计数器当新时钟！**

1. **按键消抖（Debouncer）**：外部机械按键进入 FPGA 先过 **2-FF 同步器**（消除亚稳态），再用 `20 ms` 计数器（`50 MHz` 下计数到 `1_000_000`）：只有输入稳定维持新电平满 `20 ms` 才更新 `btn_stable`，并用 `btn_stable & ~btn_stable_d1` 提取干净的单拍按下脉冲 `btn_press`。
#### 核查与边界

2. **可调 PWM（脉宽调制）**：只需要一个自由计数器 `cnt`（`0` 到 `PERIOD-1`）和一个比较器 `assign pwm_out = (cnt < duty);`。若动态修改 `duty`，记得只在 `cnt == 0` 的周期边界加载影子寄存器（Shadow Register），防止当前周期输出毛刺窄脉冲。
3. **SPI 主机（Mode 0, CPOL=0/CPHA=0）**：本质上是一个移位寄存器 + 时钟相位计数器（每半个 SCK 周期翻转一次），上升沿采样 `MISO`、下降沿移出 `MOSI`。写代码时别忘了 `CS_N` 建立时间（拉低至少半个 SCK 后再发第一个沿）。
4. **UART 发送器（Tx, 8N1）与接收器（Rx）**：发送端只需按波特率周期 `DIV = CLK_FREQ / BAUD` 依次发出起始位 `0`、8 个 LSB 先行的数据位、停止位 `1`。接收端的核心绝技是 **`16×` 过采样**：在起始位下降沿检测到 `0` 后，先数 `DIV / 2`（半个比特时间）来到比特正中央复查起始位确认为 `0`，之后每隔整整 `DIV` 拍在每个数据比特的正中心采样，容忍收发双方 ±2% 以上的晶振频偏。

```systemverilog
// 极简可综合 UART 发送器核心骨架 (8N1, 默认 100 MHz -> 115200 bps)
module uart_tx #(
    parameter int CLK_FREQ = 100_000_000,
    parameter int BAUD     = 115_200
) (
    input  logic       clk,
    input  logic       rst,
    input  logic       tx_start,
    input  logic [7:0] tx_data,
    output logic       tx_busy,
    output logic       tx_pin
);
    localparam int DIV = CLK_FREQ / BAUD;
    localparam int CNT_W = $clog2(DIV);

    logic [CNT_W-1:0] baud_cnt;
    logic [3:0]       bit_idx;
    logic [9:0]       shreg; // {stop=1, data[7:0], start=0}

    always_ff @(posedge clk) begin
        if (rst) begin
            tx_busy  <= 1'b0;
            tx_pin   <= 1'b1; // 空闲高电平
            baud_cnt <= '0;
            bit_idx  <= '0;
            shreg    <= 10'h3FF;
        end else if (!tx_busy) begin
            tx_pin <= 1'b1;
            if (tx_start) begin
                tx_busy  <= 1'b1;
                shreg    <= {1'b1, tx_data, 1'b0};
                baud_cnt <= '0;
                bit_idx  <= 4'd0;
                tx_pin   <= 1'b0;
            end
        end else if (baud_cnt == DIV - 1) begin
            baud_cnt <= '0;
            if (bit_idx == 4'd9) begin
                tx_busy <= 1'b0;
                tx_pin  <= 1'b1;
            end else begin
                bit_idx <= bit_idx + 1'b1;
                shreg   <= {1'b1, shreg[9:1]};
                tx_pin  <= shreg[1];
            end
        end else begin
            baud_cnt <= baud_cnt + 1'b1;
        end
    end
endmodule
```

---
## 阶段三：FSM 状态机、流水线、存储与高速 IO（第 14–20 课）

### 第 14 课 `【核心必学】` 有限状态机（FSM）：一段/二段/三段式、Mealy/Moore 与 One-Hot 安全编码
#### 核心内容

**一句话：一段/二段/三段式、Mealy/Moore 与 One-Hot 安全编码。**

有限状态机（Finite State Machine，FSM）是几乎所有数字控制逻辑的骨架——协议解析、SPI/I2C 调度、DDR 读写仲裁、AXI 事务管理都离不开它。要写好工业级 FSM，先分清两个分类和一个编码选择：

- **Moore 型 vs Mealy 型**：
  - **Moore 型**的输出**只取决于当前状态**，天然对齐时钟周期、无输入毛刺，代价是状态变更响应晚 1 拍；
  - **Mealy 型**的输出**同时取决于当前状态和当前输入**，响应快 1 拍、状态数更少，但如果输入直接来自未寄存的组合路径，容易把输入毛刺直接透传出去。
- **一段式 / 二段式 / 三段式对比**：
  - **一段式**：状态跳转与输出全塞在一个 `always_ff` 里，代码最短，但状态一多就极难维护，容易把控制和数据混成一团；
  - **二段式**：`always_ff` 管现态更新、`always_comb` 管次态与组合输出；结构清晰，但输出是组合逻辑，容易带毛刺且拉长下游路径；
#### 核查与边界

  - **三段式（工业首选推荐）**：① `always_ff` 寄存现态 `state`；② `always_comb` 计算次态 `next_state`；③ `always_ff` **基于 `next_state` 或 `state` 生成寄存器输出**，彻底消除组合毛刺并大幅改善时序收敛。

```systemverilog
// 工业级三段式安全 FSM（One-Hot 编码 + 寄存器输出 + safe recovery）
module pkt_ctrl_fsm (
    input  logic clk,
    input  logic rst,
    input  logic start_i,
    input  logic done_i,
    input  logic err_i,
    output logic busy_o,
    output logic clr_o
);
    // SystemVerilog enum 方便波形直接显示状态名称
    typedef enum logic [2:0] {
        S_IDLE = 3'b001,
        S_RUN  = 3'b010,
        S_DONE = 3'b100
    } state_t;

    (* fsm_encoding = "one_hot" *) state_t state, next_state;

    // 第 1 段：现态时序寄存器
    always_ff @(posedge clk) begin
        if (rst) state <= S_IDLE;
        else     state <= next_state;
    end

    // 第 2 段：次态组合逻辑（顶部默认保持，杜绝 Latch）
    always_comb begin
        next_state = state;
        case (state)
            S_IDLE:  if (start_i)         next_state = S_RUN;
            S_RUN:   if (err_i)           next_state = S_IDLE;
                     else if (done_i)     next_state = S_DONE;
            S_DONE:                       next_state = S_IDLE;
            default:                      next_state = S_IDLE; // 安全自恢复
        endcase
    end

    // 第 3 段：寄存化输出（无毛刺、切分对外路径时序）
    always_ff @(posedge clk) begin
        if (rst) begin
            busy_o <= 1'b0;
            clr_o  <= 1'b0;
        end else begin
            busy_o <= (next_state == S_RUN);
            clr_o  <= (next_state == S_DONE);
        end
    end
endmodule
```

- 关于**编码策略**：FPGA 里触发器（FF）资源相对充裕而组合逻辑相对珍贵，因此 **状态数 ≤ 16 时，首选 One-Hot（独热码，每个状态占 1 颗 FF，状态译码只需看单个 bit，组合逻辑极浅、Fmax 极高）**；在 ASIC 或极省寄存器的小型 CPLD/状态数很大的场合，则多用 Binary（二进制编码）或 Gray 码。

另外，面向航天、工控高可靠场景，一定要保留 `default: next_state = S_IDLE;` 并配合厂商 `safe_recovery` 属性，防止单粒子翻转（SEU）把 FSM 卡死在非法编码里。
### 第 15 课 `【进阶精通】` 流水线、吞吐量与延迟：`valid/ready` 反压与 Skid Buffer 滑移缓冲
#### 核心内容

**一句话：valid/ready 反压与 Skid Buffer 滑移缓冲。**

在数字电路优化里，新手常混淆两个指标：**延迟（Latency）** 与 **吞吐量（Throughput）**。
- **延迟**：单个数据包从输入进入模块到结果吐出所需的时间（例如 4 拍 × 5 ns = 20 ns）。
- **吞吐量**：稳态下每秒钟能处理多少个数据包（如果每拍都能吃进 1 个新数据，在 200 MHz 下就是 `200 MSPS`）。

- **流水线（Pipelining）** 的核心魔法是：把原本 1 拍内串联跑完的 4 级慢逻辑（比如假设周期被迫降到 20 ns → `50 MSPS`），切成 4 段并插入触发器。
- 单个数据的总延迟没怎么变（可能因多出 3 颗 FF 的 `Tco+Tsu` 稍微变到 21 ns），但**每段只需 5 ns 就能收敛，时钟飙升到 `200 MHz`，吞吐量直接翻了 4 倍！**

- 但现实中的流水线下游随时可能“塞车”要求暂停（`ready = 0`）。 如果我们直接把下游的 `m_ready` 用纯组合逻辑一路向前穿透给上游 `assign s_ready = m_ready;`，串上 10 级模块后，`ready` 的组合反压路径就会变成全片最差的关键路径（Setup 必爆）！
- 解法是在需要切断 `ready` 组合路径的地方，插入只需 **2 个寄存器槽位** 的 **Skid Buffer（滑移缓冲器 / Register Slice）**：
- **正常全速通畅时**：`s_valid && s_ready` 当拍直接流进主输出寄存器 `m_data_q`（1 拍延迟、**满带宽无气泡**）；
#### 核查与边界

- **下游突然拉低 `m_ready = 0` 的那一拍**：主寄存器稳稳锁住上一拍没发出去的数据，同时多出来的“滑移槽位” `skid_data_q` 顺势接住上游已经在路上的那一拍数据，下一拍再把 `s_ready` 优雅拉低，**既不丢拍、不重复，又把前后两级的 `ready` 和 `valid` 时序彻底切开**。

```systemverilog
// 全带宽无气泡 Skid Buffer（切断 ready 组合反压链）
module skid_buffer #(
    parameter int W = 32
) (
    input  logic         clk,
    input  logic         rst,
    input  logic         s_valid,
    output logic         s_ready,
    input  logic [W-1:0] s_data,
    output logic         m_valid,
    input  logic         m_ready,
    output logic [W-1:0] m_data
);
    logic         skid_valid;
    logic [W-1:0] skid_data;

    // 只要滑移槽位空闲，就敢向外部承诺 s_ready = 1（纯寄存器输出，零组合依赖 m_ready！）
    assign s_ready = !skid_valid;

    always_ff @(posedge clk) begin
        if (rst) begin
            m_valid    <= 1'b0;
            m_data     <= '0;
            skid_valid <= 1'b0;
            skid_data  <= '0;
        end else begin
            if (!skid_valid) begin
                // 正常模式：下游 ready 或输出槽空时，直接加载 s_data
                if (m_ready || !m_valid) begin
                    m_valid <= s_valid;
                    if (s_valid) m_data <= s_data;
                end else if (s_valid) begin
                    // 下游堵住且 m_valid=1：把上游新数据稳稳接进 skid 槽！
                    skid_valid <= 1'b1;
                    skid_data  <= s_data;
                end
            end else if (m_ready) begin
                // 下游疏通：先把 skid 槽里的数据顶上 m_data，再腾空 skid 槽
                m_valid    <= 1'b1;
                m_data     <= skid_data;
                skid_valid <= 1'b0;
            end
        end
    end
endmodule
```
### 第 16 课 `【核心必学】` 片上存储设计：Distributed LUTRAM、BRAM 推断模板、真双口与 ROM 初始化

写存储数组时，FPGA 综合器会根据你的代码写法，把它映射到三种完全不同的物理硬件：
1. **Flip-Flop 阵列**：极小（如 `< 64 bit`），支持任意异步多口同时读、单拍全局清零。
2. **Distributed RAM（分布式 LUTRAM）**：复用普通 `LUT` 里的 64 位 SRAM 单元，支持**组合异步读（`assign rdata = mem[raddr];`）**，适合深度 `≤ 64` 的小 FIFO 或寄存器堆。
3. **BRAM（硬核块存储器）**：适合几百到上万深度的大缓存，**铁律是：读端口必须是同步时钟读（`rdata <= mem[raddr]`）且存储数组本身不能带复位清零 loop！** 只要你在 `always_ff` 里写了 `if (rst) for (i=0;i<1024;i++) mem[i] <= 0;`，或者把读地址改成异步组合读，综合器立刻放弃 BRAM，转头把你的 10 万个触发器烧光。

下面是一个跨 Vivado / Quartus / Yosys 均能干净推断出 **Simple Dual-Port BRAM（一写一读，独立或同源时钟）** 的标准模板：

```systemverilog
module sdp_bram #(
    parameter int DATA_W = 16,
    parameter int DEPTH  = 1024
) (
    input  logic                     clk,
    input  logic                     we,
    input  logic [$clog2(DEPTH)-1:0] waddr,
    input  logic [DATA_W-1:0]        wdata,
    input  logic                     re,
    input  logic [$clog2(DEPTH)-1:0] raddr,
    output logic [DATA_W-1:0]        rdata
);
    // 可选显式属性提示工具优先用 BRAM：(* ram_style = "block" *)
    (* ram_style = "block" *) logic [DATA_W-1:0] mem [0:DEPTH-1];

    // 写端口（不复位 mem 阵列！）
    always_ff @(posedge clk) begin
        if (we) mem[waddr] <= wdata;
    end

    // 同步读端口（可选再加一级输出寄存器 q_reg 以提高 Fmax）
    always_ff @(posedge clk) begin
        if (re) rdata <= mem[raddr];
    end
endmodule
```


- **真双口 BRAM（True Dual-Port）**：A 口和 B 口各自都能读能写、甚至挂在不同时钟域上；**注意碰撞规则**：两个端口同时写同一地址时，数据是不确定的，必须靠上层协议避开。
- **ROM 初始化**：使用 `$readmemh("sin_lut.hex", mem);` 放在 `initial` 块里，Vivado/Quartus/Yosys 均会在比特流生成时直接把查找表初值烧进 BRAM 配置位，上电零耗时立即可用。

### 第 17 课 `【进阶精通】` 定点 DSP 模块实战：MAC 乘加器、FIR 滤波器、DDS/NCO 与 CIC 抽取

当你的 FPGA 开始跑无线通信、雷达、电机 FOC、声呐或音频算法时，最核心的四个积木全部围绕 **`DSP48`** 和定点算术展开：

1. **MAC（Multiply-Accumulate，乘加器）**：`acc <= acc + a * b;`。这是 DSP 的原子动作。为了跑出 `400+ MHz` 高主频，写 RTL 时务必让乘法输入、乘积输出、累加输出形成 **3 拍标准流水线**（对应 DSP48 内部的 `A/BREG`、`MREG`、`PREG`），工具就会零 LUT 自动打包成一颗硬核 DSP48。
2. **FIR 滤波器（有限冲激响应）**：直接型（Direct Form）需要多输入大加法树，级数太深；工程首选 **转置型（Transposed Form）FIR**：输入样本同时广播给所有抽头的乘法器，每级只做一次“1 乘 + 1 加 + 1 拍寄存”，**关键路径永远只等于单颗 DSP48 的延迟，哪怕做到 128 阶频率仍保持较高水平。** 若系数对称（线性相位），还能先用预加器把对称抽头相加，DSP 用量直接砍半。
3. **DDS / NCO（直接数字频率合成器）**：只需要三样东西——**相位累加器**（`phase <= phase + freq_word;`）+ 截取高 `K` 位地址 + **1/4 周期正弦 ROM 查找表**。输出频率公式（纯算术）：`f_out = f_clk × (freq_word / 2^PHASE_W)`。比如 `100 MHz` 时钟、`32` 位相位累加器，频率分辨率高达 `100,000,000 / 2^32 ≈ 0.023 Hz`，而且切频相位连续无跳变。
4. **CIC 滤波器（级联积分梳状滤波器）**：适用于高速 ADC/DAC 抽取或插值——**完全不用一颗乘法器、也不用一颗 DSP**，只靠积分器（`y[n]=y[n-1]+x[n]`）和降采样后的梳状差分器（`z[m]=y[m]-y[m-1]`）就能完成大倍数降采样。注意根据位宽增长公式 `B_out = B_in + N × ceil(log2(R × M))` 留足内部位宽，否则积分器必定回绕失真。

```systemverilog
// 极简 DDS 相位累加器骨架（接 sine ROM 即可产生高纯度正弦波）
module dds_nco #(
    parameter int PHASE_W = 32,
    parameter int LUT_W   = 10     // 1024 点正弦表
) (
    input  logic               clk,
    input  logic               rst,
    input  logic [PHASE_W-1:0] freq_word,
    output logic [LUT_W-1:0]   lut_addr
);
    logic [PHASE_W-1:0] phase_acc;

    always_ff @(posedge clk) begin
        if (rst) phase_acc <= '0;
        else     phase_acc <= phase_acc + freq_word;
    end

    assign lut_addr = phase_acc[PHASE_W-1 -: LUT_W]; // 取最高 LUT_W 位查表
endmodule
```


### 第 18 课 `【核心必学】` 时钟资源铁律：MMCM/PLL、BUFG 全局时钟树与禁用 LUT 分频

在 FPGA 里，**时钟信号是全片最尊贵的 VIP 网络**。芯片内部专门用低电容、等长 H 树金属线铺设了 **全局时钟网络（Global Clock Tree，经 `BUFG` / `BUFGCE` 驱动）**，确保芯片左上角和右下角两颗触发器几乎在同一纳秒收到上升沿（偏斜 Skew 控制在几十皮秒内）。

**新手头号大忌**：为了产生一个 `1 MHz` 慢信号，随手写了个计数器翻转出一个 `reg div_clk;`，然后拿它去驱动下一级触发器 `always @(posedge div_clk)`。
为什么这在 FPGA 里是灾难？
1. `div_clk` 从普通触发器出来，走的是**普通布线开关矩阵（Fabric Routing）**，而不是低偏斜全局时钟树；
2. 主时钟 `clk` 和 `div_clk` 之间存在数纳秒的不可控延迟差，一旦两个域有数据交互，容易引发大量 **Hold 保持时间违例**；
3. 它会白白拆散时钟域，逼你写一堆危险的 CDC 逻辑和额外约束。

**正确做法只有两条**：
- **需要真正的不同频率（如 `100 MHz → 250 MHz` 或 `148.5 MHz` 像素时钟）**：一律实例化硬件 **`MMCM / PLL` IP**，输出经过 **`BUFG`** 分发到全片。
- **只是想在内部每隔 N 拍做一次慢动作（如 `115200` 波特率、1 ms 扫描、1 Hz 闪灯）**：全程保留在同一个高速主时钟 `clk` 下，只产生一个 **单周期高电平的时钟使能脉冲（Clock Enable，`ce`）**。

```systemverilog
// 【唯一正解】单时钟 + Clock Enable（CE）使能慢速逻辑，零额外时钟域！
logic [6:0] div_cnt;
logic       ce_1mhz;

always_ff @(posedge clk_100m) begin
    if (rst) begin
        div_cnt <= '0;
        ce_1mhz <= 1'b0;
    end else if (div_cnt == 7'd99) begin
        div_cnt <= '0;
        ce_1mhz <= 1'b1;      // 每 100 拍精准拉高 1 拍
    end else begin
        div_cnt <= div_cnt + 1'b1;
        ce_1mhz <= 1'b0;
    end
end

always_ff @(posedge clk_100m) begin
    if (rst)          slow_state <= '0;
    else if (ce_1mhz) slow_state <= next_slow_state; // 综合器自动连进 FF 的 CE 引脚！
end
```


### 第 19 课 `【进阶精通】` 高速 IO 基础：IDDR/ODDR、ISERDES/OSERDES 与差分 LVDS

当信号走出芯片引脚、跑到 PCB 走线上时，普通“一个时钟周期只传 1 bit”的 SDR IO 往往容易达到速度瓶颈。现代 FPGA 在每个 **IOB（输入输出块）** 里都塞进了专用高速硬核：

- **ODDR / IDDR（双倍数据率 IO 触发器）**：同时利用时钟的**上升沿和下降沿**收发数据，频率不变带宽翻倍（例如百兆/千兆以太网 `RGMII` 接口就靠它）。更重要的是：**用 `ODDR`（`D1=1, D2=0`）把内部时钟“转发（Clock Forwarding）”到芯片外部引脚去给 ADC/DAC/SRAM 当参考时钟**，绝不要把内部时钟线直接绑到普通输出端口！因为 `ODDR` 保证了输出时钟和输出数据经过几乎完全相同的物理 IO 延迟路径，源同步时序才稳如磐石。
- **ISERDES / OSERDES（高速串并转换硬核）**：当你接 HDMI/DVI（10:1 TMDS 串行）、MIPI、或者高速 LVDS ADC（如 8:1、14:1 解串）时，内部 Fabric 根本跑不到 `1 Gbps`，必须在 IO 边缘用 `ISERDES` 把高速串行流先降速解包成 `100–250 MHz` 的并行字节流，再送进内部 LUT/DSP 处理。
- **差分 LVDS（Low-Voltage Differential Signaling）**：两根紧贴等长的 PCB 走线（`P` 和 `N`）反相传输信号，靠**电压差**判别 `0/1`。好处是抗共模干扰极强、功耗低、辐射小，轻松跑上 `600 Mbps–1.2 Gbps`！上板前千万在 XDC 里核对两件事：① 确认该 Bank 电压符合 `LVDS` 要求（如 HR Bank `LVDS_25` 需要 `2.5V`，HP Bank `LVDS` 需要 `1.8V`）；② 接收端是否需要在芯片内部启用 **`DIFF_TERM = TRUE`** `100 Ω` 片内终端匹配电阻（若 PCB 已贴外部 100 Ω 电阻则关闭，勿重复并联成 50 Ω）。

### 第 20 课 `【进阶精通】` 常见控制与信号处理架构综合练习：构建可配置数字前端

到了这里，我们把阶段一到阶段三的所有积木拼成一张真实的 **工业可配置数字前端架构蓝图**，检验自己是否真正建立了“系统级 RTL 架构感”：

假设你要为一块多通道传感采集板设计 FPGA 前端：
- **输入侧**：外部 ADC 通过差分 LVDS + `ISERDES`（8:1）送入 `16` 位有符号采样流；
- **时钟规划**：主晶振进 `MMCM`，输出 `clk_io`（采集接口域）、`clk_dsp`（核心算法域 `200 MHz`）与 `clk_ctrl`（控制寄存器域 `50 MHz`），全部经 `BUFG` 分发，且各自配备独立的 `reset_sync`；
- **数据主通路**：先经 **跨时钟异步 FIFO**（下一阶段详讲）从 `clk_io` 搬入 `clk_dsp` → 过三级流水线的 **转置型 FIR 滤波（DSP48）** → 过 **Skid Buffer** 隔离下游反压 → 写入 **BRAM 环形缓存** 等待主控读取；
- **控制与状态面**：三段式 **One-Hot 安全 FSM** 统一调度自检、采集中、溢出告警、复位清零；滤波系数通过参数化接口存放在可写 LUTRAM/BRAM 中；外部板载状态灯与按键则走 `CE` 使能与 2-FF 消抖。

> **架构师验收三问**：① 整张框图里有没有任何一个 LUT 分频出来的伪时钟？② 任何两条模块接口连线是否都明确了是“单向流（`valid`）”还是“带反压流（`valid/ready`）”？③ 突发满速时 BRAM 读写带宽是否匹配、会不会溢出？想通这三问，你已经超越大多数只会写孤立语法例程的初学者了。

---

## 阶段四：跨时钟域 CDC、异步 FIFO 与 STA 时序约束（第 21–26 课）

### 第 21 课 `【核心必学】` 跨时钟域（CDC）物理本质：亚稳态、分辨率时间与 MTBF 直觉

进入区分“新手玩点灯”与“工业级工程师”的真正分水岭——**CDC（Clock Domain Crossing，跨时钟域）**。

- 当信号从时钟域 A（比如 `clk_a = 100 MHz`）传向与它相位无关的时钟域 B（比如 `clk_b = 74.25 MHz`）时，接收触发器的建立时间（`Tsu`）和保持时间（`Th`）窗口**迟早会被翻转的数据沿撞上**！
- 一旦撞上，触发器输出既不是稳稳的 `0` 也不是稳稳的 `1`，而是卡在中间电平附近震荡或缓慢爬升——这就是 **亚稳态（Metastability）**。

用物理直觉理解它：**就像一颗小球刚好停在山峰最顶端，不知道该滚向左边的 `0` 还是右边的 `1`**。它会停留一段时间 `t_res`（分辨率时间）才随机倒向某一边。关键事实有两条：
1. **亚稳态无法 100% 根除，只能把出错概率压低到宇宙毁灭都难碰见一次**。
2. 衡量安全性的指标叫 **MTBF（平均无故障时间）**，它随允许的分辨率时间 `t_res` 呈**指数级暴涨**：
   `MTBF ∝ exp(t_res / τ) / (f_clk_dst × f_data_toggle × T_w)`
   其中 `τ` 是触发器工艺常数，`T_w` 是建立+保持危险窗口宽度，`f_clk_dst` 是接收时钟频率，`f_data_toggle` 是源信号翻转频率。

- 这就是为什么工程上只靠“**多串联一颗触发器（2-FF 同步器）**”就能创造奇迹：第一级触发器 FF1 可能发生亚稳态，但它**获得了一整整拍的 `Tclk_dst` 时间**去滚下山峰稳定成确定的 `0` 或 `1`，于是第二级触发器 FF2 采到的几乎永远是干净合法的电平——多加这一拍，MTBF 往往直接从数分钟失效一次提升至极高可靠区间。
### 第 22 课 `【核心必学】` 单比特 CDC 三剑客：2-FF 同步器、Toggle 脉冲同步与 Req/Ack 握手
#### 核心内容

**一句话：不要试图用同一招应付所有 CDC 场景。**

不要试图用同一招应付所有 CDC 场景。针对 **单比特信号**，工程上有且只有三招标准解，用错一招就可能丢脉冲或乱触发：

> 🖼️ **配图占位（P-483）**：`assets/illustrations/fpga-verilog-digital-ic-basics-course/02-cdc-2ff-async-fifo-gray.webp`（16:9）—— 跨时钟域双触发器同步消除亚稳态与格雷码异步先进先出缓冲队列图。

1. **2-FF 电平同步器（适合“慢变电平信号”）**：
   - **前提**：源信号拉高/拉低后至少保持 **≥ 1.5～2 个目的时钟周期**。
   - **铁律**：源信号必须先经过**源时钟域的触发器打一拍再跨时钟**！绝不能把组合逻辑（带毛刺）直接喂给目的域的 FF1，否则毛刺会大幅拉高 `f_data_toggle` 甚至直接被误采。
#### 核查与边界

   - **Vivado 必备属性**：在同步寄存器上加 `(* ASYNC_REG = "TRUE" *)`，让布局器把 FF1 和 FF2 紧贴放在同一 SLICE 里，最大化留给 FF1 的恢复时间。
2. **Toggle（翻转）脉冲同步器（适合“快时钟域 → 慢时钟域”的单拍脉冲）**：
  - 如果源域是 `200 MHz` 发一个宽仅 `5 ns` 的单拍脉冲，接收域是 `50 MHz`（周期 `20 ns`），直接上 2-FF 有 **75% 的概率把脉冲直接漏采！****解法**：源域每来一个脉冲，就把一个寄存器 `tog_src` **翻转一次**（`0→1` 或 `1→0`）；把 `tog_src` 经 2-FF 同步到目的域（此时它是保持很久的稳定电平），再在目的域用 **异或边沿检测** `pulse_dst = tog_sync[1] ^ tog_sync[2]` 还原出一个干干净净的单拍脉冲。
  - （注意：两次连续输入脉冲间隔仍需大于目的时钟的 2 拍以上，否则需改用握手或 FIFO）
3. **Req / Ack 四相闭环握手（适合“需要严格确认不丢”的低频控制信号或带使能的多比特配置）**：
   源域拉高 `req` → 目的域 2-FF 采到后锁存数据并拉高 `ack` → 源域 2-FF 采到 `ack` 后撤掉 `req` → 目的域撤掉 `ack`。慢但 **100% 不丢不漏，不怕频率差多离谱**。

```systemverilog
// 可综合 Toggle 脉冲跨时钟域同步器（带 ASYNC_REG 属性）
module cdc_pulse_sync (
    input  logic src_clk,
    input  logic src_rst,
    input  logic src_pulse,
    input  logic dst_clk,
    input  logic dst_rst,
    output logic dst_pulse
);
    logic tog_src;
    always_ff @(posedge src_clk) begin
        if (src_rst)        tog_src <= 1'b0;
        else if (src_pulse) tog_src <= ~tog_src; // 脉冲转翻转电平
    end

    (* ASYNC_REG = "TRUE" *) logic [2:0] tog_dst;
    always_ff @(posedge dst_clk) begin
        if (dst_rst) tog_dst <= 3'b000;
        else         tog_dst <= {tog_dst[1:0], tog_src}; // 前两拍防亚稳态，第3拍检沿
    end

    assign dst_pulse = tog_dst[2] ^ tog_dst[1]; // 双沿异或提取单拍脉冲
endmodule
```
### 第 23 课 `【核心必学】` 多比特 CDC 王者：格雷码异步 FIFO 原理与空满判定数学
#### 核心内容

**一句话：多比特 CDC 王者：格雷码异步 FIFO 原理与空满判定数学。**

如果你敢把一个 8 位二进制计数器直接挂到两级触发器（2-FF）上跨时钟域，马上就能见识到诡异的硬件鬼故事：**当计数从 `0111`（7）跳变到 `1000`（8）时，4 个比特同时翻转！** 由于走线延迟总有几十皮秒差别，接收时钟沿极有可能采到 `1111`（15）或 `0000`（0），产生彻头彻尾的假地址。

**为什么异步 FIFO（Cummings 经典架构）能完美解决这个问题？** 它用了一招天才设计：**把二进制读写指针转换成格雷码（Gray Code）再跨时钟域同步！**
- **格雷码核心性质**：任意两个**相邻整数**之间，**永远只有 1 个比特发生变化**！比如 `7 (0100)` → `8 (1100)`，只变最高位那 1 bit。所以哪怕跨时钟沿恰好落在翻转沿，接收端采到的**要么是旧指针（稍微保守延迟一拍），要么是新指针（正常推进），绝不会出现中间垃圾值！**
- **位宽扩展 `N+1` 位**：假设 FIFO 深度为 `2^N`（必须为 2 的幂次方！否则回绕时格雷码首尾会出现多比特跳变），读写指针都用 **`N+1` 位**，低 `N` 位用作 BRAM/数组地址，最高位用来区分“写指针追上读指针”还是“写指针比读指针多跑了一整圈”。
- **格雷码转换公式（纯异或，零成本）**：
  `gray = (bin >> 1) ^ bin`
- **空 / 满判定黄金公式（在 `N+1` 位格雷码下直接比较）**：
  - **读空 `empty`（在读时钟域判定）**：`rgray_next == wgray_sync`（**所有 `N+1` 位完全相同**）。
#### 核查与边界

  - **写满 `full`（在写时钟域判定）**：**最高两位均取反、其余低位全部相同！**
    即：`wgray_next == { ~rgray_sync[N:N-1], rgray_sync[N-2:0] }`。

```systemverilog
// 核心片段：格雷码异步 FIFO 的写满与读空判定（DEPTH = 2^ADDR_W）
localparam int PTR_W = ADDR_W + 1;

// 写时钟域：更新下一拍二进制与格雷码写指针
assign wbin_next  = wbin + (winc & ~wfull);
assign wgray_next = (wbin_next >> 1) ^ wbin_next;
assign wfull_val  = (wgray_next == {~wq2_rptr[PTR_W-1:PTR_W-2], wq2_rptr[PTR_W-3:0]});

// 读时钟域：更新下一拍二进制与格雷码读指针
assign rbin_next  = rbin + (rinc & ~rempty);
assign rgray_next = (rbin_next >> 1) ^ rbin_next;
assign rempty_val = (rgray_next == rq2_wptr);
```

> **异步 FIFO 深度估算心法**：记住本课第 1 课互动工具里的公式——写端突发 `B` 个字、期间耗时 `T_burst = B / f_wr`、同期读端吃走 `T_burst × f_rd`，那么最小缓冲深度 `D_min = ceil(B - T_burst × f_rd)`，再向上取最近的 **`2^N`** 并叠加 2-FF 同步带来的“假满/延迟释放”余量。若长期平均写速率大于读速率，FIFO 加到月球大也一定会溢出！
### 第 24 课 `【进阶精通】` 复位域跨越（RDC）与多时钟复位同步化设计

很多项目认真查完了 CDC（跨时钟域），上板却依然在**复位时**偶发挂死或内存数据写脏——幕后黑手往往叫 **RDC（Reset Domain Crossing，复位域跨越）**。

- 什么时候会发生 RDC？ 当**驱动触发器 A** 和**接收触发器 B** 使用了**两个不同的复位信号**（例如 A 走 `rst_a`、B 走 `rst_b`），即便 A 和 B **共用同一个时钟 `clk`**。
- 假设 A 正在正常输出 `1`，此时突然只有 `rst_a` 拉下把 A 被异步拉至 `0`，而 `rst_b` 没触发——这个 `rst_a` 引起的数据跳变边沿与时钟 `clk` 完全异步，于是 **B 触发器瞬间就会被砸进亚稳态**。

**规避 RDC 的工程铁律**：
1. **多时钟系统各配独立 `reset_sync`（Reset Bridge）**：全局异步复位源（如 `~pll_locked` 或板载按键）分别进每个时钟域的“异步置位、同步释放”桥，产生各自独立的同步复位。
2. **异步 FIFO 等跨时钟模块复位的黄金顺序**：**确保两侧同时进入复位并维持足够长（至少各自时钟的 4 拍以上）**；退出复位时，避免在“读端已退复位而写端还在复位中”时就立刻发读写使能（可在门控逻辑里加 `rst_done` 保护）。
3. **跨复位域控制信号**：若模块 A 局部软复位而模块 B 保持运行，务必把 A 输出给 B 的接口在软复位前先安全关断 `valid`（Drain / Flush 流程），或者直接对该跨界信号加同步保护与隔离门控。
### 第 25 课 `【核心必学】` 静态时序分析（STA）深水区：Setup/Hold Slack、Skew、Uncertainty 与 Recovery/Removal

静态时序分析（STA）不是靠猜频率，而是做**严密的加减法算账**。掌握以下两个核心不等式，你能读懂世上所有 FPGA 和 ASIC 的时序报告：

> 🖼️ **配图占位（P-484）**：`assets/illustrations/fpga-verilog-digital-ic-basics-course/03-sta-setup-hold-axi-stream.webp`（16:9）—— 静态时序分析建立时间与保持时间窗口以及片上总线流水线握手机制图。

先定义两个主角寄存器：**发射触发器（Launch FF）** 和 **捕获触发器（Capture FF）**：
- `Tclk`：时钟周期；
- `Tco`：发射触发器从时钟沿到输出 `Q` 稳定变化的延迟；
- `Tlogic`：中间穿过的组合逻辑门/LUT/进位链延迟；
- `Troute`：中间金属开关布线延迟；
- `Tsu`：捕获触发器要求数据在时钟沿**到来之前**必须提前保持稳定的建立时间；
- `Th`：捕获触发器要求数据在时钟沿**过去之后**必须继续保持稳定的保持时间；
- `Tskew = Tclk_capture − Tclk_launch`：捕获沿比发射沿晚到多久（正 Skew 有利于 Setup、不利于 Hold）；
- `Tunc`：时钟抖动（Jitter）与片上工艺变化（OCV）等不确定度预留量。

1. **建立时间余量（Setup Slack，在慢角 Slow Corner 校验“数据别来太晚”）**：
   `Setup Slack = (Tclk + Tskew − Tunc) − (Tco + Tlogic + Troute + Tsu)`
   - **要求**：`Setup Slack ≥ 0`。为负数叫 **建立违例（Setup Violation）**，表现为**时钟过快导致计算错误，降频可以缓解**。
2. **保持时间余量（Hold Slack，在快角 Fast Corner 校验新数据不会过快覆盖旧数据）**：
   `Hold Slack = (Tco_min + Tlogic_min + Troute_min) − (Th + Tskew + Tunc)`
   - **要求**：`Hold Slack ≥ 0`。**牢记面试必考真相**：Hold 公式里**根本没有 `Tclk`！** 所以 Hold 违例与时钟频率完全无关，哪怕把板子频率从 `200 MHz` 砍到 `1 MHz` 也修不好它。
3. **Recovery 与 Removal（异步复位引脚的“建立与保持”）**：
   - **Recovery（恢复时间）**：异步复位释放沿必须比下一个有效时钟沿**提前**多久完成（类似 Setup）；
   - **Removal（撤销时间）**：异步复位释放沿必须比上一个有效时钟沿**延后**多久才释放（类似 Hold）。
   这就是为什么第 10 课反复强调外部异步复位**必须过 Reset Bridge 同步释放**——只要异步复位变成同步释放，Recovery/Removal 违例即可消除。

快去第 1 课实验台的 **Tab 1（STA 计算器）**，点一下 `250 MHz 建立违例` 和 `大偏斜保持违例` 预设，亲眼看 `WNS` / `WHS` 怎么的变化。

### 第 26 课 `【核心必学】` 写对 SDC/XDC 时序约束：`create_clock`、`set_input/output_delay` 与禁用滥用 `false_path`
#### 核心内容

**一句话：——布局布线器不知道你要跑多快，随便摆一摆交差，上板能不能工作全靠买彩票。**

**没有时序约束的 FPGA 工程，就像没有红绿灯和限速牌的高速公路**——布局布线器不知道你要跑多快，随便摆一摆交差，上板能不能工作全靠买彩票。

现代 AMD Vivado（`.xdc`）与 Intel Quartus（`.sdc`）都遵循工业标准 Tcl 约束语法。记住 **4 句最核心的正经约束**：

```tcl
# 1. 创建主输入时钟（例：板载 100 MHz 晶振，周期 10.000 ns，占空比 50%）
create_clock -period 10.000 -name sys_clk [get_ports sys_clk_p]

# 2. 描述外部衍生/分频时钟（注：MMCM/PLL 输出通常由工具自动推导，手动分频脚才显式声明）
create_generated_clock -name spi_sck -source [get_pins u_clk_gen/Q] \
    -divide_by 4 [get_ports spi_sck_o]

# 3. 声明真正物理异步的两个时钟域（让 STA 停止检查两者之间无意义的建立/保持路径）
set_clock_groups -asynchronous \
    -group [get_clocks sys_clk] \
    -group [get_clocks eth_rx_clk]

# 4. 外部 IO 输入/输出延迟约束（根据外部芯片 Datasheet 的 Tco 与 PCB 走线延迟填写）
set_input_delay  -clock [get_clocks adc_clk] -max 3.2 [get_ports {adc_data[*]}]
set_input_delay  -clock [get_clocks adc_clk] -min 0.8 [get_ports {adc_data[*]}]
set_output_delay -clock [get_clocks sys_clk] -max 2.5 [get_ports {dac_data[*]}]
set_output_delay -clock [get_clocks sys_clk] -min -0.5 [get_ports {dac_data[*]}]
```

**例外约束的 3 条关键红线**：
1. **绝不滥用 `set_false_path`**：初学者一看见红字违例就随手加一句 `set_false_path` 把报告“刷绿”。这等于**把火警烟雾报警器电池抠掉，然后宣布火灾已经扑灭**！真正能加 `set_false_path` 的只有纯静态配置信号、LED 灯、按键等绝对不依赖单拍同步的物理路径。
2. **格雷码异步 FIFO 指针推荐用 `set_max_delay -datapath_only` 而非裸 `set_false_path`**：
   ```tcl
   # 限制格雷码各 bit 间的最大走线偏斜，防止某个 bit 跑飞多绕一个时钟周期导致格雷码失真。
   set_max_delay -datapath_only -from [get_cells u_fifo/wptr_gray_reg[*]] \
       -to [get_cells u_fifo/wq1_rptr_reg[*]] 4.000
   ```

   写上这句话（数值通常 ≤ 较快时钟的 1 个周期），既告诉工具不要算跨时钟相位关系，又狠狠卡住了总线内部各比特间的最大偏斜（Skew）。
3. **`set_multicycle_path` 必成对使用**：如果你确认某条路径每 2 拍才采样一次，写 `-setup 2` 时通常必须配 `-hold 1`，否则工具会把 Hold 检查误移一整拍导致严重报错或误放行。

---

#### 核查与边界

## 阶段五：时序收敛、AXI4 总线、SoC 调试与求职面试（第 27–32 课）

### 第 27 课 `【进阶精通】` 时序收敛（Timing Closure）实战手册：看懂 WNS/TNS/WHS 与 6 大优化刀法

实现跑完打开 `Timing Summary`，第一眼只看 **4 个数字**：
- **`WNS`（Worst Negative Slack）**：全片最差那条 Setup 路径的余量（必须 **`≥ 0`**）；
- **`TNS`（Total Negative Slack）**：所有违例 Setup 路径的负余量**总和**（用来评估是“只差 1 条路径”还是“全片烂掉几千条”，必须 **`= 0`**）；
- **`WHS`（Worst Hold Slack）**：全片最差那条 Hold 路径的余量（必须 **`≥ 0`**）；
- **`THS`（Total Hold Slack）**：所有 Hold 违例总和（必须 **`= 0`**）。

- 先学会**读懂路径报告（Report Timing）**：点开 `WNS` 最差的那条路径，看清两项比例——**`Logic Levels`（逻辑级数）** 与 **`Logic Delay % / Net (Route) Delay %`**。
- 如果 **Logic Levels > 10** 或 Logic 占比 > 55%，说明你代码里塞了太多串联组合计算；如果 **Logic Levels 很少但 Route 占比 > 70%**，则是布线拥塞、跨 SLR/跨区域拉长线，或是某个信号**扇出（Fanout）高达几千**。

**按优先级排序的 6 条时序收敛方法（永远先改 RTL，最后才调工具策略）**：
1. **插入流水线寄存器（Pipelining）**：最立竿见影、收益最大的一刀。把长乘加、多层 `if-else`、大位宽比较器一分为二，逻辑级数直接腰斩，余量常可从 `-1.8 ns` 变成 `+1.5 ns`。
2. **开启寄存器重定时（Retiming / Register Balancing）**：保持总流水拍数不变，让综合器自动把空闲端的触发器“推/拉”进拥挤的组合逻辑中间。
3. **打散高扇出网络（Fanout Duplication）**：复位、使能、状态广播信号一旦驱动 500～5000 颗 FF，布线延迟直接起飞。加 `(* max_fanout = 32 *)` 或手动复制 4 份寄存器分别管不同模块。
4. **硬核打包与输出打拍（DSP48 / BRAM Output Reg）**：别忘了把 BRAM 和 DSP 的输出寄存器打开！直接省下硬核出口到普通 LUT 的慢速布线。
5. **消除不必要的复位与控制集（Control Set Reduction）**：减少同一个模块里混用的异步复位/同步置位种类，让更多 FF 顺利打包进同一 SLICE，降低拥塞。
6. **工具策略与物理约束（Pblock / Exploration）**：最后一步才切 Vivado 的 `Performance_ExplorePostRoutePhysOpt` 或对大型模块划定区域 `Pblock`。**注意**：若 `WNS = -0.15 ns` 可以试策略，若 `WNS = -3.0 ns` 必须回改 RTL 架构。
### 第 28 课 `【核心必学】` AXI4 协议家族精讲：`AXI4-Lite`、`AXI4-Stream` 与 `AXI4-Full` 突发传输

在现代 FPGA 与 SoC 世界里，不会 AXI（Advanced eXtensible Interface）就几乎没法对接任何成熟 IP 核（DMA、DDR 控制器、PCIe、视频缩放、CPU 互联）。ARM AMBA AXI4 家族只有三大成员，按场景一眼分清：

| 协议成员 | 适用场景 | 通道结构 | 是否支持 Burst 突发 |
| --- | --- | --- | --- |
| **`AXI4-Lite`** | CPU 配置寄存器、状态读取 | 5 独立通道（AW/W/B/AR/R），无突发 | 否（每次仅 1 拍） |
| **`AXI4-Stream`** | 视频流、ADC 采样、DSP 流水线 | 无地址！仅 `TVALID/TREADY/TDATA/TLAST/TKEEP/TUSER` | 连续流式包传输 |
| **`AXI4-Full`** | DDR 显存读写、DMA 搬运大块数据 | 5 独立通道，支持高达 256 拍 Burst + 乱序 ID | 是（最高吞吐） |

无论哪一种 AXI，底层灵魂都是同一个 **双向握手机制（`VALID` / `READY` Handshake）**，必须刻进 DNA 的 **3 条铁律**：
1. **传输生效条件**：**只有当 `VALID && READY` 在同一个时钟上升沿同时为 `1` 时**，数据才算真正成功交接一拍（简称 Fire）。
2. **数据稳定铁律**：**`VALID` 一旦拉高，在握手成功（`READY=1`）之前绝不能擅自撤回，且 `DATA/ADDR/LAST` 等伴随信号必须纹丝不动！**
3. **防死锁铁律**：**Master 的 `VALID` 绝对禁止依赖 Slave 的 `READY`！**（反之，Slave 的 `READY` 可以依赖 `VALID`，但为防组合路径过长建议用 Skid Buffer 解耦）如果两边互相等待对方先举手，整条总线就会永久僵死（详见实验台 Tab 3 的 `AXI-Stream 死锁` 诊断卡）。

```systemverilog
// AXI4-Stream 直通滤波/运算节点标准握手骨架
logic s_fire, m_fire;
assign s_fire = s_axis_tvalid && s_axis_tready;
assign m_fire = m_axis_tvalid && m_axis_tready;

// 当输出槽空闲 或 下游正准备取走时，允许接收新数据（注意：m_axis_tvalid 不依赖 m_axis_tready！）
assign s_axis_tready = (!m_axis_tvalid) || m_axis_tready;

always_ff @(posedge aclk) begin
    if (!aresetn) begin
        m_axis_tvalid <= 1'b0;
        m_axis_tdata  <= '0;
        m_axis_tlast  <= 1'b0;
    end else if (s_axis_tready) begin
        m_axis_tvalid <= s_axis_tvalid;
        if (s_axis_tvalid) begin
            m_axis_tdata <= s_axis_tdata + 32'd1; // 例：替换为你的 DSP/像素算子
            m_axis_tlast <= s_axis_tlast;
        end
    end
end
```


### 第 29 课 `【进阶精通】` SoC FPGA 的 PS+PL 协同：Zynq / PolarFire / Gowin SoC 与 AXI DMA

- 单纯用纯逻辑 FPGA 去做文件系统、TCP/IP 协议栈、HTTP Web 接口或跑 Linux 调度，开发效率很低；而纯 ARM/Linux 处理器做纳秒级高速采集与实时滤波又力不从心。
- **SoC FPGA**（如 AMD Zynq-7000 / Zynq UltraScale+ MPSoC、Microchip PolarFire SoC、高云/安路带硬核 ARM 或 RISC-V 的 SoC 芯片）就把两者焊进了同一颗硅片：
- **PS（Processing System，硬核处理器侧）**：双核/四核 Cortex-A9/A53，挂 DDR4、千兆网、USB、SD 卡，跑 Linux 或裸机 C 程序，负责业务控制、通信与配置；
- **PL（Programmable Logic，可编程逻辑侧）**：纯粹的 FPGA 织物，负责高速采数、协议卸载、实时图像处理与硬实时电机控制。

PS 与 PL 之间怎么传数据？靠 **3 类标准通道**：
1. **GP / M_AXI_HPM（低速控制面）**：走 `AXI4-Lite`，PS 像读写普通外设寄存器一样，配 PL 模块的滤波系数、启停开关、读取中断状态。
2. **DMA + HP/ACP（高速数据面，吞吐达数 GB/s）**：这是最经典的组合——**`AXI DMA` IP**（含 MM2S 内存到流、S2MM 流到内存）一边挂在 PS 的高速 DDR 控制器 `HP` 口做 `AXI4-Full` 突发读写，一边向你的自定义算法模块吐出/收回 `AXI4-Stream`。
3. **Cache 一致性要点（高频上板故障）**：当你从 Linux 用户态或裸机程序读刚被 `AXI DMA (S2MM)` 写入 DDR 的数组时，如果忘了调用 **Cache 失效（`Xil_DCacheInvalidateRange`）**，CPU 读到的还是旧缓存里的脏数据！反之发往 PL 的缓冲，启动 DMA 前必须 **Cache 刷回（`Xil_DCacheFlushRange`）**，或者直接使用非缓存（Non-cacheable）DMA 内存区。
### 第 30 课 `【核心必学】` 片上硬件调试：ILA / SignalTap / VIO 触发抓波与“仿真过、上板崩”排查

- “我的代码在仿真里 100% 全绿，怎么一下载进板子就死机？ ”这是每位 FPGA 工程师职业生涯必经的成人礼。 由于真实电路跑在 `100+ MHz`，外部示波器既探不到内部 BRAM/FSM 节点，也没法同时拉出 64 根线。
- 这时必须祭出片上逻辑分析仪——AMD 的 **`ILA`（Integrated Logic Analyzer）** / **`VIO`**（或 Intel **`SignalTap`**）：

- 它们本质上是**综合工具偷偷塞进你空闲 BRAM 和 LUT 里的一套微型采样记录仪**：通过 JTAG 下载线，你可以在芯片满速实跑时设置触发条件（比如“当 `axi_tvalid == 1 && axi_tready == 0` 连续维持 1024 拍”或“当 `state == S_ERR` 跃变沿”），将触发前后的内部波形传回电脑。

**ILA 高效抓波 4 条要点**：
1. **用 `(* mark_debug = "true" *)` 保护信号**：否则综合器觉得某个中间变量没接到顶层输出，直接帮你优化掉了，在 ILA 菜单里根本搜不到。
2. **用 `VIO` 动态改参数**：把软复位按钮、触发阈值、模式选择接到 `VIO`（Virtual IO）输出上，不用每次改一个测试值都重新编译苦等 15 分钟比特流。
3. **警惕“ILA 时钟与被测信号同域”**：被测的内部信号必须接到**同一个时钟域**的 ILA 上，否则你在 ILA 窗口里看到的毛刺全是采样错位制造的假象。
4. **控制捕获深度防抢资源**：ILA 占用较多 BRAM；如果因为插了个大 ILA 导致芯片拥塞、时序反而炸了，立刻降低探针位宽或把深度从 `8192` 降到 `1024`（配合精准触发条件比死堆深度好用十倍）。
### 第 31 课 `【进阶精通】` 端到端综合项目：AXI-Stream + 异步 FIFO + 时序收敛流式信号处理管线

是时候把 30 课所学融合成一个可写入简历、经得起面试官深挖的 **端到端毕业实战项目** 了。

**项目目标**：设计并收敛一条 **`stream_dsp_pipeline`**（完全支持 `Verilator` 开源验证 + `Vivado` 综合与 STA 收敛）：
- **架构全链路**：
  1. **输入端（`clk_in = 125 MHz`）**：`AXI4-Stream` 接收 16 位有符号流（模拟高速 ADC 或图像行像素），支持随机 `TVALID` 气泡与 `TLAST` 帧尾；
  2. **跨时钟域边界**：实例化自研 **格雷码异步 FIFO**（深度按实验台 Tab 2 实算，如 `512 × 17 bit`，把 `tdata[15:0]` 与 `tlast` 打包同传），从 `125 MHz` 安全搬运至核心处理域 `clk_dsp = 200 MHz`；
  3. **核心 DSP 处理（`clk_dsp = 200 MHz`）**：三级流水线可配置定点数处理核（如 `Q1.15` 系数对称 FIR 或 4 抽头平滑均值 + 饱和截断）；
  4. **输出防死锁与背压切分**：挂接自研 **Skid Buffer**，向外输出 `m_axis_*` 接口，容忍下游随机拉低 `m_axis_tready` 达 50% 占空比而不丢一拍、不乱 `TLAST`。
  5. **控制状态面**：一套精简 `AXI4-Lite` 从机寄存器（`CTRL` 启停/软清零、`STATUS` 溢出标志/帧计数、`COEFF0~3` 可配系数）。

**验收清单（按工业交付标准打勾）**：
- [ ] `verilator --lint-only -Wall` 零告警；
- [ ] 自检 Testbench 注入至少 **50,000 拍随机数据 + 随机上下游背压气泡 + 不同频比异步时钟**，Scoreboard 与 Python/C 定点黄金参考模型 **0 Error**，`TLAST` 帧边界 100% 对齐；
- [ ] 综合报告确认：零 Latch、异步 FIFO/滤波缓冲正确推断出 BRAM、DSP 正确推断出硬核乘法切片；
- [ ] XDC 完整约束 `clk_in`、`clk_dsp`、`set_clock_groups -asynchronous` 与格雷码指针 `set_max_delay -datapath_only`；
- [ ] 实现后 STA 满足 `WNS ≥ 0`、`WHS ≥ 0`、`TNS = 0`、`THS = 0`；
- [ ] 若手头有开发板，通过 `AXI DMA` 或 `ILA` 抓到实测连续帧无溢出波形，把框图、资源表、STA 截图和波形整理进你的技术作品集。

### 第 32 课 `【求职考证】` FPGA 与数字 IC RTL 工程师高频面试 10 题精析
#### 核心内容

**一句话：FPGA 与数字 IC RTL 工程师高频面试 10 题精析。**

下面 10 道题覆盖了校招与社招 1～3 年 FPGA / 数字 IC 前端设计面试出现频率最高的核心考点。先自己脱口而出想一遍，再点开折叠卡核对工业级答法：

<details>
<summary>第 1 题：为什么 Verilog 的 reg 不一定综合出触发器？always_comb 对比 always @(*) 有什么优势？</summary>
reg 在 Verilog-2001 中只表示“可在 always/initial 过程块中被赋值的变量”，写在无时钟的组合块里且分支完整时只综合成 LUT 连线，不会产生 FF。SystemVerilog 的 always_comb 能自动把函数内信号加入敏感列表、在 t=0 时刻自动求值避免 X 态，并明确向 Lint 和综合器声明纯组合意图，更容易抓出意外 Latch。
</details>

<details>
<summary>第 2 题：时序逻辑混用阻塞赋值 `=` 和非阻塞赋值 `<=` 会导致什么后果？</summary>
会导致前仿真（行为级）与后仿真/实际硬件行为不一致，以及多触发器并发更新时的竞争冒险（Race Condition）。例如移位寄存器里先写 `q1 = d; q2 = q1;` 会让两级坍塌成一级，实际综合或不同仿真器顺序不同可能得到完全相反的波形。铁律是：always_ff 用 `<=`，always_comb 用 `=`，同一块不混用。
</details>

<details>
<summary>第 3 题：意外锁存器（Inferred Latch）是怎么产生的？为什么在 FPGA 里要尽量清零？</summary>
在组合逻辑（always @(*) / always_comb）的 if 或 case 中漏掉了 else/default 分支，或某个分支漏掉对某变量的赋值，综合器被迫推断电平敏感锁存器来保持旧值。Latch 在 FPGA 中并非原生优先资源（FPGA 为边沿触发 FF 优化），它会对毛刺透明、增大布线消耗并大幅增加 STA 收敛难度。修法是在块顶部给所有输出赋默认值并补齐 default。
</details>

<details>
<summary>第 4 题：同步复位、纯异步复位和“异步复位同步释放”各自的优缺点？</summary>
同步复位无亚稳态撤销问题、易打包进 DSP48/BRAM 硬核，但前提是复位期间时钟必须有效；纯异步复位没时钟也能立刻清零，但外部释放沿与时钟异步，易导致不同触发器在不同拍退出复位而分裂状态机；异步复位同步释放（Reset Bridge）兼顾两者优点：拉下立即生效，撤销时经两级 FF 同步对齐本时钟上升沿，消除 Recovery/Removal 违例。
</details>

<details>
<summary>第 5 题：为什么不能用普通逻辑（LUT/计数器）分频生成新时钟直接驱动下级触发器？</summary>
因为计数器输出走的是普通布线开关矩阵（Fabric Routing），而非低偏斜全局时钟树（BUFG），会导致主时钟与分频时钟之间出现大偏斜（Skew），引发严重的 Hold 保持时间违例和额外时钟域问题。正解：需独立频率用 MMCM/PLL + BUFG，需内部降速动作统一用主时钟 + 单周期 Clock Enable（CE）脉冲。
</details>

<details>
<summary>第 6 题：什么是亚稳态？为什么 2-FF 同步器能大幅降低风险却不能 100% 消除？</summary>
当跨时钟域异步信号在接收触发器的建立/保持时间窗口内翻转时，输出会卡在中间不稳定电平并震荡一段时间才随机倒向 0 或 1。两级同步器给第一级触发器留出了一整个接收时钟周期作为分辨率时间（t_res），由于 MTBF 随 t_res 呈指数级增长，能将出错概率压到几百年甚至上千年一次，但物理上只要异步存在就永远有极小概率发生，因此不能说 100% 根除。
</details>

<details>
<summary>第 7 题：异步 FIFO 为什么必须用格雷码指针？为什么深度必须是 2^N？位宽为什么是 ADDR_W+1？</summary>
二进制指针跨时钟域时可能多个比特同时翻转（如 0111→1000），各比特布线延迟微差会导致接收端采到非法伪值；格雷码相邻数值仅 1 bit 翻转，最多只会采到旧值或新值，不会乱跳。深度取 2^N 是为了保证指针从最大值回绕到 0 时依然满足仅 1 bit 翻转（首尾相邻）。位宽多加 1 位 MSB 是为了区分“完全重合是读空（全部 N+1 位相同）”还是“写指针多跑了一圈的写满（格雷码高 2 位取反、其余低位相同）”。
</details>

<details>
<summary>第 8 题：手写 STA 的 Setup Slack 与 Hold Slack 公式！把时钟降频能修复 Hold 违例吗？</summary>
Setup Slack = (Tclk + Skew - Uncertainty) - (Tco + Tlogic + Troute + Tsu)；Hold Slack = (Tco_min + Tlogic_min + Troute_min) - (Th + Skew + Uncertainty)。降频绝对修不好 Hold 违例！

因为 Hold 校验针对同一个时钟捕获沿，公式中完全不包含时钟周期 Tclk；修 Hold 违例要靠消除过大时钟偏斜（统一 BUFG）、修好 CDC/RDC，或由后端/布线工具适当拉长过短数据路径。
</details>

<details>
<summary>第 9 题：写出异步 FIFO 最小深度计算思路，并说明长期平均写速率大于读速率怎么办？</summary>
突发写入 B 个字持续时间 T_burst = B / f_wr，在此期间读端最多消费 R = T_burst × f_rd 个字（若带占空比则乘各自 duty），理论最小深度 D_min = ceil(B - R)，工程实现再向上取最近的 2^N 并考虑 2-FF 同步延迟余量。如果长期平均写速率 > 读速率，不管 FIFO 加到多大最终都必然写满溢出，必须提升读时钟频率、加宽读数据位宽，或对上游施加反压（ready / almost_full）。
</details>

<details>
<summary>第 10 题：AXI4-Stream 握手防死锁的黄金规则是什么？为什么需要 Skid Buffer？</summary>
三大规则：① 当 TVALID && TREADY 同拍为 1 时才发生有效传输；② TVALID 一旦拉高在握手完成前不可撤销，且 TDATA/TLAST 必须保持不变；③ Master 的 TVALID 绝对禁止依赖 Slave 的 TREADY（防组合环路相互等待导致永久死锁）。多级流水线串联时，若直连 assign s_ready = m_ready 会形成长组合反压链拖垮 Setup 时序，插入 2 槽位的 Skid Buffer 既能切断组合路径又保持满带宽无气泡传输。
</details>

---

#### 核查与边界
#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：用 SystemVerilog 写一个 4 深度同步 FIFO，跑满后观察 `full` 拉高，再用两级触发器安全同步跨时钟域信号。

**最低版本**：Python 3.12+（仅用于建目录）、Icarus Verilog 12+（`-g2012`）或其他 SystemVerilog 仿真器；本机无仿真器时不冒充已跑通。

##### Lv1｜零基础最小版（10 分钟跑通）

**第 1 步｜建目录与文件**

```bash
python -c "from pathlib import Path; p=Path('r11_fpga/sync_fifo.sv'); p.parent.mkdir(parents=True, exist_ok=True); p.touch()"
```

**第 2 步｜复制完整代码**

```systemverilog
module sync_fifo #(
  parameter WIDTH = 8,
  parameter DEPTH = 4
) (
  input  logic             clk,
  input  logic             rst,
  input  logic             wr_en,
  input  logic             rd_en,
  input  logic [WIDTH-1:0] wdata,
  output logic [WIDTH-1:0] rdata,
  output logic             full,
  output logic             empty
);
  // PTR_BITS 多扩 1 位作为绕回标志，才能区分满与空。
  localparam PTR_BITS = $clog2(DEPTH);
  logic [WIDTH-1:0] mem [0:DEPTH-1];
  logic [PTR_BITS:0] wr_ptr, rd_ptr;

  always_ff @(posedge clk) begin
    if (rst) begin
      wr_ptr <= 0;
      rd_ptr <= 0;
    end else begin
      // 满时禁止写入，保证 FIFO 不覆盖尚未读取的旧数据。
      if (wr_en && !full) begin
        mem[wr_ptr[PTR_BITS-1:0]] <= wdata;
        wr_ptr <= wr_ptr + 1'b1;
      end
      if (rd_en && !empty) rd_ptr <= rd_ptr + 1'b1;
    end
  end

  // 最高位不同且低位相同表示恰好写满一整圈。
  assign full  = (wr_ptr[PTR_BITS] != rd_ptr[PTR_BITS]) &&
                 (wr_ptr[PTR_BITS-1:0] == rd_ptr[PTR_BITS-1:0]);
  assign empty = (wr_ptr == rd_ptr);
  assign rdata = mem[rd_ptr[PTR_BITS-1:0]];
endmodule

module tb;
  logic clk = 0;
  logic rst, wr_en, rd_en, full, empty;
  logic [7:0] wdata, rdata;
  always #5 clk = ~clk;
  sync_fifo dut(clk, rst, wr_en, rd_en, wdata, rdata, full, empty);
  initial begin
    rst = 1; wr_en = 0; rd_en = 0; wdata = 0;
    repeat (2) @(posedge clk);
    rst = 0; wr_en = 1;
    for (int i = 0; i < 4; i++) begin
      wdata = 8'h10 + i;
      @(posedge clk);
    end
    #1;
    // 第四笔写入后必须同时满足 full=1 且队首仍是第一笔数据。
    if (!full || rdata !== 8'h10) $fatal(1, "FIFO full/data failed");
    $display("PASS fifo full=%0d first=%0h", full, rdata);
    $finish;
  end
endmodule
```

**第 3 步｜运行并核对输出**

```bash
iverilog -g2012 -o r11_fpga/fifo.vvp r11_fpga/sync_fifo.sv
vvp r11_fpga/fifo.vvp
```

预期输出：

```text
PASS fifo full=1 first=10
```

**第 4 步｜故意改错看坑（真实报错）**：直接运行 `iverilog sync_fifo.sv` 可能对 SystemVerilog 语法报 `syntax error`；修法是加 `-g2012` 并确认测试平台端口顺序与位宽一致。

##### Lv2｜进阶升级 + 正规大厂目录结构

大厂标准分层目录树：

```text
fpga-platform/
├─ rtl/{common,sync,fifo}
├─ tb/unit
├─ constraints/{clocks,io}
├─ scripts/{lint,sim,bitstream}
└─ reports/{timing,cdc,utilization}
```

**关键增量代码（两级同步器与 CDC 属性）**

```systemverilog
module cdc_sync #(parameter WIDTH = 8) (
  input  logic             dst_clk,
  input  logic             dst_rst_n,
  input  logic [WIDTH-1:0] async_in,
  output logic [WIDTH-1:0] sync_out
);
  // ASYNC_REG 提示综合器把两级触发器靠近布置，留出亚稳态收敛时间。
  (* ASYNC_REG = "TRUE" *) logic [WIDTH-1:0] meta_ff;
  (* ASYNC_REG = "TRUE" *) logic [WIDTH-1:0] sync_ff;

  always_ff @(posedge dst_clk or negedge dst_rst_n) begin
    if (!dst_rst_n) begin
      meta_ff <= '0;
      sync_ff <= '0;
    end else begin
      // 第二级只读第一级稳定后的值，禁止在组合逻辑中提前采样。
      meta_ff <= async_in;
      sync_ff <= meta_ff;
    end
  end
  assign sync_out = sync_ff;
endmodule

module cdc_tb;
  logic dst_clk = 0, dst_rst_n = 0;
  logic [7:0] async_in = 8'hA5, sync_out;
  always #7 dst_clk = ~dst_clk;
  cdc_sync dut(dst_clk, dst_rst_n, async_in, sync_out);
  initial begin
    repeat (2) @(posedge dst_clk);
    dst_rst_n = 1;
    repeat (3) @(posedge dst_clk);
    #1;
    // 等待超过两个目标时钟沿后，输入值应完整穿过同步链。
    if (sync_out !== 8'hA5) $fatal(1, "CDC sync failed");
    $display("PASS cdc_sync=%0h", sync_out);
    $finish;
  end
endmodule
```

预期输出：

```text
PASS cdc_sync=a5
```

##### Lv3｜准上线加固清单

- 配置与版本：RTL、约束、工具链与 IP 版本锁定；构建密钥只存在受控环境，不改 IEEE/厂商授权文件。
- 可观测：CI 保存仿真日志、CDC 报告、WNS/WHS、资源利用率和 bitstream 哈希，失败定位到模块与断言。
- 稳定性：复位、满/空、溢出、亚稳态同步与门级网表都要回归；时序为负或 CDC 未签核时阻断发布。
- 安全：只烧录自有或授权板卡；远程更新使用签名镜像与防回滚版本号，调试密钥不得提交仓库。
- 交付与回滚：约束和 bitstream 同版本签名，保留上一稳定镜像；现场失败可回滚并记录板卡 UID。
- 可测验收：满写/空读零破坏、CDC 审查通过、WNS ≥0；简历可写“示例目标：实现 4 深度 FIFO 与两级 CDC 同步，200 次随机向量零丢数，WNS 0.20 ns。”

## 附录

### 附录 A Verilog-2001 / SystemVerilog 可综合语法与常见陷阱速查

| 类别 | 推荐写法（可综合） | 禁用 / 高危写法 |
| --- | --- | --- |
| 默认信号类型 | SystemVerilog `logic`（单驱动） | 盲目全写 `reg` 误导为触发器 |
| 时序块 | `always_ff @(posedge clk)` + `<=` | 时序块内用阻塞赋值 `=` |
| 组合块 | `always_comb` + `=` + 顶部默认值 | 漏 `else/default` 推断 `Latch` |
| 有符号算术 | 显式 `signed` + 位宽扩展 `W'(x)` | 有符号/无符号混算导致负数变正 |
| 参数化位宽 | `(N > 1) ? $clog2(N) : 1` | `N=1` 时 `$clog2(1)=0` 导致 `[-1:0]` |
| 多比特跨时钟 | 格雷码异步 FIFO / Req-Ack 握手 | 直接对多比特总线打 2-FF |
| 分频降速 | 主时钟 + 单周期 Clock Enable (`ce`) | 拿 LUT 计数器输出当 `@(posedge)` 时钟 |
| 延时语句 | 硬件计数器状态机 | `#10` 延时写进可综合 RTL（直接被忽略） |

### 附录 B 常用 XDC/SDC 时序约束与开源 EDA 命令速查

```tcl
# --- 常用 Vivado XDC / Quartus SDC 约束 ---
create_clock -period 10.000 -name sys_clk [get_ports sys_clk]
set_clock_groups -asynchronous -group [get_clocks clk_a] -group [get_clocks clk_b]
set_max_delay -datapath_only -from [get_cells *wptr_gray_reg*] -to [get_cells *wq1_rptr_reg*] 4.000
set_property ASYNC_REG TRUE [get_cells -hier -filter {NAME =~ *sync_ff*}]
set_property IOSTANDARD LVCMOS33 [get_ports {led[*]}]
# 常用诊断命令（Tcl Console）
report_timing_summary -delay_type min_max -max_paths 10
report_cdc -details
report_clock_interaction
```


```bash
# --- 合法开源工具链高频命令 ---
verilator --lint-only -Wall --top-module top rtl/*.sv
iverilog -g2012 -o sim.out rtl/*.sv tb/tb_top.sv && vvp sim.out
verilator --cc --exe --build --trace-fst -Wall -j 0 rtl/top.sv tb/sim_main.cpp -o Vtop
yosys -p "read_verilog -sv rtl/*.sv; synth_ice40 -top top -json top.json"
nextpnr-ice40 --up5k --package sg48 --json top.json --pcf pin.pcf --asc top.asc
gtkwave wave.fst
```


### 附录 C AXI4 / AXI4-Lite / AXI4-Stream 信号与握手规则速查

| 接口类型 | 关键信号组 | 常见位宽/说明 | 核心检查点 |
| --- | --- | --- | --- |
| `AXI4-Lite` | `AWADDR/AWVALID/AWREADY`, `WDATA/WSTRB/WVALID/WREADY`, `BRESP/BVALID/BREADY`, `ARADDR/ARVALID/ARREADY`, `RDATA/RRESP/RVALID/RREADY` | `32/64 bit`，无 Burst，`WSTRB` 按字节写使能 | 读/写地址与数据独立握手；响应 `2'b00 = OKAY` |
| `AXI4-Stream` | `TVALID`, `TREADY`, `TDATA`, `TLAST`, `TKEEP`, `TUSER` | 无地址，`TUSER` 常作视频 SOF 帧起始，`TLAST` 作行尾/包尾 | `TVALID` 不可依赖 `TREADY`；背压时数据严禁变 |
| `AXI4-Full` | 同 Lite + `AWID/AWLEN/AWSIZE/AWBURST`, `WLAST`, `BID`, `ARID/ARLEN/ARSIZE/ARBURST`, `RLAST/RID` | `AWLEN=0..255`（真实拍数 = `AWLEN+1`），`INCR=2'b01` | Burst 不得跨 `4 KB` 地址边界。 |

---

#### R3 定向补强 · fpga-verilog-digital-ic-basics-course

##### 反适用边界：什么时候不要用
- FPGA 不是用 `for` 写软件循环就能得到高性能；时序逻辑要明确每个时钟沿状态，组合逻辑要避免锁存与组合环。 `=`/`<=` 在不同上下文有不同语义，仿真通过不代表综合后可跑：需检查综合告警、时序约束、跨时钟域与复位。
- 不要用 `#delay`、初始值或无限循环作为板上功能，它们不可综合或上电不定；跨时钟域也不能靠两级触发器“应该可以”而不做 CDC/握手/异步 FIFO 验证。 只需处理几路慢信号时改用 MCU，不必为此烧 FPGA；不要关闭 timing analyzer 或忽略关键路径，板级最高频率由最慢路径与 IO 约束决定。
- 开发工具/器件许可按厂商官方说明，只下载来源可信的 bitstream，不用真实工业设备做未限流实验。

## 工程要点与常用工具

### 一、3 条核心工程要点
1. **代码动笔前先做三张表**：画一张「**时钟域划分表**」（所有跨时钟箭头强制圈红标同步方案）、一张「**位宽与定点数小数点表**」（防溢出/防符号混算）、一张「**IO Bank 电压核对表**」（上电前防烧片）。这半小时能省下后面两周的通宵抓波。
2. **永远保持“Lint 零告警 + 综合零 Latch + 报告四零（WNS/WHS ≥ 0, TNS/THS = 0）”**：不要养成对着 200 条黄标警告视而不见的坏习惯——真正的致命 bug（比如位宽截断、信号悬空、被优化掉的分支）永远藏在警告海洋的第 147 行！
3. **写 RTL 优先想“怎么切流水线、怎么进 BRAM/DSP”**：遇到 `WNS < 0` 先看报告里的 Logic Levels 和 Fanout，90% 的情况插一级寄存器或打散高扇出立刻迎刃而解；把“靠改综合策略和加 `false_path` 碰运气”当成下下策。

### 常见故障复盘
> ⚠️ **常见故障**：① 仿真 100% 全绿，上板后系统每隔几小时莫名死机——查完才发现 2 个跨时钟控制脉冲没做 Toggle 同步、复位直接拉了全局按键没做同步释放；② 随手用计数器做了个 `div_clk` 去驱动下级 SPI 逻辑，结果一加功能全片爆出几十条 Hold 违例，怎么降频都修不好；③ 拿 `5V` 传感器模块直插 `3.3V` 或 `1.8V` HP Bank FPGA 引脚，通电一秒整颗芯片该 Bank 永久击穿报废；④ `AXI-Stream` 下游一背压，整个视频流会死锁——查 ILA 发现某手写模块把 `m_valid` 组合依赖了 `m_ready`。
>
> **标准排查顺序**：① 先看 **Timing Summary**（WNS/WHS/TNS/THS）与 **Report CDC / Clock Interaction**，排查是不是约束漏了或跨时钟裸连；② 搜综合日志的 `latch`、`multi-driven`、`undriven`、`width` 四类关键词；③ 上板核对电源电流、IO Bank 电压与复位是否正常释放；④ 插入精简版 **ILA**（加 `mark_debug`）抓真实握手与 FSM 跳转沿，锁定是哪一拍丢了 `valid` 或死锁；⑤ 回写能复现该故障的 **Verilator/SV 自检用例**，修完再 regression 全绿后才允许重新下板。

### 三、常用工具与排查顺序
- **Verilator + GTKWave（OSS CAD Suite）**：最严静态 Lint 与超高速周期精确仿真黄金拍档（100% 合法开源免费）。
- **Yosys + nextpnr**：入门级开源 FPGA（iCE40 / ECP5 / 部分高云）全流程综合与布局布线利器。
- **Vivado ML Standard / Quartus Prime Lite**：主流工业级免费正版授权工具（STA 报告、`report_cdc` 与 ILA/SignalTap 调试标配）。
- **Python (NumPy) / Octave**：提前生成定点化 `Q` 格式 FIR/DDS 系数表（`.hex/.coe`），并产出黄金参考向量喂给自检 Testbench。

> **组合用法口诀**：Python 造定点黄金向量 → Verilator `-Wall` 静态体检 + 极速自检仿真 → 综合清零 Latch 并核对 BRAM/DSP 推断 → 写全 `create_clock` / `clock_groups` / `max_delay` 盯死 WNS/WHS → 精简 ILA 触发抓波闭环上板。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`CDC`** | Change Data Capture | 变更数据捕获：盯数据库日志实时同步改动到下游 |
| **`DMA`** | Direct Memory Access | 直接内存访问：不占 CPU 直接外设↔内存搬数据 |
| **`SoC`** | System on Chip | 片上系统：一颗芯片集成 CPU/GPU/NPU 等模块 |
| **`ADC`** | Analog-to-Digital Converter | 模数转换器：把连续电压值转成数字 |
| **`SPI`** | Serial Peripheral Interface | 比 I2C（双线短距芯片通信总线） 更快但多用线的同步总线，屏幕/Flash 常用 |
| **`ROM`** | Read-Only Memory | 只读存储器：断电不丢数据的固定存储 |
| **`PWM`** | Pulse Width Modulation | 脉宽调制：靠快速开关调灯亮度/电机转速/舵机 |
| **`UART`** | Universal Async. Receiver/Transmitter | 双线串口（TX 发 / RX 收），打日志接模块必用 |
| **`PCB`** | Printed Circuit Board | 印制电路板：焊着电阻电容芯片的那块板子 |
| **`DAC`** | Digital-to-Analog Converter | 数模转换器：把数字信号变回电压或声音 |
| **`RAM`** | Random Access Memory | 运行内存（内存条）：程序干活时的临时桌面，断电数据清空 |
| **`I2C`** | Inter-Integrated Circuit | 两根线（SDA/SCL）挂多颗传感器的短距总线 |
| **`TCP`** | Transmission Control Protocol | 可靠传输协议：先握手、丢包重传，适合网页和文件 |
| **`PCIe`** | Peripheral Component Interconnect Express | 主板上的高速扩展通道，显卡和高速固态硬盘都插在这里 |


### 精通级毕业验收项目与交付标准（FPGA 与 Verilog/SystemVerilog 数字逻辑开发实战：FSM、跨时钟域 CDC、时序收敛与 AXI（32 课 + 3 附录））

- **综合实战任务**：在台架完成最小硬件/仿真闭环（供电测量 → 驱动通信 → 异常看门狗 → 文档与 BOM）。核心检验术语：`CDC`、`DMA`、`SoC`、`ADC`。
- **安全与边界红线**：无人机室内调试必先拆桨；强电/高压严守隔离与持证红线。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 连续运行稳定无复位，断电上电可恢复，实测关键波形/电压留痕 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 未测供电短路就直上电烧板，或忽略上拉/电平匹配/共地 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
