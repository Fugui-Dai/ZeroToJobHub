# STM32 裸机、HAL/LL 与 FreeRTOS 固件开发精通：时钟 DMA、外设总线、低功耗与 IAP 升级（32 课 + 3 附录）


> **硬件与电气安全边界**：嵌入式实验与量产调试必须严格遵守低压直流实验台安全规范。1）**严禁使用普通示波器地夹、ST-Link/J-Link 或 USB 调试器直接探测未隔离的市电交流（AC 220V/110V）及强电高压母线**，调试强电驱动板必须使用高压差分探头与隔离变压器；2）**锂电池实验须配保护板（BMS）与限流稳压电源**，严禁短路、反接、过充或穿刺电池，调试电机/功率板先限流再满载；3）**做好防静电（ESD）与焊接安全**：佩戴接地防静电手环操作暴露芯片，电烙铁/热风枪使用后断电归位并保持通风，避免无铅/含铅焊烟吸入；4）Bootloader、Flash 选项字节与读保护（RDP）实验务必在自有开发板上验证，切勿在未确认恢复方案前锁死 SWD 调试接口。

## 阶段一：零基础筑基——Cortex-M 架构、内存映射、时钟树与现代工具链（第 1–6 课）

### 第 1 课 `【零基础必修】` 互动实验室：PWM 定时器、RTOS 内存续航与 HardFault 取证

刚入门 STM32 的开发者最常犯两个错误：一是把外设参数当成“填 CubeMX 碰运气”——定时器分频多减了个 1、UART 波特率误差飙到 3% 却以为线材接触不良；二是等到产品现场随机死机、电池一个月耗干、FreeRTOS 莫名卡死时，只能盲目加 `printf` 猜 Bug。真正成熟的固件工程师，从动手写第一行 C 代码前，就会先用可量化的数字算清时钟、周期、SRAM 裕量与功耗账本，并在出问题时靠硬件寄存器精准取证。

在展开 32 课的系统学习之前，先使用下方内置的**离线三标签 STM32 与 FreeRTOS 工程实验室**。你可以在浏览器里直接拨动寄存器参数、内存分配和电池指标，实时看到硬件行为和风险边界，并在后续每一阶段学习完毕后回来做交叉验证。

<!-- WIDGET:stm32_rtos_lab -->

第一个标签页是 **PWM 定时器与 UART 波特率误差计算器**。点击预设“F4 电机 20 kHz @168MHz”，你会立刻看到 `PSC = 0`、`ARR = 8399` 时计数时钟达 168 MHz、最小脉宽分辨率约 6 ns、等效位宽高达 13.04 bit；而切到“F1 舵机 50 Hz @72MHz”时，`PSC = 71`、`ARR = 19999` 刚好让每个计数刻度等于 1 μs，舵机 1.5 ms 中位就是直观的 `CCR = 1500`。

下方的 USART BRR 计算器会直观提醒你：当 APB 时钟较低而目标波特率飙升到 921600 bps 时，OVER16 模式的相对误差可能突破 1.5%，随时触发 `FE`（帧错误）乱码。

第二个标签页是 **FreeRTOS 堆/栈与低功耗续航估算器**。切换“F103C8 (20KB SRAM) 精简节点”与“F407 (128KB SRAM) 工业控制”，你会清楚看到为什么小容量 MCU 上乱开 4 KB 任务栈或滥用队列会快速耗尽 Heap；再把休眠电流从 6.5 μA 改成 80 μA，续航条会立刻报警——很多野外节点并非软件逻辑耗电，而是某一个忘记配置的浮空 GPIO（芯片通用输入输出引脚） 在默默漏电。

第三个标签页是 **HardFault / I2C（双线短距芯片通信总线） / DMA 故障取证决策树与 CFSR 解码器**。遇到崩溃时切忌第一时间重启，输入 `0x00008200` 试试，它能秒级拆解出 `PRECISERR + BFARVALID`，告诉你崩溃现场的精确非法地址就躺在 `SCB->BFAR` 寄存器里。学会用这套工具化思维，你就已经领先绝大多数只会抄例程的初学者了。

### 第 2 课 `【零基础必修】` STM32 产品家族与 ARM Cortex-M 内核全景

面对 ST 官方动辄上千颗料号的 STM32 家族，新手第一关往往卡在“该买哪块板子、项目该选 F1 还是 G4 还是 H7”。STM32 的命名逻辑其实高度规整：`STM32` + 系列代号（性能/低功耗定位）+ 主线特性 + 引脚数 + Flash 容量。选型时先抓**内核代际、主频、FPU/DSP、外设特色与功耗档位**这五个硬指标，而不是盲目追高主频。

| 代表系列 | ARM 内核 | 典型主频 | 标志性硬件特色 | 典型工业与产品场景 |
| :--- | :--- | :--- | :--- | :--- |
| STM32F1 (经典) | Cortex-M3 | 72 MHz | 生态最庞大、资料极多，无硬件 FPU，老旧 bxCAN/I2C | 教学入门、低成本小家电、老产品维护（不推荐新立项重度使用） |
| STM32F4 (主流) | Cortex-M4F | 84–180 MHz | 单精度 FPU + DSP 指令、双缓冲 DMA、部分带 DCMI/ETH | 飞控、3D 打印机、工业采集板、中小型音频与电机控制 |
| STM32G4 (混合信号) | Cortex-M4F | 170 MHz | 高精度 HRTIM (184 ps)、CORDIC/FMAC 数学加速、FDCAN | 数字电源（LLC/PFC）、FOC 伺服电机、高精度测量仪器 |
| STM32H7 (旗舰) | Cortex-M7 (+M4) | 280–550 MHz | 双精度 FPU、I/D-Cache、TCM、多域总线矩阵、LTDC/JPEG | 边缘 AI、工业 HMI 屏、高速频谱仪、多轴运动控制器 |
| STM32U5 / L4 (超低功耗) | Cortex-M33 / M4F | 80–160 MHz | TrustZone 安全隔离、LPBAM 低功耗后台自治、nA 级关断 | 电池物联网终端、便携医疗仪、水电气表、穿戴健康设备 |
| STM32WB / WL (无线) | Cortex-M4 + M0+ | 48–64 MHz | 片上集成 BLE/Thread/Zigbee 或 LoRa 射频协处理器 | 智能门锁、Matter 传感器、远程农林 LoRaWAN 节点 |

从软件工程师视角看，**ARM Cortex-M 内核**替你屏蔽了大量芯片厂商差异，所有 STM32 都共享同一套内核外设（SCB 系统控制块、NVIC 嵌套向量中断控制器、SysTick 系统节拍定时器、MPU 内存保护单元、DWT 周期计数器）。需先掌握以下三个内核机制：

1. **哈佛总线与 Thumb-2 指令集**：Cortex-M 采用 I-Code（取指）、D-Code（数据）、S-Bus（系统外设）三条并行总线，能同时取指令和读写 SRAM；所有指令均遵循 Thumb-2 编码，且函数指针的**最低位 bit0 必须为 1**（代表进入 Thumb 状态），否则 CPU 立刻触发 `INVSTATE` 异常。
2. **双堆栈指针（MSP 与 PSP）**：内核自带主堆栈指针 MSP（复位默认及所有中断 Handler 强制使用）和进程堆栈指针 PSP（供 FreeRTOS 等 RTOS 的各用户任务独立使用）。这种硬件级隔离让任务栈爆掉时更容易被监控和隔离。
3. **运行特权级（Handler / Thread 模式）**：所有中断服务程序运行在特权级 Handler 模式；主程序运行在 Thread 模式，可按需降级为非特权级并配合 MPU 实现内存防篡改保护（例如禁止用户任务修改内核关键区）。

实战选型建议：新项目尽量从 **F4、G4 或 U5** 起步，既规避了 F1 老一代 I2C 硬件缺陷，又能享受现代 LL/HAL 库、硬件 FPU 和更完善的功耗/安全特性。如果项目涉及高精度电机控制，G4 几乎是不二之选；如果涉及大屏 UI 或高速网络采集，直接上 H7 并从第一天就规划好 D-Cache 与 MPU。

### 第 3 课 `【零基础必修】` 内存映射与链接脚本：Flash、SRAM、CCM/DTCM 边界

很多固件 Bug——比如“全局变量莫名被改写”“DMA 往 CCMRAM 搬数据直接卡死”“程序越大越容易莫名 HardFault”——根源都在不了解芯片的 **4 GB 统一物理地址空间**。Cortex-M 把代码、内存、片上外设和内核寄存器全部线性编排进同一套 32 位地址里：

| 地址区间（典型值） | 区域名称 | 物理介质与总线归属 | 固件工程关键陷阱 |
| :--- | :--- | :--- | :--- |
| `0x0000_0000 – 0x07FF_FFFF` | Boot 别名区 | 映射到 Flash / System Memory / SRAM | 由 BOOT0/BOOT1 引脚或选项字节决定启动来源 |
| `0x0800_0000 – 0x081F_FFFF` | Main Flash | 非易失代码与只读常量区 | 写入必须先按页/扇区擦除，擦写次数通常约 1 万次 |
| `0x1000_0000 – 0x1000_FFFF` | CCMRAM (F4) | 紧耦合内核数据 RAM（直连 D-Bus） | **普通 DMA 无法访问 CCMRAM**（仅 CPU 可达），放 DMA 缓冲必死 |
| `0x2000_0000 – 0x2001_FFFF` | SRAM1 / DTCM | 易失读写数据、堆栈、缓冲 | H7 的 **DTCM (`0x2000_0000`) 同样不被普通 DMA1/2 直接访问** |
| `0x2400_0000 – 0x2407_FFFF` | AXI SRAM (H7) | 大容量高速主 SRAM（走 AXI 矩阵） | DMA1/DMA2 与以太网最常用的缓存区，但需注意 D-Cache 一致性 |
| `0x4000_0000 – 0x5FFF_FFFF` | Peripheral | APB1 / APB2 / AHB 片上外设寄存器 | 必须先开启 RCC 对应时钟再读写，否则触发 BusFault |
| `0xE000_0000 – 0xE00F_FFFF` | PPB 内核私有外设 | NVIC、SCB、SysTick、MPU、ITM | `SCB->VTOR`、`SCB->CFSR` 全部位于此处，跨 STM32 通用 |

连接你的 C 源码与这些物理地址的桥梁，是 **GCC 链接脚本（`*.ld`）**。它明确规定了哪些段放进 Flash（掉电不丢），哪些段放进 SRAM（上电运行），以及堆栈边界在哪里：

```ld
/* 精简版 STM32F407 链接脚本核心结构 */
MEMORY
{
  FLASH (rx)  : ORIGIN = 0x08000000, LENGTH = 1024K
  RAM   (xrw) : ORIGIN = 0x20000000, LENGTH = 128K
  CCMRAM(rw)  : ORIGIN = 0x10000000, LENGTH = 64K
}

_estack = ORIGIN(RAM) + LENGTH(RAM); /* 主栈顶 MSP 初始值：高地址向下生长 */

SECTIONS
{
  .isr_vector : { KEEP(*(.isr_vector)) } > FLASH  /* 向量表必须在 Flash 首地址 */
  .text       : { *(.text*) *(.rodata*) } > FLASH /* 代码与 const 常量 */

  _sidata = LOADADDR(.data); /* .data 初值存放在 Flash 的 LMA 地址 */
  .data : {
    _sdata = .;
    *(.data*)
    _edata = .;
  } > RAM AT > FLASH         /* 运行地址在 RAM(VMA)，加载地址在 Flash(LMA) */

  .bss (NOLOAD) : {
    _sbss = .;
    *(.bss*) *(COMMON)
    _ebss = .;
  } > RAM                    /* 未初始化或初值为 0 的全局变量，不占 Flash */
}
```


作为合格的固件工程师，每次编译完都要学会用 `arm-none-eabi-size` 看一眼三个核心数字：`text`（代码+只读常量，占 Flash）、`data`（有非零初值的全局变量，同时占 Flash 和 SRAM）、`bss`（初值为 0 的全局变量，只占 SRAM）。如果在函数里声明了一个 `const uint8_t lut[4096]` 却漏写了 `const`，它就会从只读 Flash 悄悄搬进宝贵的 SRAM 里，白白吃掉 4 KB 内存！

而在 H7 上做 DMA 时，使用 `__attribute__((section(".dma_buf")))` 配合链接脚本将缓冲精确锁进非 Cache 的 AXI SRAM / SRAM1，是从根源上杜绝疑难杂症的标准工程做法。

### 第 4 课 `【零基础必修】` 启动文件全流程解析：上电第一条指令到进入 main

按下复位键到 `main()` 的第一行代码真正执行，中间到底发生了什么？掌握这段启动汇编，才能理解 Bootloader 跳转、全局变量为何自动变零，以及为什么某些 C++ 构造函数或硬件错误在进 `main()` 前就崩溃了。

STM32 上电后硬件自动完成两步：**第一，从 `0x0000_0000`（经 Boot 映射后即 Flash 起始 `0x0800_0000`）读取第一个 32 位字装入 MSP 作为主栈顶；第二，读取第二个 32 位字装入 PC 寄存器并跳转**，这个地址就是向量表里的 `Reset_Handler`。

下面是一段典型的 GCC 风格 `startup_stm32.s` 核心逻辑：

```armasm
Reset_Handler:
  ldr   r0, =_estack        /* 可选：显式重装栈顶指针 */
  mov   sp, r0

  /* 1. 把 .data 段的初始值从 Flash(_sidata) 拷贝到 SRAM(_sdata.._edata) */
  ldr   r0, =_sdata
  ldr   r1, =_edata
  ldr   r2, =_sidata
  movs  r3, #0
  b     LoopCopyDataInit
CopyDataInit:
  ldr   r4, [r2, r3]
  str   r4, [r0, r3]
  adds  r3, r3, #4
LoopCopyDataInit:
  adds  r4, r0, r3
  cmp   r4, r1
  bcc   CopyDataInit

  /* 2. 将 .bss 段 (_sbss.._ebss) 全部清零 */
  ldr   r2, =_sbss
  ldr   r4, =_ebss
  movs  r3, #0
  b     LoopFillZerobss
FillZerobss:
  str   r3, [r2]
  adds  r2, r2, #4
LoopFillZerobss:
  cmp   r2, r4
  bcc   FillZerobss

  bl    SystemInit          /* 3. 配置早期时钟、FPU、VTOR 偏移 */
  bl    __libc_init_array   /* 4. 调用 C++ 全局对象构造函数 / init_array */
  bl    main                /* 5. 正式跳入用户 C 代码世界 */
  b     .                   /* 若 main 返回，原地死循环兜底 */
```


