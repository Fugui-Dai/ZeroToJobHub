#ifndef THREADPOOL_H
#define THREADPOOL_H

#include <stddef.h>

typedef void (*TaskFn)(void *arg);

typedef struct ThreadPool ThreadPool;

ThreadPool *tp_create(size_t worker_count, size_t queue_capacity);
int         tp_submit(ThreadPool *pool, TaskFn fn, void *arg);
void        tp_destroy(ThreadPool *pool);

#endif
