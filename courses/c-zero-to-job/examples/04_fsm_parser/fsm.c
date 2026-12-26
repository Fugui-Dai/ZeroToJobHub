#include <stdint.h>
#include <stdio.h>

/* 协议帧格式: [0xAA 帧头] [LEN 长度] [DATA... 数据] [XOR 校验] */
typedef enum {
    PS_WAIT_HEAD = 0,
    PS_WAIT_LEN,
    PS_READ_DATA,
    PS_WAIT_CHECK
} ParseState;

typedef struct {
    ParseState state;
    uint8_t len;
    uint8_t idx;
    uint8_t calc_xor;
    uint8_t buf[64];
} Parser;

static int parser_feed(Parser *p, uint8_t byte) {
    if (p == NULL) {
        return 0;
    }
    switch (p->state) {
        case PS_WAIT_HEAD:
            if (byte == 0xAAU) {
                p->state = PS_WAIT_LEN;
                p->calc_xor = 0;
            }
            break;
        case PS_WAIT_LEN:
            if (byte == 0 || byte > sizeof(p->buf)) {
                p->state = PS_WAIT_HEAD;
                break;
            }
            p->len = byte;
            p->idx = 0;
            p->calc_xor ^= byte;
            p->state = PS_READ_DATA;
            break;
        case PS_READ_DATA:
            p->buf[p->idx++] = byte;
            p->calc_xor ^= byte;
            if (p->idx == p->len) {
                p->state = PS_WAIT_CHECK;
            }
            break;
        case PS_WAIT_CHECK:
            p->state = PS_WAIT_HEAD;
            if (byte == p->calc_xor) {
                return 1;
            }
            break;
        default:
            p->state = PS_WAIT_HEAD;
            break;
    }
    return 0;
}

int main(void) {
    Parser p = {0};
    /* 前面塞两个噪声字节 0x00, 0xFF，再塞一个合法帧，再塞一个校验错误帧，再塞合法帧 */
    uint8_t stream[] = {
        0x00, 0xFF,
        0xAA, 0x03, 0x11, 0x22, 0x33, (uint8_t)(0x03U ^ 0x11U ^ 0x22U ^ 0x33U),
        0xAA, 0x02, 0x01, 0x02, 0xFF, /* 错误校验 */
        0xAA, 0x02, 0x10, 0x20, (uint8_t)(0x02U ^ 0x10U ^ 0x20U)
    };
    int valid_frames = 0;
    for (size_t i = 0; i < sizeof(stream); i++) {
        if (parser_feed(&p, stream[i])) {
            valid_frames++;
            printf("收到合法帧 #%d (len=%u):", valid_frames, p.len);
            for (uint8_t j = 0; j < p.len; j++) {
                printf(" 0x%02X", p.buf[j]);
            }
            printf("\n");
        }
    }
    printf("共解析出 %d 个合法帧（应为 2）。\n", valid_frames);
    return 0;
}
