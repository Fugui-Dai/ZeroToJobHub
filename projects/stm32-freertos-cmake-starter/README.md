# stm32-freertos-cmake-starter

配套站内《STM32 裸机、HAL/LL 与 FreeRTOS 固件开发精通（40 课 + 4 附录）》的**现代 CMake + Arm GNU Toolchain + FreeRTOS 最小工程骨架**（零 Keil AC5 旧依赖）。

> 说明：本仓库不打包 ST 官方 HAL 或 FreeRTOS 源码包（避免版权与体积膨胀）；将你从 `STM32CubeMX` / `STM32CubeF4` / `FreeRTOS-Kernel` 取得的第三方源码放入 `third_party/` 即可按需链接编译。核心纯 C11 环形缓冲区（`src/app_ringbuf.c`）无第三方依赖，可直接用宿主机 `gcc` 编译或纳入你的固件工程。

## 目录结构

```text
stm32-freertos-cmake-starter/
├── .gitignore
├── CMakeLists.txt                       # CMake >= 3.22 交叉编译模板（C11 + -Wall -Wextra -Werror + .bin/.hex）
├── cmake/arm-none-eabi-gcc.cmake        # Cortex-M4F 工具链文件（按芯片修改 MCU/FPU 参数）
├── include/FreeRTOSConfig.h             # 含栈溢出钩子=2、malloc 失败钩子、SYSCALL 优先级红线
├── linker/STM32_FLASH.ld.example        # 链接脚本内存分区模板（按实际 Flash/SRAM 容量修改）
└── src/
    ├── app_ringbuf.h                    # 零 malloc 单生产者/单消费者环形缓冲（适合 UART DMA/ISR）
    ├── app_ringbuf.c
    └── main.c                           # FreeRTOS 心跳任务 + RingBuf 消费 + HardFault 取证桩
```

## 快速构建与烧录流程

1. 安装工具链：`Arm GNU Toolchain`（`arm-none-eabi-gcc`）、`CMake >= 3.22`、`Ninja`、`OpenOCD`（或 `STM32CubeProgrammer CLI` / `J-Link`）。
2. 将目标芯片对应的 `startup_*.s`、`system_*.c`、`STM32xxxx_FLASH.ld`（参考 `linker/STM32_FLASH.ld.example`）和 `third_party/FreeRTOS-Kernel` 放好，然后在 `CMakeLists.txt` 取消对应行注释。
3. 配置并编译：
   ```powershell
   cmake -B build -G Ninja -DCMAKE_TOOLCHAIN_FILE=cmake/arm-none-eabi-gcc.cmake
   cmake --build build
   ```
4. 烧录（示例 OpenOCD + ST-Link）：
   ```powershell
   openocd -f interface/stlink.cfg -f target/stm32f4x.cfg `
     -c "program build/stm32_freertos_starter.elf verify reset exit"
   ```

## 三条工程与安全红线

- **工具链状态**：优先使用 `arm-none-eabi-gcc + CMake` 或 `Keil AC6 (armclang)`；**不要新建 `Keil AC5 (armcc)` 或 `SPL 标准外设库` 工程**（均已停更/替代）。
- **中断优先级红线**：任何在 ISR 中调用 `xQueueSendFromISR` / `vTaskNotifyGiveFromISR` 的中断，其数值优先级必须 **`>= configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`**（数字越大优先级越低）。
- **量产读保护红线**：研发期保持 `RDP Level 0`；量产仅按需上 `Level 1/2`（**`Level 2` 不可逆锁死 SWD，严禁在调试板开启！**）。