看清了这段流程，以下三个常见问题可直接理清：
- **为什么 `int g_flag = 5;` 上电确实是 5，而 `int g_buf[100];` 一定是 0？** 因为 `Reset_Handler` 在跳进 `main` 前替你搬运了 `.data` 并清零了 `.bss`。如果某些关键变量希望**软复位后不丢失**（例如崩溃现场日志、重启次数计数器），可以把它们放进标有 `(NOLOAD)` 的 `.noinit` 段，启动代码不去清零它，上电后就能读到上一次复位前的遗留现场。
- **为什么默认中断向量表里没有写的 ISR 会死机？** 启动文件把所有未覆盖的中断处理函数都用 `.weak` 弱符号指向了 `Default_Handler`（一条 `b .` 无限死循环指令）。一旦你开了某个外设中断却拼错了回调函数/ISR 名字（比如把 `USART1_IRQHandler` 写成了 `UART1_IRQHandler`），芯片就会静音死卡在 `Default_Handler` 里。
- **为什么 C++ 静态对象里不能依赖 FreeRTOS API？** 因为 `__libc_init_array` 执行时 `main()` 还没开始，调度器与外设时钟尚未就绪，在全局构造函数里调用 `vTaskDelay` 或操作未开时钟的串口必然崩溃。

### 第 5 课 `【零基础必修】` STM32 时钟树全解：HSI、HSE、PLL 与总线分频陷阱

如果说电源是 MCU 的血液，那**时钟树（Clock Tree）**就是它的心跳与神经节拍。STM32 之所以不像 8 位单片机那样插上晶振就跑，是因为它内部有几十个低速与高速外设，不同外设对频率、精度和功耗的需求截然不同——把 480 MHz 主频直接灌给一个 100 kHz 的 I2C 不仅浪费功耗，还会超出外设电气上限。

> 🖼️ **配图占位（P-473）**：`assets/illustrations/stm32-hal-rtos-baremetal-course/01-stm32-clock-nvic-dma-bus.webp`（16:9）—— 微控制器时钟树倍频分频、中断控制器与 DMA 双缓冲零 CPU 搬运结构图。

典型 STM32 时钟源有四大家族：
- **HSE（外部高速晶振，4–48 MHz）**：精度高（±10–20 ppm）、温漂极小，是 CAN、USB、高速 UART 与高精度定时器的首选时钟源；
- **HSI（内部高速 RC，8/16 MHz）**：省掉外部晶振成本、起振快（微秒级，适合低功耗快速唤醒），但温漂可达 ±1%–±2%，极端高低温下直接做 115200+ UART 或无校准 USB 存在风险；
- **LSE（外部低速晶振，32.768 kHz）**：专供 RTC 实时时钟和低功耗 LPTIM，因为 `2^15 = 32768`，正好 15 次二分频得到精确的 1 Hz 秒脉冲；
- **LSI（内部低速 RC，~32/40 kHz）**：专供独立看门狗 IWDG，精度差（±5% 以上），绝不能用来做精确日历计时。

HSE 或 HSI 随后进入 **PLL（锁相环）**，经历“预分频 `M` → 倍频 `N` → 主输出分频 `P`”三步得到高速系统时钟 `SYSCLK`：
`f_SYSCLK = (f_in / M) × N / P`。例如 STM32F407 外接 8 MHz 晶振，选 `M = 8`、`N = 336`、`P = 2`，即得到 `(8 / 8) × 336 / 2 = 168 MHz` 主频，同时 `Q = 7` 可精确分出 `336 / 7 = 48 MHz` 供 USB/SDIO/RNG 使用。

时钟树里最常咬人的**三个隐蔽陷阱**：
1. **Flash 等待周期（Wait States / Latency）**：Flash 读取速度远跟不上 168/480 MHz CPU！提频之前必须先调高 `FLASH_ACR.LATENCY`（如 F407 跑 168 MHz@3.3V 必须设 `FLASH_LATENCY_5`），降频之后再调低，顺序反了会立刻读出错误指令导致 HardFault。
2. **APB 定时器倍频规则**：计算 PWM 频率时常忽略的规则：**当 APB1 或 APB2 的预分频系数 ≠ 1 时，挂在该总线上的通用/高级定时器输入时钟会自动 × 2**！以 F407 为例，`HCLK = 168 MHz`，`APB1 = HCLK / 4 = 42 MHz`，但 `TIM2–TIM7` 的实际输入时钟却是 `42 × 2 = 84 MHz`；`APB2 = HCLK / 2 = 84 MHz`，而 `TIM1/TIM8` 实为 `168 MHz`。
3. **调压器电压档位（VOS Scale）**：G4/F4/H7 跑到最高超频档时，必须先将 PWR 内部稳压器切到 Scale 1（或 VOS0 Boost 模式），否则芯片电压不足会在高温或满载时随机翻转出错。

### 第 6 课 `【零基础必修】` 现代工具链实战：CubeMX + CMake + VS Code + OpenOCD

过去学习 STM32 常常被绑在老旧封闭的 IDE 里，代码无法跨平台、难做 Git diff、更接不进 CI 自动化构建。现代一线嵌入式团队的主流工程栈已经全面演进为：**STM32CubeMX（仅用于管脚/时钟初始化与冲突检查） + CMake（跨平台构建描述） + `arm-none-eabi-gcc`（开源编译器） + VS Code / CLion（编辑与 Cortex-Debug 断点调试） + OpenOCD / PyOCD / ST-Link / J-Link**。

这套组合的核心纪律是**“生成代码与业务代码彻底解耦”**：CubeMX 只负责生成 `Core/` 与 `Drivers/` 的硬件初始化骨架，所有业务状态机、协议栈与驱动封装全部放进独立的 `App/`、`Bsp/` 目录，并在 `CMakeLists.txt` 中集中纳管，即便日后重新打开 CubeMX 改引脚，也不怕代码被覆盖丢掉。

```cmake
# 现代 STM32 CMakeLists.txt 关键片段
cmake_minimum_required(VERSION 3.22)
project(stm32_node C ASM)

set(CMAKE_C_STANDARD 11)
add_executable(stm32_node
  App/main_app.c
  Bsp/bsp_uart_dma.c
  Bsp/bsp_i2c_bus.c
)

# 与 CubeMX 生成的 stm32cubemx INTERFACE 目标链接，隔离耦合
target_link_libraries(stm32_node PRIVATE stm32cubemx)
target_compile_options(stm32_node PRIVATE
  -Wall -Wextra -Werror=implicit-function-declaration
  -ffunction-sections -fdata-sections
)
target_link_options(stm32_node PRIVATE
  -Wl,--gc-sections
  -Wl,-Map=build/stm32_node.map,--cref
)
```


上述编译选项里有三把工程利器值得死记：
- `-ffunction-sections -fdata-sections` 配合链接参数 `-Wl,--gc-sections`：把每个函数和全局变量放进独立段，链接时自动剔除所有未被调用的死代码，Flash 体积往往直接瘦身 30%–50%；
- `-Wl,-Map=build/stm32_node.map,--cref`：生成内存分布地图文件，一旦 SRAM 或 Flash 爆了，打开 `.map` 按体积排序一眼就能揪出哪个缓冲或库函数吃掉了空间；
- `-Werror=implicit-function-declaration`：防止漏包含头文件导致函数被隐式当成 `int` 返回，避免 64 位/指针截断灾难。

调试下载阶段，掌握三条最常用终端命令就能脱离图形界面完成自动化烧录与排查：
- **查看体积**：`arm-none-eabi-size build/stm32_node.elf`
- **一键烧录与复位**：`openocd -f interface/stlink.cfg -f target/stm32f4x.cfg -c "program build/stm32_node.elf verify reset exit"`
- **崩溃地址反查源码行**：`arm-none-eabi-addr2line -e build/stm32_node.elf -f -p 0x08004A2C`

## 阶段二：核心外设与零 CPU 搬运——GPIO、HAL/LL、NVIC、DMA 与定时器（第 7–13 课）

### 第 7 课 `【核心必学】` GPIO 硬件电气原理：推挽、开漏、上下拉与压摆率

GPIO 并非理想的数字开关。每个 STM32 IO 引脚内部都由一对互补 MOSFET（P-MOS + N-MOS）、施密特触发器、可选弱上下拉电阻（约 30–50 kΩ）和 ESD 钳位二极管组成。如果不理解这几个元件的电气边界，轻则 I2C/按键不稳定，重则直接烧毁 IO 或让电池休眠电流飙升几十倍。

| GPIO 模式 | 内部开关状态 | 能否主动输出高电平 | 典型应用场景 | 电气与低功耗注意点 |
| :--- | :--- | :--- | :--- | :--- |
| 推挽输出 (PP) | P-MOS 与 N-MOS 交替导通 | 能（强驱动拉高/拉低） | LED、蜂鸣器、SPI（四线高速芯片通信总线）、UART TX、PWM | **严禁两颗芯片推挽输出直接对连**，高低对冲会短路发热 |
| 开漏输出 (OD) | 禁用 P-MOS，仅保留 N-MOS | 不能（高电平呈高阻态） | I2C (SCL/SDA)、单总线、线与中断、电平转换 | **必须外接上拉电阻**（I2C 典型 2.2–4.7 kΩ）；支持“FT”耐 5V 引脚做 3.3V→5V 兼容 |
| 上/下拉输入 (PU/PD) | 接通内部 40 kΩ 弱电阻 | 输入模式 | 机械按键、浮空信号防抖 | 强干扰长线场景不可仅靠内部弱电阻，须外加 4.7–10 kΩ 硬上拉 |
| 浮空输入 (Floating) | 上下全断开，直连施密特触发器 | 输入模式 | 外部已确定有驱动源的信号 | **悬空引脚电压处于半高不定区，MOS 直通漏电可达数百 μA！** |
| 模拟模式 (Analog) | 切断施密特触发器，直连模拟开关 | 关闭数字缓冲 | ADC / DAC、以及**所有未使用的空闲引脚** | 低功耗设计的黄金规则：未用引脚一律设为 Analog 模式以实现零静态漏电 |

除了模式，还有两个经常被忽视的关键参数：
1. **输出压摆率（Speed / Slew Rate）**：`LOW` / `MEDIUM` / `HIGH` / `VERY_HIGH` 并不是指“能输出多快代码”，而是指**上升沿和下降沿的翻转陡峭度**。在驱动长排线 LED 或低速按键指示灯时强开 `VERY_HIGH` 只会激发出强烈的 EMI 电磁辐射与过冲振铃；只有在高频 SPI（20+ MHz）或 FSMC/FMC 总线上才应该拉高速度档。
2. **原子操作寄存器 `BSRR`**：点灯推荐写 `GPIOA->BSRR = GPIO_PIN_5;` 或 `GPIOA->BSRR = (GPIO_PIN_5 << 16);` 而慎用 `GPIOA->ODR |= ...`？因为 `ODR |=` 在 CPU 里是“读 → 改 → 写”三步非原子指令，如果刚读完就被中断打断并改写了同一端口的其他引脚，回到主循环后写回旧值就会把中断的修改悄悄冲掉！而写 `BSRR` 的低 16 位（置 1）或高 16 位（清 0）是**单周期硬件原子操作**，彻底免疫竞态。

### 第 8 课 `【核心必学】` 寄存器、LL 库与 HAL 库三层架构与性能取舍

在 STM32 开发圈里，“该用寄存器、LL 库还是 HAL 库”是万年争论。真正成熟的工程团队从不做非黑即白的站队，而是按**开发效率、可移植性、代码体积与实时性开销**分层混用——这是专业固件工程师和入门玩家的显著分水岭。

| 抽象层级 | 代表调用方式 | 单次翻转/读写耗时（典型值） | 代码可读性与跨系列移植 | 最佳适用边界 |
| :--- | :--- | :--- | :--- | :--- |
| HAL 库 | `HAL_GPIO_TogglePin(...)` | ~25–60 个 CPU 周期（含断言、超时、状态锁） | 极高，CubeMX 原生生成 | 初始化配置、USB/ETH/SDIO 等复杂状态机外设、非热点业务 |
| LL 库 (Low-Layer) | `LL_GPIO_TogglePin(...)` | ~1–4 个 CPU 周期（`static inline` 直接位操作） | 较高，贴近硬件寄存器语义 | **高频中断 ISR、电机 PWM 实时更新、精简 Flash 空间、SPI 逐帧收发** |
| CMSIS 直接寄存器 | `TIM1->CCR1 = duty;` | 1 个 CPU 周期，零函数调用开销 | 中（需熟悉芯片参考手册 RM） | 极高频控制环（FOC > 20 kHz）、原子 `BSRR` 置位、故障寄存器取证 |

来看一段真实的工程对比：在 20 kHz 电机电流环中断里，每 50 μs 必须完成 ADC 读取、Clarke/Park 变换、PID 并更新三相 PWM 占空比。如果用 `HAL_TIM_SET_COMPARE` 或反复进出厚重的 HAL 状态检查包装，不仅白白吃掉数微秒宝贵算力，还可能踩中 HAL 库内部著名的**全局句柄锁（`__HAL_LOCK`）重入陷阱**——当主循环正在调用 `HAL_UART_Transmit` 持有锁时，若中断里也调用了同一串口句柄的 HAL 函数，中断会直接返回 `HAL_BUSY` 导致数据神秘丢失。

推荐的**工业级混合架构原则**：
- **初始化阶段**（只跑一次，不在乎几微秒）：放手用 **HAL + CubeMX** 快速完成时钟、DMA、外设、USB 初始化，确保配置清晰可查；
- **运行态热点路径**（ISR、高频定时器回调、底层总线驱动）：果断切换 **LL 库或直接寄存器操作**，做到短平快、无锁、确定性强；
- **强隔离业务层**：用自己设计的 `bsp_*.h` 接口把 HAL/LL 隔离开，让上层 `App/` 业务完全不 `#include "stm32xxxx_hal.h"`——未来芯片缺货从 ST 切到国产兼容芯片时，只需重写 `Bsp/` 一层即可无痛迁移。

### 第 9 课 `【核心必学】` NVIC 中断控制器：抢占优先级、子优先级与 ISR 军规

Cortex-M 的 **NVIC（嵌套向量中断控制器）**是实时响应的灵魂。STM32 仅使用了优先级字节中的高 4 位（即数值 `0` 到 `15`，**数字越小，逻辑优先级越高**），并通过 `AIRCR.PRIGROUP` 将这 4 位切分为“抢占优先级（Preemption Priority）”和“子优先级（Subpriority）”：

- **抢占优先级高的中断可以打断正在执行的低抢占优先级中断**（发生嵌套）；
- **抢占优先级相同、子优先级不同的两个中断不能互相打断**，但当它们同时挂起等待响应时，子优先级更高的先执行；
- **FreeRTOS 铁律**：一旦工程引入 FreeRTOS，**必须设为 `NVIC_PRIORITYGROUP_4`（4 位全部给抢占优先级，0 位子优先级）**，彻底消灭子优先级带来的调度歧义。

