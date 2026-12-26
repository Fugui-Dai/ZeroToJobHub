#include "ota.h"
#include "crc16.h"

#include <stdio.h>

void ota_init(BootMeta *m, uint32_t initial_ver) {
    if (m == NULL) {
        return;
    }
    m->active_slot = SLOT_A;
    m->backup_slot = SLOT_B;
    m->active_ver = initial_ver;
    m->backup_ver = 0;
    m->state = OTA_CONFIRMED;
    m->trial_boots_left = 0;
}

int ota_stage_firmware(BootMeta *m, uint32_t new_ver, const uint8_t *fw, size_t len, uint16_t expected_crc) {
    if (m == NULL || fw == NULL || len == 0) {
        return -1;
    }
    uint16_t actual_crc = crc16_modbus(fw, len);
    if (actual_crc != expected_crc) {
        printf("[OTA] 校验失败！期望 CRC=0x%04X，实算 CRC=0x%04X，拒绝切换（防变砖）\n",
               expected_crc, actual_crc);
        return -2;
    }
    /* 模拟把新固件写到 backup_slot 并交换主备槽，进入试运行模式 */
    FwSlot old_active = m->active_slot;
    uint32_t old_ver = m->active_ver;
    m->active_slot = m->backup_slot;
    m->active_ver = new_ver;
    m->backup_slot = old_active;
    m->backup_ver = old_ver;
    m->state = OTA_TRIAL_BOOT;
    m->trial_boots_left = 2;
    printf("[OTA] 校验通过！准备重启试运行新版本 v%u（分区 %c，最多试启 %u 次）\n",
           m->active_ver, (m->active_slot == SLOT_A ? 'A' : 'B'), m->trial_boots_left);
    return 0;
}

void ota_bootloader_select(BootMeta *m) {
    if (m == NULL) {
        return;
    }
    if (m->state == OTA_TRIAL_BOOT) {
        if (m->trial_boots_left > 0) {
            m->trial_boots_left--;
            printf("[Bootloader] 正在试运行分区 %c (v%u)，剩余试启次数=%u\n",
                   (m->active_slot == SLOT_A ? 'A' : 'B'), m->active_ver, m->trial_boots_left);
        } else {
            /* 连续启动失败未报平安 -> 自动回滚！ */
            FwSlot bad_slot = m->active_slot;
            m->active_slot = m->backup_slot;
            m->active_ver = m->backup_ver;
            m->backup_slot = bad_slot;
            m->state = OTA_ROLLED_BACK;
            printf("[Bootloader] 新版本自检超时！自动回滚到稳定分区 %c (v%u)\n",
                   (m->active_slot == SLOT_A ? 'A' : 'B'), m->active_ver);
        }
    }
}

void ota_mark_app_healthy(BootMeta *m) {
    if (m != NULL && m->state == OTA_TRIAL_BOOT) {
        m->state = OTA_CONFIRMED;
        m->trial_boots_left = 0;
        printf("[App] 自检通过，已确认新版本 v%u 正式转正！\n", m->active_ver);
    }
}
