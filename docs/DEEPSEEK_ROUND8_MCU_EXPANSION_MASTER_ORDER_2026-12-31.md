# DeepSeek 第八轮主控总任务单：MCU 体系 8 大实战补强 + 全生态「已替代/已淘汰」标注（R8-T1 ~ R8-T8）

> **状态**：`READY_FOR_DEEPSEEK`（**`R8-T1 ~ R8-T8` 全部完成并过三次独立自检前，禁止中途停下找用户或 PM 确认**）  
> **执行窗口**：独立自治轮询 **1–2 小时**（联网核实官方文档、编写准确可编译代码与迁移对比、强制自检 ≥3 次、自动修复）。  
> **并发警示**：禁止与 Round 6 / Round 7 多个 DeepSeek 窗口同时写入 `data/courses.manifest.json`（按轮次串行执行）。  
> **核心规范**：`E:\ZeroToJobHub\docs\COURSE_AUTHORING_STANDARD.md`（零口水话、大白话先导、最小代码、错 vs 对踩坑表、安全红线、自查验收）。

---

## 0. 目标课程与绝对红线（Gate 0）

- **唯一主修改课程**：`stm32-hal-rtos-baremetal-course`（从 **`32 课 + 3 附录`** 扩充为 **`40 课 + 4 附录`**，共 `44` 个 `<article>`）
- **白名单文件**：
  - `E:\ZeroToJobHub\courses\stm32-hal-rtos-baremetal-course\chapters\book.md`
  - `E:\ZeroToJobHub\courses\stm32-hal-rtos-baremetal-course\course.json`
  - `E:\ZeroToJobHub\courses\stm32-hal-rtos-baremetal-course\STM32裸机_HAL_LL与FreeRTOS固件开发精通教程.html`（经 `hobby_book_builder.py` 重建）
  - `E:\ZeroToJobHub\data\courses.manifest.json`（仅更新 `stm32-hal-rtos-baremetal-course` 的 `title`/`short_title`/`lesson_count` 等元数据；严禁改动 `tracks`/`order`/`roadmaps`/`prereq_level`）
  - `E:\ZeroToJobHub\docs\deepseek_round8_state.json`
  - `E:\ZeroToJobHub\docs\DEEPSEEK_ROUND8_FINAL_REPORT_2026-12-31.md`
- **绝对禁止修改**：
  - `courses/embedded-course`（100 课镜像课）及全部 18 门镜像/数据驱动课
  - `C:\Users\11154\.gemini\antigravity\scratch`
  - 既有 `stm32_rtos_lab.html` 挂件与 `.prereq-card`（重建后必须 100% 保留）
