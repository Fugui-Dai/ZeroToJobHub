#include "contact.h"

#include <stdio.h>
#include <string.h>

static void read_line(char *buf, size_t size) {
    if (fgets(buf, (int)size, stdin) != NULL) {
        buf[strcspn(buf, "\r\n")] = '\0';
    } else {
        buf[0] = '\0';
    }
}

int main(void) {
    const char *db = "contacts.dat";
    AddressBook book = {0};
    if (book_init(&book) != 0) {
        return 1;
    }
    if (book_load(&book, db) != 0) {
        printf("提示：读取旧存档失败，已按空通讯录启动。\n");
    }

    char cmd[16];
    char name[NAME_LEN];
    char phone[PHONE_LEN];

    while (1) {
        printf("\n1.添加  2.列表  3.查找  0.保存并退出 > ");
        read_line(cmd, sizeof(cmd));
        if (strcmp(cmd, "0") == 0) {
            if (book_save(&book, db) == 0) {
                printf("已保存到 %s\n", db);
            } else {
                printf("保存失败！\n");
            }
            break;
        } else if (strcmp(cmd, "1") == 0) {
            printf("姓名: ");
            read_line(name, sizeof(name));
            printf("电话: ");
            read_line(phone, sizeof(phone));
            if (book_add(&book, name, phone) == 0) {
                printf("添加成功。\n");
            } else {
                printf("添加失败。\n");
            }
        } else if (strcmp(cmd, "2") == 0) {
            book_list(&book);
        } else if (strcmp(cmd, "3") == 0) {
            printf("查谁: ");
            read_line(name, sizeof(name));
            int idx = book_find(&book, name);
            if (idx >= 0) {
                printf("找到：%s -> %s\n", book.items[idx].name, book.items[idx].phone);
            } else {
                printf("未找到。\n");
            }
        } else {
            printf("无效选项，请输入 0~3。\n");
        }
    }

    book_free(&book);
    return 0;
}
