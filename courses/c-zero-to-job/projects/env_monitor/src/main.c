#include "crc16.h"
#include "filter.h"
#include "ota.h"
#include "ringbuf.h"

#include <stdint.h>
#include <stdio.h>

/* ---- 按键消抖有限状态机（无阻塞！） ---- */
typedef enum {
    BTN_UP = 0,
    BTN_DEBOUNCE_DOWN,
    BTN_DOWN,
    BTN_DEBOUNCE_UP
} BtnState;

static int btn_fsm_step(BtnState *st, int raw_pressed) {
    int clicked_event = 0;
    switch (*st) {
        case BTN_UP:
            if (raw_pressed) *st = BTN_DEBOUNCE_DOWN;
            break;
        case BTN_DEBOUNCE_DOWN:
            if (raw_pressed) { *st = BTN_DOWN; clicked_event = 1; }
            else             { *st = BTN_UP; } /* 毛刺抖动被过滤掉！ */
            break;
        case BTN_DOWN:
            if (!raw_pressed) *st = BTN_DEBOUNCE_UP;
            break;
        case BTN_DEBOUNCE_UP:
            if (!raw_pressed) *st = BTN_UP;
            else              *st = BTN_DOWN;
            break;
        default:
            *st = BTN_UP;
            break;
    }
    return clicked_event;
}

/* ---- 模拟传感器数据（真实板子上改为 I2C 读取 SHT30/DHT22） ---- */
static void read_simulated_sensor(uint32_t tick, int16_t *temp_x10, int16_t *humi_x10) {
    static const int16_t raw_t[] = {248, 250, 290, 251, 249, 252, 250, 253}; /* 第3点含毛刺 */
    static const int16_t raw_h[] = {580, 585, 590, 588, 592, 595, 590, 589};
    size_t idx = (size_t)(tick % 8U);
    *temp_x10 = raw_t[idx];
    *humi_x10 = raw_h[idx];
}

int main(void) {
    MovingAvg temp_filter;
    SampleRingBuf offline_rb = {0};
    BtnState btn = BTN_UP;
    BootMeta ota;

    mavg_init(&temp_filter);
    ota_init(&ota, 100); /* 初始稳定固件 v100 在分区 A */

    /* 模拟按键序列：第 2 拍有一次毛刺抖动，第 5~6 拍才是真实按下 */
    const int btn_seq[12] = {0, 0, 1, 0, 0, 1, 1, 0, 0, 0, 0, 0};

    printf("=== 智能环境监测终端 PC 架构仿真（纯 C11，零 malloc）===\n\n");
    printf("--- 场景 1：传感器滤波 + 按键消抖 + 断网缓存与自动补传 ---\n");
    for (uint32_t tick = 0; tick < 12; tick++) {
        int network_online = (tick >= 7); /* 前 7 拍模拟断网，第 7 拍恢复联网 */

        int16_t rt = 0, rh = 0;
        read_simulated_sensor(tick, &rt, &rh);
        int16_t ft = (int16_t)mavg_update(&temp_filter, rt);

        EnvSample s = { .tick = tick, .temp_x10 = ft, .humi_x10 = rh };
        srb_push(&offline_rb, s);

        if (btn_fsm_step(&btn, btn_seq[tick])) {
            printf("[Tick %02u] 按键有效触发：手动刷新显示（抖动已被过滤）\n", tick);
        }

        if (network_online) {
            EnvSample out;
            while (srb_pop(&offline_rb, &out) == 0) {
                printf("[Tick %02u] [上报/补传] 采集Tick=%02u 温度=%d.%d°C 湿度=%d.%d%%\n",
                       tick, out.tick,
                       out.temp_x10 / 10, out.temp_x10 % 10,
                       out.humi_x10 / 10, out.humi_x10 % 10);
            }
        } else {
            printf("[Tick %02u] [断网缓存] 原始=%d.%d°C 滤波=%d.%d°C | 队列待传=%zu 条\n",
                   tick, rt / 10, rt % 10, ft / 10, ft % 10, srb_count(&offline_rb));
        }
    }

    printf("\n--- 场景 2：双区 Bootloader + OTA 校验与自动回滚 ---\n");
    const uint8_t fw_v101[] = "FW_IMAGE_V101_DEMO";
    uint16_t good_crc = crc16_modbus(fw_v101, sizeof(fw_v101) - 1U);

    /* (a) 先模拟下载过程中被干扰改坏 1 字节 -> CRC 拒收 */
    ota_stage_firmware(&ota, 101, fw_v101, sizeof(fw_v101) - 1U, (uint16_t)(good_crc ^ 0x00FFU));

    /* (b) 重试收到完整包 -> 进入试运行，模拟连续启动失败未报平安 -> 自动回滚到 v100！ */
    ota_stage_firmware(&ota, 101, fw_v101, sizeof(fw_v101) - 1U, good_crc);
    ota_bootloader_select(&ota); /* 第 1 次试启（假设卡死重启） */
    ota_bootloader_select(&ota); /* 第 2 次试启（假设仍卡死重启） */
    ota_bootloader_select(&ota); /* 触发回滚！ */

    /* (c) 修复版 v102 启动成功并自检报平安 -> 正式转正 */
    const uint8_t fw_v102[] = "FW_IMAGE_V102_FIXED";
    uint16_t v102_crc = crc16_modbus(fw_v102, sizeof(fw_v102) - 1U);
    ota_stage_firmware(&ota, 102, fw_v102, sizeof(fw_v102) - 1U, v102_crc);
    ota_bootloader_select(&ota);
    ota_mark_app_healthy(&ota);

    return 0;
}
