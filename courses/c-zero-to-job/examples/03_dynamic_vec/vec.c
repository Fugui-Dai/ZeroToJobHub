#include <stdio.h>
#include <stdlib.h>

typedef struct {
    int *data;
    size_t size;
    size_t capacity;
} IntVec;

static int vec_init(IntVec *v, size_t init_cap) {
    if (v == NULL) {
        return -1;
    }
    if (init_cap == 0) {
        init_cap = 4;
    }
    v->data = calloc(init_cap, sizeof(int));
    if (v->data == NULL) {
        return -1;
    }
    v->size = 0;
    v->capacity = init_cap;
    return 0;
}

static int vec_push(IntVec *v, int val) {
    if (v == NULL) {
        return -1;
    }
    if (v->size == v->capacity) {
        size_t new_cap = (v->capacity == 0) ? 4 : v->capacity * 2;
        int *tmp = realloc(v->data, new_cap * sizeof(int));
        if (tmp == NULL) {
            return -1;
        }
        v->data = tmp;
        v->capacity = new_cap;
    }
    v->data[v->size++] = val;
    return 0;
}

static void vec_free(IntVec *v) {
    if (v == NULL) {
        return;
    }
    free(v->data);
    v->data = NULL;
    v->size = 0;
    v->capacity = 0;
}

int main(void) {
    IntVec v = {0};
    if (vec_init(&v, 2) != 0) {
        fprintf(stderr, "初始化失败\n");
        return 1;
    }
    for (int i = 1; i <= 10; i++) {
        if (vec_push(&v, i * 10) != 0) {
            fprintf(stderr, "扩容失败\n");
            vec_free(&v);
            return 1;
        }
    }
    printf("元素(%zu个, 容量=%zu): ", v.size, v.capacity);
    for (size_t i = 0; i < v.size; i++) {
        printf("%d ", v.data[i]);
    }
    printf("\n");
    vec_free(&v);
    return 0;
}
