# -*- coding: utf-8 -*-
STAGE = {
    "id": "s5",
    "code": "阶段 5",
    "title": "写出像老手一样的稳健代码——进阶与架构",
    "subtitle": "第 45～53 课 · 数据结构、状态机、分层、CLI 日志、文件系统、低功耗、OTA 与算法",
    "goal": "学完本阶段，你写的代码从“能勉强跑 5 分钟”进化到“能 7×24 小时稳定运行、换芯片好改、断电不怕坏”的量产级水平。",
    "lessons": [
        {
            "num": 45,
            "title": "4 个超好用的“数据收纳盒”",
            "tag": "必学主干",
            "minutes": 35,
            "analogy": "串口来的数据像水龙头不停淌水，主循环偶尔才来接一杯——放个**环形水桶（RingBuffer）**，先收进来排队慢慢喝，一滴都不洒！",
            "glossary": [
                ("环形缓冲区", "RingBuffer / FIFO", "首尾相接的固定数组，一头写(`head`)、一头读(`tail`)。**零 `malloc`、O(1) 速度**，串口/音频必备！"),
                ("单向链表", "Linked List", "每个节点记着下一个节点的指针，适合动态增删软件定时器或任务节点。"),
                ("查表法", "LUT (Lookup Table)", "提前把复杂三角函数/NTC 温度曲线算好塞进 `const` 数组，用空间换飞快速度！"),
                ("CRC 校验", "Cyclic Redundancy Check", "给数据包算一个“指纹”（如 CRC8/16/32），错 1 个比特指纹立刻对不上。"),
            ],
            "body": r'''### 一、手写一个超实用的环形缓冲区（面试高频！）

```c
#define RB_SIZE 64   // 设成 2 的幂次可用 & (RB_SIZE-1) 替代取余 % 飞快！

typedef struct {
    uint8_t  buf[RB_SIZE];
    volatile uint16_t head;  // 写指针（中断里推进）
    volatile uint16_t tail;  // 读指针（主循环里推进）
} RingBuf;

int rb_push(RingBuf *rb, uint8_t b) {
    uint16_t next = (rb->head + 1) & (RB_SIZE - 1);
    if (next == rb->tail) return -1;     // 满了！（刻意空1格区分满和空）
    rb->buf[rb->head] = b;
    rb->head = next;
    return 0;
}

int rb_pop(RingBuf *rb, uint8_t *out) {
    if (rb->head == rb->tail) return -1; // 空了！
    *out = rb->buf[rb->tail];
    rb->tail = (rb->tail + 1) & (RB_SIZE - 1);
    return 0;
}
```
*(亮点：单生产者中断写 + 单消费者主循环读时，**不需要关中断锁！**)*

### 二、查表法（LUT）例子

想在没有 FPU 的单片机上算 NTC 热敏电阻温度（涉及对数 `ln` 计算很慢）？用 Excel/Python 提前算出 `0°C~100°C` 对应的 101 个 ADC 值存成 `const uint16_t ntc_table[101]`，运行期**查表 + 线性插值**，微秒级出精准结果！''',
            "pitfall": "在环形队列里别忘了留 1 个空位来区分“满”和“空”（或者单独维护一个计数器），否则 `head == tail` 时你分不清是空的还是塞满了！",
            "quiz": {
                "q": "为什么很多嵌入式的环形缓冲区长度喜欢设成 `64 / 128 / 256` 这种 2 的幂次，而不是 `100`？",
                "a": "因为对 2 的幂次 `N` 取模可以用 **`x & (N - 1)`** 替代缓慢的除法取余 **`x % N`**，在没有硬件除法器的低端 MCU 上速度快得多！"
            },
        },
        {
            "num": 46,
            "title": "告别乱麻代码——有限状态机 FSM",
            "tag": "必学主干",
            "minutes": 30,
            "analogy": "地铁闸机只有两个状态（锁住 / 打开）和两种事件（刷卡 / 过人）——画成一张 2×2 的表格，比写 30 层嵌套 `if-else` 清爽一万倍！",
            "glossary": [
                ("状态", "State", "系统此刻处于哪种稳定情况（如：待机、配网中、已连接、报警）。"),
                ("事件", "Event", "外部发生的变化（如：按下确认键、超时 10 秒、收到心跳）。"),
                ("状态转移表", "Transition Table", "用结构体数组写死：`[当前状态, 收到事件] → (执行动作, 切到新状态)`。"),
            ],
            "body": r'''### 一、表驱动状态机模板（一眼像资深工程师！）

```c
typedef enum { ST_LOCKED, ST_UNLOCKED, ST_MAX } State;
typedef enum { EV_COIN, EV_PUSH, EV_MAX } Event;

typedef struct {
    State cur;
    Event ev;
    State next;
    void (*action)(void);
} Transition;

static void act_unlock(void) { printf("咔哒！放行\n"); }
static void act_lock(void)   { printf("人已过，锁门\n"); }
static void act_alarm(void)  { printf("嘀嘀！请先投币\n"); }

static const Transition g_table[] = {
    { ST_LOCKED,   EV_COIN, ST_UNLOCKED, act_unlock },
    { ST_LOCKED,   EV_PUSH, ST_LOCKED,   act_alarm  },
    { ST_UNLOCKED, EV_PUSH, ST_LOCKED,   act_lock   },
};

void fsm_dispatch(State *s, Event ev) {
    for (uint32_t i = 0; i < sizeof(g_table)/sizeof(g_table[0]); i++) {
        if (g_table[i].cur == *s && g_table[i].ev == ev) {
            if (g_table[i].action) g_table[i].action();
            *s = g_table[i].next;
            return;
        }
    }
}
```
以后新增一种状态或按键动作？**只需往表里多加一行**，不用动任何核心逻辑！''',
            "pitfall": "画状态机时一定要检查**异常/超时退出分支**：比如“等待传感器回应”状态如果对方掉线没回，没有超时跳回报错态，设备就会永久卡死在那里！",
            "quiz": {
                "q": "对比一堆 `if (flag1 && !flag2 && step == 3)` 的标志位写法，有限状态机 (FSM) 最大的好处是什么？",
                "a": "① 状态互斥（不会同时出现 `is_idle=1` 且 `is_running=1` 的矛盾 Bug）；② 新增需求只需补转移项，维护成本极低；③ 状态图能直接和产品经理、测试人员对齐。"
            },
        },
        {
            "num": 47,
            "title": "像搭乐高一样分层写代码",
            "tag": "必学主干",
            "minutes": 25,
            "analogy": "盖房子把水电管道（驱动）、毛坯墙面（板级支撑）和家具软装（业务）分开——将来换套冰箱或换个型号芯片，不用把整栋楼砸了重盖！",
            "glossary": [
                ("HAL / Driver", "硬件驱动层", "只负责操作 STM32 等具体芯片外设（GPIO/I2C/SPI）。"),
                ("BSP", "Board Support Package", "板级支持包：把“某块板子的灯接哪根脚、温湿度怎么读”包装成 `bsp_led_on()`、`bsp_temp_get()`。"),
                ("App 业务层", "Application Layer", "纯业务逻辑（如温控策略、菜单、报警规则）——**里面不允许出现任何 STM32 寄存器或 HAL 调用！**"),
                ("解耦", "Decoupling", "模块之间只通过清晰的 `.h` 接口聊天，互相不知道内部怎么实现。"),
            ],
            "body": r'''### 一、推荐的中小型单片机工程目录结构

```
project/
├── drivers/          ← 官方 HAL / 芯片底层库（几乎不改）
├── bsp/              ← bsp_led.c, bsp_key.c, bsp_oled.c, bsp_uart.c
├── middleware/       ← ringbuf.c, modbus.c, log.c, FreeRTOS, LittleFS
├── app/              ← app_main.c, app_ui.c, app_control.c（纯业务！）
└── tests/            ← PC 端单元测试（脱离板子也能测逻辑！）
```

### 二、检验你分没分好层的“灵魂一问”

如果公司明天宣布：“芯片缺货，把 STM32 换成国产 GD32 或 ESP32！”
- 烂代码：改 50 个文件，改到怀疑人生。
- 好分层：`app/` 和 `middleware/` **一行代码都不用动**，只要把 `bsp/` 里那几个文件的底层读写换掉即可！''',
            "pitfall": "别陷入“过度设计”！只有 300 行的点灯小 Demo 没必要硬搭 5 层抽象。分层是为了**更好改、好测、好多人协作**，刚好够用最优雅。",
            "quiz": {
                "q": "在 `app_thermostat.c`（恒温控制业务逻辑）里直接调用 `HAL_GPIO_WritePin(GPIOB, GPIO_PIN_12, GPIO_PIN_SET);` 好不好？怎么改更规范？",
                "a": "不好，把业务和具体硬件引脚绑死了！应该在 `bsp_heater.h` 提供 **`heater_set(bool on)`**，业务层只调 `heater_set(true)`。未来换引脚或改成低电平有效，只需改 `bsp_heater.c` 一处！"
            },
        },
        {
            "num": 48,
            "title": "命令行控制台与分级日志系统（CLI / Log）",
            "tag": "必学主干",
            "minutes": 30,
            "analogy": "满屏乱打 `printf(\"ok1\")`、`printf(\"here\")` 就像把所有笔记揉成一团塞口袋；正规公司的设备插上串口，输入 `help` 就列出诊断命令，出错还能标红印出“几点几分哪个文件第几行出错”！",
            "glossary": [
                ("分级日志", "Log Levels", "分 `DEBUG`(调试)/`INFO`(正常)/`WARN`(警告)/`ERROR`(报错)；量产时一行宏就能关掉啰嗦的 DEBUG 日志！"),
                ("CLI 控制台", "Command-Line Interface", "串口里收一行文字命令并查表执行，如 `status`、`reboot`、`set_temp 35`（开源神器：`Letter Shell` / `nr_micro_shell`）。"),
                ("故障黑匣子", "Crash Dump Log", "设备在客户现场突然死机重启时，把死机原因、寄存器、最后几条错误日志存进 Flash，拿回来一看就破案！"),
            ],
            "body": r'''### 一、用 12 行宏搭起你的分级日志系统

```c
#define LOG_LEVEL_ERR  1
#define LOG_LEVEL_WRN  2
#define LOG_LEVEL_INF  3
#define LOG_LEVEL_DBG  4

#define CURRENT_LOG_LEVEL LOG_LEVEL_INF   // 量产改到 WRN 或 ERR！

#define LOG_E(tag, fmt, ...) if (CURRENT_LOG_LEVEL >= LOG_LEVEL_ERR) \
    printf("[E][%lu][%s] " fmt "\r\n", HAL_GetTick(), tag, ##__VA_ARGS__)
#define LOG_I(tag, fmt, ...) if (CURRENT_LOG_LEVEL >= LOG_LEVEL_INF) \
    printf("[I][%lu][%s] " fmt "\r\n", HAL_GetTick(), tag, ##__VA_ARGS__)
#define LOG_D(tag, fmt, ...) if (CURRENT_LOG_LEVEL >= LOG_LEVEL_DBG) \
    printf("[D][%lu][%s] " fmt "\r\n", HAL_GetTick(), tag, ##__VA_ARGS__)

// 使用效果：[E][12045][TEMP] sensor read fail! code=-1
```

### 二、给你的项目加 4 条救命 CLI 命令

- `ver`：打印固件版本号与编译日期时间（`__DATE__`, `__TIME__`）
- `stat`：打印当前温度、电压、运行时间、剩余堆内存、栈水位
- `reset`：软件重启设备
- `test_led 1`：方便工厂测试人员直接操控单个硬件！''',
            "pitfall": "在极快的实时循环或中断里狂打串口日志，会因为 `printf` 太慢而彻底拖垮时序！高频调试优先往内存缓冲里记，或者用 **SEGGER RTT**（走调试口微秒级打印！）。",
            "quiz": {
                "q": "为什么很多公司产品出厂后仍保留 `ERROR` 级别日志，而把 `DEBUG` 日志在编译期关掉？",
                "a": "编译期关掉 `DEBUG` 日志能大幅节省 Flash 空间、减少串口阻塞耗时且不泄漏调试细节；保留轻量 `ERROR`（或写入黑匣子）能在现场出故障时快速定位问题根因！"
            },
        },
        {
            "num": 49,
            "title": "文件系统——FatFS 与 LittleFS",
            "tag": "必学主干",
            "minutes": 30,
            "analogy": "裸写 Flash 地址就像在白纸上用铅笔乱记账，哪天多写了一行就把隔壁数据盖掉了；**文件系统**帮你建好“文件夹和文件名”，还保护突然拔电也不损坏账本！",
            "glossary": [
                ("FatFS", "FAT File System", "轻量开源文件系统，兼容电脑 Windows/Mac！最适合插 **SD 卡/TF 卡/U 盘** 存日志、图片、音频。"),
                ("LittleFS", "Power-loss Safe FS", "专为**板载 NOR Flash（如 W25Q128）**设计的轻量文件系统！两大王牌：**断电安全 + 自动磨损均衡**。"),
                ("磨损均衡", "Wear Leveling", "Flash 每个扇区只能擦写约 10 万次；文件系统轮流分散写，避免老蹭同一个地方把芯片写废！"),
            ],
            "body": r'''### 一、什么时候用哪个？（一秒选型）

- **SD 卡 / U 盘（要拔下来插电脑读）** → 选 **`FatFS`**（FAT32/exFAT 格式电脑直接认）。
- **板载 SPI NOR Flash（存配置、OTA 升级包、日志）** → 首选 **`LittleFS`**！
- **只要存几个小配置参数（如音量、Wi-Fi 密码）** → 轻量 **KV 存储（如 FlashDB / EasyFlash）** 比整套文件系统更省空间！

### 二、移植只需要提供 4 个底层函数

不管 FatFS 还是 LittleFS，它们都不管你用的是哪颗 Flash 芯片——你只需要把 SPI Flash 驱动包装成 **`read / prog(写) / erase(擦) / sync`** 四个回调递给它，上层就能像写电脑 C 代码一样用 `open/read/write` 了！

*(记住 Flash 物理铁律：**写之前必须先按扇区(通常 4KB)擦除成 `0xFF`，写只能把 `1` 改成 `0`！**)*''',
            "pitfall": "把 `FatFS` 直接塞在板载 NOR Flash 上做频繁日志写入，客户突然断电一次整个盘就变“未格式化”！**断电敏感的板载 Flash 优先选 LittleFS！**",
            "quiz": {
                "q": "为什么 NOR Flash 芯片写一个字节之前往往需要先擦除整个 4KB 扇区？这对 LittleFS 解决“突然断电”有什么启发？",
                "a": "因为 Flash 物理结构只能把 `1` 编程成 `0`，想把 `0` 变回 `1` 只能整块扇区擦除。LittleFS 采用**写时复制（Copy-on-Write）**，先在新地方写好确认无误再切换指针，中途随时断电旧数据依然完好无损！"
            },
        },
        {
            "num": 50,
            "title": "不死机与省电秘籍——看门狗、掉电保存与低功耗",
            "tag": "必学主干",
            "minutes": 30,
            "analogy": "看门狗是一只脾气暴躁的门卫狗：程序正常工作时每隔 1 秒摸它一下头（喂狗）；一旦受雷击干扰死机忘了喂，狗就一巴掌把芯片拍重启救活！",
            "glossary": [
                ("IWDG 独立看门狗", "Independent Watchdog", "靠独立的内部低速时钟运行，主时钟挂了它照样能咬死重启系统（超时常用 1~4 秒）。"),
                ("WWDG 窗口看门狗", "Window Watchdog", "不仅太晚喂会重启，**喂太早也不行**（防止程序跑飞死循环恰好一直在喂狗）。"),
                ("Sleep / Stop / Standby", "Low-Power Modes", "STM32 三档省电：Sleep(CPU 睡，几 mA) → Stop(时钟停，几~几十 μA，RAM 还在) → Standby(深度冬眠，~2μA，醒来像重启)。"),
            ],
            "body": r'''### 一、喂狗黄金原则（别犯低级错误！）

- **❌ 绝不要在定时器中断里无脑喂狗！** 万一主循环死锁了，中断还在欢快喂狗，看门狗彻底变成摆设！
- **✅ 正确做法**：每个核心任务运行一圈各自置一个“我还活着”的心跳位；只有**全部任务都在规定时间内签到**，才由监控任务统一喂狗一次！

### 二、让纽扣电池撑 1 年的低功耗 5 招

1. **绝大多数时间睡在 `Stop` 模式**（醒来干 5ms 活，睡 995ms！平均功耗骤降 200 倍！）。
2. **用完的外设立刻关时钟/断电源**（比如传感器供电经一颗 MOS 管控制，睡前彻底断电）。
3. **未使用的 GPIO 引脚**别浮空乱漏电（STM32 推荐设为模拟输入 `Analog` 模式最省电！）。
4. **去掉耗电大户**：量产板别留一颗一直常亮的电源 LED 指示灯（一颗灯就吃 `2mA`，一个月就能把小电池吸干！）。
5. **降主频 + 提早睡**：干完活越快睡着往往越省电（Race to Sleep）。''',
            "pitfall": "刚上电调试时不小心一进 `main()` 就进入 Standby 休眠模式，把调试口也睡关了——再也连不上下载器！**开发阶段先加 3 秒延时再进休眠，或保留唤醒脚！**",
            "quiz": {
                "q": "某电池设备待机电流目标 `< 20μA`，但实测高达 `2.1mA`。排除代码睡不下去之外，电路板上哪 2 个常见“偷电贼”最容易被忽略？",
                "a": "① 一颗常亮的电源 LED 指示灯（1~3mA）；② 一直挂电的 LDO 静态电流太高、串口/下载器芯片倒灌电、或没关电源的外部传感器/低阻值上拉电阻漏电！"
            },
        },
        {
            "num": 51,
            "title": "上电第一毫秒与远程升级（Bootloader / OTA）",
            "tag": "必学主干",
            "minutes": 35,
            "analogy": "电脑开机先跑 BIOS 再进 Windows；单片机上电也先跑一小段**引导程序（Bootloader）**——看看要不要升级新固件，不需要就一脚把控制权踢给正式程序（App）！",
            "glossary": [
                ("启动文件", "startup_xxx.s", "上电汇编老祖宗：设置栈顶指针 SP → 把 `.data` 初值从 Flash 抄到 RAM → 把 `.bss` 清零 → 跳转 `main()`！"),
                ("链接脚本", "Linker Script (.ld/.sct)", "告诉链接器：Flash 从哪开始多大？RAM 从哪开始多大？中断向量表放哪里？"),
                ("Bootloader", "Boot Program", "住在 Flash 最开头的小程序，负责接收新固件、校验签名/CRC、写入 App 区并跳转！"),
                ("OTA", "Over-The-Air", "通过蓝牙/Wi-Fi/4G/串口远程更新设备固件，不用售后派人拆机拿下载器重烧！"),
            ],
            "body": r'''### 一、经典双分区（A/B）防变砖 Flash 布局

```
  0x0800 0000 ┌───────────────────┐
              │  Bootloader (16K) │  ← 永远不被覆盖！保命底牌
  0x0800 4000 ├───────────────────┤
              │   App 正式区      │  ← 平时跑这里的程序 (中断向量表偏移 VTOR!)
  0x0801 4000 ├───────────────────┤
              │  Download 备份区   │  ← OTA 先把新固件默默下到这里 + 校验 CRC！
  0x0802 4000 ├───────────────────┤
              │  Config 参数区     │  ← 存版本号、升级标志位
              └───────────────────┘
```

- **为什么不怕升级时突然断电？** 因为新固件先完整下到 `Download` 区并核对 CRC/签名；**没校验通过前，App 区一个字节都没动！**
- 跳转 App 前 **4 步必做**：① 关中断 ② 复位用到的外设与 SysTick ③ 把主栈指针 `MSP` 设为 App 向量表第 1 字 ④ 跳到 App 的 `Reset_Handler`（App 开头第一时间更新 `SCB->VTOR` 中断向量表偏移！）。''',
            "pitfall": "App 工程改了链接起始地址到 `0x08004000` 后，**如果忘了设置 `SCB->VTOR`（中断向量表偏移）**，程序刚跑起来只要一进中断（如 SysTick），立刻跳回 Bootloader 里直接炸机！",
            "quiz": {
                "q": "单片机从上电复位到真正走进你写的 `main()` 第一行，中间启动文件悄悄做了哪 3 件大事？",
                "a": "① 从地址 0 读出初始栈顶指针 `MSP` 和复位向量；② 把已初始化的全局/静态变量初值（`.data`）从 Flash 搬进 RAM，并把未初始化区（`.bss`）全部清零；③ 调用 `SystemInit()` 配好基础时钟环境，最后跳入 `main()`。"
            },
        },
        {
            "num": 52,
            "title": "两个实用入门算法——滤波与 PID 控制",
            "tag": "必学主干",
            "minutes": 35,
            "analogy": "传感器的原始读数像毛毛躁躁的心跳线，**滤波**先帮你把杂音熨平；**PID** 就像一位老司机踩油门：看离目标速度差多少（P）、以前一直落后了多久（I）、快冲过头时提前松脚踩刹车（D）！",
            "glossary": [
                ("滑动平均滤波", "Moving Average", "永远只对最近 N 次采样求平均值，平滑白噪声超简单好用！"),
                ("中值滤波", "Median Filter", "把最近 5 次读数排个队取**正中间**那个，专克偶尔飙出来的离谱尖峰毛刺！"),
                ("一阶低通滤波", "EMA / Low-pass", "`y = α·新值 + (1-α)·旧值`（省内存，只要记 1 个旧值就能平滑波形！）。"),
                ("PID 控制", "Prop-Integral-Deriv", "**P(比例)**=差得多猛推；**I(积分)**=消除永远差一点点的稳态误差；**D(微分)**=提前刹车防冲过头震荡！"),
            ],
            "body": r'''### 一、最简位置式 PID 核心代码（控温/控速万能框架）

```c
typedef struct {
    float kp, ki, kd;
    float integral;
    float prev_err;
    float out_min, out_max;
} PidCtrl;

float pid_update(PidCtrl *p, float target, float measured, float dt) {
    float err = target - measured;
    p->integral += err * dt;
    // ⚠️ 积分限幅（防积分饱和导致猛冲过头！）
    if (p->integral > 100.0f) p->integral = 100.0f;
    if (p->integral < -100.0f) p->integral = -100.0f;

    float deriv = (err - p->prev_err) / dt;
    p->prev_err = err;

    float out = p->kp * err + p->ki * p->integral + p->kd * deriv;
    if (out > p->out_max) out = p->out_max;
    if (out < p->out_min) out = p->out_min;
    return out;
}
```

### 二、新手调参口诀（先 P → 后 I → 再 D）

1. 先把 `ki = 0, kd = 0`，从小往大加 **`kp`**，直到系统响应够快但略微有一点震荡。
2. 如果稳住后总是差目标值一点点（如目标 60°C 停在 58°C），再轻轻加 **`ki`** 把误差抹零。
3. 如果冲过头晃来晃去停不稳，加一点 **`kd`** 当刹车减震（注意信号噪声大时先滤波再算 D！）。''',
            "pitfall": "在电机/加热控制里**忘了给 `integral` 和最终 `out` 做限幅**，一旦堵转或门开着吹冷风，积分项会一路累加到几万，等条件恢复后直接猛冲炸机/烧炉！",
            "quiz": {
                "q": "一个加热炉只开了 P 控制（`ki=0`），目标是 60°C，但稳定下来永远停在 57°C 上不去了（稳态误差）。为什么？加哪个项能解决？",
                "a": "因为到 57°C 时误差 `3°C × Kp` 产生的加热功率刚好等于炉子向外散热的损耗，达成平衡永远差 3°C！加入 **I（积分）项**，误差持续存在就会越积越大，推动功率继续升高直到精确到达 60°C！"
            },
        },
        {
            "num": 53,
            "title": "读懂芯片勘误表与官方源码",
            "tag": "必学主干",
            "minutes": 20,
            "analogy": "你写的代码 100% 没毛病，结果外设还是偶发抽风——有时候真不是你的锅，是**芯片出厂就带着的硬件 Bug**，厂家早就偷偷写在勘误表里了！",
            "glossary": [
                ("勘误表 (Errata)", "Errata Sheet", "芯片原厂公布的硅片缺陷清单及 **Workaround（软件绕过补丁）**。"),
                ("Reference Design", "参考设计", "原厂提供的最佳实践原理图与官方驱动源码（Demo），做新项目直接借它抄作业最稳！"),
            ],
            "body": r'''### 一、真实案例：STM32F103 早年著名的 I2C 硬件缺陷

老工程师都知道 F103 的硬件 I2C 偶发卡死（原厂 Errata 里明文记录了十来条限制和复杂绕过顺序！）——所以很多公司干脆在 F103 上用 **GPIO 模拟 I2C**，或者严格照勘误表打补丁！

### 二、查“诡异硬件问题”的 3 步顺序

1. 先核对官方 Demo / 原厂例程里有没有多写一句不起眼的标志清理或延时。
2. 去官网下载对应芯片封装版本的 **Errata Sheet**，Ctrl+F 搜你正在用的外设名（如 `I2C` / `DMA` / `ADC`）。
3. 搜原厂开发者社区 / GitHub Issues，看全球工程师踩过的坑。''',
            "pitfall": "别把官方 HAL 源码当“黑盒神书”不敢点进去看！在 IDE 里按 `F12`（转到定义）多翻几遍，你会发现很多疑难杂症答案就写在源码注释里！",
            "quiz": {
                "q": "开发新项目碰到某个外设严格照参考手册配置后依然异常偶发卡死，除了反复查自己代码，还应该立刻去查哪两份原厂文件？",
                "a": "① 该芯片型号对应的 **Errata Sheet（勘误表）**（看是不是硬件已知缺陷 + 绕过方案）；② 原厂提供的最新官方例程/HAL 库源码（看是否存在隐含的配置先后顺序或修订补丁）。"
            },
        },
    ],
}
