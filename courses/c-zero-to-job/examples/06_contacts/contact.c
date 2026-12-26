#include "contact.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int book_grow(AddressBook *book) {
    size_t new_cap = (book->capacity == 0) ? 8 : book->capacity * 2;
    Contact *tmp = realloc(book->items, new_cap * sizeof(Contact));
    if (tmp == NULL) {
        return -1;
    }
    book->items = tmp;
    book->capacity = new_cap;
    return 0;
}

int book_init(AddressBook *book) {
    if (book == NULL) {
        return -1;
    }
    book->items = NULL;
    book->size = 0;
    book->capacity = 0;
    return book_grow(book);
}

void book_free(AddressBook *book) {
    if (book == NULL) {
        return;
    }
    free(book->items);
    book->items = NULL;
    book->size = 0;
    book->capacity = 0;
}

int book_add(AddressBook *book, const char *name, const char *phone) {
    if (book == NULL || name == NULL || phone == NULL) {
        return -1;
    }
    if (book->size == book->capacity && book_grow(book) != 0) {
        return -2;
    }
    Contact *c = &book->items[book->size++];
    snprintf(c->name, sizeof(c->name), "%s", name);
    snprintf(c->phone, sizeof(c->phone), "%s", phone);
    return 0;
}

void book_list(const AddressBook *book) {
    if (book == NULL || book->size == 0) {
        printf("通讯录为空。\n");
        return;
    }
    for (size_t i = 0; i < book->size; i++) {
        printf("[%zu] %s : %s\n", i + 1, book->items[i].name, book->items[i].phone);
    }
}

int book_find(const AddressBook *book, const char *name) {
    if (book == NULL || name == NULL) {
        return -1;
    }
    for (size_t i = 0; i < book->size; i++) {
        if (strcmp(book->items[i].name, name) == 0) {
            return (int)i;
        }
    }
    return -1;
}

int book_save(const AddressBook *book, const char *path) {
    if (book == NULL || path == NULL) {
        return -1;
    }
    FILE *fp = fopen(path, "wb");
    if (fp == NULL) {
        return -2;
    }
    int ok = (fwrite(&book->size, sizeof(size_t), 1, fp) == 1);
    if (ok && book->size > 0) {
        ok = (fwrite(book->items, sizeof(Contact), book->size, fp) == book->size);
    }
    if (fclose(fp) != 0) {
        ok = 0;
    }
    return ok ? 0 : -3;
}

int book_load(AddressBook *book, const char *path) {
    if (book == NULL || path == NULL) {
        return -1;
    }
    FILE *fp = fopen(path, "rb");
    if (fp == NULL) {
        return 0; /* 首次运行无存档不算错 */
    }
    size_t count = 0;
    if (fread(&count, sizeof(size_t), 1, fp) != 1 || count > 100000) {
        fclose(fp);
        return -2;
    }
    for (size_t i = 0; i < count; i++) {
        Contact c;
        if (fread(&c, sizeof(Contact), 1, fp) != 1) {
            fclose(fp);
            return -3;
        }
        c.name[NAME_LEN - 1] = '\0';
        c.phone[PHONE_LEN - 1] = '\0';
        if (book_add(book, c.name, c.phone) != 0) {
            fclose(fp);
            return -4;
        }
    }
    fclose(fp);
    return 0;
}
