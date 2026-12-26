# 方向 A 开发板“开箱到点灯”速成指南（STM32 & ESP32）

> **选板建议**：零基础预算 50～100 元内，**ESP32-C3 / ESP32-S3 开发板**（自带 Wi-Fi/BLE、USB 直连免买下载器）或 **STM32F103C8T6 / STM32F407 + ST-Link V2 下载器**（最经典、工厂岗位最多）。

---

## 路线一：ESP32 开发板（最省心，一根数据线搞定！）

1. **硬件准备**：ESP32-S3 或 ESP32-C3 开发板 + 一根**支持传数据**的 Type-C 线（注意很多充电线不能传数据！）。
2. **装工具（全平台 Windows / macOS / Linux 通吃，2026 年推荐 ESP-IDF v6.x，当前最新 v6.1.1）**：
   - 安装 **VS Code** → 扩展商店搜并安装 **`ESP-IDF`**（Espressif 官方插件），或使用官方跨平台统一安装器 **ESP-IDF Installation Manager（EIM）** 管理多版本。
   - 按 `Ctrl+Shift+P`（Mac `Cmd+Shift+P`）输入 **`ESP-IDF: Configure ESP-IDF Extension`** → 选 `Express` 一键安装最新稳定版。
   - *v6.x 重要变化提示*：默认 C 库已从 Newlib 切换到更省内存的 **Picolibc**，加密框架采用 **PSA Crypto API**（看网上 v4/v5 老教程时留意少量头文件/配置名差异）。
3. **建“点灯”工程**：
   - `Ctrl+Shift+P` → `ESP-IDF: Show Examples Projects` → 选 `get-started/blink`。
   - 确认板上 LED 连在哪个引脚（常见 GPIO2、GPIO8 或板载 WS2812），在 `menuconfig` 里改好。
4. **一键编译、烧录、看串口日志**：
   - 点 VS Code 底部状态栏：**选芯片型号**（如 `esp32s3`）→ **选串口号**（Windows `COM3` 等，Mac `/dev/cu.usbserial-*`）→ 点火焰图标 **Build, Flash and Monitor**！
5. **点灯成功后的下一步**：把 `projects/env_monitor/` 里的 `filter.c`、`ringbuf.c`、`crc16.c` 移进去，接一颗 I2C 温湿度传感器（如 SHT30）跑通真实采集！

---

## 路线二：STM32 开发板（企业面试最经典）

1. **硬件准备**：STM32F103C8T6 最小系统板（或 STM32F407 开发板）+ **ST-Link V2 下载器** + 4 根杜邦线 + USB-TTL 串口模块（看 `printf` 日志）。
2. **接线（千万核对丝印！严禁接反电源！）**：
   - `ST-Link` → `STM32`：`3.3V ↔ 3.3V`、`GND ↔ GND`、`SWDIO ↔ SWDIO`、`SWCLK ↔ SWCLK`。
   - **安全警告**：切勿把 `5V` 插进 `3.3V` 引脚！
3. **装软件（注意 2026 年 CubeIDE 2.x 重大架构变化！）**：
   - **重要提示**：**STM32CubeIDE v2.x（最新 v2.3.0）已把 STM32CubeMX 拆分为独立软件**，不再内置在 CubeIDE 里面！请分开安装 **STM32CubeMX**（图形化配引脚生成代码）+ **STM32CubeIDE 2.x**（编译调试，已原生支持 Apple Silicon Mac）。
   - **轻量现代替代**：ST 官方也主推 **STM32Cube for Visual Studio Code**（基于 CMake + `clangd`，配合独立 CubeMX 用起来更像公司现代工程流！）。
   - **传统 Windows 备选**：STM32CubeMX + **Keil MDK**（老教材/小厂常见）。
4. **第一次点灯 4 步**：
   1. 打开 CubeMX → 选你芯片型号（如 `STM32F103C8T6`）。
   2. 点 `System Core -> SYS -> Debug` 选 **`Serial Wire`**（**千万别忘！** 否则下次烧录连不上芯片！）。
   3. 在右侧芯片图点击板载 LED 引脚（Blue Pill 常见 **`PC13`**），设为 **`GPIO_Output`**；点击 `Clock Configuration` 设好时钟。
   4. 生成工程代码 → 在 `while (1)` 里加两行：
      ```c
      HAL_GPIO_TogglePin(GPIOC, GPIO_PIN_13);
      HAL_Delay(500);
      ```
      点击 Build 编译 → Debug/Download 烧录，看到小灯每秒闪一次就成功了！
5. **点灯踩坑救急**：
   - 提示找不到芯片：检查 `SWDIO/SWCLK` 接反没、是否供电、CubeMX 是否忘了选 `Serial Wire`。
   - `printf` 没输出：确认串口 `TX` 接对方 `RX`（交叉接！）、共地 `GND`、波特率一致（如 `115200`）。

---

## 购买基础实验套件建议（预算 ~100 元够练完方向 A）
- 1 块开发板（ESP32-S3 或 STM32F103/F407）+ 烧录器（若选 STM32）
- 1 块 0.96 寸 I2C OLED 屏 + 1 个 SHT30/BME280 温湿度传感器
- 1 个 24MHz 8 通道 **USB 逻辑分析仪**（约 25～40 元，配免费 PulseView 软件，查 I2C/SPI/UART 波形神器！）
- 面包板 + 公对母/公对公杜邦线 + 几颗按键/LED/电阻