写中断服务程序（ISR）必须恪守以下 **五条关键规则**：

1. **快进快出，绝不在 ISR 中死等或阻塞**：严禁在中断里调用 `HAL_Delay()`、`printf()`（尤其轮询串口）、大循环或浮点长运算。`HAL_Delay()` 的本质是死等全局 `uwTick` 自增，如果当前中断抢占优先级高于或等于 SysTick，系统就会**原地永久死锁**。
2. **明确区分“清标志”与“防重入”**：使用 HAL 回调时注意部分外设（如 EXTI 边沿中断）如果电平毛刺剧烈，建议配合硬件 RC 滤波或短定时器消抖，不要在中断里软件 `while` 延时消抖。
3. **共享变量必加 `volatile`**：凡是在 ISR 中修改、在主循环中读取的全局标志（如 `static volatile uint8_t g_frame_ready = 0;`），若不加 `volatile`，编译器开启 `-O2` 优化后会把该变量永久缓存在 CPU 寄存器里，导致主循环永远跳不出 `while (!g_frame_ready)`。
4. **超过 1 字节的共享结构必须关中断临界区保护**：在 32 位 ARM 上，`uint32_t` 的对齐读写通常是原子的，但 `uint64_t` 或结构体（如 `{sec, ms}` 时间戳）不是！主循环读取时必须用短临界区（保存 `PRIMASK` 后 `__disable_irq()` → 拷贝 → 恢复 `PRIMASK`）防止“读到一半被中断改写”的数据撕裂（Torn Read）。
5. **警惕未处理的异常中断**：如使能了外设错误中断（UART `ERR`、DMA `TE`），必须编写对应清除与恢复逻辑，否则错误标志常驻为 1 会引发“中断风暴”，把 CPU 100% 锁死在不断重进 ISR 的死循环里。

### 第 10 课 `【核心必学】` DMA 直接存储器访问：循环双缓冲与 H7 D-Cache 一致性陷阱

如果让 CPU 亲自用 `for` 循环把串口收到的 10,000 个字节一个个搬进数组，再把 ADC 采到的 50,000 个点搬进内存，这颗上百兆主频的处理器就沦落成了“昂贵的搬砖工”。**DMA（Direct Memory Access）**的使命，就是在硬件总线矩阵上独立架起一条“外设 ↔ 内存”的直通专线，CPU 只需发令“搬多少、放哪里”，搬完发个中断即可，真正做到**零 CPU 搬运**。

三大核心工作模式：
- **Normal（单次模式）**：搬满设定长度后自动停止，适合单次 SPI 刷屏、单帧 UART 发送、Flash 搬运；
- **Circular（循环模式）**：搬到缓冲末尾自动回绕至开头覆盖写入，并可配合**半传输中断（HT）与全传输中断（TC）**形成经典的“乒乓处理”：DMA 写后半区时，CPU 安心处理前半区，彻底告别丢包；
- **Double Buffer（硬件双缓冲，F4/H7 专属）**：维护 `M0AR` 与 `M1AR` 两个独立内存指针，硬件自动在两块地址间切换并触发回调，适合高码率音频 I2S、高速连续 ADC 波形采集。

然而，一旦你的项目升级到带 **D-Cache 的 Cortex-M7（如 STM32H7）**，极易出现 **DMA 与 D-Cache 缓存一致性问题**。原因很简单：CPU 读写数据走 D-Cache（高速缓存），而 DMA 直接绕过 Cache 读写物理 SRAM。结果就是：
- **DMA 发送（TX）**：CPU 刚改完 `tx_buf`，新数据还躺在 D-Cache 的脏行里没刷回 SRAM，DMA 却从 SRAM 里把旧数据发出去了。
- **DMA 接收（RX）**：DMA 已经把最新传感器字节写进了 SRAM，CPU 却从 D-Cache 里读出上一次留下的陈旧数据。

彻底根治 H7 缓存撕裂有两条标准路线：

```c
/* 路线 A：显式 Cache 维护（缓冲地址与长度必须按 32 字节 Cache Line 对齐！） */
__attribute__((aligned(32))) static uint8_t dma_tx_buf[256];
__attribute__((aligned(32))) static uint8_t dma_rx_buf[256];

/* 发送前：Clean（把 Cache 中的脏数据刷回物理 SRAM） */
SCB_CleanDCache_by_Addr((uint32_t *)dma_tx_buf, sizeof(dma_tx_buf));
HAL_UART_Transmit_DMA(&huart1, dma_tx_buf, sizeof(dma_tx_buf));

/* 接收完成回调里、CPU 读取前：Invalidate（作废旧 Cache，迫使重新从 SRAM 加载） */
SCB_InvalidateDCache_by_Addr((uint32_t *)dma_rx_buf, sizeof(dma_rx_buf));
process_frame(dma_rx_buf, sizeof(dma_rx_buf));
```


**路线 B（大型工业项目更推荐）**：在链接脚本中划出一段 32 KB 的 `.dma_nocache` 专用段（位于 AXI SRAM 或 SRAM1/2），并在系统启动时用 **MPU（内存保护单元）**将该区域属性设为 `Non-Cacheable / Shareable`（`TEX=1, C=0, B=0`）。之后放进这个段的所有 DMA 缓冲无需手动刷 Cache，代码更干净、永无漏调隐患。注意：若用路线 A，绝对不要让 DMA 缓冲与普通变量共享同一条 32 字节 Cache Line，否则 `Invalidate` 会顺手把相邻普通变量的修改一起抹掉。

### 第 11 课 `【核心必学】` 定时器全家桶：PSC/ARR/PWM、死区互补与编码器接口

STM32 的定时器（Timer）远不止“做个 1 ms 滴答”那么简单，它是整个芯片中最全能的硬件瑞士军刀：从**基本定时器**（TIM6/TIM7，专做周期中断/DAC 触发），到**通用定时器**（TIM2–TIM5，支持输入捕获、输出比较、PWM、编码器），再到**高级控制定时器**（TIM1/TIM8，带三相六路互补 PWM、硬件死区时间与刹车 Break 保护），外加低功耗领域的 **LPTIM**。

所有定时器最底层的三颗心脏寄存器公式完全统一：
- **更新频率**：`f_upd = f_TIM / ((PSC + 1) × (ARR + 1))`（16 位寄存器范围 `0..65535`，务必注意**加 1**）
- **PWM 占空比**（模式 1 向上计数）：`Duty = CCRx / (ARR + 1)`
- **PWM 等效分辨率**：`Bits = log2(ARR + 1)`

用 `ARPE`（自动重装预装载）和 `OCxPE`（比较值预装载）应开启**影子寄存器（Shadow Register）**：如果不打开预装载，你在 PWM 周期运行到一半时突然把 `ARR` 改小（例如小于当前 `CNT`），计数器会错失匹配事件，一路狂飙溢出到 `65535` 才回绕，造成一次致命的失控尖峰！打开预装载后，新值会稳稳等到下一个更新事件（UEV）再无毛刺生效。

四大高阶硬件绝技（全部由硅片自动完成，几乎零 CPU 干预）：
1. **输入捕获（Input Capture）**：在上升/下降沿自动把 `CNT` 锁存进 `CCRx`，配合**PWM 输入从模式（Slave Reset）**可用两个通道硬件直接测出外部方波的周期与占空比，精度达数十纳秒。
2. **互补 PWM + 硬件死区（Dead-Time）**：驱动半桥/全桥 MOSFET 或逆变器时，上下管绝不允许同时导通（否则电源直通炸管）。TIM1/TIM8 硬件会在 `CHx` 关断和 `CHxN` 开通之间自动插入几十纳秒到几微秒的“全关断死区”，并把过流比较器信号接进 **BKIN 刹车脚**——硬件纳秒级瞬时封锁 PWM，比任何软件保护快一千倍！
3. **正交编码器接口（Encoder Mode TI12）**：把电机 AB 相正交脉冲直接接入 CH1/CH2，定时器硬件自动识别正反转并加减 `CNT` 计数（4 倍频解析），CPU 只需每隔 10 ms 读一次差值就是精准转速，彻底告别 GPIO 外部中断丢脉冲。
4. **中心对齐模式（Center-Aligned）**：三角波上下计数，使三相 PWM 对称居中，大幅降低电机电流谐波啸叫，并正好能在波峰/波谷的开关死区/平稳时段触发 ADC 采样避开 MOSFET 开关噪声。

### 第 12 课 `【核心必学】` ADC 高精度采集：定时器触发、DMA 与校准滤波

拿 STM32 读电位器电压人人都会，但真正想在工业现场稳定测准 mV 级电流采样电阻或 NTC 温度，软件里随手写一句 `HAL_ADC_Start` + `HAL_ADC_PollForConversion` 是远远不够的——软件轮询会导致采样间隔忽长忽短，在 FFT 频谱分析与 PID 控制里直接引入严重相位抖动。

**工业级确定性采样标准管线**：`定时器 TRGO 硬件触发` → `ADC 转换（不靠 CPU）` → `DMA Circular 循环搬运` → `半满/全满回调计算或送入 RTOS 队列`。这样无论主循环多忙、中断怎么嵌套，每一次采样的时间间隔都是由晶振锁死的铁律（例如严格 10.000 kHz）。

```c
/* 1. 上电务必先做硬件自校准（不同系列函数签名略异，以 F1/G4/H7 为例） */
HAL_ADCEx_Calibration_Start(&hadc1, ADC_SINGLE_ENDED);

/* 2. 启动 DMA 循环接收缓冲区（如 256 个 16 位采样点） */
static uint16_t adc_dma_buf[256];
HAL_ADC_Start_DMA(&hadc1, (uint32_t *)adc_dma_buf, 256);

/* 3. 启动触发源定时器（例如 TIM3 配置 Update Event 作为 TRGO 输出） */
HAL_TIM_Base_Start(&htim3);
```


影响 STM32 ADC 真实精度的五个隐藏杀手（12 位标称值往往只有 9–10 位有效位 ENOB）：
1. **源阻抗与采样时间（Sampling Time）不匹配**：ADC 内部有个采样保持电容（通常约 4–8 pF），必须留足充电时间。当外部接 100 kΩ 分压电阻测电池电压时，若采样周期仍沿用默认的 2.5 个 ADC 时钟，读数会严重偏低且受上一个通道残余电荷串扰！遇到高阻源必须把 `SamplingTime` 拉长到 47.5–640.5 周期，并在输入端并联 10–100 nF 储荷电容。
2. **`VREF+` 基准电压漂移**：普通开发板直接把 3.3V LDO 当作 `VDDA/VREF+`，LDO 满载跌压 50 mV 就会导致所有 ADC 读数凭空漂移 1.5%！更稳妥的做法是使用外部基准芯片（如 REF3030），或者**同时采集内部基准通道 `VREFINT`**，利用出厂写入 Flash 的校准值 `VREFINT_CAL` 实时反算真实的 `VDDA`：
   `VDDA_mV = 3300 × VREFINT_CAL / VREFINT_RAW`（F1/F4/G4 标称参考电压多为 3300 mV 或 3000 mV，以对应芯片 Datasheet 为准）。
3. **DMA 多通道扫频与过采样（Oversampling）**：想把 12 位 ADC 软提升到 14 位有效分辨率？若信号满足微小白噪声抖动条件，每升高 `1` 位等效分辨率需过采样 `4` 倍——即连续累加 `16` 次采样再右移 `2` 位，就能白赚 2 位分辨率并顺便滤掉高频干扰（G4/H7 甚至提供硬件自动过采样引擎）。

### 第 13 课 `【核心必学】` 系统防护：IWDG/WWDG 看门狗、BOR 与时钟安全 CSS

工业设备部署在无人值守的机房、农田或汽车里，电磁干扰（ESD、继电器打火、变频器谐波）早晚会让某颗 MCU 跑飞或陷入外部器件死等。固件设计里绝不能假设“我的代码永无 Bug”，必须靠硬件级自救防线兜底。

| 防线机制 | 时钟来源 | 核心工作原理 | 适用场景与局限 |
| :--- | :--- | :--- | :--- |
| IWDG（独立看门狗） | 专用内部 LSI (~32/40 kHz) | 纯硬件递减计数器，减到 0 强制复位芯片；**一旦开启无法用软件关闭** | 防死循环、主时钟崩溃；但低功耗 Stop 睡眠时可能唤醒复位，需在选型前核查 `IWDG_STOP` 冻结选项字节 |
| WWDG（窗口看门狗） | APB1 主时钟 | **不仅不能喂晚，还不能喂早！** 必须在窗口区间 `(0x40..W]` 内喂狗 | 抓出“失控疯跑循环不停喂狗”的软件逻辑异常；主时钟停振时同样失效 |
| BOR / PVD（欠压检测） | 模拟电源域 | 电源跌破设定阈值（如 2.7V）立即拉复位或提前进中断保存关键现场 | 防止电池欠压时 Flash 写入中断损坏数据或 SRAM 随机比特翻转 |
| CSS（时钟安全系统） | 硬件监测 HSE | 若外部晶振虚焊/冻停/受潮停振，硬件自动切回 HSI 并触发 NMI 中断 | 高可靠设备保护：在 `NMI_Handler` 里可降速安全关断电机/继电器并报警 |

**看门狗最致命的工程误区，叫“假喂狗”**：错误做法是在最高优先级定时器中断或独立任务中无条件执行 `HAL_IWDG_Refresh(&hiwdg)`。结果业务主循环和通信任务早就死锁了，喂狗中断却还在勤勤恳恳地每 500 ms 喂一次狗，导致设备彻底“植物人化”永远不重启！

正确的**多任务健康度聚合喂狗模型**是：由专门的监控任务（最低优先级，确保 CPU 没被高优先级任务饿死）维护一个位掩码 `g_alive_mask`。传感任务、控制任务、通信任务各自完成一轮真实业务循环后才置位对应的心跳 bit；只有当所有关键业务 bit 全部齐聚时，监控任务才执行真正的硬件喂狗并清零掩码！

此外，量产系统复位后第一时间应读取 `RCC->CSR`（复位原因寄存器）并立即清除标志（`RMVF`），把“上电复位 / 看门狗复位 / 软件复位 / 欠压复位”记入非易失日志——这样现场设备偶尔重启一次，你一眼就能分辨是用户断电还是固件死机。

## 阶段三：工业总线、外设协议与数字信号处理（第 14–20 课）

### 第 14 课 `【核心必学】` UART 量产级收发：空闲中断 + DMA 循环缓冲 + RingBuffer