- **资产与风格红线**：
  1. **零口水话**：禁写“欢迎来到本节”“众所周知”等填充句；每节固定结构：**目的 → 核心原理/选型表 → 最小可运行代码/命令 → 错/对踩坑表 → 已替代/已淘汰提示（如适用）→ 自查验收**。
  2. **保活红线**：保留 `.prereq-card`、`unified-theme.css?v=20`、`reader-chrome.js?v=13`、`course.css?v=11`、`course.js?v=10`、`origin_cards=353/353`、`inline_illus=329`、`ztjh-deepdive open=72`；`0 &lt;!--` 泄漏；总仓体积增量 **≤ `0.8 MB`**。
  3. **已替代/淘汰标注硬要求（必须覆盖！）**：以下历史技术必须在正文与 **`附录 D`** 中**统一用红色/警示语义明确标注状态（`已停更` / `已替代` / `新项目不推荐` / `仅遗留维护`）+ 现代替代方案 + 适用边界**，严禁把它们写成现代默认推荐：
     - `STM32 SPL（标准外设库）` → **已停更/已替代** → `HAL / LL` + `STM32CubeMX`
     - `ARM Compiler 5（Keil AC5 / armcc）` → **已停更/已替代** → `ARM Compiler 6（AC6 / armclang）` 或 `arm-none-eabi-gcc + CMake`
     - `STM32F103` 新项目老方案 → **成熟但较老（易涨价/外设旧）** → ST 新线优先 `STM32G0 / G4 / U5 / H5`，国产平替 `GD32 / AT32 / APM32 / CH32`
     - `51 单片机（STC89/AT89）` & `AVR（ATmega328P 老版 Uno）` → **教学/遗留用途，求职与新联网项目不推荐** → `ESP32 / STM32 / CH32 / RP2040·RP2350`
     - `nRF5 SDK（Legacy）` → **已进入维护/已替代** → `nRF Connect SDK（基于 Zephyr）`
     - `EasyFlash` → **维护重点已迁移/已替代** → `FlashDB`
     - `ST-LINK V2` 克隆版 → **调试速率与新芯片支持受限** → `ST-LINK V3` / `J-Link` / `DAPLink`
     - `SWD 无读保护明文出厂` → **高风险已废弃做法** → `RDP Level 1/2` + `PCROP/安全启动/固件签名`
     - `裸机中断/实时路径阻塞 printf` → **反模式** → `SEGGER RTT` 或 `DMA + RingBuffer`
     - `Legacy FatFS 裸写 SPI Flash 无掉电保护`（存参数/高频日志） → **不适合配置/高频写** → `LittleFS`（掉电安全文件）+ `FlashDB`（KV/TSDB）
     - `C 隐式旧标准（C89）` / `魔法数寄存器操作` → **不推荐** → `C11` + `CMSIS` 位定义 + `MISRA-C` 高频红线
  4. **禁令**：严禁 `git add`/`commit`/`push`/`reset --hard`、禁止打开浏览器、禁止保留测试文件、禁止编造未核实的芯片型号/寄存器名/死链 URL。

---

## 1. 8 大具名任务清单（对应 `docs/deepseek_round8_state.json`）

### 【R8-T1｜前期课程旧技术「已替代」警示补标（L2/L6/L8）+ 新增第 33 课国产替代迁移】
- **修改既有课（仅精确加警示框，不重写整课）**：
  - `lesson-2`：补充 `STM32F103` 老设计提示（标注新项目优先 `G0/G4/U5/H5` 或国产平替）及 `51/AVR` 教学遗留定位。
  - `lesson-6`：标注 `Keil AC5 (armcc)` 已停更 → `AC6 / GCC`；`ST-LINK V2` 克隆局限 → `ST-LINK V3 / J-Link / DAPLink`。
  - `lesson-8`：标注 `SPL 标准外设库` 已停更 → `HAL / LL`。
- **新增 `lesson-33`：`【进阶精通】 国产替代迁移避坑：GD32 / AT32 / APM32 / CH32 (RISC-V) 与 STM32 差异对照`**
  - 必含：① 4 大国产主力速查表（内核、工具链、兼容度、典型场景、成本带）；② **8 大真实迁移坑点**（HSE 起振超时、Flash 等待周期与擦写速度、ADC 采样周期、I2C/SPI 细节差异、启动文件与头文件名、主频超频热耗、封装/供电引脚差异、`CH32` 沁恒 RISC-V 的 `WCH-LinkE` 与 `MounRiver Studio / GCC` 差异）；③ 迁移检查清单（10 项打勾）；④ 附 `RP2040 / RP2350`（双核 + PIO）补充定位表（注明何时选它而不是 STM32）。

### 【R8-T2｜新增第 34 课：调试与工具链进阶（SEGGER RTT + CmBacktrace + 逻辑分析仪 + Keil AC6）】
- **新增 `lesson-34`**：
  - 必含：① **调试输出对比表**（阻塞 `printf` [标反模式] vs `UART DMA` vs `SWO/ITM` vs **`SEGGER RTT`**）；② `SEGGER RTT` 最小接入代码与 `J-Link RTT Viewer` 实时日志实操步骤；③ `CmBacktrace` 开源崩溃回溯接入与定位代码行命令（`addr2line`）；④ 廉价 24MHz 逻辑分析仪 + `PulseView` 抓 **I2C NACK / SPI 模式错位 / UART 波特率漂移** 实战步骤；⑤ **`Keil MDK`（明确 AC5 已停更 → 必选 AC6）** 与 `VS Code + CMake + GCC` 工程互转速查表。

