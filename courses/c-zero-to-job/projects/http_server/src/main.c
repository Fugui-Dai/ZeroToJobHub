#define _XOPEN_SOURCE 700

#include "http.h"
#include "logger.h"
#include "threadpool.h"

#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/epoll.h>
#include <sys/socket.h>
#include <unistd.h>

#define MAX_FD     1024
#define MAX_EVENTS 64

typedef struct {
    int fd;
    unsigned long gen; /* 每次 accept 递增：fd 被复用后旧工作线程凭旧 gen 失效，不会误操作新连接 */
    char req_buf[HTTP_REQ_MAX];
    size_t req_len;
} ConnState;

typedef struct {
    int epfd;
    int fd;
    unsigned long gen;
    ConnState *conn;
    const char *doc_root;
} WorkerCtx;

static volatile sig_atomic_t g_stop = 0;

static void on_signal(int sig) {
    (void)sig;
    g_stop = 1;
}

static int set_nonblocking(int fd) {
    int flags = fcntl(fd, F_GETFL, 0);
    if (flags < 0) {
        return -1;
    }
    return fcntl(fd, F_SETFL, flags | O_NONBLOCK);
}

static void rearm_oneshot(int epfd, int fd) {
    struct epoll_event ev = {0};
    ev.data.fd = fd;
    ev.events = EPOLLIN | EPOLLET | EPOLLONESHOT;
    (void)epoll_ctl(epfd, EPOLL_CTL_MOD, fd, &ev);
}

static void close_client(int epfd, ConnState *c) {
    if (c == NULL || c->fd < 0) {
        return;
    }
    (void)epoll_ctl(epfd, EPOLL_CTL_DEL, c->fd, NULL);
    close(c->fd);
    c->fd = -1;
    c->req_len = 0;
}

/* 工作线程专用：先比对 gen，再 close——防止 fd 已被新 accept 复用后误关新连接。 */
static void close_client_gen(int epfd, ConnState *c, unsigned long gen) {
    if (c == NULL || c->fd < 0 || c->gen != gen) {
        return;
    }
    (void)epoll_ctl(epfd, EPOLL_CTL_DEL, c->fd, NULL);
    close(c->fd);
    c->fd = -1;
    c->req_len = 0;
}

static void handle_client_task(void *arg) {
    WorkerCtx *ctx = (WorkerCtx *)arg;
    ConnState *c = ctx->conn;
    int epfd = ctx->epfd;
    int fd = ctx->fd;
    unsigned long gen = ctx->gen;
    const char *doc_root = ctx->doc_root;
    free(ctx);

    /* 进了线程池后，fd 可能被主循环回收并重新 accept 给新连接：每次使用前核对 gen。 */
    if (c->fd != fd || c->gen != gen) {
        return;
    }

    while (1) {
        if (c->fd != fd || c->gen != gen) {
            return;
        }
        size_t avail = HTTP_REQ_MAX - c->req_len;
        if (avail == 0) {
            http_send_error(c->fd, 431, "Request Header Fields Too Large");
            close_client_gen(epfd, c, gen);
            return;
        }
        ssize_t n = recv(c->fd, c->req_buf + c->req_len, avail, 0);
        if (n > 0) {
            c->req_len += (size_t)n;
        } else if (n == 0) {
            close_client_gen(epfd, c, gen);
            return;
        } else if (errno == EINTR) {
            continue;
        } else if (errno == EAGAIN || errno == EWOULDBLOCK) {
            break; /* 当前可读数据已读光，稍后检查是否收齐完整请求头 */
        } else {
            close_client_gen(epfd, c, gen);
            return;
        }
    }

    if (c->fd != fd || c->gen != gen) {
        return;
    }
    HttpRequest req;
    HttpParseStatus st = http_parse_request(c->req_buf, c->req_len, &req);
    if (st == HTTP_PARSE_INCOMPLETE) {
        rearm_oneshot(epfd, c->fd);
        return;
    }
    if (st == HTTP_PARSE_TOO_LARGE) {
        http_send_error(c->fd, 431, "Request Header Fields Too Large");
        close_client_gen(epfd, c, gen);
        return;
    }
    if (st != HTTP_PARSE_OK) {
        http_send_error(c->fd, 400, "Bad Request");
        close_client_gen(epfd, c, gen);
        return;
    }

    http_handle_response(c->fd, doc_root, &req);
    close_client_gen(epfd, c, gen);
}

static int create_listen_socket(int port) {
    int srv = socket(AF_INET, SOCK_STREAM, 0);
    if (srv < 0) {
        return -1;
    }
    int opt = 1;
    (void)setsockopt(srv, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));

    struct sockaddr_in addr = {0};
    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = htonl(INADDR_ANY);
    addr.sin_port = htons((uint16_t)port);

    if (bind(srv, (struct sockaddr *)&addr, sizeof(addr)) < 0 ||
        listen(srv, 128) < 0 ||
        set_nonblocking(srv) < 0) {
        close(srv);
        return -1;
    }
    return srv;
}

