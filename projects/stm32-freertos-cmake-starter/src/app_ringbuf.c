#include "app_ringbuf.h"

static bool is_power_of_two(size_t n) {
  return (n >= 2U) && ((n & (n - 1U)) == 0U);
}

bool app_ringbuf_init(app_ringbuf_t* rb, uint8_t* storage, size_t capacity) {
  if ((rb == NULL) || (storage == NULL) || !is_power_of_two(capacity)) {
    return false;
  }
  rb->buf = storage;
  rb->mask = capacity - 1U;
  rb->head = 0U;
  rb->tail = 0U;
  return true;
}

size_t app_ringbuf_available(const app_ringbuf_t* rb) {
  if (rb == NULL) {
    return 0U;
  }
  return (size_t)(rb->head - rb->tail);
}

size_t app_ringbuf_free(const app_ringbuf_t* rb) {
  if (rb == NULL) {
    return 0U;
  }
  size_t capacity = rb->mask + 1U;
  size_t used = (size_t)(rb->head - rb->tail);
  return (used < capacity) ? (capacity - used) : 0U;
}

size_t app_ringbuf_write(app_ringbuf_t* rb, const uint8_t* data, size_t len) {
  if ((rb == NULL) || (data == NULL) || (len == 0U)) {
    return 0U;
  }
  size_t space = app_ringbuf_free(rb);
  size_t to_write = (len < space) ? len : space;
  size_t h = rb->head;
  for (size_t i = 0U; i < to_write; ++i) {
    rb->buf[(h + i) & rb->mask] = data[i];
  }
  /* 单核 Cortex-M 上防止编译器把 head 更新重排到数据写入之前 */
  __asm__ volatile("" ::: "memory");
  rb->head = h + to_write;
  return to_write;
}

size_t app_ringbuf_read(app_ringbuf_t* rb, uint8_t* out, size_t max_len) {
  if ((rb == NULL) || (out == NULL) || (max_len == 0U)) {
    return 0U;
  }
  size_t avail = app_ringbuf_available(rb);
  size_t to_read = (max_len < avail) ? max_len : avail;
  size_t t = rb->tail;
  for (size_t i = 0U; i < to_read; ++i) {
    out[i] = rb->buf[(t + i) & rb->mask];
  }
  __asm__ volatile("" ::: "memory");
  rb->tail = t + to_read;
  return to_read;
}
