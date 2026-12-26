# 项目 2：智能环境监测终端架构骨架（含 OTA 防变砖回滚）

对应教程 **第 81 课（方向 A）**。本骨架采用**纯 C11、零 `malloc`、硬件无关分层**设计，**没买开发板也能在 Windows / Mac / Linux 上直接编译运行仿真！**

## 一键编译运行
```bash
cd projects/env_monitor
make
./env_monitor
```
（Windows MSYS2/WSL2 或 macOS 均可；也可使用 `cmake -S . -B build && cmake --build build`。）

## 已实现的简历核心亮点
- **`filter.c`**：定点数滑动平均滤波（无 FPU 单片机也能飞快压平传感器毛刺）。
- **`ringbuf.c`**：零 `malloc` 固定容量环形缓存（断网缓存离线数据，联网自动补传）。
- **`main.c` 中的 `btn_fsm_step`**：无阻塞有限状态机按键消抖。
- **`crc16.c` + `ota.c`**：标准 Modbus CRC-16 + 双区 A/B Bootloader 试运行与自动回滚（绝不变砖）。

## 移植到真实 STM32 / ESP32 开发板映射表
| 本骨架模块 | STM32 (FreeRTOS + HAL) 对应替换 | ESP32 (ESP-IDF) 对应替换 |
| --- | --- | --- |
| `read_simulated_sensor()` | `HAL_I2C_Master_Transmit/Receive` 读 SHT30/BME280 | `i2c_master_transmit_receive` |
| 主循环定时节拍 | 独立 `xTaskCreate` 任务 + `vTaskDelayUntil` | `xTaskCreatePinnedToCore` |
| `offline_rb` 任务间传递 | FreeRTOS `xQueueSend` / `xQueueReceive` | 同左（FreeRTOS 内置） |
| `BootMeta` 存储 | 内部 Flash 独立参数扇区（加 CRC32 + 双备份） | `nvs_flash` / 官方 `esp_ota_ops` |
| 联网补传 | ESP8266/AT 串口 + MQTT | 原生 Wi-Fi + `esp_mqtt_client` |
| 看门狗兜底 | `HAL_IWDG_Refresh`（独立监控任务汇总各任务心跳后喂狗） | `esp_task_wdt_reset` |
