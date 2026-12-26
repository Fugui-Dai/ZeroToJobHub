# -*- coding: utf-8 -*-
STAGE = {
    "id": "s6",
    "code": "阶段 6",
    "title": "同时干好几件事——RTOS 实时操作系统",
    "subtitle": "第 54～61 课 · FreeRTOS 核心、同步互斥、死机排查、RT-Thread/lwIP 与简历级项目一",
    "goal": "学完本阶段，你就迈过了初级单片机工程师最重要的一道招聘门槛，能用多任务架构做出像模像样的完整产品。",
    "lessons": [
        {
            "num": 54,
            "title": "为什么单线程不够用了？",
            "tag": "必学主干",
            "minutes": 25,
            "analogy": "裸机 `while(1)` 像只有一个厨师顺序炒菜：炖汤突然要守 5 秒，炒青菜就糊了；**RTOS** 像一位手速逆天的调度管家，毫秒间飞快切换任务，让“刷新屏幕、收网络、扫按键、控电机”仿佛同时在跑！",
            "glossary": [
                ("RTOS", "Real-Time Operating System", "实时操作系统（主流 FreeRTOS / RT-Thread）。核心特点：**确定性实时响应**（急事必须在规定微秒内得到执行！）。"),
                ("并发 vs 并行", "Concurrency vs Parallel", "单核 CPU 在 1ms 内飞快轮流切换多任务叫**并发**（宏观上同时）；多核同时干才叫并行。"),
                ("抢占式调度", "Preemptive Scheduling", "高优先级任务一就绪，立刻一脚踹开正在跑的低优先级任务抢占 CPU！"),
            ],
            "body": r'''### 一、裸机 vs RTOS 怎么选？

| 维度 | 裸机（前后台 + 状态机） | RTOS（如 FreeRTOS） |
| :--- | :--- | :--- |
| RAM/Flash 开销 | 极省（几 KB 都能跑） | 需多留几 KB~十几 KB RAM |
| 适用规模 | 简单家电、小传感器、低成本 8 位机 | 带屏幕 + 联网 + 协议 + 多种并发任务的产品 |
| 响应延迟 | 容易被某个耗时大函数拖慢 | 高优先级任务可立刻抢占，**实时性极稳！** |
| 学习/维护 | 简单逻辑好懂；复杂后变乱麻 | 模块天生解耦成独立任务，多人协作轻松 |

### 二、RTOS 的“硬实时”和 Windows/Linux 有啥不一样？

- **通用 OS（Windows/普通 Linux）**：追求平均吞吐量和公平（偶尔卡 0.1 秒无所谓）。
- **RTOS（FreeRTOS）**：追求**最坏情况也可预测**！工业/刹车/医疗设备必须保证“紧急信号来了，5 微秒内必响应”。''',
            "pitfall": "别迷信“用了 RTOS 就一定高级”！一颗 5 毛钱、2KB RAM 的小芯片做个电子称，老老实实写裸机状态机才是最正确的工程选择。",
            "quiz": {
                "q": "在单核 STM32 上跑 FreeRTOS，创建了 4 个任务，它们是真的在“同一纳秒”同时执行吗？高优先级任务一直不调用延时让出 CPU 会发生什么？",
                "a": "不是同一纳秒，单核靠极快的上下文切换实现“并发”。如果最高优先级任务是个永远不阻塞/不延时的死循环，所有低优先级任务将永远**饿死**得不到一丁点执行机会！"
            },
        },
        {
            "num": 55,
            "title": "请个“小管家”来排班——FreeRTOS 任务管理",
            "tag": "必学主干",
            "minutes": 35,
            "analogy": "每个任务都有自己独立的一张小草稿桌（**任务栈 Stack**）。管家要切换任务时，先飞快把 CPU 寄存器全拍进旧任务的桌子里，再把新任务桌子上保存的状态倒进 CPU 继续跑——这就是**上下文切换**！",
            "glossary": [
                ("任务 4 种状态", "Task States", "**Running**(正在跑)、**Ready**(就绪等排班)、**Blocked**(主动睡 `vTaskDelay` 或等消息)、**Suspended**(被手动挂起)。"),
                ("上下文切换", "Context Switch", "STM32 里靠 **`PendSV` 异常中断**保存和恢复现场寄存器，实现无缝换班。"),
                ("任务优先级", "Priority", "**牢记！FreeRTOS 里数字越大优先级越高！**（跟 NVIC 中断优先级数字越小越高刚好相反，别搞混！）"),
                ("栈水位线", "High Water Mark", "调用 `uxTaskGetStackHighWaterMark()` 查看任务栈最危险时还剩多少空位，防爆栈！"),
            ],
            "body": r'''### 一、创建任务的经典代码模板

```c
void vLedTask(void *arg) {
    for (;;) {                         // 每个任务都是自己的死循环！
        led_toggle();
        vTaskDelay(pdMS_TO_TICKS(500)); // 主动睡 500ms，让出 CPU 给别人干活！
    }
}

int main(void) {
    board_init();
    // 栈大小单位是 "字(Word=4字节)"！256 代表 1024 字节！
    xTaskCreate(vLedTask, "LED", 256, NULL, 2, NULL);
    vTaskStartScheduler();             // 启动管家，正常情况下永不返回！
    while (1);
}
```

### 二、`vTaskDelay` 和 `HAL_Delay` 天差地别！

- `HAL_Delay(500)`：霸占着 CPU 原地傻转 500ms（**废掉 RTOS**！）。
- `vTaskDelay(pdMS_TO_TICKS(500))`：把自己切进 `Blocked` 睡觉态，**把 CPU 慷慨让给其他低优先级任务或进入低功耗！**
- 周期要求极准（不受任务自身耗时漂移影响）时，用 **`vTaskDelayUntil()`**（绝对周期延时）。''',
            "pitfall": "在 STM32 FreeRTOS 里 **`configMAX_SYSCALL_INTERRUPT_PRIORITY`** 是头号隐形杀手：如果某个硬件中断调了 FreeRTOS API，它的 NVIC 优先级数值**不能比这个阈值更小（更紧急）**，否则当场断言卡死！",
            "quiz": {
                "q": "在 FreeRTOS 中，`xTaskCreate(..., 128, ...)` 申请的栈空间在 32 位 STM32 上是多少字节？如果这个任务里调用了 `printf`，常见什么风险？",
                "a": "FreeRTOS 栈单位是 `StackType_t`（32 位芯片上 = **4 字节**），所以 `128 × 4 = 512 字节`！`printf` 非常吃栈（常需 500~1500 字节），512 字节极易**栈溢出**踩坏隔壁任务死机！"
            },
        },
        {
            "num": 56,
            "title": "任务之间传话和配合——队列与信号量",
            "tag": "必学主干",
            "minutes": 30,
            "analogy": "两个任务想传数据，别用裸全局变量乱抢！**队列**像一条安全传送带（你放一个包裹，我拿走一个）；**信号量**像前台的按铃：“饭好啦！”，厨师按一下，服务员立刻醒来端盘子。",
            "glossary": [
                ("队列 (Queue)", "FIFO Message Queue", "任务与任务、中断与任务之间安全传递**固定大小结构体/数据副本**的管道，支持超时等待！"),
                ("二值信号量", "Binary Semaphore", "只有 0 和 1 两种状态，最适合“**中断通知任务干活**”（同步）。"),
                ("计数信号量", "Counting Semaphore", "计数值可 > 1，适合记录“积压了多少个待处理事件”或管理几个共享停车位。"),
            ],
            "body": r'''### 一、用队列优雅解耦“采集任务”和“显示任务”

```c
typedef struct { int16_t temp_x10; uint16_t humi; } EnvMsg;
QueueHandle_t g_env_queue;

// 采集任务（生产者）
void vSensorTask(void *arg) {
    EnvMsg msg;
    for (;;) {
        msg.temp_x10 = read_temp_x10();
        msg.humi     = read_humi();
        xQueueSend(g_env_queue, &msg, 0);        // 拷进队列，不怕局部变量销毁！
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}

// 显示任务（消费者）
void vDisplayTask(void *arg) {
    EnvMsg rx;
    for (;;) {
        if (xQueueReceive(g_env_queue, &rx, portMAX_DELAY) == pdPASS) {
            oled_show_env(rx.temp_x10, rx.humi); // 平时睡着 0% CPU，来包裹秒醒！
        }
    }
}
```
*(传大数据包如 1KB 图片时，别把 1KB 整块塞队列拷贝——**只传指针地址**，并约定好缓冲池归还规则！)*''',
            "pitfall": "在多任务里直接共享一个全局变量 struct（如 `g_sensor.temp` 和 `g_sensor.humi`），很可能 A 任务只改了一半就被切走，B 任务读到“新温度 + 旧湿度”的撕裂脏数据！用队列彻底杜绝！",
            "quiz": {
                "q": "串口收到一帧数据触发中断，你想叫醒一个平时休眠的 `vParseTask` 去慢慢解析协议，用 `xQueueReceive` / 二值信号量同步，还是让任务里写 `while(!flag) vTaskDelay(1)` 好？为什么？",
                "a": "用**信号量/队列（或更快的任务通知）**完胜！它让任务平时彻底阻塞 `0% CPU` 占用，中断一来**微秒级立刻唤醒**；轮询 `vTaskDelay(1)` 既浪费 CPU 又平白增加最多 1ms 延迟！"
            },
        },
        {
            "num": 57,
            "title": "多个人抢同一个东西怎么办——互斥锁与优先级翻转",
            "tag": "必学主干",
            "minutes": 35,
            "analogy": "两个任务同时往同一个串口打日志，结果变成“你一言我一语”乱成 `T=e2m5p`！给串口门上挂一把**互斥锁（钥匙）**，谁拿到锁谁用，用完必须归还！",
            "glossary": [
                ("互斥量 (Mutex)", "Mutual Exclusion", "保护共享资源（如 I2C 总线、UART、Flash）。特性：**谁加锁必须谁解锁**，且自带**优先级继承**！"),
                ("优先级翻转", "Priority Inversion", "经典面试大题！高优先级任务等锁 → 锁被低优先级拿着 → 结果**中优先级任务反而一路抢占**，把高优先级活活卡死！（火星探路者号真为此差点坠毁！）"),
                ("事件标志组", "Event Group", "同时等“Wi-Fi连上 **且** 时间同步好 **且** 传感器就绪”多个条件（用位掩码表示）。"),
                ("任务通知", "Task Notification", "直接发给某个特定任务的超轻量信号/数字，比信号量**快 45% 且省 RAM**！"),
            ],
            "body": r'''### 一、一图秒懂“优先级翻转”与“优先级继承”（面试必答！）

- **发生翻转（用普通二值信号量时）**：
  1. **低任务 L** 拿到锁正在用 I2C；
  2. **高任务 H** 醒来也要 I2C，被迫等 L 放锁；
  3. 此时 **中任务 M**（根本不要锁！）醒来，优先级比 L 高，直接把 L 打断抢走 CPU；
  4. 结果 **H 干瞪眼等 M 跑完 → L 才能放锁 → H 才能跑！**（高任务竟然输给了无关的中任务！）
- **解决（使用 `Mutex` 互斥量）**：
  H 等 L 的锁时，系统临时把 **L 的优先级抬高到和 H 一样**（叫**优先级继承**）！M 插不了队，L 飞快跑完释放锁后变回原优先级，H 立刻接管！

### 二、防死锁铁律

- 如果任务 A 锁了 `Mutex1` 再锁 `Mutex2`，任务 B 却先锁 `Mutex2` 再锁 `Mutex1` → **互相等对方放手，永久死锁！**
- **铁律**：全项目规定**统一的加锁顺序**，并尽量给 `xSemaphoreTake` 设置合理**超时时间**而不是永远瞎等！''',
            "pitfall": "**绝对不要在中断服务函数 ISR 里获取或释放 Mutex！** 因为 Mutex 涉及优先级继承和所有权概念，FreeRTOS 直接禁止它在中断里用！（中断通知请用二值信号量或任务通知。）",
            "quiz": {
                "q": "互斥量（Mutex）和二值信号量（Binary Semaphore）长得都很像“0 和 1”，它们最核心的两个区别是什么？",
                "a": "① **优先级继承**：Mutex 自带优先级继承防止优先级翻转，二值信号量没有；② **所有权**：Mutex 必须由“加锁的同一个任务”解锁（主要用于资源互斥保护），而信号量常由 A 任务/中断 give、B 任务 take（主要用于同步通知）。"
            },
        },
        {
            "num": 58,
            "title": "软件定时器与中断配合规矩",
            "tag": "必学主干",
            "minutes": 25,
            "analogy": "芯片硬件定时器就那么几个不够用？FreeRTOS 用一个后台定时器守护任务帮你虚拟出几十个**软件闹钟**；而中断是“特警”，只能调带 `FromISR` 安全牌照的专用 API！",
            "glossary": [
                ("软件定时器", "Software Timer", "基于 SysTick 实现的轻量定时回调（分单次 One-shot / 周期 Auto-reload），注意回调函数里**绝不许阻塞延时**！"),
                ("`FromISR` 函数", "ISR-Safe API", "FreeRTOS 中断专用版本（如 `xQueueSendFromISR`），绝对不会让自己睡觉等待，还能在退出时请求立即切给刚唤醒的高优先级任务。"),
                ("临界区", "Critical Section", "`taskENTER_CRITICAL()` / `taskEXIT_CRITICAL()`：短暂关掉可屏蔽中断，确保几行读写共享数据不被打断（时间必须极短！）。"),
            ],
            "body": r'''### 一、中断里发队列的标准安全写法

```c
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart) {
    BaseType_t xHigherPrioWoken = pdFALSE;
    // 用带 FromISR 的版本！
    xQueueSendFromISR(g_rx_queue, &g_rx_byte, &xHigherPrioWoken);
    // 如果刚才唤醒了比当前被打断任务更急的任务，立刻申请切换！
    portYIELD_FROM_ISR(xHigherPrioWoken);
}
```

### 二、软件定时器禁忌

所有软件定时器共用一个守护任务（`Tmr Svc`）来跑回调，所以回调函数里：
- **禁止** `vTaskDelay()`、**禁止** `xQueueReceive(..., portMAX_DELAY)`！一旦卡住，全系统所有其他软件定时器全陪葬停摆！''',
            "pitfall": "在中断里不小心调用了普通版 `xQueueSend`（忘了加 `FromISR` 后缀），打开 `configASSERT` 后会直接断言死机，没开则会随机踩烂内核链表！",
            "quiz": {
                "q": "调用 `xQueueSendFromISR` 之后，为什么还要再跟一句 `portYIELD_FROM_ISR(xHigherPrioWoken)`？不写会怎样？",
                "a": "如果入队操作唤醒了一个比当前正在运行的任务更高优先级的任务，这句会立刻触发一次 PendSV 上下文切换，让高优先级任务**马上**执行。不写也能跑，但必须苦等到下一个 SysTick 滴答（最多延迟 1ms），实时性变差！"
            },
        },
        {
            "num": 59,
            "title": "操作系统死机与内存排查",
            "tag": "必学主干",
            "minutes": 35,
            "analogy": "汽车撞车后要看行车记录仪；单片机跳进 `HardFault_Handler` 死机后，我们要翻看**死前最后一瞬间的寄存器快照和栈记录**，精准抓出是哪一行代码捅了篓子！",
            "glossary": [
                ("heap_4 内存管理", "FreeRTOS Heap", "最常用默认分配策略：能把相邻释放的空闲小块**合并成大块**，大大减少内存碎片（比 `heap_1/2` 强得多）。"),
                ("HardFault", "Hard Fault Exception", "ARM 内核级致命异常！常见元凶：空/野指针读写、栈溢出、除零、未对齐访问、外设没开时钟就读写寄存器。"),
                ("CmBacktrace", "Crash Backtrace Lib", "开源神器！死机瞬间自动在串口打印出“导致崩溃的函数调用链地址”！"),
                ("栈溢出钩子", "Stack Overflow Hook", "打开 `configCHECK_FOR_STACK_OVERFLOW = 2`，任务一爆栈立刻停下来告诉你**凶手任务叫啥名字**！"),
            ],
            "body": r'''### 一、排查 `HardFault` 死机的 4 步破案法

1. **打开 IDE 调试停在 `HardFault_Handler` 里**，看 `LR` 寄存器判断刚才使用的是主栈 `MSP` 还是任务栈 `PSP`（`LR & 0x04`）。
2. 在内存窗口打开那个栈地址，顺着硬件自动压栈的 **8 个字**找出来：
   `[R0, R1, R2, R3, R12, LR, PC, xPSR]`
   其中第 7 个字 **`PC` 就是死机那一刻正在执行的代码地址！** 第 6 个字 `LR` 是谁调用的它！
3. 把 `PC` 地址填进反汇编窗口或 `addr2line -e app.elf 0x0800xxxx`，**直接定位到 C 代码具体第几行！**
4. 查看故障状态寄存器 **`CFSR`**（如置位了 `IMPRECISERR` / `PRECISERR` 读 `BFAR` 还能看到它违规捅了哪个非法地址！）。

### 二、防爆栈与防内存泄漏 3 招

- 调试期常开 `configCHECK_FOR_STACK_OVERFLOW = 2` + `vApplicationMallocFailedHook`。
- 在 CLI 里加一条 `tasks` 命令，定期打印每个任务的**剩余最小栈空间（高水位）**——留足至少 **30% 余量**！
- **能静态创建/启动时一次性分配完的对象，绝不在运行时反复 malloc/free！**''',
            "pitfall": "别把 `printf` 或浮点格式化塞在只有 128 字栈的小任务里，一旦偶然走到报错分支打印日志就当场爆栈变“灵异偶发死机”！",
            "quiz": {
                "q": "当 STM32 发生 HardFault 停在死循环中时，CPU 自动压入栈中的哪两个关键寄存器地址能帮你直接找到罪魁祸首代码行？",
                "a": "**`PC`（Program Counter，出事那一刻正在执行的指令地址）** 和 **`LR`（Link Register，返回地址/上一级调用者地址）**。配合 `.elf` 文件使用 `addr2line` 或反汇编窗口即可精准定位到具体 C 行号！"
            },
        },
        {
            "num": 60,
            "title": "RT-Thread 生态与 lwIP 轻量网络栈",
            "tag": "加分选修",
            "minutes": 30,
            "analogy": "学会了 FreeRTOS 就像学会开大众手动挡；**RT-Thread** 是国内超流行的“自带大屏和导航”的国产 SUV，而 **lwIP** 就是让单片机不用 Linux 也能插网线上网的迷你浏览器内核！",
            "glossary": [
                ("RT-Thread", "Domestic RTOS", "国内装机量极高的开源 RTOS！最大特色：**自带 FinSH 命令行、设备驱动框架（类似迷你 Linux）、丰富软件包商店**。"),
                ("lwIP", "Lightweight IP", "专为资源受限单片机设计的极简 **TCP/IP 网络协议栈**，仅需十几~几十 KB RAM 就能跑以太网/Wi-Fi、DHCP、TCP/UDP、HTTP、MQTT！"),
                ("RMII / PHY", "Ethernet Hardware", "单片机插网线一般需外接一颗 PHY 芯片（如 LAN8720）+ 带变压器的 RJ45 网口。"),
            ],
            "body": r'''### 一、FreeRTOS vs RT-Thread 一眼对比

| 对比项 | FreeRTOS | RT-Thread |
| :--- | :--- | :--- |
| 定位 | 极简纯粹的调度内核 | 完整物联网平台（内核 + 设备框架 + 组件 + 包管理） |
| 国内外生态 | 全球霸主，资料海量 | 国内企业/国产芯片招聘高频！ |
| 概念互通度 | 任务 / 队列 / 信号量 / 互斥量 | 线程 / 消息队列 / 信号量 / 互斥量（**90% 互通！**） |

### 二、单片机跑 lwIP 的常见场景

工业网关、充电桩、门禁控制器、智能电表常采用 **`STM32F4/H7 + FreeRTOS + lwIP`**：
- 用 `Socket` 接口写法和后面 Linux 网络编程几乎一模一样！
- 同样要注意给 lwIP 的 `tcpip_thread` 留足栈空间、关照好 **DMA 描述符缓存一致性**（尤其带 Cache 的 H7 芯片！）。''',
            "pitfall": "在招聘里看到“熟悉 FreeRTOS / RT-Thread / uC-OS 之一即可”——**先彻底吃透 FreeRTOS，再花一个周末体验 RT-Thread 的 FinSH 和设备框架**，简历能同时命中两波岗位！",
            "quiz": {
                "q": "某工业控制器需要接网线通过 Modbus-TCP / MQTT 上报数据，但因为成本和实时性要求不想上嵌入式 Linux，通常采用什么经典的软件组合？",
                "a": "**中高端 MCU（如 STM32F407 / GD32F4 / H7）+ RTOS（FreeRTOS 或 RT-Thread）+ lwIP 轻量 TCP/IP 协议栈**！"
            },
        },
        {
            "num": 61,
            "title": "简历级综合项目一：多任务智能环境监测与控制终端",
            "tag": "必学主干",
            "minutes": 50,
            "analogy": "这是你投递“初级单片机工程师”岗位的**一号压轴作品**——麻雀虽小五脏俱全，能把前面 60 课的几乎所有知识点串成一条闪闪发光的珍珠项链！",
            "glossary": [
                ("作品集标准", "Portfolio Bar", "绝不是“我照着 B 站视频复刻了一遍”，而是：有**自己的框架图、自定义协议、异常保护、实测数据和踩坑复盘**！"),
            ],
            "body": r'''### 一、系统架构图（直接放进简历！）

```
  [温湿度 I2C] ──┐                                  ┌──→ [OLED 界面 / 菜单]
  [按键 SW1/2] ──┼──→ FreeRTOS 多任务核心 (STM32) ──┼──→ [PWM 风扇 + 报警蜂鸣]
  [光照/电压ADC]─┘     • Task_Sensor (优先级3)      ├──→ [LittleFS 掉电存阈值/日志]
                       • Task_Ctrl   (优先级4)      └──→ [UART CLI + 自定义协议 / 上位机]
                       • Task_UI     (优先级2)      
                       • Task_Comm   (优先级3)      + 硬件 IWDG 独立看门狗 (多任务签到喂狗)
                       • Task_Watch  (优先级1)
```

### 二、必须亲手实现并能讲透的 6 个亮点

1. **严格分层**：`drivers / bsp / middleware / app` 目录清晰，换传感器不改业务代码。
2. **数据与同步全规范**：用队列传递传感器快照、用 `Mutex` 保护 I2C 总线与日志、用二值信号量配合串口空闲中断 + DMA + 环形缓冲区做到**连续压测 1000 帧 0 丢包**！
3. **带 CRC16 校验的通信协议 + CLI 调试命令**（`stat`、`set_th 32`、`log`）。
4. **掉电记忆与防变砖**：阈值参数存 LittleFS/Flash（断电重启还在），留好简单 Bootloader 分区设计说明。
5. **异常处理**：拔掉温湿度传感器时界面不卡死、显示 `SENSOR_ERR` 并每 2 秒自动重连恢复；I2C 异常触发 9 时钟总线复位！
6. **附带 Python 小上位机（见第 64 课）**：在电脑实时画温度折线图并导出 CSV！

### 三、面试怎么开口讲（30 秒电梯演讲模板）

> “我独立设计并实现了一套基于 STM32 + FreeRTOS 的环境监测与控制终端，拆分为传感器、控制、UI、通信、监控 5 个任务，通过队列和互斥量解耦；串口采用 DMA + 空闲中断 + 环形缓冲 + CRC16 解决不定长粘包丢包；并做了看门狗多任务签到保活、I2C 死锁 9 时钟恢复和 LittleFS 掉电保存。过程中我解决了 XXX 偶发死机和 XXX 丢包问题……”''',
            "pitfall": "千万别只顾着堆传感器数量（接 10 个传感器每个就调一次 Demo 函数没任何含金量！）。**把 2~3 个外设做深、做稳、做好异常恢复和压测，面试官眼里你就是准工程师！**",
            "quiz": {
                "q": "面试官追问你的项目：“如果温湿度传感器在运行中突然被客户震松掉线了，你的系统会卡死在 I2C 等待里吗？你怎么处理的？”你该怎么答？",
                "a": "① 所有 I2C 读写都带超时参数（绝不无限等）+ Mutex 超时保护；② 连续 N 次失败后执行 I2C 总线 9 时钟复位恢复；③ 仍失败则上报错误状态到 UI 和日志，控制风扇切到安全默认转速，并在后台定时重试探测直到传感器重新插回自动恢复！"
            },
        },
    ],
}