新手写串口接收，最爱用 `HAL_UART_Receive_IT(&huart1, &ch, 1)` 每收一个字节就进一次中断。波特率 9600 bps 时每秒 960 次中断勉强凑合；一旦升到 921600 bps（每秒 92,160 次中断）再叠加电机 PWM 或 FreeRTOS 调度，CPU 会被高频中断占满，紧接着 UART 状态寄存器置起 `ORE`（Overrun 溢出错误），整帧数据直接丢失。

量产级 UART 不定长帧接收的黄金架构是三件套：**`IDLE` 空闲线中断 + DMA Circular 循环接收 + 无锁单生产者单消费者 RingBuffer（环形队列）**。原理如下：DMA 硬件默默把收到的每一个字节填进环形大数组，只有当“总线连续空闲 ≥ 1 个字节时间（帧尾到达）”或“DMA 半满/全满”时才触发一次中断，此时计算出新增字节段 `[old_pos, new_pos)` 整块推入软件 RingBuffer，业务层/任务层再从容解析协议头尾和 CRC。

```c
#define RX_DMA_SIZE 256
static uint8_t  rx_dma_buf[RX_DMA_SIZE];
static uint16_t rx_old_pos = 0;

void bsp_uart_rx_start(UART_HandleTypeDef *huart) {
  HAL_UARTEx_ReceiveToIdle_DMA(huart, rx_dma_buf, RX_DMA_SIZE);
}

/* HAL 新版原生回调：IDLE、半满(HT)、全满(TC)都会统一进入这里 */
void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart, uint16_t pos) {
  if (huart->Instance != USART1) return;
  if (pos != rx_old_pos) {
    if (pos > rx_old_pos) {
      ringbuf_push(&g_uart_rb, &rx_dma_buf[rx_old_pos], pos - rx_old_pos);
    } else {
      /* 循环缓冲发生回绕：先拷尾部，再拷头部 */
      ringbuf_push(&g_uart_rb, &rx_dma_buf[rx_old_pos], RX_DMA_SIZE - rx_old_pos);
      if (pos > 0) {
        ringbuf_push(&g_uart_rb, &rx_dma_buf[0], pos);
      }
    }
    rx_old_pos = pos;
  }
}

/* 容易漏掉的保命回调：一旦干扰触发 FE/NE/ORE，HAL 会停掉 DMA，必须重启！ */
void HAL_UART_ErrorCallback(UART_HandleTypeDef *huart) {
  if (huart->Instance == USART1) {
    __HAL_UART_CLEAR_OREFLAG(huart);
    __HAL_UART_CLEAR_FEFLAG(huart);
    rx_old_pos = 0;
    HAL_UARTEx_ReceiveToIdle_DMA(huart, rx_dma_buf, RX_DMA_SIZE);
  }
}
```


此外还有两个常踩的工程暗坑：
1. **发送端 `TX` 同样别用阻塞式 `printf`**：在业务主循环或高频任务里调阻塞 `HAL_UART_Transmit(..., 1000)` 会卡死数十毫秒。量产日志应统一写入 TX RingBuffer，由 DMA 按队列逐段发出。
2. **协议解析绝不要假设“一次 IDLE 一定等于一帧完整报文”**：电磁干扰、对端发送分片或操作系统抖动都可能把一帧劈成两段空闲中断，或把两帧粘在一起！正确做法永远是把字节流先塞进 RingBuffer，再用状态机逐字节识别帧头（如 `0xAA 0x55`）+ 长度 + 载荷 + CRC16 校验。

### 第 15 课 `【核心必学】` I2C 总线常见故障：开漏上拉、NACK 与 9 脉冲死锁恢复

如果把嵌入式最容易“在实验室好好的、装到现场三天挂死一次”的外设评个冠军，**I2C** 绝对稳居榜首。I2C 看似只用 SCL 和 SDA 两根线非常省引脚，但它的开漏线与仲裁机制以及较敏感的从机状态机，隐藏着至少四个经典死穴。

| 典型故障现象 | 物理与协议根因 | 标准硬件/固件解决方案 |
| :--- | :--- | :--- |
| 波形圆弧爬升、400 kHz 通信丢包 | 上拉电阻阻值过大（如误用内部 40 kΩ 弱上拉），遇总线寄生电容导致 RC 上升沿过缓 | 按总线电容与速率外接 **2.2 kΩ–4.7 kΩ** 精密电阻（100 kHz 用 4.7 kΩ，400 kHz 用 2.2 kΩ） |
| 上电/复位后永久返回 `HAL_BUSY` | 主机复位发生在从机正拉低 SDA 输出 `0` 的时刻，从机死等主机时钟，SDA 恒低锁死 | 上电初始化 I2C 前执行 **9-Clock Bus Recovery 恢复序列** |
| 从机偶发不响应（`NACK` / `AF`） | 传感器忙（如 SHT40 正在转换、AT24Cxx 正在内部写周期 5 ms）或 7 位地址忘左移 1 位 | 核对 `addr << 1`（HAL API 要求左移后 8 位地址）；对写周期器件加入重试与退避 |
| 线长超过 30 cm 频繁误码 | I2C 本就是板级短距总线，无差分抗干扰能力，继电器脉冲易耦合进 SDA/SCL | 远离功率走线、降低速率至 100 kHz；跨板/长距通信改用 RS-485、CAN 或 I2C 差分缓冲器 |

**每个 STM32 驱动库都必须内置的 I2C 9 脉冲死锁恢复函数**：原理很简单，既然从机卡在“还有最多 8 个数据位 + 1 个 ACK 位没吐完”的半路，主机只要临时把 SCL/SDA 切回开漏 GPIO，手动在 SCL 上敲出 **9 个时钟脉冲**，从机就一定会吐完残余位并释放 SDA；随后再补发一个标准 `STOP` 条件（SCL 为高时 SDA 从低拉高），即可复位总线状态机。

```c
void bsp_i2c_bus_recover(GPIO_TypeDef *scl_port, uint16_t scl_pin,
                         GPIO_TypeDef *sda_port, uint16_t sda_pin) {
  GPIO_InitTypeDef cfg = {0};
  cfg.Mode  = GPIO_MODE_OUTPUT_OD;
  cfg.Pull  = GPIO_PULLUP;
  cfg.Speed = GPIO_SPEED_FREQ_HIGH;
  cfg.Pin   = scl_pin | sda_pin;
  HAL_GPIO_Init(scl_port, &cfg);

  HAL_GPIO_WritePin(sda_port, sda_pin, GPIO_PIN_SET);
  HAL_GPIO_WritePin(scl_port, scl_pin, GPIO_PIN_SET);
  delay_us(5);

  /* 若 SDA 被从机拉死为低，则敲击最多 9 个 SCL 脉冲迫使其释放 */
  for (int i = 0; i < 9 && HAL_GPIO_ReadPin(sda_port, sda_pin) == GPIO_PIN_RESET; i++) {
    HAL_GPIO_WritePin(scl_port, scl_pin, GPIO_PIN_RESET);
    delay_us(5);
    HAL_GPIO_WritePin(scl_port, scl_pin, GPIO_PIN_SET);
    delay_us(5);
  }

  /* 手动产生 STOP 条件：SCL 高电平期间，SDA 由低跳变到高 */
  HAL_GPIO_WritePin(sda_port, sda_pin, GPIO_PIN_RESET);
  delay_us(5);
  HAL_GPIO_WritePin(scl_port, scl_pin, GPIO_PIN_SET);
  delay_us(5);
  HAL_GPIO_WritePin(sda_port, sda_pin, GPIO_PIN_SET);
  delay_us(5);
}
```


### 第 16 课 `【核心必学】` SPI 高速驱动：CPOL/CPHA、片选时序与 Flash/屏幕 DMA

与 I2C 的“精致脆弱”相反，**SPI（Serial Peripheral Interface）**是推挽全双工的“肌肉型”高速总线，轻松跑在 10–50 MHz（QSPI/OSPI 更可达 100 MHz+），是外部 NOR Flash（W25Qxx）、TFT/OLED 屏、SD 卡、高精度 IMU 和 ADC 的绝对主力。

调通陌生 SPI 器件的第一步，永远是先从 Datasheet 时序图里核对两个位组成的 **4 种时钟模式**：
- **`CPOL`（时钟极性）**：SCK 空闲时是低电平（`0`）还是高电平（`1`）；
- **`CPHA`（时钟相位）**：在 SCK 的第 1 个跳变沿采样数据（`0`），还是第 2 个跳变沿采样数据（`1`）。

| SPI 模式 | CPOL | CPHA | SCK 空闲电平 | 数据采样边沿 | 常见代表器件 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Mode 0 | 0 | 0 | 低电平 | 第 1 沿（上升沿采样，下降沿移出） | W25Q128 Flash、大多数 SD 卡、LoRa SX1278/SX1262 |
| Mode 1 | 0 | 1 | 低电平 | 第 2 沿（下降沿采样） | 部分音频编解码器、ADS12xx 精密 ADC |
| Mode 2 | 1 | 0 | 高电平 | 第 1 沿（下降沿采样） | 少数老式数字电位器与传感芯片 |
| Mode 3 | 1 | 1 | 高电平 | 第 2 沿（上升沿采样，下降沿移出） | 常见 ST7789 彩屏（部分版本）、部分 MEMS 陀螺仪 |

实战中最常踩的**三个 SPI 隐形坑**：
1. **片选 CS 提前拉高截断最后一个字节**：使用 `HAL_SPI_Transmit_DMA` 启动搬运后，错误做法是在下一行立即执行 `CS_HIGH()`；或者在刚进 `TxCpltCallback` 时直接拉高 CS——注意！**DMA 搬完最后一个字节只是代表字节刚塞进 SPI 发送移位寄存器 DR，总线上往往还有 8 个 bit 正在往外吐！** 正确做法是在拉高 CS 前先等待 `BSY`（Busy）标志清零（`while (__HAL_SPI_GET_FLAG(&hspi1, SPI_FLAG_BSY));`）。
2. **软件 NSS 完胜硬件 NSS**：STM32 的硬件 NSS 机制在多从机与连续帧场景下行为复杂（经常自动拉高或触发 Mode Fault `MODF`）。工程上几乎清一色采用 **Software NSS + 普通推挽 GPIO 手动控 CS**，逻辑清晰可控。
3. **TFT 刷屏 DMA 加速技巧**：16 位 RGB565 彩屏刷纯色矩形时，只需在 DMA 配置里关闭内存地址自增（`MemInc = DISABLE`），即可用单个 `uint16_t color` 快速填充整块屏幕；刷图片帧时则利用 `DMA16` 半字搬运 + **双缓冲（行缓冲）**：SPI 正在往屏上推第 `N` 行像素时，CPU 并行渲染第 `N+1` 行，帧率明显提升。

### 第 17 课 `【核心必学】` 工业现场总线 CAN / bxCAN / FDCAN：帧结构、滤波器与离线恢复

一旦设备走出实验台进入工厂车间、储能电池柜或汽车线束，RS-232/I2C/SPI 在电机和变频器的强电磁轰炸下几毫秒就会出错。**CAN（Controller Area Network）**靠一对双绞线差分信号（`CAN_H` − `CAN_L`）、硬件非破坏性逐位仲裁与强制 CRC15 校验，成为工业与车载领域几十年屹立不倒的硬通货。

STM32 中存在两代控制器：**经典 bxCAN**（F1/F4，最高 1 Mbps，单帧 ≤ 8 字节）与 **现代 FDCAN**（G4/H7/U5，支持数据段提速至 5–8 Mbps、单帧最高 **64 字节**）。配置任意 CAN 节点的第一关是**位时间（Bit Timing）与采样点**：
`Baudrate = f_CAN_CLK / (Prescaler × (1 + BS1 + BS2))`
`Sample_Point = (1 + BS1) / (1 + BS1 + BS2)`
行业铁律：仲裁段采样点建议落在 **75%–87.5%** 之间（如 CiA 推荐 500 kbps 以下 87.5%、1 Mbps 75%），同时 `SJW`（再同步跳转宽度）设为 `1–4`，这样即便不同节点晶振略有偏差也能稳定同步。

写量产 CAN 固件必须牢牢把控三个核心点：
1. **硬件滤波器（Filter）一定要配对**：新手最常遇到“示波器明明看到线上有报文，STM32 却死活收不到”，十有八九是忘记调用 `HAL_CAN_ConfigFilter` 启动过滤器（bxCAN 默认所有过滤器关闭，相当于把所有报文全扔掉了）。掌握 Mask 掩码模式（筛选一批 ID）与 List 列表模式（精确放行指定 ID），能把无关总线噪声挡在硅片门外，极大减轻 CPU 负载。
2. **总线必须两头各接 120 Ω 终端电阻**：未接终端电阻时信号在双绞线末端剧烈反射，500 kbps 下直接爆出大量位错误。断电用万用表量 `CAN_H` 与 `CAN_L` 间电阻，健康总线应约为 **60 Ω**（两个 120 Ω 并联）。
3. **错误被动与 Bus-Off 自动恢复**：当节点接线松动、短路或受到强干扰导致发送错误计数器 `TEC > 255` 时，硬件会自动将该节点切入 **Bus-Off（总线关闭）**离线状态以防止拖垮全网。STM32 若开启了 `ABOM`（自动离线管理，bxCAN 设为 `ENABLE`），硬件会在检测到 128 次 11 个连续隐性位后自动重连；在 FDCAN 上则需在状态回调中监测 `PSR.BO` 并执行清 `CCCR.INIT` 的带退避恢复策略。

### 第 18 课 `【进阶精通】` USB CDC/HID 与 RS-485 Modbus RTU 实战要点

工业与桌面调试设备里，**USB**（免外置串口芯片直接变身虚拟串口/键盘鼠标）和 **RS-485 Modbus RTU**（一条双绞线挂 32 台 PLC/电表/变频器，最远 1200 米）是出镜率最高的两种“对外门面接口”。

**USB 设备（CDC 虚拟串口 / HID 自定义报文）落地注意事项**：
- **48 MHz 时钟精度红线**：USB Full-Speed（12 Mbps）要求 `48 MHz` 时钟误差控制在 **±0.25%** 以内！用普通 F1/F4 时必须接外部 HSE 晶振倍频产生；只有自带 **HSI48 + CRS（时钟恢复系统，能借 USB SOF 帧自动锁频）** 的 G4/H7/U5/F0 才能免晶振跑 USB。
- **枚举失败第一查**：电脑弹出“无法识别的 USB 设备”，按顺序查：① D+ 上拉电阻（STM32 内部大多自带，F1 需外接 1.5 kΩ 至 3.3V）；② `PA11/PA12` 走线是否过长且未做 90 Ω 差分阻抗；③ `heap` 是否够大（CubeMX 生成的 USB Device 类库默认调用 `malloc` 分配句柄，堆空间不足会卡死枚举）。
- **CDC 吞吐优化**：不要每个字节调 `CDC_Transmit_FS`，把数据积攒成 64 字节（Full-Speed 单包 MPS）或 512 字节整数批发送，并检查返回值为 `USBD_BUSY` 时排队重试而不是丢弃。

