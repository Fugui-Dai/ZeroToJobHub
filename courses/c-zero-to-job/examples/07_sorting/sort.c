#include <stdio.h>
#include <stdlib.h>

static void swap_int(int *a, int *b) {
    int t = *a;
    *a = *b;
    *b = t;
}

static void quick_sort(int *a, int lo, int hi) {
    if (lo >= hi) {
        return;
    }
    int pivot = a[hi];
    int i = lo;
    for (int j = lo; j < hi; j++) {
        if (a[j] < pivot) {
            swap_int(&a[i], &a[j]);
            i++;
        }
    }
    swap_int(&a[i], &a[hi]);
    quick_sort(a, lo, i - 1);
    quick_sort(a, i + 1, hi);
}

static void merge(int *a, int *tmp, int lo, int mid, int hi) {
    int i = lo;
    int j = mid + 1;
    int k = lo;
    while (i <= mid && j <= hi) {
        tmp[k++] = (a[i] <= a[j]) ? a[i++] : a[j++];
    }
    while (i <= mid) {
        tmp[k++] = a[i++];
    }
    while (j <= hi) {
        tmp[k++] = a[j++];
    }
    for (int p = lo; p <= hi; p++) {
        a[p] = tmp[p];
    }
}

static void merge_sort_rec(int *a, int *tmp, int lo, int hi) {
    if (lo >= hi) {
        return;
    }
    int mid = lo + (hi - lo) / 2;
    merge_sort_rec(a, tmp, lo, mid);
    merge_sort_rec(a, tmp, mid + 1, hi);
    merge(a, tmp, lo, mid, hi);
}

static int merge_sort(int *a, int n) {
    if (n <= 1) {
        return 0;
    }
    int *tmp = malloc((size_t)n * sizeof(int));
    if (tmp == NULL) {
        return -1;
    }
    merge_sort_rec(a, tmp, 0, n - 1);
    free(tmp);
    return 0;
}

static void print_arr(const char *label, const int *a, int n) {
    printf("%s", label);
    for (int i = 0; i < n; i++) {
        printf("%d ", a[i]);
    }
    printf("\n");
}

int main(void) {
    int a1[] = {38, 27, 43, 3, 9, 82, 10};
    int a2[] = {38, 27, 43, 3, 9, 82, 10};
    int n = (int)(sizeof(a1) / sizeof(a1[0]));

    print_arr("原数组：", a1, n);
    quick_sort(a1, 0, n - 1);
    if (merge_sort(a2, n) != 0) {
        fprintf(stderr, "归并排序申请内存失败\n");
        return 1;
    }
    print_arr("快排后：", a1, n);
    print_arr("归并后：", a2, n);
    return 0;
}
