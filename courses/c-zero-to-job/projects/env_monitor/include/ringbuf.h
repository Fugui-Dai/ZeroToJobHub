#ifndef SAMPLE_RINGBUF_H
#define SAMPLE_RINGBUF_H

#include <stddef.h>
#include <stdint.h>

#define SAMPLE_RB_CAP 16 /* 实际最多存 15 条离线记录（零 malloc！） */

typedef struct {
    uint32_t tick;
    int16_t temp_x10; /* 例如 253 代表 25.3°C（定点数） */
    int16_t humi_x10; /* 例如 605 代表 60.5% */
} EnvSample;

typedef struct {
    EnvSample buf[SAMPLE_RB_CAP];
    size_t head;
    size_t tail;
} SampleRingBuf;

int    srb_push(SampleRingBuf *rb, EnvSample s);
int    srb_pop(SampleRingBuf *rb, EnvSample *out);
size_t srb_count(const SampleRingBuf *rb);

#endif
