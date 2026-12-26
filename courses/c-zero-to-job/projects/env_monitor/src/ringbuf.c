#include "ringbuf.h"

int srb_push(SampleRingBuf *rb, EnvSample s) {
    if (rb == NULL) {
        return -1;
    }
    size_t next = (rb->head + 1U) % SAMPLE_RB_CAP;
    if (next == rb->tail) {
        /* 缓存已满时丢弃最旧一条，保证保留最新数据 */
        rb->tail = (rb->tail + 1U) % SAMPLE_RB_CAP;
    }
    rb->buf[rb->head] = s;
    rb->head = next;
    return 0;
}

int srb_pop(SampleRingBuf *rb, EnvSample *out) {
    if (rb == NULL || out == NULL || rb->head == rb->tail) {
        return -1;
    }
    *out = rb->buf[rb->tail];
    rb->tail = (rb->tail + 1U) % SAMPLE_RB_CAP;
    return 0;
}

size_t srb_count(const SampleRingBuf *rb) {
    if (rb == NULL) {
        return 0;
    }
    return (rb->head + SAMPLE_RB_CAP - rb->tail) % SAMPLE_RB_CAP;
}
