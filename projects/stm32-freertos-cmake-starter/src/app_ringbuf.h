#ifndef APP_RINGBUF_H
#define APP_RINGBUF_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/*
 * 零 malloc 单生产者/单消费者环形缓冲区（适合 UART IDLE+DMA/ISR -> 任务消费）
 * 约束：capacity 必须为 2 的幂（如 64 / 128 / 256 / 512 / 1024）且 >= 2。
 * 多生产者并发写入时须在外层加临界区或互斥锁。
 */
typedef struct {
  uint8_t* buf;
  size_t mask;          /* capacity - 1 */
  volatile size_t head; /* 仅生产者写 */
  volatile size_t tail; /* 仅消费者写 */
} app_ringbuf_t;

bool app_ringbuf_init(app_ringbuf_t* rb, uint8_t* storage, size_t capacity);
size_t app_ringbuf_available(const app_ringbuf_t* rb);
size_t app_ringbuf_free(const app_ringbuf_t* rb);
size_t app_ringbuf_write(app_ringbuf_t* rb, const uint8_t* data, size_t len);
size_t app_ringbuf_read(app_ringbuf_t* rb, uint8_t* out, size_t max_len);

#endif /* APP_RINGBUF_H */
