#ifndef OTA_H
#define OTA_H

#include <stddef.h>
#include <stdint.h>

typedef enum {
    SLOT_A = 0,
    SLOT_B = 1
} FwSlot;

typedef enum {
    OTA_IDLE = 0,
    OTA_TRIAL_BOOT,
    OTA_CONFIRMED,
    OTA_ROLLED_BACK
} OtaState;

/* 实际 MCU 上此结构体应加 CRC 存放在独立 Flash 参数扇区 */
typedef struct {
    FwSlot active_slot;
    FwSlot backup_slot;
    uint32_t active_ver;
    uint32_t backup_ver;
    OtaState state;
    uint8_t trial_boots_left;
} BootMeta;

void ota_init(BootMeta *m, uint32_t initial_ver);
int  ota_stage_firmware(BootMeta *m, uint32_t new_ver, const uint8_t *fw, size_t len, uint16_t expected_crc);
void ota_bootloader_select(BootMeta *m);
void ota_mark_app_healthy(BootMeta *m);

#endif
