#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define BUCKETS 16

typedef struct Entry {
    char *key;
    int val;
    struct Entry *next;
} Entry;

typedef struct {
    Entry *buckets[BUCKETS];
} HashMap;

static unsigned int hash_str(const char *s) {
    unsigned int h = 5381U; /* djb2 */
    while (*s != '\0') {
        h = ((h << 5) + h) + (unsigned char)(*s++);
    }
    return h % BUCKETS;
}

static char *dup_str(const char *s) {
    size_t len = strlen(s) + 1;
    char *p = malloc(len);
    if (p != NULL) {
        memcpy(p, s, len);
    }
    return p;
}

static int hm_put(HashMap *m, const char *key, int val) {
    if (m == NULL || key == NULL) {
        return -1;
    }
    unsigned int idx = hash_str(key);
    for (Entry *e = m->buckets[idx]; e != NULL; e = e->next) {
        if (strcmp(e->key, key) == 0) {
            e->val = val;
            return 0;
        }
    }
    Entry *ne = malloc(sizeof(Entry));
    char *kcopy = dup_str(key);
    if (ne == NULL || kcopy == NULL) {
        free(ne);
        free(kcopy);
        return -1;
    }
    ne->key = kcopy;
    ne->val = val;
    ne->next = m->buckets[idx];
    m->buckets[idx] = ne;
    return 0;
}

static int hm_get(const HashMap *m, const char *key, int *out) {
    if (m == NULL || key == NULL || out == NULL) {
        return 0;
    }
    for (Entry *e = m->buckets[hash_str(key)]; e != NULL; e = e->next) {
        if (strcmp(e->key, key) == 0) {
            *out = e->val;
            return 1;
        }
    }
    return 0;
}

static void hm_free(HashMap *m) {
    if (m == NULL) {
        return;
    }
    for (int i = 0; i < BUCKETS; i++) {
        Entry *e = m->buckets[i];
        while (e != NULL) {
            Entry *nx = e->next;
            free(e->key);
            free(e);
            e = nx;
        }
        m->buckets[i] = NULL;
    }
}

int main(void) {
    HashMap map = {0};
    hm_put(&map, "Alice", 95);
    hm_put(&map, "Bob", 88);
    hm_put(&map, "Carol", 91);
    hm_put(&map, "Alice", 99); /* 更新已有键 */

    const char *names[] = {"Alice", "Bob", "Dave"};
    for (size_t i = 0; i < sizeof(names) / sizeof(names[0]); i++) {
        int score = 0;
        if (hm_get(&map, names[i], &score)) {
            printf("%s -> %d\n", names[i], score);
        } else {
            printf("%s -> 未找到\n", names[i]);
        }
    }
    hm_free(&map);
    return 0;
}
