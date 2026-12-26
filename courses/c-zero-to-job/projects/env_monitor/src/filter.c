#include "filter.h"

#include <string.h>

void mavg_init(MovingAvg *f) {
    if (f == NULL) {
        return;
    }
    memset(f, 0, sizeof(*f));
}

int32_t mavg_update(MovingAvg *f, int32_t sample) {
    if (f == NULL) {
        return sample;
    }
    if (f->count == FILTER_WIN) {
        f->sum -= f->win[f->idx];
    } else {
        f->count++;
    }
    f->win[f->idx] = sample;
    f->sum += sample;
    f->idx = (f->idx + 1U) % FILTER_WIN;
    return f->sum / (int32_t)f->count;
}
