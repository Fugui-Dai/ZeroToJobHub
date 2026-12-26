#include "threadpool.h"

#include <pthread.h>
#include <stdlib.h>

typedef struct {
    TaskFn fn;
    void *arg;
} Task;

struct ThreadPool {
    pthread_t *threads;
    size_t worker_count;

    Task *queue;
    size_t cap;
    size_t head;
    size_t tail;
    size_t count;

    int shutdown;
    pthread_mutex_t lock;
    pthread_cond_t not_empty;
};

static void *worker_main(void *arg) {
    ThreadPool *pool = (ThreadPool *)arg;
    while (1) {
        pthread_mutex_lock(&pool->lock);
        while (pool->count == 0 && !pool->shutdown) {
            pthread_cond_wait(&pool->not_empty, &pool->lock);
        }
        if (pool->shutdown && pool->count == 0) {
            pthread_mutex_unlock(&pool->lock);
            break;
        }
        Task task = pool->queue[pool->tail];
        pool->tail = (pool->tail + 1U) % pool->cap;
        pool->count--;
        pthread_mutex_unlock(&pool->lock);

        if (task.fn != NULL) {
            task.fn(task.arg);
        }
    }
    return NULL;
}

ThreadPool *tp_create(size_t worker_count, size_t queue_capacity) {
    if (worker_count == 0 || queue_capacity == 0) {
        return NULL;
    }
    ThreadPool *pool = calloc(1, sizeof(ThreadPool));
    if (pool == NULL) {
        return NULL;
    }
    pool->queue = calloc(queue_capacity, sizeof(Task));
    pool->threads = calloc(worker_count, sizeof(pthread_t));
    if (pool->queue == NULL || pool->threads == NULL) {
        free(pool->queue);
        free(pool->threads);
        free(pool);
        return NULL;
    }
    pool->cap = queue_capacity;
    if (pthread_mutex_init(&pool->lock, NULL) != 0) {
        free(pool->queue);
        free(pool->threads);
        free(pool);
        return NULL;
    }
    if (pthread_cond_init(&pool->not_empty, NULL) != 0) {
        pthread_mutex_destroy(&pool->lock);
        free(pool->queue);
        free(pool->threads);
        free(pool);
        return NULL;
    }

    for (size_t i = 0; i < worker_count; i++) {
        if (pthread_create(&pool->threads[i], NULL, worker_main, pool) != 0) {
            pool->worker_count = i;
            tp_destroy(pool);
            return NULL;
        }
    }
    pool->worker_count = worker_count;
    return pool;
}

int tp_submit(ThreadPool *pool, TaskFn fn, void *arg) {
    if (pool == NULL || fn == NULL) {
        return -1;
    }
    pthread_mutex_lock(&pool->lock);
    if (pool->shutdown || pool->count == pool->cap) {
        pthread_mutex_unlock(&pool->lock);
        return -1;
    }
    pool->queue[pool->head].fn = fn;
    pool->queue[pool->head].arg = arg;
    pool->head = (pool->head + 1U) % pool->cap;
    pool->count++;
    pthread_cond_signal(&pool->not_empty);
    pthread_mutex_unlock(&pool->lock);
    return 0;
}

void tp_destroy(ThreadPool *pool) {
    if (pool == NULL) {
        return;
    }
    pthread_mutex_lock(&pool->lock);
    pool->shutdown = 1;
    pthread_cond_broadcast(&pool->not_empty);
    pthread_mutex_unlock(&pool->lock);

    for (size_t i = 0; i < pool->worker_count; i++) {
        pthread_join(pool->threads[i], NULL);
    }
    pthread_cond_destroy(&pool->not_empty);
    pthread_mutex_destroy(&pool->lock);
    free(pool->threads);
    free(pool->queue);
    free(pool);
}