### 【R8-T3｜新增第 35 课：外置存储与掉电安全（W25Qxx + LittleFS + FatFS + FlashDB）】
- **新增 `lesson-35`**：
  - 必含：① 选型表（片内 Flash 模拟 EEPROM vs `W25Qxx` 外置 NOR Flash vs SD 卡 + `FatFS` vs **`LittleFS`** vs **`FlashDB`**；明确标注 **`EasyFlash` 维护重点已迁 `FlashDB`**）；② `W25Q64` SPI 接线与 4KB 扇区擦除 / 256B 页编程铁律；③ `LittleFS` 挂载/读写/掉电恢复最小接口（`read/prog/erase/sync` 4 回调骨架）；④ `FlashDB` KVDB（参数掉电不丢）与 TSDB（轻量日志环形覆盖）典型用法；⑤ 掉电损坏与写放大 5 大坑点表。

### 【R8-T4｜新增第 36 课：RTOS 横向选型（FreeRTOS vs RT-Thread vs Zephyr）】
- **新增 `lesson-36`**：
  - 必含：① 三大 RTOS 全维对照表（内核体量、生态/国内岗位、设备驱动框架、组件/网络栈、认证、学习曲线、何时别用）；② **`RT-Thread` 核心概念映射**（与 `FreeRTOS` 一一对应：任务→线程、`vTaskDelay`→`rt_thread_mdelay`、队列→`rt_mq`、外设框架 `PIN/UART/I2C`、`FinSH/MSH` 交互命令行、`Env/menuconfig`）；③ **`Zephyr` 核心特征**（Devicetree 设备树 + Kconfig + `west` 构建，解释为何成为北欧/大厂跨芯片主力）。

### 【R8-T5｜新增第 37 课：超低功耗蓝牙 MCU 专精（nRF52 / nRF53 / nRF54 与 ESP32 对比）】
- **新增 `lesson-37`**：
  - 必含：① `nRF52840 / nRF5340 / nRF54L` 与 `ESP32-C3 / C6 / S3` 功耗与场景选型表（睡眠电流、RX/TX 峰值、射频协议、成本）；② **显式淘汰标注：`nRF5 SDK（Legacy）` 已替代 → 新项目必用 `nRF Connect SDK（NCS / Zephyr）`**；③ 纽扣电池 `CR2032` 续航粗算公式与实测工具（`PPK2` 功率分析仪思路）；④ 何时用 nRF、何时用 ESP32 的决策树（3 行明确判断）。

### 【R8-T6｜新增第 38 课：电机控制进阶（FOC 磁场定向控制、SVPWM 与栅极驱动安全）】
- **新增 `lesson-38`**：
  - 必含：① 方波（BLDC 六步换相）vs 正弦波 vs **FOC** 对比表（噪声、转矩脉动、效率、算力要求）；② FOC 信号流竖向框图（宽度 `≤72` 字符！：`三相电流采样 → Clarke → Park → d/q 轴 PI → 反 Park → SVPWM → 互补 PWM + 死区 → 逆变桥`）；③ 电流采样时机（PWM 中点触发 ADC 注入组）、编码器/霍尔/无感观测器对比；④ **硬件防炸管安全红线**（死区时间、母线过压泄放、硬件过流保护刹车 `TIMx_BKIN`、低压 `12-24V` 限流电源先调试）。

### 【R8-T7｜新增第 39 课：产测、批量烧录与防抄板（RDP + 批烧 CLI + UID 授权）】
- **新增 `lesson-39`**：
  - 必含：① 产测夹具（顶针测试点 `SWD/UART/供电/GND`）与自检命令规范（输出 JSON PASS/FAIL）；② 量产烧录工具对比（**`STM32CubeProgrammer CLI`** / `J-Flash` / 脱机烧录器，附 1 条示例批烧命令）；③ **防抄板与读保护**：显式标注 **`SWD 无保护明文出厂` 为高风险废弃做法**；对比 `RDP Level 0 / 1 / 2`（**重申 Level 2 不可逆锁死 SWD，调试版严禁开！**）；④ 基于 96-bit `UID` + 密钥 HMAC 的基础防复制授权思路与边界说明（不夸大物理绝对安全）。