int main(int argc, char *argv[]) {
    int port = 8080;
    const char *doc_root = "www";
    size_t workers = 4;

    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--port") == 0 && i + 1 < argc) {
            port = atoi(argv[++i]);
        } else if (strcmp(argv[i], "--root") == 0 && i + 1 < argc) {
            doc_root = argv[++i];
        } else if (strcmp(argv[i], "--workers") == 0 && i + 1 < argc) {
            long w = strtol(argv[++i], NULL, 10);
            if (w > 0 && w <= 64) {
                workers = (size_t)w;
            }
        }
    }
    if (port <= 0 || port > 65535) {
        fprintf(stderr, "端口范围必须在 1~65535\n");
        return 1;
    }

    /* 忽略 SIGPIPE，防客户端突然断开导致整个服务器崩溃 */
    struct sigaction sa_ign = {0};
    sa_ign.sa_handler = SIG_IGN;
    sigaction(SIGPIPE, &sa_ign, NULL);

    struct sigaction sa_stop = {0};
    sa_stop.sa_handler = on_signal;
    sigemptyset(&sa_stop.sa_mask);
    sigaction(SIGINT, &sa_stop, NULL);
    sigaction(SIGTERM, &sa_stop, NULL);

    int listen_fd = create_listen_socket(port);
    if (listen_fd < 0) {
        log_msg(LOG_ERROR, "监听端口 %d 失败: %s", port, strerror(errno));
        return 1;
    }
    int epfd = epoll_create1(0);
    if (epfd < 0) {
        close(listen_fd);
        log_msg(LOG_ERROR, "epoll_create1 失败");
        return 1;
    }
    ConnState *conns = calloc(MAX_FD, sizeof(ConnState));
    if (conns == NULL) {
        close(epfd);
        close(listen_fd);
        return 1;
    }
    for (int i = 0; i < MAX_FD; i++) {
        conns[i].fd = -1;
    }

    ThreadPool *pool = tp_create(workers, 256);
    if (pool == NULL) {
        free(conns);
        close(epfd);
        close(listen_fd);
        return 1;
    }

    struct epoll_event ev = {0};
    ev.data.fd = listen_fd;
    ev.events = EPOLLIN;
    if (epoll_ctl(epfd, EPOLL_CTL_ADD, listen_fd, &ev) < 0) {
        tp_destroy(pool);
        free(conns);
        close(epfd);
        close(listen_fd);
        return 1;
    }

    log_msg(LOG_INFO, "Mini HTTP Server 已启动: http://127.0.0.1:%d (root=%s, workers=%zu)", port, doc_root, workers);

    struct epoll_event events[MAX_EVENTS];
    while (!g_stop) {
        int nfds = epoll_wait(epfd, events, MAX_EVENTS, 500);
        if (nfds < 0) {
            if (errno == EINTR) {
                continue;
            }
            log_msg(LOG_ERROR, "epoll_wait 出错: %s", strerror(errno));
            break;
        }
        for (int i = 0; i < nfds; i++) {
            int fd = events[i].data.fd;
            if (fd == listen_fd) {
                while (1) {
                    int cli = accept(listen_fd, NULL, NULL);
                    if (cli < 0) {
                        if (errno == EAGAIN || errno == EWOULDBLOCK) break;
                        break;
                    }
                    if (cli >= MAX_FD || set_nonblocking(cli) < 0) {
                        close(cli);
                        continue;
                    }
                    conns[cli].gen += 1;
                    conns[cli].fd = cli;
                    conns[cli].req_len = 0;
                    struct epoll_event cev = {0};
                    cev.data.fd = cli;
                    cev.events = EPOLLIN | EPOLLET | EPOLLONESHOT;
                    if (epoll_ctl(epfd, EPOLL_CTL_ADD, cli, &cev) < 0) {
                        conns[cli].fd = -1;
                        close(cli);
                    }
                }
            } else if (fd >= 0 && fd < MAX_FD && conns[fd].fd == fd) {
                if (events[i].events & (EPOLLHUP | EPOLLERR)) {
                    close_client(epfd, &conns[fd]);
                    continue;
                }
                WorkerCtx *ctx = malloc(sizeof(WorkerCtx));
                if (ctx == NULL) {
                    close_client(epfd, &conns[fd]);
                    continue;
                }
                ctx->epfd = epfd;
                ctx->fd = fd;
                ctx->gen = conns[fd].gen;
                ctx->conn = &conns[fd];
                ctx->doc_root = doc_root;
                if (tp_submit(pool, handle_client_task, ctx) != 0) {
                    free(ctx);
                    http_send_error(fd, 503, "Service Unavailable");
                    close_client(epfd, &conns[fd]);
                }
            }
        }
    }

    log_msg(LOG_INFO, "正在优雅关闭服务器...");
    tp_destroy(pool);
    for (int i = 0; i < MAX_FD; i++) {
        if (conns[i].fd >= 0) {
            close(conns[i].fd);
        }
    }
    free(conns);
    close(epfd);
    close(listen_fd);
    return 0;
}