**RS-485 Modbus RTU 工程铁律**：
RS-485 是**半双工差分总线**，同一时刻只能有一个节点拉高 `DE/RE` 方向脚发送，发完必须**立刻切回接收态**！新手最致命的 Bug 是：调用 `HAL_UART_Transmit_DMA` 后不等最后一比特真正离开芯片就拉低 `DE` 引脚，把帧尾的 CRC16 直接截断！正确做法是在 UART **`TC`（Transmission Complete，发送移位完成）中断**里而不是 `TXE` 或 DMA `TC` 里切回接收方向（许多新版 STM32 甚至自带硬件 `RS485 DE` 引脚自动提前/延后控制，强烈推荐优先启用）。

同时牢记 Modbus RTU 的 **3.5 字符帧间静默规则**与 **CRC16（多项式 `0xA001` 反向查表法）**，切勿直接手写低效双层循环算 CRC。

### 第 19 课 `【进阶精通】` 传感器信号滤波与闭环控制：滑动平均、中值、LPF 与 PID

现实世界中的 ADC 读数、陀螺仪角速度和温度值永远伴随白噪声、开关电源尖峰与机械抖动。把原始毛刺直接送给控制环或屏幕显示，轻则数值跳来跳去，重则让电机抖成筛子。固件工程师随身必备四把经典轻量化 DSP 工具：

| 算法 | 数学递推公式（纯文本） | 计算与内存代价 | 核心优势与最佳适用信号 |
| :--- | :--- | :--- | :--- |
| 中值滤波 (Median) | 取窗口 `[N]` 排序后的中间值（常用 N=3/5） | 极小（只需几字节窗口+冒泡/插入） | **专治孤立毛刺/电火花尖峰脉冲**（如超声波测距飞点、按键干扰） |
| 滑动平均 (MA) | `avg = sum / N`（维护循环缓冲与累加和） | O(1) 加减法，N 选 2 的幂用右移 | 平滑随机高斯白噪声，但响应存在 `N/2` 拍群延迟 |
| 一阶低通 (IIR LPF) | `y = y + α × (x - y)`，其中 `α ∈ (0, 1]` | **只需 1 个状态变量！** | 极省 RAM，等效 RC 低通滤波，α 越小越平滑、滞后越大 |
| 位置式/增量式 PID | `u = Kp×e + Ki×Σe + Kd×Δe` | 极小（浮点或 Q15 定点均可） | 温控、电机调速、稳压源、云台姿态闭环控制 |

写**量产级 PID 控制器**绝对不是照抄课本三行公式就完事，必须加上四道防爆“安全带”：

```c
typedef struct {
  float kp, ki, kd;
  float out_min, out_max;
  float integral, int_max;
  float prev_meas; /* 对测量值而非误差微分，防止设定值突变产生“微分冲击”！ */
} pid_t;

float pid_update(pid_t *p, float setpoint, float meas, float dt) {
  float err = setpoint - meas;

  /* 1. 积分限幅（Anti-Windup 抗积分饱和）：防止执行器顶满后积分疯涨 */
  p->integral += err * dt;
  if (p->integral >  p->int_max) p->integral =  p->int_max;
  if (p->integral < -p->int_max) p->integral = -p->int_max;

  /* 2. 微分先行（Derivative on Measurement）：目标值阶跃时不产生恐怖尖峰 */
  float d_term = -(meas - p->prev_meas) / dt;
  p->prev_meas = meas;

  float out = p->kp * err + p->ki * p->integral + p->kd * d_term;

  /* 3. 输出硬限幅保护执行器安全 */
  if (out > p->out_max) out = p->out_max;
  if (out < p->out_min) out = p->out_min;
  return out;
}
```


调参顺序口诀：**“先关 I 和 D，单调 P 到微微振荡再打 6 折；再加 I 消除稳态静差；最后仅在需要抑制超调时小心翼翼加一点 D（并对 D 项串一级低通滤波）”**。如果是定频加热片这种大惯性系统，PI 往往比 PID 更稳；如果用带 FPU 的 F4/G4，可以直接写 `float`，无 FPU 的 F1 则建议缩放为 `int32_t` 定点数（如乘 1000）避免软浮点拖垮周期。

### 第 20 课 `【进阶精通】` 片内 Flash 模拟 EEPROM 与磨损均衡（Wear-Leveling）

为了省掉一颗 0.5 元的外挂 AT24C02，很多项目会直接把设备标定参数、序列号、累计运行里程存进 STM32 **片内 Flash 的末尾扇区**。但 Flash 的物理性格和 EEPROM 截然不同：**它只能从 `1` 改成 `0`，想把 `0` 改回 `1` 必须以整页（Page，如 1–4 KB）或整扇区（Sector，如 F4 上高达 128 KB）为单位擦除；而且擦写寿命通常只有约 10,000 次！**

如果固件每 1 分钟往同一个固定地址“擦整页 → 写新值”，只需 `10000 / 1440 ≈ 6.9 天` 就能把这页 Flash 彻底磨穿报废！解决之道是**双页/多槽追加写 + 磨损均衡（Log-Structured Append & Ping-Pong Compact）**：

1. **划出两个独立扇区（Active 页 + Backup 页）**，链接脚本里显式把 Flash 总长度砍掉这最后两页，严防代码越界踩坏参数区。
2. **每条记录采用固定槽位追加写**：`{ magic(4B), key(2B), len(2B), payload(...), seq(4B), crc32(4B) }`。每次参数更新不擦除旧页，而是往当前 Active 页下一个全 `0xFF` 的空槽追加写入一条新记录。
3. **满页自动搬家与掉电防丢**：只有当 Active 页彻底写满时，才把每个 `key` 的最新有效记录拷贝到已擦除的 Backup 页，最后写入“页头切换标记（COMMIT）”，确认无误后再擦除原 Active 页。哪怕搬家过程中突然拔电源，重新上电后扫描两页的 `seq` 与 `CRC32` 依然能 100% 还原最后一次完整状态。
4. **高频易变数据分层**：像“每 100 ms 更新一次的步数/电量计数”，先攒在 SRAM（或受后备电池供电的 `RTC Backup Registers` 无限次擦写）里，只在定时落盘（如每小时）或检测到 **PVD 掉电预警中断**时才真正刷写一次 Flash。

提醒：STM32 擦写片内 Flash 期间，若代码也在同一 Bank 上取指，CPU 会被总线暂停数毫秒至数百毫秒——**务必注意此时高频电机/通信中断会被挂起**，严重时甚至触发看门狗！如果必须边运行实时任务边擦 Flash，请选择**双 Bank 芯片（如 F429/G4/H7/U5）**把参数放另一块 Bank，或者将关键小中断放入 SRAM 执行（`__RAM_FUNC`）。

## 阶段四：FreeRTOS 实时操作系统内核深度掌控（第 21–26 课）

### 第 21 课 `【核心必学】` 裸机超级循环 vs 协作式调度 vs FreeRTOS：何时不该上 RTOS

面对“新项目要不要上 FreeRTOS”这个问题，初级工程师常走两个极端：要么死守 `while (1) + HAL_Delay` 搞出几千行面条状态机；要么闪个灯读个按键也硬塞进 RTOS，平白无故背上几十 KB Flash、数 KB SRAM 和调试复杂度。

> 🖼️ **配图占位（P-474）**：`assets/illustrations/stm32-hal-rtos-baremetal-course/02-freertos-tasks-queue-priority.webp`（16:9）—— 实时操作系统多任务状态机、消息队列同步与优先级反转继承保护图。

三种架构的理性选型边界：

| 架构形态 | 典型适用项目规模 | 响应实时性 | 内存门槛 | 工程代价与风险 |
| :--- | :--- | :--- | :--- | :--- |
| 裸机超级循环 + 定时器标志 | 单一传感器、简单小家电、小灯控（≤ 5 个独立子逻辑） | 一般（受最长分支拖累） | 极低（2–4 KB SRAM 足够） | 严禁 `HAL_Delay`，须全非阻塞状态机；业务膨胀后极难维护 |
| 协作式时间片调度器（软定时器表） | 中小项目（如 6–10 个低耦合周期任务，无阻塞协议栈） | 中（毫秒级抖动） | 很低（额外 < 512 B SRAM） | 无抢占，零竞态零死锁；但某个任务耗时 50 ms 会阻塞其他所有任务 |
| 抢占式 RTOS（FreeRTOS / ThreadX） | 含 **BLE/Wi-Fi/MQTT/USB/GUI/OTA/多总线** 的并发产品 | 强（微秒级抢占切换） | 建议 SRAM ≥ 32 KB（F103C8 20 KB 很紧） | 需精通临界区、优先级反转、栈溢出与中断安全 API |

**明确“不该上 FreeRTOS”的三种情况**：① 成本极限裁剪的 8 KB SRAM 超小料号（光内核加 4 个任务栈就吃干内存）；② 纯硬实时高频单环路（如 50 kHz FOC 伺服电源，所有核心算力全在单个定时器/ADC 中断里跑，RTOS 反而只添乱）；③ 团队连裸机指针、`volatile`、ISR 临界区都没搞明白，此时强上 RTOS 只会把“看得见的 Bug”升级成“极难复现的并发幽灵”。反过来，只要你的产品同时需要“跑慢速 TLS/MQTT 联网（动辄阻塞数秒）+ 毫秒级电机控制/按键响应 + 异步日志与刷屏”，**FreeRTOS 就是把系统复杂度降维拆解的最佳利器**！

### 第 22 课 `【核心必学】` FreeRTOS 任务、调度器与生死线 configMAX_SYSCALL_INTERRUPT_PRIORITY

在 FreeRTOS 里，每个任务本质上是一个永不返回的 `while (1)` 函数，配合自己独立的 **TCB（任务控制块）**和**私有栈空间（PSP 指向）**。任务在四个经典状态间流转：**Running（运行态，单核同时只有 1 个）**、**Ready（就绪态）**、**Blocked（阻塞态，正在等 `vTaskDelay` 或队列/信号量，此时零占用 CPU）**、**Suspended（挂起态）**。

牢记一个最容易把新手坑哭的单位差异：**`xTaskCreate` 的 `usStackDepth` 参数单位是 `StackType_t`（在 STM32 32 位机上是 Word = 4 字节）！** 传入 `256` 实际分配的是 `256 × 4 = 1024 Bytes`；而如果你用的是 CMSIS-RTOS v2 包装 API（如 `osThreadNew`），`stack_size` 单位又是 **Byte**——写代码前务必看清函数签名。

```c
/* 推荐：用绝对周期 vTaskDelayUntil 实现零漂移定时任务，而非相对延时 vTaskDelay */
void vControlTask(void *arg) {
  TickType_t last_wake = xTaskGetTickCount();
  const TickType_t period = pdMS_TO_TICKS(10); /* 严格 10 ms 周期 (100 Hz) */
  for (;;) {
    vTaskDelayUntil(&last_wake, period);
    sensor_sample_and_pid();
  }
}
```


**全课程最关键的一条 FreeRTOS 生死线**：`configMAX_SYSCALL_INTERRUPT_PRIORITY`（以及 CubeMX 里的数值版 `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`，常设为 `5`）。
FreeRTOS 为了实现关中断临界区，**并不会用 `PRIMASK` 暴力关闭全部中断**，而是利用 Cortex-M 独有的 `BASEPRI` 寄存器**只屏蔽优先级数值 ≥ 5（逻辑更低）的中断**！这带来以下中断优先级分区规则（以 STM32 16 级优先级 `0..15` 为例）：

- **禁区（优先级 `0..4`，逻辑最高）**：永不被 FreeRTOS 临界区屏蔽，抖动几乎为零（适合 20 kHz 电机 FOC 电流环、急停刹车），但**严禁在里面调用任何 `xxxFromISR()` API**！否则当内核正改链表时被你打断，会损坏内核数据结构并导致崩溃。
- **安全区（优先级 `5..15`，逻辑较普通）**：受内核 `BASEPRI` 保护，**允许合法调用 `xQueueSendFromISR`、`vTaskNotifyGiveFromISR` 等后缀带 `FromISR` 的函数**。
- **SysTick 与 PendSV** 必须放在最低优先级（`15`），确保绝不抢占业务中断；**HAL 时基建议切给 TIM6/TIM7** 并设合适优先级，避免 HAL 超时函数和 FreeRTOS SysTick 产生耦合冲突。

### 第 23 课 `【核心必学】` 任务间通信：队列、信号量、事件组与轻量级 Task Notification

在多任务世界里，**绝对不要用裸全局变量满天飞地传复杂数据**（极易竞态撕裂）。FreeRTOS 提供了四种标准化同步通信原语，各自对应鲜明的工程场景：

| 通信机制 | 数据传递方式 | RAM 与性能开销 | 多任务等待 / 广播 | 最佳工程适用场景 |
| :--- | :--- | :--- | :--- | :--- |
| Queue（消息队列） | 值拷贝（FIFO，防栈变量失效） | 中（需预先分配槽位） | 支持多发多收 | **跨任务传递传感器结构体、CAN/UART 报文帧、控制命令** |
| Binary Semaphore | 0/1 令牌（无数据载荷） | 约 80 B 队列结构 | 可被多任务等待 | 老式中断→任务同步（新项目推荐改用 Task Notification） |
| Counting Semaphore | 0..N 计数令牌 | 约 80 B | 支持 | 统计事件积压次数、管理有限硬件资源池（如多路通道） |
| Event Group（事件组） | 24 位独立标志位 bitmask | 极小（仅几字节） | **支持“等待所有 bit 同时满足”或“任意 bit”** | 启动自检汇合（Wi-Fi 就绪 AND 传感就绪 AND Flash 就绪才上线） |
| Task Notification | 直接写入目标 TCB 内置 32 位值 | **零额外 RAM！速度比信号量快约 45%！** | 仅限单接收任务（一对一） | **DMA/UART 中断高频唤醒唯一解析任务、轻量事件标志** |

工程实战强推 **Task Notification（任务通知）** 取代 80% 的二值信号量！比如每次收到 UART 帧或 ADC DMA 半满时，ISR 直接把状态通知给固定处理任务：

```c
/* ISR 内极速唤醒处理任务（必须严格区分 FromISR 版本与上下文切换请求） */
void HAL_ADC_ConvHalfCpltCallback(ADC_HandleTypeDef *hadc) {
  BaseType_t xHigherPriorityTaskWoken = pdFALSE;
  xTaskNotifyFromISR(g_dsp_task_handle, 0x01, eSetBits, &xHigherPriorityTaskWoken);
  /* 关键：若刚唤醒的任务优先级高于当前被打断任务，立刻触发 PendSV 抢占切换！ */
  portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}

/* DSP 任务阻塞等待通知，零 CPU 占用 */
void vDspTask(void *arg) {
  uint32_t notified_val = 0;
  for (;;) {
    xTaskNotifyWait(0, 0xFFFFFFFF, &notified_val, portMAX_DELAY);
    if (notified_val & 0x01) { process_adc_first_half(); }
    if (notified_val & 0x02) { process_adc_second_half(); }
  }
}
```


