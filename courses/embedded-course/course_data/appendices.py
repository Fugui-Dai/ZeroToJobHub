# -*- coding: utf-8 -*-
APPENDICES = [
    {
        "id": "app-setup",
        "code": "附录 A",
        "title": "零基础环境搭建手把手指南",
        "tag": "开练必看",
        "desc": "解决“软件装在哪、点哪个按钮、第一行代码怎么跑起来”，Windows / macOS / Linux 三平台全覆盖（C 语言、STM32、串口/逻辑分析仪、Git/Python/Linux）。",
        "body": r'''### 第 1 步（第 1～21 课，0 元）：跑通你的第一个 C 程序

#### 方案一：最省心过渡（纯浏览器，0 分钟安装）
先用任意在线 C 编译器（搜索 `OnlineGDB C` 或菜鸟工具 C 在线编译器），把示例代码粘进去点 **Run** 就能看到输出，适合零基础第 1 周建立正反馈。

#### 方案二：推荐本地正式环境（VS Code + GCC，三平台通用）

1. **安装 VS Code**：官网下载并安装（Windows / macOS / Linux 均有），在左侧扩展市场搜并安装 **`Chinese (Simplified)`**（中文界面）和 **`C/C++`**（微软官方扩展）。
2. **安装编译器与基础工具（按你的系统选一行）**：
   - **Windows**：装 **MSYS2**（推荐 `winget install MSYS2.MSYS2` 后在 MSYS2 终端装 `pacman -S mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-gdb cmake ninja`），或下载轻量免安装 **WinLibs MinGW-w64**，把解压后的 `bin` 路径加进系统环境变量 `Path`。
   - **macOS**：终端敲 `xcode-select --install`（自带 Clang，命令名也叫 `gcc`）；如需真正 GNU GCC 可选 `brew install gcc`（同时建议装好包管理器 Homebrew）。
   - **Linux**：
     - Ubuntu / Debian：`sudo apt update && sudo apt install -y build-essential gdb cmake ninja-build git`
     - Fedora：`sudo dnf groupinstall -y "Development Tools" && sudo dnf install -y cmake ninja-build git`
     - Arch：`sudo pacman -S --needed base-devel cmake ninja git`
3. **验证安装成功**：重新打开终端，输入：
   ```bash
   gcc --version
   ```
   看到版本号输出即成功！
4. **编译并运行第一个文件**：新建 `hello.c`，在终端同目录敲：
   ```bash
   gcc -Wall -Wextra hello.c -o hello
   ./hello        # macOS / Linux 运行方式
   .\hello.exe    # Windows PowerShell 运行方式（CMD 用 hello.exe）
   ```

---

### 第 2 步（第 28 课前再装）：STM32 单片机开发环境

新手最推荐 **STM32CubeIDE 2.x**（如 `2.3.0`，ST 官方免费开发环境，内置 **GCC 14.3.1** 编译器与调试器，**Windows / macOS / Linux 三平台通吃**，没有 Keil 盗版和编码乱码烦恼！）：

> **2.x 重要变化**：从 STM32CubeIDE 2.x 起，**STM32CubeMX 已从 IDE 内部拆出独立运行**（不再像 1.x 那样嵌在 Eclipse 窗口里）。标准流程是：先在独立的 **STM32CubeMX** 里点选引脚、时钟、外设并生成工程 → 再用 **STM32CubeIDE**（或 VS Code 扩展）打开编译调试！

1. 官网免费注册账号下载对应系统版本的 **STM32CubeMX** 和 **STM32CubeIDE**（**工程与安装路径均严禁含中文和空格！**）：
   - **Windows**：如 `D:\Tools\STM32CubeIDE`，工程放 `D:\emb\led`。
   - **macOS**：拖进 `/Applications`，工程放 `~/emb/led`（若首次打开弹“无法验证开发者”，去 **系统设置 → 隐私与安全性 → 仍要打开**；Apple Silicon M 系列芯片已有**原生 ARM64 支持**）。
   - **Linux**：按官方 `.sh`/`.deb`/`.rpm` 安装（常在 `/opt/st/`），工程放 `~/emb/led`。
2. 第一次建工程：在 **STM32CubeMX** 里搜芯片型号（如 `STM32F103C8T6`）配好引脚，生成对应 IDE / CMake 工程，再用 **STM32CubeIDE** 打开（起英文工程名，语言选 `C`）。
3. **必改的 2 个开关**：
   - `SYS → Debug` 选 **`Serial Wire`**（忘了的话第二次烧不进！）
   - `RCC → High Speed Clock (HSE)` 选 **`Crystal/Ceramic Resonator`**（如果板子有外部晶振）
4. 点顶部小锤子（**Build**）编译，看到 **`0 errors, 0 warnings`**。
5. 用下载器（DAP-Link / ST-Link）接好 **`3.3V / GND / SWDIO / SWCLK`**，点绿色小甲虫（**Debug**）或播放键（**Run**）完成首次烧录！

*(公司老项目常用 Keil MDK：注意 Keil **仅支持 Windows**，但 CubeMX 生成工程和 HAL/寄存器代码 100% 互通！)*

#### 进阶现代方案（熟悉 CMake 后强烈推荐）：VS Code + STM32Cube 扩展包
ST 官方已把重点大力投向模块化 **VS Code STM32Cube Extension Pack**（底层是 **CMake + `clangd` + GCC**，轻快、原生跨 Windows/macOS/Linux、Git 友好！）。新手先用 STM32CubeIDE 上手最省心；学完第 63 课 CMake 后切过来，体验丝滑很多！也可顺手装命令行工具链：
- **Windows**：ST 扩展包自动管理，或用 `winget` / Arm 官网安装包 + `cmake` + `ninja` + `cppcheck`
- **macOS**：`brew install --cask gcc-arm-embedded`（或 `brew install arm-none-eabi-gcc`）并 `brew install cmake ninja cppcheck openocd`
- **Linux (Ubuntu)**：`sudo apt install -y gcc-arm-none-eabi gdb-multiarch openocd cmake ninja-build cppcheck`

#### 串口驱动、逻辑分析仪与权限一次配好（三平台最容易卡住的点！）

| 平台 | 串口设备名 & CH340 驱动 | 权限与 PulseView 逻辑分析仪 |
| :--- | :--- | :--- |
| **Windows** | `COM3`、`COM5` 等（“设备管理器 → 端口”查看）；CH340/ST-Link 异常时安装对应官网驱动 | 官网下载 PulseView；廉价 USB 逻辑分析仪需用 **Zadig** 工具切换 WinUSB 驱动 |
| **macOS** | `/dev/cu.usbserial-*` 或 `/dev/cu.usbmodem*`（终端 `ls /dev/cu.*` 查看）；新版系统多免驱，个别 CH340 去 WCH 官网装 `.pkg` 驱动 | 无需 `sudo`；串口工具推荐 CoolTerm / VS Code Serial Monitor / `screen`；PulseView 用官网 DMG 或 Homebrew 安装 |
| **Linux** | `/dev/ttyUSB0` 或 `/dev/ttyACM0`（`ls /dev/ttyUSB* /dev/ttyACM*` 查看）；内核一般自带驱动 | **必做权限**：`sudo usermod -aG dialout $USER`（Arch 用 `uucp`）并**重新登录**即可免 `sudo` 打开串口！ST-Link/DAP-Link/逻辑分析仪若报权限错误，复制官方 **udev 规则**到 `/etc/udev/rules.d/` 后执行 `sudo udevadm control --reload-rules && sudo udevadm trigger`；PulseView 可 `apt install pulseview` 或下载 AppImage |

#### 学到 ESP32（第 81 课）时的版本提示
官方 **ESP-IDF** 已迈入 **v6（如 v6.1.1）**，改用跨平台 **ESP-IDF Installation Manager (EIM)**（支持 **WinGet / Homebrew / APT** 安装管理多版本）；v6 默认 C 库已切到更省内存的 **Picolibc**，默认把编译警告当错误并移除了部分老版外设驱动（看老博客报错时优先核对版本差异！）。

#### 烧录报错“连不上芯片” 5 连查
1. 路径/用户名有没有中文或空格？→ 工程挪到纯英文路径（如 `D:\emb\led` 或 `~/emb/led`）。
2. 电脑认出下载器没？→ **Windows** 看“设备管理器”有无黄色感叹号；**macOS** 终端敲 `system_profiler SPUSBDataType`；**Linux** 终端敲 `lsusb` 并检查 **udev 权限**（是否忘了加规则导致无权访问 USB）。
3. 4 根线是不是 **一一对应接稳**（不是接反了，且板子真的亮了电源灯）？
4. 是否之前不小心把 PA13/PA14 改成了普通 GPIO？→ **按住板子 Reset 键点下载，半秒后松开**即可救回！
5. 芯片是不是某款国产兼容型号（如 CS32/HK32）导致 ID 校验报错？→ 在调试配置里取消 `Verify device ID` 或选对应支持包。

---

### 第 3 步（第 62～72 课）：Git、Python 与嵌入式 Linux 环境准备

| 工具 | Windows | macOS | Linux (Ubuntu/Debian) |
| :--- | :--- | :--- | :--- |
| **Git** | `winget install Git.Git`（装 Git for Windows，推荐配合 `.gitattributes` 锁 LF） | `xcode-select --install` 或 `brew install git` | `sudo apt install -y git` |
| **Python 3 + 库** | 官网或 `winget install Python.Python.3.12`，然后 `pip install pyserial matplotlib` | `brew install python`，推荐建 `venv` 后 `pip3 install pyserial matplotlib` | `sudo apt install -y python3 python3-pip python3-venv`，建 `venv` 后 `pip install pyserial matplotlib` |
| **嵌入式 Linux 编译环境** | **WSL2（Ubuntu 22.04/24.04）** 或 VMware / VirtualBox 装 Ubuntu 虚拟机（留 40～60GB 磁盘） | **UTM / Lima / OrbStack / Docker Desktop** 跑 Ubuntu Linux！⚠️ **Mac 默认 APFS 不区分大小写，编 Linux 内核/Buildroot 务必放 Linux 虚拟机或区分大小写的磁盘卷内！** | **原生直接干！** 最省心，零虚拟化损耗 |

安装完 Git 后三平台统一配置一次身份：
```bash
git config --global user.name "你的英文昵称"
git config --global user.email "you@example.com"
```
''',
    },
    {
        "id": "app-cheatsheet",
        "code": "附录 B",
        "title": "一页纸高频速查小抄（Cheat Sheet）",
        "tag": "随时翻查",
        "desc": "位运算、数据范围、常用电阻/安全红线、STM32 HAL 高频 API、通信排错清单、Git/Linux/GDB 命令与示波器安全实操。",
        "body": r'''### 一、位运算 & 数值类型速查

```c
// 操作 reg 的第 n 位（从右边 bit0 开始数）
reg |=  (1U << n);                // 置 1
reg &= ~(1U << n);                // 清 0
reg ^=  (1U << n);                // 翻转
if (reg & (1U << n)) { ... }      // 读取判断是不是 1

// 批量改连续 k 位（以第 4~5 位改成 0b10 为例）
reg = (reg & ~(0x03U << 4)) | (0x02U << 4);

// 常用小技巧
#define ARRAY_LEN(a)  (sizeof(a) / sizeof((a)[0]))
#define BIT(n)        (1U << (n))
```

| 类型 | 字节 | 范围 | 类型 | 字节 | 范围 |
| :--- | :---: | :--- | :--- | :---: | :--- |
| `uint8_t` | 1 | `0 ~ 255` | `int8_t` | 1 | `-128 ~ 127` |
| `uint16_t` | 2 | `0 ~ 65,535` | `int16_t` | 2 | `-32,768 ~ 32,767` |
| `uint32_t` | 4 | `0 ~ 4,294,967,295` | `int32_t` | 4 | `-21.4亿 ~ +21.4亿` |

- **常见换算**：`1A = 1000mA = 10^6 μA` ｜ `1KB = 1024B` ｜ `115200 8N1 ≈ 11.25 KB/s` ｜ `uint32_t` 毫秒计数 `49.7 天` 溢出。

---

### 二、硬件与常用电阻安全速查

| 场景 | 常用标准值 | 安全提示 |
| :--- | :--- | :--- |
| 普通 LED 限流（3.3V / 5V） | `220Ω / 330Ω / 470Ω / 1kΩ` | GPIO 单脚一般限 `≤ 10~20mA` |
| 按键/MOS 栅极上拉或下拉 | `10kΩ` | 阻值太小费电，太大易受干扰 |
| I2C (`SDA/SCL`) 外部上拉 | **`4.7kΩ`**（高速可用 `2.2kΩ`） | 不可省略！两线开漏必须上拉 |
| 芯片 `VDD/VSS` 去耦电容 | **`100nF (0.1μF)`** | 越贴近芯片引脚越好 |
| RS485 / CAN 终端电阻 | **`120Ω`** | 仅接在总线物理最头尾两端 |
| 12V 电池分压给 3.3V ADC | `R上=30kΩ, R下=10kΩ` | 输出 3.0V，代码乘 4 还原 |

---

### 三、STM32 HAL 高频函数一表通

| 外设 | 常用函数 | 关键注意点 |
| :--- | :--- | :--- |
| GPIO | `HAL_GPIO_WritePin` / `TogglePin` / `ReadPin` | 注意低电平有效还是高电平有效 |
| 滴答/延时 | `HAL_GetTick()` / `HAL_Delay(ms)` | 中断里**禁止**调用 `HAL_Delay`！ |
| 定时器/PWM | `HAL_TIM_Base_Start_IT` / `HAL_TIM_PWM_Start` / `__HAL_TIM_SET_COMPARE` | 频率 = `CLK / [(PSC+1)*(ARR+1)]` |
| ADC | `HAL_ADC_Start` / `PollForConversion` / `GetValue` / `Start_DMA` | 12 位满量程 **`4095`** |
| UART | `HAL_UART_Transmit` / `Receive_IT` / `HAL_UARTEx_ReceiveToIdle_DMA` | 不定长收发首选 IDLE + DMA |
| I2C | `HAL_I2C_Master_Transmit` / `Mem_Read` / `Mem_Write` | **地址要左移 1 位 (`addr7 << 1`)！** |
| SPI | `HAL_SPI_TransmitReceive` | 片选 CS 推荐普通 GPIO 手动拉低/拉高 |

---

### 四、通信不通 30 秒排错表

- **UART 没字/乱码**：查共地 → 查 TX/RX 交叉 → 查波特率与 `8N1` → 查晶振宏是否与板子一致（8MHz vs 25MHz）。
- **I2C 没反应**：查供电与 `4.7kΩ` 上拉 → 扫地址（`addr7 << 1`）→ 查是否 SDA 卡死在低电平（SCL 发 9 脉冲恢复）。
- **SPI 读全 0/全 FF**：查 `CS` 拉低没 → 查 `CPOL/CPHA` Mode → 查时钟是否超器件上限 → 查 `MISO/MOSI` 别接反。
- **RS485 少最后一字节**：查 `DE/RE` 是否等 **`TC`**（整帧发完）再切接收；查 A/B 有没接反。
- **CAN 发不出去**：查至少 2 个节点回 ACK（单板测试开 `Loopback`）；查两端 `120Ω` 和波特率采样点。

---

### 五、Git / Linux / GDB 高频命令卡

```bash
# Git
git status / git diff / git log --oneline -n 10
git add . && git commit -m "feat: xxx" && git pull --rebase && git push
git checkout -b feat/new   # 新建分支
git restore file.c         # 放弃未提交的修改

# Linux 查找与运维
grep -rn "keyword" .       # 全工程搜关键字
find . -name "*.c"         # 按文件名搜索
ps aux | grep app          # 查进程
top -H -p <pid>            # 查哪个线程占 CPU
dmesg | tail -n 40         # 看最新内核/OOM/USB 日志
i2cdetect -y 1             # 扫 I2C 总线设备

# 定位地址与崩溃
arm-none-eabi-size app.elf                      # 看 text/data/bss 大小
arm-none-eabi-addr2line -e app.elf 0x08001234   # PC 地址反查 C 行号
gdb ./app core                                  # Linux 段错误事后剖析 (bt 看调用栈)
```

---

### 六、示波器安全实操避坑（必看！）

1. **保命第一红线**：普通示波器探头的**接地鳄鱼夹直接连着大地（市电地线）！绝不能直接拿去夹 220V 市电火线或非隔离高压电路的“热地”**，否则瞬间爆短路炸机！（测市电必须用隔离变压器或高压差分探头！）
2. **探头开关统一打到 `×10` 档**：输入阻抗更高（10MΩ，不拖垮被测电路）、带宽更高、耐压更高；示波器通道菜单里也同步设为 `10×`！
3. **测电源纹波技巧**：通道耦合切到 **`AC`（交流耦合，滤掉 3.3V 直流只放大几毫伏波动！）** + 开 **`20MHz` 带宽限制** + 拆掉长鳄鱼夹换用短的**接地弹簧针**（长地线像天线会拾取假毛刺！）。
4. **抓偶发信号用 `Single` 单次触发**：设好触发电平/边沿后点 `Single`，波形一出现自动定格！

---

### 七、Windows / macOS / Linux 三平台常用操作对照

| 常见场景 | Windows (PowerShell) | macOS (Terminal/zsh) | Linux (bash) |
| :--- | :--- | :--- | :--- |
| 包管理器 | `winget` / MSYS2 `pacman` | `brew` (Homebrew) | `apt` / `dnf` / `pacman` |
| 串口设备名 | `COM3`、`COM5` | `/dev/cu.usbserial-*` / `cu.usbmodem*` | `/dev/ttyUSB0` / `/dev/ttyACM0` |
| 查看串口 | `[IO.Ports.SerialPort]::GetPortNames()` 或设备管理器 | `ls /dev/cu.*` | `ls /dev/ttyUSB* /dev/ttyACM*` |
| 推荐串口工具 | SSCOM / VOFA+ / VS Code Serial Monitor | CoolTerm / `screen` / `tio` / VS Code | `minicom` / `picocom` / `tio` / CuteCom |
| 搜文件内容 | `Select-String -Path *.c -Pattern "key"` | `grep -rn "key" .` | `grep -rn "key" .` |
| 按名找文件 | `Get-ChildItem -Recurse -Filter "*.h"` | `find . -name "*.h"` | `find . -name "*.h"` |
| 运行可执行文件 | `.\app.exe` | `./app` | `./app` |
| USB 设备检查 | 设备管理器 | `system_profiler SPUSBDataType` | `lsusb`（+ `udev` 权限规则） |
| 串口权限报错 | 关闭占用 COM 口的其他软件 | 检查 `cu.*`（非 `tty.*`）及驱动 | `sudo usermod -aG dialout $USER` 后重登 |
| Git 换行符避坑 | `core.autocrlf` 易把 `.sh` 变 CRLF！用 `.gitattributes` 锁 `*.sh text eol=lf` | 默认 LF（清爽） | 默认 LF（清爽） |
''',
    },
    {
        "id": "app-exercises",
        "code": "附录 C",
        "title": "20 道零基础阶梯动手题（含完整 C 答案）",
        "tag": "必练题库",
        "desc": "从最简单的循环/位运算一路练到环形队列、状态机、滤波、CRC16 与串口帧解析。每题均可直接用 gcc 在电脑运行！",
        "body": r'''> **练习方法**：每道题先**自己想 5～10 分钟写出来**，编译命令 `gcc -Wall -Wextra test.c -o test`（**Windows PowerShell** 用 `.\test.exe` 运行，**macOS / Linux** 用 `./test` 运行），跑通后再点开参考答案对比边界检查和代码习惯。''',
        "exercises": [
            {
                "num": 1, "level": "Lv1 入门", "title": "打印摄氏度与华氏度对照表（0°C～100°C 每 20°C 一行）",
                "desc": "考察 `for` 循环与整数算术。注意避免整数除法丢失精度。",
                "code": r'''#include <stdio.h>
int main(void) {
    printf(" C\t  F\n");
    for (int c = 0; c <= 100; c += 20) {
        int f = (c * 9) / 5 + 32;  // 先乘 9 再除以 5，不丢精度！
        printf("%3d\t%3d\n", c, f);
    }
    return 0;
}'''
            },
            {
                "num": 2, "level": "Lv1 入门", "title": "亲眼验证 uint8_t 无符号溢出与回绕",
                "desc": "考察固定宽度整数范围。让 `x` 从 253 加 5 次 1，以及从 2 减 5 次 1，观察结果。",
                "code": r'''#include <stdio.h>
#include <stdint.h>
int main(void) {
    uint8_t x = 253;
    for (int i = 0; i < 5; i++) { printf("up: %u\n", x++); }
    x = 2;
    for (int i = 0; i < 5; i++) { printf("dn: %u\n", x--); }
    return 0;
}'''
            },
            {
                "num": 3, "level": "Lv1 入门", "title": "风扇档位菜单（switch + default 防呆）",
                "desc": "写函数 `uint8_t fan_duty(uint8_t level)`：0→0%、1→40%、2→70%、3→100%，其余非法值返回 0。",
                "code": r'''#include <stdio.h>
#include <stdint.h>
static uint8_t fan_duty(uint8_t level) {
    switch (level) {
        case 0:  return 0;
        case 1:  return 40;
        case 2:  return 70;
        case 3:  return 100;
        default: return 0;  // 非法输入安全停机
    }
}
int main(void) {
    for (uint8_t lv = 0; lv <= 4; lv++)
        printf("level %u -> %u%%\n", lv, fan_duty(lv));
    return 0;
}'''
            },
            {
                "num": 4, "level": "Lv1 入门", "title": "计算传感器数组的最小、最大与平均值",
                "desc": "给定 `int16_t samples[]` 与长度 `n`，注意判空和 `n == 0` 保护，累加用 `int32_t` 防溢出。",
                "code": r'''#include <stdio.h>
#include <stdint.h>
int calc_stats(const int16_t *arr, size_t n, int16_t *mn, int16_t *mx, int16_t *avg) {
    if (!arr || n == 0 || !mn || !mx || !avg) return -1;
    int16_t lo = arr[0], hi = arr[0];
    int32_t sum = 0;
    for (size_t i = 0; i < n; i++) {
        if (arr[i] < lo) lo = arr[i];
        if (arr[i] > hi) hi = arr[i];
        sum += arr[i];
    }
    *mn = lo; *mx = hi; *avg = (int16_t)(sum / (int32_t)n);
    return 0;
}
int main(void) {
    int16_t s[] = {24, 29, 22, 27, 23};
    int16_t lo, hi, avg;
    calc_stats(s, sizeof(s)/sizeof(s[0]), &lo, &hi, &avg);
    printf("min=%d max=%d avg=%d\n", lo, hi, avg);
    return 0;
}'''
            },
            {
                "num": 5, "level": "Lv1 入门", "title": "安全格式化串口上报报文（snprintf）",
                "desc": "把设备 ID、温度(放大10倍整数)格式化成 `\"ID=7,T=25.4C\"` 放入 16 字节缓冲，确保绝不越界。",
                "code": r'''#include <stdio.h>
#include <stdint.h>
int main(void) {
    char buf[16];
    uint8_t id = 7;
    int16_t t_x10 = 254;
    int sign = t_x10 < 0 ? -1 : 1;
    int abs_t = t_x10 * sign;
    snprintf(buf, sizeof(buf), "ID=%u,T=%s%d.%dC",
             id, sign < 0 ? "-" : "", abs_t / 10, abs_t % 10);
    printf("%s\n", buf);
    return 0;
}'''
            },
            {
                "num": 6, "level": "Lv2 核心", "title": "用位运算独立控制 8 路虚拟 LED",
                "desc": "实现置亮、置灭、翻转和查询 4 个函数，只修改目标位不影响其余 7 位。",
                "code": r'''#include <stdio.h>
#include <stdint.h>
static uint8_t led_reg = 0;
static void led_on(uint8_t i)     { if (i < 8) led_reg |=  (uint8_t)(1U << i); }
static void led_off(uint8_t i)    { if (i < 8) led_reg &= (uint8_t)~(1U << i); }
static void led_toggle(uint8_t i) { if (i < 8) led_reg ^=  (uint8_t)(1U << i); }
static uint8_t led_is_on(uint8_t i) { return (i < 8) && ((led_reg & (1U << i)) != 0); }
int main(void) {
    led_on(0); led_on(5); led_toggle(5); led_on(3); led_off(0);
    printf("reg=0x%02X, bit3=%u\n", led_reg, led_is_on(3));  // 0x08, 1
    return 0;
}'''
            },
            {
                "num": 7, "level": "Lv2 核心", "title": "16 位传感器数据按大端/小端拆分与拼回",
                "desc": "模拟 I2C 读到高字节 `0x12`、低字节 `0x34`，拼回 `uint16_t 0x1234` 并再拆开。",
                "code": r'''#include <stdio.h>
#include <stdint.h>
int main(void) {
    uint8_t hi = 0x12, lo = 0x34;
    uint16_t val = (uint16_t)(((uint16_t)hi << 8) | lo);
    uint8_t out_hi = (uint8_t)(val >> 8);
    uint8_t out_lo = (uint8_t)(val & 0xFFU);
    printf("val=0x%04X -> hi=0x%02X lo=0x%02X\n", val, out_hi, out_lo);
    return 0;
}'''
            },
            {
                "num": 8, "level": "Lv2 核心", "title": "运行时判断当前芯片是大端还是小端",
                "desc": "面试高频！不用平台宏，写出 4 行 C 函数判断。",
                "code": r'''#include <stdio.h>
#include <stdint.h>
static int is_little_endian(void) {
    uint16_t x = 0x0102;
    return (*(const uint8_t *)&x) == 0x02;
}
int main(void) {
    printf("%s-endian\n", is_little_endian() ? "Little" : "Big");
    return 0;
}'''
            },
            {
                "num": 9, "level": "Lv2 核心", "title": "写安全的 pointer 交换函数 + const 只读保护",
                "desc": "通过指针交换两个 `int`，并演示 `sizeof` 退化陷阱。",
                "code": r'''#include <stdio.h>
static void swap_int(int *a, int *b) {
    if (!a || !b) return;
    int t = *a; *a = *b; *b = t;
}
static size_t ptr_size_demo(const int arr[10]) {
    return sizeof(arr);  // 退化成指针大小（4 或 8），不是 40！
}
int main(void) {
    int x = 3, y = 9, a[10] = {0};
    swap_int(&x, &y);
    printf("x=%d y=%d | real=%zu param=%zu\n", x, y, sizeof(a), ptr_size_demo(a));
    return 0;
}'''
            },
            {
                "num": 10, "level": "Lv2 核心", "title": "亲手实测 struct 字节对齐节省 RAM",
                "desc": "对比乱序与按大到小排序后的 `sizeof`，理解填充字节。",
                "code": r'''#include <stdio.h>
#include <stdint.h>
typedef struct { uint8_t a; uint32_t b; uint8_t c; } BadPack;
typedef struct { uint32_t b; uint8_t a; uint8_t c; } GoodPack;
int main(void) {
    printf("BadPack=%zu GoodPack=%zu\n", sizeof(BadPack), sizeof(GoodPack)); // 12 vs 8
    return 0;
}'''
            },
            {
                "num": 11, "level": "Lv2 核心", "title": "用函数指针实现“定时器回调通知”",
                "desc": "底层只负责“到期喊人”，具体点灯还是蜂鸣由上层注册决定。",
                "code": r'''#include <stdio.h>
typedef void (*TimerCb)(void);
static TimerCb g_cb = NULL;
static void timer_register(TimerCb cb) { g_cb = cb; }
static void timer_fire(void) { if (g_cb) g_cb(); }
static void on_timeout_blink(void) { printf("[CB] LED flipped!\n"); }
int main(void) {
    timer_register(on_timeout_blink);
    timer_fire();
    return 0;
}'''
            },
            {
                "num": 12, "level": "Lv3 硬件思维", "title": "非阻塞 10ms 软件按键消抖 + 长按检测",
                "desc": "喂入一串模拟抖动序列 `0,1,0,1,1,1,1,...`，验证只在稳定后触发 1 次短按事件。",
                "code": r'''#include <stdio.h>
#include <stdint.h>
typedef enum { K_IDLE, K_DEB, K_DOWN } KState;
static uint8_t key_tick(uint8_t pressed) {
    static KState st = K_IDLE;
    static uint16_t cnt = 0;
    switch (st) {
        case K_IDLE: if (pressed) { st = K_DEB; cnt = 0; } break;
        case K_DEB:
            if (pressed) { st = K_DOWN; return 1; }  // 短按触发
            st = K_IDLE;
            break;
        case K_DOWN:
            if (!pressed) st = K_IDLE;
            else if (++cnt == 5) return 2;           // 模拟长按阈值
            break;
    }
    return 0;
}
int main(void) {
    uint8_t seq[] = {0,1,0,1,1,1,1,1,1,1,0,0};
    for (size_t i = 0; i < sizeof(seq); i++) {
        uint8_t ev = key_tick(seq[i]);
        if (ev) printf("t=%zu event=%u\n", i, ev);
    }
    return 0;
}'''
            },
            {
                "num": 13, "level": "Lv3 硬件思维", "title": "无浮点定点数 ADC → 毫伏 & 分压电池电压",
                "desc": "12 位 ADC(0~4095)，参考 3300mV，外部 30k+10k 分压（×4），全程不使用 `float`。",
                "code": r'''#include <stdio.h>
#include <stdint.h>
static uint32_t adc_to_bat_mv(uint16_t raw) {
    uint32_t pin_mv = ((uint32_t)raw * 3300U + 2047U) / 4095U; // +半除数四舍五入
    return pin_mv * 4U;
}
int main(void) {
    printf("raw=3723 -> %lu mV\n", (unsigned long)adc_to_bat_mv(3723)); // ≈12000mV
    return 0;
}'''
            },
            {
                "num": 14, "level": "Lv3 硬件思维", "title": "去极值滑动平均滤波（抗毛刺噪声）",
                "desc": "输入 5 个含一个离谱毛刺的采样值，去掉最大值和最小值后求剩余平均。",
                "code": r'''#include <stdio.h>
#include <stdint.h>
static int16_t trimmed_avg(const int16_t *arr, size_t n) {
    int16_t lo = arr[0], hi = arr[0];
    int32_t sum = 0;
    for (size_t i = 0; i < n; i++) {
        if (arr[i] < lo) lo = arr[i];
        if (arr[i] > hi) hi = arr[i];
        sum += arr[i];
    }
    return (int16_t)((sum - lo - hi) / (int32_t)(n - 2));
}
int main(void) {
    int16_t noisy[] = {251, 250, 999, 249, 252}; // 999 是毛刺！
    printf("filtered = %d (25.1C)\n", trimmed_avg(noisy, 5)); // 251!
    return 0;
}'''
            },
            {
                "num": 15, "level": "Lv3 硬件思维", "title": "手写 2 的幂次无锁环形缓冲区（RingBuffer）",
                "desc": "嵌入式笔试与工程最高频工具！刻意留 1 格区分满与空。",
                "code": r'''#include <stdio.h>
#include <stdint.h>
#define RB_SIZE 8
typedef struct { uint8_t buf[RB_SIZE]; volatile uint16_t h, t; } RingBuf;
static int rb_push(RingBuf *rb, uint8_t b) {
    uint16_t next = (uint16_t)((rb->h + 1U) & (RB_SIZE - 1U));
    if (next == rb->t) return -1;
    rb->buf[rb->h] = b; rb->h = next; return 0;
}
static int rb_pop(RingBuf *rb, uint8_t *out) {
    if (rb->h == rb->t) return -1;
    *out = rb->buf[rb->t]; rb->t = (uint16_t)((rb->t + 1U) & (RB_SIZE - 1U)); return 0;
}
int main(void) {
    RingBuf rb = {0};
    for (uint8_t i = 1; i <= 9; i++)
        printf("push %u -> %d\n", i, rb_push(&rb, i)); // 前7个成功，后2个满(-1)
    uint8_t v;
    while (rb_pop(&rb, &v) == 0) printf("pop %u\n", v);
    return 0;
}'''
            },
            {
                "num": 16, "level": "Lv3 硬件思维", "title": "表驱动有限状态机（自动售货机/闸机）",
                "desc": "把状态切换放进 `const` 表格，彻底告别多层嵌套 `if-else`。",
                "code": r'''#include <stdio.h>
typedef enum { ST_LOCK, ST_OPEN } State;
typedef enum { EV_CARD, EV_PASS } Event;
typedef struct { State cur; Event ev; State next; const char *msg; } Rule;
static const Rule g_rules[] = {
    { ST_LOCK, EV_CARD, ST_OPEN, "刷卡成功，开闸！" },
    { ST_LOCK, EV_PASS, ST_LOCK, "未刷卡，报警！" },
    { ST_OPEN, EV_PASS, ST_LOCK, "已通行，关闸。" },
};
static void step(State *s, Event ev) {
    for (size_t i = 0; i < sizeof(g_rules)/sizeof(g_rules[0]); i++) {
        if (g_rules[i].cur == *s && g_rules[i].ev == ev) {
            printf("%s\n", g_rules[i].msg); *s = g_rules[i].next; return;
        }
    }
}
int main(void) {
    State st = ST_LOCK;
    step(&st, EV_PASS); step(&st, EV_CARD); step(&st, EV_PASS);
    return 0;
}'''
            },
            {
                "num": 17, "level": "Lv4 面试与工程", "title": "手写 memmove（防内存重叠安全拷贝）",
                "desc": "大厂经典手写题！当 `dst > src` 且重叠时必须从后往前倒着拷贝。",
                "code": r'''#include <stdio.h>
#include <stdint.h>
#include <stddef.h>
static void *my_memmove(void *dst, const void *src, size_t n) {
    if (!dst || !src) return NULL;
    uint8_t *d = (uint8_t *)dst;
    const uint8_t *s = (const uint8_t *)src;
    if (d == s || n == 0) return dst;
    if (d > s && d < s + n) {       // 重叠且目的在后 → 倒着拷！
        d += n; s += n;
        while (n--) *--d = *--s;
    } else {
        while (n--) *d++ = *s++;
    }
    return dst;
}
int main(void) {
    char s[16] = "ABCDEF";
    my_memmove(s + 2, s, 4);        // 期望得到 "ABABCD"
    printf("%s\n", s);
    return 0;
}'''
            },
            {
                "num": 18, "level": "Lv4 面试与工程", "title": "实现工业标准 Modbus-CRC16 校验函数",
                "desc": "直接可放进真实项目里用！标准测试向量 `{01 03 00 00 00 02}` 应得出 **`0x0BC4`**（低字节 `0xC4` 在前）。",
                "code": r'''#include <stdio.h>
#include <stdint.h>
static uint16_t modbus_crc16(const uint8_t *data, size_t len) {
    uint16_t crc = 0xFFFF;
    for (size_t i = 0; i < len; i++) {
        crc ^= data[i];
        for (int b = 0; b < 8; b++) {
            crc = (crc & 1U) ? ((crc >> 1) ^ 0xA001U) : (crc >> 1);
        }
    }
    return crc;
}
int main(void) {
    uint8_t f[] = {0x01, 0x03, 0x00, 0x00, 0x00, 0x02};
    uint16_t c = modbus_crc16(f, sizeof(f));
    printf("CRC=0x%04X (lo=0x%02X hi=0x%02X)\n", c, c & 0xFF, c >> 8);
    return 0;
}'''
            },
            {
                "num": 19, "level": "Lv4 面试与工程", "title": "带帧头 + 长度 + 校验和的串口字节流解析器",
                "desc": "把 `[0xAA, 0x55, len, payload..., sum]` 逐字节喂入状态机，自动跳过垃圾噪声、精准吐出完整好包！",
                "code": r'''#include <stdio.h>
#include <stdint.h>
typedef enum { P_AA, P_55, P_LEN, P_DATA, P_SUM } PState;
static void parse_byte(uint8_t b) {
    static PState st = P_AA;
    static uint8_t len = 0, idx = 0, sum = 0, buf[16];
    switch (st) {
        case P_AA:  if (b == 0xAA) st = P_55; break;
        case P_55:  st = (b == 0x55) ? P_LEN : (b == 0xAA ? P_55 : P_AA); break;
        case P_LEN:
            if (b > 0 && b <= sizeof(buf)) { len = b; idx = 0; sum = b; st = P_DATA; }
            else st = P_AA;
            break;
        case P_DATA: buf[idx++] = b; sum = (uint8_t)(sum + b); if (idx == len) st = P_SUM; break;
        case P_SUM:
            if (b == sum) printf("[OK] frame len=%u data0=0x%02X\n", len, buf[0]);
            else printf("[BAD] checksum err\n");
            st = P_AA;
            break;
    }
}
int main(void) {
    uint8_t stream[] = {0xFF, 0x00, 0xAA, 0x55, 0x02, 0x10, 0x20, 0x32, 0x11};
    for (size_t i = 0; i < sizeof(stream); i++) parse_byte(stream[i]);
    return 0;
}'''
            },
            {
                "num": 20, "level": "Lv4 面试与工程", "title": "统计二进制中 1 的个数 & 32 位大小端翻转",
                "desc": "面试白板必考双组合！注意 `x &= (x - 1)` 每次精准消掉最右边的 1。",
                "code": r'''#include <stdio.h>
#include <stdint.h>
static uint8_t count_ones(uint32_t x) {
    uint8_t cnt = 0;
    while (x) { x &= (x - 1U); cnt++; }
    return cnt;
}
static uint32_t swap32(uint32_t x) {
    return ((x & 0x000000FFU) << 24) | ((x & 0x0000FF00U) << 8) |
           ((x & 0x00FF0000U) >> 8)  | ((x & 0xFF000000U) >> 24);
}
int main(void) {
    printf("ones(0xB5)=%u\n", count_ones(0xB5));       // 0b10110101 -> 5
    printf("swap32=0x%08X\n", swap32(0x12345678U));    // 0x78563412
    return 0;
}'''
            },
        ],
    },
    {
        "id": "app-extra",
        "code": "附录 D",
        "title": "边角实用技术补充速览",
        "tag": "按需查阅",
        "desc": "1-Wire/I2S/SDIO/MIPI 接口、锂电池与运放、传感器横评、RTT/SystemView、新兴生态、认证合规及 2026 最新版本与趋势速览。",
        "body": r'''### 一、常用小接口与高速接口一眼认清

| 接口 | 线数 / 特点 | 常见搭档 |
| :--- | :--- | :--- |
| **1-Wire（单总线）** | 仅 1 根数据线（+GND）靠微秒级脉宽区分 0/1 | `DS18B20` 经典防水温度探头 |
| **I2S / PCM** | 音频专用串行（BCLK/WS/SD） | 数字麦克风、功放芯片、语音对讲 |
| **SDIO** | 4 位并行高速时钟接口 | 高速 TF/SD 卡、高速 Wi-Fi 模组 |
| **RGB / MIPI-DSI** | 高分辨率彩屏显示总线 | 工业 7 寸大屏、车机/平板屏 |
| **DVP / MIPI-CSI** | 并行/差分高速摄像头接口 | 智能门锁猫眼、视觉机器人 |
| **EtherCAT / PROFINET** | 微秒级同步工业以太网 | 工业机械臂、高端 CNC 机床、PLC |

---

### 二、锂电池管理 & 常用测温传感器横评

#### 单节锂电池（3.7V 标称 / 4.2V 满电）4 个安全常识
- **充电芯片（如 `TP4056`）**：先**恒流 CC** 快充，接近 4.2V 切**恒压 CV** 涓流充满自停！
- **保护板（BMS，如 `DW01 + 8205A`）**：防过充(>4.25V)、过放(<2.5V)、过流与短路——**严禁直接把裸电芯接在板子上做大电流实验！**
- **电量估算**：光测开路电压很不准（带载一拉就掉压）；精准设备用**库仑计/电量计芯片**（如 MAX17048 / CW2015）。

#### 常见测温传感器怎么选？
- **`NTC` 热敏电阻**：几分钱，非线性需查表，家电标配（精度 ±1~2°C）。
- **`DS18B20`**：单总线直出数字，防水探头常见（-55~125°C，转换较慢约 750ms）。
- **`SHT30 / SHT40`**：I2C 温湿度一体，精度高、开发省事，室内产品首选。
- **`PT100 / PT1000`**：工业高精度铂电阻（需恒流/电桥 + 运放调理），测 -200~600°C。
- **热电偶（如 K 型）**：测上千度高温锅炉/烙铁（需冷端补偿芯片，如 MAX31855）。

---

### 三、运算放大器（运放）极简直觉

运放就是“**把极其微弱的电压差放大很多倍的放大镜**”，记住嵌入式最常用的 3 种电路：
1. **电压跟随器**：放大 1 倍，但输入阻抗极大、输出驱动力强——用来隔离脆弱传感器信号不掉压。
2. **同相 / 反相放大**：把毫伏级热电偶、麦克风或**检流电阻（如 10mΩ）上的微弱压降**放大 50 倍再送给 ADC 精准读取电流！
3. **比较器**：输入超过阈值电压瞬间翻成高/低电平（微秒级硬件过流保护关断，比软件快得多！）。

---

### 四、进阶调试神器（装上效率翻倍）

- **SEGGER RTT**：走 SWD 调试口在 RAM 环形缓冲里飞快打日志——**不占用任何 UART 引脚，速度比串口快上百倍，甚至敢在高频控制环里打日志！**
- **SEGGER SystemView**：免费抓包工具，把 FreeRTOS 哪个任务几点几分运行了 0.2ms、被哪个中断打断、在哪阻塞等锁，直接画成**彩色时间轴**！

---

### 五、其他新兴生态 & 跨行业趋势

- **Zephyr RTOS**：Linux 基金会主导的现代化 RTOS（类似小型 Linux：自带设备树 + Kconfig + CMake + 蓝牙/网络栈），欧美和物联网大厂越来越常见。
- **Qt for Embedded**：C++ 跨平台重型 GUI 框架，车机仪表盘、医疗器械、高端工业触控大屏主力。
- **ROS2**：机器人界标准通信中间件（跑在嵌入式 Linux 上管雷达、视觉、底盘导航）。
- **Rust 嵌入式**：内存安全无数据竞争，潜力很大；**但当下国内招聘市场 95% 以上仍以 C/C++ 为绝对主流**，入门先死磕 C，余力再尝鲜。

---

### 六、产品上市认证合规（知道为啥不能乱改料！）

- **3C**（中国强制性安规认证）、**CE**（欧盟）、**FCC**（美国无线电辐射）、**RoHS**（限制铅/汞等有害物质环保标准）、**BQB**（商用蓝牙产品必过）。
- **工程师意识**：产品过认证拿证后，哪怕想换一颗不同牌子的 DC-DC、晶振或改天线尺寸，都可能影响辐射超标并需要**重新花几万～几十万元测认证！** 所以量产改料必须走正规变更流程（ECN）。

---

### 七、2026 年工具链版本与行业新趋势速览

> **记住原则**：底层电路、C 语言、协议与调度原理十几年不变；这里记录的是 **2026 年底**的常用版本基线与升温方向，查官网最新文档即可无缝衔接。

| 领域 / 框架 | 2026 最新基线与关键变化 | 对零基础学习者的影响 |
| :--- | :--- | :--- |
| **STM32 开发工具** | **STM32CubeIDE 2.x（如 `2.3.0`，GCC `14.3.1`，macOS Apple Silicon 原生支持）**，注意 **STM32CubeMX 已拆出独立运行**；与模块化 **VS Code STM32Cube 扩展包**（CMake + `clangd`）并行 | 入门用独立 CubeMX + CubeIDE，学完第 63 课 CMake 后建议切 VS Code |
| **FreeRTOS** | **202604 LTS（Kernel v11.3.0）**：增强 MPU 内存保护与安全性，配套 `coreMQTT v5.0.2`（支持 **MQTT v5.0**）和 `coreSNTP v2.0.0`（兼容 2038 年问题） | 第 54～59 课核心任务/队列/互斥量 API 完全兼容 |
| **RT-Thread** | **`5.2.x+`**：持续升级多核/IPC、滑动窗口 CPU 占用统计、Serial V2 / ADC V2 与高精度定时器框架（Standard + Nano 双版本） | 第 60 课核心线程/设备框架概念完全互通 |
| **ESP-IDF（ESP32）** | **v6.1.1**：引入 **EIM 安装管理器**、默认 C 库切换为 **Picolibc**、采用 **PSA Crypto API**、默认警告当错误并移除部分老外设驱动 | 照网上的 v4/v5 老教程抄代码报错时，先查官方迁移指南 |
| **Zephyr RTOS** | **Zephyr 4.5**（2026 年 10 月）：支持超 1000 款板卡、自 4.4 起基线升至 **C17**、内置欧盟 **CRA** 合规的机器可读 **SBOM** 生成 | 欧美与大厂物联网加分项；学会 FreeRTOS 再迁很轻松 |
| **Linux 内核 LTS** | **Linux `7.3`**（2026 年 10 月发布，官方指定 2026 LTS，维护至 2028 年 10 月，含早期 Rust 集成与新沙箱机制） | 驱动/设备树/应用编程核心模型完全不变 |
| **Yocto Project** | 最新 LTS：**`6.0 "Wrynose"`**（支持至 2030 年 4 月，内置 SPDX/CycloneDX SBOM）；常规版 **`6.1 "Blacksail"`**；前代 LTS `5.0 "Scarthgap"`（至 2028） | 做商业长期维护产品优先选 LTS 分支 |
| **Buildroot** | 最新稳定版 **`2026.11`**（2026 年 12 月）；LTS 维护线 **`2025.02.x`**（至 2028） | 查配置/工具链差异时注意按年份版本号对照 |
| **LVGL（GUI）** | **`v9.6.1`**（2026 年 12 月稳定性加固版），配套 **LVGL Pro Editor / CLI**（支持 XML/LVML 布局与自动化 UI 测试） | 新项目直接基于 v9 分支起步，别抄过时 v7/v8 接口 |
| **网络安全法规与 SBOM** | 欧盟 **CRA（网络弹性法案）** 等法规推动安全启动、加密和 **SBOM（软件物料清单，列清你用了哪些开源组件与版本）** 成为出海硬件硬要求 | 做产品务必管清第三方库来源与版本号（呼应第 68/87 课） |
| **Rust 嵌入式** | 因内存安全法规驱动，在医疗/车载/长周期安全设备中讨论度显著上升 | 了解趋势即可；**国内初级就业市场主力仍以 C / C++ 为主** |
| **端侧 AI / Physical AI** | 专用 NPU 加速器已下沉到低功耗微控制器，本地实时推理（振动异常检测、离线语音/手势）进入量产 | 学会量化（INT8）与延迟/内存评估比盲目跑大模型更实用 |
| **Matter 与 RISC-V** | **Matter** 成为智能家居跨平台互联默认预期；**RISC-V** 随着标准 Profile（如 **RVA23**）成熟加速进入商用与汽车领域 | 底层通信/协议原理互通；选芯片多留意国产 RISC-V 生态（如 CH32） |
''',
    },
    {
        "id": "app-90day",
        "code": "附录 E",
        "title": "90 天零基础打卡执行计划（告别光收藏不开学！）",
        "tag": "行动模板",
        "desc": "假设每天专注 2 小时：40 分钟看课 + 60 分钟敲代码/搭电路 + 20 分钟做小题与复盘。",
        "body": r'''### 每天 2 小时黄金拆法
- **0:00 ~ 0:40**：读 1～2 课正文 + 亲手在 HTML 的小实验上点一遍，遇到不懂的名词直接查表。
- **0:40 ~ 1:40**：**关掉教程自己敲一遍代码**（或接一次电路），故意改错一行看报错提示！
- **1:40 ~ 2:00**：做完该课“课后小题”，用 3 句话写下今天学到的 1 个新收获和 1 个踩过的坑。

---

### 第 1～12 周路线表

| 周数 | 核心任务 | 当周硬性验收（做到才打勾！） |
| :---: | :--- | :--- |
| 第 1 周 | **附录 A 第 1 步** + 阶段 0（第 1～9 课） | 电脑跑通 `hello.c`；算对 LED 限流电阻；不查表写出 `0xA5` 二进制 |
| 第 2 周 | 阶段 1（第 10～14 课）+ 练习 1～5 题 | 不看答案敲出温度表、溢出测试、`switch` 与数组统计函数 |
| 第 3 周 | 阶段 1（第 15～18 课）+ 练习 6～11 题 | 彻底分清指针 `&` / `*` 与位操作置 1 / 清 0 / 翻转、`struct` 字节对齐与回调函数 |
| 第 4 周 | 阶段 1（第 19～21 课）+ 电饭煲模拟 | 多文件 `.h/.c` 编译通过；说清 `volatile` 三大场景和大小端 |
| 第 5 周 | **买装备** + 阶段 2（第 22～26 课） | 用万用表蜂鸣档/电压档查通一块板子；看原理图找出 LED 和按键脚 |
| 第 6 周 | **附录 A 第 2 步** + 第 28～31 课 | 成功用下载器烧录点灯 + 非阻塞 10ms 消抖按键 + 外部中断立旗 |
| 第 7 周 | 第 32～35 课（定时器/PWM/ADC/RTC） | 做出 LED 呼吸灯 + ADC 读电压/温度（含无浮点定点数换算） |
| 第 8 周 | 第 37 课 **智能温控风扇小作品** | 按键切档 + 温度自动调速（带回差防抽风）+ 分层 `.c/.h` |
| 第 9 周 | 阶段 4（第 38～44 课） | 串口重定向 `printf` + 驱动 OLED/温湿度 + 用逻辑分析仪抓一次波形 |
| 第 10 周 | 阶段 5（第 45～50 课）+ 练习 14～19 题 | 手敲环形缓冲区、状态机、分级日志、CRC16、帧解析器与看门狗 |
| 第 11 周 | 阶段 6（第 54～59 课） | FreeRTOS 建 3 个任务 + 队列传数据 + 互斥量防抢串口 + 查栈水位 |
| 第 12 周 | **启动第 61 课项目一** + Git/CMake（62～65 课） | 推上自己的 Gitee/GitHub 仓库（含框图 + README + 演示视频）！ |

> **第 12 周之后**：继续打磨项目一 → 学完第 66～70 课 → 边练第 93～98 课面试真题边开始投递第一批初级 MCU 岗位（同时按需推进阶段 8 Linux 进阶）！

**现在就去打开第 2 课或敲下附录 C 的第 1 题——完成比完美重要一万倍！**
''',
    },
]
