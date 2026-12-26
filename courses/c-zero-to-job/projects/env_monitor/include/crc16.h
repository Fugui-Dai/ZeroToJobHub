#ifndef CRC16_H
#define CRC16_H

#include <stddef.h>
#include <stdint.h>

/* 标准 CRC-16/Modbus (多项式 0xA001，初值 0xFFFF) */
uint16_t crc16_modbus(const uint8_t *data, size_t len);

#endif