队列传大结构体（如 1 KB 图像/音频块）时切忌直接“值拷贝 1 KB 进队列”，正确做法是**只往队列里传递静态缓冲池的指针（4 字节）**，消费完毕后再把缓冲指针归还给空闲池（Zero-Copy 零拷贝模式），同时规避高频动态 `malloc`。

### 第 24 课 `【核心必学】` 互斥锁 Mutex、优先级反转与优先级继承实战

假设两个任务都要操作同一条 SPI1 总线（高优先级任务 `H` 要读陀螺仪做姿态解算，低优先级任务 `L` 正在往外部 Flash 写日志），中间还夹着一个不碰 SPI 但经常活跃的中优先级任务 `M`（比如刷 UI）。如果你傻乎乎地用普通**二值信号量**给 SPI 上锁，就会爆发嵌入式教科书里最著名的灾难——**优先级反转（Priority Inversion）**：

1. `L` 先拿到 SPI 锁，刚开始写日志；
2. 此时高优先级 `H` 就绪并抢占 `L`，尝试拿 SPI 锁 → 拿不到，只好被迫阻塞等待 `L` 释放；
3. 就在这时，**中优先级 `M` 就绪了**！因为 `M` 的优先级高于 `L`，`M` 疯狂抢占 `L` 运行几百毫秒，导致 `L` 永远没机会运行去释放锁，间接让全系统优先级最高的 `H` 也被 `M` 饿死卡住（美国火星探路者号当年就在火星上栽在这同一个 Bug 上）。

**解药就是互斥锁（Mutex，`xSemaphoreCreateMutex`）！** Mutex 与二值信号量长得几乎一样，但内置了一个拯救世界的硬件级机制——**优先级继承（Priority Inheritance）**：当高优先级 `H` 因为拿不到锁而等待持有者 `L` 时，内核会自动**临时把 `L` 的优先级抬升到与 `H` 一模一样**！于是中优先级 `M` 再也抢不过 `L`，`L` 火速写完释放锁，随后恢复原优先级，`H` 立刻接管 SPI。

三条铁律记住 Mutex 的正确姿势：
1. **ISR 里严禁使用 Mutex**（中断没有“任务优先级”概念，无法继承且不能阻塞）；
2. **严禁“嵌套交叉拿锁”防死锁**：若任务 A 先拿锁 1 再拿锁 2，而任务 B 先拿锁 2 再拿锁 1，双方将永远互等！所有任务必须遵循**全局统一的加锁顺序**，并在 `xSemaphoreTake` 时始终设置合理的超时时间（尽量少用死等 `portMAX_DELAY`）配合错误日志上报；
3. **同一把锁保护范围越短越好**：只锁“读写 SPI/I2C 硬件那几毫秒”，绝对不要抱着 Mutex 去 `vTaskDelay` 或等网络响应。

### 第 25 课 `【核心必学】` FreeRTOS 内存管理（heap_1..5）与栈溢出精准监控

在没有 MMU 虚拟内存的单片机里，滥用标准库 `malloc/free` 是制造**内存碎片与几天后随机崩机**的头号元凶。FreeRTOS 贴心地提供了 5 种可选内存策略（`heap_1.c` 到 `heap_5.c`），选对策略就能免去一半稳定性焦虑：

| 方案 | 能否 `free` | 碎片合并 | 多块非连续 RAM | 适用场景 |
| :--- | :--- | :--- | :--- | :--- |
| `heap_1` | 否 | — | 否 | 极简高可靠工控/航空（所有任务启动时创建后永不销毁，零碎片最安全） |
| `heap_2` | 是 | **否（易碎片）** | 否 | 历史遗留，基本已被 `heap_4` 淘汰 |
| `heap_3` | 是（包标准 `malloc`） | 取决于 C 库 | 取决于链接脚本 | 几乎不推荐（需依赖线程安全锁与 IDE 堆配置） |
| **`heap_4`** | **是** | **是（自动合并相邻空闲块）** | 否 | **90% 项目的绝对首选！** 兼顾灵活与低碎片 |
| **`heap_5`** | **是** | **是（自动合并）** | **是** | STM32H7 等拥有多段不连续 SRAM 的高端芯片 |

比堆碎片更隐蔽、更致命的是**任务栈溢出（Stack Overflow）**——在某个函数里不小心开了个 `uint8_t tmp[512]` 局部缓冲或深层调用了 `snprintf`，栈指针会越界覆盖相邻任务的 TCB 或全局变量。系统不会立刻报错，而是在几十秒后某个看似毫无关联的地方随机 HardFault。

**上线前必须开启的两道防线**：
1. 在 `FreeRTOSConfig.h` 中打开 **`#define configCHECK_FOR_STACK_OVERFLOW 2`**（方式 2 会在任务创建时把整个栈填满哨兵魔数 `0xA5A5A5A5`，每次切换任务检查栈底 16 字节是否被涂改，比方式 1 严密得多），并实现 `vApplicationStackOverflowHook` 记录肇事任务名 `pcTaskName` 后安全复位。
2. 在开发联调与满载压测期间，周期性打印每个任务的**历史最小剩余栈水位（High Water Mark）**：

```c
UBaseType_t free_words = uxTaskGetStackHighWaterMark(g_net_task_handle);
size_t free_bytes = free_words * sizeof(StackType_t);
/* 经验健康线：满载压测后每个任务至少留出 25%–30% 或 ≥ 256 Bytes 安全余量 */
LOG_I("NetTask stack min free = %u B", (unsigned)free_bytes);
```


顺便记住：调用标准库 `printf` / `snprintf`（尤其带 `%f` 浮点格式化）通常会占用 800–1500 Bytes 栈空间，小栈任务勿随意使用浮点打印。此外，若想实现极致确定性，高安全项目还可使用 `configSUPPORT_STATIC_ALLOCATION = 1` 全静态分配，让链接器在**编译期**就帮你锁死所有 SRAM 用量。

### 第 26 课 `【核心必学】` 软件定时器与中断下半部（Deferred ISR Processing）

当按键按下、CAN 帧到来或外部传感器产生警报引脚 `DRDY` 中断时，往往需要做一系列“比较耗时的事”——比如通过 I2C 读取 14 字节 IMU 原始数据、做四元数解算、顺便写一条 Flash 日志或发 MQTT 报文。这些重活**绝对不能写在 ISR 里**，但你又不想专门为每一种事件都开一个全天候空转的独立任务去浪费栈内存。

FreeRTOS 为此提供了两大优雅工具：
1. **软件定时器（Software Timer，`xTimerCreate`）**：底层其实共享同一个高优先级守护任务 `prvTimerTask`（又叫 Tmr Svc），你只需注册 10 个不同周期的定时器（如按键消抖 20 ms 单次、LED 心跳 500 ms 周期、传感器轮询 1 s 周期），就能节省 9 份任务栈！铁律：**所有软件定时器回调函数都必须短平快、严禁阻塞等待（绝不能在回调里调用 `vTaskDelay` 或非 0 超时的 `xQueueReceive`）**，否则一个卡住会把全部定时器一起拖停。
2. **集中式中断下半部（`xTimerPendFunctionCallFromISR`）**：不想专门建解析任务时，ISR 可以把耗时处理函数指针和参数直接“投递”给 `Tmr Svc` 守护任务去线程态执行——既保持了中断微秒级快进快出，又合法安全地拥有完整 I2C/SPI/日志调用环境。

```c
/* 在线程态安全执行的“下半部”函数：此时允许合法使用 Mutex 与 HAL I2C */
static void imu_deferred_handler(void *param1, uint32_t param2) {
  (void)param1; (void)param2;
  imu_read_i2c_and_fuse();
}

/* 外部中断上半部（EXTI ISR）：微秒级完成投递，绝不阻塞 */
void HAL_GPIO_EXTI_Callback(uint16_t GPIO_Pin) {
  if (GPIO_Pin == IMU_DRDY_Pin) {
    BaseType_t woken = pdFALSE;
    xTimerPendFunctionCallFromISR(imu_deferred_handler, NULL, 0, &woken);
    portYIELD_FROM_ISR(woken);
  }
}
```


## 阶段五：低功耗设计、Bootloader IAP、崩溃取证与量产工程化（第 27–32 课）

### 第 27 课 `【进阶精通】` 低功耗实战：Sleep、Stop、Standby 与微安级漏电排查

电池供电的 STM32 节点（水气表、冷链温湿度标签、门磁、LoRa 传感）往往号称“一颗电池用 5 年”，但如果芯片天天满频 80 MHz 空跑 `while (1)`，一节 2400 mAh 锂亚电池不到 **5 天**就会彻底见底！STM32 硬件提供了三层经典低功耗台阶（U5/L4 还有更细分的 Stop 0/1/2/3 与 Shutdown）：

| 低功耗模式 | 内核与主时钟 | SRAM 与寄存器保留 | 典型静态电流 | 唤醒方式与延迟 | 工程黄金用法 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Sleep（睡眠） | CPU 停，外设全开 | 全部保留 | 数 mA | 任意中断（极快，几 μs） | 极短周期等待 DMA/外设完成 |
| **Stop（停机）** | CPU + PLL + HSI/HSE 全停 | **全部保留！** | **~1–10 μA**（U5/L4） | EXTI、RTC 闹钟、LPTIM、LPUART（几十 μs） | **绝大多数物联网传感器主力模式**，唤醒即继续跑 |
| Standby（待机） | 1.2V 核心域断电 | 仅保留 Backup 域/待机 RAM | **~0.1–2 μA** | WKUP 引脚、RTC、独立看门狗（**等同复位重启**） | 几天才醒一次的超低频节点、长按开机手环 |

**三大让低功耗项目“实验室 5 μA、焊到板子变成 600 μA”的经典漏电元凶**：
1. **未用引脚浮空 & 外设上拉倒灌**：把所有未连接引脚统一配置为 `GPIO_MODE_ANALOG`（关闭施密特触发器！）；如果外部 I2C 传感器断电了但 MCU 引脚还在输出高电平（或保留上拉），电流就会顺着传感器内部 ESD 钳位二极管哗哗倒灌！休眠前必须先把对应总线脚拉低或切高阻。
2. **Stop 唤醒后忘记恢复时钟树**：从 Stop 模式被 RTC 唤醒时，STM32 默认自动切回低速 **HSI/MSI** 运行（PLL 已关），如果醒来直接打印串口或跑高速 SPI，会导致波特率出错。唤醒第一件事必须重新调用 `SystemClock_Config()` 拉起 PLL。
3. **板载调试器 SWD、LDO 静态电流与电源 LED**：排查微安级电流务必拔掉 ST-Link 排针（否则 SWD 倒灌几百 μA）、剪掉电源指示灯、选用超低静态电流 LDO（`Iq ≤ 2 μA`，普通 AMS1117 自己静态就白喝 5 mA）。在 FreeRTOS 下，可开启 **`configUSE_TICKLESS_IDLE = 1`**（Tickless 无滴答空闲），让空闲任务自动算出下一个定时唤醒点、一键钻进 Stop 模式睡大觉。

### 第 28 课 `【进阶精通】` 自定义 Bootloader 与双区可回滚 IAP OTA 升级

量产设备发往全国各地后，靠工程师背着 ST-Link 挨家拆壳烧录是不可能的。**IAP（In-Application Programming，在应用编程）**支持通过串口、CAN、BLE、LoRa 或 4G 远程安全更新固件。设计一套工业级**掉电可回滚**的 Bootloader，核心在于**闪存分区规划 + 双区回滚 + 向量表重定位**。

> 🖼️ **配图占位（P-475）**：`assets/illustrations/stm32-hal-rtos-baremetal-course/03-stm32-dualbank-bootloader-ota.webp`（16:9）—— 闪存引导区与双区应用槽、CRC 校验及掉电安全回滚升级图。

经典 512 KB Flash 分区布局示例：
- `0x0800_0000 – 0x0800_7FFF`（32 KB）：**Bootloader 区**（极简、零业务、出厂后永不擦写，负责校验/搬运/跳转/救援）；
- `0x0800_8000 – 0x0800_BFFF`（16 KB）：**Boot Flag 元数据区**（双槽备份记录当前活跃版本、CRC32、SHA-256 签名、`pending_verify` 待确认标志与连续崩溃计数）；
- `0x0800_C000 – 0x0803_FFFF`（208 KB）：**App Slot A（运行区）**；
- `0x0804_0000 – 0x0807_3FFF`（208 KB）：**App Slot B（下载备份区）**；
- `0x0807_4000 – 0x0807_FFFF`（48 KB）：**配置参数与崩溃日志区**。

**双区原子回滚状态机（Ping-Pong / Rollback）**：新固件绝不能边收边覆盖当前正在跑的 Slot A！必须完整下载进空闲 Slot B → 校验长度 + **CRC32（防传输误码）+ ECDSA/Ed25519 数字签名（防恶意篡改固件）** → 标记状态为 `TEST_BOOT` 后复位 → 新固件启动自检通过（联网心跳正常且跑满 60 秒）后才写入 `CONFIRMED`；万一新固件有致命 Bug 不断死机/看门狗复位达到 3 次，Bootloader 自动判定新版本有毒，**一键无缝回滚回完好无损的旧槽位**。

**Bootloader 跳转至 App 前的 6 步检查清单**（漏一步都会跳转秒崩）：

```c
typedef void (*pFunc)(void);

void boot_jump_to_app(uint32_t app_addr) {
  uint32_t app_msp   = *(__IO uint32_t *)(app_addr);
  uint32_t app_reset = *(__IO uint32_t *)(app_addr + 4U);

  /* 1. 合法性校验：栈顶必须落入 SRAM，Reset 入口 bit0 必须为 1 (Thumb) */
  if ((app_msp & 0x2FFE0000U) != 0x20000000U || (app_reset & 1U) == 0U) {
    return; /* 拒绝跳入空白或损坏区 */
  }

  /* 2. 关闭全局中断与 SysTick，清除所有 NVIC 使能与挂起标志 */
  __disable_irq();
  SysTick->CTRL = 0; SysTick->LOAD = 0; SysTick->VAL = 0;
  for (uint32_t i = 0; i < 8; i++) {
    NVIC->ICER[i] = 0xFFFFFFFFU;
    NVIC->ICPR[i] = 0xFFFFFFFFU;
  }

  /* 3. 反初始化 Bootloader 用过的外设与时钟，避免遗留中断污染 App */
  HAL_RCC_DeInit();
  HAL_DeInit();

  /* 4. 设置主栈顶指针 MSP 与向量表偏移 VTOR，加内存屏障 */
  __set_MSP(app_msp);
  SCB->VTOR = app_addr;
  __DSB();
  __ISB();

  /* 5. 正式跳转至 App Reset_Handler（App 链接脚本起始地址须同步改为 app_addr！） */
  ((pFunc)app_reset)();
}
```


