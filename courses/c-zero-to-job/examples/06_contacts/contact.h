#ifndef CONTACT_H
#define CONTACT_H

#include <stddef.h>

#define NAME_LEN  32
#define PHONE_LEN 20

typedef struct {
    char name[NAME_LEN];
    char phone[PHONE_LEN];
} Contact;

typedef struct {
    Contact *items;
    size_t size;
    size_t capacity;
} AddressBook;

int  book_init(AddressBook *book);
void book_free(AddressBook *book);
int  book_add(AddressBook *book, const char *name, const char *phone);
void book_list(const AddressBook *book);
int  book_find(const AddressBook *book, const char *name);
int  book_save(const AddressBook *book, const char *path);
int  book_load(AddressBook *book, const char *path);

#endif