### 【R8-T8｜新增第 40 课（MISRA-C 安全红线）+ 新增附录 D（已替代/已淘汰速查表）+ 全站重建与终审】
- **新增 `lesson-40`：`【进阶精通】 固件安全编码与 MISRA-C 10 条必背红线`**
  - 必含：10 条高频真实红线（无符号/有符号混算溢出、未初始化局部变量、`volatile` 与中断/DMA 共享、数组越界与禁用危险函数 `strcpy/sprintf`、禁止隐式指针强转/对齐问题、动态内存 `malloc/free` 碎片禁令、浮点等值比较、开关分支缺少 `default`、位域跨编译器不可移植、函数返回值未检查），每条配 **错 vs 对最小 C 代码**。
- **顺延原 `附录 A/B/C` → `lesson-41 / 42 / 43`，并新增 `lesson-44`：`附录 D：MCU 与嵌入式生态「已替代 / 已淘汰」速查总表`**
  - 集中汇总上述全部 **11+ 条已停更/已替代/不推荐技术**（状态标签、原因、现代替代方案、旧项目兼容建议、核验日期 `2026-12`）。
- **同步元数据与全站重建**：
  1. 更新 `course.json` 与 `data/courses.manifest.json` 中 `stm32-hal-rtos-baremetal-course` 标题：`（32 课 + 3 附录）` → `（40 课 + 4 附录）`（短标题同步 `40 课`）。
  2. 重建 `stm32-hal-rtos-baremetal-course` HTML（必保留 `.prereq-card`、`stm32_rtos_lab.html`、`unified-theme.css?v=20`、`reader-chrome.js?v=13`）。
  3. 执行：`inject_origins.py` → `build_catalog.py` → `release_check.py --check-only` → `verify_hub.py`（全部 `PASS`）。
  4. 写入 `E:\ZeroToJobHub\docs\DEEPSEEK_ROUND8_FINAL_REPORT_2026-12-31.md`（附 8 项新增对照表、已替代/淘汰项清单、镜像零改动确认、体积变化与 `verify_hub.py` 原样输出）。

---

## 2. 强制「三次独立自检（Triple-Pass）」执行回路

```text
FOR task_id IN [R8-T1 .. R8-T8]:
  Pass 1（施工与核验）:
    - 备份 .prereq-card 与原有挂件引用
    - 联网核实官方现状（GD32/AT32/CH32 工具链、nRF Connect SDK、FlashDB、AC6、MISRA-C:2023/2025 以官网为准）
    - 精准写入 book.md（零口水话，ASCII 框图单行 ≤ 72 字符）
  Pass 2（技术准确性与淘汰标注复查）:
    - 核对 11+ 条「已替代/已淘汰」技术无遗漏、均明确标注状态 + 现代替代方案
    - 核对无旧技术误写成现代默认（禁推荐 SPL / AC5 / nRF5 SDK / EasyFlash / 明文 SWD 出厂）
    - 核对所有 C 代码无明显语法错、无 strcpy/sprintf 反例被当正例、无 RDP Level 2 误导
  Pass 3（结构与资产保活复查）:
    - 重建 HTML -> 校验 articles=44（40 课 + 4 附录）、cards==toc==total、prereq-card=1
    - 校验 v20/v13 未降级、0 &lt;!-- 泄漏、inline_illus=329、origin_cards=353、ztjh-deepdive open=72
    - 校验 embedded-course 等 18 门镜像课零改动、总仓增量 ≤ 0.8 MB
    - 更新 docs/deepseek_round8_state.json -> 立即下一任务，严禁中途停下问用户！

FINALIZE:
  输出 docs/DEEPSEEK_ROUND8_FINAL_REPORT_2026-12-31.md
  至此一次性通知用户：「R8-T1 ~ R8-T8 全部完成并完成三次自检，请 PM 终审」。
```