注意：App 工程**必须**同步完成两处修改：① 链接脚本 `FLASH ORIGIN` 改为 `0x0800C000`；② 在 `SystemInit()` 或 `main()` 第一行重设 `SCB->VTOR = 0x0800C000U`（并保持按 512 字节/向量表大小对齐）后再开启中断。

### 第 29 课 `【进阶精通】` HardFault 与量产崩溃取证：CFSR/HFSR/BFAR 与堆栈回溯

产品发到客户现场偶发三天重启一次，没有接 ST-Link 怎么查？**靠硬件留给你的黑匣子遗书——Cortex-M 异常帧与 SCB 故障状态寄存器！** 当芯片触发 HardFault 的那一微秒，硬件会自动把 `R0, R1, R2, R3, R12, LR, PC, xPSR` 这 8 个生死寄存器压入当前使用的栈（MSP 或 PSP，由 `LR` 中 `EXC_RETURN` 的 bit2 决定）。

在 `HardFault_Handler` 里放一段极短的汇编跳板提取栈指针，再把关键现场写入 **`.noinit` 保留 SRAM 段**（软复位不丢失！）或 RTC Backup 寄存器，下次重启立刻就能通过串口/云端吐出完整的“死亡报告”：

```c
__attribute__((section(".noinit"))) static struct {
  uint32_t magic;
  uint32_t pc, lr, cfsr, hfsr, bfar, mmfar;
} g_crash_log;

void hardfault_capture_c(uint32_t *stack) {
  g_crash_log.magic = 0xDEADBEEFU;
  g_crash_log.lr    = stack[5];
  g_crash_log.pc    = stack[6]; /* 崩溃瞬间的精确指令地址！ */
  g_crash_log.cfsr  = SCB->CFSR;
  g_crash_log.hfsr  = SCB->HFSR;
  g_crash_log.mmfar = SCB->MMFAR;
  g_crash_log.bfar  = SCB->BFAR;
  NVIC_SystemReset(); /* 留完遗书安全复位，或等待看门狗 */
}

/* GCC 裸汇编桩：判断 bit2 (EXC_RETURN & 4) 决定提取 MSP 还是 PSP */
__attribute__((naked)) void HardFault_Handler(void) {
  __asm volatile (
    "tst lr, #4                \n"
    "ite eq                    \n"
    "mrseq r0, msp             \n"
    "mrsne r0, psp             \n"
    "b hardfault_capture_c     \n"
  );
}
```


拿到 `pc = 0x08004A2C`、`cfsr = 0x00008200`、`bfar = 0x00000014` 后，三秒破案：
1. 查 CFSR（可直接丢进第 1 课实验室解码）：`0x00008200` = `PRECISERR`（精确数据访问错误）+ `BFARVALID`（BFAR 有效）；
2. 看 `bfar = 0x00000014`：典型得不能再典型的**空指针解引用**（试图访问 `NULL` 结构体里偏移量为 `0x14` 的字段）；
3. 终端跑一句：`arm-none-eabi-addr2line -e build/app.elf -f -p -i 0x08004A2C`，源码文件名、函数名、精确行号当场水落石出！量产发版时务必**按版本号归档每一版 `.elf` 与 `.map` 文件**（不要只留 `.bin`），否则现场吐回来的 PC 地址将永远无法反解。

### 第 30 课 `【进阶精通】` 嵌入式 CI 自动化构建与裸机逻辑离线单测

很多硬件团队还在靠“某位老哥在自己笔记本上点 Keil 编译按钮 → 微信发 hex 文件”交付固件，结果换台电脑编译结果不一样、改个协议解析函数顺手把老功能改崩了也没人发现。

**把纯逻辑算法与硬件驱动解耦，是引入工程化 CI 的第一步**：
- 把 RingBuffer、Modbus CRC16、协议帧解析器、PID 控制器、Flash 磨损均衡状态机、双区 OTA 元数据校验等**纯 C 模块**彻底剥离 HAL 依赖（只 `#include <stdint.h>` 和 `<stddef.h>`）；
- 在 PC 主机端（Linux/Windows GCC）几毫秒就能跑完数百条边界用例（例如：帧头断在半包、CRC 错 1 位、RingBuffer 恰好回绕、PID 积分顶满、Flash 写到第 100 次掉电），完全不用每次接开发板烧录；
- 在 Git CI 流水线（GitHub Actions / GitLab CI）里固定 `arm-none-eabi-gcc` 容器镜像版本，每次 PR 自动完成：**多配置编译零 Warning → `arm-none-eabi-size` 监测 Flash/RAM 体积膨胀告警 → PC 宿主单测验证纯逻辑 → 归档带 Git Commit Hash 的 `.elf` / `.bin` / `.map` 制品**。

记住一条量产纪律：**进入正式发布分支的固件二进制，必须直接从 CI 生成并自动注入语义化版本号（Major.Minor.Patch）与构建时间**，彻底消灭“客户报了一个 Bug，研发却不知道现场板子跑的是哪个礼拜编译的固件”的尴尬。

### 第 31 课 `【核心必学】` 综合实战：工业级低功耗传感节点全栈架构拆解

现在把前 30 课学到的所有积木拼成一座真正能上量产线的工程样板——**基于 STM32U5/F4 + FreeRTOS 的工业级低功耗振动与温湿度监测节点**。它的核心指标：1000 Hz 确定性采样、RS-485 Modbus 上行（兼支持 CAN/无线扩展）、Stop 模式静态电流 ≤ 8 μA、掉电可回滚双区 IAP OTA、HardFault 黑匣子自恢复。

| 任务 / 中断模块 | 执行层级 / 优先级 | 核心职责与通信方式 | 栈空间与内存要点 |
| :--- | :--- | :--- | :--- |
| TIM3 TRGO + ADC1 DMA | 硬件自动 + DMA ISR (prio 6) | 严格 1 kHz 采样三轴振动与电池电压，半满/全满触发 | 双缓冲放非 Cache SRAM，32 B 对齐 |
| `vDspTask` | FreeRTOS Task (prio 4) | 阻塞等 `xTaskNotifyWait`，做去直流/RMS/一阶低通/阈值告警 | 2 KB 栈，零动态分配 |
| `vCommTask` | FreeRTOS Task (prio 3) | 处理 UART IDLE+DMA+RingBuffer 的 Modbus RTU 与 OTA 帧 | 3 KB 栈，TX 走 DMA 异步队列 |
| `vStorageTask` | FreeRTOS Task (prio 2) | 持有 Flash/SPI 唯一 Mutex，负责日志追加写与双槽元数据提交 | 2 KB 栈，按需唤醒落盘 |
| `vSysMonTask` | FreeRTOS Task (prio 1，最低) | 聚合所有任务心跳 bitmask 才喂 IWDG；空闲时协调 Stop 低功耗休眠 | 1 KB 栈，附带栈水位巡检 |
| Bootloader（独立工程） | 32 KB Flash (`0x0800_0000`) | 校验 Slot A/B CRC32 与签名、回滚计数器、干净跳转 App | 无 RTOS、纯裸机精简驱动 |

**项目落地五步闭环验收清单**：
1. 先用逻辑分析仪与示波器锁死物理层：确认 HSE/LSE 频率、I2C 2.2–4.7 kΩ 上拉边沿、RS-485 `DE` 引脚切换无截尾、PWM 频率零误差；
2. 用满载压力连续注入 100 万帧异常/分片 Modbus 报文，验证 `ORE/FE` 自愈、RingBuffer 零溢出且零丢包；
3. 拔插模拟电源掉电：在 Flash 参数搬家与 OTA Slot B 写入中途随机断电 20 次，验证 Bootloader 每次都能无损恢复；
4. 串接高精度电流表实测完整“唤醒 → 采样 → 上报 → 睡回 Stop”波形，复核理论与实测续航曲线；
5. 连续烤机 72 小时后检查各任务 `uxTaskGetStackHighWaterMark` 均留有 ≥ 25% 裕量，且 `g_crash_log` 与异常复位计数为 0。

### 第 32 课 `【求职考证】` STM32 与 FreeRTOS 嵌入式固件工程师面试高频 10 题

下面 10 道题目覆盖了近两年芯片原厂、新能源三电、机器人与工业自动化企业常考真题，建议先独立思考 30 秒再展开参考答案自检。

<details>
<summary>**Q1：为什么不能在中断服务程序（ISR）里调用 `HAL_Delay()` 或带阻塞的 FreeRTOS API？**</summary>

`HAL_Delay()` 依赖全局滴答 `uwTick` 自增，而 `uwTick` 在 SysTick 中断里更新；若当前 ISR 的抢占优先级高于或等于 SysTick，CPU 永远不会切进 SysTick，系统当场永久死锁。同理，ISR 没有独立的任务上下文与 TCB，无法被调度器挂起进入 Blocked 状态，因此在 ISR 中必须只使用不阻塞、后缀带 `FromISR` 的快速 API（并检查 `pxHigherPriorityTaskWoken` 触发 `portYIELD_FROM_ISR`）。
</details>

<details>
<summary>**Q2：STM32 上 `volatile` 关键字到底解决了什么问题？它能不能替代互斥锁或关中断实现原子性？**</summary>

`volatile` 只告诉编译器“该变量的值可能被硬件寄存器或中断意外修改，**禁止将其优化缓存在 CPU 寄存器里，也禁止重排/删除对它的读写**”。它**绝对不能**保证原子性！例如 `g_cnt++` 编译后仍是 `LDR → ADD → STR` 三条指令，即使加了 `volatile`，多线程或主循环+ISR 并发执行依然会产生竞态丢失更新，必须配合原子操作（`LDREX/STREX` / `BSRR`）、关中断临界区或 Mutex。
</details>

<details>
<summary>**Q3：什么是优先级反转？FreeRTOS 的 Mutex 是如何解决的？二值信号量为什么不行？**</summary>

低优先级任务 `L` 持有共享锁时，高优先级任务 `H` 等锁阻塞；此时不相关但优先级居中的任务 `M` 持续抢占 `L`，导致 `L` 无法释放锁、`H` 被间接饿死。FreeRTOS 的 **Mutex 内置优先级继承机制**：当 `H` 等锁时内核临时把 `L` 抬升至 `H` 的优先级，阻断 `M` 的抢占，让 `L` 快速释放锁后恢复原优先级。普通二值信号量没有“持有者归属”概念，也不支持优先级继承，故不能防止反转。
</details>

<details>
<summary>**Q4：解释 `configMAX_SYSCALL_INTERRUPT_PRIORITY` 的含义与违规后果。**</summary>

FreeRTOS 通过写 Cortex-M 的 `BASEPRI` 寄存器实现临界区屏蔽，它只屏蔽逻辑优先级数值 `≥ configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`（如 `5..15`）的中断，保证高优先级实时中断（`0..4`）完全零延迟抖动。若在 `0..4` 的中断里违规调用了 `xxxFromISR()`，内核临界区根本挡不住它打断链表操作，会立刻引发内核就绪链表损坏、随机断言失败或 HardFault。
</details>

<details>
<summary>**Q5：STM32H7 启用 D-Cache 后，DMA 传输为什么经常读到旧数据或发出错数据？如何彻底解决？**</summary>

CPU 访问内存先经 D-Cache，而 DMA 绕过 Cache 直接读写物理 SRAM，造成缓存与内存不一致。两条根治法：① 手动维护（缓冲按 32 字节 Cache Line 对齐且不与普通变量混行）：DMA TX 启动前 `SCB_CleanDCache_by_Addr`，DMA RX 完成后 CPU 读取前 `SCB_InvalidateDCache_by_Addr`；② 用 **MPU** 将专用 DMA 内存段设为 `Non-Cacheable` 属性（推荐）。此外务必避开普通 DMA 无法直达的 DTCM/CCMRAM。
</details>

<details>
<summary>**Q6：如何处理 UART 高速不定长数据接收不丢包？只开 IDLE 中断就够了吗？**</summary>

标准量产方案是 **`IDLE` 空闲线中断 + DMA Circular 循环接收 + 软件 RingBuffer + 帧状态机解析**，并同时处理 DMA 半满/全满事件防止超长帧覆盖，以及在 `HAL_UART_ErrorCallback` 中清除 `ORE/FE` 错误标志并重新拉起 DMA。光靠 IDLE 不够，因为线路毛刺或对端分片可能导致一帧触发两次 IDLE 或两帧粘连，必须由协议状态机 + CRC 做最终帧边界切分。
</details>

<details>
<summary>**Q7：I2C 总线偶尔把 SDA 永久拉低死锁，原因是什么？软件上怎么自动救活？**</summary>

常发生在主机异常复位或断电时，从机恰好正在输出 ACK 或数据位 `0`，导致从机内部状态机死等主机 SCL 脉冲而不释放 SDA。上电初始化 I2C 外设前先读 SDA 电平；若为低，将 SCL/SDA 切为开漏 GPIO，向 SCL 连续发出最多 **9 个时钟脉冲**迫使从机吐完残余位，再补发一个完整的 `STOP` 条件（SCL 高时 SDA 低→高），最后再初始化硬件 I2C。
</details>

<details>
<summary>**Q8：在 32 位 STM32 上，片内 `CCMRAM`（F4）和 `DTCM`（H7）有什么特殊限制？**</summary>

它们紧贴 CPU 内核数据总线，提供零等待超高速读写，最适合放高频控制变量、实时查找表、任务栈或中断向量；但**普通通用 DMA1/DMA2 无法直接通过总线矩阵访问 CCMRAM（F4）或部分 DTCM**，若把 UART/ADC/SPI 的 DMA 缓冲误放进去会导致传输错误（`TE`）或数据全零，必须通过链接脚本确认 DMA 缓冲落在 SRAM1/SRAM2/AXI SRAM 中。
</details>

<details>
<summary>**Q9：设计 Bootloader 跳转到 App 时，最容易漏掉哪几个关键动作？**</summary>

按顺序核查 6 项：① 校验 App 首字 MSP 落入合法 SRAM、次字 `Reset_Handler` 的 bit0 为 `1`（Thumb）；② `__disable_irq()`、停 SysTick、清空所有 `NVIC->ICER`/`ICPR` 使能与挂起位；③ 反初始化 Bootloader 用过的时钟/外设/DMA；④ 调用 `__set_MSP()` 并设置 `SCB->VTOR = APP_ADDR`；⑤ 执行 `__DSB(); __ISB();` 内存屏障后再跳入 `Reset_Handler`；⑥ 确保 App 工程自身的链接脚本起始地址已同步偏移至 `APP_ADDR`。
</details>

