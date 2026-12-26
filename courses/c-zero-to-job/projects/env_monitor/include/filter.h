#ifndef FILTER_H
#define FILTER_H

#include <stddef.h>
#include <stdint.h>

#define FILTER_WIN 4

/* 定点数滑动平均滤波器（无 FPU 芯片也飞快） */
typedef struct {
    int32_t win[FILTER_WIN];
    size_t idx;
    size_t count;
    int32_t sum;
} MovingAvg;

void    mavg_init(MovingAvg *f);
int32_t mavg_update(MovingAvg *f, int32_t sample);

#endif
