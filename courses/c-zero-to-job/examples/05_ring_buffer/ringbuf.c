#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

#define RB_CAP 8 /* 实际可存 RB_CAP - 1 = 7 字节，留 1 格区分空与满 */

typedef struct {
    uint8_t buf[RB_CAP];
    size_t head; /* 写位置 */
    size_t tail; /* 读位置 */
} RingBuf;

static int rb_push(RingBuf *rb, uint8_t data) {
    if (rb == NULL) {
        return -1;
    }
    size_t next = (rb->head + 1U) % RB_CAP;
    if (next == rb->tail) {
        return -1; /* 已满 */
    }
    rb->buf[rb->head] = data;
    rb->head = next;
    return 0;
}

static int rb_pop(RingBuf *rb, uint8_t *out) {
    if (rb == NULL || out == NULL || rb->head == rb->tail) {
        return -1; /* 已空 */
    }
    *out = rb->buf[rb->tail];
    rb->tail = (rb->tail + 1U) % RB_CAP;
    return 0;
}

int main(void) {
    RingBuf rb = {0};
    for (uint8_t c = 'A'; c <= 'H'; c++) {
        if (rb_push(&rb, c) == 0) {
            printf("写入 '%c'\n", c);
        } else {
            printf("写入 '%c' 失败：缓冲区已满（预期！）\n", c);
        }
    }
    uint8_t ch = 0;
    printf("依次读取：");
    while (rb_pop(&rb, &ch) == 0) {
        printf("%c ", ch);
    }
    printf("\n");

    /* 再写入测试回绕 */
    if (rb_push(&rb, 'X') == 0 && rb_push(&rb, 'Y') == 0) {
        printf("回绕写入成功：");
        while (rb_pop(&rb, &ch) == 0) {
            printf("%c ", ch);
        }
        printf("\n");
    }
    return 0;
}