<details>
<summary>**Q10：产品现场偶发 HardFault 重启，没有仿真器在线，你如何精准定位到出错的那一行 C 代码？**</summary>

提前在 `HardFault_Handler` 部署汇编桩（判断 `EXC_RETURN` bit2 提取 MSP 或 PSP），将入栈的 `PC/LR` 及 `SCB->CFSR / HFSR / BFAR / MMFAR` 转存进 `.noinit` 不清零 RAM 段（或 RTC Backup 寄存器）。

复位后系统通过串口或云端上报该崩溃快照，再用对应版本的 `.elf` 执行 `arm-none-eabi-addr2line -e app.elf -f -p <PC>` 即可直接还原出源码文件名、函数与精确行号，并结合 CFSR 位判定是空指针、非对齐访问、栈溢出还是除零错误。
</details>

## 附录

### 附录 A STM32 主力系列硬件规格与总线特性速查表

| 系列 | 内核 | 最高主频 | FPU / Cache | 特色外设与内存注意 | 推荐场景 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F103 | Cortex-M3 | 72 MHz | 无 FPU / 无 Cache | 仅 bxCAN、老款 I2C 缺陷多、无硬件 RNG | 存量维护、低成本入门 |
| F407/429 | Cortex-M4F | 168 / 180 MHz | 单精度 FPU / ART | 带 64 KB CCMRAM（DMA 不可达）、双缓冲 DMA | 工业采集、飞控、中小 HMI |
| G431/474 | Cortex-M4F | 170 MHz | 单精度 FPU / CORDIC | HRTIM 184 ps、FDCAN、硬件过采样 ADC | FOC 伺服电机、数字电源 |
| H743/750 | Cortex-M7 | 480 MHz | 双精度 FPU / 16KB I+D | **必配 MPU/D-Cache 一致性**；DTCM 与 AXI SRAM 分离 | 高速频谱、图形界面、边缘 AI |
| U575/585 | Cortex-M33 | 160 MHz | 单精度 FPU / TrustZone | LPBAM 后台自治、nA–μA 极低功耗、安全启动 | 电池终端、穿戴、医疗传感 |
| WB55 / WL55 | M4 + M0+ | 64 / 48 MHz | 单精度 FPU（M4） | 双核无线协处理器（BLE/Thread/LoRa 集成） | 智能家居、低功耗无线节点 |

### 附录 B 常用寄存器、公式与 GCC 工具链速查（纯文本版）

1. **定时器更新频率与 PWM**：
   `f_upd = f_TIM / ((PSC + 1) × (ARR + 1))`；`Duty = CCRx / (ARR + 1)`；`Bits = log2(ARR + 1)`。
   提示：APB 预分频 ≠ 1 时，挂在该总线上的定时器时钟通常自动 × 2。
2. **USART 波特率寄存器与误差**：
   `USARTDIV = f_PCLK / (OVER × Baud)`（OVER 取 16 或 8）；`Error(%) = (Baud_actual - Baud_target) / Baud_target × 100`。要求单端误差 ≤ 0.5%（极端不超过 1.5%）。
3. **CAN / FDCAN 波特率与采样点**：
   `Baud = f_CAN / (Prescaler × (1 + BS1 + BS2))`；`SP = (1 + BS1) / (1 + BS1 + BS2)`（推荐 75%–87.5%）。
4. **ADC 内部基准反算真实供电电压**：
   `VDDA_mV = 3300 × VREFINT_CAL / VREFINT_RAW`（标称校准电压以芯片 Datasheet 为准）。
5. **低功耗平均电流与续航（含 80% 可用折减）**：
   `I_avg = (I_active × T_active + I_sleep × T_sleep) / T_total`；`Life(小时) ≈ (Battery_mAh × 0.80) / I_avg(mA)`；`Life(年) = Life(小时) / 8760`。
6. **核心 SCB 故障寄存器物理地址（跨 Cortex-M 通用）**：
   `SCB->VTOR = 0xE000ED08` | `SCB->AIRCR = 0xE000ED0C` | `SCB->CFSR = 0xE000ED28` | `SCB->HFSR = 0xE000ED2C` | `SCB->MMFAR = 0xE000ED34` | `SCB->BFAR = 0xE000ED38`。
7. **高频 `arm-none-eabi-*` 排障三连**：
   - `arm-none-eabi-size build/app.elf`（查 text/data/bss 体积）
   - `arm-none-eabi-nm --size-sort -r build/app.elf`（抓出最大函数与数组）
   - `arm-none-eabi-addr2line -e build/app.elf -f -p -i 0x0800xxxx`（PC 反查源码行）

### 附录 C 固件量产发版前终检清单（Release Gate）

- [ ] 编译零 Error、关键模块零 Warning（开启 `-Wall -Wextra -Werror=implicit-function-declaration`）。
- [ ] 已归档带语义化版本号的 `.elf`、`.map` 与 `.bin`（确保日后现场 HardFault 可反解行号）。
- [ ] 所有 FreeRTOS 关键任务在满载压测 72 小时后，最小剩余栈水位 ≥ 25%，且无 `MallocFailed` / `StackOverflow`。
- [ ] 核对 `NVIC_PRIORITYGROUP_4` 及所有调用 `FromISR` 的中断优先级 ≥ `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`。
- [ ] IWDG 为多任务心跳聚合喂狗（无假喂狗），已开启 BOR 与 CSS（外接 HSE 时），开机记录并清除 `RCC->CSR`。
- [ ] UART 已覆盖 `ORE/FE` 恢复 callback；I2C 上电包含 9 脉冲恢复；RS-485 方向切换挂在 `TC` 完成事件。
- [ ] 低功耗项目所有未用 GPIO 已设 `Analog` 模拟模式，拔掉调试器实测 Stop 休眠电流达标。
- [ ] 双区 IAP Bootloader 已完成“写一半强行拔电 + 写入损坏 CRC 镜像 + 连续崩 3 次自动回滚”三项破坏性实测。
- [ ] 生产镜像已关闭明文调试密钥打印，按需规划读保护（RDP Level 1，慎用不可逆 Level 2）。

#### R3 定向补强 · stm32-hal-rtos-baremetal-course

##### 反适用边界：什么时候不要用
只有定时采样和串口转发的设备改用主循环加中断即可，不要为了“实时”先上 RTOS；中断服务程序里不能调用 HAL 忙等、打印长日志或等待互斥锁，改用置位与轻量队列，把耗时处理交给主循环/任务。动态分配、浮点格式化与不确定算法也不适合放在高优先级实时路径。HAL 的 `HAL_Delay` 在中断上下文会卡住整个系统；看到示例能跑，不代表中断延迟满足要求。

##### 结构图解：中断到任务的固定责任
```text
┌──────────────────────────┐
│ 采样中断：读寄存器清标志 │
│          │               │
│          ▼               │
│ 小队列：时间戳+原始值    │
│          │               │
│          ▼               │
│ 任务：校验、滤波、控制   │
│          │               │
│          ▼               │
│ 输出与看门狗喂狗证据     │
└──────────────────────────┘
```
记录最长关中断区、ISR 执行时间与队列溢出；控制环截止时间比“平均循环快”更重要。

##### 最小实践闭环：过流保护节点
用限流电源与教学板，ADC 周期采样，比较越限后关闭输出并进入安全态。先在无功率负载下用信号注入模拟越限，确认 ISR 只采和置标志，任务完成滤波、阈值、故障锁存；再在安全范围内真实采样。完成证据包括采样周期抖动、故障信号到输出的时间、队列满策略、软件复位后不自行恢复供电、看门狗复位测试和断电重连。若只能在纯软件仿真完成，应明确未验证电气保护。

## 工程要点与常用工具

### 一、5 条核心工程规则

1. **“能用硬件外设自治解决的，绝不让 CPU 在中断里硬扛”**：定时器触发 ADC、DMA 乒乓搬运、UART IDLE 收帧、编码器硬件 4 倍频、TIM1 硬件死区与刹车——用对硅片本身，一颗 72 MHz 芯片能干出别人 480 MHz 都喘气的活。
2. **“中断越短命，系统越长寿”**：ISR 只做三件事——清标志、拷指针/数据进队列、发通知唤醒线程。所有协议解析、I2C 读写、Flash 擦写、浮点打印一律下放到线程态处理。
3. **“永远不要信任任何未校验的外部数据与内部状态”**：指针判空、数组下标限幅、UART/CAN 报文查 CRC、Bootloader 跳 App 前验 MSP 与 Thumb 位、I2C 操作必带超时与总线自愈。
4. **“先稳住供电、时钟与地线，再怀疑你的 C 代码”**：大量偶发重启、ADC 跳字、CAN 误码和 USB 断连，最后都归结于退耦电容漏焊、晶振负载电容不对、120 Ω 终端电阻缺失或电源纹波飙升。
5. **“没有可追溯日志和版本归档的量产发版，就是在裸奔”**：每一颗发出去的板子都必须带 `.noinit` 崩溃黑匣子、复位原因统计和精确版本号——让设备自己开口告诉你它为什么挂掉。

### 常见故障复盘：8 个典型量产案例

1. **【中断】高优先级中断里写了一句 `HAL_Delay(1)`**：某工控板在外部急停 EXTI 中断里随手加了 1 ms 延时做消抖，由于 EXTI 抢占优先级高于 SysTick，工厂第一次按急停测试整机直接永久僵死，产线紧急召回重刷。
2. **【单位】FreeRTOS 任务栈少乘了 4 倍**：新人从 CMSIS-RTOS 切回原生 `xTaskCreate`，把 `1024` 字节习惯性填进 `256`（实际 1024 B），又给另一个任务按“字节”思维填了 `128`（只有 512 B），结果一调 `snprintf("%f")` 当场踩穿相邻任务 TCB，引发隔天随机死机。
3. **【Cache】STM32H7 音频板声音全是刺耳底噪**：项目从 F407 升级到 H743，代码直接搬运未做任何 Cache 处理，开启 I/D-Cache 后 DMA 双缓冲播放的全是混杂着旧帧的撕裂音频；排查两周后把 DMA 缓冲锁进 MPU Non-Cacheable 段恢复正常。
4. **【低功耗】Stop 模式电流莫名飙到 1.2 mA**：一款农田无线温湿度计硬件测下来 LDO 只要 1.5 μA，但烧上固件就是 1.2 mA。逐引脚排查发现是一颗 SPI Flash 断电前没有拉高 CS 并把 MOSI/SCK 切低，电流顺着外部上拉与芯片 ESD 二极管持续倒灌。
5. **【RS-485】每 100 帧丢最后 2 字节 CRC**：固件在 `HAL_UART_Transmit_DMA` 的完成回调 `TxCpltCallback` 里立刻拉低 `DE` 切回接收态，把还躺在移位寄存器里的最后 1–2 个字节硬生生斩断，导致 PLC 全部拒收；改挂到 UART `TC` 中断后零丢帧。
6. **【Flash】参数区放错位置半夜被程序越界写花**：链接脚本未减去末尾 EEPROM 模拟扇区，几个月后新增了一个功能模块导致 `.text` 长大 4 KB，刚好覆盖到标定参数区；每次 OTA 后产线零点标定全部归零。
7. **【看门狗】定时中断“勤勤恳恳”喂了半年死狗**：业务通信任务因为 I2C 从机死锁永久卡住，但挂在 TIM7 中断里的 `HAL_IWDG_Refresh` 丝毫不受影响持续喂狗，导致无人值守监测站整整失联一个星期直到人工断电重启。
8. **【OTA】Bootloader 忘记清 `NVIC` 与关 SysTick**：升级后新 App 刚开启全局中断立刻跳进 HardFault，排查发现 Bootloader 留下的 SysTick 中断在 App 还没初始化 FreeRTOS `SCB->VTOR` 前就抢先触发，一头扎进了错误的旧向量表地址。

### 三、随身排障工具箱与标准工作流

- **桌面硬件四件套**：带宽 ≥ 100 MHz 双通道示波器（务必配差分探头测强电）、Saleae 兼容逻辑分析仪（用于解码 UART/SPI/I2C/CAN）、DAPLink / ST-Link V3 / J-Link 调试器、带限流显示的程控直流电源 + 高动态电流表（PPK2）。
- **软件常备利器**：STM32CubeMX、VS Code + Cortex-Debug、`arm-none-eabi-gcc` 全套命令行工具、OpenOCD / PyOCD、SEGGER Ozone / SystemView（可视化观察 FreeRTOS 任务抢占时间轴）、本课程内置三标签互动工程实验室。
- **五步黄金排障流**：① 先测供电电压、纹波与复位脚电平（确认硬件活着）；② 复核时钟树、`VTOR`、Flash Wait States 与链接脚本地址边界；③ 用逻辑分析仪抓真实总线波形（别盲猜软件协议）；④ 若崩溃则导出 `PC/LR/CFSR/BFAR` 并用 `addr2line` 直击源码行；⑤ 每次只改一个变量做回归验证，并固化进自动化单测或发布检查清单。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`DMA`** | Direct Memory Access | 直接内存访问：不占 CPU 直接外设↔内存搬数据 |
| **`I2C`** | Inter-Integrated Circuit | 两根线（SDA/SCL）挂多颗传感器的短距总线 |
| **`SPI`** | Serial Peripheral Interface | 比 I2C 更快但多用线的同步总线，屏幕/Flash 常用 |
| **`UART`** | Universal Async. Receiver/Transmitter | 双线串口（TX 发 / RX 收），打日志接模块必用 |
| **`ISR`** | Incremental Static Regeneration | 增量静态再生：静态页按周期后台局部刷新 |
| **`ADC`** | Analog-to-Digital Converter | 模数转换器：把连续电压值转成数字 |
| **`PWM`** | Pulse Width Modulation | 脉宽调制：靠快速开关调灯亮度/电机转速/舵机 |
| **`HAL`** | Hardware Abstraction Layer | 硬件抽象层：屏蔽芯片差异给上层统一接口 |
| **`CAN`** | Controller Area Network | 汽车和工业里抗干扰强、多设备共享的总线 |
| **`RTOS`** | Real-Time Operating System | 实时操作系统，保证关键任务准点响应 |
| **`GPIO`** | General-Purpose Input/Output | 单片机通用引脚，用来读按钮或控灯/继电器 |
| **`RS-485`** | RS-485 | 抗干扰强的工业双绞线差分串口，可拉几百米挂多表 |
| **`RAM`** | Random Access Memory | 运行内存（内存条）：程序干活时的临时桌面，断电数据清空 |
| **`PID`** | Proportional-Integral-Derivative | 自动控制经典算法（仅控制课；OS 课指进程号） |
