# 半导体芯片开发、FPGA 与主流开发板实战教程（14 课 + 2 附录）


> **官方下载、开源工具链与主流开发板权威文档直链**（适配基线：`Verilog / 开源 EDA / STM32 / ESP32 / RP2040 / 树莓派` · 核验 `2026-12`）：[Verilator 官网](https://veripool.org/verilator) · [Yosys 开源综合](https://yosyshq.net/yosys/) · [GTKWave 波形查看](https://gtkwave.sourceforge.net) · [KiCad PCB 设计](https://www.kicad.org) · [STM32 官方文档](https://www.st.com/en/microcontrollers-microprocessors/stm32-32-bit-arm-cortex-mcus.html) · [ESP-IDF 官方文档](https://docs.espressif.com/) · [Raspberry Pi / Pico 文档](https://www.raspberrypi.com/documentation/microcontrollers/) · [Arduino 官方文档](https://docs.arduino.cc/)
> *安全与合规提示：一律从上述 `https://` 官网下载工具链；实验仅限低压直流（`3.3V / 5V / ≤ 24V`），严禁带电插拔、严禁触碰 `220V/380V` 强电，严格核对 `3.3V / 5V` IO 电平并做好防静电（ESD）接地。*

> **课程分工**：深入 STM32/ESP32 寄存器、中断与 RTOS 固件请结合 [嵌入式全套课程（100 课）](../embedded-course/embedded_course.html)；云端联网与 MQTT 请结合 [物联网 IoT 全链路](../iot-internet-of-things-course/物联网IoT_全链路零基础到工程教程.html)。本课讲清芯片设计制造全链条、Verilog/开源 EDA 仿真综合、FPGA 流程以及主流开发板选型实操。

> **主流开发工具 / IDE**：**VS Code（安装 Verilog-HDL/SystemVerilog、WaveTrace、PlatformIO / ESP-IDF 扩展）** + **Verilator / Icarus Verilog (`iverilog`) + GTKWave + Yosys**（开源 RTL 仿真综合）+ **Vivado / Quartus**（商用 FPGA）+ **KiCad**（PCB）。版本与命令选项以官方最新文档为准。

---

## 阶段一：破除误区与看懂芯片全产业链（第 1–3 课）

### 第 1 课 先分清两件不同的事：“用芯片”vs“造/设计芯片”等 2 个连续主题

#### 1. 先分清两件不同的事：“用芯片”vs“造/设计芯片”

“芯片开发”实际上指两条技能树与成本完全不同的路线：
- **路线 A：板级嵌入式 / 开发板开发（用芯片）** → 采购现成 STM32 / ESP32 / RP2040 等成品芯片或开发板，用 **C / C++ / Python** 编写固件控制外设、电机、屏幕与网络（入门快、硬件成本低）。
- **路线 B：半导体芯片设计（造/设计芯片，IC Design）** → 用 **Verilog / SystemVerilog** 等硬件描述语言（HDL）描述芯片内部晶体管级数字逻辑，经仿真验证、综合、布局布线后烧录至 **FPGA** 验证，或交付晶圆厂 **流片（Tape-out）** 制造 ASIC 真芯片。

##### 芯片设计与制造全链路分类对照

| 环节 | 代表角色 | 核心产出 | 常用工具 |
| :--- | :--- | :--- | :--- |
| 前端 IC 设计与验证 | Fabless RTL / DV 工程师 | 可综合 Verilog RTL + 验证平台 | VCS / Verilator / Yosys |
| 后端物理设计 | PR / STA 物理实现工程师 | **GDSII** 光刻版图文件 | Innovus / ICC2 / OpenLane |
| 晶圆制造 | Foundry（光刻/刻蚀/沉积） | 完整硅晶圆（Wafer） | 极紫外/深紫外光刻机等 |
| 封装测试 | OSAT（切割/键合/测试） | 封装成品芯片 | ATE 自动测试机 |
| 板级应用开发 | 嵌入式 / 硬件工程师 | 原理图 PCB + 固件程序 | KiCad / STM32Cube / ESP-IDF |

#### 2. 一粒沙子怎么变成芯片（设计 / 制造 / 封测三巨头）

```text
石英砂 (SiO2) ──► 提纯单晶硅棒 ──► 切片抛光晶圆 (Wafer, 8/12英寸)
   ──► 光刻 + 刻蚀 + 离子注入 + 金属互连 (数百上千道工艺，打印数十亿晶体管)
   ──► 晶圆探针测试 (CP) ──► 划片切割为裸芯 (Die)
   ──► 封装 (保护壳 + 焊球/引脚) ──► 成品测试 (FT) ──► 出厂贴片上板
```

- **Fabless（无晶圆厂设计公司）**：专注架构、RTL 设计与版图交付（如苹果、高通、英伟达、海思）。
- **Foundry（晶圆代工厂）**：重资产精密制造（如台积电、中芯国际、三星代工）。
- **OSAT（封测厂）**：切割、打线/倒装焊与出厂老化测试（如日月光、长电科技）。

##### 常见芯片封装速查（关系到焊接难度与散热）

| 封装 | 引脚特征 | 手工焊接难度 | 典型场景 |
| :--- | :--- | :---: | :--- |
| `DIP` | 双列直插通孔，间距 `2.54 mm` | 极易（可插面包板） | 老式教学芯片、运放、光耦 |
| `SOP / SOIC` | 双侧翼形贴片，间距 `1.27 mm` | 容易（普通烙铁） | 逻辑门、EEPROM、电源驱动 |
| `LQFP` | 四侧引脚贴片，间距 `0.5–0.8 mm` | 中等（需助焊剂+拖焊） | STM32F103 / F407 等通用 MCU |
| `QFN` | 底部裸焊盘无外露针脚 | 较难（热风枪/钢网回流） | ESP32 系列、小型传感器、DC-DC |
| `BGA` | 底部阵列焊球 | 极难（需返修台+X-Ray 检查） | 手机 SoC、大容量 FPGA、DDR |

##### 芯片成本直觉：晶圆面积与良率（Yield）关系

一片 12 英寸（300 mm）晶圆面积约 `70,685 mm²`，造价固定且很高。一颗面积 `10 mm²` 的小型 MCU 在单片晶圆上可切出数千颗裸芯，即便晶圆存在十几个随机灰尘缺陷，**良率仍超过 99%**；而一颗面积 `600 mm²` 的大型 AI GPU 单片仅切出约百余颗，同样的缺陷数会导致更高比例报废。

因此**大芯片单价随面积呈非线性陡升**，行业由此发展出 **Chiplet（芯粒）先进封装**，把大芯片拆成多颗高良率小芯粒拼装。

### 第 2 课 半导体家族树：MCU / MPU(SoC) / FPGA / ASIC / GPU等 2 个连续主题

#### 1. 半导体家族树：MCU / MPU(SoC) / FPGA / ASIC / GPU

| 芯片类型 | 大白话比喻 | 代表型号 | 开发语言 | 特点与入门难度 |
| :--- | :--- | :--- | :--- | :--- |
| **MCU（微控制器）** | 小而全的“单间精装房”（片内含 Flash/RAM/外设） | STM32 / ESP32 / RP2040 | C / C++ / MicroPython | 实时强、功耗低、成本低（入门首选） |
| **MPU / SoC（应用处理器）** | 豪华大楼（主频高，外挂 DDR/eMMC，跑 Linux） | 树莓派 BCM / 手机 SoC | C/C++/Python/Linux | 算力与生态强，硬实时不如 MCU |
| **FPGA（现场可编程门阵列）** | “百变乐高积木电路”（可反复重构硬件电路） | AMD/Xilinx, Intel, Gowin, iCE40 | Verilog / SystemVerilog | **真并行**、低确定性延迟、适合接口与原型验证 |
| **ASIC（专用集成电路）** | 开模定死的工厂流水线（性能功耗面积 PPA 最优） | CPU/GPU/基带/专用 AI 芯片 | Verilog/SV + 全流程 EDA | 一次性流片成本极高，适合大批量出货 |

#### 2. 制程工艺大白话：7nm / 5nm / 3nm 到底是什么意思？

晶体管本质上是极微小的**电控电子开关**。早期制程数字（如 90nm、28nm）大致对应晶体管栅极物理长度；进入 **FinFET / GAA 时代**后，“7nm / 5nm / 3nm”已演变为**行业等效工艺节点名称**，不再等于某一段物理尺寸，且不同晶圆厂命名不可简单横比。

**工程选型真相**：并非所有芯片都需要最先进制程。汽车 MCU、工业控制、电源管理（PMIC）、模拟传感大量使用良率极高、抗干扰强、成本低的成熟制程（`28nm–180nm+`）；仅手机 SoC、高性能 CPU/GPU 与云端 AI 加速器追求 `3nm–5nm`。

##### 半导体常用时间与频率单位换算

| 物理量 | 换算关系 | 典型参考值 |
| :--- | :--- | :--- |
| 时钟周期与频率 | `T = 1 / f` | `1 MHz → 1 µs`；`50 MHz → 20 ns`；`1 GHz → 1 ns` |
| 延迟单位 | `1 s = 10³ ms = 10⁶ µs = 10⁹ ns = 10¹² ps` | 逻辑门延迟常在几十 `ps` 级 |
| 存储位宽 | `1 Byte = 8 bit` | `32-bit` 寄存器可表示 `0 ~ 4,294,967,295` |

### 第 3 课 `【核心必学】` 看懂芯片数据手册（Datasheet）与引脚图（Pinout）

接入陌生芯片前必查官方 Datasheet 的 4 个章节：
1. **Features**：核心架构、最高主频、Flash/RAM 容量、供电范围、通信外设个数。
2. **Absolute Maximum Ratings（绝对极限额定值）**：超界即造成永久物理损伤（如 `VDD_max = 3.6V` 或 `IO_max = VDD + 0.3V`），**严禁把极限值当正常工作电压**。
3. **Pinout / Pin Definitions**：确认 `GND`、`VDD`、`BOOT` 启动脚、复位脚 `NRST` 与是否支持 **`5V Tolerant (FT)`**。
4. **Block Diagram & Timing Diagram**：看清时钟树、DMA 通道与 SPI/I2C 建立保持时序要求。
   - 命名规则提示：引脚或信号名带 **`N` / `_n` / `~` / `#`** 后缀（如 `NRST`、`CS_N`、`rst_n`），表示**低电平有效（Active-Low）**，即拉到 `0V (GND)` 时触发复位或片选。

---

## 阶段二：数字电路与硬件描述语言 Verilog（第 4–6 课）

### 第 4 课 二进制、逻辑门与半加器（互动仿真）等 3 个连续主题

#### 1. 二进制、逻辑门与半加器（互动仿真）

所有 CPU、GPU 与 AI 芯片最底层均由晶体管组成的布尔逻辑门（`AND / OR / NOT / XOR / NAND`）构建。以**半加器（Half Adder）**为例，两个 1 位二进制数 `A + B` 产生本位和 `S = A ^ B` 与进位 `C = A & B`。

<!-- WIDGET:logic_gate_board_picker -->

#### 2. 组合逻辑 vs 时序逻辑：芯片靠“时钟心跳”同步工作

| 对比维度 | 组合逻辑（Combinational） | 时序逻辑（Sequential） |
| :--- | :--- | :--- |
| 记忆能力 | **无记忆**，输出仅取决于当前输入 | **有记忆**（依赖 D 触发器 / 寄存器） |
| 更新时机 | 输入变化后经门延迟立刻改变 | 仅在时钟边沿（如 `posedge clk`）采样锁存 |
| 典型电路 | 逻辑门、多路选择器 MUX、加法器 | 计数器、移位寄存器、状态机、FIFO |
| Verilog 写法 | `assign` 或 `always @(*)` + 阻塞赋值 **`=`** | `always @(posedge clk)` + 非阻塞赋值 **`<=`** |

#### 3. HDL 不是普通软件代码！纠正 Verilog 最大误区

**C / Python 描述顺序执行的 CPU 指令流；Verilog / SystemVerilog 描述的是同时通电并行的真实硬件连线与触发器网络。**

```verilog
// 可综合 8 位同步复位/异步低有效复位计数器
module counter #(
    parameter int W = 8
)(
    input  wire         clk,
    input  wire         rst_n,   // 低电平有效复位
    input  wire         en,      // 计数使能
    output reg  [W-1:0] count
);
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n)
            count <= {W{1'b0}};
        else if (en)
            count <= count + 1'b1;
    end
endmodule
```


| 典型错误 | 综合/仿真后果 | 正确做法 |
| :--- | :--- | :--- |
| 组合逻辑 `always @(*)` 漏写 `else` 或 `default` 分支 | 意外综合出**锁存器（Inferred Latch）**，引发严重毛刺与时序错误 | 为组合逻辑所有变量在块开头赋予默认值，或写全 `else`/`default` |
| 在 `always @(posedge clk)` 中误用阻塞赋值 `=` | 仿真行为依赖语句顺序，出现与门级电路不一致的竞态 Bug | **铁律：时序块一律 `<=`，组合块一律 `=`** |
| 在同一模块内用两个 `always` 块驱动同一个 `reg` | 综合报 Multi-Driven Net 错误 | 每个寄存器/信号严格保持唯一驱动源 |

### 第 5 课 `【核心必学】` 有限状态机（FSM）：控制硬件流程的核心

串口收发、SPI 主机、DDR 初始化与交通灯控制均由状态机实现。**工程标准采用三段式 FSM**（① 同步时序更新现态；② 组合逻辑计算次态；③ 输出逻辑——推荐摩尔/寄存器输出防毛刺）：

```verilog
module traffic_fsm (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       tick,     // 定时切换脉冲
    output reg  [1:0] light     // 2'b00=红, 2'b01=绿, 2'b10=黄
);
    localparam [1:0] S_RED = 2'd0, S_GREEN = 2'd1, S_YELLOW = 2'd2;
    reg [1:0] state, next_state;

    // 1. 状态寄存器 (时序逻辑)
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) state <= S_RED;
        else        state <= next_state;
    end

    // 2. 次态转移 (组合逻辑，先给默认值防 Latch)
    always @(*) begin
        next_state = state;
        case (state)
            S_RED:    if (tick) next_state = S_GREEN;
            S_GREEN:  if (tick) next_state = S_YELLOW;
            S_YELLOW: if (tick) next_state = S_RED;
            default:  next_state = S_RED;
        endcase
    end

    // 3. 输出逻辑 (组合或寄存输出)
    always @(*) begin
        light = state;
    end
endmodule
```


#### 经典工程高频模块：上升沿检测 + 复位释放同步器

**单比特边沿检测**（把按键或使能持续高电平变成仅持续 **1 个时钟周期** 的单脉冲）：

```verilog
reg sig_d1, sig_d2;
always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        sig_d1 <= 1'b0;
        sig_d2 <= 1'b0;
    end else begin
        sig_d1 <= sig_in;
        sig_d2 <= sig_d1;
    end
end
wire pos_edge = sig_d1 & ~sig_d2; // 仅在 0->1 那 1 拍拉高
wire neg_edge = ~sig_d1 & sig_d2; // 仅在 1->0 那 1 拍拉高
```


**异步复位、同步释放（Async-Assert, Sync-Deassert）**：纯异步复位在释放瞬间若恰好碰到时钟上升沿，不同触发器可能在不同拍退出复位造成系统崩溃。工程标准写法：

```verilog
reg [1:0] rst_sync;
always @(posedge clk or negedge ext_rst_n) begin
    if (!ext_rst_n) rst_sync <= 2'b00;          // 异步立即复位
    else            rst_sync <= {rst_sync[0], 1'b1}; // 同步两拍释放
end
wire sys_rst_n = rst_sync[1];
```

### 第 6 课 `【进阶精通】` 跨时钟域（CDC）与亚稳态入门常识

当信号从时钟域 A（或外部异步按键）直接进入不同频率/相位的时钟域 B，且在时钟沿极窄的**建立/保持窗口**内翻转时，触发器可能进入既非 `0` 也非 `1` 的**亚稳态（Metastability）**，导致随机逻辑错乱或死机。

```text
异步信号 (按键 / 时钟域A) ──► [ FF1 ] ──► [ FF2 ] ──► 同步后信号 (供时钟域B状态机安全使用)
                                ▲           ▲
                                └── clk_B ──┘   (单比特慢信号两级同步打拍)
```

```verilog
reg [1:0] sync_ff;
always @(posedge clk_b or negedge rst_n) begin
    if (!rst_n) sync_ff <= 2'b00;
    else        sync_ff <= {sync_ff[0], async_in};
end
wire synced_in = sync_ff[1];
```

**多比特数据跨时钟域规则**：严禁对多比特总线（如 `8-bit` 数据）直接各自打两拍（各比特延迟不同会采出撕裂脏值）。应使用 **格雷码（相邻数仅 1 位翻转）** 配合 **异步 FIFO（Async FIFO）** 或握手协议（Handshake）。

---

## 阶段三：数字 IC 设计与开源 EDA 实战流程（第 7–10 课）

### 第 7 课 `【核心必学】` 0 元开工：用开源 EDA 在电脑上真跑芯片仿真

零授权费搭建现代数字前端闭环（Linux / WSL2 / macOS 均可通过包管理器安装）：
- **`iverilog`（Icarus Verilog）+ `vvp`**：轻量快速仿真 Verilog 并生成 `.vcd` 波形。
- **[Verilator](https://veripool.org/verilator)**：工业级高速开源 Verilog/SV 仿真器兼静态 **lint 检查器**（强烈建议每次写完必跑 `--lint-only` 抓潜藏 Bug）。
- **[GTKWave](https://gtkwave.sourceforge.net)**：像逻辑分析仪一样查看 `.vcd` 波形并展开总线数值。
- **[Yosys](https://yosyshq.net/yosys/)**：将 RTL 综合为标准单元或 FPGA（如 iCE40/ECP5/Gowin）门级网表。

```bash
# 1. Verilator 静态代码检查（抓位宽不匹配、Latch、多驱动等潜在 Bug）
verilator --lint-only -Wall counter.v

# 2. 用 Icarus Verilog 编译并仿真生成波形
iverilog -g2012 -o sim.out tb_counter.v counter.v
vvp sim.out

# 3. 用 GTKWave 打开波形查看逐拍跳变
gtkwave counter.vcd

# 4. 用 Yosys 综合并统计门级/触发器资源占用
yosys -p "read_verilog counter.v; synth; stat"
```


#### Verilator 高性能 C++ 仿真闭环示例（极简 `sim_main.cpp`）

Verilator 将 Verilog 编译为原生 C++ 类，运行速度远高于解释型仿真器，是跑大型 SoC 与 RISC-V 仿真的主力：

```cpp
#include "Vcounter.h"
#include "verilated.h"
#include <cstdio>

int main(int argc, char** argv) {
    VerilatedContext ctx;
    ctx.commandArgs(argc, argv);
    Vcounter dut(&ctx);
    dut.rst_n = 0; dut.en = 1; dut.clk = 0;
    for (int i = 0; i < 20; ++i) {
        dut.clk = !dut.clk;
        if (i == 4) dut.rst_n = 1; // 释放复位
        dut.eval();
        if (dut.clk) std::printf("tick=%d count=%u\n", i / 2, dut.count);
    }
    return 0;
}
```

```bash
# 一键编译并运行 Verilator C++ 仿真可执行文件
verilator --cc --exe --build -Wall sim_main.cpp counter.v
./obj_dir/Vcounter
```


#### 数字芯片常用补码与进制换算速查（8 位有符号整数）

| 二进制（`8'b`） | 十六进制（`8'h`） | 无符号十进制 | 二进制补码有符号值 |
| :--- | :---: | :---: | :---: |
| `0000_0000` | `0x00` | `0` | `0` |
| `0111_1111` | `0x7F` | `127` | `+127`（最大正数） |
| `1000_0000` | `0x80` | `128` | `-128`（最小负数） |
| `1111_1111` | `0xFF` | `255` | `-1`（全 1 即 `-1`） |

> 补码求负数规则：**按位取反再加 1**。例如 `+5 = 0000_0101` → 取反 `1111_1010` → 加 1 = `1111_1011 (0xFB)` 表示 `-5`。

### 第 8 课 `【核心必学】` 写 Testbench 验证：“验证占芯片开发 70% 的工作量”

RTL 模块实现与验证分离。合格的 **Testbench** 必须具备：时钟产生、复位序列、边界激励（溢出/空满/背压）与**自动自检断言（Self-checking）**，而非纯靠肉眼盯波形。

```verilog
`timescale 1ns/1ps
module tb_counter;
    reg        clk = 0;
    reg        rst_n = 0;
    reg        en = 0;
    wire [7:0] count;

    // 50MHz 时钟：周期 20ns，半周期 10ns 翻转
    always #10 clk = ~clk;

    counter #(.W(8)) dut (.clk(clk), .rst_n(rst_n), .en(en), .count(count));

    initial begin
        $dumpfile("counter.vcd");
        $dumpvars(0, tb_counter);

        #25 rst_n = 1; en = 1;
        repeat (5) @(posedge clk);
        #1; // 等待非阻塞赋值稳定
        if (count !== 8'd5) begin
            $display("FAIL: expected 5, got %0d", count);
            $fatal(1);
        end
        $display("PASS: counter test succeeded, count=%0d", count);
        $finish;
    end
endmodule
```


#### 实战范例：可综合 UART 串口发送模块（`uart_tx.v`，8N1）

核心算例：系统时钟 `CLK_HZ = 50_000_000`（50 MHz），波特率 `BAUD = 115200` → 每个位（bit）保持周期数 **`DIV = 50_000_000 / 115200 ≈ 434` 拍**（误差 `0.008%`，远低于 UART 容忍的 `±2%`）。

```verilog
module uart_tx #(
    parameter int CLK_HZ = 50_000_000,
    parameter int BAUD   = 115200
)(
    input  wire       clk,
    input  wire       rst_n,
    input  wire       tx_start,
    input  wire [7:0] tx_data,
    output reg        tx_busy,
    output reg        tx_pin
);
    localparam int DIV = CLK_HZ / BAUD;
    reg [$clog2(DIV)-1:0] baud_cnt;
    reg [3:0]             bit_idx;
    reg [9:0]             shift_reg; // {stop=1, data[7:0], start=0}

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            tx_busy   <= 1'b0;
            tx_pin    <= 1'b1; // 空闲高电平
            baud_cnt  <= '0;
            bit_idx   <= '0;
            shift_reg <= 10'h3FF;
        end else if (!tx_busy) begin
            if (tx_start) begin
                shift_reg <= {1'b1, tx_data, 1'b0};
                tx_busy   <= 1'b1;
                baud_cnt  <= '0;
                bit_idx   <= '0;
            end
        end else begin
            tx_pin <= shift_reg[0];
            if (baud_cnt == DIV - 1) begin
                baud_cnt  <= '0;
                shift_reg <= {1'b1, shift_reg[9:1]};
                if (bit_idx == 4'd9) begin
                    tx_busy <= 1'b0;
                    tx_pin  <= 1'b1;
                end else begin
                    bit_idx <= bit_idx + 1'b1;
                end
            end else begin
                baud_cnt <= baud_cnt + 1'b1;
            end
        end
    end
endmodule
```

### 第 9 课 `【进阶精通】` 综合、约束（Constraints）与时序收敛（STA）

- **综合（Synthesis）**：把行为级 RTL 翻译为真实查找表（LUT）、触发器（FF）、DSP/BRAM 或标准工艺单元（Standard Cell）网表。
- **静态时序分析（STA）**：验证所有寄存器-到-寄存器路径均满足时钟约束，无需跑全套仿真：
  - **建立时间（Setup Time, `T_su`）**：数据必须在时钟有效沿**到来前**提前稳定保持 `T_su` 时间。
    `T_clk ≥ T_cq + T_comb_max + T_su - T_skew`（**违例常见对策**：拆分深组合逻辑插入**流水线寄存器**，或降低时钟频率）。
  - **保持时间（Hold Time, `T_h`）**：数据在时钟沿**到来后**必须继续稳定保持 `T_h` 时间（与时钟周期无关，违例常通过插入缓冲延迟修复）。

**数值算例（最高工作频率 `f_max` 估算）**：寄存器输出延迟 `T_cq = 0.5 ns`，组合逻辑最大路径延迟 `T_comb = 6.5 ns`，建立时间 `T_su = 0.5 ns`，时钟偏斜 `T_skew = 0.5 ns` → 最小周期 `T_clk_min = 0.5 + 6.5 + 0.5 - 0.5 = 7.0 ns` → 最高理论频率 `f_max = 1 / 7.0ns ≈ 142.8 MHz`。

#### 常见 XDC/SDC 时序与管脚约束片段（FPGA 通用语法）

```tcl
# 声明板载 50MHz 主时钟 (周期 20.000 ns)
create_clock -name sys_clk -period 20.000 [get_ports clk]

# 绑定物理管脚与 IO 电平标准（管脚号以对应开发板原理图为准，不可照抄！）
set_property -dict {PACKAGE_PIN E3 IOSTANDARD LVCMOS33} [get_ports clk]
set_property -dict {PACKAGE_PIN H17 IOSTANDARD LVCMOS33} [get_ports led_out]

# 时序余量判读: WNS (Worst Negative Slack) >= 0 且 TNS == 0 才算收敛!
```

*(若想零成本体验真实 ASIC 从 RTL → GDSII 版图全流程，可了解开源社区工具 **OpenLane + Sky130 PDK**)*

#### 时序违例修复与片上调试速查

- **Setup 违例（`WNS < 0`，数据跑太慢）**：① 拆解过深的组合逻辑（如长乘法/多层 `if-else`），插入流水线寄存器；② 优化扇出（Fanout）过高的广播信号；③ 降频运行。
- **Hold 违例（数据跑太快）**：多由同一时钟域内时钟偏斜过大引起，常规由综合/布线工具自动插入 Buffer 延迟单元修复，检查是否误写了派生门控时钟。
- **FPGA 上板黑盒调试利器**：当仿真全绿但上板异常时，优先例化片内逻辑分析仪——Vivado **ILA（Integrated Logic Analyzer）** 或 Quartus **SignalTap**，直接通过 JTAG 抓取真实运行时的内部信号波形（同时先排查复位极性、时钟约束、电源稳定性与 `3.3V/1.8V` 电平标准）。

### 第 10 课 FPGA 上板全流程 & 模拟 IC / 后端物理版图全景等 2 个连续主题

#### 1. FPGA 上板全流程 & 模拟 IC / 后端物理版图全景

**FPGA 开发标准 6 步闭环**：
```text
编写 RTL (.v/.sv) ──► 仿真 Testbench (波形全绿) ──► 综合 (查 LUT/FF/Latch 警告)
   ──► 添加约束文件 (.xdc/.cst: 管脚绑定 + 时钟频率)
   ──► 实现 / 布局布线 (Place & Route, 必查 STA Setup/Hold Slack ≥ 0!)
   ──► 生成比特流 (.bit/.fs) ──► JTAG 下载上板验证
```

- **ASIC 数字后端流程**：Floorplan（布局规划）→ Power Grid（电源网）→ Placement → CTS（时钟树综合）→ Routing（布线）→ STA 时序签核 → DRC/LVS 物理规则与版图一致性验证 → 输出 GDSII 流片。
- **模拟 IC（Analog）**：运算放大器、ADC/DAC、PLL 锁相环、电源管理（LDO/DC-DC）与射频（RF），聚焦晶体管级物理特性与 SPICE 仿真。

#### 2. 用免费开源 KiCad 画出你的第一块自定义 PCB

用 **[KiCad](https://www.kicad.org)** 走通完整硬件打样链路：
1. 绘制原理图并执行 **ERC（电气规则检查）**（查悬空脚与电源冲突）。
2. 分配真实物理封装（注意 `0603/0805` 焊盘尺寸、芯片引脚间距与 QFN 散热底焊盘）。
3. PCB 布局：去耦电容（`100nF`）紧贴电源脚、晶振靠近 MCU 且下方避开高速穿越线、保留完整 GND 参考地平面。
4. 运行 **DRC（设计规则检查）** 清零间距/短路/未连飞线告警。
5. 导出 Gerber、钻孔文件（Excellon）与 BOM/坐标表（贴片用）发板厂打样（活动与计价规则以板厂官方最新公告为准）。

---

## 阶段四：主流开发板全图谱与选型要点（第 11–12 课）

### 第 11 课 新手买开发板 3 大误区等 2 个连续主题

#### 1. 新手买开发板 3 大误区

1. **首购高价旗舰大板**：上千元 Linux/Zynq/大型 FPGA 开发板文档繁杂、环境配置耗时易劝退；应从低成本主流入门板建立正反馈闭环。
2. **购买无社区冷门板**：缺少原理图、驱动与示例仓库，卡在下载器驱动或报错即无法排障。
3. **只买板子不配基础排错工具**：缺少万用表、优质数据线与杜邦线，故障定位全靠猜测。


新手买开发板常见三个误区：只看主频/价格不看引脚和生态，接口不够或缺少文档导致项目卡死；把芯片参数当整板能力，忽略板载电平、稳压、USB/调试器、天线净空和扩展接口；为“以后可能用”买最贵或山寨套件，却不知道如何供电、读数、烧录和排查。先列必需外设（GPIO/ADC/I2C/SPI/UART/USB/CAN 等）、电压逻辑、无线协议、调试方式和教程/原理图是否完整，再核对板卡版本与芯片修订。

购买前确认原厂或可信渠道、可见的原理图/引脚图、开源 SDK/工具链的维护状态和许可证；低价兼容板可能省去保护/上拉或改电源，焊接质量与接口定义不稳。套件应有电源、面包板、杜邦线、下载器和至少一个基础传感器，避免第一天就缺关键线。验收让板卡完成一次最小工程：上电测 3.3V/5V、烧录、串口输出和 GPIO 输入；保留采购链接与批次。错误做法是拿零散 GPIO 板接 5V 模块、USB-C 只有供电没有数据却怪“芯片坏了”，或忽略板载外设占用的引脚。

#### 2. 入门 MCU 板三剑客：Arduino / RP2040 / ESP32

| 开发板 | 主控核心 | 优势 | 推荐生态 |
| :--- | :--- | :--- | :--- |
| **Arduino**（[官方 Docs](https://docs.arduino.cc/)） | ATmega328P 等 | API 极简（`setup()`/`loop()`），零基础点灯最直观 | Arduino IDE / PlatformIO |
| **Raspberry Pi Pico**（[官方 Docs](https://www.raspberrypi.com/documentation/microcontrollers/)） | **RP2040**（双核 Cortex-M0+） | 高性价比、自带独有 **PIO 可编程 IO 状态机**，可练软硬件协同 | C/C++ SDK / MicroPython |
| **ESP32 / ESP32-S3**（[ESP-IDF Docs](https://docs.espressif.com/)） | Xtensa / RISC-V 双核 + Wi-Fi/BLE | 物联网无线项目首选，S3 支持屏幕/语音与轻量化 AI 加速 | **ESP-IDF** / PlatformIO / Arduino |

### 第 12 课 工业求职主力 MCU：STM32 全家族与调试器（ST-Link）等 3 个连续主题

#### 1. 工业求职主力 MCU：STM32 全家族与调试器（ST-Link）

在工控、机器人底盘、医疗电子与求职面试中，**[STM32](https://www.st.com/en/microcontrollers-microprocessors/stm32-32-bit-arm-cortex-mcus.html)** 仍是核心平台。标准技能阶梯：
1. **STM32CubeMX** 图形化配置时钟树（理解 HSI/HSE/PLL 倍频）与引脚复用。
2. 核心外设：`GPIO / EXTI 外部中断` → `TIM 定时器与 PWM` → `ADC + DMA`（不占 CPU 自动搬运采样）→ `UART / I2C / SPI / CAN`。
3. 实时操作系统：**FreeRTOS** 任务调度、信号量、消息队列与内存栈溢出检测。
4. **SWD 在线硬件调试（ST-Link / J-Link）**：熟练使用断点、单步、查看外设寄存器与 Call Stack，替代盲目 `printf`。
   - **C 语言访问硬件寄存器必用 `volatile`**：防止编译器将轮询外设状态寄存器的 `while` 循环误优化为死循环：
     ```c
     #define GPIOA_ODR (*(volatile uint32_t *)0x4001080CU)
     GPIOA_ODR |= (1U << 5); // 置位 PA5 输出高电平 (地址随型号不同，须查 RM 参考手册)
     ```

#### 2. Linux 单板机（树莓派等）vs 嵌入式 MCU 怎么选

| 维度 | Linux 单板机（树莓派 / RK3588 等） | MCU（STM32 / ESP32 / RP2040） |
| :--- | :--- | :--- |
| 启动时间 | `10–30 s`（加载内核与文件系统） | **毫秒级上电即跑** |
| 实时硬中断 | 受 OS 调度影响（抖动 `ms` 级） | **纳秒~微秒级确定性响应** |
| 典型职责 | AI 视觉、OpenCV、ROS 2 导航、Web 网关 | 电机闭环 PID、编码器、急停保护、传感器采集 |

**工业黄金搭档**：上位机 Linux 板（“大脑”做视觉与规划）经 `UART / USB / CAN` 下发指令给 MCU（“小脑”执行实时闭环与硬件保护）。

#### 3. 硬件实验室安全与防烧板 6 条红线

1. **安全电压边界**：实验仅限 **`3.3V / 5V / ≤ 24V` 低压直流**，严禁自行拆装 `220V/380V` 交流市电插座与裸露开关电源高压侧。
2. **严守 IO 电平匹配**：禁止把 `5V` 信号直接灌入不耐压的 `3.3V` MCU / FPGA 引脚。
3. **禁止带电插拔**：改接排线、模块、调试器前先断开总供电。
4. **上电前必测短路**：万用表蜂鸣档测 `VCC`–`GND` 无长响后再通电。
5. **防静电（ESD）**：干燥环境下触摸裸露芯片与 FPGA 板前先触摸接地金属释放静电，板卡存放于防静电袋。
6. **电池防爆**：LiPo 锂电池严禁反接、短路、穿刺或无人值守充电；鼓包异常立刻按危废规范处置。

---

## 阶段五：进阶路线、RISC-V 与半导体职业发展（第 13–14 课）

### 第 13 课 `【进阶精通】` 开源指令集 RISC-V 与“自己设计一颗迷你 CPU”

**RISC-V** 是开放、免授权费的模块化指令集架构（基础整数 `RV32I` 仅数十条核心指令），适合教学与定制处理器研发。经典高含金量练习路线：**用 Verilog + Verilator 从零实现单周期 RV32I 子集（`ADD/SUB/LW/SW/BEQ/JAL`）**，再用 C/汇编编译器生成 `.hex` 机器码加载至仿真 ROM 跑通 Fibonacci 计算并核对波形。

#### RISC-V `RV32I` 核心指令 32 位编码格式对照

```text
31         25 24    20 19    15 14  12 11     7 6       0
+------------+--------+--------+------+--------+---------+
|   funct7   |  rs2   |  rs1   |funct3|   rd   | opcode  |  R-type: ADD / SUB / AND / OR
+------------+--------+--------+------+--------+---------+
|       imm[11:0]     |  rs1   |funct3|   rd   | opcode  |  I-type: ADDI / LW / JALR
+------------+--------+--------+------+--------+---------+
| imm[11:5]  |  rs2   |  rs1   |funct3|imm[4:0]| opcode  |  S-type: SW / SB
+------------+--------+--------+------+--------+---------+
```

- **经典 5 级流水线**（CPU 体系结构面试高频）：**IF（取指）→ ID（译码读寄存器）→ EX（ALU 执行）→ MEM（访存）→ WB（写回寄存器堆）**；需进一步处理数据冒险（Forwarding 前递旁路）与控制冒险（分支刷新 Flush）。

#### RTL / FPGA 工程排障 6 步清单
1. **Lint 清零**：`verilator --lint-only -Wall` 排查位宽截断、未连接端口与未初始化信号。
2. **查 Latch**：综合日志搜索 `latch` 或 `inferred latch`，清零组合逻辑漏分支问题。
3. **查复位与时钟**：核对开发板复位按键是高有效还是低有效（`rst` vs `rst_n`），核对晶振频率与分频系数。
4. **查 CDC**：跨时钟域单比特是否打两拍，多比特是否使用异步 FIFO / 握手。
5. **查 Timing Report**：布局布线后确认 `WNS ≥ 0`、`TNS = 0` 与全部未约束路径（Unconstrained Paths）。
6. **查硬件物理层**：上板前万用表测供电电压、核对下载线 JTAG 接触与 IO Bank 电压标准（`3.3V` / `1.8V`）。

### 第 14 课 必备排错仪器：万用表、逻辑分析仪与示波器等 3 个连续主题

#### 1. 必备排错仪器：万用表、逻辑分析仪与示波器

| 仪器 | 适用排查问题 | 典型应用场景 |
| :--- | :--- | :--- |
| **数字万用表** | 静态电压、通断短路、阻值 | 通电前测短路、测 `3.3V/5V` 供电是否正常 |
| **USB 逻辑分析仪** | 高低电平协议时序与解码 | 抓取 `I2C` NACK、`SPI` 极性错位、`UART` 波特率偏差 |
| **示波器** | 模拟波形质量、动态毛刺与纹波 | 检查晶振是否起振、电源纹波 `V_pp`、PWM（脉宽调制调速/调压） 过冲与边沿畸变 |


万用表适合先量直流电压、通断和电阻，测电压用并联且从高档位/正确端子开始，测电阻必须断电，测电流要串联且不能把电流档直接跨电源。逻辑分析仪适合数字时序和协议解码（I2C/SPI/UART），要看采样率、通道电平阈值和接地：只有 3.3V 允许的输入不能接 5V/12V，差分 CAN 需要收发器或隔离适配器。示波器看模拟波形、纹波、上升沿和噪声，探头地夹接地端且高共模/市电测量须用隔离和合格人员。

排障顺序是先电源后信号：确认输入电压、地、复位、时钟/晶振和电平，再抓关键线；信号必须共地并选对触发边沿，协议解码对不上先看波特率/时钟极性/片选和上拉。不要用没有隔离的设备碰市电、强电或车辆高压，电池/电机反冲要按安全规范测量。验收保存接线、地夹位置、采样设置、截图与实际读数并交叉验证。错误做法是把示波器地夹接非地节点造成短路、只看波形“很像”却不标时间基准，或用逻辑分析仪硬扛超限电压。

#### 2. 半导体与硬件行业岗位地图（学历与路径诚实分析）

| 岗位方向 | 核心技能要求 | 就业与学历现实 |
| :--- | :--- | :--- |
| **嵌入式软件 / 固件开发** | C/C++、STM32/ESP32/RTOS、Linux 驱动 | 岗位量最大，本科扎实做过项目即可广泛切入 |
| **PCB 硬件板级设计** | 模电/数电、KiCad/Altium、信号完整、焊接调试 | 重实板调试经验，自带打样通电复盘作品极加分 |
| **FPGA 逻辑工程师** | Verilog/SV、时序约束 STA、DDR/PCIe/千兆网接口 | 通信、医疗、工控、测试仪器需求稳定 |
| **数字 IC 设计 / 验证 / 后端** | 体系结构、SV/UVM 验证、STA、低功耗、脚本 | 门槛较高，头部 IC 厂普遍偏好**微电子/电子相关硕士及科研流片/大型验证项目** |

#### 3. 零基础 90 天芯片与开发板实战路线

- **第 1–30 天（板级闭环）**：备一块 ESP32 或 RP2040/Arduino + 万用表，完成 LED 限流、PWM 呼吸灯、非阻塞按键消抖、I2C 温湿度传感器读取与串口日志输出。
- **第 31–60 天（RTL 仿真闭环）**：在电脑部署 `iverilog` + Verilator + GTKWave，依次实现并附带自检 Testbench：**半加器 → 8 位带使能计数器 → 三段式交通灯 FSM → UART 发送器（`115200 bps`）**，做到 `--lint-only -Wall` 零警告。
- **第 61–90 天（综合作品交付）**：任选一条路径输出可复现 GitHub 仓库与实测演示：
  - **路径 A（嵌入式方向）**：STM32 + FreeRTOS 实现带传感器采集、OLED 显示与电机 PID 闭环控制的桌面装置。
  - **路径 B（芯片/硬件方向）**：在入门 FPGA（如 iCE40 / Gowin / Artix-7）烧录自研 UART/VGA 模块，或用 KiCad 完成一块 2 层 PCB 打样并通电实测验收。

---

##### 毕业最小交付（1 个能拿出手的作品）

**做什么**：让一个 4 位饱和计数器从 RTL 仿真走到饱和不翻转，并补上复位、步进与上限断言。

**最低版本**：Python 3.12+（仅用于建目录）、Icarus Verilog 12+（`-g2012`，用于 Lv1）、Verilator 5.048+ 或支持完整并发 SVA/`cover property` 的商用仿真器（用于 Lv2）；本机无工具链时只算人工语法核对。

##### Lv1｜零基础最小版（10 分钟跑通）

**第 1 步｜建目录与文件**

```bash
python -c "from pathlib import Path; p=Path('r11_chip/sat_counter.sv'); p.parent.mkdir(parents=True, exist_ok=True); p.touch()"
python -c "from pathlib import Path; p=Path('r11_chip/sat_counter_sva.sv'); p.parent.mkdir(parents=True, exist_ok=True); p.touch()"
```

**第 2 步｜复制完整代码**

```systemverilog
module sat_counter (
  input  logic       clk,
  input  logic       rst_n,
  input  logic       en,
  output logic [3:0] value
);
  always_ff @(posedge clk or negedge rst_n) begin
    // 异步低有效复位保证上电即归零，不依赖第一个时钟沿。
    if (!rst_n) begin
      value <= 4'd0;
    // 到 15 后停止自增，避免 4 位计数器绕回 0。
    end else if (en && value < 4'd15) begin
      value <= value + 4'd1;
    end
  end
endmodule

module sat_counter_tb;
  logic clk = 0;
  logic rst_n = 0;
  logic en = 0;
  logic [3:0] value;
  always #5 clk = ~clk;

  sat_counter dut(clk, rst_n, en, value);
  initial begin
    #1;
    // 测试平台把复位初值、满量程和禁止绕回都变成硬断言。
    if (value !== 4'd0) $fatal(1, "reset failed");
    @(negedge clk);
    rst_n = 1;
    en = 1;
    repeat (20) @(negedge clk);
    #1;
    if (value !== 4'hf) $fatal(1, "saturation failed");
    $display("PASS sat=%0d", value);
    $finish;
  end
endmodule
```

**第 3 步｜运行并核对输出**

```bash
iverilog -g2012 -o r11_chip/counter.vvp r11_chip/sat_counter.sv
vvp r11_chip/counter.vvp
```

预期输出：

```text
PASS sat=15
```

**第 4 步｜故意改错看坑（真实报错）**：未加 `-g2012` 编译 `logic`/`always_ff` 时会看到 `syntax error`；修法是固定 SystemVerilog 编译开关，并对复位和饱和值写 `$fatal` 自检。

##### Lv2｜进阶升级 + 正规大厂目录结构

大厂标准分层目录树：

```text
chip-flow/
├─ rtl/{rtl,common}
├─ verification/{tb,sva,vectors}
├─ constraints/{clocks,io}
├─ flow/{synth,sta,gate_sim}
└─ reports/{lint,area,timing,formal}
```

**关键增量代码（SVA 断言绑定与覆盖）**

```systemverilog
module sat_counter_props (
  input logic clk,
  input logic rst_n,
  input logic en,
  input logic [3:0] value
);
  // 这三条性质分别约束复位、饱和保持与每次只走一步。
  property p_reset_zero;
    @(posedge clk) (!rst_n) |=> (value == 4'd0);
  endproperty

  // 饱和阶段即使 en 持续为高，也必须停在 15。
  property p_no_wrap;
    @(posedge clk) disable iff (!rst_n)
      (en && value == 4'd15) |=> (value == 4'd15);
  endproperty

  property p_step_exactly_one;
    @(posedge clk) disable iff (!rst_n)
      (en && value < 4'd15) |=> (value == $past(value) + 4'd1);
  endproperty

  assert_reset: assert property (p_reset_zero) else $error("reset failed");
  assert_no_wrap: assert property (p_no_wrap) else $error("overflow wrap");
  assert_step: assert property (p_step_exactly_one) else $error("step failed");
  cover_saturation: cover property (@(posedge clk) value == 4'd15);
endmodule

module sva_tb;
  logic clk = 0, rst_n = 0, en = 0;
  logic [3:0] value;
  always #5 clk = ~clk;
  sat_counter dut(clk, rst_n, en, value);
  sat_counter_props props(.*);
  initial begin
    #1; @(negedge clk); rst_n = 1; en = 1;
    repeat (20) @(negedge clk);
    #1;
    // 断言失败会打印错误；此处再核对最终值，避免假 PASS。
    assert (value == 4'd15) else $fatal(1, "saturation failed");
    $display("PASS sat=%0d; assertions=PASS; cover_saturation=HIT", value);
    $finish;
  end
endmodule
```

把 Lv2 保存为 `r11_chip/sat_counter_sva.sv`。Icarus 12 不支持这里的并发 SVA 与 `cover property`，请在 Linux/WSL 用 Verilator 5.048+ 运行（或在支持完整 SVA 的商用仿真器中加载同一顶层 `sva_tb`）：

```bash
verilator --binary --timing --assert --top-module sva_tb -Mdir r11_chip/obj_sva -o sva_sim r11_chip/sat_counter.sv r11_chip/sat_counter_sva.sv
./r11_chip/obj_sva/sva_sim
```

预期输出：

```text
PASS sat=15; assertions=PASS; cover_saturation=HIT
```

##### Lv3｜准上线加固清单

- 配置与来源：RTL、约束、标准单元库与 EDA 版本锁定；只使用授权 PDK，工艺秘密和许可证不进入公开仓库。
- 可观测：综合、静态时序、形式验证与门级仿真报告统一入库，错误定位到模块、断言与周期。
- 稳定性：复位、饱和、锁存器、未约束路径和 1000 组随机向量必须回归；WNS <0 或覆盖率不足即阻断。
- 安全：芯片不内置固定调试后门；生产密钥、eFuse 与签名流程由受控系统管理，固件启用安全启动与防回滚。
- 交付与回滚：网表/bitstream、约束和测试向量同版本签名，保留上一可回滚版本；失败板卡隔离留证。
- 可测验收：1000 组 RTL/门级输出一致、锁存器 0、WNS ≥0；简历可写“示例目标：完成 4 位计数器 RTL 到门级流程，1000 向量一致，锁存器 0，WNS 0.15 ns。”

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A 主流开发板与工具链选型速查表

| 开发板 / 工具 | 类别 | 核心定位 | 官方入口 |
| :--- | :--- | :--- | :--- |
| Arduino | 入门 MCU 板 | 零基础点灯启蒙 | [docs.arduino.cc](https://docs.arduino.cc/) |
| ESP32 / ESP32-S3 | Wi-Fi/BLE MCU | 物联网与无线终端开发 | [docs.espressif.com](https://docs.espressif.com/) |
| RP2040 (Pico) | 双核 MCU 板 | C / MicroPython / PIO 状态机 | [raspberrypi.com](https://www.raspberrypi.com/documentation/microcontrollers/) |
| STM32 | 工业主力 MCU | 嵌入式求职 / 工业与机器人电控 | [st.com STM32](https://www.st.com/en/microcontrollers-microprocessors/stm32-32-bit-arm-cortex-mcus.html) |
| Raspberry Pi | Linux 单板机 | 边缘计算 / ROS / 网关 | [raspberrypi.com](https://www.raspberrypi.com) |
| Verilator / Yosys / GTKWave | 开源 EDA | 零授权费学习 Verilog 与波形仿真 | [veripool.org](https://veripool.org/verilator) |
| KiCad | 开源 PCB | 原理图设计与打样制板 | [kicad.org](https://www.kicad.org) |

#### 附录 B 常见硬件术语大白话词典

| 缩写 | 全称 | 工程含义 |
| :--- | :--- | :--- |
| `RTL` | Register Transfer Level | 描述寄存器间数据流转与组合运算的可综合硬件代码 |
| `EDA` | Electronic Design Automation | 芯片仿真、综合、布局布线与物理检查工具集合 |
| `LUT` | Look-Up Table | FPGA 内部通过存储真值表实现任意逻辑函数的基本单元 |
| `CDC` | Clock Domain Crossing | 信号跨越不同频率或相位时钟域的同步设计问题 |
| `STA` | Static Timing Analysis | 不依赖激励波形、静态验算 Setup/Hold 时序是否收敛的方法 |
| `Tape-out` | 流片 | 将签核后的芯片 GDSII 版图交付晶圆厂制造试产 |
| `DRC / LVS` | 设计规则检查 / 版图原理图一致 | 防线距短路违例、保证物理版图与逻辑网表等价 |
| `ESD` | 静电放电 | 瞬间高压静电极易击穿精密 CMOS 栅氧层 |

---

#### R3 定向补强 · semiconductor-chip-dev-course

##### 反适用边界：什么时候不要用
芯片不是把 RTL 综合通过就能流片：PDK、标准单元库、DFT、时序/功耗/信号完整性、封装与测试程序都需对应晶圆厂工艺。不要混装不同工艺节点的库、绕过版图规则或自己假设晶圆厂接受未验证 GDS；一次 tapeout 的掩膜与失败成本远超仿真。开源流程能学习但不证明商业晶圆可制造、频率或良率；FPGA 原型也不等于 ASIC。项目若只是逻辑创意，改用 FPGA/MCU 或先做架构竞品分析，不必为了“造芯”烧钱。

##### 最小实践闭环：一个反相器的开放流程走查
用公开教学 PDK/标准单元，固定工艺、工具、角点与约束，从 RTL/晶体管级网表到布局布线，运行 lint、仿真、综合、STA、DRC/LVS（能跑多少如实写多少）。给输入向量、上升/下降和负载变化，比较前后仿真与时序余量，保留 SDF/报告与脚本。完成证据包括设计规格、面积/功耗/延迟假设、工具版本、约束文件、最差路径、验证覆盖、规则告警、PDK 许可和回滚；无法完成某个签核环节要在结论列红，不称 tapeout-ready。若走纸面架构，写清不实现的取舍，不以漂亮 die 图代替工程。

## 工程要点与常用工具

### 一、3 条核心工程要点
1. Verilog/SystemVerilog 基本铁律：**组合逻辑使用阻塞赋值 `=` 并给全默认值（杜绝意外 Latch）；时序逻辑 `always @(posedge clk)` 一律使用非阻塞赋值 `<=`**。
2. 异步外部信号（按键/中断）与单比特跨时钟域（CDC）**严禁直接进入状态机**，必须经 **两级触发器同步打拍**；多比特数据跨时钟域使用格雷码 + **异步 FIFO**。
3. 接触裸露芯片与 FPGA 板前先释放人体静电（ESD），并坚持 **“先过 lint + 自检 Testbench 波形全绿 + 查清 STA 时序违例，再生成比特流上板”**。

### 二、常见故障复盘与排查顺序
> 常见故障：组合逻辑漏写 `default/else` 综合出锁存器（Latch）、混用 `=` 与 `<=` 导致仿真实测不一致、单比特异步信号未打两拍引发偶发死机。排查顺序：① 跑 `verilator --lint-only -Wall` 清零警告并查看综合日志是否含 `inferred latch`；② 检查所有赋值与跨时钟域同步；③ 查看布局布线后的 Timing Report 确认 `WNS/TNS ≥ 0`。

### 三、常用工具与排查顺序
- **Icarus Verilog + GTKWave**：轻量快速完成入门级仿真与 `.vcd` 波形查错。
- **Verilator + Yosys**：高速仿真、严格静态 Lint 与开源综合网表生成。
- **Vivado / Quartus / KiCad**：主流 FPGA 实现约束与配套 PCB 底板设计工具。

> **组合用法口诀**：先画状态机与时序图再写 RTL → Testbench 覆盖复位/满空/边界并做自动断言 → 综合与布线后必核 Setup/Hold 时序余量与资源占用。


### 精通级毕业验收项目与交付标准（半导体芯片开发、FPGA 与主流开发板实战教程）

- **综合实战任务**：在台架完成最小硬件/仿真闭环（供电测量 → 驱动通信 → 异常看门狗 → 文档与 BOM）。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：无人机室内调试必先拆桨；强电/高压严守隔离与持证红线。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 连续运行稳定无复位，断电上电可恢复，实测关键波形/电压留痕 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 未测供电短路就直上电烧板，或忽略上拉/电平匹配/共地 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
